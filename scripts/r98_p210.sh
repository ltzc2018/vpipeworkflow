#!/bin/bash
# R98 — P210 第一步：同一 graph 内两个 generate-video（各带 keep_loaded=600）观测
#   (1) 调度器把两者并行还是分阶段（clock domains 行）
#   (2) 日志有没有 "kept from the last bake" / keep_loaded is not taken --
set -u
TAG="$1"; NAME="$2"
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
unset VPIPE_H3_REBAKE
mkdir -p "$LAB/logs/r98"
LOG="$LAB/logs/r98/$TAG-$NAME.log"; DONE="$LAB/logs/r98/$TAG.done"
if [ -f "$DONE" ]; then echo "skip (done)"; exit 0; fi
cd "$WS" || exit 3
START=$(date +%s)
timeout 600 "$VPIPE" --launch "./pipelines/$NAME.vpipeline" > "$LOG" 2>&1
RC=$?; END=$(date +%s); DUR=$((END-START))
INERT=$(grep -c inert "$LOG"); KEPT=$(grep -c "kept from the last bake" "$LOG")
BAKE=$(grep -c -i "baked AdaLN" "$LOG"); KT=$(grep -c "keep_loaded is not taken" "$LOG")
BYTES=$(ls -l "$WS"/out/r98-*.mp4 2>/dev/null | awk '{print $5}' | tr '\n' ',')
echo "TAG=$TAG NAME=$NAME rc=$RC dur=${DUR}s inert=$INERT kept=$KEPT bake=$BAKE kt_na=$KT mp4s=$BYTES" | tee "$DONE"
