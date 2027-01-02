# 生态跟踪备忘（自动任务追加，只追加不删改）

## 2026-11-22 · pi-H3 权重发布（第 22 轮 · K117–K119）

- **HF `Lakonik/pi-H3`**（2026-11-21）：MiniMax H3 的 2/4 步蒸馏适配器，**DWD 档免 VAE 解码器**（最后一步直接出像素）。4 个适配器 + INT8 ConvRot 版（仅 ComfyUI）。许可 = H3 社区协议（衍生品，地域限制同源）。
- 帧数约束 **17n+5**（768×1344/243f 官方示例）；条件支持 text / 首帧 / 尾帧。
- 推理栈：**LakonLab v0.3**（diffusers，FP8 W8A8 + Sol 稀疏注意力）或 ComfyUI-piFlow v1.4.0。**作者警示 Comfy 路线质量劣于 diffusers**。
- 3090 基准（2 步 INT8 免 VAE）：768p 5s=38.5s / 10s=97.6s / 15s=186s；480p 5s=15.5s（NVIDIA 口径，勿与 Metal 直接比）。
- 与 vpipe 关系：**vpipe 无对应 stage、无接入迹象**（上游 repo 搜 pi-H3 = 0）。本机评估登记为看板 P34（低优先级）。
- 来源：huggingface.co/Lakonik/pi-H3 · github.com/Lakonik/LakonLab（c08dad1）· ComfyUI-piFlow changelog v1.4.0

## 2026-11-28 · 第 37 轮（K265–K278）

- **上游破静默**：`41a694a2`（11-26，122 文件 **+28,663/−418**）。H3 本体 `metal-minimax-h3-transformer.cc` **+1104/−113**；`train-lora-split.cc` **+1664**（双机 TP/DP）；`hyperflow-h3-flash.cc` 单测 **1093**。release 仍 v0.1.110 ⇒ 落后 **27 天**。
- **HyperFlow H3 Flash 收编**为一等公民（`dit_dir`）：见 `h3-ecosystem-map.md` §6。
- **lightx2v 8 步 v1.2**：混 rank + 逐模块 alpha：见 `768p-adapters.md` §5。上游 catalog 768p 条目 **10 → 17**。
- **新量化家族**：`QuantFunc/Minimax-H3-Quantfunc-4bit` = **SVDQuant 4-bit 首现**（`…int4_r128` 12,368,339,576 B / `…int4_r64_base` 11,950,870,730 B，FL2VA/Ref2VA 各两份）。
- **H3-Image 双档**：`KalponicStudio/MiniMax-H3-Image-Ojon`（GGUF Q4/Q5 + **W4A8 / W6A8** safetensors + 2 workflow）。
- **运行时尚**：`SarthakRawool/…-Image-MLX-8bit-LowMem`（270 文件）、`SceneWorks/minimax-h3-candle`（110 文件，Rust candle，`q4/` GGUF blocks）。
- **SageAttention sink 注意力（契约 311）**：缺 311 时**算错但不报错** ⇒ 必须查 `sage_sinks_marker` 探针，不可用就保持 dense。
- **sd.cpp H3 面零增量**（11-26 之后只有 LTX/FLUX/server 四条）。
- 口径：以上社区仓均为**存在性记录**，未核实画质；SVDQuant / W4A8-Image / hybrid 三档**待复现**。

---

## 2026-11-28（第 38 轮）

- **★★★ `b25-49` 真相反转（推翻 K275 的推测）**：`MistyViolet/MiniMax_H3:diffusion_models/minimax_h3_hybrid_fl2va_ref2va_b25-49-bf16-pruned.safetensors` = **40,225,724,176 B / 532 tensors / 无 metadata / 无前缀**，**块 0–49 全在、逐块签名全同**，**F16 恰好 = 50 块 × 2（AdaLN weight[96768,8]+bias）+ final_layer 2**（与官方 pruned int8 的 F16 AdaLN 一致）；键集是官方 pruned int8（932）的**真子集**（缺 400 个 `comfy_quant`/`weight_scale`）⇒ **`b25-49` 是「块范围拼接」不是「块范围量化」**，本机 pruned 通路结构上能读。
- **★★ 官方 int8 video-VAE 体积修正**：`vae/minimax_h3_video_vae_int8_convrot` = **2,811,065,184 B**（旧记 3,171,670,912 B；文件自 10-29 未动，与社区 `mt_video` 仅差 712 B ⇒ 旧记录串位）。同仓：`fp16` 5,207,808,496 / `sol_vae_fp16` 3,596,335,728 / `sol_vae_int8` 1,988,306,504。
- **★★ 分发形态第 6、7 种**：⑥ **整机套装仓** `MistyViolet/MiniMax_H3`（66 文件：LLM GGUF + DiT + 23 LoRA + VAE + upscaler + 中文工作流目录，493 dl / **0 like**）；⑦ **无权重评测仓** `AI-KSK/minimax-h3-vbvr-v2-video-reasoning`（workflow + CHECKSUMS，9 场景 18 片段，外链 B 站 `BV1Bk1czaEu7` / YouTube `OO9yf4yLgng`）。
- **★ 空壳族**：`RunningHubAI/rh-*` 本轮新仓 **3/3 只有 `.gitattributes`**（`rh-crown-hyperpdmd-hd-3-4-minimax-h3-turbo-lora` / `rh-minimax-h3-turbo-4step-ckpt500-comfyui-lora` / `rh-minimax-h3-lora-2090958230839570433`）。⇒ `siblings ≤ 2` 一律先当空壳。
- **★ 跨平台文件数口径**：MS Turbo **31 项** vs HF **30 项**，差的是 `configuration.json`（非权重）；26 个 safetensors 逐名相同 ⇒ 比文件数先扣非权重项（K264 的兄弟坑）。
- **★ gated 仓判据补充**：`linkqpsfa` 两仓 `README.md` **200 可读**、权重 **403** ⇒ **先读 README，能读到即仓在、只是权重 gated**。


## 2026-11-28（第 39 轮 · K291–K300）

- **★★ 上游第 3 日静默（K291）**：HEAD 仍 `41a694a2`（commits per_page=5 与 37/38 轮逐位相同，已 **58 小时**无后继）；275 star（连续 8 日不动）/ 27 fork / 38,535 KB / 14 open issue / **PR=0**；release v0.1.110（11-01）落后 27 天；**#59/#53/#48/#17/#15 的 `updated_at == created_at`**（从未被碰过）。
- **★★★ SVDQuant int4 H3 首次剖到张量级（K292）**：`QuantFunc/Minimax-H3-Quantfunc-4bit` FL2VA r128 = 12,368,339,576 B / 2608 tensors；208 线性 × 9 键；**group 64 切 INPUT 维**、**2 nibble / 字节**、SVD 秩 128（r64 档 64）、`resq_vr` 残余分支。社区自报 PSNR 23.7 dB、4090 3.2 s/步（**待复现**）。
- **★★★ FP8 单文件 DiT 本机支持（K293）**：CLI 帮助 + `metal-minimax-h3-transformer.cc:160-176` + `diffusers-layout.h` 三处同证；`4step_v1.1_768p_fp8` = 34,023,114,720 B / 988 tensors / 950 个 `transformer_blocks.*` 键 = 全量 DiT。**同族 SVDQuant 却掉在判据层**（`strings` 7 键全 0）⇒ 第 4 类失败位「键名缺失层」。
- **★★★ 推翻 K281 两条（K296/K297）**：① 「丢 `norm_out`」是**跨形态误判**（`norm_out.linear` ↔ `final_layer.adaln_proj.linear` 改名，归一化后 `only_official = 0`）；② 「只是裁秩」实为 **裁秩 + pruned 转换**（`pruned_conversion` 三动作）⇒ 只能挂 pruned 基座。
- **★★ 官方 comfy 8step v1.2 比 diffusers 大 37%（K295）**：2,115,772,012 vs 1,543,291,302 B，全因 block-diagonal B（单块 qkv B 16.5 MB vs 5.5 MB）。
- **★ 其余**：`ibyteohdear` 1423 文件里 1412 个是打包的 `diffusers/` 源码（K298）；TE-PK `pk_lora` 无 sink 权重（K299）；sd.cpp 11-27 Q8_0 运行时 INT8（#2445），H3 面零增量（K300）。


## 2026-11-28（第 40 轮 · K301–K308）

- **★★ 上游第 4 日静默，且首次「`updated_at` 变 / `pushed_at` 不变」（K301）**：HEAD 仍 `41a694a2`（≈82 小时无后继）；`pushed_at` **`2026-11-26T23:20:21Z`** 未动，但 `updated_at` 走到 `11-27T18:01Z`。275 star（第 9 日）/ 27 fork / 38,535 KB / 14 open issue / **PR=0** / release v0.1.110 落后 27 天。⇒ **判上游活动改用 `pushed_at` 或 `commits[0].sha`，`updated_at` 会因 star 单独跳动**。
- **★★★ 第 6 个量化家族：GGML block（K302）**：`SceneWorks/minimax-h3-candle` 每个量化线性是 **3 维 `U8 [out, in/32, block]`**（Q4_1 20 B/32、Q8_0 34 B/32），**无 `.scales`/`.biases`**；`q8/transformer` **35.30 GB / 14 分片**、`q8/text_encoder` **33.71 GB / 1003 键（含 layers 50/51）**。本机拒载位置 = `linear_()` 找 `.scales` 得 nullptr → 回落 `to_bf16_` → 无 `comfy_quant` 记录 → **`not in the checkpoint`**。⚠️ **Q8_0 = 8.5 bpw ⇒ q8 档比 fp8 档（34.02 GB）还大 3.8%**。
- **★★★ MLX affine 件被「缺 config」挡住，补半份 config 反而更糟（K303）**：`SarthakRawool/MiniMax-H3-Image-MLX-8bit-LowMem` DiT **23,327,880,544 B（154 分片 + index）**，`adaln_t_table [1025,8]` + 融合 `qkv_proj` ⇒ **结构上完全合本机判据**，但 `transformer/config.json` **404** ⇒ `config_from_json` 第一步 `fail("cannot open")`。**若补一份只写 `bits:8` 的 config**：默认 `group 64` 把 `K` 翻倍（7168→14336）、`bits` 从 8 算成 **4.0**，**而 `scales` 列数在两种解读下都成立** ⇒ 尺寸校验全过 ⇒ **8 bit 码按 nibble 解（静默错值）**。
- **★★ 官方 H3-Image 三件套（K304）**：`pdd_fused_heads` **12,388,808 B / 2 张量**（`video_out.weight [6,96,5376]` = **6 个 step 专用头**）；`pdd_config.json` 六步显式 sigmas；`transformer/` **66,279,032,256 B / 531 键**，且 `transformer_diffusers/` **再存一遍**。`_class_name` 是 **`MiniMaxH3DiTModel`**（与 candle 的 `MiniMaxH3Transformer3DModel` 双拼写）。
- **★★ 适配形态第 7 种：独立 MLP bridge（K305）**：T8 `BUNNY_H3_ActionLogic_Bridge_V1_T8_Compat` = **22,046,928 B / 6 张量 F32**（5120→512→5120），`operation "lossless_metadata_wrap"`、`target_h3_layer "49"`、`teacher_val_cos 0.350` vs `val_rep_cos 0.996`。本机 `strings` 三关键词 **0 命中**，**无 hook 点**。
- **★★ 体积 vs 磁盘（K306）**：H3-Image 官方 DiT 66.28 GB / MLX 全量 42.6 GB / 本机可用 **35 GiB** ⇒ **最省的仍差 8 GB**；candle q8 68.9 GB（量化没换来收益）。
- **★ 零增量**：ModelScope `lightx2v/Minimax-h3-Turbo` **31 项 / 27 safetensors / LastUpdated 11-24T14:36Z（4 日）**，4 步 v1.0–v1.3 `_768p_bf16` **同为 1,383,677,808 B**（K151 边界维持，K307）；sd.cpp 11-27 仅 `3b0426f7` 显存记账，**H3 面第 3 日零增量**（K308）。官方 `MiniMax-H3-Image-PE` **首次登记**（提示词扩写器，Qwen3.8-27B 基底，fp4/sglang，22 文件 / 5,895 dl / 11-10 未动）。

## 2026-11-29（第 41 轮 · K309–K318）

- **★★ 上游第 5 日静默（K309）**：HEAD 仍 **`41a694a2`**（commits per_page=5 与 37–40 轮逐位相同，≈**106 小时**无后继）；`pushed_at` 仍 **`2026-11-26T23:20:21Z`**；**277 star（+2）/ 28 fork（+1）** / 38,535 KB / **14 open issue** / **PR=0**；release 仍 **v0.1.110（11-01）落后 28 天**；issue 评论合计仍 **9**，`#59/#58/#56/#53/#48/#17/#15` 的 `updated_at == created_at`。⇒ 第 40 轮「用 `pushed_at` 判活动」继续成立（`updated_at` 走到 `11-28T14:25Z` 纯 star/fork）。
- **★★★ 第 7 个量化家族：MLX ConvRot W8A8 / Sylvester 基（K310）**：`Joyboyreturns/MiniMax-H3-Image-MLX-w8a8`，`dit/dit.json` 显式 `{"format":"w8a8_convrot","bits":8,"rot_group":256,"hadamard":"sylvester","fused_qkv":true}`。**「错基反旋转」实测 relL2 2.06 / 余弦 −0.02** ⇒ 静默错值。⇒ 家族表加「旋转基声明位」。
- **★★★ 预烘 AdaLN 表 = 第 5 种 AdaLN 形态（K311）**：`dit/modulation/NN.safetensors` = `table BF16 [7,2,6,5376]` + `timesteps F32 [7]`（`norm_out [7,2,5376]`、`temb [7,2688]`）；`core.safetensors` 23 张量含 `pdd_proj_out.0..5 [96,5376]`。**此件无 `adaln_proj`** ⇒ `is_diffusers_layout()` 三条判据全挂。
- **★★ 融合投影只有「拆」没有「合拢」（K312）**：`minimax-h3-diffusers-layout.cc:246-248` 有 `attn.to_q → attn.to_qkv.q`，**无 `attn.to_qkv → q/k/v` 逆映射**；`gate_up_proj` 同理。MLX w8a8 件正好落在缺口上。
- **★★★ bnb LLM.int8 的第三套 scale 拼写 `SCB` + `weight_format`（K313）**：`addlabsviral/minimax-h3-combined` TE = 1954 tensors（`I8 448` + `F32 SCB 448` + `U8 weight_format 448`），`weight_format` 载荷是 **1 字节 `0x00` 不是 JSON**；本机 `grep SCB` = 0。**「有 I8 + 有逐行 scale」不能自动判成 ConvRot**（bnb 不旋转）。
- **★★ 第四个整机套装仓 + `base_model_relation: merge`（K315 附带）**：`addlabsviral/minimax-h3-combined`（62 文件 / 1,144 dl / 自报 112 GB），`transformer/` index `total_size` **66,280,430,080 B**、TE **35,527,751,672 B**、`aoti/package/.../package.pt2` **仅 862,601 B**（编译产物，不含权重）。
- **★★ 混合量化「按块切档」第三例（K314）**：`chdp207/…W4A8_EdgeFP8` = 块 **2–47** W4A8（`I8 [21504,2688]` + `s_rel [21504,336]` + `codebook 16`）、块 **0/1/48/49** FP8；同仓 `…W8A8` = 同 4 块 FP8 + 中间 `I8 [21504,5376]` 整字节。**唯一分辨点是 `comfy_quant.format` 与 `shape[1]`**。⚠️ metadata 的 `nvfp4_reference_vessel` 指向**别处**的对标件 ⇒ metadata 字段不一定描述自身。
- **★★ sd.cpp 破 H3 静默（K315）**：11-28 共 **6 提交**，**`#2452`/`#2454`（d68f2883 / 51866c1a）把 Q4/Q5/Q2_K–Q8_K 接进 INT8 线性层运行时重量化**（`--linear-type i8`）、**`#2431`（3771ef24）fp8 权重上的 LoRA 按后端能力决定「立即合并 / 运行时应用」**。⇒ **sd.cpp 已有「GGML block → INT8 线性」的自适应桥**，正是 K302 判本机「要自写 GGML 解码器」的现成参考实现。
- **★★ 社区洪水与空壳量化（K316）**：`AI-KSK` 单组织 **139 仓**，H3 相关 **≥20 个在 9 分钟内批量上传**（全部 0 dl）⇒ 「仓数」不能当活跃度；`RunningHubAI/rh-*` 空壳累计 **5/5**；`Rex38rus/…GGUF`、`elismasilva/…custom_blocks` 亦空壳。**`Harsha001/MiniMax-H3-Image-ROCmFPX` 是 gated 第二档：连 README 都 403**（K251 那次 README 可读）。
- **★ 零增量（时效快照，明日复查）**：HF `MiniMaxAI/MiniMax-H3` `11-24T04:56Z` / **5,974,796 dl（+8）** / 7,449 like（+1）；`Comfy-Org/MiniMax-H3` `11-15T09:54Z` / **33,871,716 dl（+320）** / 2,899 like（+10）；`MiniMaxAI/MiniMax-H3-Image` 仍 `11-16T10:00Z` / 1,102,421 dl；`-Image-PE` `11-10T15:16Z` / 6,044 dl（+149）。ModelScope `lightx2v/Minimax-h3-Turbo` 仍 **31 项**、`8step_v1.2_768p_bf16` 仍 **1,543,291,302 B**（K151/K270 边界维持）。

## 2026-11-29（第 42 轮 · K319–K327）

- **★★ 上游第 6 日静默（K319）**：HEAD 仍 **`41a694a2`**，`pushed_at` 仍 **`2026-11-26T23:20:21Z`**（≈**130 小时**）；`updated_at` 走到 `11-28T14:25:33Z` 后**本轮仍未前进**；**277 star / 28 fork / 38,535 KB / 14 open issue / 评论合计 9 / PR=0**；release **v0.1.110 落后 29 天**。⇒ K301「`updated_at` 跟 star 走」第 2 次印证；且**本轮 `updated_at` 首次一日未变**（前 4 轮每天都跳）⇒ 连 star 增长也停了。
- **★★★ 新第 3 类「H3 派生件」：整仓 Fused pruned DiT（K320）**：`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` 与 `…-Pruned-DMD-FL2VA-Turbo-Fused` **两个仓的 4 个分片字节完全相同**（`md5` 抽段 `1d764c10…` 两侧一致；4 片 `10,720,116,416 + 10,508,988,264 + 10,663,128,848 + 8,343,302,984 = 40,235,536,512 B`）。README 的 `LORA_REPO = ibyteohdear/h3-turbo-diffusers` 与注释掉的 `TURBO_LX2V_FUSION` / `TURBO_DMD` / `TURBO_FL2V_4S_768` 名单说明**「Fused」= LoRA 已烘进权重**，而且**两个仓名不同、权重相同** ⇒ **仓名不可当内容判据**（与 K316 空壳同族，但这次是「非空壳、名不符」）。
- **★ TE 侧「Plato's Key」跨模型族对齐件（K321）**：`Alissonerdx/TE-PK-Minimax-H3`（70 文件 / 6,198 dl / 119 like）用 `R F16 [19200, 5120]`（d_donor 19200 → d_target 5120）+ `donor_mean` / `target_mean` 的**闭式 Ridge** 把 Qwen3.5/3.8、Gemma4、Inkling-2-Mini 的 hidden states 投到 H3 的 5120 维；`pk_lora_*` 变体再叠 rank-32 TE LoRA（metadata `lora_alpha 32.0` / `alignment "forced_qwen_seg"`）。**与 DiT 无关、零 DiT 改动**（`base_model` 未指向 H3 权重，只做条件信号替换）。本机 TE 侧没有「换编码器 + 投影」钩子 ⇒ **只登记**。⚠️ README 自报 cos 96–98%，**社区单源，待复现**。
- **★ 第 6 种 AdaLN 形态 `folded_bias`（K322）**：见 `quantization.md` §8.1；本机 `grep folded_bias` = 0。
- **★ 第 7 种「量化形态」GGUF（K323）**：`vantagewithai/MiniMax-H3-comfyUI-GGUF` Q4_K_M **19.90 GB** / Q8_0 **36.04 GB**；GGUF KV `general.architecture = "wan"`（**假标签**，真架构在 KV `config` 的 `image_model: minimax_h3`）。本机 H3 loader 零 GGUF 支持。
- **★★ PixelHead 直出像素解码（K324）**：`pocis/MiniMax-H3-Video-PixelHead`（`minimax_h3_video_pixel_head_bf16.safetensors` **47,958,296 B** / fp32 **95,858,352 B**，92 张量）= 绕开 ViT3D Video VAE 的**逐 token 直接出像素**头（`feat_proj [768,5376]` + `lat_proj [768,96]` + `s4/s8/s16/s32_blocks` + `out_proj F32 [48,256]`），metadata 自报 `eval_psnr_db 31.97`、`rollouts 1800`、`release_status experimental_preview_v0.2.0_not_recommended_for_production`。⚠️ 作者自述**细纹理与快速遮挡明显过平滑**（`parallax_occlusion` PSNR 25.91 / LPIPS 0.37）⇒ **不能替换正式出片**，但**体积 45.7 MiB vs 2.68 GB** 是「低显存预览」的新路径。本机无此通路（无 `feat_proj` / pixel decoder）。
- **★★ 「`_class_name` 第三方白名单」是新一轮拒载首因（K325）**：第 42 轮首见 `MiniMaxH3PrunedTransformer3DModel`（ibyteohdear 的 `config.json`），本机白名单（`:734/759`）只有两个名字 ⇒ **第一层 fail**。⇒ 与 K304（`MiniMaxH3DiTModel`）、K303（candle `MiniMaxH3Transformer3DModel`）合看：**`_class_name` 已见 3 种拼写，本机收 2 个。**（第 4 种拼写是社区自己 fork diffusers 后另起的名，`auto_map` 指向 `modeling_minimax_h3_pruned.MiniMaxH3PrunedTransformer3DModel`。）
- **★ 官方与 MS 全零增量（K326）**：`MiniMaxAI/MiniMax-H3` `11-24T04:56:04Z` / **5,974,796 dl（逐位相同，5 日不动）** / 7,463 like（+14）；`Comfy-Org/MiniMax-H3` `11-15T09:54:16Z` / **33,871,716 dl（逐位相同）** / 2,902 like（+3）；`MiniMaxAI/MiniMax-H3-Image` 仍 `11-16T10:00:08Z` / 1,102,421 dl；`QuantFunc/…-4bit` `11-27T15:40:43Z` / 6,725 dl。MS `lightx2v` 仍 **31 项**，`LastUpdatedTime 2026-11-24T14:36:39Z`（**5 日**），`8step_v1.2_768p_bf16` 仍 **1,543,291,302 B**。⚠️ MS 的 `Downloads` 从 67,119 涨到 **67,760**（+641），但**文件与时间戳一字未动** ⇒ 下载量与内容更新解耦。
- **★ sd.cpp 11-28 再看（K327）**：`per_page=10` 与第 41 轮 6 条**逐位相同**，最新仍是 `3d0df004 perf: extend CUDA fusions for Wan (#2458)`；**11-29 尚无新提交**；H3 面仍停在 `439e77a5`（11-26）⇒ **4 日零增量**。

## 第 43 轮（2026-11-29 06:30）—— 判「新件」的三层口径与三档 gated

### 跨仓判等必须三层（本轮新增第三层）

| 层 | 手段 | 成本 | 判什么 |
|---|---|---|---|
| 1 | `x-linked-size`（`curl -sIL`，**不用 `content-length`**） | 1 HEAD | 体积相同 ⇒ 候选 |
| 2 | 键集（**先归一前缀** `model.diffusion_model.` / `diffusion_model.` / `transformer.`） | 1 Range（读 header） | 键与 shape 全同 ⇒ 高度可疑 |
| 3 | **dtype 表**（本轮新增） | 0（header 已有） | **正是这一层决定能不能加载** |

**反例（本轮最贵）**：`Jx2567:Ultima_120…` 与 `haipv0203:…fl2va_pruned_int8_convrot`
三层只做到第 2 层时会判「同一件」，实际差 **55 处 dtype**（51 处 AdaLN 权重 BF16→F16），
而**前者拒载、后者可读**。

**另一类反例（第 42 轮 K325）**：两件**四片字节全同**、仓名不同 ⇒ 层 1 就判出同件。
⇒ 三层是「逐层收紧」，不是「任一层即可」。

### 三档 gated（补第 2 档）

| 档 | 表现 | 处理 |
|---|---|---|
| 1 | `api/models` 404 或 `siblings` 空 | 判空壳 |
| **2** | **`api/models` 能列文件，`resolve` 返回 403 + 纯文本 `Access to model … is restricted`** | **标注「结构未知」，禁止计入能力矩阵** |
| 3 | 连 README 都 403 | 同上，且不计入「新形态」统计 |

### 社区面三种假信号（本轮定稿）

1. **空壳**：有仓无权（K288 `RunningHubAI/rh-*` 5/5、K316）
2. **别名**：多仓同一份（K325 四片 md5 同）
3. **洪水**：单组织批量上传 0 下载（K316 `AI-KSK` 139 仓）
4. **（本轮新增）挂名**：仓名是「量化/蒸馏」但实际是 **workflow JSON 或 embedding 包**（`Plaguekind` 13 版 JSON、`haipv0203` 9 个 embedding）

### 元数据是叙述区（第 3 例，本轮）

| 字段 | 写法 | 它在说什么 |
|---|---|---|
| `quantization.bits = "INT8 Row-wise ConvRot (runtime)"` | **自由文本**，不是数字 | 工艺 |
| `_quantization_metadata` | 200 层逐层 JSON，与 `.comfy_quant` **重复** | 工艺（冗余第二份） |
| `h3_graviton_rank = -1` | 显式「无秩」 | 工艺（**不是 LoRA**） |
| `overlay_model` / `base_model` | 指向**别的文件** | **来源**，不是自身 |

**纪律**：读任何 metadata 字段前，先问它在说 **自身 / 来源 / 对标 / 工艺** 四类中的哪一类。
（前两例：K314 `nvfp4_reference_vessel` 指别处、K283 `alpha` 四义。）

---

## 2026-12-02 第 51 轮：三类新包装形态（都在「结构可见、能力不可用」这一格）

| 形态 | 件 | 关键数 | 本机 |
|---|---|---|---|
| **NPU 全栈导出** | `AXERA-TECH/MiniMax-H3-AX8860`（387 dl，12-01） | 文本/视觉/DiT/视频 VAE/音频 VAE **全部 axmodel**，4 步无 CFG，24 fps + 32 kHz 立体声；`txt2video` / `img2video`（首帧）/ `ref2video`（1–3 参考图） | **不是权重件**，是与 `axdiffusion.cpp` 绑定的 NPU 二进制；`axmodels/*.axmodel` 有内容哈希后缀 |
| **文本编码器量化矩阵** | `ansteinhuynh/MiniMax-H3-TextEncoder-ComfyUI-Quants`（14 dl，12-01） | 6 档：`w6a8_g32` 21.81 GB（relL2 0.0234，1.19 s/203 tok）/ `w4a8_g16` 16.48 GB（0.0732）/ GGUF `Q5_K_M` 19.05 GB 等；**W6A8 与 GGUF 都不是本机会读的编码** | 本机 TE 只认 `quantization.bits ∈ {4,8}`（`minimax-h3-text-encoder.cc:445-446`），**6-bit 与 GGUF 都落空** |
| **8-16MP 图像权重复刻** | `linkqpsfa/minimax-h3-image-edit-weights`（**gated manual**，README/文件 403） | 目录可见：`minimax_h3_image_pruned_int8_convrot` 20.98 GB / `_w4a8_hybrid` 15.92 GB / `_w4a8` 12.55 GB / TE `qwen3.8_27b_..._w4a8_gptq` 17.29 GB / VAE 1.17 GB | **结构未知档**：符合第 3 档 gated（`api/models` 能列、`resolve` 403 + 纯文本）⇒ 禁止计入能力矩阵 |

**判据补充：`axmodel` / `axdiffusion.json` 是「引擎私有二进制」，与 `gguf`/`safetensors` 完全不同类**——`unsupported_quant()` 的 marker 列表（`comfy-checkpoint.cc:125-127`）没有 `axmodel`，所以一个把 axmodel 改名成 `.safetensors` 的件会绕过该闸。

---

## 2026-12-02 第 52 轮：**「块级覆盖件」——第 5 种件形态，结构上只有 blocks 15–34**

`Winnougan/MiniMax-H3-MoE-Experts`（12-01，1,618 dl）+ 节点包 `Winnougan/ComfyUI-H3-MoE`（12-01，5★，v1.0.5）。读头一次（123,664 B）+ 一次 72 B 张量载荷 ⇒ 1.1 MB 内含判据。

### 结构：这是「覆盖件」，不是「模型」

| 项 | 实测 | 含义 |
|---|---|---|
| 体积 | `x-linked-size = 16,861,190,232`（15.7 GiB） | 只有 20 块，却和整模型同量级 |
| tensors | **1100** | —— |
| 前缀 | **`blocks` 1000%**：`blocks.N.*` **1100 个，无其它前缀** | **无 `video_patch_proj` / `condition_proj` / `adaln_t_table` / `final_layer`** |
| block 编号 | **恰 15–34，20 块，连续无洞** | 不是从 0 起 |
| `blocks.0` | **不存在** | —— |

本机判据（`metal-minimax-h3-transformer.cc:640-664`）：`split`/`comfy_saved` 都要 `blocks.0.*`；`count("blocks.")` 靠 `blocks.N.norm1.weight` 计数 ⇒ **这份文件 `count("blocks.")` = 0、`dim("condition_proj.weight")` = -1** ⇒ 落 `fail("cannot read the H3 dimensions off it")`。**这是符合设计的行为**（它不是整模型），但**错误信息指向"读不出尺寸"，不指向"这是一份覆盖件"**。

### 每块键模式（20 块 × 55 键）

```
20  blocks.N.mlp.router.weight          F32 [8, 5376]
60  blocks.N.mlp.shared.fc1/fc2.*       I8 + F32 scale + U8 comfy_quant
480 blocks.N.mlp.expert.X.fc1/fc2.*     X = 0..7
```
⇒ 架构：**1 shared expert（fc1 `[6144,5376]` → 3072 神经元）+ 8 routed experts（fc1 `[12288,5376]`，fc2 `[5376,6144]` → 6144 神经元）+ router `[8,5376]` F32**。每 token 9216 活神经元 vs 稠密 FFN 14336（README 自述）。

### ★ `comfy_quant` 载荷（U8[72]，明文 JSON）

`8 + 123664 + 33054720` 起 72 B：
```json
{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}
```
⇒ 与第 51 轮 K384（37 B `comfy_attention`）**同族但不同类**：K384 是本机**不读**的键（`grep comfy_attention` = 0），而 `int8_tensorwise` **本机读**（`fp8-layout.cc:131` → `Format::kI8`，`fp8-layout.h:36-46` 明确说 convrot 是 **opt-in**、H3 在 `transformer.cc:951` 已 `scan(..., int8=true, nvfp4=true)`）⇒ **这一层能读**。

### ★ 真正的断点：`mlp.router` / `mlp.shared` / `mlp.experts.N`

本机 H3 MLP 绑定是 `mlp.fc1` / `mlp.fc2` 两个稠密投影（`metal-minimax-h3-transformer.cc:2834-2835`、`4868-4869`），**全仓 `grep router` = 0 命中**、`grep shared_expert` = 0。⇒ 三个断点按顺序：
1. **`blocks.15` 起**（本机从 `blocks.0` 起读）——但这是覆盖件的**定义**，不是 bug；
2. **`mlp.router` / `mlp.shared.*` / `mlp.experts.N.*` 不在本机任一绑定名的集合里** ⇒ 即使把 20 块拼到稠密模型上，这三个名字**一个都不会被绑定**；
3. 本机**没有「未消费张量」报告**（`grep unconsumed` = 0）⇒ 拼进去后会**静默忽略**，跑出「稠密 FFN 的产物 + 20 块 MoE 权重被丢弃」，而不是报错。

⇒ **判据：见 `blocks.15` 起 + `mlp.experts.*` + `mlp.router.*` ⇒ 这是「块级覆盖件」，需要 apply 语义（加载时替换指定块的 FFN 实现），本机的 `load()` 没有这一层。** 与第 51 轮 K389（NPU 引擎导出）、K382（自包含量化件）、K383（声明封装位置）并列为**第 5 种件形态**。

### 元数据读法（又一种「指别处」）

| 键 | 值 | 类别 |
|---|---|---|
| `h3_moe` | `shared_e8t1` | 工艺（shared 1 + 8 专家） |
| `layers` | `15-34` | **结构**（覆盖范围） |
| `hidden` / `shared_width` / `private_width` / `num_experts` | `5376` / `3072` / `6144` / `8` | 结构 |
| `convrot_groupsize` | `256` | 工艺 |
| `lora_merged` | `step-60` | **来源**（合并了哪个 LoRA） |
| `lora_scale` | `1.0` | 工艺 |
| `base_format` | `int8_tensorwise/int8_tensorwise` | 来源 |
| `base_file` | `minimax_h3_fl2va_pruned_int8_convrot.saf` | **来源**（必须配此基座） |

⇒ README 明写「An experts file only works with the base it was built from. It cannot be used by loading it in Load Diffusion Model. Use the Apply node.」⇒ **作者自己声明了「这不是可装载件」**，与本机 `fail("cannot read the H3 dimensions")` 是同一事实的两种表述。

## 第 54 轮（2026-12-02 06:30）—— AI Pod 发布的工程口径与官方仓前缀修正

**1. ★★★ AI Pod = 一套可移植的工程口径，Duo 公开 31 档「无损」加速矩阵（K403）**

- `manateelazycat/MiniMax-H3-Duo-AIPod`（12-01T08:20Z，1,989 dl）把 `GaryLauLGY/MinimaxH3-Dual-Dgx-Spark` 的双机序列并行移植到**两台 Jetson AGX Thor / 4×25 Gbps 光口**（无 RDMA，四链路 TCP，经 CUDA 数据一致性验证）。
- **`docs/PERFORMANCE_COMPARE.csv` 公开 31 档候选**：`initial` **98.42 s** → `ropev2-staged-f2-g2-h7-cap16` **41.40 s**（−9.9%），中段 `native-sage-rope` 41.40 / `native-sage` 42.04 / `native-control` 43.10 / `vae-tiles` 43.20 / `packet-*` 43.6–43.8 / `fusedmodv2` 43.93。
- **判据列**：`pixel_audio_exact` **全 True**、`warm_samples 3` ⇒ 31 档是**同输出的加速候选，不是精度换速度**；冻结方案 **39.14 s**，最好三次 **37.77/33.38**，生产热跑 **38.23/33.84**，**10 个画幅验收视频像素/音频/MP4 SHA256 与单机逐位一致**。
- ⚠️ **冷启口径单独记**：首请求 **222.66 s → 补 ~7 MB 驱动缓存后 91.62 s**，另有一次 **~522 s** 作者**不归因、不计成绩**。
- **本机不可复现**（Jetson/CUDA/NCCL）。**可借的是方法**：候选矩阵 + 无损判据 + SHA256 逐位校验。**本机从未做过 TP 的逐位判据**（P97）。
- 明确**未开放**：参考图、参考音频、LoRA、作者 S02 工作流。

**2. ★★★ AIPod 的 H3-Image 单仓是「官方不可变布局」的原始自述（K405）**

- `manateelazycat/MiniMax-H3-Image-AIPod`（12-01T15:10Z，0 dl）保留**官方原始不可变 checkpoint 布局**，用 **SGLang Diffusion `--backend sglang`**（非 standalone diffusers、非自动回退）。
- `model/model_index.json` 含 **`_minimax_h3 = {"partition": "image", "pdd_fused_heads": "pdd_fused_heads.safetensors", "schema_version": 1, "tasks": ["t2i","edit"]}`**，`transformer = MiniMaxH3DiTModel`、`vae = MiniMaxH3ImageVAE`。
- **`pdd_fused_heads.safetensors` 12,388,808 B** 与本机已读件**同尺寸**；**`pdd_config.json` 与 K392 件内 pdd sigmas 逐字同值** ⇒ **pdd 网格是官方常量，K392 的错在「声明位置」不在「值」**。

**3. ★★★ sd.cpp #2357（open 未合）：upscaler 变体判别判据（K404）**

- `leejet/stable-diffusion.cpp` **#2357** 新增 `minimax_h3_latent_upscaler_2d_conv_v1`（2D conv 主干 + 两个共享时间块，无 attention/SE/大核/refine/pixel-shuffle），**open、created 11-14、17 天无更新、+904/−95**，是 H3 家族唯一仍 open 的布局类 PR。
- **判据 = `resizer.conv_in.weight` 的维数**：**4 维 ⇒ 2D**（嵌在 `resizer.` 下）/ **5 维 ⇒ 3D**；两代共用 `h3_latent_upscaler.hpp` 与 `stage A → bilinear resize → stage B`。
- 本机 `metal-minimax-h3-latent-upscaler.cc:209-214` **硬要求 5 维** ⇒ **2D 件会被误判为「不是 H3 latent upscaler」**。登记 **P110**（判别式改造，零下载）。

**4. ★★ MiniMax 官方仓 canonical 前缀修正为 `MiniMax-AI/`（K406）**

- **`MiniMaxAI/MiniMax-H3`、`/MiniMax-H3-Image`、`/MiniMax-H3-Image-PE` 与 `orgs/MiniMaxAI/repos` 全部 404**（org 不存在）。正确前缀 `MiniMax-AI/`：`MiniMax-H3` pushed **10-28**、`MiniMax-H3-Image` pushed **11-11**、`awesome-minimax-h3-integration` 末提交 **11-12** ⇒ **官方代码线 21 日零提交**；`updated_at` 走到 12-01T21:47 是**纯 star**。
- **纪律**：第三方官方仓引用**必须以 `repos/<owner>/<name>` 实读为准**，不能凭印象拼前缀（与 K400 `leejet/` 同型，**两轮之内第二例**）。

**5. ★★ ComfyUI H3 Partner Node 维持「单条未成簇」 + ★ 上游第 22 日静默（K407/K408）**

- 12-01 ComfyUI 合并 **6 条**（#18102 Fabric H3 / #18103 HeyGen / #18090 Bria / #18098 Tripo / #18096 Viggle / #17461 前端告警）+ 核心 #16605，**只有 #18102 与 H3 有关** ⇒ 付费节点**单点**，未成簇。
- vpipe：star 282 / open 14 / `pushed_at` 仍 11-26 / HEAD `41a694a2` / release **v0.1.110**（落后 31 天）/ open PR 0 / 14 条 open issue `updated_at` 逐条不变 ⇒ **第 22 日静默**。ModelScope Turbo 仍 31 项 / 26 safetensors 零变化；文档站 404。**本轮不新增上游提案**。

**本轮坑**

- **判据维度单一**：同族变体（2D/3D）只差一个张量的维数，本机把 3D 当唯一合法形态 ⇒ 同族新件被误拒。**自检写判别式，不写唯一值断言**。
- **ComfyUI 的 GitHub API 首跳 301**（→ `repositories/589831718/...`）：`curl -s` 不带 `-L` 会把 301 体喂给 `json.load` ⇒ `TypeError: string indices must be integers`。
- `WebSearch` 连续第 **14** 轮不可用（未调用）；`huggingface.co` 官方域名仍 000，走 `hf-mirror.com`。

---

## 第 55 轮快照（2026-12-03 00:30）

| 源 | 时点 | 关键数字 |
|---|---|---|
| vpipe repo | 实时 | 283★ / 14 open issue / 29 fork / `pushed_at` **11-26T23:20:21Z** / HEAD `41a694a2` / release **v0.1.110**（11-01T11:12:27Z，落后 **32 天**）/ open PR **0** / `updated_at` 12-02T01:31（纯 star） |
| sd.cpp | 12-02T16:11 | #2315 Nucleus-Image（merged，13 文件 **+742/−0**）、#2488 DGL var（merged，5 文件 +279/−2）；**#2344 open**（11-13，+63/−3）、**#2357 open**（11-15，+904/−95） |
| ComfyUI | 12-02T15:16 | 五条 merged（#18091 / #18113 / #18111 / #18080 / #18105）**无 H3**；H3 仅 #18102 |
| LightX2V | 12-02T02:47 | #1780 `reuse shared CPU weights ... with a preload process`（`cpu_weight_store`） |
| ModelScope Turbo | 实时 | **31 项 / 31 文件**零变化 |
| 官方仓 | 实时 | `MiniMax-AI/MiniMax-H3` **12,424★** / 10-28；`-Image` **492★** / 11-11 |
| tela 引擎 | 12-02T17:06 | **101★**，C++20/CUDA，`format` 名 `tela_w4a4_v1` ≠ CLI `w4a8` |
| AX8860 | 12-02T11:52 | **14,616 dl** / 722 文件 / **双目录（Ref2V 独立 DiT）** / 768p t2v 520 s / NPU 39.0 GiB |
| MLX 移植 | 11-27T10:45 | 0★ / M3 Ultra 124f 横表（16.9 → 3.5 min；1344×768/2048 54 min；峰值 70–88 GB） |
| Shiftedx | 12-02T16:31 | 4 仓同秒发布，`gated: auto`，README **401** |

**坑**：`format` 实读件头（勿抄 README）；I8 可是 W4（判 `shape[1]*2`）；`curl -L` 跟 308；PR diff 走 API media type；镜像可用格式名直搜。

---

## 2026-12-03 02:30 · 第 56 轮（K422 / K425 / K426 / K427 / K430 / K431）

### K422 · 判活三读（本轮最重要的流程修正）

第 55 轮（12-03 00:30）在 `pushed_at` 仍显示 `2026-11-26T23:20:21Z` 时下了「**第 23 日静默**」的结论。实读本轮：

```
pushed_at              2026-12-02T17:08:23Z
commits[0].sha         493bea89fc242be
commits[0].author.date 2026-12-02T08:53:27Z
commits[0].committer   2026-12-02T16:42:47Z     <- 默认排序按这个
41a694a2               退到第 2 位
```

⇒ 该 commit 在 **12-02T16:42** 已落库，距第 55 轮检索**已 8 小时** ⇒ **静默是 6 天，不是 23 天**。

**规则（P119）**：每轮「静默 N 日」必须同时记录 **`pushed_at` / `committer.date` / `sha`** 三值，并写「与上轮 `last_run` 的差」。**「`pushed_at` 与上轮完全相同」本身就要重核 `commits` 列表再下结论**——不要直接采信。

**另一个陷阱**：`commits?per_page=N` 默认按 **committer** 排序。用 author 时间口述「最新提交是 08:53（8 小时前）」会得到与 committer 不同的故事。

### K422b · 官方前缀在 GitHub 与 HF 上是相反的

| 平台 | 正确前缀 | 反例 |
|---|---|---|
| GitHub org | **`MiniMax-AI`**（42 个仓） | `MiniMaxAI` org = 404 |
| HF org | **`MiniMaxAI`**（`MiniMax-H3` 5,446,995 dl / 6,679 like） | `MiniMax-AI/` 全部 404 |

⇒ **任何「canonical 前缀」结论必须带平台限定词**。本机 `stages/model-catalog.cc` 的 `.hf_path = "MiniMaxAI/MiniMax-H3"` 是**对的**（HF 侧）；K406 的「canonical 是 `MiniMax-AI/`」只对 GitHub 成立。

### K425 · H3 分区的 pieces 三条记录（上游做法，本机不可直接照抄）

```
H3-FL2VA-DiT  model_type minimax-h3-fl2va-dit  files = 整清单 - text_encoder/ - video_vae/ - audio_vae/
H3-Ref2VA-DiT model_type minimax-h3-ref2va-dit 同上
H3-VAE        model_type minimax-h3-vae        files = 只留 video_vae/ + audio_vae/
```

三条约束：① **无 alias**（`fl2va`/`ref2va` 仍是整分区句柄，精确名 > 包含名）；② **version 不得等于裸 `h3`**，故 VAE 用 `H3-VAE`；③ **取 pieces 的一方负责把共享目录铺进各分区**（链接或复制）。**三条都无 `parent_model_type`**（有 parent 会被 model-fetch 当 supplement 列缺）。

体积（官方 HF 逐层 tree 实测）：`FL2VA/transformer` 66.28 GB、`Ref2VA/transformer` 66.28 GB、`text_encoder` 66.73 GB、`video_vae/source/model.safetensors` 10.42 GB、`audio_vae/model.safetensors` 605.4 MB；**两分区 `text_encoder` 的 14 个 safetensors LFS oid 逐一对齐**（`6b9dfbc9…` / `d8bb44b4…` / `54f22e8b…`）⇒ 共享件确为同一字节。

### K426 · 删件必须「按件」而不是「按目录」

上游新增 `stages/model-repo-dir.h`（33 行，`{dir, named}`）+ `record_files_()` + `held_()`，删件只删**记录自己 pin 的 `files`**，并 `fs::equivalent` 跳过同一 inode（硬链接）。

**本机现状（危险）**：`stages/model-remove-stage.cc:193` 是 `fs::remove_all(lp, ec)`，`safe_to_delete_`（`:31-41`）只挡「空 / 根 / `.`」。而 **`MiniMaxAI/MiniMax-H3` 的 FL2VA 与 Ref2VA 两条记录共用同一 `local_dir`** ⇒ **删任一条会连另一条的 66 GB DiT 一起删**。

另一处：`stages/model-fetch-stage.cc:681-687` 的 `local_subdir` 只退**一层** `parent_path()`（注释自己写 "one level up"），而 Comfy-Org 的 `split_files/diffusion_models` 是**两层深** ⇒ 本机对该类件的「缺失检测」会指向错的目录。

### K427 · model-quantize 重跑同一输出目录会改写源

同时存在的三件事：

1. `stages/model-quantize-stage.cc:441` **`fs::create_hard_link(src, dst, le)`** —— 输出目录用硬链接铺；
2. `generative-models/quantize/model-quantizer.cc:148-155` **`std::ofstream out(path, std::ios::binary | std::ios::trunc)`** —— 原地截断写；
3. 同文件 `:398-400` **`fs::copy_file(..., fs::copy_options::overwrite_existing, ec)`** —— 覆盖硬链接目标同样改写源。

⇒ **输出目录复用（chained pass / 重跑）时，上面三条撞在一起 = 源权重目录的 `config.json` 与 sidecar 被改写**。上游修法：`write_file_` 改 `path + ".vpipe-tmp"` → `fs::rename`；`copy_sidecars_` **先 `fs::remove(dst)` 再 copy** + `fs::equivalent` 跳过原地；清旧权重时**额外按源目录的文件名清**（`diffusion_pytorch_model-*.safetensors` 前缀不含 `model`）；dense 输出写 **`_vpipe_dense: true`** 而非 `quantization`（后者会被 loader 当 affine pack 读）。

### K430 · MoE 专家件的 `base_file` 自述

`Winnougan/MiniMax-H3-MoE-Experts`（8 个 15.7 GB 件，共 118.7 GB）`__metadata__` **九至十一键**：

```
h3_moe        shared_e8t1
layers        15-34
hidden        5376
shared_width  3072
private_width 6144
num_experts   8
convrot_groupsize 256
base_format   int8_tensorwise/int8_tensorwise
base_file     minimax_h3_fl2va_pruned_int8_convrot.safetensors
lora_merged   step-60
lora_scale    1.0
```

⇒ 「只能配被构建的基座」从 README 嘱咐变成**件内可校验字段**。**风险分级**：若装配位不读 `base_file`，则「用 TriPRISM 专家件配 Sulphur3 基座」会**装配成功、跑完、出片**，只是数值错 —— 这是 K391「**丢弃**（不绑）」之后的第 2 种静默：「**配错**（绑了但配错）」。

### K431 · 第 11 类件容器：PyTorch pickle `.bin`

`mcuo/Minimax-H3-Turbo-Fusion-INT8`（12-01T23:41，64 dl，tag `diffusers:MiniMaxH3ModularPipeline`）：`transformer_ref_4step/diffusion_pytorch_model-00001..00014.bin`（**34.05 GB**）+ `.bin.index.json`（59,384 B）+ `config.json`，**无一个 `.safetensors`**。

**现有大类（累计 11）**：safetensors 单文件 / diffusers safetensors 目录 / axmodel 引擎导出 / GGUF / 覆盖件 / 权重+代码捆绑 / **pickle `.bin`** / …（判据 = 仓内只有 `diffusion_pytorch_model-*.bin` 且带 `.bin.index.json`）。`unsupported_quant()` 的 marker 列表（`comfy-checkpoint.cc:125-127`）**拦不住**——它按「文件名含某串」判，`.bin` 是后缀不是 marker。


## 第 57 轮快照（2026-12-03 04:30 · 15 类源）

> `WebSearch` 连续第 **18** 轮未调用（全部走 curl）。磁盘 66 GiB 可用，**0 下载 / 0 生成**。

| # | 源 | 端点 | 时间 / 状态 | 关键数字 |
|---|---|---|---|---|
| 1 | GitHub `tgo-app-dev/vpipe` | repo / commits×5 / releases / issues(open) / pulls | `pushed_at` **12-02T17:08:23Z** / HEAD `493bea89`（committer 12-02T16:42:47Z） | star **283** / forks 29 / open issue **14** / open PR **0** / release **v0.1.110**（落后 **32 天**） |
| 2 | 同上 · issue 逐条 | `issues?state=open` | 与第 54–56 轮**完全一致** | #59 11-16T09:12（0 评论，**25 日**）… #15 08-27 |
| 3 | sd.cpp `leejet/stable-diffusion.cpp` | commits×8 | **12-03 无新提交** | 末条 `95bb623c` 12-02T16:11（#2315）；最新 H3 = #2476（12-01T15:17） |
| 4 | ComfyUI（`curl -L`，308→`repositories/589831718`） | commits×10 | **12-03 无新提交** | 末条 `82994d9c` 12-02T15:16（#18091）；H3 仍只 #18102（单点第 3 次） |
| 5 | `sfumato-ai/MiniMax-H3-INT4` | `api/models` + `tree` + 头 | **12-02T19:42 重推** | 3 × 11.78 GB（**与 K382 逐字同**）；新增 `calibration/` 2 件 3.24 MB |
| 6 | 同上 · 逐张量 | 200 层 × 5 键 | 同上 | `q_weight` U8[N,K/2] / `w_scale` F16[N,K/256] / `smooth_scale` BF16[K] / `lora_down+up` r=32 |
| 7 | `sfumato-ai/MiniMax-H3-NVFP4`（**新仓**） | 同上 | 建 12-02T16:40 / **重推 19:42** | 3 × 12.53 GB；`__metadata__` 8 键（`format=nvfp4` / `block_size=16` / `hadamard=none`） |
| 8 | 同上 · 逐张量 | 200 层 × 4 键 | 同上 | `weight` U8[N,K/2] / `weight_scale` F8_E4M3[N,K/16] / `weight_scale_2` F32[1] / `smooth_scale` BF16[K]；前缀全仓单一 |
| 9 | tela `tools/quant/svdquant_calibrate.py` | GitHub contents API | main | 638 行；**`w_smooth = w·s` / `inv_smooth = 1/s`** |
| 10 | `Eth8/MiniMax-H3-ETH8` | 头 624 张量 | 12-02T19:52 | kohya flat / `alpha` 0-d / dim=alpha=128 ⇒ mul=1.0 |
| 11 | HF `search=MiniMax-H3&sort=lastModified`（25 条） | 镜像 | 实时 | `Shiftedx` **3 仓 gated**（api 可列 173 件 22.85 GB / resolve 401）、`ComfyCloudModel`、`tomedonaku29`、`ZeyuLing`、`cemalgnlts` |
| 12 | GitHub `minimax-h3 pushed:>2026-12-01`（126 条） | API | 实时 | `ZeroLu`(42★)、`fblissjr`(18★)、`supElement`(15★)、`hyukudan`(43★)、`tela` **102★** |
| 13 | ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files` | 实时 | **31 项零变化**（4step_v1.0 1,383,677,888 / 8step_v1.2_768p 1,543,291,302） |
| 14 | 官方文档站 / 中文社区 | `vpipe.app` / `docs.vpipe.app` / 掘金 / 知乎 / B站 | 实时 | **`vpipe.app`、`docs.vpipe.app` 全 000（首次）**；掘金 200 无增量；知乎 403；**B站 200**（上轮 412） |
| 15 | 本机源码 + 构建产物 + 安装版 | 行号回核 14 处 + `strings` | 本地 | `resolve_nvfp4_` / `is_aux_name` / `scan()` / `load_block_` / `affine_dequant.metal`；**`nvfp4_dequant`：源码 3 处、安装版 0 处** |

### 本机两时钟口径（第 57 轮起）

- **代码侧**：距末次 commit 的**小时数** —— 本轮 **11.7 h**（`pushed_at` + `committer.date` + `sha` 三读齐）。
- **issue 侧**：距最近 `updated_at` 的**天数** —— 本轮 **25 日**。
- **不要混写成一个「静默 N 日」**（K436）。
---

## 第 58 轮检索台账（2026-12-03 06:30 · 槽位 R=57，无实验）

> 判活三读：`pushed_at` / `commits[0].sha` / `commits[0].committer.date`。**HEAD 仍 `493bea89`**（committer 12-02T16:42:47Z），`pushed_at` 12-02T17:08:23Z ⇒ **距末次 commit 约 13.7 h**（本地 12-03 06:30）。issue 侧最新 `updated_at` 仍 **2026-11-16T09:12:21Z（#59）** ⇒ **第 25 日零动作**（以 issue 侧最后活动日 2026-11-08 的 #58 起算，12-03 − 11-08 = 25 日，与第 57 轮同值；**新增硬证据**：`updated:>2026-11-17` 的查询总数 **0** ⇒ 连 #59 的 11-16 之后也一条没动）。open PR 仍 **0**，release 仍 **v0.1.110**（11-01，落后 33 天）。

### 本轮真正的增量：`493bea89` 里「上轮 diff 扫描未覆盖的三块」

上轮（第 56/57 轮）逐 hunk 读了 `493bea89` 的 H3 分片 / TP / catalog / remove / quantize 五条线，但下面三块**当时只扫了 H3 相关文件**，未落到条目：

| # | 主题 | 上游位置 | 与 H3 的关系 |
|---|---|---|---|
| 1 | **`generate-image` 的 `batch_size` / `batch_mode` / `stop_images` / `batch_status`** | `stages/image-pictures.h`（新 86 行）+ `generate-image-stage.h` +127/−28 + `docs/STAGE-COMMANDS.md` +21 | 间接：H3-Image 走同一 stage |
| 2 | **MAGI-2 的 `model-quantize` 整 root 旁写 + `checkpoint_id` 跨机身份** | `docs/MAGI2.md` `493bea89` 版 + `docs/PLUGINS.md` +14 | 通用件：TP 同源校验对 H3 同样缺 |
| 3 | **`taew2_2` 作 MAGI-2 的 live preview VAE（36.3 dB / 0.45 s）** | `docs/MAGI2.md`「Knobs」 | H3 侧有自己的 TAE-H3 预览线，**不可互换** |

### 源覆盖台账（本轮 15 类）

| # | 源 | 读法 | 结果 |
|---|---|---|---|
| 1 | vpipe commits / repo / releases / issues / pulls | GitHub REST | **HEAD `493bea89` 未变**；open issue 14 / PR 0 / release v0.1.110 |
| 2 | vpipe `493bea89` 全文 | contents API 逐文件 | 见上表三块 |
| 3 | `docs/MAGI2.md` @493bea89 | contents API（25,839 B） | Quantized / int8+Sol / 两机分片四节全读 |
| 4 | `stages/image-pictures.h` @493bea89 | contents API（3,385 B） | 并行批的「逐图独有 / 共享」契约 |
| 5 | sd.cpp `leejet/` | commits×6 | **12-03 无新提交**；末条 `95bb623c` 12-02T16:11（#2315 Nucleus-Image） |
| 6 | ComfyUI | commits×6 | **12-03 无新提交**；末条 `82994d9c` 12-02T15:16 |
| 7 | LightX2V | commits×8 | 12-02 两条（`0e5e721e` skills / `996fc61a` offload，后者已在 K415）；**H3 线无新增** |
| 8 | ModelScope `lightx2v/Minimax-h3-Turbo` | api | **26 件零变化**，`LastUpdatedTime` 2026-11-24T14:36:39，70880 dl |
| 9 | HF 镜像 Turbo | `hf-mirror.com/api/models` | 1,847,716 dl / 1215 likes（首个可读的 HF 侧计数；`huggingface.co` 直连 **000**） |
| 10 | HF 新仓排序（createdAt desc，12 条） | 镜像 | 12-02 新增 `ComfyCloudModel/MinimaxH3-Latest`（含 `ref2va_orthfix_int8` 20.2 GB）、`cemalgnlts/MiniMax-H3-Image`（**int8_convrot 全套**：DiT 20.98 GB / TE 27.14 GB / VAE 1.17 GB） |
| 11 | `cemalgnlts` 逐件体积 | 镜像 tree | 三件全 int8 convrot ⇒ **H3-Image 首次有「整族 int8 convrot」第三方打包** |
| 12 | 官方文档站 | `vpipe.app` / `docs.vpipe.app` | **双双 000**（第 2 日）；`tgo-app-dev.github.io/vpipe/` **404** |
| 13 | 中文社区 | bilibili API / 知乎 | B站 **200**、知乎 **200**（上轮 403） |
| 14 | 本机源码 `repo/vpipe` @`d72c22f` | 行号回核 | 见各条目「与本机对照」 |
| 15 | 安装版二进制 | `ls` + 版本 | `/Applications/Vpipe Manager.app/.../vpipe` 107,088 B，11-14 01:21 |

### 本机两时钟（第 58 轮）

- 代码侧：**约 13.7 h**（`493bea89` committer 12-02T16:42:47Z → 12-03 06:30 CST）
- issue 侧：**第 25 日**（最后活动日 11-08 / #58；最近一条 `updated_at` 是 #59 的 11-16T09:12:21Z）
- release：落后 main **33 天**
## 第 58 轮检索台账（2026-12-03 06:30，后半段）

检索窗口 06:55–07:25（约 30 min）；前半段 06:30–06:50（约 18 min，已写入 18.58.1–.6 与本节前一条）。`WebSearch` **未调用（连续第 21 轮）**；`WebFetch` 未用。全部 `curl` 直连 GitHub REST / ModelScope / `hf-mirror.com`。

| # | 源 | 端点 | 结果 |
|---|---|---|---|
| 1 | vpipe repo | `repos/tgo-app-dev/vpipe` | `pushed_at` **`2026-12-02T17:08:23Z`**（与第 56/57 轮逐字同）、`updated_at` `2026-12-02T01:31:49Z`、star 283 / forks 29 / open issue 14 |
| 2 | vpipe commits×5 | `commits?per_page=5` | HEAD 仍 **`493bea89`**（committer **12-02T16:42:47Z** / author 12-02T08:53:27Z）⇒ **距末次 commit 13.7 h**（12-03 06:30 CST） |
| 3 | vpipe releases | `releases?per_page=2` | **v0.1.110（2026-11-01T11:12:27Z）**、v0.1.109（10-31）⇒ **落后 main 33 天** |
| 4 | vpipe open issues | `issues?state=open` | **14 条**，`updated_at` 逐条与 54/55/56/57 轮一致（#59 11-16 / #58 11-08 / #56 10-22 / #55 10-21 / #53 10-13 …） |
| 5 | vpipe open pulls | `pulls?state=open` | **0** |
| 6 | issue 时窗硬证据 | `search/issues q=repo:…+state:open+updated:>2026-11-17` | **total 0** ⇒ issue 侧 **第 25 日**零动作 |
| 7 | vpipe `493bea89` 文件树 | `git/trees/493bea89?recursive=1` | **1,900 项**；`taew2` 命中 **0**（路径级） |
| 8 | vpipe `493bea89` 整 commit diff | `Accept: application/vnd.github.v3.diff` | **1,414,603 B**；`taew2` **11 处**（`docs/STAGE-COMMANDS.md` 的 `preview_vae` 行 + `madebyollin/taew2_2` catalog + 896×512×125 实测），`checkpoint_id` **22 处** ⇒ 前一条 18.58.1 的「三块」在 diff 中全部找到 |
| 9 | `stages/image-pictures.h` @493bea89 | contents API | **3,385 B / 86 行**，逐字核对 18.58.2 的 K439 引文（「each picture owns its noise…」）✓ |
| 10 | `stages/generate-image-stage.h` @493bea89 | contents API | **53,691 B / 995 行** ✓ |
| 11 | `docs/MAGI2.md` @493bea89 | contents API | **25,839 B / 423 行** ✓ |
| 12 | ★★★ `AXERA-TECH/MiniMax-H3-Image-AX8860` | `tree?recursive` + `raw` + `resolve` Range | 419 文件 / 49 dl / 12-02T11:57；**`config/format.md`（1,721 B）= H3 首份权威 NVFP4 规范**；`adaln.safetensors` 头 5 张量；TE layer_000 头 3,144 B |
| 13 | ★★★ 同仓 `dit/block_manifest.json`（61,592 B） | `raw` | 每块 `qkv/out/fc1/fc2` 的 `payload/scale/scale2` 形状全表 |
| 14 | ★★ 同仓 `config/shapes.json` / `pdd_config.json` / `sigmas.json` / `model_index.json` | `raw` | 46 档分档 + `[0,used,padded]` 契约；6 档 sigma（1.0→0.0）；`_class_name = MiniMaxH3ImagePipeline` |
| 15 | `AXERA-TECH/MiniMax-H3-AX8860`（video） | `tree?recursive` | **722 文件**，两并列目录各 359 + `bin/axdiffusion-{cli,server}`；**`config/` 目录不存在**（`tree` 返 dict error） |
| 16 | sd.cpp `leejet/stable-diffusion.cpp` | `commits?per_page=6` | 末条 **`95bb623c` 12-02T16:11**（#2315 Nucleus-Image）⇒ **12-03 无新提交** |
| 17 | ComfyUI | `repositories/589831718/commits` | 末条 **`82994d9c` 12-02T15:16**（#18091）⇒ **12-03 无新提交**；H3 仍只 #18102（**单点第 5 次**） |
| 18 | LightX2V `ModelTC/LightX2V` | `commits?per_page=6` | 12-02 两条 `0e5e721e`（#1781 contribute-code skills）/ `996fc61a`（#1780 offload，K415 已记）；**H3 线无新增** |
| 19 | ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files?Root=` | **31 件**；`4step_v1.0` **1,383,677,888** / README 7,810 ⇒ **与 K270/K284/K289 逐字节一致，零变化** |
| 20 | HF 镜像新仓排序（12 条） | `hf-mirror.com/api/models?search=MiniMax-H3&sort=lastModified` | 12-02 最新：`sfumato-ai/MiniMax-H3-NVFP4`（16:50）、`Shiftedx/*-stream2` ×3（16:31）、`ComfyCloudModel/MinimaxH3-Latest`（13:57）、`AXERA-TECH/MiniMax-H3-Image-AX8860`（**11:57 / 49 dl**）、`javawock7618/comfy-MiniMax-H3-workflows`、`Deno2026/MiniMax-H3-DenoMix`（129,846 dl） |
| 21 | GitHub 仓搜索 | `search/repositories q=minimax-h3 pushed:>2026-12-01` | **130 结果**；新增 `nohave1688-k/comfyui-minmaxh3-lk`、`Timster666/runpod-minimax-h3-vision`、`Timster666/comfyui-minimax-h3-vision`、`Lido95/ai-video-director-skills`、`alaintoore-byte/SolarRenderer`；`fblissjr/ComfyUI-h3-explorations` 18★、`rogerwu188/qingshan-short-drama-production-line` 8★ |
| 22 | 官方文档站 | `vpipe.app` / `docs.vpipe.app` / `tgo-app-dev.github.io/vpipe/` | **000 / 000（第 3 日）/ 404** |
| 23 | 中文社区 | `api.bilibili.com` / `zhihu.com` | **301**（上轮 200）/ **302**（上轮 200）⇒ **重定向而非不可达**，第 5 次通路漂移 |
| 24 | HF 直连 | `huggingface.co/api/models` | **000**（第 3 日）⇒ 一律走镜像 |
| 25 | 本机源码 `repo/vpipe` @`d72c22f` | 行号回核 | `fp8-layout.cc:228-283`（nvfp4 resolver）/`:295-306`（`is_aux_name` 12 后缀）/`:245`（`F8_E4M3` 硬要求）；`metal-minimax-h3-transformer.cc:685-696`（AdaLN 维度）/`:832`（pruned 拒绝语）/`:969-1004`（`adaln_t_table` 分支）；`minimax-h3-image.h:57,60,61`；`minimax-h3-image.cc:47-72,90-140` |

### 本机两时钟（第 58 轮）

- 代码侧：**约 13.7 h**（`493bea89` committer 12-02T16:42:47Z → 12-03 06:30 CST）⇒ **夜间空档，非静默**
- issue 侧：**第 25 日**（最近 `updated_at` = #59 的 11-16T09:12；`updated:>2026-11-17` 总数 **0**）
- release：**落后 main 33 天**（v0.1.110 / 11-01）

### 本轮判据口径（新增一条纪律）

- **半字节件的 group 必须 `K = 2 × payload_cols` 再除**，否则得到 `group/2`。本轮就是靠这条纠正了 K419/K435 的「8 字节块」⇒ 实为 16。
- **`scale` 的 dtype 要单独看**：`U8` 装的 E4M3 位模式 ≠ `F8_E4M3` 张量。本机 `fp8-layout.cc:245` 只认后者。
- **`tree?recursive` 的返回值可能是 dict（error）而非 list**：先 `isinstance(d, list)`，否则 `TypeError: string indices must be integers`。
- **LFS 件不能用 `raw` 读头**：`raw/.../x.safetensors` 返回 130 字节指针文本，`struct.unpack('<Q', b[:8])` 得到 2.3e18。**必须 `resolve/main/...` + `Range` 并先 `xxd`。**
## 第 66 轮快照（2026-12-07 02:30 槽 · 实读 02:30–02:47 CST）

| 源 | 端点 | 读数 |
|---|---|---|
| `tgo-app-dev/vpipe` | repo / commits×5 / releases×3 | HEAD **`bbfa4119`**（12-05T02:43:31Z，**与上轮同值**）、`pushed_at` 12-05T11:37:42Z（**31.0 h**）、H3 最后变动 **39.9 h**、release **v0.1.110**（11-01T11:12:27Z，**35.3 天**）、star **287**、fork **29**、size **43,318 KB**、default `main` |
| 同上 | `search/issues?is:open` + `pulls?state=open` | issue **14**（#59 11-16 / #58 11-08 / #56 10-22 / #55 10-21 / #53 10-13 / #52 10-14 / #49 10-10 / #48 10-01 / #45 10-14 / #41 09-25 / #34 09-25 / #31 09-25 / #17 08-30 / #15 08-27），`updated_at` 逐条不变 ⇒ **20.4 日**；open PR **0** |
| 同上 | `updated_at` | 12-04T09:20:12Z（**纯 star**，K301 第 5 例） |
| `leejet/stable-diffusion.cpp` | `commits?per_page=12` | 12-06 四条 H3 相关：`da1c031` #2541（16:46 自适应 tiling）、`4449fcb` #2537（04:39 prelude 段）、`b853093` #2538（05:09 `--max-ram`）；另 `825c96f` #2539 API 线程 |
| 同上 | `pulls/2541` + 全文 diff | **merged 12-06T16:46:46Z**，24 文件 **+837/−265**；`minimax_h3.hpp` **+230/−74** |
| 同上 | `pulls/2537` + diff | **merged 12-06T04:39:36Z**，1 文件 **+5/−1**，纯 `mark_graph_cut` |
| 同上 | `issues/2542` | **open** 12-06T11:45，Metal VAE 慢 6.5×（含完整日志与两组秒数） |
| 同上 | `issues/2533` | **open** 12-05，`[Feature] more various weight spreading`（组件级分设备） |
| 同上 | `releases?per_page=3` | `master-1203-da1c031`（12-06T17:34）/ `master-1202-825c96f` / `master-1201-b853093` ⇒ **滚动 tag，非版本号** |
| `comfyanonymous/ComfyUI` | `commits?per_page=15` | 12-05T15:00 后 15 条，H3 相关 **3**：`6905872` #17989、`4fecde5` #17993、`a8c86af` #17971 |
| 同上 | `pulls/17989` + `commits/4fecde5` diff | #17989 **merged 12-06T02:33:00Z**（+15/−3）；`4fecde5` **3 文件 +111/−7 / +6/−2 / +10/−4**（diff 236 行全文实读） |
| 同上 | `issues/17988` | **仍 open**（spark-attn） |
| ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files?Recursive=true` | 31 项 / **26** safetensors（程序计数）/ 权重 **75,804,434,714 B** / 全部 **75,804,462,395 B** / 非权重 5；与 `ms64.json` **`(Name,Size)` 全量 diff 为空** ⇒ 第 **13** 日零变化 |
| 中文社区 | HEAD 探活 | juejin **200** / bilibili **200** / **zhihu 405**（HEAD 被拒，非 403） |
| HF | `api/models?search=MiniMax-H3` | **空 body**（json 解析失败）⇒ 未能实读 |

### 本轮口径纪律（新增两条）

- **「某后端在某操作上慢」先 grep 本机是否有同名算子**：sd.cpp #2542 说 Metal VAE 慢，根因是 **ggml 的 conv 无 implicit-GEMM 路径**；本机 H3 VAE 自写 `conv3d_hw_causal_*` 内核，**不走 ggml 的 conv** ⇒ 这是本机领先位而非缺口。**方向判错会把领先记成待办。**
- **探活用 GET 不用 HEAD**：zhihu `curl -I` 返回 **405** 是「拒绝方法」，与 403「拒绝访问」是两件事。

## 第 67 轮（2026-12-07 06:30）快照

| 仓 / 源 | 抓法 | 结果 |
|---|---|---|
| `tgo-app-dev/vpipe` | `repos` + `commits?per_page=5` | HEAD **`bbfa4119`**（12-05T02:43:31Z）、`pushed_at` 12-05T11:37:42Z（**35.2 h**）、size 43,318 KB |
| 同上 | `releases?per_page=3` | **v0.1.110**（2026-11-01T11:12:27Z ⇒ **35.5 天**）、v0.1.109、v0.1.104 |
| 同上 | `issues?state=open` + `pulls?state=open` | **14 / 0**；`#59` = 11-16 ⇒ **20.7 日**，`updated_at` 逐条不变 |
| `leejet/stable-diffusion.cpp` | `commits?per_page=12` | 12-06 四条：**#2541（16:46 自适应 token tiling，已记 K525）**、#2539、#2538、#2537 |
| 同上 | `pulls?state=open&sort=updated` | 10 条；#2544 FastWan 2.2、#2540 unix socket、**#2530 layer-split 显存（K541）**、#1970 Hexagon、#2357 H3 2D upscaler |
| 同上 | `pulls/2542` | **`404 Not Found`** ⇒ 上轮记的「#2542 = open PR」实为 **issue 编号**；须按 `issues/2542` 口径引用 |
| `comfyanonymous/ComfyUI` | `commits?per_page=15` | 12-06 共 15 条，H3 相关 2 条（`4fecde5` #17993、`6905872` #17989，**均已记 K528**） |
| 同上 | `issues/15426` + `/comments` | **本轮最高价值**：H3 每 17 帧周期暗帧（K539/K540）；created 08-08，**updated 12-06T06:23**，4 评论 |
| `MiniMax-AI/MiniMax-H3` | `issues/85` | **open**，10-05 开 / 10-20 更新，2 评论，「full INT8/BF16 unstable; pruned fine」 |
| ModelScope `lightx2v/Minimax-h3-Turbo` | `repo/files?Root=` + 四快照 diff | 31 项 / 权重 **26** / 75,804,434,714 B；与 `ms66.json`/`ms66b.json`/`ms67b.json` **全量 diff 为空** ⇒ 第 **15** 日 |
| HF `MiniMaxAI/MiniMax-H3` | `hf-mirror.com/api/models` | 280 文件 / 5,474,325 dl / 6,910 like / `lastModified 11-24T04:56`（**14 日不动**） |
| HF 新仓（`sort=lastModified` 15 条） | 同镜像 | `Alissonerdx/TE-PK`（12-06T22:36，**pk_lora_vision 升级**，K542）、`Smite79/Longvideos`（599 dl/140★）、`sfumato-ai` 两仓、`evankuo/...-MNN` |
| `sfumato-ai/tela` | `commits` / `releases` | **`API rate limit exceeded`** ⇒ **未能实读**，记「无数据」而非「无动作」 |
| 中文社区 | GET 探活 | juejin **200** / bilibili **200** / **zhihu 403** |

### 本轮口径纪律（新增三条）

- **同一个数字在两处含义不同，靠数值相等合并必错**：`17` 在 `17n+5` 是帧数对齐、在 `clip_length` 是分块长度。周期换算得到数字后，**先问「这个数字在此上下文里的物理量是什么」**，再看是否与既有条目同源。
- **「没测」与「测了没事」必须用不同措辞**：本机 `ffmpeg`/`ffprobe`/`cv2`/`imageio_ffmpeg` 全无 ⇒ K539 只能写「结构上可能存在、未观测」。写成「已验证无此问题」= 伪造证据。
- **匿名 GitHub API 60/h 会在第 12 次左右撞墙**：`rate limit exceeded` 时记「未能实读」，不写「该仓无动作」（同 K524 的 `000` 处理）。

## 2026-12-08（第 69 轮）Turbo Fusion 两档件的 header 实读

来源：ModelScope `lightx2v/Minimax-H3-Turbo-Fusion`（`repo?Revision=master&FilePath=…`，Range 读 0–1.2 MB，零下载全量）；本机对照 `generative-models/shared/runtime-lora.cc`。

- **两档件「零推理期元数据」**：8 步 lite_r32 件（665,148,812 B）header 128,984 B / 1089 张量，`__metadata__` 只有 `source / format / recipe / retained_spectral_energy_before_bf16 / rank / method`；4 步 lite_r32（同为 665,148,8xx B）1089 键**逐一相同、shape/dtype 零差异**，仅 `source`（`ours_mix_4step` vs `ours_mix_8step`）、`recipe`（`cm2200` vs `cm2100` + `larry_v4` vs `larry_v4_step600_ema`）、谱能量（0.98409 vs 0.97796）不同。**⇒ `video_shift` / `audio_shift` / 步数 / sigma 全都不在件里，只在 README。**
  - 推论：**P44 的前置只能「手改 shift 6.0→12.0（+ audio 3）」，不存在「读件自动跟随」这条路**——件头里没有可跟随的字段。K546 的「先读件头」在这次实读下判为「读了也没有」，不是「不用读」。
- **alpha 语义必须在 full / lite 两个档分开判**：
  - full 8 步（3,778,245,950 B，header 135,776 B）：1089 张量**全 BF16**，`__metadata__.alpha = "320"`，A 因子 rank 两档 **320（311 个）/ 32（52 个）**。**逐个读取 363 个 `.alpha` 标量超过 300 KB 窗口，只读到前 2 个（值 −0.003 / 0.0093，疑为读窗截断，不作结论）** ⇒ 「full 档 alpha 是否两源冲突」本轮**未能定论**。
  - lite_r32：363 个 `.alpha` **全 F32 标量、值全是 32.0**，rank 全 32 ⇒ `mul ≡ 1.0`；**无 metadata `alpha` 键**。
  - **本机读取优先级**（`runtime-lora.cc:445-451`）：先找 `<module>.alpha` 张量 → 否则用 `_meta_alpha` → 都无则 `mul = 1.0`。即 **逐模块张量永远压过文件级 metadata**。⇒ 若某件同时有 `metadata.alpha=320` 与逐模块 `.alpha=32@rank32`，本机取 1.0，**上游转换器若取 320/rank 则差 10×**（这一条是**风险提示，不是已证实的冲突**）。
- **Fusion 是「纯 LoRA 件」而非整权重**：1089 = 363 模块 × (A,B,alpha)，模块 = 50×`transformer_blocks.{i}`（21 个：attn q/k/v/o、ff 两路、`adaln_proj.linear` 等）+ `token_refiner` 36 + `norm_out` 3；**无任何非 LoRA 张量**、非 `blocks.0` 覆盖件。`adaln_proj.linear` 以 **rank-32 A/B 对**出现（`A [32,2688]`），**不是 DWD 的整张量覆盖**（对齐 K534/K552 的分层）。
- **ComfyUI 版是同一更新的换 QKV 拼写**：`_comfyui.safetensors` 各 5,209,509,820 / 808,241,732 B；README 明写「fuses Q/K/V and preserves each module's effective `alpha / rank` scale」。
- **Lite 是逐层 QR-product 截断 SVD**：谱能量 98.41%（4 步）/ 97.80%（8 步），README 自述「weight-space statistics, not perceptual quality scores」⇒ 与 K175 同口径。

**待复现**：GitHub 首页 `README` 的「video flow shift 12 / audio flow shift 3 / Euler」只来自 README，未在本机跑片。

## 2026-12-24（R100 深度学习槽）· 生态增量（K780–K784）

- **vpipe 主仓（K780，2026-12-24 实读）**：第 **16** 个连续静默槽——`pushed_at` 仍 `2026-12-22T11:36:49Z`，HEAD `62358c9a`，release `v0.1.130`（第 **21** 个 release 静默日），ahead 4 / behind 0，open PR 0，issue 14（同集合），**star 313（+3，仅 star 抖动）**。判活一律用 `pushed_at + commits[0].sha`，不用 `updated_at`。
- **sd.cpp（K781，12-23 一天 8 条）**：`#2698` Vulkan SageAttention + INT8 attention；`#2692` Vulkan attention/BF16/INT8 GEMM（含 `modulate_convrot.comp` + `residency_reclaim.cpp`）；**`#2683`→`4d6d662a` H3-Image 后端默认 2048×2048 + `--segmented-compute`（原 open PR 已并入主线）**；`#2699` fused CUDA ConvRot LayerNorm 负方差 clamp（单文件 `convrot_kernel.h`，与本机 P204 ConvRot int8 读侧同族但全在 CUDA 面）；`#2682` 小 Klein3 + 裸 TAESD；`#2661` SeedVR2 单帧 VAE 走 2D conv。**本机 build 130 按请求尺寸（H3-Image 最小面积默认 0），与 sd.cpp 默认 2048² 是两套口径**。
- **LightX2V（K782，12-23）**：`#1870` Wan2.2 首尾帧共用权重、`#1871` LightMusic LoRA 均非 H3；open PR `#1872` opt-in FP8 attention for MiniMax-H3 on RDNA4（H3 相关）。
- **HF 社区二创潮（K783，均待复现）**：① `anyMODE/minimax-h3-fl2va-turbo-8step`（7 个 8 步 CFG=1.0 Turbo LoRA + `minimax_h3_video_vae_degrid_r4_fp16` 5.21 GB 去网格 VAE，推荐 shift 6/3）；② `kabcnd/Kenzan-MiniMax-H3-Image-20B-PinGrid-GGUF`（H3-Image 20B Q3_K + Qwen3VL-32B，面向 sd.cpp/Apple Silicon 16GB，**gated MITNC-1.0**，仅元数据可读）；③ `BobMcoy/Minimax-H3-Temporal-Latent-Upscaler`（ComfyUI Python 节点包 + 微调原生 4× 时间潜空间上采样 V3，latent 空间修 fast-motion smear/rope）；④ `ibyteohdear/MiniMax-H3-Pruned-DMD-FL2VA-Turbo-Fused`（DMD 融合）。
- **ModelScope（K784）**：`lightx2v/Minimax-h3-Turbo` 第 **13** 槽零变化（31 files / 75,804,462,395 B）。
- **本机口径（build 130）**：dylib 80,414,400 B，feature 锚定正则 `^[a-z][a-z0-9._-]*/[0-9]+$` = **75**；`segmented-compute`/`degrid`/`PinGrid`/`Vulkan` **全 0**（sd.cpp/社区件非 vpipe 面）⇒ 本轮新知识本机 0 可复现路径，无实验。

## 2026-12-24（R101 03:00 补偿槽）· 生态增量（K785–K789）

- **vpipe 主仓（K785，2026-12-24 03:00 实读）**：第 **17** 个连续静默槽——`pushed_at` 仍 `2026-12-22T11:36:49Z`（与 R98–R100 逐字同），HEAD `62358c9a`，release `v0.1.130`（第 **22** 个 release 静默日），ahead 4 / behind 0，open PR 0，fork 31，issue 14（同集合 `[15,17,31,34,41,45,48,49,52,53,55,56,58,59]`、`updated_at 2026-11-16T09:12:21Z`），**star 313（持平 R100）**。判活用 `pushed_at + commits[0].sha`。
- **sd.cpp（K786，12-23 下半日 3 条增量）**：`#2703`→`43c763e8` fix: avoid CPU fallback for oversized 2D/3D convolutions（`src/core/ggml_extend.cpp` + `docs/guides/backend.md`，内存/性能层，与 P204 ConvRot int8 执行层同侧但 ggml 面）；`#2701`→`39725548` perf(vulkan): fuse split QKV packing + optimize Sage2 WMMA（8 文件，`vulkan/{attention,rope}.cpp`+`rope.hpp`+`shaders/{rms_rope_apply,sage_cm1,sage_pack}.comp`+`sage_quant.glsl`）；`#2684`→`d47b15fd` perf(qwen-image-2.1): prelude time+modulation as graph cuts（非 H3）；`#2695` docs Spectrum link。R100 已记 `#2698/#2692/#2683/#2699/#2682/#2661` 无变。**均 ggml/CUDA/Vulkan 面，本机 Metal 无对应**。
- **LightX2V（K787）**：HEAD `986a70b0`（12-23T09:54Z）与 R100 逐字同、无新合并；open PR `#1872`（opt-in FP8 attention for MiniMax-H3 on RDNA4）仍 open；ROCm/Sol-Attn for gfx1201 `#1583/#1598/#1599` 长期未动（updated 2026-11-11）。
- **ModelScope（K788）**：`lightx2v/Minimax-h3-Turbo` 第 **14** 槽零变化（31 files / 75,804,462,395 B，`.gitattributes` sha `247a3cfc…` 不变）。
- **HF 社区二创再扩（K789，均待复现，无 vpipe 通路）**：① **`Maximilian228/Geode-MiniMax-H3`（12-23T11:11Z）** —— 手机端 NPU 4-bit：DiT 50 块 4-bit（块矩阵 `fc2` 8-bit）+ **pi-H3 1.5 的 4 步 DWD adapter** + pi-H3 1.5 pixel head 8-bit + Qwen3-VL-32B 前 50 层 4-bit，video/audio VAE fp16；整机 **27.1 GB** 跑 Snapdragon 8 Elite（RedMagic 10 Pro），832×480 最长 20 s / 1344×768 最长 8 s，**仅 Geode 私有 NPU 格式**。② **`dimascr1978/MOSS-MiniMaxH3-Qwen3.5-2B-8GB-ComfyUI-Bridge`（12-23T10:04Z）** —— ComfyUI 小文本编码器桥：单个 **2.12 GB `Qwen3.5-2B-Uncensored-MOSS-TE-int`** 同时驱动 MOSS-Image 与 MiniMax-H3/Eros-Max Turbo（8 GB VRAM）。③ **`tarruda/minimax-h3-gguf`（12-23T02:24Z）** —— llamp.cpp GGUF（base MiniMaxAI/MiniMax-H3 + lightx2v-Turbo）。④ `ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused`（Pruned LightX8 混合融合）。
- **撞名判据（重要）**：本机 dylib `MOSS` **93 命中全是 `tensor-parallel-moss-image/1` + `MossImageModelConfigStage(...)`（vpipe 自有 MOSS-Image 模型）**，与 HF 的「MOSS 2B 文本编码器桥」**无关** ⇒ 新术语命中先读上下文再判归属（K301 撞名族续）。
- **本机口径（build 130，R101 复核）**：`--version 0.1(395c86f*0)`、`CFBundleVersion 130`、dylib 80,414,400 B（未换二进制）、feature 锚定 **75**；`segmented-compute`/`segmented_compute`/`Geode`/`LightX8`/`Sage2`/`p150`/`TAESD` **全 0**；`klein` 22/`Klein` 6、`Qwen3.5` 31、`MOSS` 93(=moss-image) ⇒ 本轮新知识本机 0 可复现路径，无实验（磁盘 14 GiB < 15 GiB）。
- **生态趋势**：社区已把 H3 推到**端侧 NPU 4-bit（Geode）**与**小文本编码器（Qwen3.5-2B 2.12 GB 双模）**，并出现 llamp.cpp GGUF；均非 vpipe Metal 通路，仅作生态记录（P213 扩展）。

## 2026-12-25（R102 深度学习槽）· 生态增量（K790–K796）

- **vpipe 主仓（K790，2026-12-25 实读）**：**打破 17 槽静默**——`main` HEAD `62358c9a` → **`b1b27b5b`（committer 2026-12-24T11:25:08Z，100 文件）**，`pushed_at` `2026-12-22T11:36:49Z` → **`2026-12-24T18:21:45Z`**，release 仍 `v0.1.130`（`395c86f5`，第 **23** 个 release 静默日），`compare` ⇒ **ahead_by 5**，open PR 0，fork 31，**star 316（+3）**，issue 14（同集合）。判活一律 `pushed_at + commits[0].sha`（`updated_at 2026-12-25T04:55Z` 仅 star 抖动）。
- **`b1b27b5b` 三大新能力（本机 build 130 全零命中，K791–K794）**：
  - **SeedVR2**（`seedvr2-upscale`）：ByteDance-Seed 一步修复/放大，ComfyUI repack（3B/7B/7B-sharp，fp16/int8 ConvRot），自身不放大（先 Lanczos 拉伸 图4×/视频2× 再修复），块流式+驻留，VAE 512 tile，工作集 ~12 KB/像素；`variant`/`dit_format`/`scale`/`mode`/`chunk_frames`/`temporal_overlap`/`vae_tile`/`color_correction`/`ane_*`/`i8_gemm`/`sage_attn`。DWD pixel-upscale 可改走它。
  - **`segment` stage（SAM 3 + Sapiens 2 matting，新 task）**：输出 `vpipe.segments/1`（masks/mask/foreground/rgba）。Sapiens2-matting-1b（仅人物合一 matte，图拉伸 1024×768，2.9 GB f16）；SAM 3（`facebook/sam3` gated，检测器 32 层 ViT+DETR，短名词短语/exemplar boxes，**无 NMS**，tracker 跟视频；1.6 GB f16）。键 `prompt`/`boxes`/`points`/`objects`/`track`/`score_threshold`0.3/`max_instances`16。
  - **Muse Glimmer 1.5 30B VLM**（`text-chat` GGUF）：Meta MSL dense VLM（30B + 50 层视觉塔），metal-compute 跑 llama.cpp GGUF，DFlash 2 drafter，3 滑动:1 全局层，softcap head；4-bit 需 32 GB+/盘 ~23 GB。**本机 `dflash` 222 命中仅 drafter 基础设施，非此模型**。
- **卫星仓（K795）**：**LightX2V `#1883`（12-25T04:54Z）feat(h3): multi-subject replacement and creative remakes**（`.agents/skills/h3-video-edit/` + `configs/minimax_h3/{remake,singularity_v3,subject_replace}.json` + `adaln_cache*.py` + `runners/minimax_h3/edit/*`；与本机 AdaLN bake 同主题但 Python 侧）；**`#1884` H3-Causal FP8 on Intel B70**；`#1890` relayvsr memory、`#1891` 去 vllm/sglang。**sd.cpp `#2716`（12-24T19:03Z）fix: restore separate vision reference resizing for H3 image models**（`dgl-templates/minimax_h3_image|p_h3_image/*` + `src/api/generation_image.cpp`）；`#2714` HIP WMMA、`#2705` clamp timestep、`#2711` Vulkan GEMM。
- **ModelScope / HF（K795b）**：ModelScope 第 **15** 槽零变化（31 files / 75,804,462,395 B）；HF 社区 LoRA 二创 `kentskooking/…AnimateDiff-LoRAs`（26k dl）/`…Motion-LoRAs`、`AmaLS367/…AmaFloat`、`leinops/…Uncensored-GGUF`、`TrevSpacer/p150` 等，均待复现、非 vpipe 通路。
- **P212 件头判据（K796，实验）**：Range 读 header 零下载对拍——**本机接受 fast-VAE 格式是无 `decoder.` 前缀、无 `conv_pre` 的 ComfyUI int8 ConvRot（`int8_tensorwise` + per-channel F32[N,1] scale + convrot_groupsize 64）**，与 CrispVAE 同形态；CrispVAE 与参考件 common 489、缺 4 键（proj_out/x_embedder 的 weight_scale+comfy_quant）、多 81 键（detail/anchor/tap_up/tap_gate）。**J2「缺 decoder.*」「量化不同档」两处前提被推翻**；runtime 二判（整件拒 vs 静默丢增益头）倾向「能过 blocks.*」，待实测。配置键 = **`fast_decoder`**；单帧图会被跳过，须多帧 clip。
- **本机口径（build 130，R102 复核）**：`--version 0.1(395c86f*0)`、dylib 80,414,400 B、feature 75；`seedvr2/sam3/sapiens2/muse-glimmer/vpipe.segments/1/vpipe.mesh/1/gaussians/trellis2/triposplat/segment-stage/seedvr2-upscale` **全 0** ⇒ `b1b27b5b` 三能力本机无复现路径，等 build 131（P168 守，release 落后 5 提交）。

## 2026-12-28（R109 03:00 补偿槽）· 上游与生态增量（K831–K839）

- **主仓（K831）**：`tgo-app-dev/vpipe` 连续第 3 槽同签名 `b1b27b5b|v0.1.130|321`（fork 32 / open issue 22 / open PR 0 / compare ahead_by 5 / pushed_at `2026-12-24T18:21:45Z`）；`silent_slot_check` = **NORMAL，SILENT_SLOTS=2**（卫星源与社区新件强制不降级）。来源 `https://api.github.com/repos/tgo-app-dev/vpipe`（2026-12-28 实读）。
- **vLLM-Omni 正式纳入 Pika H3 Flex 6 步（K834，★★）**：`recipes/MiniMaxAI/MiniMax-H3.md` 12-26/27 连续 4 提交——`54e238b3` 独立 sampler 提供 6 步 adapter、`097f3b7f` `continue_from`/`continue_into` 在其 sampler 下运行、`e0841113` 为 T2VA 请求提供 fl2va adapter；配套 `de8cf307` `continue_into` 原地重生成链中一段、`865b0c47` persist clip latents 使续接跨重启存活；另有 LiteVAE 解码器、`minimax_h3_vae_build_fp32`、双 24/32 GB 卡 TP2+DLO（前 20 块常驻、30 尾块流式）、在线 FP8、Fun-Controlnet-Union 控制路径。来源 `https://github.com/vllm-project/vllm-omni/blob/main/recipes/MiniMaxAI/MiniMax-H3.md`（2026-12-27）。与本机 R85 K675/K676 的 Pika 6 步 runtime 证据互相印证，无冲突。
- **Spark-H3 官方定量表（K835，★★）**：`arxiv.org/abs/2611.24256`（v1 2026-11-18）+ `github.com/zechengtang/Spark-H3`（12-27 push，249 star）= **R98 K762/K763 同一 Spark-Attn 路线**；官方 H3 20 步 / 345 帧 / 1344×768 定量：**10% 精确块密度 → DiT 去噪 2.49×、相对稠密输出 PSNR 24.81 dB；20% → 2.26× / 26.76 dB**（提速只算去噪、不含文本编码与 VAE 解码；PSNR 参照稠密输出非真值）。12-27 提交 `e1d4eaff`（移除退役 drop_k/chunk_path 指南）、`aa6c0be0`（diffusers 默认 shared Q-from-K reblock）、`2e0e6389`（复用 FP32 scratch）、`c5dc907d`（ComfyUI dual-anchor Spark + Kitchen 0.2.37/0.2.45）。与 R98 合成数据 4.6×/6.1× 口径不同，不可混用。
- **卫星仓（K832/K833）**：sd.cpp HEAD 仍 `400a5305`，新增 issue `#2768`（`opus.h` 构建失败）与 `#2744`（NVIDIA Vulkan 周期性 4–8× 降速，f16 MUL_MAT 38→1096 ms，CUDA 无影响）；`#2755` 256 px tile 护栏仍 open。LightX2V HEAD `f6682c13`，新 `#1902`（Kandinsky S2V 1.0）与 `#1844`（LoRA alpha 缩放修复）；ModelScope 31 files / 75,804,462,395 B 零变化（第 28 静默槽）；ComfyUI v0.50.0（12-23）+ `798b234e` frontend 1.62.4 / `3640a9fa` lanczos→torch / `42fcf290` RAVU（全非 H3）。
- **AMD 集群 / 社区实测（K836/K837/K838）**：16× R9600 HyperFlow 8 步 45 s 768p 9 镜 **427.026 s**（Base 20 步 3 次 222.327/220.942/219.175 s 且 MP4 哈希同；Cache-DiT 10 次复用 147.197→88.395 s；ROCm Causal Conv3d → Conv2d 等价 nRMSE 6.85e-7）；ModelScope `posts/441212` Toonflow 25 s/600 帧/704×1280/4 步 AMD 192G 冷 29:54（448.5 s/步），关分块/关 kitchen attention/直连 AITER 均无改善；zenn 12-11 pi-H3 1.5 + Spark-H3 RTX 3060 12GB 8 s 均 ~4.5 min（159.53 vs 379.64 s 种子/内容波动），白底近景拉远幻影用完整合成首帧 2/2 消除。
- **社区 LoRA / 镜像（K839）**：`scrya-com/dir-diffusion-h3-motion-transfer-dwd` 零 VAE 动作迁移 LoRA（rank-32 / blocks 0–45、尾块 46–49 冻结保 pi-H3 1.5 2 步 DWD 校准；DWD latent cos 0.9755–0.9873、flicker 0.00330–0.00450）；AutoDL `HyperFlow-H3-Flash-INT8`（12-26，5090 124 帧 ~50 s、稀疏 ~38 s，INT8 patcher 须 `legacy`）；`gordonz` 12-26 警示 ErosLite 叠 LoRA 生成时间翻倍；KinetiX Face Impact Slomo（12-27，强度 0.40，示例未公开核验）。以上均非 vpipe 读侧，生态记录。

## 2026-12-30（R116 01:00 主槽 · 手动续跑）· 上游与生态增量（K882–K884）

- **主仓/卫星第 4 同签名静默 + HF API 恢复（K882）**：`tgo-app-dev/vpipe` HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 322 / fork 33 / open issue 22 / open PR 0 / compare ahead_by 5 / `pushed_at 2026-12-24T18:21:45Z` 全持平；`silent_slot_check` = **DEGRADED / SILENT_SLOTS=4**，但本轮具备 P218 实跑判据，按 §P3-2 例外记 NORMAL 增量。sd.cpp `400a5305`、LightX2V `5b5d8f83`、ModelScope Turbo 31 files / 75,804,462,395 B（第 35 静默槽）均不变；ComfyUI `b4856d12`→`b1236404`（12-29 20:35Z Morphology mask #18748 + manager 4.8 #18737，非 H3）；LightX2V 新 open PR #1920（D-OPSD Z-Image-Turbo）/#1922–1929（Triton norm/VAE 融合，含 #1924 magi2 TurboVAE；#1921 gfx1151 H3 仍在）。**HF API 本轮恢复 200**（与 SOP 14.10「被拦」的时效快照不同，须逐轮复查）：12-30 新模型 `anyMODE/minimax-h3-fl2va-turbo-8step`、`ooklj2/MiniMax-H3-Phone-NPU`、`unNyx/minimax-h3-{image,video}-atomicunsloth-uncensored-gguf`，新 Space `Gtaboss22933/MINIMAX_FAST_IMAGE-TO_VIDEO_pi-H3`（02:40Z）。来源：GitHub REST + ModelScope files API + HF API（2026-12-30 实读），`logs/r116/{github-scan,models-scan}.json`。
- **Apple Silicon 两条 Metal/MLX 异机锚点（K883，非 vpipe 实现、待本机复现）**：① `kustomzone/h3-metal`（`github.com/kustomzone/h3-metal/blob/main/README.zh`）：FastH3 4 步 + 块稀疏注意力（120 视频块挑 12）在 M5 Max 128 GB / 768×448/49f 热机 **18.20 s**（h3.c 73.3 s / MLX 4-bit 134.6 s）；Metal 4 TensorOps 动态对称 int8 实测 119.3 TOPS；16–24 GB 档 `--ssd-streaming` 640×384/33f/20 步峰值 **10.6 GB / 77 s**，768×448/49f **10.8 GB / 140 s**（`H3_VAE_BF16=1` 16–24 GB 档不开，多 ~3 GB）。② `Argus-AiTeam/minimax-h3-mac`（`github.com/HeroOnline/minimax-h3-mac`）：24 GB M4 Pro MLX 流式原始 BF16 DiT + BF16 TE 1344×768/124f/4 步 **47m58.7s / 峰值 footprint ~15.8 GB**；校准 INT8 DiT + MLX Turbo 768×448/124f/8 NFE **1378 s / 最大 RSS ~12 GB**；Text Encoder 仅执行 H3 条件所需前 **50 层**（读 final norm 前 `hidden_states`，后 14 层不在路径）。⇒ 印证 K877 的 50 块 pruned DiT 与 24 GB 流式路线；均非本机 vpipe，不并入本机能力表。
- **官方 ComfyUI pruned 契约 + LoRA 增量（K884）**：`docs.comfy.org/zh-CN/tutorials/video/minimax/minimax-h3` 明写 pruned 把 AdaLN 存共享曲线表 `adaln_t_table`，模板加载 `minimax_h3_*_pruned_int8_convrot.safetensors`；完整构建上蒸馏的 LoRA 含 adaln 张量在 pruned 上形状不匹配被跳过，Turbo LoRA 无 adaln 两构建皆可；默认 shift **12**/audio **3**，FastH3 **10/3**，DMAD 4-step **12/2** + `lcm`；版本门槛 T2V/I2V/R2V 0.30.0+、多帧 0.34.0+、Fun ControlNet/稀疏注意力 0.35.0+、FastH3 0.36.0+、OmniRef 0.43.0+。ModelScope `Alissonerdx/Minimax-H3-ComfyUI` 12-27 更新至 **28.78 GB / 13.70B**（K852 记 12-24 26.98 GB），新增 Motion Transfer v2.0（须配 TARA-H3）、LMS v1.0 Repair（修快动作梳状拖影）、Image Multiple by Color v0.1；均非 vpipe 读侧，待复现。⇒ 与 K876/K877/K879 一致，无冲突。


- **主仓/卫星第 5 同签名静默 + HF API 再次非 JSON（K887）**：`silent_slot_check b1b27b5b 395c86f5 322 117` = **DEGRADED / SILENT_SLOTS=5**；main HEAD `b1b27b5b` / release `v0.1.130`(tag `395c86f5`) / star 322 / fork 33 / issue 22 / PR 0 / `pushed_at 2026-12-24T18:21:45Z` 全持平；`valtz` star 150→151。卫星：sd.cpp `400a5305`、LightX2V `5b5d8f83`（12-29 三提交无新增）、ComfyUI `b1236404`、ModelScope Turbo 31 files / 75,804,462,395 B（第 36 静默槽）均不变；LightX2V open PR #1921（gfx1151 MiniMax-H3）、#1924（magi2 TurboVAE）、#1926–1929（VAE/Triton 融合）仍未并。**HF API 本轮再次返回非 JSON**（K882 的 200 是瞬时快照，印证 SOP 14.10「须按日复查」）。按 §P3-2「具备实跑判据」例外记 NORMAL 增量 K885–K892。来源：GitHub REST + ModelScope API（2026-12-30 实读）。
- **TaoMate-H3 两岸卡片信息不一致（K888，待复现）**：GitHub `TaoLiveAIGC/TaoMate-H3/blob/main/README.md` 已列 2026/12/01 Taomate-F1（首尾帧流权重）、2026/12/12 TaoMate-RefVSR 权重、TaoMate-R1 Ref2AV 双适配器（opening + continuation）；ModelScope 卡片仍停在 2026-09-17 且写「FL2AV 待定 26/10/15 前发布」。官方 8×H20 96 GB 表：纯 DiT **14.810 s vs 169.572 s（11.45×）**、首可播放 **17.287 s vs 183.313 s（10.60×）**、峰值 DiT 31.37 GiB vs 32.03 GiB。⇒ 以 GitHub README 为最新事实源，ModelScope 仅作权重下载镜像。
- **社区提速实测聚合（K889，二手待复现）**：`https://mendaoai.com/q/video-audio/speed-up-local-video-generation`（写于 2026-12-24）：RTX 4080 3-step TaoMate 626.6→86.4 s（7.3×）、EasyCache 1.9× 叠 3 步无效、SageAttention 2.0× 但改人物构图；Endplan AI RTX PRO 6000 4 步 LoRA 0.75 47 s vs 20 步 192 s；nanora RTX 3090 int8 VAE 95.3→80.2 s 且画质指标一致；方知微 pi-H3 1.5 768p + SeedVR2 7B 4m10s vs 8 步原生 1080p 19m24s（`--spectral` 会闪斑丢道具）。
- **sd.cpp 生态交叉（K890，非 vpipe 读侧）**：MTools v0.2.18 修 `gguf-org/minimax-h3-gguf` 中 `audio_vae` 按字母序排在 `video_vae` 前被误绑为视觉 `--vae` 致 `VAE tensor 'first_stage_model.quant_conv.*' not in model metadata`；unsloth #20791 pin sd.cpp `u0c69df2`（MiniMax-H3 VAE 编码 padding 单分配 + GroupNorm 融合）；unsloth/MiniMax-H3-Image-GGUF L4 Q8_0 1.25 s/step、22.3 GB 可入 24 GB。来源：`github.com/HG-ha/MTools/blob/main/docs/releases/v0.2.18.md`、`github.com/unslothai/unsloth/pull/20791`（2026-12-30 实读）。
- **pi-H3 1.5 / HyperFlow 参数复核（K891）**：`comfyui-wiki.com/zh/news/2026-12-02-pi-h3-1-5` 与 `The_frizzy1/.../pi-h3-12gb/README.md` 印证 1.5 统一 `max_raw_t=1.0` + `final_step_size_scale=0.5`（1.0 为 0.93/0.96 + 0.6，不可混用）、DWD 加自蒸馏减轻闪烁、仅 FL2VA；RTX 3060 12 GB 864×480 5 s 2 步 52.2–52.8 s / 4 步 74.8–78.1 s，1280×736 2 步 103.4–117.5 s / 4 步 186.9–194.3 s。HyperFlow H3 Flash 4–8 步、INT8/GGUF、默认 1344×768/24 fps、`Li-Evan/awesome-opus-5.5-video-prompts/.../hyperflow.md`（更新 12-22）。
- **官方部署页边界（K892）**：`platform.minimax.io/docs/guides/local-deploy-h3`（审阅 2026-08-26，页面 11-18 更新）：Resolution Selector 不要选 1.0 MP（得 1376×768 超 H3-Base 768×1344 像素面积上限），须 0.98 MP 或 1344×768；美/欧/英/韩为 Excluded Territories；SGLang v0.5.17+ 为 Preview，vLLM-Omni 社区 recipe 基于 vLLM 0.26.0；开源权重不含 H3-Context-IR 与 H3-Regenerate-2K。


## R118 · 2026-12-31 上游与社区增量（K899–K901）

- **主仓判活（NORMAL，破 5 连静默）**：`silent_slot_check b1b27b5b 395c86f5 323 118` = **NORMAL / SILENT_SLOTS=1**；star **322→323**（第 6 槽首次变化），main HEAD `b1b27b5b`（2026-12-24T11:25:08Z）、release `v0.1.130`(tag `395c86f5`)、fork 33、open issue 22（#70 最新 12-27）、open PR 0 均持平。GitHub core API 一度 403 rate-limit（60/h 耗尽），改走 `github.com/.../commits/main.atom` + `releases.atom` + `search/issues` 成功（**新备选路径**）。
- **卫星新件**：LightX2V main 12-30 四提交 `21036b24`（decouple NAG from LongCat）、`c52c81f9`（#1935 MAGI-2 参考组支持 HTTP URL/Base64）、`d511638a`（#1920 D-OPSD Z-Image-Turbo，已合并）、`a27a7583`（#1931 TBDub）、`13b6c30b`（#1887 TBDub 降显存）；ComfyUI master `b1236404`→`efec4b05`（#18777 ImageInvert 支持 mask）；sd.cpp `master.atom` 仍 12-27 不变。HF API **本轮 200**（再次证明 SOP 14.10 是时效快照）。
- **模型生态新件**：`anyMODE/minimax-h3-fl2va-turbo-8step`（12-30T23:47:06Z，23 个 safetensors，含 degrid VAE 5,207,806,368 B 与 8-step CFG=1.0 Turbo LoRA v4.1 阵容，推荐 `v4.1_s3c160_80_raw` 1,268 MB、shift 6/3、测试分辨率 480p/1152×640/1344×768/1920×1088）；HF 12-31 新 `MATLOWAI/minimax-h3-fused-turbo-int8-convrot`（143,516 下载）、`MATLOWAI/minimax-h3-nvfp4`、`MATLOWAI/minimax-h3-turbo-shrink` 等；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 37 静默槽）。
- **社区实测（二手待复现）**：ModelScope `posts/441690`（JasonAngus，12-27 更新）本地 16 GB 档 Turbo 960×544/124f/4 步 **118 s / 15.4 GB**、1344×768/141f/8 步首尾帧 **424 s**（比无尾帧仅慢 ~5%）、RelayVSR x2 70 s、**原生音轨经 ASR 确认无人声 ⇒ 正式流程全静音+单独配音**（强印证 K894/K895）；`posts/441245` 768×1344/243f 4 步 470.73 s（101.07 s/it）、8 步 900.7 s；微信公众号 16 GB Mac mini M6 120 镜头短剧（544×960/90f/11.3 min/条，pruned INT8 convrot ~9 G + 8bit TE ~1 G + 4-step Turbo LoRA ~0.3 G ≈ 11 G 预算，通宵挂 `caffeinate -i`）；CSDN `172834992` M5 32 GB FL2VA 6 步 832×480 5/10/15 s = 8/22/42 min（15 s 峰值 ~25 GiB，安装需 200 GB 峰值、量化 5m13s、清源回收 118 GB），Ref2VA 704×512 8 步 70m04s vs 4 步 38m01s；Sogni changelog 12-30/31 Worker 1.0.331（H3 1080p/2K R2V 提速+去发丝色斑，+2.7 GB）与 Creative Agent Skill 3.84.0（Singularity V3 vs Prism R2V）。


## R119 · 2026-12-31 上游与社区增量（K903 / K905–K908）

- **主仓判活（NORMAL / SILENT_SLOTS=2）**：`silent_slot_check b1b27b5b 395c86f5 323 119` = NORMAL / SILENT_SLOTS=2；core API 本轮恢复 200（R118 403 为瞬时配额）；HEAD `b1b27b5b`（12-24T11:25:08Z）、release `v0.1.130`(tag `395c86f5`)、star 323、fork 33、open issue 22（#70 最新 12-27）、open PR 0、`pushed_at 12-24T18:21:45Z` 全持平（`updated_at 12-30T19:46:15Z` 变化不构成新代码）；`valtz` star 151。
- **P220 官方 fast decoder 资料**：HF `Efficient-Large-Model/Open-H3-Regenerate-2K`（2026-11-02 更新，非 gated）`vae_fast/fast_h3_vae_noncausal_24l.safetensors` = 6,471,256,328 B / 297 F32 张量 / 24 层 StreamRender-H3 蒸馏非因果解码器（1.62B 参数），整片一次解码、5 潜帧×16×16 token 窗口隔层移位；官方 B200 数据表（768P latent→2560×1440/5s，warm median of 3）：`standard_fwd + released VAE` 87.26 s、`sol_engine_fwd + released VAE` 37.39 s (2.33×)、`sol_engine_fwd + fast H3 VAE` 22.45 s (3.89×)，其中 VAE decode 1.6 s vs 15 s；refiner LoRA rank 576 合并相对误差 2.2e-8，3 Euler steps [0.909375, 0.857143, 0.666667, 0] CFG 1。**异机数据，仅作容量参考**。vpipe 官方 `docs/MINIMAX-H3.md` 记 M4 Pro 3.6×、~30 dB 偏离 released、权重 3.2 GB（released 4.6 GB）、124f@2K 工作集 12.2 GB（1080p×22 2.9 GB）。
- **卫星源**：LightX2V main 仍 12-30 五提交 `21036b24`；open PR 新增 #1939/#1938/#1937/#1936/#1933/#1930（含 `feat(rocm): FP8 attention kernel for MiniMax-H3 on RDNA4`），#1921/#1924/#1926–1929 未并；sd.cpp `400a5305` 不变；ComfyUI `commits/master.atom` 本轮空返回（异常，待复查）；HF API 200，12-31 新 `MATLOWAI/minimax-h3-nvfp4`/`turbo-shrink`/`e8-e2m1-hsvd-ldlq-alpha`、`kentskooking/MiniMax-H3-AnimateDiff-LoRAs`（35,841 下载）、`ddalcu/MiniMax-H3-FL2VA-MLX-Serve-{8bit,4bit}`、`AtomicChat/MiniMax-H3-Image-GGUF`（60,040 下载）；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 38 静默槽）；`MiniMax-AI/MiniMax-H3` star 13,087。
- **社区（二手待复现）**：ComfyUI-MiniMaxH3 v1.3.1（Auto VRAM BlockSwap / AdaLN pre-bake，24 GB RAM + RTX 5070 Ti 16 GB，int8 non-pruned 1024×640/5s ~15 s/iter）；优云智算 MiniMax-H3 镜像 v1.72（12-31）；Sogni Comfy Worker 1.0.330/331；M5 Air 16 GB 960×544/3.75s/8 步/4bit ~15 min 且热节流；lazu 三段式与 CawCut 情绪/语音标签教程。


## R120 · 2026-12-31 上游第 3 同签名静默 + 卫星源新件（K911–K913 / K916）

- **主仓判活（DEGRADED 阈值，按卫星源 + P220 实跑判据例外强制 NORMAL）**：`silent_slot_check b1b27b5b 395c86f5 323 120` = DEGRADED / SILENT_SLOTS=3；HEAD `b1b27b5b`(12-24T11:25:08Z)、release `v0.1.130`(tag `395c86f5`)、star 323、fork 33、open issue 22（#70 仍开；#68/#69 已于 12-27 关闭）、open PR 0、`pushed_at 12-24T18:21:45Z` 全持平。仍无 build 131 / release > v0.1.130。
- **卫星源增量（强制不降级依据）**：① **ComfyUI core API 恢复 200**，12-31 三提交 `507b5830`（09:47Z，CUDA/ROCm PyTorch 安装命令）、`d23ff2d4`（Qwen-Image 3.5 partner nodes）、`986ebad8`（Quiver/Google nodes）⇒ **K906「`commits/master.atom` 空返回异常」已复查解除，不是「无提交」**；② LightX2V 12-31 合并 #1942（MAGI-2 FP8 转换与推理示例）、#1943/#1945（per-request NAG control）、#1901/#1807/#1200，新开 #1941（Intel XPU 以 `torch.compile` 替换 MiniMax-H3 独立 SYCL RoPE）、#1939/#1938/#1937/#1936/#1933/#1932/#1934/#1940，#1930（RDNA4 H3 FP8 attention）仍未并；③ sd.cpp `400a5305` 不变；④ ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 40 静默槽）；⑤ HF `Open-H3-Regenerate-2K` `lastModified 2026-11-02T09:00:31Z`，`vae_fast` 6,471,256,328 B 未变。
- **MiniMax 官方自托管硬约束（异机 B200/H200/MI300X，非本机能力）**：`https://platform.minimax.cn/docs/guides/local-deploy-h3`（审阅 2026-08-26，12-31 实读）：H3 为 CFG 蒸馏模型，`--cfg-parallel-size` 必须为 1；H3 VAE 仅支持原生 tile 并行，纯 Ulysses 会在每 rank 复制完整 DiT，不能作为小显存容量路径；请求合批（`--step-execution --max-num-seqs 4`）不提升 H3 大请求吞吐；4×H200 `high`(Cache-DiT) 63.36 s vs `lossless` 85.49 s（1.35×，SSIM 0.9709）；ComfyUI 0.30.0+ 原生 T2V/I2V/R2V 模板；固定 MiniMax-H3 revision `42ed227e` + SGLang `2511743b`。
- **社区 CrispVAE 量化数据（二手待复现）**：Indhic AI 24 层 Sol-H3-VAE 骨干对照 36 层 stock 蒸馏 + ContentAnchor2D/DetailHead，接受相同归一化 latent；RTX 5090 1280×736 5 s 1.66 s / 15 s 4.70 s（stock tiled INT8 的 2.2–2.4×），INT8 1.56 GiB / BF16 3.05 GiB，细节颗粒 +6–18%；社区聚合 `zhouweiwei.com/?id=25`（2026-12-29）。仅作线索，不并入本机能力表。

## R121 · 2026-12-31 上游第 4 静默槽与卫星源增量（K919–K921、K923）

- **主仓第 4 同签名静默槽**：`tgo-app-dev/vpipe` HEAD `b1b27b5b`(12-24T11:25:08Z) / `pushed_at 12-24T18:21:45Z` / release `v0.1.130`(tag `395c86f5`) / star 323 / fork 33 / open issue 22（#70 最新 12-27）/ PR 0 / `valtz` 151 全持平；`silent_slot_check` = DEGRADED / SILENT_SLOTS=4，按 §P3-2 卫星源新件 + P198 实跑判据例外强制 NORMAL 增量。
- **LightX2V PR #1930 量化细节（异机 RDNA4，待复现）**：Radeon AI PRO R9700 `gfx1201` FP8 attention `rdna4_fp8_attn`，768×1344/124f 全请求 BF16 DiT 29 步 1057.6→708.9 s（−33.0%）、FP8 DiT 29 步 913.5→565.5 s（−38.1%）、4-step Turbo LoRA 175.7→127.5 s（−27.4%）；单 attention 37,869 tokens 418→196 ms（2.1×），临时显存 2071→1360 MiB；11 块 L2 误差 1.1–3.5%，相对 BF16 像素 PSNR 19–27 dB，但 32 条有台词视频 Whisper 全部转写正确；<2048 tokens 走 SDPA，尚 open。main 新增 `70da275e`（#1946 MLU fused GELU），PR #1941 Intel XPU 以 `torch.compile` 替 MiniMax-H3 独立 SYCL RoPE。
- **sd.cpp / ComfyUI / HF**：sd.cpp HEAD `400a5305` 不变，open PR 新增 #2788（full-frame H3-Image enhancement DGL template）、#2794（T5 换行→空格）、#2791（FLUX.3 Klein ConvRot GGUF）；ComfyUI HEAD `507b5830` 不变；HF 12-31 新 `StefanFalkok/Minimax_H3_Workflows`、`PotatoForge/minimax-h3-mini-turbo-loras`、`rzgar/minimax_h3_ref2va_fp8_e4m3fn`、`matlod/minimax-h3-turnaround`、`MATLOWAI/minimax-h3-nvfp4/turbo-shrink`；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 41 静默槽）。
- **★ pi-H3 1.5 2-step DWD 全精度件确认（P218 延伸可用）**：HF `Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors` = **3,806,541,560 B（3.55 GiB）** + `config.json` 863 B；根目录 4 个 INT8 ConvRot 件均 2,192,176,240 B（ComfyUI-only，vpipe 明确拒）。ComfyUI Wiki 12-02：2-step DWD RTX 3090/CUDA13 864×480 5/10/15 s = 14.6/36.4/73.2 s、1344×768 = 34.6/80.6/147.7 s；仅 FL2VA 主干、无 Ref2VA；内置 Sol-Attn INT8 明显劣化 pi-H3；1.5 需详细 MiniMax 格式提示词；`max_raw_t=1.0` + `final_step_size_scale=0.5` 官方 2/4 步统一（再印证 K915 优先级）。
- **社区二手（待复现）**：HyperFlow H3 Flash 13.7B fl2va / 13.9B ref2va、4/6/8 步无 CFG、5.2 s 6 步 4×B200 8.7 s / H200 36 s / RTX5090 92 s；The_frizzy1 `pi-h3-12gb` v2.0.1-beta（RTX3060 12GB + 32GB RAM，47.6 GB 磁盘）；AXERA AX8860 NPU 28 GiB CMM 11 任务实测（Ref2VA 15s 717.26 s、T2VA 5s 175.68 s、H3-Image 1024² 6 步 26.39 s）。均异机，不并入本机能力表。

## R122 · 2027-01-02 主仓破 4 连静默与 1 月新件（K927–K929）

- **★ 主仓破静默（K927）**：`tgo-app-dev/vpipe` **star 323→325（+2）、fork 33→34（+1）**；HEAD `b1b27b5b`（12-24T11:25:08Z）、`pushed_at 12-24T18:21:45Z`、release `v0.1.130`(tag `395c86f5`)、open issue 22（#70 最新 12-27）、open PR 0 全持平。`silent_slot_check b1b27b5b 395c86f5 325 122` = **NORMAL / SILENT_SLOTS=1**；仍无 build 131 / release > v0.1.130。core API 60/h 限流时 `search/repositories` + `search/issues` + `commits/main.atom` + `releases.atom` 可完整补齐三元组。
- **卫星源 2027-01-01/02 增量（K928）**：① ComfyUI `507b5830` → `0aa03ca6`（01-01 10:42Z #18794 Tencent Hy3D UV 4.0）→ `619d70d5`（01-01 15:29Z #18804 MAGI-2.5 Partner Nodes）→ `756a14f7`（01-02 00:36Z nvidia portable cu135 + Python 3.14，移除 torchaudio），全非 H3；② LightX2V main 仍 `70da275e`，新 open PR **#1955**（01-01 16:44Z Ascend persistent 2-pass Triton fused_adaln for H3），#1930/#1941/#1921/#1888 仍未并；③ sd.cpp master 仍 `400a5305`，新 open PR **#2804**（01-02 05:07Z CUDA/HIP/Vulkan projections/attention/VAE 解码加速），#2788/#2755/#2728/#2764 仍 open；④ ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 42 静默槽）。
- **HF 1 月新件与 Variable-Clock 重要更正（K929）**：`MATLOWAI/MiniMax-H3-Variable-Clock`（lastModified 12-31T23:35Z，MIT，20,552 downloads）作者 **12-24 公开更正**：K=3 Stage-2 的四个 rank-16 LoRA **均不优于不用 LoRA，其中三个显著更差**（24 clips/版，8 个未训练场景×3 seed，σ=0.973；无 LoRA PSNR 12.21 dB / sharpness err 0.767，最佳 `k3_flow_step400` 12.20 dB / 0.764 p=0.48；`k3_hisigma_flow_step1000_lateattn` 12.04 dB / 0.978 p<0.001）；有效杠杆是 `keep_fine_bands=3` + 两遍 `handoff_sigma=0.65` + 阻尼 RYS 中块循环（α=0.20）+ 降 σ 至 0.923（无 LoRA 15.56 dB / 0.430）。实现在 ComfyUI-MAINodes `exp-stage2-rys` 分支，**非 vpipe build 130 读侧**。另 01-01/02 新件：`HardGravy2/Minimax_H3_FLF_HardGravy_6_Step_Turbo_Merge`(01-02 02:11Z)、`kabcnd/Kenzan-MiniMax-H3-Image-20B-PinGrid-GGUF`(01-01 19:40Z, 3,916 dl, Apple Silicon Metal GGUF)、`digitalartdynamics/facadelab-minimax-h3-mirror`(01-01 22:16Z)、`AXERA-TECH/MiniMax-H3-AX8860`(01-01 12:55Z, 29,916 dl)、`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused`(01-01 07:05Z)；`Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter` 3,806,541,560 B 未变（P218 延伸件来源仍有效）。
- 来源：`https://api.github.com/search/repositories?q=repo:tgo-app-dev/vpipe`、`https://github.com/tgo-app-dev/vpipe/commits/main.atom`、`https://github.com/ModelTC/LightX2V/commits/main.atom`、`https://github.com/comfyanonymous/ComfyUI/commits/master.atom`、`https://api.github.com/search/issues`、`https://huggingface.co/MATLOWAI/MiniMax-H3-Variable-Clock/raw/main/README.md`、`https://huggingface.co/api/models?search=minimax-h3&sort=lastModified`（2027-01-02 实读）。异机数据待复现，不并入本机能力表；无量化冲突。

## R123 · 2027-01-02 上游第 2 同签名静默槽 + 卫星源状态变化（K937–K939、K941–K942）

- **K941 主仓判活**：`tgo-app-dev/vpipe` HEAD `b1b27b5b`(2026-12-24T11:25:08Z) / `pushed_at 12-24T18:21:45Z` / release `v0.1.130`(tag `395c86f5`) / star **325** / fork **34** / open issue **22**（#70 最新 12-27）/ open PR **0** 全持平 ⇒ `silent_slot_check b1b27b5b 395c86f5 325 123` = **NORMAL / SILENT_SLOTS=2**。core API 每 IP 60/h 限流在 13:30:42 重置；重置前 `search/repositories` + `search/issues` + `commits/main.atom` + `releases.atom` 可完整补齐三元组（再印证 K899/K927）。HF 01-02 顶新仍 `HardGravy2/Minimax_H3_FLF_HardGravy_6_Step_Turbo_Merge`(02:11Z)；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 43 静默槽）；`vantagewithai/MiniMax-H3-comfyUI-GGUF` 01-02 更新（525.35 GB）；`l1ngzi/MiniMax-H3-16G-HiFi` 12-28。
- **★★★ K937 sd.cpp PR #2804 由 open 转 MERGED（R122 K928 状态变化）**：`https://api.github.com/repos/leejet/stable-diffusion.cpp/pulls/2804` = `closed` / `merged_at 2027-01-02T05:19:18Z`（本地 13:19），合并提交 `ec7ae4c1cd891f5a7e86b104f325faac8c5cb0f4`（`perf: accelerate projections, attention and VAE decoding on CUDA, HIP and Vulkan`）。patch 含 SOL VAE HIP INT8 FFN、CUDA/HIP/Vulkan 投影与 GEGLU/RMSNorm 融合、direct 3D conv 视频 VAE 解码、Wave64 SageAttention2、CM2 Flash Attention、Qwen Image 2.1 INT8。**仅 CUDA/HIP/Vulkan 后端，无 Apple Metal 路径** ⇒ 不直接影响 vpipe build 130 或 `locmodel-h3-video` 的 Metal GGUF 路线；仍属 sd.cpp 侧重要状态变化（R122 记为 open PR）。
- **★★ K938 LightX2V PR #1955 量化（仍 open，异机待复现）**：`https://github.com/ModelTC/LightX2V/pull/1955`（01-01 16:44Z，head `ff09852`，base `70da275e` unchanged）为 Ascend 910PR/950PR 增加 persistent 2-pass row-tiled Triton `fused_adaln`（D=5376，35/35 单测通过）：950PR L=16k–32k 加速 **1.95–2.56×**、峰值分配 **−520..−1024 MiB**；910B4 1.18–1.38× / −504..−1008 MiB（短 L=4096 反慢 0.85–0.98×）；残差 `torch.equal` bit-exact，Norm+AdaLN max_abs ≤ 1 ULP；CUDA 零回归。**未跑 MiniMax-H3 全片 E2E**，不作本机能力。01-02 另新开 #1956/#1957（LTX-2 等非 H3）。
- **★★ K939 Sogni ForecastCache 默认上线（托管侧，2027-01-02）**：`https://www.sogni.ai/changelog/2027-01-01-create-standard-minimax-h3-videos-now-finish-up-to-50-faster-and-cost-up-to-25-less` 与 changelog 总页确认 Sogni Create v1.92.1：标准 MiniMax H3 **最快 −50% 耗时 / −25% 成本**，Video Control −40%，同全质量模型、默认开启且兼容 LoRA，可选 Conservative/Off；2K 两段仅首段省钱故收益更小。属 K771/K847 ForecastCache 的托管落地扩展，**无本机量化证据**。
- **★ K942 vLLM-Omni 双 DiT 与 ROCm 约束（异机待复现）**：vLLM 配方（`https://recipes.vllm.com.cn/MiniMaxAI/MiniMax-H3`）自 **#5720** 起单服务默认同时加载 FL2VA+Ref2VA 两个 52 层 66.3 GB DiT、共享 Qwen3-VL 第 50 层 51.5 GB 编码器与视频/音频 VAE；仅省显存时加 `--task-type`。ROCm 4×MI355X：`--enforce-eager` **勿加**（regional compile 约 +9.5%，首请求需预热）；`--cfg-parallel-size` **必须为 1**（H3 CFG-distilled，>1 显式报错）；VAE 仅原生 tile 模式，patch 并行度须为 1 或完整 DiT 组大小。
- 来源与日期：GitHub REST/Atom/search、ComfyUI commits、sd.cpp patch、LightX2V PR #1955、HF/ModelScope API、Sogni changelog、vLLM 配方（均 2027-01-02 实读）。无与本机实测冲突。

## R124 · 2027-01-02 22:47 主仓破 2 连静默：742d7c44 大版本提交（CodecOPSD / EverWorld-Omni / int8 VAE / face refine）

- **K944 ★★★ 判活与本机落差**：`https://github.com/tgo-app-dev/vpipe/commits/main.atom` + `https://github.com/tgo-app-dev/vpipe/commit/742d7c446d0c353b349bc4e8ded8c846c969d37c.patch`（author 2026-12-31 02:55:06 -0800，commit date 2027-01-02T10:45:39Z，pushed_at 2027-01-02T11:30:23Z，**259 文件 / 73,149 行 patch**）：main HEAD 由 `b1b27b5b` → **`742d7c44`**；release 仍 `v0.1.130`（tag `395c86f5`）、star 325 / fork 34 / open issue 22 / open PR 0；`silent_slot_check 742d7c44 395c86f5 325 124` = **NORMAL / SILENT_SLOTS=1**。本机已装 build 130（`0.1 (395c86f*0)`，libvpipe.0.dylib 80,414,400 B）读侧 strings：`codec_pruning`/`codecopsd`/`everworld_omni`/`face-track`/`face-stitch`/`shot-detect`/`all_modes_trained` 均 **0 命中**，`video_vae_dir` 1、`keyframes_with_references` 4、`i8_gemm_tier` 18 ⇒ 下列新能力全在 main、未进已装 App，须 build ≥131 或 symlink farm 才能本地验。
- **K945 ★★★ CodecOPSD V1.5（HikariDawn/CodecOPSD-H3-Ref2VA）**：`https://huggingface.co/HikariDawn/CodecOPSD-H3-Ref2VA`（sha `c2b05dab`, lastModified 2026-12-27T14:09:17Z）；`codecopsd_minimax_h3_ref2va_v1.5.safetensors` = **2,660,835,120 B（2.48 GiB）**，rank-128 LoRA 叠在 Pika H3 Flex ref2va adapter 与 6-step sampler 上。H.264 重编码参考，32×32 token 仅保留编码器花比特处（运动/残差），clip 至少剪 **66–70%** token；`video-ref-encoder` 新增 `codec_pruning`(off/exact/estimate/auto)、`codec_video_drop`、`codec_video_drop_select`(max/exact)、`codec_vlm_drop`、`reference_sizing: codecopsd`；`minimax-h3-model-config` 须 `audio: silent`（训练时音轨行置零）。`exact` 需 libx264（Homebrew 有，App 自带 LGPL FFmpeg 无），2048 行图约 2.6 GB host、3640 行竖图约 17 GB；`estimate` GPU luma 近似，与 exact Jaccard **0.78–0.93（图）/ 0.56–0.83（片）**；多机须每 rank 固定 exact/estimate + `tensor_parallel.codec_pruning: true`。上游对作者 7 个 golden 逐位复现掩码；M4 Pro 39f 端到端 DiT 读 4,376/11,208 参考行与 5,447/7,398 条件行，剪枝 42–86 ms/参考 vs 视觉塔 7–9 s、VAE 16–95 s；与作者差异：vpipe 用 VAE 后验均值而非 seed 42 采样。许可：MiniMax H3 Community License，**EU/UK/KR/US 不可用**。官方流水线 `prepare-codecopsd-h3-ref2va.vpipeline` + `codecopsd-h3-reference-to-video.vpipeline`。社区二手（`https://sd114.wiki/41665.html`，待复现）称 71.6% DiT token / 36.2% VLM token / 1.9× 加速（极端 8.4×）。
- **K946 ★★★ EverWorld-Omni 1.0（单 DiT 全模式）**：`https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI`（sha `7afe5525`, 2027-01-01T12:07:58Z）+ `https://github.com/everworld-games/EverWorld-Omni`；33B 单 transformer 覆盖 T2VA/I2VA/FL2VA/Ref2VA/**Compose2VA**（参考+关键帧/引导同请求），视频 24 fps + 32 kHz 立体声同 DiT 去噪（audio shift 3 / video shift 12，CFG 1）。Turbo 6 步 knots (1,0.75,0.5,0.25,0.10,0.04) shift 12/3、sigmas `1.0,0.972972973,0.923076923,0.8,0.571428571,0.333333333,0.0` + `diffusion-sampler-select method: dmd`（ComfyUI lcm）；Base 50 Euler。pruned AdaLN 为 **12 宽曲线**（Comfy-Org 8；vpipe 读任意 ≤32）；feature `minimax-h3-everworld-omni/1` 与 `keyframes_with_references`（按文件名 `everworld_omni*` 自动识别）；关键帧不经文本编码器，仅参考为 `<Picture i>`。逐文件 HF API 实测：turbo/base pruned int8_convrot = **21,135,268,568 B（19.68 GiB）**，pruned fp8 = 21,123,074,456 B，非 pruned int8_convrot = 34,038,892,334 B，bf16 = 66,280,487,288 B。官方基准（813 例）：Base 50 步 Overall 71.79 / Turbo 6 步 70.52 vs MiniMax-H3 Ref2VA 70.43；Turbo 6 步音频 6 指标全胜 H3 Ref（ATQ 7.4923 / SLS 4.2895 / SC 4.9397）。**许可含地域条款：EU/UK/KR/US 禁用**；中国境内不受该条款限制但须遵守 MiniMax H3 Community License。
- **K947 ★★★ Comfy-Org int8 ConvRot 视频 VAE**：`Comfy-Org/MiniMax-H3-video-vae-int8-convrot`（`minimax_h3_video_vae_int8_convrot.safetensors`，上游文档称 2.8 GB；HF API 本轮返回 `Invalid username or password` ⇒ 体积与文件存在性须 WebFetch/搜索侧二次复核，SOP 14.10）。解码器 144 投影 int8 + 加宽 GEMM，持 **2.3 GB vs fp16 4.6 GB**；与其自身 dense 解码逐位一致（`minimax_h3_vvae.an_int8_convrot_vae_decodes_as_its_dense_twin`），对 released VAE 测试 latent **rel-L2 1.0%**；挂 `vae-decode.config.video_vae_dir`，NE tier 可读其编码。`prepare-everworld-omni.vpipeline` 一并拉取。
- **K948 ★★ face refine chain / shot-detect / SAM 3 / er_sde 归位**：`docs/FACE-REFINE.md`（187 行）+ `docs/SHOT-DETECT.md`（98 行）：新 `face-track`（姿态记录或 OS 检测器出人脸 crop）、`face-stitch`（矩形/椭圆/SAM 3 mask 颜色匹配回贴）、`generate-video` 逐帧 strength、`er_sde` 正式加入 `diffusion-sampler-select`（SOP 12.3/13.1 把 `er_sde` 记为 σ 网格，需新 build 复核端口语义后再改旧结论）、`shot-detect` 报镜头边界与运镜、SAM 3 ViT 可拆行到 Neural Engine；achieved-FLOP/s 计量去重修复、chat drafter 失败回退普通解码。
- **K949 ★★ 卫星源 01-02 复核**：sd.cpp `https://github.com/leejet/stable-diffusion.cpp/commits/master.atom` 由 `ec7ae4c1`（K937）推进至 `46b35a91`（07:04:34Z，>2^31 元素张量转换/导出），中间 `a3c8aa49`（AVX2/AVX-VNNI INT8/W4 线性核）、`e8a7d564`（GGUF n_dims）、`0f73299c`（LoRA 软链）、`2fc91092`；**均 CPU/x86 与 GGUF 侧，无 Metal 路径**。LightX2V main 仍 `70da275e`，`https://github.com/ModelTC/LightX2V/pull/1955` WebFetch 复核仍 open（35/35 单测、950PR 1.95–2.56× / −520..−1024 MiB、910B4 1.18–1.38× / −504..−1008 MiB，未跑 H3 E2E，印证 K938）。ComfyUI master 仍 `756a14f7`（2027-01-02T00:36:06Z，cu135/Python 3.14）。ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 44 静默槽）。
- **K950 ★ 社区待复现**：`https://huggingface.co/The-frizzy1/The_frizzy1-Workflows/raw/main/workflows/minimax/pi-h3-12gb/README.md`（v1.2.0，12-06，12 GB VRAM，864×480/124f 2 步热跑 36.7 s / 冷跑 46.7 s、峰值 RAM 21.87 GB；4 步 RelayVSR 2× 2560×1440 270.8 s / 23.59 GB）；`https://comfyui-wiki.com/zh/news/2026-12-26-everworld-omni-comfyui`（12-26，33B 四工作流、6 步 Turbo LCM+6 sigmas、Base 50 Euler）；`https://comfyui-wiki.com/zh/news/2026-12-02-pi-h3-1-5`（pi-H3 1.5 更贴源图少闪烁但提示词更挑，2/4 步均 `max_raw_t=1.0` + `final_step_size_scale=0.5`）。均二手待复现，不并入本机能力表。
- 来源与日期：GitHub commits/main.atom + 742d7c44.patch、HF API、ComfyUI/sd.cpp/LightX2V Atom、WebFetch/WebSearch（均 2027-01-02 22:47–23:05 实读）。与本机实测无证据冲突（新能力未进 build 130）。

## R125 · 2027-01-02 23:00–23:12 03:00 补偿槽：K947 第二路径结案 + sd.cpp #2808 / Spark-H3 v0.2.2 / Lite-Encoder-2B + P218 延伸 2-step DWD 结案

- **K952 ★★★ P218 延伸结案（2-step DWD 本机实跑）**：`https://github.com/tgo-app-dev/vpipe` 与本机 `pipelines/r125-p218ext-{A-2step-dwd,B-4step-dwd}.vpipeline`（960×544/22f/24fps/seed 6/`autotune:false`/`i8_gemm:true`/pruned int8_convrot DiT 绝对路径 + 全精度 diffusers 适配器绝对路径）。下载 ModelScope `Lakonik/pi-H3/pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors`（3,806,541,560 B / 456 张量全 F16 / 105 `dwd_pixel_refiner.*` / 2 `dwd_norm_out` / 0 量化标尺；53 s @ 68.1 MB/s；磁盘 46→42 GiB）。A 2 步 **23.3 s / 244,336 B / DWD 像素头 0.6 s（8 layers over 5376-wide, 1123 MB held）**；B 4 步锚点 **38.4 s / 245,762 B**，与 R116 A-dwd **framemd5 + audio md5 逐位相同**（跨日漂移 = 0）。墙钟 −15.1 s / −39.3%；两臂均 22 帧 `-map 0:v` framemd5 + AAC 32 kHz stereo + `Error reported`=0、无 OOM；A vs B SSIM Y 0.439417 / PSNR avg 17.791473 属不同 σ 轨迹（SOP 12.3/13.9），不作画质排序。饱和度/过烧检查：A 三帧 mean HSV S 0.678514/0.639505/0.615863 均低于 B 0.720505/0.672749/0.661679，clip_frac_ge250 两臂均 0。证据 `report/snapshots/r125/p218ext-verdict.json`、`deliverables/r125/p218ext-contact-sheet.png`。
- **K953 ★★★ K947 第二路径复核成功（修正件路径）**：`https://huggingface.co/api/models/Comfy-Org/MiniMax-H3/tree/main/vae` 实读 `vae/minimax_h3_video_vae_int8_convrot.safetensors` = **2,811,065,184 B（2.81 GB）**、LFS oid `52a2c8c73583c86e4f41…`；`https://www.runcomfy.com/comfyui-workflows/model-files/minimax_h3_video_vae_int8_convrot.safetensors`（2026-12-23 校验）给出同尺寸与 SHA256 `52a2c8c7…5c8e60c0e`，ComfyUI ≥0.36.0 约 2× 解码加速（vs `video_vae_fp16` 5,207,808,496 B）；同仓另有 `minimax_h3_sol_vae_int8_convrot.safetensors` 1,988,306,504 B、`sol_vae_fp16` 3,596,335,728 B、`audio_vae_fp32` 605,254,808 B。⇒ **R124 K947 所记独立仓 `Comfy-Org/MiniMax-H3-video-vae-int8-convrot` 的 404/认证遮罩是路径误写**，正确落点为 `Comfy-Org/MiniMax-H3/vae/`；仍须 build ≥131（本机 build 130 无 int8 ConvRot VAE 解码实现）。
- **K954 ★★ sd.cpp PR #2808 新开（2027-01-02T13:48:14Z）**：`https://github.com/leejet/stable-diffusion.cpp/pull/2808`（ivanovalex32，open）新增两条 DGL 模板：`minimax-h3-image-mask-edit.dgl`（全帧编辑 + 羽化 mask 混合，mask 外逐位保留，需预膨胀，可选 Kandinsky-ImageSR-2.0 x1）与 `minimax-h3-regen-2k.dgl`（draft T2VA → H3 latent upscaler → IC refine up3 3 步 Euler，以 draft 为 video ref，输出 WebM）；`sd-cli -M dgl --check` 通过，CodeRabbit 风险 3/5（RGB/RGBA mask 失败、WebUI 表单忽略、diffusers→comfyui LoRA 预处理不可复现、重跑覆盖旧片）。**无 Apple Metal 路径**，不并入本机能力表。
- **K955 ★★ Spark-H3 v0.2.2（2027-01-01）+ ComfyUI 0.48.0 正式集成**：`https://github.com/zechengtang/spark-h3/blob/HEAD/README.zh-CN.md` 发布 `comfyui-v0.2.2`，升级 `spark-h3-kitchen 0.2.45`、精确计算内核优化、新增 **`independent-max` 布局**（推荐 0.98 MP / 2 MP 长视频）与 Ref2VA `sep-video` 稀疏范围；1344×768/14.4 s 演示 Fidelity 2.19× / Speed 3.12×（Dense 基线）。Spark-Attn 已由 Kijai（PR #17988）集成进 ComfyUI 0.48.0，官方 **Model Sparse Attention** 节点 `method=spark-attn` 可用；独立节点预编译包仅 NVIDIA CUDA（SM86/89/120，CUDA 13.0+），**无 Metal**。
- **K956 ★★ HF 01-02 H3 新件（异机待复现）**：① `k3scat/Lite-Encoder-2B-for-MiniMax-H3`（`f5956bbe`，2027-01-02T14:09:07Z，3.2 GB int8 Qwen3-VL-2B-Instruct + connector 取代 Qwen3-VL-32B 27.1 GB；需 ComfyUI-Lite-Encoder-MiniMax-H3 节点；RTX 5090 12 GB 新图 3.8 vs 10.2 s、编辑 9.1 vs 15.6 s、5 s 片 18.5 vs 26.9 s；提示词遵循率 H3-Image 文生图 84 vs 82%、编辑 79 vs 85%、H3 视频 85 vs 89%、Ref2VA 83 vs 83%、11 语言台词 96 vs 97%；32B 专属 embedding 如 `minimaxh3_bullet_time` 失效；MiniMax H3 社区许可 EU/UK/KR/US 禁用）⇒ **非 vpipe build 130 读侧**；② `metalteca-tech/vdn-minimax-h3-edge`（`42a6dde0`，01-01T15:58:15Z，FreeVideo 引擎 FP8 包 ~22.9 GB / 21.4 GiB，`cache/` per-tensor 与 `rowwise/cache/` per-channel 双格式，portable AdaLN 表省 ~26.02 GB，仅 NVIDIA/CUDA）。
- **K957 ★ 社区 pi-H3 2-step DWD 色彩警示与本轮对照（待复现）**：觉醒学院 `https://www.jxxy.net/ai/articles/minimax-h3-two-step-comfyui-speed-test`（2026-12-29 更新）ComfyUI 实测：2MP 两步直出可用，DWD 路线有颜色过饱和/烧蚀感（关稀疏线性注意力仍存在，已排除该因素），4 步更稳。本轮 vpipe Metal 2-step vs 4-step DWD 对照未复现过饱和（A mean HSV S 更低、clip_frac_ge250 = 0），但实现与对照臂不同，**不推翻社区结论**，仅作跨实现线索。
- **K958 ★★ 上游三元组与卫星源第 2 同签名槽复核**：`tgo-app-dev/vpipe` HEAD `742d7c44` / release `v0.1.130`(tag `395c86f5`) / star 325 / fork 34 / open issue 22 / open PR 0 / `valtz` star 153 全持平，`silent_slot_check 742d7c44 395c86f5 325 125` = **NORMAL / SILENT_SLOTS=2**（sd.cpp PR #2808、Spark-H3 v0.2.2、HF 新件强制不降级）；sd.cpp master 仍 `46b35a91`、LightX2V main 仍 `70da275e`（PR #1955 仍 open，#1956–#1960 新开均非 H3）、ComfyUI master 仍 `756a14f7`；ModelScope `lightx2v/Minimax-h3-Turbo` 31 files / 75,804,462,395 B（第 45 静默槽）；HF `Lakonik/pi-H3` `dc5e89e0` 未变、2-step DWD 件 3,806,541,560 B 未变。
- **K959 ★ MTools v0.2.18 H3 组件配对修复（sd.cpp/GGUF 侧，待复现）**：`https://github.com/HG-ha/MTools/blob/main/docs/releases/v0.2.18.md` 严格隔离 `audio_vae` 与 `vae`，修复 GGUF 仓中 audio_vae 按字母序排在 video_vae 前被误绑视觉 VAE 报 `VAE tensor 'first_stage_model.quant_conv.*' not in model metadata`；校准为 `minimax_h3_video_vae_fp16.safetensors`，H3-Image 配专属 2D VAE `minimax_h3_image_vae_fp16.safetensors` + 6-step PDD 蒸馏采样；已安装模型零重下自动纠偏。
- **K960 ★★★ vpipe build 130 2-step DWD 网格读侧判据**：`libvpipe.0.dylib` 含 `Lakonik/pi-H3-1.5-2step-dwd` 与 `a pi-Flow adapter whose path names release {}, which has no grid here (1.0 and 1.5 do)` ⇒ 2-step 网格由本机内置 pi-Flow 契约决定，**无需 ComfyUI 侧 `max_raw_t=1.0` / `final_step_size_scale=0.5` 配置键**；只需 `generate-video.steps=2` + 2-step DWD 全精度适配器绝对路径（`dit_dir`/`lora` 绝对路径，K880）。
- 来源与日期：GitHub commits/main.atom + search/issues + PR #2808、HF API/模型页、ModelScope API/resolve、RunComfy、Spark-H3 README、觉醒学院、MTools release（均 2027-01-02 23:00–23:12 实读）。与本机实测无量化冲突；K953 修正 K947 的件路径表述。
