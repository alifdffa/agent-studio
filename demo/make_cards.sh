#!/bin/bash
# Generate title / interstitial / outro cards (1280x720 PNGs) for the demo video.
# Usage: REPO_URL="https://github.com/alifdffa/agent-studio" ./make_cards.sh <outdir>
set -e
OUT="${1:-/home/hatch/workspace/kiroween/agent-studio/demo/.cards}"
mkdir -p "$OUT"
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
FONTB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
BG=0x101014

# --- helpers: write one text line per file, then drawtext with textfile ---
# %b interprets \uXXXX escapes into real UTF-8 characters.
mktext() { printf '%b' "$2" > "$OUT/$1.txt"; }

# ---------- TITLE ----------
mktext t1 "Agent Studio"
mktext t2 "A Kiro-powered department that turns a “what if” idea"
mktext t3 "into a finished YouTube Short."
mktext t4 "Built with Kiro  ·  Kiroween 2026"
ffmpeg -y -v error -f lavfi -i "color=c=$BG:s=1280x720:r=30" -frames:v 1 \
  -vf "drawtext=fontfile=$FONTB:textfile=$OUT/t1.txt:fontsize=96:fontcolor=white:x=(w-text_w)/2:y=210,
       drawtext=fontfile=$FONT:textfile=$OUT/t2.txt:fontsize=34:fontcolor=#c9c9c9:x=(w-text_w)/2:y=360,
       drawtext=fontfile=$FONT:textfile=$OUT/t3.txt:fontsize=34:fontcolor=#c9c9c9:x=(w-text_w)/2:y=410,
       drawtext=fontfile=$FONT:textfile=$OUT/t4.txt:fontsize=26:fontcolor=#8a8f98:x=(w-text_w)/2:y=520" \
  "$OUT/title.png"

# ---------- FINISHED SHORT card ----------
mktext s1 "The finished Short"
mktext s2 "“What if gravity disappeared for 10 seconds?”"
mktext s3 "Built by the department you just watched."
ffmpeg -y -v error -f lavfi -i "color=c=$BG:s=1280x720:r=30" -frames:v 1 \
  -vf "drawtext=fontfile=$FONTB:textfile=$OUT/s1.txt:fontsize=72:fontcolor=white:x=(w-text_w)/2:y=250,
       drawtext=fontfile=$FONT:textfile=$OUT/s2.txt:fontsize=34:fontcolor=#c9c9c9:x=(w-text_w)/2:y=370,
       drawtext=fontfile=$FONT:textfile=$OUT/s3.txt:fontsize=30:fontcolor=#8a8f98:x=(w-text_w)/2:y=440" \
  "$OUT/short-card.png"

# ---------- OUTRO ----------
mktext o1 "Agent Studio"
mktext o2 "Script  →  Visuals  →  Animation  →  Voice  →  Edit  →  QA"
mktext o3 "No agent can publish. You approve."
if [ -n "$REPO_URL" ]; then
  mktext o4 "$REPO_URL"
else
  mktext o4 "Built with Kiro  ·  Kiroween 2026"
fi
ffmpeg -y -v error -f lavfi -i "color=c=$BG:s=1280x720:r=30" -frames:v 1 \
  -vf "drawtext=fontfile=$FONTB:textfile=$OUT/o1.txt:fontsize=72:fontcolor=white:x=(w-text_w)/2:y=220,
       drawtext=fontfile=$FONT:textfile=$OUT/o2.txt:fontsize=26:fontcolor=#c9c9c9:x=(w-text_w)/2:y=340,
       drawtext=fontfile=$FONT:textfile=$OUT/o3.txt:fontsize=32:fontcolor=#c9c9c9:x=(w-text_w)/2:y=400,
       drawtext=fontfile=$FONT:textfile=$OUT/o4.txt:fontsize=28:fontcolor=#8a8f98:x=(w-text_w)/2:y=500" \
  "$OUT/outro.png"

ls -la "$OUT"/*.png
