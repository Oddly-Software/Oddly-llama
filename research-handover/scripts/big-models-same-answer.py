#!/usr/bin/env python3
"""Chat check for the expert cache (10 December 2026): ask three questions greedily with and without the
cache and save the answers, so the two can be compared word for word. Usage:
big-models-same-answer.py OUTDIR TAG -- llama-server args...   (run it through v04-monitored-run.py)"""
import json, subprocess, sys, time, urllib.request
out, tag = sys.argv[1], sys.argv[2]
cmd = sys.argv[sys.argv.index("--") + 1:] + ["--port", "8095", "--no-webui"]
Q = ["Why is the sky blue? Answer in one paragraph.",
     "Write a short Python function that checks whether a word is a palindrome, and explain it.",
     "Give three tips for keeping a sourdough starter healthy."]
log = open(f"{out}/{tag}.log", "w")
p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
try:
    for _ in range(600):
        try:
            if json.load(urllib.request.urlopen("http://127.0.0.1:8095/health", timeout=2)).get("status") == "ok": break
        except Exception: pass
        if p.poll() is not None: sys.exit("server exited")
        time.sleep(1)
    for i, q in enumerate(Q, 1):
        body = json.dumps({"messages": [{"role": "user", "content": q}], "temperature": 0, "top_k": 1,
                           "max_tokens": 300, "chat_template_kwargs": {"enable_thinking": False}}).encode()
        r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8095/v1/chat/completions", body,
                      {"Content-Type": "application/json"}), timeout=600))
        open(f"{out}/{tag}-{i}.txt", "w").write(r["choices"][0]["message"]["content"] or "")
finally:
    p.terminate(); p.wait(30)
