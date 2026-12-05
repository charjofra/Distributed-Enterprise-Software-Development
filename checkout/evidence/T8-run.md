# T8: Uncertain outcome - PASS

Process instance `4503599684121004`, `g10_Process_Checkout` version 1, started 2026-12-05T10:05:14Z, captured 2026-12-05T10:05:29Z.
User tasks were completed through the Camunda REST API (Python SDK), not through the Tasklist UI.

## Input
```json
{"basket":{"apples":1,"bread":1},"leadTimeHours":72,"demoScenario":"uncertain"}
```

## User tasks completed
| Element | Linked form | Variables submitted |
|---|---|---|
| ReviewOrder | g10_checkout_review | `{"purchaseChoice":"confirm"}` |
| InvestigatePayment | g10_checkout_payment_review | `{"investigationNote":"Test run: provider checked, no charge recorded.","recoveryChoice":"ready"}` |

## Expected versus actual
| Check | Expected | Actual | Result |
|---|---|---|---|
| instance state | `"ACTIVE"` | `"ACTIVE"` | Pass |
| incidents | `0` | `0` | Pass |
| take-payment job activations | `2` | `2` | Pass |
| paymentAttemptNo | `1` | `1` | Pass |
| paymentAttemptId suffix | `"-1"` | `"-1"` | Pass |
| checkoutStatus | `"payment-pending"` | `"payment-pending"` | Pass |
| paymentStatus | `null` | `null` | Pass |
| totalAmountMinor | `1000` | `1000` | Pass |
| reservationStatus | `"held"` | `"held"` | Pass |
| stockRemaining | `null` | `null` | Pass |
| order finalised | `false` | `false` | Pass |
| checkout cancelled | `false` | `false` | Pass |
| task left open | `"InvestigatePayment"` | `"InvestigatePayment"` | Pass |

## Element history (engine)
| # | Element | State |
|---|---|---|
| 1 | Start | COMPLETED |
| 2 | MergeCheckBasket | COMPLETED |
| 3 | CheckBasket | COMPLETED |
| 4 | BasketValid | COMPLETED |
| 5 | ReviewOrder | COMPLETED |
| 6 | Confirmed | COMPLETED |
| 7 | CreateOrder | COMPLETED |
| 8 | MergePayment | COMPLETED |
| 9 | TakePayment | TERMINATED |
| 10 | PaymentProblem | COMPLETED |
| 11 | InvestigatePayment | COMPLETED |
| 12 | MergePayment | COMPLETED |
| 13 | TakePayment | TERMINATED |
| 14 | PaymentProblem | COMPLETED |
| 15 | InvestigatePayment | ACTIVE |

## Worker job log
```
2026-12-05 10:05:14.924 UTC  g10.checkout.check-basket for instance 4503599684121004
2026-12-05 10:05:17.102 UTC  g10.checkout.create-order for instance 4503599684121004
2026-12-05 10:05:17.231 UTC  g10.checkout.take-payment for instance 4503599684121004
2026-12-05 10:05:19.443 UTC  g10.checkout.take-payment for instance 4503599684121004
```

## Variables (engine)
```json
{
  "demoScenario": "uncertain",
  "checkoutStatus": "payment-pending",
  "paymentAttemptId": "order-4503599684121004-1",
  "paymentAttemptNo": 1,
  "paymentMethodRef": "mock-card",
  "paymentRecoveryReady": true,
  "paymentInvestigationNote": "Test run: provider checked, no charge recorded.",
  "reservationStatus": "held",
  "totalAmountMinor": 1000,
  "producerOrders": [
    {
      "producerId": "Orchard",
      "itemId": "apples",
      "item": "Apple boxes",
      "quantity": 1,
      "grossMinor": 600,
      "commissionMinor": 30,
      "netMinor": 570,
      "collectionLeadTimeHours": 72,
      "collectionArrangement": "Collect from Orchard, 72 hours after ordering"
    },
    {
      "producerId": "Bakery",
      "itemId": "bread",
      "item": "Bread loaves",
      "quantity": 1,
      "grossMinor": 400,
      "commissionMinor": 20,
      "netMinor": 380,
      "collectionLeadTimeHours": 72,
      "collectionArrangement": "Collect from Bakery, 72 hours after ordering"
    }
  ]
}
```
