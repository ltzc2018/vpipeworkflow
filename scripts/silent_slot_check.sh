#!/bin/bash
# silent_slot_check.sh — P3-2 静默槽知识降级判据（可执行、可测试）
#
# 背景：上游长期静默时，01:00 主槽每轮仍新开 K 条目、复述「HEAD 未变 / release 未变」，
#       挤占真正有判据的实验预算。相同 HEAD + release + star 连续 >=3 槽无变化 →
#       该轮降级为「只记状态行」，不新开 K 条目，预算转给 P1 判据实验。
#
# 用法：
#   bash scripts/silent_slot_check.sh <HEAD_SHA> <RELEASE_TAG> <STAR> [ROUND]
#   bash scripts/silent_slot_check.sh --status        # 只读查看，不修改
#   bash scripts/silent_slot_check.sh --reset         # 人工重置计数
#
# 输出：SIGNATURE=<head8|release|star> SILENT_SLOTS=<n> MODE=NORMAL|DEGRADED
# 退出码：0=NORMAL（首次/变化/连续 <3 槽）  20=DEGRADED（连续 >=3 槽）  2=用法错误
# 环境变量覆盖（测试用）：VPIPE_SILENT_STATE
set -uo pipefail

LAB="/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
STATE="${VPIPE_SILENT_STATE:-$LAB/report/.silent-signature.json}"
THRESHOLD=3

exec python3 - "$STATE" "$THRESHOLD" "$@" <<'PY'
import datetime, json, os, sys

state_path, threshold = sys.argv[1], int(sys.argv[2])
args = sys.argv[3:]
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
os.makedirs(os.path.dirname(state_path), exist_ok=True)

def load():
    try:
        with open(state_path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}

def show(d):
    print("SIGNATURE=%s SILENT_SLOTS=%s MODE=%s (first_seen=%s last_seen=%s last_round=%s)" % (
        d.get("signature", "-"), d.get("silent_slots", 0), d.get("mode", "NONE"),
        d.get("first_seen", "-"), d.get("last_seen", "-"), d.get("last_round", "-")))

if args == ["--status"]:
    show(load())
    sys.exit(0)
if args == ["--reset"]:
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump({"signature": "", "silent_slots": 0, "mode": "RESET", "last_seen": now}, f, ensure_ascii=False)
    print("RESET ok -> %s" % state_path)
    sys.exit(0)
if len(args) < 3:
    print("用法: silent_slot_check.sh <HEAD_SHA> <RELEASE_TAG> <STAR> [ROUND] | --status | --reset", file=sys.stderr)
    sys.exit(2)

head, release, star = args[0], args[1], args[2]
round_no = args[3] if len(args) > 3 else ""
sig = "%s|%s|%s" % (head[:8], release, star)
d = load()
if d.get("signature") == sig:
    n = int(d.get("silent_slots", 0)) + 1
    first_seen = d.get("first_seen", now)
else:
    n = 1
    first_seen = now
mode = "DEGRADED" if n >= threshold else "NORMAL"
out = {
    "signature": sig,
    "silent_slots": n,
    "threshold": threshold,
    "mode": mode,
    "first_seen": first_seen,
    "last_seen": now,
    "last_round": round_no,
}
with open(state_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("SIGNATURE=%s SILENT_SLOTS=%d MODE=%s" % (sig, n, mode))
sys.exit(20 if mode == "DEGRADED" else 0)
PY
