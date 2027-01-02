# 判据与静默失效位固化（K766 / K778 / K779 / SOP 14.12）

> 本文件由 P3-3 治理（2026-12-25，用户确认）把四条反复踩到、且曾被写错或漏写的判据固化到技能包。
> 来源为 `report/vpipe-daily-knowledge.md`、`report/vpipe-H3-部署与测试报告.md` 与 `report/vpipe-夜间自动任务SOP.md`；
> **只追加、不覆盖既有实测表**。与既有 references 冲突时，以本文件标注的「现行口径」为准。

---

## J1 · K766（R98，2026-12-22）能力协商静默 —— 第 9 类静默失效位

**现象**：`minimax-h3-video-attention/1` 图只在 host 明确声明该能力时才要求 attention map；
**旧 host 直接忽略这些键、跑 dense，零报错**。张量并行下，若某个 TP peer 版本老，
**它那批 head 跑 dense、保持同步、不报错**（上游原文 "the clip comes out wrong without a sign"）。

**为什么难发现（数值判据）**：TP 分裂与不分裂只差 **3.6e-3–6.3e-3 rel-L2**（两路部分和舍入），
而单个 arm 的真实效应是 **3.6e-2–0.22** ⇒ 这点舍入量级**正好掩盖「一半 head 跑 dense」**。

**现行口径**：
- 上游视频注意力图五键（`video_attention_*`）+ 三条硬判据（双向硬要求 / pin `all` 与 `chunk` 语义相反 / 与 VDN·TaoMate 互斥，见 K765）。
- 本机 build 130 对 `video_attention_*` **5 键全 0 命中**；`spark_attn` 的 7 命中全是 `dsv41_spark_attn` 撞名，feature 号仍 **75**（K768）。
- ⇒ **判「能力是否生效」不能只看成功退出码与 PSNR 近似**，必须查 host 能力声明 + dylib 字符串命中 + 日志回显；
  跨版本/跨 peer 组合要按「静默降级」而非「报错」来设计验收。

**关联**：前 8 类静默失效位见 K3xx/K4xx 族；与 K635「不给白名单只给 `NO_` 逃生阀」是同一设计哲学的两端。

---

## J2 · K778（R99，2026-12-22）同基座 ≠ 同件头（CrispVAE 结构判据）

**对象**：HF `indhic-ai/MiniMax-H3-CrispVAE`（lastModified `2026-12-22T18:50:44Z`），
decoder-only（保留 H3 VAE encode、audio VAE 不变），从 NVIDIA **24 层 `Efficient-Large-Model/Sol-H3-VAE`** 起步，
加 `clip-wide content anchor` + `detail head`，对着 36 层 H3 VAE 训练；int8 **1,671,838,006 B / 1.557 GiB**，
bf16 3,279,869,446 B；自述 RTX 5090 / tela INT8 下 5 s 1280×736 解码 1.66 s、15 s 4.70 s，约快 2.2–2.4×。

**两条件必须同时量，缺一不可**（P212 判据）：
1. **同基座**：本机 dylib 的 fast decoder 串明写「24-layer ViT over windows of 5 latent frames × 16 × 16 tokens，
   no tiles，from NVIDIA's StreamRender-H3」，期望 `vae_fast/fast_h3_vae_{v2,noncausal}_24l.safetensors`；
   CrispVAE `__metadata__` = `tela.arch h3_perceiver_fast_vae` / `tela.num_layers 24` / `tela.tap_at 20` /
   `tela.use_anchor 1` / `tela.use_detail 1` / `tela.q_dil 1,1,2,4`。
2. **件头结构**：CrispVAE 570 张量，顶层 `blocks.`(480) / `detail.`(57) / `anchor.`(16) /
   `tap_gate.`(4) / `tap_up.`(4) / `norm_out.`(2)，**没有 `decoder.conv_pre` / `decoder.x_embedder` / `decoder.proj_out`**；
   量化是 `blocks.N.{attn.to_qkv,attn.to_out,ff.w1,ff.w2}.weight_scale F32 [N,1]` + i8 `weight`
   （per-output-channel 标量），**不是**本机 `token` / `token_plain` 两档。

**判决方法（零生成成本，只需 decode 一次）**：改名为 `fast_h3_vae_v2_24l.safetensors` 放入 `vae_fast/` 后——
- 整件拒（`'{}' is not MiniMax-H3's fast decoder ({})`）→ 错误串里会带上它缺的**第一个**名字，可反推 loader 严格键集；
- 若只读 `blocks.*` 子集并**静默丢弃** `anchor`/`detail`/`tap_*` → **第 10 类静默失效位**（增益头全丢但片子照出）。

**现行口径**：同基座只说明来源同族，**不能推出可直接挂载**；必须先比件头键集与 scale 形态。

**★★★ 2026-12-25 R102（K796）实测纠正 J2 的两处前提（以此为准，覆盖上文第 2 条）**：
用 HTTP Range 只读 header（零下载），对拍 CrispVAE 与**本机期望名同族件** `cjbrigato/fast_h3_vae_v2_24l-INT8-CONVROT`（493 张量）：
- **本机接受的 fast-VAE 格式本身就是「无 `decoder.` 前缀、无 `conv_pre`」**（cjbrigato 顶层 `blocks`(480)/`norm_out`/`post_quant_conv`/`proj_out`/`register_tokens`/`x_embedder`），**不是**上文说的「期望 `decoder.conv_pre`/`decoder.x_embedder`/`decoder.proj_out`」——那是把「期望**文件名**/串」误当「期望**键名空间**」。
- **量化形态相同**：cjbrigato `__metadata__._quantization_metadata` = `int8_tensorwise` + `convrot:true` + `convrot_groupsize:64` + `orig_dtype:torch.bfloat16`，`blocks.0.attn.to_out.weight_scale F32 [N,1]`（**per-output-channel 标量**）——与 CrispVAE **完全同形态**，**不是**上文说的「本机 token/token_plain 两档」。
- **CrispVAE 真实差异只有两条**：① 键集 **common 489**，**缺 4 键** `proj_out.{weight_scale,comfy_quant}` + `x_embedder.{weight_scale,comfy_quant}`（这两模块存成未量化 fp）；② **多 81 键**（`detail`57+`anchor`16+`tap_up`4+`tap_gate`4，即全部增益头）。
- **⇒ runtime 二判倾向反转**：结构上 CrispVAE **很可能过 `blocks.*`**，问题落在「`proj_out`/`x_embedder` 缺 scale 处报错」vs「静默丢 81 增益头」，**而不是 J2 原先猜的「整件拒」**。仍须实测（`fast_decoder` 指该件 + 多帧 clip；单帧图会被 `unset fast_decoder for it. Skipping` 跳过）。
- **方法教训**：判第三方件能否挂，必须拿**一个已知可接受的同族件对拍键集**（header Range 读即可），不能只凭 loader 描述串推键名空间。

---

## J3 · K779（R99，2026-12-23）`autotune` 管耗时不管像素；噪声底每轮现场量

**实测四臂（零下载，`local/MiniMax-H3-FL2VA-8bit`，960×544×24 帧 / 4 步 / seed 6 / `i8_gemm:true` / Turbo LoRA v4-600-ema @1.0）**：
- A×2 = `autotune` 默认(on)，B×2 = `generate-video` + `vae-decode` + `audio-vae-decode` 三处 `autotune:false`。
- 逐帧（960×544 原生分辨率、6 帧采样）：A1 vs A2 / B1 vs B2 / A1 vs B1 **全部 `meanAbs=0.000 p99=0 max=0 changedPct=0.00`**。
- PCM（208,000 B / 104,000 样本）：A1 vs A2 与 A1 vs B1 **100.00% 逐样本同（maxdiff 0）**；B1 vs B2 仅 2/104,000 样本差 1 LSB。
- 耗时侧才见效应：`gemm autotune` **5018/5009 ms → 0/0**，首帧前 **5192 → 173 ms**，墙钟 **87/88 → 82/83 s（−5.7%）**。

**三条判据级修正（现行口径，优先于 `texture-boiling.md` §8.1 / `relayvsr-flashvsr.md` §5,§7 / `h3-prompt-format.md` §4 的旧绝对表述）**：
1. `autotune:false` 在本机**确实生效**（`gemm autotune` 行从 5 s 变 0），但它**消除的是首帧前的竞速开销，不是像素分叉的唯一来源**。
2. 上游 `accel-keys.h` 的「two identical runs measured 21 dB apart」是**上游在其测试形状上的断言**；
   本机 960×544×24/4 步上竞速开着也可能逐位相同 ⇒ **不能写成「关掉就一定 bit-for-bit」**。
3. 同轮 `DiT residency ended at 30 vs 32 of 50 blocks`（12146 vs 12956 MB）两跑像素仍逐位相同 ⇒
   **R86 K686 / R87 K692 / R93 K728「驻留块数浮动 ⇒ 数值路径变」的因果降级为「部分成立」**：
   它**既不充分也不必要**。**噪声底必须每轮两跑现场量**，不能拿 residency 块数当解释。

**保留的操作纪律**：新 stage 第一次跑仍显式写 `autotune:false`（关竞速既更可复现又更快），
但写验收报告时必须给出当轮实测噪声底，不得用历史 bit-for-bit 结果外推。

---

## J4 · SOP 14.12（R6，2026-11-18）`cp` 尾斜杠语义反转 + 逐文件字节校验

本机 `cp` 走 sandbox shim，**尾斜杠语义与 BSD 相反**（三个用例实测）：

| 写法 | 实际结果 |
|---|---|
| `cp -R src/  dst/` | `dst/src/…` ← **仍然嵌套**（源带斜杠被忽略） |
| **`cp -R src/. dst/`** | **`dst/…`** ← ★ 唯一正确的「铺内容」写法 |
| `cp -R src   dst/` | `dst/src/…` ← 嵌套 |

旧写法曾造成 `skills/<name>/<name>/…` 嵌套副本入库、正确定位文件长期陈旧（「树里有这个文件，但内容陈旧」）。
现行 `scripts/nightly_sync.sh` 已固化三步：① 源写 `"$d."` 铺内容；② 清理嵌套副本；
③ **复制后逐文件比字节数，任一不一致即 `fail` 中止推送**。

**通用教训**：同一台机器、同一个命令，语义可能因执行环境（沙箱 shim / 容器 / 远程）而变；
**要把「每次复制后逐文件比字节数」内置进脚本**，不能留给 SOP 的人工条款。
2026-12-25 补充：`$LAB/skills` 缺失时 `for d in "$LAB"/skills/*/` 会空转并误报校验通过 ⇒
`nightly_sync.sh` 已加**技能包源回退到 `~/.workbuddy/skills`（仅 `vpipe-*`）与零目录 fail**。

---

## 关联调度治理（P3-1 / P3-2，2026-12-25）

- **补偿槽按需触发**：`nightly_guard.sh check 03:00` = 「并发锁(11) OR 当日已 release(10)」；
  `01:00` 主槽与 `force` 只看并发锁。退出码 `10` 表示补偿槽跳过而非失败。
- **静默槽知识降级**：`silent_slot_check.sh <HEAD> <release> <star> <round>` 用 `HEAD + release + star`
  作签名，连续 ≥3 槽不变（exit 20）时只记状态行、不新开 K 条目，预算转给 P1 判据实验；
  卫星源新件 / issue·PR·release 变化 / 具备零生成判据时强制不降级。
- **同步即事实**：`nightly_sync.sh` 失败必须显式报错，禁止静默降级为「仅本地提交」。

## fast_decoder 只读 bf16（K800，2026-12-26 R103 实测固化）

- **判据**：`VaeDecodeStage` 的 `fast_decoder` 键（MiniMax-H3 专用快解码器，来自 NVIDIA StreamRender-H3 的 24 层 ViT）**只接受 bf16 存储**的件。**int8_convrot repack（I8 weight + `weight_scale` F32[N,1] + `comfy_quant` int8_tensorwise）会被整件拒**，错误串 `failed to load MiniMax-H3's fast decoder from '<path>' (cannot read blocks.0.attn.to_qkv); inert`。dylib 明写「The fast decoder … Holds 3.2 GB (bf16)」——**存储是 bf16，动态 int8 GEMM 只是运行期加速（`i8_gemm`/`i8_gemm_tier`），不是存储格式**。
- **不要混淆两条读侧**：通用 comfy-checkpoint 读侧（released VAE、`vae/` 目录）**接受** int8_convrot；但**专用 `fast_decoder` 路径要 bf16**。R102 K796 曾据 header-only 对拍推断「int8 同形态 ⇒ 能过」，已被 R103 runtime 推翻（K800）——**判能否挂 fast_decoder，必须拿 bf16 件、且实跑 decode，不能凭与通用读侧的 header 相似度推**。
- **fast_decoder 路径解析**：`fast_decoder` 值里的相对路径**不按模型 bundle 目录解析**（`vae_fast/xxx.safetensors` 相对写 → `'...' does not exist; inert`）；**用绝对路径**。文件放 `<bundle>/vae_fast/`，本机认的名字是 `fast_h3_vae_v2_24l.safetensors` / `fast_h3_vae_noncausal_24l.safetensors`。
- **fail-soft 陷阱**：fast decoder 载入失败时 stage 变 `inert`（rc0、pipeline 继续），`save-video` 仍会写出**音频-only mp4**（如 27 KB / `MPEG-4 AAC` / 无像素尺寸）。**判 decode 成功：`grep -c inert` 必须为 0，且 mp4 要有视频轨**，不能只看「mp4 存在」。
- **released decoder vs fast decoder**：fast decoder 只解码 clip（多帧 latent）；**单张图（单 latent 帧）会被 `unset fast_decoder for it. Skipping` 跳过**，测它必须用多帧 clip。latent 统计仍来自 `hf_dir` 的 released VAE。

## H3 latent-upscale stage：本机 build 130 已完整跑通（K803，2026-12-27 R105 实测固化）

- **判据**：build 130 dylib 含完整 `LatentUpscaleStage` + `MetalMiniMaxH3LatentUpscaler`（3D-conv 网络，`h3-latent-upscaler/`），catalog 两条 `Efficient-Large-Model/Open-H3-Regenerate-2K(-IC)-upscaler`（family `minimax-h3-latent-upscaler`）。**官方 bf16 件 `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`（690,592,992 B / 322 张量全 BF16 / `conv_in[512,24,3,3,3]`→`conv_out[24,512,3,3,3]`）单文件直挂即跑通**：日志 `LatentUpscaleStage(...): MiniMax-H3 latent upscaler loaded in 2.15 s -- 512 channels, 18 + 18 stack entries, 661 MB held, GEMMs on matmul2d`，`pass 1: [24,7,18,30] -> [24,7,36,60] at scale 2.0000`、`480x288 px -> 960x576 px in 1.0 s`。
- **管线接法**：`generate-video` 的 **oport 0 就是 f32 [24,T,h,w] latent**（oport 1 是音频 latent）⇒ 直接 `generate-video oport0 → latent-upscale → vae-decode`。latent-upscale 的第二 iport 接一个 `model-select`（hf_dir=含 `latent_upsampler/` 的 bundle）。
- **★ 坑（hf_dir 必须绝对路径，与 fast_decoder 同族）**：`upscaler-select` 的 `hf_dir` 写相对（`lightx2v/Minimax-h3-Turbo`）→ `LatentUpscaleStage('...'): 'lightx2v/Minimax-h3-Turbo' does not exist`（model-select 把**原始 hf_dir 串**透传给 stage，按 cwd 解析，不按 `models/` 基）；**改绝对路径即通**（K800 坑①、记忆「bundle 型 stage 的 hf_dir 不可写 registry 名」同族）。
- **判成功**：`grep -c inert` 为 0 + mp4 有视频轨（本例 960×576 H.264+AAC、0.917 s、245,989 B），不能只看 mp4 存在。
- **模型源速度（K805）**：同件在 hf-mirror 社区仓（`36shui6gao`，走 xethub cas-bridge）实测 **~55 KB/s/流**（690 MB 需 ~2 h，不可行）；**ModelScope `Efficient-Large-Model/Open-H3-Regenerate-2K` 实测 ~63 MB/s（690 MB 11 s）** ⇒ 大件优先 ModelScope。社区 `_V2` F16 件 = 官方 bf16 转存（K742 lfs.oid 同），但本机评测直接用官方 bf16 件。

## AnyFlow2 `basis_weights` 8 组参考值独立校验（K816，2026-12-27 R106 实测固化，P191③ 结案）

- **判据**：上游 `tgo-app-dev/vpipe@62358c9a` 的 `tests/unit-tests/minimax-h3-anyflow2.cc`（`the_bases_are_the_references_mean_over_a_step`）给出 8 组 PyTorch float32 参考权重（每组验 `w[first]`/`w[first+1]`/`w[last]`，阈值相对误差 **< 1e-6**）。**独立复现不需编译 C++、不需下载权重**：按 `metal-minimax-h3-transformer.h:1312-1316` 的文档定义，用 64 点 Gauss-Legendre 数值积分对 128 个三角基在 `[1-raw(t), 1-raw(r)]` 上按 `d(t)/du` 加权平均，逐值对拍即可。
- **实测结果**：`scripts/p191c_basis_verify.py` 8/8 组非零区间 `[first,last]` 与 `sum(w)=1.000000000` 全吻合，**最大相对误差 3.68526e-8**（远低于 1e-6，残差量与 float32 舍入同阶）；点区间 `t=r=0.2, shift=12` → `nz=2, sum=1.000000000`。产物 `report/snapshots/r106/p191c-basis-weights-verdict.json`、`logs/r106/p191c-basis-weights.log`、上游源文件快照 `report/snapshots/r106/minimax-h3-anyflow2.cc`。⇒ **P191③ 结案**，AnyFlow2 连续基权重的数学定义与实现/参考值三方一致。
- **★★ 数值积分坑（本轮实测）**：三角基在峰 `c` 处有**导数折点**，若把一个基的积分区间 `[lo,hi]` 整段送 Gauss-Legendre，收敛仅 ~1/n²，64 点时 `sum(w)=0.99981`、相对误差 ~1.98e-4（8 组全 FAIL，看似「公式错了」）。**必须在峰 `c` 处拆成两段分别积分** ⇒ `sum=1.000000000`、误差降到 3.69e-8。**纪律**：数值法校验分段线性/三角核时，先确认积分核的光滑性并在折点分段；出现系统性 ~2e-4 偏差先查求积误差，不要急着推翻上游参考值。
- **来源**：`https://github.com/tgo-app-dev/vpipe/blob/62358c9a/tests/unit-tests/minimax-h3-anyflow2.cc` 与 `.../generative-models/minimax-h3/metal-minimax-h3-transformer.h`（committer 2026-12-22T09:55:20Z，2026-12-27 实读）。

## 两条 2026-12-27 R107 固化判据：beat-track（P175 结案）与 VAE decode tile 256 px（K817/K818）

- **P175 `beat-track` 零下载判据（K817，build 130 实跑通过）**：dylib `beat-track` 命中 1 / `beat_track` 3；官方模板 `https://raw.githubusercontent.com/tgo-app-dev/vpipe/b1b27b5b/docs/pipelines/beat-track.vpipeline`（`load-audio → audio-to-pcm(22050Hz,2ch,chunk 1s) → beat-track(mode=stream,group=4,units=time,max_latency=4) → save-text(format=json)`）。用确定性 120 BPM / 30 s / 22050 Hz 点击串（`report/snapshots/r107/p175-metronome-120bpm.wav`，无 RNG 等价固定 seed 107）三臂：`stream` 58 beats / 117.453835 bpm / 27 ms；`whole` 57 beats / 117.453835 bpm / 17 ms；`stream+bpm=120` 58 beats / 120.000000 bpm / 14 ms。节拍间隔均值 0.500058–0.500247 s（真值 0.5 s），网格误差 mean 20.29 ms / max 31.11 ms（hop=512=23.22 ms 量化）；`stream` 与 `bpm120` 节拍时刻逐值相同，重复运行 JSONL sha256 逐字节同（`6ac30173e7…`）。**判据**：① 日志 `BeatTrackStage(...): N beats in M objects; tempo X bpm`；② `stream` 重跑逐字节一致；③ **默认 tempo 117.45 bpm 是 librosa `start_bpm=120`/`tightness=100` 先验偏差（−2.12%），不是节拍时刻错；显式 `bpm=120` 只钉 tempo 字段不改节拍时刻**。⇒ **P175 关闭**，证据 `report/snapshots/r107/p175-beat-track-verdict.json`、`logs/r107/p175-*.log`、`pipelines/r107-p175-beat-*.vpipeline`。
- **VAE decode tile 恒 256 px 护栏（K818，sd.cpp #2755/#2310 上游定性）**：原始（非 Sol）MiniMax-H3 VAE decoder 的 RoPE 按 tile 归一化 `(2*(i+0.5)/N - 1)*2*pi`，发布配置 N=16（256 px）。**任何非 256 px tile（更大、更小、全帧、以及 OOM 重试折半到 128 px）都出 16 px 块网格，且 VAE flash attention 无罪**（同 tile FA on/off 网格 x2.18/y1.15 vs x2.15/y1.14、PSNR 49.6 dB）。#2755 为 docs-only，推荐 256×256 默认、不改运行时。⇒ 固化既有 K533/K554「decode tile 不得 <256 px」为「**必须恰为 256 px（16 latent token/轴）**」，并把「OOM 重试静默降质、无质量告警」列入静默失效清单。来源：`https://github.com/leejet/stable-diffusion.cpp/issues/2755`（2026-12-26）与 `/issues/2310`（2026-11-09/10，2026-12-27 实读）。

## `--gpu-thermal` verdict 三态语义（K829/K830，P43 结案，2026-12-28 R108 实测固化）

- **判据（P43 答案）**：`vpipe --gpu-thermal [MS]` 返回的一次性 JSON 里 **`verdict` 字段恰有三种取值：`idle` / `normal` / `throttled`**（R80 空载 8 次只见 `idle`，本轮真实 H3 负载把三态全部采到）。用 960×544×22 帧、8 步、seed 6、turbo LoRA 的 build 130 真跑（wall 3 m 47 s），生成期间每 4 s 采一次 `--gpu-thermal`，42 个有效样本：`normal` 28 / `idle` 10 / `throttled` 4。
- **每态的 clock/活跃度画像（ceiling 恒 1620 MHz）**：
  - `normal`：**计算受限的 denoise 相位**，`clock_mhz` 1416–1620（clock/ceiling **0.87–1.00**），`gpu_active_pct` 76–99%。
  - `throttled`：**clock/ceiling ≤0.83 且仍有高活跃**（78–97%）；本轮 4 个 thr 全落在 **VAE-decode（内存受限）相位与峰值后降温段**，clock 799–1334（比值 0.49–0.82）。
  - `idle`：低活跃度（10–33%）时出现；**也能在 denoise 中 clock 高达 1608–1618 时出现**（活跃 68–70%）⇒ **`idle` 判据看「活跃度」而非 clock 高低**。
- **`verdict:throttled` ≠ OS 热节流**：全程 42 个样本 `os_thermal_state` 恒为 `Nominal`，可见 `verdict=throttled` 是**基于 GPU clock/ceiling 比 + 活跃度**的判定，与 macOS `os_thermal_state` 解耦；且它出现在 **VAE-decode 内存受限相位**（clock 自然降到 ~800 而非降频），故「throttled」应保守解读为「clock 明显低于 ceiling 但 GPU 仍忙」，**不等于确证热降频**。
- **K643 精化**：`clock_mhz` 是瞬时采样、**负载下不必然钉在 ceiling**——denoise（计算受限）确实钉 1620，但 vae-decode（内存受限）会滑到 ~800；**判「是否被钉 ceiling」必须绑定阶段**，笼统说「负载下 clock 钉 ceiling」不成立。
- **实测产物**：`pipelines/r108-p43-gputhermal.vpipeline`、`logs/r108/p43-gen.log`（`ran for 3 m 47 s`、`inert=0`、`baked AdaLN for 8 steps (15 rows)` = 2×8−1）、`logs/r108/p43-gputhermal.jsonl`（42 有效样本 + 2 条空 `gpu-thermal` 调用）、`report/snapshots/r108/p43-gputhermal-verdict.json`、输出 `out/r108-p43-gputhermal.mp4`（251,914 B / H.264+AAC / 960×544 / 0.917 s）。峰值温度 79.8 °C（denoise 段），随后 decode 段自然降温到 ~50 °C。
- **采样坑**：个别 `--gpu-thermal` 调用返回空（无 JSON），解析时须 `try/except` 跳过 malformed 样本（本轮 44 行中 2 行 malformed）。
- **跨源不可混同（K832，R109）**：sd.cpp `#2744`（2026-12-27）报告的 NVIDIA Vulkan「每 25–45 步后 8 快 4 慢、MUL_MAT f16 38→1096 ms」是**外部框架周期性 scheduler/graph 降速**，与 vpipe `--gpu-thermal verdict=throttled`（本机 VAE-decode 内存受限相位 clock 自然下降、`os_thermal_state=Nominal`）**机制不同**，不得互相解释。

## `temporal-resample` 的 `method=rife` 判据（K840，P174 结案，2026-12-28 R109 实测固化）

- **权重与日志回显（SOP 10.2 纪律）**：`Upsampler/rife-4-25/flownet.pkl`（24,636,301 B，SHA256 `6615790efd627772917205db291f51cd392528a157ecbb2ecaeec3bff8eb6de2`，hf-mirror 35.9 MB/s 1.5 s 下载）放 `<models>/Practical-RIFE/train_log/`。日志必须有：`RIFE loaded in 1.19 s -- 5.66 M params, 5 blocks (192/128/96/64/32) at 1/16/8/4/2/1 of the frame (by block count: no RIFE_HDv3.py beside it), 4-channel features, 24.7 MB held` + `-> 48.0000 fps by RIFE, one frame per beat input, flow at scale 1, scene cut under SSIM 0.2`，否则参数未生效。
- **精度判据（确定性直线运镜夹具，480×272，24→48 fps）**：10 个合成中间帧 vs 解析精确真值 **SSIM 0.994978 / PSNR 38.463 dB / MAE 0.0898/255**；朴素帧平均基线 **0.856646 / 23.311 dB / 2.4154**（RIFE 10/10 全胜）；偶数直通帧 SSIM 0.999952。每合成帧 3.1–3.4 ms；重跑 `framemd5` 逐位一致（`3ee66c9c8b0f566826ec008fe3a6910ed228a0ecbf67c161d7d73a681ab95f36`）。
- **场景切换护栏**：日志 `frames 4 and 5 are a scene cut (SSIM 0.144 under 0.2); the times between hold frame 4` + `1 pair(s) held over a scene cut`；中间帧 idx9 与保持前帧 idx8 **逐位相同（SSIM 1.0 / MAE 0）**、与下一镜头 SSIM 0.0018 ⇒ 不跨镜头 morph。
- **坑（VideoToolbox 首帧同步）**：`load-video → video-to-rgb` 用 videotoolbox hwaccel 时，若输入 H.264 首帧不是 IDR 或 GOP 过长，会报 `decoder unsynced; dropping non-IDR AUs until next IDR` 并**静默产出 0 帧、rc=0 且 save-video 不落盘**。夹具编码须 `-g 1 -keyint_min 1`（全 IDR）；此时日志 `HW slot synced on IDR (1 AU(s) dropped)`，后续帧正常。判据必须查输出文件存在与帧数，不能只看 rc0。
- **看板修正**：P174 原标「零下载」不准确，实际需 24.6 MB `flownet.pkl`（hf-mirror 1.5 s）。来源 `https://github.com/tgo-app-dev/vpipe/blob/b1b27b5b/docs/RIFE.md` + `logs/r109/p174-*.log` + `report/snapshots/r109/p174-rife-verdict.json`。
- **P172 Qwen4 双引擎前置格式判据（2026-12-29 R110）**：判「本地能跑的量化件能否被 vpipe 读」须两步——① `du -shL` 解软链看真实体积（`~/splash-models/Qwen4-oQ3e` 首层 `du -sh` 只 23 MB，`-L` 后 29 GB）；② 读 `config.quantization` 顶层 `bits/group_size/mode` + safetensors `__metadata__.format`，再与 `vpipe --list-models` 的注册档比对。实测：oQ3e = MLX `bits:3/group64/affine`（ngram 子张量 756 例外 4bit/组32），vpipe Qwen4 注册档只有 4-bit MLX / GGUF / bf16 ⇒ 3-bit 非注册格式，且 29G>24G RAM，不能双引擎常驻对照，须下 `mlx-community/Qwen4-35B-A3B-4bit`(~17GB)。证据 `report/snapshots/r110/p172-format-probe.json`。**R111 体积再纠正（K853）**：ModelScope `mlx-community/Qwen4-35B-A3B-4bit` 逐文件累加实为 **32,179,116,329 B = 29.97 GiB（20 文件）**，非 R110 估的 ~17 GB；> 24 GB 物理内存且下完仅剩 ~18 GiB 逼近 15 GiB 红线 ⇒ P172 双引擎对照判**前置阻塞**。

## `minimax-h3-model-config` 的 `dials` 判据（K845，P170 结案，2026-12-29 R111 实测固化）

- **权重与日志回显（SOP 10.2）**：`MATLOWAI/H3-Dials` 的 `dials/h3_impact_frame.safetensors`（14,152 B，SHA256 `3e5b114618496de23209625af2a754d3a65ed40dfe30dbbb1a1a5b10dc6c3fc2`，ModelScope 直下）放任意目录，`minimax-h3-model-config` 写 `dial_dir` + `dials` 行数组。日志必须出现 `MiniMaxH3ModelConfigStage(...): ... 1 dial row(s)` 与 `GenerateVideoStage(...): 1 dial row(s)`；时间曲线还必须有 `curve 'h3_impact_frame': blended on steps 0-7, video M by latent frame [0 x2, 0.02, 0.77, 0.95, 0.52, 0.05], audio protected (the undialled branch's)` + `h3-denoise: 1 dial curve branch ran 8 forwards beside the steps' 8`，否则曲线未生效。
- **确定性基线（960×544×22f/8 步/seed 6/`autotune:false` 三处/larryvrh turbo LoRA）**：无 dial 两跑 framemd5 聚合 SHA256 逐位同（`196288ee82de7c60b6dd438883610cfb1f530038526c82490c2180f2e9a07a15`）、音频 md5 同（`8ae26f10769adeb7cef0b7362c40a407`）、SSIM 1.0 / PSNR inf ⇒ 噪声底 = 0，可归因。
- **常量档（strength 4.5）**：vs base **SSIM_Y 0.130971 / PSNR_Y 7.98411 dB**，22 帧全段被墨线冲击画替换（与官方 README 一致）；耗时 1 m 11 s，与 base 相同。
- **时间曲线档（4.5，0.5 s 脉冲，`audio: "protect"`）**：vs base **SSIM_Y 0.350287 / PSNR_Y 14.123332 dB**，SSIM 谷值集中在第 12–17 帧（0.203–0.292），其余帧 0.38–0.41；耗时 **2 m 04 s = base 1.75×**（每步多跑 1 次 dial 前向，8+8）。**两个反直觉坑**：① 曲线在 M=0 段仍非逐位无 dial（SSIM 仅 0.38–0.41，不能宣称「脉冲外零影响」）；② `audio:"protect"` 只保「用未 dial 分支的音频语义」，audio md5 仍变（`344f4803…` vs `8ae26f10…`），不得写成「音轨逐位保护」。
- 完整四臂证据：`report/snapshots/r111/p170-dials-verdict.json`、`pipelines/r111-p170-{base,base-repeat,constant,curve}.vpipeline`、`logs/r111/p170-*.log`、`deliverables/r111/r111-p170-contact-sheet.png`。社区同款 dial 用法见 ai-muninn 12-23（`h3_impact_frame` + turbo 4-step LoRA 强度 1.0）。

## TAE-H3 预览解码器判据（K855，Apple Silicon 侧，2026-12-29 R111）

- `Yaegaki1Erika/FastVideo` MLX TAEH3 与本机 `preview` 实时预览同属「近似解码、只用于预览」家族：22.7 MB `taeh3.safetensors`（11.3M fp16，temporal，`5n+2` latent → `17n+5` 视频帧，NCTHW 归一化 latent，**不可套用 full VAE 的 mean/std 反归一化**）。M4 Max 36 GB 上 37 latent→124 RGB @832×480：full VAE **107.90 s / 11.03 GiB** vs TAEH3 **1.44 s / 3.62 GiB**（≈75×，仅解码段），PSNR vs full VAE **29.86 dB**、细节变软 ⇒ **不得把 TAEH3 当作无损加速，也不得用其预览帧评最终锐度**。来源 `https://github.com/Yaegaki1Erika/FastVideo/blob/main/docs/inference/mlx_taeh3.md`（检索 2026-12-29）。

## 跳步缓存证据等级（K847 补 K771，2026-12-29 R111）

- ComfyUI v0.50.0（2026-12-23 23:44 UTC）已合并 `ForecastCache`（PR #18626，Kijai）：实验节点，float32 拟合最近 ≤4 次已算调用外推跳过的步，**音频/视频分拟合**，默认 `reuse_threshold 0.2 / start_percent 0.15 / end_percent 0.9 / max_skip 2`。**1.92× 仅是作者单次自测（50 步中 24 步预测、864×1184、8 GB 笔电 6.8 GB VRAM），数值恰等于模型调用比 50/26，非墙钟基准、无对照 EasyCache、无画质分** ⇒ 证据等级「单点作者自述」，本机 build 130 无对应读侧，不可据此规划提速预期。

## Qwen4 本地权重直挂的 3-bit 硬拒判据（K856，P172 前置判据，2026-12-29 R112 实测固化）

- **零生成判据（4.1 s 即定案）**：`text-chat` 的 `hf_dir` 指本地绝对路径、`--wired-pool-mb 12000`、`max_new_tokens=32`、`reasoning_effort="low"`，CLI 进程 exit 0 但日志报 `Error reported; skipping process, entering drain` ⇒ **「vpipe exit 0」不等于载入成功**，必须查 `failed to load model` / `model unusable`。
- **精确硬拒串**：`[WARN] [qwen] layer 2: language_model.model.layers.2.mlp.switch_mlp.: routed experts 3/3/3-bit, groups 64/64/64 (this build takes 4, 5, 6 or 8 bits at group 32 or 64, gate and up alike, one group) -- model not loaded`；紧接 `model exec failed to bind weights (architecture='Qwen4MoeForConditionalGeneration'); model unusable` 与 `TextChatStage('chat'): failed to load model`。
- **前置条件**：`~/.omlx/models/dsif2012/Qwen4-35B-A3B-Uncensored-oQ3e-mtp` 共 3260 张量 / 30,855,842,605 B，`config.quantization_config` 顶层 `bits:3, group_size:64, mode:affine`；`resource-plan` 声明 29,426 MB 权重、8,007 MB 激活 ⇒ vpipe 只接受 4/5/6/8-bit（gate/up 同宽），oQ3e 3-bit 非注册档。**因此 2026-12-29 13:43「复用本地 oQ3e 零下载双引擎」前提不成立**；替代档 ModelScope `unsloth/Qwen4-35B-A3B-GGUF` 的 UD-Q4_K_M 两分片 **35,184,587,040 B = 32.76 GiB**，或 `mlx-community/Qwen4-35B-A3B-4bit` **32,179,116,329 B = 29.97 GiB（K853）**，在 48 GiB 可用盘上均逼近 15 GiB 红线 ⇒ 须先清盘 ≥5 GiB 再试。证据 `report/snapshots/r112/p172-local-oq3e-verdict.json`、`logs/r112/p172-vpipe-load.log`。

## `silent_slot_check.sh` 第三参数口径坑（K861，2026-12-29 R112）

- 第三参数必须传 **tag SHA**（`395c86f5`）而不是 tag 名（`v0.1.130`），否则签名从 `b1b27b5b|395c86f5|321` 变为 `b1b27b5b|v0.1.130|321`，静默计数 `silent_slots` 与 `first_seen` 被**静默重置为 1**，破坏「连续 ≥3 槽 → DEGRADED」的统计。本轮误触一次并已按 tag SHA 复位；判读历史 `.silent-signature.json` 时须核签名字段形态是否一致。

## P216 / P172 终局结案：禁止下载 GGUF + 本地 oQ3e 单引擎三路判据（K862–K863，2026-12-29 19:03 用户指令）

- **用户硬约束（覆盖 R112 §9.13 的下载计划）**：不得下载 UD-Q4_K_M 32.76 GiB；「本地 oQ3e 零下载跑 vpipe vs Splash 双引擎」已由 K856 判死；如需本地 `Qwen4-35B-A3B-Uncensored-oQ3e-mtp`，仅允许 `Splash :8001 --language-only --max-memory 20G` 或 oMLX 直启；如测试失败则结束 P172。⇒ **P216 结案（撤销 GGUF 下载路线，不再轮询）**；P172 以三路终验结案。
- **K862（Splash 20G 失败）**：先 `POST /v1/models/Qwen4-35B-A3B-Uncensored-oQ3e-mtp/unload` 卸载 oMLX（HTTP 200），再按 `--offline --language-only --port 8001 --idle-release off --max-memory 20G` 启动 `local/qwen4`，权重 1.0–1.2 s 载入、反复 warmup 重试后于 34 s 失败：`maximum_prefill threw: not enough free memory to start (2012 MiB reclaimable, 2048 MiB protected for macOS, system pressure normal)`；计划表 `hard budget 20480 MiB / fixed runtime 17570.94 MiB / deficit 0`，但 prefill 实际内存不足 ⇒ 24 GB 本机上 20G 预算不稳定，不可作双引擎基准。日志 `/tmp/splash-8001.log`（19:04:40–19:05:14）。
- **K863（oMLX 直启成功）**：`POST http://127.0.0.1:8000/v1/chat/completions` 指定 `model=Qwen4-35B-A3B-Uncensored-oQ3e-mtp`、`temperature=0`、`max_tokens=64`、随机 nonce `63d30e2fcd`，精确返回 `R113P172OMLX`；`model_load_duration=6.57 s`、`time_to_first_token=0.44 s`、`generation_duration=0.75 s`、`generation_tokens_per_second=76.42 tok/s`、57 completion tokens（45 reasoning）、`finish_reason=stop`。证据 `report/snapshots/r112/p172-omlx-serving.json`。
- **终局口径**：三路 = A vpipe build 130 直挂 3-bit **硬拒（K856）** / B Splash 20G **prefill OOM（K862）** / C oMLX 直启 **通过（K863）** ⇒ 本地 oQ3e 仅 oMLX 单引擎可用，vpipe 侧与 Splash 侧均不可用，双引擎对照在禁下载约束下无合法实现 ⇒ **P172 结案关闭，不再轮询**；仅事件触发重启（build ≥131 放宽 3-bit 门限，或用户另行授权下载 4-bit/GGUF）。快照 `report/snapshots/r112/p172-final-verdict.json`。

## P217 结案：dylib 读侧零生成判据法 + pi-H3 DWD 全精度适配器门限（K864–K865，2026-12-29 R113）

- **判据方法（零下载、零生成，<1 s）**：对 `"/Applications/Vpipe Manager.app/Contents/Frameworks/libvpipe.0.dylib"`（80,414,400 B，SHA256 `cd73ba6de5bb404822c3a9c4d5a05309f7c45ea62d9c93165abc59c91c6fe0c8`）抽取 ≥4 字符 ASCII 可打印串，按正则分组统计并留样本；快照 `report/snapshots/r113/p217-dylib-dwd-scan.json`。**这是判断「社区新件是否被本机 build 读取」的第一道零成本闸门**，先于任何下载决策。
- **P217 否决（K864）**：`Ref2VA-DWD` / `dwd_ref2va` / `native1088` / `ModelsLab` 命中 **0**；10 个 `1088` 命中全部无关（GEMM `dense_gemm_mma_splitk32_n128x256_k1088_f16`、`TaoMate-H3 was validated at a 480, 768 or 1088 short edge`、1080p refiner 到 `1920 x 1088`）⇒ **不下载 `ModelsLab/MiniMax-H3-Native1088p-DWD`（1.7 GB）**，二手 PSNR 33.59 dB / LPIPS 0.0131 不并入本机能力，P217 结案。
- **K865 反向发现（P218 登记依据）**：同次扫描命中 **29 条 DWD 读侧串**，证明 build 130 **原生支持 pi-H3 DWD（仅 FL2VA）**：注册表 `Lakonik/pi-H3-{1.5-,}{2,4}step-dwd`、`minimax-h3-dwd-head`、`VaeDecodeStage::planned_dwd_head` / `dwd_head_label`、`dwd_pixel_refiner.: blocks.*, feature_expand, register_tokens, norm_out, proj_out, first_frame_proj_out`、`a DWD head decodes features, not latents`、`DWD features need ComfyUI's pruned DiT`。
- **★ 采购硬门限（K865）**：dylib 原文明确拒绝 INT8 ConvRot 副本——`a pi-Flow adapter whose {} whole tensors are not in the diffusers spelling this reads (first: {}) -- pi-H3's int8 ConvRot copies are ComfyUI's; use the full-precision adapter (pi_h3_<N>step[_dwd]_adapter/)`。ModelScope `Lakonik/pi-H3` 4 个 DWD 文件**全部是 2,192,176,240 B 的 INT8 ConvRot 版** ⇒ 直接下载 ModelScope 必然加载失败；R114 必须先备齐 **HF 全精度 `pi_h3_1_5_4step_dwd_adapter/diffusers_pytorch_model.safetensors`**（或等效 diffusers 拼写全精度镜像），并先跑零生成件头/张量名判据。
- **P218 异机可行性锚点（K871，非本机实测）**：`wittech/mmh3` 的 Metal DWD 在 **M6 24 GB / 672×384 / 73f / 2 步**下达 **54.5–61.8 s**（输出段 2.1 s vs PDMD 11.1–11.6 s），DWD 为 16-px patch + 8 Sol 块、每 5 latent→17 帧 + 2 latent 尾→5 帧、仍保留 audio VAE decoder；CUDA refiner vs FP32 参考 PSNR **80.66 dB（FP16）/ 52.49 dB（INT8 ConvRot）**；DGX Spark 1344×768/124f DWD 2 步 INT8 总 38.19–38.44 s。⇒ 24 GB Apple Silicon 上 DWD 路线有强异机证据，但属 mmh3 非 vpipe 实现，必须本机复现后才可采信。

- **★ P218 前置阻塞解除（K872–K873，2026-12-30 零下载 header 判据，更正 K865「ModelScope 仅 INT8 ConvRot」）**：① **ModelScope `files` API 判件必须 `Recursive=true`**——非递归只列顶层散件（R113 踩此坑，漏看 8 个 `pi_h3_*_adapter/` diffusers 子目录）。② **全精度 DWD 适配器实存**：`Lakonik/pi-H3/pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors` = **3,806,541,560 B / 456 张量全 F16**，含 `dwd_pixel_refiner.{blocks(96),register_tokens,feature_expand,first_frame_proj_out}`+`dwd_norm_out`+`proj_out`/`audio_proj_out`+342 LoRA `transformer_blocks`，零 `weight_scale`/`comfy_quant`。③ **判定法**：`curl -r 0-7` 得 uint64 header_len（此件 54,768）→ `curl -r 8-(7+header_len)` 取 header JSON → 按顶层模块聚合，DWD 看 `dwd_pixel_refiner.*` 子键齐备且无 int8 标尺；对拍 dylib 字符串。④ **registry 已一等注册** `Lakonik/pi-H3-{4step,2step,1.5-4step,1.5-2step}{,-dwd}` + 基座 `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` ⇒ 权重无需手工拼装，按 registry `hf_path` 解析。⑤ 剩余待验：pruned bf16 基座体积/URL（ModelScope files 该 id 0 条、HF API 空 SOP 14.10）→ 组装 DWD 管线（`generate-video→VaeDecodeStage` 走 DWD 像素头跳 vae-decode）跑 DWD vs VAE 两臂。

## P218 基座体积实测校正：pruned bf16 = 37.46 GiB（非 4–12 GB）+ 轻量量化备选 + 文本编码器本地复用（K877，2026-12-30 R115）

- **判件来源用对 repo id**：registry supplement `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` 的 `hf_path` = **`Comfy-Org/MiniMax-H3`**（不是带 `-pruned-bf16` 后缀的名字）。ModelScope `files?Revision=master&Recursive=true` 该 repo **48 files** 实读。
- **★ 体积实测（R114 计划写「~4–12 GB」低估 3–9×，据此下盘会误判可跑）**：
  - `diffusion_models/minimax_h3_fl2va_pruned_bf16.safetensors` = **40,225,724,176 B = 37.46 GiB**
  - `…pruned_int8_convrot.safetensors` = 20,970,379,616 B = **19.53 GiB**
  - `…pruned_fp8_scaled.safetensors` = 20,958,205,608 B = **19.52 GiB**
  - `…pruned_w6a8.safetensors` = 15,983,746,636 B = **14.89 GiB**
  - DWD 适配器 `pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors` = 3,806,541,560 B = **3.55 GiB**
- **★ 磁盘判决（46 GiB 可用时）**：bf16 路径 37.46+3.55 = 41 GiB → 余 ~5 GiB **< 15 GiB 阈值 ⇒ 磁盘阻塞**；int8_convrot 路径 19.53+3.55 = 23.1 GiB → 余 ~23 GiB 可行（**前提**：DiT loader 接受 int8_convrot pruned 基座 + bf16 DWD 适配器组合，R116 实测）。
- **★ pruned_bf16 基座结构（Range header 实读，hlen 55,976 B）**：532 张量，**50 blocks（max idx 49）**，`BF16 420 / F16 102 / F32 10`，模块 `blocks.*`(500)+`token_refiner`(17)+`final_layer`(7)+`audio_patch_proj`(2)+`video_patch_proj`(2)+`condition_proj`(2)+`rope`(1)+`adaln_t_table`(1)，用 `blocks.N.attn.qkv_proj` 融合 QKV ⇒ 确认 50 块 pruned DiT，契约（K876）吻合。
- **★ 文本编码器无需下载**：本地 `local/MiniMax-H3-FL2VA-8bit/text_encoders/`（6 分片 ~28.6 GiB Qwen3VL-32B 8-bit + tokenizer + model.safetensors.index.json）可直接复用；ModelScope bf16 版 `text_encoders/qwen3vl_32b_minimax_h3_bf16.safetensors` 51.5 GiB **不必下**。
- **测速**：ModelScope 本轮 29.4 MB/s（16 MiB range，0.57 s）⇒ 37.46 GiB ≈ 22 min，**时间是次因，磁盘是主因**。大件先测速（Memory feedback_large-file-source）。
- 证据：`report/snapshots/r115/p218-base-sizing-verdict.json`。

## P218 结案：int8_convrot pruned 基座 + 全精度 DWD 适配器（K879–K881，2026-12-30 R116）

- **★ R115 悬置风险判死（读侧 + 实跑双证）**：dylib 已一等内置 `Comfy-Org/MiniMax-H3-FL2VA-pruned-int8-convrot` 与 `diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors`，字符串 `pruned DiT, int8 ConvRot (Comfy-Org; pi-H3's base)`；上游官方 `docs/pipelines/pi-h3-text-to-video.vpipeline`（commit `b1b27b5b`）的 `generate-video.dit_dir` 正是该 supplement，`vae-decode` 阶段内调用 DWD 像素头。件头 Range 实读（hlen 95,416 B）：**932 张量 / F32 210·BF16 220·F16 102·I8 200·U8 200**，`adaln_t_table` 1、`comfy_quant` 200 + `weight_scale` 200、`blocks.*.attn.qkv_proj.weight` 102 ⇒ 满足 K293 `comfy_saved` 判据。**实跑 50 块流式 DiT 加载成功**（`MiniMax-H3 DiT streams its 50 blocks`）⇒ 不必清盘走 37.46 GiB bf16。
- **★ 两处路径坑（P218 组装必记）**：① `generate-video.dit_dir` **不接受 registry supplement 名**（`cannot open Comfy-Org/...`），须传**绝对路径**到 `.safetensors`；② `minimax-h3-model-config.lora` **不接受 registry supplement 名**（`neither a file, a registered model, nor a directory -- generating WITHOUT that adapter`），须传**绝对路径**到 `diffusion_pytorch_model.safetensors`（或已注册目录）。
- **★ 适配器选型（K865 拒串的件头对照）**：`pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors`（59,144 B / 544 张量 / 44 `comfy_quant`）是 ComfyUI 版，vpipe 明确拒；正确件 = `pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors`（54,768 B / **456 全 F16** / 含 `dwd_pixel_refiner.{feature_expand,first_frame_proj_out,register_tokens,norm_out,proj_out,blocks}` + `dwd_norm_out.linear.{bias,weight}`）。对照臂（VAE 解码）= `pi_h3_1_5_4step_adapter/diffusion_pytorch_model.safetensors`（503,383,808 B）。
- **★ 两臂实跑判据（960×544 / 22f / 24fps / 4 步 / seed 6 / `autotune:false` / shift 12.0+3.0）**：DWD 臂日志 `VaeDecodeStage('vae-decode'): DWD pixel head from '...' in 1.0 s -- 8 layers over 5376-wide features, 1123 MB held; GEMMs matmul2d, attention matrix-core flash`；`emitted MiniMax-H3 DWD features #1 -- video [24, 7, 34, 60] ... + audio [2, 32, 37]`；总 **36.0 s**（denoise 27 s）vs VAE 臂 **42.7 s**（denoise 28 s + 加载原生视频 VAE 解码）⇒ **−6.7 s / −15.7%**；SSIM All **0.910443**（Y 0.883450）、PSNR avg **30.243008**；印相 0/11/21 帧目检一致。注意 A 臂先跑（冷）、B 臂后跑（暖），方向保守；非同 seed 逐位对照，不外推到长片。
- 证据：`logs/r116/p218-int8-header-verdict.json`、`logs/r116/p218-verdict.json`、`logs/r116/p218-{A-dwd,B-vae}.log`、`deliverables/r116/p218-contact-sheet.png`。


## R117 · 2026-12-30 P198 结案判据（TaoMate-H3 3-step streaming，K885–K886）

- **零下载件头判据（K885）**：ModelScope `TaoLiveAIGC/TaoMate-H3/adapter_model.safetensors`（2,480,974,080 B；SHA256 `a3ede4a1dce7030adc738fd8926ffd090e1b92e7f38d569626a35a553c0409ad`；header 43,256 B）实读 **417 项 = 1 `__metadata__` + 416 F32 rank-128 `lora_a`/`lora_b`**，覆盖 `blocks.0..49`（50 DiT 块）+ `token_refiner.blocks.0..1`（2 块），每块 8 个投影（`attn.qkv_proj`/`attn.out_proj`/`mlp.fc1`/`mlp.fc2` 各 a/b）；`__metadata__ = {format:pt, weight_source:generator_ema, optimizer_step:3000}`；`adaln` / `comfy_quant` / `weight_scale` 全 **0** ⇒ 非 INT8 ConvRot 拒族。**关键措辞纠正**：权重文件内**没有** `taomate_kv` 张量（0 命中）——`taomate_kv` 是 vpipe 运行时 clean-KV 缓存选项（`auto/bf16/int8/memory`），§9.18 原写「张量含 taomate_kv」不成立，判据应以 `lora_*` 416 张量 + 无量化标尺为准。
- **实跑判据（K885/K886，864×480 / 124f = 5 s / seed 6 / `autotune:false` / `i8_gemm:true` / shift 12.0+3.0，基座 `minimax_h3_fl2va_pruned_int8_convrot.safetensors` 绝对路径）**：日志精确命中 `runtime LoRA '...' -- 208 modules at scale 1, rank <= 128`、`adapter factors stream with their blocks -- 1137 MB spilled (200 projections), 22 MB held for the streamed block`、`adapter slot 0 is TaoMate-H3's 3-step streaming adapter`、`taomate: clean-KV cache 13188 rows x 50 layers on disk, 8-bit (groups of 64), read a layer ahead through two 266 MB slots`、`TaoMate-H3 done -- 25 forwards, video [24, 37, 30, 54], audio 207 latents, cache 532 MB in memory, 9673 MB on disk at most`；`steps` 被忽略（方法自身每 chunk 3 步 + commit）。
- **磁盘/I/O 预算（K886）**：默认 `taomate_kv:auto` 落盘 8-bit（groups of 64），单 5 s 请求缓存文件峰值 **9673 MB**，forward 回读 **79793 MB（≈8.25× 峰值）**、commit 写入 **11186 MB**；4 chunk 各 40.1/39.3/44.6/26.0 s，音频 teacher 9 forwards 19.7 s，视频段 150.1 s，总墙钟 **3 m 49 s**；wired pool 顶满 14952 MB，DiT residency 31/50 块（12105 MB）。⇒ 24 GB 机器上跑 TaoMate 需预留 ≥10 GiB 缓存盘空间与 ~3–4 min/5s 预算；不要把官方 8×H20 的 11.45× 加速外推到本机。
- 证据：`report/snapshots/r117/p198-verdict.json`、`logs/r117/p198-taomate.log`、`deliverables/r117/r117-p198-taomate.mp4`、`deliverables/r117/r117-p198-contact-sheet.png`。来源：GitHub API 官方流水线 `docs/pipelines/minimax-h3-taomate.vpipeline`（`b1b27b5b`）+ ModelScope files/Range API（2026-12-30 实读）。


## R117-补 · 2026-12-30 语音语义验收判据与 TaoMate 音频 babble 归因（K893–K895）

- **语音验收必须用 ASR 逐句核对（K894 ★★★）**：R117 P198 交付后用户反馈「视频语音不正确」，抽音频做 ASR（AudioTranscribe）发现输出是与提示词**完全无关**的中文幻听词（原文期望「护肤瓶直播讲解」，ASR 实测「的财我们上完费乖，但你也高吃啊，400送肥的快」）。**判据**：① `ffmpeg -i MP4 -vn -acodec pcm_s16le -ar 32000 out.wav` 抽音频；② ASR 转写后逐句比对提示词语义；③ 响度仅证明「有内容」不证明「语义对」——四版 mean_volume −10.6/−10.6/−10.5/−17.3 dB、max 近 0 dB，全是有内容的 babble 而非静音。**不得用「mp4 有音轨 / 响度正常 / 无报错」判语音正确**。
- **三轮配置对照证伪「配置错误」假设（K894 ★★★）**：① pruned DiT(`minimax_h3_fl2va_pruned_int8_convrot`)+`i8_gemm:true`（原 P198）→ 乱码；② 官方完整 8bit 基座 `local/MiniMax-H3-FL2VA-8bit` + 无 `dit_dir` 无 `i8_gemm`（官方配方）→ 乱码；③ **标准 FL2VA 28 步全去噪**（`taomate:off` 不挂 LoRA，音频与视频由基座联合去噪、完全绕开流式 teacher，日志 `baked AdaLN for 28 steps`）→ **仍乱码**。⇒ **语音语义错误不是配置错误，也非 TaoMate 流式专属**；是 H3 音频语义生成在本机提示词下产出**非语义 babble**，印证 K820 记录的「Whisper 静音片幻听」现象在真实有声片段上同样出现。
- **`i8_gemm` 会耦合 clean-KV 缓存位宽（K893 ★★）**：fix1 单变量对照（仅把 `i8_gemm` 从 true 改 false，其余全同）显示 TaoMate clean-KV 缓存从 **8-bit**（`8-bit (groups of 64)`, two 266 MB slots）变为 **bf16**（`bf16`, two 500 MB slots, 1293 MB held）。⇒ **`i8_gemm` 不只是「有损加速」，它还改变运行时 KV 缓存的表示位宽**；要干净对照必须同时记录缓存位宽行，不能假设「关 i8_gemm 只影响 GEMM」。
- **修正路径（写入技能的可执行配方）**：要**语义正确**的语音，本机当前**无可靠的纯生成通路**（TaoMate 流式 audio teacher 与标准 FL2VA 联合去噪均产 babble）。可行方向：① 提示词改写为明确的 `<d>` dialogue 只留一句台词，降低描述占比（K555/P155 方向，待复现）；② 生成**静音**音轨后用外部 TTS 合成语义语音再合入（vpipe 音频与视频分流，可先 `VAEDecodeAudio` 解静音/占位再替换音轨，K810/K820 思路）；③ 换自带语音的参考音频走 Ref2VA（`attach_audio`）。在拿到语义正确的样例前，**交付前务必 ASR 自检并如实标注「音频为非语义 babble」**。
- 证据：`deliverables/r117/r117-p198-{taomate,fix1-no-i8gemm,fix2-official-base,fix3-standard-fl2va}.mp4` + 对应 `logs/r117/*.log` + 印相 `*-contact-sheet.png`（fix2/fix3）；ASR 转写见本报告 18.117+ 与 daily-knowledge。


## R118 · 2026-12-31 P213 结案判据（社区 degrid VAE 实跑否决，K896–K898）

- **★ 零下载件头判据（通过，但只是「同架构变体」）**：HF `anyMODE/minimax-h3-fl2va-turbo-8step/resolve/main/minimax_h3_video_vae_degrid_r4_fp16.safetensors`（5,207,806,368 B，2026-12-30T23:47:06Z 更新；SHA256 `2a03b3bb2eca416a9588402470a9946de88e208f3b27a7f6e7f18e12ea2bbd98`）Range 实读 header 64,200 B = **562 全 F16 张量**（无 `__metadata__`），36 个 `decoder.transformer_blocks.0..35` + `encoder.down.*` + `quant_conv`/`post_quant_conv`，与本机官方 `local/MiniMax-H3-FL2VA-8bit/vae/minimax_h3_video_vae_fp16.safetensors`（5,207,808,496 B，SHA256 `7c1f1314...`，562 F16，header 66,328 B）**张量名/dtype/shape 562/562 全同、数据区字节数同为 5,207,742,160**，但 SHA 不同 ⇒ 真改权重的同架构变体，非旁挂 LoRA；官方件 `__metadata__.minimax_h3_video_vae` 含 `latents_mean/latents_std/vae_clip_length/vae_token_drop/source_config`，degrid 件全部缺失。
- **★ 读侧/挂载判据（踩坑固化）**：① 本机 `libvpipe.0.dylib`（77 MB，Dec 9）**无 `degrid` 字符串**，但 recognize `vae/minimax_h3_video_vae_*.safetensors` 命名与 `MetalMiniMaxH3VideoVae: ViT decoder, 36 blocks`；② `model-select.hf_dir` 指向自建根（即使按官方 `vae/video_vae/{config.json,diffusion_pytorch_model.safetensors}` 布局 + 硬链权重）仍报 `AudioVaeDecodeStage ... holds no audio VAE` 与 `VaeDecodeStage ... no readable checkpoint under <root>`；③ **正解**：`model-select` 保持官方 `local/MiniMax-H3-FL2VA-8bit`，在 `vae-decode` 上**去掉 model-select iport** 并设 `config.hf_dir` 为独立 VAE 目录；因 degrid 件缺 `__metadata__`，必须外部提供 `config.json`（`_class_name=MiniMaxH3VideoVAE` + 从官方件 `__metadata__` 提取的 `latents_mean`/`latents_std`/`vae_clip_length`/`vae_token_drop`/`source_config`，2,049 B），日志确认 `VaeDecodeStage('vae-decode'): loading the MiniMax-H3 video VAE from '<dir>'` 且 `0/15→14/15` decode 完成。⇒ **「社区改权重 VAE 缺 `__metadata__`」的通用挂载法**：外层 `config.json` 补 latent 统计，不要试图伪造 model-select 根。
- **★ 实跑 A/B 判决（960×544 / 22f / 24fps / 4 步 / seed 6 / `autotune:false` / shift 12.0+3.0，同 `int8_convrot pruned DiT` + pi-H3 1.5 4-step LoRA 绝对路径；A=degrid，B=官方 released，两侧仅 VAE 目录不同）**：A 44.45 s / 248,690 B，B 44.92 s / 245,083 B；**两臂音频解码 md5 逐位相同（`2807ef28591881ac93dddb6ca2d090cd`）⇒ 去噪 latent 完全相同，像素差异 100% 来自 VAE 权重**；SSIM Y **0.788182** / All 0.829772、PSNR Y 24.199614 / avg **25.471946**，22 帧 framemd5 全不同 ⇒ **degrid 改写了画面而非去网格**。双口径（SOP 14.1）：中值滤波后纹理量 A **2.2948/2.8484/2.7989** vs B **3.6199/3.4430/3.6382**（f0/f11/f21，降 17–37%）、颗粒量 A 0.8058/1.1501/1.1236 vs B 1.0748/1.0059/1.1415；印相目检 A 明显更糊、运动残影/涂抹更重，B 边缘更干净；A 的 16 px 行周期高频占比 0.0816/0.0843/0.1046 vs B 0.0099/0.0033/0.0108（8–26×），未见网格伪影改善反而条纹化。⇒ **P213 结案否决，不替换本机 released VAE**。
- **★ 三物件名分层（K897，勿再混为一谈）**：① released 视频 VAE（562 张量 / 36 块）用**重叠 256 px tile + 7 帧 chunk + cross-fade**（网格/接缝来源，官方 `docs/MINIMAX-H3.md` b1b27b5b 行 4537–4547）；② `fast_decoder` = `Open-H3-Regenerate-2K-fast-vae` 的 24 层蒸馏 ViT（6.5 GB，无 tile 无重叠，M4 Pro 3.6× faster，~30 dB 偏离 released，124f@2K 工作集 12.2 GB）；③ 社区 `degrid_r4_fp16` = 36 层 released 架构改权重，**不是 fast_decoder，也不是去 tile 机制**。
- 证据：`report/snapshots/r118/p213-degrid-header.json`、`report/snapshots/r118/p213-verdict.json`、`logs/r118/p213-{A-degrid,B-released}.log`、`deliverables/r118/p213-contact-sheet.png`、`pipelines/r118-p213-{A-degrid,B-released}.vpipeline`、`scripts/r118_p213_analyze.py`。


## R119 · 2026-12-31 判据修订：P219 结案修正 K894/K895（与 18.117+ 节冲突，按本轮量化证据修订）

- **★ 冲突与修订**：R117-补 K894 据三轮叙述式提示词得出「本机无可靠纯生成语义语音通路（K895）」。R119 P219 两臂对照（同 seed 6、同模型、同配置，仅对白写法）证明**根因是提示词未用 H3 原生 `<d>` 标记**：A 臂 `<d>[English] I just got this mug, and I love it.</d>` 的 ASR 逐字命中目标台词（mean −28.5 dB / max −8.9 dB / audio md5 `0c7d92be513315bebf0ebb6c3232f7ef`），B 臂叙述版 ASR 为幻听 babble（mean −53.9 dB / max −28.0 dB / audio md5 `0a6c85dbe58be7bbaed397762a101a5a`）。⇒ **修订 K895：本机存在可靠纯生成语义语音通路，条件是严格使用 `<d>` 对白语法（K904）**；K894 的「ASR 逐句比对判据」继续有效且为硬性要求。
- **★ P220 零下载读侧判据（通过，待 R120 实跑）**：`libvpipe.0.dylib`（80,414,400 B）命中 `fast_decoder`、`minimax-h3-fast-vae`、`Efficient-Large-Model/Open-H3-Regenerate-2K-fast-vae`、`vae_fast/fast_h3_vae_noncausal_24l.safetensors`、`VaeDecodeStage('{}'): fast_decoder '{}': {}; inert`、`'{}' is not MiniMax-H3's fast decoder ...`；HF `Open-H3-Regenerate-2K/tree/main/vae_fast` = **6,471,256,328 B**，Range 件头 28,576 B = **297 全 F32 张量**（`blocks.*` 24 层 + `x_embedder`/`register_tokens`/`norm_out`/`proj_out`/`post_quant_conv`，无 `__metadata__`），数据区 6,471,227,744 B。独立的 `Efficient-Large-Model/Open-H3-Regenerate-2K-fast-vae` 模型页返回 401，实际文件在公开 `Open-H3-Regenerate-2K`。⇒ 挂载需按 K898 补外部 `config.json` latent 统计（`fast_decoder` 走 registry 键或目录/文件路径）。
- **★ 接线坑（SOP 10.7 再印证）**：`vae-decode` 去掉 `config.hf_dir` 改走默认 released VAE 时，**必须把 `model-select` 接进 `vae-decode` 的 iport 1**；否则报 `VaeDecodeStage('vae-decode'): no model ... inert`，`save-video` 仍 rc=0 但**只写出音频轨**（0 视频流）。验收须检查「H.264 视频流存在 + 124 帧 framemd5」，不能只看 exit code。
- 证据：`report/snapshots/r119/p219-verdict.json`、`logs/r119/p219-*.log`、`pipelines/r119-p219-*.vpipeline`。


## R120 · 2026-12-31 判据修正：`fast_decoder` 无需外部 config.json（K910，修正 R119/K903）

- **R119 推断**：「P220 挂载需按 K898 补外部 `config.json` latent 统计」。
- **R120 修正（dylib 原文）**：`libvpipe.0.dylib` 明写 `fast_decoder` 接受「a registry key, its directory or the .safetensors」，且「**the latent statistics still come from `hf_dir`'s VAE**」⇒ 保留 `model-select` 接 `vae-decode` iport 1（提供 released VAE 的 latent 统计）即可；**不另造外部 `config.json`**。
- **PASS/FAIL 判据**：日志须命中 `VaeDecodeStage('vae-decode'): MiniMax-H3's FAST decoder (lossy) from '...' in {:.1f} s -- 24 layers, ... MB held` 且非 `inert`；产物须含 H.264 视频流 + 22 帧 framemd5（K909）；画质按 SSIM/PSNR + 纹理量/颗粒量双口径 + 16 px 行周期能量裁决。
- **★ P220 实跑判决（K917，PASS）**：上述判据全命中（`in 2.3 s -- 24 layers, 3086 MB held`）；两臂音频 md5 同 `2807ef28…` ⇒ 同 latent；SSIM Y 0.987732 / PSNR avg 41.436107，纹理量 ±5% 内、16 px 行周期无反升、墙钟 44.9 s vs 49.7 s（−9.7%），印相无接缝。P220 已结案，不复跑核心两臂。

## R121 · 2026-12-31 判据补充：TaoMate clean-KV 内存门槛与 Splash 互斥（K918）

- **官方 vs 本机交叉印证**：`docs/MINIMAX-H3.md` @ `b1b27b5b`（§Three steps, streamed — TaoMate-H3 / Memory: the cache lives on disk）实测 832×480 8-bit：文件峰 9.3 GB、5 s 写 10.8 GB、读 77 GB；24 GB M5 Pro 上 `taomate_kv:auto`(disk) 约 3½ min/5 s，`taomate_kv:memory` 约 10 m 42 s（34.5 s/chunk forward，~10 GB 压缩 + 3 GB swap）。R117 本机 864×480 实测 峰值 9673 MB / 回读 79793 MB / 写 11186 MB / 墙钟 229 s，与官方量级差 4–9% ⇒ **官方磁盘缓存账在本机成立**。
- **★★★ 预检硬门槛（vpipe 主动拒跑，非 OOM 崩溃）**：`taomate_kv:auto` 864×480 需 reclaimable RAM ≥ ~2730 MB（5110 行 forward scratch 2635 MB + 5% 余量）；`taomate_kv:memory` 864×480 需 cache 18,321 MB + scratch ≈ **20,229 MB reclaimable RAM**。24 GB 机器上 `memory` 档实际上不可行（系统 + 模型本身占 >3.8 GB）；若另有 20 GB wired 引擎（如 Splash `local/qwen4` 20G 预算）常驻，连 `auto` 档都会被预检拒绝（SHORT BY 1351 MB）。
- **操作纪律**：本机跑 vpipe 生成前先确认 `vm_stat` 的 `Pages wired down < 0.5M`（或停 Splash：`bash ~/splash-test/splash-stop.sh`），跑完用 `bash ~/splash-test/splash-start.sh` 恢复；判据日志为 `taomate: clean-KV cache 13188 rows x 50 layers on disk, 8-bit (groups of 64), read a layer ahead through two 266 MB slots`（auto）vs `clean-KV cache in memory, 18321 MB`（memory）。
- **证据**：上游 `https://raw.githubusercontent.com/tgo-app-dev/vpipe/b1b27b5b/docs/MINIMAX-H3.md`（2026-12-31 实读）、本机 `logs/r121/p198ext-{A-auto,B-memory}.log` 首跑预检拒绝行与 R117 P198 实跑。

## R121 · 2026-12-31 P198 延伸实跑判决：memory 档否决、`<d>` 修复 TaoMate 流式语音（K925–K926）

- **A 臂 `taomate_kv:auto`（PASS）**：864×480/124f/seed 6/`i8_gemm:true`/`autotune:false` + `<d>[English] I just got this mug, and I love it.</d>`，4 m 21 s（261 s），命中 `clean-KV cache 13188 rows x 50 layers on disk, 8-bit (groups of 64), read a layer ahead through two 266 MB slots`；缓存峰 9673 MB / 回读 79793 MB / 写 11186 MB（与 R117 逐值一致，与提示词无关）；1,424,289 B、124 帧、音频 md5 `6ca4b8ebf587236c0058fe05d8a1d84d`、mean −27.8 dB，**ASR 逐字命中** ⇒ `<d>` 语法同样修复 TaoMate 流式 audio teacher 语义语音（扩展 K902/K904，解除 P198 babble 限制）。
- **B 臂 `taomate_kv:memory`（REFUSED）**：命中 `clean-KV cache in memory, 18321 MB`，但预检要求 reclaimable RAM ≥ 20,229 MB；Splash 在时 2310 MB（SHORT 17918 MB）、停 Splash 后 15769 MB（SHORT 4459 MB）⇒ **24 GB Mac 上不可用**。PASS/FAIL 判据：日志 `Error reported` + 无产物即预检拒绝，即便 rc=0。
- **K926**：`~/splash-test/splash-start.sh` 在 `set -u` 下 `$PID` 紧跟中文全角逗号触发 bash 3.2 变量吞字，改 `${PID}`/`${LOG}` 修复；跑 vpipe 生成前须停 Splash、跑完恢复。
- 证据：`report/snapshots/r121/p198ext-verdict.json`、`logs/r121/p198ext-*.log`、`deliverables/r121/r121-p198ext-contact-sheet.png`。

## R122 · 2027-01-02 中文对白 ASR 验收判据固化（K935，P219 延伸结案）

- **判据**：中文台词验收仍坚持「抽 PCM/音轨 + ASR 逐句逐字比对」（K894/K902），但**不再要求必须 `<d>`**；`(S1) says: [中文] <逐字台词>`（无 `<d>`）在本机 seed 6 下 ASR 16/16 逐字命中，`<d>[Chinese] …</d>` 16/17（开头多「那」1 字），两者均属语义通路；叙述版仍判 FAIL（幻听 babble，mean −42.5 dB，较语义版低 ~16–20 dB）。
- **对照设计纪律**：A/B 若同时改变 `<d>` 包裹与语言标签 `[Chinese]`/`[中文]`，只能裁决「是否需 `<d>`」，不能推出「两种语言标签等价」；须单变量隔离复测（R123）。CER 计算应含增字（A 的「那」计 1 字错误，不能只看目标子串出现）。
- 证据：`report/snapshots/r122/p219ext-verdict.json`、`scripts/r122_p219ext_{make_pipelines,run,analyze}.py`。

## R123 · 2027-01-02 `<d>` 读侧判据与中文对白单变量隔离纪律（K936）

- **读侧判据（零生成，用于判断「`<d>` 是真特殊 token 还是普通文本」）**：① 读模型 `text_encoder/tokenizer.json` 的 `added_tokens` 最大 ID 与 `model.vocab` 是否含 `<d>`；② 读 `tokenizer_config.json` 的 `additional_special_tokens`；③ `strings libvpipe.0.dylib | grep -E '151669|151670'`；④ 对照上游 `docs/MINIMAX-H3.md` 是否文档化 `<d>`。本机 build 130 实测：vocab 151643 / added_tokens 26（末 151668 `</think>`）、`<d>` 仅在 `additional_special_tokens`、dylib 无 151669、上游 docs 无 `<d>` ⇒ 判 `<d>` 在 vpipe 侧为 3-token 普通文本线索，不是 ComfyUI 原生 151669 单 token（K936）。判据不可跨实现外推。
- **单变量隔离 + 双 seed 纪律**：R122 的实验同时改 `<d>` 与 `[Chinese]`/`[中文]`，只能裁决「是否需 `<d>`」；R123 矩阵固定 seed 6 与 864×480/124f/4 步/`autotune:false`，用 A6 `<d>[Chinese]</d>` / B6 `<d>[中文]</d>` / C6 `[Chinese]` / D6 `[中文]` 构成 2×2 正交（`<d>` × 语言标签），另以 E6 验 `</d>` 后中文描述是否念出，并用 seed 42 复跑胜出两臂消除单 seed 风险（SOP 10.1 / K929）。**CER 必须计入增字**（如句首多「那」计 1 错，不得只看目标子串出现）。
- **R123 实跑裁决（K943，2027-01-02，零下载，5 新臂 + R122 两锚点，864×480/124f/4 步/`autotune:false`/`i8_gemm:true`）**：seed 6 正交 A6 `<d>[Chinese]</d>` 与 B6 `<d>[中文]</d>` ASR 同为 `那我刚收到这个杯子，真的太喜欢了。`（16/17、CER 0.0625），C6 `[Chinese]` 与 D6 `[中文]`（无 `<d>`）同为 `我刚收到这个杯子，真的太喜欢了。`（16/16、CER 0）⇒ **`<d>` 包裹是句首增「那」的唯一主效应，`[Chinese]`≡`[中文]`**；seed 42 复跑 A42 `<d>[Chinese]</d>` 与 D42 `[中文]` 均逐字命中（CER 0）⇒ `<d>` 致「那」为 seed 6 条件，不可外推为必然；E6 `<d>[Chinese] …</d> 她把杯子轻轻放下。` 仅念目标台词加「那」，`</d>` 后中文描述未念出（再印证 K904）。七臂 124 帧、`Error reported`=0、墙钟 209–218 s。落盘写法纪律：**中文对白首选无 `<d>` 的 `[中文]`/`[Chinese]`（seed 6/42 双 CER 0）；带 `<d>` 时必须 ASR 复核句首增字**。
- 证据：`scripts/r123_p219ext2_{make_pipelines,run,analyze}.py`、`report/snapshots/r123/p219ext2-verdict.json`、`deliverables/r123/p219ext2-contact-sheet.png`、`logs/r123/p219ext2-*.log`。

## R124 · 2027-01-02 「新提交是否进入本机」读侧判据 + CodecOPSD/EverWorld 准入门槛

- **★ 上游 commits 与本机 build 的判活分离（K944）**：Atom 的 `commits/main.atom` 第一个 `<id>` 才是真 HEAD（`pushed_at` 可与 `updated_at` 不同）；release `releases.atom` 与 tag SHA 单独读。**不能用「上游有新 commit」推断本机可用**——本机实际能力以 `"/Applications/Vpipe Manager.app/Contents/Helpers/vpipe" --version` 的 tag SHA 与 `strings Contents/Frameworks/libvpipe.0.dylib` 关键字命中为准（SOP 10.2 / 12.1 / 35「量 dylib 不是 launcher」）。R124 实测：`742d7c44` 存在但 build 130 仍 `395c86f*0`，`codec_pruning`/`everworld_omni`/`face-track`/`shot-detect` 全 0 命中 ⇒ 新能力一例都不可直接跑。
- **★ CodecOPSD 准入门槛（K945）**：须 build ≥131 + 两 adapter（Pika H3 Flex ref2va + CodecOPSD V1.5 2.48 GiB）+ `minimax-h3-model-config.audio: silent`（否则音轨行未训练）+ 本地有 libx264 的 FFmpeg 才能走 `codec_pruning: exact`；无 libx264 时 `auto` 会落 `estimate`（Jaccard 仅 0.78–0.93 图 / 0.56–0.83 片 ≠ 同 token）；多机时必须每 rank 钉死 exact/estimate 且 `tensor_parallel.codec_pruning: true`，否则拒收剪枝片。高分辨率 exact 内存需逐图核算（2048 行 ≈2.6 GB host、3640 行竖图 ≈17 GB）。
- **★ EverWorld-Omni 准入门槛（K946）**：须 build ≥131（feature `minimax-h3-everworld-omni/1`）+ pruned int8_convrot DiT 19.68 GiB；Turbo 6 步必须同时设 `sigmas` 与 `diffusion-sampler-select method:dmd`，Base 50 Euler 不设 sigmas/sampler，两者 CFG 1；12 宽 AdaLN 曲线须 build 支持（本机 build 130 仅 8 宽路径）；Compose2VA 中关键帧走 `vae-encode` 端口 5/6、引导端口 12/13，**关键帧不进文本编码器，仅参考写 `<Picture i>`**；地域许可 EU/UK/KR/US 禁用。
- **★ HF API 认证遮罩（K947）**：`api.huggingface.co/api/models/Comfy-Org/MiniMax-H3-video-vae-int8-convrot` 返回 `{"error":"Invalid username or password."}` 属访问遮罩而非「仓库不存在」，按 SOP 14.10 须走 WebFetch/搜索侧第二路径复核，不得据此判负或写已核体积。

## R124 · 2027-01-02 `fast_decoder + i8_gemm/token` 量化档与长片边界实测判据（K951）

- **同 latent 量化档判据**：固定 `generate-video`（seed 6 / 960×544 / 4 步 / `i8_gemm:true` / `autotune:false`）+ `vae-decode.fast_decoder`，仅加 `vae-decode.i8_gemm:true` + `i8_gemm_tier:token`：A22 锚点与 R120 A-fast **framemd5（`-map 0:v`）+ audio md5 逐位相同**（漂移 = 0，SOP 13.2/13.3）；B22 日志须回显 `24 layers, 1552 MB held; GEMMs matmul2d + int8 token`（vs 未量化 3086 MB）；量化保真判据 = SSIM Y ≥0.995、PSNR avg ≥50、3×3 中值后纹理量差 ≤2%、颗粒量差 ≤2%、16 px 行周期无 tile 接缝级反升。R124 实测 SSIM Y **0.997060** / PSNR avg **51.485424** / 持留 **3086→1552 MB（−49.7%）** / 墙钟 41.7→40.1 s（−3.8%）。
- **长片边界判据**：同配置改 `frames: 124` 后须查 `Error reported`=0、OOM 关键字 0、124 行 framemd5、H.264 24 fps + AAC 32 kHz stereo 双轨、印相目检；R124 实测 275.0 s / 1,408,745 B 通过，本机 24 GB 上 `fast_decoder + int8 token` 可安全覆盖 124f @960×544。**跨帧数直比只作对照说明**：B22 vs C124 SSIM Y 0.343253 属不同 rollout（SOP 12.3/13.9），不得解读为画质劣化。
- **证据**：`scripts/r124_p220ext_{make_pipelines,run,analyze}.py`、`report/snapshots/r124/p220ext-verdict.json`、`deliverables/r124/p220ext-contact-sheet.png`、`logs/r124/p220ext-*.log`。

## R125 · 2027-01-02 2-step DWD 判据 + K947 第二路径复核 + 色彩过烧口径

- **★ 2-step DWD 准入与判据（K952/K960）**：前置件 = `pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors`（3,806,541,560 B / **456 张量全 F16** / 105 `dwd_pixel_refiner.*` / 2 `dwd_norm_out` / 0 量化标尺，拒 2,192,176,240 B INT8 ConvRot 副本，K865/K880）；`generate-video.steps=2` + `lora`/`dit_dir` 绝对路径 + `autotune:false` 即可，**不写 ComfyUI 的 `max_raw_t`/`final_step_size_scale`**（build 130 内置 1.0/1.5 pi-Flow 网格）。运行判据 = 日志回显 `VaeDecodeStage('vae-decode'): DWD pixel head from '...' in {:.1f} s -- 8 layers over 5376-wide features, 1123 MB held` + `emitted MiniMax-H3 DWD features #1` + 22 行 `-map 0:v` framemd5 + `Error reported`=0 + 无 OOM；跨日锚点臂（4-step DWD）须与 R116 逐位相同（framemd5 + audio md5，漂移 = 0，SOP 13.2）。R125 实测 2-step 23.3 s vs 4-step 38.4 s（−39.3%），DWD 像素头 0.6 s。
- **★ 跨步数直比口径（K952）**：2-step vs 4-step 的 SSIM Y 0.439417 / PSNR avg 17.791473 属**不同 σ 轨迹**（SOP 12.3/13.9），只能表述为「两条轨迹对比」，不得解读为「2 步画质劣化」；速度收益可直比（同分辨率/帧数/seed/适配器族）。
- **★ 社区「DWD 过饱和/烧蚀」量化核查口径（K957）**：以 3×3 中值后纹理量、颗粒量、`mean_luma`、HSV 饱和度均值/P95、高光截断比 `clip_frac_ge250` 六项同时报，并按帧记录；R125 本机 2-step DWD 的 mean HSV S 三帧均**低于** 4-step DWD、两臂 `clip_frac_ge250` 全 0，故本机未复现社区 ComfyUI 的过饱和现象（跨实现不外推）。
- **★ HF API 认证遮罩二次路径结案（K953 修订 K947）**：`api.huggingface.co/api/models/Comfy-Org/MiniMax-H3-video-vae-int8-convrot` 的 `Invalid username or password.` 不是「仓库不存在」而是**独立仓路径写错**；正确落点 `Comfy-Org/MiniMax-H3/vae/minimax_h3_video_vae_int8_convrot.safetensors`（2,811,065,184 B，SHA256 `52a2c8c7…5c8e60c0e`，RunComfy 2026-12-23 校验）。判据固化：**HF API 认证遮罩 → 先查同组织主仓 `/tree/main/<子目录>` + 第三方文件页交叉验 SHA256/字节数，再下结论**（SOP 14.10 的实战补强）。
- **证据**：`scripts/r125_p218ext_{make_pipelines,run,analyze}.py`、`report/snapshots/r125/p218ext-verdict.json`、`deliverables/r125/p218ext-contact-sheet.png`、`logs/r125/p218ext-*.log`。
