#!/usr/bin/env python3
"""R97 — P209 增强判据：跨 tile 边界的亮度阶跃与局部对比 + 三臂互比。

补充 r97_seam.py 的三点：
 1) 跨边界亮度阶跃（step）：在 tile 边界 B 处，比较 |mean(行 B-1) - mean(行 B)|
    与相邻非边界处同类差值的分布 —— 直接检验「拼接错位产生的亮度台阶」。
 2) 边界带 vs 紧邻环带：边界 ±2 px 与 ±(3..16) px 环带的梯度比，
    避免「边界比全图中位数低」这种被稀释的判据。
 3) 三臂互比：不同 overlap 输出的逐像素差，说明 overlap 影响的是哪部分像素。
"""
import json, os
import numpy as np
from PIL import Image

IMG_DIR = "/tmp/r97/img"
OUT = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/report/snapshots/r97/p209-seam-verdict2.json"
TILE = 1024


def gray(p):
    return np.asarray(Image.open(p).convert("L"), dtype=np.float32)


def step_and_band(a):
    h, w = a.shape
    rowmean = a.mean(axis=1)
    colmean = a.mean(axis=0)
    out = {}
    for name, prof in (("row", rowmean), ("col", colmean)):
        # 相邻差分的绝对值：全图分布
        d = np.abs(np.diff(prof))
        # 边界处的差分索引（B-1 -> B），B = k*TILE
        idxs = [k * TILE - 1 for k in range(1, h // TILE + 1) if k * TILE - 1 < len(d)]
        if not idxs:
            out[name] = {}
            continue
        bd = d[idxs]
        out[name] = {
            "boundaries": [i + 1 for i in idxs],
            "step_at_boundary": [round(float(x), 4) for x in bd],
            "step_max": round(float(bd.max()), 4),
            "step_median_global": round(float(np.median(d)), 4),
            "step_ratio": round(float(bd.max() / max(np.median(d), 1e-6)), 3),
        }
    # 边界带 vs 邻域环带（梯度）
    g_row = np.abs(np.diff(a, axis=0)).mean(axis=1)
    g_col = np.abs(np.diff(a, axis=1)).mean(axis=0)
    for name, g in (("row", g_row), ("col", g_col)):
        band, near = [], []
        n = len(g)
        for k in range(1, n // TILE + 1):
            c = k * TILE
            lo, hi = max(0, c - 3), min(n, c + 3)
            if hi > lo:
                band.append(float(g[lo:hi].mean()))
            lo2, hi2 = max(0, c - 16), max(0, c - 3)
            lo3, hi3 = min(n, c + 3), min(n, c + 16)
            if hi2 > lo2:
                near.append(float(g[lo2:hi2].mean()))
            if hi3 > lo3:
                near.append(float(g[lo3:hi3].mean()))
        b = float(np.mean(band)) if band else float("nan")
        nn = float(np.mean(near)) if near else float("nan")
        out.setdefault(name, {}).update({
            "band_grad": round(b, 4),
            "near_grad": round(nn, 4),
            "band_vs_near_ratio": round(b / nn, 3) if nn > 0 else None,
        })
    return out


def main():
    arms = [("OV10", 0.1), ("OV25", 0.25), ("OV50", 0.5)]
    res, imgs = {}, {}
    for tag, ov in arms:
        p = os.path.join(IMG_DIR, f"{tag}.png")
        if not os.path.exists(p):
            continue
        a = gray(p)
        imgs[tag] = a
        r = {"overlap": ov, "size": [a.shape[1], a.shape[0]]}
        r.update(step_and_band(a))
        res[tag] = r

    # 三臂互比（逐像素绝对差）
    cross = {}
    tags = list(res)
    for i in range(len(tags)):
        for j in range(i + 1, len(tags)):
            a, b = imgs[tags[i]], imgs[tags[j]]
            if a.shape != b.shape:
                continue
            d = np.abs(a - b)
            cross[f"{tags[i]}_vs_{tags[j]}"] = {
                "mean_abs": round(float(d.mean()), 4),
                "p99": round(float(np.percentile(d, 99)), 3),
                "max": round(float(d.max()), 3),
                "changed_gt8_pct": round(float((d > 8).mean() * 100), 3),
            }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"tile_px": TILE, "arms": res, "cross": cross}, open(OUT, "w"), indent=2, ensure_ascii=False)

    print(f"{'tag':6s}{'ov':>6s}{'step_max':>11s}{'step_med':>11s}{'step_ratio':>12s}"
          f"{'band_grad':>11s}{'near_grad':>11s}{'band/near':>11s}")
    for tag, ov in arms:
        if tag not in res:
            print(f"{tag:6s}{ov:>6}{'MISSING':>11s}")
            continue
        r = res[tag]
        row = r["row"]
        print(f"{tag:6s}{ov:>6}{row['step_max']:>11.4f}{row['step_median_global']:>11.4f}"
              f"{row['step_ratio']:>12.3f}{row['band_grad']:>11.4f}{row['near_grad']:>11.4f}"
              f"{row['band_vs_near_ratio']:>11.3f}")
    print("\n--- 跨臂逐像素差 ---")
    for k, v in cross.items():
        print(f"{k:16s} meanAbs={v['mean_abs']:8.4f} p99={v['p99']:7.3f} max={v['max']:6.1f} changed>8={v['changed_gt8_pct']:.3f}%")
    print(f"\nverdict -> {OUT}")


if __name__ == "__main__":
    main()
