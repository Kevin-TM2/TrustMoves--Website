#!/usr/bin/env python3
"""Adds area guides to the Moving advice section of trustmoves.co.uk.

  python3 tools/articles.py next                    which area is due, and why
  python3 tools/articles.py publish articles/x.json  check it, then build every page it touches
  python3 tools/articles.py tidy                    take local updates that have ended off every guide

Each guide lives in articles/<slug>.json. The pages in site/ are built from it, so edit the
JSON and publish again; never edit a built guide by hand. See articles/README.md for the fields.
"""
import datetime as dt, glob, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SITE, URL = 'site', 'https://trustmoves.co.uk'
TEMPLATE = 'site/moving-advice/parking-the-van-london.html'
CAT, CATID = 'Area guides', 'area-guides'
ORDER = ['islington', 'barnet', 'hampstead', 'hackney', 'camden', 'haringey', 'tottenham', 'enfield', 'walthamstow', 'stratford',
         'westminster', 'kensington', 'city-of-london', 'hammersmith', 'ealing', 'wembley', 'harrow', 'greenwich', 'lewisham',
         'wimbledon', 'croydon', 'bromley', 'ilford', 'romford', 'loughton', 'cheshunt', 'watford', 'st-albans', 'brentwood']
esc = lambda s: html.escape(s, quote=True)
read = lambda p: open(p, encoding='utf-8').read()
def write(p, s):
    with open(p, 'w', encoding='utf-8') as f: f.write(s)
today = lambda: dt.date.today()
nice = lambda d: f"{d.day} {d:%B %Y}"
day = dt.date.fromisoformat
plain = lambda h: html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()
def once(s, pattern, new, flags=re.S):
    out, n = re.subn(pattern, lambda m: new, s, count=1, flags=flags)
    if n != 1: sys.exit(f'The page layout has changed: could not find {pattern[:70]!r}')
    return out
load = lambda: [json.loads(read(p)) for p in sorted(glob.glob('articles/*.json'))]

def area(slug):
    h = read(f'{SITE}/areas/{slug}.html')
    name = html.unescape(re.search(r'<span aria-current="page">([^<]+)</span>', h)[1])
    img = re.search(r'<figure class="area-photo"><img src="([^"]+)" alt="([^"]*)" width="(\d+)" height="(\d+)"', h)
    credit = re.search(r'<span class="area-photo-credit">(.*?)</span></figcaption>', h, re.S)
    return dict(name=name, img=img[1], alt=img[2], credit=credit[1] if credit else '')

def check(a):
    bad = []
    for k in ('area', 'slug', 'title', 'description', 'date', 'checked', 'body', 'sources'):
        if not a.get(k): bad.append(f'"{k}" is missing')
    if bad: return bad
    if not re.fullmatch(r'[a-z0-9-]{5,70}', a['slug']): bad.append('slug: small letters, numbers and dashes only')
    if not os.path.exists(f"{SITE}/areas/{a['area']}.html"): bad.append(f"no area page called {a['area']}")
    if os.path.exists(f"{SITE}/moving-advice/{a['slug']}.html") and not os.path.exists(f"articles/{a['slug']}.json"): bad.append('that slug belongs to one of the original guides')
    if any(o['area'] == a['area'] and o['slug'] != a['slug'] for o in load()): bad.append('this area already has a guide: update it, do not add a second')
    if len(a['title']) > 75: bad.append('title is over 75 characters')
    if not 90 <= len(a['description']) <= 165: bad.append(f"description is {len(a['description'])} characters, aim for 90 to 165")
    words = len(plain(a['body']).split())
    if not 400 <= words <= 1300: bad.append(f'body is {words} words, aim for 400 to 1300')
    if len(re.findall(r'<h2 id="[a-z0-9-]+">', a['body'])) < 3 or len(re.findall('<h2', a['body'])) != len(re.findall(r'<h2 id="[a-z0-9-]+">', a['body'])): bad.append('body needs at least 3 <h2 id="..."> headings, each with an id')
    odd = set(re.findall(r'<\s*([a-zA-Z0-9]+)', a['body'])) - {'p', 'h2', 'h3', 'ul', 'ol', 'li', 'strong', 'a', 'blockquote'}
    if odd or re.search(r'\son\w+\s*=|javascript:', a['body'], re.I): bad.append(f'body uses tags that are not allowed: {sorted(odd)}')
    text = json.dumps(a, ensure_ascii=False)
    if '—' in text or '–' in text: bad.append('has a long dash: use a comma or full stop')
    if len(a['sources']) < 2 or any(not s[1].startswith('https://') for s in a['sources']): bad.append('needs at least 2 sources with https links')
    if not any('.gov.uk' in s[1] or 'tfl.gov.uk' in s[1] for s in a['sources']): bad.append('needs an official source, such as the council')
    for u in a.get('updates', []):
        if not all(u.get(k) for k in ('text', 'until', 'url')): bad.append('each update needs text, until and url'); continue
        if '<' in u['text'] or not u['url'].startswith('https://'): bad.append('update text is plain words and its url starts https://')
        if day(u['until']) > today() + dt.timedelta(400): bad.append('an update runs more than a year ahead')
    for l in re.findall(r'href="([^"]+)"', a['body']):
        if l.startswith('https://') or l.startswith('#quote'): continue
        if not os.path.exists(os.path.normpath(f'{SITE}/moving-advice/{l.split("#")[0]}')): bad.append(f'link goes nowhere: {l}')
    if day(a['date']) > today() or day(a['checked']) > today(): bad.append('a date is in the future')
    return bad

def body(a):
    live = [u for u in a.get('updates', []) if day(u['until']) >= today()]
    b = a['body']
    if live:
        b += '\n<h2 id="local-updates">Local updates that could affect your move</h2>\n<ul>' + ''.join(f'<li>{esc(u["text"])} <a href="{esc(u["url"])}" target="_blank" rel="noopener">Check the latest</a></li>' for u in live) + '</ul>\n<p>Dates for works often change, so look again the day before you move.</p>'
    return b + f'\n<h2 id="where-we-checked">Where we checked</h2>\n<p>Last checked on {nice(day(a["checked"]))}. Rules and prices can change, so confirm with the council before you book.</p>\n<ul>' + ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in a['sources']) + '</ul>\n'

def build(a):
    A, slug, b, t, d = area(a['area']), a['slug'], body(a), a['title'], a['description']
    page, when = f'{URL}/moving-advice/{slug}', day(a['date']); mins = max(2, round(len(plain(b).split()) / 200)); image = f"{URL}/areas/{A['img']}"
    h = read(TEMPLATE)
    h = once(h, r'<title>.*?</title>', f'<title>{esc(t)} | TrustMoves</title>')
    for tag, val in (('name="description"', d), ('property="og:title"', t), ('property="og:description"', d), ('property="og:url"', page), ('property="og:image"', image)):
        h = once(h, rf'<meta {tag} content="[^"]*">', f'<meta {tag} content="{esc(val)}">')
    h = once(h, r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{page}">')
    ld = lambda o: '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + '</script>'
    h = once(h, r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"BlogPosting".*?</script>', ld({'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': t, 'description': d, 'datePublished': a['date'], 'dateModified': a['checked'], 'image': image, 'about': {'@type': 'Place', 'name': A['name']}, 'mainEntityOfPage': page, 'author': {'@type': 'Organization', 'name': 'TrustMoves'}, 'publisher': {'@id': URL + '/#business'}}))
    h = once(h, r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"BreadcrumbList".*?</script>', ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate([('Home', URL + '/'), ('Moving advice', URL + '/moving-advice'), (t, page)])]}))
    changed = f' · Updated {nice(day(a["checked"]))}' if a['checked'] != a['date'] else ''
    h = once(h, r'<span aria-current="page">Flats and access</span></nav>.*?</div></section>', f'<span aria-current="page">{CAT}</span></nav><p class="adv-meta adv-meta-light"><span class="adv-cat">{CAT}</span> {mins} min read · {nice(when)}{changed}</p><h1>{esc(t)}</h1><p class="lead">{esc(d)}</p></div></section>')
    credit = f'<p class="adv-credit" style="font-size:.85rem;margin:.6rem 0 0;color:#4a5878">{A["credit"]}</p>' if A['credit'] else ''
    h = once(h, r'<div class="wrap adv-post-img"><img [^>]*></div>', f'<div class="wrap adv-post-img"><img src="../areas/{A["img"]}" alt="{A["alt"]}" width="1200" height="800">{credit}</div>')
    toc = ''.join(f'<li><a href="#{i}" data-toc="{i}">{n}</a></li>' for i, n in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', b))
    h = once(h, r'(?<=<p class="adv-toc-title">On this page</p><ol>).*?(?=</ol>)', toc)
    h = once(h, r'(?<=<article class="prose">).*?(?=<div class="adv-end">)', b)
    h = once(h, r'(?<=class="adv-share btn btn-outline" data-url=")[^"]*', page)
    write(f'{SITE}/moving-advice/{slug}.html', h)
    # the area's own page links to its guide
    p = f"{SITE}/areas/{a['area']}.html"; s = re.sub(r'<!--guide-->.*?<!--/guide-->', '', read(p), flags=re.S)
    i = s.index('Before moving day'); j = s.index('</ol>', i) + 5
    write(p, s[:j] + f'<!--guide--><p style="margin-top:1.5rem"><a class="btn btn-outline" href="../moving-advice/{slug}.html">Read our {esc(A["name"])} moving guide</a></p><!--/guide-->' + s[j:])
    return dict(a, name=A['name'], img=A['img'], alt=A['alt'], mins=mins, html=b)

def index(done):
    """The Moving advice page and the sitemap, rebuilt for all guides, newest first."""
    done = sorted(done, key=lambda a: (a['date'], a['slug']), reverse=True); p = f'{SITE}/moving-advice.html'
    s = re.sub(r'<!--guides-->.*?<!--/guides-->', '', read(p), flags=re.S)
    cards = ''.join(f'<li class="adv-item" data-cat="{CATID}" data-text="{esc((a["title"] + " " + a["description"] + " " + CAT + " " + plain(a["html"])).lower())}"><a class="adv-card" href="moving-advice/{a["slug"]}.html"><span class="adv-card-img"><img src="areas/{a["img"].replace(".webp", "-card.webp")}" alt="{a["alt"]}" width="600" height="375" loading="lazy"></span><span class="adv-card-body"><span class="adv-meta"><span class="adv-cat">{CAT}</span> {a["mins"]} min read</span><span class="adv-card-title">{esc(a["title"])}</span><span class="adv-desc">{esc(a["description"])}</span><span class="adv-date">{nice(day(a["date"]))}</span></span></a></li>' for a in done)
    i = s.index('<ul class="adv-grid">') + len('<ul class="adv-grid">'); s = s[:i] + f'<!--guides-->{cards}<!--/guides-->' + s[i:]
    s = re.sub(rf'<button type="button" role="tab" class="area-tab" aria-selected="false" data-cat="{CATID}">.*?</button>', '', s, flags=re.S)
    total = len(re.findall(r'class="[^"]*\badv-item\b', s))
    s = once(s, r'(?<=data-cat="all">)All <span>\d+</span></button>', f'All <span>{total}</span></button><button type="button" role="tab" class="area-tab" aria-selected="false" data-cat="{CATID}">{CAT} <span>{len(done)}</span></button>')
    m = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@type":"Blog",.*?)</script>', s, re.S); blog = json.loads(m[1]); mine = {f"{URL}/moving-advice/{a['slug']}" for a in done}
    blog['blogPost'] = [{'@type': 'BlogPosting', 'headline': a['title'], 'url': f"{URL}/moving-advice/{a['slug']}", 'datePublished': a['date']} for a in done] + [x for x in blog['blogPost'] if x['url'] not in mine]
    s = s[:m.start(1)] + json.dumps(blog, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + s[m.end(1):]; write(p, s)
    # read by the hub, to show how this automation is going
    write(f'{SITE}/moving-advice/guides.json', json.dumps([{'title': a['title'], 'area': a['name'], 'url': f"{URL}/moving-advice/{a['slug']}", 'date': a['date'], 'checked': a['checked']} for a in done], ensure_ascii=False))
    p = f'{SITE}/sitemap-0.xml'; x = read(p)
    for u in mine: x = re.sub(rf'<url><loc>{re.escape(u)}</loc>.*?</url>', '', x)
    write(p, x.replace('</urlset>', ''.join(f"<url><loc>{URL}/moving-advice/{a['slug']}</loc><lastmod>{a['checked']}</lastmod></url>" for a in done) + '</urlset>'))

def due():
    have = {a['area']: a for a in load()}
    for s in ORDER:
        if s not in have: return s, 'new', None
    old = min(have.values(), key=lambda a: a['checked']); return old['area'], 'refresh', old['slug']

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'next':
        s, kind, slug = due(); print(json.dumps({'area': s, 'name': area(s)['name'], 'job': 'write a new guide' if kind == 'new' else f'refresh articles/{slug}.json', 'last_guide': max((a['date'] for a in load()), default=None), 'guides_so_far': len(load())}))
    elif cmd == 'publish' and len(sys.argv) == 3:
        a = json.loads(read(sys.argv[2]))
        if os.path.normpath(sys.argv[2]) != f"articles/{a.get('slug')}.json": sys.exit('Save it as articles/<slug>.json first.')
        bad = check(a)
        if bad: sys.exit('Not published:\n- ' + '\n- '.join(bad))
        index([build(x) for x in load()]); print(f"Built {URL}/moving-advice/{a['slug']}")
    elif cmd == 'tidy':
        if load(): index([build(x) for x in load()])
        print('Tidied.')
    else: sys.exit(__doc__)
