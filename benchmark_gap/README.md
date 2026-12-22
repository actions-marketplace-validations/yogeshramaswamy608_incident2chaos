# Benchmark gap table: which of 20 real-incident fault classes three AI SRE benchmarks inject

Released Mon Dec 21, 2026 by pull request 22, which Yogesh Ramaswamy merged that day. Lines marked [C] were drafted by Claude from the project record; Yogesh Ramaswamy read every one of them line by line and changed none: the lines of the first draft on Sat Dec 19, 2026, and the three lines marked [C, Mon Dec 21, 2026] (two under "Near neighbours", one under "incident2chaos's own recipes") on Mon Dec 21, 2026. The line marked [C, Mon Dec 21, 2026, after the release] came with a later pull request the same evening, and he read it before he merged that pull request. Lines under "His reading" are his words as he typed them, and so is his reply quoted under "SREGym's answer to his first question".

## Who did what

Yogesh Ramaswamy: the question; the 20 fault classes of the codebook and its version 4 change (Chaos Mesh PodChaos pod-failure moved from F2 to F1, in his words: "The fault makes the selected pod unavailable. The underlying node remains operational. I'd reserve F2 for faults that directly cause the loss of a node, virtual machine or instance."); the matching rule and which rows count (benchmark_gap/matching_rule.md, word for word); the choice to label all 294 rows himself, blind; all 294 final labels, including his reasons for rows 59, 80 and 141; the reading of the results below, and his three answers of Thu Dec 17, 2026 (the pin kept, each benchmark on its own, what the gaps mean and his first question to a maintainer); his line-by-line read of every [C] line of this file (Sat Dec 19, 2026, and the later lines on Mon Dec 21, 2026); his first question as he posted it to SREGym's maintainers on Mon Dec 21, 2026, and his reply there, in his own words.

Claude (Anthropic): [C] the fault lists of the three benchmarks at pinned commits; two model runs of his rule on every row (Opus 5.5 and Fable 5.2, Mon Dec 14, 2026, codebook version 3); the blind sheet; the scripts that compare his labels with the runs and build this table; the check of every row against its source; the literature search; the draft of this file's other lines; the line that records SREGym's answer. Before he wrote his reply to that answer, Claude named the points it had to answer, and afterwards checked its statements against this table; the words are his.

## His reading

the published benchmark comparison includes 90 SREGym entries, 31 AIOpsLab entries and 26 ITBench entries.

These 147 entries cover 15 of the 20 fault classes (75%). The five uncovered classes are F3, F4, F8, F13 and F14.

including the 147 additional SREGym repository-only entries increases coverage to 16 of 20 classes (80%). The four remaining gaps are F3, F4, F8 and F14.

the difference comes entirely from F13, clock or time faults. Its only matching entry, ID 177, appears exclusively in the SREGym repository-only set.

Under the Codebook v4 matching rule, none of the 294 descriptions establishes deliberate injection of service error responses or exceptions. Implementation-level F14 coverage remains unconfirmed

### His three answers, Thu Dec 17, 2026

**1. SREGym after the pin. Should we retain the existing pin or update it before release?**

I’d keep the Nov 15, 2026 pin and retain all 294 entries.

We’ve already reviewed the results against specific versions of all three benchmarks. Changing one benchmark after seeing the gaps introduces a potential selection bias.

I’d document the five subsequent SREGym entries separately. They represent three incident scenarios, two of which have multiple deployment configurations.

SREGym added those entries on Nov 17 and 18, 2026. ITBench added scenario 67, an invalid service selector, on Dec 16, 2026.

I’d review both benchmarks’ additions together in the next blind assessment, using the same matching rule and a common cutoff.

**2. Each benchmark on its own. What does the table show for AIOpsLab, SREGym and ITBench separately?**

I’d report each benchmark separately alongside the combined results.

| Benchmark | Entries | Classes covered | Coverage |
| --- | --- | --- | --- |
| AIOpsLab | 31 | 7/20 | 35% |
| SREGym published | 90 | 12/20 | 60% |
| ITBench | 26 | 6/20 | 30% |
| SREGym repository-only | 147 | 12/20 | 60% |
| SREGym published and repository-only | 237 | 13/20 | 65% |
| Three published benchmark lists | 147 | 15/20 | 75% |
| Expanded analysis | 294 | 16/20 | 80% |

The individual results show where the benchmarks complement each other.

AIOpsLab contributes three classes absent from the other two published lists. These are process or pod crashes, network latency and packet loss, corruption or duplication.

SREGym contributes four classes absent from the other two published lists. These are node loss, memory exhaustion or leaks, software resource limits and data corruption or inconsistent state.

All six classes covered by ITBench also appear in SREGym’s published list.

SREGym’s published and repository-only sets each cover 12 classes, but their composition differs. The repository-only set gains F13 and loses F2.

These percentages measure the breadth of fault coverage. They do not measure scenario difficulty, diagnostic depth or overall benchmark quality.

**3. What should a benchmark maintainer take from F3, F4, F8 and F14? Which would you add first, and why?**

I’d start with F14, error responses or exceptions from a service.

Both Chaos Mesh and LitmusChaos support direct injection of this fault. None of the 294 descriptions establishes that a benchmark deliberately injects it.

I’d first check whether an existing scenario already does this. If it does, I’d document the injection mechanism and verify that the test explicitly checks for the expected error.

Otherwise, I’d introduce a scenario where a reachable service deliberately returns HTTP 503 for a specific operation.

I’d verify that the targeted operation returns 503, an unaffected operation remains healthy and the targeted operation recovers when the fault is removed.

The other three gaps require different approaches.

- **F3, zone or data-center loss.** Stopping several nodes does not establish a whole-zone failure. The test needs to demonstrate loss of the entire designated failure domain.
- **F4, region-wide or provider control-plane loss.** Neither tool provides a direct fault for this class under Codebook v4. Reproducing it requires a separate experimental design.
- **F8, network capacity saturation.** A bandwidth cap alone does not establish saturation. I’d drive demand above the configured limit and verify that throughput reaches that limit.

F13 also deserves attention in the published comparison. SREGym already has a repository-only clock-drift scenario that merits evaluation for inclusion in its published list.

I’d prioritize F14 because both tools support it directly, and we can verify its behavior at the service boundary without reproducing a wider infrastructure failure.

My first question to a benchmark maintainer would be:

**Does any existing scenario deliberately return an error response or raise a service exception? If so, which injector produces it, and how does the test verify it?**

## SREGym's answer to his first question

[C, Mon Dec 21, 2026, after the release] He posted that question to SREGym's maintainers the evening this table was released (github.com/SREGym/SREGym/issues/1279). Jackson Clark, first author of the SREGym paper (arXiv 2605.07161), answered within ten minutes and closed the issue. He asked which fault was meant, and wrote that SREGym deliberately does not use chaos engineering tools for its problems, because "they only simulate failure symptoms and have no real root cause", so that an agent has nothing to fix; he points to section 4 of that paper. Read beside the table: rule V5 of codebook version 4 codes errors returned with no stated cause as F14 and sends a stated credential failure, unavailable dependency or corrupt data to its own class, so a problem built on a stated defect is matched to that defect's class (SREGym's valkey_auth_disruption, an invalidated password, is F17 here). The 0 for SREGym under F14 therefore means that none of its descriptions states the deliberate injection of error responses or exceptions. It does not mean that none of its problems ends in an error response, and SREGym's authors leave symptom-only injection out by design. No count in the table changes.

His reply on the issue, in his words:

> I meant F14, my label for error responses or exceptions from a service. I’ve read Section 4, and I wasn’t suggesting that SREGym adopt a chaos engineering tool. I classify each scenario by the faults it deliberately introduces, and the SREGym descriptions I reviewed didn’t establish F14 coverage.

## The table

[C] gap_table.csv: one line per class, F1 to F20, with its injectability by Chaos Mesh or LitmusChaos from codebook version 4 (A direct, P approximation, N neither), the number of rows he labelled with it in each benchmark, and whether the published lists, and the published lists with SREGym's repository-only problems, cover it. A count of 0 is a gap. A row he gave two classes counts under both.

[C] gap_table_rows.csv: all 294 rows, each with its benchmark, id, name, layer, how the benchmark injects it, the source file and lines at the pinned commit, his final label, both model runs' labels, whether the runs agree, and the result of the source check.

## Three figures beside the table

[C] The two model runs agree on 205 of the 294 rows. His label equals the agreed label on 144 of those 205 (70.2%). On the 89 rows where the runs differ, his label equals Fable 5.2's on 54, Opus 5.5's on 15 and neither on 20. Both runs are released, each label in gap_table_rows.csv; the table itself rests only on his labels.

## What was counted

[C] AIOpsLab (github.com/microsoft/AIOpsLab at 576c3f080c7ae2459a972afd4a2f8d5f01828430, Oct 19, 2026): 31 rows, the active registry entries with identical injections across detection, localization, analysis and mitigation counted once, the 15 commented-out entries and 3 no-fault controls left out.

[C] SREGym (arXiv 2605.07161 v4 and github.com/SREGym/SREGym at 148dded7ca2737ded1085e7dc7bbf2a8fcfe7861, Nov 15, 2026): the 90 problems the paper prints (20 of them since removed from the registry, flagged); 147 registered repository-only problems, reported apart; 22 unregistered ids kept for reference with no coverage.

[C] ITBench (github.com/itbench-hub/ITBench at 8fff2fde8065fd9d2e645702e907dd9842d378b3, Dec 13, 2026): 26 fault injections in the 24 current SRE scenarios; archived and non-SRE scenarios left out.

## Source check

[C] source_check.py read each row's cited files and lines at the three pinned commits (863 checks over 316 rows, the 22 reference rows included): every cited file exists, every cited line exists, and the row's id, fault name, injector or quoted text stands on the cited lines. All 316 rows pass (source_check.csv). The check reads the code; it does not run it.

## Near neighbours

[C, Mon Dec 21, 2026] IncidentBench (github.com/lilyanniii/incidentbench, read Mon Dec 21, 2026; its v1 leaderboard is dated Dec 11, 2026) breaks a Kubernetes workload on a laptop with faults modelled on 8 named public postmortems (Cloudflare twice, AWS, Google Cloud, GitHub, Reddit, Slack and Epic Games), in 14 scenarios with their variants and controls, and scores whether an agent names the injected cause. It builds each scenario from one incident. It does not sort a set of incident reports into fault classes, and it does not say which classes a benchmark leaves out. It is not one of the three benchmarks counted here.

[C, Mon Dec 21, 2026] SREGym pull request 1202 (github.com/SREGym/SREGym/pull/1202, merged Wed Nov 18, 2026, read Mon Dec 21, 2026) adds two problems, workspace_gateway_cascade_single and workspace_gateway_cascade_replicated, built from Microsoft's preliminary post-incident review of the Microsoft 365 outage of Nov 12, 2026. Its description calls them a SREGym 2.0 problem; SREGym's tags on Mon Dec 21, 2026 are 1.0 and 1.1. It shows a benchmark's maintainers building a problem from one named public postmortem. The two problems came after the pin, so they are among the five named under "Not checked" and are not in this table. The pull request does not compare the benchmark's fault list with a set of incident reports.

## incident2chaos's own recipes

[C, Mon Dec 21, 2026] Codebook version 4 classes Chaos Mesh PodChaos pod-failure as F1. incident2chaos's own Chaos Mesh recipes for F2 (node loss) and F3 (zone loss) still use pod-failure on the target pods as a stand-in for the lost node or zone (src/incident2chaos/recipes.py). The tool and dataset 2.0.1 keep codebook version 3 (data/codebook.md), and this release changes neither.

## Not checked

[C] Whether each benchmark's injector, when run, does what its text says (his "Implementation-level F14 coverage remains unconfirmed" is this limit). SREGym's main branch after the pin (five problems added Tue Nov 17 and Wed Nov 18, 2026) and ITBench's after the pin (scenario 67 added Wed Dec 16, 2026; scenario 56 changed Mon Dec 14, 2026) are not in this table; by his answer 1 they go into the next blind assessment together, at one common cutoff.
