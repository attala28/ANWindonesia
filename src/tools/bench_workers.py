r"""Throughput bench: run real pending batches with N workers, measure speed.

Batches are chunked exactly like translate_api.main() (batch=100 over the whole
TRANS list) and only batches WITHOUT a checkpoint anywhere are selected, so the
bench output is real work that the main run will skip. Checkpoints are written
to the normal per-model folder.

Usage:
  python tools\bench_workers.py --workers 12 --nbatch 12
  python tools\bench_workers.py --workers 6 --nbatch 12 --skip 12
"""
import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

RATES = {  # USD per 1M tokens (gateway list prices)
    "deepseek-v4.1-flash": (0.12, 0.48),
    "qwen3.8-flash": (0.15, 0.47),
    "claude-haiku-5-5": (0.80, 4.00),
}


def done_starts():
    s = set()
    if os.path.isdir(t.RES):
        for tag in os.listdir(t.RES):
            d = os.path.join(t.RES, tag)
            if os.path.isdir(d):
                for fn in os.listdir(d):
                    stem = fn[:-5] if fn.endswith(".json") else ""
                    if stem.isdigit():
                        s.add(int(stem))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--nbatch", type=int, default=12)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--model", default="deepseek-v4.1-flash")
    ap.add_argument("--effort", default="medium")
    a = ap.parse_args()

    trans = t.load_trans()
    batches = [trans[i:i + 100] for i in range(0, len(trans), 100)]
    ds = done_starts()
    pend = [b for b in batches if b[0][0] not in ds]
    sel = pend[a.skip:a.skip + a.nbatch]
    if not sel:
        print("no pending batches (skip=%d)" % a.skip)
        return
    key = t.load_key()
    print("BENCH workers=%d model=%s effort=%s batches=%d lines=%d first_start=%d"
          % (a.workers, a.model, a.effort, len(sel),
             sum(len(b) for b in sel), sel[0][0][0]), flush=True)

    u0 = (t.USAGE["in"], t.USAGE["out"])
    starts = {}
    lock = threading.Lock()
    lat = []
    ok = fail = 0

    def worker(b):
        with lock:
            starts[b[0][0]] = time.time()
        return t.run_batch(key, a.model, b, a.effort, "")

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(worker, b): b for b in sel}
        for fu in as_completed(futs):
            b = futs[fu]
            end = time.time()
            try:
                got, flags, missing, used = fu.result()
            except Exception as e:
                fail += 1
                print("  FAIL start=%d (%.0fs): %s" % (b[0][0], end - starts.get(b[0][0], t0), e),
                      flush=True)
                continue
            json.dump({"start": b[0][0], "model": used, "got": got,
                       "flags": flags, "missing": missing},
                      open(t.bpath(a.model, b[0][0]), "w", encoding="utf-8"),
                      ensure_ascii=False)
            ok += 1
            d = end - starts.get(b[0][0], t0)
            lat.append(d)
            print("  done start=%d %.0fs missing=%d flags=%d" % (b[0][0], d, len(missing), len(flags)),
                  flush=True)

    wall = time.time() - t0
    din = t.USAGE["in"] - u0[0]
    dout = t.USAGE["out"] - u0[1]
    rin, rout = RATES.get(a.model, (0.15, 0.47))
    cost = din * rin / 1e6 + dout * rout / 1e6
    lat.sort()
    print("RESULT workers=%d ok=%d fail=%d wall=%.0fs rate=%.2f/min "
          "lat(avg/med/min/max)=%.0f/%.0f/%.0f/%.0f s in=%d out=%d cost=$%.4f"
          % (a.workers, ok, fail, wall, ok / (wall / 60.0) if wall else 0,
             sum(lat) / len(lat) if lat else 0,
             lat[len(lat) // 2] if lat else 0,
             lat[0] if lat else 0, lat[-1] if lat else 0,
             din, dout, cost), flush=True)


if __name__ == "__main__":
    main()
