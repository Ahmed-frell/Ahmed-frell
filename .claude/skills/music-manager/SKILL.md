---
name: music-manager
description: Find, license-check, download, cache, beat-sync and mix songs, background music (BGM) and sound effects into videos. Use it automatically whenever the user mentions a song, music, BGM, background score, track, artist, beat, sound effect/SFX or a music link (Spotify, YouTube, Shazam, Apple Music) while editing a video, and before any other editing skill touches audio. It works alongside the video-editing skills (podcast-redword-kinetic-edit, bluezone, premium-reel-editor and others) and feeds their `music` input without replacing them. Commands /music-manager, /music-search, /music-download, /music-sync and /music-mix.
---

# Music Manager

Everything runs through one reusable CLI, so don't write new audio code:
`python3 ~/.claude/skills/music-manager/scripts/mm.py <command>` (Windows: `py -3 ...\scripts\mm.py`, or `scripts\mm.cmd`;
Mac/Linux: `scripts/mm`). Run `mm.py doctor` once per session to see tools, keys and which sources are reachable.

## Rules (non-negotiable)
1. **Legal sources only.** Search official APIs (Openverse, Freesound, Jamendo) and download only from `permitted_download_hosts`.
   Never fetch audio from YouTube, Spotify, Apple Music, SoundCloud, TikTok, Instagram, Shazam or "downloader" sites (`blocked_hosts`).
2. **Exact song first; never substitute silently.** If a named song has no cleared exact match (exit code 3, `substitution_warning`),
   tell the user plainly and offer three choices: (a) they supply a file they're licensed to use → `mm.py import`; (b) add the song from
   Instagram's or TikTok's in-app music library when posting; (c) a licensed alternative from the results. Use (c) only after they say yes,
   with `download --accept-substitute`.
3. **Check local first.** `search` looks in the cache, `local_dirs` and `--project DIR` before going online, and `download` reuses the cache.
4. **Commercial use is verified.** Only CC0, the Public Domain Mark, CC BY and CC BY-SA count as cleared for commercial video. NC and ND licences,
   and unknown licences, are refused unless the user explicitly says the video is non-commercial (`--all-licenses` plus `--allow-uncleared`).
   Every download writes a `.license.json` sidecar and a ledger entry. Every mix writes `<out>.music.json` and `<out>.CREDITS.txt`.
   Paste the credit line into the post caption when the licence asks for attribution (CC BY/BY-SA).
5. **Originals are never modified.** `mix` refuses to overwrite its inputs and always writes a new file.
6. **User-supplied audio** (a file they bought, licensed or own) goes through `import --license user-licensed --rights-note "..."`. The
   rights are theirs to assert; record what they said.

## Workflow
1. `mm.py search "<the user's words>"`. It handles song names, "X by Y", artists, genres, moods, SFX words and links. Read the
   `EXACT`/`CLEARED` flags and any `!!` notice. For a reference link to a commercial platform, give the rule 2 options.
2. `mm.py download ref:N` downloads into the cache (or reuses it) and records the licence and credit.
3. (Beat-synced edit) `mm.py sync <audio> --video <v> [--hit-at T] [--emit render-reel] --out beats.json` returns tempo, beat times,
   strong onsets and the drop. `--hit-at` gives the song start that lands the drop on time T, e.g. the cut to a logo.
4. Pick one:
   - **Standalone:** `mm.py mix --video in.mp4 --music track -o out.mp4 [--start S | --hit-at T --hit-src DROP] [--duck 10] [--sfx cues.json]`.
     It trims to the video length, fades in and out, ducks under dialogue, crossfades multiple tracks (`--music a --music b --xfade 2`)
     and brings the result to −14 LUFS / −1 dBTP.
   - **Inside an editing skill's renderer** (podcast-redword-kinetic-edit `render_reel.py`): put the cached file path in its `music`
     block, `{src, start (negative = delay), gain_db, duck_db, fade_in, fade_out}`. `mix --emit render-reel` or `sync --emit render-reel`
     prints that block. The renderer does the ducking. Copy the credit from the sidecar into the job README.
5. Tell the user the track, its source, its licence and the credit line, and say whether it's the exact song or a substitute they approved.

## Sound effects
`search "whoosh transition"` (SFX words switch Openverse to sound effects). Mix them with `--sfx cues.json`
(`[{"file": "...", "t": 3.2, "gain_db": -12}]`), or keep the editing skill's built-in synthetic SFX.

## Config and keys
Defaults are in `config.default.json`. Overrides go in `<data_dir>/config.json` (`doctor` prints the path): `local_dirs`, gains, the duck amount and hosts.
Freesound needs `FREESOUND_API_KEY` and Jamendo needs `JAMENDO_CLIENT_ID`, both free, set as environment variables or as a proxy-injected secret.
Openverse needs no key. Details of licences, sources and commercial-song handling are in `references/licensing.md`.
In a cloud session the network allowlist must include `api.openverse.org` and the audio hosts listed in `permitted_download_hosts`.
