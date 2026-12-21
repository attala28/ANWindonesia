r"""Anchor analysis: are the 26k language-independent exact matches order-preserving
between pool sequence and dump-row sequence? If yes, interpolation mapping is viable."""
import csv
import re
import os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PMAP = os.path.join(BASE, "en_source", "pool_map.tsv")
POOL = os.path.join(BASE, "container_text.txt")

# pool index of each offset (file order)
pool_idx = {}
i = 0
with open(POOL, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        if re.match(r"^[0-9a-f]{8}: ", line):
            pool_idx[int(line[:8], 16)] = i
            i += 1

anchors = []  # (pool_index, lineno)
with open(PMAP, encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.split("\t")
        if len(p) >= 4 and p[1] == "MATCH":
            anchors.append((pool_idx[int(p[0], 16)], int(p[2])))

anchors.sort()
print("anchors:", len(anchors))

# monotonicity: lineno must not decrease as pool_index increases
inv = sum(1 for a, b in zip(anchors, anchors[1:]) if b[1] < a[1])
print("inversions (lineno decreases):", inv, "(%.2f%%)" % (100.0 * inv / max(1, len(anchors) - 1)))

# slope check: d(lineno)/d(pool_index) over consecutive anchors
slopes = []
for (pi1, ln1), (pi2, ln2) in zip(anchors, anchors[1:]):
    if pi2 > pi1:
        slopes.append((ln2 - ln1) / (pi2 - pi1))
import statistics
print("slope median: %.3f  mean: %.3f  (1.0 = perfect 1:1)" % (statistics.median(slopes), statistics.mean(slopes)))

# anchor density per 10k pool strings — uniform or clustered?
buckets = {}
for pi, ln in anchors:
    buckets[pi // 10000] = buckets.get(pi // 10000, 0) + 1
print("anchors per 10k pool bucket (first 20):", [buckets.get(k, 0) for k in range(20)])
print("buckets with 0 anchors:", sum(1 for k in range(58) if buckets.get(k, 0) == 0), "of 58")

# biggest gaps between consecutive anchors (where interpolation would be blind)
gaps = sorted(((anchors[k+1][0] - anchors[k][0], anchors[k][0], anchors[k+1][0]) for k in range(len(anchors)-1)), reverse=True)
print("largest anchor gaps (pool idx span, from, to):")
for g in gaps[:8]:
    print("   span=%d  %d..%d" % g)
