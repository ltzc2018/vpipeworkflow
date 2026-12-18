#!/bin/bash
# R87 / P199 serial runner. Must run from the vpipe workspace (hf_dir relative paths).
set -u
WS="$HOME/AI-Models/vpipe-workspace"
LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
BIN="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope

cd "$WS" || exit 1
mkdir -p "$LAB/out/r87" "$LAB/logs"

for ARM in a-drop b-lora1 c-lora0-drop d-lora0-valid; do
  PIPE="./pipelines/r87-p199-$ARM.vpipeline"
  LOG="$LAB/logs/r87-p199-$ARM.log"
  echo "[$(date '+%H:%M:%S')] START $ARM"
  timeout 180 "$BIN" --launch "$PIPE" > "$LOG" 2>&1
  RC=$?
  MP4="$LAB/out/r87/p199-${ARM%%-*}.mp4"
  # normalize output name (a-drop -> a, etc.)
  case "$ARM" in
    a-drop) MP4="$LAB/out/r87/p199-a.mp4";;
    b-lora1) MP4="$LAB/out/r87/p199-b.mp4";;
    c-lora0-drop) MP4="$LAB/out/r87/p199-c.mp4";;
    d-lora0-valid) MP4="$LAB/out/r87/p199-d.mp4";;
  esac
  SZ="NA"; [ -f "$MP4" ] && SZ=$(wc -c < "$MP4" | tr -d ' ')
  INERT=$(grep -c "inert" "$LOG" 2>/dev/null || echo 0)
  echo "[$(date '+%H:%M:%S')] DONE $ARM rc=$RC bytes=$SZ inert=$INERT"
done
echo "ALL_DONE"
