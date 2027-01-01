#!/bin/bash
# Render every shot to clips/<id>.mp4 as soon as its full-quality plates exist. Resumable; ends when all 59 clips exist.
# Usage: scripts/render_clips.sh [workers=2]
cd "$(dirname "$0")/.."; W=${1:-2}; C=clips; [ "$STAIN_LANG" = en ] && C=clips_en; mkdir -p $C
while true; do
  N=$(ls $C/*.mp4 2>/dev/null | grep -v tmp | wc -l)
  [ "$N" -ge 59 ] && { echo "ALL CLIPS DONE"; exit 0; }
  READY=$(python3 chars/run.py all --ready 2>/dev/null | awk '/^READY/{print $2}')
  if [ -z "$READY" ]; then sleep 90; continue; fi
  echo "$READY" | STAIN_STRICT=1 xargs -P "$W" -I{} python3 chars/run.py {} --clip 2>&1 | grep -v "^ "
done
