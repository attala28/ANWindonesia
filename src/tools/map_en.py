r"""Map DLL pool strings (container_text.txt) to en-US.tsv rows by exact text match.

Dump format: 8 cols (id, group, table, hash, label, category, text, variants),
text escapes \n \t \r \\ as literal backslash sequences; RFC4180 quoting.
Pool file: <8-hex offset>: <text>, strings with embedded real newlines span lines.

Writes en_source\pool_map.tsv: offset, status, lineno, id, category, en_text(1-line).
Prints match-rate stats + unmatched samples.
"""
import csv
import re
import os
from collections import Counter

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
POOL = os.path.join(BASE, "container_text.txt")
EN = os.path.join(BASE, "en_source", "en-US.tsv")
OUT = os.path.join(BASE, "en_source", "pool_map.tsv")

_ESC = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\"}

def unescape(s):
    return re.sub(r"\\(.)", lambda m: _ESC.get(m.group(1), m.group(0)), s)

def escape1(s):
    return s.replace("\\", "\\\\").replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")

# ---- load dump ----
rows = []
with open(EN, encoding="utf-8", newline="") as f:
    r = csv.reader(f, delimiter="\t")
    header = next(r)
    for row in r:
        rows.append(row)
print("dump rows:", len(rows), "| header:", header)

index = {}
for i, row in enumerate(rows):
    txt = unescape(row[6]) if len(row) > 6 else ""
    index.setdefault(txt, []).append(i)
print("distinct dump texts:", len(index))

# ---- load pool ----
texts = []
with open(POOL, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            texts.append((int(m.group(1), 16), m.group(2)))
        elif texts:
            texts[-1] = (texts[-1][0], texts[-1][1] + "\n" + line)
print("pool strings:", len(texts))

# ---- match ----
matched = 0
multi = 0
unmatched = []
cat_hist = Counter()
used_rows = set()
out_lines = ["offset\tstatus\tlineno\tid\tcategory\ten_text"]
for off, s in texts:
    hits = index.get(s)
    if hits:
        matched += 1
        if len(hits) > 1:
            multi += 1
        ln = hits[0]
        used_rows.add(ln)
        row = rows[ln]
        cat = row[5] if len(row) > 5 else ""
        cat_hist[cat] += 1
        out_lines.append("%08x\tMATCH\t%d\t%s\t%s\t%s" % (
            off, ln, row[0] if row else "", cat, escape1(s)[:200]))
    else:
        unmatched.append((off, s))
        out_lines.append("%08x\tUNMATCHED\t\t\t\t%s" % (off, escape1(s)[:200]))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(out_lines) + "\n")

print("\n== RESULTS ==")
print("pool matched: %d / %d (%.2f%%)" % (matched, len(texts), 100.0 * matched / len(texts)))
print("pool UNmatched: %d" % len(unmatched))
print("dump rows used: %d / %d" % (len(used_rows), len(rows)))
print("pool strings with multiple dump candidates: %d" % multi)
print("category distribution of matches:", dict(cat_hist))
print("\nsample UNMATCHED pool strings:")
for off, s in unmatched[:10]:
    print("  %08x: %s" % (off, s[:100]))
print("\nsample dump rows NEVER used:")
n = 0
for i, row in enumerate(rows):
    if i not in used_rows and n < 10:
        print("  row %d [%s] %s" % (i, row[5] if len(row) > 5 else "", (row[6] if len(row) > 6 else "")[:90]))
        n += 1
