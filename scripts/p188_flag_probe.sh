#!/bin/bash
# P188 · CLI 标志面探活（零下载、零生成、只读）
# 用法: bash scripts/p188_flag_probe.sh [out.json]
# 判据: ① --list-views / --list-models 实际输出结构；② dylib 里标志对应符号；
#       ③ wired_pool_mb / swap_allowance_mb 的「no model manager in this build」判决串；
#       ④ --gpu-info 的 matrix_cores_gate 三连稳定性。
set -u
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
DYLIB="/Applications/Vpipe Manager.app/Contents/Frameworks/libvpipe.0.dylib"
OUT="${1:-/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/report/snapshots/p188-flag-probe-$(date +%Y%m%d-%H%M).json}"
mkdir -p "$(dirname "$OUT")"

echo "== 1. --version =="
"$VPIPE" --version 2>&1 | head -1

echo "== 2. dylib 标志符号（下划线形态才能命中）=="
for k in wired_pool_mb memory_cap_mb swap_allowance_mb wired_pool_enforce thermal_state os_thermal_state; do
  printf "  %-20s %s\n" "$k" "$(strings -a "$DYLIB" | grep -c -- "^.*$k" 2>/dev/null)"
done

echo "== 3. 拒绝/警告串 =="
strings -a "$DYLIB" | grep -E "no model manager in this build|wired_pool_pct covers|Set wired_pool_(mb|pct) to" | sort -u | sed 's/^/  /'

echo "== 4. --list-views =="
"$VPIPE" --list-views 2>/dev/null | python3 -c "
import sys,json
d=json.load(sys.stdin)
print('  views:', len(d), [x['id'] for x in d])
print('  keys :', sorted(d[0].keys()) if d else [])
"

echo "== 5. --list-models =="
"$VPIPE" --list-models 2>/dev/null | python3 -c "
import sys,json
from collections import Counter
d=json.load(sys.stdin)
cat=Counter(x.get('category') for x in d)
fam=Counter(x.get('family') for x in d)
print('  total:', len(d), '| categories:', dict(cat))
print('  families:', len(fam), '| top5:', fam.most_common(5))
print('  rows  :', ', '.join(sorted(d[0].keys())) if d else [])
"

echo "== 6. --gpu-info ×3（稳定性）=="
for i in 1 2 3; do
  "$VPIPE" --gpu-info 2>/dev/null | python3 -c "
import sys,json
d=json.load(sys.stdin)
g=d.get('matrix_cores_gate',{})
print('  run$i matrix_cores=%s gate=%s' % (d.get('matrix_cores'), {k:g.get(k) for k in ('device_family_apple10','macos_26_2_or_newer')}))
"
done

echo "== 7. --gpu-thermal 短超时（是否阻塞/输出形态）=="
START=$(date +%s)
timeout 12 "$VPIPE" --gpu-thermal 500 2>&1 | head -3
RC=$?
echo "  rc=$RC elapsed=$(( $(date +%s) - START ))s  (124=超时说明它是流式采样，不是一次性输出)"

echo "== 8. --plugin 无参行为 =="
"$VPIPE" --plugin 2>&1 | head -3 | sed 's/^/  /'

echo "done -> $OUT"
