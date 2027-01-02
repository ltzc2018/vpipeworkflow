#!/usr/bin/env python3
"""R124 P220 extension: fast_decoder + i8_gemm/token tier on vae-decode, 22f vs 124f boundary (assertions before write)."""
import json, os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
WS = "/Users/minichen/AI-Models/vpipe-workspace"
FAST = os.path.join(WS, "models/Efficient-Large-Model/Open-H3-Regenerate-2K/vae_fast/fast_h3_vae_noncausal_24l.safetensors")
DIT = os.path.join(WS, "models/Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors")
LORA = os.path.join(WS, "models/Lakonik/pi-H3/pi_h3_1_5_4step_adapter/diffusion_pytorch_model.safetensors")
PROMPT = ("A martial artist in a dim wooden dojo throws a sharp punch toward a training dummy, "
          "dust and impact framing at the moment of contact, cinematic lighting. "
          "Audio: sharp whoosh and a heavy thud on impact, quiet room tone.")

ARMS = {
    "A22-fast-anchor": {"frames": 22, "i8_gemm": False},
    "B22-fast-token": {"frames": 22, "i8_gemm": True},
    "C124-fast-token": {"frames": 124, "i8_gemm": True},
}

def make(arm, spec):
    vae_cfg = {"autotune": False, "fast_decoder": FAST}
    if spec["i8_gemm"]:
        vae_cfg["i8_gemm"] = True
        vae_cfg["i8_gemm_tier"] = "token"
    return {
        "id": "r124-p220ext-" + arm,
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
             "config": {"height": 544, "width": 960, "frames": spec["frames"], "fps": 24, "steps": 4,
                        "seed": 6, "i8_gemm": True, "autotune": False,
                        "unload_when_idle": "always", "keep_loaded": 600, "dit_dir": DIT}},
            {"id": "audio-vae-decode", "type": "audio-vae-decode",
             "iports": [{"src": "generate-video", "oport": 1},
                        {"src": "model-select", "oport": 0}],
             "config": {"autotune": False}},
            {"id": "vae-decode", "type": "vae-decode",
             "iports": [{"src": "generate-video", "oport": 0},
                        {"src": "model-select", "oport": 0}],
             "config": vae_cfg},
            {"id": "rgb-to-video", "type": "rgb-to-video",
             "iports": [{"src": "vae-decode", "oport": 0}],
             "config": {"fps": 24}},
            {"id": "save-video", "type": "save-video",
             "iports": [{"src": "rgb-to-video", "oport": 0},
                        {"src": "audio-vae-decode", "oport": 0}],
             "config": {"output_url": os.path.join(WS, "out", "r124-p220ext-" + arm + ".mp4"),
                        "enable_video": True, "enable_audio": True}},
        ],
        "subpipelines": [],
    }

def main():
    assert os.path.exists(FAST) and os.path.exists(DIT) and os.path.exists(LORA)
    pipes = {arm: make(arm, spec) for arm, spec in ARMS.items()}
    A, B, C = pipes["A22-fast-anchor"], pipes["B22-fast-token"], pipes["C124-fast-token"]
    assert len(A["stages"]) == len(B["stages"]) == len(C["stages"]) == 9
    for p in pipes.values():
        g = [s for s in p["stages"] if s["id"] == "generate-video"][0]
        assert len(g["iports"]) == 10 and g["iports"][9]["src"] == "minimax-h3-model-config"
        assert g["config"]["seed"] == 6 and g["config"]["autotune"] is False and g["config"]["steps"] == 4
        assert g["config"]["i8_gemm"] is True
        v = [s for s in p["stages"] if s["id"] == "vae-decode"][0]
        assert len(v["iports"]) == 2 and v["iports"][1]["src"] == "model-select"
        assert v["config"]["fast_decoder"] == FAST
    def diff_keys(x, y):
        d = set()
        for sa, sb in zip(x["stages"], y["stages"]):
            assert sa["id"] == sb["id"]
            for k in set(sa["config"]) | set(sb["config"]):
                if sa["config"].get(k) != sb["config"].get(k):
                    d.add((sa["id"], k))
        return d
    assert diff_keys(A, B) == {("vae-decode", "i8_gemm"), ("vae-decode", "i8_gemm_tier"),
                               ("save-video", "output_url")}, diff_keys(A, B)
    assert diff_keys(B, C) == {("generate-video", "frames"), ("save-video", "output_url")}, diff_keys(B, C)
    for arm, p in pipes.items():
        path = os.path.join(LAB, "pipelines", p["id"] + ".vpipeline")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(p, f, indent=2, ensure_ascii=False)
        print("WROTE", path, os.path.getsize(path))

if __name__ == "__main__":
    main()
