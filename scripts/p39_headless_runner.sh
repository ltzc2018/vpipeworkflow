#!/bin/bash
# ============================================================================
# P39 根治方案：launchd 独立调度执行器（绕开 WorkBuddy 会话层空壳问题）
#
# 背景：WorkBuddy automation 会话被主对话抢占 → 空壳（K139/K144）。
# 方案：launchd 到点直接拉起本脚本 → 调用 codebuddy -p 无头 CLI（独立进程，
#       不经过 WorkBuddy 会话层）→ 按 SOP 执行 vpipe 夜间知识同步闭环。
#
# 用法：
#   bash p39_headless_runner.sh <槽位> [check|force]
#     槽位: 01:00（2026-12-12 起唯一深度学习槽；旧 00:30/02:30/04:30/06:30 已收敛）
#     check: 守卫判定（并发锁保护）；force: 手动立即运行（忽略日期，仅拒并发）
#   由 launchd 调用时固定传 check；用户手动"立即运行"传 force。
#
# 退出码：0=成功闭环 / 11=并发中跳过 /
#         12=worker 疑似仍在跑（保留锁防双跑，90min TTL 自动过期）/ 其它=失败（锁已清理，不推进轮次）
# ★ 2026-12-29 用户指令：凌晨学习不得跳过。原「10=03:00 补偿槽当日已闭环跳过（P3-1）」
#   已随 nightly_guard.sh 日期去重废止而失效；此处保留分支仅作历史退出码容错。
# ============================================================================
set -u

LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
CB="/Applications/WorkBuddy.app/Contents/Resources/app.asar.unpacked/cli/bin/codebuddy"
# P149: 动态解析 node 版本（WorkBuddy 更新会删除旧版本目录，22.22.2-6 已于 2026-12-06 被 22.23.4-6 取代）
WB_NODE_VERSIONS="/Users/minichen/.workbuddy/binaries/node/versions"
if [ -f "$WB_NODE_VERSIONS/current" ]; then
  NODE_BIN="$WB_NODE_VERSIONS/$(cat "$WB_NODE_VERSIONS/current")/bin"
fi
if [ ! -x "$NODE_BIN/node" ]; then
  NODE_BIN="$(ls -d "$WB_NODE_VERSIONS"/*/bin 2>/dev/null | sort | tail -1)"
fi
MODEL="custom-local:deepseek-v4.1-flash"   # K146: -1017 别名上游无渠道(503)；去掉后缀才是 deeprouter 真实 ID（2026-11-24 实测可用）
MODEL_FALLBACK="hy4flash-free"             # P42: WorkBuddy Hy4 flash 免费档（credits x0，12月免费期），主模型 403 额度耗尽时自动切换
PROMPT_FILE="$LAB/scripts/p39_sop_prompt.md"
LOG_DIR="$LAB/logs"
# ★ 2026-12-17 修复「看门狗静默僵死」误杀根因：CLI trace 目录已迁移到
#   ~/.codebuddy/traces（12-05 后 ~/.workbuddy/traces 不再有新内容），
#   旧版只查 workbuddy → has_trace 恒空、trace_end 恒等不到。
#   CLI stdout 仅在退出时 flush，run log 增长也救不了长静默的工具活。
TRACE_ROOTS="$HOME/.codebuddy/traces $HOME/.workbuddy/traces"

ARG1="${1:-01:00}"
ARG2="${2:-check}"

# launchd 单一时段共用同一条命令，用 --launchd-- 占位；此处按当前小时推断槽位
if [ "$ARG1" = "--launchd--" ]; then
  HOUR=$(date '+%H')
  case "$HOUR" in
    01) SLOT="01:00" ;;   # 2026-12-12 起：深度学习主槽
    03) SLOT="03:00" ;;   # 2026-12-13 起：补偿槽（R79 实测 01:00 可能静默僵死）
    *)  SLOT="${HOUR}:00" ;;  # 手动 kickstart 等非计划内触发，仍记录实际小时
  esac
  MODE="check"
else
  SLOT="$ARG1"
  MODE="$ARG2"
fi
TS="$(date '+%Y%m%d-%H%M%S')"
RUN_LOG="$LOG_DIR/p39-run-${SLOT//:/}-${TS}.log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$RUN_LOG"; }

# 环境：codebuddy 是 node 脚本，需显式注入 node 路径（launchd 环境 PATH 极简）
export PATH="$NODE_BIN:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
# ★ 关键（K145）：本机 WorkBuddy 定制版 cli/dist 下只打包了 codebuddy-lite-wb.mjs，
#   没有 codebuddy-headless / codebuddy 两个 CJS bundle。-p 会触发 headless 分支，
#   逐级回退到缺失的 dist/codebuddy → MODULE_NOT_FOUND（实测 2026-11-24 00:50）。
#   必须显式强制 lite-wb bundle（其支持 -p/--model/--permission-mode/--session-id/--add-dir）。
export CODEBUDDY_FORCE_LITE_WB_BUNDLE=1

log "===== P39 无头执行启动 slot=$SLOT mode=$MODE ====="

cd "$LAB" || { log "FATAL: 无法进入 $LAB"; exit 1; }

# ---- 第 0 步：守卫判定（复用已测试的 nightly_guard.sh）----
# ★ 2026-12-29：01:00 主槽与 03:00 补偿槽到点必跑，守卫仅保留并发保护；
#   原「03:00 当日已闭环 → exit 10 跳过」分支已废止（见守卫文件头注释）。
log "守卫判定: bash scripts/nightly_guard.sh $MODE $SLOT"
bash scripts/nightly_guard.sh "$MODE" "$SLOT"
GUARD_EXIT=$?
log "守卫退出码=$GUARD_EXIT"
if [ "$GUARD_EXIT" -eq 11 ]; then
  log "并发锁未释放，本槽跳过（另一轮真在跑）"
  exit 11
fi
if [ "$GUARD_EXIT" -ne 0 ]; then
  log "守卫返回异常码 ${GUARD_EXIT}，放弃执行并清理"
  bash scripts/nightly_guard.sh unlock >/dev/null 2>&1   # 只删锁，不刷 last_run
  exit "$GUARD_EXIT"
fi

# ★ 2026-12-26 轮次单调性：R 唯一来源 = 守卫锁内的 next_round（本地/远端权威已完成轮次 +1）
#   禁止 runner 再独立按本地 state 重算，避免 state 滞后时重跑旧轮次
#   ★ 2026-12-26 19:36 修复：round_now() 必须在使用前定义（原定义在下方，导致启动日志报 command not found）
round_now() { python3 -c "import json;print(json.load(open('report/.auto-round-state.json'))['round'])" 2>/dev/null || echo 0; }
ROUND=$(sed -n 's/.*next_round=\([0-9][0-9]*\).*/\1/p' report/.auto-round.lock 2>/dev/null | head -1)
AUTH_ROUND=$(sed -n 's/.*auth_round=\([0-9][0-9]*\).*/\1/p' report/.auto-round.lock 2>/dev/null | head -1)
if [ -z "$ROUND" ]; then
  log "⚠️ 锁内缺少 next_round，回退按权威已完成轮次 +1 计算"
  AUTH_ROUND=$(bash scripts/nightly_guard.sh status | sed -n 's/.*auth_round=\([0-9][0-9]*\).*/\1/p' | head -1)
  ROUND=$(( ${AUTH_ROUND:-0} + 1 ))
fi
SESSION_ID="p39-${SLOT//:/}-${TS}"
log "获得运行权，本轮 R=$ROUND（权威已完成轮次=${AUTH_ROUND:-?}，本地=$(round_now)）session=$SESSION_ID"

# ---- 第 1 步：无头 CLI 执行 SOP（stdin 传 prompt，规避 lite 版参数解析 quirk）----
SED_SCRIPT="s/__ROUND__/${ROUND}/g; s/__SLOT__/${SLOT}/g; s/__TS__/$(date '+%Y-%m-%d %H:%M')/g"

# 执行一次无头 CLI（含 K147 看门狗）。参数 $1=session-id $2=model；结果写入全局 CLI_EXIT。
# ★ P41：抽成函数以便「cb_exit=0 假成功」时重试（每次用新 session-id，
#         否则看门狗会命中上一次的 trace_end 立即 kill）。
run_cli() {
  local sid="$1"
  local model="$2"
  log "启动无头 CLI: codebuddy -p model=$model session=$sid (attempt $ATTEMPT)"
  # ★ K147 看门狗：agent 在 trace 里 trace_end（成功或失败）后，CLI 进程有时不自行退出
  #   （实测 2026-11-24 01:24 agent 已 error，但 CLI 挂 ESTABLISHED 连接僵死到 01:38+，
  #    占锁阻塞后续槽）。每 20s 查本 session 的 trace 是否 trace_end，出现即 kill CLI。
  #   trace 与 session 可靠关联：trace 文件内含多处 session-id 字符串。
  # ★★ P43（2026-12-05）静默僵死检测：12-05 00:30 CLI 挂 ESTABLISHED 连接但 30min 内
  #   既无 trace、run log 也不增长（卡在模型 API 请求，无超时），trace_end 永远等不到。
  #   新增：启动后 STALL_LIMIT 秒内若「无 trace 且 run log 无增长」→ 判僵死 kill 重试，
  #   避免占锁到 90min TTL、导致整晚任务无人执行。
  local wpid=""
  local log_size_start=$(stat -f %z "$RUN_LOG" 2>/dev/null || echo 0)
  local STALL_TICKS=24      # 24*20s = 480s（8min）无任何进展即判僵死
  (
    local stagnant=0
    local last_size="$log_size_start"
    for i in $(seq 1 270); do   # 270*20s = 90min，与硬超时对齐
      sleep 20
      local dt sz
      dt=""
      for d in $TRACE_ROOTS; do
        [ -d "$d" ] || continue
        dt=$(grep -rl -- "$sid" "$d" 2>/dev/null \
          | while read -r tf; do grep -q '"type":"trace_end"' "$tf" 2>/dev/null && echo "$tf"; done \
          | head -1)
        [ -n "$dt" ] && break
      done
      if [ -n "$dt" ]; then
        echo "[watchdog $(date '+%H:%M:%S')] 检测到 agent trace_end，终止 CLI 进程" >> "$RUN_LOG"
        pkill -f "codebuddy -p.*$sid" 2>/dev/null
        exit 0
      fi
      # 进展判定：run log 增长 或 本 session 已在任一 trace 根产生 trace（agent 起来了）
      sz=$(stat -f %z "$RUN_LOG" 2>/dev/null || echo 0)
      local has_trace=""
      for d in $TRACE_ROOTS; do
        [ -d "$d" ] || continue
        has_trace=$(grep -rl -- "$sid" "$d" 2>/dev/null | head -1)
        [ -n "$has_trace" ] && break
      done
      if [ "$sz" -gt "$last_size" ] || [ -n "$has_trace" ]; then
        stagnant=0; last_size="$sz"
      else
        stagnant=$((stagnant + 1))
      fi
      if [ "$stagnant" -ge "$STALL_TICKS" ]; then
        echo "[watchdog $(date '+%H:%M:%S')] ★ 静默僵死：$((stagnant * 20))s 无 trace 且 run log 无增长，终止 CLI 触发重试" >> "$RUN_LOG"
        pkill -f "codebuddy -p.*$sid" 2>/dev/null
        exit 0
      fi
    done
  ) &
  wpid=$!
  sed "$SED_SCRIPT" "$PROMPT_FILE" | \
    /usr/bin/timeout 5400 "$CB" -p \
      --model "$model" \
      --permission-mode bypassPermissions \
      --session-id "$sid" \
      --add-dir "$LAB" >> "$RUN_LOG" 2>&1
  CLI_EXIT=$?
  if [ -n "$wpid" ]; then kill "$wpid" 2>/dev/null; wait "$wpid" 2>/dev/null; fi
  log "无头 CLI 退出码=$CLI_EXIT"
}

# ★ P42（2026-12-04）三点优化：
#   1) CLI 外壳退出 ≠ 异步 worker 完成：第 61 轮 worker 比外壳晚 13 分钟才收尾，
#      判定前先轮询闭环证据（round 推进 + 同步日志），最后一轮给长宽限。
#   2) 403 额度耗尽不再按「流中断」盲目重试：检测到即切换 Hy4 flash 免费模型。
#      （注：hy4 属内置云端模型，无头 CLI 首次使用需交互登录一次，否则报
#        "Authentication required"，日志会明确提示。）
#   3) 失败时若 worker 进程仍存活则保留并发锁（90min TTL 自然过期），避免下一槽双跑。
SYNC_LOG="$LOG_DIR/nightly-sync-r${ROUND}.log"

closed_loop_ok() { [ "$(round_now)" -ge "$ROUND" ] && [ -f "$SYNC_LOG" ]; }

# 等待异步 worker 完成闭环；$1=最长等待秒数
wait_closed_loop() {
  local deadline=$(( $(date +%s) + $1 ))
  while [ "$(date +%s)" -lt "$deadline" ]; do
    closed_loop_ok && return 0
    sleep "$GRACE_STEP"
  done
  closed_loop_ok
}

RETRY_WAIT=30
GRACE_STEP=30
GRACE_SHORT=120        # 每次 attempt 后的短宽限：外壳早退但 worker 快速收尾的情况
GRACE_FINAL=900        # 全部尝试失败后的长宽限：等待最后一个 worker 自然完成
ATTEMPT=0
SID="$SESSION_ID"
USE_MODEL="$MODEL"
RETRY_DONE=0
FALLBACK_DONE=0
while :; do
  ATTEMPT=$((ATTEMPT + 1))
  run_cli "$SID" "$USE_MODEL"

  # ---- 第 2 步：校验闭环产物（round 已推进 且 有本轮同步日志），带短宽限 ----
  if [ "$CLI_EXIT" -eq 0 ] && wait_closed_loop "$GRACE_SHORT"; then
    log "✅ 闭环成功: round $ROUND 已推进, 同步日志存在 (attempt $ATTEMPT, model=$USE_MODEL)"
    exit 0
  fi

  # ---- 403 额度耗尽 → 切免费模型重试一次（不占常规重试预算）----
  if [ "$USE_MODEL" = "$MODEL" ] && [ "$FALLBACK_DONE" -eq 0 ] \
     && grep -qE "403 .*(Insufficient user quota|Not enough quota)" "$RUN_LOG" 2>/dev/null; then
    FALLBACK_DONE=1
    log "⚠️ CodeBuddy 额度耗尽(403)，${RETRY_WAIT}s 后切换免费模型 $MODEL_FALLBACK 重试"
    sleep "$RETRY_WAIT"
    SID="${SESSION_ID}-hy4"
    USE_MODEL="$MODEL_FALLBACK"
    continue
  fi
  if [ "$USE_MODEL" = "$MODEL_FALLBACK" ] && grep -q "Authentication required" "$RUN_LOG" 2>/dev/null; then
    log "✗ 免费模型 $MODEL_FALLBACK 需 CLI 账号登录（无头模式报 Authentication required）。请在本机终端运行 codebuddy 并 /login 一次，之后夜间任务可自动使用"
  fi

  # ---- 假成功（流中断等）：cb_exit=0 但闭环未完成 → 同模型重试 1 次 ----
  if [ "$CLI_EXIT" -eq 0 ] && [ "$RETRY_DONE" -eq 0 ] && [ "$USE_MODEL" = "$MODEL" ]; then
    RETRY_DONE=1
    log "⚠️ attempt $ATTEMPT: cb_exit=0 但 round 未推进（疑似流中断假成功），${RETRY_WAIT}s 后重试 1 次"
    bash scripts/nightly_guard.sh unlock >/dev/null 2>&1   # 只删锁，不刷 last_run
    sleep "$RETRY_WAIT"
    SID="${SESSION_ID}-r${ATTEMPT}"   # 新 session-id，避免看门狗命中旧 trace_end
    bash scripts/nightly_guard.sh "$MODE" "$SLOT" >/dev/null 2>&1   # 重建并发锁供重试
    continue
  fi
  break
done

# ---- 最终长宽限：外壳都已退出，但最后一个 worker 可能仍在收尾 ----
if [ "$CLI_EXIT" -eq 0 ] && wait_closed_loop "$GRACE_FINAL"; then
  log "✅ 闭环成功（异步 worker 在 CLI 外壳退出后完成）: round $ROUND, model=$USE_MODEL"
  exit 0
fi

# ---- 失败兜底：worker 仍存活则保留锁，否则删锁但不推进轮次 ----
NEW_ROUND=$(round_now)
log "⚠️ 闭环未完整（共 $ATTEMPT 次, 末次 model=${USE_MODEL}）: cb_exit=$CLI_EXIT round=${NEW_ROUND}(期望$ROUND) sync_log=$([ -f "$SYNC_LOG" ] && echo 有 || echo 无)"
if pgrep -f "codebuddy -p.*$SESSION_ID" >/dev/null 2>&1; then
  log "检测到无头 worker 仍在运行，保留并发锁防止双跑（锁 90min 后自动过期），详细输出见 $RUN_LOG"
  exit 12
fi
bash scripts/nightly_guard.sh unlock >/dev/null 2>&1   # 只删锁，不刷 last_run ⇒ 03:00 补偿槽仍能按「当日未闭环」放行
log "已清理并发锁（未推进轮次，last_run 未修改），详细输出见 $RUN_LOG"
exit 1
