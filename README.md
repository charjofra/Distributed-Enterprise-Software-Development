# Distributed-Enterprise-Software-Development
Group project for DESD\
Isaiah Denton (24019429)\
Charlie Fram (24017379)\
Syed Shah (24034374)\
Sami Mohamed (23039645)\
Tomos Lock (23022057)

# Sprint One
## Plan and Backlog
| Task | Assigned To | Priority |
|------|-------------|----------|
| Create initial product backlog and sprint plan | Charlie / Tomos | Urgent |
| Create BPMN model representing the enteprise | Everyone | High |
| Identify the two candidate major functionalities | Isaiah | Medium |
| Analyse major business processes and organisational responsibilities | Sami / Syed | Medium |

## Business Analysis
Core Problem: 40 local SMEs/food producers within a 20-mile radius of Bristol face major barriers reaching consumers beyond direct farm gate sales or traditional farmers' markets. Many producers spend up to 15 hours per week managing manual orders via phone and email.

Core Solution: A digital multi-vendor food marketplace that aggregates local produce, handles multi-vendor checkouts, automates split payments and commission deductions, tracks food traceability/allergens, and calculates food miles. 

Commercial Model: A secure payment system must process transaction for single and multi vendor order, distribute weekly payments to respective producers and calculate the networks 5% commission automatically.

## Major Functionalities
1. Multi-Vendor Order Placement, Split Payment & Supplier Fulfilment
    Case Study Requirement: A secure payment system must process transactions for both single and multiple vendor orders, distribute payments to respective producers according to agreed timeframes, and calculate the network's five percent commission automatically. All financial transactions must comply with current data protection and financial services regulations.
2. Weekly Producer Financial Settlement & Commission Distribution
    Case Study Requirement: The platform must execute weekly payment settlements, calculate the 5% network commission automatically, provide audit trails for accounting/tax, and interface with an external payment gateway.

## Business Processes and Organisational Responsibilities

### Business Overview
The proposed digital marketplace connects approximately 40 food producers within 20 miles of Bristol to customers through one online platform. It replaces time-consuming telephone and email ordering with multi-vendor checkout, supplier order management and automated weekly financial settlements. The marketplace earns a **5% commission** on eligible sales.

### 1. Major Business Process: Multi Vendor Ordering, Payment and Fulfilment
**Purpose:** Allow customers to buy from one or several producers in a single secure transaction while ensuring each producer receives the correct order and payment allocation.

**Main activities:**
1. Producers maintain product listings, stock levels, prices, allergen and traceability information.
2. Customers add items from different producers to one basket and place an order.
3. The platform validates the order and sends the payment to an external secure payment provider for processing.
4. The platform records each producer's share of the order and calculates the applicable 5% marketplace commission.
5. Each producer receives their own order details, prepares the goods and updates fulfilment status.
6. The platform informs customers of order progress and manages cancellations, refunds and payment failures.

**Organisational responsibilities:**
- **Producers:** Keep listings accurate, manage stock, meet food information requirements and fulfil orders.
- **Payment provider:** Securely process payments and provide transaction confirmations.
- **Customers:** Provide correct order and delivery/collection information and authorise payment.

### 2. Major Business Process: Weekly Producer Settlement and Commission Distribution
**Purpose:** Pay producers accurately and on schedule while automatically retaining the marketplace's 5% commission and producing reliable financial records.

**Main activities:**
1. The platform records completed transactions and allocates sales to individual producers.
2. It totals each producer's eligible sales for the weekly settlement period.
3. It calculates the **5% network commission** and adjusts for refunds or other agreed deductions.
4. The authorised payment provider executes weekly producer payouts under agreed settlement terms.
5. The platform produces producer statements, commission reports and audit trails for accounting and tax purposes.

**Example:** On £100 of eligible producer sales, the marketplace commission is **£5** and the producer receives **£95**, before any separately agreed fees or adjustments.

**Organisational responsibilities:**
- **Producers:** Provide accurate payment details, review weekly settlement statements, verify commission deductions and report any payment discrepancies.
- **Customers:** Complete secure payments for single- or multi-vendor orders and provide accurate transaction information.
- **Bristol Regional Food Network:** Oversee weekly producer settlements, ensure the automatic calculation and deduction of the 5% commission, maintain financial records and audit trails, manage payment discrepancies, and ensure compliance with relevant financial and data protection regulations.

### 3. Shared Governance and Compliance Responsibilities
- **Bristol Regional Food Network (inferred organisational responsibility):** Oversee marketplace operations, ensure compliance with UK GDPR and relevant financial regulations, maintain accurate transaction records, and ensure secure payment processing through an appropriate payment gateway. During development and testing, only sandbox or simulated payment services must be used.
- **Producers:** Ensure accurate product information, including allergen warnings, organic certification status, best-before dates and food traceability records. Maintain accurate stock availability and fulfil orders within agreed timeframes.
- **Customers:** Provide accurate personal and order information, complete payments securely, and follow agreed delivery or collection arrangements.

### Summary
The two core business processes are **(1) multi vendor ordering, secure payment and supplier fulfilment** and **(2) weekly producer financial settlement and automatic 5% commission distribution**.

**Producers** are responsible for maintaining product information, managing stock, fulfilling orders and reviewing financial settlements. **Customers** are responsible for placing orders, providing accurate information and completing payments. The **Bristol Regional Food Network**, as the assumed marketplace operator, oversees platform operations, financial settlements, commission deductions and regulatory compliance.

## BPMN Model: Strategic Enterprise Overview
![BPMN Model: Strategic Enterprise Overview](images/BRFN%20Strategic%20Enterprice%20Model.png)
Figure 1: Strategic BPMN model showing the producer, marketplace, customer and payment provider pools 

## I* Diagrams
### SD Diagram
![SD Diagram](images/SD%20Diagram.png)

### SR Diagram
![SR Diagram](images/SR%20Diagram.png)

## Operational BPMN Diagrams
![BPMN Model: Multivendor checkout](images/Multivendor%20checkout%20model.png)
![BPMN Model: Weekly producer settlement](images/Weekly%20Producer%20Settlement%20Model.png)

# Sprint 3

## Legal, Ethical, Social and Professional Considerations

This section explains the legal, ethical, social and professional issues affecting the BRFN marketplace, and where each one is reflected in our i* SD model and our two operational BPMN processes (Checkout and Weekly Settlement).

### Legal

| Consideration | What it means for BRFN | Where it is reflected |
|---|---|---|
| **UK GDPR and Data Protection Act 2018** | The platform handles customers' personal data (contact and delivery details) and producers' business and payout details. Data should only be collected where it is needed to fulfil an order, and only shared with the parties who need it. | *Safe checkout* softgoal (SD). In the Checkout process, "Notify relevant producers" sends each producer only their own producer-specific paid order, not the whole basket or other producers' details. |
| **Automated decisions (UK GDPR Article 22)** | Decisions that affect a producer's income should not be made purely automatically. | In the Settlement process, a mismatch in records or a failed payout is passed to a person: "Investigate reconciliation discrepancy" and "Review unsuccessful payout". Producer disputes go to "Investigate producer-reported discrepancy". |
| **Payment security (PCI DSS) and Strong Customer Authentication** | Card details must be protected. By using an external payment provider, BRFN never handles or stores card details itself. | *Payment information* dependency runs directly between Customer and Payment provider (SD). In Checkout, "Take sandbox payment" only exchanges a payment request and payment result with the external payment service (sandbox/mock). |
| **Consumer Contracts Regulations 2013 and Consumer Rights Act 2015** | Customers must be able to back out of a purchase, and must not be charged for something they did not agree to. | *Cancellation or refund* goal (SD). In Checkout, the customer can cancel at every decision point ("Continue?", "Purchase confirmed?", "Retry payment?"), which leads to "Close checkout and release reservation". Payment is only taken after the customer confirms the order. |
| **Food Information Regulations 2014** | For food sold online, allergen and other mandatory information must be available before the customer buys. | *Product catalogue* and *Product data* dependencies (SD): producers are responsible for supplying accurate product information for the catalogue. |
| **Financial record-keeping (HMRC)** | Business financial records must be kept and be auditable (normally for six years). | *Settlement statement* (SD). In Settlement: "Reconcile orders against payment records", "Record successful producer settlement", and "Record discrepancy investigation outcome". |
| **Transparency to business users (Platform-to-Business rules)** | Producers selling through the platform should be told clearly how they are charged and be able to raise complaints. | "Calculate producer gross, 5% commission and net payout" and "Send producer settlement statement" give each producer a weekly statement. The producer can review it and "Submit discrepancy report to marketplace". |

### Ethical

- **Fair and transparent commission:** the 5% commission is calculated the same way for every producer and reported on their weekly settlement statement, so they can check what they were paid.
- **Human oversight:** routine steps are automated (service tasks), but exceptions involving money are reviewed by Finance and Settlement Operations staff.
- **Avoiding double charging:** if the payment service has an unresolved issue, staff investigate and check the same payment attempt ("Investigate payment service issue") before the payment is retried.
- **Accurate records before payment:** producers are only paid after their orders have been reconciled against payment records ("Records match?"), which protects both producers and the platform from incorrect payouts.

### Social

- **Supporting the local food economy:** the platform lets small Bristol producers sell online without building their own shop, and weekly payouts help their cash flow.
- **Reducing admin for small producers:** the *Less manual admin* softgoal (SD) is supported by automating stock checks, order allocation, settlement calculations and statements.
- **Customer choice:** customers can amend their basket when stock is unavailable instead of losing the whole order ("Amend basket or cancel").
- **Accessibility:** customer and staff forms should use clear labels and simple choices, and the web front end should meet WCAG 2.2 AA (Equality Act 2010).

### Professional

- **BCS Code of Conduct:** we followed its four principles:
  - public interest: protecting customer data and payment security
  - professional competence and integrity: careful modelling and testing of the processes
  - duty to the relevant authority: following the module brief and the case study
  - duty to the profession: honest reporting, including current limitations
- **Safe testing:** only a payment sandbox/mock and made-up test data are used. No real card or personal data is entered into Camunda.
- **Traceability:** dependencies in the i* SD model are traced to the strategic BPMN pools and the operational BPMN tasks.

### Current issues

- **Refunds after payment** are not yet modelled. Customers can cancel before paying, but not after the order is confirmed.
- **Supplier fulfilment** (producers packing orders and updating status) is outside the current Checkout process.
- **Timeouts:** there are no timeouts on customer decisions or on waiting for payout results. These would stop reservations or settlements waiting indefinitely.
- **Discrepancy outcomes** are recorded but not yet sent back to the producer.


