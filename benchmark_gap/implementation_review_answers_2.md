# His answers on rows 4, 48 and 80, his reading of the corrected counts and what a maintainer should take from the gaps, word for word

Copied by script from the workbook page "Gap table: three rows and your reading, by Dec 27, 2026" as he left it on Tue Dec 22, 2026 (the page's own Markdown export). The three questions of the page come first, in bold. Every line after them is his, his own bold headings included.

**1. Rows 4, 48 and 80: your label and classes for each row, or “stays”, and why. Or write that the three stay out of this correction.**

**2. Your reading of the corrected counts, as it should stand in the README beside your reading of Dec 17, 2026.**

**3. Your answer 3 of Dec 17, 2026 put F14 first. What should a benchmark maintainer take from the gaps now, and which would you add first? Why?**

**1. Rows 4, 48 and 80. My recommended labels and classes.**

| Row | Label | Classes |
| --- | --- | --- |
| 4 | Unmatched, stays | None |
| 48 | F14 | F14 |
| 80 | F14 | F14 |

**Row 4. Train Ticket nested SQL SELECT clause error. Unmatched.**

I would retain the existing classification.

The problem description identifies malformed nested SQL statements. The implementation executes `SELECT SLEEP(10)` in MySQL before continuing with the normal voucher lookup.

The workload uses a five-second request timeout. The deliberate database execution delay can therefore cause the client to time out.

I would classify the mechanism according to where the delay is introduced.

F5 covers network latency. F12 covers storage faults, including storage input/output latency. The implementation deliberately introduces neither.

This also differs from row 164, where Envoy's HTTP fault filter deliberately delays requests.

The SQL statement is valid, and the delay function catches and ignores exceptions. I would give no F14 credit for a resulting client timeout.

I would record deliberate database execution delay as an unmatched mechanism and a potential gap in the current codebook.

I would also document the discrepancy between the problem description and its implementation.

**Row 48. Saleor SQL column-name mismatch. F14.**

I would change the classification from ambiguous to F14.

The injector renames `account_address.postal_code` to `postcode` while the application continues querying `postal_code`.

This deliberately introduces an incompatibility between the database schema and the application's expected schema.

Rule V5 explicitly classifies schema errors as F14.

I would give no additional credit for F19. The column rename preserves its stored values, and the recovery check compares the original address records against the recovered records.

The implementation establishes the injected mechanism sufficiently to resolve the original ambiguity.

**Row 80. Train Ticket SQL column-name mismatch. F14.**

I would change the classification from unmatched to F14.

With `tt-feat-22` enabled, the contacts service executes a query referencing `accountId`. The correct query and entity mapping both specify `account_id`.

My original reasoning distinguished the incorrect column reference from the resulting exception. That distinction remains valid, but I overlooked the explicit treatment of schema errors under Rule V5.

The application deliberately executes a query incompatible with the database schema. That establishes F14 coverage independently of the subsequent error response.

Rows 48 and 80 introduce the same category of failure from opposite directions. Row 48 changes the database schema. Row 80 changes the query.

I would classify them consistently.

**2. My reading of the corrected counts.**

The original description-level assessment covered 294 entries across three benchmarks.

The targeted implementation-level review covered 21 entries. Seventeen classifications changed and four remained unchanged.

| Classification | Original | Corrected |
| --- | --- | --- |
| Matched | 198 | 208 |
| Ambiguous | 54 | 39 |
| Unmatched | 42 | 47 |
| **Total** | **294** | **294** |

The corrected coverage is as follows.

| Benchmark | Entries | Classes covered | Coverage |
| --- | --- | --- | --- |
| AIOpsLab | 31 | 9/20 | 45% |
| SREGym published | 90 | 14/20 | 70% |
| ITBench | 26 | 6/20 | 30% |
| SREGym repository-only | 147 | 13/20 | 65% |
| SREGym published and repository-only | 237 | 15/20 | 75% |
| Three published benchmark lists | 147 | 16/20 | 80% |
| Expanded analysis | 294 | 17/20 | 85% |

The three published lists cover 16 of the 20 fault classes. The four remaining gaps are F3, F4, F8 and F13.

Including the 147 additional SREGym repository-only entries increases coverage to 17 of 20 classes. The three remaining gaps are F3, F4 and F8.

The additional class remains F13, clock or time faults, represented by SREGym's repository-only row 177.

The most consequential correction concerns F14, error responses or exceptions from a service.

Seven entries establish F14 coverage through static implementation review.

| Benchmark | F14 rows |
| --- | --- |
| AIOpsLab | 100, 226 |
| SREGym published | 59, 80, 141, 182 |
| SREGym repository-only | 48 |

These seven entries include repeated mechanisms and ported scenarios. They do not represent seven distinct failure mechanisms.

The original description-level assessment did not establish F14 coverage.

The implementation review identified deliberate service exceptions and schema incompatibilities that the original classifications did not capture. It also identified a problem whose implementation introduces a different failure from the one described.

The AIOpsLab corrections use OpenTelemetry demo version 3.1.0 through Helm chart 0.42.4 as the reference implementation. The original installer does not pin the chart version.

The original description-level results and agreement figures remain separately available.

The implementation review was targeted. It did not examine the implementations of all 294 entries, so the remaining gaps should be interpreted within that limitation.

This correction is based on static implementation review. Runtime activation and observed failure behavior would require separate experimental verification.

These percentages measure the breadth of fault-class coverage. They do not measure scenario difficulty, diagnostic depth or overall benchmark quality.

**3. What should a benchmark maintainer take from the remaining gaps, and which would I add first?**

I would prioritize F8, network capacity saturation, as the first new scenario.

My original recommendation prioritized F14 because the description-level assessment did not establish deliberate injection of service errors or exceptions. The implementation review resolves that particular gap.

I would prioritize F8 based on its diagnostic value, experimental feasibility and the ability to verify recovery within a controlled environment.

The coverage counts alone do not establish which remaining failure is most frequent or most consequential in production.

I would first examine existing traffic-generation scenarios, particularly rows 127, 183 and 268, to determine whether any already establish network saturation.

Generating additional application requests can produce overload without exhausting network capacity. I would require evidence identifying the actual bottleneck before awarding F8 coverage.

If no existing scenario establishes it, I would introduce a background data transfer that competes with a customer-facing workload for capacity on a shared network path.

I would keep the customer-facing workload and application configuration constant throughout the experiment.

I would verify five conditions.

- The customer-facing workload meets its performance objectives before the competing transfer begins.
- Aggregate demand exceeds the independently measured capacity of the shared network path.
- Throughput reaches the available capacity while queueing or packet drops increase at the bottleneck.
- Customer-facing performance deteriorates on the shared path while an unaffected control path remains healthy.
- Reducing or stopping the competing transfer restores customer-facing performance without changing the application or increasing compute capacity.

I would also monitor CPU, memory and storage utilization to exclude competing explanations for the degradation.

A bandwidth cap alone would not establish F8 coverage. The experiment needs evidence that demand actually saturates the available capacity.

The competing transfer gives the agent an identifiable operational cause to investigate and mitigate. The recovery check can establish whether the intervention resolved the bottleneck.

The other gaps require different treatment.

- **F3. Zone or data-center loss.** The scenario must establish the loss of the entire designated failure domain. Stopping a subset of nodes is insufficient.
- **F4. Region-wide or provider control-plane loss.** This requires a separate experimental design capable of reproducing and verifying the wider failure scope.
- **F13. Clock or time fault.** SREGym already has a repository-only clock-drift scenario. I would evaluate its inclusion in the published comparison before introducing another implementation.

I would start with F8 because it offers a measurable, reversible failure with a meaningful diagnosis and recovery problem, without requiring the loss of an entire infrastructure domain.

My first question to a benchmark maintainer would be:

**Does any existing scenario deliberately saturate a network path shared by competing workloads, and what measurements establish that network capacity is the limiting resource?**
