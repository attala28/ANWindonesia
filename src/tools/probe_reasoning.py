"""Probe: can we reduce/disable reasoning tokens on qwen3.8-flash via the gateway?"""
import json
import os
import sys
import time
from urllib.request import Request, urlopen

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

key = t.load_key()
MSG = "1\tHey! Open your eyes!\n2\tGet the f*** out of my car, you piece of s***!"


def try_body(extra, label):
    body = {"model": "qwen3.8-flash", "temperature": 0.4,
            "messages": [{"role": "system", "content": t.SYSTEM},
                         {"role": "user", "content": MSG}]}
    body.update(extra)
    req = Request(t.ENDPOINT, data=json.dumps(body).encode(),
                  headers={"Content-Type": "application/json",
                           "Authorization": "Bearer " + key,
                           "User-Agent": "gta6-translate/1.0"})
    t0 = time.time()
    try:
        with urlopen(req, timeout=150) as r:
            d = json.loads(r.read().decode())
        u = d.get("usage", {})
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        print(label, "OK %.0fs" % (time.time() - t0), "in=", u.get("prompt_tokens"),
              "out=", u.get("completion_tokens"), "reasoning=", rt,
              "cost=", u.get("cost"), flush=True)
    except Exception as e:
        print(label, "FAIL", str(e)[:200], flush=True)


try_body({}, "baseline       ")
try_body({"reasoning_effort": "low"}, "effort=low     ")
try_body({"reasoning_effort": "minimal"}, "effort=minimal  ")
try_body({"chat_template_kwargs": {"enable_thinking": False}}, "thinking=off   ")