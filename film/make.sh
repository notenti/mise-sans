set -e
cd "$(dirname "$0")"; node stills.cjs 1; node render.cjs; python3 sound.py
ffmpeg -v error -y -framerate 30 -i fr/%05d.jpg -i sound.wav -c:v libx264 -crf 16 -preset medium -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart one-egg.mp4
