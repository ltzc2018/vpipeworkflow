#!/bin/zsh
# framediff.sh — 无 ffmpeg 环境下的视频帧对比（macOS AVFoundation 通路）
# 用法: bash scripts/framediff.sh A.mp4 B.mp4 [N]
# 输出: 逐帧 meanAbsDiff / max / p99（128x72 或 256x144 缩放后比）
set -e
A="$1"; B="$2"; N="${3:-6}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BIN="${TMPDIR:-/tmp}/vpipe_framediff_extract"
if [ ! -x "$BIN" ] || [ "$HERE/r85_video_frame_diff.swift" -nt "$BIN" ]; then
  swiftc -O "$HERE/r85_video_frame_diff.swift" -o "$BIN" 2>/dev/null
fi
T=$(mktemp -d)
"$BIN" "$A" "$T/a" "$N" >/dev/null
"$BIN" "$B" "$T/b" "$N" >/dev/null
python3 - "$T" "$N" <<'PY'
import sys
from PIL import Image
import numpy as np
T,N=sys.argv[1],int(sys.argv[2])
allz=True
for i in range(N):
    a=np.asarray(Image.open(f'{T}/a-{i}.png').convert('RGB')).astype(np.float32)
    b=np.asarray(Image.open(f'{T}/b-{i}.png').convert('RGB')).astype(np.float32)
    d=np.abs(a-b); mx=d.max()
    if mx>0: allz=False
    print(f'frame {i}: mean={d.mean():8.3f} max={mx:5.0f} p99={np.percentile(d,99):6.1f} identical={mx==0}')
print('ALL IDENTICAL:',allz)
PY
echo "shas:"; shasum -a 256 "$A" "$B"
