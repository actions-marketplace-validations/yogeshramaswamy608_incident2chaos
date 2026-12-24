# His matching rule, word for word

Copied by script from the workbook page "Benchmark matching rule" (Mon Dec 14, 2026). The questions are in bold; every other line is his. One count of his differs from the table: he wrote 152 registered and 17 unregistered identifiers, and at the pinned commit the 169 are 147 registered and 22 not registered (11 with no registry entry, 7 commented-out entries, 4 named only in the saturated list). His rule is applied to those counts, as `README.md` reports.

**Your matching rule. When does a fault in one of the three lists count as a match to one of your codebook classes? Why?**

I’d match each fault based on what the benchmark deliberately injects, which component it affects and whether the failure meets the codebook’s definition and scope.

For example, in the SREGym paper, intermittent disk read errors cause MongoDB to crash. I’d classify that as F12, storage failure. The crash is a consequence.

That distinction matters because several different failures can produce the same customer-visible symptom.

I’d exclude background noise and record the source and revision supporting each match.

**A fault that fits two of your classes, or none. What does your rule do with it, and why?**

I’d credit both classes when the scenario deliberately introduces both failures. For example, injecting network latency and packet loss together covers F5 and F6.

If two classes are plausible but the implementation doesn’t establish which applies, I’d mark the fault ambiguous and credit neither.

If no class fits, I’d mark it unmatched and record why. I’d keep those cases visible because they may expose gaps in my codebook.

**Which rows count. Does your rule cover AIOpsLab's 15 commented-out entries, SREGym's 169 repository-only problems, and ITBench's archived and non-SRE scenarios? How are SREGym's problems ported from the other two counted? Why?**

**AIOpsLab:** I’d exclude the 15 commented-out entries and three no-fault controls. I’d count identical injections once across detection, localization, analysis and mitigation tasks.

**SREGym:** I’d use the 90 published problems from version 1.0 and flag the 20 subsequently removed from the registry.

Of the 169 additional repository identifiers, I’d evaluate the 152 registered problems separately. I’d retain the 17 unregistered identifiers for reference without awarding coverage.

**ITBench:** I’d include the 26 injection entries across 24 current public site reliability engineering scenarios. I’d exclude archived scenarios and those outside that domain.

**Ported problems:** I’d include them in SREGym’s coverage because they represent failures the benchmark supports. I’d verify each port against its own implementation.

The paper identifies 34 direct ports from AIOpsLab and ITBench. The repository identifies 20 of the 90 published problems as originating from AIOpsLab. I wouldn’t infer the remaining origins.

Ultimately, I want to know which of my 20 fault classes each benchmark covers.

I’d count each class once per benchmark and once across the combined set. Repeating a fault across tasks, applications or benchmarks shouldn’t increase coverage.
