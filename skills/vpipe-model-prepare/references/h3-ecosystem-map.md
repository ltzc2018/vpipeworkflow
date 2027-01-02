# MiniMax H3 生态能力地图（2026-11-18 第 5 轮新建）

> 最后更新：**2026-11-18 06:31**（第 5 轮夜间知识同步）
> 用途：判断「生态已经有的能力」与「vpipe 本机能不能跑」的差距，避免重复搜索、避免误判本机缺失能力。
> 方法学纪律见本文件末尾第 5 节 —— **任何「本机跑不了 X」的下结论之前，必须先扫源码树 + 上游树做文件级差分**。

---

## 0. 一句话总览（截至 2026-11-18）

| 能力 | 生态有 | vpipe 支持 | 本机能跑 | 权重体积 | 备注 |
|---|:--:|:--:|:--:|---|---|
| **ControlNet Union**（8 种控制条件） | ✅ | ❌ | ❌ | 2.30 GB（INT8 ConvRot） | **上游源码树 0 命中 → 需上游提需求** |
| FastH3（DMD2 4/8 步蒸馏） | ✅ | ❌ | ❌ | 22.90 GB（INT8） | 只有 T2V，无 FL2VA/Ref2VA |
| Ref2VA Acc-8Step（PDD 8-NFE LoRA） | ✅ | ⚠️ 待验 | ⚠️ | **1.73 GB** | 体积可接受，格式兼容性待验 |
| Singularity v2（Ref2VA LoRA） | ✅ | ⚠️ 待验 | ⚠️ | 3.30 GB | HDR/远景面部/运动模糊优化 |
| **MiniMax H3-Image**（16 MP 文生图） | ✅ | ❌ | ❌ | 21 GB（INT8） | **本实验室 T2I 新候选**，见 §2.2 |
| VDN（Video DeltaNet 线性注意力） | ✅ | ✅ | ✅ | 5.1 GB（本地已有） | 上游 28 个文件，本地已有 |
| FlashVSR / RelayVSR（Metal 超分） | ✅ | ✅ | ⚠️ 磁盘 | 3.27 / 6.48 / 10.58 GB | 见 `relayvsr-flashvsr.md` |
| FlashVSR v1.1（**第 6 轮已实测**） | ✅ | ✅ | ✅ **1280×768 已跑通** | 6.953 GB（原生，ModelScope） | **实测：细节 +1160%，但对真值 SSIM −0.0506 / PSNR −4.05 dB** |
| **MiniMax-H3 Turbo-SLA** | ✅ | ❌ | ❌ | 1.4-1.9 GB (LoRA) | **85% 稀疏注意力 (SLA) 加速，需 vpipe 内置算子支持**（2026-11-19 第 9 轮） |
| **LTX-2.5**（22B 视频/音频模型） | ✅ | ✅（插件） | ⚠️ 22B | **ABI 8 独立插件** | **支持 T2V/I2V/音频参考，支持潜空间 2× 超分** |
| 官方 H3 提示词结构（六段式） | ✅ | ⚠️ 文档里有 | ✅ | 免费 | 见 `h3-prompt-format.md` |

---

## 1. ControlNet Union（alibaba-pai）—— ★ 本轮最大新发现

### 1.1 是什么

- **`alibaba-pai/MiniMax-H3-Fun-Controlnet-Union`**：一个 checkpoint 同时支持 **8 种控制条件**
  —— Canny / Depth / HED / MLSD / Pose / Scribble / Layout / Gray，外加**视频 inpaint**。
- **2.0 分支**：同上（8 条件），采用 **10 层密集控制注入 + guidance 蒸馏**。
- 原理：把控制视频（边缘图/深度图/骨架）编码后，**通过 10 个控制块注入主 transformer**，
  在采样时直接注入结构 skip connection。
- 关键细节（社区实测原文）：控制 patch 叠在 **Ref2VA** 之上，
  并**在音频 token 上把 control skip 清零** → 运动锁死而音频照常生成。
- 姿态提取用 ComfyUI 内置 **SDPose Video Pose Extractor [Multi-Person]**
  （RT-DETRv4 人检 + 133 关键点）。

来源：
- <https://stable-diffusion-art.com/?p=20050>（2026-11 实测文，含工作流）
- <https://blog.gitcode.com/32bfb29921c15ea5bc469428b47f6739.html>（2.0 八条件速查）
- <https://blog.gitcode.com/4868d3a9a6a7b1b9d27fe567f75e48ea.html>（参数调优：`control_context_scale` 等 5 个关键值）

### 1.2 权重体积（★ ModelScope 实测，2026-11-18）

| 文件 | 体积 |
|---|---:|
| `minimax_h3_fun_controlnet_union_pruned_int8_convrot.safetensors` | **2.30 GB** |
| `minimax_h3_fun_controlnet_union_pruned_bf16.safetensors` | 4.22 GB |
| `minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors` | 4.53 GB |
| `minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors` | 8.38 GB |

仓库：`Comfy-Org/MiniMax-H3` 与 `Kijai/MiniMax-H3-experimental` **两个仓库都有这 4 个文件**。

> ⚠️ **体积冲突记录**：社区博客写「约 13.5 GB」，而 ModelScope 实测是 2.30–8.38 GB。
> 差 3–6 倍 → **博客多半把不同精度/不同分支混算了**。同第 4 轮坑 12.7：
> **盘点模型仓库必须按文件逐个看，不能信聚合数字。**

### 1.3 ★ vpipe 支持：0（本轮实测，三重验证）

| 验证方法 | 结果 |
|---|---|
| 上游树 GitHub API（`git/trees/main?recursive=1`，**1776 条目**）| `controlnet` / `control` 关键词 **0 命中** |
| 本地源码树（`vpipe-lab/repo/vpipe`，**5234 文件**）| `controlnet` / `ControlNet` **0 命中** |
| 上游 issue（31 条）| 无 ControlNet 相关 issue |

**结论**：vpipe **完全没有** ControlNet 通路（不是「需要升级」，是「没有这个 stage」）。
→ 生态有能力、vpipe 没有 → **这是上游功能缺口**，适合写成 issue 提案（接第 6 条 issue）。

### 1.4 待验证（登记在计划表）

- **P27 · ControlNet Union 可行性预判**：先确认 vpipe 的 `generate-video` iport 能否挂一个
  「控制 latent」输入；若连输入口都没有 → 直接写上游 issue，不做本地实验。
- 预判成本：INT8 档 2.30 GB，**磁盘清到 ≥15 GiB 后可试**。

---

## 1b. SLA (Sparse-Linear Attention) —— DMD 后的第二加速赛道（2026-11-19）

### 1.1 是什么

- **`lightx2v/Minimax-h3-Turbo-SLA`**：针对 MiniMax-H3 的 **4步 768p 蒸馏 LoRA**。
- **核心机制**：
  - **SLA (Sparse-Linear Attention)**：针对扩散 Transformer 的高效注意力实现。
  - 使用了 **85% 的注意力稀疏率**，跳过 85% 的计算量。
  - 与 DMD 不同，SLA 侧重于**每步内部运算逻辑的优化**，而 DMD 侧重于**更新式（Re-noising）**。
- **效果**：RTX 5090 上实测可实现 **2.5x 提速**。

### 1.2 vpipe 支持状态：❌ 暂不支持算子

- 扫描源码 `33cda00` 确认目前没有 `dynamic_sparse_attn` 或 `SLA` 相关算子。
- 这是一个重大的功能缺口，建议关注上游适配进度。

---

---

## 2. MiniMax H3-Image（2026-11-10/11 发布）—— ★ 本实验室 T2I 的新候选

### 2.1 规格

| 项 | 值 |
|---|---|
| 架构 | MiniMax H3 视频 DiT **去掉音频分支**；33.1B；dense 单流；**50 层**；hidden 5376；56 头 |
| 采样 | **6 步蒸馏**，**CFG 固定 1（无负面提示词）** |
| 原生分辨率 | 约 **16 MP**（4096×4096 = 1:1 … 6272×2688 = 21:9）；有效区间约 4–20 MP |
| 参考图 | 最多 **16 张** |
| 文本编码器 | **与 H3 视频共用 Qwen3-VL-32B**（DiT 读第 50 层） |
| Image VAE | 16× 空间下采样、24 latent 通道；2×2 patch → 每 token 覆盖 32×32 像素 |
| 权重 | BF16 **68.65 GB** |
| Comfy-Org 打包 | `minimax_h3_image_pruned_int8_convrot` **21 GB** / VAE fp16 **1.17 GB** / 提示扩写器 `qwen3.5_9b_w4a8_gptq` **7.34 GB** |
| 许可 | MiniMax-H3-Image Community License：**排除美国 / 欧盟 / 英国 / 韩国**；年营收 >100 万美元或对外托管服务需书面授权；商业产品界面须标注「MiniMax-H3-Image」 |

来源：
- <https://artrealmai.com/article/minimax-h3-image-open-weights-comfyui-16mp>（2026-11-10，含 Comfy 模板细节）
- <https://promptlab.cz/en/tutorial/minimax-h3-image-kresli-16megapixelove-obrazky-na-tvem-pocitaci-za-necelou-minutu>（2026-11-11）
- <https://vega.chat/blog/minimax-h3-image>（规格表）
- <https://sloptvnews.com/minimax-h3-image-open-weights-4k>（许可条款）

### 2.2 对本实验室的意义

- 本机已有的 T2I 模型是 **Z-Image-Turbo**（6B 蒸馏，8 步，45–46 s/张）与 **Krea-2-Turbo**（8 步）。
- **H3-Image 理论上更强**（16 MP 原生 + 1 checkpoint 同时做 T2I 与多参考编辑），
  但本机跑不了：**21 GB 模型 + 25.28 GB 文本编码器**（INT8 档），
  而本机 Data 卷当前只剩 **5.3 GiB** → **磁盘阻塞**。
- ⇒ 登记 **P28 · H3-Image 落地**：清盘后先测 INT8 档 21 GB；
  顺带可复用 H3 视频已有的 Qwen3-VL 文本编码器（若本机已下）。

### 2.3 ★★ H3-Image 的采样器结论 —— **对第 4 轮 P18 的跨模型印证**

社区独立实测（`pixelailabs.com` / `webhill.net`，2026-11）给出的三条修复：

| # | 调整 | 作用 |
|---|---|---|
| 1 | 分辨率拉到接近目标（8–16 MP+）再降采样，而不是把细节压进低分辨率 | 修脸型/皮肤块状 |
| 2 | **`SamplerLCM` 节点 + `simple` scheduler + 6 步 + `s_noise` 从 1.10 降到 0.90** | **修「crunchy grid」（过锐块状纹理）** |
| 3 | 弃用标签堆砌、写连贯长描述；接 `MiniMaxH3PromptWeight` 节点与单帧解码器 | 修质感与「塑料感」 |

**★ 与第 4 轮 P18 的关系（重要）**：

- P18 本机实测：vpipe 的 **`dmd` 采样器**（每步重注噪）把 HF jitter 压低 **−12.82%**、
  sharpness **+10.27%**；社区侧早已断言 ComfyUI 的 **`lcm`** ≡ vpipe 的 `dmd`。
- 本轮 H3-Image 社区实测：**默认 `euler` 过锐出块状纹理 → 换 `SamplerLCM`（≡ `dmd`）就修好了**。
- ⇒ **同一条机理（LCM/DMD 更新式 vs euler）在 H3 视频与 H3 图像两个模型家族上独立复现。**
  这是 P18 判决的**第三方、跨家族印证**，把它从「本机单点观察」升级为「家族级共识」。
- ⚠️ 但仍**不是根治**：P18 实测 `dmd` 的 HF jitter 仍是静态地板的 **94×**。
  H3-Image 那条也没说「完全消除」，只说「明显改善」。

来源：<https://pixelailabs.com/blog/minimax-h3-image-comfyui-realistic-photos>、
<https://webhill.net/en/telegram/post/three-comfyui-settings-to-eliminate-artifacts-in-minimax-h3-image>

---

## 3. FastVideo FastH3（DMD2 少步蒸馏）—— 与我们的 σ 网格工作直接相关

### 3.1 规格

| 项 | Preview v1（v0.1 / v0.2） | V2 |
|---|---|---|
| 前向次数 | **4** | **8** |
| σ 网格点数 | **5**（阶梯 `[999, 749, 500, 250]`） | **9** |
| 稀疏注意力 VSA | 90 % 稀疏（video-to-video 保留约 10 % tile；文本/音频 dense） | 80 % 稀疏 |
| 蒸馏 | **DMD2 data-free**（只用 prompt，不用目标视频 → 绕开版权） | 同（只重训 transformer） |
| 编码器 / VAE | 与 base H3 相同 | 与 v1 相同 |
| 状态 | v0.1 = 第 1400 步，v0.2 = 第 2900/4000 步 | — |
| 模式 | **只有 T2V**（未蒸馏 FL2VA / Ref2VA） | 同 |

### 3.2 ★★ 与我们的 σ 网格公式互相印证

- FastH3 v1 = **4 次前向 over 5 点 σ**；v2 = **8 次前向 over 9 点 σ**；base = 49 次前向。
- 我们的公式：`q_i = (N − i) / N`（**N+1 点**）、**N 次前向**。
  → **FastH3 的「4 步 = 5 点 σ」「8 步 = 9 点 σ」与我们的「N 次前向 over N+1 点」完全一致**。
- ⇒ **第三方实现（FastVideo 的 DMD2 蒸馏）在 N+1 点网格上训练**，
  说明「N+1 点」不是 vpipe 的怪癖，而是 H3 家族的通用约定。

### 3.3 ★★★ 必须区分的两个「DMD」（极易混淆）

| 名称 | 是什么 | 层次 | 本实验室状态 |
|---|---|---|---|
| **`dmd`（vpipe 采样器）** | **采样器**：每步重注噪 `x0 = x + σ·v` → `(1−σ')·x0 + σ'·n`（fresh noise） | 推理期，不改权重 | **第 4 轮 P18 已实测**：HF jitter −12.82% |
| **DMD2（FastH3 蒸馏）** | **蒸馏出的学生模型权重**：DMD2 loss 从冻结的 teacher 学 4/8 步 | 训练期，改权重 | 未测 |

- ⚠️ **两者名字相近但不是一回事**。FastH3 的少步能力来自「模型被蒸馏过」，
  **不是**来自「采样器选了 dmd」。
- ⇒ 读社区帖时看到「DMD2」不要自动映射到我们的 `dmd` 采样器结论。

### 3.4 实用坑

- `Beidouqixing/MiniMax-H3-DMD2-4step`（曾流传的链接）**HF 404** → 规范来源是 FastVideo 仓库。
- FastH3 / Nunchaku / 旋转 NVFP4 都需要**自定义加载器节点**，标准扩散模型加载器读不了。
- ComfyUI 侧 VSA-DataFree 4-step 还额外要 **3.59 GB 的 gate 文件**。

来源：<https://g.itadn.com/repos/wildminder/awesome-minimax-H3>（2026-11-16 快照）、
<https://wiro.ai/models/fastvideo/fast-h3>、<https://wiro.ai/models/fastvideo/fast-h3-v2>、
<https://lininn.cn/page/video-generation-fastest-2026>

---

## 4. 其他新适配器（ModelScope 实测体积，2026-11-18）

仓库：`Kijai/MiniMax-H3-experimental`（34 文件）

| 文件 | 体积 | 说明 |
|---|---:|---|
| `MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy.safetensors` | **1.73 GB** | 阿里 PAI **PDD（Parallel Decoding Distillation）8-NFE Ref2VA LoRA** |
| `MiniMax-H3-FL2VA-Acc-8Step_pruned_comfy.safetensors` | 1.73 GB | 同上，FL2VA |
| `minimax_h3_singularity_v2_lora_avg_rank_351_bf16.safetensors` | 3.30 GB | Singularity v2（Ref2VA 优化：HDR / 运动模糊 / 远景面部） |
| `minimax_h3_ref_lora_rank_256_bf16.safetensors` | 2.58 GB | Ref-Delta LoRA |
| `minimax_h3_open_regenerate_2k_refiner_rank_384_bf16.safetensors` | 5.87 GB | **2K 重生成 refiner**（MiniMax 官方 2K 阶段的社区实现） |
| `minimax_h3_fastvideo_vsa_datafree_1300step_4step_int8_convrot.safetensors` | 22.90 GB | FastVideo VSA-DataFree 蒸馏（磁盘阻塞） |
| `minimax_h3_video_vae_int8_convrot.safetensors` | 3.17 GB | 社区 INT8 ConvRot 视频 VAE |

**★ 2K refiner 值得单独记**：MiniMax 官方演示里的「768p → 2K 再生成」阶段**没有开源**，
但社区已做出 refiner LoRA。→ 与第 1 轮「2K 模块未开源」的结论**有增量**（社区侧有补丁了）。

---

## 5. ★ 本文件的通用方法学（写下来是为了下次别再踩）

1. **「本机做不了 X」之前必须三件套**：
   (a) grep 本地源码树；(b) 与上游树做**文件级差分**（GitHub API 一次调用拿全树）；
   (c) 确认**不是「需要升级」而是「没有这个能力」**。
   → 本轮 ControlNet Union 就是这样定性的：**没有 stage，不是版本旧**。
2. **模型体积一律按文件逐个查**（ModelScope API），不信博客聚合数字（§1.2 的 3–6 倍偏差）。
3. **同名不同物**要单独建条目（DMD2 vs `dmd`，§3.3）。
4. **生态有能力 ≠ vpipe 有**；**vpipe 有 ≠ 本机跑得动**（磁盘/内存是独立的三道门）。

---

## 6. 来源清单（2026-11-18 第 5 轮）

| # | 来源 | 日期 | 一句话 |
|---|---|---|---|
| 1 | <https://stable-diffusion-art.com/?p=20050> | 2026-11 | ControlNet Union 工作流实测：8 条件 + 音频 token 清零 skip |
| 2 | <https://blog.gitcode.com/32bfb29921c15ea5bc469428b47f6739.html> | 2026-11 | Union 2.0 八条件速查表 |
| 3 | <https://blog.gitcode.com/4868d3a9a6a7b1b9d27fe567f75e48ea.html> | 2026-11 | `control_context_scale` 等 5 个参数 |
| 4 | <https://g.itadn.com/repos/wildminder/awesome-minimax-H3> | 2026-11-16 快照 | H3 全生态资源索引（本轮最重要的一手清单） |
| 5 | <https://artrealmai.com/article/minimax-h3-image-open-weights-comfyui-16mp> | 2026-11-10 | H3-Image 规格 + Comfy 模板 + 采样器设置 |
| 6 | <https://promptlab.cz/en/tutorial/minimax-h3-image-kresli-16megapixelove-obrazky-na-tvem-pocitaci-za-necelou-minutu> | 2026-11-11 | H3-Image 跑通与体积 |
| 7 | <https://vega.chat/blog/minimax-h3-image> | 2026-11 | H3-Image 规格表 / 许可 |
| 8 | <https://sloptvnews.com/minimax-h3-image-open-weights-4k> | 2026-11-10 | H3-Image 许可条款细节 |
| 9 | <https://pixelailabs.com/blog/minimax-h3-image-comfyui-realistic-photos> | 2026-11 | **SamplerLCM 修 crunchy grid**（P18 跨家族印证） |
| 10 | <https://webhill.net/en/telegram/post/three-comfyui-settings-to-eliminate-artifacts-in-minimax-h3-image> | 2026-11 | 同上（三条设置） |
| 11 | <https://wiro.ai/models/fastvideo/fast-h3> | 2026-11 | FastH3 v1 规格（4 前向 / 5 点 σ / 90 % VSA） |
| 12 | <https://wiro.ai/models/fastvideo/fast-h3-v2> | 2026-11-07 | FastH3 v2 规格（8 前向 / 9 点 σ / 80 % VSA） |
| 13 | <https://lininn.cn/page/video-generation-fastest-2026> | 2026-11 | FastH3 vs base H3 加速比（14.38×，B200） |
| 14 | ModelScope API `Comfy-Org/MiniMax-H3`（48 文件）/ `Kijai/MiniMax-H3-experimental`（34 文件）| 2026-11-18 实测 | 权重逐文件体积 |

---

## 补充（2026-11-22 第 21 轮追加）

- **h3.c（antirez）官方承认位**：vpipe README 在 d347808 版本新增「Flagship workloads / performance」主章节，h3.c 从 docs 内小注**升级为 README 门面对比项**（含 YouTube 对比视频）。同 workload 三机全胜（快 21–24%）。生态图谱中 h3.c 的定位更新：**从「社区另类实现」变为「官方认证的主要竞品」**。
- **d347808（2026-11-21）**：上游重心移向 LLM/VLM 侧（DeepSeek-V4.1 GGUF vision tower）。H3 视频线自 d72c22f 后无新动作——与本实验室「核心 ABI 冻结、扩张在模型面」的第 19 轮判断一致。
- **社区口径提醒（第 1 轮已知，本轮复验）**：HyperFlow H3 Flash（Video Rebirth，13.7B/13.9B 剪枝版）是**压缩权重**路线，与 vpipe 的「全量 33B + 蒸馏适配器」路线不同族；对比任何 Flash 数据时先问「是权重压缩还是步数蒸馏」。

## 2026-11-22 追加（第 22 轮 · K120）：H3 生态规模首次量化 + Suno H3Move

- **Suno Visuals / H3Move**（2026-11-20 报道，新浪财经/和讯）：基于开源 H3 的音乐视频垂直应用（呼应歌曲结构、演唱口型同步、最长 15s、独立 Visual credits 计费、生成前嵌水印）。
- **H3 开源 100 天：社区衍生 1400+ 模型，HF 累计下载 1.4 亿次**（官方口径，MiniMax 港股公告转引）。
- 官方合作矩阵更新一览：RunningHub（H3 480P）、fal（H3Max 实时优化）、NVIDIA×MIT（Open-H3-Regenerate-2K）、Pika（H3 Flex）、**Suno（H3Move 音乐视频）**、斯坦福 LakonLab（**pi-H3** 2/4 步免 VAE，见同目录 ecosystem-tracking.md）。
- 对本实验室结论的影响：无技术路线变更；「生态有但只有托管形态」（14.11）之外新增第四形态实例——**垂直应用套壳**（H3Move：基座权重不变，场景数据后训练）。

## 2026-11-24 追加（第 26 轮 · DWD 学术出处 + 全生态零增量快照）

### DWD 原论文（K153，学术侧正式出处）
- **《Decoding Without a Decoder: Direct Pixel Prediction from Diffusion Transformers》**，arXiv **2611.22287**（cs.CV），v1 **2026-11-17** / v2 11-18。
- 作者：Hansheng Chen、Shengqu Cai、Jan Ackermann、Rayhan Zirvi、**Gordon Wetzstein**、Xinchen Yan、**Leonidas Guibas**（Stanford 系）。
- 方法：**原 denoising head 保持冻结**以锚定采样轨迹；只微调**最后几个 transformer block** + 新增线性 DWD head，用像素质量损失训练；DWD head 只在最后一步预测像素。
- 定量：Wan 视频 **warping error −23%**（细节失真与闪烁下降）；ImageNet **FID 1.55 → 1.43**（作者称为 pixel flow 模型新 SOTA）。
- 与本实验室的关系：
  - 印证 K117（pi-H3 权重发布的 DWD 定义）与 K129（vpipe 内实现：末步交 video rows 给 `vae-decode`、video VAE 不加载）。
  - ⚠️ **数值不可直接比**：论文的 −23% warping / 1.43 FID 是质量指标；本机 0.0053/0.0052 是**张量差值**。
  - **为 P36/P37 提供降本依据**：训练侧只需末几 block，比全量微调轻得多——24 GB 上的 LoRA/DWD 实验可行性因此上调。

### 2026-11-24 零增量快照（明日须复查；K121 教训：「零迹象」寿命可能只有 1 天）
| 生态位 | 端点 | 观察 |
|---|---|---|
| vpipe 主仓 | commits / releases / issues / pulls | HEAD 仍 **a6a1f53**；release 仍 **v0.1.110（11-01）落后 22 天**；issue **14 全开**；**PR=0** |
| ComfyUI 上游 | `/commits?per_page=10` | 近 10 条**无 MiniMax / H3 / audio-video / Turbo** |
| ComfyUI 官方博客 | blog.comfy.org | 无 H3 条目（仅有订阅墙，无正文可取证 → 记为「未取到」而非「无」） |
| stable-diffusion.cpp | `/commits?per_page=5` + releases | 最新 3b12781「idle TTLs for model weights」；**5 条全无 H3**；release `master-1122-3b12781` |
| ModelTC/Minimax-H3-Turbo 代码仓 | `/commits?per_page=5` | 最新 commit 仍 **02e26d5（2026-08-27）**，代码侧 3 个月未动 |
| lightx2v 权重仓 | HF `/api/models` + `/tree/main` | lastModified **2026-11-16**，**无 v1.4**；1.79M 下载 |
| Lakonik/pi-H3 | HF `/api/models` | lastModified **2026-11-21**，12 文件无新增；32,375 下载 |
| 社区中文面 | B站 / 知乎 / CSDN | 有大量「4 步 vs 8 步画质」内容，**均无日期、无 vpipe 关键词** → 仅记关注点，不采信 |

> 快照意义：本周生态动作集中在**上游代码**（已消化）而非权重/竞品；下游社区则集中在**步数选择的经验讨论**上——这与 K151/K152 指向同一件事：**版本已稳定，剩下的是怎么用**。

## 2026-11-25 追加（第 27 轮 · H3-Tiny 剪枝家族首次进图谱 + 因果流式 9 chunk + MPS 侧修复）

### K155 ★★ H3-Tiny（第三方结构化剪枝，首次进本图谱）
- 来源：GitHub `fuyi25/MiniMax-H3-Tiny`（仓库 2026-11-19 建，2026-11-24 11:51 最新 commit = 加 INT8 ComfyUI ckpt），44 star；HF 权重 `H3-Tiny/MiniMax-H3-Tiny-*`。
- **方法三件套**（README 明写）：① **AdaLN 低秩**——每 block 的 AdaLN 投影占 33.1B 中的 **13.0B**，其输入是 timestep 的固定函数，故**无数据**地在该输入上拟合 **rank-8** 近似；② **结构性删块**——按各 block 对 video/audio token 的改变量排序，保护音频最依赖的块，**删掉 50 块中的 8 块（6–11、13、15）** → 17B；③ **FFN 收窄**——每层 FFN 保留 14,336 通道中的 **9,792**，输出投影重拟合，再用 **OKD**（从 33B teacher 蒸馏）短训恢复 → 14B。
- **关键事实**：17B **剪完不训练即可用**（50 步）；few-step 版默认 **6 步（4 步也可，4–8 之间）**。
- ComfyUI 单文件（`H3-Tiny/MiniMax-H3-Tiny-ComfyUI`）：bf16 17B = **34.2 GB**、14B OKD = **28.1 GB**；INT8 ConvRot = **18.1 GB / 15.1 GB**（H200 / 1344×768 / 243 帧：DiT 占 **~17 GB VRAM** 而非 33 GB，速度与 bf16 齐平）。仓库总 **200 GB**。
- ⚠️ **与本机的关系**：本机 24 GB / 37 GiB 剩余磁盘 → **bf16 全部不可行**；INT8 17B 18.1 GB **单文件即可塞进 37 GiB 磁盘**，但需确认 vpipe 是否认这套剪枝结构（**vpipe catalog 无 h3_tiny 变体**，见下一条）。**登记 P42（待验证）**。
- ⚠️ **方法论提醒**：这是「**权重压缩**」路线（与 HyperFlow 13.7B、pi-H3 pruned 同族），**与 vpipe 的「全量 33B + 蒸馏适配器」不同族**。任何「和 Turbo 比速度」的比较必须先问「跑的是几 B」。

### K157 ★★ vpipe 本机 build 对剪枝/因果两条新路线均无 catalog 条目
- 本地树 HEAD `d72c22f`（落后基准 `a6a1f53` 1 个 commit）的 `stages/model-catalog.cc` 中，`tiny` 的所有出现都是 **TAE 预览解码器**（`2D tiny preview decoder`），**没有任何 H3-Tiny / h3_tiny 剪枝 checkpoint 条目**；`causal` 只出现在 Qwen-Image / Z-Image 的注释里（`causal_condition`），**无 MiniMax-H3 causal 流式条目**。
- ⇒ **两条社区/上游新路线本机目前都无法用 vpipe 直接跑**：Tiny 需等上游采纳或改源码；因果流式（K158）只存在于 LightX2V 侧。
- 定位纪律：**「社区有」≠「vpipe 能用」**。本报告一切「可用」判断以本机 catalog 为准。

### K158 ★ LightX2V 因果流式（RefA2AV 实时）扩到 9 chunk 音频历史
- `ModelTC/LightX2V` **#1749**（commit `e5744932`，2026-11-23 11:17，merged）：`CleanAttentionPolicy` 新增 `audio_latest_chunk_num = 9`（原 video 侧 `latest_chunk_num` 保 2），`kv_cache_max_t_rope` 7 → **9**；约束改为 `1 <= latest <= audio_latest <= kv_cache_max_t_rope`（原为「sink 与 recent 槽不相交」）。
- 语义：**视频历史只留 2 chunk、音频历史留到 9 chunk** → 音频的长期连贯性靠更长 KV 换，视频靠短窗换算力。`kv_cache.py` 的 workspace capacity 相应按 `AUDIO_CHANNELS * audio_rows * (audio_latest - latest)` 扩容。
- 影响面：**只影响 `configs/minimax_h3_causal/{5090,h100}/*refa2a{v,}*_realtime_768p*` 这 6 个实时流式配置**；离线 FL2VA/Ref2VA 不受影响。
- 与本机：**无关能力**（vpipe 无 causal 条目，K157），仅作「上游把音频历史当第一优先级」的生态信号记录。

### K159 ★ ComfyUI 侧 MPS 修复（对 Apple Silicon 派系有普适参考价值）
- `Comfy-Org/ComfyUI` **#17940**（merged 2026-11-23 22:36）：`comfy_extras/nodes_video_deflicker.py` 的 `warp()` 在 **MPS** 上报 `RuntimeError: MPS: Unsupported Border padding mode`。修法：MPS 分支把归一化采样坐标 **clamp 到 [−1, 1]** 并改用 `padding_mode="zeros"`（对 `mode="bilinear" + align_corners=True` 与 `border` 数学等价），非 MPS 保持 `border`。附单测验证数值等价。
- 与本机：**vpipe 不用 ComfyUI 节点**，无直接影响；但这是「MPS 缺 border padding → 用 clamp+zeros 等价替换」的**可复用绕法**，本机若在自研 MPS 算子（超分 warp / 光流采样）遇到同类报错可直接套用。

## 2026-11-25 追加（第 28 轮 · H3-Tiny 权重头零下载实测 → 本机 AdaLN 宽度硬 gate）

### K161 H3-Tiny INT8 ComfyUI 权重正式发布（K155 的量化细节补全）
- 发布 commit：`fuyi25/MiniMax-H3-Tiny@408d92a`「Add INT8 ComfyUI checkpoints」，**2026-11-24 11:51**，+198/−0 行（README +9、`comfyui/__init__.py` +68、新增 `scripts/quantize_comfyui_int8.py` 121 行）。
- 4 个 INT8 文件（HF `H3-Tiny/MiniMax-H3-Tiny-ComfyUI`）：17B Ref2VA **18.1 GB**、17B FL2VA **18.1 GB**、14B OKD Ref2VA **15.1 GB**、17B FewStep Ref2VA **18.1 GB**；对应 bf16 为 34.2 / 34.2 / 28.1 / 34.2 GB。
- 格式：**W8A8 + Hadamard rotation（ConvRot），group size 256**；文件内嵌 `__metadata__.h3tiny` JSON（`weights: int8_convrot`、`convrot_groupsize: 256`、`int8_linears: 168`、`adaln: curve|lowrank`、`params`）。
- 官方口径（README，H200 / 1344×768 / 243 帧）：DiT 占 **~17 GB VRAM**（bf16 33 GB），**采样速度与 bf16 齐平**，构图与运动保持。
- ⚠️ **Triton 后端陷阱**：`comfy-kitchen` 的 INT8 kernel 用 **int32 算元素偏移**，`rows × width > 2^31` 会**越界读出噪声帧**（10 s @1344×768 ≈ 246k token 就会触发，发生在 FFN）。作者的 `patch_triton_int8()` 按行分块（`max(256, (INT32_MAX // width - 512) // 256 * 256)` 行/次）绕开。**这是「量化正确但 kernel 索引溢出」类故障**，与精度无关。
- 月下载量 14,156 / 22 likes（HF 页面口径，2026-11-25 取）。

### K162 ★★★ H3-Tiny 权重头零下载实测（Range 读 8 字节 + JSON header，未下任何权重）
用 HTTP Range 只取 safetensors 头（81496 字节 JSON），得到四个文件的真实结构：

| 文件 | tensors | 主块数 | `adaln_t_table` | `blocks.0.adaln_proj` | `blocks.0.mlp.fc1/fc2` |
|---|---|---|---|---|---|
| 17B Ref2VA (int8) | 788 | **42**（0–41，即删 8 块） | **[1025, 16]** F32 | `.linear.weight [96768,16]` F32 | [28672,5376] I8 / [5376,14336] I8 |
| 17B FL2VA (int8) | 788 | 42 | [1025, 16] F32 | [96768,16] F32 | 同上 |
| 14B OKD Ref2VA (int8) | 788 | 42 | [1025, 16] F32 | [96768,16] F32 | **[19968,5376] / [5376,9984]** |
| 17B FewStep Ref2VA (int8) | 879 | 42 | **无**（`adaln: lowrank`） | **`.linear_1 [8,2688]` + `.linear_2 [96768,8]`** | 同上 17B |
| 14B OKD Ref2VA (bf16) | — | 42 | [1025, 16] F32 | [96768,16] F32 | [19584,5376] / [5376,**9792**] |

- 三个 Ref2VA/FL2VA/14B 文件的 `token_refiner` 仍是 2 块、`ffn` 仍是 14336（只有主块 FFN 收窄），`condition_proj [5376,5120]` BF16、`video_patch_proj [5376,96]`、`audio_patch_proj [5376,32]` 与原版一致。
- **17B 与 14B 的 INT8 文件张量数完全相同（788）**，区别只在 FFN 宽度 → 不能用 tensor 数区分。

### K163 ★★★ 本机 vpipe 对 H3-Tiny 是「硬 gate 拒绝」，不是「缺 catalog 条目」（修正 K157 的层次）
- `generative-models/minimax-h3/metal-minimax-h3-transformer.cc:830` 的校验：`if (out.pruned() && (out.time_dim != 8 || out.curve_grid < 2)) return fail("a pruned AdaLN of {} x {} (adaln_t_table) is not the 8-wide curve this model reads")`。而 `time_dim` 在 pruned 文件里直接取自 `adaln_t_table` 的第 2 维（同文件 :692 `tdim = grid > 0 ? dim("adaln_t_table", 1) : ...`）。
- H3-Tiny 三个 curve 文件的 `adaln_t_table` 是 **[1025, 16]** → `time_dim = 16 ≠ 8` → **加载即 fail**。Metal kernel `h3_adaln_pruned_f16` 内部同样硬编码 `for k < 8` 与 `coords + t*8`（`gpu-kernels/metal/ops/minimax_h3_regenerate.metal:183-201`），即便绕过校验也会读错。
- FewStep 版更进一步：它没有 `adaln_t_table`（`adaln: lowrank`），而是**双段低秩** `adaln_proj.linear_1 [8,2688]` → `linear_2 [96768,8]`，且恢复了 `time_embedder`。本机只认单段 `adaln_proj.linear`（`metal-minimax-h3-transformer.cc:2838/2905/4873`），**命名与结构双不匹配**。
- ⇒ **结论升级**：K157 说「catalog 无 h3_tiny 条目」是表层；真正的阻塞是 **AdaLN 曲线宽度（8 vs 16）与低秩分段方式**。P42 的可行性评估不必等上游「是否采纳」——**先要上游把 pruned AdaLN 从 8 宽泛化到任意宽**，这是一次 kernel + 校验的双改。
- 反例（说明泛化成本不高）：本机已有 `curve_grid` 变量与 `[curve_grid, time_dim]` 注释（`.h:138-142`），结构上只差把常量 8 改成参数。

### K164 ★ 14B OKD 的 INT8 与 bf16 **不同构**——ConvRot group=256 对齐 padding
- bf16 14B：`fc1 [19584,5376]`（=9792×2）、`fc2 [5376,9792]`；INT8 14B：`fc1 [19968,5376]`（=9984×2）、`fc2 [5376,9984]`。
- 差 **192 列**（9792 → 9984）。9792 不是 256 的倍数（9792/256=38.25），ConvRot group 256 要求列数对齐 → pad 到 9984（=39×256）。
- ⇒ **纪律**：**「INT8 版 = bf16 版量化」这个假设是错的**。凡是要按 shape 判等价、或做 INT8↔bf16 张量对拷的地方，必须先比对实际 shape，不能套用 bf16 的宽度。这也解释了 15.1 GB 与「28.1 GB bf16」并非恰好 1/2 关系之外的小额外开销。

### K165 ★ 官方 pruned（Comfy-Org）与 H3-Tiny 17B 的非 AdaLN 张量逐形状一致
- `Comfy-Org/MiniMax-H3` 的 `minimax_h3_{fl2va,ref2va}_pruned_int8_convrot`：932 tensors、**50 块**、`adaln_t_table [1025,8]`、`blocks.0.adaln_proj.linear.weight [96768,8]` F16、`qkv [21504,5376]` I8、`fc1 [28672,5376]`、`fc2 [5376,14336]`。
- 与 H3-Tiny 17B 相比：**qkv / out_proj[5376,7168] / fc1 / fc2 全部同形状**；差异只有两处 —— ① 块数 50 vs 42；② AdaLN 曲线 8 vs 16 宽。
- ⇒ H3-Tiny 的「结构化剪枝」对 vpipe 而言 = **「官方 pruned 形式少 8 块 + AdaLN 换宽」**，任何「支持 pruned 文件」的 loader 理论上只差这两点。这为上游若采纳时的改动量提供了精确边界。

## 2026-11-25 追加（第 29 轮 · pruned 家族分层 + Turbo Fusion 融合适配器）

### K173 ★★ 本机文档把 pruned 形式写成**一等支持路径**（此前误判为「本机不认」）
- `docs/MINIMAX-H3.md:2529-2600`：pruned = 时间步 MLP 换成 `adaln_t_table (1025×8)`，每块 AdaLN 投影 `[96768,8]`（发布形式是 `[96768,2688]`）。读法：t 夹到 0..1 → 表两行 lerp → 无 SiLU 直接投 → f32 求和 → 一次 bf16 舍入。投影全程驻留（bf16 约 77 MB），**不跑 AdaLN bake**。
- 文档明确列出三类 LoRA 的处理：① **为 pruned 转换的** → 直接应用（含 `.diff`/`.diff_b`）；② **在全模型上训练的** → 经 2688×8 基 U 与均值 m 搬上曲线（残差 ~2e-5），**需模型根下有未剪枝 ckpt**，否则 warn 并跳过；③ **改时间嵌入本身的**（`time_embedder` / flow-map 如 HyperFlow）→ 走 released ckpt 的 MLP，剩差再经 released AdaLN 投影补回（每 run 一次）。
- `…_pruned_w6a8`（6-bit codes）**按文件名拒绝**。

### K171 ★★ 8 宽 pruned + ComfyUI `.diff_b` 在本机是可读通路（源码级三道门）
1. **入口**：`metal-minimax-h3-transformer.cc:4834`（diffusers 布局）/ `:4897`（ComfyUI 布局），两处都只在 `c.pruned()` 时调 `bind_pruned_adaln_`。
2. **`.diff_b` 触发**：`bind_pruned_adaln_` 用 `lora::Adapter::file_touches(path,"adaln_proj.linear.diff")`，而 `runtime-lora.cc:890` 是 **`n.find(needle) != npos` 子串匹配** → `.diff_b` 命中。形状校验 `is_w ? [D,8] : [D]`（`.cc:4537`）→ `[96768] == D` 通过。
3. **每模块 `alpha`**：Fusion 的 `.alpha` 是 `[]` F32 标量张量；本机 `lora-fusion.cc:292` 读 `module + ".alpha"`，`runtime-lora.cc:445` 同款。**不是** `__metadata__.ss_alpha`。

⇒ 唯一硬条件 = **DiT 必须是 pruned 形式**。若基座是 released（未剪枝），整段 AdaLN 分支被 warn 丢弃（`.cc:4666-4675`），LoRA 的其余因子照常绑 → **看起来像「弱一点的适配器」而不报错**。这是最危险的静默降级。

### K170 ★★★ Turbo Fusion 三种布局的权重头（零下载实测）
| 布局 | tensors | 幂名/形状 | 用途 |
|---|---|---|---|
| Full（LightX2V/diffusers） | 1089 | `transformer_blocks.0.adaln_proj.linear.lora_A.default **[32,2688]**` + `lora_B.default **[96768,32]**` BF16 | **2688 宽** = 完整模型 AdaLN，pruned 基座上走「基 U 搬移」路径 |
| ComfyUI | 777 | `blocks.0.attn.qkv_proj.lora_A **[960,5376]**`（3×320 块对角）/ `lora_B **[21504,960]**`；每模块 `.alpha`；`output_rank_counts {"32":207,"96":52}` | 未剪枝基座 |
| **pruned/** | 828 | `adaln_proj.linear.lora_A **[32,8]**` + `lora_B **[96768,32]**` + **`diff_b [96768]` F32**；`default_training_rank 320`、`output_rank_counts {"32":51,"320":156,"960":52}` | **8 宽曲线**，本机可读（K171） |

- metadata 关键键：`adaln_conversion: A'=A@P; diff_b=(alpha/r)*B@A@mean; original B and alpha preserved`、`pruned_table_sha256`、`pruned_base_sha256`、`qkv_fusion: block diagonal B; concat A; alpha multiplied by 3`、`swi_glu_mapping: Diffusers [value;gate] -> ComfyUI [gate;value]`。
- **Lite r32 是 QR-product truncated SVD**：保留谱能量 98.41%（4 步）/ 97.80%（8 步）——模型卡自注「权重空间统计，不是感知质量」。

### K174 ★ catalog 仍无 pruned DiT 条目
- `stages/model-catalog.cc` 全文仅 1 处 `pruned`，是**注释**：「`pruned` DiTs (a different model, not a different packing of this one)」。
- ⇒ 用 pruned **必须手工 `hf_dir` 指向目录**，不能走 catalog 一键 prepare（K157 保留）。

### K172 ★ Comfy-Org pruned 各档体积（2026-11-25 实测）
| 文件 | 字节 | GiB |
|---|---|---|
| `ref2va_pruned_w6a8` | 15,983,746,636 | 14.89（**按名拒绝**） |
| `ref2va_pruned_fp8_scaled` | 20,958,205,608 | 19.52 |
| **`ref2va_pruned_int8_convrot`** | **20,970,379,616** | **19.53** ← 本机候选 |
| `ref2va_pruned_bf16` | 40,225,724,176 | 37.46 |
| 未剪枝 `ref2va_int8_convrot` | 34,038,894,550 | 31.70 |
| 未剪枝 `ref2va_bf16` | 66,280,487,368 | 61.72 |

## 2026-11-25 追加（第 30 轮 · Kijai experimental 全谱 + FastH3-VSA 权重落地 + 官方仓事故）

### K179 ★★★ pruned W4A8 混合档（本机最小 24 GB 可塞候选）
- `Kijai/MiniMax-H3-experimental` 的 `minimax_h3_{ref2va,fl2va}_pruned_w4a8_mixed`：**10.96 / 11.68 GiB**（Comfy-Org int8 pruned 19.53 GiB）。
- 50 块 / `[1025,8]` / AdaLN F16 / 200 层 W4A8 + 8 层 int8_tensorwise（token_refiner）。本机二进制含 `w4a8_to_i8`（K178）。详见 `768p-adapters.md`。

### K181 ★★★ FastH3-Omni（VSA）权重已在社区落地，但本机**仍无法加载**
- `Kijai/…:minimax_h3_fastvideo_vsa_datafree_1300step_4step_int8_convrot.safetensors`（**21.33 GiB**，1082 tensors）：50 块、`[1025,8]`、250 个 `comfy_quant` 全为 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`、**每块多一个 `attn.to_gate_compress.weight` I8 `[7168,5376]`** + `weight_scale`。
- **本机 `grep -c gate_compress` = 0**（全源码树），且 `untranslatable_tensor()`（`minimax-h3-diffusers-layout.cc:117`）对任何无 native 名的 tensor **整文件拒绝**。
- 这与上游 **issue #56**（`AugustRush/vpipe:omniref-vsa`，2026-10-22，**746 行 15 文件，GitHub 报 Able to merge，0 评论，已挂 34 天**）描述的失败**完全一致** —— 即「社区已有权重 + 现成 PR，上游未合」。
- ⇒ **VSA 是本机 H3 家族里唯一「权重齐、PR 齐、只差合入」的能力缺口**。与 P42（Tiny 16 宽）不同，这条不需要改 kernel，只需一张名字映射 + VSA 压缩逻辑。

### K182 ★ 官方仓 `MiniMaxAI/MiniMax-H3` 11-24 发生「误合 PR #112 → 12 分钟内 revert」
- `ebc970b115`（04:53:34，title 为阿拉伯语「换装…」）→ `12253298ad`（04:56:04，「Revert accidental merge of PR #112」，恢复 `.gitattributes` 并删掉误合图片）。
- 性质：**非技术变更**（误合社区图片 PR），权重与代码**零影响**；但这是官方仓首次出现「非维护者 PR 被误合并」。
- ⇒ 纪律：官方仓 `lastModified` 变动 ≠ 有新权重。判权重更新必须看 `tree` 的文件 sha/体积，不能只看 `lastModified`。

### K183 ★ Comfy-Org 官方 `model_patches/` 已收录 H3 ControlNet Union（本机仍 0 支持）
- `Comfy-Org/MiniMax-H3` 新增 `model_patches/minimax_h3_fun_controlnet_union{,_2.0}_pruned_{bf16,int8_convrot}`（8.38 / 4.53 / 4.22 / 2.30 GB）。
- 本机 `grep -ri controlnet repo/vpipe --include=*.cc` = **0**。（与既有 §1 ControlNet 结论一致，但此前只知道 alibaba-pai 原始仓，现在**Comfy-Org 官方镜像也收了** → 生态地位升级。）

### K184 ★ 社区侧「latent 空间修复」成为一条独立赛道（非官方，待复现）
- `BobMcoy/Minimax-H3-Temporal-Latent-Upscaler`（11-21 建，11-24 更新，v2.1）：不解码到像素，直接在**首轮 sampler 的 latent 输出**上按 17 帧块检测快运动，只对运动块做 2×/3× 时间膨胀后二次采样，再回收原帧数与 Pass-1 音频；另有 1.5× 空间超分。
- 与本机关系：**vpipe 无 latent 时间膨胀 stage**（`grep -ri latent.*upscal` 无命中）。这是「采样后再修」路线，与本机 RelayVSR/FlashVSR 的「像素域超分」是**不同层**。
- ⚠️ 二手来源 + 仅 ComfyUI 节点，**待复现**，不并入已验证能力。

### K189/K190 ★★★ 文本编码器替代赛道：ClipProj（sd.cpp 已实现，本机契约不符）

> 来源：`leejet/stable-diffusion.cpp` commit `5fa203c`（#2410，2026-11-25 16:29，4 文件 +166/−7）；`NicoLab28/ClipProj-MiniMax-H3` README + `mmh3-4b-ClipProj-v3.1` 权重头（HTTP Range）。

**1）它是什么**：一条**线性投影**把 **Qwen3-VL-4B/8B** 的 hidden 映射到 H3 DiT 要的 **5120 维**，替掉 **Qwen3-VL-32B**。显存 **15.7 GB → 4.5 GB**（4B int8）。不改变 DiT / VAE / 采样器。

**2）sd.cpp 侧实现要点**：`ClipProjConnector`（`input_dim 2560` → `output_dim 5120`）；张量 `W / mean_in / std_in / mean_out / std_out / sink_out`；**只读单层 tap 24**（对照：P-H3 读 `{13,19,25,31,37}` 五层，32B 读 50）；`sink_out` 替换首 token；**不支持 `-mlp` 残差变体**（`else if` 排在 P-H3 之后）。

**3）本机为什么装不上（四条全不满足）**：

| 契约项 | 本机要求 | ClipProj 实际 |
|---|---|---|
| 类名 | `_class_name == "PH3ImageTextConnector"`（`p-h3-image.h:46`） | 无 `config.json`，单文件 6 张量 |
| 位置 | `text_encoder/` 旁的 `text_connector/config.json`（`minimax-h3-text-encoder.cc:451`） | 无目录结构 |
| 张量名 | `proj.weight` / `input_mean` / `input_std` / `output_mean` / `output_std` / `sink_embedding`（`:668-690`） | `W / mean_in / std_in / mean_out / std_out / sink_out` |
| dtype/shape | 全 **F32**；`proj.weight` 为 `[taps*hidden × outw]` 展平 | 全 **F16**；`W [2560,5120]` 二维 |

- 结构上也不同：本机是「**N 个 tap 沿 hidden 维拼接 → 一次投影**」，ClipProj 是「**单 tap → 一次投影**」。不是改名能通的差异。
- 权重头实测：`tap 24`、`d_in 2560`、`d_out 5120`、`n_train_prompts 3331`、`n_train_tokens 8,471,247`、`cos_test 0.6874`、`r2_test 0.4755`。

**4）作者的自我限定（引用时必须带上）**：v3.1 图像分数与 v3 **完全重叠**，与 32B 也「无可分辨差异」——**这不等于相同**（余弦对可数属性是盲的）。32B 换 seed 就重读 75 音素里 5.8 个，v3.1 是 6.4–7.0 ⇒「换编码器 ≈ 重掷一次 seed」。多语种音素错误 −29%（西/法/德/意 −60~74%）。

**5）本机可走的路**：① 打包适配（改名 + 转 F32 + 造 `text_connector/config.json`，`hidden_state_indices: [24]`）——**但单 tap 与 N-tap 拼接是否语义等价，必须先读 `connector_config_` 与 `_proj` 的乘法规约**；② 等上游。收益：24 GB 机器腾 ~11 GB。**登记为 P46，未实施。**

### K192/K193 ★★ 社区 11-25 两条「新形态权重」：GGUF 家族（本机无路径）与 graft 调优 int8（键集全同）

- **`Infinity-io/MiniMax-H3-GGUF`**（11-25 02:21 建，83 dl）：`minimax_h3_{fl2va,ref2va}_pruned-{Q2_K 6.7 / Q3_K 8.7 / Q4_K 11.4 / Q5_0 13.9 / Q6_K 16.6 / Q8_0 21.4} GB` + `UD-Q2_K_XL 8.1 / UD-Q3_K_XL 9.6`。
  - **本机 H3 无 GGUF 加载路径**：`repo/vpipe/generative-models/minimax-h3/` 下 `gguf` 命中 **0**（全树 56 处 gguf 均在 LLM/图像侧）⇒ 记为缺口，不并入能力。
- **`yichengup/minimax_h3-tyc-zs05-ltxqnorm-int8-convrot`**（11-25 08:46，1,141 dl，**20.97 GB**，卡面自述「官方 pruned 的调优变体，**未训练**」）：
  - **与 Comfy-Org `ref2va_pruned_int8_convrot` 逐键相同**（932/932，`only in tyc = 0`、`only in base = 0`），`adaln_t_table [1025,8]` F32 → **本机 loader 不会拒**。
  - 但 metadata 声明 5 处 **graft**：`zspatial_graft`（Z-Image-Turbo 的 `q_norm`，块 30–49，dose 0.5）、`qnorm_graft`（LTX-2.5 `attn1.q_norm`，均值归一 ×1.9340，块 30–48，dose 1.0）、`qnorm_pin`（块 49 rms 5.0）、`adaln_splice none (fl2va throughout)`、`quant_format int8_tensorwise convrot groupsize 256`。
  - ⇒ **「同名不同构」第 5 次，且这次 shape 都一样**：判「能不能跑」要看键集+shape，判「是什么东西」**必须读 metadata 的 graft 声明**。画质差异不可归因到「模型名」。
  - 卡面自述的副作用（**待复现**）：「快动作更有爆发力」但「快速动作可能出现撕裂/拖影/物体被带走」。

### K202/K203 ★★★ 换编码器的第二个社区方案：Qwen3.5-9B + 投影（带 MLP）+ rank32 LoRA —— 但成片 PSNR 只有 14.76 dB

- **仓**：`Alissonerdx/Qwen3.5-9B-Minimax-H3`（2026-11-25 18:54），配套节点 `alisson-anjos/ComfyUI-Qwen3.5-H3`（2026-11-24 建，13 star）。
- **投影（`minimax_h3_qwen3.5_9b_projection.safetensors`，header 1,304 B）**：**9 张量全 F32**
  - `W [4096,5120]`（4096 → 5120）
  - `mean_in/std_in [4096]`、`mean_out/std_out [5120]`
  - **`mlp.0.weight [8192,4096]` + `mlp.0.bias [8192]`、`mlp.2.weight [5120,8192]` + `mlp.2.bias [5120]`** ← **带 MLP 残差**
  - metadata：`tap 20`、`epochs_completed 3`、`n_train_prompts 1138`
- **LoRA（`minimax_h3_qwen3.5_9b_lora.safetensors`，header 65,056 B）**：**530 tensors / rank 32 / 34 个线性模块 / BF16**，全部 `model.language_model.layers.*` 前缀（含 `linear_attn.in_proj_{a,b,qkv,z}`、`o_proj`、`gate/up/down_proj`，另加 `model.visual.merger.linear_fc{1,2}`）。
- **作者自评指标（引用必带全表）**：

| 变体 | text cos | vision cos | overall | 视频 PSNR | FrameCorr |
|---|---|---|---|---|---|
| 仅投影（无 LoRA） | 0.8919 | 0.7873 | 0.8396 | **12.877 dB** | 0.4410 |
| 联合 Epoch1 | 0.9417 | 0.8801 | 0.9109 | — | — |
| 联合 Epoch2 | 0.9492 | 0.8867 | 0.9180 | — | — |
| **联合 Epoch3（当前）** | **0.9507** | **0.8879** | **0.9193** | **14.764 dB** | **0.6310** |

- 差例：case04（4 参考）PSNR **11.104 dB** / corr 0.4808；case03（3 参考）14.743 / 0.3852。
- **⇒ 三条结论**：
  1. **hidden-state 余弦 0.95 只换来成片的 14.8 dB** —— 「编码器对齐 ≠ 成片对齐」。与本机「纹理量 + SSIM + 编造量」三件套同方向：**中间表示不是验收指标**。
  2. **比 ClipProj 离本机更远**：ClipProj 是「**无 mlp**」变体（sd.cpp 的 `ClipProjConnector` 明确写「不支持 `-mlp` 残差变体」），Qwen3.5 是「**带 mlp**」。
  3. 两个方案都要求「**单 tap + 一次性投影**」，本机是「**N 个 tap 沿 hidden 维拼接 → 一次投影**」（K190）——tap 数不同，不是改名能通。
- **状态**：**待复现**。登记 P46，**优先级维持中、期望下调**。

## 2026-11-26 追加（第 32 轮 · 「时调制剪枝」成独立工艺线 + 本机第 5 类不可读形态 + ref LoRA 轻量路线）

### K210 ★★★ WaveCut 风格「时调制剪枝」：把 AdaLN 换成 one-hot 时编码 + 投影

- **方法源**：`iamwavecut/MiniMax-H3-Image-Pruned`（GitHub，2026-11-10，0 star，描述「MiniMax-H3-Image without unused weights（135 → 94 GB, bit-identical images）」）。做法：在**固定采样步**上预先算出时调制，用 **one-hot 时编码器 + 投影**替换整张时调制网络。
- **ComfyUI 参考图路径版**：`Jianqiao1/MiniMax-H3-Image-Lossless-Pruned-ComfyUI`（2026-11-25 18:40）。
  - bf16：`minimax_h3_image_wavecut_style_pruned_reference_bf16.safetensors` **40,234,634,888 B**（66.3 → 40.2 GB）。
  - int8 ConvRot：`…_reference_int8_convrot.safetensors` **20,979,299,938 B**（→ 21.0 GB）。
  - 作者自评（ComfyUI 0.45.0 / RTX 5090 / 4096² / Euler CFG1 / **六步**）：bf16 **5/5 逐像素相同（MAE 0.0000 / PSNR ∞）**；int8 **MAE 9.1674 / PSNR 21.833 dB / 0/5 相同**。对照 Comfy-Org：bf16 22.703 dB、int8 22.178 dB。
  - **关键限制（作者自述）**：只在**参考图路径**上像素等价（含纯黑参考图）；纯 T2I 路径**不等价**，因为原模型在有/无参考时舍入不同。**所有比较用 ComfyUI，不用 diffusers**。
  - **定量风格 sigma 表**：`1.0, 0.9675236940383911, 0.8875485062599182, 0.75, 0.5327739119529724, 0.23200887441635132, 0.0`（写进 `ManualSigmas`）。
- **⚠️ 待复现**（社区二手 + 作者自测，未见第三方复现）。

### K211 ★★★ 本机第 5 类「看着像 H3、打不开」：宽 8 AdaLN + 无前缀 + 无曲线表

| | bf16 件 | int8 件 |
|---|---|---|
| tensors / 字节 | 531 / 40,234,634,888 | 981 / 20,979,299,938 |
| 前缀 | **无** `model.diffusion_model.` | **无** |
| `adaln_t_table` | **无** | **无** |
| AdaLN 投影 | `blocks.N.adaln_proj.linear.weight BF16 [96768, 8]` | 同（BF16） |
| `time_embedder` | **极窄**：`proj_in [16,256]`、`proj_out [8,16]` | 同 |
| 额外 | — | `blocks.N.attn.comfy_attention.config`（`[{"attention":"comfy_kitchen_int8"}]`，本机 grep = 0） |

- **本机判据链**（`metal-minimax-h3-transformer.cc:640-661`）：
  - `comfy_saved` = `is_comfy_saved_dit_file()`（要求有 `model.diffusion_model.` / `diffusion_model.` 全前缀）**或** （`has("adaln_t_table")` 且 `has("blocks.0.attn.qkv_proj.weight")`）。
  - 本件三条都不满足 → 直接 fail **「is neither a Comfy-Org H3 component, an H3 DiT ComfyUI saved, nor one in the diffusers naming」**。
- **第 5 类的命名**：这类是「**one-hot 剪枝形态**」——宽 8 的 AdaLN + 极窄 `time_embedder` + 无曲线表，本机**没有任何识别分支**（既不是 pruned 曲线形态，也不是 full-model 形态）。
- **为何不是「加个 adaln_t_table.bin 就能读」**：本机 pruned 分支要求 `curve_grid >= 2` 且 `time_dim == 8`（`:831`），而 `curve_grid` 只能来自 `adaln_t_table`；本件的 `time_embedder.proj_out [8,16]` 说明它的「8」是**输出维度**不是曲线网格。语义不同，**不能靠补一个旁挂表绕过**。

### K216 ★★ 社区另辟的 FL2VA→Ref2VA 轻量路线：「ref LoRA」

- `Kijai/MiniMax-H3-experimental` README 原文：**「ref lora is the difference between fl2va and ref2va, completely experimental, I don't even know if it has a use case at this point.」**
- `wip/` 下另有 `minimax_h3_ref2va_pruned_w6a8_g32.safetensor`（指向 `Comfy-Org/comfy-kitchen` PR **#191**）。
- **与本机现象的关系**：本机两个 partition 的 transformer config **字节相同**、行为不同（见 `metal-minimax-h3-transformer.cc:434-446` 的注释）。社区用「就差一个 LoRA」解释同一现象。**待复现**——若成立，则 FL2VA 单份下载可覆盖两任务，能省一半磁盘。

### Kajai `wip/` 与根目录的量化 VAE 全谱（K217 的来源）

| 文件 | 字节 | 说明 |
|---|---:|---|
| `minimax_h3_lightvae_lite_encoder_fp16.safetensors` | 203,172,976 | lite VAE 的编码器（fp16） |
| `minimax_h3_lightvae_lite_vae_int8_convrot.safetensors` | 1,036,943,392 | **lite VAE 解码器 int8**（最小候选） |
| `minimax_h3_lynnreal_light_vae_int8_convrot.safetensors` | 2,137,493,384 | LynnReal light VAE（来源 `stdstu123/LynnReal-Onmi-light-vae`，自报 1.3× faster） |
| `minimax_h3_mt_video_vae_int8_convrot.safetensors` | 2,811,065,896 | mt video VAE |
| `minimax_h3_video_vae_int8_convrot.safetensors` | 3,171,670,912 | 官方 VAE 的 int8 版 |

- README：「int8_convrot VAE needs ComfyUI 0.36.0 for maximum speed benefit / It speeds up VAE decode times by ~2x」。
- **本机不认**（K217）：VAE 走 `.scales`/`.biases` 仿射量化，不是 `.weight_scale`/`comfy_quant`。

### 上游与生态快照（第 8 日静默，逐日复查）

- vpipe：HEAD `a6a1f53`（11-23 09:54）、release **v0.1.110**（11-01，落后 **26 天**）、issue 14 全开、PR 0、273 star / 27 fork。
- sd.cpp：`52491bd` #2423 DGL 内联媒体预览 → H3 相关仍只有 11-25 `5fa203c` ClipProj(no mlp)。
- ComfyUI：`f40a4fbb` frontend 1.59.15 / `a2103ae6` Meshy / `b27006af` Recraft，无 H3。
- LightX2V：`83a424a`（README 文案）。
- 社区新仓：`SOLRICKS/3D-Animation-Style-MiniMax-H3`（rank16 step1250 LoRA + 5 份 V3 workflow）、`Coffmeteor/MiniMaxH3-Realism-Turbo-Remix`（908 dl）、`pmczip/MiniMaxH3_RefMod`（1,634 dl）。

## 第 33 轮增补（2026-11-27 00:30）—— 生态快照第 9 日 + 三条新支线

- **上游仍静默第 9 日**：HEAD `a6a1f53`（`author.date 2026-11-23T09:54:27Z`、`pushed_at 11-23T11:20:51Z`）、release **v0.1.110**（11-01，落后 **26 天**）、issue **14 全开**（#59/#58/#56/#55 仍 0 评论）、**PR 0**、**274 star（+1）/ 27 fork / 36,920 KB**。
- **LightX2V 单日 3 条但全非 H3**：`1e912006` LongCat-Video-Avatar 1.6（#1762）、`d9b1099d` Seed-VC 原生音频转换（#1758）、`239537fc` YuE2 音频生成（#1755）⇒ H3 主线仍是 `7fc25cd`（#1730，11-25）。
- **sd.cpp 单日 5 条，H3 零**：`e637c7bc` server Web UI（#2437）、**`ea3f6ec7` LTX INT8 ConvRot 载入修复（#2436）**、**`6b51a955` W4A8 复用 INT8 GEMM（#2435）**——两条量化基础设施改动**只服务 LTX/通用路径**，H3 相关仍停在 11-25 `5fa203c` ClipProj(no mlp)。
  - ⚠️ 注意别误读：`#2436 / #2435` 的「INT8 ConvRot / W4A8」**不是** H3 支持，别当成 H3 量化进度。
- **ComfyUI 零 H3**：`8b0f1071` VBAR pins（#17837）、`4a4b3409` Seed/OpenRouter 节点迁移、`ef507153` TextGenerateV2 流式预览。
- **ModelScope**：`lightx2v/Minimax-h3-Turbo` 仍 **31 项**（与上轮同）——本轮镜像直连 `huggingface.co` 全域不可达（见下「踩坑」），ModelScope 侧未再逐项复核。
- **新支线 ①「预烘 AdaLN 表」第三家**：`OpenVDN/vdn-minimax-h3-edge`（`freevideo-fp8-variants-v1`，535 payload 全校验），`adaln-tables-v2-*` 每文件 8 个 `step_N BF16 [6|9, 32256]`。与 K210（宽 8 one-hot）、K205（`adaln_basis [8,2688]`）并列，**三种互不兼容布局**；本机一种都不认。
- **新支线 ②「三件套交付」**：`vantagewithai/MiniMax-H3-comfyUI-GGUF`（11,153 dl / 28 like）= 22 个 GGUF（fl2va/ref2va × 11 档）+ 4 个 8 步 acc LoRA + 7 份 workflow。社区交付单位从「一个权重」变成「权重+LoRA+workflow+注意力补丁」。
- **新支线 ③「像素头」**：`pocis/MiniMax-H3-Video-PixelHead`（92 tensors / 95.9 MB F32，`eval_psnr_db 31.97`，作者自标 `experimental_preview_v0.2.0_not_recommended_for_production`）——DWD 路线的首个推理侧实现，本机无通路。
- **编辑型 LoRA 扩支**：`VoidEclipseAI/MiniMax-H3-ReFrame-VideoInpainting-LoRA`（596 MB，画布内重绘）、`Uhvg856/MiniMax-H3-Person-Remover-LoRA`、`Uhvg856/MiniMax-H3-Character-Swap-LoRA`、`ausboss/MiniMax-H3-Image-Outpaint-LoRA`（13 like）⇒ 「人物/物体级编辑」已成独立品类。
- **检索通路退化（新）**：本轮 `huggingface.co` **全域超时**（DNS 解析到 157.240.13.8，TCP 无响应，`api/models`、`resolve` 均 `000` 25 s 超时）；`hf-mirror.com` 的 **`resolve` + Range 完全可用**（返回 206 与正确首 8 字节）。⇒ 读头可全部走镜像，不再依赖直连。

## 第 34 轮增补（2026-11-27 02:30）—— 生态快照第 10 日 + sd.cpp 换编码器双向推进

### 上游与三条相邻线（逐日复查，本轮为**有增量**的一次）

- **vpipe 上游：第 10 日静默（零增量）**。HEAD 仍 `a6a1f53`（`author.date 2026-11-23T09:54:27Z`、`committer.date 11-23T11:14:45Z`、`pushed_at 11-23T11:20:51Z`）；
  release 最新仍 **v0.1.110**（11-01）⇒ **落后 26 天**；issue **14 全开**（#59/#58/#56/#55 的 `updated_at == created_at`、0 评论）；
  **PR total_count = 0**；**274 star（与上轮同）/ 27 fork / 36,920 KB**。
- ★★ **sd.cpp 出现本轮唯一的实质增量（换编码器线双向推进）**：
  - **`439e77a5` PR #2424「support `-mlp` variants of ClipProj-MiniMax-H3」已于 2026-11-26T13:12:17Z 合入**——补上了 #2410（11-24，no-mlp）的缺口，
    现在 `mmh3-8b-ClipProj` / `-mlp` / `v3.1` / `v3.1-mlp` **四种 connector 全支持**（含 linear+mlp refiner 与纯 mlp）。
    ⇒ **K190/K202 里「sd.cpp 也不支持带 MLP 残差变体」这条前提被上游推翻**；本机 `minimax-h3-text-encoder.cc` 的 connector 契约仍是 6 张量「无 MLP」式（`:655-690`），
    因此 **P46 的对手（sd.cpp）已具备本机没有的能力**，P46 从「跟跑」变成「落后一个变体」。
  - **`2414`（open，未合）「latent continuation」**：`--save-latent` / `--continue-latent` / `--pin-frames`，从上一段**尾 latent** 续接而非尾**像素**帧
    （作者说明：像素帧续接有构图漂移、且音轨每段重启）。本机全树 `save-latent|continue-latent|pin-frames` grep = **0** ⇒ 长视频拼接是**新增缺口**（非 H3 独有，但直接影响 >10 s 交付）。
  - 其余 4 条与前一轮同源、无 H3：`e637c7bc` server Web UI（#2437）、`ea3f6ec7` LTX INT8 ConvRot（#2436）、`6b51a955` W4A8 复用 INT8 GEMM（#2435）、`00a944fd` lingbot rms_affine 融合（#2422）。
- **LightX2V 单日 4 条，仍全非 H3**：`c1e33b28` intel xpu B70（#1763）、`1e912006` LongCat-Video-Avatar 1.6（#1762）、`d9b1099d` Seed-VC（#1758）、`239537fc` YuE2（#1755）。
  ⚠️ 组织名是 **`ModelTC/LightX2V`**；`api.github.com/repos/lightx2v/LightX2V` 返回 **404**（不是改名跳转，别当仓没了）。
- **ComfyUI 零 H3**：`8b0f1071` VBAR pins（#17837）、`4a4b3409` Seed/OpenRouter → Comfy Router（#17960）、`ef507153` TextGenerateV2 流式预览（#17996）。
- **ModelScope `lightx2v/Minimax-h3-Turbo` 仍 31 项**（README 于 2026-11-24 14:36 UTC 改过文案，权重未动）；
  **新增复核 `lightx2v/Minimax-H3-Turbo-Fusion` 共 48 项**（2026-11-24 18:49 UTC 一次性上传）：`pruned/` 6 个 safetensors + 非 pruned 6 个 + `assets/`（case1/2 图 + 对比 mp4）+ `configuration.json`。
- **Comfy-Org/MiniMax-H3**：`lastModified 2026-11-15`、**33,258,212 dl / 2,853 like**（权重仓本身已 12 天未动）。

### 本轮社区面（11-26 单日，与第 33 轮**去重后**的新仓）

> 第 33 轮已记的 `vantagewithai` / `javawock7618` / `pocis` / `OpenVDN` / `MATLOWAI` / `VoidEclipseAI` / `Uhvg856` / `ausboss` / `aevionlabs` / `Infinity-io` / `klassas` / `Jianqiao1` / `Alissonerdx/Qwen3.5-9B` 不再重复。

- `Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ`（**新品类：`pi-H3` 的 NVFP4/GPTQ 落地方案**，含 DiT + DWD 头 + 32B 文本编码器三件，面向 Blackwell）。
- `Alissonerdx/TE-PK-Minimax-H3`（**新品类：零梯度闭式投影换编码器**，8 个 key、20–105 MB；同作者 `ComfyUI-H3-Text-Encoders`）。
- `loom-draft/pytraveler-MiniMax-H3-Prompt-Rewriter-Qwen3.8-27B-{FL2VA,Ref2VA}-loom`（**提示词改写器作为独立仓**、F2VA/Ref2VA 双版本）。
- `ibyteohdear/MiniMax-H3-Pruned-{DMD-FL2VA-Turbo,LightX8-hybrid}-Fused` 更新（497/502 dl；仍是 4 分片 diffusers 目录 + `time_embedder.table`）。
- `haubnh/FrameRush-Minimax-H3`、`Jim507735/Minimax-H3-LongVideo`（均 3 文件、**无 README**）、`nnndite/minimaxh3image`、`mimba/minimax-h3`、
  `bp-5193/MiniMax-H3`、`PYTHAI/MiniMax-H3-fork`、`klassas/minimax-h3-loras`、`RunningHubAI/rh-minimax-h3-image-123-1500-lora`（7 个**空壳/占位仓**，0 dl）。
- ⇒ 与第 33 轮相比，重心从「编辑型 LoRA」转向 **「pi-H3 的量化落地」+「换编码器」** 两条工程线；空壳仓比例明显上升（11-26 单日 30 仓中 ~8 个无内容）。

### 检索通路（本轮复核，含一条新坑）

- `huggingface.co` 仍**全域不可达**：`api/models/Comfy-Org/MiniMax-H3` 与 `api/models?search=` 均 `000`（12.1–12.2 s 恰好等于 `--max-time`）。
- `hf-mirror.com` 同路径 **200 / 0.76 s**；`resolve/main/<file>` + `-r 0-7` 稳定 **206** 且首字节正确。⇒ **镜像优先**的规则本轮继续成立（第 3 日）。
- **新坑：镜像上「不存在的文件」返回 404，但存在性判断不能只看 `resolve`** —— 本轮 `Jim507735/Minimax-H3-LongVideo` 的 `README.md` 与随机文件名**都返回 404**，
  而 `api/models/<id>` 报 3 个 siblings ⇒ 该仓只有 3 个非 README 文件。**判「仓空不空」要看 `api/models` 的 siblings，不要用 `resolve README` 的结果反推**。
- **新坑：`api/models/<id>` 的 `siblings[].size` 依然全 `None`**（第 3 日复现）；体积只能 `curl -sIL | grep -i content-length`（本轮 6 个文件全用此法）。

## 第 35 轮增补（2026-11-27 04:30）—— 生态快照第 11 日 + 「后处理」与「调参 graft」两条线的新形态

### 上游与相邻线（逐日复查）

- **vpipe 静默第 11 日**：HEAD 仍 `a6a1f53`（`author.date 2026-11-23T09:54:27Z`），release 仍 **v0.1.110（2026-11-01）→ 落后 26 天**，
  issue **14 全开**（#59/#58/#56/#55 均 `updated_at == created_at`、0 评论），**PR total_count = 0**，**274 star / 27 fork / 36,920 KB**（与第 34 轮逐位相同）。
- **LightX2V（`ModelTC/LightX2V`）5 条全非 H3**：`c1e33b28`（11-26 17:10）Intel XPU B70 修复 #1763、`1e912006` LongCat-Video-Avatar 1.6 #1762、
  `d9b1099d` Seed-VC #1758、`239537fc` YuE2 #1755、`83a424ac` README 文案 #1757。H3 侧仍停在 **11-25 06:41 的 `7fc25cdc`（#1730 蒸馏 best practices）**。
- **sd.cpp 6 条，H3 只前进半步**：`439e77a5`（11-26 13:12）#2424 `-mlp` 变体（第 34 轮已记）；
  新 **`e637c7bc` 13:48 #2422 lingbot 视频 rms_affine 调制融合**、`fce8619b` 13:36 #2434 FLUX.3 fused QKV、
  `6b51a955` 15:00 #2435 W4A8 复用 INT8 GEMM、`ea3f6ec7` 15:50 #2436 LTX INT8 ConvRot 载入修复、`e637c7bc/e637`… 其余为 server/WebUI。
  ⇒ **#2435/#2436 仍只服务 LTX 与通用路径，不是 H3 量化进度**（K229 的提醒继续成立）。
  另 **PR #2357（open，未合，11-15 起无更新）「MiniMax-H3 2D-conv latent upscaler」**：新增 `minimax_h3_latent_upscaler_2d_conv_v1`（2D conv + 两个共享时间块、无 attention/SE/大核），
  与已合的 **#2249（3D-conv，2026-11-04 关闭合入）** 并列 ⇒ sd.cpp 也只支持 **3D-conv 这一支**，与本机同。
- **ComfyUI**：`2b33af49`（11-26 19:08）#18015 Pruna 定价、`8b0f1071` #17837 VBAR、`4a4b3409` #17960 Seed/OpenRouter、`ef507153` #17996 —— **4 条全无 H3**。
- **ModelScope**：`lightx2v/Minimax-h3-Turbo` 仍 **31 项**（README 11-24 改文案，权重未动）；`Minimax-H3-Turbo-Fusion` **15 项顶层 + `assets/` + `pruned/`**，
  `pruned/` 4 个 safetensors（4/8 步 × lite_r32/全量）**sha 两两不同**（K240 结案，见 768p-adapters 第 35 轮第 6 条）。

### 本轮社区面（11-26 单日，与第 33/34 轮**去重后**）

- 新品类：**latent upscaler v2 重训族**（`George0667/MiniMax_Temporal_Upscaler`，v2 + v2_temporal，478 dl）、
  **跨模型 q_norm graft**（`yichengup/...ltxqnorm-int8-convrot`，1,141 dl / 8 like，20.97 GB）、
  **AMD Loom 打包**（`loom-draft/pytraveler-...-Prompt-Rewriter-Qwen3.8-27B-{FL2VA,Ref2VA}-loom`，`.loom` 程序 + GGUF 卡片，**不是 H3 权重**，只是提示词改写器的部署包）。
- **gated 仓首次出现**：`linkqpsfa/minimax-h3-{i2v,unc-i2v}-weights`（11-26）siblings 可见但 `resolve` 全 403 `GatedRepo` ⇒ 社区开始用「限制访问」分发 H3 权重，检索时不可按体积判断内容。
- 空壳/占位仓比例未见改善（`mimba/minimax-h3`、`nnndite/minimaxh3image`、`PYTHAI/MiniMax-H3-fork` 等仍 0 dl、无权重）。

### 检索通路（第 4 日复核）

- `huggingface.co` 直连**仍未恢复**（本轮未再试，沿用镜像；`api/models` / `resolve` 全走 `hf-mirror.com`，均 200）。
- `hf-mirror.com` 两个新坑：**① 403 GatedRepo 的 `content-length`（183/191）是错误体长度，看着像文件体积**；
  **② `curl -sIL` 不带 `-L` 时 302 目标不展开，`content-length` 直接给 183**——必须 `-sIL`（大 I 大写）才跟跳转，小写 `-i` + `-s` + `-L` 亦可。
- `api/models/<id>` 的 `siblings[].size` **第 4 日仍全 `None`**；体积一律 `curl -sIL | grep -i content-length`。
- ModelScope 的 `repo/files` 顶层会返回 `Type: tree` 的目录项且**不带子项列表**；取子目录要再打一次 `Root=<dir>`，本轮 `pruned/fl2v`、`pruned/ref2v` 均不存在（目录名是 `pruned/` 下平铺）。

## 第 36 轮增补（2026-11-27 06:30）

### 上游（零增量，第 12 日）
- `tgo-app-dev/vpipe` HEAD `a6a1f53`（author 11-23T09:54:27Z / pushed 11-23T11:20:51Z），**274 star 连续第 3 日不动**、27 fork、36,920 KB、issue 14 全开 0 评论、PR 0。
- release **v0.1.110（11-01）** 落后 main **26 天**。引用上游能力必须写 commit。
- sd.cpp 11-26 合入两条与本机相关：**#2435**（W4A8 改走 INT8 GEMM，删独立 matmul，+692/−1496/29 文件）、**#2436**（`convrot_groupsize` 缺省 **256**，与 ComfyUI 对齐）。本机 `Declared` 的默认也是 256 ⇒ **三方一致**（新少见的无分歧项）。

### 新生态线（第 4 次重心迁移）
| 线 | 代表 | 形态 |
|---|---|---|
| 编辑型 LoRA | `Uhvg856/*`、`ausboss/*` | 11-26 前的主流 |
| pi-H3 量化 + 换编码器 | `Maximilian228/*NVFP4-GPTQ`、`Alissonerdx/TE-PK` | 第 33/34 轮 |
| 后处理重训 + 跨模型 graft | `George0667/*Temporal_Upscaler`、`yichengup/*ltxqnorm` | 第 35 轮 |
| **货架仓 + 整模型镜像** | `Enigma4869/h3`（**422 个 .safetensors**，三层目录）、`vml12/Pika-H3-Flex`（96 文件全量镜像 66.28 GB 索引） | **第 36 轮** |

- 空壳继续增：`RunningHubAI/rh-crown-…`（1 文件无权重）、`Lora-Daddy/h3-writer-hauhau`（4 文件无权重）。
- `huggingface12341/zsf-h30` 有 4 分片 `model-0000x-of-00004.safetensors`（疑似整模型再分发，未读头）。

### 官方仓
- `MiniMaxAI/MiniMax-H3`：lastModified **2026-11-24T04:56Z**、**6,012,871 dl / 7,411 like**。
- `lightx2v/Minimax-h3-Turbo` 31 项未动；`Minimax-H3-Turbo-Fusion` 权重 11-24 18:50Z 未动；⚠️ **文件数口径**：`Recursive=false` 15 项 / `true` 48 项（K264）。

### 检索通路
- 镜像优先第 4 日成立；`huggingface.co` 未试（已知 `000`）。
- **`x-linked-size`** 是 302 上唯一可信体积字段（本轮 4 件一次拿全）。
- ComfyUI 的 `search/issues` 本轮返回体缺 `total_count` 且无 `items` ⇒ **接口抖动 ≠ 零结果**（判零须 HTTP200 + 空数组）。

---

## 6. HyperFlow H3 Flash：从「另一族」到 upstream 一等公民（2026-11-28 · 第 37 轮 · K266–K269）

> 来源：上游 `docs/MINIMAX-H3.md`（commit `41a694a2`，271,340 B）新增 120 行专章、`stages/model-catalog.cc` 双条目、
> `tests/unit-tests/hyperflow-h3-flash.cc`（1,093 行）、HF 镜像零下载读头。

**定位变更**：第 1 轮（K12）与第 20 轮（K116）都把它记为「社区另一族、与 vpipe 无关」。**文档层已错**——它是官方文档的一等章节，走 `generate-video` 的 `dit_dir`（不是 LoRA）。但**本机层仍不支持**（见下）。

### 三个文件自述的架构变更

| 变更 | 内容 | 本机（`d72c22f`）状态 |
|---|---|---|
| **块删除 + 重编号** | FL2VA 删 **6 / 21 / 22** ⇒ **47 块**；Ref2VA 删 **9** ⇒ **49 块**。文件从 0 重编号，原编号只存 `__metadata__.hyperflow.dropped_blocks` | `dropped_blocks` grep = **0** |
| **低秩投影对** | 部分投影存成 `up @ down`，rank **pad 到 64**；FL2VA **102 对 / 18 块 / 最宽 3200 / 合计 2.667 GB**；Ref2VA **114 对 / 19 块** | `.up.weight` 只在 vdn-branch 与 quantizer 命中，**DiT 无低秩对通路** |
| **双时间内建** | `endpoint_time_embedder` 是模型的一部分（与 `time_embedder` 形状同构，各 4 张 F32），每次前向给 `(t, r)`；**AdaLN 读 16 维**（官方 pruned 是 8 维）；**无单时间模式** | `endpoint_time_embedder` 只作为 **HyperFlow LoRA 的因子名**出现（`metal-minimax-h3-transformer.cc:5198/5225`），**不是模型自带张量** |

### `curve_dit`：官方化的「跨模型时间调制嫁接」

pi-H3 训在 pruned 形态的时间调制上，Flash 没有。做法：

```json
"dit_dir":  "VideoRebirthAI/hyperflow-h3-flash-fl2va-int8-convrot",
"curve_dit": "Comfy-Org/MiniMax-H3-FL2VA-pruned-int8-convrot"
```

⇒ Flash 的块跑 **stock pruned 曲线 + 其 AdaLN（单时间）**，pi-H3 的 LoRA / 全张量覆写按**原编号**绑定（落在 6/21/22 的跳过并报），`final_layer` / DWD 头 / 4 步采样器照旧。只读 stock 文件的曲线表与 AdaLN（约 **0.15 GB**）。此路径下 **flow-map 适配器被拒、VDN 分支被拒**。

M5 Max 832×480×73 + Sol：**23.4 s / 22.9 GB** vs pi-H3 直接跑 pruned DiT **29.7 s / 27.4 GB**。

> **与 K247 民间 graft 的区别**（重要）：K247 是手工换 `attn.q_norm` 增益（跨 LTX-2.5 / Z-Image，**行为未知**）；`curve_dit` 只换**时间调制的数据来源**（曲线表 + AdaLN 复用），**不改任何权重语义**。P56 的 QC 判据要按这两类分开写。

### 本机判定（K277）

`libvpipe.0.dylib`（`0.1 (9db5dd7*0)`）strings：`hyperflow` **0** / `curve_dit` **0** / `endpoint_time_embedder` **0** / `tensor-parallel-flash` **0**。

⚠️ **但 `pi-H3` strings 也是 0，而本机确实支持 pi-H3** ⇒ **`strings` 只证有、不证无**。判「本机不支持 Flash」的真依据是**源码树三结构键 grep 全 0** + 本地树停在 `d72c22f`（11-20，落后 HEAD 87 个 commit）。

### 派生仓矩阵（2026-11-27 快照）

| 仓 | dl | 说明 |
|---|---|---|
| `VideoRebirthAI/hyperflow-h3-flash`（官方） | 1,019,175 | 8 个目录：`fl2va/ref2va` × `bf16 / gguf / int8_convrot / int8_convrot_comfyui`；**权重停在 2026-11-14** |
| `BennyDaBall/HyperFlow-H3-Flash-INT8-ComfyUI` | 126,064 | 单文件 int8 |
| `BennyDaBall/HyperFlow-H3-Flash-NVFP4-ComfyUI` | 6,435 | NVFP4 |
| `hoidhxd/HyperFlow-H3-Flash-INT8-ComfyUI-Hybrid` | 244 | **`b25-49` 命名 ⇒ 只量化后 24 块，前半 bf16** |
| `moonbox-dev/…-GGUF` / `…-ref2va-GGUF` | 3,248 / 1,663 | GGUF |
| `hancheng-ai/…-MLX-Serve-{8bit,4bit}` × 2 partition | 286 / 275 / 207 / 201 | MLX |

---

### 2026-11-28（第 38 轮）修正与新形态

**⚠️ 体积修正（向后覆盖）**：

| 文件 | 本文档旧值 | **现测（`x-linked-size`）** |
|---|---|---|
| `Comfy-Org/MiniMax-H3:vae/minimax_h3_video_vae_int8_convrot` | 3,171,670,912 | **2,811,065,184** |
| `Comfy-Org/MiniMax-H3:vae/minimax_h3_video_vae_fp16` | — | **5,207,808,496** |
| `Comfy-Org/MiniMax-H3:vae/minimax_h3_sol_vae_fp16` | — | **3,596,335,728** |
| `Comfy-Org/MiniMax-H3:vae/minimax_h3_sol_vae_int8_convrot` | — | **1,988,306,504** |

理由：该文件提交史停在 10-29 之前（`4b53a35191` 仅改 README/模板）⇒ 文件未换过；旧值与社区 `mt_video`（2,811,065,896 B）仅差 712 B ⇒ 旧记录为串位。**int8 相对 fp16 = −46%**（旧口径 −39%）。

**新形态两枚**：

| 仓 | 文件数 | 说明 |
|---|---|---|
| `MistyViolet/MiniMax_H3` | 66 | **整机套装**：`LLM/`（Qwen3.8-27B `UD-IQ3_XXS`/`UD-Q8_K_XL` GGUF + `mmproj-BF16`）、DiT ×2（官方 int8 + K282 hybrid）、text_encoders ×3、vae ×3、`latent_upscale_models/h3_upscaler_lms_v0.1`、`loras/` 11 + `loras/minimaxh3/` 12、`semantic_bridge/t8_compat/`、中文目录 `自動續接長視頻音頻驅動數字人/models/`（12 个 DiT 变体）。**493 dl / 0 like** |
| `AI-KSK/minimax-h3-vbvr-v2-video-reasoning` | 7 | **无权重评测仓**：`workflow.json`(19 节点/22 链) + `CHECKSUMS.txt` + 中英 README，9 场景 18 片段、4 维判据，外链 B 站/YouTube/RunningHub |

**空壳族**：`RunningHubAI/rh-*` 3/3 只有 `.gitattributes`。


---

## AdaLN 的三种形态（2026-11-28 第 39 轮，K294）

| # | 形态 | `time_embedder.proj_out` | 时间表 | 例 |
|---|---|---|---|---|
| 1 | 官方 pruned | **无 t-MLP** | `adaln_t_table [1025,8]` | `Comfy-Org/…pruned_int8_convrot` |
| 2 | 折叠进 t-MLP 输出（WaveCut） | `[8,16]` | 无 | K211 的 WaveCut 件 |
| 3 | **预烘 t-MLP + 8 宽折叠基（QuantFunc / SVDQuant）** | `[2688,5376]` | 无（但有 `adaln_fold_basis [8,2688]`） | `QuantFunc/…int4_r128` |

⇒ 判「像不像 pruned」**不能只看 `adaln_proj.linear.weight` 的宽度**（三者都是 8），要看 `time_embedder.proj_out` 的 **out 维**（无 / 8 / 16 / 2688）。
本机 `comfy_saved` 判据硬性要 `adaln_t_table`（`metal-minimax-h3-transformer.cc:648-652`）⇒ 形态 3 **落在缝里**（fail「is neither a Comfy-Org H3 component…」）。

## 分发形态第 8 种：整仓打包 diffusers 源码（K298）

`ibyteohdear/MiniMax-H3-Pruned-{LightX8-hybrid,DMD-FL2VA-Turbo}-Fused` 各 **1423 文件**，其中 **1412 个在 `diffusers/` 下**
（`diffusers/__init__.py`、`diffusers/commands/*.py`、`diffusers/__pycache__/*.cpython-311.pyc`），
真权重只有根目录 **4 个 `diffusion_pytorch_model-0000{1..4}-of-00004.safetensors`**。

⇒ 与「`siblings ≤ 2` 先当空壳」（K288）互补：**上界也要看**，上千的多半打包了源码/缓存。
统计「有效仓」时先看 `topdir` 分布，`diffusers/` 下 `.py`/`.pyc` 一律不计。

## 换编码器：TE-PK `pk_lora` 方言（K299 补）

`Alissonerdx/TE-PK-Minimax-H3:gemma4/minimax_h3_32b_pk_lora_gemma4_e4b.safetensors` = **520 tensors 全 F16**：
非 `te_lora` 只有 4 个（`scale F32 [1]` / `R F16 [15360,5120]` / `donor_mean [15360]` / `target_mean [5120]`），
余 516 个是 `te_lora.layers.*.{self_attn.{q,k,v,o}_proj, mlp.{gate,up,down}_proj}.lora_{A,B}`，rank 32。

**`grep sink` = 0** ⇒ README 里的 `inject_token0_sink = True` 是**运行时注入 Qwen3-VL-32B 的 20 KB Token-0 向量**（`<0.01 ms`，零训练），
**不是**权重里的 `sink_embedding`。⇒ 判「能否塞进本机 connector」**不能靠 README 功能名对齐，要 dump 张量表**（本机要 6 张量含 `sink_embedding`，K237）。

## 官方 H3-Image 的三件套（2026-11-28 第 40 轮，K304）

`MiniMaxAI/MiniMax-H3-Image` = **100 文件 / 1,084,642 dl / 2,629 like**（`created 11-03`，`lastModified 2026-11-16T10:00Z`）。

| 文件 | 体积 / 结构 | 含义 |
|---|---|---|
| `pdd_fused_heads.safetensors` | **12,388,808 B / 2 tensors 全 F32**：`video_out.weight [6, 96, 5376]` + `video_out.bias [6, 96]` | **6 个 step 专用输出头**（96 = patch `1×2×2` × latents 24）；K94 的 `step_head_of` 从机制变实体 |
| `pdd_config.json` | `num_inference_steps 6`、`sigmas [1.0, 0.9675237, 0.8875485, 0.75, 0.5327739, 0.2320089, 0.0]` | 六步**显式** sigmas（不是 sgm_uniform 网格） |
| `transformer/` | **66,279,032,256 B / 12 分片 / 531 键** | DiT 本体；**同一份权重在 `transformer_diffusers/` 再存一遍**（14 文件） |
| `transformer/config.json` | `_class_name = MiniMaxH3DiTModel`（**不是** `MiniMaxH3Transformer3DModel`）、`audio_enabled false`、`adaln_out_features 96768`、`final_adaln_out_features 10752` | ⚠️ **同一模型两种 `_class_name` 拼写**，引用必须带文件出处 |

**体积口径三档**：DiT 单独 **66.28 GB** / 「图像包」（含 VAE + 文本编码器）**68.65 GB** / 全仓含 `transformer_diffusers` 重复份 **≈ 132 GB**。⇒ 引「H3-Image 多大」必须带口径。

**社区二改的体积对照（待复现）**：MLX-8bit 全量 **42.6 GB**（DiT 22.4 + TE 20.2，README 自报 16 GB Mac / 512×640 / 62 s / 3.25 GB 峰值）；candle `q8` **68.9 GB**（DiT 35.30 + TE 33.71，**因 Q8_0=8.5 bpw 反比官方 fp8 大**）。⇒ 本机可用 **35 GiB**，**最省的 MLX 件仍差 8 GB**。

## 适配形态第 7 种：独立 MLP semantic bridge（2026-11-28 第 40 轮，K305）

`MistyViolet/MiniMax_H3:semantic_bridge/t8_compat/BUNNY_H3_ActionLogic_Bridge_V1_T8_Compat.safetensors`
= **22,046,928 B / 6 tensors 全 F32**：`fc1 [512,5120]` / `fc2 [512,512]` / `fc3 [5120,512]`（**5120 → 512 → 5120 瓶颈 MLP**，≈5.51 M 参数）。

`__metadata__` 要点：`bridge_type BUNNY_H3_ActionLogic_Bridge`、**`target_h3_layer "49"`**、`operation "lossless_metadata_wrap"`、`schema t8_semantic_bridge_v1`、`source {JOKER141/BUNNY_H3_Conditioning_Bridge, rev 658bfbb0}` + `source_sha256`、`activation silu`、`recommended_alpha_start "0.10"`、`recommended_magnitude_match per_token`、`teacher_val_cos 0.350` / `val_rep_cos 0.996` / `val_corr_cos 0.997`、`formal_prompts 2400`。

⇒ **与 LoRA 的本质差别：不是权重增量，而是整层替换**（`lossless_metadata_wrap` 把原网关包进 metadata）。本机 `strings libvpipe` 对 `semantic_bridge` / `actionlogic` / `BUNNY` **全 0 命中**，源码树 `grep semantic_bridge` = 0 ⇒ **没有任何 hook 点，`runtime-lora` 任何路径都绑不上**。`teacher_val_cos 0.350` vs `val_rep_cos 0.996` ⇒ 自报「行为接近本体、但与老师差很远」，价值不明（**待复现，社区单源**）。

## MLX w8a8 全家桶：第三个「Apple 运行时」分支（2026-11-29 第 41 轮，K310/K311）

`Joyboyreturns/MiniMax-H3-Image-MLX-w8a8`（167 文件，`lastModified 2026-11-28T16:23Z`，0 dl / 0 like，**首日**）——与 `SarthakRawool/…-MLX-8bit-LowMem`（K303）**不是同一份**：那份是 MLX affine（`U32` + `scales`/`biases`），这份是 **MLX ConvRot W8A8（`I8` + `F32 [N]` 逐行）**。

| 组件 | 体积 | 结构 |
|---|---|---|
| `dit/blocks/00..49` | 每片 **385,618,778 B** × 50 ≈ **19.28 GB** | 每块 **12 张量**：4 × `I8 weight`（`to_qkv [21504,5376]` / `to_out [5376,7168]` / `ff.0.proj [28672,5376]` / `ff.2 [5376,14336]`）+ 4 × `F32 [N] weight_scale` + 4 × `BF16` norm（`norm1/norm2/norm_q/norm_k [128]`） |
| `dit/core.safetensors` | 190,712,784 B / **23 张量全 BF16/F32** | 含 **`pdd_proj_out.0..5` 各 `[96,5376]`**（= 官方 `pdd_fused_heads` 的展开式，逐个 step 一个 Linear）、`proj_in [5376,96]` **F32**、`time_embedder.linear_1 [5376,256]` / `linear_2 [2688,5376]` |
| `dit/refiner.safetensors` | 1,541,464,152 B | token refiner（2 层） |
| `dit/modulation/` | 52 文件 | **预烘 AdaLN 表**（见 quantization.md §7.2） |
| `te/embed` + `te/layers/00..49` + `te/visual` | 1.56 + 24.39 + 1.19 GB | Qwen3-VL 层 0–49，每层 12 张量（4 × `I8` + 4 × `F32 [N]` + 4 × `BF16`），`qkv_proj [10240,5120]` **已融合**、`gate_up_proj [51200,5120]` **已融合** |
| `vae/` | 2,336,973,400 B | F32 全量 |
| **合计** | **≈ 50.5 GB**（不含 modulation） | vs 官方 66.28 GB DiT、MLX bf16 同构；**本机 3.4 GiB 可用** |

README 自报（**待复现，社区单源**）：16 GB M4 Air / 1024² / 6 步 = **99.80 s**（TE 7.39 + DiT 89.36 + VAE 3.05），峰值 **1.58 GB**（SSD 流式，零 swap）。

**本机判死四条（逐条读代码，未下载）**：
1. **`hadamard: sylvester`** —— 本机 `convrot_unrotate` 只有 regular 基（错基 ⇒ relL2 2.06，见 quantization.md §7.1）。
2. **`is_diffusers_layout()` 三条判据全不满足** —— 缺 `transformer_blocks.0.adaln_proj.linear.weight`（此件**根本没有 `adaln_proj`**，AdaLN 是预烘表）、缺 `token_refiner.refiner_blocks.0.attn.to_q.weight`（refiner 单独成文件且命名未知）、有 `context_embedder.weight` 但前两条已挂 ⇒ `native_()` 不触发，`blocks.0.attn.to_qkv.weight` 无人翻译成 `attn.qkv_proj`。
3. **融合投影无反翻译** —— `minimax-h3-diffusers-layout.cc:246-248` 只有 **拆**（`to_q → to_qkv.q`），**没有 `to_qkv → q/k/v` 的逆**；`assembled_parts()` 只在 `to_q/.k/.v` 存在时才拼。
4. **`fused_gate_up` 同理** —— 本机 `mlp.fc1.ug` 是「up|gate 一文件两半」，此件 `gate_up_proj` 是**单张量融合**，没有拆分支。

⇒ **不是「格式不认」，而是「命名契约 + 旋转基 + AdaLN 形态」三处同时不同**。要读需：写 Sylvester 基分支 + 补 `to_qkv→qkv` 拆解 + 补「预烘表」AdaLN 分支。**工作量 ≈ 一个新的适配形态，且本机磁盘 3.4 GiB 连 50 GB 都放不下 ⇒ 不投入。**

## 第四个「整机套装仓」：diffusers modular + AoTI（2026-11-29 第 41 轮，K313）

`addlabsviral/minimax-h3-combined`（62 文件 / 1,144 dl / 0 like / `11-28T13:20Z`）——为 **HF ZeroGPU Spaces** 打包的部署件，README 自报全仓 **≈112 GB**（Hub 150 GB/Space 配额内）。

| 目录 | 内容 | 体积 |
|---|---|---|
| `transformer/` | 50 块，**BF16 且 Turbo LoRA 已折进权重** | index `total_size` **66,280,430,080 B**（7 分片） |
| `transformer_ref/` | 同结构 ref 分区 | 14 分片 |
| `text_encoder/` | Qwen3-VL **8-bit（bitsandbytes LLM.int8）** | **35,527,751,672 B** 单文件 |
| `vae/` + `audio_vae/` | F32 未量化 | 3 分片 |
| `aoti/.../package.pt2` | **AoTI 编译的 transformer_block 包** | **862,601 B**（仅 862 KB，编译成 torch 归档而非权重） |
| `lora/` | Turbo LoRA 原档（已折入，仅供对照） | — |

**两处新增知识**：
- **`base_model_relation: merge`** —— 首个把「权重融合」写进 metadata 的整机仓（前三个 K285/K287/`MistyViolet` 都是「多件并列」）。⇒ 判「要不要再挂 LoRA」先读这个字段：`merge` 表示**再挂一次等于双倍**。
- **`aoti/` 是第五种「非 safetensors 权重容器」**（前四：GGUF / `.pt2` 在此首次出现 / MLX `safetensors+json` / candle `safetensors` 分片 / `adaln_t_table.bin` 裸 f32）。862 KB 说明**它不含权重**，只是编译产物，本机无任何理由解析。
- **`text_encoder` 是 bnb LLM.int8，`SCB`/`weight_format` 拼写本机不认识**（见 quantization.md §7.3）。

## 社区工作流洪水与空壳的量化（2026-11-29 第 41 轮，K314）

- **`AI-KSK/*` 单组织 139 个仓**，其中 H3 相关 **≥20 个**（`minimax-h3-*-NNN` 系列，编号 288–331），全部 `0 dl / 0–3 like`、`lastModified 11-28T13:18–13:27Z`（**9 分钟内批量上传**）。命名规律 = `<主题>-<流水号>`。
- ⇒ **「H3 生态仓数」不能直接当活跃度**：单日 20+ 仓来自一个组织的批量搬运。**判活跃要看「独立作者数」与「有 dl 的仓数」**。
- **`RunningHubAI/rh-*` 空壳率本轮 2/2**（`rh-minimax-h3-image-123-2250-lora`、`rh-minimax-h3-dmd-8step-turbo.safetensors-lora` 均只有 `.gitattributes`）；累计 K288 的 3/3 ⇒ **总 5/5 = 100% 空壳**。⇒ 见 `rh-` 前缀先查 siblings 数，`==1` 即判空。
- **`Rex38rus/MiniMax-H3-GGUF`、`elismasilva/minimax_h3_video_custom_blocks`** 也只有 `.gitattributes`（`dl=0`）⇒ **空壳不止 `rh-` 一家**。
- **`Harsha001/MiniMax-H3-Image-ROCmFPX`** = **gated**（`api/models` 正常列 8 siblings 含 4 个 GGUF + `sdcpp-rocmfpx.patch`，但 `raw/README.md` 与 `resolve` 全 403）。⇒ 与 K251 同型，**且这次是「连 README 都 403」**（K251 那条 README 可读）⇒ **gated 有两档：只挡权重 / 连 README 一起挡**。

## 混合量化「按块切档」的第三种排布（2026-11-29 第 41 轮，K314）

`chdp207/minimax_h3_ref2va_LightX2V4step_Mystic05_NDE05mlp_W4A8_EdgeFP8` 两件同仓、同一 `converted_by` 流程：

| 件 | 体积 | 块分布 |
|---|---|---|
| `…_W4A8_EdgeFP8.safetensors` | **13,214,260,168 B** / 1300 tensors | 块 **2–47 = W4A8**（`I8 [N,K/2]` + `s_rel E4M3 [N,K/16]` + `s_channel F32 [N]` + `codebook F32 [16]`，`comfy_quant {"asym_w4a8_int8","group_size":16,"convrot":true,"convrot_groupsize":256}`）；块 **0,1,48,49 = FP8**（`F8_E4M3` + `weight_scale F32 []`） |
| `…_W8A8.safetensors` | **20,969,407,312 B** / 932 tensors | 块 **2–47 = int8 ConvRot**（`I8` + `weight_scale F32 []` + `comfy_quant {"int8_tensorwise","convrot":true,"256"}`）；块 **0,1,48,49 = FP8** |

- **命名 `EdgeFP8` 的含义** = **首尾 4 块（0/1/48/49）保 FP8、中间 46 块压到 W4A8**（metadata `quant_recipe` 原话：「blocks 2-47; TensorCoreFP8E4M3Layout blocks 0,1,48,49」）。「Edge」指**块序的两端**，不是图像边缘。
- **第三处「按块切档」证据**（前两处：Kijai `b25-49` 前 25 块 BF16 / 后 24 块 int8 的**误读**（K282 已推翻）、`Fusion hybrid`）。
- **`nvfp4_reference_vessel`** = metadata 里点名**用于对标但不在本件的 NVFP4 件**（`10Eros_Max_h3_8stepTURBO_beta6_pruned_nvfp4`）⇒ **metadata 里可以出现「指向别处的参考件」**，读 metadata 不能假设所有字段都描述自身。
- 两件都是 **pruned 形态**（`adaln_t_table [1025,8]`），`lora_merge` 字段记录了融合公式与两个 LoRA（`4step_v1.0_768p_comfyui_bf16 ×1` 208 模块 + `MysticXXX V5 ref2va ×0.75` 82 模块，`lora_exclude_regex = adaln_proj`）。
- **本机可读性（逐字段核对，两件都过）**：
  - **W8A8 件**：块 2–47 `I8 [21504, 5376]`（**整字节，K = 5376 不翻倍**）+ `weight_scale F32 [21504, 1]`（2-D 列向量，本机 `fp8-layout.cc:436-440` 的 `col` 判定接受 `shape[1]==1`）+ `comfy_quant{"int8_tensorwise",convrot,256}` ⇒ **与本机常规 int8 ConvRot 完全同形，结构上可读**。
  - **W4A8 件**：块 2–47 `I8 [21504, **2688**]`（**半字节，K = 2688×2 = 5376**）+ `weight_s_rel E4M3 [21504, 336]` + `s_channel F32 [21504]` + `codebook F32 [16]`，`resolve_w4a8_` 要求 `s_rel == [N, K/16]`，`5376/16 = 336` ✓、`codebook == 16 F32` ✓ ⇒ **也过全部门**。
  - ⚠️ **唯一分辨点就是 `shape[1]` 是否等于 `K`**：两件的 `comfy_quant` 都是 72/89 B 的小 JSON，**`format` 字段是唯一分清 `int8_tensorwise`（整字节）与 `asym_w4a8_int8`（半字节）的东西**；同为 `I8`、同为 `convrot 256`、同样 4 个块是 FP8。**只看 dtype + 体积判断会错**。
  - ⚠️ 但**两件都要求 `comfy_quant` 记录在**；若某转换器像 K303 那样把它剥掉，两件会同时落入「I8 有 scale 无记录 ⇒ 明确拒载」，而不是静默错值。
  - ⇒ 这两件是**目前唯一「结构上本机直接可读」的 pruned + 混合量化 + LoRA 已融合**件，但体积 13.2 / 21.0 GB，**本机 3.4 GiB 可用 ⇒ 登记不下载**（P67）。

---

## 第 43 轮增量（2026-11-29 06:30）—— 上游第 7 日静默 + 4 个新仓 + 1 个 gated

> 来源：`hf-mirror.com/api/models?search=MiniMax-H3&sort=lastModified|createdAt`（2026-11-29 06:33-06:38）+ 各仓 `resolve/main` Range 读头。
> 检索窗口内新增 **12 仓**（全部 2026-11-28 创建/更新）。**只记与既有条目去重后的增量。**

### 上游与官方（零增量）

| 对象 | 状态 | 与上次对比 |
|---|---|---|
| `tgo-app-dev/vpipe` | HEAD 仍 `41a694a2`（11-26T22:40:05Z，≈**137 h**） | **第 7 日**；`pushed_at` 与 `updated_at` **双双连续两日未动**（首次） |
| 同上 star / fork / issue / PR | 277 / 28 / 14 / **0** | 与第 42 轮逐位相同 |
| release | `v0.1.110`（2026-11-01） | **落后 28 天** |
| `MiniMaxAI/MiniMax-H3` | 5,974,796 dl / 7,463 like / 280 文件 / `lastModified 11-24T04:56Z` | 逐位不变 |
| MS `lightx2v/Minimax-h3-Turbo` | 仍 **31 项** | **第 4 日**；`4step_v1.0_768p_bf16` 仍 1,383,677,808 B / `8step_v1.2` 仍 1,543,291,302 B |

### 新仓（按价值排序）

| 仓 / 文件 | 体积 | 形态 | 本机 |
|---|---|---|---|
| **`Jx2567/minimax-h3`**（8 文件，`created 11-10`、`mod 11-28T16:18Z`）<br>`Ultima_120_Hybrid_pruned_Turbo_int8-convrot_.safetensors` | **20,967,647,456 B**（932 tensors） | pruned int8 ConvRot，**带 `model.diffusion_model.` 前缀** | **AdaLN BF16/F16 不配对 ⇒ 拒载**（详见 `quantization.md`） |
| 同上仓 `Ultima_Hybrid pruned Turbo int8-convrot_.safetensors` | **20,967,647,456 B**（同体积） | 同上 | 抽段 md5 与 `_120` 版**不同**（`c1c21c84…` vs `9c1f533f…`）⇒ **同名不同件**，需全量比对 |
| 同上仓 `dasiwa_…_pruned_graviton_int8_row-wise_convrot_runtime_mixed.safetensors` | **20,967,668,928 B** | `runtime_mixed`（三源声明）+ **graviton overlay `baked`** | 三源只读一 ⇒ **待复现** |
| 同上仓 `minimax_h3_video_vae_int8_convrot.safetensors` | **2,811,105,184 B**（850 tensors） | VAE int8 ConvRot，**`convrot_groupsize 256`** | 本机 `to_bf16_()` 非三型返空 ⇒ 响亮失败 |
| 同上仓 `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | **15,687,142,551 B** | TE NVFP4 AWQ | 本机 TE 侧无 NVFP4 |
| **`haipv0203/minimax-h3-studio`**（34 文件，`mod 11-28T13:03Z`）<br>`diffusion_models/minimax_h3_{fl2va,ref2va}_pruned_int8_convrot.safetensors` | 各 **20,970,284,192 B** | pruned int8 ConvRot，**AdaLN F16/F16** | **结构上完全可读**（P44 对照件，登记不下载） |
| 同上仓其他 | — | VAE ×3 / 9 个 `minimaxh3_*` embedding / 7 个 LoRA（含 `pika_h3_flex` ×2）/ `minimax_h3_fun_controlnet_union_2.0` | 整机套装（第 7 例） |
| **`wongteE/Qwen3.5-9B-Minimax-H3`**（58 文件，`created 11-28T16:00Z`） | — | Qwen3.5-**9B** 换 TE：`lora` + `projection` 成对，20+ 个 `experimental/v3_p2_step{1250,2750,3000,4200}` | **待复现**；注意 K268 的 TePK 也走"投到 text_dim" |
| **`kamahara/Qwen3-VL-PK-MiniMax-H3`**（8 文件，`created 11-28T11:51Z`） | — | Plato's Key 变体：`minimax_h3_32b_pk_ridge_{qwen3vl_2b,4b,4layer}.safetensors` + `encode_prompt.py` | TE 侧闭式 Ridge，本机无钩子 |
| **`vienduong88/Minimax-H3-DDMix`**（3 文件） | — | 单文件 `.safetensors`，**0 dl / 0 like**，无 tags ⇒ 疑空壳/新发 | 未读头（低优先） |
| **`SOLRICKS/MiniMax-H3-Upscaler`**（20 文件，6,419 dl / 8 like） | — | 视频超分：`MiniMax_H3_Upscaler(_API).json` + **V3 全工作流目录**（T2V/I2V/FLF/R2V Motion Transfer）+ 2 个 mp4 示例 + `SHA256SUMS` | 关注 **V3 工作流**（R2V Motion Transfer 是新类型） |
| **`linkqpsfa/minimax-h3-image-edit-weights`**（`created 11-28T21:11Z`） | — | `diffusion_models/minimax_h3_image_pruned_int8_convrot` + `vae/minimax_h3_image_vae_fp16` | **gated 403**（api 可列、resolve 全拒）⇒ **结构未知，不计入能力矩阵** |
| `Plaguekind/Minimax-H3`（98 like / 0 dl） | — | **纯 workflow 仓**：`PlagueKind-MinimaxH3-V13.json` + `old/` 12 个历史版本 | 已见 2 次，非新形态 |
| `Goghor/TE-PK-Minimax-H3`（`created 11-28T18:35Z`） | — | Plato's Key 第 3 个镜像（前两个 `Alissonerdx` / `kamahara`） | 别名嫌疑，需 md5 判等 |

### 三档 gated 口径（本轮补第 2 档）

| 档 | 表现 | 例 |
|---|---|---|
| 第 1 档 | `api/models` 404 或 siblings 空 | K288 空壳 |
| **第 2 档（本轮）** | **`api/models` 可列文件，`resolve` 返回 403 + 纯文本 `Access to model … is restricted`** | `linkqpsfa` / K316 `Harsha001` |
| 第 3 档 | 连 README 都 403 | K316 记的 ROCmFPX |

**纪律**：第 2 档件必须标注**「结构未知」**，不得计入「本机可读」清单，也不得用于判「新量化形态」。

### sd.cpp（口径修正）

- `#1951`（Ref2VA 参考视频分辨率 + 分块尾接续）/ `#1952`（参考图作为 `<Picture N>` 喂 Qwen TE）**于 2026-11-28T13:46 / 13:49Z closed**，但 11-27→11-28 的 12 条提交**无一涉及** ⇒ 疑 wontfix/stale-close。
- `#2440`（H3 AV continuation **DGL 脚本**，`docs/dgl/minimax_h3/`）**仍 open**，自述 supersedes `#2414`（已 closed）。
- ⚠️ **issue `closed` ≠ 能力已实现**。追更必须指到 commit sha。

---

## 第 44 轮新增（2026-12-01 01:09 · CodecOPSD 条件 token 剪枝家族）

### ★★★ CodecOPSD：第一条「动条件 token 序列、不动采样器/量化」的加速路线

来源：arXiv:2611.31184（2026-11-23 提交，Boyang Wang / Kevin Blackburn-Matzen / Oindrila Saha / Matheus Gadelha / Zezhou Cheng，Adobe Research + University of Virginia）；项目页 `kiteretsu77.github.io/CodecOPSD_website/`；代码 `github.com/Kiteretsu77/CodecOPSD`；权重 `HikariDawn/CodecOPSD-H3-Ref2VA` / `-H3-Image`。

- **机制（与本机全部已测加速路线正交）**：不是换采样器（P18）、不是换 shift/σ 网格（第 3/4/13 轮）、不是量化权重（P39–P44），而是**砍掉喂进 transformer 的冗余参考 token**。经典 H.264 编码的 I/P 帧**运动矢量 + 残差**被映射到 3D VAE token（**每 token = 32×32 px × 8 帧**），每个 token 得 motion score + residual score；两种丢弃模式：①「双低即丢」（几乎无运动无新细节，自适应丢率）；②「按 motion+residual 能量排序丢最低」（固定预算）。
- **剪枝开销**：6 CPU 核 **1.13 s/case**，与 VAE/文本编码并行；对比 DINO-attention 23.8 s / saliency 75 s（GPU）。
- **on-policy 自蒸馏（OPSD）**：单纯 SFT 在剪枝条件上有可见 gap → student 只看保留 token、teacher（冻结 base）看全部（含被丢的「特权信息」），student 逐步生成时在早期去噪步对齐 teacher 的全量预测；LoRA 只加在**条件 token 的 projections**，不加在 noisy latent 或 VLM token。推理时 teacher 移除，student 单独跑。
- **规模/收益（作者自报，非本机复现）**：自家 16 条件模态模型平均砍 **66%** 条件 token、denoise **2×**、KV cache 最多 **−73%**。旗舰 case（项目页）：768p/243f、2 图 +3 视频、Pika H3 Flex 6 步 @B200 → 232,064→24,153 token（−90%）、denoise 1013→121 s（**8.4×**）；第二 case 768p/124f @H200 6.8×。盲测 20 人 384 回答：条件跟随 92% / 画质 88% 判 equal-or-better。VBench 无感知分移动 >1.0。
- **配套件**：`CodecOPSD-H3-Image`（H3-Image 多参考静图，约砍 65% token / ~2×）；Cosmos 3 Nano / Qwen-Image 2.1 / FLUX 3 Klein 版「coming soon」。

### ★★★ 本机判决：LoRA 字节认，但剪枝预处理器零支持

- **权重头（零下载，hf-mirror resolve 拿到全文）**：`config.json` = `{"model":"CodecOPSD-H3-Ref2VA","base_model":"MiniMaxAI/MiniMax-H3","base_model_revision":"42ed227ee7df40d41602854ae760620d6eb651fe","base_transformer":"transformer_ref","lora_file":"codecopsd_minimax_h3_ref2va.safetensors","lora_rank":128,"lora_alpha":128.0,"lora_targets":["attn.to_q","attn.to_k","attn.to_v","attn.to_out.0","ff.net.0.proj","ff.net.2"],"dtype":"float32","version":"1.0"}`；safetensors **2.62 GB**，仓库 3.23 GB（HF tree：2.62 GB 权重 + 13 kB README + config 435 B + LICENSE/NOTICE/.gitattributes）。
- **字节层「认」**：本机源码树 `d72c22f` 的 `stages/model-catalog.cc:2870` 注释明写 lightx2v Turbo 的 diffusers 分解就是「to_q/to_k/to_v + ff.net.0.proj（value-first）、`.lora_A.default.weight`、metadata 单 alpha」，与 CodecOPSD 的 6 个 target **逐项同构**；`MetalMiniMaxH3Transformer::bind_lora_` 的 split→fused 转换逐张量验证过。`transformer_ref` 在 `model-detect.cc` / `model-catalog.cc:2775,3090` / `metal-minimax-h3-transformer.*` 均为已识别分区名。
- **机制层「不认」**：`grep -ri "codecopsd\|token_prun\|condition_lora"` 在本机 `stages/ generative-models/ docs/` **零命中** ⇒ **没有参考 token 剪枝预处理器**；ComfyUI 也无节点，剪枝步骤在 transformer 之前，单纯 `LoraLoaderModelOnly` 复现不了官方数字。⇒ 即便把 LoRA 挂上去，也只是「无剪枝条件下的 rank128 权重扰动」，**不是** CodecOPSD。
- **硬件门槛**：基础权重 + **48–80 GB GPU**（最重灰盒 H200/B200）；本机 24 GB 统一内存 + 无 CUDA ⇒ 官方 benchmark **本机不可复现**。许可：MiniMax H3 Community License Agreement。
- **激进剪枝的代价（作者自标）**：静态图/慢平移灰盒可干净砍 70–90%；快速面部微表情、逐帧变化的小文字要少砍以保 identity token。90% 砍法对具体镜头的行为论文 aggregate 未回答。

### 生态登记（本轮检索到，非本机能力）

- `TaoLiveAIGC/TaoMate-H3`：阿里 TaoLive AIGC 三步流式 T2AV/FL2AV/Ref2AV；TaoMate-R1（11-10）开/续 LoRA 双适配器；本机 `model-catalog.cc:2860` **已 catalog**（`TaoMate 3-step streaming T2AV`，`model_type=minimax-h3-lora`，parent `minimax-h3-fl2va`）⇒ 印证第 39 轮 K299 的「字节认」。
- `Wuli-Art/MiniMax-H3-Turbo`（ModelScope，123.54 GB，11-12 更新）：8 步 Ref2VA + 4/6/8 步 T2VA/FL2VA；6/8 步存完整 Diffusers Transformer，4 步是轻量适配器。
- `Sakura-MiniMax-H3-GGUF`：stable-diffusion.cpp 工具链转换的剪枝 FL2VA 去噪器 Q4_K_M 11.71 GiB → Q8_0 19.94 GiB；sd-cli 验证路径，ComfyUI 需社区 GGUF 加载器 fork；**不含文本编码器**（Qwen3-VL-32B GGUF 另取）。

### 上游状态（第 12 日静默，star 续涨）

- `pushed_at` 仍 `2026-11-26T23:20:21Z`（HEAD `41a694a2`），`updated_at` 跳到 `2026-11-30T16:50:54Z`（纯 star 跳动，275→280，workbench 侧读到 280）。release 仍 v0.1.110（11-01，落后 30 天）。issue #55/#56/#58/#59 全 open 零评论，#57 closed（5 评论）。

### 第 45 轮新增（2026-12-01）：Fizgig LoRA 后处理工具链 + 本机 `lcm→dmd` 判据三方闭环 + comfyui-h3-master-extender

来源：`github.com/shootthesound/Fizgig`（824 star / 91 fork / Apache-2.0 / pushed 2026-11-30 17:14，README `raw.githubusercontent.com/shootthesound/Fizgig/master/README.md`）；`github.com/ganarajpr/comfyui-h3-master-extender`（6 star / GPL-3.0 / pushed 2026-11-30 17:17）；ModelScope `lightx2v/Minimax-h3-Turbo` 文件 API。

- **★★★ Fizgig：LoRA 的「后处理/诊断」工具链（本实验室此前只做「读头判定」，无对应条目）**。四个工具：① **Repair**——「Fix a LoRA block by block without retraining: drag a slider per block, save a new `.safetensors`」；② **Extract**——「shrink any LoRA to a lower rank」，9.0.6 起 Identity mode 让身份块保留 **4× rank**；③ **Profiler**——「a colour-coded per-block report」标 identity / style / detail 各块；④ **Studio**（原 Repair Studio）——逐 block 滑杆 + 并排预览 + donor-LoRA blending + 「🎲 I'm feeling lucky」+ exact baked save。**注意**：README 明确 repair 只说「broken LoRA」，**未指明**缺陷是 shape mismatch / dtype / rank 哪一种 ⇒ 不可把它等同于本实验室的「拒载位/量化盲区」修复；二者互补（它修数值强度，我们判结构合法性）。
- **★★★ Fizgig 9.7.3 H3 Image 默认 LCM ↔ 本机 `lcm→dmd` 判据闭环（本轮最高价值）**：官方更新原文「MiniMax H3 Image renders with **LCM by default**, in training previews and Studio: **much cleaner skin, hands and faces than Euler** on text-to-image」。本机 `stages/diffusion-sampler-select-stage.cc:30` 明写 `if (m == "dmd_student" || m == "turbo" || m == "lcm") { return "dmd"; }`，`:43` 注「ComfyUI's lcm is the same step, and `lcm` selects it」。⇒ 第 4 轮 P18（本机 H3 video `dmd` HF jitter **−12.82%**）+ HF `Comfy-Org/MiniMax-H3-Image/discussions/5`（社区「lcm 消除麻点、euler 累积」）+ 本轮 Fizgig（第三方产品默认 LCM）构成**三方独立印证**。⚠️ 仍是「换采样器 = 换轨迹」（首帧 SSIM 0.44），不是同场景锐化；且 Fizgig 是 CUDA/ComfyUI 侧，本机入口在 `diffusion-sampler-select` iport 3。H3-Image 权重 ≈135 GB 本机装不下 ⇒ Image 侧无法直接复现，video 侧入口可复用 P18 流水线。
- **★★ Fizgig 9.7.5「pruned bf16/fp8 → int8 加载时转换」**：原文「A pruned bf16 or fp8 H3 or H3 Image file converts to int8 as it loads, so Auto trains it at int8 instead of stopping at load」。这是**训练工具链的动态转换**，绕开本机 vpipe 运行时的「拒载位」（第 34/42/43 轮的 `.scales` / `config.json` / dtype 不配对），**不等于**本机也能加载；登记为「跨生态对照」。9.8.3 Frankenstein mode 把 H3 video 块混进 H3 Image 并另存 base —— 跨模态块混合，本机无对应 stage。
- **★★ comfyui-h3-master-extender**（6 star，GPL-3.0，默认分支 `all-features`）：「Multi-clip MiniMax H3 video generation … with **two-pass PDD acceleration**, latent upscaling, motion and audio continuity, clip validation」。本机 PDD 已有 8 处命中（K94 采样规约 euler/CFG 1.0、K221 PDD head bank 的 `reshape_weight` 静默落空），但 **「two-pass」零命中** ⇒ 登记为 PDD 的「两段式」新布局，非新机制。
- **★ ModelScope PR #63「Add MiniMax H3 base model metadata」**（2026-11-24 22:36 UTC，仓库最新提交，`e0d4a203`）：全报告零命中；v1.3 / FL2V 8步 v1.2 / Ref2VA 系列此前已登记（24 个 safetensors，1.38 GB bf16 / 1.96 GB comfyui 每档），本条增量只是「base model metadata」入库，不新增权重。
- **★ 上游第 13 日静默**：`pushed_at` 仍 `2026-11-26T23:20:21Z`，star 280（与第 44 轮同），open_issues 14，#55/#56/#58/#59 全 open 零评论、#57 closed（5 评论）——逐字段与第 44 轮一致，**无状态变化**。

### 第 46 轮新增（2026-12-01 01:27）：社媒「AddGuide」被本机判定为原生早有 + GUIDE 实测表 + Motion Lab + b25-49 社区解释

来源：微信公众号 AIKSK（`mp.weixin.qq.com/s?__biz=Mzg4MzkwMzY5NQ==&mid=2247484025`）；dev.to 英文图读（`dev.to/ai-ksk/…read-from-the-graphs-2l3m`）；HF 镜像 `AI-KSK/minimax-h3-keyframe-timeline-two-graphs-300`（7 文件 / 0 dl / 0 like / lastModified 11-29）；GitCode 博客 ×2（b25-49）；本机 `docs/MINIMAX-H3.md` + `stages/generate-video-stage.cc`。

- **★★★ 方向反转判决：社媒热炒的「关键帧剧情控制 / AddGuide」是 vpipe 原生早有的能力**。本机 `docs/MINIMAX-H3.md:1860-1879` 完整描述 FL2VA GUIDE：`generate-video` **iport 12 `guide_latent`**（`stages/generate-video-stage.cc:701`，视频 latent `[z,n,H/16,W/16]` whitened，按 beat sideband 的 `frame` 钉在时间轴，每 latent 帧占自身 rotary time，注释「The keyframe anchor generalized」，「Ignored beside references / a refine and TaoMate-H3」）+ **iport 13 `guide_audio_latent`**（`:716`，音频 latent `[2,32,m]`，5/3 latent/frame，可无视频 guide 单独给）。布局 `[text | anchors | guide video | guide audio | target audio | target video]`。文档原文 **「ComfyUI's `MiniMaxH3AddGuide` places its guides the same way」** ⇒ 方向是 ComfyUI 跟随 vpipe，不是 vpipe 缺能力。AI-KSK 双图仓只是重新包装。⇒ **去重纪律：看到社媒「新能力」先 grep 本机 `docs/` + `stages/`（含英文原词），不能只查报告。**
- **★★★ 本机文档里一份从未入报告的 M4 Pro GUIDE 三臂实测（`docs/MINIMAX-H3.md:1881-1900`）**：int8 FL2VA + 6 步 Turbo @640×352，39f→39f（22f redo + 17 新），同 prompt 同 seed。保留 latent：rel-L2 **0.088** / 重做帧 PSNR **30.1 dB** / 接缝 **23.2 dB** / 音轨 PCM 相关 **0.857**；尾重编码：0.246/30.6/23.3/0.658；无 guide：0.898/11.4/11.0/0.206。普通帧步 20–21 dB ⇒ 接缝位移小于一帧自身运动；画面两臂等价（`encode(decode(z))` 相关 0.97），**音轨是保留 latent 的独有收益**（audio VAE round trip <0.5）。⚠️ M4 Pro 数字非本机 M5 Pro 复现；画质仍双口径。
- **★★ GUIDE 时间对齐两个约束**：tail 起点 `s` 对应 audio latent `5s/3`，**只有 `s` 是 3 的倍数才整 latent 精确**；17n+5 帧片 tail 从 `17(n−1)` 起 ⇒ **73/124/175 帧精确对齐，39 帧差 1/3 latent（8 ms）**。`load-audio` packet-accurate，ALAC 4096-sample packet 实测早 68 ms ⇒ 保留 audio latent 可避开。⇒ 实验室常用 22/39/90/124/150 中 124 对齐、39 不对齐。
- **★★ Motion Lab＝V2V 时间轴重绘（修高速动作，非高清/锐化），与 PDD 互斥**：找高速动作→hold map 撑开时间轴→重新编码回 latent 做 V2V 再预演→恢复原时间轴；Q 越高范围越紧成本越低、`d_max` 最高 hold、`bridge` 连短低谷、默认 **0.7** 重绘幅度。不接 PDD（PDD 固定 8 步 Sigma 轨迹 vs Motion Lab 另一套阶段调度）。高清靠 3D Latent 尾段精修 0=**0.125**/1=**0.25**/2=**0.375**，音频从 PASS1 锁。dev.to 图读两图 87/80 节点、141/128 链、sampler `res_multistep`；模型文件：`minimax_h3_{fl2va,ref2va}_int8_convrot`、`qwen3vl_32b_minimax_h3_nvfp4_awq`、`video_vae_fp16`、`audio_vae_fp32`、`MiniMax-H3-{FL2VA,Ref2VA}-Acc-8Step_comfyui_pdd-T8`、`minimax_h3_latent_upscaler_3d_fp16`。本机 `motion_lab` grep=0（无节点），但 3D Latent upscaler 本机一等能力（K198/K245）⇒ 三段中只有高清段本机零适配可做。⇒ 加速/修复路线图谱新增「时间轴重绘」第四支（与采样器/量化/token 剪枝正交）。
- **★ b25-49 社区解释与 K282 同构**：`bX-49`＝以 fl2va 为底把 ref2va 第 X–49 块 `adaln_proj` 移植进来（b30-49 偏画质、b20/b15-49 偏参考遵循）；W4A8 **11.68 GiB / 12,540,858,008 B / 1132 tensors**，200 核心线性走 `asym_w4a8_int8` group 16，adaln/norm/token_refiner 保高精度；自述两套已量化成品间张量移植、头与量化元数据逐字节一致、不引入额外量化误差。W6A8 需 sm_80+，sm_75 软件回退慢 2.6×。⇒ 移植 adaln_proj、块数不变，与 K282「50 块全在、块范围拼接非量化」一致。1132 tensors 与 QuantFunc int4 2608 tensors 不同族。
- **★ 上游第 14 日静默**：star 280 / fork 28 / open 14 / pushed 11-26T23:20:21Z / updated 11-30T16:50:54Z / HEAD `41a694a2` / release v0.1.110（落后 30 天）；issue #55/#56/#58/#59 open 零评论、#57 closed（5 评论）——与第 45 轮逐字段一致。

## 第 47 轮新增（2026-12-01 01:34 · VDN-H3/FreeVideo 家族 + 本机一等公民判决）

来源：FreeVideo 仓库 API（`api.github.com/repos/FlashML-org/FreeVideo`，5506★/771 fork/990 issues）+ README + `docs/Mac.md` + `docs/execution-planning.md`（raw.githubusercontent.com）；VDN-H3 权重仓（`hf-mirror.com/api/models/OpenVDN/vdn-minimax-h3`，2118 dl/366 like/82.8GB）；本机 `vpipe-lab/repo/vpipe` 源码树（`model-catalog.cc` + `generative-models/minimax-h3/vdn-*` + `tests/unit-tests/vdn-*`）。

- **★★★ VDN-H3 不是 LoRA，本机 vpipe 早已一等公民支持**：`FlashML-org/FreeVideo`（pushed 11-30T07:59Z，v0.6.19，迭代以天计）基于 OpenVDN **8-step VDN-H3 + Video DeltaNet hybrid attention**（arXiv:2609.20744）。本机 `model-catalog.cc:2665-2693` 两条目录：`OpenVDN/vdn-minimax-h3-stage-b`（50-step）/ `-stage-dmd`（8-step 蒸馏，default + **turbo** 双 adapter；turbo 是本 catalog 唯一碰 AdaLN 投影的适配器，rank16 其余64），`model_type=minimax-h3-vdn`、`parent_model_type=minimax-h3-fl2va`，经 `linear_branch` 键接线（**非 LoRA 槽**），pinned `50744d80`（09-19）。源码定义：VDN 加一条**双向 delta-rule recurrence over frames** + softmax 收窄到整帧窗口，二者**划分 key**；「有 DiT 无分支」或「有分支无窗口」都是 **wrong 而非 unadapted**；分支自带 4.28 GB checkpoint。⇒ 第 2 次「社媒新词=本机早有」判决（K350 后），证据从文档级升级到源码级。
- **★★★ 本机 VDN「拒载无默认值」设计 + 4 个静默坑**：`vdn-config.h` 三个枚举 `delta_rule`（只认 `vdn_solve`；`sana_scaled` 是一阶截断，L2-norm key 下 trace(A)=Σbeta 精确、生产几何下是不同算子）/`bridge`（`none` 跳过窗口衰减致输出门重学不到跨帧增益）/`anchor_frames`（`both` 才让线性分支丢帧0/F-1）——错读都会跑到完成并产出看似正常视频，故 **EVERY FIELD IS REFUSED RATHER THAN DEFAULTED**。`vdn-linear-features.h`：只 conv K/V 不 conv Q、时间半零填充非因果相关 `out[t]=Σw[dt]x[t+dt-2]`、**V 不做 L2-norm**（只 q/k）、时空两半可交换（rank-1 核 30 参数非 125）。本机 **12 个 vdn 源码 + 7 单测**（config/delta-solve/geometry/linear-branch/linear-features/span-attention/window-softmax）。⇒ **正面解释 K226 悬案**：预烘 AdaLN 三布局本机一种都不认，是因本机走更严格的 VDN 原生路径、不认布局猜测，非缺 AdaLN 支持。
- **★★★ FreeVideo Adaptive Execution Planner = 加速路线第 5 支「运行时资源放置」**（与采样器/σ网格/量化/token剪枝/时间轴重绘正交）：每请求实测重算 50 block 在 VRAM/pinned host(≤22GB)/disk 驻留 + 传输/精度/后端/VAE 放置。驻留块=min(⌊(VRAM预算−activation)/432.5MB⌋,44)；attention 后端 SageAttention2→PyTorch flash→cuDNN→FA2→FA4 顺序探测；GEMM Ada/Blackwell/全 Ampere 走 int8(ConvRot+逐行 scale)、其余 FP8；`resource-history.sqlite3` 预测快≥2% 才替换；OOM 新进程重试≤2 次且缩小 head group/chunk/激活 staging（改变浮点归约顺序）；`./freevideo plan --vram-gib 8 --ram-gib 16` 零加载打印。本机 vpipe 用固定 `autotune:false` + symlink farm + 手动分辨率核算，**无对应资源规划层**。
- **★★★ M5 24GB 官方实测锚点**：`docs/Mac.md`：M5 24GB（约14GB可用）Light 档 1344×768/10s≈42min、960×544/10s≈22min、512×512/1.6s≈3min；Metal + MLX fused kernels + ConvRot int8 + **M5 Metal 4 tensor units int8**；未驻留层磁盘预读；仅文本/首帧/two-pass。⚠️ 同芯片但引擎/精度/分辨率/时长口径全不同，与本机 768p/124f=29m34s 只能定性对照、不当同场景画质比。
- **★★ agent/MCP「视频自带工作流」镜像**：v0.4.0 `freevideo_*` MCP tools + agent skill（Claude Code/Codex 自主产视频）+ >1min 视频 + 时间轴编辑；v0.2.3 拖视频到 ComfyUI 画布恢复 prompt/seed/设置；v0.3.2 半分辨率预览；v0.2.0 四档质量。与本机 P39 无头 CLI / TAE 预览(oport 2) / `output_url` 元数据纪律对照。
- **★ 上游第 15 日静默**：star 280 / fork 28 / open 14 / pushed 11-26T23:20:21Z / updated 11-30T16:50:54Z / HEAD `41a694a2` / release v0.1.110；上游 7 仓全静默，valtz HEAD `aacdd63b`（11-26）。
- **去重纪律升级（本轮最贵）**：同一个「FreeVideo/OpenVDN」此前只从权重格式角度记过（K226），差点整轮跳过。⇒ 去重要按**角度/层面**而非关键词是否出现；且「本机早有」必须 grep 到 `generative-models/`（本轮 101 文件命中，核心全在 `generative-models/minimax-h3/vdn-*`，`stages/` 里只有 catalog 注释）。
- **★ 社媒数据过时**：文章说 4200★/v0.6.7，实际 API 5506★/v0.6.19——一周涨 1300★、跳 12 小版本。⇒ star/版本/日期一律以 API 实时值为准，社媒稿只当线索。

## 第 48 轮新增（2026-12-01 02:30 · 第 9 个量化家族 Tela INT4「双前缀自包含」+ RelayVSR 2× 本机一等细节 + 生成式多阶超分与 refine 通路对照 + 可变时钟 hold map 缺口 + sd.cpp AV continuation 第三种解法）

来源：`hf-mirror.com/api/models/sfumato-ai/MiniMax-H3-INT4`（11-29T19:47Z / 280 dl / 0 like）+ **Range 读头实测 header 146,368 B**；`hf-mirror.com/api/models/lightx2v/RelayVSR_X2`（11-20 / 0 dl / 37 like）+ 模型卡；本机 `repo/vpipe/docs/RELAYVSR.md`（505 行）+ `stages/model-catalog.cc:2312-2360` + `stages/audio-video/relayvsr-upscale-stage.cc`；`AI-KSK/minimax-h3-video-upscale-six-routes-294`、`AI-KSK/minimax-h3-two-stage-three-graphs-296` 模型卡；`MATLOWAI/MiniMax-H3-Variable-Clock` 模型卡；sd.cpp PR #2440 / issue #2439；LightX2V 提交搜索。

### 第 9 个量化家族：Tela（Sfumato）W4A4 —— 第一个「双前缀自包含」单文件

- **体积与来源**：`dit/minimax-h3-ref2va-v1.3-int4.safetensors` = **11,773,628,456 B**（10.96 GiB），配 `calibration/h3-act-scales-diverse-v2.safetensors` 3,243,176 B。基座是 `Minimax-h3_Singularity_ref2va_Pruned_v1.3`（**pruned 线路**，`adaln_t_table [1025,8]` 在册）。
- **`__metadata__` 声明**（新增第 9 种「量化声明形态」，第一种把版本化 format 放 `__metadata__` 顶层 snake_case）：`format=tela_w4a4_v1` / `group_size=256` / `hadamard=walsh` / `rank=32` / `smooth_alpha=0.5` / `smooth_stat=rms` / `clip_w=0.9` / `symmetric_7=False` / `self_contained=true`。
- **★★★ 双前缀（本轮最贵结构发现）**：一个文件内两套命名根 —— **`blocks.N.{attn,mlp}.*` 1000 个张量**（200 线性 × 5 键）+ **`model.diffusion_model.*` 332 个张量**（norm/adaln/final_layer/token_refiner/rope）。此前所有 H3 量化件都是**单一前缀**（要么全带 `model.diffusion_model.`、要么全不带）。⇒ **只按 `model.diffusion_model.` 取键的 loader 会只看到 332 个张量，200 个量化主干全部落空**（且不会报错，因为 pruned/非 pruned 判断也在前缀里）。
- **每个量化线性的 5 键**：`q_weight` **U8 [out, in/2]**（2 nibble/字节，`symmetric_7=False` ⇒ 无 zero-point 张量）/ `w_scale` **F16 [out, in/256]**（per-(row, group) 沿输入维，实测 `in/cols` 恒 =256）/ `smooth_scale` **BF16 [in]**（SmoothQuant per-channel）/ `lora_down` **BF16 [32, in]** + `lora_up` **BF16 [out, 32]**。
- **★★★ 静默坑：这里的 `lora_down`/`lora_up` 是量化误差补偿（HSVDQuant r=32 分支），不是 LoRA 槽**。200 个模块全带，metadata `rank=32`。⇒ ①若 loader 只取 `q_weight`+`w_scale` 而丢弃 SVD 分支，解量化结果**静默偏差**（模型卡自报这是「Hessian 加权的低秩残差修正」）；②若把它当用户 LoRA 再乘一次 scale，等价于**双重计数**。判据：量化文件里出现 `lora_*` 且 metadata 有 `rank` + `hadamard`，即为量化组成件。
- **dtype 细节**：`adaln_proj.linear.weight` BF16 而 `linear.bias` **F16** —— 第 43 轮「AdaLN weight/bias dtype 不配对」拒载位的**第二例**（第一例是 55 处 dtype 只差）。`final_layer.video_out.bias` / `audio_out.bias` 是 F32，其余 trunk 是 BF16。
- **本机三处掉在判据层**：① 双前缀；② 三个键名 `q_weight`/`w_scale`/`smooth_scale` 本机一个都不认（本机认 `weight` / `.scales` / `comfy_quant`）；③ `__metadata__.format` 字符串本机无白名单项。⇒ 与 SVDQuant（第 39 轮）、GGUF（第 42 轮）同属「字节结构清楚、判据不认」的第 4 类失败位。

### RelayVSR 原生 2×：本机早已一等公民（读本机 docs 而非社区）

- **本机实现完整度**（`docs/RELAYVSR.md` 505 行，提交 `d72c22f6` / 11-20）：`stages/model-catalog.cc:2339-2352` 有**独立 catalog 记录** `Comfy-Org/RelayVSR-x2`（`diffusion_models/relayvsr_x2_lightx2v_int8_convrot.safetensors` 5.2 GB + `vae/relayvsr_flash_vae_x2_fp32.safetensors` 128 MB）；stage 有 **`scale` 配置键**（`relayvsr-upscale-stage.cc:58`，`_scale = (int)attr_int("scale")`）。
- **相对 4× 的三处结构差异**（同两个网络、形状不变）：① keyframe 模型读 **pixel-unshuffle by 8**（4× 是先 upsample 4× 再 unshuffle 16）；② decoder 帧编码器第三卷积 **stride 2**；③ decoder 残差加到 **2× bicubic** 上采样。根源一条：latent 网格恒为**输出**的 1/16 ⇒ 2× 时是**输入**的 1/8（4× 是 1/4）。帧按 16 的倍数填充（4× 是 8）。
- **★★ 成本随输出而非倍数**：同输出尺寸下 2× 与 4× 的 token 数相同（净开销≈同）⇒ 「2× 从 1080p」与「4× 从 540p」都出 4K，Ultra 上均 ≈0.14 s/帧；同**输入**下 2× 约 4× 的 **1/4**。
- **上游精度（对照 fp32 复述）**：整条流 **0.58–0.83%** vs 发布版 bf16 1.02–1.31%；decoder 0.13–0.14% vs 0.84–1.01%；keyframe 0.98–1.02× bar。⇒ **vpipe 的 2× 比发布版更接近 fp32**（int8 只被文件舍入一次，不再被 tier 二次量化）。
- **内存按输出计**：480×270→1920×1080 需 11.7 GB（ComfyUI int8 权重下 7.8 GB）；16 GB Mac 只能跑 320×180 / 378×252（约 1.6 GB swap）；**4K（从 540p）要 32 GB**；权重不流式，装不下**在加载前拒载**。
- **本机已测口径**：P29 跑 832×480→**1664×960**，0.13 s/帧（16.6 s / 124 帧）。⚠️ 与上游 M4 Pro「480×270→960×540 = 0.129 s/帧」**不能直接比**（输出像素差 3.1×），只能说本机稳态落在文档量级内。**1080p 档（960×540→1920×1080）本机未测** ⇒ 登记 P90。

### 生成式多阶超分（社区 294/296）与本机 refine 通路

- 社区两套模板（均为**未推理、仅导出 JSON**，明确「no render, no timing, no VRAM figure, no quality claim」）：两阶 = PASS1 8 步 shift 6/3 → RTX 像素 ×1.5 → PASS2 4 步 **denoise 0.65** shift 12/3 @实际放大尺寸；三阶再加一次 ×1.5 + PASS3。采样器 `res_multistep` / `er_sde` + `simple`。
- **本机对应能力**：`generate-video` 的 **`init_latent` iport**（`generate-video-stage.cc:684`，`[z,T,H/16,W/16]` whitened，按 latent 自身几何重注噪）+ `minimax-h3-model-config-stage.cc:56` 的 `refine_start_sigma`（(0,1]，默认 **-1 ⇒ 发布版网格：3 步 0.909375/0.857/0.667、2 步 0.7/0.494**）+ `refine_shift`（默认 6）。另有 `latent-upscale`（3D conv，本机一等，K198/K245）。
- **⚠️ 两者不是同一机制（待复现，勿当等价）**：社区用「像素空间 ×1.5 重采样 + 帧级 denoise 0.65」表达「再生成 65%」；本机用「latent 空间重注噪到 σ 起点 + 3 步」。**σ 与 denoise 非线性**，`1−0.65=0.35` 只能当**起点猜值**，须做 σ 网格实测后才能谈映射。
- **★ 模板自带的两个「标题与值不符」**：节点标题写 ×1.5 而保存的 multiplier widget 是 **2.0**；文件 03 的 PASS2 scheduler 标题写「8 steps / denoise 0.30」而 widget 是 **4 步 / 0.65**。⇒ 与第 42 轮「数代码不读注释」同族：**读 widget，不读标题**。

### 可变时钟 hold map：本机缺的「第 6 条时间轴杠杆」

- `MATLOWAI/MiniMax-H3-Variable-Clock`（rank16/alpha16，2000 步，seed 20260923，21 源 84 行，1280×736，124/141 帧，RTX PRO 6000 约 78 GPU-h）把「每 latent 覆盖多少真实时间」**烘进模型**：H3 VAE 固定 (1,4,4,4,4) 每 17 帧（合法 17k+5）；每个 latent 有 **span**，驱动 temporal RoPE，**5/3 RoPE 单位/真实帧** ⇒ 4 帧 latent 若只装 1 真实帧（repeat 4×），span=1.67，读作 **4× 慢动作**。
- **动机（de-rope 的两个病）**：① 生成后丢弃的帧纯属浪费算力；② 高 denoise 下模型按自己节奏重造细节（发丝/火花/叶子/鸟），丢帧后**播放过快显得僵**。
- **★★ 本机判决**：`grep -rl hold_map|motion_clock repo/vpipe/{stages,generative-models,docs}` = **0**。K224 已确认该 LoRA「契约内可读」（kohya 拼写、`ss_*` 元数据含 `motion_clock per_item_physical_fps_v1+motion_time_spans_v1`、`motion_keep_bands 2`、`native_anchor` weight 30），但**没有给采样器设置 span 的通路** ⇒ **字节可读 ≠ 语义可跑**：加载成功、能出片，但模型读到的仍是正常时钟，LoRA 效果不显现。这比 K224 的「可读对照件」更进一步——是「可读但不可生效」。

### sd.cpp 的 AV continuation：第三种尾接续解法

- PR **#2440** `docs: add MiniMax-H3 AV continuation DGL example` 已 **merged 2026-11-29T16:45:55Z**（提交 `a1e13e29`，11-30T00:45 +08）。它是**纯 DGL 脚本** `docs/dgl/minimax_h3/minimax-h3-av-continuation.dgl`，**取代 #2414（CLI flag 版，已 closed）**。
- **机制**：生成 A 段 → `tensor::save` 存 packed AV latent（`.npy`）→ B 段把 A 的**视频尾与音频尾按 stream 分别切片**（t-major `[T,2,32,1]` 上 `prev[-n:]`，短片段用负端点自动 clamp）→ `tensor::replace_slice` 放到 B 头部 → **全宽 denoise mask** 钉住（视频头帧清零；音频零折进 packed tail channels，padding=1）→ 采样传 `base` / `denoise_mask` / `mask_input`。
- **★★ 与另外两种解法的分工**：本机 **GUIDE（iport 12/13 `guide_latent`/`guide_audio_latent`）** 是「侧带锚点」；本机 **`init_latent` + `refine_start_sigma`** 是「整片重注噪」；sd.cpp 是「**mask 钉住 + 逐 stream 切片**」。本机 `grep -ril denoise_mask|mask_input repo/vpipe/` = **0** ⇒ 无此通路。
- **⚠️ 自述未端到端验证**：正文只到 `sd-cli -M dgl --script ... --check` 通过；作者机器（Ryzen AI 9 HX 470 / Radeon 890M RADV）在 **DiT segment 42/54（`minimax_h3.blocks.38`）权重准备**时 OOM，且**上游自带 `minimax-h3-text-to-av.dgl` 同样复现**（issue #2439，11-28T08:59 closed，未见对应修复提交）。⇒ 「PR 合并」只证明脚本与接口，不证明能出片。

### 其他增量

- **LightX2V H3 提交线**：H3 相关最新为 `81ad1560`（11-27 13:08 +08）`minimax_h3_causal：support reference image cropping (#1764)`；此前 `7fc25cdd` #1730（训练 best practices）、`6ef8487c` #1743、`9732be7a` #1737、`af5a7f0f` #1729。**此前多轮记的「最新仍 `83a424a`（11-25）」已过期**。relayvsr 线：`8bbaabde` #1735（x4 显式输出尺寸）、`2e2ae756` #1671、**`8ef28213` #1658 = support relayvsr 2x**（与 K136 的 tensor 差异、本机 RELAYVSR.md 的 2× 章节三方闭环）。仓 `pushed_at 2026-11-30T12:47Z`（非 H3）；3040★ / 220 open issues / release 最新 0.6.1（11-09）。
- **Turbo 仓零增量**：HF `lightx2v/Minimax-h3-Turbo` 26 个 safetensors 逐名不变（4 步 v1.3 仍 1,383,677,808 / 8 步 v1.2 仍 1,543,291,302）；`Minimax-H3-Turbo-Fusion` 仍 40 文件（含 `pruned/` 4 件）。⚠️ 上轮记 Fusion「48 项」是 ModelScope 递归口径，**HF 侧一直是 40**。
- **AI-KSK 11-29 新增 7 仓**（均 0 dl，workflow-only）：`video-upscale-six-routes-294`、`two-stage-three-graphs-296`、`six-times-acceleration-291`、`h25-hybrid-multiref-293`、`voxcpm-digital-human-289`、`ten-official-workflows-288`、`martial-arts-*`（301/305）、`ultra-hd-routes-304`。价值只在 JSON 图结构（节点数/采样器/文件名/参数）。
- **上游第 16 日静默**：star 280 / fork 28 / 38,535 KB / open_issues 14 / `pushed_at 11-26T23:20:21Z` / `updated_at 11-30T16:50:54Z` / HEAD `41a694a2` / release v0.1.110（落后 30 天）/ PR 0；#59 的 `updated_at` 仍 11-16（未动）。valtz HEAD `aacdd63b`（11-26）不变。

## 第 49 轮新增（2026-12-01 04:30 · H3 首个稀疏 MoE FFN 改造 + 「装配范式」成为第 5 个失败位 + QuantFunc Flex 适配器 + TriPRISM 三路合并 + Thor 双机逐位一致）

### H3 稀疏 MoE FFN：E8T1「1 共享 + 8 私有专家」，只换 blocks 15–34

- `Agnes-AI/Agnes-Video-H3-MoE`（`createdAt 2026-11-20T08:39Z`、`lastModified 09:23Z`，**2,920 dl / 8 like**，tags `mixture-of-experts` + `sparse-moe`）是**复合包**而非融合权重：`FL2VA/`（原权重，单独加载即稠密模型）+ `init.json`（FFN 神经元划分 + Router 初值）+ `step-60.safetensors`（Router + **rank-64 / alpha-64 LoRA**）+ `deploy/`（DiffSynth 参考加载器）。
- **结构**：只把 **blocks 15–34（20/50）** 的 FFN 换成 token 级稀疏 MoE。每 token = **1 个常开共享专家（3,072 神经元）+ 8 个私有专家中路由选出的 1 个（各 6,144）**，活跃 **9,216** vs 稠密 **14,336（−35.7%）**。作者自报活跃 **31.472B** 参数 vs 稠密 **33.123B**，并**明确声明「这是运算路径参数计数，不是 benchmark / FLOPs / 内存」**。
- **路由语义（容易猜错）**：`logits = F.normalize(x, dim=-1) @ router.weight.T` → **`argmax` 取 top-1**；**无 softmax 权重、无 capacity factor、无负载均衡损失**；`out = shared(x)` 再逐专家 `index_add_`。
- **权重谱（Range 读头，零下载）**：`Winnougan/MiniMax-H3-MoE-Experts` 的 `h3_moe_minimax_h3_fl2va_pruned_int8.safetensors` = **16,861,190,248 B**，header **123,664 B**，**1100 张量**（I8 360 + U8 360 + F32 380），**只有 `blocks.15`–`blocks.34`，每块 55 张量，非块键 0**。每块 = 8 专家 × 6（`fc1.weight I8 [12288,5376]`、`fc1.weight_scale F32 [12288,1]`、`fc1.comfy_quant U8[72]`、`fc2.weight I8 [5376,6144]`、`fc2.weight_scale F32 [5376,1]`、`fc2.comfy_quant`）+ 共享 6（`shared.fc1 I8 [6144,5376]` / `shared.fc2 I8 [5376,3072]` + 各自 scale/cq）+ **`mlp.router.weight F32 [8,5376]`（不量化）**。20 块 × **843,053,328 B** 逐块等长。
- **`comfy_quant` 原文**（72 B JSON）：`{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}` ⇒ **就是本机已认的 int8 ConvRot 族，不是第 10 个量化族**。

### ★★★ 第 5 个失败位：「装配范式」（局部覆盖件 vs 整体检查点）

- **判据：文件里有没有 `blocks.0`。** 没有 ⇒ **局部覆盖件（overlay）**，需要 Apply 语义；有 ⇒ **整体检查点**，走本机 loader。这一条比「量化族」「前缀」「键名」都**更先决**——它决定「能不能打开」，而不是「打开后对不对」。
- **本机证据（`d72c22f` / 11-20）**：① `stages/model-catalog.cc:2412-2425` 把 H3 DiT 定性为 **"a 33B dense SINGLE-STREAM transformer"**（50 块、SwiGLU ffn 14336）；② `repo/vpipe/generative-models/minimax-h3/` 全目录 `grep -i experts` = **0**，`mlp.experts` 的 5 个命中全在 LLM 侧（`qwen3/metal-qwen-model.cc`、`drama3/metal-drama3-model.cc`、`quantize/arch-detect.cc`、`quantize/model-quantizer.cc`）；③ 块加载 `load_block_` 缺键 → `linear_` 空 → **`return fail("not in the checkpoint")`（`metal-minimax-h3-transformer.cc:1350`）**。
- **★★ 与 Tela（第 48 轮）互补**：Tela 是**整体件 + 双前缀**，按 `model.diffusion_model.` 取子树会**静默只读 25%**；MoE experts 是**覆盖件**，本机根本取不到 `blocks.0` ⇒ **fail-loud**。⇒ **整体件怕取漏，覆盖件怕当整体**。
- **两个语义坑**：① `fc1` 是 `[12288, 5376]` = **2×6144**（fused `gate|up`），`fc2` 是 `[5376, 6144]`；按稠密 `ffn=14336` 校验形状会整体失配。② **`router.weight` 是 F32 孤岛**夹在 960 个 I8 张量里 —— 量化件里的 dtype 断层＝**功能位**（已收：量化补偿低秩 / AdaLN bias / 路由表）。
- **三个能力缺口**：逐 token 分支（本机是 linear 级粒度，无 token 级 gather/scatter FFN）／局部覆盖（无 Apply 语义）／17 GB 专家常驻内存记账（本机按整块 streamed/kept）。
- **⚠️ 静默失效警告**：作者明写「**改 blocks 15–34 的 FFN 的 LoRA（例如蒸馏/Turbo LoRA）不生效**」——那 20 块的稠密 FFN 已不被使用 ⇒ **MoE 与 Turbo 类 LoRA 组合会静默丢掉 20/50 块的加速效果**。同族限制：~17 GB 系统内存、无速度基准。
- **ComfyUI 侧实现**（`Winnougan/ComfyUI-H3-MoE`，Registry `h3-moe`，created 2026-11-30T07:25）：`H3MoEMLP` = `shared(MLP) + ModuleList(8×MLP) + router`；**专家放在模型模块树之外**，只重定向每个 block 的 `mlp.forward`（v2 修复：v1 放树内会被 ComfyUI 卸载代码崩）。`h3_moe_convert.py` 支持从 int8 / w3a8–w6a8 convrot / **convrot_w4a4** / bf16 基座构建，**明确拒绝 fp8 / mxfp8 / nvfp4 / svdquant / awq 基座**，输出恒为 `int8_tensorwise` ConvRot。

### QuantFunc 补发 Pika Flex 双适配器（SVDQuant int4 基座 + Flex 6 步）

- `QuantFunc/Minimax-H3-Quantfunc-4bit`（`lastModified 2026-11-29T18:08Z`，**7,605 dl / 37 like**）在 4 个 int4 主件（`minimax_h3_fl2va_4step_quantfunc_int4_r128` **12,368,339,576 B** / `…ref2va_8steps…r128` 同尺寸 / `…quantfunc_int4_r64_base` **11,950,870,730 B** ×2，逐字节不变）之外新增 **`flex_fl2av_adapter-qf-bf16.safetensors` 1,956,183,544 B** 与 **`flex_ref2av_adapter-qf-bf16.safetensors` 1,956,183,552 B**。
- **判读**：该尺寸落在 **comfyui_bf16 档（1,956,193,000 量级）** 而非 LightX2V 的 4 步 1,383,677,808 / 8 步 1,543,291,302 ⇒ **配的是 Pika Flex 通路（6 步），不是 LightX2V Turbo**。
- ⚠️ **待复现**：件名带 `qf` 前缀，是否沿用 K294 记的 AdaLN 折叠基（`adaln_fold_basis.weight BF16 [8,2688]` + `time_embedder.proj_in [5376,256]`）**未验证** ⇒ **引用 K294 必须带件名**，不能推广到整仓。本机 SVDQuant 仍在**判据层**被拒（K293）⇒ 叠加实验前置未过。

### TriPRISM 三路合并：一次烘入「合并 + rank-8 AdaLN 曲线 + TurboFusion + Realism」

- `OliviaRossi/Minimax-H3-Sulphur3-10Erosmax-SingularityV2-TriPrism-TurboFusion`（created 11-24、`lastModified 2026-11-30T20:10Z`，**0 dl / 229 like**）= `Sulphur-3` × `10Eros-Max 8stepTurbo` × `Singularity V2 (ref2va)` 的 **三路 Tri-PRISM** 合并 + **exact rank-8 AdaLN curve folding（`canonical_t1`）** + **LightX2V Turbo-Fusion 8 步 @1.0** + **MMH3 Realism Slider @1.5**，并附 **`merge_report.json` 61,865 B**。
- **五档**：`bf16` **40,313,009,232 B**（50 块，FP32 rank-8 AdaLN）／`int8_convrot` **21,057,666,992**（`int8_tensorwise` + `convrot_groupsize=256`）／`w6a8_g32` **16,072,695,032**（`w6a8_int8` g32 + `convrot_groupsize=256`，**208 量化层 + INT8 token_refiner**，mean rel L2 err **2.289%**，需 ComfyUI ≥ v0.45.0 / Ampere SM80+）／`w4a8_mixed` **12,628,159,000**（`asym_w4a8_int8` g16 + 16-entry codebook，200 层，**7.315%**）／**`h3tiny17b_int8_convrot` 17,174,627,664**（**42 块**，删 `[6,7,8,9,10,11,13,15]`，176 层 int8_tensorwise ConvRot，**0.914%**）。
- **与本机三处接口**：① `canonical_t1` 的 **rank-8 AdaLN 曲线折叠** 与本机 `Config::curve_grid`（`adaln_curve_grid`；pruned 路径要求 `time_dim==8 && curve_grid>=2`，`metal-minimax-h3-transformer.cc:831`）**同族但折叠基不同**——本机读 `adaln_t_table`，社区是**预折进投影**。② `w6a8`（K214 双拒）与 `w4a8_mixed`（K178 仅部分）本机**均已判拒**。③ **删块集与 K155 的 `fuyi25/MiniMax-H3-Tiny` 逐块相同** ⇒ 首次跨作者复见，可升格为**社区共识值**。
- **核对口径**：`w4a8_mixed` **12,628,159,000 B** ≠ Kijai `…pruned_w4a8_mixed` **11,770,657,048 B**（差 0.86 GB，且前者多「三路合并 + TurboFusion」）⇒ **W4A8 体积必须带文件名**（第 48 轮「11.77 必须带文件名」同族，第 2 例）。

### Thor 双机序列并行：H3 第一次有「逐位一致」证据

- `manateelazycat/MiniMax-H3-Duo-AIPod`（created 11-12、`lastModified 2026-11-30T02:00Z`，**1,974 dl**）把 `GaryLauLGY/MinimaxH3-Dual-Dgx-Spark` 的双机**序列并行**移植到 **两台 Jetson AGX Thor**，经 **4 条 25 Gbps 光口**通信；Thor 无 RDMA，用**经 CUDA 一致性验证的四链路 TCP 适配器**（100 Gbps 是四口理论上限，性能报告按实测区分链路/集体通信/端到端）。
- **性能（832×480 / 56 帧 / 24 fps / 20 步）**：完整生成中位数 **39.14 s**（20 步采样 **33.70 s**）；生产镜像三次热跑 **38.23 / 33.84**；最好三次安装验收 **37.77 / 33.38**；**冷态首请求 222.66 s → 补回 ~7 MB 驱动缓存后 91.62 s**；模型加载就绪 **32.27 s 另计**。
- **★★ 判据价值**：**10 个完整画幅验收视频的原始像素、音频、MP4 的 SHA256 与原生单机参考完全一致**，且**全新双机进程独立复测（39.38 / 33.94）仍一致** ⇒ **H3 序列并行逐位无损**。本机（`tensor_parallel` 拆 DiT 到两台 Mac / `valtz`）**只记过「跨 build 锚点作废」（18.20），从未做过 TP 前后 sha256 比对**。
- ⚠️ 该适配**明确未开放参考图 / 参考音频 / LoRA**，不据此声称这些路径已验收。

### 其他增量（第 49 轮）

- **社区重打包**：`brurpo/DaSiWa-MiniMax-H3-Hybrid`（13,867 dl）新增 `dasiwaHybrid4turboV1` / `8turboV1` 各 **20,967,642,441 B**（全量非 pruned + 蒸馏；本机 24 GB 装不下）；`Myii/MiniMax-H3-Ref2VA-42GB`（0 dl）纯搬运，含 **Qwen3VL NVFP4-AWQ 文本编码器 15,687,142,551 B** + SOL VAE int8 ConvRot 1,988,306,504 B + latent upscaler 364,308,928 B。
- **上游第 17 日静默（逐字段零变化）**：star **280** / fork 28 / 38,535 KB / open 14 / `pushed_at 11-26T23:20:21Z` / `updated_at 11-30T16:50:54Z` / HEAD **`41a694a2`** / release v0.1.110（**落后 30 天**）/ PR **0**；14 条 issue `updated_at` 逐条不变（#59 仍 11-16、0 评论）。
- **双引擎零增量**：LightX2V H3 线仍 `81ad1560`（11-27 #1764）、relayvsr 仍 7 条（`8bbaabde` 11-19 #1735）、仓 3,040★/220 open；sd.cpp 无新 H3 提交（`a1e13e29`）、8,165★/137 open。**权重**：Turbo 26 safetensors 逐名不变（ModelScope `Recursive=false` = 31 项 = 26 sf + 5 元文件）、Fusion 仍 40 文件、QuantFunc 4 个 int4 主件字节不变。
- **★ 检索通路补第 2 种重定向假信号**：`urllib.request.urlopen` 打 `hf-mirror.com/resolve/main/...` 与 `api/models/...` 会返回 **HTTP 308 Permanent Redirect**（`curl` 需 `-L`，`python` 需显式跟随）。与第 48 轮「`lightx2v/MiniMax-H3-Turbo` 大小写 → **307**」并列：**307/308 ≠ 404**。

### 第 50 轮（2026-12-01 06:30）：6-bit 打包件 / 换编码器三合一 / 可变时钟 Stage-2

**1. `Mrbizarro/minimax-h3-small-pack`（Phosphene，11-30，0 dl / 0 like）—— H3 首个 6-bit 打包件**

- 全仓 46 文件 / **33,186,566,167 B（33.19 GB）**：`h3-dit-q6/` 35 分片 **16,694,408,386 B** + `text-encoder-q4/text_encoder.safetensors` **16,033,045,440 B** + `text-adapter/h3_text_adapter_gemma4_ltx25.safetensors` **459,006,620 B** + `qwen_token0_sink.npy` 20,608 B。
- DiT 编码：208 个核心 attention / MLP 线性层 = **MLX affine 6-bit，group 64，带 zero-point（`biases`）**；50 个 AdaLN 投影 = **8-bit**；input/output 投影、norm、bias、time embedder 保持源精度。`MODIFICATIONS.md` 明确「没有重训 / 蒸馏 / 再剪枝」。
- `config.json` 与原生 H3 **逐字段相同**（hidden 5376 / 50 层 / 56×128 / ffn 14336 / `latents_dim 24` / `audio_latents_dim 32` / `adaln_curve_grid 1001`）。`quant_config.json` = `{bits:6, group_size:64, quantize_adaln:true, adaln_bits:8}`；**`config.json` 里没有 `quantization` 键**。
- **本机读不了**（详见 `quantization.md` 同轮条目）：失败位第 6 类「值编码位宽」。
- 附带的文本编码器替换：`h3_text_adapter_gemma4_ltx25` 把 LTX-2.5 的 Gemma-4-12B 映到 H3 的 5120 维（替代 28.2 GB 原生 Qwen3-VL-32B）。

**2. 换编码器「单文件三合一」（第 3 次方言不兼容）**

`h3_text_adapter_gemma4_ltx25.safetensors` = **660 张量（F16 659 + F32 1）/ header 74,896 B**，metadata `method ridge_refit_ltx_gemma_r2` / `has_te_lora "true"` / `lora_rank "32"` / `donor_layers "[0, 47, 37, 25, 13]"`。

- 四张功能张量：`scale F32 [1]` + `R F16 [19200,5120]` + `donor_mean [19200]` + `target_mean [5120]`。
- 余 656 个：`te_lora.layers.N.{self_attn.{q,k,v,o}_proj, mlp.{gate,up,down}_proj}.lora_{A,B}`（donor = Gemma-4-12B，`gate_proj B [15360,32]`、`q_proj B [2048,32]`）。
- `R [19200,5120]` 与 TE-PK **同形同宽** ⇒ 同一 donors→5120 方言，只 `donor_layers` 不同（TE-PK `[0,-2,-12,-24,-36]`）。
- **仍不满本机 connector 六张量契约**（`minimax-h3-text-encoder.cc:683-690`：`input_mean / input_std / proj.weight / output_mean / output_std / sink_embedding`）：本件无两张 `std`，数学是 `(x−donor_mean)·R·scale+target_mean` 的仿射而非标准化。K237 / K299 之后**第 3 次**。
- `qwen_token0_sink.npy` 20,608 B = npy 头 128 B + 5120×f32 ⇒ 与 TE-PK「运行时注入 20 KB Token-0」同尺寸；**`grep sink` 在文件里 = 0**，sink 永远靠运行时注入。

**3. `MATLOWAI/MiniMax-H3-Variable-Clock` Stage-2（11-30，377 dl）：从 K=2 全步到 K=3 两遍 + RYS**

- **`keep_fine_bands = 3`**：Band 0–2 留原生 temporal RoPE 栅格（3.8f / 6.7f / 11.9f），Band 3+（≥21.2f，比 17 帧 VAE 块更慢）走钟。K=2 时被扭曲的 Band 2 是「8 帧竖直相机抖动」来源。
- **两遍 `handoff_sigma = 0.65`**：钟 + RYS + K=3 LoRA 只在 **Pass 1（σ≥0.80）**；**Pass 2（σ≤0.571）** 纯原生 stock + `euler` + `DisableNoise`。零额外步。
- **RYS 阻尼中块环**：Pass 1 内中段块重跑一次（`SRP` 16–32 / 无 20–36），`h = h_save + 0.20*(h_loop − h_save)`，α=0.20；零训练。
- **4 个 r16/α16 K=3 LoRA**（108 片段 / 27 源 / 864×480×124f / `hold=4` / `anchor_weight 30`）：`lateattn` 235 MiB（170/200 模块，最优）/ `flow_step400` 284 MiB（最平滑）/ `flow_step1000` 284 MiB（最锐）/ `repeat_step1000` 284 MiB（最稳）。附 4 个 SHA-256。
- 附 80+ 次 DeRoPE 消融与 **8 条被证伪假说**：注意力度量偏置 / 运动掩码 / 去直流 / 光流拖影 / `scale>1.0` / token 对齐单点 / 4 帧 VAE 奈奎斯特纹 / 渐进窗口锚点。
- **本机缺口（四缺三）**：`hold_map|keep_bands` = 0、`grep -riw rys` = 0、`self_refine|selfrefine` = 0。`refine_start_sigma`（`generate-video-stage.cc:6735-6750`）是**换 σ 起点重跑整片**，**不是块级重入**，也不能表达双栈。

**4. 上游第 18 日静默（2026-12-01 06:3x 逐字段）**

star 280 / fork 28 / 38,535 KB / open 14 / `pushed_at 2026-11-26T23:20:21Z` / `updated_at 2026-11-30T16:50:54Z` / HEAD `41a694a2` / release v0.1.110（11-01，**落后 30 天**）/ open PR 0；14 条 issue `updated_at` 逐条不变（#59 仍 11-16、0 评论）。LightX2V 新 3 条（#1770 / #1769 / #1767）**均非 H3**，H3 线仍 `81ad1560`（11-27 #1764）；sd.cpp 新 3 条（#2473 LTX 音频时间步 / #2472 WebUI 预设 σ / SYCL PCH）**均非 H3**，8,165★ / 138 open。ModelScope Turbo 仍 31 项 / 26 safetensors 逐名零变化；QuantFunc 4 主件字节不变。

---

## 第 53 轮 · 2026-12-02 04:30（sd.cpp H3 VAE 内核化补记 + NVFP4 再增一件 + gated 第三档 + ComfyUI H3 Partner Node）

> 来源：GitHub API（`leejet/stable-diffusion.cpp`、`comfyanonymous/ComfyUI`、`ModelTC/*`、`tgo-app-dev/vpipe`）、HF 镜像 `api/models` + `x-linked-size` 读头、ModelScope `repo/files`。日期 2026-12-02。仅追加，不改写历史。

**1. ★★★ sd.cpp **#2476**「perf: optimize MiniMax H3 video VAE encoding and decoding」——性能实测首记 + 纠正 K395 窗口遗漏**

- 合并 **2026-12-01T15:17:24Z**，**19 文件 +1,206 / −200**。**第 51 轮 K387 已记其文件结构**，但第 52 轮 **K395 复述「12-01 14:32 之后」窗口时只列 #2477/#2478/#2479/#2480，漏掉同日 15:17 的 #2476**，与 K387 自相矛盾。本轮补齐并给出**性能实测数据**。⇒ 「上游某时刻之后无 H3 动作」必须拉全窗口内 merged PR，且与同仓历史条目交叉核对。
- 改动面：新增 CUDA `src/core/cuda/swiglu_f16.cu`(+230) / `vae_frame_norm.cu`(+94) / `vae_pad.cu`(+62)；Vulkan `shaders/rms_rope_head64.comp` / `swiglu_bias.comp` / `vae_frame_norm.comp` / `vae_pad_3d.comp` + `src/core/vulkan/vae.cpp`(+166)；`src/model/vae/minimax_h3_vae.hpp` +114/−129；`src/runtime/tiling.cpp` +44/−31；`registration.cu` / `ggml_extensions.{cpp,h}` / `rope.{cu,cpp}`。
- 作者实测（RTX 4090，864×480/124f，20 GiB 预算）：Encoder normalization fusion CUDA **17.08→13.15 s（−23.0%）**、Vulkan **13.65→10.33 s（−24.3%）**；Decoder FFN fusion CUDA **0.880→0.670 s/chunk（−23.9%）**、Vulkan **0.771→0.666（−13.6%）**。三算子＝**frame-norm / pad / swiglu**，与本机 Metal H3 VAE 同三算子方向一致（K387 曾简记，本轮补全文件级细节）。
- **本机侧**：这些是 CUDA/HIP/Vulkan/MUSA kernel，**本机 Metal 不可直接移植**；但确认「H3 VAE 是活跃优化靶标」，且给出内核化结构，供 P107 对齐。

**2. ★★ canonical sd.cpp 仓＝`leejet/stable-diffusion.cpp`（8,174★，pushed 12-01T19:44Z）；`comfyorg/stable-diffusion.cpp` 已 404**

- 本轮 `api.github.com/repos/comfyorg/stable-diffusion.cpp/commits` 返回 **404 Not Found**；`search/repositories?q=stable-diffusion.cpp` 确认 canonical 为 **`leejet/stable-diffusion.cpp`**。此前轮次混用两个前缀，引用须固定 `leejet/`。

**3. ★★ ComfyUI Partner Node 出现 H3 专属节点（纠正第 52 轮「H3 无关」判断）**

- **#18102 `[Partner Nodes] feat(VEED): add Fabric H3 node`**，merged **2026-12-01T20:07:09Z**，2 文件，checklist 勾选「Need pricing update + Metronome rate cards」。⇒ 第 52 轮称 12-01 后 Partner Nodes「H3 无关」**判错**——其中一条就是 H3（VEED 付费 Partner Node，非核心 H3 支持）。H3 进入 ComfyUI 付费节点目录。

**4. ★★ `DeepBeepMeep/MiniMax-H3`（1,790,925 dl，12-01T19:44:53Z 更新）——「WanGP 全家桶」单仓收全 H3 家族**

- 43 文件，`diffusion-single-file` / `onnx` / `gguf`。含：**FastH3-Omni** 三档（bf16 / **int8_convrot** / **NVFP4-QAD pruned rank8**）、FL2VA / Ref2VA（bf16 / int8_convrot / pruned / pruned_rank8）、Fun-Control-Union-2.0、**`P-H3-Image-Qwen3-VL-4B/`（4B 编码器，配 config.json + tokenizer）**、**`Qwen3-VL-32B-Instruct/`（layer50 bf16 + int8）**、audio/video VAE。
- **NVFP4 再增一件**：`FastH3-Omni-NVFP4-QAD-pruned_rank8_nvfp4.safetensors`，`x-linked-size 13,785,188,410 B`（12.8 GiB）⇒ 与 K234/K235 同族，**本机 dylib 仍无 `nvfp4_dequant`** ⇒ 「字节可读性」待验（P108）、运行性判死。
- **换编码器家族新增 4B 档**：`P-H3-Image-Qwen3-VL-4B` 与 32B layer50 并列，结构未知（子目录件），登记待验证。

**5. ★★ `linkqpsfa/minimax-h3-video-extra-weights`（12-01T12:25:12Z）——「连 README 都 401」的全 gated 仓**

- `api/models` 列出 11+ 文件（`diffusion_models/` 6 件 int8_convrot 合并 DiT + `loras/` 5 件），但 **`resolve` 与 `README.md` 一律 401** `Access to model ... is restricted`。
- 与前两个 linkqpsfa 仓（README 200 可读、权重 403）**不同档** ⇒ gated 分三档：**README 可读/权重 403 → 全 401**。内容指向「NSFW/角色 LoRA + int8 convrot 合并件」的社区合并文化。**结构不可知，不计入能力矩阵。**

**6. ★ 上游第 21 日静默（代码线）+ 文档站 404**

- vpipe：`pushed_at` 仍 `2026-11-26T23:20:21Z` / HEAD `41a694a2` / release v0.1.110（落后 31 天）/ open issue 14 逐条 `updated_at` 不变 / open PR 0；**repo `updated_at` 走到 `2026-12-01T12:07:41Z`（纯 star 变化，非代码）**。
- ModelScope `lightx2v/Minimax-h3-Turbo` 仍 31 项 / 26 safetensors 逐名零变化（LastUpdated 11-24，70,039 dl）；`ModelTC/Minimax-H3-Turbo` 自 08-27 起无提交；`tgo-app-dev.github.io/vpipe` 文档站 **404**（文档只在仓内 `docs/`）。

## 第 54 轮（2026-12-02 06:30）—— AI Pod 发布的工程口径 + upscaler 变体判别判据 + 官方仓前缀修正

**1. ★★★ AI Pod 的 Duo 仓公开 31 档「无损」加速候选矩阵（K403）**

- `manateelazycat/MiniMax-H3-Duo-AIPod`（12-01T08:20Z，**1,989 dl**，较第 51 轮 K374 的 1,974 续涨）单仓发布全套工程（权重 + 镜像 + 控制面 + 性能表），双机 Jetson AGX Thor / 4×25 Gbps 光口（无 RDMA，四链路 TCP）。
- **`docs/PERFORMANCE_COMPARE.csv` 给出 31 档候选**：baseline `initial` **98.42 s**（采样 89.99 s，832×480/56f/24fps/3 步）→ **`ropev2-staged-f2-g2-h7-cap16` 41.40 s（采样 35.62 s，−9.9%）**；中段 `native-sage-rope` 41.40 / `native-sage` 42.04 / `native-control` 43.10 / `vae-tiles` 43.20 / `packet-project` 43.61 / `packet-direct` 43.79 / `fusedmodv2` 43.93 / `fused-clean` 46.59。
- **关键口径**：CSV 中 `pixel_audio_exact` **全部 True**、`warm_samples 3` ⇒ 这 31 档是**「同输出」的加速候选，不是精度换速度**。冻结方案 **39.14 s（采样 33.70 s）**、最好三次 **37.77/33.38**、生产镜像热跑 **38.23/33.84**；**10 个画幅验收视频的像素/音频/MP4 SHA256 与单机参考逐位一致**。
- **冷启口径必须单独记**：首请求 **222.66 s → 补 ~7 MB 纯驱动缓存后 91.62 s**；另有一次 **~522 s 冷态**作者**不归因、不计成绩** ⇒ 与热跑中位数差 **5–14 倍**，引用性能数字前必须先确认口径。
- **明确未开放**：参考图、参考音频、LoRA、作者 S02 工作流——不据此声称这些路径已验收。
- **本机判决**：Jetson Thor 双机 CUDA/NCCL 工程**结构上不可复现**；可借的是**方法**（候选矩阵 + `pixel_audio_exact` 无损判据 + SHA256 逐位校验）→ **本机从未做过 TP 的逐位判据**（P97）。

**2. ★★★ AIPod 的 H3-Image 单仓是「官方不可变布局」的原始自述（K405）**

- `manateelazycat/MiniMax-H3-Image-AIPod`（12-01T15:10Z，0 dl / 1 like）`model/model_index.json`：
  - `_class_name = MiniMaxH3ImagePipeline`（`_diffusers_version 0.37.0`）；
  - **`_minimax_h3 = {"partition": "image", "pdd_fused_heads": "pdd_fused_heads.safetensors", "schema_version": 1, "task_aliases": {}, "tasks": ["t2i","edit"]}`**；
  - `text_encoder = Qwen3VLForConditionalGeneration`（`subfolder text_encoder`，指向 `MiniMaxAI/MiniMax-H3`）、`transformer = MiniMaxH3DiTModel`、`vae = MiniMaxH3ImageVAE`、`scheduler = null`。
- **`pdd_fused_heads.safetensors` = 12,388,808 B**，与本机第 40 轮已读件**同尺寸**（K304 的 6 个 step 专用头）；**`pdd_config.json` 与 K392（sfumato 件内 `__metadata__.config`）完全同一份**六步 sigmas（`[1.0, 0.9675236940383911, 0.8875485062599182, 0.75, 0.5327739119529724, 0.23200887441635132, 0.0]`）⇒ **pdd 网格是官方固定常量，不是件内私有字段**；K392 的错在「**声明位置**」（放在 `__metadata__.config` 这个本该放架构声明的位置），**不在值本身**。
- **用 SGLang Diffusion 的 `--backend sglang`，不走 standalone PyTorch/Diffusers 或自动后端回退**；模型目录**保留官方原始不可变布局**（含独立的 H3 BF16 文本编码器，14 分片）。
- 另附 **6 个 `control/*.tar.gz`**（0.1.0/0.1.1/0.1.2/0.1.4 各 ~17.4 MB）+ `compatibility/` 下按版本与 commit 锁的部署包（0.1.5/0.1.6/0.1.9/0.1.10）。
- **本机判决**：`_class_name` 白名单**收 `MiniMaxH3DiTModel`**（`metal-minimax-h3-transformer.cc:759`）⇒ 该件能进 config 层；但**本机无 `image` partition 的加载路径**（官方 H3-Image transformer 66.28 GB / 531 键，本机路径未覆盖）⇒ **登记待验证，不下载**。

**3. ★★★ sd.cpp #2357（open 未合）：2D-conv latent upscaler 的「判别判据」（K404）**

- `leejet/stable-diffusion.cpp` PR **#2357** `feat: support the MiniMax-H3 2D-conv latent upscaler`：**open、未合**，created 11-14，**updated 11-15 起 17 天无更新**，1 commit / **+904/−95** / 3 文件。**是 H3 家族目前唯一仍 open 的布局类 PR**。
- 新增 `minimax_h3_latent_upscaler_2d_conv_v1` = **3D-conv 的精简姊妹版**：**2D conv 主干 + 两个共享时间块，无 attention / 无 squeeze-excite / 无大核分支 / 无 post-upsample refine / 无 learned pixel-shuffle 阶段**。
- ★ **判别判据（逐字）**：**`resizer.conv_in.weight` 以 4 维 kernel 出现 ⇒ 2D 变体**（网络嵌在 `resizer` 模块下）；**否则 ⇒ 3D 变体**（根层 5D kernel，绑定时折叠）。
- 两代共用 `src/model/upscaler/h3_latent_upscaler.hpp` 与 **`stage A → bilinear resize → stage B`** 驱动；**逐变体只有网络本体 + stage leaf**（3D 是标量 scale / 2D 是 Fourier scale + tier 特征），`create_upscaler_runner()` 把选择藏在 `H3LatentUpscalerRunnerBase` 里，视频 pipeline 不分支。
- **本机缺口**：`metal-minimax-h3-latent-upscaler.cc:209-214` 的自检**硬要求 `conv_in.weight` 5 维 + 3×3×3**（`no("no conv_in.weight [C, 24, 3, 3, 3] -- not the MiniMax-H3 latent upscaler")`）⇒ **2D 件会被本机判为「不是 H3 latent upscaler」，而它就是**。⇒ **登记 P110：把「断言唯一值」改成「判别式」**（4 维走 `resizer.` 前缀的 2D 分支 / 5 维沿用现 3D 分支）。⚠️ 若 #2357 永不合，需自己定义 2D 的 stage A/B 驱动，**先等其是否合入**。

**4. ★★ MiniMax 官方仓 canonical 前缀修正：`MiniMax-AI/`（K406）**

- **`api.github.com/repos/MiniMaxAI/MiniMax-H3`、`/MiniMax-H3-Image`、`/MiniMax-H3-Image-PE` 三者均返回 404**，`api.github.com/orgs/MiniMaxAI/repos` 同样 404 ⇒ **`MiniMaxAI/` 这个 org 不存在**。
- **正确前缀是 `MiniMax-AI/`**：`MiniMax-AI/MiniMax-H3` pushed **10-28T10:13:57Z**（12,391★，末提交为 #83/#37 的 merge）、`MiniMax-AI/MiniMax-H3-Image` pushed **11-11T18:48:54Z**、`MiniMax-AI/awesome-minimax-h3-integration` 末提交 **11-12T15:47:55Z**（608★，PR #31 重组索引）⇒ **官方代码线自 11-11 后 21 日零提交**。
- `MiniMax-AI/MiniMax-H3` 的 `updated_at` 走到 **12-01T21:47:03Z** 而 `pushed_at` 停在 10-28 ⇒ **纯 star 变化**（第三例印证 K301/K402「`updated_at` 只反映 star」）。
- **纪律**：引用官方仓**必须以 `repos/<owner>/<name>` 实读为准**，**不能凭印象拼前缀**（与 K400 的 `leejet/` 同型，**两轮之内第二例**）。

**5. ★★ ComfyUI 的 H3 专属 Partner Node 维持「单条、未成簇」（K407）**

- 第 53 轮 K397 记 #18102 `Fabric H3`（12-01T20:07Z）后，同日 ComfyUI 又合并 **5 条 Partner Node**：#18103 HeyGen 价格徽标（21:46）、#18090 Bria Upscale（19:18）、#18098 Tripo 价格徽标（16:11）、#18096 Viggle Remix（16:00）、#17461 前端版本告警（22:22）；另有 1 条**核心** `background_removal: match BiRefNet's training normalization and resolution`（#16605，06:23，与 H3 无关）。
- ⇒ **12-01 的 6 条里只有 #18102 一条与 H3 有关**，H3 在 ComfyUI 侧**仍是付费节点的单点存在，未形成节点簇**。维持「非核心支持，仅登记存在性」的判决。

**6. ★ 上游第 22 日静默（代码线）（K408）**

- vpipe：star 282 / open 14 / `pushed_at` 仍 `2026-11-26T23:20:21Z` / HEAD **`41a694a2`** / release **v0.1.110**（2026-11-01，**落后 main 31 天**）/ open PR **0**；**14 条 open issue 的 `updated_at` 与第 53 轮逐条完全一致**（#59 `11-16T09:12:21Z` / 0 评论、#56 `10-22T04:40:36Z`、#55 `10-21T03:51:52Z`，#52/#45/#34 各 2 评论）。
- ModelScope `lightx2v/Minimax-h3-Turbo` 仍 **31 项 / 26 safetensors 逐名零变化**（`v1.3_768p` 两件第 24 轮已记，本轮无新增）；ModelTC/LightX2V 仍第 51 轮 K386 那批（#1779/#1777/#1773/#1770/#1769/#1767）；`tgo-app-dev.github.io/vpipe` 文档站 **404**。
- **本轮不新增上游提案**：K403–K408 全是社区件/工程口径/检索口径，无一条是本机发现的上游缺陷。

**本轮坑**

- **「把一个维度当成唯一形态」会让同族新件被判成「不是这个模型」**：2D 与 3D-conv upscaler 的判据只差**一个张量的维数**，本机自检硬写 5 维 ⇒ 同族 2D 件被误拒。⇒ **任何「同族变体」的自检都要写成「判别式」，不写「断言唯一值」**（与 K391 覆盖件、K392 声明层级同源）。
- **「冷启动长等待」必须单独记**：同一次发布里 222.66 / 91.62 / ~522 s 三个冷态数字，作者明确把 522 s 不归因不计 ⇒ **引用性能数字前先确认是热跑中位数还是冷启首请求**。
- **ComfyUI 的 GitHub API 首跳 301**（→ `repositories/589831718/...`）：`curl -s` 不带 `-L` 会把 301 体喂给 `json.load` ⇒ `TypeError: string indices must be integers`。⇒ **本轮踩到并修正**。
- `WebSearch` 连续第 **14** 轮不可用（本轮未调用）；`huggingface.co` 官方域名仍 HTTP 000，全部走 `hf-mirror.com`。

---

## 第 55 轮（2026-12-03 00:30）—— convrot 实物 / AX8860 双目录 / Shiftedx 四仓 / 捆绑件 / 上游第 23 日

> 来源：HF 镜像 `api/models`（按 `lastModified` 降序）+ 5 个件的 Range 读头 + GitHub API（vpipe / sd.cpp / ComfyUI / tela / MLX）。**零下载、零生成**。

### 新增件与形态

| 仓 | 日期 | 形态要点 | 本机 |
|---|---|---|---|
| **`ariaotp/INT4-ConvRot-W4A4-ComfyUI`** | 07-21 | **`convrot_w4a4` 首个真实件**：`_quantization_metadata` 逐层 96/96 声明；`weight` **I8 nibble**（[4096,2048] vs BF16 [4096,4096]）；`weight_scale` F32 按行单标量；`converted_by = "Star Ultimate Model Converter"` | **按名拒**（正确）；危险路径是「只看 dtype 会读两倍字节」 |
| **`AXERA-TECH/MiniMax-H3-AX8860`** | 12-02T11:52，**14,616 dl** | 722 文件；**两个并列模型目录**（t2v/i2v 与 ·**Ref2V** 各自一套 DiT）；`block00` 用**第三种键名** `payload`/`scale`/`scale2`，`scale` U8 每 **8 字节**一块；`adaln_w` BF16[**96768, 8**]（六路×8 列）；`sigma.json` 与 `shapes.json` 与本机逐字同值 | NPU 私有格式，不可装载；登记 **P113** |
| **`AXERA-TECH/MiniMax-H3-Image-AX8860`** | 12-02T11:57，419 文件 | AX8860 已覆盖 **video + image** 两条 | 同上 |
| **`sfumato-ai/MiniMax-H3-INT4`** | 12-02 | 三件（ref2va/fl2va/image）；`tela` 引擎（101★）**format 名 `tela_w4a4_v1` ≠ CLI 档名 `w4a8`** | 三处全掉（K362/K382/K420） |
| **`Shiftedx/minimax-h3-mlx-{bf16,attention16-mlp8,core4}-stream2`** ×4 | **同日同秒 16:31:21/22** | **逐模块位宽组合做成 4 个独立仓**；`gated: auto`；`raw/README.md` **401**（K401 第三档第 2 例）；tags 含 `block-streaming` | **配置不可读** ⇒ 仅登记形态 |
| **`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused`** | 12-02T05:39，1,496 dl | 仓内**自带完整 `diffusers/` 源码 + `__pycache__/*.pyc`（3.11 与 3.14）** + `custom_code` tag ⇒ **权重+代码捆绑件** | 「结构不可装载」**第 5 类** |
| **`javawock7618/comfy-MiniMax-H3-workflows`** | 12-02T10:22，**176 likes / 0 dl** | 17 个 workflow；**两份独立 txt** `llm_system_prompt_for_minimax-h3_{fl2va,ref2va}`；命名法 `MiniMax_ComfyUI-H3-Bridge-javano2611.1` / `MiniMax_R2V-jvX-` / `MiniMax_int8_Bridge-` | 本机 Context-IR 已覆盖（K416） |

### 上游与生态（第 23 日）

- **vpipe**：star **283** / open issue **14** / forks **29** / `pushed_at` **2026-11-26T23:20:21Z** / HEAD **`41a694a2`** / release **v0.1.110**（11-01，**落后 32 天**）/ open PR **0**；14 条 issue `updated_at` **逐条与第 54 轮完全一致**。
- **sd.cpp**：12-02 两条 merged（#2315 Nucleus-Image +742/−0；#2488 DGL var +279/−2）；**#2344 仍 open**（11-13，+63/−3）、**#2357 仍 open**（11-15，+904/−95）。
- **ComfyUI**：12-02 五条 merged，**无一条 H3**；H3 仍只有 #18102（12-01T20:07）。
- **LightX2V**：#1780 `cpu_weight_store`（预加载进程常驻）。
- **ModelScope Turbo**：仍 **31 项 / 31 文件**，`minimax_h3_fl2v_turbo_4step_v0.1` = 1,383,677,888 B（与 K270/K284/K289 一致）。
- **官方仓**：`MiniMax-AI/MiniMax-H3` 12,424★ / pushed 10-28；`MiniMax-H3-Image` 492★ / pushed 11-11；两者 `updated_at` 12-02 = **纯 star**（K301 第 4 例）。

### 坑（第 55 轮）

1. **把 README 的工艺段落当件内 `format`** ⇒ 误记 `convrot_w4a4`（实为 `fused_w6a8_rdna4`）。**`format` 一律实读件头**。
2. **同 dtype 可是 W4 也可是 W8** ⇒ 判据 `shape[1]*2 == in_features`。
3. **Range 读头必须 `curl -L`**（308 到 `cas-bridge.xethub.hf.co`）。
4. **`patch-diff.githubusercontent.com` 503** ⇒ 用 `Accept: application/vnd.github.v3.diff` 走 API。
5. **镜像用具体格式名搜索最快**：`api/models?search=convrot_w4a4` 直接命中 5 个仓 ⇒ **找真实件比找模型名更有效**。

---

## 2026-12-03 02:30 · 第 56 轮（上游破静默 · H3 分片 TP 三处）

### 上游：`493bea89`（12-02T16:42 committer，136 文件 +25,710/−1,350）

**不是「第 23 日静默」——静默 6 天（11-26 → 12-02）。** 该提交主体是 Inkling 2 Mini / MAGI-2 量化包 / generate-image 批处理，**H3 侧只有一条主线：分片 TP**。

| 改动 | 文件 | 本机 |
|---|---|---|
| TP 接受「一字节码」`kE4M3/kE5M2/kI8`（`gc==0 && !i8x`），列按 `f8_rot` 组边切 | `metal-minimax-h3-transformer.cc:1478-1575`、`tp_held_bytes:2284` | 本机 `:1351` 仍 `dense/affine only` |
| 求和改 **CPU `wait_done`**（`commit()` → CPU 等 → 再开读 buffer），`TpEnd` 判据 `!finished\|\|pending()`，`forward()` 入口 `failed()` 前置拒，`VPIPE_H3_TP_LATE_PREFETCH` | 同文件五处 hunk | 本机 `:12629` `encode_wait(done,v)`；`grep wait_done`=0 |
| `partition_of_model_type` 加 `-dit` 两型 + `minimax-h3-vae` 必须为空 | `:371-380` + 单测 | 本机只两型 ⇒ `-dit` 落空分区后偏好 fl2va |
| H3 分区拆 pieces 三条 catalog 记录 | `model-catalog.cc:225-250/2804-2845` | 本机无；**且不可照抄**（remove_all） |
| `model-remove` 按件删 + `record_repo_dir` | 新文件 `stages/model-repo-dir.h` | 本机 `fs::remove_all`（`:193`） |
| `model-quantize` tmp+rename / 先 remove 再 copy / `_vpipe_dense` | `model-quantizer.cc` | 本机 `ios::trunc` + hardlink 并存 |

**故障现象（上游原文，值得记）**：两台 Mac 走**慢链路**时，旧写法把「partial 的 signal」与「读它的 wait」编进同一 command buffer ⇒ GPU 停在一个**只有 peer 推进才会 set** 的事件上 ⇒ **双端 `GPU Timeout`，之后每块 buffer 全 "Ignored"，step 0 就发生**。改后实测 832×480×73 热去噪 **29.8–29.9 s 两态相同、片子逐位相同**。

### 生态侧（12-02 当日，与本机能力的关系）

- **`Deno2026/MiniMax-H3-DenoMix`**（**129,846 dl / 44 like**，全社区 H3 件最高档）：`model.diffusion_model.` 单前缀 + 931 张量 + 50 块 + `adaln_t_table` + 200×`comfy_quant{int8_tensorwise,convrot,g256}` ⇒ **本机结构上可读**（K329 家族），是最合适的「社区最热件本机能否跑」夹具（20 GB，超单轮预算）。
- **`Winnougan/MiniMax-H3-MoE-Experts`**：8 个 15.7 GB 件（118.7 GB），全 `blocks.15-34` / 1100 张量 / 无 `blocks.0` ⇒ 覆盖件（**第 3 次确认**）；新增 `base_file` 可校验字段。
- **`ansteinhuynh/...-TextEncoder-ComfyUI-Quants`**：六档 TE（2,623 dl）；`w6a8` = **3 字节 4 code**、`w4a8` 每字节 2 code；**本机形状与拼写都认，但 TE 入口不走 `fp8::Layout`**。
- **`mcuo/Minimax-H3-Turbo-Fusion-INT8`**：PyTorch pickle `.bin`（34.05 GB）⇒ 第 11 类容器。
- **`sfumato-ai/tela` v0.3.1**（101★，日更）：新增 **DGX Spark（GB10, sm_121）**、INT4 MMA 被模拟时默认 W4A8。
- **ComfyUI**：12-02 五条全非 H3；H3 仍只 `#18102`（单点第 2 次印证）。
- **sd.cpp**：12-02 无新提交；`#2344` open 20 天、`#2357` open 18 天。


## 第 57 轮（2026-12-03 04:30）NVFP4 件落地 + INT4 重推 + MLX 三仓 gated

### 新仓：`sfumato-ai/MiniMax-H3-NVFP4`（12-02T16:40 建 / 19:42 重推）

- **3 × 12.53 GB**：`dit/minimax-h3-fl2va-nvfp4.safetensors` **12,531,886,680 B** / `...-image-...` 12,540,812,472 / `...-ref2va-...` 12,529,134,208。
- `__metadata__` **8 键**：`format=nvfp4` / `self_contained=true` / **`block_size=16`** / `scale_dtype=F8_E4M3` / **`hadamard=none`** / `calibration=smoothquant_awq_4over6` / `weight_scale_search=awq_4over6` / `act_scales=h3-act-scales.safetensors`。
- 头 **144,080 B / 1132 张量**（BF16 420 / F32 210 / U8 200 / F8_E4M3 200 / F16 102）。
- 前缀 **`model.diffusion_model.` 全仓单一**（1132/1132）；50 块（0–49）；`adaln_t_table F32[1025,8]` ⇒ **ComfyUI pruned 形态**。
- 200 层各 4 键：`weight U8[N,K/2]` + `weight_scale F8_E4M3[N,K/16]` + `weight_scale_2 F32[1]` + **`smooth_scale BF16[K]`**。
- **本机结论**：`resolve_nvfp4_` 的非 comfy 分支 **`want = N*K/16` 逐层精确相等** ⇒ **200 层全进 `Weight{kNVFP4}`**；但 `smooth_scale` 不在 `is_aux_name` ⇒ **静默丢**。源码版能跑（`nvfp4_dequant` 3 处），安装版拒（0 处）。
- README：**Blackwell-only（`sm_120` RTX 5090 / PRO 6000、`sm_121` DGX Spark GB10）**；RTX 30/40 上 tela 日志明确报错并指向 INT4 件。实测 `Ref2VA Swaps NVFP4`：PSNR **18.73 dB** / SSIM 0.6748 / LPIPS-Alex 0.2390 / Peak **16.1 GiB**；`H3-Image 16.82 MP`：PSNR 15.00 dB。速度：crush 场景 DiT **17.1 s**（INT8 19.6 s / W4A8 25.8 s）。

### 重推：`sfumato-ai/MiniMax-H3-INT4`（12-02T19:42）

- 三件**字节数与 K382 逐字相同**（11,776,375,210 / 11,785,306,586 / 11,773,628,456）⇒ **未重导，只改名 + 补 `calibration/`**。
- **新增**：`calibration/h3-act-scales.safetensors` 3,243,080 B（sha256 `fca3cb23…`）/ `calibration/h3-image-act-scales.safetensors` 3,243,264 B（`91d5b2e2…`）。
- `__metadata__` **12 键**（比 NVFP4 多 4 个标定项）：`format=h3_svdquant_w4a4_v1` / `rank=32` / `symmetric_7=False` / `outer_iters=3` / `calibrator=modality_balanced_full_hessian_hsvd_gptq_v1` / `smooth_stat=rms` / `audio_weight=0.15` / `trace_norm=True` / `hadamard=walsh` / `group_size=256` / `clip_w=gptq_opt` / `smooth_alpha=0.5`。
- 张量（头 140,610 B / 1332）：`q_weight U8[5376,3584]`+`w_scale F16[5376,28]`（7168/28=**256**）+`smooth_scale BF16[7168]`+`lora_down[32,7168]`+`lora_up[5376,32]`；**件内无 `<layer>.weight`**。
- README 自述：`1.37 s` 加载、`21.0 GB → 11.8 GB`（−43.9%）、W4A8、24 GB 卡 50/50 驻留；三件都是**无 LoRA 基座**，可运行时挂 Pika Flex / LightX2V Turbo / Civitai Kohya。

### 更正：`Shiftedx` 是 **3 仓**（不是 4 仓），且全部 gated

- `Shiftedx/minimax-h3-mlx-bf16-stream2` / `...-attention16-mlp8-stream2` / `...-core4-stream2`（12-02T16:31）。
- `api/models` 能列 **173 文件 / 22.85 GB**；**`README` / `PROVENANCE.json` / `resolve/main/*` 一律 401**（第三档，与 K401 `linkqpsfa` 同）。
- 形态：`resident/model-block-00..49` 各 ~**218,525,988 B**（共 50 件）+ `stream2/adaln-*.part-*` **105 件**（各 ~1,742,059 B）+ `resident/model-fixed` 494 MB + `resident/h3_silu_temb_grid` 5.5 MB + `resident/model.safetensors.index.json` 61,878 B + `resident/quant_config.json` 422 B + `SHA256SUMS` 17,342 B + `runtime/local-fixes.patch` 16,507 B。
- ⚠️ **`part` 号与块号不同步**：`adaln-000.part-000` 与 `adaln-000.part-001` 同属块 000，`adaln-002.part-002/003` 属块 002 ⇒ **不可按文件名排序推块号**。

### LoRA：`Eth8/MiniMax-H3-ETH8`（12-02T19:52）

- `minimax-h3_ETH8_univ.safetensors`，**624 张量 = 416 `weight` + 208 `alpha`**（都是 BF16）。
- kohya flat 名：`lora_unet_blocks_0_attn_qkv_proj.lora_down.weight` `[128,5376]` / `.lora_up.weight` `[21504,128]` / `.alpha` **0-d**。
- `ss_network_dim=128` / `ss_network_alpha=128` ⇒ **mul = alpha/rank = 1.0**。
- 训练自述：`ss_base_model_version=minimax_h3` / `ss_sd_model_name=MiniMax-H3-FL2V-bf16` / `ss_num_frames=121` / `ss_resolution=768,768` / 768 桶 1350 clips / 4 epoch / 5400 步 / lr 1e-4 / AdamW8bit / 12 h。
- **本机两处都认**：`runtime-lora.cc:445-447` 读 `.alpha` 且 `scalar_f32` 支持 0-d（`metal-minimax-h3-transformer.cc:225`）；flat kohya 名由 `lora-fusion.cc:104` / `runtime-lora.cc:175` 处理。

### 社区侧（12-02T19:00–20:40）

- `ZeroLu/awesome-minimax-h3` **42★**（提示词/用例合集）
- `fblissjr/ComfyUI-h3-explorations` 18★（个人研究仓）
- `supElement/ComfyUI_Element_easy` 15★（含 **MiniMax_H3-LatentUpscaler** 节点）
- `rogerwu188/qingshan-short-drama-production-line` 8★（短剧全流程）
- `hyukudan/strix-halo-engine-lab` 43★（AMD Strix Halo / USB4 双节点，已扩到 NVIDIA RTX）
- `sfumato-ai/tela` **102★**，v0.3.1（12-02T10:13）仍日更
---

## 2026-12-04 生态增量（第 61 轮）

- **valtz `d3d7b76d`**（12-03T03:30Z，111 文件，94★）：H3 四段共享下载 + `generate_at: asked` 配置先行 + Valtz Server（MCP `/mcp` + OpenAI Chat Completions/Responses、Anthropic Messages 推理 provider）。**判活提醒**：主仓 vpipe 静默时 sister repo 才是增量源（`users/{owner}/repos` 必查）。
- **sd.cpp #2509**（12-03 open）：社区诉求「clipproj 小编码器替 32B TE，让 HyperFlow H3 塞进 24 GB」——印证本机 K189/K190 + P46 方向；⚠️ open 诉求非已落地。
- **sd.cpp #2413**（11-25 开、12-03 closed by leejet "Supported"）：FLF2V `--init-img`+`--end-img` 曾首帧锚定被忽略、只跟尾帧 —— 首尾双锚定易错，复核须逐帧/相位相关（呼应 K350）。
- **ComfyUI #17988**（spark-attn，需 comfy-kitchen PR #367）、**#17989**（按 context window 切参考视频，配 open-h3-regenerate IC LoRA 放大）、**#17993**（MiniMax-H3 context window 顺序采样：`sequential_steps` + `carry_frames` **17n+5**，解决相邻窗重叠 ghosted cross-fade）—— 三条均 created 11-25 / updated 12-03，0 去重；#17993 的 `17n+5` 与本机引导长度铁律逐字同。

## 2026-12-05 生态增量（第 62 轮 · 补跑）

- **sfumato-ai/tela 一日三版**：上轮记 102★/v0.3.1（12-02），本轮 GitHub API 实读 **v0.4.2（12-04T03:52Z）→ v0.4.3（13:03Z）→ v0.4.4（14:26Z）**，star **160**（12-04 单日 +43，11-30 起累计），93 commits / 29 PR / 2 contributors。README 门面已挂 `+81% faster than ComfyUI, 6 GB VRAM streaming, native 4–16 MP stills, FL2VA & decoder-free pi-H3 1.5`。**判活口径再收紧**：tela 这类日更仓，star/版本是小时级快照，引用必须带抓取时间；「v0.3.1/102★」仅对 12-02 成立。
- **tela 实测数据（算力之家 12-03 复核）**：RTX 4090 INT8 稠密，10s Ref2VA 229.3s；叠 Spark 稀疏注意力 + TeaCache + TileShare VAE → 171.5s（ComfyUI 稠密 1.45×）；冷启动快 2.44–3.23×；W4A8 11.8GB 权重（Full-Hessian HSVDQuant + Hadamard-GPTQ）加载 1.37s、峰值显存降 22–43%；pi-H3 无解码器绕开 2.4B 视频 VAE，RTX 3090 上为 PyTorch 1.73×。**⚠️ 全为 NVIDIA CUDA 栈，本机 M5 Pro/Metal 不可直接对号；与 vpipe 原生 pi-H3 适配器是两条独立无解码器路线。**
- **MiniMax H3 商业 tiers 分化**（oakgen 12-02 / rokoapi 12-04 快照）：H3 家族出现 Highspeed（$0.04/s）、Lite（$0.025/s）、Max（480P/768P），云 API 侧 768p $0.0836/s、2k $0.1364/s、视频参考翻倍，第 6 张参考图起 +$0.0418/张。**判据**：云端按秒计费 tiers 与本机离线量化权重不是同一成本模型，勿混算。
- **M Plan 全模态统一额度 + H3 视频解禁**（sheratonhq 12-04）：文本/语音/视频合入单一额度池，H3 视频与 director 模式在 M Plan 下可用。属商业政策，非模型能力变更。

## 2026-12-05 生态增量（第 63 轮 · 02:30 槽）

- **ClipProj v3 六件套（`NicoLab28/ClipProj-MiniMax-H3`，197 dl / 0 like，lastModified 2026-08-16T14:55Z）逐件实读**：全部变体都是 **6 张量、F16、键名集合完全相同** —— `W F16[d_in,d_out]` + `mean_in F16[d_in]` + `std_in F16[d_in]` + `mean_out F16[d_out]` + `std_out F16[d_out]` + `sink_out F16[d_out]`，`d_out` 恒 **5120**，`d_in` = 4B **2560** / 8B **4096**。体积：4B v3 = 26,256,176 B、4B v3-mlp = 503,434,368 B（**19.2×**）、8B v3 = 41,990,952 B、8B v3-mlp = 1,016,585,576 B 量级。`__metadata__` 关键字段：`tap=24`、`version=v3`、`n_train_prompts=3331`、`n_train_tokens=6502586`、`target_model=qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`；`cos_prompt_reference`（**跨版本可比**）= 4B v3 **0.9193** / 8B v3 0.9289 / 4B v3-mlp 0.9381 / 8B v3-mlp **0.9449**（`cos_test` / `cos_test_ridge` 是**训练期对各自目标**的数字，**不可跨版本比较**；4B v3-mlp 的 `cos_test_ridge = −0.0005` 为负，该字段已坏）。
- **★ 本机 P46 失败位更正（5 个，顺序按源码判据书写顺序）**：① **dtype** —— `minimax-h3-text-encoder.cc:667` 的 `f32` lambda 是 `ti == nullptr || ti->dtype != "F32" || ti->nbytes != n*4` 三条件 `||`，ClipProj 全系 **F16**（`nbytes = n*2`）⇒ **6 个全空** ⇒ `:698` `_sink.empty()` ⇒ `load` 返回 nullptr。② 键名 —— `mean_in/std_in/mean_out/std_out/sink_out/W` vs 本机 `input_mean/input_std/output_mean/output_std/sink_embedding/proj.weight`（**6 对 6 一一对应，纯机械重命名**）。③ 形状 ④ 尺寸。「多条 tap 求交」是 P-H3-Image 的约束（`taps` 严格递增、≤ `total_layers`），**ClipProj 是单 tap（24），不适用**。
- **★ 报错文案陷阱**：`:670` 的 warn 是「the connector's '{}' is missing or **not {} f32 values**」——「missing」会把人引向键名，实际是 dtype。⇒ 读 warn 要读到 `||` 后面那个条件。
- **★ `-mlp` 变体不是「多几个小张量」**：拓扑 `Linear(d_in→32768) → GELU → Linear(32768→d_out)`（`mlp_depth=1`），`mlp_hidden` **恒 32768**（8B = d_in 的 8×、4B = 12.8×），**不可用 4×/8× 惯例推导**；体积 19.2×；本机 `grep mlp.0/mlp.2` = 0 ⇒ 要新增 2 个 GEMM + GELU 推理段。
- **tela v0.4.5（12-04T17:26Z，PR #43 merged 16:46Z）Video VAE 缝定案**：根因 = `select_decode_choice()` 在 `total_tiles > 1` 时开 TileShare（`k=6`），第 6–35 层把每个 latent patch **硬指派**给单个 Voronoi tile（`voronoi_q=true`、tile 局部 3D RoPE、per-tile register token），unpatchify 无像素域重叠羽化 ⇒ `1088×1920` 的 `X=240/448/656/864`、`Y=240..1696` 出刀切缝。修法：`tileshare=false` 走独立重叠 tile + `blend_tiles_2d`（32–96 px 重叠），**INT8 对 FP16 的 PSNR 45.0 → ≥57.5 dB**（量化误差，**不是重建质量**）、SSIM 0.9985，scratch 仍 ≤600–800 MiB。**本机 `grep -i voronoi` = 0**，`stitch_tile_(:2911)` 读邻居原始字节、角块混三块，**权重是线性 ramp**（`:2949` `wb=(float)r/ext`、`:2970` `wb=(float)x/ext`，一阶不连续）⇒ 本机若有缝，查**权重曲线导数**而非 tile 归属。
- **sd.cpp #2517（12-04 开、当日 closed）**：ComfyUI-GGUF 把 `mlp.linear_fc1.weight [1152,4304]` 存成 `[256,19368]`，靠 `comfy.gguf.orig_shape.*` 复原；leejet 明确拒绝兼容（"limiting sd.cpp support to exports that preserve the original tensor shapes"）。**本机 `grep orig_shape` = 0** ⇒ 无此兼容层、也无此坑。★ 反模式判据：**形状的真相应在张量目录里，不在旁路 metadata**（与 K461 header 键序同类）。
- **上游判活（12-04T18:59Z 实读）**：`pushed_at` 2026-12-03T03:46:49Z（**38.7 h**）、HEAD `fa556eb8`（GGUF 视觉投影 + DeepSeek 草稿头，**非 H3**）、**H3 代码最后变动** `493bea89` 2026-12-02T08:53Z（**57.6 h**）；release v0.1.110 = **33.3 天**；14 条 open issue `updated_at` 与第 62 轮逐字相同（#59 `11-16` 最新）⇒ **issue 第 27 日**；open PR **0**。★ 新增判据：**「HEAD 提交时间」≠「H3 代码最后变动时间」**，两者差 19 h 即为「HEAD 不是 H3 提交」的直接证据。

## 2026-12-05 生态增量（第 64 轮 · 04:30 槽）

- **★★★ sd.cpp #2509 已 `closed / duplicate`（12-04T11:20:02Z）**：第 61 轮记的 `open` 作废；duplicate 指向 **#2410（ClipProj no-mlp，11-25T16:29 merged，4 文件 +166/−7）+ #2424（`-mlp` 变体，11-26T13:12 merged，+96/−21）**。⇒ 「clipproj 支持」在上游已落地两档，**本机是唯一缺口**（键名 + dtype 两件机械活）。
- **★★★ ClipProj 的显存实数（#2410 正文表，DiT = `minimax_h3_image_pruned-UD-Q4_K_XL`）**：32B `Q2_K_M` **11,367.13 MB** / 8B `Q4_K_M`+`mmh3-8b-ClipProj-celeb` **3,117.00 MB** / 4B `Q5_K_M`+`mmh3-4b-ClipProj-celeb` **2,031.12 MB**。#2424 补投影件自身：linear **80.09 MB** / linear+mlp(16,384 隐) **368.17 MB** / mlp only(32,768 隐) **576.21 MB**。⇒ 本机 24 GB 换 4B 编码器**省 ~9.3 GB**（旧口径「15.7→4.5 GB」是无量化全量比较，勿再用）。
- **★★★ `minimax_h3_video_vae_int8_convrot` 是半量化件**：2,811,065,184 B / 850 张量；`decoder` 728 = **I8 144 + U8 `comfy_quant` 144（`{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`）+ F32 440**；**`encoder` 116 = F32 83 + F16 33，I8 计数 0**。`__metadata__.minimax_h3_video_vae`（2,013 B）含 `latents_mean/std`、`vae_clip_length`、`vae_token_drop`、`source_config.z_channels = 24`。⇒ tela PR#46「bundles full F16/F32 encoder」两源独立证实。
- **★★★ 本机 `unsupported_quant()` 剔除的是「自动挑选」而非「能否读」**：`comfy-checkpoint.cc:122-133` 名单 `{int8_convrot, fp8_scaled, fp8_e4m3, fp8_e5m2, nvfp4, int4, gguf}`；`best_component_`(154) / `resolve_component`(234) 跳过，**但显式传文件路径时接受**（注释："an explicit path is a deliberate choice"）。⇒ 若 `vae/` 只有 int8 件，`builtin_vae_family()`（`model-detect.cc:1405-1463`）末尾落到 **`return "krea2"`（Qwen-Image VAE）** ⇒ 整族误判。
- **★★ tela v0.4.5→0.4.7 同日三版、★337**（12-04T17:26 / 19:49 / 20:36）。PR#46 结构：`has_explicit_video_vae` + 缺省 fp16 时**回退 int8_convrot VAE**、`Codecs::check_required()` 移到几何解算之后按需调、`preload_all()` 文件存在性守卫（纯 T2VA + DWD / `tela serve` 不因未用 VAE 缺席而失败）、doctor 认 `has_video_vae_enc`。另有 Windows 盘符冒号解析修复。PR#47（v0.4.7）= Linux cached pread + buddy-gated 2 MiB THP host alloc。
- **★★ 官方提示词 canonical**：HF `MiniMaxAI/MiniMax-H3/docs/` **只有 3 个 md**（`QA-about-License.md` 3,917 / `VIDEO_PROMPT_WRITING_GUIDE_base_en.md` 15,773 / `..._ref_en.md` 23,553）；`skills/h3-prompt-writing/SKILL.md` 在 **GitHub `MiniMax-AI/MiniMax-H3`**（★12,479，last push **2026-10-28 = 37 天**），另有 10 个场景生成器目录。⇒ `valtz/3rd-party/...` 是搬运副本。
- **★★ Comfy-Org model card 量化指引**：「prefer `int8_convrot` if you are able to use pytorch with cu130; `fp8_scaled` only if you cannot」；「nvfp4 text encoder **does not require Blackwell**」。新增目录项：`model_patches/minimax_h3_fun_controlnet_union_pruned_{bf16,int8_convrot}`、`embeddings/minimaxh3_*` 10 件、7 个 workflow 模板。
- **★★ ComfyUI #18100（open，12-01）+ #18133（PR +7/−0，12-03）**：`MiniMaxH3FunControlNetApply` 套 H3-Image 出 **32 px 周期横向 banding**（∝strength、int8 与 bf16 同、与 sampler/cfg/分辨率无关、几乎无姿态引导）；#18133 只加 warning，**不修**。⇒ 判据：ControlNet patch 按 DiT patch 网格训，套到另一解码器会退化成 patch-grid 伪影；**首查「伪影周期 = patch 尺寸」**。本机 `grep -i controlnet` = 0。
- **★★ lightx2v #1778（open，12-01T11:10，32 文件）**：H3 三种编辑模式 remake / head swap / person removal，分支 `ModelTC:gsq/h3-video-editing`。与已合的 #1779（8×L40S H3-Image 提速）是两条不同线。
- **上游判活（12-05T04:50Z 实读）**：`pushed_at` 2026-12-03T03:46:49Z（**49.1 h**）、HEAD `fa556eb8`（12-03T02:55Z = **49.9 h**，GGUF 视觉投影 + DeepSeek 草稿头，**非 H3**）、H3 代码最后变动 `493bea89`（12-02T16:42:47Z = **60.1 h**）；release `v0.1.110`（11-01T11:12Z）= **33.7 天**；14 条 open issue（最新 #59 `11-16`）⇒ issue 第 **27 日**；open PR **0**；vpipe ★287、valtz ★96 `v0.1.0.38`（12-03T03:57Z）、`valtz-media` 0★。
- **ModelScope Turbo 零变化**：31 文件 / 75,804,462,395 B；`4step_v1.1_768p_fp8` = 34,023,114,720 B（头 988 张量：BF16 626 / F8_E4M3 350 / F32 12；50 块；350 `weight_scale`；`lora_A` 0；无 metadata）。

## 2026-12-07 生态增量（第 66 轮 · 02:30 槽）

- **★★★ sd.cpp #2541「H3 自适应 token tiling」已合入（12-06T16:46:46Z，24 文件 +837/−265，`src/model/diffusion/minimax_h3.hpp` +230/−74）**：它**不是分块提速，是失败恢复**。四件：① `enum AllocStatus {Success, Failed, AllocFailed, DeviceAllocFailed}`，`backend_alloc_failure(backend)` = **CPU → `AllocFailed`、其余 → `DeviceAllocFailed`**，重试循环**只认 `DeviceAllocFailed`**（主机分配失败重试无意义）；② 阶梯 `smaller_tile(0)=largest`、否则 `max(smallest, cur/2)`、`smallest` 再降一次 = **0（整图）**，出口 = 成功 或 `next==0`；③ 尺寸 `tile_alignment=256`、`max_tiles = H3_TILE_GRAPH_BUDGET/(H3_TILE_GRAPH_NODES×layers)` = `(3×131072/2)/(80×50)` = **49**、`min_rows = ⌈tokens/(full_tiles×256)⌉×256`、`max_rows = max(4096, min_rows)`、`tokens ≤ min_rows` → 整图；④ 注意力 **K/V 全序列、只切 query**（每 tile 的 K/V 用 `ggml_set_rows` 写进一块**全序列 FP16 池**，`ggml_flash_attn_ext` 读全量 ⇒ **不是滑窗**）+ `tiled_kv_scale = 1/128` **防 FP16 溢出**（`scale` 先 `/kv_scale`、输出再 `×(1/128)`）+ `TokenTileHint{shape_key,budget,rows}` 缓存（同形状同预算下次直接小 tile 起步）。★ **本机对照**：`set_rows`/`tiled_flash`/`AllocStatus` 全 **0**；本机内存策略是**流式块驻留**（`_stream_blocks` + `_resid` + `WiredPool::retry`），是**同形状**重试，**无「换小形状」这一维** ⇒ 登记 **P149**（评估型）。
- **★★ sd.cpp #2537「H3 prelude 段」（12-06T04:39:36Z，1 文件 +5/−1）**：把 input packing / timestep embedding / RoPE 从第一个 transformer block 的 workspace 切出来（`mark_graph_cut(h,"minimax_h3.prelude","hidden_states"/"t_emb"/"rope")`）。理由：**降峰值 workspace** + **给异步权重预取留 VRAM**；CodeRabbit 明写 **"makes no user-visible changes"**。⇒ **峰值与输出是两个独立验收轴**。本机 `grep graph_cut` = **0**。
- **★★★ sd.cpp #2542（open，12-06T11:45）「Metal 上 VAE 慢 6.5×、DiT 快 11×」——方向相反，别记反**：Apple M6 / Wan2.1-VACE-1.3B / 320×576×17f：encode 三趟 **444.55 / 442.58 / 33.50 s**（≈74 s/tile）、DiT 20 步 **267.20 s**（13.27 s/step）、decode **705.60 s**（≈117 s/tile）；GTX 1650 同参数 encode **68.71/68.73/5.09 s**、采样 145 s/step。根因在日志：`conv2d direct auto: MTL0 -> off (no implicit GEMM path)`、`conv3d direct auto: MTL0 -> off (no implicit GEMM path)` ⇒ **ggml 的 Metal 后端没有 direct conv 的 implicit-GEMM 路径**。★ **本机不走这条路**：H3 Video VAE 有专用硬件卷积 `conv3d_hw_causal_s{1,2}_*`（`kC3Cands=3` 调优候选 + `kC3Tail` 部分 tile + `kC3C16` 非 128 倍数 cout 的 16 通道特例），`_use_hwconv` 由 `_fn_pad.valid()` **且** 全部 `_fn_c3hw` 有效共同决定（`metal-minimax-h3-video-vae.cc:1316/1325`），首次 encode 按形状 `autotune_vote(3, rounds=3, reps=1)` 并缓存 `C3Tune`（`:2308/2317/2679`），覆盖 `encoder.conv_in/conv_out` + 每 block `conv1/conv2` + `downsample.conv`，仅 `quant_conv` / `nin_shortcut` 为 `false`；`VPIPE_VAE_NO_HWCONV=1` 退回 im2col+GEMM。⇒ **「社区 Metal VAE 慢」不是本机缺口，是本机领先位**；但**不能反推本机快**（无 74 s/tile 的对照数字）。
- **★★ ComfyUI CORE-761 两条已合（12-06T02:33 / 02:38）**：`#17989`（1 文件 +15/−3，按窗切参考视频）+ `#17993`（3 文件 +111/−7 / +6/−2 / +10/−4）。`#17993`：`sequential_steps`（默认 **0** = 全联合）+ `carry_frames`（默认 **5**、`step=17`、**必须 17n+5**）；前 N 步**逐窗串行**（每窗接上一窗末），之后**联合收尾**（把 assembled state 反解回 `sigmas[steps]` 噪声态：`state -= noise_scaling(σ,0,latent)`、`state /= noise_scaling(σ,1,0)`）。★ **carry 单位换算**：节点注释「length and overlap of **5n+2** latents」⇒ **`17n+5` 帧 ↔ `5n+2` latent**（4× 时间压缩 + 2，与本机 `patch_t = 4` 同源）。★ **不对称保留**：primary stream 只留末 `sequential_carry` 行、其余重叠**重生成**，**音频整个重叠都保留**（`start = max(0, held − carry) if m == 0 else 0`）。★ 随机采样器**每窗 `seed + wi`**；**sequential 与 FreeNoise 互斥**。⇒ `17n+5` 铁律**第 4 次独立命中**、**首次有 latent 侧对照**。本机无「窗口串行 carry」这一档（`minimax-h3-stream-kv` 是 TaoMate 的**跨 chunk 整块 clean K/V 提交**，不是「留末 k 帧」）。
- **★★ sd.cpp `--max-ram` 合入（#2538，12-06T05:09）+ #2533（open，12-05）「更细权重分设备」**：`--max-ram` = 托管权重的**宿主内存上限**（GiB，0 = 不设），`sd-cli`/`sd-server`/DGL 共享。#2533 诉求原文：audio VAE / video VAE / embeddings connector / mmproj **各自独立**，但现在只能按「3 个权重类别」分设备（两张 6 GB 卡时「video VAE 放第一张、audio VAE 放第二张本来能跑」）。★ **本机这一维不缺**：H3 的 TE/DiT/VAE/upscaler 早是四个独立 stage（各有 `streaming_floor_bytes()`），`metal-minimax-h3-audio-vae.cc` 与 `video-vae.cc` 是两个类。
- **★ 上游第 3 日静默（12-07T02:47Z 实读）**：HEAD 仍 `bbfa4119`（12-05T02:43:31Z，**与上轮同值**）、`pushed_at` 12-05T11:37:42Z（**31.0 h**）、**H3 代码最后变动 = 该提交本身（39.9 h）**、release **v0.1.110**（11-01T11:12:27Z，**35.3 天**）、open issue **14**（#59 = 11-16 ⇒ **20.4 日**）、open PR **0**、star **287**、仓 **43,318 KB**（逐字同）、`updated_at` 12-04T09:20（纯 star）。
- **★ ModelScope `lightx2v/Minimax-h3-Turbo` 第 13 日零变化**：三快照 `(Name,Size)` 全量 `diff` 为空；31 项 / **26** safetensors / 权重 75,804,434,714 B / 全部 75,804,462,395 B。
- **★ ComfyUI H3 无新 issue**：12-05T15:00 后 15 条提交 H3 相关 3 条（#17989 / #17993 / `a8c86af` #17971 cond weights 与累加器省内存）；`#17988 spark-attn` 仍 open。`search?created:>2026-12-05` 返回 `total_count` = **None**（空 body）⇒ 新 issue 计数未能实读。
- **通道**：GitHub REST 13 次全通；ModelScope 1 次通；juejin 200 / bilibili 200 / **zhihu 405（HEAD 被拒，非 403）**；HF `api/models?search=MiniMax-H3` **空 body**（json 解析失败）⇒ 未能实读。WebSearch 未调用（连续 17 轮 `Authentication required`）。

## 2026-12-07 生态增量（第 67 轮 · 06:30 槽）

- **★★★ `17` 是 VAE `clip_length`，不是 DiT 窗口 —— 这个数字有两处含义，靠数值相等合并必错。** ① `17n+5` 是**帧数对齐规则**（合法总帧数，90 = 17×5+5，见第 8 节）；② `clip_length = 17` 是 **VAE 编码/解码的分块长度**（`metal-minimax-h3-video-vae.h:92` 默认 17，可由件内 `vae_clip_length` 覆盖）。派生量：`tokens_per_chunk = ⌈17/4⌉ = 5`、`frame_pre_pad = (−17) mod 4 = 3`、`token_drop = 3` ⇒ `token_overlap = (−3) mod 5 = 2`、`frame_overlap = 2×4 − 3 = 5`。**引用时必须带限定词。**
- **★★★ ComfyUI #15426「H3 每 17 帧周期暗帧」的定量（08-08 开，12-06T06:23 仍有新评论，4 条）**：第 0/17/34/51 帧亮度比邻域低 **~30 单位**（157 vs 183–194）且**逐簇变暗**（157→160→161→154）；帧差 **clip 簇边界 26–34 / token（4 帧）边界 6–8 / 正常帧 2.2–3.5**；官方 SGLang 样片 `t2va_2k.mp4` **2.5–3.4 无尖峰**。复现面：simple+res_multistep / karras+dpmpp_2m × 20/30/40 步 × 832×480 / 512×768 / 640×352 × 56/124 帧 × TE `int8_convrot`↔`nvfp4_awq` × DiT `fp8_scaled`↔`int8_convrot` **全部同一形态** ⇒ **与量化、采样器、分辨率、时长、TE 全无关，是结构性固定边界**。★ **两级分块同时可见、只有 17 那一级出亮度台阶**（4 帧级只 6–8）⇒ **周期换算先算清是哪一层**。
- **★★★ 两条候选根因必须分开核，本机一免疫一不免疫。** ① 评论（08-09）`encode_temporal()` **每 17 帧独立编码、无上下文**，编码器因果卷积在块首**零填充**（作者自述只做单测、无权重端到端）⇒ **边界重置**。② 评论（10-20）**全量 INT8 与全量 BF16 都坏、pruned INT8 干净**；根因 `t_emb = self.time_embedder(t_vals).to(dtype)` —— 去掉 `.to(dtype)` 保留 FP32 后两种全量件都干净；引官方 `MiniMax-AI/MiniMax-H3` **issue #85**（open，10-05 开 / 10-20 更新，「full INT8/BF16 are unstable in ComfyUI; pruned is fine」）说 diffusers 时间嵌入路径保留 FP32 ⇒ **① 解释边界、② 解释 pruned 为何幸免**（pruned 走离散预算表 `adaln_t_table`，不吃连续 timestep 的精度）。
  - **本机对 ② 免疫**：`minimax-h3-scheduler.h:239` `std::vector<float> _timesteps`（F32），`time_mlp_row_(double t, …)`（`metal-minimax-h3-transformer.cc:7638`）**全程 double 算角度、float 只落 row**，`:7657` 注释明写「Timesteps arrive in [0,1] UNSCALED」⇒ **没有任何 `.to(dtype)` 式降精度点**。
  - **本机对 ① 不免疫**：`encode_video`（`.cc:3478-3505`）**逐 17 帧独立切块、每块单独 `encode_tiled_`**；`.cc:2427-2429` 注释「a tap before the clip is causal zero padding, which the gather below multiplies but the model does not（与 Wan VAE 同规则）」。
  - **decode 侧有补偿**：`token_overlap = 2` ⇒ `frame_overlap = 5` 帧**线性 cross-fade**（`.cc:3699-3720`：`ext = min(min(overlap_n, n_main), fov)`，`((overlap_n − ext + f) / overlap_n)` 加权）。⇒ **decode 有 5/17 帧混合，encode 没有**。
  - ⇒ **判据**：同一模型 pruned 与全量行为不同时，先查 **pruned 是否换了条件化表示**（预算表 vs 连续 timestep），不要先怀疑量化。
- **★★ sd.cpp #2530（open，12-05T10:43，6 文件 +151/−37）—— 长序列单体缓冲与新旋钮 `minimax_h3_mlp_chunk_budget_gib`**：① layer split 每执行完一段的 device staging 副本**从不释放**（只在 `make_enough_memory()` 失败路径与 teardown 释放），**实测每 Q8_0 块 +394 MB** 累积；② **pin 顺序陷阱**：刚执行完那段的 pin 由**下一段**的 `segment_start()` 才解 ⇒ 压力到来时最优淘汰对象仍被钉住；③ 修法 = pin 边界即时释放 + 按设备分档的 graph-cut 缓存（`resident_bytes()` 分设备统计）；④ **`ggml_backend_buft_get_max_size()` 在 CUDA 返回 `SIZE_MAX`** ⇒ 序列分块是 no-op，**HD 264 帧实测 单 qkv 6.8 GB + concat 6.9 GB**；`minimax_h3_mlp_chunk_budget_gib=1` 后 **2m9s PASS**、单卡路径 **SSIM 1.000000**、代价 **+10…20%**（作者明写「capacity 的代价，不是淘汰策略的代价」）。★ **本机 `grep chunk_budget|mlp_chunk|token_chunk` = 0**，本机靠 stage 流式块驻留（**不同轴**：本机峰值由「同时活着的 stage」决定，sd.cpp 是单图内一次算完整个序列）；本机 124 帧 1344×768 已验，**264 帧 HD 从未测** ⇒ 观察项。
- **★★ 「换文本编码器」从零训练闭式投影升级为训练式 LoRA 捆绑**：`Alissonerdx/TE-PK-Minimax-H3`（K237/K238 记的 Ridge 版）现主推 `pk_lora_vision`（v0.4.2+ / v0.11.2+）——**`forced_qwen_seg` 10 层对齐 + Rank-32 Joint TE-LoRA（层 30..39）+ 打包 Rank-16 Vision LoRA**，**单件 268 MB**，**零 DiT 改动**，声明在 bf16/fp8/int8/nvfp4 四种底座都可用；覆盖 **11/11** 视觉塔（Qwen3.5 0.8/2/4/9B、Qwen3.8-27B、Gemma4 E2B/E4B/12B/26B-A4B/31B、Inkling-2-Mini）+ 纯文本轻量 `pk_lora` 并存；新增 donate 端 `text_encoders/qwen4_35b_a3b_w4a8_gptq.safetensors`。★ **自报指标（cos 96.2–98.0% / vis 85.9–89.5%）一律按「待复现」**：K238 已实锤**同仓 README R² 0.99 vs `metrics.json` 0.033–0.112**。★ 与本机 connector 契约（K237：6 张量 + `sink_embedding` 顶首行）**仍不对应**，现还要额外吃 `vis_lora.*` 与 `minimax_token_tags`（tag 0=视觉 / tag 1=文本）⇒ **离本机更远而不是更近**。
- **★ 上游第 5 日静默（12-07T06:50Z 实读）**：HEAD `bbfa4119`（12-05T02:43:31Z = **44.1 h**）、`pushed_at` 12-05T11:37:42Z（**35.2 h**）、release **v0.1.110**（**35.5 天**）、open issue **14**（#59 = 11-16 ⇒ **20.7 日**，`updated_at` 逐条不变）、open PR **0**、star **287**、仓 **43,318 KB**。
- **★ ModelScope `lightx2v/Minimax-h3-Turbo` 第 15 日零变化**：与 `ms66.json` / `ms66b.json` / `ms67b.json` **四快照 `(Name,Size)` 全量 diff 为空**；31 项 / 权重件 **26** / 75,804,434,714 B。
- **★ HF `MiniMaxAI/MiniMax-H3` 14 日不动**：280 文件 / 5,474,325 dl / 6,910 like / `lastModified 2026-11-24T04:56:04Z`。
- **通道**：`api.github.com` 匿名 60/h **在第 12 次触发 `API rate limit exceeded`** ⇒ `sfumato-ai/tela` 的 commits/releases 未取到（该仓 12-06 确有 push、785★）⇒ **记「未能实读」，不写「无动作」**。juejin 200 / bilibili 200 / zhihu **403**。HF 官方域 `api/models` 空 body ⇒ 换 `hf-mirror.com` 成功。

### 第 68 轮（2026-12-08 00:30，含 watchdog 重启后的 attempt 2）

- **★★★ 本机对 `pi-H3 1.5 + SolH3DWDHead` 整条路线「零命中」，不是「已有等价物」**：本机 `repo/vpipe`（`d72c22f`）全树 `grep -rn "SolH3\|DWD\|dwd_refiner\|DeltaWeight\|pi_h3\|pi-H3"` 在 `docs/ src/ generative-models/` **= 0 命中**（`docs/MINIMAX-H3.md:2719` 唯一含「2 steps」的段落讲的是**dense 步数/块数保稠密**，与 DWD 无关）。
  - ⇒ **K534 的「DWD 覆盖 20 张量（blocks 46–49 × 5）」是别人家 adapter 的权重改法；K520 的「Sol-H3 head 读最后 8 层」是别人家的 head。本机两者都没有实装。**
  - ⇒ **拆成两个独立缺口**：**① 步数蒸馏 adapter**（换槽即可吃）；**② decoder-free pixel refiner**（`dwd_refiner*.mnn` / `SolH3DWDHead` 是**替代 VAE decode 的独立网络**，需新 stage + 显存声明，本机无对应 stage）。
  - ⇒ **判据：能加载该 LoRA ≠ 能跑该整条 pipeline。** 日后见「DWD / 2-step pi-H3」，先问「要的是 adapter 还是 refiner」。
- **★★ `adaln_t_table.bin` 是「pruned 件幸免于时间精度问题」的物证**：`evankuo/MiniMax-H3-pi-H3-1.5-2Step-DWD-MNN` 把 **`common/adaln_t_table.bin`** 列进**全设备必备的 5 个文件**（与 `dit_in_proj.mnn` / `video_vae_encoder.mnn` / `attn_tile.mnn` / `tokenizer.txt` 并列）⇒ 坐实 pruned 件把连续 timestep 离散成预计算表（6/8 档），因此不吃 `t_emb.to(dtype)` 的降精度点（K540）。
  - **待验证（P154）**：本机 `grep adaln_t_table|t_table` = 0。本机 pruned 件若走 `curve_grid` **自算表**（K506）则「等价，不需该文件」；若既不读也不重算，则**时间条件化可能不符预期（风险项）**。
- **★★★ 「Q-Tiled attention」两处同值不同因，不能互相冒充**：
  - **MNN（Android OpenCL）**：1.2 KB 无权重 `attn_tile.mnn` 内核 `Bq=256/64`，用途逐字是「**preventing Adreno `CL_INVALID_BUFFER_SIZE`**」⇒ **正确性/可用性**（不分块直接崩）。
  - **本机**：`metal-minimax-h3-transformer.cc:7141 tune_attn_tile_` 只有 **64/128** 两档，注释逐字「**the tiles are bit-identical, so the choice moves the time alone**」；`seq < kAttnBqMinRows` 或非 dense 时**保持 64**；`VPIPE_H3_ATTN_BQ` 只接受 64/128；有 `attn_tile_key_`（half-octave `seq_band`）缓存 ⇒ **同等结果只换耗时**。
  - ⇒ **本机不缺 Q-tile 能力**；缺的是 sd.cpp 那种 **token 维图内切分**（K541/K544）。
- **★★★ 切分三分层（凡见 tile / 分块，先问三件事：切哪一维 / 改显存还是耗时还是正确性 / 是否 bit-identical）**：

  | 类 | 实例 | 切哪一维 | 改什么 | 结果 |
  |---|---|---|---|---|
  | A | sd.cpp `#2541` token tile | DiT token（K/V 全序列，只切 query） | **峰值显存** | **精确** |
  | B | 本机 `BQ 64/128`；MNN `Bq 256/64` | attention query | 本机**耗时**；MNN**能否运行** | **精确** |
  | C | VAE 像素 tile（K533） | 像素网格 | 函数本身（RoPE 按 tile extent 归一化） | **不精确** |

- **★★ `Smite79/MiniMax-H3-Longvideos`（ComfyUI 自定义节点，GPL-3.0，141 like）—— 长视频拼接的六个 H3 工程缺陷（全部「待复现」）**：① **镜头结尾闪回参考图**（「H3 sometimes flashes the reference picture at the end of a shot」⇒ 需检测并重做/裁帧）；② **跨镜颜色漂移**（「so the picture doesn't burn in or get harsher」⇒ 以第 1 镜为基准对齐色彩/对比度）；③ **台词与描写混入**（描述被当成台词说出口 ⇒ 必须用 H3 自己的 **dialogue 格式**把台词与场景/动作分开）；④ **Whisper 逐镜验收 + 局部重做**（缺词/错词/多词分别触发整镜或局部重拍，**画面与声音一起重做**）；⑤ **babble 用 voice separation 只抽人声**（HDemucs 330 MB，CPU 跑）；⑥ **角色一致性**靠每镜喂参考图 + 角色记忆（谁在场上、穿什么）。接缝 = **以上一镜末帧为起点**。⇒ 本机单次生成不暴露这些；**①③ 对本机有价值（P155 查本机提示词解析是否有 dialogue 通道区分）**。
- **★ 上游状态（12-08T00:55Z 实读）**：HEAD `bbfa4119`（12-05T02:43:31Z）、`pushed_at` 12-05T11:37:42Z、release **v0.1.110**（**36.6 天**）、open issue **14**、open PR **0**、star **289**、仓 **43,318 KB**。ModelScope **31 项 / 权重 26 / 75,804,462,395 B**（同 `ms67b`）。HF 官方 **280 文件 / 5,552,572 dl / 6,927 like / `lastModified 11-24T04:56`**。sd.cpp 最新 `da1c031c`；H3 open PR 仍 `#2357`（latent upscaler，11-14 开）/ `#1862`（default cfg + `--vae-on-cpu` 崩溃，08-08 开）。
- **★ 通道**：`api.github.com/search/issues` 本轮返回 **HTTP 422**（attempt 1 是缺 `total_count`）⇒ 记「未能实读」，不写「ComfyUI 无动作」。HF 官方域 `api/models` 返回非 JSON ⇒ `hf-mirror.com` 一次成功。

### 第 71 轮（2026-12-08 06:30）—— comfyui 件 vs diffusers 件的**绑定分支分叉**，与 P44 选件修正

**来源**：本机 `repo/vpipe`（clone `d72c22f`）`shared/runtime-lora.cc` / `shared/lora-names.cc` / `minimax-h3/metal-minimax-h3-transformer.cc` / `minimax-h3/minimax-h3-diffusers-layout.cc`；ModelScope `lightx2v/Minimax-h3-Turbo-Fusion` 的 `lite_r32_comfyui` 件头（91,696 B / 777 张量 / 259 模块）Range 实读。

- **★★★ `diffusion_model.` / `transformer.` 前缀是「查表」不是「rename」**（K563）：`runtime-lora.cc:95` 的 `kPrefixes = {"", "diffusion_model.", "transformer."}`，`resolve_` 只做 `pre + module` 的字典查找。⇒ **`diffusion_model.blocks.0.attn.qkv_proj` 剥前缀后逐字就是本机 plain 分支要找的名字**；`token_refiner.blocks.N.*` 亦然（**comfyui 用 `blocks`，diffusers 才用 `refiner_blocks`**）。
  - `lora-names.cc:23 remap_ai_toolkit_module` **不参与这条路**：它只映射 `blocks.`→`transformer_blocks.`、`.mlp.`→`.ff.`、`attn.wq/wk/wv/wo`→`to_q/to_k/to_v/to_out.0`，服务的是 `lora-fusion.cc:233` 的 **diffusers 分解件**匹配。⇒ 「本机要不要写重映射」的答案是 **不要**。
- **★★★ 两件的绑定分支分叉点是「第一个 attention 模块名」，不是文件名**（K564）：
  | 件 | 首 attention 模块名 | 本机分支 | qkv 处理 |
  |---|---|---|---|
  | diffusers（`_lite_r32`，665 MB，363 模块） | `transformer_blocks.0.attn.to_q` | `bind_block` | **本机自建 fusion**（`bind_fused` / `bind_banded`），B 的零不构建 |
  | comfyui（`_lite_r32_comfyui`，808 MB，259 模块） | `blocks.0.attn.qkv_proj` | plain 分支 | B **原样使用**；其 `lora_B [21504, 96]` 是 block-diagonal，**2/3 是零** |
- **★★★ 本机源码明写 diffusers 原件更优**（`metal-minimax-h3-transformer.cc:4735-4756`，逐字）：「A **PUBLISHED** fusion is built for one qkv column grouping (flat, in every case that exists), so it is **silently wrong on the other publisher's weights**」；「Fusing it HERE builds the grouping this model actually has, so the diffusers copy runs on **both releases** where the ComfyUI copy runs on one」。⇒ **P44 选 `_lite_r32`（diffusers 原版）**，前置条件 alpha≡rank 已逐值证实（363/363 = 32.0，K212/K558）。
- **★★ fused qkv 的 alpha 与 rank 同步 ×3**（K565）：comfyui 件实读 `qkv_proj.alpha = 96.0` 且 `lora_A [96, 5376]` ⇒ **rank 也是 96**，`mul = 96/96 = 1.0`；其余 207 个模块 32.0/32。metadata `output_alpha_counts = {"32.0": 207, "96.0": 52}` 与实读**逐项相等**。⇒ **判 fused qkv 强度必须 alpha 与 rank 同读，单读 alpha 会反推 ×3**。
- **★★ FP32 保真六件白名单，社区与本机独立收敛**（K566）：LightX2V #1783（12-07T10:35 合）的 manifest 强制 `proj_in` / `audio_proj_in` / `time_embedder.linear_1` / `time_embedder.linear_2` / `proj_out` / `audio_proj_out` **f32**（注释 "Default-ForceFp32"），其余在 `fp8-f16-accum`/`fp8-f32-accum` 下**主动降 bf16**；本机同名六件走 `to_host_f32_`，但**无 `ForceFp32` 宏名**（grep = 0）。⇒ 这六件可作「量化后必须留 f32」的判据表。
- **★ #1783 另带两个配置维**（K567）：`cpu_offload_block_contiguous`（每编号块按 256 B 张量对齐打包、整块一次 CUDA host 注册，**多卡 Ulysses 必须关**）、`parallel.seq_p_size = 8` + `seq_p_attn_type = ulysses`（preload 只起一个供 8 rank 挂接，`text_encoder_tensor_parallel` 关）。⇒ 本机四 stage `streaming_floor_bytes()` 覆盖的是「**分设备**」，`contiguous` 解决的是「**多 rank 共享一块 pinned 内存的注册次数**」——**同一诉求、不同切法，不立案**。
- **★ sd.cpp 三件捆绑的实测体积**（K568）：`Mobius…/MiniMax-H3-Uncensored-Q4_K_M` —— DiT `fl2va_pruned-Q4_K_M.gguf` **11,420,663,904 B（10.63 GiB）** + `Sakura…TextEncoder-Q4_K_M-14.05GiB.gguf` **15,084,123,104 B（14.05 GiB，必须 CPU 侧）** + video VAE fp16 / audio VAE fp32；README 命令 `--backend te=cpu --diffusion-fa --video-frames 25 --steps 4 --cfg-scale 1.0`。
- **★ 通道坑（K569）**：`comfyanonymous/ComfyUI` 仓已迁移 —— `api.github.com/search/issues?q=repo:comfyanonymous/ComfyUI…` 返回 **422**，`/repos/comfyanonymous/ComfyUI/issues` 返回 **301 Moved Permanently**；须用 `api.github.com/repositories/589831718/...` 或 `curl -L`。**422 与 301 都是「查不了」，不是「没有新 issue」。**
- **★ 上游状态（12-08T06:30 实读）**：HEAD `bbfa4119`（12-05T02:43:31Z）、`pushed_at` 12-05T11:37:42Z（**第 9 日**）、release **v0.1.110**（**38 天**）、open issue **14**（`#59` 2026-11-16）、star **289**。ModelScope `lightx2v/Minimax-h3-Turbo` 第 **19** 日 `(Name,Size)` 全量 diff **为空**（31 项 / 26 权重 / 75,804,434,714 B；总 75,804,462,395 B）。HF 官方 280 文件 / **5,552,572 dl** / 6,947 like / `lastModified 11-24T04:56`。sd.cpp 仍 `682da3a5`。ComfyUI H3 相关提交仍 3 条（`6905872`/`4fecde5`/`a8c86af`，同 K532）。

### 第 72 轮（2026-12-11 00:30）—— 上游两级提交 + v0.1.130；参考×锚帧不再互斥；DWD UltraFrame 绕过 VAE；`ane_int8` 才进 release

**来源**：GitHub REST `tgo-app-dev/vpipe`（commits / releases / `git/refs/tags` / `contents?ref=`）；`docs/MINIMAX-H3.md` 三版（`41a694a2` 271,340 B / `395c86f5` 280,853 B / `4dcea1d6` 294,606 B）两段 diff；`plugin/plugin-abi.h` 两版（16,770 → 20,849 B）；`metal-minimax-h3-transformer.cc` 四版（v0.1.110 514,716 / 41a 713,530 / 395 725,457 / 4dce 743,590 B）；`generate-video-stage.cc` 两版（272,257 → 406,258）；HF `Relic-Studios/DWD-UltraFrame` README + `x-linked-size`；ModelScope / hf-mirror API。

- **★★★ 判「release 里有没有某能力」必须 tag→commit，不能读 `published_at`**（K570）。`v0.1.130` 发布于 **12-10T09:35Z**、target 写 `main`，但 `git/refs/tags/v0.1.130` 解出的 commit 是 **`395c86f5`（12-07）**；12-10 的 **`4dcea1d6`**（DWD UltraFrame / Vidu S3 / Ideogram 4.6，151 文件 **+48,519/−635**）**不在其中**。⇒ 同一版本号下**有两档能力**；引用能力必须注 commit。
- **★★★ 「布局里没有槽位」= 不能**原地**支持，不是不能支持**（K571）。`keyframes_with_references`（feature `minimax-h3-keyframes-with-references/1`，默认 **off**）让带 references 的请求同时吃 ports 5/6 锚帧与 12/13 guide，布局 `[text | reference blocks | anchors | guide video | guide audio | target audio | target video]`——**做法是把锚帧行插在参考块之后**，不是复用槽位。旧文档三处（`:918` 引用块、`:1493`、`:1893`）的「mutually exclusive / no slot」全部改成「by default」。
  - **判约束是否仍成立要 grep 全部出现处**；只看主节会留下旧结论。
- **★★★ 新布局的定量边界按槽位分别给**（K572，M5 Max，FL2VA 640×352@4步 Turbo / Ref2VA 832×480@HyperFlow，三 seed）：
  | 槽位 | 结果 | 对照 |
  |---|---|---|
  | 末帧（FL2VA + 2 图参考） | 末帧对图 **28.0 dB**，两主体都在 | — |
  | guide 接续（Ref2VA，22 帧 / 7 latents / 37 audio latents） | 接缝 **25–26 dB**、光流 **0.2–0.3 px**、画幅 **1.000** | 「尾部当 reference video」：23–24 dB / 0.7–0.9 px / 画幅偏大 **1–1.7%** / **多 15% 时间**；单镜自身台阶 29.6 dB / 0.13 px |
  | 只有首帧（FL2VA + 参考） | 首帧对图 **12 dB** ⇒ **保主体不保场景** | 无参考时 **30 dB** |
  - 上游建议：**先只用图做开场镜，再用参考接续**。⇒ **不可把末帧的 28 dB 推广到首帧**；登记 P158（优先级 guide > 末帧 > 首帧）。
- **★★ `minimax-h3-parts/1`：三键「设了就绝不回退」**（K573）。`text_encoder_dir` / `video_vae_dir` / `audio_vae_dir`，可放 `diffusion-conditioner`、`video-ref-encoder`、`vae-encode`、`vae-decode`、`audio-vae-encode`、`audio-vae-decode`、`generate-video`；`train-lora` **收而不读**。**root 副本不加载、也不计入内存计划**（「claims the part once, where it is」）；**找不到 ⇒ 加载期硬失败并点名键与路径，绝不回退 root**。`text_encoder_dir` **优先于** `encoder_dir`。P-H3-Image 三键全不读；MiniMax-H3-Image 只读 text（自有单帧 VAE、无音频）；VAE 属别族时 `video_vae_dir` 被忽略且**只在 debug 日志说**。
  - Comfy-Org 单文件作 root 的偏方：`-tokenizer` 件落到 `MiniMax-H3/FL2VA/tokenizer/` + `processor/`，再手写两个几 KB 的 `model_index.json`（`"_minimax_h3": {"partition": "fl2va"}`）与 `transformer/config.json`，其余四件用 `dit_dir` + 三键各指一个单文件。
  - **与 P141「剔除规则 ≠ 能力边界」同向：找不到必须响亮。**
- **★★ `audio_sigmas`：音频第一次有独立网格**（K574）。点数**必须等于**视频 schedule 的点数（第 i 步配第 i 步；不符即拒绝并**点明是谁定下了视频网格**：adapter 采样契约 / flow map 网格 / `steps`）；**每表必须恰好落到 0**（缺 0 是拒绝，不是补全——「在 ComfyUI 里那就是部分去噪」）；**起点不得低于 1**（clip 从噪声起）。`scheduler-select` 接 `scheduler` 口可自带 `sigmas`（任意 type 含 `simple`），**优先级：scheduler-select > model config > 模型默认**。feature **`sigmas-as-run/1`**。
  - **本机 `audio_sigmas` 只有输出**：`minimax-h3-denoise.cc:992` `req.report->audio_sigmas = sa.sigmas();`、`.h:121` 成员，**无 config 入口** ⇒ 登记 P159。
- **★★★ DWD UltraFrame：pixel head 直出，VAE 解码器全程不加载**（K575）。`Relic-Studios/DWD-UltraFrame`，**AGPL-3.0 / 2.55 GiB / 524 张量**（`x-linked-size` 2,736,748,824 B），`created 12-06T21:17Z`。
  - **二段采样**：draft（低分辨率、网格前几步）→ **LMS latent-upscale**（`Alissonerdx/Minimax-H3-ComfyUI-lms-upscaler` 0.7 GB，读法与 Open-H3-Regenerate-2K 同网络、默认 `normalization: release`）→ refine（余下步数，音轨跟着并**重新去噪**）。
  - **released recipe**：768×1344 → **1440×2560**、**124 帧 / 24 fps**。**`two_stage_mode`**：`fast`(2+1，默认) / `cinema`(3+1) / `draft`(1+1)，**步数与网格由 mode 定，`generate-video.steps` 不读**。
  - **draft 与 refine 是同一种 stage，靠 `init_latent` 是否接线区分**；refine 从 `init_audio_latent` 取音轨重加噪。**shift 视频 12 / 音频 6**（**不是 3**），Euler 全程。
  - **必须配 pruned Ref2VA int8 ConvRot base（21 GB）或 bf16（40 GB）**；`match`/`max` 两套参考缩放（draft 缩到 draft 面积、refine 只降不升到 2048 短边）。
  - ★ **K552「本机 DWD 路线零命中」由此获最强实证**：`two_stage_mode` / `init_latent` / `init_audio_latent` / `SolH3DWDHead` 在本机 clone **全 0**。
- **★★ UltraFrame 件三条「按名拒绝」规则**（K576）：件内用 **pruned DiT 自己的（ComfyUI）张量名** —— 46 块 out/fc 的 **rank-64 LoRA** + 整张量覆盖（每块 pruned AdaLN、**blocks 46–49 的投影以 int8 ConvRot 存**、output AdaLN / norm / heads）+ pixel head。① **混用 diffusers 拼写 ⇒ 按名拒绝**；② **LoRA 因子存 int8 或 NVFP4 ⇒ 按名拒绝**；③ `lora_scale` 非 0 时覆盖整份生效、LoRA 按强度 ⇒ **保持 1.0**。
  - ⇒ 与 K564「本机选 diffusers 件规避 comfyui 件」**是同一判据的两种落点**：本机靠**选件**，上游靠**拒绝**。
- **★★★ `ane_int8` 是版本落差，不是 bug**（K577，issue `#60` 定案）。日志原文 `"block 0 stores its feed-forward as int8 / W4A8, so it (and any like it) keeps the GPU feed-forward"` 在 **`v0.1.110` 的 `metal-minimax-h3-transformer.cc:8246-8253` 逐字存在**，同版 lambda 首行 `|| l.f8 == kI8 || l.f8 == kW4A8 → return false`。`4dcea1d6` 的 `ane_stageable_()` 改为：`kI8`/`kW4A8` 只要 `f8_scale` 非空（`f8_rot≠0` 还需 `convrot_group_ok`）即放行，W4A8 另需 `f8_qgroup>0 && !f8_srel.empty()`。同版 `generate-video-stage.cc` 的 **`ane_int8` 计数 0 → 14**。
  - 实数（M4 Pro，两真块 9382 行）：`ane_ffn` 1.26× / rel-L2 0.0034；`+ane_int8` 1.36× / 0.0045；`+ane_qkv+ane_int8` **1.65× / 0.0048**；`token_plain` 1.67× / **0.0081**（误差翻倍、速度几乎不涨）。**需 macOS 26**。
- **★ 同期 sd.cpp / LightX2V**（K578）：sd.cpp **#2558** `--attn-type diffusion=sol`（BF16 块摘要路由 + 选中块复用 INT8 attention + **总是为 token 级注意力选 H3 的 conditioning KV 前缀** + 超显存回退 tiled FA）、**#2559** LoRA 模式改名 **`merge` / `forward`**（`immediately`/`at_runtime` 降为废弃别名）——**这正是 K564「published fusion vs 本机自建 fusion」的另一套命名**。LightX2V **#1795**（sp DiT + VAE 输出流式）、**#1792**（causal 版 VAE 解码与 DiT KV 更新重叠）。ComfyUI 12-09~12-10 八条**全 H3 无关**。
- **★ 快照（12-11T01:00Z 实读）**：ModelScope **31 项 / 26 权重 / 75,804,462,395 B**（比上轮 75,804,434,714 B **+27,681 B**；**上轮快照文件不存在，故拒判「零变化」**）。HF 官方 280 文件 / **5,545,429 dl** / **7,091 like** / `lastModified 2026-11-24T04:56`。vpipe star **292** / open issue **15**。
- **★ 通道坑**：GitHub API 中途 **403 rate limit**，`{"message": "API rate limit exceeded..."}` 被 `python3 -c` 当 list 切 ⇒ `unhashable type: 'slice'`。**解析异常 ≠ 数据为空**（与 K569「422 ≠ 没有」同族）。⇒ 先判 `isinstance(d, list)` 或打印 `d.get('message')`。

### 2026-12-11 第 72 轮收尾槽（K580–K586）

- **★★★ K580 `issue #60` 已由提问者本人关闭**（2026-12-10T17:27Z，「This is resolved in latest release 27」）。⇒ 00:30 槽「`ane_int8` 是版本落差」判定获实测确认；**`open_issues_count` 会降（15→14）**，不要假设 issue 只增。
- **★★★ K581 「无 comfy_quant 记录的 int8 件」在本机按名拒绝**（新门槛维度）：
  - 件：`Janishar/MiniMax-H3-Image-int8`（12 分片，基座 `MiniMaxAI/MiniMax-H3-Image`，33 GB vs bf16 66 GB）。header 实读 `__metadata__={helm_int8:"1", quantizer:"torch-bf16scale"}`，每层 `X.weight` **I8 [out,in]** + `X.weight_scale` **F32 [out]**（per-row absmax/127、scale 舍入 bf16）；I8 权重 32 / BF16 19 / F32 2，`time_embedder.linear_1/2` 仍 F32。
  - 本机链路：`declared_format_()` 只认 `<layer>.comfy_quant` 与 `__metadata__["_quantization_metadata"]`；`format_of("I8")` = **kNone**（`fp8.h:78-83` 注释原文「kNone for any other dtype (I8 among them)」）；`weight_scale` 存在 ⇒ 命中 `fp8-layout.cc:415-420`「is I8 with a scale beside it — not an FP8 encoding this build reads」⇒ `scan()` false ⇒ H3 装载 `return nullptr` + warn（**响亮失败**）。
  - **判据（写死）**：判「本机能不能读某 int8 件」第一步 = 打开 header 找 **`comfy_quant` 张量 / `_quantization_metadata`**；`dtype == I8` 与 README 公式**都不是判据**。
  - 若要兼容，最小改动是在 `declared_format_()` 加「`__metadata__.quantizer` 含 int8 且每层 scale 形状 `[out]` ⇒ `int8_tensorwise`」的回退推断——**自述可信度低，不建议直接做**。
- **★★ K582 仓在 ≠ 件在**：同作者 `Janishar/MiniMax-H3-int8` 同时刻创建但 `siblings` 只有 `.gitattributes`。⇒ 数 `.safetensors`。
- **★★ K583 ReFrame 修补 LoRA 能绑不能用**：`VoidEclipseAI/MiniMax-H3-ReFrame-VideoInpainting-LoRA` / `ReFrameVideo-H3-LoRA-v1.safetensors`，**596,446,800 B（`x-linked-size`）** / 600 张量；键名 kohya 扁平拼写 `lora_unet_blocks_{0..49}_attn_{qkv,out}_proj` + `mlp_fc{1,2}`（50×4 = 200）；down `[32,K]` / up `[N,32]` / alpha F32 标量，**8/8 实读 alpha = 32.0，rank 全 32 ⇒ mul ≡ 1.0**。本机 `runtime-lora.cc:113-125` 的 `kKohyaPrefix`/`kohya_name()` 注释例子与这些键**逐字相同** ⇒ 可绑定。但本机 `grep -rln inpaint repo/vpipe` = **0**（无 denoise mask / mask latent 入参）⇒ 训练侧依赖 ComfyUI inpaint 节点 ⇒ 出不了片。登记 P161（只验绑定）。
- **★★ K584 LightX2V #1797 `text_encoder_resident_blocks` = 等距索引**：`uniform_resident_indices(num_layers, n)`，须 `block_offload` 开启（否则 `ValueError`），删「Qwen3-VL 至少两层」约束，`close()` 增 `unload_text_encoder()`。本机 = 前缀连续 pinned（`pinned_layers()` / `stream_pin_count`）+ 按字节预约（`set_residency_reserve` / `set_residency_schedule`）⇒ **同一诉求三种切法，不登记缺口**。
- **★ K585 sd.cpp #2577 的「add」= modified**：166 文件 +2,992/−498，12 个 H3 `.dgl` **全是 `modified`**，只加 `# @input/@output` 标注 + 编号 `%05d.avi` + `video::save` 返回路径；采样结构零改动。⇒ **判上游新增必须读 `files[].status`**。
- **★ K586 快照（本轮有旧快照，可判）**：ModelScope 31 项 / 26 权重 / 75,804,462,395 B，`(Name,Size)` 全量 diff = **0**；HF 280 文件 / 5,545,429 dl / 7,097 like；vpipe `4dcea1d6` / open 14 / tag `395c86f5`；sd.cpp `9e2415c1`；ComfyUI 6 条全 H3 无关。
- **★ 通道坑（复现）**：HF 镜像 HEAD 的 `content-length` 是 308 跳转体（1088 B），真实件大小在 **`x-linked-size`**。GitHub `pulls?state=all` 若返回空 list 是真空（本轮），返回 `{"message":...}` 才是限流。

来源：GitHub REST（commits/releases/refs/issues/files）；HF 镜像 `api/models` + `resolve` Range；ModelScope `repo/files`；本机 `fp8.h` / `fp8-layout.{h,cc}` / `runtime-lora.cc` / `minimax-h3-transformer.cc:5702` / `text-encoder.h`。

### 第 73 轮（2026-12-11 04:30）—— DWD UltraFrame 两级接线 / 零 alpha 件 / 参考图短边可配

- **★★★ K587 DWD UltraFrame 在本机源码层的完整接线（`4dcea1d6`）**：
  - model config：`"lora": "Relic-Studios/DWD-UltraFrame"`, `"lora_scale": 1.0`, **`"two_stage_mode": "fast"`**（`fast` 2+1 / `cinema` 3+1 / `draft` 1+1）。**步数与网格由 mode 决定，`generate-video.steps` 不读**。网格是 pi-Flow 的（`max_raw_t` 0.96、`final_step_size_scale` 0.45 / 0.70 / 0.85），video shift 12 / audio shift 6，Euler。
  - 图结构：**两张同型 `generate-video` 串联**，**靠 `init_latent` 有无接线区分**——未接 = 草稿（跑网格前 `split` 步、末步跳 0，**不写 decode**）；接了 = 精修（把上采样后的草稿 re-noise 到自己的首个 sigma，跑剩下的步）。音频 `audio_latent` 走 **iport 14 `init_audio_latent`** 进精修；未接则持一段编码静音。
  - `DenoiseRequest` 新增三键：**`refine_audio`**（音轨按 `refine_sigmas` 映射**步进**而非 hold，对应 `SamplingContract::split`；调用方负责把草稿音轨 re-noise 到 `(1-s_a0)a + s_a0·noise`）、**`schedule_step0` / `schedule_steps`**（两段按**一条调度**编号；否则一步的精修从 0 计数 ⇒ `sol_dense_steps:1` 落在精修唯一步、Sage 的 int8 P*V 一步都不跑）、`DenoiseReport` 新增 `forward_seconds` / `seconds`（算 TFLOP/s）。
  - `MetalMiniMaxH3Transformer` 新静态方法：`ultraframe_contract_of(adapter_file, ...)`（靠件头 **`pih3_perfected` + DX `policy_config`** 识别，**manifest 不声明**）、`ultraframe_grid(mode, raw, split)`（`torch.linspace(max, max·fss/(N-1+fss), N)` 在 float32 上复算 ATen arm64）、`two_stage_sigmas(c, mode, stage, video_shift)`、`contract_clip_steps(c)`，以及 `contract_of` 的读序：manifest → UltraFrame 头 → pi-Flow 头。
  - 配套件：基座 `Comfy-Org/MiniMax-H3` 的 `diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors`（**21 GB**）/ `…_pruned_bf16`（40 GB）；LMS upscaler `Alissonerdx/…lms-upscaler`（0.7 GB，**镜像 401 不可达**，当自述记）。
- **★★★ K588 件头 524 张量 · 零 alpha**（`DWD_Ultraframe.safetensors`, header 56,560 B）：
  - `blocks.0..45`：每块 3 模块 × `lora_A`/`lora_B` = 276（`attn.out_proj` rank-64→5376、`mlp.fc1` 5376→28672、`mlp.fc2` 14336→5376），**无 alpha 张量**。
  - `blocks.0..49.adaln_proj.linear.{weight,bias}` = **102**（每块 AdaLN 整张量覆盖；`[96768, 8]` / `[96768]`）。
  - `blocks.46..49`：每块 **`I8` 投影 ×3 + `F32 weight_scale` ×3 + `U8 comfy_quant` ×3** = 36（`comfy_quant` 72 B 实读 `{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}`）。
  - `final_layer` 5（`video_out [96,5376]` 即 patch 96 = 2×2×24? 实为 4×4×6）、`dwd_norm_out` 2、`dwd_pixel_refiner` **105**：8 个 block（`to_qkv 6144×2048` / `to_out 2048×2048` / `ff.w1 16384×2048` / `ff.w2 2048×8192` / `norm1,2` / `scale1,2`）+ `feature_expand 8192×5376` + `register_tokens [1,4,2048]` + `norm_out` + `proj_out [3072,2048]` + `first_frame_proj_out [768,2048]`。
  - **判据**：这是 alpha 的**第三种态「键不存在」**（此前只有 `*_comfyui` 的 alpha≡rank 与 raw full 的随机噪声）。本机「缺键 ⇒ mul=1.0」分支正好落地 ⇒ **K576 的「必 1.0」是默认值不是件的约定**。
- **★★ K589 `reference_image_upscale`**：`resolve_reference_image_size()` / `normalize_image_reference()` 末参 `bool upscale = true`；**false ⇒ 短边是「上限」**，短边不足则保持原尺寸（按 `multiple` 取整）= ComfyUI `MiniMaxH3ReferenceToVideo` 的 `min(1, 2048/short_edge)`。⇒ 复现「本机 vs ComfyUI 参考图分辨率差异」时，这是**第一个要找的变量**。
- **★★ K590 fast-VAE bias 进 epilogue**：`_mma_bias` 只在 `bias != nullptr` 且未设 `VPIPE_H3_FVAE_BIAS_PASS=1` 时启用；原路 `_fn_bias_add` 是「先把积舍入 bf16、再单趟加」。源码量化 **DWD head 的 bf16-vs-fp32 距离 1.39×（steel 0.98–1.05×）**。⇒ 判「pixel head 出图偏色/偏亮」先看这条。
- **★★ K591 sd.cpp Sol-Attn 同名不同核**：`--attn-type diffusion=sol`；conditioning prefix 也用 token-level INT8；**同 seed 与 FlashAttention 可不同**；显存不足回退 tiled FA。CUDA `sol_attention.cu` 自有实现 ⇒ 不能拿「sd.cpp 有 Sol-Attn」推「Mac 上行为一致」。
- **★ K593 文档 repo-id 常是简写**：`Comfy-Org/MiniMax-H3-Ref2VA-pruned-int8-convrot` 不是仓，是 `Comfy-Org/MiniMax-H3` 内 `diffusion_models/` 文件名。⇒ 核「伴生件在不在」先 `api/models` 取 `siblings` 比文件名。
- **★ 快照（K592）**：vpipe `4dcea1d6`（无新提交）/ star 293 / open issue 14 / open PR 0 / v0.1.130 tag→`395c86f5`；ModelScope `lightx2v/Minimax-h3-Turbo` 31 项 **75,804,462,395 B**，与 02:30 快照 `(Name,Size)` **diff=0**；HF 官方 280 文件 / 5,545,429 dl / 7,107 like；sd.cpp `9e2415c1`；ComfyUI 12-10 六条 H3 无关；LightX2V 12-10 H3 仅 #1797。

### 第 75 轮（2026-12-12 00:30）—— H3 官方 ControlNet（Union 2.0）/ 三个视觉预处理阶段 / P-H3 connector normed tap

> 来源：`tgo-app-dev/vpipe@e4c67b68`（2026-12-11T09:06Z，+27117/−110，94 文件）+ `docs/MINIMAX-H3.md` L3611–3764 + `minimax-h3-text-encoder.cc`。**本机 app 仍 `9db5dd7`（2025-11-14），`strings` 里 `control_latent`/`controlnet_scale` 零命中 ⇒ 以下全部「待升级后复现」，不并入已验证能力。**

- **★★★ K599 ControlNet 不是 LoRA**：`alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0` = FL2VA DiT **旁边的第二个 checkpoint（13.5 GB）**，十个 control block 跑在**独立 control 流**上，每块输出经**零初始化 projection** 加到主块 **0/5/10/…/45** 之后，主栈不改。旧版 5 块件也读，作者推 2.0。
  - **判别式**：有 `blocks.N.lora_A/B` 成对 + rank/alpha ⇒ LoRA；有独立 block 栈 + 加性投影 ⇒ ControlNet。按 LoRA 口径读本类件会得「零命中」，**不是「alpha 缺省」**。
- **★★★ K600 四个键 + 双洞色协议**：
  - `minimax-h3-model-config`：`controlnet`（注册名/目录/单件，**载入时读**）、`controlnet_scale`（= 发布 `control_context_scale`，**1 最强 / 0 关断 / 热生效**）、`controlnet_places`（`"0,5,10"`，默认按发布布局铺开）、`controlnet_audio`（**默认关**）。
  - `vae-encode`：`mask` 端口 + `masked_pixels` = **`post_norm`（Union 2.0，洞=训练集中位色）/ `pre_norm`（首版，洞=黑）**。⚠️ **文件里没有任何字段标识**，配错**只 warn**。⇒ 新增第 7 类静默失效位「inpaint 洞色协议错配」。
- **★★ K601 代价（M4 Pro 64 GB，640×352×39，Canny，20 步，上游实测）**：每步 17.9→22.8 s；TFLOP/步 119.0→144.5（+21%）；整图 6m37s→8m52s（+27%）；峰值 35.6→36.5 GB；denoise 4173→5631 MB。**算术 +22% 却耗时 +27%，差额 = 流式块每步约 1 s 的读盘税** ⇒ 显存够就整件驻留。
- **★★★ K602 一件两能可叠用**：control clip（`control_latent`，边缘/深度/骨架/线段/涂鸦/色块/灰片，经 DiT 自己的 video VAE 编码）＋ inpaint（`inpaint_condition` = visibility map(1−mask→latent 网格) + 挖空源 latent）。**整片重生成不贴回**：掩码外 22.7 dB / 内 12.1 dB（狐狸加框例）；主体越界会继承旧主体残留。
- **★★ K603 拒绝策略二分**：**载入即拒**（pruned / HyperFlow Flash DiT / Ref2VA / H3-Image / P-H3-Image / 跨 Mac DiT / VDN linear branch / TaoMate streaming）；**软降级**（带 keyframes·references·guide·refine 的请求**丢条件继续跑** + 每次运行 warn 一次）。
- **★★★ K604 三个视觉阶段（ControlNet 的扶手）**：
  - `pose-estimate`：**Sapiens**（0.3–2B，**308/133/17** 关键点）＋ **RTMW**（133，实时）；纯 GPU 无 Python；Sapiens 关键点 fp32 中位差 **0.026 px**；输出 `vpipe.pose/1` + 叠图；`skeleton-to-video` 出 **DWPose 布局配色、逐字节等于 OpenCV**（= pose ControlNet 训练口粮）。
  - `depth-estimate`：**Apple Depth Pro 2**，**米制 / 原尺寸 / 免标定**，视频帧间注意力（不闪）；相对误差 0.0004–0.0017，**比发布 bf16 近 4–9×**。
  - `edge-detect`：**Canny 首个**，4 个 Metal kernel，**逐字节 = `cv2.Canny`**，**零模型**，约 **18 B/像素**，超限时主动丢弃并给出 `max_pixels`。
  - **许可证三档**：Depth Pro 2 = `apple-amlr`（非商用）、Sapiens = **CC BY-NC 4.0**（非商用）、RTMW = Apache-2.0 ⇒ **商用流水线只有 Canny + RTMW 干净**。
- **★★★ K605 判「落地」要看 `docs/pipelines/`**：`4dcea1d6` 真正的 DWD 落地物是 **7 张图**（`dwd-ultraframe-{text,first-frame,first-last,reference}-to-video` + `prepare-dwd-ultraframe`，第 72/73 轮漏记两轮）；`e4c67b68` 的是 **`minimax-h3-controlnet-{to-video,inpaint}.vpipeline` + `prepare-minimax-h3-controlnet`**。**「章节 ≠ 可跑」**：能跑 = 能力图 + `prepare-*` 图成对。
- **★★ K606 P-H3 connector 的 normed tap 是两个实现都必须遵守的语义**：ComfyUI `#18368`（12-11）在 `comfy/text_encoders/minimax.py` 补 `hidden_states[:, -1] = x`（「P-H3 connector expects the normalized final layer」）；**本机上游早已正确**（`minimax-h3-text-encoder.cc` L876–971：HF index t = 0-based layer t−1 输出，normed tap = `t == total_layers` 时对最后一层输出再做 Qwen3VLTextRMSNorm；缺 `model.norm.weight` 时明确报错）。⇒ 本条是**本机先对、社区后补**，可作为 `pi-h3.cc` 单测的独立佐证。
- **★ K607 本机版本**：`vpipe --version` = `0.1 (9db5dd7*0)`；`strings | grep control_latent` 空。上游 `9db5dd7` → `fa556eb8`(12-03) → `bbfa4119`(12-05) → `395c86f5`(12-07) → `4dcea1d6`(12-10) → `e4c67b68`(12-11)。判本机能力**只认 `--version` + `strings` 双证**，不看 Info.plist（写死 `0.1`）。
- **★ 快照 K608/K610**：ModelScope `lightx2v/Minimax-h3-Turbo` 31 / 26 / **75,804,462,395 B**（与 74 轮三数全等）；HF 280 文件 / `lastModified 2026-11-24`（连续 18 天）/ 5,509,574 dl / 7,143 like；vpipe `pushed_at 2026-12-11T11:56Z`、star 294；open issue 10 / open PR 0，最新 `updated_at` = #59 的 2026-11-16。
- **★ K609 第三方生态**：sd.cpp 12-10 后 4 条全 CI/无关；ComfyUI 12-11 十条里**唯一碰 H3 的是 #18368**（已被本机覆盖）。

### K630–K633（2026-12-09/10，LightX2V H3 侧；2026-12-12 第 78 轮补读）
> 来源：LightX2V `c5759bed`（PR **#1795**，12-09T11:50 合，"optimize sp DiT and stream VAE output"，39 文件 +506/−833）与 PR **#1718**（open，12-10，`pulls/1718` body + files）。**本机 app 仍 `0.1 (9db5dd7*0)`；dylib 上 `seq_parallel` / `shard_packed_sequence` / `valid_seq_len` / `decode_spatial_tiles` / `stream_vae` 全 0 命中** ⇒ 以下全部「待升级后复现」，不并入已验证能力。

- **★★★ K630 并行切分换语义**：H3 的 `shard_packed_sequence` 旧版 = 「shared prefix 的 aux 行每 rank 复制 + 余数均分 main」且另有 `shard_full_packed_sequence` 做连续切分；`#1795` 起**只剩连续切分 + 仅传输尾部 pad**，状态字段 `aux_length/main_shard_length` → **`valid_seq_len/local_valid_len`**。fused QKV kernel 拆成 `_qk_norm_rope_kernel`（Q/K 两路，V 移出核），配置新增 **`use_fused_qkv_norm_rope: true` / `rope_compute_dtype: "bf16"`**。
  - **检索教训**：`commits?per_page=N` 只覆盖最近 N 条，**H3 大提交会掉出窗口**（#1795 掉了两轮）。按 `path` 或 PR 号回溯，别只按条数。
- **★★★ K631 VAE 解码已流式化**：`_decode_windows(latents) -> Iterator`，逐 `stride = tokens_chunk_size` 窗取 `start : start+stride+token_overlap` → `decode_spatial_tiles(clip, layout)` → `_blend(overlap, chunk, frame_overlap, dim=-3)` → `yield`；窗间只留 `frame_overlap`。旧 `_get_all_tiles` / `_decode` / `_decode_parallel` 与 `_SpatialTileLayout.num_tiles` 全部删除。**流式是重构而非开关**（同 K624 的 block_offload 双实现）。
- **★★ K632 MP4 写出换 ffmpeg 子进程**：`DEFAULT_X264_OPTIONS = {preset: fast, crf: 25, thread_type: frame}`；`write_rgb_video()` 在 **yuv420p 遇奇数宽高自动降 444p + warning**；writer 删掉 cuda stream 同步（改阻塞 copy），并硬校验 `b==1 and c==3`。
  - **本机对照**：`SaveVideoStage` 默认 **`h264_videotoolbox`**（macOS 硬件编码，dylib 原文「no licence obligation -- libx264 is GPL and cannot ship in an FFmpeg build this project redistributes」），`video_crf` 默认 **-1 = UNSET**（走 bitrate）。⇒ **编码器选择是许可约束，不是性能选择。**
- **★★★ K633 SP pad 进 attention ⇒ 非位精确**：PR #1718 实测 480×800（4875 token）SP2 pad=1 时 **video L2 1.90e-2 / audio 1.99e-2**（audio 经 video→audio cross-attn 的 gather key 被污染）；pad=0 时位精确。已发布配置尺寸全整除；反例 **544×960 @241 帧 = 15810 token（SP4 pad 2 / SP8 pad 6）**。修法 = 记录 `valid_seq_len` 并在 Ulysses 与 gather 后裁回。
  - **待验证**：`#1795` 注释称「padding only the transport tail」，但新增的只有 `local_valid_len` 字段，**attention 侧是否真的 mask 掉 pad 未读到代码**。判「pad 是否影响输出」不能看注释，要读 `ulysses_attn.py` 的 `valid_seq_len` 消费点。

### K658–K666（2026-12-17 第 83 轮，上游 `2d1b8b16` @ 2026-12-15T11:47Z，127 文件）
> 本机 build 130（`0.1 (395c86f*0)`）**六项全零命中** ⇒ 以下全部「待 release 后复现」，不并入已验证能力。上游 release 仍 `v0.1.130`，**main 已领先 3 个提交**（`4dcea1d6`/`e4c67b68`/`2d1b8b16`）。

- **★★★ K659 pin 的「放开」是行级物理裁切，不是加掩码**。`minimax-h3-denoise.h` 新增 `LayoutChange{int step; const PackedLayout* layout; std::vector<RowRun> drop;}`、`drop_rows(void* rows, row_bytes, n_rows, drop)`（**就地搬移**、返回剩余行数）、`plan_pin_releases(pins, own_guides, rows_per_frame, first, pack, layouts, changes)`。注释原文：「the rows are cut out of the sequence, not merely given another timestep, **so the steps after are exactly the request without them**」。
  - **可验证推论**：放开之后的 forward 应与「从未接 pin」**逐位相同**。⚠️ 验证必须**先关 MotionCache**——开着时「放开后紧接复用的一步仍由固定期间测得的残差预测」，会破坏逐位性。
  - 步数按**本 stage 自己**的计：两阶段 refine 从它第一步算起 ⇒ **单步 refine 永不放开**。
  - iport 18 `pin_latents` / `pin_frames`（`"12, 60"`，负数从末尾数）/ `pin_steps`（`"4, 0"`，0 = 全程，末值后延）。放不进片段的 pin **丢整个 clip 并警告**；plain refine / TaoMate 流式 / MiniMax-H3-Image / P-H3-Image **不接收并说明**。
  - 实测（M5 Ultra，832×480×73，lightx2v 8 步，**无 Viggle LoRA**）：FL2VA 仅提示词时 pinned PSNR 从 **10.0 → 32.8 dB**；提前放开（8 步里 2 步）掉到 16.3/18.9 ⇒ **固定是布局的本事，不是适配器的**。
- **★★★ K660 control 并置：条件行拿 control 行，但前向不给它们 hint**。`lay_beside_conditions(clip, cols, lt, runs, out, err)` + `ConditionRun{rows, frame}`：首帧→帧 0、末帧→末帧、guide 的潜帧→其像素帧的潜帧（`latent_of_pixel_frame()`，`1+4+4+4+4` 一 chunk）；**参考图段取零**（"its own size and clock"）。
  - **反向判据（重要）**：给条件行加 hint **不是改进**。实测 hint 让重画的尾巴松 ~0.5 dB，另两组在种子波动内 ⇒ **若加了 hint 变好，是实现错了**。
  - `controlnet_scales` 多 control 各自缩放后**求和**（所以总强度要≈1；两个 1 等同于一个 2，会饱和）；每个额外 control **多一条 stream + 一轮十块控制流**，约 **一步的 1/5** 开销。
  - 可在 **Ref2VA 的 DiT** 上跑（形状同 FL2VA），但其 references 是条件行 ⇒ **同样拿零 hint**；训练只在 FL2VA，日志会说明。
- **★★★ K661 `num_horizon_basis = 128` 是 128 个梯形(tent)基，不是 128 个输出头**。`basis_weights(t, r, basis, shift)`：① H3 时间 = `1 - sigma(raw)`，基落在 `1 - raw`；② `raw(mt) = (1-mt)/(1+(shift-1)·mt)` ⇒ **`video_shift`/`audio_shift` 直接弯折基的时间轴**（同一 (t,r) 在 shift 12 与 3 下非零区间不同）；③ 每步权重 = 线性斜坡 × d(time)/du 在区间上的**精确加权均值**（|β|<1e-3 走级数 `0.5+β/6+β²/12+β³/20`，否则 `(β+(1-β)ln(1-β))/β²`）；④ **恒 ∑w = 1**；⑤ 头 = `proj_out.basis_proj` **`(basis*VPE, H)`** 的 LoRA（peft 的 `ema.base_model.model.` 前缀、`lora_A.real` / `lora_B.real`）。
  - **判据教训（通用）**：**声明里的数字可能是分块数而非件数**。看到 `num_horizon_basis: 128` 不要推 128 个头。
- **★★ K662 AnyFlow 4 步网格：T2VA 与 pi-H3 1.5 的 4 步网格逐元素相同**。`t_i = 1 - i/((N-1)+f)`（float64 算、float32 存），T2VA `f=0.5` ⇒ `/3.5`，Ref2VA `f=0.6` ⇒ `/3.6`，末尾补 0。单测显式断言 `pi_flow_raw_grid(4,"1.5") == T2VA sigmas`。合同来源：`inference.yml` > 文件名（含 `H3-T2VA` / `H3-Ref2VA`）> 拒（`neither H3-T2VA nor H3-Ref2VA`）。`subfolder: transformer_ref` ⇒ ref2va。
  - **曲率头的语义**：head 输出是**该步的平均速度**，不是步首的斜率 ⇒ **只跑 Euler**，head 活跃时别的采样器不行。
- **★★ K663 ESRGAN 三条通道约束 + 一条按名拒绝**（`esrgan-upscale` stage，新）：① **NN 布局判别**——上采样器是 pixel-shuffle（输出通道 4× 特征宽的上卷积）⇒ **直接按名拒**（是另一个网络）；② `i8_gemm` 的 stride-1 3×3 需 **out%16==0 且 in%4==0 且 h,w%8==0** 三者**同时**；③ HW conv 需 **in/out 通道都是 32 的倍数**；④ `VPIPE_ESRGAN_NO_HWCONV` **同时**关 HW conv 与 int8 op。首个 3ch 输入、末个 3ch 输出、所有最近邻上采样**永远**走 gather（不报错，只是慢）。
  - `sage_attn` / `sage_pv8` **接受但忽略**（RRDB 无注意力，没有 QK/P×V 可量化）——与「拒绝」不同，这是**静默无效**。
  - 许可 **CC-BY-NC-SA-4.0**（非商用 + 同许可）；UltraSharp 34 MB f16 / 磁盘 67 MB；画布 28 B/输出像素（1024 输入 → 4096 输出 ≈ 0.5 GB）。
- **★★ K664 `dwd_output` 三态 + `defer_load`**：`auto` = draft 走 latent、其它 clip 走 features；`pixels` = 用适配器的 pixel head 出帧。**实测（M5 Max 64 GB，1280×704×39）**：latent 16 s / sharp 231 / resid 88；RelayVSR 4x 38 s / 75 / 34；UltraSharp 50 s / 62 / 30；**但「VAE 解 draft + UltraSharp」= 50 s / 379 / 91**（最锐、最不稳）。1440×2560×124 时 ring **u8 帧 27.6 GB vs f32 44.6 GB** ⇒ **24 GB 机器只有 u8 可能过，u8 是分界不是优化**。
- **★★ K665 second pass 的判据 = `init_audio_latent` 是否接线**（不是「第二次 generate-video」）。接线 ⇒ 音轨按新网格首 sigma 重新加噪、与画面一起再去噪、写出，关键帧/pin/参考**全保留**；**不接线** ⇒ Open-H3-Regenerate-2K 那条（held 静音、无关键帧、无音轨）；接了但空 ⇒ **不出片**。系列按数量配对（跳过某段音轨会让后面**每段都错位**）。**guide 与 control 属第一遍**。
  - 几步 LoRA 强度 1 配关键帧或 pin 时，第二遍会留 **32 像素一格（一 token）的网格**；lightx2v 的 4 步 FL2VA 件从 0.64 起、0.6 实测干净（单次单种子，未证明）。
- **★★ K666 撞名判据（第 5 例）**：本机 dylib `MOSS` **93 命中**全是 MOSS-TTS / MOSS-Image（老族）⇒ **不能据此判 MOSS-SoundEffect v2.0 存在**；须量 `moss-sfx` / `metal-moss-sfx`。ACE-Music 须量 `ace-music`（连字符）。`defer_load` 1 命中属旧词。**这与「量 dylib 别量 launcher」同族：量对了文件，选错了词。**
- **★ K667 feature 号是最短判据**：dylib 里 `xxx/N` 形态共 **57 个**，H3 侧只有 **2 个**（`minimax-h3-parts/1`、`minimax-h3-keyframes-with-references/1`）。上游 `2d1b8b16` 新增 5 个 H3 feature 号（`minimax-h3-pins/1`、`minimax-h3-pixel-upscale/1`、`minimax-h3-second-pass/1`、`minimax-h3-control-beside-conditions/1`、`minimax-h3-several-controls/1`）本机 **全 0**。⇒ 每次升级后 `grep -oE '\b[a-z0-9]+(-[a-z0-9]+)*/[0-9]\b'` 一次并 diff 即可。

---

## TaoMate-H3 的 `taomate_kv` 四态与本机约束（2026-12-18 第 85 轮，build 130 dylib 逐字）

> 来源：`strings -a Contents/Frameworks/libvpipe.0.dylib`（build 130 / `395c86f5`）。**此前知识库只记过 `taomate` 三态（auto/on/off），`taomate_kv` 从未记过。**

**`taomate`（方法开关，三态）**：`auto`（默认，**按张量识别** adapter 是不是 TaoMate 的）/ `on`（不管拼写都按流式跑）/ `off`（当普通 LoRA 跑普通 denoise —— 原文：「which is not what it was trained for」）。

**`taomate_kv`（clean-K/V 缓存落点，四态）**：
| 值 | 语义 |
|---|---|
| `auto`（**默认**） | **落盘**：每提交一个 chunk 一个文件，每块的 K/V **提前一块**读回（两个几百 MB 的槽），`i8_gemm` 开则 8 位否则 bf16 |
| `bf16` | 指定落盘宽度 = `memory` 里的精确数值 |
| `int8` | 落盘 8 位（仿射 group=64，读写字节约减半；attention 只看 8 位 K/V） |
| `memory` | 整块缓存放 RAM（**上游的做法**），无盘流量，但 **832×480 下约 17 GB** —— 24 GB Mac **每次前向都在换页** |

**块级规模（决定性数字）**：`~19 GB @ 864×480` / `~48 GB @ 1376×768`。⇒ **24 GB 机器必须落盘（默认 auto 即对）**，`memory` 在本机是自毁选项。

**方法本身**：base 模型先做**音轨**（audio-only pass 当 teacher），adapter 再以**每 5 秒 4 个 chunk ×（3 步 + 一次 commit）**出视频，每个 chunk 都 attend 前面已提交的干净 chunk 缓存。

**四条硬约束（dylib 逐字）**：
- **只做 text-to-audio-video**：keyframe / reference 输入**被忽略**（不是报错）；
- **整 5 秒请求**，`steps` 与两个 shift **不生效**；
- **两条边都必须是 32 的倍数**（否则拒）；
- 只在 **480 / 768 / 1088 短边**验证过，其它尺寸「runs, untested」；
- **`tensor_parallel` 不兼容**（`not with TaoMate's streaming`，clip 级跳过）；
- **Dial 的 time curve 不兼容**（流式自己分 chunk，不与曲线混；给该行去掉 `time` 或设 `taomate: off`）。

**registry 名**：`TaoLiveAIGC/TaoMate-H3`，`model_type: minimax-h3-lora`，`parent_model_type: minimax-h3-fl2va`，变体串「TaoMate 3-step streaming T2AV (TaoLiveAIGC)」。**本机磁盘无此权重**（`~/AI-Models` 下 0 命中）。

## 第 95 轮（2026-12-22 01:00）—— AdaLN bake 的三态与准入判据（K738–K742）

> 来源：本机 build 130 九臂实测（`logs/r95/*.log`、`report/snapshots/r95/p206-adaln-bake-verdict.json`）+ HF `tree/main` 的 `lfs.oid`。零下载。

### 1）★★★ bake 准入 = 「表 MB 数 vs 预算 MB 数」硬比较，**被拒 fail-soft**（K738）

- 默认（不设 env）：`MetalMiniMaxH3Transformer: baked AdaLN for 4 steps (7 rows) -- 51 projections (13216 MB of weights) replaced by 64 MB of tables, and no longer streamed per step`
- `VPIPE_H3_ADALN_BAKE_MAX_MB=1`：`denoise: AdaLN not baked (minimax-h3 bake_adaln: 4 steps would need 64 MB of tables, over the 1 MB budget (VPIPE_H3_ADALN_BAKE_MAX_MB)); running the projections per step`，**rc0 照常出片**。
- `=100` / `=1024` / `=4096` 全部 baked，行与默认逐字同。
- **税额随步数变**：`rows = 2×steps−1`（K680），4 步 7 行 64 MB；步数越多表越大。**判「预算够不够」要按本次步数算，不能背 64 MB。**

### 2）★★★ `footprint` 行是准入的**预指示器**（K739）

| bake 结果 | 那行 |
|---|---|
| 准入 | `MiniMax-H3 footprint 21 GB (others 34 GB, less 12 GB the AdaLN bake retires) + 8 GB headroom -> STREAM blocks` |
| 被拒 | `MiniMax-H3 footprint 34 GB (others 34 GB, less 0 GB the AdaLN bake retires) + 8 GB headroom -> STREAM blocks` |

- **这行出现在 denoise 之前**，比 `baked AdaLN` / `AdaLN not baked` 更早，**只读它就能判准入**。
- 被拒时整条 pipeline 会 **stream** 全部 50 块（`DiT residency ended at 0 of 50 blocks`），但 24 GB 机器照样跑完（+9 s）。

### 3）★★ 烘焙**不改像素**，只值 8.7%（4 步短片段）（K739）

- 不 bake vs bake：**8/8 帧 `max=0` 全同**、mp4 同为 **441,238 B**（sha 不同）。
- 墙钟 **111 s（不 bake）vs 102–103 s（bake）**，差在 denoise；vae decode 不变。
- ⇒ **判画质问题时不需要关 bake；判内存/速度才需要**。

### 4）★★ `VPIPE_H3_REBAKE=1` 在单次 pipeline 内**没有任何可观测行**（K740）

- dylib 有 `AdaLN tables for these {} steps kept from the last bake`，但单次 pipeline 里只 bake 一次、没有「上一次」可留 ⇒ 该行不 emit。
- **别把「没打这行」判成 env 写错**；要验它必须在同一进程里跑两次生成。

### 5）★★ 判「HF 上的 upscaler 是不是同一个件」读 `lfs.oid`，不读名字（K742）

- `36shui6gao/minimax_h3_latent_upscaler_3d_fp16_V2` 与 `SOLRICKS/MiniMax-H3-Upscaler:minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors`
  **`lfs.oid` 完全相同** = `043e5a48e161610ef6c3ea974645220354d06fa618abca15f76d084812eb55c2`（各 690,592,672 B），header 逐字节同。
- ⇒ 名字里的 `V2` 是重命名，不是重训。**真·重训件**是 `George0667/MiniMax_Temporal_Upscaler` 的 `v2_fp16`（690,592,736 B，数据区不同，K245）。
- 反例对照组（**真两件**）：`36shui6gao/rh-…-ref2va-pruned-zs05-int8-convrot.safetensors-unet` 的 `minimax_h3_ref2va_pruned_zs05_int8_convrot_B.safetensors` = `48063ec3…d8c5`（20,970,379,798 B），而 `yichengup/…-tyc-zs05-ltxqnorm-int8-convrot` = `708da592…251f`（20,970,382,496 B）、其姊妹 `…ltxqk25…` = `569e5216…724a0b`（20,970,382,960 B）——三者 `lfs.oid` 与字节数**各不相同** ⇒ 名字像但确实是三件。
- **两件同名的省事判据**：`curl -sL hf-mirror.com/api/models/<id>/tree/main | jq '.[].lfs.oid'`，比拉 690 MB/21 GB 便宜得多。

### 6）★★ 本轮 A/B 纪律：**同配置离群臂必须复跑**（K741）

- 臂 F（预算 1024）一次跑出 `mean 6.8–7.5 / max 144–218`，而同配置 F2 复跑 `max=0`、字节回到 441,238 B。
- 本会话噪声底 **0**（A/A2/A3 三跑 8/8 全同），所以 F 的 mean 7 不是噪声，是**一次性路径分叉**；未定位，怀疑与 `residency probe reclaimable` 在 6434 vs 6558 MB 间浮动有关（K686 机制、但幅度更大）。
- **纪律**：任一臂与同配置重复臂不一致，先复跑该臂，再谈效应。

### 7）★★★ H3 latent-upscale 在 build 130 端到端跑通（K803/K804/K805，2026-12-27 R105）

- **正判**：`minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`（690,592,992 B / 322 张量全 BF16，ModelScope `Efficient-Large-Model/Open-H3-Regenerate-2K/latent_upsampler/`）单文件放 `<bundle>/latent_upsampler/`，`LatentUpscaleStage` 加载 661 MB held，2× 潜空放大 `[24,7,18,30]→[24,7,36,60]`，480×288→960×576，端到端 mp4 双轨。**这是 build 130 runtime 正判**（K198 是预-130 的 header-only「能加载」）。
- **接法**：`generate-video oport0（f32 [24,T,h,w] latent）→ latent-upscale（iport1 接含 latent_upsampler/ 的 model-select）→ vae-decode`。
- **坑**：`model-select` 的 `hf_dir` 相对写 → `LatentUpscaleStage '...' does not exist`，**必须绝对路径**（同 fast_decoder K800 坑①）。
- **模型源速度**：hf-mirror 社区 xethub 仓 ~55 KB/s（不可行）vs ModelScope ~63 MB/s（690 MB 11 s）⇒ 大件优先 ModelScope。
- **K198 复核仍成立**：社区 `36shui6gao/…_V2`（F16 690,592,672 B）= SOLRICKS v1，同 `lfs.oid`，是官方 bf16 的 F16 转存，不是新件。

### 8）★★★ 2026-12-27 R106 上游 issue 爆发与生态量化补证（K808–K815）

> 来源与日期均逐条附在句末；与本机既有实测的冲突列在末尾。

- **K808 ★★★ 主仓 14→21 条 open issue（2026-12-27）**：`https://api.github.com/repos/tgo-app-dev/vpipe/issues?state=open` 实读，**gorquan 一日新提 #61–#67 七条 Metal/Qwen/text-chat 内存与一致性缺陷**，每条附带对比 main(`b1b27b5b`) 的补丁分支与量化实测：#61 KV 池过度扩张与过期快照磁盘读（96 页导入 56→8 次分配 / 256→208 MiB / 67.51→31.45 ms；编辑首消息后逻辑读 3,322,927→341 B）；#62 DFlash 忽略 prefill 分块上限（21,504 token 峰值增量 834.14→293.39 MiB，−64.8%；chat 内存计划 686.68 MiB 实耗 864.64 MiB）；#63 失败 GPU dispatch 仍报成功（空 fence `wait_ok()==true`）；#64 截断丢最后一 token 的 KV（24/24 例短 1 位）与失败轮复用；#65 KV 分支复用覆盖存活子孙（0/4→4/4 标记）、失败 fork 返回部分子结果；#66 历史图片回放退化为 base64 文本（708→126 prefill tokens / 0→16 image rows）、 rotary 位置丢失；#67 prefill 三个未读 Q/K/V 缓冲（8,192 行 160 MiB）与全注意力模型仍分配 GDN 工作区（29→17 次分配）。**同期 star 318→319、fork 31→32**；HEAD `b1b27b5b` / release `v0.1.130` 仍静默，但 issue 集合变化 ⇒ `silent_slot_check` = NORMAL（SILENT_SLOTS=1，强制不降级）。**均为语言模型/Metal KV 面，非 H3 视频面**，但与本机 Qwen4/DFlash2 环境同族，是按上游分支自查内存/一致性的参照。
- **K809 ★★ sd.cpp 推进（2026-12-27）**：`https://api.github.com/repos/leejet/stable-diffusion.cpp/commits?per_page=8` + `git ls-remote master`：`b50e5508`→**`f8259ead`**（8 提交：`d0c29f37` LoRA merge 写失败改为报错 / `8a7fe53c` WAN RMS_norm 2D tiled transpose / `10870ce0` CUDA INT8 GEMM+ConvRot+SageAttention / `a70c685b` 默认仅编 F16 KV Flash Attention / `f8259ead` HIP INT8 Wave64 WMMA 等），全非 H3，但 LoRA 写失败显式报错与 ConvRot 路线同族。LightX2V HEAD 仍 `f6682c13`，H3 open PR `#1888/#1892/#1880/#1872/#1849/#1847/#1834` 未变；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B 零变化。
- **K810 ★★ ComfyUI 官方 latent upscaler 口径（印证 R105 K803）**：`https://docs.comfy.org/tutorials/video/minimax/minimax-h3`（2026-12-27 实读）明确 24 通道视频 latent 上采样用 `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`（与 K803 build-130 实跑同一件），`scale` 1.0–4.0 默认 2.0，refine `denoise` 0.1–0.5 保构图；**潜空间放大省时间不省峰值 VRAM**（refine 仍在目标尺寸跑）；视频 24 + 音频 32 通道分离，upscaler 只空间放大不改音频，要严格保音须先 `VAEDecodeAudio` 解出首遍音轨再合入最终 `CreateVideo`。
- **K811 ★★ ComfyUI 官方 shift / 采样器 / 分辨率补充口径**：同 URL，默认 shift 12 / audio_shift 3；FastH3 模板 `shift_video=10, shift_audio=3`，FastH3 OmniRef 12/3；**DMAD 4-step LoRA 用 shift 12 / audio_shift 2、`lcm`+`simple`**；蒸馏构建错 shift（8 步用 3 而非 10）出网格伪影；`res_multistep` 是二阶多步（首步 Euler），**拆成两个采样器会丢多步历史、第二段首步退化一阶**；原生 1344×768（0.98 MP）、宽高 32 步长、超 768×1344 不增细节，参考图 `match` 缩放到生成面积、`max` 缩放到短边 2048。与本机 SOP 8.2「shift 按适配器分叉」一致，非冲突。
- **K812 ★★ TAE-H3 实时预览生态（印证本机 P4）**：`https://comfyui-wiki.com/zh/news/2026-08-04-kijai-minimax-h3-tae`、`https://github.com/cheney2013/ComfyUI-H3-LivePreview/blob/main/README.zh-CN.md`、`https://www.runcomfy.com/comfyui-nodes/ComfyUI-MiniMax-H3-Studio/h3-studio-taeh3-preview`（2026-12-27 实读）：Kijai `MiniMax-H3-TAE` + madebyollin/taehv `taeh3.safetensors`（22 MB）；ComfyUI-KJNodes `ModelPreviewOverride` 与 `ComfyUI-H3-LivePreview`（CPU 独立低优先级进程用 taeh3 解**整段视频**为每步 MP4 + WebSocket `h3_live_preview` 通知，ComfyUI 0.38.0 验证，PyAV 流式编码）⇒ 预览分支不参与主链路、不污染成片。本机 vpipe 侧仍须接 `generate-video` **oport 2**、两个 init 段分段拼装、横向比较前相位对齐（SOP 8.4），不可直接套 ComfyUI 节点口径。
- **K813 ★★ HyperFlow H3 Flash 量化与速度量化补证**：`https://hub.baai.ac.cn/view/59638`（HF 中文社区供稿，2026-12-27 实读）：AdaLN 时间嵌入 2688→16 维使调制投影 **13.0B→0.08B**，33.1B→13.7B、单份 checkpoint 支持 4/6/8 步；INT8 ConvRot ~16 GB、GGUF Q3_K_M~Q8_0 7.2–15.2 GB（推荐 Q4_K_M 9.1 GB，sd.cpp 可跑）；单卡 B200 5s/768p 49 NFE 136.8s → HyperFlow LoRA 8 NFE 24.8s（5.5×）→ +Sol-Attn 19.6s（7.0×）→ Flash 6 NFE INT8 14.3s（9.6×）→ +Sol-Attn 10.8s（12.7×）；14B INT8 vs bf16 速度场误差 <1%、CLIP 28.94 vs 29.07、对白 Whisper 41/45 一致；RTX 5090/4090/3090 5.2s 片段 83s/152s/315s；上线 5 天下载 >24 万。是对既有 13.7B 条目的**量化/速度证据补全**，非新模型发现。
- **K814 ★★ pi-H3 1.5 / DWD 社区量化对照**：`https://www.modelscope.cn/models/Lakonik/pi-H3`（12-03 更新）、`https://comfyui-wiki.com/en/news/2026-12-02-pi-h3-1-5`、`https://github.com/jeffreyrobeson/Kaggle-MiniMaxH3`（12-01/02 实测）：1.5 用 `max_raw_t=1.0`、`final_step_size_scale=0.5`，DWD 加自蒸馏减闪烁但更挑提示词、仅 FL2VA、DWD INT8 ConvRot 仅供 ComfyUI；Kaggle T4×2 同提示词 608×352/124 帧四方：D(pi-H3 2步 DWD) **255.1s** 最快但亮度 42.1/清晰度 2.81，A(33B turbo8) 706.4s 最亮最稳，C(17B FewStep Ref2VA) 530.3s 均衡，B(17B 剪枝 50 步) 2867.74s 最锐最慢；D 首版首尾 3 帧涂鸦、重跑修复，图生视频 300.1s 通过。
- **K815 ★ 社区加速/LoRA 实测（非 vpipe 通路，仅生态记录）**：`https://nitter.cf/superfang119/article/2131358353045832143`（12-11，ComfyUI-Mie-Tela v0.5.19 18 组同 seed 20261210 控制变量）：`MieTelaAddLoRA` 的 `apply_mode` 由默认 `branch` 改 `fold`，1344×768/124 帧显存 39.60→23.78 GiB（−15.82）、DiT 44.24→38.24s（+13.6%）、锐度 161.4→175.3；6gb 档峰值 5.78 GiB vs 25.7 GiB 满血 PSNR 27.90 dB / SSIM 0.839；shift 12/3。另 `https://blog.csdn.net/weixin_42602368/article/details/172101364` 记 T8 双时钟采样器/BlockCache/MoBack 与 Turbo 8步/PDD 8步耗时对照；`https://www.modelscope.cn/posts/440639`（12-17）记 W7900D 48GB 上 768×1344/124 帧 18 步 49 分钟。
- **冲突核查**：本轮 8 条生态/上游知识**与本机报告第 13–17 节及 R102–R105 结论无量化冲突**；K810/K812 分别印证 K803 与 SOP 8.4/P4；K811 的 FastH3/DMAD shift 属 ComfyUI 适配器口径，不改动本机「FL2VA 768p=6.0 / Ref2VA 768p=12.0」实测表。

### 9）★★★ 2026-12-27 R107 补偿槽：P175 `beat-track` 结案 + sd.cpp VAE tile RoPE 定性 + 端侧/音频新件（K817–K826）

> 全部条目均附 URL + 日期 + 是否与本机实测冲突；本轮主仓 HEAD `b1b27b5b` / release `v0.1.130` / 21 issue / star 319 / fork 32 与 R106 逐项持平，`silent_slot_check` = NORMAL（SILENT_SLOTS=2），卫星源新件（sd.cpp #2755/#2728/#2764、LightX2V #1901/#1900）⇒ 强制不降级。

- **K817 ★★★ 实验 P175 结案（build 130 `beat-track` 实跑通过）**：`https://raw.githubusercontent.com/tgo-app-dev/vpipe/b1b27b5b/docs/BEAT-TRACK.md` + `.../docs/pipelines/beat-track.vpipeline`；本机 2026-12-27 R107 三臂实跑（`pipelines/r107-p175-beat-*.vpipeline`、`report/snapshots/r107/p175-beat-track-verdict.json`）。确定性 120 BPM / 30 s / 22050 Hz 立体声点击串（无 RNG，等价固定 seed 107）：`stream` 58 beats / 117.453835 bpm / 27 ms；`whole` 57 beats / 117.453835 bpm / 17 ms；`stream + bpm=120` 58 beats / **120.000000 bpm** / 14 ms。三臂节拍间隔均值 0.500058–0.500247 s（真值 0.500 s），对 0.5k 网格平均误差 20.29 ms、最大 31.11 ms（hop=512 = 23.22 ms 量化）；`stream` vs `bpm120` 节拍时刻逐值相同（`a==c`），`stream` 重跑 JSONL sha256 逐字节相同（`6ac30173e7…`）。**默认 117.45 bpm 是 librosa `start_bpm=120`/`tightness=100` 先验对 120 BPM 脉冲串的 −2.12% 偏差，显式 `bpm=120` 只改 tempo 字段不改节拍时刻**。**零模型、零下载、CPU stage，P175 关闭。**
- **K818 ★★★ sd.cpp #2755 + #2310 修正诊断（印证 K533/K554 护栏）**：`https://github.com/leejet/stable-diffusion.cpp/issues/2755`（2026-12-26 21:45Z，open，docs-only）、`.../issues/2310`（2026-11-09/10，open）。原始（非 Sol）MiniMax-H3 VAE decoder 的 RoPE 位置按 tile 归一化 `(2*(i+0.5)/N - 1)*2*pi`（`minimax_h3_vae.hpp#L812-L815`，diffusers 同构），发布配置为 **256 px tile（N=16）**；任何其它 N（更大或更小）都改变 token 间距，在 16×16 px patch 边界出网格。**#2310 纠正原报告：VAE flash attention 与网格无关**（同 480×272 tile FA on/off 网格 x2.18/y1.15 vs x2.15/y1.14，PSNR 49.6 dB）；同组实测（960×544/22f/Q8_0/seed 1234）：128 px 2.64/2.86、256 px 1.25/1.15、384 px 1.66/1.38、480×272 2.18/1.15、512 px 2.43/2.41、全帧 3.08/2.67。**OOM 重试会把 H3 tile 从 256 折半到 128 px（`backend_fit.cpp#L510-L526`）且无质量告警**；#2755 决定只写文档推荐 256×256 默认、不改运行时。⇒ 与本机 K533/K554「VAE decode tile 不得 < 256 px」护栏一致，并补「>256 px 与全帧同样出网格、FA 无罪、OOM 重试静默降质」三条。
- **K819 ★★ sd.cpp 新 H3 PR 两件**：`https://github.com/leejet/stable-diffusion.cpp/issues/2728`（2026-12-25，open）第二条 CUDA stream 重叠 Audio VAE 与 Video VAE 解码（bit-exact，`SD_PARALLEL_AUDIO=0` 可关；RTX PRO 6000 Blackwell 上 5 s 片 1.31 s / 10 s 片 2.48 s，省 ~1.2 / ~2.1 s；叠加 fused BigVGAN 37.3 ms 后净音轨解码 ~1 ms）；`.../issues/2764`（2026-12-27 07:34Z，open）LiteCa 低秩门控分解 + Taylor 外推 + TTC 缓存，支持 MiniMax-H3，`--sampling-method euler --cache-mode liteca`、`--cache-option "rank=1,warmup=3,interval=6,order=2,ttc=1,fp16=1"`。均非 vpipe 通路，仅上游口径参照。
- **K820 ★★★ Looped-H3 v2.1（ModelsLab/MStudio，2026-12-25，待复现）**：`https://alfw.ai/article/looped-h3-clean-audio-slower-than-4step`、`https://huggingface.co/ModelsLab/MiniMax-H3-Looped`、`https://github.com/ModelsLab/MiniMax-H3-Looped`。单仓打包 Singularity V3(INT8) + pi-H3 1.5 steps 2–3 对齐权重 + 87 MB BF16 `LoopedH3V2Adapter` + 双 VAE + Qwen3-VL；steps 0–1 将 DiT blocks 22–37 循环 3 次（**82 有效层**，作者称不增基座显存），steps 2–3 冻结 pi-H3；视频完成后冻结画面、**仅倒带音频重跑 11 步**（约 4.3 s 开销）以压低静音底噪/幻听。作者表（单 B200，1344×768/124 帧/5.17 s）：Looped-H3 **27.9 s** vs 28 步 teacher 90.0 s（3.2×）vs 4 步 pi-H3 1.5 **18.0 s（慢 55%）**；公开集静音底 p10 **−47.3 dB**（teacher −47.3 / pi-H3 −29.3），hard 集 −53.5 dB；Whisper small.en 静音片平均幻听词 **0.75** vs teacher/pi-H3 **4.75**；语音通过 6/6 公开 + 6/8 hard（样本仅 14 条）；视觉 14 例 LPIPS 0.1590 vs pi-H3 0.2271，Early-Blend 首帧锁 SSIM 0.853。**无独立复现、无消费级 GPU 数据，只作生态记录。**
- **K821 ★★ H3 Temporal Upscaler 4x V3（2026-12-22，待复现）**：`https://comfyui-wiki.com/en/news/2026-12-22-h3-temporal-upscaler-v3`、`https://github.com/HyRo34/Minimax-H3-Temporal-Latent-Upscaler`。节点包 v3.0.0 替代 V2，件 `minimax_h3_temporal_upscaler_4x_desmear_v3_bf16.safetensors`（692 MB）；`MotionWarpTemporalResampler` 预测逐像素偏移、对齐 40–120 px 帧间跳变；桥层改 fp32 归一化 + windowed 3D attention 覆盖 ±64 px 拖影；新增 9:16 / 1:1 训练与奇数 latent 直通；`distilled_1step_desmear` 把 Pass-2 压至 5 s 480p 约 34–40 s；纯 PyTorch 无编译扩展。作者自测 DiT velocity error −12.9%（Hybrid-DMAD 竖屏探针）/ −15.4%（原生 H3），5/5 旧探针 + 12/16 OOD 探针胜 V2。与 R100 K783 仅记「V3 名称」相比，为**首次量化细节**。
- **K822 ★★ pi-H3 1.5 消费级卡独立实测 + WorldFoundry 契约**：`https://codebreakers.site/item/workflow-pi_h3_1_5_4step_16gb`（RTX 4060 Ti 16 GB / ComfyUI 0.46.4 / ComfyUI-piFlow@f259c78，1280×704/107f/4.46s，seed 101，3 prompt）：**4 步 6.8 min/片**（7.0/7.4/5.9，含冷加载）vs 50 步 41.5 min（**6.1×**）；**2 步 5.3 min（7.8×）**但仅省 87 s 且出现半透明滑板/脸部变形/窗在错侧 ⇒ 推荐 4 步；峰值 VRAM 4 步 ~14.5 GB / 2 步 ~14.5–14.6 GB；Whisper 50/4/2 步台词均逐字可辨。`https://openenvision.org/WorldFoundry/docs/guides/supported-models/pi-h3`：四适配器契约 `4step-dwd` 默认 / `2step-dwd` / `4step` / `2step`，H200 上 `multimodalart/MiniMax-H3-Pruned` + `Lakonik/pi-H3` 1376×768/124f 端到端验证，17n+5 + 32 px 网格；DWD 仅跳生成期视频 VAE 解码，关键帧编码仍需 VAE encoder；BF16 集成未接 FP8 W8A8 / Sol。
- **K823 ★★ Apple Silicon / MPS 报错矩阵与 16 GB M4 实测**：`https://musetta.ai/blog/minimax-h3-comfyui-errors-fix`（2026-11 检索，12-27 实读）+ `https://aifilmhq.com/entry/minimax-h3-ltx-2-5-comfyui-16gb-mac-mini-m4-workflows`。ComfyUI **v0.35.0（2026-09-09，PR 16130 合并于 09-07）**修复 MPS `aten::_int_mm`（issue 16127，Desktop 0.34.5 + 48 GB Mac，int8 tensorwise 调用 MPS 缺失算子 → 回退全精度，旧版 `PYTORCH_ENABLE_MPS_FALLBACK=1`）；**issue 15315 黑视频 + `Input contains (near) NaN/+-Inf`（M4 Max，无合并修复）**仅变通：去 `--force-fp16`、用 bf16 模型、`--disable-dynamic-vram`；另 `time_shift_slope`（15378，Spectrum 节点 ≥v0.1.6）、`NestedTensor`（15274，v0.32.0+）、`HostBuffer.read_file_slice`（15255，open）、sm_120 SageAttention 噪声（15263，>~151k tokens）。AI WITH JS DEV 在 **16 GB Mac mini M4 / ComfyUI 0.47.5 / MPS** 上：22B 蒸馏 GGUF Q4 + **不量化原版 Video/Audio VAE** + **prompt 编码后立刻卸载 Gemma INT8 文本编码器**，峰值内存 **18.6→13.8 GB** 并消除黑帧，6 s 740×480 分片+空间放大约 14 min。与本机 vpipe 原生 Metal 路径不同，但「文本编码器常驻是统一内存峰值大头」与本机 P172 / R106 K808 内存面同族。
- **K824 ★ 托管 H3 API 规格/价格更新（非本地面）**：`https://apixo.ai/docs/zh/changelog`（12-16 / 12-17 / 12-24）：H3 新增 480p/512p/1080p（4–30 s，$0.06/$0.08/$0.12 per s），768p 4–30 s、2k 4–15 s；**H3 LoRA 480p/768p 4–30 s、1080p/2k 4–15 s**；参考模式仍 9 图/3 视频/3 音频；`context_ir_enabled` 提示词增强 +$0.01/s。本地开源权重仍限 768p / 4–15 s / 17n+5，无冲突。
- **K825 ★ 12-22~12-26 社区二创增量（仅生态记录）**：`https://aifilmhq.com/`、`https://www.airadar.tv/zh/ai-radar/zz-radar-minimax-h3-2026-12-22-pm`、`https://tensorjournal.com/en/news/video-vae-comfyui-node-release`。① Alissonerdx `Minimax-H3-ComfyUI` 12-26 增 LMS v1.0 Repair（快速运动二遍修复）与 Motion Transfer v2.0（ref2va strength 1.0 + Pika 6 步 turbo LoRA、CFG 1）；② NQL Cinematrix-H3 fl2va Directors Cut Engine v1.0（55% INT8 + 45% BF16 主干融 3 LoRA，INT8 19,723,389 KB / BF16 39,280,208 KB，建议 CFG 3.5–5.0、video shift 5.0 / audio shift 3.0）；③ CrispVAE v0.3.0 节点 + INT8 全合一 2.23 GiB（RTX 5090 速览 5 s 2.08 s / 15 s 6.02 s vs 原版 INT8 15.03 s，INT8 vs PyTorch BF16 55.4–56.6 dB PSNR；**stock Load VAE 可编码但静默丢 anchor/detail 头解码**）；④ h3-ncnn-vulkan（nihui）、MiniMax H3 Accelerator（MIT，12-15/16）、TaoMate-RefVSR（12-10/15）、MiniMax H3 LoRA 新工作流。均非本机 build 130 读侧。
- **K826 ★ 上游状态复核（静默槽第 2 次）**：`gh api repos/tgo-app-dev/vpipe` + `commits` + `releases` + `compare` + `issues` + `pulls`、`users/tgo-app-dev/repos`、`git ls-remote leejet/stable-diffusion.cpp`、`ModelTC/LightX2V`、ModelScope files API（2026-12-27 22:12–22:20 实读）：主仓 HEAD `b1b27b5b`（`pushed_at 2026-12-24T18:21:45Z`）、release `v0.1.130`、compare ahead_by 5、open PR 0、issue 21（集合与 R106 逐项同）、star 319 / fork 32 全持平 ⇒ `silent_slot_check` NORMAL（SILENT_SLOTS=2）；卫星 sd.cpp master 仍 `f8259ead`（但 `pushed_at 12:35:06Z` 后开新 PR #2764/#2755 等）、LightX2V HEAD `f6682c13` 但新 PR #1901/#1900、ModelScope 31 files / 75,804,462,395 B 零变化、ComfyUI 12-25/27 三条提交均非 H3；`hf-mirror.com/api/models?search=MiniMax-H3` 再次返回非 JSON（SOP 14.10 复现 ⇒ HF 侧不作结论）。
- **冲突核查**：K817–K826 与本机报告第 13–17 节及 R102–R106 **无量化冲突**；K818 印证 K533/K554 并补「>256 px 也出网格 / OOM 重试静默折半」，K823 的 ComfyUI MPS 黑帧属外部框架、不推翻本机 vpipe 原生 Metal 路径结论，K824 的托管 30 s 规格不改变本机 768p/17n+5 口径。
- **K841–K844 ★ R110（2026-12-29 01:00）主仓同签名 + LightX2V 推进 + P172 前置判据**：主仓 HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 321 / fork 32 / open issue 22 / open PR 0 / compare ahead_by 5 全持平 R108/R109，`silent_slot_check`=NORMAL/SILENT_SLOTS=1。**LightX2V HEAD `f6682c13`→`ddc71f14`（12-28，star 3122）**：`9beb7abe` MAGI-2 推理+多平台部署(#1913，5090/H100/ascend/biren/hygon/metax/mlu590/musa 全套 config + Docker)，但 **MAGI-2 早在本机 dylib（`grep -c magi2` 有命中）⇒ 非本机新能力**；H3 相关 open PR `#1888`「minimax_h3 video VAE FFN down proj (8192→2048) RDNA4 ROCm7.2.4 半速修复」仅 RDNA4、Apple 无对应；新 PR #1907/#1901/#1885/#1881。sd.cpp 仍 `400a5305`、ModelScope 第 29 静默槽（31 files / 75,804,462,395 B / LastUpdated 2026-11-24）。**P172 判据纠正**：本地 `~/splash-models/Qwen4-oQ3e`（软链→`~/.omlx/...Qwen4-35B-A3B-Uncensored-oQ3e-mtp`）**29 GB**、safetensors `__metadata__.format=mlx`、`config.quantization` 基档 `bits:3/group64/affine`（ngram 子张量 756 例外 `bits:4/group32`）⇒ **MLX 3-bit uncensored**，而 vpipe `--list-models`(222) 的 Qwen4 只注册 bf16 / `mlx-community/Qwen4-35B-A3B-4bit` / unsloth+AtomicChat GGUF，**无 3-bit / 无 oQ3e** ⇒「零额外下载对照」不成立，须下 mlx-community 4-bit ~17 GB。来源：`api.github.com` tgo-app-dev/LightX2V、`report/snapshots/r110/p172-format-probe.json`、`vpipe --list-models`（2026-12-29 实读）。与第 13–17 节无冲突。

- **K845–K855 ★ R111（2026-12-29 03:00 补偿槽）深度双语检索 + P170 H3-Dials 结案**：
  - **K845 ★★★ P170 实跑结案**：`MATLOWAI/H3-Dials` 的 `h3_impact_frame.safetensors`（14,152 B，SHA256 `3e5b1146…c3fc2`）经 `dial_dir`+`dials` 接入 build 130；base / base-repeat **framemd5 逐位同**（噪声底 0），constant 4.5 vs base **SSIM_Y 0.130971 / PSNR_Y 7.98411 dB**（全段墨线化），curve 4.5（0.5 s 脉冲）vs base **0.350287 / 14.123332 dB**（谷值帧 12–17，耗时 2 m 04 s = base 1.75×）。曲线 M=0 段仍非逐位无 dial、`audio:"protect"` 不保 audio md5。证据 `report/snapshots/r111/p170-dials-verdict.json`。
  - **K846 ★★ 主仓第 4 槽同签名**：`b1b27b5b` / `v0.1.130`(tag `395c86f5`) / star 321 / fork 32 / issue 22 / PR 0 / compare ahead_by 5 全持平 R108–R110；`silent_slot_check`=NORMAL / SILENT_SLOTS=2；`valtz` star 149（12-24 push，非本轮新件）。来源 `api.github.com/repos/tgo-app-dev/vpipe`（2026-12-29 实读）。
  - **K847 ★★ ComfyUI 12-28 三提交 + v0.50.0 ForecastCache 证据等级**：HEAD `798b234e`→`f0c5e28f`（`f62c5509` Google Nano Banana→Comfy Router / `b893c895` ImageFlip masks / `f0c5e28f` Hy3D 3D Part GLB + Polygen Mesh 3.0，全非 H3）；v0.50.0（12-23 23:44Z）ForecastCache（#18626）默认 `reuse_threshold 0.2 / start_percent 0.15 / end_percent 0.9 / max_skip 2`、音视频分拟合，1.92× 仅作者单次自测（50 步 24 预测、6.8 GB VRAM @864×1184、8 GB 笔电）；H3 stills 整行 tile 批处理解码；quantized GEMM 仅 AMD HIP/ROCm（NVIDIA 无可观加速）；`/api` 弃用警告。来源 `https://alfw.ai/article/comfyui-050-forecastcache-h3-faster-no-benchmark`（12-24）+ `api.github.com/.../ComfyUI/commits`（12-29）。
  - **K848 ★★ vLLM-Omni / SGLang 12-28 MAGI-2 服务化**：vLLM-Omni `060778d5`(#13233 serving recipes+Preview guides)/`6f274b45`(#13234 prompt writing & caption validation skill)/`aef1b7a0`(#13236)/`13e5d6a9`(#13238 NPU BF16-only DLO cache，draft 待 `Magi2BasePipeline`)；SGLang `c50c3a8b`(#62569 MAGI-2 deployment recipes)/`dcc4eff4`(#62575 single-GPU BF16)。与 LightX2V #1913（R110 K842）同日集中落地，但 MAGI-2 早在本机 dylib（K678/K842）⇒ 非本机新能力。
  - **K849 ★ Spark-H3 12-28 安全收紧**：`fa30ffca`（12-28 03:50Z）`fix(comfyui): remove benchmark nodes with unrestricted file paths`；`e1d4eaff` 已见 R109 K835。本机无 ComfyUI 节点面。
  - **K850 ★★ Grawwww 4 步 LoRA + Model Sparse Attention 实测**：`https://thereelstack.com/lab/minimax-h3-comfyui-493-to-62-seconds-sparse-attention`（12-25）：RTX 4090、1344×768、5.9 s 中位 **493→62 s**，限位模拟 16 GB→72 s / 8 GB→88 s；配置 LightX2V 4 步 LoRA v1.0（v1.3 快手严重崩坏）+ ComfyUI `Model Sparse Attention` `spark-attn` keep 20%、video shift 6 / audio shift 3、ComfyUI ≥0.48、5 文件 ~42 GB、MIT 工作流；快手动会糊，关键镜头 20 步 + sparse ~3 min；无 Mac/AMD 数据。
  - **K851 ★★ ai-muninn 12-23 六轮 H3 武打 LoRA 实测**：`https://ai-muninn.com/zh-TW/blog/h3-community-lora-fight-rtx5090`：RTX 5090 / tela v0.5.26 / Ref2VA pruned INT8；第 1 轮 euler 14 步 + Spark 开 + 三件组 60.07 s（864×480，VRAM 23 GB）多格糊；第 2 轮换作者采样设定 res_multistep + 12 步 knots 两段（9+3）+ turbo 4 步 LoRA 0.7/0.2、CFG 1、960×544/243 帧 → ~100 s 清晰；第 4 轮加 `h3_impact_frame` dial 1.0（与 K845 同款）；白模关键格位置全对但太僵被否；Civitai 401 须 token + 浏览器 UA。**印证 K845**：社区把该 dial 配 turbo 4 步用 1.0，本轮 4.5 属 README 极端档。
  - **K852 ★ 12-23~12-27 社区 LoRA / 工作流 / pi-H3 增量**：① AlphaSignal 12-26 两款动画风格 LoRA（rank 12、仅注意力层、覆盖 50 块、MIT，含标准/无缝循环/Gemini 提示工作流）；② AI 雷达 12-25 KinetiX League Cinematic Style V1.0（12-24 22:30，0.55–0.75 日常 / 0.85–1.00 浓，无触发词，配 turbo_6step 1.0）+ Comfy Draftsman MCP H3 样例 + hdean 四段 ref2va+latent upscaler+Join（0.8mp→1.5×）；12-26 MMH3 Showrunner V2.0 + Character Sheet & RefMod；③ RunComfy 12-23 校验 `minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors` 1,956,193,000 B / SHA256 `6a56f41a…1ae928c5a`，配音弱建议 12 步 0.8；④ ComfyUI-Wiki 12-02 pi-H3 1.5 RTX 3090 2 步 DWD INT8 ConvRot 表（864×480: 14.6/36.4/73.2 s，1344×768: 34.6/80.6/147.7 s @5/10/15 s；Sol-Attn INT8 明显降质；无 Ref2VA）；⑤ ModelScope `Alissonerdx/Minimax-H3-ComfyUI` 26.98 GB / 12.80B LoRA 收藏（12-24）含 TARA-H3 时间对齐参考注意力技术报告 v0.1.2（实验性）。
  - **K853 ★★★ P172 体积再纠正**：ModelScope `mlx-community/Qwen4-35B-A3B-4bit` 20 文件 **32,179,116,329 B = 29.97 GiB**，非 R110 估的 ~17 GB ⇒ > 24 GB RAM 且下完剩 ~18 GiB，P172 判前置阻塞。
  - **K854 ★ 卫星零变化**：sd.cpp HEAD `400a5305`、LightX2V `ddc71f14`、ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 30 静默槽）、HF `Lakonik/pi-H3` tree API 取空。
  - **K855 ★★★ TAE-H3 Apple Silicon 定量对照**：`https://github.com/Yaegaki1Erika/FastVideo/blob/main/docs/inference/mlx_taeh3.md`，M4 Max 36 GB / MLX 0.32.2 FP32，37 latent→124 RGB @832×480：full H3 VAE **107.90 s / 11.03 GiB** vs TAEH3 **1.44 s / 3.62 GiB**（≈75×，仅解码段），PSNR vs full VAE **29.86 dB**、细纹理变软；22.7 MB temporal `taeh3.safetensors`（`5n+2`→`17n+5`，NCTHW 归一化 latent 不套 full VAE 反归一化）；`--fast`+TAEH3 205.47 s（832×480，73→124 帧 + RIFE）。预览专用、非无损。
  - **冲突核查**：K845–K855 与第 13–17 节及 R102–R110 无量化冲突；K853 修正 R110 K844 的体积估算，K847 为 K771 的证据等级细化。

### K856–K861 ★ R112（2026-12-29 18:42 手动触发 01:00 主槽，深度双语检索）

  - **K856 ★★★ P172 前置判据实跑（零下载、4.1 s 定案）**：build 130 `text-chat` 直挂本地 oQ3e 3-bit 权重被硬拒——`[WARN] [qwen] layer 2: ... routed experts 3/3/3-bit, groups 64/64/64 (this build takes 4, 5, 6 or 8 bits at group 32 or 64, gate and up alike, one group) -- model not loaded`；`resource-plan: 29426 MB of model weights`；进程 exit 0 但 `Error reported; skipping process, entering drain` ⇒ 用户 13:43 拍板的「本地权重零下载双引擎」不成立。来源 `logs/r112/p172-vpipe-load.log`、`report/snapshots/r112/p172-local-oq3e-verdict.json`（2026-12-29 实跑）。
  - **K857 ★★★ P172 替代档体积核算**：ModelScope `unsloth/Qwen4-35B-A3B-GGUF` 的 `Qwen4-35B-A3B-UD-Q4_K_M-0000{1,2}-of-00002.gguf` = 23,664,328,800 + 11,520,258,240 = **35,184,587,040 B = 32.76 GiB**（另 `dflash-Qwen4-35B-A3B-Q4_K_M.gguf` 240,357,440 B）；`mlx-community/Qwen4-35B-A3B-4bit` **32,179,116,329 B = 29.97 GiB**（20 文件，印证 K853）；当前磁盘 48 GiB，下完余 ~15.2 GiB 恰触红线 ⇒ R+1 须先清盘 ≥5 GiB。来源 `https://modelscope.cn/api/v1/models/{unsloth/Qwen4-35B-A3B-GGUF,mlx-community/Qwen4-35B-A3B-4bit}/repo/files`（2026-12-29 实读）。
  - **K858 ★★ 卫星源 12-29 真实推进（强制不降级主因）**：LightX2V HEAD `ddc71f14`→**`5b5d8f83`**（`5b5d8f83` XPU fused SiLU-Mul/AdaLN #1857 合并、`0d43d190` MAGI-2 Ascend NPU W8A8 + RainFusion #1917 合并、`23a489cc` perf tools #1918 合并；新开 #1881/#1866/#1862 Triton/XPU 泛化 PR）；SGLang `74f837ad` 合并 `[Feat] diffusion/model: support MAGI-2`（#62561，12-29 10:27Z；印证 K848）；ComfyUI `cf82f2ac`（#18719）、frontend `87fd7546`、vllm-omni `e8e6c1dd` 均 12-28/29 新提交。来源 GitHub commits/pulls API（2026-12-29 实读）。**全非本机 dylib 新能力，无冲突**。
  - **K859 ★★ 12-28 社区 DWD / 1088p / 加速 LoRA 新件（二手源均标「待复现」）**：① `ModelsLab/MiniMax-H3-Native1088p-DWD`（12-28 发布，HF 0 下载 / 2 likes）：Ref2VA rank-32 1088p LoRA（50 块，FP32 scale 0.40 合并）+ 589M `Ref2VA-DWD` 解码器（源自 Lakonik pi-H3 抗闪烁），宣称 held-out PSNR 33.59 dB / LPIPS 0.0131、B200 5s 23.3–25.1 s、VRAM 省 ~5.2 GB，**无独立复现/无样片**；② `Relic-Studios/DWD-UltraFrame`（3 步 1920×1088、20.11B backbone + Qwen3-VL 25.75B，FP16 135 GB / FP8 89.2 GB ⇒ 本机不可行）；③ speedMODE 8 Step Turbo v3.6（anyMODE 12-28 03:29，强度 1.0–1.25、8 步 CFG 1.0、res_multistep/simple、`shift_video 6.0 / shift_audio 3.0`、fl2va pruned int8/bf16 底模；**与本机 FL2VA 768p 6.0 一致**）；④ Bravikron H3 Director 0.9.0 beta（12-27 21:07，RTX 5060 Ti 16GB 5s 纯文 155 s，39 GB 模型）；⑤ Compshare 镜像 v1.64/1.65（12-28，H3-Latent3D 放大双采 + SelfLift + 30+ 文戏武戏 LoRA + ComfyUI v0.50.0）。来源 `https://www.airadar.tv/zh/ai-radar/zz-radar-minimax-h3-2026-12-28-am`、`https://alfw.ai/article/modelslab-h3-native-1088p-verified-claims-zero-downloads`、`https://doesitrun.ai/models/dwd-ultraframe`、`https://www.compshare.cn/images/sFGeYcAb1xr7`。
  - **K860 ★ 主仓与基础卫星静默快照（有时效）**：主仓 `pushed_at 2026-12-24T18:21:45Z`、HEAD `b1b27b5b`、release `v0.1.130`(tag `395c86f5`，第 19 静默日)、star 321 / fork 32 / open issue 22 / open PR 0；sd.cpp HEAD `400a5305`（release `master-1352-400a530`，12-27）；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / **75,804,462,395 B**（第 31 静默槽）；HF API 仍非 JSON（按 SOP 14.10 不作结论）；`kabatin/vpipe-api` pushed 11-10 / star 0。来源 GitHub + ModelScope API（2026-12-29 实读）。
  - **K861 ★ `silent_slot_check.sh` 参数口径坑**：第三参须传 tag SHA `395c86f5`，传 `v0.1.130` 会重置签名与 `silent_slots`（本轮误触后复位）。
  - **K862 ★★ Splash :8001 `--language-only --max-memory 20G` 终验失败（2026-12-29 19:05）**：卸载 oMLX Qwen4 后按用户指定参数启 `local/qwen4`（权重 1.0–1.2 s 载入、hard budget 20480 MiB / fixed runtime 17570.94 MiB / 计划 deficit 0），warmup 反复重试后报 `maximum_prefill threw: not enough free memory to start (2012 MiB reclaimable, 2048 MiB protected for macOS, system pressure normal)` 并停止。来源 `/tmp/splash-8001.log`、`report/snapshots/r112/p172-final-verdict.json`。
  - **K863 ★★ oMLX :8000 直启本地 oQ3e 通过（2026-12-29 19:04）**：`Qwen4-35B-A3B-Uncensored-oQ3e-mtp`，固定提示+nonce `63d30e2fcd`、`temperature=0`、`max_tokens=64`，精确输出 `R113P172OMLX`；`model_load_duration=6.57 s` / `server TTFT=0.44 s` / `generation_tokens_per_second=76.42 tok/s` / 57 completions（45 reasoning）/ `finish_reason=stop`。来源 `report/snapshots/r112/p172-omlx-serving.json`。
  - **P216 / P172 结案（2026-12-29 19:03 用户指令）**：不得下载 UD-Q4_K_M 32.76 GiB ⇒ P216 撤销 GGUF 路线结案；三路终验（A vpipe 3-bit 硬拒 K856 / B Splash 20G prefill OOM K862 / C oMLX 通过 K863）⇒ 双引擎对照无合法实现，P172 结案不再轮询，仅 build ≥131 或用户新授权触发。
  - **冲突核查**：K856–K863 与第 13–17 节及 R102–R111 无量化冲突；K856 推翻 2026-12-29 13:43「本地 oQ3e 零下载直挂」前提，K857 为 K853 提供 GGUF 替代档体积但**按 19:03 指令不再执行下载**，K859 的 shift 6.0/3.0 印证本机 FL2VA 768p 6.0。

### K864–K871 ★ R113（2026-12-29 20:37 补偿槽 · 手动触发，深度双语检索 + P217 零生成判据）

  - **K864 ★★★ P217 结案（dylib 读侧零生成判据）**：`libvpipe.0.dylib`（80,414,400 B / SHA256 `cd73ba6de...c6fe0c8`）中 `Ref2VA-DWD`、`native1088`、`ModelsLab` 命中 **0**；10 个 `1088` 命中全为 GEMM `k=1088`、TaoMate-H3 1088 short edge 校验、1080p refiner 到 1920×1088 ⇒ **不下载 ModelsLab/MiniMax-H3-Native1088p-DWD 1.7 GB**，二手 PSNR 33.59 dB 不采信，P217 关闭。来源 `report/snapshots/r113/p217-dylib-dwd-scan.json`（2026-12-29 实跑）。
  - **K865 ★★★ build 130 原生 pi-H3 DWD 全量读侧（新登记 P218）**：29 条 DWD 串含 `Lakonik/pi-H3-{1.5-,}{2,4}step-dwd`、`minimax-h3-dwd-head`、`dwd_pixel_refiner.*`、`VaeDecodeStage::planned_dwd_head`；**只支持 FL2VA pruned DiT，明确拒绝 INT8 ConvRot 副本**（须用 diffusers 拼写的全精度 `pi_h3_<N>step[_dwd]_adapter/`）。ModelScope `Lakonik/pi-H3` 仅 4×2,192,176,240 B INT8 ConvRot 文件（17 entries / 8,768,733,796 B）；HF API 仍返回空（SOP 14.10，不作结论）。来源同上 + `https://modelscope.cn/api/v1/models/Lakonik/pi-H3/repo/files`（2026-12-29 实读）。
  - **K866 ★★ 主仓与卫星静默快照（star 变化解除静默）**：`tgo-app-dev/vpipe` star **321→322**、`valtz` 149→**150**，HEAD `b1b27b5b` / `pushed_at 2026-12-24T18:21:45Z` / release `v0.1.130`(tag `395c86f5`) / fork 32 / open issue 22 / open PR 0 均不变 ⇒ 签名 `b1b27b5b|395c86f5|322`，`silent_slot_check` = **NORMAL / SILENT_SLOTS=1**；sd.cpp `400a5305`、LightX2V `5b5d8f83`、ComfyUI `cf82f2ac`、Spark-H3 `fa30ffca`、ModelScope Turbo 31 files / 75,804,462,395 B（第 32 静默槽）。来源 GitHub REST + ModelScope files API（2026-12-29 实读）。
  - **K867 ★★ SGLang / vLLM-Omni 12-29 新件**：SGLang `18a0a6e4`（PR #62758 merged 11:58Z）MAGI-2 Base TP/4-bit expert cookbook（SP4 / TP2×SP2 / TP4×EP4、NVFP4、单卡 GPTQ INT4、H200/B300/RTX PRO 6000），vllm-omni `092f0f1a`（#12870）diffusion 多 rank grouped chunk 协调与失败请求状态回收。MAGI-2 早已在本机 dylib（K678）⇒ 非本机新能力。来源 `api.github.com/repos/{sgl-project/sglang/pulls/62758,vllm-project/vllm-omni/commits/092f0f1a}`。
  - **K868 ★★ CSDN surfirst M5 32 GiB VPIPE v0.1.130 端到端 8-bit 实测（2026-12-21 发布 / 12-28 更新）**：`Comfy-Org/MiniMax-H3` 四权重 **123.60 GB** + `MiniMax/MiniMax-H3` 两 tokenizer；`model-register` + `model-quantize` **5m13s**，开工留 ≥200 GB 盘，`model-remove` 清原始权重回收 ~118 GB；`VPIPE_H3_STREAM=1` 分块权重读取；832×480 FL2VA 6 步 Turbo 124f **8m06s** / 243f **22m12s** / 362f **42m05s**，15s 峰值 ~25 GiB；Ref2VA 加装 +**66.28 GB**（建议 115–120 GB，清后额外 ~35 GB）；704×512 ~15s Ref2VA 8 步 **70m04s** vs 4 步 **38m01s**（−46%），但 13s 快速转身时 4 步轮廓毛发糊 ⇒ 成片留 8 步；两套 Turbo 适配器不可混用。本机 24 GB / 46 GiB 不可复现 15s 档，仅作 Apple Silicon 尺度参照。来源 `https://blog.csdn.net/surfirst/article/details/172834992`。
  - **K869 ★★ pi-H3 1.0 与 1.5 工作流/适配器不兼容（pixelaigc README 12-10，12-29 检索）**：1.0 调度 `max_raw_t` 0.93(2步)/0.96(4步)、`final_step_size_scale` 0.6、未暴露 seed；1.5 两档统一 `max_raw_t=1.0` + `final_step_size_scale=0.5`、新增 `noise_seed`、必须用 MiniMax H3 官方详细提示词；两代共用底模但 Adapter 不通用；两版 video shift 12 / audio shift 3 一致（印证 K822/K852）；内置 Sol-Attn 明显降质，画质宜 Spark-Attn 或 Dense。来源 `https://github.com/pixelaigc/ComfyUI-MiniMax-H3-pi-H3-Workflow`（经 githot 索引实读）。
  - **K870 ★ spicyapi H3 LoRA 初评（二手，待复现）**：12-29 计分 Spicy Index **79.6** / Freedom Score **98.3**（6/6 probe、60 records），但仅覆盖 3/5 维度、9 月盲测 68.7（Wan 3.0 70.9）、$0.50/5s；结论样本多为「no LoRA loaded · text only」，不代表本地 LoRA 能力。来源 `https://spicyapi.ai/reviews/minimax-h3-lora/report`。
  - **K871 ★★★ wittech/mmh3 pi-H3 DWD 定量基准（P218 异机锚点，待本机复现）**：DWD = 末步目标视频行经自身 LayerNorm + time modulation → 16 px patch 网格 → 8 Sol 块（交替移位窗口），每 5 latent 块 17 帧 + 2 latent 尾 5 帧；首/尾帧条件仍用 video VAE encoder、audio 仍用 audio VAE decoder；可跑单台 CUDA 或 Metal（`a1debcac` 11-22 加 Metal DWD）。DGX Spark 1344×768/124f/seed 1：VAE 2 步 INT8 输出段 15.6–15.7 s / 总 50.43–50.96 s vs DWD 2 步 INT8 3.0–3.1 s / 38.19–38.44 s、NVFP4 3.3 s / 34.28–34.49 s、DWD 4 步 INT8 3.0 s / 64.51 s；**Metal M6 24 GB / 672×384 / 73f / 2 步：DWD 61.8 / 54.5 s（输出段 2.1 s）vs PDMD 107.3 / 65.9 s（输出段 11.1–11.6 s，首跑 swap +~7.5 GiB）**；CUDA refiner vs LakonLab FP32 参考 PSNR **80.66 dB（FP16）/ 52.49 dB（INT8 ConvRot）**。来源 `https://github.com/wittech/mmh3/blob/master/docs/pih3.md`（12-29 实读）。
  - **冲突核查**：K864–K871 与第 13–17 节及 R102–R112 无量化冲突；K864 直接否决 K859 中 ModelsLab 1088p DWD 的本机可行性；K865 把 K859「1088p DWD 全无读侧」细化为「FL2VA pi-H3 DWD 有读侧、Ref2VA-DWD/1088p 无读侧」；K869 的 shift 12/3 印证 K822/K852；K871 属 mmh3 异机实现，不并入 vpipe 本机能力表。


- **K885–K886 ★★★ build 130 原生 TaoMate-H3 3-step streaming T2AV 本机实跑结案（2026-12-30 R117）**：`TaoLiveAIGC/TaoMate-H3`（2,480,974,080 B，416 F32 rank-128 LoRA 张量，50 DiT 块 + 2 token_refiner 块）配 `minimax_h3_fl2va_pruned_int8_convrot.safetensors`，走官方 `docs/pipelines/minimax-h3-taomate.vpipeline` 契约（绝对路径传入 `lora`/`dit_dir`）。方法为**基座音频 teacher + 4 chunks × (3 步 + commit) / 每 5 s**，`clean-KV cache` 默认 `auto` = 落盘 8-bit（groups of 64），`taomate_kv` 可设 `bf16/int8/memory`；本机 864×480/124f/seed 6 实跑 3 m 49 s，日志精确命中 `clean-KV cache 13188 rows x 50 layers on disk ... two 266 MB slots`，缓存峰 9673 MB / 回读 79793 MB / 写 11186 MB。注意 `taomate: off` 会把适配器退化为普通 LoRA；`tensor_parallel` 与 TaoMate streaming 互斥（自动跳过）；关键帧/参考输入在此模式被 IGNORED。证据 `report/snapshots/r117/p198-verdict.json`。

### K952–K960 ★ R125（2027-01-02 23:00 补偿槽 · 深度双语检索 + P218 延伸 2-step DWD 实跑结案）

  - **K952 ★★★ P218 延伸结案（2-step DWD 本机实跑）**：ModelScope `Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors` 3,806,541,560 B（456 张量全 F16，105 `dwd_pixel_refiner.*`、2 `dwd_norm_out`、0 量化标尺；53 s @68.1 MB/s，磁盘 46→42 GiB）；960×544/22f/24fps/seed 6/`autotune:false`/`i8_gemm:true`/pruned int8_convrot DiT：A 2 步 **23.3 s / 244,336 B**，B 4 步锚点 **38.4 s / 245,762 B** 且与 R116 A-dwd **framemd5 + audio md5 逐位相同**（跨日漂移 = 0）；墙钟 **−15.1 s / −39.3%**；两臂 DWD 像素头 0.6 s / 8 layers / 5376-wide / 1123 MB held，`Error reported`=0、无 OOM；A vs B SSIM Y 0.439417 / PSNR avg 17.791473 属不同 σ 轨迹（仅作对照）；mean HSV S A 三帧均低于 B、clip_frac_ge250 全 0。证据 `report/snapshots/r125/p218ext-verdict.json`、`deliverables/r125/p218ext-contact-sheet.png`。
  - **K953 ★★★ K947 第二路径结案**：Int8 ConvRot 视频 VAE 正确落点 = `Comfy-Org/MiniMax-H3/vae/minimax_h3_video_vae_int8_convrot.safetensors`（2,811,065,184 B，SHA256 `52a2c8c7…5c8e60c0e`，RunComfy 2026-12-23 校验，ComfyUI ≥0.36.0 约 2× 解码加速）；同仓 `sol_vae_int8_convrot` 1,988,306,504 B、`video_vae_fp16` 5,207,808,496 B、`audio_vae_fp32` 605,254,808 B。R124 独立仓 `Comfy-Org/MiniMax-H3-video-vae-int8-convrot` 为路径误写（404/认证遮罩）；仍须 build ≥131 才可本机验。
  - **K954 ★★ sd.cpp PR #2808（2027-01-02T13:48:14Z，open）**：H3-Image honest-mask editing DGL（全帧编辑+羽化 mask 混合，mask 外逐位保留，可选 KISR-2.0 x1）+ REGEN 2K detailing DGL（draft T2VA→latent upscaler→IC refine up3 3 步 Euler，输出 WebM）；`sd-cli -M dgl --check` 通过，CodeRabbit 风险 3/5；无 Metal 路径。
  - **K955 ★★ Spark-H3 v0.2.2（2027-01-01）+ ComfyUI 0.48.0 集成**：`independent-max` 布局（0.98 MP/2 MP 长视频）+ `sep-video` 稀疏范围、`spark-h3-kitchen 0.2.45`；1344×768/14.4 s Fidelity 2.19× / Speed 3.12×；Kijai PR #17988 集成到 ComfyUI 0.48.0 官方 Model Sparse Attention 节点 `method=spark-attn`；独立节点仅 NVIDIA CUDA 13.0+，无 Metal。
  - **K956 ★★ HF 01-02 新件**：`k3scat/Lite-Encoder-2B-for-MiniMax-H3`（3.2 GB int8 Qwen3-VL-2B-Instruct + connector，替代 32B 27.1 GB，需 ComfyUI-Lite-Encoder 节点；RTX 5090 12 GB 新图 3.8 vs 10.2 s、5 s 片 18.5 vs 26.9 s；提示词遵循率基本持平；32B 专属 embedding 失效，非 vpipe build 130 读侧）；`metalteca-tech/vdn-minimax-h3-edge`（FreeVideo FP8 22.9 GB/21.4 GiB，per-tensor/rowwise 双格式，portable AdaLN 省 26.02 GB，仅 NVIDIA/CUDA）。
  - **K957 ★ 社区 2-step DWD 色彩警示（待复现）**：觉醒学院 2026-12-29 ComfyUI 实测称 DWD 有颜色过饱和/烧蚀感（关稀疏线性注意力仍存在），4 步更稳；本机 vpipe Metal 2-step vs 4-step DWD 未复现（mean HSV S 更低、clip_frac_ge250=0），跨实现不外推。
  - **K958 ★★ 主仓第 2 同签名槽**：`742d7c44` / `v0.1.130`(tag `395c86f5`) / star 325 / fork 34 / issue 22 / PR 0 / `valtz` 153 全持平，`silent_slot_check 742d7c44 395c86f5 325 125` = NORMAL / SILENT_SLOTS=2；sd.cpp `46b35a91`、LightX2V `70da275e`（#1955 open，#1956–#1960 非 H3）、ComfyUI `756a14f7` 均不变；ModelScope Turbo 第 45 静默槽；HF `Lakonik/pi-H3` `dc5e89e0` 未变。
  - **K959 ★ MTools v0.2.18 H3 组件配对修复**：严格隔离 `audio_vae`/`vae` 防字母序误绑（`first_stage_model.quant_conv.* not in model metadata`），H3-Image 配 `minimax_h3_image_vae_fp16.safetensors` + 6-step PDD；已安装零重下自愈（sd.cpp/GGUF 侧，待复现）。
  - **K960 ★★★ build 130 2-step DWD 网格读侧**：dylib 含 `Lakonik/pi-H3-1.5-2step-dwd` 与「release 1.0/1.5 has grid here」，内置 pi-Flow 网格 ⇒ 无需 ComfyUI `max_raw_t`/`final_step_size_scale` 键，只需 `steps=2` + 全精度适配器绝对路径。
  - **冲突核查**：K953 **修正 K947 的件路径表述**（不是「HF 认证遮罩待复核」，而是「独立仓路径写错；正确件在主仓 `/vae/`」）；K952/K957 跨实现画质结论不互相推翻；其余与第 13–17 节无量化冲突。
