---
description: Beat-detect a track (librosa) and line its drop up with a moment in the video
argument-hint: <audio> [--video V] [--hit-at SECONDS] [--emit render-reel]
---
Follow the music-manager skill. Run `python3 ~/.claude/skills/music-manager/scripts/mm.py sync $ARGUMENTS --out <job>/work/beats.json` and summarise tempo, beat count, the drop time,
and (with --hit-at) the music start/delay to use. When the edit uses podcast-redword-kinetic-edit, put the start in its `music` block and,
if the user wants cuts on the beat, use `beats_on_timeline` for zoom/punch events.
