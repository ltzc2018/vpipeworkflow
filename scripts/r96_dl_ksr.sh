#!/bin/bash
set -u
D=/Users/minichen/AI-Models/vpipe-workspace/models/kandinskylab/Kandinsky-ImageSR-2.0
B=https://hf-mirror.com/kandinskylab/Kandinsky-ImageSR-2.0/resolve/main
mkdir -p "$D/transformer" "$D/vae"
for f in model_index.json transformer/config.json vae/config.json; do
  curl -sL --max-time 90 -o "$D/$f" "$B/$f"
done
curl -sL --max-time 300 -o "$D/vae/diffusion_pytorch_model.safetensors" "$B/vae/diffusion_pytorch_model.safetensors"
curl -sL --max-time 1800 -o "$D/transformer/diffusion_pytorch_model.safetensors" "$B/transformer/diffusion_pytorch_model.safetensors"
echo "DL_DONE rc=$?"; ls -la "$D/transformer" "$D/vae"
