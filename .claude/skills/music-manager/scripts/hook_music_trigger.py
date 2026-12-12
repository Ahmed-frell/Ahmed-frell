#!/usr/bin/env python3
"""UserPromptSubmit hook: if the prompt is about music/BGM/SFX, remind Claude to use the music-manager skill. Prints nothing otherwise."""
import json, re, sys
try:
    prompt = json.load(sys.stdin).get('prompt', '')
except Exception:
    sys.exit(0)
pat = r'\b(music|song|songs|bgm|background\s*(voice|score|track|audio)|soundtrack|track|beat|beats|sfx|sound\s*effects?|whoosh|riser|' \
      r'spotify|shazam|soundcloud|jamendo|freesound|artist|tune|instrumental|lofi|phonk|remix)\b|open\.spotify|shazam\.com|music\.apple'
if re.search(pat, prompt, re.I):
    print('[music-manager] This request mentions music/audio. Use the music-manager skill: run '
          '`python3 ~/.claude/skills/music-manager/scripts/mm.py search "<request>"` (local files and cache first, licensed sources only), '
          'never download from YouTube/Spotify/reel sites, never substitute a named song without telling the user, and record the licence.')
