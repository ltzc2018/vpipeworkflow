#!/usr/bin/env python3
"""R116 P218: generate DWD vs VAE two-arm pipelines from R111 baseline."""
import json, copy, os
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
base = json.load(open(f"{LAB}/pipelines/r111-p170-base.vpipeline"))

def make(arm, lora, out_name):
    p = copy.deepcopy(base)
    p["id"] = f"r116-p218-{arm}"
    cfg = {s["id"]: s["config"] for s in p["stages"]}
    cfg["minimax-h3-model-config"]["lora"] = lora
    cfg["minimax-h3-model-config"]["lora_scale"] = 1.0
    cfg["minimax-h3-model-config"]["video_shift"] = 12.0
    cfg["minimax-h3-model-config"]["audio_shift"] = 3.0
    cfg["generate-video"]["steps"] = 4
    cfg["generate-video"]["seed"] = 6
    cfg["generate-video"]["dit_dir"] = "/Users/minichen/AI-Models/vpipe-workspace/models/Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"
    cfg["generate-video"]["autotune"] = False
    cfg["vae-decode"]["autotune"] = False
    cfg["audio-vae-decode"]["autotune"] = False
    cfg["save-video"]["output_url"] = f"/Users/minichen/AI-Models/vpipe-workspace/out/{out_name}"
    # assertions (SOP 13.7)
    assert cfg["generate-video"]["autotune"] is False
    assert cfg["vae-decode"]["autotune"] is False
    assert cfg["generate-video"]["dit_dir"].endswith("minimax_h3_fl2va_pruned_int8_convrot.safetensors")
    assert len(cfg["generate-video"]) and len(p["stages"]) == 9
    gv = [s for s in p["stages"] if s["id"] == "generate-video"][0]
    assert len(gv["iports"]) == 10 and gv["iports"][9]["src"] == "minimax-h3-model-config"
    assert cfg["generate-video"]["frames"] == 22 and cfg["generate-video"]["steps"] == 4
    path = f"{LAB}/pipelines/r116-p218-{arm}.vpipeline"
    open(path, "w").write(json.dumps(p, ensure_ascii=False, indent=2) + "\n")
    return path

M = "/Users/minichen/AI-Models/vpipe-workspace/models/Lakonik/pi-H3"
a = make("A-dwd", f"{M}/pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors", "r116-p218-A-dwd.mp4")
b = make("B-vae", f"{M}/pi_h3_1_5_4step_adapter/diffusion_pytorch_model.safetensors", "r116-p218-B-vae.mp4")
print(a)
print(b)
