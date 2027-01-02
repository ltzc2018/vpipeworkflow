#!/usr/bin/env python3
"""R125 P218 extension quantitative verdict: 2-step DWD vs 4-step DWD anchor + R116 anchor."""
import json, os, re, subprocess, hashlib, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

WS = "/Users/minichen/AI-Models/vpipe-workspace"
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
FFMPEG = os.path.expanduser("~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/ffmpeg")
ARMS = ["A-2step-dwd", "B-4step-dwd"]
R116_A = os.path.join(WS, "out", "r116-p218-A-dwd.mp4")
TMP = "/tmp/r125-p218ext-ssim.txt"
OUT = os.path.join(LAB, "report", "snapshots", "r125", "p218ext-verdict.json")
SHEET = os.path.join(LAB, "deliverables", "r125", "p218ext-contact-sheet.png")

def run(args):
    return subprocess.run([FFMPEG] + args, capture_output=True, text=True)

def ssim_pair(a, b):
    fc = "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]ssim=stats_file=" + TMP
    P = run(["-v", "info", "-i", a, "-i", b, "-lavfi", fc, "-f", "null", "-"])
    assert P.returncode == 0, P.stderr[-800:]
    sm = re.search(r"SSIM Y:(\S+)\s+.*?All:(\S+)", P.stderr)
    assert sm, P.stderr[-800:]
    P = run(["-v", "info", "-i", a, "-i", b,
             "-lavfi", "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]psnr", "-f", "null", "-"])
    assert P.returncode == 0, P.stderr[-800:]
    pm = re.search(r"PSNR y:(\S+)\s+u:(\S+)\s+v:(\S+)\s+average:(\S+)", P.stderr)
    assert pm, P.stderr[-800:]
    return {"ssim_y": float(sm.group(1)), "ssim_all": float(sm.group(2)),
            "psnr_y": float(pm.group(1)), "psnr_avg": float(pm.group(4))}

def framemd5(path):
    P = run(["-v", "error", "-i", path, "-map", "0:v", "-f", "framemd5", "-"])
    assert P.returncode == 0, P.stderr[-500:]
    lines = [l.strip() for l in P.stdout.splitlines() if l.strip() and not l.startswith("#")]
    return {"count": len(lines), "first3": [l.split(",")[-1].strip() for l in lines[:3]],
            "agg_sha256": hashlib.sha256("\n".join(lines).encode()).hexdigest()}

def audio_md5(path):
    P = run(["-v", "error", "-i", path, "-map", "0:a", "-f", "md5", "-"])
    assert P.returncode == 0, P.stderr[-500:]
    return P.stdout.strip().split("=")[-1]

def video_info(path):
    p = run(["-i", path]); err = p.stderr
    m = re.search(r"Video: (\S+).*?, (\d+)x(\d+).*?, (\d+) fps", err)
    a = re.search(r"Audio: (\S+).*?, (\d+) Hz, (\S+)", err)
    return {"video": m.groups() if m else None, "audio": a.groups() if a else None,
            "bytes": os.path.getsize(path)}

def frame_png(path, n, out_png):
    P = run(["-v", "error", "-i", path, "-vf", f"select=eq(n\\,{n})", "-vframes", "1", "-y", out_png])
    assert P.returncode == 0 and os.path.exists(out_png), P.stderr[-500:]

def frame_metrics(path, n):
    png = f"/tmp/r125-p218ext-{os.path.basename(path)}-f{n}.png"
    frame_png(path, n, png)
    rgb = np.asarray(Image.open(png).convert("RGB"), dtype=np.float64) / 255.0
    im = Image.open(png).convert("L")
    med = im.filter(ImageFilter.MedianFilter(size=3))
    a = np.asarray(im, dtype=np.float64)
    m = np.asarray(med, dtype=np.float64)
    hp = a - m
    blur = np.asarray(med.filter(ImageFilter.GaussianBlur(radius=2)), dtype=np.float64)
    # HSV saturation and highlight clipping (community DWD burning check)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    sat = np.where(mx > 1e-9, (mx - mn) / np.maximum(mx, 1e-9), 0.0)
    clip = float(np.mean(np.max(rgb, axis=2) >= 250.0 / 255.0))
    return {"frame": n, "texture_median_detail": round(float(np.std(m - blur)), 6),
            "grain_hp_std": round(float(np.std(hp)), 6),
            "mean_luma": round(float(a.mean()), 4),
            "mean_hsv_saturation": round(float(sat.mean()), 6),
            "p95_hsv_saturation": round(float(np.percentile(sat, 95)), 6),
            "clip_frac_ge250": round(clip, 6)}

def log_info(arm):
    p = os.path.join(LAB, "logs", "r125", f"p218ext-{arm}.log")
    txt = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r"PipelineRuntime: pipeline '[^']+' ran for (?:(\d+) m )?([\d.]+) s", txt)
    wall = None
    if m:
        wall = float(m.group(2)) + (60.0 * int(m.group(1)) if m.group(1) else 0.0)
    dwd = [l for l in txt.splitlines() if "DWD pixel head from" in l or "DWD features" in l]
    steps = re.findall(r"the video'?s (\d+) steps on", txt)
    errors = [l for l in txt.splitlines() if "Error reported" in l]
    oom = [l for l in txt.splitlines() if any(k in l.lower() for k in ["not enough free memory", "out of memory", "insufficient free ram"])]
    em = re.search(r"emitted MiniMax-H3 DWD features.*", txt)
    return {"wall_s": wall, "wall_text": (m.group(0) if m else None),
            "dwd_lines": dwd[:6], "steps_echo": steps[:5],
            "dwd_features": (em.group(0) if em else None),
            "error_reported": errors[:3], "oom_lines": oom[:5]}

if __name__ == "__main__":
    res = {"arms": {}, "comparison": {}, "texture_grain_saturation": {}}
    for arm in ARMS:
        path = os.path.join(WS, "out", "r125-p218ext-" + arm + ".mp4")
        dst = os.path.join(LAB, "deliverables", "r125", "r125-p218ext-" + arm + ".mp4")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(path, dst)
        res["arms"][arm] = {"path": path, "deliverable": dst, **video_info(path),
                            "framemd5": framemd5(path), "audio_md5": audio_md5(path),
                            "log": log_info(arm)}
    A = res["arms"]["A-2step-dwd"]["path"]
    B = res["arms"]["B-4step-dwd"]["path"]
    res["comparison"]["A_2step_vs_B_4step"] = ssim_pair(A, B)
    res["comparison"]["B_4step_vs_R116_A_dwd_anchor"] = {
        "same_framemd5": res["arms"]["B-4step-dwd"]["framemd5"]["agg_sha256"] == framemd5(R116_A)["agg_sha256"],
        "same_audio_md5": res["arms"]["B-4step-dwd"]["audio_md5"] == audio_md5(R116_A),
        "r116_framemd5_agg": framemd5(R116_A)["agg_sha256"],
        "r116_audio_md5": audio_md5(R116_A),
    }
    res["comparison"]["wall_delta_s"] = round(
        (res["arms"]["A-2step-dwd"]["log"]["wall_s"] or 0) -
        (res["arms"]["B-4step-dwd"]["log"]["wall_s"] or 0), 2)
    for n in [0, 11, 21]:
        res["texture_grain_saturation"][str(n)] = {arm: frame_metrics(res["arms"][arm]["path"], n)
                                                    for arm in ARMS}
    ims = []
    for arm in ARMS:
        for n in [0, 11, 21]:
            png = f"/tmp/r125-p218ext-r125-p218ext-{arm}.mp4-f{n}.png"
            ims.append(Image.open(png).convert("RGB"))
    w, h = ims[0].size
    tw, th = w // 2, h // 2
    sheet = Image.new("RGB", (tw * 3, (th + 24) * 2), (245, 245, 245))
    draw = ImageDraw.Draw(sheet)
    for row, arm in enumerate(ARMS):
        draw.text((8, row * (th + 24) + 4), arm, fill=(20, 20, 20))
        for col in range(3):
            sheet.paste(ims[row * 3 + col].resize((tw, th)), (col * tw, row * (th + 24) + 24))
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    sheet.save(SHEET)
    res["contact_sheet"] = SHEET
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=2)
    print(json.dumps({"arms": res["arms"], "comparison": res["comparison"], "contact_sheet": SHEET}, indent=2))
    print("texture_grain_saturation:", json.dumps(res["texture_grain_saturation"], indent=2))
