# vpipe 后续计划任务清单 · v2（权威看板）

> **制定时间**：2026-12-12 22:40 · **取代**：`report/vpipe-后续计划任务.md`（518 KB / 1815 行 / 第 1–78 轮追加史）——**旧文件整份转历史，不再更新**，K1–K634 与 P1–P167 的论证仍在其中。
> **依据三源**：① `v0.1.110 → v0.1.130` 的 release notes 原文 + `/compare`（20 commits / 300 files）；② `tgo-app-dev/vpipe` 全仓档案（`git/trees/main?recursive=1` 2080 条目 + `/tmp/vpipe` depth-1 克隆实读）；③ 旧看板未结案项（P44 / P97 / P105 / P111 / P119–P167）。
> **④ 2026-12-13 人工深度复盘**：通读 README（784 行）/ EXAMPLES（475 行）/ `docs/STAGE-COMMANDS.md`（404 行）/ `docs/MODEL-MEMORY.md`（2884 行）/ `docs/PLUGINS.md`（2324 行）+ `docs/pipelines/` 190 件 + 15 篇模型文档 ⇒ **修正 P177 / P178 口径，新增 P185 / P186，记于第 7 节**。
> **⑤ 2026-12-13 19:40 调度收敛**：4 槽 automation 全 PAUSED，唯一调度器 = launchd `com.vpipe.nightly` 的 **01:00 主槽 + 03:00 补偿槽**；见第 5 节。
> **⑥ 2026-12-23 00:05 调度复核与二次收敛**：复核发现 01:00 / 03:00 两条 automation 处于 **ACTIVE**（与「4 槽全 PAUSED」的记载不符）⇒ 与 launchd 双槽构成**双调度源**。已核实实际执行者仍是 launchd（`logs/p39-launchd.out.log` 有 12-22 两槽的启动记录），判定为 automation 侧被误置 ACTIVE，**已回置 PAUSED**，恢复「launchd 唯一调度器」；prompt / rrule 原样保留，回滚只改 `status`。
> **机器**：Mac mini M5 Pro / 24 GB / 15 核 / macOS 27.2
> **轮次编号延续旧看板**：开工时 `report/.auto-round-state.json` = `{"round": 96, "last_run": "2026-12-22 03:00"}`，**R97 = 2026-12-23 00:05 人工触发（非夜间槽，state 96→97）**；**R98 = 2026-12-23 01:00 launchd 01:00 主槽（§+ 见 4.16 与第 0 节判决行）**。

**R112 补充 · 2026-12-29 19:03 用户优化指令（覆盖 §9.13 下载计划）· 判决**：优先结案 **P216 → P172**；**禁止下载 UD-Q4_K_M 32.76 GiB**（P216 撤销 GGUF 路线结案）；「本地 oQ3e 零下载跑 vpipe vs Splash 双引擎」已由 K856 判死，本地 `Qwen4-35B-A3B-Uncensored-oQ3e-mtp` 仅允许 Splash `:8001 --language-only --max-memory 20G` 或 oMLX 直启，测试失败即结束 P172。三路零下载终验：**A vpipe build 130 3-bit 硬拒（K856）/ B Splash 20G prefill OOM（K862）/ C oMLX 直启通过（K863：精确 token `R113P172OMLX`、76.42 tok/s）** ⇒ 本地 oQ3e 仅 oMLX 单引擎可用，双引擎对照无合法实现，**P172 结案关闭，不再轮询**（仅 build ≥131 或用户新授权触发）。现行 R113 计划以 **§9.14** 为准；K862–K863 已入每日知识与技能参考。

**第 117 轮 · 2026-12-30 12:49 03:00 补偿槽（手动触发，guard check=0，auth=116 ⇒ R117）· 判决**：主仓第 **5** 同签名槽——`main` HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 322 / fork 33 / open issue 22 / open PR 0 / `pushed_at 2026-12-24T18:21:45Z` 与 R116 逐项持平（`valtz` star 150→151）；`silent_slot_check b1b27b5b 395c86f5 322 117` = **DEGRADED / SILENT_SLOTS=5**，因本轮具备 P198 实跑判据按 §P3-2 例外记 **NORMAL 增量 K885–K892**。**核心：P198 结案**——TaoMate-H3 adapter 零下载件头（2,480,974,080 B / 416 F32 rank-128 LoRA / 零量化标尺 / 权重内 `taomate_kv`=0，纠正 §9.18 措辞）+ 864×480/124f/seed 6 实跑 **3 m 49 s**，精确命中 `taomate: clean-KV cache 13188 rows x 50 layers on disk, 8-bit (groups of 64), read a layer ahead through two 266 MB slots`，缓存峰 9673 MB / 回读 79793 MB / 写 11186 MB；输出 1,417,086 B、124 帧 framemd5 + 音频 md5 + 印相通过。磁盘 23→**22 GiB**。下一优先 P213 / P198 延伸，计划见 §9.19。

**第 116 轮 · 2026-12-30 12:29 01:00 主槽（手动续跑，guard check=0，auth=115 ⇒ R116）· 判决**：主仓第 **4** 同签名槽——`main` HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 322 / fork 33 / open issue 22 / open PR 0 / `pushed_at 2026-12-24T18:21:45Z` 与 R115 持平；卫星侧 ComfyUI `b4856d12`→`b1236404`（#18748 Morphology mask，非 H3）、LightX2V 新 open PR #1920/#1922–1929（#1921 gfx1151 H3 仍在）、**HF API 恢复 200**（12-30 新模型/Space），sd.cpp `400a5305` / ModelScope Turbo 31 files / 75,804,462,395 B（第 35 静默槽）不变 ⇒ `silent_slot_check b1b27b5b 395c86f5 322 116` = **DEGRADED / SILENT_SLOTS=4**；**因本轮完成 P218 完整实跑判据，按 §P3-2 例外记 NORMAL 增量（K879–K884）**。**核心成果：P218 结案**——R115 悬置风险「DiT loader 是否接受 int8_convrot pruned 基座」由 dylib 读侧（`pruned DiT, int8 ConvRot (Comfy-Org; pi-H3's base)`）+ 官方 `pi-h3-text-to-video.vpipeline` + 件头（932 张量 / 200 comfy_quant / `adaln_t_table`）+ 实跑（50 块流式）**四证判死：接受，无需清盘走 bf16**；同时补正适配器选型（必须全精度 diffusers `pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors`，**非** 2.19 GB ComfyUI INT8 ConvRot 副本）与 `dit_dir`/`lora` 须传绝对路径。两臂 960×544/22f/4 步/seed 6/`autotune:false`：DWD 臂 **36.0 s**（DWD 像素头 1.0 s / 8 层 / 5376 宽 / 1123 MB）vs VAE 臂 **42.7 s**（−6.7 s / −15.7%），SSIM All **0.910443** / PSNR avg **30.243008**，印相目检一致。磁盘 46→**23 GiB**（≥15 GiB）。产物：`logs/r116/p218-verdict.json`、`deliverables/r116/p218-contact-sheet.png`。**执行顺序刷新**：P218 关闭，下一优先 **P198** → **P213**；**R+1（R117）学习计划见 §9.18**。

**第 115 轮 · 2026-12-30 03:00 03:00 补偿槽（launchd 无头）· 判决**：主仓第 **3** 同签名槽——`main` HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 322 / fork 33 / open issue 22（#61–#70，更新 12-27）/ open PR 0 / `pushed_at 2026-12-24T18:21:45Z` 与 R114 逐项持平，**卫星全静默**（sd.cpp `400a5305` / LightX2V `5b5d8f83` / ModelScope Turbo 31 files / 75,804,462,395 B 第 34 静默槽不变；ComfyUI `cf82f2ac`→`b4856d12` 仅 Partner Nodes Bria 价格标签 chore #18742，非 H3）⇒ `silent_slot_check b1b27b5b 395c86f5 322 115` = **DEGRADED / SILENT_SLOTS=3**；**因本轮具备零生成判据（P218 基座体积/结构实测）按 §P3-2 例外仍记 NORMAL 增量（K877–K878）**。**核心增量：P218 真实磁盘阻塞量化**——ModelScope `Comfy-Org/MiniMax-H3`（48 files 递归）里 `pruned_bf16` 基座 = **40,225,724,176 B = 37.46 GiB**（**校正 R114 §9.16 计划「~4–12 GB」，低估 3–9×**），适配器 3.55 GiB ⇒ **bf16 路径 41 GiB 后余 ~5 GiB < 15 GiB ⇒ 磁盘阻塞**；轻量备选 `pruned_int8_convrot` 19.53 GiB / `pruned_fp8_scaled` 19.52 GiB / `pruned_w6a8` 14.89 GiB ⇒ **int8_convrot 路径 23.1 GiB 可行（前提 DiT loader 接受 int8_convrot pruned 基座 + bf16 DWD adapter 组合，R116 验）**；**文本编码器本地已有可复用**（`local/MiniMax-H3-FL2VA-8bit/text_encoders/` 6 分片 ~28.6 GiB Qwen3VL-32B 8-bit + tokenizer，ModelScope bf16 版 51.5 GiB 不必下）；pruned_bf16 header（hlen 55,976）**532 张量 / 50 blocks / BF16 420·F16 102·F32 10** 确认 50 块 pruned DiT；ModelScope 测速 **29.4 MB/s**（37.46 GiB≈22 min，时间非瓶颈、磁盘才是主因）。**执行顺序刷新**：P218 由「已解阻塞待实跑」修正为「磁盘分层阻塞」，下一优先 **P218 走 int8_convrot 轻量路径**（或先清 ≥30 GiB 走 bf16）→ 组装 DWD 管线跑 DWD vs VAE 两臂；其后 P198 / P213；P168/P211/P214/P215/P217/P172/P216 事件触发或已结案不轮询。产物：`report/snapshots/r115/p218-base-sizing-verdict.json`。**R+1（R116）学习计划见 §9.17。**

**第 114 轮 · 2026-12-30 01:00 深度学习槽（launchd 01:00 主槽）· 判决**：主仓第 2 同签名槽——`main` HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 322 / open issue 22 / open PR 0 / compare ahead_by 5 与 R113 逐项持平，**fork 32→33（+1）**；`silent_slot_check b1b27b5b 395c86f5 322 114` = **NORMAL / SILENT_SLOTS=2**（卫星源 + P218 新件强制不降级）。**本轮核心：P218 前置阻塞解除（零下载 header 判据，K872–K873）**——R113 K865「ModelScope `Lakonik/pi-H3` 仅 4×INT8 ConvRot、全精度来源阻塞」被推翻：① ModelScope **递归**文件列表实存 **8 个 diffusers 全精度适配器子目录**（R113 用非递归列表漏掉），`pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors` = **3,806,541,560 B**（header 54,768 B / **456 张量全 F16**），模块含 `dwd_pixel_refiner.{blocks(96),register_tokens,feature_expand,first_frame_proj_out}` + `dwd_norm_out` + `proj_out`/`audio_proj_out` + 342 `transformer_blocks.{adaln_proj, lora_A/B}`，**零 `weight_scale`/`comfy_quant`（非 INT8 ConvRot）**，与 dylib 29 条 DWD 读侧串逐项吻合；② `vpipe --list-models`(222) 已把 pi-H3 DWD 列为一等 **supplement**（`Lakonik/pi-H3-{4step,2step,1.5-4step,1.5-2step}{,-dwd}`）+ pruned 基座 `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` / `-pruned-int8-convrot` ⇒ **全精度权重来源不是阻塞，registry 直接解析**。另卫星 LightX2V `5b5d8f83`（12-29，XPU SiLU-Mul/AdaLN Triton）+ open PR **#1921 [ROCm] H3 keyframe/video-ref on gfx1151**（Apple 无对应，K875）；sd.cpp `400a5305` / ComfyUI `cf82f2ac` / ModelScope Turbo 31 files / 75,804,462,395 B（第 33 静默槽）零变化。新增 **K872–K876（5 条）**，与第 13–17 节及 R102–R113 无量化冲突。**执行顺序刷新**：P218 由「权重来源阻塞」升为「已解阻塞、待实跑两臂」，下一优先 **P218 实跑**（下 pruned bf16 基座 + 1.5-4step-dwd 适配器 → DWD vs VAE 两臂）；其后 P198 / P213；P168/P211/P214/P215 继续等 build 131。产物：`report/snapshots/r114/p218-header-verdict.json`。

**第 113 轮 · 2026-12-29 20:37 03:00 补偿槽（手动触发，guard check=0，auth=112 ⇒ R113）· 判决**：主仓 star **321→322**（`valtz` 149→150），HEAD `b1b27b5b` / `v0.1.130`(tag `395c86f5`) / fork 32 / issue 22 / PR 0 不变 ⇒ 签名 `b1b27b5b|395c86f5|322`，`silent_slot_check` = **NORMAL / SILENT_SLOTS=1**。深度双语检索新增 **K864–K870（7 条）**：SGLang #62758 MAGI-2 TP/4-bit cookbook、CSDN surfirst M5 32 GiB v0.1.130 8-bit 端到端耗时、pi-H3 1.0/1.5 调度与适配器不兼容、spicyapi 初评、卫星静默快照。**跑 1 个零下载零生成判据实验（P217 结案）**：`libvpipe.0.dylib`（80,414,400 B）扫出 `Ref2VA-DWD` / `1088p` 读侧 **0** ⇒ 不下载 ModelsLab 1.7 GB（K864）；同次扫描意外命中 **29 条 pi-H3 DWD 读侧串**，证明 build 130 原生支持 FL2VA pi-H3 DWD，但明确拒绝 INT8 ConvRot 副本 ⇒ **新登记 P218**（K865）。下一日（R114）学习计划见 **§9.15**。与第 13–17 节及 R102–R112 无量化冲突。

**第 112 轮 · 2026-12-29 18:42 深度学习主槽（手动触发，guard check=0，auth=111 ⇒ R112）· 判决**：主仓第 5 槽同签名——`b1b27b5b` / `v0.1.130`(tag `395c86f5`) / star 321 / fork 32 / open issue 22 / open PR 0 / `pushed_at 2026-12-24T18:21:45Z`；`silent_slot_check` = **NORMAL / SILENT_SLOTS=1**（LightX2V 12-29 三提交 + SGLang MAGI-2 合并 + 12-28 社区新件强制不降级）。深度双语检索新增 **K856–K861（6 条）**：LightX2V `ddc71f14→5b5d8f83`、SGLang #62561 MAGI-2、Compshare v1.64/1.65、speedMODE v3.6、ModelsLab 1088p DWD（待复现）、Relic-Studios DWD-UltraFrame（本机否决）、`silent_slot_check` tag-SHA 口径坑。**跑 1 个零下载判据实验：P172 本地 oQ3e 3-bit 直挂被 vpipe build 130 加载期硬拒（4.1 s、exit 0 但 `Error reported`、精确串 `routed experts 3/3/3-bit, groups 64/64/64 (this build takes 4, 5, 6 or 8 bits at group 32 or 64...) -- model not loaded`，K856）⇒ 2026-12-29 13:43 拍板的「本地权重零下载双引擎」前提不成立**；替代件 UD-Q4_K_M 32.76 GiB / MLX 4-bit 29.97 GiB 均逼近 48 GiB 可用盘红线（K857）。新登记 P216/P217，下一日（R113）学习计划见 §9.13。与第 13–17 节及 R102–R111 无量化冲突。

**第 111 轮 · 2026-12-29 03:00 深度学习补偿槽（guard check=0，auth=110 ⇒ R111）· 判决**：主仓第 4 槽同签名——`b1b27b5b` / `v0.1.130`(tag `395c86f5`) / star 321 / fork 32 / open issue 22 / open PR 0 / compare ahead_by 5 与 R108–R110 逐项持平；`silent_slot_check` = **NORMAL，SILENT_SLOTS=2**（卫星源与社区新件强制不降级）。深度双语检索补齐 01:00 主槽未覆盖的 **ComfyUI v0.50.0 ForecastCache 落地与 1.92× 证据等级（K847）、vLLM-Omni/SGLang 12-28 MAGI-2 服务化（K848）、Grawwww 493→62 s 稀疏注意力+4步 LoRA 实测（K850）、ai-muninn 六轮武打 LoRA/`h3_impact_frame` dial 实测（K851）、AlphaSignal/AI雷达/RunComfy/pi-H3 1.5/TARA-H3 社区增量（K852）、TAE-H3 Apple Silicon 75× 预览解码定量（K855）**。**本轮跑 1 个真实实验并结案 P170（K845）**：ModelScope `MATLOWAI/H3-Dials` 的 `h3_impact_frame.safetensors`（14,152 B，SHA256 `3e5b1146…c3fc2`）经 `dial_dir`+`dials` 接入 build 130，四臂确定性实跑（960×544×22f/8 步/seed 6/`autotune:false`）：base vs base-repeat **framemd5 逐位同、SSIM 1.0 / PSNR inf（噪声底 0）**；constant 4.5 vs base **SSIM_Y 0.130971 / PSNR_Y 7.98411 dB**（整段墨线化，1 m 11 s）；curve 4.5 脉冲 vs base **0.350287 / 14.123332 dB**（谷值集中帧 12–17，2 m 04 s = 1.75×）。**两个反直觉坑**：曲线 M=0 段仍非逐位无 dial（SSIM 0.38–0.41）、`audio:"protect"` 不保 audio md5。**P172 体积再纠正（K853）**：ModelScope `mlx-community/Qwen4-35B-A3B-4bit` 实为 **32,179,116,329 B = 29.97 GiB（20 文件）**，非 R110 K844 估的 ~17 GB ⇒ P172 判「前置阻塞」。新增 K845–K855 共 11 条，与第 13–17 节及 R102–R110 无量化冲突。**执行顺序刷新**：P170 关闭，P172 前置阻塞；P198（2.5 GB）/ P213（5.21 GB）需下载让位 sync/release；P168/P211/P214/P215 继续等 build 131。产物：`report/snapshots/r111/p170-dials-verdict.json`、`pipelines/r111-p170-*.vpipeline`、`out/r111-p170-*.mp4`、`deliverables/r111/r111-p170-contact-sheet.png`。

**第 110 轮 · 2026-12-29 01:00 深度学习槽（launchd 01:00 主槽，state 109→110）· 判决**：主仓连续同签名——`main` HEAD `b1b27b5b`（commits[0]，`pushed_at 2026-12-24T18:21:45Z`）/ release `v0.1.130`（tag `395c86f5`）/ star 321 / fork 32 / open issue 22 / open PR 0 / compare ahead_by 5，与 R108/R109 逐项持平；`silent_slot_check b1b27b5b 395c86f5 321 110` = **NORMAL，SILENT_SLOTS=1**（tracker 于本轮首见锚定；LightX2V 卫星新件强制不降级）。**卫星 LightX2V 真实推进**：HEAD `f6682c13`→**`ddc71f14`**（12-28，star 3122），新增 `9beb7abe` MAGI-2 多平台部署(#1913)+若干 refactor（**MAGI-2 早在本机 dylib，非新能力**）、H3 相关 open PR `#1888`「minimax_h3 video VAE FFN down proj RDNA4 半速修复」（仅 RDNA4/ROCm，Apple 无对应）；sd.cpp 仍 `400a5305`、ModelScope 第 29 静默槽（31 files / 75,804,462,395 B / LastUpdated 2026-11-24）。**本轮跑 1 个零下载/零生成判据实验并纠正 P172（K844）**：本地 `~/splash-models/Qwen4-oQ3e`（软链→`~/.omlx/...Qwen4-35B-A3B-Uncensored-oQ3e-mtp`）实为 **29 GB / MLX 3-bit（`bits:3/group64/affine`，ngram 子张量 756 例外 4bit/组32）** 的 uncensored oQ3e 变体，**不在 vpipe `--list-models`(222) 的 Qwen4 注册档**（仅 bf16 / `mlx-community/Qwen4-35B-A3B-4bit` / unsloth+AtomicChat GGUF），且 29G>24G RAM ⇒ **「零额外下载即可双引擎对照」不成立，须下 mlx-community 4-bit ~17 GB**。新增 K841–K844 共 4 条，与第 13–17 节及 R102–R109 无量化冲突。**执行顺序刷新**：P172 改标「待下载 mlx-community 4-bit 后方可对照」；下一可跑 **P198**（taomate_kv 默认落盘，需先备 TaoMate adapter 2.5 GB）/ **P213**（社区 degrid VAE 5.21 GB，需先清盘）→ 均需下载，默认让位 sync/release；P168/P211/P214/P215 继续等 build 131 事件触发。**踩坑**：`du -sh` 对全软链目录只报 23 MB，须 `du -shL` 解引用才见 29 GB。产物：`report/snapshots/r110/p172-format-probe.json`。

**第 109 轮 · 2026-12-28 03:00 深度学习补偿槽（guard check=0，state 108→109）· 判决**：主仓连续第 3 槽同签名（`b1b27b5b` / `v0.1.130` / star 321 / fork 32 / open issue 22 / open PR 0 / compare ahead_by 5 / pushed_at `2026-12-24T18:21:45Z`），`silent_slot_check` = **NORMAL，SILENT_SLOTS=2**（卫星源与社区新件强制不降级）。深度双语检索补齐 01:00 主槽缺失的 **vLLM-Omni Pika H3 Flex 6 步服务化（K834）、Spark-H3 官方定量表 2.49×/24.81 dB 与 12-27 实现更新（K835）、16× AMD R9600 HyperFlow 8 步 45s 9 镜 427.026 s（K836）、ModelScope AMD 192G 25s 600 帧 448.5 s/步（K837）、pi-H3 1.5 RTX 3060 12GB 10 组实测（K838）、零 VAE 动作迁移 LoRA / AutoDL INT8 镜像（K839）**，以及 sd.cpp 新 issue #2768/#2744（K832）、LightX2V #1902/#1844 + ComfyUI v0.50.0 + ModelScope 第 28 静默槽（K833）。**本轮跑 1 个真实实验并结案 P174（K840）**：build 130 原生 `temporal-resample method=rife` 两臂确定性夹具实跑（`Upsampler/rife-4-25` flownet.pkl 24,636,301 B，SHA256 `6615790e…` 与独立镜像一致），线性臂 10 个合成中间帧 vs 解析真值 **SSIM 0.994978 / PSNR 38.463 dB / MAE 0.0898**，朴素帧平均基线 **0.856646 / 23.311 dB / 2.4154**（10/10 全胜），偶数直通帧 SSIM 0.999952，3.1 ms/帧；场景切换臂 `SSIM 0.144 under 0.2` 触发，中间帧与保持前帧**逐位相同（SSIM 1.0 / MAE 0）**，3.4 ms/帧；重跑 `framemd5` 逐位一致（`3ee66c9c…`）。新增 K831–K840 共 10 条，与第 13–17 节及 R102–R108 无量化冲突。**执行顺序刷新**：P174 关闭，下一优先 **P172**（Qwen4-35B-A3B 双引擎，★★★）/ P213 / P198；P168/P211/P214/P215 继续等 build 131 事件触发。**踩坑**：VideoToolbox hwaccel 对非全 IDR 输入静默丢帧（rc=0 且 save-video 不落盘）⇒ 夹具须 `-g 1 -keyint_min 1` 并核查输出帧数。产物：`pipelines/r109-p174-{rife-linear,rife-cut}.vpipeline`、`out/r109-p174-{rife-linear,rife-cut}.mp4`、`scripts/r109_p174_*.py`、`logs/r109/p174-*.log`、`report/snapshots/r109/p174-rife-verdict.json`。

**第 108 轮 · 2026-12-28 01:00 深度学习槽（launchd 01:00 主槽，state 107→108）· 判决**：主仓 HEAD/release/PR/fork 与 R107 逐项持平（`b1b27b5b` / `v0.1.130` tag `395c86f5` / open PR 0 / fork 32 / `pushed_at 2026-12-24T18:21:45Z` / compare ahead_by 5），但 **star 319→321（+2）、open issue 21→22 新增 #70**（Metal/Qwen pipelined decode 读 dense BF16 当量化权重，非 H3）⇒ `silent_slot_check` = **NORMAL，SILENT_SLOTS=1**（star 变化重置计数）。卫星 sd.cpp `f8259ead`→**`400a5305`**（#2766 LTX 模板统一 / #2767 CUDA ConvTranspose1D 编译修复，全非 H3）；LightX2V `f6682c13` 与 ModelScope 31 files / 75,804,462,395 B 零变化。**本轮跑 1 个真实实验并结案 P43（K829/K830）**：build 130 `--gpu-thermal` verdict **三态全部采全 = idle / normal / throttled**——960×544×22f/8 步/seed 6/turbo LoRA 真跑 `3 m 47 s`（`inert=0`、`baked AdaLN for 8 steps (15 rows)`=2×8−1），生成期每 4 s 采样 42 有效样本：**normal 28 / idle 10 / throttled 4**，clock 507–1620（ceiling 1620）、活跃峰值 99.1%、峰值温 79.8 °C；`normal`=计算受限 denoise（clock/ceiling 0.87–1.00、活跃 76–99%），`throttled`=clock/ceiling ≤0.83 仍高活跃（4 例全落 VAE-decode 内存受限段 clock 799–804 与降温段 1256–1334），`idle` 看活跃度非 clock（denoise 中 1608–1618 也判 idle）；42 样本 `os_thermal_state` 恒 `Nominal` ⇒ **throttled 与 OS 热节流解耦**；**K643 精化**：clock 负载下不必然钉 ceiling（denoise 钉 1620、vae-decode 滑 ~800，须绑阶段）。输出 `out/r108-p43-gputhermal.mp4` 251,914 B / H.264+AAC / 960×544 / 0.917 s。新增 K827–K830 共 4 条，与第 13–17 节及 R102–R107 无量化冲突。**执行顺序刷新**：P43 关闭，下一优先 **P174**（`method=rife` 零下载）/ **P172**（Qwen4-35B-A3B 双引擎，★★★）/ P213 / P198；P168/P211/P214/P215 继续等 build 131 事件触发。产物：`pipelines/r108-p43-gputhermal.vpipeline`、`scripts/r108_p43_run.sh`、`logs/r108/p43-{gen.log,gputhermal.jsonl}`、`report/snapshots/r108/p43-gputhermal-verdict.json`。
**第 107 轮 · 2026-12-27 22:12 深度学习补偿槽（guard check=0，state 106→107）· 判决**：主仓 HEAD/release/issue/star/fork **与 R106 逐项持平**（`b1b27b5b` / `v0.1.130` / 21 issue / star 319 / fork 32 / open PR 0 / compare ahead_by 5）⇒ `silent_slot_check` = **NORMAL，SILENT_SLOTS=2**，但卫星源新件（sd.cpp #2755/#2728/#2764、LightX2V #1901/#1900）⇒ 强制不降级。**本轮跑 1 个零下载实验并结案 P175（K817）**：build 130 原生 `beat-track` CPU stage 三臂实跑（确定性 120 BPM/30 s/22050 Hz 点击串，等价固定 seed 107）：`stream` 58 beats / 117.453835 bpm / 27 ms、`whole` 57 beats / 117.453835 bpm / 17 ms、`stream+bpm=120` 58 beats / 120.000000 bpm / 14 ms；节拍间隔均值 0.500058–0.500247 s（真值 0.5 s），网格误差 mean 20.29 ms / max 31.11 ms（hop=512=23.22 ms 量化）；`stream` vs `bpm120` 节拍时刻逐值相同，重跑 JSONL sha256 逐字节同（`6ac30173e7…`）；默认 117.45 bpm 是 librosa `start_bpm=120`/`tightness=100` 先验偏差（−2.12%），非节拍时刻错。**核心上游增量 K818**：sd.cpp #2755 + #2310 修正诊断——原始 MiniMax-H3 VAE decode tile 的 RoPE 按 tile 归一化，**必须恰为 256 px（N=16）**，128/384/480×272/512/全帧均出 16 px 块网格（2.64/2.86 … 3.08/2.67），**VAE flash attention 无罪**，OOM 重试静默把 tile 折半到 128 px ⇒ K533/K554 护栏由「<256 px 禁止」升级为「必须恰 256 px」。另 K819–K826 补 sd.cpp Audio VAE 双 CUDA stream / LiteCa、Looped-H3 v2.1（82 有效层 + 音频二遍、27.9 s vs pi-H3 18.0 s 慢 55%、静音底 −47.3 dB、幻听词 0.75 vs 4.75）、H3 Temporal Upscaler 4x V3 量化、pi-H3 1.5 RTX 4060 Ti 16 GB 独立实测（4 步 6.8 min vs 50 步 41.5 min）、ComfyUI MPS 报错矩阵与 16 GB M4 卸载 Gemma 编码器（18.6→13.8 GB）、托管 API 30 s/LoRA 规格、社区二创、上游状态；与第 13–17 节及 R102–R106 无量化冲突。**执行顺序刷新**：P175 关闭，下一优先 **P43 / P174**，其后 P172 / P213 / P198；P168/P211/P214/P215 继续等 build 131 事件触发。产物：`report/snapshots/r107/p175-beat-track-verdict.json`、`pipelines/r107-p175-beat-*.vpipeline`、`logs/r107/p175-*.log`。

**第 106 轮 · 2026-12-27 21:41 深度学习槽（01:00 主槽手动触发，state 105→106）· 判决**：主仓 HEAD/release 仍静默（`b1b27b5b` / `v0.1.130`，`pushed_at 2026-12-24T18:21:45Z`，compare ahead_by 5，open PR 0），但**打破 issue 静默：open issue 14→21**——gorquan 于 12-27 一日新提 **#61–#67** 七条 Metal/Qwen/text-chat 内存与一致性缺陷，均附对 `b1b27b5b` 的补丁分支与量化实测（#61 KV 池过度扩张/过期快照读盘、#62 DFlash 忽略 prefill 分块 21,504 token 峰值 −64.8%、#63 失败 GPU dispatch 仍报成功、#64 截断丢最后一 token KV 24/24、#65 KV 分支复用覆盖存活子孙、#66 历史图片回放退化为文本、#67 prefill 未读 Q/K/V 缓冲 160 MiB），全部属语言模型/Metal KV 面、非 H3 视频面；**star 318→319、fork 31→32** ⇒ `silent_slot_check` = **NORMAL，SILENT_SLOTS=1**（issue 变化强制不降级，K808）。卫星 sd.cpp `b50e5508`→**`f8259ead`**（8 提交，全非 H3，K809）；ModelScope / LightX2V 零变化。**本轮跑 1 个零下载实验并结案 P191③（K816）**：从 `vpipe@62358c9a` 直取单测与实现，`scripts/p191c_basis_verify.py` 用 64 点 Gauss-Legendre 对 AnyFlow2 `basis_weights` 文档定义独立数值积分，8/8 组非零区间与 `sum=1.000000000` 全吻合，**3 组参考权重最大相对误差 3.68526e-8**（< 1e-6）；首跑未分段致 ~2e-4 求积误差，峰 `c` 处分段后降 4 个数量级。此外 K810–K815 补 ComfyUI 官方 latent upscaler / shift 口径、TAE-H3 预览生态、HyperFlow H3 Flash 量化速度、pi-H3 1.5/DWD 社区对照、Mie-Tela fold 显存实测，均与前 13–17 节无冲突。**执行顺序刷新**：P191③ 关闭，下一优先 **P43 / P175 / P174**，其后 P172 / P213 / P198；P168/P211/P214 继续等 build 131 事件触发。产物：`report/snapshots/r106/p191c-basis-weights-verdict.json`、`logs/r106/p191c-basis-weights.log`、`scripts/p191c_basis_verify.py`。

**第 105 轮 · 2026-12-27 01:00 深度学习槽 · 判决**：主仓续静默——`main` HEAD 仍 **`b1b27b5b`**（`pushed_at 2026-12-24T18:21:45Z` 未变），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 26 静默日**，`compare` ahead_by 5），open PR **0**，issue **14**（集合/`updated_at 2026-11-16T09:12:21Z` 全未变），**star 318（持平 R104）⇒ `silent_slot_check` = NORMAL，SILENT_SLOTS=2**。**卫星仓 sd.cpp 真实推进**：master `0a45f1ec`→**`b50e5508`（2026-12-26，5 提交）**——`bebb0a45` dry-run 内存估计做 auto-fit + `--dry-run`(#2748) / `323075f2` server 可配像素上限 / `34f31be3` WebM 内建 Opus(#2747) / `205771aa` CLI 数值解析 / `b50e5508` CI 压缩 HIP；全非 H3，但 `--dry-run` 对 P178/P189 内存记账族有上游参照（K806）。LightX2V `f6682c13` 多条 refactor 非 H3，H3 open PR `#1888/#1892/#1880/#1872` 未变。**本轮跑 1 个真实实验并结案 P205（K803）**：build 130 **`LatentUpscaleStage` 加载官方 bf16 latent upscaler 单文件并端到端 2× 潜空放大出片**——件 `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`（690,592,992 B / 322 张量全 BF16，ModelScope `Efficient-Large-Model/Open-H3-Regenerate-2K/latent_upsampler/`）放 `<bundle>/latent_upsampler/` 后，管线 `generate-video oport0(f32 [24,T,h,w] latent) → latent-upscale → vae-decode`：日志 **`latent upscaler loaded in 2.15 s -- 512 channels, 18 + 18 stack entries, 661 MB held, GEMMs on matmul2d`；`pass 1: [24,7,18,30] → [24,7,36,60] at scale 2.0000`；`480x288 → 960x576 px in 1.0 s`**，输出 `r105-p205-latent-upscale.mp4` **245,989 B、H.264+AAC 双轨、960×576**、`inert=0`。**推进 K198**（round 31 是**预-130 build** header-only「能加载」）到 build 130 runtime 正判。配套两坑：`hf_dir` 必须绝对路径（K804，fast_decoder 同族）、大件优先 ModelScope（K805，hf-mirror 社区 xethub 桥仅 ~55 KB/s）。**执行顺序刷新**：P205 关闭，**下一优先 P191③**（AnyFlow2 basis_weights 8 组，零下载），其后 P43·P175·P174 / P172 / P213 / P198；P168/P211/P214 继续等 build 131 事件触发。产物：`pipelines/r105-p205-latent-upscale.vpipeline`、`out/r105-p205-latent-upscale.mp4`、`report/snapshots/r105/p205-latent-upscale-verdict.json`。

**第 104 轮 · 2026-12-26 22:33 深度学习槽（人工手动触发）· 判决**：上游续静默——`main` HEAD 仍 **`b1b27b5b`**（`pushed_at 2026-12-24T18:21:45Z` 未变），release 仍 **`v0.1.130`**（第 25 个静默日），**star 318（+1 vs R103=317，`silent_slot_check` 因 star 变化重置计数 = NORMAL，SILENT_SLOTS=1）**，fork 31，issue 14（集合未变）。**本轮核心：P212 结案**——按 R103 判决下载 **bf16 版 CrispVAE（`minimax_h3_crispvae_bf16.safetensors` 3,279,869,446 B，hf-mirror 实测 2 分 38 秒下完，远快于预估 27 min）**，改名 `fast_h3_vae_v2_24l.safetensors` 放 `vae_fast/`（int8 版备份 `.int8-bak`），同管线（绝对路径）实跑：**`fast_decoder` 加载成功 `FAST decoder (lossy) in 1.9-2.0 s -- 24 layers, 3086 MB held; GEMMs matmul2d, attention matrix-core flash`，与 R103 int8 版 `cannot read blocks.0.attn.to_qkv; inert` 直接对照**；tensor 核对 **bf16 件 378 张量 = int8 件 570 张量的严格子集**（int8 多 192 键全为 `weight_scale`/`comfy_quant`）。denoise/音频解码全过，输出 `r104-p212-crispvae-bf16.mp4` **449,073 B、vide+soun 双轨**（R103 无效音频-only 27 KB 未重现）。**判据达成：runtime 接受性通过 ⇒ P212 结案（K802），R103 K800 + R102 K796 形成完整闭环。** 附带发现：960×544×33 帧输出缓冲 ~1208 MB 超本机可回收 ~1022 MB 致 vae-decode 拒绝——**内存拒绝 ≠ 件拒绝**，降 768×432×24 帧完整出片（K802 坑③）。**执行顺序刷新**：P212 关闭，**下一优先 P205**（latent_upscaler 单文件直挂 690 MB），其后 P191③ / P43·P175·P174 / P172 / P213 / P198；P168/P211 继续等 build 131 事件触发。

**第 103 轮 · 2026-12-26 01:00 深度学习槽 · 判决**：R102 破静默后的**首个续静默槽**——`main` HEAD 仍 **`b1b27b5b`**（committer 12-24T11:25Z；`pushed_at 2026-12-24T18:21:45Z` 与 R102 **逐字同**），release 仍 **`v0.1.130`**（**第 24 个静默日**，`compare` ahead_by 5），open PR **0**，**star 317（+1 vs R102=316）**，fork 31，issue **14**（集合/`updated_at 2026-11-16T09:12:21Z` 与 R83–R102 逐条一致）。卫星仓：sd.cpp `0a45f1ec` **未变**（无新 master 提交）；**LightX2V 新 H3 open PR `#1888`(FFN down projection 提速)/`#1892`(移除 h3 冗余配置)/`#1880`(vae_decode_tile_batch_size)（均待复现，非 vpipe 通路）**；ModelScope **第 16 槽零变化**（31 files / 75,804,462,395 B）。**本轮跑 1 个真实实验（P212 runtime 二判，下载 int8 件 1.56 GiB + 真 decode）**：**int8_convrot CrispVAE 被 build 130 `fast_decoder` 整件拒（`failed to load ... (cannot read blocks.0.attn.to_qkv); inert`）——根因=fast decoder 读 bf16、不读 int8_convrot（K800，纠正 R102 K796 header-only 推断）**；pre-block 结构键（`post_quant_conv`/`x_embedder`/`register_tokens`/`norm_out`/`proj_out`）全过（12-25 更新已补 R102 K796「缺 4 键」）。**bf16 版 CrispVAE（3.05 GiB，378 张量、同 block 名、QKV 为 BF16 标准融合）是评测正确件 ⇒ P212 转 bf16、保持 ★★，待 R104 实跑**。签名 `b1b27b5b|v0.1.130|317`，`silent_slot_check`=**NORMAL**（silent_slots=1，未降级）。

**第 102 轮 · 2026-12-25 23:36 深度学习槽 · 判决**：上游 **打破 17 槽静默**——`main` HEAD `62358c9a` → **`b1b27b5b`（committer 2026-12-24T11:25:08Z，100 文件）**，`pushed_at` `2026-12-22T11:36:49Z` → **`2026-12-24T18:21:45Z`**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 23 个 release 静默日**，`compare/v0.1.130...b1b27b5b` ⇒ **ahead_by 5**），open PR **0**，fork **31**，**star 316（+3 vs R101=313）**，issue **14**（集合与 `updated_at 2026-11-16T09:12:21Z` 与 R83–R101 逐条一致）。`b1b27b5b` 三主题：**SeedVR2 一步修复/放大 `seedvr2-upscale`**（K791）、**SAM 3 + Sapiens 2 `segment` 掩码 stage（`vpipe.segments/1`）**（K792）、**Muse Glimmer 1.5 30B VLM（`text-chat` GGUF）**（K793）。**本机 build 130 对 `b1b27b5b` 全量零命中**（seedvr2/sam3/sapiens2/muse-glimmer/segments/mesh/gaussians/trellis2/triposplat/segment-stage/seedvr2-upscale 全 0，dylib 80,414,400 B / feature 75 不变，K794）⇒ P168 继续守。卫星仓真增量（K795）：**LightX2V `#1883` H3 多主体替换/创意重制 + `#1884` H3-Causal FP8 on Intel B70**；**sd.cpp `#2716` H3-image 视觉参考 resizing 修复**。ModelScope 第 **15** 槽零变化（K795b）。**本轮跑了 1 个零下载实验（P212 件头判据，K796）**：Range 读 header 对拍证明**本机接受 fast-VAE 格式是无 `decoder.` 前缀的 ComfyUI int8 ConvRot（与 CrispVAE 同形态）**，CrispVAE 仅「缺 4 键（proj_out/x_embedder scale）+ 多 81 增益头键」⇒ **推翻 J2「缺 decoder.*」「量化不同档」两处前提**，runtime 二判倾向「能过 blocks.*」，待实测（`fast_decoder` 键 + 多帧 clip）。**新增 P215（b1b27b5b 三能力的 build 131 读侧判据，等 build）；P212 判据按 K796 修正、保持 ★★ 开放。**

**第 101 轮 · 2026-12-24 03:00 补偿槽 · 判决**：上游 **第 17 个连续静默槽**——`main` HEAD 仍 **`62358c9a`**（`pushed_at` 与 R98/R99/R100 **逐字相同** `2026-12-22T11:36:49Z`），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 22 个 release 静默日**），`compare/v0.1.130...main` **ahead_by 4 / behind_by 0**（4 条与 R98–R100 逐条同），open PR **0**，**star 313（持平 R100）**，fork **31**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 `updated_at 2026-11-16T09:12:21Z` 与 R83–R100 逐条一致）。**卫星仓 sd.cpp 12-23 下半日续修、LightX2V 未动**：sd.cpp **3 条新增**（`#2703` 超大 2D/3D conv 不走 CPU fallback / `#2701` Vulkan Sage2 WMMA / `#2684` qwen-image graph cuts，另有 `#2695` docs；R100 已记 6 条无变），LightX2V HEAD `986a70b0` 未动、`#1872` H3 FP8 RDNA4 仍 open，ModelScope **第 14 槽零变化**（31 files / 75,804,462,395 B）。**HF 社区把 H3 推到端侧/小文本编码器**：`Maximilian228/Geode-MiniMax-H3`（手机 NPU 4-bit，DiT 50 块 4-bit + pi-H3 1.5 4 步 DWD，27.1 GB / Snapdragon 8 Elite，Geode 私有格式）、`dimascr1978/MOSS-…-Qwen3.5-2B-8GB-ComfyUI-Bridge`（2.12 GB 小文本编码器双模驱动，8 GB VRAM）、`tarruda/minimax-h3-gguf`（llamp.cpp）、`ibyteohdear/…Pruned-LightX8-hybrid-Fused`——**均待复现**（K789）。**本机复核**：`build 130` / dylib **80,414,400 B** / feature 锚定 **75** / `--version 0.1(395c86f*0)` 均不变；`segmented-compute`=0、`Geode`=0、`LightX8`=0、`Sage2`=0、`TAESD`=0；**`MOSS` 93 命中全是 `moss-image` 撞名**（vpipe 自有 MOSS-Image 模型，与 HF 的 MOSS bridge 无关）。**本轮无实验，仅知识同步（磁盘 14 GiB < 15 GiB 阈值；build 130 对新增面全零命中）。P168 继续守；无新增 P 编号（P213 社区 VAE/degrid 簇扩到「端侧 NPU / 小文本编码器」，P214 sd.cpp 口径补 3 条）。**

**第 100 轮 · 2026-12-24 01:00 深度学习槽 · 判决**：上游 **第 16 个连续静默槽**——`main` HEAD 仍 **`62358c9a`**（`pushed_at` 与 R98/R99 **逐字相同** `2026-12-22T11:36:49Z`，commits 首条即它），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 21 个 release 静默日**），`compare/v0.1.130...main` **ahead_by 4 / behind_by 0**（4 条与 R98 逐条同），open PR **0**，**star 313（+3 vs R99=310；`updated_at 2026-12-23T16:26:40Z` 仅 star 抖动，`pushed_at` 才是判活口径）**，fork **31**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 `updated_at 2026-11-16T09:12:21Z` 与 R83–R99 逐条一致）。**卫星仓本轮是真增量**：sd.cpp **12-23 一天 8 条**（H3/量化相关见 K781），LightX2V **12-23 两条但均非 H3**（`#1870` Wan2.2 首尾帧共用权重 / `#1871` LightMusic LoRA YingMusic-SVC），ModelScope **第 13 槽零变化**（31 files / **75,804,462,395 B**，与 R98/R99 逐值同）。**本轮是「卫星仓 H3 化 + HF 社区 latent/VAE 二创潮」槽，无本地实验**（磁盘仅 **14 GiB < 15 GiB 阈值**；且无本机可跑的 ★★★/★★：P168 等 release、P211 等 build 131、P212 需 1.5 GiB VAE 件磁盘不够）。增量 **5 条**（K780–K784）：① ★ 主仓第 16 槽 + star 313（K780）；② ★★ **sd.cpp 12-23 八条**——`#2698` **Vulkan SageAttention + INT8 attention**（约 30 文件）、`#2692` **Vulkan attention/BF16/INT8 GEMM for video sampling**（含 `modulate_convrot.comp` + `residency_reclaim.cpp`）、**`#2683` H3-Image 后端默认改 2048×2048 + `--segmented-compute`（R98 K770 记的 open PR，本轮已并入 `4d6d662a`）**、`#2699` **fused CUDA ConvRot LayerNorm 负方差 clamp**（单文件 `convrot_kernel.h`，与本机 P204 量化读侧同族）、`#2682` 小 Klein 3 + 裸 TAESD 张量名、`#2661` SeedVR2 单帧 VAE 走 2D conv（K781）；③ ★ **LightX2V 12-23 两条均非 H3，但 open PR `#1872` 「opt-in FP8 attention for MiniMax-H3 on RDNA4」是 H3 相关**（K782）；④ ★★ **HF 社区二创潮**：`anyMODE/minimax-h3-fl2va-turbo-8step`（7 个 8 步 CFG=1.0 Turbo LoRA + `minimax_h3_video_vae_degrid_r4_fp16` 5.2 GB「去网格」VAE）、`kabcnd/Kenzan-MiniMax-H3-Image-20B-PinGrid-GGUF`（sd.cpp/Apple Silicon 16GB 的 Q3_K/Q2_K GGUF）、`BobMcoy/Minimax-H3-Temporal-Latent-Upscaler`（ComfyUI 节点包 + 微调原生 4× 时间潜空间上采样 V3）、`ibyteohdear/MiniMax-H3-Pruned-DMD-FL2VA-Turbo-Fused`（DMD 融合）——**均待复现**（K783）；⑤ ★ **ModelScope 第 13 槽零变化**（K784）。本机复核：`build 130` / dylib **80,414,400 B** / feature 锚定 **75** 不变；`segmented-compute`=0、`degrid`=0、`PinGrid`=0、`Vulkan`=0（sd.cpp/社区件全非 vpipe 面）；`Klein` 26 / `TAESD` 2 / `sage_attn` 53（本机已有，但非 H3 Turbo/degrid 通路）。**本轮无实验，仅知识同步。P168 继续守（release 第 21 静默日）；新增 P213（社区 latent/时间上采样 + degrid VAE 挂载判据，P205 延伸，待复现）/ P214（sd.cpp `#2683` H3-Image 默认 2048² + `#2699` ConvRot clamp 的上游口径更新，等 build/复现）。**

**第 99 轮 · 2026-12-23 03:00 03:00 补偿槽 · 判决**：上游 **第 15 个连续静默槽**——`main` HEAD 仍 **`62358c9a`**（`pushed_at` 与 R98 **逐字相同** `2026-12-22T11:36:49Z`，commits 首条即它），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 20 个 release 静默日**），`compare/v0.1.130...main` **ahead_by 4 / behind_by 0**（4 条与 R98 逐条同），open PR **0**，star **310（持平）**，fork **31**，issue **14**（集合与 `updated_at 2026-11-16T09:12:21Z` 与 R83–R98 逐条一致）。卫星仓：sd.cpp 12-22 一天 **7 条**（`#2649` 只映射需要的 model-file 范围 / `#2686` 内存压力下预取与传输重叠 / `#2687` read-ahead / `#2680` wav2vec2 Metal / `addada67` server 默认端口 8368；`#2688`/`#2679` R98 已记），LightX2V **`40f0ea7c` 与 R98 逐字同**，ModelScope **第 12 槽零变化**（31 files / 75,804,462,395 B）。**本轮是「autotune 与噪声底」槽：4 臂零下载实跑（约 6 min）**。增量 **5 条**（K775–K779）：① ★ 主仓第 15 槽 + sd.cpp 7 条 + LightX2V/ModelScope 静默（K775/K776/K777）；② ★★ **HF 新件 `indhic-ai/MiniMax-H3-CrispVAE`**（12-22T18:50Z）：**从 NVIDIA 24 层 Sol-H3-VAE 起步的 decoder-only 微调**（+ clip-wide anchor + detail head，对着 36 层 H3 VAE 训练），int8 件 **1.557 GiB**，自述 RTX 5090 上比 tela 分块 INT8 的 36 层快 **2.2–2.4×**；**与本机 `vae_fast` 通路同基座**（本机串明写 24 层 ViT / windows 5 latent frames / from StreamRender-H3），但**件头结构不符**：顶层是 `blocks.`(480)/`detail.`(57)/`anchor.`(16)/`tap_gate.`(4)/`tap_up.`(4)/`norm_out.`(2)，**没有本机期望的 `decoder.conv_pre`/`x_embedder`/`proj_out`**，且 scale 形态是 **per-output-channel 标量 F32 `[N,1]`**（本机只有 `token`/`token_plain` 两档）⇒ 登记 **P212**（K778）；③ ★★★ **四臂实跑：`autotune` 管耗时不管像素** —— A×2 开 / B×2 三处 `false`，**960×544 原生分辨率 6 帧全部 `max=0`**（含 A1 vs A2 / B1 vs B2 / A1 vs B1），PCM **100.00% 逐样本同**（B1 vs B2 有 2/104000 差 1 LSB）；耗时侧 `gemm autotune` **5018/5009 ms → 0/0**、首帧前 **5192 → 173 ms**、墙钟 **87/88 → 82/83 s（−5.7%）**（K779）；④ ★★★ **同轮 residency 块数浮动（30 vs 32 of 50）而像素仍逐位相同** ⇒ **修正 R86 K686 / R87 K692 / R93 K728 的因果归属**：「驻留块数浮动 ⇒ 数值路径变」**既不充分也不必要**，噪声底必须每轮现场量、不能拿块数当解释（K779）；⑤ ★★ **补齐 R98 漏读的 H3 新节**：pin 的 `pin_frames`/`pin_steps` 语义与 PSNR 表（不 pin 22.2/25.3 → 全程持住 32.2/32.0 → 2/8 只剩 29.2，FL2VA 从词生成 10.0 → 32.8 → 16.3）、`soundtrack_latent` iport 19「每步干净」、`video_attention_pins: chunk` 的代价（244 vs map alone 220 s）、`controlnet_scales` 与 several-controls 的量化（none 0.06/0.42 → d0.3+e0.7 0.24/0.71，87.0 s）、pixel-upscale 六档表（**u8 帧栈 27.6 GB vs f32 44.6 GB**）、second-pass 的 `init_audio_latent` 判据与 0.64 起的 32-px 网格伪影。**本轮跑了实验**（K779 四臂，`logs/r99/*.log|.done`、`logs/r99/frames-full/`、`logs/r99/pcm/`、`scripts/r99_autotune_ab.sh`、`pipelines/r99-{A-on1,A-on2,B-off1,B-off2}.vpipeline`）。**P168 继续守（release 第 20 静默日）；新增 P212（CrispVAE 结构判据，等确认 loader 对未知键的行为）。**

**第 98 轮 · 2026-12-23 01:00 01:00 主槽 · 判决**：上游 **第 14 槽后首次大推进**——`main` HEAD `2d1b8b16` → **`62358c9a`（committer 2026-12-22T09:55:20Z，200 文件 / +70,492 −442）**，release 仍 **`v0.1.130`**（**第 19 个 release 静默日**，落后 **4** 提交），open PR **0**，fork **31**，star **310（持平）**，issue **14**（集合与 `updated_at` 与 R83–R96 逐条一致）。**本轮是「Spark-Attn / video attention map / refine 网格」三条 H3 主线的首次实读 + P210 四臂实跑槽。** 增量 **14 条**（K761–K774）：① ★★ **主仓第 14 槽推进**（K761，含 HEAD 时间口径修正：author 12-15 vs committer 12-16 差 20 h）；② ★★★ **Spark-Attn 是「改块的定义」而非「改阈值」**——Reblock（Q 在 K 的二阶矩下比、K 在 Q 的二阶矩下比、递归二分到块容量、V 跟随 K）+ Top-k（10%，**无 local band**）+ Reweight（每块一个 `AK/AV/LM` term，`LM` 即该块有效 key 数的熵，在 q=a 处精确）（K762）；③ ★★ **Spark vs Sol 的定量**：合成数据 4.6×/6.1×，**stack 内真片段 Spark 反而比 Sol 慢**（248 s vs 163 s）但 PSNR 21.3 vs 13.9 dB ⇒ **慢而准 vs 快而糙**；`spark_min_tokens=8192` 是隐性 total-dense 开关（本机 960×544×24帧 ≈ 6.3k 行达不到），`spark_dense_steps=-1` = ⌈steps/5⌉，与 `sol_attn` 同真是 **build 期 fail_config 硬拒**（K763）；④ ★★★ **Sol 的 local band 在 map 下量的是 gathered keys** ⇒ 远参考组被 gather 到旁边就「读成近」（K764，「参数语义随布局漂移」）；⑤ ★★★ **video attention map 五键 + 三条硬判据**（双向是硬要求 / pin `all` 与 `chunk` 的 PSNR 26.6 vs 27.7 dB 但语义相反 / 与 VDN·TaoMate 互斥）（K765）；⑥ ★★ **能力协商是静默降级**——旧 host 忽略 map 键跑 dense、TP peer 老则它那批 head 跑 dense 而**不报错**，且两路部分和舍入 3.6e-3–6.3e-3 正好掩盖「一半 head 跑 dense」（K766，**第 9 类静默失效位「能力协商静默」**）；⑦ ★★ **refine 走 adapter 自己网格**（`minimax-h3-second-pass-grid/1`：Flash 8→3 from 0.8349 / Pika 6→3 from 0.8 / AnyFlow 4→2 from 0.9），代码侧 `RefineContract{kRefused,kGrid,kReplaced}` + 二次 pass 换 RNG 流 `0x72656e32`（K767，**修正 R85 K668 的推断**）；⑧ ★★ **本机 build 130 对以上全部零命中**（`spark_attn` 7 命中全在 `dsv41_spark_attn` 撞名；`video_attention_*` 5 键 0；mesh/gaussians/depth-anything/person-reid/sapiens2 全 0；feature 号仍 **75**）（K768）；⑨ ★★★ **P210 四臂实跑的判决**（K769，见下）；⑩ ★★ sd.cpp 一天 6 条含 `#2688` **BF16 SwiGLU + indexed modulation 扩到 Vulkan**、`#2679` 可恢复分配重试；open PR `#2683` H3-Image 后端默认 2048²（自述检查点工作区间 **4–20 MP、最小面积 4,194,304 px**）而**本机默认 0 = 仍按请求尺寸**、`#2662` 写 ComfyUI 格式 INT8 ConvRot（与本机 P204 读侧成对）（K770）；⑪ ★★ **HF Residual Forecast + ComfyUI ForecastCache 同族**（残差**外推**、**音视频分流**）⇒ **本机 MotionCache 是「复用上一残差不区分流」的上一代**（K771）；⑫ ★★ AX8860-1222 把 **尾帧亮度阶跃 −7.69 → −0.09** 与 **`T_ltx = 17/32/47`** 记成 17 帧周期的**第 4 个独立来源**（K772）；⑬ ★ LightX2V 3 条全 refactor 无 H3、ComfyUI `#17988 spark-attn` 已 closed（K773）；⑭ ★★ **新量化形态第 11 族「块浮点」**（Tensix `bfloat8_b` / `bfloat4_b`，PSNR 21.687 / 18.881 dB，未在硅上跑过）（K774）。**本轮跑了实验**（P210 A/B/C/D/E 五臂，零下载约 5 min，`logs/r98/*.log`、`~/AI-Models/vpipe-workspace/out/r98-*.mp4`、`pipelines/r98-*.vpipeline`、`scripts/r98_p210*.sh`）。**✅ P210 结案（本机结构性不可跑）；新增 P211（Spark / 注意力图的读侧判据，等 build 131）；P168 继续守（落后 4 提交）。**

**P210 判决（K769，四臂）**：**`keep_loaded` 在本机两条路都不可达 ⇒ 「进程内 DiT 热态交接」结构上不存在。** ① 臂 A 单生成 rc0 **87 s**，日志已给根因 `keep_loaded is not taken -- the DiT's blocks stream on this box for want of room`；② 臂 B 同图两个 `generate-video`（都 `keep_loaded=600`）rc0 **167 s**，**5 个 clock domain、两臂落同一 domain 并行**（denoise PROGRESS 逐对交错 0.2–0.9 s）、**bake×2**、`kept`=0、residency 止于 **16 / 8 of 50 块**；③ 臂 C（`VPIPE_H3_STREAM=0`）⇒ 计划 `-> PRELOAD`、**`keep_loaded` 被采纳**（"not taken" 行消失），但立刻 `not enough memory for a 6320-row forward`（要 ~1993 MB scratch）；④ 臂 D 9 帧（3714 行）/ 臂 E 5 帧 384×640（566 行）**仍 OOM**（`GPU working set needs ~1694 / 1213 MB, has ~0 MB`）⇒ **PRELOAD 下 scratch 恒为 0，压小形状救不回来**。源码判据：`_h3_may_keep = _keep_loaded>0 && !bounded && …`，`bounded = plan.stream && stream_blocks`，**本机 `footprint 21 GB + 8 GB headroom` 永远判 STREAM**。**副作用**：修正 R97 对 P207 的根因归属——R97 的串行臂日志同样有两条 `keep_loaded is not taken`（`r97-rebake-serial.log:138,189`），即 R97 的「CLI 不可达」一半是调度、一半是本机内存形态，R97 只报了前者。

---

## 0.1 本机能力实测快照（2026-12-13 · 探活脚本 `scripts/p188_flag_probe.sh`）

> 口径说明：**「有标志」≠「有实现」≠「本构造生效」**。下表按三级判，第三级（reject 串）此前从未做过，是 K642 的教训。

| 标志 / 能力 | `--help` | dylib 符号（下划线形态） | 本机构造是否生效 | 实测输出 |
|---|---|---|---|---|
| `--gpu-info` | 有 | `VPIPE_NO_MATRIX_CORES` 1 / `VPIPE_FORCE_MATRIX_CORES` 1 | ✅ | `matrix_cores:true`，gate 三连（apple10 / macOS≥26.2 / 两个 env 均 false）；**0.03–0.09 s**，3 次稳定 |
| `--list-views` | 有 | `views` 17 | ✅ | **恰好 3 个**：`preview` / `compare-image` / `create-mask` |
| `--list-models` | 有 | — | ✅ | **222 行 / 33 家族**：model 144 + supplement 76 + dataset 2；Top5 = MiniMax 62 / Qwen 56 / DeepSeek 15 / Gemma 11 / Qwen-Image 10 |
| `--gpu-thermal [MS]` | 有 | `os_thermal_state` 1 | ✅ | **一次性 JSON（不是流式）**：`verdict/window_ms/clock_mhz/ceiling_mhz/gpu_active_pct/temp_c/gpu_power_w/os_thermal_state` |
| `--plugin PATH` | 有 | — | ✅ | 无参 → `vpipe: --plugin needs a path`（exit≠0） |
| `--wired-pool-mb` | 有 | `wired_pool_mb` 4 + **`wired_pool_mb: rejected -- no model manager in this build`** | ⚠️ **本构建可能被拒** | 未跑（需 model manager）；见 P178 前置 |
| `--swap-allowance-mb` | 有 | `swap_allowance_mb` 3 + **同款 reject 串** | ⚠️ 同上 | 未跑 |
| `--memory-cap-mb` | 有 | `memory_cap_mb` 1（**无 reject 串**） | 待测 | 未跑 |
| `--ssd-streaming` | 未见 | `ssd` 186（**全为 dflash.metal 内联元数据，属撞名**） | ❓ | 见 P182 |

**两条硬口径**：
1. **连字符标志在 dylib 里存成下划线**——`grep "gpu-thermal"` 恒 0 是假阴性（R80 坑①）；
2. **`--gpu-thermal` 只看 `verdict` + `os_thermal_state`**，`clock_mhz` 是瞬时采样（空载 619–1598/1620 跨度 2.6×，R80 K643）。

**第 95 轮 · 2026-12-22 01:00 01:00 主槽 · 判决**：上游 **第 13 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 17 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **310（+1，R94=309）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`）。**但两个卫星仓本轮都推进了，且都是纯 H3**：sd.cpp `f5917dd2`(12-20) → **`e368242a`（12-21T16:15Z，`#2676` perf optimize MiniMax H3 + CUDA kernel fusion，25 文件）**，LightX2V `a013679e`(12-18) → **`29ba2b3b`（12-21T12:06Z，含 `#1848` perf(minimax-h3) multi-GPU + VAE decode，约 1200 行 / 60 文件）**；**本机 Metal 侧零对应**（`indexed_modulation` 0 命中、`fused_adaln` 0 命中）。**本轮是「P206 AdaLN bake 预算三态」槽：9 臂真实 H3 生成（960×544，24 帧，4 步，seed 6，零下载，约 12 min）。** 增量 8 条（K735–K742）：① ★ 主仓第 13 槽（K735）；② ★★ **sd.cpp 首条纯 H3 提交但全在 CUDA 面**——`#2676` 引入 `indexed_modulation`（6 张调制表移出 projection 链，让 CUDA 在 quantizer/epilogue 行查表），`minimax_h3.hpp` +92/−32（K736）；③ ★★ **LightX2V 一日 5 条、含 Triton `fused_adaln`**（行索引查表 + rsqrt RMSNorm + AdaLN + residual gate 融成一个 kernel）与 `video_vae.py` 的 `fused_qk_norm_rope`/`fused_silu_mul` 注入点；其 `scheduler._make_schedule` 改成「CPU fp32 造 σ → 移位 → **再查严格下降**」（K737）；④ ★★★ **`VPIPE_H3_ADALN_BAKE_MAX_MB` = 「表 MB vs 预算 MB」硬比较**：4 步需 **64 MB**（7 行），`100/1024/4096` 全过、`1` 不过；**被拒 fail-soft**（`AdaLN not baked … running the projections per step`，rc0 照常出片）（K738）；⑤ ★★★ **烘焙不改像素**：不 bake（B/C）vs bake（A）**8/8 帧 `max=0`**、mp4 同 **441,238 B**，只快 **111 s → 102 s（8.7%）**；且 **`footprint` 行是准入预指示器**（`21 GB / less 12 GB` = 过；`34 GB / less 0 GB` = 不过）（K739）；⑥ ★★ **`VPIPE_H3_REBAKE` 单次 pipeline 内不可观测**（无「上一次烘焙」可留，`kept from the last bake` 不 emit）（K740）；⑦ ★★ **同配置离群臂必须复跑**：F（预算 1024）一次跑出 mean 6.8–7.5，F2 同配置复跑 `max=0` ⇒ 一次性路径分叉而非效应（本会话噪声底 **0**，A/A2/A3 三跑全同）（K741）；⑧ ★★ **纠正 R94 K734 的 ①**：`36shui6gao/…_V2` 与 `SOLRICKS` v1 的 **`lfs.oid` 完全相同**（`043e5a48…`）⇒ **同一个文件的改名**，不是新 latent upscaler；判同件读 `lfs.oid` 不读版本号（K742）。**本轮跑了实验**（P206 9 臂，`logs/r95/*.log`、`~/AI-Models/vpipe-workspace/out/r95-*.mp4`、`report/snapshots/r95/p206-adaln-bake-verdict.json`、`scripts/r95_adaln_bake.sh`）。**✅ P206 结案；新增 P207（多生成进程内验 REBAKE）；P205 的判据 ① 作废；P168 继续守。**

**第 96 轮 · 2026-12-22 03:00 03:00 补偿槽 · 判决**：上游 **第 14 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 18 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **310（持平 R95）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`）；ModelScope 第 **9** 槽零变化（31 blobs / **75,804,462,395 B**，(Name,Size,Sha256) 全量 diff 为空）；**sd.cpp 再推进一条** `e368242a`(12-21T16:15) → **`b76a6c3a`（12-21T17:21Z，`#2678` Kandinsky ImageSR 2.0 Flash + creativity presets，7 文件 / +255−50）**；LightX2V 与 valtz 未动。**本轮是「Kandinsky ImageSR 2.0 本机首跑」槽：8 个成功臂 + 6 个拒绝臂（单图输入、零生成、约 4 min 计算 + 约 5 min 下载 11.7 GB）；P171 结案。** 增量 9 条（K744–K752）：① ★ 主仓第 14 槽 + ModelScope 第 9 槽 + valtz 静默（K744）；② ★★ **sd.cpp `#2678` 把 ImageSR 拆成 4B / Flash 2B 两家族**——Flash 靠 `visual_transformer_blocks.0.self_attention.qkv.weight` 存在判族、有 `bridge.weight` 残差桥、**47 层**、`flash_window=31`（K745）；③ ★★★ **KSR 在本机 build 130 真跑通（P171 结案）**：50 blocks × 2560 → **7554 MB held**、`GEMMs on the matrix cores`；x1(768²,3.6 s)/x2(1536²,13.9 s)/x4(3072²,57.0 s) 全 rc0；**creativity→timestep 与 `model_index.json` `one_step_t_by_factor{x1:0.05,x2:0.15,x4:0.244}` 逐值吻合**（K746）；④ ★★★ **这条流的噪声底 = 0 且是逐位相同**——A/A2 两跑 **sha256 完全相同 `8ab77feb…`**、字节同 2,860,505、`max=0`；与 H3 视频 1.6–2.0 形成「噪声底是模型×流属性」的硬对照（K747）；⑤ ★★ **KSR 两种失败位**：越界参数（`creativity=9`/`upscale_factor=3`/`overlap=0.95`）= `invalid config: … skipping initialize/process`（14–24 ms、无 png、rc0）；非法 `timestep=0.16` = initialize 期 ERROR 并列出 26 个合法值（K748）；⑥ ★★ **4B INT8-ConvRot 单文件放进 bundle/transformer/ 即跑通**：held **7554→3809 MB（−49%）**，x2 仍 14.6 s，像素 `mean 0.313 / p99 3 / max 58 / 22.7% 变`（K749）；⑦ ★★ **Flash 2B 两条路都堵**——目录直指报「不是 bundle」，补齐 model_index+vae+config 后报 **`relayvsr: … weight has no scale`**（K750）；⑧ ★★ **坑：`hf_dir` 写注册表名 → 41 ms 空跑 rc0 + `inert=0`**，改 `./models/...` 立刻 45 s 出图 ⇒ **KSR 的 `hf_dir` 不做 registry 解析**（与 `lora` 相反，K751）；⑨ ★★ HF 官方域名本轮 `000`，`hf-mirror.com` 唯一通道（能读 `x-linked-size`、`-r` 分段读 header 可行）；KSR 生态压力表（17,170 dl / 1,484 likes）与三个社区 SR repack 待复现（K752）。**本轮跑了实验**（P171 8 成功臂 + 6 拒绝臂，`logs/r96/*.log` 14 份、`/tmp/r96/img/*.png`、`report/snapshots/r96/p171-ksr-verdict.json`、`scripts/r96_ksr.sh` 等 5 个脚本、pipeline 13 份）。**✅ P171 结案；新增 P208（Flash 2B 读侧判据）；P168 继续守。**

---

## 0. 版本基线（2026-12-12 实测，非引用）

**R115 实测（2026-12-30 03:00）**：已装 App **build 130**（`--version` = `0.1 (395c86f*0)`，dylib `libvpipe.0.dylib` = **80,414,400 B**，与 R96 逐字节同尺寸）；`main` HEAD = **`b1b27b5b`**（`pushed_at 2026-12-24T18:21:45Z`），release = **`v0.1.130`**（tag `395c86f5`，仍落后 main **5** 提交 ahead_by 5）；star **322** / fork **33** / open issue **22**（最新 #70，集合 #61–#70 不变，更新 12-27）/ open PR **0**；本地源码树与 R109 同（未换二进制、未升级）。**第 3 同签名槽，逐项与 R114 持平**（R114 记的 star 322 / fork +1 本轮不变）。

> **R114 实测（2026-12-30 01:00）**：已装 App **build 130**（`--version` = `0.1 (395c86f*0)`，dylib = 80,414,400 B）；`main` HEAD = `b1b27b5b`（`pushed_at 2026-12-24T18:21:45Z`），release = `v0.1.130`（tag `395c86f5`，ahead_by 5）；star 322 / fork 33（+1）/ open issue 22 / open PR 0；本地源码树与 R109 同。基线逐项与 R108–R113 持平（仅 star +1 / fork +1）。

| 位置 | 值 | 证据 |
|---|---|---|
| 已装 App | **build 130**（2026-12-13 00:45 装好并验收；**R105 仍为 130**（HEAD `b1b27b5b`、release `v0.1.130`/tag `395c86f5`、star 318 全不变，`silent_slot_check` SILENT_SLOTS=2 NORMAL），release 第 **26** 静默日；`--version` = `0.1 (395c86f*0)`，dylib 80,414,400 B 与 R96 逐字节同尺寸；**lacks all of `62358c9a`'s H3 surface** —— `minimax-h3-{pins,pixel-upscale,several-controls,control-beside-conditions,second-pass,video-attention}/1` 六个 feature 号 + `pin_frames`/`pin_steps`/`controlnet_scales`/`video_attention_pins`/`spark_min_tokens` 五个键，**R99 逐串全 0**） | `Info.plist CFBundleVersion = 130`；`Helpers/vpipe --version`；`strings -a libvpipe.0.dylib` feature 号仍 **75** 个（与 build 130 基线一致 ⇒ 未换二进制） |
| `v0.1.110` tag | `9db5dd7` | `git ls-remote --tags` |
| `v0.1.130` tag | **`395c86f5`**（提交 2026-12-08T07:33Z，发布 2026-12-10T09:35Z）——**R103 仍是最新 release**（**第 24 个静默日**；`b1b27b5b`（12-24）后 release 已落后 **5** 提交，ahead_by 5） | `releases?per_page=2` 实读（只有 v0.1.130 / v0.1.110 两条） |
| `main` HEAD | **`b1b27b5b`（committer 2026-12-24T11:25:08Z，100 文件）**——**R102 打破 17 槽静默、R103 续静默**（`pushed_at 2026-12-24T18:21:45Z` 与 R102 逐字同）；三主题：**SeedVR2 `seedvr2-upscale`**（K791）/ **SAM 3 + Sapiens 2 `segment`（`vpipe.segments/1`）**（K792）/ **Muse Glimmer 1.5 30B VLM**（K793）；**比 release 新 5 个提交**（`4dcea1d6`/`e4c67b68`/`2d1b8b16`/`62358c9a`/`b1b27b5b`，`compare/v0.1.130...b1b27b5b` ⇒ ahead_by 5）。**口径**：HEAD 一律记 committer | commits API + compare API |
| 本地源码树 | **`repo/vpipe` @ `d72c22f`（2026-11-20，落后 main **17** 个提交，只作旧档）**；**`/tmp/vpipe` 已被系统清空（R89 实测 no such file）** ⇒ R98 起源码静态核对改用 **GitHub contents API 按 `?ref=62358c9a` 直取单文件**（本轮实读 `docs/MINIMAX-H3.md` 328,469 B、`spark-attention.h` 8,274 B、`generate-video-stage.cc` 9,839 行、`spark_attn.metal` 920 行等），比克隆稳（212 MB 克隆会被 SIGTERM） | `git -C repo/vpipe log -1`；`api.github.com/repos/.../contents/<path>?ref=` |
| appcast | 3 条目（130 / 110 / 109），`sparkle:shortVersionString=0.1`，Ed25519 签名内嵌 `sparkle:edSignature`，deltas `130←110 / ←109 / ←104` | `appcast.xml` 4,980 B |
| 110 与 130 之间 | **无任何中间 release** | releases API（27 条全枚举） |
| GitHub | star **321（R108 实读，+2 vs R107=319）**（`pushed_at 2026-12-24T18:21:45Z` 才是判活口径） / fork 32 / open issue **22**（R108 新增 #70 Metal/Qwen pipelined decode，非 H3；原 14 条 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` + #61–#67 + #70，`updated_at` 最新 `2026-12-27T16:33Z`） / open PR **0** / **无 docs 站**（`has_pages:false`） | repos + issues + pulls API |
| dylib 旋钮面 | **`VPIPE_H3_*` = 78 个**（13 `NO_` / 9 `VVAE_` / 5 `ANE_` / 4 `TP_` / 3 `LORA_` / 3 `FVAE_` / 3 `AVAE_` / 2 `TUNE_` / 2 `TRAIN_` / 2 `NOISE_` / 2 `MMA_` / 26 单件；诊断类 13）；**`TP_BANDS`/`TP_LAG` 跨 5 族共享**（FIBO2/FLUX3/H3/KREA2/MAGI2）+ 无前缀通用三件 `VPIPE_TP_WHOLE_READ`/`_TRACE`/`_FAKE` | R82 K650/K651（`strings -a` 全量 `sort -u`） |
| **dylib feature 号面** | **build 130 = 75 个（R99 用锚定正则 `^[a-z][a-z0-9._-]*/[0-9]+$` 复算仍是 **75**） / build 110 = 37 个**（正则 `^[a-z][a-z0-9._-]*/[0-9]+$` + `sort -u`；R83 报的 57 是**正则口径不可比**的旧数，见 K673 坑③）；**H3 侧 8 个**：`minimax-h3-parts/1`、`minimax-h3-keyframes-with-references/1`、**`sigmas-as-run/1`**、`h3-attn-tile/1`、`h3-dit-route/1`、`h3-vvae-tile/1`、`h3-vvae-c3/1`、`tensor-parallel-pi-h3/1` | **R83 起（K658）**是最短判据，比逐词 grep 可靠；**R84 修订（K669/K673）**：数量必须连正则一起写，否则跨轮不可比；`sigmas-as-run/1` 是 110→130 的新增项。**R85 再修正（K679）：真值 76 个，R84 的 75 漏了 `h3-dit/1`（dylib 里尾随空格）**；H3 侧仍 **8** 个。**R99 补**：不锚定时会数出 **132**（长串中间的片段也被切出来）⇒ **锚定 `^…$` 是唯一跨轮可比口径**（K775） |

**第 94 轮 · 2026-12-21 03:00 03:00 补偿槽 · 判决**：上游 **第 12 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 16 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **309（持平 R93）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`）。**三卫星仓本轮全静默**：sd.cpp `f5917dd2` / LightX2V `a013679e`（15 open PR 与 R93 同集合）/ valtz `a4e51d23` 均未动。**本轮是「P183 余五旋钮结案」槽：6 臂真实 H3 生成（960×544，24 帧，4 步，seed 6，零下载，约 12 min）+ 1 次基线重复量噪声底。** 增量 5 条（K730–K734）：① ★★★ **P183 余五注意力旋钮一次结案**——`NO_ATTN_NAX=1` **135 s（+32%）** 且改像素（mean 8.4–9.4）= **NAX 是本机默认 attention 快路**；`FUSED_ATTN=1` 改像素（mean 10.1–10.7、max 147–169）但不改速度；`ATTN_BQ` / `FVAE_NO_NAX_ATTN` / `NO_ATTN_TILE_AUTOTUNE` 在本 config **8/8 帧 max=0 全同、墙钟差 ≤2 s = 无观测效应**（K730）；② ★★ **本轮噪声底 = 0**（A2≡A 帧全同，与 R93 的 1.6–2.0 不同 ⇒ 必须每轮现场量），且六臂 sha 全不同但 B/D/F 解码帧逐位同 = **同像素≠同文件第五+次**（K731）；③ ★ 主仓第 12 槽 + 三卫星仓 + ModelScope 第 7 槽全静默（K732/K733）；④ ★★ **HF 社区 12-20 三枚第三方 repack**：3D 卷积潜在上采样器 `minimax_h3_latent_upscaler_3d_fp16_V2`（690 MB，322 张量全 F16）、`Xylolabs/MiniMax-H3-Image-NVFP4`（12.5 GB，量化基准 **W4A16 PSNR 17.2 dB > W4A4 16.5 dB**、provider 方差 ~2 dB）、`EveX3X/Minimax-H3-mixed-nvfp4-3step-fused`（15.2 GB），**均待复现**（K734）。**本轮跑了实验**（P183 余五旋钮 6 臂 + 基线重复，`logs/r94/*.log`、`~/AI-Models/vpipe-workspace/out/[A-F]-*.mp4`、`report/snapshots/r94/p183-rest-verdict.json`、`scripts/r94_p183_rest.sh`）。**✅ P183 全部结案（Sol 三键 + NO_STEEL + 余五旋钮）；P168 继续守；新增 P205（社区 latent upscaler / NVFP4-Image 待复现）。**

**第 93 轮 · 2026-12-21 01:00 01:00 主槽 · 判决**：上游 **第 11 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 15 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **309（+1，R92=308）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`，与 R83–R92 逐条一致）。**卫星仓首次有动作但全不可复现**：sd.cpp `da36a8e1`(12-19) → **`f5917dd2`(12-20T15:35Z)** 12 条全在 AMD/HIP/Vulkan/server（`#2673` HIP Sage+INT8、`#2665` Vulkan BF16、`#2672` eager-load）；LightX2V HEAD 仍 `a013679e`；valtz 仍 `a4e51d23`。**本轮是 P183 首跑槽：5 臂（+1 中止）真实 H3 生成（960×544，49→56 帧，4 步，seed 6，零下载，约 13 min）第一次钉死 Sol-Attn 路由。** 增量 9 条（K720–K728）：① ★ 主仓第 11 槽（K720）；② ★ ModelScope 第 6 槽零变化（31 blobs / 75,804,462,395 B，Downloads **200,490**，+651）（K721）；③ ★★ 卫星仓 sd.cpp 12 条（K722）；④ ★★ **口径纠偏：L2V open PR 全集 99 条**，此前「20」是分页口径（K723）；⑤ ★★★ **Sol-Attn 真生效**：`sol_tau=1.0` kept **24.4/25.2/25.4%**、`1.5` kept **16.1/17.2/17.3%**，denoise **92→78→74 s**，整条 1.09×/1.14×——**4 步 turbo 短片段远低于文档 124 帧的 1.27×/1.40×**（K724）；⑥ ★★ `sol_threshold:exact` 同 tau 少 6 个点（**18.3%** vs diag 24.4%），tau 不可跨形态迁移（K725）；⑦ ★★ **`sol_key_block:48` 非法 ⇒ warn + 回退 64，照常出片**，与 `minimax-h3-model-config` 的「整 stage 丢弃」相反（fail-soft vs fail-hard，K726）；⑧ ★★★ **`VPIPE_H3_NO_STEEL_ATTN=1` 不关 Sol、不落 bf16**：kept% 逐值不变（24.4/25.2/25.2），但 wall **2 m 06 s → 7 m 21 s（3.5×）**、vae decode 104→293 s；trainer 侧那条 `steel flash attention is off` 推理不 emit（K727）；⑨ ★★ **噪声底第三次复现，且「六帧全同 + 字节全同 + sha 不同」**——A vs A2 六帧 `max=0`、同为 633,073 B、sha 不同 ⇒ **帧同 ≠ 文件同**（K728）。附带 HF 新件（K729）：两个 **int8_convrot 单文件 20.97 GB**（`36shui6gao/…-ref2va-pruned-zs05-int8-convrot`、`yichengup/…-tyc-zs05-ltxqnorm-int8-convrot`），header 933 张量 / 200 个 `comfy_quant` payload `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`，**待复现**，登记 P204（R92 的 P203 已占用于 pinned 占比列，本轮顺延）。**本轮跑了实验**（P183 首跑 5 臂，`logs/r93/*.log`、`out/r93/*.mp4`、`report/snapshots/r93/p-183-solattn-verdict.json`）。**P183 部分结案（Sol 三条 + NO_STEEL 语义）；P168 继续守；新增 P204（R92 的 P203 已占用，顺延）。**

**第 92 轮 · 2026-12-20 03:00 03:00 补偿槽 · 判决**：上游 **第 10 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 14 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **308（+1，R91=307）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新 `2026-11-16T09:12:21Z`，与 R83–R91 逐条一致）。**本轮是「P178 收尾」槽：3 臂真实 H3 生成（h3-t2v-turbo，544×960/120f/4步，约 16 min，零下载）证明 `VPIPE_WIRED_POOL_ENFORCE=1` 是「resource-plan 地板 vs wired pool 的提前硬拒（veto）」，而非把 residency 变硬上限。** 增量 5 条（K715–K719）：① ★ **主仓第 10 槽静默**（K715）；② ★ **ModelScope 第 5 槽零变化**（31 blobs / 75,804,462,395 B，`LastUpdatedTime=1795530999`=11-24）（K716）；③ ★ **卫星仓三头全未动**（sd.cpp `da36a8e1` / LightX2V `a013679e`，20 open PR 集合同 R91 / valtz `a4e51d23`）（K717）；④ ★★★ **P178 收尾核心**：臂 C（`--wired-pool-mb 12288` 无 ENFORCE）rc0 出片 res 24/50；臂 D（12288 + ENFORCE=1）rc0 出片 res 24/50（图装得下⇒不拒）；**臂 G（4096 + ENFORCE=1）rc1 无片秒级 VETO**，日志原文 `peak 5544 MB in phase 'decode' is beyond the 4096 MB wired pool ... refused rather than run with 1448 MB of it pageable. Set wired_pool_mb to 5544 or more` ⇒ **阈值=解码相位地板峰值 5544 MB（不是预载 34961 MB）**（K718）；⑤ ★★ **判据固化**：veto 用地板 peak 非账面 peak；同字节 ≠ 同视频第四次复现（C/D 同 1,401,884 B 异 sha）（K719）。**本轮跑了实验**（P178 收尾 3 臂，`logs/r92/p178-{C,D,G}.log`、`out/r92/p178-{C,D}.mp4`、`report/snapshots/r92/p178-enforce-verdict.json`）。**P178 内存口径全部结案；P168 继续守。**

**第 91 轮 · 2026-12-20 01:00 01:00 主槽 · 判决**：上游 **第 9 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 13 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **307（持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新 `2026-11-16T09:12:21Z`，与 R83–R90 逐条一致）。**本轮是「P178 运行期兑现」槽：用一次真实 H3 生成（h3-t2v-turbo，544×960/120f/4步，两臂各约 5 分钟，零下载）证明 `--wired-pool-mb` 真被 model manager 兑现，而非静默 no-op。** 增量 5 条（K710–K714）：① ★ **主仓第 9 槽静默**（K710）；② ★ **ModelScope 第 4 槽零变化**（31 blobs / 75,804,462,395 B，`LastUpdatedTime=2026-11-24`）（K711）；③ ★ **卫星仓增量均非 H3**（sd.cpp 前进至 `da36a8e1`：vulkan/AMD/VAE perf 系列；LightX2V HEAD 未动但新 open PR `#1845`/`#1844`——**`#1844` 是「不用 LoRA alpha 缩放 diff 权重」，与 LoRA 语义同族、待复现**；`#1834` MP4 faststart 仍 open；valtz 未动）（K712）；④ ★★★ **P178 核心**：默认 `wired pool 18431 MB of 22528 MB`；`--wired-pool-mb 16384` → **wired pool/wire budget 精确 16384 MB、residency 27→26 块、streaming 峰值 15269→14878 MB**；`swap_allowance_mb` 默认 **4096**；dylib 的 `no model manager` reject 串**真实生成时未触发**（→ 推翻 R90「运行时 reject 未验」的悬置，P178 由「可能被拒」升为「已证兑现」）（K713）；⑤ ★★ **坑**：A/B mp4 **同 1,401,884 B 但 sha256 不同**（`75c2ea53…`/`8f0711f8…`）⇒「同字节数 ≠ 同视频」，判 A/B 必须 hash（K714）。**本轮跑了实验**（P178 两臂，`logs/r91/p178-{A,B}.log`、`out/r91/p178-{A,B}.mp4`、`report/snapshots/r91/p178-runtime-verdict.json`）。**P178 核心解除（剩 env 三变量量化影响）；P168 继续守。**

**第 90 轮 · 2026-12-19 03:00 03:00 补偿槽 · 判决**：上游 **第 8 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 12 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **307（持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新 `2026-11-16T09:12:21Z`，与 R83–R89 逐条一致）。**本轮是「去重/纠偏槽」：把看板里挂了很久、被当作 ★★★ 待验的 P143 认回 K493（2026-12-05 已结案），并复算加强证据；唯一实跑是 P178 前置 CLI 探针。** 增量 5 条（K705–K709）：① ★ **主仓第 8 槽静默**（K705）；② ★ **ModelScope 第 3 槽零变化**（31 blobs / 75,804,462,395 B，repo `LastUpdatedTime=2026-11-24 14:36 UTC`）（K706）；③ ★ **卫星仓 HEAD 全未动，仅 LightX2V 4 个非 H3 open PR**（`#1843` 稀疏 attn 块下限 / `#1841` flux2 / `#1840` server / `#1838` 姿态预处理）（K707）；④ ★★★ **纠偏**：P143「RelayVSR 脉动」= `window−1=15` 设计产物，K493 已结案，本轮复算确认 B 峰锚 keyframe 组 index0、B/A=3.55×（grand）/4.99×（f_ratio）——**看板过期条目标记结案**（K708）；⑤ ★★ **P178 前置探针**：build 130 的 `--wired-pool-mb/--swap-allowance-mb/--memory-cap-mb` CLI 均接受、无 reject，`--wired-pool-pct` **非 CLI 标志**（env-only），运行时 reject 待真实生成验（K709）。**本轮无新生成实验**（P168 等 release、P191③ 缺 anyflow2 源码、P198 缺 TaoMate adapter、P143 已结案）。**P143 结案（← K493）；P178 部分推进；P168 继续守。**

**第 89 轮 · 2026-12-19 01:00 01:00 主槽 · 判决**：上游 **第 7 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-15` 只返 1 条 = HEAD 自身），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 11 个 release 静默日**，落后 3 提交），open PR **0**，fork 31，star **307（与 R88 持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 R83–R88 逐条一致）。**本轮是「P197 结案槽」：用「读源码 + 读 LMDB + 跑 prepare + 跑一次生成」四路证据，把挂了两轮的 registry 名 vs 磁盘布局一次钉死，并顺手推翻一条存进记忆的过强表述。** 增量 6 条（K699–K704）：① ★★★ **P197 结案**——`prepare-pika-h3-flex` 是「下载落地（`base/hf_path`）+ models-DB 登记」器，按 variant 名登记记录（`local_path` 指仓库根 + `local_subdir` 选子目录），**不建 `-fl2va/` 目录也不建软链**（prepare 两 stage 各打 `already registered ... Done.`、`ran 3.14 ms`、零下载；源码 `model-fetch-stage.cc:644 local_dir = base / hf_path`）（K699）；② ★★★ **修正记忆**——registry 名 `Pika-Labs/Pika-H3-Flex-fl2va` **确实能解析**（实测 `runtime LoRA '.../Pika-H3-Flex/fl2va/adapter.safetensors' -- 208 modules at scale 1`、contract `pika-flex-fl2va-v1`、`inert=0`），原文「解析到不存在目录」把**相对 `local_path` + 错 cwd** 误记成 registry 名不可用；绝对路径降为「cwd-无关保险」（K700）；③ ★ **`lora` 解引用全链 + 双 picker**（sandbox→literal file→resolve_model(registry key/目录)→记录 pinned 文件优先→裸目录多点名拒绝）（K701）；④ ★ **sd.cpp 12-18 三条新提交**全在 weights/residency/prefetch 子系统（`#2639` has_backing/matches_prefetch、`#2638` 减少 segment 间同步、`#2637` libc++ 修复），与 K686 噪声底同族、本机无复现（K702）；⑤ ★ **LightX2V open PR** `#1842`（LoRA default/bare A/B 键归一化——静默跳过 adapter，与「LoRA 换槽六项体检」同族）、`#1825`（Snake/SnakeBeta 融合含 `minimax_h3/audio_vae.py`）、`#1834` MP4 faststart 仍 open（K703）；⑥ ★ **主仓第 7 槽静默 + ModelScope 全量 diff 空 + 快照保存 bug 修复**（R87/R88 `ms-files.json` 存了 API 外壳，本轮摊平 `Data.Files`）（K704）。**本轮跑了实验**（P197 两段式，零下载约 1 min；产物 `logs/r89/p197-{prepare,gen-registryname}.log`，判决 `report/snapshots/r89/p197-verdict.json`）。**P197 结案；下一个最该跑 P198（taomate_kv 默认落盘验证，需先备 TaoMate adapter）或 P191 ③（零下载，build 130 可跑部分）。**

**第 88 轮 · 2026-12-18 18:20 03:00 补偿槽（延迟触发）· 判决**：上游 **第 6 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-16` 只返 1 条 = HEAD 自身），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 10 个 release 静默日**，落后 3 提交），open PR **0**，fork 31，star **307（+1，R87=306）**，issue **14**（集合与 `updated_at` 与 R83–R87 逐条完全一致）。**本轮是「第一个 audio 路径波形级实验」的槽：P202 结案，3 臂、零下载、约 2 min。** 增量 5 条（K694–K698）：① ★★★ **自定义 `audio_sigmas` 网格真改音轨波形**——臂 B meanAbs=26.680 / 98.8% 样本改变 / pearson=0.7797，而基线重复臂 A2 vs A **39,000/39,000 样本逐位同（噪声底=0，效应无穷倍）**；日志明确 `audio's sigmas as given [...]`（K694）；② ★★ **音轨噪声底=0 但视频帧噪声底=1/39**——跨流漂移判据不可互借（K695）；③ ★★ **换音频 σ 网格连 39 帧画面全改**（B vs A 0/39 帧同）——归入「换 σ 轨迹=换场景」家族第 4 入口（K696）；④ ★ **主仓第 6 槽静默 + star+1 + ModelScope 全量 diff 空**（K697）；⑤ ★ **卫星仓增量**：valtz 12-16/17 UI 提交、LightX2V #1839 RelayVSR 4090 offload、sd.cpp #2625 于 12-16 合并、托管 API 新增 480p/512p/1080p（均非 H3 模型层，仅生态背景）（K698）。**本轮跑了实验**（P202，3 臂，`out/r88/p202-{A,B,A2}.{mp4,pcm}`，判决 `report/snapshots/r88/p202-verdict.json`）。**P202 结案；下一个最该跑 P197（registry 名 vs 磁盘布局，零下载 1 min）。**

**第 87 轮 · 2026-12-18 13:17 01:00 主槽（延迟触发）· 判决**：上游 **第 5 个连续静默槽**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-15` 只返 1 条 = HEAD 自身），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 9 个 release 静默日**，落后 3 提交），open PR **0**，star **306（+2）**，issue **14**（集合与 `updated_at` 与 R83–R86 逐条完全一致；#60 于 12-10 关闭）。**本轮是「一次实验结掉一个 ★★★ 待验」的槽：P199 旁路审计结案，4 臂、零下载、2 min 40 s。** 增量 4 条（K690–K693）：① ★★★ **`lora_scale` 是继 `lora` 之后第 2 个在整 `minimax-h3-model-config` stage 被丢弃后仍存活的 LOAD-TIME 面**——臂 C（非法键 + scale=0）仍 `at scale 0`，且 C vs D（合法配置 + scale=0）**逐像素 6/6 帧 max=0**、字节同为 237,433 B（K690）；② ★★ **`states a sampling contract` 在 scale=0 时仍打印但契约不 LIVE**——「读到」与「生效」分离，`h3-denoise` 行才是运行期接管标志（K691）；③ ★★ **噪声底第二次独立复现**（A vs C `mean 1.71–2.23 / p99 6–8 / max 87–91` = K686 同量级），**「字节相同」不是逐位相同**（C/D 字节同但 shasum 不同）（K692）；④ ★ 上游口径 + **修正 K688**：LightX2V open PR #1834（`Enable MP4 fast start for Wan and MiniMax H3`）**是 H3 相关**，非 R86 写的「均非 H3」；sd.cpp HEAD `9496c7b7` 无新增（K693）。**本轮跑了实验**（P199，4 臂，产物 `out/r87/p199-*.mp4`，判决 `report/snapshots/r87/p199-verdict.json`，逐像素比较器 `scripts/r87_framecompare.swift`）。**P199 结案；无新 P 编号（P202 升为下一个最该跑）。**

**第 86 轮 · 2026-12-18 03:00 补偿深度学习槽 · 判决**：上游 **零代码增量**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-14` 只返 1 条 = HEAD 自己），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 8 个 release 静默日**，落后 3 个提交），open PR **0**，star **304**，issue **14**（逐条 `updated_at` 与 R83/R84/R85 **完全一致**——**R85 的配额口径缺口本轮补齐**，开工时 `rate_limit` 余 56/60）。**本轮是「一次实验换掉一个待验看板」的槽：P195 结案（六型 + 配对 + 五条校验），23 臂、零下载、约 24 min。** 增量 9 条（K681–K689）：① ★★ **`scheduler-select` 六型在 H3 上全部真算**，六张 6 步网格逐条落日志、互不相同（帧差 2.2–11.2，远超噪声底），且 **`karras`/`exponential` 末两点完全相同**（K681）；② ★★★ **H3 的步数只认 `generate-video.steps`**，`sched-select.steps=4` 被点名忽略并退回 6 步（K682）；③ ★★ **`audio_sigmas` 点数 = 步数 + 1**（7 点过、9 点/3 点被拒且**不产片**）（K683）；④ ★★ **五条校验全部 exit 0 照常出片**（非严格下降 / 末位非 0 / 起点 > 1 / 类型不在白名单 / 点数不等）（K684）；⑤ ★★★ **一个键非法 ⇒ 整个 `minimax-h3-model-config` stage 被丢弃**（`video_shift`/`audio_shift`/`condition_timestep` 全不生效、退回默认网格），**唯一幸存者是 `lora`**（LOAD-TIME 通路），这是「第 7 类静默位」的新形态（K685）；⑥ ★★★ **本机 H3 基线不逐位可复现**——`DiT residency 31 vs 32 of 50 blocks` 随空闲内存浮动，噪声底 **meanAbsDiff 1.6–2.0 / p99 7–9 / max 70–100**；R85 的「字节完全相同」是过强判据（K686）；⑦ ★★ **显式 `sigmas` REPLACE 采样契约**，并把 re-noise 退回 Euler（Pika 三态 → **四态**，优先级 `sigmas > contract > steps`）（K687）；⑧ ★ 上游两侧有增量但 vpipe 零：LightX2V `#1778` 已合并（12-16，+1144/−22，`model_cls=minimax_h3_edit`）、`#1828` 纯延迟优化；sd.cpp `#2632` on-demand DGL 下载 / `#2622` DGL metadata LoRA 抽取（K688）；⑨ ★ ModelScope 快照 (Name,Size) 全量 diff **为空**（K689）。**本轮跑了实验**（P195，23 臂，产物 `out/r86/*.mp4`，判决 `report/snapshots/r86/p195-verdict.json`）。**P195 结案；新增 P199 / P200 / P201 / P202。**

**第 85 轮 · 2026-12-18 00:48 深度学习槽（01:00 主槽）· 判决**：上游 **release 第 7 个静默日** —— `v0.1.130`（tag `395c86f5`）仍是最新，`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**，open PR **0**，star **304**（+1），issue 14（本轮 API 配额在开工时仅剩 4 次，issues 端点取列表时已耗尽，未取到逐条 `updated_at`——**这是本轮口径缺口，下轮补**）。**本轮是全实验室第一次真正「跑出片子」的深度学习槽**，增量集中在一处：**P194 结案 + 一条历史结论被推翻**——① ★★★ **Pika H3 Flex 的两个适配器本机早在 2026-11-14 就有**（`~/AI-Models/vpipe-workspace/models/Pika-Labs/Pika-H3-Flex/{fl2va,ref2va}/adapter.safetensors`，各 2,767,274,120 B / 5.2 GB 合计），**R84 记的「本机 0 字节 Pika 权重」是错的**（K675）；② ★★★ **P194 四条判据全部实测通过**：contract 接管（日志 `runs 6 steps on its own grid … "steps: 6" is not used while it is live`）、`VPIPE_H3_RENOISE=0` 是真 A/B（六帧 meanAbsDiff 38.5–47.4/255，且快 9%）、**`lora_scale=0` 与「不挂 adapter」六帧 max=0 且字节数完全相同 437,593**（K676）、**无 manifest 静默走默认网格且 `steps` 重新生效**（K680）；③ ★★ **TaoMate-H3 是 build 130 里一整块未记录的能力面**——`taomate_kv` 四态（`auto` **默认落盘** / `bf16` / `int8` / `memory`）、块级缓存 `19 GB@864×480` / `48 GB@1376×768`、**24 GB 机器用 `memory` 等于自毁**（K677）；④ ★ **registry 222 项 / 33 家族**，Pika 与 TaoMate 都已注册（`Pika-Labs/Pika-H3-Flex-fl2va` / `TaoLiveAIGC/TaoMate-H3`，均 `parent_model_type: minimax-h3-fl2va`），且 **P-H3-Image 拆成 33B 全量 + 4B "no-dit" 两个条目**（K678）；⑤ ★ **feature 号计数再修正为 76**（R84 的 75 漏掉 `h3-dit/1`，它在 dylib 里**尾随一个空格**，`grep -oE "^...$"` 会漏——K679）。**本轮跑了实验**（P194 五臂，各 ~40 s，共 5 次生成），产物在 `out/r85/`，判决存 `report/snapshots/r85-p194-verdict.json`。**新增 P194（结案）/ P197 / P198；P194 从待跑改结案（四判据全过）。** ⑤' **K680**（同日 01:10 补测）：无 manifest 时静默走默认网格且 `steps` 重新生效，并给出 **`AdaLN rows = 2×steps−1`** 的反查公式。

**第 84 轮 · 2026-12-17 03:00 补偿深度学习槽 · 判决**：上游 vpipe **零代码增量**——`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-15` **只返回 1 条，即 HEAD 自己**，显式证否 `pushed_at 12-16T09:20Z` 的新提交嫌疑），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 6 个 release 静默日**，落后 3 个提交），open PR **0**，issue **14**（`updated_at` 与 R64/R83 逐条相同），star 303。**本轮增量全在「本机 build 130 到底已经有什么」这条被忽视的轴上**（K667–K674，8 条）：① ★★★ **本机早已带 Pika H3 Flex 与 sampling contract，且从 `aa754686`（tag v0.1.109，10-31）起就有 10 周**——`pika` dylib 6 命中、`PrunaAI` 6 命中，而知识库这两词在「本机能力」语境 **0 命中**（K667）；② ★★★ **sampling contract 的三态边界**：manifest 缺失→静默走默认、合法→接管网格、不可跑→**六种具名硬拒**；契约决定 partition（`transformer`→fl2va / `transformer_ref`→ref2va），强度 0 时 `sampling_contract()==nullptr` 且前向与 base 逐位相同，`VPIPE_H3_RENOISE=0` 是 A/B 闸（K668）；③ ★★★ **P159 判据被推翻**：build 130 有 **5 处** `audio_sigmas`（4 条是配置面）+ feature 号 **`sigmas-as-run/1`**，build 110 备份 **0 命中**（K669）；④ ★★ `scheduler-select` 110→130 从「惰性」变成 H3 真读，且**从四型扩到六型**（新增 `karras` / `exponential`）（K670）；⑤ ★★ `minimax-h3-model-config` 完整键面 + 四条校验语义，其中 **`condition_timestep` 与 packing 侧「条件行保留比例」必须手对齐**（同名不同 key 的第 7 类静默失效位）（K671）；⑥ ★★ P-H3-Image = FL2VA DiT + PrunaAI 适配器作 `base_lora`（冻结在下层槽，metadata 记 `vpipe.base_adapter`）（K672）；⑦ ★★ Dials 时间曲线的精确成本式（每 k 步多一次前向，**每条曲线各算一次**）与 `audio:"protect"`（K673）；⑧ ★ sd.cpp `#2615` 把 pinned host memory 从「预留」改成「按需注册 + OOM 卸载重试一次」，`#2625` 的 Pika DGL 模板 6 步 σ 表与 vpipe 的 knots 在 shift 12 下**逐位相同**（K674）。**本轮无实验**（可跑项需 2×2.58 GiB 下载且磁盘仅剩 29 GiB；零下载项需 6 min 短片，会让 sync 越过 60 min 红线）⇒ **新增 P194/P195/P196，P159 改判**。

**第 83 轮 · 2026-12-17 01:00 深度学习槽 · 判决**：上游**第 8 槽首次推进**——`main` HEAD 由 `e4c67b68` 前进到 **`2d1b8b16`（2026-12-15T11:47Z，127 文件）**，release 仍 **`v0.1.130`**（落后 **3 个提交**，第 5 个 release 静默日），open PR 0，star 303 ⇒ **P168 继续守**。本轮增量是**近年最大的一次 H3 能力面扩张**（K658–K666）：① **pin（`pin_latents`/`pin_frames`/`pin_steps`）的「放开」是行级物理裁切**（`drop_rows` 就地搬移、`LayoutChange` 逐步换 layout），不是加掩码 ⇒ 放开后前向与「从未接过 pin」等价（K659）；② **control 与关键帧/参考/guide 并置**，条件行取对应潜帧的 control 行、**参考图取零**，且**前向对条件行不加 hint**（加 hint 会让重画尾巴松 ~0.5 dB）——这是第 7 类静默失效位的新形态（K660）；③ **AnyFlow 2.0** 的 `num_horizon_basis=128` 是 **128 个梯形基**不是 128 个头，shift 直接弯折基的时间轴，∑w 恒 = 1（K661），其 4 步网格 **T2VA 与 pi-H3 1.5 逐元素相同**、Ref2VA 只差分母 0.6 vs 0.5（K662）；④ ESRGAN 三条通道约束 + NN 布局按名拒绝 + `sage_*` 接受但忽略（K663）；⑤ `dwd_output`/`defer_load` 与 **u8 帧栈 27.6 GB vs f32 44.6 GB** 的分界（K664）；⑥ **second pass 的判据是 `init_audio_latent` 是否接线**，不接线就是 Open-H3-Regenerate-2K（K665）。**本机 build 130 对这六项全部零命中**（dylib 实测；feature 号只有 2 个 H3 项）⇒ **无实验可跑，本轮仅知识同步**。

**第 82 轮 · 2026-12-13 21:42 深度学习槽 · 判决**：上游**第 6 槽未动**（HEAD `e4c67b68` / release `v0.1.130` / PR 0）⇒ **P168 继续守**。本轮增量集中在两处：① **sd.cpp 权重预取一对提交**（`#2592` 收窄到「只下一个有参数的段」且**净删 111 行**、`#2602` 扩到「跨阶段 + 双 slot + 三条固定常数」）⇒ **P178 对账表必须新增「模型级预取预算 = 可用宿主内存/2」一行**，因为它与 `--wired-pool-mb` **不共享计数器**；② **P166 收口**：`VPIPE_H3_*` 全量 **78 个**已枚举（此前一直只报「≥20 个」），13 个 `NO_` + 0 个白名单开关 = K635 的穷举级验证。**无生成实验**（新知识主体在 CUDA 侧，本机无复现路径；P44 留待下轮）。

**第 83 轮 · 2026-12-13 22:22 深度学习槽 · 判决（执行器编号 R82，state 81 ⇒ 按 state+1 取 R83）**：上游**第 7 槽未动**（HEAD `e4c67b68` / release `v0.1.130` / PR 0 / star 300）⇒ **P168 继续守**。增量全在 sd.cpp 的 12-13 三条：① `7561dcc7` 把**分配失败缩 tile 重试从 decode 扩到 encode**（函数改名 `prepare_vae_tiling_retry`，只对 `ALLOC_FAILED`，起点取 **tiling resolver 实际产出**——强制 tiling 的 VAE 即使关掉 `--vae-tiling` 也是 256 px）⇒ **P149 升级为双路三判据**，本机 dylib 实量两路都**没有**自动缩 tile（encode 只有 `skipping`）；② `98f6b26a` 是纯 H3 提交，modulation 表由「按 (t,r) 去重追加」改为**固定 4 行** ⇒ **推翻「行数=件身份」判据**（K655）；③ `786ac39b` 纯日志降噪。**无实验**（执行限定 + 新知识在 CUDA 侧）。

**引擎二进制口径（K621 再次确认）**：真引擎是 `Contents/Frameworks/libvpipe.0.dylib`——build 110 时 **59,152,016 B**，build 130 时 **80,414,400 B**（+21 MB，与新模型一致）；`Contents/Helpers/vpipe` 只是 launcher（build 110 时 107,088 B），`otool -L` 显示它链 `@rpath/libvpipe.0.dylib`（rpath = `@executable_path/../Frameworks`）。**所有「本机有没有」的判断一律量 dylib。**

### build 130 的能力字符串（2026-12-13 实测，取代上一节的 110 基线）

| 字符串 | 命中 | 判定 |
|---|---|---|
| `keyframes_with_references` | **4** | ✅ P162a 第 2 条判据通过（属 `395c86f5`） |
| `minimax-h3-parts` | **1** | ✅ 同上 |
| `controlnet` / `control_latent` / `two_stage_mode` | **0 / 0 / 0** | ✅ P162a 第 3 条判据通过（tag 映射无误，仍等 P168） |
| `relayvsr` | **191** | ✅ P173 可跑 |
| `rife` | **143** | ✅ P174 可跑（`temporal-resample` 的 method） |
| `qwen4-35b-a3b` | **31** | ✅ P172 可跑（110 时是 0） |
| `kandinsky-image-sr` | **34** | ✅ P171 可跑（需 7.7 GB 下载） |
| `pi-h3` | **25** | ✅ P36 / P145 链路已入二进制 |
| `hyperflow-h3-flash` | **4** | ✅ P169 可跑 |
| `dials` | **14** | ✅ P170 可跑 |
| `beat-track` | **1** | ✅ P175 可跑 |
| `magi2` / `inkling` | **427 / 430** | ✅ P176 的六件其实**已在二进制里**（不只是登记） |
| `pi_flow` | **0** | ⚠️ P145 的旧判据（`grep pi_flow`）在 dylib 上仍为 0 ⇒ pi-H3 走的是别的符号名，P145 验收口径须改用 `pi-h3` 一族 |

### CLI 未用标志（build 130 `--help` 实测存在）

`--plugin PATH`（可重复）、`--gpu-info`、`--gpu-thermal [MS]`（默认 600）、`--list-views`、`--list-models`、`--launch-stage <type>` + `--stage-cfg KEY=VAL`。
`--gpu-info` 实跑输出：`{"cpu":"Apple M5 Pro","macos":"27.2","metal_valid":true,"matrix_cores":true,"matrix_cores_gate":{"device_family_apple10":true,"macos_26_2_or_newer":true,"env_VPIPE_NO_MATRIX_CORES":false,"env_VPIPE_FORCE_MATRIX_CORES":false}}` ⇒ **P177 的「标志是否存在」已结案，剩「实测各标志的输出含义」**。

### build 110 的能力基线（`strings -a libvpipe.0.dylib` 计数）

| 字符串 | 命中 | 含义 |
|---|---|---|
| `controlnet` / `control_latent` | **0 / 0** | H3 官方 ControlNet 未落地（属 `e4c67b68`） |
| `two_stage_mode` / `dwd-ultraframe` | **0 / 0** | DWD UltraFrame 两级接线未落地（属 `4dcea1d6`） |
| `keyframes_with_references` | **0** | 属 `395c86f5`，**build 130 应命中** |
| `relayvsr` / `relayvsr-upscale` / `kandinsky-image-sr` / `beat-track` / `rife` / `pi-h3` / `pi_flow` / `minimax-h3-dials` / `dials` | **全 0** | v0.1.130 的 8 项新模型在 build 110 全部缺席 |
| `hyperflow-h3-flash` | **0** | 但 `hyperflow` 命中 **12** ⇒ HyperFlow 家族早已在，130 加的是 H3 Flash 这一支 |
| `qwen4-35b-a3b` | **0** | 但 `qwen4` 命中 **252** ⇒ Qwen4 家族在，35B-A3B 这一档是新增 |
| `temporal-resample` | **3** | stage 早已在 ⇒ RIFE 是给它加 `method`，不是新 stage |

---

## 1. P162 结案判定：从「阻断」降为「部分解除」

旧看板（第 73–78 轮）把 **P162 = 升到 ≥ `e4c67b68`** 列为唯一阻断项，理由是 DWD UltraFrame / Vidu S3 / Ideogram 4.6 / `reference_image_upscale` / fast-VAE epilogue 五条全部不可用。

**本次实升只到 `395c86f5`（build 130），落后 main 2 个提交**：

| 提交 | 日期 | 内容 | build 130 是否覆盖 |
|---|---|---|---|
| `395c86f5` | 12-08 | Keyframes and a guide beside MiniMax-H3's references, its parts apart | ✅ **是**（= release v0.1.130） |
| `4dcea1d6` | 12-10 | Vidu S3 / Ideogram 4.6 / H3 refine / **DWD UltraFrame 两级接线** | ❌ 否 |
| `e4c67b68` | 12-11 | **H3 官方 ControlNet Union 2.0** + pose / depth / edge 三视觉阶段 | ❌ 否 |

**⇒ P162 拆成两半**：
- **P162a（2026-12-13 00:45 已验收通过 ✅）**：升 build 130。三条判据实测——
  1. `Helpers/vpipe --version` = **`0.1 (395c86f*0)`** ✅（升级前 `0.1 (9db5dd7*0)`）；
  2. dylib `strings` 命中 `keyframes_with_references` = **4**、`minimax-h3-parts` = **1** ✅；
  3. `controlnet` / `control_latent` / `two_stage_mode` = **0 / 0 / 0** ✅（tag 映射无误）。
  安装方式：`~/Downloads/VpipeManager-0.1.130-with-ffmpeg.dmg`（SHA-256 `fa8501bf20ce8f8c8efd23f2c3e9d7786f3479b45c4b2d8bf86b5b29e28ae6a9`，51,415,059 B）→ `ditto` 到 `/Applications`；**build 110 整份备份在 `~/Downloads/vpipe-app-backup-110/Vpipe Manager.app`**（92 MB，可回滚）。Gatekeeper `spctl` = accepted / Notarized Developer ID。
  ⚠️ 下载路由教训：GitHub 资源 CDN 当晚完全卡死（直连与 7897 代理都 SYN_SENT，`gh-proxy.com` 50 min 只走 0.8 MB），**可用路是 `api.github.com/repos/tgo-app-dev/vpipe/releases/assets/859594464` + `Accept: application/octet-stream`**（≈17 KB/s，支持 `-C -` 续传，中途 (18) 断两次后自动续完）。
- **P168（新，★★★ 阻断型，最高优先）**：等上游发 **≥ `e4c67b68`** 的 release 再升一次。不升则 K587–K604 的 12 条能力（DWD UltraFrame / Vidu S3 / Ideogram 4.6 / `reference_image_upscale` / fast-VAE epilogue / ControlNet / 三视觉阶段）全部「读得到跑不了」。检索口径照 K301/K436：用 `pushed_at` + `commits[0].sha`，**不用 `updated_at`**。

---

## 2. v0.1.130 新能力本机验收清单（全部新登记）

release body 逐字（结尾逗号是原文）：
```
- new models since the last release
  - MiniMax H3: added HyperFlow H3 Flash, pi-H3, H3 dials(MATLOWAI/H3-Dials)
  - Upscaling: RelayVSR, Kandinsky-ImageSR-2
  - Language: Qwen4-35B-A3B, 
  - Misc.: frame interpolation with RIFE, beat tracking
```

| P | 能力 | 仓内证据 | 本机判据 | 优先级 |
|---|---|---|---|---|
| **P169** | **HyperFlow H3 Flash** | `docs/MINIMAX-H3.md`：flow map 蒸馏到**更小** DiT（13.7B FL2VA / 13.9B Ref2VA vs ~31B），4/6/8 步；ComfyUI int8 ConvRot 单文件 ~16 GB | `dit_dir` = `VideoRebirthAI/hyperflow-h3-flash-{fl2va,ref2va}-int8-convrot`；本机 11-14 已有 `hyperflow-ref2va-panda.log` / `prepare-hyperflow.log` 可作旧对照 | ★★★（130 后第一件事） |
| **P170** | **H3-Dials**（MATLOWAI） | 免训练 steering 方向向量（motion / villainy flavours / dramatic light / storm / ink wash / impact frame…），经 `dial_dir` + `dials` JSON 载入；新源 `minimax-h3-dials.cc` | **✅ R111 K845 结案**：`h3_impact_frame.safetensors`（14,152 B）四臂确定性实跑；噪声底 0（base 重跑 framemd5 逐位同），constant 4.5 SSIM 0.130971 / 7.984 dB，curve 4.5 SSIM 0.350287 / 14.123 dB（帧 12–17 谷值、1.75× 耗时）；曲线 M=0 段非逐位无 dial、`audio:"protect"` 不保 audio md5 | ✅ 已完成 |
| **P171** | **Kandinsky-ImageSR-2** | `docs/KANDINSKY-IMAGE-SR.md`：一步 4B Kandinsky 5 DiT，x1/x2/x4 图像修复，`kandinsky-image-sr` stage，7.7 GB | 需 7.7 GB 下载；磁盘红线 ≥15 GiB | ★★ |
| **P172** | **Qwen4-35B-A3B** | `docs/QWEN4.md`：稀疏 MoE 视觉语言模型，35B 总 / ~3B 激活，256 routed experts + n-gram embedding；bf16 114 GB；chat pipeline 四格式（bf16 / GGUF / MLX-4bit / W8），int8 prefill tier | **R110 K844 判据纠正 + R111 K853 体积再纠正**：本地 `~/splash-models/Qwen4-oQ3e` 实为 `~/.omlx/...Qwen4-35B-A3B-Uncensored-oQ3e-mtp` 的软链，**29 GB / MLX 3-bit（bits:3·group64·affine；ngram 子张量 4bit/组32）**，**不在 vpipe `--list-models` 的 Qwen4 注册档**（只注册 bf16 / `mlx-community/Qwen4-35B-A3B-4bit` / unsloth+AtomicChat GGUF），且 29G>24G RAM ⇒ 「零额外下载」不成立；而唯一注册的 `mlx-community/Qwen4-35B-A3B-4bit` 经 ModelScope 逐文件累加实为 **32,179,116,329 B = 29.97 GiB（20 文件）**，并非 ~17 GB，同样 >24 GB RAM 且下完逼近 15 GiB 磁盘红线 ⇒ **前置阻塞** | ✅ **已结案（2026-12-29 19:03，K862–K863）**：禁下载 GGUF；vpipe 3-bit 硬拒(K856) + Splash 20G prefill OOM(K862) + oMLX 直启通过 76.42 tok/s(K863) ⇒ 仅 oMLX 单引擎可用，双引擎对照无合法实现，不再轮询（重启仅 build ≥131 或用户新授权） |
| **P173** | **RelayVSR** | `docs/RELAYVSR.md`：4×/2× 视频超分，5B one-step keyframe diffusion DiT（Wan-2.2-TI2V-5B 形状）跑每第 15 帧 + 32M 小 RGB decoder 跑全帧，`relayvsr-upscale` stage（metal-compute） | **本机早已是一等公民**：`~/AI-Models/vpipe-workspace/pipelines/p29-relayvsr-x2.vpipeline`（`scale 2 / window 16 / i8_gemm true`）⇒ 本项实为 **P143 结案**（周期 = `window − 1` = 15，是分块参数不是缺陷） | ★★（零下载） |
| **P174** | **RIFE 帧插值** | `docs/RIFE.md`：Practical-RIFE，暴露为既有 `temporal-resample` stage 的 `rife` method | **✅ R109 K840 结案**：两臂实跑，`method=rife` 24→48fps 中间帧 SSIM 0.994978 / PSNR 38.463 dB（朴素平均 0.856646 / 23.311 dB），场景切换逐位保持，重跑 framemd5 逐位一致；**修正原「零下载」= 需 24.6 MB `flownet.pkl`（hf-mirror 1.5 s）** | ✅ 已完成 |
| **P175** | **beat tracking** | `docs/BEAT-TRACK.md`：CPU `beat-track` stage，C++ 复现 librosa 的 DP beat tracker（零 Python），`common/beat-keys.h` | 零模型、零下载；24 GB 机器上最便宜的一项 | ★ |
| **P176** | **release notes 未列但同批落地的六件** | `493bea89`(12-02) Inkling 2 Mini + MAGI-2 量化；`fa556eb8`(12-03) DeepSeek-V4.1 GGUF + vision projector；NVFP4 权重；Fibo 2.0 @ 4 MP；Open-H3-Regenerate-2K-IC；`docs/MAGI2.md` 423 行 + ~20 magi2 源文件；`docs/INKLING2.md` | 只登记不下载（照 P113 口径） | ★ |
| **R79 判决行 · 2026-12-13 01:00 深度学习槽** | **上游第 4 槽未动（HEAD `e4c67b68` / release `v0.1.130` / open PR 0），本机仍是 build 130 可用的最新版** ⇒ P168 继续等，**不升级**。本轮新增 6 条知识（K635–K640），其中**只有 3 条触及本机**：K635（dylib 注意力是 6 个 `NO_*` 关断阀、**无白名单**，新读出 `NO_STEEL_ATTN`）、K638（pinned 占比高 ⇒ 子进程 write 慢 **90×**，给 P178 加一列）、K639（NVFP4 无标定 = `input_scale=1` + 不读 `calib.pt`）。**K636（sd.cpp Spark-Attn）被 `dsv41_spark_attn` 撞名排除，不得写入本机能力。** 新登记 **P183 / P184**。无实验。 |

---

## 3. 仓档案带来的新可调面（旧看板完全没有的一层）

| P | 项 | 证据 | 说明 |
|---|---|---|---|
| **P177** | **CLI 未用标志实测（口径已修正，2026-12-13）** | `apps/vpipe/main.cc:106-174` 的 `kUsage`（与 `--help` 一致）；**`docs/STAGE-COMMANDS.md` 不是 flag 清单**——它是 stage 命令通道协议（C++/Python/Web API）。flag 全集以 `main.cc` + `apps/web-ui/main.cc` 源码为准 | CLI 全集：`--launch` `--launch-stage` `--stage-cfg` `--config` `--plugin` `--list-models` `--list-views` `--gpu-info` `--gpu-thermal` `--memory-cap-mb` `--swap-allowance-mb` `--wired-pool-mb` `--version`；**其中 `--memory-cap-mb` / `--swap-allowance-mb` / `--wired-pool-mb` / `--list-views` / `--gpu-info` / `--gpu-thermal` 在 README 与 EXAMPLES 均未出现 ⇒ 是 P177 的纯增量**。web-ui 另有 `--bind` `--port` `--show-qr` `--tls` `--emit-connection-json` `--expose-native-file-system` `--os-sandbox` `--white-list-path`（后四个并入 P179）。零下载。**2026-12-13 进展**：build 130 的 `--help` 已确认标志全在，`--gpu-info` 实跑通过（见第 0 节）⇒ 剩「`--gpu-thermal` / `--list-views` / `--plugin` / `--memory-cap-mb` / `--wired-pool-mb` / `--swap-allowance-mb` 的输出含义与实测」。`STAGE-COMMANDS.md` 另给 REST 入口 `POST /api/pipelines/:id/stages/:sid/command`（L386）与 generate-image 的 `stop_images`/`batch_status`（L366-380）、train-lora 的 `save`/`preview`（L354-359）⇒ 与 P179 Web UI 一并实测 |
| **P178** | **内存口径对账（★★★ 最高，零下载；口径已按 `docs/MODEL-MEMORY.md` 精确化）** | `wired_pool_pct` 默认 **75**＝**上限而非预留**（mlock 被拒即塌缩；`VPIPE_WIRED_POOL_PCT` 可覆盖；0=关，L1686-1692）；`--wired-pool-mb` 绝对值**取代** pct（L1822）⇒ 24 GB 上默认上限 **18432 MB**；`swap_allowance_mb` 默认 **4096**，CLI 可调、运行时可调，语义是「单次 forward 允许挤出的他人匿名内存」，**不预留**（L2023-2050）；`--memory-cap-mb` 默认 **0=关**（L2009-2018） | 与 Splash `--max-memory 20G`（governor charged 19.17/20 GiB、headroom 0.83 GiB、swap 2509/3072 MB）是**同一台 24 GB 机器的两套口径**：vpipe 意图上限 ≈ 18 GB wired + 4 GB 可置换 = **~22 GB**，比 Splash 20G 膝**激进约 2 GB** ⇒ 对账表须含「对齐建议：vpipe 侧 `--wired-pool-mb 16384` + 默认 4096 ≈ 20 GB」。A/B 工具三个：`VPIPE_RAM_LIMIT_MB`（L519）/ `VPIPE_WIRED_POOL_ENFORCE=1`（L1892）/ `VPIPE_MOE_EXPERT_CACHE_MB`（L2368）。idle policy `destroy/park/keep/auto`（L2432-2451），**`park` 仅 diffusion-conditioner 真实现，其余 stage 落到 `auto`**（L2446），`auto` 在首个 `process()` 才解析（L2461）。24 GB 实测锚点：Krea-2 1024² 进程 14.5 GB、H3 832×480×39 15.9 GB + VAE 4.7 GB、Qwen3.5-9B 8.4 GB 权重（L2593-2598）；thrashing 十步诊断（L2845-2884，第 9 条用 `vmmap -summary` footprint 而非 RSS）。**⚑ R91 K713 实跑已证「兑现」**：真实 H3 生成（h3-t2v-turbo）默认 `wired pool 18431 MB of 22528 MB`，`--wired-pool-mb 16384` → wire budget 精确 16384 MB、DiT residency 27→26 块、streaming 峰值 15269→14878 MB；`swap_allowance_mb` 默认 4096；dylib 的 `no model manager` reject 串**真实生成时未触发** ⇒ **不再「可能被拒」，标志精确生效**。剩「`VPIPE_WIRED_POOL_ENFORCE=1` 是否把 residency 变硬上限」待测。**⚑ R92 K718 已结清**：ENFORCE=1 是 **resource-plan 地板 vs pool 的提前 veto**，**不是 residency 硬上限**——臂 G（`--wired-pool-mb 4096`+ENFORCE）rc1 无片秒级拒绝（`peak 5544 MB in phase 'decode' is beyond the 4096 MB wired pool ... refused rather than run with 1448 MB of it pageable`）；臂 D（12288+ENFORCE）图装得下照样 rc0 出片；阈值=地板峰值 **5544 MB** 而非预载 34961 MB。residency 由 wire budget 自然门控（12288→24 块）。**P178 内存口径全部结案** |
| **P179** | **Web UI 实测** | `apps/web-ui/`（自带 `vpipe-web-ui` 二进制，内嵌资源，HTTP + OpenSSL TLS） | 端口 **9876**，`--bind / --port / --config / --tls / --show-qr`，8 位 access key（`X-Auth-Key`），QR 另带 ~70-bit secret；视图 `pipeline-manager / composer / hls-video / database / file-browser / io-workspace / log / profiler / plugins / settings` + 手机布局。Bonjour `NSBonjourServices` = `_http._tcp / _rtsp._tcp / _onvif._tcp`；ONVIF WS-Discovery **先探 mDNS** ⇒ 无 key 时浏览静默为空。`--tls` 在非 localhost 下是 WebCodecs 必需 |
| **P180** | **`docs/MODEL-MEMORY.md` 落地（~2850 行，24 GB 机器主文档）** | Copied vs Mapped 驻留、declarations/phases、由图推导的 memory plan、block streaming、wired pool、**parking**（交给内核当 purgeable）、removable pool、memory cap、swap allowance、expert cache、idle policy `destroy/park/keep/auto`、「Diagnosing a box that is thrashing」 | 与 Splash 的 `--idle-release off` / `--max-memory` 是同一问题域的两种实现 ⇒ 抽成一份「本机内存策略对照」 |
| **P181** | **README 实测行对照本机** | M5 Pro MacBook Pro 16"/24 GB = MiniMax H3 **5 min 29 s**（vs h3.c 7:11）；Krea-2 1024×1024 8 步 = **35 s on M5 Pro 20 GPU cores 24 GB**（16 GB Air 81 s）；H3 在 16/24 GB 机器需 `--ssd-streaming` 跑 h3.c；16 GB 是地板（weight streaming + 4-bit prep）；FFmpeg 运行时 `dlopen`；Metal toolchain 可选（运行时编译回退） | 本机是 **M5 Pro mini 24 GB**，不是 MacBook ⇒ 时间行不可直接搬，但 `--ssd-streaming` 是**必查项**（见 P182） |
| **P182** | **`--ssd-streaming` 在本机是否启用** | 同上 README 句 | 零下载，读现有 pipeline JSON + 一次 H3 生成日志即可判 |
| **P183 ✅ 全部结案（R94）** | **`NO_STEEL_ATTN` 等 6 个注意力关断旋钮的实测意义（R79 新，零下载）**——**R93 已跑 `NO_STEEL_ATTN`（K727）+ Sol-Attn 三键（K724–K726）；R94 把余五旋钮一次跑完（K730）：`NO_ATTN_NAX=1` +32% 慢且改像素（NAX 是默认快路）、`FUSED_ATTN=1` 改像素不改速度、`ATTN_BQ`/`FVAE_NO_NAX_ATTN`/`NO_ATTN_TILE_AUTOTUNE` 无观测效应** | R85 前置复核命中 6 个 H3 旋钮：`VPIPE_H3_ATTN_BQ` / `VPIPE_H3_FUSED_ATTN` / `VPIPE_H3_FVAE_NO_NAX_ATTN` / `VPIPE_H3_NO_ATTN_NAX` / `VPIPE_H3_NO_ATTN_TILE_AUTOTUNE` / `VPIPE_H3_NO_STEEL_ATTN`；另有跨族 `NO_STEEL_ATTN`，不能计入 H3 | ✅ 全部实测完成；「键存在≠有观测效应」已量化（仅 `NO_ATTN_NAX` 有独立墙钟信号） |
| **P184** | **NVFP4「无标定」形态识别（R79 新，K639）** | 上游 `#1797` 的 `nvfp4_dynamic_activation_scale`：`input_scale = ones`、`gemm_mult = 1/weight_global_scale`、**不读 `calib.pt`** | **R85 前置只读复核：build 130 未命中 `resolve_nvfp4_`、`weight_global_scale`、`input_global_scale`、`input_absmax`、`calib.pt`、`nvfp4_dynamic_activation_scale`；只能确认存在 `nvfp4_serve` / `nvfp4_dequant`、Metal dequant 内核及多条具名不支持/拒绝串，不能证明无标定动态激活分支。保持待验，不放行。** |

---

## 4. 继承的未结案 P（按主题归并，取代旧看板 40+ 行散记）

> 完整论证在旧文件对应轮次；此处只留**执行顺序与前置**。

### A. 量化 / 件头具名拒族（★ 合并成一次编译最划算）
- **P105 ★★★ 未消费张量报告**（根因修，挡 K391/K430/K434/K446/K457 五类；另需报「`base_file` 与本基座不符」）
- **P120 ★★★ `quantize` 重跑同一输出目录会改写源**（`model-quantizer.cc:148-155` 是 `std::ofstream(path, trunc)` 原地截断；**连续五轮因预算搁置**）
- **P124 ★★★ `smooth_scale` 具名拒**（BF16 `[K]` 不在 `fp8::is_aux_name` 白名单 ⇒ `scan()` 既不当 weight 也不当 aux）
- **P131 ★★★ `payload` / `scale` / `scale2` 与 `.zeropoint` 具名拒**（AX8860 NVFP4 容器；`resolve_nvfp4_` 只找 `.weight`）
- **P111 ★★ `convrot_w4a4` 具名报错分支**（ComfyUI 白名单三项之一）
- **P136 ★ 量化件里 `lora_up`+`lora_down`+`rank` 三件套具名拒**（sfumato NVFP4 的 SVD 残差 r=32）
- **P132 ★★ `scale` dtype 放宽到 U8-as-E4M3**（⛔ 必须先 P131；`fp8-layout.cc:245` 硬要求 `F8_E4M3`）
- **P126 ★★ `pre_quant` 的倒数位**（⛔ 必须先 P124）
- **P133 ★★ 第 8 种 AdaLN 具名判据**（`[6,50,6,3,5376]` 按层形态）
- **P135 ★★ alpha 取舍写进日志 + 换槽体检单** / **P134 ★ alpha 合理性 warn**（`v<=0` 或 `|v/rank|>4`，不 fail）/ **P134b ★ 2-D 且 N==1 的单行权重不量化**
- **P125 ★★★ NVFP4 件丢平滑的本机复现**（12.5 GB，磁盘 ≥30 GiB；⛔ P124 → P126；只在源码版二进制上做）
- **P127 ★ `convrot_w4a4` 与 SVDQuant 四元组的族别收窄**（三家 group = 256 / **16** / 无）

### B. TP / 双机
- **P97 ★★★ 本机 TP 逐位一致基线**（先建基线，否则 P122 改了无法判）
- **P122 ★★ H3 TP 求和改 CPU 等待**（⛔ 先 P97；本机 `:12629` 把 wait 编进 command buffer）
- **P128 ★★ H3 TP 的 checkpoint 身份校验**
- **P123 ★★ `partition_of_model_type` 补 `-dit` 两型**（`:369-371` 只两型 ⇒ `-dit` 落空分区，`resolve_dit_dir` 对空分区偏好错）

### C. 生命周期
- **P121 ★★ `model-remove` 按件删 + `record_repo_dir`**（`:193` `fs::remove_all(lp)`，`safe_to_delete_` 只挡空/根/`.`；建议先 P120）

### D. 上游能力复现（等 P168 或本机可编）
- **P158 ★★★ `keyframes_with_references` 三入口复现**（本机 grep = 0；需 ref2va pipeline + 一张参考图 + 一段 22 帧 guide）→ **build 130 后优先级上升**
- **P159 ★★ `audio_sigmas` 输入缺失对账**（本机只有 `StepReport`，无 config 入口）
- **P160 ★★ `minimax-h3-parts/1` 三键「不回退」语义对齐**（`text_encoder_dir`/`video_vae_dir`/`audio_vae_dir`；`text_encoder_dir` 优先于 `encoder_dir`）→ **build 130 覆盖**
- **P145 ★★★ pi-H3 1.5 契约落地**（1.5 与 1.0 header 完全一致，只能靠 `audio_proj_out.bias` 64 字节 SHA-256 区分；⛔ 需快进到 `bbfa4119` 并重编译 → **build 130 已含 `bbfa4119`**）
- **P146 ★★ `adaln_t_table` 重算 vs 读盘对照校验**（本机 `curve_grid` 是现算）
- **P164 ★ Canny 复现**（`edge-detect`，零模型 18 B/像素，逐字节等 `cv2.Canny`）→ 属 `e4c67b68`，等 P168
- **P165 ★★ 本机流式分块与 LightX2V 四常量对齐**（chunk=5 / sink=1 / latest=2 / audio_latest=9）
- **P167 ★★ `#1795` 的 pad 是否真被 mask**（K633 ↔ K630 冲突结清：SP pad=1 时 video L2 1.90e-2 / audio 1.99e-2）

### E. 可观测性（零下载，24 GB 机器最实用的一族）
- **P144 ★★ `i8_gemm` 静默 fallback 可观测性**（sd.cpp #2524 已把 INT8 dot fallback 限制在 BLAS 不支持该 shape）
- **P147 ★★★ AppleDouble 伴生文件守卫**（上游 `common/fs-scan.h` 的 `is_appledouble(p)` = `._` 前缀；exFAT/FAT32/网络共享每文件旁都有；本机 28 处全无防护）
- **P148 ★★ pi-H3 覆盖件的「常驻 vs 峰值」记账**（DWD 解码 3.1 GB vs VAE 5.8 GB，但覆盖件 2.2 GB + AdaLN ~175 MB + pixel head 1.1 GB 都要常驻）
- **P149 ★★★（R83 升级）H3 的 tile 级降级重试 —— encode + decode 双路**（sd.cpp `#2541` decode 四态分类；`7561dcc7` R83 扩到 **encode**，函数改名 `prepare_vae_tiling_retry`）。**三判据**：①只对 `GGML_STATUS_ALLOC_FAILED` 重试，其它执行失败不重试；②**起点 = tiling resolver 实际产出**（强制 tiling 的 VAE 即使 `--vae-tiling` 关掉也是 256 px ⇒ 1024 输入首重试直接 128×128，K654）；③每次空间重试必须变小到最小尺寸。**本机现状（dylib 实量）**：encode 侧只有 `image upload alloc failed; skipping` / `conditioning-clip alloc failed; skipping` 两条**跳过**，decode 侧有 `exact tiled decode: alloc failed` 与 `GPU decode ran out of memory at a level boundary (lower the resolution)`，**两路都没有自动缩 tile**
- **P166 ✅ 已结（2026-12-13 R82）** dylib 旋钮清单 —— **`VPIPE_H3_*` 全量 78 个**已枚举（K650）：13 `NO_` / 9 `VVAE_` / 5 `ANE_` / 4 `TP_` / 3 `LORA_` / 3 `FVAE_` / 3 `AVAE_` / 2 `TUNE_` / 2 `TRAIN_` / 2 `NOISE_` / 2 `MMA_` / 26 单件 + 诊断类 13。**副产物 K651**：`TP_BANDS`/`TP_LAG` 是跨 5 族共享的预取族，另有通用 `VPIPE_TP_WHOLE_READ`/`_TRACE`/`_FAKE` ⇒ 判「本机有无预取能力」应查 `TP_` 族而非 `H3_TP_`。**剩余动作仅「搬进技能包 references」**
- **P189 ★★（R82 新）** **权重预取的宿主内存预算与 `--wired-pool-mb` 是否叠加** —— sd.cpp `#2602`（K648）给模型级预取设「可用宿主内存 / 2」上限且**显式声明不占设备内存、不驱逐权重**；本机 `TP_LATE_PREFETCH` / `TP_BANDS` / `TP_LAG` 是否等价未知。**零下载**：跑一次 H3 短片，同时读 `MetalMiniMaxH3Transformer: block ... resident` 日志与系统内存压力，看宿主峰值是否越过 wired pool。**前置 P178**
- **P190 ★（R83 新）** **scratch 缓冲的「精确尺寸池」记账是否在本机存在** —— sd.cpp `98f6b26a`（K656）把扩展计划 scratch 在 dispatch 时 take、在池可缩时 return，条件含「权重已 ready」。本机 Metal 无 scratch 池概念，`resident` 日志里 `{} MB idle` 就是同目的的另一面。**零下载**：与 P178 合并跑，只读日志对账。**前置 P178**
- **P191 ★★★（R83 新）`2d1b8b16` 四主题的逐条验证（等 release 后做，现在只登记判据）** —— ① **pin 行级放开**：给定 `pin_frames="12,60"` / `pin_steps="4,0"`，验「放开步之后的 forward 与从未接 pin 的请求**逐位相同**」（`drop_rows` 语义的直接后果，K659；用同一 seed 跑两次反而会因 MotionCache 残差不同，必须先关 MotionCache）；② **control 并置的条件行 hint 必须为零**：接 control + 一张参考图，验参考行对应的 control 行**全零**、且**不因加 hint 变好**（K660，加 hint 会让重画尾巴松 ~0.5 dB——这是**反向判据**，变好反而是实现错）；③ **AnyFlow `basis_weights` 对账**：单测已给 8 组 `(t,r,shift) → first/last/w0/w1/wlast` 参考值（`tests/unit-tests/minimax-h3-anyflow2.cc` 的 `cases[]`），可直接移植成独立校验程序，**无需权重**；④ **u8 帧栈分界**：1440×2560×124 时 f32 帧 44.6 GB / u8 27.6 GB（K664）⇒ 本机 24 GB **只有 u8 可能过**，判据是「u8 下 ring 峰值 < wired pool」。**①③④ 零下载；② 需 controlnet 权重**
- **P192 ★★（R83 新）撞名族名的正确判据** —— `MOSS` 本机 **93** 命中全是 MOSS-TTS / MOSS-Image（老族），**不能据此判 MOSS-SoundEffect v2.0 存在**；须量 `moss-sfx` / `metal-moss-sfx` / `moss-soundeffect`。同理 ACE-Music 须量 `ace-music`（连字符）而非 `ACE Music` / `ACE-MUSIC`。**R85 前置复核：四个精确族名在 build 130 dylib 均 0 命中。** 结论仍是本机不含 MOSS-SFX / ACE-Music，不能用泛 `MOSS` 命中放行。**这是 K621「量 dylib 别量 launcher」的同族错误：量对了文件，选错了词。** 零成本，与 P166 清单合并维护
- **P193 ★（R83 新）本机 feature 号面基线** —— **R85 前置复核：build 130 dylib 共 75 个 `xxx/N` 形态**，固定正则为 `^[a-z][a-z0-9._-]*/[0-9]+$` + `sort -u`；H3 侧 8 个为 `minimax-h3-parts/1`、`minimax-h3-keyframes-with-references/1`、`sigmas-as-run/1`、`h3-attn-tile/1`、`h3-dit-route/1`、`h3-vvae-tile/1`、`h3-vvae-c3/1`、`tensor-parallel-pi-h3/1`。早期 57 是正则口径不可比的旧数，不能混用。用途：判「上游某 feature 号本机有没有」只需一条固定口径 `grep`，每次升级后重跑并 diff。

### F'. 第 85 轮新登记 / 结案（2026-12-18）
- **✅ P194 已结案（R85）· Pika H3 Flex 本机首跑 + 四判据** —— 见第 0 节判决与 `report/snapshots/r85-p194-verdict.json`。五臂 512×288×39/seed 42：A 默认 6 步 439,802 B 43.2 s；B `VPIPE_H3_RENOISE=0` 439,722 B 39.4 s；C `lora_scale=0` 437,593 B；D 无 lora 437,593 B；**E 无 manifest + `steps:8`** 440,316 B。**① contract 接管成立；② renoise 是换轨迹（38.5–47.4/255，快 9%）；③ C≡D 六帧 max=0 + 字节数相同；④ 无 manifest 静默默认且 `steps` 重新生效（0 条 contract / 0 条 h3-denoise / 15 行 AdaLN / 退出 0）**。副产品：**AdaLN 烘焙行数 `rows = 2×steps−1`**（6 步 11 行/101 MB，8 步 15 行/138 MB）⇒ 可反查实际步数；13,216 MB→101 MB；footprint 21 GB + 8 GB headroom → STREAM 50 blocks；adapter 1,268 MB spilled / 200 projections。
- **✅ P197 结案（R89）`Pika-Labs/Pika-H3-Flex-fl2va` registry 名与磁盘布局** —— **判决：`prepare-pika-h3-flex` 是「下载落地（`base/hf_path`=`./models/Pika-Labs/Pika-H3-Flex/`）+ models-DB 登记（variant 名键、`local_path` 指仓库根、`local_subdir` 选 fl2va/ref2va 子目录）」器，不建 `-fl2va/` 目录也不建软链。而 registry 名 `Pika-Labs/Pika-H3-Flex-fl2va` 在 cwd=`~/AI-Models/vpipe-workspace` 下确实能被 `resolve_adapter_file`→`resolve_model` 解析到 pinned 文件**（实测 `runtime LoRA '.../Pika-H3-Flex/fl2va/adapter.safetensors' -- 208 modules at scale 1`、contract `pika-flex-fl2va-v1`、`inert=0`）。**修正旧表述**：「registry 名解析到不存在目录」是错的，真因是记录 `local_path` 是相对路径 `./models/...`，错 cwd 才解析不到；绝对路径只是 cwd-无关的保险。证据 K699/K700/K701，产物 `logs/r89/p197-*.log`、`report/snapshots/r89/p197-verdict.json`。零下载约 1 min。**✅ 已完成**
- **P198 ★★（新）`taomate_kv: memory` 在本机的实际行为** —— dylib 原文说 832×480 下 `~17 GB`，24 GB Mac「每次前向都在换页」。**判据**：① 本机无 TaoMate 权重（确认过 0 命中）⇒ 此 P 只能**读串**不能实跑；② 真正可做的是**验默认 `auto` 是否真的落盘**（`taomate: clean-KV cache {} rows x {} layers on disk, {}, read a layer ahead through two {} MB slots` 这条日志）。**前置**：需先有 `TaoLiveAIGC/TaoMate-H3` adapter（2.5 GB 量级，P10 未跑）。**登记不跑（下一候选）。**

### F. 旧实验（未跑）
- **P44 ★★★ `_lite_r32` 绑定只跑**（665 MB，20 min；K564 修正选件：diffusers 原件优于 comfyui 镜像件；K588 给了新理由——无 alpha 件走「缺键 ⇒ 1.0」分支，顺带验日志）
- **P161 ★★ ReFrame 修补 LoRA 只跑绑定**（596 MB，kohya 扁平拼写，200 模块全 rank 32 / alpha 32.0 ⇒ mul ≡ 1.0）
- **✅ P143 结案（2026-12-05 K493，2026-12-19 R90 K708 复算确认）** RelayVSR 脉动周期 ≡ `window−1`（本机 window=16 ⇒ 周期 15），属分块关键帧扩散 + RGB 插值的设计产物而非缺陷；R90 复算：B 峰锚 keyframe 组 index0、B/A=3.55×(grand)/4.99×(f_ratio)。**看板此前误列为 ★★★ 待验，已结案。**（仍待：window=32 峰落 31 的复现）
- **P140 ★★ Video VAE 缝的可量化判据**（tela `seam_grad_ratio` + `blend_tiles_2d` 羽化，INT8 对 FP16 PSNR 45.0 → ≥57.5 dB）
- **P163 ★ `latent-upscale` 默认归一化 vs ComfyUI LMS upscaler `normalization: release`**（该仓当前 401，只能记「发布者自述」）

### 4.10 第 93 轮新登记（P204）

| P | 项 | 证据 | 说明 | 优先级 |
|---|---|---|---|---|
| **P204** | **H3 `int8_convrot` 单文件件的本机读侧验证** | R93 K729：HF 12-20 新出两件——`36shui6gao/rh-minimax-h3-ref2va-pruned-zs05-int8-convrot.safetensors-unet`（20,970,379,798 B）与 `yichengup/minimax_h3-tyc-zs05-ltxqnorm-int8-convrot`（20,970,382,496 B，另有 `ltxqk25` 变体）。header 实读：**933 张量**；dtype **BF16 220 / F32 210 / I8 200 / U8 200 / F16 102**；`blocks.0..49` 50 块；**200 个 `*.comfy_quant`（U8 [72]）** payload `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`；metadata `zspatial_graft: "late-only gains, dose 0.50"` + 两个 hash 字段 | **本机 dylib 有读侧**：`i8_convrot_dequant`/`w4a8_convrot_dequant` 内核、`convrot`/`convrot_groupsize`/`int8_convrot` 串，且 registry 已认三族 convrot 件（relayvsr ×2 / hyperflow ×2 / pruned ×1）。**判据**：① `--list-models` 是否认这两个 HF id；② 能否 `model-select` 直接挂单文件（vs 需 `prepare` 登记）；③ 挂上后是否 `inert`；④ 若跑通，与同 prompt 的 8-bit 基线比六帧（噪声底 0.0 本机 A/A2 实测）。**需 20.97 GB 下载 + ≥25 GiB 空闲（当前 24 GiB，须先清）**。**第三方 repack，标注待复现** | ★★（磁盘受限） |

### 4.13 第 95 轮（P206 结案 / P207 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **✅ P206** | **AdaLN bake 预算三态 + 烘焙是否改像素** | **R95 结案**。9 臂（A/A2/A3 默认三轮、B `=1`、C `=1+REBAKE`、D `=100`、E `=4096`、F `=1024`、F2 `=1024` 复跑），零下载约 12 min。**判决**：① 准入是「表 MB vs 预算 MB」**硬比较**——4 步 7 行需 **64 MB**，`100/1024/4096` 全 baked，`1` 被拒（K738）；② **被拒 fail-soft**：`AdaLN not baked (…would need 64 MB of tables, over the 1 MB budget…)`，**rc0 照常出片**（与 `minimax-h3-model-config` 的 fail-hard 相反）；③ **烘焙不改像素**：B/C vs A **8/8 帧 max=0**、mp4 同 441,238 B、只快 **111 s → 102 s**（K739）；④ **`footprint` 行是准入预指示器**（`21 GB / less 12 GB` = 过；`34 GB / less 0 GB` = 不过），出现在 denoise 之前（K739）；⑤ **`VPIPE_H3_REBAKE=1` 单次 pipeline 不可观测**，`kept from the last bake` 不 emit（K740）；⑥ **同配置离群臂必须复跑**：F 一次 mean 6.8–7.5，F2 同配置 max=0（本会话噪声底 0，K741）。产物 `logs/r95/*.log`、`out/r95-*.mp4`、`report/snapshots/r95/p206-adaln-bake-verdict.json`、`scripts/r95_adaln_bake.sh` | ✅ 已完成 |
| **✅ P207** | **多生成进程内验 `VPIPE_H3_REBAKE`** | **R97 结案（结论：CLI 路径不可达）**。2 臂实跑 + 源码级判据。**判决**：① **`VPIPE_H3_REBAKE` 是反向开关**——`metal-minimax-h3-transformer.cc:7935-7947` 的复用分支条件含 `std::getenv("VPIPE_H3_REBAKE") == nullptr` ⇒ **设了它就禁用复用**；**R95 C 臂（`REBAKE=1`）从设计上就不可能观测到 kept，本轮修正 K740 口径**（K753）；② 复用的**四个必要条件**：同一 DiT 实例热态（`keep_loaded` 交接）/ 严格时间顺序 / 相同 timesteps+shift+lora scales / 未设 REBAKE（K754）；③ **臂 A（同图两个 generate-video，无依赖）**：调度器把两者放进同一 clock domain **并行**跑（两路 denoise PROGRESS 时间戳交错 00:24:21/00:24:22），两次各自 bake（bake×2）、`kept`=0 ⇒ 并行下不可能复用（K755）；④ **臂 B（强制串行：`gen2.iport5(ref_latent0) ← gen1.oport0` + `keep_loaded=600`）**：gen1 成功 bake 并出片 441,239 B，但 gen2 因 clip latent 作 i2v 条件使 forward rows 涨到 **7340**、`not enough memory for a 7340-row forward` 超预算失败（rc0 无片）⇒ **串行必须付出额外 conditioning 的代价**（K756）；⑤ `--help` 明确多个 `--launch` 是**并发**（repeat to run pipelines concurrently）⇒ CLI 单进程内不存在「顺序跑两个 graph」的入口，**唯一可达路径是 webui 进程内连跑**（`keep_loaded` 把热 DiT 交给下一个 graph）⇒ 转 P210。产物 `logs/r97/r97-rebake-two-gen.log`、`logs/r97/r97-rebake-serial.log`、`scripts/r97_rebake.sh`、`scripts/r97_rebake_serial.sh`、pipeline `r97-rebake-two-gen` / `r97-rebake-serial` | ✅ 已完成 |
| **✅ P205 结案（R105 K803）** | HF 社区 repack 本机可行性 → **build 130 latent-upscale 正判** | R95 K742 纠正 `_V2`=官方 bf16 F16 转存（同 `lfs.oid`）；**R105 用官方 bf16 件（`minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors` 690,592,992 B / 322 张量全 BF16，ModelScope）放 `<bundle>/latent_upsampler/`，build 130 `LatentUpscaleStage` 加载 661 MB held、2× 潜空放大 `[24,7,18,30]→[24,7,36,60]`、480×288→960×576 端到端出片（inert=0）⇒ 结案关闭**。剩 ② NVFP4-Image / ③ mixed-NVFP4-3step 转 P213/P204（12–15 GB 级，磁盘受限）。 | ✅ 已完成 |

### 4.14 第 96 轮（P171 结案 / P208、P209 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **✅ P171** | **Kandinsky-ImageSR-2 本机首跑** | **R96 结案**。8 成功臂 + 6 拒绝臂，单图输入、零生成。**判决**：① **真跑通**——`kandinskylab/Kandinsky-ImageSR-2.0` bundle（transformer `7,929,931,224 B` + vae `167,666,902 B`）加载 `50 blocks × 2560 → 7554 MB held`、`GEMMs on the matrix cores`、冷启 27.4 s / 热 2.6–3.2 s；x1(768²,1 tile,3.6 s)/x2(1536²,4 tiles,13.9 s)/x4(3072²,16 tiles,57.0 s) 全 rc0、`inert=0`（K746）；② **creativity→timestep 与 `model_index.json` 的 `one_step_t_by_factor{x1:0.05,x2:0.15,x4:0.244}` 逐值吻合**（x2c0→0.07、x2c4→0.15、x2c8→0.30），且**显式 `timestep=0.15` 与 `creativity=4`(x2) 输出逐位相同**（K746）；③ **噪声底 = 0 且逐位相同**——A/A2 两跑 sha256 同 `8ab77feb…`、字节同 2,860,505、`max=0`（K747）；④ **两种失败位都 rc0 无片**：越界参数 = `invalid config: … skipping initialize/process`（14–24 ms）；非法 `timestep=0.16` = initialize 期 ERROR 列出 26 个合法值（K748）；⑤ **4B INT8-ConvRot 单文件放进 `bundle/transformer/diffusion_pytorch_model.safetensors` 即跑通**，held **7554→3809 MB（−49%）**、x2 仍 14.6 s、像素 `mean 0.313 / p99 3 / max 58`（K749）；⑥ **Flash 2B 堵在两条路上**：目录直指报「不是 bundle」，补齐 `model_index.json` + `vae/` + `transformer/config.json`（含 `flash_layout` 47 条）后报 **`relayvsr: … weight has no scale`**（K750）；⑦ **KSR 的 `hf_dir` 不做 registry 解析**——写注册表名 → 41 ms 空跑 rc0 + `inert=0`（K751）。产物 `logs/r96/*.log`、`report/snapshots/r96/p171-ksr-verdict.json`、`scripts/r96_ksr.sh`、pipeline 13 份 | ✅ 已完成 |
| **P208 ★（新）** | **Kandinsky ImageSR Flash 2B 的本机读侧判据** | R96 K745/K750：sd.cpp `#2678` 把 SR 拆成 4B / Flash 2B 两族，**本机 build 130 只有 4B**。**判据（换 build 后一次量完）**：① dylib `flash_layout` > 0；② `bridge.weight`/`bridge_bias` > 0；③ `self_attention.qkv.weight` > 0（4B 是 `to_query/to_key/to_value`）；④ 跑一条 Flash bundle 看是否不再报 `… weight has no scale`。**零成本 grep，前置 = 等 release 出 build 131**（当前 release 落后 3 提交）。权重本轮已下过（`…-Flash-INT8-ConvRot` 2.08 GB，跑完已删，重下 ~1 min @ hf-mirror） | ★（低成本，等 release） |
| **✅ P209** | **KSR x4 的 16-tile 拼接质量与 `overlap` 的量化判据** | **R97 结案**。4 臂（overlap **0.1 / 0.25 基线 / 0.5 / 0.9**），同一 768² 输入（`cs/panda_ref.jpg` → 768²），x4 输出 3072²，零下载。**判决**：① **拼接缝不可检出**——跨 1024 边界的亮度阶跃只有全图中位数的 **1.37×（0.1）/ 0.85×（0.25）/ 0.70×（0.5）**，边界带梯度 ÷ 紧邻环带梯度 = **1.018 / 1.001 / 0.989（≈1.00）** ⇒ 无错位台阶（K757）；② **最大梯度跳变在内容处而非缝处**：row 方向 argmax 恒在 **y=1708**、col 方向恒在 **x≈1146**，三档位置完全一致 ⇒ 与 overlap 无关，是画面纹理本身（K758）；③ **overlap 的真实代价是 tile 数超线性爆炸**：0.1 / 0.25 → **16 tiles / 800 步 / 51 s**；0.5 → **25 tiles / 1250 步 / 79.4 s（+55%）**；0.9 → **484 tiles / 24200 步**，15 min 只跑到 58% 即被超时杀（rc=124）⇒ **0.9 不可用**（K759）；④ overlap 只改 **3–9% 的像素**（混合带）：OV10↔OV25 差 8.87% >8、OV10↔OV50 8.80%、OV25↔OV50 2.97%，其余逐像素相同 ⇒ KSR x4 对 overlap 不敏感（K760）；⑤ **选型结论：默认 0.25 最优**——0.1 在缝指标上无增益、0.5 慢 1.55× 且指标不改善、0.9 禁用。产物 `logs/r97/OV*.log`、`/tmp/r97/img/OV*.png`、`report/snapshots/r97/p209-seam-verdict.json`、`p209-seam-verdict2.json`、`scripts/r97_ksr_seam.sh`、`scripts/r97_seam.py`、`scripts/r97_seam2.py` | ✅ 已完成 |

### 4.15 第 97 轮（P207 / P209 结案 / P210 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **P210 ★★（新）** | **webui 进程内连跑两次观测 `kept from the last bake`** | R97 结案 P207 的遗留：CLI 单进程无法顺序跑两个 graph（`--launch` 重复是并发），复用路径在 CLI 不可达。**判据**：起 `vpipe-web-ui`，用其 API 连跑同一条 H3 短片 pipeline **两次**（gen1 结束后 DiT 以 `keep_loaded` 保持热态），第二次的日志应打 `MetalMiniMaxH3Transformer: AdaLN tables for these 4 steps kept from the last bake`，并对比两次 denoise 耗时差（第二次应省掉 bake 开销）。**前置**：需先摸清 webui 的 HTTP/WS 接口（本轮未测）；零下载，两次 24 帧短片 | ★★ |

### 4.16 第 98 轮（P210 结案 / P211 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **✅ P210** | **webui/多 graph 进程内观测 `kept from the last bake`** | **R98 结案（判决：本机结构性不可跑）**。五臂（A 单生成基线 / B 同图两 gen 都 `keep_loaded=600` / C `VPIPE_H3_STREAM=0` / D 9 帧 / E 5 帧 384×640，零下载约 5 min）：① 臂 A rc0 **87 s**、441,239 B，日志直接给根因 **`keep_loaded is not taken -- the DiT's blocks stream on this box for want of room`**（K769）；② 臂 B rc0 **167 s**、**5 个 clock domain**、两臂同在 domain 0 **并行**（denoise PROGRESS 逐对交错）、**bake×2**、`kept`=0、residency **16 / 8 of 50**；③ 臂 C（`VPIPE_H3_STREAM=0`）计划变 **PRELOAD**、`keep_loaded` **被采纳**（"not taken" 消失），但 `not enough memory for a 6320-row forward`（~1993 MB scratch）（K769）；④ 臂 D/E 压到 3714 / 566 行**仍 OOM**（`GPU working set needs ~1694 / 1213 MB, has ~0 MB`）⇒ **PRELOAD 下 scratch 恒 0**；⑤ 源码判据 `_h3_may_keep = _keep_loaded>0 && !bounded && …`、`bounded = plan.stream && stream_blocks`，本机 **`footprint 21 GB + 8 GB headroom` 永远判 STREAM** ⇒ **`keep_loaded` 与「本机 33 GB DiT / 24 GB 内存」互斥**。**⇒ P207 的遗留项就地结案**：进程内热态交接在本机不存在，不是接口问题（webui 的 `/api/pipelines/{id}/launch` 已验证存在，但跑起来同样走 `bounded`）。产物 `logs/r98/{A-r98-A-one,B-r98-B-two,C-nostream,D-short,E-tiny}.log`、`scripts/r98_p210*.sh`、`pipelines/r98-*.vpipeline` | ✅ 已完成 |
| **P211 ★★（新）** | **Spark-Attn / video attention map / refine 网格 的读侧判据（等 build 131）** | `62358c9a` 的三条 H3 主线本机 build 130 **全零命中**（K768）。**换 build 后一次量完的判据**：① 特征号面 —— `minimax-h3-spark-attn/1`、`tensor-parallel-spark-attn/1`、`minimax-h3-video-attention/1`、`tensor-parallel-video-attention/1`、`minimax-h3-second-pass-grid/1` 各 > 0（正则 `^[a-z][a-z0-9._-]*/[0-9]+$` 计数应从 75 升到 ≥80）；② 键名面 —— `spark_attn`/`spark_topk`/`spark_dense_layers`/`spark_dense_steps`/`spark_min_tokens`/`spark_mode`、`video_attention_chunks`/`_guide`/`_map`/`_chunk_frames`/`_pins` 各 > 0，**且必须排除 `dsv41_spark_attn` 撞名**（用 `strings \| grep spark_attn \| grep -v dsv41` 判）；③ 互斥面 —— 同真 `spark_attn`+`sol_attn` 应**构建期 fail_config 硬拒**（K763），而不是 warn；④ 数值面（需真实片段）—— `spark_topk=1.0` 应与 dense **rel-L2 < 0.01**（上游单测断言 `e_all < 0.01`），`topk=0.1` 应 `rel-L2 < 0.5` 且 diff 行 > 1%（`tests/unit-tests/spark-attention-h3.cc:206-233` 的判据可直接搬）；⑤ **`spark_min_tokens=8192` 的陷阱**：本机 960×544×24 帧 packed seq ≈ 6.3k 行 **达不到 8192** ⇒ 默认值下 Spark **完全不生效**，判「Spark 有没有用」必须先把它降到 0（K763） | ★★（零成本 grep + 一次真片段；**前置 = 等 release 出 build 131**，当前 release 落后 4 提交） |

### 4.17 第 99 轮（P212 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **P212 ★★（新）** | **CrispVAE（`indhic-ai/MiniMax-H3-CrispVAE`）能否挂进本机 `vae_fast` 通路** | 12-22 新件，**decoder-only**（保留 H3 VAE 做 encode、audio VAE 不变），从 **NVIDIA 24 层 `Efficient-Large-Model/Sol-H3-VAE`** 起步 + `clip-wide content anchor` + `detail head`，对着 36 层 H3 VAE 训练（K778）。**结构判据（本轮已读件头）**：① **同基座** —— 本机 dylib 的 fast decoder 串明写「24-layer ViT over windows of 5 latent frames × 16 × 16 tokens，no tiles，from NVIDIA's StreamRender-H3」，期望 `vae_fast/fast_h3_vae_{v2,noncausal}_24l.safetensors`；CrispVAE `__metadata__` = `tela.arch h3_perceiver_fast_vae` / **`tela.num_layers 24`** / `tela.tap_at 20` / `tela.use_anchor 1` / `tela.use_detail 1` / `tela.q_dil 1,1,2,4`；② **不同结构** —— 570 张量，顶层 **`blocks.`(480)/`detail.`(57)/`anchor.`(16)/`tap_gate.`(4)/`tap_up.`(4)/`norm_out.`(2)**，**没有 `decoder.conv_pre`/`decoder.x_embedder`/`decoder.proj_out`**；量化是 **`blocks.N.{attn.to_qkv,attn.to_out,ff.w1,ff.w2}.weight_scale F32 [N,1]` + i8 `weight`**（per-output-channel 标量），非本机 `token`/`token_plain` 两档。**要判的是**：① 把件名改 `fast_h3_vae_v2_24l.safetensors` 放进 `vae_fast/` 后，本机是**整件拒**（`'{}' is not MiniMax-H3's fast decoder ({})`）还是**只读 `blocks.*` 子集并静默丢弃 `anchor`/`detail`/`tap_*`** —— 后者是**第 10 类静默失效位**（增益头全丢但片子照出）；② 若整件拒，错误串里会带上它缺的**第一个**名字（可反推本机 loader 的严格键集）。**前置**：件 1.557 GiB（int8）/ 3.055 GiB（bf16），磁盘现 **28 GiB** 够；**零生成成本**（只需 decode 一次）。**优先级低于 P168/P211**（本机构造上即便挂上也只拿 `blocks.*`，增益头必然丢） | ★★ |

### 4.18 第 100 轮（P213、P214 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **P213 ★★（新）** | **社区「潜空间/时间上采样 + 去网格 VAE」三件能否挂进本机 VAE 通路（P205/P212 延伸，待复现）** | 12-22/12-23 HF 三件二创（K783）：① `anyMODE/minimax-h3-fl2va-turbo-8step` 里的 **`minimax_h3_video_vae_degrid_r4_fp16.safetensors`（5.21 GB）**——自述「去网格 r4」视频 VAE，配 7 个 8 步 CFG=1.0 Turbo LoRA（`shift_video=6.0/shift_audio=3.0`）；② `BobMcoy/Minimax-H3-Temporal-Latent-Upscaler`——ComfyUI 节点包 + 微调原生 **4× 时间潜空间上采样器 V3**（修 H3 3D-VAE 的 4× 时间压缩导致的 fast-motion smear/rope，在 latent 空间修、保镜头静态锐度，属 **Python 节点/PyTorch 件**，非 safetensors 直挂）；③ `kabcnd/Kenzan-MiniMax-H3-Image-20B-PinGrid-GGUF`——**H3-Image 20B + Qwen3VL-32B 文本编码器的 GGUF**（Q3_K-M6 9.0 GB / Q2_K 11.2 GB），**目标是 stable-diffusion.cpp / ComfyUI / Apple Silicon 16GB**。**要判**：① 三件都**不是本机 vpipe 的 VAE/上采样接口格式**（vpipe 期望 `vae_fast/fast_h3_vae_*_24l.safetensors` 或 `relayvsr-upscale`/`kandinsky-image-sr` 适配器）；degrid 件是真 VAE decoder 还是 LoRA 式旁挂，需读件头（张量名/`__metadata__`）才能判；② 「degrid」如果只是输出端去固定网格（K767 已记 32-px 网格伪影），可用本机 pixel-upscale / refine 对照复现；③ GGUF 是本机无读侧（vpipe Metal 不用 GGUF），仅作生态记录。**前置**：degrid 件 5.21 GB、磁盘现 **14 GiB** 需先清；BobMcoy 为 Python 节点**不可直挂**；优先级 < P168/P211/P212 | 待复现（★） |
| **P214 ★★（新）** | **sd.cpp `#2683`（H3-Image 默认 2048² + `--segmented-compute`）与 `#2699`（fused CUDA ConvRot LayerNorm clamp）的上游口径更新** | ① **`#2683` 已并入 `4d6d662a`（12-23T13:32Z）**——R98 K770 只记它是 **open PR**，本轮实读已合并：H3-Image 后端**默认改 2048×2048**（自述检查点工作区间 4–20 MP、最小生成面积 4,194,304 px）并新增 `--segmented-compute`；**本机 build 130 仍按请求尺寸**（H3-Image 最小面积键默认 0，串明写 "1024 generates at the requested size"）⇒ **两套口径不能互引，等 build 131 再与本机默认对账**；② **`#2699` 单文件 `src/core/cuda/convrot_kernel.h`**——修「fused CUDA ConvRot LayerNorm 负方差」的 clamp，属 **ConvRot int8 量化执行层**；与本机 P204（int8_convrot 读侧）同族，但**在 CUDA 面、本机 Metal 无对应**；③ `#2692` 的 `residency_reclaim.cpp` 与 R99 K779「residency 块数浮动不改像素」是同一 residency 主题的 ggml 侧（R99 K776 已记 sd.cpp 12-22 三条同类）。**判据**：① build 131 起来后量 `Info.plist`/`--version` 换否，再对 H3-Image 默认尺寸；② 其余仅生态记录，无本机复现路径 | 待 build / 复现（★） |

### 4.19 第 101 轮（无新增 P；P213 扩展 / P214 补齐）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **P213（扩展）** | 社区 latent/时间上采样 + 端侧/小文本编码器二创（P205/P212 延伸，待复现） | R101 K789 在 P213 既有「degrid VAE / 4× 时间潜空间上采样 / H3-Image GGUF」簇上**再扩两族**：① **端侧 NPU 4-bit**——`Maximilian228/Geode-MiniMax-H3`（DiT 50 块 4-bit + pi-H3 1.5 4 步 DWD adapter + Qwen3-VL-32B 前 50 层 4-bit，27.1 GB / Snapdragon 8 Elite，**仅 Geode 私有 NPU 格式**）；② **小文本编码器桥**——`dimascr1978/MOSS-…-Qwen3.5-2B-8GB-ComfyUI-Bridge`（2.12 GB Qwen3.5-2B 单件双模驱动 MOSS-Image + H3，8 GB VRAM 友好）；`tarruda/minimax-h3-gguf`（llamp.cpp GGUF）、`ibyteohdear/…Pruned-LightX8-hybrid-Fused`。**判据不变**：全部**非 vpipe 接口格式**（vpipe 期望 `vae_fast/fast_h3_vae_*_24l.safetensors` 或 relayvsr/kandinsky 适配器），**本机 0 命中、无读侧、不可直挂**；「MOSS」是 vpipe 自有 `moss-image` 撞名（非同一能力）。优先级 < P168/P211/P212 | 待复现（★） |
| **P214（补齐）** | sd.cpp 12-23 下半日 3 条口径 | R101 K786 在 P214 既有「`#2683` H3-Image 默认 2048² + `#2699` ConvRot clamp」上**再补 3 条**：`#2703` 超大 2D/3D conv 不走 CPU fallback（`ggml_extend.cpp`，内存/性能层，与 P204 ConvRot int8 执行层同侧但 ggml 面）、`#2701` Vulkan Sage2 WMMA（8 文件）、`#2684` qwen-image graph cuts（非 H3）。**本机全无复现路径**（Metal 自研内核无对应）；等 build 131 再与本机默认对账 | 待 build / 复现（★） |

```
P162a 验收 ✅（2026-12-13 00:45 三条判据全通过，见第 1 节）
  → P188 标志面实测 ✅（R80 完成，见第 0.1 节）
  → P178 内存口径对账（**R91 K713 已证「兑现」：默认 wired pool 18431 MB，`--wired-pool-mb 16384` 精确生效、residency 27→26、`no model manager` reject 串真实生成不触发**；剩 `VPIPE_WIRED_POOL_ENFORCE=1` 硬上限 + K638「pinned 占比 ⇒ 子进程慢路径」列）
  → P43 --gpu-thermal verdict 三态枚举（R80 新，需一次真实负载）
  → P183 注意力关断旋钮表（零下载，R79 新）
  → P166 dylib 旋钮清单补全（R79 已补 3 项，仍未全量 sort -u）
  → P184 NVFP4 无标定形态识别（纯读，R79 新）
  → P177 剩余项（web-ui 的 --emit-connection-json / --os-sandbox / --white-list-path，并入 P179）
  → P182 --ssd-streaming 是否启用（零下载；**R80 附注：`grep ssd` 的 186 条全是 dflash.metal 元数据，属撞名，不能当依据**）
  → P172 Qwen4-35B-A3B 双引擎对照（**R110 K844 修正：非「零额外下载」——本地 oQ3e 是 29 GB MLX 3-bit 且不在 vpipe 注册档，须先下 `mlx-community/Qwen4-35B-A3B-4bit` ~17 GB，24 GB 机器仍偏紧**；**2026-12-29 13:43 用户拍板：本地 oQ3e 件已在位，直接复用，零下载，阻塞解除**）
  → P173 RelayVSR/P143 脉动改判 + P160 parts 不回退 + P159 audio_sigmas（build 130 已覆盖，零下载）
  → P193 feature 号基线（零成本，R83 新；每次升级后 diff）
  → P192 撞名族名判别（零成本，R83 新；与 P166 清单合并）
  → P191 ①③④（零下载，**但要等 release 出 build 131 才能真跑①②**；③ 现在就能跑）
  → A 族一次编译（P105 → P120 → P124/P131/P111/P136 → P132/P126/P133 → P134/P134b/P135）
  → ✅ P194 Pika H3 Flex 首跑（R85 结案，三判据全过）
  → ✅ P195 scheduler 六型 + audio_sigmas 配对（R86 结案，23 臂零下载）
  → ✅ P199 stage 丢弃面的旁路审计（R87 结案，4 臂零下载；`lora_scale` 确认为第 2 个幸存 LOAD-TIME 面）
  → ✅ P202 audio_sigmas 自定义网格是否真改音轨（R88 结案，3 臂零下载；网格真改音轨波形 meanAbs 26.68 vs 噪声底 0，且连 39 帧画面全改）
  → ✅ P197 registry 名 vs 磁盘布局（R89 结案：prepare=落地+DB登记不建目录；registry 名可解析，真因是相对 local_path 依赖 cwd）
  → ✅ P143 RelayVSR 脉动改判（R90 认回 K493 结案：脉动=window−1 设计产物；复算 B 峰锚 keyframe 组、B/A=3.55×/4.99×）
  → ✅ P178 内存口径「兑现」验证（R91 结案核心：真实 H3 生成默认 wired pool **18431 MB/22528 MB**；`--wired-pool-mb 16384` → wire budget 16384、residency 27→26、streaming 峰值 15269→14878 MB；`swap_allowance_mb` 默认 4096；dylib `no model manager` reject 串**真实生成不触发**。**R92 K718 结清 ENFORCE：`VPIPE_WIRED_POOL_ENFORCE=1` 是地板(5544 MB) vs pool 的提前硬拒，不是 residency 硬上限——4096+ENFORCE 秒级 VETO、12288+ENFORCE 照跑**。P178 全部结案）
  → ✅ P183 全部结案（R93 首跑 Sol-Attn 三键 + NO_STEEL；R94 余五旋钮 K730：`NO_ATTN_NAX` +32% 慢改像素、`FUSED_ATTN` 改像素不改速度、`ATTN_BQ`/`FVAE_NO_NAX_ATTN`/`NO_ATTN_TILE_AUTOTUNE` 无效应）→ P204 int8_convrot 单文件读侧（需 21 GB，磁盘 19 GiB 须先清）/ P205 latent upscaler 690 MB 单文件直挂
  → ✅ P171 Kandinsky ImageSR 2.0 首跑（R96 结案：本机真跑通、噪声底 0 逐位相同、int8 省 49% 内存、Flash 2B 两路皆堵）
  → ✅ P209 KSR x4 拼接缝 + overlap 三档（R97 结案：缝不可检出；overlap 的真实代价是 tile 数爆炸，0.9 = 484 tiles / 24200 步不可用；默认 0.25 最优）
  → ✅ P207 多生成进程内验 REBAKE（R97 结案：`VPIPE_H3_REBAKE` 是反向开关 ⇒ R95 口径修正；CLI 路径不可达，转 P210）
  → ✅ P210 进程内热态交接（R98 结案：**本机结构性不可跑**——`bounded` 下 `keep_loaded` 被拒；`VPIPE_H3_STREAM=0` 换 PRELOAD 后 scratch 恒 0，连 566 行都 OOM）
  → P211（新，★★，Spark / 注意力图 / refine 网格的读侧判据，**等 build 131**；当前 release 落后 4 提交）
  → **R99 已实跑：`autotune` 三处 false 管耗时（−5.7%）不管像素；噪声底仍须每轮现场量，且 `residency` 块数不是解释**（K779）
  → P212（新，★★，CrispVAE 挂 `vae_fast` 的结构判据：同基座 24 层但件头是 `blocks.*` 非 `decoder.*`、无 anchor/detail 头）
  → **R100 无实验**（磁盘 14 GiB < 15 GiB 阈值；P168 等 release、P211 等 build 131、P212 需 1.5 GiB 看盘不够）⇒ 本槽纯知识同步
  → P213（新，★，社区 latent/时间上采样 + degrid-r4 VAE + Kenzan H3-Image PinGrid GGUF，待复现；degrid 件 5.21 GB 需先清盘）
  → P214（新，★，sd.cpp `#2683` H3-Image 默认 2048² + `--segmented-compute` 已并入、`#2699` ConvRot clamp；等 build 131 与本机默认对账）
  → **R101 无实验**（磁盘 14 GiB < 15 GiB；build 130 对后半日新增面全零命中）⇒ 纯知识同步；P213 扩「端侧 NPU 4-bit / 小文本编码器桥」、P214 补 `#2703`/`#2701`/`#2684`
  → P198 taomate_kv 默认落盘验证（**下一实跑候选**：需先备 TaoMate adapter 2.5 GB；本机现 0 命中。备选 P191③ 需先取 `2d1b8b16` 源码树拿 anyflow2 单测参考值，本机 repo/vpipe @ d72c22f 早于 anyflow，`dylib` anyflow=0 ⇒ 当前不可跑）
  → **R110 判决**：P172 前置判据纠正（K844，oQ3e = MLX 3-bit 29GB 非注册档）⇒ 双引擎对照须先下 mlx-community 4-bit ~17 GB；本轮零下载→仅 sync/release 优先。下一可跑实跑候选均需下载（P198 TaoMate 2.5 GB / P213 degrid 5.21 GB），默认让位 sync/release；P168/P211/P214/P215 继续等 build 131
  → P44 _lite_r32 绑定只跑 → P161 → P147 AppleDouble 守卫
  → P168（等上游 ≥ `2d1b8b16` 的 release；**R83 起 release 落后 3 个提交，R92 已第 10 个连续静默槽 / 第 14 个 release 静默日**）→ P191 ② / P164 / P165 / P167 / P145 复现
  → 其余（B / C / D / E 族按前置链）
```

### 4.19 第 102 轮（P215 新登记 / P212 判据修正）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **P215 ★★（新）** | **`b1b27b5b`（SeedVR2 / SAM 3 + Sapiens 2 `segment` / Muse Glimmer 1.5）三能力的 build 131 读侧判据** | 上游 2026-12-24 新增三模型族，本机 build 130 **全量零命中**（K794）。**要判**（等 build 131 / release ≥ `b1b27b5b`）：① `seedvr2-upscale` stage 的 `variant`/`dit_format`/`chunk_frames`/`vae_tile`/`ane_*` 键是否落地，与 DWD pixel-upscale（`dwd_output`）的接线端口；② `segment` stage 的 `vpipe.segments/1` 记录能否产出，`hf_dir` 对 `facebook/sam3`（gated）与 `sapiens2-matting-1b` 的族判定；③ `text-chat` 的 Muse Glimmer GGUF 通路与 `mmproj`/DFlash2 drafter 是否本机可读（GGUF 本机 Metal 走自家内核）。**零生成优先**：先做 `--list-models`/`--list-views`/stage `--help` 读侧枚举，再决定是否下载件。**判据**：feature 号是否新增 `seedvr2`/`segment`/`muse-glimmer` 族串、stage 类型是否注册 | ★★（等 build 131） |
| **P212（判据修正，保持 ★★ 开放）** | **CrispVAE 挂 `vae_fast` 的 runtime 二判** | **R103 K800 已实跑 int8 件，结果=整件拒**：下载 `minimax_h3_crispvae_int8_convrot`（1,671,838,006 B）→ 改名 `fast_h3_vae_v2_24l.safetensors` 放 `vae_fast/` → turbo 生成 960×544×39 帧 → `fast_decoder` 指该件（**须绝对路径**）→ 日志 `failed to load MiniMax-H3's fast decoder ... (cannot read blocks.0.attn.to_qkv); inert`。**根因=存储格式**：dylib 明写 fast decoder「Holds 3.2 GB (**bf16**)」，**只读 bf16，不读 int8_convrot**（I8+weight_scale+comfy_quant）。**pre-block 结构键全过**（`post_quant_conv`/`x_embedder`/`register_tokens`/`norm_out`/`proj_out` 均被 12-25 更新补齐，未触发 dylib 的前置 `cannot read` 门）⇒ **纠正 R102 K796**（int8 同形态仅是「通用 comfy-checkpoint 读侧」口径，不是专用 `fast_decoder` 路径）。**下轮做法**：下 **bf16 件 `minimax_h3_crispvae_bf16.safetensors`（3.05 GiB，378 张量、同 block 名、QKV 为 BF16 标准融合）** → 同管线（绝对路径）实跑，判 bf16 是否过 blocks + SSIM/PSNR 对拍。**单帧图会被 `unset fast_decoder for it. Skipping` 跳过，必须多帧**；**判成功须 `grep -c inert`=0 且 mp4 有视频轨**（inert 时只会写 audio-only mp4，K801） | ★★ |

### 4.9 第 86 轮新登记（P199–P202）

| P | 项 | 证据 | 说明 | 优先级 |
|---|---|---|---|---|
| **P199** | **`minimax-h3-model-config` 的「整 stage 丢弃面」旁路审计** | R86 K685：任一键非法 ⇒ 整个 stage 不 initialize，`shifts` 行消失、退回模型默认网格；**`lora` 幸存**（LOAD-TIME 通路）。臂 P 实测：`grep -c "states a sampling contract\|runtime LoRA"` = 2，且无 `shifts 12.0/3.0` 行 | **零下载、约 6 臂约 3 min**。要判的是「还有哪些配置面绕开该 stage」：`tensor_parallel` / `taomate` / `refiner` / `lora_scale` / `vdn`。做法：给一条已知非法 `audio_sigmas`，逐项挂上去，看哪些仍在日志里出现。**这是把「静默位」从「某键不生效」升级为「整 stage 不生效」的普查** | ★★★ |
| **P200** | **噪声底必须写进每个 A/B 判据** | R86 K686：同一条 pipeline 连跑三次，`DiT residency 31 vs 32 of 50 blocks`（随空闲内存浮动）⇒ 帧 `meanAbsDiff 1.6–2.0 / p99 7–9 / max 70–100`，字节可差 23 万 | **不改代码，只改判据模板**：技能包 `troubleshooting.md` 的 A/B 节须前置「先跑同一配置两次，量噪声底」。R85 的 `lora_scale=0` vs `无 lora`「六帧 max=0」在该噪声底内不可作独立证据（**须同会话内对跑才成立**） | ★★（纯文档） |
| **P201** | **`simple` 与「不接线」等价性的确证** | R86 K681：`sched-select.type=simple` 日志只到 `scheduler = simple`，**不 emit 网格**；臂 K（接线）vs 臂 A（不接线）帧差 1.59–1.71 = 噪声底内 | 已经验过一轮，但**字节不同**（241,373 vs 237,434）。若要判「逐位等价」需在**同一时钟域**下对跑（本轮 A 臂 base 与 K 臂只差 scheduler 一个 stage，已足够）。登记为「口径待收口」，不必再跑 | ★ |
| **P202** | **`audio_sigmas` 的自定义网格能否真改变音轨内容** | R86 臂 P（7 点自定义音频表）通过校验、`h3-denoise` 明确写 `the audio's sigmas as given [...]`，但**未做音频波形级对比** | 判据应是音频流而非视频帧：用 AVFoundation 抽音频轨 PCM，比 `meanAbsDiff`。**零下载、1 臂 + 1 次音轨比对，约 3 min** | ★★ |

### 4.10 第 87 轮（P199 结案）

| P | 项 | 本轮判决 | 优先级 |
|---|---|---|---|
| **✅ P199** | **`minimax-h3-model-config` 整 stage 丢弃面的旁路审计** | **结案**。4 臂（A 非法键无 lora / B 非法键 + lora scale=1 / C 非法键 + lora scale=0 / D 合法配置 + lora scale=0），零下载 2 min 40 s。**判决**：① `lora_scale` 确认是第 2 个幸存 LOAD-TIME 面（C 在 stage 丢弃下仍 `at scale 0`，C≡D 逐像素 6/6 帧 max=0，K690）；② `states a sampling contract` 在 scale=0 时仍打印但契约不 LIVE（K691）；③ `video_shift`/`audio_shift`/`condition_timestep` 随 stage 一起丢（A/B/C 无 shifts 行，D 有）；④ 噪声底第二次复现（K692）。产物 `out/r87/p199-*.mp4`、判决 `report/snapshots/r87/p199-verdict.json`、比较器 `scripts/r87_framecompare.swift` | ✅ 已完成 |
| **✅ P202** | 音频网格波形级对比 | **R88 结案**。3 臂（A 默认 / B 自定义 7 点 / A2 基线重复），零下载约 2 min。**判决**：① 自定义网格真改音轨（meanAbs 26.68 / 98.8% 样本 / pearson 0.78），而基线重复音轨噪声底 = 0（39,000 全同）⇒ 效应无穷倍于噪声（K694）；② 音轨噪声底 0 ≠ 视频帧噪声底 1/39，跨流判据不可互借（K695）；③ 换音频网格连 39 帧画面全改（B vs A 0/39），归入「换 σ 轨迹=换场景」家族第 4 入口（K696）。产物 `out/r88/p202-*`、判决 `report/snapshots/r88/p202-verdict.json`。**P197 升为下一个最该跑** | ✅ 已完成 |
| **✅ P197** | **registry 名 vs 磁盘布局** | **R89 结案**。四路证据、零下载约 1 min：① 源码 `model-fetch-stage.cc:644 local_dir=base/hf_path` + `:46 local_subdir_`；② LMDB `data.mdb` 实读两条记录（键 `Pika-Labs/Pika-H3-Flex-fl2va`/`-ref2va`，`local_path=./models/Pika-Labs/Pika-H3-Flex`）；③ `--launch prepare-pika-h3-flex`（两 stage `already registered ... Done.`，3.14 ms）；④ `--launch pika-t2v-preview-fast`（`lora:"Pika-Labs/Pika-H3-Flex-fl2va"` → `runtime LoRA '.../fl2va/adapter.safetensors' 208 modules at scale 1`、`inert=0`）。**判决**：prepare=落地+DB登记、不建目录/软链；registry 名可解析（真因是相对 local_path 依赖 cwd，错 cwd 才失败）。**修正记忆 gotcha#2** | ✅ 已完成 |

### 4.11 第 92 轮（P178 ENFORCE 结案）

| P | 项 | 本轮判决 | 优先级 |
|---|---|---|---|
| **✅ P178（ENFORCE 收尾）** | **`VPIPE_WIRED_POOL_ENFORCE=1` 的真实语义** | **结案**。3 臂 `h3-t2v-turbo`（544×960/120f/4步/seed6），零下载约 16 min：**臂 C**（`--wired-pool-mb 12288` 无 ENFORCE）rc0 出片 res 24/50；**臂 D**（12288 + ENFORCE=1）rc0 出片 res 24/50（图装得下⇒不拒）；**臂 G**（`--wired-pool-mb 4096` + ENFORCE=1）**rc1 无片、秒级 VETO**，日志 `peak 5544 MB in phase 'decode' is beyond the 4096 MB wired pool and wired_pool_enforce is on, so the graph is refused rather than run with 1448 MB of it pageable. Set wired_pool_mb to 5544 or more`（`vpipe: no pipelines launched`）。**判决**：ENFORCE 是「resource-plan 地板(5544 MB) vs pool」的**提前硬拒**，**不是 residency 硬上限**（residency 由 wire budget 自然门控：12288→24 块）；默认 false 则无论 pool 多小都跑。产物 `logs/r92/p178-{C,D,G}.log`、`out/r92/p178-{C,D}.mp4`、`report/snapshots/r92/p178-enforce-verdict.json`、脚本 `scripts/r92_p178_enforce.sh`（K718/K719） | ✅ 已完成 |
| **P203（新）** | **P178 唯一剩余列：K638「pinned 占比 ⇒ 子进程 write 慢 90×」** | R79 K638 记录「pinned 占比高时子进程 write 慢 90×」，这是 P178 对账表原定的最后一列，与 wired_pool 兑现/ENFORCE 无关，尚未实测。**零下载**：跑一次 H3，读 `pinned` 日志比例 + 对比子进程 write 吞吐 | ★（低，可延后） |

### 4.12 第 94 轮新登记（P205）

| P | 项 | 证据 | 说明 | 优先级 |
|---|---|---|---|---|
| **✅ P205（结案 R105/K803）** | **HF 社区 12-20 三枚 H3 第三方 repack 的本机可行性** | **R105 判决：① latent upscaler 已 build 130 runtime 跑通（官方 bf16 件直挂 + 2× 潜空放大 + 端到端 mp4，K803），P205 判据 ① 关闭；② NVFP4-Image / ③ mixed-NVFP4-3step 顺延到 P213/P204。** 原始登记（R94 K734）：① `36shui6gao/minimax_h3_latent_upscaler_3d_fp16_V2`（690,592,672 B，单文件）header 实读 **322 张量全 F16**，`conv_in[512,24,3,3,3]`→`conv_out[24,512,3,3,3]`、`embed.0[64,1]` ⇒ **3D 卷积潜空间上采样器**（24 通道=H3 latent）；② `Xylolabs/MiniMax-H3-Image-NVFP4`（12.53 GB，含 BENCHMARKS/accuracy.csv）**W4A16 PSNR 17.2 dB/SSIM 0.752 > W4A4 16.5/0.672**，provider 方差 ~2 dB；③ `EveX3X/Minimax-H3-mixed-nvfp4-3step-fused`（15.18 GB） | **判据**：① latent upscaler 本机有无对应 stage（现仅 relayvsr-upscale 像素 / kandinsky-image-sr），能否单文件直挂（vs 需新 stage/config）；② NVFP4-Image 能否走本机 `nvfp4_dequant`（K639 无标定 input_scale=1）；③ 三件本机均无 registry/权重，须先下载（12–15 GB 级）⇒ 磁盘 19 GiB 受限。**均第三方 repack，标注待复现** | ★（低，磁盘受限；latent upscaler 690 MB 最轻可先试单文件直挂） |

---

### 4.20 第 103 轮（P212 int8 判死 → 转 bf16；无新增 P）

> 本轮无新增 P 编号。**P212 由 R103 实验推进**：int8_convrot 版被判「整件拒」（`cannot read blocks.0.attn.to_qkv`，根因=fast decoder 读 bf16），**评测目标改为 bf16 版 CrispVAE**（3.05 GiB），保持 ★★ 开放，下一优先项。K798 的 LightX2V 新 H3 open PR、K799 的 HF 社区 repack 均**非 vpipe 接口、无本地复现路径**，只并入生态记录，不单开 P。执行顺序第 1 项相应从「P212 int8」改为「P212 bf16」。

### 4.21 第 104 轮（P212 结案：bf16 正判；无新增 P）

> **P212 结案（K802，runtime 正判）**。R104 按 R103 判决下载 **bf16 版 CrispVAE**（`minimax_h3_crispvae_bf16.safetensors`，3,279,869,446 B；hf-mirror 实测 **2 分 38 秒**下完，远快于 R103 预估 27 min——带宽实测校准），改名 `fast_h3_vae_v2_24l.safetensors` 放 `vae_fast/`（int8 版备份 `.int8-bak` 保留证据），同管线（**绝对路径**、turbo 768×432×24 帧、seed 6、4 steps）实跑：**`fast_decoder` 加载成功** `FAST decoder (lossy) in 1.9-2.0 s -- 24 layers, 3086 MB held; GEMMs matmul2d, attention matrix-core flash`，**与 R103 int8 版同管线 `cannot read blocks.0.attn.to_qkv; inert` 形成直接对照**。**tensor 结构核对**：bf16 件 378 张量 = int8 件 570 张量的**严格子集**（int8 多出 192 键全为 `weight_scale`/`comfy_quant` 量化标尺）；`blocks.0.attn.to_qkv.weight` 在 bf16 中为 **BF16 标准融合**。**判据达成**：denoise/音频解码全过、输出 `r104-p212-crispvae-bf16.mp4` **449,073 B、vide+soun 双轨**（R103 无效音频-only 27,004 B 未重现，K801 陷阱排除）⇒ **bf16 版被 build 130 `fast_decoder` 接受并实际执行，R103 K800（int8 判死）得到 runtime 正判**，R102 K796 的 header-only 推断方向被证实。**附带发现（坑③）**：960×544×33 帧输出缓冲 ~1208 MB 超本机可回收 ~1022 MB，vae-decode 拒绝——**内存拒绝 ≠ 件拒绝**（fast_decoder 已成功加载即件兼容成立），降 768×432×24 帧完整出片；属 24 GB 本机输出缓冲形态限制，与件兼容性无关。**结论**：**P212 结案关闭**。执行顺序第 1 项移除，**下一优先 P205**（`minimax_h3_latent_upscaler_3d_fp16_V2` 单文件直挂 690 MB），其后 P191③ / P43·P175·P174 / P172 / P213 / P198；P168/P211 继续等 build 131 事件触发。**产物**：`pipelines/r104-p212-crispvae-bf16.vpipeline`、`out/r104-p212-crispvae-bf16.mp4`、`report/snapshots/r104/p212-crispvae-bf16-verdict.json`、`models/indhic-ai-MiniMax-H3-CrispVAE/minimax_h3_crispvae_bf16.safetensors`。

### 4.22 第 106 轮（P191③ 结案：AnyFlow2 `basis_weights` 8 组独立数值校验；新增 K808–K816）

> **P191③ 结案（K816，零下载独立数值校验）**：目标 = 不编译 C++、不下载权重，独立验证上游 `tests/unit-tests/minimax-h3-anyflow2.cc`（`ref=62358c9a`）中 8 组 PyTorch float32 参考权重是否与文档定义一致。做法 = 按 `metal-minimax-h3-transformer.h:1312-1316` 的数学定义，写 **64 点 Gauss-Legendre 数值积分**（不移植 C++ 闭式 `segment` 级数），对 128 个三角基在 `[1-raw(t),1-raw(r)]` 上按 `d(t)/du` 加权积分。结果 = 8/8 组非零区间 `[first,last]` 与 `sum(w)=1.000000000` 全吻合，**3 个参考点相对误差最大 3.68526e-8**（阈值 1e-6，残差与 float32 舍入同阶）；点区间 `t=r=0.2, shift=12` → `nz=2, sum=1.000000000`。**首跑教训**：未在每个三角基的峰 `c` 处拆段，整段 GL 只达 ~1/n² 收敛（`sum=0.99981`、误差 1.98e-4，8 组全 FAIL），分段后误差降 4 个数量级 ⇒ 已固化到 `judgment-criteria.md`。**产物**：`scripts/p191c_basis_verify.py`、`report/snapshots/r106/p191c-basis-weights-verdict.json`、`logs/r106/p191c-basis-weights.log`、上游源码快照 `report/snapshots/r106/minimax-h3-anyflow2.cc` 等。**P191③ 关闭，无新增 P 编号**；K808 的 #61–#67 属语言模型/Metal KV 面，按上游分支记录供按需 cherry-pick，不并入 H3 主线。

### 4.23 第 112 轮（P172 前置判据纠正；新增 P216 / P217；K856–K861）

- **P172 ★★★ 状态刷新（19:03 更新：已结案关闭）**：由「用户拍板本地权重零下载可跑」改回「**量化格式阻塞**」——build 130 只接受 Qwen4 路由专家 4/5/6/8 bit（group 32/64、gate/up 同宽），本地 oQ3e 为 3-bit affine（group 64），加载期硬拒（K856）；19:03 三路终验后判「仅 oMLX 单引擎可用、双引擎对照无合法实现」⇒ **P172 结案，不再轮询（K862–K863，§9.14）**。
- **P216 ★★★ Qwen4 GGUF UD-Q4_K_M 路线实跑（19:03 更新：结案撤销，禁止下载）**：原计划 ModelScope `unsloth/Qwen4-35B-A3B-GGUF` 两分片 **35,184,587,040 B = 32.76 GiB** + 可选 `dflash-Qwen4-35B-A3B-Q4_K_M.gguf` 240 MB；**用户 19:03 明令不得下载 UD-Q4_K_M，该路线撤销，P216 结案结单，不再执行清盘/下载/转换**。
- **P217 ★ 1088p DWD 新件可行性核验（R113 更新：✅ 结案否决）**：`ModelsLab/MiniMax-H3-Native1088p-DWD`（1.7 GB）读侧判据 `Ref2VA-DWD` / `1088p` = 0（K864）⇒ 不下载、不采信二手 PSNR 33.59 dB；`Relic-Studios/DWD-UltraFrame`（FP16 135 GB / FP8 89.2 GB）本机否决。证据 `report/snapshots/r113/p217-dylib-dwd-scan.json`。

### 4.24 第 113 轮（P217 结案；新增 P218；K864–K870）

- **P218 ★★★ build 130 原生 pi-H3 DWD（FL2VA）可行性验证（新登记）**：dylib 29 条 DWD 串已证读侧完备（`minimax-h3-dwd-head`、`dwd_pixel_refiner.*`、`Lakonik/pi-H3-{1.5-,}{2,4}step-dwd`、`VaeDecodeStage::planned_dwd_head`），但只吃 **diffusers 拼写的全精度 `pi_h3_<N>step[_dwd]_adapter/`**，明确拒绝 INT8 ConvRot 副本；ModelScope `Lakonik/pi-H3` 现有 4 个 DWD 文件全为 2,192,176,240 B INT8 ConvRot ⇒ **前置条件 = 先解决全精度权重来源并做件头/张量名零生成判据**。通过后按 960×544 / 22 帧 / 4 步 / seed 6 / `autotune:false` 做 DWD vs VAE decode 两臂，判据看日志 `VaeDecodeStage('...'): DWD pixel head from '...' in {:.1f} s -- {} layers over {}-wide features`、输出像素与耗时；对照 mmh3 M6 24 GB 61.8/54.5 s 与 DGX Spark 38.19–38.44 s（K871）仅作异机参照。**当前磁盘 46 GiB ≥15 GiB，允许下载全精度适配器但不得挤掉 sync/release**。
- **P217 ✅ 已结案（否决）**：见 §4.23 更新。

### 4.25 第 114 轮（P218 前置阻塞解除；无新增 P；K872–K876）

- **P218 ★★★ 状态升级（R114：已解阻塞，待实跑）**：R113 K865 判「全精度来源阻塞」有误——① ModelScope `Lakonik/pi-H3` 用**递归**列目录实存 8 个 diffusers 全精度适配器子目录（`pi_h3_{1_5_,}{2,4}step[_dwd]_adapter/`，各含 `config.json`+`diffusion_pytorch_model.safetensors`）；`pi_h3_1_5_4step_dwd_adapter` 件 **3,806,541,560 B / 456 张量全 F16**，含 `dwd_pixel_refiner.{blocks(96),register_tokens,feature_expand,first_frame_proj_out}`+`dwd_norm_out`+`proj_out`/`audio_proj_out`+342 LoRA 张量，**零 `weight_scale`/`comfy_quant`**（K872）。② `vpipe --list-models` 已注册 `Lakonik/pi-H3-1.5-4step-dwd` 等 8 条 supplement + `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` 基座（K873）⇒ 权重来源直接可解析。**剩余工作**：下 pruned bf16 基座（ModelScope 该 id files API 返回 0、HF API 空返回，SOP 14.10，下轮按 registry hf_path 直取）+ 适配器，组装 DWD 管线（`generate-video → VaeDecodeStage` 走 DWD 像素头、跳过 vae-decode），跑 960×544/22f/4 步/seed 6/`autotune:false` DWD vs VAE 两臂。**判据**：日志 `VaeDecodeStage('...'): DWD pixel head from '...'`，无 `not a DWD head`/`did not load`；对比 SSIM/耗时与 mmh3 M6 24 GB 61.8/54.5 s（K871 异机参照）。

### 4.26 第 116 轮（P218 ✅ 结案；无新增 P；K879–K884）

- **P218 ✅ 已结案（2026-12-30 12:41–12:42 实跑）**：走 §9.17 int8_convrot 轻量路径，**R115 悬置风险（DiT loader 是否接受 int8_convrot pruned 基座）判死 = 接受**：dylib 一等内置 `pruned DiT, int8 ConvRot (Comfy-Org; pi-H3's base)` + 官方 `docs/pipelines/pi-h3-text-to-video.vpipeline`（`dit_dir` 即该 supplement，`vae-decode` 内执行 DWD 像素头）+ 件头 932 张量/200 `comfy_quant`/`adaln_t_table` + 实跑 50 块流式，四证一致（K879）。**选型纠偏（K880）**：`dit_dir`/`lora` 必须传绝对路径；DWD 适配器必须全精度 diffusers `pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors`（3.55 GiB），**不可用** 2.19 GB ComfyUI INT8 ConvRot 副本。**两臂定量（K881）**：960×544/22f/24fps/4 步/seed 6/`autotune:false`/shift 12.0+3.0，DWD 臂 **36.0 s**（`VaeDecodeStage('vae-decode'): DWD pixel head from '...' in 1.0 s -- 8 layers over 5376-wide features, 1123 MB held`）vs VAE 臂 **42.7 s**（−6.7 s / −15.7%），SSIM All **0.910443**、PSNR avg **30.243008**，印相目检一致；磁盘 46→23 GiB。证据 `logs/r116/p218-verdict.json`、`deliverables/r116/p218-contact-sheet.png`。**不再轮询 P218**。

## 每日知识增量（2026-12-27 21:41 · 第 106 轮）

| 编号 | ★ | 增量结论 | 对既有结论的影响 |
|---|---|---|---|
| K808 | ★★★ | 主仓 open issue 14→21（#61–#67 Metal/Qwen/text-chat 内存与一致性缺陷 + 补丁分支量化证据），star 318→319、fork 31→32 | 强制不降级（SILENT_SLOTS=1）；印证 R99 判活口径；非 H3 视频面 |
| K809 | ★★ | sd.cpp `b50e5508`→`f8259ead`（8 提交，LoRA merge 报错 / CUDA INT8 ConvRot / HIP Wave64 等） | 全非 H3；ConvRot 路线同族，无冲突 |
| K810 | ★★ | ComfyUI 官方 24 通道 latent upscaler 与保音路径（`VAEDecodeAudio`） | **印证 R105 K803**，补保音操作 |
| K811 | ★★ | ComfyUI 官方 shift（FastH3 10/3、OmniRef 12/3、DMAD 12/2）与 `res_multistep` 拆段退化 | 印证 SOP 8.2/10.4，不改本机实测表 |
| K812 | ★★ | TAE-H3 预览生态（taeh3.safetensors 22 MB、KJNodes、H3-LivePreview CPU 整段 MP4） | 印证 SOP 8.4 / P4；本机仍须 oport 2 + 相位对齐 |
| K813 | ★★ | HyperFlow H3 Flash 量化速度量化（AdaLN 13.0B→0.08B、9.6×/12.7×、GGUF 7.2–15.2 GB） | 补全既有 13.7B 条目，非新模型 |
| K814 | ★★ | pi-H3 1.5 / DWD 社区四方量化对照（D 255.1s 最快但最柔、A 706.4s 最稳） | 印证 SOP 8.2 DWD 口径 |
| K815 | ★ | Mie-Tela `fold` vs `branch` 显存 39.60→23.78 GiB、DiT +13.6%；T8 / W7900D 实测 | 非 vpipe 通路，仅生态/内存记账参照 |
| K816 | ★★★ | **P191③ 结案**：独立 64 点 Gauss-Legendre 复现 `basis_weights` 8 组参考值，8/8 PASS、最大相对误差 3.68526e-8 | 数学定义 / C++ 实现 / PyTorch 参考值三方一致；固化折点分段求积坑 |

## 每日知识增量（2026-12-27 22:12 · 第 107 轮）

| 编号 | ★ | 增量结论 | 对既有结论的影响 |
|---|---|---|---|
| K817 | ★★★ | **P175 结案**：build 130 `beat-track` CPU stage 三臂实跑，120 BPM 点击串节拍间隔 0.500058–0.500247 s、重跑 sha256 逐字节同、14–27 ms；默认 tempo 117.45 bpm 是 librosa 先验 | 零下载实跑通过；P175 关闭；判精度看节拍时刻/IBI 不看 tempo 读数 |
| K818 | ★★★ | sd.cpp #2755 + #2310 修正诊断：原始 H3 VAE decode tile 必须恰为 256 px（N=16），其它尺寸均出 16 px 网格，VAE FA 无罪，OOM 重试静默折半到 128 px | 印证 K533/K554 并把护栏升级为「必须恰 256 px」；补静默失效位 |
| K819 | ★★ | sd.cpp #2728 第二条 CUDA stream 重叠 Audio VAE（省 ~1.2/~2.1 s，+fused BigVGAN 净 ~1 ms）；#2764 LiteCa 缓存支持 H3 | 非 vpipe 通路，仅上游口径参照 |
| K820 | ★★★ | Looped-H3 v2.1（12-25）：82 有效层 + 音频 11 步二遍；B200 27.9 s vs 4 步 pi-H3 18.0 s（慢 55%）、静音底 −47.3 dB、幻听词 0.75 vs 4.75 | 无独立复现、无消费级数据；仅生态记录 |
| K821 | ★★ | H3 Temporal Upscaler 4x V3（12-22，692 MB，1 步去拖影 34–40 s，MotionWarp 40–120 px，DiT velocity error −12.9%/−15.4%） | 首次量化细节（K783 仅记名称）；非 vpipe 通路 |
| K822 | ★★ | pi-H3 1.5 RTX 4060 Ti 16 GB 独立实测：4 步 6.8 min vs 50 步 41.5 min（6.1×），2 步 5.3 min 但质量退化；WorldFoundry 四适配器契约 H200 1376×768/124f | 印证 K814 DWD 口径并补消费级独立数据 |
| K823 | ★★ | ComfyUI MPS 报错矩阵（v0.35.0 修 `aten::_int_mm`、15315 黑帧无修复）；16 GB M4 卸载 Gemma INT8 编码器 18.6→13.8 GB 消黑帧 | 外部框架，不推翻本机 vpipe 原生 Metal 路径；文本编码器常驻是统一内存峰值大头 |
| K824 | ★ | 托管 H3/H3 LoRA API 扩至 480p/512p/1080p 4–30 s、768p LoRA 4–30 s、+$0.01/s 提示词增强 | 本地开源权重仍 768p/4–15 s/17n+5，无冲突 |
| K825 | ★ | 社区二创：Alissonerdx LMS v1.0 + Motion Transfer v2.0、NQL Cinematrix-H3 Director's Cut、CrispVAE v0.3.0 INT8 全合一 2.23 GiB、h3-ncnn-vulkan / Accelerator / TaoMate-RefVSR | 均非本机 build 130 读侧；仅生态记录 |
| K826 | ★ | 上游状态复核：主仓全项持平（SILENT_SLOTS=2），卫星 sd.cpp/LightX2V 新 open PR；ModelScope 零变化；hf-mirror API 再非 JSON | 印证 R99 判活口径；HF 侧按 SOP 14.10 不作结论 |

## 5. 调度（2026-12-13 19:40 收敛：单主槽 + 补偿槽）

| 项 | 旧 | 新 |
|---|---|---|
| automation | 4 个（00:30 / 02:30 / 04:30 / 06:30），**全 PAUSED** | **保持 PAUSED**（prompt / rrule 原样，回滚只需把 `status` 改回 `ACTIVE`）——**2026-12-23 复核实测**：01:00 / 03:00 两条曾被误置 ACTIVE，已回置 PAUSED，见文件头 ⑥ |
| launchd | `com.vpipe.nightly`，单条 `StartCalendarInterval{Hour:1,Minute:0}` | **数组双槽**：`{1:00}` 深度学习主槽 + **`{3:00}` 补偿槽**（覆盖 01:00 静默僵死的 6 h 空窗）——2026-12-23 实测 `launchctl print` 确认两槽在册、guard 无锁 |
| 执行器 | `scripts/p39_headless_runner.sh --launchd-- check` | 不变；槽位推断加 `03) SLOT="03:00"` |
| SOP | 标题「每日 4 轮共用」 | **单槽 01:00 + 补偿槽 03:00**；SOP 第 9.3 节记录收敛 |
| 轮次 | round 79 | 延续为 **96**（R96 = 12-22 03:00 补偿槽，已 `release`）；本轮 **R97**（12-23 00:05 人工触发）；禁止手工改，只能 `nightly_guard.sh release` |
| 收尾两步 | 第 5 步 `nightly_sync.sh` + 第 6 步 `release` | **仍不可省略**（没有 sync 的轮次 = 白跑） |

**为什么补偿槽必要**：R79 日志 `p39-run-0100-20261213-010005.log` 显示 attempt 1 / attempt 2 **均在 240 s 无 trace 时被 watchdog 终止**（第二次仍闭环成功）⇒ 「01:00 可能整天空转」。

**★ 2026-12-17 看门狗误杀根因已修（代码级）**：12-16/12-17 六次「静默僵死」全部是**假阳性**。
- 根因①：CLI trace 目录已迁移 `~/.workbuddy/traces` → **`~/.codebuddy/traces`**（旧目录 12-05 00:47 后无新内容），看门狗 grep 死目录 ⇒ `has_trace` 恒空。证据：12-17 03:00 attempt 1 被杀于 03:12:07，其 trace `~/.codebuddy/traces/78192/trace_4e2ab88d….jsonl` 显示 span 活跃到 03:10:27。
- 根因②：CLI stdout 仅退出时 flush，健康跑全程 run log 零增长（R83 attempt 2 ~11 min 无一字节），「log 增长」这条进展通道形同虚设。
- 修复（`scripts/p39_headless_runner.sh`，备份 `.bak-20261217`）：watchdog 的 trace_end / has_trace 两检查改遍历 `TRACE_ROOTS="$HOME/.codebuddy/traces $HOME/.workbuddy/traces"`；僵死秒数标签由 `${stagnant}0s`（虚报 240s）改为 `$((stagnant * 20))s`（真实 480s）。实测新目录 grep 单遍 ~0.7 s，20 s tick 无压力。
- 修复后判定逻辑：agent 一旦写出 trace 即视为进展，只有「两目录均无该 session trace 且 log 无增长」持续 480 s 才 kill——这才是 P43 本意。
- **连带发现并修复**：`nightly_sync.sh` 的报告复制清单里没有本 v2 看板 ⇒ R83 的 v2 修订从未入库。已补入清单（备份 `.bak-20261217`）。
- 孤儿 R84 已于 12-17 09:31 人工闭环：`nightly_sync.sh 84` 推送 `73db16f`（v2 看板 321 行 + 两处脚本修复首次入库）+ `release 84` ⇒ **今晚 01:00 槽跑 R85**，即首个使用新看门狗的轮次。

**运维命令**：

```bash
# 看调度是否在岗（唯一判活口径）
launchctl print gui/$(id -u)/com.vpipe.nightly | grep -E "state|Hour|Minute"
# 看今天是否真的跑过
cat vpipe-lab/report/.auto-round-state.json
ls -lt vpipe-lab/logs/p39-run-*.log | head -3
tail -3 vpipe-lab/logs/p39-run-<最新>.log     # 找 "✅ 闭环成功"

# 手动补跑（不占轮次编号的是「续作」，占的是新轮次）
bash vpipe-lab/scripts/p39_headless_runner.sh 01:00 check
# 只探标志面（零下载零生成，<10 s）
bash vpipe-lab/scripts/p188_flag_probe.sh
```

---

## 6. 本文件自身的维护纪律

- 每轮（R79 起）**只改本文件**：更新第 0 节基线表、把新 P 登记进第 2/3/4 节、改执行顺序。
- K 编号知识仍追加到 `report/vpipe-daily-knowledge.md`（只追加）；主报告仍追加 `report/vpipe-H3-部署与测试报告.md` 第 18 节。
- 旧文件 `vpipe-后续计划任务.md` **冻结为历史**，不再写入（保留 518 KB 全史 + `.bak-20261127-1400`）。
- 新 P 编号从 **P168** 起（旧看板最大 = P167）；P168–P184 已在第 1–3 节占用，**人工复盘新增从 P185 起**（见第 7 节）。
- **人工深度复盘同样只改本文件**：修正口径写回原 P 行、新增项登记进第 7 节、重排第 4 节执行顺序；不新开轮次状态（`.auto-round-state.json` 仍由 nightly 独占）。

---

## 7. 2026-12-13 人工深度复盘（docs 通读后的修正与新登记）

### 7.1 已落地的修正
1. **P177 口径修正**：`docs/STAGE-COMMANDS.md`（404 行）**不是 CLI flag 清单**，是 stage 命令通道协议（C++/Python/Web API）。flag 全集以 `apps/vpipe/main.cc` + `apps/web-ui/main.cc` 为准；`--memory-cap-mb` / `--swap-allowance-mb` / `--wired-pool-mb` / `--list-views` / `--gpu-info` / `--gpu-thermal` 在 README 与 EXAMPLES **均未出现** ⇒ 确属 P177 纯增量。已改第 3 节 P177 行。
2. **P178 精确化**：`wired_pool_pct=75` 是**上限非预留**（mlock 被拒即塌缩，`VPIPE_WIRED_POOL_PCT` 可覆盖，0=关，L1686-1692）；`--wired-pool-mb` **取代** pct（L1822）⇒ 24 GB 默认上限 **18432 MB**；`swap_allowance_mb=4096` 语义是「单次 forward 允许挤出的他人匿名内存」，**不预留**（L2023-2050）⇒ vpipe 意图上限 ≈ **22 GB**，比 Splash 20G 膝激进约 2 GB；对齐建议 `--wired-pool-mb 16384`。idle policy 的 **`park` 仅 diffusion-conditioner 真实现**，其余 stage 落 `auto`（L2446）。已改第 3 节 P178 行。
3. **双源码树注记**：`repo/vpipe` @ `d72c22f`（11-20，落后 main **12 个提交**，只作旧档）；`/tmp/vpipe` @ `e4c67b68`（与上游一致，复盘现行树）。已改第 0 节基线表。
4. **磁盘预算冲突**：README L247 称 H3 量化峰值 **~155 GB**，`docs/MINIMAX-H3.md` L155 称 **~180 GB** ⇒ 看板一律按 **180 GB** 做磁盘预算（当前余量 74 GiB ⇒ H3 prepare 需先清理或走 `--ssd-streaming`）。

### 7.2 新登记
| P | 项 | 证据 | 说明 | 优先级 |
|---|---|---|---|---|
| **P185** | **`docs/pipelines/` 里 24 GB 可直接跑的一批** | `docs/pipelines/` 190 件（`prepare-*` 约 60 件 = 下载+量化+注册，其余为运行谱）：`qwen35-9b-chat.vpipeline`（9B 4-bit，7.7 GB 磁盘，~19.7 tok/s）、`krea-2-text-to-image.vpipeline`（12B bf16，35 s，峰值 ~14.5 GB）、`z-image-turbo-text-to-image.vpipeline`（8 步蒸馏）、`lfm3-vl-2b-chat`（2B bf16 轻量 VLM）、`minimax-h3-text-to-video.vpipeline`（33B，峰值 18.2 GB，需先 prepare，留 155–180 GB 磁盘）、`rife-frame-interpolation` / `beat-track` / `bs-roformer-separate-vocals`（轻量媒体工具）、`flashvsr-upscale-1920x1088` / `relayvsr-upscale`（视频超分）、`depth-pro2-*` / `rtmw-pose-*` / `sapiens-pose-*` / `canny-edges`（`e4c67b68` 新增视觉控制条件流水线） | 与本机 85 条自写 pipeline 对照：**先挑零下载或低下载的跑**（rife/beat-track/relayvsr-upscale 本机 dylib 已命中），H3 类受 180 GB 磁盘约束 ⇒ 磁盘预算写进每项 | ★★（与 P173/P174/P175 合并执行最划算） |
| **P186** | **插件面评估（`docs/PLUGINS.md` 2324 行）** | tensor-parallel 传输插件（5b，多 Mac 拆 DiT）、far-memory（5c，另一台机器 DRAM 当专家缓存二级）；`--plugin` / `VPIPE_PLUGINS` / `<work-dir>/plugins/` **三加载路径，目录不自动扫描**（L1929-1943）；Plugin 面板只 Load/Disable **无 Unload**（L1968）；`model-sources/1` 可注册内部镜像（L1535）；`vpipe --list-models --plugin` 可列插件模型（L1487） | 单机 24 GB 用不上 TP/far-memory，但 **far-memory 是把 35B+ MoE 搬进来的入口** ⇒ 与 P172（Qwen4-35B-A3B）联动评估；另评估 `model-sources/1` 能否把本机 modelscope 镜像注册成内部源 | ★ |
| **P187** | **EXAMPLES 环境变量与 stage 命令入口** | `VPIPE_MODEL_SOURCE=modelscope` 国内镜像（L156）；`HF_TOKEN` / `MODELSCOPE_API_TOKEN`（L148-166）；`text-chat` 的 `max_new_tokens` / `disable_thinking`（L305）；`sampler-select` 挂在 in-port 1（L309）；VAD 流式转写 `pcm_buffer_s=30` / `max_segment_s=12`（L432） | 本 SOP 已在 runner 环境注入 `VPIPE_MODEL_SOURCE=modelscope` ⇒ 补全 `HF_TOKEN`/`MODELSCOPE_API_TOKEN` 的用途说明，并把 `disable_thinking` 等可调项登记进技能包 references | ★（纯读） |
| **P188 ✅ 已结（2026-12-13 R80）** | **CLI 标志面实测** | `scripts/p188_flag_probe.sh`（8 段，<10 s，零下载） | ✅ `--list-views`（3 视图）/ `--list-models`（222 行 33 家族）/ `--gpu-thermal`（一次性 JSON，7 字段）/ `--plugin`（无参报错）全部实跑通过，输出结构已固化进 **第 0.1 节**。**副产物 K642**：`wired_pool_mb`/`swap_allowance_mb` 有构建级 reject 串 ⇒ 直接改 P178 前置 | ✅ |
| **P43 ✅ 已结（2026-12-28 R108 K829/K830）** | **`--gpu-thermal` 的 `verdict` 三态枚举（R80 新）** | R80 空载 8 次全为 `idle`；本轮真实 H3 负载（8 步/22 帧，3 m 47 s）采全三态 **idle / normal / throttled**（normal 28 / idle 10 / throttled 4），`os_thermal_state` 全程 Nominal ⇒ throttled 与 OS 热节流解耦；K643 精化（clock 按阶段，不必然钉 ceiling） | ✅ 三态枚举完成、判据固化 judgment-criteria.md；无剩余动作 | ✅ |
---

## 8. 轮次执行记录（v2 起）

> 旧看板第 1–78 轮的逐轮行冻结在 `vpipe-后续计划任务.md`（518 KB）；此处只记 R79 起。

| 轮 | 时间 | 槽 | 上游 | 新增知识 | 本机动作 | 实验 | 结论 |
|---|---|---|---|---|---|---|---|
| **R79** | 12-13 01:00 | 01:00 主槽 | HEAD `e4c67b68` 未动；star 295 | K635–K640（6 条） | 只读 `strings`（`NO_STEEL_ATTN` 等 6 个注意力关断阀） | 无 | 注意力是「默认全开 + N 个 NO_ 阀」无白名单；`spark` 命中去重为 `dsv41_spark_attn` 撞名 |
| **R80** | 12-13 19:40 | 手动补跑 | HEAD `e4c67b68` **第 5 槽**未动；release 仍 `v0.1.130`；star **300**；PR 0 | K641–K646（6 条） | **`p188_flag_probe.sh` 8 段全跑**（<10 s，零下载） | 无 | **P188 结案**（标志面输出结构入第 0.1 节）；**K642 改 P178 前置**；调度收敛为 01:00 + 03:00 双槽 |
| **R81** | — | — | — | **（空洞：state 已推进到 81，但无知识/看板/sync 日志）** | 无 | 无 | **R82 开工时发现**：知识库最后一条是 R80、`logs/nightly-sync-r81.log` 不存在 ⇒ *state 推进 ≠ 报告闭环*（`feedback_round-state-authority` 的镜像） |
| **R82** | 12-13 21:42 | 21:00 深度学习槽 | HEAD `e4c67b68` **第 6 槽**未动；release `v0.1.130`；star 300；PR 0；LightX2V 12-11 起无 H3 增量 | K647–K652（6 条） | `strings` 全量 `VPIPE_H3_*`（78）+ `TP` 族归属 + ModelScope 快照落盘 | 无 | **P166 收口**（78 个全枚举）；**K648 给 P178 加「预取预算行」并新开 P189**；GitHub 匿名 API 限流 ⇒ 改走网页 atom（坑①） |
| **R83** | 12-13 22:22 | 21:00 深度学习槽（执行器编号 R82） | HEAD `e4c67b68` **第 7 槽**未动；release `v0.1.130`；star 300；PR 0；sd.cpp 12-13 三条新提交（`7561dcc7`/`98f6b26a`/`786ac39b`） | K653–K657（5 条） | `strings` 只读核对 encode 侧 tile 重试（0 命中）+ `VPIPE_H3_*`=78 复核 | 无 | **P149 升级为 encode+decode 双路三判据**（K653/K654）；**K655 推翻「modulation 行数=件身份」判据**；**R82 槽同样未推进 state（坑③第二例）** |

**R80 唯一改变执行路径的结论**：P178 原来是「直接跑 A/B 三个环境变量」，现在**必须先验本构建有没有 model manager**——dylib 里 `wired_pool_mb: rejected -- no model manager in this build` 与 `swap_allowance_mb:` 同款拒载串说明「标志存在」到这层才算数。这是本实验室第 4 次「标志/符号存在 ≠ 生效」失误（前三次：K621 量错二进制、K636 子串撞名、R79 坑① grep 上下文）。
| **R83（第 83 轮 / state 82→83）** | **12-17 01:00** | **01:00 主槽** | **`main` HEAD 首次推进：`e4c67b68` → `2d1b8b16`（12-15T11:47Z，127 文件）**；release 仍 `v0.1.130`（**落后 3 个提交**，第 5 个静默日）；open PR 0；open issue 14（`updated_at` 与 R64 逐条相同）；star **303** | **K658–K666（9 条）** | ① `strings` 本轮 18 个新词（**全部 0 命中**）+ **全量 feature 号枚举 57 个**；② `--version` 复核仍 `0.1 (395c86f*0)`；③ ModelScope 快照落盘 `ms-20261217-0100.json` 并与 12-16 03:00 做 (Name,Size) diff（**空**）；④ 下载并 diff 6 个文件（H3 英/中文档、denoise.h、control-rows.h、anyflow2 单测 819 行、ESRGAN.md） | **无**（六项新能力在 build 130 上零命中，无复现路径） | **P168 继续守但落后量增至 3**；新增 **P191**（`2d1b8b16` 四主题验证清单）/ **P192**（撞名族名判据：`MOSS` 93 命中是 TTS/Image）/ **P193**（feature 号基线 57 个，H3 只 2 个）；**K659 pin 是行级裁切** + **K660 control 并置不加 hint** 是两个判据级发现 |

**轮次编号说明（连续 3 轮偏差，本轮定规则）**：本轮开工 `state = {"round": 82}` ⇒ 按 `feedback_round-state-authority`（R = state + 1）本轮取 **R83**，`nightly_sync.sh` / `nightly_guard.sh release` 均用 **83**。但看板上一行（12-13 22:22 那槽）**也自称 R83**——因为当时它按「表内行号」编号、而 state 只到了 82，于是自述的数字比 state 大 1，这一偏差又被本轮沿用了一次。**两条并存口径已连续 3 轮冲突（12-13 21:42 / 12-13 22:22 / 12-17 01:00）**。⇒ **本轮起固定：表内首列一律写 `R<state+1>`，不再用「上一行 +1」；并在括号里附 `state X→Y`。** 判「上轮是否真收尾」仍只认 `report/.auto-round-state.json`。

| **R86** | 12-18 03:00 | 03:00 补偿槽 | HEAD `2d1b8b16` **第 4 槽**未动（`since=12-14` 只返 1 条）；release `v0.1.130` **第 8 日**；PR 0；star 304；issue 14（`updated_at` 与 R83/R84/R85 逐条相同）；LightX2V `#1778` 已合并 + `#1828`；sd.cpp `#2632`/`#2622` | **K681–K689（9 条）** | ① `rate_limit` 补 R85 缺口（56/60）；② ModelScope (Name,Size) 全量 diff（**空**）；③ **23 臂零下载生成实验**（六型 scheduler / 套错步数 / 5 条校验负例 / 噪声底三跑 / Pika×sigmas 两臂） | **跑了（P195 结案）** | **`scheduler-select` 六型全真算且网格落日志**；**步数只认 `generate-video.steps`**；**一键非法 ⇒ 整 stage 丢、只有 `lora` 幸存**；**基线不逐位可复现，噪声底 1.6–2.0/255** |

| **R89** | 12-19 01:00 | 01:00 主槽 | HEAD `2d1b8b16` **第 7 槽**未动（`since=12-15` 只返 1 条）；release `v0.1.130` **第 11 日**；PR 0；fork 31；star 307（持平）；issue 14（同集合）；sd.cpp `#2639`/`#2638`/`#2637`（12-18 residency/prefetch）；LightX2V `#1842`/`#1825`/`#1834` | **K699–K704（6 条）** | ① 读源码 `model-fetch-stage.cc`/`model-registry.cc` + 单测；② 读 LMDB `data.mdb`（Pika 两 variant 记录）；③ `--launch prepare-pika-h3-flex`（3.14 ms 零下载）；④ `--launch pika-t2v-preview-fast`（registry 名 → 208 modules at scale 1，inert=0）；⑤ ModelScope diff（空） | **跑了（P197 结案）** | **prepare=落地+DB登记、不建目录/软链**；**registry 名可解析（真因是相对 local_path 依赖 cwd）**；修正记忆 gotcha#2 |
| **R91** | 12-20 01:00 | 01:00 主槽 | HEAD `2d1b8b16` **第 9 槽**未动；release `v0.1.130` **第 13 日**；PR 0；fork 31；star 307（持平）；issue 14（同集合）；sd.cpp 前进至 `da36a8e1`（vulkan/AMD/VAE perf）；LightX2V HEAD 未动、新 open PR `#1845`/`#1844`（LoRA alpha 缩放）/`#1834` | **K710–K714（5 条）** | ① GitHub repos/commits/releases/pulls/issues 实读；② ModelScope (Name,Size) 全量 diff（**空**，31 blobs/75,804,462,395 B）；③ **P178 两臂真实 H3 生成**（h3-t2v-turbo 544×960/120f，各约 5 min，零下载） | **跑了（P178 兑现）** | **`--wired-pool-mb` 真被 model manager 兑现**（默认 18431→16384 MB，residency 27→26，reject 串不触发）；**同字节数 ≠ 同视频（hash 才作判据）** |

| **R97** | 12-23 00:05 | **人工触发**（非夜间槽） | 上游**未复查**（本轮专注调度与两项 P 结案；主仓 HEAD 仍 `2d1b8b16`、release 仍 `v0.1.130` 的静默计数待下轮补） | **K753–K760（8 条）** | ① **调度复核**：发现 01:00 / 03:00 两条 automation 处于 **ACTIVE** ⇒ 与 launchd 双槽构成**双调度源**；核实实际执行者为 launchd（`logs/p39-launchd.out.log` 有 12-22 两槽启动记录）⇒ 判定为误置，**已回置 PAUSED**，恢复「launchd 唯一调度器」（prompt / rrule 原样保留，回滚只改 `status`）；② `nightly_guard.sh test 01:00 / 03:00` **四场景全对**（今天已跑→RUN / 到点→RUN / force→RUN / 并发锁新鲜→SKIP(11)），隔离测试不碰真实 state/lock；③ **P209 四臂**：KSR x4、overlap 0.1/0.25/0.5/0.9，同一 768² 输入 → 3072² | ① **P207 结案（CLI 不可达）**：`VPIPE_H3_REBAKE` 是**反向开关**（复用分支要求 `getenv==nullptr`）⇒ 修正 R95 K740 口径；臂 A 并行（bake×2、kept=0）、臂 B 串行（gen2 带 ref_latent0 ⇒ rows 7340 超内存预算失败）；`--launch` 重复是并发 ⇒ 转 **P210**；② **P209 结案**：跨 1024 边界的亮度阶跃 ≤ 中位数的 1.37×，边界带/邻域梯度比 ≈1.00 ⇒ **缝不可检出**；最大梯度跳变恒在内容处（y=1708 / x≈1146）；**overlap 的代价是 tile 数爆炸**（0.5→25 tiles、0.9→**484 tiles/24200 步** 超时被杀）⇒ 默认 **0.25 最优** | **调度优化 + P207 / P209 双结案 + 新登记 P210**
| **R98** | 12-23 01:00 | 01:00 主槽 | **HEAD 首次推进**：`2d1b8b16` → **`62358c9a`（12-22T09:55Z，200 文件 / +70,492 −442）**；release `v0.1.130` **第 19 日**（落后 **4** 提交）；PR 0；fork 31；star 310（持平）；issue 14（同集合）；sd.cpp 一天 6 条（`#2688` Vulkan BF16 SwiGLU + indexed modulation H3、`#2679` 可恢复分配重试等）；LightX2V 3 条全 refactor | **K761–K774（14 条）** | ① GitHub repos/commits/compare/releases/pulls/issues 实读；② **GitHub contents API 按 `?ref=62358c9a` 直取 H3 主线文件**（`docs/MINIMAX-H3.md` 328 KB / `spark-attention.h` / `spark_attn.metal` 920 行 / `generate-video-stage.cc` 9,839 行 / `-h3` 单测）；③ **dylib 逐串探测 + 撞名排除**（`spark_attn` 7 命中全在 `dsv41_spark_attn`）；④ **P210 五臂真跑**（A/B/C/D/E，零下载约 5 min）；⑤ HF 镜像 + ModelScope 文件树 | **跑**（P210 结案） |

---

## 9. 2026-12-25 同步恢复与优化计划（人工复盘，不占轮次编号）

> 同步基线 = `git@github.com:ltzc2018/vpipeworkflow.git` R101（`abeb839`）；本机 build 130 / 磁盘 **50 GiB**；下一轮 **R102**。详见 `/Users/minichen/WorkBuddy/2026-12-25-23-07-14/vpipe-同步恢复与优化计划-2026-12-25.md`。

### 9.1 诊断与已修复
- **断链根因**：12-25 重建 `vpipe-lab` 时丢失常驻副本 `.vpipeworkflow-t`，`nightly_sync.sh` 被错配到不存在的 `vpipe-lab.git`，失败却 `exit 0` 降级「仅本地提交」⇒ R1–R6 全是本地假提交，与 GitHub R101 脱节 95 轮；主报告仅剩第 18 节、看板 6 行。
- **已修复**：① 重建 text-only 稀疏常驻副本 `.vpipeworkflow-t`（R101，覆盖 `docs/reports`/`scripts`/`skills`/`pipelines`，排除 212 MB 媒体）；② 恢复 vpipe-lab 全部 9 份报告与 5 个关键脚本，旧残缺文件隔离到 `vpipe-lab/_backup-20261225/`；③ `.auto-round-state.json` 由 100 对齐到 **101**（R101 提交漏写 state）；④ `nightly_sync.sh 101` 幂等校验通过，推送 `4bf044f`；⑤ 01:00/03:00 两条 automation 回置 PAUSED，恢复 launchd 唯一调度器；launchd 上次 exit 127 系脚本丢失，现已恢复。

### 9.2 优化原则（从「轮询快照」转向「证据闭环」）
上游第 17 静默槽 / release 第 22 静默日 / PR 0 / issue 14 长期不动，而本机磁盘由 14 GiB 回升至 **50 GiB** ⇒ 检索侧空转、实验侧解冻。**三条硬规则**：① 同步即事实（origin/REPO 错配或 push 失败必须 fail，禁止静默 exit 0）；② 事件驱动检索（无 `pushed_at`/release/star 变化则不新开 K 条目，预算转给 P 实验）；③ 判据先于生成（先写预期日志串 + 数值判据 + 噪声底 + hash 口径，零下载优先）。

### 9.3 新执行顺序（R105 刷新：P205 已结案 → P191③ 起）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| 1 | **P191③ ★★** | AnyFlow2 `basis_weights` 8 组单测参考值独立校验程序（**R105 起下一优先**） | 零下载 | 按 `?ref=62358c9a` 直取单测，8 组逐值吻合 |
| — | **P205** | **✅ 结案（R105 K803，build 130 latent-upscale 正判）**——官方 bf16 件直挂 + 2× 潜空放大 + 端到端 mp4；不再占执行位 | 690 MB | — |
| 2 | **P191③ ★★** | AnyFlow2 `basis_weights` 8 组单测参考值独立校验程序 | 零下载 | 按 `?ref=62358c9a` 直取单测，8 组逐值吻合 |
| 3 | **P43 / P175 / P174** | `--gpu-thermal verdict` 负载采样；`beat-track`、`method=rife` 实跑 | 零下载 | 三态枚举 + 两个 CPU/RIFE stage rc0 |
| 4 | **P172 ★★★** | Qwen4-35B-A3B：vpipe vs Splash `local/qwen4` 同机双引擎对照 | 零额外下载 | 统一 `max_tokens=512` / `reasoning low` / nonce 破前缀缓存，比 TTFT/prefill/解码 |
| 5 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据；BobMcoy/Kenzan 仅生态记录 | 5.21 GB | 真 VAE decoder 还是旁挂；是否仅去 32-px 网格伪影 |
| 6 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 日志 `clean-KV cache ... on disk`；无权重前只登记 |
| — | **P212** | **已结案（R104 bf16 正判，K802）**——bf16 版被 `fast_decoder` 接受并执行（R103 K800 int8 判死得到正判）；如需纹理质量量化可补 SSIM/PSNR 对拍，不再占执行位 | — | — |
| — | **P168 / P211 / P214 / A 族编译** | **事件触发，不轮询**：等 release > v0.1.130 / build 131；A 族作独立工程项 | — | P168 看 `pushed_at`/tag；P211 五项判据（feature ≥80、排 `dsv41_spark_attn`、同真硬拒、topk rel-L2、8192 陷阱） |

### 9.4 P3 治理（✅ 1–3 已于 2026-12-25 23:32 实施，push `b178e3f`）
① `[x]` **03:00 补偿槽按需触发**：`nightly_guard.sh` 升级为「并发锁(11) OR 当日已 release(10)」，`p39_headless_runner.sh` 传槽位并处理 exit 10，`force` 保留；8 场景隔离测试通过；② `[x]` **静默槽知识降级**：新增 `scripts/silent_slot_check.sh`（`HEAD8|release|star` 连续 ≥3 槽 → exit 20 DEGRADED，只记状态行不新开 K，预算转 P1；卫星源/issue 变化强制不降级），已写入 `p39_sop_prompt.md` 与 SOP 第 15 节；③ `[x]` **判据固化**：`~/.workbuddy/skills/vpipe-model-prepare/references/judgment-criteria.md`（K766/K778/K779/SOP 14.12）并修订 4 处 `autotune` 绝对表述；同步修复 `nightly_sync.sh` 技能包源回退与运行时产物排除；④ `[ ]` 已结案项定期归档（未实施，留后续看板整理）。

### 9.5 验证清单
`[x]` `.vpipeworkflow-t` 干净且 origin 正确；`[x]` `nightly_sync.sh 101` pull + 字节校验 + 真人素材 0 + push `4bf044f`；`[x]` 守卫 round 101 / 无锁、两 automation PAUSED、launchd 双槽在册、脚本 `bash -n` 全通过；`[x]` P3-1/2/3 全部通过（守卫 8 场景、静默判据 1/2/3/变化/reset、技能包逐文件字节一致、`.mdb`/`__pycache__` 0）并 push `b178e3f`；`[x]` R102 跑 P212 零下载件头判据（K796，推翻 J2 前提），runtime 二判留 R103；`[x]` 轮次单调性加固 16 场景 + sync 隔离 2 用例 + 真实状态派生 4 用例全通过，push `0ac67e7`；`[x]` **12-26 01:00 launchd 点火跑 R103 闭环成功（exit 0，P212 int8 版整件拒 K800 真实实验），03:00 补偿槽守卫 exit 10 按需跳过——双槽运行验证通过**；`[x]` **git 同步核验：本地副本与 `ltzc2018/vpipeworkflow` 完全同步（R101–R103 连贯，最新 `bcfdf99`），本地脚本与远程 MD5 全部一致**。

### 9.6 轮次单调性加固（2026-12-26，01:00 / 03:00 按最新已完成轮次 +1）
权威轮次 = `max(本地 state.round, .vpipeworkflow-t/docs/reports/.auto-round-state.json.round)`；`nightly_guard.sh decide` 把 `next_round` 固化进锁且 `release` 拒绝 `R < 权威`（exit 3）；`p39_headless_runner.sh` 从锁读 R 不再独立重算；`nightly_sync.sh` 新增 1.5 节禁止本地陈旧 state 覆盖远端。**R102 完成后下一轮（01:00 或 03:00 补跑）必为 R103**；完整测试矩阵与修复总结见 `report/vpipe-学习进化任务最终修复总结报告.md`。

### 9.7 优化计划刷新（2026-12-26 21:45，基于 git 同步核验，不占轮次编号）

> 基线核验：本地副本与 `ltzc2018/vpipeworkflow` 完全同步，R101–R103 连贯（最新 `bcfdf99`）；`state = {"round":103,"last_run":"2026-12-26 01:00"}`；本机 build 130 / dylib 80,414,400 B / feature 75 / 磁盘 **50 GiB**；上游静默（HEAD `b1b27b5b` / release `v0.1.130` **第 24 静默日** / PR 0 / issue 14 / star 317）。**下一轮 = R104（01:00 主槽；03:00 仅当日未闭环才跑）**。

**9.7.1 治理现状（已固化，不再重复实施）**
- ① 同步即事实：`nightly_sync.sh` origin 错配/push 失败必 fail，禁止静默 exit 0（R1–R6 假提交教训）；② 事件驱动检索：无 `pushed_at`/release/star 变化不新开 K 条目，预算转 P 实验；③ 判据先于生成：先写预期日志串 + 数值判据 + 噪声底 + hash 口径，零下载优先；④ 静默槽降级（`silent_slot_check.sh`，连续 ≥3 槽同签名 → DEGRADED 只记状态行）；⑤ 03:00 按需触发（守卫 exit 10，当日已闭环即跳）。

**9.7.2 执行顺序（R105 起，按优先级）**

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P212** | **✅ 已结案（R104 bf16，K802）** | — | — |
| — | **P205** | **✅ 已结案（R105 build-130 latent-upscale 正判，K803；官方 bf16 件直挂 + 2× 潜空放大 + 端到端 mp4）** | — | — |
| 1 | **P191③ ★★** | AnyFlow2 `basis_weights` 8 组单测参考值独立校验（**R105 起下一优先**） | 零下载 | 按 `?ref=62358c9a` 直取单测，8 组逐值吻合 |
| 3 | **P191③ ★★** | AnyFlow2 `basis_weights` 8 组单测参考值独立校验 | 零下载 | 按 `?ref=` 直取单测，8 组逐值吻合 |
| 4 | **P43 / P175 / P174** | `--gpu-thermal verdict` 负载采样；`beat-track`、`method=rife` 实跑 | 零下载 | 三态枚举 + 两个 CPU/RIFE stage rc0 |
| 5 | **P172 ★★★** | Qwen4-35B-A3B：vpipe vs Splash `local/qwen4` 同机双引擎对照 | 零额外下载 | 统一 `max_tokens=512`/`reasoning low`/nonce 破前缀缓存，比 TTFT/prefill/解码 |
| 6 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据 | 5.21 GB | 真 VAE decoder 还是旁挂；是否仅去 32-px 网格伪影 |
| 7 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 日志 `clean-KV cache ... on disk`；无权重前只登记 |
| — | **P168 / P211 / P214 / A 族编译** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | P168 看 `pushed_at`/tag；P211 五项判据（feature ≥80、排 `dsv41_spark_attn`、同真硬拒、topk rel-L2、8192 陷阱） |

**9.7.3 磁盘与预算纪律（R104 适用）**
- 磁盘 50 GiB 已解锁实验侧，但单轮硬超时 90 min 不变：**检索 ≤50 → 固化 ≤20 → sync ≤15 → release ≤5**；下载类实验（P212 bf16 27 min、P213 5.21 GB）务必在检索前启动后台下载，避免挤掉 sync/release。
- **sync + release 绝不可省略**（无 sync 的轮次 = 白跑）；60 min 红线：到点未 sync 立即放下手头先跑同步。

**9.7.4 待办治理（留后续）**
- `[ ]` 已结案项定期归档（P171/P178/P206/P207/P209/P210/P212-int8 等，随看板整理归档到历史章节）。
- `[ ]` `WebSearch` 在 SOP 中标注连续失效（Authentication required），维持 curl/WebFetch 主通道口径不回退。**2026-12-27 R106 实测 WebSearch 已恢复可用**（中英双语检索返回正常结果），上述「连续失效」标注已过时，主通道改为「WebSearch + gh/curl 并行」。

### 9.8 执行顺序刷新（2026-12-27 21:41 R106，P191③ 结案；优先于 9.3 / 9.7.2）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P191③** | **✅ 已结案（R106 K816，8/8 独立数值积分校验通过，最大相对误差 3.68526e-8）** | — | 折点分段求积坑已固化 judgment-criteria.md |
| 1 | **P43 / P175 / P174** | `--gpu-thermal verdict` 负载采样；`beat-track`、`method=rife` 实跑（**R107 起下一优先**） | 零下载 | 三态枚举 + 两个 CPU/RIFE stage rc0 |
| 2 | **P172 ★★★** | Qwen4-35B-A3B：vpipe vs Splash `local/qwen4` 同机双引擎对照 | 零额外下载 | 统一 `max_tokens=512`/`reasoning low`/nonce 破前缀缓存，比 TTFT/prefill/解码；可参照上游 #61–#67 的 KV/DFlash 内存口径 |
| 3 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据 | 5.21 GB | 真 VAE decoder 还是旁挂；是否仅去 32-px 网格伪影 |
| 4 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 日志 `clean-KV cache ... on disk`；无权重前只登记 |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | P168 看 `pushed_at`/tag；P211 五项判据（feature ≥80、排 `dsv41_spark_attn`、同真硬拒、topk rel-L2、8192 陷阱） |

### 9.9 执行顺序刷新（2026-12-27 22:12 R107，P175 结案；优先于 9.3 / 9.7.2 / 9.8）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P175** | **✅ 已结案（R107 K817，build 130 原生 `beat-track` 三臂实跑通过、重跑逐字节一致）** | — | 判据与 tempo 先验偏差已固化 `judgment-criteria.md` |
| 1 | **P43 / P174** | `--gpu-thermal verdict` 负载采样、`temporal-resample` 的 `method=rife` 零下载实跑（**R108 起下一优先**） | 零下载 | 三态枚举 + `method=rife` stage rc0 |
| 2 | **P172 ★★★** | Qwen4-35B-A3B：vpipe vs Splash `local/qwen4` 同机双引擎对照 | 零额外下载 | 统一 `max_tokens=512`/`reasoning low`/nonce 破前缀缓存，比 TTFT/prefill/解码；可参照上游 #61–#67 的 KV/DFlash 内存口径 |
| 3 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据 | 5.21 GB | 真 VAE decoder 还是旁挂；**先核 decode tile 恰 256 px（K818 护栏）**，是否仅去 32-px 网格伪影 |
| 4 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 日志 `clean-KV cache ... on disk`；无权重前只登记 |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | 同 9.8 |

### 9.10 执行顺序刷新（2026-12-28 01:00 R108，P43 结案；优先于 9.3 / 9.7.2 / 9.8 / 9.9）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P43** | **✅ 已结案（R108 K829/K830，`--gpu-thermal verdict` 三态 idle/normal/throttled 采全；K643 按阶段精化）** | — | 判据固化 `judgment-criteria.md` |
| 1 | **P174 ★** | `temporal-resample` 的 `method=rife` 零下载实跑（**R108 起下一优先**） | 零下载 | `method=rife` stage rc0 + 帧插值输出可核 |
| 2 | **P172 ★★★** | Qwen4-35B-A3B：vpipe vs Splash `local/qwen4` 同机双引擎对照 | 零额外下载 | 统一 `max_tokens=512`/`reasoning low`/nonce 破前缀缓存，比 TTFT/prefill/解码；可参照上游 #61–#70 的 KV/DFlash 内存口径 |
| 3 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据 | 5.21 GB | 真 VAE decoder 还是旁挂；**先核 decode tile 恰 256 px（K818 护栏）**，是否仅去 32-px 网格伪影 |
| 4 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 日志 `clean-KV cache ... on disk`；无权重前只登记 |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | P168 看 `pushed_at`/tag；P211 五项判据（feature ≥80、排 `dsv41_spark_attn`、同真硬拒、topk rel-L2、8192 陷阱） |

### 9.11 执行顺序刷新（2026-12-28 03:00 R109，P174 结案；优先于 9.3 / 9.7.2 / 9.8 / 9.9 / 9.10）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P174** | **✅ 已结案（R109 K840，`method=rife` 确定性夹具两臂实跑，SSIM 0.994978 / 场景切换逐位保持 / 重跑逐位一致）** | 24.6 MB 权重 | 判据固化 `judgment-criteria.md`；VideoToolbox 全 IDR 坑入账 |
| 1 | **P172 ★★★** | Qwen4-35B-A3B：vpipe vs Splash `local/qwen4` 同机双引擎对照（**R109 起下一优先**） | 零额外下载 | 统一 `max_tokens=512`/`reasoning low`/nonce 破前缀缓存，比 TTFT/prefill/解码；可参照上游 #61–#70 的 KV/DFlash 内存口径 |
| 2 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据 | 5.21 GB | 真 VAE decoder 还是旁挂；先核 decode tile 恰 256 px（K818 护栏） |
| 3 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 日志 `clean-KV cache ... on disk`；无权重前只登记 |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | 同 9.10；K834/K835 为推理栈侧对齐证据，不触发本机升级 |

### 9.12 执行顺序刷新（2026-12-29 03:00 R111，P170 结案；**2026-12-29 13:43 用户拍板：P172 用本地已有权重，解除前置阻塞**；优先于 9.3 / 9.7.2 / 9.8 / 9.9 / 9.10 / 9.11）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P170** | **✅ 已结案（R111 K845，`dials` + 时间曲线四臂确定性实跑）** | 14,152 B dial | 判据固化 `judgment-criteria.md`；曲线 M=0 段与 `audio:"protect"` 两个反直觉坑入账 |
| 1 | **P172 ★★★** | **用户拍板（2026-12-29 13:43）解除阻塞：用本地已有权重，零额外下载**。权重 `~/.omlx/models/dsif2012/Qwen4-35B-A3B-Uncensored-oQ3e-mtp`（29 GB，MLX 3-bit，Qwen4MoE，oQ3e 带 MTP 头，与 Splash `local/qwen4` 同一份）；vpipe `text-chat` stage `hf_dir` 指本地绝对路径即可（参照 `qwen35-4b-chat.vpipeline` 的 chat/save 接线） | 零下载（复用 29 GB 本地件） | 统一 `max_tokens=512`/`reasoning low`/nonce 破前缀缓存，vpipe 与 Splash(`:8001/v1`，模型 ID `local/qwen4`) 同机对照 TTFT/prefill/解码；**注意点**：该件是 oQ3e 3-bit 非 `mlx-community` 注册档，内存口径对齐后才能与上游 K844 结论对账（原判据「29.97 GiB > 24 GB RAM」仅针对 mlx-community 4-bit 档，不适用于本地件直挂方案） |
| 1 | **P198 ★★** | TaoMate adapter 备齐后验 `taomate_kv=auto` 默认落盘 | 2.5 GB | 需先备权重；日志 `clean-KV cache ... on disk` |
| 2 | **P213 ★** | degrid VAE（5.21 GB）件头实读 + 挂载判据 | 5.21 GB | 先核 decode tile 恰 256 px（K818 护栏） |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | K847/K848/K850/K855 均为外部框架/Apple MLX 侧证据，不触发本机升级 |

### 9.13 执行顺序刷新（2026-12-29 18:42 R112，P172 前提再纠正；**含 R+1 = R113 下一日学习计划**；优先于 9.3 / 9.7.2 / 9.8 / 9.9 / 9.10 / 9.11 / 9.12）⚠️ **下载计划已被 19:03 用户指令废止，现行计划见 §9.14**

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| 1 | **P216 / P172 ★★★** | **先清盘 ≥5 GiB**（当前 48 GiB 可用；优先清理 `~/.cache/huggingface` 与已用完的临时模型目录，不动 `~/splash-models` 与 `~/.omlx/models`），再下 `unsloth/Qwen4-35B-A3B-GGUF` 的 UD-Q4_K_M 两分片（32.76 GiB），用官方 `prepare-qwen4-35b-a3b-gguf-q4-k-m.vpipeline` 转 vpipe 档并做 `text-chat` 加载判据；通过后启 Splash `:8001/v1 --language-only --max-memory 20G` 与 vpipe 同机对照 | 下载 32.76 GiB + 预处理；零下载判据先行 | ① `text-chat` 日志**不得**出现 `failed to load model` / `routed experts ... -- model not loaded`；② 统一 `max_tokens=512` / `reasoning low` / 随机 nonce 破前缀缓存，记录 vpipe vs Splash `local/qwen4` 的 TTFT / prefill / 解码 tok/s；③ 磁盘结束时 ≥15 GiB |
| 2 | **P217 ★** | 零生成判据先扫 `libvpipe.0.dylib` 是否有 `Ref2VA-DWD` / 1088p decode 读侧；仅当命中且磁盘 ≥20 GiB 才考虑下 `ModelsLab/MiniMax-H3-Native1088p-DWD`（1.7 GB） | 零下载（首步） | 树/dylib 命中数；二手宣称 PSNR 33.59 dB 标「待复现」，不并入本机能力 |
| 3 | **P198 ★★ / P213 ★** | TaoMate adapter（2.5 GB）/ degrid VAE（5.21 GB）下载让位；按 P216 清盘后余量排序 | 2.5 / 5.21 GB | P198 日志 `clean-KV cache ... on disk`；P213 先核 decode tile 恰 256 px（K818 护栏） |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | K858 的 LightX2V/SGLang MAGI-2 与 K859 的 1088p DWD 均非本机 build 130 读侧，不触发升级 |

**R+1（R113）下一日学习计划（具体条目，非泛泛「继续学习」）**

1. **优先结案（按序）**：**P216 → P172**（最高优先级，★★★）。第一步不是重跑 3-bit 本地件（K856 已确定性判死），而是**清盘 ≥5 GiB → 下载 UD-Q4_K_M 32.76 GiB → 跑官方 GGUF 准备流水线 → 复跑 K856 同款 `text-chat` 加载判据**；若加载通过，再做 P172 双引擎对照（vpipe vs Splash，统一 `max_tokens=512` / `reasoning low` / nonce 破前缀缓存；Splash 须 `--language-only --max-memory 20G`，禁与 oMLX 8000 同时加载大模型）。若 GGUF 也因 24 GB RAM 失败，则 P172 判「本机硬件阻塞」并结案，不再轮询。
2. **需要下载或让位的件**：下载 `unsloth/Qwen4-35B-A3B-GGUF` 的 `Qwen4-35B-A3B-UD-Q4_K_M-0000{1,2}-of-00002.gguf`（35,184,587,040 B = 32.76 GiB），可选 `dflash-Qwen4-35B-A3B-Q4_K_M.gguf`（240,357,440 B）；**让位对象**：`~/.cache/huggingface` 与已结案实验的旧临时模型（`~/splash-models` 与 `~/.omlx/models` 不动）；保留 ≥15 GiB 余量。P198（2.5 GiB）与 P213（5.21 GiB）排在 P216 之后。
3. **需复跑的实验**：复跑 P172 的 `text-chat` 加载判据（把 `hf_dir` 从本地 oQ3e 换成 GGUF 转换后的 vpipe 档），并对照 K856 的失败日志串；R112 的 K856 判据不可直接复跑本地 3-bit 件（除非 build 131 放宽位宽门限）。
4. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at` / `commits[0].sha` / releases / issues，重点看是否出现 > v0.1.130 或 Qwen4 3-bit 支持）；② `ModelTC/LightX2V` 与 `sgl-project/sglang`（12-29 的 `5b5d8f83` / #62561 是否继续推进或出现 H3 相关新 PR）；③ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 31 静默槽）与 `unsloth/Qwen4-35B-A3B-GGUF` 文件完整性；④ AI 雷达 12-29/12-30 晨报（speedMODE 后续版本、1088p DWD 是否出现独立复现）与 `Comfy-Org/ComfyUI` 12-29 新提交。
5. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；无论检索/实验如何，**第 5 步 `nightly_sync.sh 113` 与第 6 步 `nightly_guard.sh release 113` 不可省略**，60 min 红线到点即先同步。

---

### 9.14 执行顺序刷新（2026-12-29 19:03 用户优化指令；**现行 R+1 = R113 学习计划**，覆盖 §9.13 的 GGUF 下载路线；优先于 9.3 / 9.7.2 / 9.8 / 9.9 / 9.10 / 9.11 / 9.12 / 9.13）

**硬约束**：不得下载 `unsloth/Qwen4-35B-A3B-GGUF` UD-Q4_K_M 32.76 GiB；不得为 P172/P216 清盘；「本地 oQ3e 零下载跑 vpipe vs Splash 双引擎」已判死（K856）；本地 `Qwen4-35B-A3B-Uncensored-oQ3e-mtp` 仅允许 Splash `:8001 --language-only --max-memory 20G` 或 oMLX 直启；测试失败即结束 P172。

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P216 / P172** | **✅ 均已结案关闭，不再轮询**：P216 撤销 GGUF 下载；P172 三路终验 A vpipe 3-bit 硬拒（K856）/ B Splash 20G prefill OOM（K862）/ C oMLX 直启通过（K863，精确 token `R113P172OMLX`、76.42 tok/s） | 零下载（已耗 ~2 min） | 证据 `report/snapshots/r112/p172-final-verdict.json`；仅 build ≥131 放宽 3-bit 或用户新授权方可重启 |
| 1 | **P217 ★** | **零生成判据先扫** `libvpipe.0.dylib` 是否有 `Ref2VA-DWD` / 1088p decode 读侧；仅当命中且磁盘 ≥20 GiB 才考虑下 `ModelsLab/MiniMax-H3-Native1088p-DWD`（1.7 GB）；`Relic-Studios/DWD-UltraFrame`（FP16 135 GB / FP8 89.2 GB）直接否决 | 零下载（首步） | dylib 字符串命中数；二手宣称 PSNR 33.59 dB 标「待复现」，不并入本机能力 |
| 2 | **P198 ★★ / P213 ★** | 按当前 48 GiB 可用盘余量排序，先 P198（TaoMate adapter 2.5 GB，验证 `clean-KV cache ... on disk`），再 P213（社区 degrid VAE 5.21 GB，先验 decode tile 恰 256 px，K818）；**若下载后余量 <15 GiB 则让位 sync/release** | 2.5 / 5.21 GB | P198 日志含 `clean-KV cache ... on disk`；P213 不触发 16 px 网格 |
| 3 | **P186 ★ / 本地 oQ3e 单引擎基线（非 P172 双引擎）** | 仅按 oMLX `:8000` 直启口径留档（固定提示 + nonce / `temperature=0` / `max_tokens=64` / `reasoning low`）；Splash 20G 需 `--max-memory` 调到更低或待系统内存宽裕再试，不纳入学习主线 | 零下载 | 输出精确匹配提示 token + TTFT/解码 tok/s 记录；不作为 vpipe 性能代理 |
| — | **P168 / P211 / P214 / P215** | **事件触发，不轮询**：等 release > v0.1.130 / build 131 | — | K858 的 LightX2V/SGLang MAGI-2 与 K859 的 1088p DWD 均非本机 build 130 读侧 |

**R+1（R113）下一日学习计划（具体条目，覆盖 §9.13 原计划）**

1. **优先结案状态**：**P216 ✅ 结案（撤销下载）、P172 ✅ 结案（三路终验，仅 oMLX 单引擎可用）**；本日不再为 Qwen4 分配下载/清盘/双引擎对照预算。下一可推进项为 **P217 → P198 → P213**。
2. **需要下载或让位的件**：P217 首步零下载，仅在 dylib 命中 DWD 读侧且磁盘 ≥20 GiB 时才下 1.7 GB 1088p DWD 权重；P198（2.5 GB）与 P213（5.21 GB）按磁盘余量串行，任一使余量 <15 GiB 即让位 sync/release。**明确禁止**：UD-Q4_K_M 32.76 GiB、MLX 4-bit 29.97 GiB、DWD-UltraFrame。
3. **需复跑的实验**：不复跑 K856（本地 3-bit 已被 build 130 硬拒，除非 build ≥131）；若 P217 命中 dylib 读侧则跑零生成加载判据；若推进 P198/P213 则按各自判据实跑并留 framemd5/SSIM 证据。
4. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at` / `commits[0].sha` / releases / issues，重点看是否出现 > v0.1.130 或 Qwen4 3-bit 支持变化）；② `ModelTC/LightX2V` 与 `sgl-project/sglang`（12-29 的 `5b5d8f83` / #62561 后续与 H3 相关新 PR）；③ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 31 静默槽）与 `MATLOWAI/H3-Dials`；④ AI 雷达 12-29/30 晨报（1088p DWD 是否出现独立复现、speedMODE 后续）与 `Comfy-Org/ComfyUI` 12-29 新提交。
5. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；无论检索/实验如何，**第 5 步 `nightly_sync.sh 113` 与第 6 步 `nightly_guard.sh release 113` 不可省略**，60 min 红线到点即先同步；本地服务实验先卸载 oMLX 大模型再启 Splash，禁两引擎并存加载（K862）。

---

### 9.15 执行顺序刷新（2026-12-29 20:37 R113，P217 结案 / P218 新登记；**含 R+1 = R114 下一日学习计划**；优先于 9.3 / 9.7.2 / 9.8–9.14）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| — | **P217** | **✅ 已结案否决（R113 K864）** | 零下载 | `libvpipe.0.dylib` 中 `Ref2VA-DWD` / `1088p` = 0 ⇒ 不下载 ModelsLab 1.7 GB，二手 PSNR 33.59 dB 不采信；证据 `report/snapshots/r113/p217-dylib-dwd-scan.json` |
| 1 | **P218 ★★★** | build 130 原生 **FL2VA pi-H3 DWD** 可行性：① 先备齐 **diffusers 拼写全精度 `pi_h3_1_5_4step_dwd_adapter/`**（拒绝 ModelScope 2.19 GB INT8 ConvRot 副本，K865）；② 零生成件头/张量名判据（`dwd_pixel_refiner.*` / `feature_expand` / `dwd_norm_out` / `proj_out`）；③ 两臂真实短片（960×544 / 22f / 4 步 / seed 6 / `autotune:false`）：DWD vs 常规 VAE decode | 全精度适配器下载（待核大小）+ 零生成判据先行 | 日志出现 `VaeDecodeStage('...'): DWD pixel head from '...' in {:.1f} s -- {} layers over {}-wide features` 且无 `not a DWD head` / `did not load`；对比 SSIM/耗时与 mmh3 M6 24 GB 54.5–61.8 s / 输出段 2.1 s（K871，异机参照） |
| 2 | **P198 ★★ / P213 ★** | 按磁盘余量串行：P198 TaoMate adapter（2.5 GB，验 `clean-KV cache ... on disk`），P213 社区 degrid VAE（5.21 GB，先验 decode tile 恰 256 px，K818）；**当前 46 GiB 可用，余量 <15 GiB 即让位 sync/release** | 2.5 / 5.21 GB | P198 日志含 `clean-KV cache ... on disk`；P213 不触发 16 px 网格 |
| 3 | **P186 ★ / oQ3e 单引擎基线** | 仅 oMLX `:8000` 直启口径留档（非 P172 双引擎）；Splash 20G 不纳入主线 | 零下载 | 精确 token 匹配 + TTFT/解码 tok/s；不作 vpipe 性能代理 |
| — | **P168 / P211 / P214 / P215 / P172 / P216** | **事件触发或已结案，不轮询**：等 release > v0.1.130 / build 131；P172/P216 已按 19:03 用户指令结案，禁下载 UD-Q4_K_M | — | P168 看 `pushed_at`/tag；P211 五项判据；build ≥131 或用户新授权方可重启 P172 |

**R+1（R114）下一日学习计划（具体条目，非泛泛「继续学习」）**

1. **优先结案目标：P218 ★★★（R113 新发现的最高优先级）**。R114 第一步不是直接跑生成，而是**解决全精度适配器来源并做零生成判据**：① 用 WebFetch / ModelScope 镜像搜索 / HF 页面第二条路径（HF API 已多次空返回，SOP 14.10）确认 `Lakonik/pi-H3` 的 `pi_h3_1_5_4step_dwd_adapter/diffusers_pytorch_model.safetensors` 体积与下载地址；② 下载前先全局 `find`/`mdfind` 核本机是否已有全精度副本（物理单副本准则）；③ 下载后先验 safetensors 张量名是否含 `dwd_pixel_refiner.*` / `feature_expand` / `dwd_norm_out` / `proj_out`、`config.json` 是否为 diffusers 拼写，避免 2.19 GB INT8 ConvRot 的加载失败；④ 通过后跑 960×544 / 22f / 4 步 / seed 6 / `autotune:false` 的 DWD vs VAE decode 两臂，留日志 + framemd5 + 印相。若全精度档不可得，则 P218 判「权重来源阻塞」并结案，不再轮询。
2. **需要下载或让位的件**：P218 全精度 `pi_h3_1_5_4step_dwd_adapter`（体积待核，先核后下）；P198 TaoMate adapter 2.5 GB 与 P213 degrid VAE 5.21 GB 排在 P218 之后；当前磁盘 **46 GiB**（数据卷 460 GiB / 已用 385 GiB），任一下载后须保留 ≥15 GiB，否则让位 sync/release。**明确禁止**：ModelsLab 1088p DWD 1.7 GB（P217 已否决）、DWD-UltraFrame（89–135 GB）、UD-Q4_K_M 32.76 GiB（P216 已撤销）。
3. **需复跑的实验**：不复跑 P217（已由 dylib 读侧判据确定性否决）；若 P218 全精度件到位则复跑/首跑上述 DWD 两臂；若 P218 仍阻塞则转 P198 零生成件头判据（是否含 `taomate_kv` 相关 tensor/config），不强行跑重生成。
4. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at` / `commits[0].sha` / releases / issues，重点看 star 322 后是否出现 > v0.1.130 或 build 131、Qwen4 3-bit 放宽）；② `wittech/mmh3` 与 `Lakonik/pi-H3` 的 Metal DWD / 全精度适配器发布进展，核对 `pi_h3_1_5_4step_dwd_adapter` 是否有 ModelScope 全精度镜像；③ `ModelTC/LightX2V`、`sgl-project/sglang`（#62758 / #62561 后续 H3/MAGI-2 PR）、`vllm-project/vllm-omni`（#12870 后续）；④ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 32 静默槽）与 `MATLOWAI/H3-Dials`；⑤ 社区侧 AI 雷达 12-29/30 晨报、ComfyUI-Wiki、CSDN/微信公众号 `MiniMax H3 DWD pi-H3 1.5 全精度 实测`，复核 1088p DWD 是否出现独立复现（有独立复现才重开 P217）。
5. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；dylib 判据用精确键 `Ref2VA-DWD` / `native1088`，禁止把 GEMM `k=1088` 误计为 1088p 读侧（R113 坑①）；无论检索/实验如何，**第 5 步 `nightly_sync.sh 114` 与第 6 步 `nightly_guard.sh release 114` 不可省略**，60 min 红线到点即先同步。

### 9.16 执行顺序刷新（2026-12-30 01:00 R114，P218 前置阻塞解除；**含 R+1 = R115 下一日学习计划**；优先于 9.3 / 9.7.2 / 9.8–9.15）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| 1 | **P218 ★★★** | build 130 原生 **FL2VA pi-H3 DWD** 实跑：**前置阻塞已解除（R114 K872–K873）**——全精度适配器 `Lakonik/pi-H3-1.5-4step-dwd`（ModelScope diffusers 子目录 3,806,541,560 B，456 张量全 F16）已被 registry 一等注册，pruned 基座 `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` 亦在档。执行：① 按 registry `hf_path` 下基座 + 适配器（ModelScope 直取，先测速）；② 组装 DWD 管线（`generate-video → VaeDecodeStage` 走 DWD 像素头，跳过 vae-decode）；③ 960×544/22f/4 步/seed 6/`autotune:false` 两臂：DWD vs VAE decode | 下载 ~4–12 GB（先测速让位 sync） | 日志 `VaeDecodeStage('...'): DWD pixel head from '...' in {:.1f} s -- {} layers over {}-wide features`，无 `not a DWD head`/`did not load`；对比 SSIM/耗时与 mmh3 M6 24 GB 61.8/54.5 s（K871 异机参照） |
| 2 | **P198 ★★** | TaoMate adapter（2.5 GB，验 `clean-KV cache ... on disk`），P218 之后串行 | 2.5 GB | 日志含 `clean-KV cache ... on disk` |
| 3 | **P213 ★** | 社区 degrid VAE（5.21 GB，先验 decode tile 恰 256 px，K818） | 5.21 GB | 不触发 16 px 网格 |
| — | **P217 / P172 / P216** | **已结案，不轮询**：P217 否决（K864）；P172/P216 按 19:03 用户指令结案，禁下载 UD-Q4_K_M | — | 仅 build ≥131 或用户新授权可重启 P172 |
| — | **P168 / P211 / P214 / P215** | **事件触发**：等 release > v0.1.130 / build 131 | — | 看 `pushed_at` / tag / feature 号 |

**R+1（R115）下一日学习计划（具体条目，非泛泛「继续学习」）**

1. **优先结案目标：P218 ★★★ 实跑**。R114 已完成「来源确认 + 零下载 header 判据」（K872–K873），R115 直接进入实跑：① 先 `curl -r` 测 ModelScope `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` 与 `Lakonik/pi-H3-1.5-4step-dwd` 速率（大件先测速，Memory feedback_large-file-source），按 registry `hf_path` 直取（HF/ModeScope 命名差异先用 `api/models` 实读确认）；② 下载后核基座+bundle 落盘位置（可能需 `model-prepare` 或按 `vpipe-workspace/models/Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16/` 布局）；③ 组装 DWD 管线并跑 960×544/22f/4 步/seed 6/`autotune:false` **DWD vs VAE decode 两臂**，留日志 + framemd5 + 印相；④ 若 DWD 像素头加载报 `not a DWD head`，用 `--list-models` supplement 解析路径回查；成功则 P218 结案。**若下载后加载失败或组装受阻，则 P218 判「本机 wiring 未通」并如实记录，不伪造出片。**
2. **需要下载或让位的件**：P218 pruned bf16 基座（体积待实测，ModelScope files API 该 id 返回 0/ HF API 空 ⇒ 下轮用 registry 解析后的真实 URL 核）+ 适配器 3.81 GB；P198 TaoMate adapter 2.5 GB、P213 degrid VAE 5.21 GB 排在 P218 后。当前磁盘 **46 GiB**，任一下载后须保 ≥15 GiB，否则让位 sync/release。**禁止**：ModelsLab 1088p DWD 1.7 GB、DWD-UltraFrame 89–135 GB、UD-Q4_K_M 32.76 GiB。
3. **需复跑的实验**：P218 两臂首跑（核心）；若 P218 阻塞则转 P198 零生成件头判据（TaoMate adapter tensor/config 是否含 `taomate_kv`）。
4. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at`/`commits[0].sha`/releases/issues，重点看是否出 build 131 或 release > v0.1.130、Qwen4 3-bit 放宽）；② `Lakonik/pi-H3` ModelScope 全精度适配器是否更新、`wittech/mmh3` Metal DWD 进展；③ `ModelTC/LightX2V`（#1921 gfx1151 后续）、`sgl-project/sglang`、`vllm-project/vllm-omni`；④ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 33 静默槽）；⑤ 社区 AI 雷达/ComfyUI-Wiki/微信公众号 `pi-H3 1.5 DWD 全精度 实测` 是否出现独立复现。
5. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；ModelScope files API 判件必须 `Recursive=true`（R114 坑：非递归漏掉 diffusers 子目录适配器）；大件先 `curl -r` 测速（ModelScope ≫ hf-mirror xethub 桥）；**第 5 步 `nightly_sync.sh` 与第 6 步 `nightly_guard.sh release` 不可省略**。

### 9.17 执行顺序刷新（2026-12-30 03:00 R115，P218 磁盘分层阻塞量化；**含 R+1 = R116 下一日学习计划**；优先于 9.3 / 9.7.2 / 9.8–9.16）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| 1 | **P218 ★★★** | build 130 原生 FL2VA pi-H3 DWD 实跑（**走轻量 int8_convrot 路径**）：R115 K877 实测 pruned bf16 基座 37.46 GiB ⇒ bf16 路径磁盘阻塞（余 ~5 GiB < 15 GiB）。改**先下 `pruned_int8_convrot`（20,970,379,616 B / 19.53 GiB）+ `pi_h3_1_5_4step_dwd_adapter`（3,806,541,560 B / 3.55 GiB）**（先 `curl -r` 测速，ModelScope 本轮 29.4 MB/s），复用本地 `local/MiniMax-H3-FL2VA-8bit/text_encoders/`（Qwen3VL-32B 8-bit，勿下 ModelScope bf16 版 51.5 GiB 文本编码器）；组装 `generate-video→VaeDecodeStage` 走 DWD 像素头跳 vae-decode；960×544/22f/4 步/seed 6/`autotune:false` 两臂 DWD vs VAE decode | 下载 ~23.1 GiB（留 ≥15 GiB） | 日志 `VaeDecodeStage('...'): DWD pixel head from '...' in {:.1f} s -- {} layers over {}-wide features`，无 `not a DWD head`/`did not load`；**★ 前置风险**：若 DiT loader 对 int8_convrot pruned 基座整件拒（参照 K800 fast_decoder 只读 bf16），则须清 ≥30 GiB 改走 bf16 路径或判「int8 组合不通」；对比 SSIM/耗时与 K871 异机锚点（mmh3 M6 24 GB 61.8/54.5 s） |
| 2 | **P198 ★★** | TaoMate adapter（2.5 GB，验 `clean-KV cache ... on disk`），P218 之后串行 | 2.5 GB | 日志含 `clean-KV cache ... on disk` |
| 3 | **P213 ★** | 社区 degrid VAE（5.21 GB，先验 decode tile 恰 256 px，K818） | 5.21 GB | 不触发 16 px 网格 |
| — | **P217 / P172 / P216** | **已结案，不轮询**：P217 否决（K864）；P172/P216 按 19:03 用户指令结案，禁下载 UD-Q4_K_M | — | 仅 build ≥131 或用户新授权可重启 P172 |
| — | **P168 / P211 / P214 / P215** | **事件触发**：等 release > v0.1.130 / build 131 | — | 看 `pushed_at` / tag / feature 号 |

**R+1（R116）下一日学习计划（具体条目，非泛泛「继续学习」）**

1. **优先结案目标：P218 ★★★ 实跑（走 int8_convrot 轻量路径）**。R115 K877 已把体积/磁盘死结量化，R116 直接实跑：① `curl -r 0-16777215` 先测 `Comfy-Org/MiniMax-H3` 的 `diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors`（19.53 GiB）与 `Lakonik/pi-H3/pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors`（3.55 GiB）速率再整件下（大件先测速，Memory feedback_large-file-source）；② 落盘按 `vpipe-workspace/models/Comfy-Org/MiniMax-H3/diffusion_models/` 与 `…/pi-H3/…` 布局，复用 `local/MiniMax-H3-FL2VA-8bit/text_encoders/` + tokenizer + vae/vae_fast/audio_vae（**勿下 ModelScope bf16 文本编码器 51.5 GiB**）；③ 组装 DWD 管线跑 960×544/22f/4 步/seed 6/`autotune:false` **DWD vs VAE decode 两臂**，留日志 + framemd5 + 印相；④ 判据看 `VaeDecodeStage('...'): DWD pixel head from '...'`，无 `not a DWD head`/`did not load`。**若 int8_convrot 基座被 DiT loader 整件拒**（参照 K800 fast_decoder 只读 bf16；DiT loader 是否同限须实测），则（a）记录拒绝串并判「int8 组合不通」，（b）评估清 ≥30 GiB 走 pruned bf16（37.46 GiB）路径（清理候选：`local/MiniMax-H3-Ref2VA-8bit` 或已结案实验 bundle，**先确认不被其它待验项依赖**）后再跑。不伪造出片。
2. **需要下载或让位的件**：P218 int8_convrot 基座 19.53 GiB + 适配器 3.55 GiB（合计 23.1 GiB，留 ≥15 GiB）；P198 TaoMate adapter 2.5 GB、P213 degrid VAE 5.21 GB 排 P218 后。当前磁盘 **46 GiB**。**禁止**：pruned bf16 37.46 GiB（除非先清 ≥30 GiB 且明确走 bf16）、ModelsLab 1088p DWD 1.7 GB、DWD-UltraFrame 89–135 GB、UD-Q4_K_M 32.76 GiB、MLX 4-bit 29.97 GiB、ModelScope bf16 文本编码器 51.5 GiB。
3. **需复跑的实验**：P218 两臂首跑（核心）；如 int8 组合不通则转「清盘后 bf16 单臂先行」或转 P198 零生成件头判据（TaoMate adapter tensor/config 是否含 `taomate_kv`）。不复跑 P217（K864 已确定性否决）。
4. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at`/`commits[0].sha`/releases/issues，重点看是否出 build 131 或 release > v0.1.130、Qwen4 3-bit 放宽——若出 build 131 立即重开 P168/P211/P215 读侧判据）；② `Lakonik/pi-H3` ModelScope 全精度适配器与 pruned 基座是否更新、`wittech/mmh3` Metal DWD 进展；③ `ModelTC/LightX2V`（#1921 gfx1151 后续）、`sgl-project/sglang`、`vllm-project/vllm-omni`；④ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 34→35 静默槽）与 `Comfy-Org/MiniMax-H3`（48 files，盯 pruned 基座体积变化）；⑤ 社区 AI 雷达/ComfyUI-Wiki/微信公众号 `pi-H3 1.5 DWD 全精度 实测` 是否出现独立复现（有独立复现才提升 P218 置信）。
5. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；ModelScope files API 判件必须 `Recursive=true`（R114 坑），且**用 registry `hf_path` 而非 supplement 后缀名作 repo id**（R115 坑①）；**下盘前必实读 files API 体积，不以「pruned」推断「小」**（R115 坑②，bf16 实为 37.46 GiB）；大件先 `curl -r` 测速；**第 5 步 `nightly_sync.sh` 与第 6 步 `nightly_guard.sh release` 不可省略**，60 min 红线到点即先同步。

### 9.18 执行顺序刷新（2026-12-30 12:29 R116，P218 结案；**含 R+1 = R117 下一日学习计划**；优先于 9.3 / 9.7.2 / 9.8–9.17）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| 1 | **P198 ★★** | TaoMate-H3 adapter **零下载件头判据先行**（`curl -r` 读 `TaoLiveAIGC/TaoMate-H3` 件头，验证 `taomate_kv` / 关键张量齐备且非 INT8 ConvRot 拒族），通过后下载 ~2.5 GB 并以**绝对路径**接 `dit_dir`/`lora`（R116 K880 坑①），跑 960×544/22f/4 步/seed 6/`autotune:false` 一臂，复用已落盘的 `minimax_h3_fl2va_pruned_int8_convrot.safetensors` | 下载 ~2.5 GB（23 GiB→~20.5 GiB，≥15 GiB） | 日志含 `taomate: clean-KV cache {} rows x {} layers on disk, {}, read a layer ahead through two {} MB slots`（K677/K281）；确认默认 `auto` 落盘而非 `memory` 换页 |
| 2 | **P213 ★** | 社区 degrid VAE（`minimax_h3_video_vae_degrid_r4_fp16.safetensors` 5.21 GB）**先验件头**（K818：decode tile 必须恰 256 px = N=16；查张量名/`__metadata__` 判是真 decoder 还是旁挂 LoRA），通过后再下载，按 `vae_fast/` 布局挂 `fast_decoder` 或 `vae` 与本地 CrispVAE 对拍 | 下载 5.21 GB（P198 后 ~20.5→~15.3 GiB，**贴红线**；若 P198 未下则 23→17.8 GiB） | 不触发 16 px 网格伪影；输出 960×544/22f 与基线 SSIM/PSNR + 中值滤波后纹理量双口径（SOP 14.1） |
| 3 | **P218 延伸（不重开 P218）** | 若 P198/P213 结案且预算与磁盘仍足够：同 int8_convrot 基座下补 `pi_h3_1_5_2step_dwd_adapter`（3.55 GiB）做 2 步 vs 4 步 DWD 对照，或把 R116 两臂从 22f 扩到 124f 测 DWD 耗时缩放；**不得把 R116 的 −15.7% 直接外推到长片** | 3.55 GiB（需 ≥15 GiB 余量） | `VaeDecodeStage('vae-decode'): DWD pixel head ...` + 124f 无 OOM/无 `did not load`；留 framemd5 与印相 |
| — | **P217 / P172 / P216 / P218** | **已结案，不轮询**：P217 否决（K864）；P172/P216 按 19:03 用户指令结案，禁下载 UD-Q4_K_M；**P218 结案（K879–K881）**，禁再为 37.46 GiB pruned bf16 清盘 | — | 仅 build ≥131 或用户新授权可重启 P172 |
| — | **P168 / P211 / P214 / P215** | **事件触发**：等 release > v0.1.130 / build 131 | — | 看 `pushed_at` / tag / feature 号 |

**R+1（R117）下一日学习计划（具体条目，非泛泛「继续学习」）**

1. **优先结案目标：P198 ★★**（R116 P218 结案后的下一顺位）。① 先 `curl -r` 读 ModelScope `TaoLiveAIGC/TaoMate-H3` 件头做零下载判据（张量含 `taomate_kv` 且非 INT8 ConvRot 拒族，参考 K677/K293）；② 通过后下载 ~2.5 GB（先 16 MiB range 测速），落盘后以**绝对路径**传入 `dit_dir`/`lora`（**R116 K880 坑：`dit_dir`/`lora` 均不接受 registry supplement 名**）；③ 复用已落盘 `Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors` 与本地 `local/MiniMax-H3-FL2VA-8bit/`，跑 960×544/22f/4 步/seed 6/`autotune:false` 一臂；④ 判据看日志 `taomate: clean-KV cache {} rows x {} layers on disk, {}, read a layer ahead through two {} MB slots`。**若件头判据不过或日志无该串则如实判「本机 wiring 未通」，不伪造出片。**
2. **次级目标：P213 ★**。对 `anyMODE/minimax-h3-fl2va-turbo-8step` 中的 `minimax_h3_video_vae_degrid_r4_fp16.safetensors`（5.21 GB）先做零下载件头判据（K818 decode tile 恰 256 px / 张量命名），判通过后才下载；**注意磁盘 23 GiB，P198+P213 合计 ~7.7 GiB 后余 ~15.3 GiB 贴 15 GiB 红线，若任一环节使可用盘 <15 GiB 则 P213 让位，不强行下载**。
3. **需要下载或让位的件**：P198 TaoMate adapter ~2.5 GB、P213 degrid VAE 5.21 GB（各自先件头判据 + 测速）；P218 延伸 2 步 DWD 全精度适配器 3.55 GiB 排最后。当前磁盘 **23 GiB**（P218 已落 19.53 GiB int8_convrot 基座 + 3.55 GiB 4-step DWD + 0.50 GiB 4-step VAE 适配器）。**禁止**：pruned bf16 37.46 GiB、ModelsLab 1088p DWD 1.7 GB、DWD-UltraFrame 89–135 GB、UD-Q4_K_M 32.76 GiB、MLX 4-bit 29.97 GiB、ModelScope bf16 文本编码器 51.5 GiB、ComfyUI INT8 ConvRot DWD 适配器 2.19 GB（vpipe 明确拒，K865/K880）。
4. **需复跑的实验**：P218 核心两臂**不复跑**（R116 已结案）；仅当预算与磁盘充足时做「P218 延伸」的 2 步 DWD 或 124f 缩放（非重开 P218）。主实验给 P198 首跑。
5. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at`/`commits[0].sha`/releases/issues，重点看是否出 build 131 或 release > v0.1.130；若出 build 131 立即重开 P168/P211/P215 读侧判据）；② `TaoLiveAIGC/TaoMate-H3` 与 `Comfy-Org/MiniMax-H3`（files API `Recursive=true`，盯 pruned 基座体积变化与 TaoMate 件头）；③ `ModelTC/LightX2V`（#1921 gfx1151、#1920/#1922–1929 后续）、`sgl-project/sglang`、`vllm-project/vllm-omni`；④ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 35→36 静默槽）、`Lakonik/pi-H3` 与 HF API（**本轮恢复 200，须按日复查 SOP 14.10 时效**）；⑤ 社区侧 ComfyUI-Wiki / AI 雷达 / CSDN/微信公众号 `TaoMate-H3 taomate_kv 落盘`、`pi-H3 1.5 DWD 长片 实测`、`h3-metal ssd-streaming`，仅作待复现线索。
6. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；大件先 `curl -r` 测速（P218 基件实测 40–67 MB/s）；`dit_dir` 与 `lora` 一律传绝对路径（K880）；无论签名是否 DEGRADED（本轮已 SILENT_SLOTS=4），只要具备实跑/零生成判据即按 §P3-2 例外记 NORMAL 增量；**第 5 步 `nightly_sync.sh 117` 与第 6 步 `nightly_guard.sh release 117` 不可省略**，60 min 红线到点即先同步。


### 4.27 第 117 轮（P198 ✅ 结案；新增 K885–K892）

- **P198 ✅ 已结案（2026-12-30 12:50–12:55 实跑）**：`TaoLiveAIGC/TaoMate-H3/adapter_model.safetensors`（2,480,974,080 B / SHA256 `a3ede4a1dce7030adc738fd8926ffd090e1b92e7f38d569626a35a553c0409ad` / 416 F32 rank-128 LoRA 张量覆盖 50 DiT 块 + 2 token_refiner 块，零 `adaln`/`comfy_quant`/`weight_scale`）配 `minimax_h3_fl2va_pruned_int8_convrot.safetensors`（绝对路径），走官方 `docs/pipelines/minimax-h3-taomate.vpipeline` 派生图 `pipelines/r117-p198-taomate.vpipeline`。864×480/124f/24fps/seed 6/`autotune:false`/`i8_gemm:true`/shift 12.0+3.0：**3 m 49 s**，日志精确命中 `taomate: clean-KV cache 13188 rows x 50 layers on disk, 8-bit (groups of 64), read a layer ahead through two 266 MB slots`（R116 §9.18 原定判据），音频 teacher 19.7 s + 视频 4 chunk 40.1/39.3/44.6/26.0 s = 150.1 s，缓存文件峰 9673 MB / 回读 79793 MB / 写 11186 MB；输出 `deliverables/r117/r117-p198-taomate.mp4`（1,417,086 B，H.264 864×480 124 帧 + AAC 32 kHz stereo 5.17 s），124 行 framemd5 + 音频 md5 `ffe681a18db0e075d65614f6137a181b` + 印相 `deliverables/r117/r117-p198-contact-sheet.png` 目检通过。证据 `report/snapshots/r117/p198-verdict.json`、`logs/r117/p198-taomate.log`。**措辞纠正**：`taomate_kv` 是运行时 clean-KV 缓存选项而非权重张量（件头 0 命中），§9.18 的「张量含 taomate_kv」作废。


### 9.19 执行顺序刷新（2026-12-30 12:49 R117，P198 结案；**含 R+1 = R118 下一日学习计划**；优先于 9.3 / 9.7.2 / 9.8–9.18）

| 序 | P | 动作 | 成本 | 判据 |
|---|---|---|---|---|
| 1 | **P213 ★** | 社区 degrid VAE（`anyMODE/minimax-h3-fl2va-turbo-8step` 中 `minimax_h3_video_vae_degrid_r4_fp16.safetensors` 5.21 GB）**零下载件头判据先行**：`curl -r` 读 `__metadata__` 与张量名，核 K818「decode tile 必须恰 256 px（N=16）」、判是真 decoder 还是旁挂 LoRA；通过后 16 MiB range 测速再下载，按 `vae_fast/` 布局挂 `fast_decoder`，跑 960×544/22f/seed 6/`autotune:false` 与本地 CrispVAE bf16（`fast_h3_vae_v2_24l.safetensors`）A/B | 下载 5.21 GB（22→~16.8 GiB，≥15 GiB；若 <15 GiB 则让位不下载） | 不触发 16 px 网格伪影；输出与基线 SSIM/PSNR + 中值滤波后纹理量/颗粒量双口径（SOP 14.1），留 framemd5 + 印相 |
| 2 | **P198 延伸（不重开 P198）** | `taomate_kv:auto`（磁盘 8-bit，R117 已测）vs `taomate_kv:memory` 两臂对照，固定 864×480/124f/seed 6/`autotune:false`/`i8_gemm:true`，量化 R117 观测到的 79793 MB 缓存回读 I/O 对墙钟与峰值内存的影响 | 零下载（P213 后且磁盘仍 ≥15 GiB 才跑） | `auto` 臂命中 `taomate: clean-KV cache 13188 rows x 50 layers on disk, 8-bit (groups of 64), read a layer ahead through two 266 MB slots`；`memory` 臂命中 `taomate: clean-KV cache {} rows x {} layers, {} MB`（无 `on disk`）；对比墙钟 229 s、cache 峰 9673 MB、wired pool 顶满行为 |
| 3 | **P218 延伸（顺位 3，磁盘受限）** | 同 int8_convrot 基座补 `pi_h3_1_5_2step_dwd_adapter`（3.55 GiB）做 2 步 vs 4 步 DWD 对照，或 R116 两臂扩到 124f 测 DWD 耗时缩放；**不得把 R116 的 −15.7% 外推到长片** | 3.55 GiB（P213 后余 ~16.8 GiB，放不下则顺延） | `VaeDecodeStage('vae-decode'): DWD pixel head ...` + 124f 无 OOM/无 `did not load`；留 framemd5 与印相 |
| — | **P217 / P172 / P216 / P198 / P218** | **已结案，不轮询**：P217 否决（K864）；P172/P216 按 19:03 用户指令结案，禁下载 UD-Q4_K_M；**P198 结案（K885–K886）**，不复跑核心单臂；**P218 结案（K879–K881）**，禁为 37.46 GiB pruned bf16 清盘 | — | 仅 build ≥131 或用户新授权可重启 P172 |
| — | **P168 / P211 / P214 / P215** | **事件触发**：等 release > v0.1.130 / build 131 | — | 看 `pushed_at` / tag / feature 号 |

**R+1（R118）下一日学习计划（具体条目，非泛泛「继续学习」）**

1. **优先结案目标：P213 ★（P198 结案后的下一顺位）**。① 先经 ModelScope/HF files API（`Recursive=true`，HF API 本轮再返非 JSON，SOP 14.10 须走第二条路径）定位 `anyMODE/minimax-h3-fl2va-turbo-8step` 的 `minimax_h3_video_vae_degrid_r4_fp16.safetensors`，用 `curl -r` 读 safetensors header 验证 `__metadata__`、张量命名与 K818「decode tile 恰 256 px（N=16）」，判真 decoder 而非旁挂 LoRA；② 通过后才 16 MiB range 测速并整件下 5.21 GB，按 `vae_fast/` 布局挂 `fast_decoder`；③ 与本地 CrispVAE bf16 跑 960×544/22f/seed 6/`autotune:false` A/B，按 SOP 14.1 同时报 SSIM/PSNR 与中值滤波后纹理量/颗粒量，检查 16 px 网格伪影；④ 当前磁盘 **22 GiB**，下载后约 **16.8 GiB**，若任一环节使可用盘 <15 GiB 则 P213 让位，不强行下载。
2. **次级目标：P198 延伸（不重开 P198）**。仅当 P213 已结案且磁盘仍 ≥15 GiB 时，跑 `taomate_kv:auto` vs `taomate_kv:memory` 两臂（864×480/124f/seed 6/`autotune:false`/`i8_gemm:true`，零下载），量化 R117 测出的 79793 MB 磁盘缓存回读（≈8.25× 峰值 9673 MB）对墙钟 229 s 与 wired pool 14952 MB 顶满的影响；判据是 `memory` 臂日志改命中 `taomate: clean-KV cache {} rows x {} layers, {} MB`（无 `on disk`）。
3. **需要下载或让位的件**：P213 degrid VAE 5.21 GB（先件头判据 + 测速）；P218 延伸 2 步 DWD 全精度适配器 3.55 GiB 与 P213 不可同时容纳（22→16.8→13.3 GiB < 15 GiB），顺延至磁盘回血后。**禁止**：pruned bf16 37.46 GiB、ModelsLab 1088p DWD 1.7 GB、DWD-UltraFrame 89–135 GB、UD-Q4_K_M 32.76 GiB、MLX 4-bit 29.97 GiB、ModelScope bf16 文本编码器 51.5 GiB、ComfyUI INT8 ConvRot DWD 适配器 2.19 GB（vpipe 明确拒，K865/K880）。
4. **需复跑的实验**：P198 核心单臂与 P218 核心两臂**不复跑**（R117/R116 已结案）；需复跑的是 P213 与本地 CrispVAE 的 A/B 基线（用 R104 同 960×544/22f/seed 6 口径），以及上述 `taomate_kv` 两臂延伸。
5. **检索复查源（中英双语）**：① `tgo-app-dev/vpipe`（`pushed_at`/`commits[0].sha`/releases/issues，盯 build 131 或 release > v0.1.130；若出立即重开 P168/P211/P215 读侧判据）；② ModelScope `anyMODE/minimax-h3-fl2va-turbo-8step`、`Comfy-Org/MiniMax-H3`、`Lakonik/pi-H3`、`TaoLiveAIGC/TaoMate-H3`（files API `Recursive=true`）；③ `ModelTC/LightX2V`（#1921 gfx1151 H3、#1924 magi2 TurboVAE、#1926–1929 是否合并）、`leejet/stable-diffusion.cpp`（`400a5305` + #2755/#2768）、`comfyanonymous/ComfyUI`（`b1236404`）；④ ModelScope `lightx2v/Minimax-h3-Turbo`（31 files / 75,804,462,395 B 第 36→37 静默槽）、HF API（本轮再次非 JSON，须第二条路径复核）；⑤ 社区侧 `TaoMate-H3` GitHub README（F1 / TaoMate-RefVSR / R1 进展 vs ModelScope 滞后卡）、comfyui-wiki、The_frizzy1、mendaoai，仅作待复现线索。
6. **流程护栏**：`silent_slot_check.sh` 第三参必须传 tag SHA `395c86f5`（K861）；`dit_dir` 与 `lora` 一律传绝对路径（K880）；P198 件头判据已纠正为「416 F32 rank-128 LoRA + 零量化标尺」，**不得再要求权重含 `taomate_kv`**（K885）；上游 raw 文件偶发不可达时改走 `api.github.com/repos/.../contents/...?ref=`（R117 坑③）；无论签名是否 DEGRADED（本轮已 SILENT_SLOTS=5），只要具备实跑/零生成判据即按 §P3-2 例外记 NORMAL 增量；**第 5 步 `nightly_sync.sh 118` 与第 6 步 `nightly_guard.sh release 118` 不可省略**，60 min 红线到点即先同步。


### 9.20 R117-补 语音不正确修复判决（2026-12-30 13:45–14:41，K893–K895）

用户反馈 P198 交付视频「语音不正确」。对成片抽音频 ASR，输出与提示词完全无关的中文幻听词，确认语音语义错误。**三轮配置对照均乱码**（画面正常）：① pruned DiT+`i8_gemm:true`（原 P198）4m14s；② 官方完整 8bit 基座 + 官方配方 4m17s；③ **标准 FL2VA `taomate:off` 28 步联合去噪、绕开流式 teacher** 22m30s。

- **判决（K894 ★★★）**：语音语义错误**非配置错误、非 TaoMate 流式专属**，是 H3 音频语义生成在本机提示词下产出**非语义 babble**（四版音频 mean 响度 −10.6/−10.6/−10.5/−17.3 dB、max 近 0 dB，全是有声 babble 非静音），印证 K820 幻听。**判据升级**：语音验收必须抽 PCM + ASR 逐句比对提示词，**不得用「有音轨/响度/无报错」判语义正确**。
- **K893 ★★**：`i8_gemm` 耦合 clean-KV 缓存位宽（true→false 使缓存 8-bit→bf16），干净对照须记缓存位宽行。
- **K895 修正路径**：本机当前**无可靠纯生成语义语音通路**。方向：① `<d>` dialogue 单句台词（待复现）② 生成静音音轨后外部 TTS 合成再合入（音视频分流）③ 带语音参考音频走 Ref2VA。**交付前 ASR 自检并标注「音频为非语义 babble」**。
- **看板待验更新**：P198 结案结论（K885/K886）**不变**，但补充「音频为非语义 babble」的已知限制；新增 **P219**（语义语音通路：`<d>` dialogue 或 TTS 合成再合入的可行性验证，零下载先查提示词解析，有条件再跑）。
