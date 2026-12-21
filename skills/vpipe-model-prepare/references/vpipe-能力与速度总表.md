# vpipe 能力与速度总表

> 实测机型：**Mac mini M5 Pro / 24 GB 统一内存 / 15 核 GPU / macOS 27.2**
> 数据来源：`vpipe-H3-部署与测试报告.md` 第 5–18 节实测记录（均为本机真实跑分）
> 整理时间：2026-11-18
> 原则：**所有速度均为实测值**，不做理论外推；外推值单独标注。

---

## 0. 一句话总览

| 维度 | 结论 |
|---|---|
| 出图 | 17.6 – 49.5 秒/张，1024² 级，**最快是 Boogu 图生图** |
| 出视频 | 480p/544p 短片 **5.8 – 9.6 分钟**；768p **13.4 – 81 分钟** |
| 实时预览 | **22 秒**就能看到第一帧画面（低清），成片照跑不误 |
| 核心瓶颈 | 不是 GPU，是**前向行数**：行数 ≈ 305 × 帧数（768p） |
| 加速手段 | 4 步蒸馏适配器省一半时间且画质不降；多参考里**加视频最贵**（×3 耗时） |

---

## 1. 出图能力

| 能力 | 模型 | 规格 | 实测耗时 | 峰值内存 |
|---|---|---|---:|---|
| **图生图 / 参考图编辑** | Boogu-Image-0.1-Edit-Turbo（10B，4 步 DMD） | 576×1024 单参考 | **25.7 s** | 23.9 GB（DiT 与 VAE 不同时驻留） |
| 同上 | 同上 | 1024×1024 单参考 | **32.6 s** | 同上 |
| 同上 | 同上 | 1024×1024 **双参考** | **26.1 s** | 同上 |
| 同上 | 同上 | 384×1024 单参考 | **17.6 s** ← 全场最快 | 同上 |
| **文生图** | Z-Image-Turbo（6B 蒸馏，8 步 no-cfg） | 1024×1024 | **42.5 s** | — |
| 同上 | 同上 | 864×1536 竖版 9:16 | **45 – 46 s** | 20.1 GB |
| **文生图** | Krea-2-Turbo（8 步 euler+simple） | 1024×1024 | **49.5 s**（另测 46.9 s） | — |

**要点**

- 图生图比文生图**快 1.4–2.8 倍** —— Boogu 是 4 步 DMD 蒸馏，文生图两个模型都是 8 步。
- **Boogu 的参考图走 Qwen3-VL 语义条件，不走 latent**，所以它约束的是「内容/结构」，不是逐像素复制。
  每张参考图必须各接一个 `image-resample`；调度器必须 `boogu_v1`；CFG 固定 1。
- 多参考在 Boogu 上**几乎免费**：2 张参考 26.1 s vs 1 张 32.6 s（还更快，因为分辨率不同）。
- Krea-2 官方基准是 M5 Pro **20 核** 35 秒，本机 15 核实测 49.5 秒 —— 耗时比 1.41× ≈ 核数比 1.33×，符合「耗时随 GPU 核数近似线性缩放」。

---

## 2. 出视频能力（MiniMax-H3，**全部自带声音**）

### 2.1 常规规格（480p / 544p，124 帧 = 5.18 秒）

| 能力 | 模型 / 路线 | 分辨率 | 步数 | 实测耗时 |
|---|---|---|---:|---:|
| **文生视频 t2v** | FL2VA-8bit + Turbo-LoRA v4 | 960×544 | 4 | **5 分 50 秒**（350 s） |
| **第 10 轮官方基准 (2026-11-19)** | 960x544, 124f, 6步 | — | — | **5m00s**（M5 Pro 官方基准） |
| **文生视频 t2v** | FL2VA-8bit + Turbo-LoRA v4 | 960×544 | 6 | **8 分 01 秒**（481 s） |
| **首帧图生视频 i2va** | FL2VA-8bit + Pika H3 Flex fl2va | 832×480 | 6 | **5 分 59 秒**（359 s） |
| **参考生视频 Ref2VA** | Ref2VA-8bit + Pika H3 Flex ref2va | 832×480 | 6 | **6 分 49 秒**（409 s） |
| **首尾帧插值** | FL2VA-8bit + Turbo-LoRA | 960×544 | 5 | **8 分 41 秒**（521 s） |
| **参考生视频（HyperFlow）** | Ref2VA-8bit + HyperFlow 8 步 flow-map | 832×480 | 8 | **8 分 54 秒**（534 s） |
| 参考生视频（官方 ref2va-like） | FL2VA-8bit + VDN 线性分支 + Turbo | 960×544 | 6 | **8 分 20 秒**（500 s） |

### 2.2 高规格（768p = 1344×768）

| 组 | 配置 | 帧数 | 步数 | 实测耗时 | 前向行数 |
|---|---|---:|---:|---:|---:|
| **R4 4step** | `4step-768p-v1.2`（**推荐**） | 124 | 4 | **13 分 26 秒**（806 s） | 19 378 |
| **R1 shift6** | `8step-768p-split`，shift 6.0 | 124 | 8 | **29 分 34 秒**（1 774 s） | 37 804 |
| R2 shift12 | 同上，shift 12.0 | 124 | 8 | 28 分 47 秒 | 37 804 |
| **R5 long241** | 同 R1 | **241（10.13 秒）** | 8 | **1 小时 21 分**（4 860 s） | 73 480 |
| R3 544p | 降分辨率对照 | 124 | 8 | 9 分 35 秒（575 s） | 19 378 |

**768p 的性价比结论**

- **4 步 v1.2 = 8 步的 45.5 % 耗时，画质不降** → 要 768p 就要用 4 步适配器，且 `steps` 必须同步改成 4，否则静默劣化。
- 768p 换 3.33× 细节，代价是 3.09× 时间（对比 544p）。
- 768p 每行 0.0469 s；241 帧时劣化到 0.0669 s/行（**+43 %**，73K 行把 wired pool 压紧了）。

### 2.3 多参考组合（Ref2VA）

| 组 | 参考构成 | 条数 | 前向行数 | 实测耗时 |
|---|---|---:|---:|---:|
| A | 1 图 | 1 | 16 999 | **6 分 48 秒** |
| B | 2 图 | 2 | 19 073 | **8 分 01 秒** |
| C | 2 图 + 1 视频 + 1 音轨 | 3 | 36 329 | **20 分 28 秒** |
| D | 3 图 + 1 视频 + 1 音轨 | 4 | 38 396 | **19 分 35 秒** |

**加一条参考视频 → 行数 ×2.14、耗时 ×3；再加一张图只涨 6.5 %。贵的不是图，是视频。**

---

## 3. 视频超分（FlashVSR，本机原生 Metal）—— 第 6 轮新增能力

vpipe 上游自带原生 Metal 视频超分，**不升 main 就能跑**（本地 build `33cda00` 已含 stage）。

| 项 | 实测值 |
|---|---|
| 引擎 | FlashVSR v1.1（原生 Metal，4×） |
| 输入 → 输出 | 320×192 → **1280×768**（25 帧，8k+1，k=3） |
| **耗时** | **45.5 秒**（`PipelineRuntime` 原话） |
| 内存 | 携带 ~8 483 MB / 合计 ~11 372 MB（24 GB 机器 ✅） |
| 权重 | ModelScope `kuohao/FlashVSR-v1.1` **6.953 GB**（8 文件） |
| 几何契约 | 输出宽高须为 **128 的倍数**，帧数 8k+1（v1.1 ≥25），输出 = 4× 源 |

**★★ 量化判决：细节生成器 ≠ 保真放大器**

| 指标 | A 臂（lanczos 插值） | B 臂（FlashVSR） | 对真值（原始 768p） |
|---|---:|---:|---|
| 纹理量（中值滤波后） | 13.0 | **163.80** | 真值 144.9 |
| SSIM vs 真值 | **0.946253** | 0.895679 | — |
| PSNR vs 真值 | **32.24 dB** | 28.19 dB | — |
| HF jitter | — | — | B 臂**超过真值 6.1%** |

→ **纹理量 12.6× 插值，但 SSIM / PSNR 双双低于纯插值**。
→ 结论：**FlashVSR 能造出锐利的细节，但造不出原片没有的细节**；
**评价 AI 超分必须双口径（SSIM + 纹理量），单看锐度会误判**。
→ 因此「480p 生成 + 超分补 1080p」这条路线**画质净负**，已改判。

**内存红线**：1920×1152 需 ~20 GB（本机 24 GB 装不下）→ 目标定在 1280×768（面积的 44 %）。

---

## 4. 实时预览（TAE-H3）—— 省钱的关键

| 流水线 | 规格 | 成片耗时 | **有效预览延迟** | 预览流 |
|---|---|---:|---:|---:|
| `pika-t2v-preview-fast` | 512×288 / 39 帧 / 6 步 | 58.7 s | **20.26 s** | 9.5 MB |
| `pika-i2va-preview-fast` | 512×288 / 39 帧 / 6 步 | 64.3 s | **22.11 s** | 10.6 MB |
| `pika-i2va-preview-prod` | 832×480 / 124 帧 / 6 步 | 374.3 s | **90.33 s** | 71.3 MB |

- 生产规格下 **1 分 30 秒就出低清预览**，最终成片 6 分 14 秒 → **总时间的 24 % 处就能判断好坏**，剩 4 分多钟拿去调参重跑。
- 首帧锚定只比纯文生视频多 **1.85 秒**（多出的 `vae-encode`）→ 锚定不带来任何预览降级。
- 接线：`preview` 必须接 `generate-video` 的 **oport 2**（接 oport 0 静默失效）；预览流是 **两个 init 段**拼的 fMP4，必须分段解析。

---

## 5. 耗时成本模型（用来做预算）

```
前向行数 ≈ 305 × 帧数      （768p，两次数值独立验证：304.9/帧）
前向行数 ≈ 156 × 帧数      （544p，像素数减半）
768p 每行 0.0469 s（124 帧）→ 0.0669 s/行（241 帧，+43 %）
```

| 帧数 | 768p 行数 | 预估耗时 |
|---:|---:|---:|
| 124 | 37 804 | 29 分 34 秒（实测） |
| 241 | 73 480 | 1 小时 21 分（实测） |
| 362 | 110 410 | ≈ 2 小时 20 分（**外推，未实跑**） |

---

## 6. 七个技能包速查

| 技能包 | 干什么 | 代表耗时 |
|---|---|---|
| `vpipe-text-to-image` | 纯文本出图（Z-Image-Turbo / Krea-2-Turbo） | 42.5 / 49.5 秒 |
| `vpipe-image-edit` | 图生图、多参考编辑（Boogu / Qwen-Image-Edit） | 17.6 – 32.6 秒 |
| `vpipe-reference-to-video` | 参考图 → 带声视频（Ref2VA + Pika / HyperFlow） | 6 分 49 秒 |
| `vpipe-first-frame-to-video` | 一张图动起来，首帧像素级一致 | 5 分 59 秒 |
| `vpipe-first-last-to-video` | 首尾帧都钉死，中间由模型补 | 8 分 41 秒 |
| `vpipe-live-preview` | 去噪途中实时看低清画面 | 22 秒出画面 |
| `vpipe-model-prepare` | 下载 / 量化 / 注册 / 回收磁盘 | 量化 82 秒 |
| （超分）`vpipe-model-prepare/references/relayvsr-flashvsr.md` | 原生 Metal 视频 4× 超分 | **45.5 秒 / 25 帧** |

---

## 7. 按场景选路

| 你要做的事 | 走哪条 | 预计耗时 |
|---|---|---|
| 电商主图 / 场景图 | Z-Image-Turbo 文生图 | ~42 秒 |
| 商品换场景、换装 | Boogu 图生图（单参考，预裁成单一主体） | ~26 秒 |
| 两张图合成一张 | Boogu 双参考 | ~26 秒 |
| 主体身份锁 + 换场景 | Ref2VA + Pika H3 Flex ref2va | ~7 分钟 |
| 商品必须全程在场 | **首尾帧锚定**（只给首帧会在约 2 秒后消失） | ~9 分钟 |
| 想先看构图对不对再出正片 | TAE-H3 实时预览 | 22 秒 / 90 秒 |
| 要 1344×768 高清 | 768p **4 步**适配器 | ~13 分钟 |
| 要 10 秒以上的长片 | 768p 241 帧 | ~1 小时 21 分 |
| 商品图 + 动作参考视频 | 多参考组合（接受 ×3 耗时） | ~20 分钟 |
| 已有低清视频想变清晰 | FlashVSR 4× 超分（**但保真度低于插值，慎用**） | 46 秒 / 25 帧 |

---

## 8. 上游官方 h3.c 对比基准（2026-11-22 第 21 轮追加，来源：README @ d347808）

> 口径：960×544 / 124 帧 / 6 DiT 步，bf16 原始权重从内置 SSD 读、无 LoRA 无量化、同 prompt 同 seed；
> h3.c 跑 its exact mode（全 50 块、无步复用）；VPIPE 按芯片开对应加速（M4 Pro 用 ane_ffn+ane_qkv，M5 用 i8_gemm）。

| 硬件 | VPIPE | h3.c |
|---|---:|---:|
| M4 Pro Mac mini 64 GB | 17m43s | 23m9s |
| M5 Air 15" 16 GB（风扇-less，冰袋散热，单样本） | 13m7s | 16m22s |
| **M5 Pro MacBook Pro 16" 24 GB**（1620 MHz 满频可重复） | **5m29s** | 7m11s |

- **本机同档（M5 Pro 24 GB）官方口径 5m29s** —— 本机实测 480p/124f ≈ 6m38s（Pika-Flex），同量级。
- 16/24 GB 的 h3.c 需要 `--ssd-streaming`（bf16；其 int8 引擎需 transformer 全驻留）→ h3.c 的 int8 是纯 GPU 显存路线，与 vpipe 的统一内存流式是两种架构取舍。
- 逐相位分解见 `docs/MINIMAX-H3.md#against-h3c`（原文 99 KB，未逐段核对，引用时注明）。

---

## 9. LLM/VLM 侧动态（2026-11-22 第 21 轮追加，来源：commit d347808，2026-11-21）

- **DeepSeek-V4.1 GGUF 支持视觉输入**：vision tower 三文件（config + ViT/aligner 970 MB + marker/embedding 1.3 GB）放 GGUF 旁 `vision/` 目录或用 `vision_model` 直接指目录；文本 chat stage 新键。矩阵核路径 bf16 RMS 距离 3.5–4.5%。
- **d72c22f（上一轮已记的 2× RelayVSR/scheduler 之外）**：Qwen3.8-Flash-Next GGUF、MoE expert cache 的 GPU↔host 无等待握手、`far-memory/1` 跨机 expert 托管（PROTOTYPE，插件传输）。
- 对视频线无影响；但**「本机 build 落后多少」的判断基准**从此按 d347808（2026-11-21）计。

---

## 10. 内存口径运行时实测（2026-12-20 R91 · P178 核心判决）

> 口径：`h3-t2v-turbo`（544×960 / 120 帧 / 4 步 / seed 6 / i8_gemm / `local/MiniMax-H3-FL2VA-8bit`），宿主 24576 MB RAM，两臂各一次真实生成（各约 5 分钟）。

**结论：`--wired-pool-mb` 在真实生成路径上被「兑现」，不是静默 no-op。** dylib 里 `wired_pool_mb: rejected -- no model manager in this build` 只在 `--gpu-info`/`--list-models` 这类不初始化 model manager 的路径触发；真实 pipeline 生成时 model manager 存在，标志生效。

| 观察点 | 默认（Arm A） | `--wired-pool-mb 16384`（Arm B） |
|---|---|---|
| 启动行 `wired pool …` | **18431 MB** of 22528 MB | **16384 MB** of 22528 MB |
| DiT `wire budget` | 18431 MB | 16384 MB |
| `residency probe` reclaimable | 9800 MB | 15701 MB |
| `DiT residency ended` | **27 of 50** blocks (10932 MB) | **26 of 50** blocks (10527 MB) |
| generate-video streaming 峰值 | 15269 MB | 14878 MB |
| `swap_allowance_mb` | 4096（日志明文） | 4096 |
| mp4 字节 / sha256 | 1,401,884 B / 75c2ea53… | 1,401,884 B / 8f0711f8… |

**三条硬口径（补 P178）：**
1. **24 GB（24576 MB）机器默认 wired pool = 18431 MB**，GPU 可驻留上限 22528 MB —— 与文档推导的 18432 MB 一致（差 1 MB 取整）。
2. **`--wired-pool-mb N` 精确改「wired pool」与「DiT wire budget」，并让 residency 少驻留一块（27→26）**；`swap_allowance_mb` 默认 **4096** 日志可读。
3. **相同字节数 ≠ 相同视频**：Arm A/B mp4 **同为 1,401,884 B 但 sha256 不同**（池小一档 ⇒ 驻留 27 vs 26 ⇒ 像素有差，与 K686 噪声底同族）。判 A/B 一律 `shasum`，不看 `ls -l` 大小。

- **memory-plan 预估**：`diffusion-conditioner preloaded` 峰值 **27323 MB**（预估值，> 24576 MB 物理 RAM，说明该 stage 靠流式/换页），generate-video streaming 实测峰值 ~15 GB。
- 产物：`logs/r91/p178-{A,B}.log`、`out/r91/p178-{A,B}.mp4`、`report/snapshots/r91/p178-runtime-verdict.json`。


---

## 2026-12-22（第 96 轮）Kandinsky ImageSR 2.0 本机首跑实测（P171 结案，build 130）

来源：`kandinskylab/Kandinsky-ImageSR-2.0`（HF，12-19 更新）；本机 `Helpers/vpipe --version` = `0.1 (395c86f*0)`。产物 `logs/r96/*.log`（lab）。

### 一、权重与加载

| 项 | 值 |
|---|---|
| transformer | `7,929,931,224 B`（7.39 GiB，`transformer/diffusion_pytorch_model.safetensors`） |
| vae | `167,666,902 B`（160 MiB，**就是 FLUX.1-schnell 的 `AutoencoderKL`**，日志 `FLUX.2 VAE decode: EXACT TILED 1024x1024 in 3710 MB`） |
| 合计 | **7.52 GiB**（上游文档口径 8.1 GB 磁盘 / 7.7 GB 权重） |
| 加载日志 | `Kandinsky ImageSR loaded in {2.6–3.2 s} -- 50 blocks x 2560 (7554 MB held), GEMMs on the matrix cores` |

### 二、速度（768×768 输入，M5 Pro 24 GB）

| 档 | 输出 | tiles | stage 耗时 | 整条 pipeline | 产物 |
|---|---|---|---|---|---|
| x1 creativity 4 | 768×768 | 1 | **3.6 s** | 7.1 s | 780,006 B |
| x2 creativity 4 | 1536×1536 | 4 | **13.9 s** | 18.1 s | 2,860,505 B |
| x4 creativity 4 | 3072×3072 | 16 | **57.0 s** | 63.0 s | 9,268,948 B |
| x2 + 4B INT8-ConvRot | 1536×1536 | 4 | 14.6 s（**held 3809 MB**） | 18.2 s | 2,859,317 B |

- **int8 版省 49% 内存**（7554 → 3809 MB held）、**速度不变**、像素差 `mean 0.313 / p99 3 / max 58`。
- tile 数 = `ceil(W/1024)×ceil(H/1024)` 在 1024 px tile + 0.25 overlap 下的实测值（768² x2 → 1536² 需 4 tiles；x4 → 3072² 需 16 tiles）。

### 三、`creativity` → `timestep` 映射（与 `model_index.json` `one_step_t_by_factor` 逐值吻合）

| factor | 预设表 | creativity 0 | creativity 4 | creativity 8 |
|---|---|---|---|---|
| x1 | `[0.005 … 0.118]` | — | **0.05** | — |
| x2 | `[0.07 … 0.30]` | **0.07** | **0.15** | **0.30** |
| x4 | `[0.17 … 0.38]` | — | **0.244** | — |

**`timestep=0.15` 与 `creativity=4`(x2) 输出逐位相同**（`mean 0 / max 0`）⇒ 两参数是同一自由度。

### 四、像素判决（同一输入 panda768.png）

| 对 | mean | p99 | max | 变化样本 |
|---|---|---|---|---|
| A vs A2（同 config 两跑） | **0.000** | 0 | **0** | 0% |
| A(x2,c4) vs B(x2,c0) | 2.862 | 25 | 141 | 64.1% |
| A(x2,c4) vs K(x2,c8) | 4.996 | 51 | 234 | 68.4% |
| A(x2,c4) vs I(int8) | 0.313 | 3 | 58 | 22.7% |
| 输入 vs C(x1,c4) | 3.317 | 26 | 105 | 88.2% |

**A 与 A2 的 sha256 完全相同（`8ab77feb0675f143…`）⇒ 一步模型的噪声底 = 0，是「逐位相同」而非「像素相同」。** 与 H3 视频的噪声底（mean 1.6–2.0 / max 70–100）对照 ⇒ **噪声底是「模型 × 流」的属性，不是「本机」的属性；新 stage 的 A/B 必须先在该流上量底，不可跨流借用。**

### 五、int8 单文件怎么跑（不走 registry）

把 `Kandinsky-ImageSR-2.0-INT8-ConvRot.safetensors`（`4,002,479,920 B`，1307 张量 / I8 300 + U8 300 + BF16 354 + F32 353 / 300 个 `comfy_quant`）**改名为 `bundle/transformer/diffusion_pytorch_model.safetensors`**，另放 `bundle/model_index.json` + `bundle/vae/`（可复用 4B bundle 的 vae/），`hf_dir` 指 `./models/.../bundle` 即可。**上游文档说「INT8 ConvRot repack 未编目、未运行」，本机实测能跑。**

### 六、Flash 2B 在本机不通

- 目录直指 `…-Flash-INT8-ConvRot/` → `is not a Kandinsky ImageSR bundle (a directory holding model_index.json … with transformer/ and vae/)`
- 补齐 `model_index.json` + `vae/` + `transformer/config.json`（含 `flash_layout` 47 条）后 → **`relayvsr: 'visual_transformer_blocks.0.feed_forward.in_layer.weight' has no scale`**（报错前缀是 `relayvsr`，不是 `kandinsky-image-sr`）
- 结构差（sd.cpp `#2678` 与 HF header 双向读出）：Flash 用 **`self_attention.qkv.weight`（融合 qkv）+ `bridge.weight`/`bridge_bias` + 47 层**；4B 用 **`to_query/to_key/to_value` 三件 + 50 层 + 无 bridge**。本机 build 130 dylib：`flash_layout` **0** / `bridge.weight` **0** / `self_attention.qkv` **0** ⇒ **只认 4B。**
