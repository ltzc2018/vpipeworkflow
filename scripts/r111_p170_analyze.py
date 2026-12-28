#!/usr/bin/env python3
"""R111 P170: deterministic H3-Dials A/B/C quantitative analysis."""
import hashlib
import json
import os
import re
import subprocess

FF = os.path.expanduser("~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/ffmpeg")
WS = os.path.expanduser("~/AI-Models/vpipe-workspace")
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
ARMS = ["base", "base-repeat", "constant", "curve"]
TMP = "/tmp/r111-p170-ssim.txt"


def run(args):
    p = subprocess.run([FF] + args, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def framemd5(path):
    rc, out, err = run(["-v", "error", "-i", path, "-map", "0:v", "-f", "framemd5", "-"])
    assert rc == 0, err[-500:]
    lines = [l for l in out.splitlines() if l.strip() and not l.startswith("#")]
    digest = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    return len(lines), digest


def audio_md5(path):
    rc, out, err = run(["-v", "error", "-i", path, "-map", "0:a", "-f", "md5", "-"])
    assert rc == 0, err[-500:]
    return out.strip().split("=")[-1]


def ssim_pair(a, b):
    fc = (f"[0:v]scale=256:144[a];[1:v]scale=256:144[b];"
          f"[a][b]ssim=stats_file={TMP}")
    rc, out, err = run(["-v", "info", "-i", a, "-i", b, "-lavfi", fc, "-f", "null", "-"])
    assert rc == 0, err[-500:]
    with open(TMP, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    per = []
    for l in lines:
        m = re.search(r"n:(\d+)\s+Y:(\S+)\s+U:(\S+)\s+V:(\S+)\s+All:(\S+)", l)
        assert m, l
        per.append({"n": int(m.group(1)), "ssim_y": float(m.group(2)), "all": float(m.group(5))})
    sm = re.search(r"SSIM Y:(\S+)\s+.*?All:(\S+)", err)
    rc, out, perr = run(["-v", "info", "-i", a, "-i", b,
                         "-lavfi", "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]psnr",
                         "-f", "null", "-"])
    assert rc == 0, perr[-500:]
    pm = re.search(r"PSNR y:(\S+)\s+u:(\S+)\s+v:(\S+)\s+average:(\S+)", perr)
    assert pm, perr[-500:]
    return {"ssim_y": float(sm.group(1)) if sm else None,
            "psnr_y": float(pm.group(1)),
            "psnr_avg": float(pm.group(4)),
            "per_frame_ssim_y": [round(x["ssim_y"], 6) for x in per]}


def info(path):
    rc, out, err = run(["-i", path])
    dur = re.search(r"Duration:\s*([\d:.]+)", err)
    sz = re.search(r"Video:.*?,\s*(\d{2,5}x\d{2,5})", err)
    return {"bytes": os.path.getsize(path), "duration": dur.group(1) if dur else None,
            "size": sz.group(1) if sz else None}


res = {"arms": {}, "comparisons": {}}
for arm in ARMS:
    p = os.path.join(WS, "out", f"r111-p170-{arm}.mp4")
    assert os.path.isfile(p), p
    n, dig = framemd5(p)
    res["arms"][arm] = {"path": p, **info(p), "video_frames": n,
                        "framemd5_sha256": dig, "audio_md5": audio_md5(p)}

base = os.path.join(WS, "out", "r111-p170-base.mp4")
res["comparisons"]["base_vs_base_repeat"] = ssim_pair(base, os.path.join(WS, "out", "r111-p170-base-repeat.mp4"))
for arm in ("constant", "curve"):
    res["comparisons"]["base_vs_" + arm] = ssim_pair(base, os.path.join(WS, "out", f"r111-p170-{arm}.mp4"))
res["comparisons"]["constant_vs_curve"] = ssim_pair(
    os.path.join(WS, "out", "r111-p170-constant.mp4"),
    os.path.join(WS, "out", "r111-p170-curve.mp4"))

out_path = os.path.join(LAB, "report/snapshots/r111/p170-dials-verdict.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(json.dumps({k: {
    "bytes": v["bytes"], "frames": v["video_frames"],
    "framemd5_sha256": v["framemd5_sha256"], "audio_md5": v["audio_md5"]}
    for k, v in res["arms"].items()}, indent=2))
print("--- comparisons ---")
for k, v in res["comparisons"].items():
    print(k, "SSIM_Y", v["ssim_y"], "PSNR_Y", v["psnr_y"], "PSNR_avg", v["psnr_avg"])
    print("  per-frame SSIM_Y:", v["per_frame_ssim_y"])
print("WROTE", out_path)
