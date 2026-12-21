r"""Auto-keep pre-pass: classify pool strings needing ZERO rewrite -> AUTOKEEP.txt.

Format: offset<TAB>category<TAB>first-120-chars. Precision first: doubt => LLM pass.
Categories: K1handle, K2caps (ALL-CAPS post), K3nomarks (no letters after stripping
~markers~), K4short (<=3 words, no trigger, no comma/period), K5street (street marker
present, no trigger). Rewrite triggers: formal words (kau/aku/-ku/-mu/tak/tidak/
sudah/akan/ingin/harus/silakan/anda/adalah/-lah/-kah), me-/di..kan/..kan/ber- verbs.
"""
import re
import os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TXT = os.path.join(BASE, "container_text.txt")
OUT = os.path.join(BASE, "AUTOKEEP.txt")

STREET = re.compile(r"\b(gue|lo|gak|nggak|enggak|udah|aja|banget|anjir|bro|nih|dong|lho|sih|bener)\b", re.I)
TRIG = re.compile(r"\bkau\w*|\baku\b|\w+ku\b|\w+mu\b|\btak\b|\btak-\w*|\btidak\b|\bsudah\w*|\bakan\b|\bingin\b|\bharus\b|\bsilakan\b|\banda\b|\badalah\b|\w+lah\b|\w+kah\b|\bsaja\b|\bberi\w+|\bm(?:eng|en|em|ny|ey)\w+|\bdi\w*kan\b|\bper\w*kan\b|\bber\w+", re.I)
MARKER = re.compile(r"~[^~]*~")

texts = []
with open(TXT, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            texts.append((int(m.group(1), 16), m.group(2)))
        elif texts:
            texts[-1] = (texts[-1][0], texts[-1][1] + "\n" + line)

rows = []
stats = {}
for off, s in texts:
    bare = MARKER.sub("", s)
    has_letter = bool(re.search(r"[A-Za-z]", bare))
    trig = TRIG.search(bare) is not None
    words = bare.split()
    cat = None
    if re.match(r"^@[A-Za-z0-9_.]+$", s):
        cat = "K1handle"
    elif has_letter and bare == bare.upper():
        cat = "K2caps"
    elif not has_letter:
        cat = "K3nomarks"
    elif not trig and len(words) <= 3 and not re.search(r"[,.]", bare):
        cat = "K4short"
    elif not trig and STREET.search(bare):
        cat = "K5street"
    if cat:
        rows.append("%08x\t%s\t%s" % (off, cat, bare.strip().replace("\n", " ")[:120]))
        stats[cat] = stats.get(cat, 0) + 1

with open(OUT, "w", encoding="utf-8") as f:
    f.write("# AUTOKEEP.txt - strings the pre-pass classifies as zero-rewrite.\n")
    f.write("# Review sample before trusting; dump_batch.py --rewrite-only skips these.\n")
    f.write("# total: %d of %d strings (%.1f%%)\n" % (len(rows), len(texts), 100.0 * len(rows) / max(1, len(texts))))
    for c in sorted(stats):
        f.write("# %s: %d\n" % (c, stats[c]))
    f.write("# format: offset<TAB>category<TAB>text\n")
    for r in rows:
        f.write(r + "\n")

print("total: %d of %d (%.1f%%)" % (len(rows), len(texts), 100.0 * len(rows) / max(1, len(texts))))
for c in sorted(stats):
    print("%s: %d" % (c, stats[c]))
