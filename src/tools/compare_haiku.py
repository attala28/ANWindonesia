"""Translate the SAME batch as compare_latest.py (checkpoint 45414.json) with
claude-haiku-5-5 and build a 3-way comparison: EN | QWEN | HAIKU."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

RES = os.path.join(t.BASE, "en_source", "api_results", "qwen3.8-flash")
cp = os.path.join(RES, "45414.json")
j = json.load(open(cp, encoding="utf-8"))
qwen = {int(k): v for k, v in j["got"].items()}

trans = t.load_trans()
src = dict(trans)
lines = sorted(qwen)
msg = "\n".join("%d\t%s" % (n, src.get(n, "").replace("\n", " ")) for n in lines)

key = t.load_key()
print("calling claude-haiku-5-5 for %d lines ..." % len(lines), flush=True)
resp, u = t.call_api(key, "claude-haiku-5-5", msg, retries=2, effort="")
haiku = {}
for ln in resp.splitlines():
    m = re.match(r"^LINE (\d+):\s*(.*)$", ln.strip())
    if m:
        haiku[int(m.group(1))] = m.group(2)

out = os.path.join(t.BASE, "en_source", "compare_latest_batch_haiku.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("# 3-way compare batch 45414: EN asli | Qwen3.8-Flash | Haiku-5-5\n\n")
    f.write("Model ID: qwen3.8-flash vs claude-haiku-5-5 (system prompt sama, "
            "batch sama persis).\n\n")
    for n in lines:
        f.write("## LINE %d\n" % n)
        f.write("- **EN**: %s\n" % src.get(n, "?").replace("\n", " "))
        f.write("- **QWEN**: %s\n" % qwen[n].replace("\n", " "))
        f.write("- **HAIKU**: %s\n\n" % haiku.get(n, "(hilang)"))

print("haiku lines back: %d/%d | cost=$%s" % (len(haiku), len(lines), u.get("cost")))
print("written -> %s" % out)
print("\n--- sample 15 lines (sama dengan compare sebelumnya) ---")
for n in lines[:15]:
    print("[%d] EN: %s" % (n, src.get(n, "?")[:140]))
    print("     QWEN: %s" % qwen[n][:140])
    print("     HAIKU: %s" % haiku.get(n, "(hilang)")[:140])