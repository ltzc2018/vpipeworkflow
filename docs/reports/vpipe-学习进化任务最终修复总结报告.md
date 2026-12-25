# vpipe 学习进化任务 · 最终修复总结报告

**生成时间**：2026-12-26 00:06（CST）
**当前基线**：最新已完成 **R102**（`last_run=2026-12-25 23:36`），本地 / GitHub 权威轮次均为 102
**本轮诉求**：01:00 下一轮必须跑 **R103**，按当前完成的最新轮次继续；03:00 同样口径；先修复、检查、测试、完善

---

## 一、结论先行

| 问题 | 结论 |
|---|---|
| 12-26 01:00 主槽 | ✅ 按权威已完成轮次 102 + 1 → **R103**（已用真实状态派生验证） |
| 12-26 03:00 补偿槽 | ✅ 同口径：01:00 已闭环 → `SKIP(10)` 不重复；01:00 未闭环 / 失败 unlock → 补跑 **R103** |
| 是否可能重跑旧轮次 | ✅ 已堵死（本地/远端取 max + 锁内固化 next_round + release 拒绝回退 + sync 禁止陈旧覆盖） |
| 调度唯一性 | ✅ launchd `com.vpipe.nightly` 唯一调度器；两条 WorkBuddy automation 保持 PAUSED |

---

## 二、本轮修复：轮次单调性加固（3 个脚本 + 2 份规范文档）

### 2.1 根因诊断

原链路存在三条可导致「重跑旧轮次 / 轮次漂移」的隐患：

1. **guard 只输出 R、不落锁**：`nightly_guard.sh decide()` 虽算出 `r = round+1` 并打印到 stdout，但锁文件只记 `mode/slot/slot_run`；`p39_headless_runner.sh` 第 96 行**独立再读本地 state +1**，两者无绑定，且完全不校验 GitHub 权威状态。本地 state 一旦重建/滞后（R101 就发生过漏写），下一轮会重复跑已完成轮次。
2. **release 无单调性保护**：`release <R>` 接受任意 R，可直接把 `round` 写小，覆盖高轮次。
3. **sync 可用本地陈旧 state 覆盖远端**：`nightly_sync.sh` 在 git pull 后直接 `cp` 本地 `.auto-round-state.json` 到仓库，若本地落后远端会把远端轮次打回。

### 2.2 已实施的修复

| # | 文件 | 改动 | 验证 |
|---|---|---|---|
| 1 | `scripts/nightly_guard.sh` | 新增 `auth_round()` = `max(本地 state.round, .vpipeworkflow-t/docs/reports/.auto-round-state.json.round)`；`decide()` 按 `auth_round+1` 算 R，并把 `next_round=<R>` 与 `auth_round` **固化进锁文件**；`status` 显示本地/远端/权威三值；支持 `VPIPE_GUARD_REPO_STATE` 隔离覆盖 | 16 场景隔离测试全通过 |
| 2 | `scripts/nightly_guard.sh` | `release <R>` 增加数字校验与单调性保护：`R < 权威已完成轮次` → **exit 3 拒绝回退**（不写 state、不删锁）；`R >= 权威` 才写回并删锁 | 场景 14/15/16 通过 |
| 3 | `scripts/p39_headless_runner.sh` | R 的唯一来源改为**从守卫锁内读 `next_round`**（缺失才回退按 `auth_round+1`），不再独立按本地 state 重算；启动日志显式打印本轮 R、权威已完成轮次、本地 round | 真实状态派生 `check 01:00` → `RUN R=103` |
| 4 | `scripts/nightly_sync.sh` | 新增 1.5 节「轮次单调性防线」：pull 后比较本地与远端 state，若 `本地 < 远端` 则以远端为准对齐本地并告警，禁止陈旧 state 覆盖远端 | 隔离仓库 2 用例通过 |
| 5 | `scripts/p39_sop_prompt.md` | 首行新增「轮次单调性铁律」：01:00 与 03:00 同口径，必须严格使用 `__ROUND__`（含 sync/release），禁止自行重算或回退；第 6 步 release 明确传 `__ROUND__`、回退会被 exit 3 拒绝 | 与 runner 注入逻辑一致 |
| 6 | `docs/reports/vpipe-夜间自动任务SOP.md` | 第 15 节新增第 4 条，固化权威轮次定义、锁内 `next_round`、release 单调性、03:00 按需规则与 16 场景测试；测试场景计数由 10 更新为 16 | 与脚本一致 |

---

## 三、规则四层一致性核查（01:00 / 03:00）

| 层 | 01:00 主槽 | 03:00 补偿槽 |
|---|---|---|
| **launchd plist** | `Hour=1, Minute=0`，`/bin/bash p39_headless_runner.sh --launchd-- check`，`RunAtLoad=false` | `Hour=3, Minute=0`，同命令 |
| **runner 槽位推断** | `date +%H=01` → `SLOT=01:00, MODE=check` | `date +%H=03` → `SLOT=03:00, MODE=check` |
| **guard 判定** | 只拒并发锁新鲜 → `SKIP(11)`；否则建锁、按 `auth_round+1` 得 **R103** → `RUN(0)` | 并发锁新鲜 → `SKIP(11)`；**当日已 release** → `SKIP(10)`（非失败、不建锁）；否则同样得 **R103** → `RUN(0)` |
| **SOP prompt** | `__ROUND__` 由锁内 `next_round` 注入，第 5 步 sync 与第 6 步 release 严格同 R | 同左 |
| **force / 手动** | 只拒并发锁，忽略当日已 release，保留人工补跑 | 同左 |

**P3-1 保持生效**：01:00 与 03:00 共用同一轮次推进算法，差别仅在 03:00 多一条「当日已闭环跳过」的按需触发条件。

---

## 四、测试与验证矩阵

### 4.1 守卫 16 场景（`nightly_guard.sh test`，隔离临时 state/lock，基准 R102 → 下一轮 R103）

| 场景 | 预期 | 实测 |
|---|---|---|
| 1 01:00 主槽当日已跑 | RUN R103 | ✅ exit 0，`next_round=103` |
| 2 01:00 主槽次日到点 | RUN R103 | ✅ exit 0 |
| 3 force 手动 | RUN R103 | ✅ exit 0 |
| 4 并发锁新鲜 | SKIP 11 | ✅ exit 11 |
| 5 03:00 当日已闭环 | SKIP 10 | ✅ exit 10 |
| 6 03:00 当日未闭环 | RUN R103 | ✅ exit 0 |
| 7 03:00 force 补跑 | RUN R103 | ✅ exit 0 |
| 8 03:00 并发锁 | SKIP 11 | ✅ exit 11 |
| 9 本地落后远端（101/102） | RUN R103 | ✅ exit 0，按 max=102+1 |
| 10 `next_round` 固化进锁 | 锁内含 `next_round=103 auth_round=102` | ✅ |
| 11 锁超过 90min TTL | RUN R103 | ✅ exit 0 |
| 12 失败兜底 unlock | 不刷 `last_run` | ✅ |
| 13 unlock 后 03:00 补偿 | RUN R103 | ✅ exit 0 |
| 14 release 拒绝回退 101<102 | exit 3、state 不变 | ✅ exit 3，state 仍 102 |
| 15 release 推进到 103 | state=103、锁删 | ✅ |
| 16 本地落后时 release 对齐 102 | state=102 | ✅ |

### 4.2 同步脚本单调性隔离测试（临时裸 origin + 临时仓库，不碰真实数据）

- **用例 A**：本地 R102 < 远端 R103 → 日志 `⚠️ 本地 state 落后远端，以远端为准对齐本地`，本地对齐为 103，远端保持 103 不回退。✅
- **用例 B**：本地 R104 >= 远端 R103 → `轮次单调性检查通过`，正常提交推送，远端 104。✅

### 4.3 真实状态派生测试（真实 state 副本 + 隔离锁）

| 条件 | 结果 |
|---|---|
| 12-26 01:00 主槽（权威 R102） | `RUN R=103`（auth=102 本地=102 远端=102）✅ |
| 12-26 03:00（01:00 尚未闭环） | `RUN R=103` ✅ |
| 模拟 01:00 已闭环 R103 后 03:00 | `SKIP\|ALREADY_CLOSED`，exit 10 ✅ |
| 模拟 01:00 失败 unlock 后 03:00 | `RUN R=103` ✅ |

真实锁未被测试触碰：`round=102 auth_round=102 closed_today=false (无锁)`。全部脚本 `bash -n` 通过。

---

## 五、完整修复脉络（R6 脱节 → R102 → 本轮加固）

1. **同步恢复（R101）**：定位权威仓库 `ltzc2018/vpipeworkflow`，重建 `.vpipeworkflow-t` text-only 稀疏常驻副本（排除 212 MB 媒体），恢复 vpipe-lab 9 份报告 + 5 个关键脚本，隔离残缺重建件至 `_backup-20261225/`，修复 `nightly_sync.sh` 错配到不存在的 `vpipe-lab.git` 且失败静默 `exit 0` 的问题；校准 state 100→101；两条 automation 回置 PAUSED，恢复 launchd 唯一调度。
2. **优化计划重整**：从「轮询快照」转向「证据闭环」——同步即事实、事件驱动检索、判据先于生成；执行序 P212 → P205 → P191③ → P43/P175/P174 → P172 → P213 → P198，P168/P211/P214 改为事件触发。
3. **P3 三项治理**：① 03:00 补偿槽按需触发（guard 双拒 + `unlock` 补强，10 场景）；② 静默槽知识降级（`silent_slot_check.sh`，同签名连续 ≥3 槽 exit 20，只记状态行不新开 K）；③ 判据固化到 `vpipe-model-prepare/references/judgment-criteria.md` 并修正 `autotune:false` 绝对表述，同时修复 `$LAB/skills` 缺失导致技能包 0 次空转的假闭环。
4. **R102 闭环**：上游打破 17 槽静默（`62358c9a→b1b27b5b`，100 文件，star 316，release 仍 v0.1.130），本机 build 130 零命中；K790–K796 落盘；K796 用零下载 Range header 对拍推翻 J2 两处前提，判据文件已追加 R102 修正块；校准 sync 先于 release 造成的远端 state 滞后（`fb38fb0`）。
5. **本轮（12-26 00:06）**：轮次单调性加固，彻底保证 01:00 / 03:00 均按「当前完成的最新轮次 +1」继续，下一轮为 R103。

---

## 六、当前状态与下一轮预期

- **权威轮次**：本地 `report/.auto-round-state.json` 与 GitHub `.vpipeworkflow-t/docs/reports/.auto-round-state.json` 均为 `{"round": 102, "last_run": "2026-12-25 23:36"}`；静默签名 `b1b27b5b|v0.1.130|316`（1 槽 NORMAL）。
- **调度**：launchd `com.vpipe.nightly` 双槽在册（01:00 / 03:00），`last exit code = 127` 为 12-25 重建前脚本缺失的历史残留；下一次点火 **2026-12-26 01:00**。
- **预期**：01:00 拉起 **R103** 并按 P1 顺序优先 K796 指定的 P212 runtime 二判（下载 1.56 GiB int8 件，多帧 `vae-encode→vae-decode` 实测 `fast_decoder` 指向）；03:00 因当日已闭环返回 exit 10 跳过。若 01:00 未闭环，03:00 按最新轮次 102+1 补跑 **R103**。
- **合规**：真人素材 0、`.mdb`/`__pycache__` 0、安装版与仓库技能包逐文件字节一致、`origin/main` 干净。
