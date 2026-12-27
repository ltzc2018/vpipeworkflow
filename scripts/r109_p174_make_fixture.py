#!/usr/bin/env python3
"""P174 reproducible fixture: exact linear-motion clip (24fps) + ground truth (48fps) + scene-cut clip."""
import os
import numpy as np
from PIL import Image

OUT = "/Users/minichen/AI-Models/vpipe-workspace/fixtures/r109-p174"
os.makedirs(OUT, exist_ok=True)
W, H = 480, 272

def frame(sq_x, marker_x, white_bg=False):
    a = np.zeros((H, W, 3), dtype=np.uint8)
    if white_bg:
        a[:] = 240
    x = int(round(sq_x)); y = 112
    a[y:y+48, x:x+48] = (0, 0, 0) if white_bg else (255, 255, 255)
    mx = int(round(marker_x)); my = 40
    a[my:my+16, mx:mx+16] = (0, 0, 255) if white_bg else (255, 40, 40)
    return a

def save_png(seq, name):
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for i, arr in enumerate(seq):
        Image.fromarray(arr).save(os.path.join(d, "f%04d.png" % i))
    return d

# 24 fps source: 12 frames, t = k; square x = 40 + 24k, marker x = 100 + 12k
src = [frame(40 + 24*k, 100 + 12*k) for k in range(12)]
# 48 fps exact ground truth: 23 frames, t = m/2 -> square x = 40 + 12m, marker x = 100 + 6m
gt = [frame(40 + 12*m, 100 + 6*m) for m in range(23)]
# scene-cut clip at 24 fps: frames 0..5 same as src, frames 6..11 white-bg inverted pattern
cut = [frame(40 + 24*k, 100 + 12*k) for k in range(6)] + \
      [frame(340 - 24*(k-6), 260 - 12*(k-6), white_bg=True) for k in range(6, 12)]

for seq, name in [(src, "src24"), (gt, "gt48"), (cut, "cut24")]:
    print(name, len(seq), save_png(seq, name))
