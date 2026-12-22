# build_xlsx.py: the gap table as one Excel file for his reading, every count a formula over the Rows sheet.
import csv, json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
OUT, XL = sys.argv[1], sys.argv[2]
T = list(csv.DictReader(open(OUT + "/gap_table.csv", encoding="utf-8")))
R = list(csv.DictReader(open(OUT + "/gap_table_rows.csv", encoding="utf-8")))
F = "Arial"
H = Font(name=F, bold=True); N = Font(name=F); TITLE = Font(name=F, bold=True, size=13)
FILL = PatternFill("solid", fgColor="D9E1F2"); GAP = PatternFill("solid", fgColor="FCE4D6")
thin = Side(style="thin", color="BFBFBF"); B = Border(left=thin, right=thin, top=thin, bottom=thin)
WR = Alignment(wrap_text=True, vertical="top")
wb = Workbook()

# Rows
ws = wb.active; ws.title = "Rows"
cols = ["row", "set", "id", "name", "where", "injection", "source", "commit", "his_label", "his_classes", "opus_5_5", "fable_5_2", "runs_agree", "source_check"]
ws.append(cols + ["classes_padded"])
for r in R:
    ws.append([int(r["row"])] + [r[c] for c in cols[1:]] + [None])
n = len(R) + 1
for i in range(2, n + 1):
    ws.cell(i, 15, '=" "&J%d&" "' % i)
for c in ws[1]: c.font = H; c.fill = FILL
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = N
for j, w in enumerate([6, 16, 44, 34, 30, 60, 34, 12, 12, 12, 12, 12, 11, 12, 14], 1):
    ws.column_dimensions[get_column_letter(j)].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = "A1:O%d" % n

# Gap table
g = wb.create_sheet("Gap table", 0)
g["A1"] = "Benchmark gap table on his 294 final labels, codebook version 4"; g["A1"].font = TITLE
g["A2"] = "Each count is the number of rows he labelled with that class; 0 is a gap. A row with two classes counts under both. Coverage is yes or no per benchmark, as his rule counts it."
g["A2"].font = N; g["A2"].alignment = WR; g.merge_cells("A2:K2"); g.row_dimensions[2].height = 30
hdr = ["Class", "Fault class (codebook v4)", "Injectable (A, P, N)", "AIOpsLab", "SREGym, 90 published", "ITBench", "Published lists, rows", "Covered by the published lists", "SREGym, repository only", "Covered with repository-only rows"]
for j, h in enumerate(hdr, 1):
    c = g.cell(4, j, h); c.font = H; c.fill = FILL; c.alignment = WR; c.border = B
sets = {4: "aiopslab", 5: "sregym_paper", 6: "itbench", 9: "sregym_repo"}
for k, t in enumerate(T):
    r = 5 + k
    g.cell(r, 1, t["class"]); g.cell(r, 2, t["fault class"]); g.cell(r, 3, t["injectable by Chaos Mesh or LitmusChaos"])
    for col, s in sets.items():
        g.cell(r, col, '=COUNTIFS(Rows!$B$2:$B$%d,"%s",Rows!$O$2:$O$%d,"* "&$A%d&" *")' % (n, s, n, r))
    g.cell(r, 7, "=D%d+E%d+F%d" % (r, r, r))
    g.cell(r, 8, '=IF(G%d>0,"yes","no")' % r)
    g.cell(r, 10, '=IF(G%d+I%d>0,"yes","no")' % (r, r))
    for j in range(1, 11):
        c = g.cell(r, j); c.font = N; c.border = B; c.alignment = Alignment(vertical="top", wrap_text=(j == 2))
        if t["Covered by the published lists"] == "no": c.fill = GAP
last = 4 + len(T)
s = last + 2
g.cell(s, 1, "Classes covered, published lists").font = H
g.cell(s, 7, '=COUNTIF(H5:H%d,"yes")' % last)
g.cell(s + 1, 1, "Classes covered, with repository-only rows").font = H
g.cell(s + 1, 7, '=COUNTIF(J5:J%d,"yes")' % last)
g.cell(s + 2, 1, "Rows per set").font = H
for col, st in sets.items():
    g.cell(s + 2, col, '=COUNTIF(Rows!$B$2:$B$%d,"%s")' % (n, st))
for rr in (s, s + 1, s + 2):
    for j in range(1, 11): g.cell(rr, j).font = H if j == 1 else N
g.cell(s + 4, 1, "Shaded rows: classes no published list covers. Injectable: A, a built-in fault of Chaos Mesh or LitmusChaos injects it; P, only an approximation; N, neither tool (codebook v4, section 3).").font = N
for j, w in enumerate([7, 46, 11, 11, 13, 10, 12, 14, 13, 15], 1):
    g.column_dimensions[get_column_letter(j)].width = w
g.freeze_panes = "C5"

# Figures
f = wb.create_sheet("Figures", 1)
f["A1"] = "The three figures beside the table (ruling item 2.4)"; f["A1"].font = TITLE
rows = [
    ("Rows labelled by him", "=COUNTA(Rows!A2:A%d)" % n),
    ("Rows where the two model runs agree", '=COUNTIF(Rows!M2:M%d,"True")' % n),
    ("Of those, his label equals the agreed label", '=SUMPRODUCT((Rows!M2:M%d="True")*(Rows!I2:I%d=Rows!K2:K%d))' % (n, n, n)),
    ("Share", "=B4/B3"),
    ("Rows where the two runs differ", '=COUNTIF(Rows!M2:M%d,"False")' % n),
    ("Of those, his label equals Fable 5.2's", '=SUMPRODUCT((Rows!M2:M%d="False")*(Rows!I2:I%d=Rows!L2:L%d))' % (n, n, n)),
    ("Of those, his label equals Opus 5.5's", '=SUMPRODUCT((Rows!M2:M%d="False")*(Rows!I2:I%d=Rows!K2:K%d))' % (n, n, n)),
    ("Of those, neither", "=B6-B7-B8"),
    ("His statuses: matched", '=COUNTIF(Rows!J2:J%d,"F*")' % n),
    ("His statuses: ambiguous", '=COUNTIF(Rows!I2:I%d,"ambiguous")' % n),
    ("His statuses: unmatched", '=COUNTIF(Rows!I2:I%d,"unmatched")' % n),
    ("Rows whose cited source lines were checked at the pinned commit and passed", '=COUNTIF(Rows!N2:N%d,"PASS")' % n),
]
for k, (a, b) in enumerate(rows, 2):
    f.cell(k, 1, a).font = N; c = f.cell(k, 2, b); c.font = N
f["B5"].number_format = "0.0%"
f.cell(15, 1, "Both model runs (Opus 5.5 and Fable 5.2, Mon Dec 14, 2026, codebook version 3) are released with the table, each label in the Rows sheet.").font = N
f.column_dimensions["A"].width = 70; f.column_dimensions["B"].width = 12

# Sources
so = wb.create_sheet("Sources")
lines = [
    ("Benchmark", "Pinned at", "Rows counted"),
    ("AIOpsLab, github.com/microsoft/AIOpsLab", "576c3f080c7ae2459a972afd4a2f8d5f01828430 (Mon Oct 19, 2026)", "31: active registry entries, identical injections once, no-fault controls and commented-out entries left out"),
    ("SREGym, arXiv 2605.07161 v4 and github.com/SREGym/SREGym", "148dded7ca2737ded1085e7dc7bbf2a8fcfe7861 (Sun Nov 15, 2026)", "90 published problems; 147 registered repository-only problems apart; 22 unregistered kept for reference, no coverage"),
    ("ITBench, github.com/itbench-hub/ITBench", "8fff2fde8065fd9d2e645702e907dd9842d378b3 (Sun Dec 13, 2026)", "26 fault injections in the 24 current SRE scenarios"),
    ("Codebook", "version 4, Wed Dec 16, 2026", "20 fault classes F1 to F20"),
]
for k, l in enumerate(lines, 1):
    for j, v in enumerate(l, 1):
        c = so.cell(k, j, v); c.font = H if k == 1 else N; c.alignment = WR
for j, w in enumerate([46, 44, 70], 1): so.column_dimensions[get_column_letter(j)].width = w
wb.save(XL)
