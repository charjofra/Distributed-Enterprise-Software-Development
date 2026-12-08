# Multi-Vendor Checkout

An executable multi-vendor checkout built using Camunda 8 and Python workers. Customers can purchase products from multiple producers through a single checkout, with automated stock validation, payment handling and producer commission calculations.

The implementation uses simulated external services and runs on the shared Camunda 8.9 teaching cluster. The process, forms and job types use the group prefix `g10`.

**Process ID:** `g10_Process_Checkout`

## How it works

1. The worker checks stock availability and the minimum 48-hour fulfilment lead time. If validation fails, the customer can amend their basket or cancel.
2. The customer reviews their order, collection arrangements and total before confirming the purchase.
3. The order is split into product-line records, with gross amounts, 5% commission and net producer earnings calculated in pence.
4. Payment is processed, with different routes depending on the outcome:
   - **Declined:** the customer can retry with a new payment attempt or cancel.
   - **Provider unavailable:** three attempts in total before the process is passed to Finance for investigation.
   - **Unknown result:** referred directly to Finance to avoid blindly repeating a potentially successful payment.
5. Once payment succeeds, stock is updated, producer-specific notifications are generated and the customer receives confirmation within the simulation.

Payment attempt IDs provide idempotency within the current worker session, preventing duplicate payment processing when the same job is repeated.

Camunda manages the workflow, while Python workers handle the automated business logic. Camunda Forms collect customer inputs and decisions.

## Getting started

**1. Deploy the process**

Upload the BPMN and all four Camunda Forms into the same process application in Web Modeler and deploy them together. The forms use deployment binding.

**2. Configure credentials**

Create an API client in the Camunda cluster with the Orchestration Cluster API scope.

Download the environment variables file into `python/` as `credentials-env.sh`. This file is excluded from version control.

**3. Run the worker**

From the repository root, use Git Bash with Python 3.10 or later:

```bash
cd checkout/python
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
source ./credentials-env.sh
export CAMUNDA_REST_ADDRESS="${ZEEBE_REST_ADDRESS:-$CAMUNDA_REST_ADDRESS}"
export CAMUNDA_CLIENT_ID="${CAMUNDA_CLIENT_ID:-$ZEEBE_CLIENT_ID}"
export CAMUNDA_CLIENT_SECRET="${CAMUNDA_CLIENT_SECRET:-$ZEEBE_CLIENT_SECRET}"
export CAMUNDA_AUTH_STRATEGY=OAUTH
python main.py
```

On macOS or Linux, activate the virtual environment using `source .venv/bin/activate` instead.

If the worker repeatedly logs `Expecting value: line 1 column 1`, check whether the cluster is paused.

If a `CERTIFICATE_VERIFY_FAILED` error occurs, it may be caused by antivirus HTTPS inspection or a certificate trust issue. Install `truststore` and restart the worker:

```bash
python -m pip install truststore
python -c "import truststore, runpy; truststore.inject_into_ssl(); runpy.run_path('main.py', run_name='__main__')"
```

**4. Start a checkout**

Start a process instance using these variables:

```json
{
  "basket": {"apples": 1, "bread": 1},
  "leadTimeHours": 72,
  "demoScenario": "success"
}
```

Complete the user tasks in Tasklist and monitor the process in Operate.

Change `demoScenario` to `decline`, `outage` or `uncertain` to demonstrate alternative payment outcomes. For an invalid basket, request nine apple boxes.

The initial stock is five apple boxes and eight loaves of bread. Restarting the worker resets the simulated stock.

If Web Modeler's Deploy & run option warns about externally referenced forms, start an instance of the existing deployment instead.

## Testing

From `checkout/python/`, run:

```bash
python -m pip install -r requirements-test.txt
python -m pytest -q
```

All 43 mocked tests passed, covering business rules, payment handling and exception behaviour.

Seven scenarios were also executed on the Camunda cluster, covering successful checkout, basket amendment, cancellation, payment retry, service recovery and two uncertain payment outcomes.

The review form was completed manually in Tasklist, with the remaining user tasks exercised through the REST API.

Execution records and screenshots are available in the [evidence folder](evidence/).

## Settlement integration

Once payment is successful, the checkout generates producer-specific financial records containing gross amounts, commission, net earnings, payment references, payment dates and settlement status.

These records can be retrieved through the Camunda REST API, providing the data needed for weekly producer settlement. This keeps checkout and settlement separate while providing a foundation for integration in Task 2.

The full settlement handoff is still to be integrated and tested.

## Current scope and future improvements

The current implementation focuses on demonstrating end-to-end checkout automation using simulated services.

Future development for Task 2 includes:

- Persistent storage and atomic stock reservations to prevent concurrent overselling.
- Persistent payment idempotency across worker restarts.
- Integration with real payment and notification services.
- Additional products, fulfilment options and post-payment refunds.
- Role-based access control and further payment investigation workflows.

Currently, stock reservations are represented by process variables, meaning concurrent checkouts can oversell stock. Payment and stock records reset when the worker restarts.

The operational BPMN represents a wider business design, while the executable implementation focuses on the core checkout functionality. Some modelled features, including durable per-producer orders, payment method selection, seasonal availability, notification tracking and engine-enforced investigation approval, remain outside the current implementation.