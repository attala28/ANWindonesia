"""Measure one real 100-line batch on qwen3.8-flash (effort=low), save its
checkpoint, and extrapolate full-run cost/time from the measured tokens."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

MODEL = "qwen3.8-flash"
key = t.load_key()
trans = t.load_trans()
lines = trans[:100]

t0 = time.time()
got, flags, missing = t.run_batch(key, MODEL, lines, effort="low")
el = time.time() - t0

cp = t.bpath(MODEL, lines[0][0])
json.dump({"start": lines[0][0], "got": got, "flags": flags, "missing": missing},
          open(cp, "w", encoding="utf-8"), ensure_ascii=False)

nin, nout = t.USAGE["in"], t.USAGE["out"]
cost = nin * 0.15 / 1e6 + nout * 0.47 / 1e6
total = len(trans)
batches = (total + 99) // 100
print("elapsed      : %.0f s" % el)
print("tokens       : in=%d out=%d (out includes reasoning)" % (nin, nout))
print("lines got=%d missing=%d flagged=%d" % (len(got), len(missing), len(flags)))
print("batch cost   : $%.4f" % cost)
print("full run     : %d batches -> est $%.2f, est %.1f h at 20 workers"
      % (batches, cost * batches, el / 20 * batches / 3600))
print("checkpoint   : %s" % cp)
for n in sorted(got)[:5]:
    print("  LINE %d: %s" % (n, got[n][:90]))