#!/usr/bin/env python3
"""R87 / P199: audit which config surfaces survive when minimax-h3-model-config
is dropped by one invalid key (K685). Zero download, fixed seed 42.

Four arms (all 512x288x39 / 6 steps / seed 42 / i8_gemm / base FL2VA-8bit):
  A drop-baseline : invalid audio_sigmas, NO lora
  B lora-survive  : invalid audio_sigmas + Pika lora, scale=1   (K685 anchor)
  C scale-survive?: invalid audio_sigmas + Pika lora, scale=0   (NEW question)
  D control       : VALID config         + Pika lora, scale=0   (control for C)

Verdict is log-based (presence/absence of named lines) + byte/frame comparison,
so it is robust against the K686 noise floor.
"""
import json, os, copy

WS = os.path.expanduser("~/AI-Models/vpipe-workspace")
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
TPL = os.path.join(WS, "pipelines", "r86-a-base.vpipeline")
LORA = os.path.join(WS, "models", "Pika-Labs", "Pika-H3-Flex", "fl2va", "adapter.safetensors")
BAD_AUDIO = "1,0.8,0.5,0.2,0,0,0"  # exact K685 known-invalid key (last two == 0)

with open(TPL) as f:
    base = json.load(f)

def stage(d, sid):
    for s in d["stages"]:
        if s["id"] == sid:
            return s
    raise KeyError(sid)

def make(arm, outfile):
    d = copy.deepcopy(base)
    d["id"] = "r87-p199-%s" % arm
    mc = stage(d, "minimax-h3-model-config")
    gv = stage(d, "generate-video")
    sv = stage(d, "save-video")
    if arm in ("A", "B", "C"):
        mc["config"]["audio_sigmas"] = BAD_AUDIO  # forces stage drop
    if arm in ("B", "C", "D"):
        mc["config"]["lora"] = LORA
    if arm in ("C", "D"):
        mc["config"]["lora_scale"] = 0.0
    elif arm == "B":
        mc["config"]["lora_scale"] = 1.0
    # keep all other keys identical; assert structure
    assert gv["config"]["seed"] == 42 and gv["config"]["steps"] == 6
    assert sum(1 for s in d["stages"] if s["id"] == "minimax-h3-model-config") == 1
    sv["config"]["output_url"] = os.path.join(LAB, "out", "r87", "p199-%s.mp4" % arm)
    os.makedirs(os.path.join(WS, "pipelines"), exist_ok=True)
    with open(os.path.join(WS, "pipelines", outfile), "w") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    return d

if __name__ == "__main__":
    for arm, fn in [("A", "r87-p199-a-drop.vpipeline"),
                    ("B", "r87-p199-b-lora1.vpipeline"),
                    ("C", "r87-p199-c-lora0-drop.vpipeline"),
                    ("D", "r87-p199-d-lora0-valid.vpipeline")]:
        make(arm, fn)
        print("wrote", fn)
