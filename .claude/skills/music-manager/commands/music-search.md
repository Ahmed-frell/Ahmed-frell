---
description: Find a song, BGM or SFX (local files and cache first, then licensed sources) with licence flags
argument-hint: <song name | "title" by artist | genre/mood | link>
---
Follow the music-manager skill rules. Run `python3 ~/.claude/skills/music-manager/scripts/mm.py search "$ARGUMENTS"` (Windows: `py -3 %USERPROFILE%\.claude\skills\music-manager\scripts\mm.py search ...`).
Show the top results as a short table (ref, exact?, cleared?, title, artist, licence, source, length). If there's a `!!` notice or exit code 3,
say clearly that the exact song isn't available from licensed sources and give the three options from the skill. Don't download anything yet.
