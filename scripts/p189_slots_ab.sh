#!/bin/bash
# P189: VPIPE_H3_NO_SLOTS A/B — block-slots / prefetch 是否在本机生效
# 单臂小跑：512x288 / 49 帧 / 3 步 / seed 42，两条臂串行，幂等 (.done)
set -u
WS=/Users/minichen/AI-Models/vpipe-workspace
BIN="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
OUT=/tmp/p82
LOG=$OUT/run.log
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
cd "$WS" || exit 1

run_arm () {
  local name="$1"; shift
  if [ -f "$OUT/$name.done" ]; then echo "[skip] $name done" >> "$LOG"; return 0; fi
  echo "=== ARM $name start $(date '+%H:%M:%S') env=[$*] ===" >> "$LOG"
  env "$@" "$BIN" --launch "$OUT/$name.vpipeline" >> "$OUT/$name.log" 2>&1
  local rc=$?
  echo "=== ARM $name exit=$rc end $(date '+%H:%M:%S') ===" >> "$LOG"
  echo "$rc" > "$OUT/$name.done"
}

run_arm off VPIPE_H3_NO_SLOTS=1
run_arm on  VPIPE_H3_NO_SLOTS=0
echo "ALL_DONE $(date '+%H:%M:%S')" >> "$LOG"
