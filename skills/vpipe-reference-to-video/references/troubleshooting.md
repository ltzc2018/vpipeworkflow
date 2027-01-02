# 故障排查表

## 静默失败（最危险的一类）

这类问题**不报错**，流水线却什么都没做。

| 症状 | 根因 | 修法 |
|---|---|---|
| `SaveVideoStage('save-video'): config.output_url is required; skipping initialize/process` | `save-video` 用了 `path` 键 | 改成 **`output_url`** |
| `SaveVideoStage('save-video'): expected 2 input edge(s) (enable_video=true, enable_audio=true) but got 1; skipping initialize/process` | `save-video` 只接了视频一路 | 补上 `audio-vae-decode` → 端口 1 |
| `the layout reserves N reference video and 0 reference audio rows but the encoder packed 0 and 0. The video-ref-encoder's frames and this stage's do not agree; skipping` | 两个 stage 的 `frames` 不一致 | 让它们**完全相等** |
| `last-frame keyframe latent does not match [24, n, 30, 52]; generating without it` | 参考视频的画布尺寸没配 | 补 `reference_video_short_edge` + `reference_video_max_pixels` |
| `ModelQuantizeStage('quant-dit'): source model 'X' is not available (not downloaded yet?); skipping quantization` | `src_model` 与注册名不一致 | 见下方「量化源错配」 |
| 流水线秒退、耗时 < 20 秒、无视频产出 | 上面的任一条 | 逐条核对 |

**排查口诀**：先看 `ran for` 的耗时。**秒退 = 有 stage 被跳过**，去日志里找 `skipping`。

## 模型下载

| 症状 | 根因 | 修法 |
|---|---|---|
| `model_variant 'X' matches 0 of the N models published from 'Y'` | variant 匹配是**逐字段**比对 `version`/`variant`/`name`/`model_type` | 用 `model_type`，如 `"qwen-image-edit"` |
| `it has to select exactly one of: ...` | 同上 | 同上 |
| `has no counterpart on ModelScope -- it is published only on HuggingFace` | 该模型只在 HF | 找替代路线（Krea-2 走无 LoRA 版） |
| HF 直连超时 | 本机网络 | `export VPIPE_MODEL_SOURCE=modelscope` |
| `variant.empty()` 时报 `matches 0 of the N` | 该仓库有多个 variant | 必须显式指定 |

## 显存与内存

| 症状 | 根因 | 修法 |
|---|---|---|
| Metal budget exhausted / malloc 失败 | 24GB 上模型太大 | 降到 8-bit；或用官方 prepare 流水线的 residency 流式加载 |
| 参考图编码时显存爆 | `reference_image_short_edge` 默认 2048 | 降到 **1024** |
| 进程被杀、日志无错消失 | 并行跑重任务（IO 竞争） | **重任务串行** |

## 质量与保真度

| 症状 | 根因 | 修法 |
|---|---|---|
| 参考生视频里服装/配饰丢失 | 已知问题 | 提示词点名保留；或改用首尾帧锚定 |
| 仅首帧锚定，第 40 帧左右主体消失 | DiT 按提示词重构画面 | 用**首尾帧锚定** |
| 输出有水印/假文字 | 提示词没抑制 | 加 `No text, no captions, no logos.` |
| 输出比例走样 | `image-resample` 的 `fit: crop` 裁切 | 调整参考图比例，或用 `letterbox` |
| 参考图被过度上采样（日志 `UPSCALED ... (447% of the pixels)`） | `reference_image_short_edge` 作用于**短边** | 准备比例匹配的参考图 |
| 参考视频速度不对 | 输入丢了帧率 | 端口路线必须声明 `fps` |
| 音频音高升高四度 | 音轨是 44.1kHz 但被当 32kHz | `audio-to-pcm` 的 `output_sample_rate: 32000` |

## 预览

| 症状 | 根因 | 修法 |
|---|---|---|
| 预览无反应、日志无任何警告 | 偶发时序竞态 | **原版重跑一次**（本例即好） |
| CLI 下流水线不结束 | `preview` 是 WebSocket sink | 自行终止，或改用 Web UI |
| `preview_vae` 配了但不生效 | 配在了错误的 stage | 必须挂在 `generate-video` 的 config 里 |

## 工具链杂项

| 症状 | 根因 | 修法 |
|---|---|---|
| `ffmpeg: command not found` | 不在 PATH | 用绝对路径 `/Users/<user>/.hermes/tools/ffmpeg-*/ffmpeg` |
| 没有 `ffprobe` | 该 ffmpeg 构建不含 | 用 `ffmpeg -i` 探测 |
| `rm` 之后 `df` 没变 | WorkBuddy 的 `rm` 是 safe-delete shim | `/bin/rm -f "/Users/<user>/.Trash/<file>"` |
| `osascript ... empty trash` 报 -10004 | macOS TCC 权限 | 用 `/bin/rm` 直接删废纸篓里的文件 |
| `unlink ~/.Trash/x` 报 Operation not permitted | 同上 | 同上 |

## 量化源错配（上游 issue #15）

官方 `prepare-minimax-h3-8bit.vpipeline` 里：
- `fetch` 注册名是 `Comfy-Org/MiniMax-H3-FL2VA`（无 `model_key` 时回退到 catalog 名）
- `quant-dit` 的 `src_model` 却是裸 repo id `Comfy-Org/MiniMax-H3`

`model_dir_available` 是注册表 key 查找 + stat，裸 id 永远匹配不上 → 源找不到 → 静默 drain。

**修法**：把 `quant-dit` 的 `src_model` 改成注册名 `Comfy-Org/MiniMax-H3-FL2VA`。

## 真人参考图实测补充（2026-11-14）

用真实人像照片（484×864 竖图）跑参考生视频的实测记录：

| 项 | 值 |
|---|---|
| 耗时 | 7 分 32 秒 |
| 规格 | 832×480 / 124 帧 / 5.18 s + AAC 立体声 32 kHz |
| 参考图处理 | `UPSCALED 484x864 -> 1024x1824 (447% of the pixels)` |

**竖图的坑**：`reference_image_short_edge` 作用于**短边**。竖图 484×864 → 短边放大到 1024 后变成 1024×1824，像素量是原图的 4.47 倍。这会：
1. 显著拖慢编码
2. 让参考画布比例（0.56）与输出画布比例（1.73）严重不符，模型需要额外适配

**建议**：正式使用前把参考图预先裁成与输出接近的比例（832×480 附近），避免 447% 这类过度上采样。

**目检结果**：白背心配深蓝百褶裙、黑色长发、摄影棚柔光箱布景，服装与配色完全继承参考图；镜头从背面绕到正面并推进到面部特写，服装全程保留。画面无水印、无字幕。

---

## 2026-12-12 · 编辑模式（LightX2V `minimax_h3_edit`，**待复现**）

> 来源：ModelTC/LightX2V PR #1778（**open，未合并**，head `e00d2428`）+ `scripts/minimax_h3/README.md@e00d2428`。社区/上游单仓实现，本机无对应二进制，**一律待复现**。

| `edit_mode` | 输入 | 步数 / 基座 |
|---|---|---|
| `remake` | 编辑后的首帧（+ 可选尾帧）+ prompt | **8 Euler 步**，FL2V Turbo v1.2 |
| `swap`（换头） | 驱动视频 + 替换头部肖像 | Ref2V Turbo Fusion v1.0 |
| `removal`（去人） | **24 fps** 引导片（人用**纯绿**遮挡）+ 干净首帧 | 同 Fusion；长片 **22 帧重叠窗**再裁到输入长度；输出静音轨 |
| `motion_transfer` | 驱动视频 + 目标图 | **Pika 6 步 LCM**，strength 1.0 |
| `character_swap` | 驱动视频 + 1..N 角色图 | Pika Flex 1.0 + Character Swap v1.5 @0.5 |

**共同固定值**：`video_flow_shift = 12`、`audio_flow_shift = 3`（**双 shift，不是单值**）。

**静默失效新增第 7 类的第三态**：`removal` 的「绿幕洞」与 Union 2.0 的「中位色洞（`post_norm`）」「黑洞（`pre_norm`）」并列——**三种洞色协议在文件里都无标识**，配错只体现为边缘渐变发黑/发绿，不报错。

**去重前提**：Pika 6 步需先跑 `tools/convert/prepare_minimax_h3_edit` 把 adapter **预合并**进 BF16 transformer 并生成 AdaLN cache；直接用未合并件会得到「adapter 未生效」的空转结果。

## 2026-12-25 · 第 9 类静默失效位：能力协商静默（K766，P3-3 固化）

- 上游 `minimax-h3-video-attention/1`：图只在 host 声明该能力时才要 attention map；**旧 host 忽略这些键跑 dense**，TP peer 老则它那批 head 跑 dense、**保持同步、不报错**（"the clip comes out wrong without a sign"）。
- 数值陷阱：TP 分裂与不分裂只差 **3.6e-3–6.3e-3 rel-L2**，而单 arm 效应 **3.6e-2–0.22** ⇒ 这点舍入正好掩盖「一半 head 跑 dense」。
- **现行判据**：不能只看成功退出码与近似 PSNR，必须查 host 能力声明 + dylib 命中 + 日志回显；本机 build 130 对 `video_attention_*` 5 键 0 命中（K768）。
- 完整四条判据（含同基座不同件头、autotune 噪声底、同步字节校验）见 `vpipe-model-prepare/references/judgment-criteria.md`。

## 2026-12-27 · 第 10 类静默失效位：VAE decode tile 偏离 256 px / OOM 重试静默折半（K818）+ ComfyUI MPS 报错矩阵（K823）

- **VAE tile RoPE（sd.cpp #2310 / #2755，2026-12-26/27 实读）**：原始 MiniMax-H3 VAE decoder 的 RoPE 位置按 tile 归一化 `(2*(i+0.5)/N - 1)*2*pi`，发布基线 N=16（256 px）。更大 / 更小 / 全帧 tile 都会改变 token 间距，在 16×16 px patch 边界出可见网格（960×544/22f 实测：128 px 2.64/2.86、256 px 1.25/1.15、384 px 1.66/1.38、480×272 2.18/1.15、512 px 2.43/2.41、全帧 3.08/2.67）。**VAE flash attention 无罪**（同 tile on/off 网格一致、PSNR 49.6 dB）；**OOM 重试把 tile 从 256 折半到 128 px 且无质量告警**。⇒ 本实验室护栏由「decode tile 不得 <256 px」升级为「**必须恰为 256 px**」，与 K533/K554 一致；判网格先查 tile 尺寸，不要先怪采样器或 FA。
- **ComfyUI / Apple Silicon MPS 侧报错矩阵（外部框架，非 vpipe 原生 Metal 路径）**：`https://musetta.ai/blog/minimax-h3-comfyui-errors-fix`（12-27 实读）记 v0.35.0（2026-09-09，PR 16130）修 MPS `aten::_int_mm`（issue 16127，H3 int8 tensorwise 调用 MPS 缺失算子 → 回退全精度）；issue 15315 黑视频 + `Input contains (near) NaN/+-Inf`（M4 Max）**无合并修复**，仅变通去 `--force-fp16` / 用 bf16 模型 / `--disable-dynamic-vram`；`time_shift_slope` 需 Spectrum 节点 ≥v0.1.6；`NestedTensor` 需 v0.32.0+；sm_120 SageAttention >~151k tokens 出噪声。16 GB Mac mini M4 工作流（AI WITH JS DEV，ComfyUI 0.47.5）实测 **prompt 编码后立刻卸载 Gemma INT8 文本编码器，峰值 18.6→13.8 GB 且消除黑帧**（6 s 740×480 约 14 min）。⇒ 统一内存下「文本编码器常驻」是峰值大头，与本机 P172 / R106 K808 内存面同族；但不可把 ComfyUI MPS 黑帧归因套到 vpipe 原生 Metal 路径。

## 2026-12-28 · pi-H3 1.5 构图/幻影实测边界与 Pika 6 步服务侧印证（K838 / K834）

- **pi-H3 1.5 + Spark-H3 v0.2.0（RTX 3060 12GB，zenn 2026-12-11 发布、12-09 实跑，10 组）**：2 步 ~0.97MP，5 s 185.79 s / 10 s 359.44 s（时长翻倍采样耗时 2.17×）；8 s 两次 379.64 vs 159.53 s（**同配置仅换 seed 有 2.38× 波动**）。白底近景拉远出现「巨型人脸幻影」，**换成带房间背景的完整合成首帧 2/2 消除**（提示词从句/全身词各 1 胜 1 负，仅提高概率）；**全身 + 剧烈运动 → 五官崩坏**，全身宜配轻运动，剧烈运动上限为大腿景。专显 10.7/12 GB + 共享 12.1 GB，Windows 页面文件临时吃掉约 28 GB SSD。与 R107 K822/K826 的 RTX 4060 Ti 16 GB 实测互补。来源 `https://zenn.dev/yashio_3060/articles/bf051e68e2877b?locale=en`。
- **Pika H3 Flex 6 步 adapter 已被推理栈正式服务化（K834）**：vLLM-Omni `recipes/MiniMaxAI/MiniMax-H3.md` 12-26/27 连续 4 提交（`54e238b3` / `097f3b7f` / `e0841113` + `de8cf307` / `865b0c47`），独立 sampler 提供 6 步、`continue_from`/`continue_into` 续接跨重启；与本机 build 130 R85 K675/K676 的 Pika 6 步 contract 接管与 `lora_scale=0` 精确回退一致，无冲突。来源 `https://github.com/vllm-project/vllm-omni/blob/main/recipes/MiniMaxAI/MiniMax-H3.md`（2026-12-27）。

## 2026-12-29 · H3-Dials 时间曲线的两个反直觉陷阱（K845）+ TAE-H3 非无损预览（K855）

- **`dials` 接线回显**：`minimax-h3-model-config` 需同时给 `dial_dir` 与 `dials` 行数组；日志必须出现 `GenerateVideoStage('...'): 1 dial row(s)`。时间曲线行写 `{"dial":"h3_impact_frame.safetensors","strength":4.5,"on":true,"time":{"type":"keys","points":[...],"unit":"normalized","interp":"linear","steps":8,"audio":"protect"}}`；日志 `curve 'h3_impact_frame': blended on steps 0-7, video M by latent frame [...]` 与 `1 dial curve branch ran 8 forwards beside the steps' 8` 才算生效，耗时约 1.75×。
- **坑①（M=0 段不是无 dial 基线）**：曲线臂在 `M=0` 的帧段与无 dial 基线 SSIM 仅 0.38–0.41（非 1.0），脉冲段（第 12–17 帧）最低 0.191 ⇒ **不能把时间曲线表述成「只在脉冲帧改变、其余帧零影响」**；也不能把曲线臂的整体差异全归因于脉冲。
- **坑②（`audio:"protect"` ≠ 音轨逐位不变）**：日志语义是「音频取未 dial 分支」，但因每步多跑一条 dial 前向、视频潜变量轨迹已变，实测 audio md5 仍与基线不同（`344f4803…` vs `8ae26f10…`）⇒ 判「音轨保护」要区分「不施加 dial 向量」与「最终解码波形逐位相同」。
- **坑③（常量 4.5 档是极端档）**：`h3_impact_frame` 常量 4.5 会把整段镜头替换成黑白墨线冲击画（SSIM 0.130971 / PSNR 7.984 dB），与官方 README 一致；社区实战（ai-muninn 12-23）配 turbo 4 步 LoRA 只用强度 1.0。不要拿 4.5 常量臂当「轻微强化」的对照。
- **TAE-H3 预览不可用于锐度裁决（K855）**：`Yaegaki1Erika/FastVideo` MLX 实测 37 latent→124 RGB @832×480 仅 1.44 s / 3.62 GiB vs full VAE 107.90 s / 11.03 GiB，但 PSNR vs full VAE 仅 29.86 dB 且细纹理变软 ⇒ 与本实验室第 8 节「TAE 预览各拍相位不对齐、不能横向比画质」同族，预览帧只可判「有没有跑偏」，不可判「最终画质」。

## 2026-12-29 R112 社区新件与接线提醒（K859）

- **1088p / DWD 新件均「待复现」**：`ModelsLab/MiniMax-H3-Native1088p-DWD`（12-28，rank-32 Ref2VA LoRA + 589M DWD 解码器，宣称 PSNR 33.59 dB / LPIPS 0.0131、B200 5s 23.3–25.1 s；HF 0 下载、无独立基准与样片）；`Relic-Studios/DWD-UltraFrame`（3 步 1920×1088，FP16 135 GB / FP8 89.2 GB ⇒ 本机 24 GB 直接否决）。**不要把这些数字写进本机能力表**。
- **8 步加速 LoRA 参数口径一致**：speedMODE v3.6（12-28）8 步 / CFG 1.0 / `res_multistep` + `simple` / `shift_video 6.0` + `shift_audio 3.0` / 强度 1.0–1.25 / fl2va 底模，与本机 FL2VA 768p 6.0 实测（SOP 第 8 节）一致，非冲突。
- **`vpipe` 进程 exit 0 ≠ 模型加载成功（K856）**：任何 `text-chat` / `text-input` 试跑都要在日志里核查 `failed to load model` / `model unusable` / `Error reported; skipping process, entering drain`，不可只看退出码。
- **本地 oQ3e 单引擎终验（K862–K863，2026-12-29 19:03 用户指令）**：禁下载 UD-Q4_K_M 32.76 GiB，P216 撤销结案；Splash `:8001 --language-only --max-memory 20G` 在计划 `deficit=0` 下仍因 `maximum_prefill threw: not enough free memory to start` 失败，oMLX `:8000` 直启 `Qwen4-35B-A3B-Uncensored-oQ3e-mtp` 成功（精确 token `R113P172OMLX`、76.42 tok/s）；vpipe 侧 3-bit 硬拒 ⇒ 双引擎对照无合法实现，**P172 结案不再轮询**。

## 2026-12-29 R113 DWD 读侧判据与 pi-H3 1.5 接线提醒（K864–K869）

- **零生成读侧判据先于下载**：`libvpipe.0.dylib` 中 `Ref2VA-DWD` / `1088p` 读侧命中 **0** ⇒ ModelsLab `MiniMax-H3-Native1088p-DWD`（P217）不下载、二手 PSNR 33.59 dB 不采信。但同次扫描命中 29 条 pi-H3 DWD 串 ⇒ **build 130 实际原生支持 FL2VA pi-H3 DWD**（`minimax-h3-dwd-head`、`dwd_pixel_refiner.*`），登记 P218。
- **★ DWD 权重采购陷阱（K865）**：dylib 明言 `pi-H3's int8 ConvRot copies are ComfyUI's; use the full-precision adapter (pi_h3_<N>step[_dwd]_adapter/)`；ModelScope `Lakonik/pi-H3` 4 个 DWD 文件全是 2,192,176,240 B 的 INT8 ConvRot 版，**不能直接喂 vpipe**；且 DWD 需 ComfyUI pruned DiT、只支持 FL2VA（Ref2VA 仍无 DWD 适配器）。
- **pi-H3 1.0 vs 1.5 不可混配（K869）**：1.5 两档统一 `max_raw_t=1.0` / `final_step_size_scale=0.5` 并新增 `noise_seed`，1.0 为 0.93(2步)/0.96(4步) + 0.6；video shift 12 / audio shift 3 一致；Sol-Attn 内置路径明显降质。
- **Apple Silicon 尺度参照（K868，非本机 24 GB 可复现）**：M5 32 GiB + v0.1.130 8-bit FL2VA 832×480 6 步 Turbo：124f 8m06s / 243f 22m12s / 362f 42m05s；`VPIPE_H3_STREAM=1` 分块权重读取；Ref2VA 4 步 vs 8 步 15s 档省 46% 但 13s 快速动作糊 ⇒ 草稿可用、成片留 8 步。


## 2026-12-31 R119 语音 babble 归因修正（K902 / K904，P219 结案）

- **症状**：人物张嘴有声但 ASR 只听到与提示词无关的幻听词（R117-补 K894 曾判定为「本机无可靠纯生成语义语音通路」）。
- **真正根因（本轮推翻旧绝对结论）**：提示词用叙述句描述「她说自己刚收到这个杯子」而非 H3 原生 `<d>` 对白标记；`<d>` 内逐字台词才会被模型念出，标记外一律当描述（官方 `VIDEO_PROMPT_WRITING_GUIDE_base_en.md` §4.4）。同 seed 6 两臂对照：`<d>` 臂 ASR 逐字命中目标英文台词（mean −28.5 dB），叙述臂 ASR 幻听（mean −53.9 dB，低 25.4 dB）。
- **修法**：把台词写成 `(S1) says: <d>[English] ...</d>`，身份/音色/动作全放 `<d>` 外，`</d>` 后不接文字；用三段式字段并显式写 `overall_soundscape` 与 `non_diegetic_music`；台词时长要覆盖说话段，避免模型自行编话填满。**交付前抽 PCM + ASR 逐句比对仍为硬性判据**。

## 2027-01-02 R122 pi-H3 1.5 RTX 3060 2-step 实测补充（K933，异机待复现）

- Zenn 2026-12-09 实测（RTX 3060 12 GB / i5-12600KF / 32 GB RAM，ComfyUI Portable 0.46.0 + ComfyUI-piFlow 1.4.3 + Spark-H3 v0.2.0 SM86/CU130 + `qwen3vl_32b_minimax_h3_nvfp4_awq`）：T2V 5 s 0.97MP 2 步总 **206.14 s**（sampler 157.8 s，含首次 Triton 编译）、I2V 5 s 1:1 **185.79 s**（sampler 144.4 s）、I2V 10 s **359.44 s**（sampler 313.94 s，长度翻倍约 2.17×）；主模型 `minimax_h3_fl2va_pruned_int8_convrot`（~21 GB），**原 GGUF Q3_K_M 主模型不能复用于 pi-H3**（FL2VA-only、无 Ref2VA）；Spark-H3 `install.py` 因嵌入 Python 找不到 `package_manager`，需在目录内设 `sys.path` 用 `runpy` 启动；ComfyUI-piFlow Issue #45「只出噪声」在该环境未复现。
- 来源：`https://zenn.dev/yashio_3060/articles/bf051e68e2877b?locale=en`（2027-01-02 实读）。印证 K921，异机数据不并入本机能力表。

## 2027-01-02 R124 上游 742d7c44 多参考新形态（CodecOPSD / Compose2VA，尚未进本机 build 130）

- **CodecOPSD V1.5（K945，待 build ≥131）**：参考图/片先经 H.264 重编码，按编码器花比特处保留 32×32 token（clip 至少剪 66–70%）；`video-ref-encoder.codec_pruning` = `off|exact|estimate|auto`，`codec_video_drop`/`codec_video_drop_select`/`codec_vlm_drop`/`reference_sizing: codecopsd`；**`minimax-h3-model-config.audio: silent` 必设**（学生训练时音轨行置零，默认 `generate` 会破坏训练分布）。`exact` 需带 libx264 的 FFmpeg（Homebrew 有，App 自带 LGPL 无），否则 `auto` 静默落 `estimate`（Jaccard 0.78–0.93 图 / 0.56–0.83 片，非同 token）。`estimate` 仅 GPU luma 近似，毫秒级、占几 MB；`exact` 高分辨率 2048 行图约 2.6 GB host、3640 行竖图约 17 GB。多机每 rank 须钉死 exact/estimate + `tensor_parallel.codec_pruning: true`（`peers: tensor-parallel-codec-pruning/1`）。来源：`https://github.com/tgo-app-dev/vpipe/commit/742d7c446d0c353b349bc4e8ded8c846c969d37c.patch` 中 `docs/MINIMAX-H3.md` §Fewer reference tokens — CodecOPSD（2027-01-02 实读）。
- **EverWorld-Omni Compose2VA（K946，待 build ≥131）**：单 DiT 同时吃参考与关键帧/引导；参考走 `video-ref-encoder`、关键帧走 `vae-encode` 端口 5/6、引导端口 12/13；**关键帧不呈现给文本编码器，仅参考写 `<Picture i>`**；Turbo 6 步 `sigmas=1.0,0.972972973,0.923076923,0.8,0.571428571,0.333333333,0.0` + `diffusion-sampler-select method:dmd`，audio shift 3 / video shift 12 / CFG 1。本机 build 130 无 `everworld_omni` 与 `all_modes_trained`，不可套用。
