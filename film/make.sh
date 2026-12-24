#!/bin/bash
# score.py: typing and shaping. render.cjs: picture. sound.py: sound. Delete fr/ first if anything has changed.
set -e
cd "$(dirname "$0")"; [ -d node_modules ] || npm i; python3 score.py; python3 sound.py & node render.cjs 1; wait
ffmpeg -v error -y -framerate 60 -i fr/%05d.jpg -i sound.wav -c:v libx264 -crf 20 -preset medium -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-15:TP=-1.2:LRA=11 -ar 48000 -c:a aac -b:a 224k -shortest -movflags +faststart film.mp4
