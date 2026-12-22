#!/bin/bash
# R97 — P207：多生成进程内验 VPIPE_H3_REBAKE（零下载，两次 24 帧短片）
# 判据：同一条 pipeline 串两个 generate-video（共享同一 model-select 实例），
#       看第二次是否 emit "AdaLN tables for these N steps kept from the last bake"。
set -u
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
mkdir -p "$LAB/logs/r97"

PIPE="r97-rebake-two-gen"
LOG="$LAB/logs/r97/$PIPE.log"
DONE="$LAB/logs/r97/$PIPE.done"
if [ -f "$DONE" ]; then echo "skip (done)"; exit 0; fi

cd "$WS" || exit 3
rm -f "$WS/out/r97-rebake-gen1.mp4" "$WS/out/r97-rebake-gen2.mp4"
START=$(date +%s)
timeout 900 "$VPIPE" --launch "./pipelines/$PIPE.vpipeline" > "$LOG" 2>&1
RC=$?
END=$(date +%s)
DUR=$((END-START))
KEPT=$(grep -c "kept from the last bake" "$LOG")
BAKE=$(grep -c -i "bake" "$LOG")
B1=$(stat -f%z "$WS/out/r97-rebake-gen1.mp4" 2>/dev/null || echo 0)
B2=$(stat -f%z "$WS/out/r97-rebake-gen2.mp4" 2>/dev/null || echo 0)
echo "PIPE=$PIPE rc=$RC dur=${DUR}s kept_lines=$KEPT bake_lines=$BAKE gen1_bytes=$B1 gen2_bytes=$B2" | tee "$DONE"
echo "--- bake/kept 相关行 ---"
grep -n -i -E "bake|kept from" "$LOG" | cut -c1-220 | head -40
