#!/bin/bash
# A játékbemutató videó: ../night_lightning_bemutato.mp4, a leírás és a magyar felirat (kell: ffmpeg, numpy, scipy, pillow). build.sh [darab ...]: csak ezek a darabok újra
set -e; cd "$(dirname "$0")"; mkdir -p build; N=16
python3 hangk.py; python3 youtube_leiras.py
V=$(python3 video.py hossz); n=$(((V+N-1)/N)); : > build/l.txt; : > build/yl.txt; for ((j=0;j<N;j++)); do echo "file r$j.mp4" >> build/l.txt; echo "file yr$j.mp4" >> build/yl.txt; done
for j in ${*:-$(seq 0 $((N-1)))}; do echo $((j*n)) $(((j+1)*n)) build/r$j.mp4; done | xargs -P4 -L1 python3 video.py mp4
h="-c:v copy -c:a aac -b:a 224k -movflags +faststart -shortest"
ffmpeg -v error -y -f concat -i build/l.txt -i build/hang.wav $h ../night_lightning_bemutato.mp4
ffmpeg -v error -y -f concat -i build/yl.txt -i build/hang.wav $h build/night_lightning_youtube.mp4     # a feltöltendő
