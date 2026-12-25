# Animation

One folder per lore video. `frost-sentry/` is the first and the model for the rest:

- `rig.py` cuts the character's drawing code into moving parts and holds the walk (front and side view)
- `film.py` draws each scene; `python3 film.py still out.jpg 3.5 20` makes test frames
- `steps.py` is the footstep clock shared by picture and sound
- `story.py`, `tts.py`, `audio.py` are the script, voice and sound

Run `bash setup.sh`, `python3 tts.py`, then `bash build.sh name`.
Each monster needs its own walk; don't reuse the wind-up march.
