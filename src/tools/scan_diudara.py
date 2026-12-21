"""Scan the extracted text pool for hand-context 'di udara' translation-ese.

House rule (user, 2026-12-19): fix hand-"di udara" lines ONLY; natural variety
otherwise allowed (di atas / di atas kepala / angkat tangan). "Angkat tangan"
preferred for surrender shouts per user.

Writes DIUDARA_fixlist.txt next to this script's parent folder.
Lines already inside BATCH_001..003 range (<= 0094746f) are marked DONE.
"""
import os
import re, os

TXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container_text.txt")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "DIUDARA_fixlist.txt")
BATCH_END = 0x94746F  # batches 001-003 cover up to here

texts = []
with open(TXT, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            texts.append((int(m.group(1), 16), m.group(2)))
        elif texts:
            texts[-1] = (texts[-1][0], texts[-1][1] + "\n" + line)

hits = []
# (?<!\w)tangan avoids false positives inside words like "tantangan" (challenge);
# suffixes like "tanganmu"/"tangan-tangan" still match.
HAND = re.compile(r"(?<!\w)tangan", re.I)
UDARA = re.compile(r"\bdi udara\b", re.I)
for off, s in texts:
    if HAND.search(s) and UDARA.search(s):
        hits.append((off, s))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("# DIUDARA_FIXLIST — hand-context 'di udara' translation-ese lines\n")
    f.write("# Policy (user, 2026-12-19): fix these ONLY; natural variety elsewhere\n")
    f.write("# (di atas / di atas kepala / angkat tangan). 'Angkat tangan' preferred\n")
    f.write("# for surrender shouts.\n")
    f.write("# DONE = already inside BATCH_001..003 range (<= 0x94746f).\n")
    f.write(f"# total hits: {len(hits)}\n")
    f.write("# format: [status] <offset>: <original text>\n")
    for off, s in hits:
        status = "DONE" if off <= BATCH_END else "TODO"
        s1 = s.replace("\n", " ")
        f.write(f"[{status}] {off:08x}: {s1}\n")

done = sum(1 for o, _ in hits if o <= BATCH_END)
print(f"hand-'di udara' hits: {len(hits)} (DONE {done}, TODO {len(hits)-done})")
for off, s in hits[:20]:
    tag = "DONE" if off <= BATCH_END else "TODO"
    print(f"[{tag}] {off:08x}: {s[:110]}")
