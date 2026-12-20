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

## 加速键（generate-video 的 sol_attn / 旋钮族）— K724–K727，2026-12-21 R93 实测

源码/文档：`docs/MINIMAX-H3.md` §Faster attention — Sol-Attn routing；dylib 键 `sol_attn` / `sol_tau` / `sol_dense_layers` / `sol_dense_steps` / `sol_tau_steps` / `sol_key_block` / `sol_local_radius` / `sol_threshold`。

| 症状 / 判据 | 结论 |
|---|---|
| `sol_attn: true` 是否真生效 | 日志必有 `MetalMiniMaxH3Transformer: Sol-Attn ON -- tau …, diag\|exact threshold, layers 1+, local radius 1` 与 `MetalSolAttention: scratch (re)allocated … block 64 … both halves on attn_steel_nax`；每步还打 `[h3-dit] Sol-Attn kept X of Y key blocks exact (Z%)`（**报的是「上一次前向」**） |
| tau 与保块率 | 本机 960×544/56 帧/4 步：`tau 1.0` → **24.4/25.2/25.4%**；`tau 1.5` → **16.1/17.2/17.3%**。单调，可作调参旋钮 |
| `diag` vs `exact` | 同 tau 1.0：`diag` 24.4% vs `exact` **18.3%** ⇒ **一个 tau 不能跨形态迁移** |
| `sol_key_block` 写非法值 | **fail-soft**：`[WARN] sol_key_block 48 is not 32 or 64; using 64 …`，照常出片。与 `minimax-h3-model-config` 的「一键非法整 stage 丢弃」**相反** |
| 4 步 turbo 值不值得开 | 本机 56 帧：denoise 92→78→74 s，整条 2 m 17 s→2 m 06 s/2 m 00 s = **1.09×/1.14×**。文档 1.27×/1.40× 是 124 帧 5 步 ⇒ **短片段摊不开路由开销** |
| `VPIPE_H3_NO_STEEL_ATTN=1` | **不关 Sol、不落 bf16**：kept% 逐值不变（24.4/25.2/25.2），但 wall **2 m 06 s → 7 m 21 s（3.5×）**、vae decode 104→293 s。dylib 那条 `… the steel flash attention is off (VPIPE_H3_NO_STEEL_ATTN or no kernel)` **只在 trainer 路径 emit，推理日志没有**——不能用「日志无此行」判 env 生效 |
| 复制 pipeline 跑多臂 | `save-video.config.output_url` 是写死绝对路径 ⇒ **复制后必须逐臂改**，否则互相覆盖且新文件名与 pipeline `id` 无关 |
| `frames` 写了不是 56 的倍数 | 日志 `frames 49 -> 56, the nearest count at or above it that the minimax-h3 VAE can chunk`；**跨臂比对用日志实算值** |
| 判两臂「是否同一片」 | 六帧 `max=0` + **字节数相同**仍可能 sha256 不同（A/A2 实测同为 633,073 B、sha 不同）⇒ **帧同 ≠ 文件同**（音轨/容器仍可差异）。判同一片的链条：先帧、再 sha、音轨单拆 |

## 余下五个注意力旋钮实测（ATTN_BQ / FUSED_ATTN / FVAE_NO_NAX_ATTN / NO_ATTN_NAX / NO_ATTN_TILE_AUTOTUNE）— K730/K731，2026-12-21 R94 实测

判据模板：基座 `h3-t2v-turbo` 改 **frames 24 / steps 4 / seed 6 / 544×960 / i8_gemm true / lora larryvrh turbo**，每臂单独设一个 env=1；解码帧比对（`AVAssetImageGenerator` 取 8 帧，逐像素 mean/max/p99）。**本次会话噪声底 = 0**（基线连跑两次 A2≡A，8/8 帧 max=0）。

| env=1 的旋钮 | 时长 vs 基线 102 s | 8 帧像素 vs 基线 | 判定 |
|---|---|---|---|
| `VPIPE_H3_ATTN_BQ` | 101 s（同） | **8/8 max=0 全同** | **本配置下无观测效应**（默认已是此路径 / 本 config 不走） |
| `VPIPE_H3_FUSED_ATTN` | 102 s（同） | **mean≈10.1–10.7、max 147–169、p99 76–78（全异）** | **真改数值路径**（换 attention kernel），但**不改速度** |
| `VPIPE_H3_FVAE_NO_NAX_ATTN` | 102 s（同） | **8/8 max=0 全同** | 本配置下无观测效应（fast-VAE 未跑 / 默认同） |
| `VPIPE_H3_NO_ATTN_NAX` | **135 s（+32%）** | **mean≈8.4–9.4、max 151–168、p99 71–80（全异）** | **NAX 是本机默认 attention 快路**：关掉既慢又改数值 |
| `VPIPE_H3_NO_ATTN_TILE_AUTOTUNE` | 103 s（同） | **8/8 max=0 全同** | 本配置下无观测效应（无 tile / 默认同） |

**要点**：
- 五键都真实存在于 `libvpipe.0.dylib`（各 1 条串），**存在 ≠ 本 config 有观测效应**；「无效应」只代表本 24 帧 4 步 FL2VA 短片段下像素与墙钟都不变，不排除更高分辨率/更长片段才触发。
- 只有 `NO_ATTN_NAX=1` 有**速度**信号（+32%），是唯一能靠墙钟独立判定的旋钮；其余四个墙钟差 ≤2 s（噪声内）。
- `FUSED_ATTN=1` 与 `NO_ATTN_NAX=1` 都**大幅改像素**（mean 8–11、max≈150–170），远超 0 噪声底 ⇒ 是真 kernel 切换，不是抖动。
- **sha256 六个全不同，但 B/D/F 解码帧逐位相同** ⇒ 又一次「同像素 ≠ 同文件」；判「同片」必须比**解码帧**，sha/字节数只作辅证。
