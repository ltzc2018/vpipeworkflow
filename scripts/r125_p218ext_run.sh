#!/bin/bash
# R125 P218 extension: 2-step DWD + 4-step DWD anchor, serial, .done idempotent.
set -u
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS="/Users/minichen/AI-Models/vpipe-workspace"
mkdir -p "$LAB/logs/r125" "$LAB/deliverables/r125"
cd "$WS" || exit 1

for ARM in A-2step-dwd B-4step-dwd; do
  PIPE="$LAB/pipelines/r125-p218ext-${ARM}.vpipeline"
  LOG="$LAB/logs/r125/p218ext-${ARM}.log"
  DONE="$LAB/logs/r125/p218ext-${ARM}.done"
  if [ -f "$DONE" ]; then echo "SKIP $ARM (done)"; continue; fi
  T0=$(date +%s)
  echo "START $ARM $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG"
  "$VPIPE" --launch "$PIPE" >> "$LOG" 2>&1
  RC=$?
  T1=$(date +%s)
  echo "END $ARM rc=$RC elapsed=$((T1-T0))s $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG"
  echo "rc=$RC elapsed=$((T1-T0))s" > "$DONE"
done
echo "ALL_DONE" > "$LAB/logs/r125/p218ext-all.done"
