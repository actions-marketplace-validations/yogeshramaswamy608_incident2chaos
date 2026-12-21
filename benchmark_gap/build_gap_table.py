# build_gap_table.py: builds the benchmark gap table on his 294 final labels (codebook version 4).
# Inputs: rows.jsonl (the 294 counted rows and 22 reference rows), blind_labels_compared_2026-12-17.csv
# (his labels and both model runs), codebook_v4.md, source_check.csv. Every count is computed here from his labels;
# no label is changed. Usage: python3 -I build_gap_table.py <in_dir> <out_dir>
import csv, json, re, sys, os
from collections import Counter
IN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
rows = [json.loads(l) for l in open(os.path.join(IN, "rows.jsonl"), encoding="utf-8")]
cmp_ = {(r["set"], r["id"], r["where"]): r for r in csv.DictReader(open(os.path.join(IN, "blind_labels_compared_2026-12-17.csv"), encoding="utf-8"))}
chk = {(r["set"], r["id"], r["row"]): r for r in csv.DictReader(open(os.path.join(IN, "source_check.csv"), encoding="utf-8"))}
cb = open(os.path.join(IN, "codebook_v4.md"), encoding="utf-8").read()
classes = []
for line in cb.split("\n"):
    m = re.match(r"^(F\d+) (.+?)\. ", line)
    if not m or m.group(1) == "F99": continue
    inj = re.findall(r"(?<=\. )([ANP])(?=\.| in )", line)
    classes.append((m.group(1), m.group(2).split(", only")[0], inj[-1]))
classes = [c for c in classes if c[0] in {"F%d" % i for i in range(1, 21)}]
assert len(classes) == 20, len(classes)
SETS = [("aiopslab", "AIOpsLab"), ("sregym_paper", "SREGym, 90 published"), ("itbench", "ITBench"), ("sregym_repo", "SREGym, repository only")]
PUB = {"aiopslab", "sregym_paper", "itbench"}

counted = []
for j, r in enumerate(rows, 1):
    r["_line"] = str(j)
    if r["set"] != "sregym_reference": counted.append(r)
assert len(counted) == 294 and len(cmp_) == 294
out_rows = []
for i, r in enumerate(counted, 1):
    c = cmp_[(r["set"], r["id"], r["where"])]
    lab = c["his_compared"].split()
    out_rows.append({"row": c["row"], "set": r["set"], "id": r["id"], "name": r["name"], "where": r["where"], "injection": r["injection"],
                     "source": r["source"], "commit": r["commit"], "his_label": c["his_compared"],
                     "his_classes": " ".join(x for x in lab if x.startswith("F")),
                     "opus_5_5": c["opus"], "fable_5_2": c["fable"], "runs_agree": c["runs_agree"],
                     "source_check": chk[(r["set"], r["id"], r["_line"])]["result"]})
out_rows.sort(key=lambda d: int(d["row"]))

def n(cls, sets):
    return sum(1 for d in out_rows if d["set"] in sets and cls in d["his_classes"].split())

table = []
for k, name, inj in classes:
    per = {s: n(k, {s}) for s, _ in SETS}
    pub = sum(per[s] for s in PUB)
    table.append({"class": k, "fault class": name, "injectable by Chaos Mesh or LitmusChaos": inj,
                  **{lab: per[s] for s, lab in SETS}, "Published lists, rows": pub,
                  "Covered by the published lists": "yes" if pub else "no",
                  "Covered with repository-only rows": "yes" if pub or per["sregym_repo"] else "no"})

# His reading, checked here once more (claude/Gap_Table_His_Reading_2026-12-17.txt)
cnt = Counter(d["set"] for d in out_rows)
assert (cnt["sregym_paper"], cnt["aiopslab"], cnt["itbench"], cnt["sregym_repo"]) == (90, 31, 26, 147)
unc = [t["class"] for t in table if t["Covered by the published lists"] == "no"]
assert unc == ["F3", "F4", "F8", "F13", "F14"], unc
assert [t["class"] for t in table if t["Covered with repository-only rows"] == "no"] == ["F3", "F4", "F8", "F14"]
assert [d["row"] for d in out_rows if "F13" in d["his_classes"].split()] == ["177"]
assert not any("F14" in d["his_classes"].split() for d in out_rows)
agreed = [d for d in out_rows if d["runs_agree"] == "True"]; diff = [d for d in out_rows if d["runs_agree"] != "True"]
fig = {"agreed": len(agreed), "his_eq_agreed": sum(d["his_label"] == d["opus_5_5"] for d in agreed),
       "diff": len(diff), "his_eq_fable": sum(d["his_label"] == d["fable_5_2"] for d in diff),
       "his_eq_opus": sum(d["his_label"] == d["opus_5_5"] for d in diff)}
fig["neither"] = fig["diff"] - fig["his_eq_fable"] - fig["his_eq_opus"]
assert (fig["agreed"], fig["his_eq_agreed"], fig["diff"], fig["his_eq_fable"], fig["his_eq_opus"], fig["neither"]) == (205, 144, 89, 54, 15, 20), fig
status = Counter("matched" if d["his_classes"] else d["his_label"] for d in out_rows)

with open(os.path.join(OUT, "gap_table.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(table[0])); w.writeheader(); w.writerows(table)
with open(os.path.join(OUT, "gap_table_rows.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0])); w.writeheader(); w.writerows(out_rows)
json.dump({"figures": fig, "his_statuses": status, "rows_by_set": cnt}, open(os.path.join(OUT, "figures.json"), "w"), indent=1)
print(fig, dict(status), dict(cnt))
for t in table: print(t)
