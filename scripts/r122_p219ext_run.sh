#!/bin/bash
# R122 P219 extension: three Chinese dialogue arms serial, seed 6, .done idempotent
set -u
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS="/Users/minichen/AI-Models/vpipe-workspace"
mkdir -p "$LAB/logs/r122" "$LAB/deliverables/r122"
cd "$WS" || exit 1

for ARM in A-d-tag B-zh-notag C-narrative; do
  PIPE="$LAB/pipelines/r122-p219ext-${ARM}.vpipeline"
  LOG="$LAB/logs/r122/p219ext-${ARM}.log"
  DONE="$LAB/logs/r122/p219ext-${ARM}.done"
  if [ -f "$DONE" ]; then echo "SKIP $ARM (done)"; continue; fi
  T0=$(date +%s)
  echo "START $ARM $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG"
  "$VPIPE" --launch "$PIPE" >> "$LOG" 2>&1
  RC=$?
  T1=$(date +%s)
  echo "END $ARM rc=$RC elapsed=$((T1-T0))s $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG"
  echo "rc=$RC elapsed=$((T1-T0))s" > "$DONE"
done
echo "ALL_DONE"
