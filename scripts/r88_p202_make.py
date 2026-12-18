#!/usr/bin/env python3
"""R88 / P202: does a custom audio_sigmas grid actually change the audio track?
Zero download, fixed seed 42, local FL2VA-8bit, 512x288x39 / 6 steps.
Three arms:
  A  baseline   : no audio_sigmas key (default grid)
  B  custom7    : audio_sigmas = 1,0.85,0.6,0.4,0.2,0.05,0  (valid 7-pt)
  A2 baseline repeat : identical to A (K686 noise-floor control)
Verdict = audio-track PCM comparison (ffmpeg s16le) A2-vs-A = noise floor;
B-vs-A must exceed it substantially to claim the grid changed the audio.
"""
import json, os, copy

WS = os.path.expanduser("~/AI-Models/vpipe-workspace")
LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
TPL = os.path.join(WS, "pipelines", "r86-a-base.vpipeline")
CUSTOM = "1,0.85,0.6,0.4,0.2,0.05,0"

with open(TPL) as f:
    base = json.load(f)

def stage(d, sid):
    for s in d["stages"]:
        if s["id"] == sid:
            return s
    raise KeyError(sid)

def make(arm, outname):
    d = copy.deepcopy(base)
    d["id"] = "r88-p202-%s" % arm
    mc = stage(d, "minimax-h3-model-config")
    gv = stage(d, "generate-video")
    sv = stage(d, "save-video")
    # assert baseline has no audio_sigmas
    assert "audio_sigmas" not in mc["config"], "template unexpectedly has audio_sigmas"
    if arm == "B":
        mc["config"]["audio_sigmas"] = CUSTOM
    # A and A2 stay identical (no key)
    assert gv["config"]["seed"] == 42 and gv["config"]["steps"] == 6
    assert sv["config"]["enable_audio"] is True
    sv["config"]["output_url"] = os.path.join(LAB, "out", "r88", "p202-%s.mp4" % arm)
    with open(os.path.join(WS, "pipelines", outname), "w") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    return d

if __name__ == "__main__":
    for arm, fn in [("A","r88-p202-a-base.vpipeline"),
                    ("B","r88-p202-b-custom7.vpipeline"),
                    ("A2","r88-p202-a2-repeat.vpipeline")]:
        make(arm, fn)
        print("wrote", fn)
