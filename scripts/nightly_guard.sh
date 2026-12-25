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
# ★★★ 2026-12-26 轮次单调性加固（用户要求：01:00 / 03:00 均按「当前完成的最新轮次 +1」继续）
#   1) 权威轮次 = max(本地 state, GitHub 常驻副本 state)，防任一侧滞后导致重跑旧轮次；
#   2) guard 把算好的 next_round 写入锁文件，runner 从锁读取（同一 R，杜绝二次重算漂移）；
#   3) release 拒绝 R < 权威轮次的回退写回（exit 3），并允许本地落后时对齐推进。
#
# 退出码：0=RUN  10=补偿槽当日已闭环SKIP  11=并发中SKIP  3=release回退被拒  2=用法错误
# 环境变量覆盖（测试用）：VPIPE_GUARD_STATE / VPIPE_GUARD_LOCK / VPIPE_SLOT / VPIPE_GUARD_REPO_STATE
set -uo pipefail

LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
REPO="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/.vpipeworkflow-t"
STATE="${VPIPE_GUARD_STATE:-$LAB/report/.auto-round-state.json}"
REPO_STATE="${VPIPE_GUARD_REPO_STATE:-$REPO/docs/reports/.auto-round-state.json}"
LOCK="${VPIPE_GUARD_LOCK:-$LAB/report/.auto-round.lock}"
TODAY=$(date '+%Y-%m-%d')
NOW=$(date '+%Y-%m-%d %H:%M')
MODE="${1:-check}"
SLOT="${2:-${VPIPE_SLOT:-}}"
LOCK_TTL=5400   # 90 分钟（与 SOP 硬超时一致）

jget() { python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d.get(sys.argv[2]) or '')" "$1" "$2" 2>/dev/null; }
last_run_date() { jget "$1" last_run | cut -c1-10; }
round_now() { r=$(jget "$1" round); if [ -n "$r" ]; then echo "$r"; else echo 0; fi; }
auth_round() { lr=$(round_now "$STATE"); rr=$(round_now "$REPO_STATE"); if [ "$rr" -gt "$lr" ]; then echo "$rr"; else echo "$lr"; fi; }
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
  # ★ 轮次严格按「本地与远端权威已完成轮次的较大值 +1」推进；把 next_round 固化进锁供 runner 读取
  local cur r
  cur=$(auth_round)
  r=$(( cur + 1 ))
  printf 'mode=%s slot=%s slot_run=%s next_round=%s auth_round=%s\n' \
    "$MODE" "${SLOT:-main}" "$NOW" "$r" "$cur" > "$LOCK"
  echo "RUN||下一轮 R=${r}（权威round=${cur} 本地=$(round_now "$STATE") 远端=$(round_now "$REPO_STATE")，锁已建立）"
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
    echo "REPO_STATE=$REPO_STATE 远端round=$(round_now "$REPO_STATE")"
    echo "round=$(round_now "$STATE")  auth_round=$(auth_round)  last_run_date=$(last_run_date "$STATE")  closed_today=$(closed_today && echo true || echo false)"
    echo "LOCK=$LOCK"
    if [ -f "$LOCK" ]; then
      echo "锁内容: $(cat "$LOCK")  mtime=$(stat -f '%Sm' -t '%Y-%m-%d %H:%M:%S' "$LOCK")"
    else
      echo "(无锁)"
    fi
    ;;
  release)
    R="${2:-}"; STAMP="${3:-$NOW}"
    if [[ ! "$R" =~ ^[0-9]+$ ]]; then echo "用法: release <round> [\"stamp\"]" >&2; exit 2; fi
    CUR=$(auth_round)
    if [ "$R" -lt "$CUR" ]; then
      echo "❌ 拒绝轮次回退：请求 release R=${R} < 权威已完成轮次 ${CUR}（本地=$(round_now "$STATE")，远端=$(round_now "$REPO_STATE")）" >&2
      exit 3
    fi
    mkdir -p "$(dirname "$STATE")"
    printf '{"round": %s, "last_run": "%s"}\n' "$R" "$STAMP" > "$STATE"
    rm -f "$LOCK"
    echo "RELEASED round=$R last_run=$STAMP (锁已删，权威round=$CUR)"
    ;;
  unlock)
    rm -f "$LOCK"
    echo "UNLOCKED（仅删锁，state/last_run 未修改）"
    ;;
  test)
    TMP=$(mktemp -d /tmp/vpipe-guard-test.XXXXXX)
    printf '{"round": 102, "last_run": "%s 01:00"}\n' "$TODAY" > "$TMP/s_today102"
    printf '{"round": 101, "last_run": "2026-12-24 03:00"}\n' > "$TMP/s_yest101"
    printf '{"round": 102, "last_run": "%s 01:00"}\n' "$TODAY" > "$TMP/s_remote102"
    printf '{"round": 101, "last_run": "2026-12-24 03:00"}\n' > "$TMP/s_remote101"
    echo "===== P3-1 + 轮次单调性守卫测试（隔离，不碰真实 state/lock） ====="
    echo "      基准：已完成 R102 ⇒ 下一轮必须 R103；本地/远端取 max；01:00 与 03:00 同口径"
    # ★ 必须用子进程调用脚本自身：给 shell 函数前置 VAR=x 不会覆盖函数内已固定的全局 $LOCK
    run_case() {
      local desc="$1" st="$2" rs="$3" lk="$4" m="$5" slot="$6" out rc
      out=$(VPIPE_GUARD_STATE="$st" VPIPE_GUARD_REPO_STATE="$rs" VPIPE_GUARD_LOCK="$lk" VPIPE_SLOT="$slot" bash "$0" "$m" "$slot" 2>&1); rc=$?
      printf '%-40s %s  exit=%s\n' "$desc" "$out" "$rc"
    }
    run_case "场景1 01:00主槽当日已跑→RUN R103"   "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l1" check "01:00"
    run_case "场景2 01:00主槽次日到点→RUN R103"   "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l2" check "01:00"
    run_case "场景3 force手动→RUN R103"          "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l3" force "03:00"
    printf 'testfresh' > "$TMP/l4"
    run_case "场景4 并发锁新鲜→SKIP(11)"         "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l4" check "01:00"
    run_case "场景5 03:00当日已闭环→SKIP(10)"    "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l5" check "03:00"
    run_case "场景6 03:00当日未闭环→RUN R103"    "$TMP/s_yest101"  "$TMP/s_remote102" "$TMP/l6" check "03:00"
    run_case "场景7 03:00但force→RUN R103"       "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l7" force "03:00"
    run_case "场景8 03:00并发锁→SKIP(11)"        "$TMP/s_yest101"  "$TMP/s_remote102" "$TMP/l4" check "03:00"
    run_case "场景9 本地落后远端(101/102)→R103"  "$TMP/s_yest101"  "$TMP/s_remote102" "$TMP/l9" check "01:00"
    printf '%-40s 锁内容=%s\n' "场景10 next_round 固化进锁" "$(tr '\n' ' ' < "$TMP/l9")"
    touch -t $(date -v-2H '+%Y%m%d%H%M') "$TMP/l_ttl"
    run_case "场景11 锁超过90min TTL→RUN R103"   "$TMP/s_today102" "$TMP/s_remote102" "$TMP/l_ttl" check "01:00"
    out=$(VPIPE_GUARD_STATE="$TMP/s_yest101" VPIPE_GUARD_REPO_STATE="$TMP/s_remote102" VPIPE_GUARD_LOCK="$TMP/l4" bash "$0" unlock 2>&1); rc=$?
    printf '%-40s %s  exit=%s\n' "场景12 失败兜底unlock不刷last_run" "$out" "$rc"
    run_case "场景13 unlock后03:00补偿→RUN R103" "$TMP/s_yest101"  "$TMP/s_remote102" "$TMP/l4" check "03:00"
    printf '{"round": 102, "last_run": "%s 01:00"}\n' "$TODAY" > "$TMP/s_rel"
    out=$(VPIPE_GUARD_STATE="$TMP/s_rel" VPIPE_GUARD_REPO_STATE="$TMP/s_remote102" VPIPE_GUARD_LOCK="$TMP/l_rel" bash "$0" release 101 "$NOW" 2>&1); rc=$?
    printf '%-40s %s  exit=%s  之后state=%s\n' "场景14 release拒绝回退101<102" "$out" "$rc" "$(cat "$TMP/s_rel")"
    out=$(VPIPE_GUARD_STATE="$TMP/s_rel" VPIPE_GUARD_REPO_STATE="$TMP/s_remote102" VPIPE_GUARD_LOCK="$TMP/l_rel" bash "$0" release 103 "$NOW" 2>&1); rc=$?
    printf '%-40s %s  exit=%s  之后state=%s\n' "场景15 release推进到103" "$out" "$rc" "$(cat "$TMP/s_rel")"
    printf '{"round": 101, "last_run": "2026-12-24 03:00"}\n' > "$TMP/s_align"
    out=$(VPIPE_GUARD_STATE="$TMP/s_align" VPIPE_GUARD_REPO_STATE="$TMP/s_remote102" VPIPE_GUARD_LOCK="$TMP/l_align" bash "$0" release 102 "$NOW" 2>&1); rc=$?
    printf '%-40s %s  exit=%s  之后state=%s\n' "场景16 本地落后时release对齐102" "$out" "$rc" "$(cat "$TMP/s_align")"
    rm -rf "$TMP"
    ;;
  *)
    echo "用法: $0 {check|force|status|release|test} [参数]" >&2; exit 2 ;;
esac
