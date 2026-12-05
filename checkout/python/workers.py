"""
Job workers for the BRFN Multi-Vendor Checkout process (g10_Process_Checkout).

Follows the DESD Camunda 8 SaaS practical: one async callback per job type,
registered in register_workers(), using camunda-orchestration-sdk.
All stock, orders, payments and notifications are simulated.

AI-use declaration: see ../README.md.
"""

from datetime import datetime, timezone

from camunda_orchestration_sdk import (
    CamundaAsyncClient,
    ConnectedJobContext,
    JobError,
    JobFailure,
    WorkerConfig,
)

# Must match the error code on the BPMN boundary event of "Take sandbox payment".
PAYMENT_REVIEW = "PAYMENT_REVIEW_REQUIRED"

# item: (label, producer, price in pence, opening stock). Two producers = multi-vendor.
CATALOGUE = {
    "apples": ("Apple boxes", "Orchard", 600, 5),
    "bread": ("Bread loaves", "Bakery", 400, 8),
}
MINIMUM_LEAD_HOURS = 48
COMMISSION_PERCENT = 5
SCENARIOS = {"success", "decline", "outage", "uncertain"}

# Simulated inventory and the orders already taken out of it. Both reset when the
# worker restarts. FINALISED makes a repeated finalise job reduce stock only once.
STOCK: dict[str, int] = {item: entry[3] for item, entry in CATALOGUE.items()}
FINALISED: dict[str, dict] = {}

# Simulated payment provider's memory: attempt ID -> (amount, result). It makes a repeated
# job return the first result instead of charging again. It is lost when the
# worker restarts; a real system needs the provider's idempotency key.
PAYMENTS: dict[str, tuple[int, dict]] = {}


def invalid_state(message: str) -> JobFailure:
    """A step was reached in a state it must never act on: raise an incident now."""
    return JobFailure(message, retries=0)


def whole_number(value) -> int | None:
    """Accept 2 and 2.0, reject True, "2", 2.5 and None."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return int(value) if value == int(value) else None


def money(pence: int) -> str:
    return f"£{pence // 100}.{pence % 100:02}"


def check_basket(variables: dict, checkout_id: str) -> dict:
    """Bad input is a business outcome (amend or cancel), not a worker error."""
    issues = []
    basket = variables.get("basket")
    if not isinstance(basket, dict):
        issues.append("The basket is missing or unreadable.")
        basket = {}
    hours = whole_number(variables.get("leadTimeHours"))
    if hours is None or hours < MINIMUM_LEAD_HOURS:
        issues.append(f"Choose a fulfilment time at least {MINIMUM_LEAD_HOURS} hours away.")
    if set(basket) - set(CATALOGUE):
        issues.append("The basket contains an item outside the demo catalogue.")

    lines = []
    quantities = {}
    for item, (label, producer, price, _) in CATALOGUE.items():
        stock = STOCK[item]
        quantity = whole_number(basket.get(item, 0))
        quantities[item] = quantity if quantity is not None else 0
        if quantity is None or not 0 <= quantity <= stock:
            issues.append(f"{label}: enter a whole quantity from 0 to {stock}.")
        elif quantity:
            gross = quantity * price
            commission = (gross * COMMISSION_PERCENT + 50) // 100  # half-up, in pence
            lines.append({
                "producerId": producer, "itemId": item, "item": label, "quantity": quantity,
                "grossMinor": gross, "commissionMinor": commission,
                "netMinor": gross - commission,
            })
    if not issues and not lines:
        issues.append("Add at least one item.")

    result = {
        "checkoutId": checkout_id,
        "checkoutValid": not issues,
        "basketIssuesText": "\n".join(issues),
        "applesQty": quantities["apples"],
        "breadQty": quantities["bread"],
        "fulfilmentHours": hours if hours is not None else MINIMUM_LEAD_HOURS,
    }
    if issues:
        return {**result, "reservationId": None, "reservationStatus": "released",
                "quotedOrder": None, "quoteId": None, "quoteSummary": None}

    total = sum(line["grossMinor"] for line in lines)
    summary = [f"{l['quantity']} x {l['item']} from {l['producerId']}: {money(l['grossMinor'])}"
               for l in lines]
    # Only collection is offered. Each producer prepares and hands over its own items.
    for line in lines:
        line["collectionLeadTimeHours"] = hours
        line["collectionArrangement"] = (
            f"Collect from {line['producerId']}, {hours} hours after ordering")
    summary += [line["collectionArrangement"] for line in lines]
    summary.append(f"Total: {money(total)}")
    return {**result,
            "quotedOrder": {"producerOrders": lines, "totalAmountMinor": total},
            "quoteId": f"quote-{checkout_id}",
            "reservationId": f"reserve-{checkout_id}",
            "reservationStatus": "held",
            "quoteSummary": "\n".join(summary)}


def create_order(variables: dict) -> dict:
    quote = variables.get("quotedOrder")
    if (not quote or not variables.get("acceptedQuoteId")
            or variables.get("acceptedQuoteId") != variables.get("quoteId")
            or variables.get("reservationStatus") != "held"):
        raise invalid_state("An order needs an accepted quote and a held reservation")
    order_id = f"order-{variables['checkoutId']}"  # same ID if the job is retried
    return {"orderId": order_id, "producerOrders": quote["producerOrders"], "currency": "GBP",
            "totalAmountMinor": quote["totalAmountMinor"], "checkoutStatus": "payment-pending",
            "paymentAttemptId": f"{order_id}-1", "paymentAttemptNo": 1}


def take_payment(variables: dict, retries_left: int) -> dict:
    """
    Three different outcomes are kept apart:
      declined  -> normal result, the customer chooses retry or cancel
      outage    -> technical failure, retried, then sent to Finance / support
      uncertain -> money may have moved: never retried blindly, sent to Finance
    """
    attempt = variables.get("paymentAttemptId")
    total = whole_number(variables.get("totalAmountMinor"))
    if not attempt or variables.get("reservationStatus") != "held" or not total or total <= 0:
        raise invalid_state("Payment needs a reserved order with a positive total")
    if attempt in PAYMENTS:  # duplicate job: do not charge twice
        amount, result = PAYMENTS[attempt]
        if amount != total:
            raise invalid_state(f"{attempt} was already used for a different amount")
        return result
    if variables.get("paymentMethodRef") not in {"mock-card", "mock-retry-card"}:
        raise invalid_state("Only the mock payment methods are accepted")

    scenario = variables.get("demoScenario")
    if scenario is None:
        scenario = "success"
    recovered = (variables.get("paymentRecoveryReady") is True
                 and str(variables.get("paymentInvestigationNote") or "").strip() != "")

    if not isinstance(scenario, str) or scenario not in SCENARIOS:
        # Stands for any response from the provider that we do not understand.
        raise JobError(PAYMENT_REVIEW, f"Unexpected payment response for {attempt}")
    if scenario == "uncertain":
        raise JobError(PAYMENT_REVIEW, f"Outcome of {attempt} is unknown; check before charging")
    if scenario == "outage" and not recovered:
        if retries_left > 1:
            raise JobFailure(f"Payment service unavailable for {attempt}",
                             retries=retries_left - 1, retry_back_off=2_000)
        raise JobError(PAYMENT_REVIEW, f"No confirmed result for {attempt}")

    declined = scenario == "decline" and variables.get("paymentAttemptNo") == 1
    result = {
        "paymentStatus": "declined" if declined else "succeeded",
        "paymentReference": f"mock-{attempt}",
        # UTC time the money was taken; weekly settlement can select orders by it.
        # Field name to be agreed with the settlement owner.
        "paymentDate": (None if declined
                        else datetime.now(timezone.utc).isoformat(timespec="seconds")),
        "declineReason": "The demo provider declined the first attempt." if declined else None,
        # Ties a decline to this attempt, so an old one cannot justify cancelling.
        "declinedAttemptId": attempt if declined else None,
        # An investigation approval is used up by the attempt it was given for.
        "paymentRecoveryReady": False,
    }
    PAYMENTS[attempt] = (total, result)
    return result


def close_checkout(variables: dict) -> dict:
    declined = (variables.get("paymentStatus") == "declined"
                and variables.get("declinedAttemptId") is not None
                # after "retry or cancel" chooses cancel, the attempt ID is unchanged
                and variables.get("declinedAttemptId") == variables.get("paymentAttemptId"))
    if variables.get("orderId") and not declined:
        raise invalid_state("A created order may only be cancelled after a definite decline")
    return {"checkoutStatus": "cancelled", "reservationStatus": "released", "reservationId": None}


def finalise_order(variables: dict) -> dict:
    if (variables.get("paymentStatus") != "succeeded" or not variables.get("paymentReference")
            or not variables.get("paymentDate")):
        raise invalid_state("Only a successfully paid order can be finalised")
    order_id = variables["orderId"]
    if order_id in FINALISED:
        return FINALISED[order_id]  # repeated job: stock already reduced
    lines = variables["producerOrders"]
    # Check every line before changing any, so stock is never partly reduced.
    for line in lines:
        if line["quantity"] > STOCK[line["itemId"]]:
            raise invalid_state(f"{order_id} is paid but {line['item']} is out of stock")
    for line in lines:
        STOCK[line["itemId"]] -= line["quantity"]
    FINALISED[order_id] = {
        "checkoutStatus": "paid", "reservationStatus": "sold", "stockRemaining": dict(STOCK),
        "producerOrders": [{**line,
                            "orderId": order_id,
                            "paymentReference": variables["paymentReference"],
                            "paymentDate": variables["paymentDate"],
                            "settlementStatus": "paid-awaiting-settlement"}
                           for line in lines]}
    return FINALISED[order_id]


def notify_producers(variables: dict) -> dict:
    if variables.get("checkoutStatus") != "paid":
        raise invalid_state("Producers are only told about paid orders")
    notices: dict[str, dict] = {}
    for line in variables["producerOrders"]:  # each producer sees only its own lines
        notice = notices.setdefault(line["producerId"], {
            "producerId": line["producerId"], "orderId": line["orderId"],
            "collectionArrangement": line["collectionArrangement"],
            "collectionLeadTimeHours": line["collectionLeadTimeHours"],
            "items": [], "status": "simulated"})
        notice["items"].append({"item": line["item"], "quantity": line["quantity"]})
    return {"producerNotifications": list(notices.values())}


def confirm_customer(variables: dict) -> dict:
    if variables.get("checkoutStatus") != "paid":
        raise invalid_state("Only a paid order can be confirmed")
    return {"confirmationReference": f"confirmation-{variables['orderId']}",
            "confirmationStatus": "simulated"}


# BPMN job type -> business function. Job types must match the diagram exactly.
HANDLERS = {
    # The ID comes from the instance, so two instances cannot share payment attempts.
    "g10.checkout.check-basket": lambda v, job: check_basket(v, str(job.process_instance_key)),
    "g10.checkout.create-order": lambda v, job: create_order(v),
    "g10.checkout.take-payment": lambda v, job: take_payment(v, job.retries),
    "g10.checkout.close": lambda v, job: close_checkout(v),
    "g10.checkout.finalise-order": lambda v, job: finalise_order(v),
    "g10.checkout.notify-producers": lambda v, job: notify_producers(v),
    "g10.checkout.confirm-customer": lambda v, job: confirm_customer(v),
}


def make_callback(job_type: str):
    async def callback(job: ConnectedJobContext) -> dict[str, object]:
        # Our own log line holds no basket or payment details.
        job.log.info(f"{job_type} for instance {job.process_instance_key}")
        return HANDLERS[job_type](job.variables.to_dict(), job)

    return callback


def register_workers(client: CamundaAsyncClient) -> None:
    for job_type in HANDLERS:
        client.create_job_worker(
            config=WorkerConfig(
                job_type=job_type,
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=5,
                worker_name=job_type.replace(".", "-"),
            ),
            callback=make_callback(job_type),
            execution_strategy="async",
        )
