# Nan Needle, film look

The first full video in real 3D light. Copy this folder to a working folder, then:

1. `bash setup.sh`, `python3 tts.py`, `python3 fields.py`
2. `gcc -Ofast -march=native -shared -fPIC -o nan.so nan.c -lm`
3. `python3 shoot.py still 2.2 19.2 45.1` for test frames, `python3 shoot.py prev 0 6` for a tiny pass
4. `python3 shoot.py full 0 2 & python3 shoot.py full 1 2` for all frames (about 90 minutes on 2 cores, resumes if stopped)
5. `python3 sound2.py`, then `ffmpeg -i mix_raw.wav -af "aresample=192000,volume=2.2dB,alimiter=limit=0.70:level=false:attack=1:release=60,aresample=48000" mix.wav`
6. `python3 hear.py mix.wav` turns the speech back into text to check it
7. Join: `ffmpeg -framerate 24 -i fr/%04d.jpg -i mix.wav -c:v libx264 -crf 19 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 256k out.mp4`

`nan.c` holds her, her house, the lake, the bedroom and the wall. `direct.py` holds every pose, camera, light and thread.
