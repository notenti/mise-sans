#!/bin/bash
# score.py: typing and shaping. render.cjs: picture, in four parts at once. music.py: the instruments. sound.py: the mix. Delete fr/ first if anything has changed.
set -e
cd "$(dirname "$0")"; python3 score.py; (python3 music.py && python3 sound.py) &
for k in 0 1 2 3; do SH=4/$k node render.cjs 60 fr & done; wait
ffmpeg -v error -y -framerate 60 -i fr/%05d.jpg -i sound.wav -c:v libx264 -crf 18 -preset fast -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-15:TP=-1.2:LRA=11 -ar 48000 -c:a aac -b:a 224k -shortest -movflags +faststart film.mp4
