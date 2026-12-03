#!/bin/bash
# Assemble the Agent Studio demo video (<180s) from:
#   title card, screencast frames, short card, gravity Short, outro card.
# Usage: ./assemble.sh [frames_dir] [cards_dir] [output]
set -e
DEMO=/home/hatch/workspace/kiroween/agent-studio/demo
FRAMES="${1:-$DEMO/.frames}"
CARDS="${2:-$DEMO/.cards}"
OUT="${3:-$DEMO/agent-studio-demo.mp4}"
SHORT=/home/hatch/workspace/whatif/edits/whatif-test-01-gravitasi-v2.mp4
WORK="$DEMO/.assemble"
mkdir -p "$WORK"

# silent audio helper (duration set per segment with -t)
silence() { echo "anullsrc=r=44100:cl=stereo"; }

NFRAMES=$(ls "$FRAMES"/frame-*.jpg 2>/dev/null | wc -l)
echo "frames: $NFRAMES"
if [ "$NFRAMES" -lt 50 ]; then echo "TOO FEW FRAMES"; exit 1; fi
# Screencast in three paces (frame boundaries from the run-2 capture):
#   A frames 1-24: typing + submit + job appears (slow, 6 fps -> ~4s)
#   B frames 25-539: the long edit wait, static job card (fast, 14 fps -> ~37s)
#   C frames 540-end: QA pass + approve (slow, 8 fps -> ~4s)
screencast_part() { # <start> <count> <fps> <out>  (duration = count/fps)
  local dur
  dur=$(python3 -c "print($2/$3)")
  ffmpeg -y -v error -framerate "$3" -start_number "$1" -i "$FRAMES/frame-%05d.jpg" -f lavfi -i "$(silence)" -t "$dur" \
    -vf "scale=1152:720,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x101014,format=yuv420p" \
    -c:v libx264 -preset medium -crf 20 -r 30 -c:a aac -b:a 128k -shortest "$4"
}
LAST=$NFRAMES
screencast_part 1 24 6 "$WORK/seg2a.mp4"
screencast_part 25 515 14 "$WORK/seg2b.mp4"
screencast_part 540 $((LAST - 539)) 8 "$WORK/seg2c.mp4"
printf "file '%s'\n" "$WORK/seg2a.mp4" "$WORK/seg2b.mp4" "$WORK/seg2c.mp4" > "$WORK/concat2.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$WORK/concat2.txt" -c copy "$WORK/seg2.mp4"

# seg1: title 4s
ffmpeg -y -v error -loop 1 -t 4 -i "$CARDS/title.png" -f lavfi -t 4 -i "$(silence)" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 128k -shortest "$WORK/seg1.mp4"
# seg2: screencast (built above from three paced parts into $WORK/seg2.mp4)
# seg3: short card 3s
ffmpeg -y -v error -loop 1 -t 3 -i "$CARDS/short-card.png" -f lavfi -t 3 -i "$(silence)" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 128k -shortest "$WORK/seg3.mp4"
# seg4: gravity Short, pillarboxed, original audio
ffmpeg -y -v error -i "$SHORT" \
  -vf "scale=405:720,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x101014,format=yuv420p" \
  -c:v libx264 -preset medium -crf 20 -r 30 -c:a aac -b:a 128k -ar 44100 "$WORK/seg4.mp4"
# seg5: outro 4s
ffmpeg -y -v error -loop 1 -t 4 -i "$CARDS/outro.png" -f lavfi -t 4 -i "$(silence)" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 128k -shortest "$WORK/seg5.mp4"

printf "file '%s'\n" "$WORK/seg1.mp4" "$WORK/seg2.mp4" "$WORK/seg3.mp4" "$WORK/seg4.mp4" "$WORK/seg5.mp4" > "$WORK/concat.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$WORK/concat.txt" -c copy "$OUT"

echo "=== result ==="
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,width,height,codec_name -of default=noprint_wrappers=1 "$OUT"
ls -la "$OUT"
