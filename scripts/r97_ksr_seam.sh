#!/bin/bash
# R97 — P209：KSR x4 的 16-tile 拼接缝与 overlap 量化判据（零下载）
# usage: r97_ksr_seam.sh <TAG>      TAG in OV10 OV25 OV50 OV90
# 判据：overlap 0.1/0.25(基线)/0.5/0.9 四档，同一输入图 (768² -> 3072²)，
#       产物由 r97_seam.py 计算 seam_grad_ratio（行/列方向梯度跳变）与 tile 边界命中。
set -u
TAG="$1"
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
mkdir -p "$LAB/logs/r97" /tmp/r97/img

case "$TAG" in
  OV10) OV=0.1 ;;
  OV25) OV=0.25 ;;
  OV50) OV=0.5 ;;
  OV90) OV=0.9 ;;
  *) echo "bad tag $TAG"; exit 2 ;;
esac
PIPE="r97-ksr-ov${TAG#OV}"
if [ "$TAG" = "OV25" ]; then PIPE="r97-ksr-ov25"; fi

DONE="$LAB/logs/r97/$TAG.done"
LOG="$LAB/logs/r97/$TAG-$PIPE.log"
if [ -f "$DONE" ]; then echo "skip $TAG (done)"; exit 0; fi

cd "$WS" || exit 3
START=$(date +%s)
timeout 900 "$VPIPE" --launch "./pipelines/$PIPE.vpipeline" > "$LOG" 2>&1
RC=$?
END=$(date +%s)
DUR=$((END-START))
INERT=$(grep -c inert "$LOG")
LOADED=$(grep -c "Kandinsky ImageSR loaded in" "$LOG")
SIZE=$(grep -o "[0-9]*x[0-9]* -> [0-9]*x[0-9]* (x4, [0-9]* tile(s)) in [0-9.]* s" "$LOG" | tail -1)
OUT=$(ls -la /tmp/r97/img/${TAG}.png 2>/dev/null | awk '{print $5}')
echo "TAG=$TAG PIPE=$PIPE overlap=$OV rc=$RC dur=${DUR}s inert=$INERT loaded=$LOADED out_bytes=$OUT | $SIZE" | tee "$DONE"
