"""Build the ready-to-upload Claude skill ZIPs in dist/.

    python tools/build_skills.py          # rebuild dist/*.zip
    python tools/build_skills.py --check  # exit 1 if dist/ is out of date (used by CI)

Each ZIP holds one top-level folder named like the skill (Claude looks for <skill-name>/SKILL.md).
The video skill ships the engine, fonts and examples inside it, so it works in Claude chat
without cloning the repo.
"""
import io, os, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')

SKILLS = {
    'claude-short-video-generator': {
        'SKILL.md': 'SKILL.md',
        'requirements.txt': 'requirements.txt',
        'brand.example.json': 'brand.example.json',
        'LICENSE': 'LICENSE',
        'docs/API.md': 'docs/API.md',
        'shortgen': 'shortgen',
        'examples': 'examples',
        'assets/fonts': 'assets/fonts',
    },
    'daily-short-autopost': {
        'SKILL.md': 'skills/daily-short-autopost/SKILL.md',
    },
}
SKIP = ('__pycache__', '.pyc', '.DS_Store')
FIXED_TIME = (2026, 1, 1, 0, 0, 0)   # stable timestamps -> identical ZIP bytes for identical files


def files_for(spec):
    out = []
    for dst, src in spec.items():
        p = os.path.join(ROOT, src)
        if os.path.isdir(p):
            for base, dirs, fs in os.walk(p):
                dirs[:] = sorted(d for d in dirs if not d.startswith(('.', '__')))
                for f in sorted(fs):
                    if f.endswith(SKIP) or any(s in base for s in SKIP): continue
                    full = os.path.join(base, f)
                    out.append((dst + '/' + os.path.relpath(full, p).replace(os.sep, '/'), full))
        else:
            out.append((dst, p))
    return sorted(out)


def build(name, spec):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc, full in files_for(spec):
            info = zipfile.ZipInfo(f'{name}/{arc}', FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, open(full, 'rb').read())
    return buf.getvalue()


def contents(data):
    """{name: bytes} of a ZIP, so the check ignores compression differences between machines."""
    if data is None: return None
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {n: z.read(n) for n in z.namelist()}


def main():
    check = '--check' in sys.argv
    os.makedirs(DIST, exist_ok=True); stale = []
    for name, spec in SKILLS.items():
        data = build(name, spec); path = os.path.join(DIST, f'{name}.zip')
        old = open(path, 'rb').read() if os.path.exists(path) else None
        if check:
            if contents(old) != contents(data): stale.append(path)
        elif contents(old) != contents(data):
            open(path, 'wb').write(data); print('built', os.path.relpath(path, ROOT), f'{len(data) // 1024} KB')
        else:
            print('up to date', os.path.relpath(path, ROOT))
    if stale:
        sys.exit('Out of date: ' + ', '.join(stale) + '\nRun: python tools/build_skills.py')


if __name__ == '__main__':
    main()
