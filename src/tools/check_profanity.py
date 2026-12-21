"""Evidence check: does claude-haiku-5-5 translate profanity faithfully?
Takes the most profanity-dense lines from a batch that qwen's filter rejected
(start=13333), sends them with the production SYSTEM prompt, prints pairs."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

key = t.load_key()
trans = t.load_trans()
idx = next(i for i, (n, _) in enumerate(trans) if n == 13333)
lines = trans[idx:idx + 100]

BAD = re.compile(r"fuck|shit|bitch|ass\b|damn|crap|bastard|bullshit|dick|piss",
                 re.I)
dirty = [(n, x) for n, x in lines if BAD.search(x)][:6]
print("dirty lines found: %d" % len(dirty), flush=True)
if not dirty:
    dirty = lines[:6]

msg = "\n".join("%d\t%s" % (n, x.replace("\n", " ")) for n, x in dirty)
resp, u = t.call_api(key, "claude-haiku-5-5", msg, retries=1, effort="")
src = dict(dirty)
print("--- haiku output ---", flush=True)
for ln in resp.splitlines():
    m = re.match(r"^LINE (\d+):\s*(.*)$", ln.strip())
    if m:
        n = int(m.group(1))
        print("EN: %s" % src.get(n, "?")[:160])
        print("ID: %s" % m.group(2)[:160])
        print()
print("usage cost=$%s" % u.get("cost"), flush=True)