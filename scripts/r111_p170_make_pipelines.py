#!/usr/bin/env python3
"""R111 P170: generate deterministic H3-Dials A/B/C pipelines (base, constant, curve, base-repeat)."""
import json
import os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS = "/Users/minichen/AI-Models/vpipe-workspace"
DIAL_DIR = os.path.join(WS, "models/MATLOWAI/H3-Dials/dials")
DIAL = "h3_impact_frame.safetensors"
assert os.path.isfile(os.path.join(DIAL_DIR, DIAL)), "dial file missing"
assert os.path.getsize(os.path.join(DIAL_DIR, DIAL)) == 14152

PROMPT = (
    "A martial artist in a dim wooden dojo throws a sharp punch toward a training dummy, "
    "dust and impact framing at the moment of contact, cinematic lighting. "
    "Audio: sharp whoosh and a heavy thud on impact, quiet room tone."
)

def make(arm, dials=None):
    cfg = {
        "video_shift": 12.0,
        "audio_shift": 3.0,
        "condition_timestep": 1.0,
        "audio_seconds": 0.0,
        "lora": "larryvrh/MiniMax-H3-Turbo-Lora-v4-600-ema",
        "lora_scale": 1.0,
    }
    if dials is not None:
        cfg["dial_dir"] = DIAL_DIR
        cfg["dials"] = dials
    return {
        "id": f"r111-p170-{arm}",
        "stages": [
            {"id": "model-select", "type": "model-select", "iports": [],
             "config": {"hf_dir": "local/MiniMax-H3-FL2VA-8bit"}},
            {"id": "text-prompt", "type": "text-prompt", "iports": [],
             "config": {"text": PROMPT}},
            {"id": "diffusion-conditioner", "type": "diffusion-conditioner",
             "iports": [{"src": "text-prompt", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "model-select", "oport": 0}],
             "config": {"unload_when_idle": "always"}},
            {"id": "minimax-h3-model-config", "type": "minimax-h3-model-config",
             "iports": [], "config": cfg},
            {"id": "generate-video", "type": "generate-video",
             "iports": [{"src": "diffusion-conditioner", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "model-select", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "minimax-h3-model-config", "oport": 0}],
             "config": {"height": 544, "width": 960, "frames": 22, "fps": 24,
                        "steps": 8, "seed": 6, "i8_gemm": True,
                        "autotune": False, "unload_when_idle": "always", "keep_loaded": 600}},
            {"id": "audio-vae-decode", "type": "audio-vae-decode",
             "iports": [{"src": "generate-video", "oport": 1},
                        {"src": "model-select", "oport": 0}],
             "config": {"autotune": False}},
            {"id": "vae-decode", "type": "vae-decode",
             "iports": [{"src": "generate-video", "oport": 0},
                        {"src": "model-select", "oport": 0}],
             "config": {"autotune": False}},
            {"id": "rgb-to-video", "type": "rgb-to-video",
             "iports": [{"src": "vae-decode", "oport": 0}],
             "config": {"fps": 24}},
            {"id": "save-video", "type": "save-video",
             "iports": [{"src": "rgb-to-video", "oport": 0},
                        {"src": "audio-vae-decode", "oport": 0}],
             "config": {"output_url": os.path.join(WS, "out", f"r111-p170-{arm}.mp4"),
                        "enable_video": True, "enable_audio": True}},
        ],
        "subpipelines": [],
    }

row_const = {"dial": DIAL, "strength": 4.5, "on": True}
row_curve = {
    "dial": DIAL, "strength": 4.5, "on": True,
    "time": {"type": "keys",
             "points": [[0.0, 0.0], [0.35, 0.0], [0.50, 1.0],
                        [0.70, 1.0], [0.85, 0.0], [1.0, 0.0]],
             "unit": "normalized", "interp": "linear", "smooth": 0.0,
             "steps": 8, "audio": "protect"},
}
ARMS = {
    "base": None,
    "constant": [row_const],
    "curve": [row_curve],
    "base-repeat": None,
}
for arm, dials in ARMS.items():
    p = make(arm, dials)
    assert len(p["stages"]) == 9
    assert len(p["stages"][4]["iports"]) == 10
    assert p["stages"][4]["iports"][9]["src"] == "minimax-h3-model-config"
    assert sum(1 for s in p["stages"] if s["config"].get("autotune") is False) == 3
    assert p["stages"][4]["config"]["seed"] == 6
    if arm in ("base", "base-repeat"):
        assert "dials" not in p["stages"][3]["config"]
    else:
        assert p["stages"][3]["config"]["dials"][0]["dial"] == DIAL
    path = os.path.join(LAB, "pipelines", f"r111-p170-{arm}.vpipeline")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("WROTE", path)
