#!/bin/bash
# Az egész videó: build/night_lightning_trailer.mp4 és build/thumbnail.png (kell: ffmpeg, numpy, scipy, pillow)
set -e; cd "$(dirname "$0")"; mkdir -p build
python3 borito.py; python3 hangk.py
V=$(python3 film.py hossz); N=4; n=$(((V+N-1)/N)); p=(); : > build/l.txt
for ((j=0;j<N;j++)); do python3 film.py mp4 $((j*n)) $(((j+1)*n)) build/r$j.mp4 & p+=($!); echo "file r$j.mp4" >> build/l.txt; done
for x in "${p[@]}"; do wait "$x"; done
ffmpeg -v error -y -f concat -i build/l.txt -i build/hang.wav -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest build/night_lightning_trailer.mp4
