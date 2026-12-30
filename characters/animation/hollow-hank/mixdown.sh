python3 sound.py
for g in ${1:-2.0}; do ffmpeg -v error -y -i mix_raw.wav -af "lowpass=f=15000,aresample=192000,volume=${g}dB,alimiter=limit=0.56:level=false:attack=1:release=60,aresample=48000" mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"; done
