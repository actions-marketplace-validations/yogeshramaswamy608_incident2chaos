# source_check.py: reads each of the gap table's rows against its benchmark's source at the pinned commit.
# For every file and line the row's "source" cell cites, the file must exist at the pin and the line must exist,
# and the row's own words (its id, fault name, class or quoted text) must stand on the cited lines.
# Usage: python3 -I source_check.py rows.jsonl repos_dir out.csv
import json, re, sys, csv, os

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
REPOS = sys.argv[2]
ROOT = {"aiopslab": "AIOpsLab", "sregym_paper": "SREGym", "sregym_repo": "SREGym", "sregym_reference": "SREGym", "itbench": "ITBench"}
cache = {}

def lines(repo, path):
    k = (repo, path)
    if k not in cache:
        p = os.path.join(REPOS, repo, path)
        cache[k] = open(p, encoding="utf-8", errors="replace").read().split("\n") if os.path.isfile(p) else None
    return cache[k]

def norm(s):
    return re.sub(r"\s+", " ", s.replace("`", "").replace("\\_", "_")).strip().lower()

def span(repo, path, a, b, tol=0):
    L = lines(repo, path)
    if L is None: return None, "file missing: " + path
    if a < 1 or b > len(L): return None, "line out of range: %s L%d-%d (file has %d)" % (path, a, b, len(L))
    return "\n".join(L[max(0, a - 1 - tol):min(len(L), b + tol)]), ""

def has(text, *tokens):
    t = norm(text)
    return any(tok and norm(tok) in t for tok in tokens)

def rng(s):
    m = re.match(r"L?(\d+)(?:-(\d+))?", s.strip())
    return int(m.group(1)), int(m.group(2) or m.group(1))

out = []
for i, r in enumerate(rows, 1):
    s, src, repo = r["set"], r["source"], ROOT[r["set"]]
    probs, checks = [], 0
    def need(ok, msg):
        global checks
        checks += 1
        if not ok: probs.append(msg)
    if s == "aiopslab":
        func = re.match(r"\w+\.(\w+)", r["injection"]).group(1)
        quote = re.search(r'"([^"]{12,})"', r["injection"])
        for part in src.split("; "):
            path, ln = part.split(":")
            path = path.replace("P/", "aiopslab/orchestrator/problems/").replace("G/", "aiopslab/generators/fault/")
            a, b = rng(ln.replace(" (commented out)", ""))
            txt, err = span(repo, path, a, b)
            if err: need(False, err); continue
            if path.endswith("registry.py"): need(has(txt, r["id"]), "registry line has not the id: " + part)
            elif "/generators/" in path:
                need(has(txt, "def " + func), "injector lines have not def " + func + ": " + part)
                if quote and not quote.group(1).startswith("#") and "inject_fault(" not in r["injection"]:
                    need(has(txt, quote.group(1)), "injector lines have not the quoted docstring: " + part)
            else:
                flag = re.search(r'inject_fault\("(\w+)"\)', r["injection"])
                need(has(txt, r["name"], func, flag.group(1) if flag else ""), "problem lines name neither fault nor injector: " + part)
    elif s.startswith("sregym"):
        inj = r["injection"]
        pl = re.search(r"PL: (.*?)(?: \|\| |$)", inj)
        regcls = re.search(r'": ([A-Za-z_]\w*)\s*$', inj) or re.search(r"-> (\w+)", inj)
        keys = re.findall(r"key (\S+?)(?: |$|,)", inj)
        for part in re.split(r"; ", re.sub(r"^Fig\. \d+ and \d+ row \d+; ?", "", src)):
            if not part: continue
            m = re.match(r"(PL|reg|[\w/.]+) (L.*)$", part)
            who, lns = m.group(1), m.group(2)
            path = {"PL": "Problem List.md", "reg": "sregym/conductor/problems/registry.py"}.get(who, None)
            if path is None:
                path = who if who.startswith("sregym/") else "sregym/conductor/problems/" + (("apps/" + who) if who.endswith("ports.py") and not who.startswith(("apps/", "environment")) else who)
            for piece in lns.split(", "):
                a, b = rng(piece)
                txt, err = span(repo, path, a, b)
                if err: need(False, err); continue
                if who == "PL":
                    need(has(txt, r["id"]), "PL line has not the id: " + piece)
                    if pl: need(norm(pl.group(1))[:60] in norm(txt), "PL line has not the injection text: " + piece)
                elif who == "reg":
                    spread = ("added by **PORTED_PROBLEMS" in inj and "**PORTED_PROBLEMS" in txt) or ("slo_problems" in txt and "slo" in inj.lower())
                    need(spread or has(txt, r["id"], regcls.group(1) if regcls else ""), "registry lines name neither id nor class: " + piece)
                elif who.endswith("ports.py"):
                    need(has(txt, *(keys + [regcls.group(1) if regcls else "", r["id"]])), "ports line names no key, class or id: " + piece)
                elif who.endswith("fault.json"):
                    fp = re.search(r"fault_primitive: (.*)$", inj)
                    if fp and piece == lns.split(", ")[-1]: need(norm(fp.group(1))[:50] in norm(txt), "fault.json lines have not the fault_primitive text: " + piece)
                else:
                    need(has(txt, "inject", r["id"], regcls.group(1) if regcls else ""), "problem file line names no injection: " + piece)
    elif s == "itbench":
        scen, fid = r["id"].split("/")
        S = "library/scenarios/%s/scenario.yaml" % scen
        F = "library/faults/%s.yaml" % fid
        m = re.match(r"S (.*?); F (.*?); T (\w+)$", src)
        sl = m.group(1).replace("waitFor ", "").split(", ")
        txt, err = span(repo, S, *rng(sl[0]))
        need(not err and has(txt, fid), err or "scenario line has not the fault id")
        for p in sl[1:]:
            txt, err = span(repo, S, *rng(p)); need(not err, err)
        fl = m.group(2).split(", ")
        txt, err = span(repo, F, *rng(fl[0])); need(not err and has(txt, r["name"]), err or "fault file line has not the name")
        txt, err = span(repo, F, *rng(fl[1])); need(not err and norm(r["injection"].split(" | ")[0])[:50] in norm(txt + " " + "\n".join(lines(repo, F)[rng(fl[1])[0]:rng(fl[1])[0] + 3])), err or "fault file has not the description at its line")
        T = "project/roles/faults/tasks/inject_%s.yaml" % fid.replace("-", "_")
        need(os.path.isfile(os.path.join(REPOS, repo, T)), "task file missing: " + T)
    out.append({"row": i, "set": s, "id": r["id"], "checks": checks, "result": "PASS" if not probs else "CHECK", "notes": " | ".join(probs)})

w = csv.DictWriter(open(sys.argv[3], "w", newline="", encoding="utf-8"), fieldnames=list(out[0]))
w.writeheader(); w.writerows(out)
from collections import Counter
print(Counter((o["set"], o["result"]) for o in out)); print("checks", sum(o["checks"] for o in out))
for o in out:
    if o["result"] != "PASS": print(o["row"], o["set"], o["id"], o["notes"])
