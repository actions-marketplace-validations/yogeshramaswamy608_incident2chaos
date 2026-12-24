# The author's choices for the GitHub Action

The GitHub Action of release 0.3.0 and its badge were built on these answers and decisions of the author, Yogesh Ramaswamy. They are his own words of Dec 7 and Dec 8, 2026, copied unchanged.

## His answers, Dec 7, 2026

**1. Who adds it. Which team would add this check to its own repository, and what makes them add it?**

A site reliability team that owns its postmortems and plans failure drills. I’d add it when the team wants to know which failures from past incidents it can test with the tools it already uses.

**2. What it checks. What does the check run on each push or pull request, and what does it read from the team's repository?**

On each push or pull request the team configures, the workflow installs `incident2chaos` and runs `incident2chaos badge`. It reads coded reports from a folder such as `postmortems/coded`. For each report, it checks whether Chaos Mesh or LitmusChaos can directly inject the primary fault type.

**3. What it reports. What does a run show the team, and what makes it fail?**

The log shows how many reports matched out of those that stated a primary fault, plus the percentage. The action also writes a badge. With `min-share: 0.5`, a share below 50% fails the step. Exactly 50% passes. A folder with no coded reports also fails.

**4. What the team does next. After a run, what does the team change or do with the result?**

I’d pick a matched incident, run a drill in staging, and check whether the service recovers. If an important failure has no direct match, I’d assign someone to work out how to test it.

**5. The badge. What should the badge say, in your words?**

If three of five reports with a stated primary fault match, I’d use **“Primary faults we can inject: 3 of 5 (60%).”**

**6. What it must never do. Name anything the check must not touch, send or change.**

The check must never run a fault experiment, touch production, read secrets, or send postmortem contents to an outside service. The badge should be the only repository file it writes. The team decides whether to publish it.

## His decisions, Dec 8, 2026

I’d make both changes in the build.

Zero matches out of five reports is 0%. Zero reports with a stated primary fault gives the team no percentage to report.

1. Fail the check when no report states a primary fault. Write a neutral badge saying “No primary faults stated.” The log should show how many reports were read and why none could be scored. I’d fail this case even when `min-share` is unset. Today it passes when the minimum is unset or explicitly set to zero.

2. Change the badge itself. Today it says “chaos coverage 60%.” I’d change it to “Primary faults we can inject: 3 of 5 (60%).” Here, five means five reports that state a primary fault. Each report counts once, even if several name the same fault type.

I’d verify one boundary in the build. If five reports state a primary fault and none match, the badge should say “Primary faults we can inject: 0 of 5 (0%).” That run should pass with no minimum or a zero minimum and fail with any positive minimum.

## His yes on the two build choices, Dec 8, 2026

1. If the folder contains reports but none states a primary fault, exit with code `2`, as for an empty folder. Write a grey “No primary faults stated” badge without a percentage.

2. If reports can be scored, show the count and percentage. Use exit code `1` only when the measured share is below the configured minimum.
