# Multi-Vendor Checkout (DESD Task 1)

Process ID `g10_Process_Checkout`. Camunda 8.9 (teaching cluster 8.9.30). Shared cluster: process, form and job names carry the group prefix `g10`. All stock, payments and notifications are **simulated**.

**Status:** deployed to the teaching cluster (version 1). **The five main business outcomes passed on Camunda: success (T1), amended basket (T2), cancellation (T4), decline and retry (T5) and payment problem (T7-T9).** The other scenarios are covered by mocked tests only.

| File | Purpose |
|---|---|
| `multivendor-checkout.bpmn` | Executable process |
| `checkout-*.form` | `g10_checkout_amend`, `g10_checkout_review`, `g10_checkout_retry`, `g10_checkout_payment_review` |
| `python/main.py`, `python/workers.py` | One worker application, seven job types (six service tasks and one send task) |
| `python/test_workers.py` | Mocked tests |
| `module-alignment.md` | Teaching and assessment traceability |

## Roles
- **Customer:** amends the basket, confirms the order, chooses retry or cancel after a decline.
- **Marketplace (BRFN):** checks stock, creates the order, takes payment, records producer shares, notifies.
- **Finance / support:** investigates a payment with no confirmed result.
- **Producers:** receive only their own paid order lines. Fulfilment is outside this process.
- **Payment provider:** external, simulated here.

## Deploy (Camunda SaaS, Web Modeler)
1. In the team's Web Modeler project, create a process application and upload the BPMN and all four forms.
2. Open each user task and check its linked form. The forms use *deployment* binding, so deploy them together with the diagram.
3. Deploy to the teaching cluster. This is a shared environment: agree it with the team first.

## Run the worker (Git Bash, Python 3.10 or later)
Create an API client in the cluster (Orchestration Cluster API scope), download its environment file into `python/` as `credentials-env.sh`. Git ignores it. **Never commit it.**

```bash
cd checkout/python
python -m venv .venv
source .venv/Scripts/activate        # macOS/Linux: .venv/bin/activate
python -m pip install -r requirements.txt
source ./credentials-env.sh
export CAMUNDA_REST_ADDRESS="${ZEEBE_REST_ADDRESS:-$CAMUNDA_REST_ADDRESS}"
export CAMUNDA_CLIENT_ID="${CAMUNDA_CLIENT_ID:-$ZEEBE_CLIENT_ID}"
export CAMUNDA_CLIENT_SECRET="${CAMUNDA_CLIENT_SECRET:-$ZEEBE_CLIENT_SECRET}"
export CAMUNDA_AUTH_STRATEGY=OAUTH
python main.py
```

Connection problems seen on the teaching cluster:

| Symptom | Cause and action |
|---|---|
| `Error polling: Expecting value: line 1 column 1` | The cluster REST API returned an empty HTTP 503 because the cluster was paused. Resume it |
| `CERTIFICATE_VERIFY_FAILED` | Antivirus HTTPS scanning. Run `python -m pip install truststore`, then `python -c "import truststore, runpy; truststore.inject_into_ssl(); runpy.run_path('main.py', run_name='__main__')"`. Do not disable certificate checking |

Tests: `python -m pip install -r requirements-test.txt && python -m pytest -q`

## Start an instance
Start an instance of the deployed version with these variables, then work the tasks in Tasklist and watch Operate. Web Modeler's **Deploy & run** window may warn that the linked forms are externally referenced; in that case do not redeploy only the diagram. Start the existing version through the REST API or SDK, or redeploy the whole process application.

```json
{"basket": {"apples": 1, "bread": 1}, "leadTimeHours": 72, "demoScenario": "success"}
```

Stock starts at 5 apple boxes and 8 loaves and **goes down with each completed order**. Restarting the worker resets it. That also clears the payment memory, so restart only when no instance is mid-payment.

| `demoScenario` | Simulates |
|---|---|
| `success` (default) | Payment approved |
| `decline` | First attempt declined |
| `outage` | Provider unavailable until investigated |
| `uncertain` | Outcome stays unknown, even after investigation |
| any other value | Unrecognised provider response |

For an invalid basket use `"basket": {"apples": 9, "bread": 1}`.

## Test matrix
"Mocked" means the callbacks were run with fake jobs. It does not exercise gateways, forms or the boundary event; only a Camunda run does.

| ID | Scenario | Input / action | Expected | Mocked | Camunda |
|---|---|---|---|---|---|
| T1 | Success | sample above; confirm | `checkoutStatus=paid`, two producers, £10.00 | Pass | **Pass** 2026-12-02, instance 2251799870674533 |
| T2 | Invalid then amended | 9 apples; recheck with 5 | Review task appears | Pass | **Pass** 2026-12-05, instance 6755399497801486 |
| T3 | Invalid then cancelled | 9 apples; cancel | `cancelled`, reservation `released` | Pass | Not run |
| T4 | Cancel before payment | cancel at review | `cancelled`, `released` | Pass | **Pass** 2026-12-05, instance 2251799871408472 |
| T5 | Decline then retry | `decline`; retry | New attempt `-2`, paid | Pass | **Pass** 2026-12-05, instance 2251799871406742 |
| T6 | Decline then cancel | `decline`; cancel | `cancelled`, never finalised | Pass | Not run |
| T7 | Outage then recovery | `outage`; add note, recheck | Two job retries, investigation task, same attempt succeeds | Pass | **Pass** 2026-12-05, instance 2251799871406941 |
| T8 | Uncertain outcome | `uncertain` | Investigation task again after each recheck | Pass | **Pass** 2026-12-05, instance 4503599684121004 |
| T9 | Unrecognised response | `demoScenario: "x"` | Investigation task, no gateway incident | Pass | **Pass** 2026-12-05, instance 4503599684121122 |
| T10 | Duplicate payment job | same attempt twice | First result returned, one charge | Pass | Not run |
| T11 | Malformed input | missing or wrong-typed basket | Amend task, worker keeps running | Pass | Not run |
| T12 | Step out of order | job without prerequisites | Incident | Pass | Not run |
| T13 | Inventory update | finalise; repeat the job | Stock reduced once; `stockRemaining` set | Pass | Not run |
| T14 | Arrangements | any valid basket | Per producer in the summary and its own notice | Pass | Not run |
| T15 | Settlement fields | successful order | `paymentDate` (UTC) on every line | Pass | Not run |
| T16 | Commission | every valid quantity pair | 5% per producer; net + commission = gross | Pass | Not run |

43 mocked tests passed on 2026-12-02 (Python 3.15, SDK 9.0.6). A separate check ran the real SDK workers against a local stub of the job API (not a Camunda engine): completion, retry with backoff, BPMN error and incident calls were sent as expected.

Engine records are in `evidence/`: `T1-engine-readback.txt` and `T2`, `T4`, `T5`, `T7`, `T8`, `T9` run reports. T1 was started through the Python SDK and its review task was completed manually in Tasklist; in the other six, user tasks were completed through the REST API, so their forms have not been exercised in the Tasklist UI. T8 and T9 are unresolved by design: they were left waiting at the investigation task and cancelled on 2026-12-05, after evidence capture. A first T4 attempt (instance 6755399497801653) went to the amend task because T2 had used all apple stock; it was also cancelled and is not counted as a test.

## Screenshots
Captured from Operate and Tasklist on 2026-12-05, in `evidence/screenshots/`.

| File | Shows |
|---|---|
| `T1-success-path.png`, `T2-amend-path.png`, `T4-cancel-path.png`, `T5-decline-retry-path.png`, `T7-outage-recovery-path.png` | Executed path and instance history |
| `T1-success-variables.png`, `T2-amend-variables.png`, `T4-cancel-variables.png`, `T5-decline-retry-variables.png`, `T7-outage-recovery-variables.png` | Process variables and payment outcome |
| `T1-success-producer-orders.png`, `T2-amend-producer-orders.png` | Per-producer gross, commission and net |
| `T1-success-producer-notifications.png` | Per-producer simulated notices |
| `form-amend-open.png`, `form-investigation-open.png` | Open tasks, viewed and not submitted |
| `form-review-completed.png`, `form-retry-completed.png` | Completed tasks. The retry task was completed through the API; its payment result field is blank in this later view because the successful second attempt cleared `declineReason` |

## Job contracts

| Job type | Reads | Writes |
|---|---|---|
| `g10.checkout.check-basket` | `basket`, `leadTimeHours` (`checkoutId` is taken from the process instance key) | `checkoutId`, `checkoutValid`, `basketIssuesText`, `applesQty`, `breadQty`, `fulfilmentHours`, `quotedOrder`, `quoteId`, `quoteSummary` (includes each collection arrangement), `reservationId`, `reservationStatus` |
| `g10.checkout.create-order` | `checkoutId`, `quotedOrder`, `quoteId`, `acceptedQuoteId`, `reservationStatus` | `orderId`, `producerOrders`, `currency`, `totalAmountMinor`, `checkoutStatus`, `paymentAttemptId`, `paymentAttemptNo` |
| `g10.checkout.take-payment` | `paymentAttemptId`, `paymentAttemptNo`, `paymentMethodRef`, `totalAmountMinor`, `reservationStatus`, `demoScenario`, `paymentRecoveryReady`, `paymentInvestigationNote` | `paymentStatus`, `paymentReference`, `declineReason`, `declinedAttemptId`, `paymentRecoveryReady`, `paymentDate` |
| `g10.checkout.close` | `orderId`, `paymentStatus`, `declinedAttemptId`, `paymentAttemptId` | `checkoutStatus`, `reservationStatus`, `reservationId` |
| `g10.checkout.finalise-order` | `paymentStatus`, `paymentReference`, `paymentDate`, `orderId`, `producerOrders` | `checkoutStatus`, `reservationStatus`, `producerOrders`, `stockRemaining` |
| `g10.checkout.notify-producers` | `checkoutStatus`, `producerOrders` | `producerNotifications` |
| `g10.checkout.confirm-customer` | `checkoutStatus`, `orderId` | `confirmationReference`, `confirmationStatus` |

Money is held in pence. Commission is 5% per line, rounded half up.

## Form fields

| Form | Fields (choice values) | Mapped by the BPMN to |
|---|---|---|
| `g10_checkout_amend` | `basketIssuesText`, `amendChoice` (`recheck`, `cancel`), `applesQty`, `breadQty`, `fulfilmentHours` | `continueCheckout`, `basket`, `leadTimeHours` |
| `g10_checkout_review` | `quoteSummary`, `purchaseChoice` (`confirm`, `cancel`) | `purchaseConfirmed`, `acceptedQuoteId`, `paymentMethodRef` |
| `g10_checkout_retry` | `declineReason`, `retryChoice` (`retry`, `cancel`) | `retryPayment`, `paymentAttemptId`, `paymentAttemptNo`, `paymentMethodRef` |
| `g10_checkout_payment_review` | `paymentAttemptId`, `investigationNote`, `recoveryChoice` (`ready`) | `paymentRecoveryReady`, `paymentInvestigationNote` |

## Gateways and mappings (FEEL)

| Gateway | Condition | Default flow |
|---|---|---|
| Basket valid? | `checkoutValid = true` | amend |
| Continue? | `continueCheckout = true` | cancel |
| Purchase confirmed? | `purchaseConfirmed = true` | cancel |
| Payment result? | `paymentStatus = "succeeded"` or `"declined"` | none; the worker returns only these two or raises the error |
| Retry payment? | `retryPayment = true` | cancel |

User task output mappings turn form answers into these variables, for example `purchaseConfirmed = (purchaseChoice = "confirm")`. Choosing retry sets `paymentAttemptId` to `orderId + "-" + string(paymentAttemptNo + 1)` before incrementing `paymentAttemptNo`. The error boundary event on **Take sandbox payment** catches `PAYMENT_REVIEW_REQUIRED`.

## Use Case 2 coverage (Task 1 Use Cases; Case Study v2)

| Requirement | Coverage |
|---|---|
| Browse or search, add to basket | Not in this process, which starts at checkout with a supplied basket |
| Check availability; ask to amend | Met |
| Identify producers; delivery or collection arrangements | Met for **collection only**, per producer. No delivery option, collection address or time slot |
| Review and confirm | Met |
| Order split into producer elements | Met: one record per product line; each demo producer has one product |
| Simulated payment; decline retry; service unavailable | Met |
| Confirm order, update inventory, notify producers | Met in simulation: in-memory stock, simulated notices |
| Producer amounts and 5% commission | Met |
| 48-hour minimum lead time | Met. The arrangement gives hours after ordering, not a clock time |

## Failure points and handling

| Failure | Handling |
|---|---|
| Bad or missing basket data | Business outcome: amend or cancel |
| Payment declined | Normal result; customer retries (new attempt) or cancels |
| Payment service unavailable | Job tried 3 times per visit to the payment task, then BPMN error `PAYMENT_REVIEW_REQUIRED` to investigation |
| Unknown or unrecognised result | BPMN error straight away; never retried blindly or cancelled |
| Same payment job delivered twice | Stored result returned for the attempt ID |
| Paid order but stock has run out meanwhile | Incident; stock unchanged. Needs a person (no refund route) |
| Step reached in an invalid state | Job failed with no retries (incident in Operate) |
| Unexpected code error in a worker | SDK fails the job and reduces retries; incident at zero |
| Worker not running | Jobs wait; start the worker |

No messages or correlation keys are used by this process. The message flows to producers and the payment provider are drawn for the model; the interactions themselves are simulated inside workers, so nothing is published.

## Handoff to weekly settlement (proposal, not yet agreed)
On success, `producerOrders` holds one record per line: `orderId`, `producerId`, `item`, `quantity`, `grossMinor`, `commissionMinor`, `netMinor`, `paymentReference`, `paymentDate`, `settlementStatus="paid-awaiting-settlement"`. Currency is GBP.

`paymentDate` is the UTC time the simulated payment succeeded, in ISO 8601 (for example `2026-12-03T10:15:00+00:00`). **Its name and meaning are a proposal, to be agreed with the settlement owner.**

Also to agree: where these records are stored (today they exist only as process variables), the week boundary, how refunds are represented, and that commission is taken from these values rather than recalculated.

**Minimal integration route (proposal):** settlement's "load eligible orders" step reads `producerOrders` from completed `g10_Process_Checkout` instances through the Camunda REST API (instance search, then variable search) and keeps lines with `settlementStatus="paid-awaiting-settlement"`. Checkout needs no change. A read-only trial on 2026-12-05 returned 8 lines from 4 paid orders: gross £64.00, commission £3.20, net £60.80. Settlement must record which orders it has paid, because checkout does not update that status. This relies on the cluster retaining instance data, so it suits the demonstration; Task 2 needs a persistent order store.

## Known limitations
- The payment memory is lost if the worker restarts. A real system needs durable records and the provider's idempotency key.
- Stock is in worker memory, resets on restart and assumes one worker process. A finalise job repeated after a restart could reduce stock again.
- Reservations are only variables: two checkouts can both be accepted for the last item, and the second to finalise raises an incident after payment. Reservations do not expire.
- Two demo products and two producers.
- No refunds or post-payment cancellation.
- A cancelled basket is only possible before payment or after a definite decline.
- Investigation has no "give up" route: an outcome that stays unknown stays open for Finance.
- User tasks are not restricted to roles.
- The amend form shows fixed maximum quantities (5 and 8); the remaining stock limit appears only in its validation message.
- If producer notification fails after payment, the order stays paid and the job needs fixing in Operate.

## Legal, ethical, social and professional points

| Issue | In this implementation | Needed for a real system |
|---|---|---|
| Data minimisation (UK GDPR) | No names, addresses or card data in variables; the worker's own log line holds job type and instance key; SDK failure logs also include job keys and attempt IDs. The free-text investigation note could receive personal data | Guidance on the note; retention rules |
| Payment security | Only mock payment references; credentials from the environment, never in Git | Provider-hosted card entry |
| Transparency | Itemised total and producers shown before confirmation; decline reason shown | Terms, delivery and refund information |
| Not charging twice | Attempt IDs; unknown outcomes go to a person | Durable idempotency |
| Producer fairness and accountability | Gross, commission and net recorded per line | Audit trail and statements |
| Accessibility | Standard Camunda Forms with labels; not tested against WCAG | Accessibility testing |
| Consumer rights | Cancel before payment | Statutory cancellation and refund handling, including perishable-goods exemptions (to be checked against current law) |

This is not a claim of legal compliance.

## AI use
- **Claude Code** wrote `workers.py` (adapting an earlier mock worker), `main.py` (following the tutorial), the tests and this documentation, changed one value in `g10_checkout_retry` (`Retry` to `retry`), added the `g10` name prefix and set the 8.9 target version in the BPMN and forms.
- **Claude Code** also started T1, ran T2, T4, T5, T7, T8 and T9 on the cluster by script, and produced the engine records in `evidence/`.
- **OpenAI Codex** reviewed an earlier version of the implementation; later changes have not had that review.
- **BPMN and forms:** *Pending author confirmation of any other tools used and how.*
- The module tutor gave written permission for AI use with BPMN and forms; the author holds the evidence.
