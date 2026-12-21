# -*- coding: utf-8 -*-
import io
p='/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/report/vpipe-后续计划任务-v2.md'
s=io.open(p,encoding='utf-8').read()

sec = u"""
### 4.13 第 95 轮（P206 结案 / P207 新登记）

| # | 项 | 内容 | 优先级 |
|---|---|---|---|
| **✅ P206** | **AdaLN bake 预算三态 + 烘焙是否改像素** | **R95 结案**。9 臂（A/A2/A3 默认三轮、B `=1`、C `=1+REBAKE`、D `=100`、E `=4096`、F `=1024`、F2 `=1024` 复跑），零下载约 12 min。**判决**：① 准入是「表 MB vs 预算 MB」**硬比较**——4 步 7 行需 **64 MB**，`100/1024/4096` 全 baked，`1` 被拒（K738）；② **被拒 fail-soft**：`AdaLN not baked (…would need 64 MB of tables, over the 1 MB budget…)`，**rc0 照常出片**（与 `minimax-h3-model-config` 的 fail-hard 相反）；③ **烘焙不改像素**：B/C vs A **8/8 帧 max=0**、mp4 同 441,238 B、只快 **111 s → 102 s**（K739）；④ **`footprint` 行是准入预指示器**（`21 GB / less 12 GB` = 过；`34 GB / less 0 GB` = 不过），出现在 denoise 之前（K739）；⑤ **`VPIPE_H3_REBAKE=1` 单次 pipeline 不可观测**，`kept from the last bake` 不 emit（K740）；⑥ **同配置离群臂必须复跑**：F 一次 mean 6.8–7.5，F2 同配置 max=0（本会话噪声底 0，K741）。产物 `logs/r95/*.log`、`out/r95-*.mp4`、`report/snapshots/r95/p206-adaln-bake-verdict.json`、`scripts/r95_adaln_bake.sh` | ✅ 已完成 |
| **P207 ★★（新）** | **多生成进程内验 `VPIPE_H3_REBAKE`** | R95 K740：单条 pipeline 只 bake 一次，`kept from the last bake` 永不 emit。**判据**：同一条 pipeline 里串**两个 `generate-video`**（或 webui 连跑两次），看第二次是否打 `MetalMiniMaxH3Transformer: AdaLN tables for these N steps kept from the last bake`，并记录第二次是否省掉 bake 时间（首次 bake 的开销可从 A vs B 的差里估）。**零下载，一臂约 3–4 min**（两次 24 帧短片）。 | ★★ |
| **P205（判据 ① 作废）** | HF 社区 repack 本机可行性 | R95 K742 纠正：`36shui6gao/minimax_h3_latent_upscaler_3d_fp16_V2` 与 `SOLRICKS` v1 **`lfs.oid` 完全相同** ⇒ 不是新件，**判据 ①（「本机有无对应 stage」）无需再验**（本机 `latent-upscale` stage 已在，`LatentUpscaleStage` 17 命中）。剩 ② NVFP4-Image / ③ mixed-NVFP4-3step 仍待复现（12–15 GB 级，磁盘受限）。 | ★（低） |
"""
anchor = u"\n### 执行顺序（v2 定案）"
assert anchor in s
s = s.replace(anchor, sec + anchor, 1)

# execution order line
old_order = u"  → P198 taomate_kv 默认落盘验证（**下一实跑候选**"
new_order = u"  → P207（新，零下载，多生成进程内验 `VPIPE_H3_REBAKE`）／ ✅ P206 AdaLN bake 三态（R95 结案）\n  → P198 taomate_kv 默认落盘验证（**下一实跑候选**"
assert old_order in s
s = s.replace(old_order, new_order, 1)
io.open(p,'w',encoding='utf-8').write(s)
print('ok')