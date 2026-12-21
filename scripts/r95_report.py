# -*- coding: utf-8 -*-
import io
p='/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/report/vpipe-H3-部署与测试报告.md'
s=io.open(p,encoding='utf-8').read()

sec = u"""
### 18.95 2026-12-22 01:00 —— 第 95 轮（01:00 主槽）：**P206 结案——`VPIPE_H3_ADALN_BAKE_MAX_MB` 是「表 MB vs 预算 MB」硬比较、被拒 fail-soft；烘焙不改像素只快 8.7%；`footprint` 行是准入预指示器；HF `..._V2` upscaler 与官方 v1 是同一文件（`lfs.oid` 相同）**

#### 18.95.1 检索范围

| 源 | 端点 | 结果 |
|---|---|---|
| GitHub 主仓 | `commits?per_page=5` / `releases?per_page=3` / `pulls?state=open&per_page=100` / `issues?state=open&per_page=100` / `repos` | HEAD 仍 `2d1b8b16`（12-15T11:47:36Z）、release 仍 `v0.1.130`（tag `395c86f5`）、PR 0、issue 14（集合与 `updated_at` 逐条同 R83–R94）、fork 31、star **310（+1）** |
| 卫星仓 sd.cpp | `leejet/stable-diffusion.cpp/commits?per_page=8` + 逐条 `commits/<sha>` | `f5917dd2`(12-20) → **`e368242a`（12-21T16:15Z）`#2676` MiniMax H3 推理 + CUDA kernel 融合**（25 文件）+ `6e8dc5d6`（`#2675` taehv 帧/通道轴） |
| 卫星仓 LightX2V | `ModelTC/LightX2V/commits?per_page=15` + `pulls?state=open&per_page=100` | `a013679e`(12-18) → **`29ba2b3b`（12-21T12:06Z）**，一日 5 条，含 **`#1848` perf(minimax-h3) multi-GPU + VAE decode**；open PR 全集 **100 条（页满）**，新增 `#1852`/`#1851`/`#1849`/`#1847`（ROCm AITER / XPU / Conv3d patch embed） |
| 卫星仓 valtz | `tgo-app-dev/valtz/commits?per_page=5` | 仍 `a4e51d23`（2026-12-17T06:48Z），未动 |
| ModelScope | `repo/files?Recursive=true` + `/api/v1/models/...` | 第 8 槽文件零变化：31 blobs / **75,804,462,395 B**；`LastUpdatedTime` 仍 `1795530999`（2026-11-24）；Downloads **201,266**（R94 200,554 → **+712**） |
| HF 社区 | `hf-mirror.com/api/models?search=minimax-h3&sort=createdAt&direction=-1` + `tree/main`（`lfs.oid`） | 12-19～12-21 新增十余件，多为 LoRA/转存；**`36shui6gao/…_V2` 与 SOLRICKS v1 的 `lfs.oid` 逐字节同** |
| 本机 dylib | `strings -a Contents/Frameworks/libvpipe.0.dylib`（80,414,400 B） | `indexed_modulation` **0** / `modulation_indices` **0** / `fused_adaln` **0** / `silu_mul` **0** / `packed_row_slice` **0** / `cu_seqlens` **0**；`VPIPE_H3_ADALN_BAKE_MAX_MB` **1** / `VPIPE_H3_REBAKE` **1** / `LatentUpscaleStage` **17** / `latent-upscale` **5** / `minimax-h3-latent-upscaler` **1** |
| 不可达 | YouTube / Reddit | 本轮未尝试（已知 000，按 SOP 跳过）|

#### 18.95.2 新增知识（K735–K742，8 条）

- **K735** 主仓第 **13** 个连续静默槽；`pushed_at=2026-12-16T09:20:13Z` 继续只是 star 抖动。
- **K736** **sd.cpp 首条纯 H3 提交 `#2676`，但整条落在 CUDA 面**：`src/core/cuda/*` 11 个文件（`sage_attention.cu` +114/−6、`rope.cu` +198/−7、`i8_gated_residual.cu` +103/−17、`i8_gemm.cu` +61/−9、`modulate.cu` +53、`sageattention/attn_fp8.cuh` +64/−42），模型侧只 `minimax_h3.hpp` +92/−32 + `residency_prefetch_policy.cpp` +15/−1。核心是 **`indexed_modulation`：6 张调制表移出行投影链，让 CUDA 在 quantizer/epilogue 里做行查表**。`weights.md` +12 落两条口径：① graph-cut 计划记住实测 workspace 尺寸、后续同 layout 直接分段执行；② CUDA 上传若需几乎整个 segment，且额外空间 ≤1/64 就预留满 segment。**本机 dylib `indexed_modulation` 0 命中** ⇒ 本机走的是「烘焙成表」这条另一条路。
- **K737** **LightX2V `#1848` 是纯 H3 大改，一日 5 条**：新增 `infer/fused_adaln.py`（Triton `_adaln_kernel`：行索引查表 + rsqrt RMSNorm + AdaLN + 可选 residual gate **融成一个 kernel**）、`video_vae.py` +91/−44（`fused_silu_mul` / `fused_qk_norm_rope` 两个可注入融合点）、`schedulers/minimax_h3/scheduler.py` +42/−58（σ 先在 CPU fp32 造、移位后再拆 device，并**新增「移位后必须严格下降」校验**）、`pre_infer.py`（`cu_seqlens` 按后端缓存）。**本机零对应**（`fused_adaln`/`silu_mul`/`scaled_add_rms_norm`/`packed_row_slice`/`cu_seqlens`/`ulysses` 全 0，`qk_norm_rope` 4）。
- **K738 ★★★** `VPIPE_H3_ADALN_BAKE_MAX_MB` 的准入 = **「本次需要的表 MB」 vs 「预算 MB」硬比较**：4 步 7 行需 **64 MB**，`100`/`1024`/`4096` 全 baked（行逐字同默认），`1` 被拒；**被拒 fail-soft**——`denoise: AdaLN not baked (minimax-h3 bake_adaln: 4 steps would need 64 MB of tables, over the 1 MB budget (…)); running the projections per step`，**rc0 照常出片**。
- **K739 ★★★** **烘焙不改像素**：臂 B（1 MB 不 bake）、C（同 B + `REBAKE`）vs A **8/8 帧 `max=0`**、mp4 同 **441,238 B**（sha 不同）；代价只有 **111 s vs 102–103 s = +8.7%**。**`footprint` 行是准入的预指示器**：baked 一律 `21 GB (others 34 GB, less 12 GB the AdaLN bake retires)`，被拒一律 `34 GB (others 34 GB, less 0 GB)`——**这行在 denoise 前出现，不看 bake 行也能判准入**。
- **K740 ★★** **`VPIPE_H3_REBAKE=1` 在单次 pipeline 内不可观测**：dylib 有 `AdaLN tables for these {} steps kept from the last bake`，但单跑只 bake 一次、没有「上一次」可留 ⇒ 该行不 emit。**别把「没打这行」判成 env 写错。**
- **K741 ★★** **同配置离群臂必须复跑**：F（`=1024`）一次跑出 `mean 6.8–7.5 / max 144–218 / p99 66–79`、mp4 442,431 B，而同配置 F2 复跑 `max=0`、441,238 B。**本会话噪声底 = 0**（A/A2/A3 三跑 8/8 全同）⇒ F 是真的一次性路径分叉（未定位，怀疑与 `residency probe reclaimable` 6434 vs 6558 MB 浮动同源），**不是旋钮效应**。
- **K742 ★★** **`36shui6gao/minimax_h3_latent_upscaler_3d_fp16_V2` 与 `SOLRICKS` v1 是 `lfs.oid` 完全相同的同一文件**（`043e5a48…812eb55c2`，各 690,592,672 B，header 逐字节同，数据区两处 64 KiB 抽样亦同）⇒ **`V2` 只是重命名**，R94 K734 的 ① 项口径作废；判同件读 `lfs.oid`，不读名字里的版本号。

#### 18.95.3 印证与冲突

- **★★★ 新结论（K738–K740）**：AdaLN bake 三态一次测全——MB 硬比较准入 / fail-soft 拒绝 / 不改像素只省 8.7% / `footprint` 预指示器 / `REBAKE` 单跑不可观测。**「旋钮被 env 拒了」在本机几乎总是 fail-soft**（与 K726 的 `sol_*` 同族，与 K685 的配置 stage fail-hard 相反）。
- **★★ 纠偏（K742）**：R94 把 `..._V2` 当「新 latent upscaler」记进 K734/P205，实为官方 v1 副本；**HF 的版本号命名不可信**（同账号下 int8_convrot 三件 `lfs.oid` 各不相同，是真三件）。
- **★★ 方法论（K741）**：**噪声底 0 的会话里，一次 mean 7 的离群臂会被误读成效应**；「同配置重复臂不一致 → 先复跑该臂」应写入 A/B 模板。
- **★ 上游（K736/K737）**：主仓仍静默，但**两个卫星仓都在做 H3 加速，路径与本机不同**——sd.cpp/L2V 走「行索引查表 kernel」，本机走「烘焙成表 + 退役 12 GB 权重」。**同一目标的两种实现**，本机那条代价是可配预算。
- **无冲突项**：ModelScope、valtz、issue 集合、release 状态全部与 R94 一致或仅下载量增长。

#### 18.95.4 本轮实验（P206，9 臂含 2 次重复，零下载，约 12 min）

| 臂 | `VPIPE_H3_ADALN_BAKE_MAX_MB` | wall | bake | footprint 行 | 8 帧 vs A | mp4 |
|---|---|---|---|---|---|---|
| A | 不设（默认） | 103 s | ✅ 7 行 / 64 MB | 21 GB / 退役 12 GB | — | 441,238 B |
| A2 | 不设（重复） | 102 s | ✅ | 21 GB | **max=0** | 441,238 B |
| A3 | 不设（第三跑） | 101 s | ✅ | 21 GB | **max=0** | 441,238 B |
| B | **1** | **111 s** | ❌ `over the 1 MB budget` | **34 GB / 退役 0 GB** | **max=0** | 441,238 B |
| C | 1 + `VPIPE_H3_REBAKE=1` | 111 s | ❌ | 34 GB | **max=0** | 441,238 B |
| D | 100 | 102 s | ✅ | 21 GB | **max=0** | 441,238 B |
| E | 4096 | 101 s | ✅ | 21 GB | **max=0** | 441,238 B |
| F | 1024 | 101 s | ✅ | 21 GB | **mean 6.8–7.5（离群）** | 442,431 B |
| F2 | 1024（复跑） | 101 s | ✅ | 21 GB | **max=0** | 441,238 B |

- **判决 PASS**：`grep -c inert` 九臂均 **0**；B/C ≡ A ⇒ bake 不参与数值路径；F 复跑即消 ⇒ 离群。
- **产物**：`logs/r95/*.log`、`~/AI-Models/vpipe-workspace/out/r95-*.mp4`、`report/snapshots/r95/p206-adaln-bake-verdict.json`、`scripts/r95_adaln_bake.sh`、`~/AI-Models/vpipe-workspace/pipelines/r95-*.vpipeline`。

#### 18.95.5 技能包脚本修改

- `~/.workbuddy/skills/vpipe-model-prepare/references/h3-ecosystem-map.md`：追加「第 95 轮（2026-12-22 01:00）—— AdaLN bake 的三态与准入判据（K738–K742）」6 小节（准入硬比较 / `footprint` 预指示器 / 不改像素 / REBAKE 不可观测 / `lfs.oid` 判同件 / 离群臂复跑纪律）。
- 新增脚本：`scripts/r95_adaln_bake.sh`（逐臂前台跑，`.done` 幂等，`timeout 420`）；`scripts/r95_board.py` / `r95_board2.py`（看板文本插入辅助）。

#### 18.95.6 踩坑与结论

1. **★★ 坑①（A2 臂漏建 pipeline）**：脚本里 A/A2 共用 `r95-A-base2` 一个文件名，但只建了一份，A2 找 `r95-A2-base2.vpipeline` 直接 `failed to read` ⇒ rc1 / 0 s / 无片。**每臂必须有独立 pipeline 文件。**
2. **★★ 坑②（F 臂离群差点被判成效应）**：只跑一次会得出「预算 1024 会改画面」的错结论；同配置复跑（F2）立刻打回 `max=0`。
3. **★ 坑③（`grep -c bak` 不能当状态判据）**：baked 与 not-baked 两态命中数都是 5，**必须逐行读 `baked AdaLN` vs `AdaLN not baked`**。
4. **★ 坑④（`VPIPE_H3_REBAKE` 无任何日志行）**：设了、bake 也发生了，`kept from the last bake` 一次没出现；**不能据此判 env 写错**。

**结论**：上游主仓**第 13 连续静默槽 / release 第 17 静默日 / ModelScope 第 8 槽零变化**，但**两个卫星仓同日都做了纯 H3 加速**（sd.cpp `#2676` 全 CUDA、LightX2V `#1848` 全 Triton），**本机 Metal 侧零对应**——本机走的是「把 AdaLN 烘焙成表、退役 12 GB 权重」这条另一条路。**本轮产出 = P206 结案**：预算是**表 MB vs 需求的硬比较**（4 步 64 MB）、被拒 **fail-soft 照常出片**、**烘焙不改像素只快 8.7%**、`footprint` 行是**准入预指示器**、`REBAKE` 单跑不可观测；附带纠正 HF `..._V2` upscaler 是同一文件（`lfs.oid` 判据）与「同配置离群臂必须复跑」。下一步：**P207（零下载，多生成进程内验 REBAKE）** → P198（TaoMate adapter 2.5 GB）→ P204（int8_convrot 21 GB）→ P168 继续守 release。
"""

s = s.rstrip('\n') + '\n' + sec
io.open(p,'w',encoding='utf-8').write(s)
print('ok, lines now', s.count('\n'))