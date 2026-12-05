# T4: Cancel before payment - PASS

Process instance `2251799871408472`, `g10_Process_Checkout` version 1, started 2026-12-05T10:13:37Z, captured 2026-12-05T10:13:59Z.
User tasks were completed through the Camunda REST API (Python SDK), not through the Tasklist UI.

## Input
```json
{"basket":{"apples":1,"bread":1},"leadTimeHours":72,"demoScenario":"success"}
```

## User tasks completed
| Element | Linked form | Variables submitted |
|---|---|---|
| ReviewOrder | g10_checkout_review | `{"purchaseChoice":"cancel"}` |

## Expected versus actual
| Check | Expected | Actual | Result |
|---|---|---|---|
| instance state | `"COMPLETED"` | `"COMPLETED"` | Pass |
| incidents | `0` | `0` | Pass |
| end event | `"Cancelled"` | `"Cancelled"` | Pass |
| purchaseConfirmed | `false` | `false` | Pass |
| checkoutStatus | `"cancelled"` | `"cancelled"` | Pass |
| reservationStatus | `"released"` | `"released"` | Pass |
| reservationId | `null` | `null` | Pass |
| order created | `false` | `false` | Pass |
| payment attempted | `false` | `false` | Pass |

## Element history (engine)
| # | Element | State |
|---|---|---|
| 1 | Start | COMPLETED |
| 2 | MergeCheckBasket | COMPLETED |
| 3 | CheckBasket | COMPLETED |
| 4 | BasketValid | COMPLETED |
| 5 | ReviewOrder | COMPLETED |
| 6 | Confirmed | COMPLETED |
| 7 | MergeCloseCheckout | COMPLETED |
| 8 | CloseCheckout | COMPLETED |
| 9 | Cancelled | COMPLETED |

## Worker job log
```
2026-12-05 10:13:45.505 UTC  g10.checkout.check-basket for instance 2251799871408472
2026-12-05 10:13:48.885 UTC  g10.checkout.close for instance 2251799871408472
```

## Variables (engine)
```json
{
  "demoScenario": "success",
  "checkoutStatus": "cancelled",
  "paymentMethodRef": null,
  "reservationStatus": "released",
  "basket": {
    "apples": 1,
    "bread": 1
  },
  "checkoutValid": true,
  "basketIssuesText": "",
  "purchaseConfirmed": false,
  "quoteSummary": "1 x Apple boxes from Orchard: £6.00\n1 x Bread loaves from Bakery: £4.00\nCollect from Orchard, 72 hours after ordering\nCollect from Bakery, 72 hours after ordering\nTotal: £10.00",
  "reservationId": null
}
```
