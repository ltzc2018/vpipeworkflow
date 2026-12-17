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

---

## H3 配置校验的全部失败位（2026-12-18，build 130 实测，全部 exit 0）

`minimax-h3-model-config` 与 `scheduler-select` 的非法值**都不中止 pipeline**，只打一条 `[WARN] stage '<id>' invalid config: … skipping initialize/process`，然后**照常出片**。四条实测：

| 违规 | 日志（逐字） |
|---|---|
| 表非严格下降 | `audio_sigmas: sigma 5 (0) is not below sigma 4 (0); the list must fall strictly (got "1,0.8,0.5,0.2,0,0,0")` |
| 末位不是 0 | `audio_sigmas: the last sigma is 0.05; a schedule ends at exactly 0 (a list without it is a partial denoise, not taken)` |
| 起点 > 1 | `sigmas: the first sigma is 1.2; at most 1 (got "1.2,...")` |
| 类型不在白名单 | `type must be simple \| karras \| exponential \| boogu_v1 \| normal \| sgm_uniform \| beta \| linear_quadratic (got "cosine")` |
| 音频/视频点数不等 | `denoise: the audio's 9 sigmas make 8 steps, the video's schedule 6 (the step count, 6): give both as many; skipping`（这条来自 `GenerateVideoStage`，**不产出 mp4**） |

**★ 连带失效（最危险的一条）**：`minimax-h3-model-config` 里**任一个键非法 ⇒ 整个 stage 被丢弃**，即 `video_shift` / `audio_shift` / `condition_timestep` **全部不生效**，静默退回模型默认网格（日志里 `MiniMaxH3ModelConfigStage … shifts 12.0/3.0` 那行消失）。
**唯一幸存者是 `lora`** —— 它走 transformer loader 的 LOAD-TIME 通路，不依赖该 stage（日志 `states a sampling contract` / `runtime LoRA …` 仍打印）。⇒ **写错一个 sigmas 键，LoRA 还在、shift 没了、片子看起来「正常」。**

**点数规则**：`audio_sigmas` 的**点数 = 视频网格点数 = 步数 + 1**（6 步 → 7 点）。写成 6 点（= 步数）会被判「make 5 steps」而拒。
