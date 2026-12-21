#!/bin/bash
set -u
D=/Users/minichen/AI-Models/vpipe-workspace/models/kandinskylab/Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot
mkdir -p "$D"
curl -sL --max-time 900 -o "$D/Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot.safetensors" "https://hf-mirror.com/kandinskylab/Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot/resolve/main/Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot.safetensors"
echo "FLASH_DONE rc=$?"; ls -la "$D"
