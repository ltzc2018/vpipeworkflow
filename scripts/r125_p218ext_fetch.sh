#!/bin/bash
# R125 P218 extension: fetch full-precision pi-H3 1.5 2-step DWD adapter (3.55 GiB)
set -u
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
M=/Users/minichen/AI-Models/vpipe-workspace/models
LOG=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/logs/r125/p218ext-fetch.log
mkdir -p "$M/Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter" "$(dirname "$LOG")"

DST="$M/Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors"
URL="https://www.modelscope.cn/models/Lakonik/pi-H3/resolve/master/pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors"
SZ=3806541560

{
  echo "START $(date '+%Y-%m-%d %H:%M:%S')"
  if [ -f "$DST.done" ] && [ -f "$DST" ] && [ "$(stat -f%z "$DST")" -eq "$SZ" ]; then
    echo "SKIP $DST ($SZ B)"
  else
    for i in 1 2 3; do
      curl -fL --retry 2 --connect-timeout 30 -C - -o "$DST" "$URL" && break
      echo "RETRY $i $(date '+%H:%M:%S')"
    done
  fi
  curl -fL -sS -o "$M/Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter/config.json" \
    "https://www.modelscope.cn/models/Lakonik/pi-H3/resolve/master/pi_h3_1_5_2step_dwd_adapter/config.json"
  CUR=$(stat -f%z "$DST" 2>/dev/null || echo 0)
  echo "DONE size=$CUR expect=$SZ $(date '+%Y-%m-%d %H:%M:%S')"
  if [ "$CUR" -eq "$SZ" ]; then : > "$DST.done"; echo "ALL_FETCH_OK"; exit 0; fi
  echo "FETCH_FAIL"
  exit 1
} >> "$LOG" 2>&1
