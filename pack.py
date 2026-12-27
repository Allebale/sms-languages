"""Zips each translation folder for the launcher: dist/sms-language-build-<code>-<version>.zip, the folder
<code>/ inside, its files in path order, stored (not compressed) with a fixed date, so the same folder makes
the same zip byte for byte on any machine. Writes catalog.json: each pack's file and MD5, as the launcher's
language-packs.json lists them (a pack whose folder didn't change keeps its MD5, so installed ones stay), and
the builder's (builder/: build.py and the translation kit, dist/sms-language-builder-<version>.zip), which the
launcher downloads to build them.
python3 pack.py            make dist/ and catalog.json
python3 pack.py --check    make dist/ and fail if catalog.json differs (the release workflow)"""
import hashlib, json, os, sys, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SKIP = {'tools', 'builder', 'dist', '.git', '.github'}


def packs():
    return sorted(d for d in os.listdir(ROOT)
                  if os.path.isdir(os.path.join(ROOT, d)) and d not in SKIP and not d.startswith('.'))


def files(code):
    out = []
    for base, dirs, names in os.walk(os.path.join(ROOT, code)):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        out += [os.path.relpath(os.path.join(base, n), ROOT).replace(os.sep, '/') for n in names]
    return sorted(out)


def zip_pack(code, dest):
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_STORED) as z:
        for rel in files(code):
            info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.create_system = 3
            with open(os.path.join(ROOT, rel), 'rb') as f:
                z.writestr(info, f.read())
    with open(dest, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def main():
    version = open(os.path.join(ROOT, 'VERSION')).read().strip()
    os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
    catalog = {}
    for code in packs():
        name = 'sms-language-build-%s-%s.zip' % (code, version)
        catalog[code] = {'file': name, 'md5': zip_pack(code, os.path.join(ROOT, 'dist', name))}
    name = 'sms-language-builder-%s.zip' % version
    builder = {'file': name, 'md5': zip_pack('builder', os.path.join(ROOT, 'dist', name))}
    text = json.dumps({'version': version, 'builder': builder, 'packs': catalog}, indent=2) + '\n'
    path = os.path.join(ROOT, 'catalog.json')
    if '--check' in sys.argv:
        old = open(path).read() if os.path.exists(path) else ''
        if old != text:
            sys.exit('catalog.json is not the zips these folders make: run python3 pack.py and commit it')
        print('catalog.json matches %d packs' % len(catalog))
        return
    open(path, 'w').write(text)
    for code, p in [('builder', builder)] + list(catalog.items()):
        print(p['md5'], p['file'])


if __name__ == '__main__':
    main()
