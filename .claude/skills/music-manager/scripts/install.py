#!/usr/bin/env python3
"""Install / update the Music Manager skill on Mac, Windows or Linux.

  python3 install.py            (Windows: py -3 install.py)
Copies the skill to ~/.claude/skills/music-manager, the slash commands to ~/.claude/commands, and merges a UserPromptSubmit hook
into ~/.claude/settings.json (existing settings are kept; a backup is written first). Then checks dependencies and offers the pip install.
"""
import json, platform, shutil, subprocess, sys, time
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent            # .../music-manager
HOME = Path.home() / '.claude'
DEST = HOME / 'skills' / 'music-manager'
CMDS = ['music-search.md', 'music-download.md', 'music-sync.md', 'music-mix.md']


def main():
    if SRC.resolve() != DEST.resolve():
        if DEST.exists():
            shutil.rmtree(DEST)
        shutil.copytree(SRC, DEST, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        print('skill    ->', DEST)
    cdir = HOME / 'commands'; cdir.mkdir(parents=True, exist_ok=True)
    for c in CMDS:
        src = SRC / 'commands' / c
        if src.exists():
            shutil.copy2(src, cdir / c); print('command  ->', cdir / c)
    # hook: remind Claude to use the skill whenever a prompt mentions music
    py = 'py -3' if platform.system() == 'Windows' else 'python3'
    hook_cmd = f'{py} "{DEST / "scripts" / "hook_music_trigger.py"}"'
    sp = HOME / 'settings.json'
    settings = json.loads(sp.read_text()) if sp.exists() else {}
    if sp.exists():
        shutil.copy2(sp, sp.with_suffix(f'.json.bak-{time.strftime("%Y%m%d%H%M%S")}'))
    ups = settings.setdefault('hooks', {}).setdefault('UserPromptSubmit', [])
    if not any('hook_music_trigger.py' in h.get('command', '') for grp in ups for h in grp.get('hooks', [])):
        ups.append({'hooks': [{'type': 'command', 'command': hook_cmd}]})
        sp.write_text(json.dumps(settings, indent=2)); print('hook     ->', sp)
    else:
        print('hook      already present')
    # dependencies
    missing = [m for m in ('numpy', 'librosa', 'soundfile') if subprocess.run([sys.executable, '-c', f'import {m}'], capture_output=True).returncode]
    if missing:
        ans = input(f'Install missing Python packages {missing} with pip? [y/N] ').strip().lower() if sys.stdin.isatty() else 'n'
        if ans == 'y':
            subprocess.run([sys.executable, '-m', 'pip', 'install', *missing], check=False)
        else:
            print('skipped; install later with:', sys.executable, '-m pip install', ' '.join(missing))
    if not shutil.which('ffmpeg'):
        print('ffmpeg missing:', {'Darwin': 'brew install ffmpeg', 'Windows': 'winget install Gyan.FFmpeg'}.get(platform.system(), 'sudo apt-get install -y ffmpeg'))
    subprocess.run([sys.executable, str(DEST / 'scripts' / 'mm.py'), 'doctor'])


if __name__ == '__main__':
    main()
