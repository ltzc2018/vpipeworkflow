#!/usr/bin/env python3
"""P174 quantitative verdict: RIFE 24->48 interpolation vs exact linear-motion ground truth and naive blend."""
import json
import os
import subprocess
import numpy as np
from PIL import Image

FF = "/Users/minichen/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/ffmpeg"
FIX = "/Users/minichen/AI-Models/vpipe-workspace/fixtures/r109-p174"
OUT = "/Users/minichen/AI-Models/vpipe-workspace/out"
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
EX = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/logs/r109/frames"
os.makedirs(EX, exist_ok=True)

def extract(mp4, tag):
    d = os.path.join(EX, tag)
    os.makedirs(d, exist_ok=True)
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", mp4, d + "/f%04d.png"], check=True)
    files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    return [np.asarray(Image.open(os.path.join(d, f)).convert("RGB"), dtype=np.float32) for f in files]

def ssim(a, b):
    # global luminance SSIM (same calibrated metric as lab scripts)
    ya = 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]
    yb = 0.299*b[...,0] + 0.587*b[...,1] + 0.114*b[...,2]
    ma, mb = ya.mean(), yb.mean()
    va, vb = ya.var(), yb.var()
    cov = ((ya-ma)*(yb-mb)).mean()
    c1, c2 = (0.01*255)**2, (0.03*255)**2
    return float(((2*ma*mb+c1)*(2*cov+c2))/((ma**2+mb**2+c1)*(va+vb+c2)))

def psnr(a, b):
    mse = float(((a-b)**2).mean())
    return float("inf") if mse == 0 else 10*np.log10(255**2/mse)

linear = extract(os.path.join(OUT, "r109-p174-rife-linear.mp4"), "linear")
cut = extract(os.path.join(OUT, "r109-p174-rife-cut.mp4"), "cut")
gt = extract(os.path.join(FIX, "gt48.mp4"), "gt48")
src = extract(os.path.join(FIX, "src24.mp4"), "src24")

# video-to-rgb drops 1 AU on hw sync -> output frame j corresponds to gt48 frame m=j+2
mapped = min(len(linear), 21)  # 22nd frame is the repeated tail beyond gt48 range
odd = [j for j in range(1, mapped, 2)]
even = [j for j in range(0, mapped, 2)]
rows = []
for j in odd:
    m = j + 2
    pred = linear[j]
    truth = gt[m]
    # naive blend of adjacent source frames k and k+1, where output j source k = (j+1)/2 + 1
    k = (j - 1)//2 + 1
    blend = 0.5*(src[k] + src[k+1])
    rows.append({"output_frame": j, "gt_frame": m, "src_pair": [k, k+1],
                 "rife_ssim": ssim(pred, truth), "blend_ssim": ssim(blend, truth),
                 "rife_psnr": psnr(pred, truth), "blend_psnr": psnr(blend, truth),
                 "rife_mae": float(np.abs(pred-truth).mean()),
                 "blend_mae": float(np.abs(blend-truth).mean())})

even_rows = [{"output_frame": j, "gt_frame": j+2,
              "ssim": ssim(linear[j], gt[j+2]), "mae": float(np.abs(linear[j]-gt[j+2]).mean())}
             for j in even]

# scene cut: measured output indices 8 (last black-bg source), 9 (interpolated cut midpoint),
# 10 (first white-bg source). Midpoint idx 9 must hold idx 8 exactly, not morph toward idx 10.
cut_hold = {"cut_pair_output_frames": [8, 10],
            "midpoint_output_frame": 9,
            "ssim_to_held_first": ssim(cut[9], cut[8]),
            "mae_to_held_first": float(np.abs(cut[9]-cut[8]).mean()),
            "ssim_to_next_source": ssim(cut[9], cut[10]),
            "mae_to_next_source": float(np.abs(cut[9]-cut[10]).mean())}

summary = {
    "fixture": {"resolution": "480x272", "source_fps": 24, "output_fps": 48,
                "source_frames": 12, "gt_frames": 23,
                "motion": "white 48x48 square x=40+24t; red 16x16 marker x=100+12t",
                "encoder": "libx264 -crf 0 -g 1 -keyint_min 1 -preset ultrafast -pix_fmt yuv420p"},
    "dropped_au": 1,
    "linear_out_frames": len(linear), "cut_out_frames": len(cut),
    "odd_synth_frames": len(rows),
    "rife_ssim_mean": float(np.mean([r["rife_ssim"] for r in rows])),
    "blend_ssim_mean": float(np.mean([r["blend_ssim"] for r in rows])),
    "rife_psnr_mean": float(np.mean([r["rife_psnr"] for r in rows])),
    "blend_psnr_mean": float(np.mean([r["blend_psnr"] for r in rows])),
    "rife_mae_mean": float(np.mean([r["rife_mae"] for r in rows])),
    "blend_mae_mean": float(np.mean([r["blend_mae"] for r in rows])),
    "rife_better_than_blend": int(sum(r["rife_ssim"] > r["blend_ssim"] for r in rows)),
    "even_passthrough_ssim_mean": float(np.mean([r["ssim"] for r in even_rows])),
    "even_passthrough_mae_mean": float(np.mean([r["mae"] for r in even_rows])),
    "cut_hold": cut_hold,
    "per_odd_frame": rows,
    "even_frames": even_rows,
}
p = os.path.join(LAB, "report/snapshots/r109/p174-rife-verdict.json")
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)
    f.write("\n")
for k in ["rife_ssim_mean", "blend_ssim_mean", "rife_psnr_mean", "blend_psnr_mean",
          "rife_mae_mean", "blend_mae_mean", "rife_better_than_blend",
          "even_passthrough_ssim_mean", "even_passthrough_mae_mean"]:
    print(k, summary[k])
print("cut_hold", cut_hold)
print("WROTE", p)
