r"""Prep en_source\en-US.tsv -> en_source\worklist.tsv for the English-source
translation pipeline (PIVOT 2026-12-20: translate pure English dump instead of
fixing MT-garbage Indonesian).

Per dump row (0-based data row = line_no) decides:
  AUTOKEEP - language-neutral: speaker_name category; no letters left after
             stripping ~tokens~; pure @handles/#hashtags; empty text.
             -> final translation copies the source text as-is (names/tokens).
  DUP      - (text, category) pair seen before -> reuse first occurrence's
             translation at assembly time.
  TRANS    - needs translation (dedup key = (text, category) so the same text
             in a different register-context is translated separately).

worklist.tsv columns (one row per dump line, row position == line_no):
  status \t category \t id \t label \t first_line \t text
  (text filled for TRANS only; escaped to one line: \\n \\t \\\\ )
"""
import csv
import re
import os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EN = os.path.join(BASE, "en_source", "en-US.tsv")
OUT = os.path.join(BASE, "en_source", "worklist.tsv")

TOKEN = re.compile(r"~[^~]*~")
LETTER = re.compile(r"[A-Za-z]")
HANDLE = re.compile(r"^[@#][A-Za-z0-9_.]+(?:[@# ][@#][A-Za-z0-9_.]+)*$")


def escape1(s):
    return (s.replace("\\", "\\\\").replace("\n", "\\n")
             .replace("\t", "\\t").replace("\r", "\\r"))


seen = {}
counts = {"AUTOKEEP": 0, "DUP": 0, "TRANS": 0}
cat_hist = {}
with open(EN, encoding="utf-8", newline="") as fin, open(OUT, "w", encoding="utf-8") as fout:
    r = csv.reader(fin, delimiter="\t")
    header = next(r)
    for i, row in enumerate(r):
        line_no = i
        rid = row[0] if row else ""
        cat = row[5] if len(row) > 5 else ""
        label = row[4] if len(row) > 4 else ""
        txt = row[6] if len(row) > 6 else ""
        txt = re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", "r": "\r", "\\": "\\"}.get(m.group(1), m.group(0)), txt)
        bare = TOKEN.sub("", txt).strip()
        if cat == "speaker_name" or not bare or not LETTER.search(bare) or HANDLE.match(bare):
            status, first = "AUTOKEEP", ""
        else:
            key = (txt, cat)
            if key in seen:
                status, first = "DUP", str(seen[key])
            else:
                status, first = "TRANS", str(line_no)
                seen[key] = line_no
        counts[status] += 1
        cat_hist[(cat, status)] = cat_hist.get((cat, status), 0) + 1
        fout.write("%s\t%s\t%s\t%s\t%s\t%s\n" % (
            status, cat, rid, escape1(label), first, escape1(txt) if status == "TRANS" else ""))

print("worklist rows:", sum(counts.values()))
for k in ("TRANS", "DUP", "AUTOKEEP"):
    print("  %s: %d" % (k, counts[k]))
print("by (category, status):")
for (cat, st), n in sorted(cat_hist.items()):
    print("  %s / %s: %d" % (cat, st, n))
print("distinct (text,category) translated:", len(seen))
print("->", OUT)
