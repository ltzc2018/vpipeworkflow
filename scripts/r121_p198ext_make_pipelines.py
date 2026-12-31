#!/usr/bin/env python3
"""R121 P198 extension: taomate_kv auto (disk 8-bit) vs memory, fixed seed 6, <d> dialogue prompt."""
import json, copy, os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS = "/Users/minichen/AI-Models/vpipe-workspace"
BASE = os.path.join(LAB, "pipelines/r117-p198-taomate.vpipeline")

PROMPT_D = (
    "integrated_multimodal_description: [Shot 1] Live-action, a waist-up shot of a young woman "
    "in a cream knit sweater at a sunlit desk, facing the camera, holding a matte ceramic mug at "
    "chest height. In a bright, unhurried mid-range voice, (S1) says: <d>[English] I just got this mug, "
    "and I love it.</d> She takes a slow sip and smiles at the lens.\n"
    "overall_soundscape: A quiet room, the soft knock of ceramic on wood, one sip.\n"
    "non_diegetic_music: N/A"
)

with open(BASE) as f:
    base = json.load(f)

for arm, kv in (("A-auto", "auto"), ("B-memory", "memory")):
    p = copy.deepcopy(base)
    st = {s["id"]: s for s in p["stages"]}
    p["id"] = f"r121-p198ext-{arm}"
    st["text-prompt"]["config"]["text"] = PROMPT_D
    st["minimax-h3-model-config"]["config"]["taomate"] = "auto"
    st["minimax-h3-model-config"]["config"]["taomate_kv"] = kv
    out = os.path.join(LAB, f"deliverables/r121/r121-p198ext-{arm}.mp4")
    st["save-video"]["config"]["output_url"] = out
    g = st["generate-video"]["config"]
    assert g["seed"] == 6 and g["autotune"] is False and g["i8_gemm"] is True
    assert g["width"] == 864 and g["height"] == 480
    assert st["minimax-h3-model-config"]["config"]["lora"].endswith("TaoMate-H3/adapter_model.safetensors")
    assert st["minimax-h3-model-config"]["config"]["taomate_kv"] == kv
    assert "<d>[English] I just got this mug, and I love it.</d>" in st["text-prompt"]["config"]["text"]
    assert st["save-video"]["config"]["output_url"] == out
    path = os.path.join(LAB, f"pipelines/r121-p198ext-{arm}.vpipeline")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(path, "w") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
    print(path, os.path.getsize(path), "B", "taomate_kv=", kv)
