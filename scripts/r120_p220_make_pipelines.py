#!/usr/bin/env python3
"""R120 P220: official fast_decoder vs released VAE A/B pipeline generator (assertions before write)."""
import json, os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS = "/Users/minichen/AI-Models/vpipe-workspace"
FAST = os.path.join(WS, "models/Efficient-Large-Model/Open-H3-Regenerate-2K/vae_fast/fast_h3_vae_noncausal_24l.safetensors")
DIT = os.path.join(WS, "models/Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors")
LORA = os.path.join(WS, "models/Lakonik/pi-H3/pi_h3_1_5_4step_adapter/diffusion_pytorch_model.safetensors")
PROMPT = ("A martial artist in a dim wooden dojo throws a sharp punch toward a training dummy, "
          "dust and impact framing at the moment of contact, cinematic lighting. "
          "Audio: sharp whoosh and a heavy thud on impact, quiet room tone.")

def make(arm):
    assert arm in ("A-fast", "B-released")
    cfg = {
        "autotune": False,
    }
    if arm == "A-fast":
        cfg["fast_decoder"] = FAST
    return {
        "id": "r120-p220-" + arm,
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
            {"id": "minimax-h3-model-config", "type": "minimax-h3-model-config", "iports": [],
             "config": {"video_shift": 12.0, "audio_shift": 3.0, "condition_timestep": 1.0,
                        "audio_seconds": 0.0, "lora": LORA, "lora_scale": 1.0}},
            {"id": "generate-video", "type": "generate-video",
             "iports": [{"src": "diffusion-conditioner", "oport": 0},
                        {"src": "", "oport": 0},
                        {"src": "model-select", "oport": 0}] +
                       [{"src": "", "oport": 0}] * 6 +
                       [{"src": "minimax-h3-model-config", "oport": 0}],
             "config": {"height": 544, "width": 960, "frames": 22, "fps": 24, "steps": 4,
                        "seed": 6, "i8_gemm": True, "autotune": False,
                        "unload_when_idle": "always", "keep_loaded": 600, "dit_dir": DIT}},
            {"id": "audio-vae-decode", "type": "audio-vae-decode",
             "iports": [{"src": "generate-video", "oport": 1},
                        {"src": "model-select", "oport": 0}],
             "config": {"autotune": False}},
            {"id": "vae-decode", "type": "vae-decode",
             "iports": [{"src": "generate-video", "oport": 0},
                        {"src": "model-select", "oport": 0}],
             "config": cfg},
            {"id": "rgb-to-video", "type": "rgb-to-video",
             "iports": [{"src": "vae-decode", "oport": 0}],
             "config": {"fps": 24}},
            {"id": "save-video", "type": "save-video",
             "iports": [{"src": "rgb-to-video", "oport": 0},
                        {"src": "audio-vae-decode", "oport": 0}],
             "config": {"output_url": os.path.join(WS, "out", "r120-p220-" + arm + ".mp4"),
                        "enable_video": True, "enable_audio": True}},
        ],
        "subpipelines": [],
    }

def main():
    A, B = make("A-fast"), make("B-released")
    # Assertions per SOP 13.7
    assert len(A["stages"]) == len(B["stages"]) == 9
    ga = [s for s in A["stages"] if s["id"] == "generate-video"][0]
    assert len(ga["iports"]) == 10 and ga["iports"][9]["src"] == "minimax-h3-model-config"
    assert ga["config"]["frames"] == 22 and ga["config"]["seed"] == 6 and ga["config"]["autotune"] is False
    va = [s for s in A["stages"] if s["id"] == "vae-decode"][0]
    vb = [s for s in B["stages"] if s["id"] == "vae-decode"][0]
    assert len(va["iports"]) == len(vb["iports"]) == 2
    assert va["iports"][1]["src"] == vb["iports"][1]["src"] == "model-select"
    assert set(va["config"]) - set(vb["config"]) == {"fast_decoder"}
    assert va["config"]["fast_decoder"] == FAST
    assert os.path.exists(DIT) and os.path.exists(LORA)
    diff_keys = set()
    for sa, sb in zip(A["stages"], B["stages"]):
        assert sa["id"] == sb["id"]
        for k in set(sa["config"]) | set(sb["config"]):
            if sa["config"].get(k) != sb["config"].get(k):
                diff_keys.add((sa["id"], k))
    assert diff_keys == {("vae-decode", "fast_decoder"), ("save-video", "output_url")}, diff_keys
    for p in (A, B):
        path = os.path.join(LAB, "pipelines", p["id"] + ".vpipeline")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(p, f, indent=2, ensure_ascii=False)
        print("WROTE", path, os.path.getsize(path))

if __name__ == "__main__":
    main()
