#!/bin/bash
# Collects the page, the web fonts and the download into one folder: ./site.sh <folder>
set -e; out=$(realpath -m "$1"); cd "$(dirname "$0")"; mkdir -p "$out/fonts/allo"
cp index.html icon.svg card.png "$out/"; cp fonts/allo/*.woff2 "$out/fonts/allo/"
echo "/film.mp4 / 302" > "$out/_redirects"  # Pages keeps serving a removed file for days, so send its address to the page
python3 - "$out/MiseSans.zip" <<'P'
import sys,glob,zipfile
with zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED) as z:
    for f in ['OFL.txt',*sorted(glob.glob('fonts/*/*.ttf')+glob.glob('fonts/*/*.woff2'))]:
        i=zipfile.ZipInfo('Mise Sans/'+f.replace('fonts/allo','Mise Sans').replace('fonts/geist','Mise Sans Geist'),(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o644<<16;z.writestr(i,open(f,'rb').read())
P
