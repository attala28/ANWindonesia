"""Side-by-side profanity comparison: qwen3.8-flash vs claude-haiku-5-5.
Picks profanity-dense lines from the REAL game dump (worklist TRANS rows),
translates them with BOTH models using the production SYSTEM prompt,
writes en_source\\compare_profanity.md + prints the table."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

N = 12
BAD = re.compile(
    r"\b(fuck\w*|shit\w*|bitch\w*|ass\w*|damn\w*|dick|piss\w*|bullshit|"
    r"cunt|whore|slut|bastard\w*|crap|hell|nig\w*|fagg\w*)\b", re.I)
# crude-word score: how many hits + strength
STRONG = re.compile(r"\b(fuck\w*|shit\w*|bitch|dick|cunt|whore|slut)\b", re.I)

trans = t.load_trans()
cands = []
for n, x in trans:
    if 25 <= len(x) <= 150 and BAD.search(x):
        cands.append((len(STRONG.findall(x)), n, x))
cands.sort(key=lambda c: (-c[0], c[1]))
# take strong ones, spread across the file, keep order
pool = [c for c in cands if c[0] >= 1][:400]
step = max(1, len(pool) // N)
picked = [pool[i] for i in range(0, len(pool), step)][:N]
lines = [(n, x) for _, n, x in picked]
print("picked %d dirty lines (from %d candidates)" % (len(lines), len(cands)),
      flush=True)

msg = "\n".join("%d\t%s" % (n, x.replace("\n", " ")) for n, x in lines)
key = t.load_key()

print("qwen3.8-flash ...", flush=True)
rq, _ = t.call_api(key, "qwen3.8-flash", msg, retries=2, effort="low")
print("claude-haiku-5-5 ...", flush=True)
rh, _ = t.call_api(key, "claude-haiku-5-5", msg, retries=2, effort="")


def parse(resp):
    out = {}
    for ln in resp.splitlines():
        m = re.match(r"^LINE (\d+):\s*(.*)$", ln.strip())
        if m:
            out[int(m.group(1))] = m.group(2)
    return out


pq, ph = parse(rq), parse(rh)
src = dict(lines)

out_path = os.path.join(t.BASE, "en_source", "compare_profanity.md")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("# Perbandingan kasar: qwen3.8-flash vs claude-haiku-5-5\n\n")
    f.write("Sumber: teks asli game (worklist TRANS). System prompt produksi "
            "yang sama untuk kedua model.\n\n")
    for n, x in lines:
        f.write("## Baris %d\n" % n)
        f.write("- **EN (asli game)**: %s\n" % x)
        f.write("- **Qwen3.8-Flash**: %s\n" % pq.get(n, "(hilang)"))
        f.write("- **Haiku-5-5**: %s\n\n" % ph.get(n, "(hilang)"))
print("written -> %s" % out_path, flush=True)
for n, x in lines:
    print("\n[%d] EN: %s" % (n, x))
    print("    QWEN: %s" % pq.get(n, "(hilang)"))
    print("    HAIKU: %s" % ph.get(n, "(hilang)"))