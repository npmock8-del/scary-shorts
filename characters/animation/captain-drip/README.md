# Captain Drip, film look

Real 3D light, 30 fps, 46 seconds. Copy this folder to a working folder, then:

1. `bash setup.sh`, `python3 tts.py`, `python3 fields.py`, `bash mk.sh` (builds `drip.so`; needs `python3 shoot.py` to work, so run after tts)
2. `python3 few.py x 3.4 19.8 37.7` draws quick test frames, `python3 shoot.py prev 0 8` a tiny pass of the whole film
3. `python3 shoot.py full 0 2 & python3 shoot.py full 1 2` draws every frame at 720x1280, enlarged to 1080x1920 (about 3 to 4 hours on 2 cores, resumes if stopped)
4. `bash mixdown.sh 7.8` makes all sound and sets loudness; `python3 hear.py mix.wav` checks the words (needs the sherpa-onnx whisper base.en model)
5. Join: `ffmpeg -framerate 30 -i fr/%04d.jpg -i mix.wav -c:v libx264 -crf 19 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest out.mp4`

`drip.c` holds him and his places (flooded hall, lake, under the ice, bedroom, inside the helmet). `direct.py` holds every pose, camera and light. `steps.py` is the shared clock: steps, knocks, the turn, the scare.
