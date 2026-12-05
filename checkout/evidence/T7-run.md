# T7: Outage then recovery - PASS

Process instance `2251799871406941`, `g10_Process_Checkout` version 1, started 2026-12-05T10:04:52Z, captured 2026-12-05T10:05:14Z.
User tasks were completed through the Camunda REST API (Python SDK), not through the Tasklist UI.

## Input
```json
{"basket":{"apples":1,"bread":1},"leadTimeHours":72,"demoScenario":"outage"}
```

## User tasks completed
| Element | Linked form | Variables submitted |
|---|---|---|
| ReviewOrder | g10_checkout_review | `{"purchaseChoice":"confirm"}` |
| InvestigatePayment | g10_checkout_payment_review | `{"investigationNote":"Test run: provider checked, no charge recorded.","recoveryChoice":"ready"}` |

## Expected versus actual
| Check | Expected | Actual | Result |
|---|---|---|---|
| instance state | `"COMPLETED"` | `"COMPLETED"` | Pass |
| incidents | `0` | `0` | Pass |
| take-payment job activations | `4` | `4` | Pass |
| paymentAttemptNo | `1` | `1` | Pass |
| paymentAttemptId suffix | `"-1"` | `"-1"` | Pass |
| checkoutStatus | `"paid"` | `"paid"` | Pass |
| paymentStatus | `"succeeded"` | `"succeeded"` | Pass |
| totalAmountMinor | `1000` | `1000` | Pass |
| reservationStatus | `"sold"` | `"sold"` | Pass |
| stockRemaining | `{"apples":3,"bread":6}` | `{"apples":3,"bread":6}` | Pass |
| order finalised | `true` | `true` | Pass |
| checkout cancelled | `false` | `false` | Pass |
| commission per producer (pence) | `[30,20]` | `[30,20]` | Pass |
| net per producer (pence) | `[570,380]` | `[570,380]` | Pass |
| paymentDate on every line | `true` | `true` | Pass |
| producers notified | `["Orchard","Bakery"]` | `["Orchard","Bakery"]` | Pass |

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
| 13 | TakePayment | COMPLETED |
| 14 | PaymentStatus | COMPLETED |
| 15 | FinaliseOrder | COMPLETED |
| 16 | NotifyProducers | COMPLETED |
| 17 | ConfirmCustomer | COMPLETED |
| 18 | Completed | COMPLETED |

## Worker job log
```
2026-12-05 10:04:52.931 UTC  g10.checkout.check-basket for instance 2251799871406941
2026-12-05 10:04:55.464 UTC  g10.checkout.create-order for instance 2251799871406941
2026-12-05 10:04:55.596 UTC  g10.checkout.take-payment for instance 2251799871406941
2026-12-05 10:04:58.386 UTC  g10.checkout.take-payment for instance 2251799871406941
2026-12-05 10:05:01.347 UTC  g10.checkout.take-payment for instance 2251799871406941
2026-12-05 10:05:04.051 UTC  g10.checkout.take-payment for instance 2251799871406941
2026-12-05 10:05:04.187 UTC  g10.checkout.finalise-order for instance 2251799871406941
2026-12-05 10:05:04.298 UTC  g10.checkout.notify-producers for instance 2251799871406941
2026-12-05 10:05:04.406 UTC  g10.checkout.confirm-customer for instance 2251799871406941
```

## Variables (engine)
```json
{
  "demoScenario": "outage",
  "checkoutStatus": "paid",
  "paymentStatus": "succeeded",
  "paymentAttemptId": "order-2251799871406941-1",
  "paymentAttemptNo": 1,
  "paymentMethodRef": "mock-card",
  "declinedAttemptId": null,
  "paymentRecoveryReady": false,
  "paymentInvestigationNote": "Test run: provider checked, no charge recorded.",
  "paymentReference": "mock-order-2251799871406941-1",
  "paymentDate": "2026-12-05T10:05:04+00:00",
  "reservationStatus": "sold",
  "totalAmountMinor": 1000,
  "stockRemaining": {
    "apples": 3,
    "bread": 6
  },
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
      "collectionArrangement": "Collect from Orchard, 72 hours after ordering",
      "orderId": "order-2251799871406941",
      "paymentReference": "mock-order-2251799871406941-1",
      "paymentDate": "2026-12-05T10:05:04+00:00",
      "settlementStatus": "paid-awaiting-settlement"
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
      "collectionArrangement": "Collect from Bakery, 72 hours after ordering",
      "orderId": "order-2251799871406941",
      "paymentReference": "mock-order-2251799871406941-1",
      "paymentDate": "2026-12-05T10:05:04+00:00",
      "settlementStatus": "paid-awaiting-settlement"
    }
  ],
  "producerNotifications": [
    {
      "producerId": "Orchard",
      "orderId": "order-2251799871406941",
      "collectionArrangement": "Collect from Orchard, 72 hours after ordering",
      "collectionLeadTimeHours": 72,
      "items": [
        {
          "item": "Apple boxes",
          "quantity": 1
        }
      ],
      "status": "simulated"
    },
    {
      "producerId": "Bakery",
      "orderId": "order-2251799871406941",
      "collectionArrangement": "Collect from Bakery, 72 hours after ordering",
      "collectionLeadTimeHours": 72,
      "items": [
        {
          "item": "Bread loaves",
          "quantity": 1
        }
      ],
      "status": "simulated"
    }
  ],
  "confirmationStatus": "simulated"
}
```
