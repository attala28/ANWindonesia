r"""Build tools\dup_index.json — dedup-awareness index for dump_batch.py.

Scans batches\BATCH_*.txt for ORIG/NEW pairs; maps each distinct text to
[NEW, offset1, offset2, ...]. NEW is null when the same text was rewritten
differently in different batches (conflict -> no suggestion).

The dump tool prints a "DUP:" hint under pool strings whose text is in this
index, so workers copy the established NEW instead of re-deciding.

Refresh any time (idempotent):  python tools\build_dup_index.py
"""
import re
import os
import json
import glob
import datetime

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(BASE, "tools", "dup_index.json")


def unescape(s):
    return s.replace("\\n", "\n")


pairs = {}
n_pairs = 0
for path in sorted(glob.glob(os.path.join(BASE, "batches", "BATCH_*.txt"))):
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("ORIG "):
                m = re.match(r"ORIG ([0-9a-f]{8}): (.*)$", line)
                cur = (m.group(1), unescape(m.group(2))) if m else None
            elif line.startswith("NEW  ") and cur:
                m = re.match(r"NEW  ([0-9a-f]{8}): (.*)$", line)
                if m:
                    n_pairs += 1
                    e = pairs.setdefault(cur[1], {"news": set(), "offs": []})
                    e["news"].add(m.group(2))
                    e["offs"].append(m.group(1))

entries = {}
for txt, e in pairs.items():
    news = e["news"]
    entries[txt] = ([news.pop()] if len(news) == 1 else [None]) + e["offs"]

out = {"built": datetime.datetime.now().isoformat(timespec="seconds"),
       "n_texts": len(entries),
       "n_refs": sum(len(e) - 1 for e in entries.values()),
       "entries": entries}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False)
print("dup_index: %d distinct rewritten texts, %d refs, %d pairs parsed -> %s"
      % (len(entries), out["n_refs"], n_pairs, OUT))
