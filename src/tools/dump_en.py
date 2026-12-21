r"""Dump worklist entries for translation batches (English-source pipeline).

Usage: python tools\dump_en.py <start_line_no> [count=40]

Walks en_source\worklist.tsv from row <start_line_no> (row position == dump
line_no), skipping AUTOKEEP/DUP rows silently, and prints the next <count>
TRANS rows. The header reports the covered line_no range — advance the start
index to that END for the next batch.

Printed line format:
  [line_no] id (category|label=X): text(one-line)
Workers keep line_no as the key; ORIG/NEW lines in ENBATCH files are
"ORIG <line_no>: <english>" / "NEW  <line_no>: <indonesian>".
"""
import os
import sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WL = os.path.join(BASE, "en_source", "worklist.tsv")

args = [a for a in sys.argv[1:] if not a.startswith("--")]
start = int(args[0]) if len(args) > 0 else 0
count = int(args[1]) if len(args) > 1 else 40

shown = 0
skipped_auto = 0
skipped_dup = 0
i = start
end = start
with open(WL, encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i < start:
            continue
        p = line.rstrip("\n").split("\t")
        status = p[0]
        if status == "AUTOKEEP":
            skipped_auto += 1
            continue
        if status == "DUP":
            skipped_dup += 1
            continue
        # TRANS: p = status, cat, id, label, first_line, text
        cat, rid, label, text = p[1], p[2], p[3], p[5] if len(p) > 5 else ""
        lab = ("|label=" + label) if label else ""
        print("[%d] %s (%s%s): %s" % (i, rid, cat, lab, text))
        shown += 1
        end = i
        if shown >= count:
            break

print("# covered line_no %d..%d (TRANS shown: %d, autokeep skipped: %d, dup skipped: %d)"
      % (start, end, shown, skipped_auto, skipped_dup))
