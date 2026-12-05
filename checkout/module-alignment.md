# Module alignment: Multi-Vendor Checkout

References are to UFCFTR-30-3 materials on Blackboard (2026-27). Materials are not reproduced here. This records what was checked, not anyone's attendance.

Short names: **Lab P1 / P2** = "TUTORIAL: BPM Automation with Camunda 8 (SaaS)" Part 01 / Part 02 (Operational Process Model & Automation). **DS** = "Introduction to Distributed Systems.pdf".

## Teaching to implementation

| Teaching point | Source | In checkout | Followed? |
|---|---|---|---|
| Camunda SaaS, Web Modeler, Python 3.10+, `camunda-orchestration-sdk` 9.0.6 | Lab P1 "Before you begin", Tasks 2-3 | `python/`, `requirements.txt`, deploy steps | Followed |
| `main.py` starts the client; `workers.py` holds handlers and `register_workers` | Lab P2 Tasks 02 and 06; Class Example `python/` | Same two files and function | Followed |
| Credentials from an environment file, kept out of Git | Lab P1 Task 3; Lab P2 Tasks 01, 05 | `.gitignore`, no secrets in code | Followed |
| Service task waits for a worker with the exact job type | Lab P1 Tasks 7, "distinctions" box | 7 job types (6 service tasks, 1 send task), tested against the BPMN | Followed; names are `g10.checkout.*` from the existing model |
| Camunda user tasks with linked forms; keys match worker code | Lab P1 Tasks 5-6 | 4 forms | Adapted: *deployment* binding instead of *latest* |
| Gateways with FEEL conditions; default flows | Lab P1 Task 7; "Week 10 FEEL Expressions Technical Lab" | Decision gateways; output mappings | Followed. Decision gateways have default flows except the payment result, where the worker returns only the two handled values |
| Business failure, technical retry and BPMN error are different things | Lab P1 Task 7 table | decline / `JobFailure` / `JobError` | Followed |
| Error boundary event; `JobError` code must match | Lab P1 Task 8 and "How the SDK throws the error" | `PaymentProblem` boundary | Followed |
| A message-flow line alone sends nothing | Lab P1 "distinctions"; P2 Task 07 | Producer and provider interactions | Not implemented as messages: simulated in workers, stated as a limitation |
| Real payments need durable idempotency | Lab P1 Task 12 note | Attempt IDs and in-memory store | Partly: not durable |
| Partial failure: timeout, bounded retry, a repeated request must not charge twice | DS p27 | Payment handling | Followed within the simulation. The job timeout is 30 s |
| Orchestration makes the sequence visible | DS p12 | One BPMN process coordinates the workers | Followed |
| Secrets in configuration, never the repository; personal data is a legal question | DS p29 | Environment credentials; minimal variables | Followed |
| Correlation ID for observability | DS p28 | Process instance key and `orderId` in logs and records | Partly: logs carry the instance key |
| Service specification: signature, parameters in and out | "Component & Services.pptx" slide 12 | Service task contracts in README | Adapted to job types |
| Separate concerns; cohesive building blocks | same, slide 15 | One function per task; SDK wiring separate | Followed |
| Operational model must be precise and match the implementation | "BPMN - Strategic & Operational Process Model & Camunda.pptx" slides 8-9 | Tests check job types, forms and error code | Followed |
| UK GDPR principles; privacy by design; WCAG; BCS code | Ethics guest lecture slides 9-15 | README LESP table | Partly |

## Model traceability
The i* diagrams show Customer, BFRN platform, Producer and Payment provider, which match the checkout lanes and pools, and a safe or secure checkout quality, which the payment handling supports. This is a name-level check. The group should confirm the goal-by-goal links with the i* authors.

## Sprint 3 marking criteria (checkout only)

| Criterion | Weight | Current evidence | Gap |
|---|---|---|---|
| End-to-end automation | 30% | Worker for all tasks; mocked tests; five main business outcomes passed on Camunda | Settlement is another member's |
| Forms and implementation | 15% | 4 linked forms, retry defect fixed | Only the review form submitted in Tasklist; the others viewed there and completed or left via the API |
| Service and process integration | 15% | 7 job types via the SDK | Externals simulated; no messages; settlement handoff not agreed |
| Consistency and Task 2 readiness | 15% | Contracts documented; tests tie files together | i* links need confirming; records not persisted |
| LESP evaluation | 10% | README table | Group discussion linked to i* |
| Demonstration and Q&A | 15% | Scenarios prepared | Rehearsal; each member explains their work |

The group also needs: both processes executable, repository history, and the signed Contribution Matrix.

## Use case
Checkout implements Use Case 2; coverage is in the README. To confirm with the team or tutor: that both functionalities were agreed with the module team (settlement is not one of the three listed use cases), and whether the brief's sub-process and call activity expectation is met by settlement, since checkout has neither.

## Backlog

| Issue | Status | Evidence | Remaining |
|---|---|---|---|
| #18 Deploy checkout | Done | Version 1 on the teaching cluster, 2026-12-02 | None |
| #20 Run and screenshot flows | Main outcomes done | T1, T2, T4, T5, T7, T8, T9 passed; screenshots for T1, T2, T4, T5, T7 | Team review |
| #26 Checkout failure points | Done | README failure table | Team review |
| #28 Error boundary events | Done as designed | One boundary on payment; other faults raise incidents | Confirm the team accepts incidents elsewhere |
| #30 IDs, messages, correlation | Checkout part done | Process ID; no messages | Settlement part |
| #31 Job types and variables | Done | README contracts | Team review |
| #32 Form keys | Checked statically | Consistency test; review form used in Tasklist (T1); retry and investigation forms resolved by the engine, completed by API | All four forms rendered in Tasklist (see screenshots); submit the other three by hand when rehearsing |

Not covered here: #22 (personal data, partly), #23, #24 (allergen information is not in checkout), #25 (refund rights; no refund route exists).

## Reviewed and not reviewed
**Read for this work:** Lab P1 and P2; Class Example source; the operational modelling, components and ethics slide decks; DS pages 12 and 27-31; Task 1 brief (local copy); announcements; Case Study v2 and Task 1 Use Cases (downloaded separately).

**Opened or searched only:** Coffee Shop example model; FEEL lab; Requirements Handling; the ethics practical.

**Not reviewed:** all lecture recordings (Panopto links, and a SharePoint i* lecture, could not be accessed, so no timestamps are cited); i*, strategic modelling and Weeks 7-9 materials; the external step-by-step guides linked from the labs.
