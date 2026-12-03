#!/usr/bin/env python3
"""Build the Snap Hunters website into ./site.

Reads content.json (words), galleries.json (how each story is laid out), manifest.json
(the resized photos, written by images.py) and src/ (stylesheet, fonts, icons).
Writes plain HTML pages. No page runs any JavaScript: the only <script> tags hold data,
JSON-LD for search engines and AI search, and speculation rules that let Chrome open
the next page instantly. All motion is done in the stylesheet, and each page carries
only the styles it uses.

Every story can be seen two ways: as a timeline (its own page) and as a slideshow.
"""
import datetime
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'
data = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
man = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
GAL = json.loads((ROOT / 'galleries.json').read_text(encoding='utf-8'))


def E(s):
    return html.escape(str(s), quote=True)


# ---- Settings ----------------------------------------------------------------
# The site's public address with no slash at the end. It switches on canonical links, the
# sitemap, link previews and language links. Visitors who type www.snaphunters.in are sent here
# by a redirect set up in Cloudflare (README: PUBLISHING ON CLOUDFLARE PAGES). Leave it empty
# ('') for a copy of the site that is not on this address.
SITE_URL = 'https://snaphunters.in'

# A couple's city, year and few sentences (content.json) and quotes from couples are optional:
# whatever is filled in shows, and whatever is empty is simply left out. Set this to True to see
# yellow reminders wherever something is still empty.
SHOW_REMINDERS = False

# True sets the studio's name in type at the top of every page.
# False shows the logo picture instead (src/icons/logo.svg).
WORDMARK = True

BRAND = 'Snap Hunters'
ALSO_KNOWN_AS = 'Snaphunters'   # the old spelling, so searches for it still find the studio
FOUNDER = 'Gaurav Gopal'
REGION = 'Punjab'   # where the studio is, as the site says it: titles, descriptions, footer
PHONE = '+91 98887 77552'   # non-breaking spaces: the number never wraps
PHONE_INTL = '+91-98887-77552'
TEL = 'tel:+919888777552'
WHATSAPP = 'https://wa.me/919888777552'
EMAIL = 'snaphunters2018@gmail.com'
CALL = 'https://calendly.com/snaphunters2018/30min'
# "Check availability" opens WhatsApp with this message already written, so a couple only has to
# fill in their date and city and press send.
AVAILABILITY = WHATSAPP + '?text=' + quote("Hi Snap Hunters, I'd like to check your availability.\nDate: \nCity: \nEvents: ")
# On phones and tablets a small "Check availability" button stays in the corner once the first
# screen has scrolled away (computers have it at the top of every page instead).
FLOATING_BUTTON = True
# The e-book for photographers: an English and a Hindi page, each with its Razorpay payment link.
# False takes it off the site: no e-book pages, no footer link, nothing in the sitemap, and its
# old addresses send visitors to the homepage. Its words and payment links stay in content.json,
# so True brings it all back.
SHOW_EBOOK = False
INSTAGRAM = 'https://www.instagram.com/snaphunters.in/'
YOUTUBE = 'https://www.youtube.com/@snaphunters5485'
FACEBOOK = 'https://www.facebook.com/snaphunters2018/'
YEAR = 2026

# Photos used outside the stories: (page name, photo id in galleries.json, what the photo shows).
HERO = ('Wedding-Arshdeep-Tania', '34',
        'A bride twirls in a red lehenga under a white floral arch as the groom looks on')
# Where the camera's focus point locks in the homepage opening, as a share of the photo's
# width and height (0 to 1): here the bride's face. Update it whenever HERO changes.
HERO_FOCUS = (0.60, 0.50)
FILMS_BAND = ('Wedding-Jatin-Shailja', '7',
              'The groom rides in on a motorbike through sparklers, the bride behind him')
STUDIO_PHOTO = ('Pre-Wedding-Vishakha-Jagdeep', '17',
                'A couple leaning on a white picket fence, in black and white')
ENQUIRY_BAND = ('Wedding-Navjot-Karamjeet', '43',
                'A groom in a red turban stands alone in an open field under a pale sky')
CONTACT_PHOTO = ('Ring-Ceremony-Seerat-Manik', '41',
                 'A bride in an ivory outfit draws back a curtain of leaves')
# The photo beside each film on the Films page. Couples not listed get their first landscape photo.
FILM_PHOTOS = {'Wedding-Arshdeep-Tania': '31', 'Pre-Wedding-Harman-Jagwinder': '4', 'Wedding-Jatin-Shailja': '8',
               'Ring-Ceremony-Seerat-Manik': '26', 'Pre-Wedding-Maninder-Gurinder': '20', 'Wedding-Sid-Jassu': '14',
               'Pre-Wedding-Harman-Minakshi': '4', 'Wedding-Kanav-Shruti': '55', 'Pre-Wedding-Vishakha-Jagdeep': '24',
               'Wedding-Vishakha-Mandeep': '14', 'Wedding-Neelanja-Ankit': '5.2', 'Wedding-Garima-Vicky': '9.1'}

SECTIONS = [('Wedding', 'Weddings', 'weddings'),
            ('Pre-wedding', 'Pre-weddings', 'pre-weddings'),
            ('Ring ceremony', 'Ring ceremonies', 'ring-ceremonies')]

# Image "sizes" hints: how wide each kind of photo is drawn on screen.
BLEED = '100vw'
FULL = '(min-width: 1200px) 1120px, (min-width: 721px) calc(100vw - 80px), calc(100vw - 48px)'
SINGLE = '(min-width: 721px) 640px, calc(100vw - 48px)'
CARD_TILE = '(min-width: 1200px) 270px, (min-width: 901px) calc(25vw - 28px), calc(50vw - 30px)'
CARD_GRID = '(min-width: 1200px) 368px, (min-width: 901px) calc(33vw - 40px), calc(50vw - 32px)'
SPLIT = '(min-width: 1200px) 560px, (min-width: 901px) calc(50vw - 80px), calc(100vw - 48px)'
# The About photo: a landscape picture cropped to a 4:5 frame on wider screens is drawn
# 1.875 times as wide as its frame (1.25 tall x 1.5 wide), so it asks for a larger file there.
SPLIT_TALL = '(min-width: 1200px) 1050px, (min-width: 901px) calc(93.75vw - 150px), calc(100vw - 48px)'
NEXT = '(min-width: 721px) 360px, 40vw'
SINGLE_L = '(min-width: 1000px) 880px, calc(100vw - 48px)'
THUMB = '(min-width: 721px) 16vw, 33vw'
EBOOK = '(min-width: 1200px) 600px, (min-width: 901px) 52vw, calc(100vw - 48px)'

stories = sorted(data['stories'], key=lambda s: s['order'])
by_section = [s for typ, _, _ in SECTIONS for s in stories if s['type'] == typ]
QUOTES = [q for q in data.get('quotes', []) if q.get('text')]


def names(s):
    return '{} & {}'.format(s['names'][0], s['names'][1])


def file_name(pid):
    """A photo's file name, the way images.py writes it: gallery photo '9.2' becomes '9-2'."""
    return re.sub(r'[^A-Za-z0-9]+', '-', str(pid)).strip('-').lower()


def key(slug, pid):
    return 'img/{}/{}'.format(slug, file_name(pid))


def photos(slug):
    """A couple's resized photos, in page order."""
    prefix = 'img/{}/'.format(slug)
    return [k for k in man if k.startswith(prefix)]


def page_url(path):
    """The public address of a page, the way Cloudflare Pages serves it (no .html)."""
    return SITE_URL + ('/' if path == 'index.html' else '/' + path[:-len('.html')])


def label_of(s):
    bits = [s['type']] + [x for x in (s['city'], s['year']) if x]
    return ' · '.join(E(b) for b in bits)


def src(k, size):
    """A photo file. Its name carries a fingerprint of the photo, so browsers can keep it for a year."""
    return '{}.{}-{}.webp'.format(k, man[k]['v'], size)


def ratio(k):
    return man[k]['w'] / man[k]['h']


def img(k, sizes, alt, eager=False, priority=False, root='', cls=''):
    m = man[k]
    srcset = ', '.join('{}{} {}w'.format(root, src(k, t), min(t, m['w'])) for t in m['sizes'])
    t_src = 1200 if 1200 in m['sizes'] else m['sizes'][-1]
    w = min(1200, m['w'])
    h = round(w * m['h'] / m['w'])
    load = ' fetchpriority="high"' if priority else '' if eager else ' loading="lazy"'
    return ('<img{} src="{}{}" srcset="{}" sizes="{}" width="{}" height="{}" alt="{}"{} decoding="async">'
            .format(' class="{}"'.format(cls) if cls else '', root, src(k, t_src), srcset, sizes, w, h, E(alt), load))


def cover(s):
    """The gallery's chosen cover, else the first upright photo (best for a 4:5 card)."""
    g = GAL.get(s['slug'], {})
    if g.get('cover') and key(s['slug'], g['cover']) in man:
        return key(s['slug'], g['cover'])
    ks = photos(s['slug'])
    return next((k for k in ks if not man[k]['land']), ks[0])


def film_photo(s):
    """A landscape photo to stand beside the film, or None when the couple has no landscape photo."""
    pid = FILM_PHOTOS.get(s['slug'])
    if pid and man.get(key(s['slug'], pid), {}).get('land'):
        return key(s['slug'], pid)
    return next((k for k in photos(s['slug']) if man[k]['land']), None)


def card(s, sizes, eager=False, reveal=False):
    return ('<article class="card{}"><a href="{}.html"><div class="frame">{}</div><p class="label">{}</p><h3>{}</h3></a></article>'
            .format(' reveal' if reveal else '', s['slug'], img(cover(s), sizes, names(s), eager=eager),
                    label_of(s), E(names(s))))


# ---- Sections used on several pages ------------------------------------------------
def enquiry():
    slug, pid, alt = ENQUIRY_BAND
    return '''<section class="image-band">{img}
<div class="band-text reveal">
<p class="label">Check availability</p>
<h2 class="headline">Tell us about your <em>wedding</em></h2>
<p>Send us your date, your city and the events you are planning, and we will tell you if we are free. WhatsApp is the quickest way to reach us.</p>
<p class="actions"><a class="button on-dark" href="{wa}">Check availability</a></p>
<p class="small also"><a href="{call}">Or check availability on a video call</a></p>
<p class="small contact-line"><a href="{tel}">{phone}</a> · <a href="mailto:{email}">{email}</a></p>
</div></section>'''.format(img=img(key(slug, pid), BLEED, alt), wa=E(AVAILABILITY), call=CALL, tel=TEL, phone=PHONE, email=EMAIL)


def films_band():
    slug, pid, alt = FILMS_BAND
    return '''<section class="image-band">{img}
<div class="band-text reveal">
<p class="label">Wedding films</p>
<h2 class="headline">The day, <em>in motion</em></h2>
<p>Every film is a time capsule: the laughter, the tears of joy and the small moments in between.</p>
<p class="actions">{watch}</p>
</div></section>'''.format(img=img(key(slug, pid), BLEED, alt),
                           watch=watch('films.html', 'Watch the films', '{} films'.format(sum(1 for s in stories if s['film'])),
                                       dark=True))


def studio_split():
    slug, pid, alt = STUDIO_PHOTO
    return '''<section class="section band"><div class="wrap split-grid">
<figure class="split-photo reveal">{img}</figure>
<div class="split-text reveal">
<p class="label">The studio</p>
<h2 class="headline">A Punjab studio, founded by <em>Gaurav Gopal</em></h2>
<p>More than 180 couples across India, photographed and filmed with a mix of candid moments and gentle direction.</p>
<p>Gaurav started out as a freelance photographer in Punjab. His way of working still shapes ours: couples who feel free to be themselves in front of the camera.</p>
<p class="actions left"><a class="button" href="about.html">About us</a></p>
</div></div></section>'''.format(img=img(key(slug, pid), SPLIT, alt))


def quote_figure(q, extra=''):
    return ('<figure class="quote{}"><blockquote><p>{}</p></blockquote><figcaption class="label">{}</figcaption></figure>'
            .format(extra, E(q['text']), E(q.get('names', ''))))


def quotes_block():
    if QUOTES:
        items = ''.join(quote_figure(q, ' reveal') for q in QUOTES[:3])
    elif SHOW_REMINDERS:
        items = ('<p class="todo-block">Add two or three short quotes from couples to content.json under "quotes" '
                 '(see README.txt). They show here and on each couple\'s own page.</p>')
    else:
        return ''
    return '''<section class="section center"><div class="wrap">
<p class="label">Kind words</p>
<div class="quotes">{}</div>
</div></section>'''.format(items)


# ---- Search engine helpers -------------------------------------------------------
def share_image(k, name):
    """A 1200 x 630 JPEG for link previews on WhatsApp, Instagram, Facebook and iMessage."""
    if not SITE_URL:
        return None
    try:
        from PIL import Image
    except ImportError:
        return None
    m = man[k]
    photo = SITE / src(k, 1200 if 1200 in m['sizes'] else m['sizes'][-1])
    out = SITE / 'share' / '{}.jpg'.format(name)
    if not out.exists() or out.stat().st_mtime < photo.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(photo).convert('RGB')
        w, h = im.size
        if w / h > 1200 / 630:
            nw = round(h * 1200 / 630)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = round(w * 630 / 1200)
            top = max(0, round((h - nh) * 0.3))   # keep faces, which sit high in most portraits
            im = im.crop((0, top, w, top + nh))
        im.resize((1200, 630), Image.LANCZOS).save(out, 'JPEG', quality=82, optimize=True, progressive=True)
    return '{}/share/{}.jpg'.format(SITE_URL, name)


def soft_copy(k):
    """The out-of-focus copy of a photo for the homepage opening: 160 px wide, softened and a little
    richer, written straight into the page so it is on screen in the very first frame with nothing to
    fetch. It shows behind the photo until the photo arrives (on a slow phone connection the opening
    is never empty) and, with motion on, over it for the focus pull. Drawing a small, already-soft
    picture costs a phone almost nothing, where blurring the full photo as it opened was the slowest
    moment of the homepage. Without Pillow (only needed here and for link previews) the 64 px
    colour wash images.py makes for the slideshow stands in."""
    m = man[k]
    try:
        import base64
        import io
        from PIL import Image, ImageEnhance, ImageFilter
    except ImportError:
        return '{}.{}-bg1.webp'.format(k, m['v'])
    im = Image.open(SITE / src(k, 400)).convert('RGB')
    im = im.resize((160, max(1, round(160 * im.height / im.width))), Image.LANCZOS)
    im = ImageEnhance.Color(im.filter(ImageFilter.GaussianBlur(1.6))).enhance(1.15)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=60, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')


def clip(text, n):
    """Shorten a mood line to at most n characters at a natural break (a comma, colon or "and"),
    so a description never ends mid-word in search results."""
    if len(text) <= n:
        return text
    cut = max(text.rfind(sep, 0, n) for sep in (', ', ': ', ' and '))
    return text[:cut].rstrip(' ,:') + '.' if cut > 20 else ''


def fit(facts, mood, limit=160):
    """A page description for search results, which show about 160 characters: the mood line first
    when everything fits, otherwise the facts first and as much of the mood as fits."""
    if len(mood) + 1 + len(facts) <= limit:
        return (mood + ' ' + facts).strip()
    rest = clip(mood, limit - len(facts) - 1)
    return (facts + ' ' + rest).strip()


def business():
    d = {'@context': 'https://schema.org', '@type': 'ProfessionalService',
         'name': BRAND, 'alternateName': ALSO_KNOWN_AS,
         'description': 'Wedding, pre-wedding and ring ceremony photography and wedding films, based in Punjab.',
         'founder': {'@type': 'Person', 'name': FOUNDER},
         'telephone': PHONE_INTL, 'email': EMAIL,
         'address': {'@type': 'PostalAddress', 'addressRegion': REGION, 'addressCountry': 'IN'},
         'areaServed': {'@type': 'Country', 'name': 'India'},
         'knowsAbout': ['Wedding photography', 'Pre-wedding photography', 'Ring ceremony photography', 'Wedding films'],
         'sameAs': [INSTAGRAM, YOUTUBE, FACEBOOK]}
    if SITE_URL:
        d['@id'] = SITE_URL + '/#business'
        d['url'] = SITE_URL + '/'
        d['logo'] = SITE_URL + '/logo.svg'
        hero = share_image(key(*HERO[:2]), 'home')
        if hero:
            d['image'] = hero
    return d


def by_studio():
    return {'@id': SITE_URL + '/#business'} if SITE_URL else {'@type': 'ProfessionalService', 'name': BRAND}


def ld(*items):
    out = []
    for item in items:
        text = json.dumps(item, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        out.append('<script type="application/ld+json">{}</script>'.format(text))
    return '\n'.join(out)


def crumbs(*pairs):
    if not SITE_URL:
        return None
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': page_url(p)}
                                for i, (n, p) in enumerate(pairs, 1)]}


CSS_SRC = re.sub(r'\s+', ' ', re.sub(r'/\*.*?\*/', '', (ROOT / 'src' / 'site.css').read_text(encoding='utf-8'), flags=re.S)).strip()


def split_top(text, sep=','):
    """Split on `sep` outside brackets, so a selector like a:is(.x, .y) stays whole."""
    out, depth, cur = [], 0, ''
    for ch in text:
        depth += 1 if ch in '([' else -1 if ch in ')]' else 0
        if ch == sep and depth == 0:
            out.append(cur)
            cur = ''
        else:
            cur += ch
    return out + [cur]


def shake(css, classes, ids):
    """Only the rules a page can use: a selector stays when every class and id it names is on the page."""
    def wanted(sel):
        return (all(c in classes for c in re.findall(r'\.(-?[A-Za-z_][\w-]*)', sel)) and
                all(i in ids for i in re.findall(r'#(-?[A-Za-z_][\w-]*)', sel)))
    out, i = [], 0
    while True:
        j = css.find('{', i)
        if j < 0:
            return ''.join(out)
        depth, k = 1, j + 1
        while depth:
            depth += {'{': 1, '}': -1}.get(css[k], 0)
            k += 1
        head, body = css[i:j].strip(), css[j + 1:k - 1]
        if head.startswith(('@media', '@supports', '@container')):
            inner = shake(body, classes, ids)
            if inner:
                out.append('{}{{{}}}'.format(head, inner))
        elif head.startswith('@'):
            out.append('{}{{{}}}'.format(head, body))      # fonts, keyframes, view transitions
        else:
            keep = [s.strip() for s in split_top(head) if wanted(s)]
            if keep:
                out.append('{}{{{}}}'.format(','.join(keep), body.strip()))
        i = k


KEYFRAMES = re.compile(r'@keyframes ([\w-]+)\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}')


def page_css_for(doc, root, extra=''):
    """The stylesheet goes inside each page, so the first screen draws without waiting for a second
    file. Each page carries only the rules it uses, and only the animations those rules name."""
    classes = {c for m in re.findall(r'class="([^"]*)"', doc) for c in m.split()}
    ids = set(re.findall(r'id="([^"]*)"', doc))
    css = shake(CSS_SRC + extra, classes, ids)
    rest = KEYFRAMES.sub('', css)
    css = KEYFRAMES.sub(lambda m: m.group(0) if re.search(
        r'animation(?:-name)?:[^;}]*\b' + re.escape(m.group(1)) + r'\b', rest) else '', css)
    return css.replace('url(../fonts/', 'url({}fonts/'.format(root))


# Lets Chrome and Edge start loading the page a visitor is about to open, so it appears at once.
# It is plain data, like the JSON-LD; other browsers ignore it.
SPECULATION = ('<script type="speculationrules">'
               '{"prerender":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}</script>')


def served(doc):
    """Each page the way Cloudflare Pages serves it. Links point to /about rather than about.html:
    Cloudflare sends every .html address on to its short form, which would cost a wasted round trip
    on each click. The homepage is ./ (or / on the page-not-found page, which can appear at any
    address). And email addresses are marked so that Cloudflare's Email Address Obfuscation, which
    is on by default, leaves them as they are instead of adding a script to decode them."""
    doc = re.sub(r'href="(/?)index\.html(#[^"]*)?"', lambda m: 'href="{}{}"'.format(m.group(1) or './', m.group(2) or ''), doc)
    doc = re.sub(r'href="(/?[A-Za-z0-9_-]+)\.html(#[^"]*)?"', r'href="\1\2"', doc)
    return re.sub(r'(<a [^>]*href="mailto:[^"]*"[^>]*>.*?</a>)', r'<!--email_off-->\1<!--/email_off-->', doc)


WRITTEN = set()   # every page this build writes


def page(path, title, desc, body, current=None, lang='en', root='', share=None, data_ld=(), alternates=(),
         page_css='', canonical=None, chrome=True, theme='#ffffff', body_class='', italic=False):
    """Write one page. canonical: the page search engines should show instead (the slideshow
    points to the story's own page). chrome=False leaves out the header and the footer."""
    def links(items):
        return ''.join('<a href="{}{}"{}>{}</a>'.format(root, h, ' aria-current="page"' if h == current else '', t)
                       for h, t in items)
    if WORDMARK:
        logo = '<a class="wordmark" href="{}index.html">{}</a>'.format(root, BRAND)
    else:
        logo = '<a class="logo" href="{0}index.html"><img src="{0}logo.svg" alt="{1}" width="90" height="48"></a>'.format(root, BRAND)
    head = ['<link rel="preload" href="{}fonts/{}.woff2" as="font" type="font/woff2" crossorigin>'.format(root, f)
            for f in ('cormorant-garamond-300', 'jost-500', 'jost-400') + (('cormorant-garamond-300-italic',) if italic else ())]
    if SITE_URL and path != '404.html':
        head.append('<link rel="canonical" href="{}">'.format(page_url(canonical or path)))
        head.append('<meta property="og:url" content="{}">'.format(page_url(canonical or path)))
        for hreflang, other in alternates:
            head.append('<link rel="alternate" hreflang="{}" href="{}">'.format(hreflang, page_url(other)))
        if share:
            head.append('<meta property="og:image" content="{}">'.format(share))
            head.append('<meta property="og:image:width" content="1200">')
            head.append('<meta property="og:image:height" content="630">')
            head.append('<meta name="twitter:card" content="summary_large_image">')
    items = [x for x in data_ld if x]
    if items:
        head.append(ld(*items))
    if path == '404.html':
        head.append('<meta name="robots" content="noindex">')
    head.append(SPECULATION)
    top = bottom = ''
    if chrome:
        top = '''<header class="site-header"><div class="masthead">
<nav class="nav nav-left" aria-label="Work">{left}</nav>
{logo}
<nav class="nav nav-right" aria-label="Studio">{right}</nav>
</div></header>
'''.format(logo=logo, left=links([('stories.html', 'Portfolio'), ('films.html', 'Films')]),
           right=links([('about.html', 'About'), ('contact.html', 'Contact')]) +
           '<a class="nav-cta" href="{}">Check availability</a>'.format(E(AVAILABILITY)))
        bottom = '''<footer class="site-footer">
<section class="follow">
<p class="label">Follow along</p>
<p class="follow-name"><a href="{ig}">@snaphunters.in</a></p>
<a class="follow-grid" href="{ig}" aria-label="Snap Hunters on Instagram">{follow}</a>
</section>
<div class="wrap footer-grid">
<div><p class="footer-name">{brand}</p><p>Wedding photographs and films,<br>{region}, India</p></div>
<div><p class="label">Contact</p><p><a href="{wa}">Check availability on WhatsApp</a><br><a href="{tel}">{phone}</a><br><a href="mailto:{email}">{email}</a><br><a href="{call}">Check availability on a video call</a></p></div>
<div><p class="label">Pages</p><p><a href="{root}stories.html">Portfolio</a><br><a href="{root}films.html">Films</a><br><a href="{root}about.html">About</a><br><a href="{root}contact.html">Contact</a>{ebook}</p></div>
<div><p class="label">Follow</p><p><a href="{ig}">Instagram</a><br><a href="{yt}">YouTube</a><br><a href="{fb}">Facebook</a></p></div>
</div>
<p class="fine wrap">© {year} {brand} · Wedding photography and films, {region}, India</p>
</footer>
'''.format(follow=''.join(img(cover(s), THUMB, '', root=root) for s in stories[3:9]), brand=BRAND, root=root,
           wa=E(AVAILABILITY), tel=TEL, phone=PHONE, email=EMAIL, call=CALL, ig=INSTAGRAM, yt=YOUTUBE, fb=FACEBOOK,
           year=YEAR, region=REGION,
           ebook='<br><a href="{}e-book-english.html">E-book for photographers</a>'.format(root) if SHOW_EBOOK else '')
    if chrome and FLOATING_BUTTON and path not in ('contact.html', '404.html'):
        bottom += '<a class="cta-float" href="{}">Check availability</a>\n'.format(E(AVAILABILITY))
    doc = '''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{brand}">
<meta name="theme-color" content="{theme}">
<link rel="icon" href="{root}favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
{head}
<style>@@CSS@@</style>
</head>
<body{body_class}>
<a class="skip" href="#main">Skip to content</a>
{top}<main id="main">
{body}
</main>
{bottom}</body>
</html>
'''.format(lang=lang, title=E(title), desc=E(desc), brand=BRAND, root=root, head='\n'.join(head), theme=theme,
           body_class=' class="{}"'.format(body_class) if body_class else '', top=top, body=body, bottom=bottom)
    (SITE / path).write_text(served(doc.replace('@@CSS@@', page_css_for(doc, root, page_css))), encoding='utf-8')
    WRITTEN.add(path)


# ---- Pages ---------------------------------------------------------------------
def work_tiles():
    """Four plain ways into the work, for anyone who is not sure where to look."""
    used, tiles = {HERO[0]}, []
    for typ, plural, anchor in SECTIONS:
        ss = [s for s in by_section if s['type'] == typ]
        pick = next((s for s in ss if s['slug'] not in used), ss[0])
        used.add(pick['slug'])
        tiles.append((plural, 'stories.html#' + anchor, cover(pick), '{} {}'.format(len(ss), 'couples' if len(ss) > 1 else 'couple')))
    films = [s for s in stories if s['film']]
    pick = next(s for s in sorted(films, key=lambda s: s.get('film_date') or '', reverse=True) if s['slug'] not in used)
    tiles.append(('Films', 'films.html', cover(pick), '{} films'.format(len(films))))
    return ''.join('<a class="work-tile" href="{}"><span class="frame">{}</span><span class="work-name">{}</span>'
                   '<span class="label">{}</span></a>'.format(h, img(k, CARD_TILE, ''), n, c) for n, h, k, c in tiles)


def home():
    slug, pid, alt = HERO
    k = key(slug, pid)
    who = next(s for s in stories if s['slug'] == slug)
    # The opening: the photo as seen through the camera. The focus point finds the bride, the picture
    # pulls sharp, the shutter fires, and the viewfinder lifts away (all in the stylesheet, about two seconds).
    hero = '''<figure class="hero">
<div class="hero-frame">{photo}</div>
<div class="finder" aria-hidden="true"><span class="af"></span><span class="finder-read"><span class="dot"></span></span></div>
<span class="flash" aria-hidden="true"></span>
<figcaption class="hero-caption"><a href="{slug}.html">{who}<span> · see their story</span></a></figcaption>
</figure>'''.format(photo=img(k, BLEED, alt, priority=True, cls='hero-photo'), slug=slug, who=E(names(who)))
    body = '''{hero}
<section class="section intro-block center"><div class="wrap">
<p class="label reveal">Snap Hunters · Punjab</p>
<h1 class="display reveal">Wedding stories, told in <em>photographs</em> and film.</h1>
<p class="lede reveal">A wedding photography and film studio founded by Gaurav Gopal. More than 180 couples across India, photographed with candid moments and gentle direction, so you can simply be yourselves.</p>
<p class="actions reveal"><a class="button" href="stories.html">See our work</a><a class="button" href="{wa}">Check availability</a></p>
</div></section>
<section class="section flush-top"><div class="wrap">
<div class="section-head reveal"><h2 class="headline">Our <em>work</em></h2><p class="label">Choose what you would like to see</p></div>
<div class="work-tiles reveal">{tiles}</div>
</div></section>
{films}
{studio}
{quotes}
{enquiry}'''.format(hero=hero, tiles=work_tiles(), wa=E(AVAILABILITY),
                    films=films_band(), studio=studio_split(), quotes=quotes_block(), enquiry=enquiry())
    hero_css = '.hero{{--ar:{:.4f};--fx:{};--fy:{};--soft:url("{}")}}'.format(ratio(k), *HERO_FOCUS, soft_copy(k))
    site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': BRAND,
            'alternateName': ALSO_KNOWN_AS, 'url': SITE_URL + '/'} if SITE_URL else None
    page('index.html', 'Snap Hunters · Wedding photography and films in Punjab',
         'Wedding, pre-wedding and ring ceremony stories photographed and filmed by Snap Hunters, '
         'a studio in Punjab founded by Gaurav Gopal.',
         body, share=share_image(k, 'home'), data_ld=(business(), site), page_css=hero_css)


def stories_page():
    groups = []
    for gi, (typ, plural, anchor) in enumerate(SECTIONS):
        ss = [s for s in by_section if s['type'] == typ]
        first_row = gi == 0
        cards = ''.join(card(s, CARD_GRID, eager=first_row and i < 3, reveal=not (first_row and i < 3))
                        for i, s in enumerate(ss))
        groups.append('''<section class="group" id="{a}">
<div class="section-head{r}"><h2 class="headline">{p}</h2><p class="label">{n} stories</p></div>
<div class="cards">{c}</div>
</section>'''.format(a=anchor, r='' if first_row else ' reveal', p=plural, n=len(ss), c=cards))
    filters = ''.join('<a class="link" href="#{}">{}</a>'.format(a, p) for _, p, a in SECTIONS)
    body = '''<section class="page-head">
<p class="label rise">Portfolio</p>
<h1 class="display rise rise-2">Wedding <em>stories</em></h1>
<p class="intro rise rise-3">Every couple has their own page of photographs, and many have a film. Choose a couple to see their day.</p>
<nav class="filters rise rise-3" aria-label="Story types">{f}</nav>
</section>
<div class="wrap">{g}</div>
{e}'''.format(f=filters, g=''.join(groups), e=enquiry())
    page('stories.html', 'Wedding stories · Snap Hunters, Punjab',
         '{} weddings, pre-weddings and ring ceremonies photographed by Snap Hunters, a Punjab studio. '
         'Each couple has its own page of photographs.'.format(len(stories)),
         body, current='stories.html', share=share_image(cover(stories[0]), 'stories'),
         data_ld=(crumbs(('Home', 'index.html'), ('Portfolio', 'stories.html')),))


# ---- One story, two ways to see it -------------------------------------------------
# The timeline is the story's own page; the slideshow is a page beside it.
VIEWS = (('', 'Timeline'), ('-slideshow', 'Slideshow'))
ICONS = {
    'Timeline': '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3v14M9.5 5H17M9.5 10H17M9.5 15h5"/>'
                '<circle cx="5" cy="5" r="1.5"/><circle cx="5" cy="10" r="1.5"/><circle cx="5" cy="15" r="1.5"/></svg>',
    'Slideshow': '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2.5 4.5h15v11h-15z"/><path d="M8.5 7.6l3.8 2.4-3.8 2.4z"/></svg>',
}
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4.5 16.5 12 9 19.5"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="solid" d="M8 5.5v13l10.5-6.5z"/></svg>'
PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="solid" d="M7 5.5h3.4v13H7zM13.6 5.5H17v13h-3.4z"/></svg>'
STOP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="solid" d="M7 7h10v10H7z"/></svg>'
# Autoplay: each photo shows for SLIDE seconds, cross-fading over FADE seconds, and starts loading
# LEAD seconds before it appears. All of it runs in the stylesheet; the numbers are set per page below.
SLIDE, FADE, LEAD = 5.0, 1.2, 3.0


def view_file(s, suffix=''):
    return '{}{}.html'.format(s['slug'], suffix)


def switcher(s, current):
    return '<nav class="views" aria-label="See the photos as">{}</nav>'.format(''.join(
        '<a href="{}{}"{}>{}<span>{}</span></a>'.format(view_file(s, suf), '#play' if suf else '',
                                                      ' aria-current="page"' if name == current else '',
                                                      ICONS[name], name) for suf, name in VIEWS))


def plan(s):
    """The story's chapters, each (title, blocks); each block (kind, [(photo, alt text)]).

    Kinds: wide (edge to edge), full (page width), single (one photo, centred), row (two or three
    side by side). A couple with a photos/<page name>/ folder gets a layout made from it: landscape
    photos full width, upright photos in pairs. Otherwise the plan in galleries.json is used."""
    slug = s['slug']
    if not (ROOT / 'photos' / slug).is_dir():
        return [(c['title'], [(b['kind'], [(key(slug, p['id']), p['alt']) for p in b['photos']]) for b in c['blocks']])
                for c in GAL[slug]['chapters']]
    ks = photos(slug)
    where = ' in {}'.format(s['city']) if s['city'] else ''
    alts = {k: '{}, {}{}, photo {} of {}'.format(names(s), s['type'].lower(), where, n, len(ks)) for n, k in enumerate(ks, 1)}
    blocks, waiting = [], []
    for k in ks:
        if man[k]['land']:
            if waiting:
                blocks.append(('single', waiting[:]))
                waiting.clear()
            blocks.append(('full', [(k, alts[k])]))
        else:
            waiting.append((k, alts[k]))
            if len(waiting) == 2:
                blocks.append(('row', waiting[:]))
                waiting.clear()
    if waiting:
        blocks.append(('single', waiting))
    return [('', blocks)]


def sequence(chapters):
    """Every photo once, in the order the timeline shows them: (photo, alt text, chapter number, chapter title)."""
    seen, out, n = set(), [], 0
    for title, blocks in chapters:
        n += bool(title)
        for _, ps in blocks:
            for k, alt in ps:
                if k not in seen:
                    seen.add(k)
                    out.append((k, alt, n if title else 0, title))
    return out


def shapes(seq):
    """One CSS class per photo shape (--r is width over height), for the slideshow."""
    found = {}
    for k, *_ in seq:
        found.setdefault('{:.4f}'.format(ratio(k)), 'k{}'.format(len(found)))
    css = ''.join('.{}{{--r:{}}}'.format(c, r) for r, c in found.items())
    return {k: found['{:.4f}'.format(ratio(k))] for k, *_ in seq}, css


def timeline(s, chapters, seq):
    """The story's own page: chapters, and photos laid out by what they show. Each photo opens the
    slideshow at that photo. Also returns a few CSS rules for this page: each row's column widths
    follow the shapes of its photos, so every photo in a row is drawn at the same height."""
    number = {k: i for i, (k, *_) in enumerate(seq, 1)}
    show = view_file(s, '-slideshow')
    out, css = [], []
    state = {'first': True, 'rows': 0, 'chapter': 0}

    def photo(k, alt, sizes):
        first = state['first']
        state['first'] = False
        return '<a class="open" href="{}#p{}">{}</a>'.format(show, number[k], img(k, sizes, alt, eager=first, priority=first))

    for title, blocks in chapters:
        if title:
            state['chapter'] += 1
            out.append('<header class="chapter{2}" id="c{0}"><p class="label">{0:02d}</p><h2 class="headline">{1}</h2></header>'
                       .format(state['chapter'], E(title), '' if state['first'] else ' reveal'))
        for kind, ps in blocks:
            reveal = '' if state['first'] else ' reveal'
            if kind == 'row':
                state['rows'] += 1
                cls = 'r{}'.format(state['rows'])
                ratios = [ratio(k) for k, _ in ps]
                total = sum(ratios)
                css.append('.{}{{grid-template-columns:{}}}'.format(cls, ' '.join('{:.4f}fr'.format(r) for r in ratios)))
                if len(ps) == 3:
                    css.append('@media (max-width:720px){{.{0}{{grid-template-columns:{1:.4f}fr {2:.4f}fr}}'
                               '.{0}>:first-child{{grid-column:1/-1}}}}'.format(cls, ratios[1], ratios[2]))
                else:
                    css.append('@media (max-width:720px){{.{}{{grid-template-columns:1fr}}}}'.format(cls))
                figs = []
                for i, ((k, alt), r) in enumerate(zip(ps, ratios)):
                    frac = r / total
                    phone = ('100vw - 48px' if len(ps) < 3 or i == 0
                             else '{:.1f}vw - 28px'.format(100 * r / (ratios[1] + ratios[2])))
                    sizes = '(min-width: 1200px) {}px, (min-width: 721px) calc({:.1f}vw - {}px), calc({})'.format(
                        round(1120 * frac), 100 * frac, round(80 * frac), phone)
                    figs.append('<figure>{}</figure>'.format(photo(k, alt, sizes)))
                out.append('<div class="g-row {}{}">{}</div>'.format(cls, reveal, ''.join(figs)))
            else:
                k, alt = ps[0]
                if kind == 'wide':
                    out.append('<figure class="g-wide{}">{}</figure>'.format(reveal, photo(k, alt, BLEED)))
                elif kind == 'full':
                    out.append('<figure class="g-full{}">{}</figure>'.format(reveal, photo(k, alt, FULL)))
                else:
                    land = man[k]['land']
                    out.append('<figure class="g-single {}{}">{}</figure>'.format(
                        'l' if land else 'p', reveal, photo(k, alt, SINGLE_L if land else SINGLE)))
    return '<div class="gallery">\n{}\n</div>'.format('\n'.join(out)), ''.join(css)


def story_label(s):
    def part(value, reminder):
        if value:
            return E(value)
        return '<span class="todo">{}</span>'.format(reminder) if SHOW_REMINDERS else ''
    return ' · '.join(x for x in (E(s['type']), part(s['city'], 'City'), part(s['year'], 'Year')) if x)


def mood_of(s):
    return GAL.get(s['slug'], {}).get('mood', '')


def story_title(s, view=''):
    if view:   # the slideshow
        return '{} · {} · Snap Hunters'.format(names(s), view)
    title = '{} · {} photos · Snap Hunters Punjab'.format(names(s), s['type'])
    if len(title) > 62:
        title = '{} · {} photos · Snap Hunters'.format(names(s), s['type'])
    return title


def next_story(nxt, root=''):
    return ('<nav class="next-story reveal" aria-label="Next story"><a href="{}.html"><div class="frame">{}</div>'
            '<div><p class="label">Next story</p><p class="next-names">{}</p><span class="link">View the story</span></div></a></nav>'
            .format(nxt['slug'], img(cover(nxt), NEXT, ''), E(names(nxt))))


def story_page(s, nxt, chapters, seq):
    if s['story']:
        text = '<div class="story-text rise rise-3">{}</div>'.format(
            ''.join('<p>{}</p>'.format(E(p)) for p in s['story'].split('\n\n')))
    elif SHOW_REMINDERS:
        text = ('<div class="story-text rise rise-3"><p class="todo-block">Two to four sentences about {}: who they are, '
                'where it happened, one detail you remember.</p></div>'.format(E(names(s))))
    else:
        text = ''
    quote = next((q for q in QUOTES if q.get('slug') == s['slug']), None)
    gallery, page_css = timeline(s, chapters, seq)
    line = mood_of(s)
    mood = '<p class="mood rise rise-2">{}</p>\n'.format(E(line)) if line else ''
    film = ('<p class="actions rise rise-3">{}</p>'.format(watch(film_file(s), note=length_text(s)))
            if s['film'] else '')
    # After the photos, the film's preview, for anyone who scrolled through the day first.
    feature = (film_feature(s, '{} film'.format(film_kind(s)), 'Their story, <em>in motion</em>')
               if s['film'] and film_id(s) else '')
    body = '''<article>
<header class="story-head">
<p class="label rise">{label}</p>
<h1 class="display rise rise-2">{n}</h1>
{mood}{text}
{quote}
{film}
</header>
<div class="view-bar rise rise-3">{views}<p class="view-hint">Scroll down for all the photos, or <span class="hint-touch">tap</span><span class="hint-mouse">click</span> any photo to see it larger.</p></div>
{gallery}
{feature}
{nxt}
</article>
<div class="progress" aria-hidden="true"></div>
{e}'''.format(label=story_label(s), n=E(names(s)), text=text, mood=mood, film=film, feature=feature,
              quote=quote_figure(quote, ' story-quote rise rise-3') if quote else '',
              views=switcher(s, 'Timeline'), gallery=gallery, nxt=next_story(nxt), e=enquiry())
    kind = s['type'].lower()
    where = ''.join(x for x in (' in ' + s['city'] if s['city'] else '', ', ' + str(s['year']) if s['year'] else ''))
    if line:
        desc = fit('{} photographs of {}{} by Snap Hunters, Punjab.'.format(s['type'], names(s), where), line)
    else:
        desc = '{} photographs of {}{} by Snap Hunters, a wedding photography and film studio in Punjab.{}'.format(
            s['type'], names(s), where, ' Includes their film.' if s['film'] else '')
    gallery_ld = {'@context': 'https://schema.org', '@type': 'ImageGallery', 'name': '{}: {}'.format(names(s), kind),
                  'description': desc, 'creator': by_studio()}
    if s['city']:
        gallery_ld['locationCreated'] = {'@type': 'Place', 'name': s['city']}
    if s['year']:
        gallery_ld['dateCreated'] = str(s['year'])
    if SITE_URL:
        gallery_ld['url'] = page_url(view_file(s))
    page(view_file(s), story_title(s), desc, body, share=share_image(cover(s), s['slug']), page_css=page_css, italic=bool(line),
         data_ld=(gallery_ld, crumbs(('Home', 'index.html'), ('Portfolio', 'stories.html'), (names(s), view_file(s)))))


def show_sizes(k):
    """How wide a slideshow photo is drawn: the full width on an upright screen, otherwise the
    stage height times its shape, unless the screen is narrower than the photo's shape."""
    r = ratio(k)
    return '(min-aspect-ratio: {}/1000) calc((100vh - 116px) * {:.3f}), 88vw'.format(round(r * 1000), r)


def backdrop(k, first=False):
    """The tiny blurred copy of a photo (made by images.py), stretched behind it as a soft colour wash.
    The one on the opening card fills the first screen, so it loads first; the rest as they come near."""
    m = man[k]
    w, h = 64, max(1, round(64 * m['h'] / m['w']))
    return ('<img class="bg" src="{}.{}-bg1.webp" width="{}" height="{}" alt=""{} decoding="async">'
            .format(k, m['v'], w, h, ' fetchpriority="high"' if first else ' loading="lazy"'))


def player_css(total):
    """The autoplay timing for a slideshow of `total` photos: one long loop in which each photo has
    its turn. Before its turn a photo waits far off screen, so it is only loaded shortly before it shows."""
    cycle = max(total * SLIDE, LEAD + SLIDE + FADE + 1)
    pct = lambda sec: '{:.4f}%'.format(100 * sec / cycle)
    css = ['.player{{--cycle:{}s}}'.format(cycle)]
    css += ['.f{}{{--d:{:.2f}s}}'.format(i, (i - 1) * SLIDE - LEAD + 0.8) for i in range(1, total + 1)]
    css.append('@keyframes play{{0%{{opacity:0;transform:none}}{a}{{opacity:0;animation-timing-function:ease-in-out}}'
               '{b}{{opacity:1}}{c}{{opacity:1;animation-timing-function:ease-in-out}}'
               '{d}{{opacity:0;transform:none;animation-timing-function:step-end}}'
               '{e}{{transform:translateX(-50000px)}}100%{{opacity:0;transform:translateX(-50000px)}}}}'.format(
                   a=pct(LEAD), b=pct(LEAD + FADE), c=pct(LEAD + SLIDE), d=pct(LEAD + SLIDE + FADE),
                   e=pct(LEAD + SLIDE + FADE + 0.01)))
    css.append('@keyframes zoom{{0%,{a}{{transform:none}}{d},100%{{transform:scale(1.07)}}}}'.format(
        a=pct(LEAD), d=pct(LEAD + SLIDE + FADE)))
    return ''.join(css)


def slideshow_page(s, nxt, chapters, seq):
    """One photo at a time on a dark stage, each over a soft wash of its own colours.
    It can play by itself (the Slideshow switch starts it playing; pause, play and stop at the top)
    or be browsed: swipe on a phone or tablet; on a computer use the arrows, the arrow keys or a
    trackpad. Opens on a title card and ends on a card leading to the next story."""
    shape, page_css = shapes(seq)
    total = len(seq)
    slides, frames = [], []
    for i, (k, alt, cn, title) in enumerate(seq, 1):
        # the next photo starts loading while this one is on screen
        nb = [img(seq[i][0], show_sizes(seq[i][0]), '', cls='ahead')] if i < total else []
        where = '<span class="where">{:02d} · {}</span>'.format(cn, E(title)) if title else ''
        caption = '<figcaption><span class="count">{} / {}</span>{}</figcaption>'.format(i, total, where)
        slides.append('''<figure class="slide" id="p{i}">{bg}<div class="box">{img}{ahead}</div>
<a class="go prev" href="#{prev}" tabindex="-1" aria-label="Previous photo">{arrow}</a><a class="go next" href="#{next}" tabindex="-1" aria-label="Next photo">{arrow}</a>
{caption}
</figure>'''.format(i=i, bg=backdrop(k), img=img(k, show_sizes(k), alt, cls='ph ' + shape[k]), ahead=''.join(nb),
                    prev='p{}'.format(i - 1) if i > 1 else 'start', next='p{}'.format(i + 1) if i < total else 'end',
                    arrow=ARROW, caption=caption))
        frames.append('<figure class="take f{}">{}<div class="box">{}</div>{}</figure>'.format(
            i, backdrop(k), img(k, show_sizes(k), '', cls='ph ' + shape[k]), caption))
    line = mood_of(s)
    first = seq[0][0]
    body = '''<div class="show">
<span class="mark" id="stop"></span><span class="mark" id="hold"></span>
<section class="player" id="play" aria-label="Slideshow of {n}, playing">
<div class="reel" aria-hidden="true">
{frames}
</div>
<a class="tap tap-pause" href="#hold" tabindex="-1" aria-label="Pause"></a>
<p class="play-hint" aria-hidden="true"><span class="hint-touch">Tap</span><span class="hint-mouse">Click</span> the photo to pause</p>
<a class="tap tap-resume" href="#play" tabindex="-1" aria-label="Play">{play}</a>
</section>
<header class="show-bar">
<a class="show-back" href="{story}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4.5 7.5 12l7.5 7.5"/></svg><span>{n}</span><span class="back-word" aria-hidden="true">Back</span></a>
<div class="show-tools">
<a class="ctl c-play" href="#play">{play}<span>Play</span></a><a class="ctl c-pause" href="#hold">{pause}<span>Pause</span></a><a class="ctl c-resume" href="#play">{play}<span>Play</span></a><a class="ctl c-stop" href="#stop">{stop}<span>Stop</span></a>
{views}
</div>
</header>
<span class="tick"></span>
<div class="track" tabindex="0" aria-label="Photographs of {n}. Use the arrow keys to move between them.">
<section class="slide slate" id="start">{opening}
<p class="label">{label}</p>
<h1 class="display">{n}</h1>
{mood}<p class="slate-links"><a class="button on-dark" href="#play">Play the slideshow</a></p>
<p><a class="go-on" href="#p1">Browse the {total} photographs{arrow}</a></p>
<p class="slate-hint">Swipe, or use the arrows, to move from photo to photo.</p>{first}
</section>
{slides}
<section class="slide slate" id="end">{cover}
<p class="label">The end of the story</p>
<p class="display">{n}</p>
{film}<p class="slate-links"><a class="button on-dark" href="#play">Play again</a><a class="button on-dark" href="{story}">Back to the story</a></p>
<p class="slate-next"><a class="link" href="{ns}">Next story: {nn}</a></p>
</section>
</div>
</div>'''.format(story=view_file(s), n=E(names(s)), views=switcher(s, 'Slideshow'), label=story_label(s),
                 mood='<p class="mood">{}</p>'.format(E(line)) if line else '', total=total, arrow=ARROW,
                 play=PLAY, pause=PAUSE, stop=STOP, frames='\n'.join(frames), cover=backdrop(cover(s)),
                 opening=backdrop(cover(s), first=True),
                 slides='\n'.join(slides), ns=view_file(nxt), nn=E(names(nxt)),
                 first=img(first, show_sizes(first), '', cls='ahead'),
                 film='<p class="slate-film">{}</p>\n'.format(watch(film_file(s), 'Watch their film', length_text(s), dark=True))
                 if s['film'] else '')
    page(view_file(s, '-slideshow'), story_title(s, 'Slideshow'),
         'A slideshow of {} photographs of {}: {} by Snap Hunters, Punjab.'.format(total, names(s), s['type'].lower()),
         body, canonical=view_file(s), page_css=page_css + player_css(total), chrome=False, theme='#100d0b',
         body_class='night', italic=bool(line), share=share_image(cover(s), s['slug']))


# ---- Films --------------------------------------------------------------------------------
# films.html: the newest film opens with a moving preview, then every film in a two-column grid,
# with a quiet filter (All, Weddings, Pre-weddings, Ring ceremonies). Each film has its own page
# (<page name>-film.html): the film on a dark screen, its details, and more films. The YouTube
# player only loads when the visitor presses play, so the pages stay fast and nothing is sent to
# YouTube before that.
FILM_STILL = '(min-width: 1200px) 560px, (min-width: 721px) calc(50vw - 48px), calc(100vw - 48px)'
FILM_MORE = '(min-width: 1200px) 368px, (min-width: 901px) calc(33vw - 40px), (min-width: 721px) calc(50vw - 48px), calc(100vw - 48px)'
FILM_SCREEN = '(min-width: 1280px) 1200px, calc(100vw - 48px)'
KINDS = (('Wedding', 'Weddings'), ('Pre-wedding', 'Pre-weddings'), ('Ring ceremony', 'Ring ceremonies'))
PLAY_RING = '<span class="play-ring" aria-hidden="true"></span>'
# The film button: a play circle with a slow ripple around it, then the words and the film's length.
WATCH_ICON = ('<span class="watch-icon" aria-hidden="true"><svg viewBox="0 0 24 24">'
              '<path d="M10.2 8.75v6.5L15.5 12z"/></svg></span>')
# A film's moving preview: the couple's photos dissolve into one another with a slow push-in,
# like the opening of a film. On a computer or tablet only landscape photos are used, filling the
# frame edge to edge (on a computer they fill the right two-thirds and fade into the dark where
# the words sit); a couple with fewer than four good landscape photos simply plays two or three.
# Phones show four upright photos above the words. The first photo opens the preview. Each
# photo is its number in galleries.json (the number on gallery-sheets/<page name>.jpg),
# optionally followed by where to anchor the crop, across and down in percent: '31 50 20' keeps
# more of the top of photo 31 (0 0 is the top-left corner, 100 100 the bottom-right; without
# numbers phones keep the upper part, where faces usually are, and computers the middle).
# Couples not listed, or listed with fewer photos, get photos picked evenly through the day.
FILM_TEASERS = {
    'Wedding-Arshdeep-Tania': {'computer': ['31 50 22', '8 50 30', '18 50 40', '34 50 45'],
                               'phone': ['28', '6', '20', '36']},
    'Pre-Wedding-Harman-Jagwinder': {'computer': ['4 50 30', '5 50 60', '1 50 100'],
                                     'phone': ['9', '3', '2', '8']},
    'Wedding-Jatin-Shailja': {'computer': ['28 50 100', '15 50 30', '5 50 40', '8 50 45'],
                              'phone': ['30', '23', '12', '26']},
    'Ring-Ceremony-Seerat-Manik': {'computer': ['36 50 30', '7 50 30', '24 50 50', '29 50 40'],
                                   'phone': ['21', '8', '22', '39']},
    'Pre-Wedding-Maninder-Gurinder': {'computer': ['12 50 30', '7 50 30', '16 50 50'],
                                      'phone': ['30', '11', '4', '29']},
    'Wedding-Sid-Jassu': {'computer': ['15 50 40', '14 50 30'],
                          'phone': ['10', '3', '13', '8']},
    'Wedding-Vishakha-Mandeep': {'computer': ['14 50 40', '3 50 30'],
                                 'phone': ['12', '4.2', '13', '15.2']},
    'Pre-Wedding-Harman-Minakshi': {'computer': ['5 50 100', '10 50 40', '15 50 40'],
                                    'phone': ['6', '7', '14', '16']},
    'Wedding-Neelanja-Ankit': {'computer': ['12 50 30', '21 50 50', '24.2 50 50', '5.1 50 40'],
                               'phone': ['6', '11.4', '10', '8.2']},
    'Wedding-Kanav-Shruti': {'computer': ['53 50 30', '4 50 35', '11 50 50', '35 50 35'],
                             'phone': ['58', '5', '27', '41']},
    'Pre-Wedding-Vishakha-Jagdeep': {'computer': ['9 50 40', '24 50 40', '32 50 40', '41 50 30'],
                                     'phone': ['36', '10', '25', '39']},
    'Wedding-Garima-Vicky': {'computer': ['9.1 50 30', '12 50 45', '5 50 50'],
                             'phone': ['6.4', '13.2', '14', '18']},
}
CUTS = 4


def watch(href, words='Watch the film', note='', dark=False, big=False):
    return ('<a class="watch{}{}" href="{}">{}<span class="watch-words"><span class="watch-label">{}</span>{}</span></a>'
            .format(' on-dark' if dark else '', ' big' if big else '', href, WATCH_ICON, words,
                    '<span class="watch-len">{}</span>'.format(note) if note else ''))


def spread(pool, n):
    """n photos spaced evenly through pool, keeping their order."""
    if len(pool) <= n:
        return list(pool)
    return [pool[round((j + 0.5) * len(pool) / n - 0.5)] for j in range(n)]


def teaser_side(s, device):
    """The preview's photos for 'computer' or 'phone', as (photo, crop anchor or None): those chosen
    in FILM_TEASERS, then photos picked evenly through the day for any gaps. Computers get
    landscape photos only, so a couple with few of them gets a shorter preview there."""
    slug, landscape = s['slug'], device == 'computer'
    ks = photos(slug)
    chosen = []
    for entry in FILM_TEASERS.get(slug, {}).get(device, [])[:CUTS]:
        bits = str(entry).split()
        k = key(slug, bits[0])
        if k not in man or len(bits) not in (1, 3):
            print('FILM_TEASERS: skipped "{}" for {} (no such photo, or not "number across down").'.format(entry, slug))
            continue
        if landscape and not man[k]['land']:
            print('FILM_TEASERS: skipped "{}" for {} (computers show landscape photos only).'.format(entry, slug))
            continue
        chosen.append((k, '{}% {}%'.format(bits[1], bits[2]) if len(bits) == 3 else None))
    if not chosen or (not landscape and len(chosen) < CUTS):
        taken = [k for k, _ in chosen]
        upright = cover(s) if not man[cover(s)]['land'] else next((k for k in ks if not man[k]['land']), cover(s))
        opener = [] if chosen else [film_thumb(s) if landscape else upright]
        if landscape and opener and not man[opener[0]]['land']:
            opener = []
        rest = [k for k in ks if k not in taken + opener]
        need = CUTS - len(chosen) - len(opener)
        fill = spread([k for k in rest if man[k]['land'] == landscape], need)
        if len(fill) < need and not landscape:
            fill += spread([k for k in rest if man[k]['land']], need - len(fill))
        chosen += [(k, None) for k in opener + sorted(fill, key=ks.index)]
    return chosen


def teaser(s, first=False):
    """The preview: the first photo shows at once; each of the others comes into place three seconds
    before its turn, so it loads just in time and never competes with the opening photo. Each
    place holds a phone photo and, for as many as there are, a computer one; computers skip the
    places they have no photo for."""
    tall = teaser_side(s, 'phone')
    wide = teaser_side(s, 'computer') or tall
    if len(tall) < CUTS:
        tall, wide = tall[:1], wide[:1]
    out = []
    for i, (t, at_tall) in enumerate(tall):
        w, at_wide = wide[i] if i < len(wide) else (t, None)
        m = man[t]
        phone = ', '.join('{} {}w'.format(src(t, size), min(size, m['w'])) for size in m['sizes'])
        anchor = ';'.join(x for x in ('--crop-computer:' + at_wide if at_wide else '', '--crop-phone:' + at_tall if at_tall else '') if x)
        out.append('<span class="cut c{}"{}><picture><source media="(max-width: 720px)" srcset="{}" sizes="100vw">{}</picture></span>'
                   .format(i + 1, ' style="{}"'.format(anchor) if anchor else '', phone,
                           img(w, BLEED, '', priority=first and i == 0)))
    shorter = ' wide{}'.format(min(len(wide), len(tall))) if min(len(wide), len(tall)) < len(tall) else ''
    return '<span class="teaser{}">{}</span>'.format(shorter, ''.join(out))


def film_feature(s, label, heading, mood='', first=False):
    """A wide, dark section that plays the film's preview, with the film button."""
    return '''<section class="film-feature">
<a class="feature-still" href="{w}" tabindex="-1" aria-hidden="true">{teaser}</a>
<div class="feature-copy">
<p class="label">{label}</p>
<h2 class="display"><a href="{w}">{heading}</a></h2>
{mood}<p class="feature-watch">{watch}</p>
</div>
</section>'''.format(w=film_file(s), teaser=teaser(s, first), label=label, heading=heading,
                     mood='<p class="feature-mood">{}</p>\n'.format(E(mood)) if mood else '',
                     watch=watch(film_file(s), note=length_text(s), dark=True, big=True))


def film_id(s):
    """The YouTube video id in a film link (youtu.be/ID or youtube.com/watch?v=ID)."""
    m = re.search(r'(?:youtu\.be/|[?&]v=|/embed/)([\w-]{11})', s['film'])
    return m.group(1) if m else None


def film_file(s):
    return '{}-film.html'.format(s['slug'])


def film_kind(s):
    return s.get('film_kind') or s['type']


def film_title(s):
    return '{} · {} film'.format(names(s), film_kind(s))


def film_thumb(s):
    return film_photo(s) or cover(s)


def length_text(s):
    sec = s.get('film_length')
    return '{}:{:02d}'.format(sec // 60, sec % 60) if sec else ''


def film_meta(s, length=True):
    """For example: Wedding film · 3:52 (and the city, once it is filled in)."""
    return ' · '.join(x for x in ('{} film'.format(film_kind(s)), length_text(s) if length else '', E(s['city'])) if x)


def kind_class(kind):
    return 'kind-' + re.sub(r'[^a-z]+', '-', kind.lower()).strip('-')


def films_sorted():
    """Newest first."""
    return sorted((s for s in stories if s['film']), key=lambda s: s.get('film_date') or '', reverse=True)


def film_card(s, sizes=FILM_STILL, reveal=True):
    return '''<article class="film {kind}{reveal}">
<a class="still" href="{watch}">{img}{ring}</a>
<p class="label">{meta}</p>
<h3 class="film-name"><a href="{watch}">{n}</a></h3>
</article>'''.format(kind=kind_class(film_kind(s)), reveal=' reveal' if reveal else '', watch=film_file(s),
                     img=img(film_thumb(s), sizes, film_title(s)), ring=PLAY_RING, meta=film_meta(s), n=E(names(s)))


def films_page():
    films = films_sorted()
    newest, rest = films[0], films[1:]
    kinds = [(k, label) for k, label in KINDS if any(film_kind(s) == k for s in rest)]
    tabs = ['<input type="radio" name="kind" id="kind-all" checked><label for="kind-all">All films</label>']
    tabs += ['<input type="radio" name="kind" id="{0}"><label for="{0}">{1}</label>'.format(kind_class(k), label)
             for k, label in kinds]
    page_css = ''.join('main:has(#{0}:checked) .film:not(.{0}){{display:none}}'.format(kind_class(k)) for k, _ in kinds)
    mood = mood_of(newest)
    body = '''<section class="page-head">
<p class="label rise">Films</p>
<h1 class="display rise rise-2">Wedding <em>films</em></h1>
<p class="intro rise rise-3">Every film is a time capsule: a way back to the laughter, the tears of joy and the small moments in between. {count} films, each a few minutes long. Choose one to watch it here.</p>
</section>
{feature}
<section class="section films-all"><div class="wrap">
<div class="films-head"><h2 class="headline">All <em>films</em></h2>
<fieldset class="film-filters"><legend class="visually-hidden">Show</legend>{tabs}</fieldset></div>
<div class="film-grid">
{cards}
</div>
</div></section>
{e}'''.format(count=len(films), tabs=''.join(tabs), cards='\n'.join(film_card(s) for s in rest), e=enquiry(),
              feature=film_feature(newest, 'Latest film · ' + film_meta(newest, length=False), E(names(newest)),
                                   mood, first=True))
    page('films.html', 'Wedding films · Snap Hunters, Punjab',
         '{} wedding and pre-wedding films by Snap Hunters, a Punjab studio. Watch each couple\'s film here.'.format(len(films)),
         body, current='films.html', share=share_image(key(*FILMS_BAND[:2]), 'films'), page_css=page_css,
         data_ld=(crumbs(('Home', 'index.html'), ('Films', 'films.html')),))


def film_page(s, films):
    """One film: the film on a dark screen, its details, and more films."""
    vid = film_id(s)
    title = film_title(s)
    k = film_thumb(s)
    mood = mood_of(s)
    others = [f for f in films if f is not s][:6]
    embed = 'https://www.youtube-nocookie.com/embed/{}?autoplay=1&rel=0&playsinline=1'.format(vid)
    length = length_text(s)
    body = '''<section class="screen">
<details class="film-player">
<summary>{poster}<span class="play-cta">{ring}<span class="play-note">Play the film{len}</span></span></summary>
<iframe src="{embed}" title="{title}" loading="lazy" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>
</details>
</section>
<section class="film-info">
<p class="label rise">{meta}</p>
<h1 class="display rise rise-2">{n}</h1>
{mood}<p class="actions rise rise-3"><a class="button" href="{story}">See their photographs</a><a class="link" href="{url}">Watch on YouTube</a></p>
</section>
<section class="section flush-top"><div class="wrap">
<div class="section-head reveal"><h2 class="headline">More <em>films</em></h2><a class="link" href="films.html">All films</a></div>
<div class="film-grid three">
{more}
</div>
</div></section>
{e}'''.format(poster=img(k, FILM_SCREEN, title, priority=True), ring=WATCH_ICON,
              len=' · {}'.format(length) if length else '', embed=embed, title=E(title), meta=film_meta(s),
              n=E(names(s)), mood='<p class="mood rise rise-2">{}</p>\n'.format(E(mood)) if mood else '',
              story=view_file(s), url=E(s['film']), more='\n'.join(film_card(f, FILM_MORE) for f in others),
              e=enquiry())
    desc = '{} by Snap Hunters, Punjab.'.format(title)
    desc = (desc + ' ' + clip(mood, 159 - len(desc))).strip() if mood else desc
    video = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': title, 'description': desc,
             'thumbnailUrl': [(SITE_URL + '/' + src(k, 1200)) if SITE_URL else 'https://i.ytimg.com/vi/{}/hqdefault.jpg'.format(vid)],
             'embedUrl': 'https://www.youtube.com/embed/{}'.format(vid), 'creator': by_studio()}
    if s.get('film_date'):
        video['uploadDate'] = s['film_date']
    if s.get('film_length'):
        video['duration'] = 'PT{}M{}S'.format(s['film_length'] // 60, s['film_length'] % 60)
    if SITE_URL:
        video['url'] = page_url(film_file(s))
    page(film_file(s), '{} · Snap Hunters'.format(title), desc, body, current='films.html',
         share=share_image(k, s['slug'] + '-film'),
         data_ld=(video, crumbs(('Home', 'index.html'), ('Films', 'films.html'), (title, film_file(s)))))


def about():
    slug, pid, alt = STUDIO_PHOTO
    note = ('<figcaption class="todo-block">A team photo works best here: set STUDIO_PHOTO in build.py.</figcaption>'
            if SHOW_REMINDERS else '')
    body = '''<section class="page-head">
<p class="label rise">About</p>
<h1 class="display rise rise-2">We don’t just capture moments. <em>We tell stories.</em></h1>
</section>
<section class="section flush-top about-story"><div class="wrap split-grid">
<figure class="split-photo rise rise-3">{img}{note}</figure>
<div class="split-text prose rise rise-3">
<p class="label">Based in Patiala · Creating memories worldwide</p>
<p>Snap Hunters was born in 2018 from one simple passion: a love for capturing stories that deserve to be remembered forever. It began with our founder, Gaurav Gopal, a civil engineer by qualification and a wedding photographer by heart.</p>
<p>We are a Patiala-based wedding photography and filmmaking team, devoted to documenting the beauty of love, emotions, and human connections. We believe every couple has a unique story worth telling, from the little glances and genuine laughter to the grand celebrations.</p>
<p>Our approach goes beyond traditional wedding photography. We focus on authentic emotions, natural moments, and timeless visuals that let you relive your wedding day and share it with generations to come.</p>
<p>With a creative eye and a storyteller’s instinct, we have had the privilege of capturing more than 180 couples and their stories across many destinations.</p>
<p>At Snap Hunters, we don’t believe in simply taking pictures. We believe in preserving feelings, celebrating connections, and turning fleeting moments into lasting memories.</p>
<p class="signoff">Your story. Our perspective. <em>Memories forever.</em></p>
</div>
</div></section>
<section class="section band"><div class="wrap measure">
<h2 class="headline center spaced reveal">What we <em>photograph</em></h2>
<ul class="rows reveal">
<li><span>Weddings</span><a class="link" href="stories.html#weddings">See stories</a></li>
<li><span>Pre-weddings</span><a class="link" href="stories.html#pre-weddings">See stories</a></li>
<li><span>Ring ceremonies</span><a class="link" href="stories.html#ring-ceremonies">See stories</a></li>
<li><span>Wedding films</span><a class="link" href="films.html">Watch the films</a></li>
</ul>
</div></section>
{quotes}
{e}'''.format(img=img(key(slug, pid), SPLIT_TALL, alt, eager=True), note=note, quotes=quotes_block(), e=enquiry())
    page('about.html', 'About Snap Hunters · Wedding photographers in Punjab',
         'Snap Hunters is a Patiala-based wedding photography and filmmaking team, founded in 2018 by Gaurav Gopal. '
         'More than 180 couples photographed across India.',
         body, current='about.html', share=share_image(key(*HERO[:2]), 'home'),
         data_ld=(business(), crumbs(('Home', 'index.html'), ('About', 'about.html'))))


def contact():
    slug, pid, alt = CONTACT_PHOTO
    rows = [('WhatsApp', AVAILABILITY, PHONE, ''), ('Phone', TEL, PHONE, ''), ('Email', 'mailto:' + EMAIL, EMAIL, ''),
            ('Video call', CALL, 'Check availability', 'button solid'), ('Instagram', INSTAGRAM, '@snaphunters.in', '')]
    dl = ''.join('<div><dt class="label">{}</dt><dd><a{} href="{}">{}</a></dd></div>'
                 .format(a, ' class="{}"'.format(k) if k else '', E(h), E(t)) for a, h, t, k in rows)
    body = '''<section class="section contact"><div class="wrap split-grid">
<div class="split-text">
<p class="label rise">Contact</p>
<h1 class="display rise rise-2">Tell us about your <em>wedding</em></h1>
<p class="intro rise rise-3">Send us your date, your city and the events you are planning, and we will tell you if we are free. WhatsApp is the quickest way to reach us.</p>
<dl class="rows rise rise-3">{dl}</dl>
</div>
<figure class="split-photo rise rise-2">{img}</figure>
</div></section>'''.format(dl=dl, img=img(key(slug, pid), SPLIT, alt, eager=True))
    page('contact.html', 'Contact Snap Hunters · Wedding photographers in Punjab',
         'Check availability for your wedding on WhatsApp or a video call, or call or email Snap Hunters. '
         'Wedding photography and films from Punjab.',
         body, current='contact.html', share=share_image(key(*HERO[:2]), 'home'),
         data_ld=(business(), crumbs(('Home', 'index.html'), ('Contact', 'contact.html'))))


def ebook(lang):
    b = data['ebook'][lang]
    P, I, S = b['paras'], b['items'], b['spans']
    was, now = re.findall(r'₹\s?([\d,]+)', S[0])[:2]
    poses, intro, pre = I[0:5], I[5:8], I[8:11]
    if lang == 'en':
        t = dict(label='E-book', title='Pose Perfect', sub=P[0], about_label='About the book', about=P[1:3],
                 after=P[3:4], inside='Inside the book', author_label='About the author', author=P[4:7],
                 buy='Buy the e-book', sample='Download a free sample',
                 other=('हिंदी में पढ़ें', 'e-book-hindi.html', 'hi'),
                 chapters=['Introduction', 'Pre-shoot essentials', 'The posing framework',
                           'Do’s and don’ts of posing couples', 'A message from the author'],
                 main=4, second=2, file='e-book-english.html',
                 desc='{} An e-book by Gaurav Gopal of Snap Hunters, ₹{}.'.format(P[0].rstrip('.') + '.', now))
    else:
        t = dict(label=b['link_text']['buy'].split(' ')[0], title=b['heads'][0], sub=P[0],
                 about_label=S[3], about=P[1:4], after=P[4:6], inside=S[4], author_label=S[14],
                 author=P[6:9], buy=b['link_text']['buy'], sample=b['link_text']['sample'],
                 other=('Read in English', 'e-book-english.html', 'en'),
                 chapters=[S[5], S[6], S[9], S[12], S[13]], main=3, second=1, file='e-book-hindi.html',
                 desc='{} · Gaurav Gopal, Snap Hunters · ₹{}'.format(P[0], now))
    lis = lambda xs: ''.join('<li>{}</li>'.format(E(x)) for x in xs)
    paras = lambda xs: ''.join('<p>{}</p>'.format(E(x)) for x in xs)
    ch = t['chapters']
    o_text, o_href, o_lang = t['other']
    body = '''<section class="section flush-bottom"><div class="wrap ebook-top">
<figure class="plain rise">{main_img}</figure>
<div class="rise rise-2">
<p class="label">{label}</p>
<h1 class="display">{title}</h1>
<p>{sub}</p>
<p class="price">₹{now} <s>₹{was}</s></p>
<p class="actions"><a class="button" href="{buy_url}">{buy}</a></p>
<p class="ebook-links"><a class="link" href="{sample_url}">{sample}</a><a class="link" href="{o_href}" lang="{o_lang}">{o_text}</a></p>
</div>
</div></section>
<section class="section"><div class="wrap measure prose reveal">
<p class="label">{about_label}</p>
{about}
<ul class="ebook-list">{poses}</ul>
{after}
</div></section>
<section class="section band"><div class="wrap measure reveal">
<p class="label">{inside}</p>
<div class="chapters">
<details><summary>{c0}</summary><ul>{intro}</ul></details>
<details><summary>{c1}</summary><ul>{pre}</ul></details>
<details><summary>{c2}</summary><ul>{poses}</ul></details>
<div class="chapter">{c3}</div>
<div class="chapter">{c4}</div>
</div>
</div></section>
<section class="section"><div class="wrap measure prose reveal">
<figure class="plain spaced">{second_img}</figure>
<p class="label">{author_label}</p>
{author}
</div></section>'''.format(
        main_img=img('img/ebook/{}'.format(t['main']), EBOOK, t['title'], priority=True),
        label=E(t['label']), title=E(t['title']), sub=E(t['sub']), now=now, was=was,
        buy_url=b['links']['buy'], buy=E(t['buy']), sample_url=b['links']['sample'], sample=E(t['sample']),
        o_href=o_href, o_lang=o_lang, o_text=E(o_text), about_label=E(t['about_label']),
        about=paras(t['about']), poses=lis(poses), after=paras(t['after']), inside=E(t['inside']),
        c0=E(ch[0]), c1=E(ch[1]), c2=E(ch[2]), c3=E(ch[3]), c4=E(ch[4]), intro=lis(intro), pre=lis(pre),
        second_img=img('img/ebook/{}'.format(t['second']), SINGLE, t['title']),
        author_label=E(t['author_label']), author=paras(t['author']))
    book = {'@context': 'https://schema.org', '@type': 'Book', 'name': t['title'], 'inLanguage': lang,
            'bookFormat': 'https://schema.org/EBook', 'description': t['sub'],
            'author': {'@type': 'Person', 'name': FOUNDER}, 'publisher': by_studio(),
            'offers': {'@type': 'Offer', 'price': now.replace(',', ''), 'priceCurrency': 'INR',
                       'availability': 'https://schema.org/InStock', 'url': b['links']['buy']}}
    alternates = (('en', 'e-book-english.html'), ('hi', 'e-book-hindi.html'), ('x-default', 'e-book-english.html'))
    page(t['file'], '{} · E-book · Snap Hunters'.format(t['title']), t['desc'], body,
         lang=lang, share=share_image('img/ebook/{}'.format(t['main']), 'ebook-' + lang),
         data_ld=(book,), alternates=alternates)


# ---- Page not found ---------------------------------------------------------------------
# The 404 page plays on focus ("This page is out of focus"), shows the way back, and offers a small
# game: the lens hunts for focus and you shoot the instant the picture is sharp, when the focus
# point glows gold. Three real moments from the portfolio, each (page name, photo number, name of
# the moment, where the focus point sits across and down as a share of the photo). It runs in the
# stylesheet like the rest of the site; anyone whose device asks for less motion does not see it.
GAME = [('Ring-Ceremony-Seerat-Manik', '24', 'The ring', (0.53, 0.42)),
        ('Wedding-Jatin-Shailja', '7', 'The entrance', (0.51, 0.40)),
        ('Pre-Wedding-Vishakha-Jagdeep', '32', 'The trick shot', (0.51, 0.38))]
# For each shot: seconds the lens takes to hunt round once, and seconds the picture stays sharp.
# Most people need about a third of a second to react, so even the fastest shot can be caught.
GAME_SPEED = [(2.6, 0.8), (2.2, 0.55), (1.8, 0.4)]
GAME_GRACE = 0.12   # seconds a shot still counts while the picture starts to soften again
GAME_SIZES = '(min-width: 960px) 880px, calc(100vw - 48px)'


def alt_of(slug, pid):
    return next((p['alt'] for c in GAL[slug]['chapters'] for b in c['blocks'] for p in b['photos'] if p['id'] == pid), '')


def game_css(i, cycle, sharp, focus, soft):
    """One shot's timing. The lens hunts, nearly finds focus twice but stays clearly soft, backs off,
    then snaps sharp at 55% of each hunt. The gold focus point and the moment a press counts as
    sharp follow the same clock, and both end together after the grace, while the picture still
    looks sharp; then it softens quickly."""
    def pc(x):
        return '{:.2f}'.format(x).rstrip('0').rstrip('.')
    s = 55.0
    e = s + 100 * sharp / cycle
    g = e + 100 * GAME_GRACE / cycle
    v = dict(i=i, c=pc(cycle), s=pc(s), s0=pc(s - 0.01), p=pc(s + min(3, (e - s) / 2)), e=pc(e), g=pc(g),
             g1=pc(g + 0.01), b=pc(g + 4), fx=pc(focus[0]), fy=pc(focus[1]), soft=soft)
    return ('.cm-r{i},.cm-f{i}{{--fx:{fx};--fy:{fy};--soft:url("{soft}")}}'
            '.cm-r{i} .cm-soft{{animation:cm-hunt{i} {c}s linear infinite}}'
            '.cm-r{i} .cm-vf img{{animation:cm-breathe{i} {c}s linear infinite}}'
            '.cm-r{i} .cm-lock,.cm-r{i} .cm-dot{{animation:cm-lock{i} {c}s linear infinite}}'
            '.cm-r{i} .cm-now{{animation:cm-window{i} {c}s linear infinite}}'
            '@keyframes cm-hunt{i}{{0%{{opacity:1}}16%{{opacity:.7}}30%{{opacity:1}}46%{{opacity:.74}}{s0}%{{opacity:.92}}'
            '{s}%,{e}%{{opacity:0}}{g}%{{opacity:.1}}{b}%{{opacity:.7}}100%{{opacity:1}}}}'
            '@keyframes cm-breathe{i}{{0%,{s0}%{{transform:scale(1.012)}}{s}%,{g}%{{transform:none}}'
            '{b}%,100%{{transform:scale(1.012)}}}}'
            '@keyframes cm-lock{i}{{0%,{s0}%{{opacity:0;transform:scale(1.25)}}{s}%{{opacity:1;transform:scale(1.25)}}'
            '{p}%,{g}%{{opacity:1;transform:none}}{g1}%,100%{{opacity:0}}}}'
            '@keyframes cm-window{i}{{0%,{s0}%{{visibility:hidden}}{s}%,{g}%{{visibility:visible}}'
            '{g1}%,100%{{visibility:hidden}}}}').format(**v)


def not_found():
    root = '/'
    shots = [(s, key(slug, pid), title, focus, pid) for slug, pid, title, focus in GAME
             for s in stories if s['slug'] == slug]
    css, rounds, frames = [], [], []
    for i, ((s, k, title, focus, pid), (cycle, sharp)) in enumerate(zip(shots, GAME_SPEED), 1):
        soft = soft_copy(k)
        css.append(game_css(i, cycle, sharp, focus, soft if soft.startswith('data:') else root + soft))
        said = ('' if i == 1 else '<span class="cm-flash"></span><span class="cm-said hit">Sharp.</span>'
                '<span class="cm-said miss">Missed focus.</span>')
        ahead = ''.join(img(sk, GAME_SIZES, '', root=root, cls='ahead') for _, sk, _, _, _ in shots[1:]) if i == 1 else ''
        rounds.append('''<div class="cm-round cm-r{i}">
<div class="cm-vf">{img}<span class="cm-soft"></span><span class="cm-af"></span><span class="cm-lock"></span>
<span class="cm-hud"><span>{i} / {n} · {title}</span><span class="cm-afc"><span class="cm-dot"></span>AF-C</span></span>{said}</div>
<p class="cm-shutter"><span class="cm-button"></span><span><span class="hint-touch">Tap</span><span class="hint-mouse">Click</span> the picture when it turns sharp</span></p>
<label for="cm{i}-miss" class="cm-take"></label><label for="cm{i}-hit" class="cm-take cm-now"></label>{ahead}
</div>'''.format(i=i, n=len(shots), title=E(title), img=img(k, GAME_SIZES, alt_of(s['slug'], pid) or names(s), root=root),
                 said=said, ahead=ahead))
        frames.append('<a class="cm-frame cm-f{i}" href="{root}{slug}.html" tabindex="-1"><span class="cm-pic">{img}<span class="cm-soft"></span></span>'
                      '<span class="cm-tag hit">Sharp</span><span class="cm-tag miss">Missed</span>'
                      '<span class="cm-who">{n}</span><span class="cm-kind">{kind}</span></a>'
                      .format(i=i, root=root, slug=s['slug'], img=img(k, GAME_SIZES, '', root=root), n=E(names(s)), kind=E(s['type'])))
    radios = ''.join('<input type="radio" name="cm{0}" id="cm{0}-hit" class="cm-hit" tabindex="-1">'
                     '<input type="radio" name="cm{0}" id="cm{0}-miss" tabindex="-1">'.format(i)
                     for i in range(1, len(shots) + 1))
    body = '''<section class="page-head roomy lost">
<p class="label rise">404</p>
<h1 class="display rise rise-2">This page is out of <em>focus</em></h1>
<p class="intro rise rise-3">The page you were looking for is not here any more, but every story we have photographed still is.</p>
<p class="actions rise rise-3"><a class="button" href="/stories.html">See our work</a><a class="button" href="/">Homepage</a></p>
</section>
<section class="cm-band">
<!-- [html-validate-disable-next wcag/h32 -- the game never sends anything: its only button resets it] -->
<form class="cm" id="game" aria-hidden="true" autocomplete="off">
{radios}
<div class="cm-head">
<p class="label">A photographer's game</p>
<h2 class="headline">Catch the <em>moment</em></h2>
<p>The lens is hunting for focus. Shoot the instant the picture turns sharp and the focus point glows gold: {words} moments, each a little faster than the last.</p>
</div>
{rounds}
<div class="cm-result"><span class="cm-flash"></span>
<p class="label">Your contact sheet</p>
<p class="headline cm-score"><span class="cm-n"></span> of {n}, <em>tack sharp</em></p>
<p class="cm-end all">Every moment caught. You would make a fine second shooter.</p>
<p class="cm-end some">Weddings move fast. That is why we never look away.</p>
<p class="cm-end none">Those moments got away. At a wedding, we make sure none do.</p>
<div class="cm-sheet">{frames}</div>
<p class="actions"><button type="reset" class="button on-dark" tabindex="-1">Play again</button><a class="button on-dark" href="/stories.html" tabindex="-1">See the real moments</a></p>
</div>
</form>
</section>'''.format(radios=radios, rounds='\n'.join(rounds), frames=''.join(frames), n=len(shots),
                    words=['two', 'three', 'four', 'five'][len(shots) - 2] if 2 <= len(shots) <= 5 else len(shots))
    page('404.html', 'Page not found · Snap Hunters',
         'This page could not be found. See the wedding stories of Snap Hunters, or play a quick photographer\'s game.',
         body, root=root, page_css=''.join(css), italic=True)


def static_files():
    shutil.copytree(ROOT / 'src' / 'fonts', SITE / 'fonts', dirs_exist_ok=True)
    for f in ('favicon.png', 'apple-touch-icon.png', 'logo.svg'):
        shutil.copy(ROOT / 'src' / 'icons' / f, SITE / f)
    old = ['Wedding-Collection', 'Pre-Wedding-Collection', 'Ring-Ceremony-Collection']
    rules = ''.join('/{p} /stories 301\n/{p}.html /stories 301\n'.format(p=p) for p in old)
    if not SHOW_EBOOK:
        # While the e-book is off its addresses go to the homepage, as a temporary (302) move. A
        # redirect wins even over an old copy Cloudflare may still keep, so the pages go at once.
        rules += ''.join('/{p} / 302\n/{p}.html / 302\n'.format(p=p) for p in ('e-book-english', 'e-book-hindi'))
    (SITE / '_redirects').write_text(rules, encoding='utf-8')
    # Headers for Cloudflare Pages. Every page: basic protections, always HTTPS, and no showing the
    # site inside another site's frame. Photos and fonts never change under the same name (a changed
    # photo gets a new name), so browsers keep them for a year; pages are checked again on each
    # visit, so changes show at once. The pages.dev addresses Cloudflare also gives the site stay out
    # of search results, so Google only lists the real domain.
    (SITE / '_headers').write_text('''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000
  X-Frame-Options: SAMEORIGIN

https://:project.pages.dev/*
  X-Robots-Tag: noindex

https://:version.:project.pages.dev/*
  X-Robots-Tag: noindex

/img/*
  Cache-Control: public, max-age=31536000, immutable

/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/share/*
  Cache-Control: public, max-age=86400
''', encoding='utf-8')
    robots = ['# Every search engine and AI search crawler is welcome, including Googlebot, Bingbot,',
              '# OAI-SearchBot (ChatGPT search), PerplexityBot and ClaudeBot.',
              'User-agent: *', 'Allow: /']
    if SITE_URL:
        robots += ['', 'Sitemap: {}/sitemap.xml'.format(SITE_URL)]
    (SITE / 'robots.txt').write_text('\n'.join(robots) + '\n', encoding='utf-8')


def sitemap():
    if not SITE_URL:
        return
    today = datetime.date.today().isoformat()
    pages = ['index.html', 'stories.html', 'films.html'] + [s['slug'] + '.html' for s in by_section] + \
            [film_file(s) for s in films_sorted()] + \
            ['about.html', 'contact.html'] + (['e-book-english.html', 'e-book-hindi.html'] if SHOW_EBOOK else [])
    urls = ''.join('<url><loc>{}</loc><lastmod>{}</lastmod></url>'.format(page_url(p), today) for p in pages)
    (SITE / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{}</urlset>\n'.format(urls), encoding='utf-8')


if __name__ == '__main__':
    static_files()
    home()
    stories_page()
    for i, s in enumerate(by_section):
        nxt = by_section[(i + 1) % len(by_section)]
        chapters = plan(s)
        seq = sequence(chapters)
        story_page(s, nxt, chapters, seq)
        slideshow_page(s, nxt, chapters, seq)
    films_page()
    for s in films_sorted():
        film_page(s, films_sorted())
    about()
    contact()
    if SHOW_EBOOK:
        ebook('en')
        ebook('hi')
    not_found()
    sitemap()
    print('{} pages built{}.'.format(len(WRITTEN), '' if SITE_URL else
          ' (set SITE_URL in build.py to add canonical links, the sitemap and link previews)'))
    # Pages this build no longer makes (for example a couple taken out of content.json) are only
    # named, never deleted, in case a page in site/ was put there by hand (such as a Google
    # verification file).
    others = sorted(p.name for p in SITE.glob('*.html') if p.name not in WRITTEN)
    if others:
        print('Not made by this build (delete them if they are old pages): ' + ', '.join(others))
