#!/bin/bash
# R116 P218: fetch pruned int8_convrot DiT + full-precision pi-H3 1.5 4-step DWD adapter
set -u
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
M=/Users/minichen/AI-Models/vpipe-workspace/models
LOG=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/logs/r116/p218-fetch.log
mkdir -p "$M/Comfy-Org/MiniMax-H3/diffusion_models" "$M/Lakonik/pi-H3/pi_h3_1_5_4step_dwd_adapter"
mkdir -p "$(dirname "$LOG")"

fetch() {
  local url="$1" dst="$2" sz="$3"
  if [ -f "$dst.done" ] && [ -f "$dst" ]; then
    local cur; cur=$(stat -f%z "$dst")
    if [ "$cur" -eq "$sz" ]; then echo "SKIP $dst ($cur B)"; return 0; fi
  fi
  echo "GET $url -> $dst (expect $sz B) $(date '+%H:%M:%S')"
  for i in 1 2 3; do
    curl -fL --retry 2 --connect-timeout 30 -C - -o "$dst" "$url" && break
    echo "RETRY $i $(date '+%H:%M:%S')"
  done
  local cur; cur=$(stat -f%z "$dst" 2>/dev/null || echo 0)
  echo "DONE $dst size=$cur expect=$sz $(date '+%H:%M:%S')"
  if [ "$cur" -eq "$sz" ]; then : > "$dst.done"; return 0; fi
  return 1
}

{
  fetch "https://www.modelscope.cn/models/Comfy-Org/MiniMax-H3/resolve/master/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors" \
        "$M/Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors" 20970379616
  fetch "https://www.modelscope.cn/models/Lakonik/pi-H3/resolve/master/pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors" \
        "$M/Lakonik/pi-H3/pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors" 3806541560
  curl -fL -sS -o "$M/Lakonik/pi-H3/pi_h3_1_5_4step_dwd_adapter/config.json" \
        "https://www.modelscope.cn/models/Lakonik/pi-H3/resolve/master/pi_h3_1_5_4step_dwd_adapter/config.json"
  echo "ALL_FETCH_OK $(date '+%H:%M:%S')"
} >> "$LOG" 2>&1
echo $? > "$LOG.rc"
