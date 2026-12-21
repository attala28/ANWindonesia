r"""Dump pool strings for the next rewrite batch.

Usage:  python tools\dump_batch.py <start_index> [count=40] [--rewrite-only]

--rewrite-only skips strings listed in AUTOKEEP.txt (auto-keep pre-pass); "count"
then applies to strings SHOWN, so a batch covers more pool indices. Future workers
use this mode (see HANDOFF.md "Auto-keep pre-pass").

Indexes are 0-based into container_text.txt (pool order = file order).
Batches done so far: indices 0-39 (BATCH_001), 40-79 (BATCH_002), 80-119 (BATCH_003).
Next up: BATCH_004 = indices 120-159.

Strings containing embedded newlines are joined before printing.
"""
import re
import sys
import os
import json

TXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container_text.txt")

# Dedup-awareness: text -> [NEW or null, offset1, ...] index built by build_dup_index.py.
# When present, printed as a "DUP:" hint under matching strings so workers copy the
# established NEW instead of re-deciding (null NEW = conflicting rewrites, decide per context).
DUP_INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dup_index.json")
dup_entries = {}
if os.path.exists(DUP_INDEX):
    try:
        with open(DUP_INDEX, encoding="utf-8") as f:
            dup_entries = json.load(f).get("entries", {})
    except Exception:
        dup_entries = {}

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
rewrite_only = "--rewrite-only" in sys.argv[1:]
premechanical = "--premechanical" in sys.argv[1:]
start = int(_args[0]) if len(_args) > 0 else 0
count = int(_args[1]) if len(_args) > 1 else 40

# Zero-risk house-rule substitutions (established precedents, see FIX_PROJECT.md E1/E3).
# Applied ONLY as a hint line under the original; ORIG lines in batches must stay
# byte-exact original. Workers start NEW from the MECH variant, then street-adjust.
MECH_SUBS = [
    (re.compile(r"\bTakan\b"), "Gak bakal"),
    (re.compile(r"\btakan\b"), "gak bakal"),
    (re.compile(r"\bKurasa\b"), "Kayaknya"),
    (re.compile(r"\bkurasa\b"), "kayaknya"),
]

def premechanical_fix(s):
    n = 0
    for rx, rep in MECH_SUBS:
        s, k = rx.subn(rep, s)
        n += k
    return s, n

keep_offsets = set()
if rewrite_only:
    _ak = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AUTOKEEP.txt")
    if os.path.exists(_ak):
        with open(_ak, encoding="utf-8") as f:
            for line in f:
                p = line.split("\t")
                if p and re.match(r"^[0-9a-f]{8}$", p[0]):
                    keep_offsets.add(int(p[0], 16))

texts = []
with open(TXT, encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.rstrip("\n")
        m = re.match(r"^([0-9a-f]{8}): (.*)$", line)
        if m:
            texts.append((int(m.group(1), 16), m.group(2)))
        elif texts:
            texts[-1] = (texts[-1][0], texts[-1][1] + "\n" + line)

shown = []
_i = start
while _i < len(texts) and len(shown) < count:
    _off, _s = texts[_i]
    if not (rewrite_only and _off in keep_offsets):
        shown.append((_i, _off, _s))
    _i += 1

if rewrite_only:
    print(f"# pool indices {start}..{_i - 1} (rewrite-only; {len(texts)} total, {len(keep_offsets)} auto-keep)")
else:
    print(f"# pool indices {start}..{start + len(shown) - 1} of {len(texts)}")
_nmech = 0
for _i2, off, s in shown:
    one = s.replace("\n", "\\n")
    print(f"[{_i2}] {off:08x}: {one}")
    if premechanical:
        mech, n = premechanical_fix(s)
        if n:
            _nmech += 1
            print(f"         MECH({n}): {mech.replace(chr(10), chr(92) + chr(110))}")
if premechanical:
    print(f"# premechanical: {_nmech}/{len(shown)} strings carry a MECH hint "
          f"(takan->gak bakal, kurasa->Kayaknya; ORIG lines stay byte-exact original)")
