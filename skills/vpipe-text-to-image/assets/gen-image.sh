#!/bin/bash
# vpipe text-to-image generator script

set -u

VP="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
WS="/Users/minichen/AI-Models/vpipe-workspace"
LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"

cd "$WS" || exit 1
export VPIPE_DISABLE_TELEMETRY=1
mkdir -p "$WS/out"

# 提示词
P="$1"

if [ -z "$P" ]; then
    echo "Usage: $0 \"prompt text\""
    echo "Example: $0 \"A ginger tabby cat wearing a dark blue denim jacket...\""
    exit 1
fi

echo "━━ 提示词 ─────────────────────────────────────"
echo "$P"
echo
echo "━━ 运行 ─────────────────────────────"

time "$VP" --launch "./pipelines/z-image-turbo-t2i.vpipeline" \
    --stage-cfg "text-prompt::text=\"$P\"" \
    --stage-cfg "save-image::path=\"out/z-image-turbo.jpeg\"" \
    > "$LAB/t2i.log" 2>&1

echo "━━ 结果 ───────────────────────────────────────────────"
grep -E "memory-plan|residency probe|peak|ResourcePlan|out/z-image-turbo.jpeg" "$LAB/t2i.log" 2>/dev/null || echo "Peak memory info not found"
ls -la "out/z-image-turbo.jpeg" 2>/dev/null || echo "Output image not found"
