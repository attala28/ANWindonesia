r"""Scan source pool for error-class counts (input for FIX_PROJECT.md)."""
import os
import re
from collections import Counter

TXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container_text.txt")
texts = []
with open(TXT, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            texts.append((int(m.group(1), 16), m.group(2)))
        elif texts:
            texts[-1] = (texts[-1][0], texts[-1][1] + "\n" + line)

print("total strings:", len(texts))

def count(pat, flags=0, limit=3):
    rx = re.compile(pat, flags)
    hits = []
    for off, s in texts:
        if rx.search(s):
            hits.append((off, s))
    print(f"\n== {pat!r} == {len(hits)}")
    for off, s in hits[:limit]:
        print(f"   {off:08x}: {s[:90]}")
    return len(hits)

count(r"\btakan\b", re.I)
count(r"\byo\b[.!?~]*\s*$", re.I)
count(r"\bkurasa\b", re.I)
count(r"\bsegera\b", re.I)
count(r"\bsebaiknya\b", re.I)
count(r"\bwanita\b", re.I)
count(r"\bbung\b", re.I)
count(r"\bdi udara\b", re.I)
count(r"\w+lah\b")
count(r"\bKaukata\b|\bkaukata\b")
count(r"\bdisarankan\b|\bdianjurkan\b|\bdirikan\b")  # placeholder -kan forms

# exact duplicates
c = Counter(s for _, s in texts)
dups = {s: n for s, n in c.items() if n > 1}
print("\n== exact-duplicate texts == distinct texts appearing >1:", len(dups))
extra = sum(n - 1 for n in dups.values())
print("   redundant copies:", extra)
shown = 0
for s, n in dups.items():
    if shown >= 5:
        break
    offs = [f"{off:08x}" for off, t in texts if t == s]
    print(f"   x{n}: {offs[:4]}  {s[:70]}")
    shown += 1
