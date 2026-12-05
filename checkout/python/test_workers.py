"""
Mocked tests: they call the worker callbacks with fake jobs and check the files
against each other. They do NOT run Camunda, so they are not execution evidence.
"""

import asyncio
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from camunda_orchestration_sdk import JobError, JobFailure

import workers

CHECKOUT = Path(__file__).parent.parent
BPMN = (CHECKOUT / "multivendor-checkout.bpmn").read_text(encoding="utf-8")


@pytest.fixture(autouse=True)
def fresh_provider():
    workers.PAYMENTS.clear()
    workers.FINALISED.clear()
    workers.STOCK.update({item: entry[3] for item, entry in workers.CATALOGUE.items()})


def run(job_type, variables, retries=3):
    """Run one job the way the SDK does and merge the result into the variables."""
    job = SimpleNamespace(
        variables=SimpleNamespace(to_dict=lambda: dict(variables)),
        retries=retries, process_instance_key="1001",
        log=SimpleNamespace(info=lambda message: None))
    variables.update(asyncio.run(workers.make_callback(job_type)(job)))
    return variables


def basket(**extra):
    return {"basket": {"apples": 2, "bread": 1}, "leadTimeHours": 72, **extra}


def ordered(scenario="success"):
    """Basket checked, purchase confirmed (as the review form mapping does), order made."""
    v = run("g10.checkout.check-basket", basket(demoScenario=scenario))
    v.update(acceptedQuoteId=v["quoteId"], paymentMethodRef="mock-card")
    return run("g10.checkout.create-order", v)


def retry_choice(v):
    """The same updates the BPMN output mappings make when the customer retries."""
    number = v["paymentAttemptNo"] + 1
    v.update(paymentAttemptNo=number, paymentAttemptId=f"{v['orderId']}-{number}",
             paymentMethodRef="mock-retry-card")


def complete(v):
    for job_type in ("g10.checkout.finalise-order", "g10.checkout.notify-producers",
                     "g10.checkout.confirm-customer"):
        run(job_type, v)
    return v


def test_success_with_multi_vendor_allocation_and_commission():
    v = ordered()
    run("g10.checkout.take-payment", v)
    complete(v)
    assert v["checkoutStatus"] == "paid" and v["reservationStatus"] == "sold"
    assert v["totalAmountMinor"] == 1600
    assert [(l["producerId"], l["grossMinor"], l["commissionMinor"], l["netMinor"])
            for l in v["producerOrders"]] == [("Orchard", 1200, 60, 1140), ("Bakery", 400, 20, 380)]
    assert [n["producerId"] for n in v["producerNotifications"]] == ["Orchard", "Bakery"]
    assert v["confirmationStatus"] == "simulated"


@pytest.mark.parametrize("bad", [
    {}, {"basket": "x", "leadTimeHours": 72}, {"basket": [1], "leadTimeHours": 72},
    {"basket": {"apples": 9}, "leadTimeHours": 72}, {"basket": {"apples": -1}, "leadTimeHours": 72},
    {"basket": {"apples": "2"}, "leadTimeHours": 72}, {"basket": {"apples": 1.5}, "leadTimeHours": 72},
    {"basket": {"apples": True}, "leadTimeHours": 72}, {"basket": {"pears": 1}, "leadTimeHours": 72},
    {"basket": {}, "leadTimeHours": 72}, {"basket": {"apples": 1}, "leadTimeHours": 47},
    {"basket": {"apples": 1}, "leadTimeHours": "72"},
])
def test_invalid_input_goes_to_amendment_without_raising(bad):
    v = run("g10.checkout.check-basket", dict(bad))
    assert v["checkoutValid"] is False and v["basketIssuesText"]
    assert v["reservationStatus"] == "released"


def test_amend_then_succeed_and_amend_then_cancel():
    v = run("g10.checkout.check-basket", {"basket": {"apples": 9}, "leadTimeHours": 72})
    v["basket"] = {"apples": 5.0, "bread": 0}
    assert run("g10.checkout.check-basket", v)["checkoutValid"] is True
    v = run("g10.checkout.check-basket", {"basket": {"apples": 9}, "leadTimeHours": 72})
    assert run("g10.checkout.close", v)["checkoutStatus"] == "cancelled"


def test_cancel_before_payment_releases_reservation():
    v = run("g10.checkout.close", run("g10.checkout.check-basket", basket()))
    assert v["reservationStatus"] == "released" and v["reservationId"] is None


def test_decline_then_retry_succeeds_with_a_new_attempt():
    v = ordered("decline")
    assert run("g10.checkout.take-payment", v)["paymentStatus"] == "declined"
    retry_choice(v)
    assert run("g10.checkout.take-payment", v)["paymentStatus"] == "succeeded"
    assert v["paymentReference"].endswith("-2")
    assert complete(v)["checkoutStatus"] == "paid"


def test_decline_then_cancel_releases_and_cannot_be_finalised():
    v = run("g10.checkout.take-payment", ordered("decline"))
    with pytest.raises(JobFailure):
        run("g10.checkout.finalise-order", dict(v))
    run("g10.checkout.close", v)
    assert (v["checkoutStatus"], v["reservationStatus"]) == ("cancelled", "released")


def test_old_decline_cannot_cancel_a_newer_unresolved_attempt():
    v = run("g10.checkout.take-payment", ordered("decline"))
    retry_choice(v)
    with pytest.raises(JobFailure):
        run("g10.checkout.close", v)


def test_outage_retries_then_raises_bpmn_error_then_recovers_same_attempt():
    v = ordered("outage")
    for left in (3, 2):
        with pytest.raises(JobFailure) as failure:
            run("g10.checkout.take-payment", v, retries=left)
        assert failure.value.retries == left - 1
    with pytest.raises(JobError) as error:
        run("g10.checkout.take-payment", v, retries=1)
    assert error.value.error_code == workers.PAYMENT_REVIEW
    attempt = v["paymentAttemptId"]
    v.update(paymentRecoveryReady=True, paymentInvestigationNote="Provider checked")
    assert run("g10.checkout.take-payment", v)["paymentReference"] == f"mock-{attempt}"
    assert v["paymentRecoveryReady"] is False


def test_outage_with_blank_note_returns_to_investigation():
    v = ordered("outage")
    v.update(paymentRecoveryReady=True, paymentInvestigationNote="   ")
    with pytest.raises(JobError):
        run("g10.checkout.take-payment", v, retries=1)


@pytest.mark.parametrize("scenario", ["uncertain", "provider-said-something-odd", "", False, 0, ["outage"], {"a": 1}])
def test_unknown_outcome_never_completes_or_cancels(scenario):
    v = ordered(scenario)
    v.update(paymentRecoveryReady=True, paymentInvestigationNote="Still no answer")
    with pytest.raises(JobError):
        run("g10.checkout.take-payment", v)
    assert "paymentStatus" not in v and not workers.PAYMENTS
    with pytest.raises(JobFailure):
        run("g10.checkout.close", dict(v))


def test_duplicate_payment_job_returns_the_first_result():
    v = ordered()
    first = dict(run("g10.checkout.take-payment", v))
    again = run("g10.checkout.take-payment", {**v, "demoScenario": "uncertain"})
    assert again["paymentReference"] == first["paymentReference"] and len(workers.PAYMENTS) == 1
    with pytest.raises(JobFailure):
        run("g10.checkout.take-payment", {**first, "totalAmountMinor": 1})


@pytest.mark.parametrize("job_type", [
    "g10.checkout.create-order", "g10.checkout.take-payment",
    "g10.checkout.finalise-order", "g10.checkout.notify-producers", "g10.checkout.confirm-customer",
])
def test_out_of_order_steps_raise_an_incident(job_type):
    with pytest.raises(JobFailure) as failure:
        run(job_type, {})
    assert failure.value.retries == 0


# --- inventory, arrangements, settlement handoff and commission ---

def paid(scenario="success"):
    v = ordered(scenario)
    run("g10.checkout.take-payment", v)
    return v


def test_stock_is_reduced_exactly_once_per_finalised_order():
    v = paid()
    before_finalise = dict(v)
    assert workers.STOCK == {"apples": 5, "bread": 8}  # paying alone changes nothing
    run("g10.checkout.finalise-order", v)
    assert workers.STOCK == v["stockRemaining"] == {"apples": 3, "bread": 7}
    again = run("g10.checkout.finalise-order", before_finalise)  # job delivered twice
    assert workers.STOCK == {"apples": 3, "bread": 7}
    assert again["producerOrders"] == v["producerOrders"]


def test_cancelled_and_declined_orders_leave_stock_alone():
    run("g10.checkout.close", run("g10.checkout.check-basket", basket()))
    run("g10.checkout.close", paid("decline"))
    assert workers.STOCK == {"apples": 5, "bread": 8}


def test_later_basket_sees_the_reduced_stock():
    complete(paid())
    v = run("g10.checkout.check-basket", {"basket": {"apples": 4}, "leadTimeHours": 72})
    assert v["checkoutValid"] is False and "from 0 to 3" in v["basketIssuesText"]


def test_paid_order_without_enough_stock_raises_incident_and_changes_nothing():
    v = paid()
    workers.STOCK["bread"] = 0
    with pytest.raises(JobFailure):
        run("g10.checkout.finalise-order", v)
    assert workers.STOCK == {"apples": 5, "bread": 0} and not workers.FINALISED


def test_each_producer_arrangement_is_in_summary_and_own_notice():
    v = run("g10.checkout.check-basket", {"basket": {"apples": 1, "bread": 1}, "leadTimeHours": 48})
    for producer in ("Orchard", "Bakery"):
        assert f"Collect from {producer}, 48 hours after ordering" in v["quoteSummary"]
    notices = complete(paid())["producerNotifications"]
    for notice in notices:
        assert notice["collectionArrangement"].startswith(f"Collect from {notice['producerId']},")
        assert notice["collectionLeadTimeHours"] == 72 and len(notice["items"]) == 1


def test_payment_date_is_utc_stable_and_handed_to_settlement():
    v = paid()
    first = v["paymentDate"]
    assert datetime.fromisoformat(first).utcoffset() == timedelta(0)
    assert run("g10.checkout.take-payment", dict(v))["paymentDate"] == first
    complete(v)
    assert {line["paymentDate"] for line in v["producerOrders"]} == {first}
    workers.PAYMENTS.clear()  # the next order reuses the same test instance ID
    assert run("g10.checkout.take-payment", ordered("decline"))["paymentDate"] is None


def test_producer_amounts_and_five_percent_commission_add_up_for_every_basket():
    for apples in range(6):
        for bread in range(9):
            if not apples and not bread:
                continue
            quote = workers.check_basket(
                {"basket": {"apples": apples, "bread": bread}, "leadTimeHours": 72},
                "x")["quotedOrder"]
            lines = quote["producerOrders"]
            assert (sum(l["grossMinor"] for l in lines) == quote["totalAmountMinor"]
                    == 600 * apples + 400 * bread)
            for line in lines:
                assert line["commissionMinor"] * 20 == line["grossMinor"]  # exactly 5%
                assert line["netMinor"] + line["commissionMinor"] == line["grossMinor"]


# --- consistency between the model, forms and code ---

def test_job_types_and_error_code_match_the_bpmn():
    assert set(re.findall(r'taskDefinition type="([^"]+)"', BPMN)) == set(workers.HANDLERS)
    assert f'errorCode="{workers.PAYMENT_REVIEW}"' in BPMN


def test_register_workers_registers_all_seven():
    registered = []
    client = SimpleNamespace(
        create_job_worker=lambda **kw: registered.append(kw["config"].job_type))
    workers.register_workers(client)
    assert sorted(registered) == sorted(workers.HANDLERS) and len(registered) == 7


def test_forms_are_linked_and_choice_values_match_bpmn_expressions():
    forms = [json.loads(p.read_text(encoding="utf-8")) for p in CHECKOUT.glob("*.form")]
    assert {f["id"] for f in forms} == set(re.findall(r'formId="([^"]+)"', BPMN))
    expressions = BPMN.replace("&#34;", '"').replace("&quot;", '"')
    for form in forms:
        for field in form["components"]:
            if "values" in field:
                key = field["key"]
                compared = set(re.findall(rf'{key} = "([^"]+)"', expressions))
                offered = {v["value"] for v in field["values"]}
                assert compared and compared <= offered, (key, compared, offered)
