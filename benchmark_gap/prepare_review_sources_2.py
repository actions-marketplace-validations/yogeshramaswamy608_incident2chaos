# prepare_review_sources_2.py: adds the three rows of the implementation-level review whose fault is not a
# feature flag of the OpenTelemetry demo (rows 4, 48 and 80) to implementation_review_sources.csv. For each row
# it finds the lines that carry the fault in SREGym's own files and, for rows 4 and 80, in Train Ticket at the
# commit SREGym's pinned submodule names. Nothing here labels a row: it only locates lines.
# Usage: python3 -I prepare_review_sources_2.py <sregym_dir> <sregym_applications_git_dir> <train_ticket_dir> <rows_csv> <sources_csv_in> <sources_csv_out>
# <sregym_dir> is a checkout of SREGym/SREGym at the pinned commit named in gap_table_rows.csv; <sregym_applications_git_dir>
# is a clone of SREGym/SREGym-applications; <train_ticket_dir> is a checkout of xlab-uiuc/train-ticket at the commit that
# submodule names; <sources_csv_in> is the file prepare_review_sources.py wrote (18 rows).
import csv, re, subprocess, sys, os
SREGYM, APPS, TT, ROWS_CSV, SRC_IN, OUT = sys.argv[1:7]
SREGYM_PIN = "148dded7ca2737ded1085e7dc7bbf2a8fcfe7861"
def git(d, *a):
    return subprocess.run(["git", "-C", d] + list(a), capture_output=True, text=True, check=True).stdout
# The pins, read from git: SREGym's commit, the submodule commit it names, and the Train Ticket commit that submodule names.
assert git(SREGYM, "rev-parse", "HEAD").strip() == SREGYM_PIN
APPS_PIN = git(SREGYM, "ls-tree", SREGYM_PIN, "SREGym-applications").split()[2]
TT_PIN = git(APPS, "ls-tree", APPS_PIN, "train-ticket").split()[2]
assert git(TT, "rev-parse", "HEAD").strip() == TT_PIN, "the Train Ticket checkout is not at the commit the submodule names"
def lines(root, path):
    return open(os.path.join(root, path), encoding="utf-8").read().split("\n")
def span(L, a, b, what, start=0, back=0):
    s = next((i for i in range(start, len(L)) if re.search(a, L[i])), None)
    assert s is not None, ("first line not found", what, a)
    e = next((i for i in range(s, len(L)) if re.search(b, L[i])), None)
    assert e is not None, ("last line not found", what, b)
    s -= back
    return ("L%d" % (s + 1) if s == e else "L%d-%d" % (s + 1, e + 1)), e
INJ = "sregym/generators/fault/inject_tt.py"
inj = lines(SREGYM, INJ)
inj_span = span(inj, r"def _set_fault_state", r'\["defaultVariant"\] = state', INJ)[0]
def problem(path, flag):
    L = lines(SREGYM, path)
    return "SREGym %s %s" % (path, span(L, r"def inject_fault", r'fault_type="%s"' % flag, path)[0])
rows = {int(r["row"]): r for r in csv.DictReader(open(ROWS_CSV, encoding="utf-8"))}
TT_NOTE = "SREGym %s; xlab-uiuc/train-ticket %s, the commit SREGym's pinned submodule SREGym-applications (%s) names" % (SREGYM_PIN, TT_PIN, APPS_PIN)
new = []

# Row 4: flag tt-feat-17, the voucher service.
r = rows[4]; assert r["id"] == "trainticket_f17_nested_sql_select_clause_error" and r["commit"] == SREGYM_PIN
p = "ts-voucher-service/server.py"; L = lines(TT, p)
a, _ = span(L, r"Fault Injection Code Start", r"Fault Injection Code End", p)
s = next(i for i, l in enumerate(L) if re.search(r"def _simulate_nested_select_delay", l))
e = next(i for i in range(s, len(L)) if re.search(r"def queryOrderByIdAndType", L[i])) - 1
while not L[e].strip(): e -= 1
assert any('cur.execute("SELECT SLEEP(10);")' in l for l in L[s:e + 1])
lf = "sregym/resources/trainticket/locustfile.py"; LF = lines(SREGYM, lf)
new.append({"row": 4, "set": r["set"], "id": r["id"], "flag": "tt-feat-17", "demo_version": "",
            "supporting_source": "; ".join([problem("sregym/conductor/problems/apps/train_ticket/f17.py", "tt-feat-17"),
                "SREGym %s %s" % (INJ, inj_span), "train-ticket %s %s" % (p, a), "train-ticket %s L%d-%d" % (p, s + 1, e + 1),
                "SREGym %s %s" % (lf, span(LF, r"def request_voucher", r"timeout=5,", lf)[0])]),
            "pinned_revision": TT_NOTE})

# Row 80: flag tt-feat-22, the contacts service.
r = rows[80]; assert r["id"] == "trainticket_f22_sql_column_name_mismatch_error" and r["commit"] == SREGYM_PIN
base = "ts-contacts-service/src/main/java/contacts/"
ps, pr, pe = base + "service/ContactsServiceImpl.java", base + "repository/ContactsRepository.java", base + "entity/Contacts.java"
S = lines(TT, ps)
s1, e1 = span(S, r"FAULT F22: Conditionally execute", r'"Contact check failed", null\)', ps)
s2, _ = span(S, r"FAULT F22: Conditionally execute", r'"Contact check failed", null\)', ps, start=e1 + 1)
R = lines(TT, pr)
bad, eb = span(R, r"FAULT F22: SQL Column Missing Fault", r"Contacts findByAccountIdAndDocumentTypeAndDocumentType\(", pr, back=1)
good, _ = span(R, r"CORRECT query method", r"findByAccountIdAndDocumentTypeAndDocumentTypeCorrect\(", pr, start=eb + 1, back=1)
assert any("WHERE accountId = ?1" in l for l in R) and any("WHERE account_id = ?1" in l for l in R)
E = lines(TT, pe)
new.append({"row": 80, "set": r["set"], "id": r["id"], "flag": "tt-feat-22", "demo_version": "",
            "supporting_source": "; ".join([problem("sregym/conductor/problems/apps/train_ticket/f22.py", "tt-feat-22"),
                "SREGym %s %s" % (INJ, inj_span), "train-ticket %s %s" % (ps, s1), "train-ticket %s %s" % (ps, s2),
                "train-ticket %s %s" % (pr, bad), "train-ticket %s %s" % (pr, good),
                "train-ticket %s %s" % (pe, span(E, r'@Column\(name = "account_id"\)', r"private String accountId;", pe)[0])]),
            "pinned_revision": TT_NOTE})

# Row 48: no flag; SREGym's Saleor port renames a database column.
r = rows[48]; assert r["id"] == "trainticket_f22_sql_column_name_mismatch_error_saleor" and r["commit"] == SREGYM_PIN
pc, pp = "sregym/conductor/problems/apps/saleor/checkout.py", "sregym/conductor/problems/apps/saleor/ports.py"
C = lines(SREGYM, pc)
c1, ec = span(C, r"class SchemaColumnDriftSaleor\(Problem\):", r"back to \{self\.COLUMN\}", pc)
c2, _ = span(C, r"def fault_check", r"return require_checkout\(self, oracle\)", pc, start=ec + 1)
assert any("RENAME COLUMN {self.COLUMN} TO {self.DRIFTED}" in l for l in C)
P = lines(SREGYM, pp)
new.append({"row": 48, "set": r["set"], "id": r["id"], "flag": "", "demo_version": "",
            "supporting_source": "; ".join(["SREGym %s %s" % (pp, span(P, r'"trainticket_f22_sql_column_name_mismatch_error": \(', r"SchemaColumnDriftSaleor,", pp)[0]),
                "SREGym %s %s" % (pc, c1), "SREGym %s %s" % (pc, c2)]),
            "pinned_revision": "SREGym %s" % SREGYM_PIN})

old = list(csv.DictReader(open(SRC_IN, encoding="utf-8")))
assert len(old) == 18 and not {int(x["row"]) for x in old} & {4, 48, 80}
out = sorted(old + new, key=lambda x: int(x["row"]))
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(old[0])); w.writeheader(); w.writerows(out)
print(len(out), "rows written;", "Train Ticket pin", TT_PIN, "submodule pin", APPS_PIN)
for x in new: print(x["row"], x["supporting_source"])
