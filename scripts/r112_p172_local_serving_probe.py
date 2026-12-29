#!/usr/bin/env python3
"""P172 terminal verdict: local oQ3e serving via oMLX(8000) / Splash(8001). Zero download."""
import json, sys, time, uuid, urllib.request, os

def probe(base, model, token, api_key=None, max_tokens=64, timeout=240):
    nonce = uuid.uuid4().hex[:10]
    prompt = f"Reply with exactly the token: {token}\nNonce: {nonce}"
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(base + "/chat/completions", json.dumps(body).encode(), headers)
    # bypass system proxy
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    t0 = time.perf_counter()
    ttft = None
    chunks = 0
    text = ""
    usage = None
    err = None
    try:
        with opener.open(req, timeout=timeout) as resp:
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    d = json.loads(payload)
                except Exception:
                    continue
                if d.get("usage"):
                    usage = d["usage"]
                delta = (d.get("choices") or [{}])[0].get("delta") or {}
                piece = delta.get("content") or ""
                if piece:
                    if ttft is None:
                        ttft = time.perf_counter() - t0
                    text += piece
                    chunks += 1
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    total = time.perf_counter() - t0
    comp_tokens = (usage or {}).get("completion_tokens") or chunks
    decode_tps = None
    if ttft is not None and total > ttft and comp_tokens > 1:
        decode_tps = (comp_tokens - 1) / (total - ttft)
    return {
        "base": base, "model": model, "prompt": prompt, "nonce": nonce,
        "ok": err is None and bool(text.strip()),
        "error": err, "text": text[:400], "chunks": chunks,
        "ttft_s": round(ttft, 4) if ttft is not None else None,
        "total_s": round(total, 4),
        "completion_tokens": comp_tokens,
        "decode_tps": round(decode_tps, 2) if decode_tps else None,
        "usage": usage,
    }

if __name__ == "__main__":
    which = sys.argv[1]
    token = sys.argv[2] if len(sys.argv) > 2 else "R113P172OK"
    if which == "omlx":
        out = probe("http://127.0.0.1:8000/v1", "Qwen4-35B-A3B-Uncensored-oQ3e-mtp", token, "1234")
    elif which == "splash":
        out = probe("http://127.0.0.1:8001/v1", "local/qwen4", token, None)
    else:
        raise SystemExit("usage: probe.py omlx|splash [token]")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    path = f"report/snapshots/r112/p172-{which}-serving.json"
    with open(path, "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
