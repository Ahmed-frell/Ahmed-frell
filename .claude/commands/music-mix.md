---
description: Mix licensed music (and SFX) under a video with trimming, fades, dialogue ducking and -14 LUFS, writing a new file
argument-hint: --video IN --music TRACK -o OUT [--start S | --hit-at T --hit-src S] [--duck dB] [--sfx cues.json]
---
Follow the music-manager skill. Run `python3 ~/.claude/skills/music-manager/scripts/mm.py mix $ARGUMENTS`. Never overwrite originals. Afterwards report loudness and true peak, the credits
(also saved as <OUT>.CREDITS.txt and <OUT>.music.json), and any track without a licence record.
