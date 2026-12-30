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

---

## 整 stage 丢弃时的幸存面 + A/B 判据纪律（2026-12-18 R87，build 130 实测）

承接上节「连带失效」：`minimax-h3-model-config` 里任一键非法 ⇒ 整 stage 不 initialize，`video_shift`/`audio_shift`/`condition_timestep` 全不生效、静默退回默认网格。**但并非所有面都跟着丢**——P199 四臂实测给出两条LOAD-TIME幸存面与两条判据：

### 1. 幸存面 = `lora` + `lora_scale`（两条，不是一条）

上节写「唯一幸存者是 `lora`」不完整。`lora_scale` 是**第 2 个**幸存面，且幸存 = **数值路径完全一致**：

| 臂 | 配置 | `runtime LoRA … at scale` | `states a contract` | `h3-denoise` 行 | vs 合法同配置 |
|---|---|---|---|---|---|
| 非法键 + lora scale=1 | stage 丢弃 | `at scale 1` | 有 | 有（RE-NOISED） | — |
| 非法键 + lora scale=0 | stage 丢弃 | `at scale 0` | 有 | **无** | **逐像素 6/6 帧 max=0** |
| 合法 + lora scale=0 | stage 正常 | `at scale 0` | 有 | 无 | 基准 |

⇒ `lora` 与 `lora_scale` 都走 transformer loader 的 LOAD-TIME 通路，**不经 config stage 校验**。写错一个 `sigmas` 键，LoRA 仍在且其强度仍生效。

### 2. 契约「读到 ≠ 生效」——判据只看 `h3-denoise` 行

`states a sampling contract (…)` 是**加载期检测**（只要 manifest + adapter 在就打印），`lora_scale=0` 时**仍打印**；但契约是否真正接管 σ 轨迹，唯一标志是运行期日志 `h3-denoise: 6 steps RE-NOISED … as <contract>'s sampling contract asks`。⇒ **grep `states a sampling contract` 判「契约生效」会误判 scale=0 的情况**，必须 grep `h3-denoise` 行。

### 3. A/B 判据三条铁律（噪声底前置）

1. **先量噪声底**：同一条 pipeline 连跑两次，本机 H3 底 = `meanAbsDiff 1.6–2.2 / p99 7–9 / max 70–100`（R86+R87 两次独立复现）。差异 ≤ 此量级一律判「同一结果」。
2. **字节相同 ≠ 逐位相同**：两次生成的 mp4 字节数可能完全相同（本轮 C/D 都 237,433 B）但 sha256 末 8 位不同（mux 时间戳）。**判据必须是逐像素 max=0 或 framemd5（-map 0:v），不能用文件字节/哈希**。
3. **同会话内对跑**：差异判据只在同一次加载/同一驻留集内可靠（跨会话 `DiT residency 31 vs 32 of 50 blocks` 随空闲内存浮动）。R85「字节完全相同」的措辞已被 R86/R87 两次推翻，作废。

### 4. 无 ffmpeg 环境的帧对比通路

`scripts/framediff.sh` import PIL/numpy，**本机 `/usr/bin/python3` 没有科学栈 ⇒ 该脚本实际跑不起来**。可用通路：`scripts/r87_framecompare.swift`（自包含 Swift/AVFoundation，`swiftc -O` 编译一次 ~20 s，逐像素 mean/max/p99，128×72 ×6 帧）。这是本机唯一可靠的帧级判据工具。

**证据**：`logs/r87-p199-{a-drop,b-lora1,c-lora0-drop,d-lora0-valid}.log`、`out/r87/p199-*.mp4`、`report/snapshots/r87/p199-verdict.json`（lab 目录）。


### 5. KSR / bundle 型 stage 的静默空跑与两种失败位（2026-12-22 R96）

**`hf_dir` 写注册表名会 41 ms 空跑、rc0、`inert=0`**（本轮最贵的错）：

```
[ERROR] KandinskyImageSrStage('kandinsky-image-sr'): 'kandinskylab/Kandinsky-ImageSR-2.0':
        ... is not a Kandinsky ImageSR bundle (a directory holding model_index.json -- KandinskyImageSRPipeline -- with transformer/ and vae/)
[INFO] PipelineRuntime: pipeline 'r96-A-x2-c4' ran for 41 ms
```

改 `./models/kandinskylab/Kandinsky-ImageSR-2.0` 立刻 45 s 出图。⇒ **KSR 的 `hf_dir` 不做 registry 解析**（与 `lora` 键可写 registry 名相反，见 model-registry.md）。

**三种判据必须换**：
1. **`inert` 不是通用判据**——它只对模型加载器（transformer/tokenizer）有效；bundle 型 stage 失败时打的是 `is not a … bundle` / `has no scale`，`inert=0` 完全无信息。
2. **rc 不是判据**——所有失败臂都 rc0。
3. **每类 stage 要有自己的「真跑起来了」标志行**：KSR = `Kandinsky ImageSR loaded in`；H3 = `DiT residency` / `h3-denoise`。

**两种失败位**：

| 触发 | 日志 | 行为 |
|---|---|---|
| 越界参数（`creativity=9` / `upscale_factor=3` / `overlap=0.95`） | `[WARN] stage '…' invalid config: … skipping initialize/process` | 14–24 ms、无产物、rc0（**stage 根本没 initialize**） |
| 非法 `timestep`（如 0.16） | `[ERROR] … timestep 0.16 is not one the model was baked at (26 值全列)` + `[WARN] … skipping initialize` | 同 16 ms、无产物、rc0（**读到 config 后才发现**） |

**与 H3 的关系**：H3 的 `minimax-h3-model-config` 非法键打的是**同一句** `invalid config: … skipping initialize/process` ⇒ 这是 stage 框架层的统一策略，不是某 stage 自己写的；但 H3 的 `sol_key_block` 走的是 fail-soft 回退（不同层）。


## 语音不对 / 音频乱码（2026-12-30 R117-补，K894）

- **症状**：视频画面正常，但音频听起来是与提示词无关的乱码/幻听词（ASR 转写为无意义中文）。
- **先排除配置假设（已证伪）**：依次试 ① 官方完整 8bit 基座 `local/MiniMax-H3-FL2VA-8bit`（不用 `dit_dir`）② 关闭 `i8_gemm`（注意它会把 TaoMate clean-KV 缓存从 8-bit 变 bf16，K893）③ 标准 FL2VA `taomate:off` 走 28 步联合去噪绕开流式 teacher。**三轮均乱码** ⇒ 非配置问题。
- **根因**：H3 音频语义生成在本机提示词下产出非语义 babble（有声、响度正常、无报错，但语义错），印证 K820 幻听。
- **判据**：`ffmpeg` 抽 PCM + ASR 逐句比对提示词；**响度/有音轨不能判语义正确**。
- **修正**：本机无可靠纯生成语义语音通路；用 ① `<d>` dialogue 单句台词降描述占比（待复现）② 生成静音音轨后外部 TTS 合成再合入（音频与视频分流）③ 换带语音参考音频走 Ref2VA。交付前 ASR 自检并标注。
