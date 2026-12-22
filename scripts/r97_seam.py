#!/usr/bin/env python3
"""R97 — P209 判据脚本：KSR x4 16-tile 拼接缝的 seam_grad_ratio 量化。

方法（与 P140 同法：行/列方向相邻像素梯度跳变）
  g_row[y] = mean_x |I[y+1,x] - I[y,x]|        （行方向梯度）
  g_col[x] = mean_y |I[y,x+1] - I[y,x]|        （列方向梯度）
  seam_grad_ratio = max(g) / median(g)          （单一方向的缝强度倍率）
  同时报告：
    - argmax 位置及其是否落在 tile 边界（1024 的倍数）附近
    - tile 边界带（边界 ±2 行/列）平均梯度 / 全图梯度中位数
    - 边界带内的 ratio（boundary_band_ratio）
输出：JSON 判决（report/snapshots/r97/p209-seam-verdict.json）+ 人读表
"""
import json, os, sys
import numpy as np
from PIL import Image

IMG_DIR = "/tmp/r97/img"
OUT = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/report/snapshots/r97/p209-seam-verdict.json"
TILE = 1024          # KSR x4 的 tile 尺寸（px）
BAND = 2             # 边界带半宽（行/列）


def gray(path):
    im = Image.open(path).convert("L")
    return np.asarray(im, dtype=np.float32)


def analyze(path):
    a = gray(path)
    h, w = a.shape
    dr = np.abs(np.diff(a, axis=0)).mean(axis=1)   # len h-1, 行 y -> y+1 的边界在 y+1
    dc = np.abs(np.diff(a, axis=1)).mean(axis=0)
    out = {"file": os.path.basename(path), "w": w, "h": h}

    for name, g in (("row", dr), ("col", dc)):
        med = float(np.median(g))
        mx = float(g.max())
        idx = int(g.argmax())
        pos = idx + 1                                    # 真实边界像素坐标
        # 距离最近的 tile 边界（1024 的倍数）
        k = round(pos / TILE)
        dist = pos - k * TILE
        # 边界带：所有 tile 边界 ±BAND 内的梯度均值
        bnd = []
        for m in range(1, int(round(max(h, w) / TILE)) + 1):
            c = m * TILE
            lo, hi = max(0, c - BAND - 1), min(len(g), c + BAND)
            if hi > lo:
                bnd.append(float(g[lo:hi].mean()))
        band_mean = float(np.mean(bnd)) if bnd else float("nan")
        out[name] = {
            "median": round(med, 4),
            "max": round(mx, 4),
            "argmax_pos": pos,
            "seam_grad_ratio": round(mx / med, 3) if med > 0 else None,
            "nearest_tile_boundary": k * TILE,
            "dist_to_boundary": int(dist),
            "at_tile_boundary": bool(abs(dist) <= BAND),
            "band_mean_grad": round(band_mean, 4),
            "boundary_band_ratio": round(band_mean / med, 3) if med > 0 else None,
        }
    return out


def main():
    order = [("OV10", 0.1), ("OV25", 0.25), ("OV50", 0.5), ("OV90", 0.9)]
    res = []
    for tag, ov in order:
        p = os.path.join(IMG_DIR, f"{tag}.png")
        if not os.path.exists(p):
            res.append({"tag": tag, "overlap": ov, "status": "missing", "file": p})
            continue
        r = analyze(p)
        r["tag"] = tag
        r["overlap"] = ov
        r["status"] = "ok"
        res.append(r)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"tile_px": TILE, "band": BAND, "results": res}, open(OUT, "w"), indent=2, ensure_ascii=False)

    print(f"{'tag':6s}{'ov':>6s}{'row_ratio':>11s}{'row_pos':>9s}{'row@bnd':>9s}"
          f"{'col_ratio':>11s}{'col_pos':>9s}{'col@bnd':>9s}{'band_ratio':>12s}")
    for r in res:
        if r.get("status") != "ok":
            print(f"{r['tag']:6s}{r['overlap']:>6}{'MISSING':>11s}")
            continue
        row, col = r["row"], r["col"]
        print(f"{r['tag']:6s}{r['overlap']:>6}{row['seam_grad_ratio']:>11.3f}{row['argmax_pos']:>9d}"
              f"{str(row['at_tile_boundary']):>9s}{col['seam_grad_ratio']:>11.3f}{col['argmax_pos']:>9d}"
              f"{str(col['at_tile_boundary']):>9s}{row['boundary_band_ratio']:>12.3f}")
    print(f"\nverdict -> {OUT}")


if __name__ == "__main__":
    main()
