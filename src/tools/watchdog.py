"""Watchdog for the translation run.

Monitors en_source\\api_results for new checkpoint files. If no new file
appears for --minutes (default 15), it stops the translate_api.py process
tree so a silently-stuck run cannot burn tokens/time indefinitely.
Checkpoints already written are safe; the run resumes from coverage.

Usage:
  python tools\\watchdog.py                 # guard the current run
  python tools\\watchdog.py --minutes 10    # different stall threshold
  python tools\\watchdog.py --once          # single status check, then exit
  python tools\\watchdog.py --dry-run       # report only, never kill
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(BASE, "en_source", "api_results")
LOG = os.path.join(BASE, "watchdog_log.txt")


def log(msg):
    line = "%s %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def newest_checkpoint():
    best_mt, count = 0.0, 0
    for path in glob.glob(os.path.join(RES, "*", "*.json")):
        count += 1
        try:
            mt = os.path.getmtime(path)
        except OSError:
            continue
        if mt > best_mt:
            best_mt = mt
    return best_mt, count


def find_translate_pids():
    """python.exe processes whose command line runs translate_api.py."""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" "
          "| Select-Object ProcessId, CommandLine | ConvertTo-Json")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, timeout=30).stdout
        data = json.loads(out) if out.strip() else []
    except Exception:
        return []
    if isinstance(data, dict):
        data = [data]
    pids = []
    for row in data or []:
        cmd = row.get("CommandLine") or ""
        if "translate_api.py" in cmd and "watchdog" not in cmd:
            pids.append(int(row["ProcessId"]))
    return pids


def kill_pids(pids, dry_run):
    for pid in pids:
        if dry_run:
            log("DRY-RUN would kill PID %d" % pid)
            continue
        r = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                           capture_output=True, text=True)
        log("taskkill PID %d -> %s" % (pid, (r.stdout or r.stderr).strip()[:120]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=15,
                    help="stop the run if no new checkpoint for this long (default 15)")
    ap.add_argument("--interval", type=int, default=30,
                    help="check interval in seconds (default 30)")
    ap.add_argument("--once", action="store_true", help="single status check, then exit")
    ap.add_argument("--dry-run", action="store_true", help="never actually kill")
    a = ap.parse_args()

    mt, count = newest_checkpoint()
    age_min = (time.time() - mt) / 60 if mt else float("inf")
    pids = find_translate_pids()
    if a.once:
        log("once: translate pids=%s | checkpoints=%d | newest file age=%.1f min"
            % (pids or "NONE", count, age_min))
        return 0

    log("watchdog start: threshold=%.1f min, interval=%ds, translate pids=%s, "
        "checkpoints=%d, newest age=%.1f min"
        % (a.minutes, a.interval, pids or "NONE", count, age_min))
    last_mt, last_count = mt, count
    last_progress = time.time()  # grace: full threshold from watchdog start
    while True:
        time.sleep(a.interval)
        pids = find_translate_pids()
        if not pids:
            log("translate process gone (finished or stopped externally); watchdog exit")
            return 0
        mt, count = newest_checkpoint()
        now = time.time()
        if mt > last_mt:
            log("progress: +%d files (total %d), idle reset" % (count - last_count, count))
            last_mt, last_count, last_progress = mt, count, now
        idle_min = (now - last_progress) / 60
        if idle_min >= a.minutes:
            log("STALL: no new checkpoint for %.1f min (threshold %.1f) -> stopping run pids=%s"
                % (idle_min, a.minutes, pids))
            kill_pids(pids, a.dry_run)
            log("watchdog done (run stopped; checkpoints on disk are safe, resume anytime)")
            return 2


if __name__ == "__main__":
    sys.exit(main())
