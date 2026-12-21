#!/bin/bash
set -u
D=/Users/minichen/AI-Models/vpipe-workspace/models/kandinskylab/Kandinsky-ImageSR-2.0-INT8-ConvRot
mkdir -p "$D"
curl -sL --max-time 600 -o "$D/Kandinsky-ImageSR-2.0-INT8-ConvRot.safetensors" "https://hf-mirror.com/kandinskylab/Kandinsky-ImageSR-2.0-INT8-ConvRot/resolve/main/Kandinsky-ImageSR-2.0-INT8-ConvRot.safetensors"
echo "INT8_DONE"; ls -la "$D"
