# vpipe 后续计划任务清单

> 基于 GitHub `tgo-app-dev/vpipe`（**当前基线 `main` @ `41a694a2`，2026-11-26 23:20，122 文件 +28663/−418 行**；已装 App `0.1 (9db5dd7*0)` 与本地源码树（`d72c22f` / 11-20）均落后；上游 12 日静默于 11-26 打破，详见第 37 轮；上一基线 `a6a1f53`（11-23，85 文件 +17617 行））；早期基线 `4dc36b7`（11-16）/ `33cda00` 见历史轮次。官方 `docs/MINIMAX-H3-zh-cn.md`（+ 英文版 `docs/MINIMAX-H3.md` 249 KB）、官方 release、issue（**至少 59 条**），以及 YouTube/社区实测资料整理
> 生成时间：2026-11-14 · **最近更新：2026-12-12 04:30（R=77 · 04:30 槽 · 引擎 dylib 替换 launcher 采样 + open issue 实数修正 · 见下方看板首行与 daily 知识 K621–K629）**
> ★ **第 65 轮 04:30 核心（pi-H3 网格 = 两参数公式 + AppleDouble 守卫）**：★★★ pi-H3 的 σ 网格不是查表而是 **`linspace(m, (m)·f/(N−1+f), N)` + shift 12/3**（1.0 `m` 0.96@4/0.93@2、`f` 0.6；**1.5 `m` 1.0、`f` 0.5**），本地 Python **8 组全部逐位复现** ⇒ **P145 拆成「零下载公式对账」+「重编译」两阶段**；★★★ 「判活看 `files[]`」首次产出实体：`bbfa4119` 里 `fast-vae.cc` / `latent-upscaler.cc` 各 **+3/−1** 加 `!is_appledouble()`（**commit message 零痕迹**），而**本机 28 处按扩展名扫描 0 处防护** ⇒ **P147**（外置 exFAT SSD 的 `._x.safetensors` 同扩展名、可能排前）；★★ 自我拦截一条 **K518（dials 不是本轮新增**，`41a694a2` 的旧文档 269,408 B 已含该节）；★ sd.cpp **#2468 pi-H3 适配器已于 11-29 合入**（`weights_override` 按名覆盖 + 形状校验 + 复用 LoRA 管线）、**#2530** 修 layer-split staging 只在失败路径释放。新增 **K514–K524、P147、P148**
> ★ **第 64 轮 02:30 核心（pi-H3 1.5 + 判活方法论纠正）**：上游 `bbfa4119`（12-05）落地 **pi-H3 1.5** 四个适配器，**header 与 1.0 完全一致**、靠 `audio_proj_out.bias` 64 字节 SHA-256 区分（K503/K504）；★ **推翻上轮 K502「42.7 h 零 H3 提交」**——该提交说明只写 Qwen4/Kandinsky，但 `metal-minimax-h3-transformer.cc` +155/−30 ⇒ **判活必须看 `files[]` 不看 commit message**（K512，坑①）；★★ ComfyUI #18190 taeh3 时间分块沿用 TAEHV 的 `(4,16,16)` 却换成 5→17 压缩 ⇒ NaN + 18/90 帧偏移（K505）。新增 K503–K513、P145、P146
> ★ **第 63 轮 06:30 核心（脉动改判）**：RelayVSR 的 15 帧脉动 = `window − 1`（默认 16），两处文档独立陈述 ⇒ P24/P33/P29 的「疑似缺陷」改判为「分块参数」；并新增「量化失效三层」判据（文件层 K485 / 执行层 K494 / 后端层 K498）。新增 K493–K502、P143、P144
> ★ **第 63 轮 04:30 核心（P46 失败位定序）**：ClipProj v3 六件套实读 ⇒ 本机 `minimax-h3-text-encoder.cc:667` 的 `f32()` 三条件 `||` 里 **`dtype != "F32"` 最先命中**（ClipProj 全系 **F16**）⇒ 6 个张量全空 ⇒ `load` 返回 nullptr；**键名根本还没轮到判**，而 `:670` 的 warn 偏偏写「missing」。⇒ 转换器 = **6 行重命名 + 1 次 F16→F32**（工作量「中高」→「低」），`-mlp` 变体才是真贵（多 2 GEMM + GELU、`mlp_hidden` 恒 32768、体积 19.2×）。另：tela v0.4.5 把 Video VAE 的 Voronoi 硬切换成 `blend_tiles_2d` 羽化，本机无 Voronoi 但 ramp 是线性的（一阶不连续）。新增 K477–K482 / P140。详见报告 **18.63** 节。
> ★ **第 62 轮核心（调度故障定案 + 补跑）**：连续 5 次「守卫跳过」根因 = **双调度抢锁**——launchd P39（:30:05）恒早 24 秒拿锁，WorkBuddy automation（:30:29）恒拿 exit=11 空转 50 秒；4 个 automation 已设 PAUSED、launchd 为唯一调度器。本轮 launchd CLI 更**静默僵死 30 分钟**（挂 ESTABLISHED 连接、无 trace、无输出），看门狗只认 `trace_end` 永远等不到 → runner 已加「8min 无进展即 kill 重试」检测。今晚任务由交互会话补跑闭环。新增 K473–K476。详见报告 **18.62** 节。
> ★ **第 59 轮核心（验证型轮次）**：K270 六天前「lightx2v 8step v1.2 的 363 个 `.alpha` = 16/128、mul 恒 1」是从 `metadata.alpha=128` + rank 分布**推断**的（当轮并未切片读值），本轮把 4 个原始 2 字节读回：`80 41`(LE)=**0x4180=16.0**、`00 43`=**0x4300=128.0** ⇒ **推断成立、证据升级**；且 K270 自留的 ⚠️「`metadata.alpha=128` 与逐模块冲突时本机怎么取」由 `runtime-lora.cc:445-452` **结案：逐模块 `.alpha` 赢、metadata 只兜底**（若反过来，51 个 AdaLN 模块会被放大 8 倍）＋ ★★★ **v1.2 vs v1.0 逐字节账**：差 **159,613,494 B** 全部在新增张量（102 个 lora 159,559,680 + 363 个 alpha 726）+ header +53,088；**624 个共有张量尺寸分毫不动但内容全换**（`blocks.10.attn.to_q.lora_A` 1,376,256 B：逐位同率 **0.104%**、符号相关 **−0.0023**、差 RMS **1.43×**）⇒「同构」须分**名字/形状/数值**三层 ＋ ★★ **sfumato NVFP4 12-03T11:53 重推、件确实换了**（12.83 GB、1,532 张量、50 块、全 `model.diffusion_model.` 前缀、每线性 7 键含 `smooth_scale`+`lora_down/up`、`cache_tag ...v3|v4`、`adaln_t_table[1025,8]` 与 `adaln_proj.linear.weight[96768,8]` 并存）⇒ K432「未重导只改名」只对 12-02 版成立 ＋ ★ 上游 **21.6 h 零 H3 提交**（`fa556eb8` 828 行全文 `grep -i h3` = **0**，是 GGUF mmproj / DeepSeek 草稿头）⇒ **新口径：`commits[0].sha` 变了 ≠ H3 变了** ＋ ★ 中文社区由 301/302 变 **412/403**（风控非不可达）＋ ★★★ **本轮自己踩坑**：第一版把 `80 41` 解成 `0x8041` = **−1.0**，写出整节「AdaLN 反向叠加」，**四个样本互相印证、格式完全自洽** —— 靠「<f 拼 16.0 而不是 −1.0」的字节序复核才抓住
> 上一轮（第 58 轮 · 2026-12-03 06:30 · H3 首份权威 NVFP4 规范（AX8860 `format.md`，group **16 不是 8**，K419/K435 作废）+ 第 8 种 AdaLN 形态「按层」`[6,50,6,3,5376]` + NPU 46 档分档表 + `payload/scale/scale2` 第 5 命名族且 `scale` 为 U8；登记 P131/P132/P133） · 见下方看板首行与「每日知识增量（2026-12-03 06:30 · 第 58 轮）」小节；第 57 轮摘要保留在第 5 行）**
> ★ **第 57 轮核心（第 8 类失败位「静默丢一个向量」）**：`sfumato-ai/MiniMax-H3-INT4`（3 × 11.78 GB，`h3_svdquant_w4a4_v1`）与新仓 **`sfumato-ai/MiniMax-H3-NVFP4`**（3 × 12.53 GB，`nvfp4`）**同晚 12-02T19:42 重推**；两仓都把平滑向量命名为 **`smooth_scale`（BF16 [K]）**。★ **NVFP4 件在本机「结构合法」**：`weight U8[N,K/2]` + `weight_scale F8_E4M3[N,K/16]` + `weight_scale_2 F32[1]` 恰好落进 `resolve_nvfp4_` 的非 comfy 分支（`want = N*K/16` 逐层精确相等，`hadamard=none`、不 swizzle）⇒ **200 层全部进 `Weight{kNVFP4}`**；但 **`smooth_scale` 不在 `is_aux_name` 白名单** ⇒ **不报错、不参与** ⇒ **加载成功、出片错值**。★ **且两档二进制结论相反**：源码 `build/libvpipe.0.1.dylib` 含 `nvfp4_dequant`（3 处）⇒ **静默错值**；安装版 App 二进制 **0 处** ⇒ 一律 `has no NVFP4 widening kernel` 拒。★ **`smooth_scale` 方向已由 tela 源码钉死**（`w_smooth = w·s` / 推理 `x/s`）⇒ 它与 `pre_quant_scale` **互为倒数**，而本机内核的槽是**乘** ⇒ **直译会平方**（K434）。★ INT4 件反而安全：主键叫 `q_weight`、**件内无 `.weight`** ⇒ `load_block_` 判空 ⇒ `DiT load failed`（fail-loud，但错误信息指错因，第 4 例）。★ 上游**本槽零新提交**（`pushed_at` 与 `sha` 与上轮逐字同，**距末次 commit 11.7 h**，非静默）／ issue 侧 **第 25 日**零动作 ／ release 落后 **32 天** ⇒ **代码侧与 issue 侧时钟必须分开记**（K436）。K432–K438（7 条），**无实验**。详见报告 **18.57**。
> 上一轮（第 56 轮 · 2026-12-03 02:30 · ★★★ 「上游静默」被推翻：`493bea89` committer 12-02T16:42 已落库而第 55 轮记成「第 23 日静默」⇒ 实为 6 天 + H3 分片 TP 首纳一字节码 + TP 求和改 CPU 等待 + 分区拆 pieces 三条记录 + quantize 截断写 + TE 6-bit 打包；登记 P119–P123）
> 上一轮（第 53 轮 · 2026-12-02 04:30 · ★★★ sd.cpp **#2476** 的**性能实测数据首记**并纠正第 52 轮 K395 的窗口遗漏（K387 第 51 轮已记其文件结构，但 K395 复述「14:32 之后」窗口时漏列 #2476，与 K387 自相矛盾）+ canonical sd.cpp 仓是 **`leejet/stable-diffusion.cpp`**（`comfyorg/` 已 404）+ ComfyUI Partner Node 出现 **H3 专属节点**（#18102 Fabric H3，纠正第 52 轮「H3 无关」判断）+ `DeepBeepMeep/MiniMax-H3` 单仓收全 H3 家族并新增 **NVFP4 第 2 件**（12.8 GiB）+ `linkqpsfa` 出现「全 401」第三档 gated；登记 P107/P108/P109）
> 上一轮（第 51 轮 · 2026-12-02 00:30 · Tela 仓一夜三件且前缀策略逐件不同 + 失败位第 7 类「声明封装位置」 + `comfy_attention.config` 37 B JSON 装进 U8 张量 + sd.cpp `frame_index` 让 Ref2VA×guides 共存而本机布局签名无入口 + LightX2V 把 H3-Image 升一等公民；登记 P101/P102/P103）
> 上一轮（第 50 轮 · 2026-12-01 06:30 · H3 首个 6-bit MLX affine 打包件撞上本机 `{4,8}` 位宽栅栏 + 位宽集合三处源码钉死且按族 + 换编码器单文件装 R+TE-LoRA+token0 + 可变时钟 Stage-2 K=3/RYS + 上游第 18 日静默；登记 P98/P99/P100）
> 上一轮（第 48 轮 · 2026-12-01 02:30 · 上游第 16 日静默 + 第 9 个量化家族 Tela W4A4「单文件双前缀」把 200 条量化主干藏在 `model.diffusion_model.` 子树外（loader 会静默只读 25% 张量）+ RelayVSR 原生 2× 本机早已一等公民且精度反超发布版 + 社区多阶生成式超分与本机 refine 通路不可换算 + 可变时钟 hold map 缺口 + sd.cpp denoise mask 尾接续；登记 P90/P91/P92/P93）
> 上一轮（第 47 轮 · 2026-12-01 01:34 · 上游第 15 日静默 + VDN-H3/FreeVideo 运行时自适应执行规划家族 + 本机 vpipe 早是 VDN-H3 一等公民 + M5 24GB 官方实测 + agent/MCP 视频自带工作流；登记 P88/P89）
> 机器：Mac mini M5 Pro / 24 GB / 15 核 / macOS 27.2

---

## 状态看板（2026-12-12 06:30 更新）

| 轮次 | 状态 | 摘要 |
|---|---|---|
| **第 78 轮 · 2026-12-12 06:30 夜间知识同步**（**上游 HEAD 第 3 槽连续恒为 `e4c67b68`**（`pushed_at 2026-12-11T11:56:34Z`）/ star 294（+0）/ open issue **14**（集合与 K622 完全一致）/ open PR **0** / release 仍 `v0.1.130`；ModelScope **31/26/75,804,462,395 B ZERO-DIFF**）★★★ **补读 12-09 一直被漏掉的 H3 大提交 LightX2V `#1795`**（39 文件 +506/−833，此前两轮只看到 12-10 的 #1811/#1808）：① `shard_packed_sequence` **重写为「连续切分 + 仅传输尾部 pad」**，状态字段换成 **`valid_seq_len/local_valid_len`**；② fused QKV kernel 拆 `_qk_norm_rope_kernel`（V 移出核），新增 **`use_fused_qkv_norm_rope` + `rope_compute_dtype: bf16`**；③ **video VAE 解码改为按时间窗 generator 流式 yield**（`_decode_windows`），旧 `_get_all_tiles/_decode/_decode_parallel` 全删（K630/K631）；④ MP4 写出改 **ffmpeg 子进程 + libx264 preset fast/crf 25**，奇数宽高自动降 444p（K632）；★★★ **PR #1718 实测：SP 的 pad token 进 attention 会让输出非位精确（video L2 1.90e-2 / audio 1.99e-2，pad=1）**，与 `#1795`「只 pad 传输尾部」的注释构成**待验证对撞**（K633）；★★ 快照修正：HF like **7149→7158（+9）**，K628 的「+2」已过期（K634）；★ **本机 dylib 复测：`seq_parallel` / `shard_packed_sequence` / `valid_seq_len` / `decode_spatial_tiles` / `stream_vae` 全 0 命中**，`SaveVideoStage` 默认 `h264_videotoolbox`（编码器由许可约束决定而非性能）｜**本轮 0 实验**） |
| **第 77 轮 · 2026-12-12 04:30 夜间知识同步**（★★★ **最重要：前三轮「本机零命中」量错了二进制**——真实引擎是 **`libvpipe.0.dylib` 59,152,016 B**，不是 `Helpers/vpipe` 107,088 B launcher；同一批字符串在 launcher 命中 0、dylib 命中 10，dylib 上 `VPIPE_H3_*` 旋钮 **≥20 个** / `sage_attn` 错误串 **20 条** / `gguf` **43** 命中，而**编辑族 6 键 + 控制族 4 键 + `minimax_h3_causal` 仍全 0**（结论不变、证据升级）（K621）；★★ **修正 K619**：open issue 实数 **14 不是 12**，漏掉 **#17（M3 Pro 长跑）/#15（`src_model` 裸仓库）** 两条 8 月陈案（K622）；★★★ **`minimax_h3_causal` 升为通用 AR 视频 runner**：PR #1811 标题是 SenseNova-Realita 的 GGUF，却把 **12 个配置全放进 `configs/minimax_h3_causal/5090/gguf/`**，且 **`video_flow_shift = 5.0` 是 flow shift 第三个实例值**（K623）；★★ PR #1808 把 causal 的 `cpu_offload` 从 `unsupported` 里拿掉、改为强制 `offload_granularity="block"` + 新增 `MiniMaxH3CleanBlockOffloadInfer` 双继承（K624）；★★ H3 video VAE 注意力是 **4 选 1 fail-loud 白名单**（`torch_sdpa`/`sage_attn2`/`flash_attn3`/`minimax_h3_xpu_cute`，PR #1776 加第 5 个 `aiter_attn`），并且 **decoder 几何钉死 1.8k–2.7k tokens / 32 heads × 64**（K625）；★★ LightX2V **issue #1791** 自认 **4D `[B,F,1,C]` 广播静默错值**（wan 里 batch 0 后半段用 batch 1 的 scale）——H3 的 AdaLN 正是同形（K626）；★ PR #1810 收口 `device_utils.py` + `async_vae`（本机 `async_vae` 命中 0）（K627）；★ 快照 **首次跑通 `(Name,Size)` 全量 diff = ZERO-DIFF**，并抓出 **like +2**（修正 K618 的「三项零变化」）（K628）；★ ComfyUI 4 条 / sd.cpp 2 条逐条 `files[]` 核实 **H3 零动作**（K629）。**本轮 0 实验 / 0 权重下载**，新增 **K621–K629（9 条）**、登记 **P166**）** | ✅ 完成 | 检索 04:31–04:45（约 14 min），**0 权重全量下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈120 KB 文本 + 2 份文件表）。**核心判决**：① **「本机有没有某能力」的答案质量取决于量在哪个二进制上**，launcher 不算引擎；② **open issue 总数只能取 `open_issues_count` + 全量枚举**，`per_page` 截断会静默少算；③ **GitHub 301 的 body 是合法 JSON**，`json.load` 会成功而 `files` 为空 ⇒ 必须 `-L` 且先看状态码。**未跑实验**。详见报告 **18.77** |
| **第 76 轮 · 2026-12-12 02:30 夜间知识同步**（★ **vpipe 零增量**：`pushed_at 2026-12-11T11:56Z` / HEAD 恒 **`e4c67b68`** / star 294 / open issue 12 / open PR 0 / release v0.1.130 落后 main 1 个提交（K619）；★★★ **LightX2V 12-11 连提两条把 H3 流式做成独立 model_cls `minimax_h3_causal`**：`clean/` 包用**选择性 clean-history KV**——`num_frame_per_chunk=5` / `sink_chunk_num=1` / `latest_chunk_num=2` / `audio_latest_chunk_num=9` 四常量被 `__post_init__` 硬 `raise`（K611）；★★★ **RoPE 是段内有界时钟**：`chunk_position_ids` 在 `current_local_index > kv_cache_max_t_rope(9)` 后改用 `shift = max_slot_time − current_time` 把整个最近窗口平移，「**relative A/V timing unchanged while the current chunk remains at max slot**」（K612）；★★★ **KV 三键生命周期** `global`/`reference`/`chunk`，`media_prefix_keys` 保留 **1 bridge + 2 视频 + 9 音频** 块，`block_offload` 每层只 retire 一个（K613）；★★★ **renoise 联合 AV 去噪** + **video/audio 双 flow shift（12/3）** + CUDA 构造 `linspace`（CPU 会舍入不同）+ keyframe 走 `KEYFRAME_NOISE_AUG` 加噪（K614，**修正 K169 的「shift 只有 12」只对视频轴成立**）；★★★ **PR #1778（open 未合并）把编辑做成 `minimax_h3_edit` + 5 种 `edit_mode`**：remake（8 步）/ head swap / person removal（24 fps 绿幕 + 22 帧重叠窗）/ motion transfer 与 character swap（Pika 6 步 LCM）（K615）；★★ 编辑 LoRA 依赖链可核名含 `b25-49-int8` 尾部半量化（K616）；★★ ComfyUI 5 条 / sd.cpp 4 条逐条 `files[]` 核实 **H3 零动作**（K617）；★ 快照：ModelScope 31/26/75,804,462,395 B 三数全等，**首次落仓 `report/snapshots/ms-20261212-0230.json`**；HF 5,509,574 dl / 7,147 like / `lastModified` 连续 19 天（K618）；★ **本机双零命中**：编辑族与控制族 `strings` 各命中 0（K620）。**本轮 0 实验 / 0 权重下载**，新增 **K611–K620（10 条）**、登记 **P165**）** | ✅ 完成 | 检索 02:31–02:45（约 14 min），**0 权重全量下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈110 KB 文本 + 1 份 ModelScope 文件表）。**核心判决**：① **「H3 的 shift 只有 12」只对视频轴成立**，音频轴另有 3；② **PR 出现在 `issues?state=open` ≠ 已合并**，必须单读 `pulls/<n>.merged`；③ **`raw.githubusercontent.com` 对 LightX2V 返回 0 字节**，应改 `contents?ref=` + base64。**未跑实验**。详见报告 **18.76** |
| **第 75 轮 · 2026-12-12 00:30 夜间知识同步**（★★★ **上游 `pushed_at` 前进到 12-11T11:56Z，HEAD `4dcea1d6`→`e4c67b68`（12-11T09:06，94 文件 +27117/−110）**——这是自第 72 轮以来第一次实质增量：★★★ **H3 有了官方 ControlNet**，`alibaba-pai/MiniMax-H3-Fun-Controlnet-Union-2.0`（13.5 GB）是 **FL2VA DiT 旁边的第二 checkpoint、不是 LoRA**：十个 control block 跑独立控制流，每块输出经**零初始化 projection**加到主块 0/5/10…/45，主栈一字未改；旧 5 块件也读（K599）；★★★ 四个键 `controlnet`（载入时读）/`controlnet_scale`（=发布 `control_context_scale`，**1 最强 0 关断 热生效**）/`controlnet_places`/`controlnet_audio`（默认关），`vae-encode` 新增 `mask` 端口 + **`masked_pixels` 双洞色协议**（Union 2.0 `post_norm` 中位色 / 首版 `pre_norm` 黑，**文件无标识、配错只 warn**）（K600）⇒ **新增第 7 类静默失效位「inpaint 洞色协议错配」**；★★ 代价（M4 Pro 实测）：每步 17.9→22.8 s、TFLOP/步 119.0→144.5（**+21% 算术**）、整图 6m37s→8m52s（**+27% 时间**），差额 = 流式块每步约 1 s 读盘税（K601）；★★★ **同一件兼做 control clip 与 inpaint 且可叠用**（`control_latent` + `inpaint_condition`），整片重生成不贴回：掩码外 22.7 dB / 内 12.1 dB（K602）；★★ **拒绝策略二分**：8 类载入即拒 vs 带 keyframes/references/guide/refine 的请求**丢条件软降级 + 每次 warn**（K603）；★★★ **三个视觉阶段同时落地**：`pose-estimate`（Sapiens 308/133/17 + RTMW 133，纯 GPU 无 Python，`skeleton-to-video` **逐字节等于 OpenCV**）、`depth-estimate`（Depth Pro 2，**米制免标定**、帧间注意力不闪、**比发布 bf16 近 4–9×**）、`edge-detect`（**Canny 逐字节 = `cv2.Canny`、零模型、18 B/像素**）——**许可证三档：Sapiens CC BY-NC / Depth Pro 2 apple-amlr 非商用、只有 RTMW + Canny 商用干净**（K604）；★★★ **方法升级：判「能力落地」= `docs/pipelines/` 有图 + `prepare-*` 图成对**——回测发现 `4dcea1d6` 的真正落地物是**7 张 `dwd-ultraframe-*.vpipeline`**，第 72/73 两轮只记了文档 +271 行，**漏记两轮**（K605）；★★ **ComfyUI `#18368` 补的 P-H3 connector `hidden_states[:, -1] = x` 本机上游早已正确**（`minimax-h3-text-encoder.cc:876-971` 的 normed tap）⇒ **本机先对、社区后补**（K606）；★ **本机 app 仍 `0.1 (9db5dd7*0)`（11-14），`strings` 里 `control_latent`/`controlnet_scale` 零命中** ⇒ 上述全「读得到跑不了」，**P162 升级目标由 `4dcea1d6` 改为 `e4c67b68`，范围扩大**（K607）；★ 快照：ModelScope 31/26/**75,804,462,395 B** 三数全等（**因 `/tmp` 快照被清，无法做 `(Name,Size)` diff，方法退化**）、HF `lastModified 2026-11-24`（连续 18 天）/ 5,509,574 dl（+4,120）/ 7,143 like（+31）；vpipe star 294 / **open issue 10 / open PR 0**，最新 `updated_at` 仍是 #59 的 11-16，`#55 boiling` 滞留 52 天（K608/K610）；★ sd.cpp 12-10 后 4 条全 CI/无关，ComfyUI 12-11 十条里唯一碰 H3 的是 `#18368`（K609）。**本轮 0 实验 / 0 权重下载**，新增 **K599–K610（12 条）**、登记 **P164（Canny 复现）**）** | ✅ 完成 | 检索 00:30–00:52（约 22 min），**0 权重全量下载 / 0 生成 / 权重目录 0 写入**（只读 ≈3.1 MB 文本：`docs/MINIMAX-H3.md` 303 KB + `minimax-h3-text-encoder.cc` + 2 份 commit JSON 文件表）。**核心判决**：① **「文档章节 ≠ 能力落地」**，落地物证是 `docs/pipelines/<能力>-*.vpipeline` + `prepare-*` 图成对出现；② **一个 checkpoint 可承载多个语义**（Union 2.0 同件既 control 又 inpaint），不能按「件→功能」一对一建模；③ **洞色协议在文件里零证据**，是执行层静默失效的新样本；④ **本机能力只认 `--version` + `strings` 双证**，Info.plist 的 `0.1` 无意义。**未跑实验**。详见报告 **18.75** |
| **第 74 轮 · 2026-12-11 06:30 夜间知识同步**（**「静止槽」：四源同零增量**——vpipe HEAD 连续第 3 轮恒为 **`4dcea1d6`**（`pushed_at 12-10T10:49:45Z`，star 293 / open issue **14** / release 仍 **v0.1.130** 且 tag 指 **`395c86f5`**，12-10 提交仍不在 release 内；H3 相关 issue 近 24 h 仅 `#60` 在 12-10T17:27Z 关闭）（K594）；★★★ **修正「HEAD sha = 最近一条 PR」的假设**：sd.cpp `9e2415c1` **就是 #2577 本身**，其下 `207065c8`/`50caf6d4` 两条 **CI 提交各 1 文件、H3 命中 0**，再下 `1f843098` 才是 Ideogram ⇒ sd.cpp H3 侧自 12-10 18:46 起零动作（K595）；★★ LightX2V `ec8e9e54`（#1806，**102 文件**全在 `lightx2v_rl/`，H3 命中 **0**）与 ComfyUI `eafa1ba1` `#18354`（**1 文件** `k_diffusion/sampling.py`，七个采样器每步 `del denoised, d`，**纯显存不改数值**）+ `#18355`/`#18360` 全 H3 无关（K596/K597）；★ ModelScope `(Name,Size)` 与 04:30 槽快照**全量 diff = 空**、HF 280 文件 / 5,545,429 dl / 7,112 like（K598）。**本机 0 写入 / 0 实验；P162（升级 ≥ `4dcea1d6`）仍为唯一阻断项，建议下一静止槽优先跑 P44 绑定**） |
| **第 73 轮 · 2026-12-11 04:30 夜间知识同步**（★★★ **K552「本机 DWD 路线零命中」的「上游没人做」被正面推翻**：`4dcea1d6` 已把 DWD UltraFrame 做成**两级接线**——`two_stage_mode`（fast 2+1 / cinema 3+1 / draft 1+1，深度由 mode 定、`steps` 不读）+ **两张同型 `generate-video` 靠 `init_latent` 有无接线区分草稿/精修** + 音轨 `init_audio_latent`（iport 14），`DenoiseRequest` 新增 `refine_audio`（音轨按 `refine_sigmas` **步进**非 hold）与 `schedule_step0`/`schedule_steps`（两段按**一条调度**编号，否则 `sol_dense_steps:1` 落错步）；`ultraframe_grid` 用 `torch.linspace` float32 复算 ATen，适配器靠件头 **`pih3_perfected` + DX `policy_config`** 识别；附 4 张图 + **1,805 行** `dwd-ultraframe.cc` 测试（K587）；★★★ **件头 524 张量零 `alpha`**：276 个 `lora_{A,B}` / 102 个 AdaLN 覆盖 / 12 组 I8+scale+`comfy_quant`(72 B, 实读 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`) / 105 个 `dwd_pixel_refiner`（8 块 2048 宽 + `register_tokens [1,4,2048]`）——**全 F16、唯一 I8 是 46–49 块投影** ⇒ K576「`lora_scale` 必 1.0」由「件的约定」改写为「**缺键默认值**」（K588）；★★ `reference_image_upscale` 让**短边可为「上限」**（= ComfyUI `min(1,2048/short_edge)` 的 max 规则），过去是隐含常量（K589）；★★ fast-VAE 的 **bias 合进 MMA epilogue**（一次舍入 vs 先舍入再加），源码量化 **DWD head 的 bf16-vs-fp32 距离 1.39×**（K590）；★★ sd.cpp #2558 Sol-Attn 是**同名不同核**（CUDA 侧自有 `sol_attention.cu`，`conditioning prefix` 用 token-level INT8，**同 seed 也可能与 FlashAttention 不同**）（K591）；★ 快照 vpipe `4dcea1d6` 无新提交 / star 293 / open issue **14** / PR **0** / v0.1.130→`395c86f5`；ModelScope 31 项 **diff=0**（K592）；★ **文档 repo-id 是简写**（`Comfy-Org/MiniMax-H3-Ref2VA-pruned-int8-convrot` 实为 `Comfy-Org/MiniMax-H3` 内文件名；LMS upscaler 仓 **401**）（K593）。**本机 clone `d72c22f` 与二进制 `9db5dd7*` 双向早于该提交 ⇒ 六项关键符号全 0 ⇒ 立 P162 阻断型「升级 ≥ `4dcea1d6`」；本轮 0 实验**） |
| **第 72 轮 · 2026-12-11 02:30 夜间知识同步（收尾槽）（★★★ **issue `#60` 由提问者本人 12-10T17:27Z 关闭并确认「resolved in latest release 27」** ⇒ 00:30 槽的「版本落差」判定被实测确认，`open_issues_count` 回到 **14**（K580）；★★★ **HF 首个「无 `comfy_quant` 记录的 int8 H3 件」**：`Janishar/MiniMax-H3-Image-int8`（12 分片 / 33 GB）header 实读 `__metadata__={helm_int8:"1", quantizer:"torch-bf16scale"}` + 每层 `X.weight` **I8 [out,in]** / `X.weight_scale` **F32 [out]**（per-row absmax/127），**I8 权重 32 / BF16 19 / F32 2**，`time_embedder.linear_1/2` 仍 F32；本机 `scan()` 只认 `<layer>.comfy_quant` 与 `_quantization_metadata` ⇒ `format_of("I8")` = **kNone** ⇒ 命中「I8 with a scale beside it」**按名拒绝**（K581）——**门槛是「记录在哪」不是「dtype 是 I8」**；★★ 同族空壳仓 `Janishar/MiniMax-H3-int8` `siblings` 只有 `.gitattributes` ⇒ **仓在 ≠ 件在**（K582）；★★ **ReFrame 视频修补 LoRA**（`VoidEclipseAI/…-VideoInpainting-LoRA`，**596,446,800 B / 600 张量**）键名 **kohya 扁平拼写** `lora_unet_blocks_N_attn_{qkv,out}_proj` + `mlp_fc{1,2}`，**50 块 × 4 模块 = 200 全 rank-32、alpha 实读 8/8 = 32.0 ⇒ mul≡1.0**，本机 `kohya_name()` 逐字认这个拼写 ⇒ **可绑定**，但本机 `grep inpaint` = 0 ⇒ 「能绑不能用」（K583，登记 P161）；★★ LightX2V #1797 加 `text_encoder_resident_blocks`（**等距索引**、须开 block_offload、删「至少两层」约束、close 时 unload），本机只有「前缀连续 pinned + 按字节预约」⇒ **同一诉求不同切法，不登记缺口**（K584）；★ sd.cpp #2577 的 12 个 H3 `.dgl` 模板**全是 `modified`**（只加 `@input/@output` 标注与编号输出，采样结构零改动）⇒ **commit message 的「add」不等于「新增件」**（K585）；★ 快照 **ModelScope 31 项 / 26 权重 / 75,804,462,395 B，`(Name,Size)` 全量 diff = 0，本轮可判零变化**；HF 5,545,429 dl / 7,097 like / 280 文件；vpipe `4dcea1d6` 未再前进 / star 292 / open 14 / release v0.1.130；sd.cpp `9e2415c1`（K586））** | ✅ 完成 | attempt 1 于 02:45:23 被 watchdog 判 240s 无 trace 杀掉，本会话 attempt 2（02:47:55 起）；检索 02:48–03:00（12 min），**0 权重下载 / 0 生成**（2 个件头 79 KB + 8×4 B alpha + 源码/JSON）。**核心判决**：① **量化件的门槛在「记录层」**——`metadata.quantizer` 写得再全也不进本机 `scan()`，只有 `comfy_quant` / `_quantization_metadata` 算数；② **`open_issues_count` 会降**（issue 被提问者自己关闭），「issue 只增不减」的假设作废；③ **commit message 的动词不可信**，`files[].status` 才是新增/修改的判据；④ **仓库存在 ≠ 文件存在**。**未跑实验**。新增 **K580–K586（7 条）/ P161**，`#60` 关闭。详见报告 **18.72b** |
| **第 72 轮 · 2026-12-11 00:30 夜间知识同步（★★★ **上游「静默」作废：3 天内两条大提交 + release v0.1.130 已发**——`pushed_at` 由 12-05T11:37 前进到 **12-10T10:49Z**，HEAD `bbfa4119`→`395c86f5`（12-07）→**`4dcea1d6`（12-10）**，release 由 v0.1.110 跳到 **v0.1.130**（12-10T09:35Z）⇒ 上一轮「第 9 日静默 / 落后 38 天」当日失效（K570）；★★★ **`keyframes_with_references` 打破本仓自己的「参考与锚帧互斥」铁律**——新键默认 off，`[text\|reference blocks\|anchors\|guide video\|guide audio\|target audio\|target video]`，旧文档两处「no slot / mutually exclusive」全改成「by default」⇒ **「布局里没有 X」只等于「不能原地支持 X」**（K571）；★★★ 该布局**两个分区都没训过**，上游给三级实测：**末帧 28.0 dB 成立 / guide 接缝 25–26 dB（比「尾部当参考视频」好 2 dB、画幅 1.000、省 15% 时间）/ 只有首帧时 12 dB（无参考 30 dB）= 保主体不保场景**（K572）；★★ **`minimax-h3-parts/1`** 三键 `text_encoder_dir`/`video_vae_dir`/`audio_vae_dir`：设了绝不回退 root、找不到**加载期硬失败**、`text_encoder_dir` 优先于 `encoder_dir`（K573）；★★ **`audio_sigmas` 让音频第一次有独立网格**：点数须与视频相同、必须恰好落到 0、起点不得低于 1，优先级 `scheduler-select` > model config > 模型默认，feature `sigmas-as-run/1`；本机只有输出侧 `StepReport`、**无输入入口**（K574）；★★★ **DWD UltraFrame**（2.55 GiB / 524 张量）refine 用 pixel head 直出、**VAE 解码器全程不加载**，二段 draft→LMS→refine，`two_stage_mode` fast(2+1)/cinema(3+1)/draft(1+1)，**shift 12/6**（音频不是 3）（K575）；★★ 同件「混拼写/因子存 int8 或 NVFP4」**按名拒绝**、`lora_scale` 必须 1.0（K576）；★★★ **`#60` 有确定答案：版本落差**——`ane_int8` 在 v0.1.110 的 `generate-video-stage.cc` **计数 0**、`ane_stageable_()` 硬拒 `kI8`/`kW4A8`（日志原文逐字命中），`4dcea1d6` 已放行 ⇒ 升级到 ≥v0.1.130 才有 `ane_int8`（M4 Pro 1.65×@rel-L2 0.0048）（K577）；★ sd.cpp #2558 Sol-Attn+INT8 / #2559 LoRA 改名 `merge`/`forward`（K578）；★ ModelScope 31 项 / 75,804,462,395 B（**比上轮 +27,681 B，无旧快照故拒判零变化**）；HF 5,545,429 dl / 7,091 like / 280 文件（`lastModified 11-24` 不变）（K579））** | ✅ 完成 | attempt 1 于 00:45:31 **被 watchdog 判 240s 无 trace 杀掉**，本会话为 attempt 2（00:48 起）；检索 00:48–01:05（17 min），**0 权重下载 / 0 生成 / 0 帧解码**（只读 ≈2.9 MB 文本）。**核心判决**：① **release 的 `published_at` ≠ 它包含哪些提交**（`v0.1.130` tag 指 `395c86f5`，不含 12-10 的 `4dcea1d6`）⇒ 引能力必注 commit；② **「布局没槽位」是「不能原地支持」，不是「不能支持」**——参考块后插锚帧行即可；③ **同一个「音频 shift」不存在全局正确值**（Fusion 3 / UltraFrame 6，跟 adapter release 走）；④ **`issue #60` 是版本落差不是 bug**，且**日志原文可逐字定位到源码行**。**未跑实验**。新增 **K570–K579（10 条）/ P158 / P159**，P44 仍未跑。详见报告 **18.72** |
| **第 71 轮 · 2026-12-08 06:30 夜间知识同步（★★★ **P157 结案：本机对 comfyui 件「不需要任何名字重映射」**——`runtime-lora.cc:95` 的 `kPrefixes = {"", "diffusion_model.", "transformer."}` 是**逐前缀剥离后按模型自身模块名查找**，`diffusion_model.blocks.0.attn.qkv_proj` 剥前缀即逐字命中 plain 分支；`remap_ai_toolkit_module` 只服务 diffusers 分解件、不覆盖也不需要覆盖 `qkv_proj/out_proj/fc1/fc2`（K563）；★★★ **P44 选件修正（K561 → K564）**：本机源码 `metal-minimax-h3-transformer.cc:4735-4756` 明写 comfyui 件是「**published** fusion，只为一个 qkv column grouping 构建，在另一家 publisher 权重上**静默错**」，diffusers 原件在**本机自建 fusion** 下「两个 publisher 的权重都能跑」且 1.38 GB < 1.96 GB、banded 后零从不构建 ⇒ **选件改为 `_lite_r32`（665 MB）**；★★ **`qkv_proj` alpha 96.0 与 rank 96 同步 ×3**，metadata `output_alpha_counts {"32.0":207,"96.0":52}` 与实读逐项相等 ⇒ `mul` 仍 1.0（K565）；★★ **FP32 保真白名单首次获社区独立印证**（LightX2V #1783：`proj_in`/`audio_proj_in`/`time_embedder.linear_1,2`/`proj_out`/`audio_proj_out` 六件 **Default-ForceFp32**），本机同六件走 host f32 但**无 `ForceFp32` 宏**（K566）；★ #1783 另带 `cpu_offload_block_contiguous`（多卡 Ulysses 须关）与 8 卡 `seq_p_size`（K567）；★ HF 出现 sd.cpp 三件捆绑，DiT **10.63 GiB** / TE **14.05 GiB** 必须 CPU 侧（K568）；★ **ComfyUI 仓已迁移：`search/issues?q=repo:` 直接 422、`/repos/.../issues` 301，须用 `repositories/589831718`**（K569）；★ 上游 **第 9 日静默**（`bbfa4119`、release=38 天、issue 14、star 289）；ModelScope **第 19 日零变化**（diff=0）；HF 5,552,572 dl / 280 文件不变；sd.cpp 仍 `682da3a5`）** | ✅ 完成 | 检索 06:30–06:45（15 min），**0 权重全量下载**（1 个件头 91,696 B + 8 个 alpha 标量 32 B）。**核心判决**：① 判「要不要写重映射」要看**本机绑定分支**，不看社区元数据自述；② 同一族两件走两条绑定路径（diffusers 本机 fuse vs plain B 原样），**分叉点是第一个 attention 模块名**；③ fused qkv 的 alpha 必须**连 rank 一起读**，单读会反 ×3；④ 仓改名后 search API 的 repo 限定失效，422 ≠ 没有 issue。**未跑实验**。新增 **K563–K569**，P157 关闭，P44 选件定案为 diffusers 原版 `_lite_r32`。详见报告 **18.71** |
| **第 70 轮 · 2026-12-08 04:30 夜间知识同步（★★★ **P156 结案：full 8 步件 363 个逐模块 `.alpha` 是 BF16 随机噪声**（≈[−0.020,+0.018]，不是 320）⇒ K558 的「10× 冲突」怀疑**方向错误**，真实差是 `alpha/rank ≈ 3e-5~4e-4` vs metadata `320/320=1` = **10⁴ 量级**，**raw full 件喂本机 = 空转**（K560）；★★★ **`*_comfyui` 镜像是「两套 alpha 约定的规范化器」**——metadata 自述 `alpha_policy: per-module alpha tensors take precedence over CLI default`，259 个 F32 `.alpha` 与 rank **逐一相等**（320×156/960×52/32×51；lite 32×207/96×52）⇒ 任何口径都得 mul=1.0，**P44 选件定案为 comfyui 镜像件**（K561）；★★ **同一 `diffusion_model.*` 前缀在 4 个仓指向 3 个不同 Transformer**，Larryvrh 仓 `pushed_at=2026-08-14` 全程无 12 月动作 ⇒ 二手 watch 帖的「v1.2.3 新条目」是缓存分支状态（K562）；★ LightX2V #1791 4D `[B,F,1,C]` scale/shift 广播越界——与本机无关，但属 AdaLN 调制同族常驻坑；★ 上游 **第 8 日静默**（`bbfa4119`、release=37 天、issue 14）；ModelScope **第 18 日零变化**（diff=0）；HF 5,552,572 dl / 280 文件不变；sd.cpp 仍 `682da3a5`）** | ✅ 完成 | 检索 04:30–05:00（30 min），**0 权重全量下载**（8 件 Range 头 + 312 段 alpha Range）。**核心判决**：① 判「两源冲突」必须**两源都实读**；② 两套 alpha 约定用「镜像件规范化」比在 raw 件上赌 metadata 安全；③ 判仓是否有动作看 `pushed_at`，不看 commit author date。**未跑实验**。新增 **K560–K562**，P156 结案，登记 **P157**。详见报告 **18.70** |
| **第 69 轮 · 2026-12-08 02:30 夜间知识同步（★★★ **Turbo Fusion 件头实读：`video_shift`/`audio_shift`/步数/sigma 根本不在件里**——1089 键里 0 命中，只在 README ⇒ **P44 前置② 定案为「手改」**，K546 的「读件头自动跟随」作废、K169 的「必须手改 shift 12」恢复（K556）；★★★ **Fusion 是纯 LoRA 件**：1089 = 363 模块 ×（A,B,alpha），50×`transformer_blocks.{i}` + `token_refiner` 36 + `norm_out` 3，**非 LoRA 张量 = 0**；`adaln_proj.linear` 以 **rank-32 A/B 对**出现 ⇒ 与 K534「DWD 整张量覆盖」、K213「`diff_b` 只写 bias 半区」构成**同一 AdaLN 名的三种改法**（K557）；★★ **alpha 语义按档分开判**：lite_r32 **363 个 alpha 全 32.0、rank 全 32 ⇒ mul≡1.0**（加固 K212）；full 8 步 **全 BF16 / metadata `alpha=320` / A 因子 rank 320(311) + 32(52) 两档**，逐模块 `.alpha` 落在 300 KB 读窗外**未能实读** ⇒ full 档是否 10× 冲突待 P156（K558）；★ **4/8 步 lite 两件键集与 shape/dtype 零差异、前 60 个 alpha 值全等、offset 对齐，仅 metadata source/recipe/谱能量（0.98409 vs 0.97796）不同** ⇒「同构 ≠ 同件」再添一例（K559）；★ 上游 **第 7 日静默**（`bbfa4119` / `pushed_at 12-05T11:37` / **release v0.1.110 = 37 天** / issue 14）；★ ModelScope **第 17 日零变化**（31 项 / 权重 26 / 75,804,462,395 B）；★ HF 官方 `lastModified 11-24` / **5,552,572 dl** / 280 文件；★ sd.cpp 新提交 **`682da3a5`**（12-07T18:26，CUDA INT8 attention + 统一注意力选择 #2547）**H3 面无关**）** | ✅ 完成 | 检索 02:30–02:47（17 min），**0 权重下载**（两件 Range 头 ≈1.5 MB）。**核心判决**：①「先读件头再决定」必须先确认**字段真的存在**；② 判 AdaLN 改法看**张量形态**（二维整张量 / 低秩因子 / `diff_b`）；③ alpha 语义**不能跨 full/lite 档平移**。**未跑实验**。新增 **K556–K559**，登记 **P156**。详见报告 **18.69** |
| **第 68 轮 · 2026-12-08 00:30 夜间知识同步（★★★ **本机对 `pi-H3 1.5 + SolH3DWDHead` 整条路线「零命中」**——全树 `grep SolH3|DWD|dwd_refiner|DeltaWeight|pi_h3|pi-H3` = 0 ⇒ K534 的「DWD 覆盖 20 张量」是**别人家 adapter 的权重改法**、K520 的「Sol-H3 head 读 8 层」是**别人家的 head**，本机**两者都无实装**，拆成「**步数 adapter 可换槽**」与「**decoder-free refiner 需新 stage**」两个独立缺口（K552）；★★ `common/adaln_t_table.bin` 是全设备必备 5 文件之一 ⇒ 物证坐实 K540「pruned 件把 timestep 离散成表」，本机 `adaln_t_table` grep = 0 ⇒ **P154** 核 pruned 件的表读路径（K553）；★★★ **「Q-Tiled attention」两处同值不同因**——MNN `Bq=256/64` 是**防 Adreno `CL_INVALID_BUFFER_SIZE`（不分块即崩）**，本机 `tune_attn_tile_` 只 64/128 两档且注释「**the tiles are bit-identical, so the choice moves the time alone**」⇒ 本机改耗时、MNN 改能否运行（K554）⇒ 「切分」三分层坐实：**DiT token tile 改显存（精确）/ attention query tile 改耗时或能否运行（精确）/ VAE 像素 tile 改结果（K533）**；★★ `Smite79/MiniMax-H3-Longvideos`（ComfyUI 节点，GPL-3.0）列出长视频六缺陷：**结尾闪回参考图 / 跨镜颜色漂移 / 台词与描写混入（须用 dialogue 格式）/ Whisper 逐镜验收 + 局部重做 / HDemucs 只抽人声去 babble / 每镜喂参考图做角色一致性**，接缝 = 上一镜末帧（K555，待复现）；★★ **sd.cpp #2541 已合（`da1c031c`）：`alloc_status.h` 四态 + `0→max→/2→min→0` 阶梯 + `min_rows` 下界 + `1/128` K/V 预缩放 + `token_tile_hint_` 缓存**（K544）；★★ **fl2va×ref2va 融合扩成 2 仓 10 文件，差异定量定位到 `adaln_proj` 张量族**（cos ≥ 0.9997，K545）；★★ **本机 `FlowMap` 注释修正 K169「必须手改 shift 12」→「先读件头」**（K546）；★ **上游第 6 日静默**（`bbfa4119` / `pushed_at 12-05T11:37` / **release v0.1.110 = 36.6 天** / issue 14 / star **289** / 仓 43,318 KB）；★ **ModelScope 第 16 日零变化**（31 项 / 权重 26 / 75,804,462,395 B，同 `ms67b`）；★ **HF 官方 15 日不动**（280 文件 / **5,552,572 dl** / 6,927 like / `lastModified 11-24`））** | ✅ 完成 | attempt 1（00:30）检索至 00:43 并写好 18.68，**00:45:47 watchdog 判「240s 无 trace」终止，报告已写但 sync 未跑**；attempt 2（00:48 起）只记增量 K552–K555。**核心判决**：① **「本机能加载该 LoRA」≠「本机能跑该整条 pipeline」**（DWD refiner 是替代 VAE decode 的独立网络）；② **同一个 tile 名在两处不同因**（MNN 防崩 vs 本机换耗时）；③ **切分三分层**（token/query/像素）须先问「改显存、耗时还是正确性」；④ **自述闭环 ≠ state 推进**（第 N+1 次）。**未跑实验**（全部增量零下载可判）。新增 **K544–K555（12 条）/ P152 / P154 / P155**。详见报告 **18.68 + 18.68+** |
| **第 67 轮 · 2026-12-07 06:30 夜间知识同步（★★★ **ComfyUI #15426「H3 每 17 帧周期暗帧」把「周期数优先于峰值」钉到 VAE 轴**——`17` = `vae_clip_length`（`.h:92` 默认 17），**既不是 DiT 的 15/16 窗口，也不是 `patch_t` 的 4**；同一条 issue 给出**三级帧差定量**：clip 簇边界 **26–34** / token（4 帧）边界 **6–8** / 正常帧 **2.2–3.5** ⇒ **两级分块同时存在、只有 17 那一级出亮度台阶**；实测第 0/17/34/51 帧亮度低 **~30 单位**（157 vs 183–194）且**逐簇变暗**（157→160→161→154），官方 SGLang 样片 `t2va_2k.mp4` **2.5–3.4 无尖峰**；复现面覆盖 sampler×step×分辨率×时长×TE×DiT 量化 **全部同一形态**（simple+res_multistep / karras+dpmpp_2m × 20/30/40 步 × 832×480/512×768/640×352 × 56/124 帧 × `int8_convrot`↔`nvfp4_awq` × `fp8_scaled`↔`int8_convrot`）⇒ **与量化/采样/分辨率/时长/TE 全无关，是结构性固定边界** ＋ ★★★ **两条候选根因的分离判决**：评论①（08-09）`encode_temporal()` 每 17 帧独立编码、块首因果卷积**零填充**；评论②（10-20）**全量 INT8/BF16 都坏、pruned 干净**，根因 `t_emb = time_embedder(t_vals).to(dtype)`，去掉 `.to(dtype)` 保留 FP32 后两件全干净，并引官方 **issue #85**（「full INT8/BF16 unstable; pruned fine」，open 10-05/10-20）说 diffusers 时间嵌入保留 FP32 ⇒ **① 解释边界、② 解释 pruned 为何幸免**（pruned 走离散预算表）⇒ **本机对 ② 结构性免疫**（`minimax-h3-scheduler.h:239` `std::vector<float> _timesteps` + `time_mlp_row_(double)` 全程 double 算角，无任何 `.to(dtype)` 降精度点），**对 ① 不免疫**（`encode_video` `.cc:3478-3505` 逐 17 帧 `encode_tiled_`，`.cc:2428` 明写「a tap before the clip is causal zero padding」）；★ **decode 侧有补偿**：`token_overlap = 2` ⇒ `frame_overlap = 2×4−3 = 5` 帧线性 cross-fade（`.cc:3699-3720`）⇒ **P150**（先验证 decode 产物，再验证 encode 参考路径）＋ ★★ **sd.cpp #2530（open，12-05T10:43，6 文件 +151/−37）**：layer-split 每段 staging 副本**从不释放**（实测每 Q8_0 块 **+394 MB** 累积）、**pin 顺序陷阱**（刚执行完那段的 pin 要下一段 `segment_start()` 才解）、CUDA `ggml_backend_buft_get_max_size()` 返回 `SIZE_MAX` ⇒ **序列分块是 no-op**，**HD 264 帧实测 单 qkv 6.8 GB + concat 6.9 GB**；旋钮 `minimax_h3_mlp_chunk_budget_gib=1` 后 **2m9s PASS**、单卡 SSIM **1.000000**、代价 **+10…20%** ⇒ 本机 `grep chunk_budget|mlp_chunk|token_chunk` = **0**（本机靠 stage 流式块驻留，不同轴）⇒ **P151** ＋ ★★ **TE-PK 从 Ridge 升级为 `pk_lora_vision`**（单件 268 MB、`forced_qwen_seg` 10 层 + Rank-32 Joint TE-LoRA 层 30–39 + Rank-16 Vision LoRA、零 DiT 改动、覆盖 **11/11** 视觉塔、自报 cos 96.2–98.0% / vis 85.9–89.5%）⇒ **按「待复现」处理**（K238 已实锤同仓 README R² 0.99 vs `metrics.json` 0.033–0.112）＋ ★ **上游第 5 日静默**（HEAD `bbfa4119` **44.1 h**、`pushed_at` **35.2 h**、release **35.5 天**、issue 14 条 `updated_at` 逐条不变 ⇒ **20.7 日**、PR 0、star 287、仓 43,318 KB 逐字同）＋ ★ **ModelScope 第 15 日零变化**（四快照 `(Name,Size)` 全量 diff 为空，31 项 / 权重 **26** / 75,804,434,714 B）＋ ★ **HF 官方 14 日不动**（280 文件 / 5,474,325 dl / 6,910 like / `lastModified 11-24T04:56`）** | ✅ 完成 | 检索 15 类源（06:48–07:05 约 17 min），**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**，固化后 sync/release。★ **本轮是补收尾轮**：06:30 槽已写 K533–K538 与 daily 骨架，但 **`state` 仍 `round 66`**、主报告无 18.67 节、看板无第 67 行 ⇒ 本轮补齐三项并追加 K539–K543。**核心判决**：① **同一个数字（`17`）在两处含义不同**，靠数值相等去合并必错（`17n+5` 是帧数对齐、`clip_length` 是分块长度）；② **「pruned 干净」在本机只成立一半**，两条根因须逐条核；③ **「没测」与「测了没事」必须用不同措辞**（本机 ffmpeg/cv2/imageio_ffmpeg 全无 ⇒ K539 只能登记「未能验证」）；④ **自述完成 ≠ 轮次推进**（第 N 次）。**未跑实验**（工具链缺失 + K541 需 CUDA 多卡 264 帧 HD）。新增 **K539–K543（5 条）/ P150 / P151**。详见报告 **18.67** 节 |
| **第 66 轮 · 2026-12-07 02:30 夜间知识同步（★★★ **sd.cpp #2541「H3 自适应 token tiling」已合入**（12-06T16:46:46Z，24 文件 **+837/−265**，H3 主体 `minimax_h3.hpp` **+230/−74**）——它不是分块提速，是**失败恢复**：① 新增 `enum AllocStatus {Success, Failed, AllocFailed, DeviceAllocFailed}`，`backend_alloc_failure()` 对 **CPU 给 `AllocFailed`、其余给 `DeviceAllocFailed`**，重试循环**只认后者**；② 阶梯 `0→largest→/2→…→smallest→0(整图)`；③ `tile_alignment 256`、`max_tiles = (3×131072/2)/(80×50) = 49`、`min_rows = ⌈tokens/(full_tiles×256)⌉×256`、`max_rows = max(4096,min_rows)`；④ **K/V 全序列、只切 query**（`ggml_set_rows` 写进全序列 FP16 池，flash attn 看全量 K/V，**不是滑窗**）+ `tiled_kv_scale = 1/128` **防 FP16 溢出**（scale 先除后乘回）+ `TokenTileHint{shape_key,budget,rows}` 缓存使失败成本只在第一次 ⇒ 本机 `set_rows`/`tiled_flash`/`AllocStatus` **全 0**，本机是**流式块驻留 + 同形状** `WiredPool::retry`，**无「换小形状」这一维** ⇒ **P149** ＋ ★★★ **sd.cpp #2542（open）暴露方向相反的判决**：Metal 上 VAE encode **444.55/442.58/33.50 s**（≈74 s/tile）、decode **705.60 s**（≈117 s/tile），而 DiT 20 步 267.20 s ⇒ **DiT 比 GTX 1650 快 11×、VAE 慢 6.5×**；根因日志 `conv2d/conv3d direct auto: MTL0 -> off (no implicit GEMM path)` ⇒ **ggml 的 Metal conv 无 implicit-GEMM 路径**。**而本机 H3 VAE 自写内核**：`conv3d_hw_causal_s{1,2}_*`（`kC3Cands=3` + `kC3Tail` + `kC3C16`）、`_use_hwconv` 由 `_fn_pad`+全部 `_fn_c3hw` 有效共同决定、首次 encode 按形状 autotune 缓存 `C3Tune`、`encoder.conv_in/out` + 每 block `conv1/conv2` + `downsample.conv` 全走，仅 `quant_conv`/`nin_shortcut` 为 false ⇒ **这一维是本机领先，不是缺口** ＋ ★★ **sd.cpp #2537（1 文件 +5/−1）把 packing/t_emb/RoPE 切成 `minimax_h3.prelude` 段**，CodeRabbit 明写「no user-visible changes」⇒ **峰值与输出是两个独立验收轴**；本机 `grep graph_cut` = 0 ＋ ★★ **ComfyUI CORE-761 两条已合**（`#17989` 12-06T02:33 +15/−3、`#17993` 12-06T02:38 3 文件）：`sequential_steps`（默认 0）+ `carry_frames`（默认 5、`step=17`、**必须 17n+5**），前 N 步逐窗串行、每窗接续上一窗末、之后**联合收尾**（把 assembled state 反解回 `sigmas[steps]` 噪声态）；★ **carry 换算首次给出 latent 侧对照：`17n+5` 帧 ↔ `5n+2` latent**（4× 压缩 + 2，与本机 `patch_t=4` 同源）；★ **不对称保留**：primary stream 只留末 `sequential_carry` 行、其余重叠重生成，**音频整个重叠保留**；随机采样器每窗 `seed+wi`；**sequential 与 FreeNoise 互斥** ⇒ `17n+5` 铁律**第 4 次独立命中** ＋ ★★ **sd.cpp `--max-ram` 合入（#2538）+ #2533「更细权重分设备」**：诉求是 audio VAE / video VAE / connector / mmproj **各自独立却只能按 3 类分** ⇒ 本机 TE/DiT/VAE/upscaler 早是四独立 stage、audio/video VAE 两个类，**这一维本机不缺** ＋ ★ **上游第 3 日静默**（HEAD `bbfa4119` 与上轮同值、`pushed_at` **31.0 h**、H3 最后变动 **39.9 h**、release **35.3 天**、issue 14 条 `updated_at` 全不变 ⇒ **20.4 日**、PR 0、star 287、仓 43,318 KB 逐字同）＋ ★ **ModelScope 第 13 日零变化**（三快照 diff 为空，31 项 / 26 safetensors / 75,804,434,714 B）＋ ★ **ComfyUI H3 无新 issue**（#17988 spark-attn 仍 open；`search?created:>` 返回 total None ⇒ 未能实读）** | ✅ 完成 | 检索 15 类源（02:30–02:47 约 17 min），**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**，固化后 sync/release。**核心判决**：① **「失败」必须可分辨**——`AllocStatus` 四态里只有 `DeviceAllocFailed` 值得换小形状重试，这是 P144 判据第三次外部加强；② **别人的慢不是我的缺口**——sd.cpp 的 Metal VAE 慢源于 ggml conv 无 implicit-GEMM，本机自写硬件 conv3d 内核，**方向判错会把领先记成待办**；③ **`17n+5` 铁律第 4 次命中且首次有 latent 侧换算 `5n+2`**；④ **峰值与输出是两个独立验收轴**（5 行切段、输出逐位不变）。**未跑实验**（增量全为零下载可判；K525 需 ggml 后端、K527 需 Wan2.1-VACE 权重，本机均无）。新增 **K525–K532（8 条）/ P149**。详见报告 **18.66** 节 |
| **第 65 轮 · 2026-12-06 04:30 夜间知识同步（★★★ **pi-H3 的 σ 网格是两参数公式而非查表**：上游 `bbfa4119` 改注释为 `linspace(m, (m − 0)·f/(N − 1 + f), N)`（float32）+ shift 12/3 + terminal 0，1.0 `m` 0.96@4 / 0.93@2、`f` 0.6，**1.5 `m` 1.0、`f` 0.5**（2/4 步同）；**本地 Python 把 2 版本 × 2 步数 × video/audio 共 8 组 σ 全部逐位复现**（1.5@4 video `1, 0.96774, 0.90000, 0.66667, 0`、audio `1, 0.88235, 0.69231, 0.33333, 0`）⇒ **P145 拆为「零下载公式对账」+「重编译」两阶段** ＋ ★★★ **`bbfa4119` 另含两条纯文件系统修复**：`metal-minimax-h3-fast-vae.cc` / `metal-minimax-h3-latent-upscaler.cc` 各 **+3/−1** 加 `!is_appledouble(e.path())`，新增 `common/fs-scan.h`（`is_appledouble` = 文件名以 `._` 开头；头注释明写 **exFAT / FAT32 / 网络共享上每文件旁都有 `._<name>`，带同样扩展名却不是那个文件，且列举顺序未定义可能排第一**）⇒ **本机 `grep appledouble` = 0，而按 `extension()==".safetensors"` 扫描 28 处**（`model-detect.cc:1081` / `generate-video-stage.cc:2402,3976` / `model-memory.cc:288` / `model-registry.cc:205,219` / `latent-upscale-stage.cc:239` / `llama3/metal-llama-weights.cc:618,658` / `moss/metal-moss-codec.cc:42` / `krea2/…calibration.cc:124` …）⇒ **P147**。★ 这是 K512「判活看 `files[]` 不看 commit message」的**第一次实体收益**（这 2 个 3 行修复在说明里零痕迹）＋ ★★★ **sd.cpp #2468「support pi-H3 adapters in DGL」已于 11-29T17:29:50Z 合入 master**（关闭 #2460）：`load_dit`/`load_unet` 加可选 **`weights_override`**、**按归一化名匹配且形状不兼容直接拒绝**、**pi-H3 adapter 张量映射到 MiniMax-H3 并复用既有 LoRA 管线** ⇒ 「整件覆盖」vs「逐张量覆盖」第二条可行路（本机 `grep weights_override` = 0）＋ ★★ **sd.cpp #2530（open，12-05）修 #2371 的 layer-split OOM**：device staging 副本**只在 `make_enough_memory()` 失败路径释放，正常段完成从不释放**（Q8_0 每块 **+394 MB**），且刚执行段的 pin 由**下一段**的 `segment_start()` 释放（pin 顺序陷阱）⇒ 与 P144 共同判据「**正常路径与失败路径都必须清理/上报**」＋ ★★ **pi-H3 成本与显存实数**（M4 Pro 64 GB，640×352×73 全图）：4-step DWD **163 s** / 4-step VAE **195 s**（≈70 s/步，25.6 dB 之差）；DWD 解码阶段 **3.1 GB** vs VAE **5.8 GB**（832×480×73），但覆盖件 **2.2 GB + head 1.1 GB 要常驻** ⇒ **「常驻」与「峰值」必须分列记**（P148）＋ ★★ **DWD 机制原文**：最后一步 DiT 把最后一层 hidden（LayerNorm + **adapter 自己的 output AdaLN**）交给 `vae-decode` **代替 latent**，pixel head = Sol-H3 decoder 最后 8 层 + DiT token → 2×2 decoder token 投影 + 每个 native block 首 latent 的一帧投影，**video VAE 完全不加载** ⇒ 修正 K503 措辞「同哈希」指**件身份**不指「输出相同」 ＋ ★ **lightx2v #1780 合入**（`996fc61a`，12-02）：`"cpu_weight_store"` 用**独立 preload 进程**把权重常驻 CPU，**Wan 与 H3 worker 共享同一份**、重启不再重载（`cpu_weight_store.py` 303 行）；本机 grep 0 ⇒ 属**启动期成本**轴 ≠ K487 的「不用就不加载」 ＋ ★ **ModelScope 第 12 日零变化**，本轮改用**三快照 `(Name,Size)` 全量 `diff` 为空**（31 项 / 26 safetensors）⇒ 把计数漂移问题**用方法关闭** ＋ ★ **K518 自我拦截**：`docs/MINIMAX-H3.md` 的 dials 整节在上一基线 `41a694a2`（269,408 B）**已存在**，不是本轮新增 ⇒ **「上游新增」必须与上一基线同文件 diff** ＋ ★ **上轮 K512 判读本轮原样成立**（HEAD 仍 `bbfa4119`、`pushed_at` 12-05T11:37Z = 16.9 h、H3 最后变动 = 该提交本身 25.8 h、release v0.1.110 **35.1 天**、issue 14 条 `updated_at` 全不变、open PR 0、star 287、仓 43,318 KB 逐字同）** | ✅ 完成 | 检索 8 类源（04:30–04:38 约 8 min），**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**，固化后 sync/release。**核心判决**：① **「上游新增」必须与上一基线同文件 diff**（坑①，本轮据此撤回一条）；② **`files[]` 判活已第二次兑现**——两个 3 行修复产出 P147；③ **pi-H3 网格是可复现公式**，8 组 σ 零下载可对账；④ 「整件覆盖」vs「逐张量覆盖」两条路都可行（sd.cpp 选后者更省常驻）；⑤ **快照「无变化」要显式记**，且用 `diff` 而非数总数。**未跑实验**（增量全为零下载可判；公式对账依赖 P145 阶段 1 落地）。新增 **K514–K524（11 条）/ P147 / P148**，**P145 拆两阶段**。详见报告 **18.65** 节 |
| **第 64 轮 · 2026-12-06 02:30 夜间知识同步（★★★ **上游 `bbfa4119`（12-05T02:43Z）落地 pi-H3 1.5 四个适配器**——`pi-H3-1.5-{4,2}step{-dwd,}` 与 1.0 四个**同仓并存**；★★★ **1.5 的 safetensors header 与 1.0 完全相同**（同 8 张量、同 dtype、同键名），差别只在权重 ⇒ 上游改用 **`audio_proj_out.bias` 的 64 字节 SHA-256** 识别（4 个已知值，DWD 与 VAE-decoded 两形态共用），**改名也认得出**；网格 1.0 `max_raw_t` 0.96@4 / 0.93@2 + `fss` 0.6，**1.5 `max_raw_t` 1.0 + `fss` 0.5**，1.5 视频 σ = `1, 0.96774, 0.90000, 0.66667, 0` ⇒ **新判据「header 相同 ≠ 同一件」**，与既有「字节不同 ≠ 两件」合并为完整身份判据（只看同名张量的权重指纹）＋ ★★★ **版本命名契约**：已发布件按权重认、自建件按路径认（步数取最后一个 `<N>step`、版本取紧邻其前的 `1_5/1.5/1-5/v1.5`），**路径指名无网格版本（`pi_h3_1_6_4step`）直接拒绝、不借用他版网格** ⇒ **P141 获得上游实践佐证**＋ ★★★ **推翻上轮 K502「42.7 h 零 H3 提交」**：`bbfa4119` 说明只写「Qwen4-35B-A3B / int8 prefill / Kandinsky ImageSR 2.0」，**H3 一字未提**，但 diff 里 `metal-minimax-h3-transformer.cc` **+155/−30**、`.h` +34/−9（即 pi-H3 1.5）⇒ **判「某提交是否触及 H3」必须看 `files[]`，不能 grep commit message**（上轮方法本身错了）＋ ★★★ **ComfyUI #18190 / PR #18199（12-05）taeh3 时间分块索引与压缩比不同源**：taeh3 分支把 `upscale_ratio` 换成「5 latents→17 frames」却**沿用 TAEHV 的 `upscale_index_formula=(4,16,16)`** ⇒ 通用 tiler 按 `4×position` 放片、`TAEHV.decode` 对「latent 数≠5k+2」零填充 ⇒ 27 latents→90 帧实测 **73–75 三帧无 tile 覆盖（NaN）+ 18/90 帧与 `decode()` 不同**；修法 `temporal_tiling=False`。**本机已避开**：`metal-minimax-h3-fast-vae.h:46` 明写 5→17、`generate-video-stage.cc:1132` 明写 `17n+5` 且**拒绝跨族套用**（「81 在 4k+1 合法、在 17n+5 不可能」）＋ ★★ **ComfyUI #18216** GGUF 把 `adaln_t_table` 存 F16 致 `torch.lerp` dtype 崩；**本机 `curve_grid` 是现算表、`adaln_t_table` 只读形状** ⇒ 免疫但**无对照校验**（P146）＋ ★★ **#18235（ROCm）同进程首次恒好、之后音频 latent 全 NaN → illegal memory access**（跨请求状态污染，第 4 类失效位）＋ ★★ **12-02 `493bea89` 两条契约**：`-dit` model_type 映射（本机 grep 0）+ **TP 切列必须落在 ConvRot group 边界否则 fail**（本机有 `f8_rot` 7 处）＋ ★ **lightx2v #1778**（32 文件 +964/−71）H3 三编辑模式 remake / head swap / person removal、**#1779 已合**（8×L40S 优化 H3-Image）、**#1771** audio VAE triton kernel 的 `libdevice` 命名空间可移植性＋ ★ **ComfyUI #18127** 核心 `TrainLoraNode` 不接受 `NestedTensor` ⇒ **H3 LoRA 无法用核心节点训练，而本机 `a6a1f533`（11-23）已有** ⇒ 能力差是**分轴**的＋ ★ **ModelScope 零变化且计数自我纠正**：31 项 / **26** safetensors / 75,804,462,395 B（上轮记 27 是手数错）＋ ★ **release v0.1.110 = 35.0 天**、open issue 14 条 `updated_at` 逐条不变（#59 起算 19.9 日）、open PR 0、star 287、仓 43,318 KB（+2.5 MB 与「有新提交」一致））** | ✅ 完成 | 检索 6 类源（02:31–02:52 约 21 min），**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**，固化后 sync/release。**核心判决**：① **判活看 `files[]` 不看 commit message**（方法论修正，比知识条目本身更重要）；② 模型身份只看**同名张量权重指纹**，header 既不能证同也不能证异；③ **分块公式必须与压缩比同源**，本机 `17n+5` 按族取整 + 拒绝跨族套用是同一决定的另一半；④ 能力差是**分轴**的（本机领先 H3 LoRA 训练、落后 pi-H3 1.5 与 TP group 对齐）。**未跑实验**（时间预算不足：pi-H3 1.5 需先拉适配器 + 重编译，本机镜像 `d72c22f` 的 `grep pi_flow` = 0；★ 磁盘已回升到 **89 GiB 可用 / 79% 已用**，首次越过 15 GiB 红线）。新增 **K503–K513（11 条）/ P145 / P146**；**推翻 K502 的静默判读**、**自我纠正 K501 的计数**。详见报告 **18.64** 节 |
| **第 63 轮 · 2026-12-05 06:30 夜间知识同步（★★★ **RelayVSR 的 15 帧周期脉动被改判为「窗口结构的必然产物」而非模型缺陷**——本机 `docs/RELAYRVS.md` 两处独立陈述：keyframe「runs on one frame in every fifteen」、stage「a frame leaves 15 frames after it arrives (at most)」、`window` 键「a keyframe every `window − 1` frames」+ 默认 **16** ⇒ **周期恒 = window−1 = 15**，P29 的 `period15.peak_excess 0.6572 / f_ratio 0.1448` 由此获得机制解释（此前 4 轮都当「疑似可疑信号」）⇒ **凡脉动周期为整数且与某可配参数吻合，先查参数再查模型** ＋ ★★★ **ComfyUI #18060 给出新失效形态「部分层逃逸 ops」**：`comfy/sd.py` 传 `mixed_precision_ops`，但 `comfy/ldm/minimax/vae.py` 若干层仍从模块级 `disable_weight_init` 构建、`EncoderFCN3D` 留在 `operations` 之外、`H3ImageVAE.__init__` 不转发 ⇒ **量化声明为真、执行走全精度、不报错只降速/漂移**（本机 `grep -ri EncoderFCN3D` = 0）＋ ★★ **#18032 `handles_tiling = True` 让 VAE 自带分块吞掉框架层多卡 tiling**，与本机「960×544 布 15 tile、union 解码 1.88× 实际像素、88% 是重叠」**同构**（两边独立收敛到同一设计 ⇒ 24 GB 级共同最优点） ＋ ★★ **#18086 24 GB 卡的真实失败不是装不下而是「先占的没还」**（TE 钉在 GPU、DiT 全量 offload、9m43s 零进度） ＋ ★★ **sd.cpp #2524（12-04T17:17 合）把 INT8 dot fallback 限制在 BLAS 不支持该 shape 时**（与 #2516 W4A4 复用共享 INT8 GEMM 同批）⇒ 静默 fallback 使「开了 i8 没变快」不可观测，登记 P144 ＋ ★ lightx2v **#1776** 称 H3 video VAE decoder「1.8k–2.7k tokens, **32 heads × 64**」，本机 `metal-minimax-h3-video-vae.h:61-63` = `dim 2048 / n_heads 32 / head_dim 64` **逐字同值**（后端名 `aiter_attn / sage_attn2 / flash_attn3 / minimax_h3_xpu_cute` 本机 grep **全 0**）＋ ★ **#1772** LoRA 上投影累加进 base GEMM（本机 `lora-fusion.cc` 是独立 buffer，`grep accumul|beta|gemm` = 0）＋ ★ **ModelScope Turbo 逐名逐字节 11 日零变化**（31 项 / **27** safetensors / 75,804,462,395 B，纠正早期「26 件」口径）＋ ★ **上游 42.7 h 零 H3 提交**（H3 代码最后变动 61.6 h）、release **33.5 天**、issue 自 #58 起算 **26.6 日**、open PR 0、star 287）** | ✅ 完成 | 检索 8 类源（06:32–06:58 约 26 min），**0 下载 / 0 生成 / 权重目录 0 写入**，固化后 sync/release。**核心判决**：① 「周期数」优先于「峰值」——脉动先对齐可配参数；② **量化失效分三层**（文件层 K485 → 执行层 K494 → 后端层 K498），检查顺序固定；③ 24 GB 邻域最优解是「自己分块 + 付重叠税」，社区与本机独立同构；④ 零迹象快照的「N 件」必须带口径与分母。**未跑实验**（增量全为零下载可判，且**磁盘 3.5 GiB 可用、100% 已用，仍破 15 GiB 红线**，见报告 18.63.6 坑④）。新增 **K493–K502（10 条）/ P143 / P144**；**K493 反判一条既有负面结论**。详见报告 **18.63（06:30 槽 · 第三批）** 节 |
| **第 63 轮 · 2026-12-05 04:30 夜间知识同步（★★★ **P46 的收益第一次有显存实数**——sd.cpp #2410 正文对照表：同一 H3-Image pruned DiT 下 `qwen3vl_32b-Q2_K_M` 峰值 **11,367.13 MB** / `Qwen3-VL-8B-Q4_K_M + mmh3-8b-ClipProj-celeb` **3,117.00 MB** / `Qwen3-VL-4B-Q5_K_M + mmh3-4b-ClipProj-celeb` **2,031.12 MB**；#2424 补投影件自身 **80.09 / 368.17（+mlp 16,384 隐）/ 576.21 MB（mlp only 32,768 隐）** ⇒ 换 4B 编码器**省 ~9.3 GB**，旧口径「15.7→4.5 GB」是无量化全量比较、作废 ＋ ★★★ **sd.cpp #2509 已于 12-04T11:20:02Z 以 `state_reason=duplicate` 关闭**（第 61 轮记 open）⇒ duplicate 指向 **#2410（11-25T16:29 merged）+ #2424（11-26T13:12 merged，含 `-mlp`）** ⇒ **社区侧早已落地两档，本机是唯一缺口**（只剩 dtype + 键名两件机械活） ＋ ★★★ **`minimax_h3_video_vae_int8_convrot`（2,811,065,184 B / 850 张量）是「半量化」件**：`decoder` 728 = **I8 144 + U8 `*.comfy_quant` 144（载荷实读 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`）+ F32 440**，而 **`encoder` 116 = F32 83 + F16 33、I8 计数 0** ⇒ 量化只落解码器（热点）、编码器留全精度（ref 只用一次），跨实现印证 tela PR#46「bundles full F16/F32 encoder weights」＋ ★★★ **本机「按名剔除」会退化成「默认族」**：`unsupported_quant()`（`comfy-checkpoint.cc:122-133`，名单 int8_convrot/fp8_scaled/fp8_e4m3/fp8_e5m2/nvfp4/int4/gguf）在 `best_component_()`(154)/`resolve_component()`(234) 命中即跳过 ⇒ `vae/` 只放 int8 件时挑选为空，`builtin_vae_family()`（`model-detect.cc:1405-1463`）末尾 **`return "krea2"`（Qwen-Image VAE）** ⇒ 整族误判；本机现状安全（catalog 2513/2579 两条都钉 fp16 件） ＋ ★★ **tela 同日三版 v0.4.5(17:26Z)→0.4.6(19:49Z)→0.4.7(20:36Z)、★337**（第 62 轮记 160★）；PR#46 把「VAE 全量预检」改「**按需检查**」（`has_explicit_video_vae` + 缺省 fp16 时回退 int8_convrot 件 + `Codecs::check_required` 移到几何解算后 + `preload_all()` 存在性守卫 + doctor 认 `has_video_vae_enc`）⇒ 零下载/最小装路线可借结构 ＋ ★★ **官方提示词规范 canonical 实读**：HF `MiniMaxAI/MiniMax-H3/docs/` 只有 3 个 md（`base_en` 15,773 / `ref_en` 23,553 / `QA-about-License` 3,917），`skills/h3-prompt-writing` 在 **GitHub `MiniMax-AI/MiniMax-H3`**（★12,479、last push **10-28 = 37 天**）⇒ 我们此前引的 `valtz/3rd-party/...` 是搬运副本 ＋ ★★ **Comfy-Org model card（11-15，32.2 M dl）官方量化指引**：「能 cu130 就优先 `int8_convrot`，不能才 `fp8_scaled`」「**nvfp4 文本编码器不需要 Blackwell**」+ `model_patches/minimax_h3_fun_controlnet_union_pruned_{bf16,int8_convrot}` + `embeddings/minimaxh3_*` **10 件**（`embedding:<name>` 调用，本机 H3 通路 grep = 0）+ 7 个 workflow 模板 ＋ ★★ **ComfyUI #18100（open）+ #18133（PR +7/−0）**：Fun ControlNet 套 H3-Image 出 **32 px 周期横向 banding**（幅度∝strength、int8 与 bf16 相同、与 sampler/cfg/分辨率无关、几乎无姿态引导），#18133 只加 warning **不修**；**本机 `grep -i controlnet` = 0** ＋ ★★ **lightx2v #1778**（open，12-01T11:10，32 文件）H3 三编辑模式 remake / head swap / person removal（分支 `ModelTC:gsq/h3-video-editing`） ＋ ★ **上游 49.1 h 零 H3 提交**（HEAD `fa556eb8` 49.9 h、H3 代码最后变动 `493bea89` **60.1 h**）、release `v0.1.110` 落后 **33.7 天**、issue 第 **27 日**、open PR **0**、vpipe ★287 / valtz ★96 `v0.1.0.38`）** | ✅ 完成 | 检索 11 类源（04:48–05:05 约 17 min），**0 下载 / 0 生成 / 权重目录 0 写入**；只读 4 个 safetensors header。固化后立即 sync/release。**核心判决**：① P46 收益首次可算（省 9.3 GB，投影件 80 MB）；② 社区侧已不是缺口（#2509 duplicate → 两个已合 PR）；③ 半量化件的设计启示 = **按热度分配精度**；④ 「找不到」必须响亮失败（`krea2` 默认族，P141）；⑤ **剔除规则 ≠ 能力边界**（自动挑选拒、显式路径收）。**未跑实验**（磁盘 **2.5 GiB**，仍破 15 GiB 红线）。新增 **K483–K492 / P141 / P142**；**P46 收益定量**。 |
| **第 63 轮 · 2026-12-05 02:30 夜间知识同步（★★★ P46 失败位从 4 → **5**，且最外层是 **dtype 不是键名**：ClipProj v3 全系 **F16 六件套**（`W [d_in,5120]` + `mean_in/std_in [d_in]` + `mean_out/std_out/sink_out [5120]`），本机 `minimax-h3-text-encoder.cc:667` 的 `f32()` 三条件 `||` 中 `ti->dtype != "F32"` 先命中 ⇒ 6 个全空 ⇒ `:698` `load` 返回 nullptr；**而 `:670` 的 warn 写的是「missing」，会把人引向错方向** ＋ ★★ 键名 6 对 6 **一一对应**（`W↔proj.weight` 等）⇒ 转换器是**纯机械 6 行重命名 + 1 次 F16→F32**，工作量由「中高」下调「低」 ＋ ★★ `-mlp` 变体 `mlp_hidden` **恒 32768**（不可用 4×/8× 推）、体积 **19.2×**、本机无 `mlp.0/mlp.2` 路径 ＋ ★★ tela v0.4.5 把 Video VAE 的 **Voronoi 硬切**换 `blend_tiles_2d` 像素域羽化（INT8 对 FP16 PSNR 45.0→≥57.5 dB），**本机 `grep voronoi` = 0** 但有**线性 ramp**（一阶不连续）⇒ 同属「缝」不同机理 ＋ ★ sd.cpp #2517 `orig_shape` 重排被 leejet 拒绝，**本机 `grep orig_shape` = 0** ＋ ★ 上游 **38.7 h** 零 H3 提交（H3 代码最后变动 **57.6 h**）、release 落后 **33 天**、issue 第 **27 日**）** | ✅ 完成 | 检索 6 类源（02:48–03:05 约 17 min），**0 下载 / 0 生成**，固化后 sync/release。**核心判决**：① 排查失败位要按「源码判据书写顺序」而非「直觉语义顺序」；② 「换编码器」语义账很简单，复杂的是 `-mlp`（多 2 GEMM + GELU）；③ 「缝」按机理分（Voronoi 硬切 vs 线性 ramp），可迁移的是判据不是开关；④ 旁路字段不可作判据。**未跑实验**（增量全为契约实读，且**磁盘仅 2.6 GiB 可用，已破 15 GiB 红线**，见坑④）。新增 **K477–K482 / P140**；P46 重写为 30 行可执行项、P120 新增磁盘前置。 |
| **第 62 轮 · 2026-12-05 01:05 补跑（★★★ 调度根因定案：连续 5 次「守卫跳过」= 双调度抢锁，非并发异常——launchd P39（:30:05 建锁）恒早 24 秒拿锁，WorkBuddy automation（:30:29 派发）恒拿 exit=11 空转 50 秒（daemon.log `artifacts=0`）；R37/R51/R55/R59/R63 全此因 ＋ ★★★ 本轮 launchd CLI **静默僵死 30min**（PID 61839 挂 ESTABLISHED HTTPS 但无 trace/无输出/无产物，卡在模型 API 无限等待，看门狗只认 `trace_end` 永远等不到）⇒ 今晚任务由交互会话补跑落地，保证「修复后能正常执行」 ＋ ★★ tela 一日三版 v0.4.2→0.4.3→0.4.4（12-04）、160★、pi-H3 1.5/FL2VA/6GB 流式 ＋ ★ 上游第 2 天静默）** | ✅ 完成（补跑闭环） | 修复落地：4 automation→PAUSED；launchd 保留为唯一调度器；kill 僵死进程树 + 清锁（round 保持 61）；`p39_headless_runner.sh` 加**静默僵死检测**（8min 无 trace 且 run log 无增长→kill 重试，备份 `.bak-20261205`）。检索 vpipe API + tela releases + WebSearch×2 + 社区，固化 K473–K476。**0 下载 / 0 生成 / 无实验**。详见报告 **18.62** 节 |
| **第 61 轮 · 2026-12-04 06:30 夜间知识同步（★★★ 上游 valtz `d3d7b76d`（12-03T03:30Z，111 文件、0 去重）把 H3 从「两分区各 144 GB」改成**四段共享下载**：TE **66.7 GB** / FL2VA **66.3 GB** / Ref2VA **66.3 GB** / VAE **11 GB**，catalog 实读 `inside` 声明共享件只下一份 ⇒ **跨仓印证第 56 轮 K425**（引擎侧 pieces 三条记录）＋ ★★★ 新增「**只写分区配置、零权重跑 prompt/Favor/Custom**」：`generate_at: asked`（默认 release、stage valtz）把 DiT 下载推迟到实际生成，对 24 GB 本机零下载路线直接可借鉴 ＋ ★★ sd.cpp **#2509**（12-03 open）社区独立诉求「32B TE 拖速、要 4B/8B clipproj 让 HyperFlow H3 塞进 24 GB」印证本机 K189/K190 + P46 ＋ ★★ sd.cpp **#2413**（12-03 closed "Supported"）FLF2V 双锚定曾「首帧被忽略只跟尾帧」呼应 K350 ＋ ★ ComfyUI **#17988/#17989/#17993** 三条 H3 新 issue 全零去重（#17993 `carry_frames 17n+5` 与本机引导长度铁律逐字同，社区第 3 次独立命中）＋ ★ 上游 vpipe 零 H3 提交、release 落后 33 天、issue 第 27 日、**唯一活跃仓 valtz 94★**）** | ✅ 完成 | 检索 17 类源（06:30–07:05 约 35 min），**0 下载 / 0 生成**，固化后 sync/release。**核心判决**：① 主仓静默≠生态静默，sister repo 才是增量源；② 大提交先按文件名过滤（111 文件里 90% 是 Swift UI/本地化）；③ 四段下载跨仓双证且照抄须同改 K426 `remove_all`。**未跑实验**（增量全为设计层，需 66 GB DiT 本机跑不动）。新增 **K467–K472 / P139**。 |
| **第 60 轮 · 2026-12-04 02:30 夜间知识同步（★★★ 「版本号 +1」在 4-step LoRA 线上有三种含义且本轮三种都抓到实件：同名 `blocks.0.attn.to_q.lora_A`（BF16 `[128,5376]`）逐版 Pearson = **1.0↔1.1 0.921 / 1.1↔1.2 0.006 / 1.2↔1.3 −0.0003**；且 **v1.2 与 v1.3 的 header 语义完全相等**（`json.dumps(sort_keys)` 逐字同，仅 `__metadata__` 键序不同；`X-Linked-Etag` 不同、体积逐字节同 1,383,677,808）⇒ **v1.3 = v1.2 同参数重导**；推翻 K151 遗留的「4 步全版本可原槽 A/B」＋ ★★★ **K455 的 metadata 兜底分支落到真实件**：4-step 全系 **624 张量 / 0 个 `.alpha`**，`metadata.alpha` v1.0/v1.1 = 128、v1.2/v1.3 = **8** ⇒ mul **1/16**（而 8-step v1.2 = 1089 张量 / 363 个 alpha ⇒ mul 1.0）⇒ 同一条 `runtime-lora.cc:445-452` 的 if/else 两侧各有实件 ＋ ★★★ **PRISM int8 是本机 convrot-256 契约「全符合」第 2 例**：`xubaijin/…PRISM_int8`（20.29 GB / 948 张量 / 50 块 + refiner 2 块 / 裸 `blocks.`）208 个线性每层 4 键，`comfy_quant` 实读 `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`，`format_named_`+`convrot_group_ok(256)`+`scale F32[N,1]` 三道全过 ⇒ 与 K457 的 sfumato 七键 `nvfp4`（丢平滑与 SVD 残差）**分属两条互斥命名族** ＋ ★★ Tenstorrent QuietBox 2（4×Blackhole）移植首份非 Apple 实测：1344×768×124f/4-step warm **48.89 s**、243f 138.39 s、chained I2V 15.4 s 172.62 s，ref2va **≤9 图/≤3 视频/≤3 音频/共 12** 与本机 `docs/MINIMAX-H3.md:850` **逐字同** ＋ ★ 上游 22.7 h 零 H3 提交、issue 第 27 日、release **33 天**（纠正上轮 34）｜**0 下载 / 0 生成 / 无实验**；新增 **K461–K466 / P137 / P138**，**P120 降级为「完整窗首选」**）** | ✅ 完成 | 检索 25 min（02:30–02:55），固化后立即 sync/release。**增量三条**：① 版本号语义三分（微调/重训/重导）有了定量判据；② alpha 规则两侧实件齐；③ 量化族按「命名族」而非位宽分栏。**未跑实验**（时间预算留给最小闭环）。 |
| **第 59 轮 · 2026-12-04 00:30 夜间知识同步（★★★ **验证型轮次**：K270 六天前「lightx2v 8step v1.2 的 363 个 `.alpha` = 16/128、`alpha/rank` 恒 1」是从 `metadata.alpha=128` + rank 分布**推断**的、当轮并未切片读值；本轮把 4 个原始 2 字节读回：`norm_out.linear.alpha`@134,864 与 `transformer_blocks.0.adaln_proj.linear.alpha`@53,780,202 都是 **`80 41` → 0x4180 → 16.0**（rank 16）、`transformer_blocks.0.attn.to_q.alpha`@63,385,328 与 `token_refiner.refiner_blocks.0.attn.to_q.alpha`@6,987,478 都是 **`00 43` → 0x4300 → 128.0**（rank 128）⇒ **推断成立、证据等级升一级** ＋ ★★★ **K270 自留的 ⚠️ 结案**：「`metadata.alpha=128` 与逐模块 `.alpha` 冲突怎么取」**本机早已实现**——`runtime-lora.cc:445-452` 是 `if (<key>.alpha 存在) mul = v/rank; else if (_meta_alpha>0) mul = _meta_alpha/rank` ⇒ **逐模块赢、metadata 只兜底**（v1.2 的 metadata 完全不参与；v1.0/v1.1 零 `.alpha` ⇒ 走 metadata `8/128 = 0.0625`，与 comfy 头 `training_scale: "0.0625"` 逐字吻合）★ **方向很要命**：若反过来，51 个 AdaLN 模块会被放大 **8×** 而 312 个不变 ⇒「看不出错、调制被压坏」 ＋ ★★★ **v1.2 vs v1.0 逐字节账**：张量 624→1,089（+465 = 102 `lora_A/B` + 363 `.alpha`）；新增张量 **159,560,406 B**（lora 159,559,680 + alpha 726）+ header **+53,088**（81,768→134,856）= **159,613,494** = 文件体积差，**逐字节相等**；**624 个共有张量 `data_offsets` 长度差 = 0** 却**内容全换**——`transformer_blocks.10.attn.to_q.lora_A`（`[128,5376]`，1,376,256 B）全量比对：逐位同率 **0.104%**、符号相关 **−0.0023**、均值 1.51e−5→5.02e−6、RMS 0.00777→0.00790、**差 RMS 0.0111 = 原 RMS 的 1.43×** ⇒ **「同构」必须分三层（名字 / 形状 / 数值），v1.0→v1.2 只有前两层，是重训不是续写** ＋ ★★ **sfumato NVFP4 三件 12-03T11:53 重推、件确实换了**：**12,830,127,120 / 12,838,952,920 / 12,827,374,648 B**（旧 12,531,886,680）⇒ **K432「未重导、只改名」只对 12-02 版成立**；ref2va 头 195,760 B / **1,532 张量 / 50 块 / 全 `model.diffusion_model.` 前缀**（旧 INT4 裸 `blocks.`）/ 每量化线性 **7 键**（`weight U8` + `weight_scale F8_E4M3` + `weight_scale_2 F32[1]` + **`smooth_scale BF16[K]`** + **`lora_down BF16[32,K]`** + **`lora_up BF16[N,32]`**），`qkv [21504,2688]/[21504,336]` ⇒ 5376/336 = **16**（group 16 第 3 源）；`__metadata__` 11 键含 `block_size=16` / `scale_dtype=F8_E4M3` / `hadamard=none` / `svd_rank=32` / `cache_tag=h3_nvfp4_hsvd_r32_v3|…|v4|…` / `weight_scale_search=awq_4over6`；**`adaln_t_table F32[1025,8]` 与 `adaln_proj.linear.weight BF16[96768,8]`（`.bias F16`）并存** ⇒ **8 宽曲线 + 完整 AdaLN 双份**，本机 8 宽闸能过、只剩 `smooth_scale`+`lora_*` 两道不认 ⇒ **丢两个分量（比 K434 丢一个更差）** ＋ ★ **上游 21.6 h 零 H3 提交**：`pushed_at 12-03T03:46:49Z` / `commits[0]` **`fa556eb8`**（12-03T02:55:06Z，828 行 / 17 文件）但**全文 `grep -i h3` = 0**（内容 = GGUF mmproj 随 fetch 一起下 + `mmproj_served_bytes()` 计划期记账 + GGUF 塔图片界改 4,096–25,165,824 px + DeepSeek-V4.1-Flash `mtp.*` 草稿头 7.9 GB）⇒ **H3 最后变动仍是 `493bea89`（12-02T16:42，33.8 h）**，**新口径：`commits[0].sha` 变了 ≠ H3 变了** ＋ issue 14 条 `updated_at` 与第 58 轮逐字同 ⇒ **第 26 日**；open PR **0**；release **v0.1.110**（11-01）⇒ **34 天** ＋ ★ 中文社区由「301/302 重定向」变「**412 / 403** 风控」（掘金 200）⇒ **拒匿名 API 而非站点挂了**（第 6 次漂移） ＋ ★★★ **本轮最贵的坑是我自己**：第一版把 `80 41` 按 `0x8041` 解成 **−1.0**，写了一整节「51 个 AdaLN 模块 alpha = −1、mul = −1/16、LoRA 反向叠加」，**四个样本互相印证、格式完全自洽**（`0x8041` 作为 bf16 确实等于 −1.0），靠「bf16 小端应取 `struct.unpack('<H', raw)` 再 `<<16`」的复核才抓住 ⇒ **「能解出自洽的负数」不是正确性信号；字节序错会让所有样本同向错** ＋ ★ **sd.cpp `#2500` 单行权重按元素数不量化**（`nelements()==ne[0]`），本机 1-D 本就不量化但**无「2-D 且 N==1」等价保护**）** | ✅ **完成（00:30 槽准时触发，守卫 R=58→59；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 13 类源（约 35 min）：vpipe 四 API + `fa556eb8` 全文件清单与全文关键词统计 + ModelScope 31 件 + **v1.2/v1.0 两头（81,768→134,856 B）** + **4 个 alpha 原始 2 字节** + **2 段 1,376,256 B 内容切片** + comfy v1.2/v1.0/v1.1 三头 + **sfumato NVFP4/INT4 两头（195,760 / 146,368 B）+ 三件体积** + sd.cpp ×3 detail + ComfyUI commits + HF 镜像新仓 15 条 + 通路 5 域名 + 本机源码 6 处行号回核。**增量 7 条 K454–K460**。**实验**：无（P120 连续五轮搁置）。**新增 P134/P135/P136**。详见报告第 **18.59** 节 |
| **第 58 轮 · 2026-12-03 06:30 夜间知识同步（★★★ **H3 上第一份权威 NVFP4 规范**——`AXERA-TECH/MiniMax-H3-Image-AX8860`（12-02T11:57，419 文件 / 49 dl）的 `config/format.md`（1,721 B）把容器、位序、scale 语义、反量化式全部写死：`payload U8[R,C/2]`（**低半字节 = 较小列号**）/ `scale U8[R,C/16]`（**E4M3 的位模式**）/ `scale2 F32[1]` / `value = E2M1 × E4M3 × scale2[0]` ⇒ **此前 K432/K433/K435 靠件头反推的一切第一次有外部口径** ＋ ★★★ **规范立刻纠正了我们两处算错**：`qkv.scale [21504,336]` ÷ `qkv.payload [21504,2688]` 得 8 是**把 `K/2` 当成了 `K`**，正确 `K = 2×2688 = 5376`、`5376/336 = 16` ⇒ **K419/K435 的「每 8 字节一块」作废，K435 的「三家 group = 256 / 8 / 无」改为 256 / 16 / 无**（`out 3584×2/16 = 448`、`fc2 7168×2/16 = 896` 三条独立复算同口径）＋ ★★★ **第 8 种 AdaLN 形态，且是唯一「按层」的**：`blocks BF16 [6, 50, 6, 3, 5376]`（`__metadata__.blocks_shape` 自述 `[step, layer, 6 modulation, 3 shift sections, 5376]`）+ `final_shift/scale [6,1,5376]` + `timestep F32[6,1]` + `temb_fp32 [6,1,2688]` + `adaln_input [6,1,2688]`，`adaln_edit` 恰 2×（116,573,816 B），体积核 6×50×6×3×5376×2 = 58,060,800 ≈ 实测 58,287,288；而**本机 `:691-693` 全是 2 维表**（`adaln_t_table` / `time_embedder.proj_out`）⇒ 这类件落到「cannot read the H3 dimensions off it」（**通用维度错，非具名拒**）＋ ★★ **NPU 的 46 档分档表被外部写清**：`512–4608` 步/粒 256、`5632–16896` 步/粒 1024、`16640` 单独粒 256、编辑 `2560–10240` 步 512 / `11264–20480` 步 1024；判据 `padded − granule < used ≤ padded`、`sequence_bounds = [0, used, padded]`；图像 **32 的倍数 / ≥256 / ≤16,777,216 px**、`text_token_limit 256`；ViT **27 层 / hidden 1152 / patch 16 / 2×2 merge 5120**；VAE **2D ViT 24 层 / 24 latent 通道 / 16× 下采样 / 256 px 分块 / tile_tokens 261**；性能 512² **2.7 s** / 2048² **27.4 s** / 4096² **167.4 s**、常驻 NPU **30.8 GiB** ⇒ **`proj_in.weight [5376,96]` 而 96 = 24×1×2×2，24 通道被权重形状独立印证**；本机 `grep sequence_bounds|tier_rule` = **0** ⇒ **NPU 运行时形态，不是 H3 能力，不可移植**（与 K437 的 `model-block-NN` 按块切文件是两件事） ＋ ★★ **`payload/scale/scale2` 是第 5 种 NVFP4 命名族 + 第 4 种量化声明方式**：与本机 `.weight/.weight_scale/.weight_scale_2/.pre_quant_scale` **全不重合**；TE 层用 `attention.w_q/w_k/w_v/w_o` + `w_scale_q` + `w_zeropoint_q` + `input_permutation I32[1]`，声明走 **`__metadata__` 的 `fp4: "[...]"` / `fp8: "[...]"` 两个 JSON 列表**（非 `_quantization_metadata`、非 `comfy_quant`、非 `__metadata__.format`）；且 `scale` 是 **U8** 而 `fp8-layout.cc:245` 硬要求 `F8_E4M3` ⇒ **键名 / 白名单 / dtype 三重不认**，与 INT4 的 `q_weight` 同一条路（`DiT load failed`，**错误信息指错因**，第 5 例）＋ ★ **但管线闸会通过**：`_class_name = MiniMaxH3ImagePipeline`（本机 `minimax-h3-image.h:57` 逐字同）、`_minimax_h3.partition = "image"`、`pdd_fused_heads` 齐全、`pdd_config.json` 六档 sigma **逐值同本机 `kScheduleFile` 校验口径** ⇒ **「闸过了、权重是外星件」第一次显形** ＋ ★ **前一条 18.58 的三块已被 diff 逐项复核**（`taew2` 11 处 / `checkpoint_id` 22 处 / `image-pictures.h` 3,385 B 86 行 / `generate-image-stage.h` 53,691 B / `MAGI2.md` 25,839 B 全部对得上） ＋ ★ **上游零新提交**（`pushed_at` `12-02T17:08:23Z` / HEAD `493bea89` / committer `12-02T16:42:47Z`）⇒ **13.7 h**；issue 侧 **第 25 日**（`updated:>2026-11-17` 总数 **0**）；release v0.1.110 **落后 33 天** ＋ ★ **通路**：`huggingface.co` 直连 000（第 3 日）、B站 200→**301**、知乎 200→**302**（**重定向非不可达**，第 5 次漂移）** | ✅ **完成（06:30 槽首次会话在写完 18.58 与技能包后中断、未推进轮次；`-r2` 续做并闭环，守卫 R=58；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 25 类源（约 35 min）：vpipe 四项 API + **`493bea89` 整 diff 1,414,603 B** + `image-pictures.h` / `generate-image-stage.h` / `MAGI2.md` 三件逐字复核 + **`AXERA-TECH/MiniMax-H3-Image-AX8860` 的 `config/format.md` + `block_manifest.json` + `shared_manifest.json` + `shapes.json` + `adaln` 头 + TE layer 头** + video 仓 722 文件 + sd.cpp / ComfyUI / LightX2V commits + ModelScope 31 件 + HF 镜像排序 12 条 + GitHub 仓搜索 130 条 + 三文档站 + 两社区 + 本机源码 20 余处行号回核。**增量 8 条 K439–K446**（前 4 条为前半段）。**实验**：无（P120 连续四轮搁置）。**新增 P131/P132/P133**。详见报告第 **18.58** 节 |
| **第 57 轮 · 2026-12-03 04:30 夜间知识同步（★★★ **第 8 类失败位「静默丢一个向量」**：H3 上第一次出现「结构合法、语义被静默丢」的件——**`sfumato-ai/MiniMax-H3-NVFP4`（新仓，3 × 12.53 GB，12-02T16:40 建 / 19:42 重推）** 用 ModelOpt 的 `weight U8[N,K/2]` + `weight_scale F8_E4M3[N,K/16]` + `weight_scale_2 F32[1]` 命名，**恰好落进本机 `resolve_nvfp4_` 的非 comfy 分支**（`want = N*K/16` 与件逐层**精确相等**：`qkv [21504,2688]`/`[21504,336]` ⇒ 336×16=5376；`hadamard=none` 不 swizzle）⇒ **200 层全部进 `Weight{kNVFP4}`、加载成功**；但 **`smooth_scale`（BF16 [K]，200 层各一）不在 `is_aux_name` 白名单** ⇒ **不报错、不参与** ⇒ **出片错值**。★ **两档二进制结论相反**：源码 `build/libvpipe.0.1.dylib` 的 `strings` 里 `nvfp4_dequant` 命中 **3 处** ⇒ 静默错值；安装版 App 二进制 **0 处** ⇒ 一律 `has no NVFP4 widening kernel` 拒。⇒ **「本机能不能读」必须带二进制限定 + 区分「拒/静默错」**，这是「未知编码一律 fail-loud」的**首个实质反例** ＋ ★★★ **`smooth_scale` 方向由 tela 源码钉死**：标定侧 `w_smooth = w·s`、推理侧 `xs = x / s`、`inv_smooth = 1/s` ⇒ 与 `pre_quant_scale` **互为倒数**；而本机 NVFP4 内核的槽是 **`v0 *= pq[k]`（乘）** ⇒ **按名字直译会把修正量平方一次** ＋ ★★ **INT4 件（`h3_svdquant_w4a4_v1`，3 × 11.78 GB，与 K382 逐字节同 ⇒ 未重导只是改名 + 补 `calibration/`）反而安全**：主键叫 `q_weight`、**件内无 `<layer>.weight`** ⇒ `load_block_` 判空 ⇒ `DiT load failed`（fail-loud，但**错误信息指错因**，第 4 例） ＋ ★★ **第 4 种 SVDQuant 四元组拼法**（sfumato `q_weight`/`w_scale`/`smooth_scale`/`lora_*` 组 = 256 权重列；AX8860 `payload`/`scale`/`scale2` 组 = 8 字节；`convrot_w4a4` 单 weight 无组）⇒ **「按 group_size 反推 scale 形状」三家至少错一家** ＋ ★★★ **判活口径再分叉**：上游本槽**零新提交**（`pushed_at` `2026-12-02T17:08:23Z` 与 `sha 493bea89` 与上轮**逐字同**、committer `12-02T16:42:47Z`）⇒ **距末次 commit 11.7 h（夜间空档，非静默）**，而 **issue 侧第 25 日**零动作 ⇒ **代码侧小时数 / issue 侧天数必须分开记** ＋ ★★ **MLX 三仓 gated 第三档再现**（`api` 可列 173 件 / 22.85 GB，`resolve` 全 401；且**「四仓」是上轮计数错误 ⇒ 更正为 3 仓**）＋ ★ **H3 LoRA 进入 kohya 全字段自述**（`Eth8` 624 张量、`alpha` 为 0-d、`alpha==rank=128` ⇒ mul = 1.0，本机两处都认）**）** | ✅ **完成（04:30 槽准时触发，守卫 R=56；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 15 类源（约 20 min）：vpipe 四项 API（**判活三读齐**）+ 14 条 open issue 逐条 + sd.cpp commits×8 + ComfyUI commits×10 + **两仓逐层 tree 与逐张量头**（INT4 140,610 B / 1332，NVFP4 144,080 B / 1132）+ **tela `svdquant_calibrate.py` 638 行** + `Eth8` LoRA 头 + HF 新仓排序 25 条 + GitHub 仓搜索 126 条 + ModelScope + **官方文档站三域名（全 000，首次）** + 中文社区 + 本机源码 14 处行号回核 + **`strings` 比对两档二进制**。**增量 7 条 K432–K438**。**实验**：无（K433/K434 的判据部分**零下载即可判定**，复现需 12.5 GB ⇒ P125）。**新增 P124/P125/P126**，**升级 P105**。详见报告第 **18.57** 节 |
| **第 56 轮 · 2026-12-03 02:30 夜间知识同步（★★★ **「上游静默」被推翻**：`493bea89`（**136 文件 / +25,710/−1,350**，author 12-02T08:53 / **committer 12-02T16:42**）在第 55 轮（00:30）检索时**已落库 8 小时**却被记成「第 23 日静默」⇒ **真实静默 6 天** ⇒ **判活必须读 `committer.date`，且「`pushed_at` 未变」本身要重核**；另 **HF org 是 `MiniMaxAI`、GitHub org 是 `MiniMax-AI`（互相 404）** ⇒ K406 半回退 ＋ ★★★ **H3 分片 TP 首纳「一字节码」**：`kE4M3/kE5M2/kI8` + `gc==0 && !i8x` 按 dense 字节切行、列按 `f8_rot` 组边切，W4A8/NVFP4/`i8x` 仍按名拒，`tp_held_bytes` 同步记账——**本机 `:1351-1352` 仍 `dense/affine only` 一律拒，而 `Linear` 的 `f8/f8_rot/f8_per_row/codes` 字段早已存在** ⇒ 「字段在、切分路径缺」 ＋ ★★★ **TP 求和从「GPU 等事件」改「CPU `wait_done`」**，起因**两台 Mac 慢链路双端 `GPU Timeout`、step 0 即炸、之后每块 buffer 全 "Ignored"**；改后 **832×480×73 热去噪 29.8–29.9 s 两态同、片子逐位同**；配套 `TpEnd` 判据改 `!finished \|\| pending()`、`forward()` 入口加 `failed()` 前置拒、新增 `VPIPE_H3_TP_LATE_PREFETCH` ⇒ **本机 `:12629` 正是旧 `encode_wait`，`grep wait_done` = 0** ＋ ★★★ **H3 分区拆 pieces 三条 catalog 记录**（`H3-FL2VA-DiT`/`H3-Ref2VA-DiT`/`H3-VAE`，共享件只下一份；实测 `transformer` 66.28 GB ×2、`text_encoder` 66.73 GB、**两分区 TE 14 个 LFS oid 全同**）——**本机不可照抄**，因为 `stages/model-remove-stage.cc:193` 仍是 **`fs::remove_all`** ＋ ★★ **`model-remove` 改「只删本记录 pin 的 files」**（新增 `record_repo_dir{dir,named}` + `record_files_` + `held_` + `fs::equivalent` 跳同 inode；`model-fetch` 的 `local_subdir` 从一层 `parent_path` 改成 `record_repo_dir`）⇒ **本机 FL2VA/Ref2VA 已共 `local_dir`，删一条即删另一条权重（现存缺陷）** ＋ ★★ **`model-quantize` in-place 截断写**（`write_file_` 改 tmp+rename、`copy_sidecars_` 先 remove 再 copy、dense 输出写 `_vpipe_dense`）⇒ **本机 `ios::trunc`（:148-155）与 `create_hard_link`（stage:441）同时存在 ⇒ 重跑到同一输出目录必改坏源** ＋ ★★ **TE 6-bit 打包实算 = 3 字节 4 code**（`w6a8_g16`：`weight I8[5120,19200]`、`s_rel[5120,1600]` ⇒ K=25,600、`19200×8/25600=6.0`；`w4a8_g16` 为 `[5120,12800]` ⇒ 每字节 2 code），**本机形状与拼写都认，但 TE 入口不走 `fp8::Layout`** ⇒ 仍卡 `MetalQwenModel` 的 `{4,8}` ＋ ★★ **MoE 件 `__metadata__.base_file`**（9 键自述含 `base_file`/`base_format`/`h3_moe: shared_e8t1`）⇒ 本机 `grep base_file` = 0 ⇒ 将来装配也**不校验基座配对**（「配错」是「丢弃」之后第 2 种静默）＋ ★ **第 11 类容器 PyTorch `.bin`**（`mcuo` 34.05 GB）＋ ★ **`DenoMix` 129,846 dl 是可读 int8 ConvRot 件**）** | ✅ **完成（02:30 槽准时触发，守卫 R=56；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 12 类源（约 45 min）：vpipe API 四项 + **`493bea89` 全文 diff（1,414,603 B / 33,041 行 / 136 文件）逐 hunk** + sd.cpp commits×12/PR×5 + ComfyUI commits×15（**需 `curl -L`，308→`repositories/589831718`**）+ HF 镜像 `author=`/逐层 tree + 新仓排序 25 条 + TE 三件头与逐层 `comfy_quant` + Winnougan/DenoMix 头 + tela releases + GitHub 仓搜索 + ModelScope + 中文社区 + 本机源码 12 处行号回核。**增量 10 条 K422–K431**。**实验**：无（P120 候选零下载≈10 min 但会污染输出目录，登记下轮）。**新增 P119–P123**。详见报告第 **18.56** 节 |
| **第 55 轮 · 2026-12-03 00:30 夜间知识同步（★★★ 第 10 个量化家族 **`convrot_w4a4`** 坐实——sd.cpp #2344 白名单只三项 `int8_tensorwise`/`convrot_w4a4`/`asym_w4a8_int8`，且本轮**首次在真实件里观察到**（`ariaotp` Flux2-Klein-9B：`_quantization_metadata` 逐层 96 条全 `convrot_w4a4`，I8 nibble 打包 `[4096,2048]` vs BF16 对照 `[4096,4096]`，每行单标量 scale）而本机 `format_named_()`（`fp8-layout.cc:127-135`）5 项白名单无此名 ⇒ 按名拒（fail-loud）＋ ★★★ **纠错**：第 55 轮前半程把 AMD 件的 format 记成 `convrot_w4a4`，**实读是 `fused_w6a8_rdna4`**（DiT）/ `asym_w4a8_int8_g32_awqg16_convrot256_awqfolded`（文本编码器）⇒ 两者都按名拒，不是一个进 resolver ＋ ★★★ **AX8860 把 Ref2V 单列一套 DiT**（`MiniMax-H3-Ref2V-AX8860/` 独立目录独立权重）且 ref2video 短边也是 **768** ⇒ 「社区 768 不能与本机 Ref2VA 2048 对账」从 2 源变 3 源；其 `block00` 给出第三种命名 `qkv.payload/scale/scale2` + `scale` U8 每 8 字节一块 + `adaln_w [96768,8]` 六路×8 列（本机七形态所无）＋ ★★ `sfumato-ai/tela` 是独立 C++20/CUDA 引擎，「format 名 `tela_w4a4_v1` ≠ CLI 档名 `w4a8`」＋ ★★ `ibyteohdear/...-LightX8-hybrid-Fused` 自带 diffusers 源码 + `.pyc`＝第 5 种件形态（权重+代码捆绑）＋ ★ 上游第 23 日静默）** | ⚠️ **完成但静默判定有误（见第 56 轮 K422 更正）** | 检索 12 类源。**增量 9 条**：**K409** `convrot_w4a4` 三类格式名白名单；**K410**（**含更正**）AMD 走 `w6a8`/`asym_w4a8` 与 `nvfp4` 平行；**K411** `short_edge` 分区默认 2048/768；**K412** MLX 移植 M3 Ultra 横表；**K413** 纠正 K189 tap 末位 36；**K414** sd.cpp #2315 expert-choice 三算子；**K415** LightX2V `cpu_weight_store`；**K416** Context-IR system prompt fixture；**K417** 上游第 23 日静默（**→ 第 56 轮推翻，实为 6 日**）；**复核新增 K418–K421**。**实验**：无。详见报告第 **18.65** 节 |
| **第 55 轮 · 2026-12-03 00:30 夜间知识同步（★★★ 第 10 个量化家族 **`convrot_w4a4`** 坐实——sd.cpp #2344 白名单只三项 `int8_tensorwise`/`convrot_w4a4`/`asym_w4a8_int8`，且本轮**首次在真实件里观察到**（`ariaotp` Flux2-Klein-9B：`_quantization_metadata` 逐层 96 条全 `convrot_w4a4`，I8 nibble 打包 `[4096,2048]` vs BF16 对照 `[4096,4096]`，每行单标量 scale）而本机 `format_named_()`（`fp8-layout.cc:127-135`）5 项白名单无此名 ⇒ 按名拒（fail-loud）＋ ★★★ **纠错**：第 55 轮前半程把 AMD 件的 format 记成 `convrot_w4a4`，**实读是 `fused_w6a8_rdna4`**（DiT）/ `asym_w4a8_int8_g32_awqg16_convrot256_awqfolded`（文本编码器）⇒ 两者都按名拒，不是一个进 resolver ＋ ★★★ **AX8860 把 Ref2V 单列一套 DiT**（`MiniMax-H3-Ref2V-AX8860/` 独立目录独立权重）且 ref2video 短边也是 **768** ⇒ 「社区 768 不能与本机 Ref2VA 2048 对账」从 2 源变 3 源；其 `block00` 给出第三种命名 `qkv.payload/scale/scale2` + `scale` U8 每 8 字节一块 + `adaln_w [96768,8]` 六路×8 列（本机七形态所无）＋ ★★ `sfumato-ai/tela` 是独立 C++20/CUDA 引擎，「format 名 `tela_w4a4_v1` ≠ CLI 档名 `w4a8`」＋ ★★ `ibyteohdear/...-LightX8-hybrid-Fused` 自带 diffusers 源码 + `.pyc`＝第 5 种件形态（权重+代码捆绑）＋ ★ 上游第 23 日静默）** | ✅ **完成（00:30 槽触发，守卫 R=54；复核型轮次，无实验）** | 检索 12 类源（vpipe API 四项 + sd.cpp commits/PR 2344·2315·2357·2488 + ComfyUI + AX8860 双仓 README/头/配置四件 + Roland 两件头 + tela 仓 + sfumato INT4 头 + Shiftedx 四仓 + HF 镜像排序 + ModelScope + 官方仓 + 本机源码行号回核）。**增量 9 条**：**K409** `convrot_w4a4` 三类格式名白名单；**K410**（**含更正**）AMD 走 `w6a8`/`asym_w4a8` 与 `nvfp4` 平行；**K411** `short_edge` 分区默认 2048/768；**K412** MLX 移植 M3 Ultra 横表；**K413** 纠正 K189 tap 末位 36；**K414** sd.cpp #2315 expert-choice 三算子；**K415** LightX2V `cpu_weight_store`；**K416** Context-IR system prompt fixture；**K417** 上游第 23 日静默；**复核新增 K418–K421**（convrot_w4a4 真实件 / AX8860 Ref2V 独立 DiT / tela 引擎档名分层 / diffusers 源码捆绑件）。**实验**：无。详见报告第 **18.65** 节 |
| **第 54 轮 · 2026-12-02 06:30 夜间知识同步（★★★ AI Pod 发布是**一套可移植的工程口径**——Duo 公开 **31 档无损加速候选矩阵**（98.42 → 41.40 s，−9.9%，`pixel_audio_exact` 全 True + SHA256 逐位一致）＋ ★★★ sd.cpp **#2357（2D-conv latent upscaler，open 未合）**给的是**判别判据**（`resizer.conv_in.weight` 4 维 ⇒ 2D / 5 维 ⇒ 3D），而本机自检硬要求 5 维 ⇒ 同族 2D 件会被误判为「不是 H3 latent upscaler」＋ ★★ AIPod H3-Image 单仓是**官方不可变布局的原始自述**（`_minimax_h3.partition = "image"` + `pdd_config.json` 与 K392 件内 pdd 网格**逐字同值**）＋ ★★ MiniMax 官方仓 **canonical 前缀修正：`MiniMaxAI/` 全部 404，正确是 `MiniMax-AI/`** ＋ ★★ ComfyUI 同日 6 条 Partner Node 里**只有 #18102 一条 H3** ＋ ★ 上游第 22 日静默）** | ✅ **完成（06:30 槽准时触发，守卫 R=54；无实验，仅知识同步；K403-K408，P110）** | 检索 11 类源（vpipe API 四项 + sd.cpp PR/commits + ComfyUI + AIPod 双仓全文 + HF 镜像排序 + ModelScope + LightX2V + 官方仓 + 文档站）。**增量**：① **K403** Duo 的 **31 档无损加速矩阵**（含冷启口径三档）；② **K404** sd.cpp **#2357** 的 **2D/3D upscaler 判别判据**（本机自检为单形态断言）；③ **K405** AIPod H3-Image 的**官方布局自述**与 `pdd_config.json` 同值；④ **K406** **官方 canonical 前缀 `MiniMax-AI/`**（`MiniMaxAI/` 404）；⑤ **K407** ComfyUI H3 Partner Node 维持**单点**；⑥ **K408** 上游第 22 日静默。**实验**：无。详见报告第 **18.64** 节 |
| **第 53 轮 · 2026-12-02 04:30 夜间知识同步（★★★ sd.cpp #2476 性能实测首记 + 纠正 K395 窗口遗漏（K387 已记结构） ＋ canonical sd.cpp 仓＝`leejet/`（`comfyorg/` 404） ＋ ComfyUI Partner Node 出现 H3 专属节点（#18102 Fabric H3） ＋ `DeepBeepMeep/MiniMax-H3` 单仓收全 H3 家族 + NVFP4 第 2 件 ＋ `linkqpsfa` 全 401 第三档 gated ＋ 上游第 21 日静默）** | ✅ **完成（04:30 槽准时触发，守卫 R=53；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 12 源（约 20 min）。**7 条新增知识 K396–K402**。**★★★ K396 纠正 K395 的窗口遗漏（与 K387 不冲突）**：sd.cpp **#2476**（merged 12-01T15:17Z，19 文件 +1,206/−200）是 H3 video VAE 大优化（frame-norm / pad / swiglu 三算子内核化，CUDA `swiglu_f16.cu` 230 行 + Vulkan 4 shader，`minimax_h3_vae.hpp` +114/−129），RTX 4090 实测 Encoder **17.08→13.15 s（−23.0%）**、Decoder FFN **0.880→0.670 s/chunk（−23.9%）**。第 51 轮 **K387 已记其文件结构**，但第 52 轮 **K395 复述「14:32 之后」窗口时漏列 #2476**，与 K387 自相矛盾 ⇒ **「上游某时刻之后无 H3 动作」必须拉全窗口内 merged PR，且与同仓历史条目交叉核对，不能只取 commits 末尾几条**。**★★★ K397 纠正第 52 轮「ComfyUI Partner Node H3 无关」**：**#18102 `[Partner Nodes] feat(VEED): add Fabric H3 node`**（merged 12-01T20:07Z，2 文件，需 pricing 更新）⇒ H3 进入 ComfyUI **付费**节点目录。**★★ K398 NVFP4 家族第 2 件**：`DeepBeepMeep/MiniMax-H3:FastH3-Omni-NVFP4-QAD-pruned_rank8_nvfp4.safetensors` = **13,785,188,410 B**（12-01T19:44Z，仓 1,790,925 dl），与 K234 同族；本机**源码认、已装 dylib 无 `nvfp4_dequant`** ⇒ 结构可解析、运行判死。**★★ K399 `DeepBeepMeep/MiniMax-H3` 是「WanGP 全家桶」单仓**：43 文件收全 H3 家族（FastH3-Omni / FL2VA / Ref2VA / Fun-Control-Union-2.0 / **`P-H3-Image-Qwen3-VL-4B` 换编码器 4B 档** / Qwen3-VL-32B layer50 / 双 VAE），`diffusion-single-file` 标签。**★★ K400 canonical sd.cpp 仓**：`comfyorg/stable-diffusion.cpp` 已 **404**，canonical 为 **`leejet/stable-diffusion.cpp`**（8,174★，pushed 12-01T19:44Z）⇒ 引用须固定 `leejet/`。**★★ K401 gated 第三档**：`linkqpsfa/minimax-h3-video-extra-weights`（12-01T12:25Z）`api/models` 可列 11 文件，但 **`README.md` 与 `resolve` 一律 401** ⇒ 与「README 200/权重 403」「api 可列/resolve 全拒」并列第三档；内容指向 NSFW/角色 LoRA + int8 convrot 合并件，**结构不可知**。**★ K402 上游第 21 日静默**：vpipe `pushed_at` 仍 11-26 / HEAD `41a694a2` / release v0.1.110 落后 31 天 / open issue 14 逐条不变 / PR 0；`updated_at` 走到 12-01T12:07（纯 star）；ModelScope Turbo 仍 31 项 / 26 safetensors；`ModelTC/Minimax-H3-Turbo` 自 08-27 无提交；**`tgo-app-dev.github.io/vpipe` 文档站 404**（文档只在仓内 `docs/`）。技能参考 `h3-ecosystem-map.md`（+4,924 B）与 `quantization.md`（+994 B）双副本同步。详见报告 **18.63** 节 |
| **第 52 轮 · 2026-12-02 02:30 夜间知识同步（H3 生态首个「块级覆盖件」：`blocks.15-34` + `mlp.router/shared/experts.N`，本机 MLP 只绑 `mlp.fc1/fc2` 且无未消费张量报告 ⇒ 拼上去会静默丢弃 20 块 MoE 权重 ＋ ★★★ 第 7 类失败位的第二个子形态：同仓 `image-int4` 件 `__metadata__.config` 键存在但 schema 是 pdd 网格 ⇒ 报 `not a minimax_h3 checkpoint (image_model=)`，与另两件的 `cannot parse` 是两条路径 ＋ ★★ 伴随 manifest 与件内 metadata 不同步（`self_contained` 两有一无）⇒ manifest 不能当件的代理 ＋ ★★ `comfy_quant` U8[72] 载荷 `int8_tensorwise+convrot` 是本机读的格式（对照 K384 `comfy_attention` 不读）＋ ★ 上游第 20 日静默）** | ✅ **完成（02:30 槽准时触发，守卫 R=52；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 12 源（18 min），**5 条新增知识 K391–K395**。**★★★ K391「块级覆盖件」是第 5 种件形态**：`Winnougan/MiniMax-H3-MoE-Experts`（12-01，1,618 dl）**16,861,190,232 B / 1100 张量 / 全在 `blocks.15-34`**（无 `condition_proj`/`video_patch_proj`/`adaln_t_table`/`final_layer`，`blocks.0` **不存在**），每块 55 键 = `mlp.router.weight F32[8,5376]` + `mlp.shared.fc1/fc2` + `mlp.experts.{0..7}.fc1/fc2`；本机三处断点：① `count("blocks.")` 靠 `norm1.weight` 计 ⇒ **0**、`dim("condition_proj.weight")` ⇒ **-1** ⇒ `fail("cannot read the H3 dimensions off it")`；② **全仓 `grep router` / `grep shared_expert` = 0**，MLP 只绑 `mlp.fc1/fc2`（`:2834-2835`、`:4868-4869`）；③ **本机无未消费张量报告**（`grep unconsumed` = 0）⇒ 若把覆盖件拼进稠密模型，`mlp.router/shared/experts.*` **全不绑定也不报错**，产出稠密 FFN 的产物。作者 README 自述「cannot be used by loading it in Load Diffusion Model. Use the Apply node」。**★★★ K392 第 7 类失败位拆成 a/b 两个子形态**：同仓 `image-int4` 件的 `__metadata__.config` **键存在**，值 `{"transformer": {"pdd_steps": 6, "pdd_sigmas": [1.0, 0.9675236940383911, 0.8875485062599182, 0.75, 0.5327739119529724, 0.23200887441635132, 0.0]}}`（146 B）⇒ `is_component` true ⇒ 进 comfy 分支 ⇒ `contains("transformer")` true ⇒ **`image_model` 缺失** ⇒ `fail("not a minimax_h3 checkpoint (image_model=)")`（`transformer.cc:615-628`）——**与另两件的 `cannot parse` 是同根因的两条路径**，错误信息第三次指向错误原因；该网格与本机 `minimax-h3-image.h:93-101` 默认 `Manifest::sigmas` **逐位相同**，即「把已有默认值外化成声明」，非新能力。**★★ K393 伴随 manifest 不能当件的代理**：`calibration/manifest.json`（19,914 B，`schema sfumato_minimax_h3_int4_manifest_v1`）vs 件内 metadata 三处不一致——`self_contained` 三件都写 `True` 而件内 **ref2va `"true"` / fl2va 键不存在 / image `"true"`**；`method.name` 三件同一串（`RMS SmoothQuant + Full-Hessian Coupled HSVDQuant + Hadamard-Domain GPT`）而 `format` 两种字符串；`clip_w` ref2va 填常数 **`0.9`**、另两件填算法名 **`gptq_opt`**（读侧不能 `stod()` 硬转）。**★★ K394 `comfy_quant` U8[72] 载荷** `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}` **本机读得懂**（`fp8-layout.cc:131` → `kI8`；`transformer.cc:951` 已 `scan(int8=true)`）⇒ 修正 K384「U8 JSON 一律不读」为**按键名分世界**。**★ K395 上游第 20 日静默**（star 282 / HEAD `41a694a2` / release v0.1.110 落后 31 天 / PR 0 / issue 逐条不变；sd.cpp 12-01 的 #2477–#2480 四条均不碰 H3 布局与 VAE，其中 #2480 是 DGL 媒体 I/O 统一、`media_io.cpp` −1508 行、C API 签名从 `sd_dgl_tensor_input_t` 改为 `sd_dgl_input_t`，属破坏性变更）。**技能包** `quantization.md`（34,271→37,750 B）+ `ecosystem-tracking.md`（22,189→26,543 B）双向同步逐字节一致。**新增 P104（覆盖件识别，约 25 行零下载）/ P105（未消费张量报告，根因修）/ P106（声明层级校验，约 10 行）**。详见报告 18.52 节。 |
| **第 51 轮 · 2026-12-02 00:30 夜间知识同步（Tela 仓一夜三件且前缀策略逐件不同 + 失败位第 7 类「声明封装位置」 + `comfy_attention.config` 37 B JSON 装进 U8 张量 + sd.cpp `frame_index` 让 Ref2VA×guides 共存而本机布局签名无入口 + LightX2V 把 H3-Image 升一等公民 + 上游第 19 日静默）** | ✅ **完成（00:30 槽准时触发，守卫 R=51；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 13 源（36 min），**8 条新增知识 K382–K390**。**★★★ K382 Tela 仓 11-29 一件 → 12-01 三件**：`ref2va` 11,773,628,456 / `fl2va` 11,776,375,210 / **`image` 11,785,306,586**（tensors 1332/1332/**1378**），manifest 逐件 sha256。**前缀逐件不同**：ref2va = `blocks.*` 1000 + `model.diffusion_model.*` 332（双前缀，K362），**fl2va 1300 全裸**（含 `audio_patch_proj` / `audio_out`），**image 1350 全裸**（`audio` 键 0）⇒「双前缀」是**件属性**不是仓属性。`format` 同仓两种字符串：`tela_w4a4_v1` ×2 / **`h3_svdquant_w4a4_v1`**（fl2va）⇒ 自由文本，连判据资格都没有。**★★★ K383 失败位第 7 类「声明封装位置」**：三件 `__metadata__` 顶层**无 `config` 键** ⇒ `comfy::is_component(p,"config")`（`comfy-checkpoint.cc:110-120`）false ⇒ 落 `config.json` 分支 ⇒ 把 safetensors 二进制当 JSON ⇒ `fail("cannot parse <path>")`（`transformer.cc:718-731`）——**比 K377 更早一层**，连模型类型都没读到。**★★★ K384 `comfy_attention.config` U8[37] 是 JSON**：50 块各一个，载荷 `[{"attention": "comfy_kitchen_int8"}]`（`8+144184+1774624` 起 37 B）；本机 `grep comfy_attention` = **0**，`comfy_kitchen` 14 命中**全在注释**。⇒ 同 dtype 异语义，比 dtype 断层更难看出。**★★★ K385 sd.cpp `frame_index` 让 Ref2VA 与 guides 共存**（PR #2463 merged 12-01T14:32Z，280 输入回归逐字节相同，5090 首帧 37.6 dB / 尾帧 30.6 dB / 错位 9.5·9.4 dB）；本机 `build_ref2va_packed_sequence`（`minimax-h3-layout.h:301-306`）**签名没有 guides 参数** ⇒ 差的是**布局能力**（P101）。**★★ K386** LightX2V 12-01 四条提交把 **H3-Image 升一等公民**（#1779 8×L40S / #1777 有损输出 / #1773 H3 序列并行）；本机 H3-Image 早已完整 ⇒ 「社区新代码 = 本机早有一等公民」第 5 例。**★★ K387** sd.cpp #2476 把 VAE 的 frame-norm / pad / swiglu 内核化（CUDA `swiglu_f16.cu` 230 行 + Vulkan 4 shader + `tiling.cpp` +44/−31），与本机 Metal 同三算子专用入口同向。**★★ K388** 6-bit 栅栏第 2 例在**文本编码器**：`ansteinhuynh/…-Quants` 六档（`w6a8_g32` 21.81 GB / GGUF Q5_K_M 19.05），本机 TE `:445-446` 只认 `{4,8}`，且注释自曝「8-bit 按 4-bit 解码返回**垃圾而非失败**」。**★ K389** `AXERA-TECH/MiniMax-H3-AX8860` = 第 4 种件形态（全 axmodel 引擎导出），`unsupported_quant()` marker 列表**无 `axmodel`**。**★ K390** 上游第 **19** 日静默（star 282 / HEAD `41a694a2` / release v0.1.110 落后 **31 天** / PR 0 / issue 逐条不变；官方三仓零提交；Turbo 31 项不变）。登记 **P101**（Ref2VA×guides 共存）/ **P102**（声明封装位置三态识别，约 30 行）/ **P103**（`unsupported_quant` 补 axmodel marker） |
| **第 50 轮 · 2026-12-01 06:30 夜间知识同步（H3 首个 6-bit MLX affine 打包件撞上本机 {4,8} 位宽栅栏 + 位宽集合三处源码钉死 + 换编码器单文件装 R+TE-LoRA+token0 + 可变时钟 Stage-2 K=3/RYS + 上游第 18 日静默）** | ✅ **完成（06:30 槽准时触发，守卫 R=50；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 15 源（约 25 min）。**★★★ K377 H3 首次出现 6-bit 打包件，本机判据位宽集合直接不含 6**：`Mrbizarro/minimax-h3-small-pack`（Phosphene，11-30，0 dl / 0 like）全仓 46 文件 **33,186,566,167 B**，其中 DiT 35 分片 **16,694,408,386 B**（MLX affine **6-bit g64** + AdaLN **8-bit**）、`text-encoder-q4` **16,033,045,440 B**、`text-adapter` 459,006,620 B、`qwen_token0_sink.npy` 20,608 B。config.json 与原生 H3 **逐字段相同**（hidden 5376 / 50 层 / 56×128 / ffn 14336 / `adaln_curve_grid 1001`）⇒ 架构没改只改数值编码。分片头（model-00001，header **3,542 B** / 35 张量 / BF16 22 + U32 8 + F32 5）：`blocks.0.attn.qkv_proj.weight U32 [21504,1008]` + `.scales BF16 [21504,84]` + `.biases BF16 [21504,84]` ⇒ **g64、6 bit、带 zero-point**；验算 1008×32/(84×64)=**6.0**、21504×(84×64)=**115,605,504 = 21504×5376**。**本机三种读法全落空**：① `bits=6` 不进 `{4,8}`（`metal-minimax-h3-transformer.cc:5671`）⇒ `_quant_bits` 停 **0**；② 强行置 >0 也会被 `linear_:1126` 的 `l.bits=(bits==8)?8:4` 与 `i8_linear_:1701-1706` 的 `bits!=4&&bits!=8 → return Linear{}` 拒或错归；③ 退化后走 `weight_→to_bf16_`，`U32` 不在 {BF16,F32,F16} ⇒ `return {}` ⇒ `load_block_` 尾部判空 ⇒ `load()` 返 `nullptr` ⇒ stage 报 `MiniMax-H3 DiT load failed`（`:4167`）。⇒ **失败位第 6 类「值编码位宽」**，与「量化族」「装配范式」都不同。**★★★ K378 位宽集合 `{4,8}` 是三处源码同时钉死**：`linear_:1126-1128`（非 8 塌成 4）、`i8_linear_:1701-1706`（`!=4 && !=8` 拒）、`model-quantize-stage.cc:103`（`bits must be 4 or 8, or 16`，`group_size` 仅 32/64）。对照 `model-catalog.cc:445-465` 明写 **LLM 侧 qwen3.8-flash 支持 experts 4/5/6/8-bit** ⇒ 位宽栅栏**按模型族**，不能外推。**★★ K379 换编码器单文件三合一**：`h3_text_adapter_gemma4_ltx25.safetensors` **459,006,620 B / 660 张量（F16 659 + F32 1）/ header 74,896 B**，metadata `method ridge_refit_ltx_gemma_r2` / `has_te_lora true` / `lora_rank 32` / `donor_layers [0,47,37,25,13]`；四张量 `scale F32[1]` + `R F16[19200,5120]` + `donor_mean[19200]` + `target_mean[5120]`，余 656 个 `te_lora.*.lora_{A,B}`（donor = Gemma-4-12B）。与 TE-PK `R [19200,5120]` **同形同宽**（同一 donors→5120 方言，只 `donor_layers` 不同）⇒ 本机 connector 六张量契约（`minimax-h3-text-encoder.cc:683-690`）第 **3** 次判不对应（K237/K299 之后）。**★★ K380 可变时钟 Stage-2 从 K=2 全步改为 K=3 两遍 + RYS 中块环**：`keep_fine_bands=3`（Band 0–2 留原生栅格，Band 3+ 走钟）、两遍 `handoff_sigma=0.65`（Pass1 σ≥0.80 用钟，Pass2 σ≤0.571 交回 stock+euler+DisableNoise）、RYS 阻尼中块环（16–32 / 20–36 重跑一次，`h=h_save+0.20*(h_loop−h_save)`）、4 个 r16 K=3 LoRA（235/284/284/284 MiB）+ 8 条被证伪假设。本机 `grep -riw rys` = **0**、`selfrefine` = **0**、`hold_map|keep_bands` = **0** ⇒ 缺四层里的三层；`refine_start_sigma` 是**换 σ 起点重跑整片**（`:690-700`），**不是块级重入**。**★ K381** 上游第 **18** 日静默逐字段零变化（HEAD `41a694a2` / star 280 / release v0.1.110 落后 30 天 / PR 0 / #59 仍 0 评论）；LightX2V 新 3 条（#1770/#1769/#1767）**均非 H3**，H3 线仍 `81ad1560`；sd.cpp 新 3 条（#2473/#2472/SYCL）**均非 H3**；Turbo 31 项 + QuantFunc 4 主件字节不变。登记 **P98**（6-bit 解码位，低）/ **P99**（判据表补第 5、6 列，零下载，中）/ **P100**（`quant_config.json` 声明源纪律，低） |
| **第 49 轮 · 2026-12-01 04:30 夜间知识同步（首个 H3 稀疏 MoE FFN 改造 + experts 件「纯局部覆盖」与本机无 overlay 装配位 + QuantFunc Flex 适配器 + TriPRISM 三路合并 + Thor 双机逐位一致 + 上游第 17 日静默）** | ✅ **完成（04:30 槽准时触发，守卫 R=49；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 12 源（约 11 min）。**★★★ K370 H3 第一次出现稀疏 MoE FFN 改造，且只换 20/50 块**：`Agnes-AI/Agnes-Video-H3-MoE`（11-20，**2,920 dl / 8 like**，tags `mixture-of-experts`+`sparse-moe`）把 FL2VA **blocks 15–34** 的 FFN 换成 token 级稀疏 MoE——**1 常开共享专家（3,072）+ 8 私有专家中 top-1（各 6,144）**，活跃 **9,216 vs 稠密 14,336（−35.7%）**，路由 `F.normalize(x) @ router.T` → **argmax，无 softmax 权重 / 无 capacity / 无负载均衡**；作者自报活跃 31.472B vs 稠密 33.123B 并**明确声明非 benchmark**。全树 grep：`Agnes`/`E8T1`/`shared_e8t1`/`h3_moe` **0 命中**；`mlp.experts` 5 个命中**全在 LLM 侧**。**★★★ K371 本机判决是「装配范式不对」而非「判据不认」**：Range 读头 123,664 B / **1100 张量**，**只有 blocks.15–34（每块 55，非块键 0）**，总 16,861,190,248 B、20 块 × 843,053,328 等长；`comfy_quant` 72 B = `{"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}` ⇒ **就是本机已认的 int8 ConvRot 族（不是第 10 族）**。而 `model-catalog.cc:2412-2425` 定性 H3 为 **"33B dense SINGLE-STREAM"**、`minimax-h3/` 下 `grep experts` = **0**、缺键走 **`fail("not in the checkpoint")`（`:1350`）** ⇒ 本机对覆盖件是 **fail-loud**，与第 48 轮 Tela「双前缀静默只读 25%」**正好互补**；**失败位新增第 5 类「装配范式」**，首查判据＝**文件里有没有 `blocks.0`**。另两个语义坑：`fc1 [12288,5376]`=2×6144（fused gate\|up）、`router.weight` 是 **F32 孤岛**（量化件里 dtype 断层＝功能位，与 K363 `lora_*`+`rank` 同类）。三能力缺口：**逐 token 分支 / 局部覆盖 / 17 GB 专家记账**；⚠️ 改 15–34 块 FFN 的 LoRA（含 Turbo）**在这 20 块上静默失效**。**★★ K372 QuantFunc 补发 Pika Flex 双适配器**：`flex_fl2av_adapter-qf-bf16` 1,956,183,544 + `flex_ref2av_adapter-qf-bf16` 1,956,183,552（落在 comfyui_bf16 档，**远离** LightX2V 的 1,383,677,808/1,543,291,302），4 个 int4 主件字节不变 ⇒ 社区在配「SVDQuant int4 + Flex 6 步」，本机从未叠测。**★★ K373 TriPRISM** 一次烘入「三路合并 + **exact rank-8 AdaLN 曲线折叠（`canonical_t1`）** + TurboFusion 8 步 + Realism 1.5」，五档 bf16 40.31 GB / int8 21.06 / w6a8_g32 16.07（2.289%）/ w4a8 12.63（7.315%）/ **h3tiny17b 17.17（42 块，删 [6,7,8,9,10,11,13,15]——与 K155 逐块一致，可升格为社区共识值，0.914%）**。**★★ K374 Thor 双机序列并行首次给出逐位一致**：`manateelazycat/MiniMax-H3-Duo-AIPod`（1,974 dl）两台 Jetson AGX Thor / 4×25 Gbps 光口，832×480/56f/20 步 = **39.14 s（采样 33.70 s）**，冷启首请求 222.66→91.62 s（补 ~7 MB 驱动缓存），**10 个验收视频像素/音频/MP4 SHA256 与单机全同** ⇒ **本机 TP 从未测这条（P97）**。**★ K375** 社区批次（DaSiWa 20.97 GB 全量蒸馏档、Qwen3VL NVFP4-AWQ 15.69 GB）；**★ K376** 上游第 **17** 日静默逐字段零变化（HEAD `41a694a2` / star 280 / release v0.1.110 落后 30 天 / PR 0 / #59 仍 0 评论）、LightX2V 与 sd.cpp 双线零 H3 增量、Turbo 26 sf + Fusion 40 文件 + QuantFunc 4 主件字节不变。登记 **P94**（MoE overlay 装配位，低）/ **P95**（SVDQuant×Flex，低，前置未过）/ **P96**（42 块件可开性，中）/ **P97**（本机 TP bit-exact，中，零下载） |
| **第 48 轮 · 2026-12-01 02:30 夜间知识同步（上游第 16 日静默逐字段零变化 + 第 9 个量化家族 Tela W4A4 单文件双前缀 + RelayVSR 原生 2× 本机早已一等公民 + 社区多阶生成式超分 vs 本机 refine 通路 + 可变时钟 hold map 缺口 + sd.cpp denoise mask 尾接续）** | ✅ **完成（02:30 槽准时触发，守卫 R=48；无实验，仅知识同步 0 下载 / 0 生成）** | 检索 16 源。**★★★ K362 本轮最贵结构发现：Tela 是第 9 个量化家族，且第一个「单文件双前缀」**——`sfumato-ai/MiniMax-H3-INT4:dit/minimax-h3-ref2va-v1.3-int4` = **11,773,628,456 B / 1332 tensors（BF16 875 + F16 251 + U8 200 + F32 6）/ header 146,368 B**，`__metadata__` = `format=tela_w4a4_v1` + `group_size=256` + `hadamard=walsh` + `rank=32` + `smooth_alpha=0.5` + `self_contained=true`；**`blocks.N.{attn,mlp}.*` 1000 张量（200 线性 × 5 键）与 `model.diffusion_model.*` 332 张量并存** ⇒ 前 8 族全是单前缀，按子树取键的 loader 会**静默只加载 25%**。**★★★ K363 `lora_down`/`lora_up` 是 HSVD 量化误差补偿（r=32），不是 LoRA 槽**——丢弃⇒静默偏差、当用户 LoRA 再乘⇒双重计数；判据＝metadata 同时有 `rank`+`hadamard`。另 `adaln_proj.weight` BF16 而 `.bias` F16 = 43 轮「AdaLN dtype 不配对」第 2 例。**★★★ K364 RelayVSR 原生 2× 本机 11-20 就已一等公民**：`docs/RELAYVSR.md` 505 行 + `model-catalog.cc:2339-2352` 独立记录 `Comfy-Org/RelayVSR-x2`（5.2 GB keyframe + 128 MB decoder）+ `relayvsr-upscale-stage.cc:58` **`scale` 配置键** ⇒ **推翻 18.3「倍率硬编码 4×」的表层表述**；三处结构差异 keyframe pixel-unshuffle 8 / decoder 第三卷积 stride 2 / 2× bicubic 残差；**精度整条流 0.58–0.83% vs 发布版 bf16 1.02–1.31%**（vpipe 更接近 fp32）。**★★ K365 成本随输出非倍数**：同输出 2×≈4×（2× 从 1080p ≈ 4× 从 540p 都出 4K，Ultra 均 ≈0.14 s/帧），同输入 2× 约 4× 的 1/4；4K 要 32 GB Mac、16 GB 只能 320×180/378×252；上游 H100 243 帧 5.348 s = 45.44 FPS。**★★ K366 社区多阶生成式超分（294/296，均未推理仅导出 JSON）与本机不可直接换算**：社区 = 8 步 shift6/3 → **RTX 像素 ×1.5** → 4 步 **denoise 0.65** shift12/3；本机 = `init_latent`（`generate-video-stage.cc:684`，按 latent 自身几何重注噪）+ `refine_start_sigma`（(0,1]，默认 -1 ⇒ 3 步 0.909375/0.857/0.667、2 步 0.7/0.494）+ `refine_shift` 6 + `latent-upscale`；**σ 与 denoise 非线性**，`1−0.65=0.35` 只是起点猜值。模板自带「×1.5 标题 vs 2.0 widget」「8步/0.30 标题 vs 4步/0.65 widget」⇒ 读 widget 不读标题。**★★ K367 可变时钟 hold map = 「字节可读、语义不可跑」第 2 例**：`MATLOWAI/…Variable-Clock` 把 per-latent span 烘进 RoPE（5/3 单位/真实帧，17k+5 帧）；本机 `grep hold_map|motion_clock` **全树 0** ⇒ 加载成功出片正常但 LoRA 不生效（补全 K224「可读≠可评估」）。**★★ K368 sd.cpp AV continuation 走「第三种尾接续」**：#2440 **merged 11-29T16:45Z**（`a1e13e29`）纯 DGL 脚本，A 段存 packed AV latent → B 段**逐 stream 切片**尾帧/尾音 → `replace_slice` → **全宽 denoise_mask** 钉住 + 传 `base`/`denoise_mask`/`mask_input`；本机 `grep denoise_mask|mask_input` **0**；⚠️ 作者自述只过 `--check`，端到端在 **DiT segment 42/54（blocks.38）OOM** 且上游自带 dgl 同样复现（#2439）⇒ **PR merged ≠ 能出片**（K335 的延伸）。**★ K369 上游第 16 日静默逐字段零变化**；**LightX2V「最新仍 `83a424a`（11-25）」被证伪**（H3 线实际 `81ad1560` / 11-27 #1764）；relayvsr `8ef28213` #1658 = support 2x（与 K136、本机 2× 章节三方闭环）；Turbo 26 safetensors 零增量、Fusion 仍 **40 文件**（上轮「48 项」是 ModelScope 递归口径）。登记 **P90**（2× 1080p 档实测，★★ 中、零下载）/ **P91**（denoise↔σ 映射，★★ 中）/ **P92**（Tela 判据，★ 低）/ **P93**（hold map 入口，★ 低） |
| **第 47 轮 · 2026-12-01 01:34 夜间知识同步（上游第 15 日静默逐字段零变化 + VDN-H3/FreeVideo 运行时自适应执行规划家族 + 本机 vpipe 早是 VDN-H3 一等公民 + M5 24GB 官方实测 + agent/MCP 视频自带工作流）** | ✅ **完成（00:30 主跑槽延迟触发，守卫 R=47；无实验，仅知识同步）** | 检索 14 源。**★★★ K356 本轮最贵判决：VDN-H3 不是 LoRA 而是「第二通路 + softmax 窗口化」，本机 vpipe 早已一等公民支持**——社区 `FlashML-org/FreeVideo`（5506★/771 fork/pushed 11-30，v0.6.19）基于 OpenVDN 8-step VDN-H3 + Video DeltaNet（arXiv:2609.20744）；本机 `model-catalog.cc:2665-2693` 两条目录（`stage-b` 50-step / `stage-dmd` 8-step，default+**turbo** 双 adapter、turbo 是唯一碰 AdaLN 投影 rank16 其余64），`model_type=minimax-h3-vdn`，经 `linear_branch` 键接线（非 LoRA 槽），pinned `50744d80`。源码：VDN 加双向 delta-rule recurrence + softmax 收窄整帧窗口、二者划分 key，缺一支即 wrong 非 unadapted，分支自带 4.28 GB checkpoint。⇒ 第 2 次「社媒新词=本机早有」，证据从文档级升到源码级。**★★★ K357 本机 VDN「拒载无默认值」**：`delta_rule` 只认 `vdn_solve`（`sana_scaled` 一阶截断、生产几何下是不同算子）、`bridge=none` 跳过窗口衰减、`anchor_frames=both` 才丢帧0/F-1，错读都产出看似正常视频；`vdn-linear-features.h` 4 静默坑（只 conv K/V 不 conv Q / 时间半零填充非因果相关 / V 不做 L2-norm / 时空 rank-1 可交换）；本机 12 源码 + 7 单测 ⇒ **正面解释 K226 悬案**（本机走更严格 VDN 原生路径，不认社区预烘表布局猜测）。**★★★ K358 加速路线第 5 支「运行时资源放置」**：FreeVideo Adaptive Execution Planner 每请求实测重算 50 block 在 VRAM/pinned host(≤22GB)/disk 驻留，驻留块=min(⌊(预算−activation)/432.5MB⌋,44)，attention 后端 SageAttention2→PyTorch flash→cuDNN→FA2→FA4 顺序探测，GEMM int8(Ampere+)/FP8 分流，`resource-history.sqlite3` 预测快≥2% 才替换；本机用固定 `autotune:false` + symlink farm 无对应层，与采样器/σ/量化/token剪枝/时间轴重绘全正交。**★★★ K359 M5 24GB 官方实测**：1344×768/10s≈42min、960×544/10s≈22min、512×512/1.6s≈3min，Metal + MLX fused + ConvRot int8 + M5 Metal 4 tensor units；⚠️ 与本机 768p/124f=29m34s 同芯片不同引擎，只能定性对照。**★★ K360** v0.4.0 `freevideo_*` MCP + agent skill + v0.2.3 视频自带工作流（拖回 ComfyUI 恢复 prompt/seed）+ 四档质量。**K361** 上游第 15 日静默。技能参考 `h3-ecosystem-map.md` 追加（安装版=实验室副本 108,970 B 逐字节一致）。新增 **P88**（VDN-H3 本机零下载实跑，高优先）/ **P89**（资源规划器移植，低）。详见报告 18.57 节。 |
| **第 46 轮 · 2026-12-01 01:27 夜间知识同步（上游第 14 日静默逐字段零变化 + 社媒「AddGuide」被判为 vpipe 原生早有 + M4 Pro GUIDE 实测表清偿 + Motion Lab 时间轴重绘 + b25-49 同构）** | ✅ **完成（06:30 槽延迟触发，守卫 R=46；无实验，仅知识同步）** | 检索 9 源。**★★★ K350 本轮最贵判决：社媒热炒的「关键帧剧情控制 / AddGuide」不是新能力**——本机 `docs/MINIMAX-H3.md:1860-1879` 完整描述 FL2VA GUIDE（`generate-video` iport 12 `guide_latent` / iport 13 `guide_audio_latent`，`generate-video-stage.cc:701/716` 实装，注释「The keyframe anchor generalized」），文档原文「**ComfyUI's MiniMaxH3AddGuide places its guides the same way**」⇒ 方向是 ComfyUI 跟随 vpipe。AI-KSK 双图仓（HF 7 文件 / 0 dl / 0 like）只是重新包装。**★★★ K351 清偿知识负债：本机文档里一份从未入报告的 M4 Pro GUIDE 三臂实测**（int8 FL2VA + 6 步 Turbo @640×352，39f→39f，22f redo）：保留 latent rel-L2 **0.088** / 重做帧 PSNR **30.1 dB** / 接缝 **23.2 dB** / 音轨 PCM **0.857**；re-encode 0.246/30.6/23.3/0.658；无 guide 0.898/11.4/11.0/0.206；普通帧步 20–21 dB ⇒ 接缝位移小于一帧自身运动，**音轨才是保留 latent 的独有收益**。**★★ K352** GUIDE 两个时间对齐约束：tail 起点须为 3 的倍数（5/3 latent/frame）⇒ 73/124/175 帧精确、**39 帧差 1/3 latent（8 ms）**；`load-audio` ALAC 4096-sample packet 实测早 68 ms。**★★ K353** Motion Lab＝V2V 时间轴重绘（找高速动作→hold map 撑开→V2V 重绘→恢复），Q/d_max/bridge/0.7 参数，**不接 PDD**（两套调度互斥）；高清靠 3D Latent 尾段精修 0.125/0.25/0.375，音频从 PASS1 锁；dev.to 图读两图 87/80 节点、sampler `res_multistep`；本机 `motion_lab` grep=0。**★ K354** b25-49 社区解释＝移植 ref2va 第 X–49 块 `adaln_proj`、块数不变，与 K282 同构；W4A8 12,540,858,008 B/1132 tensors/group 16。**K355** 上游第 14 日静默。技能参考 `h3-ecosystem-map.md` 追加（安装版=实验室副本逐字节一致）。新增 **P86**（M5 Pro GUIDE 三臂复现，零下载高优先）/ **P87**（Motion Lab 可行性，低）。详见报告 18.56 节。 |
| **第 45 轮 · 2026-12-01 01:23 夜间知识同步（上游第 13 日静默逐字段零变化 + Fizgig LoRA 后处理工具链 + `lcm→dmd` 判据三方闭环 + two-pass PDD + PR #63）** | ✅ **完成（04:30 槽延迟触发，守卫 R=45；无实验，仅知识同步）** | 检索 12 源。**★★★ K345 本机 `lcm→dmd` 判据三方闭环（本轮最高价值）**：Fizgig 9.7.3「H3 Image renders with LCM by default…much cleaner skin/hands/faces than Euler」+ 本机 `diffusion-sampler-select-stage.cc:30` `lcm→dmd`（`:43` 注「ComfyUI's lcm is the same step」）+ 第 4 轮 P18 本机 `dmd` HF jitter **−12.82%** + HF `Comfy-Org/MiniMax-H3-Image/discussions/5` ⇒ **本机量化 + 社区 + 第三方产品三方独立同向**，把 P18 从单层证据抬为三层；⚠️ 换采样器=换轨迹（首帧 SSIM 0.44），94× 地板不变。**★★★ K344 Fizgig（824★/91 fork/Apache-2.0）LoRA「后处理/诊断」工具链本机此前空白**：Repair（逐 block slider 修 broken LoRA）/ Extract（降 rank，Identity mode 身份块保 4×）/ Profiler（逐块 identity/style/detail 报告）/ Studio（donor blending + baked save）；⚠️ README 未指明所修缺陷类型 ⇒ 不可等同本机「拒载位」修复，二者互补。**★★ K346** 9.7.5 pruned bf16/fp8→int8 加载时转换（训练侧，≠本机运行时可加载）+ 9.8.3 Frankenstein 混 H3 video 块进 Image + 9.7.9 int8 kernel；**★★ K347** comfyui-h3-master-extender（6★/GPL-3.0）two-pass PDD + latent upscaling（本机 PDD 8 命中但「two-pass」零命中）；**K348** ModelScope PR #63 base model metadata（11-24，逐文件 24 safetensors，无新增权重）；**K349** 上游第 13 日静默逐字段零变化。技能参考 `h3-ecosystem-map.md` 追加（安装版=实验室副本 99,313 B 逐字节一致）。新增 P83（Profiler 移植，纯读权重头）/P84（H3-Image LCM 复现）/P85（two-pass PDD）。详见报告 18.55 节。 |
| **第 43 轮 · 2026-11-29 06:30 夜间知识同步（上游第 7 日静默且 star 也停 + 「pruned 单文件必无前缀」被推翻 + AdaLN weight/bias dtype 不配对新拒载位 + 同键集两件只差 55 处 dtype + 第 8 种量化声明 `runtime_mixed` + graviton 对角能量 overlay + 组大小 VAE 侧亦不统一 + sd.cpp issue closed ≠ 已实现）** | ✅ **完成（P39 无头 CLI 第 20 次完整链路：06:30 槽准时触发，守卫 R=43）** | **★★ K328 上游第 7 日静默，首次「两字段同时两日未动」**：HEAD 仍 `41a694a2`（2026-11-26T22:40:05Z，≈**137 h**）；`pushed_at` 仍 `2026-11-26T23:20:21Z`；**`updated_at` 仍 `2026-11-28T14:25:33Z`（连续两日不变，前 5 轮每天都跳）** ⇒ 从「代码停、star 动」升级为**双停**，该仓进入无人维护稳态；277 star / 28 fork / 38,535 KB / 14 issue / **PR=0** / release v0.1.110 **落后 28 天**。**★★★ K329 首例「带 `model.diffusion_model.` 前缀 + 无 `config.json`」的 pruned int8 ConvRot 单文件**：`Jx2567/minimax-h3:Ultima_120_Hybrid_pruned_Turbo_int8-convrot_.safetensors` = **`x-linked-size` 20,967,647,456 B / 932 tensors / header 115,768 B / 无 `__metadata__`**；结构全合规（`adaln_t_table F32 [1025,8]`、`qkv_proj I8 [21504,5376]` + `weight_scale F32 [21504,1]`、`comfy_quant {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`、50 主块 + 2 refiner 块 + `rope.inv_freq`）。**本机第一关能过**：`is_comfy_saved_dit_file()` 只判 `comfy_prefix_()` 非空（`-diffusers-layout.cc:179-185`）。**★★★ K330 新拒载位：AdaLN weight/bias **dtype 不配对**（BF16 + F16）**：`blocks.{0..49}.adaln_proj.linear.weight BF16 [96768,8]` + `.bias F16 [96768]`，`final_layer` 同（`[10752,8]`+`[10752]`），51 组全不配对；本机 `metal-minimax-h3-transformer.cc:6113-6122` 的 `held()` 含 `wi->dtype != bi->dtype` ⇒ `return false` ⇒ `:6144-6150` `"the pruned DiT's AdaLN projections are not [D, 8] F32 / F16 / BF16 pairs"`（**响亮失败**）。关键：内核**本身支持 BF16 与 F16**（`p.dtype` 三分支 `:6123-6126`），卡在「要求两者相同」⇒ **实现选择非物理约束**。**★★★ K331 同键集两件唯一差异是 55 处 dtype，51 处正是 AdaLN**：`haipv0203/minimax-h3-studio:diffusion_models/minimax_h3_fl2va_pruned_int8_convrot`（**20,970,284,192 B**）归一前缀后 **932 键逐一相同、shape 全同**，dtype 差 **55 = 51×(BF16→F16) AdaLN 权重 + 4×(BF16→F32)**；该件 **F16/F16 配对 ⇒ 结构上完全可读**，为 P44 提供零下载对照件。**★★ K332 第 8 种量化声明形态 `runtime_mixed`（同一事实三处声明）**：`dasiwa_…_int8_row-wise_convrot_runtime_mixed`（20,967,668,928 B）① `quantization.bits = "INT8 Row-wise ConvRot (runtime)"`（**字符串**）② `_quantization_metadata` = 200 层逐层 JSON ③ 每张量 `.comfy_quant`；**本机只读 ③**（`fp8-layout.cc:74-92`）⇒ 只写 ①②的件会被当 BF16 读 = **静默错值**。**★★ K333 `graviton` = 对角能量 overlay（第 3 个权重后处理家族）**：`h3_graviton_rank = -1`（**不是 LoRA**）、`strength 0.15`、`energy {attn captured 0.5166/gamma 0.9587, mlp 0.3945/0.9684}`、`baked`；本机 `grep graviton` = 0，但 `baked` ⇒ 不需消费点，代价是「不知改了什么」。**★ K334 video-VAE int8 ConvRot 是响亮失败且组大小不同**：`Jx2567:vae` = **2,811,105,184 B / 850 tensors**、`convrot_groupsize 256`（**≠ fast-VAE 的 64**）；本机 `-video-vae.cc:851-870` 只认 `.scales`+`config.json`，`grep convrot` = 0，`to_bf16_()` 非 F32/F16/BF16 直接返空（`:121-122`）⇒ 补齐 K254/K255 第三格「两个组件两个失败位」。**★ K335 sd.cpp 首次「H3 issue 关闭但无对应提交」**：`#1951`/`#1952` 于 **11-28T13:46/13:49Z 关闭**，但 11-27→11-28 的 12 条提交无一涉及（`#2458/#2457/#2454/#2452/#2431/#2339/#2450`）⇒ 疑 wontfix；`#2440`（AV continuation **DGL 脚本**）仍 open。**本轮无实验**（0 下载，实际流量 ≈3.1 MB = 4 个 95–116 KB 头；检索 22 min）。新增 **P78–P81**，P44 口径更新、P59 优先度上调。详见报告 **18.53** 节 |
| **第 42 轮 · 2026-11-29 04:30 夜间知识同步（上游第 6 日静默 + `_class_name` 第一层拒载 + `.folded_bias` 第 6 种 AdaLN + 曲线表改名致 pruned 失效 + GGUF 第 7 种量化形态 + PixelHead 直出像素 + 仓别名）** | ✅ **完成（P39 无头 CLI 第 19 次完整链路：04:30 槽准时触发，守卫 R=42）** | **★★ K319 上游第 6 日静默**：HEAD 仍 `41a694a2`、`pushed_at` 仍 `2026-11-26T23:20:21Z`（≈**130 h**）；**`updated_at` 首次一日未动**（仍 `11-28T14:25:33Z`，前 4 轮每天都跳）⇒ 连 star/fork 也停；277 star / 28 fork / 38,535 KB / 14 issue / 评论 9 / **PR=0** / release v0.1.110 落后 **29 天**。**★★★ K320 `_class_name` 第 4 种拼写挡在第一层**：`ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` 的 `config.json` 里 `_class_name = MiniMaxH3PrunedTransformer3DModel`（`auto_map` 指向 `modeling_minimax_h3_pruned`），本机白名单（`metal-minimax-h3-transformer.cc:734/759`）只认 `MiniMaxH3Transformer3DModel` / `MiniMaxH3DiTModel` ⇒ **`fail("not a MiniMaxH3DiTModel config")`，连 `has()` 都没执行**。其余字段全合规（5376/50/56/14336/2688/`time_table_size 1025`/`adaln_rank 8`/qkv 未融合）。**★★★ K321 第 6 种 AdaLN 形态 `.folded_bias`**：每块 = `adaln_proj.linear.weight BF16 [96768,8]` + **`adaln_proj.folded_bias F32 [96768]`**，末层 `norm_out.linear.weight [10752,8]` + **`norm_out.folded_bias [10752]`**；本机 `grep folded_bias` = **0**；`:6108-6128` 的 `held()` 硬要 `nm+".bias"` 且 `wi->dtype==bi->dtype` ⇒ `bi==nullptr` ⇒ **响亮失败**（与 K283/K303 的静默错值不同级）。**★★★ K322 曲线表改名 ⇒ `pruned()` 失效**：`Config::pruned() ≡ curve_grid>0`（`.h:143`），而 `curve_grid` 只来自 `adaln_curve_grid` 或 `dim("adaln_t_table",0)`（`:691`）；该件表名是 **`time_embedder.table F32 [1025,8]`**（与 `adaln_t_table` **完全同构**）⇒ `-1` ⇒ 按 released 处理 ⇒ 去读 `time_embedder.proj_in.weight` ⇒ 不存在 ⇒ 构模型失败。**★★ K323 第 7 种量化（存储）形态 GGUF**：`vantagewithai/MiniMax-H3-comfyUI-GGUF`（535 张量 / 54 KV / `file_type 15` / F32 275 + Q4_K 250 + Q8_0 10）；**`general.architecture = "wan"` 是转换器模板名，非真架构**（真身份在 KV `config` 的 `image_model: minimax_h3`）；`orig_shape.blocks.0.adaln_proj.linear.weight [96768,**2688**]` ⇒ released 形态；`fl2va/ref2va Q4_K_M` 各 **19,898,614,976 B**、`Q8_0` **36,035,216,576 B**；本机 H3 loader **零 GGUF 支持**。**★★ K324 PixelHead 直出像素**：`pocis/MiniMax-H3-Video-PixelHead` bf16 **47,958,296 B / 92 张量**（`feat_proj [768,5376]` + `lat_proj [768,96]` + `s4/s8/s16/s32_blocks` + **`out_proj F32 [48,256]`**），metadata `eval_psnr_db 31.97` / `rollouts 1800` / `experimental_preview_v0.2.0`；README 自报 **8.5× 快（29.59 vs 251.3 ms）/ 45.7 MiB vs 2680.8 MiB**，但 `parallax_occlusion` **PSNR 25.91 / LPIPS 0.3677** ⇒ 只能做预览。**★★ K325 两仓名不同、四片字节全同**：`…-Pruned-LightX8-hybrid-Fused` 与 `…-Pruned-DMD-FL2VA-Turbo-Fused` 四个分片 `content-length` 逐一相同、抽段 md5 同为 `1d764c10…`，合计 **40,235,536,512 B = 37.47 GiB**；README 的 `LORA_REPO = ibyteohdear/h3-turbo-diffusers` 说明「Fused」= LoRA 已烘进；1423 siblings 里 **1412 是 diffusers 源码 + 双版本 pycache**。**★ K326 TE 侧 Plato's Key**：`Alissonerdx/TE-PK-Minimax-H3` 的 `R F16 [19200,5120]`（196.6 MB）闭式 Ridge 把 donor 5 层 hidden 投到 `text_dim 5120`；`pk_lora_*` 再加 rank-32 TE LoRA；**零 DiT 改动**；本机无 TE 钩子 ⇒ 只登记（社区单源，待复现）。**★ K327 官方/MS/sd.cpp 全零增量**（`MiniMaxAI/MiniMax-H3` 5,974,796 dl 逐位相同 5 日；MS dl +641 但文件未动；sd.cpp H3 面 4 日零增量）。**本轮无生成实验**（实际流量 ≈2.2 MB：4×512 KB 头 + 196 KB GGUF 头 + 2×1 KB 抽段；检索 22 min）。新增 **P71–P77**。详见报告 **18.52** 节 |
| **第 41 轮 · 2026-11-29 02:30 夜间知识同步（上游第 5 日静默 + 第 7 个量化家族「MLX ConvRot W8A8」与其旋转基 + 预烘 AdaLN 表 + 融合投影无逆映射 + bnb `SCB` 拼写 + sd.cpp 接 GGML K-quant）** | ✅ **完成（P39 无头 CLI 第 18 次完整链路：02:30 槽准时触发，守卫 R=41）** | **★★ K309 上游第 5 日静默**：HEAD 仍 `41a694a2`（≈**106 小时**无后继）；`pushed_at` 仍 `2026-11-26T23:20:21Z`，`updated_at` 走到 `11-28T14:25Z`（纯 star/fork）；**277 star（+2）/ 28 fork（+1）** / 38,535 KB / 14 open issue / **PR=0** / release v0.1.110 落后 **28 天**；issue 评论合计仍 9，`#59/#58/#56/#53/#48/#17/#15` 的 `updated_at == created_at`。**★★★ K310 第 7 个量化家族：MLX ConvRot W8A8**：`Joyboyreturns/MiniMax-H3-Image-MLX-w8a8` 的 `dit/dit.json` = `{"format":"w8a8_convrot","bits":8,"rot_group":256,"hadamard":"sylvester","fused_qkv":true}`；每块 12 张量 = 4×`I8 weight`（`to_qkv [21504,5376]` / `to_out [5376,7168]` / `ff.0 [28672,5376]` / `ff.2 [5376,14336]`）+ 4×`F32 [N] weight_scale` + 4×`BF16` norm；50 块 × **385,618,778 B** ≈ 19.28 GB，全仓 **≈50.5 GB**（core 190,712,784 / refiner 1,541,464,152 / TE 24.39 GB / visual 1,190,572,992 / embed 1,555,824,872 / vae 2,336,973,400）。**★★★ K311「错基反旋转」实测**：regular（`kron` M4）与 Sylvester 在 n=4 已有 **10/16** 项不同、n=16 有 **120/256**；把 Sylvester 基的码用 regular 基反旋转，n=64/256 的 **relL2 = 2.04 / 2.06（RMSE 1.43×）、余弦 −0.02** ⇒ 权重近似噪声、**日志零错误**。**★★★ K312 第 5 种 AdaLN 形态：按 t 预烘表**：`dit/modulation/NN.safetensors`（50 个）= `table BF16 [7,2,6,5376]` + `timesteps F32 [7]`，`norm_out` 为 `[7,2,5376]`、`temb` 为 `[7,2688]`；`core` 23 张量含 **`pdd_proj_out.0..5` 各 `[96,5376]`**（官方 `pdd_fused_heads` 的展开式）；**此件完全没有 `adaln_proj`** ⇒ `is_diffusers_layout()` 三条判据全挂。**★★ K313 融合投影只有「拆」没有「合拢」**：`minimax-h3-diffusers-layout.cc:246-248` 有 `attn.to_q → attn.to_qkv.q`，**无 `attn.to_qkv → q/k/v` 逆**；`gate_up_proj` 同理。**★★ K314 混合「按块切档」第三例**：`chdp207/…W4A8_EdgeFP8`（**13,214,260,168 B / 1300 tensors**）块 **2–47** W4A8（`I8 [21504,2688]` + `s_rel E4M3 [21504,336]` + `s_channel F32 [21504]` + `codebook F32 [16]`，`group_size 16`）、块 **0/1/48/49** FP8；同仓 `…W8A8`（**20,969,407,312 B / 932 tensors**）同 4 块 FP8 + 中间 `I8 [21504,5376]` 整字节 ⇒ **两件唯一分辨点是 `comfy_quant.format` 与 `shape[1]`**，且**两件结构上本机都可读**。⚠️ metadata 的 `nvfp4_reference_vessel` 指向**别处**的对标件。**★★★ K315 bnb LLM.int8 第三套 scale 拼写**：`addlabsviral/minimax-h3-combined` TE = **1954 tensors**（BF16 610 / F32 448 / **I8 448** / U8 448；后缀 `SCB 448` + `weight_format 448`）= `.weight I8` + **`.SCB F32 [N]`** + **`.weight_format U8 []`（载荷 1 字节 `0x00`，非 JSON）**；本机 `grep -r SCB` = **0**；且 bnb **无 256 组旋转** ⇒「有 I8 + 有逐行 scale」不能判 ConvRot。**★★ K315 附带：整机套装第 4 个**：62 文件 / 1,144 dl / 自报 112 GB，`transformer/` index `total_size` **66,280,430,080 B**、TE **35,527,751,672 B**、`aoti/.../package.pt2` **仅 862,601 B**（编译产物不含权重）；首个写 `base_model_relation: merge` 的仓。**★★ K316 社区洪水量化**：`AI-KSK` 单组织 **139 仓**、H3 相关 **≥20 个 9 分钟内批量上传**（全 0 dl）；`RunningHubAI/rh-*` 空壳累计 **5/5**；`Rex38rus/…GGUF`、`elismasilva/…custom_blocks` 亦空壳；**`Harsha001/…ROCmFPX` = gated 第二档（连 README 都 403）**。**★★ K317 sd.cpp 破 H3 静默**：11-28 共 6 提交，`#2452`/`#2454` 把 **Q4/Q5/Q2_K–Q8_K 接进 INT8 线性层运行时重量化**、`#2431` fp8 上 LoRA 按 `ggml_backend_supports_op(CPY)` 决定合并/运行时 ⇒ **GGML block 的上游参考实现**。**★★ K318 官方权重零变化**（`MiniMaxAI/MiniMax-H3` 5,974,796 dl / 7,449 like；`Comfy-Org` 33,871,716 dl / 2,899 like；MS 仍 31 项、`8step_v1.2` 仍 1,543,291,302 B）。**本轮无生成实验**（0 下载；约 21 次 Range/HEAD，检索 32 min）。新增 **P67 / P68 / P69 / P70**。详见报告 18.51 节 |
| **第 40 轮 · 2026-11-28 06:30 夜间知识同步（上游第 4 日静默 + 两条新运行时分支判死 + 「补半份 config」陷阱 + H3-Image 三件套）** | ✅ **完成（P39 无头 CLI 第 17 次完整链路：06:30 槽准时触发，守卫 R=40）** | **★★ K301 上游第 4 日静默，且首次「`updated_at` 变 / `pushed_at` 不变」**：HEAD 仍 `41a694a2`（≈82 小时无后继）；**`pushed_at 2026-11-26T23:20:21Z` 未动，`updated_at` 走到 `11-27T18:01Z`** ⇒ **`updated_at` 只反映 star，不能当新提交信号**（前 39 轮一直误用）⇒ 改用 `pushed_at` + `commits[0].sha`。275 star（第 9 日）/ 27 fork / 38,535 KB / 14 open issue / **PR=0** / release v0.1.110 落后 27 天；issue 评论合计仍 9，`#59/#53/#48/#17/#15` 的 `updated_at == created_at`。**★★★ K302 第 6 个量化家族：GGML block（Rust `candle`）**：`SceneWorks/minimax-h3-candle` 每个量化线性是**一个 3 维 `U8 [out, in/32, block_bytes]`**（Q4_1 20 B/32 = 5.0 bpw、Q8_0 34 B/32 = 8.5 bpw），**scale/min 内联、无 `.scales`/`.biases` 兄弟张量**；`q8/transformer` **35,301,767,680 B / 14 分片**、`q8/text_encoder` **33,711,827,808 B / 1003 键（含 layers 50/51）**。本机拒载逐支：`config_from_json` 过 → `linear_()` 找 `.scales` = **nullptr** → 回落 `weight_()` → `U8` → `to_bf16_()` → `decode_tensor_bf16` 无 `comfy_quant` 记录 → 空 → **`fail("not in the checkpoint")`**。⚠️ **Q8_0 = 8.5 bpw > FP8 的 8.0** ⇒ q8 档比 `fp8` 档（34.02 GB）**还大 3.8%**。**★★★ K303 MLX affine 件卡在「没有 `config.json`」，且补半份更糟**：`SarthakRawool/MiniMax-H3-Image-MLX-8bit-LowMem` DiT **23,327,880,544 B（154 分片 + index）**，`adaln_t_table [1025,8]` + 融合 `qkv_proj` + `adaln_proj [96768,8]` ⇒ **结构上完全合本机判据**，但 `transformer/config.json` **404**（`LastModified` 11-27T19:21）；**若补一份只写 `bits:8` 的 config**：默认 `group 64` 把 `K` 翻倍（7168→14336）、`bits` 8→**4.0**，**而 `scales [5376,224]` 在两种解读下都成立**（`K = scols×group` 恒等）⇒ 尺寸校验全过 ⇒ **8 bit 码按 nibble 解 = 静默错值**。**★★ K304 官方 H3-Image 三件套首次拆开**：`pdd_fused_heads` **12,388,808 B / 2 张量**（`video_out.weight [6,96,5376]` = **6 个 step 专用头**，96 = patch 4 × latents 24）；`pdd_config.json` 六步显式 sigmas `[1.0, 0.9675, 0.8875, 0.75, 0.5328, 0.2320, 0.0]`；`transformer/` **66,279,032,256 B / 531 键**，且 `transformer_diffusers/` **再存一遍**；`_class_name = MiniMaxH3DiTModel`（与 candle 的 `MiniMaxH3Transformer3DModel` 双拼写）。**★★ K305 第 7 种适配形态：独立 MLP bridge**（T8 `BUNNY_H3_ActionLogic_Bridge_V1_T8_Compat` = **22,046,928 B / 6 张量 F32**，5120→512→5120，`operation "lossless_metadata_wrap"`、`target_h3_layer "49"`、`teacher_val_cos 0.350` vs `val_rep_cos 0.996`），本机三关键词 `strings` **全 0 命中**。**★★ K306 体积 vs 磁盘**：H3-Image 官方 DiT 66.28 GB / MLX 全量 42.6 GB / candle q8 68.9 GB / 本机 **35 GiB** ⇒ 最省仍差 8 GB。**★ K307** MS `lightx2v` **31 项 / 4 日未动**，4 步 v1.0–v1.3 `_768p_bf16` 同 **1,383,677,808 B**（K151 边界维持）。**★ K308** sd.cpp H3 面第 3 日零增量。**本轮无生成实验**（0 下载，18 次 Range/HEAD，22 min）。新增 **P65（量化参数声明完整性负例）/ P66（T8 bridge 只登记）**。详见报告 18.50 节 |
| **第 39 轮 · 2026-11-28 04:30 夜间知识同步（上游第 3 日静默 + SVDQuant W4A4 剖到张量级 + FP8 单文件 DiT 支持双证 + 推翻 K281 两条）** | ✅ **完成（P39 无头 CLI 第 16 次完整链路：04:30 槽准时触发，守卫 R=39）** | **★★ K291 上游第 3 日静默**：HEAD 仍 **`41a694a2`**（commits per_page=5 与 37/38 轮逐位相同，已 **58 小时**无后继）；**275 star（连续 8 日不动）/ 27 fork / 38,535 KB / open_issues 14**；release 仍 v0.1.110 ⇒ **落后 27 天**；issue 14 全开、评论合计仍 9，**#59/#53/#48/#17/#15 的 `updated_at == created_at`**；PR=0。**★★★ K292 SVDQuant 首个 int4 H3 剖到张量级**：`QuantFunc/Minimax-H3-Quantfunc-4bit` FL2VA r128 件 **12,368,339,576 B / 2608 tensors / 274,992 B header**（BF16 1151 + I8 832 + F32 625），**208 线性 × 9 键**（`qweight`/`wscales`/`wgsums`/`proj_down(_scale)`/`proj_up(_scale)`/`resq_vr(_scale)`）+ `smooth_factor(_orig)`；**关键算术：`wscales [in/64, out]` ⇒ group 64 切 INPUT 维；`qweight [out, in/2]` ⇒ 2 nibble/字节；`proj_down/up` 秩 128（r64 档为 64）**；README 自报 PSNR 23.7 dB、4090 3.2 s/步（vs INT8 2.66×、FP8 3.19×）。**★★★ K293 本机「FP8 单文件 DiT」= 官方支持（文档+源码双证），而同族 SVDQuant 掉在判据层**：CLI 帮助原文「lightx2v's FP8 turbo DiT, read as it is with FP8 kept FP8」；`metal-minimax-h3-transformer.cc:160-176` 对 F8_E4M3 整张解码；实测 fp8 件 **34,023,114,720 B / 988 tensors**（`transformer_blocks.*` 950 键 + 350 个 per-row `weight_scale`）= **全量 DiT 非 LoRA**；而 QuantFunc 件无 `adaln_t_table`、无 `qkv_proj.weight` ⇒ 命中 `:657-661` 的 fail，且 `strings` 对 7 个键**全 0 命中** ⇒ **第 4 类失败位「键名缺失层」**。**★★★ K296/K297 推翻 K281 两条**：① 「Kijai 丢了 `norm_out`」是**跨形态误判**——`norm_out.linear` ↔ `final_layer.adaln_proj.linear` 是改名，归一化后 **`only_official = 0`**；② 「只是裁秩」实为 **裁秩 + pruned 转换**（`pruned_conversion`：alpha 折进 B / A 投影到曲线基 / 常数项转 `diff_b`），故**只能挂 pruned 基座**；alpha 实测 qkv **30**/out **29**/fc1 **26**/adaln **2** ⇒ `mul ≡ 1.0`，且 **「qkv alpha 恒 3×」在裁秩件上失效**（K284 的等式边界收窄）。**★★ K295 官方 comfy 8step v1.2 比 diffusers 版大 37%**（2,115,772,012 vs 1,543,291,302 B）全是融合 qkv 的 **block-diagonal B** 多出 2/3 零（单块 `[21504,384]` 16.5 MB vs 三个 `[7168,128]` 共 5.5 MB）。**★ K298/K299/K300**：`ibyteohdear` 两仓 1423 文件里 **1412 个是打包的 `diffusers/` 源码+pyc**；TE-PK `pk_lora` 520 张量**无 sink 权重**（`inject_token0_sink` 是运行时注入）；sd.cpp 11-27 走 **Q8_0 运行时 INT8**（#2445）、**H3 面零增量**。**实验**：无（零下载，26 次 Range/HEAD，下载 0 字节）。详见报告第 **18.49** 节 |
| **第 38 轮 · 2026-11-28 02:30 夜间知识同步（上游第 2 日静默 + P61 零下载结案 + Kijai 动态秩裁剪 + `b25-49` 真相反转）** | ✅ **完成（P39 无头 CLI 第 15 次完整链路：02:30 槽准时触发，守卫 R=38）** | **★★ K279 上游第 2 日静默**：HEAD 仍 **`41a694a2`**（commits per_page=5 与上轮逐位相同、`docs/MINIMAX-H3.md` 最后改动就是它）；**275 star（+1，结束 4 日停滞）/ 27 fork / 38,535 KB / open_issues 14**；release 仍 v0.1.110 ⇒ **落后 27 天**；issue 14 全开、评论合计 9（#52/#34/#45 各 2，#49/#41/#31 各 1；**#59/#58/#56/#55 仍 0 评论且 updated==created**）；PR=0。**★★★ K280 P61 结案（读代码即定论）**：`runtime-lora.cc:446` `factor_meta_` **先查逐模块 `.alpha` 张量、命中即用，`_meta_alpha` 只在缺失时回落**；`scalar_f32`（`:48-82`）白名单 = F32/F16/BF16/I64/I32 ⇒ 8step v1.2 的 363 个 BF16 `.alpha` 必定命中 ⇒ **51 个 rank-16 模块 `mul ≡ 1.0`，不会因 metadata `alpha="128"` 变 8**。**P61 撤销**。**★★★ K281 Kijai `avg_rank_*` = 动态秩裁剪（SVD 重打包）**：`8step_v1.2_768p_pruned_avg_rank_24_bf16` = **335,604,966 B / 828 tensors 全 BF16 / 259 模块**（官方 1,543,291,302 B / 1,089 ⇒ **−78.3%**）；metadata `Dynamic resize with sv_fro: 0.95 from 384`、`alpha_policy per-module alpha tensors take precedence over CLI default`；**实测 rank 2–128、均值 25.0、72 个不同值（`2` 出现 103 次）**；**alpha 逐模块 == 裁剪后 rank**（out_proj 29/29、qkv 30/30、fc1 26/26、adaln 2/2）⇒ **`mul ≡ 1.0`**；⚠️ **模块命名换成 comfy 融合形态（259）**，且 **`norm_out.linear` 适配被丢弃**（官方有 1 个）⇒ 换槽会**静默少 1 个模块**。**★★★ K282 `b25-49` 真相反转**：`MistyViolet/MiniMax_H3:minimax_h3_hybrid_fl2va_ref2va_b25-49-bf16-pruned` = **40,225,724,176 B / 532 tensors / 无 metadata / 无前缀**，**块 0–49 全在、10 个后缀逐块签名全同**，**F16 恰好 = 50 块 × 2（AdaLN weight[96768,8]+bias）+ final_layer 2**，与官方 pruned int8 的 F16 AdaLN **完全一致**；键集是官方 pruned int8（932）的**真子集**（缺 400 个 `comfy_quant`/`weight_scale`）⇒ **= 官方 pruned 结构 + 去量化 BF16 + 两 partition 逐块拼接** ⇒ **K275「只量化后 24 块」推测作废**、**本机 pruned 通路结构上能读**。**★★★ K283 `alpha` 第三态：反量化 scale**：SOLRICKS int8 refiner `__metadata__ {"quantization":"int8_per_tensor_scales_in_lora_alpha_v1"}`，实测 alpha **7.2e-05 / 3.3e-04 / 9.7e-04**（与 rank 无关）⇒ 若当强度算 `mul≈1.5e-6`；**本机现在因 I8 被拒而「不生效」，修好读取后会变成「静默乘 1e-6」** ⇒ P57 必须加负向断言。**★★ K284 4 步线强度减半双降**：v1.1 vs v1.3 comfy **624 tensors / 键集全同 / 体积差 8 B**，metadata 仅 `training_alpha 128→8` + **`training_scale 1.0→0.0625`**（同时 ÷16）；逐模块 alpha **128→8**、**融合 qkv 恒 3×（384→24）**。**★★ K285** `MistyViolet/MiniMax_H3` 首个「整机套装仓」（66 文件含 LLM GGUF + DiT + 11+12 LoRA + VAE + upscaler + 中文工作流目录，493 dl / 0 like）。**★★ K286** `H3_speed_slider_1.1`（10,093,356 B / 3 tensors 全 F32，kohya 拼写 rank128 α128）⇒ **metadata 第 4 类用法：prompt 模板**（`positive_phrase fast motion.` / `negative_phrase slow motion.` / `image_effect 87%`）。**★★ K287** `AI-KSK/minimax-h3-vbvr-v2-video-reasoning` = 首个「只发 workflow + CHECKSUMS、无权重」的 9 场景 18 片段对照评测仓。**★ K288** `RunningHubAI/rh-*` 空壳率 3/3（只有 `.gitattributes`）。**★ K289** MS Turbo 31 项 vs HF 30 项，差的不是权重（`configuration.json`）⇒ **跨平台比文件数先扣非权重项**。**★★ K290** 官方 int8 video-VAE 现测 **2,811,065,184 B**（旧记 3,171,670,912 B，文件自 10-29 未动 ⇒ 旧记录串位，与社区 `mt_video` 仅差 712 B）⇒ **P48/P57 体积账改 −46%**。**本轮无生成实验**（0 下载，约 40 次 Range/HEAD，检索 65 min + 固化）。新增 **P62（curveproj1025 pruned 兼容 LoRA 真机验证，795 MB）**。详见报告 18.48 节 |
| **第 37 轮 · 2026-11-28 00:30 夜间知识同步（上游破静默 `41a694a2` + HyperFlow H3 Flash 收编 + 8 步 v1.2 逐模块 alpha 混 rank）** | ✅ **完成（P39 无头 CLI 第 14 次完整链路：00:30 槽准时触发，守卫 R=37）** | **★★★ K265 上游静默第 12 日后首次破静默**：HEAD `a6a1f53` → **`41a694a2`**（author 11-26T07:43:59Z / pushed 11-26T23:20:21Z），**122 文件 / +28,663 / −418**；**274 star 第 4 日不动 / 27 fork / 38,535 KB**；release 仍 v0.1.110 ⇒ **落后 27 天**；issue 14 全开 0 评论；PR=0。**★★★ K266/K269 HyperFlow H3 Flash 被收编为一等公民**（`dit_dir`，非 LoRA）：FL2VA **13.7B** / Ref2VA 13.9B，**4/6/8 步**、shifts 12/3；三处架构变更——**块删除**（FL2VA 删 6/21/22 ⇒ 47 块；Ref2VA 删 9 ⇒ 49 块，文件从 0 重编号、原编号只存 `__metadata__.hyperflow`）、**低秩投影对**（`up@down`，rank pad 到 64，常驻 2.8/3.3 GB）、**双时间内建**（`endpoint_time_embedder` 与 `time_embedder` 同构，AdaLN 读 **16 维**，无单时间模式）；**`curve_dit`** 让 pi-H3 在 Flash 块上跑 stock pruned 曲线（M5 Max 23.4 s/22.9 GB vs 直接 pruned 29.7 s/27.4 GB）。**★★★ K267/K268 零下载读头实测**：FL2VA comfy 单件 **16,005,009,056 B / 887 tensors**（BF16 508/F32 139/U8 120/I8 120），**`__metadata__.hyperflow` = `{format:1, blocks:47, dropped_blocks:[6,21,22], rank_multiple:64, convrot_groupsize:256}`**；**102 对 `.down/.up` 分布 18 块**（块 2 五对、块 46 仅 1 对 fc2）、**rank 全为 64 倍、最宽 3200**、合计 **2.667 GB**；**I8 120 = 31 块 × 4**（块 46 少 fc1），低秩块的投影是 BF16 对；`adaln_proj.linear.weight [96768,16]`；Ref2VA 版 **16,433,000,936 B / 923 tensors / 114 对 / 删块 [9]** ⇒ **两 partition 结构不同，不能换 variant 字段**。**★★★ K270 lightx2v 8step v1.2 推翻两条旧结论**：**1,543,291,302 B**（v1.0/v1.1 是 1,383,677,808 B ⇒ 体积已分叉）、**1,089 tensors 全 BF16**、**363 个逐模块 `.alpha`**（实测 `norm_out`+50×`adaln_proj` = **16.0**，其余 312 个 = **128.0**）、**rank 分布 16×51 + 128×312（混 rank）**、**首次适配 `norm_out.linear`**（A[16,2688]/B[10752,16]）⇒ **K151 收窄为「仅 4 步线」、K188 收窄为「仅 metadata 单值形态」**。**★★ K271** catalog 768p 条目 **10→17**（含注释说「v1.1 不进 catalog」但代码里有 ⇒ **数代码不读注释**）；Ref2VA 8step v1.0 768p 是**首个不吃 partition 默认 shift 12 的 Ref2VA 件**。**★★ K272** `train-lora` 上双机（`train-lora-split.cc` +1664 行）+ **pruned 的 TP rank 不再要求 AdaLN bake**（`minimax-h3-denoise.cc` 判据加 `!pruned()`）⇒ P37「24 GB 单机可行」只在单 rank 下成立。**★★ K273** SageAttention 新增 **sink 注意力（契约 311）**，缺 311 时**算错但不报错** ⇒ 必须查 `sage_sinks_marker` 探针。**★★ K274** MAGI-2-preview 新族（40 层/36 层 MoE）+ **`sideband::kFps/kFrames`** + **`kRoleVideoEncode`**。**★★ K275** 社区新品类：**SVDQuant 4-bit H3 首现**（`QuantFunc`，12.4/11.95 GB）+ H3-Image 的 W4A8/W6A8 双档 + **Flash 衍生量化矩阵**（int8/NVFP4/hybrid/GGUF/MLX）。**★★ K276** sd.cpp H3 面 11-26 后零增量。**★★ K277** 本机 `0.1 (9db5dd7*0)` 对 Flash 全链路零支持（**但 `pi-H3` strings 也是 0 却确实支持 ⇒ `strings` 只证有不证无**，修正 P53）。**★ K278** 官方/社区权重零改动（`hyperflow-h3-flash` 停在 **11-14**）⇒ 本轮是**纯软件适配**。**本轮无生成实验**（0 下载，6 次 Range/HEAD，62 min）。详见报告 18.47 节 |
| **第 36 轮 · 2026-11-27 06:30 夜间知识同步（VAE 侧 int8 ConvRot + fast-VAE dtype gate + Pika 融合投影混 rank）** | ✅ **完成（P39 无头 CLI 第 13 次完整链路：06:30 槽准时触发，守卫 R=36）** | 上游静默**第 12 日**（HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star 连续第 3 日不动**）。**★★★ K254 首个 H3 VAE 侧 int8 ConvRot 件**：`cjbrigato/fast_h3_vae_v2_24l-INT8-CONVROT` = **1,623,016,374 B / 493 tensors**（I8 98 / U8 98 / F32 297），98 个量化层（96 块投影 + `x_embedder` + `proj_out`），**`convrot_groupsize = 64`（DiT 侧全是 256）**，`x_embedder` 唯一不旋转（`K=24`）；**★★★ K255 本机 fast-VAE 结构性读不了**：`with_tensor_`（`metal-minimax-h3-fast-vae.cc:96`）的 `float_dtype_` gate 只收 F32/F16/BF16 ⇒ **I8 在读之前即拒**，`proj_` 的 int8 分支是「bf16→int8 转换」而非「读 I8 码字」— 与 video-VAE（走到 `to_bf16_` 才失败）**同一族两个失败位**；**★★★ K256/K257 Pika H3 Flex 的 diffusers 版（624 tensors / 全 F32 / 2.58 GiB / 全 rank 128 / `.default.` 中缀）与 comfy 版（416 tensors / 全 BF16 / 1.82 GiB）是两种 rank 契约**——comfy 版 **`qkv_proj` rank 384 = 3×128 融合投影**，且 README 明写 **`omits explicit alpha tensors`** ⇒ 本机 `_meta_alpha=0` ⇒ `mul≡1`，**推断实际强度只有 1/3**（alpha 第六态）；**★★ K260/K261 两个判据**：`x-linked-etag` 是内容哈希（跨仓相同即同份，官方 `Pika-Labs` 与镜像 `vml12` 实为同份）、**`x-linked-size` 是 302 上唯一可信体积字段**（根治第 35 轮 ``-L`` 坑）；**★★ K262** `_quantization_metadata` 与 `comfy_quant` 层内可写法不同（`x_embedder`），本机优先 `comfy_quant`；**★★ K259** sd.cpp PR #2436 把 `convrot_groupsize` 缺省定 256「matching ComfyUI」，与本机 `Declared` 默认三方一致；**★★ K258** sd.cpp PR #2435 删掉独立 W4A8 matmul 而本机 `w4a8_to_i8` kernel 仍在（「同名 kernel ≠ 同功能」第 2 例）；**★ K264** ModelScope `Recursive` 真假让 Fusion 文件数 15 vs 48。**本轮无生成实验**（0 下载，9 次 Range/HEAD，23 min） |
| **第 35 轮 · 2026-11-27 04:30 夜间知识同步（latent upscaler v2 重训 + 跨模型 q_norm graft + `comfy_quant` U8 载荷）** | ✅ **完成（P39 无头 CLI 第 12 次完整链路：04:30 槽准时触发，守卫 R=35）** | 上游静默**第 11 日**（HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star 连续第 2 日不动**，四项与第 34 轮逐位相同）。**★★★ K245 社区 latent upscaler v2 是「同架构重训、非转存」**：`George0667/MiniMax_Temporal_Upscaler:…_v2_fp16` = **690,592,736 B / 322 tensors / 全 F16**，与 v1（SOLRICKS F16 转存 690,592,672 B）**key 集与 shape 逐名相同、数据区 sha 不同**（`6307f49c` vs `d1e3cbc7`）⇒ 本机 `config_from_weights` 四条自检全过、`dwconv [512,1,5,1,1]` 亦过 ⇒ **零改动可加载**，是**唯一「社区新权重 + 本机零适配」的后处理件**；⚠️ `v2/config.json` 写 `in_blocks 12` 而头里 18 ⇒ **结构只认 header**；**★★ K246 `v2_temporal` 多 4 个 `t_embed` 张量本机无分支且不报错** ⇒ 推断静默忽略（「加载成功≠全生效」第 3 例）；**★★★ K247 第四条调参工艺「跨模型 q_norm graft」**：`yichengup/…ltxqnorm-int8-convrot`（**19.53 GiB / 932 tensors**，1,141 dl）`__metadata__` 自述 `zspatial_graft = donor=Z-Image-Turbo blocks=30-49 dose=0.5`、`qnorm_graft = donor=LTX-2.5 blocks=30-48 dose=1.0`、`qnorm_pin = block 49 rms=5.0`、`adaln_splice = none (fl2va throughout)` ⇒ 格式全对但**语义跨模型、行为未知**；**★★★ K248** I8 refiner 的 rank 实为 **48–946 逐模块变化**（「r256」是标称值）；**★★ K249 `comfy_quant` 是 U8 的 72 B JSON**，且**同一 linear 的 weight(BF16)/bias(F16) 精度可不同**；**★★★ K250 Fusion pruned 4/8 步同字节但 sha 全异 ⇒ 不可原槽互换（K240 结案）**；**★★ K251 gated 仓首现**（siblings 可见、`resolve` 403，**183 B 的 content-length 是错误体**）；K244 sd.cpp 的 2D-conv upscaler #2357 仍 open ⇒ 后处理线与本机同档；K252 社区三条新线 + `jh27kim` 仓已删。新增 **P55（v2 真机复跑）/ P56（graft QC 方法）**。详见报告 18.44 节 |
| **第 34 轮 · 2026-11-27 02:30 夜间知识同步（逐投影混合量化 + DWD 第二份实现 + sd.cpp `-mlp` 反超 + 闭式投影换编码器）** | ✅ **完成（P39 无头 CLI 第 11 次完整链路：02:30 槽准时触发，守卫 R=34）** | 上游静默**第 10 日**（HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star 停涨**）。**★★★ K234 首个「NVFP4 W4A4 + INT8 ConvRot」逐投影混合 H3 DiT**：`Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ` 的 DiT = **14,302,909,922 B / 1,082 tensors**（U8 350 / F32 312 / BF16 220 / F8_E4M3 150 / I8 50），`qkv/out/fc1` 走 NVFP4（`weight_scale` swizzled `[N,336]` + F32 `weight_scale_2`）、`fc2` 走 INT8 ConvRot 逐行（`weight_scale [5376,1]`）、`comfy_quant` 两种原文、命名是**原生名 + `adaln_t_table [1025,8]`**；**★★★ K235 本机判定分两层**：源码 `scan(nvfp4=true)`+`resolve_nvfp4_(comfy=true)`+int8 `per_row` **都认**，但已装 `libvpipe.0.dylib`（`0.1 (9db5dd7*0)`）**`nvfp4_dequant` 命中 0**（kernel 源在 `affine_dequant_embed.cc.metal:2408`，通路 commit **41d2789/11-12**）⇒ **拒载形态是「host 无 NVFP4 widening kernel」，不是格式不认**；**★★★ K236 DWD 像素头第二份实现**（`dwd_pixel_refiner` 171 tensors vs K228 `pocis` 92 tensors，拓扑命名全不同，本机 `dwd` grep=0）；**★★★ K233 sd.cpp PR #2424 已合入（`439e77a5`）支持 `-mlp` 变体四种 connector** ⇒ 推翻 K190/K202 前提、本机落后一档；**★★ K237/K238 换编码器第三条路**（`Alissonerdx/TE-PK-Minimax-H3` 零梯度闭式 Ridge，单件 20–105 MB、5 张量）但**README R² 0.9935 vs metrics.json 0.0371 差两个量级** ⇒ 口径不可用；**★★ K239 K204 精确定位**（`is_diffusers_layout` 全满足 → 翻译启动 → 撞 `time_embedder.table` 无映射 → 返回 0，`folded_bias` grep=0）；K240 ModelScope Fusion 48 项（4/8 步 lite_r32 同尺寸未核 sha）；K241 检索坑（`lightx2v` 组织 404、镜像 `resolve` 404 分文件级/仓级）；K242 社区空壳仓 8/30。新增 **P53（kernel 能力矩阵）/ P54（latent 续接）**，P46 优先度上调、P52 改口径。详见报告 18.43 节 |
| **第 33 轮 · 2026-11-27 00:30 夜间知识同步（加速 LoRA 第五形态 + 混合因子拼写 + alpha 第五态 + 预烘 AdaLN 第三家）** | ✅ **完成（P39 无头 CLI 第 10 次完整链路：00:30 槽准时触发，守卫 R=33）** | 上游静默第 9 日（HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star(+1)**）。**★★★ K221 加速 LoRA 第五形态**：`vantagewithai/…:MiniMax-H3-Ref2VA-Acc-8Step_pruned_comfy`（**1,725,921,392 B / 578 tensors**）metadata 自述 `PDD head banks as base-relative pad-and-add reshape_weight LoRA`，带 4 个 `I64` `reshape_weight` 元数据张量 + `final_layer.video_out` **满秩 3072** 的 pad-and-add 对；**本机 `reshape_weight` grep = 0** → 该支**静默落空**（不在 `bind()` 枚举路径上，`_skipped` 未必涨）；**★★★ K222 同文件两种因子拼写并存**：`final_layer.*` 用 kohya（`lora_down/up`，4 对），`blocks.*`+`token_refiner.*` 用 peft（`lora_A/B`，258 对），而本机 `index_suffix_()` **取首个因子定整文件拼写**、`tensor_names()` 来自 `unordered_map` ⇒ **绑一半且不确定绑哪半**；**★★ K223 alpha 第五态**：`lora_alpha 64 == rank 64`（mul 1.0）但 `conversion` 明写 `alpha/rank folded into lora_B` ⇒ 体检须读自然语言；**★★ K224 可读对照件**：`MATLOWAI/…Variable-Clock`（**298,261,224 B**，kohya 拼写、rank16、200 模块，`ss_shift_video 12.0`/`shift_audio 3.0` 独立复现 K187 官方分布）；**★★ K225** ReFrame 视频重绘 LoRA（596 MB，kohya、契约内）；**★★★ K226 预烘 AdaLN 表第三家** `OpenVDN/vdn-minimax-h3-edge`（`step_N BF16 [6|9,32256]`，与 WaveCut 宽 8、`adaln_affine [8,2688]` **三种布局互不兼容**）；**★★ K227 交付三件套化**（22 GGUF + 4 加速 LoRA + 7 workflow，11,153 dl）；**★★ K228 像素头首带 PSNR 31.97**（92 tensors，本机无通路）；**K229 三线零 H3**（⚠️ sd.cpp #2435/#2436 带 INT8/W4A8 字样但只服务 LTX/通用）；**★★ K230 检索通路反转**：`huggingface.co` 全域不可达（`000`），**`hf-mirror.com` 的 `resolve`+Range 反而可用（206）** ⇒ 分流规则改「镜像优先」。新增 **P51（混合拼写容错）/ P52（像素头）**。详见报告 18.42 节 |
| **第 32 轮 · 2026-11-26 06:30 夜间知识同步（P44 第③前置判决 + 时调制剪枝两件拒载 + VAE int8 第三盲区）** | ✅ **完成（P39 无头 CLI 第 9 次完整链路：06:30 槽准时触发，守卫 R=32）** | 上游静默第 8 日（HEAD `a6a1f53` 距 commit ≈ **3.4 天**；release v0.1.110 落后 **26 天**；issue 14 全开且 #59/#58/#56/#55 均 0 评论；**PR=0**；**273 star** 不变）。**★★★ K212 P44 第③条前置判死**：Fusion pruned 逐模块 alpha **全体等于 rank**（adaln 32/32、out_proj+fc1+fc2 320/320、qkv 960/960）⇒ **`mul ≡ 1.0`，无需折算** → **P44 降为 2 条前置**（下载 + 改 `video_shift`）；**★★ K213** AdaLN 修正是「`diff_b` + LoRA 因子」分工（51 个 `diff_b`、**0 个 `.diff`**），与本机 `bind_pruned_adaln_` 契约吻合；**★★★ K210 WaveCut 时调制剪枝成独立工艺线**（H3-Image 135→94 GB 逐像素相同；ComfyUI 参考图路径 66.3→40.2 GB，作者 5/5 pixel-identical）；**★★★ K211 但两个 WaveCut 件本机都拒载**——**无前缀 + 无 `adaln_t_table` + AdaLN 宽 8 + 极窄 `time_embedder`**，`comfy_saved` 两条判据全不满足 → 新增「**第 5 类看着像 H3 打不开**」（one-hot 剪枝形态）；**★★★ K214 `pruned_w6a8` 双拒**（`format=w6a8_int8 group_size 32` 按名拒 + K/32 块 scale 按布局拒）；**★★★ K215 社区融合 int8 基座首次契约全符合**（Coffmeteor 932 tensors / 全前缀 / `adaln_t_table` / 逐行 `weight_scale` / ConvRot 256）**但属真人素材，只记存在性**；**★★★ K217 VAE int8 是本机第三条量化盲区**（VAE 走 `.scales`/`.biases` 仿射量化，不认 ComfyUI `.weight_scale`/`comfy_quant`，失效形态是**把 I8 码当值**，比 K199 静默跳过更危险）→ 新增 **P48**；K216 ref LoRA 路线、K218/K219 生态快照。详见报告 18.41 节 |
| **第 31 轮 · 2026-11-26 04:30 夜间知识同步（2K 后处理通路 + int8 适配器盲区 + 换编码器期望下调）** | ✅ **完成（P39 无头 CLI 第 8 次完整链路：04:30 槽准时触发，守卫 R=31）** | 上游静默第 7 日（HEAD a6a1f53 ≈ **2.4 天**；release v0.1.110 落后 **25 天**；issue 14 全开且 #56/#59 `updated_at == created_at` = **零触碰**；**PR=0**；**273 star** 不变）。**★★★ K198 本机 2K latent-upscale 链路早已完整**（`latent-upscale` stage + 3D-conv 网络 + catalog 两条条目），社区 SOLRICKS 件只是官方 bf16 的 **F16 转存（322 tensors / key / shape 全同）** → 「本机不支持 2K」作废；**★★★ K199 int8 适配器因子零支持且静默**（`runtime-lora.cc` 只认 BF16/F16/F32，`format_of("I8")=kNone` → `_skipped`）→ 新增 **P47**；**★★ K200 `alpha` 有两种互斥语义**（K188 整数倍率 128/8 vs SOLRICKS 量化 scale 3.96e-4）；**K201** SOLRICKS 量化代价 median 0.0824 / max 0.2841；**★★★ K202/K203 第二个换编码器方案 Qwen3.5-9B**（投影带 MLP 残差 + rank32 LoRA）但作者自评**成片 PSNR 仅 14.764 dB** → P46 期望下调；**K204** 两个 Fused 全量 pruned diffusers 仓（分片、无 `adaln_t_table`、AdaLN 烘进 `folded_bias`）本机打不开；**K205** 官方 pruned 基座旁挂 `adaln_affine`（`adaln_basis [8,2688]`）本机 grep=0；K206/K207/K208。**冲突①：P44 前置①（清 18.3 GB 半成品）作废**（磁盘 37 GiB、无 `.part`）→ P44 降为 3 条前置。详见报告 18.40 节 |
| **第 30 轮 · 2026-11-26 02:30 夜间知识同步（官方蒸馏配方 + alpha 语义换槽陷阱 + ClipProj 契约判定）** | ✅ **完成（P39 无头 CLI 第 7 次完整链路：02:30 槽准时触发，守卫 R=30）** | 上游静默第 6 日（HEAD a6a1f53 = 距 commit **2.36 天**；release v0.1.110 落后 **24 天**；issue 14 全开；**PR=0**；**273 star** +3）。**★★★ K186/K187 LightX2V 官方发布 H3 蒸馏 best practices**（`7fc25cd` / PR #1730，双任务双阶段，**FL2AV shift 6/3、Ref2AV shift 12/3**，dCM 1500 iters LR 2e-5 → PDMD+GAN 3000 iters）；**★★★ K188 4 步家族 v1.2/v1.3 的 `__metadata__.alpha` 从 128 → 8**（形状全同、强度 1/16）→ **K151 收窄**；**★★★ K189/K190 ClipProj**（sd.cpp 已实现，4B 编码器替 32B，15.7→4.5 GB）但**本机 connector 四条契约全不符** → 新增 **P46**；**K191 Fusion pruned 4/8 步同头不同体**；K192 社区 GGUF 家族（本机无路径）；K193 tuned int8 键集全同但 5 处 graft；**K195 P45 措辞修正**（fork 停在 10-21，需 rebase 而非「点 Merge」）；K196 sd.cpp RelayVSR KV graph-cut。详见报告 18.39 节 |
| **第 29 轮 · 2026-11-25 06:30 夜间知识同步（本机二进制实装确认 + W4A8 混合档 + VSA 缺口分级）** | ✅ **完成（P39 无头 CLI 第 6 次链路：06:30 槽准时触发；04:30 段未 sync 未推进，本轮补完闭环）** | 上游零增量（HEAD a6a1f53 = 距 commit **2.81 天**；release v0.1.110 落后 **24 天**；issue 14 全开 0 回复；PR=0；**270 star** +1）。**★★★ K178 本机 11-14 构建的 `libvpipe.0.dylib` 早已含 `h3_adaln_pruned_f16` / `w4a8_to_i8`** → 「本机不支持 pruned/W4A8」注销；**★★★ K179 Kijai `pruned_w4a8_mixed` 仅 10.96 GiB**（vs Comfy-Org int8 19.53 GiB）→ P44 下载量砍 47%；K180 同家族两种量化记录布局；**★★★ K181 FastH3-VSA 权重 21.33 GiB 已落地，但 issue #56（Able to merge 34 天）未合 → 本机整文件拒绝**；K182 官方仓误合/revert；K183 Comfy-Org 收 ControlNet Union；K184 社区 latent 域时间修复（待复现）。**新增 P45（VSA 跟踪）**；**修技能包分叉坑**（18.38.6 坑①）。详见报告 18.38 节 |
| **第 29 轮 · 2026-11-25 04:30 夜间知识同步（Turbo Fusion 融合适配器 + 本机 pruned 通路分层）** | ⚠️ **知识已并入、该槽未闭环**（04:30 槽准时触发但 `Upstream response stream was interrupted`，cb_exit=0 假成功、round 未推进、未 sync；K168–K177 由当日 06:30 补跑一并同步） | 上游静默第 5 日（HEAD a6a1f53 = 距 commit 1.77 天 / release v0.1.110 落后 **24 天** / issue 14 全开 / PR=0 / 269 star）。**★★★ K169「Turbo Fusion」**：LightX2V + Pika Flex + Larry v4 合成单 LoRA，4/8 步共用配方，**video shift 12**（与本机现役 6.0 冲突）；**★★★ K170/K171「pruned 通路分层」**：设 8 宽 + `.diff_b` 在本机可读（源码三道门逐一核对），只有 16 宽（H3-Tiny）被拒 → **K163 收窄**；K172 pruned_int8 19.53 GiB；K173 文档已把 pruned 写成一等支持；K174 catalog 仍无条目；K175 Lite r32 谱能量≠画质；K176 社区自建融合成惯例。**新增 P44（Fusion-pruned 本机实测，下轮首选）**。详见报告 18.38 节 |
| **第 28 轮 · 2026-11-25 02:30 夜间知识同步（H3-Tiny INT8 权重头零下载实测 + 上游第 4 日静默）** | ✅ **完成（P39 无头 CLI 第 4 次完整链路：02:30 槽准时触发、检索→固化→报告→sync→release 闭环）** | 上游静默第 4 日（HEAD a6a1f53 满 2 天未动、release v0.1.110 落后 **24 天**、issue 14 全开、PR=0、269 star 逐位同上轮）。**★★★ 本轮方法突破：用 HTTP Range 只读 safetensors header（0 下载）**——K162（H3-Tiny 四个 INT8 文件的 42 块 / `adaln_t_table [1025,16]` / 14B INT8 FFN 9984 / FewStep 双段低秩全量结构）；**K163（本机 pruned AdaLN 硬 gate：`time_dim != 8` 即 fail，非「缺 catalog」而是「loader 不认」）**；K164（14B INT8 9984 ≠ bf16 9792，ConvRot group 256 对齐）；K165（Tiny17B 与官方 pruned 50 块仅差「块数+曲线宽」两处）；K166（H3-Tiny 走 50 步/shift12，与本机 4/8 步不同赛道）；K167（LightX2V #1735 RelayVSR x4 显式画布）。P42 前置重写。详见报告 18.37 节 |
| **第 27 轮 · 2026-11-25 00:30 夜间知识同步（上游第 3 日静默 + 官方迭代方向量化）** | ✅ **完成（P39 无头 CLI 第 3 次完整链路：00:30 槽准时触发、守卫 RUN/R=27、检索→固化→报告→sync→release 闭环）** | 上游静默第 3 日（HEAD a6a1f53 两天未动、release v0.1.110 落后 **24 天**、issue 14 全开 0 回复 0 处理、PR=0、269 star）。K155（★★H3-Tiny 剪枝家族：AdaLN rank8 + 删 8/50 块 + FFN 9792，17B 不训练可用，INT8 18.1 GB）；K156（★★**官方 4 步线 10-20 后 36 天冻结、8 步线 v1.2 结构性变更不可换槽**）；K157（★★**本机 catalog 无 Tiny/causal 条目**）；K158（★LightX2V 因果流式音频历史 9 chunk）；K159（★ComfyUI MPS warp 绕法可迁移）。新增 **P42**。详见报告 18.36 节 |
| **第 26 轮 · 2026-11-24 06:30 夜间知识同步（P39 无头 CLI 首次跑完整链路）** | ✅ **完成（P39 实测第 5 次成功：检索→固化→报告→sync→release 全链路在无头 CLI 内闭环；04:30 槽第 4 次实测因流中断失败，兜底正确不推进）** | 上游第 2 日静默（HEAD a6a1f53、release v0.1.110 落后 22 天、issue 14 全开、PR=0）。K148（静默复核）；K149（★a6a1f53 行数口径冲突 19494 vs 17617）；K150（权重仓 1.79M 下载/75.8 GB/8 天未更新→无 v1.4）；K151（★★4 步全版本字节同构→v1.3 可原槽 A/B）；K152（★★社区「4 步不够」口径，与本机静态夹具冲突）；K153（★★DWD 原论文 arXiv 2611.22287：warping −23%、FID 1.55→1.43）；K154（★★★P39 04:30 失败/06:30 成功的对照实证）。详见报告 18.35 节 |
| **第 25 轮 · 2026-11-24 00:06（用户手动触发 00:30 槽失败 → 主对话代跑）** | ✅ **完成（★★★ 首次 daemon.log 级坐实「会话空壳/unknown_interrupted」根因：非配置/非脚本错，是自动化会话被主对话抢占中断；force→检索→固化→sync→release 全链路代跑闭环）** | 上游静默约 14h（HEAD a6a1f53、release v0.1.110、issue 14 全开零回复、PR=0）。K139（会话空壳日志实证）；K140 FlashGen 4-step LoRA（VSD rank64+base_schedule）；K141 Character Swap LoRA V1.5；K142 Turbo 三档耗时+双 shift 印证；K143 vLLM 双分区（本机不采信）。K140–143 社区二手待复现。详见报告 18.29 节 |
| **第 24 轮 · 2026-11-23 23:55（4 槽立即运行/自动运行可执行化 + 逐个测试 + 用户修正去重）** | ✅ **完成（★★★ nightly_guard.sh：判断逻辑从 prompt 文本升级为可执行+可测；4 槽 × 4 场景测试全通过；★ 23:55 按用户要求去掉「今天已跑跳过」，点击/到点均执行）** | 上游静默约 6h（HEAD a6a1f53）、release v0.1.110。K136/K137（issue #59 RelayVSR_X2 原生 2× 未合入）、K138（守卫脚本）。**修正后语义**：4 槽独立执行，仅并发锁(exit=11)拒绝，否则 check/force 都 RUN(0)；last_run 仅审计。修两处 bash 坑。详见报告 18.27 + 18.28 节 |
| **第 44 轮 · 2026-12-01 01:09 夜间知识同步（02:30 槽）** | ✅ **完成（★★★ CodecOPSD-H3 条件 token 剪枝家族 + 本机「字节认/机制不认」判决）** | 检索 11 类源（GitHub API ×4 + arXiv 原文 + 深度解读 + HF 镜像读头 + HF tree/Space + ComfyUI Wiki ×2 + 社区生态 ×3 + 本机源码树 + 去重）。**增量 K337–K343**：CodecOPSD 用 H.264 运动矢量/残差砍条件 token（每 token 32×32×8 帧）+ on-policy 自蒸馏，与 σ 轨迹/量化正交（K337）；作者自报砍 66% token / 2× / KV−73% / 旗舰 8.4×（非本机复现，K338）；★★★ 本机判决 LoRA 字节认（`model-catalog.cc:2870` target 同构、`transformer_ref` 已识别）、剪枝预处理器零支持（`grep codecopsd|token_prun` = 0）、需 48–80 GB CUDA（K339）；激进剪枝代价（K340）；上游第 12 日静默 star 275→280（K341）；TaoMate 已 catalog / Wuli Turbo / Sakura GGUF 生态登记（K342/K343）。**实验**：无（预处理器缺席 + 无 CUDA，不可复现）。详见报告第 **18.54** 节 |
| **第 23 轮 · 2026-11-23 23:20（04:30 槽故障诊断后手动补跑）** | ✅ **完成（★★★ 上游 a6a1f53 重大增量 +17617 行：vpipe 原生 pi-H3 2/4 步适配器 + DWD 免解码 + LoRA 训练）** | 04:30/00:30 槽今天未触发（会话空壳/无文件，非配置错误=本机调度架构限制）→ 手动补跑。增量 K127–K135：HEAD d347808→a6a1f53（11-23 17:54）；pi-H3 适配器原生进主仓（K128）；DWD 落地 f32 0.0053（K129）；train-lora + 调制表折叠 26GB→174MB（K130/K131）；Dials（K132）；三处内存记账修正（K133）；8 条新流水线（K134）；release 仍 v0.1.110 差距扩大（K135）。**★★★ 推翻 K121**（「上游零迹象」寿命仅 1 天）。详见报告 18.26 节 |
| **2026-11-23 21:23 续作（768p Negative + RelayVSR 保真重制）** | ✅ **完成** | 768p 重生成换场景且同尺度清晰度 −32.6%（K123，不交付）→ RelayVSR 2× 保真重制 960p（16.6s，锐度×2.7，同场景，K124，交付）→ ★★★ P33 判据重大修订：周期脉动源片固有非超分引入（K125/K126），绝对阈值作废改比值判据。详见报告 18.25 节 |
| **第 22 轮 · 2026-11-22 10:38 夜间知识同步（手动触发·双槽位精简后验证轮）** | ✅ **完成（★★★ pi-H3 权重按承诺窗口发布：2/4 步 + 免 VAE 解码器 DWD；上游 vpipe 完全静默）** | 检索 6 类源（GitHub API ×5 含 PR search 复核 + HF 模型页全文 + ComfyUI-piFlow changelog + ModelScope API + WebSearch ×4）。**增量**：① **K117 pi-H3 已开源**（Lakonik/pi-H3，11-21，4 适配器 + INT8 ConvRot，继承 H3 社区许可）；② K118 ComfyUI-piFlow v1.4.0 支持 + 作者警示 Comfy 路线质量劣于 diffusers；③ K119 LakonLab v0.3.0 + 3090 实测基准（768p 5s=38.5s@2步INT8）；④ K120 Suno H3Move 上线 + H3 生态规模量化（100 天 1400+ 衍生 / 1.4 亿次下载）；⑤ K121 上游零增量（HEAD d347808 / PR=0）；⑥ K122 ModelScope 基线维持。**实验**：无（pi-H3 复现需 LakonLab 栈，登记待验证）。详见报告第 **18.24** 节 |
| **第 21 轮 · 2026-11-22 01:00 夜间知识同步** | ✅ **完成（上游 d347808 + h3.c 对比表进 README 门面，本机同档官方口径 5m29s 首次落表）** | 检索 10 类源。**增量**：① HEAD→`d347808`（LLM/VLM 侧，视频线零变化）；② h3.c 对比表进 README 门面：M5 Pro 24GB VPIPE 5m29s vs h3.c 7m11s（快 24%，本机同档）；③ 该表历史上有过口径刷新（引用必须带 commit/日期）；④ #59 已实现但未关 issue。**实验**：无（P30 留待 02:30/04:30 时段）。详见报告第 **18.23** 节 |
| **第 19 轮 · 2026-11-21 06:30 夜间知识同步** | ✅ **完成（ABI 8 契约确认 + SenseNova/Ming 插件特性盘点 + 上游静默 4 日）** | 检索 6 类源。**增量**：① 确认 SenseNova/Ming 插件需 ABI 8；② 发现 i8_gemm 加速投影层 1.46x 但受限于 I/O；③ 确认 Ming-Image 通过 prompt 触发 RGBA 通道。**实验**：无。详见报告第 **18.19** 节 |
| **第 20 轮续作 2 · 2026-11-21 21:15 P32 RelayVSR 2× 真值对照判决** | ✅ **完成（P32：2× 档 =「向真值收敛的欠估增强」纹理量 = 真值 0.785×，与 4× 的 1.76× 编造方向相反）** | P22 同源猫片三臂 640×384 对比；SSIM(B vs 真值)=0.9015 / 锐度 = 真值 91%；逐位确定性第二素材复证；15 帧周期检验 25 帧素材统计功效不足 → P33 改 ≥45 帧。详见报告第 **18.22** 节 |
| **第 20 轮续作 · 2026-11-21 19:10 P29 RelayVSR 2× 真机判决** | ✅ **完成（P29：2× 跑通 0.12s/帧 + 逐位确定性 + 细节 +184% 但 frame diff +18.3%）** | 权重 5.29 GB 下载（ModelScope Comfy-Org/RelayVSR 子目录）；124 帧超分 14.6s，峰值 7153 MB；纹理量 33.0→93.6 (+184%)、纹理/噪点比 130.2；**autotune:false 逐位复现成立**（修订 13.5）；15 帧周期脉动疑似（peak 1.43 未过线）。详见报告第 **18.21** 节 |
| **第 20 轮 · 2026-11-21 17:26 夜间知识同步（02:30 时段补跑）** | ✅ **完成（上游静默被打破：d72c22f 三大变更 + P28 调度器端口判决）** | 检索 8 类源。**增量**：① 上游新 commit `d72c22f`（114 文件 +50265 行）：RelayVSR 原生 2×（#59 落实，int8 档 4.3 GB）、H3 接入 ComfyUI 四种 flow 调度器（iport 4 真读）、`lcm`≡`dmd`（印证 P18）；② **P28 实验**：scheduler 端口生效，sgm_uniform HF jitter −3.77%（不作为沸腾解法），σ 网格细扰同场景（首帧 SSIM 0.952）；③ **跨 build 锚点作废**：d72c22f 上历史锚点逐位不同（首帧 SSIM 0.344=换场景），新 build 自身确定性成立。详见报告第 **18.20** 节 |
| **第 18 轮 · 2026-11-21 04:30 夜间知识同步** | ✅ **完成（P13b 终审判决 + 核心仓库 5 日静默确认 + 磁盘空间回归）** | 检索 21 源。**增量**：① 确认 `er_sde` 对 H3 视频稳定性有负面效应 (+12.09% jitter)；② 确认主仓库核心 ABI 已锁死，功能外溢至插件。**实验**：P13b (5 臂)。详见报告第 **18.18** 节 |
| **第 17 轮 · 2026-11-21 02:30 夜间知识同步** | ✅ **完成（上游 5 天代码静默确认 + 插件解耦架构定论 + P17 补偿预研）** | 检索 5 源。**增量**：① 主库连续 5 天零提交，架构进入插件扩张期；② P17 Gain/Bias 补偿路径确立。**实验**：无。详见报告第 **18.17** 节 |
| **第 15 轮 · 2026-11-20 19:15 夜间知识同步** | ✅ **完成（LTX-2.5 插件发布 + 潜空间 2x 超分路径确认 + 官方性能 5分00秒 判决）** | 检索 5 源。**增量**：① vpipe-ltx-2.5 插件正式支持 22B 模型；② 确认潜空间 2× 超分 (26.9 dB) 高保真路径；③ 官方 M5 Pro 实测 H3 124帧 仅 5分00秒。**实验**：无。详见报告第 **18.15** 节 |
| **第 14 轮 · 2026-11-20 04:30 夜间知识同步** | ✅ **完成（VPIPE 基准对账 + SLA 机制拆解 + 磁盘红线触发）** | 检索 12 源。**增量**：① 确认 VPIPE 胜 h3.c 21-25% 旗舰性能；② SLA 稀疏注意力提速 2.5x 机制拆解；③ 确认磁盘 4.2G 触发红线。**实验**：无。详见报告第 **18.14** 节 |
|---|---|---|
| **第 10 轮 · 2026-11-19 21:00 夜间知识同步** | ✅ **完成（M5 加速开关发现 + 上游静默期确认 + 性能基准刷新）** | 检索 5 源。**增量**：① 发现 i8_gemm/sage_attn/sol_attn 等 M5 专项优化；② 确认 M5 Pro 性能基准 5m00s (124f)；③ 上游 3.5 天零提交。**实验**：无。详见报告第 **18.11** 节 |
| **第 9 轮 · 2026-11-19 20:55 夜间知识同步** | ✅ **完成（SLA 生态发现 + vpipe 适配缺口确认 + 上游静默期确认）** | 检索 8 源。**增量**：① 发现 SLA (Sparse-Linear Attention) 4步 768p 路线；② 确认 vpipe 暂无 SLA 算子；③ SiliconFlow API 确认忽略 negative_prompt。**实验**：无。详见报告第 **18.9** 节 |
| **第 8 轮 · 2026-11-18 23:50 夜间知识同步** | ✅ **完成（vpipe 支持 DiT 分布式运行 + H3 索引修复 + PDD 规约固化）** | 检索 5 源。**增量**：① vpipe 支持多 Mac 拆分 DiT 推理；② 修复 150k+ 行长序列索引溢出；③ PDD 采样器必须固定 euler/CFG 1.0；④ lightx2v 768p 官方 shift 修正为 6.0/3.0。**实验**：无。详见报告第 **18.8** 节 |
| **第 6 轮 · 2026-11-18 12:56 夜间知识同步（P22 判决，原误标为第 8 轮 23:50，2026-11-27 校正）** | ✅ **完成（★★★ P22 判决：FlashVSR 原生 Metal 4× 超分真机跑通 + 「它是细节生成器，不是保真放大器」）** | 检索 **18 类源**（GitHub API × 5：commits/releases/**issues+PR**/**branches**/**owner 全部仓库** + ModelScope API × 2 + **本地源码 × 5**：`flashvsr-model-config-stage.cc` / `flashvsr-src-encoder-stage.cc` / `flashvsr-family.h` / `model-registry.cc` / `flashvsr-src-encoder` + 上游官方文档 × 2（`platform.minimax.io` 模型页 + self-host 指南）+ SiliconFlow 公告 + 社区 × 10）。**上游仍零增量**（HEAD `4dc36b7` / release v0.1.110 / 31 issue / **0 PR** / **1 branch** / #55 开放 30 天 0 评论）；ModelScope `lightx2v/Minimax-h3-Turbo` 仍 31 文件 / 26 safetensors。**★ 四个关键增量**：① **★ P22 判决（见下）**；② **★ MiniMax H3 Max = fal.ai 托管、权重未开源**（官方模型页 + 3 源印证）→ 「生态有」但只有托管形态；③ **★ SiliconFlow 2026-11-10 上线 MiniMax-H3 官方 API**（`duration` 5–15 s / `resolution` 480p|768p / `images` 用 `role`），且 **`negative_prompt` / `image_size` 传入不报错但被忽略** → **跨生态印证「静默失效」是通病，不是 vpipe 专利**；④ **★ 官方 self-host 指南明写 H3 部署基线「excludes H3-Context-IR and the complete 2K Workflow」** → **第 1 轮「2K 未开源」是官方口径，不是本实验室的悲观**。**实验（P22 · FlashVSR v1.1，25 帧 / 1280×768 / 45.5 s）**：**★ 本实验室第一次真机跑通上游自带原生 Metal 视频超分**（拖了 3 轮，本轮磁盘回升到 32 GiB 才解锁）。**★ 三条量化判决**：**① 它确实生成了插值给不出的细节**（纹理量 13.00 → 163.80 = **12.6×** / +1160%，且纹理/噪点比 153.7 **高于**真值 144.3 → 是结构化毛发纹理不是噪点）；**② 但它不是「还原」而是「编造」**（对原始 768p 的 SSIM **比纯插值低 0.0506**、PSNR **低 4.05 dB**；真值纹理量的 **1.76×** 就是编造量）；**③ 代价是时序不稳**（frame diff **+37.4%**，HF jitter 0.3066→0.3410，**比真值本身还高 6.1%**）。**★ 复现性判决**：`framemd5` **不同**（不逐位相同）但**指标漂移 ≈ 0**（+0.02%/0.00%/+0.01%/−0.00%）—— 原因：**flashvsr 家族的 sampler/scheduler/negative 全部惰性** → **`autotune` 无可调对象、日志无回显** → **修订第 3 轮 11.1 的适用范围**。**★ LFM3-VL 复核**：Q1场景 ✅ / Q2 纹理粗判 **❌ 说反了**（已知缺陷 ② 再现）/ Q3 1:1 判读 ✅ **正确指出「原图里没有的、像 AI 编造的纹理」** / Q4 运动漏检。详见报告第 **18.6** 节 |

### 待验证登记（第 72 轮收尾槽 · 2026-12-11 02:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P161 ★★ ReFrame 修补 LoRA 只跑绑定（新，零生成 ≈15 min）** | 低（先证「可绑定」，不求出片） | 596 MB `ReFrameVideo-H3-LoRA-v1.safetensors`；磁盘 ≥15 GiB（当前 49 GiB，紧） | **K583**：kohya 扁平拼写 `lora_unet_blocks_{0..49}_attn_{qkv,out}_proj` + `mlp_fc{1,2}`，200 模块全 **rank 32 / alpha 32.0 ⇒ mul≡1.0**（8/8 实读）。**判据**：日志 `bound N modules` 应为 200（≤200 即列出未命中项）；本机 `grep -rln inpaint repo/vpipe` = **0** ⇒ **不跑出片、不建 pipeline**，只验绑定 |

### 待验证登记（第 72 轮 · 2026-12-11 00:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P158 ★★★ `keyframes_with_references` 三入口复现（新，需选件 + 磁盘）** | **高（本机整条能力缺失，非参数缺口）** | 本机 `grep keyframes_with_references` = **0**；需 ref2va pipeline + 一张参考图 + 一段 22 帧 guide（guide 需先有上一段 clip） | **K571/K572**：新键默认 off，feature `minimax-h3-keyframes-with-references/1`，布局 `[text\|reference blocks\|anchors\|guide video\|guide audio\|target audio\|target video]`。上游三级实测（M5 Max）：**末帧 28.0 dB 成立 / guide 接缝 25–26 dB、光流 0.2–0.3 px、画幅 1.000、比「尾部当参考视频」省 15% / 只有首帧时 12 dB（无参考 30 dB）**。**判据**：按槽位分别出数，**不可把末帧结论推广到首帧** |
| **P159 ★★ 本机 `audio_sigmas` 输入缺失对账（新，零下载 ≈10 min）** | 中（`audio_sigmas` 只能报不能设） | 无（读本机 `minimax-h3-model-config-stage.cc` 键表 + `minimax-h3-denoise.h/.cc`） | **K574**：本机 `audio_sigmas` 仅 `StepReport`（`denoise.cc:992` 赋值、`.h:121` 成员），**无 config 入口**；上游新键要求「点数 == 视频点数、必须以 0 结尾、起点不得低于 1」，优先级 `scheduler-select` > model config > 模型默认，feature `sigmas-as-run/1`。**判据**：数出本机缺的入口点数量（预计 3 处：键表 / config 结构 / denoise 入参） |
| **P160 ★★ `minimax-h3-parts/1` 三键的「不回退」语义对齐（新，零下载 ≈15 min）** | 中（P141 同族设计原则） | 无 | **K573**：`text_encoder_dir`/`video_vae_dir`/`audio_vae_dir` 设了非空 ⇒ **只用那里**，root 副本不加载不计入；找不到 ⇒ **加载期硬失败并点名键与路径**；`text_encoder_dir` 优先于 `encoder_dir`；P-H3-Image 三键全不读、MiniMax-H3-Image 只读 text。**判据**：本机 `grep text_encoder_dir` = 0，需评估「硬失败 vs 回退」哪一种更符合本机 P141 的「找不到必须响亮」 |

### 待验证登记（第 61 轮 · 2026-12-04 06:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P139 ★★ 「H3 四段共享下载 + `generate_at: asked` 配置先行」本机可行性登记（新，中）** | 中（需 66 GB DiT，本机 24 GB 跑不动） | ⛔ 磁盘 65 GiB 够但内存不够；需先确认本机 catalog 是否已有 `inside`/`shares` 声明 | **K467/K468**：valtz `d3d7b76d` 把 H3 拆四段（TE 66.7 / FL2VA 66.3 / Ref2VA 66.3 / VAE 11 GB），`inside` 声明共享件只下一份；`generate_at: asked` 让配置先落库、DiT 推迟到生成时下载。⇒ 本机若照抄，**必须同时改 catalog 四段记录与 `model-remove` 的 `remove_all`**（K426：删一段会连带删共享件）。零下载侧可先做「catalog 只读核验 + 配置先行不拉权重」的纯设计验证，无需真下载 |
| **P147 ★★★ AppleDouble 伴生文件守卫（新，第 65 轮 04:30；≈30 行，零下载零编译）** | **高（上游已有现成实现，本机 28 处全无防护）** | 无 | **K515**：上游 `bbfa4119` 新增 `common/fs-scan.h`，`is_appledouble(p)` = 文件名以 `._` 开头；头注释明写 **exFAT（出厂外置 SSD 默认格式）/ FAT32 / 网络共享上每个文件旁都有 `._<name>` 伴生体，带同样扩展名却不是那个文件**（`._model-00001-of-00002.safetensors` not a shard），**且目录列举顺序未定义，可能排第一**。本机 `grep -rin appledouble` = **0**，而 `extension() == ".safetensors"` 扫描 **28 处**（`model-detect.cc:1081`、`generate-video-stage.cc:2402/3976`、`model-memory.cc:288`、`model-registry.cc:205/219`、`latent-upscale-stage.cc:239`、`llama3/metal-llama-weights.cc:618/658`、`moss/metal-moss-codec.cc:42`、`krea2/metal-krea2-calibration.cc:124`、`qwen-image/…calibration.cc:74` 等）。**做法**：抄 `is_appledouble()`，在 28 处扫描点加守卫（优先 `model-detect.cc` / `model-registry.cc` / `generate-video-stage.cc`），加单测：目录放 `._x.safetensors` 与 `x.safetensors`，断言选中后者。★ 验收：单测通过 + `grep -c appledouble` ≥ 28。★ **典型症状**：外置盘上「文件明明在却加载失败 / 形状不符 / 随机性选错件」 |
| **P148 ★★ pi-H3 覆盖件的「常驻 vs 峰值」记账（新，第 65 轮 04:30；零下载 ≈20 min）** | 中（防把「省 2.7 GB」当成净收益） | 无 | **K519**：DWD 解码阶段 **3.1 GB** vs 同图走 VAE **5.8 GB**（832×480×73），但 **覆盖件 2.2 GB（DWD 四块 bf16）+ AdaLN 差异 ≈175 MB + pixel head 1.1 GB 都要常驻** ⇒ 若只比「解码阶段」会得出「DWD 省 2.7 GB」的错误结论。**做法**：`model-memory` 的输出把「常驻覆盖件」与「阶段峰值」分列两项，并对 DWD 图给净收益公式。★ 验收：报告里两项分列、净收益可算 |
| **P149 ★★ H3 的「tile 级降级重试」评估（新，第 66 轮 02:30；评估型，零下载 ≈20 min）** | 中（本机只有同形状重试，无「换小形状」这一维） | 无 | **K525**：sd.cpp #2541（12-06T16:46 合入）把 H3 的 OOM 恢复做成**四态失败分类 + 阶梯降级**：`AllocStatus{Success,Failed,AllocFailed,DeviceAllocFailed}`，`backend_alloc_failure()` 对 CPU 给 `AllocFailed`、其余给 `DeviceAllocFailed`，**重试循环只认后者**（主机分配失败重试无意义）；阶梯 `0(整图)→largest→max(smallest,cur/2)→…→smallest→0`；尺寸 `tile_alignment 256`、`max_tiles=(3×131072/2)/(80×50)=49`、`min_rows=⌈tokens/(full_tiles×256)⌉×256`、`max_rows=max(4096,min_rows)`；注意力侧 **K/V 全序列（`ggml_set_rows` 写进全序列 FP16 池）、只切 query**、`tiled_kv_scale=1/128` 防 FP16 溢出（scale 先除后乘回）、`TokenTileHint{shape_key,budget,rows}` 缓存让失败成本只在第一次。**本机对照**：`set_rows`/`tiled_flash`/`AllocStatus` **全 0**，本机内存策略是**流式块驻留**（`_stream_blocks`+`_resid`+`WiredPool::retry`），是**同形状**重试。**做法**：先出清单——本机 `h3_ane_bytes_()` / `streaming_floor_bytes()` 两处预算 vs 实机 24 GB，哪些形状「整图放不下且流式也救不回」；**只在清单非空时才动代码**，照抄四件（四态、阶梯、256 对齐 + 节点预算、K/V 全序列 + 预缩放）。★ 验收：清单落盘 + 若有场景则给出「降级后仍成功」的日志证据（含每次 tile 行数） |
| **P145 ★★★ pi-H3 1.5 契约落地（新，第 64 轮 02:30；需 ~1 GB 下载 + 重编译）** | **高（社区侧 12-05 已发，本机整条链路缺失）** | 本机镜像 `d72c22f` 的 `grep pi_flow` = **0**；须先快进到 `bbfa4119` 并重编译；磁盘已解禁（89 GiB） | **K503/K504**：1.5 与 1.0 **header 完全一致**，只能靠 `audio_proj_out.bias` 的 64 字节 SHA-256 区分（上游 `kKnown` 四值）。**零成本前置**：先只拉 1.0/1.5 各一个适配器，读该张量算 SHA-256 比对四值 ⇒ 不做这步无法确认「header 相同」这个前提。★ 验收：1.0 与 1.5 各识别出正确的 (steps, release)，且 1.5 的 4 步视频 σ 为 `1, 0.96774, 0.90000, 0.66667, 0` |
| **P146 ★★ `adaln_t_table` 重算 vs 读盘对照校验（新，第 64 轮 02:30；零下载 ≈20 min）** | 中（防静默偏离） | 无（用已有 pruned int8 convrot 件） | **K506**：本机 `curve_grid` 曲线表是**现算**（`metal-minimax-h3-transformer.cc:4248` 起按 `G/4` 取 knot + `time_mlp_row_` + silu），`adaln_t_table` 只用于读**形状**（`:691`）与判 ComfyUI 曲线形态（`:653`），**不读存储值** ⇒ 免疫 GGUF 的 F16 dtype 坑，但**若发布版表值与重算不一致本机不会察觉**。**做法**：读表 1025×8 与 `time_mlp_row_` 在同 knot 上的输出比 max 绝对差。★ 验收：max 绝对差有明确上界并写进报告 |
| **P143 ★★★ RelayVSR 脉动周期改判（新，第 63 轮 06:30；零下载 ≈15 min）** | **高（零成本把一条负面判决翻正）** | 无（复用 `p29-armB` 124 帧输出与 `p29_results.json`） | **K493**：本机 `docs/RELAYRVS.md` 两处独立陈述「one frame in every fifteen」+ 阶段注释「a keyframe every `window − 1` frames」+ `window` 默认 16 ⇒ **周期恒 = window−1**。此前 P24/P33/P29 把 `period15` 的 `peak_excess 0.6572 / f_ratio 0.1448` 当「疑似模型缺陷」。**做法**：对同一 124 帧输出按 `window=16`（期望周期 15）与 `window=32`（期望周期 31）各做一次自相关统计，若峰值位置分别落在 15 与 31 ⇒ 周期=window−1 成立，把历史脉动结论统一改写为「窗口结构必然产物」。★ 验收：两个 window 的峰值位置差恰好 = window 差 |
| **P144 ★★ i8_gemm 静默 fallback 可观测性（新，第 63 轮 06:30；零下载 ≈20 min）** | 中（影响所有「开了 i8 却没变快」的归因） | 无（只读源码 + 一次小 shape 单测） | **K498**：sd.cpp #2524（12-04 合）把 INT8 dot fallback **限制在 BLAS 不支持该 shape 时**，即「静默降级不可接受」已成为上游共识。本机 `i8_gemm: true` 与实测加速不匹配时**目前无法归因**（无从区分「shape 不支持」与「kernel 未命中」）。**做法**：核查 Metal 后端 int8 GEMM 在 shape 不支持时的分支，确认是否打日志/计数；若无，加一条 `vpipe_warn("i8_gemm: falling back to f16 for shape ...")` 并计数上报。★ 验收：故意喂一个非对齐 shape，日志出现降级记录 |
| **P140 ★★ Video VAE 缝的可量化判据（新，中；零下载 ≈20 行）** | 中（只在观察到缝时才需要） | **K480**：tela v0.4.5 用 `seam_grad_ratio`（跨 tile 边界的梯度比）把 Voronoi 硬切缝量化出来，修法是 `blend_tiles_2d` 像素域羽化（INT8 对 FP16 PSNR 45.0→≥57.5 dB、SSIM 0.9985）。**本机 `repo/vpipe` 现状**：`grep -i voronoi` = **0**（无 Voronoi 架构），`stitch_tile_(metal-minimax-h3-video-vae.cc:2911)` 有像素域 cross-fade（读邻居**原始**字节、角块混三块），但**权重是线性 ramp**（`:2949 wb=(float)r/ext`、`:2970 wb=(float)x/ext`）⇒ 一阶导数不连续，且**本机没有任何测试能发现它**。**交付物**：`tests/unit-tests/vae_seam.cc` —— 同 latent 分别按「单 tile」与「多 tile」解码，算跨边界一阶/二阶差分比，断言 ≤ 阈值（先测出线性 ramp 的真实值再定阈值；若证明 64 px 羽化下可忽略则关闭此条，否则改成 ease 曲线）。**Why**：这是唯一能在本机复现的「tela 已修、本机未验」的同类问题；不写判据就等于默认线性 ramp 无风险。 |

### 待验证登记（第 59 轮 · 2026-12-04 00:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P120 ★★★ 「quantize 重跑同一输出目录会改写源」** | **最高（零下载 ≈10 min）—— 连续五轮搁置，本轮起列为「必须先做」** | 无 | **K427**。`model-quantizer.cc:148-155` 是 `std::ofstream(path, trunc)`，而 `stages/model-quantize-stage.cc:441` 又用 `create_hard_link` ⇒ 重跑到同一输出目录**必改坏源**。**它是现存数据损坏，不是推测**；造一个小 safetensors 跑一次即可确认，比任何新知识都值钱 |
| **P131 ★★★ 「`payload/scale/scale2` 与 `.zeropoint` 具名拒」** | **最高（零下载，约 8 行）** | 无 | **K443/K446**。**与 P124 / P111 / P136 合并成一次编译（四类具名拒）** |
| **P124 ★★★ 「`smooth_scale` 具名拒」** | **最高（零下载，约 15 行）** | 无 | **K434**；v1.2 起 sfumato 新件仍带 `smooth_scale`（K457） |
| **P136 ★ 「量化件里 `lora_up`+`lora_down`+`rank` 三件套具名拒」（新）** | 低（零下载，约 8 行） | 无 | **K457**：sfumato 新 NVFP4 每线性带 `lora_down/up`（r=32 SVD 残差）+ metadata `svd_rank=32`；本机会把它当**用户 LoRA** 自动发现，**双重计数**（K363 同类）。并入上面那次编译 |
| **P105 ★★★ 「未消费张量报告」** | **最高（根因修）** | 无 | 见第 57 轮；同时挡 K391 / K430 / K434 / **K446 / K457** |
| **P135 ★★ 「alpha 取舍写进日志 + 换槽体检单」（新）** | 中（零下载，约 15 行） | 无 | **K455**：`index_suffix_` 结尾若 `_meta_alpha>0` 且文件内有 `.alpha`，`info()` 一行；并把「有没有 `.alpha` / metadata 是多少 / 两者是否一致」写进技能包换槽体检（六项 → 七项） |
| **P134 ★ 「alpha 合理性 warn」（新）** | 低（零下载，约 10 行） | 无 | **K458**：`v<=0` 或 `|v/rank|>4` 时 warn 一次/文件，**不 fail**（合法件会误杀） |
| **P134b ★ 「2-D 且 N==1 的单行权重不量化」（新，可选）** | 低（约 4 行） | 无 | **K460**：sd.cpp `#2500` 用 `nelements()==ne[0]`；本机 `shape_ok` 只看 `is_2d && K%group==0`，`[1,K]` 会被量化 |
| **P132 ★★ 「`scale` dtype 放宽到 U8-as-E4M3」** | 中（零下载，约 30 行） | ⛔ 必须先 P131 | **K443/K446** |
| **P133 ★★ 「第 8 种 AdaLN 具名判据」** | 低（零下载，约 20 行） | 无 | **K444** |
| **P126 ★★ 「`pre_quant` 的倒数位」** | 中（零下载，约 20 行） | ⛔ P124 | 见第 57 轮 |
| **P128 ★★ 「H3 TP 的 checkpoint 身份校验」** | 中（零下载，约 40 行） | 无 | 见第 57 轮 |
| **P125 ★★★ 「NVFP4 件丢平滑的本机复现」** | 中（**12.5 GB**；磁盘 ≥30 GiB） | ⛔ P124 → P126 | 见第 57 轮 |
| **P127 ★ 「`convrot_w4a4` 与 SVDQuant 四元组的族别收窄」** | 低 | 无 | 见第 57 轮；group 三家 = 256 / **16** / 无（**K454 后再核**：sfumato 新件也是 16） |
| **P121 ★★ 「`model-remove` 按件删 + `record_repo_dir`」** | 中（约 40 行，零下载） | 建议先 P120 | 见第 56 轮 |
| **P122 ★★ 「H3 TP 求和改 CPU 等待」** | 中（单机可改可编，真验证需两机） | ⛔ 先 P97 | 见第 56 轮 |
| **P97 ★★★ 「本机 TP 逐位一致基线」** | **高（零下载）** | 无 | 见第 56 轮 |
| **P123 ★★ 「`partition_of_model_type` 补 `-dit` 两型」** | 中（约 8 行 + 3 单测） | 无 | 见第 56 轮 |

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P131 ★★★ 「`payload/scale/scale2` 与 `.zeropoint` 具名拒」（新，最高）** | **最高（零下载，约 8 行）** | 无 | **K443/K446**：AX8860 两仓用 `payload` / `scale` / `scale2` 装 NVFP4，而本机 `resolve_nvfp4_` 只找 `.weight` / `.weight_scale` / `.weight_scale_2` / `.pre_quant_scale`；TE 侧另有 `.zeropoint` / `.w_scale2_*` / `.w_norm_q` / `.input_permutation`（**都不在 `is_aux_name` 的 12 后缀里**，`fp8-layout.cc:295-306`）。⇒ 现状是 `load_block_` 尾部判空 ⇒ `DiT load failed`，**错误信息指错因**（第 5 例）。修法：在 `resolve()` 的 aux 检查里加两条**具名 fail** —— ① 层旁有 `<layer>.payload` 而无 `<layer>.weight` ⇒「this file stores NVFP4 as `payload/scale/scale2` (axdiffusion); this build reads `weight/weight_scale/weight_scale_2`」；② 有 `<layer>.zeropoint` ⇒「zero-pointed NVFP4 is not read」。**与 P124（`smooth_scale`）、P111（`convrot_w4a4`）合并为一次「具名拒」提交** |
| **P132 ★★ 「`scale` dtype 放宽到 U8-as-E4M3」（新，中）** | 中（零下载，约 30 行） | ⛔ 必须先 P131 | **K443/K446**：`fp8-layout.cc:245` 硬要求 `bi->dtype == "F8_E4M3"`，而 AX8860 的 `scale` 是 **`U8`（E4M3 的位模式）**。⇒ 即使键名改对也会被 dtype 拒。修法：接受 `U8` 并按 E4M3 位模式解读（`to_f32(..., Format::kE4M3)` 已有该路径，`:714`）。**形状与 nibble 顺序已精确吻合**（`336 = 5376/16`、`448 = 7168/16`、`896 = 14336/16`），**这条一开，AX8860 两仓的 DiT 结构上就能读** |
| **P133 ★★ 「第 8 种 AdaLN 具名判据」（新，低）** | 低（零下载，约 20 行） | 无 | **K444**：`metal-minimax-h3-transformer.cc:685-696` 的维度解析全是 2 维表（`adaln_t_table` / `time_embedder.proj_out.weight`）；`[6,50,6,3,5376]` 的件会落到 `cannot read the H3 dimensions off it`（**通用维度错**）。修法：件内有 `blocks` 且 `shape.size()==5` 且 `shape[1] == 层数` 时**具名报「per-layer AdaLN tables are not read」** |
| **P124 ★★★ 「`smooth_scale` 具名拒」（第 57 轮，最高）** | **最高（零下载，约 15 行）** | 无 | 见第 57 轮；**与 P131 / P111 合并做最划算** |
| **P105 ★★★ 「未消费张量报告」（升级，最高）** | **最高（根因修）** | 无 | 见第 57 轮；同时挡 K391 / K430 / K434 / **K446** 四类 |
| **P120 ★★★ 「quantize 重跑同一输出目录会改写源」** | **最高（零下载 ≈10 min）** | 无 | **K427**，**已连续四轮因预算搁置**。`model-quantizer.cc:148-155` 是 `std::ofstream(path, trunc)`，而 `stages/model-quantize-stage.cc:441` 确实 `fs::create_hard_link` ⇒ 重跑到同一输出目录必改坏源。复现用 `/tmp` 独立副本（`cp -al` → 跑一次 → 比对源 sha256），**勿碰现有 out** |
| **P126 ★★ 「`pre_quant` 的倒数位」** | 中（零下载，约 20 行；⛔ 必须先 P124） | ⛔ P124 | 见第 57 轮 |
| **P128 ★★ 「H3 TP 的 checkpoint 身份校验」** | 中（零下载，约 40 行） | 无 | 见第 57 轮 |
| **P125 ★★★ 「NVFP4 件丢平滑的本机复现」** | 中（**12.5 GB**；磁盘 ≥30 GiB） | ⛔ P124 → P126 | 见第 57 轮 |
| **P127 ★ 「`convrot_w4a4` 与 SVDQuant 四元组的族别收窄」** | 低 | 无 | 见第 57 轮；**本轮 K443 再改一次：三家的 group 是 256 / **16** / 无（原记 8 是错的）** |
| **P121 ★★ 「`model-remove` 按件删 + `record_repo_dir」** | 中（约 40 行，零下载） | 建议先 P120 | 见第 56 轮 |
| **P122 ★★ 「H3 TP 求和改 CPU 等待」** | 中（单机可改可编，真验证需两机） | ⛔ 先 P97 | 见第 56 轮 |
| **P97 ★★★ 「本机 TP 逐位一致基线」** | **高（零下载）** | 无 | 见第 56 轮 |
| **P123 ★★ 「`partition_of_model_type` 补 `-dit` 两型」** | 中（约 8 行 + 3 单测） | 无 | 见第 56 轮 |
| **P111 ★★ 「`convrot_w4a4` 具名报错分支」** | 中（零下载，约 10 行） | 无 | 见第 55 轮；**与 P124 + P131 合并为一次提交** |

**优先级（第 58 轮起）**：**P131（最便宜，一次堵三类）→ P124（同批）→ P105（根因）→ P120（现存数据损坏，连续四轮）→ P126 → P132 → P128 → P133 → P125 → P97 → P122 → P121 → P123 → P111**。

### 待验证登记（第 57 轮 · 2026-12-03 04:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P124 ★★★ 「`smooth_scale` 具名拒」（新，最高）** | **最高（零下载，约 15 行）** | 无 | **K434**：`smooth_scale`（BF16 `[K]`，每输入列一个）**不在 `fp8::is_aux_name` 白名单** ⇒ `scan()` 既不当 weight 也不当 aux ⇒ **被完全忽略、不报错**。而 `sfumato-ai/MiniMax-H3-NVFP4` 的 200 层**全部**带着它（K432/K433）。⇒ 在 `resolve()` 的 aux 检查里加：层旁有 `<layer>.smooth_scale` 而本 build 不读时**具名 fail**（「this file is SVDQuant-smoothed; this build does not divide its activations by `<layer>.smooth_scale`」）。**在实现倒数（P126）之前，至少不能静默。** 与 **P111**（`convrot_w4a4` 具名拒）同族，**可合并为一次提交** |
| **P126 ★★ 「`pre_quant` 的倒数位」（新，中）** | 中（零下载，约 20 行；⛔ 必须先 P124） | ⛔ P124（先让静默变响亮，再谈实现） | **K434**：tela 的标定是 `w_smooth = w·s` + 推理 `x / s`；本机 NVFP4 内核槽做的是 **`v0 *= pq[k]`**（`affine_dequant.metal:2444-2447`）⇒ **直译会平方**。修法：给 `fp8::Weight` 加 `pre_quant_reciprocal`（由键名定：`.smooth_scale` ⇒ true / `.pre_quant_scale` ⇒ false），`pre_quant_buffer` 在 host 取倒数后再上传。**不改数值路径的其余部分** |
| **P125 ★★★ 「NVFP4 件丢平滑的本机复现」（新，中）** | 中（**12.5 GB**；磁盘 ≥30 GiB 才做） | ⛔ P124 → P126 | **K433/K434**：只在**源码版二进制**上做（安装版无 `nvfp4_dequant`，会直接拒）。判据 = 同一 seed 与 tela 的参照片做 PSNR（预期明显劣化）→ 加 `1/s` 后是否回到参照。**零成本判据部分本轮已完成**（读头 + 读 resolver + 读内核乘除方向）⇒ **不做下载也能确认「会静默丢 `smooth_scale`」**，P125 只是把它变成可量化的劣化幅度 |
| **P105 ★★★ 「未消费张量报告」（升级，最高）** | **最高（根因修）** | 无 | **本轮升级理由（坑②）**：`scan()` 只把「resolve 成功的 weight」与「`is_aux_name` 认的 aux」当回事，**其余一律忽略**。`smooth_scale` / `q_weight` / `w_scale` 三者都落在这个盲区。⇒ P105 从「MoE 覆盖件的根因修」升级为「**新编码族的通用闸**」，同时能挡 K391（覆盖件）/ K430（配错基座）/ K434（丢平滑）三类 |
| **P120 ★★★ 「quantize 重跑同一输出目录会改写源」** | **最高（零下载 ≈10 min）** | 无 | **K427**，**已连续两轮因预算搁置**。本机 `model-quantizer.cc:148-155` 是 `std::ofstream(path, trunc)`，而 `stages/model-quantize-stage.cc:441` 确实 `fs::create_hard_link` ⇒ 重跑到同一输出目录必改坏源。复现用 `/tmp` 独立副本（`cp -al` 造硬链接目录 → 跑一次 → 比对源 sha256），**勿碰现有 out** |
| **P119 ★★★ 「判活口径」流程修正（补第 2 条）** | 高（零成本，写进每轮模板） | 无 | **K436**：静默必须拆成**两个数** —— ① 代码侧**距末次 commit 的小时数**；② issue 侧**距最近 `updated_at` 的天数**。本轮实例：代码 **11.7 h**（夜间空档，**非静默**）／ issue **25 日**。**混成一个「静默 N 日」是本轮之前的常态写法** |
| **P127 ★ 「`convrot_w4a4` 与 SVDQuant 四元组的族别收窄」（新，低）** | 低（只影响对账口径） | ⛔ 无 | **K435**：`convrot_w4a4`（单 weight + 行标量）/ `h3_svdquant_w4a4_v1`（5 键，F16 组尺度 + 平滑 + r32）/ ModelOpt `nvfp4`（4 键，K/16 + F16 单标量）是**三族**，此前的「4-bit 家族」是过度概括。⇒ **「第 10 个量化家族」应写成「第 10 族（`convrot_w4a4`）」，与另两族并列**；且 **「按键数判族」不可行**，必须 `format` 串 + `scale.shape` 反算 |
| **P121 ★★ 「`model-remove` 按件删 + `record_repo_dir」** | 中（约 40 行，零下载） | 建议先 P120 | 见第 56 轮 |
| **P122 ★★ 「H3 TP 求和改 CPU 等待」** | 中（单机可改可编，真验证需两机） | ⛔ 先 P97 | 见第 56 轮 |
| **P97 ★★★ 「本机 TP 逐位一致基线」** | **高（零下载）** | 无 | 见第 56 轮 |
| **P123 ★★ 「`partition_of_model_type` 补 `-dit` 两型」** | 中（约 8 行 + 3 单测） | 无 | 见第 56 轮 |
| **P111 ★★ 「`convrot_w4a4` 具名报错分支」** | 中（零下载，约 10 行） | 无 | 见第 55 轮；**本轮与 P124 合并做最划算** |

**优先级（第 57 轮起）**：**P124（最便宜、堵静默）→ P105（根因）→ P120（现存数据损坏）→ P126 → P125 → P97 → P122 → P121 → P123 → P111**。

### 待验证登记（第 56 轮 · 2026-12-03 02:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P120 ★★★ 「quantize 重跑同一输出目录会改写源」（新，最高）** | **最高（零下载 ≈10 min）** | 无 | **K427**：本机 `model-quantizer.cc:148-155` 是 `std::ofstream(path, trunc)` **原地截断写**，而 `stages/model-quantize-stage.cc:441` **确实 `fs::create_hard_link`** 把 pipeline 其他部件链进输出目录 ⇒ **重跑到同一输出目录时，硬链接与截断写撞在一起 = 改写源 `config.json` / sidecar**。复现：`cp -al` 造硬链接目录 → 跑一次到该目录 → 比对源 sha256/mtime。上游修法三处（tmp+rename / 先 remove 再 copy / dense 写 `_vpipe_dense`）。⚠️ 实验会污染输出目录，**用 /tmp 下的独立副本，勿碰现有 out** |
| **P119 ★★★ 「判活三读」流程修正（新，高）** | 高（零成本，写进每轮模板） | 无 | **K422**：第 55 轮的「第 23 日静默」是误报——`493bea89` author 12-02T08:53 / **committer 12-02T16:42**，在 00:30 检索时已 8 h。`commits` 默认按 **committer** 排序。⇒ 每轮「静默 N 日」必须同时写 **`pushed_at` / `committer.date` / `sha`** 三值 + 与上轮 `last_run` 的差；**「`pushed_at` 与上轮完全相同」要重核 commits 再下结论** |
| **P121 ★★ 「`model-remove` 按件删 + `record_repo_dir`」（新，中）** | 中（约 40 行，零下载） | 建议先 P120 | **K426**：本机 `model-remove-stage.cc:193` `fs::remove_all(lp)`，`safe_to_delete_` 只挡空/根/`.`；而 **FL2VA 与 Ref2VA 两条 catalog 记录共用同一 `local_dir`（`MiniMaxAI/MiniMax-H3`）** ⇒ **删任一条即删另一条的权重（现存缺陷）**。移植 `record_repo_dir{dir,named}` + `record_files_` + `held_` + `fs::equivalent` 跳过同 inode；同时改 `model-fetch-stage.cc:681-687` 的一层 `parent_path`（Comfy-Org 的 `split_files/diffusion_models` 两层深会解析错） |
| **P122 ★★ 「H3 TP 求和改 CPU 等待」（新，中）** | 中（单机可改可编，真验证需两机） | ⛔ **先做 P97（TP 逐位基线）** | **K424**：本机 `:12629` 是 `stream.encode_wait(_tp_pipe->done(), v)`（把 wait 编进 command buffer 等 peer 事件）；上游改为 `commit()` → **CPU `wait_done(v, fault-check lambda)`** → 再开读 sum 的 buffer，因**两台 Mac 慢链路双端 `GPU Timeout`（step 0）**；改后 832×480×73 热去噪 29.8–29.9 s 同、**片子逐位同**。本机 `grep wait_done` = 0（`tp-overlap.h` 只有 `post/exchange_now/forget`）。另 `TpEnd` 判据应改 `!finished \|\| pending()`、`forward()` 入口加 `_tp_pipe->failed()` 前置拒。**不改数值路径** |
| **P123 ★★ 「`partition_of_model_type` 补 `-dit` 两型」（新，中）** | 中（约 8 行 + 3 单测，零风险） | 无 | **K428**：本机 `:369-371` 只两型，`-dit` 落到**空分区**；而 `resolve_dit_dir`（`:388-392`）对空分区**偏好 `fl2va`** ⇒ **拿 Ref2VA-DiT 的路径会解析到 FL2VA 的 DiT**（两分区同名同形，加载成功、条件于错任务、代价全额）。加 `minimax-h3-fl2va-dit`/`-ref2va-dit` 两分支 + `minimax-h3-vae` 必须返回空的三条断言 |
| **P97 ★★★ 「本机 TP 逐位一致基线」** | **高（零下载）** | 无 | **K424 加强**：上游已证明「改求和方式不损精度（逐位同）」。本机 `valtz` TP 从未做逐位判据 ⇒ **先建基线，再做 P122**，否则改完无从判断是否引入数值差异 |
| **P111 ★★ 「`convrot_w4a4` 具名报错分支」** | 中（零下载，约 10 行） | 无 | 见第 55 轮登记（K409 + K418），仍待做 |
| **P105 ★★★ 「未消费张量报告」（根因修）** | **高** | 无 | 仍是所有 MoE / 覆盖件问题的根因修；**K430 新增一条**：还应报「`base_file` 与本基座不符」 |

### 待验证登记（第 55 轮 · 2026-12-03 00:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P111 ★★ 「`convrot_w4a4` 具名报错分支」（新，中）** | **中（零下载，约 10 行）** | 无。`format_named_()` 加具名分支即可 | **K409 + K418**：`convrot_w4a4` 是 ComfyUI 白名单三项之一（sd.cpp #2344 `+22` 行），**已在真实件中观察到**（`ariaotp` Flux2-Klein-9B：96/96 层，I8 nibble `[4096,2048]` vs BF16 `[4096,4096]`）。本机 `fp8-layout.cc:127-135` 五项无此名 ⇒ 落 `kNone` ⇒ 报「not read」。**不要**把它映射成 `kI8` 或 `kW4A8`（W4+旋转语义未定），只加**具名分支**说清它是「W4A4-with-rotation，4-bit code 的 nibble 打包」，并**提示行宽 `shape[1]*2` 才是 in_features** |
| **P112 ★★ 「MoE 装配（expert-choice）」（新，中）** | 中（先 P105） | ⛔ **必须先做 P105（未消费张量报告）**，否则「拼进去静默丢弃」仍在（K391） | **K414**：sd.cpp **#2315**（merged 12-02T16:11，13 文件 +742/−0）用 `ggml_argsort_top_k` → `get_rows` / `set_rows` 三算子拼出 expert-choice（多专家共存语义）。本机这三者 grep = **0** ⇒ 缺的是**接线**不是 kernel。**不做**真实 MoE 权重验证（16.9 GiB 且需装载位） |
| **P113 ★★ 「AX8860 第三种张量命名与 8 字节 scale 块」登记不下载（新，中）** | 低（件是 NPU 私有格式，不可装载） | ⛔ 无。仅判据登记 | **K419**：`block00` 26 张量用 `qkv.payload` U8[21504,2688] / `qkv.scale` U8[21504,**336**]（2688/336=8 ⇒ **每 8 字节 4-bit code 一个 scale**）/ `qkv.scale2` F32[1]，`adaln_w` BF16[96768,**8**]（六路×8 列）。⇒ 本机若将来接「通用四元组（payload/scale/scale2/lora）」件，**分组是按字节数不是按权重数**，与 NVFP4（K/16）和 W4A8（qgroup 16）都不同 |
| **P114 ★ 「`tela` 的 format 名 vs 引擎档名」登记不做（新，低）** | 低（只影响对账口径） | ⛔ 无 | **K420**：`tela_w4a4_v1`（件内 format）≠ `w4a8`（CLI 档名）。⇒ 任何「社区说这件是 w4a8」的对账都须**回读件内 `__metadata__.format`** |

### 待验证登记（第 54 轮 · 2026-12-02 06:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P110 ★★ 「latent upscaler 的 2D/3D 变体判别」登记不做（新，中）** | **中（零下载可做，本机无 2D 件可验）** | ⛔ 先等 sd.cpp **#2357** 是否合入（open 17 天无更新）；需自备 2D 件做对照 | **K404**：sd.cpp **#2357**「feat: support the MiniMax-H3 2D-conv latent upscaler」新增 `minimax_h3_latent_upscaler_2d_conv_v1`（**2D conv 主干 + 两个共享时间块，无 attention/SE/大核/refine/pixel-shuffle**），**判别判据是 `resizer.conv_in.weight` 的维数**（**4 维 ⇒ 2D**，网络嵌在 `resizer.` 下 / **5 维 ⇒ 3D**，根层 5D）。**本机 `metal-minimax-h3-latent-upscaler.cc:209-214` 的自检硬要求 `conv_in.weight` 5 维 + 3×3×3** ⇒ **2D 件会直接 `fail("no conv_in.weight [C,24,3,3,3] -- not the MiniMax-H3 latent upscaler")`，而它就是**。⇒ **把「断言唯一值」改成「判别式」**（4 维走 `resizer.` 前缀的 2D 分支 / 5 维沿用现 3D 分支）；若 #2357 永不合，需自己定义 2D 的 stage A/B 驱动。**当前只登记，不做** |
| **P107 ★★ 「H3 VAE 三算子内核化对齐」登记不做（新，中）** | 中（零下载可读源码，本机无 CUDA/Vulkan） | ⛔ 需 Metal kernel 移植；仅判据/文档级 | **K396**：sd.cpp **#2476**（merged 12-01T15:17Z，19 文件 +1,206/−200）把 H3 video VAE 的 **frame-norm / pad / swiglu** 三算子内核化（CUDA `swiglu_f16.cu` 230 行 + `vae_frame_norm.cu` + `vae_pad.cu` + Vulkan 4 shader + `minimax_h3_vae.hpp` +114/−129），RTX 4090 实测 Encoder −23–24%、Decoder FFN −13.6–23.9%。**本机 Metal H3 VAE 是同三算子方向**，但 kernel 不跨后端。若未来优化本机 H3 VAE 速度，照此结构列候选算子与显存/精度口径；当前只登记，不移植 |
| **P108 ★★ 「NVFP4 第 2 件（DeepBeepMeep FastH3-Omni）本机字节可读性」登记不下载（新，中）** | 中（件 12.8 GiB，本机 dylib 已判死运行性） | ⛔ 需先 `strings libvpipe.0.dylib` 核 `nvfp4_dequant`；下载 12.8 GiB | **K398**：`DeepBeepMeep/MiniMax-H3:FastH3-Omni-NVFP4-QAD-pruned_rank8_nvfp4.safetensors` = 13,785,188,410 B。与 K234 同族。**本机源码 `scan(nvfp4=true)` 在**（`41d2789`/11-12），**已装 dylib `nvfp4_dequant` 命中 0**（K235）⇒ **结构可解析、运行判死**。若未来升级二进制，先核 kernel 名再判，不可拿源码树代答 |
| **P109 ★ 「ComfyUI H3 Partner Node（Fabric H3）结构」登记不下载（新，低）** | 低（付费节点，结构未知） | ⛔ 需 ComfyUI 端验证 | **K397**：ComfyUI **#18102** `[Partner Nodes] feat(VEED): add Fabric H3 node`（merged 12-01T20:07Z）。属 VEED 付费 Partner Node，**不是核心 H3 支持**，但确认 H3 进入 ComfyUI 付费节点目录。仅登记存在性 |

### 待验证登记（第 44 轮 · 2026-12-01 01:09 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P82 ★★★ 「CodecOPSD 条件 token 剪枝」登记不下载（新，中）** | 中（本机当前不可复现） | ⛔ 需 ≥48 GB CUDA + 剪枝预处理器 | **K337–K340**：LoRA 字节认（`config` rank/alpha 128、`transformer_ref`、6 个 diffusers target 同构）但本机 `grep codecopsd|token_prun` 零命中 ⇒ 无预处理器；官方 benchmark 需 48–80 GB GPU（本机 24 GB 无 CUDA）。若未来有 CUDA 机，按 `Kiteretsu77/CodecOPSD` + `HikariDawn/CodecOPSD-H3-Ref2VA` 复现旗舰 case；本机侧可先做「纯 LoRA 挂载 vs 基线」对照确认扰动判断，但优先级低于 P78/P79 |

### 待验证登记（第 43 轮 · 2026-11-29 06:30 更新）

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P78 ★★★ 「AdaLN weight/bias dtype 配对诊断」（新，最高，零下载）** | **高（把 5 个 AdaLN 变体压成 4 条可机读诊断）** | 无（只改日志，不改语义） | **K330**：`held()` 的 `||` 链把 `wi==nullptr` / `bi==nullptr` / `dtype 不等` / shape 不符全落到同一句 `"are not [D, 8] F32 / F16 / BF16 pairs"` ⇒ **看不出是哪一条**。加三查诊断，失败时分别点名 **`missing weight` / `missing bias` / `dtype mismatch (BF16 vs F16)` / `shape [96768,8] vs [96768]`**。**验收负例**：`Jx2567` Ultima 件报错须含 `dtype mismatch`；`ibyteohdear` 件须含 `missing bias`（`folded_bias`）；`MistyViolet` hybrid 件须通过（F16/F16） |
| **P79 ★★ 「AdaLN 混合 dtype 容忍」（新，高）** | **高，但必须先做 P78** | P78 | **K330**：`held()` 的 `wi->dtype != bi->dtype` 可否放宽到「两者各自 ∈ {F32,F16,BF16}」？⚠️ **本机内核按 `wi->dtype` 选 `p.dtype`（`:6123-6126`），偏置只靠 `p.b` 同 dtype 解释** ⇒ 放宽时**必须同时把 bias 转成与 weight 同 dtype**，否则内核按 `p.dtype` 解 F16 的位 = **静默错值**。⇒ **这是「一行可解」的陷阱：改判据容易，改内核解析才是不出错的那一半** |
| **P80 ★★ 「量化声明三源交叉校验」（新，中，零下载）** | **中** | 无 | **K332**：同时读 ① `.comfy_quant`（张量级）② `_quantization_metadata`（metadata 表）③ `quantization.bits`（顶层自由文本），**三者不一致时拒绝加载**。**负例**：`dasiwa` 件三者一致（通过）；构造一个只写 ② 不写 ① 的件 → 必须**响亮失败**而非当 BF16 读 I8 码 |
| **P81 ★ 「graviton overlay 登记」（新，低）** | **低（本机零消费点，且 `baked` 不需消费点）** | 无对照件 | **K333**：`h3_graviton_strength 0.15` / `rank -1` / `avg_captured 0.52/0.39` / `avg_gamma 0.96`。**需一条 QC 判据**：与同 prompt 同 seed 未烘件比，纹理细节下降 >X% 则归因 graviton。**当前无对照件 ⇒ 只登记** |
| **P44 ★★ 口径更新：`haipv0203` pruned int8 基座（零下载可读）** | **高（本机结构上完全可读，但需 ≥25 GiB）** | 磁盘 | **K331**：`haipv0203/minimax-h3-studio:diffusion_models/minimax_h3_{fl2va,ref2va}_pruned_int8_convrot.safetensors` 各 **20,970,284,192 B**，**AdaLN F16/F16 配对**、group 256、`adaln_t_table [1025,8]` ⇒ 无 K330 的 dtype 缺口。同仓另附 VAE + 9 个 embedding + 7 个 LoRA（一次拉全）。**当前磁盘 3.4 GiB ⇒ 登记不下载** |
| **P71 ★★★ 「判据优先级重排 + 别名表」（第 42 轮，仍未做）** | **高（顺延）** | 无（改判据，不下载） | **K320/K321/K322**：把 `_class_name` 白名单检查提到**第一步**（在读任何张量前），并落三张别名表：① `_class_name`（已知 **3 种拼写**：`MiniMaxH3Transformer3DModel` / `MiniMaxH3DiTModel` / `MiniMaxH3PrunedTransformer3DModel`，本机收前 2）；② AdaLN 偏置拼写（`.bias` Fusion/Kijai / 无偏置 Comfy 官方 pruned / **`.folded_bias`** ibyteohdear）；③ 曲线表名（`adaln_t_table` / **`time_embedder.table`**）。**新判据顺序**：`_class_name` → 单文件/目录形态 → 表名 → 偏置拼写 → **dtype 配对（本轮新增，K330）** → 量化声明 → 张量形状。**验收负例**：`MiniMaxH3PrunedTransformer3DModel` 仍必须拒，但错误信息须为「`_class_name` 未登记（已知 3 种拼写）」而非现在的 `not a MiniMaxH3DiTModel` |
| **P72 ★★ 「曲线表别名」（第 42 轮，仍未做）** | **高（3 行代码；但必须与 P73 同批）** | 无 | **K322**：`dim("adaln_t_table", 0)` 扩成 `{adaln_t_table, time_embedder.table}` 二名回退（判据用 `shape[0]==time_table_size && shape[1]==8`，**不看键名前缀**）。⚠️ **采纳后 ibyteohdear 件会进入 `held()`**，失败位从「构模型失败」变成「`folded_bias` 缺失」——**失败位更精确是好事**，但必须同批做 P73，否则有人为「修通」而只读 `.weight` ⇒ **每块少 96768 个 F32 偏置 ⇒ 全块输出偏移（数值级静默）** |
| **P73 ★★ 「`.folded_bias` 缺则 fail，不得静默置零」（新，高）** | **高（防自造静默错值）** | 与 P72 同批 | **K321**：现状 `held()` 因 `bi==nullptr` 返回 false ⇒ **已是响亮失败**。真正风险是「修通过程中」：若只读 `.weight` 而把偏置当可选 ⇒ AdaLN 数学不成立。⇒ **纪律固化**：`.weight` 存在而三种偏置拼写全缺 ⇒ **必须 fail 并点名缺哪个**；只在「该形态本就无偏置（Comfy 官方 pruned 靠 `adaln_t_table`）」时才允许无偏置 |
| **P74 ★★ 「仓别名检测」（新，中，零下载）** | 中（防把别名当新件） | 无 | **K325**：判「是否新件」只认 **分片 `content-length` 之和 + 抽段 md5（1 KB）**，成本 4 次 HEAD + 2 次 GET。**负例**：`ibyteohdear` 两仓必须判为同一件（四片 `10,720,116,416 / 10,508,988,264 / 10,663,128,848 / 8,343,302,984`，合计 40,235,536,512 B；抽段 md5 `1d764c10749d6f51e30b99a6f0253f84`） |
| **P75 ★★ 「PixelHead 直出像素」登记不投入（新，中）** | 中（唯一比 VAE 小 58× 的解码路径，但只能预览） | ⛔ 需新解码器通路（≈ 一个新 VAE 后端的工作量） | **K324**：47.96 MB / 92 张量，`feat_proj [768,5376]` + `lat_proj [768,96]` + 四尺度 ConvNeXt + `out_proj F32 [48,256]`。8.5× 快、`eval_psnr_db 31.97`，但 **`parallax_occlusion` PSNR 25.91 / LPIPS 0.3677**、作者自标 `not_recommended_for_production` ⇒ **只做预览档候选**，与 P62（LoRA 通路）**正交** |
| **P76 ★ 「Plato's Key TE 对齐」只登记（新，低）** | 低 | 无 | **K326**：`Alissonerdx/TE-PK-Minimax-H3` 的 `R F16 [19200,5120]` + 两个 mean 的**闭式 Ridge**（+ 可选 rank-32 TE LoRA）。**零 DiT 改动**（只换条件信号），本机无「换 TE + 投影」钩子 ⇒ 不投入。⚠️ README 自报 cos 96–98% 与 `H3 R² 0.86–0.92`，**社区单源，待复现** |
| **P77 ★★ 「GGUF 判身份口径」（新，中）** | 中（防误判成 Wan） | 无 | **K323**：GGUF 的 `general.architecture` 是**转换器模板名**（H3 件写成 `wan`）⇒ 任何 GGUF 判据**禁用该字段**，改用 KV `config` 的 `image_model` / `arch`。同时登记：本机 H3 loader **零 GGUF 支持**（`grep -rn gguf repo/vpipe/generative-models/minimax-h3/` = 0） |



| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P68 ★★★ 「`hadamard` 声明位」判据补齐（新，最高，零下载）** | **高（防静默错值；与 P65 同族但更隐蔽）** | 无（改判据，不下载） | **K310/K311**：`comfy_quant` 的 `"convrot": true` 只说明「转过」，**不说用哪个基**。本机 `fp8.h:184-190` 只有 **regular**（4×4 `[[1,1,1,-1],[1,1,-1,1],[1,-1,1,1],[-1,1,1,1]]/2` 的 kron 幂）；MLX w8a8 用 **Sylvester**（`dit/dit.json` 明写 `"hadamard": "sylvester"`）。两阵 n=4 已有 **10/16** 项不同、n=16 有 **120/256**；**错基反旋转实测 relL2 2.04/2.06、余弦 −0.02 ⇒ 权重变噪声且日志零错误**。**做法**：`Declared` 加 `basis` 字段（`regular` / `sylvester`），**缺省 = regular**（与现行全部件一致，不破坏现状），**声明 sylvester 即拒载并报 `unknown Hadamard basis`**。**验收必须负例**：MLX w8a8 块 00 必须被拒；Fusion int8 / Kijai W4A8 必须仍可读 |
| **P67 ★★ chdp207 两件登记不下载（新，中）** | **中（唯一「结构上本机直接可读」的 pruned+混合量化+LoRA 已融合件）** | ⛔ 磁盘：需 13.2 GB（W4A8_EdgeFP8）或 21.0 GB（W8A8），本机可用 **3.4 GiB** | **K314**：① `…W4A8_EdgeFP8` **13,214,260,168 B / 1300 tensors**，块 2–47 = `asym_w4a8_int8`（`I8 [21504,2688]` + `s_rel E4M3 [21504,336]` + `s_channel F32 [21504]` + `codebook F32 [16]`、`group_size 16`、`convrot 256`），`5376/16 = 336` ✓、codebook 16 F32 ✓ ⇒ **过 `resolve_w4a8_` 全部门**；② `…W8A8` **20,969,407,312 B / 932 tensors**，块 2–47 = `int8_tensorwise`（`I8 [21504,5376]` 整字节 + `weight_scale F32 [21504,1]` 列向量 ⇒ 过 `fp8-layout.cc:436-440` 的 `col` 判定）。两件块 **0/1/48/49 都是 FP8**（`EdgeFP8` 指块序两端）。**零成本先做**：写判别脚本按 `format` + `shape[1]` 二列对四类件断言分类唯一 |
| **P69 ★★ 「融合 → 拆」逆映射（新，中）** | 中（吃掉所有「为别的运行时融合过」的件） | 需与 P59 一起做（否则与 `41a694a2` 冲突） | **K313**：`minimax-h3-diffusers-layout.cc:246-248` 只有 `attn.to_q → attn.to_qkv.q` 的**拆**；`assembled_parts()` 仅在 `to_q/.k/.v` 已存在时拼。MLX w8a8 的 `to_qkv [21504,5376]`（= 3×7168 行）与 `gate_up_proj [51200,5120]`（= 2×25600 行）**落在缺口上**，且**行序必须先确认**（`kBlock` 注释给的是「拆后」的三个独立张量，融合件的行序 = q 全部头 → k 全部头 → v 全部头，还是逐头 q,k,v？**未知，需从 publisher 侧求证**）⇒ 不可按猜测实现 |
| **P70 ★ 「`SCB` 第三套 scale 拼写」登记（新，低）** | 低（只在要读 bnb 8bit 编码器时才需要） | 无 | **K315**：`addlabsviral/minimax-h3-combined` TE = 1954 tensors，每量化线性 = `weight I8 [N,K]` + **`SCB F32 [N]`** + **`weight_format U8 []`（1 字节 `0x00`，非 JSON）**；`config.json` 的 `quantization_config` 是 **bitsandbytes**（`load_in_8bit`、`llm_int8_threshold 6.0`、`llm_int8_skip_modules = [model.visual, model.language_model.embed_tokens, model.language_model.norm, lm_head]`）。本机 `grep SCB` = 0。⇒ P46 的方言候选从 3 个变 4 个，**但 bnb 无 256 组旋转、无 `comfy_quant`，是纯 per-channel** ⇒ 与 ConvRot **必须分开判**（见 P68） |
| **P65 ★★★ 「量化参数声明完整性」负例验收（口径再扩）** | **高（零成本，防静默错值）** | 无（改判据，非下载） | **K303/K283 + 本轮 K310**：原口径是「`bits` 与 `group_size` 绑成对声明」，本轮再加两件——**`rot_group`（旋转组大小）** 与 **`basis`（哪个 Hadamard）**。⇒ **声明位从 2 变成 4**：`bits` / `group_size` / `rot_group` / `basis`。**缺任一即拒载**，不得默认（现状 `basis` 默认 regular 是**唯一允许的默认**，因为它与 100% 现行件一致）。**负例清单扩到 5 类**：MLX affine / candle GGML / SVDQuant / NVFP4 / **MLX ConvRot-Sylvester** |
| **P65 ★★★ 「量化参数声明完整性」负例验收（新，最高）** | **高（零成本，防静默错值）** | 无（改判据，非下载） | **K303/K283**：两例同族——① MLX 件缺 `config.json`，补一份只写 `bits:8` 的会让本机按默认 `group 64` 推，`K` 翻倍、`bits` 8→4，而 `scales` 列数**两种解读都成立** ⇒ 8bit 码按 nibble 解；② SOLRICKS int8 的 `alpha` 是反量化 scale（7.2e-05），补上 I8 读取后会静默乘 1e-6。**做法**：把 `bits` 与 `group_size` 绑成**成对声明**——`group_size` 只能来自本机真读到的文件（`config.json` / `comfy_quant` / `__metadata__`），**不得默认 64**；缺一即 **拒载并报「group_size 未声明」**。**验收必须是负例**：对 MLX / candle / SVDQuant / NVFP4 四类各造一个「只声明 bits」的件，断言全部被拒 |
| **P66 ★ T8 semantic bridge 只登记不适配（新，低）** | 低 | 无（只记存在性） | **K305**：`BUNNY_H3_ActionLogic_Bridge_V1_T8_Compat` = 22,046,928 B / 6 张量 F32（5120→512→5120），`operation "lossless_metadata_wrap"`、`target_h3_layer "49"`。**它不是 LoRA 增量而是整层替换**（原网关被包进 metadata + 显式 `source_sha256`）⇒ 本机无任何 hook 点；且 `teacher_val_cos 0.350` vs `val_rep_cos 0.996` 说明「与老师差很远」 ⇒ 价值不明，**不投入适配** |
| **P28 / P21 ★ H3-Image 落地（口径再细化）** | 中（磁盘仍阻塞） | ⛔ 需 ≥43 GiB（MLX 全量 42.6 GB）或改流式 | **K304/K306**：官方 DiT 单独 **66.28 GB**（不是 68.65，「图像包」才含 VAE+TE）；**社区最省的 MLX 全量 42.6 GB**（DiT 22.4 + TE 20.2），README 自报 16 GB Mac / 512×640 / 62 s / 3.25 GB 峰值（**待复现，社区单源**）；candle q8 68.9 GB（**量化没换来收益**，因 Q8_0 = 8.5 bpw）。本机 **35 GiB** ⇒ 差 8 GB。**关键**：MLX 件要走通必须**自带正确 config（bits 8 + group_size 32）**，否则见 P65 |
| **P64b ★★ 「GGML block（candle）」登记为不支持（负向结论，新）** | 低（只登记） | 无 | **K302**：3 维 `U8` 载荷、scale 内联、无 `.scales` ⇒ 本机 `linear_()` 量化分支整体跳过 ⇒ `not in the checkpoint`。要读需写 GGML 解码器（工作量 ≈ 一个新量化家族）；**且 q8 档比 fp8 还大，没有省磁盘的理由** ⇒ **不投入** |

| **P63 ★★★ 「FP8 单文件 DiT + 4 步 LoRA」对照臂（新）** | **中（能力已证，卡磁盘）** | 下 `lightx2v/Minimax-h3-Turbo:minimax_h3_fl2v_turbo_4step_v1.1_768p_fp8.safetensors` **34,023,114,720 B**（需先腾到 ≥40 GiB） | **K293**：本机 CLI 帮助与源码注释双证「lightx2v's FP8 turbo DiT, read as it is with FP8 kept FP8」；该件 988 tensors / 350 个 per-row `weight_scale` / `transformer_blocks.*` 950 键 = 全量 DiT。**价值**：与 W4A8 档（11.77 GB）比是 **3× 体积换零适配**；**当前磁盘 35 GiB 不足，登记不下载**。**【第 40 轮 K302 补充】fp8 的 8.0 bpw 比 candle `q8` 的 8.5 bpw（35.30 GB）更省 ⇒「fp8 vs q8」二选一时选 fp8** |
| **P64 ★★ 「SVDQuant W4A4」登记为不支持（负向结论，无需实验）** | **低（只登记）** | 无 | **K292/K293/K294**：能力矩阵按 **6 个量化家族**列（Fusion / Kijai W4A8 / int8 ConvRot / NVFP4 / SVDQuant / **GGML-block**），SVDQuant 标「不支持 / 判据层拒绝」。QuanFunc 件 9 键/线性、group 64 切 input、2 nibble/字节，且 AdaLN 是「预烘 t-MLP `proj_out [2688,5376]` + 8 宽折叠基」**第三种形态**（本机 `comfy_saved` 硬要 `adaln_t_table`）⇒ 落在判据层的缝里 + 7 个键 `strings` 全 0 命中。⇒ **不投入适配** |
| **P62 ★★★ curveproj1025 pruned 兼容 LoRA 真机验证（口径更新：可先用 336 MB 的 Kijai 件验同一条 `diff_b` 通路）** | **高（335 MB 更小，且与 K297 同形态）** | 下 `MistyViolet/MiniMax_H3:loras/minimax_h3_turbo_v4_step600_ema_DasiwaREF2VAHybridV1_0_curveproj1025_compat_v001.safetensors`（**794,888,704 B**）+ 已有 pruned int8 基座 | **K283 印证段**：该件 **569 tensors = BF16 518 + F32 51**，51 个 `adaln_proj.linear.diff_b [96768] F32` + 51 对 `adaln` LoRA（`A [16,8]` / `B [96768,16]`，**8 宽的 A = 曲线点宽度**）+ 208 对 rank-64 普通因子；metadata `application "W_eff = W + lora_B @ lora_A; bias_eff = bias + diff_b"`、`curve_grid_size 1025`、`curve_width 8`、`projected_adaln_count 51`、`compatibility_scope "exact_checkpoint_sha256_only"`、`validation_status "static_projection_validated; perceptual_render_pending"`。**两臂**：(a) 挂 **pruned** DiT ⇒ `bind_pruned_adaln_` 应应用 51 个 `diff_b`，`bind_curves_` 因 `pruned()` 走普通 adapter 路径；(b) 挂 **released** DiT ⇒ adaln 因子当 curve branch，`diff_b` **应只 warn**（`metal-minimax-h3-transformer.cc:4664-4677` 的 `!pruned()` 分支）。**判据**：臂 (b) 日志出现 `carries ComfyUI weight diffs on the AdaLN ... does not apply them` 即印证；画质只目检（作者自标 perceptual 待测） |
| **P57 追加负向验收（改口径）** | **高（防「修好反而更错」）** | 同 P57 原前置 | **K283**：SOLRICKS int8 refiner 的 `alpha` 是 **per-tensor 反量化 scale**（7.2e-05 ~ 9.7e-04，与 rank 无关）。本机现在因 `fp8::format_of("I8")=kNone` 整模块静默跳过（K199）⇒ **现状是「不生效」**；**一旦补上 I8 因子读取，同一段 `factor_meta_` 会把 alpha 当强度 ⇒ `mul ≈ 1.5e-6`，静默变成零增益**。**验收断言**：补 I8 读取时必须同时判 `alpha < 1e-2 && alpha != rank` ⇒ **拒该模块并告警**（不得静默通过） |
| **P61 ✅ 已结案（撤销）** | — | — | **K280**：`runtime-lora.cc:446` `factor_meta_` **先查逐模块 `.alpha`**，`_meta_alpha` 只在张量缺失时回落 ⇒ 8step v1.2 的 51 个 rank-16 模块 `mul = 1.0`。**无需实测 1.54 GB**。登记保留一行作结案记录 |
| **P53 ★★★ 「已装二进制的 kernel 能力矩阵」（口径再改）** | **高（每轮都用到，零成本）** | 无（只读 `strings` + metadata） | **K283/K286 追加**：**「键名相同 ≠ 语义相同」**——`alpha` 一键四义（倍率 / 训练惯例 / 反量化 scale / 空模板）。⇒ 矩阵的每一行必须是 **「键 + metadata 语境」** 二元组，不能只按键名。配合 K277「`strings` 只证有」使用 |

| 任务 | 优先级 | 前置 | 说明 |
|---|---|---|---|
| **P60 ★★★ HyperFlow H3 Flash 三结构的本机可读性（新）** | **高（挡住「上游刚收编的最大件」）** | 无（读头已完，**只判代码路径，不下载 16 GB**） | **K266/K267**：Flash 交付三件本机从未见过的结构——① **块删除 + 从 0 重编号**（FL2VA 删 6/21/22，47 块；原编号只在 `__metadata__.hyperflow` 里）；② **`up@down` 低秩对 102/114 个**（rank pad 到 64，最宽 3200，2.67 GB）；③ **双时间内建**（`endpoint_time_embedder` + AdaLN **16 维**）。本机树（`d72c22f`）`dropped_blocks` / `rank_multiple` / `curve_dit` **grep 全 0**。**关键风险**：Flash **不是 pruned 形态** ⇒ 不走 `time_dim==8` 的 pruned gate ⇒ 可能**读进去但把 up/down 对当未知张量跳过**（102 个投影静默为 0）。**这是第 6 类不可读形态候选**（前 5 类见 P49/P52）。判据：在 `d72c22f` 源码上按 `load_` 逐支推演，输出「报错 / 静默跳过 / 算错」三分类 |
| **P156 ★★★ full / lite 两档 Fusion 的 alpha 语义对账（新，零下载 ≈10 min）** | **高（直接决定 P44 选 full 还是 lite）** | 无（`data_offsets` 已知，Range 多段读 8 字节即可） | **K558**：lite_r32 档 363 个 `.alpha` 逐值 = **32.0**、rank 全 32 ⇒ `mul ≡ 1.0`（**P44 可原样用**）。full 8 步件 `__metadata__.alpha = "320"`，但 A 因子 rank **两档（311 个 320 + 52 个 32）** ⇒ 若 32 秩模块按 metadata 缩放则 `mul = 320/32 = 10`，本机按逐模块张量则 `mul = alpha/32`。**做法**：对 full 件逐段 Range 读 363 个 alpha 的 F32 值（注意 `offset = 8 + header_len(135,776) + data_offset`，**不可用 300 KB 窗口的朴素读法**）。**判据**：若 32 秩模块 alpha = 32 ⇒ 两源无冲突、本机与上游一致；若 alpha = 320 ⇒ 上游有意 ×10，本机需确认是否要「按 metadata 覆盖」 |
| **P61 ★★ 8 步 v1.2 的 alpha 双源冲突（新，零下载可结案）** | 中（影响 P44 的对照臂） | 无（**读代码即可定论**） | **K270**：`__metadata__.alpha = "128"`，但文件里有 **363 个逐模块 `.alpha`**（`norm_out`+50×`adaln_proj` = **16**，其余 = **128**）。若本机优先读 metadata ⇒ 那 51 个模块 **mul 从 1 变 8**（128/16）；若优先读张量 ⇒ 全部 1。`comfy/README` 一系（K257）走的是「metadata 没有就 mul≡1」，而 Fusion（K212）是**逐模块 alpha==rank**。**做法**：读 `runtime-lora.cc` 的 `_meta_alpha` / `index_suffix_` / `factor_meta_` 三条路径，判定优先级；再决定是否需要 1.54 GB 实测 |
| **P59 ★★★ 「上游追更决策」量化（新）** | **最高（所有新能力的前置）** | 无（只读文档 + diff） | **K265**：本机树 `d72c22f`（11-20）→ HEAD `41a694a2`（11-26），中间 **a6a1f53（+17,617）+ 41a694a2（+28,663）**，合计 **+46,280 行**。问题不是「升不升」，而是**升完哪些结论失效**：K98 的「跨 build 锚点作废」意味着 **a6a1f53 之前的所有历史锚点都不可比**。**第一步**：把 `docs/MINIMAX-H3.md`（271,340 B）里所有 `MEASURED` 数字连同其 commit 前提列表化，与本机 build 对账。**第二步**：只挑「与本机 P44/P55/P47 直接相关」的段落做移植评估 |
| **P57 ★★★ fast-VAE 的 int8 通路（新）** | **高（体积减半的唯一路径）** | 需改 `metal-minimax-h3-fast-vae.cc`（`with_tensor_` 的 `float_dtype_` gate + `proj_` 的 I8 分支） | **K254/K255**：`cjbrigato/fast_h3_vae_v2_24l-INT8-CONVROT` = **1,623,016,374 B**（原 fast-VAE bf16 ≈ 3 GB）⇒ **磁盘/显存减半**。但本机 `with_tensor_`（`:96`）在**读之前**就按 dtype 拒（`:73-76` 只收 F32/F16/BF16），`proj_` 的「int8 分支」是 **bf16→int8 转换**而非读 I8 码字。**移植点**：`convrot_row_scales_`（transformer 侧）+ I8 码字读 + `convrot_group_ok(64)`（已验证合法）。**先做可行性判断**：确认 `to_bf16_` 在 fast-VAE 只被 `proj_` 用 |
| **P58 ★★ 融合投影的 alpha 语义（新）** | 中（低成本、结论确定） | `comfy/loras/pika_h3_flex_fl2va_comfy_bf16`（1.82 GiB）+ `fl2va/adapter.safetensors`（2.58 GiB），**本机两个都认** | **K256/K257**：comfy 版 `qkv_proj` rank **384 = 3×128**，且 README 明写 **omits explicit alpha** ⇒ 本机 `mul≡1`，推断**实际强度只有 1/3**。验证：同 seed 两臂各跑一次，比 frame diff / 首帧 SSIM。若 comfy 明显弱 ⇒ 坐实；若相同 ⇒ 说明 Pika 训练时融合投影本就是 384（**则 K257 应撤回**） |
| **P55 ★★★ latent upscaler v2 真机复跑（新）** | **高（成本最低的一条新能力）** | 下 `George0667/MiniMax_Temporal_Upscaler:…_v2_fp16`（**690,592,736 B**）+ 可选 `…_v2_temporal_fp16`（690,601,656 B） | **K245**：v2 与 v1 **key/shape 逐名相同、数据区 sha 不同** ⇒ 同架构重训；本机 `latent-upscale` stage 四条自检全过，**零改动可加载**。做法：取上轮同源 768p 片（或现成 mp4 的 latent），`scale 2` 跑 v1 / v2 两臂，比锐度、纹理量、首帧 SSIM。**第二臂（必做）**：另跑 `v2_temporal`，与 v2 逐位比对 —— 若**逐位相同**即坐实 K246 的「`t_embed` 静默忽略、时间插帧不发生」。成本约 690 MB 下载 + 2×3 min 后处理 |
| **P56 ★ 跨模型 graft 件的 QC 方法（新）** | 中（方法先于结论） | 无（先定判据，不必下载 19.53 GiB） | **K247**：`attn.q_norm.weight` 是普通逐通道增益，本机按名加载**不会拒**，但 graft 来源（LTX-2.5 / Z-Image）与 H3 的 norm 语义不同 ⇒ **格式全对、行为未知**。判据不能沿用 SSIM（它衡量的是「像不像原片」），要**运动一致性 + 撕裂/拖影检测**：快动作段的 frame diff 方差、边缘断裂计数、与 K224 的 `Variable-Clock` 对照。**先写判据脚本再决定是否花 19.53 GiB** |
| **P53 ★★★ 「已装二进制的 kernel 能力矩阵」（新）** | **高（每轮都用到，零成本）** | 无（只读 `strings`） | **K235**：`libvpipe.0.dylib`（`0.1 (9db5dd7*0)`）里 **`nvfp4_dequant` 命中 0**、`w4a8_to_i8` / `h3_adaln_pruned_f16` 命中；而源码树三条通路全在（NVFP4 自 **41d2789 / 2026-11-12**）。⇒ 判「新量化件能不能跑」的**第一个动作应是 `strings` 查 kernel 名，而不是读 README 或 grep 源码**。**做法**：`strings -a "$APP/Contents/Frameworks/libvpipe.0.dylib" \| grep -E "^(nvfp4_dequant\|w4a8_to_i8\|h3_adaln_pruned_f16\|affine_dequant_.*\|int8_.*)$"` 出一张表，与 `fp8-expand.cc` / `fp8-layout.cc` 的 `_lib.function("…")` 列表比差。**收益**：本轮若先查表，K234 那件 10 分钟就有结论 |
| **P90 ★★ RelayVSR 2× 1080p 档本机实测（新，第 48 轮）** | **中高（零下载，本轮最值钱的可执行项）** | 无（权重已有：`Comfy-Org/RelayVSR-x2` 5.2 GB + 128 MB decoder，P29 已在用）；只换 `output_width/height` 与输入 | **K364/K365**：本机 2× 通路 + `scale` 键 + catalog 独立记录齐备；测 **960×540→1920×1080**（文档记 11.7 GB / int8 权重 7.8 GB，本机 24 GB 可行），验证「**成本随输出而非倍数**」推论；对照 P29 的 1664×960（0.13 s/帧）；`autotune:false` + 固定 seed + 双口径锐度 + 15 帧周期脉动（P24/P33 判据） |
| **P91 ★★ 社区 denoise 0.65 ↔ 本机 `refine_start_sigma` 映射（新）** | 中（需 1 次下载 or 复用现成草稿，待核 `refine_start_sigma` 在已装 App 可用） | 前置：确认已装 App 版本含 `minimax-h3-model-config-stage.cc:56` 的 `refine_start_sigma`（源码 `d72c22f` 有，App 是 `0.1 (9db5dd7*0)` 需核）；`init_latent` 已有 | **K366**：固定同一条 768p 草稿，跑 σ 网格 {0.35, 0.5, 0.7, 0.9}，与社区「4 步 denoise 0.65 / shift 12」对照，给出**可换算表**或「不可换算」结论；注意 σ 与 denoise 非线性，不能按 `1−0.65` 直接套 |
| **P92 ★ Tela（第 9 族）判据支持（新，低）** | 低（登记录入不做） | 需写：双前缀归一化 + 三键名（`q_weight`/`w_scale`/`smooth_scale`）+ Walsh-Hadamard 逆旋转 + HSVD 分支合成 | **K362/K363**：工作量等同新增一个量化族；当前只登记为第 9 族，不做实现 |
| **P93 ★ 可变时钟 hold map 入口（新，低）** | 低（登记录入不做） | 需给 `generate-video`/model-config 加 per-latent span 配置 + temporal RoPE 读取 | **K367**：本机 `hold_map`/`motion_clock` 全树 0；登记为「时间轴第 6 支」，与 Motion Lab（第 4 支）、自适应规划器（第 5 支）并列 |
| **P94 ★ H3 MoE overlay 装配位（新，第 49 轮）** | 低（登记录入不做） | 需给 `generate-video`/model-config 加「局部覆盖件」语义：按块替换 FFN + token 级 top-1 gather + 常开共享专家 + 17 GB 专家常驻记账 | **K370/K371**：`Agnes-AI/Agnes-Video-H3-MoE`（2,920 dl）与 `Winnougan/MiniMax-H3-MoE-Experts`（5 个 16.86 GB 成品）已把 blocks 15–34 的 FFN 换成稀疏 MoE；本机 `model-catalog.cc:2412-2425` 定性 H3 为 **33B dense SINGLE-STREAM**、`minimax-h3/` 下 `grep experts` = **0**、缺键 `fail("not in the checkpoint")` ⇒ **覆盖件根本打不开（fail-loud）**。工作量等同新增一种模型族 |
| **P95 ★ SVDQuant int4 × Pika Flex 叠加（新，低）** | 低（前置未过） | 前置：SVDQuant 必须在判据层通过（当前 K293 判拒）；再下 2×1.96 GB `flex_*_adapter-qf-bf16` | **K372**：QuantFunc 新增 `flex_fl2av_adapter-qf-bf16` 1,956,183,544 / `flex_ref2av_adapter-qf-bf16` 1,956,183,552，尺寸落 comfyui_bf16 档、**远离** LightX2V 4 步 1,383,677,808 / 8 步 1,543,291,302 ⇒ 社区在配「int4 基座 + Flex 6 步」。⚠️ 是否改写 AdaLN 折叠基（K294）未验证，引用须带件名 |
| **P96 ★★ h3tiny17b 42 块件本机可开性（新，中）** | 中（1 次 17 GB 下载 + 单条 768p） | 前置：确认 `n_layers`/块索引探测能接受**非连续缺块**（42 块、删 [6,7,8,9,10,11,13,15]） | **K373**：`OliviaRossi/…TriPRISM…h3tiny17b_int8_convrot.safetensors` = 17,174,627,664 B，`int8_tensorwise` + ConvRot **本机认**，mean rel L2 err **0.914%**；删块集与 **K155** 的 `fuyi25/MiniMax-H3-Tiny` **逐块相同** ⇒ 首次跨作者复见。风险：`count("blocks.")` 探测与 `blocks.N` 稀疏编号的相互作用**未知** |
| **P97 ★★ 本机 TP 是否 bit-exact（新，中，零下载）** | **中高（零下载，本轮最便宜可执行项）** | 无（本机 `tensor_parallel` 拆 DiT 到两台 Mac / `valtz` 已在用）；单条短片段 + `autotune:false` + 固定 seed | **K374**：Thor 双机（`MiniMax-H3-Duo-AIPod`，1,974 dl）已给出 **10 个验收视频的像素/音频/MP4 SHA256 与单机完全一致**、且全新双机进程复测仍一致 ⇒ 序列并行逐位无损。**本机只记过「跨 build 锚点作废」（18.20），从未做过 TP 前后 sha256 比对** ⇒ 这是可直接补的判据缺口 |
| **P54 ★ 长视频 latent 续接（新，低）** | 低（通用缺口，不阻塞 H3 主线） | 无（只记格式） | **K233**：sd.cpp **PR #2414（open，未合）** `--save-latent` / `--continue-latent` / `--pin-frames`，格式 `int32 magic "43LT"` + `version` + `ndim` + `shape[ndim]` + 原始 float（打包布局 24 视频通道在前 + 1 音频通道）。动机：像素帧续接有构图漂移且**每段音轨重启**。本机 `save-latent\|continue-latent\|pin-frames` grep = **0**。⇒ >10 s 交付都会撞到，但要等上游合入或自研打包格式。**★ 第 48 轮更新（K368）**：**#2414 已被关闭**，被 **PR #2440（merged 11-29T16:45Z，`a1e13e29`）** 取代——改为**纯 DGL 脚本** `docs/dgl/minimax_h3/minimax-h3-av-continuation.dgl`，用 `tensor::save` 存 packed AV latent + `replace_slice` 贴尾 + **全宽 `denoise_mask`** 钉住，而非 CLI flag；本机 `denoise_mask`/`mask_input` grep 仍 **0**。⚠️ 该实现自述只过 `--check`（端到端在 DiT segment 42/54 OOM，上游自带 dgl 同样复现，#2439）⇒ **跟踪目标从 #2414 改为 #2440 的可用性** |
| **P51 ★★ 混合因子拼写容错（新，中）** | **中（挡住「社区最新 8 步 LoRA」的评估）** | 无（纯源码改动，零下载） | **K222**：`vantagewithai` 的 `Acc-8Step_pruned_comfy` 在同一文件里并存两种拼写——`final_layer.*` 用 kohya（`lora_down/up`，4 对）、`blocks.*`+`token_refiner.*` 用 peft（`lora_A/B`，258 对）。本机 `Adapter::index_suffix_()`（`runtime-lora.cc:308-330`）**取扫到的第一个因子张量**决定整文件后缀，而 `tensor_names()` 源自 `std::unordered_map`（`metal-llama-weights.h:296`）⇒ **迭代序不定**。两种结局：扫到 `lora_A` → 258 对绑定、4 对落空；扫到 `lora_down` → `lora_B` 被算成 `lora_up`、**258 对全失配**。**修法**：① `resolve_()` 对 A/B 各自试两种后缀（而非全文件唯一）；② 或 `index_suffix_()` 统计各拼写出现次数取多数。改动小、风险低。**验收**：同一 build 连跑两次，`modules` 计数必须一致且 ≈262 |
| **P52 ★ 像素头（DWD 推理侧）通路（新，低）** | 低 | 无（只记存在性） |  **K228**：`pocis/MiniMax-H3-Video-PixelHead`（**95,858,352 B / 92 tensors / 全 F32**，bf16 版 49 MB）metadata `arch minimax_h3_video_pixel_head_v2`、`d_feat 5376`、`d_lat 96`、`depth_s4/s8/s16/s32 1/2/2/2`、`frame_per_token "1,4,4,4,4"`、`latent_input "x0_hat_vid_1x2x2"`、**`eval_psnr_db 31.97`**、作者自标 `experimental_preview_v0.2.0_not_recommended_for_production`。本机 `pixel_head` grep = **0**，且需 `x0_hat_vid_1x2x2` 这类内部张量 hook 点 ⇒ **不做私改**，等上游或第二个独立实现 <br><br>**【第 34 轮 K236 改口径】** 已出现**第二份互不兼容实现**：`Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ:loras/pi_h3_4step_dwd_head_gptq_int8`（**171 tensors**，全 `dwd_pixel_refiner.*` + `dwd_norm_out.*`，`feature_expand` / `first_frame_proj_out` / `register_tokens`；无 `lora_*`）。两家**张量名与拓扑都不同** ⇒ P52 从「等一个实现」改为「**两家不收敛，等上游统一，不私接**」；本机 `dwd` grep = **0**，`_step_out` 只是多步输出 Linear 数组，不是像素 refiner。 |
| **P48 ★★ VAE int8_convrot 通路（新）** | **中（首个「静默错值」级缺口）** | 无（**解成 BF16 是最省事的验证路径**） | **K217**：社区 4 个 int8 VAE（lite **1.04 GB** / lynnreal 2.14 GB / mt 2.81 GB / 官方 3.17 GB，README 自报 decode **~2×**）带 `I8+U8 各 48` + 标量 `weight_scale` + `comfy_quant {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`；但本机 `metal-minimax-h3-video-vae.cc:852-870` 只认 **`.scales` + `.biases`**（`_quant_bits` 4/8、`_quant_group` 默认 64，来自 config 的 `quantization.{bits,group_size}`）。**失效形态**：`_quant_bits == 0` → 直接 dense 路径拿 I8 张量 → **把整数码当像素值 → 画质崩塌、日志无错**。三条路：① `linear_()` 加 comfy 分支；② **转换脚本解成 BF16**（lite VAE 1.04 → 约 4 GB，本机可接受，且能先验「lite VAE 画质是否可接受」）；③ 等上游 |
| **P47 ★ int8 适配器因子通路（扩写为「三处盲区」）** | 低→**中**（因 P48 同族且更危险） | 无（只影响社区 int8 LoRA / int8 基座 / int8 VAE） | **K199**（适配器）：`runtime-lora.cc` 的 `take_()` / `take_f32_()` 只分支 BF16/F16/F32，`format_of("I8")=kNone` → `_skipped` → 静默不生效。**K200**：SOLRICKS 那种 `.alpha` 是量化 scale（3.96e-4），`alpha/rank` 折出约 1e-6。**K214**（基座 w6a8）：名字门 + K/32 块 scale 布局门双拒。**K217**（VAE）：命名契约不同，失效是**错值**而非跳过。最低成本仍先加 warning（`_skipped > 0` 时 `session()->warn`），**但 VAE 那条必须优先修** |
| **P46 ★★ 换文本编码器（第 63 轮重写：失败位定序 + 工作量下调）** | **中**（工作量由「中高」下调「低」：转换器=6 行重命名 + 1 次 F16→F32） | **K233**：sd.cpp **PR #2424 已合入**（`439e77a5`，11-26T13:12:17Z），`mmh3-8b-ClipProj{,-mlp,-v3.1,-v3.1-mlp}` **四种全支持**；本机 `minimax-h3-text-encoder.cc:655-690` 仍只有 **6 张量、无 MLP** 单一方言。**K237/K238** 出现第三方言（闭式 Ridge，4 张量、无 std/sink），但同仓 README R² 0.99 与 metrics.json 0.037 矛盾 ⇒ **数据不可用**。 | **先选方言再实现**，三候选：① 现有 6 张量（`input_mean/input_std/proj.weight/output_mean/output_std/sink_embedding`，首行被 `sink` 顶替）② ClipProj（no-mlp / mlp）③ 闭式投影（4 张量）。**建议路线**：做 ②→① 的转换器——ClipProj 的线性投影 + 常数 `std`/`sink` 即可构出 6 张量，**改动最小且不碰 kernel**。验收：同 prompt 的 text conditioning 余弦 ≥0.99 + 成片 PSNR 对照（K203 的 14.8 dB 是下限参照）。**★★★ 第 63 轮实读更正（K477/K478）**：① 失败位是 **5 个**且排序按源码判据书写顺序 —— **dtype（`ti->dtype != "F32"`，ClipProj 全系 F16，最先命中）→ 键名 → 形状 → 尺寸 → 多条 tap 求交（ClipProj 单 tap=24，此条不适用）**；② 键名 **6 对 6 一一对应**（`W↔proj.weight`、`mean_in↔input_mean`、`std_in↔input_std`、`mean_out↔output_mean`、`std_out↔output_std`、`sink_out↔sink_embedding`），转换器是**纯机械重命名**；③ `:670` 的 warn 写「missing or not N f32 values」，**「missing」会把人引向键名，实际是 dtype**；④ `-mlp` 变体（K479）`mlp_hidden` **恒 32768**、体积 **19.2×**、本机无 `mlp.0/mlp.2` 路径 ⇒ 要新增 2 个 GEMM + GELU，**不可用重命名解决**。**交付物**：`scripts/clipproj_to_connector.py`（≈30 行，读 ClipProj safetensors → 写 `text_connector/` + `config.json`：`_class_name="PH3ImageTextConnector"`、`hidden_state_indices=[24]`、`text_hidden_size=d_in`、`out_channels=5120`），零下载（源件本机已有或可 Range 取 26 MB 的 4B v3）。 |
| **P44 ★ Fusion-pruned 本机实测（W4A8 档）· 前置 3 条（第 33 轮加「避开混合拼写」）** | **高（首选；选件须避开 K221/K222）** | ① 下 `Kijai/MiniMax-H3-experimental:minimax_h3_ref2va_pruned_w4a8_mixed`（**11,770,657,048 B = 10.96 GiB**）+ `lightx2v/Minimax-H3-Turbo-Fusion:pruned/…_4step_v1.0_lite_r32_pruned_comfyui`（**818,925,468 B**，HF 与 ModelScope 逐字节同；取 4 步档）；② **`video_shift` 6.0 → 12.0**（K187 官方 Ref2AV 训练分布）；③ **【K221/K222 新增】选件避开 `vantagewithai` 的 `Acc-8Step_pruned_comfy`**（同文件 kohya+peft 双拼写 + `reshape_weight` 补丁支 → 绑一半且不确定），仍用 Kijai W4A8 + Fusion `lite_r32`（纯 peft、alpha==rank） | **K212 关闭第③条前置**：Fusion pruned 逐模块 alpha **全体 == rank**（adaln **32/32**、out_proj+fc1+fc2 **320/320**、qkv **960/960** = 320×3）⇒ **`mul ≡ 1.0`，按原样绑定，无需折算**；属 K188 的「倍率」语义而非 K200 的量化 scale。**⚠️ rank 三档极差 30×**（32/320/960），`lite_r32` 档是另一套（32/96）——**不要用 full 档 alpha 表套 lite 档**。**K213**：AdaLN 修正是 **51 个 `diff_b` + LoRA 因子**（**0 个 `.diff`**），本机 `bind_pruned_adaln_` 走 is_b 分支只写 bias 半区，与 LoRA 因子不重叠。**K178** dylib 已含 `w4a8_to_i8` + `h3_adaln_pruned_f16`；**K179** 少下 9.20 GB；**K174** catalog 无条目 → 手工 `hf_dir`。**第二臂（可选）**：K198 的 `latent-upscale` 做 refiner 前后对照 **【第 34 轮 K240】** ModelScope 复核 `lightx2v/Minimax-H3-Turbo-Fusion` 共 **48 项**：`pruned/…_4step_v1.0_lite_r32_pruned_comfyui` 与 `…_8step_v1.0_lite_r32_pruned_comfyui` **同为 818,925,468 B**。**【第 35 轮 K250 结案】sha 全异**（`4step_lite_r32 = fc088567…` / `8step_lite_r32 = 425d1c1c…`；全量档 `86449d1d…` / `8208de8c…`）⇒ **4/8 步不可原槽互换，只取 4 步档**；另根目录 8 个非 pruned 件（3,778,242,236 / 5,209,509,820 / 808,241,732）与 `pruned/` **不是同一批**，别混引。 |
| **P49 ★ WaveCut/one-hot 时调制剪枝形态的可读性（新）** | 低 | 无（需改 A/B 判据，非下载） | **K211**：`Jianqiao1/MiniMax-H3-Image-Lossless-Pruned-ComfyUI` 的 bf16（40.2 GB）与 int8（21.0 GB）**本机皆拒载**——无 `model.diffusion_model.` 前缀、无 `adaln_t_table`、AdaLN 宽 8、`time_embedder` 极窄（`proj_in [16,256]`/`proj_out [8,16]`）⇒ `comfy_saved` 两条判据全不满足，fail 在 `metal-minimax-h3-transformer.cc:657-661`。**为何不能靠补旁挂表绕过**：本机 pruned 分支要求 `curve_grid >= 2 且 time_dim == 8`，而本件的「8」是 `proj_out` 输出维度，语义不同。⇒ 若要读，需在上游加「one-hot 时编码」识别分支（属新架构变体，**不建议本机私改**；与 P42 同类：等上游） |
| **P50 ★ 「ref LoRA」＝ FL2VA→Ref2VA 差分（新，跟踪）** | 低 | 无（只记存在性） | **K216**：Kijai README 原文「ref lora is the difference between fl2va and ref2va, completely experimental」；`wip/minimax_h3_ref2va_pruned_w6a8_g32` 指向 `Comfy-Org/comfy-kitchen` PR #191。若成立，则**一份 FL2VA 权重可覆盖两任务**（省一半磁盘）。与本机「两 partition config 字节相同、行为不同」并存。**待复现** |
| **P45 ★ FastH3-VSA（gate_compress）缺口跟踪** | 低 | **K195 修正**：无（只盯 fork 分支，且合入前需 rebase 一个月演进） | **K181**：`Kijai/…:minimax_h3_fastvideo_vsa_datafree_1300step_4step_int8_convrot`（21.33 GiB / 1082 tensors / 250 层 int8_tensorwise）已落地社区，但本机 `grep gate_compress` = **0**，`untranslatable_tensor()` 对无 native 名 tensor **整文件拒绝**。上游 **issue #56**（`AugustRush/vpipe:omniref-vsa`，15 文件 746 行，GitHub 报 **Able to merge**，2026-10-22，**0 评论 / 已 34 天**）的失败原因与实测逐字一致。⇒ 与 P42 不同类：**不需改 kernel，只需名字映射合入**。合入后本机需更新 build 才能跑 |
| **P42 H3-Tiny 剪枝家族本机可行性** | 中 | ⛔ **阻塞（K163 重写）**：不只是「catalog 无 h3_tiny 条目」，而是 **loader 硬 gate** ——`metal-minimax-h3-transformer.cc:830` 要求 `pruned() && time_dim == 8`，而 `time_dim` 取自 `adaln_t_table` 第 2 维；H3-Tiny 是 **[1025,16]** → 加载即 fail。Metal kernel `h3_adaln_pruned_f16` 亦硬编码 `k<8` | **K162 权重头实测**：42 块（0–41）、`[1025,16]` F32、`adaln_proj.linear.weight [96768,16]`；14B INT8 FFN **9984**（bf16 是 9792，ConvRot group 256 对齐）；FewStep 版无 `adaln_t_table`，改双段 `.linear_1 [8,2688] + .linear_2 [96768,8]`。**K165**：与官方 pruned（50 块 / [1025,8]）在 qkv/out_proj/fc1/fc2 上逐形状一致 → **只差「块数自适应 + AdaLN 宽度参数化」**。**下一步不需要下载**：① 向上游提 issue/PR 支持任意宽 pruned 曲线；② 或本机打补丁把常量 8 改参数（kernel + 校验双改，`.h:138-142` 已有 `curve_grid` 变量可复用）。**不建议自行改源码**（会与上游 a6a1f53 冲突） |
| **P39 定时任务会话空壳根治** | 高 | ✅ **实质闭环（2026-11-25 02:30，第 28 轮第 4 次完整链路）**：launchd + 无头 CLI 连跑 4 轮（R=26 / R=27 / R=28）。04:30 槽曾实测因 `Upstream response stream was interrupted` 失败、兜底正确删锁不推进（K154） | 方案=launchd + codebuddy 无头 CLI 独立进程绕开会话层。已破四关：K145(bundle 分派)/K146(模型 ID 别名)/K147(CLI 僵死占锁+看门狗)/K154(流中断兜底)。**残留风险：上游长连接偶发中断，无重试机制** → 见 P41。详见报告 18.30–18.37 |
| **P40 4 步适配器「运动场景」验证 + v1.3 换槽 A/B** | 中 | 待验证（合并两项）。**K156 限定**：4 步线自 10-20（v1.3）后冻结 36 天，换槽 A/B 价值下降；8 步 v1.2 是结构性变更、**不可**换槽。**K166**：H3-Tiny 的 50 步/shift12 与本路线不同赛道，不可混比。**K188 新增前置**：换槽前必读 `__metadata__.alpha`——v1.0/v1.1=**128**、v1.2/v1.3=**8**，形状全同但等效强度差 16 倍；不核 alpha 会把 v1.3 误判为「效果变差」 | ①**K152**：社区称 4 步在快/大运动会糊成拖影（二手待复现）；本机 18.21 的「4 步细节能量 170.6 > 8 步」是**静态/慢速夹具**，需运动夹具复测定稿。②**K151/K156**：v1.3 与 v1.2 字节级同构可换槽，但 4 步线已冻结 → **优先做运动夹具复测，换槽降为可选**。**成本**：+1.38 GB 下载 + ~29 min 生成 |
| ~~**P41 P39 上游流中断重试**~~ → **已完成（2026-11-27，本轮）** | — | — | 04:30 槽 `Upstream response stream was interrupted` 导致空跑 4 min 54 s；`cb_exit=0` 掩盖失败（K154）。**已实现**：runner 把 CLI 执行抽成 `run_cli()`，`cb_exit=0` 但 round 未推进时自动重试 1 次（新 session-id 避免看门狗误 kill、重建并发锁、间隔 30s）；真失败（如 timeout 124）不重试。4 场景隔离测试全过（success 1 次 / 假成功→重试成功 2 次 / 两次假成功失败 / 真失败不重试） |
| **P43 零下载权重头核验纳入常规检索（新）** | 低 | 无（<2 min/模型） | **K162 方法论**：`Range: bytes=0-7` 取 u64 长度 → `Range: bytes=8-(7+len)` 取 JSON header，可得全部张量名/shape/dtype/内嵌 metadata。对任何候选新权重，**先读头判定「本机 loader 会不会 fail」，再决定是否下载**。已证明可用于：H3-Tiny（判出 16 宽被拒）、Comfy-Org pruned（判出 8 宽可读）。建议固化为 `scripts/safetensors-peek.py`（**未建，待用户确认**） |
| **P36 pi-H3 原生适配器本机复现** | 中 | 待验证（前置：build 更新到 a6a1f53 + prepare-pi-h3 权重账）。**K153 依据**：DWD 原论文证明只微调末几 block + 线性 head → P36/P37 前置可合并 | K128/K129：适配器自带 step grid + 精确 handle；DWD 免 VAE 解码（f32 0.0053 / 参考自身 bf16 0.0052）。vpipe 原生第三路线，优先于外部 LakonLab 栈复现 |
| **P37 LoRA 训练 24GB 显存账** | 中 | 待验证（K131 调制表折叠 + K133 记账修正后重测峰值）。**K153 补强**：DWD 论文「仅末几 block 微调」可作 24 GB 降本备选 | K130：train-lora 训练 H3 DiT 两 partition；本机首次涉及「训练」能力族。需确认 24 GB 能否承载 |
| ~~**P38 定时任务调度加固**~~ → **已完成（18.26.7，用户选方案①）** | — | — | 恢复 4 槽制（重建 02:30 id c17d1b23 / 06:30 id 94c4eadb，四槽均 ACTIVE + prompt 统一新基线）；防休眠核查通过（AC sleep 0 + autostart 已配，无需 caffeinate）；三级兜底机制生效。残留风险：应用手动退出不自愈（已知限制，需 launchd 守护才彻底解决） |
| ~~**P32 RelayVSR 2× 真值对照**~~ → **已完成（18.22）**：2× 档 =「向真值收敛的欠估增强」（纹理量 = 真值 0.785×，与 4× 的 1.76× 编造方向相反）；双超分档定位修订为分工（FlashVSR 4× 风格化 / RelayVSR 2× 保真） | — | — |
| ~~**P29 RelayVSR 2× 实测**~~ → **已完成（18.21）**：832×480→1664×960 跑通 | — | — |
| **P30 d72c22f 漂移基线重测** | 高 | 无（零下载） | 新 build 同 seed 复跑对照（历史漂移基线只适用 33cda00）；顺带验证长提示词 band 化对短 prompt 是否零影响 |
| **P31 sgm_uniform/beta 网格 vs 默认 5s 片实测** | 中 | 无 | P28 只测了静态夹具；动态场景的 σ 细扰是否同场景待验 |
| ~~**P33 RelayVSR 接缝周期判据定标**~~ → **已完成（18.25）：判据重大修订** | — | — | ★★★ 124 帧原片本身 peak_excess 1.970/f_ratio 4.331 **强于**超分片 1.921/3.562（同 peak_k=11）→ 脉动是源片固有非超分接缝，推翻 K104 归因。绝对阈值作废，判据改为超分/原片比值（强制加原片对照臂）；本轮比值 0.82<1 无超分脉动。 |
| **P35 768p 重生成高清化 Negative 复盘** | 低 | 无 | K123 已定论「重生成高分辨率 + 恒定码率 = 更糊且换场景」；高清化统一走 RelayVSR 2×（K124）。本项仅条目留存，无需实验 |
| **P98 ★ H3 6-bit MLX affine 解码位（新，第 50 轮）** | 低（登记不做） | 需在 `linear_`/`i8_linear_` 放开 6-bit 解码（值打包方式按 MLX 布局定，3 值/16-bit 或 2 值/3 字节），并给 `to_bf16_` 加 `U32` 分支；同时把 `quant_config.json` 纳入声明源 | **K377/K378**：`Mrbizarro/minimax-h3-small-pack`（11-30）DiT 35 分片 16.69 GB + 文本编码器 16.03 GB 全为 MLX affine 6-bit g64 + AdaLN 8-bit；本机三处钉死 `{4,8}`（`transformer.cc:5671/1126/1701` + `model-quantize-stage.cc:103`）⇒ 6-bit 被塌成 4 或拒，退化后 `U32` 在 `to_bf16_` 报空 ⇒ 加载整体失败。前置成本 33 GB 下载 + 新内核 |
| **P99 ★★ 判据表补第 5、6 列（新，第 50 轮）** | 中（零下载，立即可做） | 无（只改文档表格） | **K362/K367/K370/K377**：现表 4 列（契约内可读 / 量化族 / 装配位 / 语义可跑）不够用，补 **第 5 列「机制可跑」**（hold map / band 裁剪 / 块重入 / overlay 装配位）与 **第 6 列「值编码」**（`bits ∈ {4,8}` / 有无 `biases` 非对称）。重排四件可暴露「同一件踩两个坑」的先后（如「6-bit + 42 块」应先撞装配再撞位宽） |
| **P100 ★ `quant_config.json` 声明源不对齐（新，低）** | 低（登记纪律即可） | 若要支持：一处约 20 行 JSON 合并（把 `quant_config.json` 的 `bits/group_size` 并入 `config.quantization`） | **K377**：本机读侧只认 `config.json.quantization`（`model-detect.cc:576`、`transformer.cc:5659-5684`），`quant_config.json` 读侧 grep = **0**（`model-memory.cc` 认的是 `hf_quant_config.json`，且只用于 NVFP4 显存估算）。⇒ 纪律：**作者只写 `quant_config.json` 的件一律视为「无量化声明」** |
| **P101 ★★ Ref2VA × guides 共存（`frame_index` 语义）（新，第 51 轮）** | 中（零下载可设计，实现量不小） | `build_ref2va_packed_sequence` 加 `guides` 参数 + `Reference` 增「锚在输出帧 N」表达 + `generate-video-stage.cc:5173` / `:6823` 的互斥 warn 改成分流 | **K385**：sd.cpp PR #2463 给 `reference_blocks` 加可选零基 `frame_index`，带帧号的块排所有 reference span **之后**，于是「参考图 + 首尾帧 guide + 锚在第 24 帧的音频 guide」可同请求；280 输入回归逐字节相同，5090 首帧 37.6 dB / 尾帧 30.6 dB / **错位仅 9.5·9.4 dB**。本机侧三处证明是**布局能力缺口**：`docs/MINIMAX-H3.md:1477-1481` 明写「没有槽」、`generate-video-stage.cc:5173/6823` guide 只走 keyframe 布局、**`minimax-h3-layout.h:301-306` 签名根本没有 guides 参数** |
| **P102 ★ 声明封装位置三态识别（新，第 51 轮）** | **低（约 30 行，最便宜的两项之一）** | `comfy::is_component(p,"config")` 为 false 时先查 `__metadata__` 有无 `format`/`group_size`/`hadamard` 指纹；命中则别去读 `config.json`，直接报「这是自包含量化件，本机不认它的封装」 | **K382/K383**：Tela 三件的 `__metadata__` 有 `format` 等 9~13 个键但**无 `config`** ⇒ `is_component`（`comfy-checkpoint.cc:110-120`）false ⇒ 落 `config.json` 分支 ⇒ `ifstream` 把 safetensors 二进制当 JSON ⇒ `fail("cannot parse <path>")`。**当前错误信息指向"文件损坏"，实际是封装位置不对** |
| **P103 ★ `unsupported_quant` 补 `axmodel` marker（新，第 51 轮）** | **低（一行常量）** | `kMarkers[]`（`comfy-checkpoint.cc:125-127`）加 `axmodel` / `axdiffusion` | **K389**：`AXERA-TECH/MiniMax-H3-AX8860` 全栈 `.axmodel`（含文本/视觉编码器、DiT、视频/音频 VAE），是第 4 种件形态「引擎导出」；当前闸的语义漏了这一类 |
| **P104 ★★ 覆盖件识别（新，第 52 轮）** | **低（约 25 行，零下载，最便宜的本轮项）** | `MetalMiniMaxH3Transformer::load()` / `config_from_json()` 入口加一次探测：`has("blocks.15.mlp.experts.0.fc1.weight")` 或 `has("blocks.N.mlp.router.weight")` 且**无** `condition_proj` ⇒ 直接报具名错误「this is a block-level override (blocks 15-34), not a loadable checkpoint」 | **K391**：`Winnougan/MiniMax-H3-MoE-Experts` **1100 张量全在 `blocks.15-34`**，`blocks.0` 不存在。本机现在报的是 `cannot read the H3 dimensions off it`——**指错方向**。这一步只把错报对；真正的能力要 P105。 |
| **P105 ★★ 未消费张量报告（新，第 52 轮）** | **中高（改装配主干）** | 装配完成后扫描权重仓中**未被任何绑定名消费**的张量，超阈值（>1% 或 >0 个 `blocks.*`）即 warn / fail。可抄 `qwen-raw-layers.cc:458` 的 `consumed[]` 先例 | **K391/K382/K362**：这是**根因修**——一次覆盖「覆盖件静默丢弃」「双前缀静默只读 25%」「键名漂移」。**没有这一层，「load() 成功」永远不等于「所有张量都被用上」**。 |
| **P106 ★ 声明层级校验（新，第 52 轮）** | **低（约 10 行）** | `transformer.cc:615-628` 在 `image_model` 缺失时先看 `cfg` 是否只有 `pdd_*` 键；是则报「this file's `config` carries the PDD inference grid, not the architecture」，而非「not a minimax_h3 checkpoint」 | **K392**：同仓 `image-int4` 件的 `__metadata__.config` 内层 schema 是 pdd 网格。可与 P102 合并为「声明与报错对齐」一次小改。 |
| **P110 ★★ 「latent upscaler 的 2D/3D 变体判别」（新，第 54 轮）** | **中（零下载可做，本机无 2D 件可验）** | `metal-minimax-h3-latent-upscaler.cc:209-214` 的自检从「`conv_in.weight` **必须 5 维** + 3×3×3」改为**判别式**：**4 维** ⇒ 2D 分支（网络在 `resizer.` 下，需加前缀解析）；**5 维** ⇒ 沿用现 3D 分支。⛔ 先等 sd.cpp **#2357** 是否合入（open 17 天无更新） | **K404**：sd.cpp **#2357** 的判据是**维数**——`resizer.conv_in.weight` 4 维 = 2D / 5 维 = 3D，两代共用 `h3_latent_upscaler.hpp` + `stage A → bilinear resize → stage B`。本机硬写 5 维 ⇒ **同族 2D 件会报「not the MiniMax-H3 latent upscaler」，而它就是**。⇒ 与 K391 覆盖件、K392 声明层级同源：**自检应写判别式，不写唯一值断言** |

## 每日知识增量（2026-12-12 06:30 · 第 78 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 78 轮（K630–K634）；主报告对应第 **18.78.1–18.78.6** 节。检索 06:30–06:55（约 25 min）。**0 权重全量下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈180 KB 文本：1 份 39 文件提交 diff + 1 份 PR body + 1 份 ModelScope 文件表 + HF 模型 JSON）。快照落 `report/snapshots/ms-20261212-0630.json`。

| # | 知识 | 来源 | 日期 |
|---|---|---|---|
| **K630** | ★★★ **LightX2V #1795（12-09，39 文件 +506/−833）是 H3 单日最大工程改动**：① `shard_packed_sequence` **重写**为连续切分 + 仅传输尾部 pad，删掉 `shard_full_packed_sequence` 与 `aux_length/main_shard_length`，改为 **`valid_seq_len/local_valid_len`**；② `fused_qkv.py` 重写成 **`_qk_norm_rope_kernel`**（Q/K 2D 块 `BLOCK_H×BLOCK_D`，fp32 rmsnorm→cast→cast→rope 配对），**V 移出核**；配置新增 **`use_fused_qkv_norm_rope: true` / `rope_compute_dtype: "bf16"`** | `commits/c5759bed` 全文 diff + `configs/minimax_h3/minimax_h3_sp.json` | 2026-12-09 |
| **K631** | ★★★ **H3 video VAE 解码已流式化**：`_decode_windows(latents) -> Iterator[Tensor]`，逐 `stride=tokens_chunk_size` 窗取 `start:start+stride+token_overlap` → `decode_spatial_tiles(clip, layout)` → `_blend(overlap, chunk, frame_overlap)` → `yield`；窗间只留 `frame_overlap`；`remaining` 逐窗截尾。旧 `_get_all_tiles`/`_decode`/`_decode_parallel`/`num_tiles` **全删** ⇒ **流式是重构不是开关**（同 K624）。本机 `stream_vae`/`decode_spatial_tiles` **0** | 同上 diff（`video_vae.py` 72/130、`minimax_h3_causal/streaming.py` 3/12） | 2026-12-09 |
| **K632** | ★★ **MP4 写出改 ffmpeg 子进程**：`DEFAULT_X264_OPTIONS={preset:fast, crf:25, thread_type:frame}`；`write_rgb_video()` 奇数宽高 **yuv420p→444p 自动降级 + warning**；writer 去掉 cuda stream 同步、硬校验 `b==1 and c==3`。**本机对照**：`SaveVideoStage` 默认 **`h264_videotoolbox`**（dylib 原文「no licence obligation -- libx264 is GPL and cannot ship in an FFmpeg build this project redistributes」），`video_crf` 默认 **-1=UNSET** ⇒ **编码器选择是许可约束而非性能选择** | `video_writer.py` 8/10 + 新文件 `utils/video_io.py` +35 + 本机 dylib | 2026-12-09 |
| **K633** | ★★★ **SP 的 pad token 进 attention ⇒ 输出非位精确**：PR #1718 实测 480×800（4875 token）SP2 pad=1 时 **video L2 1.90e-2 / audio 1.99e-2**（audio 经 video→audio cross-attn 的 gather key 被污染），pad=0 时位精确；反例 **544×960 @241 帧 = 15810 token（SP4 pad 2 / SP8 pad 6）**。**与 K630 对撞**：`#1795` 注释自称「padding only the transport tail」，但只加了字段、未读到 mask 消费点 ⇒ 标**待验证** | `pulls/1718` body + files（14 文件，`ring_attn` 25/10、`ulysses_attn` 29/14） | 2026-12-10 |
| **K634** | ★★ **快照**：HF `MiniMax-H3` **5,509,574 dl（+0）/ 7,158 like（7149→7158 = +9）/ 280 文件 / `lastModified` 连续 21 天**；ModelScope **31/26/75,804,462,395 B** 与 `ms-20261212-0430.json` **IDENTICAL**（落 `ms-20261212-0630.json`）；vpipe star 294（+0）、open issue 14（集合不变）、open PR 0、HEAD `e4c67b68`（第 3 槽连续） | GitHub + hf-mirror + ModelScope | 2026-12-12 |

**印证 / 冲突**：★★★ 印证 K624 —— LightX2V 的「流式」一律是**删旧实现换逐窗/逐块**，不是开关；★★ 印证 `feedback_snapshot-diff-over-count` —— diff 判零变化一次成功，且**顺带暴露 K628 复述的中间值（like +2）已过期**（真值 +9）；★★★ 冲突（待验证）K633 ↔ K630 —— `#1795` 的「只 pad 传输尾部」需要读 `ulysses_attn.py` 的 `valid_seq_len` 消费点才能确认，**注释不是判据**。

**决策**：**P162 升级仍是唯一阻断项**；新增 **P167**（读 `#1795` 提交后的 `ulysses_attn.py` / `attention` 侧 `valid_seq_len` 消费点，判定 pad 是否真被 mask，结清 K633）。**本轮 0 实验**。

## 每日知识增量（2026-12-12 04:30 · 第 77 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 77 轮（K621–K629）；主报告对应第 **18.77.1–18.77.6** 节。检索 04:31–04:45（约 14 min）。**0 权重全量下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈120 KB 文本 + 2 份文件表，快照落 `report/snapshots/ms-20261212-0430.json`）。

| # | 知识 | 来源 | 日期 |
|---|---|---|---|
| **K621** | ★★★ **本机能力自证必须量 `libvpipe.0.dylib`（59 MB），不是 `Helpers/vpipe`（107 KB launcher）**：launcher 上 `VPIPE_H3_VVAE_ENC_PROFILE`/`sage_pv8`/`sage_attn needs matrix cores` 合计命中 **0**，dylib 上 **10**。dylib 实测 `sage_attn` 错误串 **20 条**、`VPIPE_H3_*` 旋钮 **≥20**（`VVAE_ENC_PROFILE`/`FVAE_NO_NAX_ATTN`/`AVAE_NO_MMA`/`ANE_QKV`/`CONVROT_NATIVE`/`ADALN_BAKE_MAX_MB`/`BAND_ROWS`/`FUSED_ATTN`/`ENC_STREAM`…）、`gguf` **43**；**编辑族 6 键 / 控制族 4 键 / `minimax_h3_causal` 仍全 0** | 双二进制 `strings \| grep -c` + `file` + `ls -l` | 2026-12-12 |
| **K622** | ★★ **open issue 实数 14 不是 12**：`[59,58,56,55,53,52,49,48,45,41,34,31,17,15]`，漏掉 **#17**（M3 Pro 长跑，8-30）与 **#15**（`src_model` 裸仓库，8-27）两条 8 月陈案 | `open_issues_count` + `issues?per_page=50` 全枚举 | 2026-12-12 |
| **K623** | ★★★ **`minimax_h3_causal` 已升为通用 AR 视频 runner**：PR #1811（SenseNova-Realita 的 GGUF）把 **12 个配置全放进 `configs/minimax_h3_causal/5090/gguf/`**；**`video_flow_shift = 5.0` 是 flow shift 第三个实例值**（前两处 12 / 3）；`vae_attn_type` 是独立于 `attn_type` 的第二个键 | `pulls/1811/files` + 配置原文 | 2026-12-11 |
| **K624** | ★★ **PR #1808 修掉 causal 的 CPU offload 死路**：`cpu_offload` 从 `unsupported` 移出、改为强制 `offload_granularity="block"`；新增 `MiniMaxH3CleanBlockOffloadInfer` 双继承；KV cache 增 `block_offload` 参数（常驻层复用 per-layer workspace，流式层共享一份只分配活行） | `pulls/1808/files`（`kv_cache.py` +59/−56 等 4 文件） | 2026-12-11 |
| **K625** | ★★ **H3 video VAE 注意力是「4 选 1 fail-loud 白名单」+ 几何钉死**：`{torch_sdpa, sage_attn2, flash_attn3, minimax_h3_xpu_cute}`，PR #1776 加第 5 个 `aiter_attn`（ROCm CK FMHA，2.0–2.2×）；**decoder 每 tile 1.8k–2.7k tokens / 32 heads × 64** | `pulls/1776/files` + PR 描述 | 2026-12-01 |
| **K626** | ★★ **LightX2V issue #1791 自认 4D `[B,F,1,C]` 广播静默错值**：ltx2 `fused_rmsnorm_modulate` 在 `SB=1 & B≥2` 时越界；wan `fuse_scale_shift_kernel` 不查 `dim()==3` 就 squeeze ⇒ **batch 0 后半段用 batch 1 的 scale**（纯错值）。H3 的 AdaLN 正是同形 | `issues/1791` 正文（逐行引源码行号） | 2026-12-07 |
| **K627** | ★ **PR #1810 收口 `torch.cuda.*` 为 `device_utils.py`**（`get_device_module`/`empty_device_cache` 等 4 个）+ `async_vae` +87/−39；本机 `async_vae` 命中 **0**，且 `async_vae_decode` 在 H3-causal 的 `unsupported` 里 | `pulls/1810/files` + dylib `strings` | 2026-12-11 |
| **K628** | ★ **快照首次跑通 `(Name,Size)` 全量 diff = ZERO-DIFF**（31/26/75,804,462,395 B，落 `ms-20261212-0430.json`）；HF **5,509,574 dl（+0）/ 7,149 like（+2）**/ 280 文件 / `lastModified` 连续 **20 天** ⇒ **修正 K618 的「三项零变化」** | ModelScope + hf-mirror | 2026-12-12 |
| **K629** | ★ **ComfyUI 4 条 / sd.cpp 2 条逐条 `files[]` 核实 H3 零动作**（`-L` 破 301）；生态最新 H3 动作仍是 ComfyUI `#18368`，实测确认只改 `comfy/text_encoders/minimax.py` 1 文件 | 两仓 commits + 逐条 `commits/<sha>` | 2026-12-11 |

**印证 / 冲突**：★★★ 印证 K621 —— 「本机有没有」的答案质量取决于量在哪个二进制上（与「件 metadata 自述不可信」是同一类错误的两个方向）；★★★ 印证 K623 —— flow shift 是**配置项**不是模型常量；★★ 印证 K625 —— 白名单 fail-loud vs 本机「默认开 + 环境变量关」= 量化失效三层的**后端层**；★★ 冲突 K622/K628 —— 修正 K619 的 issue 计数与 K618 的 like 增量。

**决策**：**P162 升级（≥ `e4c67b68`）仍是唯一阻断项**；新增 **P166**（把 dylib 上 20+ `VPIPE_H3_*` 旋钮与 20 条 `sage_*` 错误串整理成「本机可调面清单」补进技能包 references）。**本轮 0 实验**。

## 每日知识增量（2026-12-12 02:30 · 第 76 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 76 轮（K611–K620）；主报告对应第 **18.76.1–18.76.6** 节。检索 02:31–02:45（约 14 min）。**0 权重全量下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（只读 ≈110 KB 文本 + 1 份 ModelScope 文件表，快照落 `report/snapshots/ms-20261212-0230.json`）。

| 编号 | 一句话 | 类别 |
|---|---|---|
| K611 | H3 流式分块在 LightX2V 成独立 model_cls `minimax_h3_causal`，chunk=5/sink=1/latest=2/audio_latest=9 硬校验 | 上游能力 |
| K612 | RoPE 是段内有界时钟：超窗后整体平移，保相对 A/V 时序 | 上游能力 |
| K613 | KV 三键生命周期，音频比视频多留 7 块；block_offload 每层只 retire 一个 | 上游能力 |
| K614 | renoise 联合 AV 去噪 + video/audio 双 shift（12/3）；**修正 K169 的 shift 单一值** | 修正 |
| K615 | PR #1778（open）编辑五模式：remake/swap/removal/motion_transfer/character_swap | 上游能力 |
| K616 | 编辑 LoRA 依赖链可核名，含 `b25-49-int8` 尾部半量化 | 件清单 |
| K617 | ComfyUI 5 条 / sd.cpp 4 条逐条 files[] 核实 H3 零动作 | 快照 |
| K618 | ModelScope 三数全等；HF 连续 19 天未动；快照首次落仓 | 快照 |
| K619 | vpipe 零增量（HEAD 恒 e4c67b68），release 落后 main 1 个提交 | 快照 |
| K620 | 本机编辑族/控制族 strings 双零命中，P162 范围确认 | 本机 |

**本轮新增待办**：P165（本机流式分块与 LightX2V 四常量对齐，需 P162 升级后）。

## 每日知识增量（2026-12-12 00:30 · 第 75 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 75 轮（K599–K610）；主报告对应第 **18.75.1–18.75.6** 节。检索 00:30–00:52（约 22 min）。**0 权重全量下载 / 0 生成 / 权重目录 0 写入**（只读 ≈3.1 MB 文本：`docs/MINIMAX-H3.md` 303 KB + `minimax-h3-text-encoder.cc` + 2 份 commit JSON 文件表）。

| 编号 | 一句话 | 状态 |
|---|---|---|
| K599 | H3 官方 ControlNet = `MiniMax-H3-Fun-Controlnet-Union-2.0`（13.5 GB 第二 checkpoint，10 块零初始化投影加到主块 0/5/…/45），**不是 LoRA** | 待升级复现 |
| K600 | 四键 `controlnet`/`controlnet_scale`/`controlnet_places`/`controlnet_audio` + `vae-encode.masked_pixels` **`pre_norm`/`post_norm` 双洞色协议（文件无标识、配错只 warn）** | 待升级复现 |
| K601 | 控制块代价：TFLOP/步 +21% 而时间 +27%，差额 = 流式块每步约 1 s 的读盘税（M4 Pro 实测） | 上游实测 |
| K602 | 同一件兼做 control clip（`control_latent`）与 inpaint（`inpaint_condition`），可叠用；掩码外 22.7 dB / 内 12.1 dB | 待升级复现 |
| K603 | 拒绝策略二分：8 类**载入即拒** vs keyframes/references/guide/refine **丢条件软降级 + 每次 warn** | 待升级复现 |
| K604 | 三视觉阶段落地：`pose-estimate`（Sapiens/RTMW，OpenCV 逐字节）/`depth-estimate`（Depth Pro 2 米制免标定）/`edge-detect`（Canny 逐字节、零模型、18 B/像素）；**Sapiens CC BY-NC + Depth Pro apple-amlr 非商用** | 待升级复现 |
| K605 | **判「能力落地」= `docs/pipelines/` 有图 + `prepare-*` 成对**；回测发现 `4dcea1d6` 的 7 张 DWD 图被漏记两轮 | 方法修正 |
| K606 | ComfyUI `#18368` 的 P-H3 connector `hidden_states[:, -1] = x` **本机上游早已正确**（normed tap） | 印证 |
| K607 | 本机仍 `0.1 (9db5dd7*0)`，`strings` 零命中 ⇒ **P162 升级目标改为 ≥ `e4c67b68`** | 阻断 |
| K608 | ModelScope 31/26/75,804,462,395 B 三数全等（**`/tmp` 快照被清 ⇒ diff 方法退化**）；HF 连续 18 天未动 / 5,509,574 dl / 7,143 like | 快照 |
| K609 | sd.cpp 12-10 后 4 条全 CI/无关；ComfyUI 12-11 十条里唯一碰 H3 的是 `#18368` | 静止 |
| K610 | open issue 10 / open PR 0；最新 `updated_at` 仍是 #59（11-16），`#55 boiling` 滞留 52 天 | 快照（1 天时效） |

**本轮印证/冲突**：`feedback_local-source-over-metadata` 反方向命中（本机先于社区修复）；`feedback_upstream-novelty-diff` 升级为 K605 的「两层判据」；K605 对 K585 只补证不推翻；K599–K604 均为上游新增能力，本机不可运行，**一律标「待升级后复现」**。

**本轮踩坑**：① 「文档章节 ≠ 能力落地」（最贵，漏记两轮）；② 一个 checkpoint 可承载多个语义；③ 洞色协议无文件证据；④ 快照存 `/tmp` 会被清，基线丢失 ⇒ 下轮起落 `report/`。

**下一步**：P162 升级至 ≥ `e4c67b68`（范围扩到 ControlNet + 三视觉阶段）→ P44 `_lite_r32` 绑定 → P164 Canny 复现。

## 每日知识增量（2026-12-11 06:30 · 第 74 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 74 轮；主报告对应第 **18.74.1–18.74.6** 节。检索 06:30–06:40（约 10 min）。**0 权重下载 / 0 生成 / 0 帧解码 / 权重目录 0 写入**（仅 REST 元数据 + 1 份 ModelScope 文件表快照）。

### 本轮定位：「静止槽」

四个来源（vpipe / sd.cpp / ComfyUI / LightX2V）在 12-10 18:46 之后**无一触及 H3**，ModelScope 与上槽快照逐项 diff 为空。本轮 5 条 K 全部是**快照类 + 方法类**增量，不推翻 K587–K593 任何一条。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K594** | ★★ vpipe 12-10T10:49:45Z 后无提交；HEAD `4dcea1d6` 连续第 3 轮；star 293 / open issue 14；release v0.1.130 → tag **`395c86f5`**（仍是 12-10 提交不在 release 内）；H3 issue 24 h 仅 `#60` 关闭 | repos / commits / releases / refs/tags / issues | 2026-12-11 | 印证 K592；新增「`object.type=="commit"` ⇒ 轻量标签，`sha` 即目标」 |
| **K595** | ★★★ sd.cpp `9e2415c1` **就是 #2577**；其下 `207065c8`(#2570)、`50caf6d4`(#2563) 均为 **CI 单文件、H3 命中 0** ⇒ H3 自 12-10 18:46 起零动作 | commits + 逐条 `files[]` | 2026-12-10/11 | 修正上轮「最新提交」的归因（结论不变） |
| **K596** | ★★ LightX2V #1806（102 文件，全 `lightx2v_rl/`）与 #1805/#1801/#1800/#1799 均非 H3；H3 最近仍是 **#1797** | commits + `files[]` | 2026-12-10 | 逐条核 `files[]` 而非按标题打包（第 3 次正向命中） |
| **K597** | ★★ ComfyUI #18354 只在 `k_diffusion/sampling.py` 七个采样器末尾加 `del denoised, d`（**纯显存、不改数值**）；#18355/#18360 无关 | commits patch | 2026-12-10 | 「同名优化 ≠ 本机同一实现」，但不影响任何数值结论 |
| **K598** | ★ ModelScope 31 项 / 26 权重 / 75,804,462,395 B，与 04:30 快照 **(Name,Size) 全量 diff = 空**；HF 280 文件 / 5,545,429 dl / 7,112 like | ModelScope `repo/files` + hf-mirror `api/models` | 2026-12-11 | 第 4 次用 diff 判「零变化」 |

### 印证与冲突

- **★★★ 印证（feedback_upstream-silence-check）**：三仓均「拉全窗口 + 逐条 `files[]`」后才断言无关。
- **★★★ 印证（K592 → K594）**：三槽 HEAD 恒 `4dcea1d6` ⇒ 静止结论可信。
- **★★ 印证（feedback_snapshot-diff-over-count）**：diff 为空才写「零变化」。
- **★★ 修正（K595）**：`9e2415c1` = #2577 本身，不是「#2577 之后的 CI」。
- **★ 冲突（无）**。

### 踩坑

1. **HEAD sha ≠ 最近一条 PR 的 sha**：上轮只看第一条 sha 给「窗口」错定边界。
2. **轻量标签不必解 annotated tag**：先看 `git/ref/tags/<tag>.object.type`。
3. **`api.github.com` 的 ComfyUI 首请求 301**：curl 一律 `-L`。

### 下一步

- **★★★ P162 升级（阻断）→ P44 绑定只跑 → P161 → P159 → P160 → P163**。
- **★ 新建议**：若下一槽上游仍静止，检索压到 5 min，预算整体挪给 P44 绑定实测。

## 每日知识增量（2026-12-11 04:30 · 第 73 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 73 轮；主报告对应第 **18.73.1–18.73.6** 节。检索 04:48–05:12（约 24 min）。**0 权重全量下载 / 0 生成 / 权重目录 0 写入**（读取 1 个件头 56,560 B + 72 B `comfy_quant` 记录 + 两版 `docs/MINIMAX-H3.md` 全文 + 6 个 patch）。

### 本轮三条主线

1. **上游把 DWD UltraFrame 从「一个件」做成「两级接线」**（K587）：`two_stage_mode` / `init_latent` / `init_audio_latent` / `refine_audio` / `schedule_step0` 全部落进源码 + 4 张图 + 1,805 行测试。**K552 的「本机缺」仍是事实，「上游没人做」作废**。
2. **零 alpha 件头**（K588）：524 张量里**没有一个是 alpha**，只有 276 个裸 `lora_A/B`。⇒ 本机「缺键 ⇒ 1.0」分支是本轮唯一用到的 alpha 路径。
3. **两个隐含常量变成可配项**（K589 / K590）：参考图短边的「上限」语义、fast-VAE bias 的 epilogue 融合 —— 都来自「对齐 ComfyUI / 修 DWD head 的数值距离」。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K587** | ★★★ 上游已有 DWD UltraFrame 两级接线（`two_stage_mode` + `init_latent`/`init_audio_latent` + `refine_audio`/`schedule_step0`），步数与网格由 mode 定、`steps` 不读；附 4 图 + 1,805 行测试 | `4dcea1d6` diff（`denoise.h` +26、`transformer.h` +71、`MINIMAX-H3.md` +271/−6） | 2026-12-10 | K552「两个缺口」的 ② 项**上游已补**；本机仍 0 |
| **K588** | ★★★ 件头 524 张量**零 alpha**（276 LoRA 因子 / 102 AdaLN 覆盖 / 12 组 I8+scale+记录 / 105 pixel-refiner / 7 final+dwd_norm），全 F16 | HF 镜像 Range header 56,560 B + 72 B 记录 | 2026-12-10 | K576「必 1.0」改为「缺键默认值」 |
| **K589** | ★★ `reference_image_upscale`：短边可为**上限**（ComfyUI `min(1,2048/short_edge)`），false 时小图保持原尺寸 | `minimax-h3-references.h` +9/−2 | 2026-12-10 | 参考图分辨率口径首次可配；本机 = 0 |
| **K590** | ★★ fast-VAE bias 合进 MMA epilogue（一次舍入），源码量化 DWD head bf16 距离 **1.39×**；`VPIPE_H3_FVAE_BIAS_PASS=1` 是 A/B | `metal-minimax-h3-fast-vae.cc` +13/−3 | 2026-12-10 | 本机仍走「先舍入再加」独立 pass |
| **K591** | ★★ sd.cpp Sol-Attn 是 CUDA 侧自有核（`sol_attention.cu` +132/−89），conditioning prefix 用 token-level INT8，**同 seed 可与 FlashAttention 不同**，显存不足回退 tiled FA | sd.cpp `5c530561` + `docs/models/minimax_h3.md` +14 | 2026-12-09 | K578 展开：同名 ≠ 同核 |
| **K592** | ★ 快照：vpipe `4dcea1d6` 无新提交 / star 293 / issue 14 / PR 0 / v0.1.130→`395c86f5`；ModelScope 31 项 diff=0；HF 5,545,429 dl / 7,107 like；sd.cpp `9e2415c1`；ComfyUI 六条 H3 无关 | 各 API | 2026-12-11 | 两轮快照可 diff |
| **K593** | ★ 文档 repo-id 是**简写**：`Comfy-Org/MiniMax-H3-Ref2VA-pruned-int8-convrot` 实为 `Comfy-Org/MiniMax-H3` 内 `diffusion_models/` 文件名；`Alissonerdx/…lms-upscaler` 镜像 **401** | HF 镜像 `api/models` / `raw` / `tree` | 2026-12-11 | 「件在但仓名不对」补 K582 的另一半 |

### 印证与冲突

- **★★★ 印证（K575 → K587）**：00:30 槽从 README 判「上游已做完」，本轮读到源码级动机（`schedule_step0` 防「精修唯一步被当成第 0 步」）。
- **★★ 印证（K571 × K589）**：两次都是「隐含常量 → 可配项」且都对齐 ComfyUI 节点。
- **★★ 印证（alpha 判据 × K588）**：出现第三种 alpha 态「**键不存在**」，本机「缺键 ⇒ 1.0」被实际用到。
- **★★★ 冲突（K552 方向）**：`d72c22f` 全 0 仍成立，但「这条路线上游没人做」作废 ⇒ 口径改为「**本机缺，上游有**」。
- **★ 无实质冲突**：K588 不推翻 alpha 判据；K576 被改写机制不推翻结论；K591 是 K578 展开。

### 下一步

- **★★★ P162（新，阻断型，最高优先）**：把本机 vpipe 升到 ≥ `4dcea1d6`。不升级则 DWD UltraFrame / Vidu S3 / Ideogram 4.6 / `reference_image_upscale` / fast-VAE epilogue **五条全部不可用**。升完先看 `--version` 是否还报 `9db5dd7`。
- **★★★ P44 仍未跑**：`_lite_r32` 只跑绑定（20 min）。K588 给了新理由：**无 alpha 件**走「缺键 ⇒ 1.0」，顺带验这条分支的日志。
- **★★ P163（新，低优先）**：比对本机 `latent-upscale` 默认归一化与 ComfyUI LMS upscaler 的 `normalization: release` 是否同源；该 upscaler 仓当前 401，暂只能记「发布者自述」。
- **优先级**：**P162 升级（阻断）→ P44 绑定只跑 → P161 → P159 → P160 → P163 → 其余**。

## 每日知识增量（2026-12-08 06:30 · 第 71 轮）

| # | 知识 | 来源 | 日期 | 影响 |
|---|---|---|---|---|
| K563 | ★★★ P157 结案：本机 `kPrefixes` 前缀剥离即命中，comfyui 件**无需重映射**；`qkv_proj/out_proj/fc1/fc2` 本就是模型自身名 | 本机 `runtime-lora.cc:95` + `lora-names.cc:23` + 件头实读 | 2026-12-08 | P157 关闭为「无前置」 |
| K564 | ★★★ **P44 选件修正**：本机源码明写 diffusers 原件优于 comfyui 镜像件（published fusion 跨 publisher 静默错；1.38 vs 1.96 GB；banded 零不构建） | `metal-minimax-h3-transformer.cc:4735-4756` | 2026-12-08 | 改选 `_lite_r32`（665 MB） |
| K565 | ★★ comfyui 件 `qkv_proj` alpha **96.0 = rank 96**（同步 ×3），metadata 计数与实读相等 ⇒ mul 仍 1.0 | 件头 8 个 alpha + A shape | 2026-12-08 | 判 fused qkv 必须 alpha+rank 同读 |
| K566 | ★★ FP32 保真六件白名单获社区独立印证（LightX2V #1783 Default-ForceFp32）；本机无该宏名，靠 dtype+host f32 | #1783 diff + 本机 `:179-241` | 2026-12-08 | 量化后必须留 f32 的判据表 |
| K567 | ★ #1783：`cpu_offload_block_contiguous`（多卡须关）+ 8 卡 `seq_p_size`；本机四 stage 是「分设备」不是「分块注册」 | #1783 diff + README CN/EN | 2026-12-08 | 同一诉求不同切法，不立案 |
| K568 | ★ HF `Mobius…Q4_K_M` 三件捆绑：DiT **10.63 GiB** / Sakura TE **14.05 GiB**（CPU 侧）/ 双 VAE；README 给完整 sd-cli 命令 | HF mirror api + content-length | 2026-12-08 | 本机 24 GB 的直接对照读数 |
| K569 | ★ 坑：ComfyUI 仓已迁移，`search/issues?q=repo:` **422**、`/repos/.../issues` **301**，须 `repositories/589831718` | 两次 API 原文 | 2026-12-08 | 422 ≠ 没有 issue |

**印证/冲突**：K561「最安全是 comfyui 件」被本机源码注释**推翻**（K564）；K212「alpha==rank ⇒ mul=1.0」在 comfyui 件 259/259 成立并补上 ×3 机制（K565）；P157 关闭。

**未跑实验**（0 权重下载）。

## 每日知识增量（2026-12-04 02:30 · 第 60 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 60 轮；主报告对应第 **18.60.1–18.60.6** 节。检索窗口 02:30–02:55（约 25 min）。**0 下载 / 0 生成 / 权重目录 0 写入**（可用 65 GiB，>15 GiB 红线）。`WebSearch` 连续第 **23** 轮未调用。

### 本轮三条主线

1. **「版本号 +1」在 H3 LoRA 线上有三种含义，本轮三种都抓到实件**：微调（4-step 1.0→1.1，相关 **0.921**）、重训（1.1→1.2 **0.006**；8-step 1.0→1.2 逐位同率 0.104%）、**重导**（4-step 1.2→1.3，header 语义逐字相同、相关 **−0.0003**）。⇒ 只有内容比对能判。
2. **K455 的规则两侧都满了**：8-step v1.2 走逐模块 `.alpha`（mul 1.0）；4-step 全系 **0 个 `.alpha`**，走 `metadata.alpha=8` / rank 128 ⇒ **mul 1/16**。⇒ 4-step v1.2/v1.3 的 LoRA 强度只有 v1.0 的 1/16，这是换版本做质量 A/B 时最容易漏的混杂因素。
3. **量化件要按「命名族」分栏，不能按位宽分栏**：同为 8-bit，PRISM 的 `int8_tensorwise + convrot 256`（四键）本机三道判据全过；sfumato 的 `nvfp4`（七键，含 `smooth_scale` + SVD 残差）本机丢两个分量。

### 逐条新增知识

| 编号 | 等级 | 结论要点 | 对既有结论的影响 |
|---|---|---|---|
| **K461** | ★★★ | 4-step 四版同名张量逐版 Pearson：**1.0↔1.1 = 0.92070 / 1.1↔1.2 = 0.00564 / 1.2↔1.3 = −0.00033**；v1.2 与 v1.3 的 **header 语义完全相等**（`json.dumps(sort_keys)` 逐字同，仅 `__metadata__` 键序不同），体积同 1,383,677,808、`X-Linked-Etag` 不同 | **推翻 K151 的「4 步全版本可原槽 A/B」**；与 K456 合成通则：换槽 A/B 前必须做同名张量相关 |
| **K462** | ★★★ | 4-step 四版均 **624 张量 / 0 个 `.alpha`**，`metadata.alpha`：v1.0/v1.1 = **128**、v1.2/v1.3 = **8** ⇒ mul **1.0 / 1.0 / 1/16 / 1/16**；8-step v1.0/v1.1 同形态（alpha 8 ⇒ 1/16），v1.2 才是 363 个逐模块 alpha | **K455 的 if/else 两侧有实件**；补 K284 只测 comfy 版的缺口（diffusers 侧同向） |
| **K463** | ★★★ | `xubaijin/…PRISM_int8` 20.29 GB / 948 张量 / 50 块 + refiner **2** 块 / 裸 `blocks.`；208 个线性每层 4 键，`comfy_quant = {"format":"int8_tensorwise","convrot":true,"convrot_groupsize":256}`，`scale F32[N,1]`；本机 `format_named_` + `convrot_group_ok(256)` + 逐行 scale 三道全过 | 与 K457 的 sfumato `nvfp4` 七键**互斥命名族**；「量化家族」账本改按命名族分栏 |
| **K464** | ★★ | Tenstorrent QuietBox 2（4×Blackhole / 128 GB）移植：1344×768×124f/4-step warm **48.89 s**、denoise 36.70 s、243f 138.39 s、chained I2V 15.4 s 172.62 s、boot 101.3 s；ref2va **≤9/≤3/≤3/共 12** 与本机 docs 逐字同；否决 `activation_dtype=bfloat8_b`（+0.56 s）与 `trace_denoise`（OOM 0.5 GB） | **印证** 9/3/3/12 是模型硬约束；**口径警示**：4 芯片 128 GB 数字不可与本机并列 |
| **K465** | ★ | 上游 22.7 h 零 H3 提交（`fa556eb8` 仍在头）、issue 第 **27** 日（14 条 `updated_at` 逐字未变）、open PR 0、release v0.1.110 ⇒ **33 天**（纠正上轮 34，口径为时刻差） | K436 两时钟照旧；新增「天数要写清时刻差 / 日期差」 |
| **K466** | ★ | xubaijin 仓附 `latent_upscaler_3d_conv_v1_bf16` = 690,592,992 B / 322 张量（BF16），与 K245 的 v2 fp16 = 690,592,736 B / 322 张量同架构不同 dtype；本机 `latent-upscale` 不设 dtype/版次栅栏 | 印证 K198/K245 对 v1 bf16 同样成立；v1/v2 与 bf16/fp16 只能靠头区分 |

### 印证 / 冲突

- **★★★ 冲突（K461 vs K151）**：「4 步全版本字节同构 ⇒ v1.3 可原槽 A/B」**后半句错**。K151 只比了名字/形状/偏移三层中的前两层，缺第三层（数值）。
- **★★★ 印证（K462 → K455）**：`runtime-lora.cc:445-452` 的 if/else 两侧现在各有真实件，「逐模块赢、metadata 兜底」不再是源码推断。
- **★★ 收窄（K463 vs K457）**：同为 8-bit，「ComfyUI `int8_tensorwise`」本机全认，「ModelOpt/SVDQuant `nvfp4`」丢平滑与 SVD 残差 ⇒ 分栏依据是命名族不是位宽。
- **★ 印证（K464）**：ref2va 的 9/3/3/12 在第三方移植与本机 docs + stage 断言两处逐字一致。

### 本轮踩的坑

- **★★★ 坑①（新）** `json.loads` 相等的两个 header **字节不相等**，`sha256(header)` 会把 v1.2/v1.3 判成两件（四个哈希全不同）。⇒ header 先比语义（`sort_keys` dump），字节哈希只用于「物理同一件」。
- **★★ 坑②（新）** `convrot_groupsize: 512` **不合法**：本机要 **4 的幂**（`ctz(g)%2==0`），不是「2 的幂」。我按「2 的幂」判 256 恰好对，属运气。⇒ 判据整条抄源码。
- **★★ 坑③（新）** 文件**尾部** tensor 的真实偏移 = `8 + header_len + data_offsets`；直接按 `data_offsets` 取会 CloudFront **416**。与第 59 轮「头按 hlen 取」是同族两个方向的错。
- **★ 坑④（复现）** 同名张量在四版里 offset 全不同，每次按各自 header 算。
- **★ 坑⑤（新，口径）** 天数差要写「时刻差」，11-01→12-04 日期差 33、日期差 +1 是 34，混用会被读成又过一天。

### 本轮实验

**无实验，仅知识同步。** 零下载判决：9 个头 + 4 段 1.31 MB 权重切片 + 3 段 60 KB 尾部切片（`/tmp`，即弃）。未跑 P120（连续六轮搁置，本轮**明写降级**为「完整窗首选」，不再挂「下轮必做」）、P131+P124+P111+P136（需编译 30+ min）。

### 下一步

**P131+P124+P111+P136（一次编译堵四类具名拒）→ P105（根因）→ P135 → P137（ConvRot 报错枚举 4 的幂）→ P120（完整窗）→ P134 → P126 → P132 → P128 → P133 → P138（`--semantic-eq`）→ P125 → P97/P122。**
新增 **P137**（ConvRot 组报错文案枚举 4/16/64/256/1024，避免 512 被文案误导）、**P138**（`safetensors-peek.py --semantic-eq`）。

## 每日知识增量（2026-12-05 01:05 · 第 62 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 62 轮；主报告对应第 **18.62.1–18.62.6** 节。本轮为**调度故障定案 + 交互会话补跑**：检索窗口 00:30–01:05（约 35 min），`WebSearch` 恢复调用（2 组）+ GitHub API + curl 直连。**0 下载 / 0 生成 / 无实验**。

1. **K473（★★★）连续 5 次「守卫跳过」根因 = 双调度抢锁**：launchd `com.vpipe.nightly`（:30:05 建锁）恒早 24 秒，WorkBuddy automation（:30:29 派发）恒拿 exit=11、空转 50 秒（`artifacts=0`）。R37/R51/R55/R59/R63 全此因 ⇒ **推翻旧结论「更早的 automation 实例抢锁」**；旧记忆「P39 待启用」作废（早已 ACTIVE，31 成功/9 失败/2 在跑，全部夜间同步实为 launchd 产出）。
2. **K474（★★★）launchd 无人值守三大失效模式**：①静默僵死（挂 ESTABLISHED 连接但无 trace、run log 不增长，看门狗只认 `trace_end` 永远等不到，占锁到 90min TTL）；②403 额度耗尽（CLI 报 quota 归零却 exit=0 被误判流中断）；③步骤遗漏（末段漏 sync/release）。**判活三信号**：trace 生成 + run log 增长 + round 推进，「有进程/有连接」≠「在干活」。
3. **K475（★★）tela 一日三版**：v0.4.2→v0.4.3→v0.4.4 全 12-04，star 102→160；README 挂 `+81% vs ComfyUI / 6GB 流式 / 4–16MP / FL2VA / decoder-free pi-H3 1.5` ⇒ 日更仓 star/版本是小时级快照，引用必带抓取时间。
4. **K476（★★）tela 实测与 tiers**：RTX 4090 10s Ref2VA INT8 229.3s→叠 Spark+TeaCache+TileShare 171.5s（1.45×）、冷启动 2.44–3.23×、W4A8 11.8GB 峰值显存降 22–43%；云 tiers Highspeed $0.04/s、Lite $0.025/s、768p API $0.0836/s ⇒ **全 NVIDIA CUDA 栈不可对号 M5 Pro/Metal**；云端按秒 tiers ≠ 本机离线量化成本模型。

**结论**：4 automation→PAUSED（可逆），launchd 为唯一调度器；runner 加静默僵死检测（8min 无进展 kill 重试）；kill 僵死进程 + 清锁、round 保持 61；今晚由交互会话补跑落地。**修复目标由用户定义**：不能只停 automation 留僵死 launchd（症状消失但任务归零）。上游第 2 天静默，无实验。

---

## 每日知识增量（2026-12-08 02:30 · 第 69 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 69 轮；主报告对应第 **18.69.1–18.69.6** 节。检索窗口 02:30–02:47（约 17 min）。**0 权重下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**（两件仅 Range 读 0–1.2 MB 头部，合计 ≈1.5 MB）。

| # | 知识 | 来源 | 日期 | 影响 |
|---|---|---|---|---|
| **K556** | ★★★ Fusion 件里**没有** `video_shift`/`audio_shift`/步数/sigma（1089 键 0 命中），只在 README | ModelScope Fusion 8step lite 头 + README | 2026-12-08 | **P44 前置② 定案：手改 12.0/3.0**；K546 作废、K169 恢复 |
| **K557** | ★★★ Fusion 是纯 LoRA 件（363 模块 × A/B/alpha，非 LoRA 张量 0）；`adaln_proj.linear` 以 rank-32 因子出现 | 同上件头全量 | 2026-12-08 | AdaLN 三改法补齐：LoRA 低秩 / 整张量覆盖（K534）/ `diff_b`（K213） |
| **K558** | ★★ alpha 按档判：lite 全 32.0@rank32 ⇒ mul≡1.0；full 全 BF16、metadata `alpha=320`、rank 320/32 双档，逐模块 alpha 未能实读 | 两件头 + 本机 `runtime-lora.cc:445-451` | 2026-12-08 | K212 收窄到 lite 档；**P156** 判 full 档 10× 风险 |
| **K559** | ★ 4/8 步 lite 键集/shape/dtype 零差异、offset 对齐，仅 metadata 三字段不同 | 两件头对比 | 2026-12-08 | 接 K250「sha 全异」⇒ 同构 ≠ 同件 |

## 每日知识增量（2026-12-07 06:30 · 第 67 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 67 轮；主报告对应第 **18.67.1–18.67.6** 节。检索窗口 06:48–07:05（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。磁盘 82 GiB 可用。工具：GitHub REST `curl -sL` ×12、ModelScope `repo/files` ×1（四快照 diff）、HF 镜像 `api/models` ×6、中文社区 GET 探活 ×3（juejin 200 / bilibili 200 / zhihu 403）、本机 `repo/vpipe` 逐行读码 ×8。

| # | 知识 | 来源 | 日期 | 影响 |
|---|---|---|---|---|
| **K539** ★★★ | **ComfyUI #15426：H3 每 17 帧周期暗帧**。第 0/17/34/51 帧亮度低 ~30 单位且逐簇变暗（157→160→161→154）；帧差 **簇边界 26–34 / token 边界 6–8 / 正常 2.2–3.5**；官方 `t2va_2k.mp4` 无尖峰。**`17` = `vae_clip_length`**（`.h:92`），不是 DiT 的 15/16、也不是 `patch_t` 的 4 | ComfyUI issue #15426 正文（08-08 开 / **12-06 更新**，4 评论） | 2026-08-08 | 本机 `encode_video` 逐 17 帧独立切块（`.cc:3478-3505`），块首因果卷积**零填充**（`.cc:2428`）；decode 侧有 `frame_overlap = 5` 帧 cross-fade 补偿 ⇒ **P150** |
| **K540** ★★★ | **#15426 两条候选根因分离**：① 每 17 帧独立编码无上下文；② **全量 INT8/BF16 坏、pruned 干净**，根因 `t_emb = time_embedder(t_vals).to(dtype)`，去掉 `.to(dtype)` 保 FP32 后两件全干净（引官方 issue #85「diffusers 保留 FP32」） | 同 issue 评论 ×2 + 官方 #85 | 2026-08-09 / 10-20 | **本机对 ② 免疫**（`_timesteps` F32 + `time_mlp_row_(double)`），**对 ① 不免疫** ⇒ 根因须逐条核，不能整体套用 |
| **K541** ★★ | **sd.cpp #2530（open，6 文件 +151/−37）**：layer-split staging 副本从不释放（每 Q8_0 块 **+394 MB**）、pin 顺序陷阱、CUDA `get_max_size()` 返回 `SIZE_MAX` 使序列分块成 no-op ⇒ **HD 264 帧单 qkv 6.8 GB + concat 6.9 GB**；`minimax_h3_mlp_chunk_budget_gib=1` 后 2m9s PASS、SSIM 1.000000、代价 +10…20% | sd.cpp PR #2530 正文 + /files | 2026-12-05T10:43 | 本机 `chunk_budget|mlp_chunk|token_chunk` = **0**；本机靠 stage 流式块驻留（不同轴）⇒ **P151**（264 帧 HD 未测） |
| **K542** ★★ | **TE-PK 从 Ridge 升级为 `pk_lora_vision`**：268 MB 单件、`forced_qwen_seg` 10 层 + Rank-32 Joint TE-LoRA（层 30–39）+ Rank-16 Vision LoRA、零 DiT 改动、覆盖 11/11 视觉塔、自报 cos 96.2–98.0% / vis 85.9–89.5% | HF `Alissonerdx/TE-PK-Minimax-H3` README（76 文件 / 29,764 dl，末次 12-06T22:36） | 2026-12-06 | **按「待复现」处理**（K238：同仓 README R² 0.99 vs `metrics.json` 0.033–0.112）；离本机契约更远（还要吃 `vis_lora.*` + `minimax_token_tags`） |
| **K543** ★ | **上游第 5 日静默**：HEAD `bbfa4119` 44.1 h、`pushed_at` 35.2 h、release 35.5 天、issue 14 条不变（20.7 日）、PR 0、star 287、仓 43,318 KB；ModelScope **第 15 日零变化**（四快照 diff 为空，31 项 / 权重 26 / 75,804,434,714 B）；HF 官方 280 文件 / 14 日不动 | GitHub + ModelScope + HF 镜像 | 2026-12-07 实读 | ★ 通道：`api.github.com` 匿名 60/h **在第 12 次撞墙** ⇒ `tela` 未能实读，记「无数据」而非「无动作」 |

**本轮实验**：**无实验，仅知识同步**。① 增量全为零下载可判；② K539/K540 本是最该做实验的一条（对现成 124 帧产物算 `mean_luma(f)` 与 `(k mod 17)` 分组即可判），但 **本机 `ffmpeg` / `ffprobe` / `cv2` / `imageio_ffmpeg` 全部不可用** ⇒ 工具链缺失，**如实记「未能验证」，不写「已确认无此问题」**；③ K541 需 CUDA 多卡 + 264 帧 HD，本机无。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

**本轮踩的坑**

- **★★★ 坑①「同一个数字在两处含义不同，靠数值相等去合并必错」**：`17` 在 `17n+5` 是**帧数对齐**、在 `clip_length` 是**分块长度**。⇒ 周期换算得到数字后，必须先问「这个数字在此上下文的物理量是什么」。同族：K456「同构三层」、K461「header 相同 ≠ 同一件」。
- **★★ 坑②「工具链缺失 ≠ 结论缺失」**：ffmpeg/cv2 全无 ⇒ 只能写「未能验证」。写成「本机无此问题」就是伪造证据。⇒ 「没测」与「测了没事」必须用不同措辞。
- **★★ 坑③「匿名 GitHub API 60/h 在第 12 次撞墙」**：`rate limit exceeded for 120.243.230.57` ⇒ `tela` commits/releases 未取到（该仓 12-06 确有 push、785★）。记「未能实读」，不写「无动作」。
- **★★★ 坑④「自述完成 ≠ 轮次推进」（第 N 次）**：开工时 state 仍 `{"round": 66, "last_run": "2026-12-07 06:47"}`，而 06:30 槽已写 K533–K538 与 daily 骨架。⇒ 本轮补齐主报告 18.67 + 看板行 + sync + release。

**下一步（第 67 轮之后）**

- **★★★ P150（新增，零下载前置）**：验证 `17` 帧块边界在本机 ref2va 参考编码上是否出现亮度台阶。**前置：装解码器**（`pip install imageio-ffmpeg` 或 Homebrew `ffmpeg`）——之前从没缺过，本轮才发现。验收顺序：**先测 decode 产物（已有 cross-fade 保护），再测 encode 参考路径**。
- **★★ P151（新增，有条件）**：`mlp_chunk_budget` 对照，本机 264 帧 HD 从未测；**不排期**。
- **★★★ P149 修订（护栏先行）**：不变（`tile ≥ 256 px` 写成独立拒绝条件，先于降级重试）。
- **P147 / P148 / P141 / P145 阶段 1 / P143 / P146 / P144**：不变。
- **优先级**：**P141（10 行）→ P147（30 行）→ P150 前置（装解码器）→ P145 阶段 1 → P149 阶段 0（护栏）→ P143 → P146 → P150 → P148 → P144 → P145 阶段 2 → P151**。

## 每日知识增量（2026-12-07 02:30 · 第 66 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 66 轮；主报告对应第 **18.66.1–18.66.6** 节。检索窗口 02:30–02:47（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。磁盘 82 GiB 可用（81% 已用）。工具：GitHub REST `curl -sL` ×13、ModelScope `repo/files` ×1（三快照 diff）、中文社区 HEAD 探活 ×3（juejin 200 / bilibili 200 / zhihu 405）、本机 `repo/vpipe` grep ×9。

| # | 知识 | 来源 | 日期 | 影响 |
|---|---|---|---|---|
| **K525** ★★★ | **sd.cpp #2541 H3 自适应 token tiling = 失败恢复不是提速**：`AllocStatus` 四态（CPU→`AllocFailed`、其余→`DeviceAllocFailed`，**只对后者重试**）；阶梯 `0→largest→/2→smallest→0`；`tile_alignment 256`、`max_tiles=(3×131072/2)/(80×50)=49`；**K/V 全序列、只切 query** + `tiled_kv_scale=1/128` 防 FP16 溢出 + `TokenTileHint` 缓存 | sd.cpp PR #2541 全文 diff 2,186 行 | 12-06T16:46 | 本机 `set_rows`/`tiled_flash`/`AllocStatus` **全 0**，本机是流式块驻留 + **同形状** `WiredPool::retry` ⇒ **P149** |
| **K526** ★★ | **sd.cpp #2537 H3 prelude 段（1 文件 +5/−1）**：packing / t_emb / RoPE 切成 `minimax_h3.prelude`，**输出逐位不变、只降峰值**（CodeRabbit 明写 no user-visible changes） | sd.cpp PR #2537 diff | 12-06T04:39 | **峰值与输出是两个独立验收轴**；本机 `grep graph_cut` = 0 |
| **K527** ★★★ | **sd.cpp #2542：Metal VAE 比 CUDA 慢 6.5×、DiT 快 11×**（encode 444.55/442.58/33.50 s、decode 705.60 s、DiT 20 步 267.20 s）；根因 `conv2d/conv3d direct auto: MTL0 -> off (no implicit GEMM path)` | sd.cpp issue #2542 | 12-06T11:45 | **本机 H3 VAE 自写内核**（`conv3d_hw_causal_s{1,2}_*` + `kC3Tail` + `kC3C16` + 首编码 autotune `C3Tune`），**不走 ggml conv** ⇒ **这一维本机领先，不是缺口** |
| **K528** ★★ | **ComfyUI CORE-761 两条已合**：`#17989`（+15/−3 按窗切参考）、`#17993`（`sequential_steps` 默认 0 + `carry_frames` 默认 5/`step=17`/必须 17n+5，逐窗串行 + 联合收尾）；**carry 换算 `17n+5 帧 ↔ 5n+2 latent`**；primary stream 只留末 carry 行、**音频整个重叠保留**；每窗 `seed+wi`；与 FreeNoise 互斥 | ComfyUI `6905872` / `4fecde5` diff | 12-06T02:33 / 02:38 | `17n+5` 铁律**第 4 次命中**，**首次有 latent 侧对照** |
| **K529** ★★ | **sd.cpp `--max-ram` 合入（#2538）+ #2533「更细权重分设备」**：诉求是 audio VAE / video VAE / connector / mmproj 各自独立却只能按 3 类分 | PR #2538 / issue #2533 | 12-06T05:09 / 12-05 | 本机 TE/DiT/VAE/upscaler 早是四独立 stage、audio/video VAE 两个类 ⇒ **这一维本机不缺** |
| **K530** ★ | **上游第 3 日静默**：HEAD `bbfa4119` 与上轮同值、`pushed_at` 31.0 h、H3 最后变动 39.9 h、release 35.3 天、issue 14 条 `updated_at` 全不变（20.4 日）、PR 0、star 287、仓 43,318 KB 逐字同 | GitHub repo/commits/releases/issues/pulls | 12-07 实读 | `commits[0].sha` 同值 ⇒ 无需再跑 `files[]` |
| **K531** ★ | **ModelScope 第 13 日零变化**：三快照 `(Name,Size)` 全量 diff 为空；31 项 / **26** safetensors / 75,804,434,714 B | ModelScope `repo/files` | 12-07 实读 | 口径沿用 K522 |
| **K532** ★ | **ComfyUI H3 无新 issue**：12-05T15:00 后 15 条提交 H3 相关 3 条（#17989/#17993/#17971）；`#17988 spark-attn` 仍 open；`search?created:>` 返回 `total_count`=None ⇒ 未能实读 | ComfyUI commits + issue #17988 | 12-07 实读 | 时效快照 |

**本轮实验**：**无实验，仅知识同步**。① 增量全为零下载可判（PR 全文 diff 2,186 行 / 单文件 5 行 / issue 正文与日志 / commit diff / 三快照 diff / 本机 grep ×9）；② K525 要验证需 ggml 后端、K527 要复现需 Wan2.1-VACE 权重，**本机均无**；③ 磁盘 82 GiB 可用，时间预算按纪律留给最小闭环。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

**本轮踩的坑**

- **★★★ 坑①「社区某后端慢 ≠ 本机有同一个缺口」**：`#2542` 标题「Metal 上 VAE 慢 6.5×」，只看标题会登记成「本机 VAE 慢」。实际根因是 **ggml 的 conv 在 MTL0 上 `off (no implicit GEMM path)`**，而本机 H3 VAE 自写 Metal 内核 + 硬件 conv3d、**不走 ggml 的 conv**。⇒ 判据：**先 grep 本机是否有同名算子**（本机 `conv3d` 45 处、有专用 `conv3d_hw_causal_*`），再决定是缺口还是领先。
- **★★ 坑②「issue 标题是诉求，不是现状」**：`#2533`「more various weight spreading」听起来像「已能分、只是不够细」；实读正文才是「**现在只能按 3 个权重类别分**」。⇒ 与 K410「作者宣传语 ≠ 件内字段」同族。
- **★ 坑③「`search/issues?created:>` 返回 `total_count` = None」**：空 body ⇒ 记「未能实读」，**不写「0 条新 issue」**。
- **★ 坑④「zhihu 403 → 405」**：`curl -I` 返回 405 = **HEAD 方法被拒**，不是内容被墙。⇒ 探活**用 GET 不用 HEAD**。

**下一步（第 66 轮）**

- **P149（新，★★ 中，评估型，零下载 ≈20 min）「H3 的 tile 级降级重试」**：本机是**流式块驻留 + 同形状** `WiredPool::retry`，无「换小形状」这一维。K525 可抄四件：`AllocStatus` 四态、阶梯 `0→largest→/2→smallest→0`、256 行对齐 + 图节点预算、K/V 全序列 + 只切 query + `1/128` 预缩放。★ 验收：先写「本机哪一步会因整图放不下而失败」的清单（`h3_ane_bytes_` / `streaming_floor_bytes` vs 实机 24 GB），**只在确实存在「整图失败且流式也救不回」的场景时**才动代码。
- **P147（★★★ 高，≈30 行）** 不变：AppleDouble 守卫，28 处扫描 0 防护。
- **P148（★★ 中，零下载 ≈20 min）** 不变：DWD 覆盖件「常驻 vs 峰值」分列。
- **P141 / P145 阶段 1 / P143 / P146 / P144**：不变。
- **优先级**：**P141 → P147 → P145 阶段 1 → P143 → P146 → P148 → P144 → P149（评估）→ P145 阶段 2**。

**结论**：① **「失败」必须可分辨**——`AllocStatus` 四态里只有 `DeviceAllocFailed` 值得换小形状重试（P144 判据第三次外部加强）；② **别人的慢不是我的缺口**——方向判错会把领先记成待办；③ **`17n+5` 铁律第 4 次命中且首次有 latent 侧换算 `5n+2`**；④ **峰值与输出是两个独立验收轴**；⑤ **无实验**，新增 **K525–K532 / P149**。

---

## 每日知识增量（2026-12-06 04:30 · 第 65 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 65 轮；主报告对应第 **18.65.1–18.65.6** 节。检索窗口 04:30–04:38（约 8 min）。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。磁盘 89 GiB 可用（79% 已用）。工具：GitHub REST `curl -sL` ×17、ModelScope `repo/files` ×1（三快照 diff）、中文社区 HEAD 探活 ×3、本机 `repo/vpipe` grep ×7、本地 Python 复算 1 次。

| # | 知识 | 来源 | 日期 | 影响 |
|---|---|---|---|---|
| **K514** ★★★ | **pi-H3 网格是两参数公式不是查表**：`linspace(m, (m)·f/(N−1+f), N)`（f32）+ shift 12/3 + terminal 0；1.0 `m`=0.96@4/0.93@2、`f`=0.6；**1.5 `m`=1.0、`f`=0.5** | `bbfa4119` `.h` 补丁 + 本地 Python 复算 | 12-05 | **8 组 σ 本地逐位复现** ⇒ P145 拆两阶段，第一阶段零下载 |
| **K515** ★★★ | **`bbfa4119` 另含两条 macOS 文件系统修复**：fast-vae / latent-upscaler 各 +3/−1 加 `!is_appledouble()`，新增 `common/fs-scan.h`（`._` 前缀）；exFAT/FAT32/网络共享的伴生体**同扩展名且可能排第一** | 两 `.cc` 补丁 + 新头全文 | 12-05 | 本机 **28 处扫描 0 处防护** ⇒ **P147**；`files[]` 判活第一次实体收益 |
| **K516** ★★★ | **sd.cpp #2468 已于 11-29T17:29:50Z 合入 master**（关 #2460）：`weights_override` 可选路径 + **按归一化名匹配、形状不兼容直接拒绝** + **pi-H3 adapter → MiniMax-H3 复用既有 LoRA 管线** | sd.cpp PR #2468 / #2460 | 11-29 | 社区侧 pi-H3 可用，本机空白；「逐张量覆盖」是本机第二条可行路 |
| **K517** ★★ | **sd.cpp #2530（open）修 #2371 layer-split OOM**：staging 副本**只在失败路径释放**（Q8_0 每块 +394 MB），且刚执行段的 pin 由**下一段** `segment_start()` 释放 | #2530 / #2371 正文 | 12-05 / 11-17 | 与 P144 同族：**正常路径与失败路径都必须清理/上报** |
| **K518** ★★ | **自我拦截：dials 不是本轮新增**。`docs/MINIMAX-H3.md` 的 `### Steering with dials` 整节在上一基线 `41a694a2`（269,408 B）**已存在**；本机 `grep dials`(.cc/.h) = 2 处**全是注释** | 双版本同文件对照 | 12-06 | **「上游新增」必须与上一基线同文件 diff**（去重铁律的自我拦截） |
| **K519** ★★ | **pi-H3 成本/显存实数**（M4 Pro 64 GB，640×352×73）：4-step DWD **163 s** / VAE **195 s**；DWD 解码阶段 **3.1 GB** vs VAE **5.8 GB**；覆盖件 **2.2 GB + head 1.1 GB 常驻** | `docs/MINIMAX-H3.md` | 12-05 | **常驻 vs 峰值必须分列** ⇒ **P148** |
| **K520** ★★ | **DWD 机制**：最后一步 DiT 把最后一层 hidden（LayerNorm + adapter 自己的 output AdaLN）交给 `vae-decode` **代替 latent**；pixel head = Sol-H3 decoder 最后 8 层 + token→2×2 投影 + 每 native block 首 latent 的一帧投影；**video VAE 不加载** | 同上 | 12-05 | 修正 K503 措辞：「同哈希」指**件身份**不指输出相同 |
| **K521** ★ | **lightx2v #1780 合入**（`996fc61a`，12-02）：`"cpu_weight_store"` 独立 preload 进程把权重常驻 CPU，**Wan 与 H3 worker 共享**、重启不再重载（`cpu_weight_store.py` 303 行） | lightx2v commit | 12-02 | 本机 grep 0；属**启动期成本**轴 ≠ K487「不用就不加载」 |
| **K522** ★ | **ModelScope 第 12 日零变化**，本轮用**三快照 `(Name,Size)` 全量 diff 为空**（31 项 / 26 safetensors / 75,804,462,395 B） | ModelScope + 三快照 | 12-06 | 把计数漂移用**方法**关闭，不再手数 |
| **K523** ★★ | **判活复核（印证上轮 K512）**：HEAD 仍 `bbfa4119`、`pushed_at` 12-05T11:37:42Z = **16.9 h**、**H3 最后变动 = 该提交本身 25.8 h**、release **35.1 天**、issue 14 条全不变（#59 起 20.0 日）、open PR 0、star 287、仓 **43,318 KB 逐字同** | GitHub API | 12-06 | 「H3 最后变动」取值点钉死：**先看 `files[]` 再算小时** |
| **K524** ★ | **社区持平**：ComfyUI 12-05 起 22 条里 H3 仅 #18216/#18235（已记），#18190/#18199 仍 open；sd.cpp 12-04~05 H3 新增 0。通道：GitHub 17 次全通、**`raw.githubusercontent.com` 两次 000 ⇒ 改用 `contents?ref=<sha>` 成功（271,092 B）**、HF `000`（连接层，非 404）、juejin 200 / bilibili 200 / zhihu 403 | 各 API + HEAD 探活 | 12-06 | **文档抓取首选 `contents` API**（还能钉到 commit） |

**印证/冲突**：★★★ K514↔K503（表 → 公式，复算命中）｜★★★ K515↔K512（`files[]` 判活第一次产出实体的 P）｜★★ 冲突 K518 vs 本轮初稿（撤回 dials）｜★★ K516/K517↔P144（清理与降级都要在正常路径上报）｜★ K522↔K501/K513（口径问题用 diff 关闭）。

**本轮实验**：无（增量全为零下载可判；公式对账需 P145 阶段 1 先落地）。

## 每日知识增量（2026-12-06 02:30 · 第 64 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 64 轮；主报告对应第 **18.64.1–18.64.6** 节。检索窗口 02:31–02:52（约 21 min）。**0 下载 / 0 生成 / 权重目录 0 写入**。★ **磁盘 89 GiB 可用 / 79% 已用**（较上轮 3.5 GiB 大幅回升，清盘生效），首次越过 15 GiB 红线。

1. **K503（★★★）上游 12-05 `bbfa4119` 落地 pi-H3 1.5 四个适配器**：`pi-H3-1.5-{4,2}step` 与 `-{4,2}step-dwd`，与 1.0 四个同仓并存。**1.5 的 header 与 1.0 完全相同**（同 8 张量 / 同 dtype / 同键名），差别只在权重 ⇒ 上游用 **`audio_proj_out.bias` 的 64 字节 SHA-256** 认件（4 个已知值，DWD 与 VAE-decoded 两形态共用同一哈希）。网格：1.0 `max_raw_t` 0.96@4 / 0.93@2、`fss` 0.6；**1.5 `max_raw_t` 1.0、`fss` 0.5**（2/4 步同）。1.5 视频 σ = `1, 0.96774, 0.90000, 0.66667, 0` / `1, 0.85714, 0`；音频 σ = `1, 0.88235, 0.69231, 0.33333, 0` / `1, 0.60000, 0`。本机镜像 `d72c22f` `grep pi_flow` = **0** ⇒ 整条链路缺失，登记 **P145**。
2. **K504（★★★）pi-H3 版本/步数双重命名契约**：已发布件**按权重认**（哈希表）；自建件**按路径认**——步数取路径中**最后一个** `<N>step`，版本取**同一文件名里紧邻步数之前**的 token（`1_5/1.5/1-5/v1.5`，**无 token 即 1.0**）；**路径指名无网格的版本（`pi_h3_1_6_4step`）直接拒绝，不借用他版网格**；自建 1.5 若不在名字写 `1_5`，须在 model config 显式给 `sigmas`。⇒ **P141 获得上游实践佐证**（「未知版本必须拒绝而非回退到最近已知」）。
3. **K505（★★★）ComfyUI #18190 + PR #18199：taeh3 时间分块索引与压缩比不同源**：taeh3 分支把 `upscale_ratio` 换成「5 latents → 17 frames」，却**沿用 TAEHV 的 `upscale_index_formula = (4, 16, 16)`** ⇒ 通用 tiler 按 `4 × position` 放时间片，而 `TAEHV.decode` 对「latent 数 ≠ 5k+2」的片零填充。实测 27 latents → 90 帧：**73–75 三帧无 tile 覆盖（NaN）**、**18/90 帧**与 `decode()` 不同；`VAEEncodeTiled` 同帧数也 NaN。修法 `temporal_tiling = False`。**本机已避开**：`metal-minimax-h3-fast-vae.h:46` 明写 5→17，`generate-video-stage.cc:1132` 明写 `17n+5` 并**拒绝跨族套用**（注释：「81 在 4k+1 合法、在 17n+5 不可能」）⇒ 本机是**按族取整**而非套用外来公式。
4. **K506（★★）ComfyUI #18216：GGUF 把 `adaln_t_table` 存 F16，`torch.lerp(table[i0], table[i0+1], w)` 抛 dtype 崩**（`expected dtype c10::Half for weight but got dtype float`）。本机 `curve_grid` 是**自建现算表**（`:4248` 起 `G/4` 取 knot + `time_mlp_row_` + silu），`adaln_t_table` 只读**形状**（`:691`）与判 ComfyUI 曲线形态（`:653`），**不读存储值** ⇒ 天然免疫，**但无对照校验**（发布版表值与重算不一致时本机不会察觉），登记 **P146**。
5. **K507（★★）ComfyUI #18235（ROCm gfx1201）**：同进程**首次生成恒正常（10/10）**，之后**音频 latent 全 NaN**（32×2×T）而视频 latent 有限且画面正常；再升级为 illegal memory access / amdgpu page fault；换 DiT loader 也复现 ⇒ **跨请求状态污染**，属第 4 类失效位（不同于文件层/执行层/后端 fallback）。
6. **K508（★★）上游 12-02 `493bea89` 两条契约**：① `-dit` 后缀 model_type（`minimax-h3-fl2va-dit` / `-ref2va-dit`）映射到同一 `fl2va`/`ref2va`（分区 DiT 单独拉取时与整件共仓根）；② **单字节码（FP8 E4M3/E5M2、ComfyUI int8 ConvRot）在 TP 下按 dense 切，且切列必须落在 ConvRot group 边界**（`k0 % f8_rot != 0` 直接 fail），W4A8 / NVFP4 / DT `i8x` 按名拒绝。本机有 `f8_rot`（7 处）但**无 `-dit` model_type**（grep 0）。
7. **K509（★）lightx2v #1771（open，12-01）**：H3 audio VAE 的 triton kernel（#1721 引入）在 ROCm 编译失败——`triton.language.extra.cuda.libdevice` 已废弃，须改 `triton.language.extra.libdevice`（按后端分发），且 HIP libdevice 无 `rcp_rn`，用 `tl.math.div_rn(1.0, x)` 等价替换。
8. **K510（★）lightx2v H3 生态两条**：**#1778（open，32 文件 +964/−71）** 加 **remake / head swap / person removal** 三编辑模式；**#1779（12-01 已合）** 8×L40S 上优化 H3-Image 推理。⇒ 社区从「推理加速」转向「**编辑能力**」。
9. **K511（★）ComfyUI 两条 H3 生态**：**#18133（PR，12-03）** 在 H3 Image 上挂 H3 Fun ControlNet 时**只 warn 不改路径**（不修 #18100 的 banding）；**#18127（12-02）** 核心 `TrainLoraNode` **不接受 `NestedTensor` latent**（LTX-2 / H3 / TripoSplat），落 `else` 打 `Invalid latents type` 且 `num_images=0` ⇒ **H3 LoRA 无法用核心节点训练，而本机 `a6a1f533`（11-23）已有**。
10. **K512（★★★）上游判活推翻上轮结论**：HEAD **`bbfa4119`（12-05T02:43Z）**、`pushed_at` **12-05T11:37Z**（距本轮 15.0 h）；★★ **该提交里 H3 代码有实质变动**（`metal-minimax-h3-transformer.cc` **+155/−30**、`.h` +34/−9）⇒ **上轮 K502「42.7 h 零 H3 提交 / H3 最后变动 61.6 h」被推翻**。release **v0.1.110 = 35.0 天**；open issue 14 条 `updated_at` 逐条不变（#59 起算 **19.9 日**）；open PR **0**；star **287**、仓 **43,318 KB**（+2.5 MB）。
11. **K513（★）ModelScope 零变化 + 计数第三次纠正**：**31 项 / 26 safetensors / 75,804,462,395 B**（逐字节与上轮一致）；非权重 5 项 = `.gitattributes / LICENSE / NOTICE / README.md / configuration.json`。★ 上轮 K501 记「27」是手数错，本轮以 `endswith('.safetensors')` 程序计数 = **26**。

**印证 / 冲突**

- **★★★ 推翻（K512 vs K502）**：上轮「零 H3 提交」的方法本身错了——它 grep 的是 commit message，而 `bbfa4119` 的说明主题是 Qwen4/Kandinsky。⇒ **判活三件套的第三项必须看 `files[]`**。
- **★★★ 反判（K503 vs 「先语义后字节」）**：既有判据只解决「字节不同未必两件」；本条补上反向——**header 相同也未必同一件**。合并为：**模型身份只看同名张量的权重指纹**。
- **★★ 印证（K504 ↔ P141）**：上游对未知版本直接拒绝，本机仍静默落 `krea2`。⇒ P141 从「代码整洁」升级为「已被上游实践验证的必要性」。
- **★★ 印证（K505 ↔ K495 / 本机 1.88×）**：三条独立证据（自带分块、公式同源、重叠税）指向同一结论：**分块是必需品，错的是搬别族参数**。
- **★★ 冲突（K513 vs K501）**：26 → 27 → **26**。⇒ 计数必须程序化并写明过滤条件。
- **★ 印证（K511 ↔ 本机）**：ComfyUI 核心缺 H3 LoRA 训练、本机有；本机缺 pi-H3 1.5 与 TP group 对齐、上游有。⇒ **能力差是分轴的**。
- **★ 通道**：GitHub REST `curl -sL` 11 次全通；ModelScope 直连 2 次成功；**HF `api/models` 与 `?author=` 均返回空 body**（非 404、非 JSON）⇒ pi-H3 1.5 的 HF 侧文件表本轮**未能实读**。WebSearch 未调用（连续 15 轮 `Authentication required`）。

**本轮实验**：**无实验，仅知识同步**。① 增量全为零下载可判（提交 diff / PR 正文 / issue 正文 / 文档 diff / ModelScope 文件表 / 本机 grep）；② 磁盘虽已回到 **89 GiB**，但检索 + 固化后剩余预算不足以覆盖「拉 4 个适配器 + 重编译」，超出单轮 75 min 上限。**0 下载 / 0 生成 / 权重目录 0 写入 / 0 帧解码**。

**本轮踩的坑**

- **★★★ 坑①「提交说明的主题词不是内容清单」**：`bbfa4119` 说明开头写 Qwen4/Kandinsky，**H3 一字未提**，diff 里 H3 transformer 却 +155/−30。上轮 K502 正是靠「commit message grep -i h3 = 0」判「零 H3 提交」⇒ **方法错了**。判「某提交是否触及 H3」必须看 `files[]`。
- **★★★ 坑②「手数文件三次错两次」**：safetensors 计数 26 → 27 → 26，两次偏差都来自目视清单手数。⇒ 一律 `len([f for f in files if f['Name'].endswith('.safetensors')])`，并同时给「总项数 / 权重件数 / 非权重清单」。
- **★★ 坑③「HF `api/models` 空响应 ≠ 模型不存在」**：`?search=pi-H3` 与 `?author=Lakonik` 均返回空 body（`json.loads` 抛 `Expecting value: line 1 column 1`）。⇒ 记「未能实读」，不可推断「不存在」。
- **★ 坑④「`strings` 对已装二进制判能力有假阴性」**：`vpipe --version` = `0.1 (9db5dd7*0)`，`strings | grep pi_h3` = 0、`grep appledouble` = 0；与本机镜像 `d72c22f` 一致，但**不能据此断定「不支持」**（`strings` 只找明文，路径解析可能拼接）。能力判定仍以**源码 grep + 实跑**为准。

**下一步（第 65 轮）**

- **P141（★★ 中，10 行，本轮获外部佐证，优先级上调）**：`builtin_vae_family()` 空候选必须报错。
- **P145 前置（★★★，零编译）**：只拉 1.0 / 1.5 各一个适配器，读 `audio_proj_out.bias` 64 字节算 SHA-256，比对上游四值 ⇒ 先确认「header 相同」这个前提。
- **P143（★★★，零下载 ≈15 min）**：`window=16` vs `window=32` 双跑自相关，验证周期 = `window − 1`。
- **P146（★★）**：`adaln_t_table` 读盘 vs 重算对照。
- **P144（★★）**：i8_gemm 静默 fallback 可观测性。
- **P46（★★★）**：磁盘已解禁（89 GiB），可启动（需 ~8 GB 4B Qwen3-VL）。
- **优先级**：**P141 → P145 前置 → P143 → P146 → P144 → P46 → 其余**。

**结论**：① **判活看 `files[]` 不看 commit message**（方法论修正）；② **header 相同不能证明同一模型**，身份只看权重指纹；③ **分块公式必须与压缩比同源**，本机 `17n+5` 按族取整 + 拒绝跨族套用是同一决定的另一半；④ **能力差是分轴的**（本机领先 H3 LoRA 训练、落后 pi-H3 1.5 与 TP group 对齐）；⑤ **无实验**（时间预算），新增 **K503–K513 / P145 / P146**，**推翻 K502**、**自我纠正 K501**。

---

## 每日知识增量（2026-12-05 02:30 · 第 63 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 63 轮；主报告对应第 **18.63.1–18.63.6** 节。检索窗口 02:48–03:05（约 17 min）。**0 下载 / 0 生成 / 权重目录 0 写入**；只读 4 个 safetensors header（808 / 1128 / 800 / 1144 B，`/tmp`，解析完即弃）。⚠️ **磁盘 2.6 GiB 可用，已破 15 GiB 红线**（本轮纯知识轮无写入风险，但下载/生成类实验须先清盘）。

1. **K477（★★★）ClipProj v3 六件套逐件实读**：全部变体都是 **6 张量、F16、键名集合相同** —— `W F16[d_in,d_out]` + `mean_in/std_in F16[d_in]` + `mean_out/std_out/sink_out F16[d_out]`，`d_out` 恒 **5120**，`d_in` = 4B **2560** / 8B **4096**。`__metadata__`：`tap=24`、`version=v3`、`n_train_prompts=3331`、`n_train_tokens=6502586`、`cos_prompt_reference`（跨版本可比）= 4B v3 **0.9193** / 8B v3 0.9289 / 4B v3-mlp 0.9381 / 8B v3-mlp **0.9449**（`cos_test` 不可跨版本比；4B v3-mlp 的 `cos_test_ridge = −0.0005` 已坏）。
2. **K478（★★★）真正拦住本机的是 dtype 不是键名**：`minimax-h3-text-encoder.cc:667` 的 `f32()` 是 `ti == nullptr || ti->dtype != "F32" || ti->nbytes != n*4` 三条件 `||`，ClipProj 全系 **F16** ⇒ 6 个全空 ⇒ `:698` `_sink.empty()` ⇒ **`load` 返回 nullptr，encoder 起不来**；而 `:670` 的 warn 写「missing or not N f32 values」，**「missing」会把人引向错方向**。⇒ P46 失败位 **4 → 5** 且排序更正为 **dtype → 键名 → 形状 → 尺寸**；「多条 tap 求交」是 P-H3-Image 的约束，**ClipProj 单 tap 不适用**。
3. **K479（★★）`-mlp` 不是「多几个小张量」**：拓扑 `Linear(d_in→32768) → GELU → Linear(32768→d_out)`，`mlp_hidden` **恒 32768**（8B = d_in 的 8×、4B = 12.8×），**不可用 4×/8× 惯例推**；体积 **19.2×**；本机 `grep mlp.0/mlp.2` = 0 ⇒ 要新增 2 个 GEMM + GELU 推理段。
4. **K480（★★）tela v0.4.5 Video VAE 缝定案**：Voronoi TileShare（`k=6`，第 6–35 层每 patch 硬指派单 tile、无像素域羽化）在 `1088×1920` 出刀切缝；修法 `tileshare=false` + `blend_tiles_2d`（32–96 px），**INT8 对 FP16 PSNR 45.0 → ≥57.5 dB**（量化误差，非重建质量）、SSIM 0.9985。**本机 `grep voronoi` = 0**，`stitch_tile_` 有权重域 cross-fade 但**是线性 ramp**（一阶不连续）⇒ 同属「缝」不同机理，可迁移的是**判据**不是**开关**。
5. **K481（★）sd.cpp #2517 `orig_shape` 重排**：ComfyUI-GGUF 把 `[1152,4304]` 存成 `[256,19368]`，靠 `comfy.gguf.orig_shape.*` 复原；leejet 明确拒绝兼容（只支持保留原形状的导出）。**本机 `grep orig_shape` = 0** ⇒ 无此层也无此坑。★ 反模式：**形状真相应在张量目录，不在旁路 metadata**（同 K461）。
6. **K482（★）上游判活**：`pushed_at` 2026-12-03T03:46:49Z（**38.7 h**）、HEAD `fa556eb8` **非 H3**、**H3 代码最后变动** `493bea89` 2026-12-02T08:53Z（**57.6 h**）；release v0.1.110 = **33.3 天**；14 条 open issue `updated_at` 与第 62 轮逐字相同 ⇒ **issue 第 27 日**；open PR **0**。★ 新判据：**「HEAD 提交时间」≠「H3 代码最后变动时间」**，差 19 h 即证明 HEAD 非 H3 提交。

**结论**：① 排查失败位要按「源码判据书写顺序」而非「直觉语义顺序」（dtype 在键名之前）；② 「换编码器」的语义账很简单（6 行重命名），复杂的是 `-mlp`（多 2 GEMM + GELU、19.2× 体积、`mlp_hidden` 不可推）；③ 「缝」按机理分（Voronoi 硬切 vs 线性 ramp），可迁移的是判据不是开关；④ 旁路字段不可作判据。**无实验**（纯契约实读；磁盘 2.6 GiB < 15 GiB 红线）。新增 **K477–K482 / P140**，**P46 重写为 30 行可执行项**（`scripts/clipproj_to_connector.py`），**P120 新增磁盘前置**（清到 ≥30 GiB 才可跑）。

---

## 每日知识增量（2026-12-04 06:30 · 第 61 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 61 轮；主报告对应第 **18.61.1–18.61.6** 节。检索窗口 06:30–07:05（约 35 min）。**0 下载 / 0 生成 / 权重目录 0 写入**（可用 65 GiB，>15 GiB 红线）。`WebSearch` 连续第 **23** 轮未调用；全部走 GitHub API + ModelScope + hf-mirror（本轮返回非 JSON，按第 14.10 节降级不采信）+ 去重 grep。

1. **K467（★★★）上游 valtz `d3d7b76d` H3 四段共享下载**：TE 66.7 / FL2VA 66.3 / Ref2VA 66.3 / VAE 11 GB；catalog 实读 `inside:[FL2VA@text_encoder, Ref2VA@text_encoder]`、`VAE only:[video_vae,audio_vae]` ⇒ **印证 K425**（vpipe 引擎侧 pieces 三条记录）从 UI catalog 侧给出实数体积；照抄须同改 K426 `remove_all` 连带删。
2. **K468（★★★）`generate_at: asked`（默认 release，stage valtz）**：只写分区配置、零权重跑 prompt/Favor/Custom，DiT 下载推迟到生成时 ⇒ 模型记录与权重下载解耦第三种形态，对本实验室零下载同步路线可借鉴。
3. **K469（★★）sd.cpp #2509**（12-03 open）clipproj 小编码器诉求：32B TE 拖速、24GB 卡 offload、qwen3vl 8B 替代 ⇒ **印证 K189/K190 + P46**；⚠️ open 诉求非已落地，P46 保持待验。
4. **K470（★★）sd.cpp #2413**（closed 12-03 "Supported"）FLF2V 双锚定退化：首帧被忽略、只跟尾帧 ⇒ **呼应 K350** 首尾锚定易错，复核须逐帧/相位相关。
5. **K471（★）ComfyUI #17988/#17989/#17993**（created 11-25 / updated 12-03，0 去重）：spark-attn + comfy-kitchen PR#367；按 window 切参考视频；sequential window `sequential_steps` + `carry_frames 17n+5` ⇒ `carry_frames` 约束**逐字印证 `17n+5` 铁律**（社区第 3 次命中）。
6. **K472（★）判活**：vpipe `pushed_at 12-03T03:46:49Z`（18.7 h）、HEAD `fa556eb8` 非 H3、release 落后 33 天、issue 第 27 日；**valtz 94★ pushed 12-03T03:57:58Z 才是唯一活跃仓** ⇒ 延续第 59 轮口径并补「主仓静默查 sister repo」。

**结论**：主仓静默≠生态静默（sister repo 才是增量源，`users/{owner}/repos` 每轮必查）；大提交先按文件名过滤（111 文件里 90% 是 Swift UI/本地化）；四段下载跨仓双证；`generate_at: asked` 配置先行权重后置可借鉴；区分 issue 诉求与已落地能力。**无实验**，新增 **P139**。

---

## 每日知识增量（2026-12-04 00:30 · 第 59 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 59 轮；主报告对应第 **18.59.1–18.59.6** 节。检索窗口 00:30–01:05（约 35 min）。**0 下载 / 0 生成 / 权重目录 0 写入**（可用 65 GiB，>15 GiB 红线）。`WebSearch` 连续第 **22** 轮未调用。

### 本轮三条主线

1. **K270 六天前的一个「推断」被字节证实**：363 个 `.alpha` 是 0-d BF16，`80 41` = 16.0（51 个 AdaLN，rank 16）、`00 43` = 128.0（312 个，rank 128）⇒ `alpha/rank` 全 1.0。**结论不变，但要改措辞**：K270 写「实测值」而实际没切片，这类漂移让证据强度不可审计。
2. **K270 自留的 ⚠️ 在源码里结案**：`runtime-lora.cc:445-452` 是「逐模块 `.alpha` 赢、`_meta_alpha` 只兜底」。若反过来，51 个 AdaLN 模块被放大 **8×**、其余不变 ⇒ 「看不出错、调制被压坏」。
3. **v1.2 是重训不是续写**：+465 张量 / +159,560,406 B + header 53,088 = 159,613,494（与体积差相等）；624 个共有张量尺寸全同却内容全换（同率 0.104%、符号相关 −0.0023）⇒ **「同构」分三层**。

### 逐条新增知识

| 编号 | 等级 | 结论要点 | 对既有结论的影响 |
|---|---|---|---|
| **K454** | ★★★ | **v1.2 的 363 个 `.alpha` 实值**：0-d BF16（2 B，共 726 B）；AdaLN 51 个 `0x4180` = **16.0**、其余 312 个 `0x4300` = **128.0** ⇒ **mul 全 1.0** | **K270 推断→实读**（结论不变，证据升一级）；K438「0-d BF16」适用范围扩到 lightx2v |
| **K455** | ★★★ | **取舍规则已实现**：`runtime-lora.cc:445-452` `if (.alpha) mul=v/rank; else if (_meta_alpha>0) mul=_meta_alpha/rank` ⇒ **逐模块赢**；v1.0/v1.1 零 `.alpha` ⇒ metadata `8/128 = 0.0625`（与 comfy 头 `training_scale` 逐字吻合） | **K270 的 ⚠️「未实测」结案**；须进换槽体检单（P135） |
| **K456** | ★★★ | **逐字节账**：+465 张量 / **159,560,406 B**（lora 159,559,680 + alpha 726）+ header **+53,088** = **159,613,494** 与体积差相等；**624 个共有张量尺寸不变、内容全换**（同率 0.104%、符号相关 −0.0023、差 RMS **1.43×**） | **K151/K188/K270 的「同构」再收窄**：名字/形状/数值三层，只有前两层 |
| **K457** | ★★ | **sfumato NVFP4 12-03T11:53 重推**：12.83 GB、**1,532 张量 / 50 块 / 全 `model.diffusion_model.`**、每线性 **7 键**（+`smooth_scale`+`lora_down/up`）、`cache_tag ...v3|v4`；`adaln_t_table[1025,8]` 与 `adaln_proj.linear.weight[96768,8]` **并存** | **修正 K432「未重导只改名」**（只对 12-02 版成立）；它比 K434 多丢一个分量 |
| **K458** | ★★ | **本机对 alpha 无任何合理性断言**（预防性登记）：`v<=0` / `v>rank` / `|v/rank|>1` 全无 ⇒ 负 alpha 会**反向叠加**且只记 `modules=N` | 第 9 类失败位候选「符号/量级翻转」；P134 可选加固 |
| **K459** | ★ | **`commits[0].sha` 变了 ≠ H3 变了**：`fa556eb8` 全文 `grep -i h3` = **0**（是 GGUF mmproj / DeepSeek 草稿头）；H3 最后仍是 `493bea89`（33.8 h）；`pushed_at` 21.6 h；issue **第 26 日**；release **34 天** | **K436 两时钟再加第三层**：该 commit 是否触及 H3 |
| **K460** | ★ | **sd.cpp `#2500` 按元素数判单行权重**（`nelements()==ne[0]`，因 GGUF 丢尾部单例维） | 本机 1-D 本就不量化（更保守），但**无「2-D 且 N==1」等价保护** |

### 本轮实验

**无实验，仅知识同步**（0 下载 / 0 生成 / 磁盘 65 GiB）。只读 4 个头 + 4 个 2 B 标量 + 2 段 1.3 MB 切片（`/tmp`，用完即弃）。未跑 P120（**连续五轮搁置**）、P124/P131（需编译 30+ min 超预算）。

### 踩坑（本轮）

1. **★★★ 最贵，我自己踩的：「BF16 小端两字节要按 `0x4180` 读，反过来得 −1.0」**。第一版把 `80 41` 解成 `0x8041` = −1.0，写了整节「AdaLN 反向叠加」，**四个样本互相印证、格式自洽**（`0x8041` 作为 bf16 确实是 −1.0）。⇒ **纪律：`struct.unpack('<H', raw)` 取宿主序再 `<<16`；出现负值先反问字节序；「多样本一致」不构成正确性证据**。
2. **`resolve` 的 Range 上界要按 header 长度**（64 KB 拍脑袋会在 `char 65501` 截断，连踩两次）。
3. **体积差对账要分三列**（新增 / 删除 / 共有[尺寸+内容抽样]）——只看总数会漏掉「内容全换」。
4. **同名张量在两件的绝对偏移不同**（112,934,768 vs 122,965,774），各按自己 header 算。
5. **`.hdr` 截断报在 `char N`**：先比 `hlen` 与实收长度，别当坏件。

### 下一步

**P120（现存数据损坏，连续五轮搁置，必须做）→ P131+P124+P111+P136（一次编译堵四类具名拒）→ P105（根因）→ P135（alpha 取舍进日志+体检单）→ P134 → P126 → P132 → P128 → P133 → P125 → P97/P122**。

## 每日知识增量（2026-12-03 06:30 · 第 58 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 58 轮；主报告对应第 **18.58.1–18.58.12** 节。检索窗口 06:30–07:25（约 35 min；**本轮是同一槽位的第二次尝试** —— 06:30 首次无头会话在写完 18.58 与技能包后中断，未推进轮次、未同步；07:00 起在 `-r2` 会话中续做：复核前半段全部结论 + 补做后半段检索 + 固化 + 同步）。**0 下载 / 0 生成 / 磁盘 0 变更**（可用 66 GiB，>15 GiB 红线）。`WebSearch` 连续第 **21** 轮未调用；全部走 GitHub API + ModelScope + `hf-mirror.com`（`api/models` + `tree` + `raw` + `resolve` Range 读头，须 `curl -L`）。

### 本轮四条主线

1. **H3 的 NVFP4 第一次有了「规范文档」**：`AXERA-TECH/MiniMax-H3-Image-AX8860`（12-02T11:57，419 文件）的 `config/format.md` 把容器、半字节顺序、`scale` 语义、反量化式全部写死 ⇒ 此前 K432/K433/K435 靠件头反推的一切，**第一次有外部权威口径**。
2. **规范立刻纠正了我们两处算错**：`scale [R, C/16]` ⇒ **group 是 16，不是 8**。K419/K435 的「每 8 字节一块」是把 `payload` 的列数（`K/2`）当成了 `K`。⇒ **K435 的「三家 group = 256 / 8 / 无」更正为 256 / 16 / 无**。
3. **第 8 种 AdaLN 形态，且是唯一「按层」的**：`blocks BF16 [6, 50, 6, 3, 5376]` = `[step, layer, 6 modulation, 3 shift sections, hidden]`；`adaln_edit` 恰 2×（116,573,816 B）。此前 7 种全部是「整模型一张表」⇒ **「有没有 layer 维」成为新的判别维度**。
4. **`payload / scale / scale2` 是本机完全不认的第 5 种 NVFP4 命名族**，且 `scale` 是 **U8** 而非 `F8_E4M3` ⇒ **键名与 dtype 两道都拒**；它与 INT4 的 `q_weight` 同一条路（`DiT load failed`，**错误信息指错因**，第 5 例）。★ 但**管线闸会通过**（`_class_name` / `_minimax_h3.partition` / `pdd_config.json` 六档 sigma 与本机逐字同）⇒ **「闸过了、权重是外星件」第一次显形**。

### 逐条新增知识

| 编号 | 等级 | 结论要点 | 对既有结论的影响 |
|---|---|---|---|
| **K443** | ★★★ | **H3 首份权威 NVFP4 规范**：`payload U8[R,C/2]`（**低半字节 = 较小列号**）、`scale U8[R,C/16]`（**E4M3 位模式**）、`scale2 F32[1]`、`value = E2M1 × E4M3 × scale2[0]`；`block_manifest.json` 四条形状全部可用 `2×cols/16` 复算（`qkv 21504×2688 / scale 21504×336`、`out 5376×3584 / 5376×448`、`fc1 28672×2688 / 336`、`fc2 5376×7168 / 896`） | **修正 K419/K435 的 group = 8 ⇒ 16**；为 K433 的「本机结构上能读」提供**外部背书** |
| **K444** | ★★★ | **第 8 种 AdaLN 形态（首个「按层」）**：`blocks [6,50,6,3,5376]` + `final_shift/scale [6,1,5376]` + `timestep F32[6,1]` + `temb_fp32 [6,1,2688]` + `adaln_input [6,1,2688]`；`__metadata__.blocks_shape` 自述三维读法；`adaln_edit` 恰 2×；体积核 6×50×6×3×5376×2 = 58,060,800 ≈ 实测 58,287,288 | **「AdaLN 七形态」改为八**；本机 `:691-693` 全是 2 维表 ⇒ 这类件落到「cannot read the H3 dimensions off it」（**通用维度错，非具名拒**） |
| **K445** | ★★ | **NPU 的 46 档分档表被外部写清**：`512–4608` 步 256、`5632–16896` 步 1024、`16640` 单独粒 256、编辑 `2560–10240` 步 512 / `11264–20480` 步 1024；判据 `padded − granule < used ≤ padded`、`sequence_bounds = [0, used, padded]`；图像 32 倍数 / ≥256 / ≤16,777,216 px；ViT 27 层 hidden 1152 patch 16 **2×2 merge 5120**；VAE **2D ViT 24 层 / 24 latent 通道 / 16× 下采样 / 256 px 分块 / tile_tokens 261** | **`proj_in.weight [5376,96]` 而 96 = 24×1×2×2 ⇒ 24 通道被权重形状独立印证**；本机 `grep sequence_bounds|tier_rule` = **0** ⇒ **NPU 运行时形态，不是 H3 能力，不可移植** |
| **K446** | ★★ | **第 5 种 NVFP4 命名族 + 第 4 种量化声明方式**：`payload/scale/scale2` 与本机 `.weight/.weight_scale/.weight_scale_2/.pre_quant_scale` **全不重合**；TE 层用 `attention.w_q/w_k/w_v/w_o` + `w_scale_q` + `w_zeropoint_q` + `input_permutation`，声明走 **`__metadata__` 的 `fp4: "[...]"` / `fp8: "[...]"` 两个 JSON 列表**（非 `_quantization_metadata`、非 `comfy_quant`、非 `__metadata__.format`）；且 `scale` 是 **U8** 而非 `F8_E4M3` | 本机三重不认（**键名 / `is_aux_name` 12 后缀 / `:245` 的 dtype**）⇒ 登记 **P131 / P132** |

### 本轮实验

**无实验，仅知识同步**（0 下载 / 0 生成 / 磁盘 66 GiB 可用）。K443–K446 **全部零下载可判**：format.md 与 manifest 是文本，adaln/TE 头是 Range 读，本机对照是行号回核。K442 的整 root 量化包（307 GB）、K441 的 20.98 GB 判读、K439/K440 的批产生（属实现）均超预算或无需下载。

### 踩坑（本轮）

1. **（最贵）「半字节件漏乘 2 会把 group 算错一半」**：`payload` 列数是 `K/2`，直接除 `scale` 列数得 `group/2`。⇒ 纪律：**先 `K = 2 × cols` 再反算 group，并写出中间量**。
2. **「`scale` 的 dtype 是 U8 时它是『E4M3 的位模式』」**：同名同形不同 dtype，是本机 `:245` 硬要求 `F8_E4M3` 的第 3 类错位。
3. **「管线闸通过 ≠ 件可读」**：管线闸 / 装配闸 / 权重闸要分层说清，只说「本机能认这个目录」是误导。
4. **（复现）LFS 件用 `raw` 拿回指针文本**：`struct.unpack('<Q', b[:8])` 得到 2.3e18。必须 `resolve` + `Range` + 先 `xxd`。
5. **（复现）`tree?recursive` 对不存在的子目录返回 dict**：`TypeError: string indices must be integers`。先 `isinstance(d, list)`。

### 下一步

**P131（最便宜，一次堵三类具名拒）→ P124（同批）→ P105（根因）→ P120（现存数据损坏，已连续四轮搁置）→ P126 → P132 → P128 → P133 → P125 → P97/P122**。**P111 + P124 + P131 合并为一次「具名拒」提交**最划算。

## 每日知识增量（2026-12-03 04:30 · 第 57 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 57 轮；主报告对应第 **18.57** 节。检索窗口 04:30–04:55（约 20 min），**0 下载 / 0 生成 / 磁盘 0 变更**（可用 66 GiB，>15 GiB 红线）。`WebSearch` 连续第 **18** 轮未调用；全部走 GitHub API + `hf-mirror.com`（tree/API + Range 读头，须 `curl -L`）+ ModelScope + 本机源码树 + `strings` 比对二进制。
> ★ 本轮的核心不是「又学了什么新能力」，而是**发现了一个此前从未记录过的失败位**：**结构合法、语义被静默丢一个向量**。

### 本轮四条主线

1. **H3 上第一次出现「结构合法、语义被静默丢」的件**：`sfumato-ai/MiniMax-H3-NVFP4`（新仓，3 × 12.53 GB）的 **ModelOpt 命名恰好落进本机 `resolve_nvfp4_` 的非 comfy 分支**（`want = N × K/16` 与件逐层精确相等），**200 层全部能进 `Weight{kNVFP4}`**；但 `smooth_scale`（BF16 `[K]`）**不在 `is_aux_name` 白名单** ⇒ **不报错、不参与** ⇒ **加载成功、出片错值**。
2. **同一件在两档二进制上结论相反**：源码 `build/libvpipe.0.1.dylib` 含 `nvfp4_dequant`（3 处）⇒ **静默错值**；安装版 App 二进制 **0 处** ⇒ **一律拒**。⇒ 「本机能不能读」必须带**二进制限定**，并区分「**拒**」与「**静默错**」。
3. **`smooth_scale` 的方向与 `pre_quant_scale` 相反**（tela 源码：`w·s` / `x/s` / `inv_smooth = 1/s`），而本机内核的槽是**乘** ⇒ **按名字直译会平方**。最小正确修是 **P124（具名拒）**，完整修是 **P126（倒数位）**。
4. **判活必须把两个时钟拆开**：上游代码侧 **11.7 h 无新提交（夜间空档，非静默）**，而 issue 侧 **第 25 日**零动作。此前一律写「静默 N 日」的写法**本轮起废止**（K436）。

### 逐条新增知识

| 编号 | 等级 | 结论要点 | 对既有结论的影响 |
|---|---|---|---|
| **K432** | ★★★ | SVDQuant / HSVDQuant 首次以「可读件」落到 H3：**INT4 5 键**（`q_weight` U8[N,K/2] + **`w_scale` F16[N,K/256]** + `smooth_scale` BF16[K] + `lora_down/up` r=32）、**NVFP4 4 键**（`weight` U8[N,K/2] + `weight_scale` F8_E4M3[N,K/16] + `weight_scale_2` F32[1] + `smooth_scale`）。两仓**同晚 12-02T19:42 重推**，且**件体字节数与 K382 逐字同**（只改名 + 补 `calibration/`） | 引入 **第 8 类失败位**；「件的形态账本」不变（都是单文件 safetensors） |
| **K433** | ★★★ | **NVFP4 件结构上本机能读**：`weight_scale` 形状与 `resolve_nvfp4_` 的非 comfy `want` **逐层精确相等**，`weight_scale_2` 单标量、`nibble_hi/swizzled=false`、`hadamard=none` ⇒ 200 层全进 `Weight{kNVFP4}`。但 **源码版有 `nvfp4_dequant`、安装版没有** | **推翻「本机对未知编码一律 fail-loud」的笼统结论**（该结论只对**装配范式**成立） |
| **K434** | ★★★ | `smooth_scale` = **`1 / pre_quant_scale`**（tela：`w_smooth = w·s` / 推理 `x/s`）；本机内核槽是 `v0 *= pq[k]` ⇒ **直译会平方**。而本机 `grep smooth_scale` = **0** ⇒ 既不入白名单也不被读 ⇒ **静默** | 新增 **P124 / P126** |
| **K435** | ★★ | **第 4 种 SVDQuant 四元组拼法**；三家 `group` 定义不同（256 权重列 / 8 字节 / 无）⇒ **按 group_size 反推 scale 形状三家至少错一家** | 收窄「4-bit 家族」这一说法（P127） |
| **K436** | ★★★ | 上游零新提交，三读齐：`pushed_at` `12-02T17:08:23Z` / `sha 493bea89` / committer `12-02T16:42:47Z` ⇒ **距末次 commit 11.7 h**；issue 侧 **第 25 日**；release 落后 **32 天** | **P119 补第 2 条**：代码侧小时数 / issue 侧天数必须分开 |
| **K437** | ★★ | MLX 三仓 gated 第三档再现（`api` 可列 173 件 / 22.85 GB，`resolve` 全 401）；目录形态是**「50 个 `model-block-NN` + `resident/` 与 `stream2/` 双目录 + `local-fixes.patch`」**的第 3 种分发 | **更正第 55 轮「Shiftedx 四仓」⇒ 3 仓**；`part` 号与块号不同步（同族变体第 4 例） |
| **K438** | ★ | H3 LoRA 进入 kohya 全字段自述：`Eth8` 624 张量、`.alpha` 为 **0-d**、`alpha == rank == 128` ⇒ **mul = 1.0**；`ss_*` 把基座/分辨率/帧数全外化 | 本机 `runtime-lora.cc:445` + `scalar_f32` 0-d 支持 ⇒ **结构上直接可挂** |

### 本轮实验

**无实验，仅知识同步**（0 下载 / 0 生成 / 磁盘 66 GiB 可用）。K433/K434 的**判据部分已零下载完成**（读件头 + 读 `resolve_nvfp4_` + 读内核乘除方向）；**复现需 12.5 GB ⇒ 登记 P125**（前置 P124 → P126）。

### 下一步

**P124（最便宜、堵静默）→ P105（根因，已升级为「新编码族通用闸」）→ P120（现存数据损坏，已连续两轮搁置）→ P126 → P125 → P97 → P122 → P121 → P123 → P111**；P111 与 P124 可合并为一次「具名拒」提交。

## 每日知识增量（2026-12-03 02:30 · 第 56 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 56 轮；主报告对应第 **18.56** 节。检索窗口 02:30–03:12（约 45 min），**0 下载 / 0 生成 / 磁盘 0 变更**（可用 66 GiB，>15 GiB 红线）。`WebSearch` 连续第 **17** 轮未调用；全部走 GitHub API（含 `Accept: application/vnd.github.v3.diff` 取整 commit diff）+ `hf-mirror.com` Range 读头（须 `curl -L`）+ ModelScope + 本机源码树。
> ★ 本轮是**判读修正型**轮次：核心不是「学了什么新能力」，而是「**上一轮的静默结论是错的**」+「**两条现存数据损坏缺陷**」。

### 本轮四条主线

1. **「上游第 23 日静默」被推翻**：`493bea89`（**136 文件 / +25,710/−1,350**）author `12-02T08:53` / **committer `12-02T16:42`**，第 55 轮 00:30 检索时已存在 **8 h** ⇒ **真实静默 6 天**。根因：**`commits` 默认按 committer 排序，而口述时用了 author 时间**。
2. **上游这一轮几乎全在 H3 的「分片 TP」上**，本机三个点全旧：① 一字节码（FP8/I8）切分（本机只 dense/affine）；② 求和改 CPU `wait_done`（**两台 Mac 慢链路双端 GPU Timeout，step 0 即炸**；本机 `:12629` 正是旧模式）；③ `-dit` 两型（本机落空分区后**偏好 fl2va 拿错权重**）。
3. **两条现存缺陷**（都零下载可判、都能造成不可逆损失）：**P120** quantize 重跑同目录会改写源（`ios::trunc` + `create_hard_link` 同时存在）；**P121** `remove_all` 整目录删而 **FL2VA/Ref2VA 已共用 `local_dir`**。
4. **件的形态账本到第 11 类**（PyTorch `.bin`）；**社区下载量最高两件结构已实读**：`DenoMix`（129,846 dl）本机可跑、`Winnougan` 8 个专家件（118.7 GB）仍是覆盖件。

### 逐条新增知识

| 编号 | 等级 | 结论要点 | 对既有结论的影响 |
|---|---|---|---|
| **K422** | ★★★ | 上游 `493bea89` 已推（committer 12-02T16:42），**静默 6 天非 23 天**；**HF org `MiniMaxAI` ≠ GitHub org `MiniMax-AI`**（互相 404） | **推翻第 55 轮「第 23 日静默」**；K406 前缀结论**只对 GitHub 成立** |
| **K423** | ★★★ | H3 分片 TP 首纳「一字节码」`kE4M3/kE5M2/kI8`（`gc==0 && !i8x`），列按 `f8_rot` 组边切；W4A8/NVFP4/`i8x` 仍按名拒；`tp_held_bytes` 同步 | 本机 `:1351-1352` 仍 dense/affine only ⇒ 「**字段在、切分路径缺**」 |
| **K424** | ★★★ | TP 求和改 **CPU `wait_done`**（因两 Mac 慢链路双端 GPU Timeout）；改后 832×480×73 热去噪 29.8–29.9 s 同、**逐位同**；`TpEnd` 判据 `!finished\|\|pending()`、入口加 `failed()` 前置拒 | 本机 `:12629` `encode_wait` 是旧模式；`grep wait_done` = 0 ⇒ **P122**；**P97 加强** |
| **K425** | ★★★ | H3 分区拆 pieces 三条记录（共享件只下一份）；66.28 GB×2 / TE 66.73 GB / **两分区 TE 14 个 LFS oid 全同** | 本机记录全无，**且不可照抄**（因 K426） |
| **K426** | ★★ | `model-remove` 改「只删本记录 pin 的 files」+ `record_repo_dir{dir,named}` + `equivalent` 跳同 inode；`local_subdir` 从一层 `parent_path` 改 `record_repo_dir` | 本机 `remove_all`（`:193`）⇒ **FL2VA/Ref2VA 共目录已可触发数据丢失** |
| **K427** | ★★ | `model-quantize` 原地截断写改 tmp+rename；`copy_sidecars` 先 remove；dense 写 `_vpipe_dense` | 本机 `ios::trunc` + `create_hard_link` 并存 ⇒ **重跑同目录必改坏源**（P120） |
| **K428** | ★★ | `partition_of_model_type` 四型 + `minimax-h3-vae` 必须为空 | 本机 `-dit` 落空分区 ⇒ **偏好 fl2va 拿错权重**（P123） |
| **K429** | ★★ | TE 6-bit = **3 字节 4 code**（`w6a8_g16`：K=25,600、`19200×8/25600=6.0`）；`w4a8` 每字节 2 code；三件均带逐层 `comfy_quant` | `fp8::resolve` 会具名拒，但 **TE 入口不走 `fp8::Layout`** |
| **K430** | ★★ | MoE 件 `__metadata__.base_file` / `base_format` / `h3_moe: shared_e8t1` 九键自述 | 本机 `grep base_file` = 0 ⇒ **「配错」是「丢弃」之后的第 2 种静默** |
| **K431** | ★ | **第 11 类容器 PyTorch `.bin`**（34.05 GB）；`DenoMix` 129,846 dl 是可读 int8 ConvRot 件 | 本机只认 safetensors/GGUF；marker 列表拦不住 |

### 印证 / 冲突（本轮）

- **★★★ 冲突①**：第 55 轮「第 23 日静默」**是误报**（K422）。判活必须**三读**（`pushed_at` / `committer.date` / 与 `last_run` 的差）。
- **★★ K301 首次反向**：本轮 `pushed_at`（17:08）**晚于** `updated_at`（01:31）⇒ **不能再用「`updated_at` > `pushed_at`」推断「只有 star 在动」**。
- **★★ 冲突②**：官方前缀**两平台相反**（GitHub `MiniMax-AI` / HF `MiniMaxAI`）。K406 半回退。
- **★★★ 印证并加强 K374**：K424 是第二种「TP 改动不损数值」证据 ⇒ **P97 应先做**。
- **★★ 印证 K391**：K430 的 8 个件全 `blocks.15-34` / 1100 张量 / 无 `blocks.0`（**9 键 vs K391 的 6 键**）。
- **★★ 印证并前移 K388**：TE 位宽栅栏要拆成**两条路径**记（`fp8::Layout` 响亮拒 / `MetalQwenModel` 不拒）。
- **★ 冲突③**：中文社区逐日漂移（知乎 403 / B站 412 / **掘金 200 但无 H3 新内容**）。

### 本轮实验

**无实验，仅知识同步。** 唯一可本地复现候选是 **P120**（quantize 重跑改写源，零下载 ≈10 min），但**会污染输出目录**且本轮需保最小闭环 ⇒ 登记为下一轮首选。K423/K424 的验证需两机。**0 下载 / 0 生成；磁盘 66 GiB。**

### 本轮踩的坑

1. **（最贵）把 `pushed_at` 未变当静默证据，且混用 author / committer 时间**（`commits` 默认按 committer 排序，author 可早 7 h 49 min）。
2. **官方仓前缀在两平台相反** ⇒ 任何 canonical 前缀结论**必须带平台限定词**。
3. **上游这轮多是把错误「变早变准」而非新增能力** ⇒ 逐 hunk 读只找「加了什么」会漏掉「**变严了什么**」。
4. **（复现）`api.github.com/repos/comfyanonymous/ComfyUI` 308 → `repositories/589831718`** ⇒ 统一 `curl -sL`。
5. **（复现）HF 镜像 404 两义**：`MiniMax-AI/MiniMax-H3` 大小写/前缀错；`madebyollin/taehv` 真不存在（只在 GitHub）。**先 `author=`/`search=` 列一遍。**
6. **（新）件内 JSON 自述不能从 README 反推**（`base_format` 的斜杠语义只在件内成立）。


## 每日知识增量（2026-12-03 00:30 · 第 55 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 55 轮（含「复核补充」块）；主报告对应第 **18.65** 节。检索窗口 00:30–01:20（约 45 min），**0 下载 / 0 生成 / 磁盘 0 变更**（可用 66 GiB，>15 GiB 红线）。`WebSearch` 连续第 **16** 轮不可用（本轮未调用），全部走 GitHub API（含 `Accept: application/vnd.github.v3.diff` 取 PR diff）+ `hf-mirror.com` Range 读头（必须 `curl -L`）+ ModelScope + 本机源码树。
> ★ 本轮是**复核型轮次**：前半程写入的 K409–K417 被逐条回读，**K410 有一处断言被实读推翻**（见 K410 更正行），另有 K418–K421 四条实读新知。

### 本轮四条主线

1. **第 10 个量化家族 `convrot_w4a4` 坐实**：sd.cpp #2344 的白名单只有三项，本机 `format_named_()` 只有五项、无此名 ⇒ 按名拒。**首次在真实件中观察到**该 format，且它是 **I8 dtype 的 nibble 打包**（行宽差 2×）。
2. **AMD / NPU 两条平行路线都被实读核对**：`Roland2531` 的 `format = fused_w6a8_rdna4`（**不是** `convrot_w4a4`，纠错）；`AXERA AX8860` 用 `qkv.payload/scale/scale2` 第三种命名 + `adaln_w [96768, 8]` 六路 AdaLN。
3. **「Ref2V 单列一套权重 + 短边 768」被第三方三度确认**：AX8860 有独立 `MiniMax-H3-Ref2V-AX8860/` 目录，README 明写参考图短边缩到 768 ⇒ 社区跑分**不可**与本机 Ref2VA 的 2048 默认对账。
4. **件的形态账本新增两类**：`tela` 的「format 名 ≠ 引擎 CLI 档名」；`ibyteohdear` 的「权重 + diffusers 源码 + `.pyc`」捆绑件（第 5 类不可装载）。

### 逐条新增知识

| 编号 | 等级 | 结论要点 | 对既有结论的影响 |
|---|---|---|---|
| **K409** | ★★★ | `convrot_w4a4` 是 ComfyUI **独立的 format 字符串**（与 `int8_tensorwise`/`asym_w4a8_int8` 并列，且隐含旋转、`group_size = convrot_groupsize`），**不是** `int8_tensorwise + convrot:true` 的别名 | 量化家族账本增至 **10 栏**；本机 `format_named_` 无此项 |
| **K410** | ★★★ | AMD `RDNA4 RX9070` 件证明「同一族在 AMD 走 `w6a8_int8` + `asym_w4a8_int8`，与 N 卡 `nvfp4` 平行」，并给 `cos 0.99982 / relL2 0.0198` 的离线融合判据（消除 35.7× 运行时 LoRA offload 减速） | ⚠️ **format 实读值已更正**（见下）；结论「本机两者都拒」不变，但**都属按名拒** |
| **K411** | ★★★ | 本机 `reference_image_short_edge` 是**分区默认**（FL2VA 768 / Ref2VA 2048），社区移植一律 768 ⇒ 跑分不可直接对账 | 与 K412 配对使用；引用分辨率必须写清哪一层 default |
| **K412** | ★★ | `sublimator/minimax-h3-mlx`（Apple silicon 纯 MLX）给出 M3 Ultra 60-core/256 GB 的 124f 全档横表（49 步 16.9 min → HyperFlow 8 步 3.5 min；1344×768/2048 54 min；峰值 70–88 GB） | 本机 24 GB **结构不可复现**；可借「encoder/transformer 不同时驻留」 |
| **K413** | ★★ | **纠正 K189**：P-H3-Image connector 的 5 tap 是 `{13,19,25,31,36}`，**末位是 36 不是 37**（本机两处源码 + MLX README 三源同值） | 不影响 K189 的四重锁死结论；**末位差 1 = 取到下一层且语义从 FINAL NORMED 变 raw residual** |
| **K414** | ★★ | sd.cpp **#2315 Nucleus-Image** 的 expert-choice 路由用三个现成 ggml op（`argsort_top_k` / `get_rows` / `set_rows`）拼成，「多专家共存」 | 本机这三者 grep = 0 ⇒ MoE 成本从「写 kernel」降到「接线 + 覆盖率报告」（P112） |
| **K415** | ★★ | LightX2V #1780 `feat(offload): reuse shared CPU weights ... with a preload process`（`cpu_weight_store`，重启不重载） | 本机是进程内单次运行 ⇒ **不登记为缺陷**，仅记该路线存在 |
| **K416** | ★★ | `javawock7618/comfy-MiniMax-H3-workflows`（176 likes / 0 dl）把 H3 的 LLM system prompt（= 本机 Context-IR）抽成独立 txt fixture + 17 个 workflow | 本机**能力不缺**，缺的是「把两份 prompt 当独立 artifact 分发」；**社区新交付物 ≠ 本机新能力** |
| **K417** | ★ | 上游第 **23** 日静默；生态侧 4 个独立仓同日有动作（sd.cpp 2 / ComfyUI 5 / LightX2V 4 / HF 镜像 6） | 时效快照；`updated_at` 为纯 star（K301 第 4 例） |
| **K418** | ★★★ | **`convrot_w4a4` 的真实件**：`ariaotp/...Flux2-Klein-9B`，`_quantization_metadata` 96 层全 `convrot_w4a4`（`convrot_groupsize 256 / quant_group_size 64`），`weight` **I8 [4096,2048]** vs BF16 对照 **[4096,4096]** ⇒ nibble 打包；`weight_scale` F32 **按行单标量** | 本机按名拒（fail-loud 正确）；**危险路径**：只看 dtype 会静默读两倍字节 |
| **K419** | ★★★ | **AX8860 把 Ref2V 单列一套 DiT**（`MiniMax-H3-Ref2V-AX8860/`），ref2video 短边 **768**；`block00` 用第三种命名 `qkv.payload/scale/scale2`（`scale` U8[21504,**336**] ⇒ 每 8 字节一块）、`adaln_w` BF16[96768,**8**]（六路×8 列）；`sigma.json` 的 `video_shift 12 / audio_shift 3 / cfg false` 与本机 `denoise.h:237-238` 逐字同值 | **3 源确认「Ref2V 独立权重 + 768」**；本机 AdaLN 七形态**无** 8 列排布 |
| **K420** | ★★ | `sfumato-ai/tela` 是独立 C++20/CUDA 引擎（101★，12-02 仍在推）；**`format` 名 `tela_w4a4_v1` ≠ 引擎 CLI 档名 `w4a8`** | 不可拿 CLI 词对账 `__metadata__.format` |
| **K421** | ★★ | `ibyteohdear/MiniMax-H3-Pruned-LightX8-hybrid-Fused` 自带完整 `diffusers/` 源码 + `__pycache__/*.pyc`（3.11/3.14）⇒ **权重+代码捆绑件** | 「结构不可装载」第 5 类；`unsupported_quant()` marker 列表拦不住 |

### 印证 / 冲突（本轮）

- **★★★ 冲突（K410 自纠）**：第 55 轮前半程写「AMD 件实际 format = `convrot_w4a4`」，**实读为 `fused_w6a8_rdna4`**（DiT）与 `asym_w4a8_int8_g32_awqg16_convrot256_awqfolded`（文本编码器）。结论不变、**失败位改判**（两者都是按名拒）。
- **★★★ 冲突（K413 修 K189）**：P-H3 connector tap 末位 `37 → 36`。
- **★★★ 不冲突是分层（K411）**：两处「default 2048」分属**分区默认**与**工具级默认**。
- **★★ 印证加强（K419 ⇒ K411）**：第三方第二例「Ref2V 独立权重 + 768 短边」，把纪要从 2 源变 3 源。
- **★★ 印证（K414 ⇒ K391/K392）**：MoE 缺口是**算子接线**而非 kernel 缺失。
- **★ 印证 K301**：vpipe `updated_at 12-02T01:31`、`MiniMax-AI/MiniMax-H3` `updated_at 12-02T17:00` 皆为纯 star。

### 本轮实验

**无实验，仅知识同步（0 下载 / 0 生成 / 磁盘 0 变更，可用 66 GiB > 15 GiB 红线）。** 理由：① 全部判决来自「读头 + 读补丁 + 读本机源码」，零下载即得；② K412 的分辨率横表需 70–88 GB 去噪峰值，本机 24 GB 结构不可复现；③ K414 的 MoE 参考需先有 P105 装配位；④ 时间预算留给「两份报告 + 技能双副本 + sync + release」最小闭环。

### 本轮踩的坑

1. **坑⑥（新，最贵）「把作者的宣传语当成件内字段」**：`format` 必须从 `__metadata__` 实读，README 的工艺段落（「ConvRot-256」）不等于声明字符串。
2. **坑⑦（新）「同一 dtype 可以是 W4 也可以是 W8」**：I8 存储的 `convrot_w4a4` 每字节 2 个 nibble，与真 int8 同 dtype，**只有 metadata + 行宽比（`shape[1]*2 == in_features`）分得开**。
3. **坑⑧（复现）Range 读头必须 `curl -L`**：`hf-mirror.com/.../resolve` 会 308 到 `cas-bridge.xethub.hf.co`，Python `urllib` 不跟随即失败（本轮 4 个件全部走 curl）。
4. **坑⑨（复现）`patch-diff.githubusercontent.com` 503**，而 `api.github.com/repos/.../pulls/N` 带 `Accept: application/vnd.github.v3.diff` 200 全文可读 ⇒ 取 PR diff 优先走 API。
5. **坑⑩（新）「复核本身会推翻本槽前半程」**：同一轮内前后两段结论必须**以实读为准**，不能因为「前面已经写了」就沿用。

## 每日知识增量（2026-12-02 06:30 · 第 54 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 54 轮；主报告对应第 **18.64** 节。检索窗口 06:30–06:5x（约 22 min），0 下载 / 0 生成 / 磁盘 66 GiB 可用（>15 GiB 红线）。`WebSearch` 连续第 **14** 轮不可用（本轮未调用），全部走 GitHub API（含 `curl -L` 处理 ComfyUI 的 301）+ `hf-mirror.com` + ModelScope + 本机源码树。
> ★ 本轮**唯一检索口径修正**：**MiniMax 官方仓的 canonical 前缀是 `MiniMax-AI/`，此前各轮写的 `MiniMaxAI/` 全部 404**（K406）——**两轮之内第二例 canonical 前缀修正**（上例 K400 `leejet/`），须固化进检索 SOP。

**核心增量**

1. **AI Pod 的 Duo 仓公开了 31 档「无损」加速候选矩阵**（K403，★★★）：从 baseline 98.42 s 压到 41.40 s（−9.9%），`pixel_audio_exact` **全部 True**、冻结方案 39.14 s、**10 个画幅验收视频的像素/音频/MP4 SHA256 与单机逐位一致**。⇒ **「候选矩阵 + 无损判据 + SHA256 逐位校验」是本机可借的工程方法**，而**本机从未做过 TP 的逐位判据**（P97）。
2. **sd.cpp #2357 给的是「判别判据」而非新权重，且是 H3 家族唯一仍 open 的布局类 PR**（K404，★★★）：2D-conv latent upscaler 的判据是 **`resizer.conv_in.weight` 的维数**（4 维 = 2D / 5 维 = 3D），而**本机自检硬要求 5 维** ⇒ **同族 2D 件会被误判为「不是 H3 latent upscaler」**。登记 P110。
3. **AIPod 的 H3-Image 单仓是「官方不可变布局」的原始自述**（K405，★★）：`model_index.json` 写 `_minimax_h3.partition = "image"` + `pdd_fused_heads`（12,388,808 B，与本机已读件同尺寸）；**`pdd_config.json` 与 K392 件内 pdd 网格逐字同值** ⇒ **pdd 网格是官方固定值，K392 的错在「声明位置」不在「值」**。
4. **MiniMax 官方仓 canonical 前缀修正为 `MiniMax-AI/`**（K406，★★）：`MiniMaxAI/` 三仓 + `orgs/MiniMaxAI/repos` **全部 404**，正确前缀下官方代码线自 11-11 后 21 日零提交。
5. **ComfyUI 同日 6 条 Partner Node 里只有 #18102 一条 H3**（K407，★★）⇒ **H3 在 ComfyUI 侧维持「付费节点单点」判决**，未成簇。
6. **上游第 22 日静默（代码线）**（K408，★）：vpipe `pushed_at` 仍 `11-26T23:20:21Z` / HEAD `41a694a2` / release **v0.1.110**（落后 **31 天**）/ open PR 0 / 14 条 open issue `updated_at` 逐条不变。**本轮不新增上游提案**。

**知识表**

| 编号 | 结论要点 |
|---|---|
| **K403** | ★★★ Duo **31 档无损加速候选矩阵**：98.42 → 41.40 s（`ropev2-staged-f2-g2-h7-cap16`），中段 `native-sage-rope` 41.40 / `native-sage` 42.04 / `native-control` 43.10 / `vae-tiles` 43.20 / `packet-*` 43.6–43.8。**`pixel_audio_exact` 全 True、`warm_samples 3`** ⇒ 是「同输出」加速而非精度换速度。冻结方案 39.14 s（采样 33.70）、最好三次 37.77/33.38、生产热跑 38.23/33.84。⚠️ 冷启 **222.66 s → 补驱动缓存 91.62 s**，另有 **~522 s** 作者不归因不计。**本机不可复现（Jetson Thor 双机 CUDA/NCCL），可借的是方法** |
| **K404** | ★★★ sd.cpp **#2357**（**open 未合**，created 11-14，17 天无更新，+904/−95 / 3 文件）新增 `minimax_h3_latent_upscaler_2d_conv_v1`：**2D conv 主干 + 两个共享时间块，无 attention/SE/大核/refine/pixel-shuffle**。**判别判据**：`resizer.conv_in.weight` **4 维 ⇒ 2D**（嵌在 `resizer.` 下）/**5 维 ⇒ 3D**。两代共用 `h3_latent_upscaler.hpp` + `stage A → bilinear resize → stage B`，逐变体只有网络本体 + stage leaf |
| **K405** | ★★ AIPod H3-Image `model_index.json`：`_class_name MiniMaxH3ImagePipeline`、`_minimax_h3 = {"partition":"image","pdd_fused_heads":"pdd_fused_heads.safetensors","schema_version":1,"tasks":["t2i","edit"]}`、`transformer = MiniMaxH3DiTModel`、`vae = MiniMaxH3ImageVAE`。**`pdd_fused_heads` 12,388,808 B**（与 K304 同尺寸）；**`pdd_config.json` 与 K392 件内 pdd sigmas 逐字同值** ⇒ pdd 网格是官方常量；**用 SGLang `--backend sglang`，不走 diffusers 回退**；另附 6 个 `control/*.tar.gz`（各 ~17.4 MB） |
| **K406** | ★★ **官方 canonical 前缀是 `MiniMax-AI/`**：`MiniMaxAI/MiniMax-H3`、`/MiniMax-H3-Image`、`/MiniMax-H3-Image-PE` **与 `orgs/MiniMaxAI/repos` 全部 404**（org 不存在）。正确前缀下 `MiniMax-H3` pushed **10-28**（12,391★）、`MiniMax-H3-Image` pushed **11-11**、`awesome-minimax-h3-integration` 末提交 **11-12** ⇒ **官方代码线 21 日零提交**，`updated_at` 走到 12-01T21:47（纯 star） |
| **K407** | ★★ ComfyUI 12-01 **6 条合并里只有 #18102 一条 H3**：另 5 条为 #18103 HeyGen 价格徽标、#18090 Bria Upscale、#18098 Tripo 价格徽标、#18096 Viggle Remix、#17461 前端版本告警；另有 1 条核心 #16605（background_removal/BiRefNet，与 H3 无关）⇒ **H3 维持付费节点单点，未成簇** |
| **K408** | ★ 上游第 22 日静默：vpipe star 282 / open 14 / `pushed_at` 仍 11-26 / HEAD `41a694a2` / release v0.1.110（落后 31 天）/ PR 0 / 14 条 open issue `updated_at` 与第 53 轮逐条一致；ModelScope Turbo 仍 31 项 / 26 safetensors 零变化；LightX2V 仍 K386 那批；文档站 404。**本轮不新增上游提案** |

## 每日知识增量（2026-12-02 04:30 · 第 53 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 53 轮；主报告对应第 **18.63** 节。检索窗口 04:30–04:5x（约 20 min），0 下载 / 0 生成 / 磁盘 13 GiB 可用（>15 GiB 红线已回血）。
> ★ 本轮两条**纠正**上轮判决（K396 纠正 K395、K397 纠正第 52 轮「ComfyUI Partner Node H3 无关」）——「上游无 H3 动作」与「某端 H3 无关」都是**需要拉全窗口/全条目**的概括，只取末几条 commit 会漏。

### 本轮三条主线

1. **「上游某时刻之后无 H3 动作」的概括必须拉全窗口内 merged PR，且与同仓历史条目交叉核对**（K396，本轮最贵）：第 52 轮 K395 复述「12-01 14:32 之后」窗口时只列 #2477/#2478/#2479/#2480，漏掉同日 **15:17 的 #2476**——而**第 51 轮 K387 已经记过它**。窗口边界选错 + 只看 commits 列表不查 PR 标题 + 不与上轮已记条目对账，三重遗漏。
2. **「某端 H3 无关」同样需要逐条核**（K397）：第 52 轮称 ComfyUI 12-01 的两条 Partner Nodes「H3 无关」，但其中 **#18102 是 `Fabric H3 node`**——标题里就带 H3。
3. **NVFP4 家族从「1 件」扩到「2 件」，且第 2 件是「单仓收全 H3 家族」的 WanGP 全套**（K398/K399）——判据仍是 K235「源码认、dylib 无 kernel ⇒ 结构可解析、运行判死」，但多一件且换了载体形态（单仓全家族 + 换编码器 4B 档）。

### 逐条新增知识

| 编号 | 增量结论 |
|---|---|
| **K396** | ★★★ **纠正第 52 轮 K395 的窗口遗漏（与第 51 轮 K387 不冲突）**：sd.cpp **#2476**「perf: optimize MiniMax H3 video VAE encoding and decoding」merged **2026-12-01T15:17:24Z**，19 文件 **+1,206/−200**。**第 51 轮 K387 已记其文件结构**（CUDA `swiglu_f16.cu`/`vae_frame_norm.cu`/`vae_pad.cu` + Vulkan 4 shader + `minimax_h3_vae.hpp` +114/−129），但**第 52 轮 K395 复述「12-01 14:32 之后」窗口时只列 #2477–#2480 并称「四条都不碰 H3 VAE」，漏掉了同日 15:17 的 #2476，与 K387 自相矛盾**。本轮补齐：RTX 4090 / 864×480/124f 实测 Encoder norm fusion CUDA **17.08→13.15 s（−23.0%）**、Vulkan **13.65→10.33（−24.3%）**；Decoder FFN CUDA **0.880→0.670 s/chunk（−23.9%）**、Vulkan **0.771→0.666（−13.6%）**。**三算子＝frame-norm / pad / swiglu，与本机 Metal H3 VAE 同方向**，但 kernel 不跨后端（P107 登记不做） |
| **K397** | ★★★ **纠正第 52 轮「ComfyUI Partner Node H3 无关」**：ComfyUI **#18102** `[Partner Nodes] feat(VEED): add Fabric H3 node`，merged **2026-12-01T20:07:09Z**，2 文件，checklist 勾选「Need pricing update + Metronome rate cards」⇒ **H3 进入 ComfyUI 付费（Partner）节点目录**。第 52 轮把 12-01 后两条 Partner Nodes 一并判为「H3 无关」是**判错**——标题里就带 H3 |
| **K398** | ★★ **NVFP4 家族第 2 件**：`DeepBeepMeep/MiniMax-H3:FastH3-Omni-NVFP4-QAD-pruned_rank8_nvfp4.safetensors` = **13,785,188,410 B（12.8 GiB）**，`x-linked-size` 实测，仓 lastModified 12-01T19:44:53Z / 1,790,925 dl。签名 `NVFP4-QAD-pruned_rank8` ⇒ NVFP4(QAD) + rank-8 AdaLN + pruned，与 K234（`pi-H3-NVFP4-GPTQ`）**同族不同件**。**本机：源码 `scan(nvfp4=true)` 在**（`41d2789`/11-12），**已装 dylib `nvfp4_dequant` 命中 0**（K235）⇒ **结构可解析、运行判死**。纪律：新见 NVFP4 件一律先 `strings libvpipe.0.dylib` 核 kernel 名 |
| **K399** | ★★ **`DeepBeepMeep/MiniMax-H3` 是「WanGP 全家桶」单仓**：43 文件，`diffusion-single-file`/`onnx`/`gguf`，收全 H3 家族——FastH3-Omni（bf16 / int8_convrot / NVFP4-QAD）、FL2VA / Ref2VA（bf16 / int8_convrot / pruned / pruned_rank8）、Fun-Control-Union-2.0、**`P-H3-Image-Qwen3-VL-4B/`（4B 编码器，配 config.json + tokenizer）**、**`Qwen3-VL-32B-Instruct/`（layer50 bf16 + int8）**、audio/video VAE。⇒ **换编码器家族新增 4B 档**，结构未知（子目录件，登记待验证） |
| **K400** | ★★ **canonical sd.cpp 仓＝`leejet/stable-diffusion.cpp`**：`api.github.com/repos/comfyorg/stable-diffusion.cpp/commits` 返回 **404 Not Found**；`search/repositories?q=stable-diffusion.cpp` 确认 canonical 为 **`leejet/stable-diffusion.cpp`**（8,174★，pushed 12-01T19:44Z）。此前轮次混用 `comfyorg/` 前缀，引用须固定 `leejet/` |
| **K401** | ★★ **gated 仓出现「全 401」第三档**：`linkqpsfa/minimax-h3-video-extra-weights`（12-01T12:25:12Z）`api/models` 可列 11 文件（`diffusion_models/` 6 件 int8_convrot 合并 DiT + `loras/` 5 件），但 **`README.md` 与所有 `resolve` 一律 401** `Access to model ... is restricted`——与前两个 linkqpsfa 仓（README 200 可读、权重 403）**不同档**。⇒ gated 三档：**README 可读/权重 403 → api 可列/resolve 全拒 → 全 401**。内容指向 NSFW/角色 LoRA + int8 convrot 合并件，**结构不可知，不计入能力矩阵** |
| **K402** | ★ **上游第 21 日静默（代码线）+ 文档站 404**：vpipe `pushed_at` 仍 `2026-11-26T23:20:21Z` / HEAD `41a694a2` / release v0.1.110（落后 31 天）/ open issue 14 逐条 `updated_at` 不变 / open PR 0；**repo `updated_at` 走到 `2026-12-01T12:07:41Z`（纯 star，非代码）**。ModelScope `lightx2v/Minimax-h3-Turbo` 仍 31 项 / 26 safetensors 逐名零变化（LastUpdated 11-24，70,039 dl）；`ModelTC/Minimax-H3-Turbo` 自 08-27 起无提交；**`tgo-app-dev.github.io/vpipe` 文档站 404**（文档只在仓内 `docs/`） |

**本轮实验**：无（0 下载 / 0 生成 / 磁盘 0 变更）。理由：K396 是 sd.cpp **CUDA/Vulkan kernel**，本机 Metal 不可直接移植，且结论来自上游 PR 作者实测表；K398 判运行性只需已有的 `strings` 结论（K235），无需下 12.8 GiB；K401 全 401 结构不可知。**最小闭环优先**。

**本轮踩坑**：① **「上游某时刻后无 H3 动作」的窗口与对账**——只取 commits 末尾几条会漏同窗口 merged 的 H3 PR，且要与上轮已记条目（K387）交叉核对，否则出现**同一轮前后自相矛盾**（K396，本轮最贵）；② **「某端 H3 无关」的逐条核**——标题含 H3 的 Partner Node 被一并判为无关（K397）；③ **仓库前缀漂移**：sd.cpp canonical 是 `leejet/`，`comfyorg/` 已 404（K400）；④ `huggingface.co` 官方域名仍 **HTTP 000**，全部走 `hf-mirror.com`。

**下一步**：新增 **P107**（H3 VAE 三算子内核化对齐，登记不做）/ **P108**（NVFP4 第 2 件字节可读性，登记不下载）/ **P109**（ComfyUI H3 Partner Node 结构，低）。P78（AdaLN 诊断粒度）仍最高。

---

## 每日知识增量（2026-12-02 02:30 · 第 52 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 52 轮；主报告对应第 **18.62** 节。检索窗口 02:30–02:48（18 min），0 下载 / 0 生成 / 磁盘 0 变更。`WebSearch` 连续第 **13** 轮不可用（本轮未调用），全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
>
> ★ 本轮**最贵的结构发现**：「块级覆盖件」是**第 5 种件形态**——结构上只有 `blocks.15-34`，语义上是「替换指定块的 FFN 实现」。本机 `load()` **没有覆盖语义这一层**，而最危险的是**本机也没有「未消费张量」报告**，所以把覆盖件拼进稠密模型会**静默丢弃全部 MoE 权重，一行日志都不会有**。
> ★ 第 7 类失败位（声明封装位置）**拆成 a/b 两个子形态**：`__metadata__` **无 `config` 键** ⇒ `cannot parse`（a，K383）；**有 `config` 键但内层是 pdd 网格** ⇒ `not a minimax_h3 checkpoint (image_model=)`（b，K392）。**同仓三件，两条路径，两种都指向错误原因。**

### 本轮三条主线

1. **块级覆盖件（K391）**：`Winnougan/MiniMax-H3-MoE-Experts` 1100 张量**全在 `blocks.15-34`**，每块 55 键 = `mlp.router`（F32 `[8,5376]`）+ `mlp.shared.*` + `mlp.experts.{0..7}.*`。本机 MLP 只绑 `mlp.fc1/fc2`、全仓 `grep router` = 0、无未消费张量报告 ⇒ 三重断点。
2. **第 7 类失败位的第二个子形态（K392）**：同仓第三件 `image-int4` 的 `__metadata__.config` 存在，内层是 `{"transformer": {"pdd_steps": 6, "pdd_sigmas": [...]}}`，与本机 `minimax-h3-image.h:93-101` 默认网格**逐位相同**。
3. **manifest 不是件（K393）**：`self_contained` 三件「两有一无」、`format` 同工艺两个名字、`clip_w` 一栏既能是数也能是算法名 ⇒ 读伴随 manifest 必须逐件回读 `__metadata__` 校验。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K391** | ★★★ **第 5 种件形态「块级覆盖件」**：16,861,190,232 B / 1100 张量 / 全在 `blocks.15-34`；本机三处断点（维度读不出 / `router`、`shared_expert` grep=0 / 无未消费张量报告）⇒ 拼上去**静默丢弃** | 镜像头 123,664 B + 72 B 载荷 + 本机源码/行号 | 2026-12-01 | 件形态谱系扩为五档；**与 K371（第 5 类失败位「装配范式」）合并为能力缺口 P104/P105** |
| **K392** | ★★★ 第 7 类失败位**子形态 b**：`__metadata__.config` **键存在**但内层是 pdd 推理网格 ⇒ 进 comfy 分支 ⇒ `image_model` 缺失 ⇒ `not a minimax_h3 checkpoint`（`transformer.cc:615-628`） | 镜像头 144,184 B + 本机源码/行号 | 2026-12-01 | **第 7 类从 1 格拆成 a/b 两格**；错误信息第三次指向错误原因 |
| **K393** | ★★ 伴随 manifest 与件内 metadata **三处不同步**：`self_contained` 两有一无、`format` 同工艺两个名、`clip_w` 常数 vs 算法名 | manifest 19,914 B + 三份头 | 2026-12-01 | K382「件属性 vs 仓属性」**错误层级降到 manifest 层** |
| **K394** | ★★ `comfy_quant` U8[72] 载荷 `int8_tensorwise + convrot` **本机读得懂**（`fp8-layout.cc:131` → `kI8`，`transformer.cc:951` 已开） | 72 B 载荷 + 本机源码 | 2026-12-01 | 修正 K384「U8 JSON 一律不读」的过度概括 ⇒ **按键名分世界** |
| **K395** | ★ 上游第 **20** 日静默；sd.cpp 12-01 在 #2463 之后四条（#2477–#2480）**均不碰 H3 布局与 VAE**，#2480 是 DGL 媒体 I/O 统一且改 C API 签名 | GitHub + 镜像 | 2026-12-02 | 时效快照；#2480 属破坏性变更，下轮 pull 到需注意 |

### 本轮实验

**无实验，仅知识同步。** K391 判决零下载即得（一次 123,664 B 头 + 一次 72 B 载荷 ≈ 0.12 MB）；K392 只需 146 B 的 `config` 字符串、K393 只需 19,914 B manifest，均已读到。真验证需 15.7 GiB 下载 + 16 GB 基座，且前置是 P104/P105 实现。

### 坑（本轮）

- **坑①（新，最贵）「拼不进去」与「拼进去被静默丢弃」是两种失败，本机只报前者**：`mlp.experts` / `mlp.router` 必须先判「覆盖件」，**不能靠 `load()` 的成败判断**。
- **坑②（新）同仓三件两条错路**：`cannot parse` 与 `not a minimax_h3 checkpoint` 是同一根因的两种表现，查一个时要互相看另一个。
- **坑③（新）`self_contained` 有两个来源**：manifest 的 `True` 与件内的 `"true"`（全小写字符串）不是一回事，引用时必须指明。
- **坑④（新）`clip_w` 既可是数也可是算法名**：`stod()` 会在 1/3 件上抛异常或静默 0。
- **坑⑤（复现）`hf-mirror.com` 的 302/307 混合**：权重件首跳 302、`manifest.json` 首跳 307，体积必须读 `x-linked-size` 而非 `content-length`。

---

## 每日知识增量（2026-12-02 00:30 · 第 51 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 51 轮；主报告对应第 **18.51** 节。检索窗口 00:30–01:06（36 min），0 下载 / 0 生成 / 磁盘 0 变更（可用 68 GiB，>15 GiB 红线）。`WebSearch` 连续第 **12** 轮 `Authentication required`（一次即弃），全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
>
> ★ 本轮**最贵的方法学发现**：「双前缀」是**件属性**不是仓属性。同一仓（`sfumato-ai/MiniMax-H3-INT4`）11-29 只有一件、12-01 一天扩成三件，**ref2va 双前缀 / fl2va 与 image 全裸**。若把前缀结论按仓缓存，下次读 fl2va 会判「缺 332 张非块键」而整体失配，且失配报告指向错误原因。
> ★ 失败位由 6 类扩到 **7 类**，且新的一类**在最前面**：声明封装位置（K383）。完整顺序：**封装位置 → 完整性（`blocks.0`）→ 前缀分布 → 键名 → dtype → 位宽 → 语义/机制**。

### 本轮三条主线

1. **Tela 仓一夜三件，前缀与 `format` 都逐件不同**：`ref2va` 11,773,628,456 / `fl2va` 11,776,375,210 / `image` 11,785,306,586 B；`format` 有 `tela_w4a4_v1` 与 `h3_svdquant_w4a4_v1` 两种写法（同一算法、同一作者、同一天）⇒ `format` 是自由文本，连判据资格都没有。
2. **声明封装位置是第 7 类失败位，且比前六类都早**：三件 `__metadata__` 有 `format`/`group_size`/`hadamard` 但**无 `config`**，本机因此去读 `config.json`，把 safetensors 二进制当 JSON 解析 ⇒ `cannot parse`。
3. **sd.cpp 用 `frame_index` 把「参考」与「引导」拼进同一布局**，而本机 `build_ref2va_packed_sequence` 的**签名里就没有 guides 参数** ⇒ 差的是布局能力不是配置项。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K382** | ★★★ Tela 仓 11-29 一件 → 12-01 三件；**前缀逐件不同**（ref2va 双前缀 1000+332 / fl2va 全裸 1300 / image 全裸 1350）；`format` 同仓两种字符串 | `commits/main` + `manifest.json` + 三次 Range 读头 | 2026-12-01 | **K362 的「双前缀」降级为件属性**；纪律：前缀/键名结论必须带件名与日期 |
| **K383** | ★★★ 失败位第 **7** 类「声明封装位置」：`__metadata__` 无 `config` ⇒ `is_component` false ⇒ 读 `config.json` ⇒ 把二进制当 JSON ⇒ `cannot parse` | 本机源码 + 行号 | 本地 `d72c22f` | **比 K377 更早一层**；判据表在最前加一格 |
| **K384** | ★★★ `comfy_attention.config U8[37]` 是 JSON（`[{"attention": "comfy_kitchen_int8"}]`）；本机 0 命中 | Range 读 37 B + 本机 grep | 2026-12-01 | **「U8 ⇒ 量化码」不成立**；同 dtype 异语义，比 K363 的 dtype 断层更难看出 |
| **K385** | ★★★ sd.cpp `frame_index` 让 Ref2VA 与 guides 共存；本机 `build_ref2va_packed_sequence` 签名无 guides 参数 | PR #2463 + 本机 docs/源码 | 2026-12-01 | 与 18.56「AddGuide 本机早有」互补：guide 早有，**guide×reference 同请求没有**（P101） |
| **K386** | ★★ LightX2V 一天 4 提交把 **H3-Image 升一等公民**（8×L40S / 有损输出 / H3 序列并行）；本机 H3-Image 早已完整 | LightX2V commits + PR | 2026-12-01 | 「社区新代码 = 本机早有一等公民」**第 5 例** |
| **K387** | ★★ sd.cpp #2476 把 VAE 的 frame-norm / pad / swiglu **内核化**（CUDA `swiglu_f16.cu` + Vulkan 4 shader + `tiling.cpp`） | commit files + 本机 VAE 源码 | 2026-12-01 | 与本机 Metal 同三算子专用入口**同向**：瓶颈在 tile 重叠 |
| **K388** | ★★ 6-bit 栅栏第 **2** 例在**文本编码器**：`ansteinhuynh/…-Quants` 六档；本机 TE 只认 `{4,8}`，且注释自曝「8-bit 按 4-bit 解码返回**垃圾而非失败**」 | 镜像 blobs + README + 本机 TE | 2026-12-01 | 位宽栅栏**三处三个集合**：DiT `{4,8}` / TE `{4,8}` / LLM `{2,4,5,6,8}` |
| **K389** | ★ `AXERA-TECH/MiniMax-H3-AX8860` = 第 4 种件形态「引擎导出（全 axmodel）」；`unsupported_quant()` marker 列表**无 `axmodel`** | 镜像 blobs + README | 2026-12-01 | 闸的语义漏一类（P103，一行常量） |
| **K390** | ★ 上游第 **19** 日静默：star 282 / HEAD `41a694a2` / release v0.1.110 **落后 31 天** / PR 0 / issue 逐条不变；官方三仓零提交 | GitHub + 镜像 API | 2026-12-02 | 时效快照 |

### 本轮实验

**无实验，仅知识同步。** K382/K383/K384 判决零下载即得（三次 Range + 37 B + 19.9 KB manifest ≈ 0.4 MB）；K385 需 CUDA 构建；K388 最小 16.48 GB 且前置（P98 6-bit 解码）未做。

### 坑（本轮）

- **坑①** 「双前缀」是件属性不是仓属性（同仓三件两种写法，隔 2 天）。
- **坑②** 见 `cannot parse *.safetensors` 先查 `__metadata__` 有没有 `config`，别先怀疑文件损坏。
- **坑③** `U8` 一维小张量（shape `[<64]`）可能是 JSON，不是码本。
- **坑④** 同仓「一天内多次提交」会让按仓缓存全线失效 ⇒ 必须每次重读 `commits/main`。

## 每日知识增量（2026-12-01 06:30 · 第 50 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 50 轮；主报告对应第 **18.60** 节。检索窗口 06:30–06:5x，0 下载 / 0 生成 / 磁盘 0 变更（可用 37 GiB，>15 GiB 红线）。`WebSearch` 连续第 **11** 轮 `Authentication required`，全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
>
> ★ 本轮**最贵的方法学发现**：「架构合规 + 键名合规」**不足以**判可读。6-bit 件的 config 与原生逐字段相同、`blocks.0` 在、键名与 Comfy-Org 件同族——唯一不合规的是 `bits`，而 `(bits==8)?8:4` 会把它悄悄归成 4。⇒ **任何 MLX/affine 件必先算 `bits = codes_cols*32/(scales_cols*group)`**，且**别信 `quant_config.json`**（本机读侧 0 命中）。
> ★ 失败位由 5 类扩到 **6 类**：装配范式（K371）/ 值编码位宽（K377）。前者「文件里有没有 `blocks.0`」，后者「`bits` 是否在 `{4,8}`」——**先判完整性，再判位宽**。

### 本轮三条主线

1. **6-bit 打包件首次出现**：`Mrbizarro/minimax-h3-small-pack` 把 FL2VA DiT 压到 16.69 GB（MLX affine 6-bit g64 + AdaLN 8-bit），配 16.03 GB 的 Q4 文本编码器与 459 MB 的 Gemma-4 适配器，全仓 33.19 GB。本机 `{4,8}` 三处钉死，读不了。
2. **换编码器第三次方言不兼容**：TE-PK / Phosphene 都是 `R [19200,5120] + donor_mean + target_mean + scale` 四张量 + 可选 rank-32 TE LoRA；本机 connector 要六张量（含两张 `std` 与 `sink_embedding`）。
3. **可变时钟从「一个 LoRA」变成「四层机制」**：hold map + band 裁剪 + 两遍切分 + 块级重入，本机只有「整步 σ 回调」，`refine_start_sigma` 不能顶替。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K377** | ★★★ H3 首个 **6-bit MLX affine g64** 打包件；本机 `{4,8}` 直接拒，退化后 `U32` 在 `to_bf16_` 报空 ⇒ 加载整体失败 | HF 镜像 blobs + Range 读头 | 2026-11-30 | **失败位新增第 6 类「值编码位宽」** |
| **K378** | ★★★ `{4,8}` 是 `linear_` / `i8_linear_` / `model-quantize-stage` 三处共同钉死；LLM 侧读 5/6-bit 是**另一族** | 本机源码 + 行号 | 本地 `d72c22f` | 能力判定必须落到「哪族哪个加载器」；仓库级 grep 假阳 |
| **K379** | ★★ 单文件三合一：`R` + rank-32 TE LoRA + 20 KB Token-0 sink；`R [19200,5120]` 与 TE-PK 同形 ⇒ 同一方言 | Range 读头（header 660 张量） | 2026-11-30 | **connector 六 vs 四张量不对应第 3 次**（K237/K299 之后） |
| **K380** | ★★ 可变时钟 Stage-2：`keep_fine_bands=3` + 两遍 `handoff_sigma=0.65` + RYS 阻尼中块环（α=0.20）+ 4 个 r16 LoRA + 8 条被证伪假设 | HF README + 两份 docs | 2026-11-30 | **K367 再加一层**：连两遍/环的容器都没有；`refine_start_sigma` ≠ 块级重入 |
| **K381** | ★ 上游第 **18** 日静默；LightX2V / sd.cpp 各有新提交但**均非 H3** | GitHub API ×3 + ModelScope | 2026-12-01 | 时效快照 |

## 每日知识增量（2026-12-01 04:30 · 第 49 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 49 轮；主报告对应第 **18.59** 节。检索窗口 04:30–04:41（约 11 min，04:30 槽准时触发），0 下载 / 0 生成 / 磁盘占用 0（可用 37 GiB，>15 GiB 红线）。`WebSearch` 连续第 10 轮 `Authentication required`，全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
> ★ 本轮**最贵的方法学发现**：看到 `comfy_quant` 就以为「第 10 个量化族、本机判据不认」——实际它就是**本机已认的** `int8_tensorwise + convrot + g256`，真正拦路的是**文件只含 blocks 15–34**。⇒ 判据顺序改为 **完整性 → 前缀分布 → 键名 → dtype → 量化声明**；首查判据＝**文件里有没有 `blocks.0`**（无 ⇒ 覆盖件，需 Apply 语义；有 ⇒ 整体件，本机路径）。
> ★ 与第 48 轮**互补**：Tela（整体件）怕「取子树取漏」会**静默只读 25%**；MoE experts（覆盖件）本机**在第一个缺失块就 `fail("not in the checkpoint")`** —— 两类风险必须分开建判据。

| 编号 | 增量结论 |
|---|---|
| **K370** | ★★★ **H3 首个稀疏 MoE FFN 改造，只换 20/50 块**：`Agnes-AI/Agnes-Video-H3-MoE`（11-20，2,920 dl / 8 like）把 FL2VA **blocks 15–34** 换成 token 级稀疏 MoE——1 常开共享专家（3,072）+ 8 私有专家 top-1（各 6,144），活跃 **9,216 vs 稠密 14,336（−35.7%）**；路由 `F.normalize(x) @ router.T` → **argmax（无 softmax 权重 / 无 capacity / 无负载均衡）**；作者自报活跃 31.472B vs 33.123B 且**声明非 benchmark**。文件侧 1100 张量 / header 123,664 B / 总 **16,861,190,248 B** / 20 块 × **843,053,328** 等长；每块 55 = 8×6（`fc1 I8 [12288,5376]` + `weight_scale F32 [12288,1]` + `comfy_quant U8[72]` + `fc2 I8 [5376,6144]` + 二者 scale/cq）+ 共享 6 + **`router F32 [8,5376]`** |
| **K371** | ★★★ **本机判决＝装配范式不对，且缺键 fail-loud**：`model-catalog.cc:2412-2425` 定性 **"33B dense SINGLE-STREAM"**；`minimax-h3/` 下 `grep experts` = **0**（`mlp.experts` 5 命中全在 qwen3/drama3/quantize）；缺键 → **`fail("not in the checkpoint")`（`:1350`）** ⇒ **失败位第 5 类「装配范式」**。语义坑：`fc1 [12288,5376]` = 2×6144（fused gate\|up）、**`router.weight` 是 F32 孤岛**（量化件 dtype 断层＝功能位）。三缺口：逐 token 分支 / 局部覆盖 / 17 GB 专家记账。⚠️ 改 15–34 块 FFN 的 LoRA（含 Turbo）**在这 20 块上静默失效** |
| **K372** | ★★ **QuantFunc 补发 Pika Flex 双适配器**：`flex_fl2av_adapter-qf-bf16` 1,956,183,544 + `flex_ref2av_adapter-qf-bf16` 1,956,183,552（comfyui_bf16 档量级，**远离** LightX2V 1,383,677,808/1,543,291,302），4 个 int4 主件字节不变 ⇒ 社区配「SVDQuant int4 + Flex 6 步」；本机从未叠测（P95，前置 K293 未过） |
| **K373** | ★★ **TriPRISM 一次烘入三路合并 + rank-8 AdaLN 曲线折叠（`canonical_t1`）+ TurboFusion 8 步 + Realism 1.5**：bf16 40.31 GB（FP32 rank-8 AdaLN）/ int8 21.06 / w6a8_g32 16.07（2.289%）/ w4a8_mixed 12.63（7.315%）/ **h3tiny17b 17.17（42 块，删 [6,7,8,9,10,11,13,15]，0.914%）**。删块集与 **K155** 逐块一致 ⇒ 可升格为社区共识值；`canonical_t1` 与本机 `Config::curve_grid`（pruned 要求 `time_dim==8 && curve_grid>=2`）同族**不同折叠基** |
| **K374** | ★★ **Thor 双机首次给出逐位一致**：`manateelazycat/MiniMax-H3-Duo-AIPod`（1,974 dl）两台 Jetson AGX Thor / 4×25 Gbps 光口 / 序列并行，832×480×56f×20 步 = **39.14 s（采样 33.70 s）**，冷启 222.66→91.62 s（补 ~7 MB 驱动缓存）；**10 个验收视频像素/音频/MP4 SHA256 与单机完全一致**，全新双机进程复测仍一致 ⇒ 序列并行逐位无损。**本机 TP 从未做此检查（P97）** |
| **K375** | ★ 社区批次：`brurpo/DaSiWa-MiniMax-H3-Hybrid`（13,867 dl）新增 **20,967,642,441 B** 全量蒸馏档 ×2；`Myii/MiniMax-H3-Ref2VA-42GB` 纯搬运（含 **Qwen3VL NVFP4-AWQ 15.69 GB** + SOL VAE int8 1.99 GB）；其余空壳 ⇒ 无新能力 |
| **K376** | ★ **上游第 17 日静默逐字段零变化**：star 280 / fork 28 / 38,535 KB / open 14 / `pushed_at 11-26T23:20:21Z` / `updated_at 11-30T16:50:54Z` / HEAD `41a694a2` / release v0.1.110（**落后 30 天**）/ PR 0；14 条 issue `updated_at` 逐条不变（#59 仍 11-16 且 0 评论）。LightX2V H3 线仍 `81ad1560`、relayvsr 仍 7 条（`8bbaabde`）、sd.cpp 无新 H3 提交（`a1e13e29`）；Turbo 26 sf 逐名不变 / Fusion 40 文件 / QuantFunc 4 主件字节不变 |

**印证 / 冲突（第 49 轮）**
- **★★★ 反向印证（与 Tela 互补）**：整体件怕「取子树取漏」（静默 25%），覆盖件怕「当整体件打开」（本机 fail-loud）。首查 `blocks.0` 即可分流。
- **★★ 冲突①（限定 K294）**：K294 的 AdaLN 折叠基结论只对原 int4 主件成立，新增 `flex_*_adapter` **未验证是否沿用** ⇒ 引用必须带件名。
- **★★ 冲突②（两个 12.6 GB 是不同件）**：TriPRISM `w4a8_mixed` **12,628,159,000 B** vs Kijai `…pruned_w4a8_mixed` **11,770,657,048 B**（差 0.86 GB，前者多「三路合并 + TurboFusion」）⇒ W4A8 体积必须带文件名（18.58 冲突②同族，第 2 例）。
- **★ 印证 K155**：删块集 `[6,7,8,9,10,11,13,15]` 跨作者复见。
- **★ 补全 K363**：「量化件里找不该出现的 dtype」比找键名更早命中（本轮是 `router.weight` F32）。
- **★ 三连判决第 4 类**：K350 文档级 / K356 源码级 / K364 catalog 级之后，本轮是「**本机根本没有这条范式**」⇒ 能力表新增「有范式但缺装配位」。
- **不冲突（正交）**：MoE × H3-Tiny × Turbo × 量化 × latent-upscale/refine 五者可叠；但 MoE 与「改 15–34 块 FFN 的 LoRA」**互斥**。

**本轮实验（第 49 轮）**：**无，仅知识同步（0 下载 / 0 生成 / 磁盘 0）**。① K370/K371 是读 header 即得的判决（12 KB header + 72 B `comfy_quant`），真跑需先实现 Apply 语义（P94）；② K372 前置 SVDQuant 判据未过；③ K373 唯一本机可能开的 `h3tiny17b` 需 17 GB 下载，超预算（P96）；④ 时间：检索 11 min，优先保证报告 + 技能双副本 + sync + release 闭环。

**坑（第 49 轮）**
- **坑①（新，最贵）「量化族」先验会把「装配范式」误当「判据问题」**：`comfy_quant` 就是本机已认的 int8 ConvRot；拦路的是「只含 15–34 块」。
- **坑②（新）`urllib` 读 hf-mirror 吃 308**（`resolve/main` 与 `api/models` 均如此）；与第 48 轮「307 = 大小写」并列第 2 种重定向假信号。
- **坑③（新）safetensors data base = `8 + header_len`，不是 8**：按 `8 + offset` 读 `comfy_quant` 得到 72 B 随机二进制（差点写成「第 10 族用二进制码本」）；改成 `123,672 + offset` 立刻读出 JSON。**这是 P43（`safetensors-peek.py`）第 7 条该建的理由**。
- **坑④（新）「F32 孤岛」是语义信号不是噪声**（路由表）。
- **坑⑤（复现）`WebSearch` 连续第 10 轮不可用**，YouTube/Reddit 不可达 ⇒ 本轮社区实测证据为空，K373/K374 性能数字均作者自报，按「待复现」记。

**下一步（第 49 轮）**：P78（AdaLN 诊断粒度）仍最高；**P97（本机 TP bit-exact，零下载）是本轮最便宜可执行项**；P90（RelayVSR 2× 1080p）/ P96（42 块件）次之；P94/P95 登记不做。

## 每日知识增量（2026-12-01 02:30 · 第 48 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 48 轮；主报告对应第 **18.58** 节。检索窗口 02:30–02:58（约 28 min，02:30 槽准时触发），0 下载 / 0 生成 / 磁盘占用 0（可用 36 GiB，>15 GiB 红线）。`WebSearch` 连续第 9 轮 `Authentication required`，全部走 GitHub API + `hf-mirror.com` + ModelScope + 本机源码树。
> ★ 本轮**最贵的方法学发现**：前 8 个量化族都是**单一前缀**，Tela 第一次出现「双前缀」（`blocks.N.*` + `model.diffusion_model.*`）⇒ **读任何量化件，第一步统计前缀分布，第二步才取子树**；`lora_down`/`lora_up` 在量化件里可能是**量化组成件**（靠 metadata `rank`+`hadamard` 判，不靠键名）。

| 编号 | 增量结论 |
|---|---|
| **K362** | ★★★ 第 9 个量化家族 Tela（Sfumato）W4A4，**首个单文件双前缀**：11,773,628,456 B / 1332 tensors / header 146,368 B；`__metadata__` = `format=tela_w4a4_v1` + `group_size=256` + `hadamard=walsh` + `rank=32` + `smooth_alpha=0.5` + `self_contained=true`；`blocks.N.*` **1000 张量**（200 线性 × `q_weight` U8 / `w_scale` F16 / `smooth_scale` BF16 / `lora_down`+`lora_up`）+ `model.diffusion_model.*` **332 张量** ⇒ 按子树取键的 loader **静默只读 25%**。本机三处掉判据层（双前缀 / 三键名 / format 白名单） |
| **K363** | ★★★ Tela 的 `lora_*` 是 **HSVDQuant r=32 量化误差补偿，不是 LoRA 槽**（200 模块全带）：丢弃⇒静默偏差，当用户 LoRA 再乘⇒双重计数；判据＝量化件 + metadata `rank`+`hadamard`。另 `adaln_proj.weight` BF16 / `.bias` **F16** = 第 43 轮「AdaLN dtype 不配对」拒载位第 2 例 |
| **K364** | ★★★ RelayVSR 原生 2× 本机 **11-20 就已一等公民**：`docs/RELAYVSR.md` 505 行 + catalog 独立记录 `Comfy-Org/RelayVSR-x2` + stage `scale` 键 ⇒ **推翻 18.3「倍率硬编码 4×」**；三处结构差异（pixel-unshuffle 8 / stride 2 / 2× bicubic）；**精度 0.58–0.83% vs 发布版 1.02–1.31%，vpipe 更接近 fp32**；社区同款 11-20 发布却 0 dl |
| **K365** | ★★ 成本随**输出**非倍数：同输出 2×≈4×（2×从1080p ≈ 4×从540p 都出 4K，均 ≈0.14 s/帧），同输入 2× 约 1/4；4K 要 **32 GB** Mac、16 GB 仅 320×180/378×252；上游 H100 243 帧 5.348 s = **45.44 FPS**。⚠️ 本机 P29 的 1664×960 0.13 s/帧不能与上游 960×540 直接比（像素 3.1×） |
| **K366** | ★★ 社区多阶生成式超分（像素 ×1.5 + **denoise 0.65**）与本机 `init_latent` + `refine_start_sigma`（latent 重注噪 + σ，(0,1]，默认 3 步 0.909375/0.857/0.667）+ `refine_shift` 6 **不可直接换算**（σ 与 denoise 非线性，0.35 只是猜值）；模板自带「标题≠widget」两处 |
| **K367** | ★★ 可变时钟 hold map = 「**字节可读、语义不可跑**」第 2 例：per-latent span 驱动 temporal RoPE（5/3 单位/真实帧、17k+5 帧、4× 慢动作 = span 1.67）；本机 `hold_map`/`motion_clock` **全树 0** ⇒ 出片正常但 LoRA 不生效（补全 K224） |
| **K368** | ★★ sd.cpp AV continuation = 第三种尾接续（**`denoise_mask` 钉住 + 逐 stream 切片**），#2440 **merged 11-29** 纯 DGL 脚本（取代 #2414 CLI 版）；本机 `denoise_mask`/`mask_input` grep 0；⚠️ 仅过 `--check`，端到端 DiT segment 42/54 OOM 且上游 dgl 同样复现 ⇒ **PR merged ≠ 能出片** |
| **K369** | ★ 上游第 16 日静默逐字段零变化；**LightX2V「最新仍 `83a424a`」被证伪**（H3 实到 `81ad1560` / 11-27 #1764），relayvsr `8ef28213` #1658 = support 2x；Turbo 26 safetensors 零增量、Fusion 仍 40 文件（「48 项」是 ModelScope 递归口径） |

**下一步**：**P90（RelayVSR 2× 1080p 档本机实测，零下载）是本轮最值钱的可执行项**；P91（denoise↔σ 映射，需 1 次下载）；P92（Tela 判据）/ P93（hold map 入口）登记为主观不做；P78（AdaLN 诊断粒度）仍最高。

---

## 每日知识增量（2026-12-01 01:34 · 第 47 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 47 轮；主报告对应第 **18.57** 节。检索窗口 01:34–01:52（约 18 min，00:30 主跑槽延迟触发），0 下载 / 0 生成 / 磁盘 37 GiB（>15 GiB 红线）。
> ★ 本轮**去重纪律再升级**：同一个「FreeVideo/OpenVDN」此前只从权重格式角度记过（K226），差点整轮跳过——去重要按**角度/层面**而非关键词；且「本机早有」必须 grep 到 `generative-models/`（本轮 101 文件命中，核心全在 `generative-models/minimax-h3/vdn-*`，`stages/` 里只有 catalog 注释）。

| 编号 | 增量结论 |
|---|---|
| **K356** | ★★★ VDN-H3 不是 LoRA 而是「第二通路 + softmax 窗口化」，本机 vpipe 早一等公民支持（catalog 两条 stage-b/dmd + 12 源码 + 7 单测，`model_type=minimax-h3-vdn`，经 `linear_branch` 键接线）；社区 FreeVideo（5506★/v0.6.19）才刚包装成 8GB 卡引擎。第 2 次「社媒新词=本机早有」，证据升到源码级 |
| **K357** | ★★★ 本机 VDN「拒载无默认值」：delta_rule 只认 vdn_solve / bridge=none / anchor_frames=both 三枚举错读都产出看似正常视频，故拒载；vdn-linear-features 4 静默坑；正面解释 K226 悬案（本机走更严格 VDN 原生路径） |
| **K358** | ★★★ FreeVideo Adaptive Execution Planner＝加速第 5 支「运行时资源放置」：每请求重算 50 block 三处驻留 + 精度/后端/VAE 放置，432.5MB/block、44 上限、5 种 attention 后端探测、预测快≥2% 才替换；本机无对应层，与前四支加速轴全正交 |
| **K359** | ★★★ M5 24GB 官方实测：1344×768/10s≈42min、960×544/10s≈22min、512×512/1.6s≈3min（Metal+MLX fused+ConvRot int8+M5 Metal 4 tensor units）；与本机 768p/124f=29m34s 同芯片不同引擎，只定性对照 |
| **K360** | ★★ FreeVideo agent/MCP（`freevideo_*` tools + agent skill）+ 视频自带工作流（拖回 ComfyUI 恢复 prompt/seed）+ 四档质量，与本机 P39/TAE 预览/output_url 元数据纪律镜像 |
| **K361** | ★ 上游第 15 日静默逐字段零变化（star 280 / HEAD `41a694a2` / release v0.1.110 落后 30 天），上游 7 仓全静默 |

**下一步**：新增 **P88**（VDN-H3 本机 M5 Pro 零下载实跑，高优先，stage/单测齐备）/ **P89**（资源规划器移植，低）；P78 仍最高。

---

## 每日知识增量（2026-12-01 01:27 · 第 46 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 46 轮；主报告对应第 **18.56** 节。检索窗口 01:27–01:42（约 15 min，06:30 槽延迟触发），0 下载 / 0 生成 / 磁盘 37 GiB（已回血，>15 GiB 红线）。
> ★ 本轮的**方向反转判决**：去重只 grep 报告会漏掉「本机 docs/源码早有」的能力，护栏须同时扫 `docs/` + `stages/`。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K350** | ★★★ 社媒「AddGuide 剧情锚点」被本机判决为 vpipe 原生早有：`docs/MINIMAX-H3.md:1860-1879` 完整 FL2VA GUIDE（iport 12 `guide_latent` / iport 13 `guide_audio_latent`，`generate-video-stage.cc:701/716` 实装），原文「ComfyUI's MiniMaxH3AddGuide places its guides the same way」 | 本机源码 + 微信公众号 AIKSK + dev.to + HF 镜像 API | 2026-12-01 | **方向反转**：不是社区新能力，是 ComfyUI 跟随 vpipe；新增去重纪律——本机 docs/stages 必查 |
| **K351** | ★★★ 清偿知识负债：M4 Pro GUIDE 三臂实测（int8 FL2VA + 6 步 Turbo @640×352，39f→39f）保留 latent rel-L2 0.088/重做 30.1 dB/join 23.2 dB/PCM 0.857 vs re-encode 0.246/30.6/23.3/0.658 vs 无 guide 0.898/11.4/11.0/0.206；普通帧步 20–21 dB | `docs/MINIMAX-H3.md:1881-1900` | 2026-12-01 | 与 K198 同族（本机文档已实测≠实验室已吸收）；音轨是保留 latent 独有收益，须双口径 |
| **K352** | ★★ GUIDE 时间对齐：tail 起点须 3 的倍数（5/3 latent/frame）⇒ 73/124/175 帧精确、39 帧差 1/3 latent（8 ms）；`load-audio` ALAC 4096-sample packet 早 68 ms | 同上 | 2026-12-01 | 直接命中实验室 17n+5 规约：124 对齐、39 不对齐 |
| **K353** | ★★ Motion Lab＝V2V 时间轴重绘（找高速动作→hold map 撑开→V2V 重绘→恢复），Q/d_max/bridge/0.7 参数，不接 PDD（两套调度互斥）；高清靠 3D Latent 尾段精修 0.125/0.25/0.375；两图 87/80 节点、sampler res_multistep | AIKSK 公众号 + dev.to 图读 | 2026-12-01 | 加速/修复路线图谱新增「时间轴重绘」第四支，与采样器/量化/token 剪枝正交；本机 motion_lab grep=0 |
| **K354** | ★ b25-49 社区解释＝移植 ref2va 第 X–49 块 adaln_proj、块数不变，与 K282 同构；W4A8 12,540,858,008 B/1132 tensors/group 16，W6A8 需 sm_80+ | GitCode 博客 ×2 | 2026-11 | 印证 K282（第 2 次）；1132 tensors 与 QuantFunc int4 2608 tensors 是不同族 |
| **K355** | ★ 上游第 14 日静默逐字段零变化：star 280/fork 28/38535 KB/open 14/HEAD 41a694a2/pushed 11-26T23:20；release v0.1.110 落后 30 天 | GitHub API ×4 | 2026-12-01 | 时效快照复查，与第 45 轮一致 |

**本轮实验**：无生成实验；有零下载源码级判决（读本机 docs + 源码 iport 定义 + 4 次去重 grep，若干分钟 / 0 磁盘）。新增 **P86**（M5 Pro GUIDE 三臂复现，零下载高优先）/ **P87**（Motion Lab 可行性，低）。

- **P86（新，★★★ 高，零下载）「M5 Pro GUIDE 三臂复现 + 39 帧对齐验证」**：本机 `generate-video` iport 12/13 已实装（K350），文档已有 M4 Pro 实测（K351）但本机 M5 Pro 从未跑。用 39f→39f（17n+5，22f redo）同 prompt 同 seed 跑三臂（保留 latent / 尾重编码 / 无 guide），复现 rel-L2 0.088、30.1 dB、PCM 0.857 三口径，双口径锐度；**同时验证 K352 的「39 帧差 1/3 latent（8 ms）」对齐代价**——改用 73 帧（3 倍数对齐）作对照臂。锚点：autotune:false 三处，先跑漂移基线。
- **P87（新，★ 低，登记不做）「Motion Lab hold map 本机可行性」**：本机 `motion_lab` grep=0，无 V2V 时间轴重绘 stage；AIKSK 的 Q/d_max/bridge/0.7 是 ComfyUI 节点参数。若未来要做，需先写「hold map 生成 + latent 时间轴撑开 + V2V 重绘」新 stage，工作量≈一个新后处理家族；当前只登记为加速/修复路线图谱的第四支。
- **纪律新增（去重护栏升级）**：`AddGuide` 在全部报告与技能参考 0 命中，但在本机 `docs/MINIMAX-H3.md` 1 命中、`generate-video-stage.cc` 有 iport 实装 ⇒ **每轮去重启必须同时 grep 本机 `docs/` + `stages/` 源码**，不能只查报告「有没有写过」。

## 每日知识增量（2026-12-01 01:23 · 第 45 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 45 轮；主报告对应第 **18.55** 节。检索窗口 01:18–01:23（约 5 min，04:30 槽延迟触发），0 下载 / 0 生成 / 磁盘 0。

| 编号 | 知识 | 来源/日期 | 对既有结论的影响 |
|---|---|---|---|
| **K344 ★★★** | **Fizgig（824★/91 fork/Apache-2.0）＝ LoRA「后处理/诊断」工具链，本机此前空白**：Repair（逐 block slider 修 broken LoRA，另存 safetensors）/ Extract（降 rank，9.0.6 Identity mode 身份块保 4× rank）/ Profiler（逐块 identity/style/detail 彩色报告）/ Studio（并排预览 + donor blending + baked save）。⚠️ README 未指明所修缺陷类型（shape/dtype/rank）⇒ 不可等同本机「拒载位」修复 | `github.com/shootthesound/Fizgig` + README 全文，pushed 11-30 | **互补而非同一问题**：本机判结构合法性，Fizgig 修数值强度 ⇒ 判据链从「读头判定」扩到「读后调权」；新增工具形态登记 |
| **K345 ★★★** | **本机 `lcm→dmd` 判据三方闭环（最高价值）**：Fizgig 9.7.3「H3 Image renders with LCM by default…much cleaner skin/hands/faces than Euler」+ 本机 `diffusion-sampler-select-stage.cc:30` `if (m=="dmd_student"\|\|"turbo"\|\|"lcm") return "dmd"`（`:43` 注 ComfyUI lcm same step） | Fizgig README + 本机源码 + HF `Comfy-Org/MiniMax-H3-Image/discussions/5` | **三方独立印证**（本机量化 + 社区 + 第三方产品）：把第 4 轮 P18 `dmd` −12.82% 从单层抬为三层；⚠️ 换采样器=换轨迹（SSIM 0.44），94× 地板不变 |
| **K346 ★★** | **Fizgig 9.7.5 pruned bf16/fp8→int8 加载时转换**（训练侧动态转换，绕开训练工具链拒载，**≠ 本机 vpipe 运行时可加载**）；9.8.3 Frankenstein 混 H3 video 块进 H3 Image（本机无对应 stage）；9.7.9 H3 Studio int8 kernel + int8 VAE | 同上 README | 跨生态对照，不改变本机拒载位结论 |
| **K347 ★★** | **comfyui-h3-master-extender**（6★/GPL-3.0/`all-features`）multi-clip + two-pass PDD + latent upscaling + 音画连续 | `api.github.com/repos/ganarajpr/comfyui-h3-master-extender`，pushed 11-30 | 本机 PDD 8 命中但「two-pass」零命中 ⇒ 新布局待验证（P85） |
| **K348 ★** | **ModelScope PR #63「Add MiniMax H3 base model metadata」**（11-24，`e0d4a203`），逐文件 24 safetensors | `modelscope.cn/api/v1/models/lightx2v/Minimax-h3-Turbo/repo/files` | 仅元数据入库，无新增权重；前轮「31 文件/26 safetensors」为口径差异 |
| **K349 ★** | **上游第 13 日静默逐字段零变化**：star 280 / open_issues 14 / pushed 11-26 / release v0.1.110 | GitHub API 实时 | 与第 44 轮一致，印证「静默须按日复查，同日相邻轮次可只记零变化」 |

### 待验证登记（第 45 轮 · 2026-12-01 01:23 更新）

- **P83（新，★★ 中，登记不下载）「Fizgig Profiler 移植」**：移植其逐块 identity/style/detail 报告思路到本机——对已下载 H3 LoRA 出逐块报告（纯读权重头，无需 GPU），与本机 `_skipped`/绑定诊断互补；Repair/Extract 需 CUDA 训练侧，本机不做。
- **P84（新，★★ 中）「H3-Image LCM vs Euler 本机复现」**：若未来磁盘/权重允许（H3-Image ≈135 GB），用 `diffusion-sampler-select` iport 3 的 `lcm`（→`dmd`）复现 Fizgig 9.7.3 皮肤/手/脸改善；video 侧 P18 已证，Image 侧待验。
- **P85（新，★ 低）「two-pass PDD」**：comfyui-h3-master-extender 两段式 PDD，本机 PDD stage 已有但「two-pass」零命中，复现前先读源码确认是否只是 K94 规约的两次串联。
- **优先级不变**：P78（AdaLN 诊断粒度）最高；P82（CodecOPSD）待 ≥48 GB CUDA；本轮 P83/P84/P85 均登记不下载。

## 每日知识增量（2026-12-01 01:09 · 第 44 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 44 轮；主报告对应第 **18.54** 节。检索窗口 01:09–01:30（约 21 min），0 下载。

| 编号 | 知识 | 来源/日期 | 对既有结论的影响 |
|---|---|---|---|
| **K337** | ★★★ CodecOPSD-H3（arXiv:2611.31184，11-23，Adobe Research+UVA）：H.264 运动矢量/残差砍条件 token（每 token 32×32×8 帧）+ on-policy 自蒸馏，与 σ 轨迹/量化正交 | arXiv + 项目页 + GitHub | **加速路线图谱新增「输入侧」分支**，不与第 3/4/13 轮换场景结论冲突 |
| **K338** | 作者自报砍 66% token / denoise 2× / KV−73% / 旗舰 8.4×（非第三方） | 项目页/论文 11-23 | 只登记待验证，不写进本机能力表 |
| **K339** | ★★★ 本机判决：LoRA 字节认（`model-catalog.cc:2870` target 同构 + `transformer_ref` 已识别）但剪枝预处理器零支持 + 需 48–80 GB CUDA | 本机源码树 + HF 镜像权重头 | **新判据维度「字节认/机制不认」**，是 10.2「字段静默丢弃」的更彻底一层（整 stage 缺席） |
| **K340** | 激进剪枝代价：静态图可砍 70–90%，快速微表情/小文字需少砍保 identity | 作者自标 | 保真/细节权衡的新轴，呼应第 6 轮 14.1 双口径 |
| **K341** | 上游第 12 日静默，`pushed_at 11-26T23:20`、`updated_at 11-30T16:50`（纯 star 275→280）、release 落后 30 天 | GitHub API | 静默是时效快照，继续按日复查 |
| **K342/K343** | TaoMate-H3 本机 catalog 已有（印证 K299）；Wuli Turbo 8 步 Ref2VA；Sakura sd.cpp 剪枝 GGUF（无文本编码器） | 本机源码 + ModelScope + 社区 | 生态扩张登记，非本机新能力 |

## 每日知识增量（2026-11-29 06:30 · 第 43 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 43 轮（K328–K336）；主报告对应第 **18.53** 节。
> 基线不变：`main` @ **`41a694a2`**（2026-11-26T22:40:05Z，**第 7 日**无后继，≈137 h；`pushed_at` 与 `updated_at` **双双连续两日未动**）；本机 `0.1 (110)`、本地树 `d72c22f`（11-20）**仍落后**。

### 本轮三条主线

1. **判据的连接符必须从源码确认，不能从样本反推**（K329，本轮最贵）：前几轮把「pruned 单文件必无前缀」当成规律，因为样本碰巧都无前缀。源码里 `comfy_saved` 是 **`||`**（`is_comfy_saved_dit_file(前缀)` ∨ `has(adaln_t_table) && has(qkv_proj)`，`:651-654`）。本轮 `Jx2567` 件**带前缀且同为 pruned int8 ConvRot** ⇒ 「无前缀」从来不是必要条件。
2. **AdaLN 族的失败位还在「字段 → 拼写 → dtype」逐层展开，尚未到底**（K330/K331）：5 个变体、4 类失败位。本轮新增第 4 类——**weight 与 bias 的 dtype 不配对**（BF16 + F16）。它与前几轮的区别是：**不是缺一个、不是名不对，而是两者不同**。⇒ 「响亮失败」不是一种，是三种。
3. **跨仓判「是否同件」必须三层**（K331 推翻 K325 的推论方向）：`x-linked-size` → 键集（归一前缀）→ **dtype 表**。两件 932 键逐一相同、shape 全同，只差 55 处 dtype，而**恰好是这一层决定能不能加载**。

### 新增编号

| 编号 | 一句话结论 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K328** | 上游第 7 日静默 ≈137 h；**`pushed_at` 与 `updated_at` 双双连续两日未动** ⇒ 从「代码停、star 动」升级为**双停** | GitHub API ×3 | 2026-11-29 06:31 | 印证并升级 K319/K309；该仓进入无人维护稳态 |
| **K329** | ★★★ 首例**带 `model.diffusion_model.` 前缀 + 无 config** 的 pruned int8 ConvRot（20,967,647,456 B / 932 tensors）⇒ 推翻「pruned 单文件必无前缀」 | 镜像 Range 读头 + `-diffusers-layout.cc:179-185` | 2026-11-28T16:18Z | **推翻 K321/K282/K311 的归纳**；`comfy_saved` 是「或」不是「且」 |
| **K330** | ★★★ 新拒载位：AdaLN **weight/bias dtype 不配对**（BF16 `[96768,8]` + F16 `[96768]`），`held()` 的 `wi->dtype != bi->dtype` ⇒ 响亮失败 | header + 源码 `:6113-6150` | 2026-11-29 | AdaLN 形态到第 7 种、失败位到第 4 类；**内核本就支持两者，卡在「要求相同」** |
| **K331** | ★★★ 同键集两件**唯一差异是 55 处 dtype**（51 处 AdaLN 权重 BF16→F16 + 4 处顶末层 BF16→F32）；`haipv0203` 件 F16/F16 ⇒ **可读** | 两件头 + 归一化逐张量对比 | 2026-11-29 | **「同键集 ≠ 同件」第 1 例**（与 K325 反向）；为 P44 提供零下载对照件 |
| **K332** | ★★ 第 8 种量化声明形态 `runtime_mixed`：`quantization.bits` 是**自由文本**、`_quantization_metadata` 是 200 层逐层表、`.comfy_quant` 是第三份；**本机只读第三份** | header metadata 全量 + `fp8-layout.cc:74-92` | 2026-11-28T16:18Z | 只写前两份的件会被当 BF16 读 ⇒ **静默错值**；metadata 是叙述区第 3 例 |
| **K333** | ★★ `graviton` = **对角能量 overlay**（`rank = -1` 不是 LoRA；`strength 0.15`；`avg_captured` 0.52/0.39、`avg_gamma` 0.96）；`baked` 进权重 | header metadata + README | 2026-11-28 | 第 3 个「权重后处理」家族；本机零消费点但**不需消费点** |
| **K334** | ★ video-VAE int8 ConvRot **`convrot_groupsize = 256`**（≠ fast-VAE 的 64）；本机 `-video-vae.cc` `grep convrot` = 0，`to_bf16_()` 非三型直接返空 | header + 源码 `:121-122`/`:851-870` | 2026-11-29 | 补齐 K254/K255「两个组件两个失败位」；**「VAE 组大小是 64」只对 fast-VAE 成立** |
| **K335** | ★ sd.cpp `#1951`/`#1952` 于 11-28T13:46/13:49Z **关闭但无对应提交**（12 条提交无一涉及）⇒ 疑 wontfix；`#2440`（AV continuation **DGL**）仍 open | GitHub commits ×12 + issues ×3 | 2026-11-29 | **口径警示：issue `closed` ≠ 能力已实现**，必须指到 commit sha |
| **K336** | ★ 官方权重 / MS `lightx2v` 第 4 日逐位不变（31 项、`4step_v1.0_768p_bf16` 仍 1,383,677,808 B） | HF + MS 文件表 | 2026-11-29 | 与 K328 构成**两处独立静默信号** |

**本轮实验**：无（0 生成、实际流量 ≈3.1 MB、磁盘增量 0）。**理由**：四条硬结论只需「两个 95–116 KB 的头 + 五处 `grep`」；磁盘 **3.4 GiB / 100%**（比上轮又少 0.1 GiB），连 15 GiB 红线四分之一都不到，而 K331 的可读件是 **20.97 GB**；K330 的「一行可解」实为 C++ 内核改动 + 重编译，K332 需新增 metadata 通路 —— 都是写代码级投入。

**本轮踩坑**：① **把 `||` 读成 `&&`**（从样本反推判据，本轮最贵）；② 「dtype 不同」与「dtype 缺失」共用同一句日志，看不出是哪条；③ `_quantization_metadata` 会把 header 撑大（header 大小与张量数无单调关系）；④ `x-linked-size` 仍是唯一可信体积字段（第 3 次）；⑤ gated 403 是「api 可列、resolve 全拒」，必须标注「结构未知」。

## 每日知识增量（2026-11-29 02:30 · 第 41 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 41 轮（K309–K318）；主报告对应第 **18.51** 节。
> 基线不变：`main` @ **`41a694a2`**（2026-11-26，第 5 日无后继提交，`pushed_at` 未动、`updated_at` 只跟 star）；本机 `0.1 (110)`、本地树 `d72c22f`（11-20）**仍落后**。

### 本轮三条主线

1. **`convrot: true` 只说明「转过」，不说「用哪个基」**（K310/K311）：本机只有 **regular** Hadamard（4×4 kron 幂）；MLX w8a8 件在 `dit.json` 里明写 **`hadamard: sylvester`**。两阵在 n=4 就已有 10/16 项不同 ⇒ **错基反旋转的 relL2 = 2.06、余弦 −0.02（权重变噪声），且不报错**。⇒ 能力矩阵第 4 维「量化参数声明位」从 2 件（`bits`/`group_size`）扩到 **4 件（+`rot_group`/+`basis`）**。
2. **AdaLN 的存储形态已有 5 种，本机只覆盖 3 种**（K312）：新增的是 **按 t 预烘表**——`modulation/NN.safetensors` 每块一个文件、`table [7,2,6,5376]` + `timesteps [7]`。这套件**根本没有 `adaln_proj`**，所以连 `is_diffusers_layout()` 的第一条都过不了；`core` 里另有 `pdd_proj_out.0..5 [96,5376]`（= 官方 `pdd_fused_heads` 的展开式）。
3. **键名契约的不对称是本机第二大类拒载原因**（K313/K315）：融合投影**只会拆不会合**（`to_qkv → q/k/v` 无逆映射、`gate_up` 同理）；bnb 8bit 的 scale 拼写是第三套（`.SCB`，本机 `grep` = 0），且**没有旋转** ⇒「有 I8 + 有逐行 scale」不能自动判 ConvRot。

### 新增编号

| 编号 | 一句话 |
|---|---|
| K309 | 上游第 5 日静默（`41a694a2` ≈106 h）；277 star / 28 fork / 14 issue / PR=0；release 落后 28 天 |
| K310 | 第 7 个量化家族 MLX ConvRot W8A8：`hadamard: sylvester`、`rot_group 256`、块内 4×I8+4×F32 `[N]`+4×BF16；全仓 ≈50.5 GB |
| K311 | 「错基反旋转」relL2 2.04/2.06、余弦 −0.02；regular 与 Sylvester n=4 有 10/16 项不同 |
| K312 | 第 5 种 AdaLN：按 t 预烘表 `[7,2,6,5376]`；该件**无 `adaln_proj`**；`pdd_proj_out.0..5` 是官方 6 头展开式 |
| K313 | 融合投影只有「拆」没有「合拢」：`to_qkv → q/k/v` 与 `gate_up` 逆映射均缺；整机套装第 4 个（`base_model_relation: merge`、`aoti` 862 KB 不含权重） |
| K314 | 混合「按块切档」第三例：chdp207 两件块 2–47 量化、块 0/1/48/49 FP8；唯一分辨点是 `comfy_quant.format` + `shape[1]`；两件结构上本机都可读（13.2 / 21.0 GB） |
| K315 | bnb LLM.int8 第三套 scale 拼写 `.SCB` + `.weight_format`（1 字节 `0x00`，非 JSON）；无 256 组旋转 |
| K316 | 社区洪水量化：`AI-KSK` 139 仓 / 20+ 仓 9 分钟内批量上传；`rh-*` 空壳 5/5；gated 第二档（连 README 都 403） |
| K317 | sd.cpp 11-28 六提交：`#2452`/`#2454` GGML K-quant → INT8 线性层运行时重量化；`#2431` fp8 上 LoRA 按后端能力合并/运行时 |
| K318 | 官方权重零变化（H3 5,974,796 dl / Comfy-Org 33,871,716 dl / MS 31 项；`8step_v1.2` 仍 1,543,291,302 B） |

### 印证 / 冲突速记

- **★★★ 冲突①**：`convrot: true` ≠ 本机会解 —— 基是第二个必读声明位（K310/K311）。与 K303「补半份 config」同族。
- **★★★ 冲突②**：`I8 + 逐行 scale` 不能判 ConvRot —— bnb `.SCB` 不旋转（K315）。**少一次 undo 与多一次 undo 都是错值。**
- **★★★ 印证**：AdaLN 已有 5 形态（`[1025,8]` / `[1025,16]` / FewStep 双段 / `proj_out [2688,5376]` / **按 t 预烘 `[7,2,6,5376]`**），本机覆盖前 3 种（K312 vs K162/K292）。
- **★★ 印证**：「融合 → 拆」的缺口（K313）与 K267「上游删块重编号」是同一类问题的两个方向。
- **★★ 冲突③**：metadata 字段不一定描述自身 —— `nvfp4_reference_vessel` 指向别处的件（K314），与 K283「alpha 四义」同型。
- **★ 印证 K301**：`updated_at` 继续只跟 star（`11-28T14:25Z` vs `pushed_at 11-26T23:20:21Z`）。

## 每日知识增量（2026-11-28 06:30 · 第 40 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 40 轮（K301–K308）；主报告对应第 **18.50** 节。
> 基线不变：`main` @ **`41a694a2`**（2026-11-26，第 4 日无后继提交，`pushed_at` 未动）；本机 `0.1 (9db5dd7*0)`、本地树 `d72c22f`（11-20）**仍落后**。

### 本轮三条主线

1. **两条新运行时分支各自判死在不同位置**（K302/K303）：Rust `candle` 的 **GGML-block** 掉在「`.scales` 缺失」（`linear_()` 量化分支整体跳过 → `to_bf16_()` 无记录 → `not in the checkpoint`）；Apple **MLX affine** 掉在「`config.json` 缺失」（`config_from_json` 第一句就 fail）。**都不是「格式不认」** ⇒ 失败位从 4 类扩到 **5 类**（新增「量化参数内联层」）。
2. **「补一半 config」比「不补」更危险**（K303）：MLX 件结构上完全合判据（`adaln_t_table 1025×8` + 融合 `qkv_proj` + 8 宽 AdaLN），只缺 `group_size` 声明。补一份只写 `bits:8` 的 config ⇒ 按默认 `group 64` 推，`K` 翻倍、`bits` 8→4，**而 `scales [5376,224]` 在两种解读下都成立**（`K = scols×group` 恒等）⇒ 尺寸校验全过 ⇒ **8bit 码按 nibble 解**。⇒ 与 K283（int8 alpha 修好后静默乘 1e-6）同族：**能力矩阵加第 4 维「量化参数声明位」**。
3. **官方 H3-Image 的内部结构第一次拆开**（K304/K305）：`pdd_fused_heads` = 12.4 MB / **6 个 step 专用输出头** `[6,96,5376]`；`pdd_config.json` 给**六步显式 sigmas**；DiT 单独 **66.28 GB**（68.65 是「图像包」口径）。另：T8 `semantic_bridge` 是**第 7 种适配形态**（独立 5120→512→5120 MLP，整层替换而非增量，本机零 hook）。

### 新增编号

| 编号 | 一句话 |
|---|---|
| K301 | 上游第 4 日静默；首次「`updated_at` 走 / `pushed_at` 停」⇒ 判活动改用 `pushed_at` |
| K302 | 第 6 个量化家族 GGML-block：3 维 `U8 [out,in/32,block]`、无 `.scales`、Q8_0 8.5 bpw（比 fp8 还大 3.8%） |
| K303 | MLX affine 件结构全过但缺 `config.json`；补半份 config ⇒ 8bit 按 nibble 解（静默错值） |
| K304 | 官方 H3-Image 三件套：`pdd_fused_heads [6,96,5376]` + 六步显式 sigmas + DiT 66.28 GB（`transformer_diffusers` 再存一遍） |
| K305 | 第 7 种适配形态：T8 semantic bridge = 6 张量 F32 MLP（layer 49，`lossless_metadata_wrap`） |
| K306 | 体积 vs 磁盘：H3-Image 官方 66.28 / MLX 42.6 / candle q8 68.9 GB vs 本机 35 GiB |
| K307 | MS `lightx2v` 4 日未动（31 项 / 67,119 dl），4 步 v1.0–v1.3 `_768p_bf16` 同字节（K151 边界维持） |
| K308 | sd.cpp H3 面第 3 日零增量（11-27 仅显存记账 `3b0426f7`） |

### 印证 / 冲突速记

- **★★★ 冲突①**：「补配置」比「不补」更危险（K303 vs K283 同族）⇒ 修复缺失通路必须先补「单位/参数一致性断言」。
- **★★★ 冲突②**：前 39 轮用 `updated_at` 判上游静默是**错的指标**（K301）。
- **★★ 印证**：K275 的「candle / MLX 存在性」两条现在有失败位了，且**位置不同**（量化内联层 vs 配置层）。
- **★★ 印证**：「不活跃」有三种形态要分开记——dl 与 like 全停（真零）/ dl 停 like 涨（有人看没人下）/ repo `updated_at` 走而 `pushed_at` 停（只有 star 在动）。

## 每日知识增量（2026-11-28 04:30 · 第 39 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 39 轮（K291–K300）；主报告对应第 **18.49** 节。
> 基线不变：`main` @ **`41a694a2`**（2026-11-26，第 3 日无后继提交）；本机 `0.1 (9db5dd7*0)`、本地树 `d72c22f`（11-20）**仍落后**。

### 本轮三条主线

1. **SVDQuant 从「有一个名字」变成「可判读结构」**（K292）：208 线性 × 9 键、`wscales [in/64, out]` ⇒ **group 64 切的是 input 维**（不是 output）、`qweight [out, in/2]` ⇒ 2 nibble/字节、`proj_down/up` 秩 128（r64 档 64）、`resq_vr` 是残余低秩分支。⇒ 第 **5** 个量化家族。
2. **本机能力矩阵要分「支持 / 判据层拒绝」两栏**（K293/K294）：**FP8 单文件 DiT 明确支持**（CLI 帮助 + 源码注释 + `to_bf16_()` 整张解码），而**同族的 SVDQuant 连 `dim()` 都读不到**（只有 `.qweight`，没有 `.weight`）⇒ 失败位新增第 4 类「键名缺失层」；且它自带**第三种 AdaLN 形态**（预烘 t-MLP 2688 宽 + 8 宽折叠基），本机 `comfy_saved` 硬要 `adaln_t_table` ⇒ 落在缝里。
3. **K281 的两条断言要改**（K296/K297）：① 「Kijai 丢了 `norm_out`」是**跨形态误判**（comfy 词表里叫 `final_layer.adaln_proj.linear`，归一化后 `only_official = 0`）；② 「只是裁秩」实为 **裁秩 + pruned 转换**（alpha 折进 B / A 投影到曲线基 / 常数项转 `diff_b`）⇒ **不能挂 released DiT**；顺带收窄 K284 的「qkv alpha 恒 3×」——**在裁秩件上失效**（30 vs 29）。

### 新增编号

| 编号 | 一句话 |
|---|---|
| K291 | 上游第 3 日静默（`41a694a2` 后 58 小时无后继），star 八日停在 275，release 落后 27 天，PR=0 |
| K292 | SVDQuant int4 H3 逐张量解剖：9 键/线性、group 64 沿 input、2 nibble/字节、SVD 秩 128 与 64 双档 |
| K293 | 本机 FP8 单文件 DiT 支持（文档+源码双证）；SVDQuant 掉在「判据层」，`strings` 7 键全 0 |
| K294 | QuantFunc 是 AdaLN **第三种形态**（预烘 t-MLP 2688 宽 + 8 宽折叠基，无 `adaln_t_table`） |
| K295 | 官方 comfy 8step v1.2 比 diffusers 版大 37%，全因融合 qkv 的 block-diagonal B 多出 2/3 零 |
| K296 | 推翻 K281「丢 `norm_out`」：`norm_out.linear` ↔ `final_layer.adaln_proj.linear` 是改名，`only_official = 0` |
| K297 | Kijai `avg_rank_24` = 裁秩 + pruned 转换（`pruned_conversion` 三动作），只能挂 pruned 基座 |
| K298 | `ibyteohdear` 两仓 1423 文件里 1412 个是打包的 `diffusers/` 源码 + pyc（分发事故） |
| K299 | TE-PK `pk_lora` 520 张量无 sink 权重，`inject_token0_sink` 是运行时注入（判 connector 要 dump 张量表） |
| K300 | sd.cpp 11-27 走 Q8_0 运行时 INT8（#2445），H3 面仍零增量；两边 int8 权重互不通用 |

## 每日知识增量（2026-11-28 02:30 · 第 38 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 38 轮；主报告对应第 **18.48** 节。
> 基线不变：`main` @ **`41a694a2`**（2026-11-26，第 2 日无后继提交）；本机 `0.1 (9db5dd7*0)`、本地树 `d72c22f`（11-20）**仍落后**。

### 本轮三条主线

1. **两个上轮遗留的零下载题全部结案**：P61（alpha 双源）读代码即定论——**逐模块张量优先**，`mul ≡ 1.0`；K275 的 `b25-49` 推测被同一族真件推翻——**是块范围拼接不是块范围量化**。
2. **社区加工工艺新增两条**：Kijai 的 **动态秩裁剪**（1.54 GB → 336 MB，alpha 被重写成「等于裁剪后 rank」）与 **量化 scale 塞进 alpha**（SOLRICKS `int8_per_tensor_scales_in_lora_alpha_v1`）⇒ `alpha` 一键四义。
3. **官方 VAE 体积记录需要修正**：int8 video-VAE 现测 **2.81 GB**（旧记 3.17 GB），文件自 10-29 未动 ⇒ 旧记录串位。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K279** | ★★ 上游第 2 日静默：HEAD 仍 `41a694a2`、**275 star（+1，结束 4 日停滞）**、release v0.1.110 落后 **27 天**、issue 14 全开（评论合计 9）、PR=0 | GitHub API ×5 | 2026-11-28 | 印证「破静默是一笔大提交而非持续」（K265） |
| **K280** | ★★★ **P61 结案**：`factor_meta_` 先读逐模块 `.alpha`，`_meta_alpha` 只作回落；`scalar_f32` 收 F32/F16/**BF16**/I64/I32 ⇒ 8step v1.2 的 51 个 rank-16 模块 **`mul = 1.0`** | `runtime-lora.cc:48-82 / 440-454` | 2026-11-28 | **推翻 K270 的「未实测」风险**；**P61 撤销** |
| **K281** | ★★★ **Kijai `avg_rank_*` = 动态秩裁剪**：8step v1.2 **1.54 GB → 335,604,966 B（−78.3%）**、259 模块、rank 2–128（均值 25.0、72 个值）；**alpha 逐模块 == 裁剪后 rank ⇒ mul 1.0**；⚠️ 换 comfy 融合命名且**丢弃 `norm_out` 适配** | 镜像 Range 读头 + 6 次 alpha 切片 | 2026-11-28 | 第 6 条加工工艺；判换槽不能只看 alpha（本件 alpha 恒等 rank） |
| **K282** | ★★★ **`b25-49` 真相反转**：40,225,724,176 B / 532 tensors / 50 块全在 / F16 恰为 50×2 AdaLN + final_layer 2（与官方 pruned 一致）/ 键集是官方 pruned int8 的**真子集** | 镜像 Range 读头 ×2 + 键集逐块对比 | 2026-11-28 | **推翻 K275「只量化后 24 块」**；本机 pruned 通路结构上能读 |
| **K283** | ★★★ **`alpha` 第三态 = per-tensor 反量化 scale**：SOLRICKS int8 refiner 实测 7.2e-05 / 3.3e-04 / 9.7e-04（与 rank 无关）⇒ 当强度算 `mul ≈ 1.5e-6` | 镜像读头 + 3 次 alpha 切片 + metadata | 2026-11-28 | K200 两态 → **三态**；**P57 必须加负向断言** |
| **K284** | ★★ 4 步线强度减半双降：v1.1 vs v1.3 **624 tensors / 键集全同 / 体积差 8 B**；metadata 仅 `training_alpha 128→8` + `training_scale 1.0→0.0625`；逐模块 alpha 128→8、**融合 qkv 恒 3×（384→24）** | 镜像读头 ×2 + metadata 全键 diff | 2026-11-28 | 第二次独立印证 K188；新增 `training_scale` 判据 |
| **K285** | ★★ `MistyViolet/MiniMax_H3` 首个「整机套装仓」（66 文件：LLM GGUF + DiT + 23 LoRA + VAE + upscaler + 中文工作流目录），493 dl / **0 like** | `api/models` + 全文件枚举 | 2026-11-28 | 分发形态第 6 种；「能跑」待复现 |
| **K286** | ★★ `H3_speed_slider_1.1`（10,093,356 B / 3 tensors 全 F32，kohya，rank128/α128）⇒ **metadata 第 4 类用法：prompt 模板**（`positive_phrase fast motion.` / `negative_phrase slow motion.` / `image_effect 87%`） | 镜像读头 + 全文 metadata | 2026-11-28 | metadata 语义四类成型（结构/强度/转换/使用说明） |
| **K287** | ★★ `AI-KSK/minimax-h3-vbvr-v2-video-reasoning` = 首个「只发 workflow + CHECKSUMS、无权重」的 9 场景 18 片段对照评测仓（4 维：物体/动作顺序/时序/空间） | README raw + `api/models` | 2026-11-28 | 分发形态第 7 种；结论全部待复现 |
| **K288** | ★ `RunningHubAI/rh-*` 空壳率 3/3（仅 `.gitattributes`） | `api/models` ×5 | 2026-11-28 | 检索纪律：`siblings ≤ 2` 先当空壳 |
| **K289** | ★ MS Turbo **31 项** vs HF **30 项**，差的是 `configuration.json`（非权重）；26 个 safetensors 逐名相同 ⇒ **本轮 MS 零增量** | MS `repo/files` + HF `api/models` | 2026-11-28 | K264 的兄弟坑：跨平台比文件数先扣非权重项 |
| **K290** | ★★ 官方 int8 video-VAE 现测 **2,811,065,184 B**（旧记 3,171,670,912 B），文件自 10-29 未动 ⇒ 旧记录串位（与社区 `mt_video` 仅差 712 B） | `x-linked-size` ×4 + `/commits/main` | 2026-11-28 | P48/P57 体积账：相对 fp16 5.21 GB **−46%** |

### 印证 / 冲突速记

- **★★★ 冲突①**：K270「alpha 双源冲突未实测」→ **不成立**（本机张量优先，`mul=1.0`）。
- **★★★ 冲突②**：K275「`b25-49` 只量化后 24 块」→ **不成立**（是块范围拼接、50 块全量）。
- **★★★ 冲突③**：K217/技能包「官方 int8 video-VAE 3,171,670,912 B」→ **应为 2,811,065,184 B**。
- **★★ 印证**：`x-linked-size` 仍唯一可信（本件 6 个大件一次拿准），gated 仓 403 的 `content-length` 仍是错误体。
- **★★ 印证**：`curveproj1025` 件的 8 宽 adaln LoRA + `diff_b` 与本机 `bind_curves_` / `bind_pruned_adaln_` 两通路**完全对得上**。
- **★ 零增量**：`MiniMaxAI/MiniMax-H3`、`VideoRebirthAI/hyperflow-h3-flash`、`Comfy-Org/MiniMax-H3`、MS Turbo、sd.cpp 的 H3 面 —— **全部逐位不变**。

## 每日知识增量（2026-11-28 00:30 · 第 37 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 37 轮；主报告对应第 **18.47** 节。
> 基线更新：`main` @ **`41a694a2`**（2026-11-26，122 文件 +28663/−418）；本机 `0.1 (9db5dd7*0)`、本地树 `d72c22f`（11-20）**均落后**。

### 本轮三条主线

1. **上游静默 12 日后破静默**：`41a694a2` 单笔 +28,663 行，其中 H3 本体 `metal-minimax-h3-transformer.cc` **+1104/−113**、`minimax-h3-pruned.cc` 单测 +520、`hyperflow-h3-flash.cc` 单测 1093 行。**「等上游」不再零成本**。
2. **HyperFlow H3 Flash 被收编**（`dit_dir` 一等公民，不是 LoRA）：47 块重编号 / 102 对低秩 / 双时间内建 / `curve_dit` 混跑 pi-H3。**生态有 ≠ 本机能跑**在本轮体现得最极端（同日：官方 120 行专章 vs 本机三键 grep=0）。
3. **lightx2v 全版本 768p 进 catalog（10→17 条目）**，其中 **8 步 v1.2 是首个「逐模块 alpha + 混 rank」件**，同时打破 K151（4 步家族字节同构）与 K188（单 alpha 两档）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K265** | ★★★ 上游破静默：HEAD **`41a694a2`**（+28,663/−418，122 文件）；274 star 第 4 日 / 27 fork / 38,535 KB；release v0.1.110 落后 **27 天**；issue 14 全开 0 评论；PR=0 | GitHub API ×5 | 2026-11-28 | 静默系列（K84/K105/K115/K243/K253）结案；引用须标 commit |
| **K266** | ★★★ Flash 收编：FL2VA 13.7B / Ref2VA 13.9B、4/6/8 步、shifts 12/3；删块 FL2VA 6/21/22、Ref2VA 9；低秩对 rank pad 64；双时间 AdaLN **16 维** | `docs/MINIMAX-H3.md`（271,340 B） | 2026-11-26 | 推翻 K12/K116「另一族、无关」的**文档层**定位 |
| **K267** | ★★★ Flash FL2VA 单件 **16,005,009,056 B / 887 tensors / 102 对 / 18 块 / 最宽 rank 3200 / 低秩合计 2.667 GB / I8 31 块×4 / adaln [96768,16]**；`__metadata__.hyperflow` 携全部结构参数 | 镜像 Range 读头 | 2026-11-28 | `dropped_blocks`/`rank_multiple` 本机 **grep=0** ⇒ 结构盲区 |
| **K268** | ★★★ Ref2VA 版 **16,433,000,936 B / 923 tensors / 114 对 / 19 块 / 删块 [9]** ⇒ 两 partition 结构不同 | 镜像 Range 读头 | 2026-11-28 | 「同名不同构」第 4 例（K164/K171/K180 之后） |
| **K269** | ★★★ `curve_dit`：Flash 块跑 stock pruned 曲线 + 其 AdaLN，pi-H3 按原编号绑定；M5 Max **23.4 s / 22.9 GB** vs pruned 直跑 29.7 s / 27.4 GB | 文档 + catalog + 单测名 | 2026-11-26 | 与 K247 民间 graft **语义不同**（P56 判据要分两类） |
| **K270** | ★★★ 8step v1.2 = **1,543,291,302 B**、1089 tensors、**363 个 `.alpha`**（norm_out+adaln = 16，其余 = 128）、**rank 16×51 + 128×312**、**首适配 norm_out**（A[16,2688]/B[10752,16]） | 镜像 Range 读头 + 4 次标量切片 | 2026-11-28 | **K151 收窄为 4 步线；K188 收窄为 metadata 形态** |
| **K271** | ★★ catalog 768p 条目 **10→17**；注释「v1.1 NOT catalogued」与代码**矛盾**（4step v1.1 有条目）；Ref2VA 8step v1.0 768p 是**首个不吃 Ref2VA 默认 shift 12** 的件 | `model-catalog.cc` 枚举 | 2026-11-26 | 数条目必须 grep `.name =` |
| **K272** | ★★ `train-lora` 双机（`train-lora-split.cc` +1664）；**pruned 的 TP rank 不再要求 AdaLN bake**（`!pruned()` 新条件）；resume 改每步目录留两份 | diff + `docs/LORA-TRAINING.md` | 2026-11-26 | P37「24 GB 单机可行」只在单 rank 下成立 |
| **K273** | ★★ SageAttention **sink 注意力（契约 311）**；缺 311 时**sink 读错 + V 均值算错、全程无错** ⇒ 必须查 `sage_sinks_marker` | `kernel-contract.h` + `docs/PLUGINS.md` | 2026-11-26 | 「同名 kernel ≠ 同功能」第 3 例，新形态「建得起来但算错」 |
| **K274** | ★★ MAGI-2-preview 新族（40 层 / 36 层 MoE，首个可 TP 的注册族）；**`sideband::kFps/kFrames`**（族可改回片帧率/帧数）；**`kRoleVideoEncode`**（编码器与解码器不同文件时） | `docs/MAGI2.md` + `docs/PLUGINS.md` | 2026-11-26 | 对后处理线有用；H3 无直接变化 |
| **K275** | ★★ 社区新品类：**SVDQuant 4-bit H3 首现**（`QuantFunc` 12.37/11.95 GB × 4 件）、H3-Image 的 W4A8/W6A8 双档（`KalponicStudio`）、**Flash 衍生量化矩阵**（int8 126k dl / NVFP4 6.4k / hybrid b25-49 / GGUF ×2 / MLX ×4） | 镜像搜索 + `api/models` ×8 | 2026-11-26~27 | 生态第 5 次迁移：新量化家族 + 蒸馏件衍生量化 |
| **K276** | ★★ sd.cpp 11-26→11-27 四条（-mlp ClipProj / W4A8 复用 INT8 / LTX ConvRot / Ming-ZImage pad-token），**H3 面零增量** | sd.cpp commits API | 2026-11-28 | P44/P46/P48 的「sd.cpp 反超」不再扩大 |
| **K277** | ★★ 本机 `0.1 (9db5dd7*0)`：`hyperflow`/`curve_dit`/`endpoint_time_embedder`/`magi2`/`sage_sinks_marker` **全 0**；**但 `pi-H3` 也是 0 且本机确实支持** ⇒ **strings 只证有不证无** | `strings` ×12 + 本地树 grep | 2026-11-28 | 修正 P53 方法论 |
| **K278** | ★ 零增量：`MiniMaxAI/MiniMax-H3` 停 11-24（dl 回落到 5.97M / like +15）；`hyperflow-h3-flash` 停 **11-14**；MS Turbo 31 项未动 ⇒ 上游只改软件 | HF/MS API | 2026-11-28 | 「买权重」路线不受本轮影响 |

### 印证 / 冲突

- **冲突①** 「上游静默」结案，且**「等上游」不再零成本**（3 天 3 万行）。
- **冲突②** K151 / K188 同时被 **8 步 v1.2 一份文件**打破（体积分叉 + 逐模块 alpha + 混 rank）。
- **冲突③** 「Flash 是另一族」在**文档层**被推翻、在**本机层**仍成立（三结构键 grep=0）。
- **印证** 「split 件比 comfy 件小」（1.54 vs 2.12 GB，与 K202 的 1.38 vs 1.96 同型）；`x-linked-size` 仍唯一可信体积字段。

### 本轮实验

**无生成实验**（0 下载，6 次 Range/HEAD，62 min）。理由：① 本轮任何一个新能力都要求 build 追到 `41a694a2`（本机差 87 个 commit）⇒ **前置题是「升不升 build」不是「跑一次」**；② 时间已被检索（源比往常多）用掉；③ 磁盘 37 GiB 不变。

### 坑

- **坑①** `__metadata__` 自由 JSON 是本机最大结构盲区（`dropped_blocks`/`rank_multiple`/`alpha:"128"` 全无解析）。
- **坑②** `alpha == rank` 有两种语义（Fusion 倍率 / 8step v1.2 惯例），**数值分不开**。
- **坑③** catalog **注释 ≠ 代码**（「v1.1 不进」但代码有）。
- **坑④** `strings` 判「不支持」会被 `pi-H3` 这个正对照打脸。
- **坑⑤** 读 data 区偏移**必须含 8 字节长度前缀**，否则 bf16 读出 1.8e+37 且不报错。

## 每日知识增量（2026-11-27 06:30 · 第 36 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 36 轮；主报告对应第 **18.45** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 13 次链路）。知识编号 **K253–K264**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K253** | ★ 上游静默**第 12 日**（五项与第 35 轮**逐位相同**）：HEAD `a6a1f53`（author 11-23T09:54:27Z / pushed 11-23T11:20:51Z）、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR total=0、**274 star / 27 fork / 36,920 KB** | GitHub API ×5 | 2026-11-27 | 零增量；**star 连续第 3 日不动** |
| **K254** | ★★★ **H3 VAE 侧首个 int8 ConvRot**：`cjbrigato/fast_h3_vae_v2_24l-INT8-CONVROT:fast_h3_vae_v2_24l_int8_convrot.safetensors` = **1,623,016,374 B / 493 tensors**（I8 98 / U8 98 / F32 297）。fast-VAE 结构：24 层 / dim 2048 / ffn 16384 / z 24 / `register_tokens [1,4,2048]` / `post_quant_conv [24,24,1,1,1]` / `proj_out [3072,2048]`。98 量化层 = 96 块投影 + `x_embedder` + `proj_out`，每层 `I8 weight` + `F32 weight_scale [N,1]`（逐行）+ `U8 comfy_quant`（120 B）。**`convrot_groupsize = 64`（DiT 侧全是 256）**；`x_embedder` 唯一不旋转（`comfy_quant` 无 `convrot` 键，`K=24`） | HF 镜像 Range 读头（全 header）+ 3 次 `comfy_quant` 载荷切片 | 2026-11-26（仓）/ 2026-11-27（读头） | **量化面从 DiT 扩到 VAE**；⚠️ **组 64 ≠ 256**，任何按 256 硬编码的反旋转在 VAE 上必错 |
| **K255** | ★★★ **本机 fast-VAE 对 I8 是硬拒绝**：`metal-minimax-h3-fast-vae.cc:96` `with_tensor_` 判 `!float_dtype_(info->dtype)` 即返回 false（`:73-76` 只收 F32/F16/BF16）⇒ `proj_` 取不到 `.weight` → `:566` `cannot read <name>` → `load_` 报 `cannot read block 0's ...`。旁证：`proj_` 的 int8 分支（`:533-559`）是「bf16→int8 转换」，**无读 I8 码字路径** | 本机源码逐行 + 张量契约 | 2026-11-27 | **K254 在本机不可用**（结构性，非体积/性能问题）；与 video-VAE（走到 `to_bf16_` 才空）**同一族两个失败位** |
| **K256** | ★★★ **同一份 Pika Flex LoRA 两种 rank 契约**：diffusers 版 `fl2va/adapter.safetensors` = **624 tensors / 全 F32 / 2,767,274,120 B**，`<module>.lora_A.default.weight`（**带 `.default.`**、无 `diffusion_model.` 前缀），**全 rank 128**；comfy 版 `comfy/loras/…_fl2va_comfy_bf16.safetensors` = **416 tensors / 全 BF16 / 1,956,172,176 B**，`diffusion_model.<module>.lora_A.weight`，**普通模块 128、`attn.qkv_proj` 384**（A `[384,5376]` / B `[21504,384]`）。README：「fuses Q/K/V LoRA projections and reorders the SwiGLU halves」 | HF 镜像读头 ×2（官方 `Pika-Labs` 与镜像 `vml12` 同份）+ `comfy/README.md` | 2026-11-26 / 2026-11-27 | **推翻「一个 LoRA 一个 rank」**（K248 是「标称≠实际」，此处是**逐模块合法不同**）；本机 `factor_meta_` 按模块读 rank，结构上支持 |
| **K257** | ★★★ **comfy 版「omits explicit alpha tensors」⇒ 本机 `mul≡1.0`，`qkv` 实际强度只有 1/3**：header 无 `alpha`/`lora_alpha`/`lora_adapter_metadata`（仅 `modified_by/license*/copyright/format=pt/base_model/base_revision/converted_for/source_adapter`）⇒ `index_suffix_`（`:326-358`）三处全未命中 ⇒ `_meta_alpha=0` ⇒ `factor_meta_` `*mul=1.0f`。而 `qkv_proj` rank 384 = 3×128 | 同仓 header + `comfy/README.md` + 本机 `runtime-lora.cc:420-460` | 2026-11-27 | **alpha 第六态：融合后语义被刻意取消**（推断，未实测）；前五态都是「偏强或跳过」，**这一态是「偏弱」** |
| **K258** | ★★ sd.cpp **PR #2435**「reuse INT8 GEMM for W4A8」**11-26T15:00:12Z 合入**（`6b51a955`，**+692/−1496 / 29 文件**）：「Remove the dedicated W4A8 matmul implementations」。本机 `affine_dequant_embed.cc.metal:2372` 仍有 `w4a8_to_i8`、`:2320` 有 `w4a8_convrot_dequant`，`kernel-contract.h:273` 仍登记 | GitHub PR API + 本机 metal 源 | 2026-11-26 | 「同名 kernel ≠ 同功能」**第 2 例**（K235 第 1 例）；sd.cpp 删的是 matmul 不是 kernel，**无直接冲突** |
| **K259** | ★★ sd.cpp **PR #2436**（`ea3f6ec703`，11-26T15:50:54Z）：「Default an omitted `convrot_groupsize` to **256** when ConvRot is enabled, **matching ComfyUI**」；本机 `fp8-layout.cc:47` `int group = 256;` + `:59` `as_int(256)` 同值 ⇒ **三方一致** | GitHub PR API + 本机源码 | 2026-11-26 | **印证**（近期少见的无分歧项）；但意味着 **K254 的 64 必须显式声明**，不写就会被按 256 解释 = 对 VAE 是错值 |
| **K260** | ★★ **第三方镜像仓可逐字节判等**：`vml12/Pika-H3-Flex`（11-26T18:02Z 建、0 dl / 0 like）与官方 `Pika-Labs/Pika-H3-Flex`（10-29 建、**197,060 dl / 712 like**、lastModified **11-07**）的 `fl2va/adapter.safetensors` **`x-linked-etag` 相同（`8ed6115d…`）、`x-linked-size` 相同（2,767,274,120）**，`x-repo-commit` 不同 ⇒ 同份文件不同仓 | HF 镜像 `resolve` 响应头 ×2 + `manifest.json`（`sha256` 亦为 `8ed6115d…`） | 2026-11-27 | **新判据**：判「同一份权重」看 `x-linked-etag` + `x-linked-size`，**不看仓名、不看 `x-repo-commit`** |
| **K261** | ★★ **`x-linked-size` 是 302 上唯一可信体积字段**：本轮 4 件一次拿全（2,767,274,120 / 1,956,172,176 / 9,920,387,264 / …）；而 `curl -sIL` 加 `grep content-length` 给出 **1050 / 1048 / 1102 / 1110**（跳转体长度） | HF 镜像 `resolve` 响应头 | 2026-11-27 | **根治第 35 轮坑②**（缺 `-L` 得 183）；`content-length` 只在 200/206 后有意义 |
| **K262** | ★★ **`_quantization_metadata` 与 `comfy_quant` 层内可写法不同**：K254 的 `x_embedder` 在 `_quantization_metadata` 只有 `{format, orig_dtype}`（**无 convrot 键**），`comfy_quant` 写 `{"format":"int8_tensorwise","orig_dtype":"torch.bfloat16","per_row":true}` —— 两者**一致地都不旋转**；本机 `declared_format_`（`fp8-layout.cc:74-125`）**先 `comfy_quant`、后 `_quantization_metadata`** | 本机源码 + 3 次载荷切片 | 2026-11-27 | 印证解析顺序；新见「细长投影（K=24）作者显式关旋转」是合理设计而非漏写 |
| **K263** | ★ **11-26 社区面（去重后，仅新品类）**：① **`Enigma4869/h3` = 422 个 `.safetensors` 的三层目录集合仓**（首个「个人 LoRA 货架」型）；② `huggingface12341/zsf-h30` 4 分片（疑似整模型再分发，未读头）；③ 空壳续增 `RunningHubAI/rh-crown-true-first-person-…`（1 文件无权重）、`Lora-Daddy/h3-writer-hauhau`（4 文件无权重）、`BrickMomen/bvfinish-h3-image-lora`（1 件 + 8 图）；④ `vml12/Pika-H3-Flex` 是全量镜像（96 文件，DiT 索引 66.28 GB + 双 text_encoder + 双 VAE） | HF 搜索 ×3 拼写 + `api/models` ×5 | 2026-11-26 | 重心**第 4 次迁移**：→ **「货架仓 + 整模型镜像」**。⚠️ `Enigma4869/h3` 名称与内容无关（成人内容命名），只记「存在一个 422 件集合仓」 |
| **K264** | ★★ **ModelScope `Recursive` 口径让 Fusion 文件数 15 ↔ 48**：`Recursive=false` 得 **15 项**（`assets` / `pruned` / 6 根权重 + 元数据）；第 35 轮 K240 的「48 项」是 `Recursive=true`。`LastUpdatedTime 1795546202` = **2026-11-24 18:50Z**（权重未动，与 K169 一致） | ModelScope `repo/files` ×2 口径 | 2026-11-27 | **口径纪律**：引用「N 项」必须写 `Recursive` 真假，否则 15 vs 48 会被误读成「新增 33 文件」 |

## 每日知识增量（2026-11-27 04:30 · 第 35 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 35 轮；主报告对应第 **18.44** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 12 次链路）。知识编号 **K243–K252**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K243** | ★ 上游静默第 11 日（四项与第 34 轮**逐位相同**）：HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star / 27 fork / 36,920 KB** | GitHub API ×5 | 2026-11-27 | 零增量；**star 连续第 2 日不动** |
| **K244** | ★★ sd.cpp 的 latent upscaler 也只有 3D-conv 一支：`#2249` 已于 **11-04 合入**；`#2357`「2D-conv upscaler」**11-14 开、11-15 后未更新、仍 open**（改 866 行 hpp + 13 行 video.cpp）。本机 `2d_conv` grep = **0** | GitHub PR API ×2 + 本机源码 | 2026-11-26 | 后处理线**与本机同档**，没落后（与换编码器线相反） |
| **K245** | ★★★ 社区 latent upscaler **v2 是同架构重训**：`George0667/MiniMax_Temporal_Upscaler:…_v2_fp16` = **690,592,736 B / 322 tensors / 全 F16**，与 v1（SOLRICKS 转存 690,592,672 B / 322）**key 与 shape 逐名相同**但**数据区 sha 不同**（`6307f49c` vs `d1e3cbc7`）⇒ 非转存。本机 `config_from_weights` 四条自检全过、`dwconv [512,1,5,1,1]` ⇒ **零改动可加载** | HF 镜像读头 ×2 + 本机源码 | 2026-11-24 | **唯一「社区新权重 + 本机零适配」的后处理件**；⚠️ `config.json` 写 `in_blocks 12`，**头里是 18** ⇒ 结构只认 header |
| **K246** | ★★ `v2_temporal`（690,601,656 B / **326** tensors）只多 4 个 `t_embed.{0,2}.{weight,bias}`；本机无任何分支且**不报未识别张量** ⇒ 推断**静默忽略**，后果是「空间放大照做、时间插帧静默不发生」（未实测） | HF 读头 + 源码路径核对 | 2026-11-26 | 「加载成功 ≠ 全生效」**第 3 例**（K221/K199/K246） |
| **K247** | ★★★ 第四条调参工艺「跨模型 q_norm graft」：`yichengup/…ltxqnorm-int8-convrot`（1,141 dl / 8 like，**20,970,382,496 B = 19.53 GiB**，932 tensors）`__metadata__`：`rebuild = own-hybrid from official Comfy-Org pruned bf16`、`adaln_splice = none (fl2va throughout)`、**`zspatial_graft = donor=Z-Image-Turbo …blocks=30-49 dose=0.5`**、**`qnorm_graft = donor=LTX-2.5 …blocks=30-48 dose=1.0`**、**`qnorm_pin = block 49 rms=5.0`** | HF 镜像 Range 读头 + README | 2026-11-25 | 新工艺类：不量化/不剪枝/不蒸馏，**改写末段 20 块的 `attn.q_norm` 增益**；格式全对但**语义跨模型 ⇒ 行为未知** |
| **K248** | ★★★ I8 refiner 的 rank **不是固定 256**：624 tensors（I8 416 + F32 208 = 208 对），rank 横跨 **48～946**（out_proj 48–267 / qkv 252–866 / fc1 195–382 / fc2 72–400）；`.alpha` 仍 1e-4～1e-3（最大 `blocks.29.qkv 1.112e-3`） | HF 全 header + 4 次 alpha 切片 | 2026-11-26 | 修正 K199「r256」= **打包标称值**；按固定 rank 反推体积/强度不成立 |
| **K249** | ★★ `comfy_quant` 是 **U8 的 72 B JSON 载荷**：`Coffmeteor` 932 tensors = I8 200 + **U8 200（全 `*.comfy_quant`）** + F32 206（`weight_scale` 200 + `adaln_t_table` + `rope.inv_freq` + 4 bias）+ BF16 275 + **F16 51（全 `adaln_proj.linear.bias`）** ⇒ 同一 linear 的 weight(BF16)/bias(F16) **精度不同** | HF 读头 + 2 次载荷切片 | 2026-11-27 | 统计陷阱：按 dtype 数权重会**翻倍**；须过滤 `is_aux_name` |
| **K250** | ★★★ Fusion pruned 4/8 步**不同构**（K240 结案）：`4step_lite_r32 = fc088567…` / `8step_lite_r32 = 425d1c1c…`（都 818,925,468 B）；`4step_pruned = 86449d1d…` / `8step_pruned = 8208de8c…`（都 5,220,193,444 B） | ModelScope `repo/files`（含 `Sha256`） | 2026-11-26 | **不可原槽 A/B 互换**；根目录另 8 件（3,778,242,236 / 5,209,509,820 / 808,241,732）**与 `pruned/` 非同一批** |
| **K251** | ★★ 新分发形态 **gated 仓**：`linkqpsfa/minimax-h3-{i2v,unc-i2v}-weights` 的 siblings 可见（8 文件 / 单件），`resolve` 一律 **403 `GatedRepo`**；**`content-length: 183`（191）是错误体长度，不是体积** | HF API + `curl -sIL` | 2026-11-26 | 体积判据须「先 status 2xx 再 content-length」；第二类「假体积」（第一类是 `000` 超时） |
| **K252** | ★★ 11-26 社区（去重后）三条新线：**latent upscaler v2 重训族**（478 dl）、**跨模型 graft**（1,141 dl）、**AMD Loom 部署包**（`loom-draft/…-loom`，`.loom` 程序 + `REPORT.md`，**非 H3 权重**，是 27B 提示词改写器打包）；另 `jh27kim/MiniMax-H3-Ref2VA-4step` **已删（`Repository not found`，200 体内的错误）** | HF 搜索 ×2 + `api/models` ×3 | 2026-11-26 | 重心第 3 次迁移：编辑型 LoRA → 量化/换编码器 → **后处理重训 + 增益移植**；「搜到过」≠「还在」 |

## 每日知识增量（2026-11-27 02:30 · 第 34 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 34 轮；主报告对应第 **18.43** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 11 次链路）。知识编号 **K232–K242**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K232** | ★ 上游静默第 10 日：HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star（停涨）** | GitHub API ×5 | 2026-11-27 | 零增量 |
| **K233** | ★★ sd.cpp **PR #2424 已合**（`439e77a5`，11-26T13:12:17Z）：`-mlp` 变体四种 connector 全支持；**PR #2414（open）latent continuation**（尾 latent 续接）；本机仍 6 张量无 MLP、`save-latent\|continue-latent\|pin-frames` grep=0 | GitHub PR API + 本机源码 | 2026-11-26 | **推翻 K190/K202「sd.cpp 也不支持 MLP」** |
| **K234** | ★★★ 首个 **NVFP4 W4A4 + INT8 ConvRot 逐投影混合** H3 DiT：`Maximilian228/…pi-H3-NVFP4-GPTQ` DiT = **14,302,909,922 B / 1,082 tensors**；`qkv/out/fc1` NVFP4（`weight_scale F8_E4M3 [N,336]` swizzled + `weight_scale_2`）、`fc2` INT8 逐行；原生名 + `adaln_t_table [1025,8]` | HF 镜像 Range 读头 | 2026-11-26 | **量化形态第三档：逐投影混合** |
| **K235** | ★★★ 本机判定分两层：源码 `scan(nvfp4=true)` + `resolve_nvfp4_(comfy=true)` + int8 `per_row` **都认**；但已装 `libvpipe.0.dylib`（`0.1 (9db5dd7*0)`）**`nvfp4_dequant` 命中 0**（kernel 源在 `affine_dequant_embed.cc.metal:2408`，通路 commit **41d2789/11-12**）⇒ **拒载是「host 无 NVFP4 widening kernel」，非格式不认** | 源码 grep + `strings` + `git log -S` | 2026-11-27 | **修正「本机不认 NVFP4」单层口径** |
| **K236** | ★★★ DWD 像素头第二份实现：`pi_h3_4step_dwd_head_gptq_int8` = **171 tensors** 全 `dwd_pixel_refiner.*`+`dwd_norm_out.*`（vs K228 `pocis` 92 tensors），**拓扑命名全不同** | HF 镜像 Range 读头 | 2026-11-26 | **P52 改为「两家不收敛，不私接」** |
| **K237** | ★★★ 换编码器第三条路：`Alissonerdx/TE-PK-Minimax-H3` 零梯度闭式 Ridge/Procrustes → 5,120 维，**无 LoRA 无 MLP**，单件 20–105 MB，5 张量 `R [4096,5120]`+donor/target mean+scale | HF 镜像读头 + README | 2026-11-26 | 本机 6 张量方言（含 std/sink）不兼容 |
| **K238** | ★★★ TE-PK 自相矛盾：README/header 9B **cosine 0.9626 / R² 0.9935**，同仓 `metrics.json` **0.890825 / 0.037135**；8 key `val_r2` 全 0.033–0.112 | 三方对照 | 2026-11-26 | **R² 差两个量级 ⇒ 口径不可用，不并入能力** |
| **K239** | ★★ 「LoRA 并进基座」pruned 件 **637 tensors/50 块**，顶层 `time_embedder.table [1025,8]`；`is_diffusers_layout` 全满足 → 翻译启动 → 撞无映射名 → 返回 0 | HF 4 分片读头 + 源码 | 2026-11-26 | **K204 精确定位：翻译映射层是第三处失败位** |
| **K240** | ★★ ModelScope：Turbo 31 项（仅 README 改动）；Fusion **48 项**，4/8 步 lite_r32 pruned **同 818,925,468 B（未核 sha）** | ModelScope API ×2 | 2026-11-26 | P44 仍取 4 步档 |
| **K241** | ★★ 检索坑：`lightx2v/LightX2V` **404**（正确 `ModelTC`）；镜像 `resolve` 对仓内不存在文件也 404 ⇒ 判仓内容看 siblings；`siblings[].size` 仍全 None | curl + GitHub API | 2026-11-27 | 镜像优先第 3 日成立 |
| **K242** | ★ 11-26 社区（去重后）：新品类 2 个（pi-H3 量化落地 / 闭式投影换编码器）+ 提示词改写器双版本仓 + **8/30 空壳仓** | HF 镜像搜索 ×3 | 2026-11-26 | 重心转向工程落地方向 |

## 每日知识增量（2026-11-27 00:30 · 第 33 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 33 轮；主报告对应第 **18.42** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 10 次链路）。知识编号 **K220–K231**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K220** | ★ 上游静默第 9 日：HEAD `a6a1f53`、release v0.1.110 落后 **26 天**、issue 14 全开 0 评论、PR=0、**274 star(+1)** | GitHub API ×5 | 2026-11-27 | 零增量 |
| **K221** | ★★★ **加速 LoRA 第五形态**：`vantagewithai/…Ref2VA-Acc-8Step_pruned_comfy`（**1,725,921,392 B / 578 tensors**）metadata `PDD head banks as base-relative pad-and-add reshape_weight LoRA`；4 个 `I64` `reshape_weight`（`[1]`/`[2]`）=元数据；`final_layer.video_out` **lora_down [3072,5376] + lora_up [3072,3072]（rank=满秩 3072）**；本机 `reshape_weight` grep=**0** ⇒ **部分静默** | HF 镜像 Range 读头 + 本机源码 | 2026-11-26 | 新增「部分静默」失效形态（不在 `bind()` 枚举路径，`_skipped` 未必涨） |
| **K222** | ★★★ **同文件两种因子拼写并存**：`final_layer.*` kohya（4 对）+ `blocks.*`/`token_refiner.*` peft（258 对）；本机「首个因子定整文件拼写」+ `unordered_map` 序 ⇒ **绑一半且不确定绑哪半** | HF 读头（原始字节序）+ `runtime-lora.cc:308-330` / `metal-llama-weights.h:296` | 2026-11-27 | 判据改为「可能只绑一半」；新 **P51** |
| **K223** | ★★ **alpha 第五态**：`lora_alpha 64 == rank 64`（mul 1.0）但 `conversion` 明写 `alpha/rank folded into lora_B` ⇒ **体检须读自然语言 metadata** | 读头 `__metadata__` | 2026-11-26 | 换槽体检加第 5 项（读 `conversion`），否则 alpha≠rank 时会**双倍施加** |
| **K224** | ★★ **可读对照件**：`MATLOWAI/…Variable-Clock` = **298,261,224 B / 600 tensors / 全 F32**，kohya、200 模块、rank16；`ss_shift_video 12.0`/`shift_audio 3.0`/`task t2va`/`base_family fl2va`/`motion_clock …`/`native_anchor weight 30.0`；同仓 `_lateattn`/`_noblock49` + `clock_maps/` | HF 镜像 Range 读头 | 2026-11-25 | 本机可读；**独立复现 K187 的 shift 12/3** ⇒ P44 之后最便宜的对照件 |
| **K225** | ★★ **视频重绘 LoRA 首次进清单**：`VoidEclipseAI/…ReFrame-VideoInpainting` = **596,446,800 B / 600 tensors / 全 F32**、kohya、200 模块、200 个 `.alpha` | HF 镜像 Range 读头 | 2026-11-26 | 契约内、理论可绑；**待复现** |
| **K226** | ★★★ **预烘 AdaLN 表第三家**：`OpenVDN/vdn-minimax-h3-edge`（9,804 文件 / 535 payload 全校验 / `freevideo-fp8-variants-v1`），`adaln-tables-v2-*` = `step_0 BF16 [6,32256]` + `step_1..7 [9,32256]`，契约名 `minimax-h3-adaln-silu-linear-3x6-v1` | HF 镜像 API + `bundle.json`/`READY.json` + 表头 | 2026-11-26 | **三种布局互不兼容**（K210 宽 8 / K205 `[8,2688]` / 本件每步向量）⇒ 本机一种都不认 |
| **K227** | ★★ **交付三件套化**：`vantagewithai` 仓 = 22 GGUF（fl2va/ref2va × 11 档）+ 4 个 8 步 acc LoRA + 7 份 workflow，**11,153 dl / 28 like**；默认 `pruned_int8_convrot` 或 GGUF + `simple/20 步` + `euler` + Sage/Sol/Spectrum 三补丁 | HF 镜像 API + workflow JSON | 2026-11-26 | 评估口径改为「这套三件套能拼出几条」 |
| **K228** | ★★ **像素头（DWD 推理侧）首带 PSNR**：`pocis/…Video-PixelHead` = **95,858,352 B / 92 tensors / F32**，`eval_psnr_db 31.97`、`d_feat 5376`、`d_lat 96`、`latent_input x0_hat_vid_1x2x2`、作者自标 `not_recommended_for_production` | HF 镜像 Range 读头 | 2026-11-26 | 本机 grep=0；31.97 dB 可作「免 VAE 解码」参照线；新 **P52** |
| **K229** | ★ 三线零 H3：LightX2V 3 条全非 H3（LongCat-Avatar / Seed-VC / YuE2）；sd.cpp `#2436` LTX INT8 ConvRot + `#2435` W4A8 GEMM **只服务 LTX/通用**，H3 仍 `5fa203c`；ComfyUI 3 条无 H3 | GitHub API ×3 | 2026-11-26 | **⚠️ 勿把 `#2435/#2436` 当 H3 量化进度** |
| **K230** | ★★ **检索通路反转**：`huggingface.co` 全域 `000`（DNS→157.240.13.8、TCP 无响应），**`hf-mirror.com` 的 `resolve`+Range 可用（206，首字节正确）**、`api/models?search=` 200/2.2 s | curl 实测 | 2026-11-27 | 分流规则改「**镜像优先，直连作 fallback**」（推翻上轮结论） |
| **K231** | ★ 社区续增：Person-Remover / Character-Swap / Image-Outpaint LoRA、`javawock7618/comfy-MiniMax-H3-workflows`（**175 like** 纯 workflow 仓）、`klassas/minimax-h3-image-slim`、`aevionlabs/*` 4 仓、`Infinity-io` GGUF | HF 镜像搜索 API ×3 | 2026-11-26 | 「人物级编辑」成独立品类；workflow 仓独立成类 |

## 每日知识增量（2026-11-26 06:30 · 第 32 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 32 轮；主报告对应第 **18.41** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 9 次链路）。知识编号 **K209–K219**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K209** | ★ 上游静默第 8 日：HEAD `a6a1f53`（≈3.4 天）、release v0.1.110 落后 **26 天**、issue 14 全开、PR=0、273 star 逐位同上轮 | GitHub API | 2026-11-26 | 零增量 |
| **K210** | ★★★ **WaveCut 风格「时调制剪枝」成独立工艺线**：AdaLN 在固定采样步上预计算，换成 one-hot 时编码 + 投影。H3-Image **135 → 94 GB** 逐像素相同；ComfyUI 参考图路径版 **66.3 → 40.2 GB**，作者 5/5 pixel-identical（MAE 0 / PSNR ∞），int8 版 21.0 GB 但 PSNR 21.833 dB | GitHub `iamwavecut/MiniMax-H3-Image-Pruned` + `Jianqiao1/…-ComfyUI` README | 2026-11-25 | **待复现**（ComfyUI 0.45.0 / RTX 5090 / 4096² / 六步）；「剪枝代价可为零、量化代价不能」与 K172/K201 同向 |
| **K211** | ★★★ **两个 WaveCut 件本机皆拒载**：**无 `model.diffusion_model.` 前缀 + 无 `adaln_t_table` + AdaLN 宽 8（`[96768,8]`）+ `time_embedder` 极窄（`proj_in [16,256]`/`proj_out [8,16]`）** ⇒ `comfy_saved` 两条判据全不满足，fail 在 `metal-minimax-h3-transformer.cc:657-661`；int8 件另带本机 grep=0 的 `comfy_attention.config` | HF Range 读头 ×2 + 本地源码 | 2026-11-26 | **新增「第 5 类看着像 H3 打不开」**（one-hot 剪枝形态）；**不可靠补 `adaln_t_table.bin` 绕过**（那个 8 是 `proj_out` 输出维，非曲线网格）→ 新 **P49** |
| **K212** | ★★★ **P44 第③前置判死**：Fusion pruned 逐模块 alpha **全体 == rank**——adaln **32/32**、out_proj+fc1+fc2 **320/320**、qkv **960/960**（=320×3，metadata `qkv_fusion: "…alpha multiplied by 3"`）⇒ **`mul ≡ 1.0`** | 逐模块 `.alpha`/`lora_A` 切片 + `__metadata__` | 2026-11-26 | **K188/K200 第三态落定**（倍率≠rank / 倍率==rank / 量化 scale）；**rank 三档极差 30×**，`lite_r32` 是另一套（32/96） |
| **K213** | ★★ Fusion pruned 的 AdaLN 修正是「**51 个 `diff_b` + LoRA 因子**」分工，**`.diff` 补丁 = 0**；metadata `adaln_conversion: "A'=A@P; diff_b=(alpha/r)*B@A@mean"`。本机 `bind_pruned_adaln_` 命中 `diff_b` 走 is_b 分支只写 bias 半区，weight 半区由 LoRA 承担，两者不重叠 | Range 读头 + 本地 `:4501-4560` | 2026-11-26 | 印证并扩写 K170/K171 |
| **K214** | ★★★ **`pruned_w6a8` 双拒**：`comfy_quant {"format":"w6a8_int8","group_size":32,"convrot":true}`、`I8 [21504,4032]` + `weight_s_rel F8_E4M3 [21504,168]`（K/32）⇒ ① `fp8-layout.cc:326` 按名拒；② 即便去掉名字门，I8 scale 校验（`:438-448`）只接受「1 个或每行 1 个」，**K/32 块 scale 被拒** | Range 读头 + 本地源码 | 2026-11-26 | **K172「按名拒绝」升级为「名 + 布局双拒」**：改名无捷径 |
| **K215** | ★★★ **社区融合 int8 基座首次契约全符合**：`Coffmeteor/MiniMaxH3-Realism-Turbo-Remix` 932 tensors / 全前缀 / `adaln_t_table [1025,8]` / `qkv I8 [21504,5376]` + **逐行** `weight_scale [21504,1]` / ConvRot 256 / 50 块 / 无 `time_embedder` | HF Range 读头 + `catalog.json`/`source.json` | 2026-11-26 | **证明「社区自融 pruned base + int8_convrot」在本机契约上可行**；**但属真人 YouTube 微调素材 → 只记存在性、不进能力表、不交付**；触发词 `r34l1sm` **本机不读该键**，须手加进 prompt |
| **K216** | ★★ 社区「ref LoRA」＝ FL2VA→Ref2VA 差分（Kijai 原文「completely experimental, I don't even know if it has a use case」），`wip/…_ref2va_pruned_w6a8_g32` 指向 `comfy-kitchen` PR #191 | HF README raw | 2026-11-26 | 与本机「两 partition config 字节同、行为不同」并存；**待复现**；若成立可省一半磁盘 → 新 **P50** |
| **K217** | ★★★ **VAE int8_convrot 是本机第三条量化盲区，且是「错值」不是「跳过」**：社区 4 个 int8 VAE（lite **1.04 GB** / lynnreal 2.14 / mt 2.81 / 官方 3.17，自报 decode **~2×**）用 `weight_scale` + `comfy_quant`；本机 VAE 只认 **`.scales`+`.biases`**（`_quant_bits` 4/8、`_quant_group` 64）⇒ I8 码被当值 → **画质崩塌、日志无错** | HF Range 读头 + 本地 `metal-minimax-h3-video-vae.cc:852-870 / 1362` | 2026-11-26 | 量化账本应为**四栏**（基座 FP8 / 基座 int8-W4A8 / 适配器 / VAE）→ 新 **P48（优先级中，须优先修）** |
| **K218** | ★ 社区续增：`SOLRICKS/3D-Animation-Style-MiniMax-H3`（rank16 step1250 + 5 份 V3 workflow）、`Coffmeteor/…Remix` 908 dl、`pmczip/MiniMaxH3_RefMod` 1,634 dl、`SOLRICKS/MiniMax-H3-Upscaler` 5,706 dl 居首 | HF 搜索 API ×2 | 2026-11-26 | 生态重心未变，新增「风格化 LoRA 集」一支 |
| **K219** | ★ sd.cpp / ComfyUI / LightX2V 三线零增量：sd.cpp `52491bd`（#2423 DGL 预览，H3 仍只有 11-25 `5fa203c` ClipProj）；ComfyUI `f40a4fbb` frontend bump / Meshy / Recraft，**无 H3**；LightX2V `83a424a`。ModelScope Turbo 31 项、Fusion 48 项（`lite_r32_pruned_comfyui` 818,925,468 B 与 HF 同） | GitHub API ×3 + ModelScope API ×2 | 2026-11-26 | 零增量（明日复查） |

## 每日知识增量（2026-11-26 04:30 · 第 31 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 31 轮；主报告对应第 **18.40** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 8 次链路）。知识编号 **K197–K208**。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K197** | ★ 上游静默第 7 日：HEAD `a6a1f53`（约 2.4 天）、release v0.1.110 落后 **25 天**、issue 14 全开、PR=0、273 star 逐位同上轮 | GitHub API | 2026-11-25 | 零增量 |
| **K198** | ★★★ **本机 2K latent-upscale 链路早已完整**（`latent-upscale` stage + 3D-conv 网络 + catalog 两条条目）；社区 SOLRICKS 件是官方 bf16 的 **F16 转存**（322 tensors / key / shape 全同、onlyA 0 / onlyB 0，头 32,552 → 32,232 B） | 本机源码 + HF 双读头 | 2026-11-26 | 「本机不支持 2K」**作废**；缺口只在 refiner LoRA |
| **K199** | ★★★ **int8 适配器因子零支持且静默**：`runtime-lora.cc` 只分支 BF16/F16/F32，`fp8::format_of("I8")=kNone` → `++_skipped`、日志无错 | 本地源码 + HF 读头 | 2026-11-26 | **新增 P47**；基座 int8 ≠ 适配器 int8 |
| **K200** | ★★ **`alpha` 两种互斥语义**：K188 的整数倍率（128/8）vs SOLRICKS 的**量化 scale**（3.96e-4），rank 逐模块不同（159–513） | HF Range 读 208 个 `.alpha` | 2026-11-26 | K188 纪律扩写：先判量级与 `quantization` 键 |
| **K201** | ★★ SOLRICKS 自报量化代价：相对 Frobenius median **0.0824** / p95 0.1432 / max **0.2841**，`visual_quality_metric: false` | `manifest.json` | 2026-11-26 | 纪律：社区量化件体积与误差同引 |
| **K202** | ★★★ 第二个换编码器方案 **Qwen3.5-9B**：投影 9 张量全 F32 且**带 MLP 残差**，tap 20；LoRA 530 张量 / rank32 / 34 模块 | HF 读头 + GitHub | 2026-11-26 | 本机契约四条全不符，且比 ClipProj 更远 |
| **K203** | ★★★ **编码器对齐 ≠ 成片对齐**：text cos 0.9507 / overall 0.9193，但成片 **PSNR 12.877 → 14.764 dB** | 该仓 README | 2026-11-26 | **待复现**；P46 期望下调 |
| **K204** | ★★ 两个 Fused 全量 pruned diffusers 仓（各 ≈40.2 GB）：176 tensors/片、无 `adaln_t_table`、AdaLN 烘进 `norm_out.folded_bias [10752]` | HF 读头 + metadata | 2026-11-26 | `WeightSet::open` 无分片目录读取 → 打不开的第 4 类 |
| **K205** | ★★ 官方 pruned 基座旁挂 `transformer/adaln_affine.safetensors`（`adaln_basis [8,2688]` + `adaln_mean [2688]`），本机 grep = 0 | HF 读头 + grep | 2026-11-26 | 新缺口，影响 P44 若用 diffusers 基座 |
| **K206** | ★ `jh27kim/MiniMax-H3-Ref2VA-4step` gated 但目录可读：`ref2va_lora_r256_iter1500` 2.77 GB，与官方 dCM 1500 iters 对齐 | HF tree | 2026-11-25 | 只记存在性 |
| **K207** | ★ 11-25 单日 H3 衍生新仓 ≥20 个；重心转向「后处理 / 换编码器 / 融合进基座」 | HF 搜索 API | 2026-11-26 | 本机两条空白 |
| **K208** | ★ issue #59 / #56 `updated_at == created_at` → 「**零触碰**」而非「零回复」 | GitHub issue API | 2026-11-26 | 比「没人回」更冷 |

**本轮实验**：无（时间预算优先最小闭环；且 K200 刚证明 alpha 语义未定，此时跑 P44 会有四变量不可归因）。零下载实测 14 次 Range（约 8 min，磁盘 0）。

**关键冲突**：P44 上轮的前置①（清 18.3 GB 半成品）**本轮实测不存在**（磁盘 37 GiB、无 `.part`）⇒ 前置降为 3 条。**前置条件本身也会过期，需每轮复核。**

**本轮踩坑（新增）**：① `repos/<owner>/<name>/commits` 对转移/改名仓返回 301 JSON（须走 `repositories/<id>`）；② HF 镜像对个别仓 commit 端点返回 `Invalid username or password`（≠ gated）；③ 家目录无界 `find` 会被 SIGTERM；④ `.alpha` 可能是 F32 小标量，按 `int()` 解会得 0 → LoRA 静默失效；⑤ Python 3.9 heredoc 中文脚本需 UTF-8 声明。

## 每日知识增量（2026-11-26 02:30 · 第 30 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 30 轮；主报告对应第 **18.39** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 7 次链路）。知识编号 **K185–K196**。

### 本轮三条主线

1. **官方给了 H3 蒸馏的超参账本**：LightX2V `7fc25cd`（PR #1730，11-25）把训练改成 FL2AV + Ref2AV 双任务、dCM → PDMD+GAN 两阶段，**shift 6/3 与 12/3 是任务分家而不是画质偏好**。
2. **「字节同构可换槽」的最后一颗雷**：4 步家族 v1.2/v1.3 与 v1.0 **形状逐键全同**，但 `__metadata__.alpha` **128 → 8**，等效强度掉到 1/16。
3. **文本编码器替代赛道被开源，但本机装不上**：ClipProj（4B 替 32B，15.7→4.5 GB）在 sd.cpp 已实现，本机 connector 四条契约全不符。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K185** | ★ 上游静默第 6 日（HEAD a6a1f53 = 距 commit 2.36 天 / pushed_at 2.30 天）；release v0.1.110 落后 24 天；issue 14 全开；**PR=0**；**273 star**（+3） | GitHub API ×5 | 2026-11-25 | 零增量，star 是唯一变动 |
| **K186** | ★★★ **LightX2V 官方 H3 蒸馏 best practices**（`7fc25cd` / #1730，+2629/−202）：dCM 1500 iters（LoRA 128/128，AdaLN 16/16，LR 2e-5，48 steps，loss_scale 100）→ PDMD+GAN 3000 iters（2500 fake : 500 student，student LR 5e-5 / fake 4e-6，GAN 0.005/0.01） | commit detail（`minimax_h3_distill.md` 128 行 + 6 yaml） | 2026-11-25 | 官方首次公开超参账本 |
| **K187** | ★★★ **官方 shift 契约：FL2AV 6/3、Ref2AV 12/3**；FL2AV 的 PDMD 在 1500 步处 6.0→12.0 | 6 个训练 yaml | 2026-11-25 | **K169 从「卡面」升级为「训练分布」**；本机 ref2va 用 6.0 不符官方线 |
| **K188** | ★★★ **4 步 v1.0/v1.1 alpha=128，v1.2/v1.3 alpha=8**（rank 恒 128；624 tensors、header 81,768 B、key/shape/offsets 四者全同；`lora_B` max 0.0347→0.0173） | HF Range 读头 ×4 + 权重切片 ×6 | 2026-11-25 | ★★★ **K151 收窄**：形状同构 ≠ 可直接换槽，必核 alpha |
| **K189** | ★★ sd.cpp `5fa203c`（#2410）实现 **ClipProj**：线性投影把 Qwen3-VL-4B/8B 映射到 5120 维，替 32B；显存 15.7→4.5 GB；单 tap 24 | commit detail | 2026-11-25 | 文本编码器替代成独立赛道 |
| **K190** | ★★★ **本机 connector 四条契约全不符**：类名限 `PH3ImageTextConnector`、路径限 `text_connector/config.json`、6 个固定张量名且全 F32、`proj.weight` 一维展平；ClipProj 是单文件/F16/`W [2560,5120]`。且本机 N-tap 拼接 vs ClipProj 单 tap | 本机源码 + 权重头 | 2026-11-25 | 新增 **P46**；「有 connector 通路」≠「能加载任意 connector」 |
| **K191** | ★★ Fusion pruned 4 步/8 步 lite_r32：828 tensors、header 100,232 B、key/shape 全同，权重体 sha 全不同；`pruned_table_sha256` 相同 | HF Range ×6 | 2026-11-25 | 「字节同构」家族第 4 次 |
| **K192** | ★★ 社区 GGUF 家族（`Infinity-io`，Q2_K 6.7 → Q8_0 21.4 GB + UD 两档）；**本机 H3 无 GGUF 路径**（h3 目录 `gguf` 命中 0） | HF 搜索 + tree | 2026-11-25 | 缺口，不并入能力 |
| **K193** | ★★ `yichengup` tuned int8 与官方 pruned_int8 **逐键相同（932/932）**，但 metadata 声明 5 处 graft（Z-Image q_norm / LTX-2.5 q_norm / qnorm_pin / adaln none / int8 convrot 256） | HF Range + 键集比对 | 2026-11-25 | 「同名不同构」第 5 次，**连 shape 都一样** |
| **K194** | ★ ClipProj 自评边界：图像分数与 32B 无可分辨差异 ≠ 相同（余弦对可数属性盲）；32B 换 seed 重读 5.8/75 音素，v3.1 是 6.4–7.0 | ClipProj README + 头 | 2026-11-25 | 单指标不可作保真结论 |
| **K195** | ★★ **issue #56 不是「只差合入」**：fork `AugustRush/vpipe:omniref-vsa` 最新 commit `fd0b0e2`（**2026-10-21**），fork `pushed_at 10-22` → **35 天未推送**；upstream PR 数 = 0 | GitHub API ×4 | 2026-11-25 | **P45 措辞修正**：需 rebase 一个月演进 |
| **K196** | ★ sd.cpp `f296cb0`（#2419）修 RelayVSR KV graph-cut 命名（cache 名缺 `relayvsr.` 前缀致末段重算）+ DGL OOM 上抛 | commit detail | 2026-11-25 | 不可迁移（本机 RelayVSR 无 graph-cut 概念） |

## 每日知识增量（2026-11-25 06:30 · 第 29 轮 · 06:30 段）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 29 轮续；主报告对应第 **18.38** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 6 次链路）。知识编号 **K178–K184**（接 04:30 段的 K168–K177）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K178** | ★★★ **本机已装 App 二进制早已含 pruned + W4A8 通路**：`libvpipe.0.dylib`（`0.1 / 9db5dd7*0`，11-14 构建）`strings` 命中 `w4a8_to_i8` / `w4a8_convrot_dequant` / `asym_w4a8_int8` / `h3_adaln_pruned_f16` / `h3_adaln_pruned_res_f16` / 拒绝 16 宽原文；上游对应 commit `41d2789`（11-12）早于 build 日 → **已编译进去，P44 无需重编译** | `strings` + `git log -S` | 2026-11-25 | **K171 升级为「发布二进制也通」**；「本机不支持 pruned/W4A8」注销 |
| **K179** | ★★★ **Kijai `pruned_w4a8_mixed` 是本机最小可塞候选**：ref2va **11,770,657,048 B（10.96 GiB）** / fl2va 12,540,858,008 B；50 块、`[1025,8]`、AdaLN F16、**200 w4a8 + 8 int8_tensorwise**（token_refiner）。vs Comfy-Org int8 pruned 19.53 GiB → **少下 9.20 GB** | HF Range + tree | 2026-11-25 | **P44 下载量砍 47%**；磁盘余量 16 GiB → 25 GiB |
| **K180** | ★★ **同家族两种量化记录布局**：ref2va 每层旁挂 `.comfy_quant`（U8 tensor）；fl2va **只在 header `_quantization_metadata`**；本机两路都能读（`fp8-layout.cc:79-121`） | 两头对照 + 源码 | 2026-11-25 | 「同名不同构」**第三次**；判格式须双处并查 |
| **K181** | ★★★ **FastH3-VSA 权重已落地（21.33 GiB／1082 tensors，250 层 int8，每块 +`to_gate_compress` `[7168,5376]`）但本机整文件拒绝**：`grep gate_compress`=0，`untranslatable_tensor()` 全拒；上游 **issue #56**（15 文件 746 行，**Able to merge 34 天**，0 评论）失败原因逐字一致 | HF 头 + 源码 + issue #56 | 2026-11-25 | **缺口分级**：VSA = 权重齐 + PR 齐 + 只差合入（**不需改 kernel**） |
| **K182** | ★ 官方仓 11-24「误合 PR #112 → **12 分钟** revert」；非技术变更，权重零影响 | HF commits | 2026-11-24 | 纪律：`lastModified` ≠ 新权重，须看 tree sha/体积 |
| **K183** | ★ Comfy-Org 官方镜像 `model_patches/` 已收 H3 ControlNet Union 四档（8.38/4.53/4.22/2.30 GB）；本机支持仍 **0** | tree + grep | 2026-11-25 | 生态地位升级（此前仅 alibaba-pai 原始仓） |
| **K184** | ★ 社区「latent 域时间修复」独立赛道（17 帧块运动检测 + 局部 2×/3× 膨胀后二次采样，不解码到像素）；本机无对应 stage | HF README | 2026-11-24 | **待复现**；与像素域超分不同层 |

**更正**：上轮「ModelScope 的 `pruned/` 是空目录」**作废** —— `repo/files` 不递归，按 `Root=pruned` 查四个文件全在（含 818,925,468 B），与 HF 同字节。

**本轮实验**：无（生成测试与零下载实测均无新增；读头结果直接并入 K179/K181）。P44 需 60+ min 连续窗，本轮 90 min 内无法安全跑完 sync + release。

## 每日知识增量（2026-11-25 04:30 · 第 29 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 29 轮；主报告对应第 **18.38** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 5 次完整链路闭环）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K168** | ★ 上游第 5 日静默（**口径修正**）：HEAD a6a1f53，距 `commit.author.date 11-23T09:54:27Z` **1.77 天**（上轮「满 2 天」偏早）；release **v0.1.110 落后 24 天**；issue 14 全开（无一条 updated 晚于创建日）；PR=0；269 star / 36,920 KB | GitHub API 全套 | 2026-11-25 | 零增量；时间口径改为「距 HEAD commit N.NN 天」 |
| **K169** | ★★★ **LightX2V「Turbo Fusion」融合适配器**：LightX2V cm2200 ×1.0 + Pika Ref2VA Flex ×0.4 + Larry v4 step-600 EMA ×0.4 → **单个 LoRA**，4/8 步共用配方；8 变体（Full 3.78 GB / ComfyUI 5.21 GB / Lite-r32 665 MB / pruned-lite 818 MB）；**Euler + video shift 12 + audio shift 3** | HF 模型卡 + tree API + ModelScope | 2026-11-24 | **★ 与本机现役冲突**：`dance-woman-768p` 用 shift **6.0** → 不可原样换槽（P44） |
| **K170** | ★★★ **Fusion 三布局权重头零下载实测**：Full=`[32,2688]` AdaLN（完整模型）+ `[96768,32]`；ComfyUI 777 tensors（qkv `[960,5376]` 块对角 + 每模块 alpha）；**pruned = `[32,8]` + `diff_b [96768]` F32** | HF Range | 2026-11-25 | pruned 恰好是**本机支持的 8 宽** |
| **K171** | ★★★ **本机加载 Fusion-pruned 的三道门均通**：① `bind_pruned_adaln_` 仅 `c.pruned()` 时调（`.cc:4834/4897`）；② `.diff_b` 靠 `file_touches` **子串匹配**命中 `.diff`（`runtime-lora.cc:890`），`[96768]==D` 过校验（`:4537`）；③ `.alpha` 是每模块标量。**唯一硬条件 = DiT 必须 pruned**（released 基座会静默丢弃 AdaLN 分支） | 本地源码 + K170 头 | 2026-11-25 | **K163 收窄**：拒的是 16 宽，不是 pruned |
| **K172** | ★★ Comfy-Org pruned 体积：`ref2va_pruned_int8_convrot` **19.53 GiB** / fp8 19.52 / bf16 37.46 / w6a8 14.89（按名拒绝）；对照未剪枝 int8 31.70 GiB、bf16 61.72 GiB | HF tree API | 2026-11-25 | P44 的确定下载量 |
| **K173** | ★★ 本机 `docs/MINIMAX-H3.md:2529-2600` 已把 pruned 写成**一等支持**（`adaln_t_table 1025×8`、`[96768,8]`、无 SiLU、f32 求和）并规定三类 LoRA 处理（转换过/全模型训练经基 U 搬移/改时间嵌入走 released MLP） | 本地 docs（d72c22f） | 2026-11-25 | **推翻 K157 的一半**：不是「不认 pruned」 |
| **K174** | ★ `model-catalog.cc` 仍无 pruned DiT 条目（全文仅 1 处 `pruned`，是注释）→ pruned 只能手工 `hf_dir` | 本地源码 `:2502` | 2026-11-25 | K157 保留（catalog 层） |
| **K175** | ★ Fusion Lite r32 = QR-product truncated SVD，保留谱能量 98.41%/97.80%，**卡面自注「权重空间统计，非感知质量」** | HF 模型卡 | 2026-11-24 | 单指标不可作结论（与本机双判纪律一致） |
| **K176** | ★ 社区自建融合成惯例（11-24 六小时 ~15 个 H3 仓库，两个 pruned+fused 各 400+ 下载）→ **默认按 pruned 基座发布** | HF 搜索 API | 2026-11-24 | 二手，待复现；生态信号 |
| **K177** | ★ H3-Tiny 仓现状：HF 12 文件 / 14,156 下载 / 22 likes / lastModified 11-24T11:53；**ModelScope 无此仓**（record not found） | HF + ModelScope API | 2026-11-25 | K150 的 HF↔MS 逐位比对不适用 Tiny（单源） |

**本轮实验**：无生成实验；有零下载文件级实测（K170/K171，3 个头 + ~230 KB JSON，<3 min / 0 磁盘）。P44 需 20.97 GB + 0.52 GB 下载 + 29 min 生成 → 超预算，登记下轮首选。新增 **P44**。

## 每日知识增量（2026-11-25 02:30 · 第 28 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 28 轮；主报告对应第 **18.37** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 4 次完整链路闭环）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K160** | ★ 上游第 4 日静默：HEAD a6a1f53（pushed_at 11-23T11:20:51Z，**满 2 天未动**）；release **v0.1.110 落后 24 天**；issue 14 全开；PR=0；269 star / 36,920 KB（逐位同上轮）；docs/ 无 H3-Tiny | GitHub API 全套 + 本地 docs grep | 2026-11-25 | 零增量；并首次确认上游 `pruned` 标志**不区分** 50 块/42 块 |
| **K161** | ★★ H3-Tiny INT8 ComfyUI 权重正式发布（`408d92a`，11-24 11:51，+198）：17B Ref2VA/FL2VA/FewStep **各 18.1 GB**、14B OKD **15.1 GB**；W8A8+ConvRot group 256；H200 1344×768×243f DiT **~17 GB** 且速度≈bf16 | GitHub commit + HF 页 | 2026-11-24 | 补全 K155，给出确定下载体积 |
| **K162** | ★★★ **权重头零下载实测**（Range 只读 81496B header）：42 主块（0–41）、`adaln_t_table **[1025,16]**`、`adaln_proj.linear.weight [96768,16]` F32；14B INT8 FFN **[5376,9984]**（bf16 为 9792）；FewStep **无 t_table**，改双段 `.linear_1 [8,2688] + .linear_2 [96768,8]` | HF resolve + HTTP Range | 2026-11-25 | 首次拿到候选权重真实结构；方法可复用（P43） |
| **K163** | ★★★ **本机 pruned AdaLN 硬 gate**（不是缺 catalog）：`.cc:830` 要求 `time_dim == 8`，而 `time_dim` 取自 `adaln_t_table` 第 2 维（:692）→ **[1025,16] 加载即 fail**；Metal kernel `h3_adaln_pruned_f16` 亦硬编 `k<8`/`t*8` | 本地源码 + K162 头 | 2026-11-25 | **升级 K157**：根因是曲线宽度与低秩分段，P42 前置重写 |
| **K164** | ★ 14B INT8 与 bf16 **不同构**：9984 vs 9792（9792 非 256 倍数 → ConvRot 对齐 pad） | K162 头对照 | 2026-11-25 | 「INT8 = bf16 量化」假设失效，shape 比对纪律 |
| **K165** | ★★ 官方 pruned（50 块 / `[1025,8]`）与 Tiny17B 在 qkv/out_proj/fc1/fc2 **逐形状一致**，仅差「块数 50→42 + 曲线 8→16」 | HF 头对照 | 2026-11-25 | 给出上游采纳时的精确改动边界 |
| **K166** | ★ H3-Tiny 走 **50 步 + simple + 无 CFG + 不叠 turbo LoRA**；few-step 用 `linspace(1,0,steps+1)` @ **video shift 12**、默认 6 步 | README + comfyui/__init__.py | 2026-11-24 | 与本机 4/8 步不同赛道，禁止跨赛道比速度 |
| **K167** | ★ LightX2V `8bbaabd`（#1735，11-19）：RelayVSR x4 支持显式输出画布，动机即「H3 16:9 768P = 1344×768 两轴倍率不同」 | LightX2V commit | 2026-11-19 | 生态印证；本机 relayvsr-upscale 无此参数，需串 resize |

**本轮实验**：无生成实验；但有**零下载文件级实测**（K162/K164/K165，HTTP Range 读权重头，<2 min / 0 磁盘）。因 K163 已判定即使下 18.1 GB 也无法加载，下载无意义。新增 **P43**（零下载权重头核验常规化）。

## 每日知识增量（2026-11-25 00:30 · 第 27 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 27 轮；主报告对应第 **18.36** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 执行（第 3 次完整链路闭环）。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K155** | ★★ H3-Tiny 剪枝家族：AdaLN rank-8（13.0B/33.1B）+ 删 8/50 块（6–11/13/15）+ FFN 14336→9792 + OKD → 17B/14B；**17B 不训练可用**，few-step 默认 6 步；INT8 ConvRot **18.1 GB**（H200 DiT ~17 GB VRAM） | GitHub/HF `H3-Tiny` | 2026-11-24 | 权重压缩再添一族；本机仅 INT8 有磁盘可行性 → **P42** |
| **K156** | ★★ 官方投入不对称：4 步线 **v1.3（10-20）后 36 天冻结**；8 步线 **v1.2（11-12）结构性变更**（1,383,677,808→1,543,291,302 B，+11.5%）；README 11-24 单独更新仍 ⭐ 推 8 步 v1.2 | ModelScope 文件 API + HF 卡 | 2026-11-25 | 修正 K150「v1.3 即终版」→ 仅对 4 步成立；**8 步 v1.2 不可换槽** |
| **K157** | ★★ 本机 `model-catalog.cc` 无 H3-Tiny / 无 H3 causal 条目（`tiny` 全是 TAE 预览解码器） | 本地源码 | 2026-11-25 | **「社区有」≠「vpipe 能用」**（第 28 轮 K163 升级为 loader 硬 gate） |
| **K158** | ★ LightX2V #1749：causal 流式 `audio_latest_chunk_num=9`（视频仍 2），`kv_cache_max_t_rope` 7→9；仅影响 6 个 realtime_768p 配置 | PR diff | 2026-11-23 | 音频长期连贯性优先；本机无 causal 能力 |
| **K159** | ★ ComfyUI #17940：MPS 不支持 `padding_mode="border"` → clamp[−1,1] + `zeros`（bilinear+align_corners 下等价） | PR | 2026-11-23 | **可迁移的 MPS 绕法**（自研 warp/光流算子可套用） |

**本轮实验**：无（时间预算优先最小闭环）。P42/P40 均超预算或受阻。

## 每日知识增量（2026-11-24 06:30 · 第 26 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 26 轮；主报告对应第 **18.35** 节。
> ★ 本轮由 **P39 launchd + 无头 CLI** 实际执行（非主对话代跑），是 P39 方案的首次完整链路闭环。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K148** | ★ 上游第 2 日静默：HEAD 仍 a6a1f53；release **v0.1.110 落后 main 22 天**；issue 14 全开；**PR=0**；266 star | GitHub API 全套 | 2026-11-24 | 零增量，K135/K115 延续 |
| **K149** | ★★ a6a1f53 统计口径冲突：上轮记「85 文件 +17617」，本轮 detail API = **total 20003 / +19494 / −509** | commits detail API | 2026-11-24 | 不改历史正文，统一改引 detail 口径 |
| **K150** | ★ 权重仓量化：**1,793,937 下载 / 1,235 likes / 75.8 GB / 30 文件**；lastModified **11-16** → **无 v1.4** | HF api | 2026-11-24 | 印证「v1.3 为终版」，8 天无更新 |
| **K151** | ★★ 4 步 v1.0–v1.3 的 768p bf16 **LFS size 全部 = 1,383,677,808 B**（sha 各异）→ 字节同构，**可原槽 A/B 不改配方**；fp8 精确 34,023,114,720 B | HF tree API | 2026-11-24 | P40 前置成立；解释 18.21 互换可行 |
| **K152** | ★★ 社区「4 步不够」（非官方）：作者推荐 >4，larryvrh 称 6–8 更佳、ModelTC 示例默认 8 步；5080 单机 1035→487→193 s；核心指标 time-per-usable-clip（5× 只兑现 2×） | minimax3.com | 2026-08-15 | **与本机 18.21 静态结论冲突** → 「4 步画质不降」须限定「静态/慢运动」，待复现 |
| **K153** | ★★ DWD 原论文 arXiv **2611.22287**（Stanford，11-17）：Wan **warping error −23%**；ImageNet **FID 1.55→1.43**；仅微调末几 block + 线性 head | arXiv abs | 2026-11-17 | 印证 K117/K129；为 P36/P37 提供降本依据 |
| **K154** | ★★★ P39 对照实证：**04:30 槽流中断失败（cb_exit=0 假成功，兜底正确）/ 06:30 槽全链路成功**；`ps` 中同命令行子进程是**看门狗 shell** 非双开 | 本机 logs | 2026-11-24 | K147 防御有效；新增 P41（流中断自动重试） |

**本轮实验**：无（时间预算优先最小闭环）。**唯一可复现项 K151 已登记 P40**（需 1.38 GB + 29 min，超预算）。

## 每日知识增量（2026-12-05 06:30 · 第 63 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 63 轮；主报告对应第 **18.63（06:30 槽 · 第三批）** 节。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K493** | ★★★ RelayVSR **15 帧周期脉动 = 窗口结构的必然产物**（`window` 默认 16 ⇒ 周期 `window−1`）；两处文档独立陈述（「one frame in every fifteen」/「a keyframe every `window − 1` frames」） | 本机 `docs/RELAYRVS.md` + stage 注释 + `p29_results.json` | 2026-12-05 对账 | **反判**：把 P24/P33/P29 的「疑似模型缺陷」改判为「分块参数」；判据由「峰值」改为「周期数」。登记 **P143** |
| **K494** | ★★★ ComfyUI **#18060 新失效形态「部分层逃逸 ops」**：`mixed_precision_ops` 传入却在 `vae.py` 被模块级 `disable_weight_init` 覆盖，`EncoderFCN3D` 在 `operations` 之外、`H3ImageVAE.__init__` 不转发 ⇒ 量化声明为真、执行全精度、**不报错** | ComfyUI PR #18060 | 2026-11-30 | **量化失效分三层**：文件层（K485 半量化件）→ 执行层（本条）→ 后端层（K498） |
| **K495** | ★★ ComfyUI **#18032 `handles_tiling = True`** 让 H3 VAE 自带重叠时间片分块、**绕过框架层多卡 tiled 执行**；与本机「15 tile / union 1.88× 实际像素 / 88% 重叠」同构 | ComfyUI PR #18032 + 本机 VAE 注释 | 2026-11-27 | 印证：24 GB 邻域的**共同最优点**是「自己分块 + 付重叠税」，非实现水平差 |
| **K496** | ★★ ComfyUI **#18086**：24 GB 卡 Dynamic VRAM 把 TE 钉在 GPU 不释放，DiT 全量 offload，**9m43s 零进度** | ComfyUI issue #18086 | 2026-12-01 | 失败模式不是「装不下」而是「**先占的没还**」⇒ 次序问题与换编码器（P46）并列 |
| **K497** | ★ ComfyUI #18024 `CUDA error: device not ready`（`SamplerCustomAdvanced`） | ComfyUI issue #18024 | 2026-11-27 | 环境类；本机无 CUDA 路径，仅登记 |
| **K498** | ★★ sd.cpp **#2524**「INT8 dot 只在 BLAS 不支持该 shape 时 fallback」（12-04T17:17 合）+ #2516 W4A4 走共享 INT8 GEMM | sd.cpp commits | 2026-12-04 | 静默 fallback 使「开了 i8 没变快」不可观测 ⇒ 登记 **P144** |
| **K499** | ★ lightx2v **#1776** 称 H3 video VAE decoder「1.8k–2.7k tokens, **32 heads × 64**」；本机 `metal-minimax-h3-video-vae.h:61-63` = `dim 2048 / n_heads 32 / head_dim 64` 逐字同；后端名 `aiter_attn/sage_attn2/flash_attn3/minimax_h3_xpu_cute` 本机 grep **全 0** | lightx2v PR #1776 + 本机头文件 | 2026-12-01 | 几何常数跨源同值；**后端名不可跨平台搬运** |
| **K500** | ★ lightx2v **#1772** 把 LoRA 上投影累加进 base GEMM 输出；本机 `lora-fusion.cc` 是独立 buffer（`grep accumul|beta|gemm` = 0） | lightx2v PR #1772 + 本机 | 2026-12-01 | 优化方向（非缺口），本机 ATP 路径收益估计 <5% |
| **K501** | ★ ModelScope Turbo **逐名逐字节 11 日零变化**：31 项 / **27** safetensors / 75,804,462,395 B | ModelScope `repo/files` | 2026-12-05 | 印证 K293/K307；**口径纠正**：早期「26 件」是计数口径差（不含两件不带 `768p` 的 `_bf16`） |
| **K502** | ★ 上游判活：`pushed_at 12-03T03:46:49Z`（**42.7 h**）、HEAD `fa556eb8`、H3 代码最后变动 `493bea89`（**61.6 h**）、release **33.5 天**、issue 自 #58 起算 **26.6 日**、open PR 0、star 287 | GitHub 四 API | 2026-12-05 | 延续 K436 两时钟；★ 新口径「issue 第 N 日」须写明起算点（#59 起算仅 18.9 日） |

**本轮实验**：无（增量全为零下载可判，且磁盘 **3.5 GiB 可用 / 100% 已用**，破 15 GiB 红线）。新增 **P143 / P144**，**K493 反判一条既有负面结论**。

## 每日知识增量（2026-11-22 01:00 · 第 21 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 21 轮；主报告对应第 **18.23** 节。

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K111** | ★★ 上游 HEAD → `d347808`（2026-11-21）：DeepSeek-V4.1 GGUF 视觉输入 + Pillow 精确 bicubic。纯 LLM/VLM 侧，视频线零变化 | GitHub API | 2026-11-21 | 本机 build 落后基准更新为 d347808 |
| **K112** | ★★★ h3.c 对比表进 README 门面：960×544/124f/6 步 bf16 三机全胜，**M5 Pro 24GB：5m29s vs 7m11s（快 24%，本机同档）** | 上游 README @ d347808 | 2026-11-21 | 印证+扩展第 14 轮 K57；本机 6m38s 实测同量级 |
| **K113** | ★★ h3.c 表历史上有过口径刷新（7703614，2026-08-19 旧值无 M5 Pro 行）→ 引用必须带 commit/日期 | commit 考古 | 2026-08-19 | 上游性能数字是活的，禁止无版本引用 |
| **K114** | ★★ h3.c 在 16/24GB 机需 `--ssd-streaming`（bf16），int8 需全驻留 → 与 vpipe 统一内存流式是两种架构 | 上游 README | 2026-11-21 | 跨运行时只能比 bf16 口径 |
| **K115** | ★ #59 上游已实现（d72c22f）但未关 issue（open/0 评论）→ issue 状态维护滞后于代码 | GitHub API issues | 2026-11-22 | #55–59 零回复维持；新增「关闭滞后」观察 |
| **K116** | ★ HyperFlow H3 Flash 社区面复验（13.7B 剪枝权重路线，与 vpipe 全量 33B+适配器不同族），无新事实 | webdiga 等 4 源 | 2026-11 | 固化「权重压缩 vs 步数蒸馏」区分纪律 |

## 每日知识增量（2026-11-21 17:26 · 第 20 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 20 轮；主报告对应第 **18.20** 节。

### 本轮三条主线

1. **上游静默被打破**：`d72c22f`（2026-11-20，114 文件 +50265 行）——RelayVSR 2×、H3 调度器栈大改、PDD 自定义采样。K84「短期无官方补丁」作废。
2. **P28 实验**：scheduler 端口（iport 4）对 H3 生效判决 + 跨 build 锚点陷阱。
3. **本地树快进 + 重编译**：33cda00 → d72c22f（`0.1 (d72c22f*0)`，软链农场 /tmp/vp28）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K90** | ★★★ 上游新 commit `d72c22f`，静默期结束 | GitHub API | 2026-11-20 | 重心回到「核心追更 + 插件」双线 |
| **K91** | ★★★ RelayVSR 原生 2×（issue #59 落实）；ComfyUI int8 档 4.3 GB；2× working set 按「输出」计 → 960×540→1080p 仅 7.8 GB | RELAYVSR.md + diff | 2026-11-20 | **2×→1080p 在 24 GB 舒适** → P29 候选实验 |
| **K92** | ★★★ scheduler-select 新增 normal/sgm_uniform/beta/linear_quadratic；H3 真读 iport 4；shift 由 model config 的 `schedule_shift` 决定 | scheduler-select diff | 2026-11-20 | σ 轨迹第三入口成型 |
| **K93** | ★★ `lcm` ≡ `dmd`（上游官方确认） | minimax-h3-denoise diff | 2026-11-20 | ✅ 印证 P18 |
| **K94** | ★★ PDD 开放 sigmas/scheduler/sampler + `step_head_of` | MINIMAX-H3.md | 2026-11-20 | H3-Image 对照入口打开（磁盘仍阻塞） |
| **K95** | ★★ TaoMate-H3 适配器进 TP rank（当普通 LoRA 切分） | transformer.cc diff | 2026-11-20 | 跨机 TP + adapter 可行 |
| **K96** | ★ top-p 部分排序（~10ms → 前缀） | sampler.cc | 2026-11-20 | 文本侧提速 |
| **K97** | ★ 长提示词 band 化（4dc36b7）进本机 build | commit msg | 2026-11-16 | P28 换轨迹的可能原因之一 |
| **K98** | ★★★ **跨 build 锚点作废**：33cda00 配方跑 d72c22f 与历史锚点逐位不同（首帧 SSIM 0.344 = 换场景）；d72c22f 自身确定性成立（复跑逐位相同） | P28 实验 | 2026-11-21 | **修订 13.2**：锚点只在同 build 内跨轮次有效 |
| **K99** | ★★ **P28 判决**：scheduler 端口生效；sgm_uniform HF jitter −3.77%（vs dmd −12.8%，不作为沸腾解法）；σ 细扰同场景（首帧 SSIM 0.952） | P28 实验 | 2026-11-21 | **修订 13.9**：σ 网格差是连续谱 |
| **K100** | ★★ d72c22f 默认 denoise 不再打 echo 行（接端口才打） | 日志对照 | 2026-11-21 | 回显核对要按版本 |
| **K101** | ★ 社区实测面：16GB mini 流式跑通 / M5 Ultra 1m35s@960×544 / Mac 比 4090 慢一个量级 / H3 License 排除美欧英韩（大陆合规） | 4 源 | 2026-11 | 印证本机 24 GB 定位 |

## 每日知识增量（2026-11-20 20:30 · 第 19 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 19 轮；主报告对应第 **18.19** 节。

### 本轮三条主线

1. **上游静默期延续**：主仓库 `4dc36b7` (2026-11-16) 至今已维持 4 天零增量，证明核心逻辑已进入极其稳定的 ABI 冻结期。
2. **插件生态深度盘点**：针对 `vpipe-sensenova-u1.5` 与 `vpipe-ming-image` 进行 ABI 兼容性与加速特性对账。
3. **M5 性能上限确证**：从官方插件测试中提取了 M5 Pro 的 `i8_gemm` 理论收益（1.46x 投影层加速）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K84** | ★★★ **上游 HEAD 4 日未动**：维持在 `4dc36b7`。实验室应假定短期内无官方 Bit-for-bit 补丁，继续维持 `autotune:false` 纪律。 | GitHub API | 2026-11-20 | **战略建议**：重心全面转向「插件适配」而非「核心追更」。 |
| **K85** | ★★ **ABI 8 契约锁死**：SenseNova 与 Ming 插件均要求 **ABI 8**。旧版主机（ABI 2/4/5）将因 `ABI mismatch` 拒绝加载。 | 插件 README | 2026-11-20 | **环境核验**：实验室本地 build `33cda00` 需确认其 ABI 槽位（推测为 8）。 |
| **K86** | ★★ **i8_gemm 的 I/O 隐身效应**：M5 上投影层加速 1.46x，但端到端不显示（55s vs 56s），因 33GB 权重流播受限于磁盘/内存吞吐。 | `vpipe-sensenova-u1.5` | 2026-11-20 | ✅ **印证 §18.14**：纯算力优化在 24GB 机器上的边际收益有限。 |
| **K87** | ★★ **Ming-Image 透明通道契约**：该插件通过 prompt 固定前缀（如 `RGBA, 4-channel`）触发 VAE 4 通道逻辑。 | `vpipe-ming-image` | 2026-11-20 | **新增能力**：为实验室开启「设计类/透明背景」生成路径。 |
| **K88** | ★ **Issue #55 零回复确认**：开放 32 天，依然无官方人员介入。 | GitHub Issues | 2026-11-20 | ✅ **确认**：实验室自建的 σ 网格公式与 `dmd` 判决是目前唯一的定量依据。 |

## 每日知识增量（2026-12-11 02:30 · 第 72 轮收尾槽）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 72 轮（02:30 段）；主报告对应第 **18.72b.1–18.72b.6** 节。检索 02:48–03:00（约 12 min）。**0 权重全量下载 / 0 生成 / 权重目录 0 写入**（2 个 safetensors 头 79 KB + 8 个 4 B alpha 切片 + 源码/JSON 阅读）。

### 本轮三条主线

1. **`issue #60` 由提问者自己关闭**（12-10T17:27Z，「resolved in latest release 27」）⇒ 00:30 槽的「版本落差」判定被实测确认，**open_issues 回到 14**（K580）。
2. **「无记录的 int8 件」成为新门槛维度**：`Janishar/MiniMax-H3-Image-int8` 的 `__metadata__` 与 README 都把编码写得很全，但本机 `scan()` 只认 `comfy_quant` / `_quantization_metadata` ⇒ `format_of("I8")=kNone` ⇒ **按名拒绝**（K581）。
3. **ReFrame 修补 LoRA 是「能绑不能用」的典型**：kohya 拼写 200 模块 × rank-32 × alpha 32.0 全对，本机 `inpaint` 零命中（K583 → P161）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K580** | ★★★ `#60` 被提问者本人关闭（「resolved in latest release 27」），open_issues 15→**14** | `issues?state=all` + `/comments` | 2026-12-11 | 「版本落差」判定获确认；**「issue 只增不减」假设作废** |
| **K581** | ★★★ 无 `comfy_quant` 记录的 I8 件（helm_int8 / torch-bf16scale / 每层 per-row F32 scale）在本机 `scan()` 按名拒绝 | HF header 实读 + 本机 `fp8-layout.cc:315/415` | 2026-12-10 | **门槛 = 记录层，不是 dtype**；判件第一步查 `comfy_quant` |
| **K582** | ★★ 同作者 `MiniMax-H3-int8` 只有 `.gitattributes` ⇒ **仓在 ≠ 件在** | `siblings` | 2026-12-10 | 数 `.safetensors` 而非数仓 |
| **K583** | ★★ ReFrame LoRA：596 MB / 600 张量 / 50 块 × 4 模块 / rank 32 / alpha 32.0 ⇒ mul≡1.0；kohya 拼写本机认 | header + 8 alpha 切片 | 2026-12-10 | **能绑 ≠ 能用**（本机无 inpaint）；登记 P161 |
| **K584** | ★★ LightX2V #1797 `text_encoder_resident_blocks` = **等距索引**；本机是「前缀连续 pinned + 按字节预约」 | PR diff | 2026-12-10 | 同诉求不同切法，不登记缺口 |
| **K585** | ★ sd.cpp #2577 的 12 个 H3 `.dgl` **全 modified**（只加 `@input/@output` 标注） | `files[].status` | 2026-12-10 | **commit message 动词不可信** |
| **K586** | ★ 快照：ModelScope diff=**0**（可判零变化）；HF 5,545,429 dl / 7,097 like；vpipe `4dcea1d6` 未前进 / open 14 | 三处 API | 2026-12-11 | 72→73 有可 diff 基线 |

## 每日知识增量（2026-12-11 00:30 · 第 72 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 72 轮；主报告对应第 **18.72.1–18.72.6** 节。检索 00:48–01:05（约 17 min）。**0 权重全量下载 / 0 生成 / 权重目录 0 写入**（只读 ≈2.9 MB 文本：3 份 H3 文档 + 4 份 `transformer.cc` + 3 版 `generate-video-stage.cc` + 2 版 `plugin-abi.h` + DWD README）。

### 本轮三条主线

1. **「上游静默」当日作废**：`pushed_at` 12-05→**12-10**，HEAD 两级跳（`395c86f5` 12-07 → **`4dcea1d6` 12-10**），release v0.1.110 → **v0.1.130**。但 **v0.1.130 的 tag 指向 `395c86f5`，不含 12-10 那级**（K570）。
2. **三条能力缺口暴露在本机**：`keyframes_with_references`（参考与锚帧不再互斥）、`minimax-h3-parts/1`（分件目录）、`audio_sigmas`（音频独立网格）——本机 grep 全 0（K571/K573/K574）。
3. **issue `#60` 有确定答案**：`ane_int8` 在 v0.1.110 不存在、且 `ane_stageable_()` 硬拒 `kI8`/`kW4A8`，日志原文可逐字定位到源码行 ⇒ **版本落差，不是 bug**（K577）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K570** | ★★★ 上游两级提交 + release v0.1.130；**tag 指 `395c86f5`，不含 12-10** | GitHub commits/releases/refs | 2026-12-11 | 「上游静默」「release 落后 38 天」作废；引能力必注 commit |
| **K571** | ★★★ `keyframes_with_references` 打破「参考×锚帧互斥」；布局改为参考块后插锚帧行 | `docs/MINIMAX-H3.md` diff | 2026-12-07 | **「没槽位」= 不能原地支持，不是不能支持** |
| **K572** | ★★★ 该布局两分区都没训过：末帧 28.0 dB / guide 25–26 dB / 首帧仅 12 dB | 同上新节 | 2026-12-07 | 按槽位分别定量，**不可外推**；登记 P158 |
| **K573** | ★★ `minimax-h3-parts/1` 三键：设了就只用那里、找不到加载期硬失败 | diff + `plugin-abi.h` | 2026-12-07 | 与 P141「找不到必须响亮」同向；P160 |
| **K574** | ★★ `audio_sigmas` 音频独立网格：同点数、必落 0、起点≥1；feature `sigmas-as-run/1` | diff + `sigmas-as-run.h` | 2026-12-07 | 本机只有输出无输入；P159 |
| **K575** | ★★★ DWD UltraFrame 2.55 GiB/524 张量，refine 用 pixel head 直出、**VAE 不加载**；fast/cinema/draft = 2+1/3+1/1+1；**shift 12/6** | HF README + 文档新节 | 2026-12-10 | DWD 整条链上游已做完；**音频 shift 无全局值** |
| **K576** | ★★ 混拼写 / 因子存 int8 或 NVFP4 ⇒ **按名拒绝**；`lora_scale` 必 1.0 | 同上 | 2026-12-10 | 加固 P44 选件纪律 |
| **K577** | ★★★ `#60` = 版本落差：`ane_int8` 在 v0.1.110 计数 0、`ane_stageable_()` 硬拒 `kI8`/`kW4A8`（日志逐字命中），`4dcea1d6` 已放行；M4 Pro 1.65×@0.0048 | 两版源码 + 文档 | 2026-12-11 | issue 可答；升级到 ≥v0.1.130 |
| **K578** | ★ sd.cpp #2558 Sol-Attn+INT8、#2559 LoRA 改名 `merge`/`forward` | PR | 2026-12-09 | 术语对照（published vs forward） |
| **K579** | ★ ModelScope 31 项 / **75,804,462,395 B**（比上轮 +27,681 B，无旧快照故拒判零变化）；HF 5,545,429 dl / 7,091 like | API | 2026-12-11 | 快照纪律正向收益 |

## 每日知识增量（2026-12-08 04:30 · 第 70 轮）

> 本节由夜间自动任务累积写入（**只追加**）。完整版见 `vpipe-daily-knowledge.md` 第 70 轮；主报告对应第 **18.70.1–18.70.6** 节。检索窗口 04:30–05:00（约 30 min）。**0 权重全量下载 / 0 生成 / 权重目录 0 写入**（8 件 Range 头 + 312 段 × 8 B alpha Range）。

### 本轮三条主线

1. **P156 结案**：full 8 步件逐模块 `.alpha` 是 BF16 随机噪声（≈±0.01），`alpha/rank≈1e-4` ⇒ raw full 件喂本机等于空转（K560）。
2. **P44 选件定案**：`*_comfyui` 镜像件把 alpha 重写成 ≡rank（259/259 实测），是「两套 alpha 约定的规范化器」；raw 件反过来不是（K561）。
3. **判仓动作的时间口径**：`pushed_at` 才是硬时间，commit author date 会被原提交时间污染（K562）。

### 逐条新增知识

| # | 知识 | 来源 | 日期 | 对既有结论的影响 |
|---|---|---|---|---|
| **K560** | ★★★ full 8 步件 363 个 `.alpha` 为 BF16 随机噪声 ≈[−0.020,+0.018]，本机 `alpha/rank` ⇒ 缩放 ≈1e-4 | Fusion `8step_v1.0.safetensors` 多段 Range | 2026-12-08 | P156 结案：raw full 件禁止直喂 |
| **K561** | ★★★ `*_comfyui` 镜像 alpha≡rank（259/259），metadata 自述 `alpha_policy` | 4 个 comfyui 件头 | 2026-12-08 | P44 选件定案为 comfyui 件 |
| **K562** | ★★ `diffusion_model.*` 前缀跨 4 仓 3 义；Larryvrh 仓 `pushed_at=2026-08-14` | 三仓 API | 2026-12-08 | 判仓动作须用 pushed_at |

## 通用注意事项（每次任务都要遵守）

1. **重任务串行**。本轮实测：并行下载 66 GB 模型时，同期跑的生成流水线被杀掉（日志一切正常后无错消失）。下载结束后重跑即通过。
2. **磁盘下限 15 GiB**。低于这个数就要先清理。本轮实测下载到 14 GiB 时已很紧张。
3. **每个生成任务结束后立刻抽帧目检**，不要只看日志。日志正常 ≠ 画面正常。
4. **固定 seed**，便于对照。
5. **改完配置先核对四个必写项**：`save-video` 的 `output_url`、两路输入边、两个 stage 的 `frames` 一致、`i8_gemm: true`。
6. **每个结论都要有量化证据**（SSIM/PSNR + 第三方模型复核），不要只靠目视。
