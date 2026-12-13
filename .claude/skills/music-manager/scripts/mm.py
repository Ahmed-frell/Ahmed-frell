#!/usr/bin/env python3
"""Music Manager CLI. One entry point so Claude runs a command instead of writing code.

  mm.py search   "<natural-language request>" [--json] [--limit N] [--all-licenses] [--project DIR]
  mm.py download <result-id | ref:N | URL> [--from-search FILE] [--accept-substitute]
  mm.py import   <file> --license CODE|user-licensed --title T [--artist A] [--source S] [--rights-note "..."]
  mm.py sync     <audio> [--video V] [--hit-at SEC] [--emit render-reel] [--out FILE]
  mm.py mix      --video V --music A [--music B ...] -o OUT [--start S] [--delay D] [--gain dB] [--duck dB] [--fade-in s] [--fade-out s]
                 [--hit-at T --hit-src S] [--xfade s] [--sfx cues.json] [--no-duck] [--overwrite] [--emit render-reel]
  mm.py ledger   [--project DIR]          mm.py cache [--clear]          mm.py doctor

Exit code 3 = the requested song was not found as an exact, cleared match (Claude must tell the user before substituting).
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mm_lib as L

LAST = None  # path of the last search results file


def _last_path(cfg):
    return cfg['data_dir'] / 'last_search.json'


# ============================================================================================== search
def cmd_search(a, cfg):
    req = L.parse_request(a.request)
    commercial = cfg['require_commercial'] and not a.all_licenses
    results, errors = [], {}
    local = L.scan_local(cfg, a.project or [])
    for t in local:
        s, ex = L.score(t, req)
        if s > 0:
            results.append(dict(t, score=s, exact=ex))
    have_exact_local = any(r['exact'] and L.cleared_for_video(r['license'], commercial) for r in results)
    if not have_exact_local and not a.local_only:
        for name in cfg['sources']:
            try:
                for t in L.SOURCES[name](cfg, req, limit=a.limit, commercial=commercial):
                    s, ex = L.score(t, req); results.append(dict(t, score=s, exact=ex))
            except Exception as e:  # network blocked, no key, rate limit... report, keep going
                errors[name] = f'{type(e).__name__}: {e}'[:160]
    for r in results:
        r['cleared'] = L.cleared_for_video(r['license'], commercial)
    results.sort(key=lambda r: (r['cleared'], r['exact'], r['score']), reverse=True)
    results = results[:a.limit]
    for i, r in enumerate(results, 1):
        r['ref'] = f'ref:{i}'
    status = 'exact' if any(r['exact'] and r['cleared'] for r in results) else ('alternatives' if results else 'none')
    out = {'request': req, 'status': status, 'commercial_required': commercial, 'results': results, 'source_errors': errors}
    if req['link_kind'] == 'reference':
        out['notice'] = ('Reference link to a commercial platform: the song itself is not downloadable from authorised sources. '
                         'Options: (1) the user supplies a file they are licensed to use -> mm.py import; (2) add the song in the Instagram/TikTok '
                         'app music library when posting; (3) a licensed alternative, only after the user agrees.')
    if req['title'] and status != 'exact':
        out['substitution_warning'] = (f'No cleared exact match for "{req["title"]}"{" by " + req["artist"] if req["artist"] else ""}. '
                                       'Any result below is a SUBSTITUTE: tell the user and get their OK before using it.')
    _last_path(cfg).write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False, default=str)); return 3 if 'substitution_warning' in out else 0
    print(f"REQUEST  kind={req['kind']} title={req['title']!r} artist={req['artist']!r} genres={req['genres']} moods={req['moods']} query={req['query']!r}")
    for k in ('notice', 'substitution_warning'):
        if k in out: print(f'!! {out[k]}')
    for name, e in errors.items(): print(f'   source {name}: unavailable ({e})')
    if not results: print('No results.')
    for r in results:
        lic = r['license']; flag = 'EXACT' if r['exact'] else '     '
        ok = 'CLEARED' if r['cleared'] else 'NOT-CLEARED'
        print(f"{r['ref']:7s} {flag} {ok:11s} {r['duration']:6.1f}s  {r.get('title','')[:38]!r:42s} {r.get('artist','')[:22]:22s} {lic['label'][:22]:22s} [{r['source']}] {r['origin']}")
    print(f'(saved to {_last_path(cfg)}; download with: mm.py download ref:N)')
    return 3 if 'substitution_warning' in out else 0


# ============================================================================================== download / import
def cmd_download(a, cfg):
    srch = json.loads(Path(a.from_search or _last_path(cfg)).read_text())
    target = a.item
    if target.startswith('ref:') or target.isdigit():
        n = int(target.split(':')[-1]); track = srch['results'][n - 1]
    elif target.startswith('http'):
        hits = [r for r in srch['results'] if r.get('download_url') == target or r.get('landing_url') == target]
        if not hits:
            sys.exit('URL not in the last search results: search for it first so its licence is known (or use mm.py import for your own file).')
        track = hits[0]
    else:
        hits = [r for r in srch['results'] if str(r['id']) == target]
        if not hits: sys.exit('id not found in last search')
        track = hits[0]
    if srch['request'].get('title') and not track['exact'] and not a.accept_substitute:
        print(f"!! '{track['title']}' is NOT the requested song '{srch['request']['title']}'. Ask the user; re-run with --accept-substitute only after they agree.")
        return 3
    if not track['cleared'] and not a.allow_uncleared:
        sys.exit(f"Refusing: licence '{track['license']['label']}' is not cleared for {'commercial ' if srch['commercial_required'] else ''}video use.")
    if track['origin'] in ('local', 'cache'):
        print(f"ALREADY LOCAL (no download): {track['file']}"); _write_sidecar(Path(track['file']), track); return 0
    idx = L.cache_index(cfg); key = L.cache_key(track['source'], track['id'])
    if key in idx and Path(idx[key]['file']).exists():
        print(f"CACHED (no download): {idx[key]['file']}"); return 0
    url = track.get('download_url')
    if not url: sys.exit('This result has no downloadable file.')
    ext = Path(url.split('?')[0]).suffix.lower()
    ext = ext if ext in L.AUDIO_EXT else '.mp3'
    safe = ''.join(c if c.isalnum() or c in ' -_' else '_' for c in f"{track.get('artist','')} - {track.get('title','')}").strip()[:80] or key
    dest = cfg['cache_dir'] / f'{safe} [{key}]{ext}'
    L.download_file(cfg, url, dest)
    p = L.probe(dest)
    if not p['has_audio'] or p['duration'] <= 0:
        dest.unlink(missing_ok=True); sys.exit('Downloaded file has no readable audio; deleted.')
    meta = {k: track.get(k) for k in ('source', 'id', 'title', 'artist', 'tags', 'license', 'license_url', 'landing_url', 'attribution_text', 'download_url')}
    meta.update(file=str(dest), duration=p['duration'], cache_key=key, attribution=L.attribution_line(track))
    idx[key] = meta; L.save_cache_index(cfg, idx); _write_sidecar(dest, meta)
    L.ledger_add(cfg, dict(event='download', **meta))
    print(f'DOWNLOADED {dest} ({p["duration"]:.1f}s)\nLICENCE    {track["license"]["label"]}  commercial_ok={track["license"]["commercial_ok"]}\nCREDIT     {meta["attribution"]}')
    return 0


def _write_sidecar(audio, meta):
    side = Path(str(audio) + '.license.json')
    if not side.exists():
        try:
            side.write_text(json.dumps({k: meta.get(k) for k in ('source', 'id', 'title', 'artist', 'license', 'license_url', 'landing_url', 'attribution', 'rights_note')},
                                       indent=1, ensure_ascii=False, default=str))
        except OSError:
            pass


def cmd_import(a, cfg):
    """Add a file the user owns or licensed (their asserted rights) to the library, with a licence sidecar. The original stays untouched."""
    src = Path(a.file)
    if not src.exists(): sys.exit('file not found')
    p = L.probe(src)
    if not p['has_audio']: sys.exit('no audio stream in that file')
    lic = L.classify_license(a.license)
    key = L.cache_key('import', f'{src.resolve()}:{src.stat().st_size}')
    dest = cfg['cache_dir'] / f'{(a.artist + " - ") if a.artist else ""}{a.title} [{key}].m4a'
    if not dest.exists():  # extract audio only (works for video files too), original untouched
        L.run([L.tool('ffmpeg'), '-v', 'error', '-y', '-i', str(src), '-vn', '-c:a', 'aac', '-b:a', '256k', str(dest)])
    meta = {'source': a.source or 'user-supplied', 'id': key, 'title': a.title, 'artist': a.artist, 'tags': [], 'license': lic,
            'license_url': a.license_url or '', 'landing_url': '', 'rights_note': a.rights_note or 'User states they hold the rights to use this audio.',
            'file': str(dest), 'duration': L.probe(dest)['duration'], 'cache_key': key, 'original': str(src.resolve())}
    meta['attribution'] = L.attribution_line(meta)
    idx = L.cache_index(cfg); idx[key] = meta; L.save_cache_index(cfg, idx); _write_sidecar(dest, meta)
    L.ledger_add(cfg, dict(event='import', **meta))
    print(f'IMPORTED {dest} ({meta["duration"]:.1f}s) licence={lic["label"]}')


# ============================================================================================== sync (beats)
def _load_mono(path, sr=22050):
    raw = subprocess.run([L.tool('ffmpeg'), '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    import numpy as np
    return np.frombuffer(raw, np.float32).copy(), sr


def cmd_sync(a, cfg):
    import numpy as np
    y, sr = _load_mono(a.audio)
    try:
        import librosa
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units='time')
        strength = onset_env[librosa.time_to_frames(onsets, sr=sr)] if len(onsets) else np.array([])
        engine = f'librosa {librosa.__version__}'
        tempo = float(np.atleast_1d(tempo)[0])
    except ImportError:  # fallback: energy-flux onsets + autocorrelation tempo (no librosa)
        hop = 512; fr = np.lib.stride_tricks.sliding_window_view(np.pad(y, (0, 2048)), 2048)[::hop]
        spec = np.abs(np.fft.rfft(fr * np.hanning(2048), axis=1)); flux = np.maximum(np.diff(np.log1p(spec), axis=0), 0).sum(1)
        flux = (flux - flux.mean()) / (flux.std() + 1e-9); t = np.arange(len(flux)) * hop / sr
        pk = [i for i in range(1, len(flux) - 1) if flux[i] > 1.0 and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]]
        onsets = t[pk]; strength = flux[pk]
        ac = np.correlate(flux, flux, 'full')[len(flux) - 1:]; lo, hi = int(60 / 180 * sr / hop), int(60 / 70 * sr / hop)
        lag = lo + int(np.argmax(ac[lo:hi])); tempo = 60 * sr / hop / lag; beats = np.arange(onsets[0] if len(onsets) else 0, len(y) / sr, 60 / tempo)
        engine = 'fallback (install librosa for accurate beats)'
    # drop / hit: biggest short-term loudness jump
    win = int(sr * 0.25); rms = np.sqrt(np.convolve(y ** 2, np.ones(win) / win, 'same')[::win // 2] + 1e-12); db = 20 * np.log10(rms)
    jump = np.diff(db, prepend=db[0]); k = int(np.argmax(jump[4:])) + 4; drop = k * (win // 2) / sr
    strong = [float(o) for o, s in sorted(zip(onsets, strength), key=lambda p: -p[1])[:24]]
    res = {'audio': str(a.audio), 'engine': engine, 'duration': round(len(y) / sr, 3), 'tempo_bpm': round(tempo, 2),
           'beat_times': [round(float(b), 3) for b in beats], 'strong_onsets': sorted(round(s, 3) for s in strong), 'drop_time': round(drop, 3),
           'drop_jump_db': round(float(jump[k]), 1)}
    if a.video:
        res['video_duration'] = round(L.probe(a.video)['duration'], 3)
    if a.hit_at is not None:  # where to start the song so its drop lands on a picture moment (e.g. the cut to the logo)
        start = drop - a.hit_at
        res['align'] = {'hit_at': a.hit_at, 'music_start': round(max(0, start), 3), 'music_delay': round(max(0, -start), 3),
                        'note': 'pass --start/--delay to mm.py mix, or music.start (negative = delay) to render_reel'}
    if a.emit == 'render-reel':
        t0 = res.get('align', {}).get('music_start', 0) - res.get('align', {}).get('music_delay', 0)
        dur = res.get('video_duration') or res['duration']
        on_tl = [round(b - t0, 3) for b in res['beat_times'] if 0 < b - t0 < dur]
        res['render_reel'] = {'music_start': round(t0, 3), 'beats_on_timeline': on_tl,
                              'sfx': [{'kind': 'tick', 't': b, 'gain_db': -26} for b in on_tl[::4]]}
    txt = json.dumps(res, indent=1)
    if a.out: Path(a.out).write_text(txt)
    print(txt if a.verbose or a.out is None else f"tempo {res['tempo_bpm']} BPM, {len(res['beat_times'])} beats, drop at {res['drop_time']}s -> {a.out}")
    if a.out is None and not a.verbose: pass


# ============================================================================================== mix
def _loudnorm_measure(path, ff):
    out = subprocess.run([ff, '-hide_banner', '-i', str(path), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(out[out.rfind('{'):out.rfind('}') + 1]); return float(j['input_i']), float(j['input_tp'])


def cmd_mix(a, cfg):
    ff = L.tool('ffmpeg'); mx = cfg['mix']
    video, out = Path(a.video), Path(a.output)
    if out.resolve() == video.resolve() or any(out.resolve() == Path(m).resolve() for m in a.music):
        sys.exit('Output must be a new file: originals are never overwritten.')
    if out.exists() and not a.overwrite:
        sys.exit(f'{out} exists; pass --overwrite (originals are still never touched).')
    vp = L.probe(video); dur = vp['duration']
    if dur <= 0: sys.exit('cannot read video duration')
    gain = a.gain if a.gain is not None else mx['music_gain_db']
    duck = 0 if a.no_duck or not vp['has_audio'] else (a.duck if a.duck is not None else mx['duck_db'])
    fi = a.fade_in if a.fade_in is not None else mx['fade_in']; fo = a.fade_out if a.fade_out is not None else mx['fade_out']
    start, delay = a.start, a.delay
    if a.hit_at is not None and a.hit_src is not None:  # land the song's hit (hit_src, seconds in the song) on video time hit_at
        s = a.hit_src - a.hit_at; start, delay = max(0.0, s), max(0.0, -s)
    # loud masters (e.g. -5 dB RMS) get extra attenuation so the default gain behaves the same for every track
    auto = []
    for m in a.music:
        y, sr = _load_mono(m, 8000); import numpy as np
        r = 20 * math.log10(float(np.sqrt((y[int(start * sr):int((start + 30) * sr)] ** 2).mean())) + 1e-9)
        # level-match: at the default gain the bed sits near -22 dBFS before ducking, whatever the master's loudness;
        # --gain moves it relative to that (e.g. --gain -12 = 4 dB louder than default, --gain -20 = 4 dB quieter)
        target = -22.0 + (gain - mx['music_gain_db'])
        auto.append(float(min(6.0, max(-30.0, target - (r + gain)))))
    inputs = ['-i', str(video)]
    for m in a.music: inputs += ['-ss', f'{start:.3f}', '-i', str(m)]
    fc = []; n = len(a.music)
    for i in range(n):
        fc.append(f'[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain + auto[i]:.2f}dB[m{i}]')
    if n == 1:
        fc.append(f'[m0]anull[mus]')
    else:  # chain crossfades between tracks
        prev = 'm0'
        for i in range(1, n):
            fc.append(f'[{prev}][m{i}]acrossfade=d={a.xfade or mx["crossfade"]}:c1=tri:c2=tri[x{i}]'); prev = f'x{i}'
        fc.append(f'[{prev}]anull[mus]')
    body_end = max(0.0, dur - fo)
    fc.append(f'[mus]adelay={int(delay * 1000)}:all=1,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:st={delay:.3f}:d={fi},'
              f'afade=t=out:st={body_end:.3f}:d={fo},apad=whole_dur={dur:.3f}[bed]')
    if vp['has_audio']:
        fc.append(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={dur:.3f},atrim=0:{dur:.3f}[dlg]')
        if duck > 0:  # sidechain: the dialogue pushes the music down while anyone speaks (gain calibrated to the voice level)
            dy, dsr = _load_mono(video, 8000); lsc, speech_db = L.duck_level_sc(dy, dsr, duck)
            fc.append('[dlg]asplit=2[dlg1][key0]'); fc.append('[key0]highpass=f=150,lowpass=f=6000[key]')
            fc.append(f'[bed][key]sidechaincompress=threshold=0.012:ratio=20:attack=10:release=350:knee=2:level_sc={lsc:.2f}[bedd]')
            fc.append('[dlg1][bedd]amix=inputs=2:normalize=0[pre]')
        else:
            fc.append('[dlg][bed]amix=inputs=2:normalize=0[pre]')
    else:
        fc.append('[bed]anull[pre]')
    if a.sfx:  # cues: [{"file": "...", "t": 3.2, "gain_db": -12}]
        cues = json.loads(Path(a.sfx).read_text()); base = len(a.music) + 1; mixin = '[pre]'
        for j, c in enumerate(cues):
            inputs += ['-i', c['file']]
            fc.append(f'[{base + j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c.get("gain_db", -12)}dB,adelay={int(c["t"] * 1000)}:all=1[s{j}]')
            mixin += f'[s{j}]'
        fc.append(f'{mixin}amix=inputs={len(cues) + 1}:normalize=0[pre2]'); last = 'pre2'
    else:
        last = 'pre'
    tmp = Path(tempfile.mkdtemp()) / 'premix.wav'
    L.run([ff, '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-t', f'{dur:.3f}', '-c:a', 'pcm_s24le', str(tmp)])
    # loudness: measure, apply linear gain toward target, limit to the true-peak ceiling, verify
    I, _ = _loudnorm_measure(tmp, ff); g = mx['target_lufs'] - I; lim = 10 ** ((mx['true_peak_db'] - 0.3) / 20)
    L.run([ff, '-v', 'error', '-y', '-i', str(video), '-i', str(tmp), '-filter_complex', f'[1:a]volume={g:.2f}dB,alimiter=limit={lim:.3f}:level=false[a]',
           '-map', '0:v?', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{dur:.3f}', '-movflags', '+faststart', str(out)])
    I2, TP = _loudnorm_measure(out, ff)
    shutil.rmtree(tmp.parent, ignore_errors=True)
    # credits + ledger
    credits = []
    idx = L.cache_index(cfg)
    for m in a.music:
        side = Path(str(m) + '.license.json'); meta = json.loads(side.read_text()) if side.exists() else None
        if not meta:
            meta = next((v for v in idx.values() if Path(v['file']).resolve() == Path(m).resolve()), None)
        credits.append(meta or {'file': str(m), 'license': {'label': 'UNKNOWN — no licence record'}, 'attribution': f'{Path(m).name} — licence unknown'})
    side = {'video_in': str(video.resolve()), 'video_out': str(out.resolve()), 'music': credits,
            'settings': {'start': start, 'delay': delay, 'gain_db': gain, 'auto_trim_db': auto, 'duck_db': duck, 'fade_in': fi, 'fade_out': fo,
                         'duck_level_sc': locals().get('lsc'), 'speech_db': locals().get('speech_db')},
            'loudness': {'integrated_lufs': round(I2, 1), 'true_peak_db': round(TP, 1)}}
    Path(str(out) + '.music.json').write_text(json.dumps(side, indent=1, ensure_ascii=False, default=str))
    cred_txt = '\n'.join(c.get('attribution') or c.get('file', '') for c in credits)
    Path(str(out.with_suffix('')) + '.CREDITS.txt').write_text('Music credits\n' + cred_txt + '\n')
    L.ledger_add(cfg, {'event': 'mix', 'video_out': str(out.resolve()), 'music': [c.get('attribution') for c in credits]})
    unknown = [c for c in credits if 'UNKNOWN' in str(c.get('license', {}).get('label', ''))]
    print(f'MIXED {out}  ({dur:.1f}s)  loudness {I2:.1f} LUFS, true peak {TP:.1f} dBTP\nCREDITS\n{cred_txt}')
    if unknown: print('!! One or more tracks have no licence record: confirm rights with the user before publishing.')
    if a.emit == 'render-reel':
        print(json.dumps({'music': {'src': str(a.music[0]), 'start': start - delay, 'gain_db': gain + auto[0], 'duck_db': duck, 'fade_in': fi, 'fade_out': fo}}))


# ============================================================================================== ledger / cache / doctor
def cmd_ledger(a, cfg):
    p = cfg['data_dir'] / 'ledger.jsonl'
    if not p.exists(): print('ledger empty'); return
    for line in p.read_text(encoding='utf-8').splitlines()[-a.last:]:
        e = json.loads(line); print(e['logged_at'], e['event'], e.get('attribution') or e.get('video_out') or '', e.get('music') or '')


def cmd_cache(a, cfg):
    idx = L.cache_index(cfg)
    if a.clear:
        for v in idx.values(): Path(v['file']).unlink(missing_ok=True)
        L.save_cache_index(cfg, {}); print('cache cleared'); return
    for k, v in idx.items(): print(k, f"{v.get('duration', 0):6.1f}s", v['license']['label'][:20], v['file'])
    print(f'{len(idx)} tracks in {cfg["cache_dir"]}')


def cmd_doctor(a, cfg):
    import importlib.util, platform, urllib.request
    print(f'OS {platform.system()} {platform.release()}  Python {sys.version.split()[0]}')
    for t in ('ffmpeg', 'ffprobe'):
        print(f'{t:8s}', os.environ.get(t.upper() + '_PATH') or shutil.which(t) or 'MISSING')
    for m in ('numpy', 'librosa', 'soundfile'):
        print(f'{m:8s}', 'ok' if importlib.util.find_spec(m) else 'MISSING (pip install ' + m + ')')
    print('cache   ', cfg['cache_dir']); print('data    ', cfg['data_dir'], '(config.json here overrides defaults)')
    print('keys     FREESOUND_API_KEY', 'set' if os.environ.get('FREESOUND_API_KEY') else 'not set', '| JAMENDO_CLIENT_ID', 'set' if os.environ.get('JAMENDO_CLIENT_ID') else 'not set')
    for name, url in (('openverse', 'https://api.openverse.org/v1/audio/?q=test&page_size=1'), ('freesound', 'https://freesound.org/apiv2/'),
                      ('jamendo', 'https://api.jamendo.com/v3.0/')):
        try:
            urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'music-manager/1.0'}), timeout=12); st = 'reachable'
        except urllib.error.HTTPError as e:
            st = f'reachable (HTTP {e.code})'
        except Exception as e:
            st = f'BLOCKED/unreachable ({type(e).__name__})'
        print(f'source   {name:10s} {st}')


def main():
    ap = argparse.ArgumentParser(prog='mm', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('search'); s.add_argument('request'); s.add_argument('--json', action='store_true'); s.add_argument('--limit', type=int, default=12)
    s.add_argument('--all-licenses', action='store_true'); s.add_argument('--local-only', action='store_true'); s.add_argument('--project', action='append')
    d = sp.add_parser('download'); d.add_argument('item'); d.add_argument('--from-search'); d.add_argument('--accept-substitute', action='store_true')
    d.add_argument('--allow-uncleared', action='store_true')
    im = sp.add_parser('import'); im.add_argument('file'); im.add_argument('--license', required=True); im.add_argument('--title', required=True)
    im.add_argument('--artist', default=''); im.add_argument('--source', default=''); im.add_argument('--license-url', default=''); im.add_argument('--rights-note', default='')
    y = sp.add_parser('sync'); y.add_argument('audio'); y.add_argument('--video'); y.add_argument('--hit-at', type=float)
    y.add_argument('--emit', choices=['render-reel']); y.add_argument('--out'); y.add_argument('--verbose', action='store_true')
    m = sp.add_parser('mix'); m.add_argument('--video', required=True); m.add_argument('--music', action='append', required=True); m.add_argument('-o', '--output', required=True)
    for f in ('--start', '--delay'): m.add_argument(f, type=float, default=0.0)
    for f in ('--gain', '--duck', '--fade-in', '--fade-out', '--hit-at', '--hit-src', '--xfade'): m.add_argument(f, type=float)
    m.add_argument('--sfx'); m.add_argument('--no-duck', action='store_true'); m.add_argument('--overwrite', action='store_true'); m.add_argument('--emit', choices=['render-reel'])
    lg = sp.add_parser('ledger'); lg.add_argument('--last', type=int, default=30)
    c = sp.add_parser('cache'); c.add_argument('--clear', action='store_true')
    sp.add_parser('doctor')
    a = ap.parse_args(); cfg = L.load_config()
    rc = {'search': cmd_search, 'download': cmd_download, 'import': cmd_import, 'sync': cmd_sync, 'mix': cmd_mix,
          'ledger': cmd_ledger, 'cache': cmd_cache, 'doctor': cmd_doctor}[a.cmd](a, cfg)
    sys.exit(rc or 0)


if __name__ == '__main__':
    main()
