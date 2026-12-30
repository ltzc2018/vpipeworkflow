#!/bin/bash
# R116 P218 arm B: fetch non-DWD full-precision pi-H3 1.5 4-step adapter
set -u
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
M=/Users/minichen/AI-Models/vpipe-workspace/models
LOG=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/logs/r116/p218-fetch-b.log
mkdir -p "$M/Lakonik/pi-H3/pi_h3_1_5_4step_adapter"
{
  echo "GET arm-B adapter $(date '+%H:%M:%S')"
  curl -fL --retry 2 --connect-timeout 30 -o "$M/Lakonik/pi-H3/pi_h3_1_5_4step_adapter/diffusion_pytorch_model.safetensors" \
    "https://www.modelscope.cn/models/Lakonik/pi-H3/resolve/master/pi_h3_1_5_4step_adapter/diffusion_pytorch_model.safetensors"
  curl -fL -sS -o "$M/Lakonik/pi-H3/pi_h3_1_5_4step_adapter/config.json" \
    "https://www.modelscope.cn/models/Lakonik/pi-H3/resolve/master/pi_h3_1_5_4step_adapter/config.json"
  echo "ARM_B_FETCH_OK $(date '+%H:%M:%S')"
} >> "$LOG" 2>&1
echo $? > "$LOG.rc"
