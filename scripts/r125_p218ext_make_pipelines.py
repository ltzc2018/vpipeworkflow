#!/usr/bin/env python3
"""R125 P218 extension: 2-step DWD vs 4-step DWD anchor pipelines (SOP 13.7 assertions)."""
import json, copy, os
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
base = json.load(open(f"{LAB}/pipelines/r116-p218-A-dwd.vpipeline"))
M = "/Users/minichen/AI-Models/vpipe-workspace/models/Lakonik/pi-H3"
DIT = "/Users/minichen/AI-Models/vpipe-workspace/models/Comfy-Org/MiniMax-H3/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"

def make(arm, lora, steps, out_name):
    p = copy.deepcopy(base)
    p["id"] = f"r125-p218ext-{arm}"
    cfg = {s["id"]: s["config"] for s in p["stages"]}
    cfg["minimax-h3-model-config"]["lora"] = lora
    cfg["minimax-h3-model-config"]["lora_scale"] = 1.0
    cfg["minimax-h3-model-config"]["video_shift"] = 12.0
    cfg["minimax-h3-model-config"]["audio_shift"] = 3.0
    cfg["generate-video"]["steps"] = steps
    cfg["generate-video"]["seed"] = 6
    cfg["generate-video"]["dit_dir"] = DIT
    cfg["generate-video"]["autotune"] = False
    cfg["vae-decode"]["autotune"] = False
    cfg["audio-vae-decode"]["autotune"] = False
    cfg["save-video"]["output_url"] = f"/Users/minichen/AI-Models/vpipe-workspace/out/{out_name}"
    # SOP 13.7 assertions
    assert cfg["generate-video"]["autotune"] is False
    assert cfg["vae-decode"]["autotune"] is False
    assert cfg["audio-vae-decode"]["autotune"] is False
    assert cfg["generate-video"]["dit_dir"] == DIT
    assert cfg["generate-video"]["frames"] == 22 and cfg["generate-video"]["steps"] == steps
    assert cfg["generate-video"]["seed"] == 6
    assert cfg["save-video"]["output_url"].endswith(out_name)
    assert len(p["stages"]) == 9
    gv = [s for s in p["stages"] if s["id"] == "generate-video"][0]
    assert len(gv["iports"]) == 10 and gv["iports"][9]["src"] == "minimax-h3-model-config"
    path = f"{LAB}/pipelines/r125-p218ext-{arm}.vpipeline"
    open(path, "w").write(json.dumps(p, ensure_ascii=False, indent=2) + "\n")
    return path

a = make("A-2step-dwd", f"{M}/pi_h3_1_5_2step_dwd_adapter/diffusion_pytorch_model.safetensors", 2, "r125-p218ext-A-2step-dwd.mp4")
b = make("B-4step-dwd", f"{M}/pi_h3_1_5_4step_dwd_adapter/diffusion_pytorch_model.safetensors", 4, "r125-p218ext-B-4step-dwd.mp4")
print(a)
print(b)
