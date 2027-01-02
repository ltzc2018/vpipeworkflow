#!/usr/bin/env python3
"""R123 P219 extension 2: single-variable isolation of <d> and [Chinese]/[中文], plus seed 42.

Reuses R122 A-d-tag (A6) and B-zh-notag (D6) as exact seed-6 anchors; adds three seed-6 arms
and two seed-42 arms. All arms differ ONLY in text-prompt.config.text, generate-video.config.seed,
and save-video.config.output_url (SOP 13.7 assertions).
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
EXTRA = " 她把杯子轻轻放下。"

# Single-variable isolation matrix:
# A6:  <d>[Chinese] ...</d>   (R122 anchor)
# D6:  [中文] ...             (R122 anchor, no <d>)
# C6:  [Chinese] ...          (no <d>, isolates <d> vs A6)
# B6:  <d>[中文] ...</d>      (isolates language tag vs A6; isolates <d> vs D6)
# E6:  <d>[Chinese] ...</d> + extra Chinese description after </d>
ARMS = {
    "A42-dt-zh":  (42, HEAD + "(S1) says: <d>[Chinese] " + LINE + "</d>" + TAIL),
    "B6-d-zh":    (6,  HEAD + "(S1) says: <d>[中文] " + LINE + "</d>" + TAIL),
    "C6-t-notag": (6,  HEAD + "(S1) says: [Chinese] " + LINE + TAIL),
    "D42-zh-notag": (42, HEAD + "(S1) says: [中文] " + LINE + TAIL),
    "E6-d-extra": (6,  HEAD + "(S1) says: <d>[Chinese] " + LINE + "</d>" + EXTRA + TAIL),
}

with open(BASE, encoding="utf-8") as f:
    base = json.load(f)

for arm, (seed, prompt) in ARMS.items():
    p = copy.deepcopy(base)
    st = {s["id"]: s for s in p["stages"]}
    p["id"] = "r123-p219ext2-" + arm
    st["text-prompt"]["config"]["text"] = prompt
    out = f"{WS}/out/r123-p219ext2-{arm}.mp4"
    st["save-video"]["config"]["output_url"] = out
    st["save-video"]["config"]["enable_audio"] = True
    g = st["generate-video"]["config"]
    g["seed"] = seed
    # SOP 13.7 early assertions
    assert st["text-prompt"]["config"]["text"] == prompt
    assert ("<d>" in prompt) == (arm in ("A42-dt-zh", "B6-d-zh", "E6-d-extra"))
    assert ("[Chinese]" in prompt) == (arm in ("A42-dt-zh", "C6-t-notag", "E6-d-extra"))
    assert ("[中文]" in prompt) == (arm in ("B6-d-zh", "D42-zh-notag"))
    assert ("她把杯子轻轻放下" in prompt) == (arm == "E6-d-extra")
    assert LINE in prompt
    assert g["frames"] == 124 and g["width"] == 864 and g["height"] == 480
    assert g["seed"] == seed and g["steps"] == 4 and g["autotune"] is False and g["i8_gemm"] is True
    assert len(st["generate-video"]["iports"]) == 10
    assert st["generate-video"]["iports"][9]["src"] == "minimax-h3-model-config"
    assert "hf_dir" not in st["vae-decode"]["config"]
    assert st["save-video"]["config"]["output_url"] == out
    path = os.path.join(LAB, f"pipelines/r123-p219ext2-{arm}.vpipeline")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
    print(path, os.path.getsize(path), "B", "seed", seed)
