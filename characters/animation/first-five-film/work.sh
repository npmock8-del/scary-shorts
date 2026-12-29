#!/bin/bash
# Render helper. usage: bash work.sh <worker index> <number of workers>   (draws its share of every frame, then packs it)
cd "$(dirname "$0")"; export W=$1 N=$2
pip install --break-system-packages -q cairocffi opencv-python-headless scipy fonttools brotli numpy 2>/dev/null
if ! fc-list | grep -qi "special elite"; then mkdir -p /tmp/f ~/.fonts; (cd /tmp/f; npm init -y >/dev/null; npm i --silent @fontsource/reenie-beanie @fontsource/special-elite); python3 - <<'P'
from fontTools.ttLib import TTFont
import os
for n in ('reenie-beanie','special-elite'):
    f=TTFont(f'/tmp/f/node_modules/@fontsource/{n}/files/{n}-latin-400-normal.woff2'); f.flavor=None; f.save(os.path.expanduser(f'~/.fonts/{n}.ttf'))
P
fc-cache -f; fi
B="-Ofast -march=native -mprefer-vector-width=256 -shared -fPIC"
(cd nan; python3 fields.py; gcc $B -o nan.so nan.c -lm); (cd drip; python3 fields.py; gcc $B -o drip.so drip.c -lm); (cd trio; python3 fields.py; bash mk.sh)
ls */*.so; export RES=${RES:-1920,1080,1280,720}
J=$(nproc); for j in $(seq $J); do (
 cd trio; python3 shoot.py full direct L r1 r2 r3 s1 s2 s3 town outro p1 p2 p3 p4 p5 >> ../log_$j.txt 2>&1
 cd ../nan; python3 shoot.py full L rv >> ../log_$j.txt 2>&1; python3 shoot.py full L >> ../log_$j.txt 2>&1
 cd ../drip; python3 shoot.py full L rv >> ../log_$j.txt 2>&1; python3 shoot.py full L >> ../log_$j.txt 2>&1 ) & done; wait; echo ALL DONE > done.txt
