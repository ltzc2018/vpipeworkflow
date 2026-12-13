#!/bin/bash
# 重新注册 vpipe 夜间调度（launchd gui 域）
# 背景：2026-12-13 19:45，bootout 卸载旧配置成功，但 bootstrap 在 agent 沙箱内被拒
#       （exit 5: Input/output error，连最小 /bin/echo plist 也同样失败 ⇒ 沙箱禁止写 launchd 域）。
# 用法：在「本机真实终端」（Terminal.app / iTerm）里执行：
#       bash ~/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/scripts/reload_launchd.sh
set -u
PLIST="$HOME/Library/LaunchAgents/com.vpipe.nightly.plist"
LABEL="com.vpipe.nightly"
UID_N="$(id -u)"

echo "== 1. plist 校验 =="
plutil -lint "$PLIST" || exit 1

echo "== 2. 卸载旧实例（不存在也可忽略）=="
launchctl bootout "gui/$UID_N/$LABEL" 2>/dev/null
sleep 1

echo "== 3. 注册 =="
launchctl bootstrap "gui/$UID_N" "$PLIST" || {
  echo "❌ bootstrap 失败。若在 agent 里跑，请换本机 Terminal 重试。"
  exit 1
}
launchctl enable "gui/$UID_N/$LABEL"

echo "== 4. 验证 =="
launchctl print "gui/$UID_N/$LABEL" | grep -E "state =|Hour|Minute|next|run interval" | head -12
echo
echo "✅ 应看到两个 StartCalendarInterval（01:00 主槽 / 03:00 补偿槽），state = not running（等点火）。"
echo
echo "== 5. 立即冒烟（可选，会真的跑一轮，占轮次编号）=="
echo "   bash ~/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/scripts/p39_headless_runner.sh 01:00 check"
