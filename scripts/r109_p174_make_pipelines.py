#!/usr/bin/env python3
"""P174: generate two RIFE pipelines from upstream template, with self-check assertions."""
import json
import os

LAB = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab"
FIX = "/Users/minichen/AI-Models/vpipe-workspace/fixtures/r109-p174"
HF = "/Users/minichen/AI-Models/vpipe-workspace/models/Practical-RIFE/train_log"
OUT = "/Users/minichen/AI-Models/vpipe-workspace/out"
TEMPLATE = "/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab/pipelines/r109-p174-template.json"

tpl = {
  "id": "rife-frame-interpolation",
  "stages": [
    {"id": "load-video", "type": "load-video", "iports": [],
     "config": {"input_url": "input.mp4", "enable_audio": False}},
    {"id": "video-to-rgb", "type": "video-to-rgb",
     "iports": [{"src": "load-video", "oport": 0}],
     "config": {"output_dtype": "u8"}},
    {"id": "temporal-resample", "type": "temporal-resample",
     "iports": [{"src": "video-to-rgb", "oport": 0}],
     "config": {"output_fps": 48.0, "method": "rife", "hf_dir": "MODEL",
                "rife_scale": 1, "scene_threshold": 0.2, "stacked": False}},
    {"id": "rgb-to-video", "type": "rgb-to-video",
     "iports": [{"src": "temporal-resample", "oport": 0}], "config": {}},
    {"id": "save-video", "type": "save-video",
     "iports": [{"src": "rgb-to-video", "oport": 0}],
     "config": {"output_url": "output.mp4", "enable_audio": False}}
  ],
  "subpipelines": [], "aux": {}
}

def make(name, inp, out):
    p = json.loads(json.dumps(tpl))
    p["id"] = name
    st = {s["id"]: s for s in p["stages"]}
    st["load-video"]["config"]["input_url"] = inp
    st["temporal-resample"]["config"]["hf_dir"] = HF
    st["save-video"]["config"]["output_url"] = out
    # assertions before writing
    assert len(p["stages"]) == 5
    assert st["temporal-resample"]["iports"] == [{"src": "video-to-rgb", "oport": 0}]
    assert st["temporal-resample"]["config"]["method"] == "rife"
    assert st["temporal-resample"]["config"]["output_fps"] == 48.0
    assert st["temporal-resample"]["config"]["hf_dir"] == HF
    assert os.path.isfile(os.path.join(HF, "flownet.pkl"))
    assert os.path.isfile(inp)
    assert st["save-video"]["config"]["output_url"] == out
    path = os.path.join(LAB, "pipelines", name + ".vpipeline")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("WROTE", path)

make("r109-p174-rife-linear", os.path.join(FIX, "src24.mp4"), os.path.join(OUT, "r109-p174-rife-linear.mp4"))
make("r109-p174-rife-cut", os.path.join(FIX, "cut24.mp4"), os.path.join(OUT, "r109-p174-rife-cut.mp4"))
