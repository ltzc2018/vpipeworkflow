#!/bin/bash
# R94 P183 remaining attention knobs A/B — run one arm per invocation
# usage: r94_p183_rest.sh <TAG>   where TAG in A B C D E F
set -u
TAG="$1"
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
WS=/Users/minichen/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope

case "$TAG" in
  A) NAME=A-base;        ENVV="";;
  B) NAME=B-attnbq;      ENVV="VPIPE_H3_ATTN_BQ=1";;
  C) NAME=C-fusedattn;   ENVV="VPIPE_H3_FUSED_ATTN=1";;
  D) NAME=D-fvaenonax;   ENVV="VPIPE_H3_FVAE_NO_NAX_ATTN=1";;
  E) NAME=E-nonax;       ENVV="VPIPE_H3_NO_ATTN_NAX=1";;
  F) NAME=F-notileauto;  ENVV="VPIPE_H3_NO_ATTN_TILE_AUTOTUNE=1";;
  *) echo "bad tag $TAG"; exit 2;;
esac

DONE="$LAB/logs/r94/$TAG.done"
LOG="$LAB/logs/r94/$TAG-$NAME.log"
if [ -f "$DONE" ]; then echo "skip $TAG (done)"; exit 0; fi
rm -f "$WS/out/$TAG-$NAME.mp4"

cd "$WS" || exit 3
START=$(date +%s)
if [ -n "$ENVV" ]; then
  env $ENVV timeout 300 "$VPIPE" --launch "./pipelines/r94-$NAME.vpipeline" > "$LOG" 2>&1
else
  timeout 300 "$VPIPE" --launch "./pipelines/r94-$NAME.vpipeline" > "$LOG" 2>&1
fi
RC=$?
END=$(date +%s)
DUR=$((END-START))
INERT=$(grep -c inert "$LOG")
BYTES=$(stat -f%z "$WS/out/$TAG-$NAME.mp4" 2>/dev/null || echo 0)
echo "TAG=$TAG NAME=$NAME rc=$RC dur=${DUR}s inert=$INERT bytes=$BYTES" | tee "$DONE"
