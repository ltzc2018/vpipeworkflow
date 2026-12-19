#!/bin/bash
# P178 runtime probe: does --wired-pool-mb get honored or silently rejected at real generation?
set -u
WS=~/AI-Models/vpipe-workspace
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
OUT=$LAB/logs/r91
DONE=$OUT/p178.done
[ -f "$DONE" ] && { echo "already done"; exit 0; }
cd "$WS" || exit 9
export VPIPE_DISABLE_TELEMETRY=1 VPIPE_MODEL_SOURCE=modelscope

# Arm A: baseline (no memory flag)
echo "=== ARM A (baseline) start $(date) ==="
"$VPIPE" --launch ./pipelines/h3-t2v-turbo.vpipeline > "$OUT/p178-A.log" 2>&1
echo "ARM A rc=$?"
cp -f out/h3-t2v-turbo.mp4 "$LAB/out/r91/p178-A.mp4" 2>/dev/null && echo "copied A"

# Arm B: with --wired-pool-mb 16384
echo "=== ARM B (--wired-pool-mb 16384) start $(date) ==="
"$VPIPE" --launch ./pipelines/h3-t2v-turbo.vpipeline --wired-pool-mb 16384 > "$OUT/p178-B.log" 2>&1
echo "ARM B rc=$?"
cp -f out/h3-t2v-turbo.mp4 "$LAB/out/r91/p178-B.mp4" 2>/dev/null && echo "copied B"

echo "ALL_DONE $(date)" > "$DONE"
echo "=== done ==="
