#!/usr/bin/env python3
"""Make the website's photos: WebP files 400, 800 and 1200 px wide, plus 2000 px for landscapes.

Usage:  python3 images.py ["/path/to/Snaphunters - HTML"]

Each couple's photos come from photos/<page name>/ when that folder exists (in file-name
order), otherwise from galleries.json, cut out of their old album page where needed.

Every file is named after its photo and a fingerprint of its content, for example
img/Wedding-Arshdeep-Tania/34.6e5bb9b4-800.webp. Each photo also gets a tiny blurred copy
(...-bg1.webp, about 1 KB) for the soft colour wash behind it in the slideshow. A changed photo always gets a new name,
so browsers can keep photos for a year. Only new or changed photos are resized (a rebuild
with nothing new takes seconds), and files no longer used are removed. Camera data such as
GPS location is never copied.
"""
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'site' / 'img'
MANIFEST = ROOT / 'manifest.json'
PHOTO_TYPES = {'.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff'}
QUALITY = 78
FORMAT = 'webp-q{}-m4'.format(QUALITY)   # part of every fingerprint: change a setting, every file is made again
BG = 'bg1'   # the blurred background copy; change the name if its look changes, so browsers fetch the new one


def old_site():
    """The old site folder: given on the command line, beside this folder, or around it."""
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    for folder in (ROOT.parent / 'Snaphunters - HTML', ROOT.parent):
        if (folder / 'web site work - Low Images').is_dir():
            return folder
    return ROOT.parent / 'Snaphunters - HTML'


def file_name(text):
    return re.sub(r'[^A-Za-z0-9]+', '-', str(text)).strip('-').lower()


def photo_list():
    """(folder, name, source file, box or None) for every photo, in page order."""
    old = old_site()
    galleries = json.loads((ROOT / 'galleries.json').read_text(encoding='utf-8'))
    content = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
    out, missing = [], []
    for story in content['stories']:
        slug = story['slug']
        folder = ROOT / 'photos' / slug
        if folder.is_dir():
            files = sorted((p for p in folder.iterdir() if p.suffix.lower() in PHOTO_TYPES), key=lambda p: p.name.lower())
            out += [(slug, file_name(p.stem), p, None) for p in files]
        elif slug in galleries:
            g = galleries[slug]
            seen = []
            for chapter in g['chapters']:
                for block in chapter['blocks']:
                    for p in block['photos']:
                        if p['id'] not in seen:
                            seen.append(p['id'])
            for pid in seen:
                entry = g['photos'][pid]
                out.append((slug, file_name(pid), old / entry['src'], entry.get('box')))
        else:
            missing.append(slug)
    if missing:
        sys.exit('No photos for: {} (add them to galleries.json, or put them in photos/<page name>/)'.format(', '.join(missing)))
    out += [('ebook', str(k), ROOT / 'src' / 'ebook' / '{}.jpg'.format(k), None) for k in range(1, 5)]
    for _, _, src, _ in out:
        if not src.exists():
            sys.exit('Photo not found: {}'.format(src))
    return out


def fingerprint(src, box):
    h = hashlib.sha1()
    with open(src, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    h.update(repr(box).encode())
    h.update(FORMAT.encode())
    return h.hexdigest()[:8]


def make(job):
    folder, name, src, box, v = job
    im = Image.open(src)
    W, H = im.size
    if im.getexif().get(0x0112, 1) in (5, 6, 7, 8):
        W, H = H, W                        # stored on its side; the box is measured upright
    icc = im.info.get('icc_profile')
    im.draft('RGB', (2000, 2000))          # faster decoding of very large files
    im = ImageOps.exif_transpose(im).convert('RGB')
    if box:
        s = im.width / W                   # the decoder may have scaled the photo down
        im = im.crop(tuple(round(c * s) for c in box))
    w, h = im.size
    land = w > h * 1.05
    sizes = []
    for target in ([400, 800, 1200, 2000] if land else [400, 800, 1200]):
        tw = min(target, w)
        if sizes and tw <= min(sizes[-1], w):
            continue
        out = im.resize((tw, round(h * tw / w)), Image.LANCZOS) if tw < w else im
        out.save(OUT / folder / '{}.{}-{}.webp'.format(name, v, target), 'WEBP', quality=QUALITY, method=4, icc_profile=icc or b'')
        sizes.append(target)
    return 'img/{}/{}'.format(folder, name), {'w': w, 'h': h, 'land': land, 'sizes': sizes, 'v': v}


def background(path):
    """A tiny, soft, slightly richer copy of a photo, made from its smallest size. Browsers stretch it
    to fill the screen behind the photo, which costs almost nothing to draw."""
    out = path.with_name(path.name.replace('-400.webp', '-{}.webp'.format(BG)))
    if not out.exists():
        im = Image.open(path).convert('RGB')
        im = im.resize((64, max(1, round(64 * im.height / im.width))), Image.LANCZOS)
        im = ImageEnhance.Color(im.filter(ImageFilter.GaussianBlur(2.2))).enhance(1.25)
        im.save(out, 'WEBP', quality=60, method=6)
    return out.name


def save(manifest, order):
    """Write the list of photos in page order (an automatic gallery layout follows it)."""
    done = {k: manifest[k] for k in order if k in manifest}
    tmp = MANIFEST.with_suffix('.tmp')
    tmp.write_text(json.dumps(done, indent=0), encoding='utf-8')
    tmp.replace(MANIFEST)


def main():
    old = json.loads(MANIFEST.read_text(encoding='utf-8')) if MANIFEST.exists() else {}
    photos = photo_list()
    order, todo, manifest = [], [], {}
    for folder, name, src, box in photos:
        (OUT / folder).mkdir(parents=True, exist_ok=True)
        key = 'img/{}/{}'.format(folder, name)
        v = fingerprint(src, box)
        prev = old.get(key)
        if prev and prev.get('v') == v and all((OUT / folder / '{}.{}-{}.webp'.format(name, v, t)).exists() for t in prev['sizes']):
            manifest[key] = prev               # unchanged: keep the files already made
        else:
            todo.append((folder, name, src, box, v))
        order.append(key)
    # Progress is saved as it goes, so a run that is stopped part way carries on where it left off.
    with ProcessPoolExecutor() as pool:
        for i, (key, entry) in enumerate(pool.map(make, todo, chunksize=2), 1):
            manifest[key] = entry
            if i % 25 == 0:
                save({**old, **manifest}, order)
    save(manifest, order)
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    keep = {'{}.{}-{}.webp'.format(k.rsplit('/', 1)[1], m['v'], t) for k, m in manifest.items() for t in m['sizes']}
    for k, m in manifest.items():
        keep.add(background(OUT / '{}.{}-400.webp'.format(k[len('img/'):], m['v'])))
    removed = 0
    for f in OUT.glob('*/*.webp'):
        if f.name not in keep and f.parent.name != 'share':
            try:
                f.unlink()
                removed += 1
            except OSError:
                pass
    print('{} photos: {} resized, {} unchanged, {} old files removed.'.format(len(manifest), len(todo), len(manifest) - len(todo), removed))


if __name__ == '__main__':
    main()
