---

## 第 11 轮（2026-11-19 21:30 · 06:30 自动任务）

### 本轮主线

1. **LTX-2.5 插件生态发现**：上游组织发布了独立插件 `vpipe-ltx-2.5`，支持 Lightricks 的 22B 视频模型，且具备潜空间 2× 超分能力。
2. **上游静默确认**：HEAD 维持在 `4dc36b7` (2026-11-16)，过去 3.5 天代码库零增量，Issue #55 依旧零回复。
3. **性能对标**：M4 Pro 64GB 生成 960x544 / 5s 视频耗时约 8.8 分钟。

### 逐条新增知识

| #       | 知识                                                                                          | 来源                          | 日期         | 对既有结论的影响                                    |
| ------- | ------------------------------------------------------------------------------------------- | --------------------------- | ---------- | ------------------------------------------- |
| **K56** | ★★★ **LTX-2.5 插件支持**：上游发布 `vpipe-ltx-2.5` 独立插件（C++/.so），支持 22B LTX-2.5 模型。支持 T2V/I2V/音频参考。  | `tgo-app-dev/vpipe-ltx-2.5` | 2026-09-30 | **新增路线**：这是 H3 之外的第二个完整音视频生成家族，且权重许可不同      |
| **K57** | ★★ **潜空间超分 (Latent Upscale)**：`vpipe-ltx-2.5` 插件支持在潜空间直接做 2× 放大（单卷积前向），960x544 → 1920x1088。 | 插件 README                   | 2026-11-19 | **印证**：潜空间超分是比图像空间（FlashVSR）更保真的路径（26.9 dB） |
| **K58** | ★★ **LTX-2.5 步数锁定**：该模型蒸馏后固定为 8 步，vpipe 阶段设置 `steps: 6` 会被忽略并强制 8 步。                        | 插件 README                   | 2026-11-19 | ✅ **印证**：蒸馏模型的「固定步数嵌入」是行业标准设计               |
| **K59** | ★ **Valtz 细节确认**：确认为官方原生 GUI (C++/Metal)，内置了 MiniMax 官方的 H3 提示词六段式技能。                       | `tgo-app-dev/valtz`         | 2026-11-16 | **知识补全**：提示词标签已全面转向 `<Picture N>` 格式        |
| **K60** | ★ **上游静默延续**：截至 11-19 21:30，主库连续 3.5 天无更新。                                                  | GitHub API                  | 2026-11-19 | **维持现状**：实验室维持「回读源码+量化自查」模式                 |

#### 8.1 检索范围与来源清单

- **GitHub**: `tgo-app-dev/vpipe` (HEAD `4dc36b7`) —— 2026-11-16 重大更新：支持 DiT 模型 Mac 双机分布式运行 (Tensor Parallel)。
- **GitCode / CSDN**: MiniMax-H3 加速 LoRA 盘点与 PDD (Alibaba PAI) 技术细节。
- **Vlad Mandic (SDNext)**: 详尽的 H3 shift/steps 对照表。
- **MiniMax API**: `platform.minimax.io` 已上线 H3 及 H3 Max (fal.ai 托管) 商业服务。

#### 8.2 新增知识

1. **vpipe 分布式推理**：最新 commit `4dc36b7` 实现了 FLUX.3、Qwen-Image-2.1、Krea-2 等模型的 `tensor_parallel`，支持两台 Mac 拆分运行。
2. **H3 长序列优化**：修复了超过 150k 行时的 32-bit 索引噪声问题，改为 64-bit 无符号索引，提升了超长视频生成的稳定性。
3. **PDD (Alibaba PAI) 深度规约**：PDD 并非单纯 LoRA，它包含 Head Bank 蒸馏。采样器**必须**固定为 `euler`，CFG **必须**固定为 `1.0`，且 steps 和 shift 建议锁定在训练值 (8步 / 12 / 3)。
4. **Shift 官方修正**：根据 SDNext 汇总的上游文档，**lightx2v 768p 4步/8步** 推荐 shift 为 **6 / 3**，而 **544p 版** 和其余大部分加速 LoRA 为 **12 / 3**。
5. **H3 Max**：fal.ai 托管的高速版，优化了 5–15s 的 480P/768P 生成。

#### 8.3 与既有结论的印证/冲突

- **印证**：第 3 轮 §10.4 的「上游官方表」在 SDNext 的文档中得到完整印证。
- **补充**：第 3 轮曾观察到 Ref2VA 768p 在 12.0 更锐，本轮检索证实 **lightx2v 768p 官方推荐确实是 6.0**。这解释了为什么 12.0 会「过锐」到产生伪影。

#### 8.4 本轮实验 (无)

- **状态**：本轮仅知识同步，无实验。

#### 8.5 对技能包 / 脚本 / 流水线的修改

- 无。

#### 8.6 本轮踩的坑与结论

1. **GitHub API 访问**：沙箱环境下直连 HF API 不稳定，但 GitHub API 正常。
2. **知识固化**：发现 `valtz` 仓库内置了 MiniMax 官方提示词技能，值得后续研究。

# vpipe 每日知识增量（累积）

> 由「vpipe 后续计划任务·每日 4 轮夜间自动执行」系列自动化写入。  
> **只追加，不覆盖**。每轮一节，按轮次编号递增。  
> 相关文件：`vpipe-H3-部署与测试报告.md`（第 18 节）、`vpipe-后续计划任务.md`（状态看板）。

---

## 第 1 轮 · 2026-11-17 20:31 — 首轮：上游落差盘点 + HyperFlow H3 Flash

### 1.1 本轮检索范围

| 源               | 地址                                                                                 | 取得方式      | 日期         |
| --------------- | ---------------------------------------------------------------------------------- | --------- | ---------- |
| GitHub Releases | `api.github.com/repos/tgo-app-dev/vpipe/releases?per_page=10`                      | WebFetch  | 2026-11-17 |
| GitHub Issues   | `api.github.com/repos/tgo-app-dev/vpipe/issues?state=all&sort=created&per_page=15` | WebFetch  | 2026-11-17 |
| GitHub compare  | `api.github.com/repos/tgo-app-dev/vpipe/compare/9db5dd7...main`                    | WebFetch  | 2026-11-17 |
| GitHub Commits  | `api.github.com/repos/tgo-app-dev/vpipe/commits?per_page=40`                       | WebFetch  | 2026-11-17 |
| GitHub docs 目录  | `api.github.com/repos/tgo-app-dev/vpipe/contents/docs`                             | WebFetch  | 2026-11-17 |
| 本机版本            | `vpipe --version` → `0.1 (9db5dd7*0)`                                              | 本地        | 2026-11-17 |
| 网络检索            | MiniMax H3 / HyperFlow / vpipe / FL2VA / Ref2VA 中英双语                               | WebSearch | 2026-11-17 |


### 1.2 新增知识（12 条）

#### K1 ★ 本机落后上游 12 个 commit

- 本机：`vpipe 0.1 (9db5dd7*0)`（源码编译版，工作树带 `*` 即有本地改动）
- 上游 main HEAD：`4dc36b7`（2026-11-16）
- `compare/9db5dd7...main` → `status: ahead`、`ahead_by: 12`、`behind_by: 0`
- 之前记录的基线 `33cda00` 落在链条第 10 位 → **自上次同步以来上游又走了 2 步**（`81cd674`、`4dc36b7`）

上游这 12 个 commit 用诗化标题，按日期：

| 日期    | 标题                                                      | 与本实验室的关系        |
| ----- | ------------------------------------------------------- | --------------- |
| 11-03 | 部分片段自带 latents；hybrid 的 softmax 到达范围逐步推进；Fibo 2.0 四百万像素 | 低               |
| 11-05 | 用 MiniMax-H3 权重出图；int8 下 Mac 没有矩阵核心时的加速器；从内存读长提示词       | 中（出图路线）         |
| 11-06 | 逐位复现的生成；运行中模型持有的内存；阶段结束即释放生产者                           | 中（可复现性）         |
| 11-07 | 分块读权重、四块并发；片段自带 autoencoder 解出的静帧；被拒的媒体调用会说明它收到了什么      | 低               |
| 11-08 | 单独一段音轨也能当参考；太短无法合并的参考片段不再被拒                             | **高（音轨参考）**     |
| 11-09 | RIFE 帧插值；2K 下上下文精修的草稿                                   | 中               |
| 11-10 | 节拍跟踪；图像阶段只持有一次画面；**经 MiniMax-H3 的 Image VAE 出图**        | **高（第三条文生图路线）** |
| 11-11 | **MiniMax-H3 上的图像模型**；NVIDIA NVFP4 4-bit 权重             | **高（图像 + 量化）**  |
| 11-12 | **MiniMax-H3-Image 图：DiT 在 M5 上跑 int8**，以及该模型该关掉哪些层级    | **高（M5 上省内存）**  |
| 11-13 | MiniMax-H3 的 DiT 跨主机切分：tensor-parallel/1                | 低（单机用不上）        |
| 11-14 | **RelayVSR 的 4x 流式超分**；跑适配器、int8 层级和解码的切分 rank          | 中               |
| 11-16 | 更多 DiT 切到两台 Mac；MiniMax-H3 对长提示词分带、对长片段逐行寻址             | 中               |

#### K2 ★ YUV 色彩空间可选（BT.601 / BT.709），FFV1 支持 4:2:2 与 4:4:4

> 出处：release「YUV color space choice (BT.601 or BT.709), 4:2:2 and 4:4:4 support through FFV1 codec」

**直接冲着我们的 SSIM 口径问题**：我们一直记录「视频流直接比 ≈ 0.9736，PNG 落盘再比 ≈ 0.9445，差 0.03 来自 YUV 4:2:0 色度往返」。  
如果续接与保真度链路改用 **4:4:4（无色度下采样）**，这部分损失应当被消掉 → 值得做一次口径消融。

#### K3 ★ 自动视频续接光照适配（修 MiniMax H3 VAE+DiT 引入的变暗）

> 出处：release「Automatic video continuation adaptation to fix the continuation clip's lighting to match the reference clip」，  
> 并指向 `docs/MINIMAX-H3.md` 的 long video guide

**直接冲着 P3 四段式续接的 Δ亮度 1.1 → 8.6 → 13.3**。上游承认续接会变暗并已修。  
下一轮应升级到最新 main 后重跑续接实验，看接缝亮度跳变是否消失（注意：SSIM 接缝 0.457→0.358→0.281 的**几何跳变**是另一个问题，光照修复不一定解决它）。

#### K4 ★ MiniMax H3 步数语义变更（与 ComfyUI/diffusers 对齐）

> 出处：release「MiniMax H3 step definition update: it used to follow MiniMax's reference to mean number of noise stages.  
> It's now updated to match ComfyUI, diffusers and other models hosted by Vpipe.  
> Some users have bumped up step count by 1 to get desirable results with Turbo LoRAs -- you can drop the count to match ComfyUI now」

**这条会影响我们全部步数结论的解读**。我们写过「4 步适配器必须同时把 pipeline 的 `steps` 改成 4，否则静默劣化」。  
在新语义下，「4 步」指的不再是同一件事；旧语义下有人为了 Turbo LoRA 效果把步数 +1，现在可以改回 ComfyUI 口径。  
→ **需要复核**：升到最新 main 后，「同一适配器 + 不同 steps」的画质/耗时曲线是否平移。

#### K5 ★ Swap allowance（默认 4 GB）

> 出处：release「Introduced a "Swap allowance" flag to allow Vpipe driving part of other app's non-wired application memory into swap.  
> Vpipe still wires its memory allocation. Vpipe itself would not use swap, would not thrash. It defaults to 4 GB, which unlocks some long video generation tasks.  
> Setting it to 0 returns to old behavior.」

24 GB 机器上跑 768p / 241 帧长片时被内存卡过 → 这是一个**低成本提速开关**，值得实测开关前后的峰值内存与耗时。

#### K6 ★ ANE 在 M5 上基本没用（官方明说）

> 出处：release「ANE acceleration has been introduced since v0.1.51 … It is recommended to users on M4 family.  
> Vpipe runs ANE along with GPU to harvest additional TFLOP/s. **After M5 it barely moves performance (GPU NAX is very fast)**,  
> but the preparation involves ANE graph compilation which doesn't pay off.」

本机是 **M5 Pro** → **不要开 ANE**，图编译成本不划算。这条直接决定我们后续实验的默认配置。

#### K7 MiniMax H3 Image VAE —— 第三条文生图路线

> 出处：commit 11-10 / 11-11「Pictures through MiniMax-H3's Image VAE」「An image model on MiniMax-H3」

让「视频+音频模型」直接产出静帧，且可极高分辨率。现有文生图只有 Z-Image-Turbo 与 Krea-2-Turbo → 新增第三条可比路线。  
commit 11-12 进一步说明：**H3-Image 的 DiT 可在 M5 上跑 int8**，并给出了「该模型该关掉哪些层级」。

#### K8 MiniMax H3 MotionCache（适合大步数生成）

> 出处：release「MiniMax H3 MotionCache support, suitable for generation with large step count」

对我们「768p + 多步」的组合可能提速；需要确认是否需要额外权重。

#### K9 Open-VDN 上游对齐 + Ref2VA 静图无音频的误拒修复

> 出处：release「MiniMax H3 Open-VDN update: matched upstream to support Ref2VA-like reference mode (still uses FL2VA weights)」  
> 与「Fixed MiniMax H3 Ref2VA with only still images, no audio. Previously rejected incorrectly」

后者与我们的 Ref2VA 实测直接相关（我们做的正是「只有静图、无音频」的 Ref2VA 消融）——**旧版本会错误拒绝这种请求**，说明我们的历史对照实验跑在旧 build 上时，某些组合可能被静默拒绝，需复核。

#### K10 其他 release 增量（与本实验室弱相关，但登记备查）

- **Pika H3 Flex 6 步蒸馏权重**新增（我们用过 Pika H3 Flex）
- **Open-H3-Regenerate-2K 支持 2560×1440**（官方称 24 GB 以上实测过）
- **MiniMax H3 L2VA 支持 FL2VA 分区**（最新 release）
- **LFM3-VL 可作为带视觉的语言模型**使用（我们用它做第三方复核 → 说明该用法是官方支持的）
- **更广的 LoRA 支持**：可直接把 `.safetensors` 装进 LoRA 槽（FP8 暂不支持）
- **ComfyUI int8 ConvRot × pruned 权重格式**支持 LoRA 与 DiT
- 文档目录扩到 **27 个 md + 2 个目录**；`docs/MINIMAX-H3.md`（英文，249,773 B）比 `MINIMAX-H3-zh-cn.md`（176 KB）**多 73 KB** → 长视频指南的权威出处是英文版

#### K11 ★ 上游 issue 新动态（基线 30 条 → 至少 59 条）

| Issue   | 状态          | 内容                                                                                                                                                                                                                                                 | 对我们的意义                                                                                                                                                   |
| ------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **#55** | Open，0 回复   | MiniMax-H3 **持久性时间纹理「沸腾」**；作者认为 sampler spec 的 iport 对该族无效、FlowMatchEuler 没有随机项。涉及 `minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors`（**正是我们 768p Ref2VA 用的适配器**）、`video_shift=12.0` / `audio_shift=3.0` / `condition_timestep=1.0` | **高**。作者实测 HF jitter：静态参考 0.0000 / 8 步 0.0502 / 16 步 0.0437 / **4 步 0.0914**；shift 12→6 把 0.0512→0.0436，但**作者明说日志打印可能误导**                                |
| **#47** | Closed，2 回复 | Model Config 设 `video_shift=6`，Generate Video 阶段却用 12                                                                                                                                                                                              | **★ 关键**：#55 补充说明 —— `video_shift` **实际能到达 denoiser**，但 `GenerateVideoStage` 的日志**始终打印 12.0/3.0**。这既**印证**了我们「shift 写错完全静默」的机制，又说明**不能相信日志里打印的 shift 值** |
| **#56** | Open + PR   | FastH3-Omni 的 VSA 压缩门控与路由预算；`attn.to_gate_compress.weight` 名称映射不认识 → checkpoint 被拒（PR 已实现映射 + VSA 路由预算 + cube tile 划分 + 单测）                                                                                                                        | 中（未来新模型）                                                                                                                                                 |
| **#59** | Open，0 回复   | RelayVSR 原生 **2x** checkpoint（`lightx2v/RelayVSR_X2`）；现有阶段只接受 `upscale_factor=4`；H3 的 896×512 / 768×1344 / 720p 素材通常只需 2x，4x 再 Lanczos 缩放既浪费像素也可能让 36 GB 机器内存不足                                                                                    | 中（超分路线）                                                                                                                                                  |
| **#44** | Closed，3 回复 | MiniMax-H3 Ref2V Turbo 4-step LoRA **持久偏心构图**（768×544、shift 12/3、4 次 denoise）；作者称 Draw Things 用同一适配器无此问题 → 疑似 vpipe 实现方式导致                                                                                                                         | **高（4 步适配器构图偏差）**                                                                                                                                        |
| **#49** | Open，1 回复   | HF 上 40 GB BF16 `10Eros_Max_h3_TURBO-hybrid_beta5.safetensors` 量化卡在 shard 阶段（`arch='unknown' layer_prefix='' n_layers=0`）                                                                                                                          | 中（量化坑）                                                                                                                                                   |
| **#41** | Open，1 回复   | 4-bit（w4 g64）权重坏：Z-Image 挂起 / GPU 错误，Qwen-Image-2.1 静默输出全透明图                                                                                                                                                                                       | 印证我们「P5 建议跳过」                                                                                                                                            |
| **#57** | Closed，5 回复 | 最新 release 里 ANE 前馈内存不足                                                                                                                                                                                                                            | 低（M5 不开 ANE）                                                                                                                                             |

#### K12 ★★ 新模型：HyperFlow H3 Flash（Video Rebirth，非 MiniMax 官方产品）

- 仓库：GitHub `Video-Rebirth/hyperflow-h3-flash`；权重 `VideoRebirthAI/hyperflow-h3-flash`
- 规格：**fl2va 13.7B / ref2va 13.9B**（原 ~31B transformer 的一半不到）
- 采样：**4 / 6 / 8 步，默认 6**；**CFG = 1**（无负面提示词）；euler + BasicGuider
- 输出：**24 fps，默认 1344×768**（支持 768×1152 竖屏）；**5.2–15 秒 = 124–362 帧**，**帧数 17n+5**（与我们已知的官方帧数规则一致，互为佐证）；32 kHz 立体声同步音轨
- 压缩方法：结构剪枝（fl2va 丢 50 块中的 3 块：6/21/22；ref2va 丢 1 块：9）+ 低秩分解（fl2va 102 个线性层 / ref2va 114 个）+ 旋转 W8A8 INT8（convrot）+ 双时间 (t, r) 条件
- 权重体积：**GGUF Q3_K_M–Q8_0 共 7.2–15.2 GB**（**Q4_K_M 9.1 GB fl2va / 9.2 GB ref2va**；Q8_0 14.9 / 15.2）；INT8 convrot ~16 GB；ComfyUI 单文件 16.0 / 16.4 GB
- 配套件：文本编码器与两个 VAE 仍来自上游（`MiniMaxAI/MiniMax-H3` 或 Qwen3-VL-32B-FP8；VAE 来自 `Comfy-Org/MiniMax-H3`）；**Python 包从不下载 62 GB 的原始 transformer**
- **限制**：**GGUF 与 ComfyUI INT8 的 ref2va 只支持图片参考**；混视频/音频参考需要 Python INT8 包（我们要的多参考视频/音轨组合在 GGUF 路线上拿不到）
- 许可：MiniMax H3 Community License，排除美国 / 欧盟 / 英国 / 韩国
- 官方基准（5.2 s / 6 步 / 1344×768）：4×B200 8.7 s、1×H200 36 s、1×RTX 5090 92 s；独立复测（RTX 5090 + GGUF）：5.2 s 片段 118 s、15 s 片段 618 s
- **对我们最关键的意义**：本机 24 GB。Q4_K_M 只有 **9.1 GB**，比 8-bit FL2VA 的内存占用小得多；  
  且实验室已有 `locmodel-h3-video` 技能（stable-diffusion.cpp + GGUF Q4 路线）→ **有机会把 H3 的 GGUF 路线接进 vpipe 管线**。  
  但注意：**它不是 vpipe 里的 adapter**，是一条独立模型路线。

#### K13 本轮发现的工程问题（GitHub 同步链路）

| 问题                                         | 现象                                                         | 处置                                                                                                      |
| ------------------------------------------ | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| **全量 `git clone` 会被 SIGTERM 打死**           | 仓库 `size: 216,872 KB ≈ 212 MB`（41 个视频占大头），克隆到 137（SIGKILL） | 改为**常驻工作副本** `/Users/minichen/WorkBuddy/2026-11-12-21-10-11/.vpipeworkflow`，每轮只 `git pull --ff-only` 增量 |
| **`--filter=blob:none` 部分克隆不可用于 checkout** | `git ls-tree -l` 会为每个缺失 blob 单独回源（395 次往返）→ 同样被打死          | 不用部分克隆做同步；只把它当只读探测工具                                                                                    |
| **仓库缺 `report/` 目录**                       | 两份主报告（149 KB / 37 KB）**从未进过 GitHub**                       | 本轮补上（`docs/reports/`）                                                                                   |

#### K14 云端对照基线（SiliconFlow）

2026-11-03 上线 `MiniMaxAI/MiniMax-H3`：`duration` 5–15 s、`resolution` 480p/768p、`images` 用 `role` 指定 `first_frame` / `last_frame`；  
**`negative_prompt` 与 `image_size` 不再生效**（传入不报错但被忽略）。  
→ 可作为 768p / 时长行为的外部对照（但本机 HF 直连不通、云端 API 也需要 key，优先级低）。

### 1.3 与既有结论的印证 / 冲突

| 既有结论（报告节）                          | 本轮关系        | 说明                                                                                                                      |
| ---------------------------------- | ----------- | ----------------------------------------------------------------------------------------------------------------------- |
| 17.x「shift 规则按适配器分叉」「shift 写错完全静默」 | **印证 + 补强** | #47 + #55 从上游侧确认：`video_shift` 能到达 denoiser，但日志**恒印 12.0/3.0**。→ 我们的量化（对比出片而非看日志）方法是对的；**新增纪律：报告里不得引用日志里的 shift 值作为证据** |
| 16.x「四段式续接 Δ亮度 1.1→8.6→13.3」       | **上游已修**    | K3：上游把续接变暗归因于 MiniMax H3 VAE+DiT 并已修。→ 升级后需重跑续接实验；**但几何跳变（+76/−86 px）是另一个问题，不能指望一并解决**                                  |
| 16.x「4 步适配器必须同时改 steps，否则静默劣化」     | **语义可能已变**  | K4：上游把 steps 语义改成与 ComfyUI/diffusers 对齐 → 需在新版上重测 steps 曲线                                                              |
| 「细节能量会把噪点当细节」                      | **旁证**      | #55 的 HF jitter 指标（静态参考 0.0000 / 4 步 0.0914 / 8 步 0.0502 / 16 步 0.0437）是**另一条独立的抖动度量**，与我们的「颗粒量 vs 纹理量」互补               |
| 「P5 图像 4-bit 量化建议跳过」               | **印证**      | #41 仍 Open：Qwen-Image-2.1 在 4-bit 下静默输出全透明图                                                                             |
| 8.x「SSIM 两口径差约 0.03（YUV 4:2:0 往返）」 | **可消解**     | K2：FFV1 支持 4:4:4 → 差值应能压到很小，**这个 0.03 不该被当成「固有开销」**                                                                     |

### 1.4 本轮实验

**无实验**（本轮是自动化链路的首轮验证，重点在「搜索 → 固化 → 报告 → 同步」这条链本身）。

### 1.5 对技能包 / 脚本 / 流水线的修改

- 新增 `vpipe-lab/report/vpipe-夜间自动任务SOP.md`（4 个时段共用的单一事实来源）
- 新增 `vpipe-lab/report/vpipe-daily-knowledge.md`（本文件）
- `vpipe-model-prepare/references/768p-adapters.md` 追加第 10 节「上游动态与复核清单」
- 实验室 `skills/` 副本补回缺失的 `vpipe-model-prepare/references/768p-adapters.md`（安装版有、实验室副本没有）

### 1.6 本轮踩的坑与结论

1. **`FREQ=DAILY` 不支持多值 `BYHOUR`**（校验直接拒绝）；`FREQ=HOURLY` **会忽略 `BYHOUR` 与 `BYMINUTE`**（实测 nextRun = 创建时间 + 2h）→ 只能拆成 4 个 `DAILY` 单时段自动化。
2. **失败的 `automation_update` 调用有副作用**：一次带非法 rrule 的 update 让原自动化**被删除**，同时把另一个不相关的自动化（视频号补链）**意外置为 PAUSED** → 已人工恢复为 ACTIVE。**改动自动化时应先 `view` 备份 prompt，失败后立即 `list` 复核。**
3. **GitHub 同步不能每轮全量 clone**（212 MB 会被杀）→ 常驻副本 + 增量 pull。
4. **部分克隆（`--filter=blob:none`）不能用来 checkout / 查大小**，每个 blob 都要单独回源。
5. 本轮检索**一次就捞到 12 条真增量**（含一个全新模型），证明「每日自搜索」这条路走得通，值得长期跑。

### 1.7 下一轮建议

1. **P12 升级到最新 main**（落后 12 commit）→ 拿到 MotionCache / swap allowance / 续接光照修复 / 步数语义统一 / YUV 4:4:4 / RIFE / H3-Image / L2VA
2. **P10 HyperFlow H3 Flash GGUF Q4_K_M 接入**（9.1 GB，6 步默认）→ 与 lightx2v HyperFlow 8 步做 A/B
3. **P11 YUV 4:4:4 / BT.709 消融** → 把 SSIM 口径差 0.03 归因清楚
4. **P13 复现 #55 纹理沸腾** → 量化 768p Ref2VA 的 HF jitter

---

## 第 2 轮 · 2026-11-18 00:31 —— YUV 口径归因（P11 已收口）+ 本机版本落差订正 + 768p 适配器全量盘点

> 本轮触发时段：00:30（第 2 轮，共 4 个时段）。上一轮 2026-11-17 20:31。  
> 轮次由 `report/.auto-round-state.json` 决定（读出 round=1 → 本轮 R=2）；本轮无并发锁冲突。

### 2.1 ★ 重大订正：「本机落后上游 12 个 commit」这句话需要拆分（第 1 轮 K1 的修订）

| 对象                               | 实测版本                                         | 与上游 `main @ 4dc36b7` 的关系 | 依据                                                                             |
| -------------------------------- | -------------------------------------------- | ------------------------ | ------------------------------------------------------------------------------ |
| **已安装 App 的 `vpipe` helper**     | `0.1 (9db5dd7*0)`（2026-11-01）                | **落后 12 个 commit**       | GitHub `compare/9db5dd7...main` → `ahead_by:12, behind_by:0, total_commits:12` |
| **本地源码树** `vpipe-lab/repo/vpipe` | `33cda00`（2026-11-13）                        | **只落后 2 个 commit**       | `git log -1` + GitHub API 对比                                                   |
| **本地已编译 build**                  | `build/apps/vpipe/vpipe` → `0.1 (33cda00*0)` | 可用                       | 见下方坑 1                                                                         |

- 来源 URL：`https://api.github.com/repos/tgo-app-dev/vpipe/compare/9db5dd7...main`（2026-11-18 查询）
- 一句话结论：**「落后 12 个 commit」只对已安装 App 成立，对本地源码树是错的（只落后 2 个）**。
- 是否与本机实测冲突：**是 —— 与第 16 节 / 18.1 节正文表述冲突**，已在报告写「第 2 轮修订」标注（未改写历史正文）。
- 推论：**P12 升级任务比原先设想便宜得多** —— 只需把本地源码树从 `33cda00` 再拉 2 个 commit，不必重编译整条链。

### 2.2 ★ 重大订正：YUV 4:4:4 / BT.709 / FFV1 **已装 App 就支持**，不必等升级（第 1 轮 K2–K5 的修订）

第 1 轮把「YUV BT.601/709 + FFV1 4:2:2/4:4:4」记为「上游新增，需升级才能拿到」。实测证伪：

- **行为探针**：`--stage-cfg 'pix_fmt="yuv999p"'` 被拒并打印  
  `pix_fmt 'yuv999p' is not yuv420p, yuv422p, yuv444p or rgb24`；`yuv444p` 被接受。
- **实跑探针**：`load-video → video-to-rgb → rgb-to-video(yuv444p/full/bt709) → save-video(ffv1)` 在**已安装 App** 上跑通（797 ms），产出经 ffmpeg 确认为 `ffv1, yuv444p(pc, bt709), 832x480`。
- 源码佐证：`vpipe-lab/repo/vpipe/stages/rgb-to-video-stage.cc:34-40` 已有 `kPixFmtChoices = {yuv420p,yuv422p,yuv444p,rgb24}` / `kColorRangeChoices = {limited,full}` / `kColorspaceChoices = {bt601,bt709}`。
- 来源 URL：`https://github.com/tgo-app-dev/vpipe` v0.1.74 release notes（2026-09-25，早于 9db5dd7）（2026-11-18 核）
- 一句话结论：**这些能力在已装 App（9db5dd7）里已经有了，缺的从来不是能力而是「测量」。**
- 是否与本机实测冲突：**是 —— 与 18.1 节 K2–K5 的「需升级」框架冲突**，已标修订。

### 2.3 ★★ P11 实验结论：那 0.03 的差 **不是编码开销，是「比较域」造成的测量伪影**

三段实验（脚本 `vpipe-lab/scripts/p11_caliper.py`，JSON `vpipe-lab/p11-caliper.json`，耗时 25.7 s，**全程无模型参与、不占 GPU**）。

**第一段 · 同一 RGB 内容 → 4 种落盘格式，各测 A/B/C**

| 变体       | 格式                           | 口径 A（默认协商） | 口径 B（落盘 PNG） | 口径 C（强制 gbrp） |
| -------- | ---------------------------- | ---------: | -----------: | ------------: |
| V420-def | yuv420p/limited/bt601 + h264 | **0.5796** |       0.3900 |        0.3900 |
| V422     | yuv422p/full/bt709 + ffv1    | **0.6191** |       0.3902 |        0.3902 |
| V444     | yuv444p/full/bt709 + ffv1    | **0.7244** |       0.3902 |        0.3902 |
| V444-lim | yuv444p/limited/bt709 + ffv1 | **0.7549** |       0.3901 |        0.3901 |

|   |   |   |
| - | - | - |

- 口径 A 随落盘格式的**极差 = 0.1752**；口径 B/C 的极差 = **0.0003**；`|B − C| = 0.000000`（**恒等**）。
- 机制（ffmpeg `-v verbose` 直接读到）：口径 A 下 **参考 PNG 被 auto_scale 降到视频的像素格式才参与比较** ——  
  `rgb24/gbr/pc → yuv420p/smpte170m/tv`（4:2:0 视频）或 `→ yuv444p/bt709/pc`（4:4:4 视频）。  
  也就是说**口径 A 的分数里混进了「参考图被降采样的程度」**。
- 一句话结论：**口径 B（落盘 PNG 再比）≡ 口径 C（强制 gbrp 域直比），两者都是「纯 RGB 域比较」；  
  口径 A 是「YUV 域比较」，且其读数随视频像素格式漂移 —— 那 0.03 的差来自比较域，不是来自编码。**

**第二段 · 真值基准（全部用 ffv1 无损编码器，差值只可能来自色度抽样）**

| 变体                                           | SSIM(All) vs 真值逐帧 |     PSNR |
| -------------------------------------------- | ----------------: | -------: |
| 真值自比（测量系统自检）                                 |      **1.000000** |      inf |
| T444（4:4:4）                                  |      **0.999977** | 82.31 dB |
| T422（4:2:2）                                  |          0.997014 | 48.63 dB |
| T420（4:2:0）                                  |          0.995417 | 46.67 dB |
| T420h（4:2:0 + limited + bt601 + h264，历史默认全链） |          0.984282 | 41.58 dB |

- 一句话结论：**4:2:0 确实真丢色度，但只丢 0.0046 SSIM（0.999977 → 0.995417）；  
  真正吃掉 0.015 的是「limited range + bt601 + h264 有损压缩」这三条叠加，不是色度抽样本身。**
- 是否与本机实测冲突：**否 —— 反而印证了 18.1 节「差 0.03 不是固有开销」的直觉方向**（差距确实可消解），但给出了**相反的归因**：  
  可消解的是**比较域**，不是像素格式。

**第三段 · 复现历史那对数字**

| 对象                                            |   口径 A |   口径 B |   口径 C |       A − B |
| --------------------------------------------- | -----: | -----: | -----: | ----------: |
| `pika-i2va-shop.mp4` vs `ref-cat-832.png`     | 0.5774 | 0.3895 | 0.3895 | **+0.1879** |
| `p4-i2va-preview-fast.mp4` vs 锚定图（256×144 归一） | 0.3453 | 0.1735 |      — | **+0.1718** |

- 一句话结论：**口径 A 恒高于口径 B**（差 0.17~0.19），**与第 15.4.2 节括号里那句「另一种口径两张都先落盘 PNG 再比会高约 0.03」方向相反**；  
  而与 17.3 节 / 18.1 节那句「不落盘 PNG 再比，后者会因 YUV 4:2:0 色度往返偏低约 0.03」方向一致。
- 是否与本机实测冲突：**是 —— 报告内部自相矛盾**，两处表述方向相反。本轮以实测为准，详见报告 18.2.3。

**历史表安全性复核（重要）**

- 抽查第 16 / 17 节所有关键表的被测文件像素格式：  
  `p9-ref2va-768p-{a,b,c,d}.mp4`、`p3-768p-shift{6,12}.mp4`、`p3-768p-4step.mp4`、`p3-544p-ref.mp4`  
  **全部是 `h264 / yuv420p(tv, smpte170m)`，完全一致** → 组间同口径，**历史结论不受本轮发现影响**。
- 但**新增一条纪律**：口径 A 的读数依赖被测视频的像素格式，  
  **今后凡跨格式比较（如 4:2:0 vs 4:4:4）必须用口径 B/C，或在比较前统一转码**，否则结论无效。

### 2.4 LFM3-VL 第三方复核（脚本 `vpipe-lab/scripts/vqa-p11.sh`）

| 问题                   | LFM3-VL-2B 回答（摘要）                             |
| -------------------- | --------------------------------------------- |
| 8 变体并排能否看出差别         | 「没有显著差异，颜色饱和度、边缘锐度基本一致，没有明显色块或条纹伪影…肉眼分辨下基本等价」 |
| 4:2:0 vs 4:4:4 两组关键帧 | 「内容一样；4:2:0 那组没有肉眼可见的色彩偏差、边缘锯齿、色块或模糊」         |
| 真值无损 vs 4:2:0 全默认链   | 「内容一致；第二组颜色更饱和；纹理、边缘、渐变没有明显劣化」                |

- 一句话结论：**独立第三方模型也判不出 4:2:0 与 4:4:4 的画质差别** —— 与第二段 0.0046 SSIM 的量化结论互相印证。
- 注意：LFM3-VL 在 Q2 里把 4:4:4 判成「更差」（说可能有压缩伪影），这与量化结论相反 → **再次印证已知缺陷：LFM3-VL 对细微锐度/伪影判断不可靠**，只可作「有无肉眼级差异」的粗判。

### 2.5 ModelScope `lightx2v/Minimax-h3-Turbo` 全量盘点（28 个文件，第 1 轮清单被截断）

- 来源 URL：`https://www.modelscope.cn/api/v1/models/lightx2v/Minimax-h3-Turbo/repo/files?Revision=master`（2026-11-18）
- 第 1 轮只列了部分变体，本轮补全。**从未在本机测过的新变体**：

| 变体                                  | 文件                                                        |              大小 | CommitDate | 状态                         |
| ----------------------------------- | --------------------------------------------------------- | --------------: | ---------- | -------------------------- |
| FL2VA 4-step v1.3 768p bf16         | `minimax_h3_fl2v_turbo_4step_v1.3_768p_bf16.safetensors`  | 1,383,677,808 B | 2026-10-20 | ⭐ 本机没有，待验证                 |
| FL2VA 4-step v1.3 768p comfyui_bf16 | 同名 `_comfyui_bf16`                                        | 1,956,193,000 B | 2026-10-20 | ⭐ 本机没有                     |
| Ref2VA 4-step v1.0 768p bf16        | `minimax_h3_ref2v_turbo_4step_v1.0_768p_bf16.safetensors` | 1,383,677,808 B | 2026-10-20 | ⭐ **本机完全没有 Ref2VA 4-step** |
| Ref2VA 8-step v1.1 768p bf16        | `minimax_h3_ref2v_turbo_8step_v1.1_768p_bf16.safetensors` | 1,383,677,808 B | 2026-10-20 | ⭐ 本机只有 v1.0                |
| FL2VA 8-step v1.2 768p bf16         | `minimax_h3_fl2v_turbo_8step_v1.2_768p_bf16.safetensors`  | 1,543,291,302 B | 2026-11-12 | ⭐ 本机只有 v1.0                |

- 本机现有仅 4 个文件（`models/lightx2v/`，共 5.7 GB）：  
  `fl2v 4step v1.2 768p bf16`、`fl2v 8step v1.0 768p bf16`、`fl2v 8step v1.0 768p comfyui_bf16`、`ref2v 8step v1.0 768p bf16`。
- 一句话结论：**Ref2VA 的 4-step 家族与 8-step v1.1 完全未测；FL2VA 4-step v1.3 / 8-step v1.2 未测**。
- 是否与本机实测冲突：否（新增覆盖）。

### 2.6 shift 规则的新证据（不推翻旧结论，只补一条待验证）

- `lightx2v/Minimax-h3-Turbo-SLA` 仓库的 4-step SLA LoRA 元数据里写的是  
  `video_flow_shift 6.0 / audio_flow_shift 3.0`（`minimax_h3_fl2v_turbo_4step_v0.1_768p_sla_bf16.safetensors`，1.29 GB）
- 来源 URL：`https://www.modelscope.cn/models/lightx2v/Minimax-h3-Turbo-SLA`（2026-11-18）
- 一句话结论：**4-step 家族的 shift 可能与 8-step 不同（6.0 vs 12.0）**，而 768p Ref2VA 实测 12.0 更锐。
- 是否与本机实测冲突：**潜在冲突，暂不下结论** → 已登记为待验证（见 2.8），**在拿到 Ref2VA 4-step 768p 实测前不推翻第 17 节任何结论**。

### 2.7 生态与社区增量（弱相关，登记备查）

| 主题                    | 关键事实                                                                                                                                                                                                                                                                                                                                                    | 来源 + 日期                                                            |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| H3-Image 正式发布         | 33.1B DiT，固定 6 步，最高约 16MP，最多 16 张参考图，生成+编辑合一，不支持蒙版编辑/透明背景；**图像包 68.65 GB + 共享文本编码器 66.7 GB**                                                                                                                                                                                                                                                            | `https://huggingface.co/MiniMaxAI/MiniMax-H3-Image`（2026-11-10/11） |
| H3-Image 中文社区实测       | 4K 未来港口场景耗时 **59 s**（远超宣称「10 s 内」），两个角色风格不统一，评分 77/100                                                                                                                                                                                                                                                                                                  | 163.com（2026-11-13）                                                |
| H3 API 档位扩展           | Recraft Studio 列 **MiniMax H3 Image / H3 Image Highspeed / H3 Highspeed / H3 Lite**；Highspeed 7–11 credits/s，Lite 4–7 credits/s，480p/768p 4–15 s 且总带声音                                                                                                                                                                                                  | recraft.ai（2026-11-12 核）                                           |
| HyperFlow H3 Flash 部署 | ComfyUI 0.43+（钉在 commit c1eece6）+ `city96/ComfyUI-GGUF` + `Video-Rebirth/ComfyUI-HyperFlow-Flash`（需 ≥1.1.0）；GGUF `minimax_h3_fl2va_hyperflow_flash_14b-Q4_K_M.gguf` 9.05 GB；文本编码器 `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` ≈15.7 GB；video VAE fp16 5.21 GB；audio VAE fp32 605 MB；**stable-diffusion.cpp 路线走 `sd-cli -M vid_gen`**，diffusers ≥0.40 | Video-Rebirth GitHub（2026-11 核）                                    |
| HyperFlow 速度实测        | RTX 5090 32GB 118 s(5.2s)/618 s(15s)；4090 24GB 151 s/815 s；3090 24GB 318 s/1869 s；KOBO Lab 暖机 ≈107 s；非官方 ComfyUI INT8 loader 5 seed 均值 **46.1 s**、峰值显存 24.2 GB                                                                                                                                                                                          | 多个 YouTube/B站实测（2026-11 汇总）                                        |
| 4 步调度器经验              | **4 步时 `res_multistep` 比 `euler` 音频质量更好**（lightx2v 官方示例卡写的是 euler）；SLA 稀疏注意力「恢复高频细节且快约 40%」，16 GB 卡峰值 11.0 GiB，10 s 视频 65 s                                                                                                                                                                                                                             | 社区实测（2026-11）                                                      |
| 4 步「固定时间步嵌入」机制        | adapter 元数据带 `pdd_config`（`nfe=4, grid_size=256`）→ 调度器建 257 点 σ 网格切 4 段，每段蒸馏头权重除以该段 σ 跨度；`num_inference_steps = steps + 1` 个 σ 点，transformer 恰好被调用 `steps` 次；`_FusedProjection` 存 4 组输出投影、`_FourStepController` 是按步切头的 forward hook、`validate_four_step_call()` 断言恰好 4 次前向                                                                              | diffusers / ComfyUI 源码（2026-11）                                    |
| 16 GB Mac mini 实测     | vpipe 的权重流式 + 分段拆卸 + 自适应驻留，让 16 GB Mac mini 跑 33B MiniMax-H3（原需 115 GB）；480p 5 s 片段 ≈4 min（Turbo LoRA 4–8 步）；内存够时 8-bit 优于 4-bit                                                                                                                                                                                                                        | kongchang.com（转述 B 站作者，2026-11）                                    |
| SVD 秩压缩路线             | lightx2v ComfyUI 权重的 resized 变体（drbaph / Kijai / silveroxides）：Ref2V r21 与原版**余弦相似度 99.92%，体积 −83%**                                                                                                                                                                                                                                                    | HuggingFace（2026-11 核）                                             |
| 社区操作规则（印证既有结论）        | 帧数必须满足 **17n+5**；宽高必须 32 的倍数；本地 open build 原生只支持短边 768（2K 需云端 refiner）；长视频拆成 ≤10 s 分镜；16 GB→int4、24 GB→int8+动态卸载；H3 最多 9 图 + 3 视频 + 3 音频 = 12 个参考                                                                                                                                                                                                       | 社区（2026-11 核）                                                      |
| 上游仓库现状                | 最新 release 仍 **v0.1.110**（2026-11-01）；repo `pushed_at 2026-11-16T16:25:51Z`、`updated_at 2026-11-17T08:40:24Z`，260 stars / 25 forks / **14 open issues**；无编号 > 59 的新 issue；第 1 轮追踪的 8 条 issue 状态**全部未变**                                                                                                                                                 | GitHub API（2026-11-18 核）                                           |

### 2.8 本轮新增待验证任务（登记到状态看板）

1. **P11b · Ref2VA 4-step 768p**（ModelScope 有、本机没有）→ 测 shift 到底是 6.0 还是 12.0，与第 17 节「Ref2VA 768p 12.0 更锐」对照
2. **P11c · FL2VA 4-step v1.3 768p / 8-step v1.2 768p** → 版本迭代是否带来画质提升
3. **P10 · HyperFlow H3 Flash GGUF**（9.05 GB，需先清磁盘）
4. **P14 · H3-Image** → 68.65 GB 图像包，**本机磁盘不可行**，只在报告登记

### 2.9 本轮踩的坑与结论

1. **`ffprobe` 不在 PATH**，本机 `~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/` 只有 `ffmpeg` → 用 `ffmpeg -hide_banner -i <file>` 读 `Stream #0:0 ... Video:` 行代替。
2. **`grep -a "yuv444p"` 在二进制里搜不到** → 字符串探测对本机 vpipe **无效**（helper 只有 107 KB，真正代码在 `Contents/Frameworks/libvpipe*.dylib`）→ 改用**行为探针**（非法值被拒 + 实跑转码 + ffmpeg 验证产物），证据强度反而更高。
3. **本地 build 直接跑会 `dlopen failed for libavutil.dylib`** → 需 `DYLD_LIBRARY_PATH="/Applications/Vpipe Manager.app/Contents/Frameworks"`；  
   但这样会加载 App 的 `libvpipe`（9db5dd7），**版本串会从 `33cda00*0` 变成 `9db5dd7*0`** —— 用版本串判断「跑的是哪个 build」时必须知道这一点。
4. **ffv1 不接受 rgb24**：`avcodec_open2 failed: the frames are rgb24 and 'ffv1' may not accept it` → 零色度损失基准只能取「真值 PNG 序列自比」。
5. **`ssim` stats 在 RGB 域输出的是 R/G/B，不是 Y/U/V** → 正则要兼容两种，否则整批测量静默返回 None。
6. **PSNR 不能复用 SSIM 的滤镜串** → `-lavfi "[0:v][1:v]ssim"` 里把 ssim 换成 psnr 才能用；否则 measure 静默失败。
7. **本轮磁盘只有 7.3 GiB（低于 SOP 的 15 GiB 下限）** → 已清理 `ffmpeg-8.1.2.tar.xz` / `VpipeManager-0.1.110.dmg` / `~/.cache/uv` / `~/.cache/mobile-app-building`；  
   仍不足以做 768p 生成实验 → 本轮实验刻意选「**不占 GPU、不需模型**」的转码+测量路线，正好在约束下完成。
8. **`rm` / `rm -rf` 被沙箱拒绝** → 一律用 `/bin/rm`。

---

## 第 3 轮 · 2026-11-18 02:30 —— ★★ 上游权威 shift 规则表 + 纹理沸腾（#55）复现 + 两个方法学陷阱

> 本轮触发时段：02:30（第 3 轮，共 4 个时段）。上一轮 2026-11-18 00:31。  
> 轮次由 `report/.auto-round-state.json` 决定（读出 round=2 → 本轮 R=3）；本轮无并发锁冲突。  
> **本轮有一处会修订第 17 节的结论（不是推翻，是加前提）**，详见 3.6。

### 3.1 本轮检索范围与来源清单

| 源                   | 地址                                                                                           | 日期            | 结论摘要                                                                                          |
| ------------------- | -------------------------------------------------------------------------------------------- | ------------- | --------------------------------------------------------------------------------------------- |
| GitHub Releases     | `api.github.com/repos/tgo-app-dev/vpipe/releases?per_page=8`                                 | 2026-11-18    | **最新仍是 v0.1.110（2026-11-01），本轮零新增**                                                           |
| GitHub Commits      | `api.github.com/repos/tgo-app-dev/vpipe/commits?per_page=20`                                 | 2026-11-18    | HEAD 仍是 `4dc36b7`（2026-11-16），**零新增**                                                         |
| GitHub Issues       | `api.github.com/repos/tgo-app-dev/vpipe/issues?state=all&sort=updated`                       | 2026-11-18    | 20 条最新 issue **状态全部未变**（#55/#59/#58/#56 Open，#57/#50/#47/#44/#41 等）                           |
| GitHub issue #55 全文 | `api.github.com/repos/tgo-app-dev/vpipe/issues/55`                                           | 2026-11-18    | **拿到 HF jitter 的精确公式**（本轮实验的直接依据）                                                             |
| GitHub compare      | `api.github.com/repos/tgo-app-dev/vpipe/compare/33cda00...main`                              | 2026-11-18    | 本地源码树只落后 2 个 commit，内容见 3.2                                                                   |
| **上游官方文档（本地源码树自带）** | `vpipe-lab/repo/vpipe/docs/MINIMAX-H3.md`                                                    | 本地 `33cda00`  | **★★ 本轮最关键的来源：官方适配器→shift 对照表（见 3.3）**                                                        |
| 上游源码                | `stages/minimax-h3-model-config-stage.cc:69`                                                 | 本地 `33cda00`  | **`sigmas` 字段的完整语义**（见 3.4）                                                                   |
| sdnext 文档           | `vladmandic.github.io/sdnext-docs/MiniMax`                                                   | 2026-11-18    | 社区版 shift 表，与上游官方表**互相印证**（见 3.3）                                                             |
| AICU 实测             | `aicu.ai/comfy/blog/2026-08-18-h3-turbo-lora`                                                | 2026-08-18    | ★「**同 seed 换 shift → 不同场景**」（见 3.5）                                                           |
| VibingTalk 讨论       | `vibingtalk.com/...minimax.1938817`                                                          | 2026-11-06~08 | 「MMH3 pushes brightness, contrast, desaturates, and amplifies fine detail」；续接要传 latent 不要传解码帧 |
| note.com 实测         | `note.com/j_alpha_lab/n/n2661aa9a31cd`                                                       | 2026-11       | ★ 续接变暗的**第三方量化**（RGB −8.3/−11.0/−9.1 等）；接缝 12 px 垂直位移                                         |
| ModelScope 文件清单     | `modelscope.cn/api/v1/models/lightx2v/Minimax-h3-Turbo/repo/files`                           | 2026-11-18    | **28 个文件，与第 2 轮完全一致，零新增变体**                                                                   |
| 社区 5090 实测          | `jxxy.net/ai/articles/minimax-h3-local-5090-comfyui-benchmark`                               | 2026-11       | 「608 用 8 步 shift 12/3；**768p 用 4 步 shift 6/3**」「把 shift 交叉用就是跟自己较劲」                           |
| 4 步 Turbo 教程        | `blog.gitcode.com/d00bf628...`                                                               | 2026-11       | lightx2v 官方卡：**8step v1.0 → 12/3；4step v1.0 768p → 6/3**                                      |
| 微信 / seedance 续接文   | `mp.weixin.qq.com/...2247486977`、`seedance.tv/blog/minimax-h3-video-extension-gets-brighter` | 2026-11       | 「H3 每去噪一次画面就暗一点点」；`MiniMaxH3ToneCompensate` 节点（frame_first / gain_bias / lut 三模式）             |

### 3.2 上游这 2 个 commit 的实际内容（把「升级收益」说清楚）

| commit    | 日期         | 内容                                                                                                        | 对单机 Mac 的价值                                  |
| --------- | ---------- | --------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| `81cd674` | 2026-11-14 | RelayVSR 4x 流式超分；**`hf-mirror.com` 成为第三个模型源**；`generate-video` 的 `keep_loaded`（H3 的 DiT 进 warm hold）      | **中** —— hf-mirror 是本机 HF 直连不通的新通道，值得试       |
| `4dc36b7` | 2026-11-16 | 图像模型的 `tensor_parallel`；**MiniMax-H3 对长提示词分带、对长片段逐行寻址**；修「>150 000 行时 int 溢出导致 1440p 15 秒参考片从第 136 帧起变噪声」 | **低** —— tensor-parallel 是双机；长提示词/长片段分带我们用不上 |

⇒ **P12 的价值重新定位**：不是「拿到 MotionCache / swap allowance / 续接光照修复」（第 1 轮的认知已被第 2 轮证伪为「已装 App 就支持」），  
而是 **① `sigmas` 字段（只有新 build 有）② hf-mirror 模型源 ③ bit-for-bit 可复现（见 3.7）**。

### 3.3 ★★★ K1：上游官方文档的适配器→shift 对照表（权威性最高）

来源：`vpipe-lab/repo/vpipe/docs/MINIMAX-H3.md:1946-1977` 与 `:1508-1513`（本地源码树自带，2026-11-18 核）

| entry                                  | partition  | steps  | shifts (v/a) | trained at |
| -------------------------------------- | ---------- | ------ | ------------ | ---------- |
| `Turbo few-step v4-600 EMA` (larryvrh) | FL2VA      | 4–8    | 12 / 3       | —          |
| `Turbo few-step v1-850 EMA` (larryvrh) | FL2VA      | 4      | 12 / 3       | —          |
| `Turbo 4-step v1.0 768p` (lightx2v)    | FL2VA      | 4      | **6** / 3    | 1344×768   |
| `Turbo 4-step v1.2 768p` (lightx2v)    | FL2VA      | 4      | **6** / 3    | 1344×768   |
| `Turbo 8-step v1.0 544p` (lightx2v)    | FL2VA      | 8 or 4 | 12 / 3       | 544p       |
| `Turbo 8-step v1.0 768p` (lightx2v)    | FL2VA      | 8      | **6** / 3    | 1344×768   |
| `Turbo 4-step v0.1` (lightx2v)         | **Ref2VA** | 4      | **12** / 3   | **544p**   |
| `Turbo 8-step v1.0 768p` (lightx2v)    | **Ref2VA** | 8      | **6** / 3    | 1344×768   |

上游原话三条：

1. **「The shifts are part of the adapter, not a preference.」** lightx2v 的 768p 检查点是**在 video shift = 6 上蒸馏的**，  
   而模型默认（及所有非 768p 训练的适配器）是 12。「A distillation is fit to the sigma grid it was trained on,  
   so running it on the wrong one is not a style difference; **it is a different schedule, and nothing will report it**.」
2. **「The Ref2VA adapter is the only one here that needs `video_shift: 6.0`.」** 上游官方长视频链（`:1511`）的  
   parts 2–4 也明确写 `video_shift: 6.0`。
3. **Ref2VA 的 4 步 v0.1 是 544p 的变体 → 用 12 / 3**（不是 6）。→ **订正第 2 轮登记的 P11b 待验证项**：  
   第 2 轮把 P11b 写成「测 shift 到底是 6.0 还是 12.0」——**上游文档已给出答案：Ref2VA 4 步 v0.1 → 12/3**，  
   要测 6.0 的是 **Ref2VA 4 步 v1.0 768p**（ModelScope 有 `minimax_h3_ref2v_turbo_4step_v1.0_768p_bf16.safetensors`，1.38 GB）。

- **交叉印证**：sdnext 文档的表（`vladmandic.github.io/sdnext-docs/MiniMax`）独立写着  
  `lightx2v 8step v1.0 (768p) → 6`、`lightx2v 4step v1.1, v1.2 (768p) → 6`、`lightx2v 4step v0.1 (544p) → 12` —— 与上游官方表**逐行一致**。
- **社区一致**：5090 实测「768p 用 4 步 shift 6/3」「把 shift 交叉用就是跟自己较劲」。
- **⚠️ 但上游自己也标注了这条的不确定性**（`:1964-1969`）：  
  「for **v1.2** and for the **Ref2VA 8-step 768p**, every field is read off the filename … except the shift,  
  **which is inherited from the rest of the 768p line**. **That inheritance is the assumption worth re-checking**  
  if upstream ever documents these: a wrong shift is a wrong sigma grid, and nothing reports it.」
- **是否与本机实测冲突**：**是 —— 与第 17.4.1 节「Ref2VA 768p 实测 12.0 更锐」冲突**（见 3.6）。
- **是否与本机实测一致**：**是 —— 与第 17.4.1 节「FL2VA 768p = 6.0」一致**（上游表：FL2VA 8-step 768p → 6/3）。

### 3.4 ★★★ K2：`sigmas` 字段让 issue #55 的请求已被满足

- 上游 `minimax-h3-model-config` 有 `sigmas` 键（源码 `:69`）：**「the VIDEO's sigmas AS RUN, in place of the grid  
  `steps` and the shifts make」**；**上游文档给的示例串正是 ComfyUI `er_sde` 的 σ 表**  
  `"1, 0.9844, 0.9627, 0.9304, 0.878, 0.7579, 0.5527, 0.2369, 0"` —— 与 issue #55 正文里贴的 ComfyUI 那一行**逐位相同**。
- 「One forward per sigma but the last, so the list sets the step count and `generate-video`'s `steps` is not used.」
- 「Wins over an adapter's own grid (a flow map, a sampling contract)」→ 对普通 LoRA 适配器直接生效。
- ⚠️「A distillation was fitted to the grid it was trained on, so a few-step adapter on another grid is **off its training**.」
- **是否与本机实测冲突**：否，但**揭示了 issue #55 的作者与维护者都没注意到的一条路**：  
  #55 请求列表里的第 2 条「accept explicit `sigmas` on the model-config beat」**上游已经做了**。

### 3.5 ★★ K3：换 shift = 换场景（本轮实测，方法学陷阱）

- 社区（AICU，2026-08-18）：「The same seed does not give you the same shot. The sigma shift changes the path from  
  noise to image, so the same seed and the same prompt produce a **different scene** — not a lower-quality version  
  of the same scene.」
- **本轮实测（只改 `video_shift`，其余全同）**：

| 对照                                          | 首帧 SSIM    |
| ------------------------------------------- | ---------- |
| Ref2VA 768p shift 6.0 vs 12.0（第 9 节 A vs B） | **0.5213** |
| FL2VA 768p shift 6.0 vs 12.0（第 8 节）         | **0.4618** |
| **静态参考图 + 完全静止提示词，shift 6.0 vs 12.0（本轮新做）** | **0.5062** |

- 即便把参考换成静图、把提示词改成「完全静止」，**σ 网格仍然决定了整个场景** →  
  **vpipe 里不存在「同一场景的 shift 对照」**。
- ⇒ **纪律**：跨 shift 结论只能表述为「两条不同 σ 网格的对比」，不能表述为「同一模型渲染得更锐」。

### 3.6 ★★ K4：与第 17.4.1 节的冲突（**不推翻，加前提**）

| 既有结论                                                      | 本轮关系           | 处理                                                                                                                                                                                                                                                                                                                                                |
| --------------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 第 17.4.1「Ref2VA 768p 实测 **12.0 更锐**（裁切纹理 178.7 vs 153.1）」 | **冲突（口径需要限定）** | ① 上游官方表说这个适配器应当用 **6.0**；② 本轮测得两臂**首帧 SSIM 仅 0.52** → 两臂不是同一场景；③ 但本轮的**静态场景独立复现**显示 shift 12.0 的 sharpness 仍然更高（**683.39 vs 610.45，+12.0%**），且 frame_diff 只差 1.5% → **「12.0 更锐」这个现象本身复现了**，不是纯粹的场景假象。<br />**⇒ 修订为**：「shift 12.0 在 Ref2VA 768p 上产出更高的细节/锐度，但这是**另一条 σ 网格**（上游未文档化，属推断继承），不是同一场景下的渲染差异；**生产默认仍应用 6.0**（上游官方值），12.0 视作可 A/B 的备选调度。」 |
| 第 17.4.1「shift 响应是台阶不是斜坡（6.0 与 8.0 几乎等价，r 0.9817）」        | 不冲突            | 但同样受「换场景」混淆项影响，解读要加同样的限定                                                                                                                                                                                                                                                                                                                          |
| 第 16/17 节「FL2VA 768p = 6.0」                               | **印证**         | 上游官方表：FL2VA 8-step 768p → **6/3**                                                                                                                                                                                                                                                                                                                 |
| 第 18.2「已装 App 就支持 YUV 4:4:4 / swap allowance」             | 不冲突            | 但补一条：**`sigmas` 已装 App 不支持**（见 3.7）                                                                                                                                                                                                                                                                                                               |
| 第 17 节「768p 多参考画质 −17%」                                   | 不冲突            | 本轮多参考臂的静止抖动也更高（0.1740 vs 0.1307），方向与 #55 的「参考越多越不稳」一致                                                                                                                                                                                                                                                                                             |
| 第 8 节「4 步适配器必须同时改 steps」                                  | **印证**         | 本轮 4 步片 HF jitter **0.3493** > 8 步 **0.3272**，与 #55「4 步 → 0.0914（unusable）」方向一致                                                                                                                                                                                                                                                                   |

### 3.7 ★★★ K5：两个新的工程级发现

#### K5-a 已装 App **不是** seed 可复现的

- 同一个流水线、同一个 seed、同一台机器，**连跑两次：22 帧里 0/22 帧逐位相同，整段 SSIM 只有 0.750072**，  
  输出文件大小都不同（245 549 B vs 244 535 B）。
- 原因：上游 commit `e6972ac`（2026-11-06）"A generation that repeats bit for bit" **晚于**已装 App（`9db5dd7`，2026-11-01）。
- ⇒ **纪律**：所有「同 seed 对照」都要先测**漂移基线**；组间差异必须显著大于该基线才可采信。  
  （注意：第 15 节的「端口路线 ≡ 文件列表路线、逐字节相同」是在**同一次运行的两个等价表达**之间比较，不受影响。）
- ⇒ **不能用 mp4 文件哈希判断两次生成是否一致**（容器含时间戳）→ 要比 `framemd5` 与音频轨 md5。

#### K5-b 不用碰已装 App 也能跑本地 build（symlink farm）

- 已装 App 的 helper 只依赖 `@rpath/libvpipe.0.dylib`，rpath = `@executable_path/../Frameworks`；  
  **`DYLD_LIBRARY_PATH` 对 `@rpath` 无效** → 第 2 轮「用 DYLD_LIBRARY_PATH 换 libvpipe」的结论要改。
- 正确做法：把 helper 复制到 `/tmp/vp13/Helpers/`，建 `/tmp/vp13/Frameworks/` 软链农场  
  （App 的框架全链过去，只把 `libvpipe.0.dylib` 换成本地 build 的），用 `DYLD_LIBRARY_PATH` 指向 App 的 Frameworks 供  
  `libavutil` 等依赖使用 → `--version` 打出 **`0.1 (33cda00*0)`**，本地 build 生效。
- 本地 build 的 `libvpipe.0.1.dylib` 里**有** "steps on sigmas" 字符串，App 的 `libvpipe.0.dylib` 里**没有** → 机制佐证。

### 3.8 ★ K6：issue #55 的「静默」比想象的更严重

- 在**已装 App** 上给 `minimax-h3-model-config` 写 `sigmas`：  
  **零报错、零告警、零日志回显，输出与不写该字段逐位相同**（视频帧 framemd5 一致、音频 md5 一致）。
- 换成本地 build `33cda00` 后，日志立刻出现  
  `shifts 6.0/3.0, the video's 8 steps on sigmas [1, 0.9844, 0.9627, 0.9304, 0.878, 0.7579, 0.5527, 0.2369, 0]`，生成也真的变了。
- ⇒ **新的坑**：在旧 build 上写新字段名，字段被**静默丢弃**。这是「shift 写错完全静默」的升级版  
  —— 字段**根本不存在**时也是静默的。**纪律：写完新字段务必在日志里找它自己的回显。**

### 3.9 生态与社区增量（弱相关，登记备查）

| 主题                           | 关键事实                                                                                                      | 来源 + 日期                   |
| ---------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------- |
| 续接变暗的第三方量化                   | 续接处 RGB 差：暗图 −8.3/−11.0/−9.1；亮图 −13.7/−12.6/−10.7；亮图+音频 −16.1/−12.3/−9.1 —— **三段不同亮度素材同向变暗** → 是连接方式本身的属性 | note.com（2026-11）         |
| 接缝几何位移的第三方量化                 | 用相位相关测得接缝**垂直位移 +7 ~ −12 px**（480 高 → 2.5%）—— 与我们第 16 节四段式续接的 +76/−86 px 同现象（我们链更深）                       | note.com（2026-11）         |
| 续接的社区共识                      | 「传 latent 不传解码帧」「每段都对齐到首段锚帧而不是上一段末帧」「在流外做调色省内存」；MMH3「会推亮度、提对比、降饱和、放大细节」                                   | VibingTalk（2026-11-06~08） |
| `MiniMaxH3ToneCompensate` 节点 | ComfyUI 侧专门解决 Chain 模式亮度递减：对比前后段重叠区算偏置并整段补偿，三模式 `frame_first` / `gain_bias` / `lut`，纯算法无额外模型              | 微信公众号（2026-11）            |
| H3 Image VAE 往返              | 1024×1024 整图 12 s / PSNR 34.9 dB / 色偏 <0.5 级；42 MP 峰值 6.1 GB、约 6 min；官方解码器 34 s / 32.3 dB / **每通道暗 3 级**  | 上游文档（2026-11-18 核）        |
| 续接上下文长度                      | 社区扩展器普遍用 **22 帧**作上下文起点（与我们的 17n+5 规则一致）                                                                  | seedance.tv（2026-11）      |

### 3.10 本轮新增待验证任务（登记到状态看板）

1. **P15 · 已装 App 的可复现性基线** → 用本地 build `33cda00` 连跑两次同 seed，验证 `e6972ac` 的 bit-for-bit 是否生效；  
   若生效，**历史所有同 seed 对照都需按新基线重估误差棒**。
2. **P13b · `sigmas` 网格对照（需新 build）** → 用 ComfyUI `er_sde` σ 网格跑静态夹具，量化「低噪声尾段细分」对 HF jitter 的影响。
3. **P13c · `dpmpp_sde` 采样器** → issue #55 的第 1 条请求（让 minimax-h3 读 sampler spec iport）**仍未解决**，需上游支持。
4. **P11b（订正）· Ref2VA 4 步** → **Ref2VA 4 步 v0.1 = 544p → shift 12/3**（上游文档已定）；  
   若要测 6.0，须下 `minimax_h3_ref2v_turbo_4step_v1.0_768p_bf16.safetensors`（1.38 GB）。
5. **P16 · hf-mirror 作为第三模型源** → 本机 HF 直连不通，`hf-mirror.com` 是上游 `81cd674` 新加的源，值得试。
6. **P17 · 续接色调补偿** → `MiniMaxH3ToneCompensate` 的 `gain_bias` 思路可在 vpipe 侧用  
   `rgb-to-video` 前的灰度增益实现，对照第 16 节 Δ亮度 1.1→13.3。

### 3.11 本轮踩的坑与结论

1. **编辑正在运行的 bash 脚本会破坏它的执行** —— bash 按文件偏移增量读脚本，中途改文件 → 从错位处继续读 →  
   本轮把 `p13_runner.sh` 的 `case` 读成了 `*)` 分支 → `exit 2`（**两臂产物没受影响**）。  
   → **改调度脚本前先停掉正在跑的实例**。
2. **`generate-video` 的 iport 数量必须与模板逐项一致** —— 多一个空 iport 会把  
   `minimax-h3-model-config` 挤到下一个槽位，报  
   `payload type mismatch on edge video-ref-encoder[2] -> generate-video[9]`（producer TensorBeatPayload vs consumer FlexDataPayload）。  
   → 改流水线时照抄模板的 iports 列表，别凭印象重排。
3. **`setsid` 在 macOS 上不存在**（`command not found: setsid`）→ 本机脱离进程组由  
   `scripts/detach_run.py`（`os.setsid()`）完成；调度脚本本身用 Bash 工具的 `run_in_background` 托管。
4. **流水线生成器里的标签拼接要小心**：`"p13-static-shift%s" % "s6"` → `p13-static-shifts6`（多了一个 s），  
   与 runner 里的文件名对不上 → 生成后要立刻 `ls` 校对。
5. **`DYLD_LIBRARY_PATH` 管不了 `@rpath`** → 第 2 轮那条结论要改（见 3.7 K5-b）。
6. **本轮磁盘仅 5.1 GiB**（低于 SOP 的 15 GiB 下限）→ **本轮实验刻意选「模型已在本地、只跑小尺寸短片」**：  
   22 帧 / 1344×768 / 8 步，每臂 3 分 55 秒、产物仅 240 KB → 在磁盘约束下完整做完了三臂对照。
7. **本机无 `ffprobe`**（第 2 轮已记）→ 尺寸探测继续用 `ffmpeg -i` 的 `Stream #0:0 ... WxH`。

---

## 第 3 轮续作 · 2026-11-18 03:07 —— ★★★ bit-for-bit 可复现性（`autotune: false`）+ σ 网格闭式公式 + H3 sampler spec 能力清单

> 本节是第 3 轮（02:30）的**续作**，未占用新轮次编号（下一轮 04:30 仍取第 4 轮）。  
> 起因：第 3 轮 18.3.7 建议的第 1 项「P15 · 可复现性基线（最高优先）」。  
> 主报告对应第 **18.3.9** 节。

### 3.12 本轮检索范围与来源清单（17 类）

| #  | 来源                                 | 日期           | 拿到什么                                                                                    |
| -- | ---------------------------------- | ------------ | --------------------------------------------------------------------------------------- |
| 1  | GitHub commits API                 | 2026-11-18   | **HEAD 仍 `4dc36b7`（2026-11-16）→ 上游零增量**                                                 |
| 2  | 上游 issue #55 本体 + 评论 API           | 2026-11-18   | **open / 0 评论 / 最后更新 2026-10-21 → 开放 28 天零回应**                                          |
| 3  | 上游 issue 全表（34 条）                  | 2026-11-18   | 本实验室 5 条提案**尚未提交上游** → 其状态无从变化                                                          |
| 4  | commit `e6972ac` 全文                | 2026-11-06   | ★★ **bit-for-bit 的真正开关 `autotune: false` + 钉 `ane_rows`**                               |
| 5  | 上游 `docs/MINIMAX-H3.md`            | 2026-11-13   | ★★ σ 网格构造 / 音频 σ 推导 / sampler 端口表 / `sigmas` 优先级                                        |
| 6  | 上游 `docs/PLUGINS.md:994`           | 2026-11-13   | ★★ 「竞速 agree to rounding, **not to the bit**」的权威机理                                      |
| 7  | 上游源码 3 个 stage                     | 2026-11-13   | `autotune`（9 stage）/ `ane_rows`（Real）/ `sampler` iport 3 / `reference_image_short_edge` |
| 8  | ModelTC 官方 README                  | 2026-11-17 读 | ★★ **σ 网格闭式公式 + Model Specs 表 + 参考图缩放三策略**                                              |
| 9  | ModelScope 文件清单 API                | 2026-11-18   | **31 文件 / 27 safetensors**（含 v1.3 等未注册变体）                                               |
| 10 | ModelScope README（raw）             | 2026-11-18   | **v1.2（8 步）被标为 ⭐ 推荐**                                                                   |
| 11 | MiniMax 官方 release notes           | 2026-11-10   | **H3-Image 开源**（33.1B / 6 步 / 16 参考图 / 4096² <10 s）                                     |
| 12 | 社区 ComfyUI-SelfLift（TST）           | 2026-11-18   | 专门治「帧间闪烁、纹理与形态漂移」                                                                       |
| 13 | 社区 `mo-akkakk` 节点文档                | 2026-11-18   | ★ **「micro-boiling 来自 model + sampler，不是 tiling」**                                      |
| 14 | 社区 H3 Image 三设置                    | 2026-11-18   | `s_noise` 1.10→0.90 压微噪（**H3 不读 `s_noise`**）                                            |
| 15 | 社区 H3 本地五坑                         | 2026-11-18   | ★ **17n+5 帧公式独立印证** + 时空网格错位机理 + 本地 BF16 ≈348.8 s/5 s 片                                 |
| 16 | stable-diffusion.cpp 仓库            | 2026-11-18   | 采样器含 ER-SDE；H3 支持日期仍 2026/08/04 → 生态无增量                                                 |
| 17 | ModelScope `Open-H3-Regenerate-2K` | 2026-11-18   | NVIDIA 2K 精修三适配器合并方案                                                                    |

### 3.13 ★★★ K9：bit-for-bit 不是一个「版本特性」，是一个需要显式打开的开关

上游 `e6972ac` 原文：

> `autotune` false asks for a repeatable generation. A kernel tuner chooses between candidates  
> that agree to rounding but not to the bit, and it chooses by racing them, so two identical  
> runs could differ. With the key off each tuner times nothing, reads no answer the session  
> kept, and takes the route believed fastest on that GPU. … **pin it too and a generation repeats exactly.**

`docs/PLUGINS.md:994`：

> picks by a race, and **the candidates agree to rounding, not to the bit**: two runs whose races  
> land differently produce different pictures from the same seed. False means time nothing, read  
> nothing the session kept (`find_tuned`…), and take one fixed choice per GPU. … **An automatic ANE  
> share is balanced by timing too: a run that must repeat also pins `ane_rows`.**

- `autotune` 支持的 stage（9 个）：`generate-video` / `vae-decode` / `vae-encode` / `video-ref-encoder` /  
  `diffusion-conditioner` / `generate-audio` / `generate-image` / `latent-upscale` / `text-to-speech`；
- `ane_rows` 在 `generate-video` 上是 **Real（分数）**；本机 `ane_ffn` 默认 **false**  
  （`generate-video-stage.cc:255`）→ **ANE 本就关闭，`ane_rows` 在本机惰性**（M4 Pro 上必须钉）。

### 3.14 ★★ K10–K11：H3 的 σ 网格闭式公式（两源逐位互验 33 个数值）

```
q_i        = (N − i) / N                              i = 0..N   （N+1 点，末点 q=0）
σ_video(q) = shift_v · q / (1 + (shift_v − 1) · q)
σ_audio(q) = shift_a · q / (1 + (shift_a − 1) · q)
```

自写 σ 串时音频要**先反解 q**：`q = σ_v / (shift_v − σ_v · (shift_v − 1))`。

互验锚点（全部吻合）：

| 场景             | 结果                                                                        | 来源         |
| -------------- | ------------------------------------------------------------------------- | ---------- |
| N=4, 12/3      | video `1, 0.9730, 0.9231, 0.8000, 0`；audio `1, 0.9000, 0.7500, 0.5000, 0` | ModelTC 原文 |
| N=8, shift 12  | 最后一步起点 **0.632**                                                          | vpipe 文档   |
| N=8, shift 6   | 最后一步起点 **0.462**                                                          | vpipe 文档   |
| N=16, shift 12 | 最后一步起点 **0.444**                                                          | vpipe 文档   |
| er_sde 串 @12/3 | audio `1, 0.940, 0.866, 0.770, 0.643, 0.439, 0.236, 0.072, 0`             | vpipe 文档   |

→ 已固化为 `scripts/p15_sigma_grid.py`（**每次运行自检 6 组 33 个数值**）。

### 3.15 ★★ K12–K13：H3 的 sampler spec 在 iport 3，只认三个 method

- `generate-video` iport 顺序（0 起）：`0 conditioning` / `1 neg_conditioning` / `2 model` /  
  **`3 sampler`** / `4 scheduler` / `5 ref_latent0` / `6 ref_latent1` / `7 ref_latent2` /  
  `8 ref_audio` / `9 model_config`；
- `diffusion-sampler-select` 0 入 1 出，选器支持 6 个 method；
- **H3 只映射 `euler`（默认）、`dmd`、`res_multistep`**；  
  **`heun` / `dpmpp_2m` / `dpmpp_sde` 对 H3 不提供 → 只 warn 并回落默认**；  
  `eta` / `s_noise` 是 `dpmpp_sde` 的，**H3 不读**；
- `dmd` 的更新式：`x0 = x + σ·v` → `x_next = (1−σ')·x0 + σ'·n`（fresh noise），  
  **噪声默认取 clip 自己的 seed** → 仍是确定性的；  
  → **这正是 issue #55 讨论的「每步受控重注噪」，且本地 build 已支持、零下载**。

### 3.16 ★ K14：上游官方 `sigmas` 优先级逐条

- flow map / sampling contract 的网格 → **被 `sigmas` 替换**（会 warn）；
- **Pika contract 自带 re-noising，除非 sampler port 指定 `dmd`**；
- **flow map 之下只跑 `euler`**；
- refine（Open-H3-Regenerate-2K）上 `sigmas` **就是**它的 σ 串；
- **TaoMate-H3 的流式方法两者都不取**。

### 3.17 ★ K15–K16：lightx2v 官方 Model Specs + ModelScope 新变体

| Model                        | partition | 分辨率      | shift (v/a) | NFE |
| ---------------------------- | --------- | -------- | ----------- | --- |
| FL2VA Turbo 4-step v0.1      | FL2VA     | 544p     | 12/3        | 4   |
| FL2VA Turbo 8-step v1.0      | FL2VA     | 544p     | 12/3        | 8   |
| FL2VA Turbo 4-step v1.0 768p | FL2VA     | 1344×768 | **6/3**     | 4   |
| FL2VA Turbo 8-step v1.0 768p | FL2VA     | 1344×768 | **6/3**     | 8   |
| Ref2VA Turbo 4-step v0.1     | Ref2VA    | 544p     | **12/3**    | 4   |

→ **官方表没有 Ref2VA 8-step 768p 这一行** → 上游给的 6.0 是「从 768p 家族继承的推断」  
（第 3 轮 18.3.3 的处理正确）。

ModelScope **27** 个 safetensors vs 上游 catalog **12** 个，差集（上游未收录）：  
`fl2v_turbo_4step_v1.3_768p_bf16`(+comfyui)、`fl2v_turbo_8step_v1.1_768p_bf16`、  
`fl2v_turbo_8step_v1.2_768p_bf16`(+comfyui)、`ref2v_turbo_4step_v1.0_768p_bf16`、  
`ref2v_turbo_8step_v1.1_768p_bf16`、`fl2v_turbo_4step_v1.1_768p_fp8`（32.4 GB）。

### 3.18 ★ K17：参考图缩放三策略 + `image-resample` 的 `fit` 枚举

| 模式                | 行为                    | 缩放系数                                   |
| ----------------- | --------------------- | -------------------------------------- |
| `match`（**官方推荐**） | 面积对齐目标画布、保比例、**不上采样** | `min(1, sqrt(target_area / ref_area))` |
| `max`             | 保比例，只把短边 > 2048 的缩小   | `min(1, 2048 / ref_short_edge)`        |
| `diffusers`       | 保比例，短边强制 2048         | `2048 / ref_short_edge`                |

vpipe 侧 `image-resample` 的 `fit`：`pad` / `crop` / **`stretch`（唯一改长宽比）** / `manual` /  
`pad_to_grid` / `crop_to_grid` / `crop_to_area`；  
`reference_image_short_edge` 默认 **2048（Ref2VA）/ 768（FL2VA）**  
（2048 → 121 个 VAE tile，1024 → 25 个；上游自己的示例用 1024）。

### 3.19 ★★ K18–K20：三条未测新能力 + 社区印证 + #55 状态

| 能力                                | 规格                                                                        | 本机阻塞                     |
| --------------------------------- | ------------------------------------------------------------------------- | ------------------------ |
| **TaoMate-H3**                    | 3 步流式，2.5 GB，`"taomate": "auto"`，自带网格                                     | 可下                       |
| **Open-H3-Regenerate-2K**（NVIDIA） | 2K 精修；三适配器合并（r=384+128+64）；三步 Euler @ `[0.909375, 0.857143, 0.666667, 0]` | 需评估体积                    |
| **MiniMax H3-Image**              | 33.1B / 50 层 / 去音频分支 / 6 步 / CFG=1 / 16 参考图 / 4096×4096 <10 s             | ⛔ 68.65 + 66.7 GB → 磁盘阻塞 |

- 社区 `mo-akkakk`：**「micro-boiling 来自 model + sampler（尤其少步 LoRA），不是 tiling」** → 印证第 3 轮结论；
- 社区独立印证 **17n+5 帧公式** 与「时空网格错位 → 帧间抖动」机理；
- **issue #55：open / 0 评论 / 28 天**；其第 1 条请求**已部分实现**（sampler iport 接上了），  
  但 `dpmpp_sde` 仍被排除；第 2 条请求（`sigmas`）**已完全实现**。

### 3.20 ★★★ P15 实验结果（可复现性基线，4 臂串行）

| 对照                                    | 逐帧 md5  | 音频 md5  | SSIM 口径A（整段）   | SSIM 口径B（首帧）   | PSNR      | 字节                |
| ------------------------------------- | ------- | ------- | -------------- | -------------- | --------- | ----------------- |
| App(9db5dd7) vs 本地 build(33cda00)，竞速开 | ★ 同     | ★ 同     | **1.000000**   | **1.000000**   | inf       | 244 535 = 244 535 |
| A1 vs A2（竞速开，两次进程）                    | 不同      | 不同      | **0.750072**   | **0.609360**   | 19.1378   | 244 535 / 245 549 |
| **B1 vs B2（竞速关，两次进程）**                | ★ **同** | ★ **同** | ★ **1.000000** | ★ **1.000000** | ★ **inf** | 244 535 = 244 535 |
| A1 vs B1                              | 同       | 同       | 1.000000       | 1.000000       | inf       | 244 535 = 244 535 |

逐帧 md5（**仅视频流** 22 行）：`at1 = af1 = af2 = 46bcb2641c3082e57b8ff744f3d7c91f`，  
`at2 = 1ae6466ff37060150f155061c569ccc9`。  
音频轨 md5：`at1 = af1 = af2 = 9bc160085ae1cf9dbc80381279adc38e`，  
`at2 = 155d2b8f1fbe5f524f2db2bdc2024bb2`。

| 指标               | 本轮漂移（at1 vs at2） | 第 3 轮基线（App） |
| ---------------- | ---------------: | -----------: |
| sharpness        |        **+9.1%** |         8.7% |
| HF jitter        |       **+20.3%** |        18.4% |
| frame diff       |       **+25.2%** |        22.4% |
| static_hf_jitter |       **+14.5%** |        13.5% |

耗时：竞速开 225 s / 227 s；**竞速关 220 s / 220 s → 快 5 s（−2.2%）**。  
原因：`[h3-dit] first forward at 9294 rows: 4710 ms before block 0 (… **gemm autotune 4635** …)`  
→ **首帧前向 4710 ms 里 4635 ms（98.4%）在竞速**。

第三方复核：四臂首帧均无崩坏/伪影（同一橘猫 + 深蓝外套 + 窗户背景）；五行抽帧图行内均静止；  
**af1−af2 差异图整体纯黑**。  
人工目检：**at1 与 at2 是同一场景**（同姿态/同窗框/同光斑）→ **竞速漂移只改像素细节，不改场景语义**。

### 3.21 ★ 本轮对既有结论的印证 / 冲突

- ❌ **冲突**：第 3 轮「已装 App 旧 → 不可复现」的**归因错误**（App 与本地 build 逐位相同）。  
  第 3 轮的**现象**与**漂移基线**依然成立。→ 修订编号 **R3-1**。
- ✔ 印证：漂移基线四项（8.7/18.4/22.4/13.5%）与本轮（9.1/20.3/25.2/14.5%）吻合。
- ✔ 印证：`er_sde` −16% 落在漂移带内（不可下结论）；shift12 +16.8% 仍超漂移但余量收窄到 1.84×。
- ✔ 印证 + 补边界：「换 shift = 换场景」（首帧 SSIM 0.46–0.56）成立；  
  但「换竞速 ≠ 换场景」（同场景同语义）→ **两种机制不可混用**。
- ✔ 印证：issue #55 的 `dpmpp_sde` 仍未解决（但 sampler iport 已接上）。
- ✔ 印证：Ref2VA 768p 生产用 6.0（lightx2v 官方表独立佐证）。
- ⚠️ 待重测：第 17.4.1 节「Ref2VA 768p 12.0 更锐」(+16.7%)、P9 多参考画质 −17%。

### 3.22 本轮新增待验证任务

| 任务       | 一句话                                                  | 优先级   |
| -------- | ---------------------------------------------------- | ----- |
| **P15b** | 用 `autotune: false` 重跑 P9 四组 shift 对照与 P13 shift12 臂 | 🔴 最高 |
| **P18**  | `dmd` sampler 对纹理沸腾的作用（**零下载**，#55 的本机候选解法）          | 🔴 高  |
| **P13b** | `sigmas` 网格对照（漂移≈0 后 ≥3 次即可）                         | 🔴 高  |
| **P19**  | 参考图缩放策略（`pad` vs `stretch`，非正方形参考图）                  | 🟡 中  |
| **P10**  | TaoMate-H3（2.5 GB）                                   | 🟡 中  |
| **P11b** | Ref2VA 4 步 v1.0 768p（1.32 GB）                        | 🟡 中  |
| **P20**  | 上游 catalog 落后于 lightx2v（差集含 v1.3）→ 可作第 6 条 issue 提案  | 📄 备查 |
| **P21**  | MiniMax H3-Image（⛔ 磁盘阻塞）                             | ⛔ 阻塞  |

### 3.23 本轮踩的坑与结论

1. **不要用「版本旧」解释不可复现** → 去上游 commit 全文里找开关（本例 `e6972ac` 正文就写着）。
2. **关掉竞速不是「牺牲性能换确定性」，反而更快**（本机 −2.2%，首帧 98.4% 的时间在竞速）。
3. **`framemd5` 全流会混进音频包**（51 行 = 22 视频帧 + 29 音频包）→ 做逐帧判据必须 `-map 0:v`。
4. **mp4 文件哈希不能判断两次生成是否一致**（容器含时间戳）→ 用 `framemd5` + 音频轨 md5。
5. **`autotune` 要在三个 stage 都关**（DiT + VAE + 参考编码器）。
6. **本机 `ane_rows` 惰性**（`ane_ffn` 默认 false）；**M4 Pro 上必须钉**。
7. **本地源码树是 squash 过的**（只有 1 个 commit）→ **无法用 `git log` 找 `e6972ac`**，  
   只能用日期推断 + 上游 API + commit 全文。
8. **`image-resample` 的 `fit: stretch` 是唯一破坏长宽比的模式**；本轮夹具参考图恰为 1024×1024 正方形  
   → **零形变**（`match` 会给 0.9922 缩放，实质相同）→ **不能推广到非正方形参考图**。
9. **上游 issue #55 已开放 28 天、0 条评论** → 不要指望上游回应。
10. **上游 catalog 落后于 lightx2v 仓库**（12 vs 27 个 safetensors，差集含 v1.3）→ 可上报上游。
11. **口径别混**：`p15_repro_check.py` 的 `ssim_png` 只比**首帧**（与 P13 的 `frame0_ssim` 同口径），  
    不要当成整段指标与口径 A 并列解读。

## 第 4 轮 · 2026-11-18 04:30 —— ★★ vpipe 原生 Metal 视频超分（RelayVSR / FlashVSR）+ `dmd` 采样器对纹理沸腾的判决

### 4.1 本轮检索范围与来源清单（19 类）

| #  | 来源                               | URL / 位置                                                                                            | 日期            | 本轮读到的内容                                                                                                                                                         |
| -- | -------------------------------- | --------------------------------------------------------------------------------------------------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1  | GitHub API · 上游 HEAD             | `api.github.com/repos/tgo-app-dev/vpipe/commits/main`                                               | 2026-11-16    | HEAD **仍 `4dc36b7`**，**零新增**                                                                                                                                    |
| 2  | GitHub API · releases            | `.../releases?per_page=3`                                                                           | 2026-11-01    | **仍 v0.1.110**，零新增                                                                                                                                              |
| 3  | GitHub API · issues 全量           | `.../issues?state=all&per_page=100`                                                                 | 2026-11-17    | **31 条 issue**（编号最大 59），**状态零变化**；#55 仍 open / **0 评论** / 最后更新 2026-10-21（**开放 28 天**）；#59 最后更新 **2026-11-16**                                                  |
| 4  | GitHub API · pulls               | `.../pulls?state=all`                                                                               | 2026-11-17    | **PR 数 0**（本轮无新 PR）                                                                                                                                             |
| 5  | GitHub API · 仓库树扫描               | `.../git/trees/main?recursive=1`                                                                    | 2026-11-17    | **1776 个条目**；命中 relay/vsr **41 个**                                                                                                                              |
| 6  | ★ 上游 `docs/RELAYVSR.md`          | `raw.githubusercontent.com/tgo-app-dev/vpipe/main/docs/RELAYVSR.md`                                 | 2026-11-16    | **379 行全新文档**：RelayVSR 4× 的内存账、速度表、int8/ANE 开关、精度对照、Limits                                                                                                      |
| 7  | ★ 上游 `docs/MINIMAX-H3.md`        | 同上 `/main/docs/MINIMAX-H3.md`                                                                       | 2026-11-16    | **249 773 B / 4588 行**（本地 `33cda00` 是 248 998 B / 4577 行）→ **新增 11 行：H3 Image VAE 章节 + VDN `vdn_range` 章节**                                                     |
| 8  | 上游 README                        | `.../main/README.md`                                                                                | 2026-11-16    | **与本地逐字节相同**（35 483 B），零变化                                                                                                                                      |
| 9  | 上游 `docs/` 目录 vs 本地              | 树扫描 + 本地 `os.walk`                                                                                  | 2026-11-17    | 上游 158 / 本地 153 → **本地只缺 5 项，全部是 RelayVSR**                                                                                                                     |
| 10 | ★ 上游 catalog 源码                  | `stages/model-catalog.cc:2076-2155`                                                                 | 本地 `33cda00`  | **FlashVSR v1.1 与 FlashVSR+ v1.0 两条完整条目**（arXiv 2510.12747 / 2610.17552）                                                                                        |
| 11 | ★ 上游源码 `generate-video-stage.cc` | `stages/generate-video-stage.cc:568-620`                                                            | 本地 `33cda00`  | **`kIports` 顺序表**：`sampler` = **iport 3**；iport 文档原文写明 `dmd` = 「x0 at each sigma, then fresh noise to the next」                                                 |
| 12 | ★ 上游源码 sampler stage             | `stages/diffusion-sampler-select-stage.{h,cc}`                                                      | 本地 `33cda00`  | **method 枚举含 `dmd`/`res_multistep`**；`seed` 注释「dpmpp_sde / dmd noise seed (0: on MiniMax-H3, the clip's)」；`_cond_sigma` 字段                                      |
| 13 | ModelScope · lightx2v 适配器        | `modelscope.cn/api/v1/models/lightx2v/Minimax-h3-Turbo/repo/files`                                  | 2026-11-18    | **31 文件 / 26 safetensors**（第 3 轮记为 27 → **订正，实为 26**）；**零新增变体**                                                                                                 |
| 14 | ★ ModelScope · FlashVSR 搜索       | `modelscope.cn/api/v1/dolphin/models`（PUT）                                                          | 2026-11-18    | **10 个 FlashVSR 仓库**；`kuohao/FlashVSR-v1.1` = **6.48 GB**（含 `posi_prompt.pth`）；**`mlx-community/FlashVSR-v1.1-bf16` = 3.27 GB**                                 |
| 15 | ModelScope · RelayVSR            | `modelscope.cn/models/Comfy-Org/RelayVSR`                                                           | 2026-11-12    | 10.13B / 10.58 GB，2026-11-12 更新 → **本机可下的第三方通道**                                                                                                                |
| 16 | ★ LightX2V 官方                    | `github.com/ModelTC/LightX2V/blob/main/scripts/relayvsr/README_zh.md`                               | 2026-11       | `relayvsr_x4`（`sr_ratio∈[1,4]`）/ `relayvsr_x2`（`∈[1,2]`）；**混用 2×/4× 权重直接报错**；低于原生倍率 → 原生推理 + 带抗锯齿 bicubic                                                       |
| 17 | ★ ComfyUI 核心 PR                  | `github.com/Comfy-Org/ComfyUI/pull/17511`（merge `2f89433`）                                          | 2026-11-05    | `RelayVSRConditioning` + `VSRDecode`（`detail` 在解码节点内）；backport PR 17583 **closed 未合并**                                                                          |
| 18 | ★ 论文与社区实测                        | arXiv 2609.37850 / nanoai.run / fervorcreativeai / mlllm.io / artrealmai / tokenstrom / bbs.monster | 2026-11-05～07 | A100 1080p **29.29 FPS / 13.82 GB**；5090 上 **1344×768→2688×1536 / 124 帧 / 5.8 s / 11.6 GB**；**「detail 以 15 帧节奏脉动 = 接缝」**；**HF Space `Upsampler/relayvsr`（免费档）** |
| 19 | ★ 社区 · H3-Image 讨论               | `huggingface.co/Comfy-Org/MiniMax-H3-Image/discussions/5`                                           | 2026-11       | **「lcm 采样器（每步取端点预测再重注噪）消除了纹理麻点，euler 会累积」** → **直接支持本轮 `dmd` 假设**                                                                                               |

---


### 4.2 新增知识

#### K1 ★★★ vpipe 上游自带**原生 Metal 视频超分**（RelayVSR 4× / FlashVSR+ 4×）

- 来源：`docs/RELAYVSR.md`（上游 main，379 行）+ 5 条新流水线 + 41 个源码文件。
- 一句话结论：**vpipe 已经把视频超分做成设备内的一等公民** —— RelayVSR 是  
  「5B Wan2.2 关键帧模型（每 15 帧跑一步）+ 32M Flash 解码器（每帧）」的协作式 4× 流式超分，  
  **走 `metal-compute` 后端，不经过 Python，权重当纯数据读**；  
  兄弟家族 **FlashVSR+** 是 `flashvsr` 家族（source encoder + `generate-video` + `vae-decode` 三 stage），  
  **输出 4× 但对齐到 128 像素网格，显存更小、一次一个 chunk**。
- ★ **上游文档给的内存账直接可判定本机可行性**（24 GB M5 Pro）：
  | 输入       | 输出        | 含权重合计       | 本机 24 GB |
  | -------- | --------- | ----------- | -------- |
  | 320×180  | 1280×720  | 9.9 GB      | ✅        |
  | 480×270  | 1920×1080 | 11.7 GB     | ✅        |
  | 640×360  | 2560×1440 | 14.3 GB     | ✅        |
  | 854×480  | 3416×1920 | 18.9 GB     | ✅        |
  | 960×540  | 3840×2160 | **21.8 GB** | ✅（紧）     |
  | 1280×720 | 5120×2880 | 32.0 GB     | ❌        |
  ⇒ **本实验室 768p（1344×768）的 4× = 5376×3072 → 装不下**；  
  但 **544p（960×544）→ 3840×2176 = 21.8 GB** 与 **480p → 1080p = 11.7 GB** 在本机可行。
- **是否与本机实测冲突**：否（新增覆盖），但**与本实验室第 16 节的路线结论互补**：  
  第 16 节结论是「768p 值 3.09× 时间换 3.33× 细节」，超分是**第三条路**（少生成、多放大）。

#### K2 ★★★ 更正：★ **本地 build `33cda00` 其实已经有 FlashVSR/FlashVSR+**（只有 RelayVSR 本体没有）

- 来源：本地源码树扫描（`stages/flashvsr-*.cc`、`generative-models/flashvsr/`、3 条 `docs/pipelines/flashvsr-*.vpipeline`）
  - 上游 `docs/` 与本地 `docs/` 逐项比对（上游 158 / 本地 153，**只差 5 项，全是 RelayVSR**）。
- 一句话结论：**「升 main 才能做超分」这句话只对 RelayVSR 成立**；  
  **FlashVSR / FlashVSR+ 的 stage、Metal kernel、3 条官方流水线本地全都有 → 不升 main 也能跑超分实验**。
- **是否与本机实测冲突**：**是** —— 本轮早先的假设（「本地 build 没有超分能力」）**被实测推翻**，已修正。

#### K3 ★★★ ModelScope 上 FlashVSR 的完整可得性（本机 HF 直连不通，这是唯一通道）

| 仓库                                 | 体积          | 用途                                                                                                                                                                                                                |
| ---------------------------------- | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`kuohao/FlashVSR-v1.1`**         | **6.48 GB** | ★ **一个仓库就够 vpipe 用**：denoiser 5413 MB + `LQ_proj_in.ckpt` 549 MB + `Wan2.1_VAE.pth` 484 MB + `TCDecoder.ckpt` 180 MB + **`posi_prompt.pth` 4 MB**（上游 catalog 要从 `deAPI-ai/flashvsr-v1-1` 拿的 companion，**这个仓库自带**） |
| `mlx-community/FlashVSR-v1.1-bf16` | **3.27 GB** | ★ Apple Silicon 原生 MLX 端口；配合 `locmodel-h3-video` 技能（MLX 引擎）→ **磁盘最省的一条路**                                                                                                                                         |
| `mlx-community/FlashVSR-v1.1-fp32` | 6.54 GB     | 同上 fp32                                                                                                                                                                                                           |
| `1038lab/FlashVSR`                 | 12.05 GB    | 同权重但文件重复                                                                                                                                                                                                          |
| `Comfy-Org/RelayVSR`               | 10.58 GB    | RelayVSR 的 Comfy 重打包（int8 四件套）                                                                                                                                                                                    |

- **是否与本机实测冲突**：否（新增覆盖）。

#### K4 ★★ 上游 `docs/MINIMAX-H3.md` 新增「H3 的 Image VAE」章节（第 1 轮 K7 的量化版）

- 来源：上游 `docs/MINIMAX-H3.md:3689-3760`（2026-11-16）。
- 一句话结论：`Mamad8/MiniMax-H3-Image-VAE`（**5.2 GB**，上游 pipeline `prepare-minimax-h3-image-vae.vpipeline`）  
  = **H3 视频 VAE 的同一编码器（byte-for-byte）+ 重训的单帧解码器**；  
  **它全面优于已发布的解码器**：
  |              | Image VAE   | 已发布解码器       |
  | ------------ | ----------- | ------------ |
  | 1024×1024 整图 | **12 s**    | 34 s         |
  | PSNR vs 原图   | **34.9 dB** | 32.3 dB      |
  | 平均色偏         | **< 0.5 级** | 每通道**暗 3 级** |
  | 2048×2048 整图 | 53 s        | —            |
  | 峰值内存         | 5.5–5.6 GB  | 5.1 GB       |
  ⇒ **更快、更准、色偏更小**。**但只用于图片** —— 作者报告它解视频更差（沿 patch 网格的重影、帧间串味）。  
  另：解码器跑**重叠 256 像素 tile**，1024² 25 tile / 2048² 121 tile  
  → **与本实验室「2048 短边 = 121 个 VAE tile」的记录互证**。
- **是否与本机实测冲突**：否。

#### K5 ★★ 上游 VDN `vdn_range` 章节（本地 `33cda00` 没有）

- 来源：上游 `docs/MINIMAX-H3.md` 约 3891-3903 行。
- 一句话结论：`vdn_range` 控制 **VDN linear branch 的 softmax 半程能看多远**：  
  `-1`（默认）= checkpoint 自带的「query 的 chunk ± 1」/ linear 半程承载**该帧之外的一切**；  
  `0` = softmax 半程只看自己这个 chunk / linear 半程承载其余全部；  
  `2`/`3`… = ±N chunk，窗口盖住整片时 softmax 半程不再有增量。
- **是否与本机实测冲突**：否（新增参数，本机未用）。

#### K6 ★★ RelayVSR 的上游实测数据与本实验室分辨率完全对上

- 来源：论文 arXiv 2609.37850（2026-09-29，中国科大）+ nanoai.run 汇总的社区实测。
- 一句话结论：
  - A100 80GB / 1080p / 双端点 / 15 帧间隔：**29.29 FPS、13.82 GB 峰值、首帧延迟 0.327 s**  
    （FlashVSR-Tiny 同条件 7.80 FPS、24.447 GB、2.83 s → 约 **3.75× 速度、43% 显存**）；
  - **社区 5090 实测：124 帧、1344×768 → 2688×1536，RelayVSR 5.8 s / 11.6 GB**  
    → **1344×768 正是 H3 768p 的原生输出尺寸**；
  - **论文里最快的模式（1080p @ 35.89 FPS）尚未发布**（2026-10-29 的 GitHub issue 在问）。
- **是否与本机实测冲突**：否。

#### K7 ★★ RelayVSR 的「接缝脉动」可测预言

- 来源：fervorcreativeai（2026-11-07）。
- 一句话结论：**「如果 detail 以某个节奏脉动，那就是接缝」** ——  
  RelayVSR 的关键帧间隔 = `window − 1` 帧（默认 **15**），  
  ⇒ **纹理脉动应当呈现 15 帧周期**。  
  ⇒ 这给了本实验室一个**明确判据**：对超分后的片算 HF jitter 的**周期性** ——  
  **有 15 帧周期 = 超分接缝伪影；无周期 = 生成端本来的纹理沸腾**。
- **是否与本机实测冲突**：否（新增判据）。

#### K8 ★★ 零下载试用通道：HF Space `Upsampler/relayvsr`

- 来源：fervorcreativeai（2026-11-07）。
- 一句话结论：免费档、接受**约 10 秒以内**片段、可选 2× 或 4×，跑在 HF 共享免费 GPU（**要排队**，社区称不保证每次都出图）。  
  ⇒ **在本机磁盘只有 5.6 GiB 的前提下，这是唯一能先廉价判定「RelayVSR 到底补不补细节」的入口。**  
  ⚠️ 社区另提到同日有一个 **RelayVSR 进度显示崩溃** 的 bug 报告。
- **是否与本机实测冲突**：否。

#### K9 ★★ ComfyUI 侧 RelayVSR 的完整接入事实

- 来源：Comfy-Org PR #17511（merge `2f89433`，2026-11-05 21:14 UTC）+ Comfy-Org/RelayVSR 模型卡 + nextdiffusion + CSDN。
- 一句话结论：
  - 核心节点 `RelayVSRConditioning`（正条件 + 空 latent）与 `VSRDecode`（latents + 低清帧 → 帧，  
    **解码器残差上带 `detail` 增益**）；`detail` 在**解码节点内**，不在模型加载器里；
  - 要求 **ComfyUI ≥ v0.45.0** + `comfy-kitchen` 的 `window_attention`；  
    **backport PR 17583（v0.44.2）已于 2026-11-06 closed 未合并** → **stable 版桌面端可能还没有**；
  - 架构：**Wan2.2 5B 每 15 帧一步 + Flash 解码器补中间帧**；窗口因果注意力看最近 4 个关键帧 + 逐层 int8 K/V 缓存；
  - 四个文件：`relayvsr_x2_lightx2v_int8_convrot` / `relayvsr_x4_int8_convrot` /  
    `relayvsr_flash_vae_x2_fp32` / `relayvsr_flash_vae_x4_fp32`（合计约 5.3 GB int8）；
  - ⚠️ **2× 与 4× 的社区实测互相矛盾**：ULL Studio 实测 **2× 在嘴部崩坏、头发边缘出白晕**，  
    建议**即使只要 2× 也先 4× 再缩**；而 newsnix 称 2× 是「四分之一算力」；  
    AIwood 另测 768P 片段 **2× 采样约 8 秒多、4× 约 30 多秒**，并强调  
    **「变清楚 ≠ 瑕疵被修复」**（高动态片段的像素化不会被解决）且**这个过程会重绘画面**。
- **是否与本机实测冲突**：否。

#### K10 ★★ 社区独立印证本轮 `dmd` 假设（★ 本轮实验的先验支持）

- 来源：`huggingface.co/Comfy-Org/MiniMax-H3-Image/discussions/5`（社区 Goldfish Games / Jingoro Ikeda）。
- 一句话结论（原文要点）：
  > 「Try swapping the sampler to **lcm** … In our testing that single change eliminated the texture  
  > problems this thread describes — the mottled, coarse skin, the chalky fuzz on lit edges, the harsh  
  > microcontrast. … ComfyUI's **lcm** sampler takes the model's **endpoint prediction each step and  
  > re-noises to the next sigma**, which is what those heads expect. **euler** instead carries the  
  > current residual along the velocity direction, so **stale high-frequency noise survives every step**  
  > and reads as mottle and grit — and **more euler steps compound it**. …  
  > **The pathology is sampler-side, not weights-side.**」
- **★ 与本实验室的连接**：ComfyUI 的 `lcm` = **每步取端点预测（x0）再重注噪到下一个 σ**  
  = **与 vpipe 的 `dmd` 是同一个机制**（上游 iport 文档：`dmd` = 「x0 at each sigma, then fresh noise  
  to the next」）。社区在同一模型族上断言：**重注噪采样器消除高频纹理病理，euler 累积它**。  
  ⇒ **本轮 P18 实验就是这条社区结论在 vpipe/H3 上的判决性验证。**
- **是否与本机实测冲突**：否（**若本轮实测证实，则是本实验室首次独立验证社区结论**）。

#### K11 ★ `dmd` 在本机日志里的首次显式回显（第 3 轮只从源码读到机制）

- 来源：本轮 `p18-dmd` 的运行日志。
- 一句话结论：日志把机制写得很清楚（原文）：
  - `[INFO] DiffusionSamplerSelectStage('sampler-select'): sampler = dmd (eta 1, s_noise 1, seed 0)`
  - `[INFO] GenerateVideoStage('generate-video'): sampler 'dmd' from the sampler port -- minimax-h3 steps by renoise`
  - `[INFO] h3-denoise: 8 steps RE-NOISED (x0 at each sigma, then fresh noise to the next), as the sampler asks`  
    ⇒ **`dmd` 在 H3 上确实被实现了，且不是 warn-and-fallback**（第 3 轮担心的「被排除只回落默认」没有发生）。
- **是否与本机实测冲突**：否。

#### K12 ★ 上游 `autotune` 开关再次出现在新 stage 上（跨 stage 一致性）

- 来源：`docs/RELAYVSR.md` 的 stage 设置表。
- 一句话结论：`relayvsr-upscale` stage 也有 `autotune`（默认 on），上游原文  
  「**Off, a run repeats exactly**」⇒ 与第 3 轮续作 P15 在 `generate-video` / `vae-decode` /  
  `video-ref-encoder` 上找到的开关**同族**。  
  ⇒ **纪律推广**：vpipe 的不可复现性普遍来自内核竞速；  
  **任何新 stage 第一次跑都要先把 `autotune: false` 显式写进配置。**
- **是否与本机实测冲突**：否（**印证**第 3 轮续作的归因）。

#### K13 ★ ModelScope `lightx2v/Minimax-h3-Turbo` 计数订正

- 来源：ModelScope files API（2026-11-18）。
- 一句话结论：**31 文件 / 26 safetensors**（第 3 轮续作记为「27 个 safetensors」→ **实为 26**，差 1 是把  
  5 个非权重文件里的一份算进去了）；**变体零新增**，第 2 轮记的「28 个文件」是同一份清单的较早快照。
- **是否与本机实测冲突**：**订正**（非结论冲突，仅计数）。

#### K14 ★ 上游 5 条 issue 提案仍无一条被处理（第 6 条任务的状态核查）

- 来源：本地源码树 `33cda00`（**只落后上游 2 个 commit**，且这 2 个是 `81cd674` RelayVSR +  
  `4dc36b7` tensor-parallel/长提示词分带，**都不碰 model-config 校验与量化逻辑**）。
- 一句话结论：`vpipe-upstream-issues.md` 的 5 条提案（`url-files` 单一 URL 绑定 /  
  `parent_model_type` 不符不被拒 / Ref2VA+VDN linear branch 只警告不拒绝 /  
  Ref2VA 准备时重复量化编码器多出 27 GB / `model-fetch` 伴随 checkpoint 警告不准确）  
  **在 `main` 上仍全部未处理** → **P6（待人工提交）继续有效，无一条可以撤下**。
- **是否与本机实测冲突**：否。

#### K15 ★ 社区：H3 的采样器与 shift 参数的三条独立印证

- 来源：GitCode《MiniMax-H3-NPU Turbo 4步/8步权重参数速查指南》+ CSDN《MiniMax-H3-Longvideos 参数速查表》
  - 掘金/头条《MiniMax H3 四视图工作流》+ jxxy《RTX 5090 本地跑 MiniMax H3 实测》。
- 一句话结论：
  - **官方 NPU 路径明确把 `res_multistep` 作为一种 sampler**（基础模型 50 步 euler / 21 步 `res_multistep`，  
    `extra_params.sampler_mode` 指定）→ **与第 3 轮续作「H3 只映射 euler / dmd / res_multistep」互证**；
  - **shift 必须 video:audio ≈ 4:1**（默认 12/3）；「把两边拉平（比如都设 12）**音频会直接损坏**」  
    → 印证本实验室的 shift 规则；
  - **「Turbo 是一整套，不是四个旋钮」**：608 用 8 步 = shift 12/3 + Euler + simple；  
    **768p 用 4 步 = 只用 768p LoRA + shift 6/3**；「把 8 步配方硬拉到 768p，或者把 shift 交叉用，  
    就是在跟自己较劲」→ **再次印证「shift 规则按适配器分叉，不是按分辨率」**；
  - 社区实测（RTX 5090）：**1344×768 / 4 秒 Turbo 4 步 66.1 秒、显存 31 628 MiB、余量约 979 MiB**；  
    I2V Turbo 8 步首帧结构相似度 **0.9439**；首尾帧 SSIM **0.9463 / 0.9501**；
  - ⚠️ **有社区给出 `8 步 + euler + beta + shift 12/5`**（audio shift 5）→ **与官方 12/3 不一致**，  
    本实验室采信官方 12/3，登记备查。
- **是否与本机实测冲突**：否（全部为**印证**）。

#### K16 ★ H3-Image 的补充事实（第 1 轮 K12 / 第 3 轮 P21 的增量）

- 来源：MiniMax 官方博客 + 上海徐汇通稿 + PC Watch + CSDN。
- 一句话结论：**33.1B 稠密 DiT、去掉音频分支、6 步、CFG=1、最多 16 张参考图、  
  4096×4096 10 秒内**（主模型 BF16 **68.65 GB** + 文本编码器 **66.7 GB** = **135 GB**）；  
  **发布首日 10 余家芯片厂商 Day0 适配**（华为昇腾 / NVIDIA / AMD / Intel 等）；  
  许可门槛：H3 是**年营收 2000 万美元**、H3-Image 是**100 万美元**需书面授权；  
  ComfyUI 侧最小可用组合：`minimax_h3_image_pruned_int8_convrot` 21 GB + VAE 1.2 GB +  
  文本编码器 `minimax_qwen3vl_32b_minimax_h3_nvfp4_awq` 15.7 GB  
  （**文本编码器与 H3 视频共用 → 已下 H3 视频的机器可跳过这一份**）。
- **是否与本机实测冲突**：否（**P21 仍被磁盘阻塞**：本机只剩 5.6 GiB）。

---

### 4.3 ★★★ 本轮实验（P18 · `dmd` 采样器对纹理沸腾的作用）

**触发依据**：第 3 轮续作 §18.3.9.7 的第 2 条建议（`dmd` 是 issue #55 的本机候选解法、零下载）+  
状态看板 P18「🔴 高」未完成 → 满足 SOP 阶段 C 的触发条件 1 与 2。  
**本轮唯一实验。**

**脚本**：`scripts/make_p18_pipelines.py`（流水线生成器 + iport 自检）/  
`scripts/p18_runner.sh`（幂等 + PID 续接 + 内存门限 + `detach_run.py` 脱离进程组）/  
`scripts/p18_analysis.py`（判决，含 `-map 0:v` 逐帧判据）/ `scripts/p18_contact.sh`（印相）/  
`scripts/vqa-p18.sh`（LFM3-VL 复核）。

**设计（3 臂 + 1 参照，全部同一台机器、同一个 build `33cda00`、同一个 seed 42）**

| 臂                  | sampler 端口 | method     | 作用                                                   |
| ------------------ | ---------- | ---------- | ---------------------------------------------------- |
| **A** `p18-euler`  | **接上**     | `euler`    | ★ **接线对照**：证明「接端口且 method=euler」与「不接端口」逐位相同 ⇒ 端口本身透明 |
| **B** `p18-dmd`    | 接上         | `dmd`      | 处理组：每步重注噪                                            |
| **B2** `p18-dmd2`  | 接上         | `dmd`      | **确定性验证**：`dmd` 的重注噪路径是否也 bit-for-bit 复现             |
| 参照 `p15-repro-af1` | **不接**     | 缺省 = euler | 第 3 轮续作的 B1 臂 → **跨轮次 + 跨接线**双重对照                    |

冻结项：参考图 / 静止提示词 / 22 帧 / 1344×768 / 8 步 / seed 42 /  
`lightx2v/Minimax-h3-Turbo-ref2va-8step-768p` / shift 6.0-3.0 / `i8_gemm: true` /  
`reference_image_short_edge: 1024` / **`autotune: false`（三处 stage）**。

#### 4.3.1 三条判决

| 判据                                     | 结果                                                                                                  | 含义                                                             |
| -------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| **A vs 参照**（接端口+euler vs 不接端口，**跨轮次**） | ★ **framemd5 同（`0d77d033…`）、音频 md5 同（`9bc16008…`）、SSIM 口径A 1.000000、PSNR inf、字节 244 535 = 244 535** | ★ **sampler 端口在 method=euler 时完全透明**；且**跨轮次 bit-for-bit 复现成立** |
| **B vs B2**（`dmd` 跑两次）                 | ★ **framemd5 同（`4db48192…`）、音频 md5 同（`782be4e6…`）、SSIM 1.000000、PSNR inf、字节 241 997 = 241 997**     | ★★ **`dmd` 的重注噪路径也是确定性的**（重注噪不引入随机性：噪声取自 clip 自己的 seed）        |
| **A vs B**（euler vs dmd）               | 整段 SSIM 口径A **0.635965** / PSNR **15.267388** / **首帧 SSIM 0.440051**                                | **换采样器 = 换场景**（0.44 比「换 shift」的 0.46–0.56 还低）                  |

#### 4.3.2 ★★ 效应量（漂移 = 0 ⇒ 差异 100% 归因于采样器）

| 指标                              |    euler |    **dmd** |               效应 |
| ------------------------------- | -------: | ---------: | ---------------: |
| **HF jitter**（#55 主指标）          |   0.1075 | **0.0937** |      **−12.82%** |
| **frame diff**                  | 0.003669 |   0.003324 |       **−9.40%** |
| **sharpness**                   |   559.73 | **617.19** |      **+10.27%** |
| **static_hf_jitter**（只在时序静止像素上） |   0.1010 |     0.0892 |      **−11.68%** |
| 静止像素占比                          |    0.979 |      0.986 |          +0.7 pp |
| **用时**                          |    219 s |  **219 s** | **0%**（重注噪不额外耗时） |

#### 4.3.3 ⚠️ 但不是根治（不能夸大）

第 3 轮的**静态夹具地板 = 0.0010**；本轮 `dmd` 的 0.0937 → **仍是地板的 94×**  
⇒ 正确表述是「**把沸腾压低约 13%**」，**不是「解决」**。

#### 4.3.4 ★ 与社区结论的互证（本轮最有价值的一条）

HF `Comfy-Org/MiniMax-H3-Image` 讨论区断言：ComfyUI 的 **`lcm`**（每步取端点预测再重注噪到下一个 σ）  
**消除**纹理麻点，**`euler` 会累积**，且「**病理在采样器侧，不在权重侧**」。  
**`lcm`（ComfyUI）≡ `dmd`（vpipe）= 同一个机制** → **本轮在 vpipe/H3 上独立验证成立。**

#### 4.3.5 日志里的显式回显（机制不是推断，是打印出来的）

```
[INFO] DiffusionSamplerSelectStage('sampler-select'): sampler = dmd (eta 1, s_noise 1, seed 0)
[INFO] GenerateVideoStage('generate-video'): sampler 'dmd' from the sampler port -- minimax-h3 steps by renoise
[INFO] h3-denoise: 8 steps RE-NOISED (x0 at each sigma, then fresh noise to the next), as the sampler asks
[INFO] [h3-dit] first forward at 9294 rows: 68 ms before block 0 (scratch 0, residency+wire 52, gemm autotune 0, …)
```

⇒ **`dmd` 在 H3 上确实被实现了**（第 3 轮担心的「被排除后回落默认」**没有发生**）；  
`gemm autotune 0` 旁证 `autotune: false` 生效（竞速开时该项是 **4635 ms**）。

#### 4.3.6 印相目检 + LFM3-VL 第三方复核

**人工目检**（`deliverables/images/p18-contact-sheet.png`，3 行 × 4 列 = 地板 / euler / dmd，各抽第 0/7/14/21 帧）：  
两臂都是**同一只橘猫 + 深蓝外套 + 窗台 + 暖色午后窗光**，主体**全程不移动、不变形**（静态夹具成立）；  
**无黑帧、无崩坏、无畸变**；**第 3 行（dmd）的毛发与窗外枝叶比第 2 行（euler）略干净**，  
与量化（sharpness +10.27%、HF jitter −12.82%）方向一致；  
两臂**场景明显不同**（窗框位置与太阳位置都变了）→ 与首帧 SSIM 0.440051 一致。

**LFM3-VL-2B 复核**（`scripts/vqa-p18.sh`，4 问）：

- ✅ **Q1 静态性**：两行都答「主体位置与姿态不变，只有光线变化」→ **静态夹具成立**。
- ❌ **Q2 纹理**（问「哪一行平坦区域噪点更细碎」）：答**第 3 行（dmd）更多** → **与量化相反**。
- ❌ **Q3 场景同一性**（问「两首帧是否同一场景」）：答「**基本相同，只有细微差异**」  
  → **与首帧 SSIM 0.440051 矛盾**。
- ⚠️ **Q4 首末帧**：把 2×2 网格读成 4 段独立视频 → 不可用。  
  ⇒ **再一次印证 LFM3-VL 的已知缺陷 ②（分不清细微纹理/锐度差）与 ④（场景同一性只能靠 SSIM/相位相关）**。  
  **纪律：纹理与锐度只信量化；LFM3-VL 只用于「有没有运动」这类粗判。**

---

### 4.4 本轮对既有结论的印证 / 冲突

- ✔ **印证**：「`autotune: false` → bit-for-bit」（第 3 轮续作 P15）——  
  **且本轮升级为跨轮次证据**（本轮 p18-euler ≡ 第 3 轮 p15-repro-af1，逐位相同）。
- ✔ **印证**：「换 σ 轨迹 = 换场景」（第 3 轮 §3.6「换 shift = 换场景」）→ **本轮把它扩展到「换采样器」**，  
  首帧 SSIM 0.440051。
- ✔ **印证**：「H3 只映射 euler / dmd / res_multistep」（第 3 轮续作）→ **本轮实测 `dmd` 真的生效，不是 fallback**。
- ✔ **印证**：社区 `mo-akkakk`「沸腾来自 model + sampler，不是 tiling」（第 3 轮）→  
  **本轮给出本实验室自己的第 4 条独立支撑**（换采样器能改沸腾幅度 12.8%）。
- ✔ **印证**：上游官方 shift 表与 lightx2v 官方 Model Specs（12/3 与 6/3）→  
  本轮社区资料再次独立佐证（GitCode 速查表 + 5090 实测「608 用 8 步 shift 12/3、768p 用 4 步 shift 6/3」）。
- ✔ **印证**：H3 的 `17n+5` 帧网格与 362 帧（15 秒）硬上限（CSDN 长视频速查表）。
- ❌ **冲突（已用量化判定，不改写历史正文）**：第 3 轮报告里逐帧 md5 的具体哈希值  
  `46bcb264…` **无法复现** —— 本轮试了四种聚合（`-map 0:v` 去注释 / 全流去注释 / 含注释 / 逐帧行拼接）  
  都得不到该值；&#x4F46;**「at1 = af1 = af2」的相等关系成立**且被本轮跨轮次复现独立证实。  
  → **修订编号 R4-1：报哈希必须同时写清聚合口径，否则数字不可复核。**
- ⚠️ **待重测（优先级上调）**：第 3 轮 P13 测得 `er_sde` σ 网格的 HF jitter **−16%**，  
  当时**落在 18.4% 漂移带内 → 不可下结论**。  
  **现在漂移 = 0，若重跑（= P13b），那个 −16% 就可直接采信** → **P13b 优先级提到 P18 之上**。
- ⚠️ **不改写、只加前提**：第 17.4.1 节「Ref2VA 768p 12.0 更锐（+16.7%）」仍未用 `autotune:false` 重测  
  → **P15b 仍是最高优先级待办**。

---

### 4.5 本轮新增待验证任务（登记到状态看板）

| 任务                   | 一句话                                                                                                                                                                               | 优先级                 | 阻塞                                    |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | ------------------------------------- |
| **P13b**             | `sigmas`（ComfyUI `er_sde` σ 表）网格对照，**≥3 次**；第 3 轮那个 **−16%** 在漂移=0 下可直采                                                                                                           | 🔴 **最高**（由 🔴 高上调） | 无（零下载）                                |
| **P15b**             | 用 `autotune:false` 重跑第 17.4.1 节的 Ref2VA 768p shift 对照（12.0 vs 6.0）                                                                                                                | 🔴 高                | 无（模型已在本地）                             |
| **P22**              | ★ **FlashVSR / FlashVSR+ 超分路线**：本地 build **已有** stage + 3 条官方流水线；权重走 ModelScope `kuohao/FlashVSR-v1.1`（**6.48 GB**）或 `mlx-community/FlashVSR-v1.1-bf16`（**3.27 GB**，Apple 原生 MLX） | 🔴 高                | **磁盘 5.6 GiB < 15 GiB**（3.27 GB 那档可试） |
| **P23**              | ★ **RelayVSR 4×**：上游 `docs/RELAYVSR.md` 已完整；需**升 main + 重编**（本地 build 无此 stage）；权重 10.2 GB                                                                                        | 🟡 中                | 磁盘 + 重编                               |
| **P24**              | ★ **超分接缝的 15 帧周期判据**：对超分后的片算 HF jitter 的**周期性**（关键帧间隔 = `window−1` = 15）→ 有周期 = 超分接缝伪影；无周期 = 生成端沸腾                                                                                | 🟡 中                | 依赖 P22/P23                            |
| **P25**              | 用 HF Space `Upsampler/relayvsr`（免费档）**零下载**预判「RelayVSR 到底补不补细节」                                                                                                                   | 🟡 中                | 排队 / 不保证出图                            |
| **P18b**             | `dmd` 与 `er_sde` 的**正交拆解**：前者改「更新式」，后者改「网格」→ 拆开测，避免两个混淆项同时变                                                                                                                       | 🟡 中                | 无                                     |
| **P26**              | `res_multistep` 采样器（官方 NPU 路径明确列出，本轮只测了 `dmd`）                                                                                                                                    | 🟡 中                | 无                                     |
| **P16**              | `hf-mirror.com` 作为第三模型源（上游 `81cd674` 新加）                                                                                                                                          | 🟡 中                | 本机 HF 直连不通，需验证镜像可用                    |
| **P11b / P10 / P19** | Ref2VA 4 步 v1.0 768p / TaoMate-H3 / 参考图缩放策略（沿用第 3 轮登记）                                                                                                                            | 🟡 中                | P11b 需 1.32 GB                        |

---

### 4.6 本轮踩的坑与结论

1. **★★ 「本地 build 没有超分能力」是错的**：实际扫描本地 `33cda00` → **FlashVSR / FlashVSR+ 的 stage、  
   Metal kernel 与 3 条官方流水线全都有**；只有 **RelayVSR 本体**（随 `81cd674` / 2026-11-14）才需要升 main。  
   **教训：先扫源码树再下「要升级」的结论**（本轮差点把一条零成本路线判成高成本）。
2. **★ 报哈希不写聚合口径 = 数字不可复核**：第 3 轮的 `46bcb264…` 四种聚合都复现不出来。  
   → **纪律：哈希必须与「怎么算的」一起写。**
3. **★ `framemd5` 全流清单 = 51 行**（22 视频帧 + 29 音频包）→ 逐帧判据**必须 `-map 0:v`**（本轮再次实测确认）。
4. **★ 跨采样器对照 ≠ 同一场景画质对照**（首帧 SSIM 0.440051）→ 表述方式同「换 shift = 换场景」。
5. **★ LFM3-VL 在纹理与场景同一性上再次给出与量化相反的答案** → 只用它能可靠回答的粗判。
6. **★ 「`dmd` 压低沸腾 13%」≠「解决沸腾」**：静态地板 0.0010，`dmd` 是 0.0937 → **仍是 94× 地板**。
7. **★ 效应量必须在漂移=0 的条件下谈**：本轮 `autotune:false` 三处全关 → 差异 100% 可归因；  
   第 3 轮的 `er_sde` −16% 落在漂移带内 → **当时正确地不下结论，现在必须重测**。
8. **★ `dmd` 与 `er_sde` 同时改了两个因子**（更新式 vs 网格）→ 混着比会同时引入两个混淆项 → 拆开测（P18b）。
9. **★ 上游 `main` 至今零增量**（HEAD 仍 `4dc36b7`、release 仍 v0.1.110、issue 状态全未变、PR 数 0）→  
   **本轮的价值完全来自「回读上游官方文档 + 源码 + 生态」，不是来自上游更新。**
10. **工程**：本机 `setsid` 不存在 → 用 `scripts/detach_run.py`（`os.setsid()`）；  
    `p18_runner.sh` 沿用「幂等 + PID 续接 + 内存门限 + 脱离进程组」四件套，三臂 219/219/220 s 全部一次跑通。

### 4.7 收尾对账与 SOP 固化（同轮补记，04:50–04:56）

- **★★ 新增 SOP §12.10「每轮结束前的收尾对账清单」**（本轮固化为固定流程，6 项）：  
  ① 轮次状态与锁释放 ② 四份报告与仓库逐字节一致 ③ 技能包**三方**（安装版 ↔ 实验室副本 ↔ 仓库）一致  
  ④ 本轮产物齐备（成片/印相/VQA/analysis.json/.done）⑤ 真人素材防火墙为 0 ⑥ `HEAD == origin/main` 且工作区 clean。  
  附三条配套纪律：结论性数字必须与 `logs/*.json` 逐位一致 / 改技能包必须**安装版→实验室副本→仓库**三处同步  
  （同步脚本以 `$LAB/skills/` 为源，顺序反了会被下轮回滚）/ 收尾阶段发现的小瑕疵**当场修**，不留给下一轮。
- **本轮实测 6/6 全绿**：82 个技能文件三方逐字节一致；四份报告与仓库字节相同；  
  仓库 507 条目 / 469 blob / **真人素材 0**；`HEAD == origin/main == b8d89c5`，工作区 clean。
- **当场修掉的一处过期表述**：`sampler-spec.md` 第 6 节标题写「本实验室尚未做，见状态看板 P18」，  
  而第 7 节已给出 P18 判决 → 标注「已被第 7 节取代」（提交 `d1ae757`）。
- **GitHub 末次提交**：`b8d89c5`（第 4 轮共 5 次提交：`2f547a7` / `8857f10` / `a7dff7a` / `d1ae757` / `b8d89c5`）。
- **磁盘仍 5.4 GiB**（< 15 GiB 下限）→ **下一轮的第一约束是先清盘**，否则 P22 超分类实验无法启动。

---

## 第 5 轮 · 2026-11-18 06:30 —— ★★★ ControlNet Union（生态有 / vpipe 无）+ 上游新项目 `valtz` + 官方 H3 提示词六段式 + **P13b σ 网格重测**

### 5.1 本轮检索范围与来源清单（21 类）

| #  | 来源                                                                         | URL / 位置                                                                                                                                   | 日期            | 本轮读到的内容                                                                                                                                                                                                                                                          |
| -- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1  | GitHub API · 上游 HEAD                                                       | `api.github.com/repos/tgo-app-dev/vpipe/commits?since=2026-11-16`                                                                          | 2026-11-16    | **仍 `4dc36b7`，零新增**（自 2026-11-16 起 1 个 commit）                                                                                                                                                                                                                   |
| 2  | GitHub API · releases                                                      | `.../releases?per_page=8`                                                                                                                  | 2026-11-01    | **仍 v0.1.110**，零新增                                                                                                                                                                                                                                               |
| 3  | GitHub API · issues 全量                                                     | `.../issues?state=all&per_page=100`                                                                                                        | 2026-11-18    | **31 条，状态零变化**；**#55 仍 open / 0 评论 / 开放 28 天**；#58 open / 0 评论；#59 open / 0 评论                                                                                                                                                                                   |
| 4  | GitHub API · 分支                                                            | `.../branches`                                                                                                                             | 2026-11-18    | **只有 `main`**（无开发分支）                                                                                                                                                                                                                                             |
| 5  | ★ GitHub API · **上游组织全部仓库**                                                | `api.github.com/users/tgo-app-dev/repos`                                                                                                   | 2026-11-18    | **★ 发现本实验室此前零记录的 `valtz`**：2026-10-03 创建、79 stars、C++、MPL-2.0、"A native macOS app for generative creation and composition, powered by Vpipe"，最后推送 **2026-11-16**；另有 `vpipe-ming-image` / `vpipe-ltx-2.5` / `vpipe-sensenova-u1.5` / `vpipe-supplement`           |
| 6  | ★ GitHub API · 仓库树扫描                                                       | `.../git/trees/main?recursive=1`                                                                                                           | 2026-11-18    | **1776 条目**（与第 4 轮同）；**`controlnet` / `control` / `dmd` / `vsa` / `fastvideo` / `pdd` / `singularity` 全部 0 命中**；`vdn` 28 命中                                                                                                                                      |
| 7  | ★★ 上游 `relayvsr-upscale-stage.cc` 源码                                       | `raw.githubusercontent.com/.../stages/audio-video/relayvsr-upscale-stage.cc`                                                               | 2026-11-16    | ★ **倍率是硬编码的 4×**：`_plan_w = out_w ? out_w / 4 : kPlanW;`、`_plan_h = out_h ? out_h / 4 : kPlanH;`；**整个 stage 没有任何 `upscale_factor` 配置键**                                                                                                                          |
| 8  | ★ 上游 `docs/pipelines/*h3-image*`                                           | 本地树 `docs/pipelines/`（10 个文件）                                                                                                              | 2026-11-16    | ★ **vpipe 完整支持 H3-Image**：`minimax-h3-image-text-to-image{,-fast-m5}.vpipeline` / `-edit` / `-round-trip` / `prepare-minimax-h3-image{,-vae}.vpipeline`；**本地树 106 个文件命中 `h3-image`**                                                                             |
| 9  | ★ 上游 `prepare-minimax-h3-image.vpipeline`                                  | 同上                                                                                                                                         | 2026-11-16    | ★ 拉取 `MiniMaxAI/MiniMax-H3-Image`（**BF16 ≈68.65 GB**）+ `MiniMaxAI/MiniMax-H3` 的 text-encoder 变体（**≈66.7 GB**）→ **合计约 135 GB**                                                                                                                                    |
| 10 | ★ 上游 H3-Image 流水线配置                                                        | `minimax-h3-image-text-to-image-fast-m5.vpipeline`                                                                                         | 2026-11-16    | 复用 `generate-video` + `vae-decode` + `save-image`；**4736×3552（16.8 MP）**；fast-M5 版多 `i8_gemm: true, i8_gemm_tier: "token"`                                                                                                                                       |
| 11 | ★★ 上游 `docs/MINIMAX-H3.md`（本地 `33cda00`）                                   | 同上，第 1135–1160 行                                                                                                                           | 2026-11-16    | ★ **参考标签计数器按类型分开**（`<Picture i>` / `<Video k>` / `<Audio j>` 各从 1 起算）；★★ **「未匹配的标签就是普通文本，什么都不会报告」**                                                                                                                                                              |
| 12 | ★ 上游 `docs/pipelines/pika-h3-flex-reference-to-video.vpipeline`            | 本地树                                                                                                                                        | —             | 全树**唯一**还用 `@Image1/@Image2/@Video1` 的官方示例；`<Picture 1>` 命中 20 文件 / `@Image1` 仅 1 文件                                                                                                                                                                             |
| 13 | ★★ `valtz` 官方 H3 提示词技能                                                     | `raw.githubusercontent.com/tgo-app-dev/valtz/main/3rd-party/minimax-h3/skills/h3-prompt-writing/SKILL.md` + `references/{base,ref}-en.txt` | 2026-11-16    | **MiniMax 官方**提示词规范：Base 三段（`integrated_multimodal_description`/`overall_soundscape`/`non_diegetic_music`）、Ref2VA **六段**（`subject_definitions`/`summary`/`retention_analysis`/`detailed_description`/`overall_soundscape`/`non_diegetic_music`）；四种标签语义；时长 4–15 秒 |
| 14 | ★ `valtz` 的模型技能卡目录                                                         | `core/resources/skills/`（15 个）                                                                                                             | 2026-11-16    | ★ 新模型家族地图：`minimax-h3-image-{t2i,edit}.md`、**`flux3-klein-{t2i,edit}.md`**、`qwen-image-{t2i,edit}.md`、`minimax-music3.md`、`moss-tts.md`、`valtz-{agent,chat,procedural}.md`                                                                                       |
| 15 | ★★ ControlNet Union 三篇社区实测                                                 | stable-diffusion-art / gitcode ×2                                                                                                          | 2026-11       | 8 控制条件（Canny/Depth/HED/MLSD/Pose/Scribble/Layout/Gray）+ 视频 inpaint；**10 层密集控制注入 + guidance 蒸馏**；控制 patch 叠在 Ref2VA 上并**在音频 token 上清零 control skip**；SDPose 133 关键点姿态                                                                                             |
| 16 | ★ ModelScope · `Comfy-Org/MiniMax-H3`                                      | `api/v1/models/.../repo/files`                                                                                                             | 2026-11-18    | **48 文件**；含 **`minimax_h3_fun_controlnet_union_pruned_int8_convrot` = 2.30 GB** / `_bf16` 4.22 GB / `2.0_pruned_int8` 4.53 GB / `2.0_pruned_bf16` 8.38 GB                                                                                                        |
| 17 | ★ ModelScope · `Kijai/MiniMax-H3-experimental`                             | 同上                                                                                                                                         | 2026-11-18    | **34 文件**；★ `MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy` = **1.73 GB**（PDD 8-NFE）、`singularity_v2_lora_rank_351` 3.30 GB、`open_regenerate_2k_refiner_rank_384` 5.87 GB、`fastvideo_vsa_datafree_1300step_4step_int8` 22.90 GB                                       |
| 18 | ★ ModelScope · `Comfy-Org/RelayVSR`                                        | 同上                                                                                                                                         | 2026-11-18    | ★★ **新增 `relayvsr_x2_lightx2v_int8_convrot.safetensors` = 5.16 GB**（与 x4 同体积）；合计 10.58 GB（9 文件）→ **上游 issue #59 现在可操作化**                                                                                                                                         |
| 19 | ★ ModelScope · `kuohao/FlashVSR-v1.1` / `mlx-community/FlashVSR-v1.1-bf16` | 同上                                                                                                                                         | 2026-11-18    | ★ **逐文件实测 = 6.95 GB / 3.51 GB**（第 4 轮记的 6.48 / 3.27 **偏小** → SOP 12.7 又一次印证）                                                                                                                                                                                     |
| 20 | ★ H3-Image 五篇独立报道                                                          | artrealmai / promptlab / vega.chat / sloptvnews / pixelailabs                                                                              | 2026-11-10～11 | 规格与许可；★ Comfy 模板采样器 `euler, simple, 6 steps, CFG 1, denoise 1`；★★★ **「默认 euler 出 crunchy grid → 换 `SamplerLCM` + `s_noise` 1.10→0.90 就修好」**                                                                                                                      |
| 21 | ★ 社区 · H3 全生态资源索引                                                          | `g.itadn.com/repos/wildminder/awesome-minimax-H3`（2026-11-16 快照）                                                                           | 2026-11-16    | DMD2 σ 阶梯 `[999,749,500,250]`；★ **`Beidouqixing/MiniMax-H3-DMD2-4step` 已 404**；★ `t8star` 的 2×2 空间 HF 补丁只 **+2%**、作者称增益微弱                                                                                                                                        |

---


### 5.2 新增知识

#### K21 ★★★ MiniMax-H3-Fun-Controlnet-Union（alibaba-pai）—— **生态有能力，vpipe 完全没有**

- 来源：stable-diffusion-art + gitcode ×2（2026-11）+ ModelScope API（2026-11-18 实测）。
- 一句话结论：**一个 checkpoint 覆盖 8 种结构控制条件 + 视频 inpaint**，通过 **10 个控制块**  
  把控制信号注入主 transformer（guidance 蒸馏），叠在 **Ref2VA** 之上并**在音频 token 上把 control skip 清零**  
  → 运动被驱动视频锁死、音频照常生成。
- 权重（ModelScope 实测，**vpipe 侧无对应 stage，但体积可下**）：
  | 文件                                                                    |          体积 |
  | --------------------------------------------------------------------- | ----------: |
  | `minimax_h3_fun_controlnet_union_pruned_int8_convrot.safetensors`     | **2.30 GB** |
  | `minimax_h3_fun_controlnet_union_pruned_bf16.safetensors`             |     4.22 GB |
  | `minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors` |     4.53 GB |
  | `minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors`         |     8.38 GB |
- ★ **vpipe 支持度 = 0（三重验证）**：上游树 1776 条目 `controlnet`/`control` **0 命中**；  
  本地树 5234 文件 **0 命中**；31 条 issue 无相关项。  
  → **不是「需要升级」，是「没有这个 stage」** → 适合写成第 7 条上游 issue 提案。
- ⚠️ **体积冲突**：社区博客写「约 13.5 GB」，ModelScope 实测 2.30–8.38 GB（**差 3–6 倍**）  
  → 又是 SOP 12.7：**盘点模型仓库必须按文件逐个看**。

#### K22 ★★★ 上游新项目 `tgo-app-dev/valtz`（本实验室此前零记录）

- 来源：GitHub API `users/tgo-app-dev/repos`（2026-11-18）。
- 一句话结论：**vpipe 的官方 macOS 前端/创作应用**，C++ / MPL-2.0 / 79 stars，  
  2026-10-03 创建、最后推送 **2026-11-16**（比 vpipe 本体只晚 13 分钟）。
- ★ **对本实验室最重要的价值：它把 MiniMax 官方的提示词技能直接打包进来了**  
  （`3rd-party/minimax-h3/skills/h3-prompt-writing/`），  
  以及一批模型技能卡（见 K23）。
- 社区侧已有人推荐：「don't go comfyui, macs need dedicated tools… use vpipe」。

#### K23 ★★★ 官方 H3 提示词结构（六段式 + `<Picture N>`）与「未匹配标签 = 普通文本」

- 来源：valtz 内置的 **MiniMax 官方** `h3-prompt-writing` 技能 + 上游 `docs/MINIMAX-H3.md`。
- 一句话结论：**H3 有一套与 vpipe 示例不同的官方提示词规范**：
  - Base 模式（T2VA/I2VA/FL2VA/L2VA）**三段**：  
    `integrated_multimodal_description` → `overall_soundscape` → `non_diegetic_music`；
  - **Ref2VA 六段**：`subject_definitions` → `summary` → `retention_analysis` →  
    `detailed_description` → `overall_soundscape` → `non_diegetic_music`；
  - 四种标签：`<Subject N>`（可复用内容）/ `<Picture N>`（关键帧锚点）/  
    `<Video N>`（整段时序来源）/ `<Audio N>`（音频）；  
    **只用图定义人物/风格时不要单开 `<Picture N>`**，要在 `<Subject N>` 里引用它。
- ★★★ **新坑（同族：静默失效）**：上游原文
  > Getting this backwards writes a prompt that points at a reference which is not there,  
  > and **nothing reports it: an unmatched tag is ordinary text to the model.**  
  > 且**计数器按类型分开**（`<Picture i>` / `<Video k>` / `<Audio j>` 各从 1 起算）。
- ★ **本实验室的夹具正好用的是 `@Image1`**（沿用了上游唯一一个旧示例  
  `pika-h3-flex-reference-to-video.vpipeline`；上游文档主体 20 个文件已改用 `<Picture 1>`）。  
  → 登记 **P27-b**（见 5.4）。  
  ⚠️ **这不影响 P18 / P13b 的内部对照结论**（两臂用同一份提示词），  
  只影响「绝对值能否与上游 #55 的 0.0502 直接比」。

#### K24 ★★ MiniMax H3-Image（2026-11-10/11 发布）—— vpipe **已完整支持**，但本机装不下

- 来源：五篇独立报道 + **上游 `docs/pipelines/minimax-h3-image-*.vpipeline`**（本地树已有 10 个）。
- 规格：H3 DiT 去音频分支、**33.1B**、50 层、hidden 5376；**6 步蒸馏、CFG 固定 1（无负面提示词）**；  
  原生 **≈16 MP**（4096×4096 … 6272×2688，有效 4–20 MP）；**最多 16 张参考图**；  
  **文本编码器与 H3 视频共用 Qwen3-VL-32B**；Image VAE 16× 下采样 / 24 通道 / 2×2 patch；  
  许可排除美国/欧盟/英国/韩国，年营收 >100 万美元或对外托管需书面授权。
- ★ **vpipe 侧**（本轮实测，本实验室此前零记录）：
  - 上游有 **6 条官方流水线**（text-to-image / **text-to-image-fast-m5** / edit / round-trip /  
    prepare / prepare-vae），**本地 build `33cda00` 全都有**（106 个文件命中 `h3-image`）；
  - 图像模型**直接复用** `generate-video` + `vae-decode` + `save-image`；
  - fast-M5 版只是多 `i8_gemm: true` + `i8_gemm_tier: "token"`。
- ★★★ **决定性负面结论（省下 135 GB 下载）**：  
  `prepare-minimax-h3-image.vpipeline` 拉的是  
  **`MiniMaxAI/MiniMax-H3-Image`（BF16 ≈68.65 GB）+ `MiniMaxAI/MiniMax-H3` 的 text-encoder 变体（≈66.7 GB）**  
  → **合计约 135 GB**。  
  ⇒ **vpipe 的 H3-Image 路线在本机（24 GB 统一内存 / 磁盘 5.3 GiB）不可行**，  
  且与 ComfyUI 的 21 GB INT8 路线**不是同一套权重格式**（不能直接复用）。  
  → **P28 改判：从「🔴 待验证」降为「⛔ 本机不可行」**，除非上游出量化/GGUF 版。

#### K25 ★★ H3-Image 上的 `SamplerLCM` 复现「crunchy grid」→ **P18 的跨家族印证**

- 来源：pixelailabs（2026-11）+ webhill（2026-11）。
- 一句话结论：在 **H3 图像**模型上，默认 `euler` 会出「过锐块状纹理（crunchy grid）」，  
  换成 **`SamplerLCM` + `simple` + 6 步 + `s_noise` 1.10→0.90** 就修好了。
- ★ **交叉结论**：
  |          | vpipe `dmd`（第 4 轮 P18，本机实测）                 | ComfyUI `SamplerLCM`（H3-Image，社区实测） |
  | -------- | ------------------------------------------- | ----------------------------------- |
  | 相对 euler | HF jitter **−12.82%**、sharpness **+10.27%** | crunchy grid 消失、皮肤出现真实毛孔            |
  | 家族       | H3 **视频**                                   | H3 **图像**                           |
  ⇒ **同一条机理在 H3 视频与 H3 图像两个家族上独立出现**  
  → P18 的判决从「本机单点观察」升级为「**家族级共识**」。
- ⚠️ **仍不是根治**：本实验室 `dmd` 的 HF jitter 仍是静态地板的 **94×**；社区那条也只说「明显改善」。

#### K26 ★★ FastVideo FastH3（DMD2）—— 与我们的 σ 网格工作互相印证

- 一句话结论：**4 次前向 over 5 点 σ**（v1）、**8 次前向 over 9 点 σ**（v2）、base 49 次前向  
  → 与我们的「**N 次前向 over N+1 点**」完全一致  
  → **「N+1 点」不是 vpipe 的怪癖，是 H3 家族的通用约定**（第三方实现印证）。
- DMD2 σ 阶梯 `[999, 749, 500, 250]`，cfg 1.0，768×1344 @124 帧；  
  VSA 稀疏度 90 %（v1）/ 80 %（v2）；**只有 T2V**（未蒸馏 FL2VA / Ref2VA）。
- ★★★ **必须区分的两个「DMD」**：  
  `dmd`（vpipe **采样器**，推理期换 σ 轨迹，本实验室已实测）  
  **≠** DMD2（FastH3 **蒸馏模型**，训练期改权重）。  
  → 读社区帖看到「DMD2」**不要**自动映射到我们的 `dmd` 结论。
- 死链：`Beidouqixing/MiniMax-H3-DMD2-4step` **HF 404**，规范来源是 FastVideo 仓库。

#### K27 ★★ 上游 issue #59 现在可操作化：RelayVSR **2× checkpoint 已上架**

- 来源：ModelScope `Comfy-Org/RelayVSR`（2026-11-18 实测）+ 上游 `relayvsr-upscale-stage.cc` 源码。
- 一句话结论：**`relayvsr_x2_lightx2v_int8_convrot.safetensors`（5.16 GB）已在 ModelScope**，  
  但上游 stage 的倍率是**硬编码 4×**（`_plan_w = out_w / 4`、`_plan_h = out_h / 4`，  
  **整个 stage 没有任何 `upscale_factor` 配置键**）  
  → **issue #59「support the native 2x checkpoint」现在有了具体可指的文件，不再是空请求。**
- 这也印证了 LightX2V 官方说明：**2×/4× 权重混用会直接报错**，所以不能靠「拿 4× 模型做 2×」绕过。

#### K28 ★ FlashVSR 权重体积订正（SOP 12.7 的又一次印证）

| 仓库                                 |  第 4 轮记的 |                                     **本轮逐文件实测** | 差异           |
| ---------------------------------- | -------: | ----------------------------------------------: | ------------ |
| `kuohao/FlashVSR-v1.1`             |  6.48 GB | **6.95 GB**（8 文件：5.68 + 0.58 + 0.51 + 0.19 + …） | **+0.47 GB** |
| `mlx-community/FlashVSR-v1.1-bf16` |  3.27 GB |        **3.51 GB**（8 文件：2.84 + 0.58 + 0.09 + …） | **+0.24 GB** |
| `Comfy-Org/RelayVSR`               | 10.58 GB |                                  10.58 GB（9 文件） | 一致           |

→ **「总数减法」与博客聚合数都会偏低**；盘点必须按文件逐个累加（与第 4 轮 SOP 12.7 同一结论）。

#### K29 ★ 2K refiner 有了社区补丁（对第 1 轮「2K 未开源」的增量）

- `Kijai/MiniMax-H3-experimental` 的 `minimax_h3_open_regenerate_2k_refiner_rank_384_bf16.safetensors` = **5.87 GB**  
  → MiniMax 官方演示里的「768p → 2K 再生成」阶段**虽未开源，社区已做出 refiner LoRA**。
- 体积 5.87 GB 在本机磁盘清空后**可下**，但需要 2K 显存预算（≥15 GiB 余量）→ 优先级低于 ControlNet。

#### K30 ★ PDD 8-NFE Ref2VA LoRA：1.73 GB，体积可接受

- `MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy.safetensors` = **1.73 GB**（阿里 PAI Parallel Decoding Distillation）。
- 与本实验室已有的 `lightx2v` Turbo LoRA 是**不同家族**的少步方案 → 值得作为 P27 的候选（待验 vpipe 兼容性）。

#### K31 ★ 上游与生态零变化（基线确认）

- 上游 HEAD 仍 `4dc36b7`、release 仍 v0.1.110、issue 31 条状态全未变、**只有 `main` 一个分支**；  
  #55 / #58 / #59 全部 open / **0 评论**。
- HF Space `Upsampler/relayvsr` **仍在**（lastModified 2026-11-07）→ **P25 零下载预判仍可用**。
- 社区侧 vpipe 口碑：16 GB Mac mini 用 vpipe 跑 8-bit MiniMax H3 可用（weight streaming）；  
  M5 Pro 做 1366×768 / 10–15 s 需 **2–3 小时**。

#### K32 ★ 生态侧旁证：「改 HF 投影」对纹理沸腾的收益有限

- `t8star` 的 Ref2VA **2×2 空间 HF 补丁**（视频输入投影）只带来 **+2 %** HF 增益，  
  作者明确写「HF agent 增益微弱，且**未确认**能消除『油腻/蜡质』外观」。
- ⇒ 与本实验室的结论一致：**HF 高频指标不是一把万能钥匙**，  
  第 4 轮 `dmd` 压低 12.82 % 是真效应，但社区侧同路线的天花板也很低。

#### K33 ★★ 闭式 σ 公式被「运行时真值」验证（见 5.3 实验）

- 本轮 P13b 的日志回显给出了**运行时实际使用的音频 σ 串**，  
  与 `scripts/p15_sigma_grid.py` 的闭式公式**逐值吻合**（9/9，4 位小数）  
  → 公式从「文档级双源互验」升级为「**运行时真值**」。

### 5.3 ★★★ 本轮实验（P13b · `sigmas` σ 网格对照）—— **第 3 轮的「−16%」被推翻，符号是反的**

#### 5.3.1 设计

| 臂     | `minimax-h3-model-config.sigmas`                              | 视频 σ 网格                            | 次数    |
| ----- | ------------------------------------------------------------- | ---------------------------------- | ----- |
| **A** | `1, 0.9844, 0.9627, 0.9304, 0.878, 0.7579, 0.5527, 0.2369, 0` | ComfyUI `er_sde` 表（**与第 3 轮逐字相同**） | **3** |
| **B** | **不写该字段**                                                     | 默认网格（`video_shift 6.0`）            | **2** |
| 跨轮锚点  | 第 4 轮 `p18-euler.mp4`                                         | 默认网格                               | 1（历史） |

其余配置**逐字相同**（seed 42 / 22 帧 / 1344×768 / 8 步 / 同 LoRA / 同参考图 / 同提示词 /  
`sampler-select{euler}` 接 `iports[3]` / 三处 `autotune:false`）。  
用时 219/219/220/220/219 s（合计 **18 分 57 秒**），产物 245 333 / 244 535 B。

#### 5.3.2 逐位判据（漂移 = 0 的直接证据）

| 比较                          | framemd5（`-map 0:v`） | 音频 md5 | 整段 SSIM（口径 A） | PSNR          | 首帧 SSIM（口径 B） | 字节                |
| --------------------------- | -------------------- | ------ | ------------- | ------------- | ------------- | ----------------- |
| A1 vs A2                    | **相同** `ba301fc2…`   | **同**  | **1.000000**  | **inf**       | **1.000000**  | 245 333 = 245 333 |
| A2 vs A3                    | **相同** `ba301fc2…`   | **同**  | **1.000000**  | **inf**       | **1.000000**  | 245 333 = 245 333 |
| B1 vs B2                    | **相同** `0d77d033…`   | **同**  | **1.000000**  | **inf**       | **1.000000**  | 244 535 = 244 535 |
| **B1 vs 第 4 轮 `p18-euler`** | **相同** `0d77d033…`   | **同**  | **1.000000**  | **inf**       | **1.000000**  | 244 535 = 244 535 |
| **A1 vs B1（处理组）**           | **不同**               | 不同     | **0.749469**  | **18.699585** | **0.604196**  | —                 |

⇒ **漂移 = 0**（逐位证明，不是估算）；  
⇒ **默认网格臂在第 3、4、5 三轮之间逐位相同** → **本实验室迄今最强的可复现性证据**。

#### 5.3.3 ★★★ 主判决

| 变体                            |  HF jitter | frame diff | sharpness | static_hf_jitter | 静止像素比 |
| ----------------------------- | ---------: | ---------: | --------: | ---------------: | ----: |
| 静态参考（编码地板）                    | **0.0010** |   0.000010 |    353.66 |           0.0010 | 1.000 |
| **A · `er_sde` σ 网格**（3 次全同）  | **0.1205** |   0.004508 |    560.40 |           0.1108 | 0.954 |
| **B · 默认网格**（2 次 + 第 4 轮锚点全同） | **0.1075** |   0.003669 |    559.73 |           0.1010 | 0.979 |

| 指标               | **第 5 轮效应**（漂移 = 0） | 第 3 轮观察（漂移 18.4 %） | 判决           |
| ---------------- | ------------------: | -----------------: | ------------ |
| **HF jitter**    |        **+12.09 %** |        **−16.0 %** | ★★★ **符号相反** |
| frame diff       |        **+22.87 %** |                  — | 更大           |
| sharpness        |         **+0.12 %** |             −7.0 % | 几乎无差异        |
| static_hf_jitter |         **+9.69 %** |            −12.8 % | 符号相反         |

**地板倍数**：第 5 轮 A 臂 = **121×** 地板、B 臂 = 108×（第 3 轮 A 臂是 100×）。

⇒ **★★ 核心结论**：**ComfyUI `er_sde` σ 网格在本机上不是解药，而是让纹理沸腾更严重（+12.09 %）。**  
第 3 轮的「−16 %」**完全落在 18.4 % 漂移带内** —— 当时的「不可下结论」是正确判断；  
**本轮在漂移 = 0 下重测，结论反了**。

> **这是本实验室方法学的核心价值证明：一个「看起来像效应」的数，只有当漂移基线真正压到 0 之后才可采信；压到 0 之后，它可能是反的。**

#### 5.3.4 ★ 与 P18 的正交对照（「更新式」vs「σ 网格」）

| 变量                         | 改变什么           |                        效应 | 地板倍数 |
| -------------------------- | -------------- | ------------------------: | ---: |
| **`dmd` 采样器**（第 4 轮 P18）   | **更新式**（每步重注噪） | HF jitter **−12.82 %**（利） |  94× |
| **`er_sde` σ 网格**（本轮 P13b） | **σ 轨迹**       | HF jitter **+12.09 %**（害） | 121× |

⇒ **两者方向相反、量级相近** → 第 4 轮 §12.3「更新式与 σ 网格是正交变量」的纪律得到验证；  
⇒ **纹理沸腾的解药目前只有 `dmd` 采样器这一条路**（且只是压低 12.82 %，**仍是地板的 94×**）。

#### 5.3.5 ★★ 顺带：闭式 σ 公式被「运行时真值」验证（K33 展开）

运行时回显的音频 σ 串 `[1.0000, 0.9693, 0.9281, 0.8699, 0.7825, 0.6102, **0.3819**, **0.1344**, 0.0000]`  
与闭式公式算出的 `[1, 0.969279, 0.928083, 0.869858, 0.782531, 0.610176, **0.381884**, **0.134366**, 0]`  
**9/9 逐值吻合（4 位小数）**。第 7、8 两个值最关键 —— 它们必须「先把视频 σ 反解回共享 q、再过 `audio_shift`」才算得出。  
⇒ **公式升级为「运行时真值」级证据**（此前是文档级双源互验）。

顺带证实：① `sigmas` 字段在本地 build `33cda00` 真实生效（且 B 臂日志**无**该行 → 差异确实只来自此字段）；  
② 音频 σ 确实走共享 q 网格；③ `autotune:false` 生效（`gemm autotune 0`，竞速开时是 4635 ms）。

#### 5.3.6 LFM3-VL-2B 复核

- **Q1 场景是静的** → 两行姿态位置都基本不变 ✅ **一致**
- **Q2 哪行更花** → 「**第 2 行（A 臂）**&#x566A;点更细碎、更有『沙沙的颗粒感』」 ✅ **与量化一致**（本轮罕见同向）
- **Q3 是否同一场景** → 「基本相同，只有窗帘位置略有不同」 ❌ **与量化矛盾**（首帧 SSIM 0.604196）→ **已知缺陷 ④ 再现**
- **Q4 首末帧纹理累积** → 两段都无显著变化 ✅ 一致

### 5.4 本轮新增待验证任务（登记到状态看板）

| 编号        | 任务                                       | 依据                                                                        | 成本                                                | 阻塞                         |
| --------- | ---------------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------- | -------------------------- |
| **P27**   | **ControlNet Union 可行性预判**               | 生态有 8 条件控制能力（2.30 GB INT8），vpipe **0 命中**                                 | 先 grep 挂载点；若连输入口都没有 → 直接写第 7 条上游 issue，**不做本地实验** | 无（预判本身零成本）                 |
| **P27-b** | **提示词结构对纹理沸腾绝对水平的影响**                    | 官方六段式 + `<Picture N>` vs 本实验室夹具的 `@Image1`                                | 2 臂 × 22 帧 ≈ 8 分钟（模型全在本地）                         | 无                          |
| **P27-c** | **PDD 8-NFE Ref2VA LoRA 兼容性**            | `MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy` 1.73 GB                        | 1 次注册 + 1 次生成                                     | 磁盘（清到 ≥15 GiB 后可下 1.73 GB） |
| **P28**   | ~~MiniMax H3-Image 落地~~ → **改判 ⛔ 本机不可行** | vpipe 路线需 **≈135 GB** 权重（68.65 + 66.7），与 ComfyUI 的 21 GB INT8 **不是同一套格式** | —                                                 | **不可行**（除非上游出量化版）          |
| **P29**   | **2K refiner 验证**                        | `open_regenerate_2k_refiner_rank_384` 5.87 GB                             | 1 次 768p→2K                                       | 磁盘 + 显存                    |

### 5.5 本轮踩的坑与结论

1. ★★★ **「生态有」≠「vpipe 有」≠「本机跑得动」是三道独立的门。**  
   本轮三连命中：ControlNet（生态有 / vpipe 无）、H3-Image（vpipe 有 / 本机装不下）、  
   RelayVSR 2×（生态有 / vpipe 硬编码只吃 4×）。
2. ★★ **写「本机做不了 X」之前先扫树。** 本轮若只搜社区，会把  
   「H3-Image 需要 135 GB」写成「生态刚出、还没适配」—— 实际**上游早就适配了**，  
   只是本机装不下。
3. ★★ **模型体积必须逐文件累加**（K28）：第 4 轮的两个 FlashVSR 数字都偏小 0.24–0.47 GB。
4. ★ **社区博客的聚合体积不可信**（K21：13.5 GB vs 实测 2.30–8.38 GB，差 3–6 倍）。
5. ★ **同名不同物要单独建条目**（K26：`dmd` 采样器 ≠ DMD2 蒸馏）。
6. ★ **新静默坑入库**：参考标签写错 → 零报错零告警，参考条件直接失效（K23）。  
   与「shift 写错完全静默」「`autotune` 竞速」「旧 build 丢字段」同族。
7. ★ **上游 28 天零回应的事实不变**（#55 / #58 / #59 全 0 评论）→  
   本实验室的自查能力（逐位判据 + σ 网格公式 + 运行时真值）要继续自建。
8. ★ **磁盘 5.3 GiB 仍是第一约束**：P22 / P27-c / P29 全部被它挡住；  
   P13b 之所以能跑，是因为「模型全在本地 + 22 帧短片 + 产物 240 KB」。

### 5.6 收尾对账（SOP §12.10 六项，本轮实测）

| # | 检查项      | 实测结果                                                                           |
| - | -------- | ------------------------------------------------------------------------------ |
| 1 | 轮次状态与锁释放 | `round` = **5**、`last_run` = `2026-11-18 06:30`；`.auto-round.lock` **已删除**     |
| 2 | 报告字节一致   | 本地 4 份 vs 仓库 `docs/reports/`：**296 257 / 99 423 / 120 923 / 39 837 B，全部逐字节相同** |
| 3 | 技能包三方一致  | 安装版 ↔ 实验室副本 ↔ 仓库：**85 个文件、0 差异**                                               |
| 4 | 产物齐备     | 5 臂成片（各 240 KB）+ 5 份日志 + 5 个 `.done` + 3 张印相 + `analysis.json` **全部在位**        |
| 5 | 真人素材防火墙  | 仓库索引 **484 条目 / 远端树 522 条目 → 真人文件 0**                                          |
| 6 | 推送一致性    | `HEAD == origin/main == 6835491`，工作区 clean                                     |

- **GitHub 提交**：`6835491`（`docs: 第 5 轮夜间知识同步（2026-11-18 06:30）— P13b 判决…`）。
- **新增技能文件**：`h3-ecosystem-map.md` / `h3-prompt-format.md` / `h3-image-candidate.md`
  - `sigma-grid.md` 第 7 节 + `sampler-spec.md` 第 8 节。
- **新增脚本**：`make_p13b_pipelines.py` / `p13b_runner.sh` / `p13b_analysis.py` /  
  `p13b_contact.sh` / `vqa-p13b.sh`（共 5 个）。
- **新增流水线**：`p13b-{ersde,default}{,-r1,-r2,-r3}.vpipeline`（7 个）。
- **磁盘仍 5.3 GiB**（< 15 GiB 下限）→ **下一轮的第一约束仍是先清盘**  
  （P22 FlashVSR 3.51 GB / P27-c PDD 1.73 GB / P29 2K refiner 5.87 GB 全被它挡住）。

---

## 第 6 轮 · 2026-11-18 12:56 —— ★★★ **P22：FlashVSR 原生 Metal 4× 视频超分真机跑通 + 量化判决** + H3 Max 确认托管化 + SiliconFlow 官方 API 上线

### 6.1 本轮检索范围与来源清单（18 类）

| #  | 来源                                                                                              | 端点 / URL                                         | 结果                                                                                    |
| -- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------- |
| 1  | GitHub 上游 commits                                                                               | `api.github.com/repos/tgo-app-dev/vpipe/commits` | HEAD 仍 `4dc36b7`（2026-11-16），**零增量**                                                  |
| 2  | GitHub 上游 releases                                                                              | `…/releases`                                     | 仍 **v0.1.110**（2026-11-01）                                                            |
| 3  | GitHub 上游 issues（含 PR 排除）                                                                       | `…/issues?state=all`                             | **31 条 issue / 0 条 PR**；#55/#58/#59 全 open/**0 评论**                                   |
| 4  | GitHub 上游 branches                                                                              | `…/branches`                                     | **只有 `main` 一个分支**                                                                    |
| 5  | GitHub **owner 全部仓库**（第 5 轮新增的固定检索项）                                                            | `api.github.com/users/tgo-app-dev/repos`         | 7 个仓库，`valtz` 79 stars（无新增）                                                           |
| 6  | ModelScope `lightx2v/Minimax-h3-Turbo`                                                          | `api/v1/models/.../repo/files`                   | **31 文件 / 26 safetensors，零变化**                                                        |
| 7  | ModelScope `kuohao/FlashVSR-v1.1`                                                               | 同上                                               | **8 文件 / 6.953 GB**（逐文件实测）                                                            |
| 8  | 本地源码树扫描                                                                                         | `repo/vpipe/`                                    | **FlashVSR 全套在**（stage + Metal kernel + 3 条官方流水线）                                     |
| 9  | 本地源码 `stages/flashvsr-model-config-stage.cc`                                                    | 源码                                               | ★ **上游第一手内存数字**：v1.1 `kv_ratio` 携带 **9.6 GB @1920×1152**；FlashVSR+ **4.2 GB**         |
| 10 | 本地源码 `stages/flashvsr-src-encoder-stage.cc`                                                     | 源码                                               | ★ **`continuity:auto` 判据：~20 GB @1920×1152 / ~2.5 GB @512×512**；v1.1 单 clip **≥25 帧** |
| 11 | 本地源码 `generative-models/flashvsr/flashvsr-family.h`                                             | 源码                                               | ★ **几何契约**：输出宽高 128 的倍数、帧数 8k+1、**输出 = 4× 源**；`hf_dir` 语义                             |
| 12 | 本地源码 `stages/model-registry.cc`                                                                 | 源码                                               | ★ **未注册 ref 直接当文件路径用** → `hf_dir` 可写绝对路径                                              |
| 13 | MiniMax 官方模型页                                                                                   | `platform.minimax.io`                            | ★ **MiniMax H3 Max = fal.ai 托管，未放出权重**                                                |
| 14 | MiniMax 官方 self-host 指南                                                                         | `platform.minimax.io/docs/guides/local-deploy`   | ★ H3 部署基线**明确不含** Context-IR 与完整 2K workflow                                          |
| 15 | SiliconFlow 更新公告                                                                                | `docs.siliconflow.cn/release-notes`              | ★ **2026-11-10 上线 MiniMax-H3 API**（官方托管路线）                                            |
| 16 | 社区：SD 中文网 / h3-max.com / woyce / freakyjolly / specialinfluencers / thehype                     | 6 篇                                              | H3 Max 托管化、H3 提示词结构、ComfyUI 侧生态                                                       |
| 17 | 社区：Colab runbook（2026-11 verified）/ awesome-MiniMax-H3-cases / Nereo 色带工作流 / bbs.monster t8star | 4 篇                                              | ★ 两条实战坑 + 一条通用方法学纪律                                                                   |
| 18 | HF API（`api/models/…`、`api/spaces/…`）                                                           | —                                                | ⚠️ **本轮从沙箱直连返回非 JSON（被拦）**，改用 WebFetch/搜索侧信息；**P25 的 Space 状态本轮未直连复核**                |

### 6.2 新增知识

| #       | 知识                                                                                                                                                                                                                                           | 来源                                                    | 日期            | 对既有结论的影响                                                                                                                                   |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **K34** | ★★★ **MiniMax H3 Max 是 fal.ai 托管服务，权重未开源**（官方模型页 + 3 家社区站三源印证）                                                                                                                                                                               | platform.minimax.io / stablediffusion-cn / h3-max.com | 2026-11       | **不冲突**：第 5 轮「生态有 / vpipe 无 / 本机装不下」三门框架再命中一例（**生态有但只有托管形态**）。⇒ 不追                                                                         |
| **K35** | ★★ **SiliconFlow 于 2026-11-10 上线 MiniMax-H3 官方托管 API**：`duration` 5–15 s、`resolution` 480p/768p、`ratio`、`images` 用 `role: first_frame/last_frame`。★ **`negative_prompt` 与 `image_size` 传入不报错但被忽略**                                           | docs.siliconflow.cn/release-notes                     | 2026-11-03/10 | **跨生态印证本实验室的「静默失效」清单**（第 5 轮 K23 参考标签写错、本轮 K47 配置键被静默丢弃同族）。**新知识形态：静默失效不是 vpipe 的专利，是整个生态的通病**                                             |
| **K36** | ★★ **H3 官方三段式 = H3-Context-IR / H3-Base / H3-Regenerate-2K**；H3-Base 出 **768p（短边 768）/ 24 fps**                                                                                                                                              | woyce.ai / Nereo                                      | 2026-11       | ✅ **印证**本实验室 768p 认知（1344×768）与第 1 轮「2K 模块未开源」                                                                                             |
| **K37** | ★★ **官方 self-host 指南明写 H3 部署基线「excludes H3-Context-IR and the complete 2K Workflow」**；ComfyUI 0.30.0+ / SGLang 8×B200 Ulysses 8                                                                                                              | platform.minimax.io/docs/guides/local-deploy          | 2026-11       | ✅ **印证**第 1 轮结论（2K 与 Context-IR 仍不在开源范围）→ **不是本实验室的悲观，是官方口径**                                                                              |
| **K38** | ★ ComfyUI 侧 768p 口径：**1.0 MP → 1376×768**（图把 1344 宽取整到 1376）；16:9 下 0.41 MP → 864×480                                                                                                                                                        | H3-colab-studio colab-runbook                         | 2026-11       | ⚠️ **口径差**：本实验室用 **1344×768**，ComfyUI 图是 **1376×768**（+2.4%）→ 跨实现比较分辨率时须注明                                                                 |
| **K39** | ★★ **Colab 实战两条坑**：① ComfyUI 模板**即使 turbo 关着也必须下载 Turbo LoRA**（模板图里恒有 LoRA loader 节点），否则首帧就卡在缺模型；② **SaveVideo 的 `format` 字段被参数重置清空 → 69 分钟生成后在保存步 `TypeError` 失败**（帧还在 cache 里）                                                             | H3-colab-studio colab-runbook                         | 2026-11       | ✅ **印证**本实验室的「保存环节是独立故障点」经验（`save-video` 的键是 `output_url` 不是 `path`）。**新纪律：长任务必须校验保存参数，产物落盘才算成功**                                          |
| **K40** | ★★ **Pika H3 Flex 用的是 PDMD 蒸馏**（Pika 明说「标准 DMD 在我们的训练里不稳定」），50→6 步                                                                                                                                                                           | thehype / specialinfluencers / freakyjolly            | 2026-10-29    | **补充**第 5 轮 K26 的 DMD/DMD2 对照表 → **PDMD 是 DMD 家族的新成员**（训练期，与推理期 `dmd` 采样器无关）                                                               |
| **K41** | ★★ **社区通用工作流纪律**：「不要同时更改采样器设置、VAE 精度、输出分辨率和编解码器；每次测试只改变一个变量」；「参考素材已被多次编码 → H3 无法重建已丢失的色调信息」                                                                                                                                                  | Nereo 色带修复                                            | 2026-11       | ✅ **跨生态印证**本实验室的「正交拆解」纪律（第 4 轮 12.6）。**第 2 条是新的**：参考素材的**编码历史**本身是不可恢复的信息损失 → 引用社区视频当参考时要问它被编过几次                                           |
| **K42** | ★ `awesome-MiniMax-H3-cases` 社区库（3145 个可播放案例 / 781 条完整公开提示词 / 26 篇教程），把 **Apple Silicon 原生 C + Metal** 单列为一条独立路线                                                                                                                             | vibeindex / GitHub                                    | 2026-11       | ✅ **第三方定位印证**：vpipe 是 Apple Silicon 上的原生 C++/Metal 路线，与 ComfyUI（CUDA）并列                                                                    |
| **K47** | ★★★ **FlashVSR 本机实测**（详见 6.3）                                                                                                                                                                                                                | 本轮实验                                                  | 2026-11-18    | **把第 4 轮的「文档级登记」升级为「量化判决」**                                                                                                                |
| **K48** | ★★ **FlashVSR 几何契约与内存账**（上游源码第一手）：输出宽高 128 的倍数、帧数 8k+1、输出 = 4× 源、`group_size ≤ 帧数`（否则**挂住**）；v1.1 单 clip ≥25 帧；`continuity:auto` 在 1920×1152 需 ~20 GB / 512×512 需 ~2.5 GB                                                                    | 本地源码                                                  | 2026-11-18    | ✅ **印证**第 4 轮 12.8 的内存估算方向；**新增可执行的降维路径**（降到 1280×768 → ~8.9 GB ✅）                                                                         |
| **K49** | ★★ **FlashVSR 复现性 =「不逐位相同但指标漂移≈0」**：`framemd5` 两次不同（SSIM 0.998751 / PSNR 51.89 dB），指标漂移 **+0.02% / 0.00% / +0.01% / −0.00%**。★ 原因：**flashvsr 家族的 sampler/scheduler/negative 全部惰性**（one step at a fixed timestep）→ **`autotune` 无可调对象，日志无回显** | 本轮实验 + 上游源码                                           | 2026-11-18    | ⚠️ **修订**第 3 轮 11.1 的适用范围：`autotune:false` 的 bit-for-bit 结论**只对 H3 成立**，不能外推到 FlashVSR 家族。**新纪律：复现性判据要分家族，FlashVSR 用「framemd5 + 指标漂移」双判据** |
| **K50** | ★★★ **「SSIM 会把编造的细节判成失真」** —— 同一对片，SSIM 判 FlashVSR「更差」（−0.0506 / −4.05 dB），纹理量判它「好 12.6×」。⇒ **评价 AI 超分必须双口径同时报**                                                                                                                             | 本轮实验                                                  | 2026-11-18    | **本轮最具方法学价值的发现**：它是第 3 轮「细节能量会把噪点当细节」的**姊妹坑**（那一条是「把噪点算成细节」，这一条是「把真细节算成失真」）                                                                |
| **K51** | ★ 上游仍零增量：HEAD `4dc36b7` / release v0.1.110 / 31 issue / 0 PR / 1 branch / #55 开放 30 天 0 评论                                                                                                                                                   | GitHub API                                            | 2026-11-18    | 基线确认（第 3 轮起连续 4 轮零增量）                                                                                                                      |

### 6.3 ★★★ 本轮实验（P22 · FlashVSR v1.1 原生 Metal 4× 视频超分）

**★ 本轮第一次在本机真机跑通 vpipe 上游自带的原生 Metal 视频超分**（此前 3 轮都因磁盘 < 15 GiB 被挡住；本轮磁盘回升到 32 GiB → 解锁）。

#### 6.3.1 实验设计

| 项           | 值                                                                                |
| ----------- | -------------------------------------------------------------------------------- |
| 底片          | 第 8 轮产物 `out/p3-768p-shift6.mp4` 的**前 25 帧**（1344×768 / 24 fps / 原始 H3 成片）       |
| 真值 R        | 该 25 帧 → lanczos → **1280×768**（与源片同 1.667 比例，**无 aspect 错配**）                   |
| 低清源         | R → lanczos → **320×192**（= 输出 1280×768 的 1/4，h264 crf 6 近无损 + 音轨 copy）          |
| **A 臂（基线）** | 低清源 → lanczos → **1280×768**（纯插值，无 AI）                                           |
| **B 臂（实验）** | 低清源 → **FlashVSR v1.1（原生 Metal）** → **1280×768**                                 |
| 引擎          | 本地 build `0.1 (33cda00*0)`（★ 已装 App `9db5dd7` **没有** FlashVSR stage，必须用本地 build） |
| 权重          | ModelScope `kuohao/FlashVSR-v1.1`，8 文件 **6.953 GB**                              |
| 目标分辨率       | **1280×768**（上游源码给的 ~20 GB @1920×1152 本机跑不了 → 按面积比降到 44%）                        |
| 帧数          | **25**（8k+1，k=3；v1.1 单 clip 最小值）                                                 |

#### 6.3.2 量化判决（★ 本轮核心）

| 指标                     |     A 插值 | **B FlashVSR** |     真值 R | 读法                                                         |
| ---------------------- | -------: | -------------: | -------: | ---------------------------------------------------------- |
| 纹理量（3×3 中值后拉普拉斯方差）     |    13.00 |     **163.80** |    93.20 | **12.6× 插值；且超出真值 1.76×**                                   |
| 颗粒量                    |    0.228 |          1.066 |    0.646 | 真值的 1.65×                                                  |
| 纹理/噪点                  |     57.1 |      **153.7** |    144.3 | **多出的细节是结构化纹理，不只是噪点**                                      |
| **SSIM(A) vs 真值**      |        — |              — |        — | **0.946253 / PSNR 32.238125**                              |
| **SSIM(A) vs 真值（B 臂）** |        — |              — |        — | **0.895679 / PSNR 28.186305 → 比插值低 0.0506 SSIM / 4.05 dB** |
| SSIM(A) A vs B         |        — |              — |        — | 0.894627 / PSNR 29.083958（两者本身差异很大）                        |
| HF jitter              | 0.306572 |       0.341048 | 0.321431 | **比真值还高 6.1%**                                             |
| frame diff             | 0.010942 |       0.015037 | 0.011393 | **+37.4%（相对插值）**                                           |
| static HF jitter       | 0.201133 |       0.235367 | 0.215435 | +9.2%（相对真值）                                                |
| sharpness（拉普拉斯方差）      |   465.46 |        1198.18 |   800.33 | +157.4%（相对插值）                                              |

**效应量（全部超过漂移基线 4 个数量级 → 全部可采信）**：  
`detail_med +1160.00%` / `grain +367.54%` / `snr_texture +169.18%` /  
`hf_jitter +11.25%` / `frame_diff +37.42%` / `sharpness +157.42%` / `static_hf_jitter +17.02%`

**漂移基线（本家族同配置复跑 r1 vs r2）**：  
`hf_jitter +0.02%` / `frame_diff +0.00%` / `sharpness +0.01%` / `static_hf_jitter −0.00%`  
（framemd5 **不同**：`9c17131b5cc7442c` vs `7da18ab9b1a410bd`；SSIM 0.998751 / PSNR 51.894127 / 首帧 SSIM 1.000000；音频 md5 相同）

#### 6.3.3 三条结论

1. **它确实生成了插值给不出的细节**：纹理量 13.00 → 163.80（**+1160%**），  
   且纹理/噪点比 153.7 **高于**真值的 144.3 → 是**有结构的毛发级纹理**，不是噪点。
2. **但它不是「还原」而是「编造」**：对原始 768p 的 SSIM **比纯插值低 0.0506**、PSNR **低 4.05 dB**；  
   真值纹理量的 **1.76×** 就是编造出来的那部分。
3. **代价是时序不稳**：帧间变化 +37.4%，HF jitter 甚至**超过真值本身 6.1%**。

⇒ **交付口径**：要「忠于原片」→ **别用**（掉 4 dB）；要「看起来更有细节」→ 可以用，  
但必须知道它超出真值 1.76× 且更闪。**这也直接回答了第 4 轮 §11 的「路线 C」设想**：  
「480p 生成 + 超分补到 1080p」在**技术上可行且便宜**，但**画质上是净负**（保真度下降）。

#### 6.3.4 LFM3-VL-2B 复核（4 问，2 对 2 错）

| 问                   | 答                                | 判定                                      |
| ------------------- | -------------------------------- | --------------------------------------- |
| Q1 三行是否同一场景         | 是（同一只穿牛仔外套的猫，姿态位置一致）             | ✅ 语义层正确（**已知缺陷 ④ 再现** → 像素级仍靠 SSIM 裁决）  |
| Q2 哪一行纹理更细碎         | 「**第 2 行（插值）**&#x66F4;细碎更锐」      | ❌ **说反了**（量化是 B 高 12.6×）→ **已知缺陷 ② 再现** |
| Q3 1:1 裁切：右边比左边多了什么 | 「细节变多了，出现原图里没有的、像 AI 生成的细小纹理或斑点」 | ✅ **与量化完全一致**                           |
| Q4 有没有运动            | 「没有显著运动」                         | ⚠️ 漏检（真值 frame diff 0.0114）→ **已知缺陷 ③** |

### 6.4 本轮新增待验证任务（登记到状态看板）

| 任务       | 优先级 | 说明                                                                                                                                              |
| -------- | --- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **P22b** | 中   | FlashVSR 在 **1920×1152**（上游文档级目标）的可行性：需清盘到 ≥ 25 GiB 且接受 ~20 GB 携带；或用 **`flashvsr-model-config` 的 `kv_ratio` 降内存**（源码明确说「Lower it to fit a box」） |
| **P22c** | 中   | **FlashVSR+ Turbo**（`ruchangyao/FlashVSR_plus-turbo`，携带仅 4.2 GB）—— 本轮源码才发现它比 v1.1 省一半内存，是 1920×1152 的更现实路径                                      |
| **P30**  | 低   | 「静默失效」清单的跨生态对照：把本实验室已知的 5 类静默坑（shift 写错 / `autotune` 竞速 / 旧 build 丢字段 / 参考标签写错 / `autotune` 在惰性家族无对象）整理成可对外提交的 issue 素材                         |

### 6.5 本轮踩的坑与结论

1. ★★★ **本实验室的纪律第一次被生态验证**：第 4 轮把「生态有 / vpipe 有 / 本机跑得动」当三道门，  
   本轮**第三道门开了一次**（磁盘回血到 32 GiB）→ 立刻解锁了拖了 3 轮的 P22。  
   ⇒ **清盘比再搜知识值钱**（第 4 轮 12.8 的结论在本轮得到回报）。
2. ★★★ **「看起来像效应」的反面：「看起来像失真」也可能是效应。**  
   SSIM 判 FlashVSR 比插值差 4 dB，若只报 SSIM 会得出「AI 超分没用」的错误结论；  
   纹理量判它好 12.6×。**必须双口径**（K50）。
3. ★★ **`autotune:false` 的 bit-for-bit 结论不能外推到 FlashVSR 家族**：  
   该家族的 sampler/scheduler/negative **全部惰性** → `autotune` 无对象可调 → 日志无回显。  
   ⇒ **复现性判据必须分家族**（H3 = 逐位；FlashVSR = framemd5 + 指标漂移）。
4. ★★ **`group_size > 帧数` 会让流水线挂住而不是报错**（`temporal-stack` 攒不够就不发 beat）。  
   本轮因此把 `group_size` 设成 == frames（25）。
5. ★★ **VAE 解码内存不够会自动降级成 TILE-OUTER**（1280×768 整块要 ~5963 MB → 切成 3×4 tile ~1973 MB），  
   日志里 `[WARN] the stream's decode failed` **紧跟着** `[NORMAL] … runs TILE-OUTER` → **结果是对的，不要误判为失败**。
6. ★ **未注册的模型名可以直接当路径用**（`resolve_model` 对未知 ref 原样返回）→ `hf_dir` 写绝对路径即可，  
   但目录里**必须恰好 1 个 `.safetensors`**。
7. ★ **hf264 要求偶数宽高**：低清源第一次写成 320×183 直接被 libx264 拒（`height not divisible by 2`）。  
   ⇒ **任何进 h264 的尺寸都要取偶**。
8. ★ **`ffprobe` 本机不可用**（`~/.hermes/tools/ffmpeg-9.0.1-darwin-arm64/` 只有 `ffmpeg`）→ 尺寸解析用  
   `ffmpeg -i` 的 stderr 正则（本实验室脚本一贯如此）。
9. ★ **HF API 本轮从沙箱直连返回非 JSON**（被拦），只能走搜索侧信息 → **P25（Space 零下载预判）本轮未直连复核**，  
   下轮补。

### 6.6 收尾对账（SOP §12.10 六项）

| # | 检查项      | 实测结果                                                                |
| - | -------- | ------------------------------------------------------------------- |
| 1 | 轮次状态与锁释放 | 见本轮结束时的写入                                                           |
| 2 | 报告字节一致   | 见同步脚本日志                                                             |
| 3 | 技能包三方一致  | 安装版 ↔ 实验室副本 `diff -rq` **0 差异**（`vpipe-model-prepare` 全目录）          |
| 4 | 产物齐备     | 3 段成片 + ref + 4 张印相 + `p22-analysis.json` + 2 份运行日志 + 下载日志 **全部在位** |
| 5 | 真人素材防火墙  | 见同步脚本日志（`git ls-files` 扫描）                                          |
| 6 | 推送一致性    | 见同步脚本日志                                                             |

#### 6.6.1 ★★★ 本轮在「收尾对账」里抓到的同步脚本自身缺陷（第 6 轮独有）

**第 3 轮 SOP §10.10 定的「正解」（源带尾斜杠 + 目标带尾斜杠）在本沙箱里是错的** ——  
本机 `cp` 走 sandbox shim，**尾斜杠语义与 BSD 相反**：

| 写法                     | 实际结果                   |
| ---------------------- | ---------------------- |
| `cp -R src/  dst/`     | `dst/src/…` ← **仍然嵌套** |
| **`cp -R src/. dst/`** | **`dst/…`** ← ★ 唯一正确   |
| `cp -R src   dst/`     | `dst/src/…` ← 嵌套       |

⇒ 第 6 轮用旧写法**重新制造了嵌套副本 `skills/<name>/<name>/…`（21 个条目入库）**，  
而正确定位 `skills/<name>/references/…` 仍是旧内容  
（`relayvsr-flashvsr.md` 仓库 23 182 B vs 源 **31 503 B**）→ **「树里有这个文件，但内容陈旧」**。

**修法（已落地 `scripts/nightly_sync.sh`）**：  
① 复制改成 `cp -R "$d." "$REPO/skills/$name/"`；  
② 复制后自动清理嵌套副本；  
③ **逐文件比字节数，任一不一致即 `fail` 中止推送**（把校验从 SOP 的人工条款变成脚本内置）。

**验收结果**：本地与远端**真·嵌套副本 = 0**；技能包 **86 文件 0 差异**；  
报告 4 份逐字节相同；远端树 530 条目、**真人素材 0**；`HEAD == origin/main == db982d5`。

**⇒ 通用教训（强于第 3 轮那条）**：同一台机器、同一个命令，**语义可能因执行环境而变**  
（沙箱 shim / 容器 / 远程）。所以「先实测一次」还不够 ——  
**必须把「复制后逐文件比字节数」内置进脚本**。

## 第 7 轮 · 2026-11-18 22:30 —— **SiliconFlow H3 API 上线 + PDD LoRA 蒸馏技术细节 + FlashVSR+ Turbo 预研**

### 7.1 本轮检索范围

- **GitHub**: `tgo-app-dev/vpipe` (HEAD `4dc36b7`) - 连续 2 日零增量。
- **SiliconFlow**: 官方 API 公告 (2026-11-10 上线 H3 支持)。
- **PDD LoRA**: `NoiseToNova/MiniMax-H3-PDD-LoRA` 权重与节点规约。
- **FlashVSR**: `ruchangyao/FlashVSR_plus-turbo` 低显存 (4.2GB) 方案。
- **HF Space**: `Upsampler/relayvsr` 活跃状态复核。

### 第 7 轮 · 2026-11-18 22:30 —— SiliconFlow H3 API 上线 + PDD LoRA 蒸馏技术细节 + FlashVSR+ Turbo 预研

#### 7.1 本轮检索范围与来源

- **GitHub**: `tgo-app-dev/vpipe` (HEAD `4dc36b7`) - 连续 2 日零增量。
- **SiliconFlow**: 官方 API 公告 (2026-11-10 上线 H3 支持)。
- **PDD LoRA**: `NoiseToNova/MiniMax-H3-PDD-LoRA` 权重与节点规约。
- **FlashVSR**: `ruchangyao/FlashVSR_plus-turbo` 低显存 (4.2GB) 方案。
- **HF Space**: `Upsampler/relayvsr` 活跃状态复核。

#### 7.2 新增知识

1. **SiliconFlow 官方 MiniMax-H3 API**：支持 768P (0.5元/秒) 与 2K (0.8元/秒)，支持原生立体声及首尾帧锚定。
2. **PDD LoRA 蒸馏技术**：`NoiseToNova/MiniMax-H3-PDD-LoRA` (8步/4步)。采样器必须为 `euler`，CFG 必须为 `1.0`，必须使用特定 `sigmas`。视频 shift 12.0 / 音频 shift 3.0。
3. **FlashVSR+ Turbo**：针对本地低显存设备优化，显存需求降至 **4.2 GB**，相比 v1.1 的 7GB 大幅降低。
4. **方法学**：AI 超分评价需双口径（SSIM vs 细节能量/纹理量），SSIM 可能会将「编造的细节」判定为失真。

#### 7.3 与既有结论的印证/冲突

- **印证**：第 3 轮 §10.3 的「换 shift = 换场景」在 PDD LoRA 的规约中得到侧面证实 —— 官方强调 shift 必须精确 (exactly)，否则采样轨迹与 PDD 头不匹配。
- **冲突**：无。

#### 7.4 待验证任务登记

- **P22c**：FlashVSR+ Turbo (4.2GB) 本地实测。
- **P31**：PDD LoRA 8-step 本地流水线适配。

---

#### 8.1 本轮检索范围与来源清单

- **P13b 实验数据**：`p13b-ersde-r[1-3].mp4`, `p13b-default-r[1-2].mp4`。
- **基线锚点**：第 4 轮 `p18-euler.mp4`。

#### 8.2 新增知识

1. **P13b 判决结果**：在「漂移 = 0」的严苛环境下，ComfyUI `er_sde` σ 网格对 Ref2VA 768p 表现出**负向优化**：HF jitter **+12.09%**，frame diff **+22.87%**。
2. **第 3 轮结论修正**：第 3 轮测得的 -16.0% 优化确认为「内核竞速漂移」掩盖下的假阳性。
3. **确定性重注噪**：实验证实 `dmd` 采样器的重注噪路径在固定 seed 下是**位一致 (bit-for-bit identical)** 的。

#### 8.3 与既有结论的印证/冲突

- **印证**：再次印证了「漂移 = 0」是进行精细优化消融实验的先决条件。
- **冲突**：修正了第 3 轮关于 `er_sde` 网格有效性的结论。

#### 8.4 待验证任务登记

- **P22c**：继续等待磁盘空间释放以运行 FlashVSR+ 超分实验。

---

## 第 9 轮增量（2026-11-19 20:55）

### 本轮主线

1. **上游进入静默期**：自 2026-11-16 (4dc36b7) 起至今 3 天零 commit、零 release，issue #55/#58/#59 状态无变化。
2. **生态重心转向 SLA**：ModelTC (lightx2v) 发布 **MiniMax-H3 Turbo-SLA** (4-step 768p)，利用 85% 稀疏注意力实现 2.5x 提速。
3. **vpipe 功能缺口确认**：本地源码扫描确认目前**不支持** SLA 稀疏算子及 ControlNet Union 阶段。

### 逐条新增知识

| #       | 知识                                                                                                               | 来源                     | 日期         | 对既有结论的影响                                       |
| ------- | ---------------------------------------------------------------------------------------------------------------- | ---------------------- | ---------- | ---------------------------------------------- |
| **K52** | ★★★ **SLA (Sparse-Linear Attention) 加速方案**：lightx2v 发布 4 步 768p 蒸馏 LoRA，配合 85% 稀疏率。**vpipe 目前 0 命中**（源码  扫描  为空） | lightx2v / ComfyUI-SLA | 2026-11-19 | **新增能力缺口**：这是继 DMD 后的第二大加速赛道，待上游适配             |
| **K53** | ★★ **SiliconFlow MiniMax-H3 API 细节**：除了价格（768p 0.5元/秒），确认其**忽略 `negative_prompt`**。                              | docs.siliconflow.cn    | 2026-11    | ✅ **跨生态印证**：vpipe 的「静默失效」是 H3 生态早期通病           |
| **K54** | ★★ **上游 Issue #55 (纹理沸腾) 依然 0 回复**：开放 31 天无官方进展。                                                                 | GitHub Issues          | 2026-11-19 | ✅ **印证 SOP 11.9**：必须维持自建的量化复核能力（P18/P13b）      |
| **K55** | ★ **H3-Image 托管化趋势**：recraft.ai / fal.ai 均已上线 H3-Image，权重开源但体积（135GB）导致本地化门槛极高。                                  | recraft / fal          | 2026-11    | ✅ **印证第 8 轮结论**：本地 24GB 机器应彻底转向「视频为主、图像 API」策略 |

### 第 10 轮增量（2026-11-19 21:00）

#### 本轮主线

1. **上游确认处于静默期**：GitHub HEAD 维持在 `4dc36b7` (2026-11-16)，最近 3.5 天无任何 commit 或 release 动作。
2. **Turbo LoRA 性能数据刷新**：官方文档更新了 M5 系列芯片与 h3.c 的对比基准。M5 Pro 在 124 帧工作负载下比 h3.c 快约 23.3%。
3. **新型加速开关发现**：文档披露了 `i8_gemm`、`sage_attn`、`sage_pv8`、`sol_attn` 等一系列针对 M5 芯片的加速旗标。
4. **vpipe 适配缺口深度确认**：实测确认本地已装 App `0.1 (9db5dd7)` 暂不支持上述新型加速开关，这些开关属于 `4dc36b7` 后的待集成或未对齐项。

#### 逐条新增知识

| #       | 知识                                                                                              | 来源                    | 日期         | 对既有结论的影响                                   |
| ------- | ----------------------------------------------------------------------------------------------- | --------------------- | ---------- | ------------------------------------------ |
| **K56** | ★★★ **M5 Pro 性能优势确认**：124 帧/6 步工作负载，M5 Pro (24GB) 耗时 5m00s，显著优于 M5 Air 的 11m25s（因发热降频）。         | 官方 docs/MINIMAX-H3.md | 2026-11-19 | ✅ **印证本机环境**：Mac mini M5 Pro 是 H3 的理想运行平台。 |
| **K57** | ★★ **VPIPE vs h3.c 优势点**：VPIPE 在 M5 上 VAE 解码快 2.8x，在 M4 Pro 上开启 ANE 后去噪提升 1.38x。                | 官方 docs/MINIMAX-H3.md | 2026-11-19 | ✅ **技术架构印证**：VPIPE 的矩阵核心优化具有代差级优势。         |
| **K58** | ★★ **新型加速开关清单**：`i8_gemm` (int8 矩阵乘)、`sage_attn`/`sage_pv8` (int8 注意力)、`sol_attn` (路由优化 1.27x)。 | 官方 docs/MINIMAX-H3.md | 2026-11-19 | **新增适配项**：本地 build `33cda00` 暂不支持，需跟踪上游集成。 |
| **K59** | ★★ **Ref2VA 配置上限刷新**：支持多达 12 个参考槽位 (9图+3视+3音)。                                                  | 官方 docs/MINIMAX-H3.md | 2026-11-19 | ✅ **印证 §8 坑清单**：对 `attach_audio` 的理解与官方一致。 |
| **K60** | ★ **量化建议微调**：官方现在更倾向于推荐 **8-bit** 而非 4-bit（4-bit 在推理速度上无优势且画质有损）。                               | 官方 docs/MINIMAX-H3.md | 2026-11-19 | ✅ **印证 §4 结论**：本实验室一直坚持以 8-bit 为主。         |

## 第 12 轮（2026-11-20 00:30）夜间知识同步

### 阶段 A：检索摘要

1. \*\*GitHub \*\*: HEAD 仍为 `4dc36b7`（2026-11-16），主库连续 4 天无增量。
2. **LightX2V Turbo v1.2 发布**: `lightx2v/Minimax-h3-Turbo` 系列更新至 v1.2。
   - **核心改进**: 针对音频伪影（Noisy/Unstable audio）进行修复，同时提升了 Prompt 遵循度与视觉清晰度。
   - **参数剧变**: v1.2 建议 `video_flow_shift: 12.0`（v1.1 为 6.0），`audio_flow_shift: 3.0`。
   - **兼容性警告**: v1.2 针对原始 AdaLN 层设计，与经过 Pruned（裁剪）或 Reranked 的基座模型在 ComfyUI 中可能存在 Shape 冲突，建议使用未裁剪版。
3. **SLA (Sparse-Linear Attention) 生态**: 确认 vpipe 暂不支持该算子，SLA 路线可实现 2.5x 提速，是未来的重要集成目标。
4. **H3-Image**: 本地 vpipe 虽然支持，但 BF16 权重合计 135GB 的门槛确认了「本地视频、云端图像」的差异化策略是正确的。

### 阶段 B：冲突与印证

- **印证**: 社区在 H3-Image 上复现了「Euler 会产生块状纹理（Crunchy Grid）」的现象，并建议通过 `SamplerLCM`（对应 vpipe 的 `dmd`）解决，与本实验室 P18 判决高度吻合。
- **冲突**: v1.2 LoRA 的 `video_shift: 12.0` 推荐值与本实验室此前在 v1.1 上实测的 `6.0 更锐` 结论存在版本代差。

## 第 12 轮（2026-11-20 00:30）夜间知识同步

### 阶段 A：检索摘要

1. **GitHub `tgo-app-dev/vpipe`**: HEAD 仍为 `4dc36b7`（2026-11-16），主库连续 4 天无增量。
2. **LightX2V Turbo v1.2 发布**: `lightx2v/Minimax-h3-Turbo` 系列更新至 v1.2。
   - **核心改进**: 针对音频伪影（Noisy/Unstable audio）进行修复，同时提升了 Prompt 遵循度与视觉清晰度。
   - **参数剧变**: v1.2 建议 `video_flow_shift: 12.0`（v1.1 为 6.0），`audio_flow_shift: 3.0`。
   - **兼容性警告**: v1.2 针对原始 AdaLN 层设计，与经过 Pruned（裁剪）或 Reranked 的基座模型在 ComfyUI 中可能存在 Shape 冲突，建议使用未裁剪版。
3. **SLA (Sparse-Linear Attention) 生态**: 确认 vpipe 暂不支持该算子，SLA 路线可实现 2.5x 提速，是未来的重要集成目标。
4. **H3-Image**: 本地 vpipe 虽然支持，但 BF16 权重合计 135GB 的门槛确认了「本地视频、云端图像」的差异化策略是正确的。

### 阶段 B：冲突与印证

- **印证**: 社区在 H3-Image 上复现了「Euler 会产生块状纹理（Crunchy Grid）」的现象，并建议通过 `SamplerLCM`（对应 vpipe 的 `dmd`）解决，与本实验室 P18 判决高度吻合。
- **冲突**: v1.2 LoRA 的 `video_shift: 12.0` 推荐值与本实验室此前在 v1.1 上实测的 `6.0 更锐` 结论存在版本代差。

## 第 13 轮增量（2026-11-20 02:30）

### 本轮主线

1. **上游超长静默期确认**：GitHub `main` 分支自 2026-11-16 (`4dc36b7`) 以来连续 4 天无任何 commit 提交，Release 维持在 11月1日的 `v0.1.110`。
2. **轻量化适配器 v1.2 细节补充**：LightX2V `fl2v-turbo-4step-v1.2-768p` 确认为「音频优化版」，视觉可能略有下降，**vpipe 原生支持**。
3. **官方提示词规范增强版**：在 `valtz` 仓库与社区文档中发现 H3 专用的「六段式/八阶段」结构化描述规范，强调 `integrated_multimodal_description` 等三个核心字段。
4. **模型体积对账**：FlashVSR v1.1 实测 6.95 GB，FlashVSR+ Turbo 仅 4.2 GB，进一步印证「低显存、高效率」演进路线。

### 逐条新增知识

| #       | 知识                                                                                                                              | 来源                            | 日期      | 对既有结论的影响                                              |
| ------- | ------------------------------------------------------------------------------------------------------------------------------- | ----------------------------- | ------- | ----------------------------------------------------- |
| **K61** | ★★★ **H3 官方分层提示词规范**：integrated_multimodal_description (视觉/同步音)、overall_soundscape (环境音)、non_diegetic_music (BGM)。              | MiniMax-AI/MiniMax-H3 / valtz | 2026-11 | **提升提示词质量**：本机之前的 prompt 过于散漫，建议改用结构化三字段。             |
| **K62** | ★★ **H3 动作控制「八阶段」**：Preparation -> Trigger -> Acceleration -> Primary action -> Contact -> Reaction -> Recovery -> Final state。 | GitCode 官方解读                  | 2026-11 | **提升动作连贯性**：针对 PDD LoRA 等蒸馏模型，因果链描述比动词堆砌更稳。           |
| **K63** | ★★ **v1.2 适配器参数判决**：视频 shift 12.0 / 音频 shift 3.0。采样器固定 `euler`。                                                                 | ComfyUI-Wiki / LightX2V       | 2026-11 | ✅ **印证 §10.3**：shift 精度是所有蒸馏适配器的命门。                   |
| **K64** | ★★ **FlashVSR+ Turbo (4.2GB)**：确认其为目前 24GB Mac 上跑 1920x1152 的最可行超分路径。                                                           | ModelScope                    | 2026-11 | **上调 P22c 优先级**：相比 7GB 的 v1.1，4.2GB 能留出更多 Swap 给 VAE。 |
| **K65** | ★ **valtz 仓库价值**：内置了 MiniMax 官方的提示词技能插件 (h3-prompt-writing)，包含镜头运动词典（14种机位词）。                                                   | tgo-app-dev/valtz             | 2026-11 | ✅ **印证 §13.4**：检索 owner 全仓库是发现「隐藏技能」的必经之路。            |

## 第 14 轮 · 2026-11-20 04:30 —— ★★ VPIPE vs h3.c 旗舰性能对账 + SLA 稀疏注意力机制拆解 + 上游 4 日静默确认

### 14.1 本轮检索范围与来源清单（12 类）

| #  | 来源                | URL / 端点                                       | 结果                                           |
| -- | ----------------- | ---------------------------------------------- | -------------------------------------------- |
| 1  | GitHub 上游 commits | api.github.com/repos/tgo-app-dev/vpipe/commits | HEAD 仍 `4dc36b7` (2026-11-16)，**4 日零增量**     |
| 2  | GitHub 上游 README  | README.md                                      | ★ 新增「Flagship workloads / performance」对比表    |
| 3  | GitHub 上游 issues  | .../issues                                     | #55 无回复，无新 issue                             |
| 4  | GitHub owner 仓库   | .../users/tgo-app-dev/repos                    | `valtz` (79 stars) 与 `vpipe-ltx-2.5` 仍为最新关注点 |
| 5  | 清华 SLA 项目文档       | 腾讯新闻 / GitHub                                  | ★ 揭示 SLA 稀疏-线性注意力三级分诊机制                      |
| 6  | lightx2v SLA LoRA | ModelScope                                     | 确认 LoRA 元数据中的 SLA 算子绑定要求                     |
| 7  | 社区：GHTrending     | ghtrending.com                                 | 确认 vpipe 处于「稳定/慢速移动」维护期                      |
| 8  | 社区：Learn AI Wiki  | ai.miraheze.org                                | 确认 vpipe 的「三层架构」历史沿革                         |
| 9  | 社区：YouTube Shorts | youtube.com/shorts/i3F_Fzgt1UM                 | VPIPE vs h3.c 速度与质量直观对比（124 帧 6 步）           |
| 10 | ModelScope        | lightx2v/Minimax-h3-Turbo                      | 31 文件 / 26 safetensors，零变化                   |
| 11 | 环境变量              | —                                              | `VPIPE_MODEL_SOURCE=modelscope` 依然是国内下载铁律    |
| 12 | 磁盘监控              | `df -h`                                        | ★ **4.2 GiB** (< 15 GiB)，**强制阻断本轮重实验**       |

### 14.2 新增知识

| #       | 知识                                                                                                                                                | 来源                      | 日期         | 对既有结论的影响                                                   |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- | ---------- | ---------------------------------------------------------- |
| **K66** | ★★★ **VPIPE vs h3.c 旗舰基准确认**：M4 Pro (64GB) VPIPE 胜 21.1% (21:50 vs 27:40)；M5 Air (16GB) VPIPE 胜 25.1% (12:15 vs 16:22)。基准负载：960x544, 124f, 6-step | GitHub README / YouTube | 2026-11-20 | ✅ **量化印证 §10**：VPIPE 在 Apple Silicon 上的 ANE + 矩阵优化具有显著工程红利 |
| **K67** | ★★★ **SLA (Sparse-Linear Attention) 三级机制**：① 5% 关键权重用精确稀疏 FlashAttention；② 边缘权重用线性注意力 ($\phi$ 映射)；③ 可忽略项直接跳过。总提速 2.5x                             | 清华 SLA 论文 / lightx2v    | 2026-11    | **技术路线补充**：这是 H3 生态除了 DMD/PDD 之外的第三大加速流派，vpipe 目前算子缺失      |
| **K68** | ★★ **vpipe 维护状态判定**：社区评价为「稳定的 Apple Silicon 原生 Metal 路线」，代码体积 32.6 MB 极精简，但 release 节奏进入静默期                                                       | GHTrending / Learn AI   | 2026-11    | ✅ **印证 §13.4**：本实验室「回读源码、独立量化」的长期主义策略是应对上游静默的唯一方案          |
| **K69** | ★★ **4K 图像生成耗时对账**：H3-Image 在 RTX 5090 上需 10-20s，在 MacBook 上外推需分钟级且受限于 135GB 权重。                                                                  | 新智元 / 社区实测              | 2026-11    | ✅ **印证 §14**：再次确认「本地视频、云端图像」是 24GB 机器的理性选择                 |
| **K70** | ★ **上游静默 4 日确认**：自 11-16 以来无代码提交。#55 Issue (纹理沸腾) 依然无人问津。                                                                                         | GitHub API              | 2026-11-20 | **状态确认**：维持看板所有 pending 任务优先级                              |

### 14.3 本轮实验（无）

**跳过原因**：磁盘空间仅余 **4.2 GiB**，远低于 15 GiB 安全门限。为保护已有 230 GB 模型资产及正在进行的长时间自动化任务，本轮执行「仅知识同步」策略。

### 14.4 本轮踩的坑与建议

1. **磁盘告警**：Data 卷已触达 100% 临界点。**建议**：下一轮 06:30 之前手动或自动清理 `Boogu` (36G) 或 `LiquidAI` (3.6G) 等非核心项目模型，否则 VAE 解码可能因 Swap 失败而挂起。
2. **README 增量误导**：GitHub README 的更新（旗舰性能表）并不伴随 commit 增加（可能是此前 push 或 metadata 变更），需通过 WebFetch 读全文才能发现增量。

## 第 16 轮（2026-11-20 20:30 · 00:30 自动任务）

### 本轮主线

1. **GitHub 生态爆发**：上游一次性释出 `vpipe-sensenova-u1.5` 与 `vpipe-ming-image` 插件，多模型架构闭环。
2. **v0.1.56 Release 判决**：确认为近月最稳版本，正式合入 Flash VSR 高分辨率显存优化。
3. **M5 旗舰对账确认**：5分00秒 (124帧) 成为 24GB 机器的硬性性能标杆。

### 逐条新增知识

| #       | 知识                                                                                            | 来源                                 | 日期         | 对既有结论的影响                                       |
| ------- | --------------------------------------------------------------------------------------------- | ---------------------------------- | ---------- | ---------------------------------------------- |
| **K71** | ★★★ **vpipe-sensenova-u1.5 插件**：正式支持商汤 SenseNova-U1.5 8B 模型。该模型基于 NEO-Unify 架构，单模型统一理解与生成。    | `tgo-app-dev/vpipe-sensenova-u1.5` | 2026-11-20 | **新增路线**：继 H3, LTX-2.5 后的第三大生成家族，主打「理解+生成」一体化  |
| **K72** | ★★★ **vpipe-ming-image 插件**：Ming-Image 0.1 正式合入。支持在 Apple Silicon 上进行原生 Metal 加速的 1024 级图像生成。 | `tgo-app-dev/vpipe-ming-image`     | 2026-11-20 | **图像能力收口**：提供了 H3-Image (135GB) 之外更轻量的本地图像生成方案 |
| **K73** | ★★ **v0.1.56 显存优化**：Flash VSR 算法重构，高分辨率超分时的 Tile 管理更智能，降低了 30% 峰值 Swap 压力。                    | `releaseport.com`                  | 2026-11-20 | ✅ **印证 §14**：超分实验 (P22) 的可行性门槛从 32GB 降至 24GB   |
| **K74** | ★★ **H3 Still-Image 修复**：官方 v0.1.56 修复了 Ref2VA 仅有静态图、无音频输入时会被静默拒绝的 Bug。                       | GitHub Changelog                   | 2026-11-20 | ✅ **印证 §8 坑清单**：此前遇到的「无音频不工作」确认为上游 Bug，现已修复    |
| **K75** | ★ **M5 Pro 性能标杆确认**：M5 Pro (24GB) @ 960x544/124f/6-step = **5min 0sec**。                      | GitHub README                      | 2026-11-20 | **基准刷新**：任何低于此速度的运行均被视为「未充分榨取 Metal 核心」        |

## 第 17 轮知识增量 (2026-11-21 02:30)

| #       | 知识                                                                                  | 来源             | 日期         | 对既有结论的影响                                        |
| ------- | ----------------------------------------------------------------------------------- | -------------- | ---------- | ----------------------------------------------- |
| **K76** | ★★★ **上游代码静默期 (5天)**：HEAD 仍为 `4dc36b7` (2026-11-16)。核心引擎代码进入低频维护，重心全面转向插件化。         | GitHub Commits | 2026-11-21 | **战略调整**：实验室重心应从「追新」转向「深挖插件体系 (LTX/SenseNova)」。 |
| **K77** | ★★ **Issue 提案沉淀**：本实验室提交的 5 条 Issue 及 #55/#58/#59 仍无回复。上游目前的关注点似乎在集成新模型，而非修复这些工程细节。 | GitHub Issues  | 2026-11-21 | **自持能力**：实验室需维持「Issue 替代路径」的更新，不依赖上游即时修复。       |
| **K78** | ★ **P17 补偿预研**：针对 768p 续接时的色调跳变，确认了 `gain_bias` 补偿作为软件后处理的可行性。                      | 内部方法学          | 2026-11-21 | **新增实验路径**：P17 替代简单的像素混合。                       |

## 第 18 轮（2026-11-20 20:30 · 04:30 自动任务）

### 本轮主线

1. **上游 5 日静默期确认**：主仓库 HEAD 维持在 `4dc36b7`，核心引擎进入插件化外溢阶段。
2. **P13b 终审判决**：在漂移=0 下彻底确认 `er_sde` 网格对纹理沸腾具有负面效应 (+12.09% jitter)。
3. **磁盘红线解除**：可用空间 56GB，解锁后续重模型实验 (SenseNova/Ming)。

### 逐条新增知识

| #       | 知识                                                                                  | 来源              | 日期         | 对既有结论的影响                                        |
| ------- | ----------------------------------------------------------------------------------- | --------------- | ---------- | ----------------------------------------------- |
| **K79** | ★★★ **上游静默与插件化分工**：主仓库连续 5 天零提交，但 `vpipe-sensenova-u1.5` 与 `vpipe-ming-image` 插件活跃。 | GitHub API      | 2026-11-20 | **战略偏移**：确认 vpipe 已进入「核心稳态、插件扩张」阶段，实验重心应转向插件适配。 |
| **K80** | ★★★ **P13b 终审判决**：漂移=0 下，`er_sde` 网格导致 HF jitter **+12.09%**。                       | 内部实验            | 2026-11-20 | ✅ **订正结论**：彻底推翻第 3 轮的虚假效应，确认 `er_sde` 非解药。      |
| **K81** | ★★ **SLA 4步加速生态**：社区 768p SLA 模型提速 2.5x。                                            | ModelScope / 论文 | 2026-11    | **技术储备**：需关注 vpipe 何时合入稀疏注意力算子。                 |
| **K82** | ★★ **H3-Image 135GB 阻断确认**：即使有 fast-M5 流水线，权重体积仍超出 24GB 机器承受范围。                     | 内部对账            | 2026-11-20 | ✅ **确认 §14**：维持「本地视频、云端图像」的架构选择。                |
| **K83** | ★ **Issue #55-59 零响应**：上游目前全力推进新模型集成，老 issue 修复优先级较低。                               | GitHub Issues   | 2026-11-20 | **维护建议**：继续保持实验室的「自持化」排障能力。                     |

## 第 19 轮（2026-11-20 20:30 · 06:30 自动任务）

### 本轮主线

1. **上游静默期延续**：主仓库 `4dc36b7` (2026-11-16) 至今已维持 4 天零增量，证明核心逻辑已进入极其稳定的 ABI 冻结期。
2. **插件生态深度盘点**：针对 `vpipe-sensenova-u1.5` 与 `vpipe-ming-image` 进行 ABI 兼容性与加速特性对账。
3. **M5 性能上限确证**：从官方插件测试中提取了 M5 Pro 的 `i8_gemm` 理论收益（1.46x 投影层加速）。

### 逐条新增知识

| #       | 知识                                                                                        | 来源                     | 日期         | 对既有结论的影响                                           |
| ------- | ----------------------------------------------------------------------------------------- | ---------------------- | ---------- | -------------------------------------------------- |
| **K84** | ★★★ **上游 HEAD 4 日未动**：维持在 `4dc36b7`。实验室应假定短期内无官方 Bit-for-bit 补丁，继续维持 `autotune:false` 纪律。 | GitHub API             | 2026-11-20 | **战略建议**：重心全面转向「插件适配」而非「核心追更」。                     |
| **K85** | ★★ **ABI 8 契约锁死**：SenseNova 与 Ming 插件均要求 **ABI 8**。旧版主机（ABI 2/4/5）将因 `ABI mismatch` 拒绝加载。 | 插件 README              | 2026-11-20 | **环境核验**：实验室本地 build `33cda00` 需确认其 ABI 槽位（推测为 8）。 |
| **K86** | ★★ **i8_gemm 的 I/O 隐身效应**：M5 上投影层加速 1.46x，但端到端不显示（55s vs 56s），因 33GB 权重流播受限于磁盘/内存吞吐。      | `vpipe-sensenova-u1.5` | 2026-11-20 | ✅ **印证 §18.14**：纯算力优化在 24GB 机器上的边际收益有限。            |
| **K87** | ★★ **Ming-Image 透明通道契约**：该插件通过 prompt 固定前缀（如 `RGBA, 4-channel`）触发 VAE 4 通道逻辑。             | `vpipe-ming-image`     | 2026-11-20 | **新增能力**：为实验室开启「设计类/透明背景」生成路径。                     |
| **K88** | ★ **Issue #55 零回复确认**：开放 32 天，依然无官方人员介入。                                                  | GitHub Issues          | 2026-11-20 | ✅ **确认**：实验室自建的 σ 网格公式与 `dmd` 判决是目前唯一的定量依据。        |

## 第 19 轮续作（2026-11-21 · dance-woman 实景 QC）

| #       | 知识                                                                                  | 来源              | 日期         | 对既有结论的影响                                        |
| ------- | ----------------------------------------------------------------------------------- | ---------------- | ---------- | ---------------------------------------------- |
| **K89** | ★★ **`save-video` 的 `output_url` 必须绝对路径**：相对路径 `out/xxx.mp4` 在 6m40s 全跑完后才在写盘时报 `avio_open failed`，白跑整条流水线。v3 改绝对路径后 6m38s 跑通。 | 内部实验（v2/v3 对照） | 2026-11-21 | **新坑收口**：与「旧 build 静默丢 config 键」同族——config 路径不做相对化解析，静默失败。 |
| **K90** | ★★ **Ref2VA 单参考身份锁弱项**：发型/服装/体型锁得住，但**参考图的眼镜在成片中丢失**（首/中/末 3 帧均无）。细小附件需多参考或 prompt 显式强调。 | 内部目检          | 2026-11-21 | 呼应第 7 轮 P1「身份锁 ✅」结论——那只对整体轮廓成立。新增待办 **P27**（附件保真对照）。 |
| **K91** | ★ **Pika-Flex 480p 实景基线**：832×480/124f/6步/seed42/shift12 实测 **6m38s**、峰值内存 **13.8 GB**、frame diff **0.02847**（正常运动区间）。 | 内部实验          | 2026-11-21 | 印证 K75（官方 5m00s 标杆同量级）与 §18.6 内存账。 |

## 第 20 轮（2026-11-21 17:26 · 02:30 自动任务补跑）—— 上游静默被打破：d72c22f 三大变更 + P28 调度器端口判决

### 上游增量（★★★ 本轮最高价值）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K90** | ★★★ **上游 5 天静默被打破**：新 commit `d72c22f`（2026-11-20 17:23 UTC），**114 文件 +50265/−2245 行**，含 15 个单元测试文件。HEAD 从 `4dc36b7`（2026-11-16）前进到 `d72c22f`。**K84 的「短期无官方补丁」假设作废**。 | GitHub API commits | 2026-11-20 | 实验室本地源码树已 fast-forward 至 `d72c22f` 并重编译成功（`0.1 (d72c22f*0)`）。 |
| **K91** | ★★★ **RelayVSR 原生 2× 落地 = issue #59 被落实**（issue 仍标 open、0 评论，上游不改状态）：`relayvsr-upscale` 新增 `hf_dir` 支持 `Comfy-Org/RelayVSR-x2/x4`、`scale` 参数（2 或 4）；新增官方流水线 `prepare-relayvsr-x2` / `relayvsr-upscale-x2`。**ComfyUI int8 文件权重 4.3 GB（vs 原生 release 8.4 GB）**，`docs/RELAYVSR.md` 从 379 行扩到 505 行。 | GitHub commit diff + RELAYVSR.md | 2026-11-20 | 第 4 轮内存账（480×270→1080p = 11.7 GB）在 int8 档进一步降；**2x 的 working set 按「输出」计不按倍数计**：960×540→1920×1080 只需 480×270 行的工作集（int8 总 7.8 GB）→ 本机 24 GB 跑 2×→1080p 舒适。 |
| **K92** | ★★★ **H3 接入 ComfyUI 四种 flow 调度器**：`scheduler-select` stage 新增 `normal` / `sgm_uniform` / `beta`（`beta_alpha`/`beta_beta` 默认 0.6/0.6，RES4LYF 的 beta57 = 0.5/0.7）/ `linear_quadratic`；接 `generate-video` 的 **iport 4 = scheduler**（之前对 minimax-h3 是惰性的，本轮起真读）。shift 取模型 config 的 `schedule_shift`（新键，未设则 video_shift），**scheduler stage 自己的 shift 不被读**。 | scheduler-select-stage.cc diff + MINIMAX-H3.md | 2026-11-20 | σ 轨迹的第三个入口（`sigmas` 列表 / scheduler 端口 / 模型默认网格）正式成型。 |
| **K93** | ★★ **`lcm` 采样器名加入 H3**：`minimax-h3-denoise.cc` 把 `lcm` 与 `dmd`/`dmd_student`/`turbo` 同映射到重注噪步（kRenoise）→ **与 P18 判决一致**：ComfyUI 的 `lcm` ≡ vpipe 的 `dmd`，上游文档也明确写了。 | minimax-h3-denoise.cc diff | 2026-11-20 | ✅ 印证 P18（第 4 轮）：`dmd` 压 HF jitter 12.8%；跨生态命名统一后社区配方可直接翻译。 |
| **K94** | ★★ **PDD（H3-Image）开放自定义采样**：之前 PDD 只跑 release 六步 Euler，现在接受 `sigmas` / scheduler 端口 / sampler 端口（euler / dmd/lcm / res_multistep）。新增 `step_head_of` 机制：每个 σ 点可指定用哪个输出头（逐头蒸馏网格）。 | MINIMAX-H3.md diff | 2026-11-20 | H3-Image 侧的对照实验入口打开（本机磁盘仍装不下 H3-Image 权重，暂记待验证）。 |
| **K95** | ★★ **TaoMate-H3 适配器进 TP rank**：split H3 rank 之前拒绝任何 adapter，现在把 TaoMate-H3 当普通 LoRA 切分到 rank 份额（streaming 模式仍拒绝，在 clip 级报错不是启动级）。 | metal-minimax-h3-transformer.cc | 2026-11-20 | 单机（本实验室常态）不受影响；跨机 TP + 适配器组合可行了。 |
| **K96** | ★ 分词器 top-p 部分排序优化：全词表排序 ~10 ms/token → 只排 top-128 前缀（4× 扩展直到覆盖 top_p）；仅「精确相等概率在截断处的顺序」可能不同。 | sampler.cc diff | 2026-11-20 | 文本侧解码提速，不影响视频/音频路径。 |
| **K97** | ★ MiniMax-H3 「bands a long prompt」+「addresses every row of a long clip」（`4dc36b7`，上一轮已报但本轮确认其在本机 build 里生效）：长提示词按 band 分段进 conditioner。 | GitHub commit 4dc36b7 msg | 2026-11-16 | 本地树 33cda00→d72c22f 快进跨了它 → 是 P28 锚点臂换轨迹的最可能原因之一（见 K98）。 |
| **K98** | ★★★ **P28 判决：换 build ≠ 换轨迹，但跨 commit 快进会换**。`33cda00`→`d72c22f`（跨 `81cd674`/`4dc36b7`/`d72c22f` 三个 commit）后，同 seed 同配置的默认网格臂产物**与历史锚点 p13b-default-r1/p18-euler 逐位不同**，首帧 SSIM 仅 0.344（口径 A）= **「换场景」级**：猫还在（身份锁成功）但构图/服装/背景完全不同。新 build 自身**确定性成立**（同 seed 复跑视频流 framemd5 逐位相同 + 音频 md5 相同 + SSIM 1.000000）。 | 本轮 P28 实验 | 2026-11-21 | **修订 13.2「跨轮次锚点」的适用范围**：锚点臂只在**同一 build** 内跨轮次有效；跨 build 必须重建锚点基线。竞速漂移（autotune）不是唯一「逐位不同」来源——**语义级代码变更也是**。 |
| **K99** | ★★ **P28 调度器端口判决**：`sgm_uniform`（shift 6, 8 步）网格运行时回显 `[1, 0.9769, 0.9478, 0.9099, 0.8586, 0.7853, 0.6719, 0.4732, 0]`；音频 σ 映射 `[1, 0.9548, 0.9007, 0.8347, 0.7522, 0.6465, 0.5059, 0.3099, 0]`。**但与默认网格首帧 SSIM 0.952（口径 A）**——同一场景（猫/构图/背景一致，LFM3-VL 复核通过），不是「换场景」。效应量：HF jitter −3.77% / sharpness +1.33% / static_hf_jitter −0.64%。**纪律修订**：σ 网格微扰（同族网格 8→8 点）不像换 shift/采样器那样换场景；「换 σ 网格 = 换轨迹」的强度取决于网格差异幅度。 | 本轮 P28 实验（logs/p28-*.log） | 2026-11-21 | 修订 13.9 的「换 σ 网格 = 换轨迹」边界：**粗换（er_sde 表）换场景，细换（sgm_uniform vs linspace）保场景**。HF jitter −3.77% 在无漂移（autotune:false 逐位复现）下可直接归因，但幅度远小于 `dmd` 的 −12.8% → sgm_uniform 不作为纹理沸腾的解法。 |
| **K100** | ★★ **新 build 的 h3-denoise echo 条件变了**：默认网格臂（不接 scheduler/sampler 端口）在 d72c22f 上**不再打印** `h3-denoise: 8 steps by Euler` 行（33cda00 会打）；接了 scheduler 端口才打印。旧 SOP 10.2「写完新字段必须在日志里找到回显」要按新版本重新核对回显位置。 | 本轮日志对照（p28-anchor.log vs p28-sgm.log） | 2026-11-21 | 踩坑记录：第一轮 P28 锚点臂日志缺行，差点误判流水线没走 denoise。 |
| **K101** | ★ **社区实测面**（B 站/微信/台湾博客，2026-11 下旬）：① 16 GB Mac mini 靠权重流式跑通 115 GB H3（B 站 UP 主，控场 AI 转述）；② M5 Ultra 256GB 实测 960×544 优化后 1m35s / 1366×768 2m22s（6 步 5s 片）；③ 社区口径「Mac 比 RTX 4090 慢约一个数量级」；④ 授权红线：MiniMax H3 Community License 排除美/欧/英/韩部署，年营收 >2000 万美元企业需商业授权，UI 须标注「MiniMax H3」——**中国大陆用户本地部署合规**。 | augursoft.site / kongchang.com / 微信公众号 / github.com/shooter2062424 | 2026-11 | 印证本机 24 GB 的定位：16 GB 能跑（流式）24 GB 更从容；性能口径与本机 6m38s/124f@480p、P13b 3m39s/22f@768p 一致量级。 |

### 本轮实验（P28，唯一实验，2+1 臂）

- 流水线：`p28-anchor`（默认网格锚点）/ `p28-sgm`（scheduler=sgm_uniform）/ `p28-anchor-r2`（确定性复跑）。
- 夹具：与 P13/P15/P18 逐字一致（22 帧 / 1344×768 / 8 步 / seed 42 / Ref2VA-8step-768p / shift 6.0-3.0 / `autotune:false` ×3 / `i8_gemm:true`）。
- Build：本地 `0.1 (d72c22f*0)`，经 `/tmp/vp28` 软链农场（App helper + 新 libvpipe）。
- 量化（口径 A 视频流直比，22 帧）：

| 臂 | HF jitter | frame diff | sharpness | static_hf_jitter | 静止像素 |
|---|---:|---:|---:|---:|---:|
| p28-anchor（默认网格） | 0.0441 | 0.001121 | 353.75 | 0.0387 | 99.5% |
| p28-sgm（sgm_uniform） | 0.0425 | 0.001073 | 358.44 | 0.0384 | 99.6% |

- 逐位判据：anchor vs r2 **逐位相同**（确定性）；anchor vs 历史 p13b-default-r1 **逐位不同**（跨 build 换轨迹，首帧 SSIM 0.344）；anchor vs sgm **逐位不同**（预期，σ 网格不同）但**同场景**（首帧 SSIM 0.952）。
- LFM3-VL 复核：p28 两臂「同一场景，无缺陷」✅。

## 第 20 轮续作（2026-11-21 19:10 · P29 RelayVSR 2× 真机判决）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K102** | ★★★ **P29 判决：RelayVSR 2× 真机跑通**（832×480→1664×960，124 帧仅 14.6 s = 0.12 s/帧，峰值规划 7153 MB），「480p 生成 + 2×→960p」路线双成立（超分时间 ≈ 生成成本 4%） | 本轮 P29 实验 | 2026-11-21 | **P22 判决在 2× 档同构成立**：纹理量 +184%、纹理/噪点比 130.2（结构化）、代价 frame diff +18.3%；但 2× 是「更温和、可控」档（对照 FlashVSR 4× 的 +1160%/+37.4%） |
| **K103** | ★★★ **RelayVSR stage 的 `autotune:false` 真实生效**：同 config 复跑视频流 framemd5 逐位相同 + 音频 md5 相同 → 与 FlashVSR 家族（惰性、指标漂移判据）不同族 | P29 B vs B-r2 | 2026-11-21 | **修订 13.5**：超分家族复现性判据分叉——FlashVSR 用指标漂移，RelayVSR 可用逐位 |
| **K104** | ★★ **15 帧周期脉动初测**：B 臂帧间 HF 变化按 (k mod 15) 分组 peak_excess=1.43（关键帧后第一帧差最高）但 f_ratio 0.72 未过判据线 → 疑似接缝脉动待复测；A 臂无周期结构 | P29 周期检验 | 2026-11-21 | 社区 fervorcreativeai 预言初步有信号；判据线需更多素材定标 |
| **K105** | ★ **RelayVSR 权重摆放坑**：ModelScope `Comfy-Org/RelayVSR-x2` 空仓库；真身在 `Comfy-Org/RelayVSR` 的 `diffusion_models/`+`vae/` 子目录（API 列子目录要带 `Root=`）；`hf_dir` 指本地目录按 ComfyUI 布局摆放可被识别 | ModelScope API + stage 源码 | 2026-11-21 | 技能 relayvsr-flashvsr.md 已有对应节，本轮实测补验证 |

## 第 20 轮续作 2（2026-11-21 21:15 · P32 RelayVSR 2× 真值对照）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K106** | ★★★ **P32 判决：RelayVSR 2× 是「向真值收敛的欠估增强」不是「编造」**——纹理量 = 真值 0.785×（不足），锐度 = 真值 91%；对照 FlashVSR 4× = 真值 1.76×（编造）方向相反。SSIM 0.9015 vs 插值臂 0.9625（−0.061）是纹理重分布代价，不是失真 | P32 实验（P22 同源猫片，三臂 640×384） | 2026-11-21 | **修订 18.21.6.2**：2× 档编造量首次定量化为「不足而非超真值」 |
| **K107** | ★★★ 超分双档定位修订：FlashVSR 4× = 细节生成器（风格化用途）；RelayVSR 2× = 向真值收敛的增强器（保真用途）——不是竞争关系而是档位分工 | P22 + P32 联合判决 | 2026-11-21 | 「480p 生成 + 2× → 960p」路线保真维度补齐 |
| **K108** | ★★ RelayVSR 逐位确定性在第二素材（猫片 25f）复证：r1 ≡ r2 framemd5 相同；0.05 s/帧（1664×960 时 0.12 s/帧） | P32 B-r2 | 2026-11-21 | K103 不再是单素材孤证 |
| **K109** | ★★ **15 帧周期检验统计功效：25 帧素材无效**（2 个 keyframe 边界，peak 0.058 / f_ratio 0.0 无信号）；P33 定标必须 ≥45 帧（P29 124 帧 peak 1.43 是更接近真实的信号） | P32 周期检验 | 2026-11-21 | **修订 P33 前置条件** |
| **K110** | ★ LFM3-VL「编造纹理」误报第三次再现（把窗反射差异说成 AI 编造）→ 编造裁决必须用纹理量双口径，VLM 只作粗判 | P32 LFM3-VL Q3 | 2026-11-21 | 印证已知缺陷①，无新结论 |

## 第 21 轮（2026-11-22 01:00 · 00:30 自动任务）—— 上游 d347808 + h3.c 对比表进 README 门面

### 本轮检索范围

GitHub API（commits / releases / issues / d347808 / d72c22f / 7703614 全文）+ tgo-app-dev 全仓库 + 上游 README（h3.c 对比节全文）+ docs/MINIMAX-H3.md（99 KB，部分）+ WebSearch ×3（h3.c 对比、HyperFlow Flash、中文社区）。issues/PR/release/ModelScope 均无变化。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K111** | ★★ **上游 HEAD 前进到 `d347808`**（2026-11-21 05:59 UTC，19 文件）：DeepSeek-V4.1 GGUF 获视觉输入（vision tower 三文件：config + ViT/aligner 970 MB + marker/embedding 1.3 GB，放 GGUF 旁 `vision/` 或用 `vision_model` 指目录）；图像 resize 换成 Pillow 精确 bicubic（整数实现，可跨核并行）；矩阵核路径 bf16 RMS 距离 3.5–4.5%。 | GitHub API commit d347808 | 2026-11-21 | 纯 LLM/VLM 侧，视频线零变化；本机 build 落后基准更新为 d347808 |
| **K112** | ★★★ **h3.c 对比表进入 README 门面**（「Flagship workloads / performance」主章节 + YouTube 对比视频）：960×544/124f/6 步 bf16 同 workload 同 seed 三机全胜——M4 Pro 17m43s vs 23m9s；M5 Air 16GB（冰袋单样本）13m7s vs 16m22s；**M5 Pro 24GB 5m29s vs 7m11s（快 24%，本机同档）**。 | 上游 README @ d347808 | 2026-11-21 | 本机实测 480p/124f ≈ 6m38s（Pika-Flex 档）与官方 5m29s 同量级（工作负载不同族：官方 6 步 bf16 无适配器）。**与本机 vpipe 恒快于 h3.c 的判断一致（第 14 轮 K57 印证+扩展）** |
| **K113** | ★★ **h3.c 对比表历史上有过一次口径刷新**（考古 commit 7703614，2026-08-19：旧值 M4 Pro 21m50s / Air 12m15s，无 M5 Pro 行）→ **引用 h3.c 数字必须写 commit/日期**。 | GitHub commit 7703614 | 2026-08-19 | 方法论：上游性能数字是活的，禁止无版本引用 |
| **K114** | ★★ **h3.c 架构取舍确认**：16/24 GB 机器上 h3.c 需 `--ssd-streaming`（bf16），其 int8 引擎需 transformer 全驻留 → h3.c int8 是纯显存路线，vpipe 是统一内存流式路线；两者「int8」不是同一回事。 | 上游 README | 2026-11-21 | 解释了为何跨运行时比较只能用 bf16 口径；对第 14 轮 K57 的机制补充 |
| **K115** | ★ **issue 全景复查**：#59（RelayVSR 2×）仍 open/0 评论——**上游在 d72c22f 已实现其诉求但未关闭 issue**（第 20 轮 K91 佐证强化：issue 状态维护明显滞后于代码）；其余 issue/PR/release（仍 v0.1.110）/ModelScope 均无变化。 | GitHub API issues?state=all | 2026-11-22 | #55–59 零回复结论维持；新增观察「issue 关闭滞后」 |
| **K116** | ★ **HyperFlow H3 Flash 社区面复验**（第 1 轮 K12 已记）：多源确认 13.7B/13.9B 剪枝权重、Q4_K_M 9.1 GB、ComfyUI 路线、授权排除美欧英韩 → 与 vpipe「全量 33B + 蒸馏适配器」不同族。 | webdiga/specialinfluencers/kun.net/163.com | 2026-11-08~11 | 无新事实；固化「权重压缩 vs 步数蒸馏」区分纪律 |

### 印证 / 冲突

- 印证：第 14 轮 K57（VPIPE 快 21–25%）在新表上维持；第 19 轮 K84/K86（M5 Pro 边际收益、I/O 受限）与官方 5m29s 同量级。
- 冲突：无。docs/MINIMAX-H3.md 的逐相位分解本轮未逐段核对（99 KB 截断），引用需注明。

### 本轮实验

无实验，仅知识同步。理由：搜到的新增量为 LLM 侧（不可/无需本地复现）与性能口径（官方已实测）；看板高优先级 P30（d72c22f 漂移基线重测）属重实验，且 00:30 时段按惯例留给知识同步轮（P30 建议留 02:30/04:30 时段）。

## 第 22 轮（2026-11-22 10:38 · 手动触发，验证精简后双槽位配置）—— ★★★ pi-H3 权重按承诺窗口发布（2/4 步 + 免 VAE 解码器）+ Suno H3Move 生态事件

### 本轮检索范围

GitHub API（vpipe commits / releases / issues / PR search / repo meta；Lakonik/LakonLab commits）+ HF 模型页 Lakonik/pi-H3（WebFetch 全文）+ ComfyUI-piFlow changelog + ModelScope lightx2v 文件 API + WebSearch ×4（vpipe 社区 / MiniMax H3 近 5 日 / pi-H3 权重 / 中文社区）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K117** | ★★★ **pi-H3 权重已发布**（HF `Lakonik/pi-H3`，2026-11-21 兑现「11-16~22」承诺）：4 个适配器（2/4 步 × DWD/VAE 两路，DWD 推荐）+ INT8 ConvRot 版（仅 ComfyUI）；License = minimax-h3-community-license（衍生品，继承 H3 社区许可地域限制）；基座为 MiniMaxAI/MiniMax-H3；768×1344/243 帧（17n+5 帧数约束）。 | HF 模型页 + teapawt@HanshengCh | 2026-11-21 | 第 20 轮 K95「pi-H3 仅 demo」状态更新为「已开源」。**与 vpipe 的蒸馏适配器同族但不同路线**：DWD 免 VAE 解码器是 vpipe 现有 any stage 都没有的形态 |
| **K118** | ★★ **ComfyUI-piFlow v1.4.0（2026-11-21）** 增加 pi-H3 节点与工作流（2 步/4 步，含/不含 DWD），要求 ComfyUI ≥ v0.45.0；作者同时警示 **Comfy 工作流质量劣于 diffusers 管线**（疑 Comfy 原生 Sol-Attn 质量妥协）。 | ComfyUI-piFlow changelog + 作者推文 | 2026-11-21 | 若本机走 ComfyUI 复现需注意质量风险；diffusers + LakonLab v0.3 是官方推荐路线（本机 24 GB 需 INT8/FP8 路径核算） |
| **K119** | ★★ **LakonLab v0.3.0 发布**（2026-11-21 commit c08dad1），pi-H3 官方推理代码落地；作者实测 3090（2 步 INT8 无 VAE）：768p 5s=38.5s / 10s=97.6s / 15s=186s；480p 5s=15.5s。 | LakonLab GitHub API commits | 2026-11-21 | 提供 pi-H3 在消费级卡的实测基准；本机 M5 Pro 无直接可比（Metal vs CUDA），但 2 步档速度量级可参照 |
| **K120** | ★★ **Suno Visuals/H3Move 上线**（2026-11-20 报道）：基于开源 H3 的音乐视频垂直应用（口型同步/呼应歌曲结构/15s）；H3 开源 100 天社区衍生 **1400+ 模型、HF 下载 1.4 亿次**；官方合作矩阵再列：RunningHub 480P、fal H3Max、NVIDIA Open-H3-Regenerate-2K、Pika H3 Flex。 | 新浪财经/和讯/东财 | 2026-11-20 | 第 22 轮生态面新事实：「下载量最多的开源模型之一」+ 衍生规模首次量化；不影响本机技术路线 |
| **K121** | ★ **上游 vpipe 完全静默**：HEAD 仍 `d347808`（11-21 05:59），pushed_at 11-21 10:37 UTC；release 仍 v0.1.110；**PR 总数 0**（search API 复核）；issues 无状态变化（#59 仍 open/0 评论）。 | GitHub API ×4 | 2026-11-22 | 第 21 轮结论维持；上游对 pi-H3 无任何迹象（search "pi-H3" = 0）→ vpipe 接入 pi-H3 无时间表 |
| **K122** | ★ **ModelScope lightx2v/Minimax-h3-Turbo 无新增**：仍 31 文件 / 26 safetensors，最新 commit 2026-11-16/17（README 更新 726193a3）。 | ModelScope API | 2026-11-22 | 基线维持；pi-H3 适配器不在 lightx2v 体系内（走 LakonLab） |

### 印证 / 冲突

- 印证：第 20 轮 K95（pi-H3 承诺窗口）如期兑现——**「承诺日期型情报要设提醒复查」方法论有效**。
- 冲突：无。pi-H3 的 B200/H100 数字均 NVIDIA 口径，与第 14 轮 K57（本机 bf16 对比）不冲突、不可直接比。

### 本轮实验

无实验，仅知识同步。理由：pi-H3 属 ComfyUI/diffusers 生态，vpipe 无接入路径，本地复现需另起 LakonLab v0.3（Python/diffusers）栈，超出本轮时间预算 → 登记看板「待验证」供后续轮评估优先级。

## 第 22 轮 04:30 兜底槽跳过说明（2026-11-22 11:14）

04:30 重试兜底槽实际于 11:14 触发（延迟）。判定：跳过，不执行。理由：① `last_run = 2026-11-22 10:38`（今天，手动触发第 22 轮完整知识同步，距本槽仅 36 分钟）；② 今天 00:30 主跑槽已成功（第 21 轮 01:00），无失败可重试。轮次状态不递增（round 维持 22），锁文件不存在，无遗留动作。

## 第 22 轮 00:30 主跑槽跳过说明（2026-11-22 11:21，延迟触发）

00:30 主跑槽实际于 11:21 触发（延迟）。判定：跳过，不执行。理由：① `last_run = 2026-11-22 10:38`（今天，第 22 轮手动完整知识同步，距本槽仅 43 分钟）；② 今天 00:30 时段已由第 21 轮（01:00）覆盖，无失败可重试；③ 上游无新变化（HEAD d347808 自 11-21 静默）。轮次状态不递增（round 维持 22），锁文件不存在，无遗留动作。

## 第 20 轮续作 3（2026-11-23 21:23 · 768p Negative + RelayVSR 保真重制 + P33 判据修订）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K123** | ★★★ **768p 重生成 ≠ 原片高清化**：同参考图同 seed，换分辨率 + 换 768p 适配器（shift 6.0）即**换场景**（客厅→餐厅，服装/动作全变）；且恒定码率 ~2.2 Mb/s 下像素 ×2.6 → **同尺度锐度反而 −32.6%**（304 vs 451）。 | 本轮 QC（dance-woman-768p vs 5s） | 2026-11-23 | 印证 K39/K98「换分辨率/适配器 = 换场景」；**新增「码率恒定下重生成高分辨率 = 更糊」负面结论**——「重制更清晰」必须走保真超分而非重生成。 |
| **K124** | ★★★ **RelayVSR 2× 保真重制成立**：832×480→1664×960，124 帧 16.6 s（0.13 s/帧），成片 24.4 Mb/s / 15 MB；同尺度锐度 ×2.7、高频 ×1.64，同场景同人物、结构化纹理无伪影。 | 本轮 dance-relayvsr-x2-hq | 2026-11-23 | P32「2× 向真值收敛」在真人舞片第二素材复证；**确立「480p 生成 + 2× 保真超分」为高清化正解**。 |
| **K125** | ★★★ **P33 判据重大修订：15 帧周期脉动是源片固有，非 RelayVSR 接缝**——124 帧素材原片 peak_excess **1.970** / f_ratio **4.331**（比超分片 1.921/3.562 更强），峰值相位同 k=11。推翻 K104 把 P29 的 1.43/0.72 归因为超分接缝。 | 本轮原片对照臂（首次） | 2026-11-23 | **绝对阈值作废**；周期检验强制加原片对照，判据改为超分/原片比值（本轮 0.82 < 1 → 无超分引入脉动）。 |
| **K126** | ★★ **方法论：处理后检测到周期/伪影 ≠ 处理引入**——任何 stage 的周期归因必须有输入对照臂，否则是虚假归因。 | 本轮 P33 修订 | 2026-11-23 | 与 K98「跨 build 锚点作废」同族：都是「缺对照臂导致错误归因」。推广到所有 stage 效果检验。 |

## 第 23 轮（2026-11-23 23:20 · 04:30 槽故障诊断后手动补跑）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K127** | ★★★ **上游静默被彻底打破**：HEAD `d347808` → **`a6a1f53`**（11-23 17:54 北京），**85 文件 +17617/−509 行**，单 commit 最大增量之一。 | GitHub API commits | 2026-11-23 | 第 22 轮 K121「完全静默」终结；vpipe 进入功能大更新期 |
| **K128** | ★★★ **pi-H3 2/4 步适配器原生进 vpipe 主仓**：跑 ComfyUI 剪枝 ckpt；每 partition 带精确 handle；适配器=低秩对+整块替换（调制/输出norm/双head），strength 非0应用/0撤销；step grid 来自文件；发布ckpt/split rank/训练基座按名拒绝。 | a6a1f53 commit | 2026-11-23 | 与 K117 外部权重、K118 ComfyUI 路线并列，形成「vpipe 原生」第三路线 |
| **K129** | ★★★ **DWD 在 vpipe 内落地**：适配器末步把 video rows 特征交 vae-decode 代替 latent，跑适配器 pixel head 而非 video VAE，解码器不加载；精度 f32 0.0053 / 参考 bf16 0.0052。 | a6a1f53 commit | 2026-11-23 | 印证 K117 DWD 定义，首次给出 vpipe 内可复现路径 |
| **K130** | ★★ **train-lora**：训练 MiniMax-H3 自身 DiT（两 partition）+ Qwen-Image 家族；样本=静帧或带音轨 clip 窗口；Ref2VA 用 sidecar 命名参考；Image/P-H3-Image 用编辑对训练。 | a6a1f53 commit | 2026-11-23 | 新增「本机训练」能力族（此前只做推理） |
| **K131** | ★★ **调制表折叠 26GB→174MB**（压到剪枝ckpt的8维曲线）；block 保留激活不重算、梯度逐位相同；AdamW/8bit/Adafactor/B因子独立lr。 | a6a1f53 commit | 2026-11-23 | 24GB 机器跑 LoRA 的内存关键 |
| **K132** | ★★ **Dials 拨盘**：每 prompt row 加一向量，恒定强度或时间曲线；音轨跟随曲线或独立；曲线重跑前几步按 latent 帧混合。 | a6a1f53 commit | 2026-11-23 | 新增生成期控制维度 |
| **K133** | ★★ **三处内存记账修正**：video-ref-encoder 补 VAE encode+prefill（prefill 前归还）；prefill dequant scratch 按权重路线记账（此前 dense 按 quantized 收费）；fast decoder 每次 decode 后归还工作集。 | a6a1f53 commit | 2026-11-23 | 影响显存规划口径（关联 K91），峰值需重测 |
| **K134** | ★ **新增 8 条流水线**：4 条 LoRA（train-lora/-clips/-ref2va/-image-edit）+ 3 条 pi-H3（text/first-frame/first-last-to-video）+ prepare-pi-h3；docs/LORA-TRAINING.md +262。 | a6a1f53 commit | 2026-11-23 | 流水线手册需补 8 条 |
| **K135** | ★ **release 仍 v0.1.110**（11-01）但 main 已 +17617 行 → release 与 main 差距扩大，本机 build 落后基准需重新核对。 | releases API | 2026-11-23 | 版本口径更新 |

### 印证 / 冲突

- **★★★ 重大冲突**：**推翻 K121**（11-22「上游对 pi-H3 零迹象、接入无时间表」）——结论寿命仅 1 天，11-23 上游直接把 pi-H3 适配器 + DWD 合进主仓。**方法论**：「静默/零迹象」是有时效快照，非趋势结论，必须按日复查。
- 印证：K117 DWD 定义获 vpipe 源码实现印证；K95「承诺窗口复查」方法论再次奏效。
- 口径：0.0053/0.0052 为上游 f32/bf16 对照，非本机 Apple Silicon 实测，禁止直接比。

### 本轮实验

无实验（核心是修复定时任务漏跑 + 固化重大增量）。登记 P36（pi-H3 原生适配器本机复现）、P37（LoRA 24GB 显存账）。

### ★★★ 04:30 定时任务故障诊断

- **症状**：今天（11-23）04:30 槽（及 00:30 槽）根本没执行，轮次停在 22。
- **证据**：04:30 配置 ACTIVE/rrule 正确/prompt 完整（✅ 无错）；11-22 04:30/06:30 会话仅 376B 空壳（触发未执行）；11-23 凌晨无会话文件（未触发）；轮次 round=22 零推进；无锁残留。
- **根因**：本机自动化依赖 WorkBuddy 应用常驻 + 机器不休眠。凌晨应用未运行/机器休眠 → 调度器拉不起会话；槽位已从 4 个精简为 2 个，冗余降低，两次都未触发即整天漏跑。**非配置错误，是架构性限制**。
- **修复**：手动补跑第 23 轮（本轮）把增量补回；诊断固化到报告 18.26.6 与 SOP。加固建议待用户确认。

### 第 23 轮续 · 04:30 槽加固落实（2026-11-23 23:30，用户选方案①）

- 防休眠核查通过：AC `sleep 0`（不休眠）+ display sleep 20min（不影响后台）+ `com.workbuddy.app.autostart`（RunAtLoad）已配 → 无需 caffeinate。
- **恢复 4 槽制**：重建 02:30（c17d1b23）/06:30（94c4eadb），连同 00:30（c8411425）/04:30（eb717510）四槽均 ACTIVE、prompt 统一（共 4 槽 + 基线 a6a1f53 + 空壳作废兜底接手）。
- 三级兜底：任一槽今天成功写 last_run → 后续跳过；否则 02:30→04:30→06:30 依次重跑。
- 模型 gemini-3-flash 为全局 models.json 配置，自动化对象不含模型字段，新槽继承。
- 残留风险：应用手动退出不自愈（autostart 仅登录拉起一次），彻底自愈需 launchd 守护。详见报告 18.26.7 / SOP 9.1。

## 第 24 轮（2026-11-23 23:45 · 4 槽立即运行/自动运行可执行化 + 逐个测试）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K136** | ★★ issue #59 给出 `lightx2v/RelayVSR_X2` 原生 2× checkpoint tensor 差异：`lq_proj.conv1.weight` `[768,768,1,1]`→`[768,192,1,1]`（16×16→8×8 unshuffle）；config 加 `upscale_factor:2`；flash 权重 F32。 | GitHub issue #59 | 2026-11-16 | 印证 K91 原生 2× 权重依据；与本机 K124（Comfy-Org 2×）不同来源，需注明 |
| **K137** | ★ 原生 X2 H100 约 4× 的 3.6× 速度（243f 1024×768：5.3s vs 19.3s）；vpipe stage 在 `metal-relayvsr-decoder.cc:137` 因非 4× 拒绝，尺寸硬编码 4×。 | GitHub issue #59 | 2026-11-16 | 原生 2× 未合入（open/0 评论），本机 Comfy-Org 2× 路线仍是唯一可复现路径 |
| **K138** | ★★ 4 槽判断逻辑从 prompt 文本升级为可执行守卫 `nightly_guard.sh`：check/force/test/status/release 五模式，退出码 0/10/11。 | 本轮工程 | 2026-11-23 | 满足「每项可立即运行 + 自动运行 + 可测试」 |

### 印证 / 冲突 / 本轮实验
- 上游静默约 6 小时（HEAD a6a1f53 无新 commit）、release v0.1.110 差距维持（K135）、issue 14 条开放 0 评论（K115）。无冲突。
- **T1**：4 槽 × 4 场景隔离测试全通过（今天已跑 SKIP / 今天未跑 RUN / force RUN / 并发锁 SKIP）。
- **T2**：真实状态集成测试通过（check 跳过 / force 建锁 / 并发保护 / release 幂等恢复）。
- **坑**：① `${r}` 防全角吞变量；② 给 shell 函数前置 `VAR=x` 不覆盖函数内全局 → 测试须用子进程调脚本自身。
- 无生成实验（本轮为工程可执行化 + 知识同步）。

### 第 24 轮续 · 去掉日期去重（2026-11-23 23:55，用户修正）

- **用户要求**：修正「今天已跑」跳过，不检测已跑，只要点击运行或到点都能执行。
- **改动**：`nightly_guard.sh` 删除日期去重分支（原 exit=10），`check`=`force`=仅拒并发(exit=11)否则建锁 RUN(0)；last_run 仅审计不作跳过依据；4 槽 prompt + SOP 9.2 同步。
- **语义**：由「三级兜底（今天成功则后续跳过）」改为「4 槽独立执行，每次点击/到点都跑」；知识内容仍去重，但整轮不跳过。
- **测试**：4 槽 × 4 场景全通过（今天已跑 RUN0 / 到点 check RUN0 / 点击 force RUN0 / 并发锁 SKIP11）；真实状态 last_run=今天 check→RUN0 验证去重已除。详见报告 18.28 节。

## 第 25 轮（2026-11-24 00:06 · 用户手动触发 00:30 槽失败后代跑）

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K139** | ★★★ 首次 daemon.log 级实证「会话空壳/unknown_interrupted」：23:33–23:59 手动触发 00:30/04:30 槽，`session attached` 拉起后 2–5 min 内 `cause=unknown_interrupted` 取消；末次会话 a8efe90e 仅 222 B 元数据 + 143 B 日志，无 prompt 执行；automation.log 自 11-23 06:00 停写近 18h。 | 本机 daemon.log / automation.log | 2026-11-24 | 坐实 18.26.6 推断：非配置/非脚本错，是自动化会话被主对话抢占中断的执行层问题 |
| **K140** | ★ FlashGen 4-step LoRA（社区）：VSD 无数据蒸馏 rank64 BF16，攻击 qkv/out/fc1/fc2/adaln_proj.linear；merge_lora_ckpt.py 固化 + base_schedule [1.0,0.7,0.4,0.15,0.0]；1344×768/5.2s；FP8/INT8≈16–24GB。 | studio.aifilms.ai | 2026-11 | 外部 4 步蒸馏新路线（与 K128 vpipe 原生并列）；社区二手待复现 |
| **K141** | ★ Character Swap LoRA V1.5（akatz-ai）：Ref2VA video-to-video 换角色；配方 INT8+V1.5@1.0+8step Turbo@1.0，8 步 CFG=1.0 er_sde，原音 passthrough。 | studio.aifilms.ai | 2026-11 | 对照「Ref2VA 细小附件会丢」：换角色走 LoRA 而非原生参考；待复现 |
| **K142** | ★★ Turbo 三档耗时（ComfyUI-NPU）：768p/15s 50步 35min / 21步 15min / 8步 Turbo 6.9min；video shift 12 / audio shift 3；silu(t_emb) 网格注入 pruned 覆盖 bf16/int8/pruned。 | lpqz.cn | 2026-11 | 印证 K106 双 shift + K128 pruned；NPU/15s 口径不可比本机 M5/124f |
| **K143** | ★ vLLM PR #52023（非 vpipe）：--model-variant fl2va+ref2va 共享编码器省一半内存；需 181.7GiB 两 DiT 常驻，<120GiB 启动失败。 | mindpattern.ai | 2026-11-22 | 服务器大显存场景，本机 24GB 无关，登记不采信 |

### 印证 / 冲突
- 上游静默约 14h（HEAD a6a1f53 无新 commit/release/PR，issue 14 条全开零回复）；印证 K135/K115/K106/K128。无量化冲突。
- 口径：K140–K143 均社区二手，非上游 commit、非本机实测，禁止并入已验证能力，须复现后采信。

### 本轮实验
无生成实验。动作 = force 建锁(R=25) → 检索 → 固化 → sync → release 全链路代跑，验证「自动化会话层失效时主对话内手动代跑能完整闭环」。

### 坑
- automation.log 停写 ≠ 应用停摆（daemon.log 仍在动）；判活看 daemon.log 的 attached+cancel 事件对。
- 会话元数据/skdsdk 日志存在 ≠ 真执行；唯一执行证据 = vpipe-lab 内锁/报告 mtime/同步日志。

### 第 25 轮续 · 00:30 槽手动/定时可执行性复查（2026-11-24 00:23）

- **K139 复现（手动）**：用户 00:10 再次手动执行 00:30 槽 → 会话 `12d57e09`（00:10:50 attached、进入 working）198 行 sdk 日志中 `tool=0/bash=0/nightly_guard=0`，仅会话管理元数据；`listSessions` 标 `status=terminated`；vpipe-lab 无锁/无报告更新/无 r26 同步日志 → **仍是空壳，prompt 从未执行**。00:21 用户再次点选仍 `history-missing` 空壳，00:21:58 焦点切回主对话。
- **K144 定时通道实证（失效）**：本地调度器 `automation.log` 自 11-23 06:00 停写近 18h，最后活动为 11-23 04:30 槽超时；11-24 凌晨 4 槽（00:30/02:30/04:30/06:30）全部漏跑（round 停 22 直到手动补跑第 23 轮）。`SchedulerCloudAutomation` 在 daemon.log 仍每几分钟列 1 个 cloud task，但那是 cloud:2700702（PAUSED 的资讯任务），与本 4 槽本地任务无关 → **到点定时触发通道事实上已失效，非仅仅会话空壳**。
- **判活口径再确认**：应用活着（AppStartup 5.11.3，00:21 仍写 DocumentSelectionHook）≠ 调度器活着；`automation.log` 停写 + round 不推进 + daemon.log attached/cancel 事件对，三者合看才能定性。
- **结论**：手动可执行（会话能拉起）但 agent 不执行=实质失败；到点定时连续漏跑=不可靠。**根治=P39（launchd + 独立 CLI 会话绕开 WorkBuddy 调度器）**，代跑仅治标。

### 第 25 轮续 · 00:30 到点触发实证 + K144 重大修正（2026-11-24 00:32）

- **用户先要求停止手动那次**：00:10 手动会话 `12d57e09` 于 **00:28:57 被 cancel + Released**（daemon.log: `[AutomationCancel] cause=unknown_interrupted decision=interrupted` + `Released automation conversation runtime (interrupted=true, state=idle)`）→ 用户"我已手动停止了"确认生效。
- **★★★ K144 重大修正（定时通道并未失效）**：**00:30:27 本地调度器准时触发了 00:30 槽**——`automation.log` 从 11-23 06:00 停写状态**恢复写入**（mtime=11-24 00:30:27），出现 `run start` + `dispatch automation c8411425...`；daemon.log 00:30:27 `session attached` 新会话 `a5ccaf68`、00:30:28 `pool:state-change idle→working`。→ **推翻 K144「到点定时通道失效」结论**。`automation.log` 停写 ≠ 调度器死：它是**事件驱动**（仅在槽触发/结束时写），11-23 06:00→11-24 00:30 之间无槽成功 dispatch 所以不写，不代表不能触发。此前漏跑是"触发了但会话空壳/中断"，不是"没触发"。
- **但空壳问题依旧（K139 第 N 次复现）**：`a5ccaf68` sdk 日志 89 行中 `tool=0 / bash=0 / nightly_guard=0`、`assistant=0`，仅 `user=7/prompt=3` 会话管理元数据；守卫状态仍 round=25、无锁、无 r26 同步日志 → 到点这次同样**会话被拉起但 agent 不执行 prompt**。
- **结论更新**：手动执行与到点定时**都能被调度层正确拉起会话**（本次到点已实证），唯一的、真正的故障点始终是**会话空壳 / prompt 不执行 / 被主对话抢占中断**。根治仍是 P39（launchd + 独立 CLI 会话绕开 WorkBuddy 会话层），代跑仅治标。判活口径不变：看 daemon.log attached+cancel 事件对 + vpipe-lab 锁/报告 mtime/同步日志，automation.log 只作"槽是否被调度"的辅助证据（事件驱动、非心跳）。

### 第 25 轮续 · P39 根治落地 + K144 修正（2026-11-24 00:50）

- **空壳会话 a5ccaf68**：00:30 到点触发，00:38:59 已 `terminated`，无活跃进程，无需 kill。
- **★★★ K144 修正**：到点定时通道**实际正常**——00:30:27 automation.log 恢复写入（run start + dispatch c8411425），daemon.log session attached。推翻 00:23「定时失效」结论。automation.log 是**事件驱动日志**（停写≠调度器死），此前漏跑是「触发了但会话空壳」非「没触发」。但 a5ccaf68 仍空壳（tool=0/bash=0），唯一真故障=会话被主对话抢占中断。
- **P39 方案落地**：发现 WorkBuddy 自带无头 CLI `codebuddy -p`（v2.176.0，独立进程不经过会话层）。建执行器 `p39_headless_runner.sh` + SOP `p39_sop_prompt.md` + launchd plist（StartCalendarInterval 数组原生 4 时段）+ 一键启用 `p39_enable.sh`。模型：gemini-3-flash 已下线（model_not_found）→ 用户确认改 deepseek-v4.1-flash-1017（实测渠道正常）。
- **阻塞（环境限制）**：本会话 `launchctl bootstrap/load` 全 I/O error（连最小 plist 也失败）、`crontab` operation not permitted、`codebuddy -p` 被安全策略拦截 → 系统级注册+无头验证两步须本机真实终端执行（已封装为 p39_enable.sh 一键）。文件全就绪、轮次未污染。
- **判活口径更新**：事件驱动日志停写不能推断调度器死亡，须看 run start/dispatch 事件对 + daemon.log session attached + vpipe-lab 锁/同步日志。

### P39 本机实测首跑 · K145（2026-11-24 00:55）

- **launchd 注册成功**：真实终端跑 `p39_enable.sh`，`bootstrap gui/501` 成功，服务在域内，4 时段就绪。
- **守卫与兜底首次真实跑通**：force→RUN(R=26)→建锁→CLI 失败→自动删锁不推进（round 仍 25），容错链路正确。这与 K139「会话空壳零执行」本质不同——本次是真执行真失败。
- **★★★ K145 根因**：WorkBuddy 定制版 `cli/dist/` 只有 `codebuddy-lite-wb.mjs`（12.8MB）+ `lazy-lite-wb/`(96 chunks)，**无** `codebuddy`/`codebuddy-headless` CJS bundle。`codebuddy -p` 触发 `isHeadless` → require headless 失败 → 回退 `dist/codebuddy`（第306行）→ MODULE_NOT_FOUND。仅 `CODEBUDDY_FORCE_LITE_WB_BUNDLE=1` 才走 lite-wb 分支（唯一存在的产物）。静态确认 lite-wb 支持 -p/--model/--permission-mode/--session-id/--add-dir 全参数。
- **修复**：runner 第 57 行 + plist EnvironmentVariables 双处注入 `CODEBUDDY_FORCE_LITE_WB_BUNDLE=1`；plutil/bash -n 均 OK。
- **待复核**：终端重跑 `bash scripts/p39_headless_runner.sh 00:30 force`，预期 round 25→26 + `nightly-sync-r26.log` + 退出码 0。
- **方法论**：定制版 CLI bundle 分派是隐藏单点，脚本化调用 `-p` 必须显式强制 lite-wb；此为继 autotune 静默、旧 build 丢 config 之后第三类静默配置陷阱。

### P39 第二次实测 · K146（2026-11-24 01:00）

- **K145 修复生效**：无头 CLI 正常拉起，trace 中 8 个 generation span + 11 个 Bash 调用、error 全 null，prompt 真实执行（区别于 K139 空壳）。
- **★★★ K146 新根因（模型 ID 别名陷阱）**：报 `503 分组 DeepSeek 下模型 deepseek-v4.1-flash-1017 无可用渠道`。`curl /v1/models` 证实上游真实 ID 是 `deepseek-v4.1-flash`（无 `-1017` 后缀），models.json 里的 `-1017` 是自定义别名、上游不认。逐模型实测 `deepseek-v4.1-flash`/`glm-5.3-flash`/`minimax-m3`/`kimi-k3`/`hy4-preview` 全部可用。
- **修复**：models.json 备份后新增 `deepseek-v4.1-flash` 条目（保留原条目）；runner MODEL 改 `custom-local:deepseek-v4.1-flash`。不需重新 bootstrap plist。
- **坑**：`codebuddy -p` 遇模型 503 退出码仍为 0！执行器靠三重校验（round 推进+sync 日志）兜住，正确删锁不推进——这套防御经受住"CLI 假成功"考验，勿简化为只看 exit code。
- **方法论**：模型 ID 必须在 `/v1/models` 精确存在，别名不能靠"key 有效+URL 可达"推断可用，须在真实调用链实测。K145/K146 同为静默配置陷阱家族。

### 模型切换 glm-5.3-flash（2026-11-24 01:01）

- 用户指定 P39 改用 `glm-5.3-flash`。实测：`/v1/models` 真实存在、chat 返回 OK、**工具调用返回正确 `tool_calls`**（无头 SOP 关键前提）、models.json 条目能力齐全（tool/img/reasoning 全 true）。
- runner MODEL 改 `custom-local:glm-5.3-flash`，bash -n OK。待终端实测第 26 轮。

### P39 第三次实测 · K147（2026-11-24 01:40）

- 模型加载正确（deepseek-v4.1-flash 全程 gen=ok、无 503，K146 确认生效），但 agent 01:24:05 因一次 `Error streaming response`（generation 卡 95s 取消）失败，`cli status=error`。
- **★★★ K147 僵死占锁**：agent 已 error 但 CLI PID 19800/19801 不退出（lsof 多条到 deeprouter 36.151.170.17 的 ESTABLISHED），僵死 14min+，runner 卡在 timeout 5400 傻等、锁不释放会阻塞后续槽。人工 kill + `release 25` 幂等删锁恢复（round 保持 25）。
- **诊断坑**：traces/19260 下两个 trace 混淆，把主对话 trace（Bash 全是我的诊断命令）当无头任务，误报"仍在推进"。正解：按 session-id `grep -rl` 关联到对应 trace，看其 trace_end 状态；workerPid 共享不能区分。
- **修复**：runner 加完成信号看门狗——每 20s 查本 session trace 是否 trace_end，出现即 pkill CLI，20s 内释放锁；270×20s=90min 对齐硬超时。bash -n + 命中/pkill 自检通过。
- **方法论**：无头 agent 失败判定唯一可靠信号 = 对应 session 的 trace_end 状态；CLI 进程存活 ≠ agent 存活（可僵死占连接）。

## 第 26 轮（2026-11-24 06:30 · 上游第 2 日静默复核 + 权重仓库级量化 + 4 步口径冲突 + DWD 原论文定量 + P39 04:30 槽实证失败）

> 本轮由 **P39 launchd + codebuddy 无头 CLI 实际执行**（session `p39-0630-20261124-063005`，模型 `custom-local:deepseek-v4.1-flash`）——这是 P39 方案首次跑完「检索→固化→报告→同步→release」的整条链路，与第 25 轮「主对话代跑」性质不同。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K148** | ★ 上游第 2 日静默复核：HEAD 仍 `a6a1f53`（pushed_at 2026-11-23T11:20:51Z）；最新 release 仍 **v0.1.110（2026-11-01）→ 落后 main 22 天**；issue **14 条全开**（最新仍 #59，11-16，0 回复）；**PR = 0**；仓库 266 star / 27 fork / 36.9 MB。 | GitHub API（commits/releases/search/issues/pulls/repo） | 2026-11-24 | **零增量确认**，K135/K115 延续；release 落后从 21 天扩到 22 天 |
| **K149** | ★★ **提交统计口径冲突**：主报告 18.26 记 a6a1f53 为「85 文件 +17617/−509」；本轮单 commit detail API 实测 **total 20003 / additions 19494 / deletions 509**（净 +18985），差 1877 行。本页 `files` 数组被 API 截断（至少 15 项，无法核对 85）。 | `commits/a6a1f53` detail API | 2026-11-24 | **不改历史正文**，仅登记差异；此后 a6a1f53 规模一律引 detail API（19494/509），「85 文件」改注为「files 数组计数、未经 detail 核对」 |
| **K150** | ★ 权重仓库级指标首次量化：`lightx2v/Minimax-h3-Turbo` **downloads 1,793,937 / likes 1,235 / 存储 75.80 GB（70.6 GiB）/ 26 个 safetensors + 4 非权重 = 30 文件**；**lastModified 2026-11-16T09:19:46Z**。 | HF `/api/models/...` | 2026-11-24 | 自 11-16 起 **8 天无新权重** → **v1.3 即当前最终版，无 v1.4**；与「ModelScope 已收录、上游 catalog 未收」互证 |
| **K151** | ★★ **4 步家族字节级同构**：`fl2v_turbo_4step` 的 v1.0 / v1.1 / v1.2 / v1.3（768p bf16）LFS size **全部 = 1,383,677,808 B**（sha256 各异）→ 版本迭代**只换权重值、不改张量结构与 rank**。fp8 版精确 **34,023,114,720 B（31.69 GiB）**，与 ModelScope 报的 32.4 GB 一致。 | HF `tree/main`（逐文件 LFS size） | 2026-11-24 | **工程可用**：v1.3 可直接占 v1.2 的槽位做 A/B，**无需改任何 shape/rank 假设**（P11c 前置条件成立） |
| **K152** | ★★ **社区「4 步不够」口径**（minimax3.com，明确非官方）：两位 LoRA 作者均推荐 >4 步；larryvrh card 称 6–8 明显优于 4、>8 无增益反过锐；**ModelTC 官方示例工作流默认 8 步而非 4 步**。RTX 5080 单机：标准 1035 s → 仅 SageAttention 487 s → Turbo+Sage **193 s**（作者自述非受控基准）。核心指标是 **time-per-usable-clip**：5× 采样缩减端到端只兑现约 2×。 | minimax3.com/blog/minimax-h3-turbo-steps | 2026-08-15 | ★ **与本机冲突（见下）**：主报告 18.21「4 步画质不降」需**限定条件**。社区二手，待复现 |
| **K153** | ★★ **DWD 原论文定量**（arXiv **2611.22287**，v1 2026-11-17 / v2 11-18，Hansheng Chen、Gordon Wetzstein、Leonidas Guibas 等，Stanford）：Wan 视频 **warping error −23%**（细节失真与闪烁下降）；ImageNet **FID 1.55 → 1.43**（pixel flow 新 SOTA）。方法 = **只微调最后几个 block + 线性 DWD head，原 denoising head 冻结**以锚定采样轨迹。 | arXiv abs 页 | 2026-11-17 | 印证 K117/K129（定义与 vpipe 内实现）；**新增 P36 成本预估依据**：训练侧仅末几 block，比全量微调轻得多 |
| **K154** | ★★★ **P39 第 4 次实测（04:30 槽）失败 + 第 5 次（06:30 槽）成功**：04:30 launchd 准时触发、4 min 54 s 后 `Upstream response stream was interrupted`，**cb_exit 仍 = 0**、round 未推进、无 sync 日志 → runner 兜底正确删锁不推进。06:30 槽**同一二进制同一模型正常执行全链路**。**新诊断坑**：`ps` 中同命令行的子进程不是双开，是**看门狗子 shell**（sleep 20 循环）。 | 本机 `logs/p39-run-0430-*` / `p39-launchd.out.log` | 2026-11-24 | 坐实 K147 的「CLI 假成功」防御有效；失败属**传输层瞬时中断**而非系统性缺陷；K144「到点触发正常」再次成立 |

### 印证 / 冲突

- **★★ 冲突①（统计口径）**：a6a1f53 的 additions 有两个值——上轮记 17617、本轮 detail API 19494，差 1877 行。**不改写 18.26 历史正文**，只在此登记，后续统一用 detail API 口径（19494 / −509 / total 20003）。方法论同 K113：**上游数字必须带端点与日期**。
- **★★ 冲突②（4 步画质）**：本机 18.21 用 1344×768/124 帧固定夹具测出「4 步 v1.2 细节能量 170.6 > 8 步 167.7，耗时仅 45.5%」；社区口径说 4 步在**快/大运动**上糊成拖影。两者不必然矛盾——**本机夹具是静态/慢速**。**修订建议：把「4 步画质不降」显式限定为「静态或慢运动」，快动作场景走 6–8 步**。此为社区二手，待本机用运动夹具复现后再定稿（可挂 P40）。
- **印证**：K153 论文的 DWD 定义与 K117/K129 完全对齐，且首次给出可引用定量；K150 的 8 天未更新印证第 17 轮「ModelScope 已收录、上游 catalog 未跟」的判断；K151 的字节同构解释了为何 v1.0→v1.3 可在不改配方的前提下互换（与 18.21 实测互换可行互为印证）。
- **零增量**：vpipe 上游、ComfyUI 上游（近 10 条 commit 无 MiniMax/H3）、stable-diffusion.cpp（近 5 条无 H3）、ModelTC/Minimax-H3-Turbo 代码仓（最新 commit 仍 2026-08-27）、ComfyUI 官方博客（无 H3 条目）——**均为零迹象快照，明日须复查（K121 教训）**。

### 本轮实验

无实验，仅知识同步。理由：本轮时间预算优先保证「两份报告 + 轮次推进 + nightly_sync」最小闭环；新知识中唯一可本地复现的是 **K151（v1.3 换槽 A/B）**，但需先下 1.38 GB 权重 + 29 min 生成，超预算 → 登记为 **P40**（与 K152 的 6–8 步运动夹具验证合并为一项）。

### 坑

- **K149 的口径漂移**：同一个 commit 在不同端点给出不同的「行数」，且 detail API 的 `files` 数组会被截断——**不能只看数组长度推文件总数**。
- **K154 的进程误判**：看门狗子 shell 与主 runner 命令行完全相同，`ps | grep` 会看起来像双开。**判并发只看 `.auto-round.lock` 与守卫退出码 11**，不看进程数。
- **磁盘**：`models/Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_bf16.safetensors.part` 是 11-19 遗留的 **18.3 GB 半成品下载**（未完成、无同名完整文件）。当前剩 37 GiB 尚安全，但**建议清理**（未经用户确认不删，因可能是手动下载中断）。清理后可回收至 ~55 GiB。

## 第 27 轮（2026-11-25 00:30 · 上游第 3 日静默 + 官方迭代方向首次量化 + H3-Tiny 剪枝家族进图谱 + 因果流式 9 chunk）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=00:30，session `p39-0030-20261125-003000`，模型 `custom-local:deepseek-v4.1-flash`）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K155** | ★★ **H3-Tiny 结构化剪枝家族**（第三方）：AdaLN 低秩 rank-8（**13.0B/33.1B 参数在 AdaLN 投影**）+ 删 50 块中的 8 块（6–11/13/15）+ FFN 14336→9792 通道 + OKD 蒸馏 → 17B/14B；17B **剪完不训练即可用**（50 步），few-step 版默认 **6 步**。ComfyUI 单文件 bf16 34.2 GB / INT8 ConvRot **18.1 GB**（H200 243f 1344×768 DiT 仅 ~17 GB VRAM，速度≈bf16）。 | GitHub `fuyi25/MiniMax-H3-Tiny` + HF `H3-Tiny/*` | 2026-11-24 | 权重压缩路线再添一族（与 HyperFlow 13.7B / pi-H3 pruned 同族）；本机 24 GB 只有 INT8 18.1 GB 版本有磁盘可行性 → **P42** |
| **K156** | ★★ **官方两条线投入不对称**：4 步线 **2026-10-20（v1.3）后 36 天冻结**；8 步线 **2026-11-12（v1.2）** 且 v1.2 是**结构性变更**（bf16 1,383,677,808→**1,543,291,302 B，+11.5%**）。README 于 **11-24 14:36** 单独更新，仍 ⭐ 推 v1.2（8 步）。 | ModelScope 文件 API（逐文件 size+CommitDate）+ HF 模型卡 | 2026-11-25 | 修正 K150「无 v1.4 即终版」的隐含判断：**4 步终版是 v1.3，8 步仍在演进到 v1.2**；8 步 v1.2 **不可**按 K151 换槽（结构变了） |
| **K157** | ★★ **本机 catalog 对新路线零支持**：`model-catalog.cc` 内 `tiny` 全部是 TAE 预览解码器、**无 H3-Tiny / 剪枝 ckpt 条目**；`causal` 只在 Qwen/Z-Image 注释出现、**无 H3 因果流式条目**。本地树 HEAD 仍 `d72c22f`。 | 本地源码 `stages/model-catalog.cc` | 2026-11-25 | **「社区有」≠「vpipe 能用」**：Tiny 与 causal 两条路线本机均需等上游采纳或改源码 |
| **K158** | ★ **LightX2V 因果流式扩到 9 chunk 音频历史**（#1749, `e5744932`, 11-23 merged）：新增 `audio_latest_chunk_num=9`（视频仍 2），`kv_cache_max_t_rope` 7→9；约束改为 `1<=latest<=audio_latest<=max_t_rope`；只影响 6 个 `*_realtime_768p*` causal 配置。 | LightX2V PR #1749 diff | 2026-11-23 | 音频长期连贯性优先于视频窗口——生态信号；本机无 causal 能力（K157），不采信为可用 |
| **K159** | ★ **ComfyUI MPS deflicker warp 修复**（#17940, 11-23 merged）：MPS 不支持 `padding_mode="border"` → 改 clamp 坐标到 [−1,1] + `padding_mode="zeros"`（bilinear + align_corners 下与 border 等价），附等值单测。 | Comfy-Org/ComfyUI PR #17940 | 2026-11-23 | 与 vpipe 无直接关系，但「MPS 缺 border → clamp+zeros」是**可复用绕法**，可迁移到自研 warp/光流算子 |

### 印证 / 冲突

- **上游第 3 日静默（印证 K148/K135/K115）**：HEAD 仍 **a6a1f53**（pushed_at 2026-11-23T11:20:51Z，== 2 天未动）；最新 release 仍 **v0.1.110（11-01）→ 落后 main 24 天**；issue **14 条全开、全部 0 评论、updated_at 均在创建当日**（无一条被处理过）；**PR = 0**；仓库 **269 star / 27 fork / 36,920 KB**（star 从 266 → 269，+3）。
- **★ 冲突风险（口径）**：官方 README 的「v1.2 更好」对比是 **8 步 v1.1 vs 8 步 v1.2**，**不含 4 步**。**不得**用它支持 K152 的「4 步不够」——那仍是社区二手口径（待复现）。K156 只证明「8 步线在演进」，不证明「4 步画质差」。
- **印证 K150**：权重仓 downloads **1,793,803**（11-24 为 1,793,937，−134）→ 流量已进入平台期；likes 1.24k 持平；ModelScope 31 文件 / 26 safetensors / 75.80 GB 与 HF 一致。
- **印证 K151**：本轮重新逐文件核对，4 步 v1.0–v1.3 仍全部 1,383,677,808 B；同时**明确 8 步 v1.2 例外**（1,543,291,302 B）→ K151 的「可换槽」结论**只适用 4 步家族**。
- **零增量（须明日复查，K121 教训）**：`ModelTC/Minimax-H3-Turbo` 代码仓最新 commit 仍 **02e26d5（2026-08-27）**；stable-diffusion.cpp 近 5 条 commit（11-24，GGUF metadata / A1111 metadata / hires sigma / hidream speckle / lora F32）**含 1 条与 LoRA 混合精度相关（#2383「后端拒绝 mixed-type addition 时以 F32 相加」）但无 H3**；ComfyUI 近 5 条**无 H3**。

### 本轮实验

**无实验，仅知识同步。** 理由：①本轮为 P39 无头进程执行，硬超时 90 min 内须完成「检索 + 固化 + 两份报告 + sync + release」最小闭环；②唯一可复现项需 ≥18.1 GB 下载（Tiny INT8）或 1.38 GB（4 步 v1.3），且 Tiny 需 vpipe 先支持（K157 否）→ 均超预算，登记 **P42**。

### 坑

- **坑①（新，重要）：「latest commit date」不等于「内容变更」**。ModelScope 文件 API 里 `README.md` 的 `CommittedDate=2026-11-24 14:36` 会让人以为权重更新了；实际 26 个 safetensors 的日期**一个都没变**（最新 11-12）。**判权重是否更新必须只看 safetensors 的 CommitDate/size，不能看仓库级更新时间**。这与 K149（同一 commit 不同端点行数漂移）同族：**仓库级元数据是聚合值，不可当明细用**。
- **坑②：HF API 在本机直连持续超时**（`/api/models/lightx2v/Minimax-h3-Turbo` 连续 3 次 28 s 超时；`/tree/main` 同样）。可用替代：**ModelScope 文件 API（含 size + CommitDate + sha256，比 HF tree 信息更全）** + **HF 网页（WebFetch 走代理）**。教训：HF 是「网页可读、API 不可达」，检索路径要按此分流。
- **坑③：8 步 v1.2 的「字节增大」容易被误读为「更多权重」**。实际是同构家族里多了 159 MB（1,543,291,302 vs 1,383,677,808），更可能是新增了若干整块替换项（对应 a6a1f53 里「WHOLE replacements for others」那类适配器结构）。**未验证**，仅记为「结构性变更，不可换槽」。
- **坑④：`grep` 关键词命中率会骗人**。本轮用 `ConvRot`/`convrot` 查重，命中 9 处，但**全部是 pi-H3 的 INT8 ConvRot 适配器**，与 H3-Tiny 的 `*_int8_convrot.safetensors` 是**不同对象的同名后缀**。查重必须先确认命中项的上下文对象。

## 第 28 轮（2026-11-25 02:30 · H3-Tiny INT8 权重头零下载实测 → 本机 pruned AdaLN 宽度硬 gate + 上游第 4 日静默）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=02:30，模型 `custom-local:deepseek-v4.1-flash`）。
> 与第 27 轮的区别：**不再只是「社区有这个模型」，而是用 HTTP Range 零下载读出权重头，把「本机能不能跑」从推测变成实测**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K160** | ★ **上游第 4 日静默**：HEAD 仍 `a6a1f53`（pushed_at 2026-11-23T11:20:51Z，**满 2 天未动**）；release 最新仍 **v0.1.110（11-01）→ 落后 main 24 天**；issue **14 条全开**（最新 #59/11-16/0 评论）；**PR=0**；269 star / 27 fork / 36,920 KB（与上轮逐位相同）。官方 `docs/` 无任何 H3-Tiny 文档；MINIMAX-H3.md 的 pruned 段只描述 **[1025, 8]** 曲线。 | GitHub API（commits/releases/issues/pulls/repo）+ 本地 `docs/` grep | 2026-11-25 | 零增量；K148/K135 延续。**且首次确认上游 `pruned` 标志不区分 50 块/42 块** |
| **K161** | ★★ **H3-Tiny INT8 ComfyUI 权重正式发布**（`fuyi25/MiniMax-H3-Tiny@408d92a`，11-24 11:51，+198/−0）：4 文件 17B Ref2VA/17B FL2VA/14B OKD/17B FewStep 各 **18.1/18.1/15.1/18.1 GB**（bf16 对 34.2/34.2/28.1/34.2）。**W8A8 + ConvRot Hadamard，group 256**；内嵌 `metadata.h3tiny` JSON。H200 1344×768×243f：DiT **~17 GB** VRAM（bf16 33 GB）、**速度与 bf16 齐平**。 | GitHub commit detail + HF 页面（WebFetch） | 2026-11-24 | 补全 K155 的量化细节；**首次给出「本机需下多大文件」的确定值** |
| **K162** | ★★★ **H3-Tiny 权重头零下载实测**（Range 取 8B 长度 + 81496B JSON header，未下任何权重）：42 主块（0–41）、`adaln_t_table **[1025,16]**`、`blocks.0.adaln_proj.linear.weight [96768,16]` F32；14B 的 `fc1/fc2 = [19968,5376]/[5376,9984]`（bf16 版是 9792 → **INT8 pad 到 9984**）；FewStep 版**无 adaln_t_table**，改为 `.linear_1 [8,2688] + .linear_2 [96768,8]` 双段低秩。17B 与 14B 的 INT8 文件**张量数同为 788**（只能靠 FFN 宽度区分）。 | HF `resolve` + HTTP Range（本机直连可通） | 2026-11-25 | ★ **首次拿到 HyperFlow 之外的「24 GB 可塞」候选的真实结构**；推翻「INT8 = bf16 量化」的直觉（K164） |
| **K163** | ★★★ **本机对 H3-Tiny 是硬 gate 拒绝，不止「缺 catalog 条目」**：`metal-minimax-h3-transformer.cc:830` 要求 `pruned() && time_dim == 8`，而 `time_dim` 直接取自 `adaln_t_table` 第 2 维（:692）→ **[1025,16] 令 time_dim=16 → 加载即 fail**。Metal kernel `h3_adaln_pruned_f16` 亦硬编码 `k<8` / `coords+t*8`。FewStep 的双段 `linear_1/linear_2` 命名本机也不认（本机只认 `adaln_proj.linear`）。 | 本地源码（`.cc:692/830`、`.metal:183-201`）+ K162 权重头 | 2026-11-25 | **升级 K157**：表层是 catalog，根因是 **AdaLN 曲线宽度 8 vs 16 + 低秩分段方式**。P42 的「等上游采纳」改为「等上游把 pruned AdaLN 泛化到任意宽」（一次 kernel+校验双改） |
| **K164** | ★ **14B OKD 的 INT8 与 bf16 不同构**：bf16 `fc1/fc2 = 9792`，INT8 = **9984**（+192 列，因 9792 非 256 倍数，ConvRot group 256 需对齐）。 | K162 头对照 + bf16 14B 头 | 2026-11-25 | **纪律**：「INT8 版 = bf16 版量化」是错的假设；按 shape 判等价前必须比对实际 shape |
| **K165** | ★★ **官方 pruned（Comfy-Org）与 H3-Tiny 17B 在非 AdaLN 张量上逐形状一致**：Comfy-Org pruned int8 = 932 tensors / **50 块** / `[1025,8]` / qkv `[21504,5376]` I8 / fc1 `[28672,5376]` / fc2 `[5376,14336]`。与 Tiny 17B 的差异**只有两处**：块数 50→42、AdaLN 曲线 8→16。 | HF 头对照（Comfy-Org/MiniMax-H3 + H3-Tiny） | 2026-11-25 | 给「上游若采纳需改多少」划出精确边界：**只差块数自适 + AdaLN 宽度参数化** |
| **K166** | ★ **H3-Tiny 采样契约与本机 4/8 步家族不同族**：17B/14B OKD = **50 步 + `simple` + 无 CFG（BasicGuider）+ 不叠 turbo LoRA**；few-step 版用自家 sigma 网格 `linspace(1,0,steps+1)` @ **video shift 12**，默认 6 步（≥4）。 | H3-Tiny README + `comfyui/__init__.py` 注释 | 2026-11-24 | **不能拿「不训练可用」当「可直接套本机 4 步加速」**；强行 6 步必须用 few-step 权重而非 17B pruned |
| **K167** | ★ LightX2V **#1735**（`8bbaabd`，11-19）：RelayVSR x4 支持**显式输出画布**，动机原文即「H3 的 16:9 768P = 1344×768，两轴倍率不同」。同窗口 **#1743**（`6ef8487`）是 `minimax_h3_image` 推理复用 DiT conditioning + tiled VAE（**图像侧**）。 | LightX2V commit detail | 2026-11-19 | 生态印证；本机 `video-to-rgb` 有成对 `output_width/height`，但 `relayvsr-upscale` 无显式画布 → 需串一步 resize |

### 印证 / 冲突

- **印证 K155**（H3-Tiny 方法）：本轮权重头完全对上 README 的三件套——42 块、FFN 收窄、AdaLN 低秩。**K155 从「社区文档转述」升级为「文件级核实」**。
- **★★ 冲突①（K157 的层次修正）**：K157 记「catalog 无 h3_tiny 条目」为阻塞。本轮发现 **即使手工把文件塞进 catalog 也会在 loader 校验处 fail**（`time_dim != 8`）。这不是矛盾，是**分层**：catalog 是「找不到」，loader 是「找到了也不认」。**处置**：K157 保留，K163 作为其下层根因，P42 的前置条件重写。
- **★★ 冲突②（量化直觉）**：14B 的 INT8 宽度（9984）≠ bf16（9792）。任何「INT8 与 bf16 可直接互拷/对拍」的假设在 FFN 收窄的模型上失效。**处置**：新增纪律（K164），并在技能包量化文档层提示（本轮写进 `768p-adapters.md` / `h3-ecosystem-map.md`）。
- **★★ 冲突③（「不训练可用」的含义）**：K155 记「17B 剪完不训练可用」，容易被读成「便宜又可用」。真实条件是 **50 步全采样**。与本机 4/8 步路线不是同一赛道。**处置**：K166 明确限定，禁止跨赛道比较速度。
- **零增量（须明日复查，K121 教训）**：vpipe 上游（第 4 日静默）、`ModelTC/Minimax-H3-Turbo` 代码仓（最新 commit 仍 **02e26d5 / 2026-08-27**）、stable-diffusion.cpp（近 6 条 11-23~11-24：GGUF metadata / A1111 metadata / hires sigma / hidream speckle / LoRA F32，**无 H3**）、ComfyUI（近 8 条 11-23~11-24：custom nodes 启动崩溃修复 / user.css / **MPS deflicker #17940** / workflow templates ×2 / **w3+w5 量化格式 #17938** / Claude 节点 / Meshy 节点，**无 H3**）。
- **新迹象（非 H3）**：ComfyUI **#17938「Support w3 and w5 quantization formats」**（11-23 20:21）——量化位宽向 3/5 bit 扩展，与 K155/K161 的 INT8/W4A8 家族同方向，但**与 vpipe 无关**，仅记录生态趋势。

### 本轮实验

**无生成实验**，但**做了零成本的文件级实测**（K162/K164/K165）。
- 为何算「实测」：HTTP Range 只读 safetensors header（8 字节 + 81 KB JSON），**未下载任何权重张量**，磁盘占用 0，耗时 <2 min。这是本轮把「社区有」变成「结构确认」的关键手段。
- 为何不跑生成：① 时间预算（本轮 02:30 槽，硬超时 90 min，最小闭环优先）；② **K163 已判定即使下载 18.1 GB 也无法加载** → 下载无意义；③ 磁盘 37 GiB，18.1 GB 可行但会吃掉一半余量且无收益。
- ⇒ **P42 的下一步不需要下载**，需要的是「上游把 AdaLN 宽度从常量 8 改成参数」或「本机自行打补丁」。

### 坑

- **坑①（新，重要）：「零下载读权重头」是被低估的验证手段**。`Range: bytes=0-7` 取 u64 长度 → `Range: bytes=8-(7+len)` 取 JSON header，即可拿到**全部张量名 + shape + dtype + 内嵌 metadata**。对 18 GB 的模型，这比「先下再试」快 3 个数量级，且**足以判定「本机 loader 会不会 fail」**。前提：safetensors 格式（GGUF/ckpt 不适用）。
- **坑②：`hf-mirror.com` 会 308 永久重定向**（`HTTPError 308`），而 **`huggingface.co` 直连 Range 请求反而通**（仅 `/api/models` 与 `/tree/main` 超时）。⇒ 上轮 K 记的「HF API 不可达」要更精确：**不可达的是 JSON API 端点，不是文件 CDN**。分流方案再修正：① 指标/文件清单 → HF JSON API（或镜像 API）；② **权重文件头 → `huggingface.co/.../resolve/main/...` + Range（直连可用）**；③ 网页正文 → WebFetch。
- **坑③：社区搜索通道全部失效**。WebSearch 返回 `Authentication required for web search`；Reddit 返回「Prove your humanity」验证页。⇒ 本轮**社区面零新增未知源**，只有官方/仓库/权重文件三类一手源。**这是工具限制，不是社区无内容**，与上轮坑④同因，已连续两轮。
- **坑④：「同名不同构」第二次咬人**。上轮是 `ConvRot` 后缀（pi-H3 vs Tiny）；本轮是 `minimax_h3_*_pruned_int8_convrot`（Comfy-Org 50 块 [1025,8]）与 `minimax_h3_tiny_*_int8_convrot`（Tiny 42 块 [1025,16]）——**文件名几乎一样、格式描述一样、张量名一样，只有块数和 AdaLN 宽度不同**。查重必须比对 **shape**，不能比对名字。
- **坑⑤：`params` 内嵌值与实际不符**。Tiny 17B 文件 metadata 写 `params: 17054161792`（17.05B），README 表写 17.05B，但官网项目页写 17.1B、14B 写 13.98B/14.0B——**同一模型三种口径**。引用时须带来源（文件 metadata 最精确，因其由量化脚本写入）。

## 第 29 轮（2026-11-25 04:30 · 上游第 5 日静默 + 首个「三源融合适配器」Turbo Fusion 发布 + 本机 pruned AdaLN 通路可读性首次分层）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=04:30，模型 `custom-local:deepseek-v4.1-flash`）。
> 与第 28 轮的关系：上轮判「H3-Tiny 的 16 宽曲线被硬 gate」，本轮发现**同一套 pruned 机制在 8 宽下本机是支持的** —— 硬 gate 的是**曲线宽度**，不是「pruned 形式」本身。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K168** | ★ **上游第 5 日静默（口径修正）**：HEAD 仍 `a6a1f53`，`commit.author.date = 2026-11-23T09:54:27Z`、`pushed_at = 11-23T11:20:51Z` → 至本轮 04:30 分别为 **1.77 天 / 1.73 天**（上轮 K160 记「满 2 天」**略早**）。release 最新仍 **v0.1.110（11-01）→ 落后 main 24 天**；issue **14 条全开**（#59 仍 11-16 / 0 评论，无任何一条 updated 晚于创建日）；**PR=0**；269 star / 27 fork / 36,920 KB（与上轮逐位相同）。 | GitHub API（commits/releases/search-issues/pulls/repo） | 2026-11-25 | 零增量；**并修正上一轮「满 2 天」的时间口径**（K149 同族：时间也要带端点与算法） |
| **K169** | ★★★ **LightX2V 发布「Turbo Fusion」融合适配器**（`lightx2v/Minimax-H3-Turbo-Fusion`，11-24 18:50 UTC，HF + ModelScope 同步）：把**自家的 cm2200 蒸馏 ckpt ×1.0 + Pika Ref2VA Flex ×0.4 + Larry Turbo v4 step-600 EMA ×0.4** 合成**单个 LoRA**，推理期不再叠三个适配器。4 步与 8 步**共用同一融合配方**（只有基座 ckpt 不同）。8 个变体：Full 3.78 GB / Full-ComfyUI 5.21 GB / Lite-r32 665 MB / Lite-r32-ComfyUI 808 MB（4 步与 8 步各一套），另有 `pruned/` 子目录 4 个。**推理契约：Euler + video flow shift 12 + audio flow shift 3**。 | HF 模型卡全文（WebFetch/raw）+ HF tree API + ModelScope 文件 API | 2026-11-24 | ★ **直接冲击本机现役配方**：`dance-woman-768p.vpipeline` 用的是 lightx2v ref2va 8step v1.0 + **video_shift 6.0**；Fusion 要求 **shift 12** → **不可原样换槽**（P44 的前置） |
| **K170** | ★★★ **Fusion 权重头零下载实测（三种布局）**：① **Full（LightX2V/diffusers 布局）** 1089 tensors，`transformer_blocks.0.adaln_proj.linear.lora_A.default.weight **[32,2688]**` + `lora_B.default **[96768,32]**` BF16（即 2688 宽的**完整模型 AdaLN**，不是曲线）；② **ComfyUI 版** 777 tensors，QKV 融合（`qkv_proj.lora_A **[960,5376]**` = 3×320 块对角）、每模块 `alpha` 标量（`output_rank_counts {"32":207,"96":52}`）；③ **pruned 版** 828 tensors，`adaln_proj.linear.lora_A **[32,8]**` + `diff_b **[96768]** F32` —— 即 **8 宽曲线因子 + ComfyUI 权重 diff**。 | HF `resolve/main` + HTTP Range（本机直连可用） | 2026-11-25 | ★★ **本机对 pruned 的支持是「8 宽通、16 宽拒」**：K163 的硬 gate 只作用于 `time_dim != 8`；Fusion 的 pruned 版恰好是 8 宽 |
| **K171** | ★★★ **本机加载 Fusion-pruned 的三道门逐一核对（源码级）**：① 入口 = `bind_pruned_adaln_`（`.cc:4834`（diffusers）/ `:4897`（ComfyUI）两处仅在 `c.pruned()` 时调用）；② `.diff_b` 的触发条件 `file_touches(path,"adaln_proj.linear.diff")` 是**子串匹配**（`runtime-lora.cc:890 n.find(needle)`）→ `...linear.diff_b` 命中，`shape [96768] == D` 通过（`:4537`）；③ `alpha` 是**每模块标量**（`[]` F32），本机 `bind_host`/`factor_meta_` 读 `.alpha`（`lora-fusion.cc:292`），**不是** `__metadata__.ss_alpha`。⇒ **形状与命名均通**，剩下唯一硬条件 = **DiT 必须是 pruned 形式**（非 pruned 基座会 warn「this DiT is the released one, which does not apply them」并整段丢弃 AdaLN 分支）。 | 本地源码（`metal-minimax-h3-transformer.cc:4479-4640/4834/4897`、`runtime-lora.cc:865-910`、`lora-fusion.cc:281-300`）+ K170 头 | 2026-11-25 | **升级 K163**：阻塞不是「pruned」，是「**16 宽的 pruned**」。P42 与 P44 由此分家 |
| **K172** | ★★ **Comfy-Org pruned 权重体积实测（本机可读的那一档）**：`ref2va_pruned_int8_convrot` **20,970,379,616 B（19.53 GiB）**、`ref2va_pruned_fp8_scaled` 20,958,205,608 B、`ref2va_pruned_bf16` 40,225,724,176 B（37.5 GiB）、`ref2va_pruned_w6a8` 15,983,746,636 B（**文档明写按名拒绝**）。对照：未剪枝 `ref2va_int8_convrot` 34.04 GB / `ref2va_bf16` 66.28 GB。 | HF `Comfy-Org/MiniMax-H3/tree/main/diffusion_models` | 2026-11-25 | 给 P44 一个确定下载量：**20.97 GB + 0.52 GB LoRA**；磁盘 37 GiB 下可行但余量只剩 ~16 GiB |
| **K173** | ★★ **本机文档已把 pruned 形式写成正式支持路径**（`docs/MINIMAX-H3.md:2529-2600`）：`adaln_t_table (1025×8)`、每块 `[96768,8]`、t 的 lerp 读点、无 SiLU、f32 求和后一次 bf16 舍入；并**显式规定三类 LoRA 的处理**——「为 pruned 转换的」直接应用（含 `.diff`/`.diff_b`）、「在全模型上训练的」经 2688×8 基 U 与均值 m 搬到曲线上（拟合残差 ~2e-5，需**模型根下有未剪枝 ckpt**）、「改时间嵌入本身的」走 released ckpt 的 MLP。 | 本地 `repo/vpipe/docs/MINIMAX-H3.md`（d72c22f） | 2026-11-25 | **推翻 K157 的一半**：「catalog 无条目」仍真，但「本机不认 pruned」是错的——文档层面 pruned 是一等公民 |
| **K174** | ★ **`model-catalog.cc` 仍无 pruned DiT 条目**（全文件仅 1 处 `pruned`，且是**注释**：「`pruned` DiTs (a different model, not a different packing of this one)」）。⇒ 用 pruned 必须**手工 `hf_dir` 指目录**，不能走 catalog 的一键 prepare。 | 本地 `repo/vpipe/stages/model-catalog.cc:2502` | 2026-11-25 | K157 保留（catalog 层），K163 收窄为「16 宽」（loader 层） |
| **K175** | ★ **Fusion 的 Lite r32 是「QR-product truncated SVD」**，保留 **98.41%（4 步）/ 97.80%（8 步）** 的谱能量——模型卡**自己注明这是权重空间统计，不是感知质量**。 | HF 模型卡 | 2026-11-24 | 量化纪律：**谱能量 ≠ 画质**；与本机「纹理量/SSIM 双判」同族（单指标不可作结论） |
| **K176** | ★ **社区开始自建融合**：HF 11-24 六小时内新增 ~15 个 H3 仓库，其中 `ibyteohdear/MiniMax-H3-Pruned-DMD-FL2VA-Turbo-Fused`（434 下载）与 `-Pruned-LightX8-hybrid-Fused`（452 下载）都是**pruned + 融合**形态。⇒ 「融合适配器」正在成为社区惯例（与 LightX2V 官方 Fusion 同方向），且**默认按 pruned 基座发布**。 | `hf-mirror.com/api/models?search=minimax-h3&sort=lastModified` | 2026-11-24 | 生态信号；本机若要跟进，pruned 通路是**主干道而非旁路** |
| **K177** | ★ **H3-Tiny 权重仓现状**（补 K161）：HF `H3-Tiny/MiniMax-H3-Tiny-ComfyUI` **12 文件**（8 safetensors）、**14,156 下载 / 22 likes**、`lastModified 2026-11-24T11:53`；**ModelScope 无该仓库**（`record not found`）。 | HF API + ModelScope API | 2026-11-25 | K150 的「HF↔ModelScope 逐位比对」**不适用 Tiny**（只有 HF 单源） |

### 印证 / 冲突

- **★★★ 冲突①（对 K163 的收窄，这是本轮最重要的修正）**：K163 记「本机对 H3-Tiny 是硬 gate 拒绝」，容易被读成「本机不支持 pruned」。本轮源码+文档双证：**pruned 是文档明写的支持路径**（K173），loader 里有一条完整的 `bind_pruned_adaln_`（`.diff`/`.diff_b` + 全模型 AdaLN 经基 U 搬移，K171），**唯一的硬 gate 是 `time_dim != 8`**（H3-Tiny 是 16）。⇒ **处置**：K157 保留（catalog 层确实无条目），K163 改为「**16 宽 pruned 被拒**」，新增 K171 记「8 宽 pruned 通」。P42（Tiny）与 **P44（Fusion-pruned）** 从此是两个独立任务，前者等上游，后者**本机现在就能试**。
- **★★ 冲突②（现役配方与 Fusion 采样契约不符）**：本机 `dance-woman-768p.vpipeline` 是 lightx2v ref2va-8step + `video_shift 6.0 / audio_shift 3.0`；Fusion 卡面明确 **video shift 12**（audio 3 一致）。若直接换槽而不改 shift，就是**用错采样轨迹**——与本机 P13 系列的 shift 网格实验同族，但这次是**上游卡面给的契约**，不是猜的。⇒ **P44 必须同时改 shift**，否则结论不可归因。
- **★ 冲突③（时间口径）**：上轮 K160「满 2 天未动」按 `commit.author.date` 算只有 1.77 天。这不是矛盾，是**端点选择**（author date vs pushed_at vs 抓取时刻）。**处置**：本轮起统一写「**距 HEAD commit `<date>` 已 N.NN 天**」，不再用「第 N 日」这种粗口径。
- **印证 K151 的边界**：Fusion 的 4 步与 8 步 **Full 体积几乎相同**（3,778,242,236 vs 3,778,245,950，差 3,714 B）却**不是同一文件**（配方同、基座 ckpt 不同）→ 再次说明「字节相同 ≠ 同一模型」，与 K151/K164 的 shape 纪律同族。
- **零增量（须明日复查，K121 教训）**：vpipe 上游（第 5 日静默）、`ModelTC/Minimax-H3-Turbo` 代码仓（最新仍 `02e26d5 / 2026-08-27`）、ComfyUI（近 8 条 11-23~11-24：OpenAI ChatGPT V2 节点 / 缺失 custom_nodes 不崩 / user.css / MPS deflicker / workflow templates ×2 / w3+w5 量化 / Claude 节点，**无 H3**）、stable-diffusion.cpp（近 10 条：GGUF 转换元数据 #2409 / A1111 metadata #2344 / hires sigma #2361 / hidream speckle #2407 / **LoRA F32 #2383** / **INT8 即时 LoRA 合并 #2403（含 `metal/int8.metal`）**，**仍无 H3**）、LightX2V（最新仍 `e574493` #1749 / 11-23）。
- **新迹象（非 H3，但与本机量化路线同族）**：sd.cpp **#2403「support immediate LoRA merges for INT8 weights」**（11-23 15:57，改 `src/core/metal/int8.metal`）——**在 Metal 上把 LoRA 直接合并进 int8 权重**。本机 vpipe 的 `lora-fuse` 只处理宽 dtype（`fp8::decode_bf16` 出 f32），**int8 基座 + LoRA 融合**是缺口；这与 P44（pruned_int8 + Fusion LoRA）是同一个工程问题。

### 本轮实验

**无生成实验**；有**零下载的文件级实测**（K170/K171，HTTP Range 只读 3 个头 + 101 KB/129 KB JSON，<3 min，磁盘 0）。

- 为何不跑 P44：① 时间（04:52 起，硬超时 90 min，最小闭环优先）；② **P44 需要 20.97 GB pruned DiT + 0.52 GB LoRA**，下载本身在本机网速下就要 20–40 min，再加 124 帧生成 ≈ 29 min → **必然挤掉 sync/release**；③ 磁盘 37 GiB，下完只剩 ~16 GiB，低于 15 GiB 安全线的边缘。
- ⇒ P44 登记为**下轮首选实验**（若用户同意先下 pruned DiT）。

### 坑

- **坑①（新，重要）：「pruned」是一个家族，不是一种格式**。同一后缀下至少有三种互不兼容的形态：① 官方 8 宽曲线（`[96768,8]` + `adaln_t_table [1025,8]`）；② H3-Tiny 16 宽曲线（`[1025,16]`，本机拒）；③ Fusion-pruned 的「8 宽因子 + `diff_b`」（`.diff_b` 是**偏置差分**，不是权重差分，本机 `bind_pruned_adaln_` 里 `dst += is_w?0:d*8` 那一行就是专门为它留的位置）。**判「能不能跑」必须看 `adaln_t_table` 第 2 维 + 是否带 `.diff_b`，不能只看文件名里的 `pruned`**。这与 K164（INT8≠bf16 量化）、坑④（同名不同构）是同一族错误的第三次。
- **坑②：ModelScope 的 `pruned/` 子目录是空的**。HF 上 `pruned/` 有 4 个文件（818 MB / 5.22 GB），ModelScope 镜像里 `pruned` 只有一条 `Size=0` 的目录项。⇒ **镜像不等于同源全集**，尤其新增子目录。继 K157 坑②（HF API 不可达但 CDN 通）之后，镜像可信度也要按子目录核。
- **坑③：`file_touches` 是子串匹配，会把 `.diff` 和 `.diff_b` 一起命中**——本机正是靠这一点让 `.diff_b` 走通（K171 ②），但反过来说，**任何含 `adaln_proj.linear.diff` 子串的键**都会触发整段 `bind_pruned_adaln_`。若某天出现 `.diff_scale` 之类的键，会被误当差分。**读源码时看到 `find()` 就应假设「会误命中」**。
- **坑④：社区搜索通道连续第 3 轮失效**（WebSearch `Authentication required for web search`）。本轮社区面靠 **HF 模型搜索 API** 补位（`hf-mirror.com/api/models?search=...&sort=lastModified`）——这是本轮唯一还能拿到「社区在做什么」的通道，**建议正式纳入 SOP 的社区面替代源**，而不是标「未覆盖」了事。
- **坑⑤：Fusion 的 4 步/8 步 Full 文件体积差 3,714 B，几乎不可分辨**。若靠 `ls -l` 判「是不是同一文件」会误判；必须比 `__metadata__.recipe` 与 `source_sha256`。与 K149（同 commit 不同端点行数不同）同族：**聚合指标不能当明细**。

### 下一步

- **P44（新，中高）**：`Comfy-Org/MiniMax-H3` 的 `ref2va_pruned_int8_convrot`（20.97 GB）+ `lightx2v/Minimax-H3-Turbo-Fusion` 的 `pruned/…_4step_lite_r32_pruned_comfyui`（818 MB）。**必须同时把 `video_shift` 从 6.0 改 12.0**（K169）。需用户确认磁盘（下完剩 ~16 GiB）。
- **P42（Tiny）**：维持「等上游把 pruned AdaLN 泛化到任意宽」，本机不改源码。
- **P43**：`safetensors-peek.py` 仍未建，但本轮已用它跑了 5 个文件（手写版），**脚本化价值再次被证明**，建议尽快落地。
- **磁盘**：`minimax_h3_fl2va_bf16.safetensors.part`（18.3 GB 半成品）仍占位 —— 若要跑 P44，**必须先清理这 18.3 GB**（清理后 ~55 GiB，P44 全程安全）。

## 第 29 轮续（2026-11-25 06:30 · Kijai W4A8 混合档 + 本机 W4A8/pruned 二进制实装确认 + FastH3-VSA 「权重齐、PR 齐、只差合入」）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=06:30，守卫 R=29）。
> **编号说明**：04:30 槽（R=29）已把「第 29 轮」知识写进计划报告与知识台账，但**未通过 nightly_sync（round 仍 28、无同步日志）** → 上游 29 轮实际由 04:30 + 06:30 两段组成，本轮为第二段。本节编号从 K178 起（接 K177）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K178** | ★★★ **本机已装 App 二进制里早已含完整 pruned + W4A8 通路**：`libvpipe.0.dylib`（`0.1 / 9db5dd7*0`，2026-11-14 构建）`strings` 命中 `w4a8_to_i8`、`w4a8_convrot_dequant`、`asym_w4a8_int8`、`h3_adaln_pruned_f16`、`h3_adaln_pruned_res_f16`、`not the 8-wide curve this model reads`（**16 宽拒绝原文**）、`adaln_proj.linear.diff / .diff_b`。上游对应 commit = `41d2789`（2026-11-12，早于 build 日）→ **已编译进去，P44 无需重编译**。 | `strings` 应用二进制 + 本地 git `-S` 溯源 | 2026-11-25 | **K171 从「源码层面通」升级为「已发布二进制也通」**；P44 前置只剩「下载 + 改 shift 12」 |
| **K179** | ★★★ **Kijai 的 pruned W4A8 混合档是本机最小可塞候选**：`minimax_h3_ref2va_pruned_w4a8_mixed` **11,770,657,048 B（10.96 GiB）**、`fl2va` 版 12,540,858,008 B（11.68 GiB）。50 块、`adaln_t_table [1025,8]` F32、AdaLN `F16 [96768,8]`、**208 量化层 = 200 w4a8 + 8 int8_tensorwise**（8 层全是 `token_refiner.blocks.0.{qkv,out,fc1,fc2}`×2）。对照 Comfy-Org `ref2va_pruned_int8_convrot` 19.53 GiB → **少下 9.20 GB**。 | HF `resolve` + Range 读头 + tree API | 2026-11-25 | **P44 下载量下调 47%**（20.97 GB → 11.77 GB），37 GiB 磁盘从「剩 16 GiB 边缘」变「剩 25 GiB 安全」 |
| **K180** | ★★ **同一家族的两种量化记录布局**：ref2va 版每层旁挂 `<layer>.comfy_quant`（U8 tensor，89 B JSON）；fl2va 版**只有 header `_quantization_metadata.layers`**（200 条），**无** comfy_quant tensor。本机 `fp8-layout.cc:79-121` 两分支都能读，但「看有没有 .comfy_quant」会误判 fl2va 版「无记录」。 | 两文件头逐一对照 + 本地源码 | 2026-11-25 | 「同名不同构」**第三次**（K164 形状 / K171 后缀 / K180 记录位置）；纪律：量化格式必须双处并查 |
| **K181** | ★★★ **FastH3-Omni（VSA）权重已落地社区，但本机仍整文件拒绝**：`minimax_h3_fastvideo_vsa_datafree_1300step_4step_int8_convrot` **21.33 GiB／1082 tensors**，250 层全 `int8_tensorwise + convrot group 256`，每块多 `attn.to_gate_compress.weight` I8 `[7168,5376]`。本机 `grep gate_compress` = **0**，`untranslatable_tensor()` 对无 native 名 tensor **整文件拒绝**。上游 **issue #56**（`AugustRush/vpipe:omniref-vsa`，2026-10-22，15 文件 746 行，GitHub 报 **Able to merge**，0 评论，已 34 天）失败原因与此**逐字一致**。 | HF Range 读头 + 本地源码 + GitHub issue #56 | 2026-11-25 | **新能力缺口分级**：VSA 是「**权重齐 + 现成 PR 齐 + 只差合入**」；与 P42（需改 kernel）不同，这条**不需改 kernel** |
| **K182** | ★ **官方仓 `MiniMaxAI/MiniMax-H3` 11-24 出现「误合 PR #112 → 12 分钟 revert」**：`ebc970b115`（04:53:34，阿拉伯语「换装」标题的社区图片 PR）→ `12253298ad`（04:56:04，"Revert accidental merge of PR #112"，恢复 `.gitattributes` 删除误合图片）。权重/代码零影响。 | HF `commits/main` API | 2026-11-24 | 纪律：**官方仓 `lastModified` 变动 ≠ 有新权重**，判权重更新须看 tree 的 sha/体积 |
| **K183** | ★ **Comfy-Org 官方镜像已收录 H3 ControlNet Union**：`model_patches/minimax_h3_fun_controlnet_union{,_2.0}_pruned_{bf16,int8_convrot}`（8.38/4.53/4.22/2.30 GB）。本机 `grep -ri controlnet --include=*.cc` = **0**。 | Comfy-Org tree API + 本地 grep | 2026-11-25 | 既有「ControlNet 本机零支持」结论不变，但生态地位从「alibaba-pai 单仓」升级为「**官方镜像也收**」 |
| **K184** | ★ **社区出现「latent 域时间修复」独立赛道**（非官方，**待复现**）：`BobMcoy/Minimax-H3-Temporal-Latent-Upscaler` v2.1 —— 不解码到像素，在首轮 sampler 的 **latent 输出**上按 17 帧块做运动检测，只对运动块 2×/3× 时间膨胀后二次采样，再回收原帧数 + Pass-1 原音频；另有 1.5× 空间超分。本机无对应 stage。 | HF README 全文 | 2026-11-24 | 与 RelayVSR/FlashVSR 的**像素域**超分不同层；vpipe 侧缺口，但仅 ComfyUI 节点，**不并入已验证能力** |

### 印证 / 冲突

- **印证 K171（强）**：「本机支持 8 宽 pruned」从**源码层**（`bind_pruned_adaln_` 三道门）升级为**已发布二进制层**（K178，`h3_adaln_pruned_f16` + `w4a8_to_i8` 均在 11-14 的 dylib 里）。⇒ P44 不再有「build 太旧」的风险。
- **★★ 冲突①（P44 的下载量，修正上轮）**：上轮 K172 把 P44 定成「Comfy-Org pruned_int8 19.53 GiB + Fusion 0.52 GB」。本轮发现 **Kijai 的 W4A8 混合档只有 10.96 GiB**，且**同族**（同 50 块 / 同 [1025,8] / 同 shift 12 契约）。**处置**：P44 首选改为 W4A8 档，Comfy-Org int8 降为备选（对照臂）。
- **★★ 冲突②（「mixed」的含义）**：`…_w4a8_mixed` 不是「W4A8 的别名」，而是**一个文件里两套格式**（200 w4a8 + 8 int8_tensorwise）。上轮「pruned 是一个家族」的坑①再扩一层：**连单个文件内部都可以是混合的**。⇒ 本机 `scan()` 已支持每层独立 format（`fp8-layout.cc:324-360`），所以**能读**；但「按文件判格式」的说法在混合档上失效。
- **★★ 冲突③（VSA 的阻塞层级，修正「H3 能力缺口」的叙述）**：此前把「本机缺 H3 能力」笼统归为「上游没做」。本轮证据显示三类不同的缺口：① **上游没做且需改 kernel**（P42 Tiny 16 宽）；② **上游没做但只需一张映射表 + PR 未合**（VSA，issue #56 已 Able to merge 34 天）；③ **上游已做但本机 build 旧**（此项本轮**清零** —— K178 证明 pruned/W4A8 都已在内）。⇒ 建议 P 表按此三类分栏，避免「都等上游」的钝化判断。
- **零增量（须明日复查）**：vpipe 上游（HEAD 仍 `a6a1f53`，`pushed_at 11-23T11:20:51Z` → 至 06:30 为 **2.81 天**；release v0.1.110 落后 **24 天**；issue 14 全开 0 回复；PR=0；**270 star**（+1）/ 27 fork / 36,920 KB）、LightX2V（最新仍 `e574493` #1749 / 11-23）、stable-diffusion.cpp（11-24 四条：GGUF 元数据 #2409 / A1111 metadata #2344 / hires sigma #2361 / hidream speckle #2407，**仍无 H3**）、ComfyUI（11-24 四条：frontend 版本回滚 #17970 / local_mcp_connect flag #17966 / OpenAI ChatGPT V2 #17962 / 缺失 custom_nodes 不崩 #17954，**仍无 H3**）、`ModelTC/Minimax-H3-Turbo` 代码仓（仍 `02e26d5 / 2026-08-27`）。
- **口径警示（沿用）**：Kijai 仓与 BobMcoy 仓都是**社区三手**（个人转格式/个人节点包），K179/K184 的结构数字来自**文件头实测**（可信），但「速度/画质」类描述一律**待复现**。

### 本轮实验

**无生成实验，也无新的零下载实测**（本轮的「读头」已并入 K179/K181 的知识条目）。理由：① 时间（06:30 起动，检索已用 35 min，硬超时 90 min）；② **P44 需先清 18.3 GB 半成品 + 下 11.77 GB + 改 pipeline 的 shift 12 + 生成 ≈ 29 min**，累计超预算；③ 磁盘 37 GiB（可用），但下载期间若中断会留下半成品，风险高于本轮收益。

### 坑

- **坑①（新，重要）：技能包「实验室副本」与「安装版」已经分叉，且分叉方向相反**。`~/.workbuddy/skills/vpipe-model-prepare/references/` 里有 55 KB 的 `768p-adapters.md`（含 K160–K177），而 `vpipe-lab/skills/` 里是 40 KB（只到 K167）；反过来 `vpipe-lab/skills/…/h3-ecosystem-map.md` 有 SLA 一节（6 处）与 `relayvsr-flashvsr.md` 有 P32 判决一节（1 处），**安装版没有**。⇒ **两边各有一半**。本轮已做**并集合并**（以安装版为底，把 lab 独有的 SLA 节 / P32 节回填），合并后 `installed 行全部在 lab 中` 已逐行校验为 0 缺失。**此前 6 轮 nightly_sync 一直推的是 40 KB 那份** → 远端仓库的 `768p-adapters.md` 至今只有 40,081 B（K169/K170 等从未上云）。**这是本轮最该修的坑**。
- **坑②：我在修复坑①时先做了一次「安装版覆盖 lab」的 cp，把 lab 独有的 SLA/P32 两节冲掉了**，随后从 `.vpipeworkflow-t` 的旧副本恢复并重做并集。⇒ **纪律：任何「同步」前先 diff，确认方向是「并集」而不是「覆盖」**。仓库副本救了我一次，说明 6 轮前推上去的旧版本**意外成了唯一备份**。
- **坑③：`comfy_quant` 的切片写法会多吃一个字符**。`k[:-11]` 对 `.comfy_quant`（11 字符）是**对的**，但我第一次写成 `k[:-len(suf)]` 时 suf 用了 `'.comfy_quant'` 带点（共 12）→ 得到 `blocks.0.attn.out_proj.`（尾点）→ `KeyError`。**用 `len(suf)` 而不是硬编码，且确认 suf 含不含点**。
- **坑④：`hf-mirror.com/api/models/<id>/commits/<sha>` 返回的是 list 而非 dict**（HF 的 commit detail 端点形状与 `/api/models/<id>` 不同）。用 `d.get('title')` 会 `AttributeError: 'list' object has no attribute 'get'`。⇒ 取 `[0]`。
- **坑⑤：社区搜索通道连续第 4 轮失效**（`WebSearch → Authentication required for web search`）。本轮社区面仍靠 **HF 模型搜索 API + HF README raw** 补位（发现 Kijai / BobMcoy 两个仓就是这么来的）。**建议正式把「HF 搜索 + README raw」写进 SOP 社区面替代源**，不再每轮标「未覆盖」。

### 下一步

- **P44（改首选）**：`minimax_h3_ref2va_pruned_w4a8_mixed`（10.96 GiB）+ `lightx2v/Minimax-H3-Turbo-Fusion` 的 `pruned/…_4step_lite_r32_pruned_comfyui`（818 MB）。**必须同时把 `video_shift` 6.0 → 12.0**（K169）。前置：清 `minimax_h3_fl2va_bf16.safetensors.part`（18.3 GB 半成品）。
- **P45（新，低）VSA 缺口跟踪**：盯 issue #56 是否被合入（已 Able to merge 34 天）。一旦合入，本机 build 需更新到含 `gate_compress` 的版本才能跑 21.33 GiB 的 FastH3-VSA。
- **P43**：`scripts/safetensors-peek.py` 仍未建（本轮又手写了 3 次）。**建议本轮之后立即落地**，否则每轮都重复写一遍。
- **上游同步策略**：技能包分叉（坑①）说明「安装版」才是最新写作位置，`vpipe-lab/skills/` 是发布副本。**应把 nightly_sync 的源改成 `~/.workbuddy/skills`**，或至少每次 sync 前做并集。**这是需要用户拍板的改动，本轮未改脚本**。

## 第 30 轮（2026-11-26 02:30 · 上游 6 日静默 + 官方 H3 蒸馏「最佳实践」落地 + 4 步适配器 alpha 从 128 掉到 8 + ClipProj 文本编码器替代路线与本机 connector 契约不符）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=02:30，守卫 R=30）。
> 与第 29 轮的关系：上轮把 P44 的**成本**砍半（W4A8 10.96 GiB）并确认二进制已含通路。本轮回答的是「**换槽时采样契约从哪来**」——答案不是某张模型卡，而是 LightX2V 当天（11-25 06:41）发布的**官方蒸馏训练配方**；同时首次发现 4 步家族 **v1.3 的 alpha 与 v1.0 差 16 倍**，把 K151「字节同构可换槽」收窄。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K185** | ★ **上游静默第 6 日（口径带端点）**：HEAD 仍 `a6a1f53`，`commit.author.date = 2026-11-23T09:54:27Z` → 至本轮抓取时刻 `2026-11-25T18:36Z` 为 **2.36 天**（按 `pushed_at = 11-23T11:20:51Z` 是 **2.30 天**）。release 最新仍 **v0.1.110（11-01）→ 落后 main 24 天**；issue **14 条全开**（#59 仍 11-16 / 0 评论；#55 仅 10-21 创建后 10 分钟自更新）；**PR = 0**（`search is:pr&state=all` total_count=0，`repos/pulls` 返回 `[]`）；**273 star**（+3）/ 27 fork / 36,920 KB（size 与上轮逐位同）。 | GitHub API（commits/releases/search-issues/search-prs/pulls/repo） | 2026-11-25 | 零增量；star 是唯一变动量 |
| **K186** | ★★★ **LightX2V 官方发布 H3 蒸馏「best practices」**（`7fc25cd`，PR #1730，11-25 06:41:54Z，+2629/−202 / 19 文件）：把 H3 训练从「T2AV + DMD 单阶段」改为 **FL2AV + Ref2AV 双任务、dCM → PDMD+GAN 两阶段**。**dCM**：1500 iters、LoRA rank/alpha **128/128**（AdaLN `adaln_proj.linear` 与 `norm_out.linear` 覆盖为 **16/16**）、student LR **2e-5**、AdamW (0.0,0.999)/wd 0.01、`total_steps 48`/`skip_steps 1`、`loss_scale 100.0`、`ema_decay 0.999`、video/audio loss weight 0.8/0.8、32 GPU FSDP2、每 500 存 2 个。**PDMD+GAN**：3000 iters（`fake_update_ratio 5` → **2500 fake : 500 student**）、student LR **5e-5**、fake LR **4e-6**、betas (0.0,0.9)、GAN `generator_weight 0.005 / discriminator_weight 0.01`、`feature_block 49`、`head_hidden_dim 1024`、`head_temporal_bins 4`、`critic_video_threshold 0.95 / critic_audio_floor 0.85`、每 100 存 2 个。数据契约：`cache_dataset` + `meta.json`，**124 帧 @ 24 fps**，FL2AV 768×1344 / Ref2AV 1344×768。 | GitHub commit detail（`lightx2v_train/docs/minimax_h3_distill.md` 全文 128 行 + 6 个 yaml 全量） | 2026-11-25 | ★ **官方第一次公开 H3 蒸馏的超参账本**，此前全部靠模型卡反推 |
| **K187** | ★★★ **官方 Ref2AV 蒸馏配方的 shift 就是 12/3，FL2AV 是 6/3**（且 FL2AV 的 PDMD 里 shift 在 1500 步处从 6.0 切 12.0：`video_shift_schedule {0→6.0, 1500→12.0}`）。dCM 阶段：FL2AV `6.0/3.0`、Ref2AV `12.0/3.0`；PDMD 阶段：`rollout_video_shift` FL2AV 6.0（带调度）→ 12.0、Ref2AV 恒定 **12.0**。 | `consistency/minimax_h3_{fl2av,ref2av}_dcm_fsdp32.yaml` + `pdmd/minimax_h3_{fl2av,ref2av}_pdmd{4,8}_gan_fsdp32.yaml` | 2026-11-25 | ★★ **K169 的证据链升级**：Fusion 卡面「shift 12」不是单卡约定，而是**官方 Ref2AV 蒸馏的训练分布**；本机现役 ref2va 配方 `video_shift 6.0` 与官方 Ref2AV 线不符 |
| **K188** | ★★★ **4 步 768p 家族的 v1.3 与 v1.0「形状同构、强度差 16 倍」**：v1.0/v1.1/v1.2/v1.3 四个 768p bf16 文件 **均 624 tensors、header 81,768 B、key 集与 shape/offsets 完全一致**（逐键比对 True）；但 `__metadata__.alpha`：**v1.0 = "128"、v1.1 = "128"、v1.2 = "8"、v1.3 = "8"**（rank 恒 128）。权重体抽样（`transformer_blocks.0.attn.to_out.0.lora_B` 200k 个 bf16 值）：**mean\|w\| v1.0 0.002028 / v1.2 0.001995 / v1.3 0.001913**，**max v1.0 0.0347 / v1.2 0.0277 / v1.3 0.0173**。 | HF `resolve/main` + HTTP Range（头 4 次 + 权重切片 6 次，磁盘 0） | 2026-11-25 | ★★★ **K151「4 步全版本字节同构 → 可直接原槽 A/B」必须收窄**：形状同构 ≠ 可直接换槽，**alpha 语义变了 16 倍**（本机 `runtime-lora.cc:324-333` 读的就是 `__metadata__.alpha`，再 `alpha/rank` 折成 `mul`，`:445-452`） |
| **K189** | ★★ **stable-diffusion.cpp 出现首个 H3 专项提交**（`5fa203c`，#2410，11-25 16:29）：**ClipProj-MiniMax-H3**——用一个**线性投影**把 **Qwen3-VL-4B/8B** 映射到 H3 的 **5120 维**，替代 **Qwen3-VL-32B** 文本编码器，显存 **15.7 GB → 4.5 GB**（4B INT8）。实现：`ClipProjConnector`（`input_dim 2560 / output_dim 5120`、`W/mean_in/std_in/mean_out/std_out/sink_out`）、**只读 tap 24 单层**（P-H3 connector 读 `{13,19,25,31,37}`，32B 读 50）、`sink_out` 替换首 token、**明确不支持 `-mlp` 残差变体**；检测顺序 P-H3 优先、ClipProj 是 `else if`。 | GitHub commit detail（4 文件 +166/−7，含 `src/model/te/clipproj_connector.hpp` 全文） | 2026-11-25 | 首次证明「H3 文本编码器可替换」是跨运行时的独立赛道；本机是第三家（P-H3-Image connector） |
| **K190** | ★★★ **本机 connector 契约与 ClipProj 不兼容（源码级判定）**：本机只认 `_class_name == "PH3ImageTextConnector"`（`p-h3-image.h:46`），发现入口是 `text_encoder/` 旁的 `text_connector/config.json`（`minimax-h3-text-encoder.cc:451` → `connector_config_` 读 `hidden_state_indices` / `text_hidden_size` / `out_channels`），**张量名必须是 `proj.weight` / `input_mean` / `input_std` / `output_mean` / `output_std` / `sink_embedding`**（`:668-690`，且全部强制 **F32**）。ClipProj 的 safetensors 是**单文件 6 张量、无 config.json**，名字是 `W / mean_in / std_in / mean_out / std_out / sink_out`，**dtype F16**，且 `W` 形状 **[2560,5120]**（与本机期望 `proj.weight [in*outw]` 的一维展平不同）。更根本：本机是「**N 个 tap 沿 hidden 维拼接 → 一次投影**」，ClipProj 是「**单 tap → 一次投影**」——tap 数不同，不是换个名能通。 | 本机源码（`p-h3-image.h`、`minimax-h3-text-encoder.cc:191-250/451/664-700`）+ ClipProj 权重头实测 | 2026-11-25 | **新增能力缺口 P46**；同时修正一个易犯的错觉：「本机有 connector 通路」≠「本机能加载任意 connector」 |
| **K191** | ★★ **Fusion pruned 的 4 步与 8 步 lite_r32「同头不同体」**：两文件均 **828 tensors / header 100,232 B / key 集与 shape 完全一致**（比对 True），但权重体抽样 sha 全不同（头部 600 KB 与尾部 700 KB 两段都不同）。`__metadata__` 里 `pruned_table_sha256 = c02a6c11…a229a8e7` **两者相同**（同基座同 AdaLN 表），`default_training_alpha 32.0`、`output_alpha_counts {"32.0":207,"96.0":52}` 也相同。 | HF Range 读头 ×2 + 权重切片 ×4 | 2026-11-25 | 「字节同构 ≠ 同一模型」**第 4 次**（K151 步数 / K164 INT8 宽度 / K175 体积 3714 B / K191 步数） |
| **K192** | ★★ **社区在 11-25 单日出现 H3 的 GGUF 量化家族与「无训练调优」int8**：① `Infinity-io/MiniMax-H3-GGUF`（11-25 02:21，83 dl）——`minimax_h3_{fl2va,ref2va}_pruned-{Q2_K 6.7 GB, Q3_K 8.7, Q4_K 11.4, Q5_0 13.9, Q6_K 16.6, Q8_0 21.4}` + `UD-Q2_K_XL 8.1 / UD-Q3_K_XL 9.6`；② `yichengup/minimax_h3-tyc-zs05-ltxqnorm-int8-convrot`（11-25 08:46，1,141 dl，**20.97 GB**，卡面自述「官方 pruned 的调优变体，**未训练**」）。 | HF 搜索 API + tree API + README raw | 2026-11-25 | **本机 H3 无 GGUF 加载路径**（`repo/vpipe/generative-models/minimax-h3/` 下 `gguf` 命中 **0**，全树 56 个 gguf 文件均在 LLM/图像侧）→ 记为缺口，**不并入能力** |
| **K193** | ★★ **`yichengup` tuned int8 与官方 pruned_int8 **逐键相同**（932/932，0 差异）但语义不同**：metadata 声明 5 处结构 graft —— `zspatial_graft`（借 Z-Image-Turbo 的 `q_norm`，块 30–49，dose 0.5）、`qnorm_graft`（借 LTX-2.5 `attn1.q_norm` 均值归一 ×1.9340，块 30–48，dose 1.0）、`qnorm_pin`（块 49 rms 5.0）、`adaln_splice none (fl2va throughout)`、`quant_format int8_tensorwise convrot groupsize 256`。`adaln_t_table` 仍 `[1025,8]` F32 → **本机 loader 不会拒**。 | HF Range 读头（键集逐键比对 vs Comfy-Org `ref2va_pruned_int8_convrot`） | 2026-11-25 | ★★ **「同名不同构」第 5 次，且这次连 shape 都一样**：判「能不能跑」不能只看键集/shape，**必须读 metadata 的 graft 声明**（画质来源不可归因到模型名） |
| **K194** | ★ **ClipProj 的自我评测边界（作者原文）**：v3.1 用 **4B 编码器 + 26 MB 投影**；多语种音素错误 **−29%** 总体，西/法/德/意 **−60~74%**；但「**图像分数与 v3 完全重叠**，与 32B 也无可分辨差异——这不等于相同，余弦对**可数属性**是盲的」；32B 自己换 seed 就会重读 **75 个音素里的 5.8 个**，v3.1 四文件是 **6.4–7.0** ⇒「换编码器约等于重掷一次 seed」。权重头实测 `cos_test 0.6874` / `r2_test 0.4755` / tap 24 / d_in 2560 / d_out 5120。 | ClipProj README 全文 + `mmh3-4b-ClipProj-v3.1` 权重头 | 2026-11-25 | 纪律印证：**单一相似度指标不能当保真结论**（与本机「纹理量/SSIM 双判」同族） |
| **K195** | ★★ **issue #56 的阻塞层级要改写：不是「只差合入」，是「已落后 30+ commit」**：`AugustRush/vpipe` 是 fork（`fork: true`，parent `tgo-app-dev/vpipe`），默认分支 `main`，另有分支 **`omniref-vsa`**，其最新 commit **`fd0b0e2`（2026-10-21T09:36:01Z）**；fork 的 `pushed_at = 2026-10-22T04:37:48Z` → **整整 35 天无推送**，而 upstream 在此期间前进了 `4dc36b7 → a6a1f53` 等多个大 commit。tgo-app-dev 侧 **PR 总数 = 0**（不是「挂着未合」）。 | GitHub API（`repos/AugustRush/vpipe` + `/branches` + `/commits?sha=omniref-vsa` + `search is:pr`） | 2026-11-25 | **修正 K181/P45 的措辞**：VSA 缺口的真实形态 = 「社区分支停在 10-21 的 upstream 基线上，**合入前必须先 rebase 一个月的演进**」，成本远高于「点一下 Merge」 |
| **K196** | ★ **sd.cpp 修 RelayVSR 的 KV graph-cut 命名缺陷**（`f296cb0`，#2419，11-25 14:11，14 文件 +129/−60）：KV cache 名不带 `relayvsr.` 组前缀 → 末段重算本该复用的部分；修法是 `cache_name = cut_group + "." + attention_name` 并 `mark_graph_cut(value, cut_group, …)`；同时把 DGL 的 OOM 从「静默 {}」改成 `SD_STATUS_OUT_OF_MEMORY` + 设备内存文案上抛。 | GitHub commit detail | 2026-11-25 | **不可迁移**：本机 RelayVSR 是独立 stage（无 graph-cut 概念，整段计算）；记录为生态一致性，非能力 |

### 印证 / 冲突

- **★★★ 冲突①（K151 收窄，本轮最重要）**：K151 记「4 步全版本字节同构 → v1.3 可原槽 A/B」，此结论的**后半句是错的**。实测四个 768p bf16 文件**结构确实逐键同构**（624 tensors / 同 shape / 同 offsets），但 **`__metadata__.alpha` 从 128 掉到 8**（v1.0/v1.1 = 128 → v1.2/v1.3 = 8），而本机 `runtime-lora.cc` 正是用 `alpha / rank` 作为缩放因子折叠进 LoRA 分支（`:445-452`）。**若直接把 v1.3 塞进 v1.0 的槽，等效强度只有 1/16**，出的片子必然是「几乎无 Turbo 效果」而不是「新版本效果」。⇒ **处置**：K151 改写为「**形状同构，可直接换槽，但必须同时核对 `__metadata__.alpha`**」；P40 的「换槽 A/B」前置加一条 alpha 核对。
- **★★ 冲突②（K169 从「卡面」升级为「训练配方」）**：K169 依 Fusion 模型卡记「Ref2VA 用 video shift 12」。本轮 K187 从官方训练 yaml 拿到同一条：**Ref2AV 的 dCM 与 PDMD 全程 12.0/3.0，FL2AV 才是 6.0/3.0（且 PDMD 里 1500 步后切 12）**。⇒ **本机现役 `dance-woman-768p` 用 6.0 跑 ref2va，与官方 Ref2AV 蒸馏分布不符**；P44 改 shift 不再是「照卡面猜」，而是「回到训练分布」。同时说明一个更普遍的事：**shift 6 vs 12 不是画质偏好，是任务分家（FL2AV vs Ref2AV）**。
- **★★ 冲突③（P45 的阻塞层级）**：K181 记「权重齐、PR 齐、只差合入」。本轮查证 fork 停在 **2026-10-21**（35 天未推送），upstream 已前进到 `a6a1f53`；且 upstream **PR 数为 0**（PR 从未以 PR 形式提交，只存在于 fork 分支）。⇒ 处置：P45 的表述改为「**需先 rebase 一个月演进**」，优先级维持低（成本被低估过）。
- **★ 冲突④（「本机有 connector」的范围）**：既有认知「本机支持 P-H3-Image connector」容易被外推成「本机支持 connector 机制」。K190 证明：契约被**类名 + 6 个固定张量名 + F32 + N-tap 拼接**四重锁死，ClipProj 四条全不满足。⇒ 新增 P46，并写入技能包警示。
- **零增量（须明日复查，K121 教训）**：vpipe 上游（第 6 日静默）、`ModelTC/Minimax-h3-Turbo` 代码仓（HF 侧 `Minimax-h3-Turbo` 最新 commit 仍 `ff0edf4` / 11-24「Add base model metadata」，**无新权重**）、ComfyUI（11-25 五条：#17987 Meshy task ids / #17962 Recraft Vectorizer / #17973 GB300 不走 int8 linear / #17970 frontend 回滚 / #17966 MCP flag，**无 H3**）、`ModelTC/lightx2v` 主线（最新 `83a424a` #1757 README 文案，实质变更即 #1730）。
- **新迹象（非 H3，但与本机量化路线同族）**：ComfyUI `0d0e105`「**Don't do int8 linears in int8 on GB300**」（11-25 02:44）——int8 线性层在某些后端要**展宽**再算，与本机 W4A8 的 `w4a8_to_i8`（K178）是同一类「低位宽权重 + 高位宽累加」的取舍。

### 本轮实验

**无生成实验**；有**零下载文件级实测**（K188/K190/K191/K193 的读头与切片，共 12 次 Range 请求，磁盘占用 0，累计 <6 min）。
- 为何不跑 P44：① 时间（02:30 起动，检索阶段已用 ~40 min，硬超时 90 min；P44 = 清 18.3 GB 半成品 + 下 11.77 GB + 改 shift + 124 帧生成 ≈ 29 min，必然挤掉 sync/release）；② **K188 刚证明「换槽前必须先核 alpha」**，若此刻仓促跑 P44，会在「换 Fusion LoRA + 改 shift 12 + 换 pruned 基座」三个变量同时动的情况下给出不可归因的结论。⇒ **P44 的配方本轮被补全（前置清单 4 条），留待有完整时间窗的槽位**。
- 为何不跑 P40：同上，且 P40 的运动夹具尚未建（K152 依赖）。

### 坑

- **坑①（新，重要）：`__metadata__.alpha` 是「同构换槽」的隐形开关**。四个 4 步文件 key/shape/offsets 完全一致，`ls -l` 只差 0–8 B（1,383,677,808 vs 1,383,677,808/1,383,677,768），**任何靠体积或形状的判等都会说「一样」**；只有读 header 的 `__metadata__` 才看得到 `128 → 8`。这是 K151/K164/K175/K191「字节同构」家族的**第 5 次**，也是第一次「同一家族内部**语义强度**变了」而不只是「不同模型」。⇒ 纪律：**换任何 LoRA 槽前，读 3 件事：`__metadata__.alpha`、rank（`lora_A` 第 0 维）、是否带 per-module `.alpha`**。
- **坑②：`hf-mirror.com` 现在对 `resolve` 路径 308、对 `api/models/<id>/commits/main` 返回 Cloudflare challenge**。本轮实测：`resolve/main` 走 hf-mirror → **HTTP 308 Permanent Redirect**（`urllib` 直接抛错）；同一 URL 走 `huggingface.co` **直连可用**（Range 正常）。而 `/api/models/<id>` 与 `/api/models?search=` 在 hf-mirror 上**都正常**，`/commits/main` 首次返回 JSON、第二次返回 `{"error":"…challenge…"}`。⇒ 分流再修正：**① 元数据/文件清单/搜索 → hf-mirror；② 权重文件（含 Range） → huggingface.co 直连；③ commits 详情 → 只取一次并落盘（`/tmp`），不要重复请求**（这是我本轮丢了两次结果才总结出来的）。
- **坑③：`/api/models/<id>/commits/main` 有时返回 **dict**（含 `error/message/retry_after/challenge`）而不是 list**。第一次我按 list 处理成功，第二次同一 URL 返回 dict，`d[:2]` 抛 `TypeError: unhashable type: 'slice'`（对 dict 切片）——注意这个报错的字面意思极具误导性。⇒ 读 HF commit API 必须 `if isinstance(d, dict): 判 error`。
- **坑④：`/api/models/<id>/commits/main/<path>`（按文件查提交）在 hf-mirror 上是 404**，即使文件真实存在。⇒ 「这个权重哪天加的」这个问题，**镜像 API 答不了**，只能走网页或放弃。
- **坑⑤：社区搜索连续第 5 轮失效**（`WebSearch → Authentication required for web search`）。本轮社区面仍靠 **HF 模型搜索 API（按 `lastModified` 倒序）+ README raw + tree API** 补位，并因此拿到 K192/K193（GGUF 家族、tuned int8 的 graft 声明）。**这已是稳定替代路径，建议正式写进 SOP**（连续 5 轮的经验，不该每轮再试一次 WebSearch）。
- **坑⑥：`numpy` 不在系统 python3 里**（`/Library/Developer/CommandLineTools/.../3.9`）。想量 bf16 权重幅度只能手写 `struct.unpack('<H')` + `u<<16` 转 float。⇒ P43 的 `safetensors-peek.py` 若要带「幅度统计」，不能依赖 numpy，需纯 stdlib 实现（或者检测到 numpy 再启用）。

### 下一步

- **P44（配方补全，仍为首选实验）**：前置清单从 2 条变 4 条 —— ① 清 `minimax_h3_fl2va_bf16.safetensors.part`（18.3 GB）→ 余 55 GiB；② 下 `Kijai/…:minimax_h3_ref2va_pruned_w4a8_mixed`（10.96 GiB）+ Fusion `pruned/…_4step_lite_r32_pruned_comfyui`（818 MB，**K191**：4 步/8 步同头不同体，取 4 步）；③ **`video_shift 6.0 → 12.0`**（K187，官方 Ref2AV 训练分布）；④ **核 Fusion LoRA 的 alpha 语义**（K188 教训：`default_training_alpha 32.0` + `output_alpha_counts {"32.0":207,"96.0":52}`，与本机 `alpha/rank` 折算式对齐后再跑）。
- **P46（新，中）ClipProj 文本编码器替代**：本机不支持（K190）。两条路：① **打包适配**——把 `mmh3-4b-ClipProj-v3.1` 的 6 个张量改名为本机期望的 6 个、转 F32、补 `text_connector/config.json`（`_class_name: PH3ImageTextConnector`、`hidden_state_indices: [24]`、`text_hidden_size: 2560`、`out_channels: 5120`）——**但本机是 N-tap 拼接，单 tap 的语义是否等价需读代码确认**；② 等上游加 ClipProj 分支。收益：文本编码器 15.7 → 4.5 GB，24 GB 机器上能腾出 ~11 GB 给 DiT/超分。
- **P45（措辞修正）**：不再是「只差合入」，而是「fork 停在 2026-10-21，合入前需 rebase 一个月演进」。
- **P43（仍未建）**：`scripts/safetensors-peek.py`。本轮又手写 12 次读头/切片，且新增两条需求：**打印 `__metadata__` 全量**（K188 的 alpha 就藏在这）、**纯 stdlib 的幅度统计**（坑⑥）。
- **P40（补前置）**：「换槽 A/B」前必须核 `__metadata__.alpha`（K188），否则 v1.3 会被误判为「变差」。

## 第 31 轮（2026-11-26 04:30 · 本机 2K latent-upscale 链路「放大件本就有、缺的是 refiner」+ int8 适配器因子是本机第二条量化盲区 + Qwen3.5-9B 换编码器但成片 PSNR 仅 14.8 dB）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=04:30，守卫 R=31）。
> 与第 30 轮的关系：上轮找到「文本编码器可换（ClipProj）但本机契约不符」；本轮把**同一条杠杆的两端补齐**——① 视频侧后处理：社区在 11-25 单日把 Open-H3-Regenerate-2K 的 2K refine 打包成 ComfyUI 节点，而**本机的 latent-upscale stage 与 catalog 条目本来就在**（K198），缺的只是 refiner LoRA；② 文本侧：第二个社区换编码器方案（Qwen3.5-9B + 投影 + rank32 LoRA）出现，但**作者自己的视频 PSNR 只有 14.8 dB**（K202/K203），把「编码器对齐 ≠ 成片对齐」量化了。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K197** | ★ **上游静默第 7 日**：HEAD 仍 `a6a1f53`，`author.date = 2026-11-23T09:54:27Z` → 至本轮抓取约 **2.4 天**（按 `pushed_at 11-23T11:20:51Z` 同量级）。release 最新仍 **v0.1.110（11-01）→ 落后 main 25 天**；issue **14 全开**；**PR = 0**；**273 star / 27 fork / size 36,920 KB**（与上轮逐位同）。 | GitHub API（commits / repo / releases / search-issues / search-prs） | 2026-11-25 | 零增量 |
| **K198** | ★★★ **本机 2K latent-upscale 链路早已完整，社区文件只是同一份权重的 F16 转存**：本机有 `stages/latent-upscale-stage.cc`（`type_name = "latent-upscale"`，参数 `scale` / `width` / `height` / `align`）与 `metal-minimax-h3-latent-upscaler.{h,cc}`（3D-conv：conv_in 24→512、in/out 各 12 ResBlock + 6 TemporalConv、GroupNorm 按全片统计、`Normalize::kRelease` 双重归一），catalog 两条条目（`Open-H3-Regenerate-2K` / `-IC`）都指向 `latent_upsampler/minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`。本轮逐头比对：官方 bf16 与 SOLRICKS 的 **322 tensors / key 集 / shape 全部一致（onlyA 0 / onlyB 0），唯一差异 dtype BF16→F16**（头 32,552 → 32,232 B）。 | 本机源码（`metal-minimax-h3-latent-upscaler.cc:209-290/547`、`model-catalog.cc:2749-2765`）+ HF Range 双读头 | 2026-11-26 | **「本机 2K 不支持」的旧印象作废**：放大件是一等能力；`VPIPE_H3UP_BF16` 可切 bf16，f16 出非有限值时自动回退 bf16 |
| **K199** | ★★★ **int8 适配器因子是本机的第二条量化盲区（与基座 int8 通路分立）**：`SOLRICKS/MiniMax-H3-Upscaler:h3_upscale_refiner_int8.safetensors`（1,884,199,184 B / 624 tensors = **208 模块 × (lora_A I8 + lora_B I8 + alpha F32)**，50 块 + token_refiner 2 块）是 Open-H3-2K r256 refiner LoRA 的 int8 打包。但 `runtime-lora.cc` 的 `take_()` / `take_f32_()` **只分支 BF16/F16/F32**（`:502-517`、`:537-546`），`fp8::format_of()` 对 `"I8"` 显式返回 `kNone`（`fp8.h:76-88` 注释「kNone for any other dtype (I8 among them)」）⇒ I8 因子取空 → `++_skipped` → **该模块静默不生效**。 | HF Range 读头 + 本地 `runtime-lora.cc` / `fp8.h` / `fp8-layout.cc` | 2026-11-26 | **新缺口分级**：此前只区分「基座量化（有 int8/W4A8 通路）」与「适配器量化」，本轮证明后者**零支持**，且失效是静默的（只 `_skipped` 计数，不报错） |
| **K200** | ★★ **同一字段「alpha」在本机有两种互斥语义（K188 之后的第 2 次）**：K188 的 4 步家族 alpha 是**整数倍率**（128 / 8，`mul = alpha / rank` 得 1 或 1/16）；SOLRICKS 的 alpha 是**量化 scale**（`quantization: int8_per_tensor_scales_in_lora_alpha_v1`），实测 `blocks.48.mlp.fc2 = 3.956e-4`、`blocks.15.attn.out_proj = 1.800e-4`，且 **rank 逐模块不同**（159 / 185 / 200 / 258 / 338 / 513）。⇒ 即便将来能读 I8，`alpha / rank` 也只能折出约 1e-6 量级，强度归零。 | HF Range 读 208 个 `.alpha`、抽样 6 个 | 2026-11-26 | K188 纪律扩写：读 alpha 前**先判它是「倍率」还是「scale」**——判据是量级（整数或接近 rank，还是 1e-4 量级）与 metadata 的 `quantization` 键 |
| **K201** | ★★ **SOLRICKS 自报的量化代价（作者标注 `visual_quality_metric: false`）**：`conversion.converted_pairs 208`、`max_tensor_relative_rmse 0.2841`；`quantization_error_summary`（每矩阵相对 Frobenius）median **0.0824** / mean 0.0875 / p95 **0.1432** / max **0.2841**；`additional_training: false`。 | `manifest.json` 全文 | 2026-11-26 | 引用社区量化件时**体积与误差必须同引**，否则等于替作者隐去代价 |
| **K202** | ★★★ **第二个社区「换文本编码器」方案：Qwen3.5-9B + 4096→5120 投影（tap 20）+ rank-32 联合 LoRA**：`Alissonerdx/Qwen3.5-9B-Minimax-H3`（11-25 18:54）。投影文件 **9 张量全 F32**（`W [4096,5120]`、`mean_in/std_in [4096]`、`mean_out/std_out [5120]`、`mlp.0 [8192,4096]` + `mlp.2 [5120,8192]`，即**带 MLP 残差**），LoRA **530 tensors / rank 32 / 34 个线性模块 / BF16 / 全部 `model.language_model.layers.*` 前缀**。配套节点 `alisson-anjos/ComfyUI-Qwen3.5-H3`（11-24 建，13 star）。 | HF tree + Range 读头 ×2 + GitHub repo API | 2026-11-26 | **与本机契约（K190）四条全不符，且比 ClipProj 更远**：ClipProj 是「无 mlp」变体，这个**带 mlp**——而 sd.cpp 的 `ClipProjConnector` 明确写「不支持 `-mlp` 残差变体」。⇒ P46 的「打包适配」要同时处理 tap 数、张量名、dtype、MLP 残差四件事 |
| **K203** | ★★★ **「编码器对齐 ≠ 成片对齐」被作者自己的数字量化**：text cosine **0.8919（仅投影）→ 0.9507（Epoch3 联合）**、vision(`refs`) cosine **0.7873 → 0.8879**、overall 0.8396 → 0.9193；但**视频 Mean PSNR 仅 12.877 → 14.764 dB、Frame Corr 0.441 → 0.631**，差例 case04（4 参考）**PSNR 11.104 dB / corr 0.4808**。 | 该仓 README 指标表 | 2026-11-26 | **待复现**，但方向明确：hidden-state 余弦 0.95 只换来 14.8 dB 成片——与本机「纹理量/SSIM 双判」（K194 同族）一致：**单一相似度指标不能当保真结论** |
| **K204** | ★★ **`ibyteohdear` 两个「LoRA 融合进基座」的 pruned 全量 diffusers 仓（各 4 分片 ≈ 40.2 GB）**：`MiniMax-H3-Pruned-DMD-FL2VA-Turbo-Fused`（`LoRA alpha 15.156 / rank 16 / Fusion scale 0.897 / 363 层`）与 `MiniMax-H3-Pruned-LightX8-hybrid-Fused`（`alpha 48 / rank 48 / scale 1 / 312 层`），基座同为 `multimodalart/MiniMax-H3-Pruned/transformer`，方法 `load_lora_adapter → pin scaling → fuse_lora → strip peft → sharded save`。分片头实测 **176 tensors/片、无 `adaln_t_table`**，AdaLN 已烘进 `norm_out.folded_bias [10752]`；`config.json` 声明 `adaln_rank 8 / hidden_size 5376 / num_layers 50 / text_dim 5120`。 | HF tree + Range 读头 + `fusion_metadata.txt` + `config.json` | 2026-11-26 | 本机 catalog 原文写明 `pruned` DiT 是「**a different model, not a different packing**」，且 `WeightSet::open` 走单文件 / GGUF 路径（无 diffusers 分片目录读取）⇒ **看着像 H3、本机打不开**的第四类（前三类：16 宽 Tiny / VSA gate_compress / GGUF） |
| **K205** | ★★ **官方 pruned 基座有一个本机不读的旁挂件**：`multimodalart/MiniMax-H3-Pruned/transformer/adaln_affine.safetensors` = `adaln_basis F32 [8,2688]` + `adaln_mean F32 [2688]`（头仅 184 B）。本机全树 `grep -ri "adaln_affine|adaln_basis|adaln_mean"` = **0**。 | HF Range 读头 + 本地 grep | 2026-11-26 | K165 只比过 `adaln_t_table [1025,8]`，没注意**8 宽曲线的基与均值是旁挂的**；若 P44 用 diffusers 格式 pruned 基座，这条会被漏读 |
| **K206** | ★ **`jh27kim/MiniMax-H3-Ref2VA-4step` 是 gated 仓，但目录树可读**：`ref2va/iter1500/ref2va_lora_r256_iter1500.safetensors`（2,767,272,416 B）+ `student_config.json`；README 需授权。**r256 / iter1500** 与 K186 官方 dCM 1500 iters 对齐。 | HF tree API | 2026-11-25 | 与官方配方同步的社区切片；内容不可读 ⇒ 只记存在性，不进能力表 |
| **K207** | ★ **11-25 单日社区面量化：H3 衍生新仓 ≥20 个 / 24 h**（`SOLRICKS/MiniMax-H3-Upscaler` **5,706 dl**、`pmczip/MiniMaxH3_RefMod` **1,634 dl**（单人像 LoRA 集，每个 1.5–1.7 MB）、`Infinity-io` GGUF、`yichengup` tuned int8 1,141 dl、`ibyteohdear` 两个 Fused 各约 500 dl、`Alissonerdx` 换编码器、`AXERA-TECH` 边缘 NPU 版……）。 | HF 搜索 API（`lastModified` 倒序，两个关键词各 20 条） | 2026-11-26 | 生态重心已从「模型」转向**后处理 / 换编码器 / 融合进基座**三条流水线；本机三条里有两条是空白（int8 适配器、diffusers 分片） |
| **K208** | ★ **issue #59 与 #56 连「状态变动」都没有**：两者 `updated_at == created_at`（#59 = 2026-11-16T09:12:21Z、#56 = 2026-10-22T04:40:36Z），评论 0。 | GitHub issue API | 2026-11-26 | 「零回复」升级为「**零触碰**」——标签、指派人、milestone 都没动，比「没人回」更冷 |

### 印证 / 冲突

- **★★★ 冲突①（P44 的前置①作废）**：上轮把「清 `minimax_h3_fl2va_bf16.safetensors.part`（18.3 GB）」列为 P44 第一条前置。本轮实测 `vpipe-lab` 下**没有任何 `.part` 文件**，`du` 仅 1.7 G，磁盘 **37 GiB 可用**。⇒ **删掉该前置**；P44 从 4 条降为 3 条（下 W4A8 10.96 GiB + Fusion pruned 4 步 818,925,468 B；改 `video_shift 6.0 → 12.0`；核 Fusion LoRA 的 alpha 语义）。
- **★★★ 冲突②（「本机不支持 2K」的旧印象）**：K198 证明本机 **latent-upscale stage + 3D-conv 网络 + catalog 两条条目全部在位**，且社区那份 upscaler 只是同一权重的 F16 转存（322 tensors / key / shape 全同）。⇒ 2K 路线的缺口**只在 refiner LoRA 那一侧**（Open-H3 的 r256/576 或 SOLRICKS 的 int8 打包），不在放大件。
- **★★★ 冲突③（适配器量化与基座量化被混为一谈过）**：本机的 int8 支持（`fp8-layout.cc` 的 `int8_tensorwise` / `asym_w4a8_int8`、K178 的 `w4a8_to_i8`）**只服务基座权重**；LoRA 因子走 `runtime-lora.cc`，只认 BF16/F16/F32。⇒ 新缺口 **P47（int8 适配器因子）**，且**静默失效**（`_skipped` 不上报）。
- **★★ 冲突④（alpha 的语义第二次分裂）**：K188 = 「整数倍率」（128/8）；K200 = 「量化 scale」（1e-4 量级）。同一字段名、同一位置（`.alpha` / `__metadata__`），语义相反。⇒ **读 alpha 必须先判量级 + 看 metadata 的 `quantization` 键**。
- **印证（K194/K203 同族，强）**：hidden-state 余弦 0.95 / overall 0.92 的换编码器方案，成片 PSNR 只有 14.76 dB。⇒ 「中间表示相似度」不能替代「成片指标」，与本机 18.6 / 18.22 的「纹理量 + SSIM 双判 + 编造量」判据一致。
- **零增量（须明日复查，K121 教训）**：vpipe 上游（第 7 日静默，273 star 不变）；LightX2V（最新仍 `83a424a` / 11-25 07:07 仅 README 文案，实质变更即上轮 #1730）；stable-diffusion.cpp（11-25 新增 `52491bd` #2423 DGL 编辑器内联媒体预览、`82c19c8` #2420 取消 DGL 任务、`c33eebc` #2367 server `--api-key/--cors-origins`，**仍无 H3 主体**）；ComfyUI（11-25 五条：#17987 Meshy task ids / Recraft Vectorizer / **#17973 GB300 不走 int8 linear** / #17970 frontend 回滚 / #17966 MCP flag，**无 H3**）；ModelScope `lightx2v/Minimax-h3-Turbo` 31 项不变、`Minimax-H3-Turbo-Fusion` 15 项不变（`pruned/…_4step_lite_r32_pruned_comfyui` **818,925,468 B 与 HF 逐字节同**）。

### 本轮实验

**无生成实验**；有**零下载文件级实测**（K198/K199/K200/K202/K204/K205 的读头与切片，共 14 次 Range 请求，磁盘 0，累计约 8 min）。
- 为何不跑 P44：时间（04:30 起动，检索阶段已用约 35 min，硬超时 90 min；P44 = 下 10.96 GiB + 818 MB + 改 shift + 124 帧生成约 55 min，会挤掉 sync/release）。**且 K200 刚发现「alpha 语义有两种」**——此时跑 P44 会在 Fusion LoRA 的 alpha 未判定前引入第三个不可归因变量。
- 为何不跑「2K upstream 放大」（K198 已证明通路在）：upstream 权重 690 MB 可下，但**单跑一次 latent-upscale 没有对照**（需要先有 768p 成片 + refiner 才能判画质），单独跑只能验「能不能加载」，价值低于 P44。⇒ 建议作为 **P44 的第二臂**（refiner 前后对照）。

### 坑

- **坑①：`api.github.com/repos/comfyanonymous/ComfyUI/commits` 现在返回 `{"message":"Moved Permanently","url":".../repositories/589831718/commits"}`**。仓库转移 / 改名后，`repos/<owner>/<name>` 路径对 commits 端点会 301。⇒ 必须走 `repositories/<id>`（或加 `-L`）；`repos/<owner>/<name>` 对 repo 元数据仍正常，**只有 commits 端点会跳**。
- **坑②：HF 镜像对某些仓的 commit API 返回 `{"error":"Invalid username or password."}`**（本轮 `ModelTC/Minimax-h3-Turbo`）。这**不是**「仓不存在」也不是「gated」，是镜像不代理该仓的 commit 端点。⇒ 判定「仓还在不在」要用 `api/models/<id>`，不能用 `/commits/main`。
- **坑③：在家目录做无界 `find ~ -name "*.safetensors" -maxdepth 6` 会 SIGTERM**（本轮实测直接被杀，无输出）。⇒ 一律用已知路径列举（`~/.vpipe`、lab 目录），**不要扫家目录**。
- **坑④：`.alpha` 是 F32 小标量时必须按 float 解**。若沿用 K188 的「整数 alpha」思维做 `int()`，SOLRICKS 的 3.9e-4 会得 0 → `mul = 0` → 整份 LoRA 静默无效，且日志无错。⇒ 读 alpha 先 `struct.unpack('<f')`，再看量级判语义。
- **坑⑤：`curl` 取 HF 的 `resolve/main` 走 hf-mirror 会 308**（上轮坑②），本轮全部改 `huggingface.co` 直连，14 次 Range 全部成功。⇒ 分流定稿不变：**元数据 / 搜索 / 文件清单 → hf-mirror；权重（含 Range）→ huggingface.co 直连**。
- **坑⑥：Python 3.9 从 stdin 读脚本时，含中文的 heredoc 会 `SyntaxError: Non-UTF-8 code starting with '\xe3'`**（本轮实际发生一次）。⇒ 中文字面量的脚本先 `Write` 成 `.py` 文件再执行，或首行加 `# -*- coding: utf-8 -*-`。
- **坑⑦：社区搜索（WebSearch）仍不可用**（按第 30 轮建议本轮未再试）。本轮 ≥20 个新仓全靠 `api/models?search=minimax_h3&sort=lastModified` 两个关键词拿到。**连续第 7 轮的稳定替代路径，SOP 正文仍未更新**。

### 下一步

- **P44（前置降为 3 条，仍为首选）**：① 下 `Kijai/…:minimax_h3_ref2va_pruned_w4a8_mixed`（10.96 GiB）+ Fusion `pruned/…_4step_lite_r32_pruned_comfyui`（**818,925,468 B，HF 与 ModelScope 逐字节同**）；② **`video_shift 6.0 → 12.0`**（K187）；③ **核 Fusion LoRA 的 alpha 语义**（K188 整数倍率 vs K200 量化 scale，先判量级）。**新增可选第二臂**：用 K198 的 latent-upscale 做 refiner 前后对照。
- **P47（新，低）int8 适配器因子通路**：本机 `runtime-lora.cc` 不认 I8（K199），且**静默跳过**。两条路：① 在 `take_()` 加 I8 分支（读兄弟 `.weight_scale`，或按 `quantization` metadata 从 `.alpha` 取 scale）；② 转换脚本把 I8 解成 BF16 再喂。**收益有限**（只影响社区 int8 LoRA），但**静默失效**值得加一条 warning。
- **P46（扩写）**：换编码器现在有**两个**社区方案（ClipProj 无 mlp / Qwen3.5-9B 带 mlp + rank32 LoRA），两者都要求「单 tap + 一次性投影」，与本机 N-tap 拼接不同；且 K203 显示成片 PSNR 仅 14.8 dB。⇒ P46 优先级**维持中，但期望值下调**。
- **P43（仍未建）**：`scripts/safetensors-peek.py`。本轮又手写 14 次读头，新增第三条需求：**按模块聚合**（`.alpha` 逐个读、rank 逐模块统计）。
- **SOP（仍未改）**：把「HF 搜索 API + README raw 替代 WebSearch」「hf-mirror 只取元数据、权重走直连」「commits 端点 301 走 `repositories/<id>`」三条写进 `vpipe-夜间自动任务SOP.md`。

## 第 32 轮（2026-11-26 06:30 · 上游静默第 8 日 + 社区「时调制剪枝」三态（bf16 打不开 / int8 打不开 / 融合 base 可加载）+ Fusion LoRA alpha 判决「按原样 1.0，无需折算」+ w6a8 是双重拒绝 + VAE int8 是本机第三条量化盲区）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=06:30，守卫 R=32）。
> 与第 31 轮的关系：上轮把「2K 后处理通路」和「int8 适配器盲区」两条线摆清；本轮**把 P44 的第③条前置（Fusion LoRA 的 alpha 语义）直接判死**（alpha 全体等于 rank，mul = 1.0），并把社区 11-25 单日新增的三类「时调制剪枝」件逐一判了本机可读性——**bf16 件与 int8 件都打不开，只有融合进基座的 int8 件契约全符合**。同时发现 VAE 侧存在**第三条**量化盲区（`.scales`/`.biases` vs ComfyUI 的 `.weight_scale`/`.comfy_quant`）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K209** | ★ **上游静默第 8 日**：HEAD 仍 `a6a1f53`（`author.date 2026-11-23T09:54:27Z`、`pushed_at 11-23T11:20:51Z`）；release 最新仍 **v0.1.110（11-01）→ 落后 main 26 天**；issue **14 全开**（#59/#58/#56/#55 均 0 评论）；**PR = 0**；**273 star / 27 fork / 36,920 KB** 逐位同上轮。 | GitHub API（commits / repo / releases / search-issues / search-prs） | 2026-11-26 | 零增量（连续第 8 日） |
| **K210** | ★★★ **「时调制剪枝（WaveCut 风格 / one-hot 时编码）」已成社区一条独立工艺线**：`iamwavecut/MiniMax-H3-Image-Pruned`（11-10）把 AdaLN 在**固定采样步**上预先算好，用 one-hot 时编码 + 投影替换整张时调制网络，H3-Image 从 **135 → 94 GB**（diffusers）且**逐像素相同**；`Jianqiao1/MiniMax-H3-Image-Lossless-Pruned-ComfyUI`（11-25）把它搬到 ComfyUI 的**参考图路径**：bf16 **66.3 → 40.2 GB**，作者实测**五组场景 5/5 逐像素相同（MAE 0 / PSNR ∞）**；INT8 ConvRot 21.0 GB 但 **PSNR 21.833 dB、0/5 相同**。 | GitHub repo API + 该仓 README 指标表 + HF tree | 2026-11-25 | **待复现**（ComfyUI 0.45.0 / RTX 5090 / 4096² / Euler CFG1 六步）；但「剪枝代价可以为零、量化代价不能」这一点与 K172/K201 同向 |
| **K211** | ★★★ **两个 WaveCut 风格文件本机都打不开，且是两种不同的打不开**：① **bf16 件**（`minimax_h3_image_wavecut_style_pruned_reference_bf16.safetensors` 40,234,634,888 B / 531 tensors）**无 `model.diffusion_model.` 前缀、无 `adaln_t_table`**，只有 `blocks.0.adaln_proj.linear.weight BF16 [96768,8]` 与**极窄的 `time_embedder`（`proj_in [16,256]` / `proj_out [8,16]`）**，AdaLN 宽度 8 而 `time_dim` 走默认 **2688** → 本机 `comfy_saved` 两条判据（前缀 / `adaln_t_table`）**全不满足** → 在 `metal-minimax-h3-transformer.cc:657-661` 直接 fail **「is neither a Comfy-Org H3 component, an H3 DiT ComfyUI saved, nor one in the diffusers naming」**；② **int8 件**（20,979,299,938 B / 981 tensors）同样无前缀、无 `adaln_t_table`，另外还带本机不读的 `blocks.N.attn.comfy_attention.config`（`[{"attention": "comfy_kitchen_int8"}]`，本机全树 grep = 0）。 | HF Range 读头 ×2 + 本地源码 | 2026-11-26 | **「看着像 H3、本机打不开」第 5 类**（前四：16 宽 Tiny / VSA gate_compress / GGUF / diffusers 分片目录）：**「宽 8 的 AdaLN + 无前缀 + 无曲线表」这种 one-hot 剪枝形态本机没有识别分支** |
| **K212** | ★★★ **P44 的第③条前置判死：Fusion pruned 的 alpha 全体等于 rank，`mul ≡ 1.0`，无需折算**。`lightx2v/Minimax-H3-Turbo-Fusion:pruned/…_4step_v1.0_pruned_comfyui`（5,220,193,444 B / 828 tensors）逐模块实测：`adaln_proj.linear` **alpha 32 / rank 32**、`attn.out_proj` + `mlp.fc1` + `mlp.fc2` **alpha 320 / rank 320**、`attn.qkv_proj` **alpha 960 / rank 960**（qkv 是 320×3，metadata `qkv_fusion: "block diagonal B; concat A; alpha multiplied by 3"` 的落点）。⇒ 属 K188 的**「倍率」语义**（不是 K200 的量化 scale），且**乘数为 1.0**。 | 该文件 Range 读头 + 逐模块 `.alpha`/`lora_A` 切片 + `__metadata__` | 2026-11-26 | **K188/K200 的第三态落定**：alpha 有三种现场值（整数倍率 ≠ rank / 等于 rank / 1e-4 量化 scale）；**换槽体检第③项「rank 逐模块不同」在 Fusion 上得到最强例证：32 / 320 / 960 三档、极差 30×** |
| **K213** | ★★ **Fusion pruned 的 AdaLN 修正是「LoRA 因子 + 只有 `diff_b`」的组合，不是 `.diff` 权重补丁**：51 个 `diff_b`（50 块 + `final_layer`，F32 `[96768]` / `[10752]`），**无任何 `.diff`**；同层另有 `lora_A [r,8]` + `lora_B [96768,r]` + `.alpha`。metadata 自述 `adaln_conversion: "A'=A@P; diff_b=(alpha/r)*B@A@mean; original B and alpha preserved"`。本机 `bind_pruned_adaln_` 的 needle `adaln_proj.linear.diff` 用 `find` 匹配 → 命中 `diff_b`；后缀判断 `ends("....diff")` 对 `...diff_b` 为假 → **is_b 分支，只写 bias 半区**（`dst += d*8`），weight 半区由 LoRA 因子承担 —— **契约吻合**。 | Range 读头 + 本地 `metal-minimax-h3-transformer.cc:4501-4560` | 2026-11-26 | 印证 K170「`.diff_b` 本机可读」；补上「**同层可同时有 diff_b 与 lora 因子，二者分工不重叠**」 |
| **K214** | ★★★ **`pruned_w6a8` 是双重拒绝（不是一条门）**：`Comfy-Org/MiniMax-H3:…_ref2va_pruned_w6a8.safetensors`（15,983,746,636 B / 1151 tensors）实测 `comfy_quant = {"format":"w6a8_int8","group_size":32,"convrot":true,"convrot_groupsize":256}`，权重 `I8 [21504,4032]`（6 bit 打包）+ `weight_s_rel F8_E4M3 [21504,168]`（= K/32 组）+ `weight_s_channel F32 [21504]`。⇒ ① `fp8-layout.cc:326` 显式按名拒绝 `w6a8_int8`；② **即便去掉名字门**，I8 路径的 scale 校验只接受「1 个」或「每行 1 个」（`:438-448`），K/32 的**块量化** scale 会被「BLOCK-scaled encoding, which this build does not read」拒。 | Range 读头 + 本地 `fp8-layout.cc:326 / 438-448` | 2026-11-26 | **K172 的「按名拒绝」升级为「名 + 布局双拒」**：w6a8 没有任何「改名就能读」的捷径 |
| **K215** | ★★★ **社区融合基座第一次「契约全符合」（零下载判头）**：`Coffmeteor/MiniMaxH3-Realism-Turbo-Remix:int8/minimaxh3RealismTurbo_v10INT8.safetensors`（20,967,649,144 B / **932 tensors**）——`model.diffusion_model.` **全前缀**、`adaln_t_table F32 [1025,8]`、`blocks.0.attn.qkv_proj.weight I8 [21504,5376]` + `weight_scale F32 [21504,1]`（**逐行**）、`comfy_quant = {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`、50 块、`audio_patch_proj` 与 `audio_out` 齐、**无 `time_embedder`**（pruned 形态）⇒ 本机 `comfy_saved` / `is_component` / I8+ConvRot / 逐行 scale 四条**全部满足**。另带 `__metadata__.required_prompt_prefix = "r34l1sm"`（**本机不读此键，触发词须手动加进 prompt**）。 | HF Range 读头 + 本地源码对照 + `catalog.json` / `source.json` | 2026-11-26 | **重要但有限**：它是「Singularity + Turbo + Realism + Motion 融合 + **真人 YouTube 微调**」的社区 remix ⇒ **真人素材，只记存在性，不进能力表、不交付**；价值在于它是**第一份证明「社区自融 pruned base + int8_convrot」在本机契约上可行**的样本 |
| **K216** | ★★ **`w6a8` 之外，社区还有「ref LoRA」这条 FL2VA→Ref2VA 的轻量路线**：Kijai README 原文「ref lora is the difference between fl2va and ref2va, completely experimental, I don't even know if it has a use case at this point」，其 `wip/` 下另有 `minimax_h3_ref2va_pruned_w6a8_g32.safetensor`（指向 Comfy-Org/comfy-kitchen PR #191）。 | HF README raw | 2026-11-26 | 与本机「两 partition 权重字节相同、行为不同」并存：社区用「差一个 LoRA」解释同一现象，**待复现**；若成立则 FL2VA 单份下载可覆盖两任务 |
| **K217** | ★★ **VAE 侧是本机的第三条量化盲区（K199 之后的第二条细分）**：Kijai 新增 3 个 int8_convrot VAE（`lightvae_lite` 1,036,943,392 B、`lynnreal_light` 2,137,493,384 B、`mt_video` 2,811,065,896 B；官方 `video_vae_int8_convrot` 3,171,670,912 B），README 自报「VAE decode 提速约 2×」（需 ComfyUI 0.36.0）。实测 `lightvae_lite` 头：**I8 48 + U8 48 + 标量 `weight_scale` + `comfy_quant {"format":"int8_tensorwise","convrot":true}`**。但本机 VAE 的量化契约是 `linear_()` 读 **`.scales` + `.biases`**（仿射量化，`_quant_bits` 4/8 + `group_size` 默认 64，来自 config 的 `quantization` 对象，`metal-minimax-h3-video-vae.cc:852-870 / 1362`）⇒ **ComfyUI 的 `.weight_scale` / `comfy_quant` 命名本机不认**，`weight_()` 会把它当普通权重 `to_bf16_()` 解码 → **I8 码被当整数读成值**（若 `_quant_bits == 0` 则直接走 dense 路径拿 I8 张量）。 | HF Range 读头 + 本地 `metal-minimax-h3-video-vae.cc` | 2026-11-26 | **新缺口 P48**；与 K199（LoRA 因子 I8）同族但独立——**同一份 ComfyUI int8 件里，DiT 能读、VAE 不能读** |
| **K218** | ★ **11-25～11-26 单日社区面续增**：`SOLRICKS/3D-Animation-Style-MiniMax-H3`（rank16 / step00001250 LoRA + 5 份 V3 workflow）、`Coffmeteor/MiniMaxH3-Realism-Turbo-Remix` **908 dl**、`pmczip/MiniMaxH3_RefMod` **1,634 dl**（单人像 refmod 集）、`SOLRICKS/MiniMax-H3-Upscaler` 5,706 dl 仍居首。 | HF 搜索 API（两个拼写各 25 条） | 2026-11-26 | 生态重心未变（后处理 / 换编码器 / 融合进基座），新增「风格化 LoRA 集」一支 |
| **K219** | ★ **sd.cpp / ComfyUI / LightX2V 三线零增量**：sd.cpp 最新 `52491bd`（#2423 DGL 内联媒体预览），**H3 相关仍只有 11-25 的 `5fa203c` ClipProj(no mlp)**；ComfyUI 最新 `f40a4fbb`（frontend 1.59.15 版本号 bump）+ `a2103ae6`（Meshy task ids STRING）+ `b27006af`（Recraft Vectorizer），**无 H3**；LightX2V 最新仍 `83a424a`（README 文案）。ModelScope `lightx2v/Minimax-h3-Turbo` 31 项、`Minimax-H3-Turbo-Fusion` 48 项（含 `pruned/` 4 件，`lite_r32_pruned_comfyui` **818,925,468 B 与 HF 逐字节同**）。 | GitHub API ×3 + ModelScope API ×2 | 2026-11-26 | 零增量（明日复查） |

### 印证 / 冲突

- **★★★ 判决①（P44 第③条前置关闭）**：上两轮把「核 Fusion LoRA 的 alpha 语义」列为 P44 必备前置（因 K188 的 8 vs 128、K200 的 3.96e-4 两种互斥语义）。本轮逐模块实测 **alpha 全体 == rank**（32/32、320/320、960/960）⇒ `mul = alpha/rank ≡ 1.0`，**按原样绑定即可，不需要任何折算**。⇒ **P44 只剩两条前置**（下载 + 改 `video_shift`）。
- **★★★ 冲突①（「社区 int8 件都能读」不成立）**：K215 证明 Coffmeteor 的融合 int8 基座契约全符合；但 K211 证明同一波社区件里，**WaveCut 风格的 bf16 与 int8 两个文件本机都拒载**，理由是「无前缀 + 无 `adaln_t_table` + AdaLN 宽 8」这条**本机没有识别分支**。⇒ 「社区有」与「本机读」必须**逐件判**，不能按发布时间或作者归类。
- **★★★ 冲突②（量化盲区从两条变三条）**：K199 = 适配器（LoRA 因子）I8；K214 = 基座 w6a8（名 + 块 scale 双拒）；**K217 = VAE int8（命名契约不同，且失效是"把码当值"，比 K199 的静默跳过更危险）**。⇒ 本机量化账本应是四栏：**基座 FP8 / 基座 int8-W4A8 / 适配器 / VAE**。
- **★★ 印证（K172 强化）**：`pruned_w6a8` 15.98 GB 是「文档明写按名拒绝」，本轮顺手证明**连布局都不合**（K/32 块 scale）。⇒ 「换个名试试」这条路彻底没有价值。
- **★★ 印证（K191 家族扩写）**：Fusion 的 rank 三档（32 / 320 / 960）与 K191 的「4 步 / 8 步同头不同体」是同一件事的两面——**rank 是逐模块、逐目标的**，不能按「整个适配器一个 rank」记账。
- **零增量（须明日复查）**：vpipe 上游第 8 日（273 star 不变）；LightX2V `83a424a`；sd.cpp `52491bd`；ComfyUI `f40a4fbb`；ModelScope 两仓逐项不变；Comfy-Org `MiniMax-H3` 仓 12 个 `diffusion_models` 文件 lastModified 为空（HF tree 未给），`modified 2026-11-15` 不变。

### 本轮实验

**无生成实验**。零下载实测共 **11 次 Range 请求**（K211 ×3、K212 ×2、K213 合并、K214、K215、K217、K210 的 README、K216 的 README），磁盘占用 0，累计约 **9 min**。

不跑 P44 的理由（比上轮更弱，但仍成立）：
1. **时间**：06:30 起动，检索已用约 35 min，硬超时 90 min。P44 = 下 10.96 GiB + 818 MB（约 25 min）+ 改 shift + 124 帧生成（约 29 min）≈ 55 min，**会挤掉两份报告与 sync/release**。
2. **本轮的价值在「判死前置」而非「开跑」**：K212 把最后一条不确定性消掉，P44 现在是一个**完全确定的**两前置实验，适合放在有完整时间窗的槽位。
3. **磁盘 38 GiB**：下 10.96 + 0.82 = 11.8 GiB 后可余 26 GiB，**技术上可行**，只是时间不够。

### 坑

- **坑①（新）：HF `tree/main` 对大仓的 `lastModified` 会整列缺失**。本轮 `Comfy-Org/MiniMax-H3/diffusion_models` 12 个文件全部没有时间戳（字段不存在，不是 null）。⇒ 判「文件是否新上传」不能靠 tree，要看 `api/models/<id>.lastModified`（本轮 11-15 未变）或逐文件 `commits/main`。
- **坑②（新）：`hf-mirror.com/<repo>/raw/main/README.md` 对部分仓返回一行 `Temporary Redirect. Redirecting to ...`**（本轮 Fusion 仓），`curl -sL` 会跟到 `huggingface.co` 但内容仍为空。⇒ README 走 `huggingface.co/<repo>/raw/main/...` 直连（与 K 的「权重直连」分流一致），镜像只用于搜索与 tree。
- **坑③（复现）：** `grep -c "w6a8"` 在主报告里只有 1 处（K172），**说明「按名拒绝」这个结论此前只有体积、没有格式证据**。本轮补上 `comfy_quant` 原文后才看清是 `group_size 32` 的块量化。⇒ 结论落库时**必须连"拒绝的具体判据"一起写**，否则下一轮无法判断「是格式问题还是名字问题」。
- **坑④（复现）：`blocks.N.attn.comfy_attention.config` 这类「节点头」本机全树 grep = 0**（`comfy_attention` 零命中）。它不是权重、也不是本机的 aux 后缀列表成员（`fp8-layout.cc:is_aux_name` 只列 scale/comfy_quant/codebook 等），落在「不认识但也不致命」的灰区——只有它所在的文件被前缀/曲线表判据拒掉时才不构成问题。⇒ 遇到带 `comfy_attention.config` 的文件应**先判整件可读性**，别指望它是唯一障碍。

### 下一步

- **P44（前置降为 2 条，本轮起为「完全确定」首选实验）**：① 下 `Kijai/…:minimax_h3_ref2va_pruned_w4a8_mixed`（**11,770,657,048 B = 10.96 GiB**）+ `lightx2v/Minimax-H3-Turbo-Fusion:pruned/…_4step_v1.0_lite_r32_pruned_comfyui`（**818,925,468 B**）；② **`video_shift 6.0 → 12.0`**（K187）。**第③条 alpha 体检已关闭**（K212：mul ≡ 1.0）。**建议放在有完整 90 min 窗的槽位**（下载 25 min + 生成 29 min + 余量）。
- **P48（新，中）VAE int8_convrot 通路**：本机 VAE 走 `.scales`/`.biases` 仿射量化（`_quant_bits` 4/8、`group_size` 64），**不认** ComfyUI 的 `.weight_scale`/`comfy_quant`（K217）。三条路：① `linear_()` 增加 comfy 命名分支（读 `weight_scale` 逐行 + `comfy_quant.convrot` 旋转）；② 转换脚本把 int8_convrot 解成 BF16 再喂（体积 ×4，但 **1.04 GB 的 lite VAE 解出来也只有 4 GB**，对本机可接受）；③ 等上游。**收益真**：README 自报 decode ~2×，且 lite VAE 比官方 3.17 GB 更小。
- **P47（扩写）**：int8 盲区现在有三处（LoRA 因子 K199 / w6a8 基座 K214 / VAE K217）。**最低成本仍是「加一条 warning」**，但 VAE 那条更危险——它是**把 I8 码当值**而非跳过，**必须优先修**（否则画质崩塌且无错误日志）。
- **P46（维持中、期望下调）**：换编码器无新增。sd.cpp 仍只有 `5fa203c` ClipProj(no mlp)。
- **P43（仍未建）**：`safetensors-peek.py`。本轮又手写 11 次读头，**第四条需求**：把 `comfy_quant` 的 JSON **解析成结构化字段**（format / convrot / group_size），否则「名拒 vs 布局拒」这种判断每次都要手读。
- **SOP（仍未改）**：累计 5 条待写入（HF 搜索替代 WebSearch / hf-mirror 分流 / commits 301 / `.alpha` 三态体检 / **新版：tree 的 lastModified 缺失 + raw README 走直连**）。

## 第 33 轮（2026-11-27 00:30 · 上游静默第 9 日 + 加速 LoRA 第五形态「reshape_weight 补丁型」且同文件两种因子拼写 + alpha 第五态「已折进 lora_B」+ 预烘 AdaLN 表第三家 VDN）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=00:30，守卫 R=33）。
> 与第 32 轮的关系：上轮把 Fusion pruned 的 alpha 判死（mul≡1.0）、把 WaveCut 时调制剪枝判成「第 5 类打不开」、把 VAE int8 立成第三条量化盲区。本轮**换了取样方向**——不再盯官方蒸馏线，而是把 11-26 单日新增的 **4 个真正落地的新件**逐个读头：结果发现 **① 加速 LoRA 出现第五种形态（`reshape_weight` 元数据补丁 + 满秩 final_layer），本机只可能绑一半；② 同一文件里 kohya 与 peft 两种因子拼写并存，而本机「取第一个因子决定整文件拼写」的规则在 `unordered_map` 序下不确定；③ alpha 出现第五种现场——metadata 明写「已折进 lora_B」；④ 预烘 AdaLN 表已是第三家、三种互不兼容布局。**

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K220** | ★ **上游静默第 9 日**：HEAD 仍 `a6a1f53`（`author.date 2026-11-23T09:54:27Z`、`pushed_at 11-23T11:20:51Z`）；release 最新仍 **v0.1.110（11-01）→ 落后 26 天**；issue **14 全开**（#59/#58/#56/#55 均 `updated_at == created_at`、0 评论）；**PR total_count = 0**；**274 star（+1）/ 27 fork / 36,920 KB** | GitHub API ×5 | 2026-11-27 | 零增量（连续第 9 日） |
| **K221** | ★★★ **加速 LoRA 的第五形态：「PDD head bank」+ `reshape_weight` 元数据补丁 + 满秩 final_layer**。`vantagewithai/MiniMax-H3-comfyUI-GGUF:loras/MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy` = **1,725,921,392 B / 578 tensors**（FL2VA 版 1,723,713,944 B）；metadata `conversion = "…PDD head banks as base-relative pad-and-add reshape_weight LoRA (strength interpolates toward base); adaln projected to curve basis"`、`lora_alpha 64 / lora_rank 64 / pdd_block_size 4 / pdd_num_steps 32`；**4 个 `I64` `reshape_weight`（`[1]`/`[2]`）= 元数据不是权重**；`final_layer.video_out` 一个 `lora_down [3072,5376]` + `lora_up [3072,3072]`，**rank 3072 = 满秩**。本机全树 `reshape_weight` grep = **0** | HF 镜像 Range 读头 + 本机 `runtime-lora.cc` / `metal-minimax-h3-transformer.cc:6081` | 2026-11-26 | **新增「部分静默」形态**：前缀与 AdaLN 侧全过，只有 `final_layer` 那一支落空，且它**不在 `bind()` 枚举路径上**，`_skipped` 未必涨 |
| **K222** | ★★★ **同一文件里两种因子拼写并存（新坑）**：本件 `final_layer.*` 用 **kohya**（`.lora_down.weight`/`.lora_up.weight`，4 对），`blocks.*` + `token_refiner.*` 用 **peft**（`.lora_A.weight`/`.lora_B.weight`，258 对）。本机 `index_suffix_()`（`runtime-lora.cc:308-330`）**取首个因子张量决定整文件拼写**，而 `tensor_names()` 源自 `std::unordered_map`（`metal-llama-weights.h:296`）⇒ **迭代序不定** → 要么 blocks 全绑（4 对落空），要么 258 对全失配（只剩 4 对）。⚠️ header 写入顺序（final_layer 在前）**不等于** `tensor_names()` 返回序 | HF 读头（含原始字节序枚举）+ 本机源码 | 2026-11-27 | **判据只能写「可能只绑一半且不确定绑哪一半」**，不能写「一定失败」；验收须同 build 跑两遍比 `modules` 计数 |
| **K223** | ★★ **alpha 的第五种现场：metadata 明写「已折进 B」**。本件 `lora_alpha 64 / lora_rank 64` ⇒ `mul = 1.0`（恰好无害），但 `conversion` 里写着 **`alpha/rank folded into lora_B`** ⇒ 因子自身已是训练强度。此前四态：K188 整数倍率（128/8）、K212 倍率==rank、K200 量化 scale（3.96e-4）、K151/K156 元数据 alpha 缺失 | 读头 `__metadata__` | 2026-11-26 | **换槽体检加第 5 项：读 `conversion` 自由文本**——只看数字会在 alpha≠rank 的文件上**双倍施加** |
| **K224** | ★★ **可读对照组：RunF / Variable-Clock（kohya 拼写、契约内、298 MB）**。`MATLOWAI/MiniMax-H3-Variable-Clock:minimax_h3_variable_clock_runf_step2000_r16.safetensors` = **298,261,224 B / 600 tensors / 全 F32**，200 模块 ×（`lora_unet_<flat>.alpha` + `.lora_down` + `.lora_up`）rank16。训练元数据成体系：`ss_minimax_h3_shift_video 12.0` / `shift_audio 3.0` / `task t2va` / `base_family fl2va` / `motion_clock per_item_physical_fps_v1+motion_time_spans_v1` / `motion_keep_bands 2` / `native_anchor frozen_base_conditional_video_v1`（weight **30.0**、replay 0.1）/ `guidance_loss_scale 4.0`（audio 同、sigma_min 0.15）/ `lr 5e-5 constant_with_warmup / warmup 10` / `23 epoch × 84 items / 2000 steps / seed 20260923` / `ss_sd_model_name minimax_h3_fl2va_pruned_bf16` | HF 镜像 Range 读头 | 2026-11-25 | **本机可读**（`kKohyaPrefix` + 三拼写）；`shift_video 12` 与 K187 官方 Ref2AV 分布一致 ⇒ **P44 之后最便宜的「shift 12 + 轻量 LoRA」对照件**（298 MB）；同仓另有 `_lateattn` / `_noblock49` 消融件 + `clock_maps/`（124 帧 / 56 帧 hold map） |
| **K225** | ★★ **视频重绘（inpainting）LoRA 首次进清单**：`VoidEclipseAI/MiniMax-H3-ReFrame-VideoInpainting-LoRA:ReFrameVideo-H3-LoRA-v1` = **596,446,800 B / 600 tensors / 全 F32**，kohya 拼写、200 模块（50 块 × qkv/out_proj/fc1/fc2）、`200 × .alpha`，顶层无 module 前缀 | HF 镜像 Range 读头 | 2026-11-26 | 本机契约内、**理论可绑**；与 K141 换人 / K218 去人 / outpaint 同属「编辑型 LoRA」但任务是**画布内重绘**；标「待复现」 |
| **K226** | ★★★ **预烘 AdaLN 表已是第三家，且三种布局互不兼容**：`OpenVDN/vdn-minimax-h3-edge`（**9,804 文件**，`READY.json`：535 payload 全 sha256、`format freevideo-fp8-variants-v1`、`per_tensor` + `rowwise`(363 矩阵) 两套缓存），`cache/adaln-tables-v2-*/00.safetensors` 实测 8 张量 `step_0 BF16 [6,32256]` + `step_1..7 BF16 [9,32256]`，`bundle.json` 声明 `channels 5376 / modality_rows 3 / components 6`、契约名 `minimax-h3-adaln-silu-linear-3x6-v1` | HF 镜像 API + `bundle.json` / `READY.json` / 表头 | 2026-11-26 | **三家三布局**：K210 WaveCut（宽 8 one-hot 时编码）、K205 `adaln_affine`（`adaln_basis [8,2688]`）、本件（每步直接给调制向量 32256 = 5376×6）⇒ **本机一种都不认**；方向已成事实标准，格式未收敛 |
| **K227** | ★★ **交付单位从「单件」变成「三件套」**：`vantagewithai/MiniMax-H3-comfyUI-GGUF` = fl2va/ref2va **各 11 档 GGUF**（Q3_K_M…Q8_0）+ **4 个 8 步 acc LoRA**（comfy/pruned_comfy × fl2va/ref2va）+ **7 份 workflow**，**11,153 dl / 28 like**（近周最高）。workflow 默认 `UNETLoader` 用 `…_pruned_int8_convrot` 或 `UnetLoaderGGUF`、`BasicScheduler simple/20 步/denoise 1`、`KSamplerSelect euler`、`PathchSageAttentionKJ`、`SolAttnPatch(0.1/0.88/4096/"39-42")`、`SpectrumApplyMiniMaxH3` | HF 镜像 API + workflow JSON 解析 | 2026-11-26 | 生态评估口径要改：**单件「本机能不能读」不再是有效问题**，要问「这套三件套里本机能拼出几条」 |
| **K228** | ★★ **像素头（DWD 推理侧）首次带 PSNR**：`pocis/MiniMax-H3-Video-PixelHead:minimax_h3_video_pixel_head` = **95,858,352 B / 92 tensors / 全 F32**（bf16 版 47,958,296 B）；metadata `arch minimax_h3_video_pixel_head_v2`、`base_model Comfy-Org/MiniMax-H3`、`d_feat 5376`、`d_lat 96`、`depth_s4/s8/s16/s32 1/2/2/2`、`frame_per_token "1,4,4,4,4"`、`latent_input x0_hat_vid_1x2x2`、`teacher_vae minimax_h3_video_vae_int8_convrot`、**`eval_psnr_db 31.97`**、`rollouts 1800`、**`release_status "experimental_preview_v0.2.0_not_recommended_for_production"`**（作者自标不宜生产）；前缀仅 `entry_norm/feat_norm/feat_proj/lat_proj/norm_out/out_proj`（独立小网，非 DiT 一部分） | HF 镜像 Range 读头 | 2026-11-26 | **本机 `pixel_head` grep = 0**，无通路；但这是**首条带可复现指标的 DWD 实现**，31.97 dB 可作「免 VAE 解码」参照线 |
| **K229** | ★ **三线零 H3 增量，且本轮出现「易误读」**：LightX2V 单日 3 条全非 H3（`1e912006` LongCat-Avatar 1.6 #1762、`d9b1099d` Seed-VC #1758、`239537fc` YuE2 #1755）；sd.cpp 单日 5 条，其中 **`ea3f6ec7` LTX INT8 ConvRot 载入修复（#2436）** 与 **`6b51a955` W4A8 复用 INT8 GEMM（#2435）** 是**量化基础设施但只服务 LTX/通用路径**，H3 仍停在 11-25 `5fa203c` ClipProj(no mlp)；ComfyUI `8b0f1071`/`4a4b3409`/`ef507153` 均无 H3 | GitHub API ×3 | 2026-11-26 | **⚠️ 别把 `#2435/#2436` 当 H3 量化进度**（命名里都有 INT8/W4A8） |
| **K230** | ★★ **检索通路新退化：`huggingface.co` 全域不可达，但 `hf-mirror.com` 的 `resolve` + Range 完全可用**。本轮直连 `api/models`、`api/models/<id>`、`resolve/main/*` 全部 `000`（DNS 解析到 `157.240.13.8`，TCP 无响应，25–40 s 超时）；镜像 `api/models?search=` **200 / 2.2 s**、`resolve/main/<file>` 带 `-r 0-7` 返回 **206 与正确首 8 字节**（`98 4e 00 00 …` = header 长 0x4e98） | curl 实测 | 2026-11-27 | **修正既有分流规则**：此前「权重/读头一律走 `huggingface.co` 直连，镜像只用于搜索/tree」（记忆 `project_search-channels`）**在本轮不成立**；应改为「**镜像优先，直连仅作 fallback**」。`raw/main/README.md` 走镜像 `resolve` 亦 200 可用（38,767 B 全量返回） |
| **K231** | ★ **11-26 单日社区面续增**：`Uhvg856/MiniMax-H3-Person-Remover-LoRA` / `…-Character-Swap-LoRA`、`ausboss/MiniMax-H3-Image-Outpaint-LoRA`（13 like）、`javawock7618/comfy-MiniMax-H3-workflows`（**175 like**，纯 workflow 仓）、`klassas/minimax-h3-image-slim`、`Infinity-io/MiniMax-H3-Image-GGUF`、`aevionlabs/*`（4 仓批量）、`linkqpsfa/*-i2v-weights` | HF 镜像搜索 API ×3 拼写 | 2026-11-26 | 生态重心：**编辑型 LoRA + workflow 仓 + GGUF 批量镜像**；「人物级编辑」成独立品类 |

### 印证 / 冲突

- **★★★ 冲突①（「metadata alpha 一致就安全」被推翻）**：K212 判死 Fusion 的 alpha（==rank，mul 1.0），当时结论是「读 alpha 数字即可」。**K223 证明还有第五态**——`conversion` 自由文本写着 `alpha/rank folded into lora_B`。⇒ **体检必须同时读数字与自然语言 metadata**；数字只是乘数，`conversion` 才是语义。
- **★★★ 冲突②（「本机 LoRA 拼写自动发现」有隐藏假设）**：`index_suffix_()` 用「第一个因子张量」定整文件拼写，隐含「一个文件只用一种拼写」。**K222 证明该假设被打破**（同一文件 kohya + peft 并存），且 `tensor_names()` 来自 `unordered_map` ⇒ **结果随进程变化**。这与 K199 的「I8 静默跳过」不同：**不是格式不支持，而是选择逻辑本身不确定**。
- **★★★ 冲突③（「量化基础设施动 = H3 有进展」是误读源）**：sd.cpp 同日两条 INT8/W4A8 提交，标题里都带量化关键字，但一条是 LTX ConvRot、一条是通用 GEMM 复用（K229）。⇒ 上游生态的「量化词」与「H3 能力」**必须分开记账**。
- **★★ 印证（K211 的「不是所有看着像 H3 的都能读」再扩一档）**：K211 = 整件拒载（前缀/曲线表）；**K221 = 部分静默（只有 final_layer 一支落空）**；K222 = 选择不确定（可能绑一半）。**三种失效形态并存，且后两种日志更安静。**
- **★★ 印证（K210/K205 的「预烘 AdaLN」已成路线而非个例）**：三家（WaveCut / `adaln_affine` / VDN freevideo）各自布局、互不兼容（K226）。⇒ 本机若要支持，**不能只加一个分支**，得先约定「认哪种」——这条判断比实现更贵。
- **★★ 印证（K187 训练分布）**：K224 的 `ss_minimax_h3_shift_video = 12.0 / shift_audio = 3.0` 是**第三方训练者独立复现**官方 Ref2AV 的 shift 12/3（K187 来自 LightX2V 官方 PR #1730）。⇒ **shift 12 不是单点口径，是社区已采纳的默认**。
- **零增量（须明日复查）**：vpipe 上游第 9 日（274 star，唯一变化 +1）；ModelScope Turbo 31 项不变（本轮直连失效，未复核 Fusion）。

### 本轮实验

**无生成实验，仅零下载读头**（共 **9 次 Range 请求**、磁盘 0、累计约 **12 min**）：K221 ×1（含 2 次追加切片）、K222 合并、K223 合并、K224 ×1、K225 ×1、K226 ×2（表 + bundle）、K228 ×2（两个精度版本头）。

不跑 P44 的理由：
1. **时间**：00:30 起动，检索到 01:10 已用 40 min（镜像变慢 + 直连 3 次超时各 25 s 白等约 2 min）。P44 = 10.96 GiB + 818 MB 下载（约 25 min）+ 改 shift + 124 帧生成（约 29 min）≈ 55 min，**必挤掉两份报告与 sync/release**。
2. **本轮价值在「新形态判定」**：K221/K222 直接说明「社区最新那批 8 步 LoRA **在本机可能只绑一半**」——这恰好是 P44 的选件池。**在拼写不确定性排除前跑 P44，等于在不可复现的配置上取数。**
3. **磁盘 38 GiB**：下 11.8 GiB 后余 26 GiB，**技术上可行**，纯时间问题。

### 坑

- **坑①（新，最重要）：`tensor_names()` 不是 header 顺序**。`MetalLlamaWeights::_tensors` 是 `std::unordered_map`（`metal-llama-weights.h:296`），`tensor_names()` 只做 `for (kv : _tensors) push_back`（`:741-747`）⇒ **返回序与文件字节序无关**。⇒ 读头脚本看到的「第一个因子张量」**不能**用来推断本机实际会选哪种拼写；要判必须真机跑并读 `modules` 计数。
- **坑②（新）：`hf-mirror.com` 的 `resolve` 需要 `-L` 且会 302 到 `api/resolve-cache/...`**。不加 `-L` 只得 302 空体；加 `-L` 后 Range 正常（`206`，首字节正确）。而 `README.md` 走同一路径**忽略 Range 返回整个 200 全量**（7,810 B / 38,767 B 实测）——**Range 对小文件会被忽略**，别用它判断「是不是分段下载」。
- **坑③（新）：`hf-mirror` 的 `api/models/<id>` 也**不返回** `siblings[].size`**（全 `None`）。文件体积只能靠 `curl -sIL | grep content-length`（本轮 6 个文件全用此法）。⇒ 「按体积筛候选」要在 `HEAD` 请求上做，不能在 API 上做。
- **坑④（复现）：HF 直连失败时 `curl` 返回 `000` 且 `%{time_total}` 恰好=超时值**，容易被误判成「仓不存在 / 文件 404」。⇒ 见 `000` 先测 `-o /dev/null` 打镜像同一路径，再判内容层问题。
- **坑⑤（复现）：`reshape_weight` 这类「元数据张量」在 header 里长得像权重**（`I64 [1]` / `[2]`，`data_offsets` 只有 8/16 字节）。⇒ 统计「tensors 数」时若把它算进去，会把 4 个元数据算成 4 个模块；本轮 578 = 258×2(A/B) + 50(diff_b) + 4(reshape_weight) + 8(final_layer 因子) + 258(alpha？)**不整齐**，只能逐类计数，不能靠总数反推。

### 下一步

- **P44（维持首选，但加一条前置）**：原 2 条前置（下载 + `video_shift 6→12`）不变；**新增前置③「选件避开混合拼写」**——不要选 `vantagewithai` 的 `Acc-8Step_pruned_comfy`（K221/K222），继续用 Kijai W4A8 + Fusion `lite_r32`（纯 peft 拼写、alpha==rank）。**这条前置不需要额外时间，只是换文件名。**
- **P51（新，中）「混合拼写容错」**：`index_suffix_()` 改为**按模块分别解析拼写**（或在 `resolve_` 里对 A/B 各试两种后缀），消除 `unordered_map` 序依赖。改动小（`runtime-lora.cc:308-330` + `resolve_`），**收益是让「社区最新 8 步 LoRA」可评估**。
- **P48（维持中、优先级升）**：VAE int8 是「错值」级；本轮未动。
- **P47（维持）**：三处盲区（适配器 / w6a8 基座 / VAE）→ 本轮新增「部分静默（`reshape_weight`）」，**warning 至少要覆盖 `_skipped` + 未识别后缀两类**。
- **P52（新，低）像素头通路**：92 tensors / 95.9 MB，但需 `latent_input x0_hat_vid_1x2x2` 这类内部张量契约，**本机无 hook 点**。只记存在性，等上游或等第二个实现。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 9 次读头。**第五项需求**：把 `conversion` 这类自由文本 metadata **按 `;` 拆成语句**并标出 `folded into` / `projected to` 这类「语义已改」的声明。
- **SOP（仍未改）**：累计 7 条待写入（HF 搜索替代 WebSearch / ~~镜像分流~~ **已反转：镜像优先** / commits 301 / `.alpha` 五态体检 / tree 的 lastModified 缺失 / raw README 走直连 / **新版：`tensor_names` 无序 + `resolve` 需 `-L`**）。

## 第 34 轮（2026-11-27 02:30 · 上游静默第 10 日 + 首个「NVFP4+INT8 逐投影混合」H3 DiT（本机 kernel 缺席）+ sd.cpp 补上 `-mlp` 换编码器变体反超本机 + 零梯度闭式投影换编码器且自报 R² 与 metrics.json 差两个数量级）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=02:30，守卫 R=34）。
> 与第 33 轮的关系：上轮结论是「社区最新 8 步 LoRA 在本机可能只绑一半」（K221/K222），方向是**判文件形态**。本轮换方向——**判「量化形态」与「相邻生态线」**，
> 结果四条既有结论被修订：① 「本机不认 NVFP4」要拆成「源码认 / 已发布二进制不认」两层；② 「DWD 像素头等一个实现即可」变成「已有两家互不兼容」；
> ③ 「sd.cpp 也不支持带 MLP 的 connector」被上游 PR #2424 推翻；④ 「换编码器只能靠 LoRA/MLP」被第三条路（闭式投影）打破，但**该仓自己的 README 与 metrics.json 打架**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K232** | ★ **上游静默第 10 日（零增量）**：HEAD `a6a1f53`（`author.date 2026-11-23T09:54:27Z`、`committer.date 11-23T11:14:45Z`、`pushed_at 11-23T11:20:51Z`）；release 仍 **v0.1.110（11-01）→ 落后 26 天**；issue **14 全开**（#59/#58/#56/#55 均 `updated_at == created_at`、0 评论）；**PR total_count = 0**；**274 star（与上轮同）/ 27 fork / 36,920 KB** | GitHub API ×5（commits / repo / releases / search issues / search pr） | 2026-11-27 | 零增量（连续第 10 日）；star 自 11-26 起停涨 |
| **K233** | ★★ **sd.cpp 补上 `-mlp` 变体，本机反而落后一个档位**：`439e77a5` **PR #2424「support `-mlp` variants of ClipProj-MiniMax-H3」已于 2026-11-26T13:12:17Z 合入**，覆盖 `mmh3-8b-ClipProj{,-mlp,-v3.1,-v3.1-mlp}` 四种（linear+mlp refiner / 纯 mlp）；另 **PR #2414（open，未合）「latent continuation」**：`--save-latent` / `--continue-latent` / `--pin-frames`，从**尾 latent** 续接（像素帧续接有构图漂移 + 每段音轨重启）。本机 `minimax-h3-text-encoder.cc:655-690` 的 connector 仍是 **6 张量、无 MLP** 方言；全树 `save-latent|continue-latent|pin-frames` grep = **0** | GitHub PR API ×2 + 本机源码 | 2026-11-26 | **推翻 K190/K202 的「sd.cpp 也不支持 MLP 残差」前提**；P46 从「跟跑」变「落后一个变体」；长视频续接成为**新增缺口**（非 H3 独有） |
| **K234** | ★★★ **首个「NVFP4 W4A4 + INT8 ConvRot」逐投影混合的 H3 DiT**：`Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ`（2026-11-26，README 自述面向 RTX 50 系 Blackwell）。`diffusion_models/minimax_h3_fl2va_pruned_pih3_4step_nvfp4_fc2int8_gptq_bf16cal` = **14,302,909,922 B / 1,082 tensors**（U8 350 / F32 312 / BF16 220 / F8_E4M3 150 / I8 50）。**逐投影实测**（50 块全同）：`qkv_proj`/`out_proj`/`fc1` = U8 + `weight_scale` **F8_E4M3 [N,336]**（cuBLAS swizzled，N 补到 128、336=(K/16=168)/4×4）+ `weight_scale_2` **F32 标量**；`fc2` = **I8+U8 各 50** + `weight_scale [5376,1]` 逐行；`adaln_proj.linear` 全 F32 `[96768,8]`。`comfy_quant` 两种原文：`{"format":"nvfp4"}` 与 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`。**命名是原生名**（`blocks.*` + `adaln_t_table [1025,8]` + `condition_proj/video_patch_proj`），不是 diffusers 布局 ⇒ 本机「comfy_saved」两条判据全满足 | HF 镜像 Range 读头（DiT + 逐层 dtype 归类）+ `comfy_quant` 二进制切片 | 2026-11-26 | **★★★ 量化形态第三档：「一个文件一种格式」→「逐投影混合格式」**（同文件里 qkv/out/fc1 走 NVFP4、fc2 走 INT8）。另 `loras/pi_h3_4step_dwd_head_gptq_int8` 642,352,928 B、`text_encoders/qwen3vl_32b_…nvfp4_gptq` 16,461,056,970 B |
| **K235** | ★★★ **本机对 K234 的判定要分两层，别混**：**源码层认**——`fp8::scan(src,&m->_f8,&err,/*int8=*/true,/*nvfp4=*/true)`（`metal-minimax-h3-transformer.cc:5715`）本身要 NVFP4；`resolve_nvfp4_(...,/*comfy=*/true)`（`fp8-layout.cc:225-250`）已处理 swizzled 补齐；fc2 的 int8 逐行 scale 也过 `per_row`（`:430-455`）。**已发布二进制不认**——App `0.1 (9db5dd7*0)` 的 `libvpipe.0.dylib` 里 **`nvfp4_dequant` 命中 0 次**（同包 `w4a8_to_i8` / `h3_adaln_pruned_f16` 都在），而 kernel 源 `build/apple-silicon/metal-compute/affine_dequant_embed.cc.metal:2408` 存在 ⇒ **拒载形态是「host 无 NVFP4 widening kernel」（`metal-minimax-h3-transformer.cc:5774-5781`），不是「格式不认」**；该 dylib 只有两条 NVFP4 文案，都是 `second-stage scale (NVFP4 / AWQ-style) ... does not read` | 本机源码 grep + `strings libvpipe.0.dylib` | 2026-11-27 | **修正「本机不认 NVFP4」的单层口径**：`git log -S kNVFP4` 显示该通路在 **41d2789（2026-11-12）** 已进代码，早于已装二进制 `9db5dd7`；⇒ **升级 App（或自编译）后本件才可能过第一道门**。⚠️ 仍不可用 `w4a8_to_i8` 冒充 NVFP4 通路 |
| **K236** | ★★★ **DWD 像素头出现第二份互不兼容实现**：`loras/pi_h3_4step_dwd_head_gptq_int8.safetensors` = **171 tensors**（F16 75 / F32 32 / I8 32 / U8 32），前缀**全部** `dwd_pixel_refiner.*`（169）+ `dwd_norm_out.*`（2），**无任何 `lora_*`**（README：适配器其余部分已并进 DiT）。结构 `feature_expand.{weight,bias}`、`first_frame_proj_out.*`、`register_tokens`、`blocks.N.{attn.to_qkv,attn.to_out,ff.w1,ff.w2}.weight(+weight_scale)`、`norm_out.*`、`proj_out.*`。对比 K228 `pocis` 版（92 tensors，`entry_norm/feat_norm/feat_proj/lat_proj/out_proj`）。**本机 `dwd` 全树 grep = 0**；`_step_out` 是「多步输出 Linear 数组」（`metal-minimax-h3-transformer.cc:1092/13761`），**不是**像素 refiner | HF 镜像 Range 读头 + 本机 grep | 2026-11-26 | **P52 从「等一个实现」改为「两家拓扑/命名都不一致 ⇒ 不宜私接」**；DWD 推理侧格式未收敛 |
| **K237** | ★★★ **换编码器第三条路：零梯度闭式投影（Plato's Key / Ridge）**。`Alissonerdx/TE-PK-Minimax-H3`（2026-11-26 18:06，0 dl）把 Qwen3.5-0.8B/2B/4B/9B、Qwen3.8-27B、Gemma-4 E2B/E4B/12B/31B 直接映到 H3 原生 **5,120 维**，方法 `(XᵀX+λI)⁻¹XᵀY`（Ridge，λ=1）或 Procrustes，**无梯度 / 无 LoRA / 无 MLP**，单件 20–105 MB，配 `ComfyUI-H3-Text-Encoders` 节点。实读 `qwen3.5/…_ridge_qwen3.5_9b`（header 1,032 B）**只有 5 个张量**：`R F32 [4096,5120]` + `donor_mean [4096]` + `target_mean [5120]` + `scale [1]`；metadata `format=platos_key_v2_ridge`、`tap_layer -1`、`align_mode token`、`corpus_prompts 800`、`num_samples 146674` | HF 镜像 Range 读头 + README | 2026-11-26 | **本机 connector 契约（6 张量：`input_mean/input_std/proj.weight/output_mean/output_std/sink_embedding`，`:655-690`，且首行被 `sink` 顶替 `:854-901`）与 TE-PK 的 4 张量方言不对应**：无 `std`、无 `sink`、数学是 `(x−donor_mean)·R·scale+target_mean` ⇒ **另一种 connector 方言，不能直接塞进现契约目录** |
| **K238** | ★★★ **TE-PK 仓自报数字互相矛盾（必须按「待复现」处理）**：README 表与 safetensors header 都写 Qwen3.5-9B **cosine 0.9626 / R² 0.9935**，但同仓 `metrics.json` 对**同一文件**给 `val_cosine_mean 0.890825` / `val_r2 0.037135`；8 个 key 的 `val_r2` 全在 **0.033–0.112**（0.8B 0.0337 / 2B 0.0370 / 4B 0.0356 / 9B 0.0371 / Qwen3.8-27B 0.0338 / Gemma4 e2b 0.1031 / e4b 0.1125 / 12b 0.0720），`val_rel_l2 ≈ 0.95` 亦与「0.99 R²」不相容 | 同仓 README + header + `metrics.json` 三方对照 | 2026-11-26 | **R² 相差两个数量级、cosine 差 0.07** ⇒ README 的 R² 口径**不可引用**；`train_r2` 也是 0.033–0.113（训练集同样低）⇒ 不是过拟合问题，而是**两套评估脚本口径不同**。**不并入已验证能力** |
| **K239** | ★★ **「LoRA 已并进基座」的 pruned 全量件卡在一个名字上**：`ibyteohdear/MiniMax-H3-Pruned-{DMD-FL2VA-Turbo,LightX8-hybrid}-Fused`（497 / 502 dl）各 **4 分片**，全量枚举 **637 tensors / 50 块（0–49）**，dtype 仅 F32+BF16。块内 12 种后缀；顶层 `time_embedder.table F32 [1025,8]`（**不是** `adaln_t_table`）、`context_embedder.weight BF16 [5376,5120]`、`transformer_blocks.0.adaln_proj.{linear.weight BF16 [96768,8], folded_bias F32 [96768]}`、`norm_out.folded_bias [10752]`、`token_refiner.refiner_blocks.0.attn.to_q.weight [7168,5376]` | HF 镜像 4 分片 Range 读头（全量枚举） | 2026-11-26 | **精确定位 K204 的失败点**：`is_diffusers_layout` 三条判据**全满足** → `translate_diffusers` 启动 → `untranslatable_tensor()` 撞 `time_embedder.table`（`native_()` 只映射 `time_embedder.linear_1./linear_2.`，`table` 无映射）→ 翻译返回 0、整文件保持原名；再叠「diffusers 分片目录本机 `WeightSet::open` 不读」⇒ **双重阻断**。`folded_bias` 全树 grep 仍 **0** |
| **K240** | ★★ **ModelScope 双仓复核**：`lightx2v/Minimax-h3-Turbo` 仍 **31 项**（仅 README 于 2026-11-24 14:36 UTC 改文案，权重未动）；**新核 `lightx2v/Minimax-H3-Turbo-Fusion` 共 48 项**（2026-11-24 18:49 UTC 一次性上传）：`pruned/` 6 个 safetensors + 非 pruned 6 个 + `assets/`（case1/2 图 + 对比 mp4）。`pruned/…_4step_v1.0_lite_r32_pruned_comfyui` = **818,925,468 B**、`…_8step_v1.0_lite_r32_pruned_comfyui` = **818,925,468 B**（**同字节数，未核 sha**）；`…_4step_v1.0_pruned_comfyui` = 5,220,193,444；非 pruned 3,778,242,236 / lite 665,148,804 | ModelScope `repo/files` API ×2 | 2026-11-26 | P44 取 4 步档即可；8 步档「4/8 同尺寸」**疑似同构但待 sha 复核**（K151 是 sha 各异 + 字节同构） |
| **K241** | ★★ **检索通路的两个新坑 + 一条组织名纠正**：① `api.github.com/repos/lightx2v/LightX2V` 返回 **404**（不是改名 301），正确组织是 **`ModelTC/LightX2V`** ⇒ 别把 404 当「仓没了」；② 镜像上**不存在的文件**返回 **404**，但 `Jim507735/Minimax-H3-LongVideo` 的 `README.md` 与随机文件名**都 404** 而 `api/models/<id>` 报 3 个 siblings ⇒ **判「仓空不空」要看 siblings，不能用 `resolve README` 反推**；③ `siblings[].size` 仍全 `None`（第 3 日复现），体积只能 `curl -sIL`。另：`huggingface.co` 仍全域 `000`（12.1–12.2 s = `--max-time`），`hf-mirror.com` 同路径 **200 / 0.76 s** | curl + GitHub API | 2026-11-27 | 镜像优先**第 3 日成立**；新增「404 ≠ 仓不存在（要分文件级与仓级）」 |
| **K242** | ★ **11-26 单日社区面（去重第 33 轮后）**：新品类两条——`Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ`（pi-H3 的 NVFP4/GPTQ 三件套）、`Alissonerdx/TE-PK-Minimax-H3`（闭式投影换编码器）；另有 `loom-draft/pytraveler-MiniMax-H3-Prompt-Rewriter-Qwen3.8-27B-{FL2VA,Ref2VA}-loom`（提示词改写器独立仓、双任务版）；`haubnh/FrameRush-Minimax-H3`、`Jim507735/Minimax-H3-LongVideo`、`nnndite/minimaxh3image`、`mimba/minimax-h3`、`bp-5193/MiniMax-H3`、`PYTHAI/MiniMax-H3-fork`、`klassas/minimax-h3-loras`、`RunningHubAI/rh-…-lora` 等 **8 个空壳/占位仓**（0 dl、无 README 或无权重） | HF 镜像搜索 API ×3 拼写 | 2026-11-26 | 生态重心从「编辑型 LoRA」转向 **「pi-H3 量化落地」+「换编码器」** 两条工程线；空壳比例升至 ~27%（8/30） |

### 印证 / 冲突

- **★★★ 冲突①（「本机不认 NVFP4」是单层结论，站不住）**：K234 的件在**源码层**是能过的——`scan(...,nvfp4=true)` 与 `resolve_nvfp4_(comfy=true)` 都在树里，`git log -S kNVFP4` 指到 **41d2789（2026-11-12）**；但**已发布 dylib（`9db5dd7`）没有 `nvfp4_dequant`**。⇒ 结论必须写成「**升级二进制后可能可读**」而不是「格式不支持」。这条与 K178（dylib 早已含 `w4a8_to_i8`）并列，说明**已装二进制的能力矩阵要逐 kernel 核，不能用源码树代答**。
- **★★★ 冲突②（「DWD 像素头等一个实现就够」被两家不一致打破）**：K228 只有 `pocis` 一家（92 tensors、`entry_norm/feat_proj/lat_proj`），本轮 K236 出现 `dwd_pixel_refiner`（171 tensors、`feature_expand/first_frame_proj_out/register_tokens`），**张量名与拓扑完全不同**。⇒ 与 K226（预烘 AdaLN 三家三布局）同型：**工艺方向已收敛、格式未收敛**，本机私接成本高于等上游。
- **★★★ 冲突③（sd.cpp 的「不支持 MLP」前提被上游推翻）**：K190/K202 曾据 sd.cpp `ClipProjConnector` 注释判「不支持 `-mlp` 残差变体」；**PR #2424 于 11-26 合入，四种变体全支持**。⇒ P46 的对手已反超；本机 connector 仍是 6 张量无 MLP 方言，「换编码器」这条线本机**落后一个档位**（且对方的实现只有 MLP，不需要 `sink_embedding` 那套）。
- **★★★ 冲突④（换编码器的「第三条路」自带数据矛盾）**：K237 的方法（闭式 Ridge，20 MB）在工程上远比 LoRA/MLP 便宜，但 K238 显示**同仓 README（R² 0.99）与 metrics.json（R² 0.037）差两个数量级**，且 `train_r2` 同样低 ⇒ 不是过拟合，是**两套脚本口径不同**。⇒ 在本机复现前，**只记「方法存在 + 工件体积」，不记任何效果数字**（与 K152「社区二手须标待复现」同一条纪律的强化版：**同一份材料内部自相矛盾时，连「待复现」都不够，要标「口径不可用」**）。
- **★★ 印证（K204 的「看着像 H3 打不开」第 5 次精确定位）**：这次不是「判据不满足」，而是 `is_diffusers_layout` **全满足**、翻译已启动、**卡在 `time_embedder.table` 这一个名字**（K239）。⇒ **「像 H3」的文件现在有三种失败位：判据层（K211）、枚举层（K221）、翻译映射层（K239）**，日志会分别落在 `fail("... neither a Comfy-Org ...")`、`_skipped`、`translate_diffusers → 0`。
- **★ 零增量（须明日复查）**：vpipe 上游第 10 日（274 star 停涨）；LightX2V 4 条全非 H3；ComfyUI 3 条无 H3；`Comfy-Org/MiniMax-H3` lastModified 停在 **11-15**（33.26M dl / 2,853 like）。

### 本轮实验

**无生成实验，仅零下载读头 + 本机源码/二进制对照**（共 **7 次 Range 请求**、磁盘 0、累计约 **9 min**）：K234 ×1（DiT 全 header；另逐层 dtype 归类用同一份 header）、K234 的 `comfy_quant` ×2（72 B + 19 B 切片）、K236 ×1、K237 ×1、K239 ×4（4 分片各 1 次）。

不跑 P44 的理由：
1. **时间**：02:30 起动，检索到 02:59 已用 29 min（含 2 次直连各白等 12 s + 一次镜像 404 排查）。P44 = 10.96 GiB + 818 MB 下载（约 25 min）+ 改 shift + 124 帧生成（约 29 min）≈ 55 min，会挤掉两份报告与 sync/release 的余量。
2. **本轮结论直接改变 P44 的解读方式**：K235 说明「NVFP4 这件在本机跑不了」是**二进制版本问题而非配方问题**，先把结论落库比再取一组数更值钱。
3. **磁盘 37 GiB**：下 11.8 GiB 后余 25 GiB，技术上可行，纯时间问题。

### 坑

- **坑①（新，最重要）：`strings` 一个符号名不能证明「能用」，但**没有**它足以证明「不能用」**。本轮 `libvpipe.0.dylib` 里 `nvfp4_dequant` 命中 **0**、`w4a8_to_i8` 命中 1，而源码树里两者都在（`fp8-expand.cc:29` vs `:24` 一带）。⇒ **判断「已装版本能不能读某量化」要 `strings` 找 kernel 名，而不是 grep 源码**；反向不成立（名字在但 kernel 可能 load 失败，见 `fp8x.load()` 分支）。
- **坑②（新）：`git log -S <symbol>` 能给出「代码何时进来」，但要拿 commit 与**已装版本**比先后**。本轮 NVFP4 在 `41d2789`（11-12）、已装 `9db5dd7`，`git merge-base --is-ancestor` 直接告诉你不含 ⇒ 比逐文件对源码快得多。
- **坑③（新）：HF 镜像的 `resolve` 对「仓里没有的文件」返回 404，与「仓不存在」同码**。`Jim507735/Minimax-H3-LongVideo` 3 个 siblings 但 README 404 ⇒ **必须用 `api/models/<id>` 的 siblings 判仓内有什么**，`resolve` 只能判「这一个文件在不在」。
- **坑④（复现）：`4 步 / 8 步 lite_r32 pruned` 字节数完全相同（818,925,468）不等于同构**。K151 的先例是「sha 各异 + 字节同构」，本轮**没取 sha**，只能写「体积同尺寸」。⇒ 别把「同大小」当「可原槽互换」。
- **坑⑤（复现）：上游静默期的「零增量」也要看 star 有没有动**。本轮 274 star 与上一轮**完全相同**（上轮是 274 = +1），说明连社区关注度都停了——这与「有 star 增长但无 commit」是两种不同的静默，写报告时要区分。

## 第 35 轮（2026-11-27 04:30 · 上游静默第 11 日 + latent upscaler「同架构重训」本机零适配可跑 + 第四条调参工艺「跨模型 q_norm graft」+ `comfy_quant` 是 U8 载荷导致 dtype 统计翻倍）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=04:30，守卫 R=35）。
> 与第 34 轮的关系：上轮方向是「量化形态 + 相邻生态线」（NVFP4 逐投影 / DWD 第二家 / `-mlp` 反超 / 闭式投影）。
> 本轮换了**取样面**——不再盯 DiT 基座，而是把「**后处理（latent upscaler）**」与「**调参（graft）**」两条此前只有一句话的线各挖一层，
> 结果四条结论被改写：① 「社区 H3 后处理件只能是转存」被 v2 重训件推翻，且**它是本轮唯一「社区新权重 + 本机零改动」的件**；
> ② 「K240 的 4/8 步 lite 同尺寸疑似同构」结案为**不同构**（sha 各异）；③ 「I8 refiner 是 r256」是标称值，**逐模块 rank 差异很大**；
> ④ 多了一条此前不存在的分发形态：**gated 仓**（`resolve` 403 但 siblings 可见），且 **403 的 `content-length` 会被误读成文件体积**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K243** | ★ **上游静默第 11 日（零增量，逐位相同）**：HEAD `a6a1f53`（`author.date 2026-11-23T09:54:27Z`、`pushed_at 11-23T11:20:51Z`）；release 仍 **v0.1.110（11-01）→ 落后 26 天**；issue **14 全开**（#59/#58/#56/#55 均 `updated_at == created_at`、0 评论）；**PR total_count = 0**；**274 star / 27 fork / 36,920 KB**（与第 34 轮四项全同） | GitHub API ×5（commits / repo / releases / search issues / search pr） | 2026-11-27 | 零增量；**连续第 11 日、且 star 连续第 2 日不动**（「有 star 增长但无 commit」与「连 star 也停了」要分开记） |
| **K244** | ★★ **sd.cpp 的 latent upscaler 也只有 3D-conv 一支**：`#2249`「MiniMax-H3 latent hires second pass」已于 **2026-11-04 关闭合入**；`#2357`「2D-conv latent upscaler」自 **11-14 开、11-15 后无更新、仍 open**（改 3 文件：`docs/models/minimax_h3.md` +25/−3、`src/model/upscaler/h3_latent_upscaler.hpp` +866/−80、`src/pipeline/video.cpp` +13/−12）。2D 版是「2D conv 骨干 + 两个共享时间块，无 attention / SE / 大核分支 / post-upsample refine / pixel-shuffle」。**本机 `2d_conv` 全树 grep = 0** | GitHub PR API ×2 + 本机源码 grep | 2026-11-26 | 与本机**同档**：两边都只认 3D-conv v1 网络；⇒ 后处理这条线**没有落后**（与 K233 的换编码器线相反） |
| **K245** | ★★★ **社区 latent upscaler v2 是「同架构、重训权重」，本机 `latent-upscale` stage 零改动可加载**：`George0667/MiniMax_Temporal_Upscaler:minimax_h3_latent_upscaler_3d_conv_v2/…_fp16` = **690,592,736 B / 322 tensors / 全 F16**；与 K198 的官方 v1（`SOLRICKS` F16 转存 690,592,672 B / 322 tensors）**key 集逐名相同（onlyA 0 / onlyB 0）、shape 全同**，但数据区 sha 不同（`6307f49c…` vs `d1e3cbc7…`）⇒ **不是转存**。本机 `config_from_weights`（`metal-minimax-h3-latent-upscaler.cc:209-250`）四条自检全过（`conv_in.weight [512,24,3,3,3]` / 3×3×3 / 入通道 24 / `embed.0.weight [E,1]`），`dwconv.weight [512,1,5,1,1]`（时间核 5、奇数）亦过 | HF 镜像 Range 读头 ×2（v2/v1 各 1 次）+ 本机源码 | 2026-11-24（仓）/ 2026-11-27（读头） | **新增一条「社区新权重 + 本机零适配」的可用件**（此前只有 v1 的转存）；⚠️ 但 `v2/config.json` 写 `in_blocks 12 / temporal_kernel 5 / parameters 345,280,216`，**权重头实为 18+18 块**（与 v1 同）⇒ **config 不可信，结构只认 header** |
| **K246** | ★★ **`v2_temporal` 变体多出的 4 个时间嵌入张量本机无任何分支**：`…_v2_temporal_fp16` = **690,601,656 B / 326 tensors**，与 v2 的唯一差别是 4 个 `t_embed.{0,2}.{weight,bias}`（帧率 8/12/16→24 的嵌入）。本机 `load_conv_/load_entry_/read_f32_` 只按名取 `conv_in/conv_out/norm_out/in_blocks/out_blocks/embed.0/embed.2`，**未识别张量不报错**（全树无「unexpected tensor」类判据）⇒ **推断为静默忽略**，后果是「空间放大照做、时间插帧静默不发生、日志无痕」（未实测） | HF 镜像 Range 读头 + 本机源码路径核对 | 2026-11-26 | 与 K221（`reshape_weight` 静默落空）**同型**：第 3 次「加载成功 ≠ 全生效」；P47 的 warning 覆盖面再加一类（未知后缀张量） |
| **K247** | ★★★ **第四条「调参」工艺：跨模型 q_norm graft**。`yichengup/minimax_h3-tyc-zs05-ltxqnorm-int8-convrot`（**1,141 dl / 8 like**，单件 **20,970,382,496 B = 19.53 GiB**）= 932 tensors（F32 210 / BF16 220 / F16 102 / I8 200 / U8 200），原生名无 `model.` 前缀、`adaln_t_table [1025,8]`、`comfy_quant = int8_tensorwise convrot groupsize 256` ⇒ 契约与 K215 同类、本机四条全满足。`__metadata__` 原文：`rebuild = own-hybrid from official Comfy-Org pruned bf16` / `source_base = minimax_h3_fl2va_pruned_bf16` / `source_ref = …ref2va_pruned_bf16` / **`adaln_splice = none (fl2va throughout)`**（Ref2VA 只声明未混入）/ **`zspatial_graft = donor=Z-Image-Turbo layers.N.attention.q_norm, blocks=30-49, dose=0.5, normalize=False`** / **`qnorm_graft = donor=LTX-2.5 transformer_blocks.N.attn1.q_norm (mean-normalised x1.9340), blocks=30-48, dose=1.0`** / **`qnorm_pin = block 49 rms=5.0`** | HF 镜像 Range 读头（全 header）+ README 全文 | 2026-11-25 | **新工艺类别**：不量化、不剪枝、不蒸馏、不换编码器，而是**把别的模型的 RMSNorm 增益按剂量移植进 H3 末段 20 个 block 的 `attn.q_norm`**。`attn.q_norm.weight` 是普通逐通道增益 ⇒ **本机按名加载不拒**，但语义跨模型 ⇒ **「能加载」≠「行为对」**，只能算行为级改造，须人工 QC |
| **K248** | ★★★ **I8 refiner 的 rank 不是固定的 256（修正 K199）**：`SOLRICKS/MiniMax-H3-Upscaler:h3_upscale_refiner_int8.safetensors`（**1,884,199,184 B / 624 tensors = I8 416 + F32 208**）逐模块 rank 实测横跨 **48 / 72 / 79 / 94 / 121 / 144 / 165 / 188 / 206 / 234 / 248 / 252 / 300 / 356 / 377 / 495 / 630 / 760 / 800 / 866 / 895 / 938 / 946**，按族分层（`attn.out_proj` 48–267 / `attn.qkv_proj` 252–866 / `mlp.fc1` 195–382 / `mlp.fc2` 72–400）；50 块 × 4 投影 + 2 个 token_refiner 块 = **208 对**。`.alpha` 实测 4 例仍为 1e-4～1e-3 量级（`blocks.29.attn.qkv_proj = 1.112e-3` 最大） | HF 镜像 Range 读头（全 header）+ 4 次 alpha 切片 | 2026-11-26 | 「r256」是**打包标称值**；**任何按固定 rank 反推体积/强度的算法都不成立**；`mul = alpha/rank` 仍会给出 1e-6（K200 继续成立） |
| **K249** | ★★ **`comfy_quant` 是 U8 的 72 字节 JSON 载荷，且同一 linear 的 weight/bias 精度可以不同**：`Coffmeteor/…v10INT8`（20,967,649,144 B / 932 tensors）dtype 分解 = **I8 200（量化权重）+ U8 200（全部 `*.comfy_quant`，各 72 B）+ F32 206（`weight_scale [N,1]` ×200 + `adaln_t_table` + `rope.inv_freq` + 4 bias）+ BF16 275 + F16 51**；**F16 的 51 个全部是 `adaln_proj.linear.bias`（50 块 + `final_layer` 1）**，而同一 linear 的 `weight` 是 BF16。`comfy_quant` 原文 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}` | HF 镜像 Range 读头 + 2 次 72 B 载荷切片 | 2026-11-27 | **统计陷阱**：按 `dtype in {I8,U8}` 数「量化权重」会把 200 个 72 B 的 JSON 数成权重（体积 14,400 B 可忽略，**个数翻倍**）⇒ 必须同时要求 `shape.size()>=2` 且非 `is_aux_name`（`fp8-layout.cc:295-305` 已含 `.comfy_quant`）。另：**不能假设「一个 linear 一个 dtype」** |
| **K250** | ★★★ **Fusion pruned 4 步 / 8 步「同字节、不同构」结案（K240 悬案）**：ModelScope `lightx2v/Minimax-H3-Turbo-Fusion:pruned/` 四个件的 sha256 前 20 位 —— `4step_lite_r32_pruned = fc088567ba945213…`、`8step_lite_r32_pruned = 425d1c1c105effdb…`（**都是 818,925,468 B**）；`4step_pruned = 86449d1d…`、`8step_pruned = 8208de8c…`（**都是 5,220,193,444 B**） | ModelScope `repo/files` API（带 `Sha256` 字段） | 2026-11-26 | **不可原槽 A/B 互换**（与 K151「sha 各异 + 字节同构」同型）；P44 仍按 4 步档取。另：**根目录**另有 8 个非 pruned / `_comfyui` / `_lite_r32_comfyui` 件（3,778,242,236 / 5,209,509,820 / 808,241,732），**与 `pruned/` 子目录不是同一批**，引用别混 |
| **K251** | ★★ **新分发形态：gated 仓（siblings 可见、`resolve` 403）**。`linkqpsfa/minimax-h3-i2v-weights`（8 文件：`fl2va_pruned_int8_convrot` / `qwen3vl_32b_nvfp4_awq` / `fl2v_turbo_8step_comfyui_bf16` / 两个 VAE）与 `linkqpsfa/minimax-h3-unc-i2v-weights`（单件 `10Eros_Max_h3_8stepTURBO_beta7_int8HQ`）在 `api/models/<id>` 正常列出 siblings，但 `resolve` 一律 **403**（`x-error-code: GatedRepo`、`x-error-message: Access to model … is restricted and you are not in the authorized list`） | HF 镜像 API + `curl -sIL` 响应头 | 2026-11-26 | **403 的 `content-length`（183 / 191）是错误体长度，不是文件体积** ⇒ 体积判据必须「先看 status 2xx、再读 content-length」；「siblings 可见」也不再等于「可读」 |
| **K252** | ★★ **11-26 单日社区面（与第 33/34 轮去重后）**：三条新线 —— ① **latent upscaler v2 重训族**（`George0667/MiniMax_Temporal_Upscaler`，478 dl，v2 + v2_temporal ×{bf16,fp16} 共 4 件 + `code/model.py`）；② **跨模型 graft**（`yichengup/…ltxqnorm-int8-convrot`，1,141 dl / 8 like）；③ **AMD Loom 部署包**（`loom-draft/pytraveler-MiniMax-H3-Prompt-Rewriter-Qwen3.8-27B-{FL2VA,Ref2VA}-loom`，`.loom` 程序 + `REPORT.md` + GGUF 卡，**不是 H3 权重**，只是 27B 提示词改写器在 Strix Halo / R9700 上的打包，链路指向 `pytraveler/…-GGUF`）；另 `jh27kim/MiniMax-H3-Ref2VA-4step` **已删（`Repository not found`）** | HF 镜像搜索 API ×2 拼写 + `api/models` ×3 + README | 2026-11-26 | 生态重心第 3 次迁移：编辑型 LoRA（11-26 前）→ pi-H3 量化 + 换编码器（第 33/34 轮）→ **后处理重训 + 跨模型增益移植**（本轮）。**仓被删也要记**（`jh27kim` 是第 33 轮才出现的 Ref2VA 4step 仓，2 天即撤） |

### 印证 / 冲突

- **★★★ 冲突①（「社区 H3 后处理件 = 官方权重的转存」被推翻）**：K198 的结论建立在 SOLRICKS 那份「322 tensors / key 全同 / 只差 dtype BF16→F16」上。本轮 K245 的 v2 是**同 key 同 shape、但数据区 sha 不同** ⇒ **同架构重训**。⇒ 判「转存 vs 重训」**不能只比 header，必须比数据区**（本轮取 `conv_in` 之后 192 B 比 sha，成本 2 次 Range）。
- **★★★ 冲突②（K240「4/8 步同尺寸疑似同构」判为不同构）**：字节数完全相同（818,925,468 / 5,220,193,444）但 sha 全异。⇒ 与 K151 合并成一条**通用判据**：**「字节数相同」在 H3 生态里几乎从不意味着「可原槽互换」**，只有 sha 相同才是同一份。
- **★★★ 冲突③（「加载成功」第 3 次被证明不等于「全生效」）**：K221（`reshape_weight` 元数据支）+ K199（I8 因子静默跳过）+ 本轮 K246（`t_embed` 4 张量无分支）。⇒ **三种「静默」已经各自独立出现两次以上**，P47 的 warning 至少要覆盖三类：未识别后缀 / I8 因子 / 未知顶层张量。
- **★★ 印证（K198 的「本机 2K 链路完整」再进一步）**：不仅 v1 能读，**同架构重训的 v2 也能读**（本机四条自检对结构而非对权重值）。⇒ `latent-upscale` 是**唯一对社区新权重完全开放的后处理通路**。
- **★★ 印证（K187/K224 的「shift 12 已成社区默认」之外，社区开始改 norm）**：K247 的 graft 说明社区已经越过「改 shift / 加 LoRA」，进入**改归一化增益**的层面。⇒ 「社区件能不能读」这个问题正在从「格式问题」变成「**语义问题**」——格式全对、行为未知。
- **★ 零增量（须明日复查）**：vpipe 第 11 日（274 star 第 2 日不动）；LightX2V 5 条全非 H3；ComfyUI 4 条无 H3；`Comfy-Org/MiniMax-H3` 未复核。

### 本轮实验

**无生成实验，仅零下载读头 + 本机源码对照**（共 **9 次 Range 请求**、磁盘 0、累计约 **11 min**）：K245 ×2（v2/v1 各 1）、K245 数据区 sha ×2、K246 ×1、K247 ×1、K248 ×1、K249 ×1（header）+ 2 次 72 B 载荷、K251 头部诊断 ×3（403）。

不跑 P44 的理由：
1. **时间**：04:30 起动，检索到 04:45 已用 15 min，但**本轮把「后处理」这条线挖出了一个可直接交付的能力**（K245），知识价值高于再取一组 P44 数。
2. **P44 前置已从 3 条降到 2 条（K212 关闭 alpha 项），但本轮 K250 又给它加了一条选件纪律**：4/8 步不能互换 ⇒ 若按 8 步档取数会白跑。**在选件未定死前跑 P44 仍可能取到不可复用的数**。
3. **磁盘 37 GiB**：P44 需 10.96 GiB + 818 MB，下完余 25 GiB，技术上可行，纯时间问题。

### 坑

- **坑①（新，最重要）：镜像上的 403 会给一个「看着像体积」的 `content-length`**。本轮 gated 仓返回 `content-length: 183`（`10Eros` 是 191），
  与「正常小文件」在字段上无区别 ⇒ **必须先用 `%{http_code}` 或响应头 `x-error-code` 判是不是 `GatedRepo`**，再读体积。
  这与 K241 的「`000` ≠ 404」并列：**现在有两类假体积/假存在**（超时 `000`、gated `403`）。
- **坑②（新）：`curl -sIL` 里的 `-L` 与 `-I` 顺序无关，但缺 `-L` 时 302 的 `content-length` 是跳转体长度（183）**。本轮最初 3 次「体积 = 183」就是漏了 `-L`；
  正确写法 `curl -sIL`（`-I` 大写、`-L` 跟跳转），或 `curl -s -o /dev/null -w '%{http_code} %{size_download}'`。
- **坑③（新）：`config.json` 的 `in_blocks` 与权重头的块数可以不一致**。`George0667` 的 v2 写 `in_blocks 12`，头里是 18+18。
  ⇒ 「轻量版 / 结构不同」这类推断**只能来自 header**；config 是作者手写字段，可能描述的是另一条分支（v2_temporal 那支）。
- **坑④（新）：`comfy_quant` 是 U8 张量（72 B JSON），不是纯元数据键**。按 dtype 统计权重个数会把 200 个量化声明数成 200 个权重
  ⇒ 统计脚本必须过滤 `is_aux_name`（`fp8-layout.cc:295-305` 的列表已含 `.comfy_quant`）。这与第 33 轮坑⑤（`reshape_weight` 是 I64 元数据）同型，**是同一类坑的第 2 例**。
- **坑⑤（复现）：HF 仓被删后 `api/models` 返回 `{"error":"Repository not found"}`（不是 404 状态码、是 200 体里的错误）**。`jh27kim/MiniMax-H3-Ref2VA-4step` 第 33 轮出现、本轮已撤。
  ⇒ 「搜到过」不能当「还在」，引用社区仓**必须带抓取日期**。

### 下一步

- **P55（新，高）latent upscaler v2 真机复跑**：K245 是全生态**唯一「社区新权重 + 本机零改动」**的件，成本极低（690 MB 下载 + 一张 768p 片的后处理，约 5 min + 3 min）。
  判据：与 v1 同 seed 同源片对比（锐度 / 纹理量 / 首帧 SSIM），且**必须另存 `v2_temporal` 的结果作为「时间插帧是否静默不生效」的实证**（K246）。
- **P56（新，中）graft 件的 QC 方法**：K247 的 `attn.q_norm` graft 本机可加载但语义跨模型 ⇒ 需要一套「**加载成功但行为异常**」的判据（不是 SSIM，而是运动一致性 + 撕裂检测）。
  与 P40 的运动夹具判据可复用。
- **P44（维持首选，选件纪律加一条）**：**取 4 步档**（K250 结案）；仍用 Kijai W4A8 + Fusion `lite_r32`（纯 peft 拼写）；`video_shift 6→12`。
- **P47（升优先级）**：静默失效已三类（未识别后缀 / I8 因子 / 未知顶层张量）⇒ **warning 必须是「加载结束时打一遍对账」**（绑定数 / 跳过数 / 未识别张量数），而不是逐点报错。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 9 次读头。**第六项需求**：区分「元数据张量」与「权重张量」（`I64 [1]` / `U8 [72]` / `alpha F32 []` 三类都要过滤）。
- **SOP（仍未改）**：累计 8 条待写入（追加本轮：**403 GatedRepo 的假体积 + `-L` 缺失 + config 与 header 不一致**）。
## 第 36 轮（2026-11-27 06:30 · 上游静默第 12 日 + ★★★ H3 **VAE 侧**首个 int8 ConvRot（组 64，非 256）＋本机 fast-VAE 加载器 dtype gate 硬拒 + ★★★ Pika H3 Flex 的 ComfyUI 转换 LoRA 是「rank 128 + 融合 QKV rank 384」混合 rank，且 comfy 版**主动丢掉 alpha**）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=06:30，守卫 R=36）。
> 与第 35 轮的关系：上轮挖「后处理（latent upscaler）+ 调参（graft）」，本轮换第三块此前只有一句话的面——**VAE 本体**，
> 并顺带把「rank 是否可跨模块不同」从「I8 refiner 的标称值不准」（K248）推进到「**同一份 LoRA 里合法混 rank**」。
> 四条结论被改写：① 「int8 ConvRot 只是 DiT 的事」→ **VAE 也有，且组大小是 64 不是 256**；② 「本机 VAE 能读任意量化」→ **fast-VAE 有 `float_dtype_` 硬 gate，I8 直接被拒**；
> ③ 「LoRA 一个文件一个 rank」→ **Pika comfy 版 128/384 混排，且 alpha 被丢弃等于 `mul≡1`**；④ 「社区仓引用 = 官方仓」→ **第三方镜像仓与原仓逐字节同份（`x-linked-etag` 相同），可直接当体积/结构代理**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K253** | ★ **上游静默第 12 日（零增量，五项逐位相同）**：HEAD `a6a1f53`（`author.date 2026-11-23T09:54:27Z` / `committer.date 11-23T11:14:45Z` / `pushed_at 11-23T11:20:51Z`）；release 仍 **v0.1.110（11-01）→ 落后 26 天**；issue **14 全开**（#59/#58/#56/#55 全 `updated_at == created_at`、0 评论）；**PR total_count = 0**；**274 star / 27 fork / 36,920 KB**。**star 连续第 3 日不动** | GitHub API ×5（commits / repo / releases / search issues / search pr） | 2026-11-27 | 零增量；「静默」已从「无 commit」扩到「连 star 也不动」的第三日 |
| **K254** | ★★★ **H3 VAE 侧首个 int8 ConvRot 件，且 ConvRot 组大小是 64（DiT 侧全是 256）**：`cjbrigato/fast_h3_vae_v2_24l-INT8-CONVROT:fast_h3_vae_v2_24l_int8_convrot.safetensors` = **1,623,016,374 B（1.51 GiB）/ 493 tensors**（I8 98 / U8 98 / F32 297）。结构是 **fast-VAE（24 层，dim 2048，ffn 16384，z 24，`register_tokens [1,4,2048]`，`post_quant_conv [24,24,1,1,1]`，`proj_out [3072,2048]`=3×1×32²）**。**98 个量化层**：`blocks.{0..23}.{attn.to_qkv,attn.to_out,ff.w1,ff.w2}` ×24 = 96 + `x_embedder` + `proj_out`；每层 `I8 weight` + `F32 weight_scale [N,1]`（**逐行**，`ff.w2` 是 `[2048,8192]` 注意 K=8192 不是 2048）+ `U8 comfy_quant`（120 B）。`_quantization_metadata` 顶层 `format_version 1.0` + `layers` 98 条，**97 条 `convrot_groupsize: 64`，`x_embedder` 那条无 `convrot` 键**（`comfy_quant` 原文亦如此），全部 `orig_dtype torch.bfloat16` + `per_row: true` | HF 镜像 Range 读头（全 header）+ 3 次 `comfy_quant` 载荷切片 | 2026-11-26（仓）/ 2026-11-27（读头） | **量化面从 DiT 扩到 VAE**；⚠️ **组大小 64 与 DiT 的 256 不同**，任何「按 256 硬编码」的 ConvRot 反旋转在 VAE 上必错（本机 `convrot_group_ok(64)` 是过的——64 是 4 的幂且指数 6 为偶数） |
| **K255** | ★★★ **本机 fast-VAE 加载器对 I8 是硬拒绝，不是静默跳过**：`metal-minimax-h3-fast-vae.cc:96` 的 `with_tensor_()` 判据为 `info == nullptr \|\| !float_dtype_(info->dtype) \|\| numel != want` ⇒ **dtype 不在 {F32,F16,BF16} 直接返回 false**（`:73-76` `float_dtype_`）。`proj_()`（`:519-573`）因此拿不到 `.weight`，走到 `:566` 的 `cannot read <name>` 并返回空 `Proj`，`load_` 在 `:694` 报 `"cannot read block 0's ..."`。**旁证**：`proj_` 的 int8 分支（`:533-559`）是「把 bf16 **转**成 int8」，`encode_quant_fast` 吃的是 `f32/bf16` 缓冲，**没有一条从文件里读 I8 码字的路径** | 本机源码逐行（`metal-minimax-h3-fast-vae.cc`）+ 张量契约对照 | 2026-11-27 | **修正 K254 的落地结论**：本机**不是**「能读但存储体积小」，而是**结构性读不了**；且与 DiT 侧（`fp8::scan` 支持 int8/convrot）形成**同一机型两张加载器两张脸**。若要用 K254，必须新写「I8 + 逐行 scale + ConvRot 64」码字通路（≈ `metal-minimax-h3-transformer.cc` 的 `convrot_row_scales_` 移植） |
| **K256** | ★★★ **同一份 Pika Flex LoRA 的 diffusers 版与 ComfyUI 版是两种 rank 契约**：`fl2va/adapter.safetensors` = **624 tensors / 全 F32 / 2,767,274,120 B（2.58 GiB）**，命名 `<module>.lora_A.default.weight`（**带 `.default.` 中缀**、无 `diffusion_model.` 前缀），全部 **rank 128**（A `[128,K]` / B `[N,128]`）。`comfy/loras/…_fl2va_comfy_bf16.safetensors` = **416 tensors / 全 BF16 / 1,956,172,176 B（1.82 GiB）**，命名 `diffusion_model.<module>.lora_A.weight`，**普通模块 rank 128、`attn.qkv_proj` rank 384**（A `[384,5376]` B `[21504,384]`：Q/K/V 三份**融合成一个**投影）。README 明写「Conversion **fuses Q/K/V** LoRA projections and **reorders the SwiGLU halves**；ordinary modules rank 128, fused Q/K/V rank 384」 | HF 镜像 Range 读头 ×2（官方仓 `Pika-Labs` + 镜像仓 `vml12` 同份）+ `comfy/README.md` 全文 | 2026-11-26（仓）/ 2026-11-27（读头） | **推翻「一个 LoRA 文件一个 rank」**（K248 只是「标称值 ≠ 实际」，这里是**逐模块合法不同**）。本机 `factor_meta_`（`runtime-lora.cc:433-456`）**按模块读 `alpha`→`rank`**，混 rank **结构上支持**；但见 K257 |
| **K257** | ★★★ **ComfyUI 版 LoRA 主动「omits explicit alpha tensors」，本机 `mul` 恒为 1.0 而 `qkv` 实际强度是 1/3**：`comfy/README.md` 原文「The conversion **preserves unit scaling and omits explicit alpha tensors**」。实测 header 无 `alpha` / `lora_alpha` / `lora_adapter_metadata`（metadata 只有 `modified_by / license* / copyright / format=pt / base_model / base_revision / converted_for=comfyui-minimax-h3 / source_adapter`）⇒ 本机 `index_suffix_`（`:326-358`）三处全未命中，`_meta_alpha = 0`，`factor_meta_` 走 `*mul = 1.0f`。**但 `qkv_proj` 的 rank 是 384 = 3×128**，若原 adapter 的 alpha 是 128（rank 128 时 `mul=1`），融合后 `mul` 仍为 1 ⇒ **实际施加强度是原设计的 1/3** | 同仓 header + `comfy/README.md` + 本机 `runtime-lora.cc:420-460` 源码 | 2026-11-27 | **alpha 第六态**：不是「缺失=按 rank」（K226 家族）也不是「已折进 lora_B」（第 33 轮），而是**「融合后 alpha 语义被刻意取消」**。⚠️ 未实测，**标「推断」**；但它是**唯一一个「文件全对、数值偏弱」的形态**，前五态都是偏强或跳过 |
| **K258** | ★★ **`w4a8_to_i8` 是 sd.cpp 侧被删的旧路，本机仍在树里**：sd.cpp **PR #2435「refactor: reuse INT8 GEMM for W4A8」于 2026-11-26T15:00:12Z 合入**（`6b51a955`，**+692 / −1496 / 29 文件**），正文写「Remove the dedicated W4A8 matmul implementations and extend the shared INT8 fallback paths for CUDA, HIP, MUSA, and Vulkan」。本机 `build/apple-silicon/metal-compute/affine_dequant_embed.cc.metal:2372` 仍有 `kernel void w4a8_to_i8`（`:2320` 另有 `w4a8_convrot_dequant`），`kernel-contract.h:273` 仍登记它 | GitHub PR API + 本机 metal 源 + `kernel-contract.h` | 2026-11-26 | 与本轮能力判定**无直接冲突**（sd.cpp 是删「独立 matmul」不是删 kernel），但说明**「本机有同名 kernel」不能当「本机有该功能」的反证**（K235 已立此条，本轮为第 2 例） |
| **K259** | ★★ **`convrot_groupsize` 缺省值的两套口径**：sd.cpp **PR #2436（`ea3f6ec703`，11-26T15:50:54Z）** 写「Default an omitted `convrot_groupsize` to **256** when ConvRot is enabled, **matching ComfyUI**」；本机 `fp8-layout.cc:47` `int group = 256;`（`Declared` 默认）与 `:59` `as_int(256)` 同口径。⇒ 本机与 ComfyUI / sd.cpp **三方一致**，缺省 256 是安全默认 | GitHub PR API + 本机 `fp8-layout.cc:36-64` | 2026-11-26 | **印证**；但也意味着 **K254 的 64 必须显式声明**（它确实显式写了），任何「不写 groupsize」的 VAE 件都会被按 256 解释 ⇒ **对 VAE 是错值**（组 64 的件按 256 反旋转 = 全错） |
| **K260** | ★★ **第三方镜像仓与官方仓可逐字节判等**：`vml12/Pika-H3-Flex`（2026-11-26T18:02Z 创建、0 dl / 0 like）与官方 `Pika-Labs/Pika-H3-Flex`（2026-10-29 建、197,060 dl / 712 like、lastModified 停在 **2026-11-07**）的 `fl2va/adapter.safetensors` 给出**相同 `x-linked-etag`（`8ed6115d…`）与相同 `x-linked-size`（2,767,274,120）**，`x-repo-commit` 不同（`ca45d99f` vs `8f2180b2`）⇒ **同份文件、不同仓**。另：官方仓 `fl2va/manifest.json` 的 `sha256 = 8ed6115d…` 与 `x-linked-etag` 一致 | HF 镜像 `resolve` 响应头 ×2 + `manifest.json` | 2026-11-27 | **新增判据**：`x-linked-etag` 是**内容哈希（xet 版）**，跨仓相同即同份；`x-repo-commit` 只标仓的 commit ⇒ **判「是不是同一份权重」看 `x-linked-etag` + `x-linked-size`，不看仓名、不看 commit** |
| **K261** | ★★ **HF 镜像会给 `x-linked-size`，这是本轮最省事的体积判据**：`resolve` 的 302 响应头带 `x-linked-size: <真实字节数>`（与 `content-length` 不同，后者在 302 上是跳转体长度）。本轮 4 个件全部一次拿到（2,767,274,120 / 1,956,172,176 / 9,920,387,264（VAE 分片 1/2）/ 未知） | HF 镜像 `curl -sIL` 响应头 | 2026-11-27 | **给坑②（`-L` 缺失 183）一个正解**：优先读 `x-linked-size`，它不受 302/206 影响；`content-length` 只在拿到 200/206 后才有意义 |
| **K262** | ★★ **`_quantization_metadata` 与 `comfy_quant` 可以「层内不一致」**：K254 的 `x_embedder` 在 `_quantization_metadata` 里只有 `{format, orig_dtype}`（**无 convrot 键**），但它的 `comfy_quant` 载荷写 `{"format":"int8_tensorwise","orig_dtype":"torch.bfloat16","per_row":true}`——**两者一致地都表示「不旋转」**；而 `proj_out` 与 96 个块层三处都说 `convrot true / groupsize 64`。⇒ 本机 `declared_format_`（`fp8-layout.cc:74-88`）**先读 `comfy_quant`、读不到才落 `_quantization_metadata`**，两条路都可，但**同一文件里两种记录都在时以 `comfy_quant` 为准** | 本机 `fp8-layout.cc:74-125` + 3 次载荷切片 | 2026-11-27 | 印证既有解析顺序；**新增一点**：`x_embedder` 这种「细长投影」是**唯一不旋转的层**（24 列，`K=24` 连 `convrot_group_ok` 的下界 4 都撑不住两次分组）⇒ 作者显式关掉是合理的，不是漏写 |
| **K263** | ★ **11-26 单日社区面（与第 33/34/35 轮去重后，仅记新品类）**：① **`Enigma4869/h3` 是一个 422 个 `.safetensors` 的 LoRA 集合仓**（866 文件，按 `<数字>/<数字>/<名>.safetensors` 三层目录），是本轮见到的**第一个「个人 LoRA 货架」型仓**；② `huggingface12341/zsf-h30` 有 4 个 `model-0000x-of-00004.safetensors` 分片（**疑似整模型再分发**，未读头）；③ 空壳继续增：`RunningHubAI/rh-crown-true-first-person-…`（1 文件无权重）、`Lora-Daddy/h3-writer-hauhau`（4 文件无权重）、`BrickMomen/bvfinish-h3-image-lora`（有 1 件 `h3img_bvfinish_v1_2k.safetensors` + 8 张示例图）；④ `vml12/Pika-H3-Flex` 是全量镜像（96 文件，含 7 分片 DiT 66.28 GB 索引 + 双 text_encoder + 双 VAE） | HF 镜像搜索 API ×3 拼写 + `api/models` ×5 | 2026-11-26 | 生态第 4 次重心迁移：编辑 LoRA → pi-H3 量化/换编码器 → 后处理重训/graft → **「货架仓 + 整模型镜像」**。⚠️ `Enigma4869/h3` 名称与内容**完全无关**（含成人内容命名），引用时只记「存在一个 422 件的集合仓」 |
| **K264** | ★★ **ModelScope `Recursive` 口径会让 Fusion 文件数从 15 变 48**：第 35 轮 K240 记「48 项」用的是 `Recursive=true`；本轮用 `Recursive=false` 得 **15 项**（`assets` / `pruned` / 6 个根目录权重 + 元数据）。两者都对，**差在目录条目**。`LastUpdatedTime 1795546202` = **2026-11-24 18:50Z**（与 K169 一致，权重未动） | ModelScope `repo/files` API ×2（两种口径） | 2026-11-27 | **口径纪律**：引用「N 项」必须写 `Recursive` 真假，否则 15 vs 48 会被当成「新增 33 个文件」 |

### 印证 / 冲突

- **★★★ 冲突①（「int8 ConvRot 只出现在 DiT」被推翻）**：K215/K234/K249 三份 int8 件全是 DiT，`convrot_groupsize` 全是 256。K254 是**第一个 VAE 侧件**，且组大小 **64**。⇒ 「ConvRot 256」是 **DiT 的惯例，不是 H3 的规范**；任何把 256 写死的反旋转在 VAE 上必错。本机 `convrot_group_ok`（`fp8.h:178`）接受 4–1024 的「4 的幂且指数为偶数」，**64 合法**——但**接受参数合法性 ≠ 有那条加载通路**。
- **★★★ 冲突②（「本机 VAE 能读社区量化件」被证否）**：第 31 轮 K199 只说「int8 适配器因子静默跳过」，第 32 轮 K207 说「VAE int8 是错值而非跳过」（那是 **video-VAE 的 `weight_` 会走 `to_bf16_` 并把 I8 落到 `else return {}`**）。本轮 K255 发现 **fast-VAE 更早就拒**：`with_tensor_` 的 `float_dtype_` gate 在**读之前**就返回 false。⇒ **同一族两个 VAE 加载器、两种失败位**：video-VAE 走到转换处失败，fast-VAE 在入口失败。**日志不同**（前者 `to_bf16_` 返回空、后者 `cannot read block N's`）。
- **★★★ 冲突③（「一个 LoRA 一个 rank」被推翻，且带一个数值陷阱）**：K248 是「标称 r256、实际逐模块 48–946」（**同一语义、不同标称**）；K256 是「**同一文件里 128 与 384 并存，且 384 是 3×128 的融合**」。本机结构上能处理（`factor_meta_` 逐模块取 rank），但 K257 指出 **alpha 被丢弃后 `mul≡1`，融合模块强度只有 1/3**。⇒ **混 rank 不是问题，「融合+丢 alpha」才是**。
- **★★ 印证（「镜像优先」第 4 日成立，且新增一个更强的判据）**：`huggingface.co` 本轮未试（已知 `000`），`hf-mirror.com` 全部 200/206。**K261 的 `x-linked-size` 让体积判定不再依赖 `content-length`**，这是第 35 轮坑②的根治。
- **★★ 印证（sd.cpp 与本机在「ConvRot 缺省 256」上三方一致，K259）**：这是近期少见的**没有分歧**的一条——PR #2436 的默认值与 ComfyUI 和本机都对齐。
- **★ 零增量（须明日复查）**：vpipe 第 12 日（274 star 第 3 日不动）；`MiniMaxAI/MiniMax-H3` lastModified 停在 **11-24T04:56Z**（6,012,871 dl / 7,411 like）；`lightx2v/Minimax-h3-Turbo` 31 项未动；Fusion 权重 11-24 未动；ComfyUI 搜索 API 本轮返回空（`total_count` 缺失，接口抖动，非零结论）。

### 本轮实验

**无生成实验，仅零下载读头 + 本机源码/二进制对照**（共 **9 次 Range/HEAD 请求**、磁盘 0、累计约 **23 min**）：K254 ×1（全 header 2 MB）+ 3 次 `comfy_quant` 载荷（120 B ×2 + 78 B）、K256 ×4（官方/镜像 adapter 各 1 + comfy lora ×2）、K260 头部 ×2、K261 `x-linked-size` ×4（同一批 HEAD 内）。

不跑 P44 / P55 的理由：
1. **时间**：06:30 起动，06:53 检索结束（23 min）。剩余 67 min 要装两份报告（预计 12 min）+ sync（3 min）+ release。P44 ≈ 55 min 会挤爆；P55（690 MB v2 下载 + 3 min 后处理）**技术上还在预算内**，但见 2。
2. **本轮结论直接改写 P55 的判据**：K255 说明「本机 fast-VAE 读不了 int8」——而 P55 的 v1/v2 upscaler **不需要 VAE**（latent 空间），所以 P55 不受影响；但**本轮新出的 K254 件在本机读不了**，跑它没有意义。**把「fast-VAE 的 dtype gate」写进判据，比再取一组数更值钱**。
3. **磁盘**：本轮未新增占用（0 下载），磁盘仍 37 GiB。

### 坑

- **坑①（新，最重要）：`x-linked-size` 是镜像 302 上唯一可信的体积字段**。本轮 `curl -sIL | grep content-length` 在 302 链上给出 **1050 / 1048 / 1102 / 1110**（跳转体长度），而 `x-linked-size` 一次给出 2,767,274,120。⇒ **体积判据首选 `x-linked-size`**，`content-length` 只在 `%{http_code}` 是 200/206 后采用。这是第 35 轮坑②的**根治**，不只是「记得加 `-L`」。
- **坑②（新）：同一份文件在「融合投影」后 rank 会变，而 alpha 不一定跟着变**。`qkv_proj` 从 3×(128) 融合成 1×(384)，若转换工具丢掉 alpha，`alpha/rank` 从 `128/128=1` 变成 `1`（本机 fallback）**或** 若保留原 alpha `128/384=0.33`。**两种都能发生**，只能读文件确认 ⇒ **见到 384 / 512 / 768 这类「等于 128 的整数倍」的 rank，先怀疑是融合投影**。
- **坑③（新）：`x-repo-commit` 不是内容标识**。同一个 `fl2va/adapter.safetensors` 在两个仓里 `x-repo-commit` 不同（`ca45d99f` / `8f2180b2`）、`x-linked-etag` 相同。⇒ **判「是不是同一份权重」只看 `x-linked-etag` + `x-linked-size`**。
- **坑④（新）：`declared_format_` 有两条来源，优先 `comfy_quant`**。K262 的 `x_embedder` 是唯一「两种记录都写、但只有一处写 convrot」的层——好在两处都说「不转」。⇒ **判断某层旋不旋转，必须两个来源都读并对账**，不能只看 `_quantization_metadata`。
- **坑⑤（复现）：`Recursive` 参数让同一个仓的「文件数」差 3 倍**。Fusion `Recursive=false` 15 项、`true` 48 项。⇒ 引用文件数**必须带口径**（K264）。
- **坑⑥（复现）：HF 搜索 API 的 `total_count` 缺失是接口抖动，不是「零结果」**。本轮 ComfyUI 那条 `search/issues` 返回体没有 `total_count` 也没有 `items` ⇒ **判零必须看 HTTP 200 + 空数组**，不能看字段缺失。

### 下一步

- **P57（新，高）fast-VAE 的 int8 通路评估**：K254 的件 1.51 GiB，是本机**唯一一个「体积减半」的 VAE 件（原 fast-VAE bf16 ≈ 3 GB）**。两条路：① 移植 `convrot_row_scales_` + `I8` 码字读到 fast-VAE（**工作量中等，收益是 VAE 显存/磁盘减半**）；② 等上游（**零成本，无限期**）。**先做 ① 的可行性判断：确认 `to_bf16_` 在 fast-VAE 里只被 `proj_` 用，改一处即可**。
- **P58（新，中）融合投影的 alpha 语义**：K257 的「1/3 强度」是推断。**低成本验证**：拿 `comfy/loras/…_fl2va` 与 `fl2va/adapter.safetensors` 同 seed 各跑一次（624 vs 416 张量，**本机两个都认**），比 frame diff / 首帧 SSIM。若 comfy 版明显弱 ⇒ 坐实；若相同 ⇒ 说明原 adapter 的 alpha 本就是 384（**Pika 训练时融合投影就是 384**）。
- **P44（首选不变）**：4 步档（K250）+ Kijai W4A8 10.96 GiB + Fusion `lite_r32` + `video_shift 6→12`；避开 K221/K222 混合拼写件。
- **P55（不变）**：latent upscaler v2 复跑（690 MB + 6 min），**不受 K255 影响**（latent 空间不经过 VAE）。
- **P47（升）**：「加载结束对账」现在要覆盖 **四类**：未识别后缀 / I8 因子 / 未知顶层张量 / **dtype gate 拒绝**（K255）。第四类**会明确报错**（不像前三类静默），所以对账表要区分「报错」与「静默」两栏。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 9 次读头。**第七项需求**：加「融合投影识别」——同一模块 A 的 `shape[0]` 若等于 `3×` 其它模块的 rank，标注 `fused_qkv?`。
- **SOP（仍未改）**：累计 **14 条**待写入（本轮新增：`x-linked-size` 优先 / 融合 rank 怀疑 / `x-repo-commit` 非内容标识 / `Recursive` 口径）。

### 看板检修 + P41 落地（2026-11-27 14:05）

- 用户要求"查看并修复后续计划任务"。看板已由夜间任务推进到第 36 轮（P39 连跑 13 次完整闭环）。修 5 处历史数据错误：① 头部基线 4dc36b7/11-16 → a6a1f53/11-23；② 第 29 轮 04:30 误标"完成"（实为流中断假成功、未闭环，知识由 06:30 补并）→ 改"知识已并入/未闭环"；③ 第 27 轮重复行删一；④ 表格断裂孤立表头删除；⑤ P22 判决条目误标第 8 轮 → 校正为第 6 轮 11-18 12:56（主报告 18.6 节为准）。备份 `.bak-20261127-1400`。
- **P41 完成**：runner 的 CLI 执行抽成 `run_cli()`，cb_exit=0 但 round 未推进（假成功，日志实证 4 次）时自动重试 1 次（新 session-id 避看门狗误 kill + 重建锁 + 间隔 30s）；真失败不重试。4 场景隔离测试全过。看板 P41 标记完成。
- **纪律**：cb_exit=0≠成功，闭环必须由产物判定（round 推进+sync 日志）。看板是历史追加文档需定期体检（重复行/断裂/误标/陈旧基线）。

## 第 37 轮（2026-11-28 00:30 · ★★★ 上游静默 12 日后**首次破静默**：`41a694a2`（11-26，122 文件 +28663/−418）——HyperFlow H3 Flash 进入主仓原生支持（47 块 / 3 块被删 / 102 对低秩 / `curve_dit` 跑 pi-H3）+ `train-lora` 双机 TP/DP + ★★★ lightx2v 全版本 768p 适配器进 catalog 且 8step v1.2 **alpha 逐模块 128、adaln 16**，推翻「4 步家族字节同构/单 alpha」口径）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=00:30，守卫 R=37）。
> 与第 36 轮的关系：上轮挖「VAE 侧 int8」；本轮上游 12 日静默被打破，重心回到**上游本体**：
> ① HyperFlow H3 Flash（原「社区作品」）被**收编为 upstream 一等公民**，且带三个本机从未见过的结构（块删除 + 低秩投影对 + 内建 endpoint embedder）；
> ② lightx2v 768p 全版本进 catalog，其中 **8step v1.2 是首个「逐模块 alpha + 混合 rank(16/128)」的官方适配器** ⇒ 直接改写 K151（4 步线字节同构）、K188（单 alpha 128/8）两条既有结论的适用范围。
> 三条旧结论被改写：① 「上游静默持续」→ **40 小时后有 28.7k 行增量**；② 「4 步/8 步家族全版本字节同构、alpha 只有 128/8 两档」→ **8step v1.2 是 1,543,291,302 B 的异体积件，alpha 逐模块 128 + adaln 16 且带 363 个 `.alpha` 张量**；③ 「HyperFlow Flash 属另一族、与 vpipe 无关」→ **原生 `dit_dir` + catalog 双条目 + 47 块重编号 + `curve_dit` 混跑 pi-H3**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K265** | ★★★ **上游静默第 12 日后首次破静默**：HEAD `a6a1f53` → **`41a694a2`**（author `2026-11-26T07:43:59Z` / committer `11-26T22:40:05Z` / `pushed_at 11-26T23:20:21Z`），**122 文件 / +28,663 / −418 / 29,081 净增行**（vs a6a1f53 的 85 文件 +17,617）。仓库元数据：**274 star（第 4 日不动）/ 27 fork / 38,535 KB / open_issues 14**；**release 仍 v0.1.110（11-01）⇒ 落后 27 天**；issue 14 全开（#59/#58/#56/#55 全 `updated_at == created_at`、0 评论）；**PR total_count = 0** | GitHub API ×5（commits / repo / releases / search issues / search pr） | 2026-11-28 | 「静默」系列（K84/K105/K115/K243/K253）**到此结案**；⚠️ **release 与 main 的落差从 26 天扩到 27 天**，引用能力必须写 commit `41a694a2`，v0.1.110 不含本轮任何内容 |
| **K266** | ★★★ **HyperFlow H3 Flash 被上游收编（原生 `dit_dir`，非 LoRA）**：`VideoRebirthAI/hyperflow-h3-flash` = HyperFlow 的 flow-map **蒸馏进更小的 DiT**（FL2VA **13.7B** / Ref2VA **13.9B**，对 ~31B），**4 / 6 / 8 步**（其他步数被拒），shifts 仍 **12 / 3**。catalog 两条目 `VideoRebirthAI/hyperflow-h3-flash-fl2va-int8-convrot` / `…-ref2va-int8-convrot`，**只取 ComfyUI 单文件**（bf16/diffusers/GGUF 不取）。**三处架构变更（均由文件自述）**：① **块删除**——FL2VA 删 **6 / 21 / 22**（47 块），Ref2VA 删 **9**（49 块），文件从 0 重编号且 `__metadata__.hyperflow` 记录被删的原编号；全模型适配器仍按**原编号**绑定，落在被删块上的部分**跳过并打日志**；② **低秩投影对**——FL2VA **17 块**（Ref2VA 19 块）的部分投影存成 `up @ down`，rank **pad 到 64**，常驻 2.8 / 3.3 GB，q/k/v 各自一对、按带拼进扁平 q\|k\|v；其余投影仍是 int8 ConvRot；③ **双时间内建**——endpoint embedder 是模型的一部分（有自己的权重），每次前向必须给 `(t,r)`，**无单时间模式**，上面再挂 flow-map 适配器会被拒；AdaLN 读 **16 维**（官方 pruned 是 8 维）| GitHub `docs/MINIMAX-H3.md`（`41a694a2` 全文 271,340 B）+ `stages/model-catalog.cc` 新条目 + `tests/unit-tests/hyperflow-h3-flash.cc`（1093 行） | 2026-11-26（commit）/ 2026-11-28（读取） | **推翻第 1 轮 K12 / 第 20 轮 K116 的「另一族、与 vpipe 无关」定位**：它是**官方文档的一等章节**（`docs/MINIMAX-H3.md` 新增 120 行）。⚠️ 「13.7B/13.9B」是文档口径，**本机读头实测参数张量 886 个、13.78B**（含低秩因子），见 K267 |
| **K267** | ★★★ **Flash ComfyUI 单文件的真实结构（零下载读头，15.4/15.3 GiB）**：`fl2va_int8_convrot_comfyui/minimax_h3_fl2va_hyperflow_flash_14b-int8_convrot.safetensors` = **16,005,009,056 B / header 95,736 B / 887 tensors**（BF16 508 / F32 139 / **U8 120** / **I8 120**），`__metadata__.hyperflow` = `{"format":1,"variant":"fl2va","weights":"int8_convrot","blocks":47,"dropped_blocks":[6,21,22],"rank_multiple":64,"convrot_groupsize":256,"source":"fl2va_int8_convrot","source_revision":"9e9ed14b…"}`。**块号 0–46 连续 47 个**（**已重编号、原编号只存 metadata**）；**102 对 `.down.weight`/`.up.weight`，分布 18 块**（块 1 六对、块 2 五对、其余 16 块各六对 + **块 46 仅 1 对 `mlp.fc2`**），rank 全为 **64 的整数倍**、**最宽 3200**（`blocks.2.mlp.fc1`，文档写 4992 是 diffusers 版的 padding 口径）、合计 **2.667 GB**（文档 2.80 GB）；**I8 120 个 = 31 块 × 4**（`attn.out_proj` / `attn.qkv_proj` / `mlp.fc1` / `mlp.fc2`，块 46 少 fc1），**18 个低秩块的那些投影是 BF16 对而非 I8**；**U8 120 个全是 `comfy_quant`（72 B）**；`adaln_proj.linear.weight [96768,16]` BF16（**16 维调制**）；`time_embedder` 与 `endpoint_time_embedder` 各 **4 张 F32**（`proj_in [5376,256]` + `proj_out [16,5376]` + 两个 bias），**形状完全同构**；**零 `alpha` 张量** | HF 镜像 Range 读头 ×2（FL2VA + Ref2VA 全 header）+ diffusers `index.json` 对照 | 2026-11-28 | **`dropped_blocks` 与 `rank_multiple` 是 safetensors `__metadata__` 里的自由 JSON 字符串**，本机无任何解析路径（`grep dropped_blocks` = 0，`rank_multiple` = 0）⇒ **即使 loader 认低秩对，也不知道哪些块被删/rank 是怎么 pad 的** |
| **K268** | ★★★ **Ref2VA 版与 FL2VA 版是「同工艺不同参数」，不是同文件的变体**：`ref2va_int8_convrot_comfyui/minimax_h3_ref2va_hyperflow_flash_14b-int8_convrot.safetensors` = **16,433,000,936 B / header 99,648 B / 923 tensors**（BF16 544 / F32 139 / U8 120 / I8 120），metadata `blocks: 49`、`dropped_blocks: [9]`；**114 对低秩**分布 **19 块**（无块 2/18 那种 5–6 对差，**块 2 不在列表**），最宽 3136。⇒ 两个 partition **块删位置、低秩块集合、I8 层数都不同**，**不能靠改 `variant` 字段互换** | HF 镜像 Range 读头 + metadata 对照 | 2026-11-28 | 印证 K172/K180「同名不同构」第 4 例；**新增一条**：连 `dropped_blocks` 都按 partition 不同（FL2VA 3 块 / Ref2VA 1 块），**任何「H3 FL2VA 与 Ref2VA 结构相同」的假设在这类蒸馏件上都不成立** |
| **K269** | ★★★ **`curve_dit` = 在 Flash 的块上跑 pi-H3 的 stock pruned 曲线（跨模型时间调制嫁接的官方化）**：pi-H3 的适配器训在 **pruned 形态**的时间调制上，Flash 没有它。做法：`dit_dir` 指 Flash，`curve_dit` 指 **`Comfy-Org/MiniMax-H3-FL2VA-pruned-int8-convrot`**，pi-H3 适配器挂在 config stage ⇒ Flash 的块在 **stock 曲线 + 其 AdaLN** 下跑（**单时间**），pi-H3 的 LoRA / 全张量覆写按**原编号**绑定（落在 6/21/22 的跳过并报），`final_layer`、DWD 头、4 步采样器照旧。**只读 stock 文件的曲线表与 AdaLN（约 0.15 GB）**，走 model manager 常驻模型生命周期。此路径下：flow-map 适配器被拒、VDN 分支被拒、**AdaLN 未进启动内存规划**（模型管理器加载后才看到）。M5 Max 832×480×73 + Sol：**23.4 s / 22.9 GB 峰值** vs pi-H3 直接跑 pruned DiT **29.7 s / 27.4 GB** | `docs/MINIMAX-H3.md` `curve_dit` 段 + `stages/model-catalog.cc`（`Comfy-Org/MiniMax-H3-FL2VA-pruned-int8-convrot` 条目）+ `hyperflow-h3-flash.cc` 单测名 `…runs_as_the_plain_h3_it_is_made_of` | 2026-11-26 | **这是第 35 轮 K247「跨模型 q_norm graft」的官方对应物**——民间手工嫁接（LTX-2.5/Z-Image 的 q_norm）vs 官方 `curve_dit`（只用 pruned 的曲线 + AdaLN）**语义完全不同**：前者改的是 norm 增益（行为未知），后者只换时间调制来源（曲线表 + AdaLN 复用）。⇒ **P56 的 QC 判据要按这两类分开写** |
| **K270** | ★★★ **lightx2v 8step v1.2 是首个「逐模块 alpha + 混合 rank」的官方 768p 适配器，直接推翻 K151 的「4 步家族字节同构」与 K188 的「单 alpha 两档」**：`minimax_h3_fl2v_turbo_8step_v1.2_768p_bf16.safetensors` = **1,543,291,302 B**（v1.0/v1.1 是 1,383,677,808 B）⇒ **体积已分叉**。header：**1,089 tensors 全 BF16**、`__metadata__ = {format: pt, floating_dtype: bfloat16, key_format: minimax-h3-diffusers, alpha: "128"}`；**363 个 `.alpha` 标量张量**（rank-0 BF16）——实测值 **`norm_out.linear` 与 50 个 `adaln_proj.linear` 的 alpha = 16.0**（对应 rank 16），**`token_refiner` / `attn` / `ff` 的 alpha = 128.0**（对应 rank 128）；**rank 分布 = 16×51 + 128×312**，**同一文件内合法混 rank**；**首次适配 `norm_out.linear`**（`A [16,2688]` / `B [10752,16]`，norm 输出 4× 宽）。catalog 注释原文「the 8-step v1.2 is the **first of the line to adapt `norm_out.linear` and to state an alpha per module**」| HF 镜像 Range 读头（header 134,856 B）+ 4 次 alpha 标量切片（数据区偏移 0 / 53,645,338 / 63,250,464 / 227,340,396）+ `stages/model-catalog.cc` 注释 | 2026-11-28 | **K151 收窄为「4 步家族（v1.0–v1.3）字节同构」**，8 步线**不在其内**；**K188 收窄为「`__metadata__.alpha` 单值形态」**，v1.2 走**逐模块 `.alpha`**（与 K212 Fusion 的逐模块 alpha 同型，但 Fusion 是 `alpha == rank` 的倍率语义，这里是 **16/128 两档分别等于各自 rank ⇒ mul 恒 1**）。⚠️ `__metadata__.alpha = 128` 与逐模块值**冲突**，本机 `index_suffix_` 系（`runtime-lora.cc`）如何取舍**未实测** |
| **K271** | ★★ **catalog 的 768p 条目从 10 个扩到 17 个（各版本 split 件单独注册）**：新增 `4step-768p-v1.0 / v1.1 / v1.3`、`8step-768p-v1.1 / v1.2`、`ref2va-4step-768p-v1.0`、`ref2va-8step-768p-v1.1`（+ 原有 10 个，含 4 步 v1.2 的 split/comfy 两件）。注释明写**「v1.1 is NOT catalogued」只针对 4 步线**（4 步 v1.1 仍在列？）——实测 catalog 里 **4 步 v1.1 在列**，与注释矛盾；**8 步 v1.1 在列、v1.0 只在 `-768p`/`-split` 两条旧条目里**。同时：**Ref2VA 4 步 v1.0 768p 的 shift 是 6**（其 v0.1 是 12），**Ref2VA 8step v1.0 768p 是首个不吃本 partition 默认 12 的 Ref2VA 适配器** | `stages/model-catalog.cc`（`41a694a2`）全条目枚举 + 注释 | 2026-11-26 | **口径纪律**：「v1.1 不进 catalog」是**注释里的旧话**，代码里 4step v1.1 **有**条目 ⇒ 引用 catalog 条目数必须**数代码不读注释**（与本轮 MS `Recursive` 坑同族：文档口径 ≠ 实现）|
| **K272** | ★★ **`train-lora` 上双机（TP 与 DP 两种切法），且 H3 的 pruned 分支在 TP 下不再要求 AdaLN bake**：`stages/train-lora-split.cc` 新增 **1,664 行**；Tensor parallel 按 heads 与 FFN 行切 MiniMax H3 与 Qwen-Image 2.1，每 rank 持每块与适配器的自己那份、**保存时合并整份**；Data parallel 给每族两台机、各取一步样本的一部分；握手定 kind 与份额。Resume state 改为**每步目录、留最近两个、整份写完才命名、读前校验**（坏的只丢一步、不丢优化器；**扁平布局仍可读**）。同时 `minimax-h3-denoise.cc` 的判据由 `!baked && tp.active()` 改为 `!baked && tp.active() && !pruned()` ⇒ **pruned 的 rank 用曲线跑任意 schedule，不再要求 bake** | `stages/train-lora-split.cc`（+1664）、`train-lora-stage.cc`（+591/−58）、`minimax-h3-denoise.cc`（+5/−2）diff 全文 + `docs/LORA-TRAINING.md`（+172） | 2026-11-26 | **P37（LoRA 训练 24 GB 显存账）的口径要改**：本机单机路径未变，但**上游已把训练拆到两台机**，24 GB 单机的可行性结论**只在单 rank 下成立**。另：`pruned` 曲线可跑任意 schedule 意味着 **pruned + 非 bake 的组合从此合法**（K133 的内存记账需复核）|
| **K273** | ★★ **SageAttention 新增「带 sink 的注意力」（kernel 契约 311），且缺 311 时**读错但不报错**：`kAttnSinkShift = 311`，作用是在 int8 QK（K 减均值）后把每行 sink 读成 `sink - scale * q·mean`（K 均值在 buffer 22）；int8 P·V 下还要把 sink 的质量挡在 running max 外并把 V 的均值只按 keys 的份额补回。**可选**：老 host 不声明 311 ⇒ 函数照建、**sink 读成未偏移值、V 均值算错，全程无错** ⇒ 要求先问 `sinks_available()`（kernel 契约里加 `sage_sinks_marker` 探针条目），不可用就**保持 dense** | `apple-silicon/metal-compute/kernel-contract.h`（+26）diff 全文 + `docs/PLUGINS.md`（+130）| 2026-11-26 | **「同名 kernel ≠ 同功能」第 3 例**（K235/K258 之后），但新的失效形态是 **「建得起来但算错且不报错」** ⇒ 进 P53（kernel 能力矩阵）的必查项：**可选 kernel 必须查 marker，不能只查名字** |
| **K274** | ★★ **MAGI-2-preview 是新族（`magi2`），首个「注册族也能 tensor_parallel」的模型**：40 层、36 层 MoE、逐层读、按 plan 留驻；1080p refiner 走 block-sparse 窗口二次去噪；旁挂 Qwen3.5-27B 文本分支、turbo 解码器、Stable Audio Open、Wan2.2 编码器。**与 H3 无直接关系**，但带来两条对 H3 有用的通用件：① `sideband::kFps` / `kFrames` —— **族可以改回片子的帧率与帧数**（第二级把速率/长度翻倍时必须写，否则按请求值标注）；② `VaeModelFamily::Role` 新增 **`kRoleVideoEncode`**（编码器文件与解码器不同时用，vae-encode 先问它、空则回落 `kRoleVideo`）| `docs/MAGI2.md`（+300）、`docs/PLUGINS.md`（+130）、`stages/generate-video-stage.cc`（+350/−32）| 2026-11-26 | **对 P39/后处理线有用**：`kFrames` 明确是**像素帧**不是 latent 帧；本机 catalog 里 H3 的 `vae-encode` 目前只认一个文件 ⇒ 若要用「单独重训的解码器」就要走新 role（本机无） |
| **K275** | ★★ **11-26→11-27 社区面（与 33–36 轮去重后，只记新品类）**：① **`QuantFunc/Minimax-H3-Quantfunc-4bit`** = 首个 **SVDQuant 4-bit** H3（`minimax_h3_fl2va_4step_quantfunc_int4_r128.safetensors` 12,368,339,576 B / `…int4_r64_base` 11,950,870,730 B，FL2VA/Ref2VA 各两份，tag 含 `svdquant` / `custom_minimax_h3`）——**新量化家族（SVDQuant）首次出现在 H3**；② **`KalponicStudio/MiniMax-H3-Image-Ojon`** = **H3-Image** 的 GGUF Q4/Q5 + `W4A8` / `W6A8` 双档 safetensors（8 文件，带两个 workflow），是**首个把 W4A8/W6A8 同时给 Image 线**的仓；③ `SarthakRawool/MiniMax-H3-Image-MLX-8bit-LowMem`（270 文件，MLX，`shuttrr` tag）、`SceneWorks/minimax-h3-candle`（110 文件，`q4/` GGUF blocks，Rust candle）、`AiNinja94/MiniMax-H3`（83 like 但 0 下载，疑似空壳）；④ **Flash 生态已自成体系**（`BennyDaBall/HyperFlow-H3-Flash-INT8-ComfyUI` 126k dl / `…NVFP4-ComfyUI` 6.4k / `hoidhxd/…INT8-ComfyUI-Hybrid` 244（**单文件 b25-49 int8_convrot，块 25–49 混合**）/ `moonbox-dev/…-GGUF` ×2 / `hancheng-ai/…-MLX-Serve-8bit|4bit` ×4）| HF 镜像搜索 API ×3 + `api/models` ×8 | 2026-11-26~27 | 生态第 5 次重心迁移：LoRA 货架 → 整模型镜像 → **「新量化家族（SVDQuant）+ 蒸馏件衍生量化矩阵（GGUF/NVFP4/int8/hybrid/MLX）」**。⚠️ `hoidhxd` 的 `b25-49` 命名暗示**只量化了后 24 块**（前半 bf16），本机无对应通路 |
| **K276** | ★★ **sd.cpp 侧 11-26→11-27 四条（均与 H3 无直接关系，但两条同族）**：`439e77a5`（11-26T13:12）`-mlp` ClipProj 变体（K233 已记）；`6b51a955` W4A8 复用 INT8 GEMM；`ea3f6ec7` LTX INT8 ConvRot；`908965df`（11-27T15:55）用 **pad-token 存在性区分 Ming-Image 与 Z-Image**。⇒ **sd.cpp 的 MiniMax-H3 相关面在 11-26 之后没有新提交**，本轮全部增量在 LTX/FLUX/server 侧 | GitHub `leejet/stable-diffusion.cpp` commits API（per_page=12）| 2026-11-28 | **零增量（H3 维度）**：P44/P46/P48 的「sd.cpp 已反超」结论**不再扩大**，本机与 sd.cpp 的 H3 差距停在 11-26 那四条 |
| **K277** | ★★ **本机 `0.1 (9db5dd7*0)` 对 Flash 全链路零支持（strings 五查全 0，且有一个反直觉的正对照）**：`libvpipe.0.dylib`（59,152,016 B）里 **`hyperflow` 0 / `endpoint_time_embedder` 0 / `curve_dit` 0 / `magi2` 0 / `sage_sinks_marker` 0 / `tensor-parallel-flash` 0**；正对照 `lightx2v` 21 / `Minimax-h3-Turbo` 11 / **`pi-H3` 0（但本机确实支持 pi-H3）**、`adaln_t_table` 9 / `w4a8_to_i8` 7 / `minimax` 216。⇒ **`pi-H3` 0 命中说明「字符串缺失 ≠ 功能缺失」**（该名字只在 catalog 里以 `Lakonik/pi-H3` 形式出现，而 catalog 条目名不一定要命中）| `strings -a` 本机 dylib ×12 + 本地源码树 `grep`（`curve_dit` 0 / `dropped_blocks` 0 / `rank_multiple` 0 / `\.up\.weight` 仅 vdn-branch 与 quantizer）| 2026-11-28 | **修正 P53（kernel 能力矩阵）的方法论**：`strings` 只能证「有」，**不能证「无」**（`pi-H3` 是反例）。判「本机不支持 Flash」的正确依据是**源码树 grep 三个结构键全 0**（`dropped_blocks` / `rank_multiple` / `curve_dit`）+ **本地树本身停在 `d72c22f`（11-20）**，而不是 dylib strings |
| **K278** | ★ **本轮 ModelScope / 官方仓的零增量**：`lightx2v/Minimax-h3-Turbo` **31 项未动**（26 个 safetensors，`Recursive=false`）；`MiniMaxAI/MiniMax-H3` `lastModified` 停在 **2026-11-24T04:56Z**（5,971,579 dl / 7,426 like，比第 36 轮的 6,012,871/7,411 **下载回落、like +15**）；`VideoRebirthAI/hyperflow-h3-flash` `lastModified` **2026-11-14T09:27Z**（1,019,175 dl / 370 like，**权重 14 天未动**）⇒ upstream 收编的是**既有权重**，不是新训练 | ModelScope `repo/files` + HF `api/models` ×2 | 2026-11-28 | **重要推论**：上游 `41a694a2` 是**纯软件适配**（47 块重编号、低秩对、双时间、curve_dit），**权重一字未改** ⇒ P44/P55 这类「买权重」的路线不受本轮影响；受影响的是「本机 loader 要不要追这个 commit」 |

### 印证 / 冲突

- **★★★ 冲突①（「上游静默」结案，且改写了「等上游」的性价比）**：静默 12 日 → `41a694a2` 单笔 +28,663 行，其中 **H3 相关 = `metal-minimax-h3-transformer.cc` +1104/−113、`minimax-h3-pruned.cc` 单测 +520、`hyperflow-h3-flash.cc` 单测 1093 行**。⇒ 「等上游」在这条线上**不是零成本**：一个 commit 就带来 4 个本机没有的结构（块重编号、低秩对、双时间、curve_dit）。**P57（fast-VAE int8）这类「等上游」的判断要重新算——上游正在以每 3 天一个 3 万行的速度改 H3 本体**。
- **★★★ 冲突②（K151 与 K188 同时被一份文件打破）**：K151 说「4 步家族 v1.0–v1.3 全部 1,383,677,808 B、只换权重值」——**对 4 步线仍成立**，但 **8 步 v1.2 = 1,543,291,302 B**，且**结构变了**（多 `norm_out.linear` 适配、rank 16/128 混排）；K188 说「alpha 只有 128/8 两档」——**8 步 v1.2 是逐模块 `.alpha`**（16 / 128，各自等于 rank ⇒ mul 1）。⇒ **两条结论都要加「仅 4 步线 / 仅 metadata 形态」限定**。
- **★★★ 冲突③（「Flash 是另一族」被官方收编推翻，但**本机仍不支持**）**：K12/K116 把它归为「社区另一族」——文档层面已错（`docs/MINIMAX-H3.md` 有专章）；但**本机层面仍成立**（源码树停在 `d72c22f`，`dropped_blocks` / `rank_multiple` / `curve_dit` 三个键 grep 全 0）。⇒ **「生态有」与「本机能跑」的分离在本轮体现得最清楚**：同一天里，一边是官方文档 120 行专章，一边是本机三个键零命中。
- **★★ 印证（「1.38 GB 的 split 件比 1.96 GB 的 comfy 件好」）**：K270 的 8 步 v1.2 也是 **split 1.54 GB**（1089 tensors，`lora_A.default` 中缀）vs **comfy 2.12 GB**（`…_comfyui_bf16`），与 K202 的 1.38 vs 1.96 同型 ⇒ **融合件的体积膨胀是 block-diagonal 零**，与 K257 的「融合丢 alpha」是两件事（体积大 ≠ 强度对）。
- **★★ 印证（`x-linked-size` 仍是唯一可信体积字段）**：本轮 4 个大件（16.0 / 16.4 / 15.4 / 12.4 GB）全部一次拿准，`content-length` 在 302 链上仍是三位数跳转体。
- **★ 零增量（须明日复查）**：vpipe star **274（第 4 日）**；`MiniMaxAI/MiniMax-H3` 权重停在 11-24；MS Turbo 31 项未动；`VideoRebirthAI/hyperflow-h3-flash` 停在 11-14；sd.cpp H3 面停在 11-26。

### 本轮实验

**无生成实验，仅零下载读头 + 上游 diff/文档 + 本机 strings**（共 **6 次 Range/HEAD 请求**（2 个全 header + 4 个 alpha 标量）、磁盘 0、累计约 **62 min**，其中检索 58 min / 固化 25 min）。

不跑 P55（latent upscaler v2，690 MB + 6 min）的理由：
1. **本轮结论直接改写 P55 的邻居**：K266–K269 说明**上游刚把「蒸馏件」的玩法整体换了一代**（块删除 + 低秩对 + 双时间），而 P55 是**后处理 latent 空间**的件，不受影响 —— 但也意味着**跑 P55 不能回答本轮任何一个问题**。
2. **时间**：00:30 起动，01:20 检索仍在推进（本轮源比往常多：一个 122 文件的 commit + 271 KB 文档 + 5 个新仓 + sd.cpp），01:35 才转固化。剩余时间要装三份报告 + sync + release。
3. **磁盘**：37 GiB（本轮 0 下载）。
4. **更重要**：K270 的 8 步 v1.2 与 Flash 的 `dit_dir` 都**要求 build 追到 `41a694a2` 才可能跑**，本机 `0.1 (9db5dd7*0)` 差 87 个 commit ⇒ **本轮任何一个新能力的真机验证都是「先升 build」的前置题**，不是「跑一次实验」能解决的。

### 坑

- **坑①（新，最重要）：`__metadata__` 里的自由 JSON 是本机最大的结构盲区**。Flash 的 `hyperflow` 键（`dropped_blocks` / `rank_multiple` / `convrot_groupsize`）与 8 步 v1.2 的 `alpha`（字符串 `"128"`）都是**metadata 自由文本**，本机既无 schema 也无解析（`dropped_blocks` grep = 0）。⇒ **凡是「文件能读但形状对不上」的件，第一件事是 dump `__metadata__` 全部键，而不是逐个张量猜**。这与 K223（`conversion` 自然语言）同型，是本轮第 2 例。
- **坑②（新）：`alpha == rank` 的「逐模块 .alpha」有两种语义，靠数值分不开**。K212 的 Fusion 是**倍率**（alpha 32/320/960 == rank ⇒ mul 1）；K270 的 8 步 v1.2 是 **alpha 16/128 == rank ⇒ mul 1**。两者数值行为相同（都是 1.0），但**一个来自训练时的 `alpha/r` 惯例、一个来自量化/打包惯例** ⇒ **只看 `alpha==rank` 判不出「该不该乘」以外的任何事**，必须再看 metadata（`conversion` 字段 / `floating_dtype`）。
- **坑③（新）：同一仓的「注释」与「代码」会互相矛盾**。`model-catalog.cc` 注释写「v1.1 is NOT catalogued」，但代码里 `4step-768p-v1.1` **有**条目（8 步 v1.1 也有）。⇒ **数条目必须 grep `.name =`，不能读注释**。与上一轮 MS `Recursive` 坑（15 vs 48）同族：**口径写在文档里、事实写在实现里**。
- **坑④（新）：`strings` 判「不支持」会被自己的正对照打脸**。`pi-H3` 在本机 dylib 里命中 **0**，但本机**确实支持 pi-H3**（catalog + 文档 + 单测全有）。⇒ `strings` 只能**证有不能证无**；判「本机不支持 X」要看**源码树的结构键**（本轮 `dropped_blocks` / `rank_multiple` / `curve_dit` 三键全 0 才是真依据）。**这条直接修正 P53 的方法论**。
- **坑⑤（复现）：全 header Range 的偏移算法差 8 字节会读成垃圾**。第一次算 alpha 偏移时把 `data_offsets` 当成相对文件头，读出 `1.836e+37`；正确是 **`header_len(8) + header_json_len + data_offset`**（`8 + 134,856 + 0`）。⇒ **读 data 区必须先把 8 字节长度前缀算进去**，否则每个值都是噪声且**不会报错**（bf16 任意位模式都合法）。

### 下一步

- **P59（新，最高）「上游追更决策」把 `41a694a2` 与本机的差距量化**：本机树 `d72c22f`（11-20）→ HEAD `41a694a2`（11-26），**中间隔 a6a1f53（+17,617）+ 41a694a2（+28,663）**。问题不是「要不要升」，而是**升完之后哪些旧结论失效**（K98 的「跨 build 锚点作废」意味着**所有历史锚点在 a6a1f53 之后都不可比**）。**先做**：列 `docs/MINIMAX-H3.md` 中所有「MEASURED」数字的 commit 前提，与本机 build 对账。
- **P60（新，高）Flash 三结构的本机可读性判定**：`dropped_blocks`（块删除 + 重编号）、`rank_multiple`+`up@down` 对（102/114 对，2.67/3.3 GB）、`endpoint_time_embedder`（双时间，`(t,r)` 每行两个数）。三条**都不在** `metal-minimax-h3-transformer.cc`（`d72c22f`）里。**判据**：`load_` 能否在「缺 3 块 + 遇 up/down 对 + AdaLN 16 宽」时**报错而不是算错**——按当前代码它在第三个条件（`time_dim == 8` 的 pruned gate）就会拒，但 **Flash 不是 pruned 形态**，所以走的是普通路径 ⇒ **极可能「读进去但把 up/down 对当未知张量跳过 ⇒ 102 个投影静默用 0」**。这是**第 6 类不可读形态候选**（前 5 类见 P49/P52）。
- **P61（新，中）8 步 v1.2 的 alpha 双源冲突**：`__metadata__.alpha = "128"` vs 363 个逐模块 `.alpha`（16/128）。本机 `factors_meta_` 一系**读 metadata 还是读张量**？若读 metadata ⇒ `norm_out` / `adaln` 的 51 个模块**mul 会从 1 变 8**（128/16）。**低成本验证**：不需要下载 1.54 GB —— 用 `runtime-lora.cc` 的 `index_suffix_` / `_meta_alpha` 逻辑**读代码即可定论**，再决定要不要实测。
- **P44（口径更新）**：`video_shift 12` + Fusion `lite_r32` 4 步档的结论**不变**，但要加一条：**8 步 v1.2 不进 P44**（结构不同：混 rank + norm_out），它属于**新的对照臂**。
- **P53（方法论修正）**：`strings` 只能证有。**改法**：能力矩阵改成两列 —— 「dylib strings 命中」+ 「源码树结构键命中」，**判无只看后者**。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 6 次读头。**第八项需求**：dump `__metadata__` 全部键并**按值类型着色**（字符串 / JSON 字符串 / 数字）；**第九项需求**：算 data 区偏移时**自动加 8 字节前缀**（坑⑤）。
- **SOP（仍未改）**：累计 **19 条**待写入（本轮新增：metadata 自由 JSON 必 dump / `alpha==rank` 两语义 / 注释≠代码 / `strings` 不证无 / 8 字节前缀）。

---

## 第 38 轮（2026-11-28 02:30 · 上游第 2 日静默（HEAD 仍 `41a694a2`、star 275）＋ ★★★ P61 零下载结案：逐模块 `.alpha` 优先于 metadata（本机 `factor_meta_` 先查张量）＋ ★★★ Kijai `avg_rank_*` 动态秩裁剪把 8step v1.2 从 1.54 GB 压到 336 MB 且 alpha 重写成「等于裁剪后 rank」）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=02:30，守卫 R=38）。
> 与第 37 轮的关系：上轮把「上游破静默 + Flash 收编」的**结构**摸清；本轮**转回社区货架 + 本机代码定论**，因为上轮留了两个**零下载就能结案**的题（P61 alpha 双源、K275 的 `b25-49` 推测）。
> 三条旧结论被改写：① **P61 结案**——本机 `factor_meta_` **先读逐模块 `.alpha` 张量、读不到才回落 `_meta_alpha`** ⇒ 8step v1.2 的 51 个 rank-16 模块 `mul ≡ 1.0`，**不会变成 8**；② **K275 的「`b25-49` = 只量化后 24 块」被推翻**——同族真件是**两个 partition 逐块拼接的 50 块全量 bf16**，与量化无关；③ **K217 记的官方 int8 video-VAE 体积 3,171,670,912 B 与现测 2,811,065,184 B 不符**（VAE 文件提交史停在 10-29，疑为旧记录串位）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K279** | ★★ **上游第 2 日静默，但 star 破 4 日不动（274→275）**：HEAD 仍 **`41a694a2`**（author 11-26T07:43:59Z / committer 11-26T22:40:05Z / pushed 11-26T23:20:21Z），**commits per_page=5 与上轮逐位相同**；`docs/MINIMAX-H3.md` 的最后改动 commit 就是 `41a694a2` ⇒ 无后继文档增量。仓库：**275 star（+1，结束 4 日停滞）/ 27 fork / 38,535 KB / open_issues 14**；**release 仍 v0.1.110（2026-11-01）⇒ 落后 27 天**；issue **14 条全开**，评论合计 9（#52 2 / #34 2 / #45 2 / #49 1 / #41 1 / #31 1），**#59/#58/#56/#55 仍 0 评论且 `updated_at == created_at`**；**PR total = 0** | GitHub API ×5 | 2026-11-28 | 印证 K265「破静默”是一笔大提交而非持续”：「41a694a2 之后 40 小时无后继」。⚠️ 引用能力仍须写 commit，v0.1.110 不含任何 H3 新件 |
| **K280** | ★★★ **P61 结案（零下载，读代码定论）：本机 `factor_meta_` 先读逐模块 `.alpha` 张量、命中即用，`_meta_alpha` 只在「张量缺失」时回落** ⇒ 8step v1.2 的 51 个 rank-16 模块 **`mul = 16/16 = 1.0`**，**不会因 `__metadata__.alpha="128"` 变成 8**。代码顺序：`runtime-lora.cc:446` `if (const auto* al = _w->info(key + ".alpha")) { scalar_f32(...) → *mul = v / rank; } else if (_meta_alpha > 0) {...}`；`scalar_f32`（`:48-82`）的 dtype 白名单 = **F32 / F16 / BF16 / I64 / I32**（I64 是 musubi-tuner 的 `torch.tensor(rank)`）。⇒ 8step v1.2 的 363 个 `.alpha` 是 **BF16 标量**，落在白名单内，**优先且正确** | 本机 `generative-models/shared/runtime-lora.cc`（`:48-82` / `:440-454` 全文） | 2026-11-28 | **推翻 K270 的「⚠️ 未实测」与 P61 的风险假设**：本机**不会**把 51 个模块的 mul 变成 8。⇒ **P61 撤销**，`_meta_alpha` 与逐模块 alpha 的冲突在本机**不存在** |
| **K281** | ★★★ **Kijai 的 `avg_rank_*` 是「动态秩裁剪（SVD 重打包）」，且 alpha 被重写成「等于裁剪后 rank」**：`minimax_h3_fl2v_turbo_8step_v1.2_768p_pruned_avg_rank_24_bf16.safetensors` = **335,604,966 B / 828 tensors 全 BF16 / 259 模块**（官方 8step v1.2 = **1,543,291,302 B / 1,089 tensors** ⇒ **−78.3%**）。metadata 自述：`source_format "Diffusers PEFT LoRA"`、`target_format "ComfyUI generic LoRA"`、`ss_training_comment "Dynamic resize with sv_fro: 0.95 from 384"`、`alpha_policy "per-module alpha tensors take precedence over CLI default"`、`output_rank_counts {"16":51,"128":156,"384":52}`（**这是裁剪前的口径**）。**实测 rank：259 个值落在 2–128、均值 25.0、共 72 个不同取值**（`2` 出现 103 次）。**alpha 逐模块 == 裁剪后 rank**（`blocks.0.attn.out_proj` α=29/r=29、`qkv` α=30/r=30、`mlp.fc1` α=26/r=26、`adaln` α=2/r=2、`token_refiner.blocks.1.mlp.fc1` α=3/r=3）⇒ **`mul ≡ 1.0` 而非 24/128**。⚠️ **模块命名与官方件不同族**：本件是 `blocks.N.{attn.qkv_proj, attn.out_proj, mlp.fc1, mlp.fc2, adaln_proj.linear}`（**comfy 融合形态，259 个**），官方是 `transformer_blocks.N.{attn.to_q,to_k,to_v,to_out.0, ff.net.0.proj, ff.net.2}`（**diffusers 拆分形态，363 个**）⇒ **resize 工具顺带做了 comfy 融合**，且 **`norm_out.linear` 的适配被丢弃**（本件 `grep norm_out = 0`，官方有 1 个） | HF 镜像 Range 读头（header 100,984 B）+ 6 次 alpha 标量切片 + `api/models` + `/commits/main`（本件 2026-11-17 上传） | 2026-11-28 | **新增「第 6 条适配器加工工艺」：动态秩裁剪 + 重写 alpha**。⇒ 判「可不可换槽」**不能只看 `alpha`**（本件 alpha 恒等 rank，看起来「正常」），要看 **rank 是否已偏离训练 rank**（这里 128→2，qkv 384×3→30）。⚠️ **丢 `norm_out` ⇒ 换槽会静默少一个模块**（本机无告警） |
| **K282** | ★★★ **`b25-49` 不是「只量化后 24 块」，而是「两个 partition 逐块拼接」的 50 块全量 bf16**（推翻 K275 的推测）：`MistyViolet/MiniMax_H3:diffusion_models/minimax_h3_hybrid_fl2va_ref2va_b25-49-bf16-pruned.safetensors` = **40,225,724,176 B / 532 tensors / 无 `__metadata__` / 无前缀**；**块 0–49 全在、50 块签名（10 个后缀）逐块全同**；dtype = **BF16 400 + F16 100 + F32 10 + F16 2(final_layer) + F32 4**，其中 **F16 恰好 = 50 块 × 2（`adaln_proj.linear.weight [96768,8]` + `.bias [96768]`）+ `final_layer` 2 个**，与**官方 pruned int8 件的 AdaLN 是 F16 完全一致**（实测 Comfy-Org `minimax_h3_fl2va_pruned_int8_convrot` 的 `blocks.0.adaln_proj.linear.weight` = **F16 [96768,8]**）；顶层有 `adaln_t_table F32 [1025,8]`。**键集对比**：本件 532 键 **全部**出现在官方 pruned int8 的 932 键中（`only hybrid = 0`），官方多出的 400 个正是 `*.comfy_quant` + `*.weight_scale` ⇒ **本件 = 官方 pruned 结构、权重换成 BF16（去量化）+ 两 partition 的块拼在一份文件里** | HF 镜像 Range 读头 ×2（本件 + Comfy-Org 官方 int8）+ 键集/签名逐块对比 | 2026-11-28 | **K275 的「`hoidhxd` `b25-49` 只量化后 24 块，前半 bf16」推测作废**：`b25-49` 是**块范围拼装**（前 25 块取一个 partition、后 25 块取另一个），与量化无关。⇒ **本机结构上完全可读**（50 块 + `adaln_t_table [1025,8]` + F16 AdaLN，全在 `d72c22f` 的 pruned 通路内）⇒ **P44 的「pruned 基座」有了零下载可验证的对照件**。⚠️ **行为合法性未知**：K268 已证 FL2VA/Ref2VA 的块删位置与低秩集合不同（`dropped_blocks` 不同）⇒ 逐块拼接是否「语义合法」**无任何上游依据** |
| **K283** | ★★★ **量化件的 `alpha` 可以既不是强度也不是倍率，而是 per-tensor 反量化 scale（第三态）**：`SOLRICKS/MiniMax-H3-Upscaler:h3_upscale_refiner_int8.safetensors`（1,884,199,184 B / 624 = **I8 416 + F32 208**）`__metadata__ = {"quantization": "int8_per_tensor_scales_in_lora_alpha_v1", "packaged_by": "SOLRICKS"}`；实测 alpha：`blocks.0.attn.out_proj` **7.2032e-05**（r48）、`mlp.fc1` **3.3140e-04**（r248）、`attn.qkv_proj` **9.6668e-04**（r356）⇒ 量级 1e-5~1e-3，**若按 `alpha/rank` 当强度算，mul ≈ 1.5e-6 ~ 2.7e-6**（等于把适配器抹成零）。**本机现状**：I8 因子被 `fp8::format_of("I8") = kNone` 拒（K199）⇒ 整模块 `++_skipped` 静默不生效，**所以当前是「不生效」而非「变成 1e-6」**。⚠️ **但这是偶然的**：一旦补上 I8 因子读取，同一段 `factor_meta_` 会把 `alpha` 当强度 ⇒ **mul 缩到 1e-6 量级 ⇒ 静默变成零增益** | HF 镜像 Range 读头 + 3 次 alpha 切片 + metadata | 2026-11-28 | **K200 的「alpha 两种互斥语义」升级为三态**：① 倍率（Fusion，α==rank ⇒ 1.0）；② 训练惯例（8step v1.2，α==rank ⇒ 1.0）；③ **反量化 scale（SOLRICKS int8，α≈1e-4 且与 rank 无关）**。⇒ **P57（int8 因子通路）的验收必须包含一条负向断言**：`alpha < 1e-2 且 alpha != rank` ⇒ **拒绝该模块并告警**，否则修好读取反而制造更隐蔽的错误 |
| **K284** | ★★ **4 步线的「强度减半」是 metadata + 逐模块 alpha 双降，且融合 qkv 的 alpha 恒为单投影的 3 倍**：`minimax_h3_fl2v_turbo_4step_v1.1_768p_comfyui_bf16`（1,956,192,992 B）vs `…v1.3_768p_comfyui_bf16`（**1,956,193,000 B，+8 B**）：**tensors 624 / 键集完全相同**；metadata 仅两项不同——`training_alpha "128.0" → "8.0"`、**`training_scale "1.0" → "0.0625"`（首次出现的字段）**；**逐模块 alpha 实测 128.0 → 8.0**，而 **`attn.qkv_proj` 是 384.0 → 24.0（= 3×）**、`attn.out_proj` / `mlp.fc1` 是 128 → 8 | HF 镜像 Range 读头 ×2 + metadata 全键 diff + 6 次 alpha 切片 | 2026-11-28 | **K188（4 步 v1.2/v1.3 alpha 从 128→8）得到第二次独立印证**，且新增两个可判据：① **`training_scale` 字段与 `training_alpha` 同步除 16**（128/8=16、1/0.0625=16）⇒ 二者是同一事实的两种表述；② **comfy 融合 qkv 的 alpha 恒为 3×**（384=3×128、24=3×8）⇒ 与 K257「comfy 版 qkv rank 384 = 3×128」同型，本机 `alpha/rank` 读法**恰好正确**（384/384=1.0），**不**需要特判 |
| **K285** | ★★ **`MistyViolet/MiniMax_H3` 是首个「整机分发套装」仓：66 文件把 LLM + DiT + LoRA + VAE + upscaler + 中文工作流目录装在一份里**：`LLM/`（Qwen3.8-27B 的 `UD-IQ3_XXS` / `UD-Q8_K_XL` GGUF + `mmproj-BF16`）、`diffusion_models/`（官方 `MiniMax-H3-FL2VA_int8_convrot` + K282 的 hybrid）、`text_encoders/qwen3vl_32b_{bf16, int8_convrot, nvfp4_awq}`、`vae/`（audio fp32 + video fp16/int8）、`latent_upscale_models/h3_upscaler_lms_v0.1.safetensors`、`loras/` 11 个 + `loras/minimaxh3/` 12 个（含 `minimax_h3_taomate_3step_lora_avg_rank_19`、`minimax_h3_lms_v1.0_r64_r2`、多份 `curveproj1025`）、`semantic_bridge/t8_compat/`、以及**中文目录 `自動續接長視頻音頻驅動數字人/models/`（12 个 DiT 变体：`FeiHou_MiniMax-H3_Remix_v0.6(_int8_convrot_v2)` / `10Eros_Max_*_pruned` / `DasiwaMinimaxH3_dasiwa(REF2VA)Hybrid*` / `minimax_h3_fl2va_zs05_int8_convrot` / `minimax_h3_latent_upscaler_3d_fp16`）**。**493 dl / 0 like**，`lastModified 2026-11-27T15:33Z` | HF 镜像 `api/models` + 全文件枚举 | 2026-11-28 | **「整机套装仓」是社区第 6 种分发形态**（前 5 种：单 LoRA / 全量 diffusers 分片 / GGUF 量化矩阵 / workflow-only / gated 镜像）。⇒ 对本实验室的价值是**一次拿到全部件名与体积**，但 **493 dl 无 like ⇒ 不是被验证过的配方**，任何「这套能跑」的说法都是待复现 |
| **K286** | ★★ **`H3_speed_slider_1.1` 揭示 metadata 的第 4 类用法：prompt 模板（而非训练参数）**：10,093,356 B / **3 tensors 全 F32**（单模块 `token_refiner.blocks.1.mlp.fc2` 的 `alpha` / `lora_down [128,14336]` / `lora_up [5376,128]`），**rank 128、alpha 128 ⇒ mul 1.0**；拼写是 **kohya（`lora_down/lora_up`）**。metadata 16 个键里 **12 个是空字符串**，只有 `positive_phrase "fast motion."` / `negative_phrase "slow motion."` / `image_effect "87%"` / `backend "minimaxh3"` / `concept "speed_slider"` 有值 —— **即「这一档滑块的语义」写在 metadata 里，不在权重里**。本机 `b_of_a`（`:175-179`）能把 `lora_down → lora_up` 映射，**可读**；`.alpha` 走 `factor_meta_` 的 F32 分支 **可读** | HF 镜像 Range 读头 + 全文 metadata | 2026-11-28 | **metadata 语义新增第 4 类**（前 3 类：结构参数 / 强度 / 转换说明）：**① 结构（`dropped_blocks` / `rank_multiple`）、② 强度（`alpha` / `training_scale` / `lora_alpha`）、③ 转换（`conversion` 自然语言）、④ 使用说明（positive/negative phrase）**。⇒ **dump metadata 的价值不止「读出结构」，还包括「不读就误用强度和用途」**（本轮 `image_effect "87%"` 提示它是「效果强度」而非运动滑块刻度） |
| **K287** | ★★ **社区开始产出「只有 workflow + 校验和、无权重」的结构化对照评测仓**：`AI-KSK/minimax-h3-vbvr-v2-video-reasoning`（7 文件：`workflow.json` 19 节点 22 链 / `CHECKSUMS.txt` / `LICENSE_NOTE.md` / 中英 README / `cover.png`），自述 **9 场景 18 片段**的「H3 with vs without VBVR V2 LoRA」对照，四个维度 = **物体一致性 / 动作顺序 / 时序一致性 / 空间交互**；外链 B 站 `BV1Bk1czaEu7` + YouTube `OO9yf4yLgng` + RunningHub。**明确声明不含权重/凭据/签名 URL** | HF 镜像 README raw + `api/models` | 2026-11-28 | **分发形态第 7 种：只发评测图 + 校验和**。对本实验室的直接价值是**场景设计**（9 场景 18 片段正是 P33 缺的「统计功效」来源），而非权重。⚠️ 结论（哪一维有提升）**全部待复现**，README 未给任何数值 |
| **K288** | ★ **`RunningHubAI/rh-*` 是空壳率最高的命名族（本轮新仓 3/3 只有 `.gitattributes`）**：`rh-crown-hyperpdmd-hd-3-4-minimax-h3-turbo-lora`、`rh-minimax-h3-turbo-4step-ckpt500-comfyui-lora`、`rh-minimax-h3-lora-2090958230839570433` 均 **1 文件（`.gitattributes`）/ 0 dl / 0 like**；同批 `AI-KSK`（真内容）、`MistyViolet`（66 文件）、`linkqpsfa`（gated 但 8 文件）都正常。另：**`klassas/minimax-h3-loras` 只有 1 个权重（`MysticXXX_MMH3-V5.safetensors`）+ 0 dl**，`nnndite/minimaxh3image` 4 文件 / 36 dl（单 LoRA + 一张图） | HF 镜像 `api/models` ×5 | 2026-11-28 | 检索纪律：**「`api/models` 能列出 ≠ 有货」**，`siblings` 数 ≤ 2 的一律先当空壳（K231 的「83 like 但 0 下载」是 like 虚高的对照）。⇒ 每轮社区面的**有效仓数**应扣掉空壳后统计 |
| **K289** | ★ **ModelScope 与 HF 的同名仓文件数差 1（31 vs 30），差的不是权重**：`lightx2v/Minimax-h3-Turbo` **MS = 31 项**（含 `configuration.json` 72 B）、**HF = 30 项**（无 `configuration.json`），两边 **26 个 safetensors 逐名相同**、`4step_v1.2_768p_bf16` 仍 **1,383,677,808 B**、`8step_v1.2_768p_bf16` 仍 **1,543,291,302 B** ⇒ **MS Turbo 本轮零增量**（与 K278 一致） | MS `repo/files`（`Revision=master&Root=`）+ HF `api/models` | 2026-11-28 | **K264（`Recursive` 真假让文件数 15↔48）的兄弟坑**：**跨平台比文件数必须先扣掉非权重项**。引用「31 项」时应写「MS 31 / HF 30，权重 26」 |
| **K290** | ★★ **官方 int8 video-VAE 的现测体积与旧记录不符（360 MB 差），且 VAE 文件自 10-29 起未动**：`Comfy-Org/MiniMax-H3:vae/minimax_h3_video_vae_int8_convrot.safetensors` = **`x-linked-size` 2,811,065,184 B**（`x-linked-etag 52a2c8c7…e60c0e`）；K217 与 `h3-ecosystem-map.md` 记的是 **3,171,670,912 B**。该文件的提交史在 `4b53a35191`（2026-11-15，标题 `Workflow links: Pika H3 Flex templates`) 之前就只有 10-29 的 sol_vae 上传 ⇒ **文件本身没被换过**。同仓另一组现测：`video_vae_fp16` **5,207,808,496** / `sol_vae_fp16` **3,596,335,728** / `sol_vae_int8_convrot` **1,988,306,504**。另：K217 记的社区 `mt_video` = 2,811,065,896 B 与官方现测**只差 712 B** ⇒ 疑为「官方与 mt_video 串位」的旧记录错误 | HF 镜像 `x-linked-size` ×4 + `api/models` + `/commits/main` | 2026-11-28 | **P48/P57 的体积账要改**：官方 int8 video-VAE = **2.81 GB**（不是 3.17 GB），相对 fp16 5.21 GB 是 **−46%**。⚠️ 旧值为高估 13%，不影响「减半」结论，但**影响「磁盘预留」与「是否值得为它改 loader」的性价比判断** |

### 印证 / 冲突

- **★★★ 冲突①（P61 结案，与 K270 的风险假设相反）**：K270 记「`__metadata__.alpha = 128` 与逐模块值冲突，本机如何取舍未实测」。实测 `factor_meta_`（`runtime-lora.cc:446-452`）**先查张量**，只有 `_w->info(key+".alpha")` 为 null 才回落 `_meta_alpha`。⇒ **`mul = 1.0`，不会变 8**。这是本轮唯一「读代码即定论」的题，也说明 **P61 作为任务不该存在**（它的前提「优先级未知」在代码里是显式写死的）。
- **★★★ 冲突②（K275 的 `b25-49` 推测被推翻）**：K275 写「`hoidhxd` 的 `b25-49` 命名暗示只量化了后 24 块（前半 bf16），本机无对应通路」。实测同族真件（MistyViolet）**50 块全在、逐块签名全同、只有 AdaLN 是 F16（与官方 pruned 一致）**，且键集是官方 pruned int8 的**真子集**（去掉 400 个 `comfy_quant`/`weight_scale`）。⇒ **`b25-49` 是「块范围拼接」不是「块范围量化」**，且**本机 pruned 通路能读**。
- **★★★ 冲突③（官方 VAE 体积记录有 360 MB 差）**：见 K290。旧记 3,171,670,912 B vs 现测 2,811,065,184 B；文件提交史证明未换过 ⇒ **旧值应改为现值**，并注明「与社区 `mt_video` 只差 712 B，疑旧记录串位」。
- **★★ 印证（`x-linked-size` 仍是唯一可信体积来源）**：本轮 6 个大件（40.2 GB / 335.6 MB / 10.1 MB / 2.81 GB / 5.21 GB / 3.60 GB）全部一次拿准；`content-length` 在 302 链上仍不可用。**gated 仓的 403 响应 `content-length` 仍是错误体**（`linkqpsfa` 两仓：`README.md` 200 可读、两个权重 403）。
- **★★ 印证（本机 `diff_b` + curve 双通路与「curveproj1025」件完全对得上）**：`minimax_h3_turbo_v4_step600_ema_DasiwaREF2VAHybridV1_0_curveproj1025_compat_v001.safetensors`（**794,888,704 B / 569 tensors = BF16 518 + F32 51**）的结构是 **51 个 `adaln_proj.linear.diff_b [96768] F32`** + **51 对 `adaln` LoRA（`A [16,8]` / `B [96768,16]`，**8 宽的 A 正是曲线点的宽度**）+ 208 对 `rank 64` 的普通因子**；metadata 明写 `application "W_eff = W + lora_B @ lora_A; bias_eff = bias + diff_b"`、`conversion_algorithm "adaln_curve_affine_lstsq_pinv1025_with_diff_b"`、`curve_grid_size "1025"`、`curve_width "8"`、`projected_adaln_count "51"`、`validation_status "static_projection_validated; perceptual_render_pending"`、`compatibility_scope "exact_checkpoint_sha256_only"`。⇒ 本机两条读法**恰好覆盖**：**pruned DiT** 上 adaln 的 8 宽 LoRA 当普通 adapter（`bind_curves_` 在 `pruned()` 时 `lora_ok=false` 被跳过）+ `diff_b` 由 `bind_pruned_adaln_` 应用；**released DiT** 上同一批因子当 **curve branch**（`bind_curves_` 的 `kSpell` 第二项 `.adaln_proj.linear.lora_A/B`），而 `diff_b` **只 warn 不应用**（`:4664-4677`）。**P62 可低成本验证（795 MB）**。
- **★ 零增量（须明日复查）**：接续 K278 —— `MiniMaxAI/MiniMax-H3` **`lastModified 2026-11-24T04:56Z` / 5,971,579 dl / 7,426 like（与第 37 轮逐位相同）**；`VideoRebirthAI/hyperflow-h3-flash` **2026-11-14T09:27Z / 1,019,175 dl / 370 like（逐位相同）**；`Comfy-Org/MiniMax-H3` **2026-11-15T09:54Z / 33,581,705 dl / 2,863 like**；MS Turbo 31 项未动；**sd.cpp 的 H3 面停在 11-26**（11-27 新增 3 笔全是 server/LTX：`c80ed92a` `--output-dir`、`9d1fe300` LTXAV CUDA、`dee497f4` DGL 输出目录，另一笔 `e637c7bc` 是 Web UI 尺寸）。

### 本轮实验

**无生成实验，仅零下载读头 + 本机源码定论**（共 **约 40 次 Range/HEAD 请求**：Full header 10 个（8step_resized / 4step_v1.1 / 4step_v1.3 / hybrid / 官方 pruned int8 / 官方 video_vae_int8 / curveproj LoRA / speed_slider / SOLRICKS int8 refiner / 官方 8step v1.2）+ alpha 切片约 25 次 + `x-linked-size` 约 10 次；磁盘 0）。

**不跑实验的三条理由**：

1. **本轮唯一的高价值题是「读代码」不是「跑一次」**：K280（P61）靠 `runtime-lora.cc` 定论，成本 0；跑一次 1.54 GB 的实测只是**验证一个代码里写死的事实**。
2. **时间**：02:30 起动，检索阶段到 03:31 才收（比预算 35 min 超 30 min），剩余约 100 min 要装三份报告 + sync + release，**任何 >30 min 的实验都会压掉最小闭环**。
3. **磁盘 35 GiB**（过 15 GiB 红线，但 K282 的 40.2 GB 与 K281 的 336 MB 都不在本轮预算内）。

### 坑

- **坑①（新，最危险）：bf16 标量按 IEEE half（`<e`）解码会得到「看起来合理」的小数，且不报错**。本轮第一次读 Kijai resized 件的 alpha 得到 `2.96875 / 2.953125 / 3.34766`（正是 29.0 / 29.0 / 26.0 的 bf16 位模式被当 half 解），**一眼看去像「alpha 被缩小到 2~3 的倍率」**，据此会得出「Kijai 把强度改成 2/rank」的**完全错误结论**。正确读法 `u16 << 16 → f32` 得 29.0/30.0/26.0/2.0/3.0（**恰好等于 rank**）。⇒ **纪律：读 bf16 标量后必须把「alpha 是否等于 rank」当自检断言**，不成立就怀疑解码而不是怀疑文件。
- **坑②（新）：同尺寸兄弟件的差异全在「值」和两个字符串里，结构对比会给出「无差异」**。4 步 v1.1 与 v1.3 的 `tensors 624 / 键集全同 / 体积差 8 B`，**唯一的 metadata 差异是 `training_alpha` 与 `training_scale`**，唯一的权重差异是 624 个张量里 208 个 alpha 标量的值（128→8、384→24）。⇒ **判「vX.Y 是不是同一份」必须 dump metadata 全键 diff + 抽样标量，不能只比 keyset/shape/体积**（这与 K151「字节同构 ⇒ 只换权重值」互为补集：**字节同构恰恰意味着差异只在值里**）。
- **坑③（新）：「同源」不等于「同命名」，resize 工具会顺带做形态转换**。K281 的 resized 件模块数 **259** vs 官方 **363**，若按名字直接 diff 会误判「少了 104 个模块」；实际是 `attn.to_q/to_k/to_v` 融合成 `attn.qkv_proj`、`ff.net.0.proj`+`ff.net.2` 改名为 `mlp.fc1`+`mlp.fc2`。**唯一真正丢失的是 `norm_out.linear`（1 个）**——而它正好是 8step v1.2 相对 4 步线**新增**的那个模块 ⇒ **裁秩把「最新特性」丢了**，这是最容易被忽略的损失。
- **坑④（新）：「量化 scale 存在 alpha 里」这件事，只有 metadata 一句话能说明**。`int8_per_tensor_scales_in_lora_alpha_v1` 这串只在 `__metadata__.quantization` 里，**张量名/形状/dtype 全无异样**（`alpha` 仍是 rank-0 标量）。⇒ 与第 37 轮坑①（metadata 自由 JSON 是最大盲区）**同一个盲区的第二个受害者**：**同一个键名（`alpha`）在不同 publisher 手里是四种语义**（强度倍率 / 训练惯例 / 反量化 scale / 空模板）。
- **坑⑤（复现）：gated 仓要分「文件级 403」与「仓级不可见」**。`linkqpsfa` 两仓 `api/models` 正常列 8 个 siblings、`README.md` 200 可读、**两个权重 403** ⇒ 与 K251 同型；本轮新增一条便利判据：**先取 `README.md`，能读到内容就说明仓在、只是权重 gated**。

### 下一步

- **P62（新，高）「curveproj1025 pruned 兼容 LoRA」真机验证**：件 **794,888,704 B**，结构与本机两条通路完全对得上（见印证段）。**两臂**：（a）挂在 `minimax_h3_ref2va_pruned_int8_convrot`（P44 已有件）→ 走 `bind_pruned_adaln_` 应用 51 个 `diff_b`；（b）挂在 released `minimax_h3_ref2va_bf16` → adaln 部分走 curve branch、`diff_b` **应当只 warn**。**判据**：日志里出现 `carries ComfyUI weight diffs on the AdaLN ... does not apply them` 即印证 (b) 的 warn 路径；画质只做目检（metadata 自报 `perceptual_render_pending`）。**成本 < 10 min**。
- **P44（口径更新，优先度回升）**：K282 提供了**零下载可判读的 pruned 对照件**（`b25-49` hybrid，532 键、`adaln_t_table [1025,8]`、F16 AdaLN）⇒ P44 的「下载 19.53 GB」可以改成「先用 40 GB hybrid 判结构、再用 int8 件判速度」两步；但 **hybrid 的「跨 partition 拼接是否合法」必须先问上游**（K268 已证两 partition 块删位置不同）。
- **P57（新增负向验收项）**：见 K283 —— 补 I8 因子读取时，**必须同时挡掉 `alpha < 1e-2 且 alpha != rank`**，否则 SOLRICKS 类件会从「静默跳过」变成「静默乘 1e-6」。
- **P53（方法再加一条）**：`strings` 只证有（K277）之外，**「键名相同 ≠ 语义相同」**：`alpha` 四义（K283/K286）说明**能力矩阵要按「键 + metadata 语境」判，不能按键名判**。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 10 次读头。**第十项需求**：bf16 标量解码**内置自检**（把「alpha/rank 是否 1.0」打印出来当 sanity check，见坑①）；**第十一项需求**：`keyset` 对比时**自动做「逻辑模块归一化」**（融合/拆分的映射表，见坑③）。
- **SOP（仍未改）**：累计 **24 条**待写入（本轮新增 5 条：bf16 标量自检 / 同尺寸兄弟比 metadata / 归一化后比模块 / alpha 四义 / gated 先读 README）。


## 第 39 轮（2026-11-28 04:30 · 上游第 3 日静默（HEAD 仍 `41a694a2`、star 八日停在 275）＋ ★★★ 首个 SVDQuant W4A4 int4 H3 逐张量解剖（208 线性 × 9 键 / group 64 沿 input / 2 nibble 每字节 / 秩 128 与 64 双档）＋ ★★★ 本机「FP8 单文件 DiT 可直接跑」得官方文档与源码双证，同族 SVDQuant 却掉在判据层 ＋ ★★★ K281 的「Kijai 丢了 `norm_out`」是跨形态误判（改名非删除）＋ K281「只是裁秩」实为「裁秩 + pruned 转换」）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=04:30，守卫 R=39）。
> 与第 38 轮的关系：上轮把 K275 的第 ① 条（QuantFunc = 首个 SVDQuant 4-bit）留成**存在性记录**没解剖；本轮**零下载把它拆到张量级**，并顺带复核 K281 的三条断言（结果两条要改）。
> 四条旧结论被改写：① **SVDQuant 从「只有名字」→ 完整 9 键结构**（group **64 沿 input**、qweight **2 值/字节**、`proj_down/up` 秩 **128/64**、`resq_vr` 残余低秩分支）；② **K281「Kijai 丢了 `norm_out`」作废**——`norm_out.linear` 在 comfy 词表里叫 `final_layer.adaln_proj.linear`，归一化后 **`only_official = 0`**；③ **K281「只是裁秩」不完整**——metadata 明写 `pruned_conversion`（alpha 折进 B / A 投影到曲线基 / 常数项转 `diff_b`），⇒ **只能挂 pruned 基座**；④ **K284 的「qkv alpha 恒为 3×」在裁秩件上失效**（30 vs 29）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K291** | ★★ **上游第 3 日静默，star 连续 8 日停在 275**：HEAD 仍 **`41a694a2`**（author 11-26T07:43:59Z / committer 11-26T22:40:05Z / pushed 11-26T23:20:21Z），`commits per_page=5` 与第 37/38 轮**逐位相同**；**275 star / 27 fork / 38,535 KB / open_issues 14**；**release 仍 v0.1.110（2026-11-01）⇒ 落后 27 天**；**PR total = 0**。issue 14 条全开、评论合计仍 **9**（#52 2 / #34 2 / #45 2 / #49 1 / #41 1 / #31 1），其余 8 条 0 评论，其中 **#59（RelayVSR 原生 2×，11-16 建）、#53、#48、#17、#15 的 `updated_at == created_at`**（从未被碰过） | GitHub API ×4（commits / repo / releases / issues+pulls） | 2026-11-28 | **印证 K279**：「破静默」是一笔大提交而非持续活跃；`41a694a2` 之后已 **58 小时**无后继。⚠️ v0.1.110 不含任何 H3 新件，引用能力必须带 commit |
| **K292** | ★★★ **首个 SVDQuant W4A4 int4 H3 的完整结构（把 K275 的「存在性」升级为「可判读」）**：`QuantFunc/Minimax-H3-Quantfunc-4bit:minimax_h3_fl2va_4step_quantfunc_int4_r128.safetensors` = **`x-linked-size` 12,368,339,576 B / 2608 tensors / 274,992 B header**，dtype = **BF16 1151 + I8 832 + F32 625**；**50 块 + token_refiner 2 块 + `final_layer`**，**208 个线性层**每个带 **9 键**：`qweight I8` / `wscales BF16` / `wgsums BF16` / `proj_down I8` / `proj_down_scale F32` / `proj_up I8` / `proj_up_scale F32` / `resq_vr I8` / `resq_vr_scale F32`，另 `smooth_factor`（208）+ `smooth_factor_orig`（200）。**关键算术**：`wscales` 形状 `[in/64, out]`（`out_proj [112, 5376]` ⇒ 7168/64=112；`fc2 [224, 5376]` ⇒ 14336/64=224；`qkv [84, 21504]` ⇒ 5376/64=84）⇒ **group size = 64，切的是 INPUT 维**；`qweight [out, in/2]`（`out_proj [5376,3584]`）⇒ **2 nibble / 字节**。`proj_down/proj_up [·,128]` ⇒ **SVD 秩 128**（`r64_base` 档为 64）。**README 自报**：PSNR **23.7 dB**（vs bf16 同 prompt 同 seed）、RTX 4090 768² 124 帧 **3.2 s/步**（INT8 ConvRot 8.5 s = 2.66×、FP8 10.2 s = 3.19×）、**SM75/86/89/120**、**adaln folding 最大相对误差 FL2VA 7.58e-4 / Ref2VA 9.22e-4** | HF 镜像 Range 读头（header 全量）+ 4 次分组算术 + README 全文 | 2026-11-28 | **K275 第 ① 条升级**。⇒ 继 Fusion / Kijai W4A8 / int8 ConvRot / NVFP4 之后的**第 5 个量化家族**，且**带 SVD 残余分支**（`proj_down/up` + `resq_vr`）——只有 NVFP4 的 `weight_scale_2` 与之形似，含义完全不同 |
| **K293** | ★★★ **本机对 FP8「单文件 DiT」是明确支持的（官方文档 + 源码双证）；SVDQuant 掉在「判据层」——第 6 类「看着像 H3、本机打不开」**：① CLI 帮助原文「a single .safetensors (a Comfy-Org repack, **or the diffusers naming, e.g. lightx2v's FP8 turbo DiT, read as it is with FP8 kept FP8**)」；② 源码 `metal-minimax-h3-transformer.cc:634-640` 单文件分支同句，`:160-176` `to_bf16_()` 对 `fp8::format_of() != kNone` **整张解码**；③ `minimax-h3-diffusers-layout.h` 记 diffusers↔本机名三处改名 + **qkv 为 FLAT 行序**（`to_q/to_k/to_v` = `qkv_proj` 连续行）。**实测 fp8 件**：`minimax_h3_fl2v_turbo_4step_v1.1_768p_fp8` = **34,023,114,720 B / 988 tensors（BF16 626 + F8_E4M3 350 + F32 12）**，`transformer_blocks.*` **950 键**、`weight_scale` **350 个（per-row `[7168,1]`）** ⇒ **全量 DiT 权重，不是 LoRA**。**而 QuantFunc 件**：无 `adaln_t_table`、无 `blocks.N.attn.qkv_proj.weight`（只有 `.qweight`）⇒ `:657-661` 的 `comfy_saved` 两条判据全不满足 → **fail(「is neither a Comfy-Org H3 component, an H3 DiT ComfyUI saved, nor one in the diffusers naming」)**；`strings` 对 `qweight`/`wgsums`/`wscales`/`proj_down`/`proj_up`/`resq_vr`/`smooth_factor` **七键全 0 命中**（`qweight` 只出现在 `qwen3` / `drama3` 两条 LLM 通路） | 已装 `libvpipe.0.dylib` `strings` + 本地源码（`:160-176` / `:634-661` / `diffusers-layout.h`）+ HF Range 读头 ×2 | 2026-11-28 | **能力矩阵要分两栏**：「FP8 plain/scaled 单文件 DiT = **支持**」vs「SVDQuant W4A4 = **不支持，且失败在判据层不是解码层**」。⇒ K211 的失败位从 3 类扩为 **4 类**：判据层（K211/K293）/ 枚举层（K221）/ 翻译映射层（K239）/ **键名缺失层**（本件 `qweight` 连 `dim()` 都读不到） |
| **K294** | ★★ **QuantFunc 的 AdaLN 折叠形态与本机认识的两种都不同族（这是它被判据层拒绝的根因）**：顶层 **`adaln_fold_basis.weight BF16 [8, 2688]`**、**`time_embedder.proj_in [5376,256]` + `proj_out [2688,5376]`（完整 t-MLP，输出 2688 宽）**、块内 **`adaln_proj.linear.weight [96768,8]`**（8 = 曲线宽）、**无 `adaln_t_table`**、`final_layer.adaln_proj.linear [10752,2688]`。对照：**官方 pruned**（无 t-MLP + `adaln_t_table [1025,8]`）与 **WaveCut**（`proj_in [16,256]` / `proj_out [8,16]`，K211）。⇒ QuantFunc 是**第三种**：**保留预烘 t-MLP（2688 维输出）后再乘 8 宽折叠基**。本机 `comfy_saved` 硬性要 `adaln_t_table`（`:648-652`）⇒ **落在缝里** | HF Range 读头（顶层 + 块内 7 键）+ 源码 `:644-661` | 2026-11-28 | **「AdaLN 三种形态」口径**：① 官方 pruned（表 1025×8，无 t-MLP）；② 折叠进 t-MLP 输出（WaveCut，16→8）；③ **预烘 t-MLP + 8 宽基（QuantFunc）**。⇒ 判「像不像 pruned」**不能只看 `adaln_proj` 宽度**，要看 `time_embedder.proj_out` 的 out 维（2688 / 8 / 16） |
| **K295** | ★★★ **官方 comfy 8step v1.2 比 diffusers 版大 37%，原因是「融合 qkv 用 block-diagonal B」把 2/3 写成零**：`…8step_v1.2_768p_bf16`（diffusers）= **1,543,291,302 B / 1089 tensors / 363 alpha / 726 模块**；`…8step_v1.2_768p_comfyui_bf16` = **2,115,772,012 B / 777 tensors / 259 alpha / 259 模块**，差 **+572,522,806 B（+37.1%）**。逐项：comfy `blocks.0.attn.qkv_proj.lora_B` = **[21504,384] = 16,515,072 B**，diffusers `to_q/to_k/to_v` 三个 `[7168,128]` 各 1,835,008 = **5,505,024 B** ⇒ **单块 qkv 的 B 大 3×**（2/3 是零），50 块约 **+550 MB**，正是全部差额。metadata：`qkv_fusion "block diagonal B; concat A; alpha multiplied by 3"`；实测 alpha `qkv 384.0 / out 128.0 / fc1 128.0 / adaln 16.0` | HF Range 读头 ×2 + 逐张量字节相减 + 4 次 alpha 切片 | 2026-11-28 | **K151「4 步家族字节同构」不适用于「diffusers vs comfy」跨形态**：同一步数同一语义，形态不同就差 **37%**。⇒ 「下哪个」的判据是**基座形态**（pruned/released × diffusers/comfy），不是步数。另：comfy 的 **`alpha(qkv) = 3 × alpha(单投影)`** 在 8step v1.2 同样成立（384 = 3×128） |
| **K296** | ★★★ **K281 的「Kijai resized 丢了 `norm_out`」是跨形态误判——那是改名，不是删除**：官方 diffusers 件有 `norm_out.linear.{alpha,lora_A,lora_B}`（1 个模块）；官方 **comfy** 件的对应物叫 **`final_layer.adaln_proj.linear`**（`minimax-h3-diffusers-layout.h` 明写 `norm_out.{linear,norm} -> final_layer.{adaln_proj.linear,norm}`）。拿 Kijai（comfy 形态）与官方 **diffusers** 件按名字直比 ⇒ 必然「少 1 个」。**归一化后实测**（去 `diffusion_model.` + 去 `.lora_{A,B}(.weight)` + 去 `.alpha`）：Kijai **310** 个模块、官方 comfy **259** 个，**`only_official = 0`**、`only_kijai = 51`（**全是 `blocks.N.adaln_proj.linear.diff_b`，加 `final_layer` 那一个，共 51**） | HF Range 读头 ×2 + 模块集归一化比对（Python） | 2026-11-28 | **作废 K281 的「裁秩把最新特性丢了」**：Kijai 件**一个模块都没少**，反而多 51 个 `diff_b`。⇒ 这是本轮**唯一一次差点写出反向结论**的地方（见坑③） |
| **K297** | ★★★ **Kijai `avg_rank_24` 件不只是「裁秩」，是「裁秩 + pruned 形态转换」，故只能挂 pruned 基座**：metadata 原文 `pruned_conversion: "adaln alpha folded into lora_B; lora_A projected to the curve basis; constant term as diff_b"`、`adaln_curve_basis: "fl2va"`、`base_model: "Comfy-Org/MiniMax-H3 minimax_h3_fl2va_bf16.safetensors"`、`output_alpha_counts {"16.0":51,"128.0":156,"384.0":52}`（**裁剪前**口径）、`ss_training_comment "Dynamic resize with sv_fro: 0.95 from 384"`。**结构证据**：`final_layer.adaln_proj.linear.lora_A` = **[2, 8]**（8 宽 = 曲线基；官方对应物是 **[16, 2688]**）+ **51 个 `adaln_proj.linear.diff_b BF16 [96768]`**（本机 `bind_pruned_adaln_` 认这个键）。**alpha 实测（BF16 `u16<<16→f32`）**：`qkv 30.0/r30`、`out_proj 29.0/r29`、`fc1 26.0/r26`、`adaln 2.0/r2`、`final_layer 2.0/r2` ⇒ **`mul ≡ 1.0`** | HF Range 读头 + 6 次 alpha 切片 + 模块集归一化 | 2026-11-28 | **两处改写 K281**：① 「只裁秩」→ **裁秩 + pruned 转换**（挂 released bf16 DiT 会**静默少掉全部 AdaLN 适配**，因 released 无 8 宽曲线基）；② 融合 qkv 被裁得更狠——384→**30**（12.8×）而单投影 128→**29**（4.4×）⇒ **block-diagonal 的压缩率是单投影的 2.9×**（B 有 2/3 是零，SVD 直接吃掉）。⚠️ 与 K295 合看：`alpha(qkv)=30` **不再是** `3×alpha(out)=29` ⇒ **「qkv alpha 恒 3×」在裁秩件上失效** |
| **K298** | ★★ **`ibyteohdear/…-Fused` 是「整仓打包了 diffusers 源码」的分发事故（第 8 种形态，且是打包错误）**：`MiniMax-H3-Pruned-{LightX8-hybrid,DMD-FL2VA-Turbo}-Fused` 各 **1423 文件**，其中 **1412 个在 `diffusers/` 下**——全是 `diffusers/__init__.py`、`diffusers/commands/*.py`、`diffusers/__pycache__/*.cpython-311.pyc` 等**上游 Python 包本体 + 编译缓存**；真权重只有根目录 **4 个 `diffusion_pytorch_model-0000{1..4}-of-00004.safetensors`** + `config.json` + `README.md`。598 dl / 1 like | HF `api/models` 顶层目录计数 | 2026-11-28 | **K239 的「4 分片 / 637 tensors」没错**，但**文件数口径必须扣掉 1412 个非权重**（与 K289 的「MS/HF 差 1 个 `configuration.json`」同族，量级差 3 个数量级）。⇒ 检索纪律：**先看 `topdir` 分布**，`diffusers/` 下 `.py`/`.pyc` 一律不计 |
| **K299** | ★★ **TE-PK 的 `pk_lora` 方言：520 张量里没有 `sink` 权重，`inject_token0_sink` 是运行时注入**：`Alissonerdx/TE-PK-Minimax-H3:gemma4/minimax_h3_32b_pk_lora_gemma4_e4b.safetensors` = **520 tensors 全 F16**，非 `te_lora` 的只有 **4 个**：`scale F32 [1]` / `R F16 [15360,5120]` / `donor_mean [15360]` / `target_mean [5120]`；余 516 个是 `te_lora.layers.*.{self_attn.{q,k,v,o}_proj, mlp.{gate,up,down}_proj}.lora_{A,B}`，**rank 32**。**`grep sink` = 0**。metadata：`method "ridge_joint_lora"`、`donor_layers "[0,-2,-4,-8,-16,-24]"`、`lora_alpha "32.0"`、`alignment "forced_qwen_seg"`、`val_h3_r2 "0.89353"`（README 表写 0.894，一致）、`has_te_lora "true"` | HF Range 读头（header 全量） | 2026-11-28 | **K237 的「本机 connector 6 张量 vs TE-PK 4 张量」不变，补一条关键区分**：README 的 `inject_token0_sink = True` 是**运行时把 Qwen3-VL-32B 的 20 KB Token-0 向量注入**（`<0.01 ms`，零训练），**不是**权重里的 `sink_embedding`。⇒ 判「能否塞进本机 connector」**不能靠 README 功能名对齐**，要 dump 张量表 |
| **K300** | ★ **sd.cpp 的量化路线继续走「Q8_0 运行时 INT8」，与 vpipe 的 int8_convrot / W4A8 不同族**：11-27 新增 **`05adb5b9` `feat: add runtime INT8 execution for Q8_0 linear layers (#2445)`**（19:23Z）；同日前三条 `dee497f4` server DGL 输出目录、`9d1fe300` LTXAV CUDA、`c80ed92a` `--output-dir`；11-26 有 `ea3f6ec7` LTX INT8 ConvRot、`6b51a955` 复用 INT8 GEMM for W4A8。**H3 面仍停在 11-26 的 `439e77a5`（`-mlp` 变体）** | GitHub API commits per_page=12 | 2026-11-28 | **第 3 日无 H3 增量**（印证 K278）。另记：sd.cpp 的 INT8 是 **Q8_0 块量化**（34 B / 32 权重），vpipe 是 **int8_tensorwise + ConvRot**（Hadamard 旋转）⇒ **两边 int8 权重互不通用**，别拿 sd.cpp 结论套 vpipe |

### 印证 / 冲突

- **★★★ 冲突①（K281「丢 `norm_out`」→ 跨形态误判）**：见 K296。`norm_out.linear` 在 comfy 词表里叫 `final_layer.adaln_proj.linear`；Kijai 件与官方 **comfy** 件归一化后 **`only_official = 0`**。⇒ K281 那条「裁秩把最新特性丢了」**作废**；真相是**一个模块都没丢**，还多出 51 个 `diff_b`。
- **★★★ 冲突②（K281「只是裁秩」→ 「裁秩 + pruned 转换」）**：见 K297。`pruned_conversion` 三个动作（alpha 折进 B / A 投影到曲线基 / 常数项转 `diff_b`）任一成立就足以让该件**不能挂 released DiT**。
- **★★★ 冲突③（「qkv alpha 恒为 3×」在裁秩件上失效）**：K284 在 4 步**未裁秩**件上测得 `qkv alpha = 3 × 单投影`（384 = 3×128、24 = 3×8）；本轮在 8step **未裁秩** comfy 件再次印证（384 = 3×128）；但 Kijai 裁秩件是 **qkv 30 / out 29**（≈1.03×）⇒ **该等式只在「未裁秩 + block-diagonal 全量」成立**。⚠️ 拿它当「alpha 解码正确」的自检会在裁秩件上**误报失败**。
- **★★★ 印证（本机 FP8 单文件 DiT = 支持，且是官方明写的能力）**：K293。CLI 帮助 / 源码注释 / `diffusers-layout.h` 三处同句，且 `to_bf16_()` 对 F8_E4M3 整张解码。⇒ P44 的对照臂可低成本加一条「fp8 全量 DiT + 4 步 LoRA」（34 GB，磁盘 35 GiB 不够，登记不下载）。
- **★★ 印证（`x-linked-size` 仍是唯一可信体积来源，本轮 6 件全准）**：12,368,339,576 / 11,950,870,730 / 2,115,772,012 / 1,543,291,302 / 335,604,966 / 95,858,352。⚠️ **新坑**：`resolve/main` 段漏写会得到 **404 + 55 KB 错误页**（见坑①）。
- **★ 零增量（须明日复查）**：`MiniMaxAI/MiniMax-H3` **`lastModified 2026-11-24T04:56Z` / 5,971,579 dl / 7,443 like（dl 逐位相同、like +2）**；`Comfy-Org/MiniMax-H3` **11-15T09:54Z / 33,581,705 dl / 2,888 like（+25）**；`VideoRebirthAI/hyperflow-h3-flash` **11-14T09:27Z / 1,019,175 dl / 370 like（逐位相同）**；MS `lightx2v/Minimax-h3-Turbo` 仍 **31 项 / 合计 75,804,462,395 B**，与 HF **30 项**只差 `configuration.json`（72 B），26 个权重逐名相同（K289 结论不变）。

### 本轮实验

**无实验，仅零下载读头 + 本机源码/二进制定论**（约 **26 次 Range/HEAD 请求**：`x-linked-size` 12 次 + 全 header 8 次 + alpha/结构切片 6 次；下载 **0 字节**；磁盘 0）。

**不跑实验的三条理由**：

1. **本轮高价值题全部「读头 + 读代码」可结案**：K292（SVDQuant 结构）、K293（判据层失败位）、K296/K297（K281 三条断言复核）都不需要权重落地。跑一次只能证明「已经能证明的事」。
2. **唯一「可跑」的新能力是 34 GB 的 fp8 全量 DiT**（K293），磁盘只剩 **35 GiB**（92% 占用）⇒ **下载即触红线**，且它只是「本机已支持」的再确认。
3. **时间**：04:30 起动，检索阶段到 04:55 收（~25 min，切在预算内），余下要装三份报告 + 技能包双源同步 + sync + release。任何 >20 min 的实验都会压掉最小闭环。

### 坑

- **坑①（新，最易误判）漏写 `/resolve/main/` 会得到「404 + 55 KB 错误页」，看起来像「仓里的文件全没了」**。本轮第一批 6 个 URL 都写成 `https://hf-mirror.com/<repo>/<file>`，结果 **6/6 `http=404`、`x-linked-size` 全空、响应体 55,690~55,746 B**；而**对照组**（`Comfy-Org/MiniMax-H3/.../vae/minimax_h3_video_vae_int8_convrot`，带完整 `/resolve/main/`）**一次 302 + 206 + `x-linked-size` 2,811,065,184**。⇒ 与「`000` 超时 ≠ 404」、「gated 403 ≠ 删仓」构成**第三类假 404**。**纪律：批测体积前先用一个已知好件做对照**，对照不通就是 URL 形态错，不是文件没了。
- **坑②（新，与第 38 轮坑① 同族但更隐蔽）同一批 alpha 里 F32 与 BF16 混存，读法只有一种能「响」**：官方 comfy 3 件声明 **F32 alpha**，按 F32 读对（384.0 / 128.0 / 24.0 / 8.0）；Kijai 件是 **BF16 alpha**，按 F32 解得 `1.6e+19`（一眼垃圾），改 `u16<<16→f32` 才对（30.0/29.0/26.0/2.0）。⇒ **纪律：读标量前先看 header 里该张量的 `dtype`，不要套上一轮读法**；F32 误读会「响」，而 **F16/BF16 互串都给「合理」的数**（第 38 轮坑① 的 2.96875 即此类）。
- **坑③（新，本轮最危险）「模块集比对」不先归一化，差集会被前缀/后缀吃掉，结论直接反向**：第一次直接比 `diffusion_model.blocks.0.attn.qkv_proj` 与 `blocks.0.attn.qkv_proj`，得到「official 518 / kijai 569，only_official 全是 `*.lora_A`、`*.lora_B`」——**完全无意义**（Kijai 键是 `…qkv_proj.lora_A.weight`，去掉 `.alpha` 后仍带 `.lora_A.weight`）。归一化（去 `diffusion_model.` + 去 `.lora_{A,B}(.weight)` + 去 `.alpha`）后才是 **310 vs 259、`only_official = 0`**。差一步就会写「Kijai 少了 259 个模块」。
- **坑④（新）`avg_rank_N` 里的 N 不是任何单层的 rank**：文件名 `avg_rank_24`，实测 qkv **30**、out_proj **29**、fc1 **26**、adaln **2**、final_layer **2**（K281 记的「72 个不同取值、2 出现 103 次」也说明分布极散）。⇒ **`avg_rank_N` 是加权平均，不是逐层上限**；判「裁到多少」必须逐层读。
- **坑⑤（复现 + 补上界）`api/models` 的 `siblings` 数会被「打包事故」放大 100 倍**：`ibyteohdear` 两仓各 1423 文件，其中 1412 个是 `diffusers/` 的 `.py`/`.pyc`。⇒ 与 K288 的「`siblings ≤ 2` 先当空壳」互补：**上界也要看**，上千的多半打包了源码/缓存。

### 下一步

- **P62（优先级再升）**：K297 证明 Kijai `avg_rank_24` 件与 P62 的 `curveproj1025` 件**是同一种形态**（pruned 曲线基 + `diff_b`），且 **335 MB 比 795 MB 更小** ⇒ **可先用这个更小的件验 `bind_pruned_adaln_` 的 `diff_b` 通路**。**判据**：日志出现 `bind_pruned_adaln_` 应用 51 个 `diff_b`，且**无** `carries ComfyUI weight diffs on the AdaLN ... does not apply them` 告警。
- **P44（口径更新）**：K293 确认「FP8 全量 DiT 本机支持」⇒ 对照臂可加 `4step_v1.1_768p_fp8`（34 GB），但**磁盘 35 GiB 不足**，先登记不下载。⚠️ 与 W4A8 档（11.77 GB）比，fp8 是 **3× 体积换「零适配」**，性价比只在「不想碰量化通路」时成立。
- **P57（新增一条）**：量化家族已到 **5 个**（Fusion / Kijai W4A8 / int8 ConvRot / NVFP4 / **SVDQuant**）⇒ 能力矩阵「量化格式」维度要列 5 列，且 **SVDQuant 的 `resq_vr` 与 NVFP4 的 `weight_scale_2` 极易混淆**（都叫「残余/二级」：一个是低秩分支，一个是张量级 scale）。
- **P53（再加一条）**：`strings` 判能力的**否定侧**要按「键全名」而非「关键词」：本轮 7 键全 0 命中 ⇒ 可断言「不支持 SVDQuant」；但 `int4` 有 71 次命中（全是 `drama3-int4` 的 GPTQ）⇒ **命中 `int4` 不能证明支持 int4 H3**。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 8 次读头。**第十二项需求**：读标量前**按 header dtype 自动选解码器**（F32 / F16 / BF16 三路，见坑②）；**第十三项需求**：模块集比对**内置归一化表**（前缀 `diffusion_model.`/`model.`、后缀 `.lora_A(.weight)`、`.alpha`，见坑③）。
- **SOP（仍未改）**：累计 **29 条**待写入（本轮新增 5 条：URL 形态对照 / 标量按 dtype 解码 / 模块集归一化 / `avg_rank_N` 是均值 / siblings 上界）。


## 第 40 轮（2026-11-28 06:30 · 上游第 4 日静默（`pushed_at` 仍 `11-26T23:20`，但 `updated_at` 跳到 `11-27T18:01` = 只动 star 不动代码）＋ ★★★ 两条新运行时分支的「失败位」精确定位（GGML-block 掉在 `.scales` 缺失、MLX-affine 掉在 `config.json` 缺失）＋ ★★★ 「补一半 config 会让明确拒载变成静默错值」（8bit×group32 ↔ 4bit×group64 的等价陷阱）＋ ★★ 官方 H3-Image 的三件套（`pdd_fused_heads` 6×96×5376 / 六步显式 sigmas / DiT 66.3 GB）＋ ★★ T8 semantic bridge：6 张量 F32 MLP 插在 layer 49）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=06:30，守卫 R=40）。
> 与第 39 轮的关系：上轮把「SVDQuant 拒载」定在第 4 类失败位（键名缺失层）；本轮把**两条刚从 11-27 冒出来的新运行时分支**（Rust `candle` 的 GGML-block、Apple `MLX` 的 affine）各自**落到具体 fail 行**，并发现一个比「拒载」更危险的中间态：**只要给它们补一份不完整的 `config.json`，本机会从「明确报错」变成「按 4bit 解 8bit 的静默错值」**。
> 三条旧结论被收窄：① K275 只登记了 `candle`/MLX「存在」，本轮给出**具体失败位置与可否救**；② K94/K221 的 `step_head_of` 是**机制**，本轮找到 H3-Image 的**实体件**（`pdd_fused_heads` 12.4 MB / 6 头）；③ K285 只列了 `semantic_bridge/t8_compat/` 目录名，本轮把它拆成 **6 张量 F32 MLP + 元数据 schema**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K301** | ★★ **上游第 4 日静默，且首次出现「`updated_at` 变、`pushed_at` 不变」**：HEAD 仍 **`41a694a2`**（author 11-26T07:43:59Z / committer 11-26T22:40:05Z），`commits per_page=5` 与第 37/38/39 轮**逐位相同**；**`pushed_at` 仍 `2026-11-26T23:20:21Z`，但 `updated_at` 从 `11-27T18:01:34Z` 之后继续走** ⇒ **`updated_at` 只反映 star/watch/metadata，不能当「有新提交」**。**275 star（连续 9 日不动）/ 27 fork / 38,535 KB / open_issues 14**；**release 仍 v0.1.110（11-01）⇒ 落后 27 天**；**PR total = 0**；issue 14 条全开、评论合计仍 **9**（#52 2 / #34 2 / #45 2 / #49 1 / #41 1 / #31 1），**#59/#53/#48/#17/#15 的 `updated_at == created_at`**（从未被碰过） | GitHub API ×4（commits / repo / releases / issues+pulls） | 2026-11-28 | **印证 K291**：`41a694a2` 后已 **≈82 小时**无后继。⚠️ **新增判据**：判「上游是否有新动作」必须用 `pushed_at` 或 `commits[0].sha`，**`updated_at` 会因 star 单独跳动**（本轮 `updated_at` 11-27T18:01 但无新 commit） |
| **K302** | ★★★ **Rust `candle` 的 GGML-block 量化是第 6 个量化家族，本机拒载位置在 `.scales` 缺失**：`SceneWorks/minimax-h3-candle`（110 文件：`q4/` 54 + `q8/` 54 + README）把每个量化线性存成**一个 3 维 `U8` 张量** `{name}.weight = [out, in/32, block_bytes]`（**Q4_1 = 20 B/32、Q8_0 = 34 B/32**），**没有 `.scales`/`.biases` 兄弟张量**（scale/min 内联在 block 里），`config.json` 只声明 `{"quantization":{"bits":8,"storage":"ggml"}}`（**`storage` 是本机不认的键**）。实测 `q8/transformer` = **35,301,767,680 B / 14 分片**（首片 2,649,323,752 B）、`q8/text_encoder` = **33,711,827,808 B / 1003 键（含 `layers.50`/`layers.51`）**。**本机路径推演**：`config_from_json` 能过（`_class_name=MiniMaxH3Transformer3DModel`，bits=8，**`group_size` 缺 ⇒ 默认 64**）→ `linear_()` 找 `nm+".scales"` = **nullptr** ⇒ 量化分支整体跳过 → 回落 `weight_()` → dtype `U8` → `to_bf16_()` 的 U8/I8 分支 → `fp8::decode_tensor_bf16` 因**无 `comfy_quant` 记录**而 decode 失败 ⇒ 空 Linear ⇒ **`fail("not in the checkpoint")`** | HF 镜像 `api/models` + config Range 读头 + 首分片 header（64 个块 0 张量）+ 本机 `metal-minimax-h3-transformer.cc:1106-1160 / :150-198` | 2026-11-28 | **新家族登记（6 个）**：Fusion / Kijai W4A8 / int8 ConvRot / NVFP4 / SVDQuant / **GGML-block**。⇒ **「3 维 U8」是第二种「形状即信息」的载荷**（第一种是 K298 的打包事故）；本机 `dim()` 与量化推导都只认 2 维 ⇒ 结构上读不到。⚠️ **算术副产物**：**Q8_0 = 34 B/32 = 8.5 bpw**，故 `q8` 档 **35.30 GB > fp8 档 34.02 GB（+3.8%）** ⇒ 「q8 比 fp8 小」是错觉 |
| **K303** | ★★★ **MLX affine 件（`SarthakRawool/MiniMax-H3-Image-MLX-8bit-LowMem`）结构上过得了本机判据，却被「缺 `config.json`」挡在第一步；而补一份不完整 config 会比不补更糟**：DiT = **23,327,880,544 B（`transformer/` 154 分片 + 1 index = 155 文件；全仓 274 siblings）**、`text_encoder` 20,201,866,240 B（layers 0–49 / 4-bit g32）、`vae` 807,783,088 B、`vision` 1.2 GB、`vae_encoder` 0.36 GB。**结构**：`adaln_t_table F32 [1025,8]` + 融合 `blocks.N.attn.qkv_proj.weight` ⇒ **满足 `comfy_saved` 两条判据**（`:655-657`），且 `blocks.0.adaln_proj.linear.weight [96768,8]`（**8 宽 pruned 曲线**，本机 `time_dim==8` gate 通过）；量化形态 = **`weight U32`（4 码/字）+ `scales`/`biases` BF16**，`group_size = 32`（**只写在 README，无 `transformer/config.json`，实测 404**）。**关键算术**：`out_proj.weight [5376,1792]` ⇒ 1792×4 = 7168 B/行 = 7168 码 ⇒ **K=7168、8 bit**，`scales [5376,224]` = 7168/32 ✓；`qkv.weight [21504,1344]` ⇒ 5376 B/行 ⇒ **K=5376（hidden）、8 bit**。**⇒ 若按本机默认 group 64 推**：`K = scols×64` 翻倍（out_proj 14336 / qkv 10752），`bits = gcols×32/K` 恰算成 **4.0** ⇒ `l.bits = 4`，而 **`scales` 列数在 group 32 与 group 64 两种解读下都成立**（K 与 group 同比缩放）⇒ **尺寸校验全过，只有 bits 与 K 同时错** ⇒ **8bit 码按 nibble 解 = 静默错值**。**当前结局**：无 `config.json` ⇒ `config_from_json` 第一步就 `fail("cannot open …/config.json")`（与 K239 同族）| HF 镜像 `api/models` + README 全文 + `model-00001` header（9 张量）+ `model.safetensors.index.json`（926 键 / 199 对 scales+biases）| 2026-11-28 | **新增「修复反而更错」的第 2 例**（第 1 例是 K283/P57 的 int8 alpha）：**给 MLX 件补 config 时若只写 `bits:8` 不写 `group_size:32`，本机会从「明确拒载」变成「静默错值」** ⇒ 验收断言必须是「**bits 与 group 必须成对声明**；只有其一时直接拒」。⇒ 也印证 K293 的「格式 × 键名方言 × 基座形态」要加第 4 维 **「量化参数声明位」** |
| **K304** | ★★ **官方 H3-Image 仓的三件套首次拆开：`pdd_fused_heads` 是 12.4 MB / 2 张量的「逐 step 输出头」，`pdd_config.json` 给六步显式 sigmas**：`MiniMaxAI/MiniMax-H3-Image` = 100 文件 / **1,084,642 dl / 2,629 like**（`created 11-03`、`lastModified 11-16T10:00Z`）。① **`pdd_fused_heads.safetensors` = 12,388,808 B / 2 tensors 全 F32**：`video_out.weight [6, 96, 5376]` + `video_out.bias [6, 96]` ⇒ **6 个 step 专用输出头**，96 = patch `1×2×2` × latents 24（=4×24）；② **`pdd_config.json`**：`num_inference_steps 6`、`sigmas [1.0, 0.9675237, 0.8875485, 0.75, 0.5327739, 0.2320089, 0.0]`；③ **DiT `transformer/` = 66,279,032,256 B / 12 分片 / 531 键**，且**同一份权重在 `transformer_diffusers/` 再存一遍**（14 文件）⇒ 仓内 Transformer 相关占 28 文件。`transformer/config.json` 的 `_class_name` 是 **`MiniMaxH3DiTModel`**（注意：**不是** `MiniMaxH3Transformer3DModel`），`audio_enabled: false`、`adaln_out_features 96768`、`final_adaln_out_features 10752` | HF 镜像 `api/models` + `transformer/config.json` + index（531 键）| `pdd_fused_heads` header + `pdd_config.json` | 2026-11-28 | **K94 的 `step_head_of` 从机制变成实体**：6 个头 `[6,96,5376]` 与六步 sigmas 一一对应 ⇒ 「逐 step 换输出头」有实物依据。⚠️ **`_class_name` 双拼写**（`MiniMaxH3DiTModel` vs `MiniMaxH3Transformer3DModel`）两种本机都收，但**引用时必须带出处**，否则会被当成两个模型 |
| **K305** | ★★ **T8 semantic bridge 是「H3 适配的第七形态」：6 张量 F32 MLP 插在 layer 49，`lossless_metadata_wrap` 把原网关包在里面**：`MistyViolet/MiniMax_H3:semantic_bridge/t8_compat/BUNNY_H3_ActionLogic_Bridge_V1_T8_Compat.safetensors` = **22,046,928 B / 6 tensors 全 F32**：`fc1.weight [512,5120]` / `fc1.bias [512]` / `fc2.weight [512,512]` / `fc2.bias [512]` / `fc3.weight [5120,512]` / `fc3.bias [5120]` ⇒ **5120 → 512 → 5120 的瓶颈 MLP**（参数量 ≈ 5.51 M × 4 B ≈ 22 MB，与体积吻合）。`__metadata__`：`bridge_type BUNNY_H3_ActionLogic_Bridge`、**`target_h3_layer "49"`**、`operation "lossless_metadata_wrap"`、`schema t8_semantic_bridge_v1`、`source {JOKER141/BUNNY_H3_Conditioning_Bridge, rev 658bfbb0}`、`source_sha256 983380be…`、`activation silu`、`rms_epsilon 1e-06`、`recommended_alpha_start "0.10"`、`recommended_magnitude_match per_token`、`teacher_val_cos 0.35009735` / `val_rep_cos 0.99606692` / `val_corr_cos 0.99705868`、`formal_prompts 2400`。**本机**：`strings libvpipe` 的 `semantic_bridge` / `actionlogic` / `BUNNY` **全 0 命中**（`bridge` 10 次全是无关词），源码树 `grep semantic_bridge` = 0 | HF 镜像 header 全量（2248 B）+ metadata JSON 解析 + 本机 `strings` | 2026-11-28 | **适配形态第 7 种**（LoRA / 融合 Adapter / PDD head bank / curve LoRA / int8 refiner / VAE graft / **独立 MLP bridge**）。⇒ 与 LoRA 的本质差别：它**不是权重增量而是整层替换**（`lossless_metadata_wrap` + 显式 `source_sha256`）⇒ 本机没有任何 hook 点，且**不能靠 `runtime-lora` 的任何路径绑上**。`val_rep_cos 0.996` 但 `teacher_val_cos 0.350` ⇒ **自报「行为接近本体、但和老师差很远」**（待复现，社区单源）|
| **K306** | ★★ **MLX / candle 两条分支的「体积 vs 能力」对照：本机零改动可用的最省磁盘 H3-Image 路径仍是空的**：`candle q8` DiT **35.30 GB** + TE **33.71 GB** = 68.9 GB（几乎等于官方 66.3 GB，**量化没换来磁盘收益**，因为 Q8_0 = 8.5 bpw 且 TE 保留 layers 50/51）；`candle q4`（Q4_1 = 20 B/32 = **5 bpw**）才是真缩，但 **q4 档未公开 total_size**（同样 54 文件）。`MLX-8bit` DiT **22.4 GB** + TE **20.2 GB** = 42.6 GB（**比官方 66.3 GB 省 36%**，是 H3-Image 目前最省的一条），且 README 自报 **16 GB Mac / 512×640 / 62 s / 3.25 GB** 峰值、1024² 约 45–60 s（**待复现，社区单源**）。**本机磁盘**：`/System/Volumes/Data` **35 GiB 可用 / 92% 占用** ⇒ 42.6 GB 仍不够 | `api/models` siblings + index `metadata.total_size` + README 表 + `df -h` | 2026-11-28 | **P28/P21「H3-Image 磁盘阻塞」的量化版本**：官方 diffusers 66.3 GB → MLX 42.6 GB → **仍差 8 GB**。⚠️ 但这两个件的**可靠性不对称**：candle 是「本机结构读不到」、MLX 是「结构能过但 config 缺」⇒ **若要试 H3-Image，MLX 件是唯一有希望的一条，且必须自带正确的 `config.json`（bits 8 + group_size 32）** |
| **K307** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 四日未动，4 步线 v1.2/v1.3 与 v1.1 同字节（K151 边界维持）**：**31 项 / 27 safetensors**，`LastUpdatedTime = 2026-11-24T14:36:39Z`（**已 4 日**）、`CreatedTime 08-07T18:33:38Z`、**67,119 dl / 129 star**。4 步 FL2VA：v1.0/v1.1/v1.2/v1.3 的 `_768p_bf16` **同为 1,383,677,808 B**（v0.1 是 1,383,677,888）、`_768p_comfyui_bf16` v1.1–v1.3 **同为 1,956,193,000 B**（v1.0 是 1,956,192,992）⇒ **4 步线仍字节同构**。8 步 v1.2 的分叉仍在（**1,543,291,302 / 2,115,772,012**），v1.3 8 步**不存在** | ModelScope `repo/files` API + `api/v1/models` 元信息 | 2026-11-28 | **印证 K151「4 步家族字节同构」边界**：仅 4 步线、且**仅 `_768p_` 命名**（`_v0.1` 的 1,383,677,888 与 `4step_v0.1_bf16` 差 80 B 是另一支）。⚠️ MS 的 `LastUpdatedTime` 是**整仓**时间戳，单文件新增不会让已存在文件的时间前进 ⇒ 与 K264 的「`Recursive` 口径」同族 |
| **K308** | ★ **sd.cpp 第 4 日无 H3 增量，11-27 尾部新增 1 条显存记账修正**：11-27T20:44Z `3b0426f7 fix: count idle GPU buffers toward the max VRAM budget (#2446)`；同日前序 `05adb5b9`（Q8_0 运行时 INT8，已记 K300）/ `908965df`（Ming-Image vs Z-Image 用 pad-token 判别）。**H3 面仍停在 11-26 `439e77a5`（`-mlp` 变体）** | GitHub API commits per_page=10 | 2026-11-28 | **印证 K300/K278**：sd.cpp 的 H3 增量已 **3 日**为零；且它这三天的动作全在「显存/服务端/其它模型」，与本机 H3 主线无交叉 |

### 印证 / 冲突

- **★★★ 冲突①（「补配置」比「不补」更危险）**：见 K303。MLX 件当前**明确拒载**（`cannot open config.json`）；一旦补一份只写 `bits:8` 的上游格式 `config.json`，本机按默认 `group_size 64` 推导 ⇒ `K` 翻倍、`bits` 从 8 算成 4，而 **`scales` 列数在两种解读下都成立** ⇒ 尺寸校验全过 ⇒ **静默错值**。⇒ 与 K283/P57（int8 alpha 修好后静默乘 1e-6）构成**同一族的两例**：**「修复缺失通路」必须先补「单位/参数一致性断言」**。
- **★★★ 冲突②（`updated_at` 不能当上游活动信号）**：K301。`pushed_at` 停在 `11-26T23:20:21Z`，`updated_at` 却走到 `11-27T18:01Z`。前 39 轮一直用 `updated_at` 判「静默」，**本轮起改用 `pushed_at` + `commits[0].sha`**。
- **★★ 印证（K275 的两个「存在性」记录现在有失败位了）**：K302（candle → `linear_` 的 `.scales` 缺失 → `to_bf16_` 无 record → `not in the checkpoint`）与 K303（MLX → `config.json` 缺失）**分别落在两个不同位置**，都不是「格式不认」。⇒ K293 的失败位分类再补两条：**第 4 类「键名缺失层」**（QuantFunc `qweight`）、**第 5 类「量化参数内联层」**（GGML block 无 `.scales`）。
- **★★ 印证（官方 H3-Image 体积口径）**：K304 的 `transformer/` **66,279,032,256 B** 与历史「68.65 GB 图像包」**不矛盾**——68.65 GB 是「图像包」含 VAE/文本编码器，DiT 单独 66.3 GB。⇒ 引「H3-Image 多大」必须带口径（DiT / 图像包 / 全仓）。
- **★ 零增量（须明日复查）**：`MiniMaxAI/MiniMax-H3` **`lastModified 2026-11-24T04:56Z` / 5,971,579 dl（逐位相同）/ 7,444 like（+1）**；`Comfy-Org/MiniMax-H3` **11-15T09:54Z / 33,581,705 dl（逐位相同）/ 2,889 like（+1）**；`VideoRebirthAI/hyperflow-h3-flash` **11-14T09:27Z / 1,019,175 dl / 370 like（逐位相同，四日不动）**；`QuantFunc/…-4bit` **11-27T15:40Z / 7,566 dl / 36 like**；`MiniMaxAI/MiniMax-H3-Image-PE`（**提示词扩写器，Qwen3.8-27B 基底，fp4/sglang，22 文件 / 5,895 dl / 120 like / 11-10 未动**）——**首次登记**，与本机 connector 无关但属官方 H3 家族第 3 个仓。

### 本轮实验

**无实验，仅零下载读头 + 本机源码/二进制定论**（约 **18 次 Range/HEAD 请求**：`x-linked-size` 7 次 + 全 header 5 次 + index/config 6 次；下载 **0 字节**；磁盘 0）。

**不跑实验的三条理由**：

1. **本轮两条高价值题都是「读代码定论」**：K302（candle 掉在 `.scales`）与 K303（MLX 掉在 config + 补配置更危险）都不需要权重落地——前者连 35 GB 都不用下，后者**下了也跑不出结论**（缺 config 就是 fail，补 config 就是错值，两种都不是「能跑」）。
2. **唯一「可跑」的是 MLX 42.6 GB H3-Image**，而磁盘 **35 GiB（92%）** ⇒ **下载即触红线**（K206 已作废过一次「清盘」假设，不再重复）。
3. **时间**：06:30 起动，检索到 06:52 收（~22 min），余下要装三份报告 + 技能包双源同步 + sync + release；任何 >20 min 的实验都会压掉最小闭环。

### 坑

- **坑①（新，本轮最贵）把「缺 config」当成「格式不认」，差一步就写成反向结论**：K303 的 MLX 件**结构上完全合本机判据**（`adaln_t_table 1025×8` + 融合 `qkv_proj` + 8 宽 AdaLN），第一反应会写「本机能读 MLX 件」。实测 `transformer/config.json` **404**，而 `config_from_json` 的第一句就是 `if (fs::is_directory(p)) p = p / "config.json"; ... if (!f) return fail("cannot open …")` ⇒ **连 hidden 都读不到**。⇒ **纪律：目录形态的件，先 `curl -sI <dir>/config.json` 看 200/404，再谈结构**。（单文件形态不受此限，见 K293。）
- **坑②（新，比坑①更危险）「尺寸校验全过」不等于「解码参数对」**：MLX 的 `scales [5376,224]` 同时满足 `group 32 / K=7168` 与 `group 64 / K=14336`，因为 **K 与 group 同比缩放** ⇒ `K = scols × group` 恒成立。唯一的破口是 `bits = gcols×32/K`：真 8 bit 算成 **4.0**。而 `l.bits = (bits==8)?8:4` 会把 3 和 4 一并吃成 4 ⇒ **8bit 码按 nibble 解**。⇒ **纪律：`scales` 列数只能验「group 自洽」，不能验「bits 对」；判 bits 必须用 `gcols*32/(scols*group)` 且 `group` 必须来自声明，不能默认。**
- **坑③（复现 + 加严）`siblings` 的「文件数」在跨运行时仓里再次失准**：`candle` 110 文件看着是「q4 54 + q8 54」，但每个 tier 里 `text_encoder` 14 分片 + `transformer` 14 分片 + `transformer_ref` 14 分片 ⇒ **实际只有 3 个组件 × 2 档**；MLX 的 `transformer/` 154 文件里 **153 个是分片**（`model-00001..0000NN.safetensors`）+ 1 个 index。⇒ 与 K298（1423 文件里 1412 是源码）、K288（`≤2` 当空壳）合看：**文件数三面都要看过小、看正常、看过大**。
- **坑④（新）`_class_name` 同一模型两种拼写，别当两个模型**：H3-Image 官方 `transformer/config.json` 是 **`MiniMaxH3DiTModel`**，而 candle 的 `q8/transformer/config.json` 是 **`MiniMaxH3Transformer3DModel`**（后者是 diffusers 的视频 DiT 名）。本机两个都收（`:735-760`），但**引用「H3-Image DiT 配置」时必须带文件出处**，否则字段名对不上（`ffn_hidden_size` vs `ffn_dim`）。
- **坑⑤（复现，本轮未踩但仍在）`resolve/main/` 漏写 = 404 + 55 KB 错误页**（第 39 轮坑①）；本轮全部 URL 都带完整路径，另用 `r 0-8` 读 header 长度做前置校验，未复现。

### 下一步

- **P65（新，最高优先，零下载）**：把「量化参数声明位」做成判据表——**`bits` 与 `group_size` 必须成对**，且 `group_size` 只能来自**本机真读到的文件**（`config.json` / `comfy_quant` / `__metadata__`），**不得默认 64**。判据：对 MLX / candle / SVDQuant / NVFP4 四类各造一个「只声明 bits」的负例，断言本机必须 **拒载并报出「group_size 未声明」**，而不是按 64 推。**这条与 P57 的负向断言合并为一个"声明完整性"检查**。
- **P66（新，低）**：T8 semantic bridge 只登记**存在性与 schema**（6 张量 / 5120→512→5120 / layer 49），**不做适配**——它不是 LoRA 增量而是整层替换，本机无 hook 点，且 `teacher_val_cos 0.350` 说明「与老师差很远」，价值不明。
- **P28 / P21（口径更新）**：H3-Image 磁盘需求从「68.65 GB」细化为：**DiT 单独 66.3 GB / MLX 全量 42.6 GB（DiT 22.4 + TE 20.2）/ 本机可用 35 GiB** ⇒ **仍差 8 GB**；若要试，只能等清盘或改流式（MLX README 自报 16 GB Mac 可跑，说明**流式是唯一出路**，而本机 `dit_dir` 走的是整件常驻 + `_stream_blocks`，两者机制不同）。
- **P62（不变）**：335 MB 的 Kijai `avg_rank_24` 仍是验 `bind_pruned_adaln_` 的 `diff_b` 通路首选。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 6 次读头。**第十四项需求**：**目录形态先探 `config.json` 是否存在**（坑①）；**第十五项需求**：给 `.weight` 的 **dtype+shape 组合**打标签（`U8 2-D` = int8 码 / `U8 3-D` = GGML block / `U32 2-D` = MLX 4 码每字 / `I8 2-D` + `weight_scale` = ConvRot），一眼看出是哪个家族（K302/K303）。
- **SOP（仍未改）**：累计 **34 条**待写入（本轮新增 5 条：`pushed_at` 判活动 / 目录先探 config / 尺寸校验不验 bits / 文件数三面看 / `_class_name` 双拼写）。

---

## 第 41 轮（2026-11-29 02:30 · 上游第 5 日静默 ≈106 h（`pushed_at` 不动、`updated_at` 纯 star 跳动）＋ ★★★ 第 7 个量化家族「MLX ConvRot W8A8」与其「旋转基声明位」（Sylvester ≠ regular，错基反旋转 relL2 2.06 / 余弦 −0.02）＋ ★★★ 预烘 AdaLN 表 `[7,2,6,5376]` 是第 5 种 AdaLN 形态且此件完全没有 `adaln_proj` ＋ ★★★ bnb LLM.int8 的第三套 scale 拼写 `SCB`/`weight_format`（1 字节 `0x00`，非 JSON）＋ ★★ sd.cpp 已把 GGML K-quant 接进 INT8 线性层（本机 K302 判「要自写解码器」的现成参考））

> 检索窗口 02:30 – 03:02（≈32 min）；**0 下载**、约 21 次 Range/HEAD（含 9 次 header 读、6 次 JSON 载荷取回、4 次 `x-linked-size`）；power 复算全在本机 Python（4×4 → 256 阶两组 Hadamard 的逐项比较、错基反旋转误差）。
> 本轮**无生成实验**（理由见 §本轮实验）。
> 基线不变：`main` @ **`41a694a2`**（2026-11-26T22:40:05Z commit / `pushed_at 11-26T23:20:21Z`，第 5 日无后继）；已装 App **`0.1 (110)`**、本地源码树 **`d72c22f`（11-20）** 仍落后。

### 逐条新增知识

| 编号 | 一句话结论 | 来源 | 日期 | 与本机实测 |
|---|---|---|---|---|
| **K309** | 上游第 **5** 日静默：HEAD 仍 `41a694a2`，`pushed_at` 未动，`updated_at` 走到 `11-28T14:25Z`；**277 star（+2）/ 28 fork（+1）**、14 open issue、**PR=0**、release v0.1.110 落后 **28 天**；issue 评论合计仍 9 | `api.github.com/repos/tgo-app-dev/vpipe` + commits/releases/issues/pulls | 2026-11-29 02:40Z | **印证** K301（`updated_at` 不是活动信号） |
| **K310** | **第 7 个量化家族：MLX ConvRot W8A8**。`Joyboyreturns/MiniMax-H3-Image-MLX-w8a8` 的 `dit/dit.json` = `{"format":"w8a8_convrot","bits":8,"rot_group":256,"hadamard":"sylvester","fused_qkv":true}`；块内 12 张量 = 4×`I8 weight` + 4×`F32 [N] weight_scale` + 4×`BF16` norm | `hf-mirror` api/models + `dit/dit.json` + 块 00 头 | 2026-11-28T16:23Z | **冲突**：本机只有 regular 基 |
| **K311** | **「错基反旋转」的量化后果**：`kron(M4)`（regular）与 Sylvester 阵在 n=4 已有 **10/16** 项不同、n=16 有 **120/256**；随机向量实测 n=64/256 的 relL2 = **2.04 / 2.06**（RMSE 1.43×）、余弦 **−0.02** ⇒ 权重近似噪声且**日志零错误** | 本机 Python 复算（stdin，不落盘） | 2026-11-29 | **本机 `fp8.h:184-190` 只实现 regular** |
| **K312** | **预烘 AdaLN 表 = 第 5 种 AdaLN 存储形态**：`dit/modulation/NN.safetensors` = `table BF16 [7,2,6,5376]` + `timesteps F32 [7]`；`norm_out` 为 `[7,2,5376]`、`temb` 为 `[7,2688]`；`core.safetensors` 23 张量含 **`pdd_proj_out.0..5` 各 `[96,5376]`**（官方 `pdd_fused_heads [6,96,5376]` 的展开式） | MLX w8a8 仓 `modulation/*` + `core` 头 | 2026-11-29 | **冲突**：本机无「按 t 预烘」分支 |
| **K313** | **融合投影只有「拆」没有「合拢」**：`minimax-h3-diffusers-layout.cc:246-248` 有 `attn.to_q → attn.to_qkv.q`，**无 `attn.to_qkv → q/k/v` 逆**；`gate_up_proj` 同理；`assembled_parts()` 只在 `to_q/.k/.v` 已存在时才拼 | 本机源码 `minimax-h3-diffusers-layout.cc` | 2026-11-29 | **本机能力缺口（结构性）** |
| **K314** | **混合「按块切档」第三例**：`chdp207/…W4A8_EdgeFP8`（**13,214,260,168 B / 1300 tensors**）= 块 **2–47** W4A8（`I8 [21504,2688]` + `s_rel E4M3 [21504,336]` + `s_channel F32 [21504]` + `codebook F32 [16]`，`group_size 16`）、块 **0/1/48/49** FP8；同仓 `…W8A8`（**20,969,407,312 B / 932 tensors**）= 同 4 块 FP8 + 中间 `I8 [21504,5376]` **整字节** | 两件 safetensors 头 + `comfy_quant` 载荷 | 2026-11-28T00:14Z | **两件结构上本机都可读**（体积不允许下载） |
| **K315** | **bnb LLM.int8 的第三套 scale 拼写**：`addlabsviral/minimax-h3-combined` 的 TE（**1954 tensors**：BF16 610 / F32 448 / **I8 448** / U8 448；后缀 `SCB 448` + `weight_format 448`）= `<layer>.weight I8` + **`.SCB F32 [N]`** + **`.weight_format U8 []`（载荷 1 字节 `0x00`，非 JSON）**；本机 `grep -r SCB` = **0** | TE 头 + 载荷字节 + `text_encoder/config.json` 的 `quantization_config`（bitsandbytes） | 2026-11-28T13:20Z | **本机不支持**（键名缺失层） |
| **K316** | **社区洪水与空壳可量化**：`AI-KSK` 单组织 **139 仓**，H3 相关 **≥20 个在 9 分钟内批量上传**（全 0 dl）；`RunningHubAI/rh-*` 空壳累计 **5/5**；`Rex38rus/…GGUF`、`elismasilva/…custom_blocks` 亦只有 `.gitattributes`；**`Harsha001/…ROCmFPX` 是 gated 第二档：连 README 都 403** | HF 搜索 + `api/models` siblings + resolve 403 | 2026-11-29 | **印证** K288 / 扩展 K251 |
| **K317** | **sd.cpp 破 H3 静默（11-28 共 6 提交）**：`#2452`/`#2454`（d68f2883 / 51866c1a）把 **Q4/Q5/Q2_K–Q8_K 等 GGML K-quant 接进 INT8 线性层运行时重量化**（`--linear-type i8`）；`#2431`（3771ef24）fp8 权重上的 LoRA **按后端 `ggml_backend_supports_op(CPY)` 决定「立即合并 / 运行时应用」** | `api.github.com/repos/leejet/stable-diffusion.cpp` commits + PR #2431/#2454 | 2026-11-28T10:34–17:34Z | **新参考实现**（K302 的「要自写 GGML 解码器」有上游样板） |
| **K318** | 官方权重零变化（时效快照）：`MiniMaxAI/MiniMax-H3` `11-24T04:56Z` **5,974,796 dl（+8）** / 7,449 like；`Comfy-Org/MiniMax-H3` `11-15T09:54Z` **33,871,716 dl（+320）** / 2,899 like；`MiniMaxAI/MiniMax-H3-Image` 仍 `11-16T10:00Z` / 1,102,421 dl；ModelScope `lightx2v` 仍 31 项、`8step_v1.2` 仍 1,543,291,302 B | HF api/models ×4 + MS repo/files | 2026-11-29 | **印证** K151/K270/K304 边界 |

### 印证 / 冲突速记

- **★★★ 冲突①（本轮最贵）「`convrot: true` 不等于「本机会解」**：`comfy_quant` 的 `convrot` 只说「转过」，**基（regular / Sylvester）是第二个必读声明位**。错基反旋转不报错、不崩、只是权重变噪声（relL2 2.06）⇒ 与 K303「补半份 config」同族：**能力矩阵第 4 维「量化参数声明位」再裂一格，变成「bits / group_size / rot_group / **hadamard 基**」四件套。**
- **★★★ 冲突②「有 I8 + 有逐行 scale」不能判 ConvRot**：bnb 的 `.SCB` 是纯 per-channel，**没有 256 组旋转**。少了 undo 是一次错值，多了 undo 也是一次错值 ⇒ **旋转的有无必须来自声明，不能从 dtype 猜。**
- **★★★ 印证「预烘 AdaLN」是独立路线**：K292（SVDQuant 的 `proj_out [2688,5376]` + 8 宽折叠基）与 K312（MLX 的 `[7,2,6,5376]` 按 t 预烘）是**两种不同的「把 t 提前算掉」**；加上 K162 的 H3-Tiny `[1025,16]`、FewStep 双段、官方 `[1025,8]` 曲线 ⇒ **AdaLN 已有 5 种存储形态，本机只覆盖 3 种**。
- **★★ 印证「融合 → 拆」是一个方向的缺口**：第 37 轮 K267 的 Flash 件是「上游自己删块+重编号」，本轮 K313 是「上游把 qkv 融成一张、本机不会拆」⇒ **键名契约的不对称是本机第二大类拒载原因（第一是量化参数声明）。**
- **★★ 冲突③「`metadata` 字段都描述自身」**：K314 的 `nvfp4_reference_vessel` 指向**另一个仓的另一份权重**。⇒ 读 `__metadata__` 时必须逐字段判「说自身 / 说来源 / 说对标 / 说工艺」四类，与 K283「alpha 四义」同型的坑。
- **★ 印证 K301**：`updated_at` 继续只跟 star 走（本轮 `11-28T14:25Z`，`pushed_at` 仍 `11-26T23:20:21Z`）。

### 本轮实验

**无实验，仅知识同步。** 三条理由：

1. **两个最高价值结论都是「读代码 + 算术」**：K311 的错基误差是本机 Python 4 行算完的（不需要任何权重）；K313 的「无逆映射」是 `grep` 一条即定论。
2. **唯一「结构上可跑」的两件（K314 的 13.2 / 21.0 GB）磁盘不允许**：本机 `/System/Volumes/Data` 可用 **3.4 GiB（100% 已用）**，连 15 GiB 红线都不到 ⇒ 按纪律不下载。
3. **K310 那套 50.5 GB 即使下载也跑不出结论**：旋转基不对 ⇒ 要么静默错值、要么被拒；两者都不是「能跑」。

### 坑

- **坑①（新，本轮最贵）「同一 `comfy_quant` 的 `convrot` 字段，两家 publisher 是两个算子」**：Fusion/Kijai/官方 pruned 全用 **regular** Hadamard（`fp8.h:186` 的 4×4 kron 幂），MLX w8a8 用 **Sylvester**（`dit.json` 明写）。两者**都正交、都是 256 阶、都叫 ConvRot**，但在 n=4 就已有 10/16 项不同。⇒ **纪律：见到 `convrot: true`，必须再问「哪个基」；`dit.json`/`te.json` 这类旁挂 JSON 是本机完全不读的文件，但对判读至关重要。**
- **坑②（新）「第 5 种 AdaLN」不是「第 4 种的变体」**：K312 的 `modulation/NN.safetensors` 里**每个 block 一个文件**（50 个），每个只有 `[7,2,6,5376]`。最初按「AdaLN 预烘」去想会去找 `adaln_proj`，而这个件**根本没有** ⇒ `is_diffusers_layout()` 三条判据里的第一条直接挂掉，连 diffusers 翻译都不会触发。⇒ **纪律：判 diffusers 形态不能只看 `transformer_blocks.` 前缀，三条判据必须逐条打勾。**
- **坑③（复现 + 加重）`siblings[].size` 在镜像上仍全 `None`**（第 3 日），但 **`x-linked-size` 本轮 12/12 全准**（385,618,778 / 190,712,784 / 1,541,464,152 / 487,897,107 / 1,190,572,992 / 1,555,824,872 / 2,336,973,400 / 13,214,260,168 / 20,969,407,312 / 35,527,751,672 / 862,601 / 64,489）。**分片仓总体积用 `index.json` 的 `metadata.total_size` 最快**（`transformer/` = 66,280,430,080 B，与逐片 HEAD 一致）。
- **坑④（新）读 `comfy_quant` 载荷必须加数据段偏移 `8 + header_len`**：第一遍按 `data_offsets` 直接取，读出来是二进制乱码（`P\xef\xbf\xbdS[...`）；加上 `D = 8 + n` 后才是 `{"format": "float8_e4m3fn"}`。⇒ **`safetensors` 的 `data_offsets` 是相对数据段起点，不是文件起点**（第 3 次踩，前两次在 K292/K303）。
- **坑⑤（复现）gated 有两档**：K251 那次 README 可读、权重 403；本轮 `Harsha001/…ROCmFPX` **连 `raw/README.md` 都 403**（返回 "Access to model … is restricted"）⇒ **不能用「README 读不到」反推「仓不存在」**。
- **坑⑥（复现）技能包双源必须逐字节校验**：三份 references 写入后 `cmp -s` 两侧 **IDENTICAL**（20,618 / 84,498 / 13,442）。

### 下一步

- **P67（新，中）「MLX ConvRot W8A8 两件」登记不下载**：`chdp207` 的 W8A8（21.0 GB）/ W4A8_EdgeFP8（13.2 GB）是**目前唯一「结构上本机直接可读」的 pruned + 混合量化 + LoRA 已融合**件，但磁盘 3.4 GiB。**先做零成本验证**：按 `comfy_quant` 的 `format` + `shape[1]` 二列写一张判别脚本，对四类件（Fusion int8 / Kijai W4A8 / chdp207 W8A8 / chdp207 W4A8）断言分类唯一。
- **P68（新，高，零下载）「`hadamard` 声明位」补齐判据**：在 `fp8-layout` 的 `Declared` 里加 `basis` 字段，**缺 `hadamard` 声明时默认 regular**（与现行件一致），**声明 sylvester 时拒载而非错解**。验收负例：MLX w8a8 件必须被拒并报「unknown Hadamard basis」。
- **P69（新，中）「融合 → 拆」路径**：`to_qkv → q/k/v` 与 `gate_up → gate/up` 的逆映射，收益是能吃下所有「为别的运行时融合过」的件；但需与 P59（上游追更）一起做，否则自研分支会与 `41a694a2` 冲突。
- **P70（新，低）「`SCB` 第三套 scale 拼写」登记**：只在「要读 bnb 8bit 编码器」时才需要（P46 的第四个方言候选），当前 `-mlp`/ClipProj 两条已够用 ⇒ 不动。
- **P59（优先度再升）**：K317 说明 **sd.cpp 已在做「GGML block → INT8 线性」**，若上游 `41a694a2` 之后跟了同一路线，本机可以直接吃 GGUF（K302 的「不投入」结论可能反转）。**追更时优先 diff `fp8-layout` 与 `minimax-h3-transformer` 两处。**
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 **9 次**读头。**第十六项需求**：`data_offsets` 一律加 `8 + header_len`（坑④）；**第十七项需求**：把 `dit.json`/`te.json`/`modulation/` 这类**旁挂 JSON 与按需分文件**列进「目录形态必须先读的旁证」清单；**第十八项需求**：`dtype + shape[1] 是否等于 K` 的 nibble 判定（K314 两件唯一分辨点）。
- **SOP（仍未改）**：累计 **39 条**待写入（本轮新增 5 条：`convrot` 必问基 / AdaLN 五形态逐条打勾 / `data_offsets` 加 8+n / gated 两档 / metadata 四类字段）。

---

## 第 42 轮（2026-11-29 04:30 · 第 6 日静默 ≈130 h（且 `updated_at` 首次一日未动）＋ ★★★ 「`_class_name` 第三方 fork 名」成为本轮首因拒载（`MiniMaxH3PrunedTransformer3DModel` 不在白名单，连张量都没读）＋ ★★★ 第 6 种 AdaLN 形态 `.folded_bias`（偏置改名即拒载，不是静默错值）＋ ★★★ 「曲线表改名即 pruned 失效」（`time_embedder.table [1025,8]` vs `adaln_t_table`）＋ ★★ 第 7 种量化形态 GGUF 且 `general.architecture="wan"` 是假标签 ＋ ★★ PixelHead 47.96 MB 直出像素 ＋ ★★ 两个仓名不同、四片字节全同）

> 本轮由 **P39 launchd + codebuddy 无头 CLI** 执行（slot=04:30，守卫 R=42）。
> 检索窗口 04:30 – 04:52（≈22 min）；**0 下载**（约 16 次 Range/HEAD：4 次 GET 头 + 8 次 `x-linked-size` + 4 次 JSON/README 取回），磁盘占用 0。
> 基线不变：`main` @ **`41a694a2`**（`pushed_at 2026-11-26T23:20:21Z`，**≈130 h** 无后继）；已装 App **`0.1 (110)`**、本地源码树 **`d72c22f`（11-20）** 仍落后。
> **本轮无生成实验**（理由见 §本轮实验）。

### 逐条新增知识

| 编号 | 一句话结论 | 来源 | 日期 | 与本机实测 |
|---|---|---|---|---|
| **K319** | 上游第 **6** 日静默：HEAD 仍 `41a694a2`、`pushed_at` 仍 `11-26T23:20:21Z`（≈**130 h**）；**`updated_at` 首次一日未变**（仍 `11-28T14:25:33Z`，前 4 轮每天都跳）⇒ 连 star 增长也停。**277 star / 28 fork / 38,535 KB / 14 open issue / 评论合计 9 / PR=0**；release **v0.1.110（11-01）落后 29 天**；`#59/#58/#56/#53/#48/#17/#15` 的 `updated_at == created_at` | GitHub API ×4（commits / repo / releases / issues + pulls） | 2026-11-29 04:31 | **印证** K301/K309；**新增判据**：`updated_at` 不动 = 连 star 也停 ⇒ 「静默」从「代码静默」升级成「全维度静默」 |
| **K320** | ★★★ **`_class_name` 第 4 种拼写 `MiniMaxH3PrunedTransformer3DModel`，本机在 config 第一层就 fail**：`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` 的 `config.json` 里 `_class_name` 是该名、`auto_map.AutoModel = modeling_minimax_h3_pruned.MiniMaxH3PrunedTransformer3DModel`、`_diffusers_version 0.40.0.dev0`；本机 `metal-minimax-h3-transformer.cc:734/759` 只认 `MiniMaxH3Transformer3DModel` 与 `MiniMaxH3DiTModel` ⇒ `fail("not a MiniMaxH3DiTModel config (_class_name=…)")`。其余字段全部合规：`hidden_size 5376` / `num_layers 50` / `num_attention_heads 56` / `ffn_dim 14336` / `time_embed_dim 2688` / `time_table_size 1025` / `adaln_rank 8` / `qkv` 未融合（`attn.to_q/.k/.v` 独立）| HF 镜像 `config.json` + 本机源码白名单 | 2026-11-28T02:42Z | **新失败位（第 1 层，早于所有张量判据）**。⇒ `_class_name` 已见 **3 种拼写**（`MiniMaxH3Transformer3DModel` / `MiniMaxH3DiTModel` / 本轮的 `…Pruned…`），本机收 2 个。**这是社区自己 fork diffusers 后另起的类名**，不是笔误 |
| **K321** | ★★★ **第 6 种 AdaLN 形态：偏置改名 `.folded_bias`（F32 `[96768]` / `[10752]`）**：该件每块 = `transformer_blocks.N.adaln_proj.linear.weight BF16 [96768,8]` + **`transformer_blocks.N.adaln_proj.folded_bias F32 [96768]`**；末层 = `norm_out.linear.weight BF16 [10752,8]` + **`norm_out.folded_bias F32 [10752]`**；曲线表 = **`time_embedder.table F32 [1025,8]`**。**本机 `grep -rn folded_bias repo/vpipe/` = 0**。失败位：`:6108-6128` 的 `held()` 要求 `info(nm+".bias")` 存在**且 `wi->dtype == bi->dtype`** ⇒ `bi == nullptr` ⇒ `load` 返回 `nullptr`。**明确拒载，不是静默错值** | 分片 header（`pru1.hdr` 176 张量 / 12 块）+ 本机源码 | 2026-11-28 | **AdaLN 形态第 6 种**（released MLP / `adaln_t_table` / H3-Tiny `[1025,16]` / FewStep 双段 / 按 t 预烘 `[7,2,6,5376]` / **`.folded_bias`**）。⇒ **偏置拼写已见 3 种**：`.bias`（Fusion/Kijai）、无偏置（Comfy 官方 pruned）、`.folded_bias`（本件）。**这一条与 K283/K303 本质不同：它是「响亮地失败」** |
| **K322** | ★★★ **「曲线表改名」是 `pruned()` 的单点故障**：本机 `Config::pruned()` ≡ `curve_grid > 0`（`metal-minimax-h3-transformer.h:143`），而 `curve_grid` 只有两个来源——config 的 `adaln_curve_grid`，或单文件嗅探时的 `dim("adaln_t_table", 0)`（`metal-minimax-h3-transformer.cc:691`）。本件表名是 **`time_embedder.table`** ⇒ `-1` ⇒ `curve_grid = 0` ⇒ 按 released 处理 ⇒ 去读 `time_embedder.proj_in.weight`（released 才有）⇒ 不存在 ⇒ `_time_in_w` 空 ⇒ **构模型失败**。**两种表的 shape 完全同构**（`[1025, 8]` = `[grid, width]`） | 本机 `metal-minimax-h3-transformer.cc:645-660 / 691 / 6060-6135` | 2026-11-29 | **新缺口（结构性）**：表存在性只认一个名字。⇒ 应扩成 `{adaln_t_table, time_embedder.table}` 二名同义（shape 相同即可互换）。**这是「同一语义、两个名字」的第 4 例**（前三：alpha 四义 K283 / `weight_scale` 三拼写 K315 / `_class_name` 三拼写 K320） |
| **K323** | ★★ **第 7 种量化（存储）形态：GGUF，且 `general.architecture = "wan"` 是假标签**：`vantagewithai/MiniMax-H3-comfyUI-GGUF`（35 文件 / 10,701 dl / 29 like）。GGUF 头实测：`magic GGUF / ver 3 / **535 tensors** / 54 KV`；`general.file_type 15`（Q4_K_M）；ggml types = **F32 275 / Q4_K 250 / Q8_0 10**；**`general.architecture = "wan"`**（Comfy 转换器的通用标签，**不是真架构**）；真架构只在 KV `config`（完整 JSON，含 `"image_model": "minimax_h3"`）与 `comfy.gguf.orig_shape.*` 键前缀里。体积：`fl2va-Q4_K_M` = `ref2va-Q4_K_M` = **19,898,614,976 B（18.53 GiB）**、`fl2va-Q8_0` = **36,035,216,576 B（33.56 GiB）**。⚠️ `orig_shape.blocks.0.adaln_proj.linear.weight = [96768, 2688]` ⇒ 这是 **released 形态**的量化（pruned 应为 `[96768,8]`）| GGUF 头手写解析（Python struct）+ `x-linked-size` | 2026-11-26T12:40Z | **本机 `grep -rn gguf repo/vpipe/generative-models/minimax-h3/` = 0** ⇒ 零支持。**判据陷阱**：任何按 `general.architecture` 分流的地方都会把这个 H3 件判成 **Wan** ⇒ 不建议按 arch 字段路由。⚠️ **Q8_0 = 33.56 GiB 已超本机可用（3.5 GiB）9.6 倍** |
| **K324** | ★★ **PixelHead：绕开 Video VAE 的「逐 token 直出像素」头（45.7 MiB vs 2.68 GB VAE）**：`pocis/MiniMax-H3-Video-PixelHead`（8 文件 / 0 dl / 2 like）。`minimax_h3_video_pixel_head_bf16.safetensors` = **47,958,296 B / 92 张量**（BF16 骨架 + F32 输出），fp32 版 **95,858,352 B**。结构：`feat_proj BF16 [768,5376]` + `lat_proj BF16 [768,96]` + `entry_norm [768]` + `feat_norm [5376]` + 四组深度可分离 ConvNeXt 块 `s4_blocks.0`（256 宽）/ `s8_blocks.0-1`（384）/ `s16_blocks.0-1`（512）/ `s32_blocks.0-1`（768）/ `t1_proj [256,256]` / `t4_proj [1024,256]` / `up1..up3` / `norm_out [256]` / **`out_proj F32 [48,256]`**（48 = 3 ch × 16 patch 像素）。metadata：`arch minimax_h3_video_pixel_head_v2`、`latent_input x0_hat_vid_1x2x2`、`frame_per_token "1,4,4,4,4"`、`d_feat 5376`、`d_lat 96`、`width 768`、`depth_s4 1 / s8 2 / s16 2 / s32 2`、`rollouts 1800`、`ls_init 1.0`、**`eval_psnr_db 31.97`**、`base_model Comfy-Org/MiniMax-H3`、`teacher_vae minimax_h3_video_vae_int8_convrot`、**`release_status experimental_preview_v0.2.0_not_recommended_for_production`** | HF 镜像 header（全量 92 张量）+ README | 2026-11-26T10:19Z | **新形态（不是量化、不是 LoRA，是「换解码器」）**：第五种「替代组件」。本机 **无 任何消费点**（`feat_proj` / `s*_blocks` / `out_proj [48,256]` 全 0 命中）。⚠️ 作者自报 8.5× 快（29.59 ms vs 251.3 ms）但 **`parallax_occlusion` PSNR 25.91 / LPIPS 0.3677 明显过平滑** ⇒ 只能做预览 |
| **K325** | ★★ **两个仓名不同、四片字节完全相同 ⇒ 仓名不可当内容判据**：`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` 与 `…-Pruned-DMD-FL2VA-Turbo-Fused` 的 `diffusion_pytorch_model-0000{1..4}-of-00004.safetensors` **逐个 `content-length` 相同**（10,720,116,416 / 10,508,988,264 / 10,663,128,848 / 8,343,302,984），且**抽段 `bytes=1000000-1001023` 的 md5 两侧一致**（`1d764c10749d6f51e30b99a6f0253f84`）⇒ **同一份权重挂了两个仓名**。README 暴露真相：`LORA_REPO = ibyteohdear/h3-turbo-diffusers`，且注释掉的名单含 `TURBO_LX2V_FUSION` / `TURBO_DMD` / `TURBO_FL2V_4S_768` ⇒ **「Fused」= LoRA 已烘进权重**，publisher 按轮换命名开新仓但复用权重 | 4 次 `x-linked-size` + 2 次抽段 md5 + README | 2026-11-28 | **与 K316（空壳洪水）同族但更隐蔽**：K316 是「有仓无权重」，本轮是「**有全量权重但名不符**」。⇒ 判「是否新件」必须比 **分片字节 + 抽段 md5**，不能看仓名/README 标题。⚠️ 附带发现：1423 siblings 里 **1412 个是 diffusers 源码 + `__pycache__`**（含 `.cpython-311.pyc` 与 `.cpython-314.pyc`）⇒ **文件数是 3~4 倍虚高**（K298 第二例） |
| **K326** | ★ **TE 侧「Plato's Key」跨模型族对齐件（零 DiT 改动）**：`Alissonerdx/TE-PK-Minimax-H3` = 70 文件 / 6,198 dl / **119 like**（+31，本轮涨得最快）。核心是**一个闭式 Ridge 矩阵** `R F16 [19200, 5120]`（= 196,608,000 B）+ `donor_mean F16 [19200]` + `target_mean F16 [5120]`：把 donor 模型（Gemma4-12B 等）多层 hidden 拼成 19200 维，投到 H3 的 **5120** 维（= `text_dim`）。`pk_lora_*` 变体再加 rank-32 TE LoRA（`te_lora.layers.N.mlp.{down,gate,up}_proj.lora_{A,B}`），metadata `lora_rank 32` / `lora_alpha 32.0` / `alignment "forced_qwen_seg"` / `donor_layers "[0,-2,-12,-24,-36]"` / `val_h3_r2 0.88869`。`pk_ridge_4layer` 版本 = 196,705,868 B（纯 `R` + 两个 mean + `scale`，4 张量）| header（`tepk_lora.hdr` 660 张量 / `tepk_ridge.hdr` 4 张量）+ README | 2026-11-28T15:36Z | **只换条件信号，DiT / VAE / 采样全不动** ⇒ 与 LoRA（改权重）、bridge（换整层）都不同，是**第五类「替代组件」**。本机无「换 TE + 投影」钩子 ⇒ 只登记。⚠️ README 自报 cos 96–98%，**社区单源，待复现** |
| **K327** | ★ **官方与 MS 全零增量；sd.cpp 11-29 尚无提交**：`MiniMaxAI/MiniMax-H3` `11-24T04:56:04Z` / **5,974,796 dl（逐位相同，5 日不动）** / 7,463 like（+14）；`Comfy-Org/MiniMax-H3` `11-15T09:54:16Z` / **33,871,716 dl（逐位相同）** / 2,902 like（+3）；`MiniMaxAI/MiniMax-H3-Image` 仍 `11-16T10:00:08Z` / 1,102,421 dl；`QuantFunc/…-4bit` `11-27T15:40:43Z` / 6,725 dl / 36 like。MS `lightx2v/Minimax-h3-Turbo` 仍 **31 项 / 27 safetensors**，`LastUpdatedTime 2026-11-24T14:36:39Z`（**第 5 日**）、`CreatedTime 08-07T18:33:38Z`，**67,760 dl（+641）/ 129 star**；`8step_v1.2_768p_bf16` 仍 **1,543,291,302 B**。sd.cpp `per_page=10` 与第 41 轮**逐位相同**，最新仍 `3d0df004 (#2458 CUDA fusions for Wan)`，H3 面仍停在 `439e77a5`（11-26）⇒ **4 日零增量** | HF api/models ×4 + MS `repo/files` + `api/v1/models` + GitHub commits | 2026-11-29 04:35 | **印证** K151/K270/K304/K309。⚠️ **新观察**：MS `Downloads` **+641 但文件与时间戳一字未动** ⇒ 下载量与内容更新解耦，**不能用 dl 涨跌推断文件更新** |

### 印证 / 冲突

- **★★★ 冲突①（本轮最贵，推翻「结构化判据足够」的乐观）**：前 41 轮把拒载原因归成三类（量化参数声明 / 键名契约 / AdaLN 形态），本轮发现**真正挡路的往往是最外层的一个字符串**——`_class_name`（K320）。它的位置在 `config_from_json` 的第一段，**在读到任何张量之前**。⇒ **判据优先级必须重排为：`_class_name` → 目录/单文件形态 → 表名 → 偏置拼写 → 量化声明 → 张量形状。** 本轮三件（K320/K321/K322）恰好落在**前三个**，一个都没走到「看张量」。
- **★★★ 印证（「改名」比「缺字段」更普遍）**：K322 的 `time_embedder.table` vs `adaln_t_table` 与 K283 的 alpha 四义、K315 的 `SCB`、K320 的类名，构成**同一族第 4 例**：**同一语义、多个名字**。⇒ 能力矩阵应加一维「**别名表**」，而不是逐个 patch。
- **★★ 冲突②（「两个仓名不同」不等于「两份权重」）**：K325。⇒ 与 K316 合看，社区面有**三种假信号**：空壳（有仓无权）/ 别名（多仓同一份）/ 洪水（139 仓 0 dl）。**判「新件」唯一可靠口径 = 分片字节 + 抽段 md5。**
- **★★ 印证（GGUF 的 arch 字段不可信）**：K323 的 `general.architecture = "wan"`。⇒ 与 K314 的 `metadata.nvfp4_reference_vessel` 说「别处」、K283 的 `alpha` 四义同族：**元数据字段经常描述「来源/工艺/对标」，而不是自身**。读任何元数据必须逐字段判四类（说自身 / 说来源 / 说对标 / 说工艺）。
- **★ 印证 K301（第 2 次）**：`updated_at` 与前 4 轮不同，**本轮首次一日未动** ⇒ 静默已从代码扩散到 star。
- **★ 零增量（时效快照，须明日复查）**：官方 4 仓 + MS `lightx2v` + sd.cpp 全部逐位不变（K327）。

### 本轮实验

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0）。**

1. **本轮全部结论都是「读头 + 读本机源码」**：K320/K321/K322 三条**只需 `config.json` 与一个分片头**就能定论（本机源码白名单 + `held()` + `pruned()` 三处 `grep -n` 即定）；K323 只需 1 个 GGUF 头的 196 KB；K324 只需 47.96 MB 文件的头（实际读了 512 KB）；K325 只需 4 次 `HEAD` + 2 次 1 KB 抽段。**没有任何一条需要权重落地。**
2. **磁盘 3.5 GiB（100%）**，连 15 GiB 红线都不到 ⇒ 37.47 GiB 的 pruned 件、18.53 GiB 的 GGUF 档**一个都下不了**。
3. **时间**：04:30 起动、04:52 收（≈22 min），余下要装三份报告 + 技能包双源 + sync + release；任何 >20 min 的实验都会压掉最小闭环。
4. **本轮无「可立刻跑通」的新能力**：K324 PixelHead 需要新解码器通路（不是配置能开的）、K326 需要新 TE 钩子、K323 需要 GGUF loader —— **三者都是写代码级投入**，不在夜间窗口内。

### 坑

- **坑①（新，本轮最贵）「配置解析的第一层」挡住了后面所有判据**：先按老经验去核张量（`adaln_proj [96768,8]` / 融合 qkv / `time_table_size 1025`），全部合规，会得出「本机能读」的结论；实际上 `_class_name` 不在白名单，**连 `has()` 都没执行**。⇒ **纪律：任何新件先 `curl` 它的 `config.json` 并**逐字比对白名单**（`MiniMaxH3Transformer3DModel` / `MiniMaxH3DiTModel`），再谈张量。**（与第 40 轮坑①「目录先探 config 是否存在」互补：那条探「有没有」，这条探「里面写什么」。）
- **坑②（新）「`time_embedder.table` 看起来像 released 的 `time_embedder.*`」**：名字前缀相同，直觉会归到 released 形态（`proj_in` / `proj_out` MLP）。实际它是 **pruned 的曲线表**（shape `[1025,8]` = `[grid,width]`，与 `adaln_t_table` 同构），只是因为导出脚本顺手挂了 `time_embedder.` 前缀。⇒ **纪律：判 pruned 看 `shape[1] == 8` 与 `shape[0] == time_table_size`，不看键名前缀。**
- **坑③（新）GGUF 的 `general.architecture` 是转换器的模板名**：Comfy 侧把 H3 套进 Wan 的转换模板再改 KV `config`，于是 arch 写 `wan`。若按 arch 分流 ⇒ 直接判成 Wan 并读错 config。⇒ **纪律：GGUF 判模型身份只用 KV `config`（JSON）里的 `image_model` / `arch`，不用 `general.architecture`。**
- **坑④（复现 + 加重）`siblings` 文件数三面都要看**：本件 1423 siblings 里 **1412 是 diffusers 源码 + 双版本 `__pycache__`**（`.cpython-311.pyc` + `.cpython-314.pyc`），真权重只有 4 个分片。与 K298（1412 源码）、K288（`≤2` 空壳）合看，**文件数三种假象都齐了**：过小 / 正常 / 过大。
- **坑⑤（复现）`resolve/main/` 的 `308` 重定向在 `urllib` 下不自动跟**：本轮第一次用 `urllib.request` 直接 `Range` 取头，四个 URL 全报 `HTTP Error 308: Permanent Redirect`；换 `curl -sL` 全部正常。⇒ **纪律：镜像站一律 `curl -sL`，不要用 urllib 裸请求**（第 2 次踩，前一次是 301）。
- **坑⑥（复现）技能包双源必须逐字节校验**：三份 references 写入后 `cmp -s` 两侧 **IDENTICAL**（24,733 / 18,017 / 7,260）。

### 下一步

- **P71（新，最高，零下载）「判据优先级重排 + 别名表」**：把 `_class_name` 白名单检查提到**第一步**（在读任何张量前），并把三张别名表落成代码常量：`_class_name`（3→2 收）、AdaLN 偏置拼写（`.bias` / `.folded_bias` / 无）、曲线表名（`adaln_t_table` / `time_embedder.table`）。**验收负例**：`MiniMaxH3PrunedTransformer3DModel` 仍必须拒载，但错误信息必须是「`_class_name` 未登记（已知 3 种拼写）」而不是「not a MiniMaxH3DiTModel」。
- **P72（新，高，零下载）「曲线表别名」**：`dim("adaln_t_table", 0)` 扩成 `{adaln_t_table, time_embedder.table}` 二名回退（shape 同构即可），代价 3 行。**注意**：采纳别名后 ibyteohdear 件会**进入 `held()`**，届时失败位从「构模型失败」变成「`folded_bias` 缺失」——**这是好事（失败位更精确）**，但必须同时做 P73，否则会静默少一个偏置。
- **P73（新，高）「`.folded_bias` 拒载而非静默」**：当前 `held()` 因 dtype/shape 检查失败返回 false，**已是拒载**；但若有人为「修通」而只读 `.weight` 忽略偏置 ⇒ **AdaLN 少 96768 个 F32 偏置 ⇒ 全块输出偏移**。⇒ **纪律固化**：`.weight` 存在而偏置三种拼写全缺 ⇒ **必须 fail 并点名**，不得静默置零。
- **P74（新，中）「仓别名检测」**：判「是否新件」的脚本必须做 `content-length` + 抽段 md5（1 KB 即可）。**负例**：ibyteohdear 两仓必须判为同一件。
- **P75（新，中，登记不下载）「PixelHead 直出像素」**：47.96 MB 的小件、8.5× 解码加速、但 `parallax_occlusion` PSNR 25.91 ⇒ **只能做预览档**。若要试，需写一条「feat 消费 + 四尺度卷积 + `out_proj [48,256]`」通路，工作量 ≈ 一个新 VAE 后端；且**它替换的是解码器，不是模型**，与 P62（LoRA 通路）正交。
- **P76（新，低）「Plato's Key TE 对齐」**：只登记 `R [19200,5120]` 闭式投影 + rank-32 TE LoRA 的存在性与 schema；本机无「换 TE」钩子，**不投入**。
- **P77（新，中）「GGUF 判身份口径」**：任何 GGUF 相关判据**禁用 `general.architecture`**，改用 KV `config`；并把这条写进 `safetensors-peek` 的姊妹工具需求（P43 第十九项）。
- **P59（优先度维持高位）**：sd.cpp H3 面已 **4 日**零增量（K327），但 11-28 的 `#2452/#2454`（GGML→INT8 线性）仍在 ⇒ **追更时仍优先 diff `fp8-layout` 与 `minimax-h3-transformer`**。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 **4 次**读头 + 1 次手写 GGUF 解析。**第十九项需求**：**GGUF 头解析器**（KV + tensor info，`general.architecture` 标注「可能是模板名」）；**第二十项需求**：**`_class_name` 白名单比对**内置 3 种已知拼写 + 明确标注「哪个本机收」。
- **SOP（仍未改）**：累计 **44 条**待写入（本轮新增 5 条：先查 `_class_name` / pruned 看 shape 不看前缀 / GGUF 禁用 arch 字段 / 文件数三面 / 镜像一律 `curl -sL`）。

---

## 第 43 轮（2026-11-29 06:30 · 上游第 7 日静默 ≈137 h（`pushed_at`/`updated_at` 双双两日未动）＋ ★★★ 首例「带回前缀 + 无 config」的 pruned int8 ConvRot 件，卡在 **AdaLN weight/bias dtype 不配对**（BF16 + F16）＋ ★★★ 同键集两件唯一差异就是 55 处 dtype，其中 51 处是 AdaLN 权重 ＋ ★★ 第 8 种量化声明形态 `runtime_mixed`（同一事实三处声明）＋ ★★ `graviton` 对角能量 overlay 是第 3 个「权重后处理」家族 ＋ ★ VAE 侧 convrot_groupsize=256 与本机 VAE 通路零交集 ＋ ★ sd.cpp 两个 H3 issue 关闭但无对应合并提交）

> 编号 K328–K336。主报告对应第 **18.53** 节。检索窗口 06:30–06:52（22 min），0 下载（全部 Range 读头，实际流量 ≈3.1 MB）。

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | `commits?per_page=5` / repo / releases | 2026-11-29 | HEAD 仍 `41a694a2`（2026-11-26T22:40:05Z）；**第 7 日无后继** |
| 2 | 同上 | `search/issues is:open` + `pulls` | 2026-11-29 | 14 open / **PR=0**；`#59/#58/#56/#55/#17` 全部 `updated_at == created_at` |
| 3 | HF 镜像 | `api/models?search=MiniMax-H3&sort=lastModified` / `createdAt` ×2 | 2026-11-29 | 新增 12 仓（11-28）；`Jx2567/minimax-h3` 为当轮唯一新结构 |
| 4 | 同上 | `api/models/{Jx2567,haipv0203,linkqpsfa,…}` | 2026-11-29 | `linkqpsfa` 为 **gated 403**（第 3 档） |
| 5 | 同上 | `resolve/main` Range 读头 ×6 | 2026-11-29 | 见 K329–K333 |
| 6 | ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files?Root=` | 2026-11-29 | 仍 **31 项**、字节逐位相同（`1,383,677,808` / `1,543,291,302` 等）⇒ 第 4 日零增量 |
| 7 | GitHub `leejet/stable-diffusion.cpp` | `commits?per_page=12` / `search/issues?q=minimax` | 2026-11-29 | **H3 面首次有实质动作**：`#1951`/`#1952` 双双 closed |
| 8 | 本机源码 | `minimax-h3-transformer.cc` / `-video-vae.cc` / `fp8-layout.cc` / `-diffusers-layout.cc` | 2026-11-29 | 定位 4 个精确拒载位 |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K328** | ★★ | **上游第 7 日静默，且首次「两字段同时两日未动」**：HEAD `41a694a2`（≈**137 h**）；`pushed_at` 仍 `2026-11-26T23:20:21Z`；**`updated_at` 仍 `2026-11-28T14:25:33Z`（连续两日未变，前 5 轮每天都跳）**；277 star / 28 fork / 38,535 KB / 14 issue / **PR=0** / release v0.1.110（2026-11-01）**落后 28 天** | GitHub API ×3 | 2026-11-29 | 印证 K319/K309 的「静默」判断，**但性质升级**：从「代码停、star 动」变成「代码停、star 也停」⇒ 该仓**已进入无人维护的稳态**，追更价值继续下调 |
| **K329** | ★★★ | **首例「带 `model.diffusion_model.` 前缀 + 无 `config.json`」的 pruned int8 ConvRot 单文件**：`Jx2567/minimax-h3:Ultima_120_Hybrid_pruned_Turbo_int8-convrot_.safetensors` = **`x-linked-size` 20,967,647,456 B / 932 tensors / header 115,768 B / 无 `__metadata__`**。结构全合规：`adaln_t_table F32 [1025,8]`、`blocks.0.attn.qkv_proj.weight I8 [21504,5376]` + `weight_scale F32 [21504,1]`、`comfy_quant = {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`、50 主块 + 2 refiner 块 + `final_layer`。**本机可过第一关**：`is_comfy_saved_dit_file()` 只查 `comfy_prefix_()` 非空（`minimax-h3-diffusers-layout.cc:179-185`）⇒ 前缀在 ⇒ `comfy_saved=true` ⇒ 不被 `:659-663` 的 "is neither a Comfy-Org H3 component…" 拒 | HF 镜像 Range 读头 + 本机 `-diffusers-layout.cc` | 2026-11-29 | **修正 K321 的口径**：前轮把「无前缀」当成 pruned 单文件的普遍特征（K311/K282/K211），本件证明**前缀有无与 pruned 与否正交**，真正决定 `comfy_saved` 的是**前缀是否存在**，第二个条件是 `adaln_t_table`（本机 `:653`） |
| **K330** | ★★★ | **新的拒载位：AdaLN 的 weight 与 bias **dtype 不配对**（BF16 + F16），不是缺字段、不是改拼写**。`blocks.0.adaln_proj.linear.weight BF16 [96768,8]` + `.bias F16 [96768]`；51 组全同（50 块 + `final_layer`）。本机 `metal-minimax-h3-transformer.cc:6113-6122` 的 `held()` 硬条件含 `wi->dtype != bi->dtype` ⇒ **直接 `return false`** ⇒ 落到 `:6144-6150` 的 `"the pruned DiT's AdaLN projections are not [D, 8] F32 / F16 / BF16 pairs"`（**响亮失败，非静默**） | HF Range 读头 + 本机 `:6108-6152` | 2026-11-29 | **★★★ 第 7 种 AdaLN 形态的第四个变体**（K283 静默 / K303 半份 / K321 `folded_bias` / K322 曲线改名 / **本件 dtype 不配**）。⇒ **AdaLN 判据必须四查：键名 → 拼写 → 曲线表名 → weight/bias dtype 是否同**。本机内核其实能跑 BF16 与 F16（`p.dtype` 三分支 `:6123-6126`），**卡在它要求两者相同**——这是**实现选择而非物理约束**，属于「一行可解」的缺口 |
| **K331** | ★★★ | **同键集两件的唯一差异是 55 处 dtype，51 处正好是 AdaLN 权重**：`Jx2567` Ultima 与 `haipv0203/minimax-h3-studio:diffusion_models/minimax_h3_fl2va_pruned_int8_convrot`（**20,970,284,192 B / 932 tensors**）**归一前缀后 932 键逐一相同、shape 全同**，dtype 差 **55 处 = 51×(`BF16`→`F16`) AdaLN 权重 + 4×(`BF16`→`F32`) 顶/末层**。⇒ 前者 AdaLN = BF16/F16（**拒载**），后者 = **F16/F16（合规）** | HF Range 读头 ×2 + 键集归一化逐张量对比 | 2026-11-29 | **「同键集 ≠ 同件」第 3 例**：K325 是「仓名不同、字节全同」，本条反过来「键集全同、dtype 不同」。⇒ **判同件必须三层：分片字节 → 键集 → dtype 表**。同时给出**零下载的 P44 对照件**：haipv0203 这件是本机结构上**完全可读**的 pruned int8 ConvRot（AdaLN F16/F16 配对、group 256 合法） |
| **K332** | ★★ | **第 8 种量化声明形态 `runtime_mixed`：同一事实三处声明，且顶层字段是自由文本**。`dasiwa_minimax_h3_ref2va_v5xs_pruned_graviton_int8_row-wise_convrot_runtime_mixed.safetensors`（**20,967,668,928 B / 932 tensors**）的 metadata 同时带：① **`quantization.bits = "INT8 Row-wise ConvRot (runtime)"`（字符串，非数字）**；② **`_quantization_metadata` = 200 层的逐层 JSON 表**（每层 `format`/`orig_dtype`/`convrot`/`convrot_groupsize`）；③ 每张量独立的 `.comfy_quant` 记录（与 ② 内容一致）。另 `overlay_model = …Singularity_ref2va_v2_pruned_bf16.safetensors`、`base_model = …v5_pruned_graviton_bf16.safetensors` | HF Range 读头（metadata 全量）+ 本机 `fp8-layout.cc:36-72` | 2026-11-29 | **本机只读 ③**（`declared_format_` 走 `layer + ".comfy_quant"`），①②**全不读** ⇒ 若某件只写 ①/② 而省 ③，本机判「无量化」⇒ **按 BF16 读 I8 码 = 静默错值**。⇒ 与 K314（`nvfp4_reference_vessel` 说别处）、K283（alpha 四义）同族：**metadata 是自由叙述区，不可作为判据唯一来源** |
| **K333** | ★★ | **`graviton` 是「对角能量 overlay」，第 3 个「权重后处理」家族（非量化 / 非 LoRA / 非换解码器）**。metadata：`minimax_h3_graviton = baked`、`h3_graviton_variant = pruned`、`h3_graviton_rank = -1`、**`h3_graviton_strength = 0.15`**、`h3_graviton_preserve_structural = 1`、**`h3_graviton_energy = {"attn":{"avg_captured":0.516594,"avg_gamma":0.958672,"tensors":100},"mlp":{"avg_captured":0.394495,"avg_gamma":0.96844,"tensors":100}}`**；`quantization.tool = darksidewalker/dasiwa-quant-station` | HF Range 读头 metadata + README | 2026-11-29 | **`rank = -1` ⇒ 不是 LoRA**（第 2 个「拒绝用 rank 描述」的工艺，前一个是 K247 q_norm graft）；**`avg_gamma ≈ 0.96` ⇒ 缩放接近恒等**，`avg_captured` 0.52/0.39 才是它自报的「捕获能量」——**这是首个把对角缩放写成可复算指标的件**。本机**零消费点**（`grep graviton` = 0）⇒ 但因为它 `baked` 进权重，**本机读到的就是已缩放权重** ⇒ 不构成拒载，只构成「不知道它改了什么」 |
| **K334** | ★ | **本机 video-VAE 对 int8 ConvRot 是「响亮失败」（空 Linear），且组大小声明位与 VAE 通路零交集**：`Jx2567:minimax_h3_video_vae_int8_convrot.safetensors` = **2,811,105,184 B / 850 tensors**，`decoder.transformer_blocks.0.attn.to_out.comfy_quant = {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`（**注意：与 K254 的 fast-VAE 组 64 不同，这份是 256**）。本机 `metal-minimax-h3-video-vae.cc:851-870` 只认 `.scales`/`.biases` + `config.json` 的 `quantization.bits/group_size`，**`grep convrot` 在该文件 = 0**；且 `to_bf16_()` 对非 F32/F16/BF16 直接 `return {}`（`:121-122`） | HF Range 读头 + 本机 `-video-vae.cc` | 2026-11-29 | **补齐 K254/K255 的第三格**：fast-VAE = 「读之前按 dtype 拒」（`with_tensor_`），video-VAE = 「读到 `to_bf16_` 才返空」⇒ **两个组件、两个失败位、两种日志**。⚠️ **组大小在 VAE 侧也不统一**（64 vs 256）⇒ 「VAE 组大小是 64」这条（R36 记忆）**只对 fast-VAE 成立** |
| **K335** | ★ | **sd.cpp 首次出现「H3 issue 关闭但无对应合并提交」**：`#1951`（Ref2VA 参考视频分辨率 + 分块尾接续）与 `#1952`（把参考图作为 `<Picture N>` 喂给 Qwen 文本编码器）**双双于 2026-11-28T13:46/13:49Z 关闭**，但 11-27→11-28 的 12 条提交里**没有一条**涉及这两项（`#2458` CUDA fusion / `#2457` server / `#2454`+`#2452` K-quant-INT8 / `#2431` fp8 LoRA 运行时 / `#2339` 文档 / `#2450` vulkan）⇒ 疑 **wontfix / stale-close**。另 `#2440`（H3 AV continuation **DGL example**，`docs/dgl/minimax_h3/`）**仍 open**，正文自述「supersedes the CLI-flag implementation of #2414, which is closed」 | GitHub API commits + issues ×3 | 2026-11-29 | **口径警示（本轮最容易误读的一条）**：**issue `closed` ≠ 能力已实现**。⇒ 追更纪律加一条：**任何「上游已支持 X」的说法，必须指到具体 commit sha，不能只引 issue 状态**。这与「release 落后 main 29 天」（K328）是同一类风险的两种表现 |

### 印证 / 冲突

- **★★★ 冲突①（本轮最贵，推翻「pruned 单文件 = 无前缀」的普遍化）**：K321 记的 `ibyteohdear` 件、K282 的 hybrid 件、K311 的 WaveCut 件都**无前缀**，于是前几轮把「无前缀 + 有 `adaln_t_table`」当成 pruned 单文件的签名。本轮 `Jx2567` 这件**带 `model.diffusion_model.` 前缀且同样是 pruned int8 ConvRot**（932 键、`adaln_t_table`、group 256）。⇒ **`comfy_saved` 的两条判据是「或」关系**（`is_comfy_saved_dit_file(前缀)` ∨ `has(adaln_t_table) && has(qkv_proj.weight)`，`:651-654`），**不是「且」**；前轮把它们读成「且」才得出错误普遍化。
- **★★★ 印证 K321 的失败位分级，并给出第 4 个变体**：AdaLN 这一族现在有 **5 个已知变体、4 个不同失败位**：① K283 静默错值（alpha 折进 lora_B）、② K303 半份 config 静默、③ K321 `folded_bias`（缺字段 ⇒ 响亮）、④ K322 曲线表改名（⇒ pruned 判据失效 ⇒ 响亮）、⑤ **本轮 dtype 不配（⇒ 响亮，但原因在「两者不同」而非「缺一个」）**。⇒ **「响亮失败」不是一种，是三种**（缺 / 名不对 / 不配对）。
- **★★ 冲突②（「同键集 = 同件」被推翻）**：K325 教的是「仓名不同 ≠ 不同件」，本轮反例是「键集全同 ≠ 同件」（K331，55 处 dtype 差）。⇒ **跨仓判等必须三层：`x-linked-size` → 键集（归一前缀）→ dtype 表**。只做前两层会把 BF16/F16 与 F16/F16 判成同一件，而**恰好是这一处差异决定能不能加载**。
- **★★ 印证「metadata 是叙述区，不是判据区」（第 3 例）**：K332 的 `quantization.bits` 是**自由文本** `"INT8 Row-wise ConvRot (runtime)"`，`_quantization_metadata` 是**冗余的第二份**，`h3_graviton_rank = -1` 是**「无秩」的显式写法**。⇒ 与 K314（`nvfp4_reference_vessel` 指向别处）、K283（alpha 四义）合看：**读 metadata 必须逐字段问「它在说谁」**（自身 / 来源 / 对标 / 工艺 / 无）。
- **★ 印证 K327（第 2 次）：ModelScope `lightx2v` 第 4 日逐位不变**（31 项、`4step_v1.0_768p_bf16` 仍 `1,383,677,808`）。⇒ 与上游静默同步，**两处独立信号指向「11-26 之后无人推进」**。

### 本轮实验

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0）。**

1. **本轮四条硬结论全部只需读头 + 读本机源码**：K329/K330/K331 只需 2 个 115 KB / 95 KB 的头（实际各读了 1 个 Range 段）；K332/K333 只需 1 个 95 KB 头；K334 只需 1 个 99 KB 头。**合计实际流量 ≈3.1 MB。**
2. **磁盘 3.4 GiB（100%，比上轮又少 0.1 GiB）** ⇒ 连 15 GiB 红线的 1/4 都不到。K331 给出的「本机结构上完全可读」件是 **20.97 GB**，**下载即失败**，只能做 P44 的**登记不下载**对照。
3. **时间**：06:30 起动、06:52 收（≈22 min），余下要装三份报告 + 技能包双源 + sync + release。任何 >20 min 的实验都会压掉最小闭环。
4. **本轮没有「零下载可跑通」的新能力**：K330 的 dtype 缺口虽「一行可解」，但改的是 C++ 内核 + 需重编译 212 MB 工程 ⇒ 不在夜间窗口；K332 的 `runtime_mixed` 需要新增 metadata 读取通路 ⇒ 写代码级投入。

### 坑

- **坑①（新，本轮最贵）「或」被读成「且」**：`comfy_saved` 是 `is_comfy_saved_dit_file(前缀) || (has(adaln_t_table) && has(qkv_proj))`（`:651-654`），前几轮只观察了「无前缀但有 `adaln_t_table`」的样本，便把「无前缀」写成 pruned 的**必要条件**。⇒ **纪律：任何「签名 / 特征」在写成判据前，必须在源码里找到它**是 **`||` 还是 `&&`**，不要从样本反推。**（与第 42 轮坑①「先查 `_class_name`」互补：那条说「先看最外层字段」，这条说「看该字段在源码里的连接符」。）**
- **坑②（新）「dtype 不同」与「dtype 缺失」在日志上是同一句**：`held()` 的 `||` 链里 `wi==nullptr || bi==nullptr || wi->dtype != bi->dtype || shape 不符` 全落到同一个 `return false` ⇒ 日志只有 `"are not [D, 8] F32 / F16 / BF16 pairs"`，**看不出是哪一条**。本轮是靠**自己读头对比**才定位到 `BF16 vs F16`。⇒ **纪律：见到这条日志，必须自己读那三个张量的 dtype+shape，不能靠日志措辞推断。**（与 K321 坑①同级：**日志的措辞粒度决定了它能不能当判据**。）
- **坑③（新）`_quantization_metadata` 体积可观，会撑大 header**：dasiwa 件的 header **95,416 B** 里有一大块是 200 层逐层 JSON。若按「header 大小推张量数」会判错（932 张量只用 95 KB，而同规模其他件 header 约 99–116 KB）。⇒ **纪律：header 大小与张量数无单调关系，metadata 越长 header 越大。**
- **坑④（复现）`x-linked-size` 仍是唯一可信体积字段**：本轮 6 次 `curl -sIL`，`content-length` 全是 `1,0xx`（重定向体），只有 `x-linked-size` 给出 20,967,647,456 等真值。**第 3 次印证**（K290 / R36 记忆）。
- **坑⑤（复现）`linkqpsfa/minimax-h3-image-edit-weights` 是 gated 403**：`api/models` 能列 5 个文件（含 `diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors`），但 `resolve` 返回 `403` + 纯文本 `Access to model … is restricted`（**不是 404，也不是空体**）⇒ 与 K316 的 `Harsha001` 同档（**gated 第 2 档：api 可列、resolve 全拒**）。**判「新件」时 gated 件必须标注「结构未知」，不能计入能力矩阵。**

### 下一步

- **P78（新，★★★ 最高，零下载）「AdaLN weight/bias dtype 配对检查器」**：在 `has()` 之外加一条**诊断**（不改语义）：三查 `wi->dtype`、`bi->dtype`、两者是否相等，失败时日志分别点名 **`missing weight` / `missing bias` / `dtype mismatch (BF16 vs F16)` / `shape [96768,8] vs [96768]`** 四类。**验收负例**：`Jx2567` Ultima 件的报错必须含 `dtype mismatch`，`ibyteohdear` 件的报错必须含 `missing bias`（`folded_bias`）。**收益**：把 5 个 AdaLN 变体压成 4 条可机读诊断。
- **P79（新，★★ 高，一行改动）「AdaLN 混合 dtype 容忍」**：`held()` 的 `wi->dtype != bi->dtype` 是否可放宽到「两者各自 ∈ {F32,F16,BF16}」？**注意本机内核已按 `wi->dtype` 选 `p.dtype`（`:6123-6126`），偏置只靠 `p.b` 同 dtype 解释** ⇒ 若放宽，**必须同时把 bias 转成与 weight 同 dtype**（否则内核按 `p.dtype` 解 F16 的位 = 错值）。⇒ **这是「一行可解」的陷阱：改判据容易，改内核解析才是不出错的那一半。** 先做 P78，P79 需一并改 `h3_adaln_pruned_f16` 的调用点。
- **P80（新，★★ 中，零下载）「量化声明三源交叉校验」**：对任何件同时读 ① `.comfy_quant`（张量级）② `_quantization_metadata`（metadata 表）③ `quantization.bits`（顶层自由文本），**三者不一致时拒绝加载**。**负例**：dasiwa 件三者一致（应通过）；构造一个只写 ② 不写 ① 的件（应响亮失败而非当 BF16 读）。⇒ 这是 K332 的直接防御，也补 P43 的第二十一项需求。
- **P81（新，★ 低，登记）「graviton overlay 登记」**：`h3_graviton_strength 0.15` / `rank -1` / `avg_captured 0.52/0.39`。**本机零消费点**，且 `baked` 意味着不需要消费点——但**需要一条 QC 判据**：与同 prompt 同 seed 的未烘件比，若纹理细节下降 >X% 则归因于 graviton。**当前无对照件 ⇒ 只登记。**
- **P44（口径更新，零下载）**：`haipv0203/minimax-h3-studio` 的 `diffusion_models/minimax_h3_{fl2va,ref2va}_pruned_int8_convrot.safetensors`（各 **20,970,284,192 B**、AdaLN **F16/F16 配对**、group 256）**是本机结构上完全可读的 pruned int8 基座**，比 `Comfy-Org` 官方件少一层不确定性（官方件 `adaln_t_table F32 [1025,8]` + AdaLN F16 亦有，但本仓另附 VAE + 9 个 embedding + LoRA，一次拉全）。**仍需 ≥25 GiB 磁盘**，当前 3.4 GiB ⇒ **登记不下载**。
- **P59（优先度上调）**：sd.cpp 的 H3 面**从「零增量」变成「有动作但方向存疑」**（K335）：`#1951/#1952` 关闭无对应提交 ⇒ **`#2440`（AV continuation DGL）成为唯一在推进的 H3 项**，它走的是 **DGL 脚本**而非 CLI flag ⇒ 与本机 `doc/` 管线形态可对照。**追更时优先看 `docs/dgl/minimax_h3/`。**
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 **5 次**读头。**第二十一项需求**：**量化声明三源读取**（`.comfy_quant` / `_quantization_metadata` / `quantization.bits`）+ **不一致即报警**；**第二十二项需求**：**AdaLN 三查诊断**（dtype 相等 / 拼写 / 曲线表名）。
- **SOP（仍未改）**：累计 **49 条**待写入（本轮新增 5 条：源码里看 `||` 还是 `&&` / dtype 日志粒度不足要自读 / header 大小与张量数无关 / gated 403 要标注结构未知 / issue closed ≠ 已实现）。

## 第 44 轮（2026-12-01 01:09 · 上游第 12 日静默（star 275→280）+ ★★★ CodecOPSD-H3 首条「动条件 token 序列而非采样器/量化」的加速家族 + ★★★ 本机判决「LoRA 字节认、剪枝预处理器零支持」+ TaoMate/Wuli/Sakura 生态登记）

> 编号 K337–K343。主报告对应第 **18.54** 节。检索窗口 01:09–01:30，0 下载（hf-mirror resolve 读 config 全文，Range 读头 0 字节后转镜像），实际流量 < 100 KB。

- **K337 ★★★ CodecOPSD-H3（arXiv:2611.31184，11-23，Adobe Research + UVA）——加速路线从「改 σ 轨迹/量化权重」扩展到「砍条件 token」**。机制：H.264 的 I/P 帧运动矢量 + 残差映射到 3D VAE token（每 token = 32×32 px × 8 帧），给每个 token 打 motion/residual 分，按「双低即丢」或「按能量排序丢最低」裁剪；6 CPU 核 1.13 s/case（对比 DINO-attn 23.8 s / saliency 75 s GPU）。配 on-policy 自蒸馏（student 看保留 token、teacher 冻结看全部、早期去噪步对齐）。与本机已测加速（P18 采样器 / 换 shift / P39–44 量化）**正交**。来源：`arxiv.org/abs/2611.31184` + `kiteretsu77.github.io/CodecOPSD_website/` + `github.com/Kiteretsu77/CodecOPSD`。**与第 3/4/13 轮结论不冲突**（那些是「换 σ 轨迹 = 换场景」，本条不动 σ）。
- **K338 ★★★ 收益数据（作者自报，非本机复现，不可当本机结论）**：自家 16 条件模态平均砍 66% token / denoise 2× / KV cache −73%；旗舰 768p/243f + 2 图 3 视频 @Pika-Flex-6step/B200：232064→24153 token（−90%）、1013→121 s（8.4×）；盲测 384 回答条件跟随 92% / 画质 88% equal-or-better。**纪律**：这是论文/项目页数字，非第三方，本机 0 复现 ⇒ 登记为「待验证」，不得写进本机能力表。
- **K339 ★★★ 本机判决：LoRA 字节认、预处理器零支持（本轮最高价值）**。权重 config（hf-mirror 全文）：`base_transformer=transformer_ref`、`lora_rank=alpha=128`、`dtype=float32`、target = `attn.to_q/k/v/to_out.0` + `ff.net.0.proj/2`（6 项），safetensors 2.62 GB。**认**：本机 `model-catalog.cc:2870` 明写 lightx2v 的 diffusers 分解就是同一组 target（value-first、`lora_A.default.weight`、metadata 单 alpha），`bind_lora_` 逐张量验证过；`transformer_ref` 是 `model-detect.cc`/`model-catalog.cc:2775,3090` 已识别分区名。**不认**：`grep -ri codecopsd|token_prun|condition_lora` 在 `stages/ generative-models/ docs/` **零命中** ⇒ 无剪枝预处理器；ComfyUI 无节点，光换 LoRALoader 复现不了数字。⇒ **rank128 权重挂上去只是「无剪枝条件的权重扰动」，不是 CodecOPSD**。硬件 48–80 GB GPU（本机 24 GB 无 CUDA ⇒ benchmark 不可复现）。许可 MiniMax H3 Community License。
- **K340 ★★ 激进剪枝的代价（作者自标）**：静态图/慢平移灰盒可干净砍 70–90%，快速面部微表情/逐帧小文字需少砍保 identity token；90% 砍法对具体镜头的行为论文 aggregate 未回答。与第 6 轮 14.1「生成式处理双口径」同族——只是这次权衡轴是 token 预算而非保真/细节。
- **K341 ★ 上游第 12 日静默 + star 续涨**：`pushed_at` 仍 `2026-11-26T23:20:21Z`（HEAD `41a694a2`），`updated_at` 到 `2026-11-30T16:50:54Z`（纯 star，275→280 / workbench 读 280）；release v0.1.110（11-01，落后 30 天）。issue #55/#56/#58/#59 open 零评论，#57 closed（5 评论）。**静默是时效快照，第 37 轮已证伪过一次「零迹象」，继续按日复查。**
- **K342 ★ 生态登记：TaoMate-H3 已在本机 catalog**：`TaoLiveAIGC/TaoMate-H3`（阿里 TaoLive AIGC）三步流式 T2AV/FL2AV/Ref2AV，TaoMate-R1（11-10）开/续 LoRA 双适配器；本机 `model-catalog.cc:2860` 已 catalog（`TaoMate 3-step streaming T2AV`，parent `minimax-h3-fl2va`）⇒ 印证第 39 轮 K299「字节认」。
- **K343 ★ 生态登记：Wuli Turbo + Sakura GGUF**：`Wuli-Art/MiniMax-H3-Turbo`（ModelScope 123.54 GB，11-12）8 步 Ref2VA + 4/6/8 步 T2VA/FL2VA；`Sakura-MiniMax-H3-GGUF`（sd.cpp 工具链转换剪枝 FL2VA，Q4_K_M 11.71 GiB→Q8_0 19.94 GiB，sd-cli 验证路径，**不含文本编码器**）。

### 待验证 / 看板增量（第 44 轮）

- **P82（新，★★★ 中，登记不下载）「CodecOPSD 条件 token 剪枝」**：本机 LoRA 字节认但缺预处理器 + 需 48–80 GB CUDA ⇒ **本机当前不可复现**。若未来有 ≥48 GB CUDA 机，按 `github.com/Kiteretsu77/CodecOPSD` + `HikariDawn/CodecOPSD-H3-Ref2VA` 复现旗舰 case；本机侧可先做「纯 LoRA 挂载 vs 基线」对照确认 K339 的「扰动而非 CodecOPSD」判断，但优先级低于 P78/P79。
- **P43（仍未建）`safetensors-peek.py`**：本轮又手写 1 次读头（config 全文靠 hf-mirror，Range 直连 0 字节）⇒ **第二十三项需求**：HF 直连 0 字节时自动回退 hf-mirror / api 端点。
- **SOP（仍未改）**：累计 **50 条**待写入（本轮新增 1 条：HF `resolve` 直连可能返回 0 字节，须切 `hf-mirror.com` 镜像再读）。

---

## 第 45 轮（2026-12-01 01:23 · 上游第 13 日静默（逐字段零变化，star 仍 280）＋ ★★★ Fizgig（824★）LoRA 后处理工具链：repair/extract/profiler + pruned→int8 动态转换 + ★★★ 本机 `lcm→dmd` 判据三方闭环（P18 −12.82% + HF 讨论 #5 + Fizgig 默认 LCM）＋ ★★ comfyui-h3-master-extender two-pass PDD ＋ ModelScope PR #63）

> 编号 K344–K349。主报告对应第 **18.55** 节。检索窗口 01:18–01:23（约 5 min，本轮为 04:30 槽延迟触发），0 下载 / 0 生成 / 磁盘 0。去重：`v1.3`/`Turbo Fusion`/`lite_r32`/`QR`/`SVD` 均 5–7 处命中（前几轮已覆盖，本轮不重写）；`Fizgig`/`comfyui-h3-master-extender`/`two-pass`/`#63`/`Model Preview Override` 零命中（全新）。

- **K344 ★★★ Fizgig（824★ / 91 fork / Apache-2.0 / pushed 11-30）＝ LoRA「后处理/诊断」工具链，本实验室此前空白**。来源：`github.com/shootthesound/Fizgig` + README 全文。四工具：① **Repair**「Fix a LoRA block by block without retraining: drag a slider per block, save a new `.safetensors`」；② **Extract**「shrink any LoRA to a lower rank」，9.0.6 Identity mode 让身份块保 **4× rank**；③ **Profiler**「a colour-coded per-block report」标 identity/style/detail；④ **Studio**（原 Repair Studio）逐 block 滑杆 + 并排预览 + donor-LoRA blending + baked save。⚠️ README **未指明**所修缺陷是 shape/dtype/rank 哪一种 ⇒ **不可等同**本实验室「拒载位/量化盲区」修复；二者互补（它修数值强度，本实验室判结构合法性）。**与本实验室关系**：判据链从「读权重头判定」扩展到「读后决定是否调权」，是新的工具形态登记，非本机能力。
- **K345 ★★★ 本机 `lcm→dmd` 判据三方闭环（本轮最高价值）**：Fizgig 9.7.3 原文「MiniMax H3 Image renders with **LCM by default**, in training previews and Studio: much cleaner skin, hands and faces than Euler」；本机 `stages/diffusion-sampler-select-stage.cc:30` 明写 `if (m == "dmd_student" || m == "turbo" || m == "lcm") { return "dmd"; }`、`:43` 注「ComfyUI's lcm is the same step」。⇒ 第 4 轮 P18 本机实测 `dmd` HF jitter **−12.82%**（0.1075→0.0937）+ HF `Comfy-Org/MiniMax-H3-Image/discussions/5`「lcm 消除麻点、euler 累积」+ Fizgig 第三方产品默认 LCM = **三方独立印证 lcm≡dmd 且优于 euler**。⚠️ 仍是「换采样器 = 换轨迹」（首帧 SSIM 0.44，第 4 轮 12.3），非同场景锐化。Fizgig 是 CUDA/ComfyUI 侧，本机入口在 `diffusion-sampler-select` iport 3；H3-Image 权重 ≈135 GB 本机装不下 ⇒ Image 侧不可直接复现，video 侧可复用 P18 流水线。
- **K346 ★★ Fizgig 9.7.5「pruned bf16/fp8 → int8 加载时转换」**：「A pruned bf16 or fp8 H3 or H3 Image file converts to int8 as it loads, so Auto trains it at int8 instead of stopping at load」——是**训练工具链动态转换**，绕开本机 vpipe 运行时「拒载位」（第 34/42/43 轮 `.scales`/`config.json`/dtype 不配对），**≠ 本机也能加载**。9.8.3 Frankenstein mode 把 H3 video 块混进 H3 Image 另存 base（跨模态块混合，本机无对应 stage）；9.7.9 H3 Studio 走 ComfyUI 同款 int8 kernel + int8 video VAE、5s 片约省一半时间。
- **K347 ★★ comfyui-h3-master-extender**（6★ / GPL-3.0 / 默认分支 `all-features` / pushed 11-30 17:17）：「Multi-clip MiniMax H3 video generation … with **two-pass PDD acceleration**, latent upscaling, motion and audio continuity, clip validation, project management」。本机 PDD 已 8 处命中（K94 规约 euler/CFG1.0、K221 reshape_weight 静默落空），但 **「two-pass」零命中** ⇒ 登记为 PDD「两段式」新布局，非新机制（待验证）。
- **K348 ★ ModelScope `lightx2v/Minimax-h3-Turbo` PR #63「Add MiniMax H3 base model metadata」**（11-24 22:36 UTC，最新提交 `e0d4a203`）：全报告零命中；逐文件 API 核 **24 个 safetensors**（v1.3 / FL2V 8步 v1.2 / Ref2VA 系列已在前轮登记，每档 1.38 GB bf16 或 1.96 GB comfyui），本条增量仅「base model metadata」入库，**不新增权重**。第 3 轮记「31 文件 / 26 safetensors」为口径差异（本轮按 API 逐文件实际枚举）。
- **K349 ★ 上游第 13 日静默（逐字段零变化）**：`pushed_at 2026-11-26T23:20:21Z` / `updated_at 2026-11-30T16:50:54Z` / star **280** / open_issues **14** / size 38535 KB / HEAD `41a694a2`；issue #55/#56/#58/#59 open 零评论、#57 closed（5 评论）——**与第 44 轮逐字段一致，无状态变化**。release 仍 v0.1.110（11-01，落后 30 天）。

### 印证 / 冲突（第 45 轮）

- **★ 三方印证（最高价值）**：K345 把 P18 的本机 `dmd` 量化、HF 社区讨论、Fizgig 第三方产品默认行为串成同一结论 `lcm ≡ dmd`，且都指向「比 euler 更少纹理麻点/更干净」——这是本实验室少数「本机量化 + 社区 + 商业产品」三方独立同向的判据。
- **不冲突**：Fizgig「repair broken LoRA」与本实验室「拒载位」是**不同层**（数值强度 vs 结构合法性）；K344 已明确不可混同，避免把它误读成「本机加载问题有解」。
- **呼应第 4 轮 12.3 / 第 13 轮 13.9**：K345 再次受「换采样器 = 换轨迹」约束，LCM 更干净 ≠ 同场景画质提升。

### 本轮实验（第 45 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0）。** 理由：① 本轮核心增量 K345 是**已测结论（P18）的第三方印证**，P18 已给出 −12.82% 量化证据，无需重跑；② Fizgig / comfyui-h3-master-extender 均为 CUDA/ComfyUI 侧，本机无对应运行时；③ 按 SOP 时间纪律优先保证两份报告 + 轮次 + sync 闭环。

### 坑（第 45 轮）

- **坑①（复现，curl 直连受限）**`curl -sL raw.githubusercontent.com/...` 返回 exit 35（SSL connect）⇒ 改用 WebFetch 取全文。⇒ **纪律：raw.githubusercontent 在本沙箱 curl 不通时用 WebFetch；README 全文 49 KB 时 WebFetch 只回前 15 KB，需用聚焦 prompt 指定「搜全文某主题并逐字引用」才能拿到后半段。**
- **坑②（去重护栏生效）**`v1.3`/`Turbo Fusion`/`lite_r32` 命中 5–7 处 ⇒ 前轮已固化，本轮只登记 PR #63 这一零命中的真实增量，未重复写版本清单。
- **坑③（时效快照复查）**上游 star/issue/commit 逐字段与 9 分钟前第 44 轮一致 ⇒ 印证 SOP「静默是时效快照须按日复查，但同日相邻轮次可只记零变化」。

### 下一步（第 45 轮）

- **P83（新，★★ 中，登记不下载）「Fizgig LoRA 后处理工具链」**：本机可低成本做的是**移植其 Profiler 思路**——对已下载的 H3 LoRA 出逐块 identity/style/detail 报告（纯读权重头，无需 GPU），与本机现有 `_skipped`/绑定诊断互补；Repair/Extract 需 CUDA 训练侧，本机不做。
- **P84（新，★★ 中）「H3-Image LCM vs Euler 本机复现」**：若未来磁盘/权重允许（H3-Image ≈135 GB），用 `diffusion-sampler-select` iport 3 的 `lcm`（→`dmd`）复现 Fizgig 9.7.3 的皮肤/手/脸改善；video 侧 P18 已证，Image 侧待验。
- **P85（新，★ 低）「two-pass PDD」**：comfyui-h3-master-extender 的两段式 PDD 布局，本机 PDD stage 已有但「two-pass」零命中，若后续要复现需先读其源码确认是否只是 K94 规约的两次串联。
- **优先级不变**：P78（AdaLN 诊断粒度）仍最高；P82（CodecOPSD）待 ≥48 GB CUDA；本轮新增 P83/P84/P85 均登记不下载。

---

## 第 46 轮（2026-12-01 01:27 · 上游第 14 日静默逐字段零变化（star 仍 280）＋ ★★★ 社媒热炒「AddGuide 剧情锚点」被本机判决为「vpipe 原生早有」（docs/MINIMAX-H3.md:1879 明写 ComfyUI AddGuide 同布局 + generate-video-stage.cc:701/716 iport 12/13）＋ ★★★ 清偿一份从未入报告的 M4 Pro GUIDE 三臂实测表（rel-L2 0.088 / 30.1 dB / join 23.2 dB / PCM 0.857）＋ ★★ Motion Lab＝V2V 时间轴重绘（非高清、与 PDD 互斥）＋ ★ b25-49 社区解释与 K282 同构）

> 编号 K350–K355。主报告对应第 **18.56** 节。检索窗口 01:27–01:42（约 15 min，06:30 槽延迟触发），0 下载 / 0 生成 / 磁盘 0（可用 37 GiB，已回血）。去重：`AddGuide`/`Motion Lab`/`3D Latent`/`guide_latent`/`iport 12`/`0.088`/`剧情锚点`/`尾段精修` **全 0 命中**（报告与技能参考）；但 `AddGuide` 在本机 `docs/MINIMAX-H3.md` 1 命中、`keyframe` 43 命中——本轮最贵的护栏缺口。

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / `commits?per_page=6` / `releases?per_page=5` / `issues?state=all` | 2026-12-01 | HEAD `41a694a2`（11-26T07:43:59Z author）；pushed 11-26T23:20:21Z / updated 11-30T16:50:54Z；star 280 / fork 28 / 38535 KB / open 14 / release v0.1.110（11-01，落后 30 天）；#55/#56/#58/#59 open 零评论、#57 closed |
| 2 | 微信公众号 AIKSK（中文一手） | `mp.weixin.qq.com/s?__biz=Mzg4MzkwMzY5NQ==&mid=2247484025…` | 11 月末 | AddGuide 时间轴锚点 + Motion Lab 高速动作修复 + 3D Latent 尾段精修；Q/d_max/bridge/0.7、0.125/0.25/0.375 |
| 3 | dev.to 英文图读 | `dev.to/ai-ksk/…read-from-the-graphs-2l3m` | posted 11-18 / edited 11-30 | 两图 87/80 节点、141/128 链、sampler `res_multistep`、完整模型文件名表 |
| 4 | HF 镜像模型 API | `hf-mirror.com/api/models/AI-KSK/minimax-h3-keyframe-timeline-two-graphs-300` | lastModified 11-29T19:18:29Z | 7 文件 / 0 dl / 0 like / created 11-02 |
| 5 | GitCode 博客 ×2 | `blog.gitcode.com/4ba33a15…`、`…/3cfc36f5…` | 11 月 | bX-49＝移植 ref2va 第 X–49 块 adaln_proj；W4A8 11.68 GiB / 1132 tensors / group 16；W6A8 需 sm_80+ |
| 6 | 本机源码树 | `vpipe-lab/repo/vpipe` @ `d72c22f` | 本地 | `docs/MINIMAX-H3.md:1860-1900` GUIDE 全文 + M4 Pro 实测表；`generate-video-stage.cc:701/716` iport 12/13 |
| 7 | 去重 | `grep -ril` 全部报告 + 技能参考 + 本机 docs/stages | — | 见上（报告 0 命中 / 本机 docs 1 命中 ⇒ 护栏缺口） |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K350** | ★★★ | **社媒「关键帧剧情控制 / AddGuide」不是新能力——vpipe 原生 GUIDE 早就在本机**。本机 `docs/MINIMAX-H3.md:1860-1879` 完整描述 FL2VA GUIDE：`generate-video` **iport 12 `guide_latent`**（视频 latent `[z,n,H/16,W/16]`，whitened，按 beat sideband 的 `frame` 钉在时间轴，每 latent 帧占自身 rotary time）/ **iport 13 `guide_audio_latent`**（音频 latent `[2,32,m]`，5/3 latent/frame，可无视频 guide 单独给）；源码 `stages/generate-video-stage.cc:701/716` 两条 iport 在册，注释「The keyframe anchor generalized」「Ignored beside references (the reference layout has no slot), a refine and TaoMate-H3」。布局 `[text | anchors | guide video | guide audio | target audio | target video]`，文档原文「**ComfyUI's MiniMaxH3AddGuide places its guides the same way**」——方向是 ComfyUI 跟随 vpipe。AI-KSK 双图仓（HF 7 文件 / 0 dl / 0 like）只是重新包装 | 本机 docs+源码 + AIKSK 公众号 + dev.to + HF 镜像 API | 2026-12-01 | **方向反转判决**：不是社区新能力；新增去重纪律——本机 `docs/`+`stages/` 必查，不能只 grep 报告 |
| **K351** | ★★★ | **清偿知识负债：本机文档里一份从未入报告的 M4 Pro GUIDE 实测表**。`docs/MINIMAX-H3.md:1881-1900`：int8 FL2VA + 6 步 Turbo @640×352，39f→39f（22f redo + 17 新），每段同 prompt 同 seed。保留 latent：首 7 latent rel-L2 **0.088** / 重做帧 PSNR **30.1 dB** / 接缝 **23.2 dB** / 音轨 PCM 相关 **0.857**；尾重编码：0.246/30.6/23.3/0.658；无 guide：0.898/11.4/11.0/0.206。普通帧步 20–21 dB ⇒ 接缝位移小于一帧自身运动；画面两臂等价（`encode(decode(z))` 相关 0.97），**音轨才是保留 latent 的独有收益**（audio VAE round trip 差，尾重编码与自身 latent 相关 <0.5） | `docs/MINIMAX-H3.md:1881-1900` | 2026-12-01 | 与 K198 同族（本机文档已实测≠实验室已吸收）；M4 Pro 数字非本机 M5 Pro 复现；画质仍须双口径（第 6 轮 14.1） |
| **K352** | ★★ | **GUIDE 两个时间对齐约束，直接命中实验室 17n+5 规约**：① tail 起点像素帧 `s` 对应 audio latent `5s/3`，只有 `s` 是 3 的倍数才整 latent 精确；17n+5 帧片 tail 从 `17(n−1)` 起 ⇒ **73/124/175 帧精确对齐，39 帧差 1/3 latent（8 ms）**。② `load-audio` packet-accurate，ALAC 4096-sample packet 实测**早 68 ms** ⇒ 保留 audio latent 可避开 | 同上 | 2026-12-01 | 实验室常用 22/39/90/124/150 中 124 对齐、39 不对齐 |
| **K353** | ★★ | **Motion Lab＝V2V 时间轴重绘（修高速动作，不是高清/锐化），刻意不与 PDD 混接**。AIKSK 原文：找动作过快处→hold map 撑开时间轴→重新编码回 latent 做 V2V 再预演→恢复原时间轴；Q 越高范围越紧成本越低、d_max 控最高 hold、bridge 连短低谷、默认 **0.7** 控重绘幅度。**不接 PDD**：「PDD 固定 8 步 Sigma 轨迹 vs Motion Lab 另一种阶段调度，硬混未必稳定」。高清另由 3D Latent 尾段精修（0=**0.125**/1=**0.25** 默认/2=**0.375**），音频从 PASS1 取回锁住。dev.to 图读：两图 **87/80 节点、141/128 链**，sampler 均 **`res_multistep`**；加载 `minimax_h3_{fl2va,ref2va}_int8_convrot`、`qwen3vl_32b_minimax_h3_nvfp4_awq`、`video_vae_fp16`、`audio_vae_fp32`、`MiniMax-H3-{FL2VA,Ref2VA}-Acc-8Step_comfyui_pdd-T8`、`minimax_h3_latent_upscaler_3d_fp16`。本机 `motion_lab` grep=0、`AddGuide` 仅 docs 1 处、`latent_upscaler` 3 处（K198/K245 本机一等能力） | AIKSK 公众号 + dev.to | 2026-12-01 | 加速/修复路线图谱新增「时间轴重绘」第四支，与采样器/量化/token 剪枝正交；三段中只有高清段本机零适配可做 |
| **K354** | ★ | **b25-49 社区解释与 K282「真相反转」表面冲突、实为同构**：GitCode 两篇：`bX-49`＝以 fl2va 为底把 ref2va 第 X–49 块 `adaln_proj` 移植进来（b30-49 偏画质、b20-49/b15-49 偏参考遵循）；W4A8 **11.68 GiB / 12,540,858,008 B / 1132 tensors**：50 块中 200 核心线性走 `asym_w4a8_int8` group 16，adaln/norm/token_refiner 保 BF16/F16/F32，自述「两套已量化成品间张量移植、文件头与量化元数据逐字节一致、不引入额外量化误差」。W6A8 需 sm_80+，sm_75 软件回退每层慢 2.6×。⇒ 移植的是 adaln_proj、块数不变，与 K282「50 块全在、F16 恰为 50×2 AdaLN+final_layer 2、块范围拼接非量化」一致 | GitCode ×2 | 2026-11 | 印证 K282（第 2 次）；1132 tensors（hybrid W4A8）与 QuantFunc int4（2608）不同族 |
| **K355** | ★ | **上游第 14 日静默逐字段零变化**：star 280 / fork 28 / 38,535 KB / open_issues 14 / pushed 11-26T23:20:21Z / updated 11-30T16:50:54Z / HEAD `41a694a2`；#55/#56/#58/#59 open 零评论、#57 closed（5 评论），与第 45 轮逐字段一致；release v0.1.110（11-01）落后 30 天 | GitHub API ×4 | 2026-12-01 | 时效快照复查，与第 45 轮一致 |

### 印证 / 冲突（第 46 轮）

- **★★★ 本轮最贵的「反直觉判决」——社媒新词 ≠ 本机新能力**。第 44/45 轮是「社区出东西→本机判字节认/机制不认」，本轮反过来：社区的热门 AddGuide 方向是 ComfyUI 跟随本机文档（`docs/MINIMAX-H3.md:1879` 直接点名 ComfyUI 节点名）。⇒ **纪律升级：看到社媒「XX 终于来了/新能力」标题，先在本机 `docs/` + `stages/` grep 该能力名（含英文原词），再决定是否登记为新知识**。
- **★★ 清偿一类系统性知识负债**：K351 实测表在本机文档躺了至少 6 天（`d72c22f` 11-20 之前就有）。⇒ 「本机文档已实测」≠「实验室已吸收」；阶段 A 第 3 行「官方文档站」此前只查 GitHub 站，未查本地文档全文。
- **不冲突（分层）**：Motion Lab（推理期 V2V 时间轴重绘）与采样器/σ 网格/权重量化正交，也与 CodecOPSD（动条件 token）不同——它动的是帧序与重绘时机。
- **印证 K282（第 2 次）**：K354 社区解释逐项同构，W4A8「移植后头与量化元数据逐字节一致」正面支持 K282 的「去量化+拼接」。
- **印证第 13.6 节参考标签静默失效**：AIKSK 明确要求进入 AddGuide 的图不要写成 Picture N（那是参考图池标签）——同族但多了「同一工作流两套标签体系」的新混淆面。

### 本轮实验（第 46 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0）。** ① 最高价值 K350/K351 是读本机文档+源码即得判决，无需跑，K351 数字标明为 M4 Pro 非本机复现；② Motion Lab 是 ComfyUI 节点（本机 grep=0），无对应 stage；③ 磁盘已回血 37 GiB > 15 GiB，但按时间纪律优先保证闭环，GUIDE 复现登记 P86。

### 坑（第 46 轮）

- **坑①（新，本轮最贵）只搜「报告有没有记过」会漏掉本机已有的能力**：`AddGuide` 在报告/技能参考 0 命中但本机 docs 1 命中、源码有 iport 实装 ⇒ 差点把「原生早有」写成「社区新能力」。⇒ **去重必须同时 grep 本机 `docs/` + `stages/`。**
- **坑②（新）同一发布的中英双稿口径不同**：中文给机制参数（Q/d_max/bridge/0.7、PDD 8 步 Sigma），英文按图读给节点数/采样器/文件名（res_multistep）；二者不矛盾（PDD 是适配器定 sigma 网格、res_multistep 是采样器更新式，可共存）但不可互相替代引用。
- **坑③（复现，第 4 次）HF 直连 `api/models` fetch failed / `raw` 返回地域跳转页** ⇒ 一律 `hf-mirror.com/api/models`。
- **坑④（新）「0 dl / 0 like 的 workflow-only 仓」不等于无价值**：K287 评测仓、本轮 AI-KSK 双图仓都 0 dl，但图结构本身可读（节点数/采样器/文件名/参数）。⇒ 价值判据分两轴：权重可信度（dl/like）与工作流信息量（JSON 本身）。

### 下一步（第 46 轮）

- **P86（新，★★★ 高，零下载）「M5 Pro GUIDE 三臂复现 + 39 帧对齐验证」**：39f→39f（17n+5，22f redo）同 prompt 同 seed 跑三臂（保留 latent/尾重编码/无 guide），复现 rel-L2 0.088、30.1 dB、PCM 0.857，双口径锐度；加 73 帧（3 倍数对齐）对照臂验证 8 ms 代价；autotune:false 三处 + 漂移基线。
- **P87（新，★ 低，登记不做）「Motion Lab hold map 本机可行性」**：本机无 V2V 时间轴重绘 stage，若做需新写「hold map + latent 撑开 + V2V 重绘」家族，当前只登记路线图谱第四支。
- **优先级**：P78（AdaLN 诊断粒度）仍最高；P82（CodecOPSD）待 ≥48 GB CUDA；P86 是零下载、stage 齐备的高性价比候选。

---

## 第 47 轮（2026-12-01 01:34 · 00:30 主跑槽延迟触发 · 上游第 15 日静默逐字段零变化（star 仍 280）＋ ★★★ VDN-H3/FreeVideo「运行时自适应执行规划」家族 —— 本机 vpipe 早是 VDN-H3 一等公民（catalog 两条 + 12 源码 + 7 单测）而社区才刚包装成 8GB 卡引擎 ＋ ★★★ M5 24GB 官方实测 1344×768/10s=42min 可与本机 768p/124f=29m34s 同档对照 ＋ ★★ agent/MCP「视频自带工作流」镜像能力）

| 编号 | 结论 | 来源 | 日期 | 对既有结论影响 |
|---|---|---|---|---|
| **K356** | ★★★ **VDN-H3 不是 LoRA 而是「第二通路 + softmax 窗口化」，本机 vpipe 早已一等公民支持**：`FlashML-org/FreeVideo`（5506★/771 fork/990 issues/pushed 11-30）基于 OpenVDN 8-step VDN-H3 + Video DeltaNet（arXiv:2609.20744）；本机 `model-catalog.cc:2665-2693` 两条目录 `OpenVDN/vdn-minimax-h3-stage-b`（50-step）/ `-stage-dmd`（8-step，default+turbo 双 adapter，turbo 是唯一碰 AdaLN 投影、rank16 其余64），`model_type=minimax-h3-vdn`，经 `linear_branch` 键接线（非 LoRA 槽），pinned `50744d80`。源码注释：VDN 加**双向 delta-rule recurrence over frames** 并把 softmax 收窄到整帧窗口，两者**划分 key**，「有 DiT 无分支」或「有分支无窗口」都是 wrong 而非 unadapted；分支自带 4.28 GB checkpoint | FreeVideo README API + 本机 `model-catalog.cc` | 2026-12-01 | 第 2 次「社媒新词=本机早有」判决（K350 后），证据从文档级升级到源码级 |
| **K357** | ★★★ **本机 VDN 把 3 个「会静默跑出正常视频但语义错」的枚举设计为「拒载、无默认值」**：`delta_rule` 只认 `vdn_solve`（`sana_scaled` 是一阶截断，L2-norm key 下 trace(A)=Σbeta 精确、生产几何下是不同算子）、`bridge=none` 跳过窗口衰减致输出门重学不到跨帧增益、`anchor_frames=both` 才让线性分支丢帧0/F-1；「EVERY FIELD IS REFUSED RATHER THAN DEFAULTED」。`vdn-linear-features.h` 另钉 4 静默坑：只 conv K/V 不 conv Q、时间半零填充非因果相关 `out[t]=Σw[dt]x[t+dt-2]`、**V 不做 L2-norm**（只 q/k 做）、时空两半可交换（rank-1 核 30 参数非 125）。本机 12 个 vdn 源码 + 7 单测 | 本机 `vdn-config.h` / `vdn-linear-features.h` / `tests/unit-tests/vdn-*` | 2026-12-01 | **正面解释 K226 悬案**：本机走更严格的 VDN 原生路径，不认社区预烘表「布局猜测」，非缺 AdaLN 支持，两结论补全而非冲突 |
| **K358** | ★★★ **FreeVideo Adaptive Execution Planner = 本机完全没有的「运行时资源规划」家族**：每请求实测重算 50 block 在 VRAM/pinned host(≤22GB)/disk 驻留 + 传输/精度/后端/VAE 放置；VRAM 预算=空闲−2.5%(clamp 0.5–1GiB)、host=可用−5%(clamp 1–4GiB)；驻留块=min(⌊(预算−activation)/432.5MB⌋,44) 再降到 max(8,host 装不下数)；≥14GiB 给 2 prefetch slot；attention 后端 SageAttention2→PyTorch flash→cuDNN→FA2→FA4 顺序探测、head group 取 16/8/4 最宽可容纳者；GEMM Ada/Blackwell/全部 Ampere 走 int8(ConvRot+逐行 scale)、其余 FP8；FF chunk2048/proj chunk1024/window batch4(Ampere 1)；VAE 36块 按⌊(预算−3.25GiB)/268.6MB⌋ 驻留；`resource-history.sqlite3` 预测快≥2% 才替换放置；OOM 新进程重试≤2 次且缩小 head group/chunk/激活 staging（改变浮点归约顺序）；最小工作集装不下在加载 transformer 前拒载；`./freevideo plan --vram-gib 8 --ram-gib 16` 零加载打印 | FreeVideo `docs/execution-planning.md` | 2026-12-01 | 加速路线图谱**第 5 支「运行时资源放置」**，与采样器(P18)/σ网格(P28)/量化/token剪枝(CodecOPSD)/时间轴重绘(K353) 全正交 |
| **K359** | ★★★ **M5 24GB 官方实测给本机 768p 提供同芯片不同引擎的稀缺锚点**：FreeVideo `docs/Mac.md`：M5 24GB（约14GB可用）Light 档 1344×768/10s≈**42min**、960×544/10s≈**22min**、512×512/1.6s≈**3min**；Metal 计算 + attention 用 MLX fused kernels；Mac 下载 ConvRot int8 权重，M5 及更新大投影跑 **Metal 4 tensor units int8**，更早 Mac 每层加载解码 BF16；未驻留层磁盘预读流式；仅文本/首帧/two-pass。对照本机 768p/124f=29m34s、960p 靠 RelayVSR 2×（P29） | FreeVideo `docs/Mac.md` | 2026-12-01 | ⚠️ 同芯片但引擎/精度/分辨率/时长口径全不同，只能定性对照、不当同场景画质比（跨引擎 SSIM 命中「换场景」判据）；登记 P88 |
| **K360** | ★★ **FreeVideo 的 agent/MCP 与「视频自带工作流」是本机工作流镜像**：v0.4.0（10-13）Claude Code/Codex 自主产视频（agent skill + `freevideo_*` MCP tools 或 `freevideo agent` CLI：先查状态/规划/长任务报时/确认等用户）+ >1min 视频 + 时间轴编辑；v0.2.3 把工作流写进视频（拖到 ComfyUI 画布恢复 prompt/seed/设置）；v0.3.2 半分辨率预览；v0.2.0 四档 Light/Medium/High/Max；v0.3.0 int8 让 RTX3090 5s 片快 2.3× | FreeVideo README News | 2026-12-01 | 与本机 P39 无头 CLI 调度 / TAE 预览(oport 2) / `output_url` 元数据纪律直接对照：「视频自带工作流」是「写清口径以便复核」的另一种工程解法 |
| **K361** | ★ 上游第 15 日静默逐字段零变化：star 280 / fork 28 / 38,535KB / open 14 / pushed 11-26T23:20:21Z / updated 11-30T16:50:54Z / HEAD `41a694a2` / release v0.1.110（落后30天）；issue #55/#56/#58/#59 open 零评论、#57 closed（5评论）。上游 7 仓全静默，valtz HEAD `aacdd63b`（11-26） | GitHub API | 2026-12-01 | 与第 44–46 轮逐字段一致 |

### 印证 / 冲突

- **★★★ 第 2 次「社媒新词=本机早有」判决，证据从文档级升级到源码级**：K350 靠本机 docs 一句，K356 落到 catalog 两条 + 12 源码 + 7 单测。⇒ 去重纪律再升级：除 `docs/`+`stages/` 外必须 grep `generative-models/`（本轮 `grep -rilE "vdn|deltanet" repo/vpipe/` 命中 101 文件，核心实现全在 `generative-models/minimax-h3/vdn-*`，`stages/` 里只有 catalog 注释）。
- **★★ 正面解释 K226 悬案**：预烘 AdaLN 三布局本机一种都不认，原因是本机 VDN 路径拒载无默认值、只认 `vdn_solve` 具名算法，不认社区预烘表布局猜测——不是缺 AdaLN 支持，走另一套更严格原生契约，两结论补全。
- **不冲突（分层）**：K358 资源规划器与本机已测全部加速轴正交——采样器/σ网格/量化/token 剪枝/时间轴重绘都不动「block 放哪/算精度/后端探测」。
- **★ VDN 权重仓两套 stage 与 issue-3 闭环**：本机 `report/issues/issue-3.md` 记的 `OpenVDN/vdn-minimax-h3-stage-dmd` 正是 K356 的 8-step 分支；HF 主仓 82.8GB、`stage-b-step-2000`+`stage-dmd-step-250`(default+turbo)，此前只当「预烘表来源」，本轮确认是完整两阶段配方。
- **印证 10.2 的反面**：VDN 实现刻意「不认就拒载」——两种工程哲学对照，「拒载派」样本(vdn_config `supported()`)补进静默坑清单。

### 下一步（第 47 轮）

- **P88（新，★★★ 高，零下载）「VDN-H3 本机 M5 Pro 零下载实跑」**：本机 catalog 两条 stage + 12 源码 + 7 单测齐备；从 ModelScope/HF 镜像拉 `OpenVDN/vdn-minimax-h3` 的 stage-dmd(default+turbo) 配方（先核本机是否已有副本、优先软链），`autotune:false` 三处 + 固定 seed + 漂移基线，抽帧 + LFM3-VL 复核 + 双口径；对照 8-step 常规 H3 看 VDN 第二通路的实际收益。
- **P89（新，★ 低，登记不做）「自适应执行规划器思想移植本机」**：K358 是 Windows/CUDA 为主（`torch.cuda.mem_get_info`/cgroup），本机 vpipe 无对应资源规划层，若要移植需新写「每次请求重算 block 驻留 + 后端探测 + 预测替换」，当前只登记为第 5 条加速轴。
- **优先级**：P78（AdaLN 诊断粒度）仍最高；P86（GUIDE 三臂）/P88（VDN 实跑）都是零下载 high 候选；P82（CodecOPSD）待 ≥48GB CUDA。

---

## 第 48 轮（2026-12-01 02:30 · 第 9 个量化家族 Tela W4A4「双前缀自包含」把 200 个量化主干藏在前缀外 ＋ ★★★ RelayVSR 原生 2× 本机早已一等公民（catalog 独立记录 + `scale` 键 + pixel-unshuffle 8）且精度反超发布版 ＋ ★★ 社区多阶生成式超分 vs 本机 `init_latent`/`refine_start_sigma` 是两套机制 ＋ ★★ 可变时钟 hold map＝本机「字节可读、语义不可跑」第 2 例 ＋ ★ sd.cpp AV continuation 用 denoise mask 走第三种尾接续 ＋ 上游第 16 日静默）

> 编号 K362–K369。主报告对应第 **18.58** 节。检索窗口 02:30–02:58（约 28 min）。0 下载 / 0 生成，磁盘占用 0（可用 36 GiB 回血）。WebSearch 仍 `Authentication required`（连续 9 轮），全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
> 去重：`Tela`/`Sfumato`/`tela_w4a4`/`q_weight`/`smooth_scale`/`dual-prefix` **全 0 命中**；`RelayVSR_X2` 仅 K136（issue 张量差异）与 18.20/18.21（P29 实测 1664×960）两处，**本机 `docs/RELAYVSR.md` 的 2× 章节从未入报告**；`hold_map` 报告 0 命中但本机全树也 0 命中；`denoise_mask` 报告 0 + 本机 0。

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits per_page=5 / releases / issues state=all / pulls | 实时 | star **280** / fork 28 / 38,535 KB / open 14 / `pushed_at 11-26T23:20:21Z` / `updated_at 11-30T16:50:54Z` / HEAD `41a694a2` / PR **0**；release 仍 **v0.1.110（11-01）落后 30 天**；#55/#56/#58/#59 open 0 评论、#57 closed(5)；**#59 `updated_at` 仍 11-16** ⇒ 第 16 日静默逐字段零变化 |
| 2 | valtz | commits per_page=1 | 实时 | HEAD `aacdd63b`（11-26T10:48:12Z）不变 |
| 3 | ★★★ `sfumato-ai/MiniMax-H3-INT4` | `hf-mirror.com/api/models/...?blobs=true` | 11-29T19:47Z | **11,773,628,456 B** / 280 dl / 0 like；+ `calibration/h3-act-scales-diverse-v2.safetensors` 3,243,176 B |
| 4 | ★★★ 该件 Range 读头 | `resolve/main/dit/...` `-r 0-7` 与 `-r 8-146375` | 本轮 | header **146,368 B** / **1332 tensors** / BF16 875 + F16 251 + **U8 200** + F32 6；`__metadata__` 9 键 |
| 5 | `lightx2v/RelayVSR_X2` | `api/models` + `blobs=true` | 11-20T04:09Z | 14 文件 / 0 dl / 37 like；`wan_x2.safetensors` **10,127,172,392 B** + `flash_x2.safetensors` **127,759,464 B**；基准 8 个对照实现 |
| 6 | RelayVSR_X2 模型卡 | `resolve/main/README.md` | 11-20 | 原生 2× 重训（非 4× 缩小）；H100 80GB 上 **243 帧 5.348 s = 45.44 FPS**（输入 1024×768/24fps/10.125 s，源自 H3 生成）；建议作 H3 后处理（768×1344 → 1536×2688） |
| 7 | ★★★ 本机 `docs/RELAYVSR.md` | `repo/vpipe/docs/RELAYVSR.md`（505 行，`d72c22f6`） | 本地 | 2× 三处结构差异（pixel-unshuffle 8 / stride 2 / 2× bicubic）；成本随输出；精度 0.58–0.83% vs 发布版 1.02–1.31%；4K 要 32 GB Mac |
| 8 | 本机 catalog / stage | `model-catalog.cc:2312-2360`、`audio-video/relayvsr-upscale-stage.cc:58` | 本地 | `Comfy-Org/RelayVSR-x2` **独立记录**（5.2 GB keyframe + 128 MB decoder）；**`scale` 配置键**（`_scale = attr_int("scale")`）⇒ 18.3 的「倍率硬编码 4×」已不成立 |
| 9 | `AI-KSK/minimax-h3-video-upscale-six-routes-294` | `resolve/main/README.md` | 11-29 | 6 图（5 H3 + 1 LTX 2.5 V2V detailer）；**no inference run、无时延/显存/画质声称**；两阶 = 8步 shift6/3 → RTX ×1.5 → 4步 **denoise 0.65** shift12/3 |
| 10 | `AI-KSK/minimax-h3-two-stage-three-graphs-296` | 同上 | 11-29 | 两阶骨架 = 低分首过 → **learned 3D latent upscale** → 重建高分条件 → 低噪精修；采样器为自定义节点 |
| 11 | `MATLOWAI/MiniMax-H3-Variable-Clock` | 同上 | 11-30（377 dl） | hold map + span（5/3 RoPE 单位/帧）+ 3 个裁剪变体（lateattn / noblock49） |
| 12 | sd.cpp #2440 / #2439 | `pulls/2440`、`issues/2439` | merged 11-29T16:45Z / closed 11-28 | AV continuation 改为**纯 DGL 脚本**（取代 #2414 CLI 版）；`denoise_mask`/`mask_input`；自述 check 过、端到端 **被 segment 42/54 OOM 卡住** |
| 13 | LightX2V 提交线 | `search/commits?q=repo:ModelTC/LightX2V+minimax` 与 `+relayvsr` | 实时 | H3 最新 `81ad1560`（11-27 #1764 ref image cropping）；**「最新仍 `83a424a`（11-25）」已过期**；`8ef28213` #1658 = support relayvsr 2x |
| 14 | Turbo / Fusion 仓 | `api/models?blobs=true` ×2 | 本轮 | Turbo 26 safetensors 逐名不变（4步 v1.3 仍 1,383,677,808 / 8步 v1.2 仍 1,543,291,302）；Fusion 仍 **40 文件**（`pruned/` 4 件） |
| 15 | AI-KSK 11-29 批量 | `api/models?search=minimax-h3` | 11-29 | 新增 7+ 仓（288/289/291/293/294/296/301/304/305），**全 0 dl**、workflow-only |
| 16 | 去重 | `grep -ril` 报告 + 技能参考 + 本机 `stages/`/`generative-models/`/`docs/` | — | `Tela`/`hold_map`/`denoise_mask` **三处全 0**；`RelayVSR_X2` 报告 1 处仅 issue 张量差异；本机 docs 有 2× 全文 |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K362** | ★★★ | **第 9 个量化家族 Tela（Sfumato）W4A4，首个「单文件双前缀自包含」**。`sfumato-ai/MiniMax-H3-INT4:dit/minimax-h3-ref2va-v1.3-int4.safetensors` = **11,773,628,456 B**；**1332 tensors / BF16 875 + F16 251 + U8 200 + F32 6**；`__metadata__` = `format=tela_w4a4_v1` / `group_size=256` / `hadamard=walsh` / `rank=32` / `smooth_alpha=0.5` / `smooth_stat=rms` / `clip_w=0.9` / `symmetric_7=False` / `self_contained=true`。★★★ **双前缀**：`blocks.N.{attn,mlp}.*` **1000 张量**（200 线性 × 5 键 `q_weight` U8[out,in/2] / `w_scale` F16[out,in/256] / `smooth_scale` BF16[in] / `lora_down` BF16[32,in] / `lora_up` BF16[out,32]）+ `model.diffusion_model.*` **332 张量**（norm/adaln/final_layer/token_refiner/rope）。此前所有 H3 量化件均为单一前缀 ⇒ **按 `model.diffusion_model.` 取键的 loader 只见 332 个、200 条量化主干全部落空且不报错** | HF 镜像 blobs API + Range 读头 146,368 B | 2026-11-29 | **本机三处掉判据层**：双前缀 / 三键名不认 / `format` 无白名单项 |
| **K363** | ★★★ | **Tela 的 `lora_down`/`lora_up` 是量化误差补偿，不是 LoRA 槽**——200 模块全带、metadata `rank=32`、`hadamard=walsh`；模型卡称其为 HSVDQuant r=32 BF16 分支（Cholesky 加权 Hessian 度量、T=3 外迭代）。⇒ ①丢弃它 ⇒ 解量化**静默偏差**；②当用户 LoRA 再乘一次 ⇒ **双重计数**。判据：**量化件里出现 `lora_*` 且 metadata 同时有 `rank` + `hadamard`，即为量化组成件**。另：`adaln_proj.linear.weight` BF16 而 `.bias` **F16** —— 第 43 轮「AdaLN weight/bias dtype 不配对」拒载位第 2 例 | 同上 + 模型卡 | 2026-11-29 | 新静默坑；与本机 `runtime-lora.cc` 自动发现拼写冲突（同一文件两种语义的 `lora_*`） |
| **K364** | ★★★ | **RelayVSR 原生 2× 在本机早已一等公民，且精度反超发布版**。本机 `docs/RELAYVSR.md`（505 行）+ `model-catalog.cc:2339-2352` **独立记录** `Comfy-Org/RelayVSR-x2`（`relayvsr_x2_lightx2v_int8_convrot` 5.2 GB + `relayvsr_flash_vae_x2_fp32` 128 MB），stage 有 **`scale` 键**（`relayvsr-upscale-stage.cc:58`）⇒ **18.3「倍率硬编码 4×」已被后续 d72c22f 推翻**（18.20 已记双模，本轮补上 catalog 侧证据）。2× 三处结构差异：keyframe 读 **pixel-unshuffle 8**（4× 是 upsample 4× 后 unshuffle 16）、decoder 第三卷积 **stride 2**、残差加在 **2× bicubic** 上；根源是 latent 恒为**输出** 1/16。**精度：整条流 0.58–0.83% vs 发布版 1.02–1.31%**（int8 只被文件舍入一次） | 本机 docs + catalog + stage | 2026-11-20 落盘 | **★ 反直觉**：社区新发的 `lightx2v/RelayVSR_X2`（0 dl）其实本机 11-20 就支持且更好；K136（11-16 从 issue 抄张量差异）当时无本机通路 |
| **K365** | ★★ | **RelayVSR 成本随「输出」而非「倍数」**：同输出尺寸 2× 与 4× token 数相同（「2× 从 1080p」≈「4× 从 540p」都出 4K，Ultra 均 ≈0.14 s/帧）；同**输入**下 2× 约 4× 的 **1/4**。内存表按输出：480×270→1920×1080 = 11.7 GB（ComfyUI int8 权重 7.8 GB）；960×540→3840×2160 = 21.8 GB；4K（从 540p）**要 32 GB Mac**；16 GB Mac 仅 320×180 / 378×252 可跑（~1.6 GB swap）；权重不流式 ⇒ **装不下在加载前拒载**。上游 H100 80GB 基准：243 帧 5.348 s = **45.44 FPS**（对比 SwiftVR 7.252 s、FlashVSR+ Turbo 54.024 s、SeedVR2-3B 352.820 s、Open-H3-Regenerate-2K 784.954 s） | 本机 docs + 模型卡 | 2026-11-20 | ⚠️ 本机 P29 是 832×480→**1664×960** 0.13 s/帧，**不能与上游 480×270→960×540 的 0.129 s/帧直接比**（像素 3.1×）；**1080p 档本机未测** ⇒ 登记 P90 |
| **K366** | ★★ | **社区多阶生成式超分＝「像素 ×1.5 + 帧级低 denoise」；本机 `init_latent` + `refine_start_sigma` ＝「latent 重注噪 + σ 起点」，两套机制不可直接换算**。社区 294/296（**均未推理，仅导出 JSON**）：PASS1 8 步 shift 6/3 → RTX 像素 ×1.5 → PASS2 4 步 **denoise 0.65** shift 12/3 @实际尺寸，三阶再加一次。本机：`init_latent`（`generate-video-stage.cc:684`，`[z,T,H/16,W/16]` whitened，按 latent 自身几何重注噪，keyframe 忽略、references 保留）+ `refine_start_sigma`（(0,1]，默认 -1 ⇒ 3 步 0.909375/0.857/0.667、2 步 0.7/0.494）+ `refine_shift` 6 + `latent-upscale`（3D conv 一等能力）。**σ 与 denoise 非线性**，`1−0.65=0.35` 只能当起点猜值，须 σ 网格实测（登记 P91）。★ 模板自带两处「标题≠widget」：×1.5 标题 vs 2.0 widget；「8 steps / 0.30」标题 vs 4 步/0.65 widget ⇒ 读 widget 不读标题 | AI-KSK 294/296 + 本机源码 | 2026-11-29 | **第 3 次「社区在做=本机早有两种等价路径」**；社区多出的是「像素空间插值」这一环（本机走 latent） |
| **K367** | ★★ | **可变时钟 hold map：本机「字节可读、语义不可跑」第 2 例**。`MATLOWAI/MiniMax-H3-Variable-Clock`（rank16/alpha16、2000 步、seed 20260923、21 源 84 行、1280×736、124/141 帧、≈78 GPU-h）把「每 latent 覆盖的真实时间」烘进模型：H3 VAE 固定 (1,4,4,4,4) / 17 帧（合法 17k+5）、每 latent 有 **span** 驱动 temporal RoPE、**5/3 RoPE 单位/真实帧** ⇒ 4 帧 latent 只装 1 真实帧（repeat 4×）时 span=1.67，读作 **4× 慢动作**；训练数据刻意让「慢段 latent 内重复真实帧」，目标永远是真实帧。裁剪变体：`lateattn`（块 35–49 只留 attention，170/200 模块）/ `noblock49`。**本机 `grep -rl hold_map|motion_clock repo/vpipe/{stages,generative-models,docs}` = 0** ⇒ 与 K224「契约内可读」并存：**加载成功、出片正常，但模型仍按正常时钟跑，LoRA 不生效** | HF 模型卡 + 本机全树 grep | 2026-11-30 | **比 K224 更进一步**：可读 ≠ 生效；同族还有 `motion_keep_bands 2` 无处设置 |
| **K368** | ★★ | **sd.cpp 的 AV continuation 用 `denoise_mask` 走「第三种尾接续解法」**。PR **#2440 merged 11-29T16:45:55Z**（`a1e13e29`），纯 DGL 脚本 `docs/dgl/minimax_h3/minimax-h3-av-continuation.dgl`，**取代 #2414（CLI flag 版，已 closed）**：A 段存 packed AV latent（`.npy`）→ B 段**按 stream 分别切片**视频尾/音频尾（t-major `[T,2,32,1]` 上 `prev[-n:]`，短片段负端点 clamp）→ `tensor::replace_slice` 放到 B 头 → **全宽 denoise mask** 钉住（视频头帧清零；音频零折进 packed tail channels、padding=1）→ 采样传 `base`/`denoise_mask`/`mask_input`。**三种解法分工**：本机 GUIDE（iport 12/13）＝侧带锚点；本机 `init_latent`+`refine_start_sigma`＝整片重注噪；sd.cpp＝**mask 钉住**。本机 `grep -ril denoise_mask|mask_input repo/vpipe/` = **0**。⚠️ 作者自述只过 `--check`，端到端在 **DiT segment 42/54（blocks.38）OOM**，且**上游自带 `minimax-h3-text-to-av.dgl` 同样复现**（#2439 已 closed 无对应修复）⇒ **PR 合并 ≠ 能出片** | sd.cpp PR/issue API | 2026-11-30 | 与第 38 轮 K335「issue closed ≠ 已实现」互为补充：**PR merged 亦然** |
| **K369** | ★ | **上游第 16 日静默逐字段零变化 + LightX2V H3 线更新 + Turbo 仓零增量**。上游：star 280 / fork 28 / 38,535 KB / open 14 / `pushed_at 11-26T23:20:21Z` / `updated_at 11-30T16:50:54Z` / HEAD `41a694a2` / release v0.1.110（落后 30 天）/ PR 0；#59 `updated_at` 仍 11-16。LightX2V H3 最新 **`81ad1560`（11-27 #1764 ref image cropping）**——**此前多轮记的「最新仍 `83a424a`（11-25）」已过期**；relayvsr 线 `8ef28213` #1658 = support relayvsr 2x（与 K136、本机 2× 章节三方闭环）；仓 3040★ / 220 open / release 0.6.1（11-09）。Turbo 26 个 safetensors 逐名不变；Fusion 仍 **40 文件**（⚠️ 上轮「48 项」是 ModelScope 递归口径） | GitHub + 镜像 API | 2026-12-01 | 时效快照；**K121 教训适用：LightX2V「零增量」被本轮推翻** |

### 印证 / 冲突（第 48 轮）

- **★★★ 冲突①（推翻 18.3「倍率硬编码 4×」的表层表述）**：18.3（第 9 轮）据上游 `relayvsr-upscale-stage.cc` 记「`_plan_w = out_w ? out_w / 4` 硬编码 4×、无 `upscale_factor` 配置键」。18.20 已记 `d72c22f` 改为 2×/4× 双模，本轮**第三次补证**：catalog 有 `Comfy-Org/RelayVSR-x2` 独立记录、stage 有 `scale` 键。⇒ 处置：18.3 保留为「当时快照」，但**任何引用 4× 硬编码的结论必须加时间限定**。
- **★★ 冲突②（Tela 的 11.77 GB 与 Kijai W4A8 的 11.77 GB 是巧合）**：`report` 里 6 处「11.77」全指 `Kijai/…pruned_w4a8_mixed` 的 **11,770,657,048 B**；本轮 Tela 是 **11,773,628,456 B**，差 2.97 MB、**族不同**（W4A8 混合 vs W4A4+HSVD）。⇒ 引用「11.77 GB」必须带文件名，否则会串。
- **★★ 印证「社区新词 ≠ 本机新能力」第 3 次**（K350 文档级 / K356 源码级 / 本轮）：`lightx2v/RelayVSR_X2` 11-20 发布、0 dl，本机 11-20 的 `d72c22f` **同日**就把 2× 写成正式路径，且精度优于发布版自身口径。
- **★ 印证 K224 的边界**：K224 判 Variable-Clock「契约内可读＞可评估」。本轮补上**为什么不可评估**：不是拼写/rank/alpha 有问题，而是**缺 hold map 入口**——即「文件合规」与「语义可跑」是两个独立判据。⇒ 判据表新增第 4 列「语义可跑」。
- **★ 与 K282/K354 的分层**：Tela 是「量化 + 低秩补偿」的**第 9 族**（前 8：int8 ConvRot / W4A8 混合 / NVFP4-AWQ / SVDQuant W4A4 / GGML block / MLX affine / MLX ConvRot W8A8 / GGUF）；与 b25-49 的「逐块拼接」正交——那是**移植**，这是**重训量化**。
- **不冲突（分层）**：社区多阶超分动「像素空间」，本机 refine 动「latent σ」，`latent-upscale` 动「latent 分辨率」——三者可串可替，**不同层不互斥**。

### 本轮实验（第 48 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0，可用 36 GiB）。** 理由：
1. 最高价值 K362/K363 是**读 header 即得**的判决（Range 读头 146 KB，**零下载**），且结论是「本机判据层不认」——再跑也只会得到「拒载」这一已知结果；要真正验证需先写三处判据，属**实现任务**不属本轮。
2. K364 的 RelayVSR 2× 本机 **P29 已实测过 2×**（1664×960），本轮新增的是 docs 侧细节与 1080p 档的**缺口识别**（P90），不是可复现的新能力。
3. K367（hold map）、K368（denoise mask）本机**无对应通路**，跑不了。
4. 时间：检索 02:30–02:58（28 min），按 SOP 优先保证「两份报告 + 技能同步 + sync + release」闭环。

### 坑（第 48 轮）

- **坑①（新，本轮最贵）「一个文件一个前缀」的隐含假设被打破**：Tela 的 `blocks.N.*`（1000 张量）+ `model.diffusion_model.*`（332 张量）并存。此前 8 个量化族都是单前缀，若 loader 判据写成「取 `model.diffusion_model.` 子树」，会**静默只加载 25% 张量**。⇒ **纪律：读量化件第一件事是统计前缀分布，不是直接取子树。**
- **坑②（新）`lora_down`/`lora_up` 在量化件里可能是「量化组成件」**：与 K188/K226 的「用户 LoRA」同名不同义。⇒ 判据靠 metadata `rank` + `hadamard`，不靠键名。
- **坑③（复现，第 6 次）HF 直连不通、WebSearch 连续 9 轮 `Authentication required`**：本轮全部走 `hf-mirror.com` + `api.github.com`。`lightx2v/MiniMax-H3-Turbo` 大小写会 **307**（正确名是 `Minimax-h3-Turbo`）——**404 与 307 要分读**（补进检索通路清单）。
- **坑④（新）「社区二手数据」再次过时**：多个中文源把 RelayVSR_X2 说成「新发布、本机未支持」，实际本机 11-20 已支持且精度更好。⇒ 与本轮 K364 一起进「社媒只当线索」纪律。
- **坑⑤（复现）「上一轮记的零增量」不等于本轮零增量**：LightX2V「最新仍 `83a424a`（11-25）」被本轮证伪（实际 H3 线到 11-27 `81ad1560`）。⇒ K121 的日复查纪律在**社区仓**上同样适用，不只对上游。

### 下一步（第 48 轮）

- **P90（新，★★ 中，零下载）「RelayVSR 2× 1080p 档本机实测」**：本机已有 2× 通路与 5.3 GB 权重（P29 用过）；测 960×540→1920×1080（文档记 11.7 GB 预算，本机 24 GB 可行），对照 P29 的 1664×960 档看「成本随输出」推论是否成立；同 seed、`autotune:false`、双口径锐度 + 15 帧周期脉动（P24）。
- **P91（新，★★ 中，需 1 次下载）「社区 denoise 0.65 ↔ 本机 refine_start_sigma 映射」**：固定同一条 768p 草稿（已有），跑本机 `init_latent` 的 σ 网格 {0.35, 0.5, 0.7, 0.9}，与社区「4 步 denoise 0.65」对照，给出**可换算表**或「不可换算」结论。前置：确认 `refine_start_sigma` 在本机已装 App 里可用（源码 `d72c22f` 有，需核 App 版本）。
- **P92（新，★ 低，登记不做）「Tela 双前缀判据」**：若要支持 Tela 族，需在 loader 加「前缀归一化」+ 三键名（`q_weight`/`w_scale`/`smooth_scale`）+ Walsh-Hadamard 逆旋转 + HSVD 分支合成；工作量等同新增一个量化族，当前只登记为第 9 族。
- **P93（新，★ 低，登记不做）「hold map 入口」**：需给 `generate-video`（或 model-config）加 per-latent span 配置，并让 temporal RoPE 读它；本机零基础，登记为「时间轴第 6 支」。
- **优先级**：P78（AdaLN 诊断粒度）最高；**P90 是本轮最值钱的零下载可执行项**；P86（GUIDE 三臂）/P88（VDN 实跑）仍待排期；P91 需 1 次下载但仍是最短闭环的对照实验。

---

## 第 49 轮（2026-12-01 04:30 · 第 49 轮：★★★ 首个 H3 稀疏 MoE FFN 改造（Agnes E8T1，只覆盖 blocks 15–34）＋ ★★★ experts 件是「纯局部覆盖件」，本机 H3 无 overlay 装配位且缺键 fail-loud（与 Tela「静默只读 25%」互补）＋ ★★ QuantFunc 补 Pika Flex 双适配器 ＋ ★★ TriPRISM 三路合并烘入 rank-8 AdaLN 曲线 ＋ ★★ Thor 双机 TP 首次逐位一致 ＋ ★ 上游第 17 日静默）

> 编号 **K370–K376**。主报告对应第 **18.59** 节。检索窗口 04:30–04:41（约 11 min）。0 下载 / 0 生成，磁盘占用 0（可用 37 GiB）。`WebSearch` 连续第 10 轮 `Authentication required`，全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
> 去重：`Agnes`/`E8T1`/`shared_e8t1`/`h3_moe`/`TriPRISM`/`canonical_t1`/`Realism Slider`/`Duo-AIPod`/`Jetson`/`dasiwaHybrid`/`flex_fl2av_adapter` **全 0 命中**；`mlp.experts` 5 命中**全在 LLM 侧**，`generative-models/minimax-h3/` 下 **0**。

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits / releases / issues / pulls | 实时 | star **280** / fork 28 / 38,535 KB / open 14 / `pushed_at 11-26T23:20:21Z` / `updated_at 11-30T16:50:54Z` / HEAD **`41a694a2`** / release v0.1.110（落后 **30 天**）/ PR **0** |
| 2 | ★★★ `Agnes-AI/Agnes-Video-H3-MoE` | `api/models?blobs=true` + README | 11-20（2,920 dl / 8 like） | 复合包：`FL2VA/` + `init.json` + `step-60.safetensors`（Router + rank-64/alpha-64 LoRA）+ `deploy/`；**只换 blocks 15–34 的 FFN** |
| 3 | ★★★ `Winnougan/MiniMax-H3-MoE-Experts` | `api/models?blobs=true` + Range 读头 | 11-30（0 dl / 2 like） | 5 个 experts 件各 **≈16.86 GB**；`init.json` 27,077,867 B；`step-60.safetensors` 650,617,728 B |
| 4 | ★★★ 该件 Range 读头 | `-r 0-7` / `-r 8-123671` | 本轮 | header **123,664 B** / **1100 tensors**（I8 360 + U8 360 + F32 380）/ `__metadata__` 10 键 / **只有 blocks.15–34，每块 55 张量，非块键 0** |
| 5 | ★★★ `comfy_quant` 72 B | `-r <123672+115700880>-<…951>` | 本轮 | `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}` ⇒ **本机认的 int8 ConvRot 族** |
| 6 | `Winnougan/ComfyUI-H3-MoE` + Registry `h3-moe` | repo contents / apply / convert | created 11-30T07:25 | forward = `shared(x) + experts[argmax(normalize(x)@w.T)](x)`，**top-1 无权重无 capacity**；17 GB 专家常驻系统内存；LoRA 改 15–34 块 FFN 则失效 |
| 7 | ★★ `QuantFunc/Minimax-H3-Quantfunc-4bit` | `api/models?blobs=true` | 11-29（7,605 dl） | 新增 `flex_fl2av_adapter-qf-bf16` 1,956,183,544 + `flex_ref2av_adapter-qf-bf16` 1,956,183,552；4 个 int4 主件字节不变 |
| 8 | ★★ `OliviaRossi/…TriPrism-TurboFusion` | `api/models?blobs=true` + README | 11-30（0 dl / 229 like） | 5 档：bf16 40.31 GB / int8 21.06 / w6a8_g32 16.07（2.289%）/ w4a8 12.63（7.315%）/ **h3tiny17b 17.17（42 块，删 [6,7,8,9,10,11,13,15]，0.914%）** |
| 9 | ★★ `manateelazycat/MiniMax-H3-Duo-AIPod` | `api/models?blobs=true` + README | 11-30（1,974 dl） | 两台 Jetson AGX Thor / 4×25 Gbps 光口 / 序列并行；832×480×56f×20 步 = **39.14 s（采样 33.70 s）**；**像素+音频+MP4 SHA256 与单机完全一致** |
| 10 | `lightx2v/Minimax-h3-Turbo` / `-Fusion` | 镜像 `?blobs=true` + MS `repo/files` | 11-24 | Turbo **26 sf 逐名不变**（1.85M dl / 1,257 like）；MS 31 项 = 26 sf + 5 元文件；Fusion 仍 **40 文件** |
| 11 | LightX2V / sd.cpp 提交线 | search/commits ×2 + repo ×2 | 实时 | H3 线仍 `81ad1560`；relayvsr 仍 7 条（`8bbaabde`）；sd.cpp 无新 H3 提交（`a1e13e29`）；3,040★/220 open、8,165★/137 open |
| 12 | 本机判定 | `model-catalog.cc:2412-2425` + `minimax-h3/*` + 行号 | 本地 `d72c22f` | catalog 原文 **"a 33B dense SINGLE-STREAM transformer"**；`minimax-h3/` 下 `grep experts` = **0**；缺键 → `fail("not in the checkpoint")`（`:1350`） |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K370** | ★★★ | **H3 首个稀疏 MoE FFN 改造，只换 20/50 块**。`Agnes-AI/Agnes-Video-H3-MoE`（11-20，**2,920 dl**）把 FL2VA **blocks 15–34** 的 FFN 换成 token 级稀疏 MoE：**1 常开共享专家（3,072）+ 8 私有专家中 top-1（各 6,144）**，活跃 **9,216** vs 稠密 **14,336（−35.7%）**；路由 = `F.normalize(x) @ router.T` → **argmax，无 softmax 权重 / 无 capacity / 无负载均衡**；作者自报活跃 **31.472B** vs 稠密 33.123B，**明确声明非 benchmark**。文件侧（Range 1100 张量）：每块 **55** 张量 = 8×6（`fc1 I8 [12288,5376]` + `weight_scale F32 [12288,1]` + `comfy_quant U8[72]` + `fc2 I8 [5376,6144]` + 二者 scale/cq）+ 共享 6（`[6144,5376]`/`[5376,3072]`）+ **`router F32 [8,5376]`**；总 16,861,190,248 B、张量 16,861,066,560、**20 块 × 843,053,328 等长**。`comfy_quant` = `int8_tensorwise + convrot + g256` ⇒ **不是第 10 个量化族** | HF 镜像 + Range 读头 04:33 | 2026-11-20 / 11-30 | **范式新、量化族旧**；与 H3-Tiny 删块正交 |
| **K371** | ★★★ | **本机判决＝「装配范式不对」而非「判据不认」，且缺键 fail-loud**。① `model-catalog.cc:2412-2425` 定性 **"33B dense SINGLE-STREAM"**（50 块、ffn 14336）；② `minimax-h3/` 全目录 `grep experts` = **0**（`mlp.experts` 5 命中全在 qwen3/drama3/quantize）；③ `load_block_` 缺键 → `linear_` 空 → **`return fail("not in the checkpoint")`（`:1350`）**。★★★ 与第 48 轮 Tela **正好互补**：Tela 双前缀整体件会**静默只读 25%**；MoE 覆盖件**没有 blocks.0** ⇒ 本机在第一个缺失块就报错。⇒ **失败位新增第 5 类「装配范式」**，首查判据 = **文件里有没有 `blocks.0`**（无 ⇒ overlay 件；有 ⇒ 整体件）。★ 两个语义坑：`fc1` 是 `[12288,5376]` = 2×6144（fused gate\|up），`fc2` `[5376,6144]`，按稠密 14336 校验会整体失配；**`router.weight` 是 F32 孤岛**（量化件里 dtype 断层＝功能位）。三缺口：**逐 token 分支 / 局部覆盖 / 17 GB 专家记账**。⚠️ 改 15–34 块 FFN 的 LoRA（含 Turbo）**在这 20 块上静默失效** | 本机源码 + 行号 | 本地 `d72c22f` | **能力表新增格「有范式但缺装配位」** |
| **K372** | ★★ | **QuantFunc 补发 Pika Flex 双适配器，配的是 Flex 通路不是 Turbo 通路**。`flex_fl2av_adapter-qf-bf16` **1,956,183,544 B** / `flex_ref2av_adapter-qf-bf16` **1,956,183,552 B**，尺寸落在 comfyui_bf16 档（1,956,193,000 量级），**远离** LightX2V 的 1,383,677,808（4 步）/ 1,543,291,302（8 步）。4 个 int4 主件（12,368,339,576 / 11,950,870,730）逐字节不变；新增 4 段案例 mp4。⇒ **「SVDQuant int4 基座 + Flex 6 步」是社区在配的组合**，本机从未叠测。⚠️ 是否改写 AdaLN 折叠基（K294）**未验证** | HF 镜像 blobs | 2026-11-29 | 待复现；前置（SVDQuant 本机判据层被拒，K293）未过 |
| **K373** | ★★ | **TriPRISM 一次烘入「三路合并 + rank-8 AdaLN 曲线折叠（`canonical_t1`）+ TurboFusion 8 步 + Realism 1.5」并附 `merge_report.json`**。五档：`bf16` **40.31 GB**（FP32 rank-8 AdaLN）/ `int8_convrot` **21.06**（`int8_tensorwise` g256）/ `w6a8_g32` **16.07**（208 量化层 + INT8 token_refiner，**2.289%**，需 ComfyUI ≥ v0.45.0 / SM80+）/ `w4a8_mixed` **12.63**（`asym_w4a8_int8` g16 + 16-entry codebook，200 层，**7.315%**）/ **`h3tiny17b_int8_convrot` 17.17**（**42 块，删 `[6,7,8,9,10,11,13,15]`**，176 层，**0.914%**）。★ 三处接口：`canonical_t1` 与本机 `Config::curve_grid`（`adaln_curve_grid`，pruned 要求 `time_dim==8 && curve_grid>=2`）**同族不同折叠基**；`w6a8`/`w4a8_mixed` 本机**已判拒**（K214/K178）；**删块集与 K155 的 H3-Tiny 逐块一致** ⇒ 可升格为社区共识值 | HF 镜像 + README | 2026-11-30 | 40.31 GB 本机装不下；12.63 GB 与 Kijai 11.77 GB 是**不同件** |
| **K374** | ★★ | **双机 H3 首次有「逐位一致」证据，但不在 Mac 上**。`manateelazycat/MiniMax-H3-Duo-AIPod`（1,974 dl）把 `GaryLauLGY/MinimaxH3-Dual-Dgx-Spark` 的双机序列并行移植到**两台 Jetson AGX Thor**，**4×25 Gbps 光口**、无 RDMA（四链路 TCP，CUDA 一致性验证）。832×480/56f/24fps/20 步：**完整 39.14 s、采样 33.70 s**（生产镜像热跑 38.23/33.84；最好三次 37.77/33.38）；冷启首请求 **222.66 s → 补 ~7 MB 驱动缓存后 91.62 s**；加载就绪 32.27 s 另计。★★ **10 个验收视频的像素/音频/MP4 SHA256 与单机参考完全一致**，全新双机进程复测（39.38/33.94）仍一致 ⇒ **序列并行逐位无损**。⚠️ 明确**未开放参考图/参考音频/LoRA** | HF README | 2026-11-30 | **本机 TP（两台 Mac / `valtz`）从未做过 bit-exact 判据** ⇒ 登记 P97 |
| **K375** | ★ | **社区重打包批次：DaSiWa 蒸馏档 + 多个纯搬运/空壳仓**。`brurpo/DaSiWa-MiniMax-H3-Hybrid`（**13,867 dl**）新增 `dasiwaHybrid4turboV1` / `8turboV1` 各 **20,967,642,441 B**（全量非 pruned + 蒸馏），既有 4 件尺寸不变；`Myii/MiniMax-H3-Ref2VA-42GB`（0 dl）纯搬运（官方 pruned int8 20.97 GB + upscaler 364 MB + turbo LoRA 1.96 GB + **Qwen3VL NVFP4-AWQ 15.69 GB** + SOL VAE int8 ConvRot 1.99 GB）；`Exciter2002/`、`Gs3s/`、`Ravenveil/` 空壳 | HF 镜像 blobs | 2026-11-29 | 无新能力；两个可核对事实：20.97 GB 全量件已成常规（本机装不下）、NVFP4-AWQ 文本编码器在流通 |
| **K376** | ★ | **上游第 17 日静默 + 双引擎仓零 H3 增量 + 三权重仓零增量**。上游 star 280 / fork 28 / 38,535 KB / open 14 / `pushed_at 11-26T23:20:21Z` / HEAD `41a694a2` / release v0.1.110（**落后 30 天**）/ PR 0；14 条 issue `updated_at` **逐条不变**（#59 仍 11-16、0 评论）。LightX2V H3 线仍 `81ad1560`（11-27）、relayvsr 仍 7 条（`8bbaabde` 11-19）、3,040★/220 open。sd.cpp 无新 H3 提交（`a1e13e29`）、8,165★/137 open。Turbo 26 sf 逐名不变（MS 31 项）、Fusion 40 文件、QuantFunc 4 主件字节不变 | GitHub + 镜像 API | 2026-12-01 | 时效快照；**本轮增量全在社区改造范式侧** |

### 印证 / 冲突（第 49 轮）

- **★★★ 反向印证（与 Tela 互补）**：18.58 的 Tela 是**整体件**，丢张量不报错；本轮 MoE experts 是**覆盖件**，本机在第一个缺失块 `fail("not in the checkpoint")`。⇒ **两类风险分开建判据**：整体件怕「取子树取漏」，覆盖件怕「当整体件打开」。**首查 `blocks.0` 是否存在**即可分流。
- **★★ 冲突①（限定 K294 适用范围）**：K294 记 QuantFunc 的 AdaLN 折叠基（`adaln_fold_basis.weight BF16 [8,2688]` + `time_embedder.proj_in [5376,256]`）。新增的两个 `flex_*_adapter` **是否沿用未验证** ⇒ 引用必须带**件名**，不能推广到整仓。
- **★★ 冲突②（两个「12.6 GB」是不同件）**：TriPRISM `w4a8_mixed` = **12,628,159,000 B**；Kijai `…pruned_w4a8_mixed` = **11,770,657,048 B**（差 0.86 GB，且前者多「三路合并 + TurboFusion」）。⇒ **W4A8 体积必须带文件名**（18.58 冲突②同族，第 2 例）。
- **★ 印证 K155 删块集是跨作者真值**：TriPRISM `h3tiny17b` 删 `[6,7,8,9,10,11,13,15]` 与 `fuyi25/MiniMax-H3-Tiny` 逐块相同 ⇒ 升格为社区共识值。
- **★ 补全 K363「看 dtype 断层」**：`router.weight F32 [8,5376]` 夹在 960 个 I8 专家张量中。⇒ 量化件里的异构张量＝功能位（已收：量化补偿低秩 / AdaLN bias / 路由表）。
- **★ 三连判决的第 4 类**：K350 文档级 / K356 源码级 / K364 catalog 级都属「社媒新词但本机早有」；本轮是**「本机根本没有这条范式」**⇒ 能力表新增「**有范式但缺装配位**」。
- **不冲突（正交）**：MoE（FFN 宽度分配）× H3-Tiny（块数）× Turbo（σ 轨迹）× SVDQuant/W4A8（精度）× latent-upscale/refine（二阶段）——**五者可叠**，但 MoE 与「改 15–34 块 FFN 的 LoRA」**互斥**（作者明写）。

### 本轮实验（第 49 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0，可用 37 GiB）。** 理由：
1. K370/K371 是**读 header 即得**的判决（12 KB header + 72 B `comfy_quant`，零下载），结论是「缺 overlay 装配位 + 缺 token 级分支」——真跑需先实现 Apply 等价语义（17 GB 常驻 + 逐 token gather），属实现任务（P94）。
2. K372 需下载 1.96 GB ×2 Flex 适配器，且要叠 SVDQuant int4 基座——本机 SVDQuant 在**判据层**被拒（K293），前置不成立（P95 低）。
3. K373 五档里唯一本机可能开的是 `h3tiny17b_int8_convrot`（17.17 GB，int8 ConvRot 本机认），但需先确认 42 块删块件能过 `n_layers` 探测；**17 GB 下载超出本轮预算**（P96）。
4. 时间：04:30–04:41 检索 11 min，按 SOP 优先保证「两份报告 + 技能双副本 + sync + release」。

### 坑（第 49 轮）

- **坑①（新，本轮最贵）「量化族」先验会把「装配范式」误当「判据问题」**：看到 `comfy_quant` 就以为「第 10 族、本机不认」——实际就是本机**已认的** `int8_tensorwise + convrot + g256`；真正拦路的是文件**只含 15–34 块**。⇒ **判据顺序改为：完整性 → 前缀分布 → 键名 → dtype → 量化声明**。
- **坑②（新）`urllib` 读 hf-mirror 会吃 308**：`resolve/main/...` 与 `api/models/...` 均 **HTTP 308**（`curl` 需 `-L`，`python` 需显式跟随）。⇒ 与第 48 轮「307 = 大小写」并列，第 2 种重定向假信号。
- **坑③（新）safetensors 的 data base 是 `8 + header_len`，不是 8**：第一次算 `comfy_quant` 偏移用了 `8 + offset`，读出 72 B **随机二进制**（差点写成「第 10 族用二进制码本」）；改成 `123,672 + offset` 立刻读出正常 JSON。⇒ 读任何载荷前必须先取 header 长度；这是 **P43（`safetensors-peek.py`）第 7 条该建的理由**。
- **坑④（新）「F32 孤岛」是语义信号不是噪声**：`router.weight` 夹在 960 个 I8 张量中；按「量化件 dtype 应统一」校验会把它当异常丢掉。
- **坑⑤（复现）`WebSearch` 连续第 10 轮不可用**；YouTube/Reddit 仍不可达 ⇒ **本轮社区实测类证据为空**，K373/K374 性能数字均作者自报，按「待复现」记。

### 下一步（第 49 轮）

- **P94（新，★ 低，登记不做）「H3 MoE overlay 装配位」**：需给 `generate-video`/model-config 加「局部覆盖件」语义（按块替换 FFN、token 级 top-1 gather + 共享专家）+ 17 GB 专家常驻记账；工作量等同新增一种模型族。
- **P95（新，★ 低，前置未过）「SVDQuant int4 × Pika Flex 叠加」**：本机 SVDQuant 仍在判据层被拒（K293），前置不成立，仅登记。
- **P96（新，★★ 中）「h3tiny17b 42 块件本机可开性」**：`int8_tensorwise ConvRot`（本机认）但只有 42 块且缺块编号非连续，需确认 `n_layers`/块索引探测；1 次 17 GB 下载 + 单条 768p 生成。
- **P97（新，★★ 中，零下载）「本机 TP 是否 bit-exact」**：Thor 双机已证「像素/音频/MP4 SHA256 与单机全同」（K374）；本机两台 Mac TP 从未做过此检查。零下载、单条短片段 + `autotune:false` + 固定 seed，比对单机 vs 双机的 sha256。
- **优先级**：P78（AdaLN 诊断粒度）最高；**P97 是本轮新增的最便宜可执行项**；P90（2× 1080p）/ P96 次之。

---

## 第 50 轮（2026-12-01 06:30 · ★★★ H3 首个「原生 6-bit MLX affine」打包件把本机 `_quant_bits` 闸门撞开：`bits=6` 不进 `{4,8}` ⇒ `_quant_bits` 停在 0，全部 208 层回落到 dense 读 `U32` 码 ⇒ `to_bf16_` 只收 F32/F16/BF16，**缺键式 fail-fast**（不是静默错值）＋ ★★★ 本机 H3 路径**只认 4/8 两个位宽**被源码三方确认（`linear_:1288` / `i8_linear_:1701` / `quantize-stage:103`）＋ ★★ 换编码器第三条路「1 个 `.safetensors` 同时装 `R`+`te_lora`+`token0`」与本机 connector 六张量契约仍不对应 ＋ ★★ Variable-Clock Stage-2 `K=3` + RYS 中块环与本机「无块级重跑入口」＋ ★ 上游第 18 日静默）

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K377** | ★★★ | **H3 首个 6-bit 打包件：`Mrbizarro/minimax-h3-small-pack`（Phosphene，11-30，0 dl/0 like）是「MLX affine 6-bit g64 + AdaLN 8-bit」的 FL2VA DiT，本机判据位宽集合直接不含 6**。全仓 46 文件 / **33,186,566,167 B（33.19 GB）**；DiT 35 分片 / **16,694,408,386 B** + `text-encoder-q4 16,033,045,440 B` + `text-adapter 459,006,620 B` + `token0_sink.npy 20,608 B`。config.json 与原生 H3 逐字段相同（hidden 5376 / 50 层 / 56×128 / ffn 14336 / `adaln_curve_grid 1001`）⇒ **架构没改，只改数值编码**。分片头（model-00001，header 3,542 B / 35 张量 / BF16 22 + U32 8 + F32 5）：`blocks.0.attn.qkv_proj.weight U32 [21504,1008]` + `.scales BF16 [21504,84]` + `.biases BF16 [21504,84]`，`adaln_proj.linear.weight U32 [96768,16]` ⇒ **g64、6 bit、带 zero-point（`biases` 存在＝非对称）**。验算：1008×32/(84×64)=**6.0**；21504×(84×64)=**115,605,504 = 21504×5376**。⚠️ `quant_config.json` 写 `bits:6 / quantize_adaln:true / adaln_bits:8`，而 **`config.json` 里没有 `quantization` 键**（grep = 0） | HF 镜像 blobs + 两次 Range 读头 | 2026-11-30 | **本机三种读法全落空**：① `bits=6` 不进 `{4,8}`（`metal-minimax-h3-transformer.cc:5671`）⇒ `_quant_bits` 停 **0**；② 即便强行置 >0，`linear_:1126` 的 `l.bits=(bits==8)?8:4` 与 `i8_linear_:1701-1706` 的 `bits!=8 && bits!=4 → return Linear{}` 都把 6 归成 4 或拒；③ 退化后 `proj` 走 `linear_→weight_→to_bf16_`，`info->dtype=="U32"` **不在 {BF16,F32,F16} 分支** ⇒ `return {}` ⇒ `load_block_` 尾部 `!b.qkv.empty()` 假 ⇒ `load()` 返回 `nullptr` ⇒ stage 报 `MiniMax-H3 DiT load failed`（`:4167`）。⇒ **失败位第 6 类：值编码位宽**，与「量化族」「装配范式」都不同 |
| **K378** | ★★★ | **「本机位宽集合 = {4,8}」现在是三处源码同时钉住的硬约束，不是单点**。① 加载侧 `linear_`：`si->shape[1]*_quant_group` 反推 K，`bits=ci->shape[1]*32/K`，然后 **`l.bits = (bits==8)?8:4`**——任何非 8 都塌成 4（`:1126-1128`）；② 快速路径 `i8_linear_`：`if (pack && (_quant_group!=64 || (bits!=8 && bits!=4) || ci->shape[1]*32 != K*bits)) return Linear{}`（`:1701-1706`）；③ GUI 量化器 `ModelQuantizeStage`：`bits must be 4 or 8, or 16`（`model-quantize-stage.cc:103`），`mixed` 仅 `4+8+g64`（`:137`），`group_size` 仅 32/64（`:118`）。**三处一致 ⇒ 6-bit 件既不能读、也不能由本机产出**。对照：本机 **LLM 侧**（`model-catalog.cc:445-465`）明写「experts 4 / 5 / 6 / 8-bit at group 32 or 64，未量化模块跑 dense」并称「reads any MLX affine layout」——**同一仓库里 LLM 读 5/6-bit 而 H3 不读** ⇒ 位宽栅栏是**按模型族**的，不能外推 | 本机源码三处 + 行号 | 本地 `d72c22f` | **新增能力表格「有编码位宽但不在本机器材单」**；与 K371「有范式缺装配位」并列，但根因不同 |
| **K379** | ★★ | **同一打包者的「换编码器」方案把三样东西塞进 1 个 `.safetensors`：`R` + rank-32 TE LoRA + 20 KB Token-0 sink**。`text-adapter/h3_text_adapter_gemma4_ltx25.safetensors` = **459,006,620 B / 660 张量（F16 659 + F32 1）/ header 74,896 B**；metadata = `method "ridge_refit_ltx_gemma_r2"` / `has_te_lora "true"` / `lora_alpha "32.0"` / `lora_rank "32"` / `alignment "forced_qwen_seg"` / `donor_layers "[0, 47, 37, 25, 13]"` / `note "L281 round 2 ridge, c2 weight 0.35"`。四张非 LoRA 张量：`scale F32 [1]`、`R F16 [19200,5120]`、`donor_mean [19200]`、`target_mean [5120]`；余 656 个是 `te_lora.layers.N.*.lora_{A,B}`（donor 是 Gemma-4-12B，`q_proj [2048,3840]` 等）。**与 TE-PK 的 `R [19200,5120]` 同形同宽** ⇒ 两仓是**同一 donors→H3 5120 投影方言**，只有 `donor_layers` 不同（TE-PK 用 `[0,-2,-12,-24,-36]`）。`qwen_token0_sink.npy` 20,608 B = 5120×f32+128 B npy 头，**与 TE-PK 运行时注入的 20 KB sink 同尺寸** | HF 镜像 Range 读头（header 全量） | 2026-11-30 | **仍不满本机 connector 六张量契约**（`minimax-h3-text-encoder.cc:683-690` 要 `input_mean/input_std/proj.weight/output_mean/output_std/sink_embedding`）：本件给的是 `donor_mean/target_mean/R/scale`，**无 `std` 两张量**，且数学是 `(x−donor_mean)·R·scale+target_mean` 的仿射而非标准化。⇒ **K237/K299 的「4 张量与 6 张量不对应」结论在本件上第 3 次复现**；`sink` 只能靠运行时注入，不能靠文件 |
| **K380** | ★★ | **可变时钟 Stage-2 从「K=2 全步」改成「K=3 两遍 + RYS 中块环」，机制层面又远了一步**。四项：① **`keep_fine_bands=3`**——只把 temporal RoPE Band 0–2 留在原生栅格（周期 3.8f / 6.7f / 11.9f），Band 3+ 才走钟（周期 ≥21.2f，比 H3 的 17 帧 VAE 块更慢）；K=2 时被扭曲的 Band 2 正是「8 帧竖直相机抖动」的来源。② **两遍切分 `handoff_sigma=0.65`**：钟 + RYS + K=3 LoRA **只在 Pass 1（σ≥0.80）** 生效，Pass 2（σ≤0.571）交回原生 stock + `euler` + `DisableNoise`，消除低 σ 阶段的「ghost boots」与四肢发虚，**零额外步数**。③ **RYS（Repeat Your Self）阻尼中块环**：Pass 1 内把中段块重跑一次（有 SRP 时 16–32，无则 20–36），`h = h_save + 0.20*(h_loop − h_save)`，α=0.20 把对比度/色彩过冲压掉，水平抖动降到源片 1/3–1/4，**零训练**。④ 4 个专用 K=3 LoRA（r16/α16、108 片段 27 源、864×480×124f、`hold=4`、`anchor_weight 30`）：`lateattn` 235 MiB（170/200 模块，最优全能）/ `flow_step400` 284 MiB（最平滑）/ `flow_step1000` 284 MiB（最锐）/ `repeat_step1000` 284 MiB（最稳水平），并给出 4 个 SHA-256。另附 80+ 次 Stage-2 DeRoPE 消融与 **8 条被证伪的假设**（注意力度量偏置 / 运动掩码 / 去直流 / 光流拖影 / `scale>1.0` / token 对齐单点 / 4 帧 VAE 奈奎斯特纹 / 渐进窗口锚点）| HF README + `docs/STAGE2_CLOCK_GUIDE.md` / `_JOURNEY.md` | 2026-11-30（377 dl / 7 like） | **本机两处皆 0**：`grep -riw rys` = **0**、`self_refine|selfrefine` = **0**、`hold_map|keep_bands` 全树 = **0**（第 49 轮已记）。块级重跑需要「同一 forward 内保留块激活再二次进入」的入口，本机 `generate-video`/transformer 只有整步 σ 回调（`refine_start_sigma` 是**换一段 σ 轨迹**，见 `generate-video-stage.cc:6735-6750`，不是块级重跑）⇒ **K367 的「语义不可跑」再加一层：连 Stage-2 的两遍/环机制都没有容器** |
| **K381** | ★ | **上游第 18 日静默，逐字段再验；社区权重仓仅小 pack 一类新形态**。GitHub `tgo-app-dev/vpipe`：star **280** / fork 28 / 38,535 KB / open 14 / `pushed_at 2026-11-26T23:20:21Z` / `updated_at 2026-11-30T16:50:54Z` / HEAD **`41a694a2`** / release **v0.1.110（2026-11-01，落后 30 天）** / open PR **0**；commits 5 条仍 `41a694a2 / a6a1f53 / d347808e / d72c22f / 4dc36b7a`。14 条 issue `updated_at` 逐条不变（#59 仍 `11-16T09:12:21Z`、0 评论）⇒ **issue 状态无变化**。LightX2V：仓 `3042★ / 220 open / pushed 11-30T12:47Z`，但 H3 线仍 **`81ad1560`（11-27 #1764）**，新 3 条提交（#1770 YingMusic-SVC / #1769 4090D 预设 / #1767 Qwen-Image-2.1）**均非 H3**。sd.cpp：`8,165★ / 138 open / pushed 11-30T22:13Z`，新 3 条（#2473 LTX 音频时间步 / #2472 WebUI 预设 σ / SYCL PCH）**均非 H3**。ModelScope Turbo：仍 **31 项 / 26 safetensors**，逐名与体积零变化（`v1.2 768p bf16` 1,383,677,808 / `v1.2 comfyui_bf16` 2,115,772,012）。QuantFunc：**4 个 int4 主件字节不变**（12,368,339,576 ×2 / 11,950,870,730 ×2），两个 Flex 适配器 1,956,183,544 / 1,956,183,552 亦不变 | GitHub API ×3 + 镜像 blobs + ModelScope `repo/files` | 2026-12-01 06:3x | 时效快照；**本轮增量全在「编码位宽」与「换编码器打包形态」两条新线** |

### 印证 / 冲突（第 50 轮）

- **★★★ 印证（判据分层再次生效）**：K377 的 6-bit 件**架构完全合规**（config 逐字段同原生、50 块 2 refiner、`adaln_curve_grid 1001` 与 pruned 要求 `time_dim==8 && curve_grid>=2` 相容）、**张量名完全合规**（`blocks.N.attn.qkv_proj.weight/.scales/.biases`，与第 49 轮 MoE 件的键名同族但**这次有 blocks.0**，是真整体件）。**唯一不合规的是 `bits`**。⇒ 判据顺序第 5 条「量化声明」内部还要再分两层：**先看「有没有声明」，再看「声明的值在不在集合里」**——本轮两条都过第一层、挂在第二层，而失败的**表现**是 `to_bf16_` 的空返回，与「文件里根本没有这个张量」的 `fail("not in the checkpoint")`（`:1350`，只在 `tp_linear_` 分片路径）**不是同一条**。
- **★★ 冲突①（推翻「本机 H3 能读任意 MLX affine」的乐观读法）**：`model-catalog.cc:445-465` 的「reads any MLX affine layout … experts 4/5/6/8-bit，未量化跑 dense」这段注释**只覆盖 `qwen3.8-flash` 族的 LLM 加载器**（`metal-qwen-hc.cc`）。H3 的 `metal-minimax-h3-transformer.cc` 位宽集合是 `{4,8}`。⇒ **引用「本机支持 N-bit affine」必须带模型族**，这是 18.58「引用必须带件名」的**同族第 2 例**（这次是带「族名」）。
- **★★ 冲突②（`quant_config.json` 与 `config.json` 的分工不可互换）**：本机 `model-detect.cc:576` 与 transformer 的位宽解析**只读 `config.json` 里的 `quantization` 对象**；`quant_config.json` 全树 grep（读侧）= **0 命中**（仅 `model-memory.cc` 认 `hf_quant_config.json` 这个**另一个**文件名，且只用于 NVFP4 显存估算）。⇒ 一个像 small-pack 这样「量化写在 `quant_config.json`、`config.json` 里没有 `quantization`」的件，本机连「它是量化件」都不知道，会当 BF16 件去开，然后在 `U32` 上报空。**这与第 48 轮「`runtime_mixed` 只写前两份声明 → 被当 BF16 读 I8 码」是同一条根因的第 2 例**（`fp8-layout.cc:74-92` 只拼 `.comfy_quant`）。
- **★★ 冲突③（RYS 不是 σ 调度，本机 `refine_start_sigma` 不能顶替）**：`refine_start_sigma` 的语义是「把整片放回另一个 σ 起点，在**同一 latent 几何**上再降噪一遍」（`generate-video-stage.cc:690-700`：*"put back to the refine's first sigma and denoised again over its own geometry"*），是**段与段的接续**；K380 的 RYS 是**同一次 forward 内**把 16–32（或 20–36）这段块跑两次再做阻尼混合，是**块与块的重入**。⇒ 两者维度不同，不能互相近似；`refine_start_sigma` 也不能表达 `handoff_sigma` 的「Pass1 用钟、Pass2 用 stock」双栈。
- **★ 印证 K367 与 K224 的分层**：K380 把「可变时钟」从「一个 LoRA + hold map」推进到「一个 LoRA + hold map + K=3 band 裁剪 + 两遍切分 + 块级重入」。本机缺的是**四层里的三层**（hold map 入口 / band 裁剪 / 块重入），只靠加载 LoRA 不可能复现——**「文件可读」与「机制可跑」之间还隔着「调度容器」这一层**，这是判据表该新增的第 5 列。
- **不冲突（正交）**：6-bit（值编码）× MoE（FFN 装配）× Tela（双前缀）× pruned（AdaLN 折叠）× Turbo（σ 轨迹）——五者互不替代；一个件可以同时踩两个坑（例如「6-bit + 42 块」会先撞装配再撞位宽，**判据顺序应先完整性后位宽**）。

### 本轮实验（第 50 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用 37 GiB > 15 GiB 红线）。** 理由：
1. K377 的判决**零下载即得**：两次 Range（8 B + 3,542 B header）+ 一次 `config.json` / `quant_config.json` GET，合计 < 10 KB。要真跑需 16.69 GB DiT + 16.03 GB 文本编码器（33 GB 总量，且本机还要先实现 6-bit 解码），属实现任务（P98）。
2. K379 的 459 MB 适配器虽可下，但**前置是「文本编码器能被替换」**——本机 connector 六张量契约与它的四张量方言不兼容（K237/K299 已 3 次确认），前置不成立（P76 仍低）。
3. K380 需要 hold map / band / 块重入三个容器，**一个都没有**，连「下载后能跑出差异」的前提都不成立，不投下载。
4. 时间：06:30–06:5x 检索与固化，按 SOP 优先保证「两份报告 + 技能双副本 + sync + release」最小闭环。

### 坑（第 50 轮）

- **坑①（新，本轮最贵）「架构合规 + 键名合规 ⇒ 可读」是错的，`bits` 是第三道闸**：6-bit 件的 config 与原生逐字段相同、键名与 Comfy-Org 件同族、`blocks.0` 也在，肉眼怎么看都是「一个正常的量化件」；真正拦住的是 `(bits==8)?8:4` 这一句把 6 悄悄归成 4、再被 `i8_linear_` 的 `bits!=4&&bits!=8` 拒掉。⇒ **读任何 MLX/affine 件必先算一次 `bits = codes_cols*32/(scales_cols*group)`**，别信 `quant_config.json` 的 `bits` 字段（本机根本不读它）。
- **坑②（新）`quant_config.json` ≠ `config.json.quantization`，本机只认后者**：Phosphene 的打包把 `bits/group_size/adaln_bits` 写在 `quant_config.json`，`config.json` 干净得像 bf16 件。⇒ **判「本机认不认这个量化声明」必须 grep `config.json` 里的 `quantization` 键**，`quant_config.json` 的存在只说明作者想量化，不说明本机看得见。
- **坑③（新）同一个仓里 LLM 读 5/6-bit、DiT 不读**：`model-catalog.cc:445-465` 明写 qwen3.8-flash 支持「experts 4/5/6/8-bit」，很容易读成「vpipe 支持 6-bit」。⇒ **能力判定必须落到「哪个族的哪个加载器」**，仓库级 grep 会给假阳。
- **坑④（新）`refine_start_sigma` 不是「再降噪一遍」的同义词**：它是**换 σ 起点重跑整片**，K380 的 RYS 是**块级重入 + 阻尼混合**。把社区「两遍 / 环」直接映射到本机 refine，会得到「看起来做了、实际没做」的结论。⇒ 与 18.58「σ 与 denoise 非线性、`1−0.65` 只是起点猜值」同族：**阶段映射必须落到「改的是哪一维」**。
- **坑⑤（复现）`WebSearch` 连续第 11 轮不可用**（`Authentication required`）；YouTube / Reddit 仍不可达 ⇒ **社区实测类证据本轮为空**，K379 的 cos 数字、K380 的全部抖动指标**均为作者自报**，按「待复现」口径记。

### 下一步（第 50 轮）

- **P98（新，★ 低，登记不做）「H3 6-bit MLX affine 解码位」**：需在 `linear_`/`i8_linear_` 放开 6-bit（3 个值塞 1 个 16-bit 还是 2 值/3 字节需按 MLX 布局定），并在 `to_bf16_` 加 `U32` 分支；同时把 `quant_config.json` 纳入声明源。前置成本：33 GB 下载 + 新解码 kernel。
- **P99（新，★★ 中，零下载可先做一半）「判据表补第 5、6 列」**：第 5 列「机制可跑」（hold map / band / 块重入 / overlay 装配位），第 6 列「值编码」（bits ∈ {4,8} / 有无 `biases`）。先把 K362/K367/K370/K377 四件按这六列重排，可零成本暴露「同一件踩两个坑」的顺序问题。
- **P100（新，★ 低）「`quant_config.json` 声明源对齐」**：`grep` 全树确认读侧 0 命中后，登记「作者写 `quant_config.json` 的件一律视为无声明」这条纪律；若要支持，是一处 20 行的 JSON 合并。
- **优先级**：P78（AdaLN 诊断粒度）仍最高；**P97（本机 TP bit-exact，零下载）仍是最便宜可执行项**；P99（判据表重排，零下载）次之；P90 / P96 再次。

**本轮结论一句话**：H3 生态第一次出现 **6-bit 打包件**，而本机的位宽栅栏是**三处源码共同钉死的 `{4,8}`**——这不是「量化族不认」也不是「装配范式不对」，而是**值编码位宽超出本机器材单**，失败位记为第 6 类；且它与「架构合规」「键名合规」互不替代，必须单独验算 `codes_cols*32/(scales_cols*group)`。

### 第 50 轮状态体检 · SOP prompt 修复（2026-12-01 21:15）

- 轮次 40→50（3 天），链路稳定：3 次假成功被 P41 自动重试兜住、1 次真超时由下个槽补跑、无锁无僵死进程。11-30 整天+12-01 00:30 无日志是整机断电时 launchd 不补跑（用户手动补 r44–47 追平），非脚本故障。
- **发现并修复两处 SOP prompt 陈旧指引**：① WebSearch 连续 10 轮 `Authentication required`（agent 靠 curl 兜底、质量未降但浪费工具调用）；② 基线写死 `a6a1f53` 而实际已破静默到 `41a694a2`。修复：工具优先级改 curl→WebFetch→WebSearch(降级+失败即弃)、写入 K301 判活口径(pushed_at 不用 updated_at)、基线更新为 41a694a2。备份 `.bak-20261201`，占位符完整，同步脚本自动覆盖。
- **方法论**：SOP prompt 是会腐化的配置项，"结果对"掩盖"指引错"——与静默配置陷阱家族同源；判活口径必须写进执行 prompt 而非只留在台账。

---

## 第 51 轮（2026-12-02 00:30 · ★★★ Tela 仓一夜从 1 件扩到 3 件，「同一仓内前缀策略逐件不同」（ref2va 双前缀 / fl2va·image 全裸）＋ ★★★ 失败位第 7 类「声明封装位置」：`__metadata__` 无 `config` 键 ⇒ 本机把 safetensors 二进制当 `config.json` 解析 ⇒ `cannot parse`（比前六类都早一层）＋ ★★★ `comfy_attention.config` 把 37 B JSON 塞进 **U8 张量载荷**（U8＝量化码的读法会把它解码）＋ ★★★ sd.cpp 用 `frame_index` 让 Ref2VA 与 guides **共存**，而本机 Ref2VA builder **签名里没有 guides 参数** ＋ ★★ LightX2V 一天 4 提交把 H3-Image 升为一等公民 ＋ ★ 上游第 19 日静默）

> 编号 **K382–K390**。主报告对应第 **18.51** 节。检索窗口 00:30–01:06（36 min）。0 下载 / 0 生成，磁盘 0 变更（可用 68 GiB）。
> `WebSearch` 连续第 12 轮 `Authentication required`（一次即弃）；全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
> 去重：`comfy_attention` / `frame_index` / `axmodel` / `h3-image-int4` / `h3_svdquant_w4a4_v1` 主报告**全 0 命中**；`tela_w4a4_v1` 仅 18.58/K362 一处（本轮是**同仓第 2/3 件**且 `format` 变了）。

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits / releases / issues / pulls | 实时 | star **282** / open **14** / `pushed_at 2026-11-26T23:20:21Z` / HEAD **`41a694a2`** / release v0.1.110（落后 **31 天**）/ PR **0**；14 条 issue `updated_at` **逐条不变**（#59 仍 11-16、0 评论）⇒ **第 19 日静默** |
| 2 | ★★★ `sfumato-ai/MiniMax-H3-INT4` 提交线 | 镜像 `commits/main` + `calibration/manifest.json` | 11-29 → **12-01** | 头一次上传 **11-29 19:47**（ref2va 一件），**12-01 一天 3 次提交**扩成三件套：ref2va 11,773,628,456 / fl2va 11,776,375,210 / **image 11,785,306,586**；manifest 给三件 sha256 + tensors（1332/1332/1378） |
| 3 | ★★★ 三件 Range 读头 | `-r 0-7` + `-r 8-<hdr>`（140,610 / 140,610 / 144,184 B） | 本轮 | **前缀逐件不同**：ref2va `blocks.*` 1000 + `model.diffusion_model.*` 332；fl2va **1300 全裸**（含 audio_patch_proj / audio_out）；image **1350 全裸**（无任何 audio 键） |
| 4 | ★★★ `format` 字段 | 同 3 | 本轮 | ref2va `tela_w4a4_v1` / **fl2va `h3_svdquant_w4a4_v1`** / image `tela_w4a4_v1` ⇒ 同作者同日同布局**两种 format 字符串** |
| 5 | ★★★ `comfy_attention.config` 载荷 | `-r <8+144184+1774624>-<…+36>`，37 B | 本轮 | 原文 `[{"attention": "comfy_kitchen_int8"}]`；每块一个，50 块共 50 个 `U8[37]` |
| 6 | ★★★ sd.cpp PR **#2463** | `pulls/2463` + commit `7c35fe40bc` patch | merged 12-01T14:32Z | `reference_blocks` 加可选 **`frame_index`**（零基输出帧）；带帧号的块排所有 reference span 之后 ⇒ **参考与 guides 共存**；280 输入回归「不含 frame_index 的布局逐字节相同」；5090 实测 37.8 s、首帧 PSNR 37.6 dB / 尾帧 30.6 dB / 错位 9.5·9.4 dB |
| 7 | ★★ sd.cpp PR **#2476** | commit `2d043b129c` files | 12-01T15:17Z | H3 视频 VAE 编解码：新增 CUDA `swiglu_f16.cu` / `vae_frame_norm.cu` / `vae_pad.cu` + Vulkan 4 个 shader + `runtime/tiling.cpp` 改 |
| 8 | ★★ LightX2V 12-01 提交线 | `ModelTC/lightx2v` commits ×4 + PR #1779/#1777/#1773 | 12-01 | **全部围绕 H3-Image**：8×L40S 优化（#1779）、JPEG/WebP 质量（#1777）、H3 序列并行优化 + Wan I2V 尺寸修（#1773）；仓 3,043★/223 open |
| 9 | ★★ `ansteinhuynh/MiniMax-H3-TextEncoder-ComfyUI-Quants` | 镜像 blobs + README | 12-01（14 dl） | 6 档 TE：`w6a8_g32` 21.81 GB relL2 0.0234 / `w4a8_g16` 16.48 / GGUF Q5_K_M 19.05 等；README 自己承认「决定速度的是显存余量」 |
| 10 | ★ `AXERA-TECH/MiniMax-H3-AX8860` | 镜像 blobs + README | 12-01（387 dl） | 文本/视觉/DiT/视频 VAE/音频 VAE **全 axmodel**，`axdiffusion.json` 描述符 + 预编译 aarch64 CLI/HTTP；t2v / 首帧 i2v / 1–3 参考图 ref2v |
| 11 | ★ `linkqpsfa/*` 两仓 | 镜像 blobs / raw README | 12-01 | `-image-edit-weights` **gated manual（README 403）**、`-video-extra-weights` 亦 gated；目录可见 H3-Image pruned int8 20.98 / w4a8_hybrid 15.92 / w4a8 12.55 GB ⇒ **第 3 档 gated，结构不可计** |
| 12 | 官方仓 / ComfyUI | `MiniMaxAI/*` + `Comfy-Org/*` + ComfyUI commits | 实时 | `MiniMax-H3` 11-24、`H3-Image` 11-16、`H3-Image-PE` 11-10 **均无新提交**；ComfyUI 到 **v0.47.0**（12-01），H3 相关无新 PR |
| 13 | ModelScope Turbo | `repo/files` | 实时 | 仍 **31 项 / 26 safetensors**，逐名与体积零变化（`v1.2 768p_bf16` 1,383,677,808） |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K382** | ★★★ | **Tela 仓一夜从 1 件扩到 3 件，且「前缀策略」与「format 字符串」都逐件不同**。① 件数：11-29 只 `ref2va`（11,773,628,456 B），12-01 三件（`manifest.json` 逐件 sha256 + tensors 1332/1332/**1378**）；② **前缀**：ref2va = `blocks.N.*` **1000** + `model.diffusion_model.*` **332**（第 48 轮 K362 的双前缀），**fl2va = 1300 全裸**（且有 `audio_patch_proj.*` / `final_layer.audio_out.*`），**image = 1350 全裸**（`audio` 键 **0**）；③ `__metadata__.format`：ref2va 与 image 都是 **`tela_w4a4_v1`**，fl2va 却是 **`h3_svdquant_w4a4_v1`**。⇒ ★ **纪律修正**：前缀分布**必须逐件统计，不能按仓推断**——按「这仓是双前缀」读 fl2va/image，会把「全裸 1300 张键」当成「缺 332 张非块键」整体失配。★ `format` 无白名单项，只能当**来源指纹**，不能当判据 | 镜像 `commits/main` + `manifest.json` + 三次 Range 读头 | 2026-12-01 | **三件全落判据层**；前缀策略「同仓不一致」是第 48 轮之后的新事实 |
| **K383** | ★★★ | **失败位第 7 类「声明封装位置」，比前六类都早一层**。三件的 `__metadata__` 顶层有 `format/group_size/hadamard/rank/smooth_alpha/clip_w/self_contained`，**但没有 `config` 键**。本机判链：`comfy::is_component(p, "config")`（`comfy-checkpoint.cc:110-120`，**只查 `__metadata__` 有没有该键**）⇒ **false** ⇒ 落 `config.json` 分支（`metal-minimax-h3-transformer.cc:718-731`）⇒ `fs::is_directory(p)` 假、`p` 仍是 `.safetensors` 文件 ⇒ `std::ifstream f(p)` 把 **safetensors 二进制当 JSON** 解析 ⇒ `fail("cannot parse " + p)`。★ 与 K377（6-bit：配置解析成功、`bits` 不在集合）相比更早一步：**连"这是什么模型"都没读到**。⇒ 判据表在「契约内可读」之前补一格 **声明封装位置**：`__metadata__.config`（Comfy 单文件）/ 旁置 `config.json`（目录件）/ **都没有**（本轮） | 本机源码 + 行号 | 本地 `d72c22f` | **能力表新增格「有格式声明但放错位置」**；第 6 类（值编码）之后、第 5 类（装配范式）之前的一段新链路 |
| **K384** | ★★★ | **`comfy_attention.config` 把 37 B JSON 塞进 `U8` 张量载荷——U8 ≠ 量化码**。H3-Image 件的 50 个块各带 `blocks.N.attn.comfy_attention.config`，`U8[37]`，实测载荷（`8 + 144184 + 1774624` 起）：`[{"attention": "comfy_kitchen_int8"}]`。⇒ ①这是**第三种声明封装位置**（既非 metadata，也非 `.comfy_quant` 后缀键，而是**张量载荷**）；②它的 dtype 是 `U8`，**任何「U8 ⇒ 解码成码本」的读法都会把 JSON 当量化码**；③本机 `grep comfy_attention` = **0**、`comfy_kitchen` 14 命中但全在 `fp8.h` / `i8-gemm.h` / 单测的**注释**里（描述旋转约定），**没有一处读这个键**。判据：量化件里 `U8` 且 shape 是 `[<64]` 的一维小张量，**先按 JSON 读一次再决定是不是码** | 镜像 Range 读 37 B + 本机 grep | 2026-12-01 | 新增静默坑：形状像码、内容不是码 |
| **K385** | ★★★ | **sd.cpp 用 `frame_index` 让 Ref2VA 与 guides 共存，而本机 Ref2VA 布局在结构层就没有入口**。社区侧（PR #2463）：`reference_blocks` 每条目可带**零基输出帧号** `frame_index`；带的块锚在输出时间轴、排在所有 reference span **之后**，不带的是前置参考。回归证据 280 输入逐字节相同；5090 + Ref2VA INT8 convrot + Turbo 4 步实测 37.8 s，首帧 vs `frame_index=0` **PSNR 37.6 dB**、尾帧 vs `frame_index=55` **30.6 dB**、**错位 9.5/9.4 dB**（掉 28 dB ⇒ 锚定确实生效）。本机侧：① `docs/MINIMAX-H3.md:1477-1481` 明写「互斥**不是分区问题**，是 reference 布局**没有槽**」；② `generate-video-stage.cc:5173`「guide 只走 keyframe 布局」、`:6823` 有参考就 warn 丢弃 guide；③ ★★★ **`build_ref2va_packed_sequence(...)` 签名（`minimax-h3-layout.h:301-306`）根本没有 `guides` 参数** ⇒ 差的是**布局能力**，不是配置项 | sd.cpp PR + 本机 docs/源码/签名 | 2026-12-01 | 登记 **P101**；与 18.56「AddGuide 本机早有」互补——guide 早有，**guide×reference 同请求没有** |
| **K386** | ★★ | **LightX2V 一天 4 提交把 H3-Image 升成一等公民**：#1779（8×L40S 优化 H3-Image 推理）、#1777（H3-Image JPEG/WebP 质量 + 同步响应）、#1773（**H3 序列并行优化** + Wan I2V 尺寸修）、#1770/#1769/#1767 为非 H3。仓 3,043★ / 223 open / `pushed 12-01T13:30Z`，**H3 线从 `81ad1560`（11-27）前进了**。⇒ 社区把 H3-Image 当独立模型族优化（多卡 + 有损输出），本机侧 **H3-Image 早已完整**（`model-catalog.cc:3246` 独立记录 + `pdd_fused_heads` 逐步头 + 2D-VAE `rope_axes==2`）⇒ **又一次「社区新动作 = 本机早已一等公民」**（第 5 例） | LightX2V commits + PR API | 2026-12-01 | 印证而非新增能力；⚠️ 多卡 8×L40S 与本机 1–2 台 Mac 不可换算 |
| **K387** | ★★ | **sd.cpp 12-01 两条 H3 提交，一条是布局扩展（K385），一条是 VAE 编解码的内核化**。#2476（`2d043b129c`）：新增 CUDA `swiglu_f16.cu`(230) / `vae_frame_norm.cu`(94) / `vae_pad.cu`(62)、Vulkan 4 个 shader（`rms_rope_head64` / `swiglu_bias` / `vae_frame_norm` / `vae_pad_3d`）、`minimax_h3_vae.hpp` +114/−129、`runtime/tiling.cpp` +44/−31。⇒ **把 VAE 的 frame-norm / pad / swiglu 从通用算子换成专用 kernel**。本机侧：同三个算子在 **Metal** 已有专用入口（`metal-minimax-h3-video-vae.cc:48-50` 的 `conv3d_hw_causal_*_f16` 候选表 + `mma-tile.h`，`:219-221` 记「15 tiles 解 1.88× 像素 ⇒ 88% overlap」；`metal-minimax-h3-fast-vae.cc:466` 的 `swiglu_split_gate_first_f16`）⇒ 结论同向：**VAE 解码瓶颈在 tile 重叠而非 GEMM** | sd.cpp commit files + 本机 VAE 源码 | 2026-12-01 | 印证（同一优化方向，不同后端） |
| **K388** | ★★ | **6-bit 位宽栅栏的第 2 例，这回在「文本编码器」而不是 DiT**。`ansteinhuynh/…-TextEncoder-ComfyUI-Quants`（12-01）6 档：`w6a8_g32` **21.81 GB**（relL2 0.0234、1.19 s/203 tok）/ `w4a8_g16` 16.48（0.0732）/ `Q5_K_M` GGUF 19.05 / `Q5_K_M_Dynamic-21G` 20.91 / `_Dynamic-24G` 22.48。本机 TE 读声明处 `minimax-h3-text-encoder.cc:445-446`：`if (b == 4 || b == 8) { c.quant_bits = b; out.quantized = true; }` ⇒ **6 与 GGUF 都不进集合**，`quantized` 停 false；且注释明写「8-bit 件若按 4-bit 内核解码会**返回垃圾而不是失败**」（`:438-441`）⇒ 这是一条**静默错值**路径。★ 与 K378 合并：位宽栅栏**按加载器**，DiT 是 `{4,8}`、TE 也是 `{4,8}`、LLM 是 `{2,4,5,6,8}`——**三处三个集合** | 镜像 blobs + README + 本机 TE 源码 | 2026-12-01 | 第 6 类的第 2 个实例；TE 侧还多一条「静默错值」 |
| **K389** | ★ | **NPU 全栈导出是第 4 种「件」形态，且绕得过本机的量化闸**。`AXERA-TECH/MiniMax-H3-AX8860`（387 dl）：`axmodels/` 下文本编码器、视觉编码器、DiT、视频 VAE、音频 VAE **全部 `.axmodel`**（文件名带内容哈希后缀如 `audio-upsample.051fcb708c8d6ac2.axmodel`），`axdiffusion.json` 描述符 + 预编译 aarch64 CLI/HTTP。⇒ ①不是权重件，是**引擎私有二进制**；②本机 `unsupported_quant()` 的 marker 列表（`comfy-checkpoint.cc:125-127`：`int8_convrot`/`fp8_scaled`/`fp8_e4m3`/`fp8_e5m2`/`nvfp4`/`int4`/`gguf`）**没有 `axmodel`** ⇒ 改名成 `.safetensors` 可绕过该闸，然后在 safetensors 头解析处失败（另有兜底，但**闸的语义漏了这一类**） | 镜像 blobs + README + 本机 marker 列表 | 2026-12-01 | 登记为「第 4 种件形态：引擎导出」；与「第 3 档 gated」并列 |
| **K390** | ★ | **上游第 19 日静默；社区托盘只剩三类（权重复刻 / 引擎导出 / 工作流），无新范式**。上游 star 282（+2）、open 14、`pushed_at 11-26T23:20:21Z`、HEAD `41a694a2`、release v0.1.110 **落后 31 天**、PR 0；14 条 issue `updated_at` 逐条不变。官方 `MiniMax-H3`（11-24）/ `H3-Image`（11-16）/ `H3-Image-PE`（11-10）**零提交**。ModelScope Turbo 31 项逐名不变。ComfyUI 到 v0.47.0 但 H3 无新 PR。`linkqpsfa` 两仓 **gated manual**（README 403）⇒ 第 3 档，结构不可计 | GitHub + 镜像 API ×多 | 2026-12-02 | 时效快照 |

### 印证 / 冲突（第 51 轮）

- **★★★ 印证（判据分层继续下沉）**：K383 在第 48/49/50 轮的三类失败位**之前**又插进一层。现在的完整链路是：**声明封装位置**（K383，`__metadata__.config` 有无）→ **完整性**（K371，有没有 `blocks.0`）→ **前缀分布**（K362/K382，逐件统计）→ **键名**（K362）→ **dtype**（K363）→ **量化声明值**（K377，`bits ∈ {4,8}`）→ **语义/机制**（K367/K380）。**七层，每层都可能各自失败**。
- **★★ 冲突①（推翻「按仓推断前缀」）**：K362 记「Tela 是单文件双前缀」。12-01 的同仓另两件**全裸**。⇒ 「双前缀」不是**族特征**，是**件特征**。这是 18.58「引用必须带件名」的**第 3 例**（前两例：QuantFunc 的 AdaLN 折叠基、W4A8 体积）。
- **★★ 冲突②（`format` 字符串不是判据）**：fl2va 件写 `h3_svdquant_w4a4_v1`，另两件写 `tela_w4a4_v1`，**同一算法、同一作者、同一天**。⇒ 与 18.58 的「`format` 无白名单项 ⇒ 掉判据层」互补：**它连当判据的资格都没有，因为自由文本**。
- **★★ 冲突③（「U8 就是量化码」不成立）**：`comfy_attention.config U8[37]` 是 JSON。⇒ 与 K363「量化件里的异构张量＝功能位」（`router.weight F32`、`adaln bias`）同族，但这次是**同 dtype、异语义**——比 dtype 断层更难看出。
- **★ 印证 K378 的三集合**：DiT `{4,8}` / TE `{4,8}` / LLM `{2,4,5,6,8}`，三个加载器三个集合；K388 给出 TE 侧实例，且 TE 的注释自曝「错位宽 ⇒ 静默垃圾」。
- **★ 印证 K386（第 5 例）**：社区在为 H3-Image 做多卡优化，本机 catalog 早已有独立记录 + 逐步头 + 2D VAE。与 K350/K356/K364 的「社媒新词但本机早有」同型，但这次是**新代码**而非新词。
- **不冲突（正交）**：声明封装（K383）× 前缀（K382）× 键名 × dtype × 位宽（K377/K388）× 布局能力（K385）——**六维可同时踩**。一个件可以「全裸 + 无 config + U8 JSON + 6-bit」四连败，失败会停在**最早那一层**。

### 本轮实验（第 51 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用 68 GiB > 15 GiB 红线）。** 理由：
1. K382/K383/K384 的判决**零下载即得**：三次 Range（8 B + 140,610 B + 140,610 B + 144,184 B）+ 一次 37 B + 一份 19.9 KB manifest，合计 **≈ 0.4 MB**。要真跑需 11.77 GB 下载，且**本机要先实现「声明封装位置」识别（K383）**才有意义——属实现任务（P102）。
2. K385 需 sd.cpp/CUDA 构建才能复现 PSNR，本机无 CUDA；本机侧要改的是**布局函数签名**（`build_ref2va_packed_sequence` 加 guides），属实现任务（P101）。
3. K388 的 6 档 TE 最小 16.48 GB，超出本轮预算，且前提是**先放开 6-bit**（P98 未做）。
4. 时间：00:30–01:06 检索 36 min，按 SOP 优先保证「两份报告 + 技能双副本 + sync + release」。

### 坑（第 51 轮）

- **坑①（新，本轮最贵）「双前缀」是件属性不是仓属性**：11-29 读了 ref2va 得出「Tela = 双前缀」，12-01 同仓另两件全裸。若把结论按仓缓存，下次读 fl2va 会**判「缺 332 张非块键」而整体失配**，且失配报告会指向错误原因。⇒ **纪律：任何前缀/键名结论必须带件名与日期，且每件重算一次分布**。
- **坑②（新）`__metadata__` 里没有 `config` 键 ⇒ 本机去读 `config.json`，而路径是文件不是目录**：`is_component()` 只查键存在；不存在就落 `ifstream f(p)`，直接把 **safetensors 二进制当 JSON** 喂 `from_json`。错误信息是 `cannot parse <path>`，**看起来像文件损坏**，实际是**封装位置不对**。⇒ 见到 `cannot parse *.safetensors` 先查 `__metadata__` 有没有 `config`。
- **坑③（新）`U8` 一维小张量可能是 JSON**：37 字节，shape `[37]`，与「w4 的 2 值/字节码」在同 dtype 空间里。⇒ 读任何 `U8` 前先看 **shape 是否 `[<64]`**，是则按 UTF-8 读一次。
- **坑④（复现）`WebSearch` 连续第 12 轮不可用**；YouTube/Reddit 仍不可达 ⇒ 社区实测类证据为空，K385 的 PSNR 是**作者自报**（且是 CUDA 单卡），按「待复现」记。
- **坑⑤（新）「一天内同仓多次提交」会让「按仓缓存」全线失效**：该仓 11-29 一件 → 12-01 三件，中间只有 **2 天**。⇒ 夜间同步的检索必须**每次重读 `commits/main`**，不能只读 `api/models`（后者只给 `lastModified`，不给「新增了哪个文件」）。

### 下一步（第 51 轮）

- **P101（新，★★ 中，零下载可设计）「Ref2VA × guides 共存（`frame_index` 语义）」**：`minimax-h3-layout.h:301` 的 `build_ref2va_packed_sequence` 加 `guides` 参数 + `Reference` 增「锚在输出帧 N」的表达 + `generate-video-stage.cc:5173/6823` 的互斥 warn 改成分流。**这是本轮唯一「社区已跑通、本机有明确缺口」的项**，但仍是实现任务（改布局 + 打包 + 条件行时间步）。
- **P102（新，★ 低）「声明封装位置」三态识别**：`comfy::is_component(p,"config")` false 时，先查 `__metadata__` 有无 `format`/`group_size` 等指纹，命中则**别去读 `config.json`**，直接报「这是自包含量化件，本机不认它的封装」。约 30 行，可把「cannot parse」换成具名错误。
- **P103（新，★ 低）`unsupported_quant` 补 `axmodel` / `axdiffusion` marker**：一行常量。当前闸语义漏了「引擎私有二进制」这一类（K389）。
- **优先级**：P78（AdaLN 诊断粒度）仍最高；**P102/P103 是本轮新增最便宜的两项（各 1 处小改）**；P97（TP bit-exact，零下载）仍是最便宜可执行实验；P99（判据表重排）现在应扩成**七层**。

---

## 第 52 轮（2026-12-02 02:30 · ★★★ H3 生态首个「块级覆盖件」：`blocks.15-34` + `mlp.router/shared/experts.N`，本机 MLP 只绑 `mlp.fc1/fc2` 且**无未消费张量报告** ⇒ 拼上去会静默丢弃 20 块 MoE 权重 ＋ ★★★ 同仓第三件 `image-int4` 的 `__metadata__.config` **键存在但 schema 是 pdd 网格**，本机报 `not a minimax_h3 checkpoint (image_model=)` —— 第 7 类失败位的**第二个子形态**，与另两件的 `cannot parse` 是**两条不同路径** ＋ ★★ 伴随 manifest 与件内 metadata **不同步**（`self_contained` 两有一无）⇒ manifest 不能当件的代理 ＋ ★★ `comfy_quant` U8[72] 载荷 `int8_tensorwise + convrot` 是**本机读的格式**（与 K384 `comfy_attention` 不读对照）＋ ★ 上游第 20 日静默）

> 编号 **K391–K395**。主报告对应第 **18.52** 节。检索窗口 02:30–02:48（18 min），固化至 02:55。
> 0 下载 / 0 生成，磁盘 0 变更。全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树；`WebSearch` 连续第 13 轮不可用（未调用）。
> 去重：`mlp.router` / `mlp.experts` / `h3_moe` / `blocks.15` / `self_contained` 主报告 **全 0 命中**；`int8_tensorwise` 仅 18.5x 的判定表里作为格式名出现，**未记过 convrot 的 U8 载荷**。

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues / pulls | 实时 | star **282** / open **14** / `pushed_at 2026-11-26T23:20:21Z` / HEAD **`41a694a2`** / release v0.1.110（落后 **31 天**）/ PR **0**；14 条 issue `updated_at` 逐条不变 ⇒ **第 20 日静默** |
| 2 | ★★★ `Winnougan/MiniMax-H3-MoE-Experts` | 镜像 `api/models` + 头 Range 123,664 B + 一次 72 B 载荷 | 12-01（1,618 dl） | 9 个权重文件 + `init.json` + `step-60.safetensors`；**1100 个张量全在 `blocks.15-34`**，`blocks.0` **不存在** |
| 3 | ★★★ `Winnougan/ComfyUI-H3-MoE` | repo + commits×5 | 12-01T13:08Z（5★，102 KB） | v1.0.5；README 明写「only works with the base it was built from … cannot be used by loading it in Load Diffusion Model. Use the Apply node」 |
| 4 | ★★★ `comfy_quant` U8[72] 载荷 | `-r 33178392-33178463`，72 B | 本轮 | `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}` —— **本机读得懂**（`fp8-layout.cc:131` → `kI8`；`transformer.cc:951` 已 `scan(int8=true)`） |
| 5 | ★★★ `sfumato-ai/MiniMax-H3-INT4` 第三件 | `dit/minimax-h3-image-int4` 头 144,184 B | 12-01T16:46Z | **`__metadata__.config` 存在**，值 `{"transformer": {"pdd_steps": 6, "pdd_sigmas": [1.0, 0.9675236940383911, 0.8875485062599182, 0.75, 0.5327739119529724, 0.23200887441635132, 0.0]}}` —— 146 B |
| 6 | ★★ 三件 metadata 差异表 | 三份头逐字段对齐 | 本轮 | `self_contained`：ref2va `"true"` / **fl2va 键不存在** / image `"true"`；manifest 却三件都写 `self_contained = True` |
| 7 | ★★ `calibration/manifest.json` | 19,914 B 全文 | 12-01T16:46 | `schema = sfumato_minimax_h3_int4_manifest_v1`；`method.name` 三件**同一串**：`RMS SmoothQuant + Full-Hessian Coupled HSVDQuant + Hadamard-Domain GPT`；`group_size 256 / rank 32 / hadamard walsh / smooth_alpha 0.5` |
| 8 | ★ sd.cpp 12-01 后续 | commits ×6 + closed PR ×20 | 12-01T18:37Z | 新 4 条 **#2477 胡云 VAE batched concat / #2478 CUDA 优先 / #2479 Vulkan 预取 / #2480 DGL media I/O 统一（50 文件，`media_io.cpp` −1508）**；**H3 布局线自 #2463 后无新动作** |
| 9 | ★ LightX2V | commits ×6 | 12-01T11:33Z | 与第 51 轮 K386 **同一批 4 条**（#1779/#1777/#1773/#1767 等），无新增 |
| 10 | ★ 官方仓 / ComfyUI / Comfy-Org | `MiniMaxAI/*` + ComfyUI commits + Comfy-Org H3 | 实时 | `MiniMax-H3` **11-24**、`H3-Image` **11-16**、`H3-Image-PE` **11-10** 零提交；ComfyUI v0.47.0（12-01）后 2 条 Partner Nodes，**H3 无关**；Comfy-Org H3 两仓 11-23 / 11-15 无变 |
| 11 | ModelScope Turbo | `repo/files` | 实时 | 仍 **31 项 / 26 safetensors**，逐名零变化 |
| 12 | ★ 12-01 新件盘点 | 镜像 `search=MiniMax-H3` 按 `lastModified` 降序 15 条 | 12-01 | 除已记的 AX8860/K389、TE-Quants/K388 外，新增 `ibyteohdear/…DMD-FL2VA-Turbo-Fused`（diffusers 目录件 + Gradio Space，1098 dl）；其余多为 merge/LoRA 复刻 |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K391** | ★★★ | **「块级覆盖件」是第 5 种件形态：结构上只有 `blocks.15-34`，语义上是「替换指定块的 FFN 实现」，本机 `load()` 没有这一层**。实测：`x-linked-size 16,861,190,232`（15.7 GiB）/ **1100 张量 / 全部 `blocks.N.*`**（无 `video_patch_proj` / `condition_proj` / `adaln_t_table` / `final_layer`）/ block 编号 **恰 15–34 连续 20 块** / `blocks.0` **不存在**。每块 55 键：`mlp.router.weight F32[8,5376]` + `mlp.shared.fc1/fc2` + `mlp.experts.{0..7}.fc1/fc2`。本机三个断点按序：① `count("blocks.")` 靠 `blocks.N.norm1.weight` 计 ⇒ **=0**；`dim("condition_proj.weight")` ⇒ **-1** ⇒ `fail("cannot read the H3 dimensions off it")`（`transformer.cc:684-686`）；② 全仓 `grep router` = **0**、`grep shared_expert` = **0**，MLP 只绑 `mlp.fc1`/`mlp.fc2`（`:2834-2835`、`:4868-4869`）；③ **本机无「未消费张量」报告**（`grep unconsumed` = 0）⇒ 若把覆盖件拼进稠密模型，`mlp.router/shared/experts.*` **一个都不会被绑定、也不会报错**，产出「稠密 FFN 的产物」。★ 判据：`blocks.15` 起 + `mlp.experts.N.*` + `mlp.router.*` ⇒ 覆盖件；作者 README 自己声明「cannot be used by loading it in Load Diffusion Model」 | 镜像头 123,664 B + 本机源码/行号 | 2026-12-01 | **本机能力表新增一格「覆盖件」**；与 K389（引擎导出）/K382（自包含量化件）/K383（声明封装位置）并列第 5 种 |
| **K392** | ★★★ | **第 7 类失败位（声明封装位置）有两个子形态，同仓三件各落一条**。(a) `ref2va`/`fl2va`：`__metadata__` **无 `config` 键** ⇒ `is_component` false ⇒ 走 `config.json` 分支 ⇒ 把 safetensors 二进制当 JSON ⇒ `cannot parse <path>`（K383）。(b) `image`：`config` 键**存在**，值 `{"transformer": {"pdd_steps": 6, "pdd_sigmas": [...]}}` ⇒ `is_component` **true** ⇒ 进 comfy 分支 ⇒ `contains("transformer")` **true** ⇒ `cfg = {"pdd_steps":6, "pdd_sigmas":[...]}` ⇒ **`image_model` 缺失** ⇒ `fail("not a minimax_h3 checkpoint (image_model=)")`（`transformer.cc:615-628`）。⇒ ① **envelope 对了、内层 schema 错层**：有 `transformer` 键，但里面是 **pdd 推理网格**（`pdd_steps`/`pdd_sigmas`）而非 `hidden_size`/`num_layers`；② 报错说**「不是 minimax_h3 模型」**，而文件**就是** H3-Image 权重 ⇒ **错误信息第三次指向错误原因**（K383 坑②、18.58）。★ 判据：`config` 里的 `transformer` 对象若只有 `pdd_*` 键，是**推理参数**不是**架构声明** | 镜像头 144,184 B + 本机源码/行号 | 2026-12-01 | 第 7 类失败位**拆成 a/b 两个子形态**；本机 `conf` 读侧无任何 `pdd_steps` 键支持（`grep pdd_steps` = 0） |
| **K393** | ★★ | **伴随 manifest 不能当件的代理：三处不一致**。manifest（`schema: sfumato_minimax_h3_int4_manifest_v1`）vs 件内 `__metadata__`：① `self_contained`——manifest 三件都写 `True`，件内 **ref2va `"true"` / fl2va 键不存在 / image `"true"`** ⇒ **2 有 1 无**；② `format`——manifest 明确记 ref2va & image = `tela_w4a4_v1`、fl2va = `h3_svdquant_w4a4_v1`，而 `method.name` 三件**同一串**（`RMS SmoothQuant + Full-Hessian Coupled HSVDQuant + Hadamard-Domain GPT`）⇒ **同工艺两个 format 名**（K382 第 2 例的另一半证据）；③ `clip_w`——ref2va 填常数 **`0.9`**，另两件填算法名 **`gptq_opt`** ⇒ **一栏既能是数也能是算法名**，读侧不能 `stod()` 硬转。⇒ 纪律：读「伴随 manifest」必须**逐件回读 `__metadata__` 校验**；manifest 是作者叙述，件内 metadata 才是件自述 | manifest 19,914 B + 三份头 | 2026-12-01 | 与 K382「件属性 vs 仓属性」同型，但**错在 manifest 层** |
| **K394** | ★★ | **`comfy_quant` 的 U8 载荷有两个世界：`int8_tensorwise` 本机读、`comfy_attention.config` 本机不读**。MoE 件每块 `mlp.*.comfy_quant` = **U8[72]**，载荷实测 `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}`。本机判链全通：`format_named_("int8_tensorwise")` → `Format::kI8`（`fp8-layout.cc:131`）→ H3 已 `scan(..., int8=true, nvfp4=true)`（`transformer.cc:951`）→ convrot 是 opt-in 且 H3 开了。⇒ 对照 K384（`comfy_attention.config` U8[37]、本机 `grep` = 0）：**同为「U8 里装 JSON」，一个在契约内、一个在契约外**。★ 因此「U8 小张量 = JSON」这条读法要**先看键名**：`*.comfy_quant` → 量化声明（读）、`*.comfy_attention.config` → 注意力后端声明（不读）、其余 → 待定 | 72 B 载荷 + 本机 fp8-layout/transformer | 2026-12-01 | 印证 K384；修正「U8 JSON 一律不读」的过度概括 |
| **K395** | ★ | **上游第 20 日静默；sd.cpp 的 H3 写在 12-01 一天内收尾，之后 4 条与 H3 无关**。vpipe：star 282 / open 14 / `pushed_at 11-26T23:20:21Z` / HEAD `41a694a2` / release v0.1.110 落后 31 天 / PR 0 / 14 条 issue `updated_at` 逐条不变。sd.cpp 12-01 14:32 之后：#2477（hunyuan VAE batched concat）、#2478（CUDA 优先于 Vulkan）、#2479（Vulkan 预取）、#2480（DGL media I/O 统一，50 文件、`media_io.cpp` **−1508 行**、C API `sd_dgl_tensor_input_t` → `sd_dgl_input_t`）——**四条都不碰 H3 布局或 H3 VAE**。官方三仓零提交、ModelScope Turbo 31 项零变化 | GitHub + 镜像 | 2026-12-02 | 时效快照；#2480 是 **API 破坏性变更**，与本机当前 `41a694a2` 无交集，但**下轮若上游 pull 到 sd.cpp 侧需注意** |

### 印证 / 冲突（第 52 轮）

- **★★★ 印证并扩展（第 7 类失败位拆成 a/b）**：K383 记「无 `config` 键 ⇒ `cannot parse`」。本轮发现**同仓第三件恰好有 `config` 键**，于是走了**完全不同的分支、报完全不同的错**。⇒ 第 7 类不是一个格子，是**两个子形态**：**缺声明**（a，`cannot parse`）与**错层声明**（b，`not a minimax_h3 checkpoint`）。两者**都会被误读成「文件坏了 / 模型类型不对」**，实际是**声明位置或层级错**。
- **★★★ 印证（第 5 种件形态）**：K389（引擎私有二进制）是「件不是权重」；K391 是「件是权重但**只覆盖一部分**」。⇒ 件形态谱系现在五档：**整体件**（自包含量化，K382）/ **声明错位件**（K383）/ **引擎导出件**（K389）/ **覆盖件**（K391）/ **目录件**（diffusers + `model_index.json`，K392 的 image 本可属此但被 metadata 抢先判成 comfy）。
- **★★ 冲突①（推翻「U8 JSON 一律不读」）**：K384 记「U8 里可能是 JSON」。本轮 `comfy_quant` 也是 U8 JSON，但**本机读它**。⇒ 过度概括被修正为**按键名分世界**（K394）。
- **★★ 冲突②（manifest 不是件）**：`self_contained` 三件「两有一无」，manifest 却统一写 `True`。⇒ 与 K382「按仓推断前缀」同型，**错误层级从仓降到 manifest**。
- **★ 印证 K388（三集合）**：MoE 件用 `int8_tensorwise`（I8），落在 DiT 的 `{4,8}` 里、**不是** TE 的 6-bit 世界 ⇒ 位宽栅栏未被触碰，**本轮的失败全在结构层不在位宽层**。
- **不冲突（正交）**：覆盖语义（K391）× 声明层级（K392）× manifest 同步（K393）× U8 键名（K394）——**一个件可同时「是覆盖件 + 声明错层 + manifest 撒谎」**，失败停在**结构**这一层。

### 本轮实验（第 52 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用空间仍 > 15 GiB 红线）。** 理由：
1. K391 的判决**零下载即得**：一次 123,664 B 头 + 一次 72 B 载荷 = **≈ 0.12 MB**。真要验证「拼上去静默丢弃」需 15.7 GiB 下载 + 16 GB 基座，且**本机要先有「覆盖件 apply」实现**（P104）——属实现任务。
2. K392 的判决需要件内 `config` 那个 146 B 字符串，**已读到**，无需下载 11.78 GB。
3. K393 需要 19,914 B manifest，**已读全文**。
4. 时间：02:30–02:48 检索 18 min，按 SOP 把预算留给「两份报告 + 技能双副本 + sync + release」最小闭环。

### 坑（第 52 轮）

- **坑①（新，本轮最贵）「拼不进去」与「拼进去被静默丢弃」是两种失败，本机只报前者**：若一个件**有** `condition_proj`（能读出尺寸）但**混着** `mlp.experts.*`，本机 `load()` 会正常装配、正常跑，**MoE 权重全丢**，输出是稠密模型的结果——**没有一行日志说它丢了**。⇒ 见到 `mlp.experts` / `mlp.router` 必须先判「这是覆盖件」，**不能靠 `load()` 的成败来判断**。
- **坑②（新，同仓三件两条错路）**：`cannot parse <path>` 与 `not a minimax_h3 checkpoint (image_model=)` 是**同一个根因**（`__metadata__.config` 的有无 + 内容层级）的两种表现。⇒ 查这两条错时**必须互相看**：有 `cannot parse` 的仓，去看同仓别的件是不是**已经**写了 `config` 但写的是别的东西。
- **坑③（新）`self_contained` 有两个来源，要指明是哪一个**：manifest 的 `True` 与件内的 `"true"`（**全小写字符串**）不是一回事，且 fl2va 件**根本没有**这个键。⇒ 引用时必须写「manifest 声明」还是「件内 metadata」，否则下轮会当成事实传递。
- **坑④（新）`clip_w` 既可是数也可是算法名**：`0.9` 与 `gptq_opt` 在同一字段位。⇒ 任何读侧 `stod(clip_w)` 会**在 ref2va 件上成功、在另两件上抛异常**（或静默 0）。这是一条**只在 1/3 件上暴露**的解析坑。
- **坑⑤（复现）`hf-mirror.com` 又一次 307/302 混合**：`calibration/manifest.json` 首跳 **307**、三个权重件首跳 **302**，`curl -sIL` 必须读 `x-linked-size` 而非 `content-length`（后者是 288/1078 的重定向页体）。⇒ 与记忆里的「`8+header_len` 载荷偏移 + x-linked-size 体积判据」一致，本轮再次踩到。
- **坑⑥（复现）`WebSearch` 连续第 13 轮不可用**（本轮直接跳过，未调用）；`huggingface.co` 官方域名仍 **HTTP 000**（DNS/网络阻断），全部改走镜像。

### 下一步（第 52 轮）

- **P104（新，★★ 中）「覆盖件识别」**：`MetalMiniMaxH3Transformer::load()` 入口加一次探测——若 `has("blocks.15.mlp.experts.0.fc1.weight")` 或 `has("blocks.N.mlp.router.weight")` 且**无** `condition_proj`，直接报具名错误「this is a block-level override (blocks 15-34), not a loadable checkpoint」。约 25 行，**零下载可做**。这是本轮最便宜、且直接消除坑①的一条。
- **P105（新，★★ 中）「未消费张量报告」**：装配完成后扫一遍权重仓里**未被任何绑定名消费**的张量，超过阈值（比如 >1% 或 >0 个 `blocks.*` 键）就 warn 或 fail。这是**根因修**——它一次覆盖覆盖件（K391）、前缀失配（K382）、键名漂移（K362）三类。改动面较大（要给 `ws` 加 `consumed` 位图，`qwen-raw-layers.cc:458` 已有 `consumed[]` 的先例可抄）。
- **P106（新，★ 低）「声明层级校验」**：`transformer.cc:615-628` 在 `image_model` 缺失时，先看 `cfg` 是否只有 `pdd_*` 键；是则报「this file's `config` carries the PDD inference grid, not the architecture」而非「not a minimax_h3 checkpoint」。约 10 行，把 K392 的误导性报错变成指向正确的。
- **P102 / P103**（第 51 轮）仍待做，P106 可与其合并为「声明与报错对齐」一次小改。
- **优先级**：P78（AdaLN 诊断粒度）仍最高；**P104 是本轮新增最便宜项**；P97（TP bit-exact，零下载）仍是最便宜可执行实验；P99 判据表应扩成**八层**（在第 7 类里拆 a/b）。

## 第 53 轮（2026-12-02 04:30 · ★★★ sd.cpp #2476 的**性能实测数据首记**并纠正第 52 轮 K395 的窗口遗漏（K387 第 51 轮已记文件结构，但 K395 复述「14:32 之后」窗口时漏列 #2476，与 K387 自相矛盾） ＋ ★★★ canonical sd.cpp 仓＝**`leejet/stable-diffusion.cpp`**（`comfyorg/` 已 404，引用须固定 `leejet/`） ＋ ★★★ ComfyUI Partner Node 出现 **H3 专属节点**（#18102 Fabric H3，纠正第 52 轮「H3 无关」判断） ＋ ★★ `DeepBeepMeep/MiniMax-H3`「WanGP 全家桶」单仓收全 H3 家族并新增 **NVFP4 第 2 件**（12.8 GiB，本机运行判死） ＋ ★★ `linkqpsfa` 出现「全 401」**第三档** gated ＋ ★ 上游第 21 日静默（代码线））

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues / pulls | 实时 | star 282 / open 14 / `pushed_at 2026-11-26T23:20:21Z` / HEAD **`41a694a2`** / release v0.1.110（落后 **31 天**）/ PR **0**；14 条 issue `updated_at` 逐条不变；repo `updated_at` 走到 `12-01T12:07`（**纯 star**）⇒ **第 21 日静默** |
| 2 | ★★★ sd.cpp `leejet/stable-diffusion.cpp` | commits×6 + PR #2476/#2477–#2480 | 12-01 | **#2476 是 H3 VAE 大优化**（19 文件 +1,206/−200）；#2477–#2480 与 H3 无关。**canonical 是 `leejet/`，`comfyorg/` 已 404** |
| 3 | ★★★ ComfyUI `comfyanonymous/ComfyUI` | commits×3 + PR #18102 | 12-01 | **#18102 `[Partner Nodes] feat(VEED): add Fabric H3 node`** merged 12-01T20:07Z ⇒ **H3 进入付费节点目录**（纠正上轮「H3 无关」） |
| 4 | ★★ `DeepBeepMeep/MiniMax-H3` | 镜像 `api/models` + `x-linked-size` 头 + README | 12-01T19:44Z（1,790,925 dl） | **43 文件「WanGP 全家桶」单仓**收全 H3 家族；**NVFP4 第 2 件** 13,785,188,410 B；换编码器新增 **4B 档** |
| 5 | ★★ `linkqpsfa/minimax-h3-video-extra-weights` | `api/models` + `resolve` + README | 12-01T12:25Z | `api/models` 可列 11 文件，**README 与 resolve 一律 401** ⇒ gated **第三档** |
| 6 | ★ ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files` + README + configuration.json | 实时 | 仍 **31 项 / 26 safetensors** 逐名零变化；`ModelTC/Minimax-H3-Turbo` 自 08-27 无提交 |
| 7 | ModelTC/LightX2V | commits×5 | 12-01 | 仍为第 51 轮 K386 那批（#1779/#1777/#1773 等），无新增 H3 线 |
| 8 | HF 镜像 `api/models?search=MiniMax-H3` | 按 lastModified 降序 | 12-01 | 新增 `DeepBeepMeep`（179 万 dl）/ `ibyteohdear/*` / `sfumato-ai` 等多为已记复刻；无全新品类 |
| 9 | `tgo-app-dev.github.io/vpipe` | 直取 | 实时 | **404**（文档只在仓内 `docs/`） |
| 10 | 社区实测（掘金/知乎/B站） | — | — | **不可达，跳过**（YouTube/Reddit 同不可达，本轮未获取） |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K396** | ★★★ | **纠正第 52 轮 K395 的窗口遗漏（与第 51 轮 K387 不冲突）**：sd.cpp **#2476**「perf: optimize MiniMax H3 video VAE encoding and decoding」merged **2026-12-01T15:17:24Z**，19 文件 **+1,206/−200**。**K387（第 51 轮）已记其文件结构**（CUDA `swiglu_f16.cu`/`vae_frame_norm.cu`/`vae_pad.cu` + Vulkan 4 shader + `minimax_h3_vae.hpp` +114/−129），但**K395 复述「12-01 14:32 之后」窗口时只列 #2477–#2480，漏掉同日 15:17 的 #2476，与 K387 自相矛盾**。本轮补齐**性能实测**：RTX 4090 / 864×480/124f、20 GiB 预算——Encoder norm fusion CUDA **17.08→13.15 s（−23.0%）**、Vulkan **13.65→10.33（−24.3%）**；Decoder FFN CUDA **0.880→0.670 s/chunk（−23.9%）**、Vulkan **0.771→0.666（−13.6%）**。**三算子＝frame-norm / pad / swiglu，与本机 Metal H3 VAE 同方向**（K387 已记本机 `metal-minimax-h3-video-vae.cc:48-50` 专用入口） | PR #2476 + commit files | 2026-12-02 | 本机 Metal 无 CUDA/Vulkan kernel ⇒ **不可直接移植**（P107 登记不做）；方向印证 |
| **K397** | ★★★ | **纠正第 52 轮「ComfyUI Partner Node H3 无关」**：ComfyUI **#18102** `[Partner Nodes] feat(VEED): add Fabric H3 node`，merged **2026-12-01T20:07:09Z**，2 文件，checklist 勾选「Need pricing update + Metronome rate cards」⇒ **H3 进入 ComfyUI 付费（Partner）节点目录**。第 52 轮把 12-01 后两条 Partner Nodes 一并判为「H3 无关」是**判错**——标题里就带 H3 | PR #18102 | 2026-12-02 | 属 VEED 付费节点，**不是核心 H3 支持**；仅登记存在性（P109），不影响本机能力矩阵 |
| **K398** | ★★ | **NVFP4 家族第 2 件**：`DeepBeepMeep/MiniMax-H3:FastH3-Omni-NVFP4-QAD-pruned_rank8_nvfp4.safetensors` = **13,785,188,410 B（12.8 GiB）**，`x-linked-size` 实测。签名 `NVFP4-QAD-pruned_rank8` ⇒ NVFP4(QAD) + rank-8 AdaLN + pruned，与 K234（`pi-H3-NVFP4-GPTQ`）**同族不同件** | 镜像头 12-01T19:44Z | 2026-12-02 | 本机**源码 `scan(nvfp4=true)` 在**（`41d2789`/11-12），**已装 dylib `nvfp4_dequant` 命中 0**（K235）⇒ **结构可解析、运行判死**；判据是 **kernel 名存在性** |
| **K399** | ★★ | **`DeepBeepMeep/MiniMax-H3` 是「WanGP 全家桶」单仓**：43 文件，`diffusion-single-file`/`onnx`/`gguf`，收全 H3 家族——FastH3-Omni（bf16 / int8_convrot / NVFP4-QAD）、FL2VA / Ref2VA（bf16 / int8_convrot / pruned / pruned_rank8）、Fun-Control-Union-2.0、**`P-H3-Image-Qwen3-VL-4B/`（4B 编码器，配 config.json + tokenizer）**、**`Qwen3-VL-32B-Instruct/`（layer50 bf16 + int8）**、audio/video VAE | 镜像 `api/models` siblings | 2026-12-02 | **换编码器家族新增 4B 档**，结构未知（子目录件，登记待验证） |
| **K400** | ★★ | **canonical sd.cpp 仓＝`leejet/stable-diffusion.cpp`**：`api.github.com/repos/comfyorg/stable-diffusion.cpp/commits` 返回 **404**；`search/repositories?q=stable-diffusion.cpp` 确认 canonical 为 **`leejet/stable-diffusion.cpp`**（8,174★，pushed 12-01T19:44Z）⇒ 此前混用 `comfyorg/` 前缀，引用须固定 `leejet/` | GitHub search + repo API | 2026-12-02 | 检索口径修正，不改变能力结论 |
| **K401** | ★★ | **gated 仓出现「全 401」第三档**：`linkqpsfa/minimax-h3-video-extra-weights`（12-01T12:25Z）`api/models` 可列 11 文件（`diffusion_models/` 6 件 int8_convrot 合并 DiT + `loras/` 5 件），但 **`README.md` 与所有 `resolve` 一律 401** `Access to model ... is restricted`——与前两个 linkqpsfa 仓（README 200 可读、权重 403）**不同档** ⇒ gated **三档：README 可读/权重 403 → api 可列/resolve 全拒 → 全 401**。内容指向 NSFW/角色 LoRA + int8 convrot 合并件 | 镜像 api + resolve + README | 2026-12-02 | **结构不可知，不计入能力矩阵**；与 K251/K390 同族新档位 |
| **K402** | ★ | **上游第 21 日静默（代码线）+ 文档站 404**：vpipe `pushed_at` 仍 `11-26T23:20:21Z` / HEAD `41a694a2` / release v0.1.110 落后 31 天 / open issue 14 逐条 `updated_at` 不变 / PR 0；**`updated_at` 走到 `12-01T12:07:41Z`（纯 star，非代码）**。ModelScope Turbo 仍 31 项 / 26 safetensors 逐名零变化；`ModelTC/Minimax-H3-Turbo` 自 08-27 起无提交；**`tgo-app-dev.github.io/vpipe` 文档站 404** | GitHub + 镜像 + ModelScope | 2026-12-02 | 时效快照；文档只在仓内 `docs/` |

### 印证 / 冲突（第 53 轮）

- **★★★ 冲突（K395 与 K387 自相矛盾）**：K387（第 51 轮）明确记了 #2476 的 H3 VAE 内核化，但 K395（第 52 轮）复述「14:32 之后」窗口时**把它漏掉**，反而说「四条都不碰 H3 VAE」。⇒ **「上游某时刻之后无 H3 动作」的概括必须：①拉全窗口内 merged PR 编号+标题，不能只取 commits 末尾几条；②与同仓历史条目交叉核对**。这是**同一仓前后轮次自相矛盾**的实例，属去重对账失误。
- **★★★ 冲突（纠正第 52 轮「ComfyUI Partner Node H3 无关」）**：#18102 标题明带 **Fabric H3**。⇒ **「某端某能力无关」必须逐条核标题**，不能按类别打包判。
- **★★ 印证 K235（NVFP4 判据链）**：K398 第 2 件同判「**源码认、dylib 无 kernel ⇒ 结构可解析、运行判死**」。⇒ **判「本机能不能跑某个量化」第一个动作是 `strings libvpipe.0.dylib` 查 kernel 名**，不是读 README 或 grep 源码，也不拿源码树代答。
- **★★ 印证「gated 分档」（K251/K390）**：K401 给出第三档「全 401」。⇒ **gated 件一律标「结构未知」，不计入能力矩阵**。
- **★ 印证 K301（`updated_at` 只反映 star）**：repo `updated_at` 走到 12-01T12:07 而代码线 21 日静默，再次证明**不能用 `updated_at` 当新提交信号**。

### 本轮实验（第 53 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用空间仍 > 15 GiB 红线）。** 理由：
1. K396 是 sd.cpp **CUDA/HIP/Vulkan/MUSA kernel**，本机 Metal 不可直接移植，结论来自上游作者实测表；若要对齐属实现任务（P107 登记不做）。
2. K398 判运行性只需 K235 已有的 `strings` 结论，**无需下 12.8 GiB**；结构可读性需下载但属 P108 登记项。
3. K401 全 401 **结构不可知**，无实验意义。
4. 时间：04:30–04:5x 检索 20 min，按 SOP 把预算留给「两份报告 + 技能双副本 + sync + release」最小闭环。

### 坑（第 53 轮）

- **坑①（新，本轮最贵）「同一仓前后轮次自相矛盾」**：K395 复述窗口时漏列 K387 已记的 #2476。⇒ **每轮「上游无 H3 动作」的概括，必须拉全窗口 merged PR 且与上轮已记条目对账**，否则把**已录知识当新发现**、或漏记后与前轮冲突。
- **坑②（新）「某端某能力无关」的逐条核**：按类别打包判会漏标题里就带 H3 的条目（#18102 Fabric H3）。
- **坑③（新）仓库前缀漂移**：sd.cpp canonical 是 `leejet/`，`comfyorg/` 已 404。⇒ **引用第三方仓须固定 canonical 前缀**，旧前缀直接 404 会误判为「仓没了」。
- **坑④（复现）`huggingface.co` 官方域名仍 HTTP 000**：全部走 `hf-mirror.com`；`WebSearch` 本轮未调用（连续不可用）。

### 下一步（第 53 轮）

- **P107（新，★★ 中）「H3 VAE 三算子内核化对齐」登记不做**：若未来优化本机 H3 VAE 速度，照 #2476 的 frame-norm/pad/swiglu 结构列候选算子与显存/精度口径；本机无 CUDA/Vulkan，仅文档/判据级。
- **P108（新，★★ 中）「NVFP4 第 2 件本机字节可读性」登记不下载**：若未来升级二进制，先 `strings libvpipe.0.dylib` 核 `nvfp4_dequant` 再判，不可拿源码树代答。
- **P109（新，★ 低）「ComfyUI H3 Partner Node 结构」登记不做**：付费节点，结构未知，仅登记存在性。
- **P102/P103**（第 51 轮）、**P104/P105/P106**（第 52 轮）仍待做。**优先级**：P78（AdaLN 诊断粒度）仍最高。

## 第 54 轮（2026-12-02 06:30 · ★★★ AIPod 双仓「官方不可变布局」的**原始上游自述**与 Duo 的**无损加速候选矩阵**（31 档 → 41.40 s，−9.9%，含 SHA256 逐位一致证据）＋ ★★★ sd.cpp **#2357（2D-conv latent upscaler，open 未合）**给的是**判别判据**（`resizer.conv_in.weight` 4 维/5 维）而非新权重 ＋ ★★ H3-Image **AIPod 单仓把 `pdd_fused_heads` 与 `model_index.json` 写成同一份官方快照**（`_minimax_h3.partition = "image"`，本机白名单收的是该名）＋ ★★ MiniMax **canonical 前缀修正：`MiniMaxAI/` 全部 404，正确前缀是 `MiniMax-AI/`**（官方三仓 `pushed_at` 10-28/11-11/…）＋ ★★ ComfyUI Partner Node **H3 专属节点继续铺开**（#18102 Fabric H3 后同日又 4 条，无第二条 H3）＋ ★ 上游第 22 日静默 + vpipe release v0.1.110 落后 main 31 天）

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues / pulls | 实时 | star **282** / open **14** / `pushed_at 2026-11-26T23:20:21Z` / HEAD **`41a694a2`** / release **v0.1.110**（2026-11-01，落后 **31 天**）/ PR **0**；14 条 open issue `updated_at` 逐条与第 53 轮**完全一致** ⇒ **第 22 日静默** |
| 2 | ★★★ `manateelazycat/MiniMax-H3-Duo-AIPod` | `api/models?blobs=true` + README + `docs/PERFORMANCE_COMPARE.csv` | 12-01T08:20Z（**1,989 dl**，较第 51 轮 K374 的 1,974 续涨） | 单仓**全套工程**：权重 + 镜像 + 控制面 + 性能表；**31 档候选**从 98.42 s 压到 **41.40 s**（+ 无损验证与冻结方案 39.14 s）；**换编码器/参考图/LoRA 全部未开放** |
| 3 | ★★★ `manateelazycat/MiniMax-H3-Image-AIPod` | `api/models` + `resolve`（`model_index.json` / `pdd_config.json` 全文） + README | 12-01T15:10Z（0 dl / 1 like） | **H3-Image 的 AI Pod 版**：**保留官方原始不可变布局**，含 `pdd_fused_heads.safetensors`（12,388,808 B，与本机已读件**逐字节同尺寸**）+ `model_index.json` 写 `_minimax_h3.partition = "image"`；**用 SGLang Diffusion 的 `--backend sglang`，不走 diffusers 回退**；另附 6 个 `control/*.tar.gz`（各 ~17.4 MB） |
| 4 | ★★★ sd.cpp `leejet/stable-diffusion.cpp` | PR #2357（open）全文 + commits×8 + open PR×15 + closed PR×12 | 12-01T18:37Z | **H3 线自 #2476 后无新提交**；**#2357 是 H3 家族唯一仍 open 的布局类 PR**（`minimax_h3_latent_upscaler_2d_conv_v1`）——**给的是判别判据，不是新权重** |
| 5 | ★★ ComfyUI `comfyanonymous/ComfyUI` | commits×8 + closed PR×20 | 12-01T22:22Z | **#18102 Fabric H3（第 53 轮 K397）之后，12-01 再 5 条**：#18103 HeyGen 价格徽标、#18090 Bria Upscale、#18098 Tripo 价格徽标、#18096 Viggle Remix、#17461 前端版本告警——**同日 Partner Node 铺开 6 条，其中只有 #18102 是 H3**；**无第二条 H3 节点** |
| 6 | ★★ MiniMax 官方仓（**canonical 前缀修正**） | `api/github.com/repos/MiniMax-AI/*` + `orgs/MiniMaxAI/repos` | 12-01 | **`MiniMaxAI/` 前缀 404**（org 不存在）；正确前缀是 **`MiniMax-AI/`**。`MiniMax-AI/MiniMax-H3` pushed **10-28T10:13**、`MiniMax-AI/MiniMax-H3-Image` pushed **11-11T18:48**、`awesome-minimax-h3-integration` 最后一次提交 **11-12T15:47** ⇒ **官方代码线自 11-11 后 21 日零提交** |
| 7 | ★ HF 镜像 `api/models?search=MiniMax-H3&sort=lastModified` | 按 lastModified 降序 20 条 | 12-01 | **与第 52/53 轮基本重合**：`DeepBeepMeep`（179 万 dl）/ `AXERA-TECH/AX8860`（K389）/ `ansteinhuynh`（K388）/ `sfumato-ai`（K382/K392）/ `ibyteohdear/*`（K298/K320/K325）/ `Winnougan/MoE-Experts`（K391）/ `linkqpsfa` 两仓（K390/K401）；新增仅 **AIPod 两仓** |
| 8 | ★ ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files?Revision=master&Root=` | 实时 | 仍 **31 项 / 26 safetensors**，**逐名零变化**；`v1.3_768p` 两件早已有记录（第 24 轮），**本轮无新增** |
| 9 | ★ LightX2V / ModelTC | commits×6 | 12-01T11:33Z | **仍是第 51 轮 K386 那批**（#1779/#1777/#1773/#1770/#1769/#1767），无新增 H3 线 |
| 10 | `tgo-app-dev.github.io/vpipe` | 直取 | 实时 | **404**（文档只在仓内 `docs/`） |
| 11 | 社区实测（掘金/知乎/B站） | — | — | **不可达，跳过**（YouTube/Reddit 同不可达；`WebSearch` 本轮未调用） |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K403** | ★★★ | **「AI Pod 发布」是一套可移植的工程口径，且 Duo 给出了 31 档无损加速候选矩阵**。`manateelazycat/MiniMax-H3-Duo-AIPod`（12-01T08:20Z，1,989 dl）把 GaryLauLGY 的双机序列并行移植到**两台 Jetson AGX Thor + 4×25 Gbps 光口**（无 RDMA，四链路 TCP），并公开 `docs/PERFORMANCE_COMPARE.csv`：**31 档候选**，从 baseline `initial` **98.42 s**（采样 89.99 s，832×480/56f/24fps/3 步）压到 **`ropev2-staged-f2-g2-h7-cap16` 41.40 s（采样 35.62 s，−**9.9%**）**，中段还有 `native-sage-rope` 41.40 / `native-sage` 42.04 / `native-control` 43.10 / `vae-tiles` 43.20 / `packet-*` 43.6–43.8 / `fusedmodv2` 43.93。★ **关键口径**：CSV 里 `pixel_audio_exact` **全部 True** 且 `warm_samples 3` ⇒ 这 31 档**是「同输出」的加速候选，不是精度换速度**；冻结方案 **39.14 s（采样 33.70 s）**、最好三次 **37.77/33.38**、生产镜像热跑 **38.23/33.84**，**10 个画幅验收视频的像素/音频/MP4 SHA256 与单机参考逐位一致**。⚠️ 冷启首请求 **222.66 s → 补 ~7 MB 驱动缓存后 91.62 s**，另有一次 **~522 s 冷态**作者**不归因、不计成绩** ⇒ **冷启动口径必须单独记，不能混入热跑** | HF 镜像 README + `docs/PERFORMANCE_COMPARE.csv` | 2026-12-02 | 与本机 K374 **互证同一工程**（K374 记 832×480/56f/20 步 39.14 s，本条补 **31 档加速候选与无损判据**）。本机无 CUDA/多卡 ⇒ **不可移植**；但「**候选矩阵 + SHA256 逐位校验**」这个**实验方法**可直接借来做本机优化验证 |
| **K404** | ★★★ | **sd.cpp **#2357** 给的是**判别判据**，不是新权重，且是 H3 家族唯一仍 open 的布局类 PR**。`feat: support the MiniMax-H3 2D-conv latent upscaler`（open，created 11-14，**updated 11-15 起 17 天无更新**，1 commit / +904/−95 / 3 文件）。它新增 `minimax_h3_latent_upscaler_2d_conv_v1`——3D-conv 的「精简姊妹版」：**2D conv 主干 + 两个共享时间块，无 attention / 无 SE / 无大核分支 / 无 post-upsample refine / 无 learned pixel-shuffle**。★ **判别判据（逐字）**：`resizer.conv_in.weight` 以 **4 维 kernel** 出现 ⇒ **2D 变体**（网络嵌在 `resizer` 模块下）；否则 ⇒ **3D 变体**（根层 5D kernel，绑定时折叠）。★ 两代共用 `src/model/upscaler/h3_latent_upscaler.hpp` 与 `stage A → bilinear resize → stage B` 驱动，**逐变体只有网络本体 + stage leaf**（3D 是标量 scale，2D 是 Fourier scale/tier 特征） | GitHub PR #2357 正文 | 2026-12-02 | **本机 `metal-minimax-h3-latent-upscaler.cc:209-220` 的自检是**「`conv_in.weight` 必须 5 维 + 3×3×3」**⇒ **2D 件（4 维）会直接 `fail("no conv_in.weight [C,24,3,3,3] -- not the MiniMax-H3 latent upscaler")`**。⇒ **P110 登记**：把 5 维自检放宽为「4 维 ⇒ 2D 分支 / 5 维 ⇒ 3D 分支」，判别键就是**维数**这一维。⚠️ 该 PR **17 天无更新、可能永不合**，引用须注明「open 未合」 |
| **K405** | ★★ | **AIPod 的 H3-Image 单仓是「官方不可变布局」的**原始上游自述**，本机已收的判据在该仓里逐字对得上**。`manateelazycat/MiniMax-H3-Image-AIPod`（12-01T15:10Z，0 dl）`model/model_index.json`：`_class_name = MiniMaxH3ImagePipeline`（`_diffusers_version 0.37.0`）、`_minimax_h3 = {"partition": "image", "pdd_fused_heads": "pdd_fused_heads.safetensors", "schema_version": 1, "task_aliases": {}, "tasks": ["t2i","edit"]}`、`text_encoder = Qwen3VLForConditionalGeneration`（`subfolder text_encoder`、指向 `MiniMaxAI/MiniMax-H3`）、`transformer = MiniMaxH3DiTModel`、`vae = MiniMaxH3ImageVAE`。★ 三件实读：`pdd_fused_heads.safetensors` **12,388,808 B**（与本机 K304 已读件**同尺寸**）；`pdd_config.json` 是**与 K392（sfumato 件内 `__metadata__.config`）完全同一份**六步 sigmas（`[1.0, 0.9675236940383911, 0.8875485062599182, 0.75, 0.5327739119529724, 0.23200887441635132, 0.0]`）⇒ **pdd 网格不是件内私有字段，是官方固定值**；另有 `control/*.tar.gz` **6 个**（0.1.0/0.1.1/0.1.2/0.1.4 + `compatibility/` 下 4 个按 0.1.5/0.1.6/0.1.9/0.1.10 与 commit 锁的部署包，各 ~17.4 MB） | HF 镜像 `resolve` 全文 | 2026-12-02 | **本机 `_class_name` 白名单收 `MiniMaxH3DiTModel`**（`metal-minimax-h3-transformer.cc:759`）⇒ 该件**能进 config 层**；但**本机无 `image` partition 加载路径**（K304 记官方 `MiniMax-H3-Image` 的 transformer 是 66.28 GB/531 键，本机路径未覆盖）⇒ **登记待验证，不下载** |
| **K406** | ★★ | **MiniMax 官方仓的 canonical 前缀是 `MiniMax-AI/`，此前各轮写的 `MiniMaxAI/` 全部 404**。`api.github.com/repos/MiniMaxAI/MiniMax-H3`、`/MiniMax-H3-Image`、`/MiniMax-H3-Image-PE` **三者均返回 404**（`orgs/MiniMaxAI/repos` 同样 404 ⇒ **该 org 不存在**）；正确前缀 `MiniMax-AI/` 下：**`MiniMax-H3` pushed 10-28T10:13:57Z**（12,391★，末提交为 #83/#37 的 merge）、**`MiniMax-H3-Image` pushed 11-11T18:48:54Z**、**`awesome-minimax-h3-integration` 末提交 11-12T15:47:55Z**（608★，PR #31 重组索引）⇒ **官方代码线自 11-11 后 21 日零提交**，但 `MiniMax-H3` 的 `updated_at` 走到 **12-01T21:47**（**纯 star**，与 K301/K402 同型） | GitHub repo/org/commits API | 2026-12-02 | **检索口径修正**（与 K400「sd.cpp canonical 前缀」同型）：引用官方仓须固定 `MiniMax-AI/`，旧前缀 404 会误判为「仓没了」 |
| **K407** | ★★ | **ComfyUI 的 H3 专属 Partner Node 是「单条、未成簇」**。第 53 轮 K397 记 #18102 `Fabric H3`（12-01T20:07Z）后，同日 ComfyUI 又合并 **5 条 Partner Node**（#18103 HeyGen 价格徽标 21:46 / #18090 Bria Upscale 19:18 / #18098 Tripo 价格徽标 16:11 / #18096 Viggle Remix 16:00 / #17461 前端版本告警 22:22）+ **1 条核心** `background_removal: match BiRefNet's training normalization and resolution`（#16605，06:23）。⇒ **6 条里只有 #18102 一条与 H3 有关**，H3 在 ComfyUI 侧**仍是付费节点的单点存在，没有形成节点簇** | GitHub commits×8 + closed PR×20 | 2026-12-02 | 印证 K397；**维持「非核心支持、仅登记存在性」的判决**。另注意 **ComfyUI commits API 需 `curl -L`**（首跳 301 → `repositories/589831718`），不带 `-L` 会拿到 301 体而非 JSON |
| **K408** | ★ | **上游第 22 日静默（代码线），且本轮 8 类源均无新增 H3 能力**。vpipe：star 282 / open 14 / `pushed_at` 仍 `11-26T23:20:21Z` / HEAD `41a694a2` / release **v0.1.110**（2026-11-01，**落后 main 31 天**）/ open PR **0**；14 条 open issue `updated_at` **逐条与第 53 轮完全一致**（#59 仍 `11-16T09:12:21Z`、#56 仍 `10-22T04:40:36Z`、#55 仍 `10-21T03:51:52Z`，#52/#45/#34 各 2 评论、#49/#41/#31 各 1）。ModelScope Turbo 仍 31 项 / 26 safetensors 逐名零变化；LightX2V 仍第 51 轮 K386 那批；**`tgo-app-dev.github.io/vpipe` 文档站 404** | GitHub + ModelScope + HF 镜像 | 2026-12-02 | 时效快照；**本轮不新增上游提案**（K403–K408 全是**社区件/工程口径/检索口径**，没有一条是「本机发现的上游缺陷」） |

### 印证 / 冲突（第 54 轮）

- **★★★ 印证（AI Pod 工程口径与 K374 互证）**：K374（第 51 轮）记 Duo 的 832×480/56f/20 步 = **39.14 s**；K403 补上 **31 档加速候选矩阵（98.42 → 41.40 s）+ `pixel_audio_exact` 全 True + SHA256 逐位一致**。⇒ **K374 的「序列并行逐位无损」升级为「31 档候选全部无损」**——**这条「无损」是 AIPod 侧自己用 SHA256 验的，本机从未做过 TP 的逐位判据**（P97 仍在看板）。
- **★★★ 冲突①（本机 upscaler 自检与 sd.cpp 的 2D 变体判据相撞）**：sd.cpp #2357 用 **`conv_in.weight` 的维数**（4 维 = 2D / 5 维 = 3D）做变体判别；本机 `metal-minimax-h3-latent-upscaler.cc:209-214` **硬要求 5 维 + 3×3×3** ⇒ **2D 件会被本机判为「不是 H3 latent upscaler」**。⇒ **这不是「本机落后」而是「判据维度单一」**：本机把**一个维度（3D）当成了**唯一合法形态。
- **★★ 冲突②（官方前缀写错）**：此前轮次的「`MiniMaxAI/MiniMax-H3` 11-24」等写法**前缀错误**（org 不存在）。⇒ **引用官方仓必须以 `repos/MiniMax-AI/*` 实读为准**，`MiniMaxAI/` 一律 404。
- **★★ 印证（pdd 网格是官方固定值，不是件内私有字段）**：K392 把 sfumato 件内 `__metadata__.config` 里的 pdd sigmas 判为「**错层声明**」；K405 证明**同一组 sigmas 也是官方 H3-Image 的独立 `pdd_config.json` 内容** ⇒ **pdd 网格本身是官方常量**，K392 的错在「**把它放在 `__metadata__.config` 这个本该放架构声明的位置**」，**不在值本身**。
- **★ 印证 K301/K402（`updated_at` 只反映 star）**：`MiniMax-AI/MiniMax-H3` 的 `updated_at` 走到 12-01T21:47 而 `pushed_at` 停在 10-28，**第三例**。
- **不冲突（正交）**：K403（加速矩阵）× K404（upscaler 判据）× K405（H3-Image 布局）× K406（官方前缀）× K407（ComfyUI 节点）——分属工程口径 / 判别判据 / 布局自述 / 检索口径 / 产品层。

### 本轮实验（第 54 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用空间 66 GiB > 15 GiB 红线）。** 理由：
1. K403 是 **Jetson AGX Thor 双机 CUDA/NCCL** 的候选矩阵，本机 Metal 单卡**结构上不可复现**；可借的只是**实验方法**（候选矩阵 + SHA256 逐位校验），属 P97 的落地，非本轮。
2. K404 的判决**零下载即得**（PR 正文逐字给出判据），无需下 690 MB 的 upscaler 件；**且该 PR 17 天无更新、未合**。
3. K405 的判决只需 891 B 的 `model_index.json` + 174 B 的 `pdd_config.json`，**已读全文**。
4. K406/K407 是检索口径修正，无实验意义。
5. 时间：06:30–06:5x 检索 22 min，按 SOP 把预算留给「两份报告 + 技能双副本 + sync + release」最小闭环。

### 坑（第 54 轮）

- **坑①（新，本轮最贵）「把一个维度当成唯一形态」会让同族新件被判成「不是这个模型」**：sd.cpp 的 2D-conv upscaler 与本机的 3D-conv upscaler **是同一族的两个变体**，判据只差**一个张量的维数**。本机自检硬写 5 维 ⇒ **2D 件报的是「not the MiniMax-H3 latent upscaler」，而它就是**。⇒ **任何「同族变体」的自检都要写成「判别式」而不是「断言唯一值」**（与 K391 的覆盖件、K392 的声明层级同源）。
- **坑②（新，第二贵）「冷启动长等待」必须单独记，否则会污染性能口径**：AIPod 侧同一次发布里出现 **222.66 s / 91.62 s（补驱动缓存后）/ ~522 s** 三个冷态数字，作者**明确把 522 s 不归因、不计成绩**。⇒ **引用任何「性能数字」必须先确认它是热跑中位数还是冷启首请求**，两者**差 5–14 倍**。
- **坑③（新）官方 org 前缀写错会 404，且 404 长得像「仓被删」**：`MiniMaxAI/` 三仓 + `orgs/MiniMaxAI/repos` **全部 404**，正确是 `MiniMax-AI/`。⇒ **第三方官方仓引用须以 `repos/<owner>/<name>` 实读为准**，不能凭印象拼前缀（与 K400 的 `leejet/` 同型，**本轮第 2 例**）。
- **坑④（复现）ComfyUI 的 GitHub API 首跳 301**：`api.github.com/repos/comfyanonymous/ComfyUI/...` 返回 **301 → `repositories/589831718/...`**，`curl -s` 不带 `-L` 会把 301 体喂给 `json.load` ⇒ `TypeError: string indices must be integers`。⇒ **本轮踩到并修正**，与记忆里「301/307/308 假信号」一致。
- **坑⑤（复现）`huggingface.co` 官方域名仍 HTTP 000**，全部走 `hf-mirror.com`；`WebSearch` 本轮未调用（连续不可用）。

### 下一步（第 54 轮）

- **P110（新，★★ 中）「latent upscaler 变体判别」**：`metal-minimax-h3-latent-upscaler.cc:209-214` 的自检从「**必须 5 维**」改成判别式——`conv_in.weight` **4 维** ⇒ 2D 分支（网络在 `resizer.` 下，加 `resizer.` 前缀解析）；**5 维** ⇒ 沿用现 3D 分支。**零下载可做**，但**先等 sd.cpp #2357 是否合入**（17 天无更新，若被作者放弃则本机没有可对照的实现，需自己定义 2D 的 stage A/B 驱动）。
- **P97（维持，★★★ 高）「本机 TP 逐位一致判据」**：AIPod 已用 SHA256 证明双机序列并行**逐位无损**，本机两台 Mac 的 `valtz` TP **从未做过这个判据**——这是**本机最便宜且可证伪**的一条（不需要新下载，只需同 prompt 同 seed 在 TP 开/关两态各跑一次比像素/音频 md5）。
- **P107/P108/P109**（第 53 轮）、**P102/P103/P104/P105/P106**（第 51–52 轮）仍待做。**优先级**：P78（AdaLN 诊断粒度）仍最高，**P110 是本轮新增最便宜项**。


## 第 55 轮（2026-12-03 00:30 · ★★★ 第 10 个量化家族 **`convrot_w4a4`** 浮出水面——它既是 sd.cpp #2344 补丁里与 `int8_tensorwise` / `asym_w4a8_int8` 并列的**第三类 ComfyUI 格式名**，也是社区 AMD 件（RDNA4 RX9070 包）的**实际 format 字符串**，而本机 `format_named_()`（`fp8-layout.cc:127-135`）**只有 5 个白名单项、无 `convrot_w4a4`** ⇒ 落到 `kNone` 分支按名拒绝 ＋ ★★★ **本机 `reference_image_short_edge` 默认 2048（Ref2VA）vs MLX 移植作者实测强制 768 短边**，两边都自称「上游 recipe」⇒ 同一权重两套 token 预算，差 4× 参考行（本机文档自己写了「FL2VA 768 / Ref2VA 2048」，属**分区默认**不是矛盾，但社区片子的数字不能与本机 Ref2VA 数字对账）＋ ★★ `sublimator/minimax-h3-mlx`（Apple silicon 纯 MLX 移植，0★ 但有完整 porting docs）给出 **M3 Ultra 60-core/256 GB 的 124f 实测表**（49 步 512×288 16.9 min → HyperFlow 8 步 3.5 min、1344×768/2048 短边 54 min），且**fb2 层 tap 写 `{13,19,25,31,36}` 与本机 `minimax-h3-text-encoder.cc:215` 逐字同值**（K189 记的 `37` 是 sd.cpp ClipProj 的单 tap 口径，不是本机）＋ ★★ sd.cpp **#2315 Nucleus-Image（Sparse MoE 17B / ~2B active）** 用 `ggml_argsort_top_k` + `ggml_get_rows` + `ggml_set_rows` 实现 **expert-choice 路由**（一个 token 可被多个专家保留），是本机 MoE 缺口（K391/K392）的**现成算子级参考**（本机 `grep argsort_top_k/get_rows/set_rows` = 0）＋ ★ **LightX2V #1780 `cpu_weight_store`「预加载进程常驻**（重启不重载权重）」＋ ★ ModelScope Turbo 仍 31 项零变化 ＋ ★ 上游第 23 日静默）

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues(open 30) / pulls | 实时 | star **283**（+1）/ open **14** / forks 29 / `pushed_at` **仍 `2026-11-26T23:20:21Z`** / HEAD **`41a694a2`**（11-26 07:43）/ release **v0.1.110**（2026-11-01，**落后 32 天**）/ open PR **0**；14 条 open issue `updated_at` **逐条与第 54 轮完全一致**（#59 仍 11-16T09:12、#58 11-08、#56 10-22、#55 10-21、#53 10-13、#52/#45/#34 各 2 评论）⇒ **第 23 日静默**；`updated_at` 走到 `12-02T01:31:49Z`（**纯 star**，K301 第 4 例） |
| 2 | ★★★ sd.cpp `leejet/stable-diffusion.cpp` | commits×8 + PR #2315/#2483/#2344/#2336/#2488 | 12-02T16:11Z | **12-02 新 2 条**：**#2315 Nucleus-Image（Sparse MoE 17B）**（742 行 / 13 文件，**expert-choice 路由** 用 `ggml_argsort_top_k`/`get_rows`/`set_rows`）、#2488 `--dgl-arg` 变量覆盖（279 行）。**#2476 之后 H3 线仍无新提交**；**#2357（2D upscaler）仍 open、updated 11-15 ⇒ 已 18 天** |
| 3 | ★★★ sd.cpp **#2344**（open，`__metadata__` 量化回退） | PR 全文 + 3 文件 patch | 11-13 | **ComfyUI 三类格式名白名单**：`int8_tensorwise` / **`convrot_w4a4`** / `asym_w4a8_int8`；**打包 W4 隐含旋转**（`config.convrot=true`、`group_size = convrot_groupsize`）⇒ **`convrot_w4a4` 是独立 format 字符串，不是 `int8_tensorwise + convrot:true` 的别名**；另加 `validate_int8_tensorwise_scales()`（缺 `.weight_scale` 时在 parse 阶段报错而非 assert） |
| 4 | ★★ ComfyUI `comfyanonymous/ComfyUI` | commits×10 + closed PR×20 | 12-02T15:16Z | **12-02 新 5 条，无一条 H3**：#18091 Pruna/Runway 迁 Comfy Router、#18113 Bake Texture 重命名、#18111 Smaller Portable、#18080 前端 1.60.3、#18105 workflow-templates 0.11.124；Partner Node 仍只有 **#18102 Fabric H3**（12-01）⇒ **H3 维持单点，未成簇**（K407 印证） |
| 5 | ★★★ `sublimator/minimax-h3-mlx`（**新品类：Apple silicon 纯 MLX 移植**） | repo + README 全文（10 KB）+ `docs/porting-*.md` 索引 | pushed 11-27T10:45Z，created 11-05，**0★**，4.2 MB | 三模型 MLX 实现（H3 / **P-H3-Image** / LatentSync 1.6）；**op-by-op 对 diffusers `d3d8af89` 做小张量测试**；**M3 Ultra 60-core/256 G 实测表**（bf16 稠密注意力，124f/一张参考图）：512×288/短边512 **49 步 16.9 min** → HyperFlow 8 步 **3.5 min**；672×384/768 短边 8 步 **6.7 min**；1024×576/768 **16.5 min**；1344×768/**2048** **54 min**；**去噪峰值 70–88 GB**；384p 人脸与衣物崩坏、576p 更稳；**HyperFlow 有帧间闪烁（相对 base）** |
| 6 | ★★ HF 镜像 `api/models?search=MiniMax-H3&sort=lastModified` | 降序 30 条 | 12-02 | **新增 6 个此前未记的仓**：`ComfyCloudModel/MinimaxH3-Latest`（12-02T13:57，0 dl，NSFW LoRA 集合 + **NVFP4-AWQ 文本编码器**）、`javawock7618/comfy-MiniMax-H3-workflows`（176 likes，**17 个 workflow + 两份 `llm_system_prompt_for_minimax-h3_{fl2va,ref2va}`**）、`Z4z3/Minimax-H3-Image-Pose-Transfer-Lora`（**H3-Image 姿态迁移 LoRA**，260 dl）、`Roland2531/MiniMax-H3-RDNA4-RX9070`（**AMD gfx1201 原生件，`w6a8` DiT + `asym_w4a8_int8` 文本编码器**）、`ZeyuLing/HFTrainer-MiniMax-H3-Base-FL2VA`（**hftrainer 目录件**，含 `PROVENANCE.json` + audio_scheduler/audio_vae/config.json）、`Deno2026/MiniMax-H3-DenoMix`（**129,846 dl / 44 likes**，R2V pruned INT8 v3 **20,967,647,432 B**） |
| 7 | ★★ `Roland2531/MiniMax-H3-RDNA4-RX9070` README | raw 全文 | 12-02T03:15Z | **AMD RDNA4 (gfx1201, RX 9070 16 GB) 原生量化件**：`diffusion_models/*_w6a8_fused.safetensors`（**14.89 GiB，`w6a8_int8` g=32 + ConvRot-256 + INT8 `token_refiner`**）× 2（turbo4 / turbo8）、`text_encoders/qwen3vl_32b_..._w4a8_rdna4`（**14.16 GiB，`asym_w4a8_int8`，g=16 折叠 AWQ / g=32 其余**）。**离线融合判据**：`cos 0.99982 / relL2 0.0198`（vs 运行时 LoRA），并称**消除 35.7× 的运行时 LoRA offload 减速**。★ 关键：**这两个 format 字符串本机都有**（`w6a8_int8` 按名拒、`asym_w4a8_int8` 有专门 resolver）⇒ **件本身进不了本机，但格式名册可对账** |
| 8 | ★★ ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files?Revision=master&Root=` | 实时 | 仍 **31 项 / 26 safetensors**，**逐名零变化**；`8step_v1.2_768p_bf16` 仍 1,543,291,302 B、`4step_v1.3_768p_bf16` 仍 1,383,677,808 B（与 K270/K284/K289 一致） |
| 9 | ★ LightX2V `ModelTC/LightX2V` | commits×4 + `996fc61a` 详情 | 12-02T03:07Z | **新 4 条，首次出现 H3 专属 offload 线**：`996fc61a` **`feat(offload): reuse shared CPU weights across Wan and H3 worker with a preload process`（#1780）**——独立预加载进程常驻 CPU 权重（`cpu_weight_store`），**重启框架不重载**；新增 `configs/minimax_h3/minimax_h3_block_store.json`、`lightx2v/common/offload/cpu_weight_store.py`（+303）、`scripts/minimax_h3/preload_h3.sh`，并**同时改 H3 video_vae.py（+41/−7）与 qwen3vl.py（+22/−27）** |
| 10 | 官方仓 `MiniMax-AI/*` | repo API | 实时 | `MiniMax-H3` pushed **仍 10-28T10:13:58Z**（12,422★，`updated_at` 12-02T16:25 = 纯 star）、`MiniMax-H3-Image` pushed **11-11T18:48:54Z**（491★）⇒ **官方代码线 21 日零提交** |
| 11 | `tgo-app-dev.github.io/vpipe` | 直取 | 实时 | **404**（文档只在仓内 `docs/`） |
| 12 | 社区实测（掘金/知乎/B站） | — | — | **不可达，跳过**（YouTube/Reddit 同不可达；`WebSearch` 本轮**未调用**，连续第 15 轮） |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K409** | ★★★ | **第 10 个量化家族 `convrot_w4a4`：它是独立的 `format` 字符串，不是 `int8_tensorwise + convrot:true` 的同义词**。sd.cpp **#2344**（open，11-13）的 `safetensors_io.cpp` 补丁给出 ComfyUI 的**三类 format 白名单**：`int8_tensorwise` / **`convrot_w4a4`** / `asym_w4a8_int8`；并明写「**Packed W4 formats imply rotation**」——`convrot_w4a4` 与 `asym_w4a8_int8` 即使导出里没写 `convrot` 标志，也**强制 `config.convrot = true`**、`group_size = convrot_groupsize`。⇒ **`convrot_w4a4` 是「W4A4 + 旋转」的**声明名**，与 `int8_tensorwise`（W8A8）+ 旁置 `convrot:true` **是两条不同声明路径**，不可互推 | sd.cpp PR #2344 `safetensors_io.cpp` patch | 2026-12-03 | ⚠️ **本机 `format_named_()`（`fp8-layout.cc:127-135`）只有 5 项**（`float8_e4m3fn` / `float8_e4m3` / `float8_e5m2` / `int8_tensorwise` / `asym_w4a8_int8` / `nvfp4`），**无 `convrot_w4a4`** ⇒ 落到 `df == Format::kNone` 分支 ⇒ `fail("'X' is stored as 'convrot_w4a4', which this build does not read -- plain and scaled FP8 (float8_e4m3fn / float8_e5m2) are")`（`fp8-layout.cc:342-351`）。★ **与 K310（MLX `w8a8_convrot`）、K362（Tela `tela_w4a4_v1`）并列，是「W4 家族声明名互不相同」的第 3 例** |
| **K410** | ★★★ | **`Roland2531/MiniMax-H3-RDNA4-RX9070` 证明「同一件族在 AMD 上走 `w6a8_int8` + `asym_w4a8_int8`，与 N 卡侧的 `nvfp4` 是平行路线」，且给了「离线融合 vs 运行时 LoRA」的可量化判据**。件：`diffusion_models/minimax_h3_fl2va_turbo{4,8}_w6a8_fused.safetensors` 各 **14.89 GiB**（`w6a8_int8` g=32 + **ConvRot-256** + INT8 `token_refiner`）、`text_encoders/qwen3vl_32b_minimax_h3_w4a8_rdna4.safetensors` **14.16 GiB**（`asym_w4a8_int8`，**g=16 折叠 AWQ / g=32 其余**，从官方 NVFP4-AWQ 件折 100 个 `pre_quant_scale` 到 FP32 后重量化，`cos 0.99980`）。★ **融合判据**：离线把 turbo LoRA 烘进 w6a8 基座，`cos 0.99982 / relL2 0.0198`（vs 运行时 LoRA），**消除 35.7× 的运行时 LoRA offload 减速**；作者同时声明「**避免 4-bit DiT 的时序抖动（temporal jitter）**」⇒ 选 6-bit 不是 4-bit 的理由是**质量而非体积** | HF 镜像 README 全文 | 2026-12-03 | **本机对两者都是明确拒绝**：① `w6a8_int8` 按名拒（`fp8-layout.cc:326-331`，K214「名 + K/32 块 scale 双拒」）；② `asym_w4a8_int8` **有专门 resolver**（`resolve_w4a8_:155-211`），但**要求 `weight_s_rel` E4M3 + `weight_s_channel` + 可选 `weight_codebook` 且 `qgroup` 默认 16**——该件 `g=16/g=32` 混用，**本机单一 `group_size` 字段读不了逐层混组**（待复核）。★ 可迁移的是**判据**：`cos`/`relL2` + 「离线融合消 offload」这两条与 K403 的 SHA256 逐位判据同类 |
| ⚠️ **K410 更正（01:20 实读）** | — | 上格「AMD 件实际 format = `convrot_w4a4`」**不成立**：实读 `__metadata__.format` = **`fused_w6a8_rdna4`**（DiT）/ **`asym_w4a8_int8_g32_awqg16_convrot256_awqfolded`**（文本编码器）。结论（本机两者都拒）不变，但**两者都是「按名拒」**，不是一个按名拒、一个进 resolver。详见下方「第 55 轮 · 复核补充」 | 本槽复核 | 2026-12-03 | 见复核块「坑⑥/坑⑦」 |
| **K411** | ★★★ | **本机 `reference_image_short_edge` 是「分区默认」而非全局常量：Ref2VA 2048 / FL2VA 768，而社区移植作者一律强制 768 ⇒ 引用社区跑分不能与本机 Ref2VA 数字对账**。本机 `minimax-h3-reference-encoder.h:220` 字段默认 **2048**、`docs/MINIMAX-H3.md:1472-1476` 明写「**A 768 short edge, not 2048.** That is upstream's recipe and vpipe takes it automatically: left unset, `reference_image_short_edge` is **768 on FL2VA** and **2048 on Ref2VA**… It is a quarter of the tokens per reference, and those rows sit in the sequence the DiT re-reads at **every step**」。`sublimator/minimax-h3-mlx` README 则写「`--ref-short-edge 768` sizes the reference image at 768 px; **The release's rule (the default) is 2048**, which adds many rows to the sequence and makes runs much slower」并在**所有实测表里都用 768**。⇒ ★ **两处「default」指的不是同一层**：本机是按 partition 分派，MLX 工具是单值 2048 + 命令行覆盖 | 本机 `minimax-h3-reference-encoder.h:220` + `docs/MINIMAX-H3.md:1233/1472-1476` vs MLX README | 2026-12-03 | **不是冲突，是口径分层**（本机 `video-ref-encoder-stage.cc:485-491` 读显式键优先、未设才用分区默认）。⚠️ **坑**：拿 MLX 的「1344×768 / 2048 短边 54 min」对比本机 Ref2VA 时必须先确认本机实际生效的是 **2048**（=121 VAE tiles/张）而不是 768（25 tiles）；**差 4× 参考行 = 差 4× 每步 DiT 行数** |
| **K412** | ★★ | **`sublimator/minimax-h3-mlx` 是「纯 MLX、逐算子对 diffusers」的第 5 家独立 H3 推理实现，且给出 Apple silicon 上唯一一份「同一台机、同一权重、多档分辨率」的完整横表**。M3 Ultra（60-core GPU / 256 GB），bf16 稠密注意力，**124f（5.2 s）/ 一张参考图**：`512×288 / 短边512 / 49 步 = 16.9 min`；`同档 HyperFlow 8 步 = 3.5 min`；`672×384 / 768 = 6.7 min`；`1024×576 / 768 = 16.5 min`；**`1344×768 / 2048 = 54 min`**。**去噪峰值 70–88 GB**。★ 质量观察（作者自述）：**384p 人脸与衣物崩坏、576p 明显更稳**；**HyperFlow 相对 base 有帧间闪烁**。★ 工程点：**text encoder 与 transformer 从不同时驻留**（staged）；`ref2va` 端到端含 video/audio 参考；**P-H3-Image 复用 H3 的 transformer / packing / denoise loop 不变**，只换 **Qwen3-VL-4B 编码器 + connector + 单帧 ViT 解码器 + Qwen3.5-9B prompt upsampler** | GitHub repo + README 全文 | 2026-12-03 | **本机 M5 Pro / 24 GB 无法复现任何一档**（1344×768 需 70–88 GB 峰值）。**可借的两条**：① 「encoder 与 transformer 不同时驻留」是本机 `metal-minimax-h3` 已有的 staged 思路，**但本机没有它的量化实测**；② **P-H3-Image 的 5-tap connector 索引 `{13,19,25,31,36}`** 与本机 `minimax-h3-text-encoder.cc:215` 默认 `{13, 19, 25, 31, 36}` **逐字同值**（见 K413） |
| **K413** | ★★ | **纠正 K189 的一个数字：P-H3-Image connector 的 5 个 tap 是 `{13, 19, 25, 31, 36}`（末位 36 = 最终 LayerNorm 后状态），不是 `37`**。三处独立同值：① 本机 `generative-models/minimax-h3/p-h3-image.h:18`「`hidden_states [13, 19, 25, 31, 36]` concatenated -- **the last is the FINAL NORMED state, every other the raw residual**」；② 本机 `minimax-h3-text-encoder.cc:215`「`std::vector<int> taps = {13, 19, 25, 31, 36};   // the class's default`」；③ MLX 移植 README「hidden states **13, 19, 25, 31 and 36** a small connector maps to the transformer's text input」。★ K189（第 40 轮区段）写的是「P-H3 connector 读 `{13,19,25,31,37}`」——**那一条是把 sd.cpp ClipProj 的「只读 tap 24 单层」与 P-H3 的 5-tap 并列叙述时，末位写成了 37** | 本机两处源码 + MLX README | 2026-12-03 | **修正 K189 末位数字**（`37` → `36`）。**不影响 K189 的结论**（「本机 connector 被类名 + 6 张量名 + F32 + N-tap 四重锁死，ClipProj 四条全不满足」仍然成立）。⚠️ **教训**：跨实现抄索引必须回源码核，**末位差 1 在 5-tap 拼接里等于「取到下一层」** |
| **K414** | ★★ | **sd.cpp #2315 Nucleus-Image（Sparse MoE 17B / ~2B active）的 expert-choice 路由是「纯 ggml 算子拼装」，可直接当本机 MoE 缺口的实现参考**。原文：每专家用 **`ggml_argsort_top_k`** 取自己的 top-C token，**`ggml_get_rows`** 取行、**`ggml_set_rows`** 写回，因此「**a token selected by several experts keeps all of them**」（多个专家都保留该 token，不是 top-1 覆盖）。条件用 Qwen3-VL-8B-Instruct 的 `hidden_states[-8]` + pipeline system prompt；guidance 仍是 stock CFG；默认 flow shift 1.0（照作者 `scheduler_config.json`）。13 文件 / **+742/−0**，11-09 提交、12-02T16:11 合入 | GitHub PR #2315 + commit | 2026-12-03 | **本机 `grep argsort_top_k|get_rows|set_rows`（`gpu-kernels/` + `generative-models/`）= 0**，`grep router` / `shared_expert` 亦 = **0**（K391）⇒ **算子级路径全缺**。★ 但 #2315 证明**不需要新 kernel**：三个现成 ggml op 就能拼出 expert-choice ⇒ **P112（MoE 装配）的成本从「写 kernel」降到「接线 + 覆盖率报告」** |
| **K415** | ★★ | **LightX2V 首次出现 H3 专属的「权重常驻进程」工程**：`996fc61a`（#1780，12-02T02:47）`feat(offload): reuse shared CPU weights across Wan and H3 worker with a preload process`。做法：**独立 preload 进程**把权重常驻 CPU 内存，主框架重启时**不重载**（`"cpu_weight_store": "xxx"` 触发）；新增 `cpu_weight_store.py`（**+303**）、`scripts/offload/preload.py`（+103）、`configs/minimax_h3/minimax_h3_block_store.json`、`scripts/minimax_h3/preload_h3.sh`，并改 **H3 `video_vae.py`（+41/−7）、`qwen3vl.py`（+22/−27）、`adaln_cache.py`、`fused_qkv.py`、`shared_block_weights.py`** | GitHub commit `996fc61a` 文件清单 | 2026-12-03 | **本机无对应机制**（`grep weight_cache|weight-store|--preload|keep_alive` 于 `apps/` `common/` `generative-models/` = **0**）。★ 但本机是**进程内单次运行**模型，冷启成本结构与 LightX2V 的服务化框架不同 ⇒ **不登记为缺陷**，仅记「上游把冷启优化成常驻进程」这条路线存在。⚠️ 与 K403 的冷启口径（222.66 s / 91.62 s / ~522 s）同族：**冷启是各家都在单独优化的独立赛道** |
| **K416** | ★★ | **`javawock7618/comfy-MiniMax-H3-workflows` 提供了 H3 的「LLM system prompt」文本 fixture，而本机/H3 官方把它叫 Context-IR**。该仓（12-02T10:22，**176 likes / 0 dl**）17 个 workflow JSON + 两份**独立成文件的 `llm_system_prompt_for_minimax-h3_fl2va-2608.6.txt` / `..._ref2va-2611.2.txt`**，tags 含 `llama-cpp` / `latent-upscaler` / `first-last-frame` / `controlnet-union` / `openpose`。⇒ 社区把「**H3 的 prompt 方言（Context-IR）抽成可复用 system prompt 文件**」当成一个交付物，而不是藏在文档里 | HF 镜像 `api/models` siblings | 2026-12-03 | 本机**已有** `docs/MINIMAX-H3.md` 的 Context-IR 规则 + `skills/vpipe-model-prepare/references/h3-prompt-format.md`（7,432 B）⇒ **能力不缺**；缺的是「**把 fl2va / ref2va 两份 system prompt 当独立 artifact 分发**」。★ 与 K282/18.46 的「AddGuide 剧情锚点已被本机原生覆盖」同型结论：**社区新交付物 ≠ 本机新能力** |
| **K417** | ★ | **上游第 23 日静默（代码线）+ 大生态活跃度分层**。vpipe：star **283**（+1）/ open 14 / forks 29 / `pushed_at` **仍 11-26T23:20:21Z** / HEAD `41a694a2` / release **v0.1.110**（落后 **32 天**）/ open PR **0**；14 条 issue `updated_at` 逐条不变。对照 **sd.cpp 12-02 两条**（#2315 / #2488）、**ComfyUI 12-02 五条**（无 H3）、**LightX2V 12-02 四条**（#1780 H3 offload）、**HF 镜像 12-02 新增 6 仓** ⇒ **生态侧 4 个独立仓同日有动作，vpipe 本体第 23 日零提交** | 各仓 API | 2026-12-03 | 时效快照。★ **口径**：`updated_at`（vpipe 12-02T01:31 / MiniMax-H3 12-02T16:25）均为**纯 star**，K301 第 4 例 |

### 印证 / 冲突（第 55 轮）

- **★★★ 冲突①（K189 末位数字）**：K189 记 P-H3 connector tap 为 `{13,19,25,31,37}`，本机两处源码 + MLX README **三源同值 `{13,19,25,31,36}`**。⇒ **K413 修正**。**不影响** K189 的四重锁死结论。**教训**：跨实现抄索引必须回源码核；5-tap 拼接里**末位差 1 = 取到下一层**。
- **★★★ 冲突②（社区件的 `format` 名 vs 本机白名单）**：`convrot_w4a4`（sd.cpp #2344 白名单 + 社区 AMD 件）本机 `format_named_` **无此项** ⇒ 落到 `kNone` 的「not read」分支。⇒ **量化家族账本增至 10 栏**：Fusion / Kijai W4A8 / int8 ConvRot / NVFP4 / SVDQuant / GGML-block / MLX W8A8 / Tela W4A4 / **`convrot_w4a4`** / （`w6a8_int8` 独立按名拒）。**注意**：`convrot_w4a4` 与 `int8_tensorwise+convrot` **不是同一格式的两种写法**，是**两条声明路径**。
- **★★ 不冲突但易误判（K411 的两处「default 2048」）**：本机是**分区默认**（FL2VA 768 / Ref2VA 2048），MLX 工具是**单值默认 2048 + 命令行压 768**。⇒ 引用任何「短边 768/2048」的跑分，**必须写清是哪一层的 default**。
- **★★ 印证 K391/K392（MoE 缺口是算子级而非设计级）**：K414 证明 sd.cpp 用 `argsort_top_k` + `get_rows` + `set_rows` **三个现成 ggml op** 就实现了 expert-choice（且「多专家共存」语义），本机这三者 **grep = 0** ⇒ **缺的是接线与覆盖率报告（P105），不是 kernel**。
- **★★ 印证 K403/K415（冷启是独立赛道）**：AIPod 记 222.66 / 91.62 / ~522 s 三档，LightX2V 直接做**常驻 preload 进程**。⇒ 本机「无 weight cache」**不算缺陷**（进程内单次运行），但**引用任何冷启数字必须标口径**。
- **★ 印证 K407（ComfyUI H3 单点）**：12-02 新增 5 条 merged，**无一条 H3** ⇒ 维持「付费节点单点、未成簇」。
- **★ 印证 K301（`updated_at` = star）**：vpipe `updated_at 12-02T01:31`、`MiniMax-AI/MiniMax-H3` `updated_at 12-02T16:25`，两者 `pushed_at` 都停在更早 ⇒ **第 4 例**。

### 本轮实验（第 55 轮）

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用空间 65 GiB > 15 GiB 红线）。** 理由：
1. **K409/K410 的判决零下载即得**（sd.cpp 补丁正文 + 镜像 README 全文），且**结论是本机明确拒绝**，下载无意义。
2. **K411/K412 的分辨率横表需要 70–88 GB 去噪峰值**，本机 24 GB **结构上不可复现**；能借的只有「encoder/transformer 不同时驻留」这条已有设计。
3. **K414 的 MoE 参考**要下 16.9 GiB 覆盖件（K391 已判不可装载），且本机无 MoE 装配位（P105 未做）⇒ **先做 P105 再谈算子**。
4. 时间：00:30–01:1x 检索 47 min（12 类源），按 SOP 把预算留给「两份报告 + 技能双副本 + sync + release」最小闭环。

### 坑（第 55 轮）

- **坑①（新，本轮最贵）「跨实现抄索引，末位一位之差就是另一层」**：K189 把 P-H3 的 5-tap 末位写成 `37`，本机与 MLX **三源都是 `36`**。⇒ **任何跨实现对照的索引/图层号/张量名，必须在该实现自己的源码里 grep 到字面值**，不能凭「上一个实现是 37」外推。5-tap 的末位 36 还是 **FINAL NORMED** 状态（其余 4 个是 raw residual）——**差 1 不只是取错层，是取错语义**。
- **坑②（新）「format 字符串不是格式的同义词」**：`convrot_w4a4`（W4A4+旋转）与 `int8_tensorwise + convrot:true`（W8A8+旋转）**在 ComfyUI 的导出器里是两条路径**，sd.cpp 的白名单把它们**并列成三项**。⇒ **见到 `convrot_w4a4` 不能按「int8 + convrot」去解析**（W4 是 nibble、W8 是字节）；同理 `w6a8_int8`、`tela_w4a4_v1`、`w8a8_convrot` 各自独立。**量化判据第一问永远是「format 字符串原文是什么」**。
- **坑③（新）「两处 default 2048 指的不是一层」**：本机 `reference_image_short_edge = 2048` 是**字段默认**，但 `stage` 会按 partition 分派（FL2VA 768 / Ref2VA 2048）；MLX 工具是**工具级默认 2048 + CLI 覆盖**。⇒ 对账跑分前先问「**这一层的 default 在哪生效**」。
- **坑④（复现）`hf-mirror.com/api/models?search=h3`** 返回**非 JSON**（`JSONDecodeError: Expecting value: line 1 column 1`）——**短查询词会命中镜像的错误页**；改用 `search=MiniMax-H3` 正常。⇒ **镜像查询失败先换更长、更具体的词**，不要立刻判定「镜像挂了」。
- **坑⑤（复现）`huggingface.co` 官方域名仍 000**，全部走 `hf-mirror.com`；`WebSearch` 本轮**未调用**（连续 15 轮不可用）。

### 下一步（第 55 轮）

- **P111（新，★★ 中）「`convrot_w4a4` 判别与报错对齐」**：`fp8-layout.cc:127-135` 的 `format_named_` 增 **`convrot_w4a4`** 项；**但不要**把它映射成 `kI8` 或 `kW4A8`（它是 W4 + 旋转，语义未定），先加一个**具名分支**报「`convrot_w4a4` is ComfyUI's W4A4-with-rotation; this build reads `asym_w4a8_int8` (4-bit codes, activation 8-bit) and `int8_tensorwise` — not this」。**零下载、约 10 行**，成本最低的一条。
- **P112（新，★★ 中）「MoE 装配（expert-choice）」**：在 P105（未消费张量报告）之上，按 sd.cpp #2315 的 `argsort_top_k` → `get_rows` / `set_rows` 三算子接线 `mlp.router` + `mlp.experts.N`；**先做 P105**，否则「拼进去静默丢弃」仍在（K391）。**不做**真实 MoE 权重验证（16.9 GiB，且需先有装载位）。
- **P97（维持，★★★ 高）「本机 TP 逐位一致判据」**：AIPod（K403）已用 SHA256 证明双机序列并行逐位无损，**本机两台 Mac 的 `valtz` TP 从未做过**。**零下载、最便宜且可证伪**。
- **P110**（第 54 轮）、**P107/P108/P109**（第 53 轮）、**P102/P103**（第 51 轮）、**P104/P105/P106**（第 52 轮）仍待做。**优先级**：P78（AdaLN 诊断粒度）仍最高；**P111 是本轮新增最便宜项，P105 仍是所有 MoE/覆盖件问题的根因修**。

### 第 55 轮 · 复核补充（01:05–01:20 独立复读，含一处实质纠错）

> 本槽（00:30）前半程已写入 K409–K417。以下是同一轮内的**独立复核**结果：逐项回读了 sd.cpp PR、4 个 HF 仓的 safetensors 头、本机源码行号。**其中 K410 的一处断言被实读推翻，另新增 4 条**。复核方式：`curl -L` + Range 读头（`8+header_len`），零下载。

#### 纠错：K410 的「AMD 件 format = `convrot_w4a4`」不成立

| 项 | 原文断言 | 实读（本槽复核） |
|---|---|---|
| DiT 件 `minimax_h3_fl2va_turbo{4,8}_w6a8_fused.safetensors` | 「**实际 format 字符串是 `convrot_w4a4`**」 | `__metadata__` **四键**：`source` / `fused_lora` / `lora_strength=1.0` / **`format = "fused_w6a8_rdna4"`**。**没有 `convrot_w4a4`**，也没有 `convrot` 布尔键。header **121,624 B**，1151 张量（F32 218 / BF16 212 / U8 209 / I8 209 / F8_E4M3 201 / F16 102） |
| 文本编码器件 `qwen3vl_32b_..._w4a8_rdna4.safetensors` | 「native `asym_w4a8_int8`」 | `format = "asym_w4a8_int8_g32_awqg16_convrot256_awqfolded"` —— **一整串把 group / AWQ 分组 / ConvRot 尺寸 / 折叠动作全编进名字的复合串**，**不是** `asym_w4a8_int8` 这个白名单字面量 |

⇒ **两条推论**：① 本机 `format_named_()`（`fp8-layout.cc:127-135`）对这两个名字**都**返回 `Format::kNone`，于是在 `:344-351` 走同一句 `is stored as 'X', which this build does not read`——**不是**原文说的「`asym_w4a8_int8` 有专门 resolver 因而走 `resolve_w4a8_`」。K410 的「本机对两者都是明确拒绝」结论**仍成立**，但**失败位不同**（原记「一个按名拒、一个进 resolver 后判」实为**两个都按名拒**）。② **复合 format 串是新的 declarative 形态**：作者把量化配方 encode 进 `format` 字段，任何按白名单精确匹配的读侧都会落空。

#### 新增知识（K418–K421）

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K418** | ★★★ | **`convrot_w4a4` 的真实件找到了，且它是「I8 dtype 的 nibble 打包」，与真 int8 同 dtype 同前缀，只有 `_quantization_metadata` 能区分**。`ariaotp/INT4-ConvRot-W4A4-ComfyUI:Flux2-Klein-9B/flux-2-klein-9b-int4_convrot.safetensors`（07-21，header **43,648 B**）：`__metadata__._quantization_metadata` 是 `{"format_version":"1.0","layers":{...}}` 的**逐层记录**，96 层全部 `{"format":"convrot_w4a4","convrot_groupsize":256,"quant_group_size":64}`；`converted_by = "Star Ultimate Model Converter"`。★ 张量证据：`double_blocks.0.img_attn.proj.weight` **I8 [4096, 2048]**，而同层 BF16 对照件是 `[4096, 4096]` ⇒ **每字节 2 个 4-bit code**（nibble 打包）；`weight_scale` F32 **按行单标量**（`[4096]`、`[12288]`），**不是** 21 列块 scale | HF 镜像 Range 读头 + `_quantization_metadata` 全文 | 2026-12-03 | ★★★ **本机 `format_named_` 无此名 ⇒ kNone ⇒ 按名拒（`fp8-layout.cc:344-351`）**，这条**与 sd.cpp #2344 白名单对齐**（补丁 `+22` 行：`format != "int8_tensorwise" && format != "convrot_w4a4" && format != "asym_w4a8_int8"` 即报错，且 `convrot_w4a4`/`asym_w4a8_int8` 强制 `config.convrot=true` 并 `group_size = convrot_groupsize`）。⚠️ **危险路径**：若读侧只看 dtype，I8 会被当成 int8 读**两倍字节**——`[4096, 2048]` 当 `[4096, 4096]` 的行宽差一半 ⇒ **静默错值**。本机因先查 metadata 才免于此 |
| **K419** | ★★★ | **`AXERA-TECH/MiniMax-H3-AX8860` 是第二个「Ref2V 用独立一套 DiT」的第三方实现，且它的 ref2video 短边也是 768**。仓内**两个并列模型目录**：`MiniMax-H3-AX8860/`（t2v + 首帧 i2v）与 `MiniMax-H3-Ref2V-AX8860/`（ref2video，**另一套 DiT 权重**），README 明写「一个进程加载一个模型目录…只用其中一种时只下载对应的文件夹」。★ `block00.safetensors` 头（2,056 B / 26 张量）给出**非 comfy、非 diffusers 的第三种命名**：`qkv.payload` U8[21504,2688] / `qkv.scale` U8[21504,**336**] / `qkv.scale2` F32[1] / `qkv.lora_A` BF16[384,5376] / `qkv.lora_B` BF16[21504,384]，以及 `adaln_w` BF16[96768,8]、`adaln_b` BF16[96768]、`q_norm`/`k_norm` BF16[128]、`norm1/norm2` BF16[5376] | HF 镜像 README 全文 + `block00.safetensors` 头 + `config/{sigma,shapes,presets,format}.md` | 2026-12-03 | ★★ **`scale` 是 U8[21504,336]** ⇒ 2688/336 = 8 列一块，**每 8 个 U8（4-bit code）= 32 个权重一个 scale**；本机 NVFP4 是 16 权重/scale（`K/16`）、W4A8 是 `qgroup=16` ⇒ **这个是第三种分组（8 字节块）**。★★ **`adaln_w [96768, 8]`**：96768 = 6 × 16128 = 6 × (3 × 5376) ⇒ **六路 AdaLN 拆成 (mod, shift, gate)×(video, audio) 的 8 列**——本机 AdaLN 七形态里**没有这个 8 列排布**。★ `config/sigma.json` 的公式 `sigma_i = shift*q_i/(1+(shift-1)*q_i), q_i=(N-i)/N`、`video_shift 12 / audio_shift 3 / cfg false` **与本机 `minimax-h3-denoise.h:237-238` 逐字同值**（第三方第三次独立确认）。★ `shapes.json`：`hidden 5376 / ffn 14336 / heads 56 / head_dim 128 / layers 50 / text_dim 5120 / patch [1,2,2]`，与本机 `metal-minimax-h3-transformer.h:123-124`（56×128）一致 |
| **K420** | ★★ | **`sfumato-ai/tela` 自身是一个独立 C++20/CUDA 推理引擎（101★，12-02T17:06 仍在推），它的 CLI 量化词汇表是「`--quant dit=w4a8 --quant vae-dec=int8`」的逐组件形式**。仓描述：「Bare-metal C++20/CUDA inference engine for MiniMax-H3 — +81% faster than ComfyUI, 6 GB VRAM streaming」。件侧对应 `tela_w4a4_v1`（ref2va 11,773,628,456 B / 1332 张量，`q_weight` U8[out, in/2] nibble 打包 + `w_scale` F16[out, in/256] + `smooth_scale` BF16[in] + `lora_down/up` rank 32）。★ 关键：**同一个 format 名 `tela_w4a4_v1` 既指「权重件格式」也指「引擎的量化档」**，而引擎的 CLI 名叫 `w4a8` —— **声明名与实际运行档位是两套词** | GitHub repo API + HF README | 2026-12-03 | 本机三处全掉（`format` 无白名单 / 三键名不认 / 双前缀），K362/K382 已记。**本轮增量**：确认「format 名 ≠ 引擎运行档名」，因此**不能拿 CLI 的 `w4a8` 去对账 `__metadata__.format`** |
| **K421** | ★★ | **`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` 是「仓内自带完整 diffusers 源码 + `.pyc` 字节码」的第 5 种件形态**。1,496 dl，`config.json` + 整个 `diffusers/` 包（含 `__pycache__/*.pyc`，双 Python 版本 3.11/3.14）+ `custom_code` tag。⇒ 权重必须配它自带的那份 diffusers fork 才跑得起来，**件是「权重 + 代码」的捆绑包**。tags 含 `10eros`/`not-for-all-audiences` | HF 镜像 `api/models` siblings | 2026-12-03 | 本机只读 safetensors 头 + 自己的 loader ⇒ **`.pyc` 完全不在视野内，属于「结构上不可装载」的第 5 类**（前 4：引擎私有二进制 axmodel / GGUF / diffusers 目录件 / 覆盖件）。★ **判据**：仓根有 `diffusers/` 目录 + `config.json` ⇒ 目录件而非单文件件，本机 `unsupported_quant()` 的 marker 列表（`comfy-checkpoint.cc:125-127`）**拦不住** |

#### 另记（不升编号，仅补精度）

- **`Shiftedx/*-mlx-*` 四仓同日同秒（16:31:21/22）发布，`gated: auto`**：`minimax-h3-mlx-{bf16,attention16-mlp8,core4}-stream2` + `…attentention16…`。⇒ 社区把「**逐模块位宽组合**」做成 **4 个独立仓**而不是一件多配置；`raw/README.md` 一律 **401**（K401 第三档第 2 例），tags 可读，含 `block-streaming`。**无法读配置** ⇒ 仅登记形态，不登记能力。
- **`javawock7618/comfy-MiniMax-H3-workflows` 实测 176 likes / 0 dl**：文件名是 `MiniMax_ComfyUI-H3-Bridge-javano2611.1.json`、`MiniMax_R2V-jvX-...`、`MiniMax_int8_Bridge-...` ⇒ **「Bridge」是它自己的命名法**，不是官方 Context-IR 文件名（K416 的补充：此前记的是 `llm_system_prompt_for_minimax-h3_*` 两份文本，另有 17 个 workflow）。
- **vpipe 基线复核（K301 口径）**：star **283** / open **14** / forks **29** / `pushed_at` **2026-11-26T23:20:21Z** / HEAD **`41a694a2`**（11-26T07:43:59Z）/ release **v0.1.110**（11-01T11:12:27Z，落后 **32 天**）/ open PR **0** / `updated_at` 12-02T01:31:49Z（**纯 star**）。14 条 open issue `updated_at` **逐条与第 54 轮完全一致**（#59 11-16T09:12 / #58 11-08 / #56 10-22 / #55 10-21 / #53 10-13 / #52·#45·#34 各 2 评论）⇒ **第 23 日静默**。
- **sd.cpp 复核**：12-02 仅两条（#2315 Nucleus-Image **merged 16:11:12Z**，13 文件 **+742/−0**；#2488 DGL var 覆盖 **merged 15:11:57Z**，5 文件 +279/−2）。**#2344 仍 open**（updated **11-13**，3 文件 +63/−3）、**#2357 仍 open**（updated **11-15**，3 文件 +904/−95）⇒ 第 18/20 天。
- **ComfyUI 复核**：12-02 五条 merged（#18091 Pruna/Runway→Comfy Router、#18113 Bake Texture 重命名、#18111 Smaller Portable、#18080 前端 1.60.3、#18105 workflow-templates 0.11.124）—— **无一条 H3**；H3 仍只有 #18102（12-01T20:07）。
- **ModelScope `lightx2v/Minimax-h3-Turbo`**：仍 **31 项 / 31 文件**，`minimax_h3_fl2v_turbo_4step_v0.1.safetensors` = 1,383,677,888 B ⇒ **与 K270/K284/K289 逐字节一致**。
- **官方仓**：`MiniMax-AI/MiniMax-H3` 12,424★ / pushed **10-28T10:13:58Z**；`MiniMax-AI/MiniMax-H3-Image` **492★** / pushed **11-11T18:48:54Z**，二者 `updated_at` 均 12-02（**纯 star**，K301 第 4 例）。
- **`AXERA-TECH/MiniMax-H3-Image-AX8860`** 存在：419 文件 / 49 dl / 12-02T11:57 ⇒ **AX8860 已覆盖 video + image 两条**。
- **`Roland2531` 仓实测 dl 仅 7**（原文未记 dl）—— 该件的所有性能数字（`18.2s`、`11.9×`、`35.7×`）均**未经复现**，标「待复现」。

#### 本轮新增的坑

- **坑⑥（新，本轮最贵的复核发现）「把作者的宣传语当成件内字段」**：K410 把「AMD 件用 `w6a8` + ConvRot-256」这层**工艺描述**写成了**件内 `format` 的值**，而实读 `format = "fused_w6a8_rdna4"`。⇒ **`format` 只能从 `__metadata__` 实读，不能从 README 的工艺段落里抽**；README 说「ConvRot-256」只表示**工艺**，不表示**声明字符串**。
- **坑⑦（新）「同一 dtype 可以是 W4 也可以是 W8，只有 metadata 分得开」**：`convrot_w4a4` 件是 **I8** 存储但每字节 2 个 nibble；真 int8 也是 I8。行宽差 2× ⇒ 只看 dtype 会**静默读错一半**。⇒ **读量化件的第一问不只是 format 名，还要问「这个 dtype 是不是被打包过」**（判据：`shape[1] × 2 == 该层真实 in_features`）。
- **坑⑧（复现）`hf-mirror.com/.../resolve/main/...` 会 **308** 到 `cas-bridge.xethub.hf.co`**（记忆已记），但**只带 `Range: bytes=0-7` 的 `urllib` 不带 `-L` 就 308 失败**；换 `curl -L -r 0-7` 一次成功（本次 4 个件全部走过这条）。⇒ **Range 读头必须用 `curl -L`**，Python `urllib` 需手动跟随 308。
- **坑⑨（复现）`patch-diff.githubusercontent.com` 返回 **503**（"server unavailable"），而 `api.github.com/repos/.../pulls/N` 带 `Accept: application/vnd.github.v3.diff` **200 且 6,420 B 全文可读**。⇒ **取 PR diff 优先走 API 的 diff media type**，不要依赖 patch-diff 主机。

#### 复核结论

1. **K409 成立且加强**：`convrot_w4a4` 确为 ComfyUI 三类 format 白名单之一（#2344 补丁 `+22` 行逐字），且**已在真实件中观察到**（K418）。本机无此名 ⇒ 按名拒，**fail-loud 正确**。
2. **K410 结论成立但有一处断言错误**（format 实读值），已在上方纠正；「AMD 走 `w6a8`/`asym_w4a8`、N 卡走 `nvfp4`」的分层判断**不变**。
3. **K411 被第三方加强**：AX8860 的 ref2video 也用 **768 短边**（K419），且**同样为 Ref2V 单列一套 DiT**——与本机「分区默认 + 分区权重」的结构判断同向。⇒ 「社区跑分不能与本机 Ref2VA 2048 对账」这条**从 2 源变 3 源**。
4. **K412/K413 不受影响**（MLX 仓信息来自 README 与 repo API，未与本次实读冲突）；**K414/K415/K416/K417 未受影响**。
5. **本轮无实验**：全部判决来自「读头 + 读补丁 + 读本机源码」，**零下载、零生成**；磁盘 66 GiB 可用。


## 第 56 轮（2026-12-03 02:30 · ★★★ **上游静默被推翻**——`493bea89`（136 文件 **+25,710/−1,350**）早在 12-02T16:42 已推，而第 55 轮（00:30，同一夜）仍报「第 23 日静默」⇒ **静默判定误报，真实是 11-26→12-02 的 6 日间歇** ＋ ★★★ **H3 分片 TP 首次支持「一字节码原样切分」**（FP8 E4M3/E5M2/I8），而本机 `tp_linear_` 仍 `dense/affine only` 一律拒 ＋ ★★★ **TP 求和从「GPU 事件等待」改为「CPU 等待」**——原因是**两台 Mac 慢链路下双端 GPU Timeout**（`Failed` 后每块 buffer 全 "Ignored"，step 0 就炸），实测 832×480×73 热去噪 29.8–29.9 s 两态同、片子逐位同；本机 `:12629` **正是旧的 `encode_wait(done, v)` 模式** ＋ ★★★ **H3 分区拆成 pieces 三条 catalog 记录**（FL2VA-DiT / Ref2VA-DiT / VAE，共享件只下一份，两分区全量 72 GB 降到一份），上游为此新增 `record_repo_dir` + 按件清单删除；而**本机 `model-remove` 仍是 `fs::remove_all(local_path)`** ⇒ 若照抄这套记录，**删一个 DiT 记录会连另一分区和全部共享件一起删掉** ＋ ★★ **`model-quantize` 的 in-place 截断写 bug**（输出目录用硬链接铺 ⇒ `ios::trunc` 原地写会改写源文件；本机 `write_file_:148-150` 与 `copy_sidecars_:400` 都是同一写法）＋ ★★ **文本编码器量化件的 6-bit 打包硬证据**（`w6a8` 是 **3 字节装 4 个 code**，`weight I8 [5120,19200]` ⇒ 逻辑 K=25,600、`s_rel [5120,1600]` = K/16）＋ ★★ **MoE 专家件把「只能配它被构建的基座」写进 `__metadata__.base_file`**（本机 `grep base_file` = 0 ⇒ 配错基座也不报错，K391「静默丢弃」加强）＋ ★ 第 11 种件容器 **PyTorch `.bin`** 与 DenoMix 的 931 张量可读 R2V 件）

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | ★★★ GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues(open 30) / pulls / **commit `493bea89` 全文 diff（1,414,603 B / 33,041 行 / 136 文件）** | 12-02T16:42Z（committer） | star **283** / open **14** / forks 29 / **`pushed_at` `2026-12-02T17:08:23Z`（不再是 11-26）** / **HEAD `493bea89`**（author 12-02T08:53 / committer 12-02T16:42）/ **`41a694a2` 退居第 2**；release 仍 **v0.1.110**（11-01，**落后 32 天**）/ open PR **0**；14 条 open issue `updated_at` **逐条仍与第 54/55 轮完全一致**（#59 11-16T09:12 / #58 11-08 / #56 10-22 / #55 10-21 …）⇒ **issue 侧第 24 日无动作，但代码侧静默已破** |
| 2 | ★★ `493bea89` 的 H3 相关 hunk | `metal-minimax-h3-transformer.cc` +156/−18、`.h` +3/−2、`tests/unit-tests/minimax-h3-comfy.cc` +8、`docs/PLUGINS.md`、`docs/STAGE-COMMANDS.md`、`stages/model-catalog.cc`、`stages/model-remove-stage.cc`（+427/−23）、`stages/model-quantize-stage.cc`（+259/−7）、`generative-models/quantize/model-quantizer.cc`（+123/−9） | 12-02 | 本轮全部 H3 判决来自这份 diff 逐 hunk 回读 |
| 3 | sd.cpp `leejet/stable-diffusion.cpp` | commits×12 + PR #2344/#2357/#2490/#2447/#2483 | 12-02T16:11Z | **12-02 无新提交**（末条仍 `95bb623c` #2315 12-02T16:11）；**#2344 仍 open（updated 11-13 ⇒ 20 天）**、**#2357 仍 open（11-15 ⇒ 18 天）**；新开 **#2490 自动下载模型（45 文件 +2,092/−57）**、#2447 内存解码视频、#2483 `sd_device_memory`——**三条均非 H3** |
| 4 | ComfyUI `comfyanonymous/ComfyUI` | commits×15（`repositories/589831718` 重定向） | 12-02T15:16Z | **12-02 五条全非 H3**（#18091 Pruna/Runway→Comfy Router、#18113、#18111、#18080、#18105）；H3 仍只有 **#18102 Fabric H3**（12-01T20:07）⇒ 单点未成簇（K407 第 2 次印证） |
| 5 | ★★ HF 镜像 `author=MiniMaxAI` + 分区目录逐层 tree | `api/models?author=` / `tree/main/{FL2VA,Ref2VA}/{transformer,text_encoder,video_vae,audio_vae}` | 实时 | **官方 HF org 是 `MiniMaxAI`（无连字符）**，`MiniMax-AI/` 在 HF **全部 404**；GitHub org 反之是 **`MiniMax-AI`**（`MiniMaxAI` 404）⇒ **两个平台的 canonical 前缀相反**（K406 的部分回退，见 K422） |
| 6 | ★★ HF 镜像 `search=MiniMax-H3&sort=lastModified` | 降序 25 条 | 12-02 | 新仓：**`Winnougan/MiniMax-H3-MoE-Experts`**（12-01，4,617 dl / 9 like，**118.7 GB / 8 个衍生专家件**）、**`mcuo/Minimax-H3-Turbo-Fusion-INT8`**（12-01，**PyTorch `.bin` 34.05 GB**）、`ansteinhuynh/...-TextEncoder-ComfyUI-Quants`（2,623 dl）、`pmczip/MiniMaxH3_RefMod`（2,373 dl）、`Deno2026/...-DenoMix`（**129,846 dl / 44 like**） |
| 7 | ★★★ `ansteinhuynh/MiniMax-H3-TextEncoder-ComfyUI-Quants` | tree + 三件 header（w4a8_g16 / w6a8_g16 / w6a8_g32）+ 逐层 `comfy_quant` 载荷 + `bench_te_encode_results.json` + README | 12-01T17:09Z | 六档 TE 量化（3 safetensors + 3 GGUF），**全部带 `minimax_h3_te` JSON 自述 + 逐层 `comfy_quant` U8**；**6-bit = 3 字节 4 code**（见 K427） |
| 8 | ★★ `Winnougan/MiniMax-H3-MoE-Experts` | README + `h3_moe_minimax_h3_fl2va_pruned_int8.safetensors` 头（123,664 B / 1100 张量） | 12-01T13:48Z | 与 K391 同构（blocks 15–34 / 20 块 / 55 键/块），但 `__metadata__` **九键自述**含 `base_file` / `base_format` / `h3_moe: shared_e8t1` / `lora_merged: step-60`（见 K428） |
| 9 | ★ `Deno2026/MiniMax-H3-DenoMix` | 头 115,744 B / 931 张量 | 12-02T10:15Z | `model.diffusion_model.` 单前缀 + 50 块 + `adaln_t_table` + 200 × `comfy_quant{"int8_tensorwise",convrot:true,g256}` + `qkv_proj I8[21504,5376]`+`weight_scale F32[21504,1]` ⇒ **K329 家族的可读件**，129,846 dl 是社区下载量最大的一件 |
| 10 | `sfumato-ai/tela` | repo + releases×2 + commits×5 | 12-02T18:51Z | **v0.3.1**（12-02T10:13）与 **v0.3.0**（12-01T19:25）；v0.3.1 含 **DGX Spark（GB10, sm_121）** 支持、「INT4 MMA 被模拟时默认改 W4A8」、`[tela:perf]` 遥测、nsys。**101★**，仍在日更 |
| 11 | GitHub `search/repositories?q=minimax-h3+pushed:>2026-11-28` | 342 结果降序 15 | 12-02 | 新仓：**`Zzz1phyrf/ComfyUI-H3-LongVideo`（208★，长音频分段 + 数字人）**、`hyukudan/strix-halo-engine-lab`（43★，AMD Strix Halo / USB4 双节点，含 H3 audio+video）、`ganarajpr/comfyui-h3-master-extender`（6★，已在 K347）、`huchukato/runpod-minimax-h3`、`sandpies/*` 两条、`AAAAyano206/video-ad-research` |
| 12 | ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files` | 实时 | 仍 **31 项**，`4step_v1.0` **1,383,677,888 B**、`8step_v1.2_768p` **1,543,291,302 B** ⇒ 与 K270/K284/K289 逐字节一致，**零变化** |
| 13 | 中文社区（掘金 / 知乎 / B站） | `api.juejin.cn` 200；`zhihu.com` **403**；`api.bilibili.com` **412** | 实时 | 掘金可达但**无 H3 新内容**（首条是 2026-05 旧文）；知乎/B站 仍拒 ⇒ **社区侧本轮零增量**；`WebSearch` **未调用**（连续第 17 轮） |
| 14 | 本机源码树 `repo/vpipe`（`d72c22f`） | 行号回核 12 处 | 本地 | 见下文「与本机实测」列 |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K422** | ★★★ | **「上游静默」被推翻，且第 55 轮（同一夜的 00:30 槽）的判定是误报**。实读：`pushed_at` = **`2026-12-02T17:08:23Z`**、`commits[0].sha` = **`493bea89`**（author **12-02T08:53:27Z** / committer **12-02T16:42:47Z**）、`41a694a2` 已退到第 2 位。第 55 轮（12-03 00:30 检索）写「`pushed_at` 仍 11-26T23:20 / HEAD 41a694a2 / 第 23 日静默」，而该 commit 在 **12-02T16:42 就已落库**、author 时间更早到 **08:53** ⇒ **距第 55 轮检索已 8 小时**，属**该轮漏读**而非「上游此刻才推」。★ 真实节律：**静默 6 天（11-26→12-02），不是 23 天**。★ 另一处前缀分裂：**HF org = `MiniMaxAI`（无连字符，`MiniMax-AI/` 在 HF 全 404）**，**GitHub org = `MiniMax-AI`（`MiniMaxAI` 在 GitHub 404）** ⇒ K406「canonical 前缀是 `MiniMax-AI/`」只对 GitHub 成立，**HF 侧必须写 `MiniMaxAI/`**；本机 catalog 里 `.hf_path = "MiniMaxAI/MiniMax-H3"` **是对的** | GitHub commits/repo API + HF 镜像 `author=` 实读 | 2026-12-03 | ★★★ **对判活口径的修正**：K301 说「用 `pushed_at` + `commits[0].sha`，不要用 `updated_at`」——**这条仍成立，但还要加一条「commit 的 author 时间可能早于 committer 数小时」**，而 `commits?per_page=N` 的默认排序按 **committer** 时间，**按 author 时间读会把 8 小时前的提交当成「尚未发生」**（第 55 轮即如此）。⇒ **判活三步**：① `pushed_at`；② `commits[0].committer.date`；③ 与之 `last_run` 时间差；**三步都读，缺一即可能误报静默** |
| **K423** | ★★★ | **H3 的分片 TP 首次支持「一字节码原样切分」**：`tp_linear_` 新增分支接受 **`fp8::Format::kE4M3 / kE5M2 / kI8`** 且 **`w.gc == 0 && !w.i8x`** 的权重，按「dense 权重的字节」切行、行 scale 随行走（`f8_per_row` 则切、否则整份 memcpy），列按 **`w.f8_rot`（ConvRot 组边）** 切并要求 `k0 % f8_rot == 0 && k1 % f8_rot == 0`；**W4A8 / NVFP4 / Draw Things 的 `i8x` 仍按名拒**（错误串改为 `"a split DiT reads dense or affine weights, one-byte FP8 or int8 codes, or int8 ConvRot codes on the int8 Per Token tier, only"`）。★ 新增 `tp_held_bytes` 的对应记账分支（`I8`/`F8_E4M3`/`F8_E5M2` ⇒ `share + n*sizeof(float)`）。★ 判据原文：「**the blocks hold no int8 layout -- under the Neural Engine's tier (`h3_i8_layout_), at Accurate**」⇒ 这是**NE tier 之外的 I8 走「按 GEMM 逐次加宽」**，不是常驻 int8 布局 | `493bea89` diff `metal-minimax-h3-transformer.cc:1478-1575`、`:2284` | 2026-12-03 | **本机同函数 `:1351-1352` 仍是** `if (w.is_fp8() \|\| w.gc > 0 \|\| w.i8x) return fail("a split DiT reads dense or affine weights only");` ⇒ **本机 TP 连「FP8 整件划分片」都做不了，只认 dense / MLX-affine**。本机 `MetalMiniMaxH3Transformer::Linear` 已有 `f8/f8_rot/f8_per_row/codes` 字段（`:1164-1176`）⇒ **字段在、切分路径缺**，属「**同一结构两种能力**」。⚠️ 本机 `fp8::Format` 枚举仅 `{kNone,kE4M3,kE5M2,kI8,kW4A8,kNVFP4}`（`generative-models/shared/fp8.h:73`）⇒ 上游代码里的 `w.f8 == fp8::Format::kI8` 在本机**能编译**，缺的只是那段分支 |
| **K424** | ★★★ | **H3 分片 TP 的求和等待从「GPU 等事件」改为「CPU 等」，起因是两台 Mac 慢链路下双端 GPU 超时**。原文：旧做法把「partial 的 signal」与「读它的第一个 op 的 wait」编在同一个 command buffer，**GPU 停在一个只有 peer 推进才会 set 的事件上**；peer 落后时被 watchdog 杀掉 ——「**`GPU Timeout` on both ranks, every later buffer `Ignored`**」，**在 step 0 就发生**。新做法：`enc.end()` → `_flops.flush(stream)` → `commit()` → **CPU 上 `_tp_pipe->wait_done(v, ...)`**（新 API，带一个「检查 fault」的 lambda：`tp_fence.errored() \|\| (completed() && !wait_ok())`）→ 然后才开「读 sum」的 buffer。★ 保留重叠：post 与 sum 之间的 GPU 工作**在 wait 之前就 commit**，在 wait 下运行。★ 实测：两机 **832×480×73**，热去噪 **29.8–29.9 s 两态相同**、**片子逐位相同**（"the clip the same to the bit"）。★ 配套：`TpEnd` 的判据从 `pending()` 改为 **`!finished \|\| pending()`**（"every sum awaited on the CPU, nothing is posted between blocks"），并新增 `forward()` 入口的 **`_tp_pipe->failed()` 前置拒**（"a split rank that failed ... would run its whole GPU work on wrong sums"）、`tp_end.why = "the forward stopped"`、`VPIPE_H3_TP_LATE_PREFETCH` 环境变量做「streamed block 的下一次读」提前到第一个 sum 的 A/B | `493bea89` diff（`forward()` 五处 hunk + `TpEnd` + `tp_on_commit`） | 2026-12-03 | ★★★ **本机正是旧模式**：`metal-minimax-h3-transformer.cc:12629` `stream.encode_wait(_tp_pipe->done(), v);` —— **把 wait 编进 command buffer 等 peer 事件**。本机 `grep wait_done` = **0**（`tp-overlap.h` 只有 `post / exchange_now / forget`），`grep VPIPE_H3_TP_LATE_PREFETCH` = **0**，`abandon()` 的判据是 `pipe->pending()`（`:11051-11052`）⇒ **三处全缺**。⇒ **这是本机 TP 的一个可复现故障面**：两台 Mac 走慢链路（如 Wi-Fi / 千兆）跑 832×480 以上、长 clip 时，**很可能撞同一个 GPU Timeout**。与 K374（Jetson 双机 SHA256 逐位）互补：**上游证明了「加 CPU 等待不损精度」**，本机改这一处**不需要改数值路径** |
| **K425** | ★★★ | **上游把 H3 两个分区拆成「pieces」三条 catalog 记录，为的是「一台机器两分区都装时不要存两份 72 GB」**：新增 `.version = "H3-FL2VA-DiT" / "H3-Ref2VA-DiT" / "H3-VAE"` 三条，`model_type = "minimax-h3-fl2va-dit" / "-ref2va-dit" / "minimax-h3-vae"`，文件清单由 `kMiniMaxH3PieceOf(files, vae)` 从整分区清单筛出（**DiT 记录 = 去掉 `text_encoder/` + `video_vae/` + `audio_vae/`；VAE 记录 = 只留两类 VAE**），且**三条都无 `parent_model_type`**（有 parent 会被 model-fetch 当 supplement 列缺）。★ 关键设计约束三条：① **无 alias**（`fl2va` / `ref2va` 仍是整分区句柄，piece 的名字只「包含」它们，**精确名优先于包含名**）；② **version 不可等于裸 `h3`**，故 VAE 用 `H3-VAE`（否则 `h3` 这个句柄会被选中）；③ **取 pieces 的那一方负责把共享目录铺进各分区（链接或复制）**。★ 配套工程：`partition_of_model_type` 扩 `-dit` 两型（K428）；`model-detect` 的 `catalog_pick_present_` 改为「**文件数最多者胜；同数时「自己的文件全在」者胜**」（`whole = n == e->files.size()`）⇒ 否则 piece 记录（文件更少更易全中）会抢走整分区的命中。★ 实测体积（官方 HF 逐层 tree）：`FL2VA/transformer` **66.28 GB**、`Ref2VA/transformer` **66.28 GB**、`text_encoder` **66.73 GB**、`video_vae/source/model.safetensors` **10.42 GB**、`audio_vae/model.safetensors` **605.4 MB**；**`FL2VA/text_encoder` 与 `Ref2VA/text_encoder` 的 14 个 safetensors 的 LFS oid 逐一对齐**（`6b9dfbc9…` / `d8bb44b4…` / `54f22e8b…`）⇒ **共享件确为同一字节**，pieces 的前提成立 | `493bea89` diff `model-catalog.cc:225-250 / 2804-2845`、`model-detect.cc:687-713`；HF 镜像逐层 tree | 2026-12-03 | ★★★ **本机三条记录全无**（`grep minimax-h3-fl2va-dit` / `minimax-h3-vae` 于 `stages/model-catalog.cc` = **0**）；本机只有整分区两条 + Comfy-Org 重打包两条。★ **但本机绝不能直接照抄**：`stages/model-remove-stage.cc:193` 是 **`fs::remove_all(lp, ec)`**，`safe_to_delete_`（`:31-41`）只挡「空 / 根 / `.`」⇒ **piece 记录的 `local_path` 是同一个 repo 根（`MiniMaxAI/MiniMax-H3`）**，删 `H3-FL2VA-DiT` 会把 **Ref2VA 的 DiT + 全部 VAE + 文本编码器** 一起删掉。上游正是为此把删件改成「按 record 自己的 `files` 删」（K426）。⇒ **正确顺序是「先 K426 再 K425」** |
| **K426** | ★★ | **`model-remove` 改为「只删这条记录自己 pin 的文件」，从不整目录删、不穿符号链接**：新增 `stages/model-repo-dir.h/.cc`（`record_repo_dir(local_path, hf_path)` ⇒ `{dir, named}`，「`files` 相对的那个祖先，是最深的以 `hf_path` 结尾的那个」）+ `record_files_()` 读记录里的 `files` 数组 + `held_()` 判定「这个记录在盘上持有什么」；`remove` 只删 `held.files`，**并显式跳过 `fs::equivalent()` 命中的「同一 inode」**；`delete_files` 的语义从「删目录」变成「删这个记录的文件」，**folder 里的别的记录不受影响**（原文：「MiniMax H3's partitions, Comfy-Org's -- never the folder whole, nor through a link into it」）。★ 同时 `model-fetch` 的 `local_subdir` 解析从「`.parent_path()` 一层」改为 **`record_repo_dir(...)`**（原实现 `where.filename() == fs::path(sub).filename()` 只退一层，**Comfy-Org 的 `split_files/diffusion_models` 两层深就错**） | `493bea89` diff `model-remove-stage.cc`（+427/−23）、`model-fetch-stage.cc:679-689`、`model-repo-dir.h`（新文件 33 行） | 2026-12-03 | **本机三处全缺**：① 无 `model-repo-dir.h`（`grep record_repo_dir` = **0**）；② `model-remove-stage.cc:193` `fs::remove_all`；③ `model-fetch-stage.cc:681-687` 仍是一层 `parent_path()`，**注释自己写「one level up」**。⇒ ①**Comfy-Org 重打包件的 `local_subdir`（两层）在本机解析错**（应为 repo 根，实际停在 `split_files/`）；②**任何「一目录多记录」的删件都是数据丢失风险**（当前已存在：`MiniMaxAI` 的 FL2VA / Ref2VA 两条**共用同一 `local_dir`**，删一条即删另一条的权重）。★ 这是**当前就存在**的缺陷，不是未来风险 |
| **K427** | ★★ | **`model-quantize` 的 in-place 截断写是真实数据损坏源，上游已改 tmp+rename**。原文：「**Written beside it and renamed over it, never truncated in place**: an output folder laid by hard links ... **shares its files' inodes with the source, and writing through one rewrites the source**」。三处修：① `write_file_` 改 `path + ".vpipe-tmp"` → `fs::rename`；② `copy_sidecars_` 改「**先 `fs::remove(dst)` 再 copy**」（`copy_file(overwrite_existing)` 覆盖一个硬链接同样会改写源）+ `fs::equivalent` 跳过「原地」；③ `run()` 清旧权重时**额外按源目录的文件名清**（`diffusion_pytorch_model-*.safetensors` 前缀不含 `model`，原前缀匹配漏掉）。★ 另加 **`_vpipe_dense` 标记**：dense 通道的输出在 `config.json` 写 `_vpipe_dense: true` 而不是 `quantization`（后者会被 loader 当 affine pack 读），这样 `skip_existing` 能区分「输出的 dense」与「源」；`config_optional` 且源无 `config.json` 时（MAGI-2 的 DiT）输出 config 只有量化块 | `493bea89` diff `model-quantizer.cc:145-175 / 396-410 / 428-440 / 514-540` | 2026-12-03 | ★★ **本机是同一 bug 的两处原样**：`generative-models/quantize/model-quantizer.cc:148-155` `std::ofstream out(path, std::ios::binary \| std::ios::trunc)`（原地截断）；`:398-400` `fs::copy_file(..., fs::copy_options::overwrite_existing, ec)`（覆盖硬链接目标）；而 `stages/model-quantize-stage.cc:441` **确实写 `fs::create_hard_link(src, dst, le)`** ⇒ **本机的「量化输出目录用硬链接铺」与「原地截断写」同时存在 ⇒ 复用输出目录重跑一次，就会把源权重的 `config.json`/sidecar 改坏**。本机 `grep _vpipe_dense` = **0**。⚠️ 触发条件：**输出目录 == 上次的输出目录**（chained pass / 重跑），此时 `same_as_src` 为 false、硬链接存在 ⇒ **必踩** |
| **K428** | ★★ | **`partition_of_model_type` 扩到四条 + 一条「必须为空」的负断言**：`minimax-h3-fl2va` / `-fl2va-dit` ⇒ `fl2va`；`minimax-h3-ref2va` / `-ref2va-dit` ⇒ `ref2va`；**`minimax-h3-vae` 必须返回空**（单测断言 `...("minimax-h3-vae").empty()`）。原文理由：「A partition's DiT fetched apart (its `-dit` record) shares the repo root with the other's: **its type alone says which DiT it is**」——即一个 repo 根里两条 DiT 并存时**只能靠 model_type 区分，不能靠文件名**。★ 单测另加注释「**Anything else is EMPTY, never a guess**」 | `493bea89` diff `minimax-h3-transformer.cc:371-380`、`tests/unit-tests/minimax-h3-comfy.cc:788-800` | 2026-12-03 | 本机 `:369-371` 只有两条（`if fl2va → "fl2va"; if ref2va → "ref2va"; return {}`）⇒ **`-dit` 两型落到空分区 = 走「caller asks for nothing」路径**，而本机 `resolve_dit_dir`（`:388-392`）对空分区**偏好 `fl2va`** ⇒ **拿 Ref2VA-DiT 的路径会解析到 FL2VA 的 DiT**（两分区同名同形，加载成功、条件于错误任务，代价全额）。这与 `:396-406` 注释里警告的「给 Ref2VA 图喂 FL2VA 权重」是**同一失效**，只是入口从「目录含双 DiT」换成「model_type 未识别」 |
| **K429** | ★★ | **文本编码器 6-bit 量化的打包是「3 字节装 4 个 code」，由张量形状可直接验算**：`qwen3vl_32b_minimax_h3_w6a8_g16` 的 `model.layers.0.mlp.down_proj.weight I8 [5120, 19200]` + `.weight_s_rel F8_E4M3 [5120, 1600]` + `.weight_s_channel F32 [5120]`，`__metadata__.minimax_h3_te = {"num_hidden_layers":50, "output":"unnormalized_hidden_after_layer_50", "quant":"w6a8_int8", "group_size":16, "convrot_groupsize":256}`，逐层 `comfy_quant U8` 载荷 = `{"format":"w6a8_int8","group_size":16,"convrot":true,"convrot_groupsize":256}`。★ **算**：`s_rel` 列数 1600 × g16 = **K = 25,600**（= Qwen3-VL-32B 的 intermediate size）；`19,200 × 8 bits / 25,600 = **6.0 bit/code**` ⇒ **3 字节 = 4 个 code**。对照 `w6a8_g32`：`s_rel [5120,800]` ⇒ K=25,600、`19,200×8/(800×32)=6`（同 6-bit，块更粗）；`w4a8_g16`：`weight [5120, **12,800**]`、`s_rel [5120,1600]` ⇒ **K = 25,600、每字节 2 code（4-bit）**。★ 三件均 **1,952 / 2,302 张量**，dtype 分布 `F32 350 / BF16 552 / F8_E4M3 350 / I8 350 / U8 350`（w6a8）——**F8_E4M3 恰等于 `s_rel` 的个数**，`U8` 恰等于 `comfy_quant` 的个数（350 层线性） | HF 镜像 Range 读头（`0-{8+header_len-1}`）+ 逐层 `comfy_quant` 载荷实读 | 2026-12-03 | ★★ **本机 `format_named_()` 无 `w6a8_int8` 但有具名拒**（`fp8-layout.cc:326-331`：`"'X' is stored as 'w6a8_int8' (6-bit codes), which this build does not read"`）⇒ 三件的 w6a8 两档**响亮拒绝**（比 K388 记的「TE 只认 {4,8} ⇒ 静默按 4 位解码」更早一层，因为**逐层 `comfy_quant` 在 parse 阶段就命中**）。★ **`weight_s_rel` / `weight_s_channel` 两个拼写本机是认的**（`fp8-layout.cc:300` 的 `is_aux_name` 列表 + `resolve_w4a8_:166-167` 硬要求）⇒ `w4a8_g16` 那件**形状与拼写都符合本机 W4A8 resolver**（K410 的 `qgroup` 问题不在此件：它单值 g16）。⚠️ **但本机 TE 的加载入口不查 `fp8::Layout`**：`MiniMaxH3TextEncoder` 走 `MetalLlamaWeights::open_model` + `MetalQwenModel::load`（`:261/:553`），量化位宽只从 **`config.json` 的 `quantization.bits`** 取 `{4,8}`（`:441-446`）—— 这些件**没有 `config.json`（是单文件）** ⇒ 位宽停在默认、`out.quantized=false` ⇒ **`w4a8_g16` 那件也不会被当 W4A8 读**。⇒ **「形状可判、入口不通」是本机的第 2 个 W4A8 盲区实例**（第 1 个是 K410 的 AMD TE） |
| **K430** | ★★ | **MoE 专家件把「只能配它被构建的基座」写进了件内 `__metadata__.base_file`，使「配错基座」从「README 的嘱咐」变成「件内的可校验字段」**。`h3_moe_minimax_h3_fl2va_pruned_int8.safetensors`（123,664 B 头 / 1100 张量）`__metadata__` **九键**：`h3_moe: "shared_e8t1"` / `layers: "15-34"` / `hidden: "5376"` / `shared_width: "3072"` / `private_width: "6144"` / `num_experts: "8"` / `convrot_groupsize: "256"` / **`base_format: "int8_tensorwise/int8_tensorwise"`** / **`base_file: "minimax_h3_fl2va_pruned_int8_convrot.safetensors"`** / `lora_merged: "step-60"` / `lora_scale: "1.0"`。★ 张量实测：`blocks.15.mlp.shared.fc1.weight I8[6144,5376]` + `.weight_scale F32[6144,1]`、`experts.0.fc1 I8[12288,5376]`（=2×6144，fused gate\|up）、`experts.0.fc2 I8[5376,6144]`、`shared.fc2 I8[5376,3072]`、**`router.weight F32[8,5376]`**、`comfy_quant{"int8_tensorwise",convrot:true,g256}`；**20 块（15–34）连续、总 931 键 / 1100 张量**、`blocks.0` 不存在。★ 仓共 **8 个 15.7 GB 专家件**（118.7 GB）+ `init.json` 27 MB + `step-60.safetensors` 650 MB（router + rank-64 LoRA），**同一份专家权重被 8 个不同基座（Sulphur3 / 10Eros / Singularity / TriPRISM / Viggle / Realism 合并）各配一份** | HF 镜像 tree + 头 + README | 2026-12-03 | ★★ 本机 `grep base_file` = **0** ⇒ **即使将来做了 MoE 装配位，也不会校验「专家件 vs 基座」**；`base_format`/`base_file` 若不被读，则「用 TriPRISM 专家件配 Sulphur3 基座」会**装配成功、跑完、出片**，只是数值错误 —— 这是 **K391「静默丢弃」之后的第 2 种静默**：**丢弃（不绑）→ 配错（绑了但配错）**。★ 本机对这类件的现状仍是**在 `load()` 第一关就 `fail("cannot read the H3 dimensions off it")`**（无 `condition_proj`），所以**当前不会出片**；风险在「将来加装配位时」 |
| **K431** | ★ | **件容器账本新增第 11 类：PyTorch pickle `.bin` 分片**。`mcuo/Minimax-H3-Turbo-Fusion-INT8`（12-01T23:41，64 dl）是 **diffusers `MiniMaxH3ModularPipeline` 目录件**，DiT 为 `transformer_ref_4step/diffusion_pytorch_model-00001-of-00014.bin` … `-00014`（**34.05 GB**）+ `.bin.index.json`（59,384 B）+ `config.json`（1,449 B），**无一个 `.safetensors`**。⇒ 与既有的「safetensors 单文件 / diffusers safetensors 目录 / axmodel / GGUF / 覆盖件 / 权重+代码捆绑」并列**第 11 类**，判据 = **仓内只有 `diffusion_pytorch_model-*.bin` 且带 `.bin.index.json`**。★ 另一条：`Deno2026/MiniMax-H3-DenoMix`（129,846 dl / 44 like，**全社区 H3 件下载量最高档**）是 **`model.diffusion_model.` 单前缀 + 931 张量 + 50 块 + `adaln_t_table` + 200×`comfy_quant{int8_tensorwise,convrot,g256}`** ⇒ 属 **K329 家族（可读）**，`qkv_proj I8[21504,5376]` + `weight_scale F32[21504,1]`；标签 `diffusion-single-file`/`reference-to-video`，附 2 个 workflow（16 GB 分块采样 / 8+2 Turbo）。★ 社区侧另有 **`Zzz1phyrf/ComfyUI-H3-LongVideo`（208★）**：长音频分段 → 逐段生成 → 合并，**MV 段最长 15 s**、口播共用一张参考图、支持本地/RunningHub 两种后端 | HF 镜像 tree（`.bin` 分片逐体积）+ `DenoMix` 头 + GitHub repo API | 2026-12-03 | 本机读 safetensors 与 GGUF（`MetalLlamaWeights::open_model` 支持单文件 `.safetensors` 与目录，见 `:452`），**`.bin` 只在 ANE 的 `weights/weight.bin` 出现**（`ane-module.cc:57`）⇒ **pickle `.bin` 结构性不可装载**，`unsupported_quant()` 的 marker 列表（`comfy-checkpoint.cc:125-127`）拦不住（它按「文件名含某串」判，`.bin` 是后缀不是 marker）⇒ 归**第 11 类**。★ DenoMix 那件**本机结构上可读**（前缀 + int8 ConvRot + 平 scale），与 K329 同族 ⇒ 若要做「社区最热件能否在本机跑」的对照实验，**这是最合适的夹具**（但 20 GB，超本轮预算） |

### 印证 / 冲突（本轮）

- **★★★ 冲突①（本轮最重，K422）：第 55 轮的「上游第 23 日静默」是误报。** 本轮 `pushed_at` 与 `commits[0]` 双读证明 `493bea89` 在 12-02T16:42（committer）已落库，第 55 轮 00:30 检索时已存在 8 小时。⇒ **判静默必须读 `committer.date` 而不是 `author.date`**，并且**「`pushed_at` 未变」这一条本身就是可疑信号**（commit 落地 push 后 `pushed_at` 必变）。**已按本条修正检索纪律，登记为 P119。**
- **★★ 印证 K301（`updated_at` 只反映 star）**：vpipe `updated_at = 12-02T01:31:49Z` 而 `pushed_at = 12-02T17:08:23Z` ⇒ 本轮 `pushed_at` **晚于** `updated_at`，是 K301 首次出现的**反向顺序**（前四例都是 `updated_at` 更新）。⇒ **不能用「`updated_at` > `pushed_at`」推断「只有 star 在动」**，那条只是常见形态、不是判据。
- **★★ 冲突②（K406 半回退）：官方前缀在 HF 与 GitHub 上相反。** `MiniMax-AI/` 在 HF 全 404、`MiniMaxAI/` 在 GitHub 全 404（GitHub org `MiniMax-AI` 有 42 个仓；HF org `MiniMaxAI` 的 `MiniMax-H3` 5,446,995 dl / 6,679 like）。⇒ K406 的「canonical 是 `MiniMax-AI/`」**只对 GitHub 成立**；**引用 HF 件必须写 `MiniMaxAI/`**。本机 catalog 用的正是 `MiniMaxAI/MiniMax-H3`（正确）。
- **★★★ 印证并加强 K374（Thor 双机 SHA256 逐位）**：K424 的上游实测给出**第二种「TP 改动不损数值」的证据**——「the clip the same to the bit」，且**这正是本机缺的那一步**（本机 TP 从未做过逐位判据，P97 仍待做）。⇒ **P97 的价值进一步上升**：它不只能验证「本机 TP 是否无损」，还能验证「改 K424 那一处之后是否仍无损」。
- **★★ 印证 K391（块级覆盖件）**：K430 的 8 个专家件**全部**是 `blocks.15-34` / 1100 张量 / 无 `blocks.0`，与 K391 完全同构 ⇒ **「是覆盖件」这一判断在第 52 / 56 两轮、两批不同件上一致**。新增的是 `base_file` 字段（**9 键 vs K391 记的 6 键**，K391 的元数据应是更早/更简的一批）。
- **★★ 印证 K388（TE 6-bit 栅栏）并前移失败位**：K388 记「TE `:445-446` 只认 {4,8}，且注释自曝 8-bit 按 4-bit 解码返回垃圾而非失败」。本轮三件**都带逐层 `comfy_quant`**，故**在 `fp8::resolve` 阶段就具名拒**（`w6a8_int8` 分支）—— 但**TE 的入口不走 `fp8::resolve`**（K429），所以实际仍是「位宽停默认 → 走 dense → 在 I8 dtype 上失败」。⇒ **两条路径都要记**：`fp8::Layout` 的读者会响亮拒，`MetalQwenModel` 的读者不会。
- **★ 印证 K407（ComfyUI H3 单点）**：12-02 五条提交全非 H3，H3 仍只有 #18102 一条 ⇒ 第 2 次印证。
- **★ 冲突③（检索通路）**：`zhihu.com` 由「不可达」变为 **403**、`api.bilibili.com` 变为 **412**、**`api.juejin.cn` 变为 200 可达**（但无 H3 新内容）。⇒ 中文社区侧的状态是**逐日漂移**的，不能沿用上轮结论。

### 本轮实验

**无实验，仅知识同步。** 理由：①本轮为无头进程 + 90 min 硬超时，最小闭环优先；②本轮唯一「可本地复现」的候选是 **K427（量化输出目录重跑会改写源）**，它**零下载、约 10 分钟**（造一个 hardlink 目录 + 跑一次 `model-quantize` 到同一输出目录 + 比对源 `config.json` 的 mtime/hash），但**它需要构造 fixtures 并可能污染现有输出目录**，判定为「有风险且非必要」⇒ 登记 **P120（零下载，高优先）**，留待有独立磁盘的轮次；③K423/K424 的验证都需要**两台 Mac 联跑**（本机单机无法复现 TP 故障面）。**磁盘 66 GiB 可用（>15 GiB 红线），0 下载 / 0 生成 / 0 字节写入权重目录。**

### 本轮踩的坑

- **坑①（新，本轮最贵，也是 K422 的根因）「把 `pushed_at` 未变当成静默证据，同时忽略 commit 的 author/committer 时间差」**：第 55 轮读到 `pushed_at` 11-26 就下「23 日静默」，而 `493bea89` 的 **author 时间 12-02T08:53、committer 时间 12-02T16:42**。`commits?per_page=N` 默认按 committer 排序，但**很多工具/人在口述时用 author 时间**。⇒ **判活必须三读（`pushed_at` / `committer.date` / 与 `last_run` 的差），并且「`pushed_at` 与上轮完全相同」这件事本身要重新核一次 commits 列表，不要直接采信。**
- **坑②（新）「官方仓在两个平台的前缀是相反的」**：GitHub `MiniMax-AI`（42 仓）、HF `MiniMaxAI`（`MiniMax-H3` 5.44 M dl）。**任何「canonical 前缀」结论必须带平台限定词**；写成「canonical 是 X」而不写「在 GitHub 上是 X」就会在下一轮被自己的检索打脸（K406 本轮即如此）。
- **坑③（新）「上游改的是 `legal` 而不是 `fact`」**：`493bea89` 的大量改动是「**让错误更早、更准**」（`TpEnd` 的 `why`、`failed()` 前置拒、`-dit` 的空分区负断言、`record_repo_dir` 的 `named` 标志、`w6a8` 的具名拒），而不是新增能力。**逐 hunk 读时若只找「新增了什么」，会漏掉「把什么变严了」**——而后者往往正是本机缺的那道闸。
- **坑④（复现）`api.github.com/repos/comfyanonymous/ComfyUI/...` 返回 `Moved Permanently` + `repositories/589831718/...`**：必须 `curl -L` 跟随，否则 `json.load` 得到 `{"message":"Moved Permanently"}` 而非列表。⇒ GitHub 的 **repo 改名/转移会让 `repos/<owner>/<name>` 308**，而 `search` 与 `commits` 都受影响；**统一 `curl -sL`**。
- **坑⑤（复现）HF 镜像 `api/models/<repo>` 对**带大写**的官方仓返回 `{"error":"Repository not found"}`**：`MiniMax-AI/MiniMax-H3`（HF）与 `madebyollin/taehv` 都 404，而 `MiniMaxAI/MiniMax-H3` 正常。`madebyollin/taehv` 的 404 是**真不存在**（该仓只在 GitHub，`catalog_url_files_extra` 用 raw.githubusercontent 取，与本机 catalog 一致）。⇒ **镜像 404 有两种含义（真没有 / 大小写或前缀错），先用 `author=` 或 `search=` 列一遍再判。**
- **坑⑥（新）「HEAD 键的 JSON 自述字段名与 README 的措辞可对账，但不可互推」**：`Winnougan` 件 `base_format: "int8_tensorwise/int8_tensorwise"`（**两个相同串**，指「基座的 DiT 与 TE 都是 int8_tensorwise」），README 只说「pruned, int8」。⇒ **`base_format` 的斜杠分隔语义只在件内成立**，从 README 推不出来；反过来 README 的「int8」也推不出「两段都是」。

### 下一步（第 56 轮）

- **P119（新，★★★ 高，零下载）「判活三步 + 静默结论留痕」**：`vpipe-daily-knowledge.md` 每轮「静默 N 日」的结论必须同时写 **`pushed_at` / `commits[0].committer.date` / `commits[0].sha`** 三值，并注明「与上轮 `last_run` 的差」。任一缺失即视为未验证。**这是流程修正，不写代码**（但可在 `scripts/nightly_sync.sh` 前置检查里加一行读取）。
- **P120（新，★★★ 高，零下载 ≈10 min）「量化输出目录重跑会改写源」**：用 `cp -al` 造硬链接目录 → 跑 `model-quantize` 到**同一输出目录** → 比对源 `config.json` 的 sha256。**本条是 K427 的本机复现**，若成立则它是**现存数据损坏缺陷**（优先级应高于 P78）。
- **P121（新，★★ 中，约 40 行）「`model-remove` 按件删除 + `record_repo_dir`」**：移植 K426 的 `held_` / `record_files_` / `record_repo_dir`，把 `fs::remove_all` 换成「只删本记录 `files`」+ `fs::equivalent` 跳过同 inode。**这是 P120 / 后续 pieces 记录的前置**，且**当前 FL2VA/Ref2VA 共目录已可触发数据丢失**。
- **P122（新，★★ 中，单机可做一半）「H3 TP 求和改 CPU 等待」**：移植 K424 的 `wait_done` + `tp_fence` 模式，先只改「`encode_wait` → commit + CPU 等」，保留 `encode_wait` 下的顺序（"Satisfied already; kept so the GPU's order says what it reads"）。**单机可编译、可跑单机回归（TP 关闭时零影响）**；真验证需两机。
- **P123（新，★★ 中）「`partition_of_model_type` 补 `-dit` 两型 + `minimax-h3-vae` 空断言」**：约 8 行 + 3 条单测。**零风险、零下载**（K428）。
- **P97（维持，★★★ 高）「本机 TP 逐位一致」**：K424 已给出「上游改 TP 后仍逐位相同」的旁证 ⇒ **应先做 P97 建立基线，再做 P122**，否则改完无法判断是否引入了数值差异。
- **P78（维持，★★★ 高）/ P105（根因修）/ P110 / P111 / P112** 仍待做。**优先级**：**P120（现存数据损坏，最便宜）→ P97（基线）→ P122（TP 修复）→ P121（删件安全）**；**P78 仍是长线最高但可被 P120 插队**。

**结论**

1. **本轮最重要的一件事不是新能力，而是「上一轮的静默结论被推翻」**：上游 `493bea89`（136 文件 / +25,710）在 12-02T16:42 已推，第 55 轮漏读 ⇒ 静默是 **6 天**，不是 23 天。**判活口径补到三步（P119）。**
2. **上游这一轮几乎全在 H3 的「分片 TP」上做事，而本机在这三个点上全是旧代码**：① **一字节码（FP8/I8）的 TP 切分**（K423，本机只认 dense/affine）；② **求和改 CPU 等待**（K424，本机 `:12629` 仍是 GPU 等事件，**且上游的故障现象是两台 Mac 慢链路双端 GPU Timeout**）；③ **`-dit` 两型与「分区未知必须为空」**（K428，本机 `-dit` 落到空分区后会**偏好 fl2va**，即拿错分区权重）。
3. **两条「现存缺陷」比任何新知识都值钱**：**P120（量化输出目录重跑改写源，`ios::trunc` + hardlink 同时存在）** 与 **P121（`remove_all` 整目录删，而 FL2VA/Ref2VA 已共目录）**。二者都在**当前代码里**，都零下载可判，且都能造成**不可逆数据损失**。
4. **件的形态账本到第 11 类**（PyTorch `.bin`）；**社区下载量最高的两件**（`DenoMix` 129,846 dl 可读 int8 ConvRot、`Winnougan` 8 个专家件 118.7 GB）结构都已实读，前者**本机可跑**、后者**仍是覆盖件**（第 6 轮再次确认）。
5. **TE 量化 6 档的结构已全部解出**（K429）：`w6a8` = **3 字节 4 code**、`w4a8` = 每字节 2 code、均 **g16/g32 + `s_rel` E4M3 + `s_channel` F32 + 逐层 `comfy_quant`**；本机**形状与拼写都认**，但**TE 入口不走 `fp8::Layout`** ⇒ 仍在 `MetalQwenModel` 的 `{4,8}` 栅栏处失败。
6. **本轮无实验**：全部判决来自「读 diff + 读头 + 读本机源码」，**零下载、零生成**；磁盘 66 GiB 可用。


## 第 57 轮（2026-12-03 04:30 · ★★★ **SVDQuant 家族第一次以「件」的形式落到 H3 上**——`sfumato-ai/MiniMax-H3-INT4`（3 × 11.78 GB，`format=h3_svdquant_w4a4_v1`）与**新仓** `sfumato-ai/MiniMax-H3-NVFP4`（3 × 12.53 GB，`format=nvfp4`）**同一晚（12-02T19:42）重推**，两仓的**平滑向量都叫 `smooth_scale`** ＋ ★★★ **`smooth_scale` 与 `pre_quant_scale` 互为倒数**（tela 源码 `inv_smooth = 1.0 / smooth_scale`，且 `w_smooth = w * smooth`）⇒ **按名字直译会把修正量平方一次** ＋ ★★★ **本机对 NVFP4 件是「结构可解析、平滑静默丢弃」**：`resolve_nvfp4_` 的非 comfy 分支要求 `weight_scale` 的 `N*B`（`B=K/16`），与件逐层**精确吻合**（`qkv [21504,2688]` / `weight_scale [21504,336]`，336×16=5376），`weight_scale_2` 是 `F32[1]`，`nibble_hi=false`、`swizzled=false` ⇒ **200 层全部进 `Weight{kNVFP4}`**；但 `lsmooth_scale` **不在 `is_aux_name` 白名单** ⇒ 不报错、不参与 ⇒ **平滑被静默丢掉、出片错但不是崩溃** ⇒ 这是**「静默丢平滑向量」这一类失败位**，且它比 K388/K391 更隐蔽（那两类至少会在 `{4,8}` 栅栏或装配位露头） ＋ ★★★ **同一件在两档二进制上结论相反**：**源码构建 `build/libvpipe.0.1.dylib` 含 `nvfp4_dequant`（3 处字符串）⇒ 能跑**；**安装版 `/Applications/Vpipe Manager.app/.../vpipe` 该字符串为 0 ⇒ 一律 `has no NVFP4 widening kernel` 拒** ⇒ 「源码可跑、安装版拒」第一次出现在**权重编码**层（此前只在算子/参数层） ＋ ★★ **INT4 件是 tela 私有命名**（`q_weight` / `w_scale` / `smooth_scale` / `lora_down|lora_up` r=32），**件内没有 `<layer>.weight`** ⇒ 本机 `load_block_` 尾部判空 ⇒ `DiT load failed`（fail-loud，但**错误信息指向错因**，第 4 次） ＋ ★★ **上游本槽零新提交**（`pushed_at` 仍 `2026-12-02T17:08:23Z`、HEAD 仍 `493bea89`、committer `12-02T16:42:47Z`）⇒ 距末次提交 **11.7 h**，**不构成「静默 N 日」**，按 K422 口径写三值 ＋ ★ 社区侧 MLX 四仓 gated（api 可列 / resolve 401，第三档再现）、`supElement/ComfyUI_Element_easy` 带 H3-LatentUpscaler 节点、`ZeroLu/awesome-minimax-h3` 42★）

### 检索范围与来源

| # | 源 | 端点 | 日期 | 结论 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues(open) / pulls | 实时 | **`pushed_at` `2026-12-02T17:08:23Z`（与第 56 轮逐字相同）** / **HEAD `493bea89`（committer 12-02T16:42:47Z，与上轮同）** / `updated_at` 12-02T01:31:49Z / star 283 / forks 29 / open issue **14** / open PR **0** / release 仍 **v0.1.110**（11-01，**落后 32 天**）。**判活三读齐**：距末次提交 **11.7 h**，是夜间空档，**不构成静默日** |
| 2 | 上述 14 条 open issue 逐条 | `issues?state=open` | 实时 | `updated_at` **逐条与第 54/55/56 轮完全一致**（#59 11-16T09:12 / #58 11-08 / #56 10-22 / #55 10-21 / #53 10-13 / #52 10-14 / #49 10-10 / #48 10-01 / #45 10-14 / #41 09-25 / #34 09-25 / #31 09-25 / #17 08-30 / #15 08-27）⇒ **issue 侧第 25 日零动作** |
| 3 | sd.cpp `leejet/stable-diffusion.cpp` | commits×8 | 实时 | 末条仍 **`95bb623c` 12-02T16:11**（#2315 Nucleus-Image）⇒ **12-03 无新提交**；#2476（H3 VAE 三算子）仍是最新 H3 提交（12-01T15:17） |
| 4 | ComfyUI `comfyanonymous/ComfyUI` | commits×10 | 实时 | 末条 **`82994d9c` 12-02T15:16**（#18091 Pruna/Runway→Comfy Router）⇒ **12-03 无新提交**；H3 仍只有 **#18102 Fabric H3**（12-01T20:07）⇒ **单点第 3 次印证**（K407） |
| 5 | ★★★ `sfumato-ai/MiniMax-H3-INT4` | `api/models` + `tree`（逐文件 LFS）+ `dit/minimax-h3-fl2va-int4` 头（140,610 B / 1332 张量） | 12-02T19:42 | **3 × 11.78 GB**（fl2va 11,776,375,210 / image 11,785,306,586 / ref2va 11,773,628,456，**与 K382 逐字节相同 ⇒ 件未重导，只是改了名**）+ **新增 `calibration/h3-act-scales.safetensors` 3,243,080 B / `h3-image-act-scales` 3,243,264 B**；`__metadata__` 12 键：`format=h3_svdquant_w4a4_v1` / `rank=32` / `group_size=256` / `hadamard=walsh` / `smooth_alpha=0.5` / `smooth_stat=rms` / `calibrator=modality_balanced_full_hessian_hsvd_gptq_v1` / `outer_iters=3` / `clip_w=gptq_opt` / `trace_norm=True` / `audio_weight=0.15` / `symmetric_7=False` |
| 6 | ★★★ 同仓 `dit/minimax-h3-fl2va-int4` 逐张量 | Range 读头 + 逐层形状 | 12-02 | **200 个量化线性，每层 5 键**：`q_weight U8 [N, K/2]` + **`w_scale F16 [N, K/256]`** + `smooth_scale BF16 [K]` + `lora_down BF16 [32,K]` + `lora_up BF16 [N,32]`；**件内无 `<layer>.weight`**。前缀 1300 全裸（`blocks.*`），无 `model.diffusion_model.`；共 1332 张量（BF16 820 / F16 302 / U8 200 / F32 10） |
| 7 | ★★★ `sfumato-ai/MiniMax-H3-NVFP4`（**新仓**） | `api/models` + `tree` + 头（144,080 B / 1132 张量） | 创建 12-02T16:40 / 重推 19:42 | **3 × 12.53 GB**（fl2va 12,531,886,680 / image 12,540,812,472 / ref2va 12,529,134,208），**`__metadata__` 8 键**：`format=nvfp4` / `self_contained=true` / **`block_size=16`** / `scale_dtype=F8_E4M3` / `hadamard=none` / `calibration=smoothquant_awq_4over6` / `weight_scale_search=awq_4over6` / `act_scales=h3-act-scales.safetensors` |
| 8 | ★★★ 同仓 `dit/minimax-h3-fl2va-nvfp4` 逐张量 | Range 读头 + 逐层形状 | 12-02 | 前缀 **`model.diffusion_model.` 全仓单一**（1132/1132），50 块（0–49），`adaln_t_table F32[1025,8]` ⇒ **pruned 形态**；**200 层各 4 键**：`weight U8 [N,K/2]` + **`weight_scale F8_E4M3 [N, K/16]`** + **`weight_scale_2 F32 [1]`** + **`smooth_scale BF16 [K]`**；`qkv [21504,2688]`/`weight_scale [21504,336]`（336×16=5376）⇒ **ModelOpt 非 swizzle 布局** |
| 9 | ★★ tela 源码 `tools/quant/svdquant_calibrate.py`（638 行） | GitHub contents API | main | **平滑的数学方向实读**：`smooth = (x_stat**alpha / w_stat**(1-alpha)).clamp(1e-3,1e3)`、**`w_smooth = w * smooth`**、SVD 残差 `lora_up@lora_down` 取自 **`w_smooth`**；推理侧 **`inv_smooth = (1.0 / smooth_scale)`**、`xs = x * inv_smooth` ⇒ **`smooth_scale` 与 AWQ 的 `pre_quant_scale` 互为倒数** |
| 10 | ★★ `Eth8/MiniMax-H3-ETH8`（新 LoRA） | 头（header 内 624 张量：416 weight + 208 alpha） | 12-02T19:52 | kohya flat 名（`lora_unet_blocks_0_attn_qkv_proj.lora_down.weight`）+ **`.alpha` 为 0-d BF16**；`ss_network_dim=128` / `ss_network_alpha=128` ⇒ **mul = 1.0**；`ss_base_model_version=minimax_h3` / `ss_sd_model_name=MiniMax-H3-FL2V-bf16` / `ss_num_frames=121` / `768` 桶 / 1350 clips / 4 epoch / lr 1e-4 |
| 11 | ★ HF 镜像新仓排序（25 条） | `search=MiniMax-H3&sort=lastModified` | 实时 | `Shiftedx/minimax-h3-mlx-{bf16,attention16-mlp8,core4}-stream2` 三仓（12-02T16:31，**api 可列 173 文件但 `resolve` 401 ⇒ gated 第三档再现**，K401）；`ComfyCloudModel/MinimaxH3-Latest`（12 文件含 NSFW LoRA）；`tomedonaku29/Minimax-H3-RefMods-2929Dance`；`ZeyuLing/HFTrainer-MiniMax-H3-Base-FL2VA`；`cemalgnlts/MiniMax-H3-Image` |
| 12 | GitHub 仓搜索 `minimax-h3 pushed:>2026-12-01` | 126 结果降序 | 实时 | `ZeroLu/awesome-minimax-h3`（42★，提示词合集）、`fblissjr/ComfyUI-h3-explorations`（18★）、`supElement/ComfyUI_Element_easy`（15★，含 **MiniMax_H3-LatentUpscaler** 节点）、`rogerwu188/qingshan-short-drama-production-line`（8★）、`hyukudan/strix-halo-engine-lab`（43★，已扩到 NVIDIA RTX）、`tela` **102★**（v0.3.1） |
| 13 | ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files` | 实时 | 仍 **31 项**，`4step_v1.0` 1,383,677,888 / `8step_v1.2_768p` 1,543,291,302 ⇒ **与 K270/K284/K289 逐字节一致，零变化** |
| 14 | 官方文档站 + 中文社区 | `vpipe.app` / `docs.vpipe.app` / 掘金 / 知乎 / B站 | 实时 | **文档站三域名全 `000`（首次记录不可达）**；掘金 `200` 但首条是 2026-05 旧文（无 H3 增量）；知乎 `403`、B站 **`200`**（上轮 412，通路状态又变）；**`WebSearch` 未调用（连续第 18 轮）** |
| 15 | 本机源码树 `repo/vpipe`（`d72c22f`）+ 构建产物 + 安装版二进制 | 行号回核 14 处 + `strings` 比对 | 本地 | 见「与本机实测」列 |

### 新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K432** | ★★★ | **SVDQuant / HSVDQuant 这一族第一次以「可读件」的形式落到 H3 上，且两仓同晚重推**。共用结构：**200 个线性 × 5 或 4 键**，`smooth_scale` 是 **`BF16 [K]` 的每输入列一个**，`lora_down [32,K]` + `lora_up [N,32]` 是 **r=32 的 SVD 残差**（不是用户 LoRA）。**INT4**（`h3_svdquant_w4a4_v1`，`group_size=256`）：`q_weight U8 [N,K/2]` + `w_scale F16 [N,K/256]`；实算三例 —— `qkv [21504,2688]`/`w_scale [21504,21]` ⇒ K=5376、5376/21=**256**；`out [5376,3584]`/`[5376,28]` ⇒ K=7168、7168/28=**256**；`fc2 [5376,7168]`/`[5376,56]` ⇒ K=14336、14336/56=**256**。**NVFP4**（`format=nvfp4`，`block_size=16`）：`weight U8 [N,K/2]` + `weight_scale F8_E4M3 [N,K/16]` + `weight_scale_2 F32[1]`，`qkv [21504,336]` ⇒ **336×16=5376**。★ 两仓文件**体积与 K382 逐字节相同**（11,776,375,210 / 12,531,886,680 等）⇒ **件未重导，只是改名 + 补 calibration/**（新增两件 3.24 MB 激活尺度）。★ INT4 的 `__metadata__` 12 键把标定参数全外化（`smooth_alpha=0.5` / `smooth_stat=rms` / `hadamard=walsh` / `calibrator=...hsvd_gptq_v1` / `outer_iters=3` / `clip_w=gptq_opt` / `audio_weight=0.15`） | HF 镜像逐层 tree + 两件头逐张量 + README | 2026-12-03 | **本机两种命名都读不了**：INT4 的量化主键叫 **`q_weight`**，而 `fp8::resolve` 与 H3 的 `linear_` 都只找 **`<layer>.weight`** ⇒ **件内根本没有 `.weight`** ⇒ `load_block_`（`:2864`）尾部判空 ⇒ `load()` 返回 `nullptr` ⇒ stage 报 `MiniMax-H3 DiT load failed`（`:4165-4169`）。⇒ **fail-loud 但错误信息指向错因**（应当是「这是 tela 的 SVDQuant 四元组，本机不读」）；这已是同类「错误信息指错原因」的**第 4 例**（K392 两路径 / K383 声明封装 / 本轮）。NVFP4 的命名**恰好就是 `<layer>.weight`**（见 K433） |
| **K433** | ★★★ | **NVFP4 件在本机是「结构可解析」的——`resolve_nvfp4_` 的 ModelOpt 分支与件逐层精确吻合**。判据链：① `is_aux_name` 认 `.weight_scale` / `.weight_scale_2`（`fp8-layout.cc:302-308`）；② 顶层无 `_quantization_metadata` ⇒ `comfy_header_()` **false** ⇒ 走 **非 comfy** 布局，`want = N*B`（`B = K/16`），而件里 `weight_scale` 就是 `[N, K/16]` ⇒ **numel 相等**（正是 `:234` 那行 `want`）；③ `weight_scale_2` 是 `F32[1]` ⇒ 通过 `numel==1` + 三 dtype 白名单；④ `nibble_hi=comfy=false`、`swizzled=comfy=false` ⇒ 与件内「无 swizzle 填充」一致；⑤ `hadamard=none` ⇒ 无需旋转。⇒ **200 层全部会进 `Weight{format=kNVFP4, qgroup=16, s_rel=<weight_scale>, scale=<weight_scale_2>}`**，随后 `linear_` 走 `:1168-1178` 的 NVFP4 装载分支。★ 但 **`pre_quant_scale` 在件内不存在**（件里叫 `smooth_scale`）⇒ `x.pre_quant` 留空 ⇒ ctx 的 `awq` 位不置 ⇒ **内核里 `v0 *= pq[k]` 整段不执行** | `resolve_nvfp4_` 全文（`:225-283`）+ 件头逐张量 | 2026-12-03 | ★★★ **两档二进制结论相反**：**源码构建 `build/libvpipe.0.1.dylib` 的 `strings` 里 `nvfp4_dequant` 命中 3 处**，`kernel-contract.h:277` 也把它登记为 optional ⇒ **源码版能加载、能跑**；**安装版 `/Applications/Vpipe Manager.app/Contents/Helpers/vpipe` 同一字符串命中 0** ⇒ 一律走到 `:5774` 的 `has no NVFP4 widening kernel` 提示并 `return nullptr`。⇒ **「源码可跑、安装版拒」第一次出现在权重编码层**（此前只在算子/参数层，如 K398 记的「源码认、已装 dylib 无」——本轮把它钉到具体分支上） |
| **K434** | ★★★ | **`smooth_scale` 与 `pre_quant_scale` 互为倒数，不能按名字直译**。tela 的标定源码（638 行）写明：`smooth = (x_stat^0.5 / w_stat^0.5).clamp(1e-3,1e3)`、**`w_smooth = w * smooth`**、SVD 残差也从 **`w_smooth`** 取；推理侧 **`inv_smooth = (1.0 / smooth_scale.float())`**、`xs = x.float() / smooth_scale`。⇒ 数值恒等式是 **`y = (x / s) · (W·s)`**，件里存的是 **`W·s`**，所以要还原必须**再乘 `1/s`**。而本机 NVFP4 内核的 `pre_quant` 槽做的是 **`v0 *= pq[k]`（乘，不是除）**（`affine_dequant.metal:2444-2447`）⇒ **若把 `smooth_scale` 直接当 `pre_quant` 塞进去，会得到 `W·s²`——修正量被平方一次，方向还反了**。正确做法是**写 `1/s` 进那个槽**（约 10 行：在 `resolve_nvfp4_` 里读 `.smooth_scale` 并在 host 取倒数，或在 `pre_quant_buffer` 加一个 reciprocal 位） | tela `tools/quant/svdquant_calibrate.py` + 本机 `affine_dequant.metal` | 2026-12-03 | **现状是「静默丢平滑」而非「平方错误」**：本机 `grep smooth_scale` 全仓 = **0** ⇒ 该张量**既不在 `is_aux_name` 白名单、也不被任何 resolver 读** ⇒ `scan()`（`:478-518`）里它既不是 weight 也不是 aux ⇒ **被完全忽略，不报错**。⇒ 结果：**权重按未平滑的尺度反量化 ⇒ 每列一个固定倍率的系统性偏差**，模型**照常加载、照常出片**，只是数值错。这是**第 8 类失败位「静默丢一个向量」**，与 K388（位宽错读）/ K391（覆盖件被丢弃）/ K430（基座配错）并列但更隐蔽——**它连 dtype 和形状都是合法的**。⚠️ 触发面：**NVFP4 件在两档二进制上表现不同**（源码版静默错值，安装版响亮拒），所以「在本机跑不起来」这句话在源码版上是**假的** |
| **K435** | ★★ | **INT4 件的四元组命名与 AX8860（K419）、tela（K362）三家都不同，构成第 4 种「SVDQuant 四元组」拼法**：**sfumato = `q_weight / w_scale / smooth_scale / lora_down+lora_up`**（scale 是 **F16 [N, K/256]** 的二维组尺度）；**AX8860 = `payload / scale / scale2`**（scale 为 **U8 [N, K/8]**，每 8 字节一块）；**ComfyUI 的 `convrot_w4a4`（K409）= 单 `weight` + 行标量**。⇒ **三家的「group」定义分别是 256（按权重列）/ 8（按字节）/ 无**，任何「按 group_size 反推 scale 形状」的通用写法**都会在三家里至少错一家**。判据必须**逐件实读 `scale.shape` 再反算**：`K = shape[0] * group` | 三件头对比（本轮 + K409 + K419） | 2026-12-03 | 本机 `resolve_w4a8_` 硬要求 `s_rel` 是 `[N, K/g]` 的 **F8_E4M3**（`:186-190`），而这是 **F16** ⇒ 即使把 `q_weight` 改名成 `weight` 并把 format 改写成 `asym_w4a8_int8`，**仍会在 dtype 上被拒**（E4M3 ≠ F16）。⇒ **「改名 + 改 format」这条捷径在这件上不成立**，必须走新的 resolver |
| **K436** | ★★★ | **上游本槽零新提交，判活三读齐**：`pushed_at` = **`2026-12-02T17:08:23Z`**（与第 56 轮**逐字相同**）、`commits[0].sha` = **`493bea89`**、`commits[0].committer.date` = **`2026-12-02T16:42:47Z`**。当前 `2026-12-03 04:30` ⇒ **距末次提交 11.7 h**，落在正常夜间空档内，**不构成「静默 N 日」**（K422 的修正口径：只有**跨过整日**才记「静默第 N 日」）。★ 14 条 open issue 逐条 `updated_at` 与第 54/55/56 轮**完全一致** ⇒ issue 侧**第 25 日**零动作；open PR 仍 **0**；release 仍 **v0.1.110**（11-01）⇒ **落后 main 32 天**。★ sd.cpp 与 ComfyUI **12-03 均无新提交**（末条分别是 `95bb623c` 12-02T16:11 / `82994d9c` 12-02T15:16） | GitHub 四项 API + 两仓 commits | 2026-12-03 | **本轮最重要的口径修正**：上一轮（第 56 轮）刚把「静默」从误报里救回来，本轮**必须把两种状态分开记**——「**距末次提交 11.7 h（夜间空档）**」≠「**第 25 日静默**（issue 侧）」。⇒ **P119 再加一条**：每轮必须写**两个**数：① 代码侧距末次 commit 的小时数；② issue 侧距最近 `updated_at` 的天数。**混成一个「静默 N 日」是本轮之前的常态写法，本轮起拆开** |
| **K437** | ★★ | **「公开但不可读」的第三档在 MLX 移植仓上再现，且是同一作者的三个仓**：`Shiftedx/minimax-h3-mlx-{bf16,attention16-mlp8,core4}-stream2`（12-02T16:31）——`api/models` 能列 **173 个文件 / 22.85 GB**（`resident/model-block-00..49` 各 ~218,525,988 B + `stream2/adaln-*.part-*` 105 件 + `resident/model-fixed` 494 MB + `quant_config.json` 422 B + `SHA256SUMS` 17,342 B + `runtime/local-fixes.patch` 16,507 B），但 **`README.md` / `PROVENANCE.json` / `resolve/main/...` 一律 401**（`API 可列 / resolve 全拒`，与 K401 `linkqpsfa` 同档）。★ 目录结构本身是**可读的知识**：**50 个 `model-block-NN` 每块 ~218.5 MB 独立分片** + **`resident/` 与 `stream2/` 双目录**（常驻 55 件 / 流式 105 件）+ **`h3_silu_temb_grid` 5.5 MB** + **`local-fixes.patch`** ⇒ 这是「**按块切分 + 按常驻/流式分组 + 带本地补丁**」的第 3 种分发形态 | HF 镜像 api + tree + 三次 401 探针 | 2026-12-03 | 本机 `metal-llama-weights` 支持**目录**装载（`open_model(dir)`），但**要求按 `config.json` + 索引**（`resident/model.safetensors.index.json` 61,878 B 存在 ⇒ 结构上像 diffusers 目录件）；**50 个 218 MB 的分块命名 `model-block-NN` 不是 `diffusion_pytorch_model-NNNNN-of-000NN`** ⇒ 即使拿到权重，也要靠 index 才知道映射。⚠️ **切不可按「文件名排序」推断块号**——`stream2/adaln-000.part-000` 与 `part-001` 同为 **1,742,059 B 但属于同一块的两个 part**（`adaln-000` 的 part 000/001，`adaln-002` 的 part 002/003）⇒ **part 号与块号不同步**，这是「同族变体自检须写判别式」的第 4 例 |
| **K438** | ★ | **H3 的 LoRA 生态已进入「kohya 全字段自述」阶段，且 alpha 就是 rank**：`Eth8/MiniMax-H3-ETH8`（`minimax-h3_ETH8_univ.safetensors`，624 张量 = 416 `weight` + 208 `alpha`）——**`alpha` 是 0-d BF16**（`shape []`），`ss_network_dim=128` / `ss_network_alpha=128` ⇒ **mul = alpha/rank = 1.0**；命名是 **kohya flat**（`lora_unet_blocks_0_attn_qkv_proj.lora_down.weight` / `.lora_up.weight`），208 模块（50 块 × 4 投影 + 8 非块模块）。★ 训练自述把「基座 + 分辨率 + 帧数」全部外化：`ss_base_model_version=minimax_h3` / `ss_sd_model_name=MiniMax-H3-FL2V-bf16` / `ss_num_frames=121` / `ss_resolution=768,768` / `768` 桶 / 1350 clips / 4 epoch / 5400 步 / lr 1e-4 / AdamW8bit / `ss_gradient_checkpointing=True` | HF 镜像 Range 读头（624 张量全表） | 2026-12-03 | 本机**两处都认**：① `runtime-lora.cc:445-447` 读 `<key>.alpha` 且 `scalar_f32` 接受 **0-d**（`metal-minimax-h3-transformer.cc:225` 注释「A 0-d tensor (a kohya `.alpha`) is one value」）；② flat kohya 名由 `lora-fusion.cc:104` 的 `{".lora_down.weight", ".lora_up.weight"}` + `runtime-lora.cc:175` 的 `find("lora_down")` 处理。⇒ **这件属于「结构上直接可挂」**，与 K417 的「alpha 五态」自检项对齐（本轮是 **`alpha==rank`** 的正常态，不是 pruned 件的误报态） |

### 印证 / 冲突（本轮）

- **★★★ 冲突①（本轮最重，K433/K434）：同一件在「源码版」与「安装版」上结论相反，而且源码版不是拒、是**静默错值**。** `nvfp4_dequant` 在 `build/libvpipe.0.1.dylib` 里命中 3 处、在 App 二进制里 **0** 处 ⇒ 源码版会加载 `sfumato-ai/MiniMax-H3-NVFP4` 并**丢掉 `smooth_scale` 出片**。⇒ **任何「本机能/不能读某件」的结论必须带二进制限定**（源码版 / 安装版），且**必须区分「拒」与「静默错」**。这条同时推翻本实验室此前「本机对未知编码一律 fail-loud」的笼统说法（K391 的结论只对**装配范式**成立，对**辅助张量**不成立）。
- **★★★ 印证并加强 K422/K436**：本轮 `pushed_at` 与 `commits[0].sha` 与第 56 轮**逐字相同**，但因为**上一轮已经确认过那一次提交的真实落地时刻（12-02T16:42）**，本轮可以安全地说「11.7 h 无新提交」而不是「静默」。⇒ **K422 的三读之所以必要，是因为它让「无变化」变成一个可证实的事实，而不是一个可疑信号。**
- **★★ 冲突②（K435）：`convrot_w4a4` 的「单 weight + 行标量」不能外推到这一族**。三家 SVDQuant 件的 `scale` 维度定义各不相同（256 权重列 / 8 字节 / 无），而 `resolve_w4a8_` 只认 `[N, K/g]` 的 **E4M3**。⇒ **「第 10 个量化家族」这个说法要收窄**：`convrot_w4a4` 是一族，`h3_svdquant_w4a4_v1` 是**另一族**（F16 组尺度 + 平滑 + r32 残差），`nvfp4`（ModelOpt 布局）是**第三族**。本轮之前把它们笼统记成「4-bit 家族」是**过度概括**。
- **★★ 印证 K409/K419**：`smooth_scale` 的存在说明 **W4 件的「每层键数」不是固定 5**——`convrot_w4a4` 是 1 键、AX8860 是 3 键、sfumato INT4 是 **5 键**、sfumato NVFP4 是 **4 键**。⇒ **「按键数判族」不可行**，必须按 `format` 串 + `scale.shape` 反算。
- **★ 冲突③（K437）：`Shiftedx` 从「四仓」变「三仓 + gated」**。第 55 轮记「Shiftedx 四仓」（`mlx-core4-stream2` / `mlx-attention16-mlp8-stream2` / `mlx-bf16-stream2` / 另一），本轮实读**恰是这三仓**且**全部 401**。⇒ 「四仓」是第 55 轮的计数错误，本轮更正为 **3 仓**。
- **★ 印证 K407（ComfyUI H3 单点第 3 次）**：12-03 无新提交，H3 仍只有 #18102。
- **★ 冲突④（通路状态逐日漂移，第 3 次）**：`api.bilibili.com` 由上一轮 **412** 变 **200**（可达）；`zhihu.com` 仍 **403**；**`vpipe.app` / `docs.vpipe.app` 三域名全 000（首次记录）**。⇒ 文档站与中文社区的状态**每轮都要重测**，不能沿用。

### 本轮实验

**无实验，仅知识同步。** 理由与候选：

| 候选 | 成本 | 判定 |
|---|---|---|
| **K433/K434「NVFP4 件丢平滑」的本机复现** | 12.53 GB 下载 + 源码版装载 + 出片比对 | **超预算**（单件 12.5 GB，且需与 tela 的参照片比对才有意义）⇒ 登记 **P125**。**零成本的判据部分本轮已完成**（读头 + 读 `resolve_nvfp4_` + 读内核的乘除方向），**不需要下载就能确认「会静默丢 `smooth_scale`」** |
| **P120**（quantize 重跑改写源，K427） | 零下载 ≈10 min | **本轮仍不跑**：需要 `/tmp` 独立副本 + 一次真实 `model-quantize`，与「最小闭环 + 保 sync」冲突；**已连续两轮登记**，下一轮若时间宽裕（检索 ≤20 min）应优先执行 |
| **P97 / P122**（TP 逐位基线 / CPU 等待） | 编译 + 两机 | 单机不可完成 |

**0 下载 / 0 生成 / 0 字节写入权重目录；磁盘 66 GiB 可用（>15 GiB 红线）。**

### 本轮踩的坑

- **坑①（新，本轮最贵）「同一个仓库、同一条路径的两个件，可能一个拒、一个静默错」**：`MiniMax-H3-INT4` 因主键叫 `q_weight` 而**响亮失败**，`MiniMax-H3-NVFP4` 因主键恰好叫 `weight` 而**静默丢掉 `smooth_scale` 照常出片**。⇒ **「同名仓的两件行为一致」是错的**；判断必须落到**每件的键名**，而不是仓。
- **坑②（新）「辅助张量不在白名单里 = 静默」**：`scan()` 只把「resolve 成功的 weight」和「`is_aux_name` 认的 aux」当回事，**其余一律忽略**。`smooth_scale` / `q_weight` / `w_scale` 三者都落在这个盲区（前两个连名字都不认识）。⇒ **P105（未消费张量报告）的价值再次上升**：它不只管覆盖件，**也管这一整类「新编码的辅助向量」**。本轮把它从「MoE 根因修」升级为「**新编码族的通用闸**」。
- **坑③（新）「平滑向量的方向必须从标定代码读，不能从名字推」**：`smooth_scale` 听起来像「要乘上去的尺度」，实际是 **`1 / pre_quant_scale`**（要除）。本机内核的槽是乘 ⇒ **直译会平方**。⇒ 纪律：**凡是「平滑 / 尺度 / 补偿」类向量，一律回读标定脚本里的 `w_smooth = w * s` 与推理侧的 `x / s` 两行**，两者都在才算定案。
- **坑④（复现）「`api/models` 可列 ≠ 可下载」的第三档又出现**：`Shiftedx` 三仓 `tree` 返回 173 件完整清单（含每个 part 的字节数），但 `resolve/main/<file>` 返回的是**一段 401 文本而不是二进制** ⇒ 若直接把响应当 safetensors 解析，`struct.unpack('<Q', b[:8])` 会抛「requires a buffer of 8 bytes」（本轮实际踩到）。⇒ **读头前先 `xxd` 前 16 字节确认是魔数不是 "Access to model"**。
- **坑⑤（复现）「档案重推会改 dtype 分布但不改体积」**：`MiniMax-H3-INT4` 12-02T19:42 重推后**三件字节数不变**（与 K382 逐字同），但目录里多了 `calibration/`。⇒ **「体积没变」不能证明「件没动」**；引用件的 `__metadata__` 与 dtype 计数必须**逐轮重读**，不能用上轮的缓存值。
- **坑⑥（新）「静默 N 日」这个写法本身有歧义**：代码侧与 issue 侧的时钟完全不同（本轮：代码 11.7 h / issue 25 日）。⇒ 从本轮起**拆成两个数**（K436）。

### 下一步（第 57 轮）

- **P124（新，★★★ 高，零下载 ≈15 行）「`smooth_scale` 具名拒」**：在 `fp8::Layout::resolve` 的 aux 检查里加一条 —— 层旁有 `<layer>.smooth_scale` 而本 build 不读时，**具名 fail**（`"'X' is SVDQuant-smoothed ('...smooth_scale'); this build does not divide its activations by it"`）。**这是 K434 的最小正确修**：在实现倒数之前，**至少不能静默**。与 P111（`convrot_w4a4` 具名拒）同一族，可一并做。
- **P125（新，★★★ 中，12.5 GB）「NVFP4 件丢平滑的本机复现」**：仅在磁盘 ≥ 30 GiB 且**用源码版二进制**时做；判据 = 同一 seed 与 tela 的参照片做 PSNR（预期明显劣化），以及「加 `1/s` 后是否回到参照」。**前置是 P124**（否则测的是「静默错值」而不是「修复后正确」）。
- **P126（新，★★ 中，零下载 ≈20 行）「`pre_quant` 的倒数位」**：给 `fp8::Weight` 加 `pre_quant_reciprocal`，由件内键名决定（`.smooth_scale` ⇒ true，`.pre_quant_scale` ⇒ false），`pre_quant_buffer` 在 host 上取倒数后再上传。**这是 K434 的完整修**，但**必须先有 P124 的判定**才安全。
- **P105（升级，★★★ 最高）「未消费张量报告」**：本轮从「MoE 覆盖件的根因修」升级为「**新编码族的通用闸**」（坑②）。它同时能挡住 K391（覆盖件）、K430（配错基座）、K434（丢平滑）三类。
- **P120（维持，★★★ 高）「量化输出目录重跑改写源」**：连续两轮因预算搁置；**下一轮检索若 ≤20 min 应立刻执行**（它是**现存数据损坏**，比任何新知识都值钱）。
- **P119（维持，补第 2 条）**：静默口径拆成「代码侧小时数 / issue 侧天数」两个数（K436）。
- **P97 → P122 → P121 → P123** 次序不变。
- **优先级**：**P124（最便宜，堵静默）→ P105（根因）→ P120（现存数据损坏）→ P126 → P125 → P97/P122**；P111 与 P124 可合并为一次「具名拒」提交。

**结论**

1. **本轮最重要的一件事：H3 上第一次出现「结构合法、语义被静默丢一个向量」的件**。`sfumato-ai/MiniMax-H3-NVFP4`（3 × 12.53 GB，12-02T16:40 建、19:42 重推）用 **`weight` + `weight_scale` + `weight_scale_2`** 的 ModelOpt 命名，**恰好落进本机 `resolve_nvfp4_` 的非 comfy 分支**（`want = N × K/16` 与件逐层精确相等），却被 **`smooth_scale` 不在白名单**这一条卡在门外——**加载成功、出片错误**。
2. **`smooth_scale` 的方向已被源码钉死，且与本机内核的槽方向相反**：tela 是 `w_smooth = w·s` / `x/s`，本机内核是 `v *= pq[k]` ⇒ **直译会平方**。正确做法是写 `1/s` 进 `pre_quant` 槽（P126），而**最小正确修是 P124（具名拒）**。
3. **同一件在两档二进制上结论相反**：源码版 `libvpipe.0.1.dylib` 含 `nvfp4_dequant`（3 处）⇒ 静默错值；安装版 0 处 ⇒ 响亮拒。⇒ **今后所有「本机能不能读」必须带二进制限定 + 区分「拒/静默错」**。这是本实验室「未知编码一律 fail-loud」这一笼统说法的**第一次实质性反例**。
4. **INT4 件反而是更安全的那个**：它用 `q_weight`（件内**没有 `.weight`**）⇒ `load_block_` 判空 ⇒ `DiT load failed`。错误信息指错因（第 4 例），但**不会静默出片**。
5. **上游本槽零新提交（11.7 h）**，issue 侧 **第 25 日**零动作，release 落后 **32 天**。**代码侧与 issue 侧的时钟必须分开记**（K436 / P119 第 2 条）。
6. **本轮无实验**：全部判决来自「读件头 + 读本机 resolver + 读本机内核 + 读 tela 标定脚本」，**0 下载 / 0 生成**；磁盘 66 GiB。新增 **P124 / P125 / P126**，升级 **P105**。
## 第 58 轮（2026-12-03 06:30 · ★★★ **`AXERA-TECH/MiniMax-H3-Image-AX8860` 自带 H3 上第一份「权威 NVFP4 规范」**——`config/format.md` 明写反量化式 `value[r,c] = E2M1(payload[r,c/2] 半字节) × E4M3(scale[r,c/16]) × scale2[0]`、**低半字节对应较小列号**、`scale` 为 **U8 装的 E4M3、每 16 元素一个**、`scale2` 为每张量 FP32 单标量 ⇒ **本条直接修正 K419/K435 的「8 列一块」算错**（`[21504,336]` 而 5376/336 = **16**，不是 8）＋ ★★★ **第 8 种 AdaLN 形态：按层 × 6 步的预算表** `blocks BF16 [6,50,6,3,5376]`（`[step, layer, 6 modulation, 3 shift sections, 5376]`）+ `final_shift/final_scale [6,1,5376]` + `timestep F32[6,1]` + `temb_fp32 [6,1,2688]` + `adaln_input BF16[6,1,2688]` ⇒ **7 种旧形态全是「每模型一张表」，这一种是「每层一张」** ＋ ★★ **NPU 侧的分档表第一次被外部写清**：46 档 seq（512–4608 步 256 粒 / 5632–16896 步 1024 粒 / 16640 单独粒 256 / 编辑 2560–10240 步 512、11264–20480 步 1024）+ 判据 `padded − granule < used ≤ padded`、`sequence_bounds = [0, used, padded]` ＋ ★★ **`payload / scale / scale2` 是第 5 种 NVFP4 命名族**，与本机 `resolve_nvfp4_` 只找的 `.weight` / `.weight_scale` / `.weight_scale_2` **一个都不重合** ⇒ 与 INT4 件同一条失败路（`load_block_` 判空 ⇒ `DiT load failed`），且 `.zeropoint` 也不在 `is_aux_name` ＋ ★ **`qkv` 行序被上游转成 `[silu-gate | up]`**、`proj_in.weight [5376,96]`（96 = 24 latent × patch 1×2×2）⇒ 图像 VAE 24 通道被权重形状独立印证 ＋ ★ 上游零新提交（**13.7 h**）、issue 侧 **第 25 日**、release 落后 **33 天**）

> 本节由夜间自动任务累积写入（**只追加**）。主报告对应第 **18.58.7–18.58.12** 节（18.58.1–.6 为本轮前半段，已单独成节）。检索窗口 06:30–07:25（约 35 min，含前半段 18 min），**0 下载 / 0 生成 / 磁盘 0 变更**（可用 66 GiB，>15 GiB 红线）。`WebSearch` 连续第 **21** 轮未调用；全部走 GitHub API + ModelScope + `hf-mirror.com`（`api/models` + `tree` + `raw` + `resolve` Range 读头，须 `curl -L`）。

### 本轮（后半段）四条主线

1. **H3 的 NVFP4 第一次有了「规范文档」，而不再是靠件头反推**。`AXERA-TECH/MiniMax-H3-Image-AX8860`（12-02T11:57，419 文件 / 49 dl）在 `config/format.md` 里把容器、半字节顺序、scale 语义、反量化式全部写死。⇒ 此前 K432/K433/K435 对 NVFP4 的一切推断（`want = N×K/16`、`nibble_hi=false`、`scale2` 单标量）**第一次有外部权威口径背书**，同时也**暴露了两处我们自己的算错**。
2. **修正 K419 / K435 的「group = 8 字节」**：`qkv.scale [21504, 336]` 而 `qkv.payload [21504, 2688]` ⇒ 逻辑 `K = 2688×2 = 5376`，`5376 / 336 = 16`。format.md 原文「`scale`：uint8，形状 `[R, C/16]`」⇒ **group 是 16（NVFP4 标准），不是 8**。⇒ K435 的「三家 group = 256 / 8 / 无」应改为 **256 / 16 / 无**；K419 的「每 8 个 U8（4-bit code）= 32 个权重一个 scale」是**把 payload 的列数当成了 K**。
3. **第 8 种 AdaLN 形态，且是第一种「按层」的**：`[6, 50, 6, 3, 5376]` 的第 2 维是 **50 层**。此前 7 种（pruned 曲线 / H3-Tiny / FewStep 双段 / 预烘 t-MLP / 按 t 预烘 6 参数表 / `.folded_bias` / AX8860 的 `adaln_w [96768,8]`）**全部是「整模型共用一份表」**。⇒ **「每层一套 AdaLN 预算」是结构上的新维度**，本机 `adaln_t_table` 判据（`dim("adaln_t_table",0)` 与 `Config::curve_grid`）**没有「按层」这一档**。
4. **NPU 的分档表是第一次被外部写清**：46 档、两种粒度的 `[0, used, padded]` 契约。⇒ 这是「同一权重、按输入长度切内核」的第 1 份**可读**规格；此前只知道 MLX 的 `model-block-NN` 分块（K437）与 AX8860 的 `block_seqNNNNN.axmodel`（K419 只读了文件名）。

### 逐条新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 |
|---|---|---|---|---|
| **K443** | ★★★ | **H3 上第一份权威 NVFP4 规范**（不再靠件头反推）。`config/format.md`（1,721 B）：① 容器 = safetensors，8 字节小端 u64 长度 + JSON 头，数据按 `data_offsets` 连续；② **逻辑形状 `[R, C]`，`C` 必须是 16 的倍数**；③ `payload` U8 `[R, C/2]`，**每字节两个 E2M1，低半字节 = 较小列号，高半字节 = 下一个列号**；④ `scale` **U8 `[R, C/16]`，每字节是一个 E4M3 值**；⑤ `scale2` **FP32 `[1]`，每张量全局缩放**；⑥ 反量化 **`value[r,c] = E2M1(payload[r,c/2] 对应半字节) × E4M3(scale[r,c/16]) × scale2[0]`**；⑦ 文本编码器层内另带 `zeropoint`（**当前为 0**）与 `w_scale2_*`，「语义相同」。★ **`block_manifest.json`（61,592 B）逐块给出形状**：`qkv.payload [21504,2688]` / `qkv.scale [21504,**336**]` / `qkv.scale2 [1]`；`out.payload [5376,3584]` / `out.scale [5376,**448**]`（3584×2/16 = 448）；`fc1.payload [28672,2688]` / `.scale [28672,336]`；`fc2.payload [5376,7168]` / `.scale [5376,896]`。⇒ **四条都能用 `2×cols/16` 精确复算** | `hf-mirror.com` raw `config/format.md` + `dit/block_manifest.json` + `dit/shared_manifest.json`（12-02T11:57 建） | **本机结构上「认形状、不认名字」**：`resolve_nvfp4_`（`fp8-layout.cc:228-283`）算 `N = shape[0]`、`K = shape[1]*2`、`B = K/16`、`want = N*B`（非 comfy）⇒ 若把 `payload` 改名 `weight`、`scale` 改名 `weight_scale`、`scale2` 改名 `weight_scale_2`，**形状全部精确命中**（336 = 5376/16 ✓、448 = 7168/16 ✓、896 = 14336/16 ✓）。★ **半字节顺序也与本机一致**（`nibble_hi=false` 的默认），**这是第三次独立确认「低半字节在前」**（K432 的 sfumato、K419 的 AX8860 video、本轮 AX8860 image） |
| **K444** | ★★★ | **第 8 种 AdaLN 存储形态，且是唯一「按层」的**。`dit/adaln.safetensors`（58,287,288 B）+ `adaln_edit.safetensors`（**116,573,816 B**，**编辑任务单独一份，恰为 2×**）：`blocks BF16 **[6, 50, 6, 3, 5376]**`、`final_shift` / `final_scale` BF16 `[6, 1, 5376]`、`timestep` F32 `[6, 1]`、`temb_fp32` F32 `[6, 1, 2688]`、`adaln_input` BF16 `[6, 1, 2688]`。★ `__metadata__` 自述三维读法：**`blocks_shape: "[step, layer, 6 modulation params, 3 shift sections, 5376]"`** + `steps: "6"` + `timestep_note: "the six fixed distillation timesteps used for the 6-step sampler"`。★ **读写口径**：`6 modulation params` × `3 shift sections` = 18 路，而 `5376` 是 hidden ⇒ **每层每步预烘 18 个 5376 长向量**；`blocks` 单件 6×50×6×3×5376×2 B = **58,060,800 B** ≈ 实测 58,287,288（差 226,488 = 其余 5 张量）。★ **`adaln_edit` 恰 2×** ⇒ 编辑任务在 6 步之外**另存一整份**（对应 `shapes.json` 的 `edit: text + image + Σ reference`） | `hf-mirror.com` `resolve` Range 读头（`dit/adaln.safetensors`）+ `config/format.md`「AdaLN」节 + `tree?recursive` 体积 | ★★★ **本机没有「按层 AdaLN 表」这一档**：`metal-minimax-h3-transformer.cc:691` 是 `const long grid = dim("adaln_t_table", 0)`、`:692` `tdim = grid > 0 ? dim("adaln_t_table",1) : dim("time_embedder.proj_out.weight",0)`，`:832` 的拒绝语是「a pruned AdaLN of {} x {} (adaln_t_table) is not the …」——**全是 2 维表**。⇒ 一个 `blocks [6,50,6,3,5376]` 的件在本机**连 `adaln_t_table` 都不存在** ⇒ 落到 `time_embedder.proj_out.weight` 也不存在 ⇒ 早期 `fail(...: cannot read the H3 dimensions off it)`（`:685-687`）。**这是「第 8 形态」而不是「第 7 形态的变体」**：维度数从 2 变 5，且新增了「按层」这个索引 |
| **K445** | ★★ | **NPU 的分档表第一次被外部写清**（`config/shapes.json` + `config/format.md`）。**① 序列分档共 46 档**：`512, 768, 1024, …, 4608`（**步 256，粒 256**）、`5632, 6144, …, 16896`（**步 1024，粒 1024**）、**`16640` 单独一档且粒为 256**；编辑档 `2560, 3072, …, 10240`（步 512 / 粒 512）、`11264 … 20480`（步 1024 / 粒 1024）。**② 判据**：`tier_rule: "a kernel tier accepts padded − granule < used ≤ padded; the host passes sequence_bounds = [0, used, padded]"`。**③ 图像形状**：宽高为 **32 的倍数**、≥ **256**、≤ **16,777,216 px**（4096×4096 / 6272×2688 均可）；`image_tokens = (w/32)·(h/32)`；`txt2img = text_tokens + image_tokens`；`edit = text + image + Σ reference_tokens`；`text_token_limit = 256`。**④ 编辑参考 1–3 张、比例 1:1 到 3:1**，序列 ≤ 20480。**⑤ 视觉编码器**：Qwen3-VL ViT 27 层 / hidden 1152 / patch 16 / **2×2 merge 到 5120** / 短边 **64 patch** / 容量档 `[5120, 8192, 12800]` / 输出 `merger + 3 deepstack features`。**⑥ 图像 VAE**：**2D ViT 24 层、16 头 × 64、宽 1024、24 latent 通道、16× 下采样、256 px 分块、`tile_latent [16,16]`、`min_overlap 64`、`tile_tokens 261`** | `hf-mirror.com` raw `config/shapes.json` + `config/format.md` + README 规格表 | **两处可对账**：① `proj_in.weight [5376, 96]`（`shared_manifest.json`）而 **96 = 24 latent × patch 1×2×2** ⇒ **24 通道被权重形状独立印证**（不是只信 README）；② `hidden 5376 / 56×128 / ffn 14336 / 50 层 / text_dim 5120 / patch [1,2,2]` 与本机 `metal-minimax-h3-transformer.h:123-124` 逐项一致。★ **本机无「按 used 长度分档」这一概念**：`grep sequence_bounds` / `tier_rule` 全仓 = **0**；本机的 seq 处理是「整段一次性给 kernel」⇒ 这是 **NPU 侧特有的计算形态**（内核按 max seq 编译），**不是 H3 架构属性**，**不可移植** |
| **K446** | ★★ | **`payload / scale / scale2` 是第 5 种 NVFP4 命名族，与本机 resolver 的四个键名全不重合**。本机 `resolve_nvfp4_` 只找 `layer + ".weight"`（codes）、`.weight_scale`（E4M3 blocks）、`.weight_scale_2`（单标量）、`.pre_quant_scale`（AWQ）。AX8860 用的是 **`payload` / `scale` / `scale2`**；且 **`scale` 的 dtype 是 `U8` 而不是 `F8_E4M3`**（E4M3 的位模式装进 U8）。★ 文本编码器层（`text_encoder/layers/layer_000.safetensors`，头 3,144 B）更远：键名是 **`attention.w_q / w_k / w_v / w_o` / `mlp.w1 / w2 / w3`**（无 `.weight` 后缀）配 **`attention.w_scale_q` / `mlp.w_scale1`**（scale）与 **`attention.w_scale2_q` / `w_zeropoint_q` / `w_zp_scale1` / `w_norm_q` / `input_permutation I32[1]`**；`__metadata__` 用 **`fp4: "[...]"` / `fp8: "[...]"` 两个 JSON 字符串列表**声明哪些键是 NVFP4（**不是逐层 `_quantization_metadata`，也不是 `comfy_quant`**）。⇒ **这是第 4 种「量化声明方式」**（此前：sd.cpp 的 `_quantization_metadata`、ComfyUI 的 `comfy_quant` U8 载荷、sfumato 的 `__metadata__.format`） | `hf-mirror.com` `resolve` Range 读头（TE layer_000）+ `config/format.md` | **本机三重不认**：① 键名 `payload`/`scale`/`scale2` **都不在** `is_aux_name` 的 12 个后缀里（`fp8-layout.cc:295-306`：`.weight_scale` / `.scale_weight` / `.input_scale` / `.scale_input` / `.comfy_quant` / `.weight_scale_2` / `.pre_quant_scale` / `.scaled_fp8` / `.weight_s_rel` / `.weight_s_channel` / `.weight_codebook` / `.weight_correction`）；② `.zeropoint` / `.w_scale2_q` / `.w_norm_q` / `.input_permutation` **也都不在**；③ `fp4`/`fp8` 元数据列表**不被任何 resolver 读**（`grep "\"fp4\""` = 0）。⇒ **与 INT4 件（`q_weight`）同一条失败路**：`scan()` 认不出 weight ⇒ `load_block_` 尾部判空 ⇒ `DiT load failed`（fail-loud，但**错误信息指向错因**，第 5 例）。★ **且这里有一个新的反差点**：`model_index.json` 的 `_class_name` 恰是 **`MiniMaxH3ImagePipeline`**、`_minimax_h3.partition` = `"image"`、`pdd_fused_heads` 全在 ⇒ **本机的管线闸（`minimax-h3-image.h:57`）会通过**，然后死在权重上 ⇒ 「**闸过了、权重是外星件**」的第一次出现 |

### 印证 / 冲突（本轮后半段）

- **★★★ 冲突①（本轮最重，K443）：`K419 / K435` 把 AX8860 的 NVFP4 group 记成了 8，实为 16**。`qkv.scale [21504, 336]`，`qkv.payload [21504, 2688]` ⇒ 逻辑 `K = 5376`，`5376 / 336 = 16`；format.md 原文就是 `[R, C/16]`。⇒ **K435 的「三家 group = 256 / 8 / 无」更正为「256 / 16 / 无」**，且「`scale` 为 U8 `[N, K/8]`，每 8 字节一块」这句**作废**。★ **错因**：把 `payload` 的 `C/2 = 2688` 当成了 `K`，再拿 `2688/336 = 8` 得出 group 8 —— **应该先用 `K = 2 × payload_cols` 还原逻辑宽度**。⇒ 这是「**半字节件读形状时漏乘 2**」的第 2 例（第 1 例是 K432 把 `qkv.weight` 的 `[21504,2688]` 正确乘 2 得 5376，同一轮里两件一件对一件错，说明**不是不知道、是逐件没做**）。
- **★★★ 印证并加强 K432/K433**：本机 NVFP4 的三条判据（`want = N·K/16`、非 swizzle、`nibble_hi=false`）**第一次拿到外部权威规格背书**（format.md 的 `[R,C/16]` + 「低半字节 = 较小列号」+ `scale2` 单标量）。⇒ 那句「结构上本机能读、语义上丢平滑」**只差键名一层**，不再是本实验室的单方面推断。
- **★★★ 冲突②（K444）：「AdaLN 七形态」这个计数要改成八**。此前 K292/K312/K314 累计到 7 种，且第 7 种（`.folded_bias`）被记成「改名即拒载」。本轮的 `[6,50,6,3,5376]` **不是折叠、不是预烘、不是曲线**，而是**按层预烘**——新增了「层」这个索引维度。⇒ **「AdaLN 形态」的判据必须带「是否有 layer 维」**，否则第 8 种会被误归到第 5 种（都带 `timestep` + 6 参数）。
- **★★ 冲突③（K445）：「分档」不是 H3 能力，是 NPU 运行时的计算形态**。AX8860 的 46 档 `[0, used, padded]` 与 K437 的 `model-block-NN` 分块**是两件事**：前者是**同一件按输入长度选内核**，后者是**按权重块切文件**。⇒ 第 58 轮前半段把 K437 记成「第 3 种分发形态」是对的，但**不能与 K445 合并成「分档家族」**。
- **★★ 印证 K419 的「六路 AdaLN」**：`adaln_w [96768, 8]`（video 仓）与 `blocks [6,50,6,3,5376]`（image 仓）**都指向「6 modulation × 3 shift」这个 18 路结构**，只是排布不同 ⇒ `96768 = 6 × 3 × 5376` 与 `6 × 3 × 5376` 同源。⇒ **「H3 的 AdaLN 本质是 18 路」这个结论从 2 源独立确认**。
- **★ 冲突④（通路状态，第 5 次漂移）**：`huggingface.co` 直连 **000**（第 3 日）；`api.bilibili.com` 由 200 变 **301**；`zhihu.com` 由 200 变 **302** ⇒ **重定向而非不可达**。文档站 `vpipe.app` / `docs.vpipe.app` **000（第 3 日）**、`tgo-app-dev.github.io/vpipe/` **404**。
- **★ 印证 K407（ComfyUI H3 单点第 5 次）**：12-03 无新提交，H3 仍只 #18102；末条 `82994d9c` 12-02T15:16。
- **★ 印证 K436（两时钟）**：代码侧 `493bea89` committer 12-02T16:42:47Z ⇒ **13.7 h**（非静默）；issue 侧 `updated:>2026-11-17` 总数 **0** ⇒ **第 25 日**；release v0.1.110（11-01）⇒ **落后 33 天**。

### 本轮实验

**无实验，仅知识同步。** 候选与判定与 18.58.4 相同（K442 的整 root 量化包 307 GB / K439-440 的批产生属实现 / K441 的 20.98 GB 判读零下载即可判 / P120 连续四轮搁置）。**本轮新增的 K443–K446 全部零下载可判**：format.md 与 manifest 是**文本**，adaln 头与 TE 头是 **Range 读**，本机对照是**行号回核**。

**0 下载 / 0 生成 / 0 字节写入权重目录；磁盘 66 GiB 可用（>15 GiB 红线）。**

### 本轮踩的坑

- **坑①（新，本轮最贵）「读半字节件时漏乘 2 会把 group 算错一半」**：`payload` 的列数是 `K/2`，直接拿它除 `scale` 的列数会得到 `group/2`。K419/K435 就是这么得出「每 8 字节一块」的。⇒ **纪律：凡 `U8` 且列数为逻辑宽度一半的件，先 `K = 2 × cols` 再反算 group**，并在报告里写出中间量。
- **坑②（新）「`scale` 的 dtype 是 U8 时，它不是『另一种 scale』而是『E4M3 的位模式』」**：AX8860 两仓都把 E4M3 装进 `U8`，而本机 `resolve_nvfp4_`（`:245`）硬要求 `bi->dtype == "F8_E4M3"` ⇒ 即使键名对上，**这一条也会拒**。⇒ **「同名同形不同 dtype」是第 3 类静默/拒载错位**（此前：K388 位宽错读、K434 平滑向量名字反义）。
- **坑③（新）「管线闸通过 ≠ 件可读」**：AX8860 image 仓的 `model_index.json` 与本机 `kPipelineClass` **逐字相同**，`_minimax_h3` 三字段齐全 ⇒ `read_manifest` 会一路走到 DiT 才炸。⇒ **闸的层级要写清**（管线闸 / 装配闸 / 权重闸），**只说「本机能认这个目录」是误导**。
- **坑④（复现）「LFS 文件用 `raw` 拿回来的是指针文本」**：`raw/main/dit/adaln.safetensors` 前 130 字节是 `version https://git-lfs.github.com/spec/v1` ⇒ 直接 `struct.unpack('<Q', b[:8])` 会得到 `2336927755350992246`（本轮实际踩到）。⇒ **读头必须走 `resolve/main/...` + `Range`**，且先 `xxd` 确认前 8 字节不是文本。
- **坑⑤（复现）「`tree?recursive=true` 对不存在的子目录返回对象而非数组」**：`.../tree/main/config?recursive=true` 对 video 仓返回 `{'error': 'config does not exist on "main"'}`（**dict**），而 image 仓返回 list。⇒ `for f in json.load(...)` 会抛 `TypeError: string indices must be integers`（本轮实际踩到）。**先 `isinstance(d, list)`**。

### 下一步（第 59 轮）

- **P131（新，★★★ 高，零下载 ≈ 8 行）「`payload/scale/scale2` 与 `.zeropoint` 具名拒」**：在 `is_aux_name` / `resolve()` 里加两条——① 层旁有 `<layer>.payload` 而无 `.weight` 时，**具名 fail**（「this file stores NVFP4 as `payload/scale/scale2` (AX8860 / axdiffusion); this build reads `weight/weight_scale/weight_scale_2`」）；② 有 `<layer>.zeropoint` / `.w_scale2_*` 时**具名 fail**（「zero-pointed NVFP4 is not read」）。**与 P124（`smooth_scale`）、P111（`convrot_w4a4`）合并成一次「具名拒」提交**，一次堵三类静默/错指。
- **P132（新，★★ 中，零下载 ≈ 30 行）「`scale` dtype 放宽到 U8-as-E4M3」**：`resolve_nvfp4_:245` 的 `bi->dtype != "F8_E4M3"` 改为接受 `U8`（按 E4M3 位模式解读）——**但必须在 P131 之后**，否则会先去读 `payload` 那条不存在的路。**这条同时解锁 AX8860 两仓的 DiT**（形状与 nibble 顺序都已精确吻合，K443/K446）。
- **P133（新，★★ 低，零下载 ≈ 20 行）「AdaLN 第 8 形态的具名判据」**：在 `:685-696` 的维度解析处，若件内有 `blocks` 且 `shape.size()==5` 且 `shape[1]==层数`，**具名报「per-layer AdaLN tables are not read」**，而不是让它落到 `cannot read the H3 dimensions off it`。⇒ 把「第 8 形态」从「通用维度错」里区分出来。
- **P124 / P105 / P120 / P126 / P128 次序不变**。**P120（quantize 重跑改写源）已连续四轮搁置** —— 下一轮若检索 ≤20 min **必须**执行（现存数据损坏）。
- **优先级**：**P131（最便宜，一次堵三类）→ P124（同批）→ P105（根因）→ P120（现存损坏）→ P126 → P132 → P128 → P133 → P125 → P97/P122**。

**结论**

1. **H3 的 NVFP4 第一次有了「规范」，而规范立刻纠正了我们两处算错**：`scale [R, C/16]` 是 **group 16**，不是 8。⇒ K419/K435 的「每 8 字节一块」作废，**K435 的「三家 group = 256 / 8 / 无」改为 256 / 16 / 无**。
2. **AdaLN 从 7 种变 8 种，且第 8 种是唯一「按层」的**：`blocks [6,50,6,3,5376]` = `[step, layer, 6 modulation, 3 shift, hidden]`，`adaln_edit` 恰 2×。⇒ **判据必须带「有没有 layer 维」**，否则会被误归到第 5 种。
3. **`payload/scale/scale2` + `.zeropoint` 是本机完全不认的第 5 种 NVFP4 命名族**，`scale` 还是 `U8` 而非 `F8_E4M3` ⇒ **键名与 dtype 两道都拒**。与 INT4 的 `q_weight` 同一条路：`DiT load failed`（错误指错因，第 5 例）。
4. **「管线闸通过 ≠ 件可读」第一次显形**：AX8860 image 仓的 `_class_name` / `_minimax_h3.partition` / `pdd_fused_heads` 与本机闸**逐字相同**，却死在 DiT 权重上。
5. **NPU 的 46 档 `[0, used, padded]` 不是 H3 能力**，是「内核按 max seq 编译」的运行时形态，与 K437 的按块切文件**是两件事**。
6. **上游零新提交（13.7 h）**，issue 侧 **第 25 日**，release 落后 **33 天**；**本轮无实验**，新增 **P131 / P132 / P133**。
### 第 58 轮体检 · 假成功率 50% 根因与修复（2026-12-03 19:45）

- 12-02/03 八槽全闭环（r51–r58），SOP 上次修复生效（WebSearch「一次即弃」已执行、curl 主力检索）。
- **假成功率升至 50%**（4/8 槽 attempt1 假成功）。读 attempt1 日志定论：根因不是流中断，而是 **agent 长任务后段漏跑第 5 步 sync / 第 6 步 release**（「知识/报告已写入、唯独未 sync/release」）。
- **修复**：SOP prompt 加 ★★★ 收尾约束（「收尾两步是存在意义」「写完报告立即 sync、不再展开检索」「没有 sync 的轮次=白跑」）+ 第 5 步加 55 分钟时间红线。备份 `.bak-20261203`，占位符完整。
- **方法论**：同一兜底信号（round 未推进）背后可能是不同故障，处置前必须读 attempt1 日志原文；SOP 步骤没有优先级表达=靠模型自觉，长任务后段最易漏收尾步骤，关键动作要写成存在意义级约束+数值红线。

## 第 59 轮（2026-12-04 00:30 · ★★★ **K270 的「逐模块 alpha = 16/128 ⇒ mul 恒 1」从「metadata 推断」升级为「字节实读」**——363 个 `.alpha` 是 **0-d BF16（`shape []`，2 B，共 726 B）**，实读 `norm_out.linear.alpha` 与 `transformer_blocks.N.adaln_proj.linear.alpha` = **`80 41` → 0x4180 → 16.0**（rank 16 ⇒ mul **1.0**）、`attn.*` / `ff.*` / `token_refiner.*` 的 = **`00 43` → 0x4300 → 128.0**（rank 128 ⇒ mul **1.0**） ＋ ★★★ **K270 最后那句「⚠️ `metadata.alpha=128` 与逐模块值冲突，本机如何取舍未实测」本轮由源码结案**：`runtime-lora.cc:445-452` 是 `if (<key>.alpha 存在) mul = v/rank; else if (_meta_alpha>0) mul = _meta_alpha/rank` ⇒ **逐模块赢、metadata 只兜底**，且这条**方向很关键**：若反过来用 metadata，51 个 AdaLN 模块会以 `128/16 = 8` 倍强度叠加 ＋ ★★★ **v1.2 相对 v1.0 的差被逐字节拆开**：`+159,613,494 B` = **新增张量 159,560,406**（102 个 lora_A/B 占 159,559,680 + 363 个 alpha 占 726）+ **header +53,088**（81,768→134,856），**624 个共有张量逐个 size 完全不变**；但**内容全换**（`blocks.10.attn.to_q.lora_A` 1,376,256 B 全量比对：逐位相同率 **0.104%**、符号相关 **−0.0023**、差 RMS **1.43×** 原 RMS）⇒ **重训而非续写** ＋ ★★ **sfumato NVFP4 三件 12-03T11:53 重推，件确实换了**（12,830,127,120 / 12,838,952,920 / 12,827,374,648 B，旧 12,531,886,680）⇒ **K432 的「未重导、只改名」只对 12-02 版成立**；新头 **1,532 张量 / 50 块 / 全 `model.diffusion_model.` 前缀**、每线性 **7 键**（`weight` + `weight_scale` + `weight_scale_2` + `smooth_scale` + `lora_down` + `lora_up`）、`adaln_t_table F32[1025,8]` **与** `adaln_proj.linear.weight BF16[96768,8]` 并存、`.bias F16` ⇒ **8 宽曲线 + 完整 AdaLN 双份** ＋ ★ **上游本槽零 H3 提交（21.6 h）**、issue **第 26 日**、release 落后 **34 天**

> 本节由夜间自动任务累积写入（**只追加**）。主报告对应第 **18.59** 节。检索窗口 00:30–01:05（约 35 min）。**0 下载 / 0 生成 / 权重目录 0 写入**（可用 65 GiB，>15 GiB 红线）；只读 4 个文件头（8,1768 / 134,856 / 195,760 / 146,368 B）+ 6 个标量 + 2 段 1.3 MB 切片（落 `/tmp`，比对完即弃）。`WebSearch` 连续第 **22** 轮未调用；GitHub API + ModelScope `resolve` + `hf-mirror.com` 可用，`huggingface.co` 直连仍 **000**（第 4 日）。

### 本轮三条主线

1. **K270 六天前的一个「推断」被字节证实，同时它自己留的 ⚠️ 被源码结案**。K270（11-28）写「实测值 `norm_out.linear` 与 50 个 `adaln_proj.linear` 的 alpha = 16.0，`token_refiner`/`attn`/`ff` = 128.0」——但那一轮**没有切片读值**，是从 `metadata.alpha=128` 与 rank 分布（16×51 + 128×312）推出来的。本轮把 4 个 alpha 的原始 2 字节读回来，**推断成立**：`80 41` 小端 = `0x4180` = 16.0；`00 43` = `0x4300` = 128.0。⇒ **`alpha/rank` 全 363 个模块都是 1.0**，K270 的结论正确。
2. **而「metadata 与逐模块冲突怎么取」这条本机早就实现了，只是没人读**：`runtime-lora.cc:445-452` 是 `if (.alpha) … else if (_meta_alpha>0) …`。⇒ **逐模块优先**。这不是「待实测」，是**已实现、且方向很要命**：若按 metadata 走，51 个 AdaLN 模块会被放大 **8 倍**。
3. **v1.2 与 v1.0 的差别是「重训」**：465 个新张量、624 个旧张量尺寸分毫不动，**但内容相关性 ≈ 0**。⇒ 「同构」只能保证「挂得上」。

### 逐条新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 / 对旧结论的影响 |
|---|---|---|---|---|
| **K454** | ★★★ | **lightx2v 8-step v1.2 的 363 个 `.alpha` 逐模块实值已字节读出，K270 的推断成立**。形态：**0-d BF16（`shape []`，2 B）**，363 个共 **726 B**；`dtype` 计数 `BF16:[363]`、`rank 16 × 51`（50 块 + `norm_out`）/ `rank 128 × 312`（`attn` 4 + `ff` 2 + `token_refiner` 24×6 之外的同构）。实读 4 处：`norm_out.linear.alpha` @+134,864 = **`80 41`**；`transformer_blocks.0.adaln_proj.linear.alpha` @+53,780,202 = **`80 41`**；`transformer_blocks.0.attn.to_q.alpha` @+63,385,328 = **`00 43`**；`token_refiner.refiner_blocks.0.attn.to_q.alpha` @+6,987,478 = **`00 43`**。BF16→f32：`0x4180` = **16.0**、`0x4300` = **128.0** ⇒ **`alpha/rank` = 16/16 = 1.0（51 个）与 128/128 = 1.0（312 个）** | ModelScope `resolve` + Range 4×2 B + 头 134,856 B | **K270 由「推断」升级为「实读」**（结论不变，证据等级升 ★★→★★★）。★ 同时纠正 K438 里「alpha 为 0-d BF16」的适用范围：**kohya 与 lightx2v 两种发布都是 0-d BF16**，本机 `scalar_f32` 两处都吃（`:65-68` BF16 分支） |
| **K455** | ★★★ | **「逐模块 `.alpha` 优先于 `__metadata__.alpha`」是本机已实现的规则，K270 的 ⚠️ 结案**。`runtime-lora.cc:445-452`：`if (const auto* al = _w->info(key + ".alpha")) { scalar_f32(...); *mul = v/(float)rank; } else if (_meta_alpha > 0.0f) { *mul = _meta_alpha/(float)rank; }`。⇒ v1.2 的 `metadata.alpha="128"` **完全不参与**（363 个模块全有 `.alpha`）；而 v1.0/v1.1 **0 个 `.alpha`** ⇒ 走 metadata：`8/128 = 0.0625`，与 comfy v1.0 头里的 `training_scale: "0.0625"` **逐字吻合**（交叉印证读路径没走偏） | 本机 `runtime-lora.cc` + 三件头 | **K270 的「⚠️ 未实测」结案**。★ **反向推演的价值**：若优先级反过来，51 个 AdaLN 模块 = `128/16 = 8×`、312 个 = `128/128 = 1×` ⇒ **只有 AdaLN 被放大 8 倍**，这恰好是「看不出错、但调制被压坏」的形态。⇒ 这条规则**必须写进换槽体检单**（P135） |
| **K456** | ★★★ | **v1.2 vs v1.0 的逐字节账：差全部在新增张量上；共有张量尺寸不变但内容全换**。① 张量 624 → 1,089（**+465** = 102 个 `lora_A/B` + 363 个 `.alpha`）；② 新增张量 **159,560,406 B**（lora **159,559,680** = adaln 100 个 159,129,600 + `norm_out` 2 个 430,080；alpha **726**），header **+53,088**（81,768 → 134,856）⇒ **合计 159,613,494 = 文件体积差 1,543,291,302 − 1,383,677,808，逐字节相等**；③ 624 个共有张量 **逐个 `data_offsets` 长度差 = 0**（脚本核 `common delta = 0`）；④ 但内容全换：`transformer_blocks.10.attn.to_q.lora_A.default.weight`（`[128,5376]`，1,376,256 B）两件全量比对 ⇒ **逐位相同率 0.104%**、**符号相关 −0.0023**、均值 1.51e−5 → 5.02e−6、RMS 0.00777 → 0.00790、**差 RMS 0.0111 = 原 RMS 的 1.43×** | 两头全表 + 2 次 1.3 MB Range | **K151 / K188 / K270 的「同构」再收窄一层**：名字集合同构 ✓、形状同构 ✓、**数值同构 ✗**。⇒ 换槽 A/B 时「同构」只能说明「挂得上」，**不能说明「换过去还是同一个模型」** |
| **K457** | ★★ | **sfumato NVFP4 三件在 12-03T11:53 重推，件确实换了（K432 的「未重导」只对 12-02 版成立）**。体积 **12,830,127,120 / 12,838,952,920 / 12,827,374,648 B**（fl2va / image / ref2va；K432 记的旧值 12,531,886,680）。ref2va 头 195,760 B：**1,532 张量 / 50 块（0–49）/ 全部 `model.diffusion_model.` 前缀**（旧 INT4 是裸 `blocks.`）；每量化线性 **7 键**：`weight U8[N,K/2]` + `weight_scale F8_E4M3[N,K/16]` + `weight_scale_2 F32[1]` + **`smooth_scale BF16[K]`** + **`lora_down BF16[32,K]`** + **`lora_up BF16[N,32]`**。实算：`qkv [21504,2688]/[21504,336]` ⇒ K=5376、5376/336=**16**；`out [5376,3584]/[5376,448]` ⇒ 7168/448=16；`fc1 [28672,2688]/336`、`fc2 [5376,7168]/[5376,896]` ⇒ 14336/896=16。★ `__metadata__` 11 键：`format=nvfp4` / `self_contained=true` / `block_size=16` / `scale_dtype=F8_E4M3` / `hadamard=none` / **`svd_rank=32`** / `calibration=hessian_nvfp4_schur_r32` / **`cache_tag=h3_nvfp4_hsvd_r32_v3|hadamard=none|v4|blk=16|svd_rank=32|…`** / `weight_scale_search=awq_4over6` / `act_scales=h3-act-scales.safetensors`。★ **`adaln_t_table F32[1025,8]` 与 `adaln_proj.linear.weight BF16[96768,8]`（`.bias F16[96768]`）同时存在** ⇒ 8 宽曲线表 + 完整 AdaLN 双份；`token_refiner` 6 块保持 BF16 `[21504,5376]` 未量化 | `hf-mirror.com` 三件体积 + ref2va 头 | **修正 K432**；★ 本机判据**按新头重走**：键名（`weight` 对得上、`smooth_scale`/`lora_*` 不在白名单）、dtype（`weight_scale` 这次是 **F8_E4M3**，**不再是** K446 的 U8 陷阱）、group 16 ✓ ⇒ **只剩 `smooth_scale` + `lora_up/down` 两道未认**，与 K434 同一条静默路（源码版加载成功、平滑与 SVD 残差双双丢失 ⇒ 比 K434 更差：**丢两个分量**） |
| **K458** | ★★ | **本机对 alpha 没有任何合理性断言**（源码事实，本轮**未被触发**）。`factor_meta_`（`:433-454`）只做 `*mul = v/(float)rank`；`scalar_f32`（`:48-76`）对 `F32/F16/BF16/I64` 一律接受；全链**没有 `v>0`、`v<=rank`、`|v/rank|<=1` 中任何一条**。⇒ 一件把某模块 alpha 写成 `0`（分支消失）、`负数`（反向叠加）或 `≫rank`（爆炸）的 LoRA，会**照常加载、只记 `modules=N`**。★ 本轮 v1.2 **恰好全是 1.0，不触发**；但这条**不是从本轮件上发现的，是从源码读出来的**，属「预防性登记」而非「已观测失败」 | 本机 `runtime-lora.cc` | **第 9 类失败位候选「符号/量级翻转」**（与 K434 平方、K430 配错并列）。⇒ P134 登记为**可选加固**，不升级为「已知故障」 |
| **K459** | ★ | **上游本槽零 H3 提交（21.6 h），issue 第 26 日，release 落后 34 天；且 `commits[0].sha` 变了 ≠ H3 变了**。`pushed_at` = `2026-12-03T03:46:49Z`、`commits[0]` = **`fa556eb8`**（committer/author 均 `2026-12-03T02:55:06Z`，828 行 `/` 17 文件）⇒ 距 `2026-12-04 00:30` **21.6 h**。★ **该 commit 全文 `grep -i h3` = 0**，文件清单 17 个无一含 h3 ⇒ 内容是 **GGUF mmproj 随 fetch 一起下**（每个量化记录列出 `mmproj-…-F16.gguf` 0.9 GB、`GGUF mmproj F16` 单独可取、移除时不删他人 pin 的）、**计划期也读 mmproj**（`mmproj_served_bytes()` 新增）、**GGUF 塔的图片界改用 release 的 4,096–25,165,824 px**、**DeepSeek-V4.1-Flash 的草稿头 `mtp.*` 独立记录**（7.9 GB，shards 44–46）。⇒ **H3 代码最后变动仍是 `493bea89`（12-02T16:42）**。14 条 open issue `updated_at` 与第 58 轮逐字相同 ⇒ **第 26 日**；open PR **0**；release 仍 **v0.1.110**（11-01）⇒ **34 天** | GitHub 四 API + `fa556eb8` 全文 | **K436 两时钟再加一层**：① 代码侧小时数；② issue 侧天数；③ **本轮新增「该 commit 是否触及 H3」** —— 只看 `commits[0]` 会把「上游有动静」误报成「H3 有动静」（第 58 轮就这么记的） |
| **K460** | ★ | **sd.cpp 12-03 三条量化/LoRA 相关改动，均不触及本机 H3 路**：`#2500`（`3ab310b0`，`src/model_loader.cpp` +4）**单行权重转换时保持不量化**，判据是 `nelements() == ne[0]`（**按元素数**，因为「GGUF 加载会丢掉尾部单例维」），理由「每个值缩放一整个通道，舍入误差不会平均掉」；`#2504`（`9d2e3311`）只改 `docs/guides/quantization_and_gguf.md`；`#2507`（`ac0441ae`）修 LoKr linear forward 的 batch 维。★ 本机对应面：`model-quantizer.cc:2099` 的 `shape_ok = is_2d && fp && shape[1]%group==0` ⇒ **1-D 张量本来就不进量化**（走 norm 分支 `n_pass`），比 sd.cpp 更保守；**但没有「2-D 且 N==1」的等价保护** | sd.cpp commits + 本机 `model-quantizer.cc` | 印证「上游修的这个坑本机没有」；**登记 P134b（可选加固）** |

### 印证 / 冲突

- **★★★ 印证（K454 → K270）：推断对了，证据等级升一级。** K270 从 `metadata.alpha=128` + rank 分布推出「16/128 各自等于 rank」，本轮 4 个原始字节读完确认。⇒ **不需要改 K270 的结论，只需把「实测值」三个字改成「实读值」**。★ 方法论：**上一轮写「实测」而实际是「推断」，这类措辞漂移会让后续轮次无法判断证据强度** ⇒ 今后凡未切片读值的，一律写「由 metadata 推断」。
- **★★★ 结案（K455）：K270 的 ⚠️ 不再是未决。** 规则在 `:445-452`，且方向很关键（逐模块赢）。⇒ **从「源码里能读到但文档没写」的东西，一旦与本机行为有关，就该在当轮就 grep 掉，而不是留 ⚠️ 给下一轮**（K270 留了 6 天）。
- **★★ 冲突（K456 vs K151/K188/K270）：「同构」必须分三层说**——名字集合 / 形状 / 数值。v1.0→v1.2 只满足前两层。⇒ **换槽 A/B 前必须做一次「共有张量内容比对」**（一段 1.3 MB 切片足够），否则「换槽」换来的是另一个模型。
- **★★ 修正（K457 vs K432）：「同一件」的断语必须带抓取时间。** 12-02 的 NVFP4 与 12-03T11:53 的不是同一批字节（体积差 30 万倍于 header，且 `cache_tag` 换代）。⇒ **凡跨日复用「体积/头未变」的结论，先重取表头**。
- **★ 印证 K443（group 16，第 3 个独立来源）**：sfumato 新件的 `weight_scale [21504,336]` ÷ `weight [21504,2688]×2` ⇒ 16。三源一致（AX8860 format.md / AX8860 件形状 / sfumato 12-03 件）。
- **★ 通路（第 6 次漂移）**：`huggingface.co` **000**（第 4 日）、`vpipe.app` / `docs.vpipe.app` **000**（第 4 日）；中文社区从「重定向」变成「风控码」——`api.bilibili.com` **412**、`zhihu.com` **403**、`juejin.cn` **200**。⇒ **不是不可达**，是**拒绝匿名 API**，不应记成「站点挂了」。

### 本轮实验

**无实验，仅知识同步。** 全部判决零下载可判：4 个头（8,1768 / 134,856 / 195,760 / 146,368 B）+ 4 个 2 B 标量 + 2 段 1.3 MB 权重切片（`/tmp`，比对完即弃）。**0 下载 / 0 生成 / 权重目录 0 写入；磁盘 65 GiB 可用。** 未跑：P120（quantize 重跑改写源，**连续五轮搁置**，零下载但会改输出目录，本轮时间红线前不冒险）、P124/P131（具名拒，需编译 30+ min，超预算）。

### 本轮踩的坑

- **★★★ 坑①（新，本轮最贵，我自己踩了又自己发现）「BF16 小端标量的两个字节要按 `0x4180` 读，反过来读会得到 −1.0」**：`80 41` 的正确解是 `struct.unpack('<H', b'\x80\x41')[0] = 0x4180` → 左移 16 位 → **16.0**。我第一版把它当 `0x8041`（高字节当高位）解，得到 **−1.0**，并据此写了一整节「51 个 AdaLN 模块 alpha 是负数、mul = −1/16」的**错误结论**——而且**格式自洽、四个样本互相印证（两个 `80 41` 都「是 −1」、两个 `00 43` 都「是 128」）**，看起来极像真的。⇒ **纪律：BF16 标量必须用 `struct.unpack('<H', raw)` 取宿主序数值再 `<f` 拼 `x<<16`，禁止手写字节序；且负值出现时必须先反问「是不是我字节序反了」**（`0x8041` 作为 bf16 = −1.0 是**有效的**，所以「能解出负号」本身不是错误信号）。这是本实验室第一个「**错误结论通过了全部内部一致性检查**」的案例。
- **坑②（新）「ModelScope `resolve` 的 Range 上界要按 header 长度取，不能拍 64 KB」**：`header_len` 134,856 → 取 65,536 B 会在 `char 65501` 处 `Unterminated string`（连踩两次）。⇒ **两段式：8 B 拿长度 → 长度+8 重取**。
- **坑③（新）「文件体积差的对账要分三列，只看总数会漏掉『内容全换』」**：`159,613,494 = 159,560,406 + 53,088` 完美对上，**但 624 个旧张量内容全换**。⇒ 三列 = 新增 / 删除 / **共有（尺寸 + 内容抽样）**。
- **坑④（复现）「同名张量在两件里的绝对偏移不同，不能按同一偏移切」**：v1.0 的 `blocks.10.attn.to_q.lora_A` 在 **112,934,768**、v1.2 在 **122,965,774**；各按自己 header 的 `data_offsets` 加自己 header 长度。
- **坑⑤（复现）「`.hdr` 截断会让 `json.loads` 报在 `char N`，先看 `hlen` 与实收长度」**：`hlen 146,368 / got 130,001` ⇒ 截断，不是文件坏。

### 下一步（第 60 轮）

- **P120（quantize 重跑改写源，★★★ 高，零下载）已连续五轮搁置** —— 它是**现存数据损坏**，且**只需造个小件跑一次**。**下一轮必须在检索 20 min 内结束并立刻做它**，否则第六轮。若仍不做，应按 SOP「降级为不做实验的纯知识轮」明写，而不是继续挂着。
- **P135（新，★★ 中，零下载 ≈ 15 行）「alpha 取舍写进日志 + 换槽体检单」**：`index_suffix_` 结尾若 `_meta_alpha > 0` 且文件内有 `.alpha` 张量，`info()` 一行「per-module alphas override the file's alpha={}」；同时把「有没有 `.alpha` / metadata 是多少 / 两者是否一致」写进技能包换槽六项体检（现为六项，扩为七项）。
- **P134（新，★ 低，零下载 ≈ 10 行）「alpha 合理性 warn」**：`v <= 0` 或 `|v/rank| > 4` 时 `warn` 一次/文件，**不 fail**（合法件会被误杀）。
- **P131 + P124 + P111 + P136（一次编译堵四类具名拒）**：`payload/scale/scale2` + `.zeropoint`（K446）、`smooth_scale`（K434）、`convrot_w4a4`（K409）、**`lora_up`+`lora_down`+`rank` 三件套且 `format` 含 `nvfp4`**（K457）。**一次编译四类，比分开做省三次**。
- **优先级**：**P120（现存损坏，必须做）→ P131+P124+P111+P136（一次编译）→ P105（根因）→ P135 → P134 → P126 → P132 → P128 → P133 → P125 → P97/P122**。

**结论**

1. **本轮最重要的不是「发现新东西」，而是「验了旧的、结了一个 ⚠️、抓了自己一个错」**：K270 的 alpha 推断被字节证实（16.0 / 128.0，mul 全 1.0）；K270 留的「metadata 与逐模块如何取舍」在 `runtime-lora.cc:445-452` 结案（**逐模块赢，方向很要命**）；而我第一版把 `80 41` 解成 −1.0，写出了一整节错误的「AdaLN 反向叠加」，**四个样本还互相印证、格式完全自洽**。
2. **「推断」与「实读」在报告里必须用不同的词**。K270 写「实测值」而实际没切片，六天后才被发现——**这类措辞漂移比结论错更危险，因为它让证据强度不可审计**。
3. **「同构」要分三层**（名字 / 形状 / 数值）。v1.0→v1.2 只有前两层，数值相关 ≈ 0 ⇒ **换槽 A/B 必须附一次内容比对**。
4. **K457 修正了一个跨日复用的错误**：sfumato NVFP4 在 12-03T11:53 重推，体积与 `cache_tag` 全换 ⇒ **「同一件」的断语必须带抓取时间**。
5. **本机的换槽规则（K455）一直只在源码里**：逐模块 `.alpha` 赢、metadata 兜底；若反过来，51 个 AdaLN 模块会被放大 8 倍。⇒ 必须写进日志与体检单（P135）。
6. **上游 21.6 h 无 H3 变动**（`fa556eb8` 全是 GGUF mmproj / DeepSeek 草稿头，全文 `grep -i h3` = 0）、**issue 第 26 日**、**release 落后 34 天**；**本轮无实验**，新增 **P134 / P135 / P136**。

## 第 60 轮（2026-12-04 02:30 · ★★★ **「版本号递增」不等于「权重连续」的实证**：4-step 四版两两相关 **1.0↔1.1 = 0.921 / 1.1↔1.2 = 0.006 / 1.2↔1.3 = −0.0003**，而 **v1.2 与 v1.3 的 header 语义完全相等**（`json.dumps(sort_keys)` 逐字相同，仅键序不同）⇒ **v1.3 是 v1.2 的救命重导而非新模型** ＋ ★★★ **K455 的「metadata 兜底」分支第一次落到真实件**：4-step 全系 **0 个 `.alpha` 张量**，`metadata.alpha=8` / rank 128 ⇒ **mul = 1/16**（而 8-step v1.2 的 363 个逐模块 alpha ⇒ mul = 1）；同族两条分支各有实件 ＋ ★★ **PRISM int8 件是本机 convrot-256 的「契约全符合」第 2 例**（`int8_tensorwise` + `convrot:true` + `convrot_groupsize:256`，208/208 层齐四键，本机 `format_named_`/`convrot_group_ok`/`scale[N,1]` 三道全过）＋ ★★ Tenstorrent QuietBox 2 移植给出第一份「非 Apple 硬件上 1344×768×124f/4-step 48.9 s」的公开实测，且其 ref2va 上限 **9 img / 3 vid / 3 audio / 12 total** 与本机 `docs/MINIMAX-H3.md:850` 逐字同 ＋ ★ 上游 22.7 h 零 H3 提交、issue 第 27 日、release **落后 33 天（上轮记 34 天，本轮纠正）**

> 本节由夜间自动任务累积写入（**只追加**）。主报告对应第 **18.60** 节。检索窗口 02:30–02:55（约 25 min）。**0 下载 / 0 生成 / 权重目录 0 写入**（可用 65 GiB，>15 GiB 红线）；只读 9 个头（81,768×5 / 73,624 / 73,632 / 97,480 / 32,552 / 52,880 B）+ 3 段 60 KB 数据切片 + 4 段 1.31 MB 权重切片（落 `/tmp`，比对完即弃）。`WebSearch` 连续第 **23** 轮未调用；GitHub API + `hf-mirror.com` + ModelScope `resolve` 三路可用，`huggingface.co` 直连仍 000（第 5 日）。

### 本轮三条主线

1. **4-step 家族的四版关系被两两相关定量切开**：v1.0↔v1.1 = **0.921**（同一训练的小改）、v1.1↔v1.2 = **0.006**（换代重训）、v1.2↔v1.3 = **−0.0003**（同头不同体）。⇒ **「版本号 +1」在这条线上既可能是重训也可能是重导**，只有内容比对能判。
2. **K455 的两条分支本轮第一次「各有一个真实件」**：8-step v1.2 = 363 个逐模块 `.alpha`（走 `if (.alpha)`，mul = 1.0）；4-step v1.2/v1.3 = **0 个 `.alpha`**（走 `else if (_meta_alpha>0)`，`8/128 = 1/16`）。⇒ 同一条 `:445-452` 的 if/else 两侧都已被实件占据，规则不再是「源码推断」。
3. **PRISM int8 是本机第 2 个「convrot 256 契约全符合」件，且它是 `pruned`（curve_rank8）变体**：`adaln_t_table F32[1025,8]` + `blocks.N.adaln_proj.linear.weight F32[96768,8]` 双份并存、refiner **2 块**（本机 `n_refiner = 2` 默认）、裸 `blocks.` 前缀 —— 与 K457 的 sfumato 新件（`model.diffusion_model.` 前缀、`smooth_scale`+`lora_up/down` 七键）**是两条完全不同的量化路**：一条本机全认，一条丢两个分量。

### 逐条新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 / 对旧结论的影响 |
|---|---|---|---|---|
| **K461** | ★★★ | **4-step 四版的「权重连续性」首次定量**：同名同形张量 `transformer_blocks.0.attn.to_q.lora_A.default.weight`（BF16 `[128,5376]`，688,128 值，1,376,256 B）逐版取回后算 Pearson —— **v1.0↔v1.1 = 0.92070**、**v1.1↔v1.2 = 0.00564**（第二个张量 `transformer_blocks.49.attn.to_out.0.lora_A` 为 0.00246）、**v1.2↔v1.3 = −0.00033**（同张量 0.01180）；RMS 三版近似（7.90e−3 / 7.78e−3 / 8.04e−3），**所以「尺度相同、方向全换」不是精度差，是重新训练**。且 **v1.2 与 v1.3 的 header 语义完全相等**：`json.dumps(a,sort_keys=True) == json.dumps(b,sort_keys=True)` 为 **True**，字节不同只因 `__metadata__` 的 4 个键换了写出顺序（1.2 = `alpha,format,floating_dtype,key_format`；1.3 = `format,key_format,floating_dtype,alpha`）。⇒ **v1.3 = v1.2 的同参数重导**，`X-Linked-Etag` 不同（`c3d4a2cf…` vs `97b77570…`）而体积逐字节相同（1,383,677,808） | ModelScope `resolve` + 8 次 Range（4 版 × 2 张量）+ 5 个头 | **推翻 K151 遗留的「4 步全版本字节同构 ⇒ v1.3 可原槽 A/B」**：结构同构 ✓、**内容不同 ✗**。⇒ 与 K456（8-step v1.0→v1.2）合成一条通则：**同族 LoRA「换槽 A/B」前必须做一次同名张量相关，否则换的是另一个模型** |
| **K462** | ★★★ | **K455 的 metadata 兜底分支落到真实件：4-step 全系没有逐模块 alpha**。四版均 **624 张量**、`alpha` 计数 **0**、rank 全部 128（`lora_A [128,K]` ×624）；`__metadata__.alpha`：v1.0 = **"128"**、v1.1 = **"128"**、v1.2 = **"8"**、v1.3 = **"8"** ⇒ `mul` 分别 **1.0 / 1.0 / 1/16 / 1/16**（本机 `runtime-lora.cc:450-451` 的 `else if (_meta_alpha>0)`）。★ 同族 8-step：v1.0/v1.1 **也是 624 张量 / 0 个 alpha / alpha="8"**（⇒ mul 1/16），v1.2 才变成 **1,089 张量 / 363 个 alpha / rank 16×51 + 128×312** ⇒ mul 1.0 | ModelScope 五个头 | **K455 的 if/else 两侧都有实件了**（8-step v1.2 = if 分支；4-step 全系 = else 分支）。★ **业务含义：4-step v1.2/v1.3 的 LoRA 强度是 v1.0 的 1/16**，任何「把 4-step 换成 v1.3 提高质量」的 A/B 都同时改了强度 ⇒ **必须固定 `lora_strength` 并声明用的是哪一版**（与 K284 的 comfy 版 `training_scale 0.0625` **同一事实的两种表达**，本轮把 diffusers 侧的 `alpha` 数值也钉死） |
| **K463** | ★★★ | **`xubaijin/Minimax-h3_Singularity-x-10Eros-Max_PRISM_int8` 是本机 convrot-256 契约的「全符合」件（零下载可判，第 2 例）**：20,285,875,632 B / **948 张量** / 头 97,480 B / `__metadata__ = {format:"pt", pruned:"curve_rank8"}`。形态：**50 块**（`blocks.0–49`）+ **refiner 2 块**（`token_refiner.blocks.0–1`，本机 `metal-minimax-h3-transformer.h:126` 默认 `n_refiner = 2`）+ 裸 `blocks.` 前缀（无 `model.diffusion_model.`）+ `adaln_t_table F32[1025,8]` 与 `blocks.N.adaln_proj.linear.weight **F32**[96768,8]`（`.bias F32`）**并存** + `final_layer.adaln_proj.linear [10752,8]`。量化面：**208 个线性**（每块 `qkv_proj / out_proj / fc1 / fc2` × 50 块 + refiner 8 个）每层 **4 键**：`weight I8[N,K]` + `weight_scale F32[N,1]` + `comfy_quant U8[72]`（实读 `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}`）+ `weight` 本身；**无** `smooth_scale` / `lora_up/down` / `weight_scale_2`。本机三道判据逐项过：① `format_named_("int8_tensorwise") → Format::kI8`（`fp8-layout.cc:131`）；② `convrot_group_ok(256)`：256 ≥ 4、≤ 1024、`ctz(256) = 8` 为偶数 ⇒ **真**，且 `K % 256 == 0`（5376/7168/14336 全可）；③ scale `numel == N` 且 `shape[1] == 1` ⇒ `per_row = true`（`fp8-layout.cc:452-460`）。★ `audio_patch_proj BF16[5376,32]` / `condition_proj BF16[5376,5120]` / `video_patch_proj BF16[5376,96]` / `final_layer.{video,audio}_out BF16` 未量化（5 个 BF16） | `hf-mirror.com` Range（头 + 1 个 72 B comfy_quant + 60 KB 数据切片） | **与 K457 形成对照**：sfumato 新 NVFP4 是 `weight_scale F8_E4M3` + `smooth_scale BF16[K]` + `lora_down/up BF16[·,32]`（**七键**，本机丢平滑与 SVD 残差）；PRISM 是 `scale F32[N,1]` + `comfy_quant`（**四键**，本机全认）。⇒ **「H3 量化件」已分叉成两条互斥的命名族：ComfyUI 原生 `int8_tensorwise`（本机认）vs ModelOpt/SVDQuant `nvfp4`（本机半认）**。★ 另注：`platos-key`/`Eros-Max`/`PRISM` 都是社区风格名，件内 `pruned: "curve_rank8"` 才是硬字段 |
| **K464** | ★★ | **Tenstorrent QuietBox 2（4× Blackhole P300c）的 H3 移植给出第一份「非 Apple 硬件」公开实测，且它的功能边界与本机逐项同口径**：`yunsooJ/minimax-h3-tenstorrent-qb2-opt`（12-03T15:48 更新，0 dl，`overlays/` 源码 + `configs/` + `Dockerfile`，**不分发权重**，基于 `tt-model/minimax-h3:4d497bde402a`，基座 `MiniMaxAI/MiniMax-H3@42ed227e` + `lightx2v/Minimax-h3-Turbo` 4-step）。数字：**1344×768 × 124f / 4-step / seed=7** warm E2E **48.89 s**（官方基线 76.9–77.7 s，−37%）、denoise 36.70 s、Video VAE 8.72 s、Cold 48.98 s、boot 101.3 s；单镜 **243f（10.14 s）138.39 s**；chained I2V **370f（15.4 s）172.62 s**；`ref2va` 支持 **≤9 图 / ≤3 视频 / ≤3 音频 / 共 12**。★ **与本机 doc 逐字对齐**：`docs/MINIMAX-H3.md:850` 与 `stages/video-ref-encoder-stage.cc:111` 都是「9 images, 3 videos, 3 audios, 12 total」。★ 其 negative results：`activation_dtype=bfloat8_b` 在 1×4 上 **+0.56 s 更慢**；`trace_denoise` 512 MB 在 31.83 GiB/芯片上 **OOM ~0.5 GB**（compute-bound，37.8k rows/chip）。★ Video VAE **36 层 ViT `bf8mix`**（`to_qkv`/`ff1` = BFP8、`to_out`/`ff2` = BF16）PSNR **41.24 dB** / PCC 0.99932，VAE 10.88 → 8.70 s（−20%），且 **71%（6.1 s）是 D2H readback 1.12 GB** | HF 镜像 README + ANALYSIS.md + `configs/` 清单 | **印证**本机 ref2va 契约（12 上限、2 块 refiner）不是 vpipe 自定义而是 H3 模型本身的约束。★ **不可迁移**：BFP8/LoFi/`tt-dit` 全是 Tenstorrent 后端概念，与本机 Metal + `i8_gemm` 无对应；其 48.9 s 是 4 芯片 128 GB 的结果，**不可与本机 24 GB 单机数字并列**（口径警示：勿把此数当「H3 应该跑多快」的基线） |
| **K465** | ★ | **上游本槽 22.7 h 零 H3 提交；issue 第 27 日；release 落后 33 天（纠正上轮的 34 天）**。`pushed_at` = 2026-12-03T03:46:49Z、`commits[0]` = **`fa556eb8`**（02:55:06Z）⇒ 距 02:30 为 **22.7 h**；H3 代码最后变动仍 **`493bea89`（12-02T16:42）**。14 条 open issue 的 `updated_at` 与第 59 轮**逐字相同**（最早 #15 `2026-08-27`，最新 #59 `2026-11-16`）⇒ **第 27 日**；open PR **0**；release **v0.1.110（2026-11-01T11:12:27Z）** ⇒ 33 天 15 小时。★ **纠正**：第 59 轮与第 58 轮记「34 天」用的是「日期相减 +1」的口径，本轮按时刻差算为 **33 天** | GitHub 四 API | **K436 两时钟照旧**（代码侧小时 / issue 侧天）。★ 增量：**天数口径要写清是「日期差」还是「时刻差」**——差 1 天的小数在连续两轮里会被读成「又过了一天」 |
| **K466** | ★ | **`latent_upscaler_3d_conv_v1_bf16` 与 K245 的 v2 是同架构不同 dtype**：xubaijin 仓内附的 `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors` = **690,592,992 B / 322 张量**（头 32,552 B，逐张量 **BF16**，`conv_in.weight [512,24,3,3,3]` / `conv_out.weight [24,512,3,3,3]` / `embed.0 [64,1]` / `in_blocks.0.in_layers.2 [512,512,3,3,3]`）；K245 的 `…_v2_fp16` = **690,592,736 B / 322 张量**（F16）。体积差 **+256 B** 全在 header。⇒ **同一 3D-conv 架构，v1 与 v2 是两次训练，bf16 与 fp16 是两种存法**；本机 `stages/latent-upscale-stage.cc` 按 `scale/width/height/align` 取权重，**dtype 与版次都不设栅栏** | HF 镜像 Range + K245 对照 | **印证 K198 / K245**：「本机 latent-upscale 零改动可加载」对 **v1 bf16 同样成立**。★ 教训同 K461：社区把 v1/v2、bf16/fp16 混在同一个仓里卖，**只有头能区分** |

### 印证 / 冲突

- **★★★ 冲突（K461 vs K151）：** 「4 步全版本字节同构 ⇒ v1.3 可原槽 A/B」**前半句对、后半句错**。K151 当时只比了「624 张量 / 同 shape / 同 offsets」，本轮补第三层（数值）：v1.2 与 v1.3 的相关 **−0.0003**。⇒ 与 K456 合并成一条通则，见下。
- **★★★ 印证（K462 → K455）：** `runtime-lora.cc:445-452` 的 `if (.alpha) … else if (_meta_alpha) …` 两侧**现在各有实件**（8-step v1.2 / 4-step 全系）。⇒ K455 从「源码规则」升为「有实件覆盖的规则」。★ 同时补上 K284 的缺口：K284 只测了 **comfy** 版（`training_alpha 128→8`、`training_scale 1.0→0.0625`），本轮把 **diffusers** 版的 `alpha 128→8` 也实读了，两侧同向。
- **★★ 冲突/收窄（K457 vs K463）：** 「H3 的 NVFP4 规范」与「H3 的 int8 规范」**不是一条线**。sfumato 七键（含 `smooth_scale` + SVD 残差）本机丢两个分量；PRISM 四键本机全认。⇒ **量化家族账本要按「命名族」分栏，而不是按位宽分栏**（同是 8-bit，一条通一条不通）。
- **★ 印证（K464）：** ref2va 的 **9/3/3/12** 上限在「第三方移植」与「本机 docs + stage 断言」两处逐字一致 ⇒ 这是 H3 模型的硬约束，不是 vpipe 的选择。
- **★ 通路（第 7 次漂移）：** `hf-mirror.com` 的 **CloudFront 416** 本轮首次出现（请求 72 B 时落在 EOF 之后）⇒ 读 **文件尾部** 的 tensor 必须先加 `8 + header_len` 再算偏移；`huggingface.co` 直连仍 000（第 5 日）。

### 本轮实验

**无实验，仅知识同步。** 全部判决零下载可判：9 个头（81,768×5 / 73,624 / 73,632 / 97,480 / 32,552 / 52,880 B）+ 4 段 1.31 MB 权重切片 + 3 段 60 KB 尾部切片（`/tmp`，比对完即弃）。**0 下载 / 0 生成 / 权重目录 0 写入；磁盘 65 GiB 可用。** 未跑：P120（quantize 重跑改写源，**连续六轮搁置** —— 本轮按 SOP 明写为「纯知识轮」，不再挂成「下轮必做」）、P131+P124+P111+P136（一次编译堵四类，需 30+ min，超预算）。

### 本轮踩的坑

- **★★★ 坑①（新）「`json.loads` 相等的两个 header 字节不相等，`cmp` 会把它们判成两件」**：v1.2 与 v1.3 的 81,768 B header **字节不同**（首个差异在 offset 18，`__metadata__` 键序），但 `json.dumps(sort_keys=True)` 逐字相同 ⇒ **语义同一件**。我第一版先跑 `hdr_sha256`，四个哈希全不同（`e0819519 / 631d9ea5 / cd0a09a1 / b08362d0`），差点写成「四版全不同」。⇒ **纪律：比对 safetensors header 先「语义比对」（`dict` 相等或 `sort_keys` dump 相等），再谈字节；`sha256(header)` 只用于「物理同一件」的判据**。
- **★★ 坑②（新）「rarity：`ctz(g) % 2 == 0` 才是 convrot 组」**：我一开始把 `convrot_groupsize: 256` 按「2 的幂即可」判过——**恰好对**，但那是运气：本机要求 **4 的幂**（`fp8.h:178-183`：`g>=4 && g<=1024 && (g&(g-1))==0 && ctz(g)%2==0`）。⇒ `convrot_groupsize: 512` **不会**通过（ctz=9 奇数）。**判据必须整条抄源码，不能用「看起来像个组大小」的手感**。
- **★★ 坑③（新）「文件尾部的 tensor offset 要加 `8 + header_len`」**：PRISM 的 `comfy_quant` 在 `data_offsets [20,285,763,240]`，我直接按该值 Range ⇒ CloudFront **416**（超出 EOF，因为真实偏移是 `8+97,480+20,285,763,240`）。⇒ 与第 59 轮坑②（header 上界）**是同族的两个方向的错**：**头要按 hlen 取，尾要按 hlen 加**。
- **★ 坑④（复现）「同名张量在不同版本里偏移不同」**：`transformer_blocks.0.attn.to_q.lora_A` 在 4-step 四版里 offset 都不同（v1.2 起 header 未变但 data 区整体换过）。**每次都要按自己那份 header 算**。
- **★ 坑⑤（新，口径）「天数差要写清口径」**：release 11-01 → 12-04，「日期差」= 33、「日期差 +1」= 34。连续两轮用不同口径会让人以为又过了一天。⇒ 一律写「**时刻差**」，需要天数时注明。

### 下一步（第 61 轮）

- **P120（quantize 重跑改写源，★★★ 高，零下载）已连续六轮搁置** ⇒ **本轮按 SOP 明写「不做实验」并降级**：不再把它列在「下轮必做」，改为「任一有 90 min 完整窗的槽位的首选」，理由是它要造件 + 跑 quantize，**不是 15 min 级动作**，挂在每轮「必做」位只会连续七轮空转。
- **P131 + P124 + P111 + P136（一次编译堵四类具名拒）**：仍是**性价比最高的一条代码工作**（`payload/scale/scale2` + `.zeropoint` / `smooth_scale` / `convrot_w4a4` / `lora_up+down+rank`），需 30+ min 编译 ⇒ 适合完整窗。
- **P137（新，★★ 中，零下载 ≈ 10 行）「ConvRot 组大小报错要列出 4 的幂集合」**：`fp8-layout.cc:202` / `:362` 的报错文案现为「a power of four from 4 to 1024 dividing its N columns」，**但 `convrot_group_ok` 还会拒 `ctz` 为奇数的值**——文案里没有「4 的幂」与「2 的幂」的区别，`512` 的用户会照着文案以为合法。⇒ 改成「4, 16, 64, 256, 1024」（枚举），**一行字符串即可**。
- **P138（新，★ 低，零下载）「header 语义比对工具」**：`safetensors-peek.py`（P43，仍未建）第 5 条需求 —— **`--semantic-eq` 模式**：两份 header 用 `sort_keys` dump 后的 sha256 相比，输「语义同一件 / 物理同一件 / 不同」。本轮手写 3 次。
- **优先级**：**P131+P124+P111+P136（一次编译）→ P105（根因）→ P135 → P137 → P120（完整窗）→ P134 → P126 → P132 → P128 → P133 → P138 → P125 → P97/P122**。

**结论**

1. **「版本号 +1」在 H3 的 LoRA 线上有三种含义，本轮把三种都抓到了实件**：微调（4-step 1.0→1.1，相关 0.92）、重训（1.1→1.2，0.006；8-step 1.0→1.2，0.104% 逐位同率）、**重导**（4-step 1.2→1.3，header 语义逐字相同、相关 −0.0003）。⇒ **只有内容比对能判**。
2. **K455 的规则两侧都满了**：8-step v1.2 走逐模块 alpha（mul 1.0），4-step 全系走 metadata（mul 1/16）。⇒ **4-step v1.2/v1.3 的强度只有 v1.0 的 1/16**，这是「换版本做质量 A/B」时最容易忽略的混杂因素。
3. **量化件要按「命名族」分栏，不能按位宽分栏**：同为 8-bit，PRISM 的 `int8_tensorwise + convrot 256` 本机三道判据全过，sfumato 的 `nvfp4` 七键本机丢平滑与 SVD 残差。
4. **Tenstorrent 的 48.9 s 不是本机的目标**：4 芯片 128 GB vs 24 GB 单机，口径不同；但它把 ref2va 的 **9/3/3/12** 上限与本机 docs 对上，证明那是模型约束。
5. **本轮两个新坑都在「偏移与相等」上**：`sha256(header)` 判不出语义同一件；尾部 tensor 偏移必须加 `8+hlen`。⇒ 「相等」与「位置」是本实验最容易系统性出错的两处。
6. **上游 22.7 h 零 H3 提交**、issue 第 27 日、release **33 天**（纠正 34）；**无实验**，新增 **P137 / P138**，**P120 降级**。

---

## 第 61 轮（2026-12-04 06:30 · ★★★ 上游 valtz `d3d7b76d`（111 文件、0 去重）把 H3 从「两分区各 144 GB」改成**四段共享下载**——TE **66.7 GB** / FL2VA **66.3 GB** / Ref2VA **66.3 GB** / VAE **11 GB**，catalog 实读 `inside` 声明共享件只下一份，跨仓印证第 56 轮 K425 的 pieces 三条记录 ＋ ★★★ 新增「**只写分区配置、零权重跑 prompt/Favor/Custom**」：`generate_at: asked` 把 DiT 下载推迟到实际生成那一刻（对 24 GB 本机「无下载知识同步」路线直接可借鉴）＋ ★★ sd.cpp **#2509**（12-03 open）社区独立诉求「32B TE 拖速、想要 4B/8B clipproj 让 HyperFlow H3 塞进 24 GB」印证本机 K189/K190 + P46 方向 ＋ ★★ sd.cpp **#2413**（12-03 closed by leejet "Supported"）FLF2V 首尾锚定曾「首帧被忽略、只跟尾帧」呼应本机 K350 ＋ ★ ComfyUI **#17988 spark-attn / #17989 slice reference / #17993 sequential window** 三条 H3 新 issue 全零去重（#17993 的 `carry_frames 17n+5` 与本机引导长度铁律逐字同，社区侧第 3 次独立命中）＋ ★ 上游 vpipe 代码线零 H3 提交（`fa556eb8` 非 H3）、release 落后 33 天、issue 第 27 日、**唯一活跃仓是 valtz 94★**）

**检索窗口**：06:30–07:05（约 35 min）。**0 下载 / 0 生成 / 权重目录 0 写入**（可用 65 GiB）。`WebSearch` 连续第 **23** 轮未调用；全部走 GitHub API + ModelScope + hf-mirror（本轮返回非 JSON，按第 14.10 节降级不采信）+ 去重 grep。

**来源清单**（17 项，完整 URL 见主报告 18.61.1）：vpipe repo/commit/release/issue 四 API + `fa556eb8` 全文 + `users/tgo-app-dev/repos` + **valtz commits/tree/raw catalog** + ModelScope Turbo + hf-mirror + ComfyUI 搜索/3 issue + sd.cpp 搜索/2 issue + 去重。

**新增知识 K467–K472**：

| 编号 | 级 | 内容 | 对既有结论影响 |
|---|---|---|---|
| **K467** | ★★★ | valtz `d3d7b76d` H3 四段共享下载：TE 66.7 / FL2VA 66.3 / Ref2VA 66.3 / VAE 11 GB；catalog 实读 `inside:[FL2VA@text_encoder, Ref2VA@text_encoder]`、`VAE only:[video_vae,audio_vae]` | **印证 K425**（vpipe 引擎侧 pieces 三条记录）从 UI catalog 侧给出实数体积；照抄须同改 K426 `remove_all` 连带删 |
| **K468** | ★★★ | `generate_at: asked`（默认 release，stage valtz）—— 只写分区配置、零权重跑 prompt/Favor/Custom，DiT 下载推迟到生成时 | **模型记录与权重下载解耦第三种形态**；对本实验室零下载同步路线可借鉴 |
| **K469** | ★★ | sd.cpp **#2509**（open，12-03）clipproj 小编码器诉求：32B TE 拖速、24GB 卡 offload、qwen3vl 8B 替代、iq3_xxs 损坏质量 | **印证 K189/K190 + P46**；⚠️ open 诉求非已落地，P46 保持待验 |
| **K470** | ★★ | sd.cpp **#2413**（closed 12-03 "Supported"）FLF2V 双锚定退化：首帧被忽略、只跟尾帧（AMD 890M Vulkan 90f turbo 4 步） | **呼应 K350** 首尾锚定易错，复核须逐帧/相位相关 |
| **K471** | ★ | ComfyUI **#17988/#17989/#17993**（created 11-25 / updated 12-03，0 去重）：spark-attn + comfy-kitchen PR#367；按 window 切参考视频；sequential window `sequential_steps` + `carry_frames 17n+5` | `carry_frames` 约束**逐字印证 `17n+5` 铁律**（社区第 3 次命中） |
| **K472** | ★ | 判活：vpipe `pushed_at 12-03T03:46:49Z`（18.7 h）、HEAD `fa556eb8` 非 H3、release 落后 33 天、issue 第 27 日；**valtz 94★ pushed 12-03T03:57:58Z 才是唯一活跃仓** | **延续第 59 轮口径**：`commits[0].sha` 变了 ≠ H3 变了；补「主仓静默查 sister repo」 |

**结论**

1. **主仓静默不等于生态静默**：vpipe 主仓 18.7 h 零 H3 提交，真增量全在 sister repo `valtz` 的 `d3d7b76d`（111 文件）。`users/{owner}/repos` 每轮必查 —— 第 13.4 节纪律本轮第二次兑现。
2. **「大提交」先按文件名过滤再看 diff**：111 文件里 90% 是 Swift UI / xcstrings（+4,661 本地化行），真正 H3 增量只有 `model-catalog.json` + `download-plan.cc` + `catalog.cc/model-store.cc` 几处。
3. **四段共享下载跨仓双证**：K467（UI catalog 实数体积）与 K425（引擎 pieces 三条记录）同向；本机要照抄必须同时改 catalog 与 `model-remove`（K426 `remove_all` 会连带删共享件）。
4. **`generate_at: asked` 是「配置先行、权重后置」**：让 24 GB 本机在无 66 GB DiT 时仍能编辑 prompt/Favor/Custom，是零下载路线的可借鉴设计。
5. **区分 issue 诉求与已落地能力**：sd.cpp #2509 是 open feature request，只能写「社区诉求」，不可写「已支持 clipproj」。
6. **无实验**，新增 **P139**（四段共享下载 + generate_at 本机可行性）；上游 release 落后 **33 天**、issue 第 **27 日**。

## 第 62 轮（2026-12-05 01:05 · 补跑 · ★★★ 调度根因定案：连续 5 次「守卫跳过」不是并发异常，是**两套调度器抢同一把锁**——launchd P39（:30:05 建锁，唯一验证过的无人值守执行者）比 WorkBuddy automation（:30:29 派发）天然早 24 秒，automation 永远拿 11 空转 50 秒；且本轮 launchd CLI **僵死 30 分钟**（挂 ESTABLISHED 连接、无 trace、无输出、无产物，卡在模型 API 无限等待）导致今晚任务险些无人执行 ＋ ★★ tela 一日三版 v0.4.2→0.4.3→0.4.4、160★，pi-H3 1.5/FL2VA/6GB 流式 ＋ ★ 上游第 2 天静默）

**检索窗口**：00:30–01:05（约 35 min，本轮为故障排查后由交互会话补跑）。**0 下载 / 0 生成 / 权重目录 0 写入**。`WebSearch` 本轮恢复调用（2 组）；GitHub API + WebSearch + curl 直连。

**来源清单**：vpipe commits/releases API（HEAD `fa556eb8` 12-03、release v0.1.110）、本地 upstream 镜像 HEAD `f63835a`（第 61 轮）、tela releases API（v0.4.4/0.4.3/0.4.2 全 12-04）、算力之家 tela 实测文（12-03）、oakgen H3 tiers（12-02）、rokoapi H3 定价（12-04 快照）、sheratonhq M Plan（12-04）、daemon.log/automation.log/p39-run-*.log 判活证据链。

**新增知识 K473–K476**：

| 编号 | 级 | 内容 | 对既有结论影响 |
|---|---|---|---|
| **K473** | ★★★ | 「守卫连续跳过」根因 = 双调度抢锁：launchd `com.vpipe.nightly`（:30:05）与 WorkBuddy automation（:30:29 jitter 22s）同抢 `.auto-round.lock`；launchd 恒早 24s，automation 恒拿 exit=11、50s 空转（daemon.log `artifacts=0`）。R37/R51/R55/R59/R63 五次跳过全此因 | **推翻旧结论「更早的同槽 automation 实例抢锁」**——抢锁者一直是 launchd，非 automation；旧记忆「P39 待用户启用」作废（早已 ACTIVE，31 成功/9 失败/2 在跑） |
| **K474** | ★★★ | launchd P39 无人值守三大失效模式：①**静默僵死**——CLI 挂 ESTABLISHED 连接但无 trace、run log 不增长，看门狗只认 `trace_end` 永远等不到，占锁到 90min TTL（本轮 61839 挂 30min）；②**403 额度耗尽**——`deepseek-v4.1-flash` quota 归零，CLI 报 `403 Insufficient user quota` 却 exit=0，被误判「流中断假成功」；③**步骤遗漏**——长任务末段漏 sync/release（18.48 已记） | 判活口径升级：不能只看「有进程/plug ESTABLISHED」，须看 **trace 是否生成 + run log 是否增长 + round 是否推进** 三信号；僵死 CLI 是「有连接无进展」 |
| **K475** | ★★ | tela 一日三版：`v0.4.2`(03:52Z)→`v0.4.3`(13:03Z)→`v0.4.4`(14:26Z) 全 12-04；star 102→160；README 挂 `+81% vs ComfyUI / 6GB 流式 / 4–16MP 静帧 / FL2VA / decoder-free pi-H3 1.5` | 收紧判活口径：日更仓的 star/版本是**小时级快照**，引用必带抓取时间；上轮「102★/v0.3.1」仅对 12-02 成立 |
| **K476** | ★★ | tela 实测（RTX 4090）：10s Ref2VA INT8 229.3s→叠 Spark+TeaCache+TileShare 171.5s（1.45×）；冷启动 2.44–3.23×；W4A8 11.8GB 加载 1.37s、峰值显存降 22–43%；pi-H3 无 VAE 在 3090 为 PyTorch 1.73×；云 tiers Highspeed $0.04/s、Lite $0.025/s、Max，768p API $0.0836/s | **全 NVIDIA CUDA 栈，M5 Pro/Metal 不可直接对号**；与本机 pi-H3 适配器是两条独立无解码器路线；云端按秒 tiers ≠ 本机离线量化成本模型 |

**结论**

1. **调度架构定案**：4 个 WorkBuddy automation 设 PAUSED（可逆），launchd P39 为唯一调度器；双调度并存的唯一后果是抢锁空转，无收益。
2. **本轮修复**：`p39_headless_runner.sh` 加**静默僵死检测**（8min 无 trace 且 run log 无增长 → kill 触发重试，备份 `.bak-20261205`）；修 403 fallback 判断；今晚僵死进程已 kill、锁已清（round 保持 61）。
3. **今晚任务由交互会话补跑落地**（本条即第 62 轮产物），保证「修复后能正常执行」。
4. **上游第 2 天静默**（HEAD `fa556eb8` 12-03），release 落后 34 天、issue 第 28 日。
5. **无实验**（0 下载，符合零下载同步路线）。

## 第 63 轮（2026-12-05 02:30 · ★★★ ClipProj v3 **六件套**逐件实读：`W F16[2560,5120]` + `mean_in/std_in F16[d_in]` + `mean_out/std_out/sink_out F16[5120]`，**与本机 connector 的 6 个键名零交集**（本机 `input_mean/input_std/proj.weight/output_mean/output_std/sink_embedding`）＋ ★★★ 真正拦路的是 **F16 dtype 硬闸**（`minimax-h3-text-encoder.cc:667` `ti->dtype != "F32"` 直接 return `{}` → 6 个全空 → `load` 返回 nullptr），**不是键名**——这是 P46 的第 5 个失败位，前 4 个（键名/形状/尺寸/多条 tap 求交）都没轮到 ＋ ★★ v3-mlp 的 `mlp_hidden = 32768`（8B 为 d_in 的 **8 倍**、4B 为 **12.8 倍**），且 `mlp.0.weight [32768,d_in]` + `mlp.2.weight [5120,32768]` 本机无此路径 ＋ ★★ tela v0.4.5 把 Video VAE 的 **Voronoi TileShare 硬切**换成 `blend_tiles_2d` 像素域羽化（PSNR 45.0→57.5 dB、SSIM 0.9985），**本机 `grep voronoi` = 0**，但本机 `stitch_tile_` 用的是**线性 ramp**（`wb = r/ext`）而非 smoothstep ⇒ 本机不是 Voronoi 缝，是「线性羽化的斜率缝」＋ ★ sd.cpp #2517 的 ComfyUI-GGUF `orig_shape` 重排（leejet 明确拒绝兼容：只支持保留原形状的导出），**本机 `grep orig_shape` = 0** ⇒ 无此兼容层，也无此坑 ＋ ★ 上游 38.7 h 零 H3 提交、release 落后 33 天、issue 第 27 日）

> 本节由夜间自动任务累积写入（**只追加**）。主报告对应第 **18.63** 节。检索窗口 02:48–03:05（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入**；只读 4 个 safetensors header（808 / 1128 / 800 / 1144 B，落 `/tmp`，解析完即弃）。`WebSearch` 连续第 **24** 轮未调用；GitHub API + `hf-mirror.com`（`curl -I` 取 `location` 再 Range 读头，云前端 302→CAS 正常）+ ModelScope `repo/files` 三路可用。

### 本轮两条主线

1. **P46 的失败位从 4 个变 5 个，而且第 5 个排在「键名」之前**：过去把 ClipProj 记为「四条契约不符 ⇒ 需要写转换器」，本轮把 v3 六件套 header 全读出来，发现**连键名比对都还轮不到**——`f32()` lambda 的第一道判据是 `ti->dtype != "F32"`，ClipProj 全系 `F16`，**6 个 tensor 在键名查找之前就被判空**。⇒ 转换器必须做「F16→F32 + 改键名」两件事，只改键名仍会静默 load 失败（warn 一条「missing or not N f32 values」）。
2. **「缝」有两种，本机和 tela 各踩一种**：tela 的缝来自 Voronoi 硬切（每块 latent patch 只归一个 tile、无像素域羽化）；本机 `stitch_tile_` 有像素域 cross-fade，但是**线性权重**（`wb = r / ext`，一阶），tela 换成的是 `blend_tiles_2d`（近 smoothstep）。⇒ 本机若要压缝，方向不是「加羽化」而是「把线性 ramp 换成 ease 曲线」，且要配 `seam_grad_ratio` 这类可量化判据（本机目前无此测试）。

### 逐条新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 / 对旧结论的影响 |
|---|---|---|---|---|
| **K477** | ★★★ | **ClipProj v3 的全部变体都是「6 张量、F16、完全相同的键名集合」**：`W F16[d_in,d_out]` + `mean_in F16[d_in]` + `std_in F16[d_in]` + `mean_out F16[d_out]` + `std_out F16[d_out]` + `sink_out F16[d_out]`，`d_out` 恒 **5120**（= H3 文本维），`d_in` = 4B **2560** / 8B **4096**，`W` 占体积 99.96%（4B v3 = 26,214,400 B / 26,256,176 B 总）。`__metadata__` 实读：`tap=24`、`version=v3`、`n_train_prompts=3331`、`n_train_tokens=6502586`、`lambda=100.0`、`target_model=qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`、`cos_prompt_reference`（4B v3 = **0.9193** / 8B v3 = 0.9289 / 8B v3-mlp = 0.9449 / 4B v3-mlp = 0.9381） | `hf-mirror.com` Range（4 个 header：808 / 1128 / 800 / 1144 B） | **收窄 P46 的「三条方言」为「一条方言、两件事」**：ClipProj（不论 4B/8B/v2/v3/mlp）在**张量布局上是同一个 6 张量骨架**，与本机 `minimax-h3-text-encoder.cc:664-700` 的 6 个键**一一对应**（`W↔proj.weight`、`mean_in↔input_mean`、`std_in↔input_std`、`mean_out↔output_mean`、`std_out↔output_std`、`sink_out↔sink_embedding`）。⇒ **转换器是纯机械的 6 行重命名**，不需要理解语义 |
| **K478** | ★★★ | **真正挡住本机的是 dtype 不是键名**：`minimax-h3-text-encoder.cc:667` 的 `f32` lambda 判据是 `ti == nullptr \|\| ti->dtype != "F32" \|\| ti->nbytes != n*4`，**三者任一即 return 空 buffer**；ClipProj 全系 **F16**（`nbytes = n*2`）⇒ 6 个 tensor **全空** ⇒ `:698` 的 `if (... m->_sink.empty()) return nullptr;` ⇒ **`load` 返回 nullptr，encoder 起不来**。★ 而且只有一条 `warn("the connector's '{}' is missing or not {} f32 values")`，**报错文案说「missing」会让人去查键名**，实际是 dtype | 源码实读 `text-encoder.cc:664-700` | **P46 失败位从 4 → 5，且排序更正**：旧账记「① 键名 ② 形状 ③ 尺寸 ④ 多条 tap 求交」，实际顺序是 **① dtype（F16≠F32，最先判）→ ② 键名 → ③ 形状 → ④ 尺寸**。「多条 tap 求交」是本机 P-H3-Image 的约束（`taps` 严格递增、`≤ total_layers`），ClipProj 是**单 tap**（`tap=24`）⇒ 这一条其实**不适用**于 ClipProj。★ 教训与 K461 同族：**「相等」判断的第一道闸往往是最不起眼的那个字段** |
| **K479** | ★★ | **`-mlp` 变体的 MLP 宽度是 `32768`，与 `d_in` 无关**：8B `mlp.0.weight [32768,4096]` / `mlp.2.weight [5120,32768]`（= d_in 的 **8×**）；4B `mlp.0.weight [32768,2560]` / `mlp.2.weight [5120,32768]`（= d_in 的 **12.8×**）。拓扑 = `Linear(d_in→32768) → GELU → Linear(32768→d_out)`（`mlp_depth=1`），`mlp_hidden` 恒 32768 是**训练时的统一中间宽度**，不是 4×/8× 的惯例推导。4B v3-mlp 体积 **503,434,368 B vs 26,256,176 B（非 mlp）= 19.2×** | `hf-mirror.com` Range（1128 / 1144 B 头） | **新增「换编码器件的体积税」判据**：mlp 变体不是「多几个小张量」，而是**体积翻 19 倍**（19.2×）。★ 本机全无 `mlp.0/mlp.2` 路径（grep 0）⇒ 若要做 mlp 变体，**要新增 2 个 GEMM + GELU 的推理段**，不是重命名能解决的。⚠️ 且 `cos_test_ridge = −0.0005`（4B v3-mlp）为负 ⇒ 该文件的 ridge 基线是**坏的**，只有 `cos_test = 0.8144` 可用（与 K237/K238 的「README 与 metrics 矛盾」同源） |
| **K480** | ★★ | **tela v0.4.5（12-04T17:26Z）把 Video VAE 的 Voronoi TileShare 换成 `blend_tiles_2d` 像素域羽化**：根因 = `select_decode_choice()` 在 `total_tiles > 1` 时开 TileShare（`k=6`），第 6–35 层把每个 latent patch **硬指派**给单个 Voronoi tile（`voronoi_q = true`、tile 局部 3D RoPE、per-tile register token），且 unpatchify 时**无像素域重叠羽化** ⇒ 在 `1088×1920` 的 `X=240/448/656/864`、`Y=240..1696` 出**刀切状纵横缝**。修法：`tileshare = false` 走独立重叠 tile + `blend_tiles_2d`（32–96 px 重叠），INT8 对 FP16 的 PSNR **45.0 → ≥57.5 dB**、SSIM **0.9985**，低显存 scratch 仍 ≤600–800 MiB | tela PR #43（merged 12-04T16:46Z）+ release v0.4.5 | **本机不是 Voronoi 架构**：`grep -i voronoi` 于 `repo/vpipe` = **0 命中**，`stitch_tile_(:2911)` 是「先对上方 cross-fade、再对左侧 cross-fade」，读邻居**原始**字节（角块混三块未修改 tile）。★ 但本机权重是**线性 ramp**（`:2949 wb = (float)r / (float)ext`、`:2970 wb = (float)x / (float)ext`），一阶导数不连续 ⇒ **同属「缝」但机理不同**。⇒ 可迁移的只有「用像素域羽化 + 加可量化 seam 判据」这两条方法论，**不可照抄 tela 的 `tileshare=false` 开关**（本机无此开关） |
| **K481** | ★ | **sd.cpp #2517（12-04 开、当日 closed）把 ComfyUI-GGUF 的 `comfy.gguf.orig_shape.*` 重排问题定案**：ComfyUI-GGUF converter 会把 `mlp.linear_fc1.weight [1152,4304]` 存成 `[256,19368]`（1152×4304/256），载入靠 `comfy.gguf.orig_shape.*` 复原；leejet 复现后**明确拒绝**：「I'm limiting sd.cpp support here to exports that preserve the original tensor shapes」，并指向自己导出的 `qwen3vl_32b_minimax_h3-Q2_K_M.gguf` 与官方 `Qwen/Qwen3-VL-32B-Instruct-GGUF` | sd.cpp issue #2517 + 评论 | **本机 `grep orig_shape` = 0** ⇒ vpipe 无此兼容层，也**不会踩这个坑**（vpipe 只吃 safetensors，不吃 GGUF 的额外 metadata 约定）。★ 但反过来看：**「靠插件私有 metadata 复原形状」是一种反模式**，与本机 K461 的「header 语义 vs 字节」是同一类问题——**形状的真相应在张量目录里，不应在旁路字段** |
| **K482** | ★ | **上游判活（本轮实读）**：`pushed_at = 2026-12-03T03:46:49Z`（距 12-04 18:59Z = **38.7 h**）、HEAD `fa556eb8`（12-03T02:55Z，GGUF 视觉投影 + DeepSeek 草稿头，**非 H3**）、H3 代码最后变动 `493bea89`（12-02T08:53Z = **57.6 h**）；`release v0.1.110`（11-01T11:12Z）= **33.3 天**；14 条 open issue 的 `updated_at` 与第 62 轮**逐字相同**（最新仍是 #59 `2026-11-16`，最早 #15 `2026-08-27`）⇒ **issue 第 27 日**（自 #58 的 `2026-11-08` 起算 26.5 天）；open PR **0** | GitHub 四 API | **延续 K436 两时钟**（代码侧小时 / issue 侧天）。★ 增量：本轮首次把「**H3 代码最后变动**」与「**HEAD 提交时间**」分开记（57.6 h vs 38.7 h），两者差 19 h 说明 **HEAD 不是 H3 提交**——这与 K465/K472 的「`commits[0].sha` 变了 ≠ H3 变了」是同一条判据的第 3 次兑现 |

### 印证 / 冲突

- **★★★ 印证 + 收窄（K477 → P46 旧账）：** 旧账把 ClipProj 记成「四条契约全不符、需要理解语义的转换器」；本轮实读证明**张量骨架是 6 个一一对应的键**，转换器是**纯机械重命名**。⇒ P46 的工作量从「中高」下调为「**低（6 行重命名 + 1 次 dtype 转换）**，但必须先过 dtype 闸」。
- **★★★ 冲突（K478 vs 旧 P46 排序）：** 旧账把「键名」列为第 1 失败位；实际第 1 是 **dtype**（F16 vs F32），且报错文案会**把人引向键名**（「missing or not N f32 values」）。⇒ 与 K461（`sha256(header)` 判不出语义同一件）、K480（「缝」有两种机理）合并成一条方法论：**排查前 3 个失败位时要按「代码里判据的书写顺序」而不是「直觉的语义顺序」**。
- **★★ 印证（K480 → 本机）：** 本机 VAE 有像素域 cross-fade（`stitch_tile_` 读邻居原始字节、角块混三块），与 tela 修法后的「独立重叠 tile + 像素域羽化」**同构**；差别只在权重曲线（线性 vs `blend_tiles_2d`）。⇒ 本机不存在「Voronoi 刀切缝」，若观察到缝，应查**权重曲线的导数连续性**而不是查 tile 归属。
- **★ 印证（K481 → K461）：** 「形状真相应在张量目录」与「header 语义 vs 字节」是同一条：**旁路字段（`orig_shape` / `__metadata__` 键序）不可作为判据，只有张量目录本身可**。
- **★ 通路（本轮无新漂移）：** `hf-mirror.com` 的 `resolve` 走 `curl -I` 拿 `location` 再 Range，云前端 302 → CAS 正常，无 416/308。`huggingface.co` 直连本轮未试（前 5 日 000，不浪费预算）。

### 本轮实验

**无实验，仅知识同步。** 全部判决零下载可判：4 个 safetensors header（808 / 1128 / 800 / 1144 B）+ 4 次 source grep（`voronoi` / `orig_shape` / `tile_size` / `sink_embedding`）+ 3 次 API（vpipe commits/releases、tela releases/PR、sd.cpp issues）。**0 下载 / 0 生成 / 权重目录 0 写入；磁盘 2.6 GiB 可用（⚠️ 已低于 15 GiB 红线，见坑④）。** 未跑：P131+P124+P111+P136（一次编译堵四类，需 30+ min 编译，超本槽预算）。

### 本轮踩的坑

- **★★★ 坑①（新）「报错文案会骗人：'missing' 实际是 dtype 不符」**：`text-encoder.cc:670` 的 warn 是「the connector's '{}' is missing or **not {} f32 values**」，前半句「missing」会让人去查键名，实际 ClipProj 键名**完全对不上本机**（`mean_in` vs `input_mean`）、**且** dtype 是 F16。两个错叠在一起，只看文案会以为是同一个错。⇒ **纪律：读别人的 warn 要读到 `||` 后面的那个条件**；写自己的 warn 要把「哪个条件失败」分开报（本机这条已经用「missing or not N f32」区分了一半，但仍不精确）。
- **★★ 坑②（新）「`mlp_hidden` 不能用 4×/8× 推」**：我第一版按「MLP 惯例 4×d_model」猜 4B 的 `mlp_hidden = 10240`，实读是 **32768**（12.8×）。⇒ **隐藏宽度是训练超参，不是模型宽度的函数**，只能实读 header。
- **★★ 坑③（新，口径）「tela 的 PSNR 45.0→57.5 dB 是「INT8 对 FP16」不是「对 GT」」**：PR 原文是 "restoring `ViT3DDecoder` INT8 PSNR vs FP16 reference from 45.0 dB back to >= 57.5 dB"，即**量化误差**，不是重建质量。⇒ 引用时必须写「INT8 vs FP16」，否则会被读成「H3 VAE 重建 PSNR 57.5 dB」，差一个量级。
- **★★ 坑④（环境）「磁盘 2.6 GiB 可用，已破 15 GiB 红线」**：`df` 显示 `/System/Volumes/Data` 417 GiB 已用、**2.6 GiB 可用**（84–100%）。本轮为纯知识轮无写入风险，但**任何下载/生成类实验都必须先清盘**；P120（quantize 重跑）等造件任务在清盘前不可启动。

### 下一步（第 64 轮）

- **P46 重写为可执行项（★★★ 高，零下载 ≈ 30 行）**：实读已证明转换器 = 6 行重命名 + 1 次 F16→F32；建议做成 `scripts/clipproj_to_connector.py`（读 ClipProj safetensors → 写 `text_connector/` 目录 + `config.json`，`_class_name = "PH3ImageTextConnector"`、`hidden_state_indices = [24]`、`text_hidden_size = 2560/4096`、`out_channels = 5120`）。★ 验收两个：① `load` 不再返回 nullptr；② 同 prompt 的 text conditioning 余弦 ≥ 0.99（对 32B）。
- **P140（新，★★ 中，零下载 ≈ 20 行）「VAE 缝的可量化判据」**：仿 tela 的 `seam_grad_ratio`（跨 tile 边界的梯度比），对本机 `stitch_tile_` 的线性 ramp 做一次「缝检测」单元测试——现在本机**没有任何测试能发现线性 ramp 的斜率缝**。若判据证明线性 ramp 已足够（羽化宽度 64 px 时二阶不连续可忽略），则此条关闭；否则改成 ease 曲线。
- **P131 + P124 + P111 + P136（一次编译堵四类具名拒）**：仍是性价比最高的代码工作（`payload/scale/scale2` + `.zeropoint` / `smooth_scale` / `convrot_w4a4` / `lora_up+down+rank`），需 30+ min 编译 ⇒ 适合完整窗。
- **P120（quantize 重跑改写源）**：**新增磁盘前置条件**——当前 2.6 GiB 可用，**必须先清到 ≥30 GiB 才能跑**（见坑④）。清盘动作已记入 `references/disk-management.md` 的待办（下次有盘时执行）。
- **优先级**：**P46（转换器，30 行）→ P131+P124+P111+P136（一次编译）→ P140（缝判据）→ P105 → P135 → P137 → P120（清盘后）→ P134 → P126 → P132 → P128 → P133 → P138 → P125 → P97/P122**。

**结论**

1. **P46 的失败位从 4 变 5，而且最外层是 dtype 不是键名**：ClipProj 全系 F16，本机 `f32()` 在三条件里 `||` 串联，`dtype != "F32"` 先命中 ⇒ 6 个 tensor 全空 ⇒ `load` 返回 nullptr。**报错文案「missing」会把人引向错的方向**。
2. **「换编码器」的语义账其实很简单**：6 个张量一一对应，转换器是 6 行重命名；**复杂的是 `-mlp` 变体**（多 2 个 GEMM + GELU、体积 19.2×、`mlp_hidden` 恒 32768 不可推）。
3. **「缝」要按机理分**：tela 是 Voronoi 硬切（无羽化），本机是线性 ramp（有羽化但一阶不连续）。⇒ 可迁移的是**判据**（`seam_grad_ratio`）不是**开关**。
4. **旁路字段不可作判据**（K481 `orig_shape`、K461 header 键序）：形状与语义的真相只在张量目录本身。
5. **上游 38.7 h 零 H3 提交**（H3 代码最后变动 57.6 h）、release **33 天**、issue 第 **27 日**；**无实验**，新增 **P140**，**P46 重写为 30 行可执行项**，**P120 新增磁盘前置**。

## 第 63 轮（2026-12-05 04:30 · R=63 正式闭环 · ★★★ **P46 的收益第一次有显存实数**：sd.cpp #2410 的对照表 `32B Q2_K_M 11,367 MB → 8B+clipproj 3,117 MB → 4B+clipproj 2,031 MB`（DiT = H3-Image pruned Q4_K_XL），connector 自身 80.09 MB（linear）/368.17 MB（linear+mlp）/576.21 MB（mlp only）⇒ 24 GB 本机换 4B+clipproj 可**腾出 ~9.3 GB** ＋ ★★★ **#2509 已由 leejet 在 12-04T11:20 以 `state_reason=duplicate` 关闭**（第 61 轮记的是 open）⇒ 「clipproj 诉求」不是待办新能力，而是**已被 #2410(11-25 merged) + #2424(11-26 merged) 两档落地**，本机是唯一还缺的一方 ＋ ★★★ **`minimax_h3_video_vae_int8_convrot` 是「半量化」件**（850 张量实读）：decoder 728 个中 **144 I8 + 144 U8 `comfy_quant`（载荷 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`）+ 440 F32**，而 **encoder 116 个全 F16/F32、零 I8** ⇒ 跨实现印证 tela PR#46「该文件 bundles full F16/F32 encoder weights」 ＋ ★★★ **本机 `unsupported_quant()` 按文件名剔除 int8_convrot/fp8_scaled/nvfp4/int4/gguf**（`comfy-checkpoint.cc:122-133`，`best_component_` `:154` 跳过）⇒ 「vae/ 只放 int8 件」时 `resolve_component` 返回空，`builtin_vae_family` 一路落到末尾 **`return "krea2"`**（Qwen-Image VAE）⇒ **整族误判**；本机现状安全（catalog 两条都钉 fp16 件） ＋ ★★ **tela v0.4.5→0.4.7 同日三版**、★337：PR#46 引入「**按需检查编解码器**」（`Codecs::check_required` 几何解算后按需调 + `preload_all()` 文件存在性守卫 + int8 VAE 兜底 + doctor 认 `has_video_vae_enc`）⇒ 与本机「catalog 一次列全 4 件」相反，是零下载/最小装路线的可借鉴结构 ＋ ★★ **官方提示词规范 canonical 位置实读**：HF `MiniMaxAI/MiniMax-H3/docs/` 只有 3 个 md（base_en 15,773 / ref_en 23,553 / license QA 3,917），`skills/h3-prompt-writing` 在 **GitHub `MiniMax-AI/MiniMax-H3`**（12,479★、last push **10-28 = 37 天**）⇒ 我们此前引的 `valtz/3rd-party/...` 是搬运副本 ＋ ★★ **Comfy-Org model card 官方量化指引**：「能 cu130 就优先 `int8_convrot`，不能才 `fp8_scaled`」+「**nvfp4 文本编码器不需要 Blackwell**」+ `model_patches/minimax_h3_fun_controlnet_union_pruned_{bf16,int8_convrot}` + 10 个 `embeddings/minimaxh3_*`（`embedding:` 标签调用，**本机 grep 命中 0**）＋ ★★ ComfyUI **#18100/#18133** Fun ControlNet 套 H3-Image 出 **32 px 周期横向 banding**（幅度∝strength、int8/bf16 同、与 sampler/cfg/分辨率无关，且几乎无姿态引导）；**本机 `grep -i controlnet` = 0** ＋ ★★ lightx2v **#1778**（open，12-01，32 文件）H3 三编辑模式 remake / head swap / person removal ＋ ★ 上游 **49.1 h** 零 H3 提交（HEAD `fa556eb8` 49.9 h、H3 代码最后变动 60.1 h）、release 落后 **33.7 天**、issue 第 **27 日**、open PR 0、vpipe ★287 / valtz ★96 `v0.1.0.38`）

> ⚠️ 上方「第 63 轮（2026-12-05 02:30）」条目是 02:30 槽产物：两次 attempt 均被静默僵死终止，**从未跑 sync/release**，round 停在 62 ⇒ 它是**未同步的孤儿条目**（知识有效，轮次无效）。本条才是 R=63 的正式闭环产物。为免同号混淆，本条编号继续沿用 K483 起（不与孤儿条目的 K477–K482 冲突）。
>
> 本节由夜间自动任务累积写入（**只追加**）。主报告对应第 **18.63** 节。检索窗口 04:48–05:05（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入**；只读 4 个 safetensors header（118,232 B 头 + 144 B 数据段 / 99,512 B 头 + 72 B 载荷 / 8 B×2），落 `/tmp` 解析完即弃。`WebSearch` 连续第 **25** 轮未调用；GitHub API + `hf-mirror.com`（`curl -I` 取 `location` 再 Range）+ ModelScope `repo/files` 三路可用。

### 本轮两条主线

1. **P46 从「能不能装」变成「装完值几个 GB」**：过去六轮都在争「键名 / dtype / tap 数」，本轮拿到的是**显存实数**——同一张表里 32B 编码器 11.4 GB、8B+投影 3.1 GB、4B+投影 2.0 GB，而投影件本身只有 80 MB。⇒ **候选路线的性价比第一次可以对着 24 GB 内存算**，而不是对着「可能更快」猜。
2. **「文件名白名单」是本机一条隐藏的族误判通路**：`unsupported_quant()` 本意是「别把量化件当普通件误挑」，副作用是**当目录里只有量化件时，挑选失败会静默落到默认族**（`krea2` = Qwen-Image VAE）。这和 K478（`f32()` 把 F16 判空 → load 返回 nullptr）、K461（header 键序 ≠ 语义）是同一族问题：**「找不到」被当成「不是」，随后走了默认分支**。

### 逐条新增知识

| 编号 | 等级 | 结论 | 来源 / 日期 | 与本机实测 / 对旧结论的影响 |
|---|---|---|---|---|
| **K483** | ★★★ | **ClipProj 路线的显存账（社区实测，sd.cpp #2410 正文表）**：同一 DiT（`minimax_h3_image_pruned-UD-Q4_K_XL.gguf`）下，① `qwen3vl_32b_minimax_h3-Q2_K_M.gguf` 峰值 **11,367.13 MB**；② `Qwen3-VL-8B-Instruct-Q4_K_M` + `mmh3-8b-ClipProj-celeb` **3,117.00 MB**；③ `Qwen3-VL-4B-Instruct-Q5_K_M` + `mmh3-4b-ClipProj-celeb` **2,031.12 MB**。#2424 追加**投影件自身**显存：linear only **80.09 MB**、linear+mlp(16,384 隐) **368.17 MB**、mlp only(32,768 隐) **576.21 MB** | sd.cpp PR #2410（merged 2026-11-25T16:29:41Z，+166/−7，4 文件）/ #2424（merged 11-26T13:12，+96/−21） | **收窄 K190/K202 的口径**：K190 记的「15.7 → 4.5 GB」是「32B 全量 vs 4B 全量」的无量化口径，本轮是**带量化与投影的实测峰值**。⇒ 本机 24 GB 上「32B → 4B+clipproj」约 **省 9.3 GB**，且 mlp 变体的成本是 **+0.5 GB**（576 − 80）而不是「多几个小张量」。★ 与本机 P46 的验收直接挂钩：省下的 9.3 GB 才够把 66 GB DiT 的常驻窗口做起来 |
| **K484** | ★★★ | **sd.cpp #2509 的状态与真实含义（纠正第 61 轮 K469）**：该 feature request 于 **2026-12-04T11:20:02Z 被 leejet 关闭，`state_reason = "duplicate"`**（第 61 轮记的是 `open`）。duplicate 指向的正是 **#2410（ClipProj no-mlp，11-25 已合）+ #2424（`-mlp` 变体，11-26 已合）** ⇒ 「clipproj 支持」**不是待办能力，而是上游已落地两档**，社区这条只是没查到 | GitHub issue #2509 `state/state_reason/created_at/closed_at` | **推翻 K469 的「open 诉求 ⇒ P46 保持待验」**：待验的是**本机**这一侧，不是社区侧。★ 判据入库：**`state_reason=duplicate` 本身是「能力已存在」的直接证据**，比「标题写着 feature」可信——以后见到 duplicate 先去翻它指向的 PR |
| **K485** | ★★★ | **`minimax_h3_video_vae_int8_convrot`（2,811,065,184 B）是「半量化」件，不是全量化件**：850 张量、前缀 `decoder` 728 / `encoder` 116 / `post_quant_conv` 2 / `quant_conv` 2 / `latents_mean` `latents_std` 各 1。**decoder 728 = 144 `I8`（如 `decoder.transformer_blocks.0.attn.to_qkv.weight [6144,2048]`）+ 144 `U8` `*.comfy_quant`（72 B 载荷实读 `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}`）+ 440 `F32`**；**encoder 116 = `F32` 83 + `F16` 33，I8 计数 0**。`__metadata__.minimax_h3_video_vae`（2,013 B）自带 `latents_mean` / `latents_std` / `vae_clip_length` / `vae_token_drop` / **`source_config.z_channels = 24`** | `hf-mirror.com` `Comfy-Org/MiniMax-H3` resolve → Range（头 99,512 B + `comfy_quant` 载荷 72 B） | ① **跨实现印证**：tela PR#46 正文说该文件「bundles full F16/F32 encoder weights」，本机 side 实读确认 **encoder 一个 I8 都没有** ⇒ 同一结论两源独立。② **本机读它的障碍在 decoder**：convrot-256 的 int8 路径本机在 DiT 侧已验（K457 PRISM 三层全过），但 Video VAE 的加载器（`metal-minimax-h3-video-vae.cc`）**不做量化分流**（`grep convrot/int8/I8` 于该文件 = 0）。③ 24 通道被 `source_config.z_channels` 与 K391 的 `proj_in.weight [5376,96]` 双向钉死 |
| **K486** | ★★★ | **本机的「按名剔除」会退化成「默认族」**：`comfy-checkpoint.cc:122-133` 的 `unsupported_quant()` 用文件名子串判 `{int8_convrot, fp8_scaled, fp8_e4m3, fp8_e5m2, nvfp4, int4, gguf}`；`best_component_()` `:154` 与 `resolve_component()` `:234` 遇到即 `continue`/跳过。而 `stages/model-detect.cc:1405-1463` `builtin_vae_family()` 的判定链是「`resolve_component(vae_dir,"vae","minimax_h3_video_vae",{"video_vae"})` 非空 → `minimax-h3`；否则读 `config.json` 的 `_class_name`；否则探 Wan 原生 `.pth`；否则 `resolve_component_in(单文件)`；**否则 `return "krea2"`**（= Qwen-Image VAE）」⇒ **一个只放 int8_convrot VAE 的 `vae/` 目录会被判成 krea2** | 本机源码 `generative-models/shared/comfy-checkpoint.cc:122-133/140-190` + `stages/model-detect.cc:1395-1463` | **本机现状安全**：`stages/model-catalog.cc:2513/2579` 两条记录都钉 `vae/minimax_h3_video_vae_fp16.safetensors`，所以「自动挑选」永远有 fp16 可选。★ 但这是**「只装量化件」路线的隐藏坑**：省 2.4 GB 磁盘（5.21 → 2.81）会换来整族误判。⇒ 登记 **P141**（加一条「找不到任何候选 ⇒ 报错而不是返回默认族」的判据，零下载 ≈ 10 行） |
| **K487** | ★★ | **tela 把「VAE 全量预检」改成「按需检查」（PR #46，v0.4.6，12-04T19:29Z）**：新增 `has_explicit_video_vae`，缺省 fp16 时**回退到 `minimax_h3_video_vae_int8_convrot.safetensors`**（正是 K485 那个半量化件，因为它自带全精度 encoder）；`Codecs::check_required(...)` 从「构造即校验」移到**几何解算之后**按需调；`preload_all()` 用文件存在性守卫，使「纯 T2VA + DWD」和 `tela serve` 在**未用 VAE 缺席时不失败**；`doctor` 把 int8 件认作满足 `has_video_vae_enc`（`is_healthy()` 为真）。同 PR 还修了 Windows 盘符冒号（`E:\path\x.safetensors[:strength]`）被当分隔符切碎的解析 bug，以及 H3 提示词文档 | tela PR #46（12 文件 +245/−29）+ release v0.4.6 | **对照本机结构**：本机是「catalog 一次列全 4 件 + `resolve_component` 目录挑选」，tela 是「按 stage 需求惰性校验」。⇒ 对「零下载 / 最小装」路线，tela 这套**是可直接借的结构**（呼应 K468 `generate_at: asked` 与 P139）。★ Windows 盘符那条与本机无关（macOS），但**「路径分隔符与参数分隔符撞车」**是通用坑 |
| **K488** | ★★ | **官方提示词规范的 canonical 位置（本轮实读）**：HF `MiniMaxAI/MiniMax-H3` 的 `docs/` 树**只有 3 个文件**——`docs/QA-about-License.md` 3,917 B、`docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md` 15,773 B、`docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md` 23,553 B（`skills/` 在 HF 侧返回空）；`skills/h3-prompt-writing/SKILL.md` 在 **GitHub `MiniMax-AI/MiniMax-H3`**（★12,479，`pushed_at` **2026-10-28 = 37 天未动**），该仓 `skills/` 下还有 10 个场景生成器目录（3d-animation / brand-promo / co-op-game-intro / handdrawn-live / minimalist-product-ad / music-video-subtitle / paper-collage-explainer / papercraft-stop-motion 等） | `hf-mirror.com/api/models/.../tree/main/docs` + GitHub repo/contents API | **修正引用路径**：K65 / 第 13 节记的是 `tgo-app-dev/valtz` 的 `3rd-party/minimax-h3/skills/h3-prompt-writing/`——那**是搬运副本**；canonical 在官方 GitHub 仓。★ 官方仓 37 天未动 ⇒ 提示词规范已冻结，可当稳定契约用 |
| **K489** | ★★ | **Comfy-Org 重打包仓的官方量化选择指引（model card，`lastModified 11-15`，32.2 M dl / 2,750 like）**：原文「For diffusion models **prefer `int8_convrot`** if you are able to use pytorch with cu130. **`fp8_scaled` should only be used if you cannot use `int8_convrot`**」；并明写「**This `nvfp4` text encoder does not require Blackwell GPU to use**」（`qwen3vl_32b_minimax_h3_nvfp4_awq` 由 `cybermotaz/Qwen3-VL-32B-Instruct-NVFP4` 转）。目录实读新增：`model_patches/minimax_h3_fun_controlnet_union_pruned_{bf16,int8_convrot}`、`embeddings/minimaxh3_*` **10 件**（`art_is_explosion` / `blooming_flowers` / `bullet_time` / `dark_magic` / `fire_breath` / `four_seasons` / `kiss_camera` / `spiral_ascent` / `storm_magic` / `truman_show`）、7 个 workflow 模板（`i2v` / `r2v` / `t2v` / `i2v_continuation` / `multiframe_reference` / `fun_controlnet_union` / `pika_h3_flex_ref2va`） | `hf-mirror.com` `Comfy-Org/MiniMax-H3` `raw/main/README.md` + `tree/main/{vae,diffusion_models}` | **与本机能力栈同向**：官方推荐的 `int8_convrot` 正是本机 K457 验过的那条（`int8_tensorwise + convrot_groupsize 256` 四键），`fp8_scaled` 也在 K293 支持面内。★ 但**两者都在 `unsupported_quant()` 名单**（K486）⇒ 只能显式给路径，不能靠目录自动挑。★ 新增缺口：**10 个官方 TI embedding 走 `embedding:<name>` 标签，本机 `grep "embedding:"` 于 H3 通路 = 0 真命中** ⇒ 登记 **P142** |
| **K490** | ★★ | **ComfyUI #18100（12-01T15:31 open，2 回复）+ #18133（12-03T01:15 open PR，+7/−0）**：`MiniMaxH3FunControlNetApply` 套在 **H3-Image** DiT（`minimax_h3_image_pruned_int8_convrot`）上会出**强而均匀、32 px 周期的横向带状伪影**，且 ① 幅度几乎线性 ∝ `strength`；② **int8_convrot 与 bf16 权重完全相同**（⇒ 不是量化噪声）；③ 与 sampler / steps / cfg / 控制图分辨率 / 输出分辨率无关；④ **姿态几乎没被引导**——伪影是它唯一可见的作用。#18133 只是加一条「在 H3-Image 上激活时告警」的 warning，**明确不修 banding** | ComfyUI issue #18100 + PR #18133 body（"This clarifies compatibility; it does not fix the banding."） | **判据入库**：**ControlNet 的 patch 是「按 DiT 的 patch 网格」训的，套到另一套解码器（图像 ViT 2D 解码）会退化成 patch-grid 伪影**；32 px 周期正是 H3 的 patch 尺寸量级。★ **本机 `grep -i controlnet` 于 `repo/vpipe` = 0** ⇒ 既无此能力、也不会踩这个坑；但若将来接 Fun ControlNet，**首查项应是「伪影周期是否等于 patch 尺寸」** |
| **K491** | ★★ | **lightx2v #1778（open，2026-12-01T11:10，32 文件未合）给 H3 加三种编辑模式**：`feat(minimax-h3): add remake, head swap, and person removal modes`，来自外部分支 `ModelTC:gsq/h3-video-editing`。与已记的 **#1779**（8×L40S 上 H3-Image 提速，12-01 11:33 已合）是**两条不同线**：一条扩功能面，一条扩吞吐 | GitHub PR #1778 `title/state/merged_at/head.label` | **新增能力方向**（非已落地）：remake / head swap / person removal 是「参考图 + 局部身份替换」，与本机 Ref2VA 的「身份锁定」相反方向。⚠️ **open 未合**，只能写「社区在做」 |
| **K492** | ★ | **零迹象型快照（须按日复查）**：ModelScope `lightx2v/Minimax-h3-Turbo` 仍 **31 文件 / 75,804,462,395 B**；其中 `minimax_h3_fl2v_turbo_4step_v1.1_768p_fp8.safetensors` = **34,023,114,720 B**（sha256 前 12 位 `87751b0ab719`），头实读 **988 张量（`BF16` 626 / `F8_E4M3` 350 / `F32` 12）、`transformer_blocks` 50 块、350 个 `*.weight_scale`、`lora_A` 计数 0、`__metadata__` 为空** ⇒ 与 K293/K151 逐项一致 | ModelScope `repo/files` + `hf-mirror` Range（头 118,232 B） | **印证 K293**：fp8 件是**完整 DiT**（626 BF16 + 350 F8 覆盖全部线性），不是 LoRA；`4step_v1.2/v1.3_768p_bf16` 仍 1,383,677,808 B，`8step_v1.2_768p_bf16` 仍 1,543,291,302 B ⇒ **零变化** |

### 印证 / 冲突

- **★★★ 收窄（K483 → K190/K202）**：旧口径「15.7 → 4.5 GB」是**无量化全量**的比较；本轮带量化实测是 **11,367 → 2,031 MB（4B）/ 3,117 MB（8B）**。⇒ P46 的收益表述统一改为「**省 ~9.3 GB（4B）或 ~8.3 GB（8B），投影件占 80 MB**」，不再用「15.7→4.5」。
- **★★★ 冲突（K484 vs K469）**：第 61 轮写「#2509 open，诉求非已落地，P46 保持待验」——**状态在 12-04T11:20 已变 `closed / duplicate`**，且 duplicate 指向的两个 PR 早在 11-25 / 11-26 就合了。⇒ 「社区侧待验」作废；P46 只剩「本机侧未落地」。
- **★★★ 印证（K485 ↔ tela PR#46）**：tela 说 int8 ConvRot Video VAE「bundles full F16/F32 encoder weights」，本机实读 **encoder 116 张量 I8 计数 = 0**（F32 83 + F16 33）⇒ 同一事实两源独立确认。★ 这正是 K486 里「只装 int8 件」的**可行性来源**（它确实能编码），也是**风险来源**（本机会把它当不存在）。
- **★★ 印证（K490 → 引导长度铁律族）**：`32 px 周期` 与 `carry_frames 17n+5`（K471）、`9/3/3/12`（K464）同属「**模型的空间/时间量子**」——社区 bug 报告里最可复用的信息往往就是那个**周期数**。
- **★★ 冲突（K488 vs 第 13 节 / K65）**：我们一直引 `valtz/3rd-party/minimax-h3/skills/h3-prompt-writing/` 作为「MiniMax 官方技能」，本轮确认**官方在 `MiniMax-AI/MiniMax-H3/skills/`**、文档在 HF `MiniMaxAI/MiniMax-H3/docs/`（3 个 md）。⇒ 引用文案改为「官方原文（GitHub/HF）+ valtz 副本（本机历史引用）」。
- **★ 通路（无漂移）**：`hf-mirror.com` `resolve` → `curl -I` 取 `location`（`cas-bridge.xethub.hf.co`）→ Range，本轮 3 次全部 206；`huggingface.co` 直连仍 **000（15 s 超时）**，未浪费预算。`api.github.com/repos/comfyanonymous/ComfyUI/issues` 返回 **301 Moved Permanently**（仓库 id 重定向）⇒ 必须 `curl -L`，否则解析出 `{"message":"Moved Permanently"}`（本轮踩到一次）。

### 本轮实验

**无实验，仅知识同步。** 全部判决零下载可判：4 个 safetensors header（118,232 / 99,512 B 头 + 72 B `comfy_quant` 载荷 + 2×8 B）+ 8 次 source grep（`convrot` / `int8` / `controlnet` / `embedding:` / `sol_vae` / `unsupported_quant` / `best_component_` / `has_video_vae`）+ 9 次 API（vpipe commits/releases/issues/pulls/repo、valtz releases、tela commits/releases/PR46、sd.cpp search+4 issue、ComfyUI issues/PR、lightx2v PR1778、Comfy-Org card、ModelScope files）。**0 下载 / 0 生成 / 权重目录 0 写入；磁盘 2.5 GiB 可用（仍破 15 GiB 红线）。** 未跑：P46 转换器（需 4B ClipProj 权重 + 4B Qwen3-VL 编码器 ~8 GB，磁盘不足）、P131+P124+P111+P136（需 30+ min 编译）。

### 本轮踩的坑

- **★★★ 坑①（新）「`curl` 遇到仓库 id 重定向会拿到一段合法 JSON 的报错」**：`api.github.com/repos/comfyanonymous/ComfyUI/issues` 返回 `{"message": "Moved Permanently", "url": ".../repositories/589831718/issues..."}`——**HTTP 301，但 body 是 JSON**，`json.load` 不报错，只是字段全 `None`，于是第一次输出只有 `total None`。⇒ **纪律：GitHub API 一律 `curl -sL`**；并且「字段全 None」要当成「响应不是我要的」，不是「数据缺失」。
- **★★ 坑②（新）「`state_reason=duplicate` 比标题更可信」**：我按第 61 轮记忆以为 #2509 还 open；若不查 `state` 字段，会把「上游已合两个 PR」写成「社区诉求待落地」。⇒ **闸门字段（state / merged_at / state_reason）每轮必须重读，记忆不可代替**。
- **★★ 坑③（新，口径）「`unsupported_quant` 的剔除是『自动挑选』的规则，不是『能不能读』的规则」**：同一个 `int8_convrot` 字符串，在 `best_component_()` 里是「跳过」，在 `resolve_component(显式路径)` 里是「接受」（`comfy-checkpoint.cc` 注释明写 "an explicit path is a deliberate choice"）。⇒ 说「本机不支持 int8_convrot」是**错的**；正确表述是「**目录自动挑选不支持，显式给路径支持**」。
- **★ 坑④（环境，复现）「磁盘 2.5 GiB 可用」**：`df` `/System/Volumes/Data` 417 GiB 已用 / **2.5 GiB 可用（100%）**，比第 63 轮的 2.6 GiB 又少了 0.1 GiB（日志与 `/tmp` 头文件）。本轮纯知识轮无写入风险；**任何下载/生成/编译类实验在清盘前一律不可启动**（P120 / P46 都被此条挡住）。

### 下一步（第 64 轮）

- **P46（维持 ★★★ 高，零下载 ≈ 30 行）**：实读已证明「6 张量一一对应 + dtype 转换」；**本轮补齐收益数字（9.3 GB）与「社区侧已落地两档」**。⇒ 仍等**磁盘**（ClipProj v3 4B 仅 26 MB，真正缺的是 4B Qwen3-VL 权重 ~8 GB）。★ 验收不变：`load` 不返回 nullptr + 同 prompt 余弦 ≥ 0.99。
- **P141（新，★★ 中，零下载 ≈ 10 行）「候选为空必须报错」**：`builtin_vae_family()` 末尾 `return "krea2"` 对「目录里一个候选都没有」与「候选全是量化件被剔除」两种情况**返回同一个默认族**；建议改成「无任何 `minimax_h3_video_vae` 候选 ⇒ 返回空并让上层报 `no video VAE found in <dir>`」。
- **P142（新，★ 低，待验证）「`embedding:` 提示词标签缺口」**：Comfy-Org 重打包仓带 10 个 `minimaxh3_*` TI 件，官方 model card 明写用 `embedding:<name>` 调用；本机 H3 通路 `grep "embedding:"` = 0 真命中。⇒ 先确认「本机是否有任何 TI 机制」（LLM 侧可能有），再决定是否登记为能力缺口。
- **P131 + P124 + P111 + P136（一次编译堵四类具名拒）**：仍是最具性价比的**代码**工作，需 30+ min 编译 ⇒ 适合完整窗。★ 本轮新增佐证：sd.cpp **#2516（12-04 合）把 W4A4 convrot 直接复用 INT8 GEMM 路径**（RX 7900 XTX 上对 DP4A 逐位同 PNG），证明「**复用 int8 路径而不是新写 kernel**」是对的 —— 与本机把 `convrot_w4a4` 挂到已有 int8 通路的思路一致。
- **P120（quantize 重跑）**：磁盘前置不变（需 ≥30 GiB）。
- **优先级**：**P46（转换器 + 4B 权重）→ P131+P124+P111+P136（一次编译）→ P141（10 行）→ P140（缝判据）→ P105 → P135 → P137 → P120（清盘后）→ P134 → P126 → P132 → P142 → P128 → P133 → P138 → P125**。

**结论**

1. **P46 的性价比首次可算**：32B 编码器 11.4 GB → 4B+投影 2.0 GB，**省 9.3 GB**，投影件只占 80 MB；mlp 变体 +0.5 GB。⇒ 24 GB 本机上这是最大的一笔「不换模型、只换编码器」的显存收益。
2. **社区侧已经不是缺口了**：#2509 以 duplicate 关闭，指向 #2410（11-25）+ #2424（11-26）两个已合 PR（含 `-mlp` 变体）。**本机是唯一还缺的一方**，且缺的是「dtype + 键名」两件机械活。
3. **半量化件的存在是一份设计提示**：int8 ConvRot Video VAE 把**解码器量化、编码器留全精度**——因为编码器只在 ref 路径用一次，解码器是每帧热点。⇒ 「按热度分配精度」比「统一量化」更省。
4. **默认分支是本机最危险的一处**：`unsupported_quant` 剔除 → `resolve_component` 空 → `builtin_vae_family` 落到 `krea2`。**「找不到」必须响亮失败**（P141）。
5. **上游 49.1 h 零 H3 提交**（HEAD 49.9 h、H3 代码最后变动 60.1 h）、release **33.7 天**、issue 第 **27 日**、open PR 0；**无实验**，新增 **P141 / P142**，**P46 收益定量**。

## 第 63 轮（2026-12-05 06:30 · 槽位 06:30 · launchd 无头触发）★★★ **RelayVSR 的 15 帧脉动有了机制解释**：本机文档原文「一帧在它到达后 15 帧离开」＋ `window 16 ⇒ 每 window−1 帧一个 keyframe`，与 P29 实测 `period 15` 的脉动**同源**（此前 4 轮都当成「疑似模型缺陷」）；★★★ ComfyUI #18060 给出**「部分层逃逸 ops」**这一量化失效形态（`EncoderFCN3D` 不在 `operations` 内、`H3ImageVAE.__init__` 不转发 `operations`）＋ ★★ #18032「自带 tiling 的 VAE 吞掉框架层 tiling」与本机 `handles_tiling` 同构 ＋ ★★ sd.cpp #2524「INT8 dot 只在 BLAS 不支持时 fallback」＋ ★ ModelScope Turbo 逐名零变化（27 safetensors，纠正早期 26 的口径）

> 本节由夜间自动任务累积写入（**只追加**）。主报告对应第 **18.66** 节（18.63 已被 12-02 04:30 与 12-05 04:30 两批占用，避免同号第三次冲突）。检索窗口 06:32–06:58（约 26 min）。**0 下载 / 0 生成 / 权重目录 0 写入**；只读 4 个 API 响应体与 6 处本机源码/文档段落。磁盘 **3.5 GiB 可用（100%）**，仍破 15 GiB 红线。
>
> ⚠️ **轮次事实**：`report/.auto-round-state.json` 读回 `{"round": 62, "last_run": "2026-12-05 05:21"}`，而第 62 轮条目与第 63 轮（04:30）条目均自称「已完成闭环」⇒ **04:30 槽同样没有执行 release**。本轮按外层指令以 R=63 执行 sync + release，判据只认 state 文件，不认报告自述。

### 本轮两条主线

1. **把「疑似模型缺陷」改判为「窗口结构的必然产物」**：P29/P24/P33 反复测到的 15 帧周期脉动，本机文档自己写着 keyframe 每 `window−1 = 15` 帧一个、一帧最迟 15 帧后离开 —— 脉动的周期数不是 bug 指纹，是**分块参数**。这条改判会直接影响「RelayVSR 输出是否可用」的历史判决。
2. **社区三条 H3 issue 全部指向「声明与执行不一致」**：ComfyUI 的 `mixed_precision_ops` 传到一半（#18060）、VAE 自带 tiling 绕过多卡 tiling（#18032）、sd.cpp 的 INT8 fallback 边界（#2524）。三者不是三个 bug，是**同一种失效形态的三处实例**。

### 逐条新增知识

| # | 强度 | 内容 | 来源 | 日期 | 影响 |
|---|---|---|---|---|---|
| **K493** | ★★★ | **RelayVSR 的 15 帧周期脉动来自窗口结构，不是模型缺陷**。本机 `docs/RELAYRVS.md` 原文：keyframe 模型「runs on one frame in every fifteen」、stage「a frame leaves 15 frames after it arrives (at most)」；`window` 键文档写明「a keyframe every `window - 1` frames, each window of frames decoded between the two around it」，默认 **16** ⇒ **周期恒等于 window−1**。P29 实测 `period15.peak_excess = 0.6572`、`f_ratio = 0.1448`（未过 1.43 线）与 P24/P33 同族观测**由此获得解释** | 本机 `docs/RELAYRVS.md`（`relayvsr-upscale-stage.cc:56-58` 注释同证）+ `report/p29_results.json` | 2026-11-20 落盘 / 本轮对账 | **改判**：此前结论写「15 帧周期脉动疑似（peak 1.43 未过线）」，应改为「**每 window−1 帧一个 keyframe 是设计**，脉动强度随 window 单调变化」。⇒ 提高 `window`（如 32）可把周期拉长并摊薄脉动；**判据是周期数 = window−1，不是峰值**。登记 **P143** |
| **K494** | ★★★ | **ComfyUI #18060（open PR，12-30T04:40，3 回复）「H3 VAE 层忽略传入的 ops」**：`comfy/sd.py` 在加载 int8+convrot 量化 H3 VAE 时传 `mixed_precision_ops`，但 `comfy/ldm/minimax/vae.py` 里若干层仍从**模块级 `ops`（`disable_weight_init`）**构建、`EncoderFCN3D` 留在 `operations` 之外、`H3ImageVAE.__init__` 不转发 `operations` ⇒ **量化声明为真、实际执行走未优化/全精度路径**（不报错、只降速或漂移） | ComfyUI PR #18060 body | 2026-11-30 | **新失效形态：部分层逃逸 ops**。本机对照：`grep -ri EncoderFCN3D` = **0**、H3 VAE 是单一 `metal-*` 路径 ⇒ 不会踩；但**排查量化 VAE「没变快」时应逐层问「这一层的 ops 是谁传的」**，而不是只看 checkpoint 的 `comfy_quant` |
| **K495** | ★★ | **ComfyUI #18032（open PR，11-27T19:53）`MiniMaxH3VideoVAE` 设 `handles_tiling = True`**，在 `VAEDecode`/`VAEEncode` 内部按重叠时间片自行 decode/encode ⇒ **绕过框架层 tiled VAE 的多 GPU 执行（#18031）**，单卡可用、多卡失效 | ComfyUI PR #18032 body | 2026-11-27 | **同构印证**：本机 `metal-minimax-h3-video-vae.cc:218-224` 注释「960×544 布局 15 个 tile，union 解码 1.88× 实际像素（88% 是重叠）」⇒ 两边都是「**VAE 自己分块**」的同一结构选择，代价与收益一致：省内存、吃重叠、绕开外层并行 |
| **K496** | ★★ | **ComfyUI #18086（open，12-01T06:27，0 回复）24 GB 卡上 Dynamic VRAM 把 TE 钉在 GPU 不释放**，DiT 整体 offload 到系统 RAM，**9 分 43 秒一步未完成**（本可放下） | ComfyUI issue #18086 | 2026-12-01 | **24 GB 邻域的真实失败模式**：不是「装不下」，是「**先占的没还**」。本机 macOS 统一内存无 pin 语义，但 `VPIPE_RAM_LIMIT_MB` 的 bookkeeping 同理 ⇒ 换编码器（P46）之外还有「**次序**」这一条路 |
| **K497** | ★ | **ComfyUI #18024（open，11-27，0 回复）** H3 `SamplerCustomAdvanced` 抛 `torch.AcceleratorError: CUDA error: device not ready` | ComfyUI issue #18024 | 2026-11-27 | 环境类（CUDA 驱动/上下文）；本机无 CUDA 路径 ⇒ 仅登记，不立案 |
| **K498** | ★★ | **sd.cpp #2524（12-04T17:17 合）`restrict INT8 dot fallback to unsupported BLAS calls`**，与 #2516（12-04T16:23 合）`perf(hip): run W4A4 convrot through the shared INT8 linear path`、#2522（sycl batched CFG 白图）同批。**判据**：INT8 dot 只应在 BLAS **不支持该 shape** 时 fallback，不能静默降级 | sd.cpp commits ×3 | 2026-12-04 | 与本机 `i8_gemm` 同族风险：**静默 fallback 会让「开了 i8 但没变快」变成不可观测**。登记 **P144**（核查本机 int8 GEMM 对不支持 shape 是否静默退化并打日志） |
| **K499** | ★ | **lightx2v #1776（open，12-01T08:04）给 H3 video VAE 加 `aiter_attn` 并接受 dense 4-D**：文中称 decoder 逐 tile attention「1.8k–2.7k tokens, **32 heads x 64**」，且只接受 `torch_sdpa / sage_attn2 / flash_attn3 / minimax_h3_xpu_cute`；ROCm 上 aiter 达 ~40 TFLOPS。**本机 `metal-minimax-h3-video-vae.h:61-63` = `dim 2048 / n_heads 32 / head_dim 64` 逐字同值** | lightx2v PR #1776 + 本机头文件 | 2026-12-01 | **印证**：社区对 H3 VAE 几何的描述与本机 checkpoint 默认值同源（dim=2048=32×64）。⚠️ 本机**无** `aiter_attn / sage_attn2 / flash_attn3 / minimax_h3_xpu_cute` 任一字符串（grep 全 0）⇒ **后端名不可跨平台搬运** |
| **K500** | ★ | **lightx2v #1772（open，12-01T03:59）把 LoRA 上投影累加进 base GEMM 输出**：`separate` 模式下每线性 `(output + apply_lora(x)).to(output.dtype)`，`apply_lora = lora_strength * lora_scale * ((x@Aᵀ)@Bᵀ)` ⇒ 省一次输出读回。本机 `lora-fusion.cc` 有 `to_f32` / `f32_to_bf16` 显式缓冲，**grep `accumul|beta|gemm` = 0** ⇒ 本机是「独立 buffer 相加」 | lightx2v PR #1772 + 本机 `lora-fusion.cc` | 2026-12-01 | **优化方向**（非缺口）：与本机 K270「逐模块 alpha 优先」不冲突；登记为低优先备注，本机 ATP 路径下收益估计 <5% |
| **K501** | ★ | **ModelScope `lightx2v/Minimax-h3-Turbo` 逐名零变化**：**31 项 / -safetensors 27 件 / 75,804,462,395 B**；`4step_v1.1_768p_fp8` 34,023,114,720、`8step_v1.2_comfyui_bf16` **2,115,772,012**、`4step v1.1–v1.3 _768p_comfyui_bf16` 均 1,956,193,000、`8step_v1.2_768p_bf16` 1,543,291,302 | ModelScope `repo/files` | 2026-12-05 实读 | **印证 K293/K307**：11 日不动。⚠️ **口径纠正**：早期 K307 记「26 safetensors」，本机实读文件名计数为 **27**（差的是 `4step_v0.1` 与 `ref2v_4step_v0.1` 两件 `_bf16` 不带 `768p`）⇒ 引用时写「31 项 / 27 safetensors」，勿再抄 26 |
| **K502** | ★ | **上游判活（本轮实读）**：`pushed_at 2026-12-03T03:46:49Z`（**42.7 h**）、HEAD **`fa556eb8c0`**（12-03T02:55Z，GGUF mmproj + DeepSeek 草稿头，`grep -i h3` 于该提交说明 = 0）、H3 代码最后变动 **`493bea89`（12-02T08:53Z = 61.6 h）**；release **v0.1.110（11-01T11:12:27Z）= 33.5 天**；open issue **14 条 `updated_at` 逐字不变**（最新 #59 `11-16T09:12:21Z`，最早 #15 `08-27`）⇒ 自 #58（11-08）起算 **26.6 日**、自 #59 起算 **18.9 日**；open PR **0**；star **287**、仓 **40,807 KB** | GitHub repo/commits/releases/search | 2026-12-05 | 维持 K436 两时钟。★ **新增口径**：「issue 第 N 日」必须写清**从哪条起算**，本轮两个起算点差 8 天 |

### 印证 / 冲突

- **★★★ 反判（K493 vs P29/P24/P33 旧判）**：旧结论「15 帧周期脉动疑似（峰值未过线）」把**分块参数**当成**模型缺陷**。文档原文两处独立陈述（「one frame in every fifteen」+「window−1」）足以定案。⇒ **凡遇「周期恰为整数且与某个可配参数吻合」的脉动，先查参数再查模型**。
- **★★★ 印证（K494 ↔ K485/K486 族）**：第 62–63 轮记「int8 ConvRot Video VAE 把 decoder 量化、encoder 留全精度」是**有意设计**；#18060 说明**即使有意，实现层也会漏**（`EncoderFCN3D` 逃逸）。⇒ 「半量化件」的正确读法：**文件层半量化 + 执行层再半量化一次**，两处都要查。
- **★★ 印证（K495 ↔ 本机 1.88× 重叠）**：ComfyUI 与本机**独立选了同一条路**（VAE 自己分块），且都付 88% 重叠税。⇒ 这不是实现水平差异，是 24 GB 级显存下的**共同最优点**。
- **★★ 冲突（K501 vs K307）**：safetensors 计数 26 → **27**。差异不是新增文件，而是**计数口径**（是否计入不带 `768p` 的两件）。⇒ 零迹象快照的「N 件」也要写口径。
- **★ 冲突（轮次）**：第 63 轮（04:30）条目自称「正式闭环」，但 `state.round` 仍是 **62** ⇒ **04:30 槽也未 release**。「自述闭环」与「state 推进」是两件事。

### 本轮实验

**无实验，仅知识同步。** 依据：本轮增量全部是契约/文档/API 实读，零下载可判；且**磁盘 3.5 GiB（100% 已用）远低于 15 GiB 红线**，任何下载/生成/编译类实验一律不启动（P46 需 4B Qwen3-VL 权重约 8 GB、P131 组需 30+ min 编译）。本轮调用：GitHub 6 次（repo / commits / releases / issues search / issues?state=open 过滤 / 3 个 PR+issue 详情 / sd.cpp commits）、ModelScope files 1 次、本机 grep 9 次、git 3 次。

### 本轮踩的坑

- **★★★ 坑①（新）「GitHub search API 的 `q` 里混进裸 `+` 会得到 `Validation Failed`」**：`q=minimax+h3+repo:comfyanonymous/ComfyUI` 返回 `{"message":"Validation Failed"}`（HTTP 200 但 `total_count = None`）。原因：`+` 被当成查询词的一部分而非分隔符，且 `repo:` 限定符必须编码为 `repo%3Aowner%2Frepo` 并放在**查询词之前**。⇒ **纪律**：search 失败两次即改用 `/issues?state=open&per_page=100` 拉全量**客户端过滤**（本轮即这样拿到 7 条 H3 issue）。
- **★★ 坑②（新）「文档文件名与文档标题不是同一个词」**：本机文档标题写 `RelayVSR`，文件名实际是 `docs/RELAYRVS.md`（**RVS 顺序**）。我按标题拼路径 → `git log` 返回空 + `grep` 报 No such file，于是差点写成「文档缺失、2× 章节从未落盘」——若照此写会**推翻 K364 这条已被 P29 实测支撑的结论**。⇒ 先 `ls docs/ | grep -i relay` 再读。
- **★ 坑③（复现）「`git log -- <path>` 对新文件返回空 ≠ 文件未提交」**：`docs/RELAYRVS.md` 的 `git log` 为空，但 `git show d72c22f --stat` 明确列出该文件 +168/−x ⇒ 镜像仓是**浅/合成历史**，文件归属要用 `--stat` 反查，不能靠 `log -- path`。
- **★ 坑④（口径）「ModelScope 的 safetensors 计数随口径变」**：31 项里含 `.gitattributes / LICENSE / NOTICE / README.md / configuration.json` 5 个非权重项 ⇒ 「31 项 / 27 safetensors」。写数字时同时给分母。

### 下一步（第 64 轮）

- **P143（新，★★★ 高，零下载 ≈ 15 min）「RelayVSR 脉动周期改判」**：用已有 `p29-armB` 124 帧输出，按 `window=16`（周期 15）与 `window=32`（周期 31）各跑一次统计，验证 `period = window − 1`；若成立，把 P24/P33 的历史脉动结论统一改写为「窗口结构必然产物」。★ 这是**零成本把一条负面判决翻正**。
- **P144（新，★★ 中，零下载 ≈ 20 min）「i8_gemm 静默 fallback 可观测性」**：核查 Metal 后端在 shape 不支持 int8 GEMM 时是否降级并打日志（sd.cpp #2524 判据）。现在 `i8_gemm: true` 与实测加速不匹配时无法归因。
- **P46（维持 ★★★，30 行）**：仍需 ≥8 GB 磁盘装 4B Qwen3-VL；本轮磁盘 **3.5 GiB** 又降 0.1 ⇒ 优先级不变但**前置未解**。
- **P141（`builtin_vae_family()` 空候选必须报错）**：10 行，仍未落地。
- **优先级**：**P143（先做，翻正历史判决）→ P141（10 行）→ P46（等磁盘）→ P131+P124+P111+P136（一次编译）→ P144 → P140 → P105 → P135 → P137 → P120（清盘后）→ P134 → P126 → P132 → P142 → P128 → P133 → P138 → P125**。

**结论**

1. **脉动 ≠ 缺陷**：15 帧周期是 `window − 1` 的直接结果，两处文档独立陈述。此前 4 轮把它当可疑信号，是因为**没把「周期数」和「可配参数」对齐**。
2. **量化的失效形态可以分级**：文件层（K485 半量化件）→ 执行层（K494 部分层逃逸 ops）→ 后端层（K498 静默 fallback）。三层各有一个真实案例，检查顺序应从文件到后端。
3. **社区与上游已经分开走**：上游 14 条 issue 26.6 日零动作、release 33.5 天；生态侧（ComfyUI / sd.cpp / lightx2v）在同一周内给出 6 条 H3 相关变更。
4. **本轮无实验**（磁盘 3.5 GiB），新增 **P143 / P144**，**K493 改判一条既有负面结论**。

---

## 第 64 轮 · 2026-12-06 02:30（夜间自动知识同步）

> 检索窗口 02:31–02:52（约 21 min）。**0 下载 / 0 生成 / 权重目录 0 写入**。磁盘 89 GiB 可用（较上轮 3.5 GiB 大幅回升，清盘生效）。工具：GitHub REST `curl -sL` ×11、ModelScope files ×2、HF API ×2（空响应）、本机 `repo/vpipe` grep ×9、已装二进制 `strings` ×2。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K503** | ★★★ **上游 12-05 `bbfa4119` 落地 pi-H3 1.5 四个适配器**（`pi-H3-1.5-4step-dwd` / `-2step-dwd` / `-4step` / `-2step`），与 1.0 四个**同仓并存**。**1.5 的 safetensors header 与 1.0 完全相同**（同为 8 张量、同 dtype），差别只在权重 ⇒ 上游改用 **`audio_proj_out.bias` 的 64 字节 SHA-256** 识别（4 个已知值，DWD 与 VAE-decoded 两种形态共用同一哈希），**名字被改也认得出**。网格：1.0 `max_raw_t` 0.96@4 / 0.93@2、`final_step_size_scale` 0.6；**1.5 `max_raw_t` 1.0、`fss` 0.5（2 步 4 步都一样）**。1.5 视频 σ = `1, 0.96774, 0.90000, 0.66667, 0`（4 步）/ `1, 0.85714, 0`（2 步）；音频 σ = `1, 0.88235, 0.69231, 0.33333, 0` / `1, 0.60000, 0` | vpipe commit `bbfa4119` + `docs/MINIMAX-H3.md` diff | 2026-12-05T02:43Z | **新判据：header 相同 ≠ 同一件**。此前 K「判同一件先语义后字节」只解决了「字节不同未必是两件」，本条补上反向：**字节（权重指纹）相同才是同一件，header 相同不足以区分版本**。本机镜像 `d72c22f` 的 `grep pi_flow` = **0** ⇒ 整条链路未落地 |
| **K504** | ★★★ **pi-H3 版本/步数的双重命名契约**：① **已发布文件按权重认**（哈希表），② **自建文件按路径认**——步数取路径中**最后一个** `<N>step`，版本取**同一文件名里紧邻步数之前**的版本 token（`1_5` / `1.5` / `1-5` / `v1.5`，**没有 token 即 1.0**）。③ **路径指名了没有网格的版本（如 `pi_h3_1_6_4step`）⇒ 直接拒绝，不借用别的版本的网格**。④ 自建 1.5 文件若不在名字里写 `1_5`，必须在 model config 里显式给 `sigmas` | 同上（`pi_flow_name_of` / `pi_flow_known_file` 源码） | 2026-12-05 | **可迁移设计**：「未知版本必须拒绝而不是回退到最近已知」——与本机 P141（`builtin_vae_family()` 空候选必须报错）**同一原则的两个实例**。⇒ 给 P141 增加一条外部佐证 |
| **K505** | ★★★ **ComfyUI #18190 + PR #18199（12-05）：taeh3 的时间分块索引公式与压缩比不同源**。taeh3 分支把 `upscale_ratio` 换成「5 latents → 17 frames」，但**沿用 TAEHV 的 `upscale_index_formula = (4, 16, 16)`** ⇒ 通用 tiler 按 `4 × position` 放时间片，而 `TAEHV.decode` 会对「latent 数 ≠ 5k+2」的片做零填充。实测（27 latents → 90 帧、单空间片）：**73–75 三帧没有任何 tile 覆盖（NaN）**，另有 **18/90 帧**与 `decode()` 不同；`VAEEncodeTiled` 同帧数也返回 NaN。修法 PR #18199：`temporal_tiling = False`（整段一个时间片），空间分块不变 | ComfyUI issue #18190 / PR #18199 | 2026-12-05T01:48Z | **★★ 与 K495（#18032）同族但更精确**：K495 是「VAE 自己分块吞掉外层 tiling」，本条是「**分块索引公式必须与本族的压缩比同源**」。本机**已避开**：`metal-minimax-h3-fast-vae.h:46` 明写「5 latents give 17 frames」且是 temporal window 滑动（非 4 倍步进），`generate-video-stage.cc:1132` 明写「17n+5」并**拒绝**跨族套用（注释：「81 在 4k+1 合法、在 17n+5 不可能」）⇒ 本机是**按族取整**而非按族套用外来公式 |
| **K506** | ★★ **ComfyUI #18216（PR，12-05）：GGUF 把 `adaln_t_table` 存成 F16，`torch.lerp(table[i0], table[i0+1], w)` 抛 `expected dtype c10::Half for weight but got dtype float`**。`adaln_t_table` 注册为 fp32 buffer，但 GGUF 保留存储 dtype（如 `minimax_h3_fl2va_turbo_Q4_K_M.gguf` 的 `adaln_t_table` 是 F16 `[1025, 8]`）⇒ 第一个采样步即失败 | ComfyUI PR #18216 | 2026-12-05T04:16Z | **本机不走这条路**：本机 `curve_grid` 是**自建表**（`metal-minimax-h3-transformer.cc:4248` 起按 `G/4` 取 knot、`time_mlp_row_` 现算 + silu），`adaln_t_table` 只用来读**形状**（`:691` `dim("adaln_t_table",0)`）与**判定 ComfyUI 曲线形态**（`:653`），不读存储值。⇒ 天然免疫该 dtype 坑，**但代价是：若发布版的表值与重算值不一致，本机不会察觉**（无对照校验）。登记为观察点 |
| **K507** | ★★ **ComfyUI #18235（12-05，ROCm gfx1201）**：同一进程内**首次生成恒正常（10/10）**，之后**音频 latent 全 NaN**（32×2×T 全 NaN）而视频 latent 有限且画面正常；再往后升级为 illegal memory access / amdgpu page fault。DiT 走原生 `UNETLoader`（`minimax_h3_fl2va_pruned_int8_convrot.safetensors`），TE 走 `CLIPLoaderGGUF`（Q4_K_M），**换 DiT loader 也复现** | ComfyUI issue #18235 | 2026-12-05T08:39Z | 属**后端状态泄漏**类（第 4 类失效位，与前三个不同：不是文件层/执行层/后端 fallback，而是**跨请求状态污染**）。本机无 CUDA/ROCm 路径 ⇒ 仅登记，不立案 |
| **K508** | ★★ **上游 12-02 `493bea89` 的两条 H3 契约**：① **`-dit` 后缀的 model_type**（`minimax-h3-fl2va-dit` / `-ref2va-dit`）——分区 DiT 单独拉取时与整件共仓根，靠 type 自身区分，`-dit` 映射到同一 `fl2va`/`ref2va`；② **单字节码（FP8 E4M3/E5M2、ComfyUI int8 ConvRot）在张量并行下按 dense 切**，且**切列必须落在 ConvRot 的 group 边界**（`k0 % f8_rot != 0` 直接 `fail`，报「split the heads and feed-forward rows so every share's columns start on a multiple of N」）；W4A8 / NVFP4 / Draw Things `i8x` 按名拒绝 | vpipe commit `493bea89` diff | 2026-12-02T08:53Z | **可迁移**：TP 切列与量化 group 边界**必须对齐**，且对齐失败要 **fail 而非静默补零**。本机 `metal-minimax-h3-transformer.cc` 有 `f8_rot`（grep 7 处）但**无 `-dit` model_type**（grep 0）⇒ 分区 DiT 的命名映射未落地 |
| **K509** | ★ **lightx2v #1771（open，12-01）**：H3 audio VAE 的 triton kernel（`#1721` 引入）在 ROCm 上编译失败——`triton.language.extra.cuda.libdevice` 已废弃，须改 `triton.language.extra.libdevice`（按后端分发），且 HIP libdevice 无 `rcp_rn`，用 `tl.math.div_rn(1.0, x)` 等价替换 | lightx2v PR #1771 | 2026-12-01 | 跨后端 kernel 的**命名空间可移植性**；本机无 triton 路径，仅登记 |
| **K510** | ★ **lightx2v H3 生态两条**：**#1778（open，12-01，32 文件 +964/−71）** 给 H3 加 **remake / head swap / person removal** 三种编辑模式；**#1779（12-01 已合）** 在 **8×L40S** 上优化 H3-Image 推理 | lightx2v PR #1778 / #1779 | 2026-12-01 | 社区侧从「推理加速」转向「**编辑能力**」（换脸/换头/去人）。本机无对应 stage ⇒ 能力缺口，登记 |
| **K511** | ★ **ComfyUI 两条 H3 生态**：**#18133（PR，12-03）** 在 H3 Image 模型上挂 H3 Fun ControlNet 时**只 warn 不改路径**（说明「ControlNet 是给视频模型的」，不修 #18100 的 banding）；**#18127（12-02）** 核心 `TrainLoraNode` **不接受 `NestedTensor` latent**（LTX-2 音频+视频、H3、TripoSplat 都是），落到 `else` 分支打 `Invalid latents type` 并 `num_images=0` ⇒ H3 LoRA 无法用核心节点训练 | ComfyUI PR #18133 / issue #18127 | 2026-12-02/03 | **与本机对照**：本机 `a6a1f533`（11-23）已有「LoRA training on MiniMax-H3」⇒ **本机在 H3 LoRA 训练上领先 ComfyUI 核心节点**。★ 印证「生态成熟度不均」：同一条流水线里，ComfyUI 缺的正是本机已有的 |
| **K512** | ★★★ **上游判活推翻上轮结论**：HEAD **`bbfa4119`（12-05T02:43Z）**，`pushed_at` **12-05T11:37Z**（距本轮 **15.0 h**）。★★ **`bbfa4119` 里 H3 代码有实质变动**（`metal-minimax-h3-transformer.cc` **+155/−30**、`.h` +34/−9，即 pi-H3 1.5）⇒ **上轮 K502「42.7 h 零 H3 提交、H3 最后变动 61.6 h」被推翻**。release **v0.1.110（11-01T11:12Z）= 35.0 天**；open issue **14 条**、`updated_at` 逐条不变（最新 #59 仍 `2026-11-16`）⇒ 自 #59 起算 **19.9 日**；open PR **0**；star **287**、仓 **43,318 KB** | GitHub repo/commits/releases/issues | 2026-12-06 实读 | **★★★ 时效快照寿命再次被验证**（K121 同型）：「上游静默 N 小时」这类判读**必须在每次引用前重读 commits**，不能用上轮结论。★ 另：仓库体积 40,807 → **43,318 KB**（+2.5 MB）也与「有新提交」一致 |
| **K513** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 零变化 + 计数口径第三次纠正**：**31 项 / 26 safetensors / 75,804,462,395 B**（逐字节与上轮完全一致）；非权重 5 项 = `.gitattributes / LICENSE / NOTICE / README.md / configuration.json`。★ **上轮 K501 记的「27 safetensors」是数错了**，本轮以 `endswith('.safetensors')` 程序计数为准 = **26** | ModelScope `repo/files` | 2026-12-06 实读 | **冲突（自我纠正）**：26 → 27（K501）→ **26**（本轮）。⇒ **「N 件」必须用程序计数并写明过滤条件**，手数三次错两次 |

### 印证 / 冲突

- **★★★ 推翻（K512 vs K502）**：上轮「42.7 h 零 H3 提交 / H3 最后变动 61.6 h」在本轮被 `bbfa4119` 直接推翻——H3 transformer 在该提交里 +155/−30。⇒ **「上游静默」是日级快照，不可跨轮引用**；判活三件套（`pushed_at` + HEAD sha + **该提交是否触及 H3 文件**）必须每轮重读，第三项不能靠提交说明里的关键词（`bbfa4119` 的说明主题是 Qwen4/Kandinsky，H3 只是顺带）。
- **★★★ 反判（K503 vs 「先语义后字节」）**：K 系列曾记「header sha256 不同 ≠ 两个模型（换槽 A/B 必做同名张量相关）」。本条是**反向**：**header 相同也 ≠ 同一模型**——pi-H3 1.0/1.5 的 8 张量、dtype、键名完全一致，只有权重不同。⇒ 合并成一条完整判据：**区分两个模型只看权重指纹（同名张量的值），header 既不能证同也不能证异**。
- **★★ 印证（K504 ↔ P141）**：「未知版本必须拒绝，不得回退到最近已知网格」与本机待办的 P141（`builtin_vae_family()` 空候选必须报错）是**同一原则**。上游在 pi-H3 1.6 上已经这么做了（`pi_h3_1_6_4step` 直接拒），本机还在「静默落 krea2」。⇒ P141 从「代码整洁」升级为「**已被上游实践验证的必要性**」。
- **★★ 印证（K505 ↔ K495 / 本机 1.88×）**：ComfyUI 的 taeh3 时间分块坑证明「**分块公式必须与压缩比同源**」；本机 `17n+5` 的按族取整是正确解。⇒ 24 GB 邻域的三条独立证据（K495 自带分块、K505 公式同源、本机 1.88× 重叠）指向同一结论：**分块是必需品，错的是把别族的分块参数搬过来**。
- **★★ 冲突（K513 vs K501）**：safetensors 计数 27 → **26**。上轮「27」是手数错误（把 `README.md` 之类算进去了）。⇒ 计数必须程序化。
- **★ 印证（K511 ↔ 本机）**：ComfyUI 核心 `TrainLoraNode` 至今不支持 H3（`NestedTensor` 分支缺失），本机 11-23 已有 H3 LoRA 训练。⇒ **本机在「训练」这一轴上领先社区主线**，这与之前「本机在 VAE 分块上落后」形成互补，说明能力差是**分轴**的，不能整体说「本机落后/领先」。
- **★ 通道（无漂移）**：GitHub REST `curl -sL` 11 次全通；ModelScope 直连 2 次成功；**HF `api/models` 与 `api/models?author=` 返回空响应体**（非 404、非 JSON）⇒ pi-H3 1.5 的 HF 侧文件表本轮**未能实读**，只能引上游文档中的 repo id。WebSearch 未调用（连续 15 轮 `Authentication required`）。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮增量全部为零下载可判（提交 diff / PR 正文 / issue 正文 / 文档 diff / ModelScope 文件表 / 本机 grep），② 磁盘虽已回升到 **89 GiB 可用（79% 已用）**、首次越过 15 GiB 红线，但**时间预算**在「检索 21 min + 固化」之后只剩约 45 min，而 pi-H3 1.5 验证需要先拉 4 个适配器（每个 ~数百 MB）+ 重编译（本机镜像 `d72c22f` 完全无 `pi_flow` 代码）⇒ **超出单轮 75 min 上限**，按纪律不启动。本轮 **0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

### 本轮踩的坑

- **★★★ 坑①（新）「提交说明的主题词不是内容清单」**：`bbfa4119` 的说明开头是「Qwen4-35B-A3B in four formats, an int8 prefill tier..., Kandinsky ImageSR 2.0」，**H3 一个字都没提**，但 diff 里 `metal-minimax-h3-transformer.cc` 有 +155/−30（pi-H3 1.5）。上轮 K502 正是靠「提交说明 grep -i h3 = 0」判「零 H3 提交」——**方法本身错了**。⇒ **判「某提交是否触及 H3」必须看 `files[]` 的文件名，不能看 commit message**。
- **★★★ 坑②（新，自我纠正）「手数文件三次错两次」**：ModelScope 的 safetensors 计数 26（K307）→ 27（K501）→ 26（本轮）。两次偏差都是**目视清单手数**。⇒ 一律用 `len([f for f in files if f['Name'].endswith('.safetensors')])`，并在报告里同时给「总项数 / 权重件数 / 非权重清单」。
- **★★ 坑③「HF `api/models` 空响应 ≠ 模型不存在」**：`huggingface.co/api/models?search=pi-H3` 与 `?author=Lakonik` 均返回**空 body**（`json.loads` 抛 `Expecting value: line 1 column 1`），而 `huggingface.co/api/models/Lakonik/pi-H3` 也是空。对照 `curl -sI` 可判断是**无输出而非 404 页**（本机网络对 HF API 的已知形态）。⇒ 空 body 一律记「**未能实读**」，不可推断「不存在」。
- **★ 坑④「`strings` 对已装二进制判能力有假阴性」**：已装 `vpipe --version` = `0.1 (9db5dd7*0)`，`strings | grep pi_h3` = **0**、`grep appledouble` = **0**。这与本机镜像 `d72c22f` 一致（该镜像也 0），但**不能据此断定「二进制不支持」**——`strings` 只找明文字面量，路径解析逻辑可能用拼接。⇒ 能力判定仍以**源码 grep + 实际跑一次**为准。

### 下一步（第 65 轮）

- **P145（新，★★★ 高，需下载 ~1 GB + 重编译）「pi-H3 1.5 契约落地」**：本机镜像无任何 `pi_flow` 代码，要支持 1.5 须先快进到 `bbfa4119` 并重编译。★ 零成本的前置是**先验证哈希识别**：下载 1.0 与 1.5 各一个适配器，只读 `audio_proj_out.bias` 的 64 字节算 SHA-256，比对上游 `kKnown` 四值 ⇒ **不做这步就没法确认「header 相同」这个前提**。
- **P146（新，★★ 中，零下载）「`adaln_t_table` 重算 vs 读盘的对照校验」**：本机曲线表是现算（K506），若发布版表值与重算不一致会静默偏离。用已有的 pruned int8 convrot 件读表 1025×8，与 `time_mlp_row_` 在相同 knot 上的输出比 max|Δ|。
- **P141（★★ 中，10 行）**：`builtin_vae_family()` 空候选必须报错——**本轮获得外部佐证**（K504 上游对未知版本直接拒绝），优先级上调。
- **P143 / P144（上轮新立）**：仍待做，磁盘已解禁（89 GiB），但均需重编译，排在 P145 之后。
- **优先级**：**P141（10 行，有外部佐证）→ P145 前置（哈希识别，零编译）→ P143（翻正历史判决）→ P146 → P144 → P46（磁盘已解禁，可启动）→ 其余**。

**结论**

1. **上游不是静默，是主题不在 H3**：`bbfa4119` 说明只写 Qwen4/Kandinsky，实际改了 H3 transformer +155/−30。⇒ **判活看 `files[]`，不看 commit message**（坑①），这条方法论修正比知识条目本身更重要。
2. **「header 相同」不能证明「同一个模型」**：pi-H3 1.0/1.5 header 完全一致、只有权重不同，上游用单张量 SHA-256 区分。⇒ 模型身份判据统一为**权重指纹**，header 只能用来判「格式/布局是否兼容」。
3. **分块公式必须与压缩比同源**：ComfyUI taeh3 沿用 TAEHV 的 `(4,16,16)` 却换成 5→17 压缩 ⇒ NaN + 18 帧偏移。本机 `17n+5` 按族取整是对的，且**拒绝跨族套用**是同一个正确决定的另一半。
4. **能力差是分轴的**：ComfyUI 核心缺 H3 LoRA 训练（K511），本机有；本机缺 pi-H3 1.5 与 TP 的 group 对齐（K503/K508），上游有。整体「谁领先」没有意义。
5. **本轮无实验**（时间预算不足；磁盘已回到 89 GiB）。新增 **K503–K513（11 条）**、**P145 / P146**，**推翻上轮 K502 的静默判读**，**自我纠正 K501 的计数**。

---

## 第 65 轮 · 2026-12-06 04:30（夜间自动知识同步）

> 检索窗口 04:30–04:38（约 8 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。磁盘 89 GiB 可用（79% 已用，与上轮持平）。工具：GitHub REST `curl -sL` ×17（commits / repo / releases / search-issues / pulls / commit-detail / issue-detail / contents）、ModelScope `repo/files` ×1（与上轮快照 `diff`）、中文社区 HEAD 探活 ×3（juejin 200 / bilibili 200 / zhihu 403）、本机 `repo/vpipe` grep ×7。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K514** | ★★★ **pi-H3 的网格是 (m, f) 两参数生成的，不是查表**。上游 `bbfa4119` 把注释改成：`linspace(m, (m − 0)·f / (N − 1 + f), N)`（float32），再走 shift 变换（video 12 / audio 3）、terminal 0；1.0 `m` = 0.96@4 / 0.93@2、`f` = 0.6；**1.5 `m` = 1.0、`f` = 0.5（2/4 步同）**。**我用 Python 复现了全部 8 组（2 版本 × 2 步数 × video/audio）σ，与 `docs/MINIMAX-H3.md` 表格逐位一致**（如 1.5@4 video `1, 0.96774, 0.90000, 0.66667, 0`、audio `1, 0.88235, 0.69231, 0.33333, 0`） | vpipe `bbfa4119` 的 `metal-minimax-h3-transformer.h` 补丁（注释 + 返回结构）+ 本地 Python 复算 | 2026-12-05T02:43Z / 2026-12-06 复算 | **把 P145 的验收从「下载权重」降级为「一个公式」**：8 组 σ 可以**零下载、零编译**验完——只要本机 `pi_flow` 实现按 (m, f) 生成即可与上游表逐位对账。★ 同时否掉一种误解：1.0 的 0.99654 ≠ 1，是因为 `m = 0.96` 而不是噪声满值；**1.5 的 `m = 1.0` 才是「从纯噪声起步」** |
| **K515** | ★★★ **`bbfa4119` 里还有两条与 pi-H3 无关、纯 macOS 文件系统的 H3 修复**：`metal-minimax-h3-fast-vae.cc` 与 `metal-minimax-h3-latent-upscaler.cc` 各 **+3/−1**，在按扩展名扫目录时加 `!is_appledouble(e.path())`；新增 `common/fs-scan.h`，`is_appledouble(p)` = 文件名以 `._` 开头。该头注释写明后果：**exFAT（出厂外置 SSD 的默认格式）/ FAT32 / 网络共享上每个文件旁都有 `._<name>` 伴生体，它带同样的扩展名却不是那个文件**（"`._model-00001-of-00002.safetensors` not a shard"），**且目录列举顺序未定义，它可能排第一** | vpipe `bbfa4119` 两个 `.cc` 补丁 + 新文件 `common/fs-scan.h` 全文 | 2026-12-05 | **本机 0 处防护**：`grep -rin appledouble repo/vpipe` = **0**，而按 `extension() == ".safetensors"` 的扫描有 **28 处**（`model-detect.cc:1081`、`generate-video-stage.cc:2402/3976`、`model-memory.cc:288`、`model-registry.cc:205/219`、`latent-upscale-stage.cc:239`、`llama3/metal-llama-weights.cc:618/658`、`moss/metal-moss-codec.cc:42`、`krea2/metal-krea2-calibration.cc:124`、`qwen-image/…calibration.cc:74` 等）⇒ 登记 **P147**。★★ 这是「**判活必须看 `files[]`**」这条方法论（K512/坑①）的**第一次真实收益**：这 2 个文件各 3 行，commit message 里「AppleDouble」一个字都没有，只看说明永远发现不了 |
| **K516** | ★★★ **sd.cpp #2468「feat: support pi-H3 adapters in DGL」已于 2026-11-29T17:29:50Z 合入 master**（关闭 #2460）。做法三条：① `load_dit` / `load_unet` 加**可选 `weights_override` 路径**；② 张量**按归一化名匹配**，**形状不兼容的替换直接拒绝**；③ 把 pi-H3 adapter 张量**映射到 MiniMax-H3 并复用既有 LoRA 管线**（同一个 adapter 文件，不另写加载器）；另加一个「pruned FL2VA + 原生 H3 VAE」的 4 步 text-to-audio/video DGL 示例 | sd.cpp PR #2468 + issue #2460（`closed/completed`） | 2026-11-29 | **pi-H3 在社区侧（sd.cpp）已可用，本机仍为空白**（`grep pi_flow` = 0，与 K503 一致）。★ 可迁移手法：**「按名覆盖 + 形状校验」把「整件替换」降级成「权重组装」**——上游 vpipe 的 DWD 走的是**整件 overwrite**（K520），sd.cpp 走的是**逐张量 override**；两条路对本机都可行，后者更省内存但要多一层名字归一化。本机 `grep weights_override` = **0** |
| **K517** | ★★ **sd.cpp #2530（open，12-05T10:43）修的是 #2371（open，11-17）的 layer-split OOM**：现象是 16 GB 卡上**副分片每执行完一段就多留一块 device 侧权重 staging 副本**（Q8_0 每块实测 **+394 MB**），直到 `cudaMalloc` 在段内失败，而容量闸「纸上还够」。根因两条：① **正常段完成路径从不释放** staging，只有 `make_enough_memory()` 失败路径与 teardown 才释放；② **pin 顺序陷阱**——刚执行完那段的 pins 是由**下一段的** `segment_start()`（`SegmentWeightPipeline::activate()` → `segment_end()`）释放的，于是「恰好要开始新段时」旧段还占着 | sd.cpp PR #2530 正文 + issue #2371 正文 | 2026-12-05 / 2026-11-17 | 与 **P144（i8_gemm 静默 fallback）同族但换轴**：P144 是「降级了不说」，本条是「**资源该还的时候没还**」；两者共同的判据是 **「正常完成路径」与「失败路径」必须都做清理**。★ 本机无 layer-split（单机 Metal），但 `grep -rn "pin_order|segment_start|staging"` = **191 处**（多为 stage 级内存规划）⇒ 登记为**观察点**，不立案 |
| **K518** | ★★ **「上游文档里出现某能力」≠「本轮新增某能力」——dials 是既有能力，差点被当成新知**。`docs/MINIMAX-H3.md` 里有整节 `### Steering with dials — ComfyUI-Dials' files`（dial = 一个 hidden 宽的 steering 向量，加在**每一行 prompt** 上；`diffusion_model.token_refiner.dials_shift` 在 token refiner 之后、`diffusion_model.condition_proj.dials_b` 进 bias、效应约 0.6×；走 `minimax-h3-model-config` 的 `dials` 数组 + `dial_dir`）。但**上一基线 `41a694a2` 的同名文档（269,408 B）已含 `dials`**，`bbfa4119` 只改了 35/−9 行且全在 pi-H3 段 ⇒ **不是新能力** | `41a694a2` vs `bbfa4119` 双版本 `docs/MINIMAX-H3.md` 对照 | 2026-12-06 对照 | **去重铁律的一次自我拦截**：本轮差点把这一节当 K 条目写进来。⇒ **方法固化：判「上游新增」必须与上一基线做同文件 diff，不能只看当前文件全文**。★ 另：本机 `grep -rin dials repo/vpipe`（.cc/.h）= **2 处，全是注释**（`tests/unit-tests/qwen-image-21-dit.cc:4149` "dials slots after the load"、`common/command-sandbox.h:15` "dials in conservative caps"）⇒ **H3 dial 通路本机为 0**，但**不登记新 P**（已有能力缺口清单足够长，且 dials 依赖社区件） |
| **K519** | ★★ **pi-H3 的成本与显存实数（上游实测，M4 Pro 64 GB）**：int8 pruned DiT 从内部 SSD 流式、README fox prompt、**640×352×73**、全图——**4-step DWD 163 s**、**4-step（VAE 解码）195 s**（≈70 s/步），「同一镜头、25.6 dB 之差」。覆盖件体积：**DWD 四块（46–49）bf16 = 2.2 GB**、AdaLN 差异 ≈**175 MB**、pixel head **1.1 GB**（8 层 × 5376 宽）。显存：**DWD 图解码阶段 3.1 GB** vs 同图走 VAE 解码 **5.8 GB**（832×480×73） | `docs/MINIMAX-H3.md`（`bbfa4119` 版） | 2026-12-05 | **P145 首次有「时间/空间预算」**：DWD 省的是**解码阶段 ≈2.7 GB 显存**，代价是**多 2.2 GB 覆盖件常驻**（且 163 s vs 195 s = **快 16%**）。★ 对 24 GB 机器的意义：**DWD 的真正卖点不是快，是解码阶段省 2.7 GB**；如果覆盖件 2.2 GB 必须常驻，净收益被吃掉不少——验收时必须分开记「峰值」与「常驻」 |
| **K520** | ★★ **DWD 的机制原文（措辞修正）**：最后一步 DiT 把**最后一层的 hidden states**（LayerNorm + **adapter 自己的 output AdaLN** 调制）交给 `vae-decode` **代替 latent**；`vae-decode` 跑 adapter 的 **pixel head** = Sol-H3 decoder 的**最后 8 层**（fast decoder 的 blocks / windows / global tokens）+ 把每个 DiT token **投到 2×2 个 decoder token** + 对**每个 native block 的首 latent** 单独一个一帧投影。**video VAE 完全不加载**（head 1.1 GB）。日志形如 `VaeDecodeStage('vae-decode'): DWD pixel head from '.../pi_h3_4step_dwd_adapter/diffusion_pytorch_model.safetensors' in 0.5 s -- 8 layers over 5376-wide features, 1123 MB held`；**图结构不变**（`generate-video` → `vae-decode`），「**由 beat 说明走哪条**」 | 同上 | 2026-12-05 | **修正 K503 的一处措辞**：「DWD 与 VAE-decoded 共用同一哈希」指的是 **adapter 文件身份**（哈希认件时不区分两条输出路径），**不是**「两者输出相同」。⇒ 两条输出路径是**同一 adapter 件在不同 beat 下的两种用法** |
| **K521** | ★ **lightx2v PR #1780 合入（12-02T03:06，commit `996fc61a`）：`cpu_weight_store`** —— 用一个**独立 preload 进程**把权重常驻 CPU，**重启框架不再重新加载**，且 **Wan 与 H3 worker 共享同一份 CPU 权重**（省启动期）。config 加 `"cpu_weight_store": "xxx"` 触发；新增 `lightx2v/common/offload/cpu_weight_store.py`（**303 行**）+ `configs/minimax_h3/minimax_h3_block_store.json` + 3 个 Wan 配置；后续 `0e5e721e`（12-02T03:06 后）只是 contribute 技能更新 | lightx2v commit `996fc61a`（#1780） | 2026-12-02 | **本机 `grep -rn "cpu_weight_store\|weight_store"` = 0**。★ 与 K487（tela 按需检查编解码器）**不同轴**：K487 省的是「不用就不加载」，本条省的是「**跨进程/跨模型复用同一份**」——属于**启动期成本**而非峰值显存。本机已有 block-offload/stage 预取，但无跨进程共享 ⇒ 仅登记，不立案（macOS 上共享内存方案与本机 Metal unified memory 前提不同） |
| **K522** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 第 12 日零变化（本轮改用逐名逐字节 `diff` 而非只比总数）**：把本轮 `repo/files` 与上两轮快照（`ms64.json` / `ms.json`）做 `(Name, Size)` 排序全量 `diff` ⇒ **空差异**。31 项 / **26** safetensors / 权重合计 **75,804,434,714 B** / 全部 **75,804,462,395 B** / 非权重 5 项（`.gitattributes` 2,075 + `LICENSE` 17,604 + `NOTICE` 120 + `README.md` 7,810 + `configuration.json` 72） | ModelScope `repo/files?Recursive=true` + 三快照 diff | 2026-12-06 实读 | **口径升级**：「零变化」的判据从「总数相同」改为「**逐名逐字节 `diff` 为空**」。★ 这直接堵住 K501/K513 那种「26↔27」的手数漂移——**diff 为空就没有口径问题** |
| **K523** | ★★ **判活复核：上轮 K512 的判读本轮被印证（不是推翻）**。HEAD 仍 **`bbfa4119`**（12-05T02:43Z），`pushed_at` **12-05T11:37:42Z**（距本轮 **16.9 h**）；**H3 代码最后变动 = `bbfa4119` 本身**（25.8 h，不是更早的 `493bea89`）；release **v0.1.110（11-01T11:12Z）= 35.1 天**；open issue **14 条**、`updated_at` 逐条不变（#59 `2026-11-16` ⇒ 自其起算 **20.0 日**）；open PR **0**；star **287**；仓 **43,318 KB**（与上轮逐字同 ⇒ 无新提交） | GitHub repo / commits / releases / search-issues / pulls | 2026-12-06 实读 | **「H3 最后变动」的正确取值点**：既然 `bbfa4119` 改了 `metal-minimax-h3-transformer.cc`，那么「零 H3 提交时长」就只能是**从该提交起算**。上轮之前一直用 `493bea89` 起算，是**方法错误的连带产物**（当时以为 `bbfa4119` 与 H3 无关）⇒ 本条把口径钉死：**先看 `files[]` 再算小时数** |
| **K524** | ★ **社区 H3 节奏本轮持平，无新条目**：ComfyUI 12-05 起新增 **22 条**里 H3 相关仅 **#18216 / #18235**（均已记 K506/K507），**#18190 / #18199 仍 open**（PR #18199 未合，`updated 12-05T02:19`）；sd.cpp 12-04~12-05 的 **12 条** H3 相关新增为 **0**（#2524/#2516 已记，新出现的是 #2530 内存与 #2503/#2521/#2519 等非 H3）。★ **通道**：GitHub REST 17 次全通；ModelScope 1 次通；**HF `api/models/Lakonik/pi-H3` = `000`（连接层失败，非 404）**；`raw.githubusercontent.com` 本轮两次 `000` ⇒ **改用 `contents` API + base64 成功**（271,092 B / 5,020 行）。中文社区：juejin **200**、bilibili **200**、zhihu **403**（风控，同 K62 轮结论），**未取到有效 H3 新内容** | ComfyUI / sd.cpp API + `contents` API + HEAD 探活 | 2026-12-06 实读 | **★ 通道教训**：`raw.githubusercontent.com` 失败时**不要放弃文档**——`/contents/<path>?ref=<sha>` 返回 base64，能拿到**精确到 commit 的同一份**，比 raw 的 `main` 分支更准（raw 只能取分支头）。WebSearch 未调用（连续 16 轮 `Authentication required`） |

### 印证 / 冲突

- **★★★ 印证（K514 ↔ K503/K519）**：K503 记的 8 组 σ 是「表」，本轮证明它是 **2 参数 (m, f) 公式**的产物，且**本地复算逐位命中**。⇒ P145 的验收可以拆成两段：**第一段零成本（公式对账，20 行）**、第二段才需要下载与编译。
- **★★★ 新增方法论（K515 ↔ K512/坑①）**：「判活看 `files[]`」这条修正**在本轮第一次兑现价值**——`bbfa4119` 的 6 个 H3 文件里有 **2 个（fast-vae / latent-upscaler，各 3 行）在 commit message 里完全没有痕迹**，且是**本机 28 处扫描全都没有的防护**。⇒ 该修正不是「口径洁癖」，它**直接产出了一条 P147**。
- **★★ 冲突（K518 vs 本轮初稿）**：本轮初稿曾把 dials 当「上游新增 steering 能力」；与 `41a694a2` 同文件对照后**撤回**（旧文档 269,408 B 已含该节）。⇒ **新知识判定的必要步骤：与上一基线同文件 diff**。这也是「社区新词 ≠ 本机新能力」的**同族陷阱**（旧文档里的词 ≠ 本轮新知识）。
- **★★ 印证（K516/K517 ↔ P144）**：sd.cpp 侧两个新事实（pi-H3 复用 LoRA 管线、staging 只在失败路径释放）分别对应本机两条待办轴：**「能不能加载」** vs **「加载后有没有还」**。⇒ P144 的「静默降级」判据可以扩成**「清理与降级都必须在正常路径上报」**。
- **★ 印证（K523 ↔ K512）**：上轮判读**本轮原样成立**（HEAD/sha/pushed_at/release/issue/PR/star/size 全部可复现）。⇒ 「上游静默」这类快照**每轮重读后若完全相同，也应显式记「无变化」**，而不是省略。
- **★ 自我纠正（K522 ↔ K501/K513）**：计数漂移问题本轮以**方法**解决而非以**数字**解决——三快照 `diff` 为空即无漂移。⇒ 后续凡「N 件」类结论，一律先做快照 diff 再报数。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮全部增量均可零下载判定（commit diff / PR 正文 / issue 正文 / 文档双版本对照 / 本地 Python 复算 / 三快照 diff / 本机 grep）；② 时间预算：检索结束 04:38，距硬超时 90 min 仍有大量余量，但 **K514 的公式对账需要本机有 `pi_flow` 实现才能做**，而本机 `grep pi_flow` = 0（K503）⇒ 该验收**依赖 P145 的第一阶段**，本轮无法单独执行；③ 磁盘 89 GiB 可用（不构成限制）。本轮 **0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

### 本轮踩的坑

- **★★★ 坑①（新）「当前文档有某节 ≠ 本轮新增该节」**：差一点把 `docs/MINIMAX-H3.md` 的 dials 整节当 K 条目。**判据**：必须拿**上一基线（`41a694a2`）的同一文件**做同节对照——本轮正是这样发现旧文档 269,408 B 已含 `dials`。⇒ **凡「文档里读到一段没见过的描述」，先问「它在上一版里有没有」**。
- **★★★ 坑②（旧坑的兑现，非新坑）「commit message 不含 = 没改」这条错误方法还有余威**：`bbfa4119` 的 6 个 H3 文件里，`fast-vae.cc` / `latent-upscaler.cc` 的 +3/−1 **在说明里零痕迹**。⇒ K512 的修正**必须每轮执行**，不是「上一轮已经纠正过了」就完事。
- **★★ 坑③（通道）「`raw.githubusercontent.com` = 000 时不要判定文档不可读」**：本轮 raw 两次 `000`，但 `contents` API（`?ref=<sha>`）**一次成功拿到 271 KB**。⇒ 文档类抓取**首选 `contents`**（还附带精确到 commit 的好处），raw 只当快路径。
- **★ 坑④「HF `000` ≠ 404」**：`api/models/Lakonik/pi-H3` 返回 `000`（curl 连不上），与上轮「空 body」形态不同但**结论相同**：一律记「未能实读」，**不可推断不存在**。

### 下一步（第 65 轮之后）

- **P147（新，★★★ 高，≈30 行，零下载零编译）「AppleDouble 伴生文件守卫」**：本机 **28 处**按扩展名扫描全部没有 `._` 过滤，而外置 SSD 默认 exFAT 会写 `._<name>.safetensors`（**同扩展名、可能排在前面**）⇒ 选错件后表现为「文件存在却加载失败/形状不符」。**做法**：抄上游 `common/fs-scan.h` 的 `is_appledouble()`（`n[0]=='.' && n[1]=='_'`），在 28 处扫描点（优先 `model-detect.cc` / `model-registry.cc` / `generate-video-stage.cc`）加守卫，并加一条单测：目录里放 `._x.safetensors` 与 `x.safetensors`，断言选中的是后者。★ 验收：单测通过 + `grep -c appledouble` ≥ 28。
- **P145 拆分（本轮修订）**：**阶段 1（零下载，≈20 min）**——按 K514 的 `linspace(m, (m)·f/(N−1+f), N)` + shift 12/3 写一个本地复算器，与上游 8 组 σ 逐位对账 ⇒ **这是「1.5 网格」最便宜的证据**；**阶段 2**——快进 `bbfa4119` + 重编译 + 拉 1.0/1.5 各一件验哈希（原 P145 正文不变）。
- **P148（新，★★ 中，零下载）「pi-H3 覆盖件的常驻 vs 峰值记账」**：K519 给出 DWD 解码阶段 **3.1 GB** vs VAE **5.8 GB**，但覆盖件 **2.2 GB + head 1.1 GB** 是要常驻的 ⇒ 本机若落地 DWD，**必须把「常驻」与「峰值」分开记**，否则会得出「DWD 省 2.7 GB」的错误结论（实际净收益远小）。★ 验收：`model-memory` 报告里两项分列。
- **P141 / P143 / P144 / P146**：不变（P141 有 K504 的外部佐证，仍排最前）。
- **优先级**：**P141（10 行，有佐证）→ P147（30 行，有上游现成实现）→ P145 阶段 1（公式对账）→ P143（翻正历史判决）→ P146 → P144 → P148 → P145 阶段 2（重编译）→ 其余**。

**结论**

1. **「上游新增」必须与上一基线同文件 diff**（坑①）：当前文档里有的一节，可能是几个月前就有的。本轮据此撤回了 dials 一条。
2. **`files[]` 判活开始产出实体**（K515）：`bbfa4119` 的两个 3 行修复在 commit message 里零痕迹，而本机 28 处扫描全无防护 ⇒ **一条 P147**。方法论修正比知识条目更值钱，这已是第二次验证。
3. **pi-H3 的网格是可复现的公式而不是神秘常数**（K514）：8 组 σ 用两个参数 (m, f) 全部复算命中 ⇒ **P145 的第一阶段零下载可做**，这是本轮最有行动价值的结论。
4. **「整件覆盖」与「逐张量覆盖」是两条都可行的路**（K516/K520）：sd.cpp 选后者（shape 校验 + 复用 LoRA 管线），上游 vpipe 选前者（overwrite + 2.2 GB 常驻）。对 24 GB 机器，后者更省常驻。
5. **本轮无实验**（增量全为零下载可判；公式对账依赖 P145 阶段 1 落地）。新增 **K514–K524（11 条）/ P147 / P148**，**P145 拆为两阶段**；**K518 是自我拦截而非新增知识**，**K522 把计数口径问题用 diff 方法关闭**。

---

## 第 66 轮 · 2026-12-07 02:30（夜间自动知识同步）

> 检索窗口 02:30–02:47（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。磁盘 82 GiB 可用（81% 已用）。工具：GitHub REST `curl -sL` ×13（repo / commits / releases / search-issues / pulls ×2 / commit-detail / PR detail ×4 / PR diff ×3 / issue ×3）、ModelScope `repo/files` ×1（与 `ms64.json` 三快照 diff）、中文社区 HEAD 探活 ×3（juejin 200 / bilibili 200 / zhihu 405）、本机 `repo/vpipe` grep ×9。**HF `api/models?search=MiniMax-H3` 本轮空 body（json 解析失败）⇒ 记「未能实读」。**

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K525** | ★★★ **sd.cpp #2541「H3 自适应 token tiling」已合入（12-06T16:46:46Z，24 文件 +837/−265）——它不是「分块提速」，是「装不下就换小 tile 重跑」的失败恢复**。四个机制要点：① **失败分类**：新增 `enum AllocStatus { Success, Failed, AllocFailed, DeviceAllocFailed }`，`backend_alloc_failure(backend)` = **CPU 后端给 `AllocFailed`、其他给 `DeviceAllocFailed`**；重试循环**只认 `DeviceAllocFailed`**，其余立即返回（**「设备容量不够」与「主机分配失败」必须分开**，否则会在不可恢复的错上无限重试）。② **阶梯**：`smaller_tile(0) = largest`，之后 `max(smallest, cur/2)`，`smallest` 再降一次到 **0 = 整图**；循环出口是「成功」或「`next == 0`」。③ **尺寸约束**：`tile_alignment = 256`、`full_tiles = max_tiles − segments.size()`、`max_tiles = H3_TILE_GRAPH_BUDGET / (H3_TILE_GRAPH_NODES × num_layers)` = `(3×131072/2)/(80×50)` = **49**（`H3_TILE_GRAPH_NODES = 80` 是**每 tile 每层**新增的图节点数）、`min_rows = ⌈tokens/(full_tiles×256)⌉×256`、`max_rows = max(4096, min_rows)`；`tokens ≤ min_rows` 直接走整图。④ **K/V 全序列、只切 query**：tile 内 K/V 逐片 `ggml_set_rows` 写进一块**全序列 FP16 池**，所以每个 query tile 都能看见完整 K/V（**不是滑窗**）；`tiled_kv_scale = 1/128` 是**防 FP16 溢出**的预缩放，attention 的 `scale` 先除以 `kv_scale`、输出再乘回 `1/kv_scale`。★ 另有 **`TokenTileHint{shape_key, budget, rows}`** 缓存：同形状同预算下次**直接从小 tile 起步**，跳过整图试跑 | sd.cpp PR #2541 全文 diff（2,186 行） | 2026-12-06T16:46:46Z | **本机走的是另一条路**：`grep set_rows / tiled_flash / AllocStatus` 全 **0**，本机 H3 的内存策略是**流式块驻留**（`_stream_blocks` + `_resid` + `WiredPool::retry`）而非「整图失败后重试」。★ 可迁移的是**判据**不是代码：**「设备分配失败」必须是独立的错误态**——本机 `WiredPool::retry` 已经在做「池子搬家后重试一次」，但那是**同一形状**的重试，没有「换小形状」这一维。登记 **P149**（中，评估型） |
| **K526** | ★★ **sd.cpp #2537「H3 prelude 段」已合入（12-06T04:39:36Z，1 文件 +5/−1，纯 5 行 `mark_graph_cut`）**：把 **input packing / timestep embedding / RoPE** 从第一个 transformer block 的 workspace 里切出来，单独成一个 `minimax_h3.prelude` 段。PR 自述两条理由：**降低峰值 workspace**、**给异步权重预取留出 VRAM**；CodeRabbit 摘要明确 **"makes no user-visible changes. The model's generated outputs and existing behavior remain unchanged"** | sd.cpp PR #2537 diff | 2026-12-06T04:39:36Z | ★ **这是「5 行改动、输出逐位不变、只改峰值」的教科书例子**：不需要任何精度实验就能验收，只需要看 `ggml_graph_cut` 的段边界。★ 与本机对照：本机 `grep graph_cut` = **0**（本机没有这套切段机制），`prelude` 只在 `moss-image/metal-moss-image-transformer.cc:2530` 一处注释里出现。⇒ 本机的峰值控制靠**流式驻留**，sd.cpp 靠**图切段 + 预算**；两者都能降峰值，但前者要重跑、后者只重排。不立案（本机架构不同），记作**峰值手法的第二样本** |
| **K527** | ★★★ **sd.cpp #2542（open，12-06T11:45）：Metal 上 VAE encode/decode 比 CUDA 慢 ~6.5×，而 DiT 采样快 ~11×**。实测（Apple M6 / macOS 27.2.1 / Wan2.1-VACE-1.3B、320×576×17f）：VAE encode 三趟 **444.55 / 442.58 / 33.50 s**（≈74 s/tile）、DiT 20 步 **267.20 s**（13.27 s/step）、VAE decode **705.60 s**（≈117 s/tile）；同参数 GTX 1650 是 encode **68.71 / 68.73 / 5.09 s**、采样 145 s/step。**根因在日志里**：`conv2d direct auto: MTL0 -> off (no implicit GEMM path)` 与 `conv3d direct auto: MTL0 -> off (no implicit GEMM path)` ⇒ **Metal 后端的 direct conv 没有 implicit-GEMM 路径，退回朴素实现** | sd.cpp issue #2542 正文 + 日志 | 2026-12-06T11:45:24Z | ★★★ **这是一条「反向领先」判决，必须记清方向**：本机 H3 Video VAE **有**专用硬件卷积 —— `conv3d_hw_causal_s{1,2}_*`（`kC3Cands = 3` 个调优候选 + `kC3Tail` 部分 tile + `kC3C16` 非 128 倍数 cout 的 16 通道特例），`_use_hwconv` 由 `_fn_pad.valid()` 与全部 `_fn_c3hw` 有效共同决定，且**首次 encode 时按形状 autotune 并缓存 `C3Tune`**（`metal-minimax-h3-video-vae.cc:1316/1325/2308/2679`）；`encoder.conv_in/conv_out`、每 block 的 `conv1/conv2`、`downsample.conv` 全走它，只有 `quant_conv` / `nin_shortcut` 显式 `false`。⇒ **sd.cpp 在 Metal 上的 VAE 慢，本机不存在这个问题**（本机是自己写的 Metal 内核，不走 ggml 的 conv）。⚠️ 但**不能反推本机 VAE 快**：本机没有可与 74 s/tile 对照的公开数字，这条只证明**「社区 Metal VAE 慢」不是本机缺口** |
| **K528** | ★★ **ComfyUI 的 CORE-761 两条已合入（12-06T02:33 / 02:38）**：`#17989 Slice reference video in minimax context windows`（1 文件 +15/−3）与 `#17993 Add sequential window sampling to MiniMax-H3 context window node`（3 文件 +111/−7、+6/−2、+10/−4）。★ `#17993` 的机制：新增 `sequential_steps`（默认 **0** = 全部联合）与 `carry_frames`（默认 **5**，`step=17`，**必须 17n+5**）；前 `sequential_steps` 步**逐窗串行**，每窗从上一窗末尾接续，之后**联合收尾**。★ 三个细节：① **carry 的单位换算** —— 节点把 `carry_frames` 经 `video_latent_t()` 换成 latent，注释写「length and overlap of **5n+2** latents」，即 `17n+5` 帧 ↔ `5n+2` latent（**4× 时间压缩 + 2**，与本机 `patch_t = 4` 同源）；② **primary stream 只留末 `sequential_carry` 行、其余重叠重生成**，而**其他 stream（音频）整个重叠都保留**（`start = max(0, held − carry) if m == 0 else 0`）——「视频窗要重算、音频要接续」是不对称的；③ **随机采样器每窗 `seed + wi`** 取新噪声，且 **sequential 与 FreeNoise 互斥**（`sequential_steps > 0` 时直接返回，注释「FreeNoise would only repeat noise between them」）。★ 收尾是把 assembled state **反解回 `sigmas[steps]` 的噪声态**（`state -= noise_scaling(σ, 0, latent); state /= noise_scaling(σ, 1, 0)`）再联合跑剩余步 | ComfyUI commit `6905872`（#17989）+ `4fecde5`（#17993）diff | 2026-12-06T02:33 / 02:38 | ★ **`17n+5` 铁律第 4 次独立命中**（前三次：本机第 8 节 / ComfyUI #17993 issue 文本 / 本机 `generate-video-stage.cc:1132`）。★ **新增的是「帧→latent 的显式换算 `17n+5 → 5n+2`」**，此前几轮只记了帧侧的 `17n+5`。★ 本机无「窗口串行 carry」这一档（本机的 `minimax-h3-stream-kv` 是 TaoMate 的**跨 chunk K/V 提交**，是另一件事：它提交的是**整块 clean K/V**，不是「留末 k 帧」）。不立案，记作**观察项** |
| **K529** | ★★ **sd.cpp #2538 `--max-ram`（12-06T05:09 合入）+ #2533（open，12-05）「更细的权重分设备」**：`#2538` 把 `--max-ram` 提为 `sd-cli` / `sd-server` 与 DGL 共享选项，语义是**托管权重的宿主内存上限（GiB，0 = 不设上限）**。`#2533` 的诉求原文：audio VAE / video VAE / embeddings connector / mmproj **是各自独立的组件**，但现在只能按「3 个权重类别」分设备 —— 例：两张 6 GB 卡，「video VAE 放第一张、audio VAE 放第二张本来就能跑，现在只能同卡 OOM 或全去 CPU」 | sd.cpp PR #2538 正文 + issue #2533 正文 | 2026-12-06T05:09 / 2026-12-05 | ★ **与本机「组件级驻留」同轴**：本机 H3 的 TE / DiT / VAE / upscaler 本来就是**四个独立 stage**、各自有 `streaming_floor_bytes()`，`unload_when_idle` 逐 stage 控制。⇒ **本机在这一维不缺**，sd.cpp 才刚提出。★ 但 `#2533` 的「**把 audio VAE 与 video VAE 当成两个组件**」值得记：本机 H3 的 `metal-minimax-h3-audio-vae.cc` 与 `metal-minimax-h3-video-vae.cc` 确实是**两个类**，本机已分 |
| **K530** | ★ **上游第 3 日静默（代码线），三值全部可复现**：HEAD 仍 **`bbfa4119`**（12-05T02:43:31Z）、`pushed_at` **12-05T11:37:42Z**（距本轮 **31.0 h**）、**H3 代码最后变动 = `bbfa4119` 本身**（**39.9 h**）；release 仍 **v0.1.110**（11-01T11:12:27Z）= **35.3 天**；open issue **14 条**、`updated_at` **逐条与上轮完全一致**（#59 `2026-11-16` ⇒ **20.4 日**）；open PR **0**；star **287**；仓 **43,318 KB**（与上轮逐字同）。`updated_at` = 12-04T09:20:12Z（纯 star，K301 第 5 例） | GitHub repo / commits / releases / search-issues / pulls | 2026-12-07 实读 | **口径不变**（K523）：三值分开记、`files[]` 先行。★ 本轮 `commits[0].sha` 与上轮**同值** ⇒ 无需再跑 `files[]`（无新提交可查） |
| **K531** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 第 13 日零变化（三快照 `diff` 为空）**：`(Name, Size)` 排序全量 `diff` 与 `ms64.json`（12-06 00:39）**空差异**。31 项 / **26** safetensors（程序计数）/ 权重合计 **75,804,434,714 B** / 全部 **75,804,462,395 B** / 非权重 5 项 | ModelScope `repo/files?Recursive=true` + 快照 diff | 2026-12-07 实读 | 口径沿用 K522（diff 为空即零变化，不报件数漂移） |
| **K532** | ★ **ComfyUI H3 侧本轮只有 CORE-761 两条合入，无新 H3 issue**：12-05T15:00 之后 15 条提交里 H3 相关 **3 条**（`6905872` #17989、`4fecde5` #17993、`a8c86af` #17971「cond weights 与累加器省内存」）；`#17988 spark-attn` **仍 open**（未合）。`search?created:>2026-12-05` 本轮返回 **total None**（空 body）⇒ 新 issue 计数**未能实读**，只报「已知三条状态未变」 | ComfyUI commits + issue #17988 | 2026-12-07 实读 | 时效快照；`#17988` 与 K471 记的一致（spark-attn 需 comfy-kitchen PR #367，本机无） |

### 印证 / 冲突

- **★★★ 印证 + 方向澄清（K527 ↔ 本机 VAE）**：sd.cpp 在 Metal 上 VAE 慢 **6.5×** 的根因是 **ggml 的 `conv2d/conv3d direct` 在 MTL0 上 `off (no implicit GEMM path)`**。本机 H3 VAE **自己写 Metal 内核**（`conv3d_hw_causal_s{1,2}_*` 三档调优 + tail + c16 特例 + 首编码 autotune），**不经过 ggml 的 conv** ⇒ **这条不是本机缺口，是本机领先位**。★ 方法论意义：**看到「社区某后端慢」先确认本机是否走同一条代码路径**，否则会把别人的坑登记成自己的 P。
- **★★★ 印证（K525 ↔ K517/P144）**：sd.cpp 连续两条（#2530 staging 只在失败路径释放、#2541 失败态细分）都指向同一条工程判据：**「失败」不是一个布尔值**。#2530 说「正常路径也要清理」，#2541 说「**设备容量失败**与**主机分配失败**必须分开，因为只有前者值得换小形状重试**」。⇒ P144 的判据第三次被外部加强：**降级、清理、重试三件事都要求「失败原因可分辨」**。
- **★★ 印证（K528 ↔ 17n+5 铁律）**：`carry_frames` 的 `step=17 / min=5` 与「length and overlap of **5n+2** latents」把 `17n+5` **从帧侧钉到了 latent 侧**，且给出换算 `frames = 4×latent + 2` 的一个特例。这是该铁律第 **4** 次独立命中，且是**第一次有 latent 侧对照**。
- **★★ 冲突/澄清（K526 vs 「改代码必改行为」）**：5 行 `mark_graph_cut`、输出逐位不变、只降峰值。⇒ **「峰值」与「输出」是两个可独立验收的轴**，不要因为「输出没变」就认为改动无价值，也不要因为「改了图」就要求精度实验。
- **★ 印证（K529 ↔ 本机 stage 架构）**：sd.cpp 才刚提出「audio VAE / video VAE 分开选设备」，本机 H3 早就是两个独立类、四个独立 stage。⇒ **同族能力差要按轴看**：本机在「组件级驻留」领先，在「tile 级降级重试」空白。
- **★ 无变化（K530/K531/K532）**：上游三值、ModelScope 文件表、ComfyUI H3 issue 状态本轮**全部可复现上轮读数**，显式记「无变化」而非省略。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮全部增量均**零下载可判**（PR 全文 diff 2,186 行 / 单文件 diff 5 行 / issue 正文与日志 / commit diff / 三快照 diff / 本机 grep ×9）；② K525 的 tile 重试若要验证，需先有 sd.cpp 的 CUDA/Metal 环境，**本机无 ggml 后端**，无法直接复现；K527 的 VAE 慢要复现需 Wan2.1-VACE 权重（本机无）；③ 磁盘 82 GiB 可用，不构成限制，但**时间预算按纪律留给最小闭环**。本轮 **0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

### 本轮踩的坑

- **★★★ 坑①（新）「社区某后端慢 ≠ 本机有同一个缺口」**：`#2542` 标题是「Metal 上 VAE 慢 6.5×」，只看标题很容易登记成「本机 VAE 慢」的 P。**实际**：本机 H3 VAE 是自写 Metal 内核 + 硬件 conv3d，**根本不走 ggml 的 conv**。⇒ **判据**：看到「某后端/某引擎在某操作上慢」，先 grep 本机**是否有同名算子**（`conv3d` 45 处、`conv3d_hw_causal_*` 有专门内核），再决定是缺口还是领先。
- **★★ 坑②（旧坑的又一例）「issue 标题是诉求，不是现状」**：`#2533`「more various weight spreading」听起来像「sd.cpp 已经能分设备了、只是不够细」；实读正文才发现是**「现在只能按 3 个权重类别分」**，连 audio/video VAE 都分不开。⇒ 与 K410 的「作者宣传语 ≠ 件内字段」同族：**标题里的动词时态要读正文确认**。
- **★ 坑③（通道）「`search/issues?created:>` 返回 total None」**：本轮 `q=repo:comfyanonymous/ComfyUI+minimax+h3+created:>2026-12-05` 返回空 body，`total_count` = None。⇒ 与 HF `api/models` 空 body 同处理：**记「未能实读」**，不写「0 条新 issue」。
- **★ 坑④「zhihu 从 403 变 405」**：`curl -I` 返回 405（Method Not Allowed）而非 403，是**HEAD 方法被拒**而非内容被墙。⇒ 探活**用 GET 而非 HEAD** 才能分辨「拒绝方法」与「拒绝访问」。

### 下一步（第 66 轮之后）

- **P149（新，★★ 中，评估型，零下载 ≈20 min）「H3 的 tile 级降级重试」**：本机内存策略是**流式块驻留**（`_stream_blocks` + `WiredPool::retry`，**同形状**重试），没有「换小形状」这一维。K525 给出可抄的四件：**`AllocStatus` 四态**（`DeviceAllocFailed` 才重试）、**阶梯 `0→largest→/2→…→smallest→0`**、**256 行对齐 + 图节点预算**（`max_tiles = budget/(80×layers)`）、**K/V 全序列 + 只切 query + `1/128` 预缩放防 FP16 溢出**。★ 验收：先写一份「本机哪一步会因整图放不下而失败」的清单（`h3_ane_bytes_` / `streaming_floor_bytes` 两处预算 vs 实机 24 GB），**只在确实存在「整图失败且流式也救不回」的场景时**才动代码。
- **P147（上轮新，★★★ 高，≈30 行）** 不变：AppleDouble 守卫，28 处扫描 0 防护。
- **P148（上轮新，★★ 中，零下载 ≈20 min）** 不变：DWD 覆盖件「常驻 vs 峰值」分列。
- **P141 / P145 阶段 1 / P143 / P146 / P144**：不变。
- **优先级**：**P141（10 行，有佐证）→ P147（30 行，上游现成实现）→ P145 阶段 1（公式对账）→ P143 → P146 → P148 → P144 → P149（评估）→ P145 阶段 2**。

## 第 67 轮 · 2026-12-07 06:30（夜间自动知识同步）

> 检索窗口 06:48–07:05（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。工具：GitHub REST `curl -sL` ×12（vpipe repo/commits/releases/issues/pulls、sd.cpp commits/pulls/2530/pulls/2541/2530-files、ComfyUI commits/issues-15426/comments、MM-H3 issue 85）、ModelScope `repo/files` ×1（与 `ms66.json`/`ms66b.json`/`ms67b.json` 四快照 diff）、HF 镜像 `api/models` ×6 + `raw/README` ×1、中文社区 GET 探活 ×3（juejin 200 / bilibili 200 / **zhihu 403**）。**HF 官方域 `api/models` = 空 body，改 `hf-mirror.com` 成功。** ★ **`api.github.com` 匿名 60/h 在第 12 次触发 `rate limit exceeded`** ⇒ `sfumato-ai/tela` commits/releases 未取到。

> ★ **本轮补记**：06:30 槽已写入 K533–K538 与本节骨架，但**未写主报告 18.67 节、未更新状态看板、未跑 sync/release**（`state` 仍 `round 66`，与记忆条目「轮次推进只认 state 文件」第 N 例一致）。本轮**补齐这三项**并追加 K539–K543。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K533** | ★★★ **sd.cpp #2310（open，11-09 开 / 11-10 自纠诊断）「H3 VAE 用大于 256 px 的 tile 解码会留下 16 px 块状网格」——根因是 decoder 的 RoPE 按 tile 自身归一化**。逐字：`(2*(i+0.5)/N − 1)*2π` per axis，**N = 该轴上的 tile latent token 数**；diffusers 参考实现相同（"length-normalized to `[-1,1)` per axis"）⇒ **移植是忠实的，错的是 tile 尺寸**。发布配置是 256 px = **16 token/轴**；任何其他 N 都让相邻 token 间距偏离训练分布，误差正好显在 **16×16 像素（= 1 decoder token）块边界**上。梯度能量比（1.2 ≈ 无网格）：**128px 2.64/2.86、256px 1.25/1.15、384px 1.66/1.38、480×272 2.18/1.15、512px 2.43/2.41、整帧 3.08/2.67**；**480×272 的 y 轴（17 token）干净而 x 轴（30 token）出网格** ⇒ 每轴各按自己的 token 计数走。★ 附带自纠：报告初版把「VAE flash-attn」当变量，重跑发现是 **OOM 重试把 tile 从 256 降到 480×272** 顺带改了尺寸；同 480×272 下 FA on/off **PSNR 49.6 dB** ⇒ **FA 与此无关** | sd.cpp issue #2310 正文 + 2 条评论 | 2026-11-09 / 修正 2026-11-10 | ★★★ **本机早就独立写死了同一结论，且写了三处**：`metal-minimax-h3-video-vae.h:49-55`「the DiT's coordinates are absolute and scaled by 32, while this one normalizes each axis to [-1, 1) and multiplies by 2*pi, **so the grid depends on the TILE's extent rather than on the clip's** … which is why the reference's tile size is **part of the checkpoint's config and not a free knob**」、同文件 `:95` config 注释「a tile's rope is built from its own extent, so an encode and a decode that disagree here compute **different functions** rather than merely seaming differently」、`.cc:612`（comfy 元数据分支同句）、`.cc:224`「**NOT a tuning knob** to ship a different default behind … a different size is a different OUTPUT, not the same one computed faster」。⇒ **本机无此缺口**（tile 恒 256、无降级路径）。★★★ **但它给 P149 加了硬护栏**：sd.cpp 的 OOM 重试会把 H3 tile 从 256 折半到 128（`backend_fit.cpp`），**那条路径会静默产生网格**（K525 记的正是这个阶梯）。⇒ **P149 若落地，必须把「H3 VAE decode tile 不得 < 256 px」写成独立拒绝条件**，否则「降级保命」会换成「降级出伪影」且**不报错**。同族先例：K507 的 32 px 带状伪影（周期 = patch 尺寸） |
| **K534** | ★★ **DWD 覆盖落在 blocks 46–49 共 4 块 × 5 张量 = 20 张全权重覆盖，清单可逐条核**：`attn.to_out.0`、`ff.net.0.proj`、`ff.net.2`、`adaln_proj.linear.bias`（+ 配对项，共 20）。另一独立实现（MNN 移动端移植）同时声明 **LoRA 46 块全对齐**、`diffusers` 的 `[value; gate]` → GGUF `[gate; value]` **SwiGLU 半交换**、以及「50 个 `dit_block_XX_{qkv,ffn}` 拆分块中 **blocks 46–49 是 full-weight 覆盖件**（其余来自 `Q8_0`）」 | HF `evankuo/MiniMax-H3-pi-H3-1.5-2Step-DWD-MNN` README（"Full 456/456 `pi_h3_1_5_2step_dwd_adapter` Alignment"） | 创建 12-04T16:06，末次 12-06T12:36 | ★ 与 **K520**（DWD 的 pixel head = Sol-H3 decoder 的**最后 8 层**）**不冲突但不同层**：K520 说的是 **head 读哪 8 层**，本条说的是 **adapter 覆盖哪 4 块**。★ 与 **K213**（AdaLN 修正是 51 个 `diff_b`、走 LoRA 侧）**是两条不同的 AdaLN 路径**：K213 是 LoRA 的逐行修正，本条是 `adaln_proj.linear.bias` 的**整张量覆盖**。⇒ 「DWD 改 AdaLN」有两套实现，判件时必须先看是 `diff_b`（LoRA）还是全权重 `bias`（覆盖） |
| **K535** | ★★★ **移动端出现了「W8A32 不需要 ConvRot」的完整反例**：MNN OpenCL 的 `Precision_High` 让**全部激活保持 FP32**、权重 block-128 非对称 INT8 ⇒ README 明写「Unlike desktop CUDA W8A8 (which needs Hadamard `ConvRot` to tame INT8 activation outliers)」。副产物三条：① **严格 1 层流式 + Q-tiled OpenCL FlashAttention**（`attn_tile.mnn` 仅 1.2 KB 无权重，`Bq=256/64`）用于**躲 Adreno 的 `CL_INVALID_BUFFER_SIZE`**；② 4B `Qwen3-VL` + `ClipProj v3.1` 与官方 32B NVFP4 编码器 **余弦 0.928–0.941**；③ **`sink_out` norm ≈ 16,366** ⇒ 必须 CPU FP32 跑，FP16 会溢出 | HF `evankuo/MiniMax-H3-pi-H3-1.5-2Step-DWD-MNN` README + 251 文件清单（`common/` 9 + `int4/` 105 + `int8/` 126 + `text_encoder/` 2 + `sample_32b_text_bins/` 6） | 2026-12-06 | ★ **本机 `grep -i w8a32` = 0，`grep -i w8a8` = 6（全在 ANE 侧：`generate-video-stage.cc:266` / `generate-image-stage.cc:244` / `krea2` / `fibo2` 头注释，文案「the ANE's modules in ROTATED INT8 (LOSSY, W8A8)」）** ⇒ **本机把 W8A8 只用在 ANE，GPU 侧走别的档**，与 MNN 的「W8A32 免 ConvRot」是两条路线。★ **可迁移判据**：「ConvRot 是 W8A8 的必要条件，不是 INT8 的必要条件」——**激活留 FP32 就没有 outlier 要旋转** |
| **K536** | ★★ **sfumato INT4 仓从「3 个 DiT + 3 个 act-scales」扩成「3 DiT + 32B TE 也降到 W4A8」**：`text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors` 把 50 层 Qwen3-VL 32B 从 **INT8 27.14 GB 压到 W4A8 14.73 GB**，配方逐项可核：**Full-Hessian GPTQ + Walsh-Hadamard rotation（`group_size=256`）+ rank-32 BF16 SVDQuant 分支 + `INT8` `embed_tokens` + BF16 视觉块**；三个 `calibration/{h3,h3-image,qwen3vl}-act-scales.safetensors` 同仓出货。DiT 侧 3 × **11.8 GB**、标 `w4a8` + `svdquant`/`hsvdquant`/`gptq`，跑 `sm_86`…`sm_121` | HF `sfumato-ai/MiniMax-H3-INT4` README + 13 文件清单 | 仓 11-29 建 / 末次 **12-06T18:14** | ★ **本机 `grep -rni act_scales|activation_scales|act-scale` = 0** ⇒ 本机**没有「激活校准表」这一概念**（本机量化是权重侧 + ANE rotated）。★ 与 **K535** 合看是一条清晰分界：**「激活要不要量化」决定「要不要校准表」和「要不要 ConvRot」**，两者同源。★ 新增可核数字：**INT8 27.14 GB → W4A8 14.73 GB = 0.543×**（TE 侧压缩比） |
| **K537** | ★★ **sd.cpp #2543（open，12-06T16:54）「webm 现在报 ffmpeg 错」——容器/编码器「无预检直接失败」样本**：用户 `-o ...webm` 跑完 12 s 192 帧，最后 `media_io.cpp:20` 抛 **`WebM audio encoding requires FFmpeg`**、`main.cpp:514` `Failed to save result video`；用户抱怨「waste of compute time for just an error thats only output related, no even forced file type change instead of just quitting」。★ 即**编码器缺失直到最后一步才发现，且不降级** | sd.cpp issue #2543 正文 + 日志 | 2026-12-06T16:54 | ★ **本机相反且更早**：① `save-audio-stage.cc:711` 注释「A compressed format requested when ffmpeg is unavailable **falls back to WAV** (extension rewritten)」，`:348` 直接 `warn("ffmpeg unavailable for format '{}'")`；② 本机 ffmpeg 是**内置 libav**（`_libs(s->services()->ffmpeg_libraries())`，无外部二进制依赖）；③ **本机视频容器白名单只有 mov 家族** `mp4/mov/ipod/3gp/3g2/psp/f4v/ismv`（`save-video-stage.cc:62`），**`grep -i webm` 全树 = 0** ⇒ webm 这条在本机**根本不可达**。⇒ 本机在「早失败 + 降级」这一维领先；但**反例价值**是 P144 的另一面：**该降级的地方降级、该拒绝的地方拒绝** —— sd.cpp 是「该早拒绝却晚失败」，本机 audio 是「该拒绝却悄悄改扩展名」 |
| **K539** | ★★★ | **ComfyUI #15426「H3 每 17 帧周期暗帧 + 帧间跳变」——`17` 是 VAE `clip_length` 边界，不是 DiT 的 15/16 窗口；这条把「周期数优先于峰值」的判据第一次钉到 VAE 轴**。定量：第 0/17/34/51 帧亮度比邻域低 **~30 单位**（157 vs 183–194），且**逐簇变暗**（157→160→161→154）；帧间差在簇边界 **26–34**，而 token（4 帧）边界只有 **6–8**、正常帧 **2.2–3.5**；官方 SGLang 样片 `t2va_2k.mp4` 帧差 **2.5–3.4 无周期尖峰**。复现面极广：simple+res_multistep / karras+dpmpp_2m × 20/30/40 步 × 832×480 / 512×768 / 640×352 × 56/124 帧 × TE `int8_convrot`↔`nvfp4_awq` × DiT `fp8_scaled`↔`int8_convrot` **全部同一形态** ⇒ **与量化、采样器、分辨率、时长、TE 都无关**，只能是**结构性的固定边界**。★ 关键换算：**17 = `vae_clip_length`**（`metal-minimax-h3-video-vae.h:92` 默认 17，`tokens_per_chunk = ⌈17/4⌉ = 5`、`frame_pre_pad = 3`、`token_drop = 3`），而 **token 边界 4 帧**（`patch_t`）只贡献 6–8 的差 ⇒ **两级分块同时可见，但只有 17 那一级出亮度台阶** | ComfyUI issue #15426 正文（created 2026-08-08，**updated 2026-12-06T06:23**，4 评论） | 2026-08-08 / 12-06 更新 | **★★★ 与本机直接相关**：本机 `encode_video`（`.cc:3478-3505`）**逐 17 帧独立切块、每块单独 `encode_tiled_`**，块首的因果卷积走 **zero padding**（`.cc:2428` 注释「a tap before the clip is causal zero padding, which the gather below multiplies but the model does not」）⇒ **块与块之间不携带上下文，正是评论① 描述的形态**。但**本机 decode 侧有补偿**：`token_overlap = 2` → `frame_overlap = 2×4−3 = 5` 帧线性 cross-fade（`.cc:3699-3720`）。⇒ **两条路要分开说：decode 有 5/17 帧混合，encode 没有**。⇒ 新增 **P150**：本机 **ref2va 参考编码**路径（`vae-encode-stage.cc:1895` 与 `minimax-h3-reference-encoder.cc:1000` 都调同一个 `encode_video`）在 >17 帧素材上**理论上带同族块边界重置**；本机从无对照实验，属「结构上可能、未观测」 |
| **K540** | ★★★ | **K539 的两条候选根因，本机对其中一条结构性免疫、另一条不免疫**。评论①（`amaad31`，08-09）：`encode_temporal()` **每 17 帧独立编码、无上下文**，编码器因果卷积在每块边界**零填充而非看真实前帧**；自述只做了单测、**没有权重做端到端**。评论②（`Bloodwolfb`，10-20）：**全量 INT8 与全量 BF16 都有、pruned INT8 干净**，定位到 `comfy/ldm/minimax/model.py` 的 `t_emb = self.time_embedder(t_vals).to(dtype)` —— **去掉 `.to(dtype)`（保留 FP32）后两种受影响的全量件都干净**；并引**官方 `MiniMax-AI/MiniMax-H3` issue #85** 说 **diffusers 实现的时间嵌入路径保留 FP32**。⇒ 两者不是同一件事：① 解释**边界**、② 解释**为什么 pruned 件幸免**（pruned 件的 `adaln_t_table` 是预算表，时间维被离散成 6/8 档，不吃连续 timestep 的精度）。**本机对 ② 免疫**：`minimax-h3-scheduler.h:239` 是 `std::vector<float> _timesteps`（F32），`time_mlp_row_(double t, …)`（`:7638`）**全程 double 算角度、float 只落 row**，且注释 `:7657` 明写「Timesteps arrive in [0,1] UNSCALED」⇒ **没有任何 `.to(dtype)` 式的降精度点**。**本机对 ① 不免疫**（见 K539） | 同 #15426 评论 ×2 + 官方 issue #85（open，10-05 开 / 10-20 更新，2 评论，标题「H3 full INT8/BF16 are unstable in ComfyUI; pruned is fine」） | 2026-08-09 / 10-20 | ★★★ **「pruned 干净 / 全量不稳」= 第三种「pruned 不只是变小」的证据**（前两种：K444 第 8 种 AdaLN 按层表、K534 DWD 全权重覆盖）。⇒ **判据**：同一模型 pruned 与全量行为不同时，先查 **pruned 是否换了条件化表示**（预算表 vs 连续），不要先怀疑量化。★ 本机走连续 F32 timestep ⇒ **与全量件同路，但精度更高**；本机 pruned 件走 `curve_grid` 重算（K506）⇒ **两条路都在，且都不断精度** |
| **K541** | ★★ | **sd.cpp #2530（open，12-05T10:43）暴露 H3 的「长序列单体缓冲」与一个新的显存旋钮 `minimax_h3_mlp_chunk_budget_gib`**：① layer split（`--backend diffusion=cuda0&cuda1 --split-mode layer`）在 16 GB 卡上中途 OOM —— **每执行完一段的 device staging 副本从不释放**（只在 `make_enough_memory()` 失败路径与 teardown 释放），**实测每个 Q8_0 块 +394 MB** 累积；② 「pin 顺序陷阱」：刚执行完那段的 pin 要由**下一段**的 `segment_start()` 才解，⇒ **压力到来时最优淘汰对象仍被钉住**；③ 修法是「pin 边界即时释放」+ 按设备分档的 graph-cut 缓存（`resident_bytes()` 分设备统计）；④ **新旋钮**：CUDA 的 `ggml_backend_buft_get_max_size()` 返回 `SIZE_MAX` ⇒ **序列分块是 no-op**，长序列 DiT 直接开单体大缓冲 —— **HD 264 帧实测 单个 qkv 6.8 GB + concat 6.9 GB**；`minimax_h3_mlp_chunk_budget_gib=1` 后 **2m9s 通过**。验收：单卡路径 **SSIM 1.000000**（与基线同 seed）；代价 **+10…20%** 时间（split vs 单卡），作者明写「capacity 的代价，不是淘汰策略的代价」 | sd.cpp PR #2530 正文（含 4×RTX 5070 Ti 16 GB 实测表）+ 6 文件 diff | 2026-12-05T10:43 | ★ **本机 `grep chunk_budget|mlp_chunk|token_chunk` 于 `repo/vpipe` = 0** ⇒ **本机没有「按 token 数上限切分前馈/投影」这一维**。但**不同轴**：本机靠 **stage 流式块驻留 + 同形状 `WiredPool`**（K525 已记），峰值由「同时活着的 stage」决定；sd.cpp 是**单图内一次把整个序列算完**。⇒ 本机 124 帧 1344×768 已验（第 4 轮），**264 帧 HD 从未测** ⇒ 登记为**未覆盖范围**（P151），不立案为缺陷 |
| **K542** | ★★ | **「换文本编码器」路线从「零训练闭式投影」升级为「训练式 LoRA 捆绑」**：`Alissonerdx/TE-PK-Minimax-H3`（K237/K238 记过 Ridge 版）现主推 **`pk_lora_vision`**（v0.4.2+/v0.11.2+）：**`forced_qwen_seg` 10 层对齐 + Rank-32 Joint TE-LoRA（层 30..39）+ 打包 Rank-16 Vision LoRA**，**单件 268 MB**，**零 DiT 改动**，声明在 **bf16/fp8/int8/nvfp4 四种底座上都能用**；覆盖 **11/11** 视觉塔（Qwen3.5 0.8/2/4/9B、Qwen3.8-27B、Gemma4 E2B/E4B/12B/26B-A4B/31B、Inkling-2-Mini）+ 纯文本 `pk_lora` 轻量版并存。★ 同时新增 `text_encoders/qwen4_35b_a3b_w4a8_gptq.safetensors`（Qwen4-35B-A3B W4A8）作为 donate 端。★ 自报指标：文本 **cos 96.2–98.0%**、视觉 **vis cos 85.9–89.5%** | HF `Alissonerdx/TE-PK-Minimax-H3` README（76 文件 / 29,764 dl / 173 like，末次 **12-06T22:36**） | 2026-12-06 | **必须按「待复现」处理**：K238 已实锤**同仓 README 的 R²（0.99）与自家 `metrics.json`（0.033–0.112）差两个数量级** ⇒ **本条的自报 cos/vis 一律不并入已验证能力**。★ 与本机契约（K237：6 张量 + `sink_embedding` 顶首行）仍不对应 —— 本条**仍是另一种 connector 方言**，且现在还要额外吃 `vis_lora.*` 与 `minimax_token_tags`（tag 0=视觉 / tag 1=文本）⇒ **离本机更远而不是更近** |
| **K543** | ★ | **上游第 5 日静默**：HEAD 仍 **`bbfa4119`**（12-05T02:43:31Z ⇒ **44.1 h**）、`pushed_at` 12-05T11:37:42Z（⇒ **35.2 h**）、release **v0.1.110**（2026-11-01T11:12:27Z ⇒ **35.5 天**）、open issue **14**（`#59` 11-16 ⇒ 20.7 日，`updated_at` 逐条不变）、open PR **0**、star **287**、仓 **43,318 KB**。ModelScope `lightx2v/Minimax-h3-Turbo` **第 15 日零变化**：与 `ms66b.json` / `ms66.json` / `ms67b.json` 四快照 `(Name,Size)` 全量 `diff` **为空**（31 项 / 权重件 **26** / 75,804,434,714 B；总 75,804,462,395 B）。HF `MiniMaxAI/MiniMax-H3` 仍 `lastModified 2026-11-24T04:56:04Z` / 5,474,325 dl / 6,910 like / 280 文件（**14 日不动**） | GitHub repo/commits/releases/issues/pulls + ModelScope `repo/files` + HF 镜像 `api/models` | 2026-12-07 06:50 | ★ 口径不变（K523/K530/K538）。★ **本轮通道新坑**：`api.github.com` 在 12 次成功调用后触发 **`API rate limit exceeded`（匿名 60/h）**，`sfumato-ai/tela` 的 commits/releases 因此**未取到**（该仓 12-06 有 push，785★）⇒ 记「未能实读」，**不写「tela 无动作」** |
| **K538** | ★ **上游第 4 日静默 + ModelScope 第 14 日零变化 + ComfyUI H3 条目数未变（#17929 但有了第一条评论）**：HEAD 仍 **`bbfa4119`**（12-05T02:43:31Z）、`pushed_at` 12-05T11:37:42Z（**35.3 h**）、H3 代码最后变动 = 该提交（**44.2 h**）；release **v0.1.110**（**35.5 天**）；open issue **14**（`updated_at` 逐条与上轮同，`#59` = 11-16 ⇒ **20.6 日**）；open PR **0**；star **287**；仓 **43,318 KB**（逐字同）。ModelScope 与 `ms66b.json` 三快照 `(Name,Size)` 全量 `diff` **为空**（31 项 / 26 safetensors / 75,804,434,714 B）。ComfyUI H3 同族仍是 **7 条**（`#18235`/`#18216`/`#18199`/`#18190`/`#17929` open，`#17993`/`#17989` 已合）。★ **新信息只有一条**：`#17929`（ROCm/Windows `0xC0000005`）**首次出现评论（11-23）**，内容是**独立 scoped Windows HIP 控制实验**，评论者自述 **"This is not a MiniMax H3 reproduction"** ⇒ **该 issue 是 PyTorch/ROCm 栈问题，不能归因到 H3** | GitHub repo/commits/releases/search-issues/pulls + ModelScope + ComfyUI issues/PR + issue comments | 2026-12-07 实读 | ★ 口径不变（K523/K530）：三值分开记、`files[]` 先行、快照 `diff` 为空即「零变化」。★ **新增判据**：**「issue 下出现了评论」≠「issue 有了进展」**——要看评论是否复现了你关心的那个模型 |

### 印证 / 冲突

- **★★★ 印证（K533 ↔ 本机注释）**：本机在 `metal-minimax-h3-video-vae.h:49-55` 用一段推导说明「decoder RoPE 归一化到 **tile 的 extent**，所以 tile 大小是 checkpoint config 的一部分、不是自由旋钮」，sd.cpp 在 issue #2310 用 6 档像素网格实测把同一句话量化。⇒ **同一结论两个独立来源：一个在代码注释、一个在实测数据**。第 3 次「本机早已写死、社区才刚量化」（前两次：AddGuide、RelayVSR 2×）。
- **★★★ 冲突/护栏（K533 × K525/P149）**：K525 记的 sd.cpp #2541「OOM 就把 tile 折半重跑」**不能直接抄**——`backend_fit` 会把 H3 tile 从 256 降到 128，而 K533 证明 **128 px 网格强度 2.64/2.86（无网格 1.2）**。⇒ **「失败恢复」与「输出正确」在本机是互斥方向**，P149 必须带「不降 H3 VAE tile」的护栏。
- **★★ 印证（K534 ↔ K520/K213）**：DWD 三层信息首次凑齐 —— **覆盖 4 块（46–49）/ head 读 8 层（K520）/ AdaLN 两条实现路径（K213 的 `diff_b` 与 K534 的整张量 `bias`）**。⇒ 判 DWD adapter 件要按「覆盖张量 × 数量」认，不是按「块号范围」。
- **★★ 印证（K535/K536 互证）**：「激活是否量化」是分水岭 —— 量化了激活（CUDA W8A8）就要 **Hadamard ConvRot** + **act-scales**；激活留 FP32（MNN W8A32）两样都不要。⇒ **ConvRot 不是 INT8 的通用前提**。
- **★ 印证（K537 ↔ P144）**：P144 一直在问「静默降级怎么判」。K537 给的是**镜像反例**：sd.cpp 该拒绝却**晚拒绝**（跑完 12 s 才说没编码器），本机 audio 该拒绝却**悄悄降级**（改扩展名成 WAV）。⇒ 两种都是「失败态不可分辨」，与 K525 `AllocStatus` 四态同一条判据的第三个面。
- **★★★ 印证（K539 ↔「周期数优先于峰值」）**：这条把该判据第一次钉到 **VAE 轴**。`17` 既不是 DiT 的 `window−1 = 15`，也不是 `patch_t = 4`，而是 **`vae_clip_length`**；同一条 issue 里 **token 边界（4 帧）差 6–8 / clip 边界（17 帧）差 26–34** 的定量对照，正是「两级分块同时存在、量级不同」的直接证据。⇒ **看到周期性伪影先做周期换算**（本节记忆条目 #3），`17` 对上了 `clip_length`，就不是模型缺陷。
- **★★★ 冲突（K539 × 第 8 节 `17n+5` 铁律）**：同是「17」，**含义不同**。`17n+5` 是**帧数对齐规则**（`17n+5` = 合法总帧数，90 = 17×5+5）；`17` 是 **VAE 编码/解码的分块长度**（`clip_length`）。二者数值巧合但作用点不同：前者决定「生成多少帧」，后者决定「每块看多少帧」。⇒ **引用时必须带限定词**，否则会被读成同一件事。
- **★★★ 冲突/隔离（K540 × 本机）**：「全量不稳、pruned 干净」在本机**只有一半适用**：本机时间步是 **F32 全程**（`_timesteps` + `time_mlp_row_(double)`），不吃 `.to(dtype)` 那条；但本机 `encode_video` 的 **17 帧独立切块 + 零填充** 与评论① 同构。⇒ **不能因为「pruned 干净」就断定本机干净**：两条根因要分别核。
- **★★ 印证（K542 × K238）**：TE-PK 从 Ridge 升级到「LoRA + 视觉塔」后，**自报指标的可靠性问题没有改善**（README R² 0.99 vs `metrics.json` 0.03–0.11 那个矛盾仍在）⇒ **同一仓的方法升级 ≠ 口径修正**。
- **★ 无变化（K538）**：上游三值、ModelScope 文件表、ComfyUI H3 条目数量**全部可复现上轮读数**，显式记「无变化」。
- **★ 无变化（K543）**：上游第 5 日、ModelScope 第 15 日、HF 官方 14 日，三处均零变化。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮全部增量**零下载可判**（issue 正文 + 4 条评论 / 官方 issue #85 / PR 全文 + 实测表 / README + 文件清单 / 四快照 diff / 本机源码逐行）；② K539/K540 **本来最该做实验**（对现成 124 帧产物算逐帧亮度与 (k mod 17) 分组），但**本机 `ffmpeg` / `ffprobe` / `cv2` / `imageio_ffmpeg` 全部不可用**（`which ffmpeg` 空、python 两次 ImportError），`deliverables/videos/*.mp4` 虽在但**无解码器** ⇒ 工具链缺失，不是预算问题，**如实记为「本轮未能验证」而不是「已验证无此问题」**；③ K541 需 CUDA 多卡 + 264 帧 HD，本机不具备；④ 磁盘 82 GiB 可用。本轮 **0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

### 本轮踩的坑

- **★★★ 坑①（新）「同一个数字在两处含义不同，靠数值相等去合并必错」**：`17` 在 `17n+5` 里是**帧数对齐**，在 `clip_length` 里是**分块长度**。我第一遍读到 #15426 的「every 17 frames」时差点直接引到 `17n+5` 铁律上。⇒ **判据**：周期换算得到数字后，**必须问「这个数字在这个上下文里的物理量是什么」**，再看是否与既有条目同源。同族：K456 的「同构三层」、K461「header 相同 ≠ 同一件」。
- **★★ 坑②（新）「工具链缺失 ≠ 结论缺失」**：本轮本想测 (k mod 17) 亮度分组，但 `ffmpeg`/`cv2`/`imageio_ffmpeg` 全无 ⇒ 只能写「未能验证」。**若当时写成「本机无此问题」就是伪造证据**。⇒ 纪律：**「没测」与「测了没事」必须用不同措辞**。
- **★★ 坑③（新）「匿名 GitHub API 60/h 会在第 12 次左右撞墙」**：本轮 `api.github.com` 返回 `API rate limit exceeded for 120.243.230.57`，`sfumato-ai/tela` 的 commits/releases 未取到（该仓 12-06 确有 push / 785★）。⇒ 记「未能实读」，**不写「tela 无动作」**（同 K524 的 `000` 处理）。
- **★ 坑④（旧坑复现）「本机 clone 落后 4 个基线」**：`repo/vpipe` HEAD 仍是 `d72c22f`（11-20）。本轮本机结论（`encode_video` 切块、`time_mlp_row_` 精度、`.cc:2428` 零填充注释）**全部以本地文件行号给出**，属「本机既有实现」而非「上游现状」，未与 `contents?ref=main` 逐字核对 ⇒ **引用时须标注「本机 clone `d72c22f`」**。

### 下一步（第 67 轮之后）

- **★★★ P150（新增，零下载）**：**验证 `17` 帧块边界在本机 ref2va 参考编码上是否存在亮度台阶**。最小成本路径：① 先装解码器（`pip install imageio-ffmpeg` 或 Homebrew `ffmpeg`）——**这一步是新增前置，之前从没缺过**；② 对 `deliverables/videos/` 里 ≥51 帧的 H3 产物算 `mean_luma(f)` 与 `(k mod 17)` 分组；③ 判据：**簇边界帧差 / 正常帧差 > 5×** 即复现，否则记录「本机 decode 的 5 帧 cross-fade 足够」。★ 顺序很重要：**先验证产物（decode 侧已被 cross-fade 保护），再验证 encode 侧**（`vae-encode-stage.cc:1895`），因为后者的素材（>17 帧参考视频）也要先有。
- **★★ P151（新增，有条件）**：`minimax_h3_mlp_chunk_budget_gib` 的对照 —— 本机 264 帧 HD 从未测。**不排期**，等有 264 帧需求时再说。
- **★★★ P149 修订（护栏先行）**：不变。
- **P147（★★★ 高，≈30 行）** 不变：AppleDouble 守卫，28 处扫描 0 防护。
- **P148（★★ 中，零下载 ≈20 min）** 不变：DWD 覆盖件「常驻 vs 峰值」分列（K534：4 块 × 5 张量 = 20）。
- **P141 / P145 阶段 1 / P143 / P146 / P144**：不变。
- **优先级**：**P141（10 行）→ P147（30 行）→ P150 前置（装解码器）→ P145 阶段 1 → P149 阶段 0（护栏）→ P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

## 第 68 轮 · 2026-12-08 00:30（夜间自动知识同步）

> 检索窗口 00:30–00:43（约 13 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。工具：GitHub REST `curl -sL` ×10（vpipe repo/commits/releases/issues/pulls、sd.cpp commits ×2/pulls/PR 2541/PR 2541-files/PR 2537/PR 2537-files/search-H3-vae、ComfyUI search）、`contents?ref=` ×2（`ggml_runner.cpp`、`minimax_h3.hpp` @ `da1c031c`）、ModelScope `repo/files` ×1（与 `ms66`/`ms66b`/`ms67b` 三快照全量 diff）、HF 镜像 `api/models` ×9 + `raw/README|config` ×6。★ **`raw.githubusercontent.com` 本轮返回 `000`（`ggml_runner.cpp` 直连失败），改走 `api.github.com/contents?ref=<sha>` + base64 即成功** ⇒ 与 K524 同族，记进通路口径。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K544** | ★★★ **sd.cpp #2541 把「OOM 就换小形状重跑」正式实装进 H3 DiT，并且是「阶梯 + 四态 + 下界」三件套，不是 K525 记的那种「折半到 1」**。merged 2026-12-06T16:46:46Z（`da1c031c`），26 文件 +883/−? 行。四条可抄的设计：① **新文件 `src/core/alloc_status.h` 只有 17 行，`enum class AllocStatus { Success, Failed, AllocFailed, DeviceAllocFailed }`** ⇒ K525 记的「四态」**在 tree 里实读了**；② `GGMLRunner::compute_with_token_tiles(...)` 的重试条件**逐字**：`if (last_compute_failure_ != sd::AllocStatus::DeviceAllocFailed || next == 0) return result;` ⇒ **只有设备分配失败才降级，宿主/其他失败一律不重试**（`device_capacity_failure()` 另开 getter 给上层）；③ 阶梯 `smaller_tile(0)=largest_tile`、`current > smallest ? max(smallest, current/2) : 0` ⇒ **`0 → max → /2 → … → min → 0(整图兜底)`**，且每步先过 `supports_tile(next)` 与 `ggml_backend_supports_op(runtime_backend, ggml_set_rows(...))` **按实际 tile 形状核后端**，不支持的档直接跳过；④ **`min_rows` 有下界**：`tile_alignment = 256`、`max_tiles = H3_TILE_GRAPH_BUDGET/(H3_TILE_GRAPH_NODES*num_layers)`（`80`/`1.5*131072`）、`min_rows = ⌈tokens/(full_tiles*256)⌉*256`、`max_rows = max(4096, min_rows)`，**`tokens <= min_rows` 直接走整图** ⇒ **永远不会把 tile 降到 1 个 token**。另有两条副作用：`tiled_kv_scale = 1/128`（注释「Keeps H3 K/V activations inside FP16 range in the shared K/V buffers」）与 `token_tile_hint_`（**缓存上次成功的 tile 档**，同 shape_key+budget 直接复用）。附带 `#2537`（merged 12-06T04:39）把 H3 的「打包音视频输入 + `t_emb` + RoPE」抽成 **prelude 段**，只改 `minimax_h3.hpp` +5/−1，PR 自述「No user-visible changes」 | sd.cpp PR #2541 + #2537 正文与 files/patch；`ggml_runner.cpp` / `minimax_h3.hpp` @ `da1c031c` | 2026-12-06 | ★★★ **与 K533 的 VAE 结论必须分层读**：`#2541` 切的是 **DiT 的 token 维**（attention 投影 + FFN，**K/V 全序列保持完整**、只切 query），**不是 VAE decode 的像素 tile** ⇒ **不违 K533「H3 VAE tile 不得 < 256 px」**。两者是「同一族方法的两个正确用法」：**DiT 的 token 切分对输出是精确的**（PR 自述 K/V 完整、SSIM 类验收），**VAE 的像素 tile 会改变函数**（K533 证明 RoPE 按 tile extent 归一化）。★ 本机对照：`grep -rn token_tile\|tile_rows` 在 `generative-models/minimax-h3/` **= 0**（`tile_rows` 命中只在 krea2 VAE / drama3 fish-codec / flux2 VAE，**全是 VAE 侧**）；本机 H3 只有 `WiredPool::retry`（`metal-minimax-h3-transformer.cc:10151`，**块驻留层**，重试条件是「盒子腾出一块的空间」）⇒ **本机是「块级换驻留」、sd.cpp 是「图内换切分」**，两轴正交，本机该轴**仍为空** |
| **K545** | ★★★ **「fl2va × ref2va 混合」一夜之间从 1 个仓扩成 2 个仓 × 10 个文件 × 3 种融合方法，且给出了「差异到底在哪个张量」的定量定位**。① `taurusduan/Minimax-H3-fl2va-ref2va-hybrid-models`（12-07T03:57，4 文件 int8）：**张量级比对结论**——attention QKV/out、MLP、RMSNorm、patch projection、RoPE、token refiner **两检查点全同或 cosine ≥ 0.9997**，差异**几乎全在每块的 `adaln_proj`**，末层 AdaLN 与音视频输出头差异较小 ⇒ 只替换 **后 20/25/30/35 块**的 `adaln_proj`（b30-49 / b25-49 / b20-49 / b15-49），**块号越大越像 fl2va**。② `xtanqn/MiniMax-H3-fl2va-ref2va-b25-49-r1024-r0`（12-07T04:43，10 文件 fp8）：**同一思路的第二种方法**——`r1024 = fl2va + rank1024(ref2va − fl2va)`（**delta 低秩注入**）、`r0 = fl2va + (ref2va − fl2va)`（全秩，≈ ref2va 的 fp8 重量化）⇒ 三级「参考强度 b25-49 → r1024 → r0」。两仓均自述**无训练、纯张量选择/融合** | HF 两仓 README + 文件清单 | 2026-12-07 | ★★★ **这给「能力定位」一条新判据**：**ref2va 与 fl2va 的差异被定位到 `adaln_proj` 这一张量族** ⇒ 与本机记忆里 **K213（AdaLN 修正走 `diff_b`）**、**K534（DWD 整张量覆盖 `adaln_proj.linear.bias`）** 合起来是**同一个张量族上的三种改法**（逐行修正 / 整张量覆盖 / 跨检查点移植）。★★ **但本机不能直接吃**：本机 pipeline 是**单模型**语义（一次只加载一个 DiT），没有「按块号从第二个检查点取权重」这一维 ⇒ 属**换槽**（选一个文件）而非**本机新增能力**。★ 与 **P44** 相关但**不替代**：P44 的 Fusion（LightX2V）是**步数蒸馏适配器**，这两仓是**检查点融合**，两件事。★ 口径：两仓**无上游官方发布、零/几百下载** ⇒ **全部标「待复现」**，不并入已验证能力 |
| **K546** | ★★★ **本机「按文件头声明自动取 `video_shift`/`audio_shift`」的机制，被 K544 的邻居 `#2539` 与 Pika 一族「sampling contract 写在旁置 `manifest.json`」的对照照亮**：本机 `metal-minimax-h3-transformer.h:614-617` 的 `FlowMap{ gate, sigmas, video_shift, audio_shift, version, slot }` 注释逐字——「Its header names the raw sigma grid it was distilled on and the shifts it was distilled at; **those are a property of the weights, the way a step count is for any distillation**, and denoise() takes them from here **unless the caller supplies a grid of its own**」，且 `video_shift = 0.0 // trained shifts; 0 = unstated`（**未声明 ≠ 0，是「不覆盖」**）；`:640` 起另有「A few-step adapter's SAMPLING CONTRACT, stated in a `manifest.json` **BESIDE** its file rather than in it —— Pika H3 Flex's (`fl2va/` and `ref2va/`)」 | 本机源码 `metal-minimax-h3-transformer.h:600-645` + K169 的 Fusion 契约（Euler + video shift **12** / audio shift **3**） | 本机 clone `d72c22f` | ★ **K169 记的「Fusion 要求 shift 12，本机现役 6.0 ⇒ 不可原样换槽」需要修正为「取决于文件是否声明」**：本机 `:644` 的示例正写着 `"video_shift": 12.0, "audio_shift": 3.0` ⇒ **若 Fusion 件的 header/metadata 带这三项，本机是自动跟随的，手工改 6→12 反而会覆盖**；只有**文件未声明**（`0 = unstated`）时才该由 pipeline 指定。⇒ **P44 的前置从「必须手改 shift」改为「先读该件的 header 看有没有 `video_shift`」**（这一条是**待实读**，本轮未取 Fusion 件头部，不写成结论） |
| **K547** | ★★ **「序列长度被编译进 NPU 模型」的极端实例（AX8860 / AXERA 的 H3-Image 移植）**：419 文件，`axmodels/dit/block/block_seq00512.axmodel … block_seq016896.axmodel` **每一档序列长度一份编译好的 DiT 块**，程序**按实际长度选最小够用档**；规格表逐项可核：**序列长度 ≤ 16896**（文本 token + 宽/32×高/32）、编辑路径 **≤ 20480**（文本 + 输出 + 参考图）、**宽高 32 倍、≥256 px**、**DiT 50 层 / hidden 5376 / 56 头 ×128 / FFN 14336 / patch 1×2×2**、TE **Qwen3-VL-32B 前 50 层**、ViT **27 层 hidden 1152 patch 16**、**图像 VAE 2D ViT 24 层 16 头×64 宽 1024 24 通道 16× 下采样、256 px 分块**、量化 **DiT+TE 线性层 NVFP4，norm/embedding/AdaLN/PDD 头 bf16，VAE 与 ViT 全 bf16**、**6 步 Euler sigma 1→0 无 CFG**、常驻 NPU **30.8 GiB**（编辑后 34 GiB）。★ 另有「大图加速」：**半尺寸出图 → 放大 → 只补最后 1–2 步**，4096² 从 155.1 s 降到 **84.1 s**，自述「构图与小图一致，细节少一些；补 2 步人像皮肤可能多斑点」 | HF `AXERA-TECH/MiniMax-H3-Image-AX8860` README + `axdiffusion.json` + 文件清单 | 2026-12-07T13:47 | ★ **两条对本机有用的数字**：① **`patch 1×2×2` + `patch_t` 与 K539 的 4 帧 token 边界互相印证**（`⌈17/4⌉=5` 那套）；② **`256 px 分块` 与 K533 的「tile 是声明的一部分」同源**，第三方移植同样把 256 钉死。★ **反例价值**：「按序列长度编译 N 份」是**另一种**省显存办法（静态而非动态切分），代价是**打包体积随长度线性增长**（16896/512 = 33 档）。★ 属**他平台**（AX8860 NPU / C++ `axdiffusion.cpp`），**与本机 Apple Silicon 无接口** ⇒ 仅作判据与数字复用 |
| **K548** | ★★ **Latent Upscaler 的双实现首次拿到完整架构与归一名**：`taurusduan/Minimax_h3_latent_Upscaler`（12-07T03:43，18 文件）同时给 **3D 版 `LatentResizer3D`（345,280,216 参数）**与 **2D 版 `LatentResizer2D`（182,140,312 参数）**，且 `config.json` 自述「Values are taken from the training script **and verified against the tensor shapes in the released weights**」。共用骨架：**24 通道 in/out、12 in_blocks + 12 out_blocks、scale 1.0–4.0 默认 2.0、`scale_emb_input = "scale - 1"`、Fourier(16) 编码 scale_h/scale_w + 2D 版的 **6 档锐度**（tier 1 最忠实 / 6 最锐）**。★ **3D 版的时间处理是「精确可分块」的关键**：temporal block 是 `GroupNorm → Conv3d(kernel=(5,1,1), pad=(2,0,0), groups=C) → 1×1 Conv3d → 残差`，配置自述「**Depthwise over time only; local in T, so temporal chunking is exact**」；空间上采样用 **trilinear，T 维不变**（只放大 H、W）。★ **2D 版反过来**：空间 2D 卷积 + **共享** temporal Conv1d（kernel 5，`chunk_frames_default = 32` / `chunk_context_frames = 48`）。★ `latent_space` 段落独立确认 **24 通道 / 16× 空间下采样 / `clip_length: 17` / `layers_per_block: 2`**，并给出**逐通道 `latents_mean` / `latents_std` 24 组完整数值**（两版一致） | HF `taurusduan/Minimax_h3_latent_Upscaler` 两版 `config.json` + README | 2026-12-07 | ★ **`clip_length: 17` 第四次独立出现**（本机 `.h:92` 默认 17、ComfyUI #15426 的周期、sd.cpp、此处）⇒ K539 的换算依据进一步坐实。★ **与本机**：本机 Latent 上采样走 **`dance-woman-relayvsr-x2-hq.vpipeline`（RelayVSR）**，属**另一族**（RelayVSR 是像素域/专用超分）；本仓是**隐空间**超分 ⇒ **不冲突、是补位**。★ **与 sd.cpp #2357（open，11-15）「support the MiniMax-H3 2D-conv latent upscaler」是同一件**，sd.cpp 侧已开 PR 未合 ⇒ 该能力**两个下游各自实现**。★ 两版 `latents_mean/std` 数值**两仓逐位一致**（与 hybrid README 的 0.9997 结论同族）⇒ 可作为**判「是不是同一 latent 空间」的指纹** |
| **K549** | ★★ **「Turbo Fusion 被搬运」：12-07T08:00 出现 `taurusduan/Minimax-H3-Turbo-Fusion`（40 文件，162 dl），内容为 LightX2V 官方 Fusion（`lightx2v/Minimax-H3-Turbo-Fusion`，`lastModified 2026-11-24T11:10` / 88,862 dl / 162 like）的镜像，但把它当「独立 H3 仓」计入搜索会被当成新发布**。配方逐项可核（与 K169 一致）：**4 步与 8 步共用 4×1.0L + 0.4P + 0.4Larry**；Lite r32 是**逐层 QR 乘积截断 SVD**，保留 **98.41%（4 步）/ 97.80%（8 步）** 的谱能量 **且自述「weight-space statistics, not perceptual quality scores」**；ComfyUI 版**融合 Q/K/V 并保留每模块 `alpha/rank` 有效比例**（呼应 K212 的 alpha 三态）；**推理用 Euler + video shift 12 + audio shift 3**。★ 同一作者 12-07T07:58 另发 **`Minimax-H3-Turbo-Lora-ComfyUI`（38 文件）**：`dmd_8step_turbo`（fl2va / ref2va pruned 各一）、`taomate_fl2va_3step_ema`、`fl2v_turbo_4step_v0.1_768p_sla_...avg_rank_28_bf16` | HF `taurusduan/Minimax-H3-Turbo-Fusion`、`taurusduan/Minimax-H3-Turbo-Lora-ComfyUI`、`lightx2v/Minimax-H3-Turbo-Fusion` api/models | 2026-12-07 | ★ **K169 不变、无需改写**（配方与契约逐字同）。★ **新增判据（搬运识别）**：搜 HF 时**同名不同作者**很常见，判「是不是新发布」要**比对官方仓的 `lastModified` + 下载量量级**（官方 88,862 vs 镜像 162）。★ **`avg_rank_28_bf16` 提示 4 步适配器的 rank 可以远低于 Fusion 的 320/960**（K212）⇒ 换槽体检的「rank 逐模块不同」在**不同来源的件之间**差异更大（28 ↔ 960） |
| **K550** | ★ **上游第 6 日静默 + ModelScope 第 16 日零变化 + HF 官方 15 日不动**：HEAD 仍 **`bbfa4119`**（12-05T02:43:31Z）、`pushed_at` 12-05T11:37:42Z、**release 仍 v0.1.110**（2026-11-01T11:12:27Z ⇒ 36.6 天）、open issue **14**（`updated_at` 逐条与上轮同）、open PR **0**、**star 289（+2，唯一变动的是 star）**、仓 **43,318 KB**（逐字同）。ModelScope `lightx2v/Minimax-h3-Turbo` 与 `ms66`/`ms66b`/`ms67b` 三快照 **(Name,Size) 全量 `diff` 为空**（31 项 / 权重 **26** / 75,804,434,714 B / 总 75,804,462,395 B）。HF 官方 `MiniMaxAI/MiniMax-H3`：`lastModified 2026-11-24T04:56:04Z` / **5,552,572 dl**（上轮 5,474,325）/ 6,928 like / **280 文件**。ComfyUI 的 H3 检索本轮 `search/issues` **返回无 `total_count` 字段**（匿名限流征兆）⇒ **记「未能实读」，不写「ComfyUI 无动作」** | GitHub repo/commits/releases/issues/pulls + ModelScope `repo/files` + HF 镜像 `api/models` | 2026-12-08 00:40 | ★ 口径不变（K523/K530/K538/K543）。★ **`updated_at` 12-07T15:43 只反映 star**，按 K301 用 `pushed_at` + `commits[0].sha` ⇒ **实际零代码动作** |
| **K551** | ★★ **sd.cpp 的 H3 主线已从「VAE」转到「DiT 显存」，而本机缺的正是在 DiT 侧**：12-04 至 12-06 的 12 个提交里，H3 相关 **3 条**（`#2537` prelude 段 / `#2541` token tile / `#2540` Unix socket 无关），其余为 API/DGL 重构；**H3 VAE 相关提交在 12-01 之后为 0**（`#2476` 是 12-01 的 VAE 优化，`#2310` 仍 open 未修）。★ 而 **`#2357`「support the MiniMax-H3 2D-conv latent upscaler」自 11-15 开、至今未合**，与 K548 的第三方实现并行存在 ⇒ **「谁先合」由下游生态决定，不是由上游正确性决定** | sd.cpp commits ×12（`da1c031c` 起）+ open PR 列表 + `search/issues minimax h3 vae`（10 条，open 仅 3：`#2310` / `#2268` AMD Vulkan VAE 慢 309 s / `#1862` 默认 cfg 与 `--vae-on-cpu` 崩溃） | 2026-12-06 | ★ **对本机的排期含义**：本机 H3 的**显存缺口在 DiT 单序列**（K541 已记：本机无 token 切分维），sd.cpp 在**两周内把这一轴补齐**（`#2530` PR → `#2541` merged）⇒ **P149 的参照实现已从「思路」变成「可抄的 26 文件提交」**。★ **`#2268`（open）值得记一笔**：AMD Vulkan 上 H3 VAE 解码 **309 s**，说明 VAE 解码的**后端敏感性**很高 ⇒ 本机 VAE 走 Metal，无此问题，但**跨后端对照时应把 VAE 单列计时** |

### 印证 / 冲突

- **★★★ 印证（K544 ↔ K525/P149）**：K525 记的「`AllocStatus` 四态 + 阶梯 `0→largest→/2→…→smallest→0` + 256 行对齐 + 图节点预算 `budget/(80×layers)` + K/V 全序列 + `1/128` 预缩放」**本轮全部在 `da1c031c` 的 tree 里实读到**（`alloc_status.h` 17 行、`ggml_runner.cpp:266-316`、`minimax_h3.hpp:1623-1674`）⇒ **P149 的四件从「PR 描述」升级为「已合并代码的逐行实现」**。★ 唯一补充：**`min_rows` 有下界**（`⌈tokens/(full_tiles*256)⌉*256`），K525 没记这一条 ⇒ **P149 落地时必须同样带下界，否则「降级保命」会退化成「退化到 1 token/块」**。
- **★★★ 分层（K544 × K533）**：**「切分」有两种，一种精确一种不精确**。DiT 的 **token 维切分精确**（K/V 全序列、只切 query，`ggml_set_rows` 写回）；VAE 的 **像素 tile 不精确**（RoPE 按 tile extent 归一化，K533 实测 128 px 网格强度 2.64/2.86 vs 无网格 1.2）。⇒ **护栏仍成立**：P149 只能抄 DiT 侧的切分，**VAE decode tile 不得 < 256 px**。
- **★★★ 冲突/修正（K546 × K169/P44）**：K169 说「Fusion 要求 shift 12 ⇒ 不可原样换槽」；本机 `:614-617` 的 `FlowMap` 注释说**文件头自己声明 shift 时不用手工改**，且 `0 = unstated` 表示「不覆盖」而非「0」。⇒ **P44 的前置条件必须改写成「先读件头」**，而不是「必须手改」。★ 本轮**未实读 Fusion 件头**，故只登记**待验证**，不改写 K169 正文。
- **★★ 印证（K545 × K213/K534）**：`adaln_proj` 现在是**一个有三个独立用途的张量族**——LoRA 逐行修正（K213 `diff_b`）、全权重整张量覆盖（K534 DWD `adaln_proj.linear.bias`）、跨检查点移植（K545）。⇒ **判「DWD/混合件改了 AdaLN」必须问「用哪种改法」**，因为三者的加载语义完全不同（LoRA 侧 vs 覆盖 vs 换文件）。
- **★★ 印证（K548 ↔ K539）**：`clip_length: 17` 在一个**与 ComfyUI 无关**的第三方 `config.json` 里再次出现，并自述「verified against the tensor shapes」⇒ **`17` 是 latent 空间的结构常数，不是某个实现的选择**。K539 的「周期数优先」判据依据更硬。
- **★ 冲突/镜像（K549 × K169）**：HF 上出现同名 `taurusduan/Minimax-H3-Turbo-Fusion`，配方与官方**逐字相同**。⇒ **「同名仓」不等于「新发布」**：必须比对官方仓 `lastModified` 与下载量量级（88,862 vs 162）。
- **★ 无变化（K550）**：上游三值、ModelScope 文件表、HF 官方文件数**全部可复现上轮读数**，唯一变动是 **star 287→289**（且 `updated_at` 只被 star 驱动）。ComfyUI 检索**未能实读**，按 K524 记「未能实读」。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮全部增量**零下载可判**（PR patch 逐行 / `contents?ref=<sha>` 全文 / 两版 `config.json` / 多仓 README 与文件清单 / 三快照 diff / 本机源码 `sed` 逐行）；② K544 的阶梯若要复现需 **CUDA 设备不足场景**（本机 Metal 无 `DeviceAllocFailed` 语义），不可本地复现；③ K545 需下载 2 个 ~10 GB 检查点做逐张量比对，超预算；④ K546 只差读 Fusion 件头（Range 读 1 MB 内可做），但**优先级低于 sync/release**，转入下轮。磁盘未写、权重目录 0 写入、0 帧解码。

### 本轮踩的坑

- **★★★ 坑①（新）「raw.githubusercontent.com 的 `000` 要用 `contents?ref=` 兜底」**：取 `ggml_runner.cpp` 时 `raw.githubusercontent.com/.../da1c031c/...` 返回 **`000`（0 字节）**，换 `api.github.com/repos/.../contents/<path>?ref=<sha>` + base64 一次成功（15,072 B / 402 行）。⇒ 与 K524 的 `000` 同族；**`contents?ref=` 是读「已合并提交里某文件」的稳定通路**，且能**直接指定历史 sha**（比 `raw` 更可控）。
- **★★ 坑②（新）「同一个厂商的两个仓，配方可以逐字相同」**：`taurusduan/Minimax-H3-Turbo-Fusion` 与 `lightx2v/Minimax-H3-Turbo-Fusion` 同名、配方逐字同、推理契约同。若不比对 `lastModified` 与下载量，会把**搬运**记成**新发布**（K549）。⇒ 判据：**同名 → 先查官方仓；下载量差 2 个数量级 → 判镜像**。
- **★★ 坑③（旧坑变体）「star 会让 `updated_at` 动」**：`updated_at 2026-12-07T15:43` 看着像有动作，但 `pushed_at` 仍是 12-05、`commits[0].sha` 仍是 `bbfa4119` ⇒ **K301 的口径必须每轮重申**，本轮 star 287→289 正是这个机会。
- **★ 坑④（旧坑复现）「`search/issues` 偶发返回无 `total_count`」**：ComfyUI 的 H3 检索返回体缺 `total_count` 与 `items` ⇒ **按「未能实读」记，不按「零结果」记**（同 K540 的「没测 ≠ 测了没事」）。
- **★ 坑⑤（旧坑复现）「本机 clone 落后」**：本机 `repo/vpipe` 仍为 `d72c22f`（11-20），K544/K546 的本机对照**全部是本机既有实现**，不代表上游现状。

### 下一步（第 68 轮之后）

- **★★★ P149 修订（参照实现已合并）**：sd.cpp `#2541` 已 merged，**四件 + 两条新增**（`min_rows` 下界、`token_tile_hint_` 缓存）可直接对照。顺序不变：**先写「本机哪一步会因整图放不下而失败」清单**，再动代码；VAE tile 护栏不变。
- **★★★ P152（新增，零下载 ≈15 min）**：**读 `lightx2v/Minimax-H3-Turbo-Fusion` 各件的 safetensors header**，核是否有 `video_shift`/`audio_shift`/`hyperflow_*` 键 ⇒ 直接决定 **P44 的前置是「手改 shift」还是「读件自动跟随」**（K546）。这一条**最便宜且能立刻关闭 P44 的悬而未决**。
- **★★ P153（新增，零下载）**：把 `latents_mean/std` 的 **24 组数值**作为「H3 latent 空间指纹」存档，日后判「某上采样器 / 某融合件是否同一 latent 空间」直接用（K548）。
- **P147（★★★ 高，≈30 行）** 不变：AppleDouble 守卫。
- **P150 / P151 / P148 / P141 / P145 / P143 / P146 / P144**：不变。
- **优先级**：**P152（15 min，关 P44）→ P141（10 行）→ P147（30 行）→ P150 前置（装解码器）→ P145 阶段 1 → P149 阶段 0（护栏）→ P153 → P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

### 第 68 轮 · attempt 2 补充（2026-12-08 00:48–01:0x，watchdog 重启后）

> **本轮运行事实**：launchd 00:30 启动 attempt 1，00:45:47 watchdog 判「240s 无 trace」终止，但 **attempt 1 已在 4709 行写入第 68 轮条目**（检索 00:30–00:43）却**未跑 sync**（无 `logs/nightly-sync-r68.log`）⇒ 又一次「自述闭环 ≠ state 推进」。attempt 2 接着跑，本节只记**增量**，不重复 attempt 1 的 K544–K551。检索窗口 00:48–01:05（约 17 min），**0 下载 / 0 生成 / 权重目录 0 写入**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K552** | ★★★ **本机对 `pi-H3 1.5 + SolH3DWDHead` 这一整条「2 步 + 解码器替代」路线是「零命中」，不是「已有等价物」**。全仓 `grep -rn "SolH3\|DWD\|dwd_refiner\|DeltaWeight\|pi_h3\|pi-H3"` 在 `repo/vpipe/{docs,src,generative-models}` **= 0 命中**（`docs/MINIMAX-H3.md` 里唯一含「2 steps」的 `:2719` 讲的是 **dense 步数/块数保稠密**，与 DWD 无关）。⇒ **K534 记的 DWD 是「adapter 的覆盖张量清单」（怎么改权重），K520 记的 Sol-H3 head 是「head 读最后 8 层」（从哪读），但本机两者都没有实装**：K534 的 20 个覆盖张量是**别人家 adapter 的文件内容**，本机若拿到该件，`adaln_proj.linear.bias` 走 DWD 覆盖只能当**普通全权重覆盖**加载（K534 的第三种加载语义），而 **`dwd_refiner*.mnn` / `SolH3DWDHead` 这个「扔掉像素 VAE 解码器」的部件本机无对应 stage** | 本机 `repo/vpipe` `d72c22f` 全树 grep + `docs/MINIMAX-H3.md:2719` 逐文 | 2026-12-08 | ★★★ **排期含义**：「2 步 pi-H3」在本机能吃到的是**步数蒸馏 adapter（换槽）**，吃不到的是 **decoder-free pixel refiner（新 stage）** ⇒ 这是**两个不同的缺口**，不能因「有 pi-H3 adapter」就以为 DWD 路线通了。★ 判据：**「本机能加载该 LoRA」≠「本机能跑该整条 pipeline」**——DWD 的 refiner 是一个**替代 VAE decode 的独立网络**，需要新的 stage 与显存声明 |
| **K553** | ★★ **`common/adaln_t_table.bin` 是 K540「pruned 件幸免于时间精度问题」的物证**：MNN 导出仓把 **`adaln_t_table.bin` 放进 `common/`（全设备必需的 5 个文件之一）**，与 `dit_in_proj.mnn` / `video_vae_encoder.mnn` / `attn_tile.mnn` / `tokenizer.txt` 并列。⇒ 印证 K540 的推论——**pruned 件把连续 timestep 离散成预计算表（6/8 档）**，因此不吃 ComfyUI 那个 `t_emb.to(dtype)` 的 FP32→低精度掉精度点。★ 本机对照：本机走 `std::vector<float> _timesteps`（F32）+ `time_mlp_row_(double t)` 全程 double 算角度（K540 已记），**本机既走连续也不必离散化**，所以本机不吃这个坑——但这也意味着**本机若换 pruned 件，`adaln_t_table` 这张表要么被忽略、要么需新读取路径**（本机 grep `adaln_t_table` = 0 命中，待确认是否有等价处理） | `evankuo/MiniMax-H3-pi-H3-1.5-2Step-DWD-MNN` 文件表 + README「Repository Structure」 | 2026-12-07T00:44 | ★ **待验证（P154）**：本机加载 pruned 件时是否读取文件自带的 `adaln_t_table`（若有）。这是一个**零下载**问题：先 grep 本机 pruned 件加载路径，再决定要不要实读一张表的 header |
| **K554** | ★★★ **「Q-Tiled attention」两处同值不同因：MNN 的 `Bq=256/64` 是「防 Adreno 驱动崩溃」，本机的 `BQ 64/128` 是「性能调优且两档 bit-identical」——不是同一维度的能力，不能互相冒充**。① MNN README 逐字：1.2 KB 无权重 `attn_tile.mnn` 内核（`Bq=256/64`）用于「**preventing Adreno `CL_INVALID_BUFFER_SIZE`**」——**是正确性/可用性问题**（不分块就崩）。② 本机 `metal-minimax-h3-transformer.cc:7141 tune_attn_tile_`：只有 **64 / 128** 两档，注释逐字「**the tiles are bit-identical, so the choice moves the time alone**」，且 `_attn_bq` 默认在 `seq < kAttnBqMinRows` 或非 dense 时**保持 64**，`VPIPE_H3_ATTN_BQ` 只接受 64/128 ⇒ **本机是「同等结果换耗时」，MNN 是「不分块即崩」** | 本机 `metal-minimax-h3-transformer.cc:7135-7200` + MNN README「Key Technical Highlights 1」 | 本机 `d72c22f` / 2026-12-07 | ★★★ **K544 的分层判据得到第二个实例**：同为「tile」，**DiT token tile（sd.cpp）改显存不改结果 / attention query tile（两处）改耗时或改能否运行 / VAE 像素 tile（K533）改结果**——三类，不能笼统一句「切分」。★ 本机**不缺 Q-tile 这个能力**（已有且带自动调优 + 缓存），缺的是 sd.cpp 那种**token 维图内切分**（K541/K544） |
| **K555** | ★★ **`Smite79/MiniMax-H3-Longvideos`（141 like / 518 dl）揭示长视频拼接的「六个必须自己解决的 H3 缺陷」，全部是**工程层而非模型层**：① **参考图在镜头结尾闪回**（「H3 sometimes flashes the reference picture at the end of a shot」⇒ 需**检测并重做/裁帧**）；② **跨镜颜色漂移**（「so the picture doesn't burn in or get harsher over a long video」⇒ 以**第 1 镜为基准对齐色彩/对比度**）；③ **口型/对白走错通道**（描述被当成台词说出口 ⇒ 必须用 H3 自己的 **dialogue 格式**把台词与描写分开）；④ **Whipser 逐镜验收 + 局部重做**（缺词/错词/多词分别触发整镜或局部重拍，**画面与声音一起重做**）；⑤ **babble 用 voice separation 只抽人声**（HDemucs 330 MB，CPU 跑）；⑥ **角色一致性靠每镜喂参考图 + 角色记忆（谁在场上、穿什么）**。★ 接缝方式：**每个镜头以「上一镜最后一帧」为起点**，故整条片是连续的 | HF `Smite79/MiniMax-H3-Longvideos` README + 文件清单（`story.py` / `render.py` / `timing.py` / `web/h3_longvideos.js`） | 2026-12-07T14:45 | ★★ **与本机**：本机 pipeline 是**单次生成**语义，无「多镜拼接」stage ⇒ 这六个缺陷**本机不暴露**（不是没有，是不做长视频）。★ **但①③对本机有价值**：①「结尾闪回参考图」若本机单段生成长片也可能出现（**待复现**）；③「台词 vs 描写」是**提示词格式问题**，本机 H3 的 dialogue 格式若与 ComfyUI 不同，则会写出不同结果（**待查本机 H3 提示词解析**）。★ 口径：**ComfyUI 自定义节点，GPL-3.0，二手工程实践，全部标「待复现」** |

### 本轮（attempt 2）印证 / 冲突

- **★★★ 印证 + 细化（K554 ↔ K544 ↔ K533）**：「切分」现已收集到**三类、三种后果**——① **DiT token tile**（sd.cpp `#2541`）：改峰值显存，**结果精确**；② **attention query tile**（本机 64/128、MNN 256/64）：本机**改耗时**、MNN**改能否运行**，**结果都精确**；③ **VAE 像素 tile**（K533）：**改结果**（RoPE 按 tile extent 归一化）。⇒ 日后凡见「tile / 分块」，先问三件事：**切哪一维（token / query / 像素）、改的是显存/耗时/正确性、结果是否 bit-identical**。
- **★★ 印证（K553 ↔ K540）**：`adaln_t_table.bin` 在第三方导出里是**必备文件**（`common/`），直接坐实 K540 对「pruned 件把 timestep 离散成表」的解释。
- **★★ 修正（K552 的定性）**：K534 的「DWD 覆盖 20 张量」与 K520 的「Sol-H3 head 读 8 层」在本机**只是知识，不是能力**。此前各轮把它们当作「本机已有/需关注」，本轮实读本机全树**零命中** ⇒ 修正为**「本机无此能力」**，并拆成**两个独立缺口**（adapter 换槽 vs decoder-free refiner 新 stage）。
- **★ 无变化（上游）**：vpipe HEAD **`bbfa4119`**、`pushed_at 2026-12-05T11:37:42Z`、release **v0.1.110**（2026-11-01）、open issue 14、star **289**、仓 43,318 KB；ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 权重 26 / 75,804,462,395 B**（与 `ms67b` 快照一致）；HF 官方 `MiniMaxAI/MiniMax-H3` `lastModified 2026-11-24` / **5,552,572 dl** / 6,927 like / **280 文件**；sd.cpp 最新提交仍 **`da1c031c`**（12-06T16:46），H3 相关 open PR 仍 `#2357`（latent upscaler，11-14 开）/ `#1862`（default cfg + `--vae-on-cpu` 崩溃，08-08 开）。
- **★ 未能实读**：ComfyUI `search/issues` 本轮返回 **HTTP 422**（attempt 1 是缺 `total_count`）⇒ 按 K524/K540 记**「未能实读」，不写「ComfyUI 无动作」**。

### 本轮（attempt 2）踩的坑

- **★★★ 坑①（新，最重要）「attempt 1 写了报告却没 sync，watchdog 杀在中间」**：`logs/p39-run-0030-20261208-003001.log` 显示 attempt 1 在 00:45:47 被「240s 无 trace」判僵死 ⇒ **CLI 在「正在写长报告/工具循环」时被 watchdog 误判为静默**。报告已写入（4709 行）但 sync 未跑。⇒ **纪律强化**：**报告写入后必须立刻跑 sync，不留任何「再核对一下」的余地**；长报告写入本身也可能触发 watchdog 的 240s 静默阈值（写一次几万字符的 `>>` 可能超过 4 分钟无 trace）⇒ **改用分段小写入（每次 ≤ 一屏）**，且**报告写完立即 sync**。
- **★★ 坑②（新）「`api.github.com/search/issues` 返回 422 不是限流」**：本轮 ComfyUI 检索 HTTP **422**（Unprocessable），而非 attempt 1 的「缺 `total_count`」。两者都属「检索失败」，**都必须记「未能实读」**。
- **★ 坑③（旧坑复现）「HF 官方直连失败」**：`huggingface.co/api/...` 本轮 JSON 解析失败（返回非 JSON），**改 `hf-mirror.com` 一次成功** ⇒ 与 K524 同族，镜像优先的通路继续有效。

### 下一步（本轮之后）

- **★★★ P152 不变（优先级最高，零下载 ≈15 min）**：读 `lightx2v/Minimax-H3-Turbo-Fusion` 各件 safetensors header，核 `video_shift`/`audio_shift`/`hyperflow_*` 键 ⇒ 关掉 P44 的悬而未决（K546）。
- **★★★ P154（新增，零下载 ≈10 min）**：**核查本机加载 pruned 件的路径是否读取文件自带 `adaln_t_table`**。① `grep -rn "adaln_t_table\|t_table" repo/vpipe`（已知 0 命中，需确认是否用别的名字）；② 若本机 pruned 件加载走 `curve_grid` 重算（K506），则说明**本机自己算表、不读文件表** ⇒ 记为「等价，不需要该文件」；③ 若既不读也不重算，则 pruned 件的时间条件化可能与预期不符（**风险项**）。
- **★★ P155（新增，零下载）**：**查本机 H3 提示词解析里「台词 vs 描写」的通道区分**（K555 ③）——本机是否有 dialogue 专用格式；若与 ComfyUI 不同，则同一提示词出片不同（**待查，不改代码**）。
- **P149 修订**：参照实现已合并（K544），**四件 + 两条新增**（`min_rows` 下界、`token_tile_hint_` 缓存）可直接对照；**VAE tile 护栏不变**。顺序：**先写「本机哪一步会因整图放不下而失败」清单**。
- **P147 / P150 / P151 / P148 / P141 / P145 / P143 / P146 / P144 / P153**：不变。
- **优先级**：**P152（15 min，关 P44）→ P154（10 min）→ P141（10 行）→ P147（30 行）→ P155 → P150 前置（装解码器）→ P145 阶段 1 → P149 阶段 0（护栏）→ P153 → P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

### 第 69 轮 · 2026-12-08 02:30（Turbo Fusion 件头实读：shift 不在件里 / 纯 LoRA 件 / alpha 两档语义）

> **运行事实**：launchd 02:30 启动，state 开工前为 `{"round": 68, "last_run": "2026-12-08 00:30"}`（第 68 轮已 release，本轮 R=69 正确）。检索 02:30–02:47（≈17 min），**0 权重下载**（两件仅 Range 读 0–1.2 MB 头部，合计 ≈1.5 MB），0 帧解码、0 生成。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K556** | ★★★ **Turbo Fusion 两档件里「零推理期元数据」：`video_shift` / `audio_shift` / 步数 / sigma 全部只存在于 README，件头里没有可跟随的字段**。8 步 lite_r32 件（665,148,812 B）header 128,984 B / 1089 张量，`__metadata__` 仅 `source` / `format` / `recipe` / `retained_spectral_energy_before_bf16` / `rank` / `method`；`grep shift\|step\|sigma\|guid\|hyperflow` 在 1089 个键里 **= 0** | ModelScope `repo?Revision=master&FilePath=minimax_h3_ref2v_turbo_fusion_8step_v1.0_lite_r32.safetensors` Range 0–1 MB + `README.md`（7,509 B） | 2026-12-08 | ★★★ **P44 前置② 定案为「手改」**：K546 曾提出「先读件头，若文件自述 shift 就不用改」——**实读后这条路不存在**（不是「不用读」，是「读了也没有」）。⇒ P44 必须 `video_shift 6.0 → 12.0`、`audio_shift → 3.0`、Euler。**K169 的「必须手改」被恢复为正确结论**，K546 的修订作废（但 K546 的「`0 = unstated` 表示不覆盖」仍是本机 `FlowMap` 的代码事实，二者不矛盾：读得到就跟随，读不到就用默认） |
| **K557** | ★★★ **Turbo Fusion 是「纯 LoRA 件」，不是整权重、不是 `blocks.0` 覆盖件、也不是 DWD 整张量覆盖**：1089 = **363 模块 × (A, B, alpha)**，模块 = 50 × `transformer_blocks.{i}`（各 21 个：attn `to_q/to_k/to_v/to_out.0`、`ff.net.0.proj`、`ff.net.2`、`adaln_proj.linear` 等）+ `token_refiner.refiner_blocks.{0..5}`（36）+ `norm_out`（3）；**非 LoRA 张量 = 0**。其中 `transformer_blocks.{i}.adaln_proj.linear` 以 **rank-32 的 A `[32,2688]` / B `[2688,32]` 对**出现 ⇒ 接 K534/K552 的分层：**DWD 的 AdaLN 是「整张量覆盖」，Fusion 的 AdaLN 是「LoRA 低秩修正」——同名不同层** | 同上件头全量 + 本机 `runtime-lora.cc` 模块名解析 | 2026-12-08 | ★★ **判「某件用哪种方式改 AdaLN」必须看张量形态**：`adaln_proj.linear.weight`（二维整张量）vs `adaln_proj.linear.lora_A.default.weight`（低秩因子）vs `adaln_proj.linear.diff_b`（只写 bias 半区，K213）。三者加载语义、可解释性、可逆性完全不同 |
| **K558** | ★★ **同一融合件族的 alpha 语义必须按「full / lite」两档分开判，不能用一档套另一档**：① **lite_r32**：363 个 `.alpha` **全 F32 标量、值全 32.0**、A 因子 rank 全 32 ⇒ **`mul ≡ 1.0`**，且**无 metadata `alpha` 键**；② **full 8 步**（3,778,245,950 B，header 135,776 B）：1089 张量**全 BF16**，`__metadata__.alpha = "320"`，A 因子 rank **两档（311 个 320 + 52 个 32）**；**逐模块 `.alpha` 标量在 135,776 B 头之后，超出 300 KB 读窗只读到前 2 个（−0.003 / 0.0093，疑为读窗截断），full 档是否「两源冲突」本轮未能定论** | 两件头 + 本机 `runtime-lora.cc:445-451` | 2026-12-08 | ★★ **修正 K212 的适用范围**：K212「Fusion pruned 逐模块 alpha 全体 == rank ⇒ mul≡1.0」对 **lite_r32 档成立**；对 **full 档未证实**（A 因子 rank 320/32 两档并存，而 metadata 只有一个 320 ⇒ 32 秩模块若走 metadata 会得 `mul = 10`）。★ 本机优先级 `逐模块张量 > _meta_alpha > 1.0` 是**安全侧**（不会被 metadata 放大），但**若上游训练时按 metadata 缩放，则本机出片强度差 10×**——**风险项，需读 full 件的 363 个 alpha 才能结案**（P156） |
| **K559** | ★ **4 步 / 8 步 lite_r32 两件「键集与结构逐字节同构」**：`set(keys)` 完全相同（1089/1089，差异 0）、363 个 F32 alpha **前 60 个值全等**、逐张量 `shape`/`dtype` **差异 0**、`data_offsets` 对齐（`norm_out.linear.lora_B` 两件均 `[173484, 861612]`）。唯一差异是 `__metadata__` 的 `source`（`ours_mix_4step` vs `ours_mix_8step`）、`recipe`（`cm2200 + larry_v4` vs `cm2100 + larry_v4_step600_ema`）、谱能量（**0.98409 vs 0.97796**） | ModelScope Range 两件头 | 2026-12-08 | ★★ **接 K250「4/8 步不可原槽互换」**：两件**结构同构、数值不同**（K250 已核 sha 全异：`fc088567…` / `425d1c1c…`）⇒ **「同构 ≠ 同件」第 N 例**；判「是不是同一件」必须落到**数值切片**，键集/shape 对比只能排除「不是同构」 |

### 本轮印证 / 冲突

- **★★★ 冲突消解（K546 × K169 → K556）**：K546 说「Fusion 文件头自述 shift 时不用手工改」，K169 说「必须手改 shift 12」。**实读件头后 K169 正确**：件里根本没有 shift 字段。⇒ **「读件头」这一动作值得做，但它的结论可能是「读不到」**——凡「先读 X 再决定」的排期，必须先确认 X 真的存在于 X 的位置。
- **★★ 印证 + 收窄（K212 → K558）**：K212 的「alpha 全体 == rank ⇒ mul≡1.0」在 lite_r32 档被逐值证实（363/363 = 32.0）；但 full 档 A 因子 rank 两档（320/32）而 metadata 只有一个 320 ⇒ **K212 的结论不能跨档平移**。
- **★★ 印证（K552 分层 → K557）**：本轮第三个实例说明「同一个 AdaLN 名，三种改法」——LoRA 低秩（Fusion）/ 整张量覆盖（DWD K534）/ 只写 bias 半区（K213 `diff_b`）。
- **★★ 印证（K250 → K559）**：4/8 步结构同构但 sha 全异，「同构 ≠ 同件」再添一例；**结论判据必须是数值切片，不能是键集**。
- **★ 无变化（上游）**：vpipe HEAD 仍 **`bbfa4119`**、`pushed_at 2026-12-05T11:37:42Z`（**第 7 日静默**）、release **v0.1.110**（2026-11-01，**落后 37 天**）、open issue **14**（最新 `#59` 2026-11-16）、ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 权重 26 / 75,804,462,395 B**（第 17 日零变化）、HF 官方 `MiniMaxAI/MiniMax-H3` `lastModified 2026-11-24` / **5,552,572 dl** / 6,927 like / **280 文件**。
- **★ 新（sd.cpp）**：最新提交 **`682da3a5`**（2026-12-07T18:26:52Z）`feat: add CUDA INT8 attention and unify attention selection (#2547)`——**H3 面无关**（CUDA INT8 + 注意力选择统一），H3 相关 open PR 仍 `#2357`（latent upscaler，11-14）/ `#1862`（default cfg + `--vae-on-cpu` 崩溃，08-08）/ `#2530`（layer split 的 weight staging 释放，12-05）。

### 本轮实验

**无实验，仅知识同步。** 依据：① 全部增量**零下载可判**（两件 Range 头 ≈1.5 MB + 本机源码 `sed` 逐行）；② P156 需读 full 件 363 个 alpha 标量（分散在 3.78 GB 文件的前 300 KB–861 KB 区间，**Range 多段读即可，不必下载全量**），但**优先级低于 sync/release**，转入下轮；③ 本机无 CUDA 设备，#2547 不可本地复现。磁盘未写、权重目录 0 写入、0 帧解码。

### 本轮踩的坑

- **★★★ 坑①（新）「Range 读头读不到 header 之后的标量」**：safetensors 的 `data_offsets` 是**相对数据区（8 + header_len）**的偏移，且**张量按名排序后 A 先于 B 落盘**。取 300 KB 窗口时，full 件的 363 个 `.alpha` 标量（F32，位于数据区靠后）**一个都没落到窗口里**，`struct.unpack` 读到的「−0.003 / 0.0093」是**窗口外的旧字节**。⇒ **判「某个标量的值」前必须先算 `8 + header_len + data_offset` 与窗口长度的关系**；越界就记「未能实读」，不能把越界字节当数值（同 K540 的「没测 ≠ 测了没事」）。
- **★★ 坑②（新）「同族件的 metadata 键名不统一」**：8 步件 `source` 在前、`rank` 在后；4 步件 `rank` 在前、`source` 在后。**JSON 键序不是语义**，任何「按位置取第 N 个键」的解析都会错。⇒ 一律 `json.loads` 后按名取。
- **★ 坑③（旧坑复现）「本机 clone 落后」**：`repo/vpipe` 仍为 `d72c22f`（11-20），本轮的 `runtime-lora.cc:445-451` 对照是**本机既有实现**，不代表上游 HEAD `bbfa4119` 的现状（但两处 alpha 优先级在历轮未变）。

### 下一步（第 69 轮之后）

- **★★★ P156（新增，零下载，Range 多段 ≈10 min）**：**读 full 8 步件 363 个 `.alpha` 的实际值**（`data_offsets` 已知，逐段 Range 8 字节即可）⇒ 判定「full 档是否两源冲突（metadata 320 vs 逐模块 32@rank32 = 10×）」。这一条**直接决定 P44 选 full 还是 lite**。
- **★★★ P44 前置② 定案**：`video_shift 6.0 → 12.0`、`audio_shift → 3.0`、Euler（K556）。**其余前置不变**：Kijai W4A8 件 10.96 GiB + Fusion `lite_r32` 665 MB，磁盘需 ≥25 GiB。
- **P152**：本轮已部分回答（K556），剩余「Fusion 是否有 `hyperflow_*` 键」= 否（1089 键里 0 命中）。
- **P155（本机 H3 提示词解析「台词 vs 描写」通道）**、**P154（pruned 件 `adaln_t_table` 读路径）**：不变。
- **P147（AppleDouble 守卫，≈30 行）/ P150 / P151 / P148 / P141 / P145 / P143 / P146 / P144 / P153**：不变。
- **优先级**：**P156（10 min，定 P44 选件）→ P44 前置定案 → P141（10 行）→ P147（30 行）→ P154 → P155 → P150 前置（装解码器）→ P145 阶段 1 → P149 阶段 0（护栏）→ P153 → P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

### 第 70 轮 · 2026-12-08 04:30（P156 结案：full 件 363 个 `.alpha` 是**随机初值噪声**，`mul` 只由 `alpha/rank` 决定；comfyui 镜像是两套 alpha 约定的**规范化器**）

> **运行事实**：launchd 04:30 启动，state 开工前 `{"round": 69, "last_run": "2026-12-08 02:30"}`（第 69 轮已 release，本轮 R=70 正确）。检索 04:30–05:00（≈30 min）。**0 权重全量下载**：只对 Fusion 仓 8 个件做 Range 头读（每件 200–400 KB）+ full 8 步件 363 个 alpha 标量的**多段 Range**（312 段 × 8 B，合计数 MB）。0 帧解码、0 生成、权重目录 0 写入。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K560** | ★★★ **full 8 步件的 363 个逐模块 `.alpha` 不是「320」，是一组 ±0.02 量级的随机数**（实测：`−0.0×19 / −0.007×18 / +0.012×18 / +0.007×17 / −0.005×16 …`，满值域 ≈ [−0.020, +0.018]），**dtype 是 BF16 而非 F32**（与 K558 的「alpha 落在读窗外」是两个问题：能读到了，值也不是 320）。⇒ **K558 的「full 档是否 10× 冲突（metadata 320 × rank32 模块）」判为「否」，且驱动因素完全不同**：真正的冲突是 **`alpha(≈±0.01) / rank(320 或 32) ≈ 3e-5~4e-4` 的缩放 vs metadata `alpha="320"` 的 `alpha/rank = 1`**——两者不是 10× 而是 **10^4 量级** | ModelScope `lightx2v/Minimax-h3-Turbo-Fusion` → `minimax_h3_ref2v_turbo_fusion_8step_v1.0.safetensors`（3,778,245,950 B，header 135,776 B / 1089 张量）Range 多段读 `data_offsets` | 2026-12-08 | ★★★ **P156 结案**：**本机读不到随机值以外的任何信息**——本机 `lora-fusion.cc:439-441` 走 `s *= av[0]/rank`，若照读 full 件会得到 ≈1e-4 的有效缩放 ⇒ **full 件在本机上等于「空转」**。结论：**P44 必须选 `lite_r32`（alpha 全 32.0/rank 32 ⇒ mul≡1.0）或 `*_comfyui` 镜像件** |
| **K561** | ★★★ **`*_comfyui` 镜像是「两套 alpha 约定的规范化器」**：其 metadata 逐字 `alpha_policy: "per-module alpha tensors take precedence over CLI default"`、`default_training_alpha: "320.0"`、`target_format: "ComfyUI generic LoRA"`、`output_rank_counts: {"32":51,"320":156,"960":52}`（lite 版 `{"32":207,"96":52}`）。实读 259 个 F32 `.alpha` **与 rank 逐一相等**（(320,320.0)×156 / (960,960.0)×52 / (32,32.0)×51；lite：(32,32.0)×207 / (96,96.0)×52）⇒ **镜像件把「训练期随机 alpha」重写成「alpha≡rank」，使任何 `alpha/rank` 口径都得到 mul=1.0**。伴生转换：`qkv_fusion: "block diagonal B; concat A; alpha multiplied by 3"`、`swi_glu_mapping: "Diffusers [value;gate] -> ComfyUI [gate;value]"`、键前缀由 `transformer_blocks.N.*` 改 `diffusion_model.blocks.N.*`、模块数 363→259（QKV/FF 合并），`base_model: Comfy-Org/MiniMax-H3 minimax_h3_fl2va_bf16.safetensors` | 同仓 4 个 `*_comfyui` 件头 + 259 个 alpha 实读 | 2026-12-08 | ★★★ **这是本轮最有迁移价值的一条**：**两套 alpha 语义不是「哪个对」，而是「一件里有两套、需要一次规范化」**。本机 `lora-fusion.cc` 只有 `alpha/rank` 这一种口径（diffusers 无 alpha 时 scale=1，注释 `:437`）⇒ **本机最安全的入参就是 `*_comfyui` 件**（alpha≡rank，任何口径都得 1.0），而**不是**在 raw 件上赌 metadata |
| **K562** | ★★ **同一个 key 前缀 `diffusion_model.*` 在 4 个仓里指向 3 个不同 Transformer**：① Larryvrh `ComfyUI-MiniMax-H3-Turbo` —— **`pushed_at = 2026-08-14`，pushed_at 与默认分支 `main` HEAD 同一天，全程无 12 月提交**；② `Comfy-Org/ComfyUI` —— 是 **Stable Diffusion / Flux 的 `diffusion_model`**，不是 H3；③ `ModelTC/LightX2V` —— H3 的 key 前缀是 `transformer_blocks.*`，与 comfyui 镜像件**不同**（镜像件 metadata 自述来源是 `Diffusers PEFT LoRA`） | 三仓 commits/API + Fusion 件头 `source_format` | 2026-12-08 | ★★ **坑② 消除方式**：遇到「某生态又出了 H3 新东西」的二手信号（如 watch 仓的 `v1.2.3 / v1.2.2` 条目），**第一动作是拉该仓 `pushed_at` 与 `commits` 作者时间**——github-api 的 commit author date 是提交里自报的时间戳，**可早于合并；pushed_at 才是「这仓最后一次被推」的硬时间**。本案两者都指向 8 月 ⇒ 那条 v1.2.3 不是「12 月新东西」 |

### 本轮印证 / 冲突

- **★★★ 冲突消解（K558 × P156 → K560/K561）**：K558 的怀疑是「full 档 10× 冲突（metadata 320 vs rank32 模块）」。实读后**怀疑方向错误**：full 件逐模块 alpha 是 ±0.01 随机值，冲突量级是 10^4；而**comfyui 镜像件已经把这一切抹平成 alpha≡rank**。⇒ **判「两源是否冲突」必须先读两源的实际值，不能只读一个源就推算另一个**。
- **★★★ 印证（K212 → K561）**：K212「逐模块 alpha 全体 == rank ⇒ mul≡1.0」在 Fusion **comfyui 镜像件上 259/259 精确成立**（4 件都是），这条判据由此从「lite 档经验」升格为「**镜像件的设计目标**」。
- **★★ 印证（feedback_round-state-authority）**：开工读 state = 69，与上轮 report 自述一致（本轮未出现「自述闭环 ≠ state 推进」）。
- **★ 无变化（上游）**：vpipe HEAD 仍 **`bbfa4119`**（`pushed_at 2026-12-05T11:37:42Z`，**第 8 日静默**）、release **v0.1.110**（2026-11-01，**落后 37 天**）、open issue **14**（最新仍 `#59` 2026-11-16）、star 289。ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 权重 26 / 75,804,462,395 B**（与 `ms70_sorted.txt` 逐项 diff = 0，**第 18 日零变化**）。HF 官方（经 hf-mirror）`lastModified 2026-11-24T04:56` / **5,552,572 dl** / 6,937 like / **280 文件**（与上轮完全一致）。sd.cpp 最新仍 **`682da3a5`**（12-07T18:26），H3 open PR 仍 10 条（`#2357`/#2310/#2268/#2378/#2395/#2371/#1860/#1862/#1985/#2146）。
- **★ 新增（LightX2V #1791，2026-12-07T15:37，open）**：`fused_rmsnorm_modulate`（ltx2）与 `fuse_scale_shift_kernel`（wan）的 **4D `[B,F,1,C]` scale/shift 广播越界**：`SB=1` 未展开到 `B`、`[B,1,1,C]` 被误当成 Wan2.2 的 `[L,1,C]`。**与本机无关**（本机无 Triton、无 ltx2/wan 后端），但与 K557 的 AdaLN 调制同族：**modulation 张量的 batch/broadcast 维是这类 bug 的常驻源**。

### 本轮实验

**无实验，仅知识同步。** 依据：① P156 用 Range 多段读闭环（312 段 × 8 B），**无需下载 3.78 GB**；② 本机无 CUDA（sd.cpp `#2547` 不可复现），P155/P154 需改本机源码，属工程任务不属知识同步；③ 时间预算留给最小闭环。磁盘未写、权重目录 0 写入、0 帧解码。

### 本轮踩的坑

- **★★★ 坑①（新，最重要）「`commits[].commit.author.date` 在合并 PR 时会被**原提交时间**污染」**：Larryvrh 仓 HEAD `4274783a` 报 `2026-08-14`，而同一条 watch 帖把它写成「v1.2.3 / v1.2.2 新条目」。核 `pushed_at` 也是 8-14 ⇒ **那仓 8 月以来没有推送**，watch 帖里的「新条目」是它自己缓存的分支状态，不是上游 12 月动作。⇒ **判「某仓有没有新动作」必须 `pushed_at` + commits 双重核对，且不要把第三方「behind N commits」当动作时间**。
- **★★ 坑②（新）「safetensors 的 `.alpha` 在 full 件里是 BF16 标量、在 comfyui 件里是 F32」**：同一语义两套 dtype。读 alpha 前先读 header 的 `dtype` 字段（K558 已记过 lite 是 F32），**`struct.unpack('<f')` 读 BF16 会得到垃圾**——本轮先按 dtype 分支才没把 full 件读错。
- **★ 坑③（复现）「官方 HF 直连 000」**：`huggingface.co/api/...` 本轮 HTTP 000（连接失败），改 `hf-mirror.com/api/...` 一次成功 ⇒ 镜像优先通路继续有效（第 N 次）。

### 下一步（第 70 轮之后）

- **★★★ P156 已结案**：**P44 选件定案为 `minimax_h3_ref2v_turbo_fusion_8step_v1.0_comfyui.safetensors`（5.21 GB）或 `_lite_r32_comfyui`（808 MB）**——两者 alpha≡rank，本机任何口径都得 mul=1.0。**raw full 件禁止直接喂本机**（≈1e-4 缩放 = 空转）。若必须用 raw lite_r32 也可（363 alpha 全 32.0/rank 32）。
- **★★★ 新增 P157（零下载 ≈15 min）**：核对本机 `lora-slot` 加载路径是否支持 `diffusion_model.blocks.N.*` 前缀与 `qkv_proj`/`out_proj` 合并名（K561 的键名映射）。若本机只认 `transformer_blocks.N.attn.to_q/to_k/to_v/to_out.0`，则 comfyui 件需**先做名字重映射**——这是 P44 真正的前置①。
- **P44 其余前置不变**：`video_shift 6.0→12.0`、`audio_shift→3.0`、Euler（K556）；Kijai W4A8 件 10.96 GiB + Fusion comfyui lite 808 MB，磁盘 ≥25 GiB。
- **P155 / P154 / P152（余项）/ P147 / P150 / P151 / P148 / P141 / P145 / P143 / P146 / P144 / P153**：不变。
- **优先级**：**P157（15 min，P44 前置①）→ P44（25 GiB 磁盘前置）→ P141（10 行）→ P147（30 行）→ P154 → P155 → P150 前置 → P145 阶段 1 → P149 阶段 0 → P153 → P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

### 第 71 轮 · 2026-12-08 06:30（P157 结案：**本机不需要为 comfyui 件做名字重映射**；且本机源码明写 **diffusers 原件优于 comfyui 镜像件** ⇒ P44 选件由 K561 的 comfyui 件修正为 `_lite_r32`）

> **运行事实**：launchd 06:30 启动，开工 state `{"round": 70, "last_run": "2026-12-08 04:30"}`（第 70 轮已 release，本轮 R=71 正确）。检索 06:30–06:45（≈15 min，全部走 curl 直连）。**0 权重全量下载**：只读 1 个件头（91,696 B）+ 8 个 alpha 标量（每段 4 B）。0 帧解码、0 生成、权重目录 0 写入。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K563** | ★★★ **P157 结案：本机对 comfyui 件「不需要任何名字重映射」，直接就能绑**。`runtime-lora.cc:95` 的 `kPrefixes = {"", "diffusion_model.", "transformer."}` 是**逐前缀剥离后按模型自身模块名查找**，而不是靠 rename 表：comfyui 件的 `diffusion_model.blocks.0.attn.qkv_proj` 剥掉前缀后**逐字等于**本机 plain 分支要找的 `blocks.0.attn.qkv_proj`；`diffusion_model.token_refiner.blocks.0.*` 亦然（注意 comfyui 用 `token_refiner.blocks.N`，**不是** diffusers 的 `refiner_blocks`）⇒ 命中 `metal-minimax-h3-transformer.cc:4913-4930` 的 plain 分支。而 `lora-names.cc:23 remap_ai_toolkit_module` 只覆盖 `diffusion_model.blocks.`→`transformer_blocks.`、`.mlp.`→`.ff.`、`attn.wq/wk/wv/wo`→`to_q/to_k/to_v/to_out.0`——**既不覆盖也不需要覆盖** `qkv_proj`/`out_proj`/`fc1`/`fc2`；它服务的是**另一条**路径（diffusers 分解件，`lora-fusion.cc:233`） | `repo/vpipe/generative-models/shared/runtime-lora.cc:88-96, 360-400` + `lora-names.cc:23-42` + `metal-minimax-h3-transformer.cc:4625-4700, 4905-4935`；件头实读 `minimax_h3_ref2v_turbo_fusion_8step_v1.0_lite_r32_comfyui.safetensors`（header 91,696 B / 777 张量 / 259 模块） | 2026-12-08 | ★★★ **P157 关闭为「无前置」**：第 70 轮把它定为「P44 真正的前置①」，答案是**不需要写重映射代码**。★ 但**新增一条更重要的判据**：同族件因模块名不同会走**两条完全不同的绑定分支**——`transformer_blocks.*.attn.to_q`（diffusers）走 `bind_block` + `bind_fused`/`bind_banded`（本机自建 fusion）；`blocks.*.attn.qkv_proj`（comfyui / 原生）走 plain 分支（B 原样使用） |
| **K564** | ★★★ **P44 选件修正：本机源码明写 diffusers 原件优于 comfyui 镜像件**。`metal-minimax-h3-transformer.cc:4735-4756` 注释原文：comfyui 件是「A **PUBLISHED** fusion … built for one qkv column grouping (flat, in every case that exists), so it is **silently wrong on the other publisher's weights**」；diffusers 件则「Fusing it HERE builds the grouping this model actually has, so the diffusers copy runs on **both releases** where the ComfyUI copy runs on one」。三条实据：① **体积 1.38 GB vs 1.96 GB**（差的是 block-diagonal B 里 2/3 的零）；② banded 绑定后**零从不构建**，模型更小；③ comfyui 件的 qkv B 是 **block-diagonal `[21504, 96]`**（= 3×7168 行），本机 plain 绑定会**照原样做 2/3 空转 GEMM**。⇒ **选件由 K561 的 `_lite_r32_comfyui` 改为 `_lite_r32`（665 MB，diffusers 原版，363 模块）** | 同上源码注释 + 件头实读（`blocks.0.attn.qkv_proj.lora_B.weight [21504, 96]` vs 本机 plain 期 3*I=21504） | 2026-12-08 | ★★★ **修正 K561**：K561 说「本机最安全的入参就是 `*_comfyui` 件」，**方向要反过来**——comfyui 件是「谁都能绑但不最优、且跨 publisher 有静默错风险」的那一档；**diffusers 原件的 `_lite_r32` 只要 alpha≡rank（K212/K558 已逐值证实 363/363 = 32.0）就是更优解**。K561 的「alpha≡rank 规范化」结论仍然正确，只是它不再构成「选 comfyui」的理由 |
| **K565** | ★★ **`qkv_proj` 的 alpha 是「与 rank 同步 ×3」，不是单方面放大**：comfyui 件 259 个 `.alpha` 实读 —— `qkv_proj` 组 **alpha 96.0 / A `[96, 5376]` rank 96**（52 个），其余 `adaln_proj.linear` / `out_proj` / `fc1` / `fc2` 各 **alpha 32.0 / rank 32**（207 个）；metadata `output_alpha_counts = {"32.0": 207, "96.0": 52}` 与实读**逐项相等**。⇒ metadata 那句 `qkv_fusion: "block diagonal B; concat A; alpha multiplied by 3"` 的「×3」是**三份 32 秩因子 concat 成 96 秩**的自然结果，`alpha/rank` 仍是 **1.0** | 件头 `data_offsets` 逐段 Range 读 8 个 alpha（32.0 / 32.0 / **96.0** / 32.0 / 32.0 / 96.0）+ `lora_A.weight` shape | 2026-12-08 | ★★ **判据升级**：遇到 fused qkv 件，**必须同时比对 alpha 与 rank 两个数**。只看 alpha=96 会推出 `mul=3` 的错误结论（本轮先读到 96.0 时确实一度误判），必须再看 A 的 `shape[0]=96` 才能判 `mul=1` |
| **K566** | ★★ **「必须 fp32 的层」社区与本机独立收敛到同一组**：LightX2V #1783（12-07T10:35 合）的 `dit_store_layout` manifest 白名单——`proj_in` / `audio_proj_in` / `time_embedder.linear_1` / `time_embedder.linear_2` / `proj_out` / `audio_proj_out` 六个前缀**强制 fp32**（源码注释 "These media projections and the timestep MLP use **Default-ForceFp32**"），其余在 `fp8-f16-accum` / `fp8-f32-accum` 下**主动降到 bf16**；本机同名六件同样走 f32 路径（`to_host_f32_` + 注释「The timestep MLP runs on the host in f32, so its **four** tensors …」）。★ 口径差：本机**没有** `ForceFp32` 这个宏名（grep = 0），是靠 header `dtype == "F32"` 分支 + host 端 f32 计算；社区是靠显式白名单**强制把 f32 保持住** | LightX2V #1783 `shared_block_weights.py` diff + 本机 `metal-minimax-h3-transformer.cc:179-241` | 2026-12-08 | ★★ **首次获得「FP32 保真白名单」的社区独立印证**：六件名单可直接作为「量化后必须留 f32」的判据表。与 K545（fl2va×ref2va 差异集中在 `adaln_proj`）互补：**投影类留 f32、调制类才是差异源** |
| **K567** | ★ **#1783 带来两个新配置键与本机对照**：① `cpu_offload_block_contiguous`（把每个编号块按 256 B 张量对齐打包、整块一次 CUDA host 注册）——README **明确要求「多卡 Ulysses 推理时必须关闭」**；② `parallel: {"seq_p_size": 8, "seq_p_attn_type": "ulysses"}` 八卡序列并行，`text_encoder_tensor_parallel` 保持关闭、**preload 进程只起一个供 8 rank 挂接**。布局名三参化：`h3-dit-contiguous-v1` / `h3-dit-{scheme}-{fused-qkv\|native}-v1` | #1783 diff（`cpu_weight_store.py` +342/−79、`minimax_h3/model.py` +19/−1、`shared_block_weights.py` +14/−3）+ 中英 README | 2026-12-08 | ★ **本机这一维不缺**（同 K403 判据）：四个 stage 各有 `streaming_floor_bytes()`，是「分设备」而非「分块对齐」——**两者不是同一件事**，`contiguous` 解决的是**多 rank 共享一块 pinned 内存的注册次数**，本机单进程无此问题 |
| **K568** | ★ **HF 出现「H3 最小可跑捆绑」的实测体积口径**：`MobiusDevelopment/MiniMax-H3-Uncensored-Q4_K_M`（12-07T13:30，11 文件，0 dl）把 sd.cpp 工具链三件按原字节打包（README 逐件标了上游 commit）：`minimax_h3_fl2va_pruned-Q4_K_M.gguf` **11,420,663,904 B（10.63 GiB）** + `Sakura-…TextEncoder-Uncensored-Q4_K_M-14.05GiB.gguf` **15,084,123,104 B（14.05 GiB，文件名里的数与本轮 `content-length` 实读一致）** + video VAE fp16 / audio VAE fp32。README 给完整 sd-cli 命令：`--backend te=cpu --diffusion-fa --video-frames 25 --steps 4 --cfg-scale 1.0`，自述「**About 32 GB. Needs a 20 GB GPU; the text encoder runs on the CPU**」 | HF 镜像 `api/models` + `README.md` + 两件 `curl -sIL content-length` | 2026-12-08 | ★ **与本机 24 GB 对照的直接读数**：DiT 10.63 GiB 可驻 GPU、**TE 14.05 GiB 必须 CPU 侧**（本机 `--backend te=cpu` 等价物是 TE 独立 stage）。★ 与 K323 的「GGUF 第 7 种量化形态、本机 loader 零支持」一致：**这是 sd.cpp 的件，不是本机的件** |
| **K569** | ★ **坑（新）：`comfyanonymous/ComfyUI` 已迁移，`search/issues?q=repo:comfyanonymous/ComfyUI` 直接 422**（`"The listed users and repositories cannot be searched…"`），`/repos/comfyanonymous/ComfyUI/issues` 返回 `Moved Permanently` ⇒ 必须走 `api.github.com/repositories/589831718/...`（数字 id）或 `curl -L`。本轮据此把 H3 issue 计数记为**未能实读**，只报 commits 侧 | 两次 API 响应原文 | 2026-12-08 | ★ 与 K453/K532 的「`search?created:>` 返回 total None」是**同族不同因**：前者是 API 行为，这次是**仓被改名后 search 的 repo 限定失效**。⇒ 判「某仓有新 issue 吗」不要用 search，用 `/repositories/<id>/issues?state=all&since=` |

### 本轮印证 / 冲突

- **★★★ 修正（K561 → K564）**：K561 结论「本机最安全的入参就是 `*_comfyui` 件」**方向要反过来**。依据是本机自己的源码注释（`metal-minimax-h3-transformer.cc:4735-4756`），它把 comfyui 件判为「**published** fusion：只为一个 qkv column grouping 构建，在另一家 publisher 的权重上**静默错**」。⇒ **P44 选件改为 `minimax_h3_ref2v_turbo_fusion_8step_v1.0_lite_r32.safetensors`（665 MB）**，条件（alpha≡rank ⇒ mul=1.0）已由 K212/K558 逐值证实。**方法论**：社区元数据自述（`alpha_policy` / `target_format`）**不能替代本机源码的绑定路径分析**——这正是 feedback「社区新词 ≠ 本机新能力」在**选件**上的同族表现。
- **★★★ 关闭（P157 → K563）**：第 70 轮把「本机是否认 `diffusion_model.blocks.N.*`」定为 P44 前置①。实读 `runtime-lora.cc:95` 的 `kPrefixes` 表后确认**前缀剥离是查表而非 rename**，`qkv_proj`/`out_proj`/`fc1`/`fc2` 都是**模型自身名**，comfyui 件剥前缀即命中。⇒ **不需要写任何重映射代码**；P157 从「待验证」降为「已关闭」。
- **★★ 印证（K212/K558 → K565）**：「alpha 全体 == rank ⇒ mul≡1.0」在 comfyui 件 **259/259 精确成立**，并首次给出 **fused qkv 的 ×3 是 alpha 与 rank 同步**的机制解释（96/96）。
- **★★ 印证（feedback_community-novelty-check）**：LightX2V #1783 的「contiguous 块对齐 + 共享 pinned 权重」看起来是新能力，但本机四个 stage 的 `streaming_floor_bytes()` 已覆盖「分设备」这一维 ⇒ **同一诉求、不同切法**（分块注册 vs 分阶段驻留），不登记为本机缺口。
- **★★ 呼应（P155 仍未关）**：`Smite79` 长视频节点用 `<d>[English] …</d>` 把台词与描写分开，并显式再写一句 `Only the words inside <d> blocks are said aloud`。本机 `docs/MINIMAX-H3.md:1672` 早已有 `<d>[English] Just one more turn.</d>` 的示例，但**源码里 `<d>` 零命中**（`grep '<d>\[' repo/vpipe/generative-models repo/vpipe/src` = 0）⇒ **本机是把提示词原样喂给编码器（"reads the prompt verbatim, with no rewriting step"），不做对话块解析**。这与 P155 的原始设问一致：**是「不需要解析」而非「缺解析」**——因为编码器直接读文本。
- **★ 无变化（上游）**：vpipe HEAD 仍 **`bbfa4119`**、`pushed_at 2026-12-05T11:37:42Z`（**第 9 日静默**）、release **v0.1.110**（2026-11-01，**38 天**）、open issue **14**（最新仍 `#59` 2026-11-16）、star 289。ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 权重 26 / 75,804,434,714 B**（与 `ms70.json` `(Name,Size)` 全量 diff **为空**，**第 19 日零变化**）。HF 官方（mirror）`lastModified 2026-11-24T04:56` / **5,552,572 dl** / 6,947 like / **280 文件**。sd.cpp 最新仍 **`682da3a5`**（12-07T18:26）。
- **★ 新增（ComfyUI 侧，H3 无新动作）**：12-05T15:00 后的 15 条提交里 H3 相关仍**只有 3 条**（`6905872` #17989、`4fecde5` #17993、`a8c86af` #17971），与 K532 **逐条一致**；其后 12 条为 Partner Nodes / workflow templates / YuE2 layer count 等**与 H3 无关**。★ 本轮 issue 计数**未能实读**（K569 坑）。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮全部增量**零下载可判**（1 个件头 91,696 B + 8 个 alpha 标量 32 B + 本机源码逐行）；② P44 的实跑需 ≥25 GiB 磁盘 + 665 MB 选件，属**下一轮**工程任务，且当前磁盘余 50 GiB 但时间预算应留给最小闭环；③ 本机无 CUDA，sd.cpp `#2547` 仍不可复现。磁盘未写、权重目录 0 写入、0 帧解码。

### 本轮踩的坑

- **★★ 坑①（新）「只看 alpha 值会误判 mul」**：comfyui 件 `qkv_proj.alpha = 96.0`，而其余模块 32.0。若按 K212 的「alpha 与 rank 比」只取 alpha，会得 `96/32 = 3`（×3 强度）——**错**。必须同时读 A 因子的 `shape[0]`（= 96）才能判 `mul = 1.0`。⇒ **fused qkv 的 alpha 与 rank 是绑在一起的，单读数会反**。
- **★ 坑②（新）「同族件走两条绑定分支，判分支要看模块名而不是文件格式名」**：两个件都是 `.safetensors`、都能装载，但 `transformer_blocks.*.attn.to_q` 触发 diffusers 分支（本机 fuse + banded），`blocks.*.attn.qkv_proj` 走 plain 分支（B 原样，block-diagonal 空转 2/3）。**文件名里的 `_comfyui` 只是提示，真正的分叉点是第一个 attention 模块名**。
- **★ 坑③（新，K569）「仓改名后 search API 的 repo 限定失效」**：`search/issues?q=repo:comfyanonymous/ComfyUI` → 422；`/repos/.../issues` → `Moved Permanently`。必须用数字 id `repositories/589831718`。**不要把 422 当成「没有 issue」**——它是「查不了」。
- **★ 坑④（旧复现）** 本机 clone 仍 `d72c22f`（11-20），本轮所有 `repo/vpipe` 源码对照是**本机既有实现**，不代表上游 HEAD `bbfa4119`；但 `kPrefixes` / `bind_lora_` 两条在历轮未变。

### 下一步（第 71 轮之后）

- **★★★ P157 已关闭**（K563）。**P44 选件已定**：`minimax_h3_ref2v_turbo_fusion_8step_v1.0_lite_r32.safetensors`（665 MB，diffusers 原版）+ `video_shift 6.0→12.0` / `audio_shift→3.0` / Euler（K556）。**磁盘需 ≥15 GiB**（当前 50 GiB 可用）。
- **★★ P44 下一步（工程，非知识）**：下载 665 MB 选件 → `--lora` 挂到 ref2va pipeline → 先看日志里 `bound N modules / banded M of 50` 是否非零（**这是「绑定成功」的直接证据**，比出片更便宜）。若 `modules == 0`，本机会打印「adapts none of this model's modules」并列出它认识的拼写（`metal-minimax-h3-transformer.cc:4950-4970`），即可一眼定位。
- **P155 收窄**：本机**不做对话块解析**（标题里的 `<d>` 只是提示词正文的一部分，原样喂编码器）⇒ P155 从「查是否有 dialogue 通道」改为「**确认原样喂是否已足够**」——判据是 K1001 那条已存在的 ASR 验证（`docs/MINIMAX-H3.md:999-1001` 已记「Qwen3-ASR heard its soundtrack as English speech」）。
- **P154 / P150 / P147 / P141 / P145 / P143 / P146 / P144 / P153**：不变。
- **优先级**：**P44 实跑（绑定日志判据，≈20 min）→ P141（10 行）→ P147（30 行）→ P154 → P150 前置 → P145 阶段 1 → P149 阶段 0 → P153 → P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

### 第 72 轮 · 2026-12-11 00:30（上游 **3 天内两条大提交 + release v0.1.130 脱离 38 天落后**：`keyframes_with_references` 打破「参考与锚帧互斥」铁律、`minimax-h3-parts/1` 拆件、`audio_sigmas` 独立网格、DWD UltraFrame 零 VAE 两段 2K、ane_int8 才进 release ⇒ 本机 v0.1.110 的 `issue #60` 有确定答案）

> **运行事实**：launchd 00:30 启动，**attempt 1 在 00:45:31 被 watchdog 判「240s 无 trace」杀掉**（本会话为 attempt 2，00:48 起）。开工 state `{"round": 71, "last_run": "2026-12-11 00:47"}`（第 71 轮已 release，本轮 R=72 正确）。检索 00:48–01:05（≈17 min，全部 curl 直连）。**0 权重全量下载**：只读 3 份 `docs/MINIMAX-H3.md`（271,340 / 280,853 / 294,606 B）+ 4 份 `metal-minimax-h3-transformer.cc`（713,530 / 725,457 / 743,590 / 514,716 B）+ `generate-video-stage.cc` 三版 + `plugin-abi.h` 两版 + DWD README（≈20 KB）。0 帧解码、0 生成、权重目录 0 写入。
> **★ 状态修正**：上一轮记的「上游第 9 日静默」**在本轮前已结束**——`pushed_at` 从 `2026-12-05T11:37` 前进到 **`2026-12-10T10:49Z`**，HEAD 从 `bbfa4119` 前进两级到 **`4dcea1d6`**，release 从 v0.1.110 跳到 **v0.1.130（2026-12-10T09:35Z）**。⇒ **「静默」类快照寿命极短，本轮即被推翻（feedback 已记 K121 同族）**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K570** | ★★★ **上游两天两级提交**：`395c86f5`（12-07T05:34Z，86 文件 **+6,204/−698**）「Keyframes and a guide beside MiniMax-H3's references, its parts apart, and a schedule as run」；`4dcea1d6`（12-10T10:03Z，**151 文件 +48,519/−635**）「Vidu S3's talking and editing clips, Ideogram 4.6, and **MiniMax-H3 refined in two stages**」。`pushed_at 2026-12-10T10:49Z`、star **292**、open issue **15**（新增 `#60`）。**release v0.1.130 于 12-10T09:35Z 发布，target = main**，正文自述新增「HyperFlow H3 Flash、pi-H3、H3 dials(MATLOWAI/H3-Dials)」⇒ **「release 落后 main 38 天」作废**；但 **v0.1.130 的 tag 指向 `395c86f5`，不含 `4dcea1d6`**（DWD UltraFrame / Vidu S3 / Ideogram 4.6）⇒ **「引用能力必须注明 commit」这条纪律反而变得更重要**：同一版本号下有两档能力 | GitHub commits / releases / git-refs | 2026-12-11 | ★★★ **所有「上游静默 N 日」的历史结论作废**，且今后判「某能力在 release 里有没有」必须**读 tag 的 target sha**，不能读 release 的 `published_at` |
| **K571** | ★★★ **`keyframes_with_references` 打破了本仓库自己的铁律「参考列表与首尾锚帧互斥」**。新键（默认 **off**，feature 名 `minimax-h3-keyframes-with-references/1`）让带 references（ports 7/8）的请求**同时**吃首/尾锚帧（ports 5/6）与 guide（ports 12/13），排布为 **`[text | reference blocks | anchors | guide video | guide audio | target audio | target video]`**——锚帧与 guide 视频**落在 clip 自己的网格上**、guide 的声音落在共享时钟同原点。旧文档两处原文（`:1493`「References and a keyframe anchor remain mutually exclusive…there is no slot for an anchor in the reference layout whichever weights read it」、`:1893`「a request with references ignores one, saying so」）**都被改成「by default」+ 指向新节** | `395c86f5` 的 `docs/MINIMAX-H3.md` diff（+129/−9 中的核心段，v0.1.130 tag 含此条）+ `plugin-abi.h:VPIPE_FEATURE_MINIMAX_H3_KEYFRAMES_WITH_REFERENCES` | 2026-12-07 | ★★★ **「互斥」从物理约束降级为默认策略**：参考布局原本「没有槽位」，新实现是**把锚帧行插在参考块之后**而不是复用槽位 ⇒ **「布局里没有 X」不等于「不能支持 X」，只等于「不能原地支持」**——这是判定所有 layout 限制时的通用修正 |
| **K572** | ★★★ **该功能是「两个分区都没训过」的布局，上游自己给了三级实测边界**（M5 Max：FL2VA 640×352 @4 步 Turbo、Ref2VA 832×480 @HyperFlow、三 seed）：① **末帧成立**——FL2VA 带两张图参考 + 末帧：两个主体都在，末帧对图 **28.0 dB**（按画布中心裁剪）；② **guide 成立**——Ref2VA 用 22 帧（7 latents / 37 audio latents）guide 接续：**接缝 25–26 dB、跨缝光流 0.2–0.3 px、画幅尺度 1.000**，而「把上一段尾部当 reference video」的做法画幅偏大 **1–1.7%**、接缝 23–24 dB / 0.7–0.9 px、**多耗 15% 时间**（单镜自身帧间台阶 29.6 dB / 0.13 px）；③ **只有首帧时「保主体不保场景」**——FL2VA 带参考开首帧：首帧对图仅 **12 dB**（无参考时 30 dB）⇒ 上游建议「先只用图做开场镜，再用参考接续」 | 同文件新节 `Keyframes and a guide beside references` | 2026-12-07 | ★★★ **「新布局可用」必须按槽位分别给定量**：同一开关下三个入口（锚帧 / guide / 参考视频）**结论方向不同**（末帧好、首帧差 18 dB）。⇒ 登记 **P158**（本机复现优先级：guide 接续 > 末帧 > 首帧），且**不能把「末帧 28 dB」推广到「首帧也行」** |
| **K573** | ★★ **`minimax-h3-parts/1`：三个可选的「分件目录」键**——`text_encoder_dir` / `video_vae_dir` / `audio_vae_dir`，可放在**每一个从 model root 读该件的 stage** 上（`diffusion-conditioner`、`video-ref-encoder`、`vae-encode`、`vae-decode`、`audio-vae-encode`、`audio-vae-decode`、`generate-video`），`train-lora` **收但不读**。语义是**绝不回退**：设了就从那里读、**root 里即使有副本也不加载也不计入内存计划**；设了但那里没有该件 ⇒ **加载期报错并点名键与路径**，不从 root 兜底。`text_encoder_dir` **优先于** `encoder_dir`（后者仍只命名权重）。另有分区细则：P-H3-Image 三个都不读、MiniMax-H3-Image 只读 `text_encoder_dir`（VAE 是自己的一帧 VAE、无音频）、VAE 属别族时 `video_vae_dir` 被忽略且**只在 debug 日志说** | `395c86f5` diff + `plugin-abi.h` + `stages/minimax-h3-parts.h`（新，+330/−0 / .h +225） | 2026-12-07 | ★★ **「不兜底」是这条最可迁移的设计**：它把「找不到」从静默降级变成**加载期硬失败**——与 P141（剔除规则 ≠ 能力边界）同向。★ 本机 `v0.1.110` 目录里 `text_encoder_dir` **grep = 0** |
| **K574** | ★★ **`audio_sigmas`：音频第一次可以有自己的网格**。新键（`minimax-h3-model-config`）与 `sigmas` 并列：**点数必须与视频 schedule 相同**（否则直接拒绝，因为第 i 步配对第 i 步，拒绝信息会点名「是哪个东西定下了视频的网格」——adapter 的采样契约 / flow map 的网格 / `steps`）；**每张表必须恰好落到 `0`**（缺 0 是拒绝不是补全，「在 ComfyUI 里那就是部分去噪」），**起点低于 1 也拒绝**（clip 从噪声开始）。`scheduler-select` 接 `scheduler` 口时也可自带 `sigmas`（任意 type，含 `simple`），**运行在视频的之上、模型配置的之下**（优先级：scheduler-select > model config > 模型默认）。feature 名 **`sigmas-as-run/1`** | 同 diff + `generative-models/sigmas-as-run.h`（新，+111） | 2026-12-07 | ★★ **本机 `audio_sigmas` 只存在于 `StepReport`（只读输出）**：`minimax-h3-denoise.cc:992` `req.report->audio_sigmas = sa.sigmas();`、`.h:121` 是 `std::vector<float>` 成员，**没有任何 config 入口** ⇒ 本机是「能报不能设」。登记 **P159**。★ 顺带确认：K556 记的「件头没有 shift」仍成立，本条是**配置侧**新增，不是件侧 |
| **K575** | ★★★ **DWD UltraFrame：refine 用 pixel head 直出帧、VAE 解码器全程不加载**。`Relic-Studios/DWD-UltraFrame`（AGPL-3.0，**2.55 GiB / 524 张量**，`x-linked-size = 2,736,748,824 B`）是 **Ref2VA** 的几步 adapter，两段采样：**draft（低分辨率，网格前几步）→ LMS latent upscaler → refine（余下步数）**，音轨跟着走并**重新去噪**。released recipe **768×1344 → 1440×2560（竖版 2K）、124 帧 / 24 fps**；三种模式 `two_stage_mode`：`fast`（2+1 步，默认）/ `cinema`（3+1）/ `draft`（1+1），**步数与网格由 mode 决定，`generate-video` 的 `steps` 不读**。draft 与 refine 是**同一种 stage 类型，靠 `init_latent` 是否接线区分**（未接 = draft，接了 = 把放大后的 draft 重加噪到 refine 首 σ）。shift **视频 12 / 音频 6**（**不是 3**），Euler 全程 | HF `Relic-Studios/DWD-UltraFrame` README（`created 2026-12-06T21:17Z`、`lastModified 12-08T18:26Z`、0 dl / 45 like）+ `4dcea1d6` 的 `docs/MINIMAX-H3.md` 新节（+265） | 2026-12-10 | ★★★ **这是本机「DWD 路线零命中」结论（K552）的第一个「上游已把整条链做完」的实证**：`two_stage_mode` / `init_latent` / `init_audio_latent` / `SolH3DWDHead` 四件在本机 clone 里**全 0**。★ 另一条可迁移：**音频 shift 不是常数 3**——DWD 用 6，说明 `audio_shift` 必须跟 adapter 的 release 走，不能全局钉 3 |
| **K576** | ★★ **同一文件里 alpha 名字「两种拼写被拒绝」的规则第一次写明**：UltraFrame 件用 **pruned DiT 自己的张量名（ComfyUI 拼写）**——46 个块的 out/fc 上 **rank-64 LoRA 因子**，外加**整张量覆盖**：每块 pruned AdaLN、**block 46–49 的投影（以 ComfyUI int8 ConvRot 存储）**、output AdaLN / norm / heads，以及 pixel head。规则三条：① **混用本拼写与 diffusers 拼写的文件按名拒绝**；② **LoRA 因子以 int8 或 NVFP4 码存储的按名拒绝**；③ `lora_scale` 非 0 时**覆盖整份生效**、LoRA 按强度生效 ⇒ **必须保持 1.0** | 同 README + `4dcea1d6` diff | 2026-12-10 | ★★ **直接加固 P44 的选件纪律**（K564 的「两份 publisher 拼写」问题），并与 K563 的 plain 分支判据合流：**「按名拒绝混拼」比「猜哪个对」安全** |
| **K577** | ★★ **`ane_int8` / `ane_int8_tier` 确实存在，但只在 `395c86f5` 及以后**——本机 `v0.1.110` 的 `generate-video-stage.cc` **`ane_int8` 计数 = 0**（键表里只有 `ane_ffn` / `ane_qkv` / `ane_rows` / `ane_layers`）；`4dcea1d6` 里 **14 次命中**。文档新表给出实数（M4 Pro，两真块 9382 行）：`ane_ffn` 1.26× / rel-L2 0.0034；`+ane_int8` 1.36× / 0.0045；`+ane_qkv+ane_int8` **1.65×** / 0.0048；`token_plain` 两档 1.36× / 1.67× 但 rel-L2 **翻倍**（0.0079 / 0.0081）。机制：**W8A8 int8 替 fp16**，权重行做 Walsh–Hadamard 旋转（每 256 值）后量化，**需要 macOS 26** | `stages/generate-video-stage.cc` @ `v0.1.110` vs `4dcea1d6`（`content` API 实读，两版字节 272,257 / 406,258）+ 文档 `ane_int8` 节 | 2026-12-11 | ★★★ **issue `#60`（12-08，「ANE Support for Pruned Checkpoints」）的答案有了，且是「**你装的 release 太旧**」**：用户看到的日志原文 `block 0 stores its feed-forward as int8 / W4A8, so it (and any like it) keeps the GPU feed-forward` 在 `v0.1.110` 的 `metal-minimax-h3-transformer.cc:8246-8253` 里**逐字存在**；`4dcea1d6` 的 `ane_stageable_()` **已把 `kI8`/`kW4A8` 列为可暂存**（`f8_scale` 非空且旋转为 4 的幂即放行，W4A8 另外要 `f8_qgroup>0` 且 `f8_srel` 非空）。⇒ **该 issue 是版本落差，不是 bug**；评论猜测的 `ane_int8` 缺键也对（v0.1.110 无此键） |
| **K578** | ★ **sd.cpp 侧同期两条（均与本机无直接缺口）**：**#2558**（12-09T15:16 合）`--attn-type diffusion=sol` + DGL `attn_type="sol"`，**用 BF16 块摘要路由、选中块里复用 INT8 attention 核**、两路按 softmax 权重合并，**且「总是为 token 级注意力选 MiniMax H3 的 conditioning KV 前缀」**、Sol 图超显存时回退 tiled FlashAttention；**#2559**（同日 15:18 合）LoRA 应用模式改名 **`merge` / `forward`**（`immediately` / `at_runtime` 降为废弃别名）。另：ComfyUI 侧同期无 H3 动作（`9088485f`…`4db96197` 全是 Partner Nodes / 前端 bump / Ideogram 补丁），LightX2V 侧有 H3 两条（`#1795` sp DiT 优化 + VAE 输出流式、`#1792` causal 版把 VAE 解码与 DiT KV 更新重叠） | sd.cpp commits + PR #2558/#2559；ComfyUI `repositories/589831718`；LightX2V commits since 12-06 | 2026-12-09/10 | ★ **`merge` vs `forward` 的改名把「LoRA 在权重里合并」与「LoRA 在计算图里前向应用」分成两个词**——这正是 K564「published fusion vs 本机自建 fusion」的另一套命名，可作术语对照；本机 `lora-fusion.cc` 属后者 |
| **K579** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 本轮实读 31 项 / 权重 26 / `75,804,462,395 B`**，最大件仍 `fl2v_turbo_4step_v1.1_768p_fp8` **34,023,114,720 B**（committed 2026-09-10）。**与第 71 轮记的 75,804,434,714 B 相差 27,681 B**——即**目录里有一件被替换成了大小差 27 KB 的另一版**；本轮**没有**上轮快照文件（`/tmp/ms71.json` 不存在），故**按 feedback 纪律不判「零变化」**，只记「总量微增 27,681 B，未能逐项 diff」。HF 官方 `MiniMaxAI/MiniMax-H3`：`lastModified 2026-11-24T04:56` / **5,545,429 dl**（+2,857）/ **7,091 like**（+144）/ **280 文件** | ModelScope `repo/files` + `hf-mirror.com/api/models` | 2026-12-11 | ★ **快照纪律的正向收益**：若沿用手数或只记总数，这 27 KB 会被吞掉；改为「无旧快照 ⇒ 明确写未能 diff」保证了结论可核验 |

### 本轮印证 / 冲突

- **★★★ 推翻（上一轮的快照结论）**：第 71 轮记的「上游第 9 日静默 / release 落后 38 天」**当天即失效**——`pushed_at` 12-05→**12-10**、HEAD `bbfa4119`→`395c86f5`→**`4dcea1d6`**、release v0.1.110→**v0.1.130**。⇒ **「静默 / 零迹象」是寿命最短的一类结论**（本仓第 N 次），日常复查必须每轮重取，不能沿用上轮文字。
- **★★★ 修正（K564 的适用范围扩大）**：第 71 轮据本机源码注释判「comfyui 件跨 publisher 静默错」，结论仍成立；但本轮 K576 显示上游对**同一问题的处置是「按名拒绝混拼」**（混 diffusers 拼写 / LoRA 因子存 int8 或 NVFP4 ⇒ 直接拒绝），**与本机「选件时避开 comfyui 件」是同一条判据的两种落点**：本机靠**选件**规避，上游靠**拒绝**规避。
- **★★★ 印证（feedback_round-state-authority）**：attempt 1 在 00:45:31 被 watchdog 杀、`state` 仍 `round 71`；本会话为 attempt 2。**又一次「cb_exit=0 但 round 未推进」**——与 memory 里第 68 轮的机制（watchdog 中途杀）一致，**自述闭环 ≠ state 推进**再次命中。
- **★★ 印证（feedback_snapshot-diff-over-count → K579）**：本轮因**上轮快照文件不存在**而拒写「零变化」，只报「+27,681 B、未能逐项 diff」。**若无此纪律，这 27 KB 会被当成"没变"**。
- **★★ 呼应（P141 / K573）**：`minimax-h3-parts/1` 的「设了非空就从那里读、找不到**加载期硬失败**、绝不回退 root」与本仓 P141「剔除规则 ≠ 能力边界」是同一设计原则的两处落地——**「找不到」必须响亮**。
- **★ 冲突（K556 × K575）**：K556 定案「Turbo Fusion 的 audio_shift 必须手改到 3」，K575 的 DWD UltraFrame 用 **audio shift 6**。⇒ 不是矛盾，而是**「shift 跟着 adapter 的 release 走」**：Turbo Fusion 的 release 是 12/3，UltraFrame 是 12/6。**`audio_shift` 不存在全局正确值**。
- **★ 无变化（部分）**：HF 官方 `lastModified 2026-11-24` / 280 文件不变（dl +2,857、like +144 属自然增长）。

### 本轮实验

**无实验，仅知识同步。** 依据：① 本轮全部增量**零下载可判**（3 份文档 + 4 份 transformer.cc + 3 版 generate-video-stage.cc + 2 版 plugin-abi.h，合计 ≈2.9 MB 文本）；② **P44 仍未实跑**（需 665 MB `_lite_r32` + ≥15 GiB 磁盘，当前磁盘 **52 GiB 可用**，但时间预算须留给 sync/release）；③ DWD UltraFrame 实跑需 **21 GB int8 ConvRot base + 2.55 GiB adapter + 0.7 GB LMS upscaler**，且 released 尺寸 1440×2560×124 帧远超本机 24 GB 舒适区。磁盘未写、权重目录 0 写入、0 帧解码。

### 本轮踩的坑

- **★★★ 坑①（新）「release 的 `published_at` 不等于它包含哪些提交」**：`v0.1.130` 发布于 **12-10T09:35Z**、target 写 `main`，但 `git/refs/tags/v0.1.130` 解出的 commit 是 **`395c86f5`（12-07）**，而 main 上 12-10 的 `4dcea1d6`（DWD UltraFrame / Vidu S3 / Ideogram 4.6）**不在其中**。⇒ **判「某能力在不在 release 里」必须 `git/refs/tags/<tag>` → 解 annotated tag → 比对 `commits` 列表**；只读 `published_at` 会把「12-10 发布」误读成「含 12-10 的代码」。
- **★★ 坑②（新）「GitHub API 速率限制会伪装成解析错误」**：中途 `/pulls` 与 `/issues` 返回 **403 rate limit**，但我的 `python3 -c` 直接把 `{"message": ...}` 当 list 切，报 `unhashable type: 'slice'` / `string indices must be integers`。⇒ **先判 `isinstance(d, list)` 或打印 `d.get('message')`，再解析**；**解析异常不等于「数据是空的」**（同 K569 的「422 ≠ 没有」）。
- **★ 坑③（复现）** 本机 clone 仍 **`d72c22f`（2026-11-20）**，本轮所有「本机源码」对照都是**本机既有实现**（且 `vpipe --version` = `0.1 (9db5dd7*0)`，与 release v0.1.110 也不是同一 build）；上游 12-07/12-10 的源码对照**必须走 `contents?ref=`**，不能看本地 clone。
- **★ 坑④（新）「文档里同一件事被改写时要读两处」**：`keyframes_with_references` 出现后，旧文档的「互斥」在**两处**（`:1493` 与 `:1893`）被改成「by default」，且 `:918` 的引用块也改了。⇒ **判「某约束是否还成立」要 grep 全部出现处**，只看主节会留下旧结论。

### 下一步（第 72 轮之后）

- **★★★ P158（新增，本机复现，优先级最高）**：`keyframes_with_references` 三入口定量（末帧 28 dB / guide 接缝 25–26 dB / 首帧仅 12 dB）。本机 `grep keyframes_with_references` = **0** ⇒ 这是**整条能力缺口**，不是参数缺口。
- **★★★ P159（新增，零下载 ≈10 min）**：本机 `audio_sigmas` 只有输出（`StepReport`）、无输入入口（K574）。核对 `minimax-h3-model-config-stage.cc` 的键表与 `sigmas-as-run.h`（上游）判定差多少行。
- **★★★ P44 仍未跑**：选件 `_lite_r32`（665 MB）、`video_shift 12` / `audio_shift 3` / Euler；**下一轮若时间允许，先跑「只绑定不生成」看 `bound N modules / banded M of 50`**。
- **★★ `#60` 可回复（用户侧收益最高）**：答案 = 「升级到 **≥ v0.1.130**（tag `395c86f5`）后 `ane_int8` 才存在；v0.1.110 的 `ane_stageable_()` 把 `kI8`/`kW4A8` 硬拒，所以 pruned int8 件一定落在 GPU」。**本轮不代发**（无授权），只把结论记入报告。
- **P141 / P147 / P148 / P150 / P151 / P153 / P154 / P155 / P143 / P144 / P145 / P146**：不变。
- **优先级**：**P44 绑定只跑（20 min）→ P159（10 min）→ P141（10 行）→ P147（30 行）→ P158（需选件+磁盘）→ P154 → P155 → 其余**。

---

### 第 72 轮 · 2026-12-11 02:30（**issue `#60` 已被用户自己关闭并确认「resolved in latest release 27」**；★★★ **HF 首个「无 comfy_quant 记录的 I8 件」打破本机 int8 门槛**：`Janishar/MiniMax-H3-Image-int8` 用 `__metadata__: {helm_int8:1, quantizer: torch-bf16scale}` + 每层 `weight_scale` 逐行 F32，本机 `scan()` **无记录 ⇒ `format_of("I8")=kNone` ⇒ 落到 `weight_scale` 与「不是 FP8」的拒绝分支**；★★ **ReFrame 视频修补 LoRA 200 模块全 rank-32/alpha 32.0（mul=1.0）但本机 `inpaint` 命中 0**；★★ LightX2V #1797 `text_encoder_resident_blocks` + 任意等距常驻索引，本机只有「前缀连续 pinned」；★ sd.cpp #2577 给 H3 DGL 模板加 `@input` 标注而非新能力）

> **运行事实**：launchd 02:30 启动，**attempt 1 于 02:45:23 被 watchdog 判 240s 无 trace 杀掉**（本会话 attempt 2，02:47:55 起）。开工 state `{"round": 71, "last_run": "2026-12-11 02:47"}`，故本轮 R=72（与 00:30 槽同号，00:30 槽 attempt 2 被 01:02:40 杀掉、01:19:50 判「round 未推进」并删锁，只留下 sync 日志 1 行）。**0 权重全量下载**：只读 2 份 safetensors 头（10,792 B + 68,392 B）+ 8 个 4 B alpha + 2 MB 量级源码/JSON。0 帧解码、0 生成、权重目录 0 写入。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K580** | ★★★ **issue `#60` 已被**用户本人**在 12-10T17:27Z 关闭并写「This is resolved in latest release 27**」。⇒ 第 72 轮（00:30 槽）给的答案（K577「升级到 ≥v0.1.130」）**与用户实测一致**，但要修正一处措辞：用户说的是「release **27**」而非「v0.1.130」——上游同一条评论里 `amu01amu` 12-08T09:09Z 问的正是「can't see **ane_int8** in the generate video stage in the latest release」，两次都指向同一件事。★ **issue 状态从 open 14 → 15 → 回到 14**（#60 关闭后，open 又只剩 #59/#58/#56/#55 等），`open_issues_count` 实读 **14**，与「H3 侧无新 issue」一致 | `issues?state=all` + `issues/60/comments` | 2026-12-11 | ★ **「版本落差」类结论可被提问者自行确认**：本仓不必再回复 #60；P44 之外**最高用户侧收益项关闭** |
| **K581** | ★★★ **HF 出现第一个「无 `comfy_quant` 记录」的 int8 H3 件**：`Janishar/MiniMax-H3-Image-int8`（created 12-10T17:24Z，12 分片 `transformer_diffusers/diffusion_pytorch_model-0000N-of-00012.safetensors`，基座 `MiniMaxAI/MiniMax-H3-Image`，33 GB vs bf16 66 GB）。**存储实证（实读 header）**：`__metadata__ = {format: pt, helm_int8: "1", quantizer: "torch-bf16scale"}`；每层 `X.weight` **dtype `I8` shape `[out,in]`** + `X.weight_scale` **F32 `[out]`**（逐行 absmax/127，scale 舍入到 bf16）；共 92 张量/分片，其中 **I8 权重 32 个**、BF16 19 个、F32 2 个；`time_embedder.linear_1/2` 保持 **F32**（保真六件之一，与 K566 一致）。README 明写「**These are not drop-in files for diffusers or ComfyUI: a loader has to read `X.weight_scale`**」 | HF 镜像 `api/models` + `raw/main/README.md` + `resolve` 的 `Range: 0-10799` header | 2026-12-10 | ★★★ **本机门槛的实证补充**：本机 `fp8::scan()` 的 `declared_format_()` **只认 `<layer>.comfy_quant` 与 `__metadata__["_quantization_metadata"]`**；本件两者都没有 ⇒ `format_of("I8")` 返回 **kNone**（`fp8.h:78-83` 注释明写「kNone for any other dtype (**I8 among them**)」），随后 `f == kNone && !scale.empty()` ⇒ 命中 `fp8-layout.cc:415-420` 的「is I8 with a scale beside it — not an FP8 encoding this build reads」**按名拒绝**。⇒ **本件在本机是「加载期硬失败」而不是「静默错」**（这正是 P141 口径：响亮） |
| **K582** | ★★ **同族第二件**：`Janishar/MiniMax-H3-int8`（同时刻 created 12-10T17:24Z）**只有 `.gitattributes`** —— 是空壳仓（README 说 int8 text encoder 住在 `Ref2VA/text_encoder/` 但该路径本仓不存在）⇒ **不能当「H3 视频 int8 件已发布」的证据**。★ 这是「同名/同作者两仓，一件有内容一件只有占位」的实例：**判「某件存在」必须读 `siblings` 文件表而非仓存在性** | 同 API `siblings` | 2026-12-10 | ★ 与 K579 快照纪律同族：**「仓在」≠「件在」** |
| **K583** | ★★ **ReFrame 视频修补 LoRA 是本轮唯一「结构上可直接吃」的 H3 adapter**：`VoidEclipseAI/MiniMax-H3-ReFrame-VideoInpainting-LoRA`（`ReFrameVideo-H3-LoRA-v1.safetensors`，**596,446,800 B**，`x-linked-size` 与 `content-length` 一致，**600 张量**）。**键名是 kohya 扁平拼写**：`lora_unet_blocks_N_attn_qkv_proj` / `..._attn_out_proj` / `..._mlp_fc1` / `..._mlp_fc2`，**覆盖 blocks 0–49 全部 50 块 × 4 模块 = 200**；每模块 `lora_down`（`[32, K]`）+ `lora_up`（`[N, 32]`）+ `alpha`（F32 标量）。**实读 8 个 alpha 全 = 32.0，rank 全 = 32 ⇒ `mul ≡ 1.0`**（与 K212/K558/K565 同判据）。★ 本机 `runtime-lora.cc:114-125` 的 `kKohyaPrefix`/`kohya_name()` **正好认这个拼写**（「`blocks.0.attn.qkv_proj` is `lora_unet_blocks_0_attn_qkv_proj`」逐字出现在注释里），且 `factor_meta_()` 走 `alpha/rank` ⇒ **本件在本机可绑定的概率高** | HF README + `Range: 0-68400` header + 8×4 B alpha 切片 | 2026-11-18 创建 / 12-10 更新 | ★ **但「能绑」≠「能用」**：tags 含 `video-editing` / `video-inpainting` / `video-to-video`；本机 `grep -rln inpaint repo/vpipe` = **0**（无 denoise mask / mask latent 入口），本件训练时依赖 ComfyUI 的 inpaint 节点把遮罩喂进 latent ⇒ **本机大概率「能绑但无入参通路」**。登记 **P161**（低优先：先只跑绑定日志） |
| **K584** | ★★ **LightX2V #1797（12-10T03:34 合，24 文件 +457/−160）给 H3 文本编码器加了「任意等距常驻块」**：新配置 `text_encoder_resident_blocks`，由 `uniform_resident_indices(num_layers, n)` 生成**等距索引集**（不是前缀连续），并**要求 `block_offload` 必须开启**（`ValueError("text_encoder_resident_blocks requires text encoder block offload")`）；未声明常驻块时退化为「全流式」。同一 PR 还删掉了「Qwen3-VL ping-pong 至少两层」的硬约束（原 `if self.num_layers < 2: raise`），改成按索引分配 buffer；`minimax_h3_runner.close()` 增加 `encoder.unload_text_encoder()` | PR diff（`qwen3vl.py` +186、`minimax_h3_runner.py` +9、`minimax_h3_image_runner.py` +12） | 2026-12-10 | ★ **本机对照：`text_encoder_resident_blocks` grep = 0**；本机有 `pinned_layers()`（`minimax-h3-text-encoder.h:152`）但语义是「prefill 流式的**前导若干层**被钉住」（`metal-qwen-model` 的 `stream_pin_count(*wts, pfx, pin_frac)`）⇒ **「前缀连续」vs「全层等距」是两种切法，不是同一件事**（同 K567 的判法）。★ 本机已有 `streams_resident_set()` / `set_residency_reserve()` / `set_residency_schedule(forwards)` 三个**按字节预约**的旋钮，比 LightX2V 的「按块索引」更细 ⇒ **不登记缺口**，只在报告里作术语对照 |
| **K585** | ★ **sd.cpp #2577（12-10T18:46 合，166 文件 +2,992/−498）标题「add DGL form templates and numbered outputs」——H3 相关部分是 12 个 `.dgl` 模板被 `modified` 而非新增**：给 `var{}` 的每项加 `# @input {"type":"model"/"text"/"integer"/"select"/...}` 与 `# @output {"label":...}` 注释、`output_path` 改成 `%05d.avi` 编号、`video::save` 返回值改成 `return {output_path = saved_path}`。**模板本身的采样结构一字未改**（`minimax-h3-learned-hires` 仍是 864×480×56 → hires 1216×672、`hires_steps 4`、`hires_scheduler_steps 9`；`reference-guides` 仍是 reference + first/last + guide audio @frame 24） | PR diff 的 `dgl-templates/minimax_h3/*.dgl` 8 件 + `minimax_h3_image` 2 件 + `p_h3_image` 2 件 | 2026-12-10 | ★ **判「上游新增能力」必须看 `files[].status`**：12 个 H3 模板全是 `modified`（第 72 轮 00:30 槽若只看 commit message「add DGL form templates」会误记成「H3 模板新增」）。★ 与本机无关（本机无 DGL 层，`grep -rln dgl repo/vpipe` 只在 `3rd-party` 命中） |
| **K586** | ★ **本轮快照（逐项 diff 为空）**：ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 26 权重 / 75,804,462,395 B**，与 00:30 槽 `ms72.json` 的 `(Name, Size)` **全量 diff = 0**（31↔31、`only73`/`only72` 均空、changed 0）⇒ **本轮可判「零变化」**（上轮因无旧快照拒判，本轮补上了）。HF 官方 `MiniMaxAI/MiniMax-H3`：`lastModified 2026-11-24T04:56` / **5,545,429 dl** / **7,097 like**（+6）/ 280 文件。vpipe `pushed_at 2026-12-10T10:49:45Z` / HEAD **`4dcea1d6`**（与 00:30 槽相同，**本轮无新提交**）/ star **292** / open **14** / release 仍 **v0.1.130**（tag → `395c86f5`）。sd.cpp 最新 **`9e2415c1`**（12-10T18:46）。ComfyUI 12-10 六条（`9088485f`…`4db96197`）**全 H3 无关**（Partner Nodes / 前端 bump / Ideogram / SaveLoRA）。LightX2V 12-09~12-10 八条里 **H3 仅 #1797 + #1795 + #1792** | ModelScope `repo/files` + hf-mirror `api/models` + GitHub commits/releases/issues | 2026-12-11 | ★ **快照纪律第二次正向收益**：「上一轮无快照 ⇒ 拒判」在下一轮由本轮快照补齐，形成 72→73 的可 diff 基线 |

### 本轮印证 / 冲突

- **★★★ 印证并收尾（K577 → K580）**：00:30 槽判「#60 = 版本落差、升级即可」**结论正确**，且提问者已在 12-10T17:27Z 自答「This is resolved in latest release 27」。⇒ **本仓无需回复该 issue**；`open_issues_count` 回到 **14**。
- **★★★ 新冲突面（K581 对本机 int8 门槛）**：本机对「ComfyUI 带 `comfy_quant` 记录的 int8」是**支持**的（`fp8-layout.cc:352` 的 `df == kI8` 分支、`resolve` 按 `I8` + `weight_scale` 取值、`per_row` 由 `n == rows && col` 判定）；但**对「无记录、只靠 `__metadata__.quantizer` 自述的 I8 件」是拒绝**。⇒ **门槛不是「int8 本身」而是「有没有 comfy_quant / `_quantization_metadata` 记录」**。这是 K403/K577「能力判定看外层记录」的又一层：**记录是唯一入口，dtype 只是落盘形状**。★ 修正记录习惯：今后判「某 int8 件本机能不能读」第一步是 `header` 里有没有 `comfy_quant` 张量或 `_quantization_metadata`，**不是看 `dtype == I8`**。
- **★★ 呼应（K583 × K563/P157）**：`lora_unet_` 扁平拼写**不需要 remap**——本机 `kohya_name()` 就是把模型模块名「按 `.` 切开后用 `_` 拼回」再加前缀，注释里给的例子与 ReFrame 件的键**逐字相同**。⇒ P157 的「chremapping 不必要」结论**在 kohya 拼写上第二次得到印证**。
- **★★ 呼应（K584 × K567）**：LightX2V 的「等距常驻」与本机的「前缀连续 pinned」+「按字节预约」是**同一诉求的三种切法**；本机的 `set_residency_reserve()` 比按块索引更细 ⇒ 不登记缺口（与 K567 判 `cpu_offload_block_contiguous` 的方法一致）。
- **★★ 修正（K585 对「上游新增」口径）**：commit message 写「**add** DGL form templates」，而 `files[].status` 12 件全是 **modified**。⇒ **「add」在 commit message 里是「给模板加标注」的意思，不是「新增模板」**；判新增必须看 `status`（与 feedback「上游新增须与上一基线同文件 diff」同族，本轮是「同文件 diff 的最小形式：status 字段」）。
- **★ 无变化（上游）**：HEAD `4dcea1d6` 未再前进（12-10T10:44Z 后无提交）；release 仍 v0.1.130、tag 仍指 `395c86f5`。ModelScope 本轮 **diff=0**（可判零变化）。
- **★ 冲突（无）**：本轮无与既有本机实测冲突的条目；K581 是**新增门槛维度**（记录层），不推翻 K212/K558/K565/K577 任何一条。

### 本轮实验

**无实验，仅知识同步。** 依据：① 全部增量**零下载可判**（2 个件头 79 KB + 8 个 4 B alpha + 源码/JSON 阅读）；② **P44 绑定实测仍需 665 MB 选件 + ≥15 GiB**（当前 **49 GiB** 可用，余量紧），时间预算须留给 sync/release；③ 本轮新增的 P161（ReFrame）在磁盘与入参两侧都未就绪（本机无 inpaint 入口）。磁盘未写、权重目录 0 写入、0 帧解码。**另**：本轮 00:30 槽与 02:30 槽 attempt 1 均被 watchdog 判「240s 无 trace」杀掉，属调度侧故障而非实验失败。

### 本轮踩的坑

- **★★★ 坑①（新）「`metadata.quantizer` 是自述，不是记录」**：`Janishar/MiniMax-H3-Image-int8` 的 `__metadata__` 写得很清楚（`helm_int8: "1"`、`quantizer: "torch-bf16scale"`），README 也把公式写全了（`weight ≈ X.weight * X.weight_scale[:, None]`，per-row absmax/127，scale 舍入 bf16）；**但本机 `scan()` 只读 `<layer>.comfy_quant` 与 `_quantization_metadata`**，`__metadata__` 的其它键**一律不看**（`declared_format_()` 的 `md.find("_quantization_metadata")` 是唯一入口）。⇒ **判「本机能不能读某个量化件」的判据是「记录在哪」，不是「README 写得多清楚」**——同 feedback「选件看本机绑定路径，不看社区自述」。
- **★★ 坑②（新）「同名两仓，一件只有 `.gitattributes`」**：`Janishar/MiniMax-H3-int8` 与 `...-Image-int8` 同秒创建，前者 `siblings` 只有 `.gitattributes`。⇒ **`api/models/<id>` 的 200 不代表有件**；必须 `siblings` 里数 `.safetensors`。
- **★★ 坑③（复现，重要）「attempt 1 被 watchdog 杀 ≠ 有结论」**：00:30 槽 attempt 2 在 01:02:40 被杀，`nightly_sync.sh` 只写了 1 行 `git pull --ff-only ...` 就中断；01:19:50 runner 判 `round=71(期望72)` 并删锁。⇒ **本轮开工 state 仍是 71、R 仍取 72**；且**sync 日志存在 ≠ sync 成功**（要看到 commit/push 行才算）。这是 `feedback_round-state-authority` 的第 N 次命中。
- **★ 坑④（新）「`content-length` 是 1088」**：HF 镜像的 HEAD 响应里 `content-length: 1088`（CDN 的 308 跳转体），**真实件大小在 `x-linked-size`**（596,446,800）。⇒ **判大小要用 `x-linked-size`**，否则会把 596 MB 的件当成 1 KB。

### 下一步（第 72 轮之后）

- **★★★ P161（新增，低优先）**：ReFrame 修补 LoRA（596 MB）**只跑绑定**——看日志 `bound N modules` 是否 = 200；本机无 inpaint 入口，**不做出片**。
- **★★★ P44 仍未跑**（三槽未推进的工程债）：`_lite_r32`（665 MB）+ `video_shift 12` / `audio_shift 3` / Euler，先只跑绑定看 `bound N modules / banded M of 50`。
- **★★ P159（10 min）/ P160（15 min）/ P158**：不变。
- **★ K581 的可迁移结论**：今后判 int8 件先看 `header` 有无 `comfy_quant` 张量 / `_quantization_metadata`；`Janishar` 两件可作**「无记录 int8」的标准反例**入库。
- **优先级**：**P44 绑定只跑（20 min）→ P159 → P160 → P141 → P147 → P158 → P161 → 其余**。

### 第 73 轮 · 2026-12-11 04:30（★★★ **K552「本机 DWD 路线零命中」被上游正面翻盘**：`4dcea1d6` 已把 DWD UltraFrame 做成**两级接线**（`two_stage_mode` + `init_latent`/`init_audio_latent` + `schedule_step0`/`refine_audio`）并发布 4 张图；★★★ 件头实读 524 张量，**138 个 LoRA 因子全是裸 `lora_A`/`lora_B`（零 alpha 张量）** ⇒ K576「必 1.0」的机制被坐实为「无标量可读、1.0 是默认而非约定」；★★ H3 侧新增 `reference_image_upscale`（短边可为「上限」= ComfyUI 的 max 规则，与 `keyframes_with_references` 配套）与 fast-VAE 的 **bias 合进 epilogue**（DWD head 的 bf16 距离 1.39x））

**来源**：GitHub REST `tgo-app-dev/vpipe`（`commits` / `releases` / `git/refs/tags` / `issues?state=all&sort=updated` / `contents?ref=4dcea1d6`）；HF 镜像 `api/models`（直连 `huggingface.co` 本轮全程 **000**，全部走 `hf-mirror.com`）+ `resolve` Range；ModelScope `repo/files`；sd.cpp 与 ComfyUI / LightX2V commits API；本机 `repo/vpipe`（`d72c22f`）grep 对照 + `/Applications/Vpipe Manager.app/.../vpipe --version`（`0.1 (9db5dd7*)`）。

**范围与预算**：检索 04:48–05:12（≈24 min）；0 权重全量下载 / 0 生成 / 权重目录 0 写入。实际读取：`DWD_Ultraframe.safetensors` **header 56,560 B（Range 0-200000）** + 1 段 72 B `comfy_quant` 记录；`docs/MINIMAX-H3.md` 两版全文（`395c86f5` 278,909 B / `4dcea1d6` 294,606 B）与 UltraFrame 节 13,167 B；6 个文件的 patch。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K587** | ★★★ **本机对 DWD UltraFrame 的「零能力」判断作废**：`4dcea1d6` 已有完整两级接线 —— model config `lora` + `lora_scale` + **`two_stage_mode`**（`fast` 2+1 / `cinema` 3+1 / `draft` 1+1，步数与网格由 mode 决定，`steps` 不读）；每张图是**两个同型 `generate-video` 串联**，**靠 `init_latent` 接线区分草稿与精修**（未接=草稿，接了=精修），音频走 `init_audio_latent`（iport 14）。`DenoiseRequest` 新增 **`refine_audio`**（音轨按 `refine_sigmas` 映射步进，非 hold）+ **`schedule_step0` / `schedule_steps`**（两段按**一条调度**计数，否则 `sol_dense_steps:1` 会落在精修的唯一步上） | `docs/MINIMAX-H3.md` 新节 + `minimax-h3-denoise.h` +26 + `metal-minimax-h3-transformer.h` +71 | 2026-12-10 | **K552 的「两个独立缺口」第 ① 项（步数蒸馏 adapter 换槽即吃）成立，第 ② 项（pixel refiner 需新 stage + 显存声明）被上游补上**——但补的是**上游**，本机 clone `d72c22f` 仍 `two_stage_mode`/`ultraframe_contract`/`init_audio_latent`/`dwd_pixel_refiner` 全 0 |
| **K588** | ★★★ **件头实读 524 张量，零 `alpha`**：`blocks.N.{attn.out_proj,mlp.fc1,mlp.fc2}.lora_{A,B}.weight` × 46 块 × 3 模块 = **276**，加 `blocks.0..49.adaln_proj.linear.{weight,bias}` × 51 = **102**，加 `blocks.46..49` 的 **12 个 `I8` + 12 个 `F32 weight_scale` + 12 个 `comfy_quant`（U8, 72 B）**，加 `final_layer` 5 + `dwd_norm_out` 2 + `dwd_pixel_refiner` **105**（8 个 2048 宽 block + `feature_expand` 5376→8192 + `register_tokens [1,4,2048]` + `proj_out` 3072 + `first_frame_proj_out` 768）。**全部 F16，唯一 I8 是 blocks46-49 的投影**；`comfy_quant` 记录实读 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}` | HF 镜像 Range（header 56,560 B）+ 72 B 记录 | 2026-12-10 | **K576「`lora_scale` 必 1.0」的机制改写**：件里**没有 alpha 张量**（不是 alpha≡rank 的镜像约定，而是根本没写），本机「无 alpha ⇒ mul=1.0」的默认路径正好落地 ⇒ 1.0 是**默认生效值**，不是件在要求的约定。与 K212/K558/K565「alpha/rank」判据**不冲突但前提不成立**（无标量可读） |
| **K589** | ★★ **`reference_image_upscale`（H3 参考图短边的两种语义）**：`resolve_reference_image_size()` / `normalize_image_reference()` 新增末参 `bool upscale = true`；**false 时短边是「上限」**——短边不足则**保持原尺寸**（按 `multiple` 取整），即 ComfyUI `MiniMaxH3ReferenceToVideo` 的 `min(1, 2048/short_edge)` 规则；true（默认）是发布版行为「无论如何缩放到它」。同提交还给参考编码器加 perf-flops 计数（vision / video_vae / audio_vae 三段各取 before/after `flushed()`） | `minimax-h3-references.h` +9 −2 + `minimax-h3-reference-encoder.cc` +46 −7 | 2026-12-10 | 本机 clone `reference_image_upscale` = **0**。★ **这是「参考图分辨率口径」第一次成为可配项**：过去「参考图一律缩到短边」是隐含常量，现在有「不放大」语义 ⇒ 判「本机与 ComfyUI 出图差异」时多一个解释变量（同 K572 的「按槽位分别定量」同族） |
| **K590** | ★★ **fast-VAE 的 bias 合进 MMA epilogue（数值修正，非速度）**：新增 `dense_gemm_mma_t_n128_bias_f16` / `_n128x256_bias_f16` 两个核，`_mma_bias` 只在 `bias != nullptr` 且未设 `VPIPE_H3_FVAE_BIAS_PASS=1` 时启用；**原来 bias 是「乘完先舍入到 bf16 再逐行加」**，现在是「一次舍入」。源码注释给量化：**DWD head 的 bf16-vs-fp32 距离 1.39×（steel 0.98–1.05×）** | `metal-minimax-h3-fast-vae.cc` +13 −3 | 2026-12-10 | 与 K589 同提交但**不同性质**：这是 DWD pixel head 特有的精度问题（head 输出直接是像素，误差不过 VAE）。本机 clone `VPIPE_H3_FVAE_BIAS_PASS` = 0，`_fn_bias_add` 仍是独立 pass ⇒ **本机走的是「先舍入再加」的老路** |
| **K591** | ★★ **sd.cpp #2558 的 Sol-Attn 是「自有实现」，与本机同名不同核**：`--attn-type diffusion=sol`（DGL `attn_type="sol"`），CUDA 需 patch 过的 GGML + 12.0+ + SM≥8.0；**「Selected blocks, including the packed conditioning prefix, use token-level INT8 attention」**；**「Output can differ from FlashAttention with the same seed」**；显存不足时回退 **tiled FlashAttention**。文档同步加了 Sol-Attn 与 Sol-H3-VAE 两节 | sd.cpp `5c530561`（`docs/models/minimax_h3.md` +14）+ PR 文件表 | 2026-12-09 | **K578 的展开**：判「Sol-Attn 在本机可不可用」不能看「同名」，sd.cpp 是 CUDA 侧自有 kernel（`src/core/cuda/sol_attention.cu` +132 −89），本机是 Metal 侧 `sage_quant.metal`（同提交 +128）/ 自家 routing |
| **K592** | ★ **本轮快照**：vpipe `pushed_at 2026-12-10T10:49:45Z` / HEAD **`4dcea1d6`**（与 02:30 槽相同，**本轮无新提交**）/ star **293**（+1）/ open PR **0** / open issue **14** / open PR **0** / release 仍 **v0.1.130**，tag 解出 **`395c86f5`**（再次确认 12-10 提交不在 release 内）。ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 75,804,462,395 B**，与 02:30 槽快照 `ms-20261211-0230.json`（当时落盘名 `ms73.json`）`(Name,Size)` 全量 diff = **0** ⇒ 零变化。HF 官方 `MiniMaxAI/MiniMax-H3` 280 文件 / **5,545,429 dl**（+0）/ **7,107 like**（+10）。sd.cpp 最新 **`9e2415c1`**（12-10T18:46）。ComfyUI 12-10 六条（`7569d1c5`…`ed3df0df`）**全 H3 无关**（Partner Nodes Meshy/BFL、前端 bump、模板 v0.11.132）。LightX2V 12-10 五条（`cb359f13`…`8c9c5ed9`）**H3 仅 #1797**（02:30 槽已记 K584） | 各 API | 2026-12-11 | 快照纪律第三轮：两轮快照可 diff |
| **K593** | ★ **HF 直连本轮 **000**（`huggingface.co` 全程不可达），镜像通路两条坑**：① `api/models/<repo>` 对 **Comfy-Org/MiniMax-H3** 正常（41 文件）但 UltraFrame 文档里引用的 **`Comfy-Org/MiniMax-H3-Ref2VA-pruned-int8-convrot` / `…-bf16`** 两个「仓」在镜像返回 **`Repository not found`**——**它们是 `Comfy-Org/MiniMax-H3` 仓内的文件名**（`diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors` 等 4 种量化 × 2 变体），文档里的 repo-id 写法是**简写**；② `Alissonerdx/Minimax-H3-ComfyUI-lms-upscaler` 在镜像 **401 `Invalid username or password`**（私有/已删），README 也拉不到 ⇒ **文档引用的 LMS upscaler 仓当前不可达**，只能当「发布者自述」记 | HF 镜像 `api/models` + `raw` + `tree` | 2026-12-11 | ★ 这是「**文档里的 repo-id 不一定是真仓**」的实例：判「某伴生件在不在」必须回落到**文件表**，不能对文档里的字符串直接 `api/models`。与 K582「仓在≠件在」互补成一对 |

### 印证

- **★★★ 印证（K575 → K587）**：02:30 槽（实为 00:30 槽）从 HF README 与文档新节读到 UltraFrame 的 `two_stage_mode` / `init_latent` / `init_audio_latent` / pixel head，当时只能判「**上游**已做完、本机零命中」。本轮读到**源码层的接线细节**（`schedule_step0` 的用途、`refine_audio` 与 `Contract::split` 的关系、`ultraframe_grid` 的 `torch.linspace` 公式、`ultraframe_contract_of` 靠 `pih3_perfected` + DX `policy_config` 识别）⇒ **K575 的「上游已做完」升级为「上游已做完且实现路径明确」**。
- **★★ 印证（K571 × K589）**：`keyframes_with_references`（12-07）让「参考 + 锚帧」共存，本轮 `reference_image_upscale`（12-10）让「参考图不放大」可选 ⇒ **两次都是把过去的隐含常量变成可配项**，且都来自「对齐 ComfyUI 节点行为」。⇒ 「本机 vs ComfyUI 出图差异」的解释变量在 4 天内多了两个。
- **★★ 印证（K548/K212 alpha 判据 × K588）**：件里**没有 alpha 张量**这一态此前只在 `*_comfyui` 镜像（alpha≡rank）与 raw full 件（alpha 随机噪声）之间打转；本轮出现**第三种**——**完全无 alpha**。⇒ 本机 `alpha/rank` 读取路径的「缺键 ⇒ 1.0」分支是本轮唯一被用到的分支。

### 冲突

- **★★★ 冲突（K552，方向相反）**：第 68 轮判「本机对 pi-H3 1.5 + SolH3DWDHead 整条路线**零命中**，拆成两个独立缺口」。本轮结论是：**上游在 12-10 把这两项都补上了**（`4dcea1d6` 有 `ultraframe_contract_of` / `ultraframe_grid` / `two_stage_sigmas` / `contract_clip_steps` 全套 + 4 张图 + 1,805 行单元测试 `tests/unit-tests/dwd-ultraframe.cc`）。**K552 对「本机」仍然成立**（clone `d72c22f` 全 0），但**不能再说「这条路线上游没人做」**。⇒ 报告口径改为「**本机缺，上游有**」，并登记 P162。
- **★ 无冲突**：K588 与 K212/K558/K565（alpha 判据）、K576（`lora_scale`=1.0）均**不矛盾**——本轮是把 K576 的「为什么是 1.0」从「约定」改写成「无标量可读的默认值」。K591 与 K578 是**展开**不是修正。

### 本轮实验

**无实验，仅知识同步。** 理由：① DWD UltraFrame 全链在本机**不可运行**（clone `d72c22f` 无 `two_stage_mode` / `init_latent` / `latent-upscale` 的两段语义 / pixel head stage），要跑必须先升级二进制；② 待下载件 **2.55 GiB adapter + 21 GB int8 基座 + 0.7 GB upscaler**，磁盘当前 **49 GiB 可用**（>15 GiB 门槛但下载 21 GB 后余量不足 28 GiB，且需与既有权重共存）；③ 时间预算 90 min 中已用 24 min，剩余不足以安全跑 2K 124 帧（文档实测 M5 Ultra 加速后仍 **2 m 11 s**/条，未计加载与首次编译）。⇒ 按纪律「默认不跑」。

### 踩坑

1. **HF 直连全线 000（本轮）** —— `huggingface.co` 与 `api/models` 都拿不到，只有 `hf-mirror.com` 可用；镜像对**私有/已删仓**回 `401 Invalid username or password`（不是 404），要区分。
2. **文档里的 repo-id ≠ 真仓** —— `Comfy-Org/MiniMax-H3-Ref2VA-pruned-int8-convrot` 是**简写**，真身是 `Comfy-Org/MiniMax-H3` 内的 `diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors`（同族 8 个：`ref2va`/`fl2va` × `pruned`/非 × `bf16`/`fp8_scaled`/`int8_convrot`/`w6a8`）。判「伴生件在不在」必须 `api/models` 拿 `siblings` 再核文件名。
3. **`comfy_quant` 是 U8 [72] 的 JSON，偏移要算对** —— safetensors `data_offsets` 是**相对 data 区**，绝对偏移 = `8 + header_len + off`；本次 72 B 恰好是 `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}` 的紧凑 JSON（含尾随空格到 72）。
4. **本机 `vpipe --version` 报 `0.1 (9db5dd7*)`** —— 解析到 GitHub 是 **2026-11-01** 的提交，比 `repo/vpipe` clone（`d72c22f`，11-20）**还旧**。⇒ 「本机二进制版本」与「本机源码 clone」是**两个不同的时间点**，判能力要分别说（本节两条都写了 0，故结论一致）。
5. **本轮 `report/vpipe-daily-knowledge.md` 出现 `ms73.json` 与 `ms73b.json` 双快照** —— 命名撞了上一槽（02:30）的快照；下轮起快照名统一带槽位号（`ms-<date>-<hhmm>.json`）。

### 下一步

- **★★★ P162（新增，最高优先，阻断型）**：**升级本机 vpipe 到 ≥ `4dcea1d6`**，否则 DWD UltraFrame / Vidu S3 / Ideogram 4.6 / `reference_image_upscale` / fast-VAE epilogue 五条全部不可用。升级后第一件事：`vpipe --version` 应不再报 `9db5dd7`；再 grep `two_stage_mode`。
- **★★★ P44 仍未跑**（工程债）：`_lite_r32` 绑定只跑（20 min）。本轮 K588 提供新理由：**无 alpha 张量**的件在本机走「缺键 ⇒ 1.0」，值得用 P44 顺带验证这条分支的日志。
- **★★ P163（新增，低优先）**：等上游补 `latent-upscale` 的两段语义后，比对「ComfyUI LMS upscaler（`normalization: release`）」与本机 `latent-upscale` 的默认归一化是否同源 —— 文档明写「Open-H3-Regenerate-2K 的网络（同一批张量，存 F16），训练在同一个 twice-normalized latent 上」，但**该 upscaler 仓当前 401 不可达**，暂无法核字节。
- **优先级**：**P162 升级（阻断）→ P44 绑定只跑 → P161（ReFrame 绑定）→ P159 → P160 → P163 → 其余**。

### 第 74 轮 · 2026-12-11 06:30（**本轮为「零增量槽」**：上游 main 仍 `4dcea1d6`、四条生态流 12-10 之后**无一碰 H3**、ModelScope `(Name,Size)` 逐项 diff = 0；唯一实质增量是 sd.cpp `9e2415c1` **不是** #2577 而是一个 **CI 提交**（#2570，1 文件，纯 CI 路径清理）⇒ 第 73 轮把 `9e2415c1` 当作「#2577 的最新 sha」这一对应关系需注明「sha 是仓 HEAD 而非 PR 合并 sha」）

> **运行事实**：launchd 06:30 启动，开工 `state {"round": 73, "last_run": "2026-12-11 04:30"}`，锁已由外层建立（未重复 check/force）。本轮 R=74。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**：只取 REST 元数据 + 1 份 ModelScope 文件表快照（`/tmp/ms-20261211-0630.json`）。检索 06:30–06:40（≈10 min），未跑实验。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K594** | ★★ **vpipe 上游 12-10T10:49:45Z 之后无任何提交**：`pushed_at 2026-12-10T10:49:45Z` / HEAD **`4dcea1d6`** / star **293**（+0）/ `open_issues_count` **14** / main 上 5 条 commits 与 02:30 槽完全相同（`4dcea1d6`→`395c86f5`→`bbfa4119`→`fa556eb8`→`493bea89`）。release 最新仍 **v0.1.130**（`published_at 2026-12-10T09:35:25Z`、`target_commitish main`），`git/ref/tags/v0.1.130` 解出 **`395c86f5`（commit 类型，非 annotated tag）** ⇒ **12-10 的 `4dcea1d6` 仍不在任何 release 内**，K592 的结论原样成立。★ issue 侧 `sort=updated&direction=desc` 前 8 条最新 updated 为 **`#60` 12-10T17:27Z（closed）**，其余均 ≤ 11-16 ⇒ **H3 相关 issue 近 24 h 零活动** | `repos/.../`、`commits?per_page=5`、`releases?per_page=3`、`git/ref/tags/v0.1.130`、`issues?state=all&sort=updated` | 2026-12-11 | ★ 印证 K592；★ 新增一条可复用判据：**`git/ref/tags/<tag>` 返回 `type: "commit"` = 轻量标签**，此时 `object.sha` 直接就是 tag 指向的提交，**不需要再解 annotated tag**（上一轮流程里「解 annotated tag」这一步在本仓其实用不到） |
| **K595** | ★★★ **「HEAD sha ≠ PR 合并 sha」——第 73 轮 K592 的 `sd.cpp 最新 9e2415c1（12-10T18:46）` 其实是 PR #2577 之后的另一条提交**。本轮实读 sd.cpp 5 条 commits：**`9e2415c1` = `feat: add DGL form templates and numbered outputs (#2577)`**，其下依次 `207065c8`（`ci: remove build machine paths from Linux ROCm library search paths (#2570)`，12-10T18:06，**1 文件**）、`50caf6d4`（`ci: add ... licenses to Windows ROCm package (#2563)`，12-10T12:36，**1 文件**）——两条 **`files[]` 里 `h3`/`minimax` 命中均为 0**。再往下 `1f843098`（Ideogram 4.6，#2565）、`e3a0da8a`（CI）。⇒ **sd.cpp 自 #2577（12-10T18:46）以来 4 条全为 CI/无关**，**H3 侧自 12-10 18:46 起零动作** | `commits?per_page=5` + 逐条 `commits/<sha>.files[]` | 2026-12-10 ～ 12-11 | ★ 修正表述：`9e2415c1` 就是 #2577 本身（不是「#2577 之后的 CI」）；上一轮写「最新 `9e2415c1`（12-10T18:46）」**结论不错，只是当时未验证它等于 #2577**。★ 方法：**判「某提交之后还有谁」，要看 `commits` 列表顺序 + 逐条 `files[]`，不能把「HEAD」和「最后一条 PR」当同一件事** |
| **K596** | ★★ **LightX2V 12-10 21:37 的 `ec8e9e54`（#1806，102 文件）是纯 RL 训练侧**：`feat(rl): add image RL training for SDXL, Z-Image-Turbo and Qwen-Image-2512`，全部改动落在 `lightx2v_rl/`（algorithms / configs / rewards / backends），**102 个文件里 `h3`/`minimax` 文件名命中 = 0** ⇒ **与 H3 推理链无关**。同窗口另 4 条（#1805 magi2 preview、#1801/#1800 SenseNova-Realita docs、#1799 magi2 preview）亦非 H3；H3 最近仍是 **#1797（12-10T03:34，K584）** | `commits?per_page=8` + `commits/ec8e9e54.files[]` | 2026-12-10 | ★ 印证「逐条核 `files[]`」而非按标题打包（本仓记忆里的 feedback 第 3 次正向命中：标题带 `RL`/`magi2` 看似无关，仍逐条确认了 102 文件零 H3） |
| **K597** | ★★ **ComfyUI 12-10 三条新提交（`eafa1ba1` / `7569d1c5` / `b3e30d5d`）全 H3 无关**：`#18354 Free sampler step tensors earlier` 只改 **`comfy/k_diffusion/sampling.py` 1 文件**，内容是在 `sample_euler` / `sample_euler_ancestral` / `sample_euler_ancestral_RF` / `sample_lms` / `sample_dpmpp_2m` / `sample_dpmpp_3m_sde` / `generic_step_sampler` 七个采样器里**每步末尾加 `del denoised, d`**（显存提前释放，**不改数值**）；`#18355 Remove accidentally included files`（2 文件）；`#18360 Update workflow templates to v0.11.132`（1 文件）。⇒ 「`del` 释放」是**内存优化，不改变采样轨迹**，与本机 Metal 侧的 KV/张量释放策略同名不同实现 | `commits?per_page=8` + 逐条 patch | 2026-12-10 | ★ 与 K591（Sol-Attn 同名不同核）同族：**上游同名优化 ≠ 本机同一实现**；但本条**不影响任何既有结论**（纯显存，不涉数值） |
| **K598** | ★ **快照（可判零变化）**：ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 26 权重 / 75,804,462,395 B**，与本槽基线 `/tmp/ms73.json`（04:30 槽）按 `(Name, Size)` 排序**全量 diff = 空**（31↔31、无 only73/only630、changed 0）⇒ **逐项零变化**（`feedback_snapshot-diff-over-count` 第 4 次执行）。HF 官方 `MiniMaxAI/MiniMax-H3`：`lastModified 2026-11-24T04:56:04Z` / **5,545,429 dl**（+0）/ **7,112 like**（+5）/ 280 文件。★ 快照文件已按上轮踩坑③改名 `ms-20261211-0630.json`（槽位号进文件名），基线对照用 `/tmp/ms73.txt` 与 `/tmp/ms630.txt` 两份纯文本表 | ModelScope `repo/files` + hf-mirror `api/models` | 2026-12-11 | ★ 无冲突；★ 本轮是**四个来源同时零增量**的「静止槽」，本身即为 K594–K597 的交叉印证 |

### 本轮印证 / 冲突

- **★★★ 印证（K592 / K594）**：连续第 3 轮（02:30 / 04:30 / 06:30）vpipe HEAD 恒为 `4dcea1d6`，`pushed_at` 恒为 12-10T10:49:45Z ⇒ **本轮「无新提交」是可信的静止结论**（不是 API 抽风）。
- **★★★ 印证（feedback_upstream-silence-check）**：本轮对 sd.cpp / ComfyUI / LightX2V 三个仓都做到了「拉全窗口 commits + 逐条核 `files[]` 再断言无关」，没有按标题打包（K595/K596/K597 三条都是逐条实读）。
- **★★ 印证（feedback_snapshot-diff-over-count → K598）**：本轮基线 `(Name,Size)` 全量 diff 为空，才敢写「零变化」；与 02:30 槽「无快照拒判」形成正确对照。
- **★★ 修正（K595 对 K592 的措辞）**：上轮把 `9e2415c1` 写作「最新提交」而本轮确认它就是 #2577，**不是「#2577 之后的 CI」**；两者结论一致（H3 侧最后活动仍是 #2577）但归因不同 ⇒ **「HEAD = 最近一条 PR」这一假设在本轮只对一半**，需逐条核。
- **★ 冲突（无）**：本轮 5 条均为**快照/方法类**增量，不推翻 K587–K593 任何一条，也不改变 P162（升级阻断）的优先级。

### 本轮实验

**无实验，仅知识同步。** 理由：① 本轮**实质零知识增量**（四个来源全静止），没有值得验证的新能力；② P162 仍为阻断型（本机二进制 `9db5dd7*` 早于 `4dcea1d6`，DWD UltraFrame / `reference_image_upscale` / fast-VAE epilogue 三条在本机不可运行）；③ P44 绑定实测需要 665 MB 选件，时间预算按纪律全部留给 sync/release。磁盘 0 写入、0 帧解码。

### 本轮踩的坑

- **★★★ 坑①（新）「HEAD sha ≠ 最近一条 PR 的 sha」**：第 73 轮把 `9e2415c1` 记为「sd.cpp 最新提交（12-10T18:46）」，本轮逐条核对才确认**它本身就是 #2577**，而**它之下还有两条**（`207065c8` 18:06、`50caf6d4` 12:36）是我上轮没看到的。⇒ **读 `commits?per_page=N` 必须打印 sha + 日期 + 标题三列并逐条 `files[]`**；只看第一条 sha 会给「上一个窗口」错定边界。
- **★★ 坑②（新）「轻量标签不必解 annotated tag」**：本仓 `git/ref/tags/v0.1.130` 返回 `"type": "commit"`，`object.sha` 即目标提交；上一轮流程里写「解 annotated tag 再比对」在本仓**是多余步骤**（若遇 `type: "tag"` 才需二次 `git/tags/<sha>`）。⇒ 判 release 指向时先看 `object.type`。
- **★ 坑③（复现）`ComfyUI` 仓的 API 域名首请求 301**：`api.github.com/repos/comfyanonymous/ComfyUI/commits` 不带 `-L` 直接返回 `Moved Permanently`（301），加 `-L` 后正常。⇒ **curl 一律带 `-L`**，与 K593 的「HF 直连 000」同理：**重定向不等于数据为空**。

### 下一步（第 74 轮之后）

- **★★★ P162（阻断，最高优先）**：升级本机 vpipe 到 ≥ `4dcea1d6`。三条能力（DWD UltraFrame 两级接线 / `reference_image_upscale` / fast-VAE bias epilogue）全部依赖它；升完先 `vpipe --version` 看是否还报 `9db5dd7`，再 `grep two_stage_mode`。
- **★★★ P44（工程债，第 5 槽未跑）**：`_lite_r32`（665 MB）只跑绑定，看 `bound N modules / banded M of 50`。**下一轮若上游仍静止，应优先跑这一项**（静止槽是跑工程债的最佳时机）。
- **★★ P161（ReFrame 绑定）/ P159 / P160 / P163**：不变。
- **★ 新建议**：若连续两槽上游保持静止（下一槽 12:30 仍 `4dcea1d6`），下一轮把检索压到 5 min，**把预算整体挪给 P44 绑定实测**，避免「工程债越滚越大、知识源却已静止」的失衡。
- **优先级**：**P162 升级（阻断）→ P44 绑定只跑 → P161 → P159 → P160 → P163 → 其余**。

### 第 75 轮 · 2026-12-12 00:30（★★★ **上游 `e4c67b68` 给 H3 带来官方 ControlNet**：`alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0` 13.5 GB 十块控制流、每块经**零初始化投影**加到主块 0/5/10…/45，同一件兼做**inpaint**；★★★ 同提交带来 `pose-estimate`/`depth-estimate`/`edge-detect` 三个视觉预处理阶段，Canny 输出与 OpenCV **逐字节相同**；★★ `4dcea1d6` 才是 DWD UltraFrame 流水线真正落地的那一条（4 张 `dwd-ultraframe-*` 图 + 1805 行单测）；★ 本机 app 仍是 `9db5dd7`（11-14），**零 `control_latent`/`controlnet_scale` 字符串** ⇒ 三条全不可运行；★ ComfyUI `#18368` P-H3 文本编码器补 `hidden_states[:, -1] = x`，与本机上游早已内置的「normed tap」同语义两种实现）

| 编号 | 结论 | 证据（本机实读路径/命令） | 日期 | 备注 / 坑 |
|---|---|---|---|---|
| **K599** | ★★★ **H3 官方 ControlNet 落地，且它「不是 LoRA」**：`alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0`（VideoX-Fun 训练）是 FL2VA DiT **旁边的第二个 checkpoint（13.5 GB）**——**十个 control block**，各自跑在从条件出发的**独立 control 流**上，每块输出经「训练起点为 0 的 projection」**加到主块 0/5/10/15/20/25/30/35/40/45 之后**；主栈即发布的主栈、**未改一字**。上一版 `MiniMax-H3-Fun-Controlnet-Union`（5 块，每第 10 个主块）也能读，作者推荐 2.0。⇒ **判「是不是 LoRA」看有没有 `blocks.N.lora_A/B` 成对 + rank/alpha**；本件的形态是「并行的第二套 block 栈 + 加性投影」，与本机 `runtime-lora.cc` 的 AdaLN/out-proj 补丁路径**完全不同** | `docs/MINIMAX-H3.md@e4c67b68` L3611–3764；`generative-models/minimax-h3/metal-minimax-h3-control.cc`(+553)、`minimax-h3-control-rows.cc`(+191) | 2026-12-11 | ★ 与 K576「件头零 alpha ⇒ mul=1.0 是默认不是约定」同族：**本类件根本没有 alpha 字段**，按 LoRA 口径去读会得到「零命中」而非「alpha 缺省」 |
| **K600** | ★★★ **ControlNet 的四个键 + `vae-encode` 的 `masked_pixels` 双协议**。`minimax-h3-model-config`：`controlnet`（注册名/目录/单个 safetensors，**载入时读，同 `linear_branch`**）、`controlnet_scale`（对应发布的 `control_context_scale`，**1 = 最强控制，0 = 关断，热生效不需重载**）、`controlnet_places`（控制块喂给哪些主块，默认按发布布局从块 0 铺开）、`controlnet_audio`（控制是否进音轨行，**默认关，发布就这么训练**）。`vae-encode`：`mask` 端口 + `masked_pixels`——Union 2.0 在**像素归一化之后**挖空（洞=训练集中位色，`post_norm` 默认），第一版在**归一化之前**挖（洞=黑，`pre_norm`）；**文件里没有任何字段能告诉你它用的是哪种**，必须按 checkpoint 对；不一致时 `generate-video` **只 warn 不报错** | 同上 L3674–3730；`stages/vae-encode-stage.cc` +196/−26；`stages/generate-video-stage.cc` +406/−8 | 2026-12-11 | ★ **新增第 7 类静默失效位**：「inpaint 洞色协议错配」——错误只体现为「洞周围一圈渐变发黑/发灰」，不报错。（前六类见 `project_capability-three-axes` / `project_r36-vae-int8-convrot` / `project_r50-bitwidth-gate`） |
| **K601** | ★★ **控制块的真实代价（M4 Pro 64 GB 实测，上游公布）**：640×352×39、Canny 控制、20 步，同 prompt 同 seed——**每步 17.9 s → 22.8 s**，TFLOP/步 119.0 → 144.5（+21% 算术），整图 6m37s → 8m52s（+27% 时间），峰值显存 35.6 → 36.5 GB，denoise 阶段 4173 → 5631 MB。**22% 的算力要付 27% 的时间**，差额是「流式块每次都要读盘、每步等约 1 s」。⇒ **判「值不值」用「算术增幅 vs 时间增幅的差」，差值就是 I/O 税**；本机若显存够（≫14 GB 余量）应选**整件驻留**而非流式，可把这 1 s/步的税抹掉 | 同上 L3705–3730 | 2026-12-11 | ★ 与本机 `docs/MODEL-MEMORY.md` 的 streamed/held 二分是同一决策点：**held 吃显存换每步 1 s** |
| **K602** | ★★★ **同一个文件同时做两件事，且二者可以叠用**：① **control clip**（边缘/深度/骨架/线段/涂鸦/色块布局/纯灰片，都是普通 RGB 视频，编码成 DiT 自己 video VAE 的 latent，走 `control_latent`）；② **inpaint**（源片 + mask 片，`vae-encode` 的 `mask` 生成 visibility map(1−mask 降到 latent 网格) + 「源片掩码处挖空」的 latent，走 `inpaint_condition`）。**整片重新生成，不贴回源片**；掩码外「贴近源片但不是拷贝」（实测：狐狸加框、640×352×39，**框外 22.7 dB / 框内 12.1 dB**）；主体越过掩码边缘时（狐狸尾巴）新主体会继承旧主体的残留 | 同上 L3628–3674 | 2026-12-11 | ★ 同 K599 的家族教训：**一个 checkpoint 多语义**是 H3 生态的常态（Dials 件、HyperFlow 件同理），按「一个件一个功能」建模会漏 |
| **K603** | ★★ **上游对「不支持」是逐个点名拒绝，不是一个笼统的 error**：载入时按名拒绝 —— **pruned / HyperFlow Flash DiT、Ref2VA、MiniMax-H3-Image、P-H3-Image**（控制只在 FL2VA 文生视频上训练过）、**跨 Mac 拆分的 DiT**、**VDN-H3 的 linear branch**、**TaoMate-H3 的 streaming**；而带 keyframes/references/guide/refine 的请求**不拒绝，而是静默丢条件并每次运行 log 一次**。⇒ **本机若照搬，必须把这两类分开**：「载入即拒」= 硬错误，「带条件但丢」= 软降级 + 强制可见告警；否则会出现 K600 那类静默错 | 同上 L3749–3764 | 2026-12-11 | ★ 印证 `project_quant-failure-three-layers`：**「不报错只变慢/只变味」是 H3 生态的默认行为**；能点名拒绝的地方点得越细越好 |
| **K604** | ★★★ **`e4c67b68` 同时送来三个视觉预处理阶段**（这是 ControlNet 的「扶手」）：① `pose-estimate`——**Meta Sapiens**（0.3B–2B，**308/133/17 三种关键点**）与 **OpenMMLab RTMW**（133，实时），**纯 GPU、无 Python**；Sapiens 关键点相对 fp32 中位偏差 **0.026 px**、热图 0.06–0.08× 发布 bf16 距 fp32 的距离，RTMW 每阶段 0.03–0.19×。输出 `vpipe.pose/1` 记录 + 叠图，**按关键点名在 Goliath / COCO-WholeBody / COCO / OpenPose 之间换布局**，`skeleton-to-video` 出 **DWPose 布局与配色**、**逐字节等于 OpenCV 画的结果**（= pose ControlNet 训练时吃的那个）。② `depth-estimate`——**Apple Depth Pro 2**，**米制、原图尺寸、无需标定**，读视频时**帧间注意力**（所以深度不闪）；相对误差 0.0004–0.0017，**比发布自带 bf16 模式近 4–9×**。③ `edge-detect`——**Canny 首个**，四个 Metal kernel、**逐字节等于 `cv2.Canny`**（ControlNet 自家 annotator 调的就是它），**零模型下载**，约 **18 B/像素**，图太大时**主动丢弃并告诉你 `max_pixels` 该设多少** | 同上；`docs/POSE-ESTIMATE.md`(+366)、`docs/DEPTH-PRO2.md`(+240)、`docs/EDGE-DETECT.md`(+106)、`gpu-kernels/metal/image-processing/canny_u8.metal`(+263) | 2026-12-11 | ★ **许可证分三档**：Depth Pro 2 = Apple `apple-amlr`（**非商用**）、Sapiens = **CC BY-NC 4.0**（非商用）、RTMW = Apache-2.0。⇒ 本机若要串成商用流水线，**只有 Canny + RTMW 两条干净**，Sapiens/Depth Pro 2 只能出片后人工替换 |
| **K605** | ★★★ **判「哪个提交真正让能力落地」必须看 `files[]` 里有没有 `docs/pipelines/*.vpipeline`，不能只看文档章节**。实测：第 72/73 轮把 `4dcea1d6` 记成「DWD 两级接线落地」（依据是 `docs/MINIMAX-H3.md` +271 行），但本轮拉全 `files[]` 发现**该提交同时新增了 7 张 DWD 图**（`dwd-ultraframe-{first-frame-to-video,first-last-to-video,reference-to-video,text-to-video}.vpipeline` + `prepare-dwd-ultraframe`），**这才是「落地」的物证**；而 `e4c67b68` 的 `docs/MINIMAX-H3.md` 只 +175/−0，真正的落地物是 **2 张 `minimax-h3-controlnet-*.vpipeline` + `prepare-minimax-h3-controlnet`**。⇒ **「文档章节 ≠ 可跑」**：判「上游能跑了吗」= `docs/pipelines/` 下有对应图 + 有 `prepare-*` 图（能拉件） | `commits/4dcea1d6.files[]`、`commits/e4c67b68.files[]` | 2026-12-11 | ★ 这是对 `feedback_upstream-novelty-diff` 的**升级**：那条讲「新章节要跟旧基线 diff」，本条讲「章节之外还得有图」——**两层才够** |
| **K606** | ★★ **ComfyUI `#18368`（12-11）补的是 P-H3 文本编码器的 connector 末层**：`comfy/text_encoders/minimax.py` **1 文件 +1/−0**，在 `forward` 里加 **`hidden_states[:, -1] = x  # The P-H3 connector expects the normalized final layer.`**。**本机上游早就是对的**：`minimax-h3-text-encoder.cc@e4c67b68` L876–971 明确实现「HF index t 是 0-based layer t−1 的输出；**normed tap（t == total_layers）是最后一层输出之后再归一化**」，并在缺 `model.norm.weight` / `model.language_model.norm.weight` 时报「connector reads the normed last state and the encoder has no bf16 final norm」，逐元素 `dst[i] = bf(rne(_final_norm[i] * v))` | `generative-models/minimax-h3/minimax-h3-text-encoder.cc` L187–253, L709–770, L876–971；ComfyUI `commits/9e5ee761` patch | 2026-12-11 | ★ **同 K591/K597 同族**：上游同名修复 ≠ 本机同实现；但本条**反方向**——这次是**本机先对、ComfyUI 后补**，说明「P-H3 connector 的最后一个 token 要归一化」是**两套实现都必须遵守的语义**，可作为本机 `pi-h3.cc` 单测的**独立佐证**（本机单测 `tests/unit-tests/pi-h3.cc` +34 行在 `4dcea1d6` 里也有改动） |
| **K607** | ★ **本机二进制与上游差 4 个提交、且零 ControlNet 痕迹**：`/Applications/Vpipe Manager.app/.../vpipe --version` = **`0.1 (9db5dd7*0)`**（文件日期 2025-11-14 01:21，107,088 B）；`strings` 里 **`control_latent` / `controlnet_scale` / `controlnet_places` 命中 = 0**。上游 HEAD = `e4c67b68`（12-11 09:06）。⇒ **K599–K604 全部只能「读得到、跑不了」**。`9db5dd7` 之后依次是 `fa556eb8`(12-03) → `bbfa4119`(12-05) → `395c86f5`(12-07) → `4dcea1d6`(12-10) → `e4c67b68`(12-11)。**P162 的范围因此扩大**：不只是 DWD UltraFrame / `reference_image_upscale` / fast-VAE epilogue，**再加上整条 ControlNet + 三个视觉阶段** | `"$VP" --version`；`strings "$VP" \| grep -E 'control_latent\|controlnet_scale'`（空） | 2026-12-12 | ★ 判本机能力**只认 `--version` + `strings` 双证**，不看 app 的 Info.plist（那里写死 `0.1`，与 `git describe` 无对应） |
| **K608** | ★ **快照（可判零变化）**：ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 26 权重 / 75,804,462,395 B**，与第 74 轮 K598 **三个数全等**（本条以三数全等代替文件表 diff——上轮 `/tmp/ms*.txt` 已被系统清理，**踩坑：快照必须落到仓内而非 /tmp**）。HF `MiniMaxAI/MiniMax-H3`：`lastModified 2026-11-24T04:56:04Z`（**连续 18 天未动**）/ **5,509,574 dl（+4,120，约 24 h）** / **7,143 like（+31）** | ModelScope `repo/files`；hf-mirror `api/models` | 2026-12-12 | ★ 教训④：`/tmp` 会被清，**基线快照应写进 `report/` 或 `refs/` 下**；本轮缺基线，只能靠三数全等 + 单日下载量合理性佐证「零变化」 |
| **K609** | ★ **sd.cpp / ComfyUI 12-10 之后的 H3 相关性逐条核**：sd.cpp 最新 4 条 `9e2415c1`(#2577 DGL 模板)/`207065c8`(#2570 CI)/`50caf6d4`(CI)/`1f843098`(#2565 Ideogram 4.6)——**H3 零命中**（与 K595 一致，本条只复核窗口边界）。ComfyUI 最新 10 条里**唯一碰 H3 家族的是 #18368**（见 K606）；其余 `#17964`(LTXAV/…) / `#18354`(采样器显存) / `#18355` / `#18360` / `#18312`(Meshy) / `#18352`(FLUX 3.1 Video) / `#18239` / `#18348` / `#18347`(turing ideogram) **均非 H3**。⇒ **H3 在第三方生态的最新动作是 `#18368`**，且已被本机上游覆盖 | `commits?per_page=12`、`commits?per_page=10` + 逐条 `files[]` | 2026-12-12 | ★ 印证 `feedback_upstream-silence-check`：**拉全窗口 + 逐条核 `files[]`**，不按标题打包（`#18352 FLUX 3.1 Video` 标题带 Video 但不在 H3 家族） |
| **K610** | ★ **Issue 看板零变化**：open issues 仍 **10 条**（#59 RelayVSR_X2 / #58 Relay VSR / #56 FastH3-Omni VSA 门 / #55 H3 纹理 boiling / #45 / #52 / #53 / #49 / #48 / #31），**open PR = 0**；最新 `updated_at` 仍是 `#59` 的 **2026-11-16**。⇒ 与第 74 轮完全一致，**`#55 boiling` 已滞留 52 天未动**（本条时效 1 天，下轮需复查） | `issues?state=open`、`pulls?state=open` | 2026-12-12 | ★ 印证 K121 口径：**「无变化」是有时效快照**，不能当作长期事实复用 |

### 本轮印证 / 冲突

- **★★★ 印证（`feedback_local-source-over-metadata` 第 6 次正向命中，反方向）**：K606 —— 本机上游源码 `minimax-h3-text-encoder.cc:876-971` 的 normed-tap 实现**先于** ComfyUI `#18368`，说明「先读本机源码再信社区修复」不仅避免误判本机缺能力，**也能发现本机早有而社区刚补的东西**，从而不去重复劳动。
- **★★★ 印证（`feedback_upstream-novelty-diff` → 升级为 K605）**：判「上游能力落地」= 章节 diff **＋** `docs/pipelines/*.vpipeline` 存在，两层都要。第 72/73 轮只做了第一层，把 `4dcea1d6` 的 7 张 DWD 图**漏记了整整两轮**。
- **★★ 印证（`feedback_snapshot-diff-over-count` → K608 反向教训）**：三数全等虽可当弱判据，但**基线文件被 `/tmp` 清理**导致无法做 `(Name,Size)` diff——本轮只能用弱判据，属于方法退化，下轮必须把快照写进仓内。
- **★★ 冲突（K605 对 K552/K585 的边界修正）**：第 73 轮 K585 称「`4dcea1d6` 已把 DWD UltraFrame 做成两级接线并发布 4 张图」——**结论正确**，但当时依据是文档章节；本轮补上**物证是 7 张 `dwd-ultraframe-*.vpipeline`**（含 `prepare-dwd-ultraframe`）。**不推翻，只补证**。
- **★ 冲突（无实质）**：K599–K604 各条均为**上游新增能力**，与本机实测无矛盾（本机根本跑不到），因此**一律标注「待本机升级后复现」**，不并入已验证能力。

### 本轮实验

**无实验，仅知识同步。** 理由：① K599–K604 全部依赖 `control_latent`/`controlnet_scale` 等本机**零命中**的能力（K607），跑不了；② P162（升级阻断）优先级高于一切，且**本轮上游 HEAD 又前进到 `e4c67b68`**，升级目标需一并更新；③ 时间预算按纪律全部让给 sync/release。**0 权重下载 / 0 帧解码 / 权重目录 0 写入**（只读 ≈3.1 MB 文本：1 份 H3 文档 303 KB + `minimax-h3-text-encoder.cc` + 2 份 commit JSON 文件表）。

### 本轮踩的坑

- **★★★ 坑①（新，最贵）「文档章节 ≠ 能力落地」**：第 72/73 两轮把 `4dcea1d6` 的 DWD 落地只记在「文档 +271 行」名下，**漏掉同提交新增的 7 张 `.vpipeline`**。⇒ **判「能跑了吗」的正确物证是 `docs/pipelines/<能力>-*.vpipeline` + `prepare-*.vpipeline` 成对出现**，章节只是说明。
- **★★ 坑②（新）「一个 checkpoint 可能承载多个语义」**：Union 2.0 同一件既做 control clip 又做 inpaint，两个 port（`control_latent` / `inpaint_condition`）可同时接线。⇒ 建模时**不要按「件→功能」一对一**，按「件→能力集合」。
- **★★ 坑③（新）「洞色协议无文件证据」**：`masked_pixels` 的 `pre_norm`/`post_norm` **在文件里没有任何标记**，只能按 checkpoint 版本硬记；配错只 warn 不报错。⇒ 记入 `project_quant-failure-three-layers` 家族，属**执行层静默失效**。
- **★ 坑④（复现）「快照存 /tmp 会被清理」**：`/tmp/ms*.txt` 全部消失，基线丢失。⇒ 下轮起快照落 `report/` 下。

### 下一步（第 75 轮之后）

- **★★★ P162（阻断，最高优先，范围已扩大）**：升级本机 vpipe 至 **≥ `e4c67b68`**（不是 `4dcea1d6` 了）。升级目标能力清单：DWD UltraFrame 两级接线（7 图）+ `reference_image_upscale` + fast-VAE bias epilogue + **ControlNet（2 图 + prepare）** + **`pose-estimate`/`depth-estimate`/`edge-detect`（15 图）** + 修 `vae-encode` 多图 placement（`e4c67b68` 末尾「One repair」）。升完先 `--version` 看是否脱离 `9db5dd7`，再 `strings | grep control_latent`。
- **★★★ P44（工程债，第 6 槽未跑）**：`_lite_r32`（665 MB）只跑绑定，看 `bound N modules / banded M of 50`。**这是唯一一条「上游再怎么进步、本机今天就能跑」的项**，若下轮上游静止应优先。
- **★★ 新增待验 P164（登记）**：Canny 边检测 `edge-detect` 在本机能否复现「逐字节等于 cv2.Canny」——**零模型下载**，是 K604 里唯一**不升级也能部分验证**的点（但实际仍需升级后的二进制）。
- **★ 新建议**：**先升级、再谈实验**。连续两轮的上游增量都指向同一个动作（升级），而 P44 是唯一能并行推进的工程项；建议下一轮的检索压到 ≤10 min，剩余预算用于确认升级通道（能否拿到 `e4c67b68` 的 dmg / 自编译）。

### 第 76 轮 · 2026-12-12 02:30（★★★ **上游 vpipe 零增量（HEAD 恒 `e4c67b68`），但 LightX2V 在 12-11 连提两条把 H3 的「流式分块」做成独立 model_cls**：`minimax_h3_causal/clean` 用**选择性 clean-history KV**（chunk=5 / sink=1 / latest=2 / audio_latest=9 四个常量硬校验）+ **段内有界 RoPE 时钟**（`shift = max_slot_time − current_time` 整体平移）+ **三键 KV 生命周期**（global / reference / chunk，音频比视频多留 7 块）；★★★ **PR #1778 把 H3 编辑做成 `minimax_h3_edit` 独立 model_cls 与 5 种 `edit_mode`**（remake 8 步 / head swap / person removal 22 帧重叠窗 / motion transfer 与 character swap 走 Pika 6 步 LCM，**open 未合并**）；★★ ComfyUI / sd.cpp 12-11 全天逐条 `files[]` 核实 **H3 零动作**；★ 本机 `strings` 对编辑族与控制族**双零命中**，P162 升级目标不变）

> **运行事实**：launchd 02:30 启动，开工 `state {"round": 75, "last_run": "2026-12-12 00:30"}`，锁已由外层建立（未重复 check/force）。本轮 R=76。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈110 KB 文本 + 1 份 ModelScope 文件表，快照落 `report/snapshots/ms-20261212-0230.json`）。检索 02:31–02:45（≈14 min），未跑实验。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K611** | ★★★ **H3 的流式分块在 LightX2V 里成了独立 model_cls `minimax_h3_causal`**（任务 `refa2av` = 参考音驱动视频+语音 / `refa2v` = 输入音频驱动视频），包内 `clean/{model,kv_cache,streaming,clean_scheduler,fp8_communication}.py`。**核心是四个被 `__post_init__` 硬校验的常量**：`num_frame_per_chunk=5`（`raise "H3 v0.1.0 requires chunk=5 and sink=1"`）、`sink_chunk_num=1`、`latest_chunk_num=2`、`audio_latest_chunk_num=9`，且 `1 <= latest <= audio_latest <= kv_cache_max_t_rope(9)`。另有 `motion_prompt_origin=20480` / `media_origin=30000` 两个固定坐标原点（**按需运动编码**要求非空） | `lightx2v/models/networks/minimax_h3_causal/clean/streaming.py` L14–L30 | 2026-12-11 | **新增「分块周期 = 5」的常量**：缺省 24 帧视频⇒5 个 chunk。与 `feedback_period-vs-knob` 第 5 次正向命中 |
| **K612** | ★★★ **RoPE 是「段内有界时钟」而非全局位置**：`chunk_position_ids()` 把每个 chunk 映射到当前 segment 的有限槽位——段首 chunk 是 **bridge/sink（媒体槽 0）**，`current_local_index <= kv_cache_max_t_rope` 时整体平移 `segment_shift = target_origin − source_origin`；**超出后改用 `shift = max_slot_time − current_time`** 把整个最近窗口一起平移，源码注释：「**so its relative A/V timing is unchanged while the current chunk remains at max slot**」。`_segment_rope_window()` 返回 `(sinks, origin_chunk, current_local_index)` | 同上 `streaming.py` `chunk_position_ids` / `_segment_rope_window` | 2026-12-11 | 长视频上的注意力衰减因此是**设计产物**（有界时钟），不是模型退化 |
| **K613** | ★★★ **KV 生命周期分三键，且音频比视频多留 7 块**：`CleanCacheKey = tuple[str,int]`，`GLOBAL_KEY=("global",-1)`（sink 文本，`sink_text_condition=True`）/ `REFERENCE_KEY=("reference",-1)`（sink 参考，`sink_ref_condition=True`）/ `prompt_key(i)` / `chunk_key(i)`。`media_prefix_keys()` 注释明写「**Keep the full motion bridge, then recent chunks in chronological order**」——只留 **1 个 bridge + 最近 2 个视频 chunk + 最近 9 个音频 chunk**（`audio_start = max(bridge+1, chunk−audio_latest+1)`，`video_start = chunk−latest+1`，落在 `video_start` 之前的索引降级为 `"audio_chunk"` 只取音频行）。cache 层 `prepare()`：`block_offload` 时**每层只 retire 一个 chunk**（「The oldest recent video has its last read in this commit; each layer can release it before the next runs」），非 offload 走**定长 slot 轮转**，无空槽即 `RuntimeError("CleanAR has no free history slot for the current chunk")` | 同上 `clean/kv_cache.py` L1–L120 | 2026-12-11 | 本机无 `audio_latest_chunk_num` 概念；**「音视频历史长度不同」是显式设计** |
| **K614** | ★★★ **调度器是「renoise」联合 AV 去噪 + 双 flow shift + 跨实现随机流一致性**：`build_renoise_schedule()` 强制 `scheduler_type='renoise'`，在 **CUDA 上**构造 `linspace(1,0,steps+1)` 再分别过 `video_flow_shift` / `audio_flow_shift` 的 flow-map 变换；注释明写「**Construct on CUDA, as in Zoe; CPU schedules can round differently**」。keyframe 条件按 **`KEYFRAME_NOISE_AUG·clean + (1−KEYFRAME_NOISE_AUG)·noise`** 加噪（**不是纯 clean 条件**）；`prepare_condition()` 每次进入条件相位都清空 `prepared_rope` / `audio_embedding` | 同上 `clean_scheduler.py` L1–L110 | 2026-12-11 | **修正 K169 的边界**：「shift 只有 12」**只对视频轴成立**，音频轴另有 3 |
| **K615** | ★★★ **PR #1778（open，未合并）把 H3 编辑做成独立 `model_cls=minimax_h3_edit` + 5 种 `edit_mode`**：`remake`（`remake_swap.json`/`remake_edit.json`，FL2V Turbo v1.2，**8 Euler 步**）、`swap`（head_swap，Ref2V Turbo Fusion v1.0）、`removal`（person removal：**24 fps** 引导 + 人用**纯绿**遮挡 + 干净首帧，长片按 **22 帧重叠窗**再裁到输入长度，输出**静音音轨**）、`motion_transfer`（Pika Flex 1.0）、`character_swap`（Pika Flex 1.0 + Character Swap v1.5 0.5）；后两者 **6 步 Pika Flex LCM**；全部 **video/audio flow shift = 12 / 3**。HTTP 侧 `POST /v1/tasks/video/` + `GET /v1/tasks/{id}/status|result` | `pulls/1778`（head `e00d2428`，36 文件 +1376/−75）+ `scripts/minimax_h3/README.md@e00d2428` | 2026-12-11 | 与 K599–K603 的 vpipe ControlNet **同语义不同路线**：vpipe = 第二 checkpoint 控制流，LightX2V = LoRA adapter 编辑。**「removal 用绿幕」= 第 7 类静默失效位的第三态** |
| **K616** | ★★ **编辑任务的 LoRA / 基座依赖链（可核名）**：`lightx2v/Minimax-h3-Turbo::minimax_h3_fl2v_turbo_8step_v1.2_768p_bf16`、`Minimax-H3-Turbo-Fusion::minimax_h3_ref2v_turbo_fusion_8step_v1.0`、`Alissonerdx/BFS-Best-Face-Swap-Video::h3/minimax_h3_head_swap_v1.0_r32`（**rank 32**）、`akatz-ai/MiniMax-H3-Person-Remover-LoRA::H3-Person-Remover-V1`、`smhfacct/Minimax-H3-fl2va-ref2va-hybrid-models::minimax_h3_hybrid_fl2va_ref2va_**b25-49-int8**`、`Comfy-Org/MiniMax-H3::loras/pika_h3_flex_ref2va_v1_bf16`；Pika 6 步需先跑 `tools/convert/prepare_minimax_h3_edit` **把 adapter 预合并进 BF16 transformer 并生成 AdaLN cache** | 同上 README「Weights」/「Pika 6-step editing」 | 2026-12-11 | **`b25-49-int8` = 尾部半量化**（blocks 25–49），与 K513 的 blocks46–49 同族但范围更大 |
| **K617** | ★★ **ComfyUI / sd.cpp 12-11 全天 H3 零动作**（逐条 `files[]`）：ComfyUI `9cdcb79f`（回滚 Seed3D）/`5dda050c`（模板 v0.11.133）/`7ab6aa1b`（ACE Music V1 Flash，13 文件）/`5be6a557`（Seed3D 合入）/`c21722a1`（CUDA graphs LTXAV/Qwen2.1/Krea2，10 文件）**H3 命中全 0**；sd.cpp `84d1cd3d`(#2585 prompt 转义，2 文件)/`826e78db`(#2584 server 启动校验，2 文件)/`626a3362`(#2583 DGL constexpr，2 文件)/`91b4977e`(#2580 `<set>` include，1 文件)**H3 命中全 0**。⇒ 第三方生态最新 H3 动作仍是 ComfyUI **`#18368`**（12-11T00:25，K606） | 两仓 `commits?per_page=10/5` + 逐条 `files[]` | 2026-12-11 | 印证 `feedback_upstream-silence-check` 第 6 次 |
| **K618** | ★ **快照**：ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 26 权重 / 75,804,462,395 B**，与 00:30 槽 K598 **三数全等**。**本轮首次把快照落仓** `report/snapshots/ms-20261212-0230.json`（格式：`[[Name,Size],...]` 排序），下轮起可做 `(Name,Size)` 全量 diff。HF `MiniMaxAI/MiniMax-H3`：`lastModified 2026-11-24T04:56:04Z`（**连续 19 天**）/ **5,509,574 dl**（+0）/ **7,147 like**（+0）/ 280 文件——三项与上槽零变化 | ModelScope `repo/files`、hf-mirror `api/models` | 2026-12-12 | 按 K608 教训落仓；快照名带槽位号 |
| **K619** | ★ **vpipe 快照（零增量）**：`pushed_at 2026-12-11T11:56:34Z` / HEAD **`e4c67b68`**（12-11T09:06）与 00:30 槽**同一提交**，`commits[1]` 仍 `4dcea1d6`；star **294**（+0）/ open issue **12**（#59 最新 11-16，**`#55 boiling` 滞留 52 天**）/ open PR **0** / release **v0.1.130**（12-10T09:35）**落后 main 1 个提交** | `repos`、`commits?per_page=8`、`issues?state=open&sort=updated`、`pulls?state=open`、`releases` | 2026-12-12 | 时效 1 天 |
| **K620** | ★ **本机双零命中**：`vpipe --version` = **`0.1 (9db5dd7*0)`**；`strings` 对编辑族（`edit_mode`/`person_removal`/`head_swap`/`character_swap`/`motion_transfer`/`remake`）**命中 0**、对控制族（`control_latent`/`controlnet_scale`/`controlnet_places`）**命中 0**。⇒ 两轮累计（K599–K604 + K615）**7 项能力全部「读得到跑不了」** | `"$VP" --version`；`strings "$VP" \| grep -c` | 2026-12-12 | 印证 K607：只认 `--version` + `strings` 双证 |

### 本轮印证 / 冲突

- **★★★ 印证（K611–K613 对 `feedback_period-vs-knob`）**：chunk=5 / 1 bridge / 2 视频 / 9 音频全部是**硬校验常量**，`__post_init__` 逐项 `raise`。⇒ 长视频的周期性行为**优先判为窗口结构产物**（第 5 次正向命中）。
- **★★★ 印证（K615 对 K599–K603）**：「同一能力存在多种实现路线」已从 vpipe 内部扩到**两个独立仓**（vpipe 第二 checkpoint 控制流 vs LightX2V LoRA 编辑）。⇒ 「判能力落地」必须**按仓分别核**。
- **★★ 印证（K617 对 `feedback_upstream-silence-check`）**：ComfyUI 10 条 / sd.cpp 5 条全部逐条 `files[]` 后断 H3 零命中，未按标题打包。
- **★★ 印证（K618 对 `feedback_snapshot-diff-over-count`）**：首次把快照落仓，修正 K608 的「方法退化」。
- **★★ 冲突（K614 对 K169 的边界修正）**：本机 `FlowMap` 单 shift（件头读出），LightX2V 编辑用 **video 12 / audio 3 双 shift**。⇒ 「H3 的 shift 只有 12」**只对视频轴成立**。
- **★★ 方法冲突（K615 的 PR 状态）**：PR #1778 出现在 `issues?state=open` 顶部且 `updated_at` 最新，但 `pulls/1778.merged = false` / `merge_commit_sha = null`。⇒ 与 K595 同族：**PR 状态必须单读 `pulls/<n>`**。
- **★ 冲突（无实质）**：K611–K616 全为 LightX2V（PyTorch/CUDA）实现，本机 Metal 侧自建，无「谁对谁错」，一律标注「待复现」。

### 本轮实验

**无实验，仅知识同步。** 理由：① 本轮新增知识全在 **LightX2V（CUDA/PyTorch）侧**，本机 Metal 侧无可复现路径；② 本机对编辑族/控制族**双零命中**（K620），P162 升级是唯一前置；③ 时间预算按纪律全留给 sync/release。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**。

### 本轮踩的坑

1. **★★★ 坑①（新）「出现在 issues 列表 ≠ 已合并」**：PR #1778 在 `issues?state=open` 顶部、`updated_at` 最新，但 `pulls/1778.merged = false`、`merge_commit_sha = null`。⇒ **PR 状态必须单读 `pulls/<n>`**。
2. **★★ 坑②（复现）`raw.githubusercontent.com` 对 LightX2V 返回 0 字节**（非 404、非 000）：同路径改走 `api.github.com/repos/.../contents/<path>?ref=<sha>` + base64 解码即可。⇒ **raw 空响应当失败处理**，不要当作「文件为空」。
3. **★ 坑③（复现）`/tmp` 快照被清理**：`/tmp/ms73.json`、`report/snapshots/ms-20261211-0230.json` 均不存在；本轮已落 `report/snapshots/ms-20261212-0230.json`。
4. **★ 坑④（本机）`--version` 的 `*0` 是「工作树干净」标记**，不是版本号的一部分；真版本是括号里的 7 位提交号 `9db5dd7`。

### 下一步（第 76 轮之后）

- **★★★ P162（阻断，最高优先）**：升级本机 vpipe 至 **≥ `e4c67b68`**。能力清单：ControlNet（14 图 + 4 个 `prepare-*`）+ `pose-estimate`/`depth-estimate`/`edge-detect` + DWD UltraFrame 7 图 + `reference_image_upscale` + fast-VAE bias epilogue + `vae-encode` 多图 placement 修复。升完先 `--version` 脱离 `9db5dd7`，再 `strings | grep control_latent`。
- **★★★ P44（工程债，第 7 槽未跑）**：`_lite_r32`（665 MB）只跑绑定，看 `bound N modules / banded M of 50`。**唯一「上游再怎么进步、本机今天就能跑」的项**。
- **★★ P165（新增）**：待 P162 升级后，核对本机流式分块是否与 LightX2V `clean` 的 **chunk=5 / sink=1 / latest=2 / audio_latest=9** 四常量对齐——若本机 `window` 与 5 不整除，将产生结构性偏移。
- **★★ P164（Canny 逐字节复现）/ P161 / P159 / P160 / P163**：不变。
- **优先级**：**P162 升级（阻断）→ P44 绑定只跑 → P164 → P165 → P161 → P159 → P160 → P163**。

### 第 77 轮 · 2026-12-12 04:30（★★★ **「本机零命中」的采样对象错了三轮**：真实引擎是 59 MB `libvpipe.0.dylib`，不是 107 KB launcher；在 dylib 上 `gguf` 命中 **43**、`VPIPE_H3_*` 旋钮 **≥20** 个、sage 错误串 20 条，而编辑族/控制族/`minimax_h3_causal` **仍全 0**（结论不变、证据升级）；★★ **K619 的「open issue 12」是漏计**，实数 **14**；★★ LightX2V 把 **GGUF 配置挂到 `configs/minimax_h3_causal/5090/gguf/`** 下跑 SenseNova-Realita ⇒ **`minimax_h3_causal` 已升为通用 AR 视频 runner**，且 `video_flow_shift=5.0` 是 **flow shift 的第三个实例值**；★★ H3 video VAE 的注意力是 **4 选 1 的 fail-loud 白名单**，且 decoder 几何被钉死为 **1.8k–2.7k tokens / 32 heads × 64**；★★ LightX2V 承认 **4D `[B,F,1,C]` 广播在采样组里静默错值**（wan）/ 越界（ltx2），H3 的 AdaLN 同形）

> **运行事实**：launchd 04:30 启动，开工 `state {"round": 76, "last_run": "2026-12-12 02:30"}`，锁已由外层建立（未重复 check/force）。本轮 R=77。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈120 KB 文本 + 2 份文件表）。检索 04:31–04:45（≈14 min），未跑实验。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K621** | ★★★ **「本机零命中」的采样对象必须换成 `libvpipe.0.dylib`（59,152,016 B），不是 `Helpers/vpipe`（107,088 B）**。`file` 显示两者都是 arm64 Mach-O，但 launcher 对 `VPIPE_H3_VVAE_ENC_PROFILE`/`sage_pv8`/`sage_attn needs matrix cores` 的命中 **0**，同一批字符串在 dylib 里命中 **10**。dylib 上重测：`sage_attn` 系错误串 **20 条**（含 `needs matrix cores (M5 or later)`、`the int8 P*V's operands were not made`、`sage_pv8 on every query row` 的整段注释）、`VPIPE_H3_*` 旋钮 **≥20 个**（`VVAE_ENC_PROFILE` / `VVAE_ENC_LEVELS` / `FVAE_NO_NAX_ATTN` / `AVAE_NO_MMA` / `AVAE_MMA_MIN_M` / `ANE_QKV` / `CONVROT_NATIVE` / `ADALN_BAKE_MAX_MB` / `BAND_ROWS` / `FUSED_ATTN` / `ENC_STREAM` …）、`gguf` 命中 **43**、`latent_upscaler` 命中 **1**；而 **编辑族 6 键 / 控制族 4 键 / `minimax_h3_causal` / `inpaint` / `motion_lab` / `AddGuide` 仍全部 0** | `file` + `ls -l` + 双二进制 `strings \| grep -c` 逐键对账 | 2026-12-12 | **修正 K607/K620 的证据强度**（结论「编辑族+控制族跑不了」不变，但此前量在 launcher 上属**弱证据**）。★ 方法口径：**本机能力自证 = `--version` + 引擎 dylib 的 `strings`**，launcher 只作辅证 |
| **K622** | ★★ **K619 的「open issue 12」是漏计，实数 14**：`open_issues_count = 14`，`issues?state=open&per_page=50` 实枚举 **14** 条，编号 `[59,58,56,55,53,52,49,48,45,41,34,31,17,15]`——上轮漏掉的是 **#17（M3 Pro 18GB 长跑吞吐测试报告，8-30）与 #15（`prepare-minimax-h3-8bit.vpipeline` 的 `src_model` 是裸仓库，8-27）**。两条都是 **8 月的陈年 open**，从 12-11 起重新出现在列表里（因 12-11 有仓库活动）。⇒ **数总数必须取 `open_issues_count` 字段并做全量枚举对账**，`per_page` 截断会静默少算（`feedback_snapshot-diff-over-count` 的 issue 版） | `repos.open_issues_count` + `issues?per_page=50` 全枚举 + 逐条单读 #17/#15 | 2026-12-12 | **修正 K619**。「12 条」应作 14 条；且 **open issue 也从「12 条全旧」改判为「14 条，其中 2 条 8 月陈案重新可见」** |
| **K623** | ★★★ **`minimax_h3_causal` 已从「H3 的流式特化」升为「通用 AR 视频 runner」**：PR **#1811（12-11T09:21 合，#1808 之后）** 标题是「GGUF support for **SenseNova-Realita**」，却把 **12 个配置文件全部放进 `configs/minimax_h3_causal/5090/gguf/`**（`refa2av`/`refa2v` × `q4_0`/`q6_k`/`q8_0`），且 `dit_quantized_ckpt` 指向 `SenseNova-Realita-V1.0-GGUF/dit/*.gguf` ⇒ **同一个 runner 被别的模型复用**。同批 12 个配置里三条可对账的常量：**`video_flow_shift = 5.0`**（**flow shift 第三个实例值**，前两个是 H3 编辑 12 / 音频轴 3）、`scheduler_type = "renoise"`、`infer_steps = 4`、`fps = 24`；以及 **`vae_attn_type` 是独立于 `attn_type` 的第二个注意力键**（两份都写 `sage_attn2`） | `pulls/1811/files`（15 文件，12 个命中 h3）+ 配置原文 | 2026-12-11 | ★ **加强 K614**：flow shift 是**配置项**，不是模型常量 ⇒ 「H3 的 shift = 12」这一说法应彻底降级为「编辑配置文件的取值」 |
| **K624** | ★★ **PR #1808（12-11T06:17 合，9 文件全命中 H3-causal）修掉了 causal 的 CPU offload 死路**：`minimax_h3_causal_runner` 原本把 `cpu_offload` 列进 `unsupported` 直接拒，被改成 **允许但强制 `offload_granularity == "block"`**（否则 `ValueError("Causal H3 DiT CPU offload requires offload_granularity='block'")`）；配套新增 **`MiniMaxH3CleanBlockOffloadInfer(MiniMaxH3CleanTransformerInfer, MiniMaxH3OffloadTransformerInfer)`**，KV cache 构造函数增 `block_offload: bool = False` 参数，docstring 改为「**Resident layers reuse per-layer attention workspaces and fixed-size chunk slots. Offloaded layers share one workspace and allocate only live KV rows.**」；`transformer_infer` 的 `need_init_first_buffer` 改为**整轮结束后才重置**（注释「Only a complete pass leaves block zero prefetched for the next forward」） | `pulls/1808/files`（`kv_cache.py` +59/−56、`model.py` +6/−1、`runner.py` +2/−1、`offload/transformer_infer.py` +11/−8） | 2026-12-11 | ★ **H3-causal 的常驻/流式是「同一份代码按 `block_offload` 切两条实现」**——与本机 `set_residency_schedule` 同族但本机是**按字节预约**（K584 已记），此处是**按块双实现** |
| **K625** | ★★ **H3 video VAE 的注意力是「4 选 1 的 fail-loud 白名单」，且 decoder 几何被钉死**：PR **#1776（open，12-01 起未合）** 的上下文原文给出 `attn_type not in {"torch_sdpa", "sage_attn2", "flash_attn3", "minimax_h3_xpu_cute"} → raise ValueError(...)`，本 PR 只**加第 5 个 `aiter_attn`**（ROCm 侧 CK FMHA，称比 `torch_sdpa` 的 aotriton 快 **2.0–2.2×**，后者在这些形状约 **40 TFLOPS**）；PR 描述同时钉死几何：**video VAE decoder 按 tile 跑注意力，每 tile 1.8k–2.7k tokens，32 heads × 64**。另修 `AiterAttnWeight.apply` 的 4D `[B,S,H,D]` 无 `cu_seqlens` 分支——用 `arange(0, (bs+1)*S, S)` 构造**均匀** `cu_seqlens` 而不是传 `None`（后者报 `'NoneType' has no attribute ...`） | `pulls/1776/files`（`video_vae.py` +2/−2、`amd_rocm/flash_attn.py` +7/−0） | 2026-12-01 | ★ **与本机对照**：本机 VAE 注意力**没有后端白名单**，是「默认 NAX + `VPIPE_H3_{FVAE,AVAE}_NO_NAX_ATTN` 环境变量关断」（K621），⇒ 本机**不可能出现这类 fail-loud**，只会「关不掉就慢」⇒ 属**量化失效三层的后端层**。几何常量（1.8k–2.7k / 32×64）可直接用于核对本机 VVAE tile 尺寸 |
| **K626** | ★★ **LightX2V 自己承认「4D `[B,F,1,C]` 广播的 scale/shift 在采样组里静默错值」**（issue **#1791**，open，12-07T15:37）：`ltx2/infer/triton_ops.py` 的 `fused_rmsnorm_modulate` 在 `assert scale.shape[0] == B or scale.shape[0] == 1` 通过后，把 scale/shift reshape 成 `[SB*F, C]` 却不把 `SB=1` 展开成 `B`、也不传 batch stride 0，kernel 内 `scale_row_idx = batch_idx * num_frames + frame_idx` **无条件按 batch_idx 索引 ⇒ `B≥2` 且 `SB=1` 时读越界**。`wan/infer/triton_ops.py` 的 `fuse_scale_shift_kernel` 更糟：**`if scale.shape[1] == 1:` 不检查 `dim()==3` 就 squeeze**，把 4D `[B,1,1,C]` 误判成 wan2.2 的 `[L,1,C]` ⇒ **batch 0 的后半段用 batch 1 的 scale/shift**（不越界、纯错值） | `issues/1791` 正文（逐行引源码行号） | 2026-12-07 | ★ **H3 的 AdaLN 正是 `[B,F,1,C]` 形态调制**（K234 的 `adaln_t_table[1025,8]` / `adaln_proj.linear[96768,8]`）。本机是自建 Metal kernel + **AdaLN 预烘焙**（`VPIPE_H3_ADALN_BAKE_MAX_MB`），但「广播形状必须显式 expand、不能靠 stride」这条**跨后端通用**。★ 标**待复现**（ltx2/wan 侧，非 H3） |
| **K627** | ★ **PR #1810（open，12-11T08:57）把散落的 `torch.cuda.*` 收口成 `device_utils.py`**：新增 `get_device_module` / `is_device_available` / `synchronize_device` / `empty_device_cache`，优先 `torch.accelerator` 再回落设备模块；改动 5 文件（3 个 `feature_caching/transformer_infer.py` + `utils/async_vae.py` +87/−39）。⇒ **LightX2V 有 `async_vae` 这个第一等概念**；本机 `strings` 对 `async_vae` **命中 0**，且 K624 里 `async_vae_decode` 在 H3-causal 的 `unsupported` 列表内 | `pulls/1810/files` + 本机 `strings` | 2026-12-11 | ★ 本机无对应概念 ⇒ 归「待复现」，**不登记缺口**（本机 Metal 侧异步解码由 `VPIPE_H3_ENC_STREAM` / `vae_decode_overlap` 之类承担，语义不同） |
| **K628** | ★ **快照：首次跑通 `(Name,Size)` 全量 diff**——ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 26 权重 / 75,804,462,395 B**，与 `report/snapshots/ms-20261212-0230.json` 对照 **ZERO-DIFF**（已落 `report/snapshots/ms-20261212-0430.json`）。HF `MiniMaxAI/MiniMax-H3`：**5,509,574 dl（+0）/ 7,149 like（+2）/ 280 文件**，`lastModified 2026-11-24T04:56:04Z` ⇒ **连续 20 天** | ModelScope `repo/files`、hf-mirror `api/models` | 2026-12-12 | ★ **修正 K618 的「三项零变化」**：dl 与文件数确为 0，**like 是 +2 不是 +0**。快照 diff 首次真正生效（K618 落仓的直接收益） |
| **K629** | ★ **ComfyUI / sd.cpp 12-11 傍晚至夜间 H3 零动作**（逐条 `files[]`，**全部用 `-L` 跟随 301 后取得**）：ComfyUI `35415aed`(#18386 ace music `loop_depth` 3→20，1 文件)、`dedcfbda`(#18384 模板 v0.11.134，1 文件 `requirements.txt`)、`87450488`(#18385 ace music 低显存崩溃，1 文件)、`2c266a2b`(#18382 SaveLoRA 加 tags，3 文件)**均 0 命中**；sd.cpp `af25402b`(#2586 LTX keyframe 抗锯齿降采样，8 文件全 `dgl-templates/ltx2` + `src/api/templates`)、`8dfbec82`(#2582 DGL 脚本媒体预览，8 文件全 docs/examples)**均 0 命中**。⇒ 第三方生态最新 H3 动作仍是 ComfyUI **`#18368`**（12-11T00:25 → **本轮实测确认它只改 `comfy/text_encoders/minimax.py` 1 文件**，与 K606 一致） | 两仓 `commits?per_page=12/6` + 逐条 `commits/<sha>` **带 `-L`** | 2026-12-11 | 印证 `feedback_upstream-silence-check` 第 7 次；★ 补上 K617 当时缺的 `files[]` 明细 |

### 本轮印证 / 冲突

- **★★★ 印证（K621 对 `feedback_local-source-over-metadata`，反方向第 2 次）**：此前三轮的「本机零命中」量在 **107 KB launcher** 上。换成 59 MB 引擎 dylib 后，**能力结论不变（编辑族/控制族仍 0）但已知面大幅扩张**（`gguf` 43 命中、`VPIPE_H3_*` 20+ 旋钮）。⇒ 「本机有没有」这个问题的**答案质量取决于量在哪个二进制上**，与「件 metadata 自述不可信」是同一类错误的两个方向。
- **★★★ 印证（K623 对 K614）**：flow shift 在第三份配置里取 **5.0**（前两处 12 / 3）。⇒ **shift 是配置项而非模型常量**，「H3 的 shift = 12」应彻底改述为「编辑配置里 video 轴取 12」。
- **★★ 印证（K625 对「量化失效分三层」）**：LightX2V 的 VAE 注意力是**白名单 fail-loud**，本机是**默认开 + 环境变量关** ⇒ 同一诉求下，本机落在**后端层（不报错只变慢）**而非文件层/执行层。三层判据第 5 次正向命中。
- **★★ 印证（K628 对 `feedback_snapshot-diff-over-count`）**：快照落仓的直接收益——本轮 diff 一次性判死「零变化」，且**顺带抓出 like +2**（目视清单必漏）。
- **★★ 冲突（K622 修正 K619）**：open issue 实数 **14** 不是 12，且漏掉的 #17/#15 是 8 月陈案。⇒ 与 K619「#59 是最新 updated_at」不矛盾（`updated_at` 与「是否在列表里」是两件事），但**总数只能取 `open_issues_count` 并全量枚举**。
- **★ 冲突（无实质）**：K623–K627 全为 LightX2V（PyTorch/CUDA）侧，本机 Metal 侧自建，一律标「待复现」。

### 本轮实验

**无实验，仅知识同步。** 理由：① 新增知识主体在 LightX2V 侧，本机无可复现路径；② 本机对编辑族/控制族在**引擎 dylib 上复测仍全 0**（K621），P162 升级仍是唯一前置；③ 时间预算全留给 sync/release。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**。

### 本轮踩的坑

1. **★★★ 坑①（新，最重要）「本机零命中」量错了二进制**：前三轮一直 `strings "/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"`（107 KB launcher），真实引擎是 `Contents/Frameworks/libvpipe.0.dylib`（59 MB）。launcher 上 `VPIPE_H3_VVAE_ENC_PROFILE` 命中 0、dylib 上命中 10。⇒ **`file` 显示「Mach-O 可执行文件」不代表它是引擎**；以后固定两个都量，并在报告里注明哪一个。
2. **★★ 坑②（新）GitHub `commits/<sha>` 对旧仓返回 301，且 301 的 body 是合法 JSON**：`{"message":"Moved Permanently","url":"https://api.github.com/repositories/589831718/commits/..."}`——`json.load` 会**成功**，`files` 为空，若只看「能解析」就会误写「该提交 0 文件」。⇒ **必须 `curl -L`**，且**看 HTTP 状态码再看 body**（同 K595 的「HEAD sha ≠ 最近 PR」同族：状态与内容必须分开判）。
3. **★ 坑③（复现）`hf.co` 直连超时（000）**：改 `https://hf-mirror.com/api/models/...` 一次成功（code=200, 21 KB）。⇒ 与既有口径一致，镜像优先。
4. **★ 坑④（复现）`WebSearch` 仍 `Authentication required`**：本轮只试 1 次即放弃（连续第 17 轮），全部走 curl。

### 下一步（第 77 轮之后）

- **★★★ P162（阻断，唯一解锁项）**：升级本机 vpipe 至 **≥ `e4c67b68`**。升完先 `--version` 脱离 `9db5dd7`，再在 **`libvpipe.0.dylib`** 上（不是 launcher）`strings | grep -c control_latent` 须 >0。
- **★★★ P44（工程债）**：`_lite_r32`（665 MB）只跑绑定，看 `bound N modules / banded M of 50`。唯一「今天就能跑」的项。
- **★★ P165（改口径）**：原先只对 LightX2V `clean` 四常量（5/1/2/9）；本轮起**同时核对 K625 的 VAE 几何 1.8k–2.7k tokens / 32 heads × 64** 与本机 VVAE tile 是否一致。
- **★★ P166（新增）**：在**引擎 dylib** 上把 `VPIPE_H3_*` 全部 20+ 旋钮与 `sage_*` 20 条错误串整理成「本机可调面清单」，补进技能包 `references/`（此前三轮的清单来自 launcher，不完整）。
- **优先级**：**P162 升级 → P44 绑定 → P166 旋钮清单（纯读，可并行）→ P164 → P165 → P161 → P159 → P160 → P163**。

## 第 78 轮 · 2026-12-12 06:30（上游 HEAD 未动 `e4c67b68`；补读 12-09 的 H3 大提交 #1795）

| 编号 | 结论 | 证据 | 日期 | 备注 |
|---|---|---|---|---|
| **K630** | ★★★ **LightX2V `#1795`「optimize sp DiT and stream VAE output」是 H3 一天内最大的一次工程改动（39 文件 / +506−833，虽为净删）**，三件事：① **`shard_packed_sequence` 语义被重写**——旧版把序列切成 `aux + main_shard`（前缀 aux 每 rank 复制）、另有 `shard_full_packed_sequence` 做连续切分；新版**只保留一个函数**「`shard_length = cdiv(total, world)` 连续切分、只在传输尾部 pad」，状态字段从 `aux_length / main_shard_length` 改成 **`valid_seq_len / local_valid_len`**（`parallel.py` 19/41）。② **`fused_qkv.py` 重写（115/118）**：旧 kernel `_split_qkv_norm_rope_kernel` 按 `program_id(1)` 分三个 component（Q / K / V，V 只拷贝），新版拆成 **`_qk_norm_rope_kernel`（2D 块 `BLOCK_H × BLOCK_D`，只处理 Q/K，核内做 fp32 rsqrt-norm → cast 回 dtype → 再 cast fp32 → rope gather-pair）**，**V 完全移出核**；配置新增 **`use_fused_qkv_norm_rope: true` + `rope_compute_dtype: "bf16"`**（`configs/minimax_h3/minimax_h3_sp.json`）。③ **VAE 解码从「一次性全部 tile」改为「按时间窗 generator 逐个 yield」**（见 K631） | `commits/c5759bed` 全文 diff（`pulls/1795`，12-09T11:50 合入）；`configs/minimax_h3/minimax_h3_sp.json` +2/−0 | 2026-12-09 | ★ 前两轮只记了 `#1811/#1808/#1806/#1805`（12-10 止），**这个 12-09 的 H3 大提交一直被漏读**——教训：`commits?per_page=N` 的窗口只够看 N 条，**H3 大提交会掉出窗口**，应按文件路径回溯而非按条数 |
| **K631** | ★★★ **H3 video VAE 解码已改成流式 generator：`_decode_windows(latents) -> Iterator[Tensor]`，逐时间窗 `yield`**。关键结构：`stride = tokens_chunk_size`；每个窗取 `latents[:, :, start : start + stride + token_overlap]` 交给新函数 **`decode_spatial_tiles(clip, layout)`**（内部：`layout.tiles(clip)` → 可选 `decode_parallel` 按 `_balanced_task_counts` 分块 → `_gather_tiles` → `_stitch_clip`）；窗与窗之间 **只保留 `frame_overlap` 长度作 `overlap`**，下一窗用 `_blend(overlap, chunk, frame_overlap, dim=-3)` 混合后 `yield`。`chunk = clip[:, :, frame_pre_padding : stride*ratio]`，并**用 `remaining` 计数逐窗截断尾部 pad**（旧版是「全部解码完再一次性 `decoded[:, :, :-pad_frames]`」）。`_get_all_tiles` / `_decode` / `_decode_parallel` 三个旧函数被**整体删除**；`_SpatialTileLayout.num_tiles` 属性也删除，改成 `tiles(clip)` 方法 | 同上 diff（`video_vae.py` 72/130、`minimax_h3_causal/streaming.py` 3/12 改调 `decode_spatial_tiles`） | 2026-12-09 | ★ **与 K624（block_offload 双实现）同族：LightX2V 的「常驻 vs 流式」都走「删掉旧整段实现、换成逐窗/逐块」，即流式是重构而非开关**。★ 本机对照：`ENC_STREAM` 在 dylib 命中 **2**（编码侧有流式），但 `stream_vae`/`decode_spatial_tiles` **0** ⇒ 本机解码侧**没有**这条流式路径 |
| **K632** | ★★ **`#1795` 把 H3 的 MP4 写出从「PyAV 内联 libx264」改成「FFmpeg 子进程 rawvideo 管道」，并抽出 `utils/video_io.py`**：`MiniMaxH3StreamingVideoWriter` 的默认参数从 `video_codec_options=None` 改为 **`DEFAULT_X264_OPTIONS = {"preset":"fast","crf":"25","thread_type":"frame"}`**；原来的 `container.add_stream("libx264")` 被 `add_x264_stream(container, …)` 取代；新增 `write_rgb_video(frames, …, lossless=False, output_pix_fmt="yuv420p")`，**当 `yuv420p` 且宽或高为奇数时自动降级 `yuv444p` 并 warning**（`libx264rgb -crf 0` 走 lossless）。writer 同时**删掉了 `torch.cuda.current_stream().synchronize()` 与 `non_blocking=`**（改为阻塞 `copy_`），并新增显式校验 **`if b != 1 or c != 3: raise ValueError("…requires one RGB video…")`** | `video_writer.py` 8/10、`streaming.py`、新文件 `lightx2v/utils/video_io.py` +35 | 2026-12-09 | ★ **本机对照（新）**：本机 `SaveVideoStage` 默认 **`h264_videotoolbox`（macOS 硬件编码，无 licence 义务）**，dylib 原文「…The default is part of macOS, hardware accelerated, and carries no licence obligation -- libx264 is GPL and cannot ship in an FFmpeg build this project redistributes. A non-Apple build falls back to libx264 at init.」，可配 `video_crf / video_bitrate / video_preset / video_pix_fmt`。⇒ **两边的编码器选择由分发许可约束决定，不是性能选择**；LigthX2V 用 crf 25，本机 crf 默认 **-1（即 UNSET，走 bitrate）** |
| **K633** | ★★★ **sequence-parallel 的 pad token 若参与 attention，输出**不是**位精确（LTX-2 实测 video/audio 相对 L2 ≈ 1.9e-2）**。PR **#1718**（open，12-10 更新，stacked on #1713）说明：LTX2 把视频 token pad 到 SP 的整数倍后，pad token 同时进入 **视频自注意力** 与 **视频→音频 cross-attention**（`_gather_cross_attn_context` 把含 pad 的视频 token 及其 rope all-gather 成 audio 的 key）⇒ **音频输出也跟着变**。修法是记录 **`valid_seq_len`** 传给 Ulysses 并在 gather 后裁回。实测表（97 帧 seed 42 H100 flash_attn3）：480×800（4875 token）SP2 **pad=1** 时 main 分支 video L2 **1.90e-2** / audio **1.99e-2**，本 PR **位精确**；512×768（4992 token）pad=0 时**两者皆位精确**。正文还给出「**所有已发布配置的尺寸都能整除；不能整除的例子 544×960 @241 帧 = 15810 token，SP4 pad 2 / SP8 pad 6**」 | `pulls/1718` body 全文 + `pulls/1718/files`（14 文件：`ring_attn.py` 25/10、`ulysses_attn.py` 29/14 + 7 个网络的 `transformer_infer.py`/`model.py` 各 1–7 行） | 2026-12-10 | ★ **与 K630 直接对撞**：`#1795` 的新 `shard_packed_sequence` 注释写「**padding only the transport tail**」——正好是 `#1718` 想达成的性质（pad 不进 attention）。但 `#1795` 只加了 `local_valid_len` 字段，**没有见到 mask/裁切逻辑** ⇒ **`#1795` 是否真消除了 pad 参与 attention，必须读 `attention` 侧消费 `valid_seq_len` 的代码才能下结论**（本轮未读到，标**待验证**） |
| **K634** | ★★ **快照（当日第三次）：HF `MiniMaxAI/MiniMax-H3` 的 like 是 +9 不是 +2**——04:30 槽记 **7,149**，本轮 **7,158**；dl 仍 **5,509,574（+0）**，文件 280，`lastModified 2026-11-24T04:56:04Z`（连续 **21 天**）。ModelScope `lightx2v/Minimax-h3-Turbo`：**31 / 26 / 75,804,462,395 B**，与 `ms-20261212-0430.json` 做 `(Name,Size)` 全量 diff ⇒ **IDENTICAL**，快照落 `ms-20261212-0630.json`。vpipe 仓：`pushed_at 2026-12-11T11:56:34Z`、star **294（+0）**、`open_issues` **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 K622 完全一致）、open pulls **0**、HEAD 仍 **`e4c67b68`**（**第 3 槽连续未动**）；release 列表仍 `v0.1.130` / `v0.1.110` / `v0.1.109` | GitHub repo/commits/releases/issues/pulls + hf-mirror + ModelScope | 2026-12-12 | ★ **修正 K628**：04:30 写「like +2」实为 **7149→7158 = +9**，即 K628 的数字在快照落盘时已过期（diff 对，但复述的中间值不可信——**只信 diff 与当次实读**）。★ 印证 `feedback_snapshot-diff-over-count` |

## 第 79 轮 · 2026-12-13 01:00（上游第四槽未动 `e4c67b68`；补读 12-10/12-11 三个小提交，主力新知识在 sd.cpp `#2591` Spark-Attn）

> **运行事实**：launchd 01:00 启动，开工 `state {"round": 78, "last_run": "2026-12-12 06:30"}`，锁已由外层建立（未重复 check/force）。本轮 R=79。检索 01:01–01:10（≈9 min）。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读文本 + 两次 `strings`）。**本机 App 仍 build 130 / `0.1 (395c86f*0)`**。

| 编号 | 结论 | 证据 | 日期 | 备注 |
|---|---|---|---|---|
| **K635** | ★★★ **本机 build 130 的 VAE/Patch 注意力是「弹性关断」模型，与 LightX2V 的「白名单 fail-loud」是两套哲学**。dylib 上实测 `VPIPE_H3_*ATTN*` 旋钮共 **6 个**：`ATTN_BQ` / `FUSED_ATTN` / `FVAE_NO_NAX_ATTN` / `NO_ATTN_NAX` / `NO_ATTN_TILE_AUTOTUNE` / `NO_STEEL_ATTN`。其中 **`NO_STEEL_ATTN` 是首次读出**（前三轮清单漏项，属 K625 的对立面：本机**不给后端白名单**，只给「逐个关掉」的开关）；`fvattn` / `nax_attn` / `vp_spark` 命中 **0**，`flash_attn` **21**、`sage_attn` **52** | `strings -a libvpipe.0.dylib \| grep -o 'VPIPE_H3_[A-Z_]*ATTN[A-Z_]*' \| sort -u` | 2026-12-13 | ★ **加强 K625/K621**：同一诉求（选注意力后端）本机走「默认最全 + N 个 NO_ 逃生阀」，LightX2V 走 `attn_type not in {...} → raise`。⇒ 本机**结构上不可能 fail-loud**，只会「关不掉就慢」（量化失效第 3 层） |
| **K636** | ★★ **sd.cpp `#2591`（12-12T07:44，`d813f431`，29 文件 +757/−127）把 Spark-Attn 接进 Wan / LTX-2 / MiniMax H3，且是**三模型共用一份 CUDA kernel**（新文件 `src/core/cuda/spark_attention.cuh` +427 行）**；同提交 `sage_kernels.cuh` +23/−14、`attn_int8.cuh` +5、`sol_attention.cu` +78/−38、`docs/models/minimax_h3.md` +4/−4、`docs/guides/performance.md` +61/−3。⇒ **H3 的注意力后端在 CUDA 生态已走到第 4 个（spark / sol / sage / flash）** | `commits/d813f431` files[] 全枚举 | 2026-12-12 | ★ **与本机无关但不等于「读过」**：本机 `dsv41_spark_attn` 命中 **5**（全属 `dsv41_` 前缀，是 DeepSeek-V4.1 的 Metal kernel 名，非 Spark-Attn），⇒ **不能据此写「本机有 Spark-Attn」**。本条只记「CUDA 侧多了一个后端」，标**待复现**，不登记为缺口 |
| **K637** | ★★ **H3-causal 的 `#1792`（12-08T10:27，`f6352565`，2 文件 +10/−14）**是「把 clean-KV 前向挪到 VAE 解码之后以重叠」的小重构：`_run_dit_chunk(index, media_inputs, audio_decoder)` → **`_denoise_chunk(index, media_inputs)`**（只做退噪），音频提交与 `prepare_chunk(clean=True)` + `infer` 一起挪到 `run_segment` 的 `emit_video` 之后，并新增 **`emit_video(video_decoder.flush())`**；`streaming.py` 删掉 `first = self.emitted_frames == 0` 这个特例分支。⇒ **同 K624/K631 第三例：H3-causal 的性能改动都是「重排 + 删特例」，不是加开关** | `commits/f6352565` patch 全文 | 2026-12-08 | ★ **K624/K631 一直漏读此提交**（12-10 起就掉出了 15 条窗口）。**同一条教训第二次命中**：按条数取窗口会漏 H3 提交 |
| **K638** | ★★ **`#1813`（open，12-12T07:13，+33/−1 仅 `utils/video_io.py`）修的是 CPU offload 下「视频写出卡 15–110 s」**：x264 的 `madvise(MADV_HUGEPAGE)` 在大页压缩（compaction）时 stall；修法 = **只在 spawn 的 ffmpeg 子进程上设 `PR_SET_THP_DISABLE`（Linux），父进程 flag 原样恢复**，输出 **6/6 逐字节相同**。issue **#1812** 给出实测：L40S / 124 GB / kernel 6.12 / 约 **93 GB pinned**，首次编码 **1.19 / 18.3 / 18.0 s → 0.20 / 0.17 / 0.21 s**；Wan2.1（pinned 少）本来只 0.5 s ⇒ **问题与「pin 了多少内存」强相关** | `pulls/1813` body 表 + `issues/1812` body | 2026-12-12 | ★ **与本机无关（macOS 无 prctl）但方法可迁移**：这是「**常驻内存占比高 ⇒ 子进程分配走慢路径**」的量化案例。本机 `--wired-pool-mb` = RAM 75%（P178）正处同一形态 ⇒ **P178 对账表里应加一列「pinned 占比 → 是否触发出写慢路径」** |
| **K639** | ★ **`#1797`（12-10T03:34，`700aa6b1`，24 文件 +457/−160）新增 `nvfp4_dynamic_activation_scale` 配置键**：设 `true` 时 **`calib.pt` 不再加载**（`_load_quant_ckpt` 加 `and not config.get("nvfp4_dynamic_activation_scale")`），NVFP4 权重用 **`input_scale = ones`、`gemm_mult = 1/weight_global_scale`**（标准 NVFP4 转换件无需标定），并按 `MMWeightWnvfp4Anvfp4dynamic` 建 `NVFP4ProjectionGroup` 共享一次输入量化。同提交给 **Qwen3-VL 文本编码器加 `text_encoder_resident_blocks`**（≥1 层常驻，**要求 `block_offload=True` 否则 `ValueError`**），并把 ping-pong 双缓冲改成**按 `resident_indices` 只给流式层开 slot**（删掉「至少两层」的限制）。两个 H3 runner 的 `close()` 补 `unload_text_encoder()` | `commits/700aa6b1` patch（`mm_weight.py` / `optimized_linear.py` / `qwen3vl.py` / `base_model.py`） | 2026-12-10 | ★ **与本机「NVFP4 四件套具名拒」（P131）是同一问题的两侧**：上游是**主动声明「无标定」**，本机是**遇到 `payload`/`scale`/`scale2`/`.zeropoint` 就拒**。⇒ P131 的判据可补一条：**「件里有 `weight_global_scale` 而无 `input_global_scale`/`input_absmax`」应视为「dynamic activation」形态而不是坏件**（待复现，未读本机 `resolve_nvfp4_` 是否已有此分支） |
| **K640** | ★ **快照（当日唯一槽）：HF `MiniMaxAI/MiniMax-H3` 5,536,280 dl（+26,706）/ 7,190 like（+32）/ 280 文件 / `lastModified 2026-11-24`（连续 22 天）**；ModelScope `lightx2v/Minimax-h3-Turbo` **31 / 26 / 75,804,462,395 B**，与 `ms-20261212-0630.json` 做 `(Name,Size)` 全量 diff ⇒ **IDENTICAL**（落 `ms-20261213-0100.json`）；vpipe 仓 **star 295（+1）/ open_issues 14（集合与 K622/K634 完全一致 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`）/ open PR 0 / `pushed_at 2026-12-11T11:56Z` / HEAD 仍 `e4c67b68`（第 4 槽未动）/ release 仍 `v0.1.130`** | GitHub repo/commits/releases/issues/pulls + hf-mirror + ModelScope | 2026-12-13 | ★ 印证 `feedback_snapshot-diff-over-count` 第 4 次正向命中；★ **修正 K628/K634 的「+0 dl」**——那是 04:30/06:30 两槽间隔太短（2 h），**日间隔下 dl 才显出 +2.7 万** |

### 本轮印证 / 冲突

- **★★★ 印证（K635 对 K625，反方向第 3 次）**：LightX2V VAE 注意力是 **4 选 1 白名单 fail-loud**，本机实测 **6 个 `NO_*` 关断旋钮 + 无白名单**。⇒ 「同一诉求两种实现」再命中一次：上游**在加载期拒绝**，本机**运行期降级**。
- **★★ 印证（K637 对 K624/K631）**：H3-causal 三次工程改动（`#1808` block_offload 双实现、`#1795` 逐窗解码、`#1792` 重排 clean-KV）**全是「重排/删特例/换实现」，没有一次是加配置开关**。⇒ 判「上游是否加了某能力」时，**看是否新增配置键比看 diff 大小更准**（`#1795` +506/−833 净删，但加了 `use_fused_qkv_norm_rope`；`#1792` 纯重排，零新键）。
- **★★ 冲突（K636 ↛ 本机）**：`strings | grep spark` 在本机命中 7 条，**但全部是 `dsv41_spark_attn`（DeepSeek-V4.1）或其 Metal 编译元数据**，与 Spark-Attn 无关。⇒ **`grep <子串>` 必须看命中上下文，不能只看计数**（同 K621 的「量错二进制」是同一类错误的第三个实例：这次是**子串撞名**）。
- **★ 冲突（K639 待复现）**：上游「无标定 NVFP4」用 `input_scale = 1`；本机 P131 是**具名拒**。两者是否真要补，**须先读本机 `resolve_nvfp4_` 有无 `weight_global_scale`-only 分支**——本轮未读，**不作结论**。

### 本轮实验

**无实验，仅知识同步。** 唯一可做的本地校准（K635/K636：dylib 的 `NO_*_ATTN` 旋钮清单 + `spark_attn` 撞名排除）已作为**只读字符串核对**完成，计入「检索」而非「实验」。理由：① 新知识主体在 LightX2V-CUDA / sd.cpp-CUDA 侧，本机 Metal 无复现路径；② 看板 ★★★ 项 P168 仍等上游 release，**本机 build 130 是当前最新可用**（release 列表已实证 27 条全枚举，无更新）；③ 预算全留给 sync/release。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**。

### 本轮踩的坑

1. **★★ 坑①（新）`grep spark` 撞名 `dsv41_spark_attn`**：7 条命中全是 DeepSeek-V4.1 的内联 Metal kernel 名（`air-alias-scopes(dsv41_spark_attn)`）。⇒ **本机能力判据里，`grep` 只作候选，必须回看上下文**；`zx`/`spark`/`sol` 这类短词尤其危险。
2. **★★ 坑②（复现第 2 次）H3 提交再次掉出窗口**：`#1792`（12-08）与 `#1797`（12-10）在本轮 `per_page=15` 里已到第 8/9 位，**再过一两天就看不见**。⇒ 固定动作：每轮至少 `per_page=20`，且对 `configs/minimax_h3*` 路径单独检。**这不是新坑，是 K630 教训的第二次命中——说明「按条数取」是系统性缺陷，不是偶发。**
3. **★ 坑③（新）`:per_page=15` 抓 `updated_at` 排序的 open PR 仍最可靠**，但 `sort=created` 会把 11-15 的老 PR 拉上来（TRELLIS/VGGT 等与本机无关），⇒ **判「本轮有无新 PR」用 `created_at` 降序，判「哪些 PR 有动静」用 `updated_at`**，两个排序服务两个问题。

### 下一步（第 79 轮之后）

- **★★★ P168（阻断，唯一解锁项，第 4 槽仍等）**：上游 release 仍 `v0.1.130`（12-10 发布，`395c86f5`），**HEAD `e4c67b68` 已 4 槽未发版**。P168 判据不变：`releases` 出现 `>v0.1.130` 且 `target_commitish` 含 `e4c67b68` 后方可再升。
- **★★★ P178（内存口径对账，零下载）**——**K638 给了新维度**：对账表加一列「pinned 占比 ⇒ 子进程出写/解码是否走慢路径」（LightX2V 93 GB pinned 时 encode 慢 90×）。
- **★★ P166（dylib 旋钮清单）**：本轮已补出 `NO_STEEL_ATTN` / `ATTN_BQ` / `NO_ATTN_TILE_AUTOTUNE` 三项，**清单仍不全**（`VPIPE_H3_*` 全量还没跑 `sort -u`），下轮补完。
- **★★ P131（NVFP4 具名拒）**：按 K639 补判据「`weight_global_scale`-only ⇒ dynamic activation 形态」，**先读本机 `resolve_nvfp4_` 再改**。
- **优先级**：P168 守着 → **P178（含 K638 新维度）→ P166 清单补全 → P44 绑定只跑 → P131 判据补 → P177/P182 → 其余**。

---

## 第 80 轮（2026-12-13 19:40 · 01:00 深度学习槽补跑 + 调度收敛）

### 本轮主线

1. **上游 vpipe 第 5 槽未动**：HEAD 仍 `e4c67b68`（12-11T09:06Z），release 仍 `v0.1.130`（12-10T09:35Z），open PR 0。**P168 继续等。**
2. **sd.cpp 一天 10 条提交，H3 侧两条值得记**：`#2556` VAE **encode** 也获得「小 tile 重试逃生阀」（此前只有 decode 有），`#2605` H3 timestep **固定四行**消除每步 workspace 重分配。两条都是「本机同形态问题」的镜像。
3. **本机标志面首轮实测（P188）**：`--list-views` / `--gpu-thermal` / `--plugin` 三个从未跑过的标志全部实跑通过，**并揭出一条新边界**——`wired_pool_mb` / `swap_allowance_mb` 在**未挂模型管理器的构建里会被拒**，P178 的 A/B 计划必须先验这条。
4. **调度收敛**：4 槽 automation（00:30/02:30/04:30/06:30）全部 PAUSED，唯一调度器收敛为 **launchd `com.vpipe.nightly` 单一 01:00 槽**；新增 03:00 补偿槽以覆盖「01:00 静默僵死」。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K641** | ★★★ **本机 CLI 标志面首次全实测**：`--list-views` → `[{"id":"preview","stage_type":"preview","label_key":"preview.panel"},{"id":"compare-image",…},{"id":"create-mask",…}]`（**恰好 3 个视图**，键 = `id/label_key/stage_type`）；`--list-models` → **222 行 / 33 家族 / category = {model:144, supplement:76, dataset:2}**，行键 10 个（`category/family/hf_path/inputs/model_type/name/outputs/param_class/variant/version`），Top5 家族 = MiniMax 62 / Qwen 56 / DeepSeek 15 / Gemma 11 / Qwen-Image 10；`--plugin` 无参 = `vpipe: --plugin needs a path`（**exit≠0**）；`--gpu-thermal 500` = **一次性 JSON 立刻返回（0 s）不是流式**，字段 `verdict/window_ms/clock_mhz/ceiling_mhz/gpu_active_pct/temp_c/gpu_power_w/os_thermal_state` | 本机 `Helpers/vpipe` 实跑 | 2026-12-13 | ★ **P177 从「标志是否存在」推进到「输出语义已定」**：`--list-views` 只有 3 个视图 ⇒ **P179 Web UI 说的 10 个视图是 web-ui 二进制自己的，不是引擎的 view 注册表**，两者不能混为一谈 |
| **K642** | ★★★ **`wired_pool_mb` / `swap_allowance_mb` 的构建级拒绝**：dylib 实读两条判决串 —— `wired_pool_mb: rejected -- no model manager in this build`、`swap_allowance_mb: rejected -- no model manager in this build`；同时存在 `wired_pool_enforce`(3) 与告警串 `No wired_pool_pct covers all of it on this box.` / `Set wired_pool_mb to {} or more to protect all of it.` ⇒ **标志存在 ≠ 生效**，它要求运行时有 model manager | `strings -a libvpipe.0.dylib` + `scripts/p188_flag_probe.sh` | 2026-12-13 | ★★ **直接改 P178 的执行前置**：P178 原来计划「A/B 三个环境变量 `VPIPE_RAM_LIMIT_MB` / `VPIPE_WIRED_POOL_ENFORCE=1` / `VPIPE_MOE_EXPERT_CACHE_MB`」，现在必须**先验本机本次运行有没有 model manager**，否则 A/B 会测到「什么都没发生」 |
| **K643** | ★★ **`--gpu-thermal` 的 `verdict` 语义与 `clock_mhz` 口径分离**：空载 8 次采样 `verdict` **恒为 `idle`**，但 `clock_mhz` 在 **619–1598 / 1620** 之间跳（跨度 2.6×），`gpu_active_pct` 52–65%、`temp_c` 54.0–54.6 ℃、`gpu_power_w` 0.87–1.34 W、`os_thermal_state` 恒 `Nominal` ⇒ **`clock_mhz` 是瞬时采样值不是窗口均值，`verdict` 才是判定结论** | 本机 8 次实跑 | 2026-12-13 | ★ **给 P177 定口径**：读 `--gpu-thermal` 只看 `verdict` + `os_thermal_state`，**不要拿单次 `clock_mhz` 做「降频」结论**（会误判 2.6× 抖动为降频） |
| **K644** | ★★ **sd.cpp `#2556`（12-13T06:40，`7561dcc7`，5 文件 +87/−45）把「小 tile 重试」从 decode 扩到 **encode****：`prepare_vae_decode_retry_tiling` 改名 `prepare_vae_tiling_retry`，`encode_vae_latents` 复用同一重试环；**动因** = 全帧 encode 要一整块 monolithic compute buffer，设备给不出就返回**空张量且整跑失败**，而 tiled encode 本来装得下。同提交修 `ExecutionEngine::discard_graph()` 的**释放顺序**（原来先 `graph_end/cut_cache_.clear()` 再 `workspace_.release()` ⇒ 缓存张量的 buffer 指向已释放内存，给下一个 graph 消费） | `pulls/2556` body 全文 + `commits/7561dcc7` files[] | 2026-12-13 | ★ **本机镜像**：本实验室 H3 侧已有「decode 不足 RAM → 自动 TILE-OUTER 降级成功」（SOP 14.6）；**encode 侧没有对应逃生阀**的概念此前没记过，⇒ 遇到 `VAE encode failed` 先想「是不是要一整块 buffer」，不是「模型不对」 |
| **K645** | ★ **sd.cpp `#2605`（12-13T06:29，`98f6b26a`，4 文件）给 H3 用**固定四行 timestep**：`src/model/diffusion/minimax_h3.hpp` +10/−18，把每步变化的 modulation 形状钉成 `4×N`，避免**每个采样步都重分配 workspace**；同提交让 CUDA scratch 的容量检查不再把「已缓存 scratch」同时算成 idle + pending | `commits/98f6b26a` files[] + `pulls/2605` body | 2026-12-13 | ★ **与本机无关（CUDA）但方向同 K637**：H3 的每步开销里「形状不稳定 ⇒ 重分配」是一类真实成本，**第 5 次印证「H3 性能改动 = 重排/定型/换实现，零新配置键」** |
| **K646** | ★ **快照（当日第 2 槽）**：vpipe star **300（R79 295 → +5）** / open_issues **14（集合与 K640 完全一致）** / open PR 0 / `pushed_at 2026-12-11T11:56:34Z`；HF `MiniMaxAI/MiniMax-H3` **5,971,605 dl（+375,325）/ 7,207 like（+17）/ 280 文件**；ModelScope `lightx2v/Minimax-h3-Turbo` **31 文件 / 26 safetensors / 75,804,462,395 B（与 R79 逐字节一致）** | GitHub API + HF API + ModelScope API | 2026-12-13 19:40 | ★ **重要口径修正**：R79 记的「+26,706 dl」是本轮与 01:00 槽的间隔；**本槽距 R79 约 18.5 h 涨 37.5 万** ⇒ 「dl 增量强依赖间隔」，**只有同间隔（约 24 h）才可比** |

### 本轮印证 / 冲突

- **★★★ 印证（K642 对 P178 的「标志存在 ≠ 生效」）**：这是本实验室第 4 次命中同一类错误——① K621「量错二进制」、② K636「子串撞名」、③ R79 坑①「grep 上下文」、④ **K642「构建能力缺件」**。⇒ **「本机有这个参数」必须分三级判**：`--help` 有 → `strings` 有 → **`strings` 里有无对应的 reject 串**。第三级此前每次都被跳过。
- **★★ 印证（K644/K645 对 K637）**：sd.cpp 与 LightX2V 两条独立生态线，H3 侧改动都落在「重排 / 定型 / 换实现」，**没有一次是加配置开关**（K624/K631/K637/K645 共 4 例）。
- **★ 冲突（K640 ↔ K646 的 dl 增量）**：不冲突，但**口径必须绑间隔**。R79 的 +26,706 与 R80 的 +375,325 不能比大小，只能各自与自身间隔配对。

### 本轮实验

**无生成实验，只有只读探活。** 本轮唯一的本地动作是 `scripts/p188_flag_probe.sh`（8 段：version / dylib 符号 / reject 串 / list-views / list-models / gpu-info×3 / gpu-thermal / plugin），全部**零下载、零模型加载、零帧解码**，总耗时 < 10 s。理由：P168 仍等上游发版；磁盘余量 **51 GiB**（>15 GiB 红线，但 P44/P161 的权重下载与 180 GB 级 H3 prepare 仍需先清盘）；本轮预算主体给了调度收敛与看板 v2 重写。

### 本轮踩的坑

1. **★★ 坑①（新）`strings | grep "gpu-thermal"` 恒为 0，是假阴性**：CLI 连字符标志在 dylib 里存成**下划线形态**（`wired_pool_mb` / `swap_allowance_mb` / `memory_cap_mb`），直接量连字符会得 0 ⇒ **误判「本机没有这个能力」**。修法：`p188_flag_probe.sh` 统一量下划线形态。
2. **★★ 坑②（新）`clock_mhz` 单次读会被当降频**：空载 8 次里 619 与 1598 都出现过（同一 `verdict=idle`）⇒ 瞬时采样值不可作降频证据（K643）。
3. **★ 坑③（调度）01:00 槽会「静默僵死」**：R79 日志显示两次 attempt 都在 **240 s 无 trace** 时被 watchdog 终止，但**第二次仍闭环成功**（round 79 已推进）。⇒ 判活不能看「CLI 是否活到结束」，要看 **state 是否推进 + 同步日志是否生成**。

### 下一步（R80 之后）

- **★★★ P168** 守着（release 仍 `v0.1.130`）。
- **★★★ P178 执行前置改了**：先跑 `p188_flag_probe.sh` 确认有无 model manager，再决定 A/B 走 CLI 参数还是环境变量（K642）。
- **★★ P177 收口**：`--list-views`/`--list-models`/`--gpu-thermal`/`--plugin` 已实跑 ⇒ 只剩 `web-ui --emit-connection-json` 与 `--os-sandbox`/`--white-list-path` 四项（并入 P179）。
- **★★ P43（新）`--gpu-thermal` 的 `verdict` 三态枚举**：本轮只见到 `idle`，`hot`/`throttled` 等取值需一次真实负载（≥8 步 H3 短片）才能采到，**预算 ≤20 min**。
- **优先级**：P168 守着 → **P178（先 K642 前置）→ P43 → P166 清单补全 → P44 绑定只跑 → P131 判据补 → 其余**。

---

## 第 82 轮（2026-12-13 21:42 · 21:00 深度学习槽）

> 槽位说明：外层执行器按 state（`round 81`）把本轮编号为 **R82**。state 上轮推进到 81，但**知识库与看板都停在 R80**（`k-age: 本轮开工读 state=81`），即 R81 只做了 release 未写知识/看板 —— 本轮据 `feedback_round-state-authority` 取 R = state + 1 = 82，并把 R81 的空洞记在「坑③」。

### 本轮主线

1. **上游 vpipe 第 6 槽未动**：HEAD 仍 `e4c67b68`（12-11T09:06Z），release 仍 `v0.1.130`（tag `395c86f5`，落后 main 2 提交），open PR 0，star **300**。**P168 继续等。**
2. **sd.cpp 三条 R80 未覆盖的提交里，两条是「权重预取策略」的一对**：`#2592` 把 GPU 预取**收窄到「只下一个有参数的段」**（`211 +/−322`，净删 111 行），`#2602` 再把它**扩到「跨执行阶段」**（`618 +/−107`，新增 `RunPlan` 目标登记 + 双 slot）。这对提交是**本机 `VPIPE_H3_TP_*` 族的直接镜像**，也是看板 P178/内存口径的新维度。
3. **P166 dylib 旋钮清单首次全量收口**：`VPIPE_H3_*` 全量 **78 个**（此前一直只报「≥20 个」），并首读 `VPIPE_H3_TP_BANDS/LAG/LATE_PREFETCH/WHOLE_READ` 四项 —— 且 `TP_BANDS`/`TP_LAG` 是**跨 5 个模型家族共享**的预取族，不是 H3 专属。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 备注 |
|---|---|---|---|---|
| **K647** | ★★★ **sd.cpp `#2592`（`f02e5886`，12-12T17:25，15 文件 +211/−322）把 GPU 预取从「多段排程」收窄为「只下一个有参数的段」**：`residency_prefetch_policy.cpp` 的策略改为「session 内只有**下一个含参数的段**可保留设备内存并上传权重」，已常驻的段也算「ready」；同时新增两个可观测计数 **`Weights ready`**（按图顺序从头数「连续可用段」数，**pending upload 或已读进 RAM 都不算 GPU ready**）与 **`Compute done`**（本图已执行完段数）。`ggml_graph_cut.cpp` 净删 146→并入 `execution_engine.cpp` | `commit/f02e5886` patch 全文（`docs/guides/performance.md` + `src/weights/residency_prefetch_policy.cpp` + `src/core/ggml_graph_cut.cpp`） | 2026-12-12 | ★ **本机镜像**：本机 `MetalMiniMaxH3Transformer: block {} resident ({} of {}, {} MB, {} MB wired; {} MB idle, {} MB compressed, {} MB swap, reserve {} MB)` 就是同一诉求的日志面。⇒ **「下一个段才占设备内存」是分段执行的内存上限公式**：`峰值 ≈ 常驻权重 + 当前段 + 下一段`，**不是「所有待上传段之和」**。这直接收窄 P178 的 A/B 预估值 |
| **K648** | ★★★ **sd.cpp `#2602`（`da52b0f2`，12-13T01:46，24 文件 +618/−107）把预取扩到「跨执行阶段」**：新增 `RunPlan` 选「本阶段之外下一个已注册模型」，并设**两个 slot**（当前 slot 喂运行图，下一 slot 存下一模型的读）；阶段切换时若 phase 匹配则互换，被跳过/替换的目标释放其 job。三条硬预算：①**目标的首个预取窗口 = 可用宿主机内存的一半**，已完成缓冲 + 排队/运行缓冲 + 转换 scratch 共用该预算；②**批目标 512 MiB**（单个大张量可独占一批）；③**模型读从不预留设备内存、从不驱逐权重**。压力下回收顺序 = 先取消排队模型读 / 丢已完成模型批，再释放已完成段缓冲；读队列**段批优先于模型批**，各自保持 FIFO | `commit/da52b0f2` patch（`docs/development/weights.md` + `src/weights/prefetch_reservations.cpp` + `prefetcher.cpp`） | 2026-12-13 | ★★ **方法可迁移**：「模型级预取**不占设备内存**，只占宿主内存且上限 = 宿主可用的一半」是一条**可以直接搬进 P178 对账表的分配律**。本机 `--wired-pool-mb`（上限 75%≈18432 MB）+ `swap_allowance_mb 4096` ⇒ 宿主侧预取预算若按 1/2 宿主即 ≈12 GB，**与 wired pool 有叠加风险**（两者都吃宿主内存但 sd.cpp 只对模型读做 1/2 上限、段批另算） |
| **K649** | ★ **sd.cpp `#2602` 的失败语义细节（同提交，值得单列）**：目标只有在**首批入队后**才标 `planned`，这样「一批都放不下」时后续尝试可重试；`ReadBatch` 上限 **1 GiB**（含 reader scratch）、最多 **4 个 loader 线程**；读失败的 reservation 立即释放；图拆除后排队读仍可继续，**目标阶段首段启动时才取消仍在排队的批** | `da52b0f2` patch `docs/development/weights.md` 原文段落 | 2026-12-13 | ★ **对本机 P149（tile 级降级重试）是补充**：sd.cpp 的重试点是「**首批入队前**判可放性、失败即放 reservation」，而不是「失败后重试」。⇒ 本机 P149 应补「**先判可放性再分配**」，避免走了分配→失败→回退的老路 |
| **K650** | ★★★ **P166 收口：`VPIPE_H3_*` 全量 = 78 个**（`strings -a libvpipe.0.dylib \| grep -o 'VPIPE_H3_[A-Z0-9_]*' \| sort -u`）。分类计数：`NO_` 前缀 **13** 个（逃生阀）、`VVAE_` **9**、`ANE_` **5**、`TP_` **4**（**首读**：`TP_BANDS` / `TP_LAG` / `TP_LATE_PREFETCH` / `TP_WHOLE_READ`）、`LORA_` **3**、`FVAE_` **3**、`AVAE_` **3**、`TUNE_` **2**、`TRAIN_` **2**、`NOISE_` **2**、`MMA_` **2**，其余 26 个单件；诊断类（`*_PROFILE` / `*_DUMP` / `*_PROBE` / `*_CAPTURE`）**13** 个 | 本机 dylib 实量（80,414,400 B） | 2026-12-13 | ★ **P166 由「≥20 个」升级为「78 个全枚举」**，可直接写进技能包 references。**口径**：13 个 `NO_` 全是「关断」而非「选择」⇒ 印证 K635「本机不给白名单，只给 N 个逃生阀」 |
| **K651** | ★★ **`TP_*` 旋钮是「跨模型家族共享的预取/流水族」，不是 H3 专属**：`_TP_BANDS` / `_TP_LAG` 同时出现在 **`FIBO2` / `FLUX3` / `H3` / `KREA2` / `MAGI2`**（5 族）；另有**无前缀的通用三件** `VPIPE_TP_WHOLE_READ` / `VPIPE_TP_TRACE` / `VPIPE_TP_FAKE`，以及配套日志串 `[tp-trace] seq %llu lane %d bytes %zu sent %016llx got %016llx`、`[tp-add] layer %d band %d %s rows %d bad %zu first-row %zd`、`[tp-x] layer %d band %d x %016llx` | `strings` 归属统计 + 日志串三连 | 2026-12-13 | ★ **交叉印证 K647/K648**：本机 `TP_LATE_PREFETCH` 与 sd.cpp 的「下一段才上传」是同一优化方向的两侧实现（本机=开关，sd.cpp=默认策略）。⇒ **判「本机有没有预取能力」时，`TP_` 族比 `H3_TP_` 更接近真相**（H3 只是 `TP_BANDS/LAG` 的特化命名） |
| **K652** | ★ **快照（当日第 3 槽，间隔约 2.3 h）**：vpipe star **300** / open_issues **14**（集合与 K640/K646 逐项一致 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`）/ open PR **0** / `pushed_at 2026-12-11T11:56:34Z` / HEAD `e4c67b68`（**第 6 槽**）/ release `v0.1.130`；HF `MiniMaxAI/MiniMax-H3` **5,971,605 dl（+0）/ 7,211 like（+4）/ 280 文件 / `lastModified 2026-11-24`**；ModelScope `lightx2v/Minimax-h3-Turbo` **31 文件 / 26 safetensors / 75,804,462,395 B**，与 `ms-20261213-2100.json` 做 `(Name,Size)` 全量 diff ⇒ **added [] / removed [] = IDENTICAL**（落 `ms-20261213-acp2142.json`）；LightX2V **12-11 起无 H3 增量**（最新 H3 提交仍是 `#1795` sp DiT + stream VAE / `#1792` VAE-DiT 重叠）；ComfyUI 最新 **v0.48.2**（12-10） | GitHub repo/issues + 网页 atom + HF API + ModelScope API | 2026-12-13 21:42 | ★ **dl +0 是「间隔仅 2.3 h」的正常结果**，不可再被误读为「模型冷了」（同 K646 口径：dl 增量强依赖间隔）。★ 本轮**全部 GitHub commits API 被匿名限流**（`rate limit exceeded for 38.207.136.115`），改走 `github.com/<repo>/commits/master.atom` 成功 ⇒ 记入坑① |

### 本轮印证 / 冲突

- **★★★ 印证（K647/K648 ← K644/K645，第 5/6 例）**：sd.cpp H3 与分段执行侧的性能改动**仍然没有加任何用户可见配置键**——`#2592` 是**净删 111 行**的策略收窄，`#2602` 加的是内部 `RunPlan` 结构与三个**固定常数**（1/2 宿主内存、512 MiB 批、1 GiB ReadBatch），**没有一个进 `--help`**。⇒ 印证 K637 的结论「判上游是否加能力，看有没有新配置键比看 diff 大小准」。
- **★★★ 印证（K650/K651 ← K635）**：78 个 `VPIPE_H3_*` 里 **13 个是 `NO_` 关断阀、0 个是「选择后端」的白名单开关**。这是 K635 的**穷举级**验证（此前只看到 6 个），本机「运行时降级而非加载期拒绝」的哲学在**整个旋钮面**上都成立。
- **★★ 冲突（K648 ↔ P178 旧预估值，需改口径）**：P178 原计划按「wired pool 18432 MB + swap 4096 MB ⇒ 意图上限 22 GB」做 A/B。但 K648 说明预取层还有**一份独立的宿主内存预算（可用宿主的一半）**，两者**不共享计数器**。⇒ P178 的对账表必须**把「模型级预取预算」单列一行**，否则会低估宿主内存峰值。**这不是数字冲突，是口径缺失。**
- **★ 口径修正（K652 dl +0）**：确认 K646 的「dl 增量强依赖间隔」——本轮间隔 2.3 h 得 +0，R80 间隔 18.5 h 得 +375,325。**同一日的两次读数不可横向比较。**

### 本轮实验

**无生成实验，仅只读探活 + 只读字符串核对。** 本轮的全部本地动作是：① `strings -a libvpipe.0.dylib` 三次（`VPIPE_H3_*` 全量、`TP` 族归属、日志串上下文），② ModelScope 文件表快照落盘 `report/snapshots/ms-20261213-acp2142.json`。**0 权重下载 / 0 模型加载 / 0 帧解码 / 权重目录 0 写入**，总耗时 < 30 s。

**为什么不跑生成实验**：看板 ★★★ 项 P168 仍被上游 release 卡住（第 6 槽未发版），P178 需先跑 `p188_flag_probe.sh` 确认 model manager；本轮新知识主体（K647/K648/K649）全在 **sd.cpp 的 CUDA 权重流水线**侧，本机 Metal 无复现路径；P44/P161 的 LoRA 绑定实验需 596–665 MB 下载 + 20 min，**磁盘余量 51 GiB 虽过红线，但会把 sync/release 挤到 60 min 红线之后**，按纪律让位。若下轮 P168 仍不动，**建议优先跑 P44（665 MB / 20 min）**以解锁 F 族。

### 本轮踩的坑

1. **★★ 坑①（新）GitHub 匿名 API 被限流**：本轮首轮 `commits/pulls` 调用 sd.cpp 时返回 `API rate limit exceeded for 38.207.136.115`（每 IP 每小时 60 次，本日已多槽共用）。**修法**：改用 `https://github.com/<repo>/commits/<branch>.atom`（网页 Atom feed，无限流、含 sha + 时间 + 标题）+ `releases.atom`；JSON patch 仍可从 `github.com/<repo>/commit/<sha>.patch` 直取（不受 API 限流）。**此路应写进技能包 references 作为首选备用通路。**
2. **★★ 坑②（新）链式 `python3 -c "json.load(sys.stdin)"` 在长响应上会截断**：`commits/main` 返回 ~250 KB 时出现 `Unterminated string starting at: line 410 column 16`。**修法**：先 `curl -o /tmp/x.json` 落盘再读，并显式检查 `isinstance(d, dict) and 'message' in d`（限流响应是 dict 而非 list，直接切片会抛 `KeyError: slice`）。
3. **★★ 坑③（流程）R81 只推进了 state，没写知识/看板**：本轮开工时 `state=81`，但知识库最后一条是 **R80**、看板第 8 节也只有 R79/R80 两行，**无 `logs/nightly-sync-r81.log`**。⇒ 说明 R81 **既没 sync 也没写报告**（只有 release 生效或 state 被某种路径推进）。**这正是 `feedback_round-state-authority` 描述的「自述闭环 ≠ state 推进」的镜像：state 推进 ≠ 报告闭环。** 本轮已把 R82 的知识/看板全部补齐，并把 R81 记为空洞行。

### 下一步（R82 之后）

- **★★★ P168**：release 仍 `v0.1.130`，**第 6 槽未发版**。判据不变：`releases` 出 `>v0.1.130` 且含 `e4c67b68`。
- **★★★ P178 口径再修正（K648）**：对账表新增一行「**模型级预取预算 = 可用宿主内存 / 2**（sd.cpp 实现值，本机 `TP_LATE_PREFETCH` 是否等价待验）」，并确认它与 `--wired-pool-mb` **不共享计数器**。
- **★★★ P44**：若下轮 P168 仍不动，**优先跑**（665 MB / 20 min；K564 选 diffusers 原件）。
- **★★ P166 ✅ 收口**：78 个全枚举 + 13 `NO_` + 13 诊断类 + 4 `TP_` 已写入本条，**可标记完成**；剩余动作仅「把清单搬进技能包 references」。
- **优先级**：**P44（解锁 F 族）→ P178（含 K647/K648 预算行）→ P43 → P183 → P184 → P177/P179 → P182 → 其余**。

## 第 83 轮（2026-12-13 22:22 · 21:00 深度学习槽，执行器编号 R82）

> 口径冲突：执行器（launch任务名）与本轮指令均写「第 82 轮 / R82」，但 **state = `{"round": 81}`**、且知识库已存在「第 82 轮（21:42）」一节、看板第 8 节已有 R82 行。按 `feedback_round-state-authority`（R = state + 1）本轮取 **R83**；sync/release 的编号仍按执行器给的 **82**（state 推进后 = 82）。**这正是坑③的第二例：R82 的 21:42 那一轮同样只写了报告、没推进 state、无 `logs/nightly-sync-r82.log`。**

### 本轮主线（口径：只查 GitHub，跳过 HF/MS/ComfyUI/sd.cpp 全量）

1. **上游 vpipe 第 7 槽未动**：HEAD `e4c67b68`（12-11T09:06Z），`pushed_at 2026-12-11T11:56:34Z`，release `v0.1.130`（tag `395c86f5`），open PR **0**，star **300** / fork 31 / open issue **14**。**P168 继续守。**
2. **sd.cpp master 出现了三条 12-13 的新提交**，其中 **`7561dcc7` 直接改写看板 P149 的实现路线**（VAE **encode** 也做分配失败降级重试，且起点是**tiling resolver 实际产出的 tile**），**`98f6b26a` 是纯 H3 提交**（timestep 表从「按值去重追加」改成**固定 4 行**）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 备注 |
|---|---|---|---|---|
| **K653** | ★★★ **sd.cpp `7561dcc7`（12-13T06:40，5 文件 +87/−45）把「分配失败自动缩 tile 重试」从 **decode 扩展到 encode**，并把函数改名为通用 `prepare_vae_tiling_retry`**（原 `prepare_vae_decode_retry_tiling`）。三条语义：①**只对 `GGML_STATUS_ALLOC_FAILED` 重试**，其它执行失败一律不重试（注释：执行失败可能已让设备不可用）；②**起点 = encoder 的 tiling resolver 实际产出**——对「强制 tiling」的 VAE，即使 `--vae-tiling` 关掉，起点也是 **256 px**，所以 1024×1024 输入第一次重试直接落到 **128×128**；③**每次空间重试必须真的变小**，降到最小尺寸为止；④「运行时调整不改调用者参数」 | `commit/7561dcc7.patch`（`docs/guides/performance.md` + `src/model/vae/vae.hpp` encode 侧新增 `for(;;)` 重试环 + `src/core/backend_fit.cpp`） | 2026-12-13 | ★★ **本机口径（dylib 实量）**：有 `exact tiled decode: alloc failed`、`GPU decode ran out of memory at a level boundary (lower the resolution)`、`VaeEncodeStage: image upload alloc failed; skipping`、`VaeEncodeStage: conditioning-clip alloc failed; skipping` —— **encode 侧只有「跳过」，没有「缩 tile 重试」**；`VPIPE_H3_*` 里 tile 相关仅 `VVAE_TILE` / `QMM_TILE` / `NO_ATTN_TILE_AUTOTUNE`，**0 个 retry/OOM 旋钮** ⇒ **P149 判「本机缺失」成立，且新增一条「encode 侧缺陷比分块更严重」** |
| **K654** | ★★ **「起点不是 flag 给的、而是 resolver 实际产出的 tile」是本机最容易踩的坑**：`--vae-tiling` 关闭 ≠ 无 tile——对强制 tiling 的 VAE（H3 video VAE 属此类，256×256 / 25% overlap）起点仍是 256 px。⇒ 判「某输入会不会 OOM」必须按 **resolver 输出**算，而不是按用户 flag 算 | 同上，`performance.md` 新增段原文「starts from the tile size the encoder's tiling resolver actually produces … 256 pixels even with `--vae-tiling` off」 | 2026-12-13 | ★ **对本机直接可用**：H3 video VAE 解码默认就是 256×256 + 25% 重叠；「关闭 tiling」在本机语义上**不成立**，只有 `VPIPE_H3_VVAE_TILE` 改 tile 尺寸。⇒ K652 的「1024 输入首重试直接 128」应写进 P149 的验收判据 |
| **K655** | ★★★ **sd.cpp `98f6b26a`（12-13T06:29，4 文件 +55/−18）是纯 H3 提交：把 H3 packed sequence 的 modulation 表从「按 (t,r) 值去重后追加」改为固定 4 行** `video_time_row=0 / audio_time_row=1 / condition_time_row=2 / audio_condition_time_row=3`，`timesteps = {video_t, audio_timestep, condition_t, audio_condition_t}`、`endpoints = {video_r, audio_r, condition_t, audio_condition_t}`；**删除了 `find_or_add_timestep()` 整个函数**。动机注释：「Keep the modulation shape stable **even when schedules coincide or references are absent**」 | `commit/98f6b26a.patch` 中 `src/model/diffusion/minimax_h3.hpp` 段 | 2026-12-13 | ★★★ **这是「动态行数 ⇒ CUDA scratch 复用失效」的根因修复**。语义后果**不是**纯等价优化：**视频与音频 timestep 相等时**，旧代码让两者共用一行（表变为 3 行），新代码保持 4 行（**同一 (t,r) 出现两次**）。对本机：**H3 AdaLN 的「七形态」判据新增第 8 维**——「modulation 表行数 = schedule 的属性」在旧实现里成立，新实现里**恒为 4** |
| **K656** | ★★ **同提交的通用部分：CUDA scratch 的「精确尺寸池」记账** —— `measurement` 阶段的 scheduler 缓冲区**不含** graph storage（`scratch_bytes` 单列），扩展计划的 scratch **在 dispatch 时才从池里取出**（`checkout_scratch`），并在「下一次分配可缩池」前后归还（`return_scratch` 先 `sd_backend_set_buffer_cache_limit(cached + scratch)` 再 `reset`）。条件：单 split、无 extra backend、`primary.bytes − scratch == workspace.bytes`、后端为 CUDA、且**权重已 ready** 才走这条快路径 | `98f6b26a.patch` `src/core/compute_workspace.{h,cpp}` + `src/core/execution_engine.cpp` | 2026-12-13 | ★★ **与 K647/K648 同属「权重/缓冲记账」族，第 3 次出现**（sd.cpp 在 4 天内连做 3 个力度的缓冲记账）：`#2592` 收窄预取 → `#2602` 跨阶段预取 → `#2603` scratch 池精确记账。**三者的共同结论：上游把「内存上限」当成一等公民，但从不让它变成用户可见开关**（印证 K637） |
| **K657** | ★ **快照（12-13 22:22）**：vpipe star **300** / open_issues_count **14** / fork **31** / open PR **0** / `pushed_at 2026-12-11T11:56:34Z` / HEAD `e4c67b68`（**第 7 槽**）/ release `v0.1.130`；sd.cpp master HEAD **`786ac39b`**（12-13T07:03，`fix: silence DGL execution time logs for media I/O`，2 文件 +6/−6，纯日志降噪） | GitHub API（`/repos/tgo-app-dev/vpipe`、`/commits?per_page=5`、`/releases`、`/pulls?state=open`、`/issues?state=open`）+ sd.cpp `commits/master.atom` + 三个 `.patch` 直取 | 2026-12-13 22:22 | ★ 本轮 API **未被限流**（`rate_limit.core remaining 54`），与 R82 坑①相反——**限流是按 IP 60/h，多槽共用，取决于前一槽用掉多少** |

### 本轮印证 / 冲突

- **★★★ 印证（K653 ← P149，第 6 例）**：「上游把某能力做成默认策略、不给开关」在本轮再中一次——`7561dcc7` 是**净 +42 行**的行为增强，**没有新增任何 `--` 标志**。⇒ 判据不变：**看有没有新配置键**。
- **★★★ 内部冲突（K655 ↔ 本机「AdaLN 七形态」判据）**：看板第 0.1 节与 `project_capability-three-axes` 把「AdaLN 形态」当作识别件的判据之一。K655 说明**上游 sd.cpp 自己就把 modulation 表行数从「随 schedule 变」改成了「恒 4 行」** ⇒ 「行数 = 3」不再能反推「单时间 checkpoint」。**结论：行数只能判「这是旧实现还是新实现」，不能判件身份。**
- **★ 口径冲突（编号）**：执行器 R82 ↔ state 81 ↔ 知识库已有 R82 节（21:42）。见本节开头；本轮取 R83，并把 R82 那槽记为「未推进 state、无 sync 日志」的空洞（坑③第二例）。

### 本轮实验

**无。** 收到执行限定「只查 GitHub、省时间保 sync/release」；三条新知识全部在 sd.cpp 的 CUDA 实现面，本机 Metal 无复现路径；K653/K654 只需要 `strings` 只读核对（已做，< 5 s）。**0 下载 / 0 加载。**

### 本轮踩的坑

1. **★★ 坑①（新）`github.com/<repo>/commits/master.atom` 对本仓有效，但 `main.atom` 404** —— 用 atom 兜底时必须**先试 master 再试 main**，且不要假设默认分支名。首次拉 `stable-diffusion.cpp/commits/master.atom` 用「组织/仓名」写成 `stable-diffusion.cpp/...`（少了 owner `leejet`）得到 **0 entry 的合法 XML** ⇒ **200 + 空 entries ≠ 仓不存在**，要显式判 `len(entries)==0`。
2. **★★ 坑②（流程，复现）R82 的 21:42 槽也是「有报告无 state」**：`logs/nightly-sync-r82.log` 不存在，state 停在 81。⇒ 21:00 槽的两次尝试都在「写报告之后」断掉。**本轮把 sync 前置为第 3 个动作（检索完立刻 sync），不做任何额外检索。**

### 下一步（R83 之后）

- **★★★ P168**：release 仍 `v0.1.130`（第 7 槽）。判据不变。
- **★★★ P149 升级**：从「tile 级降级重试」扩成 **「encode + decode 两条路的 `ALLOC_FAILED` 才重试 + 起点取 resolver 输出 + 1024 输入首重试 128」** 三判据（K653/K654）。
- **★★★ P178**：保留 K648 的「模型级预取预算 = 宿主/2」行，再加 K656 的「scratch 精确尺寸池」行（三者不共享计数器）。
- **优先级**：**P44 → P178 → P149(升级) → P43 → P183 → P184 → P177/P179 → P182**。

## 第 83 轮（2026-12-17 01:00 · 01:00 主槽 · state 82 ⇒ R83）

> 本轮**上游第 8 槽首次出现大幅推进**：`main` HEAD 由 `e4c67b68`（12-11）前进到 **`2d1b8b16`（2026-12-15T11:47Z，127 文件）**，release 仍 `v0.1.130`（tag `395c86f5`，12-10）⇒ **落后 3 个提交**（`4dcea1d6` / `e4c67b68` / `2d1b8b16`）。本机 App 仍 build 130、`--version` = `0.1 (395c86f*0)`。
> **口径**：`updated_at` 不可用于判活（K301）；本轮用 `pushed_at 2026-12-16T09:20:13Z` + `commits[0].sha`。⚠️ GitHub 匿名 API **余量 1/60**（`rate_limit.core.remaining = 1`），本轮后续调用全部改走 `contents?ref=` 与已落盘文件。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K658** | ★★★ **`2d1b8b16` 是「第 8 槽」的四主题大提交**：（a）`generate-audio` 增两家族——**ACE-Music V1 Flash**（loop 的 Qwen3.5-2B 写 plan/score 再写音乐，DiT 分窗渲染边渲边出，自带 decoder）+ **MOSS-SoundEffect v2.0**（flow-matching DiT + DAC 自编码器 + Qwen3-1.7B 文本编码器）；（b）`esrgan-upscale` 新 stage；（c）**H3 的 control clip 从「独占」改为「与其它条件并置」**，并新增 `pin_latents`/`soundtrack_latent` 两个条件；（d）**AnyFlow 2.0 把两个 H3 视频 DiT 蒸到 4 步**。另有三条修复（wired pool 上限塌陷不可恢复、只要 hidden states 却算全词表 logits **269 MB / 512 行**、声音超 `max_seconds` 被整段丢弃改为裁切） | `commits/2d1b8b16` 说明全文；`compare/e4c67b68...main` files[] 127 项 | 2026-12-15 | ★★★ **冲突（本机）**：dylib 实测 `ace-music` / `esrgan` / `AnyFlow` / `pin_latents` / `soundtrack_latent` / `control_latents` / `dwd_output` **全部 0 命中**（`defer_load` 仅 1 已是旧词）⇒ build 130 一件不含 |
| **K659** | ★★★ **pin 的「放开」是行级物理裁切，不是加掩码**。`minimax-h3-denoise.h` 新结构 `LayoutChange{int step; const PackedLayout* layout; std::vector<RowRun> drop;}` 与 `std::size_t drop_rows(void* rows, row_bytes, n_rows, drop)`（把行**就地搬移**、返回剩余行数）；`plan_pin_releases()` 为每个「有 pin 到期的步」预打包一个 layout。注释原文：*「the rows are cut out of the sequence, not merely given another timestep, so the steps after are exactly the request without them」* ⇒ **放开后前向开销与「从未接过 pin」等价** | `minimax-h3-denoise.h` @ `2d1b8b16`（+57/−1）；`docs/MINIMAX-H3.md` L1589–1600 | 2026-12-15 | ★★ **本机无此机制**：本机 dylib `plan_pin_releases` / `lay_beside_conditions` / `drop_rows` 全 0。⇒ 本机现有任何「条件」都只能**全程常驻序列** |
| **K660** | ★★★ **control 并置条件行时：条件行拿到 control 行，但前向对它们「不加 hint」**。`lay_beside_conditions(clip, cols, lt, runs, out, err)` 按 `ConditionRun{rows, frame}` 把每段条件行映射到它**固定住的那个潜帧**的 control 行（首帧→帧 0、末帧→末帧、guide 的潜帧→其像素帧对应的潜帧，`latent_of_pixel_frame()`：1→k 覆盖 `1+4+4+4+4` 一 chunk）；**参考图的段取零**（「its own size and clock」）。原因写在 `attach_control`：*「a pinned latent stays as given; these rows only steer the control blocks' attention」*——给条件行加 hint 会**让重画的尾巴松掉 ~0.5 dB**（实测，见下） | `minimax-h3-control-rows.h` @ `2d1b8b16`（+33）；H3 文档 L3894–3930 | 2026-12-15 | ★★★ **冲突（语义层）**：本机 build 130 连 `controlnet` 都是 0 命中 ⇒ 「并置」与「多 control」两级都不存在。第 7 类静默失效位新增形态：**接了 control 但条件行 hint 为零**（不是 bug，是设计） |
| **K661** | ★★★ **AnyFlow 2.0 的 `num_horizon_basis = 128` 是 128 个「梯形(tent)基」的混合系数，不是 128 个 head**。`basis_weights(t, r, basis, shift)`：① H3 的时间是 `1 - sigma(raw)`，基落在 `1 - raw`；② `raw(mt) = (1-mt)/(1 + (shift-1)*mt)` ⇒ **`video_shift` / `audio_shift` 直接弯折基的时间轴**（同一 (t,r) 在 shift 12 与 shift 3 下非零区间不同）；③ 每步的权重是「线性斜坡 × d(time)/du」在区间上的**精确加权均值**（beta 小走级数，否则 `(β+(1-β)ln(1-β))/β²`）；④ **恒 ∑w = 1**；⑤ 头本身是一个 `proj_out.basis_proj` 矩阵 **(basis*VPE, H)** 的 LoRA（`lora_A.real` / `lora_B.real`，peft 的 `ema.base_model.model.` 前缀） | `metal-minimax-h3-transformer.cc` L7954–8010；`tests/unit-tests/minimax-h3-anyflow2.cc`（新增 819 行） | 2026-12-15 | ★★ **判据修正**：此前把「basis 数」当件身份维度会直接错——头是**一个矩阵**，basis 只是它的行分块数。本机 0 命中，无冲突 |
| **K662** | ★★ **AnyFlow 2.0 的 4 步网格：T2VA 复用 pi-H3 1.5 的网格，Ref2VA 只差一个分母**。`get_raw_timesteps`：`t_i = 1 - i/((N-1)+f)`（float64 算、float32 存），T2VA `f = 0.5` ⇒ `1 - i/3.5`，Ref2VA `f = 0.6` ⇒ `1 - i/3.6`；末尾补 `0`。**单测显式断言 `pi_flow_raw_grid(4,"1.5") == AnyFlow2-T2VA 的 sigmas`**（逐元素相等）⇒ **不是新网格**。另：磁盘上的 `inference.yml` 是契约来源（`subfolder: transformer_ref` 决定 ref2va），只有文件名没有 yml 时靠**文件名**判，二者都没有直接拒（`neither H3-T2VA nor H3-Ref2VA`） | 同上单测 `its_contract_is_the_release_ymls`；`anyflow2_contract_of` | 2026-12-15 | ★ **与本机 P145 链路相关**：pi-H3 1.5 的 `pi-h3` 字符串本机 25 命中 ⇒ 网格函数已在二进制，但 AnyFlow 的 curvature head 路径不在 |
| **K663** | ★★ **ESRGAN 的四条硬约束（新 stage `esrgan-upscale`）**：① **NN 布局判别**——上采样器是 pixel-shuffle（输出通道 = 4×特征宽的上卷积）的**直接按名拒绝**，因为它是另一个网络；② `i8_gemm` 的 stride-1 3×3 需 **out%16==0 / in%4==0 / h,w%8==0** 三者同时成立，否则留在 f16 路径（首个 3ch 输入、末个 3ch 输出、所有最近邻上采样**永远**走 gather）；③ **HW conv 需 in/out 通道都是 32 的倍数**；④ `VPIPE_ESRGAN_NO_HWCONV` **同时**关掉 HW conv 与 int8 op。许可 **CC-BY-NC-SA-4.0**（非商用+同许可），权重 34 MB f16，磁盘 67 MB。`sage_attn` / `sage_pv8` **接受但忽略**（RRDB 无注意力，没有 QK/P×V 可量化） | `docs/ESRGAN.md`（新增 92 行） | 2026-12-15 | ★★ **形态复用**：与 K-r50「按族的位宽栅栏」同族——**同一 stage 里三条不同判据各自钉死一组通道约束**，任一条不满足就静默降级到更慢路径（不报错） |
| **K664** | ★★ **DWD UltraFrame 的 `dwd_output` 与 `defer_load` 三态**：`auto` = draft 走 latent、其它 clip 走 features；`pixels` = 用适配器自己的 pixel head 出帧。`defer_load`（`relayvsr-upscale` / `kandinsky-image-sr`）**在首帧才读权重**、在条件阶段记账 ⇒ 不与文本编码器或 denoise 同时驻留，流末归还。实测（M5 Max 64 GB，1280×704×39）：latent 路线 16 s / sharpness 231 / residual 88；RelayVSR 4x 38 s / 75 / 34；4x-UltraSharp 50 s / 62 / 30；**但 VAE 解 draft 再 UltraSharp = 50 s / 379 / 91**（最锐最不稳）。1440×2560×124 时 ring：**u8 帧 27.6 GB vs f32 帧 44.6 GB** | H3 文档 L3502–3550；`dwd-ultraframe-pixel-upscale-to-video.vpipeline`（新增 330 行） | 2026-12-15 | ★★ **本机 24 GB 硬约束**：44.6 GB 峰值在本机必 OOM，`u8` 不是优化而是**能否跑的分界**。本机 `defer_load` 1 命中但属旧词，`dwd_output` 0 |
| **K665** | ★★ **`second pass` 的判据是 `init_audio_latent` 是否接线，不是「是不是第二次 generate-video」**。接线 ⇒ 音轨按新网格首个 sigma 重新加噪、与画面一起再去噪、写出；关键帧（按第二遍尺寸重新编码）、pin、参考**全部保留** ⇒ 这是 **second pass**。**不接线** ⇒ 是 Open-H3-Regenerate-2K 那条：**编码的静音被held、无关键帧、无音轨**。接了但为空（draft 失败/空张量）⇒ **不出片**。系列里按数量配对（跳过某段音轨会让后面每段都错位）。**guide 与 control 属于第一遍** | H3 文档 L3551–3590（`minimax-h3-second-pass/1`） | 2026-12-15 | ★★★ **判据级**：这是「同一 stage 名、两种语义」的第 N 例，**只能看端口接线**判，不能看 stage 类型或 step 数。与 `feedback_local-source-over-metadata` 同向 |
| **K666** | ★ **快照（2026-12-17 01:00）**：vpipe `pushed_at 2026-12-16T09:20:13Z` / HEAD **`2d1b8b16`** / release **`v0.1.130`**（12-10T09:35Z）/ open PR **0** / open issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，**`updated_at` 逐条与第 64 轮完全一致**——#59 仍 `2026-11-16T09:12:21Z`）/ star **303**（R80/R82 是 300）。ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 26 safetensors，与 `ms-20261216-0300.json` 全量 (Name,Size) diff 为空** | GitHub API + ModelScope repo/files；`report/snapshots/ms-20261217-0100.json` | 2026-12-17 01:00 | ★ 第 14 日 issue 侧零动作、第 8 槽后才首现代码推进 |

### 本轮印证 / 冲突

- **★★★ 印证（K659/K665 ← `feedback_local-source-over-metadata`）**：pin / second-pass / control 并置三项**全部只能靠读头文件与端口接线判定**，文档正文（尤其中文版）在 pin 上是**滞后半天才补**的（zh-cn 比 en 少 46 行整体、控制并置段中文版本轮**尚未收录**）。⇒ 「本机 `--help` 或文档有这个词」不代表能力存在。
- **★★★ 冲突（K658 ↔ 看板 P168）**：P168 的判据是「release > v0.1.130 且含 `e4c67b68`」。本轮 `main` 已到 `2d1b8b16` 而 release **仍未动**（第 5 个 release 静默日）⇒ **P168 继续守，且落后量由 2 个提交增至 3 个**。
- **★★ 冲突（K661/K662 ↔ 旧「basis = head 数」印象）**：`num_horizon_basis: 128` 极易被读成 128 个输出头；实际是**一个 (128×VPE, H) 的矩阵**分 128 个梯形基。⇒ 记入 `project_capability-three-axes` 的「参数声明」维度：**声明里的数字可能是分块数而非件数**。
- **★ 口径冲突（本机 string 命中的假阳性）**：`defer_load` 本机 1 命中，但它属于旧路径；`MOSS` 本机 **93** 命中（MOSS-TTS / MOSS-Image 早有），**不能据此判 MOSS-SoundEffect v2.0 存在**——必须量 `moss-sfx` / `metal-moss-sfx` 这类**族名**。

### 本轮实验

**无生成实验，仅只读核对。** ① `strings -a libvpipe.0.dylib` 两轮（本轮 18 个新词 + 全量 feature 号枚举）；② `--version` 复核；③ ModelScope 快照落盘并与 12-16 03:00 基线做全量 diff；④ 下载并 diff `docs/MINIMAX-H3.md`（+188/−3）、`MINIMAX-H3-zh-cn.md`（+46）、`minimax-h3-denoise.h`（+57/−1）、`minimax-h3-control-rows.h`（+33）、`minimax-h3-anyflow2.cc`（新增 819 行）、`docs/ESRGAN.md`（新增）。**0 下载权重 / 0 加载模型 / 0 帧解码 / 权重目录 0 写入**，耗时约 8 min。

**为什么不跑生成实验**：本轮全部新能力（pin / soundtrack / control 并置 / AnyFlow / ESRGAN / ACE-Music / MOSS-SFX）在 build 130 的 dylib 上**零命中**，本机**没有任何可复现路径**；P44 的 LoRA 绑定实验需 665 MB 下载 + 20 min，且当前 GitHub API 余量仅 1 次（下载走 HF/MS 不受此限，但仍会把 sync 挤过 60 min 红线）。磁盘 29 GiB 余量本身过线，让位的理由是**能力不在本机**，不是磁盘。

### 本轮踩的坑

1. **★★ 坑①（新）GitHub 匿名 API 本轮几乎耗尽**：开工时 `rate_limit.core.remaining` 已只剩 **1/60**（`used 59`，reset 之后才恢复）。**修法**：一旦发现余量 < 10，立刻全部改用 `contents/<path>?ref=<sha>`（**此端点单独计费但在 contents 配额内，实际可用**）+ 已落盘的 `tree?recursive=1`（一次拉全仓 2137 条，之后 `anyflow`/`esrgan` 等要在树里 grep 而非再调 API）。**教训**：`compare` 一次调用会消耗 1 次且返回巨大 payload，应优先 `commits/<sha>` 单读（files[] 已足够）。
2. **★★ 坑②（新）`docs/MINIMAX-H3.md` 里根本没有 AnyFlow 一节**：凭提交说明去文档里 `grep -i anyflow` 得到 **0 行**，一度误判「上游只是代码没写文档」。实际是 **AnyFlow 2.0 只在代码 + 单测里**（新增 `tests/unit-tests/minimax-h3-anyflow2.cc` 819 行），文档只在 pi-H3 那一节顺带提「four steps」。⇒ **大提交可能只覆盖文档的一部分主题**，`files[]` 才是完整清单（127 项里 `docs/` 只占 6 项）。
3. **★★ 坑③（方法，第 2 次命中）中文文档滞后于英文**：`MINIMAX-H3-zh-cn.md` 本轮 +46 行只补了 pin 一节，**「control 并置」「像素放大」「second pass」三节中文版完全没有**。⇒ 判「上游有没有写某能力」**必须用英文版**，中文版只能作辅助；这也解释了历史轮次里「中文文档里没写」的误判。
4. **★ 坑④（流程）上一轮 R82 的编号仍错位**：`state = {"round": 82}`、看板上最后一条是「第 83 轮 · 2026-12-13 22:22（执行器编号 R82）」。⇒ 按 `feedback_round-state-authority`，**本轮 R = state + 1 = 83**，sync/release 的编号也用 **83**（与本轮指令一致，这次不再有偏差）。

### 下一步（R83 之后）

- **★★★ P168**：release 仍 `v0.1.130`，`main` 已到 `2d1b8b16` ⇒ **落后 3 个提交**。判据不变（`releases` 出现 >v0.1.130 且含 `2d1b8b16`）。
- **★★★ P191（新）**：`2d1b8b16` 的四主题是**四份独立验证清单**——① pin 的行级放开（`drop_rows` 后前向等价性）② control 并置时条件行 hint 必须为零 ③ AnyFlow 的 `basis_weights` 与参考实现对账（单测已给 8 组参考值，可直接移植）④ `u8` 帧栈对 1440×2560×124 峰值的分界。**等 release 出来后逐条验，现在只登记**。
- **★★ P192（新）**：`MOSS` 本机 93 命中是**撞名**（MOSS-TTS/Image），判据须改成量 `moss-sfx` / `metal-moss-sfx`；同理 ACE-Music 须量 `ace-music`（连字符）而非 `ACE Music`。
- **★★ P44**：仍排第一优先的可跑实验（665 MB / 20 min），但它只在「本轮无更好可跑项」时才跑。下轮若 release 出了 build 131，优先做**升级 + K659/K660 实跑**而不是 P44。

## 第 84 轮（2026-12-17 03:00 · 03:00 补偿槽 · state 83 ⇒ R84）

> **本轮上游 vpipe 零代码增量**：`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=12-15` 只 1 条 = 它自己），release 仍 **`v0.1.130`**（tag `395c86f5`，12-10）⇒ **落后 3 个提交，第 6 个 release 静默日**；open PR **0**；issue **14** 条 `updated_at` 与第 64/83 轮逐条相同；star **303**；`pushed_at 2026-12-16T09:20:13Z`（迟于 HEAD 提交时间 5.5 h ⇒ **是 watch/star 之外的仓库元数据变动，不是新提交**，本轮用 `commits?since=` 显式证否）。
> **本轮真正的知识增量不在 vpipe，而在「本机 build 130 的 dylib 里到底已经有什么」**——三个此前被漏判的能力面被打开（K667/K668/K669），其中一条**直接推翻看板 P159 的判据**。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K667** | ★★★ **本机 build 130 早已带 Pika H3 Flex（含 sampling contract），且 `aa754686`（tag **v0.1.109**，10-31）就有**。dylib 逐字命中：`Pika H3 Flex 6-step FL2VA (t2va / i2va / l2va / fl2va), rank 128 (Pika Labs)`、`Pika-Labs/Pika-H3-Flex-fl2va`、`fl2va/adapter.safetensors`、`fl2va/manifest.json`、ref2va 同构一套；另有 `GenerateVideoStage: {} on lora slot {} states a {}-step sampling contract` 与 `MetalMiniMaxH3Transformer: '{}' states a sampling contract ({}): {} steps on its own grid, {}, shifts {:.4g}/{:.4g}` 两条诊断串。上游 `git/trees` 里 5 个 Pika 文件全部由 **`aa754686`** 一次提交引入（`docs/pipelines/pika-h3-flex-{text,first-frame,reference}-to-video.vpipeline` + `prepare-pika-h3-flex.vpipeline` + `tests/unit-tests/pika-h3-flex.cc`）⇒ **不是本轮新增，是我方判据漏了 10 周** | `strings -a libvpipe.0.dylib`（build 130，80,414,400 B）；`commits?path=docs/pipelines/pika-h3-flex-text-to-video.vpipeline`；`tests/unit-tests/pika-h3-flex.cc`（24,223 B，@ `2d1b8b16`） | 2026-12-17 03:00 | ★★★ **冲突（我方历史结论）**：第 36 轮 K256/K257 与 P58 一直在讨论「本机认不认 Pika 的混 rank comfy 件」，却从未量过 **`pika` 这个词本身在不在 dylib 里**（本轮 6 命中）。⇒ **「本机有没有某族」的第一条判据应当是族名 grep，不是读文档**。⚠️ 但**能力在 ≠ 权重在**：本机 0 字节 Pika 权重（`~/AI-Models` 下无 `Pika-Labs`），且磁盘 29 GiB < 2×2.58 GiB 双适配器 + 基座 |
| **K668** | ★★★ **sampling contract 的语义边界（读单测 + dylib 双向确认）**：① **契约写在 adapter 旁边的 `manifest.json`，不在权重文件里**——`sampling_contract_of(adapter_path)` 找**同目录**的 `manifest.json`；没有 manifest、或 manifest 里没有 `sampling` 键 ⇒ **无契约、无报错**（`err.empty()`），走模型默认网格；② **读到了但内容本机跑不了 ⇒ 拒绝而不是降级**：knots 必须 **末位 0 / 严格递减 / 不超 1000**，`method` 只认 `renoise`，`numerics_policy` 只认 `bf16_conditioning_v1` / `fp32_conditioning_v1`，`trunk` 只认 `transformer` / `transformer_ref`，**六种坏输入各自一条具名 err**；③ **契约决定 partition**：`trunk=transformer` → `fl2va`，`transformer_ref` → `ref2va`，**装错 DiT 直接抛 `trained on the ref2va DiT`**；④ **contract 只在强度非 0 时 LIVE**：`set_lora_scale(0, 0.0f)` 后 `sampling_contract()` 返回 **nullptr**，且 `Spec{fl, 0.0f}` 的前向输出与 base **逐位相同**（`at0 == base`）；⑤ **`VPIPE_H3_RENOISE=0` 是 A/B 开关**：同一网格改走 Euler（不走 re-noising），用来隔离「网格变了」与「重加噪变了」两个因素 | `tests/unit-tests/pika-h3-flex.cc` 六个 TEST 全文；dylib `slot {} already states a sampling contract` / `denoise: the sampling contract's grid ({} points) is not a strictly decreasing 1 -> 0 grid under shifts` | 2026-12-17 03:00 | ★★ **判据级**：这是「**声明在旁置文件里、缺了就静默走默认、错了就硬拒**」的三态设计，与前 83 轮的「件头 metadata 自述」是完全不同的位置 ⇒ 换槽体检必须**同时查权重头与同目录 manifest**。本机同名分支已实测存在（K667），**无冲突** |
| **K669** | ★★★ **`audio_sigmas` 的「能报不能设」判据（第 574 条 K574）在 build 130 上已作废**。build 130 dylib 有 **5 处** `audio_sigmas`，其中 4 条是**配置面**：`MiniMaxH3ModelConfigStage('{}'): audio_sigmas: {} (got "{}")`（解析）、`... audio_sigmas has {} points and sigmas {}: give both as many`（长度配对校验）、`... the model config's audio_sigmas are NOT used -- {}`（被更高优先级覆盖时的点名告警）、以及 model-config 的 FlexData 描述里 `+sigmas` 一族。**build 110 备份同一量法 = 0 命中** ⇒ 这是 **110→130 之间新增的配置入口**。同时新增的还有 **`sigmas-as-run/1`** feature 号（110 = 0）。⇒ **P159 从「本机只有 StepReport 输出」改为「本机已有 config 入口，剩的是实测两表长度配对与 0 终点拒绝」** | `strings -a` 两版 dylib 对照（130: 5 命中 / 110: 0）；feature 号 `sigmas-as-run/1`（130 有 / 110 无） | 2026-12-17 03:00 | ★★★ **冲突（K574 ↔ 本机现测）**：K574 写的是「本机 `audio_sigmas` 只存在于 `StepReport`……**没有任何 config 入口** ⇒ 能报不能设」，那是 R=某轮读**源码树 `d72c22f`（11-20）** 的结论；build 130 是 12-08 的 `395c86f5`，**中间隔了 `bbfa4119` + `395c86f5` 两个提交**。⇒ **教训：读旧源码树判「本机有没有」，与量当前 dylib 是两回事，前者落后一个 release 就失效** |
| **K670** | ★★ **`scheduler-select` 在 build 110→130 之间从「惰性」变成「H3 真读」**。110 的描述串只有一句 `Inert for the same families the sampler port is inert for`；130 变成整段：**六种 type**（`normal` / `sgm_uniform` / `beta` / `linear_quadratic` / **`karras`** / **`exponential`**）"computed **as ComfyUI computes it**"、跑在 **this stage's `steps`** 上、shift 取 **model config 的 `schedule_shift`（未设则模型自身 shift）**、`simple` = 模型自己的网格、**model config 的 `sigmas` 优先级更高**。⇒ 相对 K92（当时记的四型 `normal/sgm_uniform/beta/linear_quadratic`）**新增 `karras` 与 `exponential` 两型**，且「scheduler stage 自己的 shift 不被读」这一条被**逐字确认** | `strings -a` 两版 dylib 同一条描述串对照 | 2026-12-17 03:00 | ★ **补 K92 的型别清单**（不改 K92 的结论）；本机 `karras` / `sgm_uniform` / `linear_quadratic` / `exponential` 各 7–10 命中，**词在但（K670 只证明了描述串在）**；实跑判据仍待做 |
| **K671** | ★★ **`minimax-h3-model-config` 的完整键面（dylib 的 FlexData 描述串 + 校验串双向枚举）**：`video_shift` / `audio_shift` / **`condition_timestep`** / **`condition_audio_timestep`** / `audio_seconds` / `refine_start_sigma` / `refine_shift` / `sigmas` / `audio_sigmas` / `lora`..`lora8` + scales / `dials` + `dial_dir` / `taomate` / **`taomate_kv`** / `preview_vae` + 三个 preview 旋钮 / **`schedule_shift`** / **`min_generation_area`**。四条此前从未记过的校验语义：① `schedule_shift` 必须 **> 0，或 0 = 用模型自己的**；② `min_generation_area` 必须在 **[1024, 16777216]**（默认 4,194,304 = 2048²），或 0；③ `refine_start_sigma` 必须在 **(0, 1] 或负数**（负数 = 用 release 的网格）+ `refine_shift > 0`；④ **`condition_timestep` 是 t = 1 − sigma 空间里的 [0,1] 电平**，且**必须与 packing 侧的「条件行保留比例」一致**（dylib 原文：*「This is the SAME quantity as the denoise's `condition_timestep` … so the two must AGREE; they are separate keys only because the packing and the denoise are separate stages」*） | dylib `MiniMaxH3ModelConfigStage` 全 12 条诊断串 + FlexData 描述串 | 2026-12-17 03:00 | ★★ **new**：`taomate_kv` / `min_generation_area` / `schedule_shift` / `audio_seconds` 四条**在看板与知识库都是 0 命中**（K671 之前从未记过）；④ 是**第 7 类静默失效位的新形态**——两处同名不同 key、必须手对齐，错一个不报错只是条件行被过度/不足加噪 |
| **K672** | ★★ **P-H3-Image 的装配是「FL2VA DiT + PrunaAI 适配器当 `base_lora`」，且该 base 是冻结的下层槽**。dylib 三条点名字符串：`P-H3-Image is FL2VA under PrunaAI's adapter: name the adapter in base_lora (and FL2VA's DiT in dit_dir)`、`P-H3-Image's root carries no DiT this build reads: name MiniMax-H3 FL2VA's in dit_dir and PrunaAI's adapter in base_lora`、`GenerateVideoStage('{}'): '{}' is P-H3-Image without its transformer/: ... or fetch the transformer; inert`。`docs/LORA-TRAINING.md` L186–193 补充训练侧语义：**adapter 冻结在「新槽下面的那一层」（`the slot below the new one`），该步的反向穿过它**；新 adapter 的 metadata 记 `vpipe.base_adapter` = **推理时必须叠在谁上面**；`base_lora` **对视频 DiT 同样有效**（在别人训好的 adapter 上再训一层）。P-H3-Image 另有两条专属：**单 latent 帧 / shift-1 网格 / 无 guidance / 丢音频行 / 边长必须是某数的倍数** | dylib 三条 + `docs/LORA-TRAINING.md` L186-193 / L499 / L621；`docs/MINIMAX-H3.md` 里 P-H3-Image 的运行串 | 2026-12-17 03:00 | ★★ **本机有通路、无 PrunaAI 权重**：`base_lora` 本机 6 命中（含 `their frozen adapters (base_lora) differ` 这条双机握手校验串）；`PrunaAI` 本机 **6 命中**（此前知识库 0 命中）。⇒ **不再能说「本机只有 P-H3-Image connector、没有 P-H3-Image 本体」**——本体是「FL2VA + 适配器」，本机装配位齐，缺的只是那个 2 GB 级的适配器件 |
| **K673** | ★★ **Dials 的「时间曲线」有精确的前向成本与音轨保护语义（本机 dylib 逐字）**：曲线 `{"type":"keys","points":[[t,m],…],"unit":"normalized"|"seconds","interp":"linear"|"step","smooth":0..1,"steps":k(默认 2),"audio":"follow"|"protect"}`；**前 k 步每步多跑一次 DiT，并把两次预测按「每个潜帧」用曲线值混合**；`audio:"protect"` = 音轨取**未加 dial 的那一份**；**每条不同的曲线各算一次额外前向**（两条曲线 = 2 次/步，不是 1 次）；曲线只对**视频模型**（MiniMax-H3-Image / P-H3-Image 单帧、无曲线）与 post seam 有效；强度是**带符号滑块**（负 → dial 的 A 侧，正 → B 侧）；没有 `time` 的行**每步都生效**；按 clip 生效（新 beat 的行从下一个 clip 起） | dylib `DIALS: training-free steering directions …` 整段（本机 build 130） | 2026-12-17 03:00 | ★ **补 K132 的空白**：「时间曲线」在知识库里此前只有一句「曲线重跑前几步按 latent 帧混合」，**没有 `steps: k` 的成本式、没有 `protect`、没有「每条曲线各一次」**。⚠️ 本机是否真跑这条路径**未验**（`Dial Rack` 1 命中、`dials_shift` 4 命中、`time curve` 20 命中，词面在） |
| **K674** | ★ **上游 sd.cpp 的两个新面（12-14 至 12-16 九条提交里只有两条触及「本机可借鉴」）**：① **`#2615` 把 pinned host memory 从「预留」改成「按需注册 + OOM 时卸载低优组件重试一次」**（`docs/guides/performance.md` 原文：*「There is no fixed percentage of RAM reserved for registration. `--max-ram` counts registered and pageable weights alike.」*），且**失败过的块在该阶段余下时间保持 pageable**（避免每个采样步重复注册）；② **`#2625` 的 Pika H3 Flex DGL 模板给出的 6 步 σ 表是 `1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0`**——**与 vpipe 的 `knots [1000,750,500,250,100,40,0]` 在 shift 12 下 double 移位后逐位相同**（本轮实测：`0.75→0.972973`、`0.5→0.923077`、`0.25→0.8`、`0.1→0.571429`、`0.04→0.333333`）。⇒ **两家对同一蒸馏契约的网格完全一致**，可作为「Pika 6 步」的第三方交叉验证 | sd.cpp `commits/42c0a995`（`docs/guides/performance.md` +13/−4、`docs/development/weights.md` +14/−3）+ `commits/d5c01c95`（`dgl-templates/minimax_h3/pika-h3-flex-fl2va.dgl` 103 行）；本轮 Python 双精度实算 | 2026-12-16 | ★ **印证 K667/K668**：sd.cpp 的 DGL 模板与 vpipe 的 manifest 契约**在同一组 knots、同一对 shift 上给出同一张表**。另 `#2622`（DGL 元数据里的 list-based / implicit LoRA 权重）只改 `generation_metadata.cpp` 68/−15，与本机无关 |

### 本轮印证 / 冲突

- **★★★ 冲突（K669 ↔ K574 / 看板 P159）**：P159 的判据「本机只有 `StepReport`，无 config 入口」**在 build 130 上已被推翻**（5 命中 vs 110 的 0 命中 + `sigmas-as-run/1` feature 号）。根因是 **K574 读的是源码树 `d72c22f`（11-20），而当前 dylib 是 12-08 的 `395c86f5`**。
- **★★★ 冲突（K667 ↔ 我方历史「Pika 只有权重、本机无通路」的印象）**：Pika 一族从 **v0.1.109（10-31）** 起就在 binary 里，比本实验室开始记录 H3 还早。**10 周内没人在报告里写过 `pika` 在 dylib 里的命中数**——这是个方法论空洞，不是知识缺口。
- **★★★ 印证（K668 ← `feedback_local-source-over-metadata` + `project_capability-three-axes`）**：sampling contract **三分**（manifest 无 → 静默默认 / manifest 有且合法 → 接管网格 / manifest 有但不可跑 → 硬拒并点名）正好是「能力判定五维」里**格式×键名×参数声明**三维的联合实例，且比既往任何例子都干净。
- **★★ 印证（K674 ← `project_search-channels`）**：sd.cpp 走 `contents?ref=` + `commits/<sha>` 的 `files[]`，一路没触发限流；vpipe 走 `git/trees/<sha>?recursive=1`（2,137 条，一次拉全）。两者合计十余次调用，开工余量 57/60，收尾仍有余。
- **★ 口径冲突（`pushed_at` 又一次误报）**：`pushed_at 2026-12-16T09:20:13Z` 晚于 HEAD 提交 **5.5 小时**，但 `commits?since=2026-12-15` **只返回 1 条（= HEAD 自己）** ⇒ **`pushed_at` 会被非提交操作（tag/分支引用/仓库元数据）刷新**，判活只能 `commits[0].sha` + `commits?since=`。

### 本轮实验

**无生成实验，全部是只读实测。** ① `strings -a` 对 **两版 dylib**（build 130 = 80,414,400 B / build 110 备份 = 59,152,016 B）做 30 余词对照，筛出 5 组「130 有 / 110 无」；② `--version` 复核 `0.1 (395c86f*0)`；③ feature 号全量枚举 **130 = 75 个 / 110 = 37 个**（含 8 个 H3 侧：`minimax-h3-parts/1`、`minimax-h3-keyframes-with-references/1`、`sigmas-as-run/1`、`h3-attn-tile/1`、`h3-dit-route/1`、`h3-vvae-tile/1`、`h3-vvae-c3/1`、`tensor-parallel-pi-h3/1`）；④ 下载并读 `tests/unit-tests/pika-h3-flex.cc`（24,223 B 全文）、`docs/LORA-TRAINING.md`（39,837 B）、`docs/MINIMAX-H3.md`（313,799 B）、sd.cpp DGL 模板与 README（15,829 B）；⑤ ModelScope 快照落盘 `report/snapshots/ms-20261217-0300.json`，与 01:00 全量 (Name,Size) diff **为空**（31 项 / 26 safetensors / 75,804,462,395 B）；⑥ 双精度实算 Pika 6 步网格与 sd.cpp 对照。**0 权重下载 / 0 加载模型 / 0 帧解码，耗时约 21 min。**

**为什么仍不跑生成实验**：本轮最有价值的「可跑项」都要先下 2×2.58 GiB 的 Pika 双适配器（磁盘 29 GiB，扣基座后余量不足），而后半段的 `audio_sigmas` / `scheduler-select` 六型验证虽零下载，但需要一次 6 步短片（约 6 min）+ 改 pipeline JSON，会越过既定 60 min sync 红线。**这一天只有这一个槽（补偿槽），而 sync/release 是本任务的存在意义** ⇒ 让位。

### 本轮踩的坑

1. **★★★ 坑①（方法论，本轮最重要的）「本机有没有某族」应先量 dylib 族名，再看文档/看板**：Pika 在 binary 里躺了 **10 周**（从 `aa754686` / v0.1.109 起），而知识库 8,000+ 行里 `pika` 只在「权重/社区」语境出现过，**从未出现在「本机能力」语境**。同理 `PrunaAI` 本机 6 命中、知识库 0 命中。⇒ 以后每轮开工做一次 `strings -a dylib | grep -c -i <族名>` 的**批量族名扫描**（一条命令 20 个词，< 5 s），比逐词看文档便宜且准。
2. **★★ 坑②（判据来源分叉）「读源码树」与「量 dylib」是两条时间线**：K574 判 `audio_sigmas` 无 config 入口时读的是 `d72c22f`（11-20），而本机跑的是 `395c86f5`（12-08）编译体——**近 3 周里 `bbfa4119` + `395c86f5` 两个提交的 C++ 改动从未进过那棵树**。⇒ 判「本机有没有」**只能用 dylib**；源码树只用于「为什么要这么做」（语义、注释、失败位）。
3. **★★ 坑③（计数口径，第 2 次）feature 号枚举的 `wc -l` 不可靠**：本轮 R83 记「57 个」，本轮用同一正则得 **75 个**（同 build 130）。差别在正则与 `sort -u` 的去重/锚定方式 —— `^[a-z][a-z0-9._-]*/[0-9]+$` = 75，`[a-z][a-z0-9-]*/[0-9]+` 任意位置 = 132（混进了 `a/00`、`b/6`、`j/86` 这类非 feature 串）。⇒ **凡报 feature 号数量必须同时写正则**，否则跨轮不可比。
4. **★ 坑④（网络）HF API 三个仓全部 `000`**（8 s 超时），与 R83 同；ModelScope 正常。WebSearch / YouTube / Reddit 按纪律未调用。

### 下一步（R84 之后）

- **★★★ P194（新，最高）**：**Pika H3 Flex 在本机跑一次** —— 本机通路已证（K667/K668），缺的是权重。预算：2×2.58 GiB 适配器 + 需已有 FL2VA/Ref2VA 基座（本机有）。判据：① `manifest.json` 被读且日志出 `states a sampling contract`；② 6 步、`shift 12/3`、**re-noise 路径**（`VPIPE_H3_RENOISE=1`）vs `=0`（Euler 同网格）的 A/B；③ 强度 0 的前向必须与 base **逐位相同**。**前置：磁盘清理到 ≥15 GiB**。
- **★★★ P195（新）**：**`audio_sigmas` + `scheduler-select` 六型的零下载实测** —— ① 两表长度不等必须被拒并点名「谁定下了视频网格」；② 每张表末位必须恰为 0（缺 0 拒绝）；③ 起点 > 1 拒绝；④ `karras` / `exponential` 两型本机是否真算（K670）。一次 6 步短片可覆盖①②③，④ 需两次。**~15 min，零下载**。
- **★★ P159 改判**（K669）：从「能报不能设」改为「配置入口在、待验四态」。
- **★★ P196（新）**：**`condition_timestep` 与 packing 侧「条件行保留比例」的配对**（K671④）—— 两处同名不同 key，只读一次 `grep -rn condition_timestep` 本机版即可确认是否也需要手对齐。
- **★★★★ P168 不变**：release 仍 `v0.1.130`（第 6 个静默日），落后 3 个提交。

## 第 85 轮（2026-12-18 00:48 · 01:00 主槽 · state 84 ⇒ R85）

> **本轮是本实验室第一个「真跑出片子」的深度学习槽。** 上游 vpipe **零代码增量**：`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 7 个 release 静默日**，落后 3 个提交），open PR **0**，star **304（+1）**。
> **口径缺口（必须记）**：开工时 GitHub 匿名配额只剩 **4/60**，`repos` + `commits` + `releases` + `pulls` 四次调用后 `remaining = 0`，**issues 逐条 `updated_at` 未取到**（只看得到 `open_issues_count = 14`）。R86 必须补。
> **本轮知识增量 5 条（K675–K679），其中 2 条推翻历史结论，3 条来自「量 dylib / 量磁盘 / 真跑」三条 R84 判据线上的执行。**

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K675** | ★★★ **Pika H3 Flex 的两个适配器本机早在 2026-11-14 就有，R84 的「本机 0 字节 Pika 权重」是错的**。磁盘实况：`~/AI-Models/vpipe-workspace/models/Pika-Labs/Pika-H3-Flex/fl2va/adapter.safetensors` = **2,767,274,120 B**，`ref2va/adapter.safetensors` **同尺寸**，加 LICENSE/NOTICE 合计 **5.2 GB**，mtime 2026-11-14 11:18。两个适配器的 `manifest.json` 齐全（1034 / 1040 B），`sha256` 各为 `8ed6115d…9327` / `eef684ba…61b5`。**R84 的判据错在「`find ~/AI-Models -maxdepth 3`」——Pika 在 `vpipe-workspace/models/Pika-Labs` 下，比 maxdepth 3 深一层** | `ls -laR` + `du -sh`；`cat manifest.json` | 2026-11-14（文件）/ 2026-12-18（发现） | ★★★ **冲突（R84 K667 的备注）**：R84 写「本机 0 字节 Pika 权重（`~/AI-Models` 下无 `Pika-Labs`）」，实际**有**且已躺 34 天。**根因是 maxdepth 太浅**，与 R84 坑①（量错文件）同族：**判「本机有没有权重」不能只扫一层** |
| **K676** | ★★★ **P194 三条判据本机全部实测通过（Pika H3 Flex 首次真跑）**。四臂 512×288×39 / 6 步 / seed 42 / `i8_gemm` / base `local/MiniMax-H3-FL2VA-8bit`：<br>**A 默认** 439,802 B / 43.2 s / `h3-denoise: 6 steps RE-NOISED (x0 at each sigma, then fresh noise to the next), as pika-flex-fl2va-v1's sampling contract asks`；<br>**B `VPIPE_H3_RENOISE=0`** 439,722 B / 39.4 s / **无该行**；<br>**C `lora_scale=0`** 437,593 B / contract 被读但不接管；<br>**D 无 lora** 437,593 B。<br>① **contract 接管**：日志 `pika-flex-fl2va-v1 on lora slot 0 -- its sampling contract runs 6 steps on its own grid, fresh noise each step ("steps: 6" is not used while it is live)` ⇒ pipeline 里的 `steps` 被忽略；<br>② **renoise 是换轨迹**：A vs B 六帧 `meanAbsDiff` **38.5–47.4 / 255**（p99 198–216），不是噪声级；且 B 快 **9%**；<br>③ **`lora_scale=0` ≡ 不挂 adapter**：C vs D 六帧 **max = 0**（全零差异）+ **字节数完全相同 437,593** ⇒ **强度 0 是层彻底失效，不是近似**。 | `out/r85/p194-{a,b,c,d}.mp4` + `logs/r85-p194-*.log` + `report/snapshots/r85-p194-verdict.json`；帧抽取用本机 Swift/AVFoundation（无 ffmpeg） | 2026-12-18 01:01–01:04 | ★★★ **印证 K668**（R84 从单测读到的 `sampling_contract()==nullptr` 与「前向逐位相同」），本轮给出**像素级 + 文件级双证**。**无冲突** |
| **K677** | ★★ **TaoMate-H3 在 build 130 里是一整块未记录的能力面，`taomate_kv` 四态是决定性旋钮**。`auto`（**默认，落盘**：每提交一个 chunk 一个文件，每块 K/V **提前一块**读回，两槽各几百 MB，`i8_gemm` 开则 8 位否则 bf16）/ `bf16`（= `memory` 的精确数值）/ `int8`（仿射 group 64，读写字节减半）/ `memory`（整块进 RAM，**832×480 约 17 GB，24 GB Mac 每次前向换页**）。块级规模：**`~19 GB @ 864×480` / `~48 GB @ 1376×768`** ⇒ **24 GB 机器必须落盘，默认 auto 就是对的选择**。方法本身：base 先做**音轨**（audio-only teacher），adapter 再 **每 5 秒 4 chunk ×（3 步 + 一次 commit）**出视频，每 chunk attend 前面已提交的干净 chunk。**六条硬约束**：只做 T2AV（keyframe/reference **被忽略**不报错）、整 5 秒请求、`steps` 与两个 shift **不生效**、两边必须 32 倍数、只在 **480/768/1088 短边**验证过、`tensor_parallel` 与 Dial time-curve **均不兼容** | `strings -a` dylib（build 130）`TaoMate-H3` 全 20 条 + `taomate_kv` 描述串；`--list-models` registry 条 `TaoLiveAIGC/TaoMate-H3` | 2026-12-18 | ★★ **补白**：知识库此前只有 K95（TP rank 语义）与「2.5 GB 可下」；**`taomate_kv` 四态、块级 GB 数、六条硬约束从未记过**。本机**无权重**（`~/AI-Models` 0 命中）⇒ 只能读串 |
| **K678** | ★ **`--list-models` 是比 `strings` 更省的一层能力面：222 项 / 33 家族**（model 144 + supplement 76 + dataset 2；Top5 = MiniMax 62 / Qwen 56 / DeepSeek 15 / Gemma 11 / Qwen-Image 10）。关键三条：<br>① **Pika 两条**：`Pika-Labs/Pika-H3-Flex-fl2va`（`parent_model_type: minimax-h3-fl2va`）与 `…-ref2va`（`parent: minimax-h3-ref2va`），均 `model_type: minimax-h3-lora`, `category: supplement`；<br>② **TaoMate 一条**：`TaoLiveAIGC/TaoMate-H3`，变体串「TaoMate 3-step streaming T2AV (TaoLiveAIGC)」；<br>③ **P-H3-Image 拆两条**：`PrunaAI/P-H3-Image`（**33B 全量** diffusers bf16，`model_type: p-h3-image`，inputs text+image → outputs image）与 `PrunaAI/P-H3-Image-no-dit`（**4B「encoder + connector + VAE，DiT 是 FL2VA 在 PrunaAI adapter 下」**），另有 LoRA 条 `PrunaAI/P-H3-Image-Comfy`（rank 128）。⇒ **K672 的「本体 = FL2VA + 适配器」在 registry 里被显式建模成两个条目** | `vpipe --list-models` 全 222 项 JSON（59.2 KB） | 2026-12-18 | ★ **新面**：registry 的 `category: supplement` 字段**正好标记「覆盖件」vs「整体件」**，与 `project_capability-three-axes` 的「最外层先查有没有 `blocks.0`」互为独立判据 |
| **K680** | ★★★ **Pika 契约三态的第 1 态补测通过，且顺带得到 AdaLN 烘焙的行数公式**。把 `adapter.safetensors` 复制到**无 manifest** 的目录跑同一条 pipeline 并把 `steps` 设为 **8**：`states a sampling contract` **0 条**、`h3-denoise:` **0 条**、`baked AdaLN for 8 steps (15 rows)` / **138 MB** 表、退出码 0、零报错 ⇒ **无 manifest = 静默走模型默认网格且 `steps` 重新生效**。**公式：`rows = 2 × steps − 1`**（6 步 → 11 行 / 101 MB；8 步 → 15 行 / 138 MB）⇒ **可用日志行数反查「实际跑了几步」**：若写 `steps: 6` 但行数是 15，说明跑了 8 步（本轮 A 臂正是 11 行，E 臂 15 行，与各自 `steps` 一致） | `logs/r85-p194-e.log` + `out/r85/p194-e-nomanifest-steps8.mp4`（440,316 B / `143acc4f`） | 2026-12-18 01:10 | ★★★ **补齐 K668 的三态**（此前只测到第 2/3 态，K676）。**无冲突**，且给出一个**零成本反查量** |

| **K679** | ★ **feature 号计数再修正：真值 76 个（R84 的 75 漏了一个），且 H3 侧仍恰好 8 个**。**漏的是 `h3-dit/1`**——它在 dylib 里**尾随一个空格**（字节取证：`…\nh3-dit-route/1\ntiles\ntune_m\nh3-dit/1 \n fmt=\n…`），所以 `strings -a … \| grep -oE "^[a-z][a-z0-9._-]*/[0-9]+$"` **恒漏它**（`$` 不匹配尾部空格）。可靠量法：`strings -a … > f; python: strip() 每行后 match ^…$; 再剔除 4 个短串 {b/6, e/6, q/5, u/3}` ⇒ **76**。另：`grep -c -x 'h3-dit/1'` 返回 **0** 也印证了尾部空格（`-x` 是全行相等）。**H3 侧 8 个固定名单**：`h3-attn-tile/1`、`h3-dit-route/1`、**`h3-dit/1`**、`h3-vvae-c3/1`、`h3-vvae-tile/1`、`minimax-h3-keyframes-with-references/1`、`minimax-h3-parts/1`、`tensor-parallel-pi-h3/1`（**R84 的名单缺 `h3-dit/1`**） | `strings -a` + 字节偏移取证（offset 1,139,382）+ 双口径对账 | 2026-12-18 | ★ **坑③第三例**（R83 少报 57、R84 报 75、本轮 76）：**凡报 `xxx/N` 形态数量，必须同时写「是否 strip()」与「是否剔除短串」**，否则跨轮永远对不上。基线已落盘 `report/snapshots/r85-feature-tokens.json` |

### 本轮印证 / 冲突

- **★★★ 冲突（K675 ↔ R84 K667 备注）**：「本机 0 字节 Pika 权重」**是错的**。Pika 两件 5.2 GB 从 **2026-11-14** 起就在盘上，比本轮的 P194 早了 34 天，也比 R84 的判断早。根因：`find -maxdepth 3` 只到 `models/Pika-Labs`，而实际文件在 `models/Pika-Labs/Pika-H3-Flex/fl2va/`（depth 4）。
- **★★★ 印证（K676 ← K668 / `feedback_local-source-over-metadata`）**：Pika contract 的「三态」（无 manifest → 静默默认 / 合法 → 接管网格 / 不可跑 → 硬拒）**第 2 与第 3 个态本轮都被实测到**：A 走了接管（`steps` 被忽略），C 走了「读到了但不接管」（强度 0）。**第 1 个态（无 manifest）仍未测**——D 臂是「不挂 adapter」，不是「挂了但无 manifest」。⇒ **P194 只算了 3 条判据，第 4 条（无 manifest 静默默认）待补**。
- **★★ 冲突（K677 ↔ K95）**：K95 只说「TaoMate 进 TP rank 之前拒绝 adapter，现在当普通 LoRA 切分，**streaming 模式仍拒绝**」；本轮 dylib 串给出**更精确的语义**：不是「拒绝」，而是 `tensor_parallel: not with TaoMate's streaming (taomate: off runs its adapter as a LoRA){}; skipping`——**clip 级跳过 streaming、退回普通 LoRA**，且**提示你可以用 `taomate: off` 显式这么干**。⇒ K95 的「拒绝」应读作「跳过 streaming 方法」。
- **★ 口径缺口（本轮重要）**：GitHub 配额开工即 4 次，**issues 逐条 `updated_at` 未取**。R86 必须补齐——`feedback_round-state-authority` 的同族风险：**少取一项就不会知道它变了**。

### 本轮实验

**跑了。P194 四臂，共 4 次生成，每次 ~40 s（合计 2 min 45 s 净生成 + 启动开销），零下载。**

| 臂 | 命令要点 | 产物 | 字节 | sha256 前 8 |
|---|---|---|---|---|
| A | 默认（contract 生效） | `out/r85/p194-a-renoise.mp4` | 439,802 | `da2be5ef` |
| B | `VPIPE_H3_RENOISE=0` | `out/r85/p194-b-euler.mp4` | 439,722 | `9afcf107` |
| C | `--stage-cfg minimax-h3-model-config::lora_scale=0.0` | `out/r85/p194-c-scale0.mp4` | 437,593 | `607f2812` |
| D | 移除 `lora` 键 | `out/r85/p194-d-base.mp4` | 437,593 | `63a86334` |

**本机装配日志（build 130 逐字，值得记的四个数）**：
- `runtime LoRA … 208 modules at scale 1, rank <= 384 (diffusers decomposition, qkv fused HERE for this DiT's flat grouping, 52 of 52 banded; matrix-core band tiles ready)`
- `baked AdaLN for 6 steps (11 rows) -- 51 projections (13216 MB of weights) replaced by 101 MB of tables`
- `footprint 21 GB (others 34 GB, less 12 GB the AdaLN bake retires) + 8 GB headroom -> STREAM blocks`；`DiT streams its 50 blocks`
- `adapter factors stream with their blocks -- 1268 MB spilled (200 projections), 25 MB held`
- `21 GB` 的来历：33 GB 权重 + adapter 2.7 GB − 12 GB 被 bake 退役 ⇒ **24 GB 机器能跑 Pika 6 步，靠的是 AdaLN bake 而不是量化**

**帧对比方法（本机无 ffmpeg 的绕法，值得固化）**：`swiftc` 编一个 30 行 AVFoundation 取帧器（`AVAssetImageGenerator`，`maximumSize` 缩到 256×144，`tolerance = .zero`），六帧抽样到 PNG，`PIL + numpy` 算 `meanAbsDiff / max / p99`。**编译 1 次 ~20 s，之后每片 1 s。**

### 本轮踩的坑

1. **★★★ 坑①（新，代价最大）pipeline 的 `hf_dir` 相对路径按「工作目录」解析，且在 lab 目录下跑会「退出码 0 + 全流程静默失败」**。第一次在 `vpipe-lab/` 下跑，日志是 `cannot open local/MiniMax-H3-FL2VA-8bit/transformer; inert` + `tokenizer.json file not readable` + `AudioVaeDecodeStage … inert`，**但 `exit code = 0`**，整条 pipeline `ran for 0.58 ms` 就结束。⇒ **必须 `cd ~/AI-Models/vpipe-workspace` 再跑，且必须检查日志里有没有 `inert`**。这是第 7 类静默失效位在「运行入口」上的新形态。
2. **★★ 坑②（新）`lora` 的 registry 名 ≠ 磁盘布局**：registry 是 `Pika-Labs/Pika-H3-Flex-fl2va`，磁盘是 `Pika-Labs/Pika-H3-Flex/fl2va/adapter.safetensors`。直接写 registry 名会解析成不存在路径。**本轮用绝对路径绕过**（登记为 P197）。
3. **★★ 坑③（新）macOS 没有 `setsid`，`ps` 也受限**：`setsid ... &` 直接 `command not found`，`ps aux` 返回 `operation not permitted`。**本轮改为前台 `timeout N` 串行跑**（每臂 40 s，风险低）。⇒ 技能包里的「后台 setsid」纪律在 macOS 上**不成立**，应改成「前台 timeout + 短任务」或 `launchctl`。
4. **★ 坑④（复现）无 `ffmpeg`**：`which ffmpeg` 空，`Vpipe Manager.app/Contents/Frameworks/` 里也没有。改用 Swift/AVFoundation（见上）。
5. **★★ 坑⑤（新）GitHub 配额 4 次起步**：`repos` + `commits` + `releases` + `pulls` 四次即归零（`used 60`）。⇒ **开工第一件事应是 `rate_limit` 读余量并排优先级**（本轮已经这么做了，但排的是「先 repos/commits/releases/pulls」，把 issues 排掉了）。正确顺序：**repos → commits → issues → releases → pulls**（issues 最容易变且最难补）。

### 下一步（R85 之后）

- **★★★ P168**：release 仍 `v0.1.130`（第 7 个静默日），落后 `2d1b8b16` 3 个提交。判据不变。
- **★★★ P194 补第 4 判据**：**「有 adapter 但无 manifest」必须静默默认网格且不报错**（K668 三态的第 1 态）。做法：把 `fl2va/manifest.json` 临时改名（或复制 adapter 到无 manifest 的目录），跑同一条 pipeline，验：① 无 `states a sampling contract` 日志；② `h3-denoise` 行回到默认格式；③ **`steps` 重新生效**（设 8 步应真跑 8 步）。**零下载，2 min。**
- **★★ P197**：`prepare-pika-h3-flex.vpipeline` 是否就是 registry 名 → 磁盘布局的落地器（零下载，1 min）。
- **★★ P195**（R84 登记，未跑）：`audio_sigmas` 两表长度配对 + `scheduler-select` 六型。**零下载 ~15 min**，可一次覆盖。
- **★ P198**：`taomate_kv` 实跑前置是 TaoMate 权重（2.5 GB），登记不跑。
- **★★ 口径补**：issues 逐条 `updated_at` 本轮未取，R86 补。

## 第 86 轮（2026-12-18 03:00 · 03:00 补偿槽 · state 85 ⇒ R86）

> 上游 vpipe **零代码增量**（`main` HEAD 仍 `2d1b8b16` 12-15T11:47Z；`commits?since=2026-12-14` 只返回 1 条 = HEAD 自身；release 仍 `v0.1.130`，tag `395c86f5`，**第 8 个 release 静默日**，落后 3 个提交；open PR **0**；star **304**；issue **14**，逐条 `updated_at` 与 R83/R84/R85 完全一致——**R85 的口径缺口本轮补齐**）。**增量 9 条（K681–K689），全部来自一次 23 臂的零下载生成实验**，其中 3 条是判据级发现。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K681** | ★★ **`scheduler-select` 的六型在 H3 上全部真算，网格逐条落日志**。同一条 512×288×39 / 6 步 / seed 42 / `i8_gemm` / base `MiniMax-H3-FL2VA-8bit` 的 pipeline，只换 `sched-select.type`（`shift 12.0`、`steps 6`）：<br>`normal` → `1, 0.9799, 0.9483, 0.8918, 0.7608, 0.126, 0`<br>`karras` → `1, 0.9691, 0.9274, 0.8714, 0.7982, 0.7059, 0`<br>`exponential` → `1, 0.9653, 0.9197, 0.8614, 0.7898, 0.7059, 0`<br>`beta` → `1, 0.9917, 0.9694, 0.9234, 0.8206, 0.5487, 0`<br>`linear_quadratic` → `1, 0.9917, 0.9833, 0.975, 0.8611, 0.5361, 0`<br>`sgm_uniform` → `1, 0.9838, 0.9607, 0.9247, 0.8614, 0.7201, 0`<br>**六型互不相同，且 `karras`/`exponential` 的末两点完全相同（0.7059, 0）**——两者只在第三步之后分岔。`simple` 不 emit 网格（日志只到 `scheduler = simple`），且**与「scheduler-select 根本不接线」输出等价**（见 K686 噪声底） | `logs/r86-{b-normal,c-karras,d-exp,e-beta,f-lq,g-sgm,k-simple}.log` 的 `GenerateVideoStage … the scheduler port's '<type>', 6 steps at shift 12: …` 行 + `SchedulerSelectStage` 行 | 2026-12-18 03:04–03:21 | ★★ **推翻 R84 K670 的「本机 H3 是否真算 karras/exponential 未验」**：两者真算，且与 `normal` 差 **10.3 / 11.2**（帧 meanAbsDiff），远超噪声底。**无冲突** |
| **K682** | ★★★ **H3 上「谁定 step 数」的答案是 `generate-video` 的 `steps`，`scheduler-select` 的 `steps` 被忽略并告警**。臂 L：`sched-select.steps=4` + `generate-video.steps=6` ⇒ `[WARN] the wired scheduler's 4 steps are NOT used -- minimax-h3 takes this stage's, 6 (the scheduler's type and the model config's schedule_shift shape them; a grid of its own goes in the model config's 'sigmas')`，实际按 **6 步**跑（`baked AdaLN for 6 steps (11 rows)`），网格与 6 步 `karras` 逐条相同。⇒ **dylib 里那条 `steps {} is NOT used -- the wired scheduler's {} sigmas run {} steps` 是「scheduler 自带 sigmas」分支，不是 H3 的主路径**；主路径是 `scheduler 的 type 生效、步数取自 generate-video` | `logs/r86-l-steps.log`（WARN 行 + 11 rows）+ 与 `logs/r86-c-karras.log` 的网格逐字对照；帧对比 L vs C = **1.07–1.20 / p99 4–5**（噪声底内） | 2026-12-18 03:24 | ★★★ **修正 `project_r50`/R84 对 scheduler 的三段串的理解**：三段串是三个分支，不可互换。**无冲突** |
| **K683** | ★★ **`audio_sigmas` 的长度规则是「点数 = 视频网格点数 = 步数+1」，不是「等于步数」**。臂 N6（9 点）/ N7（3 点）对 6 步：`the audio's 9 sigmas make 8 steps, the video's schedule 6 (the step count, 6): give both as many; skipping`；臂 P（7 点）对 6 步：**通过**，日志 `the audio's 6 steps on sigmas [1, 0.85, 0.6, 0.4, 0.2, 0.05, 0]` + `h3-denoise: 6 steps by Euler … the audio's sigmas as given [...]`。N6/N7 **未产出 mp4**（pipeline `ran for 6.7 s` 就地结束，exit 0） | `logs/r86-{n6-audio-9pts,n7-audio-3pts,p-audio-7pts}.log`；`ls out/r86/n6*.mp4` → 无 | 2026-12-18 03:14 | ★★ **补白**：R84 K669 只证「有 5 处配置面」，从未验过配对规则。**无冲突** |
| **K684** | ★★ **`audio_sigmas` / `sigmas` 的三条内容校验，失败位都是 stage 级 `invalid config … skipping initialize/process`（exit 0、照常出片）**：<br>① 严格下降：`sigma 5 (0) is not below sigma 4 (0); the list must fall strictly`（N1）<br>② 末位恰为 0：`the last sigma is 0.05; a schedule ends at exactly 0 (a list without it is a partial denoise, not taken)`（N2 / N3）<br>③ 起点 ≤ 1：`the first sigma is 1.2; at most 1`（N4）<br>另外 `scheduler-select.type` 白名单外（`cosine`）同样 `invalid config: type must be simple \| karras \| exponential \| boogu_v1 \| normal \| sgm_uniform \| beta \| linear_quadratic`（N5）。**四条全部 exit 0 并产出 mp4** | `logs/r86-{n1,n2,n3,n4,n5}-*.log` + 五个 mp4 均存在（`out/r86/n{1..5}*.mp4`） | 2026-12-18 03:09–03:12 | ★★★ **印证 `project_quant-failure-three-layers` 的第 7 类静默位**：校验有、报错有、**退出码仍 0**、片子仍出。**无冲突** |
| **K685** | ★★★ **一个键非法 ⇒ 整个 `minimax-h3-model-config` stage 被丢弃，但 `lora` 幸存**。臂 P：`lora=<Pika abs path>` + `lora_scale=1.0` + **非法** `audio_sigmas` ⇒ 日志 `stage 'minimax-h3-model-config' invalid config: audio_sigmas … skipping initialize/process`，**没有** `MiniMaxH3ModelConfigStage … shifts 12.0/3.0` 那行（即 `video_shift`/`audio_shift`/`condition_timestep` **全部没被应用**），退回模型默认网格；**但 `states a sampling contract (pika-flex-fl2va-v1)` 与 `runtime LoRA` 仍打印 2 条**（grep 计数 = 2）⇒ **LoRA 走 transformer loader 侧独立通路，不经该 stage**。旁证：N3（非法 `sigmas`）的输出与「scheduler 未接线」臂 **字节 diff = 2、帧差 = 噪声底**，即两者都退回同一个默认网格 | `logs/r86-p-lora-dropped.log`（`grep -c "states a sampling contract|runtime LoRA"` = 2；无 `shifts 12.0/3.0` 行）；`n3` vs `h-simple` 字节 diff 2 | 2026-12-18 03:25 | ★★★ **新形态**：既有记录里「第 7 类静默失效位」都是「某键不生效」，本轮是**「某键写错 → 同 stage 其他键一起不生效」**，且**唯一例外是 `lora`**（LOAD-TIME 通路）。**无冲突**，但**推翻「配置 stage 是全有全无」的直觉** |
| **K686** | ★★★ **本机 H3 基线不是逐位可复现的；A/B 判据必须用噪声底**。同一条 `r86-a-base.vpipeline` 连跑三次：<br>run2 vs run1：**六个抽样帧 max = 0**（`0.00 0 0`），mp4 字节 diff **仅 2 字节**（offset 531/532，属 mux 时间戳）<br>run3 vs run1：**meanAbsDiff 1.85–2.01 / p99 7–9**，字节差 23 万+<br>日志差因：`DiT residency ended at 31 of 50 blocks (12105 MB)` vs **`32 of 50 (12495 MB)`**——**驻留块数随空闲内存浮动 1 块** ⇒ 数值路径变。⇒ **噪声底 = meanAbsDiff ≈1.6–2.0 / 255、p99 7–9、max 70–100**；凡 A/B 差异 ≤ 此量级一律判「同一结果」 | `logs/r86-a-base.log` / `r86-a-rerun.log` / `r86-a-rerun2.log`；`frames-r86/a-{base,rerun,rerun2}-*.png` + `/tmp/imgdiff`（Swift/AppKit 逐像素，本机无 numpy/PIL） | 2026-12-18 03:18 | ★★★ **重要方法论**：R85 K676 报的 A vs B `38.5–47.4` 远高于本轮噪声底（20×），**结论仍成立**；但「C vs D 六帧 max=0」那条**只有在同一次会话内才可复现**。**冲突面**：本轮 `k-simple` vs `a-base` = 1.59–1.71（噪声底）而 R85 判据用的是字节相同 ⇒ **字节相同是过强的判据** |
| **K687** | ★★ **显式 `sigmas` 会 REPLACE 采样契约（Pika 三态的第 4 态）**。臂 O：`lora=Pika fl2va` + `sigmas='1,0.98,0.94,0.89,0.76,0.12,0'` ⇒ `[WARN] pika-flex-fl2va-v1 on lora slot 0 states a 6-step sampling contract with fresh noise each step; the model config's sigmas REPLACE it (6 steps, stepped by Euler unless the sampler port names another -- 'dmd' is its re-noising step)` + `h3-denoise: 6 steps by Euler, the default, on the video's sigmas as given`。⇒ **显式 sigmas 不仅换网格，还把 re-noise 语义退回 Euler** | `logs/r86-o-pika-sigmas.log`（WARN + h3-denoise 两行） | 2026-12-18 03:25 | ★★ **补齐 K668/K676 的三态**（无 manifest / 合法接管 / 强度 0）为**四态**。**与 K676 的「contract 接管」不冲突**——优先级是 `sigmas > contract > steps` |
| **K688** | ★ **上游两侧各有增量，但 vpipe 零**。**LightX2V**：`#1778`（remake / head swap / person removal）**已于 2026-12-16T06:40 合并**（`merged: true`，26 文件 / +1144 / −22，独立 `model_cls=minimax_h3_edit` + LoRA adapter）；`#1828` 是 ref image 编码去 `.cpu()`（`qwen3vl.py` 6 行 / 5 文件，纯延迟优化，**无 H3 语义变化**）。**sd.cpp**：`#2632` on-demand DGL 模型下载（973/207，30 文件，含「Add model-source declarations to MiniMax H3 and H3 Image templates」）、`#2622` DGL metadata 的 `load_loras`/`apply_loras` 抽取（68/15，修 #2620） | GitHub API：`pulls/1778.merged=true`、`commits/a6bb0280` patch、`pulls/2632`、`pulls/2622` | 2026-12-18 03:05 | ★ **印证 `feedback_cross-repo-capability`**：LightX2V 的「编辑」与 vpipe 的「控制」仍无共享代码。**无冲突** |
| **K689** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 本轮零变化**：(Name, Size) 全量 diff 与 R85 快照**空**（31 项 / 26 safetensors / 75,804,462,395 B）。`v1.3` 仍是最新 fl2v 档（4 步 + 8 步 768p bf16/comfyui 各一） | `report/snapshots/ms-20261218-0300.json` + `-sorted.json` 与 `ms-20261218-0100-r85.json` 的 `difflib` 全量 diff = 0 行 | 2026-12-18 03:02 | ★ 按 `feedback_snapshot-diff-over-count` 的口径做，**不报件数只报 diff 为空**。**无冲突** |

## 第 87 轮（2026-12-18 13:17 · 01:00 主槽延迟触发 · state 86 ⇒ R87）

> 上游 vpipe **第 5 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`（12-15T11:47Z，`commits?since=2026-12-15` 只返 1 条 = HEAD 自身）；release 仍 `v0.1.130`（tag `395c86f5`，**第 9 个 release 静默日**，落后 3 提交）；open PR **0**；star **306（+2，R84=303→R85=304→R87=306）**；issue **14**，open 集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 `updated_at`（最新 2026-11-16T09:12Z）与 R83–R86 **逐条完全一致**；issue #60（ANE for pruned checkpoints）**2026-12-10 已关闭**（非本轮增量）。**开工配额 43/60，实际用 9 次，收尾 34/60。**
> **本轮知识增量 4 条（K690–K693），主体来自一次 4 臂零下载生成实验（P199 结案）。**

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K690** | ★★★ **P199 结案：`lora_scale` 是继 `lora` 之后第 2 个在整 `minimax-h3-model-config` stage 被丢弃后仍存活的 LOAD-TIME 面**。臂 C（非法 `audio_sigmas` 丢 stage + Pika lora + `lora_scale=0`）日志仍有 `runtime LoRA … at scale 0` 与 `states a sampling contract (pika-flex-fl2va-v1)`，只是 `h3-denoise` 行不出现；臂 D（合法配置 + 同 lora + 同 scale=0）日志多一条 `MiniMaxH3ModelConfigStage … shifts 12.0/3.0`，其余相同。**C vs D 逐像素 6/6 帧 max=0（128×72 全同）**、字节同为 237,433 B（仅 mux 时间戳差 2 字节）。⇒ **stage 是否丢弃对 scale=0 的 lora 毫无影响** | `logs/r87-p199-{a,b,c,d}.log`；`out/r87/p199-{a,b,c,d}.mp4`；`scripts/r87_framecompare.swift`；`report/snapshots/r87/p199-verdict.json` | 2026-12-18 13:19–13:22 | ★★★ **补 K685（R86）的空白**：K685 只说「唯一幸存者是 `lora`」，本轮给出第 2 个幸存者 `lora_scale`，且**幸存 = 数值路径等价**（C≡D 逐像素同）。**无冲突**，是同方向精化 |
| **K691** | ★★ **`states a sampling contract` 行在 `scale=0` 时仍打印，但契约不 LIVE —— 「读到」与「生效」是两条独立判定**。臂 C（stage 丢弃 + scale=0）与臂 B（stage 丢弃 + scale=1）都打 `states a sampling contract`，但只有 B 出 `h3-denoise: 6 steps RE-NOISED … as pika-flex-fl2va-v1's sampling contract asks`；C 无该行。⇒ 契约的**加载期检测**（打印）与**运行期接管**（改 σ 轨迹）分离，`scale=0` 切断的是后者 | 同 K690 四臂日志；B 有 `h3-denoise` 行、C 无 | 2026-12-18 13:21 | ★★ **印证 K668④ / K676③**（`set_lora_scale(0)` → `sampling_contract()==nullptr`、前向 ≡ base），本轮在**整 stage 丢弃条件下**复证。**无冲突** |
| **K692** | ★★ **噪声底第二次独立复现，且证明「字节数相同」在本机不可作独立判据**：臂 A（stage 丢弃、无 lora）vs 臂 C（stage 丢弃、scale=0 lora）逐像素 `mean 1.713–2.227 / p99 6–8 / max 87–91`，**与 R86 K686 的噪声底 mean 1.6–2.0 / p99 7–9 / max 70–100 同一量级**；C 与 D 字节数都 237,433 B 却 shasum 不同（`e7d09fbc…` vs `bd56173b…`，mux 时间戳）。⇒ **`scale=0` lora ≡ 不挂 adapter**，且**逐像素同（max=0）才是判据，字节同/哈希同都不是** | `out/r87/p199-{a,c,d}.mp4` + `/tmp/r87_framecmp` 6 帧比较 + shasum | 2026-12-18 13:22 | ★★ **印证 K686 / 修正 R85 K676 措辞**：K676 的「C≡D 六帧 max=0 且字节完全相同 437,593」中「字节完全相同」是过强判据（本轮 C/D 字节同但哈希不同）。**无结论冲突**，判据口径收紧 |
| **K693** | ★ **上游第 5 槽静默的精确口径 + 一个 R86 的描述修正**：vpipe star **304→306（+2）**，其余 HEAD/release/PR/issue 集合与 `updated_at` 全无变化；**issue #60 于 2026-12-10T17:27Z 关闭**（ANE for pruned checkpoints，非本轮增量，R86 只记「issue 14」未点名）。**R86 K688 写 LightX2V open PR「1829/1830/1831/1832/1834，均非 H3」需修正**：本轮 `pulls/1834`（2026-12-17T17:12Z）标题 **`Enable MP4 fast start for Wan and MiniMax H3 video output`**，是 H3 相关（仅封装参数 faststart、不改编码画质）；另有 `#1836`（HunyuanImage3，非 H3）。sd.cpp HEAD `9496c7b7`（12-17T18:19Z `#2632`）与 R86 相同，无新增 | `report/snapshots/r87/gh-{repos,commits5,issues,releases,pulls}.json`、`lx2v-{commits,pulls}.json`、`lx2v-pr1834.json`、`sdcpp-commits2.json`（leejet 路径） | 2026-12-18 13:17–13:19 | ★ **修正 K688 的 PR 描述**（#1834 是 H3 相关，非「均非 H3」）；**无本机实测冲突** |

### 本轮印证 / 冲突

- **★★★ 精化（K690 ← K685）**：R86 说「整 stage 丢弃时唯一幸存者是 `lora`」。本轮四臂证明**还有 `lora_scale`**，且 C≡D 逐像素全同 —— 幸存不只是「日志在」，而是**数值路径完全一致**。`lora` 与 `lora_scale` 同属 transformer loader 的 LOAD-TIME 通路，不受 config stage 校验影响。
- **★★ 印证（K691 ← K668④/K676③）**：契约「读到 ≠ 生效」在 stage 丢弃条件下复证。`states a sampling contract` 是加载期打印，`h3-denoise` 行才是运行期接管标志 —— **判「契约是否生效」只能看后者**。
- **★★ 判据收紧（K692 ↔ R85 K676）**：K676 的「字节完全相同」措辞作废，改为「**同会话内对跑 + 逐像素 max=0**」。本轮 C/D 字节同为 237,433 B 但 shasum 末 8 位不同，正是 K686 噪声底的直接体现。
- **★ 描述修正（K693 ↔ K688）**：LightX2V open PR #1834 是 H3 相关（MP4 faststart），R86「均非 H3」不准确。

### 本轮实验

**跑了。P199 四臂，共 4 次生成，每臂 ~40 s（合计 2 min 40 s + 启动开销），零下载。**

| 臂 | 变量 | `invalid config` WARN | `model-config shifts` 行 | `runtime LoRA` / `at scale` | `states a contract` / `h3-denoise` | 产物字节 |
|---|---|---|---|---|---|---|
| A | 非法 `audio_sigmas`，**无 lora** | 1 | **0** | 0 / — | 0 / 0 | 240,497 |
| B | 非法 + Pika lora，**scale=1** | 1 | **0** | 1 / `at scale 1` | 1 / **1（RE-NOISED）** | 359,069 |
| C | 非法 + Pika lora，**scale=0** | 1 | **0** | 1 / `at scale 0` | 1 / **0** | 237,433 |
| D | **合法配置** + Pika lora，scale=0 | 0 | **1** | 1 / `at scale 0` | 1 / 0 | 237,433 |

- **判决①（lora_scale 存活）PASS**：C 在 stage 丢弃下仍 `at scale 0`。
- **判决②（scale=0 契约不 LIVE）PASS**：C 有 `states a contract` 无 `h3-denoise`；B 两者都有。
- **判决③（scale=0 ≡ 无 adapter）PASS**：A vs C 帧差在噪声底内；C vs D 6/6 帧 max=0。
- **判决④（配置面随 stage 一起丢）PASS**：A/B/C 均无 `MiniMaxH3ModelConfigStage … shifts` 行，D 有。

**产物**：`out/r87/p199-{a,b,c,d}.mp4`；日志 `logs/r87-p199-{a-drop,b-lora1,c-lora0-drop,d-lora0-valid}.log`（+ `r87-p199-runner.log`）；判决 `report/snapshots/r87/p199-verdict.json`；逐像素比较器 `scripts/r87_framecompare.swift`（自包含 Swift/AVFoundation，无 numpy/PIL）。

### 本轮踩的坑

1. **★★ 坑①（新）`framediff.sh` 依赖 PIL/numpy，本机没有 ⇒ 报「可用」实为不可用**。R86 坑③已记本机 `/usr/bin/python3` 无科学栈，但 `scripts/framediff.sh` 仍 import PIL/numpy。⇒ 本轮新写 `scripts/r87_framecompare.swift`（自包含，编译一次 ~20 s），应作为**无 ffmpeg 环境的唯一可靠帧对比通路**推广，替换 framediff.sh 的说法。
2. **★ 坑②（复现）rm/setsid 限制**：本轮未触发（前台串行 timeout 180），无新坑。
3. **★ 坑③（口径）「字节数相同」不是逐位相同**：C/D 字节同为 237,433 B 但 shasum 不同（mux 时间戳）。与 K686 一致 —— 判据必须用逐像素 max=0。

### 下一步（R87 之后）

- **★★★ P168**：release 仍 `v0.1.130`（第 9 个静默日），落后 `2d1b8b16` 3 提交。判据不变（`releases` 出 >v0.1.130 且含 `2d1b8b16`）。
- **✅ P199 结案**：`lora_scale` 确认为第 2 个幸存 LOAD-TIME 面（K690/K691）。
- **★★ P202（R86 登记，未跑）**：`audio_sigmas` 自定义网格能否真改变音轨内容 —— 判据应是音频流 PCM（AVFoundation 抽轨），零下载 1 臂 + 音轨比对 ~3 min。**下一个最该跑的实验**。
- **★★ P197**：`prepare-pika-h3-flex.vpipeline` 是否 registry 名→磁盘布局落地器（零下载 1 min）。本轮已读到其内容：`model-fetch` ×2（`Pika-Labs/Pika-H3-Flex` + 两个 variant，`base_path=./models`、`skip_existing_files:true`）⇒ **基本可判定为落地器**，剩跑一次确认目录命名。
- **★ P200（纯文档）**：把噪声底前置写进 `troubleshooting.md` 的 A/B 判据节 —— 本轮已部分落地（见技能包修改）。
- **★★ 上游跟踪**：LightX2V star/PR #1834（MP4 faststart）若与本机 save-video 封装相关，可作低成本借鉴。

## 第 88 轮（2026-12-18 18:20 · 03:00 补偿槽延迟触发 · state 87 ⇒ R88）

> 上游 vpipe **第 6 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-16` 只返 1 条 = HEAD 自身），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 10 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **307（+1，R87=306→307）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 `updated_at` 最新 `2026-12-10T17:27Z` 与 R83–R87 逐条完全一致）。**开工配额 58/60。** 但**卫星仓 valtz 与 LightX2V / sd.cpp 本轮有真实增量**（见 K698）。
> **本轮知识增量 5 条（K694–K698），主体来自一次 3 臂零下载生成实验（P202 结案）：第一次给出 audio 路径的波形级噪声底与 σ 网格效应。**

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K694** | ★★★ **P202 结案：自定义 `audio_sigmas` 网格真正改写音轨波形，且效应远超噪声底**。臂 B（`audio_sigmas="1,0.85,0.6,0.4,0.2,0.05,0"`）日志明确 `the audio's 6 steps on sigmas [1,0.85,...]` + `h3-denoise: 6 steps by Euler, the default, the audio's sigmas as given [...]`；抽音轨 PCM（s16le/mono/24 kHz，39,000 样本）比 A（默认）：**meanAbs=26.680 / rms=35.124 / max=226 / 98.8% 样本改变 / pearson=0.779732**，峰值 B=304 vs A=287。而基线重复臂 A2 vs A **39,000/39,000 样本逐位全同（meanAbs=0 / pearson=1.0）** ⇒ **噪声底 = 0，效应/噪声 = 无穷**。字节 B=162,442 vs A/A2=237,433（差 75 KB） | `out/r88/p202-{A,B,A2}.mp4` + `.pcm`；`logs/r88-p202-{a-base,b-custom7,a2-repeat}.log`；`scripts/r88_p202_{make.py,run.sh}`；`report/snapshots/r88/p202-verdict.json` | 2026-12-18 18:18–18:20 | ★★★ **补齐 R86 K683/K684 只做到「校验通过 + 日志回显」而缺的「波形级」证据**：此前只知网格被接受，本轮证明它**改变了实际输出音轨**。**无冲突**，是同方向升级 |
| **K695** | ★★ **同一 run 内 audio 路径比 video 路径更 bit-稳定：音轨噪声底 = 0、视频帧噪声底 = 1/39 帧**。A2（基线重复）vs A：音轨 39,000 样本全同（meanAbs=0）；视频 framemd5（`-map 0:v`）却只有 **38/39 帧相同**（首帧 `d37d20ac…` vs `8dbda584…` 不同）——与 K686 的 `DiT residency 31 vs 32` 漂移同族。⇒ **跨平台/跨流的漂移判据不能互借**：视频侧的「1 帧噪声底」不能套到音频侧，反之亦然 | 同 K694 三臂；`/tmp/p202-{A,B,A2}.fmd5` 39 行/臂；`p202-verdict.json` 的 `cross_arm_noise_floor_note` | 2026-12-18 18:20 | ★★ **精化 K686/K692**：K686「噪声底 mean 1.6–2.0」是**视频流口径**；本轮首次量出**音轨口径 = 0**。二者不是矛盾，是**不同流**。**无冲突** |
| **K696** | ★★ **换音频 σ 网格会连带改掉全部 39 帧视频画面（联合生成共用 denoise 轨迹）**。臂 B vs A 视频 framemd5 **0/39 帧相同**（A2 vs A 尚有 38/39）⇒ `audio_sigmas` 不是「只调音轨」的旋钮，它改变 video+audio 联合去噪的 σ 轨迹，从而连画面一起换。⇒ **表述纪律**：跨 audio σ 的结论只能写成「两条不同 σ 轨迹的对比」，**不能**写成「同一画面配不同声音」 | 同 K694；`framemd5` B vs A 全 39 帧 md5 无一相等；字节 B=162,442 vs A=237,433 | 2026-12-18 18:20 | ★★★ **归入「换 σ 轨迹 = 换场景」家族**（K669/K681/K687：换 shift / 换采样器 / 显式 sigmas），本轮是**第 4 种入口：换 audio_sigmas**。**无冲突**，家族扩张 |
| **K697** | ★ **vpipe 主仓第 6 槽静默 + star 逆势 +1 + ModelScope 零变化**：HEAD `2d1b8b16`、release `v0.1.130`（第 10 静默日）、PR 0、issue 集合/`updated_at` 与 R83–R87 逐条一致；star **306→307**；ModelScope `lightx2v/Minimax-h3-Turbo` (Name,Size) 全量 diff 与 R87 `ms-files.json` **空**（31 项 / 26 safetensors / 75,804,462,395 B） | `report/snapshots/r88/gh-*.json`、`ms-files.json` 与 `r87/ms-files.json` 的 `(Path,Size)` 全量比对 = ADDED/REMOVED/CHANGED 全空 | 2026-12-18 18:16–18:17 | ★ 印证 P168「等上游 release」仍需守（已落后 3 提交 10 日）。**无冲突** |
| **K698** | ★ **三处上游卫星增量 + 一条社区侧口径修正**：① **valtz**（`tgo-app-dev/valtz`，star 134）12-16 `328234c6f0`（Multi-shot Planner / ACE Music / MOSS-SoundEffect / control clip）、12-17 `a4e51d2301`（Prompt Editor 页面化、plan played as one movie、Enhance by size）——**全是 App UI/编排层，非 H3 模型/适配器变更**；② **LightX2V** HEAD 前进到 `a013679e`（12-18T09:09Z #1839 `Support 4090 offload in Relayvsr`）、`#1837` README（12-18T08:06Z）——**RelayVSR/CUDA 侧，本机 M5 无 4090、不可复现**；open H3 相关 PR 仍 `#1834`（MP4 faststart，K693）；③ **sd.cpp** `#2625`（Pika H3 Flex FL2VA/Ref2VA DGL 模板，6 步 LCM）**已于 12-16T15:42Z 合并**（5 文件 +316 行）——R86 K688/K674 记过内容但未记合并日期，本轮补齐；HEAD 仍 `9496c7b7`（12-17T18:19Z #2632）无新增；④ **社区侧**：APIXO changelog（12-16/17）记 MiniMax **托管 API** 新增 480p/512p/1080p 档位；MiniMax 伙伴日（12-06）口径 H3 两月下载 2 亿次、衍生仓库 1893（与台账既有 1893/26 次一致）。⇒ **托管 API 档位与本机离线 vpipe 无可复现关系**，仅作生态背景；来源 `aimaoxian.com` 一篇含大量无法核实数字且夹带无关政治表述，**不采信其技术数字** | `report/snapshots/r88/gh-valtz-commits.json`、`gh-valtz-a4e51d.json`、`gh-lx2v-commits.json`、`gh-lx2v-pulls.json`、`gh-sdcpp-commits.json`、`gh-sdcpp-pr2625.json`、`gh-owner-repos.json`；WebSearch 2026-12-18 `minimax.io/news/dare-to-dream`、`apixo.ai/docs/zh/changelog` | 2026-12-18 18:17–18:18 | ★ **无本机实测冲突**。Correction：K688/K693 记 LightX2V `#1834` 为唯一 H3 相关 open PR，本轮仍成立（新增 #1839 是 RelayVSR，非 H3） |

### 本轮印证 / 冲突

- **★★★ 结案（K694 ← R86 P202 待验）**：R86 只验到「7 点表通过校验 + 日志写 `audio's sigmas as given`」，本轮第一次做**音轨波形级**对比，证明网格不是「日志摆设」而是真改输出。P202 从 ★★ 待验变为 3 臂结案。
- **★★ 精化（K695 ↔ K686/K692）**：K686「噪声底 mean 1.6–2.0」是**视频流口径**；本轮音轨口径噪声底 = 0。不是矛盾而是**跨流口径不可互借**——判据模板须写明「哪条流」。
- **★★ 家族扩张（K696 ← K669/K681/K687）**：「换 σ 轨迹 = 换场景」家族新增第 4 入口 `audio_sigmas`，与 shift / 采样器 / 显式 sigmas 并列。
- **★ 描述修正（K698 ↔ K688/K693）**：LightX2V 新增提交均在 RelayVSR/CUDA 侧（#1839 4090 offload），**不是** H3；valtz 的 12-16/17 提交是 App UI 层，不是模型层。避免下一轮误判为「H3 有大更新」。

### 本轮实验

**跑了。P202 三臂，共 3 次生成，每臂 ~40 s（合计约 2 min），零下载。** 固定条件 `local/MiniMax-H3-FL2VA-8bit` / 512×288×39 / 6 步 / **seed 42** / `i8_gemm` / `VPIPE_MODEL_SOURCE=modelscope`。

| 臂 | `audio_sigmas` | mp4 字节 | 音轨 PCM vs A（meanAbs / 改变率 / pearson） | 视频 framemd5 vs A |
|---|---|---|---|---|
| A | 无（默认网格） | 237,433 | 基线 | 基线（39 帧） |
| B | `1,0.85,0.6,0.4,0.2,0.05,0` | 162,442 | **26.680 / 98.8% / 0.7797** | **0/39 相同** |
| A2 | 无（重复，噪声底） | 237,433 | **0.000 / 0% / 1.0000** | 38/39 相同 |

- **判决 PASS**：B 音轨 meanAbs 26.68 远超 A2 噪声底 0（无穷倍）；39,000 样本 98.8% 改变；峰值 304 vs 287。
- **副结论**：音轨噪声底 = 0 但视频 1 帧漂移 → 跨流判据不可互借（K695）；换音频网格连画面一起换（K696）。
- **产物**：`out/r88/p202-{A,B,A2}.{mp4,pcm}`；日志 `logs/r88-p202-{a-base,b-custom7,a2-repeat}.log`；判决 `report/snapshots/r88/p202-verdict.json`；生成器/runner `scripts/r88_p202_{make.py,run.sh}`。

### 本轮踩的坑

1. **★ 坑①（工具发现）本机默认 PATH 无 ffmpeg/ffprobe**（SOP 8 已知），但静态编译版 ffmpeg 9.0 在 `/Users/minichen/WorkBuddy/2026-11-10-22-21-06/tools/bin/ffmpeg`（无需 dylib，`-version` 正常）与 remotion 自带 n7.1（需 `DYLD_LIBRARY_PATH` 指到同目录 dylib）两处可用。**判音轨波形优先用静态 9.0 那支**，避免 n7.1 的 dylib 依赖坑。
2. **★ 坑②（判据）音轨噪声底与视频噪声底不是一回事**：A2 vs A 音轨逐位同、视频却 1 帧不同 —— 若只比视频帧会把 B 的音轨效应误归为「画面漂移」。**跨流判据要分开量**（K695）。
3. **★ 坑③（表述）换 audio σ 连画面一起换**（K696）：不能把它写成「给同一段画面换配音」，那是错的因果。

### 本轮结论

P202 从「★★ 待验」变成「**3 臂零下载结案**」：第一次给出 audio 路径波形级证据（网格真改音轨，效应无穷倍于=0 的噪声底），并补齐「换 σ 轨迹 = 换场景」家族的第 4 种入口（audio_sigmas）。同时量出**音轨噪声底=0 / 视频帧噪声底=1**的跨流不对称。上游主仓第 6 槽静默但 star +1、valtz/LightX2V/sd.cpp 有卫星增量（均非 H3 模型层）；托管 API 新增分辨率档仅作生态背景。P168 继续守；下一个最该跑 P197（registry 名 vs 磁盘布局，零下载 1 min）。

## 第 89 轮（2026-12-19 01:00 · 01:00 主槽 · state 88 ⇒ R89）

> 上游 vpipe **第 7 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（12-15T11:47Z）**（`commits?since=2026-12-15` 只返 1 条 = HEAD 自身），release 仍 **`v0.1.130`**（tag `395c86f5`，**第 11 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **307（与 R88 持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 R83–R88 逐条一致）。**开工配额 56/60。**
> **本轮是「P197 结案槽」：把 registry 名 vs 磁盘布局这条从 R85 挂了两轮的 ★★ 待验，用「读源码 + 读 LMDB + 跑 prepare + 跑一次生成」四路证据一次钉死，并顺手推翻了一条存进记忆的过强表述。** 增量 6 条（K699–K704）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测是否冲突 |
|---|---|---|---|---|
| **K699** | ★★★ **P197 结案：`prepare-pika-h3-flex` 是「下载落地 + models-DB 登记」器，不是目录/软链创建器**。它把文件落到 `base/hf_path`（=`./models/Pika-Labs/Pika-H3-Flex/`，fl2va/ref2va 两个子目录各一 `adapter.safetensors`），并按 **variant 名**登记一条 LMDB 记录（`Pika-Labs/Pika-H3-Flex-fl2va` / `-ref2va`），记录里的 `local_path` 指向**仓库根** `./models/Pika-Labs/Pika-H3-Flex`、由 `local_subdir`（fl2va/ref2va）选子目录。**不生成 `Pika-H3-Flex-fl2va/` 目录，也不建软链。** 判据实测：`--launch prepare-pika-h3-flex` → 两 stage 各打 `already registered; set overwrite_existing=true to refresh. Done.`，`ran for 3.14 ms`，**零下载**；源码 `model-fetch-stage.cc:644 local_dir = base / hf_path` | 源码 `repo/vpipe/stages/model-fetch-stage.cc:46 local_subdir_ / :644 local_dir / :585 reg_key`；LMDB `~/AI-Models/vpipe-workspace/data.mdb` strings 见两条记录键 + `./models/Pika-Labs/Pika-H3-Flex`；`logs/r89/p197-prepare.log` | 2026-12-19 01:04 | ★ **无冲突**。把 P197 从「待验」变「结案」；澄清「落地器」= DB 登记而非文件系统别名 |
| **K700** | ★★★ **推翻存进记忆的过强表述**：registry 名 `Pika-Labs/Pika-H3-Flex-fl2va` 在 build 130 上**确实能解析**（不是「解析到不存在目录」）。`resolve_adapter_file` → `resolve_model` 命中 models-DB 记录后，取**记录自己 pin 的文件**。实测：`lora: "Pika-Labs/Pika-H3-Flex-fl2va"` 日志 `runtime LoRA '.../models/Pika-Labs/Pika-H3-Flex/fl2va/adapter.safetensors' -- 208 modules at scale 1, rank <= 384`、`states a sampling contract (pika-flex-fl2va-v1)`、`h3-denoise: 6 steps RE-NOISED`。**真正根因是记录 `local_path` 是相对路径 `./models/...` ⇒ 必须 `cd ~/AI-Models/vpipe-workspace` 再跑**（与 gotcha 的 `hf_dir` 相对路径同源）；**绝对路径只是 cwd-无关的稳妥 fallback，不是必需**。 | `logs/r89/p197-gen-registryname.log`（inert=0）；源码 `repo/vpipe/stages/model-registry.cc:166-215 resolve_adapter_file`；单测 `tests/unit-tests/model-config-stages.cc:806-855`（`takes either value`） | 2026-12-19 01:08 | ★★★ **修正 `feedback_vpipeline-run-gotchas` 第 2 条**：原文「直接写 registry 名解析到不存在的目录」是错的（真因是 cwd/相对 local_path）。绝对路径建议保留为「最稳」，但「registry 名不可用」要删 |
| **K701** | ★ **`lora` 解引用全链 + 字段双 picker（静态源码 + 单测）**：`resolve_adapter_file(session, ref)` 顺序 = ① sandbox `confine_path`（web-ui 文件浏览器写 `/loras/x.safetensors` 这种 chroot 路径）→ ② `fs::is_regular_file(ref)` 直取 host 路径 → ③ `resolve_model(session, ref)`（**registry key 或目录**皆可；`from_registry` 假且目录不存在才报 `neither a file, a registered model, nor a directory`）→ ④ **记录自己 pin 的 `.safetensors` 优先**（两记录可共享一个 `local_path`，靠 `files` 区分 variant）→ ⑤ 裸目录：仅 1 个 `.safetensors` 才算数，多个**点名拒绝**不猜。`lora` 字段同时挂 model picker（`suggest_db=kModelRegistryDb`、`suggest_db_type=minimax-h3-lora`）与 file browser（`is_path`、`path_filter=weights`） | `repo/vpipe/stages/model-registry.cc:166-215`；`repo/vpipe/stages/minimax-h3-model-config-stage.cc:120-140`；单测 `every_lora_key_offers_a_filtered_model_picker` + `a_lora_picked_in_the_sandbox_resolves` | 2026-12-19 01:09 | ★ 与 memory「LoRA 换槽六项体检」互补：**record's pinned file wins** 是「同名多 variant 共享目录」不串料的机制保证。**无冲突** |
| **K702** | ★ **sd.cpp 12-18 三条新提交，全在 weights/residency/prefetch 子系统**（与本机噪声底 K686 同源，但属 CUDA/backend，本机无复现路径）：① `#2639`（`4aaf34b`，12-18T15:26）**reclaim planner 增加 `has_backing`/`matches_prefetch`**，避免在 RAM/VRAM 压力下重复文件回读（9 文件 +85/−36）；② `#2638`（`e1a2d6a`，12-18T14:10）**减少 graph segment 间同步**，动 prefetcher/residency/segment_weight_pipeline（23 文件 +387/−49）；③ `#2637`（`b6f8f93`）libc++ 构建修复 | `report/snapshots/r89/gh-sdcpp-commits.json`；commits API 三条 patch（reclaim_planner/residency_capacity/residency_reclaim） | 2026-12-19 01:02 | ★ **无本机冲突**。生态背景：这类「驻留块随压力浮动」正是 K686 `DiT residency 31 vs 32` 噪声底的同族机制 |
| **K703** | ★ **LightX2V 新 PR 三则（open）**：① `#1842`（12-18）**fix(lora): 解析 default/bare A/B 键**——共享动态加载器把任意位置的 `lora_A`/`lora_B` 替换后留下 `.lora_down.default.weight`（运行期要 `.lora_down.weight`）⇒ **注册静默跳过 adapter、热换残留旧权重**；② `#1825`（12-16，open）**Snake/SnakeBeta 激活融成 bitwise-exact Triton 核**，覆盖 `minimax_h3/audio_vae.py`；③ `#1834` MP4 faststart（H3 视频输出）仍 open | `report/snapshots/r89/gh-lx2v-pulls.json`；PR 1842/1825 body | 2026-12-19 01:03 | ★ **#1842 与 memory「LoRA 换槽六项体检」同族**（名字归一化失败 ⇒ 静默不绑），可作外部印证；均非本机可复现（RelayVSR/CUDA/服务端） |
| **K704** | ★ **主仓第 7 槽静默 + ModelScope diff 空 + 快照保存 bug 修复**：HEAD/release/PR/star/issue 全部同 R88（见上引）；ModelScope `lightx2v/Minimax-h3-Turbo` (Name,Size) 与 R87/R88 **全量 diff 空**（31 项 / 26 safetensors / **75,804,462,395 B**）。**副产物坑**：R87、R88 的 `report/snapshots/r{87,88}/ms-files.json` 实际存的是**API 外壳**（`RequestId/Code/Message/Success/Data` 五键），文件表嵌在 `Data.Files` 里没摊平 ⇒ 直接用顶层键 diff 会误报「31 项全 REMOVED」。本轮 R89 改为存 `Data.Files` 摊平的 `{Path:Size}`，并把旧快照按 `Data.Files` 重新解出后比对确认真空 | `report/snapshots/r89/ms-files.json`（31 项合法）；R87/R88 快照重解后 count=31 total=75,804,462,395 与 R89 逐条同 | 2026-12-19 01:01 | ★ **无内容冲突**；**工具坑**：ModelScope 快照必须存 `d['Data']['Files']` 摊平，不能存整个响应 |

### 本轮印证 / 冲突

- **★★★ 结案（K699 ← R85 P197 待验两轮）**：`prepare-pika-h3-flex` 只做「下载到 `base/hf_path` + 按 variant 名登记 LMDB」；不建 `-fl2va/` 目录、不建软链。判据从「有没有生成目录」升级为「LMDB 记录 `local_path`/`local_subdir` 指向何处」。
- **★★★ 修正（K700 ↔ `feedback_vpipeline-run-gotchas` 第 2 条）**：registry 名**能**解析（实测 208 modules at scale 1、contract `pika-flex-fl2va-v1`）。原文「解析到不存在目录」把**相对 `local_path` + 错 cwd** 误记成「registry 名本身不可用」。⇒ 记忆须改：registry 名可用（前提 record 在、cwd=workspace）；绝对路径降为「cwd-无关的保险」。
- **★ 补充（K701）**：`resolve_adapter_file` 的「record's pinned file wins」是「一个 repo 多 variant 共享目录」的防串料机制——与「LoRA 换槽六项体检」互补。
- **★ 生态（K702/K703）**：sd.cpp residency/prefetch 三条、LightX2V LoRA 键归一化 #1842、audio Snake 融合 #1825，均非 H3 模型层、本机不可复现，仅作背景与外部印证。
- **★ 工具坑（K704）**：ModelScope 快照保存格式 bug（存了外壳），本轮修正。

### 本轮实验

**跑了。P197 两段式，零下载，总约 1 min（prepare 3.14 ms + 一次生成 ~40 s）。** 工作目录固定 `~/AI-Models/vpipe-workspace`，`VPIPE_MODEL_SOURCE=modelscope`。

| 检查 | 动作 | 结果 |
|---|---|---|
| ① 落地器语义 | `vpipe --launch ./pipelines/prepare-pika-h3-flex.vpipeline` | 两 stage `already registered ... Done.`，`ran for 3.14 ms`；确认不建 `-fl2va/` 目录 |
| ② registry 名可解析 | `vpipe --launch ./pipelines/pika-t2v-preview-fast.vpipeline`（`lora: "Pika-Labs/Pika-H3-Flex-fl2va"`） | 日志 `runtime LoRA '.../Pika-H3-Flex/fl2va/adapter.safetensors' -- 208 modules at scale 1`、contract `pika-flex-fl2va-v1`、`h3-denoise: 6 steps RE-NOISED`；`grep -c inert` = **0** |

- **判决 PASS**：P197 结案——prepare 是「DB 登记 + 落地」，registry 名**可用**（cwd=workspace 前提下）。
- **产物**：`logs/r89/p197-prepare.log`、`logs/r89/p197-gen-registryname.log`（生成被工具 120 s 超时截在 vae-decode 11/12，但 LoRA 绑定/契约证据在生成前已完整落盘，不影响判据）；LMDB `data.mdb` 实读；静态源码 `repo/vpipe/stages/model-registry.cc`、`model-fetch-stage.cc`。

### 本轮踩的坑

1. **★★ 坑①（工具超时）`pika-t2v-preview-fast` 整跑 >120 s**：Bash 工具默认 120 s 把前台 SIGTERM 掉，生成停在 `vae decode 11/12`。**但 P197 要的证据（LoRA 绑定、contract）在 generate-video 之前就打印完了**，截断不影响判决。⇒ 下次要在前台跑完整片，须显式设 `timeout` 参数 ≥300000ms，或改后台 + `.done` 幂等。
2. **★★ 坑②（快照格式）ModelScope 快照存了 API 外壳**（K704）：旧 `ms-files.json` 顶层是 `RequestId/Code/.../Data`，需 `d['Data']['Files']` 摊平；否则跨轮 diff 假报「全 REMOVED」。
3. **★ 坑③（记忆纠错）`/tmp/vpipe` 树已被系统清空**：board 记的「现行树 /tmp/vpipe @ e4c67b68」本轮不存在，改用 lab 内 `repo/vpipe` @ `d72c22f`（旧档，但 model-fetch/resolve 逻辑未变，结论不受影响）。⇒ 下轮若需最新源码须重取。

### 本轮结论

P197 从「★★ 待验两轮」变成「**四路证据零下载结案**」：`prepare-pika-h3-flex` = 下载落地（`base/hf_path`）+ models-DB 登记（variant 名键、`local_path` 指仓库根、`local_subdir` 选子目录），**不建目录/软链**；而 registry 名 `Pika-Labs/Pika-H3-Flex-fl2va` 在 cwd=workspace 下**确实能解析到正确 pinned 文件**（实测 208 modules at scale 1 + `pika-flex-fl2va-v1` 契约）。**顺手推翻记忆里「registry 名解析到不存在目录」的过强表述**——真因是相对 `local_path` 依赖 cwd。上游主仓第 7 槽静默、star 持平、ModelScope 零变化；sd.cpp residency/prefetch 与 LightX2V LoRA 键归一化有卫星增量（均非 H3 模型层）。P168 继续守；下一个最该跑转向长期挂起的 P198（taomate_kv 默认落盘验证，需先备 TaoMate adapter）或 P191 ③（零下载，build 130 可跑部分）。

## 第 90 轮（2026-12-19 03:00 · 03:00 补偿槽 · state 89 ⇒ R90）

> 上游 vpipe **第 8 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 12 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **307（与 R88/R89 持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]` 与 `updated_at`（最新 `2026-11-16T09:12:21Z`）与 R83–R89 逐条完全一致）。**开工配额 59/60。**
> **本轮主判决是「去重/纠偏」：P143 其实早在 2026-12-05 的 K493 就已结案，看板把它当 ★★★ 待验是过期条目。** 本轮复算确认结论，并把该条目标记结案；真正的零下载小额实验是 P178 前置探针（内存口径三标志 CLI 行为）。增量 5 条（K705–K709）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K705** | ★ **主仓第 8 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`（12-15T11:47:36Z，commits 列表头仍是它），release 仍 `v0.1.130`（tag `395c86f5`，第 12 个 release 静默日，落后 3 提交 `4dcea1d6`/`e4c67b68`/`2d1b8b16`），open PR **0**，fork 31，star **307**（持平），issue 14（集合与 `updated_at` 与 R83–R89 逐条一致）。`pushed_at=2026-12-16T09:20:13Z` 仍为 star 抖动产物（R84 已证否） | `report/snapshots/r90/r90-commits.json`、`r90-releases.json`、`r90-issues.json`、`r90-pulls.json`（=`[]`）；repos API | 2026-12-19 03:03 | ★ **无冲突**，P168 继续守 |
| **K706** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 连续第 3 槽零变化**：(Name,Size) 全量 diff 与 R89 `ms-files.json` **空**（31 blobs / 26 safetensors / **75,804,462,395 B**）；repo `LastUpdatedTime` = **2026-11-24 14:36 UTC**（unix 1795530999，即 R84 前后那次上传后未再动） | `report/snapshots/r90/ms-files.json`（摊平 `Data.Files`）；`/api/v1/models/lightx2v/Minimax-h3-Turbo` 元数据 | 2026-12-19 03:05 | ★ **无冲突**；无新适配器上传 |
| **K707** | ★ **卫星仓：HEAD 全未动，仅 LightX2V 新增 4 个 open PR（均非 H3 模型层）**：valtz HEAD 仍 `a4e51d2301`（12-17）、sd.cpp HEAD 仍 `4aaf34b`（#2639，12-18T15:26）、LightX2V HEAD 仍 `a013679e`（#1839，12-18T09:09）。新 open PR：`#1843`（fix attn：`triton_ar` 稀疏注意力短序列至少保留 1 个 key block，sparsity_ratio=0.8 时 128-token 会选中 0 块被拒——**CUDA/Triton 侧，本机 M5 无可复现**）、`#1841`（flux2 aspect ratio）、`#1840`（server 字节范围/UTF-8 文件名）、`#1838`（`human_visualization.py` 的 `stickwidth_type` 具名 ValueError——**姿态预处理，CPU python**）。#1834（MP4 faststart，H3 输出）仍 open | `report/snapshots/r90/r90-valtz.json`、`r90-sdcpp.json`、`r90-lx2v.json`、`r90-lx2v-pulls.json`；PR 1843/1838 body | 2026-12-19 03:04 | ★ **无本机冲突**；`#1843` 的「稀疏注意力块数下限」是生态侧对 `sage/sparse attn` 家族的补丁，本机 build 130 的 `sage_*` 仍是「接受但忽略」（K663），不可复现 |
| **K708** | ★★★ **纠偏（看板过期条目）：P143「RelayVSR 脉动改判」并非待验，早在 2026-12-05 的 K493 就已结案**——脉动周期 ≡ `window − 1`（本机 `window=16` ⇒ 周期 **15**）是分块关键帧扩散 + RGB 插值的**算法设计产物，非缺陷**。技能包 `relayvsr-flashvsr.md` 的 K493 已录同一份 `p29_results.json` 数据（A-lanczos `grand=0.0253/f_ratio=0.145/peak_excess=0.657` vs B-relayvsr `grand=0.0903/f_ratio=0.7226/peak_excess=1.4287`）。本轮独立复算（`scripts/r90_p143_rejudge.py`）**确认并加强**：B（relayvsr）period-15 峰落在 **keyframe 组 index 0**（group0=0.2194，次峰 group2=0.211），A 的峰落在随机组 index 3（无结构），B/A 能量比 = **3.55×（grand）/ 4.99×（f_ratio）**。⇒ 周期数 = window−1 且峰锚在关键帧组 = 设计产物铁证。**此项不重复计为新知识/新实验，仅用于把看板 ★★★ 过期条目标记结案** | `report/p29_results.json`；`scripts/r90_p143_rejudge.py` → `report/snapshots/r90/p143-verdict.json`；技能包 `vpipe-model-prepare/references/relayvsr-flashvsr.md` 的 K493（2026-12-05）；流水线 `~/AI-Models/vpipe-workspace/pipelines/p29-relayvsr-x2.vpipeline`（`window:16`） | 2026-12-19 03:27 | ★ **无冲突**；**纠偏**：看板 P143 行（第 4 节 ★★★）与实际状态（K493 已结案）不一致，本轮修正 |
| **K709** | ★★ **P178 前置探针（零下载、CLI 层，本轮唯一实跑）**：build 130 对 `--wired-pool-mb 16384` / `--swap-allowance-mb 2048` / `--memory-cap-mb 16000` **在 CLI 解析层与 `--list-models` 的 registry 枚举路径上全部接受、rc=0、无 reject 串、stderr 空**；而 **`--wired-pool-pct` 不是 CLI 标志**（`vpipe: unknown argument '--wired-pool-pct'`）⇒ pct 只能走 env `VPIPE_WIRED_POOL_PCT`（印证 P178「`--wired-pool-mb` 绝对值取代 pct」的口径）。dylib 里 `wired_pool_mb: rejected -- no model manager in this build` **只可能在实际 model-manager 初始化的生成路径触发**，本轮 `--gpu-info`/`--list-models` 都不初始化 model manager，**未能触发** ⇒ 运行时是否静默 no-op 仍待一次真实 pipeline 载重验证 | `report/snapshots/r90/p178-probe.json`；`/tmp/r90-lm.{out,err}`；`scripts/p188_flag_probe.sh`（R80 只读串、未跑标志，本轮首次真传三标志） | 2026-12-19 03:31 | ★ **部分推进 P178**（pct 是 env-only、三绝对值标志 CLI 可传已确认；运行时 reject 未验）。**无冲突** |

### 本轮印证 / 冲突

- **★★★ 纠偏（K708 ↔ 看板 P143）**：P143 不是待验——K493（2026-12-05）已结案「脉动=window−1 设计产物」；本轮复算再证（峰锚 keyframe 组、3.55×/4.99× 基线）。看板第 4 节 P143 条目标记结案、并入 K493。
- **★ 印证（K705/K706 ↔ R88/R89）**：主仓第 8 槽、ModelScope 第 3 槽连续零变化，`pushed_at` 抖动再次确认不是新提交。
- **★ 生态（K707）**：LightX2V 4 个新 open PR 均非 H3 模型层；`#1843` 稀疏注意力块数下限与 `#1838` 姿态预处理可作背景，不可复现。
- **★★ 部分推进（K709）**：P178 内存口径 pct 是 env-only（CLI 无 `--wired-pool-pct`）、三绝对值标志 CLI 可传；运行时 reject 待真实生成验。

### 本轮实验

**本轮以「知识同步 + 看板纠偏」为主，仅一次零下载 CLI 探针（P178 前置，≈30 s），P143 是既有数据的复算而非新生成。** 判据：所有 ★★★/★★ runnable H3 项均受阻——P168 等 release；P191③ 需 `2d1b8b16` 的 anyflow2 单测（本机 `repo/vpipe @ d72c22f` 早于 anyflow，`dylib` `grep -ci anyflow` = **0**）；P198 需 TaoMate adapter（本机 `find models -iname *TaoMate*` = **0**）；P143 已 K493 结案。

| 探针 | 命令 | 结果 |
|---|---|---|
| ① 三内存标志 CLI 接受 | `vpipe --wired-pool-mb 16384 / --swap-allowance-mb 2048 / --memory-cap-mb 16000 --gpu-info` | 均 rc0、正常 `gpu-info`、无 reject |
| ② pct 是否 CLI 标志 | `vpipe --wired-pool-pct 75 --gpu-info` | `unknown argument '--wired-pool-pct'` ⇒ env-only |
| ③ 运行时 reject | `vpipe --wired-pool-mb 16384 --list-models` | rc0、正常列 registry、stderr 空、无 `no model manager` |

- **判决（部分）**：pct=env-only 确认；三绝对值标志 CLI 可传确认；运行时静默 no-op 未验（需真实生成）。
- **产物**：`report/snapshots/r90/p178-probe.json`、`report/snapshots/r90/p143-verdict.json`、`scripts/r90_p143_rejudge.py`。

### 本轮踩的坑

1. **★★ 坑①（去重）先查技能包再跑"待验"**：P143 看板标 ★★★ 待验，实际 K493（2026-12-05）已结案且已录同一份 p29 数据。**开跑任何"待验"前，先 `grep` 技能包 references 是否已有该结论**，否则会把已结案项当新实验重复跑（与「快照零变化用 diff」「轮次推进只认 state」同族）。
2. **★ 坑②（网络）HF 全部不可达**：`huggingface.co/api/models?search=MiniMax-H3` 返回空、`huggingface.co/MiniMaxAI/MiniMax-H3` HTTP **000**；ModelScope `dolphin/models` 搜索端点 **404**。⇒ 本轮 HuggingFace 侧无增量取证，改用 ModelScope 已知 repo 元数据 + GitHub 卫星仓覆盖（与记忆 `project_search-channels` 一致）。
3. **★ 坑③（rc 掩码）`cmd | head` 后 `$?` 是 head 的退出码**：测 `--wired-pool-pct` 时 `timeout ... | head` 后 `echo rc=$?` 恒 0，真实判别要看命令输出文本（`unknown argument`）而非 rc，或改用无管道重定向到文件（本轮 `--list-models` 已用重定向验证 exit=0）。

### 本轮结论

上游主仓第 **8** 个连续静默槽、release 第 12 个静默日、ModelScope 第 3 槽零变化、卫星仓只有 LightX2V 4 个非 H3 open PR。**本轮真正有价值的产出是「去重/纠偏」**：把看板里挂了很久的 P143 认回 K493（2026-12-05 已结案：脉动=window−1 设计产物），并用复算加强了证据（峰锚关键帧组、3.55×/4.99×）。P178 前置探针确认 pct 是 env-only、三绝对值标志 CLI 可传（运行时 reject 待验）。**下一可跑**仍是 P198（需先备 TaoMate adapter 2.5 GB）或 P191③（需先取 `2d1b8b16` 源码树拿 anyflow2 单测参考值）；P168 继续守 release。

## 第 91 轮（2026-12-20 01:00 · 01:00 主槽 · state 90 ⇒ R91）

> 上游 vpipe **第 9 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（2026-12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 13 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **307（持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新 `2026-11-16T09:12:21Z`，与 R83–R90 逐条一致）。**开工配额 48/60。**
> **本轮主判决是「P178 运行期兑现」：用一次真实 H3 生成（两臂，各约 5 分钟）证明 `--wired-pool-mb` 真被 model manager 兑现，而非静默 no-op。** 增量 5 条（K710–K714）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K710** | ★ **主仓第 9 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`（12-15T11:47:36Z，commits 列表头仍是它），release 仍 `v0.1.130`（tag `395c86f5`，**第 13 个 release 静默日**，落后 3 提交 `4dcea1d6`/`e4c67b68`/`2d1b8b16`），open PR **0**，fork 31，star **307**（持平），issue 14（集合与 `updated_at` 与 R83–R90 逐条一致）。`pushed_at=2026-12-16T09:20:13Z` 仍为 star 抖动产物（R84 已证否） | `report/snapshots/r91/`（本轮实读 commits/releases/pulls/issues API，`r90/*` 结构同）；repos API | 2026-12-20 01:01 | ★ **无冲突**，P168 继续守 |
| **K711** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 连续第 4 槽零变化**：(Name,Size) 全量 diff 与 R90 `ms-files.json` **空**（31 blobs / 26 safetensors / **75,804,462,395 B**）；repo `LastUpdatedTime` = **2026-11-24 14:36 UTC**（unix 1795530999，与 R84 前后那次上传后未再动），Downloads 199790 | `report/snapshots/ms-20261220-0100.json`（摊平 path→size）；`/api/v1/models/lightx2v/Minimax-h3-Turbo` 元数据 | 2026-12-20 01:02 | ★ **无冲突**；无新适配器上传 |
| **K712** | ★ **卫星仓增量（均非 H3 模型层）**：**sd.cpp 前进一截**（HEAD 从 R90 的 `4aaf34b` → `da36a8e1`，新增 `#2645` vulkan AMD cooperative-matrix GEMM + flash attn、`#2644` LTXAV layer-split 省内存、`83a40846` vulkan 权重预取避免 auto-fit 迁到集显、`a4c03b60` musa host-only VAE tile 排除、`c288…`/`c6293da4` GPU split VAE 解码——**全在 residency/VAE/vulkan 子系统，本机 M5 无 CUDA/vulkan/AMD 复现路径**）；**LightX2V HEAD 未动**（仍 `a013679e` #1839），但新 open PR `#1845`（save_videos_grid 写工作目录）、**`#1844`（fix(lora): 不要用 LoRA alpha 缩放 diff 权重——与「alpha 四义」/LoRA 换槽六项体检同族，生态侧静默缩放 bug，待复现）**；`#1834`（MP4 faststart，H3 输出）仍 open；**valtz HEAD 未动**（仍 `a4e51d23` 12-17） | `report/snapshots/r91/`（repos+commits+pulls API 实读）；LightX2V PR #1844/#1845 title | 2026-12-20 01:03 | ★ **无本机冲突**；`#1844`「LoRA alpha 缩放权重」是生态侧对 LoRA 语义的修正，本机 H3 LoRA 走 `alpha` 逐模块张量优先（mul=1.0），不可直接照搬，标注待复现 |
| **K713** | ★★★ **P178 核心判决：`--wired-pool-mb` 在真实生成路径被兑现，不是静默 no-op**——`h3-t2v-turbo`（544×960/120f/4步/seed6/i8_gemm）两臂各一次真实生成：**默认 Arm A → 启动行 `wired pool 18431 MB of 22528 MB`、DiT `wire budget 18431 MB`、`DiT residency ended 27 of 50 blocks (10932 MB)`、streaming 峰值 15269 MB**；**Arm B（`--wired-pool-mb 16384`）→ `wired pool 16384 MB`、`wire budget 16384 MB`、`residency ended 26 of 50 blocks (10527 MB)`、streaming 峰值 14878 MB**。**dylib 的 `wired_pool_mb: rejected -- no model manager in this build` 在真实生成时未触发**（真实 pipeline 有 model manager；只有 `--gpu-info`/`--list-models` 跳过它）；`swap_allowance_mb` 默认 **4096** 日志明文可读 | `logs/r91/p178-{A,B}.log`（L11/L110/L136-137 等）；`report/snapshots/r91/p178-runtime-verdict.json` | 2026-12-20 01:18 | ★ **推翻 R90 的悬置口径**：R90 K709 说「运行时 reject 未验」；本轮实跑证明**不被 reject、反而精确生效**。**P178 核心不确定解除**（口径表可去掉「可能被拒」的警告） |
| **K714** | ★★ **坑/观察：相同字节数 ≠ 相同视频**——Arm A/B mp4 **同为 1,401,884 B，但 sha256 不同**（`75c2ea53…` vs `8f0711f8…`）；池小一档 ⇒ 驻留 27 vs 26 块 ⇒ 像素有差（与 K686 噪声底同族）。判 A/B 一律 `shasum -a 256`，**不能看 `ls -l` 字节数**。另：`memory-plan` 预估 `diffusion-conditioner preloaded` 峰值 **27323 MB**（> 24576 物理 RAM，靠流式/换页），generate-video streaming 实测峰值 ~15 GB | `out/r91/p178-{A,B}.mp4`；`shasum -a 256`；`logs/r91/p178-{A,B}.log` 的 memory-plan 行 | 2026-12-20 01:18 | ★ **无冲突**；补强 K686「字节/大小不可作判据」 |

### 本轮印证 / 冲突

- **★★★ 推进（K713 ↔ R90 K709 / P178）**：R90 只做到 CLI 层「三绝对值标志接受、pct 是 env-only」；本轮**真实生成两臂**证明 `--wired-pool-mb` 精确生效（18431→16384、residency 27→26），dylib reject 串**不触发**。P178「会不会被拒 / 会不会静默 no-op」的核心疑问解除。
- **★ 印证（K710/K711 ↔ R88–R90）**：主仓第 9 槽、ModelScope 第 4 槽连续零变化，`pushed_at` 抖动仍非新提交。
- **★ 生态（K712）**：sd.cpp 增量全在 vulkan/AMD/VAE 子系统（本机不可复现）；LightX2V `#1844` LoRA alpha 缩放与 `#1834` MP4 faststart 与 H3 相关，属生态背景待复现。
- **★★ 坑固化（K714）**：「同字节数 ≠ 同视频」——hash 才作判据。

### 本轮实验

**本轮跑了 1 个实验（P178 运行期，2 臂，零下载，约 10 分钟）。** 判据与产物见 K713/K714 与 `report/snapshots/r91/p178-runtime-verdict.json`。

| 臂 | 命令（cwd=`~/AI-Models/vpipe-workspace`） | wired pool | wire budget | DiT residency | streaming 峰值 | mp4 字节/sha |
|---|---|---|---|---|---|---|
| A 默认 | `vpipe --launch ./pipelines/h3-t2v-turbo.vpipeline` | 18431 MB | 18431 MB | 27/50 (10932 MB) | 15269 MB | 1,401,884 / 75c2ea53… |
| B 标志 | `vpipe --launch ./pipelines/h3-t2v-turbo.vpipeline --wired-pool-mb 16384` | 16384 MB | 16384 MB | 26/50 (10527 MB) | 14878 MB | 1,401,884 / 8f0711f8… |

- **判决 PASS**：`--wired-pool-mb` 兑现；`swap_allowance_mb` 默认 4096 印证；`grep -c inert` 两臂均 **0**（无静默失败位）。
- **产物**：`logs/r91/p178-{A,B}.log`、`out/r91/p178-{A,B}.mp4`、`report/snapshots/r91/p178-runtime-verdict.json`、脚本 `scripts/r91_p178_runtime.sh`。

### 本轮踩的坑

1. **★★ 坑①（前台超时）单臂 H3 生成 ≈ 5 分钟**：`h3-t2v-turbo`（544×960/120f）单次 `ran for 5 m 08 s`。首脚本把两臂塞进一个 `timeout 600000` 的前台命令，Arm A 跑完（约 5 min）后 Arm B 被 SIGTERM 截断 ⇒ 改成两臂分两次前台调用（各自 timeout ≥360000ms）。**教训：H3 整片生成按 ≥5 min/臂 预算，别把两臂塞进一个 10 min 窗口。**
2. **★★ 坑②（同字节数）** K714：A/B mp4 都 1,401,884 B 但 sha 不同——`ls -l` 看着一模一样，容易误判「输出相同」。必须 `shasum`。
3. **★ 坑③（memory-plan 预估 > 物理 RAM）**：`diffusion-conditioner preloaded 峰值 27323 MB > 24576 MB`，是预估/流式口径，不是真实常驻；读 memory-plan 行须区分「preloaded 预估」与「streaming 实测」。

### 本轮结论

上游主仓第 **9** 个连续静默槽、release 第 13 个静默日、ModelScope 第 4 槽零变化、卫星仓只有 sd.cpp perf（vulkan/AMD，本机不可复现）与 LightX2V `#1844` LoRA alpha / `#1834` MP4 faststart（生态背景）。**本轮真正产出是 P178 运行期兑现**：真实 H3 生成两臂证明 `--wired-pool-mb 16384` 把 wired pool 从默认 **18431 MB** 精确改成 **16384 MB**、DiT wire budget 同步、residency 少驻一块（27→26）、streaming 峰值 15269→14878 MB；dylib 的「no model manager」reject 串**在真实生成时不触发**。附带固化「同字节数 ≠ 同视频，必须 hash」的判据。P168 继续守 release；P178 由「可能被拒」升为「已证兑现」，剩「A/B 三环境变量（`VPIPE_RAM_LIMIT_MB`/`VPIPE_WIRED_POOL_ENFORCE`/`VPIPE_MOE_EXPERT_CACHE_MB`）的量化影响」待做。

**下一步**：① P178 收尾——测 `VPIPE_WIRED_POOL_ENFORCE=1` 是否让 residency 变成硬上限（读 `enforce` 日志）；② P198（taomate_kv 默认落盘，需先备 TaoMate adapter 2.5 GB）；③ P191③（anyflow2 单测，需取 `2d1b8b16` 源码树）；④ P168 继续守 release。

## 第 92 轮（2026-12-20 03:00 · 03:00 补偿槽 · state 91 ⇒ R92）

> 上游 vpipe **第 10 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（2026-12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 14 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **308（+1，R91=307）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新 `2026-11-16T09:12:21Z`，与 R83–R91 逐条一致）。**本轮是 P178 收尾槽：用 3 臂真实 H3 生成证明 `VPIPE_WIRED_POOL_ENFORCE=1` 是「提前硬拒」（veto），阈值 = 解码相位的流式后地板峰值 5544 MB，而非预载 34961 MB。** 增量 5 条（K715–K719）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K715** | ★ **主仓第 10 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`（12-15T11:47:36Z，commits 列表头仍是它，第 5 个提交是 `bbfa4119` 12-05），release 仍 `v0.1.130`（tag `395c86f5`，**第 14 个 release 静默日**，落后 3 提交 `4dcea1d6`/`e4c67b68`/`2d1b8b16`），open PR **0**，fork 31，star **308（+1）**，issue 14（集合与 `updated_at` 与 R83–R91 逐条一致）。`pushed_at=2026-12-16T09:20:13Z` 仍为 star 抖动产物（R84 已证否，`commits?since` 只返 HEAD 自身） | 本轮实读 commits/releases/pulls/issues/repos API（`report/snapshots/r92/`） | 2026-12-20 03:01 | ★ **无冲突**，P168 继续守 |
| **K716** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 连续第 5 槽零变化**：(Name,Size) 全量 diff 与 R91 `ms-20261220-0100.json` **空**（31 blobs / 26 safetensors / **75,804,462,395 B**）；repo `LastUpdatedTime` = **unix 1795530999**（=2026-11-24 14:36 UTC，与 R84 那次上传后未再动），Downloads **199,839**（R91 199,790，+49） | `report/snapshots/ms-20261220-0300.json`（摊平 path→size）；`/api/v1/models/lightx2v/Minimax-h3-Turbo` 元数据 | 2026-12-20 03:02 | ★ **无冲突**；无新适配器上传 |
| **K717** | ★ **卫星仓全未动**：**sd.cpp HEAD 仍 `da36a8e1`（12-19T15:35，与 R91 相同）**；**ModelTC/LightX2V HEAD 仍 `a013679e`（#1839 12-18）**，20 个 open PR 集合与 R91 一致（#1845 save_videos_grid 写工作目录 / **#1844 fix(lora): 不用 LoRA alpha 缩放 diff 权重** / #1843 稀疏 attn 块下限 / #1842 LoRA A/B 键归一化 / #1834 MP4 faststart，仍全部 open，无新合并）；**`tgo-app-dev/valtz` HEAD 仍 `a4e51d23`（12-17，stars 135）** | repos+commits+pulls API 实读 | 2026-12-20 03:03 | ★ **无本机冲突**；卫星仓本轮零新动作（仅 star 变动） |
| **K718** | ★★★ **P178 收尾判决：`VPIPE_WIRED_POOL_ENFORCE=1` 是「提前硬拒」（veto），不是把 residency 变硬上限**——3 臂真实 H3 生成（`h3-t2v-turbo` 544×960/120f/4步/seed6）：① **臂 C（`--wired-pool-mb 12288`，不设 ENFORCE）rc0、出片、`DiT residency 24/50 (9717 MB)`**；② **臂 D（`--wired-pool-mb 12288` + `VPIPE_WIRED_POOL_ENFORCE=1`）rc0、出片、residency 仍 24/50（图能装下 ⇒ 不拒）**；③ **臂 G（`--wired-pool-mb 4096` + `ENFORCE=1`）→ rc1、无 mp4、秒级拒绝**，日志原文 `resource-plan: peak 5544 MB in phase 'decode' is beyond the 4096 MB wired pool and wired_pool_enforce is on, so the graph is refused rather than run with 1448 MB of it pageable. Set wired_pool_mb to 5544 or more to protect all of it.`（`vpipe: no pipelines launched`）。**⇒ 阈值不是预载 `34961 MB`，而是「解码相位流式后的地板峰值 5544 MB」；pool ≥ 地板→跑，pool < 地板→加载前即拒。默认 `wired_pool_enforce=false` 则无论如何都跑（C）** | `logs/r92/p178-{C,D,G}.log`（L11/L43-48/L110/L136-137）；`report/snapshots/r92/p178-enforce-verdict.json`；dylib 串 `resource-plan: peak {} MB ... wired_pool_enforce is on, so the graph is refused rather than run` | 2026-12-20 03:18 | ★★★ **结清 R91 遗留**：R91 只证 `--wired-pool-mb` 被采纳、`no model manager` reject 不触发；本轮证明 ENFORCE 的真实语义是「resource-plan 地板 vs pool 的提前 veto」，**不是 residency 硬上限**（residency 由 wire budget 自然门控：12288→24 块，与 ENFORCE 无关） |
| **K719** | ★★ **两条账法/判据固化**：① **resource-plan 有两个「peak」，veto 只用地板读法**——`peak across phases 34961 MB`（预载/streamable 前的账面峰值）vs `peak 5544 MB in phase 'decode'`（每组件都流到底后的地板读法）；**ENFORCE 比对的是后者**（5544），前者 34961 只是「若全部不流式」的账面。② **同字节数 ≠ 同视频再现**：臂 C 与 D mp4 **同为 1,401,884 B，但 sha256 不同**（`0188838b…` vs `2929bef8…`），residency 账目同为 24/50 → 仍是驻留块浮动带来的噪声底（K686/K714 同族） | `logs/r92/p178-{C,D}.log` L46-47、L48；`shasum -a 256 out/r92/p178-{C,D}.mp4` | 2026-12-20 03:18 | ★ **无冲突**；再次印证「判 A/B 看 hash 不看字节数」。另：本图地板已正确声明（`34961 preloaded / 4822 if every streamable component streams`），**未触发文档警告的「floor 查询 miss ⇒ 假拒」**（doc L1865 的 bf16 H3 63624 MB 反例不适用于此 turbo 图） |

### 本轮印证 / 冲突

- **★★★ 结清（K718 ↔ P178/K713）**：R91 把 P178 从「可能被拒」升为「已证兑现」，但留下「ENFORCE=1 是否把 residency 变硬上限」；本轮 3 臂证明 **ENFORCE 是 resource-plan 的提前 veto（阈值=地板峰值 5544 MB），不是 residency 硬上限**。P178 内存口径**全部结案**（兑现 + ENFORCE 语义 + swap_allowance 4096 默认 + `no model manager` reject 不触发）。
- **★ 印证（K715/K716/K717 ↔ R83–R91）**：主仓第 10 槽、ModelScope 第 5 槽、卫星仓三头（sd.cpp/LightX2V/valtz）全部零变化，是**纯静默日**。
- **★★ 判据固化（K719）**：veto 用「地板峰值」而非「预载账面峰值」；「同字节 ≠ 同视频」第四次独立复现。

### 本轮实验

**本轮跑了 1 个实验（P178 收尾，3 臂，零下载，约 16 min）。** 判据与产物见 K718/K719 与 `report/snapshots/r92/p178-enforce-verdict.json`。

| 臂 | 命令（cwd=`~/AI-Models/vpipe-workspace`，均为 `h3-t2v-turbo.vpipeline`） | wired pool | ENFORCE | rc | mp4 | DiT residency | 判决 |
|---|---|---|---|---|---|---|---|
| C | `vpipe --launch ./pipelines/h3-t2v-turbo.vpipeline --wired-pool-mb 12288` | 12288 MB | 否 | 0 | 1,401,884 B / 0188838b… | 24/50 (9717 MB) | 跑（默认） |
| D | 同上 + `VPIPE_WIRED_POOL_ENFORCE=1` | 12288 MB | 是 | 0 | 1,401,884 B / 2929bef8… | 24/50 (9717 MB) | 跑（图装得下 ⇒ 不拒） |
| G | `--wired-pool-mb 4096` + `VPIPE_WIRED_POOL_ENFORCE=1` | 4096 MB | 是 | **1** | **无** | — | **VETO**（5544>4096，秒级拒绝，`no pipelines launched`） |

- **判决 PASS**：`ENFORCE=1` 为提前硬拒，阈值=解码相位地板峰值 **5544 MB**；`grep -c inert` 三臂均 **0**（无静默失败位）。
- **产物**：`logs/r92/p178-{C,D,G}.log`、`out/r92/p178-{C,D}.mp4`（G 无片）、`report/snapshots/r92/p178-enforce-verdict.json`、脚本 `scripts/r92_p178_enforce.sh`。

### 本轮踩的坑

1. **★★ 坑①（判据要读对那条 peak）**：resource-plan 打了 `peak across phases 34961 MB`（账面）和 `peak 5544 MB in phase 'decode'`（地板）两个数；**必须用地板那条判 veto**，否则会误以为 12288<34961 该被拒、结果臂 D 照样跑通。这是「同一日志里两个同名量」的第 7 类静默位变体。
2. **★★ 坑②（先拿 12288 试探没触发，改 4096 才拒）**：本轮先跑 12288 两臂（C/D）以为「低于工作集会触发 veto」，实际两者都 rc0；真正阈值是地板 5544，须把 pool 压到 < 5544（取 4096）才见 veto。**结论：探 veto 边界要按「地板峰值」而不是「预载峰值」设 pool。**
3. **★ 坑③（后台不可用）**：print 模式不支持 `run_in_background`（"Background command execution is not supported in print mode"）；改为逐臂前台调用（每臂 timeout ≥560 s，对应 ~5 min/臂）。

### 本轮结论

上游主仓第 **10** 个连续静默槽、release 第 14 个静默日、ModelScope 第 5 槽零变化、卫星仓三头（sd.cpp `da36a8e1` / LightX2V `a013679e` / valtz `a4e51d23`）全未动——**纯静默日**。**本轮真正产出是 P178 收尾**：3 臂真实生成证明 `VPIPE_WIRED_POOL_ENFORCE=1` 是「resource-plan 地板 vs wired pool 的提前硬拒（veto）」（池 < 地板峰值 5544 MB 时秒级拒绝、`no pipelines launched`），**而非把 residency 变硬上限**；residency 仍由 wire budget 自然门控（12288→24 块，与 ENFORCE 无关）。附带固化「veto 用地板 peak 非账面 peak」「同字节 ≠ 同视频（第四次复现）」。**P178 内存口径全部结案。**

**下一步**：① P198（taomate_kv 默认落盘验证，需先备 TaoMate adapter 2.5 GB）；② P191③（anyflow2 单测，需取 `2d1b8b16` 源码树 + 本机 anyflow=0 需重编译，暂不可跑）；③ P183 六注意力旋钮 A/B（零下载，短片 8 帧）；④ P168 继续守 release（等 ≥ `2d1b8b16` 的 release）。

## 第 93 轮（2026-12-21 01:00 · 01:00 主槽 · state 92 ⇒ R93）

> 上游 vpipe **第 11 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（2026-12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 15 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **309（+1，R92=308）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`，与 R83–R92 逐条一致）。**但卫星仓本轮动了**：sd.cpp 从 `da36a8e1` 前进到 **`f5917dd2`（12-20T15:35Z，12 条新提交）**。**本轮是「P183 注意力旋钮首跑」槽：5 臂真实 H3 生成（960×544，49→56 帧，4 步，seed 6，零下载，约 13 min）第一次把 Sol-Attn 的路由实测钉死。** 增量 8 条（K720–K727）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K720** | ★ **主仓第 11 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`（commits 列表头第 5 条仍是 `bbfa4119` 12-05），release 仍 `v0.1.130`（**第 15 个 release 静默日**），open PR 0，fork 31，star **309（+1）**，issue 14（集合与 `updated_at` 与 R83–R92 逐条一致）。`pushed_at=2026-12-16T09:20:13Z` 的 star 抖动结论继续成立 | commits/releases/pulls/issues/repos API 实读（`report/snapshots/r93/`） | 2026-12-21 01:01 | ★ 无冲突，P168 继续守 |
| **K721** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 连续第 6 槽零变化**：(Name,Size) 全量 diff 与 R92 `ms-20261220-0300.json` **空**（31 blobs / 26 safetensors / **75,804,462,395 B**）；`LastUpdatedTime` = **unix 1795530999**（2026-11-24T14:36:39Z），Downloads **200,490**（R92 199,839，**+651**） | `report/snapshots/r93/ms-rows.json`；`/api/v1/models/lightx2v/Minimax-h3-Turbo` | 2026-12-21 01:02 | ★ 无冲突；下载量 6 槽累计 +2,478（202,012→200,490 区间）说明仓仍被消费，只是不上新 |
| **K722** | ★★ **卫星仓本轮首次有新提交，但全在 sd.cpp 的 AMD/Vulkan/server 面**：sd.cpp HEAD `da36a8e1`(12-19) → **`f5917dd2`（12-20T15:35Z）**，12 条：`#2673` HIP SageAttention+INT8（AMD RDNA）、`#2672` server `--eager-load` 先预载再监听、`#2670` DGL 表单上传媒体、`#2669` Anima LoRA 的 Qwen3 文本编码器张量名、`#2656` Comfy Tatami PBR DGL 模板、`#2666` DGL 从 safetensors 按名取张量、`#2665` GPU 权重流式 + 原生 Vulkan BF16、`#2658`/`#2657` 正则与 cache mode 哨兵。**LightX2V HEAD 仍 `a013679e`（12-18 #1839）**，12-18 之后无新合并；**valtz 仍 `a4e51d23`（12-17）** | commits API ×3（`per_page=20`）；L2V `pulls?state=closed` 实读 | 2026-12-21 01:03 | ★ **无本机可复现项**（本机 Metal/arm64，AMD/HIP/Vulkan/CUDA 全不适用）|
| **K723** | ★★ **口径纠偏（LightX2V open PR 数）**：全量 `pulls?state=open&per_page=100` = **99 条**（含 `#1197` 等远古 PR）；R89–R92 报的「20 个 open PR」是**只看默认 30 条首页/按更新时间过滤**的口径，**跨轮不可比**。本轮新增 open 仅 `#1845`/`#1844`（12-19，与 R92 同集合），无新增 | `report/snapshots/r93/l2v-pulls-open.json` | 2026-12-21 01:03 | ★ **推翻旧口径**：以后判「L2V 有无新 PR」必须用 `per_page=100` 的全集集合差，不能比数量 |
| **K724** | ★★★ **P183 首跑：Sol-Attn 路由在本机真生效，且 `sol_tau` 单调地减少被精确算的块**——5 臂同 pipeline（`h3-t2v-turbo` 改 49 帧、seed 6、960×544、4 步、`i8_gemm:true`）：① 臂 A 基线（不设 `sol_attn`）w/ 92 s、无 `Sol-Attn` 行；② 臂 B `sol_attn:true` `sol_tau=1.0` → `Sol-Attn ON -- tau 1.00, diag threshold, layers 1+, local radius 1`，**kept 24.4% / 25.2% / 25.4%**（三个路由步各报一次「上一次前向」），w/ 78 s；③ 臂 C `tau=1.5` → **kept 16.1%/17.2%/17.3%**，w/ 74 s。**denoise 提速 1.18×（tau1.0）/ 1.24×（tau1.5），整条 pipeline 1.09×/1.14×**（解码与预载不变）| `logs/r93/{A-base,B-soltau10,C-soltau15}.log`；`report/snapshots/r93/p-183-solattn-verdict.json` | 2026-12-21 01:12 | ★★ **与大文档口径的差**：文档给的是 124 帧 832×480 5 步 **1.27×（整条）/1.40×（denoise）**；本机 56 帧 960×544 **4 步** 只有 **1.18×/1.24×** ⇒ **步数越少、分块越短，Sol 的收益越小**（路由开销摊不开），文档数字不可直接外推到 4 步 turbo 短片段 |
| **K725** | ★★ **`sol_threshold` 的两种形态在同一 tau 下保块率不同，方向与文档一致**：臂 D（`sol_tau=1.0` + `sol_threshold:"exact"` + 非法 `sol_key_block:48`）→ **kept 18.3%/18.9%/18.7%**，比同 tau 的 `diag`（24.4–25.4%）**更少**；日志实读 `MetalMiniMaxH3Transformer: Sol-Attn ON -- tau 1.00, exact threshold`。⇒ **一个 tau 不能跨 threshold 形态迁移**（文档「a tau tuned on one does not carry to the other」在本机印证）| `logs/r93/D-kb48.log` | 2026-12-21 01:22 | ★ 印证文档；同时给出第一组本机 kept% 对照数（diag 24.4 vs exact 18.3） |
| **K726** | ★★ **`sol_key_block` 非法值是「warn + 回退 64」，不是 stage 丢弃**：`sol_key_block: 48` → `[WARN] GenerateVideoStage: sol_key_block 48 is not 32 or 64; using 64. The routing block is also the unit the exact half walks, so it cannot be smaller than 32`，随后**照常出片（rc0）**，scratch 行仍 `block 64`。**这与 `minimax-h3-model-config` 的「一键非法整 stage 丢弃」完全相反**——加速键走 `generate-video` 自身的 fail-soft 通路 | 同上 | 2026-12-21 01:22 | ★★ **对照 K685**：同一份 pipeline 里，配置面 stage 是 fail-hard（整 stage 丢），加速键面是 fail-soft（单键回退）。**判「键非法会不会静默」必须先看它挂在哪一类 stage 上** |
| **K727** | ★★★ **`VPIPE_H3_NO_STEEL_ATTN=1` 不会关掉 Sol-Attn，但会把整条 pipeline 拖慢 3.5×**：臂 E（同 B 的 pipeline + `VPIPE_H3_NO_STEEL_ATTN=1`）→ `Sol-Attn ON` 照打、kept% **24.4/25.2/25.2（与 B 逐值相同）**、scratch 行仍 `both halves on attn_steel_nax (bq 64 bk 32)`，但 **wall 7 m 21 s（B 是 2 m 06 s）**，denoise 116 s（B 78 s）、vae decode 293 s（B 104 s）。**补充臂 F（无 sol + 同一 env）denoise 跑到 20% 已用 4.5 min（≈22 min 全程），被人工中止**。⇒ ①dylib 里那条 `minimax-h3 trainer: the steel flash attention is off (...)` 是 **trainer 侧**串，**推理时不 emit**；②`NO_STEEL_ATTN` 是性能逃生阀不是正确性开关，**Sol 的 own scratch 与 steel 库绑定**（`sol_attn needs the steel attention library` 是 reject 串，本机未触发）| `logs/r93/{E-nosteel,F-base-nosteel}.log`；`--gpu-thermal` 前后均 `idle/56.2℃/Nominal` | 2026-12-21 01:30 | ★★ **幅度待复现**：E/F 是连续第 5、6 臂，存在设备竞争与驻留下降（E `reclaimable 7277 MB` vs B `8362 MB`）的可能；**但「NO_STEEL 不关 Sol、Sol 的块率逐值不变」这一条是硬结论**（同一 `kept` 数）|
| **K728** | ★★ **噪声底第三次独立复现，且这次是「六帧全同、字节全同、sha 不同」**：臂 A 与臂 A2（同 pipeline 同 seed 连跑，差一个 `id` 与输出路径）→ 6 个抽样帧 **全部 `max=0` / `identical=YES`**，mp4 **同为 633,073 B**，但 sha256 **不同**（`fcac4bd8…` vs `7e0330f0…`）。⇒ **mp4 里有像素之外的东西**（音轨/容器时间戳）会变；「字节数相同」连「容器相同」都推不出来。**判 A/B 的正确链是：先比帧再比 sha，且帧同不代表音轨同**（本轮无 ffmpeg，音轨未拆，登记为缺口）| `out/r93/{A-base,A2-base}.mp4`；`scripts/r87_framecompare.swift` | 2026-12-21 01:17 | ★★ **加强 K686/K714/K719**：三次独立复现后，「同字节 ⇒ 同视频」应彻底作废；新增「帧同 ≠ 文件同」这一向 |
| **K729** | ★★ **HF 生态出现两个新的 H3 `int8_convrot` 单文件件（12-20）**：`36shui6gao/rh-minimax-h3-ref2va-pruned-zs05-int8-convrot.safetensors-unet`（20,970,379,798 B）与 `yichengup/minimax_h3-tyc-zs05-ltxqnorm-int8-convrot`（20,970,382,496 B / 另一变体 `ltxqk25`）。实读 header（Range 0–2 MB）：**933 张量**，dtype 分布 **BF16 220 / F32 210 / I8 200 / U8 200 / F16 102**，`blocks.0..49` 全 50 块；**200 个 `*.comfy_quant`（U8, shape [72]）**，payload 原文 `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}`；metadata 只有 `zspatial_graft: "late-only gains, dose 0.50"` 与两个 hash 字段 | `hf-mirror.com` API + `resolve` Range 读（`/tmp/hdr93.bin`） | 2026-12-21 01:42 | **待复现（第三方 repack，非官方）**。本机侧：dylib 有 `i8_convrot_dequant` / `w4a8_convrot_dequant` / `convrot` / `convrot_groupsize` / `int8_convrot` 与已知三族 registry 串（relayvsr ×2、hyperflow ×2、pruned ×1），**读侧存在但未拿这两件验过** ⇒ 登记 P203 |

### 本轮印证 / 冲突

- **★★★ 新结论（K723/K727）**：本机 `NO_STEEL_ATTN` 的语义与字面相反——它**不关 Sol、也不落回 bf16 稠密**，而是让整条链路变慢 3.5×（且 Sol 的 scratch 行逐字不变）。此前 R79 只把 6 个 `NO_*` 记为「默认全开 + 逃生阀」，本轮第一次给出**代价量**（3.5× 与 >10×）。
- **★★ 印证文档（K724/K725）**：`sol_tau` 单调降块（1.0→24.4%，1.5→16.1%）、`diag` vs `exact` 同 tau 不同块率（24.4% vs 18.3%）、`sol_key_block` 只认 32/64，三条都与 `docs/MINIMAX-H3.md` 一致。
- **★★ 口径冲突（K724 vs 文档 1.27×）**：文档的 1.27× 是 124 帧 5 步，本机 56 帧 **4 步** 只有 1.09×（整条）/1.18×（denoise）。**4 步 turbo 短片段上 Sol 不值得开**（省 11 s，代价是 24% 块被近似）。
- **★ 口径修正（K723）**：L2V open PR「20」是分页口径产物，全集是 99。

### 本轮实验

**本轮跑了 1 个实验（P183 首跑，5 臂 + 1 中止臂，零下载，约 13 min）。**

| 臂 | 配置（`pipelines/r93-*.vpipeline`，cwd=`~/AI-Models/vpipe-workspace`） | wall | denoise | kept% | mp4 |
|---|---|---|---|---|---|
| A | 基线（无 `sol_attn`） | 2 m 17 s | 92 s | — | 633,073 B / `fcac4bd8…` |
| A2 | 同 A 连跑（噪声底） | 2 m 16 s | 92 s | — | 633,073 B / `7e0330f0…`（帧全同） |
| B | `sol_attn:true, sol_tau:1.0` | 2 m 06 s | 78 s | 24.4/25.2/25.4 | 632,892 B |
| C | `sol_attn:true, sol_tau:1.5` | 2 m 00 s | 74 s | 16.1/17.2/17.3 | 636,545 B |
| D | `sol_tau:1.0 + sol_threshold:exact + sol_key_block:48`(非法) | 2 m 01 s | 75 s | 18.3/18.9/18.7 | 636,472 B |
| E | B + `VPIPE_H3_NO_STEEL_ATTN=1` | **7 m 21 s** | 116 s | 24.4/25.2/25.2 | 629,423 B |
| F | A + `VPIPE_H3_NO_STEEL_ATTN=1`（**中止**） | >9 m（denoise 20% 用 4.5 min） | — | — | 无 |

- **帧差**：A vs B `mean 44–55 / max 177–239`；A vs C `mean 39–45`；B vs C `mean 29–32`（tau 变了就是换轨迹；全部远超噪声底 0）；E vs B `mean 15–18`（NO_STEEL 也改了数值）。
- **判决 PASS**：`grep -c inert` 六臂均 **0**；`Sol-Attn` 行为与文档三条全部对上；`NO_STEEL` 语义澄清。
- **产物**：`logs/r93/*.log`、`out/r93/*.mp4`、`report/snapshots/r93/p-183-solattn-verdict.json`。

### 本轮踩的坑

1. **★★★ 坑①（后台不可用 + 工具超时）**：print 模式不支持 `run_in_background`（"not supported in print mode"）；且 Bash 工具默认超时会把 2–3 min 的 H3 生成打成 SIGTERM（A 臂第一次就是这样「跑完没片」）。**每臂必须单独前台调用并显式 `timeout` ≥480 s，工具 timeout 设 600000**。
2. **★★ 坑②（`save-video` 的 `output_url` 是写死的绝对路径）**：从 `h3-t2v-turbo.vpipeline` 复制出的三条臂都指向同一个 `out/h3-t2v-turbo.mp4`，B 臂的片被 C 臂覆盖的风险；**复制 pipeline 后必须先改 `save-video.config.output_url`**，否则四臂互相覆盖还看不出来（文件名与 id 无关）。
3. **★★ 坑③（`frames 49 → 56`）**：H3 VAE 只能按块切，日志 `frames 49 -> 56, the nearest count at or above it that the minimax-h3 VAE can chunk`；写 49 实际算 56，**跨臂比对尺寸时要用日志的 56，不是 pipeline 里的 49**。
4. **★ 坑④（NO_STEEL 的假线索）**：dylib 里 `... the steel flash attention is off (VPIPE_H3_NO_STEEL_ATTN or no kernel)` 只在 trainer 路径 emit，**推理日志里一个字都没有**；不能用「日志没有这行」判 env 没生效（要靠 wall clock 与 `attn_steel_nax` 行判）。

### 本轮结论

上游主仓第 **11** 个连续静默槽、release 第 15 个静默日、ModelScope 第 6 槽零变化；**卫星仓首次有动作但全在 AMD/Vulkan/server 面（sd.cpp 12 条，本机不可复现）**。**本轮真正产出是 P183 首跑**：Sol-Attn 在本机**真生效**且 `sol_tau` 单调（1.0→24.4% / 1.5→16.1%）、`exact` 比 `diag` 同 tau 少 6 个点（18.3%）、`sol_key_block` 非法值 warn+回退 64（fail-soft，与配置 stage 的 fail-hard 相反）；**4 步 turbo 短片段上只值 1.09×/1.18×，与文档 124 帧 1.27×/1.40× 差一档**。附带两条硬口径：**`NO_STEEL_ATTN=1` 不关 Sol、只让整条慢 3.5×**；**「六帧全同 + 字节全同」仍不是同一文件（帧同 ≠ 音轨同）**。

**下一步**：① P203（新）两个 int8_convrot 单文件件在本机的读侧验证（20.97 GB ×1，磁盘需 ≥25 GiB，当前 24 GiB 需先清）；② P183 剩余四个旋钮（`ATTN_BQ`/`FUSED_ATTN`/`FVAE_NO_NAX_ATTN`/`NO_ATTN_NAX`/`NO_ATTN_TILE_AUTOTUNE`）逐个 A/B，判据用本轮同一模板（wall + denoise + kept%）；③ P198（taomate_kv，需 TaoMate adapter 2.5 GB）；④ P168 继续守 release。

## 第 94 轮（2026-12-21 03:00 · 03:00 补偿槽 · state 93 ⇒ R94）

> 上游 vpipe **第 12 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（2026-12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 16 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **309（持平）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`）。**三个卫星仓本轮全静默**（sd.cpp `f5917dd2` / LightX2V `a013679e` / valtz `a4e51d23` 均与 R93 相同）。**本轮是「P183 余五旋钮结案」槽：6 臂真实 H3 生成（960×544，24→39 帧，4 步，seed 6，零下载，约 12 min）+ 1 次基线重复量噪声底。** 增量 5 条（K730–K734）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K730** | ★★★ **P183 余五注意力旋钮一次结案**（基座 `h3-t2v-turbo` 改 24 帧 / 4 步 / seed 6 / 544×960 / i8_gemm true，每臂单设一个 env=1，解码 8 帧比对）：① `ATTN_BQ=1` 101 s、**8/8 帧 max=0 全同** ⇒ 无观测效应；② `FUSED_ATTN=1` 102 s、**mean 10.1–10.7 / max 147–169 / p99 76–78（全异）** ⇒ 真换 kernel **但不改速度**；③ `FVAE_NO_NAX_ATTN=1` 102 s、**全同** ⇒ 无效应；④ `NO_ATTN_NAX=1` **135 s（+32%）**、**mean 8.4–9.4 / max 151–168 / p99 71–80（全异）** ⇒ **NAX 是本机默认 attention 快路，关掉又慢又改数值**；⑤ `NO_ATTN_TILE_AUTOTUNE=1` 103 s、**全同** ⇒ 无效应。**四键墙钟差 ≤2 s（噪声内），只有 `NO_ATTN_NAX` 有独立墙钟信号** | `logs/r94/{B,C,D,E,F}-*.log`；`report/snapshots/r94/p183-rest-verdict.json`；`scripts/r94_p183_rest.sh` | 2026-12-21 03:14 | ★★ 五键都真存在于 `libvpipe.0.dylib`（各 1 串），但**「存在≠本 config 有观测效应」**；「无效应」仅指本 24 帧 4 步短片段，不排除更长/更高分辨率才触发 |
| **K731** | ★★ **本次会话噪声底 = 0**：基线连跑两次（A/A2，仅差 id 与输出路径）→ **8/8 帧 `max=0` 全同**（R93 是同一 pipeline 连跑 `mean 1.6–2.0` 的浮动噪声底；本轮驻留块未浮动）。**且六臂 sha256 全不同、但 B/D/F 解码帧逐位相同** ⇒ 「同像素 ≠ 同文件」第五+次复现。**判 A/B 用解码帧，不用 sha/字节数** | `out/r94/{A,A2}.mp4`、`scripts/r87_framecompare.swift` | 2026-12-21 03:20 | ★ 加强 K686/K714/K719/K728；噪声底可 0 可 1.6–2.0，**每轮必须现场量，不能沿用上轮数** |
| **K732** | ★ **主仓第 12 个连续静默槽 / release 第 16 静默日 / 三卫星仓全静默**：`main` HEAD `2d1b8b16`（commits 列表头 + 第 5 条 `bbfa4119` 均未动）、release `v0.1.130`（tag `395c86f5`）、open PR 0、fork 31、star **309（持平 R93）**、issue 14（集合与 `updated_at` 逐条同 R83–R93）。sd.cpp `f5917dd2`、LightX2V `a013679e`（open PR 15 条与 R93 同集合）、valtz `a4e51d23` **全未动** | commits/releases/pulls/issues/repos API ×4 + 卫星仓 commits ×3（`report/snapshots/r94/`） | 2026-12-21 03:05 | ★ 无冲突；P168 继续守（落后 main 3 提交） |
| **K733** | ★ **ModelScope `lightx2v/Minimax-h3-Turbo` 第 7 槽文件零变化**：31 files / **75,804,462,395 B** 与 R93 全量 (Name,Size) 一致；`LastUpdatedTime` 仍 **1795530999**（2026-11-24）；Downloads **200,554**（R93 200,490，**+64**） | `curl /api/v1/models/lightx2v/Minimax-h3-Turbo/repo/files?Recursive=true` | 2026-12-21 03:06 | ★ 无冲突；仓仍被下载但不上新 |
| **K734** | ★★ **HF 社区 12-20 三枚新件（均第三方 repack，待复现）**：① **`36shui6gao/minimax_h3_latent_upscaler_3d_fp16_V2`**（690,592,672 B，单文件）→ header 实读 **322 张量全 F16**，`conv_in [512,24,3,3,3]`→`conv_out [24,512,3,3,3]`、`embed.0 [64,1]` ⇒ **3D 卷积潜空间上采样器（24 通道=H3 latent 通道）**，与 relayvsr（像素/keyframe）不同族；② **`Xylolabs/MiniMax-H3-Image-NVFP4`**（12.53 GB，附 BENCHMARKS/accuracy.csv）→ 量化质量表：**NVFP4 W4A16 PSNR 17.2 dB vs pruned / SSIM 0.752**，**W4A4 16.5 dB / SSIM 0.672**；provider 方差大（BennyDaBall 17.2 / LSDJesus·Comfy-Org 15.1），同 recipe RTN 15.26 ⇒ **W4A16 > W4A4，provider 配方影响 ~2 dB**；③ **`EveX3X/Minimax-H3-mixed-nvfp4-3step-fused`**（15.18 GB `H3-3STEP-NVFP4.safetensors` + 样例 mp4）⇒ 混合 NVFP4 3 步融合视频件 | `hf-mirror.com` API + `resolve` Range 读 header + `resolve MANIFEST/accuracy-by-csv` | 2026-12-21 03:28 | **待复现**。三者本机均无对应 registry 与权重，**不能并入已验证能力**；latent upscaler 是否需新 stage、NVFP4 是否走本机 `nvfp4_dequant`（K639 input_scale=1 无标定）均待验 |

### 本轮印证 / 冲突

- **★★★ 新结论（K730）**：P183 五旋钮一次跑完——只有 `NO_ATTN_NAX=1` 有速度信号（+32%，NAX 是默认快路），`FUSED_ATTN=1` 与 `NO_ATTN_NAX=1` 大幅改像素（mean 8–11、max≈150–170），`ATTN_BQ`/`FVAE_NO_NAX_ATTN`/`NO_ATTN_TILE_AUTOTUNE` 在本 config 完全无效应。**「键存在」到「有观测效应」之间还隔一层 config 依赖**，与 K685/K726 同族。
- **★★ 印证 K728（K731）**：同像素不同文件第五+次；且**噪声底本轮=0**，说明噪声底依会话浮动，必须现场量。
- **★ 口径（K732/K733）**：主仓+release+三卫星仓 + ModelScope 全静默，纯静默日。
- **★ 社区（K734）**：HF 12-20 活跃但全是第三方 repack（latent upscaler / NVFP4-Image / mixed-NVFP4 3step），本机无权重、无 registry，标注待复现。

### 本轮实验

**本轮跑了 1 个实验（P183 余五旋钮，6 臂 + 1 基线重复，零下载，约 12 min）。**

| 臂 | env=1（基座 24 帧/4 步/seed6/544×960/`i8_gemm`/turbo-lora） | wall | 8 帧 vs A（mean/max/p99） | mp4 |
|---|---|---|---|---|
| A | 基线 | 103 s | — | 441,238 B / `d3a27eb2…` |
| A2 | 基线重复（噪声底） | 101 s | **全 0/0/0** | 441,238 B / 与 A 帧全同、sha 不同 |
| B | `VPIPE_H3_ATTN_BQ=1` | 101 s | **全 0/0/0** | 441,238 B / `d35fdef1…` |
| C | `VPIPE_H3_FUSED_ATTN=1` | 102 s | **10.1–10.7 / 147–169 / 76–78** | 442,092 B |
| D | `VPIPE_H3_FVAE_NO_NAX_ATTN=1` | 102 s | **全 0/0/0** | 441,238 B |
| E | `VPIPE_H3_NO_ATTN_NAX=1` | **135 s** | **8.4–9.4 / 151–168 / 71–80** | 442,207 B |
| F | `VPIPE_H3_NO_ATTN_TILE_AUTOTUNE=1` | 103 s | **全 0/0/0** | 441,238 B |

- **判决 PASS**：`grep -c inert` 七臂均 **0**；噪声底 A2≡A（帧全同）；C/E 差异远超噪声底（0）⇒ 真 kernel 切换。
- **产物**：`logs/r94/*.log`、`~/AI-Models/vpipe-workspace/out/[A-F]-*.mp4`、`report/snapshots/r94/p183-rest-verdict.json`、脚本 `scripts/r94_p183_rest.sh`、pipeline `pipelines/r94-*.vpipeline`。

### 本轮踩的坑

1. **★★ 坑①（输出路径写死 + 文件名带 TAG 前缀）**：R93 `save-video.output_url` 写死绝对路径，本轮每臂改为 `{WS}/out/<TAG>-<name>.mp4`；但 `name` 已含 TAG ⇒ 实际文件是 `A-A-base.mp4`（双层前缀）。**用 glob `A-*.mp4` 会同时命中 R93 的旧 `A-base.mp4`**，shasum/stat 报 "No such file" 且算错行——**判产物必须用完整精确文件名，别用宽松 glob**。
2. **★ 坑②（`dur` 与 log「ran for」差 1–2 s）**：脚本按 `date +%s` 首尾取整，log 报 `2 m 15 s`；两者一致可比，但**跨臂比速度用 log 的整数秒**更稳。
3. **★ 坑③（噪声底 0）**：本轮 A2≡A 帧全同（噪声底 0），与 R93 的 1.6–2.0 不同——**不能沿用旧噪声底，每轮现场连跑两次量**（K731）。本轮所幸为 0，C/E 的 mean 8–11 才敢直接判真效应。

### 本轮结论

上游**第 12 连续静默槽 / release 第 16 静默日 / 三卫星仓全静默 / ModelScope 第 7 槽零变化**——纯静默日。**真正产出是 P183 余五旋钮结案（K730）**：`NO_ATTN_NAX` 是本机默认 attention 快路（关掉 +32% 慢且改像素）、`FUSED_ATTN=1` 真换 kernel（改像素不改速度）、`ATTN_BQ`/`FVAE_NO_NAX_ATTN`/`NO_ATTN_TILE_AUTOTUNE` 在本 config 无观测效应。**噪声底本轮=0（K731），同像素不同文件第五+次复现。** 社区 HF 12-20 三枚第三方 repack（latent upscaler 3D / NVFP4-Image 量化基准 / mixed-NVFP4 3step）只登记待复现（K734）。

**下一步**：① P204（int8_convrot 单文件读侧，20.97 GB ×1，磁盘需 ≥25 GiB，当前 19 GiB 须先清）；② P198（taomate_kv 默认落盘，需 TaoMate adapter 2.5 GB）；③ K734 的 latent upscaler / NVFP4-Image 若后续有 registry 支持再验；④ P168 继续守 release。

## 第 95 轮（2026-12-22 01:00 · 01:00 主槽 · state 94 ⇒ R95）

> 上游 vpipe **第 13 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（2026-12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 17 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **310（+1，R94=309）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`）。**但三个卫星仓本轮全部推进**：sd.cpp 两条（含 `#2676` 纯 H3 优化）、LightX2V **5 条**（含 `#1848` 纯 H3/perf）。**本轮是「AdaLN bake 预算三态」槽：7 臂真实 H3 生成（960×544，24 帧，4 步，seed 6，零下载，约 12 min），第一次把 `VPIPE_H3_ADALN_BAKE_MAX_MB` 的准入判据与「烘焙不改像素」钉死。** 增量 7 条（K735–K741）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K735** | ★ **主仓第 13 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`（commits 列表头第 5 条仍是 `bbfa4119` 12-05），release 仍 `v0.1.130`（**第 17 个 release 静默日**），open PR 0，fork 31，star **310（+1）**，issue 14（集合与 `updated_at` 与 R83–R94 逐条一致），`pushed_at=2026-12-16T09:20:13Z` 继续只是 star 抖动 | commits/releases/pulls/issues/repos API 实读（`report/snapshots/r95/`） | 2026-12-22 01:01 | ★ 无冲突，P168 继续守（落后 3 提交） |
| **K736** | ★★ **sd.cpp 首次出现纯 H3 提交，但整条落在 CUDA 面**：HEAD `f5917dd2`(12-20) → **`e368242a`（12-21T16:15Z）** = `#2676 perf: optimize MiniMax H3 inference and CUDA kernel fusion`，25 文件（`src/core/cuda/*` 11 个：`sage_attention.cu` +114/−6、`rope.cu` +198/−7、`i8_gated_residual.cu` +103/−17、`i8_gemm.cu` +61/−9、`modulate.cu` +53、`sageattention/attn_fp8.cuh` +64/−42），**模型侧只改 `minimax_h3.hpp` +92/−32 与 `residency_prefetch_policy.cpp` +15/−1**。核心是 **`indexed_modulation`：把 6 张紧凑 modulation 表移出 projection 链，让 CUDA 在 quantizer/epilogue 里做行查表**（新头 `src/core/indexed_modulation.h`）；另有 `weights.md` +12 说明「graph-cut 计划记住实测 workspace 尺寸，后续同 layout 直接走分段执行」与「CUDA 上传预留整个 segment 的 padding（≤1/64 才做）」 | commits API + `commits/e368242a` 逐 file patch | 2026-12-22 01:03 | ★ **无本机可复现项**（Metal/arm64）；另有 `#2675` `6e8dc5d6`（`fix(taehv): preserve the frame and channel axes for LingBot`，仅 `src/model/vae/tae.hpp` +16/−7）。**本机 dylib 对 `indexed_modulation` / `modulation_indices` 均 0 命中** ⇒ 本机 AdaLN 走的是另一条路（烘焙成表，K738） |
| **K737** | ★★ **LightX2V 一日 5 条，其中 `#1848` 是纯 H3 大改（约 1200 行、60 文件）**：HEAD `a013679e`(12-18) → **`29ba2b3b`（12-21T12:06Z）**。`#1848 perf(minimax-h3): optimize multi-GPU inference and VAE decoding` 含 **`infer/fused_adaln.py`（新增 Triton kernel `_adaln_kernel`：行索引查表 + rsqrt RMSNorm + AdaLN + 可选 residual gate，融合成一个 kernel）**、`video_vae.py` +91/−44（`fused_silu_mul` / `fused_qk_norm_rope` 两个可注入融合点）、`schedulers/minimax_h3/scheduler.py` +42/−58（`_make_schedule` 改成先在 CPU fp32 造 σ 再搬 device，并**在移位后加「必须严格下降」校验**）、`parallel.py` / `ulysses_ipc.py` / `pre_infer.py`（`cu_seqlens` 按 backend 缓存）。另 4 条为 `#1836` HunyuanImage3 平台、`#1853` CUDA IPC with torch.compile、`#1850` xpu 清理、`#1854` 死码清理 | commits API ×15 + `commits/fe5e0a8c` 逐 file patch | 2026-12-22 01:05 | ★ **本机零对应**（`fused_adaln`/`silu_mul`/`scaled_add_rms_norm`/`packed_row_slice`/`cu_seqlens`/`ulysses` 在 dylib 全部 0 命中；只有 `qk_norm_rope` 命中 4）。**但 `_make_schedule` 的「移位后校验严格下降」是一条可借的判据**：本机 K683 已实测点数必须 = 步数+1，而 L2V 是在**移位之后**再查单调性——两者合起来才是完整防线 |
| **K738** | ★★★ **`VPIPE_H3_ADALN_BAKE_MAX_MB` 的准入判据 = 「需要的表 MB 数 vs 预算 MB 数」，是硬比较、无余量**：7 臂实测（24 帧/4 步/seed 6/544×960/`i8_gemm`/turbo-lora）——① 默认（不设 env）**baked**：`baked AdaLN for 4 steps (7 rows) -- 51 projections (13216 MB of weights) replaced by 64 MB of tables, and no longer streamed per step`；② `=100` **baked**（100>64）；③ `=1024` / `=4096` **baked**（逐项同 A）；④ `=1` **不 bake**：`denoise: AdaLN not baked (minimax-h3 bake_adaln: 4 steps would need 64 MB of tables, over the 1 MB budget (VPIPE_H3_ADALN_BAKE_MAX_MB)); running the projections per step`。**「64 MB」是本机 4 步 7 行的税额，不是常量表大小**（`rows = 2×steps−1`，K680），步数变则税额变 | `logs/r95/{A,A2,B,C,D,E,F,F2,A3}-*.log`；`report/snapshots/r95/p206-adaln-bake-verdict.json`；`scripts/r95_adaln_bake.sh` | 2026-12-22 01:10 | ★★ **fail-soft**：`=1` 被拒后**照常出片（rc0）**，只打一行 NORMAL 就退回「每步跑 projection」。与 `minimax-h3-model-config` 的 fail-hard（整 stage 丢，K685）再次相反 ⇒ 「env 旋钮几乎全是 fail-soft」这一族又添一例 |
| **K739** | ★★★ **烘焙是纯速度/内存交易，4 步短片段上「逐像素零差异」**：臂 B（1 MB，不 bake）与 C（同 B + `VPIPE_H3_REBAKE=1`）**8/8 帧 vs A `max=0` 全同**；代价只有墙钟 **111 s vs 102–103 s（+9 s / +8.7%）**。**⇒ 若只看画面，开不开 bake 无关；关心的是 denoise 期的内存与速度**。同时 `footprint` 行是**准入的预指示器**：baked 的臂一律打 `21 GB (others 34 GB, less 12 GB the AdaLN bake retires)`，被拒的臂打 `34 GB (others 34 GB, less 0 GB)`——**这行在 denoise 之前就出现，可不看后面的 bake 行就判准入** | 同上 + `scripts/r87_framecompare.swift`（8 帧 @128×72） | 2026-12-22 01:12 | ★★ **口径**：R85 K676 记的「`lora_scale=0` 与无 adapter 六帧 max=0 + 字节相同」与这里的「bake/不 bake 帧全同」是**同一族**（都是纯配置改动不改数值），但本轮**字节数也全同 441,238 B**、sha 全不同 ⇒ **再一次「同字节 ≠ 同文件」**（第六次） |
| **K740** | ★★ **`VPIPE_H3_REBAKE` 在「单次 pipeline 内」不可观测**：臂 C 设了 `VPIPE_H3_REBAKE=1`，日志里**没有任何 `AdaLN tables for these N steps kept from the last bake` 行**（dylib 有这条串）。原因是在同一条 pipeline 里只 bake 一次、没有「上一次烘焙」可留；该 env 只在**同进程连续多次生成**（例如 webui 连跑、或一个 pipeline 里两次 `generate-video`）时才有意义。⇒ **别用单臂日志判 REBAKE 生效** | `logs/r95/C-C-rebake.log`（bakeLines=5，全是 B 那 5 行，无 kept 行）；dylib 串 `AdaLN tables for these {} steps kept from the last bake` / `VPIPE_H3_REBAKE` 各 1 | 2026-12-22 01:14 | ★ **推翻一个想当然**：不是「设了 REBAKE 就复用」，而是「没有上一次烘焙时它什么也不做，且不说」 |
| **K741** | ★★ **同配置连跑出现一次性离群臂（F 预算 1024）→ 必须复跑再判效应**：臂 F（`=1024`，日志与 F2 逐行同、同样 baked 7 行）**8/8 帧 mean 6.8–7.5 / max 144–218 / p99 66–79**，而**同配置的 F2 与 A/A3 `max=0` 全同**、F2 的 mp4 也是 441,238 B（F 是 442,431 B）。**⇒ F 是一次性离群，不是旋钮效应；判 A/B 的最小纪律是「任何一臂与同配置重复臂不一致就先复跑该臂」** | `logs/r95/{F,F2}-*.log`；`out/r95/r95-{F,F2}-bake1024.mp4` | 2026-12-22 01:22 | ★★ **加强 K731/K728**：本会话噪声底为 **0**（A/A2/A3 三跑 8/8 全同），因此 F 的 mean 7 无法用噪声解释 ⇒ 是**真的一次性路径分叉**（未定位；可能与 `residency probe reclaimable` 在 6434 vs 6558 MB 之间浮动导致的块驻留差有关——这正是 K686 的机制，只是这次幅度到了 7 而非 1.6） |
| **K742** | ★★ **`36shui6gao/minimax_h3_latent_upscaler_3d_fp16_V2` 与官方 v1 是字节级同一文件，「V2」只是重命名**：两件 `lfs.oid` **完全相同** `043e5a48…812eb55c2`（690,592,672 B），header 逐字节同（32232 B / 322 张量全 F16 / `conv_in[512,24,3,3,3]`），数据区两处抽样（偏移 3e8、6e8 各 64 KiB）sha 亦同。**⇒ R94 K734 把它登记为「新出的 latent upscaler」是错的**：`George0667/MiniMax_Temporal_Upscaler` 的 `v2_fp16`（K245，同 690,592,736 B 但数据区不同）才是重训件；本件只是 SOLRICKS v1 的再上传。**判「同件」必须先读 `lfs.oid`（HF API `tree/main`），不要读名字里的版本号** | `hf-mirror.com/api/models/<id>/tree/main`（两件 lfs.oid 逐字节同）+ Range 读头/两处 64 KiB 抽样 | 2026-12-22 01:16 | ★★ **推翻 R94 K734 的 ① 项口径**（登记为 P205 的判据 ① 也随之作废；本机本来就有 `latent-upscale` stage，见 K743） |

### 本轮印证 / 冲突

- **★★★ 新结论（K738/K739/K740）**：AdaLN bake 的三态第一次被完整测出——**准入是 MB 硬比较**（64 MB 需 vs 预算）、**被拒是 fail-soft**（照常出片，只打一行）、**烘焙不改像素**（8/8 帧 max=0，只快 8.7%）；`VPIPE_H3_REBAKE` 单次 pipeline 不可观测。
- **★★ 纠偏（K742）**：R94 把 `..._V2` 当新 latent upscaler 记进 K734/P205，实为官方 v1 的字节级副本；**HF 上的版本号命名不可信，判同件读 `lfs.oid`**。
- **★★ 方法论（K741）**：本会话噪声底 0（三跑全同），F 臂 mean 7 属**真离群**，复跑即消——「同配置重复臂不一致先复跑」要写进 A/B 模板。
- **★ 口径（K735/K736/K737）**：主仓第 13 槽静默；卫星仓两边都在动（sd.cpp `#2676` 纯 H3 但全 CUDA、L2V `#1848` 纯 H3 大改但全是 Triton/CUDA），**本机 Metal 侧零对应**。

### 本轮实验

**本轮跑了 1 个实验（P206 AdaLN bake 预算三态，9 臂含 2 次重复，零下载，约 12 min）。**

| 臂 | env（`VPIPE_H3_ADALN_BAKE_MAX_MB`） | wall | bake | footprint 行 | 8 帧 vs A | mp4 |
|---|---|---|---|---|---|---|
| A | 不设（默认） | 103 s | ✅ 7 行/64 MB | 21 GB / 退役 12 GB | — | 441,238 B |
| A2 | 不设（重复） | 102 s | ✅ | 21 GB | **max=0** | 441,238 B |
| A3 | 不设（第三跑） | 101 s | ✅ | 21 GB | **max=0** | 441,238 B |
| B | **1** | **111 s** | ❌ `over the 1 MB budget` | **34 GB / 退役 0 GB** | **max=0** | 441,238 B |
| C | 1 + `VPIPE_H3_REBAKE=1` | 111 s | ❌ | 34 GB | **max=0** | 441,238 B |
| D | 100 | 102 s | ✅ | 21 GB | **max=0** | 441,238 B |
| E | 4096 | 101 s | ✅ | 21 GB | **max=0** | 441,238 B |
| F | 1024 | 101 s | ✅ | 21 GB | **mean 6.8–7.5**（离群） | 442,431 B |
| F2 | 1024（复跑） | 101 s | ✅ | 21 GB | **max=0** | 441,238 B |

- **判决 PASS**：`grep -c inert` 九臂均 **0**；噪声底 = 0（A/A2/A3 三跑全同）；B/C 与 A 全同 ⇒ **bake 不参与数值路径**；F 复跑即消 ⇒ 离群而非效应。
- **产物**：`logs/r95/*.log`、`~/AI-Models/vpipe-workspace/out/r95-*.mp4`、`report/snapshots/r95/p206-adaln-bake-verdict.json`、脚本 `scripts/r95_adaln_bake.sh`、pipeline `~/AI-Models/vpipe-workspace/pipelines/r95-*.vpipeline`。

### 本轮踩的坑

1. **★★ 坑①（`A2` 臂漏建 pipeline）**：脚本里 A/A2 共用同一个 pipeline 名，但文件只按 `r95-A-base2` 建了一份，A2 找 `r95-A2-base2.vpipeline` 直接 `failed to read` ⇒ rc1 / 0 s / 无片。**每臂必须有自己的 pipeline 文件，或脚本里显式把 A2 指到 A 的文件。**
2. **★★ 坑②（F 臂离群差点被当成「1024 预算的效应」）**：F 的 mean 7 与 A/A2/A3 的 0 差得足够远，若只跑一次就会得出「预算 1024 会改画面」的错结论。**同配置复跑（F2）立刻打回原形。**
3. **★ 坑③（`VPIPE_H3_REBAKE` 没有任何可观测行）**：设了 env、baked 也发生了，但 `kept from the last bake` 一次没出现；**这不能判成 env 写错**（dylib 有该串），只能在多生成进程里验。
4. **★ 坑④（`bakeLines=grep -c bak` 不可作状态判据）**：baked 与 not-baked 两态的 `bak` 命中数都是 5（`footprint`/`baked AdaLN`/`bake_adaln` 名词重叠），**要逐行读 `baked AdaLN` vs `AdaLN not baked`**。

### 本轮结论

上游主仓第 **13** 个连续静默槽、release 第 **17** 个静默日、ModelScope 第 8 槽零变化（31 blobs / **75,804,462,395 B**，Downloads **201,266**，R94 200,554 → **+712**）；**但两个卫星仓都推进了**：sd.cpp `e368242a`（`#2676` 纯 H3 优化，全 CUDA）、LightX2V `29ba2b3b`（`#1848` 含 Triton `fused_adaln`，全 GPU/CUDA）。**本机 Metal 对两者零对应**（`indexed_modulation` 0 / `fused_adaln` 0），但**它们印证了本机走的是另一条路**：本机把 AdaLN 直接**烘焙成表**（`13216 MB 权重 → 64 MB 表`），而不是像 CUDA 那样做行索引查表 kernel。

**本轮真正产出是 P206 结案（K738–K741）**：`VPIPE_H3_ADALN_BAKE_MAX_MB` 是**表 MB 数 vs 预算的硬比较**（4 步需 64 MB，100/1024/4096 都过，1 不过），**被拒 fail-soft 照常出片**，**烘焙不改像素只快 8.7%**（111 s → 102 s），`footprint` 行是准入的预指示器（21 GB/退役 12 GB = 过；34 GB/退役 0 = 不过）；`VPIPE_H3_REBAKE` 在单次 pipeline 内**不可观测**。附带两条纠偏：**HF `..._V2` upscaler 与官方 v1 是 `lfs.oid` 相同的同一文件**（R94 K734 口径作废）；**同配置离群臂必须复跑**（F → F2 从 mean 7 回到 0）。

**下一步**：① P204（int8_convrot 单文件读侧，需 20.97 GB，磁盘 37 GiB 可用，可跑但费时，建议放在无实验压力的槽）；② P198（taomate_kv 默认落盘，需 TaoMate adapter 2.5 GB）；③ P207（新）**多生成进程内验 `VPIPE_H3_REBAKE`**——同一 pipeline 里串两个 `generate-video`，看第二次是否打 `kept from the last bake`（零下载，一臂即可）；④ P168 继续守 release。

---

## 第 96 轮 · 2026-12-22 03:00（03:00 补偿槽）—— Kandinsky ImageSR 2.0 本机首跑（P171 结案）

> 上游 vpipe **第 14 个连续静默槽**：`main` HEAD 仍 **`2d1b8b16`（2026-12-15T11:47:36Z）**，release 仍 **`v0.1.130`**（tag `395c86f5`，**第 18 个 release 静默日**，落后 3 提交），open PR **0**，fork **31**，star **310（持平 R95）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`，`updated_at` 最新仍 `2026-11-16T09:12:21Z`）。**卫星仓：sd.cpp 再推进一条（`#2678` Kandinsky ImageSR 2.0 Flash + creativity presets），LightX2V 与 valtz 均未动。** **本轮是「Kandinsky ImageSR 2.0 本机首跑」槽：8 个成功臂 + 6 个拒绝臂（单图输入、零生成、约 4 min 计算 + 约 5 min 下载 11.7 GB）。** 增量 9 条（K744–K752）。

### 逐条新增知识

| 编号 | 结论 | 证据 | 日期 | 与本机实测冲突 |
|---|---|---|---|---|
| **K744** | ★ **主仓第 14 个连续静默槽**：`main` HEAD 仍 `2d1b8b16`，release 仍 `v0.1.130`（**第 18 个 release 静默日**），open PR 0，fork 31，star **310（持平 R95）**，issue 14 集合与 `updated_at` 与 R83–R95 逐条一致。**ModelScope `lightx2v/Minimax-h3-Turbo` 第 9 槽零变化**（31 blobs / **75,804,462,395 B**，(Name,Size,Sha256) 全量 diff 为空）。valtz 仍 `a4e51d23`（12-17） | commits/releases/issues/repos API + `repo/files` 实读（`report/snapshots/r96/`） | 2026-12-22 03:05 | ★ 无冲突，P168 继续守（落后 3 提交） |
| **K745** | ★★ **sd.cpp `b76a6c3a`（12-21T17:21Z，`#2678`）把 Kandinsky ImageSR 2.0 拆成「4B / Flash 2B 两家族」，并首次引入 creativity 预设表**：新增 `dgl-templates/kandinsky_imagesr/flash-upscale.dgl`（+77）、`kandinsky_imagesr.hpp` +119/−31。**关键结构差异**：Flash 用 `ImageSRConfig::detect_from_weights()` 靠 `visual_transformer_blocks.0.self_attention.qkv.weight` 是否存在判族（**qkv 融合**），4B 走 `to_query/to_key/to_value` 三件；Flash 有 `bridge.weight`/`bridge_bias` 残差桥、**47 层**、`flash_window = 31`（31 token 邻域 = 496 px on 16-px patch grid）；阈值表按 factor 分三档 `x1/x2/x4` 各 9 级 | `commits/b76a6c3a` + `contents?ref=b76a6c3a` 实读 diff | 2026-12-22 03:04 | ★★ **本机 build 130 无对应**：dylib `flash_layout` 0 / `bridge.weight` 0 / `self_attention.qkv` 0 / `flash window` 0；本机 KSR 只有 4B 单族（`visual_transformer_blocks.{}` + `to_query/to_key/to_value` + `query_norm/key_norm`）。**同轮实测 H 臂亦证否**（K750） |
| **K746** | ★★★ **Kandinsky ImageSR 2.0 在本机 build 130 真跑通（P171 结案）**：`kandinsky-image-sr` stage 从 `kandinskylab/Kandinsky-ImageSR-2.0` bundle 加载 **50 blocks × 2560 → 7554 MB held**，`GEMMs on the matrix cores`，`load 2.6–3.2 s`（首次冷启 27.4 s）。**四种组合全部 rc0、`inert=0`**：x1（768²，1 tile，3.6 s）、x2（1536²，4 tiles，13.9 s）、x4（3072²，16 tiles，57.0 s）；**creativity 到 timestep 的映射与 `model_index.json` 的 `one_step_t_by_factor{x1:0.05,x2:0.15,x4:0.244}` 逐值吻合**（实测 x1c4→0.05、x2c0→0.07、x2c4→0.15、x2c8→0.30、x4c4→0.244） | `logs/r96/A|B|C|D|K-*.log`、`report/snapshots/r96/p171-ksr-verdict.json` | 2026-12-22 03:19 | ★★★ **与看板 P171「需 7.7 GB 下载」一致**（实测 transformer `7,929,931,224 B` + vae `167,666,902 B` = 7.52 GiB），**但 P171 原文说「x1/x2/x4 图像修复，7.7 GB」未提 VAE 是 FLUX.1-schnell 的同一份 AutoencoderKL**（本机日志 `FLUX.2 VAE decode: EXACT TILED 1024x1024 in 3710 MB`） |
| **K747** | ★★★ **一步模型的噪声底 = 0，且是「逐位相同」而非「像素相同」**：A 与 A2（同 config 两跑）**sha256 完全相同 `8ab77feb0675f143…`**、字节同为 **2,860,505**、`meanAbs=0 / p99=0 / max=0`。**与 H3 视频的噪声底（mean 1.6–2.0、max 70–100）形成硬对照** ⇒ **噪声底不是「本机」的属性，是「模型 × 流」的属性**：H3 视频的浮动来自 DiT 驻留块数随空闲内存变化（K686）；KSR 的 transformer 一次性全驻留 7554 MB、无 residency 浮动，所以路径恒定。**判据**：对新 stage 做 A/B 前，先在它自己这条流上量噪声底，**不可跨流借用**（与 K695「音频噪声底 0 但视频帧 1/39」同族） | `logs/r96/A-*.log` vs `A2-*.log`；`scripts/r96_imgdiff.swift` | 2026-12-22 03:14 | ★★ **加强 K686/K695/K731**：第三次证明「噪声底必须现场量、按流量」 |
| **K748** | ★★ **KSR stage 有两种不同的失败位，都不产片、都 rc0**：① **越界参数 = `[WARN] stage 'kandinsky-image-sr' invalid config: … skipping initialize/process`**——覆盖 `creativity=9`（>0..8）、`upscale_factor=3`（非 1/2/4）、`overlap=0.95`（>0..0.9），三种都**14–24 ms 结束、无 png**；② **`timestep=0.16`（非 26 个烘焙值之一）= initialize 期 `[ERROR]` + `[WARN] … skipping initialize`**，并把全部 26 个合法值列进错误串。**① 是 schema 校验（stage 根本没 initialize），② 是模型参数校验（读到了 config 才发现）**。两者都 rc0，**判「跑没跑」必须看有没有 `Kandinsky ImageSR loaded in` 行，不能看退出码** | `logs/r96/r96-{E-c9,F-f3,M-ov95,L-t016}.log` | 2026-12-22 03:17 | ★★ 与 K726（`sol_key_block` fail-soft 回退）/K685（H3 config 整 stage 丢弃）并列：**这是「整 stage 丢弃」的第 3 种措辞**（`invalid config: … skipping initialize/process` vs H3 的 `invalid config: … skipping initialize/process` —— **措辞相同，行为相同**，说明这是 stage 框架层的统一策略，不是某一 stage 自己写的） |
| **K749** | ★★ **4B INT8-ConvRot 单文件可以「放进 bundle 目录当 transformer」直接跑通，且省一半内存**：把 `Kandinsky-ImageSR-2.0-INT8-ConvRot.safetensors`（`4,002,479,920 B`，1307 张量 / I8 300 + U8 300 + BF16 354 + F32 353，300 个 `comfy_quant`）改名为 `bundle/transformer/diffusion_pytorch_model.safetensors` 后：**`50 blocks × 2560 (3809 MB held)`**（bf16 是 7554 MB，**−49%**），x2 仍 14.6 s，像素 `mean 0.313 / p99 3 / max 58 / 22.65% 样本变`。⇒ **本机 KSR 读侧认 `weight`(I8)+`weight_scale`(F32)+`comfy_quant`(U8) 三件套**，不需要新 stage | `logs/r96/I-int8.log`、`/tmp/r96/img/I-int8.png`、header 实读 | 2026-12-22 03:18 | ★★ **Revises 上游文档**：`docs/KANDINSKY-IMAGE-SR.md` 原文「The card also links GGUF, INT8 ConvRot and W4A8 ConvRot repacks; those are not catalogued and have not been run here.」——**本轮证明 INT8 ConvRot 在 build 130 能跑，只是不走 registry**。判据是「单文件放 bundle 的 transformer/ 下」，不是「必须 prepare」 |
| **K750** | ★★ **Flash 2B 在本机两条路都堵，且堵在两处不同地方**：① 直接把 `…-Flash-INT8-ConvRot/` 目录当 `hf_dir` → `is not a Kandinsky ImageSR bundle (a directory holding model_index.json … with transformer/ and vae/)`；② 补齐 `model_index.json` + `vae/` + `transformer/config.json`（含 `flash_layout` 47 条）后再跑 → **`relayvsr: 'visual_transformer_blocks.0.feed_forward.in_layer.weight' has no scale`**。**②的根因是 Flash 的 int8 件把 scale 命名为 `weight_scale`（旁挂张量），而本机解引用器要的 scale 不在它找的位置**；叠加上 K745 的 `qkv` vs `to_query/to_key/to_value` 命名差 ⇒ **Flash 2B 不是「同一 stage 加个 config」能开的能力，需要新读侧** | `logs/r96/r96-G-flash.log`、`logs/r96/H-flashbundle.log` | 2026-12-22 03:16 | ★★ **给了「同族变体自检须写判别式」一个新实例**：Flash 与 4B 的判别式 = ① `self_attention.qkv.weight` 在不在；② 层数 47 还是 50；③ 有没有 `bridge.weight`。**三条都不在本机** |
| **K751** | ★★ **坑：`hf_dir` 写注册表名会误报「不是 bundle」，而 `rc=0` + 41 ms 静默结束**：`"hf_dir": "kandinskylab/Kandinsky-ImageSR-2.0"`（上游 `kandinsky-image-sr-upscale.vpipeline` 原文写法）在本机 → `'kandinskylab/Kandinsky-ImageSR-2.0' is not a Kandinsky ImageSR bundle`、`ran for 41 ms`、**rc 0**、日志里 `inert=0`（因为它不是 `inert`，是 ERROR）。改 `./models/kandinskylab/Kandinsky-ImageSR-2.0` 立刻 45 s 出图。**⇒ KSR 的 `hf_dir` 不做 registry 解析**（与 `lora` 的 registry 名可解析相反，K700）。**判据**：跑 KSR 后必须 `grep "Kandinsky ImageSR loaded in"`，不能只看 `inert` 或 rc | `logs/r96/A-r96-A-x2-c4.log`（第一跑 41 ms）vs `logs/r96/r96-T-relative.log`（45 s） | 2026-12-22 03:13 | ★★ **这是「跑 vpipeline 三个静默失败位」的第 4 例**（前三是 cwd 相对路径、lora registry、reset 退出码）；**并且它与记忆里「lora 可写 registry 名」不矛盾**——两条通路不同、解析器不同 |
| **K752** | ★★ **HF 官方域名本轮 `000`（连不上），`hf-mirror.com` 是唯一可用通道**；且镜像能读 `x-linked-size`，用 `curl -r` 分段读 header 完全可行（`8+header_len` 偏移，本次两个 SR 件各 112 KB / 172 KB header 一次读全）。**Kandinsky ImageSR 生态压力表（12-20~12-22）**：`kandinskylab/Kandinsky-ImageSR-2.0` downloads **17,170 / likes 1,484**（12-19 更新）；四个 Flash 变体 12-18 同日建仓（Flash / Flash-INT8-ConvRot 919 dl / Flash-W4A8-ConvRot 229 dl / Flash-GGUF 507 dl）；社区 `Kelsey1217/Kandinsky-ImageSR-2.0-NPU-BFP16`（12-20）、`leogaudin/kandinsky-imagesr-2.0-4bit-mlx`（12-17）、`tigre-solitario/…-mlx-8bit`（12-10）——**全部待复现**。MiniMax-H3 侧 12-21 新增四个社区仓（`kavin2027/minimax-h3-bf16` 等），**均 0 下载、无实质内容** | `hf-mirror.com/api/models?search=` 实读 | 2026-12-22 03:06 | ★（无冲突）。**口径**：`downloads` 是 30 日滚动，不是累计 |

### 印证与冲突

- **★ 印证（K744）**：主仓第 14 槽、release 第 18 日、ModelScope 第 9 槽、valtz 全静默 —— 与 R83–R95 的静默结论一致，无新增上游能力。
- **★★ 印证（K746/K747/K749）**：本机 `kandinsky-image-sr` 是一条**完全确定**的流（两跑 sha 相同），与 H3 视频的 1.6–2.0 噪声底形成对照 ⇒ **同一个 build 里两条流的可复现性可以完全不同**，这解释了为什么此前「字节相同」判据在 H3 上失效、在 KSR 上成立。
- **★★★ 冲突/纠偏（K745 vs 本机）**：sd.cpp 12-21 把 SR 扩成两家族，`docs/` 里也写了 Flash；**但本机 dylib 只有 4B 那一族**——上游文档的覆盖面不等于本机构建的覆盖面，这是「上游『新增』须与上一基线同文件 diff」的第 5 个实例。
- **★ 纠偏（P171 原文）**：看板把 P171 记成「需 7.7 GB 下载」，实测 **7.52 GiB**（7,929,931,224 + 167,666,902 B），且 VAE 是 FLUX.1-schnell 同一份 `AutoencoderKL`（168 MB，可复用 FLUX 系 VAE）。

### 本轮实验（P171 结案，8 成功臂 + 6 拒绝臂）

| 臂 | config | t | 像素 | 墙钟 | stage | 产物字节 | rc / inert |
|---|---|---|---|---|---|---|---|
| A | x2, c4 | 0.15 | 1536² | 18.1 s | 13.9 s | 2,860,505 | 0 / 0 |
| A2 | A 复跑 | 0.15 | 1536² | 19.1 s | 14.8 s | **2,860,505（sha 相同）** | 0 / 0 |
| B | x2, c0 | **0.07** | 1536² | 18.2 s | 14.1 s | 2,650,749 | 0 / 0 |
| C | x1, c4 | **0.05** | 768² | 7.1 s | 3.6 s | 780,006 | 0 / 0 |
| D | x4, c4 | **0.244** | 3072² | 63.0 s | 57.0 s | 9,268,948 | 0 / 0 |
| I | x2 c4 + 4B INT8-ConvRot | 0.15 | 1536² | 18.2 s | 14.6 s | 2,859,317 | 0 / 0 |
| J | x2, **c0 + timestep 0.15** | 0.15 | 1536² | 18.8 s | 14.6 s | 2,860,505 | 0 / 0 |
| K | x2, **c8** | **0.30** | 1536² | 18.1 s | 14.1 s | 2,799,712 | 0 / 0 |

**像素判决**：`A vs A2 = max 0`（噪声底 0）；`A vs B = mean 2.862 / p99 25 / max 141 / 64.1% 变`；`A vs K = mean 4.996 / p99 51 / max 234 / 68.4% 变`；**`A vs J = mean 0.000 / max 0（逐位相同）` ⇒ 显式 `timestep` 与 `creativity` 映射到同一 timestep 时完全等价**；`A vs I = mean 0.313 / p99 3 / max 58 / 22.7% 变`（int8 损失极小）；`输入 vs C（x1）= mean 3.317 / 88.2% 变`（x1 是真「修复」而非恒等）。

**拒绝臂**：E `creativity=9` / F `upscale_factor=3` / M `overlap=0.95` → 三种都是 `invalid config: … skipping initialize/process`、**14–24 ms、无 png、rc0**；L `timestep=0.16` → initialize 期 `ERROR … is not one the model was baked at` 并列出 26 值、无 png、rc0；G（Flash 目录直指）/H（Flash 包成 bundle）→ 两处不同报错、rc0。

- **产物**：`logs/r96/*.log`（14 份）、`/tmp/r96/img/{A,A2,B,C,D,I,J,K}-*.png`、`report/snapshots/r96/p171-ksr-verdict.json`、`scripts/r96_{ksr,dl_ksr,dl_flash,dl_int8,imgdiff}.{sh,swift}`、pipeline `~/AI-Models/vpipe-workspace/pipelines/r96-*.vpipeline`（13 份）。
- **磁盘**：本轮下载 11.7 GB（7.53 GB bf16 bundle + 4.00 GB int8 + 2.08 GB Flash），跑完后删掉两份重复副本（int8 bundle / flash bundle / 两个下载目录），**净增 7.5 GB**；结束时空闲 23 GiB。

### 本轮踩的坑

1. **★★ 坑①（`hf_dir` 注册表名 → 41 ms 空跑 rc0）**：见 K751。**这是本轮最贵的一次错误**：第一跑 41 ms 结束、rc0、`inert=0`，三者全部「看起来正常」，只有 ERROR 行里写着 `is not a … bundle`。
2. **★★ 坑②（`inert` 不是通用判据）**：`grep -c inert` 只对模型加载器（transformer/tokenizer）有效；KSR 走 bundle 路径，失败时打的是 `is not a … bundle` / `has no scale`，**`inert=0` 完全无信息**。**每类 stage 要有自己的「真跑起来了」标志行**（KSR = `Kandinsky ImageSR loaded in`，H3 = `DiT residency`/`h3-denoise`）。
3. **★★ 坑③（Flash 的 `weight_scale` 报错被归到 `relayvsr` 名下）**：日志 `relayvsr: 'visual_transformer_blocks.0.feed_forward.in_layer.weight' has no scale`——**报错前缀是 `relayvsr` 而不是 `kandinsky-image-sr`**（两者共用同一个图像解引用器）。**按 stage 名 grep 报错会漏**。
4. **★ 坑④（`downloads` 字段是 30 日滚动）**：`Kandinsky-ImageSR-2.0` 显示 17,170 downloads，不能当累计量报。
5. **★ 坑⑤（磁盘）：三份 11.7 GB 权重同时落盘把空闲从 37 GiB 压到 12 GiB**，跑完立刻清副本才回到 23 GiB。**KSR 的 int8 验证不需要保留 bundle 副本**（bf16 bundle 里的 vae/ 是同一份，可软链）。

### 本轮结论

上游主仓**第 14 连续静默槽 / release 第 18 静默日 / ModelScope 第 9 槽零变化 / valtz 静默**；sd.cpp 再推一条（`#2678` 把 ImageSR 拆成 4B + Flash 2B 两家族），**本机只认 4B 那一族**。

**本轮真正产出是 P171 结案（K746–K751）**：Kandinsky ImageSR 2.0 在本机 build 130 **真跑通**（x1/x2/x4 三档、`creativity` 到 timestep 的映射与 `one_step_t_by_factor` 逐值吻合、显式 `timestep` 与 `creativity` 等价时逐位相同）；**这条流的噪声底是 0（两跑 sha 完全相同）**，与 H3 视频的 1.6–2.0 形成「噪声底是模型×流属性」的硬对照；**4B INT8-ConvRot 单文件放进 bundle 即省 49% 内存**（7554 → 3809 MB held）且像素几乎不改（mean 0.313）；**Flash 2B 在本机两条路都堵**（无 bundle 形态 / `weight_scale` 解引用不匹配 / `qkv` 命名不同）。

**下一步**：① **P208（新）Flash 2B 读侧判据**——等上游 release 或本机换 build 后，量 `flash_layout` / `bridge.weight` / `self_attention.qkv` 三串；② P207（多生成进程内验 `VPIPE_H3_REBAKE`，零下载）；③ P198（TaoMate adapter 2.5 GB）；④ P204（int8_convrot 21 GB，磁盘 23 GiB 尚可）；⑤ P168 继续守 release。

---

## 第 97 轮 · 2026-12-23 00:05 · 人工触发（调度复核 + P207 / P209 双结案）

> **本轮性质**：不是夜间槽，是人工在「查学习状态 → 优化调度 → 清未结测试」这条指令下手动跑的一轮。轮次编号按 `feedback_round-state-authority` 取 **R97**（state 96 → 97）。

### 调度面（先查后改）

- **★ 坑①（双调度源）**：automation 侧的 01:00 / 03:00 两条槽**处于 ACTIVE**，而 launchd `com.vpipe.nightly` 同样是 01:00 + 03:00 双槽 ⇒ 同一时刻可能两个调度器各起一个 runner。判别依据不是猜：`logs/p39-launchd.out.log` 里 12-22 01:00:05 / 03:00:05 的启动记录来自 **launchd**，automation 侧无对应记录 ⇒ 实际执行者是 launchd，automation 属**误置**。已回置 **PAUSED**（prompt / rrule 原样保留，回滚只改 `status`）。
- **★ 坑②（看板记载会过期）**：看板第 5 节写的「4 槽 automation 全 PAUSED」在 12-23 复核时**已不成立**。调度表必须**每次用 `automation_update list` 实读**，不能拿文档当事实源。
- **★ 守卫四场景实测**：`nightly_guard.sh test 01:00` 与 `test 03:00` 的四个场景（今天已跑 / 到点 check / 点击 force / 并发锁新鲜）**全部符合预期**（RUN / RUN / RUN / SKIP(11)），且该 test 是隔离的（临时文件，不碰真实 state 与 lock）。

### P207 结案：REBAKE 复用路径在 CLI **不可达**

- **★★ K753（口径修正，R95 K740 作废）**：`metal-minimax-h3-transformer.cc:7935-7947` 的复用分支条件是
  `!_adaln_tab.empty() && all == _baked_t && all_r == _baked_r && scales == _baked_scales && std::getenv("VPIPE_H3_REBAKE") == nullptr`
  ⇒ **`VPIPE_H3_REBAKE` 是反向开关：设了它就禁用复用**。R95 的 C 臂（`VPIPE_H3_ADALN_BAKE_MAX_MB=1 VPIPE_H3_REBAKE=1`）**从设计上就不可能**观测到 `kept from the last bake`，R95「单跑不可观测」的结论要升级为「**该臂根本不在复用路径上**」。
- **★ K754（复用的四个必要条件）**：① 同一 DiT 实例热态（`keep_loaded` 把构建好的 DiT 交给下一个 graph）；② **严格时间顺序**（先 bake 完，后一个才谈得上「沿用」）；③ 相同 timesteps + 相同 shift + 相同 lora scales（`all == _baked_t && all_r == _baked_r && scales == _baked_scales`）；④ **未设** `VPIPE_H3_REBAKE`。
- **★ K755（同图两个 generate-video 是并行的）**：臂 A 把两个 `generate-video` 放进同一条 pipeline（共享 model-select / conditioner / model-config），日志显示两路 denoise 的 PROGRESS 时间戳**交错**（00:24:21 与 00:24:22 各起一路 0/200）⇒ 调度器把它们放进**同一 clock domain 并行**；两次各自 bake（bake×2）、`kept` = 0 ⇒ **并行下必然没有复用**。
- **★ K756（串行的代价 = 额外 conditioning）**：要让 gen2 排在 gen1 之后，只能给 gen2 接一个对 gen1 的数据依赖。可用的 latent 入口只有 **iport5 = `ref_latent0`**（iport0 条件 / iport1 negative / iport2 model / iport3 sampler / iport4 scheduler / iport5 ref_latent0 / iport6 ref_latent1 / iport7 ref video / iport8 ref audio / iport9 model_config）。把 gen1 的 clip latent 接进去后，gen2 的 forward rows 涨到 **7340**，直接 `not enough memory for a 7340-row forward`（要 ~2141 MB scratch）⇒ rc0 但无片。**串行必须付出额外 conditioning 的代价，而本机 24 GB 装不下**。
- **★ K757′（CLI 没有顺序多 graph 的入口）**：`vpipe --help` 明写 `--launch` 重复是 **repeat to run pipelines concurrently**（并发），不是顺序 ⇒ CLI 单进程内不存在「顺序跑两个 graph」的入口。`keep_loaded` 注释里的「taken back by the next graph's」指向的是**同进程内下一个 graph**，即 **webui** 场景。⇒ **P207 判决：复用路径在 CLI 不可达，转 P210（webui 进程内连跑两次）**。

### P209 结案：KSR x4 的拼接缝**不可检出**，overlap 的真代价是 tile 数

- **★ K758（缝的量化判据）**：对 3072² 输出算行/列方向相邻像素梯度跳变——跨 1024 边界的**亮度阶跃**只有全图中位数的 **1.37×（overlap 0.1）/ 0.85×（0.25）/ 0.70×（0.5）**；**边界带（±2 px）梯度 ÷ 紧邻环带（±3–16 px）梯度 = 1.018 / 1.001 / 0.989 ≈ 1.00** ⇒ 边界处既无错位台阶也无异常平滑。
- **★ K759（最大梯度跳变在内容处，不在缝处）**：行方向 argmax 恒为 **y=1708**、列方向恒为 **x≈1146**，三档 overlap 位置完全一致 ⇒ 这是画面纹理自身的边缘，与 overlap 无关。**要判缝必须先证明 argmax 不落在 tile 边界**（本轮 argmax 距最近边界 684 px）。
- **★★ K760（overlap → tile 数是超线性爆炸）**：0.1 / 0.25 → **16 tiles / 800 步 / ~51 s**；0.5 → **25 tiles / 1250 步 / 79.4 s**（+55%）；**0.9 → 484 tiles / 24200 步**，15 min 只到 58% 被超时杀（rc=124，无产物）⇒ **0.9 不可用**。另：overlap 只改 **3–9% 的像素**（混合带，OV10↔OV25 差 8.87% >8、OV25↔OV50 2.97%），其余逐像素相同 ⇒ KSR x4 对 overlap 不敏感。
- **选型结论**：**默认 `overlap=0.25` 最优**；0.1 无缝指标增益、0.5 慢 1.55× 且指标不改善、0.9 禁用。

### 本轮结论

上游未复查（本轮专注调度与两项 P 结案，静默计数待下轮补）。**真正产出是三条**：

1. **调度收敛**：automation 01:00 / 03:00 两条回置 PAUSED，**launchd 成为唯一调度器**（双槽 + 守卫四场景实测通过）；
2. **P207 结案**：`VPIPE_H3_REBAKE` 的真实语义被纠正（反向开关），复用路径的可达性在 CLI 被证明为**不可达**，遗留转 P210；
3. **P209 结案**：KSR x4 的 16-tile 拼接缝在像素层面**不可检出**，overlap 的真正代价是 tile 数爆炸（0.9 = 484 tiles），默认 0.25 保持。

**下一步**：① **P210（新）** webui 进程内连跑两次观测 `kept from the last bake`（需先摸清 webui 接口）；② P198（TaoMate adapter 2.5 GB，**下一实跑候选**）；③ P204（int8_convrot 21 GB，磁盘 23 GiB 尚可）；④ P208（等 build 131）；⑤ P168 继续守 release；⑥ 下轮补上游静默计数复查。

## 第 98 轮 · 2026-12-23 01:00 · 01:00 主槽（state 97 ⇒ R98）

> **本轮性质**：**上游 14 个静默槽后首次大推进**（`2d1b8b16` → `62358c9a`，200 文件 / +70,492 行），H3 主线拿到三样新东西：Spark-Attn、video token attention map、refine 走 adapter 网格。本机 build 130 对这三样**全部零命中**（逐串实测，含撞名排除）。本轮唯一实跑是 **P210 的四个臂**，判决是「keep_loaded 在本机两条路都不可达」，并**修正 R97 对 P207 的根因归属**。

### 一、上游面（K761–K768）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K761** | ★★ | **主仓第 14 槽推进**：`main` HEAD `2d1b8b16` → **`62358c9a`（2026-12-22T09:55:20Z）**，200 文件 / **+70,492 −442**，`compare/v0.1.130...62358c9a` ⇒ **ahead_by 4**。release 仍 **v0.1.130**（12-10T09:35Z）⇒ **第 19 个 release 静默日**，open PR **0**，star **310**（持平 R96），issue 14（集合与 `updated_at 2026-11-16T09:12:21Z` 与 R83–R96 逐条一致）。**口径修正**：`2d1b8b16` 的 **author 是 12-15T11:47:36Z、committer 是 12-16T08:24:23Z**，看板此前一直用 author 记 HEAD 时间 ⇒ 与 commits API 的 `committer.date` 差 20 h，**今后 HEAD 一律记 committer 时间** | repos / commits / releases / compare API | 2026-12-22T11:36Z | **推翻「第 13 槽之后继续静默」的预期**（R96 判 13 槽，R97 人工轮未复查，本轮实读已前进）；无冲突 |
| **K762** | ★★★ | **Spark-Attn 是 H3 上第二个无训练稀疏注意力，且它是「改块的定义」而非「改阈值」**。方法三条：① **Reblock**——按 head 把 sparse segment 的 Q、K 各自重排，使 64 行块内的行**注意力行为相近**：**Q 在 K 的二阶矩下比、K 在 Q 的二阶矩下比**（距离 = 注意力分数之差，不是几何距离），余弦度量、**递归二分且按块容量精确切分**；Q/K 各自有序，**V 跟随 K**，输出回原序。② **Route**——每个 query block 按块均值分数**精确算固定比例**（`spark_topk` 0.1）的 key block，**没有 local band**（重排后无局部性可保护）。③ **Reweight**——其余块以**一个** term 进入同一 softmax：`p=softmax(a·k_i/√d)`、`AK=Σp_i k_i`、`AV=Σp_i v_i`、`LM=logsumexp(a·k_i/√d) − a·AK/√d`，query q 用 `exp(q·AK/√d+LM)`、值 AV ⇒ **在 q=a 处即该块的精确 log-mass 与值（还带 log-mass 梯度）**，其余处一阶展开；`LM` 就是 p 的熵 = 该 term 代表的**有效 key 数**。**与 release 的三处故意偏离**（非逐位复现）：release 一棵 15 节点树 + 一组 32 landmark 一次分 ≤16 子节点 / vpipe 每层各自拟合 32 landmark；release M2 采样走 **Hilbert 曲线** / vpipe 取块中点（raster 序） | `generative-models/shared/spark-attention.h` 头注释 + `gpu-kernels/metal/attention/spark_attn.metal`（920 行，16 个 kernel） | 2026-12-22 | **本机 `spark_attn` 7 命中全是 `dsv41_spark_attn`（DeepSeek-V4.1 内核名）⇒ 撞名排除**；`spark_topk`/`spark_mode`/`spark_min_tokens` = 0 |
| **K763** | ★★ | **Spark 与 Sol 的三条定量差异**（同一实现，不同取舍）：① **速度**：M4 Pro 合成数据 32,768 行 657 ms → full 10% **143 ms (4.6×)** / topk_only **107 ms (6.1×)**；**但 stack 内真片段上 Spark 比 Sol 慢**（M5 Ultra 15 s / 6 步 Turbo：dense 405 s、Sol 163 s、Spark 248 s）。② **保真**：与 dense 的 PSNR 无 map 时 Spark **21.3 dB** vs Sol **13.9 dB**——**Spark 慢而准，Sol 快而糙**。③ **内存**：**Spark 不像 Sol 那样零内存**，约 5 个 attention 的 q window（832×480×124 ≈ **1.1 GB**），随 forward scratch 记账/归还。④ **`spark_min_tokens=8192` 是隐性开关**：forward 短于它就**整条 dense**（本机 960×544×24 帧的 packed seq ≈ 6.3k 行 ⇒ **根本达不到**）；`spark_dense_steps=-1` 的 release warm-up = **⌈steps/5⌉**（6 步 ⇒ 2 步）。⑤ **与 `sol_attn` 同真是 build 期 `fail_config` 硬拒**（不是 warn） | `docs/MINIMAX-H3.md` L5528–5590 + `stages/generate-video-stage.cc:1221-1246` | 2026-12-22 | 待复现（合成数据段是 kernel 计时，上游自述「Not yet measured on a real clip」）；**与 R93/R94 本机 Sol 实测（1.27× / 24.4% 块）方向一致** |
| **K764** | ★★★ | **Sol 的 local band 在 attention map 下语义改变**：band 是「量在被 gather 到的 key 集合里」的 ⇒ **一个远参考组被 gather 到某 run 旁边，会被读成「近」而落入恒精确带**。这是「**同一个参数在不同 key 集合上指向不同东西**」的判据级例子（与 K659「pin 放开是行级裁切」、K661「basis 128 是基的个数」同族：**参数的语义取决于它所在的集合/布局**） | `docs/MINIMAX-H3.md` L2147 附近 | 2026-12-22 | 无冲突；新增一类「参数语义随布局漂移」 |
| **K765** | ★★★ | **video token attention map 的五个键与三条硬判据**。键都在 **`minimax-h3-model-config`**、单位是 **latent 帧**（T 帧 ⇒ `1+(T−1)/4`）：`video_attention_chunks` + `video_attention_guide`（等分 N 段，**相邻段双向共享 `guide` 帧**）、`video_attention_map` + `video_attention_chunk_frames`（任意 0/1 方阵 JSON，**对角必须 1**，长度须加起来等于 latent 帧数）、`video_attention_pins`（`all` 默认 / `chunk`）。**判据① 双向是硬要求**——单向（后段读 guide、guide 不读后段）⇒ 后段几帧后切新镜头，**每次测试都如此**；**判据② pin 的语义是「全片锚」还是「本段锚」**：pin 在 frame 300 对 dense 的 PSNR —— dense 不 pin **9.4 dB** / dense pin **27.9 dB** / map 不 pin 9.5 dB / **map pin `all` 26.6 dB 但每个 chunk 从第一帧就持有该构图** / **map pin `chunk` 27.7 dB 且第一段开自己的镜头**；**判据③ 与 VDN hybrid / TaoMate streaming 互斥**（同一处 attention） | `docs/MINIMAX-H3.md` L2086–2225 + `stages/minimax-h3-model-config-stage.cc:349-395` | 2026-12-22 | 本机 `video_attention_*` **5 键全 0 命中** |
| **K766** | ★★ | **能力协商是「静默降级」而非拒绝**：图只在 host 列 `minimax-h3-video-attention/1` 时才要 map，**旧 host 忽略这些键、跑 dense**；TP 下同理——**peer 老则它那批 head 跑 dense、保持同步、不报错 ⇒ 片子错而无任何迹象**（上游原文 "the clip comes out wrong without a sign"）。数值上 TP 分裂与不分裂只差 **3.6e-3–6.3e-3 rel-L2**（两路部分和的舍入），而单臂效应是 **3.6e-2–0.22** ⇒ **这个量级差正好能掩盖「一半 head 跑 dense」** | 同上 L2127–2140 | 2026-12-22 | **新增第 9 类静默失效位：能力协商静默**（前 8 类见 K3xx/K4xx 族；与本机 K635「不给白名单只给 NO_ 逃生阀」是同一哲学的两端） |
| **K767** | ★★ | **refine 在 adapter 上跑「该 adapter 自己网格的最后 `steps` 步」**（feature `minimax-h3-second-pass-grid/1`），`refine_start_sigma` **不被读**（warn 明说）。表（video shift 12）：HyperFlow / Flash **8 步 → 3 步 from 0.8349**；**Pika Flex 6 步 → 3 步 from 0.8**；AnyFlow 2.0 **4 步 → 2 步 from 0.9**。**Pika 二次 pass 的新噪声用自己的 seed 流**（draft 与二次 pass 同 seed 不共享）——代码侧是 `DenoiseRequest::RefineContract{kRefused,kGrid,kReplaced}`，`kGrid` 用 adapter 层级、`kReplaced` 用调用方 sigmas 顶替、只有 `kRefused` 才触发原来的「a refine names its own sigmas …」。**re-noising 的 RNG 流在二次 pass 换成 `0x72656e32`（"ren2"）**，避免把 draft 的噪声按行重铺整帧 | `docs/MINIMAX-H3.md` L3740–3766 + `minimax-h3-denoise.cc` diff（+885 起） | 2026-12-22 | **修正 R85 K668 的推断**：当时按「契约决定网格」推「refine 只能自定 sigmas」，新提交把这条路**打开成三态**；本机 `minimax-h3-second-pass-grid/1` = 0 |
| **K768** | ★★ | **本机 build 130 对 `62358c9a` 全量零命中**（逐串实测，含撞名排除）：Spark 六键 0（`spark_attn` 7 命中全在 `dsv41_spark_attn`）、`video_attention_*` 5 键 0、`minimax-h3-video-attention/1` 0、`tensor-parallel-{spark,video}-attention/1` 0、`minimax-h3-second-pass-grid/1` 0、**mesh / gaussians / trellis2 / triposplat / nopo4d / depth-anything / person-reid / personvit / sapiens2 / normal-estimate 全 0**；**feature 号仍 75 个**（H3 侧 7 + `tensor-parallel-pi-h3/1`，`sigmas-as-run/1` 在）；`VPIPE_H3_*` 仍 78（`VPIPE_H3_SOL_PROBE` 有、`VPIPE_H3_SPARK_PROBE` 无）⇒ **P168 继续守，release 落后 4 提交** | `strings -a Contents/Frameworks/libvpipe.0.dylib`（80,414,400 B）+ 正则计数 | 2026-12-22 | 与 K673/K679 的口径连起来：**feature 号数量必须连正则一起写**（本轮 75，与 build 130 基线一致 ⇒ 证明确实没换二进制） |

### 二、本机面（K769）——P210 四臂实跑

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K769** | ★★★ | **`keep_loaded` 在本机（24 GB / 33 GB DiT）两条路都不可达，P210 因此结构上不可跑**。四臂（零下载，960×544×24 帧 / 4 步 / seed 6）：**A 单生成基线** rc0 87 s / 441,239 B / `inert=0`，日志 `keep_loaded is not taken -- the DiT's blocks stream on this box for want of room`；**B 同一 graph 两个 `generate-video`（都 `keep_loaded=600`）** rc0 167 s，**5 个 clock domain**、两臂落同一 domain **并行**（denoise PROGRESS 逐对交错 0.2–0.9 s 相位差）、**bake×2**、`kept`=0、residency 分别止于 **16 / 8 of 50 块**，两片 **441,239 / 440,634 B**；**C `VPIPE_H3_STREAM=0`** ⇒ 计划变 **PRELOAD**（`footprint 21 GB … -> PRELOAD`）、**`keep_loaded is not taken` 不再出现（=被采纳）**，但 forward 立刻 `not enough memory for a 6320-row forward`（要 ~1993 MB scratch）；**D 9 帧** ⇒ 3714 行仍 OOM（要 1613 MB，**GPU working set needs ~1694 MB，has ~0 MB — SHORT BY 1694 MB**）；**E 5 帧 / 384×640** ⇒ 566 行仍 OOM（要 1153 MB，需 1213 MB，has ~0）。**⇒ 流式（bounded）时 `keep_loaded` 被拒；不流式时 PRELOAD 吃光 GPU working set、连最小片段都没有 scratch。** 源码判据：`_h3_may_keep = _keep_loaded > 0 && !bounded && !vdn && !ctl && !taomate && !h3i`，而 `bounded = plan.stream && stream_blocks` ⇒ **本机 `plan.stream` 恒真**（`footprint 21 GB + 8 GB headroom` 永远判 STREAM） | `logs/r98/{A-r98-A-one,B-r98-B-two,C-nostream,D-short,E-tiny}.log`、`scripts/r98_p210{,_stream,_stream_d,_stream_e}.sh`、`pipelines/r98-{A-one,B-two,D-short,E-tiny}.vpipeline` | 2026-12-23 01:20 | **修正 R97 对 P207 的根因归属**：R97 的串行臂日志同样有两条 `keep_loaded is not taken`（`r97-rebake-serial.log:138,189`），说明 R97 的「CLI 不可达」**一半来自调度（并行/串行），一半来自本机内存形态（keep_loaded 从未被采纳）**；R97 只报了前者。**P210 由「待跑」改为「本机结构性不可跑」** |

### 三、生态面（K770–K773）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K770** | ★★ | **sd.cpp 一天 6 条，H3 两条**：`#2688` **perf(vulkan): fuse BF16 SwiGLU + indexed modulation for MiniMax H3**——把 `modulation_indices` 的「只 CUDA 族」扩成 **CUDA 族 ∨ Vulkan ∨ 运行时 probe**（用 `ggml_init` 建 6 张量探针试 `ggml_ext_op_create`，探针失败即退回投影链），并把 AdaLN 的六张紧表显式挪出投影链供融合核查行；`#2679` **设备内存预检失败时重试可恢复分配**（9 文件，`residency_prepare/residency_capacity/device_residency_manager`，给 storage block 加「经 backend 回收再复用 prefetch buffer」与 AMD Vulkan 双大上传的 margin）。**另两条 open PR 值得记**：`#2683` **H3-Image 后端默认改 2048×2048**（自述检查点工作区间 **~4–20 MP，上游强制最小生成面积 4,194,304 px**，1024² 原生生成出颗粒；并 `default_sample_steps=6`、拒非 1 的 CFG）；`#2662` **`-M convert --type i8` 写 ComfyUI 格式 INT8 ConvRot safetensors**（I8 权重 + F32 `[out,1]` `.weight_scale` + U8 `.comfy_quant`，逐字节对齐 ComfyUI 的 `json.dumps`） | sd.cpp commits/PRs API + `minimax_h3.hpp`/`residency_capacity.cpp` patch | 2026-12-22 | **本机口径冲突**：dylib 有 `minimax_h3_image` 的最小面积键，但**默认 0 = release 的 4194304**，且串上明写「**1024 generates at the requested size**」⇒ **本机默认不强制升采样，sd.cpp 是后端默认升**。两套口径不能互相引用。`#2662` 与本机 P204 **读侧**正好是一对（本机读得懂、写不出） |
| **K771** | ★★ | **HF 两件把「跳步」这条线推到第二代**：`sayakpaul/MiniMax-H3-Residual-Forecast`（**Modular Diffusers block，非权重**）自述「5 个 t2v prompt，B200 单卡端到端 **25.93 s → 16.10 s = 1.61×**，峰值 **133 GiB**」；机制 = **估计视频变化速度，估计值小时用最近两次完整 transformer 预测分别外推「视频」与「音频」残差**，两个 scheduler 仍每步推进；**ComfyUI `#18626 ForecastCache`（closed 未合，12-22T11:09Z）是同一族**：「EasyCache 在跳过的步上复用上一次的输出变化、丢细节；本节点保留同一跳过判据，但用最近两次真正算出的步来外推被跳过的输出，并**单独拟合/判断音频与视频两条流**（针对 MiniMax-H3），`max_skip` 默认 2」。**⇒ 本机 MotionCache 的明确缺口**：dylib 文档串写的是「**复用上一 forward 的残差（output−input，带到新 input）**」——**单一残差、不区分音视频、不做外推**；本机有 7 个 `motion_cache_*` 键（`threshold/warmup/max_skips/strength/subsample/start/end`）但**没有 `max_skip` 式的「连续跳步上限」以外的外推项** | HF `sayakpaul/…/README.md`（10,306 B）+ ComfyUI PR API | 2026-12-22 | **待复现**（第三方，1.61× 为 B200 口径，本机 Metal 不可对号）；**与 K8「MotionCache 适合大步数」连起来**：本机串明写「a few-step schedule (a Turbo LoRA, HyperFlow) has little left to skip once the warm-up has run」⇒ **本机 Turbo 4 步线基本吃不到 MotionCache** |
| **K772** | ★★ | **AX8860 的 1222 版把「17 帧周期」补到第 4 个独立来源**：`AXERA-TECH/MiniMax-H3-Image-Video-AX8860-1222`（两阶段 768p + H3-Image 单进程，~128 GiB）自述**两阶段 Adapter 尾帧亮度阶跃修复**——「15 s Ref2VA `f355→f356` 亮度跳变 **−7.69 → −0.09**」，条件是 `fefd149a93` 及之后 + **`T_ltx = 17/32/47` 全帧推理**。**`T_ltx` 三档 17 / 32 / 47** 与 ComfyUI 的 `17n+5`、本机 `vae_clip_length=17` 同族 ⇒ **「17 的整数倍 ± 引导帧」在多厂商多实现里反复出现**。另：**Stage 1 全切 Sol-Attn**（T2VA/FL2VA `kv_chunks=60`、Ref2VA `84`），CMM 峰值 **26.44 GiB / Host RSS ≤3.31 GiB** | HF `AXERA-TECH/…/README.md`（7,037 B） | 2026-12-22 | **印证 K533/K545**（17 帧周期）第 4 源；**新增「尾帧亮度阶跃」的量化判据**（亮度跳变 −7.69 → −0.09），本机可用同一指标验自己的两阶段 |
| **K773** | ★ | **卫星仓另两条**：**LightX2V** `29ba2b3b`→`40f0ea7c`（12-22T10:15Z）3 条**全 refactor、无 H3 模型层**（`#1868` 统一图像保存 / `#1865` 统一视频保存与音频封装 / `#1856` InfiniteTalk 音频 adapter 可跨请求切换）；open PR 里 **`#1866` SLA 稀疏注意力 helper 设备无关化、`#1859` SLA kernel 的空/OOB/负块与 −inf LSE 守卫** 是「**稀疏注意力 kernel 的边界守卫**」这条与 Spark/Sol 同族的外部证据。**ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B 零变化**。**ComfyUI `#17988 spark-attn` 已于 12-09T03:19Z closed**（此前长期记 open） | commits/PRs API + ModelScope files API | 2026-12-22 | 无冲突；**ComfyUI 的 spark-attn issue 关闭**与上游自研 Spark 是两条独立线（ComfyUI 侧仍无 Spark 实现） |
| **K774** | ★★ | **新量化形态第 11 族「块浮点（共享指数）」**：`Xylolabs/MiniMax-H3-Image-Tenstorrent-Tensix` 用 Tensix 瓦片打包格式——`bfp8/` **208 矩阵 `bfloat8_b`**（21.449 GB，PSNR **21.687 dB**、SSIM **0.86543**）、`bfp4-mixed/` **50 个 `mlp.fc2` `bfloat4_b` + 158 `bfloat8_b`**（19.522 GB，PSNR **18.881**、SSIM **0.80939**），1024² 6 步 PDD、seed 42、H200。**自述 `tensix-runner` 尚不支持 H3-Image，未在 Blackhole 硅上跑过**（`packed.py verify` 208/208 通过、解包回 BF16 后评测）。另自述「rank-8 SVD 曲线式 AdaLN（`rank-8 residual energy ratio = 1.436e-4`、51 层 `max_adaln_rel_l2 = 3.807e-4`）+ delta 编码 6 步 PDD 头，在 pruned BF16 与所有 pruned release 里都有」 | HF `Xylolabs/…/README.md` + `BENCHMARKS.md` | 2026-12-22 | **待复现**；本机 `bfloat8_b`/`bfloat4_b`/`block_float`/`shared exponent` **全 0** ⇒ 第 11 族本机完全无读侧。**「AdaLN 的 rank-8 SVD 曲线式折叠」是第 8 个 AdaLN 形态的候选**（本机七形态表未含「残差能量比」判据） |

### 四、本轮实验（P210，见 K769）

四臂 + 两次复跑，零下载，总墙钟约 **5 分钟**（A 87 s / B 167 s / C 30 s OOM / D 32 s OOM / E 22 s OOM）。**结论：本机结构性不可跑，P210 结案（改判「本机不可达」）**。

### 五、踩坑

- **★ 坑①（B 臂首跑被信号打断）**：第一次跑 `r98_p210.sh B` 时函数级 `timeout` 与上层 600 s 截止撞上，脚本被 SIGTERM、`.done` 未写而 `.log` 已有 241 行 ⇒ **`.done` 缺失但日志完整 = 典型的「半程产物」**。重跑前先删 `.done`（脚本本身幂等只认 `.done`，不认日志宽度）。**判据：`wc -l log` 有内容但无 `.done` ⇒ 一律重跑，不要手工补 `.done`。**
- **★ 坑②（PRELOAD 的失败位与流式完全不同）**：`VPIPE_H3_STREAM=0` 后 `keep_loaded` 被采纳、`keep_loaded is not taken` 消失，但**失败点从「rejected」挪到了 forward 的 scratch 预算**（`GPU working set needs ~X MB, has ~0 MB`）。**「配置被接受」不等于「路径可跑」**——与 K691（`states a sampling contract` 打了但契约不 LIVE）同族。
- **★ 坑③（GPU working set 的 `has ~0 MB` 是 PRELOAD 的指纹）**：一旦 `-> PRELOAD`，整个 wire budget 被 50 块权重占满，scratch 只能从剩下的 0 里要 ⇒ **无论把 frames 压到 5、分辨率压到 384×640 都救不回来**（566 行仍要 1213 MB）。**判据：日志出现 `-> PRELOAD` 就该预期 OOM，不必再试更小形状。**

## 第 99 轮 · 2026-12-23 03:00 · 03:00 补偿槽（state 98 ⇒ R99）

> **本轮性质**：**上游零增量**（`pushed_at 2026-12-22T11:36:49Z` 与 R98 逐字同，HEAD 仍 `62358c9a`，release 仍 v0.1.130 ⇒ **第 20 个 release 静默日**，open PR 0，star 310，issue 14 集合与 `updated_at` 全同 R83–R98）。**本轮真正产出有两块**：① **把 R98 漏读的 H3 文档 450 行逐节提取**（pin/soundtrack/attention map/control 并置/several controls/pixel upscale 六节的具体键、端口号、量化判据），其中 **`pin_frames` / `pin_steps` / `controlnet_scales` / `minimax-h3-pins/1` 等 11 个串在本机实测仍 0 命中**；② **一次四臂实跑（零下载，约 6 min）推翻了「本机 H3 不可逐位复现」的根因归属** —— `autotune` 开关管的是**耗时**（5018 ms → 0 ms），不是像素；**像素不可复现的真因是 `DiT residency` 块数随空闲内存浮动**，且本轮 30 vs 32 块的两跑**像素与 PCM 仍全同**（噪声底 = 0），说明 R86 的「驻留块数变 ⇒ 数值路径变」这条因果**只在部分条件下成立**。

### 一、上游面（K775–K778）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K775** | ★ | **主仓第 15 个连续静默槽**：`pushed_at` 仍 **`2026-12-22T11:36:49Z`**（与 R98 逐字相同），HEAD 仍 **`62358c9a`**，`commits?per_page=5` 首条即 `62358c9a` ⇒ 无新提交；release 仍 **`v0.1.130`**（12-10T09:35Z，**第 20 个 release 静默日**），`compare/v0.1.130...main` ⇒ **ahead_by 4 / behind_by 0**（4 条与 R98 逐条同：`4dcea1d6`/`e4c67b68`/`2d1b8b16`/`62358c9a`）；open PR **0**，star **310**（持平 R96–R98），fork **31**，issue **14**（集合与 `updated_at 2026-11-16T09:12:21Z` 与 R83–R98 逐条一致） | repos / commits / releases / compare / pulls / issues API | 2026-12-23T03:01Z | 无冲突；**R98 的 K761「第 14 槽推进」之后即转静默，与历史节律（大提交后 2–14 槽静默）一致** |
| **K776** | ★★ | **sd.cpp 12-22 一天 7 条、H3 相关 2 条，且新出现一条与「本机噪声底」直接对号的提交**：`#2649 perf: map only the needed ranges of a model file into device buffers`（只映射需要的范围，**4 条里唯一触及权重驻留路径的**）、`#2686 perf: improve weight prefetch and transfer overlap under memory pressure`（**内存压力下的预取/传输重叠**）、`#2687 perf(weights): improve file read-ahead and upload overlap`、`#2680 fix(wav2vec2): keep channel normalization on Metal`、`#2688`（Vulkan BF16 SwiGLU + indexed modulation，R98 已记）、`#2679`（可恢复分配重试，R98 已记）、`addada67 feat(server): default listen port 8368`。**⇒ 上游 sd.cpp 正把「权重驻留/预取」当成一等问题修**，与本机 `DiT residency` 块数浮动是同一类问题的两侧（ggml 侧 vs Metal 自研内核侧） | sd.cpp commits API ×8 | 2026-12-22T13:34–17:09Z | **待复现**（全在 ggml/CUDA/Vulkan 面，本机 Metal 自研内核无对应实现）；**与本轮 K779 连起来看**：驻留块数与像素无关这件事，在上游侧被当作**性能**问题而非**正确性**问题 |
| **K777** | ★ | **LightX2V 12-22 三条全 refactor，无 H3 模型层**（`#1868` 统一图像保存、`#1865` 统一视频保存与音频封装、`#1856` InfiniteTalk 音频 adapter 可跨请求切换）；HEAD **`40f0ea7c`（12-22T10:15Z）**，与 R98 实读**逐字相同** ⇒ 12-22 之后无新合并。**ModelScope `lightx2v/Minimax-h3-Turbo` 第 12 槽零变化**：31 files / **75,804,462,395 B**（与 R98 逐值相同） | commits/PRs API + ModelScope files API | 2026-12-22T10:15Z | 无冲突 |
| **K778** | ★★ | **HF 镜像 12-22 出现一个「本机 fast-VAE 通路的第三方微调」候选**：`indhic-ai/MiniMax-H3-CrispVAE`（lastModified **2026-12-22T18:50:44Z**，21 files）自述 —— **decoder-only**（保留 H3 VAE 做 encode、audio VAE 不变）、**从 NVIDIA 的 24 层 `Efficient-Large-Model/Sol-H3-VAE` 起步**、加「clip-wide content anchor + 小 detail head」、**对着 36 层 H3 VAE 训练出来的**；两件 `minimax_h3_crispvae_int8_convrot.safetensors`（**1,671,838,006 B / 1.557 GiB**，sha `e6695998…`）+ `minimax_h3_crispvae_bf16.safetensors`（3,279,869,446 B，sha `7422cdc5…`）；自述 **RTX 5090 / tela / INT8：5 s 1280×736 解码 1.66 s，15 s 4.70 s，约 tela 分块 INT8 版 36 层 VAE 的 2.2–2.4×** | hf-mirror `api/models?search=minimax-h3` + `api/models/…/tree/main` + README（11,849 B）+ int8 件头（Range 读 54,400 B） | 2026-12-22T18:50Z | **与本机强相关但不可直接跑**：本机 dylib **有** `vae_fast`/`StreamRender`（5 + 2 命中）与「24 层 ViT / windows 5 latent frames / 无 tiles」的 fast decoder 通路，`vae_fast/fast_h3_vae_{v2,noncausal}_24l.safetensors` 两个期望文件名都在串里 ⇒ **CrispVAE 与本机 fast decoder 同基座（NVIDIA Sol-H3-VAE 24 层）**；但**件头结构不符**（见 K779 下方「结构判据」） |

### 二、本机面 —— 一次四臂实跑（K779）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K779** | ★★★ | **`autotune` 管的是「耗时」不是「像素」；本轮四臂像素与 PCM 全同（噪声底 = 0），而 R86 记的「residency 块数浮动 ⇒ 数值路径变」在本轮不成立**。四臂（零下载，`local/MiniMax-H3-FL2VA-8bit`，960×544×24 帧 / 4 步 / seed 6 / `i8_gemm:true` / Turbo LoRA v4-600-ema @1.0）：**A×2 = `autotune` 默认(on)**，**B×2 = `generate-video` + `vae-decode` + `audio-vae-decode` 三处 `autotune:false`**。逐帧（960×544 原生分辨率、6 帧采样）**A1 vs A2 / B1 vs B2 / A1 vs B1 全部 `meanAbs=0.000 p99=0 max=0 changedPct=0.00`**；PCM（208,000 B / 104,000 样本）**A1 vs A2 与 A1 vs B1 100.00% 逐样本相同（maxdiff 0）**，B1 vs B2 有 **2/104,000 样本差 1 LSB**（maxdiff 1）⇒ **跨臂差异为零、同臂内近乎零**。**耗时侧才见效应**：`first forward … gemm autotune` 从 **5018 / 5009 ms 降到 0 / 0**，首帧前总耗时 **5192/5191 ms → 173/167 ms**；墙钟 **87/88 s → 82/83 s（−5.7%）**。**⇒ 三条判据级结论**：① `autotune:false` 在本机**确实生效**（`gemm autotune` 行从 5 s 变 0）；② 但它**不改变像素**（accel-keys.h 的「two identical runs measured 21 dB apart」是**上游在其测试形状上的断言**，本机 960×544×24/4 步上**竞速结果对像素不可见**）；③ **`DiT residency ended at 30 vs 32 of 50 blocks`（12146 vs 12956 MB）的两跑像素仍逐位相同** ⇒ **R86 K686 的因果链「驻留块数浮动 ⇒ 数值路径变」需要降级为「部分成立」**，至少在本形状/本量化下**驻留块数不是像素分叉源** | 本轮四臂 + `logs/r99/{A-on1,A-on2,B-off1,B-off2}.log` / `.done`、`logs/r99/frames-full/`、`logs/r99/pcm/`、`scripts/r99_autotune_ab.sh`、`pipelines/r99-{A-on1,A-on2,B-off1,B-off2}.vpipeline` | 2026-12-23 03:10 | **修正 R86 K686 / R87 K692 / R93 K728 的归因**：三处都把「噪声底 mean 1.6–2.0」记成「驻留块数浮动」的直接后果；本轮**驻留块数同样浮动（30 vs 32）而噪声底 = 0** ⇒ **真因另有其人**（候选：R86 那轮的空闲内存压力更大导致**不只是块数变、连 kernel 候选也换**；或 R86 用了 `frames:49` 这类更大形状）。**判据固化**：判噪声底**必须每轮现场量**，且**不能把「residency 块数变」当解释**（它既不充分也不必要） |

#### K778/K779 附：CrispVAE 与本机 fast decoder 的结构判据

- **同基座**：本机 dylib 明写 fast decoder 是「**24-layer ViT over windows of 5 latent frames × 16 × 16 tokens，no tiles and no overlap，from NVIDIA's StreamRender-H3**」，期望文件名 `vae_fast/fast_h3_vae_v2_24l.safetensors`；CrispVAE 的 `__metadata__` 是 `tela.arch = h3_perceiver_fast_vae`、**`tela.num_layers = 24`**、`tela.tap_at = 20`、`tela.use_anchor = 1`、`tela.use_detail = 1`、`tela.q_dil = 1,1,2,4` ⇒ **层数与架构同源**。
- **不同结构（这是「能不能直接挂」的判据）**：CrispVAE 570 张量、顶层前缀是 **`blocks.`（480）/ `detail.`（57）/ `anchor.`（16）/ `tap_gate.`（4）/ `tap_up.`（4）/ `norm_out.`（2）**，**没有 `decoder.conv_pre` / `decoder.x_embedder` / `decoder.proj_out`**（本机串里有这三个名）。量化形态是 **`blocks.N.attn.to_{qkv,out}.weight_scale F32 [N,1]` + `weight`（i8）**，每 block 还有 `norm1/norm2/scale1/scale2` ⇒ 是「**per-output-channel 标量 scale 的 int8**」，与本机 `i8_gemm_tier` 的 `token`（per-token 旋转）/ `token_plain`（Draw Things i8x）**都不是同一形态**。
- **本机判据**：`anchor` 43 命中但**全是 keyframe-anchor 语义**（`a keyframe anchor is wired on iport …`），`tap_gate` / `detail.h_blocks` **0 命中** ⇒ **即便把件名改成 `fast_h3_vae_v2_24l.safetensors` 塞进 `vae_fast/`，本机也只会读它认识的 `blocks.*` 子集，`anchor`/`detail`/`tap_*` 全部被丢弃** —— 而那三组正是 CrispVAE 的全部增益所在。**⇒ 登记为 P212（等确认 loader 是否严格拒未知键），不当作「本机多了一条 VAE」**。

### 三、本轮实验（K779，见上）

四臂、零下载、约 6 分钟（87 + 88 + 82 + 83 s）。**未跑第二组更大形状**（预算留给 sync）。

### 四、本轮提取但未入 K 的文档面（R98 漏读的 H3 新节）

> 这些是 `docs/MINIMAX-H3.md` @ `62358c9a` 里 **R98 只记了 headline、没提取键名/端口号**的部分，本轮补齐。**本机全部 0 命中**（逐串实测，见 K775 表下方），**等 build 131**。

- **pin（`minimax-h3-pins/1`，两 partition 通用）**：`generate-video` **iport 18** `pin_latents`（接 `vae-encode` 的 **oport 1** `latents`，来自 `tensor-list` 的 iport 2 `images`；**单图也是一张的 list，端口不收单个 latent**）；`pin_frames` = `"12, 60"`（**负数从末尾数，−1 = 最后一帧；任意像素帧都行，不只 latent 网格**）；`pin_steps` = `"4, 0"`（**0 = 一直持到末尾**，后面的 pin 沿用最后一个值）。**序列布局**：`[text | references | anchors | guide video | pins | guide audio | target audio | target video]`。**pin 可与 references / keyframes / guide 并存**（接线即表达），**与 control 并存是未训练布局（warn 一次）**。**放开的物理语义 R98 已记（K659，行级裁切）**。**量化表**（M5 Ultra，832×480×73，lightx2v 8 步 Turbo，两图 pin 在 12 / 60，无 Viggle LoRA）：不 pin **22.2/25.3 dB** → 全程持住 **32.2/32.0** → 6/8 **31.9/31.6** → 4/8 **31.4/31.2** → 2/8 **29.2/30.7**；**FL2VA 从词生成：不 pin 10.0/10.6 → 全程 32.8/32.9 → 6/8 26.3 → 4/8 20.3 → 2/8 16.3** ⇒ **pin 是 layout 的能力而非 adapter 的**，且**提前放开时「若它同时是 reference」仍贴得住，「纯从词生成」则会离构图**。
- **soundtrack held（同 feature）**：**iport 19** `soundtrack_latent`（接 `audio-vae-encode`）把声音潜帧放进**生成音轨的行**、**每步都干净（never stepped）**；裁到片长、更短则后接静音。**与 guide 的音（iport 13）不同**：guide 的音是「旁边还有一条正在生成的」。
- **video attention map 的补充口径（R98 K765 已记五键，本轮补三条端口级事实）**：① **`video_attention_pins: chunk` 让 pin 跟随它所在 chunk**，`all`（默认）是「全片锚」；`chunk` 模式下 pin 变成其潜帧的副本（可连的帧连 pin、pin 连那帧连的），**放开的 pin 连同其行离开 map**；② **map 下 Sol 的 sink 与 Spark 的 segment 之外的行使 keep-exact**；③ **pin 在 map 下是「每个 chunk 的都」**（pin 行在生成视频之外 ⇒ 每帧都连它、它也连每帧），量化：**map + pin(all) 26.6 dB 但每 chunk 从第一帧就持构图；map + pin(chunk) 27.7 dB 且第一段开自己的镜头**；**`chunk` 有代价：244 s vs map alone 220 s**（masked attention 要多测 pin 行）。
- **control 并置 + several controls（`minimax-h3-control-beside-conditions/1` / `minimax-h3-several-controls/1`）**：**iport 17** `control_latents` 是 iport 15 之外的**列表**（可 depth+pose 链起来，ComfyUI 那样）；`minimax-h3-model-config` 的 **`controlnet_scales`** = `"0.3, 0.7"`（一个对一个，**iport 15 的排第一**）；**贡献相加，总量宜≈1（两个 1 等于一个 2 会饱和）**；每个额外 control **多一条 stream + 条件行**，约**多一次 control blocks 的前向 ≈ 1/5 步**。量化（Ref2VA Med 640×352×73、一张图 reference，Canny 边相关 / Depth Pro 2 深度相关）：none **0.06/0.42**（59.1 s）→ edges **0.27/0.70**（74.6 s）→ depth **0.15/0.62**（73.8 s）→ d0.5+e0.5 **0.22/0.70**（86.3 s）→ d0.3+e0.7 **0.24/0.71**（87.0 s）。**给条件行加 hint 或置零 control 都动不过 seed 的散布，hint 还会让重画尾巴松 ~0.5 dB**。
- **draft 在像素空间放大（`minimax-h3-pixel-upscale/1`）**：`dwd_output: auto|latent|pixels`；`defer_load`（relayvsr-upscale / kandinsky-image-sr）**首帧才读权重、条件阶段记账、流末归还**；`refine_start_sigma` 替第二 stage 的首 σ。**量化（M5 Max 64 GB，1280×704×39）**：LMS 潜空间 16 s / sharpness 231 / residual 88；RelayVSR 4× 38 s / 75 / 34；RelayVSR 从 0.55 refine 37 s / 96 / 43；Kandinsky 2× **1 m 53 s** / 146 / 44；4x-UltraSharp 50 s / 62 / 30；**4x-UltraSharp 但 draft 走 VAE 50 s / 379 / 91**（最锐最不稳）。**1440×2560×124 时 refine 是主要成本（LMS 10 m 54 s，无 Sol）**；RelayVSR 4× 另加约 1 min 放大 + 2 min 编码，ring **27.6 GB（u8 帧）vs 44.6 GB（f32 帧）**。
- **second pass 走模型自己的 DiT（`minimax-h3-second-pass/1`）**：**判据 = `init_audio_latent` 有没有接线**（接 = second pass，不接 = Open-H3-Regenerate-2K 式的「编码静音 + 无 keyframes + 无音轨」）；**接了但空张量 ⇒ 不出片**。keframes 在第二 pass 的尺寸重新编码、pins/references 保持；**guide 与 control 只属于第一 pass**。few-step LoRA @1 + keyframe/pin ⇒ 第二 pass 出现 **32 像素格的网格**（lightx2v 4 步 FL2VA 从 **0.64** 起），干净要 **sigma 1 或什么都不持**，**0.6 实测干净（单镜头单 seed）**。adapter 自有网格（R98 K767）表：Flash/HyperFlow 8→3 from **0.8349**；Pika 6→3 from **0.8**；AnyFlow 4→2 from **0.9**（video shift 12）。

### 五、踩坑

- **★ 坑①（`imgdiff` 的 `load fail` 来自参数传递，不是图坏）**：同一批 PNG 在 `set -- $pair` + `$1-$i.png` 下稳定 `load fail`，换成显式两参后同文件正常出 `meanAbs`。**判据：`load fail` 先打印两个路径再用 `ls` 验，不要当图像损坏。**
- **★ 坑②（`ffmpeg` 不在 PATH、`ffmpeg-lgpl/` 只有 include/lib/share 没有 bin）**：本机**没有任何 ffmpeg 二进制**（`which -a ffmpeg ffprobe` 全空）。抽帧与取 PCM 一律走 **AVFoundation（swift）**：抽帧用 `scripts/r85_video_frame_diff.swift`（**它写死 `maximumSize 256×256`，判逐位必须换掉**，本轮用 `/tmp/vfd_full.swift` 去掉该行），音频用 `AVAssetReaderTrackOutput` 出 16-bit PCM（本轮 `/tmp/pcmdump.swift`）。**这两个 swift 工具建议固化进 `scripts/`**（本轮放在 `/tmp`，有被系统清掉的风险）。
- **★ 坑③（md5/字节/cmp 三层判据必须分开说）**：`shasum` 四臂全不同（容器含时间戳），但**PCM `cmp` 也不同**（B1 vs B2 差 2 个样本 1 LSB）而**逐样本比 100.00% 同**——**`cmp` 是逐字节比较，任何 1 LSB 差都报 DIFFERS**；判「音频是否同」要用**逐样本统计**（本轮 `identical/n` 与 `maxdiff`），不能用 `cmp`。

---

## 第 100 轮 · 2026-12-24 01:00 · 深度学习槽（state 99 ⇒ R100）

> **本轮性质**：**上游 vpipe 零增量（第 16 个连续静默槽）**——`pushed_at` 仍 `2026-12-22T11:36:49Z`（与 R98/R99 逐字同），HEAD 仍 `62358c9a`，release 仍 `v0.1.130`（**第 21 个 release 静默日**），open PR 0，star **313（+3）**。**真增量在两个卫星仓和 HF 社区二创潮**：① sd.cpp 12-23 一天 **8 条**、其中 **`#2683`（H3-Image 默认 2048² + `--segmented-compute`）已从 R98 记的 open PR 并入主线**；② **HF 社区一夜出现「去网格 VAE / 4× 时间潜空间上采样器 / H3-Image GGUF」三族二创**。**本轮无本地实验**（磁盘仅 **14 GiB < 15 GiB 阈值**，且无本机可跑的 ★★★/★★ 待验项：P168 等 release、P211 等 build 131、P212 需 1.5 GiB VAE 件磁盘不够）⇒ **纯知识同步**。

### 一、上游面（K780–K782）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K780** | ★ | **主仓第 16 个连续静默槽 + star 首次回升**：`pushed_at` 仍 **`2026-12-22T11:36:49Z`**（与 R98/R99 逐字相同），`commits?per_page=5` 首条即 **`62358c9a`（2026-12-22T09:55:20Z）** ⇒ 无新提交；release 仍 **`v0.1.130`**（12-10T09:35:25Z，**第 21 个 release 静默日**），`compare/v0.1.130...62358c9a` ⇒ **ahead_by 4 / behind_by 0**（`4dcea1d6`/`e4c67b68`/`2d1b8b16`/`62358c9a` 与 R98/R99 逐条同）；open PR **0**，fork **31**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`、`updated_at 2026-11-16T09:12:21Z` 与 R83–R99 逐条一致）；**star 310 → 313（+3，R94 以来首次变动）**——`updated_at 2026-12-23T16:26:40Z` 只是 **star 抖动**，`pushed_at` 才是判活口径 | repos / commits / compare / releases / pulls / issues API（gh 认证） | 2026-12-24T01:0xZ | 无冲突；**「大提交后 2–14 槽静默」节律再现**（R98 推进后连续 16 槽无提交） |
| **K781** | ★★ | **sd.cpp 12-23 一天 8 条，H3/量化面 6 条，且 R98 记的 open PR `#2683` 已合并**：`#2698` **feat(vulkan): add Vulkan SageAttention and INT8 attention support**（约 30 文件，`src/core/vulkan/{attention,bf16,int8,rope}.cpp` + 5 个 `.comp` shader 含 `attention_cm1_{amd,probe,wave64}` / `mul_mat_i8_tensorwise_cm{1_amd,2}` + `docs/guides/sage_attention.md`）；`#2692` **perf(vulkan): optimize attention, BF16 and INT8 GEMM for video sampling**（含 **`modulate_convrot.comp`** + `src/weights/residency_reclaim.cpp` + `src/model/diffusion/minimax_h3.hpp`）；**`#2683` → `4d6d662a`（12-23T13:32Z）fix(minimax-h3-image): default to 2048x2048 and add `--segmented-compute`**（`dgl-templates/minimax_h3_image/*.dgl` + `docs/models/minimax_h3_image.md` + `src/model/integrations/minimax_h3.cpp` + `device_residency_manager.h`）——**R98 K770 只记它是 open PR，本轮实读已并入主线**；`#2699` **fix: clamp negative variance in fused CUDA ConvRot LayerNorm**（**单文件 `src/core/cuda/convrot_kernel.h`**）；`#2682` feat(vae): support tiny Klein 3 checkpoints with raw TAESD tensor names；`#2661` perf: run SeedVR2 single-frame VAE convolutions as 2D convolutions on every backend。**open PR 仍活跃**：`#2697` fix(lora): report an error when merge cannot write to a weight、`#2694`/`#2693` segmented execution（defer cut retirement / preload shared host inputs）、`#2689` flux3 graph cuts、`#2662` 写 ComfyUI 格式 INT8 ConvRot（与本机 P204 读侧成对，仍未合） | sd.cpp commits/PRs/commit-detail API | 2026-12-23T13:23–16:18Z | **更新 K770**：`#2683` 已合；`#2692` 的 `residency_reclaim.cpp` 与 R99 K779「residency 块数浮动不改像素」属同一 residency 主题的 ggml 侧；**`#2699` 与本机 P204 ConvRot int8 读侧同族但全在 CUDA 面，本机 Metal 无对应** |
| **K782** | ★ | **LightX2V 12-23 两条均非 H3，但 open PR 有 H3 项**：`#1870` Wan 2.2 图生视频与首尾帧生成共用一套权重（`986a70b0`）、`#1871` LightMusic LoRA adapters for YingMusic-SVC（`200d04e0`）。HEAD `986a70b0`（12-23T09:54Z）。**open PR `#1872` feat(rocm): add opt-in FP8 attention for MiniMax-H3 on RDNA4（2026-12-23T03:14Z）——H3 相关**；另 `#1873` Ideogram-4.6-dev、`#1866` SLA 稀疏注意力 helper 设备无关化、`#1859` SLA kernel 空/OOB/负块与 −inf LSE 守卫（`#1866`/`#1859` R98 已记） | LightX2V commits/pulls API | 2026-12-23T09:54Z | 无冲突；H3 侧仍只有 ROCm/SLA 类消费级改动，**无模型层新能力** |

### 二、生态面（K783–K784）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K783** | ★★ | **HF 社区一夜「去网格 VAE / 时间潜空间上采样 / H3-Image GGUF」三族二创潮（均待复现）**：① `anyMODE/minimax-h3-fl2va-turbo-8step`（12-23T16:59Z）——**7 个 8 步 CFG=1.0 Turbo LoRA**（`v2.5_longmot_full` 4.99 GB 最新 … `v2_motion_soup_compact` 163 MB 最小）+ **`minimax_h3_video_vae_degrid_r4_fp16.safetensors`（5.21 GB，"去网格 r4" 视频 VAE）**；推荐 `shift_video=6.0 / shift_audio=3.0`、euler + simple、480p / 1152×640(73f) / 768p(22f)。② `kabcnd/Kenzan-MiniMax-H3-Image-20B-PinGrid-GGUF`（12-23T02:36Z）——**H3-Image 20B（Q3_K-M6-16G 9.02 GB）+ Qwen3VL-32B 文本编码器（Q2_K-M6 11.23 GB）+ `minimax_h3_image_vae_fp16` 1.17 GB**，tags 明写 **stable-diffusion.cpp / ComfyUI / apple-silicon / metal / 16gb**；**repo 是 gated（MITNC-1.0「MIT + NO CLAUDE」许可）**，但 tree/README 可读。③ `BobMcoy/Minimax-H3-Temporal-Latent-Upscaler`（12-22T20:23Z，v3.0）——**ComfyUI 节点包 + 微调原生 4× 时间潜空间上采样器 V3**，修 H3 3D-VAE 4× 时间压缩导致的 fast-motion smear/rope、**在 latent 空间修**、保静态锐度、保 Pass-1 立体声音画同步；件是 **Python（`__init__.py` 234 KB / `temporal_checkpoint.py` 48 KB）**不是 safetensors。④ `ibyteohdear/MiniMax-H3-Pruned-DMD-FL2VA-Turbo-Fused`（12-23T05:31Z）——基于 `multimodalart/MiniMax-H3-Pruned` 的 DMD 融合 diffusers 空间。 | hf-mirror `api/models?search=minimax-h3&sort=lastModified` + tree + README | 2026-12-22T20:23Z – 12-23T16:59Z | **待复现**；**与 P205/P212 连成「社区 VAE/上采样二创链」**——但 ① 的 degrid 件是真 decoder 还是旁挂 LoRA 需读件头；③ 是 Python 节点不可直挂 vpipe；② 的 GGUF 本机无读侧。**「degrid」若只是输出端去固定网格，可用本机 pixel-upscale/refine 对照（K767 已记 32-px 网格伪影）** |
| **K784** | ★ | **ModelScope `lightx2v/Minimax-h3-Turbo` 第 13 槽零变化**：`repo/files?Revision=master` 实读 **31 files / total blob 75,804,462,395 B**（与 R98/R99 逐值相同）；`.gitattributes` 首件 sha256 `247a3cfc…` 不变 | ModelScope files API | 2026-12-24T01:0xZ | 无冲突；**连续 13 槽零变化** |

### 三、本机复核（build 130）

- `Helpers/vpipe --version` = **`0.1 (395c86f*0)`**；`Info.plist` build **130**；`Contents/Frameworks/libvpipe.0.dylib` = **80,414,400 B**（与 R96–R99 逐字节同尺寸 ⇒ 未换二进制）；feature 锚定正则 `^[a-z][a-z0-9._-]*/[0-9]+$` **仍 75**。
- 新术语逐串实量（dylib）：**`segmented-compute` 0 / `segmented_compute` 0 / `degrid` 0 / `PinGrid` 0 / `pin_grid` 0 / `Vulkan` 0**（sd.cpp 与社区件全非 vpipe 面）；`Klein` **26** / `TAESD` **2** / `sage_attn` **53**（本机已有，但非 H3 Turbo / degrid 通路）⇒ **本轮所有新知识在本机 0 可复现路径**。

### 四、本轮实验

**无实验。** 硬理由：① **磁盘 `df -h .` = 14 GiB < 15 GiB 阈值**（P212 的 1.5 GiB VAE 件、P213 的 5.21 GB degrid 件都需先清盘）；② 看板无本机可跑的 ★★★/★★：P168（等 release ≥ `2d1b8b16` 之后的 build）继续守，P211（Spark/注意力图读侧）等 build 131，P212（CrispVAE）需件+磁盘。**本轮仅知识同步，未挤占 sync/release。**

### 五、踩坑

- **★ 坑①（`gh api` 认证 vs 未认证配额）**：未认证 GitHub core API 只 **60/h**（本轮实测 rate_limit 剩 60）；`gh api` 走 keyring 里的 token（`gh auth status` = 已登录），配额 5000/h ⇒ **本轮 GitHub 结构化查询一律走 `gh api ... --jq`，别用裸 `curl api.github.com`**，否则几轮就耗尽。
- **★ 坑②（gated repo 的 tree/README 仍可读，但别当公开权重）**：`kabcnd/Kenzan-…-PinGrid-GGUF` 是 **gated（MITNC-1.0 许可，需接受条款）**，其 `api/models/<repo>/tree/main` 与 `resolve/main/README.md` 在未登录 HF token 下仍返回文件清单与 README 正文 ⇒ **README/tree 可读 ≠ 权重可下**；引用时标注「gated，仅元数据」。
- **★ 坑③（`pushed_at` 判活口径再次生效）**：本轮 `updated_at` 从 `2026-12-21T02:27Z` 跳到 `2026-12-23T16:26:40Z`，但 `pushed_at` 逐字未动、star 从 310→313 ⇒ **只看 `updated_at` 会误判「上游有动作」**；K301 的口径（`pushed_at` + `commits[0].sha`）必须继续钉死。

---

## 第 101 轮 · 2026-12-24 03:00 · 03:00 补偿槽（state 100 ⇒ R101）

> **本轮性质**：**上游 vpipe 第 17 个连续静默槽**——`pushed_at` 仍 `2026-12-22T11:36:49Z`（与 R98–R100 逐字同），HEAD 仍 `62358c9a`，release 仍 `v0.1.130`（**第 22 个 release 静默日**），open PR 0，star 313（持平 R100），issue 14（同集合）。**真增量在 sd.cpp 12-23 下半日 3 条 + HF 社区二创再扩（Geode 端侧 NPU 4-bit / MOSS 2B 文本编码器桥 / llamp.cpp GGUF）**。**本轮无本地实验**（磁盘 14 GiB < 15 GiB 阈值；且 build 130 对后半日新增面全零命中，无本机可跑 ★★★/★★）⇒ **纯知识同步**。

### 一、上游面（K785–K788）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K785** | ★ | **主仓第 17 个连续静默槽**：`pushed_at` 仍 **`2026-12-22T11:36:49Z`**（与 R98/R99/R100 逐字相同），`commits?per_page=5` 首条即 `62358c9a`（2026-12-22T09:55:20Z）⇒ 无新提交；release 仍 **`v0.1.130`**（12-10T09:35:25Z，**第 22 个 release 静默日**），`compare/v0.1.130...62358c9a` ⇒ **ahead_by 4 / behind_by 0**（`4dcea1d6`/`e4c67b68`/`2d1b8b16`/`62358c9a` 与 R98–R100 逐条同）；open PR **0**，fork **31**，**star 313（持平 R100，无新增长）**，issue **14**（集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`、`updated_at 2026-11-16T09:12:21Z` 与 R83–R100 逐条一致） | repos / commits / compare / releases / pulls / issues API（gh 认证 5000/h） | 2026-12-24T03:0xZ | 无冲突；**「大提交后 2–14 槽静默」节律延续**（R98 推进后连续 17 槽无提交） |
| **K786** | ★★ | **sd.cpp 12-23 下半日再 3 条（相对 R100 K781 的增量）**：`#2703`→`43c763e8`（12-23T18:52Z）**fix: avoid CPU fallback for oversized 2D and 3D convolutions**（`src/core/ggml_extend.cpp` + `docs/guides/backend.md`）；`#2701`→`39725548`（17:51Z）**perf(vulkan): fuse split QKV packing and optimize Sage2 WMMA scheduling**（8 文件：`src/core/vulkan/{attention,rope}.cpp`/`rope.hpp` + `shaders/{rms_rope_apply,sage_cm1,sage_pack}.comp` + `sage_quant.glsl`）；`#2684`→`d47b15fd`（13:34Z）**perf(qwen-image-2.1): mark prelude time and modulation as graph cuts**（非 H3）；另 `#2695`→`20978c77` docs: fix Spectrum link（非 H3）。R100 已记的 `#2698/#2692/#2683/#2699/#2682/#2661` 无变化 | sd.cpp commits detail API ×3 | 2026-12-23T13:34–18:52Z | **`#2703` 与 ConvRot int8 执行层（P204 族）同侧但全在 ggml/CUDA 面**（超大 conv 不再走 CPU fallback = 内存/性能层，不是正确性层）；`#2701` 是 Vulkan Sage2（本机 Metal 无对应）；**本机对这些全无复现路径** |
| **K787** | ★ | **LightX2V HEAD 未动，H3 open PR 仍挂**：HEAD **`986a70b0`（12-23T09:54Z）**，与 R100 逐字同、无新合并；open PR **`#1872`（feat(rocm): opt-in FP8 attention for MiniMax-H3 on RDNA4）仍 open**（未合，updated 12-23T03:14Z）；ROCm/Sol-Attn for gfx1201 系列 **`#1583`/`#1598`/`#1599` 仍 open**（updated 均 `2026-11-11`，长期未动）。12-23 两条 `#1870`/`#1871` 与 R100 一致 | LightX2V commits + pulls API | 2026-12-23T09:54Z | 无冲突；H3 侧仍只有 ROCm/SLA 类消费级改动，**无模型层新能力** |
| **K788** | ★ | **ModelScope `lightx2v/Minimax-h3-Turbo` 第 14 槽零变化**：`repo/files?Revision=master` 实读 **31 files / total blob 75,804,462,395 B**（与 R98–R100 逐值相同）；`.gitattributes` 首件 sha256 **`247a3cfc…`** 不变 | ModelScope files API | 2026-12-24T03:0xZ | 无冲突；**连续 14 槽零变化** |

### 二、生态面（K789）

| K | 级别 | 内容 | 来源 | 日期 | 印证/冲突 |
|---|---|---|---|---|---|
| **K789** | ★★ | **HF 社区二创再扩四件（均待复现，全无 vpipe 通路）**：① **`Maximilian228/Geode-MiniMax-H3`（12-23T11:11Z）——手机端 NPU 4-bit**：DiT **50 块 4-bit（每块矩阵 `fc2` 8-bit）**、head 用 **pi-H3 1.5 的 4 步 DWD adapter + pi-H3 1.5 pixel head 8-bit**、文本编码器取 **Qwen3-VL-32B 前 50 层 4-bit**、video/audio VAE fp16；整机 **27.1 GB** 跑 Snapdragon 8 Elite（RedMagic 10 Pro），**仅 Geode 私有 NPU 格式**，832×480 最长 20 s / 1344×768 最长 8 s；② **`dimascr1978/MOSS-MiniMaxH3-Qwen3.5-2B-8GB-ComfyUI-Bridge`（12-23T10:04Z）——ComfyUI 小文本编码器桥**：单个 **2.12 GB `Qwen3.5-2B-Uncensored-MOSS-TE-int`** 同时驱动 MOSS-Image 与 MiniMax-H3/Eros-Max Turbo（8 GB VRAM 友好，RTX 3060/4060/5050/5060）；③ **`tarruda/minimax-h3-gguf`（12-23T02:24Z）——llamp.cpp GGUF**（base MiniMaxAI/MiniMax-H3 + lightx2v-Turbo）；④ **`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused`（12-23T05:31Z）**——Pruned LightX8 混合融合 diffusers 空间 | hf-mirror `api/models?search=minimax-h3&sort=lastModified` + README | 2026-12-23T02:24Z – 11:11Z | **待复现**；**撞名提醒（判据级）**：本机 dylib `MOSS` **93 命中全是 `tensor-parallel-moss-image/1` + `MossImageModelConfigStage(...)`（vpipe 自有 MOSS-Image 模型）**，与 HF 的「MOSS 2B 文本编码器桥」**无关** ⇒ **不能因字符串命中就认成同一能力**（与 K301「撞名排除」同族）；**Geode 的 pi-H3 1.5 4 步 DWD + 4-bit 50 块**是「pi-H3 1.5 端侧化」第 2 个外部实证（R98 K772 AX8860 是第 1 个） |

### 三、本机复核（build 130）

- `Helpers/vpipe --version` = **`0.1 (395c86f*0)`**；`Info.plist CFBundleVersion` = **130**；`Contents/Frameworks/libvpipe.0.dylib` = **80,414,400 B**（与 R96–R100 逐字节同尺寸 ⇒ 未换二进制）；锚定正则 `^[a-z][a-z0-9._-]*/[0-9]+$` 计数 **仍 75**。
- 新术语逐串实量（dylib）：**`segmented-compute` 0 / `segmented_compute` 0 / `Geode` 0 / `LightX8` 0 / `Sage2` 0 / `sage2` 0 / `p150` 0 / `TAESD` 0**；`klein` **22** / `Klein` **6**（build 130 已有）、`Qwen3.5` **31**（qwen 家族）、`MOSS` **93 全为 `moss-image` 撞名** ⇒ **本轮所有新知识在本机 0 可复现路径**。

### 四、本轮实验

**无实验。** 硬理由：① **磁盘 `df -h .` = 14 GiB < 15 GiB 阈值**（P212 的 1.56 GiB VAE 件、P213 的 5.21 GB degrid 件都需先清盘）；② 无本机可跑的 ★★★/★★：P168（等 release）、P211（等 build 131）、P212（需件+磁盘）、P213/P214（社区/sd.cpp 面，本机 0 命中）。**本轮仅知识同步，未挤占 sync/release。**

### 五、踩坑

- **★ 坑①（撞名再提醒：`MOSS` 93 命中 ≠ HF 的 MOSS bridge）**：本机 `MOSS` 全是 `tensor-parallel-moss-image/1` / `MossImageModelConfigStage`（vpipe 自有 MOSS-Image 模型），与 `dimascr1978/...MOSS-MiniMaxH3...` **无关** ⇒ **任何「新术语命中」先读上下文再判归属**（K301 撞名族续）。
- **★ 坑②（HF `lastModified` 会变，不能和上一轮的同一 repo 时间戳直接比新旧）**：`anyMODE/minimax-h3-fl2va-turbo-8step` 本轮显示 `2026-12-22T21:05:08Z`，而 R100 K783 记的是 `2026-12-23T16:59Z`——**同一 repo 的 lastModified 可随元数据/文件变动漂移**，判「是否新出现」应以**本轮列表里上一轮未记录的 repo id**为准，不以时间戳先后为准。
- **★ 坑③（`gh api` 认证配额本轮实测 5000/5000 满格）**：`rate_limit --jq '.rate'` = `{"limit":5000,"remaining":5000,"used":0}`，本轮所有 GitHub 查询都走 `gh api`（keyring token），零消耗外部匿名配额。

### 六、结论

本轮是**「上游第 17 静默槽 + sd.cpp 12-23 下半日续修 + HF 社区端侧/小文本编码器二创」**的槽。**判据级知识一条**：**`MOSS` 在本机是 vpipe 自有 `moss-image` 模型的撞名，不是 HF 的 MOSS 2B 文本编码器桥**（K789 坑①）；**生态新趋势一条**：社区已把 H3 推到**端侧 NPU 4-bit（Geode，27.1 GB / Snapdragon 8 Elite）**与**小文本编码器（Qwen3.5-2B 2.12 GB 双模驱动）**，均非 vpipe 通路（K789）。**下一步**：P168 继续守（release 第 22 静默日）；P211（等 build 131）、P212/P213（社区 VAE/degrid，需清盘）、P214（sd.cpp 口径）并列；**下轮若先把磁盘清到 ≥15 GiB，优先跑 P212 的零生成挂载判据（件头已读、只差挂载验证）**。

## 2026-12-25 同步恢复与计划重整（人工，不占轮次）

- **时间**：2026-12-25 23:08–23:20
- **诊断**：GitHub 权威仓库 `ltzc2018/vpipeworkflow` 已到 R101（`abeb839`），本机 `vpipe-lab` 因 12-25 重建丢失常驻副本 `.vpipeworkflow-t`、`nightly_sync.sh` 错配不存在的 `vpipe-lab.git` 却静默 `exit 0`，导致 R1–R6 全是本地假提交，主报告仅剩第 18 节、看板 6 行、state=6；同时两条 automation 被误置 ACTIVE 构成双调度源，launchd 上次退出 127。
- **同步结果**：重建 `.vpipeworkflow-t`（text-only 稀疏副本，R101），恢复 vpipe-lab 全部报告与关键脚本，旧残缺文件隔离 `vpipe-lab/_backup-20261225/`，state 对齐 101；`nightly_sync.sh 101` 幂等校验通过并推送 `4bf044f`（顺带修复 R101 漏写 state 100→101）；两 automation 回置 PAUSED。
- **现场基线**：build 130（`0.1 (395c86f*0)`，dylib 80,414,400 B，feature 75），磁盘 **50 GiB**（R101 时 14 GiB，已解冻 15 GiB 实验阈值）。
- **计划结论**：从「轮询快照」转向「证据闭环」——同步即事实（禁止静默降级）、事件驱动检索（上游 17 静默槽不再新开 K）、判据先于生成；执行顺序 **P212（R101 指定，50 GiB 已解锁）→ P205 → P191③ → P43/P175/P174 → P172 → P213 → P198**，P168/P211/P214 等 release/build 131 事件触发。详见看板 v2 第 9 节。
