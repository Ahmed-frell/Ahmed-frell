# Licensing and sources

| Licence | Commercial video | Modify (trim/mix) | Attribution | Music Manager |
|---|---|---|---|---|
| CC0 / Public Domain Mark | yes | yes | not required (nice to give) | cleared |
| CC BY | yes | yes | **required** | cleared, credit written |
| CC BY-SA | yes | yes | **required**, derivative under same licence | cleared, flag share-alike |
| CC BY-NC / BY-NC-SA | **no** | yes | required | refused for commercial |
| CC BY-ND / BY-NC-ND | ND: no edits allowed | **no** | required | refused (mixing is an adaptation) |
| Unknown / missing | — | — | — | refused (not cleared) |
| user-licensed | user's assertion | — | per their licence | allowed, rights note recorded |

## Sources (official APIs only)
- **Openverse** `api.openverse.org/v1/audio/` (no key). CC audio aggregated from Jamendo, Freesound, Wikimedia Commons, ccMixter and others.
  Filter `license_type=commercial,modification`. Files come from the provider's own host, so those hosts must be allowed.
- **Freesound** `freesound.org/apiv2` (free key). Best for SFX. Downloads use the HQ MP3 preview, which carries the same licence; originals need OAuth.
- **Jamendo** `api.jamendo.com/v3.0` (free client_id). Many tracks are NC. Commercial use of NC tracks requires Jamendo Licensing (paid), which is outside this tool.
- **Local and user-supplied** files: the cache, `local_dirs`, project folders and `import`.

## Commercial songs (e.g. "São Paulo", a Bollywood hit, a viral phonk track)
These are copyrighted recordings. None of the authorised sources can provide them, and downloading them from YouTube, Spotify,
reel-downloader sites and the like is not permitted. What to tell the user:
1. **For Instagram or TikTok:** post the video without the song (or with a placeholder), then add the song from the app's own music library. The platform
   licenses it, and it avoids muting or copyright strikes.
2. **If they hold a licence** (purchased sync licence, their own production, a stock-library subscription such as Artlist, Epidemic Sound
   or Musicbed): they download it themselves from that service and we `import` it with `--license user-licensed`.
3. **Licensed alternative:** search by genre and mood, present the options as substitutes, and wait for a yes.

## Ledger
- `<data_dir>/ledger.jsonl` keeps every download, import and mix with the full licence record.
- `<audio>.license.json` sidecars sit next to cached files.
- `<video>.music.json` and `<video>.CREDITS.txt` are written next to every mix.
