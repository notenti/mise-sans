#!/bin/bash
# Collects the page and the web fonts into one folder: ./site.sh <folder>
set -e; out=$(realpath -m "$1"); cd "$(dirname "$0")"; mkdir -p "$out/fonts/allo"
cp index.html icon.svg card.png "$out/"; cp fonts/allo/*.woff2 "$out/fonts/allo/"
echo "/film.mp4 / 302" > "$out/_redirects"  # Pages keeps serving a removed file for days, so send its address to the page
echo "/MiseSans.zip https://github.com/notenti/mise-sans/releases/latest/download/MiseSans.zip 302" >> "$out/_redirects"  # GitHub counts release downloads
