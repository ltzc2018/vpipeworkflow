#!/bin/bash
# R92 P178 remainder: is VPIPE_WIRED_POOL_ENFORCE=1 a hard VETO (refuses graph when peak > pool)?
# dylib strings: "peak {} MB in phase '{}' is beyond the {} MB wired pool and wired_pool_enforce is on,
#                so the graph is refused rather than run with {} MB of it pageable."
# 3 arms, single experiment, serial. Fixed seed (pipeline seed=6).
set -u
WS=~/AI-Models/vpipe-workspace
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
OUT=$LAB/logs/r92
DONE=$OUT/p178-enforce.done
[ -f "$DONE" ] && { echo "already done"; exit 0; }
cd "$WS" || exit 9
export VPIPE_DISABLE_TELEMETRY=1 VPIPE_MODEL_SOURCE=modelscope
PIPE=./pipelines/h3-t2v-turbo.vpipeline   # 544x960 120f 4 step seed6 ~5min/arm

# Arm C: control, sub-working-set pool, NO enforce -> expect runs anyway (pageable/swap)
echo "=== ARM C (wired-pool-mb 12288, no enforce) start $(date) ==="
timeout 600 "$VPIPE" --launch $PIPE --wired-pool-mb 12288 > "$OUT/p178-C.log" 2>&1
echo "ARM C rc=$?"
cp -f out/h3-t2v-turbo.mp4 "$LAB/out/r92/p178-C.mp4" 2>/dev/null && echo "copied C"

# Arm D: sub-working-set pool + ENFORCE -> expect VETO (refuse, no mp4, nonzero exit)
rm -f out/h3-t2v-turbo.mp4
echo "=== ARM D (wired-pool-mb 12288, ENFORCE=1) start $(date) ==="
VPIPE_WIRED_POOL_ENFORCE=1 timeout 600 "$VPIPE" --launch $PIPE --wired-pool-mb 12288 > "$OUT/p178-D.log" 2>&1
echo "ARM D rc=$?"
cp -f out/h3-t2v-turbo.mp4 "$LAB/out/r92/p178-D.mp4" 2>/dev/null && echo "copied D (unexpected if veto)"

# Arm E: safe pool (>= observed peak ~15.3GB) + ENFORCE -> expect runs (no veto)
rm -f out/h3-t2v-turbo.mp4
echo "=== ARM E (wired-pool-mb 16384, ENFORCE=1) start $(date) ==="
VPIPE_WIRED_POOL_ENFORCE=1 timeout 600 "$VPIPE" --launch $PIPE --wired-pool-mb 16384 > "$OUT/p178-E.log" 2>&1
echo "ARM E rc=$?"
cp -f out/h3-t2v-turbo.mp4 "$LAB/out/r92/p178-E.mp4" 2>/dev/null && echo "copied E"

echo "ALL_DONE $(date)" > "$DONE"
echo "=== done $(date) ==="
