# T5: Decline then retry - PASS

Process instance `2251799871406742`, `g10_Process_Checkout` version 1, started 2026-12-05T10:04:28Z, captured 2026-12-05T10:04:52Z.
User tasks were completed through the Camunda REST API (Python SDK), not through the Tasklist UI.

## Input
```json
{"basket":{"apples":1,"bread":1},"leadTimeHours":72,"demoScenario":"decline"}
```

## User tasks completed
| Element | Linked form | Variables submitted |
|---|---|---|
| ReviewOrder | g10_checkout_review | `{"purchaseChoice":"confirm"}` |
| RetryPayment | g10_checkout_retry | `{"retryChoice":"retry"}` |

## Expected versus actual
| Check | Expected | Actual | Result |
|---|---|---|---|
| instance state | `"COMPLETED"` | `"COMPLETED"` | Pass |
| incidents | `0` | `0` | Pass |
| take-payment job activations | `2` | `2` | Pass |
| paymentAttemptNo | `2` | `2` | Pass |
| paymentAttemptId suffix | `"-2"` | `"-2"` | Pass |
| checkoutStatus | `"paid"` | `"paid"` | Pass |
| paymentStatus | `"succeeded"` | `"succeeded"` | Pass |
| totalAmountMinor | `1000` | `1000` | Pass |
| reservationStatus | `"sold"` | `"sold"` | Pass |
| stockRemaining | `{"apples":4,"bread":7}` | `{"apples":4,"bread":7}` | Pass |
| order finalised | `true` | `true` | Pass |
| checkout cancelled | `false` | `false` | Pass |
| commission per producer (pence) | `[30,20]` | `[30,20]` | Pass |
| net per producer (pence) | `[570,380]` | `[570,380]` | Pass |
| paymentDate on every line | `true` | `true` | Pass |
| producers notified | `["Orchard","Bakery"]` | `["Orchard","Bakery"]` | Pass |
| paymentMethodRef after retry | `"mock-retry-card"` | `"mock-retry-card"` | Pass |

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
| 9 | TakePayment | COMPLETED |
| 10 | PaymentStatus | COMPLETED |
| 11 | RetryPayment | COMPLETED |
| 12 | Retry | COMPLETED |
| 13 | MergePayment | COMPLETED |
| 14 | TakePayment | COMPLETED |
| 15 | PaymentStatus | COMPLETED |
| 16 | FinaliseOrder | COMPLETED |
| 17 | NotifyProducers | COMPLETED |
| 18 | ConfirmCustomer | COMPLETED |
| 19 | Completed | COMPLETED |

## Worker job log
```
2026-12-05 10:04:34.820 UTC  g10.checkout.check-basket for instance 2251799871406742
2026-12-05 10:04:39.485 UTC  g10.checkout.create-order for instance 2251799871406742
2026-12-05 10:04:39.676 UTC  g10.checkout.take-payment for instance 2251799871406742
2026-12-05 10:04:41.861 UTC  g10.checkout.take-payment for instance 2251799871406742
2026-12-05 10:04:42.023 UTC  g10.checkout.finalise-order for instance 2251799871406742
2026-12-05 10:04:42.166 UTC  g10.checkout.notify-producers for instance 2251799871406742
2026-12-05 10:04:42.321 UTC  g10.checkout.confirm-customer for instance 2251799871406742
```

## Variables (engine)
```json
{
  "demoScenario": "decline",
  "checkoutStatus": "paid",
  "paymentStatus": "succeeded",
  "paymentAttemptId": "order-2251799871406742-2",
  "paymentAttemptNo": 2,
  "paymentMethodRef": "mock-retry-card",
  "declinedAttemptId": null,
  "retryPayment": true,
  "paymentRecoveryReady": false,
  "paymentReference": "mock-order-2251799871406742-2",
  "paymentDate": "2026-12-05T10:04:41+00:00",
  "reservationStatus": "sold",
  "totalAmountMinor": 1000,
  "stockRemaining": {
    "apples": 4,
    "bread": 7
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
      "orderId": "order-2251799871406742",
      "paymentReference": "mock-order-2251799871406742-2",
      "paymentDate": "2026-12-05T10:04:41+00:00",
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
      "orderId": "order-2251799871406742",
      "paymentReference": "mock-order-2251799871406742-2",
      "paymentDate": "2026-12-05T10:04:41+00:00",
      "settlementStatus": "paid-awaiting-settlement"
    }
  ],
  "producerNotifications": [
    {
      "producerId": "Orchard",
      "orderId": "order-2251799871406742",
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
      "orderId": "order-2251799871406742",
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
