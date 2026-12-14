# classify.py: applies his matching rule (matching_rule.md, his words) to every row of rows.jsonl that his rule
# counts, using his codebook (dataset/codebook.md of this repository) and Claude through the Anthropic API.
# It signs in with no stored key: GitHub's short-lived identity token is exchanged for an Anthropic token
# (workload identity federation; the SDK reads the ANTHROPIC_* settings the workflow sets).
# The system prompt (his rule and codebook, the same for every row) is cached, so it is billed in full once.
# Without those settings it runs dry: it writes the prompts and the token estimate and calls nothing.
import json, os, sys, time
ROWS, CODEBOOK, RULE, OUT = sys.argv[1:5]
MODEL = os.environ.get("MODEL", "claude-opus-5-5")
KEY = os.environ.get("ANTHROPIC_FEDERATION_RULE_ID", "") or os.environ.get("ANTHROPIC_API_KEY", "")
client = None
if KEY:
    import anthropic
    client = anthropic.Anthropic()
rule = open(RULE, encoding="utf-8").read()
codebook = open(CODEBOOK, encoding="utf-8").read()
SYSTEM = ("You apply one person's matching rule, exactly as he wrote it, to one fault from a public benchmark. "
          "You add no rule of your own. Where his rule does not settle a case, you say so in the reason.\n\n"
          "HIS MATCHING RULE\n" + rule + "\n\nHIS CODEBOOK (the fault classes and their definitions and scope)\n" + codebook +
          "\n\nAnswer with one JSON object only: {\"status\": \"matched\" | \"ambiguous\" | \"unmatched\", "
          "\"classes\": [class ids credited, empty unless matched], \"plausible\": [class ids when ambiguous], "
          "\"reason\": one or two plain sentences that quote the injection text the decision rests on}.")
def ask(row):
    user = "The fault, as the benchmark records it:\n" + json.dumps({k: row[k] for k in ("set", "id", "name", "where", "injection", "source", "commit") if k in row}, ensure_ascii=False)
    if not KEY: return user, None
    for attempt in range(5):
        try:
            r = client.messages.create(model=MODEL, max_tokens=4000, system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}], messages=[{"role": "user", "content": user}])
            text = "".join(b.text for b in r.content if b.type == "text")
            if "{" not in text:  # say why there is no answer: the stop reason and the kinds of blocks returned
                raise ValueError("no JSON in the answer; stop_reason=%s; blocks=%s; text=%r" % (r.stop_reason, [b.type for b in r.content], text[:200]))
            return user, (json.loads(text[text.index("{"):text.rindex("}") + 1]), {"input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens, "cache_read_input_tokens": getattr(r.usage, "cache_read_input_tokens", 0) or 0, "cache_creation_input_tokens": getattr(r.usage, "cache_creation_input_tokens", 0) or 0})
        except Exception as e:
            if attempt == 4: return user, ({"status": "error", "classes": [], "plausible": [], "reason": str(e)[:300]}, {})
            time.sleep(0 if os.environ.get("FAST_TEST") else 10 * (attempt + 1))
rows = [json.loads(l) for l in open(ROWS, encoding="utf-8")]
todo = [r for r in rows if r["set"] != "sregym_reference"]
LIMIT = int(os.environ.get("LIMIT", "0") or 0)  # a trial run on the first LIMIT rows; 0 means every counted row
if LIMIT: todo = todo[:LIMIT]
chars = 0; out = open(OUT, "w", encoding="utf-8"); used = {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
errors_in_a_row = 0
for r in todo:
    user, res = ask(r); chars += len(SYSTEM) + len(user)
    errors_in_a_row = errors_in_a_row + 1 if res and res[0].get("status") == "error" else 0
    if errors_in_a_row >= 3:  # stop early on a sign-in or billing failure instead of retrying every row
        sys.exit("Stopped after 3 failed rows in a row: " + res[0]["reason"])
    rec = dict(r); rec["model"] = MODEL
    if res: rec.update(res[0]); [used.__setitem__(k, used[k] + res[1].get(k, 0)) for k in used]
    else: rec["prompt"] = user
    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
out.close()
print(json.dumps({"rows_sent": len(todo), "reference_rows_not_sent": len(rows) - len(todo), "dry_run": not KEY,
                  "estimated_input_tokens": chars // 4, "usage": used}, indent=1))
