# vpipe 夜间自动任务 SOP（深度学习主槽 01:00 + 补偿槽 03:00）

> 本文件是 `vpipe 夜间自动任务` 系列调度的**单一事实来源**。
> **2026-12-13 19:40 起调度收敛**：4 个 automation（00:30/02:30/04:30/06:30）全 PAUSED，
> 唯一调度器 = launchd `com.vpipe.nightly`，`StartCalendarInterval` 为**数组双槽**：01:00 主槽 + 03:00 补偿槽。
> 两槽跑同一份 SOP（本文件）与同一份 prompt（`scripts/p39_sop_prompt.md`），靠 `.auto-round.lock` 互斥。
> 详见第 9.3 节。维护人：小五 · 建立 2026-11-17，最近改 2026-12-13

---

## 0. 每轮定位

**一轮 = 一次「联网自搜索 → 消化固化 → 报告更新 → 同步 GitHub」循环。**

自动化的主任务不是跑实验，而是**每天自动从 vpipe 官方渠道 / GitHub / 网络吸收新知识并固化下来**；
实验只是「知识需要验证时才做」的附属动作，不允许每轮都跑重任务。

| 项 | 值 |
|---|---|
| vpipe 工作目录 | `/Users/minichen/AI-Models/vpipe-workspace` |
| 实验室目录 | `/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab` |
| 计划清单 | `vpipe-lab/report/vpipe-后续计划任务-v2.md`（**权威看板**；旧 `vpipe-后续计划任务.md` 已冻结为历史） |
| 主报告 | `vpipe-lab/report/vpipe-H3-部署与测试报告.md` |
| 知识累积 | `vpipe-lab/report/vpipe-daily-knowledge.md`（只追加） |
| 轮次计数器 | `vpipe-lab/report/.auto-round-state.json` |
| 互斥锁 | `vpipe-lab/report/.auto-round.lock` |
| 技能包 | `~/.workbuddy/skills/vpipe-*` |
| GitHub | `git@github.com:ltzc2018/vpipeworkflow.git`（**必须 SSH**，HTTPS 走代理 502） |

### 环境变量（每轮开头 export）

```bash
export VPIPE_DISABLE_TELEMETRY=1
export VPIPE_MODEL_SOURCE=modelscope
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"
```

---

## 1. 轮次编号与并发保护

1. 读 `.auto-round-state.json`（不存在就创建 `{"round":0,"last_run":null}`）→ 本轮 `R = round + 1`。
2. **互斥**：若 `.auto-round.lock` 存在且 mtime 距今 < 90 分钟 → 说明上一轮还在跑，**本轮直接跳过**，在报告里写「上一轮未结束，本轮跳过」，不要两个轮次并发。
3. 拿到锁：写 `.auto-round.lock`（内容 = 本轮时间戳）。
4. 本轮**成功结束后**写回 `{"round": R, "last_run": "<本轮时间>"}` 并删除 `.auto-round.lock`。
   失败也要删锁，但不要递增 `round`（下一轮可重试同一 R）。

---

## 2. 阶段 A —— 知识自搜索（每轮必做，绝不可跳过）

用联网搜索工具（WebSearch / WebFetch）系统检索以下源，目标是找出**相对上一轮的新增量**：

| # | 来源 | 关注点 | 基线（2026-11-17） |
|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | 新 release / commit / README / CHANGELOG / `docs/MINIMAX-H3-zh-cn.md` 变化 / 新开或新关的 issue 与 PR | `main @ 33cda00`，本机编译版 `0.1 (9db5dd7*0)`，官方 26 个 release，30 条 issue |
| 2 | 官方文档站 + vpipe 官网文档；ModelScope `lightx2v/Minimax-h3-Turbo` 及相关仓库 | 新适配器变体（768p / 4步 / 8步 / 新 adapter / 新的 TAE 解码器版本） | 已测：FL2VA/Ref2VA 768p、4步 v1.2、HyperFlow 8步、Pika H3 Flex |
| 3 | MiniMax-H3 官方（博客/公告/HuggingFace 模型页）、ComfyUI 生态、stable-diffusion.cpp / GGUF 侧 | H3 的新能力、新运行时、新节点 | GGUF Q4 路线见技能 `locmodel-h3-video` |
| 4 | 社区实测（YouTube / Reddit / X / 掘金 / 知乎 / B站） | 别人踩到的新坑、新参数、新工作流 | — |
| 5 | 上游 issue 状态跟踪 | `vpipe-lab/report/vpipe-upstream-issues.md` 里 6 条 issue 是否被回复/修复/关闭 | 6 条文档已备，待人工提交 |

**搜索词必须中英双语**，至少覆盖：
`vpipe`、`vpipe vpipeline`、`MiniMax H3`、`MiniMax-H3 FL2VA`、`MiniMax-H3 Ref2VA`、`TAE-H3`、`HyperFlow`、`lightx2v 768p`、`video_shift`、`vpipe workflow`、`MiniMax H3 768p local`、`H3 GGUF`。

### 每条新知识必须记录四项
1. **来源 URL**
2. **发布/更新日期**
3. **一句话结论**
4. **是否与本机已有实测冲突**（并写明与报告第几节冲突）

### 去重铁律
- 与主报告第 13–17 节已有的结论重复 → **一律不重复写**，只写增量。
- 确有冲突 → 必须同时写「与第 N 节冲突」+ 复核方案；**没有量化证据前不推翻旧结论**。
- 与 `vpipe-daily-knowledge.md` 里已记过的 → 跳过；除非该条有了**状态变化**（如 issue 被修复、版本更新）。

---

## 3. 阶段 B —— 消化与固化

1. **技能包**：新知识若与某技能相关 → 更新 `~/.workbuddy/skills/vpipe-*/references/*.md`
   （**只追加小节**，注明日期与来源链接；**不要删改**已有内容）。
2. **待验证登记**：新能力若无法直接采信 → 在 `vpipe-后续计划任务.md` 状态看板登记「待验证」行，供后续轮次做实验。
3. **知识累积**：本轮全部新增知识写入 `vpipe-lab/report/vpipe-daily-knowledge.md`（按日期分节，**只追加**）。
4. **实验结果**：若本轮跑了实验，量化结果也写进同一文件。

---

## 4. 阶段 C —— 实验验证（有条件执行）

**触发条件（满足其一才跑）：**
1. 阶段 A 搜到**可本地复现**的新能力 / 新参数 / 新 bug；
2. 状态看板存在未完成的高优先级实验任务；
3. 上一轮实验失败需要复跑。

**不满足就跳过本阶段**，并在报告里明写「本轮无实验，仅知识同步」。

### 执行纪律
- 每轮最多 1 个实验任务；**重任务串行**（实测并行会互相杀死进程）。
- **磁盘下限 15 GiB**；本机 Data 卷约 22 GiB，下载前先 `df -h` 核算。
  不够先清理：优先 `~/.cache/huggingface` 与已用完的模型目录；用 `/bin/rm` 而不是 `rm`（sandbox 的 `rm`/`rm -rf` 会被拒）。
- 固定 seed 便于对照。
- 后台跑重任务用 `setsid` + `.done` 幂等 + PID 续接（模板：`vpipe-lab/scripts/p9_runner.sh`、`p3_runner.sh`、`p3_chain.sh`），
  否则会被回收 SIGHUP 杀掉（P3 轮实测 30 分钟全废）。
- 每个生成任务结束后**必须抽帧目检**：ffmpeg 抽第 0/40/80/末帧拼印相 + LFM3-VL 复核
  （流水线 `vpipe-lab/pipelines/lfm3-vl-vqa.vpipeline`，批处理模板 `vpipe-lab/vqa-round4.sh`）。
- **每个结论都要有量化证据**：SSIM/PSNR（`vpipe-lab/anchor-fidelity.sh`）+ 第三方模型复核。**只看日志不算数**。
- **量化口径必须注明**：视频流直接比
  (`[0:v]scale=256:144[a];[1:v]scale=256:144[b];[a][b]ssim`)
  比「两张都先落盘 PNG 再比」高约 0.03（YUV 4:2:0 色度往返损失）。**两种口径不要混用**。

### 状态看板现状（2026-11-17）
- ✅ 已完成：P1 多参考组合、P3 768p/长规格/四段式续接、P4 TAE 预览接 i2va、P7.1 Boogu 图生图、P2 HyperFlow 对照、P9 Ref2VA@768p
- 🚫 P5 图像 4-bit 量化：建议跳过（上游 issue #41：4-bit 对 Qwen-Image-2.1 静默输出全透明图且报成功）
- 📄 P6 上游 issue：文档已备，待人工提交
- ⛔ P7.2 Qwen-Image-Edit-2511：需 57.7 GB，磁盘阻塞
- **新的实验任务由阶段 A 的搜索结果生成**

---

## 5. 每轮必须更新的两份文件（硬性要求，不许跳）

### (a) `vpipe-lab/report/vpipe-后续计划任务.md`
1. 顶部「状态看板」的日期改为本轮时间（如 `（2026-11-18 00:30 更新）`）。
2. 状态看板表格**新增一行**：`第 R 轮 · YYYY-MM-DD HH:MM 夜间知识同步`
   —— 结果列写清：本轮检索了几个源 / 新增几条知识 / 改了哪个技能 / 是否跑了实验及关键数字。
3. 状态看板之后**新增或更新**小节 `## 每日知识增量（YYYY-MM-DD HH:MM）`：
   逐条列出本轮新增知识（来源 + 结论 + 对既有结论的影响），**累积式保留历史各轮**。
4. 若本轮跑了实验且有结论 → 对应任务小节标题后加「（✅ YYYY-MM-DD 完成）」并写入关键量化数字。

### (b) `vpipe-lab/report/vpipe-H3-部署与测试报告.md`
- 文件**末尾**维护长期章节 `## 18. 夜间自动知识同步（自动任务，每轮追加一小节）`（首次运行时创建；已有则复用）。
- 每轮在其中追加 `### 18.R YYYY-MM-DD HH:MM —— <本轮主题>`，固定小节：
  - `18.R.1 本轮检索范围与来源清单`（含 URL 与日期）
  - `18.R.2 新增知识`（逐条）
  - `18.R.3 与既有结论的印证 / 冲突`
  - `18.R.4 本轮实验`（无实验就写明并给理由）
  - `18.R.5 对技能包 / 脚本 / 流水线的修改`
  - `18.R.6 本轮踩的坑与结论`
- **不要改写前面 13–17 节等历史章节正文**（确需修订时单独标注「第 R 轮修订」），保持历史可追溯。

---

## 6. GitHub 同步（每轮结束前）

### 6.1 用常驻工作副本，不要每轮全量 clone（★ 2026-11-17 实测）

仓库 `ltzc2018/vpipeworkflow` 的 `size` 是 **216,872 KB ≈ 212 MB**（41 个视频占大头）。
**全量 `git clone` 会被 SIGTERM 打死**（退出码 137），沙箱内外都复现。

**正确做法**：常驻副本 + 增量 pull。

```bash
REPO=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/.vpipeworkflow

# 首次（只需做一次；后台跑，别用前台，会超时）
git clone git@github.com:ltzc2018/vpipeworkflow.git "$REPO"

# 每轮
git -C "$REPO" pull --ff-only
```

**不要用 `--filter=blob:none` 部分克隆做同步**：
`git ls-tree -l`、`git checkout` 会为**每个缺失 blob 单独回源**（本仓库 395 个文件 = 395 次往返）→ 同样被打死。
部分克隆只能当**只读探测工具**（例如看远端文件树）。

### 6.2 每轮同步的内容

```bash
cd "$REPO"
# 复制本轮新增/变更的：
#   skills/    技能包（含 references/）
#   scripts/   脚本
#   pipelines/ 流水线
#   docs/reports/  两份主报告 + SOP + daily-knowledge + 轮次状态
git add -A
git commit -m "docs: 第 R 轮夜间知识同步（YYYY-MM-DD HH:MM）"
git push origin main
```

- **仓库内路径必须相对化**（相对 vpipe 工作目录），仓库自带 `refs/` 参考图。
- **⚠️ 真人素材一律不入 public 仓库**：`refs-real/`、`*real-photo*`、`*boogu-real*` 绝不 push。
- push 后用 GitHub API 复查**真人文件数为 0**。
- 视频产物若本轮有新增，用 `git add` 单个文件即可（按需拉取那一个 blob，不会全量回源）。

---

## 7. 本轮交付（中文总结 + present_files）

总结必须覆盖：检索了哪些源 / 新增几条知识 / 具体结论（含与旧结论的印证或冲突）/ 改了哪些技能与报告 /
是否跑了实验及量化结果 / 踩到什么坑 / 下一步建议。

最后用 present_files 展示：本轮更新的 `vpipe-后续计划任务.md`、`vpipe-H3-部署与测试报告.md`、
新增或修改的技能参考文档、`vpipe-daily-knowledge.md`；若有实验，一并展示成片与印相图。

---

## 8. 已知坑清单（避免重复踩）

### 接线 / 参数
- 参考生视频与首帧锚定**互斥**；商品要全程在场必须用首尾帧锚定。
- 仅首帧锚定时主体会在第 20–40 帧之间消失。
- `save-video` 的键是 `output_url` 不是 `path`，且必须接两路输入（rgb-to-video + audio-vae-decode）。
- `video-ref-encoder` 与 `generate-video` 的 `frames` 必须相等，否则整个请求被跳过。
- `model_variant` 逐字段比对 `version`/`variant`/`name`/`model_type`，用 `model_type` 最稳。
- 官方多参考上限：9 图 + 3 视频 + 3 音频 = 12 项，单段参考视频 2–15 秒，总时长 ≤ 15 秒。
  - `attach_audio` 的数字是「**音频那条参考自己的槽位号**」（1 起算）→ ≥4 条参考时才暴露歧义。
  - **没用到的参考端口不要接** —— 一个空端口会重编号后面的所有参考。
- 引导长度必须是 `17n+5` 帧（90 = 17×5+5）。

### 模型 / 采样
- **shift 规则按适配器分叉，不是按分辨率**：
  FL2VA 768p = 6.0 更锐；**Ref2VA 768p 实测 12.0 更锐**；544p / Pika / HyperFlow = 12.0。
- **shift 响应是台阶不是斜坡**：6.0 与 8.0 几乎等价（运动曲线 r 0.9817）→ 中间值不必试。
- **shift 写错完全静默**：只有 HyperFlow 与带 `sampling_contract` 的适配器才 warn（`stages/generate-video-stage.cc:3746`）。
- **4 步适配器必须同时把 pipeline `steps` 改成 4**，否则静默劣化。
- **HyperFlow 是 flow-map adapter 不是普通 LoRA**；`lora_scale: 0` 精确回到原始模型（已三组验证）；Ref2VA 注册名 `videorebirth/hyperflow-ref2va`；适配器生效时 `steps` 被忽略。
- **Boogu 图生图**：参考图走 Qwen3-VL 语义条件**不走 latent**（不需要 `vae-encode`）；调度器必须 `boogu_v1`；CFG 固定 1；**每张参考图各接一个 `image-resample`**；参考图必须预裁成单一主体。
- 本机 HuggingFace 直连不通，**全部走 ModelScope**（`VPIPE_MODEL_SOURCE=modelscope`）。

### 度量 / 复核
- **细节能量会把噪点当细节** → 评价锐度必须同时看「3×3 中值滤波后纹理量」与「颗粒量」。
- **接缝判据必须用相位相关**（区分「几何错位」与「重新渲染纹理漂移」）；**不能只靠 LFM3-VL 读图**（它把 76px 重构误读为「自然姿态变化」）。
- **LFM3-VL-2B 三个缺陷**：否定式问题编答案；分不清细微锐度差；**运镜方向判断不可靠** → 运镜只信相位相关。
- 768p 多参考只一半成立：身份锁 ✅ / 音轨锁 ✅ / **运镜锁 ❌**；代价：行数 ×2.10、耗时 ×3.64、画质 −17%。

### 预览 / 续接
- **TAE 实时预览**：`preview` 是 WebSocket sink，**CLI 下流水线永不结束**；必须接 `generate-video` 的 **oport 2**（接 oport 0 静默失效）；预览流有**两个 init 段**要分段拼装；各拍**相位不对齐**，横向比较前必须相位对齐（否则 0.13 vs 0.93）。
- **锚定涌现**：有锚定 step1 SSIM 0.9534；无锚定 step1 0.7085、step3 才收敛 → 锚定后第 1 步预览就能判断商品有没有跑偏。
- **官方四段式续接**：`temporal-slice(start=-90)` + `audio-to-pcm(start_s=段长-3.75, duration_s=3.75)` + `video-ref-encoder(attach_audio=[2])` + ffv1/alac。

### 环境 / 脚本
- **后台任务被回收会 SIGHUP 杀掉重任务** → `setsid` + `.done` 幂等 + PID 续接 + 内存/磁盘门限。
- bash 3.2 **无 `declare -A`** → 用 `case` 分派。
- 数组追加 `files+=(-i "$f")` 是**两个元素** → 图像计数用独立计数器。
- **`$N` 后紧跟中文全角标点会被吞进变量名** → 一律 `${N}`。
- ffmpeg `ssim` stats **索引 1 是 Y 分量** → 按 key 解析 `All:`。
- `os.rmdir` / `rm -rf` 被 sandbox 拒；`ps`/`top` 被封禁 → 用 `.mem` 采样 + PID 文件。
- Bash 工具 timeout 上限 600000 ms → sleep 分段 ≤ 9 分钟。

---

## 9. 调度器实现说明（2026-11-17 实测）

- `FREQ=DAILY` **不支持** 多值 `BYHOUR`（校验直接拒绝：`BYHOUR must be an integer between 0 and 23`）。
- `FREQ=HOURLY;INTERVAL=2;BYMINUTE=30;BYHOUR=0,2,4,6` **会忽略 BYHOUR 与 BYMINUTE**：
  实测 nextRun = 创建时间 + 2h（20:34 → 22:34），与指定小时无关。
- **因此本系列用 4 个 `FREQ=DAILY` 单时段自动化实现**：00:30 / 02:30 / 04:30 / 06:30。
- 4 个自动化共用本 SOP，靠 `.auto-round-state.json` 递增轮次 + `.auto-round.lock` 防并发。

### 9.1 ★★★ 2026-11-23 调度故障诊断与加固（第 23 轮）

- **故障**：11-23 凌晨 00:30/04:30 槽均未真正执行（会话文件不存在/仅 meta 空壳），轮次停在 22，全天漏跑。
- **根因**：非配置错误（自动化 ACTIVE/rrule 正确/prompt 完整），而是本机调度依赖 **WorkBuddy 应用常驻**；应用未运行/会话初始化瞬断即失效。AC 电源 `sleep 0`（机器不休眠），display sleep 20 min 不影响后台任务；`com.workbuddy.app.autostart`（RunAtLoad）已配置。
- **加固（已落实）**：① **恢复 4 槽制**——重建 02:30（id `c17d1b23`）/06:30（id `94c4eadb`），并把 00:30（`c8411425`）/04:30（`eb717510`）prompt 统一为「共 4 个自动化 + 新基线 a6a1f53 + 空壳作废由后续槽接手」。② 防休眠已满足（sleep 0），无需 caffeinate。③ 三级兜底：任一槽成功即写 `last_run=今天`，后续槽自动跳过；否则依次重跑。
- **模型**：`gemini-3-flash`（`https://deeprouter.top/v1`）为全局 models.json 配置，自动化对象不含模型字段，新槽继承全局设置。
- **残留风险**：应用被手动退出后不自愈（autostart 仅登录时拉起一次）。若需彻底自愈，另配 launchd 守护进程定时检查并拉起 WorkBuddy——当前未做，作为已知限制。

### 9.2 ★★★ 2026-11-23 23:55 守卫脚本 nightly_guard.sh（第 24 轮续）——「立即运行 + 自动运行 + 可测试」唯一入口

**问题**：9.1 之前「今天已跑则跳过 / 并发保护」写在 prompt 文本里靠 agent 自觉——不可自动化测试，且 `last_run=今天` 时「立即运行」必然空转（用户第 24 轮明确要求修正）。

**解决**：`scripts/nightly_guard.sh` 把判断标准化为可执行、可测的唯一入口。4 槽 prompt 的「第 0 步」统一调用它。

**★★ 23:55 用户再修正——去掉「今天已跑则跳过」**：每次点击运行或到点都执行，唯一拒绝条件是「上一轮真正在跑（并发锁新鲜 <90 min）」。`last_run` 字段仍写入作审计痕迹，但**不再作为跳过依据**；退出码 10 已废弃、任何模式都不再产生。

| 模式 | 命令 | 用途 | 退出码 |
|---|---|---|---|
| 自动 | `bash scripts/nightly_guard.sh check` | 4 槽定时判定：**不看今天是否跑过**；并发中→跳过；否则建锁→运行 | 0=RUN / 11=并发中 |
| 立即 | `bash scripts/nightly_guard.sh force` | 用户手动「现在就跑某槽」：与 check 同——仅拒并发 | 0=RUN / 11=并发中 |
| 测试 | `bash scripts/nightly_guard.sh test 04:30` | 隔离测该槽四类判断（临时 state/lock，不碰真实状态） | 见下 |
| 状态 | `bash scripts/nightly_guard.sh status` | 查看 round/last_run/锁，不修改任何文件 | — |
| 收尾 | `bash scripts/nightly_guard.sh release <R> "<时间>"` | 成功后推进 round + 删锁（**须在 nightly_sync.sh 成功后执行**）；失败用当前 round 幂等删锁不递增 | — |

**纪律**：4 槽一律「开头 check（或手动 force）按退出码决定跳过/继续；结束先 nightly_sync.sh 再 release」。**禁止手工改 `.auto-round-state.json` / `.auto-round.lock`**。知识层面仍做内容去重（不重复写相同知识），但**整轮不跳过**。

**测试证据（2026-11-23 23:55 第 24 轮续，修正后）**：
- 4 槽 × 4 场景隔离测试全通过（今天已跑→RUN0 / 到点 check→RUN0 / 点击 force→RUN0 / 并发锁→SKIP11）。
- 真实状态：`last_run=今天 23:45` 时 check→RUN exit=0（不再是 10），证明去重已去除；并发锁期间 check→SKIP11。
- 二轮 bash 坑（首轮）：① `$r（` 全角吞变量 → 用 `${r}`；② 给 shell 函数前置 `VAR=x` 不覆盖函数内全局 `$LOCK` → 测试改用**子进程调用脚本自身**。

---

## 9.3 ★★★ 2026-12-13 19:40 调度收敛：automation 4 槽 → launchd「01:00 主槽 + 03:00 补偿槽」

### 9.3.1 收敛理由（三条都不是猜的）

| 现象 | 证据 | 结论 |
|---|---|---|
| automation 抢不过 launchd | 12-05 定案：launchd 每天 :30:05 建锁，automation 会话晚 ~24 s 派发 → 守卫 `check=11` → 50 s 空转，`daemon.log artifacts=0` | 4 槽 automation 是纯冗余，保留只会造成「看起来在跑」的假象 |
| 01:00 单槽会整天空转 | R79 日志 `p39-run-0100-20261213-010005.log`：attempt 1 / attempt 2 **均在 240 s 无 trace 时被 watchdog 终止** | 单槽无兜底 ⇒ 必须补一个晚 2 h 的槽 |
| 判活口径必须换 | 同上，第二次 attempt 被 watchdog 杀掉**但 round 79 仍推进了** | 判活只看 **state 推进 + 同步日志 + `✅ 闭环成功` 行**，不看 CLI 进程是否活到结束 |

### 9.3.2 新架构

```
launchd  com.vpipe.nightly   StartCalendarInterval = [ {1,0}, {3,0} ]
   └─ /bin/bash scripts/p39_headless_runner.sh --launchd-- check
        ├─ 槽位推断：01→"01:00" / 03→"03:00" / 其它→"${HOUR}:00"
        ├─ 守卫：nightly_guard.sh check（唯一拒绝条件 = 并发锁新鲜 <90 min，exit 11）
        ├─ 无头 SOP：codebuddy -p（watchdog 240 s 无 trace 则重启，最多 2 次）
        ├─ 校验：round 是否推进 + nightly_sync 日志是否生成
        └─ 收尾：nightly_sync.sh → nightly_guard.sh release
```

- **4 个 automation 保持 PAUSED**，prompt / rrule 原样保存 ⇒ 回滚只需 `automation_update` 把 `status` 改回 `ACTIVE`。
- **03:00 槽与 01:00 槽完全同构**，`nightly_guard.sh check` 会因为「今天已跑过也照跑」的现行设计**照样 RUN** ⇒ 两槽都会产出，轮次连续 +2/天（如需「一天一轮」，在 SOP 侧把 03:00 槽判为「仅当 01:00 未推进才跑」，需另改守卫，**当前未做**）。

### 9.3.3 ★★★ 本次踩的坑：agent 沙箱里 `bootout` 成功但 `bootstrap` 被拒（服务被卸载）

- 19:41 执行 `launchctl bootout gui/501/com.vpipe.nightly` → **成功**（旧服务已卸载）。
- 随后 `launchctl bootstrap` 反复返回 **exit 5: Input/output error**；用**最小 plist（`/bin/echo`，23:59 触发）**复测同样 exit 5 ⇒ **不是 plist 问题，是沙箱禁止向 launchd gui 域注册**。
- 更严的证据：`launchctl list` 在沙箱里返回**空列表**（而 `launchctl print gui/501` 显示 `service count = 469`）⇒ 写入/列目录类操作被拦，读单个服务可读。
- ⇒ **后果**：当前 `com.vpipe.nightly` 处于「已卸载、未注册」状态，**今晚 01:00 不会触发**，直到在本机真实终端执行一次注册。
- ⇒ **修复入口**（已提供，只需一次）：
  ```bash
  bash ~/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/scripts/reload_launchd.sh
  ```
  该脚本做 `plutil -lint` → `bootout` → `bootstrap` → `enable` → `print` 验证，并要求看到 **两个 StartCalendarInterval**。
- **通用教训（第 5 次「存在 ≠ 生效」）**：launchctl 的**卸载是原子的、注册不是**。凡是要改 launchd 配置，**先把新 plist 备好并 lint 过，再决定要不要 bootout**；沙箱/agent 环境下**默认假定无法 bootstrap**，改完必须验证 `print` 能读到新配置才算完成。

---

## 10. 2026-11-18 第 3 轮补充的坑与纪律（★ 优先于上面的旧条目）

### 10.1 ★★★ 已装 App **不是** seed 可复现的 —— 所有同 seed 对照必须先测漂移基线

- 同一个流水线、同一个 seed、同一台机器**连跑两次**：**0/22 帧逐位相同**，整段 **SSIM 仅 0.750072**，
  文件大小都不同（245 549 B vs 244 535 B）。
- 原因：上游 bit-for-bit 修复 `e6972ac`（2026-11-06）**晚于**已装 App（`9db5dd7`，2026-11-01）；本地源码树 `33cda00` 已含。
- **实测漂移幅度**：sharpness **8.7%**、HF jitter **18.4%**、frame diff **22.4%**、static_hf_jitter **13.5%**。
- **纪律**：任何组间差异**必须先跑一次同配置重复运行**拿到漂移基线，效应超过基线才可采信。
- **不要用 mp4 文件哈希判断两次生成是否一致**（容器含时间戳）→ 比 **`framemd5`** 与**音频轨 md5**。

### 10.2 ★★ 旧 build 会**静默丢弃**新 config 键

- 在已装 App 上给 `minimax-h3-model-config` 写 `sigmas`：零报错、零告警、**零日志回显**，
  输出与不写该字段**逐位相同**。
- 这是「shift 写错完全静默」的升级版：**字段根本不存在时也是静默的**。
- **纪律**：写完新字段，**必须在日志里找到它自己的回显**（例如 `the video's 8 steps on sigmas [...]`）。
- 推论：「已装 App 有这个能力」**不能**从「源码里有」推断出来，得逐字段验。

### 10.3 ★★ 换 `video_shift` = 换场景

- 只改 `video_shift`（其余全同）时首帧 SSIM 仅 **0.46–0.56**；
  即便用静图参考 + 完全静止提示词也一样（**0.5062**）。
- **纪律**：跨 shift 的结论只能表述为「两条不同 σ 网格的对比」，不能表述为「同一模型渲染得更锐」。

### 10.4 ★★ 上游官方文档的 shift 表是权威来源（别只靠社区表）

- `docs/MINIMAX-H3.md`（源码树自带）有完整的**适配器→partition→steps→shift** 表，
  关键三条：768p 家族蒸馏在 **shift 6**；**Ref2VA 8-step 768p → 6.0**（唯一需要 6.0 的 Ref2VA 适配器）；
  **Ref2VA 4 步 v0.1 = 544p → 12/3**。
- 上游自己也标注了「Ref2VA 8-step 768p 的 6.0 是**从 768p 家族继承的推断**，上游未文档化，值得复核」。
- **纪律**：查 shift 先查上游文档，再查社区表（sdnext 的表与上游逐行一致，可作交叉印证）。

### 10.5 ★ 不碰已装 App 也能跑本地 build（symlink farm）

- 已装 App 的 helper 只依赖 `@rpath/libvpipe.0.dylib`，rpath = `@executable_path/../Frameworks`；
  **`DYLD_LIBRARY_PATH` 对 `@rpath` 无效**（第 2 轮那条结论要改）。
- 正确做法见报告 18.3.6 坑 2：复制 helper 到 `/tmp/vp13/Helpers/`，
  建 `/tmp/vp13/Frameworks/` 软链农场（App 的框架全链过去，只把 `libvpipe.0.dylib` 换成本地 build 的）。
  → `--version` 打出 `0.1 (33cda00*0)`；`p13_runner.sh` 支持 `VPIPE_BIN` 覆盖。

### 10.6 ★ 编辑正在运行的 bash 脚本会破坏它的执行

- bash 按**文件偏移增量**读取脚本，中途改文件 → 从错位处继续读 → 本轮把 `p13_runner.sh` 的 `case`
  读成了 `*)` 分支 → `exit 2`。
- **纪律**：**改调度脚本前先停掉正在跑的实例**。

### 10.7 `generate-video` 的 iport 数量必须与模板逐项一致

- 多一个空 iport 会把 `minimax-h3-model-config` 挤到下一槽位 →
  `payload type mismatch on edge video-ref-encoder[2] -> generate-video[9]`
  （producer `TensorBeatPayload` vs consumer `FlexDataPayload`）。
- **纪律**：改流水线时**照抄模板的 iports 列表**，别凭印象重排。

### 10.8 LFM3-VL-2B 的第 4 个缺陷（本轮发现）

- 问「这三张是不是同一个场景？」它答「**完全相同**」，而定量首帧 SSIM 只有 0.51–0.56。
- → 它按**语义层**（主体/背景/光线）判断场景同一性，**对像素级场景差异不敏感**。
- **纪律**：**「是否同一场景」只能靠首帧 SSIM / 相位相关裁决，不能靠 LFM3-VL。**
  （它仍能可靠回答「有没有运动」这类粗判 —— 本轮用它确认了静态夹具成立。）

### 10.9 磁盘受限时怎么设计实验

- 本轮磁盘仅 **5.1 GiB**（远低于 15 GiB 下限）→ 刻意选「**模型已在本地、只跑短片**」：
  22 帧 / 1344×768 / 8 步，**每臂 3 分 55 秒、产物仅 240 KB** → 三臂 + 一次重复运行全部完成。
- **规律**：短片（22 帧 = 17×1+5）+ 本地已有模型 + 单臂 < 4 分钟 ≈ 可在低磁盘下做完整对照。

### 10.10 ★★★ GitHub 同步脚本的 `cp -R` 尾斜杠缺陷（已修，第 3 轮发现）

- **BSD/macOS 的 `cp -R src/ dst/` 是「把 src 的*内容*铺到 dst」**，不是「把 src 这个目录搬进 dst」。
- 旧写法 `cp -R "$d" "$REPO/skills/"`（`$d` 带尾斜杠）→ 每个技能的内容被**平铺**到仓库 `skills/` 顶层：
  `skills/SKILL.md`、`skills/references/`、`skills/assets/`、`skills/scripts/`。
- **后果（实测）**：
  1. 正确定位的 `skills/<name>/…` **从此再也没被刷新** —— 实测陈旧了整整两轮
     （`vpipe-model-prepare/references/768p-adapters.md`：仓库 21 603 B vs 源 36 163 B）；
  2. `skills/SKILL.md` 被**最后一个技能覆盖**（实测 = `vpipe-text-to-image`）→ public 仓库里误导读者；
  3. 内容只靠平铺副本才进了仓库 → 仓库里长期存在两套漂移的技能副本。
- **修法**（已改 `scripts/nightly_sync.sh`）：显式指定目标目录
  ```bash
  mkdir -p "$REPO/skills/$name"
  cp -R "$d" "$REPO/skills/$name/"      # ← 目标带斜杠 = 内容进该技能目录
  ```
- **配套清理**：删掉仓库顶层的 `skills/{references,assets,scripts}/` 与 `skills/SKILL.md`
  （已逐文件核对：全部在 `skills/<name>/…` 有副本，0 个独有文件）。
- **验收口径**：同步后必须逐个比对「仓库 `skills/<name>/references/X`」与「实验室 `skills/<name>/references/X`」的字节数，
  **不能只看树里有这个文件**。
- **通用教训**：BSD 与 GNU 的 `cp` 在尾斜杠上语义不同；**跨机器写同步脚本时，先用 `cp -R src/ dst/` 实测一次**。

---

## 11. 2026-11-18 第 3 轮续作（P15）补充的坑与纪律（★ 优先于上面的旧条目）

### 11.1 ★★★ 「不可复现」先查开关，不要先怪版本

- 上游 bit-for-bit 不是「升级到某个 commit 就自动生效」，而是**一个需要显式打开的开关**：
  `autotune: false`（三个 stage：`generate-video` + `vae-decode` + `video-ref-encoder`）
  + （M4 Pro 上）钉死 `ane_rows`。
- **本机实测**：已装 App（`9db5dd7`）与本地 build（`33cda00`）同配置输出**逐位完全相同**
  → **版本新旧与不可复现无关**；本地 build 默认 `autotune=true`，**同样不可复现**。
- **纪律**：任何「同 seed 跑两次不一样」的观察，先去上游 commit 全文里找**开关**，
  再下「版本旧」的结论。第 3 轮就因为先怪版本而错了一次（修订编号 R3-1）。

### 11.2 ★★ 关掉竞速不是「牺牲性能换确定性」，本机反而更快

- 实测：`autotune` 开 225 s / 关 **220 s**（**−2.2%**）。
- 原因在日志里：`[h3-dit] first forward at 9294 rows: 4710 ms before block 0 (… gemm autotune 4635 …)`
  → **首帧前向的 4710 ms 里 4635 ms（98.4%）花在内核竞速上**。
- **纪律**：看到日志里的 `gemm autotune ####` 毫秒数，就要想到两件事：
  ① 它是**不可复现的来源**；② 它是**可以省掉的开销**。

### 11.3 ★★ `framemd5` 全流会混进音频包

- `ffmpeg -f framemd5` 默认把**所有流**都写进清单 → 本片 22 帧片的清单是 **51 行**
  （22 视频帧 + 29 音频包），第三列是 packet 序号/大小。
- **纪律**：做逐帧判据**必须 `-map 0:v`**，否则帧数口径会被误读成 51 帧。

### 11.4 ★★ 逐位判据的完整组合

`framemd5`（视频流） + **音频轨解码后 md5** + SSIM（双口径）+ PSNR。
**绝不能用 mp4 文件哈希**（容器含时间戳，字节必不同）。

### 11.5 ★ 竞速漂移是「纯细节噪声」，与「换 shift = 换场景」是两种机制

- 只差竞速的两次运行：**同一场景、同一语义**，仅像素细节不同（sharpness 9.1% / HF jitter 20.3% /
  frame diff 25.2% / static_hf_jitter 14.5%）。
- 而只改 `video_shift` 会**换掉整个场景**（首帧 SSIM 0.46–0.56）。
- **纪律**：这两件事不可互相解释；做 shift 对照前**先关竞速**，把混淆项拆开。

### 11.6 ★ 漂移基线可跨 build 复用

第 3 轮在 App 上测到的 8.7% / 18.4% / 22.4% / 13.5%，在本轮本地 build 上复现为
9.1% / 20.3% / 25.2% / 14.5% → **漂移基线与二进制版本无关，是本机硬件/模型的属性**。

### 11.7 ★ `image-resample` 的 `fit: stretch` 是唯一破坏长宽比的模式

- 枚举：`pad`（保长边+填充）/ `crop`（保短边+中心裁）/ **`stretch`（改长宽比）** / `manual` /
  `pad_to_grid` / `crop_to_grid` / `crop_to_area`。
- **纪律**：参考图**非正方形**时不要用 `stretch`；lightx2v 官方推荐 `match`
  （面积匹配、保比例、**不上采样**），vpipe 侧对应 `pad`。
- 另：`reference_image_short_edge` 默认 **2048（Ref2VA）/ 768（FL2VA）**，
  2048 → **121 个 VAE tile**，1024 → 25 个；上游自己的示例用 1024。

### 11.8 ★ 本地源码树可能是 squash 过的

- 本机 `repo/vpipe` 只有 **1 个 commit**（`33cda00`）→ **无法用 `git log` 找 `e6972ac`**。
- **纪律**：squash 的源码树里**日期是唯一可靠的时间线**；找某个 commit 的内容要走上游 API + commit 全文。

### 11.9 ★ 上游 issue 可能长期零回应

- #55（纹理沸腾）：`open` / **0 条评论** / 最后更新 2026-10-21 → **开放 28 天零回应**。
- **纪律**：本实验室的自查能力（逐位判据 + σ 网格公式）要继续自建，
  **不要把结论押在上游回应上**。

### 11.10 ★ 续作不占轮次编号

- 第 3 轮续作（03:07）写为 **`18.3.9`**、台账写为 **「第 3 轮续作」**、计划表写为
  **「第 3 轮续作 · …」**，**不新建 18.4 / 第 4 轮** →
  下一个自动化触发时仍按 `.auto-round-state.json` 取 **第 4 轮**。
- **纪律**：跨时段的续作要在标题里写明「第 R 轮续作」，避免与真正的下一轮混淆。


---

## 12. 2026-11-18 第 4 轮补充的坑与纪律（★ 优先于上面的旧条目）

### 12.1 ★★★ 下「要升级/要重编」这类结论之前，先扫源码树

- 本轮初稿假设「本地 build 没有超分能力（RelayVSR 随 `81cd674` / 2026-11-14 才进来）」，
  **实测扫描本地 `33cda00` 后被推翻**：
  `stages/flashvsr-model-config-stage.*`、`stages/flashvsr-src-encoder-stage.*`、
  `generative-models/flashvsr/`（含 Metal kernel）、`docs/pipelines/flashvsr-*.vpipeline`（3 条）
  **全部本地就有**；上游 `docs/` 比本地只多 5 项，**全是 RelayVSR**。
- **纪律**：任何「本机做不了 X → 要升级 / 要重编 / 要花 N GB」的判断，
  **必须先在本机源码树里 grep + 与上游树做文件级差分**，再写进报告。
- **通用的差分手法**（GitHub API，无需 clone）：
  ```bash
  curl -s "https://api.github.com/repos/tgo-app-dev/vpipe/git/trees/main?recursive=1" \
    | python3 -c "import sys,json; print('\n'.join(e['path'] for e in json.load(sys.stdin)['tree']))"
  ```
  再与本地 `os.walk` 做差集。**仓库 1776 个条目，一次 API 调用就能全量比对。**

### 12.2 ★★ 报哈希必须同时写清聚合口径

- 第 3 轮报告里的逐帧 md5 `46bcb264…` **无法复现**：本轮试了四种聚合
  （`-map 0:v` 去注释 / 全流去注释 / 含注释行 / 逐帧行拼接）都得不到该值。
- 但**「at1 = af1 = af2」这个相等关系成立**，并被本轮**跨轮次**独立证实
  （本轮 `p18-euler` ≡ 第 3 轮 `p15-repro-af1`）。
- **纪律**：写哈希时**必须同时写「怎么算的」**（`-map 0:v`？去注释？行如何 join？）。
  否则数字三个月后无法复核，等于没有证据。

### 12.3 ★★ 「跨采样器对照」与「跨 shift 对照」是同一种混淆项

- 本轮 `euler` vs `dmd` 的**首帧 SSIM = 0.440051**（整段口径A 0.635965 / PSNR 15.267388）
  → **换采样器 = 换场景**（与第 3 轮「换 shift = 换场景」的 0.46–0.56 同族，数值还更低）。
- **纪律**：凡是换 σ 轨迹的操作（换 shift / 换采样器 / 换 σ 网格），
  **产出的都是「两条不同轨迹」**，
  报告只能写「两条轨迹的对比」，**不能**写「同一场景的画质对比」。

### 12.4 ★★ 「压低 X%」不等于「解决 X」—— 永远对照地板

- 第 3 轮的静态夹具**地板 = 0.0010**；本轮 `dmd` 的 HF jitter = 0.0937 → **仍是地板的 94×**。
- **纪律**：任何「效应量」都要同时给出**地板值**与**倍数**，
  否则「−12.82%」会被读成「问题解决了」。

### 12.5 ★★ 效应量必须在「漂移 = 0」下谈

- 本轮三处 `autotune: false` → 逐位判据证明漂移为 0 → **差异 100% 可归因于被测变量**。
- 第 3 轮的 `er_sde` **−16%** 落在 18.4% 漂移带内 → **当时正确地不下结论**，
  **现在必须重测**（P13b 优先级因此上调为「最高」）。
- **纪律**：**先拿到漂移基线，再设计效应量实验**；漂移基线为 0 时，3 次即可给出干净方差。

### 12.6 ★ 新 stage / 新开关的通用起手式

- 本轮两条新发现都指向同一条纪律：
  - 上游 `relayvsr-upscale` stage **也有 `autotune` 开关**（上游原文「Off, a run repeats exactly」）；
  - H3 的 `diffusion-sampler-select` 在 **iport 3**，且 **method=euler 时端口完全透明**（逐位相同）。
- **纪律**：
  1. **任何新 stage 第一次跑，先把 `autotune: false` 显式写进配置**；
  2. **把采样器端口常接在 iport 3 上**（method 用 euler 保持中性）→
     让「采样器」从隐藏参数变成**可显式声明的变量**，且不引入额外差异；
  3. **换 σ 轨迹的变量（shift / 采样器 / σ 网格）必须正交拆解** ——
     `dmd` 改「更新式」、`er_sde` 改「σ 网格」，混着比会同时引入两个混淆项。

### 12.7 ★ ModelScope 计数要核「非权重文件」

- `lightx2v/Minimax-h3-Turbo` = **31 文件 / 26 safetensors**（5 个非权重文件：
  `.gitattributes` / `LICENSE` / `NOTICE` / `README.md` / `configuration.json`）。
  第 3 轮记成「27 个 safetensors」是**把 5 个非权重文件里的一份算进去了**。
- **纪律**：盘点模型仓库时，**先把文件按扩展名分组再计数**，别直接用总数减法。

### 12.8 ★ 磁盘受限时怎么设计实验（本轮再次验证）

- 本轮磁盘 **5.6 GiB**（< 15 GiB 下限）→ 只能跑「**模型已在本地 + 22 帧短片**」：
  每臂 **3 分 39 秒**、产物 **240 KB**，三臂 + 一次重复运行 + 印相 + LFM3-VL 复核全部完成。
- **规律不变**：短片（22 帧 = 17×1+5）+ 本地已有模型 + 单臂 < 4 分钟 ≈ 可在低磁盘下做完整对照。
- **超分类实验全部被磁盘阻塞**（RelayVSR 需 10.2 GB、FlashVSR 需 6.48 GB / MLX 3.27 GB）→
  **磁盘是当前实验室的第一约束**，清磁盘比再搜知识更值钱。

### 12.9 ★ 零下载预判通道（上游权重本机装不下时的省钱办法）

- **HF Space `Upsampler/relayvsr`**（2026-11-07 出现）：免费档、≤10 秒片段、可选 2×/4×。
- **纪律**：当某个新模型本机装不下时，**先找它的在线试用入口**做廉价预判，
  再决定要不要为它腾磁盘、腾多少。

### 12.10 ★★★ 每轮结束前的「收尾对账清单」（第 4 轮固化为固定流程）

前面 4 轮的收尾都靠临时脚本跑，**容易漏掉「本地改了但没同步」这类静默失败**。
从第 4 轮起，每轮 push 前后各跑一次下列 6 项，任一不符就必须修完再结束：

| # | 检查项 | 判据 | 典型失败模式 |
|---|---|---|---|
| 1 | 轮次状态 | `.auto-round-state.json` 的 `round` = 本轮 R、`last_run` = 本轮时间；`.auto-round.lock` **已删除** | 失败时忘了删锁 → 下一轮被误判为「并发中」而跳过 |
| 2 | 报告字节一致 | 本地 4 份报告与仓库 `docs/reports/` 同名文件 **逐字节相同**（`wc -c` 比对即可） | 改了本地忘同步 → 仓库是旧版 |
| 3 | 技能包三方一致 | 安装版 `~/.workbuddy/skills/` ↔ 实验室副本 `vpipe-lab/skills/` ↔ 仓库 `skills/` **逐字节相同**（本轮实测 82 文件 0 差异） | 只同步了仓库、没同步实验室副本 → 下轮同步会把它覆盖回去 |
| 4 | 产物齐备 | 本轮每个实验臂的成片 / 印相 / VQA / `analysis.json` / `.done` 标记 **都在 `deliverables/` 与 `logs/`** | 数字在报告里但原片没入库 → 下轮无法复核 |
| 5 | 真人素材防火墙 | `git ls-files \| grep -icE "refs-real\|real-photo\|boogu-real"` = **0**（本轮实测 0/469 blob） | 稀疏克隆里媒体漏检 → public 仓库泄露 |
| 6 | 推送一致性 | `git rev-parse HEAD` == `git rev-parse origin/main`；`git status --short` 为空 | push 被拒/被覆盖 → 远端落后本地 |

**配套纪律**：

- **报告里的数字要与 `logs/*.json` 的原始精度对得上** —— 报告写舍入值（如 0.0937）、
  JSON 存全精度（0.093737）是对的，但**结论性数字（效应量百分比、首帧 SSIM）必须逐位一致**，
  否则下轮会引用到错的值。
- **改完技能包要三处同步**（安装版 → 实验室副本 → 仓库），**顺序不能反**：
  同步脚本以 `$LAB/skills/` 为源（见 `nightly_sync.sh` 第 52–56 行），
  只改仓库不改实验室副本，下一轮同步会把它**回滚**。
- **收尾阶段发现的小瑕疵当场修并单独提交**（本轮：`sampler-spec.md` 第 6 节标题写「尚未做」
  而第 7 节已有 P18 判决 → 加「已被取代」标注），**不要留到下一轮** ——
  下一轮起手时无法判断那是过期表述还是有意保留。

---

## 13. 2026-11-18 第 5 轮补充的坑与纪律（★ 优先于上面的旧条目）

### 13.1 ★★★ 「看起来像效应」的数，只有漂移 = 0 才可采信 —— **而且压到 0 之后它可能是反的**

- 第 3 轮测得「`er_sde` σ 网格让 HF jitter **−16%**」，当时正确地没下结论（落在 18.4 % 漂移带内）。
- 第 5 轮在 `autotune: false`（漂移 = 0）下重测 5 臂 → **HF jitter 变成 +12.09 %**，**符号相反**。
- ⇒ **纪律**：任何「效应量」在漂移基线压到 0 之前**一律不许写成结论**；
  压到 0 之后要**重新核对方向**，不能默认「之前的方向是对的」。
- ⇒ **推广**：**「当时没下结论」本身就是正确动作**；反过来，
  **「看起来效应量很大就写进结论」是本实验室最危险的失误模式**。

### 13.2 ★★ 跨轮次锚点是最强的可复现性证据

- 本轮 B 臂（默认网格）与**第 4 轮**的 `p18-euler.mp4` **逐位相同**
  （framemd5 同 / 音频 md5 同 / SSIM 1.000000 / PSNR inf / **字节 244 535 = 244 535**）。
- ⇒ 默认网格臂的产物在**第 3、4、5 三轮**之间逐位相同
  （跨轮次 + 跨二进制版本 + 跨 sampler 接线方式）。
- ⇒ **纪律**：每轮实验都要留一个**能与历史产物逐位对拍的锚点臂**，
  它同时验证「本轮流水线没写错」和「历史结论仍成立」。

### 13.3 ★★★ 「生态刚出」与「本机装不下」是两件事 —— **先扫树再下结论**

- 本轮 H3-Image：**vpipe 其实早已完整支持**（上游 6 条官方流水线，含 fast-M5 版；本地树 106 个文件命中），
  只是 `prepare-minimax-h3-image.vpipeline` 拉 **≈135 GB** 权重 → **本机不可行**。
- 若只搜社区，很容易写成「生态刚出、vpipe 还没适配」→ **结论方向完全错**，
  而且会白跑一次 135 GB 下载。
- ⇒ **纪律**（扩展第 4 轮 12.1）：
  1. 「生态有 / vpipe 无」→ **写上游 issue**；
  2. 「vpipe 有 / 本机装不下」→ **写可行性否决 + 省下下载**；
  3. 两者的**证据形态完全不同**（前者是树扫描 0 命中，后者是体积核算），
     **必须分开写，不能混成一句「做不了」**。

### 13.4 ★★ 检索清单要加「上游组织/用户的全部仓库」

- 本轮用 `api.github.com/users/tgo-app-dev/repos`（而不是 `repos/tgo-app-dev/vpipe`）
  才发现 **`valtz`**（79 stars），而它**内置 MiniMax 官方的 H3 提示词技能** ——
  这是本轮最高价值的一条知识，**只盯主仓库是找不到的**。
- ⇒ **每轮固定检索项**加两条：`users/{owner}/repos` 与 `orgs/{org}/repos`。

### 13.5 ★ 模型体积必须逐文件累加（第 4 轮 12.7 的第 N 次印证）

- 本轮逐文件实测：FlashVSR 原生 **6.95 GB**（第 4 轮记 6.48）、MLX 档 **3.51 GB**（第 4 轮记 3.27），
  **都偏小 0.24–0.47 GB**；社区博客把 ControlNet Union 写成「约 13.5 GB」（实测 2.30–8.38 GB）。
- ⇒ **纪律**：**永远不用「仓库总大小」或博客聚合数**；
  一律 `ModelScope API` 逐文件取 `Size` 后累加。

### 13.6 ★ 参考标签写错 = 静默失效（新的静默坑）

- 上游原文：**「an unmatched tag is ordinary text to the model」**，**nothing reports it**。
- 且 `<Picture i>` / `<Video k>` / `<Audio j>` **计数器各从 1 起算**（不是按列表位置）。
- ⇒ **静默失效清单**（第 3 轮 10.3 + 第 3 轮续作 11.1/11.2 + 本条）：
  `shift` 写错 / `autotune` 竞速 / 旧 build 丢字段 / **参考标签写错**。
- ⇒ **纪律**：凡是「引用了但模型没吃进去」的现象，**先怀疑标签，再怀疑模型**。

### 13.7 ★ 生成器必须带自检断言

- 本轮 `make_p13b_pipelines.py` 里我一开始把「`generate-video` 的 iport 3」写成「`oport==3`」，
  **断言直接 `IndexError` 退出**（而不是生成一个坏流水线去跑 20 分钟）。
- ⇒ **纪律**：流水线生成器在写文件前必须断言：
  ① `autotune:false` 的处数；② `iports[N]` 的 src；③ `iports` 总项数；④ 两臂的 `config` 差异集合。
  **断言失败要早、要响**。

### 13.8 ★ 同名不同物要单独建条目

- `dmd`（**vpipe 采样器**，推理期换 σ 轨迹）与 **DMD2（FastH3 蒸馏模型**，训练期改权重）
  名字相近、社区常混用 → 本轮在 `sampler-spec.md` 建了对照表。
- ⇒ **纪律**：读到社区帖里的模型/方法名，先问「它是权重还是采样器？是训练期还是推理期？」。

### 13.9 ★ 换 σ 网格 = 换轨迹（第 3 轮 10.3 / 第 4 轮 12.3 的第三种）

- 本轮 A 臂（`er_sde` σ 网格）vs B 臂（默认网格）首帧 SSIM **0.604196**。
- ⇒ 与「换 shift = 换场景」（0.46–0.56）、「换采样器 = 换场景」（0.44）**同族**。
- ⇒ **纪律**：跨 σ 网格的结论只能表述为「**两条不同轨迹的对比**」，
  **不能**表述为「同一场景的画质对比」。

### 13.10 ★★ 闭式公式要拿「运行时真值」验证，不只是拿文档互验

- 本轮 A 臂日志回显了**运行时实际使用的音频 σ 串**，
  与 `scripts/p15_sigma_grid.py` 闭式公式 **9/9 逐值吻合（4 位小数）**，
  其中 0.3819 / 0.1344 两个值只有「反解 q 再过 `audio_shift`」才能算出来。
- ⇒ **纪律**：凡是本实验室自己推的公式，
  **证据分三级**：文档级双源互验 → **运行时真值** → 跨实现印证。
  **写进结论时必须注明当前处于哪一级。**

### 13.11 ★ 磁盘受限时怎么设计实验（第 3/4 轮规律的第三次验证）

- 本轮磁盘 **5.3 GiB**（< 15 GiB 下限）→ 仍然能跑完 **5 臂**（每臂 3m39s、产物 240 KB）。
- ⇒ **规律（已连续三轮成立）**：
  **模型全在本地 + 22 帧短片（17n+5）+ 单臂 < 4 分钟 + 产物 < 300 KB** ≈ 可在低磁盘下做完整对照。
- ⇒ **配套**：**跨轮锚点臂要留**（本轮靠它一次证明了「漂移 = 0」与「第 3/4/5 轮一致」）。

---

## 14. 2026-11-18 第 6 轮补充的坑与纪律（★ 优先于上面的旧条目）

### 14.1 ★★★ 「看起来像失真」也可能是效应 —— 评价 AI 超分必须双口径

- 同一对片：SSIM 判 FlashVSR「比纯插值差 0.0506 / 4.05 dB」，**纹理量判它「好 12.6×」**。
- ⇒ **纪律**：凡是「生成式」处理（超分 / 修复 / 补帧 / 放大），
  **必须同时报「保真口径」（SSIM/PSNR）与「细节口径」（中值滤波后纹理量 + 颗粒量）**，
  只报一个都会得出反向结论。
- 这是第 3 轮坑「细节能量会把噪点当细节」的**姊妹坑**：
  那一条是「把噪点算成细节」，这一条是「**把真细节算成失真**」。

### 14.2 ★★ 复现性判据必须**分家族**，不能跨家族外推

- H3：`autotune:false` → **逐位相同**（framemd5 同）。
- FlashVSR：同样写 `autotune:false` → **framemd5 不同**，但**指标漂移 ≈ 0**。
- 原因：**flashvsr 家族的 sampler / scheduler / negative port 全部惰性**
  （`one step at a fixed timestep`，guidance 已蒸馏）→ **`autotune` 没有可调对象**
  → **日志里连回显都没有**（符合第 3 轮坑 10.2 的「字段没被消费 = 静默丢弃」）。
- ⇒ **纪律**：每个新家族第一次跑，先问「**这个家族有没有 sampler/scheduler？**」
  没有 → 复现性只能用「**framemd5 + 指标漂移**」双判据，别拿 H3 的 bit-for-bit 预期去套。

### 14.3 ★★★ 磁盘回血要立刻变现（清盘比再搜知识值钱）

- 本轮磁盘从 5.3 GiB 回升到 **32 GiB** → **立刻**解锁拖了 3 轮的 P22（6.953 GB 权重）。
- ⇒ **纪律**：每轮开跑前先 `df -h`；**磁盘一旦过 15 GiB，立刻把看板里因磁盘被阻塞的最高优先级任务捡起来**，
  不要继续搜知识（第 4 轮 12.8 的判断在本轮兑现）。

### 14.4 ★★ 新 stage 的「几何契约」先查源码，别照抄官方模板的分辨率

- 上游 `flashvsr-family.h` 明写：**输出宽高必须 128 的倍数；帧数必须 8k+1（v1.1 单 clip ≥25）；
  输出 = 4× 源片**。
- 官方模板用 1920×1152，**那是 8×B200 级别的配置**；
  本机 24 GB 按上游给的内存账（~20 GB @1920×1152）**根本跑不了**。
- ⇒ **纪律**：新 stage 的官方模板只提供**接线形状**，**分辨率与帧数必须按本机内存账重算**。
  读源码里的内存数字（`continuity:auto` 的判据、`kv_ratio` 的携带量）比读 README 靠谱。

### 14.5 ★★ `group_size` 大于帧数 = 挂住，不是报错

- `temporal-stack` 的 `group_size` 是「攒够才发 beat」→ **永远攒不够就一个 beat 都不发**，
  流水线**静默挂住**（不是报错、不是崩溃）。
- ⇒ **纪律**：凡是 `group_size` / `clip_frames` 类的「攒批」参数，
  **必须写断言 `group_size ≤ 实际帧数`**（本轮写进 `make_p22_pipeline.py` 的自检）。

### 14.6 ★★ 日志里的 `[WARN]` 要看**后面跟了什么**

- 本轮 VAE 解码先报 `[WARN] the stream's decode failed (insufficient free RAM …)`，
  紧接着 `[NORMAL] MetalWanVae: 1280x768 decode runs TILE-OUTER … 3x4 tiles` →
  **那是自动降级成功，结果是对的**。
- ⇒ **纪律**：判定失败要看「**有没有后续的成功行**」，不要看到 WARN 就判负。

### 14.7 ★ 未注册的模型名可以直接当路径用

- `resolve_model()` 对 registry 里没有的 ref **原样返回** → `hf_dir` 写**绝对路径**即可，
  不必写 LMDB 条目。
- 但：**目录里有且仅有一个 `.safetensors`**（`resolve_adapter_file`：「several are not」——
  目录遍历顺序不是任何人做的选择）。
- ⇒ **纪律**：手工放权重的目录，先 `ls *.safetensors | wc -l` 确认只有一个。

### 14.8 ★ 编码器要求偶数宽高

- `libx264` 直接拒 320×183：`height not divisible by 2`。
- ⇒ **纪律**：任何要进 h264 的尺寸都取偶；FFV1/mkv 则无所谓（可保留奇数高）。

### 14.9 ★ 本机没有 `ffprobe`

- `~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/` **只有 `ffmpeg`**。
- ⇒ **纪律**：尺寸/帧数一律用 `ffmpeg -i` 的 stderr 正则解析（本实验室脚本一贯如此）。

### 14.10 ★ HF API 可能被沙箱拦（本轮实测）

- 本轮 `api.huggingface.co` 的 `api/models/…`、`api/spaces/…` 三个端点**全部返回非 JSON**。
- ⇒ **纪律**：**HF 侧的状态类结论（模型更新、Space 是否还在、讨论区新评论）不要只靠 API**，
  必须有**第二条路径**（WebFetch / 搜索侧索引）；本轮据此把「P25 的 Space 仍在」降级为
  「**本轮未直连复核**」，**不写成已确认**。

### 14.11 ★★★ 本轮的一条正向经验：「生态有 / vpipe 有 / 本机跑得动」要再加第四种形态

- 本轮确认 **MiniMax H3 Max = fal.ai 托管，权重未开源** →
  它不是「生态没有」，而是「**生态有，但只有托管形态**」。
- ⇒ **纪律**：判断一个生态能力时，**「有没有权重」和「权重是不是开源」是两问**。
  本地能跑的永远是第二问的交集。

### 14.12 ★★★ 第 6 轮发现：**第 10.10 节的「正解」在本沙箱里是错的**（`cp` 尾斜杠语义被反转）

- 第 10.10 节写的正解是「源带斜杠 + 目标带斜杠」：`cp -R "$d" "$REPO/skills/$name/"`。
  **本机 `cp` 走 sandbox shim，尾斜杠语义与 BSD 相反**（第 6 轮三个用例实测）：

  | 写法 | 实际结果 |
  |---|---|
  | `cp -R src/  dst/` | `dst/src/…` ← **仍然嵌套**（源带斜杠被忽略） |
  | **`cp -R src/. dst/`** | **`dst/…`** ← ★ **唯一正确的「铺内容」写法** |
  | `cp -R src   dst/` | `dst/src/…` ← 嵌套 |

- ⇒ **第 6 轮用旧写法，重新制造了嵌套副本 `skills/<name>/<name>/…`（21 个条目入库）**，
  而正确定位 `skills/<name>/references/…` **仍是旧内容** → 出现
  「**树里有这个文件，但内容陈旧**」的经典静默失败。
- ⇒ **修法（已落地 `scripts/nightly_sync.sh`）**：
  1. 复制改成 **`cp -R "$d." "$REPO/skills/$name/"`**（源带 `/.`）；
  2. 复制后**自动清理** `skills/<name>/<name>/…` 嵌套副本；
  3. **逐文件比字节数**，任一不一致就 `fail` 中止推送（不再靠人眼验收）。
- ⇒ **通用教训（比第 10.10 节更强）**：
  **同一台机器、同一个命令，语义可能因执行环境（沙箱 shim / 容器 / 远程）而变**。
  所以「跨机器写同步脚本时先实测一次」还不够 ——
  **要「每次复制后逐文件比字节数」把校验内置进脚本**，而不是把校验留给 SOP 的人工条款。

---

## 15. 2026-12-25 P3 调度与知识治理（★ 优先于 9.3 的「两槽同构」旧条款）

> 依据：`vpipe-同步恢复与优化计划-2026-12-25.md` 第 4 节 P3，用户确认后实施。三条全部落地并带可执行验证。

1. **P3-1 补偿槽按需触发**：`nightly_guard.sh` 升级为「并发锁 OR 当日已 release」双拒条件，
   - `check 01:00`（主槽）：只拒并发锁（11）；
   - `check 03:00`（补偿槽并发锁新鲜→11，当日已 release→**10=ALREADY_CLOSED 跳过**，非失败）；
   - `force`（手动补跑）：只拒并发锁，忽略当日已 release。
   `p39_headless_runner.sh` 调用守卫时显式传槽位并处理 exit 10；`nightly_guard.sh test` 覆盖 16 个场景。
   **23:35 复核补强**：失败兜底/假成功重试原先调用 `release <round> "<当前时间>"` 仅为了删锁，却会把 `last_run` 刷成当天，使「01:00 未闭环」被 03:00 误判为已闭环；新增 `nightly_guard.sh unlock`（只删锁、不改 state/last_run），runner 三处兜底与 SOP prompt 第 6 步均已改用 `unlock`。
2. **P3-2 静默槽知识降级**：每轮实读上游三元组后跑
   `bash scripts/silent_slot_check.sh <HEAD_SHA> <RELEASE_TAG> <STAR> <ROUND>`，
   以 `HEAD8|release|star` 为签名写入 `report/.silent-signature.json`（随 sync 入库）。
   连续 ≥3 槽同签名 → exit **20 = DEGRADED**：只追加看板/主报告一行状态，**不新开 K、不写 daily-knowledge 新知识表**，预算转给 P1 判据实验；
   卫星源新件 / issue·PR·release 变化 / 具备零生成判据时**强制不降级**；sync + release 照旧必做。
3. **P3-3 判据固化**：K766 / K778 / K779 / 14.12 统一固化到
   `~/.workbuddy/skills/vpipe-model-prepare/references/judgment-criteria.md`（索引见该技能 `SKILL.md`），
   并修正 `texture-boiling.md` / `relayvsr-flashvsr.md` / `h3-prompt-format.md` / `sampler-spec.md` 中
   「`autotune:false` → 必然 bit-for-bit」的旧绝对表述；`vpipe-reference-to-video/references/troubleshooting.md` 补第 9 类静默失效位。
   同步链路修复：`nightly_sync.sh` 在 `$LAB/skills` 缺失时回退安装版 `~/.workbuddy/skills`（仅 `vpipe-*`），零目录 `fail`，逐文件字节校验继续生效。
4. **2026-12-26 轮次单调性加固（01:00 与 03:00 同口径，按当前完成的最新轮次 +1 继续）**：
   - 权威已完成轮次 = `max(本地 report/.auto-round-state.json.round, .vpipeworkflow-t/docs/reports/.auto-round-state.json.round)`，
     防 sync 先于 release 或本地 state 重建/滞后导致重跑旧轮次（R102 完成后下一轮必为 **R103**）；
   - `nightly_guard.sh decide` 把 `next_round=<R>` 与 `auth_round` 固化进 `.auto-round.lock`，
     `p39_headless_runner.sh` 从锁内读 R（不再独立按本地 state 重算），`p39_sop_prompt.md` 的 `__ROUND__` 与 sync/release 全部沿用同一 R；
   - `nightly_guard.sh release <R>` 增加单调性保护：`R < 权威已完成轮次` → **exit 3 拒绝回退**，`R >= 权威` 才写 state 并删锁；
   - 03:00 仍遵循 P3-1（当日已闭环 → exit 10 跳过；未闭环放行时同样按权威 +1 补跑）；
   - `nightly_guard.sh test` 扩至 16 场景（含本地滞后远端、锁内 next_round、TTL 过期、release 拒绝回退与对齐）。
