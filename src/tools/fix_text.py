"""Apply safe mechanical fixes to the extracted localization text.

Reads  container_text.txt      (original, untouched)
Writes container_text_fixed.txt (same format, fixed strings)
Writes CHANGES.txt               (one line per change: offset | category | before | after)

Safe fixes only:
  - double_space        : collapse runs of 2+ spaces to 1
  - double_comma        : ",," -> ","
  - space_before_punct  : remove space before , ! ?  (NOT before "." — calibers/ellipses)
  - exact_double_dot    : ".." (not part of "...") -> "."

Usage: python fix_text.py
"""
import re
import os

BASE = os.path.dirname(os.path.abspath(__file__)) + "/.."
SRC = os.path.join(BASE, "container_text.txt")
DST = os.path.join(BASE, "container_text_fixed.txt")
LOG = os.path.join(BASE, "CHANGES.txt")

entries = []  # [offset, text]
with open(SRC, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n").rstrip("\r")
        if line.startswith("#") or not line.strip():
            continue
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            entries.append([int(m.group(1), 16), m.group(2)])
        elif entries:
            entries[-1][1] += "\n" + line

changes = []  # (offset, category, before, after)

def fix(s, off):
    orig = s
    # double space
    t = re.sub(r"(?<=\S)  +(?=\S)", " ", s)
    if t != s:
        changes.append((off, "double_space", s, t)); s = t
    # double comma
    t = s.replace(",,", ",")
    if t != s:
        changes.append((off, "double_comma", s, t)); s = t
    # space before , ! ?  (keep space before "." intact)
    t = re.sub(r"\s+([,!?])", r"\1", s)
    if t != s:
        changes.append((off, "space_before_punct", s, t)); s = t
    # exact double dot (not part of ellipsis "...")
    t = re.sub(r"(?<!\.)\.\.(?!\.)", ".", s)
    if t != s:
        changes.append((off, "exact_double_dot", s, t)); s = t
    return s

fixed = 0
out_lines = []
for off, s in entries:
    t = fix(s, off)
    if t != s:
        fixed += 1
    out_lines.append(f"{off:08x}: {t}")

with open(DST, "w", encoding="utf-8", errors="replace") as f:
    f.write("# Fixed version of container_text.txt (mechanical fixes only)\n")
    f.write("# See CHANGES.txt for every modification (offset | category | before | after)\n")
    f.write("# format: <file offset in dll>: <text>\n")
    f.write("\n".join(out_lines) + "\n")

from collections import Counter
cats = Counter(c for _, c, _, _ in changes)
with open(LOG, "w", encoding="utf-8") as f:
    f.write("# changes applied: %d strings, %d total edits\n" % (fixed, len(changes)))
    for c, n in cats.most_common():
        f.write(f"#   {c}: {n}\n")
    f.write("#\n# format: offset | category | BEFORE | AFTER\n")
    for off, c, b, a in changes:
        f.write(f"{off:08x} | {c} | {b} | {a}\n")

print(f"fixed {fixed} strings ({len(changes)} edits): {dict(cats)}")
print(f"wrote {DST} and {LOG}")
