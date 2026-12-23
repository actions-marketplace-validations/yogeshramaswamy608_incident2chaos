# build_correction.py: builds the implementation-level correction of the gap table from his answers of Tue Dec 22, 2026.
# Inputs: implementation_review_answers.md (his answers on the 16 flag rows and on rows 191 and 50, word for word),
# implementation_review_answers_2.md (his answers on rows 4, 48 and 80, his reading of the corrected counts and what a
# maintainer should take from the gaps, word for word), implementation_review_sources.csv (the lines that carry each
# fault, from prepare_review_sources.py and prepare_review_sources_2.py), gap_table_rows.csv and gap_table.csv (his
# description-level labels and table, unchanged), codebook_v4.md. Every label below is read from his answers; no label
# is set here. The last part checks every count of his reading against the counts built here and stops if one differs.
# Usage: python3 -I build_correction.py <in_dir> <out_dir>
import csv, json, re, sys, os
from collections import Counter
IN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
ans = open(os.path.join(IN, "implementation_review_answers.md"), encoding="utf-8").read()
ans2 = open(os.path.join(IN, "implementation_review_answers_2.md"), encoding="utf-8").read()
src = {int(r["row"]): r for r in csv.DictReader(open(os.path.join(IN, "implementation_review_sources.csv"), encoding="utf-8"))}
rows = list(csv.DictReader(open(os.path.join(IN, "gap_table_rows.csv"), encoding="utf-8")))
assert len(rows) == 294
cb = open(os.path.join(IN, "codebook_v4.md"), encoding="utf-8").read()
classes = []
for line in cb.split("\n"):
    m = re.match(r"^(F\d+) (.+?)\. ", line)
    if not m or m.group(1) == "F99": continue
    inj = re.findall(r"(?<=\. )([ANP])(?=\.| in )", line)
    classes.append((m.group(1), m.group(2).split(", only")[0], inj[-1]))
classes = [c for c in classes if c[0] in {"F%d" % i for i in range(1, 21)}]
assert len(classes) == 20
CODES = [c[0] for c in classes]

# 1. His labels: the tables "Row | Label | Classes" of his answers (three in the first file, one in the second).
def labels(text):
    out = {}
    for m in re.finditer(r"(?m)^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", text):
        n, label, cls = int(m.group(1)), m.group(2), m.group(3)
        assert n not in out, n
        cl = [] if cls == "None" else cls.split()
        assert all(c in CODES for c in cl), (n, cls)
        assert label.split(",")[0] in ("Unmatched",) + tuple(CODES), (n, label)
        assert (label.split(",")[0] == "Unmatched") == (cl == []), (n, label, cls)
        out[n] = {"label": "unmatched" if not cl else " ".join(cl), "classes": cl, "stays": label.endswith(", stays")}
    return out
lab = labels(ans)
FLAG_ROWS = sorted(lab)
assert len(FLAG_ROWS) == 16, FLAG_ROWS
# 2. The two rows he cross-checked: his two sentences decide them, and each label is read from its sentence.
m191 = re.search(r"I would also correct SREGym row (191) from (F\d+) to (unmatched)\b", ans)
m50 = re.search(r"I would retain (F\d+) for the corresponding SREGym row (50)\b", ans)
assert m191 and m50 and m191.group(2) in CODES and m50.group(1) in CODES
lab[int(m191.group(1))] = {"label": m191.group(3), "classes": [], "stays": False}
lab[int(m50.group(2))] = {"label": m50.group(1), "classes": [m50.group(1)], "stays": True}
# 2b. The three rows he examined apart (rows 4, 48 and 80): the table of his second file.
lab2 = labels(ans2)
THREE = sorted(lab2)
assert THREE == [4, 48, 80] and not set(lab2) & set(lab), THREE
lab.update(lab2)
assert sorted(lab) == sorted(src), (sorted(lab), sorted(src))

# 3. His reason for each row: the lines under his heading "Row N." up to his next bold heading or table.
def reason(n):
    A = ans2 if n in THREE else ans
    m = re.search(r"(?m)^\*\*Row %d\. .*\*\*\s*$" % n, A)
    if not m:
        ps = [p for p in A.split("\n\n") if re.search(r"\brow %d\b" % n, p)]
        assert ps, n
        return " ".join(p.strip() for p in ps)
    out = []
    for p in A[m.end():].split("\n\n"):
        p = p.strip()
        if not p: continue
        if p.startswith("**") or p.startswith("|"): break
        out.append(p)
    return " ".join(out)
# 4. His three situations, in his words (the three list lines of his answer 5). He names the three and places rows 138 and
# 244 himself (activation problems). The rule below files every other row: a row he gives a class is the first situation;
# a row with no class whose reason of his speaks of activation, a variant or targeting is the third; any other row with no
# class is the second. The column "evidence" of implementation_review.csv is this filing, not a label of his.
assert "For rows 138 and 244, I would distinguish activation problems from genuine gaps in the codebook." in ans
i = ans.index("I would distinguish three situations in the supporting evidence.")
sit = [l[2:].strip() for l in ans[i:].split("\n") if l.startswith("- ")][:3]
assert len(sit) == 3 and sit[0].startswith("The implementation establishes") and sit[2].startswith("The benchmark")
def situation(n):
    if lab[n]["classes"]: return sit[0]
    return sit[2] if re.search(r"\bactivation\b|\bvariant\b|\btargeting\b", reason(n)) else sit[1]
grp = {k: sorted(n for n in lab if situation(n) == k) for k in sit}
assert grp[sit[2]] == [138, 244] and grp[sit[1]] == [4, 22, 58, 68, 98, 108, 191], grp

by = {int(r["row"]): r for r in rows}
assert by[191]["his_label"] == m191.group(2) and by[50]["his_label"] == m50.group(1)   # the labels his two sentences start from are the released ones
review = []
for n in sorted(lab):
    r, s = by[n], src[n]
    assert not lab[n]["stays"] or lab[n]["label"] == r["his_label"], (n, "he wrote stays, but the label differs")
    review.append({"row": n, "set": r["set"], "id": r["id"], "flag": s["flag"], "demo_version": s["demo_version"],
                   "description_label": r["his_label"], "description_classes": r["his_classes"],
                   "implementation_label": lab[n]["label"], "implementation_classes": " ".join(lab[n]["classes"]),
                   "changed": "yes" if lab[n]["label"] != r["his_label"] else "no", "evidence": situation(n),
                   "supporting_source": s["supporting_source"], "pinned_revision": s["pinned_revision"], "his_reason": reason(n)})
with open(os.path.join(OUT, "implementation_review.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(review[0])); w.writeheader(); w.writerows(review)

# 5. The corrected rows and table: his description-level label everywhere, his implementation-level label on the reviewed rows.
out_rows = []
for r in rows:
    n = int(r["row"]); d = dict(r)
    d["implementation_review"] = "yes" if n in lab else "no"
    d["corrected_label"] = lab[n]["label"] if n in lab else r["his_label"]
    d["corrected_classes"] = " ".join(lab[n]["classes"]) if n in lab else r["his_classes"]
    out_rows.append(d)
with open(os.path.join(OUT, "gap_table_rows_corrected.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0])); w.writeheader(); w.writerows(out_rows)
SETS = [("aiopslab", "AIOpsLab"), ("sregym_paper", "SREGym, 90 published"), ("itbench", "ITBench"), ("sregym_repo", "SREGym, repository only")]
PUB = {"aiopslab", "sregym_paper", "itbench"}
def table(col):
    t = []
    for k, name, inj in classes:
        per = {s: sum(1 for d in out_rows if d["set"] == s and k in d[col].split()) for s, _ in SETS}
        pub = sum(per[s] for s in PUB)
        t.append({"class": k, "fault class": name, "injectable by Chaos Mesh or LitmusChaos": inj, **{l: per[s] for s, l in SETS},
                  "Published lists, rows": pub, "Covered by the published lists": "yes" if pub else "no",
                  "Covered with repository-only rows": "yes" if pub or per["sregym_repo"] else "no"})
    return t
T0, T1 = table("his_classes"), table("corrected_classes")
old = list(csv.DictReader(open(os.path.join(IN, "gap_table.csv"), encoding="utf-8")))
assert [{k: str(v) for k, v in t.items()} for t in T0] == old, "the description-level table is not reproduced"
with open(os.path.join(OUT, "gap_table_corrected.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(T1[0])); w.writeheader(); w.writerows(T1)
GROUPS = [("AIOpsLab", {"aiopslab"}), ("SREGym published", {"sregym_paper"}), ("ITBench", {"itbench"}), ("SREGym repository-only", {"sregym_repo"}),
          ("SREGym published and repository-only", {"sregym_paper", "sregym_repo"}), ("Three published benchmark lists", PUB),
          ("Expanded analysis", PUB | {"sregym_repo"})]
def cover(col):
    c = {}
    for name, ss in GROUPS:
        cov = [k for k in CODES if any(d["set"] in ss and k in d[col].split() for d in out_rows)]
        c[name] = {"entries": sum(1 for d in out_rows if d["set"] in ss), "classes_covered": len(cov), "covered": cov, "not_covered": [k for k in CODES if k not in cov]}
    return c
C0, C1 = cover("his_classes"), cover("corrected_classes")
st = lambda col, lc: dict(Counter("matched" if d[col] else d[lc] for d in out_rows))
S0, S1 = st("his_classes", "his_label"), st("corrected_classes", "corrected_label")

# 6. Checks against his own words and counts in the first file (the 16 flag rows).
tab5 = {m.group(1): (sorted(int(x) for x in m.group(2).split(",")), int(m.group(3))) for m in re.finditer(r"(?m)^\|\s*(F\d+|Unmatched)\s*\|\s*([\d, ]+?)\s*\|\s*(\d+)\s*\|\s*$", ans)}
mine = {}
for n in FLAG_ROWS:
    for k in (lab[n]["classes"] or ["Unmatched"]): mine.setdefault(k, []).append(n)
assert {k: (sorted(v), len(v)) for k, v in mine.items()} == tab5, (mine, tab5)
assert "nine matched and seven unmatched" in ans and sum(1 for n in FLAG_ROWS if lab[n]["classes"]) == 9 and sum(1 for n in FLAG_ROWS if not lab[n]["classes"]) == 7
assert S0 == {"matched": 198, "ambiguous": 54, "unmatched": 42}, S0
assert sum(S1.values()) == 294

# 7. Checks against his reading of the corrected counts (the second file): each count he wrote equals the count built here.
def his_table(header):
    i = ans2.index(header)
    out = []
    for line in ans2[i:].split("\n")[2:]:
        if not line.startswith("|"): break
        out.append([c.strip().strip("*") for c in line.strip().strip("|").split("|")])
    return out
changed = [r["row"] for r in review if r["changed"] == "yes"]
unchanged = [r["row"] for r in review if r["changed"] == "no"]
assert "The original description-level assessment covered 294 entries across three benchmarks." in ans2
assert "The targeted implementation-level review covered 21 entries. Seventeen classifications changed and four remained unchanged." in ans2
assert (len(review), len(changed), len(unchanged)) == (21, 17, 4), (len(review), len(changed), len(unchanged))
t = his_table("| Classification | Original | Corrected |")
assert [x[0] for x in t] == ["Matched", "Ambiguous", "Unmatched", "Total"], t
for name, o, c in t[:3]:
    assert (S0[name.lower()], S1[name.lower()]) == (int(o), int(c)), (name, S0, S1)
assert t[3][1:] == ["294", "294"]
t = his_table("| Benchmark | Entries | Classes covered | Coverage |")
assert [x[0] for x in t] == [g[0] for g in GROUPS], t
for name, entries, k, pct in t:
    assert C1[name]["entries"] == int(entries), (name, entries)
    assert k == "%d/20" % C1[name]["classes_covered"], (name, k, C1[name]["classes_covered"])
    assert pct == "%d%%" % round(100 * C1[name]["classes_covered"] / 20) and (100 * C1[name]["classes_covered"]) % 20 == 0, (name, pct)
assert "The three published lists cover 16 of the 20 fault classes. The four remaining gaps are F3, F4, F8 and F13." in ans2
assert C1["Three published benchmark lists"]["not_covered"] == ["F3", "F4", "F8", "F13"]
assert "Including the 147 additional SREGym repository-only entries increases coverage to 17 of 20 classes. The three remaining gaps are F3, F4 and F8." in ans2
assert C1["Expanded analysis"]["not_covered"] == ["F3", "F4", "F8"] and C1["SREGym repository-only"]["entries"] == 147
f13 = [(int(d["row"]), d["set"]) for d in out_rows if "F13" in d["corrected_classes"].split()]
assert re.search(r"represented by SREGym.s repository-only row 177\.", ans2) and f13 == [(177, "sregym_repo")], f13
f14 = sorted(int(d["row"]) for d in out_rows if "F14" in d["corrected_classes"].split())
assert "Seven entries establish F14 coverage through static implementation review." in ans2 and len(f14) == 7, f14
t = his_table("| Benchmark | F14 rows |")
F14SET = {"AIOpsLab": "aiopslab", "SREGym published": "sregym_paper", "SREGym repository-only": "sregym_repo"}
assert [x[0] for x in t] == list(F14SET), t
for name, rws in t:
    assert sorted(int(x) for x in rws.split(",")) == sorted(int(d["row"]) for d in out_rows if d["set"] == F14SET[name] and "F14" in d["corrected_classes"].split()), (name, rws)
assert not [d for d in out_rows if d["set"] == "itbench" and "F14" in d["corrected_classes"].split()]
# His answer 3 names three traffic-generation rows; they are the three "flood homepage" rows.
assert "particularly rows 127, 183 and 268" in ans2 and all("loadgenerator_flood_homepage" in by[n]["id"] for n in (127, 183, 268))

fig = {"reviewed_rows": sorted(lab), "flag_rows": FLAG_ROWS, "cross_checked_rows": [50, 191], "rows_examined_apart": THREE,
       "changed_rows": changed, "unchanged_rows": unchanged, "situations": {k: v for k, v in grp.items()},
       "statuses_description_level": S0, "statuses_corrected": S1, "f14_rows_corrected": f14,
       "coverage_description_level": C0, "coverage_corrected": C1,
       "not_covered_published_corrected": C1["Three published benchmark lists"]["not_covered"],
       "not_covered_expanded_corrected": C1["Expanded analysis"]["not_covered"],
       "his_reading_checked": "every count of his reading of Tue Dec 22, 2026 equals the count built here"}
json.dump(fig, open(os.path.join(OUT, "correction_figures.json"), "w"), indent=1)
print("statuses", S0, "->", S1); print("F14 rows", f14)
for name in C1: print("%-40s %3d entries  %2d -> %2d of 20   not covered now: %s" % (name, C1[name]["entries"], C0[name]["classes_covered"], C1[name]["classes_covered"], " ".join(C1[name]["not_covered"])))
print("changed", changed, "unchanged", unchanged)
for t0, t1 in zip(T0, T1):
    if t0 != t1: print("  ", t1["class"], {k: (t0[k], t1[k]) for k in t1 if t0[k] != t1[k]})
print("his reading: every count checked, all equal")
