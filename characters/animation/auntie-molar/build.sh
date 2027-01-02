set -e
python3 audio.py
ffmpeg -y -loglevel error -i mix_raw.wav -af "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=160,lowpass=f=15000,aresample=192000,volume=${2:-8.6}dB,alimiter=limit=0.78:level=false:attack=1:release=60,aresample=48000" mix.wav
O=$(python3 -c "import json;o=[];[o.append(e['scene']) for e in json.load(open('tl.json'))['ev'] if e['scene'] not in o];print(*o)")
echo $O | tr ' ' '\n' | xargs -P 2 -I{} python3 film.py {}
for s in $O; do echo "file 'v_$s.mp4'"; done > l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 22 -maxrate 7M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $1.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact $1.mp4; ls -la $1.mp4
ffmpeg -hide_banner -i $1.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
