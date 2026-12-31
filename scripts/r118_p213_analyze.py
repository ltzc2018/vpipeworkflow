#!/usr/bin/env python3
"""R118 P213 degrid VAE A/B quantitative verdict."""
import json, os, re, subprocess, hashlib
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

WS = "/Users/minichen/AI-Models/vpipe-workspace"
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
FFMPEG = os.path.expanduser("~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/ffmpeg")
A = os.path.join(WS, "out", "r118-p213-A-degrid.mp4")
B = os.path.join(WS, "out", "r118-p213-B-released.mp4")
TMP = "/tmp/r118-p213-ssim.txt"
OUT = os.path.join(LAB, "report", "snapshots", "r118", "p213-verdict.json")
SHEET = os.path.join(LAB, "deliverables", "r118", "p213-contact-sheet.png")

def run(args):
    return subprocess.run([FFMPEG] + args, capture_output=True, text=True)

def ssim_pair(a, b):
    fc = f"[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]ssim=stats_file={TMP}"
    P = run(["-v", "info", "-i", a, "-i", b, "-lavfi", fc, "-f", "null", "-"])
    rc, out, err = P.returncode, P.stdout, P.stderr
    assert rc == 0, err[-800:]
    per = []
    for l in open(TMP, encoding="utf-8"):
        m = re.search(r"n:(\d+)\s+Y:(\S+)\s+U:(\S+)\s+V:(\S+)\s+All:(\S+)", l)
        if m:
            per.append({"n": int(m.group(1)), "ssim_y": float(m.group(2)), "all": float(m.group(5))})
    sm = re.search(r"SSIM Y:(\S+)\s+.*?All:(\S+)", err)
    P = run(["-v", "info", "-i", a, "-i", b,
                         "-lavfi", "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]psnr",
                         "-f", "null", "-"])
    rc, out, perr = P.returncode, P.stdout, P.stderr
    assert rc == 0, perr[-800:]
    pm = re.search(r"PSNR y:(\S+)\s+u:(\S+)\s+v:(\S+)\s+average:(\S+)", perr)
    assert pm, perr[-800:]
    return {"ssim_y": float(sm.group(1)), "ssim_all": float(sm.group(2)),
            "psnr_y": float(pm.group(1)), "psnr_avg": float(pm.group(4)),
            "per_frame_ssim_y": [round(x["ssim_y"], 6) for x in per]}

def framemd5(path):
    P = run(["-v", "error", "-i", path, "-map", "0:v", "-f", "framemd5", "-"])
    rc, out, err = P.returncode, P.stdout, P.stderr
    assert rc == 0, err[-500:]
    lines = [l.strip() for l in out.splitlines() if l.strip() and not l.startswith("#")]
    return {"count": len(lines), "first3": [l.split(",")[-1].strip() for l in lines[:3]],
            "agg_sha256": hashlib.sha256("\n".join(lines).encode()).hexdigest()}

def audio_md5(path):
    P = run(["-v", "error", "-i", path, "-map", "0:a", "-f", "md5", "-"])
    rc, out, err = P.returncode, P.stdout, P.stderr
    assert rc == 0, err[-500:]
    return out.strip().split("=")[-1]

def video_info(path):
    p = run(["-i", path]); err = p.stderr
    m = re.search(r"Video: (\S+).*?, (\d+)x(\d+).*?, (\d+) fps", err)
    a = re.search(r"Audio: (\S+).*?, (\d+) Hz, (\S+)", err)
    return {"video": m.groups() if m else None, "audio": a.groups() if a else None,
            "bytes": os.path.getsize(path)}

def frame_png(path, n, out_png):
    P = run(["-v", "error", "-i", path, "-vf", f"select=eq(n\\,{n})", "-vframes", "1", "-y", out_png])
    rc, out, err = P.returncode, P.stdout, P.stderr
    assert rc == 0 and os.path.exists(out_png), err[-500:]

def texture_grain(path, n):
    png = f"/tmp/r118-p213-{os.path.basename(path)}-f{n}.png"
    frame_png(path, n, png)
    im = Image.open(png).convert("L")
    med = im.filter(ImageFilter.MedianFilter(size=3))
    a = np.asarray(im, dtype=np.float64)
    m = np.asarray(med, dtype=np.float64)
    hp = a - m
    # texture = median-filtered local detail energy (std of blurred median image's Laplacian-like gradient)
    blur = np.asarray(med.filter(ImageFilter.GaussianBlur(radius=2)), dtype=np.float64)
    texture = float(np.std(m - blur))
    grain = float(np.std(hp))
    # periodic-grid signature: row/column high-pass mean-energy FFT at periods 16, 32, 256 px
    row_energy = np.mean(hp ** 2, axis=1)
    col_energy = np.mean(hp ** 2, axis=0)
    def periodic(e, period):
        # energy ratio at exactly the given spatial period (cycles = len/period)
        F = np.abs(np.fft.rfft(e - e.mean())) ** 2
        freqs = np.fft.rfftfreq(len(e), d=1.0)
        k = int(round((1.0 / period) * len(e)))
        if k <= 0 or k >= len(freqs): return None
        band = F[max(1, k - 1):min(len(F), k + 2)].sum()
        return float(band / (F[1:].sum() + 1e-12))
    return {"frame": n, "texture_median_detail": round(texture, 6), "grain_hp_std": round(grain, 6),
            "row_periodic_16": periodic(row_energy, 16), "col_periodic_16": periodic(col_energy, 16),
            "row_periodic_32": periodic(row_energy, 32), "col_periodic_32": periodic(col_energy, 32),
            "row_periodic_256": periodic(row_energy, 256), "col_periodic_256": periodic(col_energy, 256)}

if __name__ == "__main__":
    res = {"arms": {"A_degrid": {"path": A, **video_info(A), "framemd5": framemd5(A), "audio_md5": audio_md5(A)},
                    "B_released": {"path": B, **video_info(B), "framemd5": framemd5(B), "audio_md5": audio_md5(B)}},
           "comparison": ssim_pair(A, B)}
    for n in [0, 11, 21]:
        res.setdefault("texture_grain", {})[str(n)] = {"A_degrid": texture_grain(A, n),
                                                       "B_released": texture_grain(B, n)}
    # side-by-side contact sheet: A top row, B bottom row, frames 0/11/21
    ims = []
    for path in [A, B]:
        for n in [0, 11, 21]:
            png = f"/tmp/r118-p213-{os.path.basename(path)}-f{n}.png"
            ims.append(Image.open(png).convert("RGB"))
    w, h = ims[0].size
    tw, th = w // 2, h // 2
    sheet = Image.new("RGB", (tw * 3, (th + 24) * 2), (245, 245, 245))
    draw = ImageDraw.Draw(sheet)
    for row, tag in enumerate(["A: degrid_r4_fp16", "B: released fp16"]):
        draw.text((8, row * (th + 24) + 4), tag, fill=(20, 20, 20))
        for col in range(3):
            im = ims[row * 3 + col].resize((tw, th))
            sheet.paste(im, (col * tw, row * (th + 24) + 24))
    sheet.save(SHEET)
    res["contact_sheet"] = SHEET
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=2)
    print(json.dumps({k: v for k, v in res.items() if k != "texture_grain"}, indent=2))
    print("texture_grain:", json.dumps(res["texture_grain"], indent=2))