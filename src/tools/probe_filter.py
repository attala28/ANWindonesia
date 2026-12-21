"""Find a Console model that does NOT reject GTA profanity content.

qwen3.8-flash's upstream (Alibaba) fails ~2% of batches with
[data_inspection_failed] Input text data may contain inappropriate content.
Test the known-failing batch (start=13333) against alternative models.
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

key = t.load_key()

# known-failing payload: the batch that 400'd on qwen
trans = t.load_trans()
idx = next(i for i, (n, _) in enumerate(trans) if n == 13333)
lines = trans[idx:idx + 100]
msg = "\n".join("%d\t%s" % (n, x.replace("\n", " ")) for n, x in lines)

# narrowed candidates: cost-effective models likely WITHOUT Alibaba-style
# input inspection (claude tier via western provider; deepseek as 2nd try)
cands = ["claude-haiku-5-5", "claude-haiku-4-5", "deepseek-v4.1-flash"]
print("candidates: %s" % cands, flush=True)

for m in cands:
    try:
        resp, u = t.call_api(key, m, msg, retries=1, effort="")
        print("%-34s PASS  cost=$%.4f  (%d chars back)"
              % (m, u.get("cost", 0), len(resp)), flush=True)
    except Exception as e:
        print("%-34s FAIL  %s" % (m, str(e)[:120]), flush=True)