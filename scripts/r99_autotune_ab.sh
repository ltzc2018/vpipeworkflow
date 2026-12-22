#!/bin/bash
# R99 — autotune 与「H3 不可逐位复现」的关系（accel-keys.h 的 21 dB 断言的本机检验）
#   A 臂：autotune 默认(on) ×2   B 臂：generate-video/vae-decode/audio-vae-decode 三处 autotune:false ×2
#   判据：同臂内两跑是否逐位相同（帧/音频/PCM），以及跨臂像素差
set -u
TAG="$1"
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
LOG="$LAB/logs/r99/$TAG.log"; DONE="$LAB/logs/r99/$TAG.done"
if [ -f "$DONE" ]; then echo "skip(done) $TAG"; exit 0; fi
rm -f "$WS/out/r99-$TAG.mp4"
cd "$WS" || exit 3
S=$(date +%s)
timeout 480 "$VPIPE" --launch "./pipelines/r99-$TAG.vpipeline" > "$LOG" 2>&1
RC=$?; E=$(date +%s); D=$((E-S))
INERT=$(grep -c inert "$LOG")
TUNE=$(grep -c "gemm autotune" "$LOG")
TUNEMS=$(grep -o "gemm autotune [0-9]*" "$LOG" | head -1)
MP4="$WS/out/r99-$TAG.mp4"
if [ -f "$MP4" ]; then
  BYTES=$(stat -f %z "$MP4"); SHA=$(shasum -a 256 "$MP4" | cut -c1-16)
else BYTES=0; SHA=none; fi
echo "TAG=$TAG rc=$RC dur=${D}s inert=$INERT tune_lines=$TUNE [$TUNEMS] mp4=$BYTES sha=$SHA" | tee "$DONE"
