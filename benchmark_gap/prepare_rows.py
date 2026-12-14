# prepare_rows.py: builds rows.jsonl, the rows his matching rule counts, copied by script from the
# project records claude/Duet_Work_Order_11_2026-12-12.txt (AIOpsLab) and
# claude/Duet_Work_Order_13_Replies_2026-12-14.txt (task D1: SREGym, ITBench). His rule, which rows count
# (workbook page "Benchmark matching rule", Dec 14, 2026, question 3), is applied here and nowhere else:
#   AIOpsLab: the 15 commented-out entries and the three no-fault controls are left out; identical injections
#     across detection, localization, analysis and mitigation tasks count once.
#   SREGym: the 90 published problems count, the 20 no longer registered are flagged; the other repository
#     ids that registry.py registers are evaluated separately (set "sregym_repo"); unregistered ids are kept
#     for reference and award no coverage (set "sregym_reference").
#   ITBench: the 26 injection entries of the 24 current SRE scenarios count; archived and non-SRE are left out.
import json, re, sys
def blocks(fn):
    L = open(fn, encoding="utf-8").read().split("\n"); out = []; i = 0
    while i < len(L):
        if L[i].strip() == "```" and i + 1 < len(L) and L[i + 1].startswith("benchmark\t"):
            j = i + 1
            while L[j].strip() != "```": j += 1
            h = L[i + 1].split("\t"); out.append([dict(zip(h, r.split("\t"))) for r in L[i + 2:j]]); i = j
        i += 1
    return out
W11 = blocks(sys.argv[1]); W13 = blocks(sys.argv[2])
aio = W11[0] + W11[1]; sre90 = W13[0] + W13[1]; sre_other = W13[2] + W13[3] + W13[4] + W13[5]; itb = W13[6]
assert (len(aio), len(sre90), len(sre_other), len(itb)) == (104, 90, 169, 26)
rows = []; seen = {}
for r in aio:
    if "(commented out)" in r["source"] or r["fault name as written"] == "no_op": continue
    key = (r["fault name as written"], r["layer or component"], r["how it is injected"])
    if key in seen: seen[key]["task_ids"].append(r["fault id"]); continue
    d = {"set": "aiopslab", "id": r["fault id"], "task_ids": [r["fault id"]], "name": r["fault name as written"],
         "where": r["layer or component"], "injection": r["how it is injected"], "source": r["source"], "commit": "576c3f080c7ae2459a972afd4a2f8d5f01828430"}
    seen[key] = d; rows.append(d)
def sre(r, s):
    inj = r["how it is injected"]
    return {"set": s, "id": r["fault id"], "name": r["fault name as written"], "where": r["layer or component"], "injection": inj,
            "origin": r.get("origin as the repository writes it", ""), "source": r.get("source", ""),
            "no_longer_registered": "not registered; Saturated problems comment" in inj, "commit": "148dded7ca2737ded1085e7dc7bbf2a8fcfe7861"}
for r in sre90: rows.append(sre(r, "sregym_paper"))
for r in sre_other:
    inj = r["how it is injected"]
    unreg = ("reg: no entry" in inj) or ("commented-out entry" in inj) or ("not registered; Saturated problems comment" in inj)
    rows.append(sre(r, "sregym_reference" if unreg else "sregym_repo"))
for r in itb:
    rows.append({"set": "itbench", "id": r["scenario id"] + "/" + r["fault id"], "name": r["fault name as written"], "where": r["layer or component"],
                 "injection": r["how it is injected"], "source": r.get("source", ""), "commit": "8fff2fde8065fd9d2e645702e907dd9842d378b3"})
with open("rows.jsonl", "w", encoding="utf-8") as f:
    for d in rows: f.write(json.dumps(d, ensure_ascii=False) + "\n")
from collections import Counter
print(Counter(d["set"] for d in rows), "sregym_paper flagged", sum(d.get("no_longer_registered", False) for d in rows if d["set"] == "sregym_paper"))
