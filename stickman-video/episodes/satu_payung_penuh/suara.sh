# bash suara.sh [b3 b4 ...]   records parts 1-4, one after the other (or only these, in this order). A part that has everything is left at once, so the queue goes round several times:
#                      lines that get another delivery in story.py meanwhile (see sebutan in bahagian.py) are recorded in the next round.
#                      The seeds in takes.json make the same recordings as in the films. Part 5: potong.py
cd "$(dirname "$0")"
S=../../../.claude/skills/stickman-video
for b in ${*:-b1 b2 b3 b4 b1 b2 b3 b4 b1 b2 b3 b4}; do
  mkdir -p $b/work
  bash $S/studio voice $b >> $b/work/voice.log 2>&1
  echo "$b $(tail -1 $b/work/voice.log | cut -c1-150) $(date +%H:%M:%S)"
done
