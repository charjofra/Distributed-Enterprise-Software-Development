# T2: Invalid basket, amended - PASS

Process instance `6755399497801486`, `g10_Process_Checkout` version 1, started 2026-12-05T10:12:41Z, captured 2026-12-05T10:13:05Z.
User tasks were completed through the Camunda REST API (Python SDK), not through the Tasklist UI.

## Input
```json
{"basket":{"apples":9,"bread":1},"leadTimeHours":72,"demoScenario":"success"}
```

## User tasks completed
| Element | Linked form | Variables submitted |
|---|---|---|
| AmendBasket | g10_checkout_amend | `{"amendChoice":"recheck","applesQty":5,"breadQty":1,"fulfilmentHours":72}` |
| ReviewOrder | g10_checkout_review | `{"purchaseChoice":"confirm"}` |

## Expected versus actual
| Check | Expected | Actual | Result |
|---|---|---|---|
| instance state | `"COMPLETED"` | `"COMPLETED"` | Pass |
| incidents | `0` | `0` | Pass |
| invalid basket sent to amend | `true` | `true` | Pass |
| basket after amendment | `{"apples":5,"bread":1}` | `{"apples":5,"bread":1}` | Pass |
| checkoutValid after recheck | `true` | `true` | Pass |
| checkoutStatus | `"paid"` | `"paid"` | Pass |
| totalAmountMinor | `3400` | `3400` | Pass |
| commission per producer (pence) | `[150,20]` | `[150,20]` | Pass |
| net per producer (pence) | `[2850,380]` | `[2850,380]` | Pass |
| stockRemaining | `{"apples":0,"bread":7}` | `{"apples":0,"bread":7}` | Pass |

## Element history (engine)
| # | Element | State |
|---|---|---|
| 1 | Start | COMPLETED |
| 2 | MergeCheckBasket | COMPLETED |
| 3 | CheckBasket | COMPLETED |
| 4 | BasketValid | COMPLETED |
| 5 | AmendBasket | COMPLETED |
| 6 | Continue | COMPLETED |
| 7 | MergeCheckBasket | COMPLETED |
| 8 | CheckBasket | COMPLETED |
| 9 | BasketValid | COMPLETED |
| 10 | ReviewOrder | COMPLETED |
| 11 | Confirmed | COMPLETED |
| 12 | CreateOrder | COMPLETED |
| 13 | MergePayment | COMPLETED |
| 14 | TakePayment | COMPLETED |
| 15 | PaymentStatus | COMPLETED |
| 16 | FinaliseOrder | COMPLETED |
| 17 | NotifyProducers | COMPLETED |
| 18 | ConfirmCustomer | COMPLETED |
| 19 | Completed | COMPLETED |

## Worker job log
```
2026-12-05 10:12:49.259 UTC  g10.checkout.check-basket for instance 6755399497801486
2026-12-05 10:12:52.310 UTC  g10.checkout.check-basket for instance 6755399497801486
2026-12-05 10:12:54.709 UTC  g10.checkout.create-order for instance 6755399497801486
2026-12-05 10:12:54.841 UTC  g10.checkout.take-payment for instance 6755399497801486
2026-12-05 10:12:55.031 UTC  g10.checkout.finalise-order for instance 6755399497801486
2026-12-05 10:12:55.186 UTC  g10.checkout.notify-producers for instance 6755399497801486
2026-12-05 10:12:55.300 UTC  g10.checkout.confirm-customer for instance 6755399497801486
```

## Variables (engine)
```json
{
  "demoScenario": "success",
  "checkoutStatus": "paid",
  "paymentStatus": "succeeded",
  "paymentAttemptId": "order-6755399497801486-1",
  "paymentAttemptNo": 1,
  "paymentMethodRef": "mock-card",
  "declinedAttemptId": null,
  "paymentRecoveryReady": false,
  "paymentReference": "mock-order-6755399497801486-1",
  "paymentDate": "2026-12-05T10:12:54+00:00",
  "reservationStatus": "sold",
  "totalAmountMinor": 3400,
  "stockRemaining": {
    "apples": 0,
    "bread": 7
  },
  "producerOrders": [
    {
      "producerId": "Orchard",
      "itemId": "apples",
      "item": "Apple boxes",
      "quantity": 5,
      "grossMinor": 3000,
      "commissionMinor": 150,
      "netMinor": 2850,
      "collectionLeadTimeHours": 72,
      "collectionArrangement": "Collect from Orchard, 72 hours after ordering",
      "orderId": "order-6755399497801486",
      "paymentReference": "mock-order-6755399497801486-1",
      "paymentDate": "2026-12-05T10:12:54+00:00",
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
      "orderId": "order-6755399497801486",
      "paymentReference": "mock-order-6755399497801486-1",
      "paymentDate": "2026-12-05T10:12:54+00:00",
      "settlementStatus": "paid-awaiting-settlement"
    }
  ],
  "producerNotifications": [
    {
      "producerId": "Orchard",
      "orderId": "order-6755399497801486",
      "collectionArrangement": "Collect from Orchard, 72 hours after ordering",
      "collectionLeadTimeHours": 72,
      "items": [
        {
          "item": "Apple boxes",
          "quantity": 5
        }
      ],
      "status": "simulated"
    },
    {
      "producerId": "Bakery",
      "orderId": "order-6755399497801486",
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
  "confirmationStatus": "simulated",
  "basket": {
    "apples": 5,
    "bread": 1
  },
  "checkoutValid": true,
  "basketIssuesText": "",
  "purchaseConfirmed": true,
  "continueCheckout": true,
  "quoteSummary": "5 x Apple boxes from Orchard: £30.00\n1 x Bread loaves from Bakery: £4.00\nCollect from Orchard, 72 hours after ordering\nCollect from Bakery, 72 hours after ordering\nTotal: £34.00",
  "orderId": "order-6755399497801486",
  "reservationId": "reserve-6755399497801486"
}
```
