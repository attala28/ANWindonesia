"""Reproduce the two HTTP 400 batches (start=13333, start=15428) and print the
gateway's error body; if content-related, bisect to the offending line(s)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

key = t.load_key()
MODEL = "qwen3.8-flash"
trans = t.load_trans()


def msg_of(lines):
    return "\n".join("%d\t%s" % (n, x.replace("\n", " ")) for n, x in lines)


def try_lines(lines, label):
    try:
        r, u = t.call_api(key, MODEL, msg_of(lines), retries=1)
        print("%s: OK (%d chars back)" % (label, len(r)), flush=True)
        return True
    except Exception as e:
        print("%s: FAIL %s" % (label, str(e)[:200]), flush=True)
        return False


for start in (13333, 15428):
    idx = next((i for i, (n, _) in enumerate(trans) if n == start), None)
    if idx is None:
        print("start=%d not found as a TRANS line_no" % start)
        continue
    lines = trans[idx:idx + 100]
    print("=== batch start=%d (%d lines) ===" % (start, len(lines)))
    if try_lines(lines, "full-100"):
        continue
    # bisect: first half / second half
    half = len(lines) // 2
    ok1 = try_lines(lines[:half], "first-half")
    ok2 = try_lines(lines[half:], "second-half")
    for tag, sub in (("A", lines[:half]), ("B", lines[half:])):
        if (tag == "A" and ok1) or (tag == "B" and ok2):
            q = len(sub) // 2
            try_lines(sub[:q], "%s-quarter1" % tag)
            try_lines(sub[q:], "%s-quarter2" % tag)
    # show suspicious characters in the failing lines
    for n, x in lines:
        weird = [c for c in x if ord(c) > 127 and not c.isalpha()]
        if weird or len(x) > 400:
            print("  suspicious line %d len=%d weird=%r :: %s"
                  % (n, len(x), "".join(weird)[:20], x[:120]))