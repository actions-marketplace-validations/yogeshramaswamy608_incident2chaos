# agreement.py: compares two runs of classify.py on the same rows (two models applying his one rule).
# A row is one injection entry (ITBench scenario 33 has two, told apart by their target). A row agrees when both runs give the same status and the same credited classes. Every row that
# disagrees is listed for his blind check; nothing is decided here.
import json, sys
a = {r["set"] + "|" + r["id"] + "|" + r.get("where", ""): r for r in map(json.loads, open(sys.argv[1], encoding="utf-8"))}
b = {r["set"] + "|" + r["id"] + "|" + r.get("where", ""): r for r in map(json.loads, open(sys.argv[2], encoding="utf-8"))}
keys = sorted(set(a) & set(b))
def key(r): return (r.get("status"), tuple(sorted(r.get("classes", []))))
dis = [k for k in keys if key(a[k]) != key(b[k])]
out = [{"set": a[k]["set"], "id": a[k]["id"], "name": a[k].get("name"),
        a[k]["model"]: {"status": a[k].get("status"), "classes": a[k].get("classes"), "reason": a[k].get("reason")},
        b[k]["model"]: {"status": b[k].get("status"), "classes": b[k].get("classes"), "reason": b[k].get("reason")}} for k in dis]
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({"rows_compared": len(keys), "agree": len(keys) - len(dis), "disagree": len(dis),
                  "only_in_first": len(set(a) - set(b)), "only_in_second": len(set(b) - set(a))}, indent=1))
