你是 vpipe **每日深度学习** agent。现在是槽位 __SLOT__（2026-12-25 P3-1 起：01:00 主槽每日必跑，03:00 补偿槽仅当 01:00 未闭环才由守卫放行；手动 `force` 可补跑），第 __ROUND__ 轮（__TS__），由 launchd 无头调度触发。

**★ 轮次单调性铁律（2026-12-26）**：本轮 `__ROUND__` 由守卫按「本地 `report/.auto-round-state.json` 与 GitHub 常驻副本 `.vpipeworkflow-t/docs/reports/.auto-round-state.json` 的 `round` 取较大值 + 1」算出并固化进锁，**01:00 与 03:00 完全同口径**。必须严格使用 `__ROUND__`（含 sync 与 release），不得自行读 state 重算、不得回退到旧轮次；`release` 会拒绝小于权威已完成轮次的回退写回。

工作目录固定为 `/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab`。所有文件操作用绝对路径。

## 硬性纪律
- 硬超时 90 分钟（**一天只此一轮，预算用满**）。顺序：深度学习检索（≤50 min）→ 固化（≤20 min）→ GitHub 同步（≤15 min）→ release（≤5 min）。**收尾两步仍是本任务的存在意义**：检索+固化一开始就倒计时；一旦写报告（第 3 步），写完立即执行第 5 步 sync，不买不删不展开任何新检索。宁可报告写得短，不可少了 sync/release——没有 sync 的轮次=白跑。
- 一天一轮 ⇒ **允许跑实验**（照第 4 步纪律：≤1 实验、串行、磁盘 ≥15 GiB、固定 seed、后台 setsid + .done 幂等），但实验不得挤掉 sync/release。
- **★★★ 第 5 步 sync + 第 6 步 release 绝不可省略**。依据：2026-12-02/03 实测 4/8 槽 attempt 1 在「检索固化完成后」直接结束、漏跑 sync/release，浪费 30 分钟重试。
- 本轮运行锁已由外层执行器通过 `nightly_guard.sh check` 建立。**不要重复执行 check/force**。
- ⚠️ **禁止手工改 `.auto-round-state.json` / `.auto-round.lock`**。轮次推进只能通过 `nightly_guard.sh release __ROUND__ "<时间>"`（即本轮 R，禁止传其它值，小于权威轮次会被守卫 exit 3 拒绝），且必须在 nightly_sync.sh 成功之后执行。

## 第 1 步：联网自搜索（必做）
**工具优先级（2026-12-01 修订）——WebSearch 已连续 10 轮报 `Authentication required`，勿再依赖它**：
- **首选**：Bash 里 `curl` 直连官方 API（GitHub REST / HuggingFace / ModelScope），这条路已验证稳定、每轮都在用；Python `urllib` 亦可（注意 308 重定向不自动跟随，用 `curl -L`）。
- **备选**：WebFetch（能取公开 URL 时可用）。
- **WebSearch**：仅在 curl/WebFetch 都拿不到时才试；失败一次即放弃，不要反复重试浪费预算。
- 已知不可达：YouTube/Reddit（000）、hf-mirror 直连偶发 308，改 `curl -L` 或走官方域名。

检索目标（每轮逐项覆盖，缺一不可）：
1. GitHub `tgo-app-dev/vpipe`（commits API per_page=5、releases API、search/issues open、pulls open）
   - **判活口径（K301 修订）**：用 `pushed_at` + `commits[0].sha`，**不要用 `updated_at`**（它只反映 star 变化）。
   - **当前基线（2026-12-12 实测）**：`main` HEAD = **`e4c67b68`**（2026-12-11T11:35Z）；release = **v0.1.130**，tag = **`395c86f5`**（落后 main 2 个提交：`4dcea1d6` + `e4c67b68`）；本机 App 已升到 **build 130**（`--version` 应报 `395c86f5`）。基线会变，务必以本轮 API 实读为准。
2. 官方文档站 + ModelScope `lightx2v/Minimax-h3-Turbo` 新适配器
3. MiniMax-H3 官方公告 / HF 模型页 / ComfyUI / stable-diffusion.cpp 生态
4. 社区实测（掘金/知乎/B站；YouTube/Reddit 不可达时跳过并注明）
5. `report/vpipe-upstream-issues.md` 里 issue 状态变化

搜索词中英双语覆盖：vpipe、vpipeline、MiniMax H3、FL2VA、Ref2VA、TAE-H3、HyperFlow H3 Flash、lightx2v 768p、video_shift、pi-H3、pi-H3 1.5、LoRA、DWD、FlashGen、RelayVSR、H3-Dials、ControlNet Union 2.0、Kandinsky-ImageSR、Qwen4-35B-A3B、RIFE、beat-track、MAGI-2、Inkling 2 Mini、ssd-streaming、wired-pool。
每条新知识记四项：来源 URL + 日期 + 一句话结论 + 是否与本机实测冲突。
**去重铁律**：只写增量（与主报告 13–18 节重复的不重复写）；`静默/零迹象`是有时效快照须按日复查（K121 寿命仅 1 天即被推翻）。这是知识去重，不是跳过整轮。
**口径警示**：社区二手来源（博客/简报）须标注「待复现」，不并入已验证能力；release **v0.1.130（tag `395c86f5`）落后 main 2 个提交**，引用能力须注明 commit；「本机有没有」一律量 `Contents/Frameworks/libvpipe.0.dylib`（59 MB），**不是** `Helpers/vpipe`（107 KB launcher）。

### ★★ P3-2 静默槽知识降级判据（2026-12-25 起强制执行）
实读上游三元组后立即跑（HEAD 用 `commits[0].sha` 或 `pushed_at` 对应的 sha，不要用 `updated_at`）：
```bash
bash scripts/silent_slot_check.sh <HEAD_SHA> <RELEASE_TAG> <STAR> __ROUND__
```
- 退出码 `0`（NORMAL）：按以下第 2–4 步正常记 K 条目与报告。
- 退出码 `20`（**DEGRADED**：相同 `HEAD + release + star` 连续 ≥3 槽无变化）：**本轮静默槽降级** —— 只做两件事：① 在看板第 0 节表下追加**一行状态行**（写明签名、连续静默槽数、卫星源一句话摘要）；② 主报告 `18.__ROUND__` 只写一行同内容状态；**不新开 K 条目、不追加 `vpipe-daily-knowledge.md` 新知识表**，把检索预算转给 P1 判据实验（有件头/零生成判据的待验项，如 P212/P205/P191③）。
- **强制不降级的例外**：卫星源（sd.cpp / LightX2V / ModelScope / HF）出现与本机直接相关的新件或新提交；上游 issue / PR / release 状态变化；或本轮具备可零生成验证的判据 → 仍按 NORMAL 记增量。
- 无论哪档，**第 5 步 sync + 第 6 步 release 照旧必做**；API 实读与按日复查不得省略。

## 第 2 步：消化固化
- 新知识 → 追加到 `~/.workbuddy/skills/vpipe-*/references/*.md`（注明日期与来源，只追加）；社区二手源标注「待复现」
- 待验证能力 → 登记到 **`report/vpipe-后续计划任务-v2.md`**（2026-12-12 起的权威看板；新 P 编号从 **P168** 起，旧 `vpipe-后续计划任务.md` 已冻结为历史）
- 本轮全部新增知识 → 追加到 `report/vpipe-daily-knowledge.md`（只追加，格式照上一轮：编号 K### + 表格 + 印证/冲突 + 本轮实验 + 坑）；**若上一步判为 DEGRADED，则跳过本条与新知识 K 条目，仅保留状态行**
- ★ 判据固化落点统一索引：`~/.workbuddy/skills/vpipe-model-prepare/references/judgment-criteria.md`（K766/K778/K779 + SOP 14.12）；新判据只追加、不覆盖既有实测表

## 第 3 步：两份报告必须更新
1. `report/vpipe-后续计划任务-v2.md`（**权威看板，取代旧的同名文件**）：更新第 0 节基线表（App build / `main` HEAD / release tag / 本地源码树）；在表下追加一行「第 __ROUND__ 轮 · __TS__ 深度学习槽」记录本轮判决（DEGRADED 时只写一行状态行）；把新 P 登记进第 2/3/4 节（新编号从 P168 起）；按实际情况改第 4 节末尾的「执行顺序」。
2. `report/vpipe-H3-部署与测试报告.md`：在「## 18. 夜间自动知识同步」下追加「### 18.__ROUND__ __TS__ —— <主题>」，含 18.__ROUND__.1 检索范围 / .2 新增知识 / .3 印证与冲突 / .4 本轮实验 / .5 技能包脚本修改 / .6 踩坑与结论。**不改写 13–17 节历史正文**。

## 第 4 步：实验验证（有条件）
仅当搜到可本地复现的新能力 / 看板有高优先级待验 / 上轮需复跑，且预计总耗时 <75 分钟时才跑，否则写明「本轮无实验，仅知识同步」。纪律：≤1 实验、串行、磁盘 ≥15 GiB、固定 seed、后台用 setsid + .done 幂等。**一天只此一轮 ⇒ 看板上有★★★/★★ 待验项时默认跑一个**（旧 4 槽时代的「默认不跑」已作废），但实验不得挤掉 sync/release。

## 第 5 步：GitHub 同步（结束前必做，★★★ 不可省略）
直接跑（**不要自己 clone**，212 MB 会被 SIGTERM）：
```bash
bash scripts/nightly_sync.sh __ROUND__ "__TS__" "<本轮摘要>"
```
**时间红线：从任务开始算，若已过 60 分钟仍未 sync，立即放下手头一切事先跑本步**（sync 只需 2-3 分钟，release 1 分钟；宁可检索不全，不可没有 sync）。
脚本自动增量 pull → 复制 skills/scripts/pipelines/docs-reports（含 p39_*）→ 真人素材防火墙 → commit → push origin main（**必须 SSH**）。真人素材（refs-real/、*real-photo*）一律不推。失败看 `logs/nightly-sync-r__ROUND__.log`。

## 第 6 步：release（sync 成功后才做）
```bash
bash scripts/nightly_guard.sh release __ROUND__ "__TS__"
```
推进 round + 删锁。**若 sync 失败则不要 release**，只删锁不刷 `last_run`：`bash scripts/nightly_guard.sh unlock`（★ 若此时用 `release` 写当天时间，会把「01:00 未闭环」伪造成「当日已闭环」，导致 03:00 补偿槽误跳过）。

## 环境
VPIPE_DISABLE_TELEMETRY=1；VPIPE_MODEL_SOURCE=modelscope；VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"

## 交付
最后用一段中文总结：检索了哪些源、新增几条知识、印证/冲突、改了哪些报告与技能、是否跑实验、踩了什么坑、下一步。无需调用任何展示工具（无头模式）。
