#!/bin/bash
# R96 — Kandinsky ImageSR 2.0 本机首跑（零下载：权重已于本轮落地）
# usage: r96_ksr.sh TAG    TAG in A A2 B C D
set -u
TAG="$1"
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
mkdir -p "$LAB/logs/r96"
case "$TAG" in
  A)  PIPE=r96-A-x2-c4;;
  A2) PIPE=r96-A2-x2-c4;;
  B)  PIPE=r96-B-x2-c0;;
  C)  PIPE=r96-C-x1-c4;;
  D)  PIPE=r96-D-x4-c4;;
  *) echo "bad tag"; exit 2;;
esac
DONE="$LAB/logs/r96/$TAG.done"
LOG="$LAB/logs/r96/$TAG-$PIPE.log"
if [ -f "$DONE" ]; then echo "skip $TAG"; exit 0; fi
cd "$WS" || exit 3
START=$(date +%s)
timeout 900 "$VPIPE" --launch "./pipelines/$PIPE.vpipeline" > "$LOG" 2>&1
RC=$?
END=$(date +%s)
INERT=$(grep -c inert "$LOG")
echo "TAG=$TAG PIPE=$PIPE rc=$RC dur=$((END-START))s inert=$INERT" | tee "$DONE"
