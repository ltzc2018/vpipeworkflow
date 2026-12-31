#!/usr/bin/env python3
"""R119 P219: build two arms testing H3 <d> dialogue tag vs narrative speech description."""
import json, copy, os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS = "/Users/minichen/AI-Models/vpipe-workspace"
BASE = os.path.join(LAB, "pipelines/r118-p213-B-released.vpipeline")

PROMPT_A = (
    "integrated_multimodal_description: [Shot 1] Live-action, a waist-up shot of a young woman "
    "in a cream knit sweater at a sunlit desk, facing the camera, holding a matte ceramic mug at "
    "chest height. In a bright, unhurried mid-range voice, (S1) says: <d>[English] I just got this mug, "
    "and I love it.</d> She takes a slow sip and smiles at the lens.\n"
    "overall_soundscape: A quiet room, the soft knock of ceramic on wood, one sip.\n"
    "non_diegetic_music: N/A"
)
PROMPT_B = (
    "integrated_multimodal_description: [Shot 1] Live-action, a waist-up shot of a young woman "
    "in a cream knit sweater at a sunlit desk, facing the camera, holding a matte ceramic mug at "
    "chest height. In a bright, unhurried mid-range voice, she says that she just got this mug "
    "and that she loves it. She takes a slow sip and smiles at the lens.\n"
    "overall_soundscape: A quiet room, the soft knock of ceramic on wood, one sip.\n"
    "non_diegetic_music: N/A"
)

with open(BASE) as f:
    base = json.load(f)

for arm, prompt in (("A-dialogue", PROMPT_A), ("B-narrative", PROMPT_B)):
    p = copy.deepcopy(base)
    st = {s["id"]: s for s in p["stages"]}
    p["id"] = f"r119-p219-{arm}"
    st["text-prompt"]["config"]["text"] = prompt
    st["minimax-h3-model-config"]["config"].pop("lora", None)
    st["minimax-h3-model-config"]["config"].pop("lora_scale", None)
    g = st["generate-video"]["config"]
    g.update({"width": 864, "height": 480, "frames": 124, "fps": 24,
              "steps": 4, "seed": 6, "autotune": False, "i8_gemm": True})
    # default released VAE from model-select (must wire model-select iport, SOP 10.7)
    st["vae-decode"]["config"].pop("hf_dir", None)
    st["vae-decode"]["config"]["autotune"] = False
    st["vae-decode"]["iports"] = [
        {"src": "generate-video", "oport": 0},
        {"src": "model-select", "oport": 0},
    ]
    out = f"{WS}/out/r119-p219-{arm}.mp4"
    st["save-video"]["config"]["output_url"] = out
    st["save-video"]["config"]["enable_audio"] = True
    assert st["text-prompt"]["config"]["text"] == prompt
    assert ("<d>" in prompt) == (arm == "A-dialogue")
    assert g["frames"] == 124 and g["seed"] == 6 and g["autotune"] is False
    assert st["generate-video"]["iports"][9]["src"] == "minimax-h3-model-config"
    assert len(st["generate-video"]["iports"]) == 10
    assert "hf_dir" not in st["vae-decode"]["config"]
    assert st["save-video"]["config"]["output_url"] == out
    path = os.path.join(LAB, f"pipelines/r119-p219-{arm}.vpipeline")
    with open(path, "w") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
    print(path, os.path.getsize(path), "B")
