# Hollow Hank, film look

Real 3D light, 30 fps, 46.6 seconds. Copy this folder to a working folder, then:

1. `bash setup.sh`, `python3 tts.py`, `python3 fields.py`, `bash mk.sh` (builds `hank.so`)
2. `python3 few.py x 0.1 4.05 37 46` draws quick test frames (`q_*.jpg`)
3. `mkdir fr`, then `python3 shoot.py full 0 2 & python3 shoot.py full 1 2` draws every frame (about 2.5 hours on 2 cores, resumes if stopped, every 8th frame first so it can be reviewed early)
4. `bash mixdown.sh 3.3` makes all sound and sets loudness; `python3 hear.py mix.wav` checks the words (needs the sherpa-onnx whisper base.en model)
5. Join: `ffmpeg -framerate 30 -i fr/%04d.jpg -i mix.wav -c:v libx264 -crf 19 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest out.mp4`

`hank.c` holds him, the red jacket, the crow and the places (field at dusk, frozen field, porch, hallway). `corn.py` paints the corn as flat sheets that `hank.c` stands in rows: cheap and detailed. `direct.py` holds every pose, camera and light. `steps.py` is the shared clock. `wear=1` puts him in the jacket.
