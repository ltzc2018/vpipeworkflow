# vpipe 模型注册表与 `model_variant` 匹配规则

> 2026-11-13 ~ 11-14 实测 · 源码：`vpipe-lab/repo/vpipe/stages/model-catalog.cc`、`model-detect.cc`、`model-register-stage.cc`

## 1. 注册表在哪

```
~/AI-Models/vpipe-workspace/
├── data.mdb  lock.mdb    ← LMDB 注册表（路径 = 工作目录）
└── models/                ← 权重目录
```

**注册表按工作目录解析**。换个工作目录 = 一套全新的模型，必须全部重新 prepare。

**只有 `model-quantize` 和 `model-register` 会写注册表**；
`model-select` 只读不写（它只是"选一个"）。

---

## 2. 三种 stage 的分工

| stage | 做什么 | 写注册表？ |
|---|---|---|
| `model-fetch` | 从 HF/ModelScope 下载 + 校验 + 注册 | ✅ |
| `model-quantize` | 量化 + 注册产物 | ✅ |
| `model-register` | 把**已经在磁盘上**的目录注册进表（不下载） | ✅ |
| `model-select` | 在流水线里选一个模型 | ❌ |

### `model-register` 的配置

```json
{
  "id": "register",
  "type": "model-register",
  "iports": [],
  "config": {
    "model_dir": "/abs/path/to/models/videorebirth/hyperflow",
    "key": "videorebirth/hyperflow-ref2va",
    "model_type": "minimax-h3-lora",
    "overwrite_existing": false
  }
}
```

| 键 | 说明 |
|---|---|
| `model_dir` | 磁盘目录（**必填**，绝对路径最稳） |
| `key` | 注册键；留空则取路径最后两段拼成 `<owner>/<repo>` |
| `model_type` | 覆盖**自动检测**的运行时提示（`minimax-h3-lora` / `boogu-image` / …） |
| `overwrite_existing` | 默认关：**不允许同一个键被另一个目录接管**；重新注册**同一个**目录是幂等的，不用开 |

**实测（注册 HyperFlow 的 Ref2VA 别名）**：

```
[INFO] ModelRegisterStage('register'): registered 'videorebirth/hyperflow-ref2va'
  -> '/Users/minichen/AI-Models/vpipe-workspace/models/videorebirth/hyperflow'
  [minimax-h3-lora, by config-key] - -> -
```

---

## 3. `model_variant` 的匹配规则（踩过两次）

`model-fetch` 的 variant 匹配是**逐字段精确/子串比对**，字段只有四个：

```
version  /  variant  /  name  /  model_type
```

### 错误写法（用的是 catalog 的**显示名**，匹配 0 个）

```json
"model_variant": "Edit-2511 20B [bf16 (Qwen)]"
```
```
[ERROR] model_variant 'Edit-2511 20B [bf16 (Qwen)]' matches 0 of the 1 models
        published from Qwen/Qwen-Image-Edit-2511
```

### 正确写法（用 `model_type`）

```json
"model_variant": "qwen-image-edit"
```

### 为什么显示名不能直接用

源码 `stages/model-catalog.cc:3546` `catalog_pick_variant` 的匹配是逐字段进行的，
**没有任何一个字段等于那个显示串** —— 显示串是这四项的拼接。
`model_type` 是其中唯一稳定、唯一可用的字段。

> **这本身是一条可提交给上游的 issue**（已写进 `report/issues/issue-6.md`）：
> 错误提示应该列出**可直接使用的取值**（四个字段各自的值），而不是拼接后的显示名。

### `variant` 留空的前提

`variant` 留空时，要求该仓库**只有一个**候选，否则报 `matches 0 of the N models published from ...`。

---

## 4. 同一份权重注册成多个键（HyperFlow 的做法）

HyperFlow 官方**一个文件覆盖两个 partition**（`transformer` 与 `transformer_ref`），
catalog 里因此登记了两次：

```cpp
{.hf_path = "videorebirth/hyperflow", .parent_model_type = "minimax-h3-fl2va",
 .name = "videorebirth/hyperflow"},
{.hf_path = "videorebirth/hyperflow", .parent_model_type = "minimax-h3-ref2va",
 .name = "videorebirth/hyperflow-ref2va"},
```

权重头里的元数据自证：

```
tasks = ["t2va", "fl2va", "ref2va"]
compatible_subfolders = ["transformer", "transformer_ref"]
hyperflow_sigmas = [1.0, 0.931506, 0.839236, 0.703462, 0.5, 0.296538, 0.160764, 0.068494, 0.0]
hyperflow_gate = 0.25
hyperflow_video_shift = 12.0   hyperflow_audio_shift = 3.0
```

**运行时不需要真的注册第二个键**：`lora` 字段接受
「注册键 / 含单个 .safetensors 的目录 / 文件直路径」三种写法，
直路径也能走 flow-map 逻辑（实测 `lora_scale: 1.0` 与 `0.0` 都正常）。
但注册别名后**选择器里能直接选**，体验更好。

---

## 5. 已知缺陷

| # | 内容 | 表现 |
|---|---|---|
| **#15** | 官方 `prepare-minimax-h3-8bit.vpipeline` 的 `quant-dit` 写 `src_model: "Comfy-Org/MiniMax-H3"`，而 `fetch` 注册名是 `Comfy-Org/MiniMax-H3-FL2VA` | **源永远找不到，流水线静默 drain**（当前 main 已修） |
| **#49** | 非 Comfy-Org 来源的权重无法写 config | 量化只完成一半 |
| 上游单测 | 102 条钉住条目里 **3 条识别不出**：`videorebirth/hyperflow`、`videorebirth/hyperflow-ref2va`、`PrunaAI/P-H3-Image-no-dit` | 目录里有条目，**detector 签名表没覆盖** |
| 上游单测 | `relaunch_sweep.every_registered_source_is_covered` | 新增 stage 没加进测试清单（测试维护滞后） |

**对策**：给 `model-register` 显式写 `model_type`（见 §2）即可绕开 detector 的签名表缺口。

---

## 6. 自查命令

```bash
cd ~/AI-Models/vpipe-workspace
VPIPE="/Applications/Vpipe Manager.app/Contents/Helpers/vpipe"

$VPIPE --list-models | head -50          # 列出注册表
$VPIPE --list-pipelines | head -50        # 列出可用流水线
```

运行日志里每一次 `model registry: '<key>' -> '<path>'` 都说明这次查表命中了。
**如果日志里出现 `matches 0 of the N models published from ...`，就是 `model_variant` 写错了**
（见 §3）。

## 2026-11-29（第 42 轮）新增登记 · 均未下载

| 仓 | 体积 / 关键量 | 本机判据 | 状态 |
|---|---|---|---|
| `ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` | 4 分片合计 **40,235,536,512 B = 37.47 GiB**，1423 siblings（其中 **1412 是 diffusers 源码 + pycache**，真权重 4 个） | ❌ 双层失败：`_class_name=MiniMaxH3PrunedTransformer3DModel` 不在白名单；`.folded_bias` 不认（详见 quantization §8.1） | 登记 |
| `ibyteohdear/MiniMax-H3-Pruned-DMD-FL2VA-Turbo-Fused` | 与上一行**四片字节完全相同**（md5 抽段一致） | 同上 | 登记（同件别名） |
| `pocis/MiniMax-H3-Video-PixelHead` | bf16 **47,958,296 B** / fp32 **95,858,352 B**，92 张量，rollouts 1800，PSNR 31.97 | ❌ 无像素解码通路（无 `feat_proj` / `s*_blocks` 消费点） | 登记（低显存预览路线） |
| `vantagewithai/MiniMax-H3-comfyUI-GGUF` | Q4_K_M **19,898,614,976 B** / Q8_0 **36,035,216,576 B**，535 张量，KV `general.architecture="wan"` | ❌ H3 loader 零 GGUF 支持；且会被判成 Wan | 登记 |
| `Alissonerdx/TE-PK-Minimax-H3` | 70 文件；`R F16 [19200,5120]` ≈ 196.6 MB；`pk_lora` 459,006,628 B / `pk_ridge_4layer` 196,705,868 B | ❌ 无「换 TE + 投影」钩子（只换条件信号，DiT 不动） | 登记（社区单源，待复现） |

**体积换算纪律（第 42 轮复现）**：`api/models` 的 `siblings[].size` 在镜像上**仍全 `None`**（连续 4 日）；`x-linked-size` / `Content-Length` 本轮 **11/11 全准**；多分片仓用 `index.json` 的 `metadata.total_size` 最快；**GGUF 没有 index，只能逐片 HEAD 再相加**。

## 第 43 轮补（2026-11-29 06:30）—— 判据「连接符」纪律

> 来源：本机源码 `repo/vpipe/generative-models/minimax-h3/`（2026-11-29 复核）。

**为什么记这条**：前几轮从样本反推，把 `comfy_saved` 写成「**有前缀 且 有 `adaln_t_table`**」，实际源码是「**有前缀 或 有 `adaln_t_table`**」。一个连接符错了，整轮结论方向就反了。

### 三处必须记住连接符的判据

| 位置 | 源码 | 连接符 | 含义 |
|---|---|---|---|
| `metal-minimax-h3-transformer.cc:651-654` | `comfy_saved = !split && (is_comfy_saved_dit_file(path) \|\| (has("adaln_t_table") && has("blocks.0.attn.qkv_proj.weight")))` | **`\|\|`** | 前缀 **或** 曲线表 ⇒ 二者其一即可 |
| `metal-minimax-h3-transformer.cc:6113-6122` | `held()` 的 `wi==nullptr \|\| bi==nullptr \|\| wi->dtype != bi->dtype \|\| shape 不符` | **`\|\|`** | 任一不满足即拒（但日志只有一句，看不出是哪条） |
| `-diffusers-layout.cc` `is_diffusers_layout()` | 三个张量 **同时**存在 | **`&&`** | 少一个就不翻译 |

### 纪律

1. **任何「签名 / 特征」写成判据前，先在源码里找到它，看清是 `||` 还是 `&&`。**
2. **不要从样本反推连接符**：样本只覆盖「出现过的那一种组合」，`||` 的另一种分支永远在样本外。
3. **日志粒度也是判据**：`||` 链的日志若只有一句，就不能拿它区分原因，必须自己读张量（本轮 `BF16 vs F16` 就是这样才定位到的）。

### 已知 `_class_name` 拼写（累计 4 种，本机收 2 种）

| 拼写 | 出处 | 本机 |
|---|---|---|
| `MiniMaxH3Transformer3DModel` | candle / 官方 transformer | ✅ |
| `MiniMaxH3DiTModel` | 官方 H3-Image | ✅ |
| `MiniMaxH3PrunedTransformer3DModel` | `ibyteohdear` pruned 件（第 42 轮 K320） | ❌ |
| （diffusers 单文件无 `_class_name`，改读 `image_model == "minimax_h3"`） | Comfy-Org 单件 | ✅ |

---

## 2026-12-04 更新（第 61 轮 · 来源：valtz `d3d7b76d` model-catalog.json，12-03T03:30Z）

**H3 从「两分区各 144 GB」改为四段共享下载**（上游 UI catalog 侧；引擎侧 pieces 三条记录见第 56 轮 K425）：

| 记录 id | 体积 | hf_path / subdir | 共享声明 |
|---|---|---|---|
| `minimax-h3-text-encoder` | **66.7 GB** | `MiniMaxAI/MiniMax-H3` / `text_encoder` | `inside: [FL2VA@text_encoder, Ref2VA@text_encoder]` |
| `minimax-h3-fl2va` | **66.3 GB** | 同上 FL2VA 分区 | 共享 TE + VAE |
| `minimax-h3-ref2va` | **66.3 GB** | 同上 Ref2VA 分区 | 共享 TE + VAE |
| `minimax-h3-vae` | **11.0 GB** | `subdir FL2VA`, `only:[video_vae,audio_vae]` | `inside: [FL2VA, Ref2VA]` |

**三种「模型记录 ↔ 权重」形态**：① 整分区下载（旧，各带 TE+VAE = 144 GB×2）；② pieces 三条记录共享件只下一份（引擎侧）；③ **`generate_at: asked`**（默认 `release`，stage `valtz`）：**只写分区配置、零权重跑 prompt/Favor/Custom，DiT 下载推迟到生成时**。24 GB 本机 66 GB DiT 无法常驻 ⇒ 配置先行可直接用于「无下载知识同步」。⚠️ 本机若照抄，`model-remove` 的 `fs::remove_all` 会连带删共享件（K426），必须先改按记录 pin 的 files 删。

---

## 2026-12-19 更新（第 89 轮 · 来源：源码 `model-fetch-stage.cc` / `model-registry.cc` + LMDB `data.mdb` + 实跑 prepare/generate）

**registry 名 vs 磁盘布局（P197 结案，K699–K701）——「落地器」的准确语义**：

- **`prepare-pika-h3-flex` 不建 `Pika-H3-Flex-fl2va/` 目录、也不建软链**。它做两件事：① **下载落地**到 `base/hf_path`（=`./models/Pika-Labs/Pika-H3-Flex/`，`fl2va`/`ref2va` 两子目录各一 `adapter.safetensors`）；② **按 variant 名登记一条 models-DB 记录**（键 `Pika-Labs/Pika-H3-Flex-fl2va` / `-ref2va`），记录的 `local_path` 指向**仓库根**，由 `local_subdir`（fl2va/ref2va）选子目录。源码判据：`model-fetch-stage.cc:644 local_dir = base / hf_path`；`local_subdir_()` 在 `:46`。
- **registry 名可以直接写进 `lora`，能解析**（不要再用「registry 名不可用」的旧口诀）。`resolve_adapter_file(session, ref)` 顺序：① sandbox `confine_path`（web-ui 文件浏览器写 `/loras/x.safetensors`）→ ② `fs::is_regular_file(ref)` 直取 host 路径 → ③ `resolve_model(ref)`（**registry key 或目录**皆可）→ ④ **记录自己 pin 的 `.safetensors` 优先**（两记录可共享一个 `local_path`，靠 `files` 区分 variant，避免串料）→ ⑤ 裸目录仅 1 个 `.safetensors` 才算、多个点名拒绝。
- **真正的坑是「相对 `local_path` 依赖 cwd」**：记录里 `local_path: ./models/Pika-Labs/Pika-H3-Flex` 是**相对路径** ⇒ 必须 `cd ~/AI-Models/vpipe-workspace` 再跑（与 `hf_dir` 等相对路径同源）。**绝对路径只是 cwd-无关的保险，不是必需**。
- 实测（第 89 轮）：`lora: "Pika-Labs/Pika-H3-Flex-fl2va"` → `runtime LoRA '.../Pika-H3-Flex/fl2va/adapter.safetensors' -- 208 modules at scale 1`、`states a sampling contract (pika-flex-fl2va-v1)`、`grep -c inert`=0。
- **ModelScope 快照口径**：存 `d['Data']['Files']` 摊平成 `{Path:Size}`，**不要存整个响应外壳**（R87/R88 存成 `{RequestId/Code/Message/Success/Data}` ⇒ 跨轮 diff 会假报「全 REMOVED」）。
