"""Health scan of the extracted localization text (v2 — fewer false positives).

Reads container_text.txt (format: <8-hex offset>: <text>; continuation lines
are appended to the previous entry).

Usage: python analyze_text.py
"""
import re
import os
from collections import Counter

TXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container_text.txt")

# --- load -------------------------------------------------------------
entries = []  # [offset, text]
with open(TXT, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n").rstrip("\r")
        if line.startswith("#") or not line.strip():
            continue
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            entries.append([int(m.group(1), 16), m.group(2)])
        elif entries:
            entries[-1][1] += "\n" + line

print(f"loaded {len(entries)} strings")

# markers: ~name~ or ~name:a:b~ where name may contain underscores (BLIP_EMOJI_FIRE etc.)
VALID_MARKER = re.compile(r"^[A-Za-z0-9_]+(:[0-9.]+)*$")
MARKER_PAIR = re.compile(r"~(.*?)~", re.S)

ENGLISH_WORDS = {
    "the", "and", "you", "your", "that", "this", "with", "for", "is", "are",
    "was", "were", "have", "has", "had", "will", "what", "when", "where",
    "who", "why", "how", "please", "thank", "thanks", "from", "they", "them",
    "their", "been", "being", "does", "did", "done", "out", "about", "into",
}
WORD = re.compile(r"[A-Za-z']+")

cat = {
    "unclosed_tilde": [],
    "bad_marker": [],
    "english_heavy": [],
    "space_before_punct": [],
    "double_space": [],
    "exact_double_dot": [],
    "double_comma": [],
    "stylish_double_punct": [],   # ?? !! ?! — style choices, review only
    "all_caps": [],
}
slang = Counter()
SLANG_WORDS = ["kau", "kamu", "aku", "saya", "tidak", "gak", "ga", "nggak",
               "udah", "sudah", "aja", "saja", "kou", "tau", "tahu", "takan",
               "engga", "iya", "banget", "abis", "habis", "gitu", "kayak",
               "gimana", "sih", "dong", "deh", "yo"]
SLANG_RE = re.compile(r"\b(" + "|".join(SLANG_WORDS) + r")\b", re.I)

def has_alpha(s):
    return any(c.isalpha() for c in s)

for off, s in entries:
    # --- tildes / markers ---
    tildes = s.count("~")
    inside = 0
    bad = False
    for m in MARKER_PAIR.finditer(s):
        inside += 2
        if not VALID_MARKER.match(m.group(1)):
            bad = True
    if bad:
        cat["bad_marker"].append((off, s))
    elif tildes != inside:
        cat["unclosed_tilde"].append((off, s))

    # --- english-heavy (untranslated?) ---
    words = [w.lower() for w in WORD.findall(s)]
    n_eng = sum(1 for w in words if w in ENGLISH_WORDS)
    if words and n_eng >= 2 and n_eng >= len(words) * 0.5:
        cat["english_heavy"].append((off, s))

    # --- punctuation / spacing ---
    for m in re.finditer(r"\s([.,!?])", s):
        p = m.group(1)
        nxt = s[m.end():m.end() + 1]
        if p == "." and nxt.isdigit():
            continue  # weapon calibers like ".357", ".38"
        cat["space_before_punct"].append((off, s))
        break
    flat = s.replace("\n", " ")
    if "  " in flat:
        cat["double_space"].append((off, s))
    if re.search(r"(?<!\.)\.\.(?!\.)", s):
        cat["exact_double_dot"].append((off, s))
    if ",," in s:
        cat["double_comma"].append((off, s))
    if re.search(r"\?\?|!!|!\?|\?!", s):
        cat["stylish_double_punct"].append((off, s))

    # --- all-caps strings (proper nouns / radio IDs — do NOT auto-translate) ---
    core = re.sub(r"[^A-Za-z]", "", s)
    if len(core) >= 4 and core == core.upper() and not core.islower():
        cat["all_caps"].append((off, s))

    for w in SLANG_RE.findall(s):
        slang[w.lower()] += 1

print("\n=== category counts ===")
for k, v in cat.items():
    print(f"{k:>22}: {len(v)}")

print("\n=== register word frequency (top 24) ===")
for w, c in slang.most_common(24):
    print(f"  {w:>8}: {c}")

print("\n=== examples (max 8 each) ===")
for k, v in cat.items():
    if k == "all_caps":
        continue
    print(f"\n--- {k} ({len(v)}) ---")
    for off, s in v[:8]:
        snippet = s.replace("\n", "\\n")
        if len(snippet) > 110:
            snippet = snippet[:110] + "..."
        print(f"  {off:08x}: {snippet}")
