# MiniMax-H3 官方提示词规范指南 (2026-11-20 固化)

## 1. 三字段核心结构 (Three Labeled Fields)
H3 是 CFG 蒸馏模型，**无负向提示词**。必须通过以下三个字段进行结构化控制：

### 1.1 integrated_multimodal_description
- **职责**：描述视觉画面、镜头运动、动作、人物对话及同步音效。
- **分镜切换**：除首镜外，后续分镜以 `At 00:XX.XXX, the camera cuts to...` 引导。
- **对话/歌唱**：使用 `(S1) [English] "Lines..."` 格式，(S1) 为稳定的人物 ID。

### 1.2 overall_soundscape
- **职责**：描述环境音（风、雨、车流）、物理动作音（撞击、脚步）、呼吸音。
- **注意**：不要重复 1.1 中已描述的对话或同步音。

### 1.3 non_diegetic_music
- **职责**：描述仅观众可见的背景音乐、配乐（Instrumentation, speed, rhythm）。

---

## 2. 动作描述「八阶段」法 (The Action Chain)
为了提升动作的连贯性，建议将主行动分解为以下阶段：
1. **Preparation**: 准备动作
2. **Trigger**: 触发点
3. **Acceleration**: 加速过程
4. **Primary action**: 核心动作
5. **Contact**: 物理接触/碰撞
6. **Reaction**: 反应/反馈
7. **Recovery**: 恢复状态
8. **Final state**: 最终状态

---

## 3. 官方镜头运动词典 (14 Motion Types)
描述应融入自然语言句中（如 "The camera pushes in with small amplitude at slow speed..."）：
- **缩放**: Zoom In / Zoom Out
- **推进**: Push In / Pull Out
- **平移**: Pan Left / Pan Right
- **横移**: Truck Left / Truck Right
- **仰俯**: Tilt Up / Tilt Down
- **垂直**: Pedestal Up / Pedestal Down
- **特技**: Arc Shot, Tracking Shot, Static Shot, Shake, POV, Roll.

---

## 4. 参考模式锚定 (Anchor Logic)
| 模式 | 锚定点 | 描述路径建议 |
|---|---|---|
| **I2VA** | 首帧 | 建立风格与构图，描述向后的演化 |
| **FL2VA** | 首帧 + 末帧 | 描述两点之间的合理演化路径 |
| **L2VA** | 末帧 | 描述如何收敛到最终画面的前置动作 |
| **Ref2VA** | 多参考 | 明确不变量 (Subject) 与变化量 (Action) |

---

## pi-H3 1.0 / 1.5 双版本契约（2026-12-06 增补）

**上游 2026-12-05（commit `bbfa4119`）发布 pi-H3 1.5 四个适配器**，与 1.0 四个**同仓并存**：

| 记录 | 步数 | 视频输出 |
|---|---|---|
| `Lakonik/pi-H3-4step-dwd` / `-2step-dwd` | 4 / 2 | 适配器自带像素头 |
| `Lakonik/pi-H3-4step` / `-2step` | 4 / 2 | 视频 VAE |
| `Lakonik/pi-H3-1.5-4step-dwd` / `-1.5-2step-dwd` | 4 / 2 | pi-H3 1.5：像素头（**推荐**） |
| `Lakonik/pi-H3-1.5-4step` / `-1.5-2step` | 4 / 2 | pi-H3 1.5：视频 VAE |

### 采样网格（两者不同！配错不报错、只画质差）

| 版本 | 步数 | 视频 sigmas | 音频 sigmas |
|---|---|---|---|
| 1.0 | 4 | `0.99654, 0.96445, 0.89930, 0.69565, 0` | `0.98630, 0.87151, 0.69065, 0.36364, 0` |
| 1.0 | 2 | `0.99377, 0.86534, 0` | `0.97552, 0.61635, 0` |
| **1.5** | 4 | `1, 0.96774, 0.90000, 0.66667, 0` | `1, 0.88235, 0.69231, 0.33333, 0` |
| **1.5** | 2 | `1, 0.85714, 0` | `1, 0.60000, 0` |

参数：1.0 `max_raw_t` 0.96@4 / 0.93@2、`final_step_size_scale` 0.6；**1.5 `max_raw_t` 1.0、`fss` 0.5**（2/4 步相同）。

### ★ 判版本：header 认不出，只能看权重

**1.5 的 safetensors header 与 1.0 完全一致**（同 8 张量、同 dtype、同键名），**只有权重不同**。上游的做法是取 `audio_proj_out.bias` 的 **64 字节算 SHA-256** 比对四个已知值（DWD 与 VAE-decoded 两种形态共用同一哈希）。

⇒ 实操：**看到 pi-H3 适配器先算这个哈希再选网格**；只看文件名会踩 `pi_h3_1_6_4step` 这类「名字像但没网格」的坑（上游对无网格版本直接拒绝，不借用他版网格）。

### 自建适配器的命名规则

步数 = 路径里**最后一个** `<N>step`；版本 = **同一文件名里紧邻步数之前**的版本 token（`1_5` / `1.5` / `1-5` / `v1.5`，**没有 token 即 1.0**）。自建 1.5 若不在名字写 `1_5`，必须在 model config 里显式给 `sigmas`。

来源：vpipe commit `bbfa4119` + `docs/MINIMAX-H3.md` diff（2026-12-05）。待复现：本机镜像 `d72c22f` 的 `grep pi_flow` = 0，整条链路未落地（P145）。

### pi-H3 DWD 全精度件可得性（2026-12-30 K872–K873 核实）

- ModelScope `Lakonik/pi-H3` **递归列目录**含 8 个 diffusers 全精度适配器子目录（`pi_h3_{1_5_,}{2,4}step[_dwd]_adapter/`）；`pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors` = **3,806,541,560 B / 456 张量全 F16**（含 `dwd_pixel_refiner.{blocks,register_tokens,feature_expand,first_frame_proj_out}`+`dwd_norm_out`+`proj_out`/`audio_proj_out`+342 LoRA），零 `weight_scale`/`comfy_quant` ⇒ 即 dylib 要求的全精度档，**非 INT8 ConvRot**。
- `vpipe --list-models` 已一等注册 `Lakonik/pi-H3-{4step,2step,1.5-4step,1.5-2step}{,-dwd}` + pruned 基座 `Comfy-Org/MiniMax-H3-FL2VA-pruned-bf16` ⇒ 无需手工拼装，按 registry `hf_path` 解析。
- **口径坑**：ModelScope `files` API 必须 `Recursive=true`，非递归只列顶层散件，会误判「无全精度适配器」。
