#!/usr/bin/env bash
# render_long.sh PROJECT [SCALE=0.5] [CHUNK_S=10]  -> PROJECT/out.mp4
# One call renders ONE chunk (stays under the 300 s sandbox limit). Run it again until it prints "DONE".
# State lives in PROJECT/.render/ so a reset or a new message resumes where it stopped.
set -eu
P="$(cd "$1" && pwd)"; SCALE="${2:-0.5}"; CH="${3:-10}"
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; W="$P/.render"; mkdir -p "$W"
TOTAL=$(python3 - "$P/short.json" "$P/audio/voice.mp3" <<'PY'
import json,sys,subprocess
d=json.load(open(sys.argv[1])); e=d.get("end")
if isinstance(e,(int,float)): print(e)
else: print(float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",sys.argv[2]]).decode().strip())+1)
PY
)
N=$(ls "$W"/c*.mp4 2>/dev/null | wc -l); FROM=$((N*CH)); TO=$((FROM+CH))
if python3 -c "import sys; sys.exit(0 if $FROM < float('$TOTAL') else 1)"; then
  (cd "$R/stage" && node render.mjs "$P/short.json" "$W/c$((N+1)).mp4" --scale "$SCALE" --from "$FROM" --to "$TO" --no-audio)
  echo "CHUNK $((N+1)) done ($FROM-$TO s of $TOTAL s). Run again."; exit 0
fi
: > "$W/list.txt"; for f in $(ls "$W"/c*.mp4 | sort -V); do echo "file '$f'" >> "$W/list.txt"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$W/list.txt" -c copy "$W/video.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$W/video.mp4"); FADE=$(python3 -c "print(max(0,$DUR-1.5))")
MDB=$(python3 - "$P/short.json" <<'PY'
import json,sys; print(json.load(open(sys.argv[1])).get("musicDb",-18))
PY
)
ffmpeg -y -loglevel error -i "$W/video.mp4" -i "$P/audio/voice.mp3" -i "$P/audio/music.mp3" \
 -filter_complex "[2:a]volume=${MDB}dB,afade=t=out:st=$FADE:d=1.5[m];[1:a][m]amix=inputs=2:duration=longest:normalize=0[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -t "$DUR" "$W/mixed.mp4"
ffmpeg -y -loglevel error -i "$W/mixed.mp4" -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy "$P/out.mp4"
echo DONE; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact "$P/out.mp4"
