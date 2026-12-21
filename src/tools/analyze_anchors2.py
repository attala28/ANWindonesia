r"""Refined anchor analysis: UNAMBIGUOUS anchors only.

map_en.py picked hits[0] for pool strings with multiple dump candidates — for
repeated language-neutral strings ("OK", ~INPUT tokens) that lineno is arbitrary,
which contaminated the monotonicity test (48% inversions). This pass keeps ONLY:
  A) pool strings whose text matches EXACTLY ONE dump row (unique-text anchors), and
  B) pool strings whose first ~sl:...~ timing marker appears in EXACTLY ONE dump row
     (marker anchors — timing tokens are near-unique per line).
Then measures order preservation + local slope on those anchors.
"""
import csv
import re
import os
import statistics

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
POOL = os.path.join(BASE, "container_text.txt")
EN = os.path.join(BASE, "en_source", "en-US.tsv")

_ESC = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\"}
def unescape(s):
    return re.sub(r"\\(.)", lambda m: _ESC.get(m.group(1), m.group(0)), s)

# ---- dump ----
rows = []
with open(EN, encoding="utf-8", newline="") as f:
    r = csv.reader(f, delimiter="\t")
    next(r)
    for row in r:
        rows.append(row)

text_index = {}
mark_index = {}
for i, row in enumerate(rows):
    txt = unescape(row[6]) if len(row) > 6 else ""
    text_index.setdefault(txt, []).append(i)
    m = re.search(r"~sl:[^~]*~", txt)
    if m:
        mark_index.setdefault(m.group(0), []).append(i)
print("dump rows:", len(rows), "| distinct texts:", len(text_index),
      "| distinct sl-markers:", len(mark_index))

# ---- pool ----
texts = []
with open(POOL, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            texts.append((int(m.group(1), 16), m.group(2)))
        elif texts:
            texts[-1] = (texts[-1][0], texts[-1][1] + "\n" + line)

anchors = []   # (pool_idx, lineno, kind)
for pi, (off, s) in enumerate(texts):
    hits = text_index.get(s)
    if hits and len(hits) == 1:
        anchors.append((pi, hits[0], "text"))
        continue
    m = re.search(r"~sl:[^~]*~", s)
    if m:
        mh = mark_index.get(m.group(0))
        if mh and len(mh) == 1:
            anchors.append((pi, mh[0], "marker"))

print("unambiguous anchors:", len(anchors),
      "(text:", sum(1 for a in anchors if a[2] == "text"),
      "marker:", sum(1 for a in anchors if a[2] == "marker"), ")")

anchors.sort()
inv = sum(1 for a, b in zip(anchors, anchors[1:]) if b[1] < a[1])
print("inversions:", inv, "(%.2f%%)" % (100.0 * inv / max(1, len(anchors) - 1)))

# local slope on consecutive anchors with small pool gaps
slopes = []
for (pi1, ln1, _), (pi2, ln2, _) in zip(anchors, anchors[1:]):
    d = pi2 - pi1
    if 0 < d <= 50:
        slopes.append((ln2 - ln1) / d)
if slopes:
    print("local slope (gaps<=50): n=%d median=%.3f mean=%.3f" %
          (len(slopes), statistics.median(slopes), statistics.mean(slopes)))

# block monotonicity: inversions within 5000-pool-string blocks vs across
blocks = {}
for pi, ln, k in anchors:
    blocks.setdefault(pi // 5000, []).append((pi, ln))
within_inv = 0
within_tot = 0
for b, lst in blocks.items():
    for a1, a2 in zip(lst, lst[1:]):
        within_tot += 1
        if a2[1] < a1[1]:
            within_inv += 1
print("within-block inversions: %d / %d (%.1f%%)" %
      (within_inv, within_tot, 100.0 * within_inv / max(1, within_tot)))

# coverage: how many pool strings fall between two anchors (interpolatable)
cover = 0
ai = 0
for pi in range(len(texts)):
    while ai + 1 < len(anchors) and anchors[ai + 1][0] <= pi:
        ai += 1
    if anchors[0][0] <= pi <= anchors[-1][0]:
        cover += 1
print("pool span covered by anchors: %d / %d (%.1f%%)" %
      (cover, len(texts), 100.0 * cover / len(texts)))
