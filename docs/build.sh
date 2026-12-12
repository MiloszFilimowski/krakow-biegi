#!/bin/bash
# Buduje dokumentację: diagramy (SVG -> PNG), potem PDF i DOCX z pliku dokumentacja.md.
set -euo pipefail
cd "$(dirname "$0")"

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT_DIR="../out"
mkdir -p "$OUT_DIR"

render_png() {
  local name="$1" size="$2"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size="$size" --screenshot="img/$name.png" "file://$PWD/img/$name.svg" 2>/dev/null
}

python3 -I diagrams.py
render_png model-pojeciowy 1060,460
render_png model-logiczny 920,530

pandoc dokumentacja.md --standalone --embed-resources --css style.css \
  --metadata pagetitle="Analiza frekwencji krakowskich imprez biegowych" -o "$OUT_DIR/dokumentacja.html"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$OUT_DIR/dokumentacja.pdf" "file://$PWD/$OUT_DIR/dokumentacja.html" 2>/dev/null
pandoc dokumentacja.md -o "$OUT_DIR/dokumentacja.docx"
ls -la "$OUT_DIR"
