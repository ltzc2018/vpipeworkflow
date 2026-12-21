#!/bin/bash
# R95 — AdaLN bake 预算三态 + REBAKE A/B（零下载，短片段）
# usage: r95_adaln_bake.sh <TAG>   TAG in A A2 B C D
#   A  baseline (no env)                        -> bake as usual (64 MB / 7 rows)
#   A2 baseline repeat                          -> noise floor
#   B  VPIPE_H3_ADALN_BAKE_MAX_MB=1             -> expect budget overrun (fail-soft?)
#   C  B's env + VPIPE_H3_REBAKE=1              -> expect "kept from the last bake"
#   D  VPIPE_H3_ADALN_BAKE_MAX_MB=100           -> expect bake to fit (100 MB > 64 MB)
set -u
TAG="$1"
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
mkdir -p "$LAB/logs/r95"

case "$TAG" in
  A)  NAME=A-base2;    ENVV="";;
  A2) NAME=A2-base2;   ENVV="";;
  A3) NAME=A3-base3;   ENVV="";;
  B)  NAME=B-bake1mb;  ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=1";;
  C)  NAME=C-rebake;   ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=1 VPIPE_H3_REBAKE=1";;
  D)  NAME=D-bake100mb; ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=100";;
  E)  NAME=E-bake4096; ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=4096";;
  F)  NAME=F-bake1024; ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=1024";;
  G)  NAME=G-bake512;  ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=512";;
  F2) NAME=F2-bake1024; ENVV="VPIPE_H3_ADALN_BAKE_MAX_MB=1024";;
  *) echo "bad tag $TAG"; exit 2;;
esac

PIPE="r95-$NAME"

DONE="$LAB/logs/r95/$TAG.done"
LOG="$LAB/logs/r95/$TAG-$NAME.log"
if [ -f "$DONE" ]; then echo "skip $TAG (done)"; exit 0; fi
rm -f "$WS/out/r95-$NAME.mp4"

cd "$WS" || exit 3
START=$(date +%s)
if [ -n "$ENVV" ]; then
  env $ENVV timeout 420 "$VPIPE" --launch "./pipelines/$PIPE.vpipeline" > "$LOG" 2>&1
else
  timeout 420 "$VPIPE" --launch "./pipelines/$PIPE.vpipeline" > "$LOG" 2>&1
fi
RC=$?
END=$(date +%s)
DUR=$((END-START))
INERT=$(grep -c inert "$LOG")
BYTES=$(stat -f%z "$WS/out/r95-$NAME.mp4" 2>/dev/null || echo 0)
BAKE=$(grep -c "bak" "$LOG")
echo "TAG=$TAG NAME=$NAME rc=$RC dur=${DUR}s inert=$INERT bytes=$BYTES bakeLines=$BAKE" | tee "$DONE"