#!/usr/bin/env python3
"""R124 P220 extension quantitative verdict: fast_decoder + i8_gemm/token tier + 124f boundary."""
import json, os, re, subprocess, hashlib
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

WS = "/Users/minichen/AI-Models/vpipe-workspace"
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
FFMPEG = os.path.expanduser("~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/ffmpeg")
ARMS = ["A22-fast-anchor", "B22-fast-token", "C124-fast-token"]
R120_A = os.path.join(WS, "out", "r120-p220-A-fast.mp4")
TMP = "/tmp/r124-p220ext-ssim.txt"
OUT = os.path.join(LAB, "report", "snapshots", "r124", "p220ext-verdict.json")
SHEET = os.path.join(LAB, "deliverables", "r124", "p220ext-contact-sheet.png")

def run(args):
    return subprocess.run([FFMPEG] + args, capture_output=True, text=True)

def ssim_pair(a, b):
    fc = "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]ssim=stats_file=" + TMP
    P = run(["-v", "info", "-i", a, "-i", b, "-lavfi", fc, "-f", "null", "-"])
    assert P.returncode == 0, P.stderr[-800:]
    sm = re.search(r"SSIM Y:(\S+)\s+.*?All:(\S+)", P.stderr)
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

def texture_grain(path, n):
    png = f"/tmp/r124-p220ext-{os.path.basename(path)}-f{n}.png"
    frame_png(path, n, png)
    im = Image.open(png).convert("L")
    med = im.filter(ImageFilter.MedianFilter(size=3))
    a = np.asarray(im, dtype=np.float64)
    m = np.asarray(med, dtype=np.float64)
    hp = a - m
    blur = np.asarray(med.filter(ImageFilter.GaussianBlur(radius=2)), dtype=np.float64)
    texture = float(np.std(m - blur))
    grain = float(np.std(hp))
    row_energy = np.mean(hp ** 2, axis=1)
    col_energy = np.mean(hp ** 2, axis=0)
    def periodic(e, period):
        F = np.abs(np.fft.rfft(e - e.mean())) ** 2
        freqs = np.fft.rfftfreq(len(e), d=1.0)
        k = int(round((1.0 / period) * len(e)))
        if k <= 0 or k >= len(freqs): return None
        band = F[max(1, k - 1):min(len(F), k + 2)].sum()
        return float(band / (F[1:].sum() + 1e-12))
    return {"frame": n, "texture_median_detail": round(texture, 6), "grain_hp_std": round(grain, 6),
            "row_periodic_16": periodic(row_energy, 16), "col_periodic_16": periodic(col_energy, 16),
            "row_periodic_32": periodic(row_energy, 32), "col_periodic_32": periodic(col_energy, 32)}

def log_info(arm):
    p = os.path.join(LAB, "logs", "r124", f"p220ext-{arm}.log")
    txt = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r"PipelineRuntime: pipeline '[^']+' ran for (?:(\d+) m )?([\d.]+) s", txt)
    wall = None
    if m:
        wall = float(m.group(2)) + (60.0 * int(m.group(1)) if m.group(1) else 0.0)
    fast = [l for l in txt.splitlines() if "FAST decoder" in l or "i8_gemm_tier" in l or "int8" in l.lower() and "vae" in l.lower()]
    errors = [l for l in txt.splitlines() if "Error reported" in l]
    oom = [l for l in txt.splitlines() if any(k in l.lower() for k in ["not enough free memory", "out of memory", "insufficient free ram"])]
    return {"wall_s": wall, "wall_text": (m.group(0) if m else None),
            "fast_lines": fast[:6], "error_reported": errors[:3], "oom_lines": oom[:5]}

if __name__ == "__main__":
    res = {"arms": {}, "comparison": {}}
    for arm in ARMS:
        path = os.path.join(WS, "out", "r124-p220ext-" + arm + ".mp4")
        res["arms"][arm] = {"path": path, **video_info(path), "framemd5": framemd5(path),
                            "audio_md5": audio_md5(path), "log": log_info(arm)}
    A = res["arms"]["A22-fast-anchor"]["path"]
    B = res["arms"]["B22-fast-token"]["path"]
    C = res["arms"]["C124-fast-token"]["path"]
    res["comparison"]["A22_vs_B22"] = ssim_pair(A, B)
    res["comparison"]["R120_A_vs_A22_anchor"] = {
        "same_framemd5": res["arms"]["A22-fast-anchor"]["framemd5"]["agg_sha256"] ==
                         framemd5(R120_A)["agg_sha256"],
        "same_audio_md5": res["arms"]["A22-fast-anchor"]["audio_md5"] == audio_md5(R120_A),
    }
    res["comparison"]["B22_vs_C124_frames"] = ssim_pair(B, C) if res["arms"]["C124-fast-token"]["framemd5"]["count"] > 22 else None
    for n in [0, 11, 21]:
        res.setdefault("texture_grain", {})[str(n)] = {arm: texture_grain(res["arms"][arm]["path"], n)
                                                       for arm in ARMS[:2]}
    res["texture_grain_C124"] = {str(n): texture_grain(C, n) for n in [0, 60, 123]}
    ims = []
    for arm in ARMS:
        path = res["arms"][arm]["path"]
        for n in ([0, 11, 21] if "124" not in arm else [0, 60, 123]):
            png = f"/tmp/r124-p220ext-{os.path.basename(path)}-f{n}.png"
            ims.append(Image.open(png).convert("RGB"))
    w, h = ims[0].size
    tw, th = w // 2, h // 2
    sheet = Image.new("RGB", (tw * 3, (th + 24) * 3), (245, 245, 245))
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
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("texture_grain")}, indent=2))
    print("texture_grain:", json.dumps(res["texture_grain"], indent=2))
