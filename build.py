# -*- coding: utf-8 -*-
"""Genera el rediseño de onlyuniversity.es (web estática).

    python3 -I build.py              -> páginas en la raíz del repo (GitHub Pages)
    python3 -I build.py --limpiar    -> además borra de assets/img las fotos que ninguna página usa

Mismas URLs que la web actual. El contenido está en src/ (data.py, content/, reviews.json);
el diseño sigue DESIGN.md y vive en assets/css/site.css y assets/js/site.js.
"""
import hashlib, html, json, math, os, re, sys, urllib.parse
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
sys.path.insert(0, SRC)
import data as D  # noqa: E402

MEDIA = json.load(open(os.path.join(SRC, 'media_map.json'), encoding='utf-8'))
REVIEWS = json.load(open(os.path.join(SRC, 'reviews.json'), encoding='utf-8'))
NOINDEX = True        # maqueta: fuera de Google hasta publicarla en onlyuniversity.es
FORM_ENDPOINT = ''    # URL del servicio de correo (Formspree, Netlify Forms, servidor propio...). Vacío = aviso de maqueta.
BASE = D.SITE['url']
YEAR = date.today().year
S = D.SITE
DEST = {d['slug']: d for d in D.DESTINOS}
VERSION = ''          # se rellena con el hash de CSS+JS para romper la caché

PAGES, SITEMAP, USED = {}, [], set()
DEPTH = 0
MSG_GENERAL = '¡Hola Only University! Quiero información sobre un viaje de fin de carrera.'


def esc(s):
    return html.escape(str(s), quote=True)


def L(target=''):
    target = target.lstrip('/')
    return ('../' * DEPTH + target) or './'


def wa(msg=MSG_GENERAL):
    return f'https://wa.me/{S["whatsapp"]}?text={urllib.parse.quote(msg)}'


def eur(n):
    return f'{n:,.0f}'.replace(',', '.')


def set_path(path):
    global DEPTH
    DEPTH = path.count('/')


# ------------------------------------------------------------------ imágenes
def _file(m, w):
    return f"{m['name']}.webp" if w == max(m['widths']) else f"{m['name']}-{w}.webp"


def _src(m, w):
    f = _file(m, w)
    USED.add(f)
    return L('assets/img/' + f)


def img(key, alt, sizes='100vw', cls='', lazy=True, prio=False, attrs=''):
    m = MEDIA[key]
    ws = sorted(m['widths'])
    default = next((w for w in ws if w >= 1000), ws[-1])
    a = [f'src="{_src(m, default)}"']
    if len(ws) > 1:
        a.append('srcset="' + ', '.join(f'{_src(m, w)} {w}w' for w in ws) + f'" sizes="{sizes}"')
    a.append(f'width="{m["w"]}" height="{m["h"]}" alt="{esc(alt)}"')
    if cls:
        a.append(f'class="{cls}"')
    if prio:
        a.append('fetchpriority="high"')
    elif lazy:
        a.append('loading="lazy"')
    a.append('decoding="async"')
    if attrs:
        a.append(attrs)
    return '<img ' + ' '.join(a) + '>'


def big(key):
    m = MEDIA[key]
    return _src(m, max(m['widths']))


def ui(name, alt='', w=None, cls='', lazy=True):
    m = next(v for v in MEDIA.values() if v['name'] == name)
    w = w or m['w']
    h = round(m['h'] * w / m['w'])
    return (f'<img src="{_src(m, m["widths"][0])}" width="{w}" height="{h}" alt="{esc(alt)}"'
            + (f' class="{cls}"' if cls else '') + (' loading="lazy"' if lazy else '') + ' decoding="async">')


# ------------------------------------------------------------------ iconos (SVG de trazo, DESIGN.md)
def _svg(body, fill=False):
    if fill:
        return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="currentColor">{body}</svg>'
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'


ICONS = {
    'arrow': _svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    'down': _svg('<path d="m6 9 6 6 6-6"/>'),
    'prev': _svg('<path d="m15 18-6-6 6-6"/>'),
    'next': _svg('<path d="m9 18 6-6-6-6"/>'),
    'menu': _svg('<path d="M4 7h16M4 12h16M4 17h16"/>'),
    'close': _svg('<path d="M6 6l12 12M18 6 6 18"/>'),
    'shuffle': _svg('<path d="M16 3h5v5M4 20 21 3M21 16v5h-5M15 15l6 6M4 4l5 5"/>'),
    'check': _svg('<path d="m5 12.5 4.2 4.2L19 7"/>'),
    'lock': _svg('<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'),
    'plus': _svg('<path d="M12 5v14M5 12h14"/>'),
    'phone': _svg('<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>'),
    'mail': _svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
    'pin': _svg('<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>'),
    'cal': _svg('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>'),
    'bed': _svg('<path d="M3 18V6M3 13h18v5M21 13a3 3 0 0 0-3-3h-7v3"/><circle cx="7" cy="10.5" r="1.5"/>'),
    'plane': _svg('<path d="M10.5 13.5 3 11l1.5-1.5 8 1 4-4.5c1-1 2.6-1.3 3.3-.6s.4 2.3-.6 3.3l-4.5 4 1 8L14 22l-2.5-7.5-4 3.5v3L6 22l-1.5-3.5L1 17l1-1.5h3z"/>'),
    'user': _svg('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
    'users': _svg('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 13.5a6.5 6.5 0 0 1 3.5 6.5"/>'),
    'wallet': _svg('<path d="M4 7h15a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h12"/><path d="M16 13.5h2"/>'),
    'ticket': _svg('<path d="M3 8a2 2 0 0 0 0 4v0a2 2 0 0 1 0 4v2h18v-2a2 2 0 0 1 0-4 2 2 0 0 1 0-4V6H3z"/><path d="M14 6v12" stroke-dasharray="2 2.5"/>'),
    'chat': _svg('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.9A8 8 0 1 1 21 12z"/>'),
    'smile': _svg('<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5a4.5 4.5 0 0 0 7 0M9 9.5h.01M15 9.5h.01"/>'),
    'sun': _svg('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),
    'bag': _svg('<rect x="4" y="7" width="16" height="14" rx="2"/><path d="M9 7V5a3 3 0 0 1 6 0v2"/>'),
    'doc': _svg('<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>'),
    'shield': _svg('<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>'),
    'play': _svg('<path d="M7 4v16l13-8z"/>', fill=True),
    'star': _svg('<path d="m12 2.8 2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z"/>', fill=True),
    'wa': _svg('<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.4-.3z"/>', fill=True),
    'ig': _svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>'),
    'yt': _svg('<path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8zM10 15V9l5.2 3z"/>', fill=True),
    'tt': _svg('<path d="M16.6 2h-3.3v13.4a2.9 2.9 0 1 1-2-2.8V9.3a6.2 6.2 0 1 0 5.3 6.1V8.6a7.8 7.8 0 0 0 4.4 1.4V6.7a4.5 4.5 0 0 1-4.4-4.7z"/>', fill=True),
    'google': '<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="#4285F4" d="M22.5 12.3c0-.8-.1-1.5-.2-2.3H12v4.3h5.9a5 5 0 0 1-2.2 3.3v2.7h3.5c2.1-1.9 3.3-4.7 3.3-8z"/><path fill="#34A853" d="M12 23c3 0 5.5-1 7.2-2.7l-3.5-2.7c-1 .7-2.2 1-3.7 1-2.9 0-5.3-1.9-6.2-4.5H2.2v2.8A11 11 0 0 0 12 23z"/><path fill="#FBBC05" d="M5.8 14.1a6.6 6.6 0 0 1 0-4.2V7.1H2.2a11 11 0 0 0 0 9.8z"/><path fill="#EA4335" d="M12 5.4c1.6 0 3.1.6 4.2 1.7l3.1-3.1A11 11 0 0 0 2.2 7.1l3.6 2.8C6.7 7.3 9.1 5.4 12 5.4z"/></svg>',
}


def ico(n):
    return ICONS[n]


def stars(label=True):
    s = ''.join(ICONS['star'] for _ in range(5))
    return f'<span class="stars" role="img" aria-label="5 de 5 estrellas">{s}</span>' if label else f'<span class="stars" aria-hidden="true">{s}</span>'


# ------------------------------------------------------------------ cabecera y pie
NAV_INFO = [('toda-la-info/', 'Toda la info'), ('como-reservar/', 'Cómo reservar'), ('conocenos/', 'Conócenos'), ('contacto/', 'Contacto')]


def header(cur):
    def here(p):
        return ' aria-current="page"' if cur == p else ''
    dests = ''.join(
        f'<li><a href="{L("top-destino/" + d["slug"] + "/")}"{here("top-destino/" + d["slug"] + "/")}><span>{esc(d["name"])}</span><small>desde {eur(d["price"])} €</small></a></li>'
        for d in D.DESTINOS)
    info = ''.join(f'<li><a href="{L(p)}"{here(p)}>{t}</a></li>' for p, t in NAV_INFO)
    in_dest = cur.startswith('top-destino')
    in_info = cur in [p for p, _ in NAV_INFO]
    return f'''<a class="skip" href="#main">Saltar al contenido</a>
<header class="hdr" id="hdr">
 <div class="hdr__in">
  <a class="hdr__logo" href="{L()}" aria-label="Only University, ir al inicio"><img src="{L('assets/img/logo-only-university-rotulo.svg')}" width="205" height="88" alt="Only University"></a>
  <nav class="nav" id="nav" aria-label="Principal">
   <ul class="nav__list">
    <li class="nav__item"><button class="nav__btn" type="button" aria-expanded="false" aria-controls="sub-dest"{' data-here' if in_dest else ''}>Destinos {ico('down')}</button>
     <div class="nav__sub nav__sub--dest" id="sub-dest"><ul>{dests}</ul><a class="nav__all" href="{L('top-destinos/')}"{here('top-destinos/')}>Ver todos los destinos {ico('arrow')}</a></div></li>
    <li class="nav__item"><a class="nav__link" href="{L('open-groups/')}"{here('open-groups/')}>Open Groups</a></li>
    <li class="nav__item"><button class="nav__btn" type="button" aria-expanded="false" aria-controls="sub-info"{' data-here' if in_info else ''}>Toda la info {ico('down')}</button>
     <div class="nav__sub" id="sub-info"><ul>{info}</ul></div></li>
    <li class="nav__item"><a class="nav__link" href="{L('blog/')}"{here('blog/')}>Blog</a></li>
   </ul>
   <div class="nav__foot">
    <a class="btn btn--naranja" href="{L('contacto/')}">Pedir presupuesto {ico('arrow')}</a>
    <a class="btn btn--wa" href="{wa()}" target="_blank" rel="noopener">{ico('wa')} {S['phone']}</a>
   </div>
  </nav>
  <a class="btn btn--naranja btn--sm hdr__cta" href="{L('contacto/')}">Presupuesto</a>
  <button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="Abrir menú"><span></span><span></span><span></span></button>
 </div>
</header>'''


def footer(wa_msg):
    dests = ''.join(f'<li><a href="{L("top-destino/" + d["slug"] + "/")}">{esc(d["name"])}</a></li>' for d in D.DESTINOS)
    return f'''<footer class="ftr">
 <div class="wrap ftr__top">
  <p class="ftr__claim">¿Listos para <span>el mejor viaje de vuestra vida?</span></p>
  <div class="btns"><a class="btn btn--naranja" href="{L('contacto/')}">Pedir presupuesto {ico('arrow')}</a><a class="btn btn--wa" href="{wa(wa_msg)}" target="_blank" rel="noopener">{ico('wa')} Escríbenos</a></div>
 </div>
 <div class="wrap ftr__grid">
  <div class="ftr__brand">
   <p>Agencia de viajes de fin de carrera para universitarios. Nacimos en 2015 en el Parque Científico de la Universidad Miguel Hernández de Elche.</p>
   <div class="social">
    <a href="{S['instagram']}" target="_blank" rel="noopener" aria-label="Instagram de Only University">{ico('ig')}</a>
    <a href="{S['tiktok']}" target="_blank" rel="noopener" aria-label="TikTok de Only University">{ico('tt')}</a>
    <a href="{S['youtube']}" target="_blank" rel="noopener" aria-label="YouTube de Only University">{ico('yt')}</a>
   </div>
  </div>
  <div><h2>Destinos</h2><ul>{dests}</ul></div>
  <div><h2>Información</h2><ul><li><a href="{L('open-groups/')}">Open Groups</a></li>{''.join(f'<li><a href="{L(p)}">{t}</a></li>' for p, t in NAV_INFO)}<li><a href="{L('blog/')}">Blog</a></li></ul></div>
  <div><h2>Contacto</h2>
   <ul class="ftr__contact">
    <li><a href="{wa(wa_msg)}" target="_blank" rel="noopener">{ico('wa')} {S['phone']} · WhatsApp</a></li>
    <li><a href="tel:{S['phone_intl']}">{ico('phone')} {S['phone']}</a></li>
    <li><a href="mailto:{S['email']}">{ico('mail')} {S['email']}</a></li>
    <li><a href="{S['maps']}" target="_blank" rel="noopener">{ico('pin')} {S['city']}</a></li>
   </ul>
   <p class="ftr__note">Atendemos a grupos de todas las universidades de España.</p>
  </div>
 </div>
 <div class="wrap ftr__gigante"><img src="{L('assets/img/logo-only-university-recto.webp')}" width="633" height="226" alt="Only University" loading="lazy" decoding="async"></div>
 <div class="ftr__bottom"><div class="wrap">
  <span>© {YEAR} Only University · {S['company']} · Agencia de viajes con licencia {S['licence']}</span>
  <span class="ftr__legal"><a href="{L('aviso-legal/')}">Aviso legal</a><a href="{L('politica-privacidad/')}">Privacidad</a><a href="{L('politica-de-cookies/')}">Cookies</a></span>
 </div></div>
</footer>
<a class="wa-fijo" href="{wa(wa_msg)}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp"><span class="wa-fijo__txt">¿Hablamos?</span>{ico('wa')}</a>'''


LIGHTBOX = f'''<dialog class="lb" id="lb" aria-label="Foto ampliada">
 <img class="lb__img" src="data:," alt="">
 <button class="lb__btn lb__close" type="button" aria-label="Cerrar">{ICONS['close']}</button>
 <button class="lb__btn lb__prev" type="button" aria-label="Foto anterior">{ICONS['prev']}</button>
 <button class="lb__btn lb__next" type="button" aria-label="Foto siguiente">{ICONS['next']}</button>
 <p class="lb__count" aria-live="polite"></p>
</dialog>'''

ORG = {
    '@type': ['Organization', 'TravelAgency'], '@id': BASE + '/#org', 'name': 'Only University', 'url': BASE + '/',
    'legalName': S['company'], 'taxID': 'B26621565', 'foundingDate': '2015',
    'logo': {'@type': 'ImageObject', 'url': BASE + '/assets/img/logo-only-university.webp', 'width': 800, 'height': 800},
    'image': BASE + '/assets/og/inicio.jpg', 'telephone': '+34 691 395 742', 'email': S['email'],
    'address': {'@type': 'PostalAddress', 'streetAddress': 'Avda. Comunitat Valenciana 53, 7-2', 'postalCode': '03201',
                'addressLocality': 'Elche', 'addressRegion': 'Alicante', 'addressCountry': 'ES'},
    'areaServed': 'ES', 'sameAs': [S['instagram'], S['tiktok'], S['youtube']],
}


def og_image(key, name):
    """JPG 1200x630 para compartir en WhatsApp, Instagram o Facebook."""
    from PIL import Image
    out = os.path.join(ROOT, 'assets', 'og', name + '.jpg')
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        m = MEDIA[key]
        im = Image.open(os.path.join(ROOT, 'assets', 'img', _file(m, max(m['widths'])))).convert('RGB')
        r = max(1200 / im.width, 630 / im.height)
        im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
        x, y = (im.width - 1200) // 2, (im.height - 630) // 2
        im.crop((x, y, x + 1200, y + 630)).save(out, quality=80, optimize=True, progressive=True)
    return 'assets/og/' + name + '.jpg'


def page(path, title, desc, body, og=None, schema=None, lightbox=False, noindex=False, wa_msg=MSG_GENERAL,
         preload=None, cls='', prio='0.7', changefreq='monthly'):
    canonical = BASE + '/' + path
    og = og or 'assets/og/inicio.jpg'
    graph = [ORG] + (schema or [])
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    robots = 'noindex, nofollow' if (NOINDEX or noindex) else 'index, follow, max-image-preview:large'
    pre = preload or ''
    doc = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#2AB8EA">
<meta property="og:locale" content="es_ES">
<meta property="og:type" content="{'article' if 'BlogPosting' in str(schema) else 'website'}">
<meta property="og:site_name" content="Only University">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{L('assets/favicon-32.png')}" sizes="32x32">
<link rel="icon" href="{L('favicon.ico')}" sizes="any">
<link rel="apple-touch-icon" href="{L('assets/apple-touch-icon.png')}">
<link rel="preload" href="{L('assets/fonts/permanent-marker-400.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{L('assets/fonts/poppins-400.woff2')}" as="font" type="font/woff2" crossorigin>
{pre}<link rel="stylesheet" href="{L('assets/css/site.css')}?v={VERSION}">
<script type="application/ld+json">{ld}</script>
</head>
<body{f' class="{cls}"' if cls else ''}>
{header(path)}
<main id="main">
{body}
</main>
{footer(wa_msg)}
{LIGHTBOX if lightbox else ''}
{'<p class="maqueta" aria-hidden="true">Maqueta · rediseño</p>' if NOINDEX else ''}
<script src="{L('assets/js/site.js')}?v={VERSION}" defer></script>
</body>
</html>
'''
    PAGES[path] = doc
    if not noindex:
        SITEMAP.append((path, changefreq, prio))


# ------------------------------------------------------------------ piezas comunes
def crumbs(items):
    lis = ''.join(f'<li><a href="{L(p)}">{esc(t)}</a></li>' if p is not None else f'<li aria-current="page">{esc(t)}</li>' for t, p in items)
    return f'<nav class="crumbs" aria-label="Migas de pan"><ol>{lis}</ol></nav>'


def crumbs_schema(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': t, **({'item': BASE + '/' + p} if p is not None else {})} for i, (t, p) in enumerate(items)]}


def head(title, lead='', kicker='', cls='', hid=None, center=False):
    hid_attr = f' id="{hid}"' if hid else ''
    return (f'<div class="shead{" shead--c" if center else ""} {cls}">'
            + (f'<p class="kicker">{kicker}</p>' if kicker else '')
            + f'<h2 class="tit"{hid_attr}>{title}</h2>'
            + (f'<p class="lead">{lead}</p>' if lead else '') + '</div>')


def phero(h1, sub, cr, key=None, alt='', cls=''):
    """Cabecera de página interior: titular a rotulador sobre foto (o sobre azul si no hay foto)."""
    pic = f'<div class="phero__bg">{img(key, alt, "100vw", lazy=False, prio=True)}</div>' if key else ''
    return f'''<section class="phero{' phero--foto' if key else ''} {cls}">{pic}
 <div class="wrap phero__in">{crumbs(cr)}<h1>{h1}</h1>{f'<p class="phero__sub">{sub}</p>' if sub else ''}</div>
</section>'''


def tag_regions(d):
    tagmap = {'Caribe': 'caribe', 'Crucero': 'crucero', 'Europa': 'europa', 'España': 'espana', 'Aventura': 'aventura'}
    return ' '.join(dict.fromkeys([d['region']] + [tagmap[t] for t in d['tags'] if t in tagmap]))


def dcard(d, h='h3', lazy=True, sizes='(max-width:640px) 88vw, (max-width:1100px) 45vw, 300px', cls=''):
    return f'''<article class="dcard {cls}" data-region="{tag_regions(d)}">
 <div class="dcard__img">{img(d['card'], f"Universitarios en su viaje fin de carrera a {d['name']}", sizes, lazy=lazy)}</div>
 <span class="sticker dcard__price"><small>desde</small> {eur(d['price'])} €</span>
 <div class="dcard__body">
  <{h} class="dcard__name"><a href="{L('top-destino/' + d['slug'] + '/')}">{esc(d['name'])}</a></{h}>
  <p class="dcard__facts">{esc(' · '.join(d['facts_short'][:2]))}</p>
  <ul class="dcard__tags">{''.join(f'<li>{esc(t)}</li>' for t in d['tags'])}</ul>
 </div>
 <span class="dcard__go" aria-hidden="true">{ico('arrow')}</span>
</article>'''


def chips(target):
    return (f'<div class="chips" role="group" aria-label="Filtrar destinos" data-filtra="{target}">'
            + ''.join(f'<button class="chip" type="button" data-region="{k}" aria-pressed="{str(k == "todos").lower()}">{v}</button>' for k, v in D.REGIONES)
            + '</div>')


def cinta(cls=''):
    items = ''.join(f'<a href="{L("top-destino/" + d["slug"] + "/")}">{esc(d["short"])}</a><span aria-hidden="true">✶</span>' for d in D.DESTINOS)
    dup = re.sub(r'<a ', '<a tabindex="-1" ', items)
    return f'<div class="cinta-wrap"><div class="cinta {cls}"><nav class="cinta__in" aria-label="Destinos">{items}<span class="cinta__dup" aria-hidden="true">{dup}</span></nav></div></div>'


AV_COLORS = ['#0A6A91', '#A85300', '#0B1E33', '#1F7A4D', '#6B3FA0', '#A8326E']


def review_card(r):
    name = r['name'].title() if r['name'].islower() else r['name']
    initials = ''.join(p[0] for p in name.split()[:2]).upper()
    color = AV_COLORS[int(hashlib.md5(name.encode()).hexdigest(), 16) % len(AV_COLORS)]
    dest = D.RESENAS_DEST.get(r['name'])
    dest_html = (f'<a class="review__dest" href="{L("top-destino/" + dest + "/")}">{ico("plane")} {esc(DEST[dest]["name"])}</a>'
                 if dest else f'<span class="review__dest">{ico("plane")} Viaje fin de carrera</span>')
    return f'''<article class="review">
 <div class="review__top"><span class="avatar" style="background:{color}" aria-hidden="true">{esc(initials)}</span>
  <div><p class="review__name">{esc(name)}</p><p class="review__src">{ico('google')} Reseña de Google</p></div>{stars()}</div>
 <p class="review__text">{esc(r['text'])}</p>
 <button class="review__more" type="button" aria-expanded="false">Leer entera</button>
 {dest_html}
</article>'''


def reviews(first_dest=None, title='Lo dicen <span>los que ya han viajado</span>', cls=''):
    rs = sorted(REVIEWS, key=lambda r: 0 if (first_dest and D.RESENAS_DEST.get(r['name']) == first_dest) else 1)
    return f'''<section class="sec reviews {cls}" aria-labelledby="opiniones">
 <div class="wrap">
  <div class="reviews__head">{head(title, 'Reseñas reales de universitarios en Google: la organización, el ambiente y el viaje completo.', hid='opiniones')}
   <p class="reviews__badge">{ico('google')} <b>Google</b> {stars()}</p></div>
  <div class="rail" data-rail>
   <div class="rail__track" tabindex="0" role="region" aria-label="Opiniones de universitarios">{''.join(review_card(r) for r in rs)}</div>
   <div class="rail__nav"><button class="rail__btn" type="button" data-dir="-1" aria-label="Opiniones anteriores">{ico('prev')}</button><button class="rail__btn" type="button" data-dir="1" aria-label="Más opiniones">{ico('next')}</button></div>
  </div>
 </div>
</section>'''


def _fill(t):
    return t.replace('{top}', L('top-destinos/')).replace('{og}', L('open-groups/')).replace('{como}', L('como-reservar/')).replace('{contacto}', L('contacto/'))


def faq(items, title='Preguntas <span>frecuentes</span>', lead='Lo que más nos preguntáis antes de reservar el viaje de fin de carrera.', cls='', hid='faq'):
    qs = ''.join(f'<details class="faq__q"><summary><span>{esc(q)}</span><i aria-hidden="true">{ico("plus")}</i></summary><div class="faq__a"><p>{_fill(a)}</p></div></details>' for q, a in items)
    return f'''<section class="sec faq {cls}" aria-labelledby="{hid}">
 <div class="wrap faq__grid">
  <div class="faq__side">{head(title, lead, hid=hid)}
   <div class="faq__help">{ui('flecha-azul', '', 90, cls='faq__flecha')}<p><b>¿No encuentras tu duda?</b> Escríbenos y te contesta tu gestor.</p>
    <a class="btn btn--wa btn--sm" href="{wa('¡Hola Only University! Tengo una duda sobre el viaje de fin de carrera.')}" target="_blank" rel="noopener">{ico('wa')} Preguntar por WhatsApp</a></div>
  </div>
  <div class="faq__list">{qs}</div>
 </div>
</section>'''


def faq_schema(items):
    clean = lambda a: html.unescape(re.sub(r'<[^>]+>', '', _fill(a)))
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': clean(a)}} for q, a in items]}


def cta(title='¿Hablamos de <span>vuestro viaje?</span>', text='Cuéntanos destino, fechas y cuántos sois. Te preparamos un presupuesto personalizado y sin compromiso.',
        dest=None, msg=MSG_GENERAL):
    href = L('contacto/') + (f'?destino={dest}' if dest else '')
    return f'''<section class="cta" aria-labelledby="cta-t">
 <div class="wrap cta__in">
  {ui('avion-dibujo', '', 260, cls='cta__avion')}
  <h2 class="tit" id="cta-t">{title}</h2>
  <p>{text}</p>
  <div class="btns btns--c"><a class="btn btn--naranja" href="{href}">Pedir presupuesto {ico('arrow')}</a>
   <a class="btn btn--wa" href="{wa(msg)}" target="_blank" rel="noopener">{ico('wa')} WhatsApp {S['phone']}</a></div>
 </div>
</section>'''


def pasos(short=True):
    out = ''
    for i, (t, x) in enumerate(D.PASOS):
        txt = (x.split('. ')[0].rstrip('.') + '.') if short else x
        out += f'<li class="paso"><span class="paso__n" aria-hidden="true">{i + 1}</span><span class="paso__ok" aria-hidden="true">{ico("check")}</span><h3>{esc(t)}</h3><p>{esc(txt)}</p></li>'
    maleta = ('<svg viewBox="0 0 46 50"><path d="M17 12V7a3 3 0 0 1 3-3h6a3 3 0 0 1 3 3v5" fill="none" stroke="#0B1E33" stroke-width="3"/>'
              '<rect x="6" y="12" width="34" height="30" rx="6" fill="#F99914" stroke="#0B1E33" stroke-width="2.5"/>'
              '<path d="M16 13v28M30 13v28" stroke="#0B1E33" stroke-width="2.5"/><rect x="18.5" y="22" width="9" height="7" rx="2" fill="#2AB8EA"/>'
              '<circle cx="14" cy="45" r="3.5" fill="#0B1E33"/><circle cx="32" cy="45" r="3.5" fill="#0B1E33"/></svg>')
    return (f'<div class="pasosv"><ol class="pasos">{out}</ol><span class="pasos__pista" aria-hidden="true"><i></i></span>'
            f'<span class="pasos__maleta" aria-hidden="true">{maleta}</span><p class="pasos__sello" aria-hidden="true">¡Maleta lista!</p></div>')


# ------------------------------------------------------------------ INICIO
VENTAJA_ICO = ['users', 'chat', 'smile', 'wallet', 'ticket', 'sun']


def build_home():
    set_path('')
    cards = ''.join(dcard(d, cls='dcard--xl' if i < 2 else '', sizes='(max-width:640px) 88vw, (max-width:1100px) 45vw, ' + ('600px' if i < 2 else '300px'))
                    for i, d in enumerate(D.DESTINOS))
    vent = ''.join(f'<li class="vparada"><div class="vparada__card"><span class="vparada__n" aria-hidden="true">{i + 1:02d}</span><span class="ventaja__i">{ico(VENTAJA_ICO[i])}</span>'
                   f'<h3>{esc(t)}</h3><p>{esc(x)}</p><span class="vparada__estado" aria-hidden="true">{ico("lock")}{ico("check")}</span></div></li>'
                   for i, (t, x) in enumerate(D.VENTAJAS))
    polas = ''.join(f'<figure class="pola pola--{i + 1}">{img(k, a, "(max-width:900px) 60vw, 340px")}</figure>' for i, (k, a) in enumerate(zip(
        D.VENTAJAS_FOTOS, ['Universitarios en una playa del Caribe', 'Fiesta universitaria en la piscina del hotel', 'Amigas en el agua cristalina del Caribe'])))
    tira = ''.join(f'<li class="mpola" style="--i:{j}"><button class="mpola__b" type="button" data-full="{big(k)}" aria-label="Ver en grande la foto {j + 1} de {len(D.TIRA_FOTOS)}">'
                   f'{img(k, "Universitarios en su viaje de fin de carrera con Only University", "(max-width:700px) 78vw, 260px")}</button></li>' for j, k in enumerate(D.TIRA_FOTOS))
    preload = (f'<link rel="preload" as="image" href="{L("assets/video/hero-poster-movil.webp")}" media="(max-width:700px)" fetchpriority="high">\n'
               f'<link rel="preload" as="image" href="{L("assets/video/hero-poster.webp")}" media="(min-width:701px)" fetchpriority="high">\n')
    home_faq = [D.FAQ[i] for i in (0, 2, 3, 4, 5, 6, 7, 1)]
    body = f'''
<section class="hero" aria-labelledby="h1">
 <div class="hero__media">
  <picture><source media="(max-width:700px)" srcset="{L('assets/video/hero-poster-movil.webp')}" width="608" height="1080"><img src="{L('assets/video/hero-poster.webp')}" width="1920" height="1080" alt="" fetchpriority="high"></picture>
  <video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" data-src="{L('assets/video/hero-1920.mp4')}" data-src-movil="{L('assets/video/hero-movil.mp4')}"></video>
 </div>
 <div class="wrap hero__in">
  <h1 id="h1"><span class="hero__kick">Viajes fin de carrera</span><span class="hero__big">El mejor viaje <em>de tu vida</em></span></h1>
  <p class="hero__sub">Punta Cana, Riviera Maya, cruceros, Malta y mucho más. Con gestor personal por WhatsApp, pago a plazos individual y financiación con papeletas.</p>
  <div class="btns"><a class="btn btn--naranja btn--lg" href="{L('contacto/')}">Pide tu presupuesto {ico('arrow')}</a><a class="btn btn--blanco btn--lg" href="#destinos">Ver destinos</a></div>
 </div>
 {ui('sello-el-mejor-viaje-de-tu-vida', 'Sello: el mejor viaje de tu vida', 150, cls='hero__sello', lazy=False)}
 <button class="hero__pausa" type="button" aria-label="Pausar el vídeo" hidden><span></span></button>
</section>
{cinta()}

<section class="sec destinos" id="destinos" aria-labelledby="destinos-t">
 <div class="wrap">
  <div class="destinos__head">{head('¿Dónde <span>queréis ir?</span>', 'Ocho destinos top para vuestro viaje de fin de grado, con precio por persona y todo lo que incluye.', hid='destinos-t')}{chips('#cards-home')}</div>
  <div class="cards cards--home" id="cards-home">{cards}
   <article class="dotro" data-region="otro">{ui('mundo-dibujo', '', 150, cls='dotro__mundo')}
    <div><h3 class="dotro__tit">¿Otro destino?</h3><p>¿Buscáis un destino que no aparece en la lista? Contacta con nosotros y te ayudaremos a organizarlo a vuestra medida.</p>
    <a class="btn btn--tinta btn--sm" href="{L('contacto/')}?destino=otros">Cuéntanos vuestra idea {ico('arrow')}</a></div></article>
  </div>
 </div>
</section>

<section class="cifras" aria-label="Only University en cifras">
 <div class="wrap cifras__in">
  <p><b>+10.000</b><span>universitarios han viajado con nosotros</span></p>
  <p><b>2015</b><span>organizando viajes de fin de carrera</span></p>
  <p><b>8</b><span>destinos top, del Caribe a Tailandia</span></p>
  <p><b class="cifras__stars">{stars()}</b><span>en las reseñas de Google</span></p>
 </div>
</section>

<section class="sec ventajas" aria-labelledby="ventajas-t">
 <div class="wrap">
  {head('Por qué viajar con <span>Only University</span>', 'No vendemos catálogos: organizamos el viaje con vosotros, de principio a fin. Baja y despega: el avión va desbloqueando cada ventaja.', kicker='Ventajas', hid='ventajas-t', center=True)}
  <p class="vuelo__cont" aria-hidden="true"><b>0</b>/{len(D.VENTAJAS)} ventajas desbloqueadas</p>
  <div class="vuelo">
   <p class="vuelo__salida" aria-hidden="true">Despegue</p>
   <svg class="vuelo__ruta" aria-hidden="true" focusable="false"><path class="vuelo__base"/><path class="vuelo__hecho"/><g class="vuelo__puntos"></g></svg>
   <div class="vuelo__avion" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 1.5c.95 0 1.6.95 1.6 2.1v5.3l7.9 4.5v2.3l-7.9-2.3v4.7l2.1 1.6v1.6L12 20.3l-3.7 1v-1.6l2.1-1.6v-4.7l-7.9 2.3v-2.3l7.9-4.5V3.6c0-1.15.65-2.1 1.6-2.1z"/></svg></div>
   <ol class="vuelo__lista">{vent}</ol>
   <div class="vuelo__meta">{ui('mundo-dibujo', '', 150, cls='vuelo__mundo')}<p>¡Destino: <span>el mejor viaje de vuestra vida</span>!</p></div>
  </div>
 </div>
</section>

<section class="sec sec--crema como" aria-labelledby="como-t">
 <div class="wrap">
  {head('Reservar es <span>así de fácil</span>', 'Cuatro pasos y solo os queda hacer la maleta.', hid='como-t', center=True)}
  {pasos()}
  <p class="center"><a class="btn btn--contorno" href="{L('como-reservar/')}">Cómo reservar y formas de pago {ico('arrow')}</a></p>
 </div>
</section>

<section class="og" aria-labelledby="og-t">
 <div class="og__foto">{img('2026_05_open-groups-crucero-cubierta.avif', 'Cientos de universitarios en la cubierta del crucero con la bandera de Only University', '(max-width:900px) 100vw, 55vw')}</div>
 <div class="og__txt">
  <p class="kicker">Open Groups</p>
  <h2 class="tit" id="og-t">¿Sois pocos? <span>¡Uníos a más grupos!</span></h2>
  <p>Si sois un grupo pequeño o queréis uniros a una salida con otros estudiantes, os unimos a otros grupos de universitarios que viajan al mismo destino. Mejores precios, más diversión y gente nueva.</p>
  <a class="btn btn--tinta" href="{L('open-groups/')}">¿Te atreves? Ver Open Groups {ico('arrow')}</a>
 </div>
</section>

<section class="sec tira" aria-labelledby="tira-t">
 <div class="wrap">{head('Así se vive <span>un viaje Only</span>', '', hid='tira-t')}
  <div class="mesa" data-mesa>
   <ul class="mesa__fotos" aria-label="Fotos de nuestros viajes">{tira}</ul>
   <div class="mesa__ctrl"><button class="btn btn--naranja btn--sm mesa__barajar" type="button">{ico('shuffle')} <span>Barajar fotos</span></button>
    <p class="mesa__pista"><span class="mesa__pista-mesa">Arrastra las fotos por la mesa o toca una para verla en grande.</span><span class="mesa__pista-mazo">Desliza la foto a un lado para ver la siguiente o tócala para verla en grande.</span></p></div>
  </div>
 </div>
</section>

{reviews(cls='sec--azulclaro')}
{faq(home_faq)}
{cta()}
'''
    page('', 'Viajes fin de carrera para universitarios | Only University',
         'Viajes de fin de carrera para universitarios a Punta Cana, Riviera Maya, cruceros, Malta, Tenerife, Tailandia y Cuba. Gestor personal, pago a plazos y financiación.',
         body, og=og_image('2026_06_Fiesta-universitaria-barco.webp', 'inicio'), preload=preload, cls='con-hero', lightbox=True,
         schema=[{'@type': 'WebSite', '@id': BASE + '/#web', 'url': BASE + '/', 'name': 'Only University', 'inLanguage': 'es', 'publisher': {'@id': BASE + '/#org'}},
                 faq_schema(home_faq),
                 {'@type': 'ItemList', 'name': 'Destinos de viaje fin de carrera', 'itemListElement': [
                     {'@type': 'ListItem', 'position': i + 1, 'url': f'{BASE}/top-destino/{d["slug"]}/', 'name': d['name']} for i, d in enumerate(D.DESTINOS)]}],
         prio='1.0', changefreq='weekly')


# ------------------------------------------------------------------ TOP DESTINOS
def build_top():
    path = 'top-destinos/'
    set_path(path)
    cr = [('Inicio', ''), ('Destinos', None)]
    cards = ''.join(dcard(d, 'h2', lazy=i > 2) for i, d in enumerate(D.DESTINOS))
    top_faq = [D.FAQ[i] for i in (1, 2, 3, 4)]
    body = f'''{phero('Destinos <span>viaje fin de carrera</span>', '¿Dónde queréis ir? Nosotros creamos el mejor viaje de vuestra vida.', cr, '2026_07_Viaje-universitario-a-roma.avif', 'Grupo de universitarios de viaje por Roma')}
{cinta('cinta--azul')}
<section class="sec" aria-label="Todos los destinos">
 <div class="wrap">{chips('#cards-top')}<div class="cards" id="cards-top">{cards}</div>
 <p class="destinos__more">¿Buscáis otro destino que no aparece? <a href="{L('contacto/')}">Contacta con nosotros</a> y os ayudamos.</p></div>
</section>
{faq(top_faq, cls='sec--crema')}
{cta()}'''
    page(path, 'Destinos de viaje fin de carrera para universitarios | Only University',
         'Destinos de viaje fin de carrera: Punta Cana, Riviera Maya, crucero por el Mediterráneo, Malta, islas griegas, Tenerife, Tailandia y Cuba, con precio desde.',
         body, og=og_image('2026_07_Viaje-universitario-a-roma.avif', 'top-destinos'),
         schema=[crumbs_schema(cr), faq_schema(top_faq)], prio='0.9')
    # la web actual redirige /top-destino/ a /top-destinos/
    set_path('top-destino/')
    PAGES['top-destino/'] = (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Destinos | Only University</title>'
                             f'<meta name="robots" content="noindex"><link rel="canonical" href="{BASE}/top-destinos/">'
                             f'<meta http-equiv="refresh" content="0; url={L("top-destinos/")}"></head><body><a href="{L("top-destinos/")}">Ver los destinos</a></body></html>')


# ------------------------------------------------------------------ FICHA DE DESTINO
DATO_ICON = {'reloj': 'icono-reloj', 'moneda': 'icono-moneda', 'avion': 'icono-avion', 'vacuna': 'icono-vacuna',
             'documentacion': 'icono-documentacion', 'temperatura': 'icono-temperatura'}


def _lista(xs):
    xs = [x.rstrip('.') for x in xs]
    return ', '.join(x[0].lower() + x[1:] if not x[:2].isupper() else x for x in xs[:-1]) + (' y ' if len(xs) > 1 else '') + (xs[-1][0].lower() + xs[-1][1:] if len(xs) > 1 and not xs[-1][:2].isupper() else xs[-1])


def dest_faq(d):
    """Preguntas de la ficha, con respuestas sacadas solo de los datos del destino (nada inventado)."""
    n = d['name']
    dato = {k: v for k, _, v in d['datos']}
    datos_t = {k: t for k, t, _ in d['datos']}
    exc = [t for t, _, _ in d['excursiones']]
    out = [
        (f'¿Qué incluye el viaje de fin de carrera a {n}?',
         f'El precio, desde {eur(d["price"])} € por persona, incluye: {esc(_lista(d["durante"]))}. Antes del viaje tendréis gestor personal, contrato con precio cerrado y pago en cómodos plazos.'),
        (f'¿Qué excursiones se pueden hacer en {n}?',
         f'Las más reservadas son {esc(_lista(exc))}. Podéis consultar más opciones y personalizar el viaje con vuestro gestor personal.'),
        (f'¿Qué documentación necesito para viajar a {n}?', f'{esc(dato["documentacion"])}.'),
    ]
    if 'vacuna' in dato:
        out.append(('¿Hace falta vacunarse?', f'{esc(dato["vacuna"])}.'))
    extra = []
    if 'moneda' in dato:
        extra.append(f'Moneda: {esc(dato["moneda"])}')
    if 'reloj' in dato:
        extra.append(f'{esc(datos_t["reloj"])}: {esc(dato["reloj"])}')
    if 'temperatura' in dato:
        extra.append(f'{esc(datos_t["temperatura"])}: {esc(dato["temperatura"])}')
    if extra:
        out.append((f'¿Qué moneda se usa y qué tiempo hace en {n}?', '. '.join(extra) + '.'))
    out.append(('¿Qué se puede añadir al viaje?', f'Como extras a elegir: {esc(_lista(d["extras"]))}.'))
    out.append(('¿Y si nuestro grupo es pequeño?', D.FAQ[4][1]))
    out.append(('¿Se puede pagar a plazos?', D.FAQ[5][1]))
    return out


def build_dest(d, i):
    path = f'top-destino/{d["slug"]}/'
    set_path(path)
    n = d['name']
    pre = d.get('h1_pre') or 'Viaje fin de carrera'
    cr = [('Inicio', ''), ('Destinos', 'top-destinos/'), (n, None)]
    alt = f'Viaje fin de carrera a {n} con Only University'
    msg = f'¡Hola Only University! Quiero información del viaje de fin de carrera a {n}.'
    facts_i = ['cal', 'bed', 'plane']
    facts = ''.join(f'<li>{ico(facts_i[j % 3])} {esc(f)}</li>' for j, f in enumerate(d['facts_short']))
    intro_fotos = ''.join(f'<figure class="pola pola--{j + 1}">{img(k, alt, "(max-width:900px) 70vw, 400px")}</figure>' for j, k in enumerate(d['hero'][1:3]))
    gal = ''.join(f'<li{" class=\"gal__extra\"" if j >= 9 else ""}><button type="button" data-full="{big(k)}" aria-label="Ampliar foto {j + 1} de {len(d["gallery"])}">'
                  f'{img(k, f"{alt}, foto {j + 1}", "(max-width:640px) 46vw, (max-width:1100px) 31vw, 400px")}</button></li>' for j, k in enumerate(d['gallery']))
    more = f'<p class="center"><button class="btn btn--contorno gal__mas" type="button">Ver las {len(d["gallery"])} fotos {ico("down")}</button></p>' if len(d['gallery']) > 9 else ''
    excs = ''.join(f'''<article class="exc">
 <div class="exc__img">{img(k, f"Excursión {t} en el viaje fin de carrera a {n}", "(max-width:900px) 92vw, 400px")}</div>
 <div class="exc__body"><h3>{esc(t)}</h3><div class="exc__txt" id="exc-{j}"><p>{esc(txt)}</p></div>
  <button class="exc__mas" type="button" aria-expanded="false" aria-controls="exc-{j}">Leer más</button></div>
</article>''' for j, (t, k, txt) in enumerate(d['excursiones']))
    datos = ''.join(f'<li>{ui(DATO_ICON[k], "", 52)}<span>{esc(t)}</span><b>{esc(v)}</b></li>' for k, t, v in d['datos'])
    otros = [D.DESTINOS[(i + k) % len(D.DESTINOS)] for k in (1, 2, 3)]
    preguntas = dest_faq(d)
    hero_m = MEDIA[d['hero'][0]]
    body = f'''
<section class="dhero" aria-labelledby="h1">
 <div class="dhero__bg">{img(d['hero'][0], alt, '100vw', lazy=False, prio=True)}</div>
 <div class="wrap dhero__in">
  {crumbs(cr)}
  <h1 id="h1"><span class="dhero__pre">{esc(pre)}</span> <span class="dhero__name">{esc(n)}</span></h1>
  <ul class="dhero__facts">{facts}</ul>
  <div class="btns"><a class="btn btn--naranja btn--lg" href="{L('contacto/')}?destino={d['slug']}">Pedir presupuesto {ico('arrow')}</a>
   <a class="btn btn--wa btn--lg" href="{wa(msg)}" target="_blank" rel="noopener">{ico('wa')} Preguntar por WhatsApp</a></div>
 </div>
 <p class="sticker sticker--xl dhero__price"><small>desde</small> {eur(d['price'])} €<small>por persona</small></p>
</section>

<nav class="subnav" aria-label="Secciones del viaje">
 <div class="wrap subnav__in"><a href="#viaje">El viaje</a><a href="#incluye">Qué incluye</a><a href="#excursiones">Excursiones</a><a href="#fotos">Fotos</a><a href="#datos">Datos útiles</a><a href="#faq">Preguntas</a></div>
</nav>

<section class="sec intro" id="viaje" aria-labelledby="viaje-t">
 <div class="wrap intro__grid">
  <div>{head(esc(d['h2']), '', kicker=esc(d['tagline']), hid='viaje-t')}{''.join(f'<p>{esc(p)}</p>' for p in d['intro'])}</div>
  <div class="polas polas--2">{intro_fotos}</div>
 </div>
</section>

<section class="sec sec--crema incluye" id="incluye" aria-labelledby="incluye-t">
 <div class="wrap">
  {head('Qué <span>incluye</span>', 'Precio cerrado y por escrito en vuestro contrato de viaje.', hid='incluye-t')}
  <div class="incluye__grid">
   <div class="ibox"><h3>{ico('doc')} Antes del viaje</h3><ul class="checks">{''.join(f'<li>{ico("check")}<span>{esc(x)}</span></li>' for x in d['antes'])}</ul></div>
   <div class="ibox ibox--azul"><h3>{ico('sun')} Durante el viaje</h3><ul class="checks">{''.join(f'<li>{ico("check")}<span>{esc(x)}</span></li>' for x in d['durante'])}</ul></div>
   <div class="ibox ibox--borde"><h3>{ico('plus')} Extras a elegir</h3><ul class="checks checks--plus">{''.join(f'<li>{ico("plus")}<span>{esc(x)}</span></li>' for x in d['extras'])}</ul>
    <a class="btn btn--naranja btn--sm" href="{L('contacto/')}?destino={d['slug']}">Pedir presupuesto {ico('arrow')}</a></div>
  </div>
 </div>
</section>

<section class="sec" id="excursiones" aria-labelledby="exc-t">
 <div class="wrap">
  <div class="shead"><h2 class="tit" id="exc-t">{esc(d['exc_title'])}</h2>{''.join(f'<p class="lead">{esc(x)}</p>' for x in d['exc_intro'])}</div>
  <div class="excs">{excs}</div>
  <div class="exc-otra"><p><b>¿Otras excursiones?</b> ¿No encuentras la que buscas o queréis personalizar el viaje? Lo adaptamos a vuestros gustos y necesidades. ¡Pregúntanos!</p>
   <a class="btn btn--wa btn--sm" href="{wa(f'¡Hola Only University! Quiero personalizar las excursiones del viaje a {n}.')}" target="_blank" rel="noopener">{ico('wa')} Pregúntanos</a></div>
 </div>
</section>

<section class="sec sec--azulclaro" id="fotos" aria-labelledby="fotos-t">
 <div class="wrap">{head(f'{esc(n)} <span>en fotos</span>', 'Fotos de grupos de universitarios que ya han viajado con nosotros.', hid='fotos-t')}
  <ul class="gal" data-gal>{gal}</ul>{more}</div>
</section>

<section class="sec" id="datos" aria-labelledby="datos-t">
 <div class="wrap">{head('Datos <span>útiles</span>', '', hid='datos-t')}<ul class="datos">{datos}</ul></div>
</section>

{reviews(d['slug'], cls='sec--crema')}
{faq(preguntas, f'Preguntas sobre <span>el viaje a {esc(n)}</span>', 'Respuestas rápidas con la información de esta ficha.')}

<section class="sec sec--azulclaro" aria-labelledby="otros-t">
 <div class="wrap">{head('Otros <span>destinos top</span>', '', hid='otros-t')}<div class="cards cards--3">{''.join(dcard(o) for o in otros)}</div></div>
</section>
{cta(f'¿Os vais a <span>{esc(n)}?</span>', f'Os preparamos el viaje a {esc(n)} a vuestra medida: fechas, número de personas y pack de actividades.', d['slug'], msg)}

<div class="reserva-movil" aria-label="Reservar">
 <p><small>desde</small> <b>{eur(d['price'])} €</b></p>
 <a class="btn btn--naranja btn--sm" href="{L('contacto/')}?destino={d['slug']}">Pedir presupuesto</a>
</div>
'''
    w = sorted(hero_m['widths'])
    preload = (f'<link rel="preload" as="image" imagesrcset="{", ".join(f"{_src(hero_m, x)} {x}w" for x in w)}" imagesizes="100vw" fetchpriority="high">\n')
    schema = [crumbs_schema(cr), faq_schema(preguntas), {
        '@type': 'TouristTrip', 'name': f'{pre} {n}', 'description': d['description'], 'touristType': 'Estudiantes universitarios',
        'image': [BASE + '/' + og_image(d['card'], d['slug'])], 'provider': {'@id': BASE + '/#org'},
        'offers': {'@type': 'Offer', 'price': str(d['price']), 'priceCurrency': 'EUR', 'url': f'{BASE}/{path}', 'description': 'Precio desde, por persona'},
        'itinerary': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': j + 1, 'item': {'@type': 'TouristAttraction', 'name': t}} for j, (t, _, _) in enumerate(d['excursiones'])]},
    }]
    page(path, d['title'], d['description'], body, og=og_image(d['card'], d['slug']), schema=schema, lightbox=True,
         wa_msg=msg, preload=preload, cls='con-hero ficha', prio='0.9')


# ------------------------------------------------------------------ OPEN GROUPS
def build_open_groups():
    path = 'open-groups/'
    set_path(path)
    cr = [('Inicio', ''), ('Open Groups', None)]
    cards = ''
    for slug, t, when, txt in D.OPEN_GROUPS:
        d = DEST[slug]
        cards += f'''<article class="ogc">
 <div class="ogc__img">{img(d['card'], f'Open Group {t}', '(max-width:700px) 92vw, 560px')}<span class="sticker ogc__price"><small>desde</small> {eur(d['price'])} €</span></div>
 <div class="ogc__body"><h3>{esc(t)}</h3><p class="ogc__when">{ico('cal')} {esc(when)}</p><p>{esc(txt)}</p>
  <div class="btns"><a class="btn btn--naranja btn--sm" href="{L('contacto/')}?destino={slug}&amp;open=si">Fechas y precio de grupo</a><a class="btn btn--contorno btn--sm" href="{L('top-destino/' + slug + '/')}">Ver el viaje</a></div></div>
</article>'''
    body = f'''{phero('Únete a otros grupos <span>de universitarios</span>', 'Disfruta de las ventajas de los grandes grupos aunque seáis pocos.', cr, '2026_06_873B0551footoo-scaled.avif', 'Universitarios de distintos grupos en la cubierta del crucero')}
<section class="sec" aria-labelledby="og1">
 <div class="wrap split">
  <div>{head('¡Cuantos más seáis, <span>mejor os lo pasaréis!</span>', '', hid='og1')}
   <p>Con Only University no necesitas llegar a un número mínimo de personas para reservar tu viaje de fin de carrera y conseguir la tarifa de grupo. Si vuestro grupo no es muy numeroso, tenemos la solución.</p>
   <p>Hemos diseñado el sistema <b>Open Groups</b> para que os podáis unir a otros grupos de universitarios que viajen al mismo destino que vosotros. Así disfrutaréis de todas las ventajas de los grandes grupos.</p>
   <p>Conoceréis a más gente con la que coincidir en el viaje, haréis nuevas amistades y se creará un ambiente increíble que hará de esta una experiencia única e irrepetible.</p>
   <a class="btn btn--naranja" href="{L('contacto/')}?open=si">¿Te atreves? {ico('arrow')}</a></div>
  <div class="polas polas--2"><figure class="pola pola--1">{img('2026_05_open-groups-crucero-cubierta.avif', 'Grupos de universitarios juntos en la cubierta del crucero', '(max-width:900px) 80vw, 460px')}</figure>{ui('mundo-dibujo', '', 140, cls='polas__mundo')}</div>
 </div>
</section>
<section class="sec sec--crema" aria-labelledby="og2">
 <div class="wrap">{head('Próximas <span>salidas</span>', 'Pide fechas y precio de grupo. Si no ves vuestro destino, pregúntanos.', hid='og2')}
 <div class="ogcs">{cards}</div></div>
</section>
{reviews()}
{cta(msg='¡Hola Only University! Somos un grupo pequeño y queremos unirnos a un Open Group.')}'''
    page(path, 'Open Groups: viaja aunque seáis pocos | Only University',
         'Con Only University no necesitas un número mínimo de personas: uníos a otros grupos de universitarios que viajan al mismo destino y conseguid la tarifa de grupo.',
         body, og=og_image('2026_05_open-groups-crucero-cubierta.avif', 'open-groups'), schema=[crumbs_schema(cr)], cls='con-hero',
         wa_msg='¡Hola Only University! Somos un grupo pequeño y queremos unirnos a un Open Group.')


# ------------------------------------------------------------------ CÓMO RESERVAR
def build_como():
    path = 'como-reservar/'
    set_path(path)
    cr = [('Inicio', ''), ('Cómo reservar', None)]
    preguntas = [D.FAQ[i] for i in (5, 6, 0, 4)]
    body = f'''{phero('Cómo <span>reservar</span>', 'Organiza tu viaje de fin de carrera en cuatro pasos, de forma fácil y segura.', cr, '2026_06_Foto-grupal-viaje-universitaria.webp', 'Foto de grupo de un viaje universitario')}
<section class="sec" aria-labelledby="p4"><div class="wrap">
 {head('Cuatro pasos <span>y a disfrutar</span>', '', hid='p4', center=True)}
 {pasos(short=False)}
</div></section>
<section class="sec sec--crema" aria-labelledby="pago"><div class="wrap split">
 <div>{head('¿Cómo puedes <span>pagar tu viaje?</span>', '', kicker='Cada uno elige la forma de pago que mejor le va', hid='pago')}
  <p>Todos nuestros viajes de fin de carrera se pagan en cómodos plazos, para que podáis pagarlo poco a poco. Nuestra cuenta bancaria es del Banco Santander, con la máxima seguridad y garantías legales.</p>
  <p>En el contrato de viaje veréis de forma detallada las fechas de cada pago y las cantidades de cada plazo. Para cualquier duda durante el pago, vuestro gestor personal os ayuda en todo momento.</p></div>
 <div class="pagos">
  <div class="pago">{ui('icono-banco', '', 64)}<div><b>Transferencia bancaria</b><span>Cada uno paga su parte, de forma individual.</span></div></div>
  <div class="pago">{ui('icono-efectivo', '', 64)}<div><b>Ingreso en efectivo</b><span>En la cuenta del Banco Santander.</span></div></div>
  <a class="pagos__link" href="{L('toda-la-info/')}#financiacion">Ideas para ahorrar y financiar el viaje {ico('arrow')}</a>
 </div>
</div></section>
{faq(preguntas, 'Dudas <span>sobre la reserva</span>')}
{cta()}'''
    page(path, 'Cómo reservar tu viaje fin de carrera: pasos y pagos | Only University',
         'Cómo reservar tu viaje de fin de carrera con Only University: presupuesto, contrato con precio cerrado, plazos de pago individuales, transferencia o efectivo.',
         body, og=og_image('2026_06_Foto-grupal-viaje-universitaria.webp', 'como-reservar'), cls='con-hero',
         schema=[crumbs_schema(cr), faq_schema(preguntas), {'@type': 'HowTo', 'name': 'Cómo reservar un viaje de fin de carrera con Only University',
                 'step': [{'@type': 'HowToStep', 'position': i + 1, 'name': t, 'text': x} for i, (t, x) in enumerate(D.PASOS)]}])


# ------------------------------------------------------------------ CONÓCENOS
def build_conocenos():
    path = 'conocenos/'
    set_path(path)
    cr = [('Inicio', ''), ('Conócenos', None)]
    hitos = ''
    for j, h in enumerate(D.HISTORIA):
        year, title, paras, links, kick = h[:5]
        quotes = h[5] if len(h) > 5 else []
        q = ''.join(f'<blockquote class="hito__q"><p>“{esc(t)}”</p><cite>{esc(c)}</cite></blockquote>' for t, c in quotes)
        ln = ('<p class="hito__links">' + ''.join(f'<a href="{u}" target="_blank" rel="noopener">{esc(t)}</a>' for t, u in links) + '</p>') if links else ''
        sign = '<p class="hito__firma">Carlos Ausín · Fundador de Only University</p>' if j == len(D.HISTORIA) - 1 else ''
        hitos += f'<li class="hito"><span class="hito__year">{year}</span><div class="hito__card"><p class="kicker">{esc(kick)}</p><h3>{esc(title)}</h3>{"".join(f"<p>{esc(p)}</p>" for p in paras)}{q}{ln}{sign}</div></li>'
    body = f'''{phero('Creamos viajes fin de carrera <span>personalizados e inolvidables</span>', 'Más de 10.000 universitarios de toda España han viajado con nosotros desde 2015.', cr, '2026_06_WFT7862.webp', 'Grupo de universitarios de Only University en la playa')}
<section class="sec" aria-labelledby="como"><div class="wrap split">
 <div>{head('Cómo trabajamos <span>con cada grupo</span>', '', hid='como')}
  <p>En Only University trabajamos para que cada viaje sea una experiencia única e inolvidable. Hemos estado en los principales destinos, los conocemos de primera mano y eso nos permite diseñar cada viaje con lo mejor de cada lugar.</p>
  <p>Cada grupo tiene atención personalizada, condiciones claras y el asesoramiento de un gestor especializado en el destino elegido.</p>
  <p>Somos un equipo joven con más de 10 años de experiencia organizando viajes de fin de carrera. Miles de universitarios de toda España ya han confiado en nosotros, como podéis comprobar en nuestras reseñas.</p>
  <p>En todos los viajes firmamos un contrato con todas las condiciones, servicios y características del viaje, para que tengáis la tranquilidad de que todo queda por escrito.</p></div>
 <div class="polas polas--2"><figure class="pola pola--1">{img('2026_07_oficina-onlyuniversity.avif', 'Oficina de Only University', '(max-width:900px) 80vw, 460px')}</figure></div>
</div></section>
<section class="sec sec--azul historia" aria-labelledby="hist">
 <div class="wrap">{head('Cómo nació <span>Only University</span>', 'Nuestra historia, año a año, contada por su fundador.', hid='hist')}
 <ol class="hitos">{hitos}</ol></div>
</section>
<section class="sec" aria-labelledby="ofi"><div class="wrap split split--rev">
 <div>{head('Oficina <span>Only University</span>', '', hid='ofi')}
  <p>Only University nació en el Parque Científico Empresarial de la Universidad Miguel Hernández de Elche (Alicante). Somos una de las agencias de referencia de toda España en viajes para universitarios.</p>
  <p>Nuestro equipo estará encantado de atenderte, resolver tus dudas y ayudarte a preparar el viaje que mejor se adapte a vuestro grupo, estudies en la universidad que estudies.</p>
  <ul class="contactos">
   <li><a href="tel:{S['phone_intl']}">{ico('phone')}<span><b>Teléfono</b>{S['phone']}</span></a></li>
   <li><a href="{wa()}" target="_blank" rel="noopener">{ico('wa')}<span><b>WhatsApp</b>{S['phone']}</span></a></li>
   <li><a href="mailto:{S['email']}">{ico('mail')}<span><b>Email</b>{S['email']}</span></a></li>
  </ul></div>
 <div class="polas polas--2"><figure class="pola pola--2">{img('2026_07_0-universidad-miguel-hernandez-edifcio-altabix.avif', 'Edificio Altabix de la Universidad Miguel Hernández de Elche', '(max-width:900px) 80vw, 460px')}</figure></div>
</div></section>
{reviews(cls='sec--crema')}
{cta()}'''
    page(path, 'Conócenos: la historia de Only University desde 2015 | Only University',
         'Conoce la historia de Only University: quiénes somos, cómo trabajamos y por qué más de 10.000 universitarios han confiado en nosotros desde 2015.',
         body, og=og_image('2026_06_WFT7862.webp', 'conocenos'), cls='con-hero',
         schema=[crumbs_schema(cr), {'@type': 'AboutPage', 'name': 'Conócenos', 'about': {'@id': BASE + '/#org'}}])


# ------------------------------------------------------------------ TODA LA INFO
def build_info():
    path = 'toda-la-info/'
    set_path(path)
    cr = [('Inicio', ''), ('Toda la info', None)]
    body = f'''{phero('Toda <span>la info</span>', '¿Cómo creamos el mejor viaje de fin de carrera? Todo lo que necesitas saber antes de reservar.', cr, '2026_07_Viaje-universitario-a-roma.avif', 'Universitarios de viaje por Roma')}
<section class="sec" aria-labelledby="conf"><div class="wrap split">
 <div>{head('De total <span>confianza</span>', '', kicker='#Conócenos', hid='conf')}
  <p>Only University es una agencia de viajes de Elche nacida en el Parque Científico Empresarial de la Universidad Miguel Hernández, con título-licencia nº <b>{S['licence']}</b> de la Generalitat Valenciana.</p>
  <p>Cuenta con los seguros de responsabilidad civil y los avales frente a la administración que exige la ley. Además, en todos los viajes firmamos un contrato para que tengáis todas las condiciones por escrito antes de reservar.</p>
  <ul class="sellos"><li>{ico('shield')} Licencia {S['licence']}</li><li>{ico('shield')} Seguro de RC y avales</li><li>{ico('doc')} Contrato con precio cerrado</li></ul>
  <a class="btn btn--contorno" href="{L('conocenos/')}">Nuestra historia {ico('arrow')}</a></div>
 <div class="polas polas--2"><figure class="pola pola--1">{img('2026_07_oficina-onlyuniversity.avif', 'Oficina de Only University', '(max-width:900px) 80vw, 460px')}</figure></div>
</div></section>
<section class="sec sec--crema" aria-labelledby="p4"><div class="wrap">
 {head('Cómo reservar <span>en 4 pasos</span>', f'Así de sencillo. <a href="{L("como-reservar/")}">Ver el proceso completo y las formas de pago</a>.', hid='p4', center=True)}
 {pasos()}
</div></section>
<section class="sec" id="financiacion" aria-labelledby="ahorro"><div class="wrap">
 {head('Ideas para ahorrar <span>en tu viaje</span>', 'Sabemos que conseguir el dinero no es fácil, pero no puedes dejar pasar la mejor experiencia de tu vida. Aquí tienes dos formas, y son compatibles.', kicker='#Financiación', hid='ahorro')}
 <div class="ideas">
  <article class="idea">{ui('papeletas-rifa-viaje-fin-de-carrera', 'Talonario de papeletas para la rifa del viaje fin de carrera', 360)}<div><h3>Venta de papeletas</h3>
   <p>Con la reserva del viaje te regalamos el primer talonario de papeletas, íntegro para ti. Es una de las formas de financiación más rápidas y con la que más dinero se consigue para el viaje. Consulta toda la información, incluidas las bases del sorteo, con tu gestor personal.</p></div></article>
  <article class="idea">{ui('colonias-merchandising-financiacion', 'Colonias y artículos de merchandising para financiar el viaje', 360)}<div><h3>Colonias y merchandising</h3>
   <p>Te facilitamos el contacto y el acceso web de nuestro colaborador para que hagas pedidos de una gran variedad de colonias y artículos de merchandising. Podrás obtener beneficios importantes para autofinanciar el mejor viaje de tu vida.</p></div></article>
 </div></div>
</section>
{faq(D.FAQ, cls='sec--azulclaro')}
{cta()}'''
    page(path, 'Toda la info sobre tu viaje fin de carrera | Only University',
         'Agencia con licencia CV-Mm2381-A, seguros de RC, avales y contrato con precio cerrado. Cómo reservar en 4 pasos e ideas para financiar tu viaje de fin de carrera.',
         body, og=og_image('2026_07_Viaje-universitario-a-roma.avif', 'toda-la-info'), cls='con-hero', schema=[crumbs_schema(cr), faq_schema(D.FAQ)])


# ------------------------------------------------------------------ CONTACTO
def build_contacto():
    path = 'contacto/'
    set_path(path)
    cr = [('Inicio', ''), ('Contacto', None)]
    dests = ''.join(f'<option value="{esc(d["name"])}" data-slug="{d["slug"]}">{esc(d["name"])}</option>' for d in D.DESTINOS) + '<option value="Otros destinos" data-slug="otros">Otros destinos</option>'
    origen = ''.join(f'<option>{o}</option>' for o in ['Amigos', 'Google', 'Instagram', 'TikTok', 'Carteles / flyer', 'Otro'])
    aviso = '' if FORM_ENDPOINT else ('<p class="form__demo" role="note"><b>Maqueta:</b> este formulario aún no envía. Al publicar la web se conecta al correo '
                                      f'{S["email"]} y cada solicitud llegará allí. Mientras, puedes escribirnos por WhatsApp.</p>')
    body = f'''{phero('Pide tu <span>presupuesto</span>', 'Sin compromiso. Cuéntanos destino, fechas y cuántos sois, y te contestamos lo antes posible.', cr, cls='phero--azul')}
<section class="sec contacto" aria-labelledby="form-t"><div class="wrap contacto__grid">
 <div class="contacto__side">
  {head('Resolvemos <span>tus dudas</span>', 'Llámanos, escríbenos o completa el formulario. Como prefieras.', hid='dudas-t')}
  <ul class="contactos contactos--col">
   <li><a href="{wa()}" target="_blank" rel="noopener">{ico('wa')}<span><b>WhatsApp</b>{S['phone']}</span></a></li>
   <li><a href="tel:{S['phone_intl']}">{ico('phone')}<span><b>Teléfono</b>{S['phone']}</span></a></li>
   <li><a href="mailto:{S['email']}">{ico('mail')}<span><b>Email</b>{S['email']}</span></a></li>
   <li><a href="{S['maps']}" target="_blank" rel="noopener">{ico('pin')}<span><b>Oficina</b>{S['city']}</span></a></li>
  </ul>
  <figure class="pola pola--2 contacto__foto">{img('2026_06_Punta-cana-nuevos-amigos.webp', 'Nuevos amigos en Punta Cana', '(max-width:900px) 70vw, 380px')}</figure>
 </div>
 <form class="form" id="presupuesto" novalidate method="post" data-endpoint="{FORM_ENDPOINT}" data-gracias="{L('gracias-formulario/')}" aria-labelledby="form-t">
  <h2 class="form__tit" id="form-t">Formulario de presupuesto</h2>
  {aviso}
  <div class="form__grid">
   <div class="field"><label for="f-nombre">Nombre <span class="req" aria-hidden="true">*</span></label><input id="f-nombre" name="nombre" type="text" autocomplete="given-name" required><p class="err" id="f-nombre-e"></p></div>
   <div class="field"><label for="f-apellidos">Apellidos</label><input id="f-apellidos" name="apellidos" type="text" autocomplete="family-name"></div>
   <div class="field"><label for="f-email">Email <span class="req" aria-hidden="true">*</span></label><input id="f-email" name="email" type="email" autocomplete="email" required><p class="err" id="f-email-e"></p></div>
   <div class="field"><label for="f-movil">Móvil <span class="req" aria-hidden="true">*</span></label><input id="f-movil" name="movil" type="tel" autocomplete="tel" inputmode="tel" required><p class="err" id="f-movil-e"></p></div>
   <div class="field"><label for="f-uni">Universidad</label><input id="f-uni" name="universidad" type="text"></div>
   <div class="field"><label for="f-carrera">Carrera</label><input id="f-carrera" name="carrera" type="text"></div>
   <div class="field"><label for="f-destino">Destino <span class="req" aria-hidden="true">*</span></label><select id="f-destino" name="destino" required><option value="">Elige destino</option>{dests}</select><p class="err" id="f-destino-e"></p></div>
   <div class="field"><label for="f-fecha">Fecha aproximada</label><input id="f-fecha" name="fecha" type="text" placeholder="Ej.: julio"></div>
   <div class="field"><label for="f-viajeros">Número de viajeros</label><input id="f-viajeros" name="viajeros" type="number" min="1" inputmode="numeric"></div>
   <fieldset class="field"><legend>¿Os queréis unir a otros grupos?</legend><div class="radios"><label><input type="radio" name="open_groups" value="Sí"> Sí</label><label><input type="radio" name="open_groups" value="No"> No</label></div></fieldset>
   <div class="field full"><label for="f-com">Comentarios</label><textarea id="f-com" name="comentarios" rows="4"></textarea></div>
   <div class="field full"><label for="f-origen">¿Cómo nos has conocido?</label><select id="f-origen" name="origen"><option value="">Elige una opción</option>{origen}</select></div>
   <div class="field full check"><input type="checkbox" id="f-priv" name="privacidad" value="Sí" required><label for="f-priv">He leído y acepto la <a href="{L('politica-privacidad/')}" target="_blank">política de privacidad</a>. <span class="req" aria-hidden="true">*</span></label><p class="err" id="f-priv-e"></p></div>
   <div class="field full check"><input type="checkbox" id="f-cons" name="consentimiento" value="Sí" required><label for="f-cons">Autorizo a Only University a tratar mis datos para atender mi solicitud de presupuesto y contactar conmigo por correo, teléfono o WhatsApp sobre los servicios solicitados. <span class="req" aria-hidden="true">*</span></label><p class="err" id="f-cons-e"></p></div>
   <input class="hp" type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true">
  </div>
  <button class="btn btn--naranja btn--lg" type="submit">Enviar solicitud {ico('arrow')}</button>
  <p class="form__estado" role="status" aria-live="polite"></p>
  <p class="form__nota">Los campos con * son obligatorios. Responsable: {S['company']}. Finalidad: atender tu solicitud de presupuesto. Más información en la <a href="{L('politica-privacidad/')}">política de privacidad</a>.</p>
 </form>
</div></section>
{faq(D.FAQ[:4], cls='sec--crema')}'''
    page(path, 'Contacto y presupuesto de viaje fin de carrera | Only University',
         'Pide presupuesto para vuestro viaje de fin de carrera: WhatsApp y teléfono 691 395 742, email info@onlyuniversity.es o formulario.',
         body, og=og_image('2026_06_Punta-cana-nuevos-amigos.webp', 'contacto'),
         schema=[crumbs_schema(cr), faq_schema(D.FAQ[:4]), {'@type': 'ContactPage', 'name': 'Contacto', 'about': {'@id': BASE + '/#org'}}], prio='0.8')


def build_gracias():
    path = 'gracias-formulario/'
    set_path(path)
    body = f'''<section class="mini"><div class="wrap mini__in">
 {ui('sello-el-mejor-viaje-de-tu-vida', '', 150, cls='mini__sello', lazy=False)}
 <p class="kicker">¡Gracias!</p>
 <h1>Hemos recibido <span>tu solicitud</span></h1>
 <p class="lead">Nuestro equipo ya está trabajando en ella. En breve nos pondremos en contacto contigo para ayudarte a organizar el viaje de fin de carrera que siempre has soñado.</p>
 <div class="btns btns--c"><a class="btn btn--tinta" href="{L()}">Volver al inicio</a><a class="btn btn--blanco" href="{L('top-destinos/')}">Ver destinos</a></div>
</div></section>'''
    page(path, 'Gracias por tu solicitud | Only University', 'Hemos recibido tu solicitud de presupuesto. En breve nos pondremos en contacto contigo.', body, noindex=True)


# ------------------------------------------------------------------ BLOG
def orig_key(url):
    m = re.search(r'uploads/(\d{4})/(\d{2})/([^"?]+)', url or '')
    if not m:
        return None
    base = re.sub(r'-\d+x\d+(\.[a-z]+)$', r'\1', m.group(3))
    k = f'{m.group(1)}_{m.group(2)}_{base}'
    if k in MEDIA:
        return k
    k2 = k.replace('.avif', '-scaled.avif').replace('.webp', '-scaled.webp')
    return k2 if k2 in MEDIA else None


def load(folder):
    out = []
    for f in sorted(os.listdir(os.path.join(SRC, 'content', folder))):
        raw = open(os.path.join(SRC, 'content', folder, f), encoding='utf-8').read()
        meta, body = raw.split('\n', 1)
        meta = json.loads(meta)
        meta['slug'] = f[:-5]
        meta['body'] = body
        out.append(meta)
    return out


POSTS = sorted(load('blog'), key=lambda p: (p['published'], p['slug']), reverse=True)
COVER_FALLBACK = '2026_06_Fiesta-universitaria-barco.webp'


def post_cover(p):
    return orig_key(p['og_image']) or COVER_FALLBACK


def fix_links(h):
    def rep(m):
        href = m.group(1)
        if href.startswith('/wp-content/uploads/'):
            return m.group(0)
        if href.startswith('/'):
            p = href.lstrip('/').split('#')[0]
            anchor = '#' + href.split('#')[1] if '#' in href else ''
            p = p if (p == '' or p.endswith('/')) else p + '/'
            p = p.replace('.php/', '/')
            p = {'viajes-fin-de-carrera/': 'toda-la-info/', 'destinos/': 'top-destinos/', 'politica-de-privacidad/': 'politica-privacidad/',
                 'blog/viaje-universitario-riviera-maya/': 'viaje-universitario-a-riviera-maya/'}.get(p, p)
            p = re.sub(r'^destinos/(.+)$', r'top-destino/\1', p)
            return f'href="{L(p)}{anchor}"'
        return m.group(0)
    return re.sub(r'href="([^"]+)"', rep, h)


def render_content(h, alt):
    def gal(m):
        keys = [orig_key(u) for u in re.findall(r'href="(/wp-content/uploads/[^"]+)"', m.group(0))]
        return '<div class="pgal">' + ''.join(img(k, alt, '(max-width:700px) 46vw, 240px') for k in keys if k) + '</div>'
    h = re.sub(r'(?:<a href="/wp-content/uploads/[^"]+">\s*</a>\s*)+', gal, h)
    h = re.sub(r'<img data-orig="([^"]+)" alt="([^"]*)">', lambda m: img(m.group(1), m.group(2) or alt, '(max-width:800px) 92vw, 720px') if m.group(1) in MEDIA else '', h)
    h = fix_links(h)
    h = re.sub(r'<p>\s*Encuentra aquí las ofertas más interesantes de Vuelo\+Hotel:\s*</p>', '', h)
    return h


def excerpt(p, n=140):
    t = re.sub(r'<[^>]+>', '', (re.search(r'<p>(.*?)</p>', p['body'], re.S) or re.search('(.*)', p['body'])).group(1))
    t = html.unescape(t).strip()
    return (t[:n].rsplit(' ', 1)[0] + '…') if len(t) > n else t


def fecha(iso):
    meses = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    y, m, d = iso.split('-')
    return f'{int(d)} de {meses[int(m) - 1]} de {y}'


def mins(p):
    return max(2, round(len(re.sub(r'<[^>]+>', ' ', p['body']).split()) / 200))


def pcard(p, h='h2', lazy=True, cls='', prio=False):
    sizes = '(max-width:900px) 92vw, 680px' if prio else '(max-width:700px) 92vw, 400px'
    return f'''<article class="pcard {cls}"><div class="pcard__img">{img(post_cover(p), '', sizes, lazy=lazy, prio=prio)}</div>
<div class="pcard__body"><p class="pcard__meta"><time datetime="{p['published']}">{fecha(p['published'])}</time> · {mins(p)} min</p><{h}><a href="{L(p['slug'] + '/')}">{esc(p['h1'])}</a></{h}><p>{esc(excerpt(p))}</p></div></article>'''


def build_blog():
    path = 'blog/'
    set_path(path)
    cr = [('Inicio', ''), ('Blog', None)]
    first, rest = POSTS[0], POSTS[1:]
    body = f'''{phero('Blog de <span>viajes fin de carrera</span>', 'Guías, consejos y experiencias para preparar el mejor viaje de vuestra vida.', cr, cls='phero--azul')}
<section class="sec blog"><div class="wrap">
 {pcard(first, lazy=False, cls='pcard--top', prio=True)}
 <div class="posts">{''.join(pcard(p) for p in rest)}</div>
</div></section>
{cta()}'''
    page(path, 'Blog de viajes fin de carrera: guías y consejos | Only University',
         'Consejos para tu viaje de fin de carrera: roaming, moneda, enchufes, jet lag, discotecas, qué destino elegir y experiencias de otros universitarios.',
         body, og=og_image(post_cover(POSTS[0]), 'blog'),
         schema=[crumbs_schema(cr), {'@type': 'Blog', 'name': 'Blog de Only University', 'url': BASE + '/blog/'}], changefreq='weekly')
    for p in POSTS:
        build_post(p)


def build_post(p):
    path = p['slug'] + '/'
    set_path(path)
    cr = [('Inicio', ''), ('Blog', 'blog/'), (p['h1'], None)]
    content = render_content(p['body'], p['h1'])
    related = [q for q in POSTS if q['slug'] != p['slug']][:3]
    dlist = ''.join(f'<li><a href="{L("top-destino/" + d["slug"] + "/")}"><span>{esc(d["name"])}</span><small>desde {eur(d["price"])} €</small></a></li>' for d in D.DESTINOS)
    desc = p['description'] or excerpt(p, 155)
    title = p['title'].replace(' - Only University', '') + ' | Only University'
    msg = '¡Hola Only University! Vengo del blog y quiero información sobre un viaje de fin de carrera.'
    body = f'''<section class="phero phero--azul phero--post"><div class="wrap phero__in">{crumbs(cr)}<h1>{esc(p['h1'])}</h1>
 <p class="phero__sub"><time datetime="{p['published']}">{fecha(p['published'])}</time> · {mins(p)} min de lectura</p></div></section>
<section class="sec post"><div class="wrap post__grid">
 <article class="prose">
  <div class="post__cover">{img(post_cover(p), p['h1'], '(max-width:1000px) 92vw, 760px', lazy=False, prio=True)}</div>
  {content}
 </article>
 <aside class="aside">
  <div class="aside__box"><p class="aside__tit">¿Organizamos <span>vuestro viaje?</span></p><p>Gestor personal por WhatsApp, pago a plazos y precio cerrado por contrato.</p>
   <a class="btn btn--tinta btn--sm" href="{L('contacto/')}">Pedir presupuesto</a><a class="btn btn--wa btn--sm" href="{wa(msg)}" target="_blank" rel="noopener">{ico('wa')} WhatsApp</a></div>
  <div class="aside__dest"><p class="aside__tit2">Destinos top</p><ul>{dlist}</ul></div>
 </aside>
</div></section>
<section class="sec sec--crema"><div class="wrap">{head('Sigue <span>leyendo</span>', '')}<div class="posts">{''.join(pcard(q, 'h3') for q in related)}</div></div></section>'''
    og = og_image(post_cover(p), 'blog-' + p['slug'][:60])
    schema = [crumbs_schema(cr), {'@type': 'BlogPosting', 'headline': p['h1'], 'description': desc, 'datePublished': p['published'],
                                  'dateModified': p['modified'] or p['published'], 'inLanguage': 'es', 'author': {'@id': BASE + '/#org'},
                                  'publisher': {'@id': BASE + '/#org'}, 'mainEntityOfPage': BASE + '/' + path, 'image': BASE + '/' + og}]
    page(path, title, desc, body, og=og, schema=schema, wa_msg=msg, prio='0.6')


# ------------------------------------------------------------------ LEGALES Y 404
LEGAL_T = {'aviso-legal': 'Aviso legal', 'politica-privacidad': 'Política de privacidad', 'politica-de-cookies': 'Política de cookies'}


def build_legal():
    for p in load('legal'):
        path = p['slug'] + '/'
        set_path(path)
        t = LEGAL_T[p['slug']]
        content = re.sub(r'^\s*<h2>\s*' + re.escape(t) + r'\s*</h2>', '', p['body'], flags=re.I)
        content = render_content(content, t)
        body = f'''{phero(esc(t), '', [('Inicio', ''), (t, None)], cls='phero--azul phero--bajo')}
<section class="sec"><div class="wrap--texto prose legal">{content}</div></section>'''
        page(path, f'{t} | Only University', f'{t} de onlyuniversity.es, web de {S["company"]} (Only University).', body,
             prio='0.2', changefreq='yearly')


def build_404():
    set_path('')
    body = f'''<section class="mini"><div class="wrap mini__in">
 {ui('mundo-dibujo', '', 160, cls='mini__sello', lazy=False)}
 <p class="kicker">Error 404</p>
 <h1>Esta página <span>se ha ido de viaje</span></h1>
 <p class="lead">No la encontramos, pero seguro que vuestro próximo destino sí.</p>
 <div class="btns btns--c"><a class="btn btn--tinta" href="{L('top-destinos/')}">Ver destinos</a><a class="btn btn--blanco" href="{L()}">Ir al inicio</a></div>
</div></section>'''
    page('404.html', 'Página no encontrada | Only University', 'La página que buscas no existe.', body, noindex=True)


# ------------------------------------------------------------------ escritura
def favicons():
    from PIL import Image
    out = os.path.join(ROOT, 'assets', 'favicon-32.png')
    if os.path.exists(out):
        return
    logo = Image.open(os.path.join(ROOT, 'assets', 'img', 'logo-only-university.webp')).convert('RGBA')
    logo.resize((32, 32), Image.LANCZOS).save(out)
    bg = Image.new('RGBA', (180, 180), (42, 184, 234, 255))
    bg.alpha_composite(logo.resize((172, 172), Image.LANCZOS), (4, 4))
    bg.convert('RGB').save(os.path.join(ROOT, 'assets', 'apple-touch-icon.png'))
    logo.save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])


def write():
    for path, doc in PAGES.items():
        out = os.path.join(ROOT, path if path.endswith('.html') else path + 'index.html')
        os.makedirs(os.path.dirname(out) or ROOT, exist_ok=True)
        open(out, 'w', encoding='utf-8').write(doc)
    sm = ''.join(f'<url><loc>{BASE}/{p}</loc><changefreq>{c}</changefreq><priority>{pr}</priority></url>' for p, c, pr in SITEMAP)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    robots = 'User-agent: *\nDisallow: /\n' if NOINDEX else f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n'
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(robots)
    json.dump(sorted(PAGES), open(os.path.join(SRC, 'pages.json'), 'w'), indent=0)


def limpiar():
    keep = USED | {'logo-only-university.webp', 'logo-only-university-rotulo.svg', 'logo-only-university-recto.webp'}
    d = os.path.join(ROOT, 'assets', 'img')
    gone = [f for f in os.listdir(d) if f.endswith('.webp') and f not in keep]
    for f in gone:
        os.remove(os.path.join(d, f))
    print(len(gone), 'fotos sin usar borradas')


def main():
    global VERSION
    h = hashlib.md5()
    for f in ('assets/css/site.css', 'assets/js/site.js'):
        h.update(open(os.path.join(ROOT, f), 'rb').read())
    VERSION = h.hexdigest()[:8]
    favicons()
    build_home()
    build_top()
    for i, d in enumerate(D.DESTINOS):
        build_dest(d, i)
    build_open_groups()
    build_como()
    build_conocenos()
    build_info()
    build_contacto()
    build_gracias()
    build_blog()
    build_legal()
    build_404()
    write()
    if '--limpiar' in sys.argv:
        limpiar()
    print(len(PAGES), 'páginas,', len(USED), 'archivos de imagen usados')


if __name__ == '__main__':
    main()
