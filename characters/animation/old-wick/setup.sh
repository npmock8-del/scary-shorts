#!/bin/bash
# Run once in a working folder that holds copies of these scripts.
set -e
pip install --break-system-packages -q kokoro-onnx soundfile cairocffi opencv-python-headless scipy fonttools brotli
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $f ] || curl -fsSL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
mkdir -p fontsrc ~/.fonts; (cd fontsrc; [ -f package.json ] || npm init -y >/dev/null; npm i --silent @fontsource/reenie-beanie @fontsource/special-elite)
python3 - <<'P'
from fontTools.ttLib import TTFont
import os
for n in ('reenie-beanie','special-elite'):
    f=TTFont(f'fontsrc/node_modules/@fontsource/{n}/files/{n}-latin-400-normal.woff2'); f.flavor=None; f.save(os.path.expanduser(f'~/.fonts/{n}.ttf'))
P
fc-cache -f; gcc -O3 -march=native -ffast-math -shared -fPIC px.c -o px.so -lm; echo ready
