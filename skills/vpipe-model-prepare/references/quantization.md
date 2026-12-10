# vpipe 量化机制与已知缺陷

> 2026-11-13 ~ 11-14 实测 · 源码：`vpipe-lab/repo/vpipe/generative-models/quantize/model-quantizer.cc`

## 1. `model-quantize` 的关键字段

```json
{
  "id": "quant-dit",
  "type": "model-quantize",
  "iports": [ { "src": "fetch", "oport": 0 } ],
  "config": {
    "src_model": "Comfy-Org/MiniMax-H3-Ref2VA",
    "output_name": "local/MiniMax-H3-Ref2VA-8bit-dit",
    "target": "dit",
    "bits": 8,
    "group_size": 64,
    "quant_modulation": true,
    "skip_existing": false
  }
}
```

| 键 | 说明 | 坑 |
|---|---|---|
| `src_model` | **必须是注册表里的键**，不是磁盘路径 | 官方 `prepare-minimax-h3-8bit.vpipeline` 写的是 `Comfy-Org/MiniMax-H3`，而 fetch 注册名是 `Comfy-Org/MiniMax-H3-FL2VA` → **静默 drain**（issue #15，main 已修） |
| `output_name` | **相对路径**（`local/...`），不是绝对路径 | 给绝对路径会写到别处 |
| `target` | `dit` / `text_encoder` | **`linear_branch` 留空时在 Ref2VA 下会选到未下载的模型 → `no DiT; skipping`** |
| `bits` | 4 / 8 | 4-bit 对图像模型高危，见 §4 |
| `group_size` | 64 | |
| `quant_modulation` | 量化调制层 | 建议开 |
| `skip_existing` | 已存在是否跳过 | 省时间用 `true` |

---

## 2. 8-bit 的机制

- **仿射分组量化**，group size 64
- **AdaLN 调制层（13B / 33B）强制 8-bit** —— 这些层对精度敏感，不能降到 4-bit
- **AdaLN 按步数预烘焙成表**：日志里

  ```
  baked AdaLN for 4 steps (7 rows) -- 51 projections (13216 MB of weights)
      replaced by 64 MB of tables, and no longer streamed per step
  ```
  这是**巨大的空间节省来源**：13216 MB 的投影权重换成 64 MB 的查表。
  步数不同，烘焙出的行数不同（HyperFlow 8 步 → 24 rows → 221 MB 表）。

**本机实测**：Ref2VA DiT 535 tensors → 8-bit g64，**259 量化 / 276 直通，82 秒**。
FL2VA 编码器 902 tensors（350 量化 / 552 直通）。

---

## 3. AdaLN 烘焙与「步数」的关系（容易搞错）

| 场景 | 烘焙行数 |
|---|---|
| Pika H3 Flex 4 步 | 7 rows |
| Pika H3 Flex 6 步 | 11 rows |
| Ref2VA 6 步 | 17 rows |
| HyperFlow 8 步 | 24 rows |

**行数不是步数**：AdaLN 每个步要展开成若干行（条件行 + 调制行）。
这行数差就是「参考图进入序列」的内部证据 —— 本轮消融实验就是靠它区分
「有参考」与「无参考」两组。

---

## 4. 🔴 图像模型的 4-bit 量化：高危，建议跳过

上游 **issue #41**（v0.1.68，M4 16GB）实测：

| 模型 | 4-bit 结果 |
|---|---|
| **Z-Image-Turbo** | 1024×1024 跑 28 秒后 **GPU command buffer 错误**；更小尺寸直接硬挂 |
| **Qwen-Image-2.1** | **静默输出全透明图** |
| FLUX.2 klein | 正常（说明 4-bit 路径本身没坏，是特定模型族的问题） |

**最危险的地方**：量化**报成功、日志零警告** —— 极易误发布。

### 建议

1. **不量化图像模型**（Z-Image 31 GB + Krea 33 GB 都是官方公开权重，可随时重下）
2. 真要省空间，**优先删整个模型目录**，而不是量化
3. 如果确实要量化图像模型：**只用 8-bit，且必须目检输出**（检查是不是空白/全透明）
4. **4-bit 一律不做**

**8-bit 在 Z-Image / Krea 上没有被上游验证过** —— 本机这两家跑的是 bf16 原始权重。

---

## 5. 量化产物的目录结构（8-bit）

```
models/local/MiniMax-H3-FL2VA-8bit/
├── diffusion_models/       ← DiT（7 分片 + index.json）
├── text_encoders/          ← 编码器（6 分片 + config.json + tokenizer）
├── tokenizer/
└── vae/
    ├── minimax_h3_audio_vae_fp32.safetensors
    └── minimax_h3_video_vae_fp16.safetensors
```

**Ref2VA 与 FL2VA 共用同一个编码器和同一对双 VAE，只有 DiT 不同。**
所以量化 Ref2VA 时**只需要量化 DiT**，其余硬链接复用（见
`assets/prepare-ref2va-8bit-hardlink.vpipeline`）。

**实测省空间效果**：
- 官方全量流程需要 **117.8 GB**（66.28 GB bf16 + 重新量化 33 B 编码器 + 双 VAE）
- 硬链接复用后**净增 33 GB**
- 校验：`stat -f "%i %l"` 两边的 inode 相同（links=2/5）即为硬链接成功

---

## 6. 量化后怎么确认成功

```bash
# 1) tensor 数量合理吗？
grep -iE "quantized|tensors|passthrough" prepare-*.log

# 2) 产物在位吗？
du -sh models/local/MiniMax-H3-*-8bit

# 3) 能加载吗？（这才是真正的判据）
#    直接跑一次生成，看日志有没有 "residency probe" / "DiT residency ended at N of 50 blocks"
```

**判据**：日志出现
```
DiT residency ended at 24 of 50 blocks (9717 MB)
```
说明是**流式驻留**（不是全量常驻），24 GB 机器上正常。

---

## 7. 量化不会自动写 `model_index.json`

**量化只产权重，不产配置**。非 Comfy-Org 来源的权重无法写 config，
量化只完成一半（issue #49）。所以：

- 只量化官方 Comfy-Org 权重；
- 硬链接复用时，记得把 `config.json` / `index.json` 一起链过去；
- 量化后**一定要跑一次真实生成**验证能加载，不能只看日志说"量化完成"。

---

## 量化 × `__metadata__` 自由 JSON（2026-11-28 · 第 37 轮）

> 来源：HF 镜像 Range 读头（Flash FL2VA/Ref2VA、8step v1.2）+ 本机源码树 grep。

**新一类盲区：结构参数不再写在张量形状里，而写在 `__metadata__` 的自由文本里。** 它**不影响加载成功**，只影响结果对不对——比 int8 盲区更难发现。

| 文件 | metadata 键 | 内容 | 本机 |
|---|---|---|---|
| HyperFlow H3 Flash | `hyperflow` | `{"format":1,"variant":"fl2va","weights":"int8_convrot","blocks":47,"dropped_blocks":[6,21,22],"rank_multiple":64,"convrot_groupsize":256,"source":"fl2va_int8_convrot","source_revision":"9e9ed14b…"}` | 无解析（grep `dropped_blocks` = 0、`rank_multiple` = 0）|
| lightx2v 8step v1.2 | `alpha` / `floating_dtype` / `key_format` | `"128"` / `bfloat16` / `minimax-h3-diffusers` | `_meta_alpha` 读它，但**与逐模块 `.alpha`（16/128）冲突** |
| Pika comfy 版（K257） | `conversion` | 自然语言「preserves unit scaling and omits explicit alpha」 | 只用于人工判读 |
| Fusion pruned（K212） | （逐模块 `alpha` 张量） | `alpha == rank` 全体成立 | 按模块读 |

**三条纪律**：

1. **读头后第一件事：dump `__metadata__` 全部键**（不是只看 `format`）。结构化参数（块数、删块表、rank 倍数、组大小）大概率在里面。
2. **`alpha == rank` 有两种语义**：Fusion（倍率惯例）与 8step v1.2（训练惯例）——行为都是 `mul = 1.0`，但**来源不同**，靠数值分不开，要看 metadata 里有没有 `conversion` / `floating_dtype` 之类的说明。
3. **data 区偏移计算**：`绝对偏移 = 8（长度前缀）+ header_json_len + data_offsets[0]`。漏掉 8 字节会读出任意 bf16 位模式（如 `1.836e+37`）**且不报错**。

---

## `alpha` 的四义（2026-11-28 第 38 轮新增，含第 3 态）

同一个键名 `alpha`，在不同 publisher 手里是四种完全不同的东西，**张量名 / shape / dtype 全都无异样**，只能靠 `__metadata__` 区分：

| # | 语义 | 判据 | 例 | `mul` |
|---|---|---|---|---|
| 1 | **强度倍率** | `alpha == rank`，metadata 有 `conversion` 说明 | Fusion pruned（K212） | 1.0 |
| 2 | **训练惯例** | `alpha == rank`，逐模块标量 | 8step v1.2（K270）、4 步 v1.1（α128） | 1.0 |
| 3 | **per-tensor 反量化 scale** | `alpha ≈ 1e-5 ~ 1e-3` 且**与 rank 无关**；metadata `quantization: "int8_per_tensor_scales_in_lora_alpha_v1"` | SOLRICKS int8 refiner（K283） | 当强度算 ≈ 1.5e-6（**错**） |
| 4 | **空模板 / 用途说明** | 多数键为空串；有意义的键是 `positive_phrase` / `negative_phrase` / `image_effect` | `H3_speed_slider_1.1`（K286） | 恒 1.0（α==rank） |

**本机读取顺序（`runtime-lora.cc:446`）**：**逐模块 `.alpha` 张量优先** → 缺失才回落 `_meta_alpha`（`__metadata__.alpha` / `lora_alpha` / `lora_adapter_metadata`）。`scalar_f32`（`:48-82`）收 **F32 / F16 / BF16 / I64 / I32**。

⇒ **P61 结案**：8step v1.2 的 51 个 rank-16 模块 **`mul = 16/16 = 1.0`**，**不会**因 metadata `alpha="128"` 变成 8。

### 两条硬纪律

1. **补 I8 因子读取时必须加负向断言**：`alpha < 1e-2 && alpha != rank` ⇒ **拒该模块并告警**，否则 SOLRICKS 类件会从「静默跳过」变成「静默乘 1e-6」（比现在更隐蔽）。
2. **读 bf16 标量后必须自检**：`u16 << 16 → f32` 才对；按 IEEE half（`<e`）解会得到 29.0 → `2.96875` 这种「看起来合理」的小数**且不报错**。**自检断言：`alpha == rank` 应成立**（对 1/2/4 三态都成立），不成立先怀疑解码。


---

## 第 5 个量化家族：SVDQuant W4A4（2026-11-28 第 39 轮，K292）

`QuantFunc/Minimax-H3-Quantfunc-4bit:minimax_h3_fl2va_4step_quantfunc_int4_r128.safetensors`
`x-linked-size` **12,368,339,576 B / 2608 tensors / 274,992 B header**；BF16 1151 + I8 832 + F32 625。
50 块 + token_refiner 2 块 + `final_layer`，**208 个线性 × 9 键**：

| 键 | dtype | 形状（`blocks.0.attn.out_proj`） | 含义 |
|---|---|---|---|
| `qweight` | I8 | `[5376, 3584]` | 4 bit 码，**2 nibble / 字节** |
| `wscales` | BF16 | `[112, 5376]` | **group 64 沿 INPUT**（7168/64=112） |
| `wgsums` | BF16 | `[112, 5376]` | 与 `wscales` 同形（zero-point 侧） |
| `proj_down(_scale)` | I8 / F32 | `[7168,128]` / `[8]` | **SVD 下投影，秩 128**（r64 档 64） |
| `proj_up(_scale)` | I8 / F32 | `[5376,128]` / `[5376]` | SVD 上投影 |
| `resq_vr(_scale)` | I8 / F32 | `[7168,128]` / `[7168]` | **残余低秩分支** |
| `smooth_factor(_orig)` | BF16 | `[7168]` | 平滑因子（208 / 200 个） |

**四组算术核验**（全对）：`qkv [21504,2688] & wscales[84,21504]`（5376/64=84）、`fc1 [28672,2688] & [84,28672]`、`fc2 [5376,7168] & [224,5376]`（14336/64=224）、`out [5376,3584] & [112,5376]`。

⚠️ **`resq_vr` ≠ NVFP4 的 `weight_scale_2`**：前者是**低秩残余分支**（I8 `[·,rank]` + F32 行 scale），后者是**张量级二级 scale**（F32 标量/向量）。两者都叫「残余/二级」，**判「是不是同一族」不能看键名有 `res` 或 `scale_2`**。

**本机结论（K293）**：`strings` 对 `qweight`/`wgsums`/`wscales`/`proj_down`/`proj_up`/`resq_vr`/`smooth_factor` **七键全 0 命中**（`qweight` 只在 `qwen3` / `drama3` 两条 LLM 通路）⇒ **不支持，且失败在判据层不是解码层**（无 `adaln_t_table`、无 `blocks.N.attn.qkv_proj.weight` ⇒ `metal-minimax-h3-transformer.cc:657-661` 直接 fail）。

**社区自报（待复现）**：PSNR 23.7 dB（vs bf16 同 prompt 同 seed）、RTX 4090 768² 124 帧 3.2 s/步、SM75/86/89/120。

## 量化家族现在有 5 个（能力矩阵要 5 列）

| # | 家族 | 代表件 | 本机 |
|---|---|---|---|
| 1 | Fusion（LoRA 融合进 pruned） | `lightx2v/Minimax-H3-Turbo-Fusion` | 支持（K212/K250） |
| 2 | Kijai W4A8 混合 | `minimax_h3_ref2va_pruned_w4a8_mixed` 11.77 GB | 支持（K178/K179） |
| 3 | int8 TensorWise + ConvRot | `Comfy-Org …pruned_int8_convrot` 19.53 GiB | 支持（K180/K215） |
| 4 | NVFP4 | `KalponicStudio/MiniMax-H3-Image-Ojon` | **部分**：已装二进制缺 `nvfp4_dequant`（K269 前身） |
| 5 | **SVDQuant W4A4 int4** | `QuantFunc/…int4_r128` 12.37 GB | **不支持（判据层）** |

## 判「409 / 404 / 000」的三类假信号（2026-11-28 补第三类）

| 现象 | 真因 | 判据 |
|---|---|---|
| `http_code=000` 且 `time_total == timeout` | 网络不通 / DNS 无响应 | **不是 404**，换镜像重打 |
| `http_code=403` 且 `content-length` 约 183 / 191 | gated 仓的**错误体长度** | 不是文件体积；先读 `README.md`（200 可读 ⇒ 仓在） |
| **`http_code=404` 且响应体约 55 KB** | **URL 漏写 `/resolve/main/`** | **先用一个已知好件做对照**，对照不通就是 URL 形态错 |

⇒ 批测体积前**必跑一次对照**（如 `Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_video_vae_int8_convrot`）。

---

## 第 6 个量化家族：GGML block（Rust `candle` 档）与 MLX affine —— 两类「形状即信息」的载荷（2026-11-28 第 40 轮）

> 来源：`SceneWorks/minimax-h3-candle`、`SarthakRawool/MiniMax-H3-Image-MLX-8bit-LowMem`（HF 镜像 `api/models` + header Range 读头）；本机判据出自 `metal-minimax-h3-transformer.cc:106-1160`、`shared/fp8-layout.cc`。**社区件均为待复现的存在性记录，未跑画质。**

### 6.1 GGML block（candle）—— 本机拒载在「`.scales` 缺失」

- 每个量化线性是**一个 3 维 `U8` 张量**：`{name}.weight = [out, in/32, block_bytes]`，**Q4_1 = 20 B / 32 权重（5.0 bpw）**、**Q8_0 = 34 B / 32（8.5 bpw）**；scale/min **内联在 block 内**，**没有 `.scales` / `.biases` 兄弟张量**。
- `config.json` 只写 `{"quantization":{"bits":8,"storage":"ggml"}}` —— **`storage` 是本机不认的键**，且**缺 `group_size`**（本机默认 64）。
- 本机路径（逐支推演）：`config_from_json` 能过（`MiniMaxH3Transformer3DModel` / bits=8）→ `linear_()` 找 `nm+".scales"` = **nullptr** ⇒ 量化分支整体跳过 → 回落 `weight_()` → `U8` → `to_bf16_()` 的 U8/I8 分支 → `decode_tensor_bf16` 因**无 `comfy_quant` 记录**失败 ⇒ 空 Linear ⇒ **`fail("not in the checkpoint")`**。
- 体积实测：`q8/transformer` **35,301,767,680 B / 14 分片**（首片 2,649,323,752）、`q8/text_encoder` **33,711,827,808 B / 1003 键（含 `layers.50`/`layers.51`）**。
- ⚠️ **算术陷阱**：**Q8_0 = 8.5 bpw > FP8 的 8.0 bpw** ⇒ `q8` 35.30 GB **比 `4step_v1.1_768p_fp8` 的 34.02 GB 还大 3.8%**。「q8 比 fp8 小」是错觉。

### 6.2 MLX affine —— 本机拒载在「`config.json` 缺失」，且补 config 更危险

- 形态：`weight U32`（**4 码 / 4 B 每字**）+ `scales` / `biases` **BF16**，`group_size = 32`（**只写在 README**）。
- 结构上**完全合本机判据**：`adaln_t_table F32 [1025,8]` + 融合 `blocks.N.attn.qkv_proj.weight` ⇒ `comfy_saved` 两条满足；`adaln_proj.linear.weight [96768,8]` ⇒ 8 宽 pruned，`time_dim==8` gate 通过。
- 实测：`transformer/` **23,327,880,544 B（154 分片 + 1 index）**、`text_encoder` 20,201,866,240（layers 0–49 / 4-bit g32）、`vae` 807,783,088、`vision` 1.2 GB、`vae_encoder` 0.36 GB；**`transformer/config.json` = 404**。
- **★★★ 关键陷阱（补一半 config 就变静默错值）**：`out_proj.weight [5376,1792]` ⇒ 1792×4 = 7168 B/行 ⇒ 真值 **K=7168 / 8 bit**；`scales [5376,224]` = 7168/32 ✓。若按本机默认 **group 64** 推：`K = 224×64 = 14336`，`bits = 1792×32/14336 = 4.0` ⇒ `l.bits = 4`，**8 bit 码按 nibble 解**。**尺寸校验全过**，因为 `K` 与 `group` 同比缩放（`K = scols × group` 恒成立）。
- ⇒ **纪律：`scales` 列数只能验「group 自洽」，不能验「bits 对」；`group_size` 必须来自文件声明，不得默认 64。**

### 6.3 判据更新：「量化参数声明位」是能力矩阵第 4 维

| 家族 | 载荷形态 | 兄弟张量 | 本机失败位 |
|---|---|---|---|
| Fusion int8 ConvRot | `I8 2-D` + 标量/逐行 `weight_scale` | 有 | 可读 |
| Kijai W4A8 | `I8/U8 2-D`（2 nibble/B） | `weight_scale` | 可读 |
| NVFP4 | `U8 2-D` swizzled | `weight_scale` + `weight_scale_2` | kernel 层（`nvfp4_dequant` 缺失） |
| SVDQuant W4A4 | `I8 qweight` + 8 兄弟键 | 9 键 | 键名缺失层（无 `.weight`） |
| **GGML block（candle）** | **`U8 3-D` `[out, in/32, block]`** | **无** | **量化参数内联层（`.scales` 缺失）** |
| **MLX affine** | **`U32 2-D`（4 码/字）** | **`scales`/`biases` BF16** | **配置缺失层（`config.json` 404）** |

⇒ **`dtype + shape 组合` 一眼定家族**：`U8 2-D` = int8 码 / `U8 3-D` = GGML block / `U32 2-D` = MLX / `I8 2-D` + `weight_scale` = ConvRot。

---

## 7. 第 41 轮（2026-11-29）：`hadamard` 声明位 —— 错基反旋转 = 静默错值

### 7.1 `convrot` 的两个 256 阶基不是同一个算子

- 本机 `fp8.h:184-190` 的 `convrot_unrotate` 用 **regular Hadamard**：4×4 `[[1,1,1,-1],[1,1,-1,1],[1,-1,1,1],[-1,1,1,1]]/2` 的 `kron` 幂。
- 社区新件 `Joyboyreturns/MiniMax-H3-Image-MLX-w8a8` 的 `dit/dit.json` 显式声明 **`"hadamard": "sylvester"`** + `"rot_group": 256` + `"bits": 8` + `"fused_qkv": true`。
- 实测（pure-Python，n = 4 / 16 / 64 / 256）：`kron(M4)` 与 Sylvester 阵 **n=4 就有 10/16 项不同**、n=16 有 120/256 项不同；两者都正交，但**不是同一个算子**。
- **★ 后果（本轮最重要的数值结论）**：把「Sylvester 基下量化」的码用「regular 基」反旋转，n=64/256 随机向量实测 **relL2 = 2.04 / 2.06（RMSE 1.43×）、余弦 ≈ −0.02** ⇒ **权重与真值近乎正交（等同噪声），日志零错误**。

| 基 | 生成方式 | 本机 | 声明位 |
|---|---|---|---|
| regular | `kron` 幂 M4 | ✅ `convrot_unrotate` | `comfy_quant` 的 `convrot` + `convrot_groupsize` |
| sylvester | `kron` 幂 `[[1,1],[1,-1]]` | ❌ **无分支** | `dit.json` / `te.json` 的 `hadamard`（**本机不读这两个文件**） |

⇒ 量化家族表加第 7 行「MLX w8a8 ConvRot（Sylvester 基）」，失败位 = **旋转基声明层**。
⇒ **纪律：`comfy_quant` 的 `"convrot": true` 只说明「转了」，不说明「用哪个基」。基是第二个必读声明位。**

### 7.2 预烘 AdaLN 表：第 5 种 AdaLN 存储形态

| 形态 | 键 | 出处 |
|---|---|---|
| pruned 曲线 | `adaln_t_table [1025,8]` | 官方 pruned / Kijai |
| H3-Tiny | `adaln_t_table [1025,16]` | K162 |
| FewStep | `linear_1 [8,2688]` + `linear_2 [96768,8]` | K162 |
| 预烘 t-MLP | `proj_out [2688,5376]` + 8 宽折叠基 | SVDQuant / K292 |
| **按 t 预烘 6 参数表** | **`modulation/NN.safetensors`：`table BF16 [7,2,6,5376]` + `timesteps F32 [7]`**（`norm_out` 为 `[7,2,5376]`、`temb` 为 `[7,2688]`@`silu_temb_bf16`） | **MLX w8a8，K310** |

`[7,2,6,5376]` 的三维读法（据 `config.json`）：**7 = 采样器实际用到的 t**（`t = 1 - sigma`，编辑参考另加 `0.999`）、**2 = 两套**（首/末帧或 ref/align）、**6 = shift/scale/gate 各 2**。
⇒ 本机只有「表 + 宽度」与「MLP」两支，**没有「按 t 预烘」这一支**；且这套件**同时没有 `adaln_proj`**，所以 `is_diffusers_layout()` 的三条判据（要 `transformer_blocks.0.adaln_proj.linear.weight`）也过不了。

### 7.3 bnb LLM.int8 的第三个 scale 拼写：`SCB` / `weight_format`

`addlabsviral/minimax-h3-combined` 的 `text_encoder/model.safetensors` = **1954 tensors**（BF16 610 / F32 448 / **I8 448** / U8 448），后缀 `weight 883 / SCB 448 / weight_format 448 / bias 175`。

- 每个量化线性 = `weight I8 [N,K]` + **`SCB F32 [N]`**（per-output-channel scale）+ **`weight_format U8 []`**（0-d 标量，载荷实测是 **1 字节 `0x00`**，**不是 JSON**）。
- `config.json` 的 `quantization_config` 是 **bitsandbytes**：`load_in_8bit true`、`llm_int8_threshold 6.0`、`llm_int8_skip_modules = [model.visual, model.language_model.embed_tokens, model.language_model.norm, lm_head]`。
- 本机源码树 `grep -r "SCB"` = **0**、`weight_format` = **0** ⇒ **第 6 类不可读形态：scale 的第三个拼写**（已有 `.weight_scale` / `.scale_weight` / `.i8x_scales`）。
- ⚠️ **与 ConvRot 的区别**：`SCB` **无 `comfy_quant` 记录、无 256 组旋转**（bnb 是纯 per-channel）。⇒ **「有 I8 + 有 per-row scale」不能自动判成 ConvRot**：少了旋转就少一次 undo，读进来是「少一个旋转」的错值 —— 比错基轻，但仍是**静默错**。

### 7.4 「I8 + 逐行 scale」三种拼写的判别表（补第 40 轮四维）

| 拼写 | 伴随记录 | 要 undo 旋转? | 本机 |
|---|---|---|---|
| `.weight_scale` + `comfy_quant{int8_tensorwise, convrot, 256}` | 有 | 是（regular 基） | ✅ 可读 |
| `.SCB` + `.weight_format`（bnb） | 无 | **否** | ❌ 键名缺失层 |
| `.weight_scale` 但**无** `comfy_quant` | 无 | 未知 | ❌ **明确拒载**（`fp8-layout.cc:415-421`：`I8 with a scale beside it -- not an FP8 encoding`） |

⇒ 第三条正是 MLX w8a8 件的落点：**「无记录」被正确拒载**，比「补一条错记录」安全。**修复方向必须是补「基 + 组大小 + 逐行」三件套，缺一即拒。**

---

## 2026-11-29（第 42 轮）新增：`folded_bias` = 第 6 种 AdaLN 形态；曲线表改名会让 pruned 识别失效

### 8.1 `adaln_proj.folded_bias` 是「权重与偏置分家」的第 6 种 AdaLN 存储

`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused`（`diffusion_pytorch_model-0000N-of-00004.safetensors`，4 分片，合计 **40,235,536,512 B = 37.47 GiB**）每块的 AdaLN 是**两张张量**：

| 键 | dtype | shape |
|---|---|---|
| `transformer_blocks.N.adaln_proj.linear.weight` | BF16 | `[96768, 8]` |
| `transformer_blocks.N.adaln_proj.folded_bias` | **F32** | `[96768]` |
| `norm_out.linear.weight` | BF16 | `[10752, 8]` |
| `norm_out.folded_bias` | **F32** | `[10752]` |
| `time_embedder.table` | F32 | `[1025, 8]` |

⇒ **偏置不叫 `.bias`，叫 `.folded_bias`**（因为它在导出时已被折叠进曲线基，publisher 要标出这个来源）。本机 `grep -rn folded_bias repo/vpipe/` = **0 命中**。

**本机的两条失败位（本轮实测定论）**：

1. **更早的一条（实际挡路的）**：`config.json` 的 `_class_name = MiniMaxH3PrunedTransformer3DModel`，而 `metal-minimax-h3-transformer.cc:734/759` 的白名单只认 `MiniMaxH3Transformer3DModel` 与 `MiniMaxH3DiTModel` ⇒ `fail("not a MiniMaxH3DiTModel config (_class_name=MiniMaxH3PrunedTransformer3DModel)")`。**在 config 解析第一层就停**，连张量都没读。
2. **若绕过 config（单文件嗅探路径）**：`:6108-6128` 的 `held()` 硬要求 `nm + ".bias"` 存在且 **`wi->dtype == bi->dtype`**；件里只有 `.folded_bias` ⇒ `bi == nullptr` ⇒ 返回 false ⇒ `load` 返回 `nullptr`。**仍是明确拒载，不是静默错值**（这点与 K283/K303 不同，值得记）。

⇒ **纪律**：判 AdaLN 件不能只找 `adaln_proj.linear.weight`，必须同时确认偏置的**拼写**（`.bias` / `.folded_bias` / 无偏置）。当前生态已见三种：`.bias`（Fusion/Kijai）、无偏置只靠 `adaln_t_table`（Comfy 官方 pruned）、`.folded_bias`（ibyteohdear）。

### 8.2 曲线表换名字 ⇒ `pruned()` 判定整体失效

本机 `Config::pruned()` 的实现是 `curve_grid > 0`（`metal-minimax-h3-transformer.h:143`），而 `curve_grid` 只有两个来源：

- config 的 `adaln_curve_grid` 字段；
- 单文件嗅探时 `dim("adaln_t_table", 0)`（`metal-minimax-h3-transformer.cc:691`）。

ibyteohdear 件的表叫 **`time_embedder.table [1025,8]`**，不叫 `adaln_t_table` ⇒ `dim(...) = -1` ⇒ `curve_grid = 0` ⇒ **按 released 处理** ⇒ 随后去读 `time_embedder.proj_in.weight`（released 形态才有）不存在 ⇒ `m->_time_in_w` 空 ⇒ 构模型失败。

⇒ **「曲线表改名」是 pruned 识别的单点故障**。本机应把「表存在性」从 `adaln_t_table` 一个名字扩到 `{adaln_t_table, time_embedder.table}`（后者 shape 同为 `[1025, 8]`，语义相同：`[grid, width]`）。

### 8.3 第 7 种量化形态：GGUF（ComfyUI 侧转换）

`vantagewithai/MiniMax-H3-comfyUI-GGUF`（35 文件 / 10,701 dl / 29 like / `lastModified 11-26T12:40:29Z`）提供 fl2va/ref2va 各 11 档 + 4 个 LoRA + 7 个 workflow。实测体积：

| 档 | 字节 | GiB |
|---|---|---|
| `fl2va-Q4_K_M` | **19,898,614,976** | 18.53 |
| `ref2va-Q4_K_M` | **19,898,614,976** | 18.53 |
| `fl2va-Q8_0` | **36,035,216,576** | 33.56 |

GGUF 头（`magic GGUF / ver 3 / 535 tensors / 54 KV`）三个要点：

- **`general.architecture = "wan"`** ⇒ Comfy 侧转换器打的**通用标签**，不是真实架构。判架构只能看 KV `config`（完整 JSON，含 `"image_model": "minimax_h3"`）或 `comfy.gguf.orig_shape.*` 的键前缀。
- `general.file_type = 15`（Q4_K_M）；ggml types = **F32 275 / Q4_K 250 / Q8_0 10**。
- `comfy.gguf.orig_shape.blocks.N.adaln_proj.linear.weight = [96768, 2688]` ⇒ 这是 **released 形态**的量化（pruned 应为 `[96768, 8]`）。

**本机**：`grep -rn gguf repo/vpipe/generative-models/minimax-h3/` = **0**（H3 loader 完全不读 GGUF，GGUF 通路只服务 llama/qwen/gemma 系）⇒ 明确不支持，且 `general.architecture = "wan"` 会被判成 Wan。

---

## 第 43 轮（2026-11-29）pruned int8 ConvRot 的真实失败位：AdaLN 的 weight/bias **dtype 不配对**

> 来源：`hf-mirror.com` Range 读头（2026-11-29）+ 本机源码 `repo/vpipe/generative-models/minimax-h3/`。
> 全部零下载，四件合计读头 ≈1.0 MB。

### 三个新事实

**① pruned 单文件 **不一定** 无前缀（推翻旧归纳）**
`Jx2567/minimax-h3:Ultima_120_Hybrid_pruned_Turbo_int8-convrot_.safetensors` = `x-linked-size` **20,967,647,456 B** / 932 tensors / header 115,768 B / 无 `__metadata__`；键名带 `model.diffusion_model.` 前缀，且 `adaln_t_table F32 [1025,8]` / `qkv_proj I8 [21504,5376]` / `comfy_quant {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}` 全在。

本机 `comfy_saved` 判据是 **`||`**（`metal-minimax-h3-transformer.cc:651-654`）：
```
comfy_saved = !split && ( is_comfy_saved_dit_file(path)      // 前缀存在
                       || ( has("adaln_t_table") && has("blocks.0.attn.qkv_proj.weight") ) )
```
`is_comfy_saved_dit_file()` 自身只判 `comfy_prefix_()` 非空（`-diffusers-layout.cc:179-185`）。
⇒ **「无前缀」从来不是 pruned 的必要条件**。旧结论（K321/K282/K311 的样本归纳）作废。

**② 新失败位：AdaLN weight 与 bias 的 dtype 不配对**

| 张量 | 本件（Jx2567） | 可读对照（haipv0203） |
|---|---|---|
| `blocks.{0..49}.adaln_proj.linear.weight` | **BF16** `[96768, 8]` | **F16** `[96768, 8]` |
| `blocks.{0..49}.adaln_proj.linear.bias` | **F16** `[96768]` | **F16** `[96768]` |
| `final_layer.adaln_proj.linear.weight` | BF16 `[10752, 8]` | F16 `[10752, 8]` |
| `final_layer.adaln_proj.linear.bias` | F16 `[10752]` | F16 `[10752]` |

`held()`（`:6113-6122`）的硬条件：
```
wi == nullptr || bi == nullptr || wi->dtype != bi->dtype ||
wi->shape.size() != 2 || wi->shape[0] != D || wi->shape[1] != cfg.time_dim ||
bi->shape.size() != 1 || bi->shape[0] != D     ⇒ return false
```
失败后统一报 `"the pruned DiT's AdaLN projections are not [D, 8] F32 / F16 / BF16 pairs"`（`:6144-6150`）。

⚠️ **内核本身支持 BF16 与 F16**（`p.dtype` 三分支 `:6123-6126` 分别给 0/1/2），
**卡在「要求两者相同」这一条**——这是**实现选择，不是物理约束**。
但若放宽，**必须同时把 bias 转成与 weight 同 dtype**（内核按 `p.dtype` 解释 `p.b` 的位），
否则 F16 的位被当 BF16 解 = **静默错值**。⇒ 「一行可解」的陷阱。

**③ 同键集两件唯一差异是 dtype 表（55 处，51 处正是 AdaLN）**
归一前缀后 `Jx2567` 与 `haipv0203/minimax-h3-studio:diffusion_models/minimax_h3_fl2va_pruned_int8_convrot`（20,970,284,192 B）**932 键逐一相同、shape 全同**；
dtype 差 **55 = 51×(BF16→F16) AdaLN 权重 + 4×(BF16→F32) 顶/末层**（`audio_patch_proj.weight` 等）。

### 判同件 / 判可读的两个清单

**判「是否同件」必须三层**（缺一层会误判）：
1. `x-linked-size`（唯一可信体积字段；`content-length` 在 302 下是 `1,0xx` 的重定向体）
2. 键集（**先归一前缀**：`model.diffusion_model.` / `diffusion_model.` / `transformer.`）
3. **dtype 表**（本轮新增：正是这一层决定能不能加载）

**判「本机能不能读一个 pruned int8 ConvRot」按此顺序**：
1. `comfy_quant.format` ∈ 白名单（`int8_tensorwise` / `asym_w4a8_int8` / `nvfp4` / `fp8`…）
2. `convrot_groupsize` 过 `convrot_group_ok`（2 的偶次幂、4–1024、整除 K）— 见 `fp8.h:178`
3. `weight_scale` 是 2-D 列向量（`shape[1]==1`）或 1-D — 见 `fp8-layout.cc:436-440`
4. `adaln_t_table` 存在 **或** comfy 前缀存在（二者其一）
5. **AdaLN 的 weight/bias dtype 相等**，且 shape 为 `[D,8]`/`[D]`
6. （若为 pruned）`curve_grid` 能推出 `>0`

### 待复现 / 未验证

- **`runtime_mixed` 三源声明**（`dasiwa_…` 20,967,668,928 B）：`quantization.bits` 是**自由文本** `"INT8 Row-wise ConvRot (runtime)"`、`_quantization_metadata` 是 200 层逐层表、`.comfy_quant` 是第三份。**本机只读第三份**（`fp8-layout.cc:74-92` 只拼 `layer + ".comfy_quant"`）⇒ 只写前两份的件会被当 BF16 读 I8 码。**此为读码推断，未构造负例实测 —— 待复现。**
- **`graviton` overlay**：`h3_graviton_rank = -1`（不是 LoRA）、`strength 0.15`、`avg_captured attn 0.5166 / mlp 0.3945`、`avg_gamma 0.96`、`baked`。本机 `grep graviton` = 0，但 `baked` 进权重 ⇒ 不需消费点。**改了什么未知，缺对照件 —— 待复现。**

### MLX affine 位宽验算（第 50 轮，2026-12-01）

**任何 affine 打包件（`*.weight` 为 U32 + `.scales` + `.biases`）先算一次位宽，别信文件里的 `bits` 字段**：

```
bits  = codes_cols * 32 / (scales_cols * group)
K     = scales_cols * group
校验   codes_cols * 32 == K * bits
反校验 N * K == 逻辑元素数
```

实测（`Mrbizarro/minimax-h3-small-pack`，2026-11-30）：`qkv_proj.weight U32 [21504,1008]` + `.scales BF16 [21504,84]` ⇒ `1008*32/(84*64) = 32,256/5,376 = 6.0`；`adaln_proj.linear.weight [96768,16]` + `.scales [96768,1]` ⇒ `16*32/64 = 8.0`。

**本机 H3 只认 `{4,8}`，三处同时钉死**：

| 处 | 位置 | 行为 |
|---|---|---|
| 通用线性 | `metal-minimax-h3-transformer.cc:1119-1128` | `l.bits = (bits == 8) ? 8 : 4`（非 8 **静默塌成 4**） |
| 快速 affine | 同文件 `:1697-1706` | `bits != 8 && bits != 4 → return Linear{}` |
| GUI 量化器 | `model-quantize-stage.cc:103/118/137` | `bits ∈ {4,8,16}`、`group_size ∈ {32,64}`、`mixed` 仅 `4+8+g64` |

**6-bit 件的失败链**：`config.json` 无 `quantization` 键 ⇒ `_quant_bits` 停 0 ⇒ 整体走 dense ⇒ `to_bf16_`（`:150-187`）dtype 白名单只有 `BF16/F32/F16` ⇒ `U32` 走 `else { return {}; }` ⇒ `load_block_` 判空 ⇒ `load()` 返 `nullptr` ⇒ stage 报 `MiniMax-H3 DiT load failed`（`generate-video-stage.cc:4167`）。**没有具名错误**，只有 stage 层一句。

⚠️ **声明源分裂**：本机读侧只认 **`config.json` 的 `quantization`**（`model-detect.cc:576`、`transformer.cc:5659-5684`）与 **`.comfy_quant` 逐层键**（`fp8-layout.cc:74-92`）。`quant_config.json` 读侧 grep = **0**（`model-memory.cc:149` 认的是 `hf_quant_config.json`，且只喂 NVFP4 显存估算）。⇒ **作者只写 `quant_config.json` 的件一律视为「无量化声明」**。

⚠️ **位宽栅栏按模型族**：`model-catalog.cc:445-465` 写 qwen3.8-flash 的 MLX 包「experts 4/5/6/8-bit」——那是 `metal-qwen-hc.cc` 的 LLM 加载器。仓库级 grep 会给假阳，**必须落到「哪族哪个加载器」**。

---

## 2026-12-02 第 51 轮补：Tela 仓扩成三件套，且「同一仓内前缀策略不一致」

来源 `hf-mirror.com/api/models/sfumato-ai/MiniMax-H3-INT4/commits/main` + 三次 Range 读头（2026-12-01）。

**该仓 11-29 只有 Ref2VA 一件（11,773,628,456 B），12-01 一天内扩成三件**（`calibration/manifest.json` 逐件给 bytes/sha256/tensors）：

| 件 | bytes | tensors | `__metadata__.format` |
|---|---:|---:|---|
| `dit/minimax-h3-ref2va-int4.safetensors` | 11,773,628,456 | 1332 | `tela_w4a4_v1` |
| `dit/minimax-h3-fl2va-int4.safetensors` | 11,776,375,210 | 1332 | **`h3_svdquant_w4a4_v1`** |
| `dit/minimax-h3-image-int4.safetensors` | 11,785,306,586 | 1378 | `tela_w4a4_v1` |

**★★ 同一作者、同一天、同一布局，`format` 字符串却有两种** ⇒ `format` 不是判据（没有白名单），只能当**来源指纹**读。

**★★★ 前缀策略逐件不同（本轮最贵的判据修正）**：

| 件 | 裸 `blocks.N.*` | `model.diffusion_model.*` | 结论 |
|---|---:|---:|---|
| ref2va | 1000 | 332 | **双前缀**（同第 48 轮 K362） |
| fl2va | 1300 | 0 | **全裸**，含 `audio_patch_proj.*` / `final_layer.audio_out.*` |
| image | 1350 | 0 | **全裸**，无 `audio_*` 任何键 |

⇒ **纪律：前缀分布必须逐件统计，不能按仓推断。** 同一仓三个文件两种写法，按「这仓是双前缀」→ fl2va/image 会被当成「缺 332 张非块键」而整体失配。

**新增键种类：`blocks.N.attn.comfy_attention.config`（U8[37]，载荷是 JSON）**

H3-Image 件的 50 个块各带一个 37 字节 U8 张量，实测载荷（`8 + 144184 + 1774624` 起 37 B）：

```
[{"attention": "comfy_kitchen_int8"}]
```

⇒ ①这是**把编码声明塞进张量载荷**，不是 metadata、不是 `.comfy_quant` 键；②它是 `U8`，**任何「U8 = 量化码」的读法都会把它当码解**（本机 `grep comfy_attention` = **0**）。判据：量化件里出现 `U8` 而 shape 是 `[<64]` 的一维小张量，先看是不是 JSON。

**失败位第 7 类：声明封装位置（比前六类都早）**

Tela 三件的 `__metadata__` 顶层有 `format`/`group_size`/`hadamard`/`rank`/`smooth_alpha`…，但**没有 `config` 键**。本机判链：
`comfy::is_component(p, "config")`（`comfy-checkpoint.cc:110-120`，只查 `__metadata__` 有没有该键）⇒ **false** ⇒ 落到 `config.json` 分支（`transformer.cc:718-731`）⇒ `p` 是普通文件不是目录 ⇒ `std::ifstream f(p)` 直接拿 safetensors 二进制当 JSON 解析 ⇒ `fail("cannot parse <path>")`。

⇒ **连「这是什么模型」都没读到就退出**，比 K377（bits=6：配置能解析、值不在集合）更早一层。判据表应在「契约内可读」之前加一格：**声明封装位置**（`__metadata__.config` / 旁置 `config.json` / 都没有）。

---

## 2026-12-02 第 52 轮：Tela INT4 三件「元数据同形、内容不同形」

来源：`sfumato-ai/MiniMax-H3-INT4`（`lastModified 2026-12-01T16:46:22Z`，两次提交同日：`c0da30cb` 增 image 件 + 统一 manifest，`958086f2` 改 README）。三次 Range 读 8 B 头 + 全头（146,368 / 140,610 / 144,184 B）+ 一份 19,914 B manifest，合计 ≈ 0.43 MB。

### 件体积与头

| 件 | 字节 | tensors | header_len | `__metadata__.format` |
|---|---:|---:|---:|---|
| `dit/minimax-h3-ref2va-int4` | 11,773,628,456 | 1332 | 146,368 | `tela_w4a4_v1` |
| `dit/minimax-h3-fl2va-int4` | 11,776,375,210 | 1332 | 140,610 | `h3_svdquant_w4a4_v1` |
| `dit/minimax-h3-image-int4` | 11,785,306,586 | 1378 | 144,184 | `tela_w4a4_v1` |

（体积与第 51 轮 K382 逐字节相同——**这两次 12-01 提交没换权重，只加/改 README 与 manifest**。）

### ★ 新事实：`self_contained` 在三件里「两有、一无、一假」

| 件 | `self_contained` 键 | `config` 键 | `comfy_attention.config` U8 张量 |
|---|---|---|---|
| ref2va | `"true"` | **无** | **0** |
| fl2va | **键不存在** | **无** | **0** |
| image | `"true"` | **有**（146 B JSON） | **50**（每块一个 `U8[37]`） |

⇒ ① manifest 里三件都写 `self_contained = True`，但**只有两件的 `__metadata__` 真的带这个键**；fl2va 件没有 ⇒ **manifest 的 `self_contained` 是「作者声称」，不是「件自述」**，判据只能用件内的。② image 件的 `config` 值实测是：
```json
{"transformer": {"pdd_steps": 6, "pdd_sigmas": [1.0, 0.9675236940383911, 0.8875485062599182, 0.75, 0.5327739119529724, 0.23200887441635132, 0.0]}}
```
⇒ **正好是本机 `minimax-h3-image.h:93-101` 的默认 `Manifest::sigmas` 逐位相同**。即：这份自包含声明把「本机早已硬编码为默认值」的网格又写了一遍；它**不是新能力**，是**把已有默认值外化成声明**。

### ★ 新事实：`format` 字符串第二次被证伪（同算法两名）

ref2va 与 image 同写 `tela_w4a4_v1`，fl2va 写 `h3_svdquant_w4a4_v1`；而 manifest 的 `method.name` 三件**完全一样**：
`RMS SmoothQuant + Full-Hessian Coupled HSVDQuant + Hadamard-Domain GPT`，`group_size 256 / rank 32 / hadamard walsh / smooth_alpha 0.5`。
⇒ **同工艺、同作者、同一天、两个 format 名**。第 51 轮 K382 已记一次；本轮是**第三件 + manifest 对照**，把「format = 来源指纹，非判据」钉到 **2/3 件不一致**。

### ★ 新事实：`clip_w` 的两种取值是「工艺 vs 常数」

| 件 | `clip_w` | manifest 依据 |
|---|---|---|
| ref2va | `0.9`（常数） | —— |
| fl2va | `gptq_opt`（算法） | `method.damping 0.01 / outer_iters 3` |
| image | `gptq_opt` | 同 |

⇒ `clip_w` 一栏**既能填常数也能填算法名**（`0.9` vs `gptq_opt`）⇒ 又一个**自由文本混数字**的字段，读侧不能 `stod()` 硬转。

### 判据补充（第 8 类失败位候选）

**「同一作者的 manifest 与件内 metadata 不同步」**：manifest 说 `self_contained=true`，件内 fl2va 根本没这键；manifest 说三件同工艺，件内 `format` 两种；manifest 说 `clip_w` 是工艺参数，ref2va 件填的是 0.9 常数。⇒ 夜间同步读任何「伴随 manifest」时，**必须逐件回读 `__metadata__` 校验，不能拿 manifest 当件的代理**。这与第 51 轮 K382 的「件属性 vs 仓属性」同型，但这次错在 **manifest 层**。

## NVFP4 家族第 2 件（第 53 轮 · 2026-12-02）

`DeepBeepMeep/MiniMax-H3:FastH3-Omni-NVFP4-QAD-pruned_rank8_nvfp4.safetensors`（12-01T19:44:53Z，仓 1,790,925 dl）= **13,785,188,410 B（12.8 GiB）**，`x-linked-size` 实测。

- 文件名签名 `NVFP4-QAD-pruned_rank8` ⇒ **NVFP4（QAD = 量化后自适应微调）+ rank-8 AdaLN 曲线 + pruned**，与第 34 轮 K234（`pi-H3-NVFP4-GPTQ`，`qkv/out/fc1` NVFP4 + `fc2` INT8 ConvRot 逐投影混合）**同族不同件**。
- **本机判「字节可读性」待验（P108）**：NVFP4 走 `scan(nvfp4=true)`（源码在，`41d2789` 2026-11-12 合入），但**已装 `libvpipe.0.dylib`（`0.1 (9db5dd7*0)`）`strings` 查 `nvfp4_dequant` = 0**（K235）⇒ **运行性判死**，判据是 **kernel 名存在性**而非格式白名单。
- 纪律：每轮新见 NVFP4 件一律记为**「结构可解析、运行被 kernel 阻」**，不直接写「本机支持 / 不支持 NVFP4」，必须 `strings libvpipe.0.dylib` 先核。

---

## 第 55 轮（2026-12-03 00:30）—— `convrot_w4a4` 三处判据 / 复合 format 串 / 第三种四元组命名

> 来源：sd.cpp **#2344** diff（`Accept: application/vnd.github.v3.diff`，6,420 B）+ `ariaotp/INT4-ConvRot-W4A4-ComfyUI` 件头（43,648 B）+ `AXERA-TECH/MiniMax-H3-AX8860` `block00` 头（2,056 B）+ 本机 `generative-models/shared/fp8-layout.cc`。**零下载**。

### 1. `convrot_w4a4` 的三层判据

| 层 | 判据 | 证据 |
|---|---|---|
| **声明层** | ComfyUI 白名单**只有三项**：`int8_tensorwise` / **`convrot_w4a4`** / `asym_w4a8_int8`；出现其它值即报错 | sd.cpp #2344 `safetensors_io.cpp` `+22` 行 |
| **隐含旋转** | `convrot_w4a4` 与 `asym_w4a8_int8` **即使导出里没写 `convrot`，也强制 `config.convrot = true`**，且 `group_size = convrot_groupsize` | 同 diff `+34` 行（「Packed W4 formats imply rotation」） |
| **载荷层** | `weight` 是 **I8** 但 **每字节 2 个 4-bit code**；`weight_scale` 是 **F32 按行单标量**（不是块 scale） | `ariaotp/Flux2-Klein-9B`：`img_attn.proj.weight` **I8 [4096, 2048]**，同层 BF16 对照 **[4096, 4096]**；`weight_scale` F32 **[4096]** |

**危险路径**：只看 dtype ⇒ I8 当 int8 读 ⇒ **行宽差 2×，静默错值**。
**判据**：`shape[1] * 2 == 该层真实 in_features`（`convrot_w4a4`）／`shape[1] == in_features`（真 int8）。
**与 K362 Tela 的互补关系**：Tela 是「取子树 ⇒ 静默读 25%」，`convrot_w4a4` 是「同 dtype ⇒ 静默读两倍字节」——**同族两个反向静默风险**。本机靠「先读 metadata 再读张量」同时避开。

本机现状：`format_named_()`（`fp8-layout.cc:127-135`）**五项白名单**（`float8_e4m3fn`/`float8_e4m3`/`float8_e5m2`/`int8_tensorwise`/`asym_w4a8_int8`/`nvfp4`）**无 `convrot_w4a4`** ⇒ `Format::kNone` ⇒ `:344-351` 报 `is stored as 'convrot_w4a4', which this build does not read …` ⇒ **fail-loud 正确**。登记 **P111**（加具名分支，约 10 行）。

### 2. 复合 format 串（新的 declarative 形态）

`Roland2531/MiniMax-H3-RDNA4-RX9070` 实读（**不要照 README 抄**）：

| 件 | `__metadata__.format` |
|---|---|
| `diffusion_models/minimax_h3_fl2va_turbo{4,8}_w6a8_fused.safetensors`（各 14.89 GiB，header 121,624 B / 1151 张量） | **`fused_w6a8_rdna4`** |
| `text_encoders/qwen3vl_32b_minimax_h3_w4a8_rdna4.safetensors`（14.16 GiB，header 268,256 B / 2304 张量） | **`asym_w4a8_int8_g32_awqg16_convrot256_awqfolded`** |

⇒ 作者把 **group / AWQ 分组 / ConvRot 尺寸 / 折叠动作** 全 encode 进 `format` 一个字段。**任何按白名单精确匹配的读侧都会落空**（本机两者都是 `kNone` 按名拒）。
**纪律**：`format` 一律**实读件头**；README 的「ConvRot-256」是**工艺描述**不是**声明字符串**（第 55 轮因此误记一次并在同槽自纠）。
另：该仓 `dl` 实测仅 **7**，其性能数字（`18.2 s` / `11.9×` / `35.7×`）**未经复现**，按「待复现」引用。

### 3. 第三种四元组命名（AX8860，NPU 导出）

`AXERA-TECH/MiniMax-H3-AX8860:MiniMax-H3-AX8860/dit/blocks/block00.safetensors`（header 2,056 B / 26 张量）：

| 键 | dtype | shape | 含义 |
|---|---|---|---|
| `qkv.payload` | U8 | [21504, 2688] | 21504 = 3×56×128（qkv 拼），2688 = 5376/2 ⇒ **nibble** |
| `qkv.scale` | **U8** | [21504, **336**] | 2688 / 336 = **8** ⇒ **每 8 字节 code 一块 scale** |
| `qkv.scale2` | F32 | [1] | 全局二次缩放 |
| `qkv.lora_A` / `qkv.lora_B` | BF16 | [384,5376] / [21504,384] | rank **384**（= 3×128，按 3 路拼） |

⇒ **分组是「按字节数」不是「按权重数」**：本机 NVFP4 是 `K/16`（16 权重/scale）、`asym_w4a8` 是 `qgroup=16`、这里是 **8 字节 = 32 个 4-bit 权重/scale**。三者互不相同。
⇒ 该件命名**既不是 comfy 的 `weight_scale`/`weight_scale_2`，也不是 ModelOpt 的 `weight_s_rel`**，是**第三个命名族**（`payload` / `scale` / `scale2`）。
本机无 `payload` 后缀识别（`is_aux_name()` 的 12 项后缀表里没有 `.payload`）⇒ 会把它当**主干张量**尝试装载 ⇒ 形状失配 fail-loud。登记 **P113**（仅判据，不改代码）。

### 4. 「format 名 ≠ 引擎档名」（`tela`）

`sfumato-ai/tela`（101★，C++20/CUDA 独立引擎，12-02T17:06 仍在推）：
- 件内 `__metadata__.format` = **`tela_w4a4_v1`** / `h3_svdquant_w4a4_v1`（同仓两种，K382）
- 引擎 CLI 档名 = **`--quant dit=w4a8 --quant vae-dec=int8`**

⇒ **声明名与运行档位是两套词**，不能拿 CLI 的 `w4a8` 去对账 `__metadata__.format`。登记 **P114**（只影响对账口径）。
件内三键：`q_weight` U8[out, in/2] / `w_scale` F16[out, in/256] / `smooth_scale` BF16[in]，另有 `lora_down/up` rank 32（**量化误差补偿，不是 LoRA 槽**，K363）。

---

## 2026-12-03 02:30 · 第 56 轮（K423 / K428 / K429）

### K429 · 文本编码器量化的「3 字节 4 code」怎么算出来的

`ansteinhuynh/MiniMax-H3-TextEncoder-ComfyUI-Quants`（12-01，2,623 dl）六档：3 个 safetensors + 3 个 GGUF。**三件 safetensors 全部带逐层 `comfy_quant` U8 载荷 + 一个顶层 `minimax_h3_te` JSON**：

```
__metadata__.minimax_h3_te = {"num_hidden_layers":50,
  "output":"unnormalized_hidden_after_layer_50",
  "quant":"w6a8_int8","group_size":16,"convrot_groupsize":256}
model.layers.0.mlp.down_proj.comfy_quant (84 B) =
  {"format":"w6a8_int8","group_size":16,"convrot":true,"convrot_groupsize":256}
```

**判打包位宽（不要读文件里的 `bits` 字段，自己算）：**

```
K      = s_rel_cols × group            // s_rel = weight_s_rel，E4M3，[N, K/g]
bits   = weight_cols × 8 / K           // weight 是 I8，列出的是「字节列」
```

| 件 | `weight` | `s_rel` | `s_channel` | 算 K | 算 bits |
|---|---|---|---|---|---|
| `w6a8_g16` | I8 `[5120, 19200]` | E4M3 `[5120, 1600]` | F32 `[5120]` | 1600×16 = **25,600** | 19200×8/25600 = **6.0** |
| `w6a8_g32` | I8 `[5120, 19200]` | E4M3 `[5120, 800]` | F32 `[5120]` | 800×32 = **25,600** | **6.0** |
| `w4a8_g16` | I8 `[5120, 12800]` | E4M3 `[5120, 1600]` | F32 `[5120]` | **25,600** | 12800×8/25600 = **4.0**（每字节 2 code） |

⇒ **6-bit = 3 字节装 4 个 code**；`w6a8` 与 `w4a8` 的 dtype 完全相同（都是 `I8`），**只有列宽能分开**（差别 1.5×，不是 2× ⇒ 别用「差 2× 就是 nibble」这条去套 6-bit）。

### K423 · 分片 TP 接受哪些量化面（上游 `493bea89`）

`tp_linear_`（`metal-minimax-h3-transformer.cc`）现接受三类：

1. **dense bf16**；
2. **MLX affine packs**（`w.gc > 0`，切行列都按 group 边）；
3. **一字节码原样切**（新）：`w.is_fp8() && (format == kE4M3 || kE5M2 || kI8) && w.gc == 0 && !w.i8x`
   — 按 **dense 权重的字节**切行；行 scale 随行走（`f8_per_row` 切、否则整份 memcpy）；**列必须落在 `f8_rot` 的整数倍**（ConvRot 组边），否则报「its share's columns [k0, k1) are not whole ConvRot groups of cr」。

**仍按名拒**：`W4A8`（nibble）、`NVFP4`（nibble）、Draw Things 的 `i8x`。错误串：「a split DiT reads dense or affine weights, one-byte FP8 or int8 codes, or int8 ConvRot codes on the int8 Per Token tier, only」。

⇒ **判据**：拿到一个量化件要判「能不能分片 TP」，先问**每 code 是否恰好 1 字节**（`weight_cols × 1 == K`）。nibble 类（4/6-bit）**全不行**。

### K428 · 分区 model_type 与「未知必须为空」

```
minimax-h3-fl2va / minimax-h3-fl2va-dit   -> "fl2va"
minimax-h3-ref2va / minimax-h3-ref2va-dit -> "ref2va"
minimax-h3-vae                            -> ""   (必须有断言)
任何其它                                   -> ""   (never a guess)
```

**为什么 `-dit` 必须显式列出**：一个 repo 根里两支 DiT（`FL2VA/transformer` 与 `Ref2VA/transformer`）**同名同形、config 逐字节相同**，唯一区分是目录名与 `model_index.json`。空分区会让 `resolve_dit_dir` 落到「**偏好 fl2va**」的兼容分支 ⇒ **Ref2VA 的路径拿到 FL2VA 的权重，加载成功、全价运行、条件于错任务**。


## 第 57 轮（2026-12-03 04:30）SVDQuant 四元组三族对照 + 「辅助张量不在白名单 = 静默」

### 三族对照（同一「4-bit」名下的三种真实编码）

| 族 | 件 | format 串 | 每层键 | scale dtype / 形状 | group 定义 | 平滑向量 |
|---|---|---|---|---|---|---|
| **A. `convrot_w4a4`** | `ariaotp` Flux2-Klein-9B（K409/K418） | `convrot_w4a4` | **1**（单 `weight` I8） | 行单标量 | **无组** | 无 |
| **B. tela / sfumato SVDQuant** | `sfumato-ai/MiniMax-H3-INT4` | **`h3_svdquant_w4a4_v1`** | **5**：`q_weight` U8[N,K/2] / **`w_scale` F16[N,K/256]** / `smooth_scale` BF16[K] / `lora_down` [32,K] / `lora_up` [N,32] | F16 二维组尺度 | **256 权重列** | `smooth_scale` |
| **C. ModelOpt NVFP4** | `sfumato-ai/MiniMax-H3-NVFP4` | **`nvfp4`**（`block_size=16`） | **4**：`weight` U8[N,K/2] / `weight_scale` F8_E4M3[N,K/16] / `weight_scale_2` F32[1] / `smooth_scale` BF16[K] | E4M3 块 + F32 单标量 | **16 权重列** | `smooth_scale` |
| （D. AX8860，对照） | `AXERA-TECH/MiniMax-H3-AX8860` | 私有 | 3：`payload` / `scale` / `scale2` | U8 | **8 字节** | 无 |

**判据（务必按此顺序）**：
1. 先读 `__metadata__.format` 串 —— **不要按键数判族**（1/3/4/5 键四种都出现过）。
2. 再读 `<layer>.weight`/`q_weight` 的 `shape` ⇒ `K = shape[1] * 2`。
3. 再读 `<layer>.w_scale`/`weight_scale` 的 `shape[1]` ⇒ **`group = K / shape[1]`**（**不能从 metadata 的 `group_size` 反推形状**：三家定义不同）。
4. 最后 `K = scale.shape[0] * group` 反算校验。

### `smooth_scale` 的方向（**最容易搞反的一条**）

tela `tools/quant/svdquant_calibrate.py`（638 行）原文两处：

```python
smooth = (x_stat.pow(smooth_alpha) / w_stat.pow(1.0 - smooth_alpha)).clamp(1e-3, 1e3)
w_smooth = w * smooth_bf16.float().unsqueeze(0)     # 标定：权重乘 s
...
inv_smooth = (1.0 / smooth_scale.float()).unsqueeze(0)   # [1, K] FP32
xs = x2d[m0:m1].float() * inv_smooth                     # 推理：激活乘 1/s
```

⇒ 数值恒等式 **`y = (x / s) · (W · s)`**；件里存的是 **`W·s`**。

⇒ **`smooth_scale` = `1 / pre_quant_scale`**，二者**互为倒数**。
本机 NVFP4 内核 `gpu-kernels/metal/quant/affine_dequant.metal:2444-2447` 的槽做的是 **`v0 *= pq[k]`（乘）**
⇒ **把 `smooth_scale` 直接当 `pre_quant_scale` 塞进去 = 得 `W·s²`，修正量被平方一次且方向相反**。

**纪律**：凡「平滑 / 尺度 / 补偿」类向量，必须**同时读到标定侧的 `w_smooth = w·s` 与推理侧的 `x/s` 两行**才算定案；只看到一处就写结论是高危。

### 「辅助张量不在白名单 = 静默」——本机第 8 类失败位

`generative-models/shared/fp8-layout.cc`:

- `is_aux_name`（`:302-308`）白名单只有 12 个后缀：`.weight_scale` `.scale_weight` `.input_scale` `.scale_input` `.comfy_quant` `.weight_scale_2` `.pre_quant_scale` `.scaled_fp8` `.weight_s_rel` `.weight_s_channel` `.weight_codebook` `.weight_correction`。
- `scan()`（`:478-518`）遍历时：resolve 成功的 → `weights`；白名单内的 → `aux`；**其余全部忽略，不报错**。

⇒ **件里任何一个「新的辅助向量」（`smooth_scale` / `q_weight` / `w_scale`）都落在这个盲区**：
- `q_weight`：件内**没有 `<layer>.weight`** ⇒ `load_block_` 判空 ⇒ `DiT load failed`（**fail-loud，但错误信息指错因**）。
- `weight` + `weight_scale` + `weight_scale_2`（**恰好命中白名单**）⇒ **200 层全部加载成功**。
- `smooth_scale`（**不在白名单**）⇒ **静默丢弃** ⇒ **加载成功、出片错值**。

### 「两档二进制结论相反」

| 二进制 | `strings ... \| grep -c nvfp4_dequant` | 结论 |
|---|---|---|
| 源码构建 `repo/vpipe/build/libvpipe.0.1.dylib` | **3** | 可加载、可跑（**静默错值**） |
| 安装版 `/Applications/Vpipe Manager.app/Contents/Helpers/vpipe` | **0** | 一律 `has no NVFP4 widening kernel` 拒 |

⇒ 任何「本机能不能读某件」的结论**必须带二进制限定**，并**区分「拒」与「静默错」**。

### 检索纪律补充（第 57 轮）

- **判活两时钟**：代码侧写**距末次 commit 的小时数**（`pushed_at` + `committer.date` + `sha` 三读），issue 侧写**距最近 `updated_at` 的天数**。混成一个「静默 N 日」会同时误导两边。
- **`api/models` 可列 ≠ 可下载**：`Shiftedx` 三仓 `tree` 返 173 件完整清单但 `resolve` 返 401 文本 ⇒ **读 safetensors 头前先 `xxd` 前 16 字节**确认是长度字段而不是 `Access to model`。
- **档案重推会改目录但不改体积**：`MiniMax-H3-INT4` 三件字节数与上一版逐字同，但多了 `calibration/`。⇒ `__metadata__` 与 dtype 计数**必须逐轮重读**。
---

## 第 58 轮追加（2026-12-03 06:30）· MAGI-2-preview 的 `model-quantize` 是「整 root 旁写一份」

来源：`https://github.com/tgo-app-dev/vpipe/blob/493bea89/docs/MAGI2.md#quantized`（commit `493bea89`，2026-12-02）· 文档站不可达（`vpipe.app` 000），经 GitHub contents API 实读 25,839 B

### 输出形态：不是「写一个权重文件」，是「复制整个 root，未量化件硬链接」

- `model-quantize` 的 `src_model` 取 **release 的 ROOT**（或注册名），在它旁边写出**一整个 root**；
  **它不量化的组件用硬链接接进来**（跨卷则复制）⇒ 输出可以**当 `hf_dir` 用，与 release 完全等价**。
- 以裸 `output_name` 注册，检测为 `magi2` 族。
- ⇒ 这是**第 5 种 quantize 输出形态**（前四种：单文件覆盖件 / 逐组件目录 / `_vpipe_dense` 后缀 / 目录原地截断写）。

### `target` 语义（四个值，与 t2i 的 `transformer|text_encoder|vae` 不是同一套）

| `target` | 打包什么 |
|---|---|
| `dit`（或空） | preview + refiner |
| `preview` | preview DiT 的**每一处块投影**（q\|k\|v、attention 输出、mm 层的 MLP、split/merge 投影、shared 与 modality 专家）**以及 routed experts**，各沿其最后一轴、**各自按自己的名字** |
| `refiner` | refiner 的块投影；**它的 MLP down 投影（10920 深，任何 64 的组都除不尽）保持 bf16** |
| `text_encoder` | Qwen3.5-27B 的 64 层（attention、gated-DeltaNet、MLP 投影）；**token 表与 vision tower 保持 bf16** |

- `bits` 4 或 8、`group_size` **64**、MLX affine 布局、**bf16 scales**（模型跑 bf16）。
- **`awq` / `mixed` / `run_dtype: f16` 一律拒**（H3 主线反而接受 awq）；⇒ **量化旋钮是按族放开的，不是全局**（K378「位宽集合按族」的第 3 个同类证据）。
- 跑两次打两半（8-bit 图就是：先 DiTs，再在它的输出上打 encoder）。
- turbo 解码器 / Stable Audio Open / Wan2.2 VAE 都是卷积网，**原样不动**。

### 实测（M4 Pro，release 在 Thunderbolt 5 SSD），8 bit

| 组件 | bf16 | 8-bit | 对参照 fp32（x 它自己的 bf16 距离）|
|---|---|---|---|
| preview DiT | 228 GB（一个专家层 5760 MB） | **117 GB**（3060 MB） | 1.4–1.5x video，0.8–1.1x audio（它的五层）|
| refiner | 13 GB | **8.2 GB**（down 投影留 bf16） | 4.4x（它的五层）|
| text encoder | 52 GiB | **29.7 GiB**（26.5 常驻：层 + embedding） | 0.7–0.9x at its tap |

- 每个权重 8 bit 时距 bf16 约 **0.56% rel-L2**（约 bf16 自身舍入的 5 倍），**这就是全部差异**：pack 计算的就等于它的反量化权重，逐位。
- 写 8-bit root 花 **30 分钟**。
- 448×256 / 13 帧 / 4 步：8-bit 跑 **1 m 57 s** vs bf16 **3 m 59 s**（36 个 MoE 层里 9 层常驻，bf16 时 0 层；encoder 常驻）；**同一场景，约 22 dB 差** ⇒ 「4 步时任何算术变更都会挪动构图，pack 要用眼睛判」。

### 与本机对照（`repo/vpipe` @ `d72c22f`，11-20）

- 本机 `stages/model-quantize-stage.cc:352` 的 `t2i_target_subdir_()` **只认 `transformer` / `text_encoder` / `vae`**（diffusers 目录形态），**没有「整 root + 硬链接未量化件」这条形态**。
- 本机位宽闸：`:104` `bits must be 4 or 8, or 16`；`:118-121` `group_size must be 32 or 64`。**g64 已支持，但 bf16-scales 的 MLX affine 布局与「refiner down 投影 10920 深例外」都没有**。
- 本机 **没有 `magi2` 族**（`grep -rln magi2` 全仓 = 0）⇒ 这条形态**在 H3 主线上无可复用对象**，仅作「输出形态菜单」的第 5 项记录。

## 第 58 轮追加（2026-12-03 06:30）· `checkpoint_id`：跨机「同 checkpoint」证明（量化 pack 的第一个静默混权闸）

来源：`docs/MAGI2.md`「ONE CHECKPOINT」+ `docs/PLUGINS.md`（`493bea89`）

- 场景：`tensor_parallel` 的每个 rank **在自己的 split 投影和 router 上独立路由每个 token**。⇒ 两个**同形但不同 checkpoint**（一个 pack 与它的原文、两个微调）会**选出不同的专家**，然后把两边 partial 求和 ⇒ **静默的混合权重**。
- 闸：`tensor_parallel: {checkpoint_id: true}`，且**所有 rank 都列 `tensor-parallel-checkpoint-id/1`**。
- 传输：一代的**第一次 exchange**（preview DiT 的 `seq 0`；refiner 是 preview 之后的第一次，在任何 partial 之前），每 rank 送 **32 字节 `TpDType::kF32`** 的 checkpoint 身份 —— **每个张量的 name + dtype + shape，加每个张量在开头 / 中间 / 结尾各 64 字节的摘要**（精确，无论 transport 是复制还是求和）。
- 不一致 ⇒ **每个 rank 都失败，并点名两个**。
- 不说 ⇒ 不交换身份，exchange 按旧 rank 的编号继续；**两个 checkpoint 的结合就跑而不校验**。
- ⇒ **这是「静默混权」这个失败位目前唯一已知的闸**。与 K391（覆盖件静默丢弃）、K430（基座配错）、K434（丢平滑向量）并列：都属于「结构合法、语义错」，但这一条**上游给了闸**。
- 本机：`grep -rc checkpoint_id`（`repo/vpipe`）= **0**；`grep magi2-packs|checkpoint-id/1` = **0** ⇒ 本机 TP 无任何同源校验。**H3 的 TP 也存在「两个同形件混跑」的可能**（如 bf16 原版 + 某人的 int8 convrot，两者 blocks.0 同形同键），本机目前无闸。⇒ 登记 **P128**（H3 TP 的 checkpoint 身份校验，零下载，约 40 行）。⚠️ **编号注意**：P127 已被第 57 轮占用（「族别收窄」），本条用 P128。
## 第 58 轮追加（2026-12-03 06:30）· H3 上第一份**权威 NVFP4 规范**（`AXERA-TECH/MiniMax-H3-Image-AX8860/config/format.md`）

来源：`hf-mirror.com` raw `config/format.md`（1,721 B）+ `dit/block_manifest.json`（61,592 B）+ `dit/shared_manifest.json` + `config/shapes.json`；仓建于 2026-12-02T11:57（419 文件 / 49 dl）。**这是第一次有外部文档把 NVFP4 的容器、位序、scale 语义、反量化式写死** —— 此前 K432/K433/K435 全是靠件头反推。

### 规范原文要点

| 项 | 规范 |
|---|---|
| 容器 | safetensors，8 字节小端 `u64` 头长 + JSON 头，数据按 `data_offsets` 连续；bf16 = 2 字节小端，fp32 = 4 字节小端 |
| 逻辑形状 | `[R, C]`，**`C` 必须为 16 的倍数** |
| `payload` | `uint8 [R, C/2]`；**每字节两个 E2M1，低半字节 = 较小列号，高半字节 = 下一个列号** |
| `scale` | **`uint8 [R, C/16]`**；**每字节是一个 E4M3 值**（**dtype 是 U8 不是 F8_E4M3**） |
| `scale2` | **`FP32 [1]`**，每张量的全局缩放 |
| 反量化 | **`value[r,c] = E2M1(payload[r,c/2] 的对应半字节) × E4M3(scale[r,c/16]) × scale2[0]`** |
| 文本编码器额外 | 层内带 `zeropoint`（**当前为 0**）与 `w_scale2_*`；「语义相同」 |

### 逐块形状（`block_manifest.json`，可用 `2×cols/16` 全部复算）

| 投影 | payload | scale | 复算 |
|---|---|---|---|
| `qkv` | `[21504, 2688]` | `[21504, **336**]` | 2688×2 = 5376；5376/16 = **336** ✓ |
| `out` | `[5376, 3584]` | `[5376, **448**]` | 3584×2 = 7168；7168/16 = **448** ✓ |
| `fc1` | `[28672, 2688]` | `[28672, 336]` | 5376/16 = **336** ✓（28672 = 2 × 14336） |
| `fc2` | `[5376, 7168]` | `[5376, **896**]` | 7168×2 = 14336；14336/16 = **896** ✓ |

`shared.safetensors`（bf16 未量化）：`proj_in.weight [5376, **96**]` / `.bias [5376]`、`context.weight [5376,5120]` / `.bias`、`final.norm [5376]`、`pdd.0..5.weight [96,5376]` / `.bias [96]`。
**96 = 24 latent × patch 1×2×2** ⇒ 图像 VAE 的 24 通道被**权重形状**独立印证（不只是 README 的一句话）。

### ★★★ 修正：`K419 / K435` 的「group = 8 字节」是错的，实为 **16**

`qkv.scale [21504, 336]` ÷ `qkv.payload [21504, 2688]` 得 **8** —— 但**这个 8 是 `group/2`**，因为 payload 的列数是 `K/2` 而不是 `K`。
正确算法：**`K = 2 × payload_cols`**，再 `K / scale_cols`。⇒ `5376 / 336 = 16`，与 format.md 的 `[R, C/16]` 一致。
⇒ **`K435` 的「三家 group = 256 / 8 / 无」改为「256 / 16 / 无」**；「每 8 个 U8（4-bit code）= 32 个权重一个 scale」这句**作废**。
⇒ **纪律：凡半字节件（U8 且列数为逻辑宽度一半），先 `K = 2 × cols` 再反算 group，并在报告里写出中间量。**

### 与本机对照（`repo/vpipe` @ `d72c22f`）

- **形状层面本机「认」**：`resolve_nvfp4_`（`fp8-layout.cc:228-283`）算 `N = shape[0]`、`K = shape[1]*2`、`B = K/16`、`want = N*B`（非 comfy）⇒ 上面四条逐项精确命中。半字节顺序也与本机默认 `nibble_hi=false` 一致（**第三次独立确认「低半字节在前」**）。
- **键名层面本机「全不认」**：本机只找 `.weight` / `.weight_scale` / `.weight_scale_2` / `.pre_quant_scale`；这仓是 `payload` / `scale` / `scale2`。且 `.zeropoint` / `.w_scale2_*` / `.w_norm_q` / `.input_permutation` **都不在** `is_aux_name` 的 12 个后缀里（`:295-306`）。
- **dtype 层面本机「再拒一次」**：`:245` 硬要求 `bi->dtype == "F8_E4M3"`，而件里是 **`U8`**（E4M3 的位模式）。⇒ 即使把键名改对，**仍会在 dtype 上被拒**。
- **量化声明方式（第 4 种）**：TE 层用 `__metadata__` 里的 **`fp4: "[...]"` / `fp8: "[...]"` 两个 JSON 字符串列表**；不是 sd.cpp 的 `_quantization_metadata`，不是 ComfyUI 的 `comfy_quant` U8 载荷，也不是 sfumato 的 `__metadata__.format`。本机 `grep "\"fp4\""` = **0** ⇒ 不读。
- **管线闸「会通过」**：`model_index.json` 的 `_class_name` = **`MiniMaxH3ImagePipeline`**（本机 `minimax-h3-image.h:57` 逐字相同）、`_minimax_h3.partition = "image"`、`pdd_fused_heads = "pdd_fused_heads.safetensors"`、`pdd_config.json` 六档 sigma **逐值同本机 `kScheduleFile` 校验口径**（1.0 → 0.0，严格递减，`num_inference_steps: 6`）。⇒ **闸一路过到 DiT 才炸** → 「闸过了、权重是外星件」的第一次出现。

### ★★★ 第 8 种 AdaLN 形态：**按层**预烘预算表

`dit/adaln.safetensors`（58,287,288 B）与 `dit/adaln_edit.safetensors`（**116,573,816 B**，恰 2×）：

| 键 | dtype | shape |
|---|---|---|
| `blocks` | BF16 | **`[6, 50, 6, 3, 5376]`** |
| `final_shift` / `final_scale` | BF16 | `[6, 1, 5376]` |
| `timestep` | F32 | `[6, 1]` |
| `temb_fp32` | F32 | `[6, 1, 2688]` |
| `adaln_input` | BF16 | `[6, 1, 2688]` |

`__metadata__` 自述：`blocks_shape: "[step, layer, 6 modulation params, 3 shift sections, 5376]"`、`steps: "6"`、`timestep_note: "the six fixed distillation timesteps used for the 6-step sampler"`。
体积核：6×50×6×3×5376×2 = **58,060,800 B** ≈ 实测 58,287,288（差 226,488 = 其余 5 张量）✓

**为什么是「第 8 种」而不是「第 5 种的变体」**：第 5 种（K312）是 `[7,2,6,5376]`（**t × 两套 × 6 参数**，**每模型一张**），本种第 2 维是 **50 层**。**「有没有 layer 维」是新的判别维度** —— 不看这个会把 5 维表当成 4 维表的同族。

本机：`metal-minimax-h3-transformer.cc:691-693` 的 `grid = dim("adaln_t_table", 0)` / `tdim = grid > 0 ? dim("adaln_t_table",1) : dim("time_embedder.proj_out.weight",0)` **全是 2 维表**；`:832` 的拒绝语也只提 `adaln_t_table`。⇒ 这种件**连 `adaln_t_table` 都不存在**，会落到 `cannot read the H3 dimensions off it`（`:685-687`）—— **通用维度错，不是具名拒**。

**旁证**：video 仓的 `adaln_w [96768, 8]`（K419）= `6 × 3 × 5376`，与本仓的 `6 modulation × 3 shift sections` **同源**。⇒ **「H3 的 AdaLN 本质是 18 路」从 2 源独立确认。**

### 分档表（`config/shapes.json`）—— **NPU 运行时形态，不是 H3 能力**

- **46 档序列**：`512 … 4608`（步 **256**，粒 **256**）、`5632 … 16896`（步 **1024**，粒 **1024**）、**`16640` 单独一档且粒 256**；编辑档 `2560 … 10240`（步/粒 **512**）、`11264 … 20480`（步/粒 **1024**）。
- **判据原文**：`tier_rule: "a kernel tier accepts padded − granule < used ≤ padded; the host passes sequence_bounds = [0, used, padded]"`。
- 图像：宽高 **32 的倍数**、≥ **256**、≤ **16,777,216 px**；`image_tokens = (w/32)·(h/32)`；`txt2img = text + image`；`edit = text + image + Σ reference`；`text_token_limit = 256`；编辑参考 **1–3 张、比例 1:1–3:1**、seq ≤ 20480。
- 视觉编码器：Qwen3-VL ViT **27 层 / hidden 1152 / patch 16 / 2×2 merge 到 5120**、短边 **64 patch**、容量档 `[5120, 8192, 12800]`、输出 `merger + 3 deepstack`。
- 图像 VAE：**2D ViT 24 层 / 16 头 × 64 / 宽 1024 / 24 latent 通道 / 16× 下采样 / 256 px 分块 / `tile_latent [16,16]` / `min_overlap 64` / `tile_tokens 261`**。
- 性能（AX8860，SDK 0.6.0，4 核 NPU，6 步 Euler，无 CFG）：512² **2.7 s** / 1024² **6.7 s** / 2048² **27.4 s** / 4096² **167.4 s**；大图加速（半尺寸 + 补 1 步）2048² **19.8 s**、4096² **88.6 s**；常驻 NPU 内存 **30.8 GiB**（编辑后约 34 GiB），启动 **23 s**。

本机 `grep sequence_bounds` / `tier_rule` 全仓 = **0** ⇒ 本机无「按 used 长度选内核」这一概念。**与 K437 的 `model-block-NN` 分块是两件事**（前者按输入切内核，后者按权重切文件），**不可合并成「分档家族」**。

### 待验证登记

- **P131（新，★★★ 高，零下载 ≈8 行）**：`is_aux_name` / `resolve()` 加两条具名拒 —— ① `<layer>.payload` 而无 `.weight` ⇒ 「NVFP4 stored as `payload/scale/scale2` (axdiffusion); this build reads `weight/weight_scale/weight_scale_2`」；② `<layer>.zeropoint` / `.w_scale2_*` ⇒ 「zero-pointed NVFP4 is not read」。**与 P124 / P111 合并成一次提交**。
- **P132（新，★★ 中，零下载 ≈30 行）**：`resolve_nvfp4_:245` 的 `dtype != "F8_E4M3"` 放宽到接受 `U8`（按 E4M3 位模式）。**必须在 P131 之后**，否则先去读不存在的 `payload` 路。
- **P133（新，★★ 低，零下载 ≈20 行）**：`:685-696` 处，件内有 `blocks` 且 `shape.size()==5` 且 `shape[1]==层数` 时**具名拒「per-layer AdaLN tables are not read」**，与通用维度错区分。
---

## 2026-12-04 00:30 · 第 59 轮：sfumato NVFP4 12-03 重推件（新头）+ alpha 合理性缺口

### sfumato NVFP4 已换件（K457，纠正上一轮「未重导、只改名」）

`sfumato-ai/MiniMax-H3-NVFP4`，12-03T11:53 重推：

| 文件 | 体积（B） | 旧值（12-02） |
|---|---|---|
| `dit/minimax-h3-fl2va-nvfp4.safetensors` | 12,830,127,120 | 12,531,886,680 |
| `dit/minimax-h3-image-nvfp4.safetensors` | 12,838,952,920 | — |
| `dit/minimax-h3-ref2va-nvfp4.safetensors` | 12,827,374,648 | 12,531,886,680 |

ref2va 头（195,760 B）：**1,532 张量 / 50 块（0–49）/ 全部 `model.diffusion_model.` 前缀**（旧 INT4 是裸 `blocks.`）。每量化线性 **7 键**：

```
blocks.N.attn.qkv_proj.weight          U8      [21504, 2688]
blocks.N.attn.qkv_proj.weight_scale    F8_E4M3 [21504, 336]     ← K = 2*2688 = 5376, 5376/336 = 16
blocks.N.attn.qkv_proj.weight_scale_2  F32     [1]
blocks.N.attn.qkv_proj.smooth_scale    BF16    [5376]           ← 本机不认（K434）
blocks.N.attn.qkv_proj.lora_down       BF16    [32, 5376]        ← 本机当用户 LoRA，会双重计数
blocks.N.attn.qkv_proj.lora_up         BF16    [21504, 32]
```

`__metadata__`（11 键）：`format=nvfp4` / `self_contained=true` / `block_size=16` / `scale_dtype=F8_E4M3` / `hadamard=none` / `svd_rank=32` / `calibration=hessian_nvfp4_schur_r32` / `cache_tag=h3_nvfp4_hsvd_r32_v3|hadamard=none|v4|blk=16|svd_rank=32|…` / `weight_scale_search=awq_4over6` / `act_scales=h3-act-scales.safetensors`。

★ **`adaln_t_table F32[1025,8]` 与 `adaln_proj.linear.weight BF16[96768,8]`（`.bias F16[96768]`）同时存在** ⇒ 8 宽曲线表 + 完整 AdaLN 双份；本机 8 宽闸能过。`token_refiner` 6 块保持 BF16 未量化。

⇒ **本机失败位：从 K434 的「丢一个分量」变成「丢两个」**（`smooth_scale` + `lora_up/down` 都不认）。**且 `lora_*` 会被 `runtime-lora.cc` 的自动发现当成用户 LoRA**，与「量化组成件」语义冲突（同 K363）。

### alpha 合理性缺口（K458，预防性）

`runtime-lora.cc:433-454` + `scalar_f32:48-76`：对 `F32/F16/BF16/I64` 一律接受，**没有 `v>0` / `v<=rank` / `|v/rank|<=1` 任何断言**。⇒ `alpha=0`（分支消失）、负数（反向叠加）、`≫rank`（爆炸）都**照常加载、只记 `modules=N`**。第 59 轮**未在真实件上观测到**，纯源码登记。

### 判活新口径（K459）

`commits[0].sha` 变了 **≠ H3 变了**。12-03 的 `fa556eb8`（828 行 / 17 文件）全文 `grep -i h3` = **0**（GGUF mmproj + DeepSeek 草稿头）。⇒ 每轮判活要三问：① `pushed_at` 距现在几小时；② `commits[0]` 是否触及 H3；③ issue 侧距最近 `updated_at` 几天。

## 2026-12-05 04:30 · 第 64 轮：Video VAE 的「半量化」与「按名剔除后落默认族」

### 半量化件（K485）

`Comfy-Org/MiniMax-H3:vae/minimax_h3_video_vae_int8_convrot.safetensors` = **2,811,065,184 B**（头 99,512 B）/ 850 张量：

| 前缀 | 张量数 | dtype 构成 |
|---|---|---|
| `decoder` | 728 | **I8 144** + **U8 `*.comfy_quant` 144** + F32 440 |
| `encoder` | 116 | **F32 83 + F16 33，I8 = 0** |
| `post_quant_conv` / `quant_conv` | 2 / 2 | F32 |
| `latents_mean` / `latents_std` | 1 / 1 | F32 |

`comfy_quant` 72 B 载荷实读：`{"format": "int8_tensorwise", "convrot": true, "convrot_groupsize": 256}`（与 K457 PRISM 的 DiT 侧完全同族）。
`__metadata__.minimax_h3_video_vae`（2,013 B）：`latents_mean` / `latents_std` / `vae_clip_length` / `vae_token_drop` / `source_config.z_channels = 24`。

⇒ **量化只落在解码器**（每帧热点），**编码器保留全精度**（ref 路径只用一次）。跨实现印证 tela PR#46 正文 "bundles full F16/F32 encoder weights"。
⇒ 本机读它的障碍在 decoder：`metal-minimax-h3-video-vae.cc` 内 `grep convrot|int8|I8` = **0**，即该加载器不做量化分流（而 DiT 侧 convrot-256 已验通）。

### 「按名剔除」→「默认族」（K486）

```
comfy-checkpoint.cc:122  unsupported_quant()  // 名单: int8_convrot fp8_scaled fp8_e4m3 fp8_e5m2 nvfp4 int4 gguf
comfy-checkpoint.cc:154  best_component_()    // 命中即 continue
comfy-checkpoint.cc:234  resolve_component()  // 命中即跳过；但「显式给文件路径」时接受
```
`stages/model-detect.cc:1405-1463 builtin_vae_family()` 判定链：
1. `resolve_component(vae_dir,"vae","minimax_h3_video_vae",{"video_vae"})` 非空 → `minimax-h3`
2. 否则读 `config.json._class_name`
3. 否则探 Wan 原生 `.pth`（`MetalWanVae::config_for_native_checkpoint`）
4. 否则 `resolve_component_in(单文件)` → `minimax-h3`
5. **否则 `return "krea2"`（Qwen-Image VAE）**

⇒ 「目录里一个候选都没有」与「候选全是量化件被剔除」**返回同一个默认族**。
⇒ 本机现状安全：`stages/model-catalog.cc:2513/2579` 两条记录都钉 `vae/minimax_h3_video_vae_fp16.safetensors`（5,207,808,496 B），自动挑选永远有 fp16 可选。
⇒ 纪律表述：「本机不支持 int8_convrot」是**错的**；正确是「**目录自动挑选不支持，显式给路径支持**」。

### 可近似的收益对比（供磁盘/内存规划）

| 件 | 体积 | 相对 fp16 |
|---|---|---|
| `video_vae_fp16` | 5,207,808,496 B | — |
| `video_vae_int8_convrot` | 2,811,065,184 B | **−46%** |
| `sol_vae_fp16` | 3,596,335,728 B | — |
| `sol_vae_int8_convrot` | 1,988,306,504 B | −45% |

## K494 / K498 · 2026-12-05 —— 量化失效分三层（文件层 → 执行层 → 后端层）

量化件出问题时，**按层排查，不要一上来怀疑权重**。三层各有一个真实案例：

| 层 | 失效形态 | 真实案例 | 症状 |
|---|---|---|---|
| **文件层** | 张量只量化了一半（decoder 量化、encoder 留 F16/F32，或某模块整个缺 I8） | `minimax_h3_video_vae_int8_convrot`：decoder 144 I8 + 144 `comfy_quant` convrot-256 + 440 F32；**encoder 116 张量 I8 计数 = 0**（K485） | 能装、能跑、解码正常，但**显存/速度不如标称**，编码路径可能根本没用上 int8 |
| **执行层** | 声明传了 ops，实际若干层仍走模块级 `disable_weight_init`；某个子模块（`EncoderFCN3D`）不在 `operations` 内；`__init__` 不转发 `operations` | ComfyUI **#18060**（`comfy/ldm/minimax/vae.py`，2026-11-30 open PR，3 回复） | **不报错、只降速或数值漂移**。最隐蔽的一层 |
| **后端层** | INT8 kernel 对该 shape 不存在 ⇒ 静默 fallback 到 f16 | sd.cpp **#2524**（2026-12-04T17:17 合）：「restrict INT8 dot fallback to unsupported BLAS calls」 | 「开了 i8_gemm 但实测没变快」，且日志无任何线索 |

**排查顺序（固定）**：
1. **文件层**：读 safetensors header，逐模块统计 dtype 计数。判据是「**标称量化的模块 I8 计数 > 0**」，不是「文件里有 I8」。
2. **执行层**：问「这一层的 ops 是谁传的」。若一个模块的构造函数从全局 ops 取值而不接收参数 ⇒ 它逃逸了。
3. **后端层**：查 kernel 名存在性（`strings` 已装 dylib），再查 shape 支持表；确认 fallback 是否打日志（本机 **P144** 待办）。

**本机对照**：
- `grep -ri EncoderFCN3D` = **0**；H3 VAE 是单一 `metal-*` 路径 ⇒ 本机无「模块级 ops 覆盖」这一形态，但**有同类的「按名剔除退化到默认族」**（`unsupported_quant` → `resolve_component` 空 → `builtin_vae_family` 落 `krea2`，K477/P141）。
- 本机 int8 GEMM 对不支持 shape 的 fallback 是否有日志：**未核实**（P144）。

⚠️ 三条都是「**声明与执行不一致**」，不是「权重坏了」。⇒ 换量化件无效时，先问「是哪一层没生效」。

来源：ComfyUI PR #18060 / sd.cpp #2524 / 本机 header 实读（2026-12-05）。

---

## 模型身份判据：只看同名张量的权重指纹（2026-12-06 增补）

**两条要一起用，缺一条就会误判**：

1. **header 不同 ≠ 两个模型**：同一模型换槽位/换封装（safetensors → GGUF、换 `__metadata__`）后 header 的 sha256 会变，但张量值不变。⇒ 必须做**同名张量相关**（或直接比若干张量的字节）。
2. **header 相同 ≠ 同一模型**（2026-12-05 新增实例）：pi-H3 1.0 与 1.5 的 header **逐字节同构**（同 8 张量 / 同 dtype / 同键名），但权重不同。上游因此改用**单张量 64 字节 SHA-256** 认件。

⇒ 统一判据：**身份只看权重指纹**。header 只能回答「格式/布局是否兼容」，不能回答「是不是同一个模型」。选一个**在该族里区分度最高的小张量**（pi-H3 是 `audio_proj_out.bias`，仅 64 字节）做指纹，比整文件哈希便宜且抗重封装。

## TP 切列必须落在量化 group 边界（2026-12-06 增补）

单字节码（FP8 E4M3/E5M2、ComfyUI int8 ConvRot）在张量并行下按 dense 切时，**切列位置必须是 ConvRot group 的整数倍**，否则旋转分组会被切开、widening 无法逐组还原。上游 vpipe `493bea89` 的做法是 **直接 `fail`** 并提示「split the heads and feed-forward rows so every share's columns start on a multiple of N」。

⇒ **越界必须 fail，不得补零/静默截断**。与本机 P141（空候选必须报错）同一原则：**宁可起不来，不要跑出静默错误的结果**。

来源：vpipe commit `493bea89` diff（2026-12-02）+ `bbfa4119` diff（2026-12-05）。

## int8 的第四种来源：HF 自述型（2026-12-11 第 72 轮收尾槽，K581）

除 ComfyUI 的 `int8_tensorwise`（`<layer>.comfy_quant` 记录）、`_quantization_metadata` 头记录、torchao 的 `_weight_qdata` 之外，HF 上还出现一种**只有自述元数据的 int8**：

- 例：`Janishar/MiniMax-H3-Image-int8`（基座 `MiniMaxAI/MiniMax-H3-Image`）。
- header：`__metadata__ = {format:"pt", helm_int8:"1", quantizer:"torch-bf16scale"}`。
- 每个量化线性层：`X.weight` **dtype `I8` shape `[out,in]`**，`X.weight_scale` **F32 `[out]`**（per-row absmax/127，scale 舍入到 bf16）；其余张量原样（`time_embedder.linear_1/2` 仍 F32）。
- README 明写「**These are not drop-in files for diffusers or ComfyUI: a loader has to read `X.weight_scale`**」。

**本机行为（按名拒绝，且响亮）**：
1. `fp8::declared_format_()` 只有两个入口 —— `<layer>.comfy_quant`、`__metadata__["_quantization_metadata"]`；本件两者皆无。
2. `fp8::format_of("I8")` 返回 `Format::kNone`（`fp8.h` 注释：「kNone for any other dtype (I8 among them)」）。
3. `resolve()` 里 `layer + ".weight_scale"` 命中 ⇒ `scale` 非空，而 `f == kNone` ⇒ 落入 `fp8-layout.cc` 的
   `'X.weight' is I8 with a scale ('X.weight_scale') beside it -- not an FP8 encoding this build reads`。
4. H3 装载路径 `metal-minimax-h3-transformer.cc` 对 `scan()` 失败 `return nullptr` + `sess->warn` ⇒ **加载失败而不是静默错**。

⇒ **判据**：int8 件能不能读，取决于**有没有记录**，不取决于 `dtype == I8`。带 `comfy_quant` 的 ComfyUI 件本机走 `df == Format::kI8` 分支（`per_row` 由 `n == rows && col` 判定，`convrot` 需 4 的幂且整除列数）；只有自述元数据的 HF 件一律拒绝。
⇒ 若需兼容，最小改动是给 `declared_format_()` 加「`__metadata__.quantizer` 含 int8 且每层 scale 形状 `[out]` ⇒ 视作 `int8_tensorwise`」的**回退推断**；风险是自述不可信，故**先登记、不实现**。

来源：HF `Janishar/MiniMax-H3-Image-int8` README + 分片 1 header（2026-12-10）；本机 `generative-models/shared/fp8.{h}` / `fp8-layout.{h,cc}`（2026-11-20 clone `d72c22f`）。
