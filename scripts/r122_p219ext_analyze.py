#!/usr/bin/env python3
"""R122 P219 extension: Chinese <d> A/B/C quantitative verdict (seed 6, zero download)."""
import hashlib, json, os, re, subprocess
from PIL import Image, ImageDraw

WS = "/Users/minichen/AI-Models/vpipe-workspace"
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
FFMPEG = os.path.expanduser("~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/ffmpeg")
ARMS = [("A-d-tag", "A: <d>[Chinese] ...</d>"),
        ("B-zh-notag", "B: (S1) says: [中文] ... (no <d>)"),
        ("C-narrative", "C: narrative (no <d>)")]
TMP = "/tmp/r122-p219ext-ssim.txt"
OUT = os.path.join(LAB, "report", "snapshots", "r122", "p219ext-verdict.json")
SHEET = os.path.join(LAB, "deliverables", "r122", "p219ext-contact-sheet.png")

def run(args):
    return subprocess.run([FFMPEG] + args, capture_output=True, text=True)

def video_info(path):
    p = run(["-i", path]); err = p.stderr
    m = re.search(r"Video: (\S+).*?, (\d+)x(\d+).*?, (\d+) fps", err)
    a = re.search(r"Audio: (\S+).*?, (\d+) Hz, (\S+)", err)
    return {"video": list(m.groups()) if m else None,
            "audio": list(a.groups()) if a else None,
            "bytes": os.path.getsize(path)}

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

def volume(path):
    P = run(["-v", "info", "-i", path, "-map", "0:a", "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume: ([-\d.]+) dB", P.stderr)
    x = re.search(r"max_volume: ([-\d.]+) dB", P.stderr)
    return {"mean_db": float(m.group(1)) if m else None,
            "max_db": float(x.group(1)) if x else None}

def log_wall(tag):
    p = os.path.join(LAB, "logs", "r122", "p219ext-" + tag + ".log")
    txt = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r"PipelineRuntime: pipeline '[^']+' ran for ([\d.]+) s", txt)
    return {"wall_s": float(m.group(1)) if m else None,
            "error_reported": "Error reported" in txt}

def ssim_pair(a, b):
    fc = "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]ssim=stats_file=" + TMP
    P = run(["-v", "info", "-i", a, "-i", b, "-lavfi", fc, "-f", "null", "-"])
    assert P.returncode == 0, P.stderr[-800:]
    sm = re.search(r"SSIM Y:(\S+)\s+.*?All:(\S+)", P.stderr)
    P = run(["-v", "info", "-i", a, "-i", b,
             "-lavfi", "[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]psnr",
             "-f", "null", "-"])
    assert P.returncode == 0, P.stderr[-800:]
    pm = re.search(r"PSNR y:(\S+)\s+u:(\S+)\s+v:(\S+)\s+average:(\S+)", P.stderr)
    return {"ssim_y": float(sm.group(1)), "ssim_all": float(sm.group(2)),
            "psnr_y": float(pm.group(1)), "psnr_avg": float(pm.group(4)),
            "note": "不同提示词 = 不同 sigma 轨迹，仅作对照说明，不作画质比较（SOP 12.3/13.9）"}

def frame_png(path, n, out_png):
    P = run(["-v", "error", "-i", path, "-vf", f"select=eq(n\\,{n})", "-vframes", "1", "-y", out_png])
    assert P.returncode == 0 and os.path.exists(out_png), P.stderr[-500:]

if __name__ == "__main__":
    paths = {}
    res = {"round": 122, "seed": 6, "task": "P219 extension: Chinese dialogue <d> A/B/C ASR verdict",
           "config": {"width": 864, "height": 480, "frames": 124, "fps": 24, "steps": 4,
                      "video_shift": 12.0, "audio_shift": 3.0, "autotune": False, "i8_gemm": True,
                      "base": "local/MiniMax-H3-FL2VA-8bit",
                      "dit": "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
                      "vae_decode": "default released VAE via model-select iport 1"},
           "target_line": "我刚收到这个杯子，真的太喜欢了。", "arms": {}}
    ims = []
    for tag, label in ARMS:
        path = os.path.join(WS, "out", "r122-p219ext-" + tag + ".mp4")
        paths[tag] = path
        assert os.path.exists(path), path
        res["arms"][tag] = {"label": label, "path": path, **video_info(path),
                            "framemd5": framemd5(path), "audio_md5": audio_md5(path),
                            "volume": volume(path), "log": log_wall(tag)}
        for n in [0, 60, 123]:
            png = f"/tmp/r122-p219ext-{tag}-f{n}.png"
            frame_png(path, n, png)
            ims.append(Image.open(png).convert("RGB"))
    res["ab_direct_video_stream"] = {
        "A_vs_B": ssim_pair(paths["A-d-tag"], paths["B-zh-notag"]),
        "A_vs_C": ssim_pair(paths["A-d-tag"], paths["C-narrative"]),
    }
    w, h = ims[0].size
    tw, th = w // 2, h // 2
    sheet = Image.new("RGB", (tw * 3, (th + 24) * 3), (245, 245, 245))
    draw = ImageDraw.Draw(sheet)
    for row, (_, label) in enumerate(ARMS):
        draw.text((8, row * (th + 24) + 4), label, fill=(20, 20, 20))
        for col in range(3):
            sheet.paste(ims[row * 3 + col].resize((tw, th)), (col * tw, row * (th + 24) + 24))
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    sheet.save(SHEET)
    res["contact_sheet"] = SHEET
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: {"bytes": v["bytes"], "frames": v["framemd5"]["count"],
                          "audio_md5": v["audio_md5"], "volume": v["volume"], "log": v["log"]}
                      for k, v in res["arms"].items()}, indent=2, ensure_ascii=False))
