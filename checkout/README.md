# Multi-Vendor Checkout

The checkout allows customers to buy from multiple producers and pay for everything in one transaction. Camunda controls the process flow and the Python workers handle the business logic, including stock checks, payment handling and the 5% commission taken from each producer's sale.

The basket is checked against available stock and the 48-hour fulfilment requirement before the customer confirms their order. If a payment is declined, the customer can retry or cancel. Technical failures are handled differently, with three payment attempts in total before referring the issue to Finance. Unknown payment results go directly to Finance for investigation.

The process runs on Camunda 8.9 using the process ID `g10_Process_Checkout`. Stock, payments and notifications are simulated for Task 1.

## Running the process

Import the BPMN and four forms into the same process application in Web Modeler and deploy them together.

Create an API client with access to the Orchestration Cluster API and save the downloaded credentials as `checkout/python/credentials-env.sh`. This file is excluded from Git.

From the repository root, open Git Bash with Python 3.10 or later:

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

For macOS or Linux, use `source .venv/bin/activate` instead.

If the worker cannot connect, check that the cluster is running. For certificate errors caused by HTTPS inspection, the worker can be started using the system's certificate trust store:

```bash
python -m pip install truststore
python -c "import truststore, runpy; truststore.inject_into_ssl(); runpy.run_path('main.py', run_name='__main__')"
```

Start an instance of the deployed process with the following variables:

```json
{
  "basket": {"apples": 1, "bread": 1},
  "leadTimeHours": 72,
  "demoScenario": "success"
}
```

The user tasks can then be completed in Tasklist and the process followed in Operate. Changing `demoScenario` to `decline`, `outage` or `uncertain` allows different payment outcomes to be tested.

Stock starts at five apple boxes and eight loaves of bread. Restarting the worker resets the stock.

## Testing and next steps

The Python tests can be run from `checkout/python/` using:

```bash
python -m pip install -r requirements-test.txt
python -m pytest -q
```

The latest test run passed 43 tests. Five main checkout outcomes were completed on the teaching cluster, with two additional scenarios correctly held for payment investigation. The order review form was completed through Tasklist and the other user tasks were exercised through the REST API. The results and screenshots are in the [evidence folder](evidence/).

After a successful payment, the checkout produces financial records for each product line, including the producer's gross amount, commission, net amount and payment details. These can be retrieved through the REST API for weekly settlement, although the full integration has yet to be completed and tested.

For Task 2, stock and payment records will need persistent storage. Duplicate payment protection currently works within a single worker session, and concurrent checkouts can oversell stock because reservations are not atomic. The second order may raise an incident after payment.

Other areas for development include real payment and notification services, durable producer orders, payment method selection, seasonal availability, refunds and additional fulfilment options. User tasks are not currently restricted by role, and the investigation process needs further work to enforce approval and resolve payments that remain unknown.
