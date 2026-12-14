# coverage.py: his counting rule ("I'd count each class once per benchmark and once across the combined set"):
# for each of his classes, whether each benchmark covers it, from the matched rows of classify.py's output.
# SREGym's repository-only problems are shown in their own column, as his rule evaluates them separately;
# reference rows award no coverage; ambiguous and unmatched rows are listed, never credited.
import json, re, sys, csv
res = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
codebook = open(sys.argv[2], encoding="utf-8").read()
classes = sorted(set(re.findall(r"^(F\d+) ", codebook, re.M)) - {"F99"}, key=lambda c: int(c[1:]))  # F99 "Not stated" is no fault class: his 20 are F1 to F20
for r in res:
    if r.get("status") == "matched" and not set(r.get("classes", [])) & set(classes): r["status"] = "unmatched"; r["reason"] = "Only F99 (Not stated) was given, so no class of his is credited. " + (r.get("reason") or "")
cols = [("AIOpsLab", {"aiopslab"}), ("SREGym, 90 published", {"sregym_paper"}), ("SREGym, repository only", {"sregym_repo"}), ("ITBench", {"itbench"})]
w = csv.writer(open(sys.argv[3], "w", newline="", encoding="utf-8"))
w.writerow(["class"] + [c for c, _ in cols] + ["Combined, published lists", "Rows matched"])
for k in classes:
    cov = [any(k in r.get("classes", []) for r in res if r["set"] in s and r.get("status") == "matched") for _, s in cols]
    comb = cov[0] or cov[1] or cov[3]
    n = sum(1 for r in res if r.get("status") == "matched" and k in r.get("classes", []))
    w.writerow([k] + ["yes" if c else "no" for c in cov] + ["yes" if comb else "no", n])
other = [r for r in res if r.get("status") != "matched"]
json.dump([{k: r.get(k) for k in ("set", "id", "name", "status", "plausible", "reason")} for r in other], open(sys.argv[4], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(classes), "classes;", len(other), "rows ambiguous, unmatched or in error")
