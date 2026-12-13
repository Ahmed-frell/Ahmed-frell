"""Music Manager shared library: config, paths (Mac/Windows/Linux), licences, local library, cache, sources, ffprobe.

Pure standard library + numpy (librosa only in sync). Every network call goes to an official API or a permitted download host.
"""
import hashlib, json, os, platform, re, shutil, subprocess, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
AUDIO_EXT = {'.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg', '.opus', '.aif', '.aiff'}


# ---------------------------------------------------------------------------------------------- paths & config
def _platform_dirs():
    home = Path.home(); sysname = platform.system()
    if sysname == 'Darwin':
        return home / 'Library/Caches/music-manager', home / 'Library/Application Support/music-manager'
    if sysname == 'Windows':
        local = Path(os.environ.get('LOCALAPPDATA', home / 'AppData/Local')); roam = Path(os.environ.get('APPDATA', home / 'AppData/Roaming'))
        return local / 'music-manager/Cache', roam / 'music-manager'
    return Path(os.environ.get('XDG_CACHE_HOME', home / '.cache')) / 'music-manager', \
        Path(os.environ.get('XDG_DATA_HOME', home / '.local/share')) / 'music-manager'


def load_config():
    cfg = json.loads((SKILL_DIR / 'config.default.json').read_text())
    cache, data = _platform_dirs()
    user_cfg = data / 'config.json'
    if user_cfg.exists():  # user overrides survive skill updates
        cfg.update(json.loads(user_cfg.read_text()))
    cfg['cache_dir'] = Path(os.path.expanduser(cfg.get('cache_dir') or cache))
    cfg['data_dir'] = Path(os.path.expanduser(cfg.get('data_dir') or data))
    cfg['local_dirs'] = [Path(os.path.expanduser(p)) for p in cfg.get('local_dirs', [])]
    for d in (cfg['cache_dir'], cfg['data_dir']):
        d.mkdir(parents=True, exist_ok=True)
    return cfg


def tool(name):
    """ffmpeg / ffprobe path: env override (FFMPEG_PATH / FFPROBE_PATH), then PATH."""
    p = os.environ.get(name.upper() + '_PATH') or shutil.which(name)
    if not p:
        hint = {'Darwin': 'brew install ffmpeg', 'Windows': 'winget install Gyan.FFmpeg'}.get(platform.system(), 'sudo apt-get install -y ffmpeg')
        sys.exit(f'{name} not found. Install it ({hint}) or set {name.upper()}_PATH.')
    return p


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(path):
    out = subprocess.run([tool('ffprobe'), '-v', 'error', '-show_entries', 'format=duration:format_tags=title,artist,album,genre:stream=codec_type',
                          '-of', 'json', str(path)], capture_output=True, text=True)
    try:
        j = json.loads(out.stdout or '{}')
    except json.JSONDecodeError:
        j = {}
    fmt = j.get('format', {}); tags = {k.lower(): v for k, v in (fmt.get('tags') or {}).items()}
    return {'duration': float(fmt.get('duration') or 0), 'title': tags.get('title', ''), 'artist': tags.get('artist', ''),
            'genre': tags.get('genre', ''), 'has_audio': any(s.get('codec_type') == 'audio' for s in j.get('streams', []))}


# ---------------------------------------------------------------------------------------------- text helpers
def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def tokens(s):
    return [t for t in norm(s).split() if t not in {'the', 'a', 'an', 'by', 'of', 'and', 'song', 'music', 'track', 'bgm'}]


GENRES = {'lofi', 'lo', 'fi', 'hiphop', 'hip', 'hop', 'trap', 'phonk', 'funk', 'jazz', 'piano', 'acoustic', 'ambient', 'cinematic', 'orchestral',
          'rock', 'pop', 'edm', 'electronic', 'house', 'techno', 'classical', 'folk', 'indie', 'rnb', 'soul', 'reggae', 'synthwave', 'drum', 'bass',
          'guitar', 'chill', 'corporate', 'trailer', 'epic', 'beats', 'instrumental', 'carnatic', 'indian', 'bollywood', 'malayalam'}
MOODS = {'happy', 'sad', 'dark', 'moody', 'uplifting', 'motivational', 'inspiring', 'energetic', 'calm', 'relaxing', 'tense', 'dramatic', 'emotional',
         'romantic', 'upbeat', 'aggressive', 'dreamy', 'suspense', 'mysterious', 'hopeful', 'powerful', 'slow', 'fast', 'luxury', 'premium'}
SFX_WORDS = {'whoosh', 'swoosh', 'impact', 'hit', 'riser', 'boom', 'click', 'pop', 'swipe', 'transition', 'glitch', 'ding', 'sfx', 'effect',
             'effects', 'applause', 'typing', 'camera', 'shutter', 'notification', 'swish', 'thud', 'braam', 'sub'}
REFERENCE_HOSTS = {'youtube.com', 'youtu.be', 'music.youtube.com', 'open.spotify.com', 'spotify.com', 'music.apple.com', 'shazam.com',
                   'www.shazam.com', 'soundcloud.com', 'tiktok.com', 'instagram.com', 'gaana.com', 'jiosaavn.com', 'wynk.in'}


def parse_request(text):
    """Natural-language request -> {kind, title, artist, genres, moods, link, query}."""
    req = {'raw': text, 'kind': 'music', 'title': '', 'artist': '', 'genres': [], 'moods': [], 'link': '', 'link_kind': '', 'query': ''}
    m = re.search(r'https?://\S+', text)
    if m:
        url = m.group(0).rstrip(').,'); req['link'] = url; host = urllib.parse.urlparse(url).netloc.lower().removeprefix('www.')
        req['link_kind'] = 'reference' if any(host == h.removeprefix('www.') or host.endswith('.' + h) for h in REFERENCE_HOSTS) else 'direct'
        if req['link_kind'] == 'reference':  # pull a readable title out of the slug, e.g. shazam.com/track/800058118/sao-paulo
            slug = urllib.parse.unquote(urllib.parse.urlparse(url).path).rstrip('/').split('/')[-1]
            looks_like_id = bool(re.fullmatch(r'[A-Za-z0-9_]{8,}', slug or '')) and bool(re.search(r'\d', slug or '')) and '-' not in slug
            if slug and not looks_like_id and not slug.isdigit() and slug not in ('watch', 'track', 'song'):
                req['title'] = slug.replace('-', ' ')
        text = text.replace(m.group(0), ' ')
    q = re.search(r'["“](.+?)["”]', text)
    if q:
        req['title'] = q.group(1)
    by = re.search(r'(?i)\b(?:song|track)?\s*([^,"]+?)\s+by\s+([^,."]+)', text)
    lead = r'(?i)^\s*(?:please\s+)?(?:add|use|put|play|find|get|download|search(?:\s+for)?|i\s+want|give\s+me)?\s*(?:the|a)?\s*(?:song|track|music|bgm)?\s*'
    tail = r'(?i)\s+(?:as|for|in|under|on|into)\s+(?:the\s+|my\s+|a\s+)?(?:bgm|background(?:\s+music)?|music|video|reel|edit|intro|outro).*$'
    if by and not req['title']:
        req['title'] = re.sub(lead, '', by.group(1)).strip(); req['artist'] = re.sub(tail, '', by.group(2)).strip()
    elif by:
        req['artist'] = re.sub(tail, '', by.group(2)).strip()
    if req['title'] and not req['artist']:
        ab = re.search(r'(?i)["”]\s*by\s+([^,."]+)', text)
        if ab: req['artist'] = re.sub(tail, '', ab.group(1)).strip()
    toks = tokens(text)
    req['genres'] = [t for t in toks if t in GENRES]; req['moods'] = [t for t in toks if t in MOODS]
    if any(t in SFX_WORDS for t in toks):
        req['kind'] = 'sfx'
    words = [t for t in toks if t not in {'add', 'use', 'put', 'want', 'need', 'some', 'background', 'for', 'video', 'reel', 'under', 'with', 'like', 'in',
                                           'my', 'this', 'please', 'give', 'me', 'find', 'download', 'play', 'sound', 'sounds', 'effect', 'effects', 'sfx', 'as'}]
    if not req['title'] and req['kind'] == 'music' and not req['link']:
        # an unquoted name ("FUNK TAKA (SLOWED)", "kesariya arijit") has words that are not genres/moods: treat it as a song title
        style = GENRES | MOODS | {'slowed', 'reverb', 'remix', 'sped', 'up', 'version', 'extended', 'instrumental', 'free', 'royalty', 'copyright', 'no',
                                  'intro', 'outro', 'reel', 'reels', 'short', 'shorts', 'loop', 'type', 'vibe', 'vibes', 'trending', 'viral'}
        if [w for w in words if w not in style and not w.isdigit()]:
            t = re.sub(r'(?i)^\s*(?:please\s+)?(?:add|use|put|play|find|get|download|search(?:\s+for)?)?\s*(?:the|a)?\s*(?:song|track|music|bgm)?\s*[:\-]?\s*', '', text)
            req['title'] = re.sub(r'(?i)\s+(?:as|for|in|under|on|into)\s+(?:the\s+|my\s+|a\s+)?(?:bgm|background(?:\s+music)?|music|video|reel|edit).*$', '', t).strip(' .')
    req['query'] = ' '.join(([req['title'], req['artist']] if req['title'] else words)).strip() or ' '.join(words)
    return req


# ---------------------------------------------------------------------------------------------- licences
def classify_license(code, version='', url=''):
    """-> dict(commercial_ok, modify_ok, attribution, label). Conservative: unknown == not cleared."""
    c = (code or '').lower().replace('_', '-').strip()
    if not c and url:
        u = url.lower()
        c = 'cc0' if 'publicdomain/zero' in u else 'pdm' if 'publicdomain/mark' in u else (re.search(r'licenses/([a-z-]+)/', u) or [None, ''])[1]
    label = (f'CC {c.upper()} {version}'.strip() if c not in ('cc0', 'pdm') else {'cc0': 'CC0 1.0 (public domain)', 'pdm': 'Public Domain Mark'}[c])
    nc, nd = 'nc' in c.split('-'), 'nd' in c.split('-')
    if c in ('cc0', 'pdm'):
        return {'code': c, 'label': label, 'commercial_ok': True, 'modify_ok': True, 'attribution': False}
    if c in ('by', 'by-sa'):
        return {'code': c, 'label': label, 'commercial_ok': True, 'modify_ok': True, 'attribution': True, 'share_alike': c == 'by-sa'}
    if c.startswith('by'):
        return {'code': c, 'label': label, 'commercial_ok': not nc, 'modify_ok': not nd, 'attribution': True}
    if c in ('user-licensed', 'user'):
        return {'code': 'user-licensed', 'label': 'Rights asserted by user', 'commercial_ok': None, 'modify_ok': True, 'attribution': False}
    return {'code': c or 'unknown', 'label': label or 'Unknown licence', 'commercial_ok': False, 'modify_ok': False, 'attribution': True}


def cleared_for_video(lic, commercial=True):
    """A track may be mixed into a (commercial) video only if it can be modified and, when required, used commercially."""
    if lic['code'] == 'user-licensed':
        return True
    return bool(lic['modify_ok'] and (lic['commercial_ok'] or not commercial))


def attribution_line(t):
    lic = t['license']; parts = [f'"{t.get("title") or "Untitled"}"']
    if t.get('artist'): parts.append(f'by {t["artist"]}')
    if t.get('source'): parts.append(f'({t["source"]})')
    s = ' '.join(parts) + f' — {lic["label"]}'
    if t.get('license_url'): s += f' {t["license_url"]}'
    if t.get('landing_url'): s += f' — {t["landing_url"]}'
    return s


# ---------------------------------------------------------------------------------------------- local library + cache
def cache_key(source, ident):
    return hashlib.sha1(f'{source}:{ident}'.encode()).hexdigest()[:16]


def cache_index(cfg):
    p = cfg['data_dir'] / 'cache_index.json'
    return json.loads(p.read_text()) if p.exists() else {}


def save_cache_index(cfg, idx):
    (cfg['data_dir'] / 'cache_index.json').write_text(json.dumps(idx, indent=1, ensure_ascii=False))


def scan_local(cfg, extra_dirs=()):
    """Audio files in the cache + configured folders (+ project folders). Tags read with ffprobe, memoised by mtime."""
    memo_p = cfg['data_dir'] / 'local_index.json'; memo = json.loads(memo_p.read_text()) if memo_p.exists() else {}
    out = []; seen = set(); idx = cache_index(cfg)
    for key, meta in idx.items():  # cached downloads carry full licence metadata
        f = Path(meta['file'])
        if f.exists():
            out.append(dict(meta, origin='cache')); seen.add(str(f.resolve()))
    for d in list(cfg['local_dirs']) + [Path(x) for x in extra_dirs]:
        if not d.exists():
            continue
        for f in d.rglob('*'):
            if f.suffix.lower() not in AUDIO_EXT or str(f.resolve()) in seen or len(out) > 5000:
                continue
            k = str(f.resolve()); st = f.stat().st_mtime
            if k not in memo or memo[k]['mtime'] != st:
                p = probe(f); sidecar = f.with_suffix(f.suffix + '.license.json')
                lic = json.loads(sidecar.read_text()) if sidecar.exists() else None
                memo[k] = {'mtime': st, 'title': p['title'] or f.stem, 'artist': p['artist'], 'genre': p['genre'], 'duration': p['duration'], 'license_meta': lic}
            m = memo[k]; lm = m.get('license_meta') or {}
            out.append({'source': 'local', 'id': k, 'file': k, 'title': m['title'], 'artist': m['artist'], 'tags': [m['genre']] if m['genre'] else [],
                        'duration': m['duration'], 'origin': 'local', 'license': lm.get('license') or classify_license(''),
                        'license_url': lm.get('license_url', ''), 'landing_url': lm.get('landing_url', ''), 'rights_note': lm.get('rights_note', 'no licence file next to this audio')})
            seen.add(k)
    memo_p.write_text(json.dumps(memo))
    return out


# ---------------------------------------------------------------------------------------------- scoring
def score(track, req):
    title, artist = norm(track.get('title', '')), norm(track.get('artist', ''))
    rt, ra = norm(req.get('title', '')), norm(req.get('artist', ''))
    hay = ' '.join([title, artist, norm(' '.join(track.get('tags') or [])), norm(track.get('genre', ''))])
    exact = bool(rt) and title == rt and (not ra or ra in artist or artist in ra)
    s = 100 if exact else 0
    if rt and rt in title: s += 40
    if ra and ra and ra in artist: s += 25
    q = tokens(req.get('query', '')); hits = sum(1 for t in q if t in hay.split()); s += 10 * hits
    s += 6 * sum(1 for t in req.get('genres', []) + req.get('moods', []) if t in hay)
    if s == 0:
        return 0, False  # nothing in the text matches: not a result, however handy the file is
    if track.get('origin') in ('cache', 'local'): s += 5  # prefer what we already have
    if track['license'].get('commercial_ok'): s += 3
    return s, exact


# ---------------------------------------------------------------------------------------------- network
def http_json(url, headers=None, timeout=25, retries=4):
    """GET JSON; on 429/5xx back off (honours Retry-After), since anonymous API tiers are rate-limited."""
    req = urllib.request.Request(url, headers={'User-Agent': 'music-manager/1.0', **(headers or {})})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise
            wait = e.headers.get('Retry-After')
            time.sleep(min(30, float(wait)) if wait and wait.replace('.', '').isdigit() else 2 ** (attempt + 1))


def host_permitted(cfg, url):
    host = urllib.parse.urlparse(url).netloc.lower().split(':')[0]
    if any(host == b or host.endswith('.' + b) for b in cfg['blocked_hosts']):
        return False
    return any(host == p or host.endswith('.' + p) for p in cfg['permitted_download_hosts'])


def download_file(cfg, url, dest):
    if not host_permitted(cfg, url):
        raise PermissionError(f'{urllib.parse.urlparse(url).netloc} is not a permitted download host (see config permitted_download_hosts).')
    req = urllib.request.Request(url, headers={'User-Agent': 'music-manager/1.0'})
    tmp = dest.with_suffix(dest.suffix + '.part')
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
        shutil.copyfileobj(r, f)
    tmp.replace(dest)
    return dest


# ---------------------------------------------------------------------------------------------- sources (official APIs)
def src_openverse(cfg, req, limit=20, commercial=True):
    """Openverse (WordPress Foundation) audio API: CC-licensed audio from Jamendo, Freesound, Wikimedia, ccMixter... No key needed."""
    params = {'q': req['query'] or ' '.join(req['genres'] + req['moods']) or 'music', 'page_size': limit}
    if commercial: params['license_type'] = 'commercial,modification'
    if req['kind'] == 'sfx': params['category'] = 'sound_effect'
    elif req['kind'] == 'music': params['category'] = 'music'
    j = http_json('https://api.openverse.org/v1/audio/?' + urllib.parse.urlencode(params))
    if not j.get('results') and 'category' in params:
        params.pop('category'); j = http_json('https://api.openverse.org/v1/audio/?' + urllib.parse.urlencode(params))
    out = []
    for r in j.get('results', []):
        lic = classify_license(r.get('license'), r.get('license_version', ''), r.get('license_url', ''))
        out.append({'source': f"openverse/{r.get('source') or r.get('provider')}", 'id': r['id'], 'title': r.get('title') or '', 'artist': r.get('creator') or '',
                    'duration': (r.get('duration') or 0) / 1000, 'tags': [t.get('name', '') for t in (r.get('tags') or [])] + (r.get('genres') or []),
                    'download_url': r.get('url'), 'landing_url': r.get('foreign_landing_url', ''), 'license': lic,
                    'license_url': r.get('license_url', ''), 'attribution_text': r.get('attribution', ''), 'origin': 'remote'})
    return out


def src_freesound(cfg, req, limit=20, commercial=True):
    """Freesound API v2 (needs a free API key: FREESOUND_API_KEY, or a proxy-injected 'Authorization: Token ...' header)."""
    key = os.environ.get('FREESOUND_API_KEY', ''); hdr = {'Authorization': f'Token {key}'} if key else {}
    if not key and not cfg.get('freesound_proxy_auth'):
        return []
    flt = 'license:("Creative Commons 0" OR "Attribution")' if commercial else ''
    params = {'query': req['query'] or 'music', 'fields': 'id,name,username,license,previews,duration,tags,url', 'page_size': limit, 'filter': flt}
    j = http_json('https://freesound.org/apiv2/search/text/?' + urllib.parse.urlencode(params), headers=hdr)
    out = []
    for r in j.get('results', []):
        lic = classify_license('', '', r.get('license', ''))
        out.append({'source': 'freesound', 'id': r['id'], 'title': r.get('name', ''), 'artist': r.get('username', ''), 'duration': r.get('duration') or 0,
                    'tags': r.get('tags') or [], 'download_url': (r.get('previews') or {}).get('preview-hq-mp3'), 'landing_url': r.get('url', ''),
                    'license': lic, 'license_url': r.get('license', ''), 'origin': 'remote'})
    return out


def src_jamendo(cfg, req, limit=20, commercial=True):
    """Jamendo API v3 (needs JAMENDO_CLIENT_ID). Only tracks whose CC licence allows commercial use and modification pass."""
    cid = os.environ.get('JAMENDO_CLIENT_ID', '')
    if not cid:
        return []
    params = {'client_id': cid, 'format': 'json', 'limit': limit, 'search': req['query'] or '', 'include': 'licenses musicinfo', 'audiodlformat': 'mp32'}
    if req.get('title'): params = dict(params, namesearch=req['title']); params.pop('search')
    j = http_json('https://api.jamendo.com/v3.0/tracks/?' + urllib.parse.urlencode(params))
    out = []
    for r in j.get('results', []):
        lic = classify_license('', '', r.get('license_ccurl', ''))
        if commercial and not cleared_for_video(lic):
            continue
        tags = ((r.get('musicinfo') or {}).get('tags') or {})
        out.append({'source': 'jamendo', 'id': r['id'], 'title': r.get('name', ''), 'artist': r.get('artist_name', ''), 'duration': r.get('duration') or 0,
                    'tags': (tags.get('genres') or []) + (tags.get('vartags') or []), 'download_url': r.get('audiodownload') or r.get('audio'),
                    'landing_url': r.get('shareurl', ''), 'license': lic, 'license_url': r.get('license_ccurl', ''), 'origin': 'remote'})
    return out


SOURCES = {'openverse': src_openverse, 'freesound': src_freesound, 'jamendo': src_jamendo}


# ---------------------------------------------------------------------------------------------- ducking calibration
def duck_level_sc(dialogue, sr, duck_db):
    """Sidechain gain (ffmpeg sidechaincompress level_sc) that pulls music down ~duck_db while someone speaks.
    Calibrated 2026-12-12 with threshold=0.012, ratio=20, knee=2: duck ~= 5.8*log2(level_sc) - 3.9 dB for speech at -41 dBFS RMS;
    the measured speech level (loudest 40% of 50 ms frames) rescales it, so quiet and loud voices duck the same."""
    import numpy as np
    if duck_db <= 0 or len(dialogue) == 0:
        return 0.0, None
    w = max(1, int(sr * 0.05)); n = len(dialogue) // w
    fr = dialogue[:n * w].reshape(n, w); db = 10 * np.log10((fr ** 2).mean(1) + 1e-12)
    act = db[db > max(db.max() - 30, -75)]
    speech = float(np.mean(np.sort(act)[-max(1, int(len(act) * 0.4)):])) if len(act) else -41.0
    base = 2 ** ((duck_db + 4.5 + 3.9) / 5.8)  # +4.5 dB: measured shortfall inside the full mix chain (2026-12-12)
    return float(np.clip(base * 10 ** ((-41.0 - speech) / 20), 0.05, 64)), speech


# ---------------------------------------------------------------------------------------------- ledger
def ledger_add(cfg, entry):
    entry = dict(entry, logged_at=time.strftime('%Y-%m-%d %H:%M:%S'))
    with open(cfg['data_dir'] / 'ledger.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False, default=str) + '\n')
