#!/bin/bash
# Build the two AVFoundation-based comparison tools (this box has NO ffmpeg).
#   vfd_full  <in.mp4> <outprefix> <n>   -> full-resolution PNG frames (r85 version clamps to 256x256!)
#   pcmdump   <in.mp4> <out.pcm>         -> 16-bit interleaved little-endian PCM
# usage: bash scripts/build_ab_tools.sh   # writes /tmp/vfd_full and /tmp/pcmdump
set -eu
LAB=/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab
swiftc -O "$LAB/scripts/vfd_full.swift" -o /tmp/vfd_full
swiftc -O "$LAB/scripts/pcmdump.swift" -o /tmp/pcmdump
echo "built /tmp/vfd_full /tmp/pcmdump"
