#!/bin/bash
set -uo pipefail
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
WS="$HOME/AI-Models/vpipe-workspace"
OUT="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/logs/r108"
PIPE="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/pipelines/r108-p43-gputhermal.vpipeline"
mkdir -p "$OUT"
cd "$WS" || { echo "cd fail"; exit 1; }

# start generation
VPIPE_DISABLE_TELEMETRY=1 VPIPE_MODEL_SOURCE=modelscope "$VPIPE" --launch "$PIPE" > "$OUT/p43-gen.log" 2>&1 &
GENPID=$!
echo "GENPID=$GENPID START=$(date '+%F %T')"
: > "$OUT/p43-gputhermal.jsonl"

# poll gpu-thermal while generation alive
while kill -0 "$GENPID" 2>/dev/null; do
  TS=$(date '+%Y-%m-%d %H:%M:%S')
  JSON=$("$VPIPE" --gpu-thermal 2>/dev/null)
  echo "{\"ts\":\"$TS\",\"sample\":$JSON}" >> "$OUT/p43-gputhermal.jsonl"
  sleep 4
done
wait "$GENPID"; RC=$?
echo "GEN_RC=$RC END=$(date '+%F %T')"
echo "{\"event\":\"gen_done\",\"rc\":$RC,\"ts\":\"$(date '+%Y-%m-%d %H:%M:%S')\"}" >> "$OUT/p43-gputhermal.jsonl"
touch "$OUT/p43-gen.done"
