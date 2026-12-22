#!/bin/bash
# R97 — P207 v2：强制串行的双 generate-video（gen2.iport5 ← gen1.oport0 建立依赖）
# 目的：命中「kept from the last bake」需要 (a) 同一 transformer 实例热态
#       (b) 严格时间顺序 (c) 相同 timesteps/shift/lora (d) 不设 VPIPE_H3_REBAKE
set -u
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
# 注意：不设 VPIPE_H3_REBAKE —— 源码判定为 getenv==nullptr 才允许复用
unset VPIPE_H3_REBAKE
mkdir -p "$LAB/logs/r97"

PIPE="r97-rebake-serial"
LOG="$LAB/logs/r97/$PIPE.log"
DONE="$LAB/logs/r97/$PIPE.done"
if [ -f "$DONE" ]; then echo "skip (done)"; exit 0; fi

cd "$WS" || exit 3
rm -f "$WS/out/r97-serial-gen1.mp4" "$WS/out/r97-serial-gen2.mp4"
START=$(date +%s)
timeout 900 "$VPIPE" --launch "./pipelines/$PIPE.vpipeline" > "$LOG" 2>&1
RC=$?
END=$(date +%s)
DUR=$((END-START))
KEPT=$(grep -c "kept from the last bake" "$LOG")
BAKE=$(grep -c "baked AdaLN" "$LOG")
B1=$(stat -f%z "$WS/out/r97-serial-gen1.mp4" 2>/dev/null || echo 0)
B2=$(stat -f%z "$WS/out/r97-serial-gen2.mp4" 2>/dev/null || echo 0)
echo "PIPE=$PIPE rc=$RC dur=${DUR}s kept_lines=$KEPT bake_lines=$BAKE gen1_bytes=$B1 gen2_bytes=$B2" | tee "$DONE"
echo "--- bake / kept / error 行 ---"
grep -n -i -E "baked AdaLN|kept from|error|fail|refus|reject|not a|shape" "$LOG" | cut -c1-230 | head -30
