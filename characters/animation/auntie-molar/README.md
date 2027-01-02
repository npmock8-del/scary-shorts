# Auntie Molar

Drawn silhouette look, 30 fps, 50 seconds, full render about 4 minutes on 2 cores. Run inside this folder (it reads `../../art-code`):

1. `bash setup.sh`, `python3 tts.py`
2. `python3 film.py still out.jpg 0 2.7 23 40` draws test frames
3. `bash build.sh name` makes the sound, every scene and the MP4 (second argument is the gain in dB, 8.6 gives -14 LUFS)

`rig.py` holds her front view, her tiptoe side view, wings, hands, coin and teeth (`GAPS` are the three missing ones). `steps.py` is the shared clock: fast tiptoe steps, then a dead stop. `python3 film.py pay` redraws one scene.
