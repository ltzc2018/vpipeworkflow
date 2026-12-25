#!/bin/bash
# nightly_guard.sh — vpipe 夜间自动任务统一守卫
#
# 背景（2026-11-23 第 24 轮）：
#   原 4 槽的「今天已跑则跳过 / 并发保护」判断写在 prompt 文本里靠 agent 自觉遵守，
#   既不可自动化测试，也会让「立即运行」在 last_run=今天 时空转。
#   本脚本把判断标准化为唯一可执行入口。
#
# ★★ 2026-11-23 23:55 用户修正（第 24 轮续）：
#   去掉「今天已跑则跳过」去重——**每次触发（点击运行或到点）都执行**；
#   仅保留并发保护（上一轮真正在跑才拒绝），避免两个槽同时写状态文件。
#   last_run 字段仍写入（审计痕迹），但不再作为跳过依据。
#
# ★★ 2026-12-25 P3-1 治理（用户确认实施）：03:00 补偿槽改为按需触发
#   原两槽同构、每天固定跑两轮（其中 03:00 多为重复静默轮询）。
#   新口径：01:00 主槽照旧只防并发；03:00 补偿槽 = 「并发锁 OR 当日已 release」
#   两条拒绝条件之一满足即跳过；force 手动补跑仍只拒并发（保留人工覆盖能力）。
#
# 模式：
#   check [HH:MM]      自动模式：并发中→SKIP(11)；03:00 且当日已 release→SKIP(10)；否则建锁→RUN(0)
#   force              立即运行（手动点击）：并发中→SKIP(11)；否则建锁→RUN(0)（忽略当日已 release）
#   status             显示当前状态（不修改任何文件）
#   release <R> [时间] 成功后推进 round 并删锁（仅此模式更新 last_run）
#   unlock             仅删锁，不改 state / last_run（失败兜底用，避免污染 03:00 的「当日已闭环」判据）
#   test [HH:MM]       隔离测试各槽判断（临时文件，不碰真实 state/lock）
#
# 退出码：0=RUN  10=补偿槽当日已闭环SKIP  11=并发中SKIP  2=用法错误
# 环境变量覆盖（测试用）：VPIPE_GUARD_STATE / VPIPE_GUARD_LOCK / VPIPE_SLOT
set -uo pipefail

LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
STATE="${VPIPE_GUARD_STATE:-$LAB/report/.auto-round-state.json}"
LOCK="${VPIPE_GUARD_LOCK:-$LAB/report/.auto-round.lock}"
TODAY=$(date '+%Y-%m-%d')
NOW=$(date '+%Y-%m-%d %H:%M')
MODE="${1:-check}"
SLOT="${2:-${VPIPE_SLOT:-}}"
LOCK_TTL=5400   # 90 分钟（与 SOP 硬超时一致）

jget() { python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d.get(sys.argv[2]) or '')" "$1" "$2" 2>/dev/null; }
last_run_date() { jget "$1" last_run | cut -c1-10; }
round_now() { r=$(jget "$1" round); if [ -n "$r" ]; then echo "$r"; else echo 0; fi; }
closed_today() { [ "$(last_run_date "$STATE")" = "$TODAY" ] && [ "$(round_now "$STATE")" -gt 0 ]; }
is_compensate_slot() { [ "$1" = "03:00" ] || [ "$1" = "3:00" ] || [ "$1" = "03" ]; }

decide() {
  # 拒绝条件 1：上一轮真的还在跑（并发锁新鲜）
  if [ -f "$LOCK" ]; then
    local mt age
    mt=$(stat -f %m "$LOCK" 2>/dev/null || echo 0)
    age=$(( $(date +%s) - mt ))
    if [ "$age" -lt "$LOCK_TTL" ]; then
      echo "SKIP|LOCK|上一轮未结束(锁存活 ${age}s < ${LOCK_TTL}s)"
      return 11
    fi
  fi
  # 拒绝条件 2（P3-1，仅 check 模式的 03:00 补偿槽）：当日已 release 则不重复跑
  if [ "$MODE" = "check" ] && is_compensate_slot "$SLOT" && closed_today; then
    echo "SKIP|ALREADY_CLOSED|当日已 release (last_run=$(last_run_date "$STATE")，round=$(round_now "$STATE"))，03:00 补偿槽跳过；force 可手动补跑"
    return 10
  fi
  # 01:00 主槽 / force 均无日期去重：last_run=今天 也照常 RUN
  local r=$(( $(round_now "$STATE") + 1 ))
  printf 'mode=%s slot=%s slot_run=%s\n' "$MODE" "${SLOT:-main}" "$NOW" > "$LOCK"
  echo "RUN||下一轮 R=${r}（锁已建立）"
  return 0
}

case "$MODE" in
  check)
    out=$(decide); rc=$?; echo "$out"; exit $rc ;;
  force)
    out=$(decide); rc=$?; echo "$out"; exit $rc ;;
  status)
    echo "TODAY=$TODAY  NOW=$NOW  MODE=status"
    echo "STATE=$STATE"
    cat "$STATE" 2>/dev/null || echo "(state 不存在)"
    echo "round=$(round_now "$STATE")  last_run_date=$(last_run_date "$STATE")  closed_today=$(closed_today && echo true || echo false)"
    echo "LOCK=$LOCK"
    if [ -f "$LOCK" ]; then
      echo "锁内容: $(cat "$LOCK")  mtime=$(stat -f '%Sm' -t '%Y-%m-%d %H:%M:%S' "$LOCK")"
    else
      echo "(无锁)"
    fi
    ;;
  release)
    R="${2:-}"; STAMP="${3:-$NOW}"
    if [ -z "$R" ]; then echo "用法: release <round> [\"stamp\"]" >&2; exit 2; fi
    mkdir -p "$(dirname "$STATE")"
    printf '{"round": %s, "last_run": "%s"}\n' "$R" "$STAMP" > "$STATE"
    rm -f "$LOCK"
    echo "RELEASED round=$R last_run=$STAMP (锁已删)"
    ;;
  unlock)
    rm -f "$LOCK"
    echo "UNLOCKED（仅删锁，state/last_run 未修改）"
    ;;
  test)
    TMP=$(mktemp -d /tmp/vpipe-guard-test.XXXXXX)
    printf '{"round": 101, "last_run": "%s 01:00"}\n' "$TODAY" > "$TMP/s_today"
    printf '{"round": 101, "last_run": "2026-12-24 03:00"}\n' > "$TMP/s_yesterday"
    echo "===== P3-1 守卫逻辑测试（隔离，不碰真实 state/lock） ====="
    echo "      ★ 01:00 主槽 / force：只看并发锁；03:00 补偿槽 check：并发锁 OR 当日已 release；unlock 不污染 last_run"
    # ★ 必须用子进程调用脚本自身：给 shell 函数前置 VAR=x 不会覆盖函数内已固定的全局 $LOCK
    run_case() {
      local desc="$1" st="$2" lk="$3" m="$4" slot="$5" out rc
      out=$(VPIPE_GUARD_STATE="$st" VPIPE_GUARD_LOCK="$lk" VPIPE_SLOT="$slot" bash "$0" "$m" "$slot" 2>&1); rc=$?
      printf '%-38s %s  exit=%s\n' "$desc" "$out" "$rc"
    }
    run_case "场景1 01:00主槽当日已跑→RUN(0)"   "$TMP/s_today"     "$TMP/l1" check "01:00"
    run_case "场景2 01:00主槽到点check→RUN(0)"  "$TMP/s_today"     "$TMP/l2" check "01:00"
    run_case "场景3 force手动→RUN(0)"           "$TMP/s_today"     "$TMP/l3" force "03:00"
    printf 'testfresh' > "$TMP/l4"
    run_case "场景4 并发锁新鲜→SKIP(11)"        "$TMP/s_today"     "$TMP/l4" check "01:00"
    run_case "场景5 03:00补偿当日已闭环→SKIP(10)" "$TMP/s_today"   "$TMP/l5" check "03:00"
    run_case "场景6 03:00补偿当日未闭环→RUN(0)"  "$TMP/s_yesterday" "$TMP/l6" check "03:00"
    run_case "场景7 03:00补偿但force→RUN(0)"    "$TMP/s_today"     "$TMP/l7" force "03:00"
    run_case "场景8 03:00补偿并发锁→SKIP(11)"   "$TMP/s_yesterday" "$TMP/l4" check "03:00"
    printf 'testfresh' > "$TMP/l9"
    out=$(VPIPE_GUARD_STATE="$TMP/s_yesterday" VPIPE_GUARD_LOCK="$TMP/l9" bash "$0" unlock 2>&1); rc=$?
    printf '%-38s %s  exit=%s\n' "场景9 失败兜底unlock不刷last_run" "$out" "$rc"
    run_case "场景10 unlock后03:00补偿→RUN(0)"  "$TMP/s_yesterday" "$TMP/l9" check "03:00"
    rm -rf "$TMP"
    ;;
  *)
    echo "用法: $0 {check|force|status|release|test} [参数]" >&2; exit 2 ;;
esac
