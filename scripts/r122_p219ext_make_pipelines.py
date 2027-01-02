#!/usr/bin/env python3
"""R122 P219 extension: Chinese dialogue writing A/B/C with fixed seed 6, zero download.

Only text-prompt.config.text and save-video.config.output_url differ between arms (SOP 13.7).
"""
import copy, json, os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS = "/Users/minichen/AI-Models/vpipe-workspace"
BASE = os.path.join(LAB, "pipelines/r119-p219-A-dialogue.vpipeline")

HEAD = (
    "integrated_multimodal_description: [Shot 1] Live-action, a waist-up shot of a young woman "
    "in a cream knit sweater at a sunlit desk, facing the camera, holding a matte ceramic mug at "
    "chest height. In a bright, unhurried mid-range voice, "
)
TAIL = (
    " She takes a slow sip and smiles at the lens.\n"
    "overall_soundscape: A quiet room, the soft knock of ceramic on wood, one sip.\n"
    "non_diegetic_music: N/A"
)
LINE = "我刚收到这个杯子，真的太喜欢了。"

ARMS = {
    "A-d-tag": HEAD + "(S1) says: <d>[Chinese] " + LINE + "</d>" + TAIL,
    "B-zh-notag": HEAD + "(S1) says: [中文] " + LINE + TAIL,
    "C-narrative": HEAD + "she says that she just got this mug and that she really loves it." + TAIL,
}

with open(BASE, encoding="utf-8") as f:
    base = json.load(f)

for arm, prompt in ARMS.items():
    p = copy.deepcopy(base)
    st = {s["id"]: s for s in p["stages"]}
    p["id"] = "r122-p219ext-" + arm
    st["text-prompt"]["config"]["text"] = prompt
    out = f"{WS}/out/r122-p219ext-{arm}.mp4"
    st["save-video"]["config"]["output_url"] = out
    st["save-video"]["config"]["enable_audio"] = True
    g = st["generate-video"]["config"]
    # assertions: only prompt and output_url changed; geometry/seed/vae fixed
    assert st["text-prompt"]["config"]["text"] == prompt
    assert ("<d>" in prompt) == (arm == "A-d-tag")
    assert ("[中文]" in prompt) == (arm == "B-zh-notag")
    assert LINE in prompt or arm == "C-narrative"
    assert g["frames"] == 124 and g["width"] == 864 and g["height"] == 480
    assert g["seed"] == 6 and g["steps"] == 4 and g["autotune"] is False and g["i8_gemm"] is True
    assert len(st["generate-video"]["iports"]) == 10
    assert st["generate-video"]["iports"][9]["src"] == "minimax-h3-model-config"
    assert "hf_dir" not in st["vae-decode"]["config"]
    assert st["save-video"]["config"]["output_url"] == out
    path = os.path.join(LAB, f"pipelines/r122-p219ext-{arm}.vpipeline")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
    print(path, os.path.getsize(path), "B")
