#!/bin/bash
# R98 — P210 臂 C：VPIPE_H3_STREAM=0（关掉流式）能否让 keep_loaded 被采纳
set -u
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1 VPIPE_MODEL_SOURCE=modelscope
unset VPIPE_H3_REBAKE
LOG="$LAB/logs/r98/C-nostream.log"; DONE="$LAB/logs/r98/C.done"
if [ -f "$DONE" ]; then echo "skip (done)"; exit 0; fi
cd "$WS" || exit 3
START=$(date +%s)
VPIPE_H3_STREAM=0 timeout 600 "$VPIPE" --launch "./pipelines/r98-A-one.vpipeline" > "$LOG" 2>&1
RC=$?; END=$(date +%s); DUR=$((END-START))
echo "ARM=C rc=$RC dur=$((END-START))s inert=$(grep -c inert "$LOG") kt_na=$(grep -c 'keep_loaded is not taken' "$LOG") kept=$(grep -c 'kept from the last bake' "$LOG") oom=$(grep -c -i 'not enough memory\|out of memory\|failed to allocate' "$LOG")" | tee "$DONE"
grep -n -i "footprint\|keep_loaded\|residency probe\|residency ended\|not enough\|error" "$LOG" | cut -c1-220 | head -12
