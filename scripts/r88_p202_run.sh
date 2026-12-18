#!/bin/bash
set -u
WS="$HOME/AI-Models/vpipe-workspace"
LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
BIN="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
cd "$WS" || exit 1
mkdir -p "$LAB/out/r88" "$LAB/logs"
for ARM in a-base b-custom7 a2-repeat; do
  PIPE="./pipelines/r88-p202-$ARM.vpipeline"
  LOG="$LAB/logs/r88-p202-$ARM.log"
  echo "[$(date '+%H:%M:%S')] START $ARM"
  timeout 200 "$BIN" --launch "$PIPE" > "$LOG" 2>&1
  RC=$?
  case "$ARM" in
    a-base) MP4="$LAB/out/r88/p202-A.mp4";;
    b-custom7) MP4="$LAB/out/r88/p202-B.mp4";;
    a2-repeat) MP4="$LAB/out/r88/p202-A2.mp4";;
  esac
  SZ="NA"; [ -f "$MP4" ] && SZ=$(wc -c < "$MP4" | tr -d ' ')
  DENOISE=$(grep -c "h3-denoise" "$LOG" 2>/dev/null || echo 0)
  INERT=$(grep -ci "inert" "$LOG" 2>/dev/null || echo 0)
  AUDIO_SIG=$(grep -c "audio's sigmas as given" "$LOG" 2>/dev/null || echo 0)
  echo "[$(date '+%H:%M:%S')] DONE $ARM rc=$RC bytes=$SZ h3-denoise=$DENOISE inert=$INERT audio-as-given=$AUDIO_SIG"
done
echo "ALL_DONE"
