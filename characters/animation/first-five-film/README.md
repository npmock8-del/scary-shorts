# Meet the first five monsters (widescreen YouTube video, about 7 minutes)

YouTube only, a regular video, not a Short and not TikTok. Post after Captain Drip is public. NOT finished and NOT posted (stopped 2026-12-29, waiting for the user's OK on look and speed).

Order: town, then for n = 1 to 5: portrait pn, reveal rn, story n. Then outro. 24 fps.
- Pictures: `trio` draws town, p1-p5, r1-r3, s1-s3, outro. `nan` and `drip` draw their own story (`fr`) and reveal (`frv`).
- Setup: `bash work.sh 0 1` installs, builds and draws everything (RES sets the size: 1920,1080,1280,720 is full, 1920,1080,960,540 is faster). It resumes if stopped. About 10,000 frames, about 5 hours at full size on 2 cores.
- Sound: `snd` has the finished new sound. The five stories use the sound of the published MP4s in `videos` (the timing is the same).
Still to do:
1. Opening 0 to 3.3 s: five quick flashes, one of each monster (town frames there are skipped on purpose).
2. Outro 0 to 3.3 s: the same five again. At O_A to O_S: five side by side strips with numbers 1 to 5 and names.
3. Name titles on the reveals, captions at the bottom, join, about -14 LUFS, final file under 100 MB for GitHub.
4. Review at least 3 times, thumbnail, title, description with chapters, then schedule in Metricool brand 9231402.
