"""Build the Orbis Napoleonicus encyclopedia (static multipage PWA).
Usage: python3 -I build.py <sources dir> <out dir>"""
import html, json, os, re, shutil, subprocess, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_tl import parse
from content import ERAS, EVENTS, MAPS, MAP_ALIAS, LONG_NAME, TL_ALIAS, EXTRA_COUNTRIES, NATION_SHEETS
import nation
import docx, unicodedata
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/onbuild'
os.makedirs(TMP, exist_ok=True)
os.makedirs(f'{OUT}/img/maps', exist_ok=True)
E = html.escape
EMOJI = re.compile('[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF️‍⭐⬆↔-⇿]')


def md(path, fmt):
    subprocess.run(['pandoc', path, '-t', fmt, '--wrap=none', '-o', f'{TMP}/x'], check=True)
    return open(f'{TMP}/x', encoding='utf-8').read()


# ---------- data ----------
subprocess.run(['pandoc', f'{SRC}/Timeline.odt', '-t', 'markdown', '--wrap=none', '-o', f'{TMP}/tl.md'], check=True)
ENTRIES = parse(f'{TMP}/tl.md')
seen = {}
for e in ENTRIES:  # unique ids
    n = seen.get(e['id'], 0)
    seen[e['id']] = n + 1
    if n:
        e['id'] += f'-{n + 1}'
for e in ENTRIES:
    e['era'] = next(x for x in ERAS if x['start'] <= e['start'] <= x['end'] or (x is ERAS[-1]))
    if e['start'] < ERAS[0]['start']:
        e['era'] = ERAS[0]

EV = {v['slug']: v for v in EVENTS}
for v in EVENTS:
    v['rx'] = [re.compile(p.lstrip('~')) for p in v['patterns']]
    v['lrx'] = [re.compile(p) for p in v['patterns'] if not p.startswith('~')]
    v['chron'] = []
for e in ENTRIES:
    for v in EVENTS:
        if not (v['years'][0] <= e['start'] <= v['years'][1]):
            continue
        whole = e['label'] in v.get('whole', [])
        items = [i for i in e['items'] if whole or any(r.search(i) for r in v['rx'])]
        if items:
            v['chron'].append((e, items))
for v in EVENTS:
    s = int(re.search(r'\d{4}', v['dates']).group())
    v['era'] = next(x for x in ERAS if x['start'] <= s <= x['end'])


def linkify(text, entry_year, skip=None):
    """Escape a Timeline item and link the first mention of each event."""
    spans = []
    for v in EVENTS:
        if v['slug'] == skip or not (v['years'][0] <= entry_year <= v['years'][1]):
            continue
        for r in v['lrx']:
            m = r.search(text)
            if m:
                spans.append((m.start(), m.end(), v['slug']))
                break
    spans.sort()
    out, pos = [], 0
    for a, b, slug in spans:
        if a < pos:
            continue
        out.append(E(text[pos:a]))
        out.append(f'<a href="event-{slug}.html">{E(text[a:b])}</a>')
        pos = b
    out.append(E(text[pos:]))
    return ''.join(out)


def link_titles(h, name=None):
    # Link mentions of other events, once each, outside tags
    for v in EVENTS:
        if name and v.get('doc') == name:
            continue
        for title in {v['title'], v['title'].replace('The ', '')}:
            pat = re.compile(r'(?<![\w>])(' + re.escape(title) + r')(?![\w<])')
            m = None
            for mm in pat.finditer(h):
                before = h[:mm.start()]
                if before.rfind('<a ') <= before.rfind('</a>') and before.rfind('<') < before.rfind('>') + 1 and not re.search(r'<h[234][^>]*>[^<]*$', before):
                    m = mm
                    break
            if m:
                h = h[:m.start()] + f'<a href="event-{v["slug"]}.html">{m.group(1)}</a>' + h[m.end():]
                break
    return h


def lore_html(name, drop):
    src = f'{SRC}/Lore/{name}.docx'
    text = md(src, 'markdown')
    text = re.sub(r'^#+ Notes de révision.*', '', text, flags=re.S | re.M)
    text = re.sub(r'\s*\*\*\\\[H\d+\\\]\*\*', '', text)
    text = re.sub(r'^\*Version 2 \(draft\).*$', '', text, flags=re.M)
    text = re.sub(r'\)(?=[A-Z][a-z])', ')\n\n', text)
    text = re.sub(r'^(\S+ Moon Landing: July 20, 1969) ', r'\1\n\n', text, flags=re.M)
    blocks = [b for b in re.split(r'\n\s*\n', text.strip()) if b.strip()][drop:]
    out, listmode = [], False
    for b in blocks:
        s = b.strip()
        if '\n' in s or re.match(r'^([-*] |\d+\. |#|>|\||```|<)', s):
            out.append(EMOJI.sub('', b))
            listmode = False
            continue
        tick = s.startswith('✅')
        emo = bool(EMOJI.match(s)) and not tick
        s = EMOJI.sub('', s).strip()
        plain = s.replace('**', '').strip()
        allbold = s.startswith('**') and s.endswith('**') and s.count('**') == 2
        short = len(plain) < 95 and not re.search(r'[.;,!?"]$', plain)
        if tick:
            out.append('- ' + s)
        elif (emo or allbold) and len(plain) < 110:
            out.append('### ' + plain.rstrip(':'))
            listmode = plain.endswith(':')
            continue
        elif listmode and len(plain) < 110:
            out.append('- ' + s)
            continue
        elif short and not plain.endswith(':'):
            out.append('### ' + plain)
        else:
            out.append(s)
        listmode = plain.endswith(':')
    # pandoc needs list items of one list to be adjacent
    text = '\n\n'.join(out)
    text = re.sub(r'(?m)^(- .*)\n\n(?=- )', r'\1\n', text)
    out = [text]
    open(f'{TMP}/lore.md', 'w', encoding='utf-8').write('\n\n'.join(out))
    h = md(f'{TMP}/lore.md', 'html')
    h = re.sub(r'<h1 id="[^"]*">', '<h2>', h).replace('</h1>', '</h2>')
    h = re.sub(r'<h2 id="[^"]*">', '<h2>', h)
    h = re.sub(r'<h3 id="[^"]*">', '<h3>', h)
    h = re.sub(r'<h4 id="[^"]*">', '<h4>', h)
    h = h.replace('<!-- -->', '').replace('--', '–')
    h = re.sub(r'<hr\s*/?>', '', h)
    return link_titles(h, name)


# ---------- images ----------
def img(src, dst, w, q=82):
    im = Image.open(src)
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if dst.endswith('.webp'):
        im.save(dst, 'WEBP', quality=q, method=5)
    else:
        im.convert('RGBA').save(dst, 'PNG', optimize=True)

logo = f'{SRC}/logo.png'
img(logo, f'{OUT}/img/logo.webp', 480)
for s in (192, 512):
    Image.open(logo).convert('RGBA').resize((s, s), Image.LANCZOS).save(f'{OUT}/img/icon-{s}.png')
Image.open(logo).convert('RGBA').resize((64, 64), Image.LANCZOS).save(f'{OUT}/img/favicon.png')
MAPINFO = {}
for y in MAPS:
    p = f'{SRC}/map/nl2 1816.png' if y == 1816 else f'{SRC}/map/nl2 map {y}.png'
    dst = f'{OUT}/img/maps/map-{y}.webp'
    if not os.path.exists(dst):
        img(p, dst, 3000, 80)
    lp = f'{SRC}/map/nl2 1816 legend.json' if y == 1816 else f'{SRC}/map/nl2 legend {y}.json'
    g = json.load(open(lp, encoding='utf-8'))['groups']
    MAPINFO[y] = sorted(((v['label'], c) for c, v in g.items()), key=lambda t: t[0].lower())
for x in ERAS:
    inside = [y for y in MAPS if x['start'] <= y <= x['end']]
    x['maps'] = inside or [min((y for y in MAPS if y > x['end']), default=MAPS[-1])]

# ---------- page shell ----------
NAV = [('timeline.html', 'Timeline'), ('eras.html', 'Eras'), ('events.html', 'Events'), ('countries.html', 'Countries'), ('maps.html', 'Maps'), ('about.html', 'About')]


def page(fname, title, body, desc, active=''):
    nav = ''.join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV)
    full = 'Orbis Napoleonicus' if fname == 'index.html' else f'{title} – Orbis Napoleonicus'
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="claude:search" content="An encyclopedia of Orbis Napoleonicus, an alternate history in which Napoleon does not invade Russia in 1812 and France dominates the world until 2025. Readers browse a chronological timeline by era, event articles on wars and treaties, and historical maps, in a navy and gold imperial style. Similar to a wiki or alternate-history encyclopedia.">
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#14244b">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="img/favicon.png">
<link rel="apple-touch-icon" href="img/icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top"><div class="bar">
<a class="brand" href="index.html"><img src="img/logo.webp" alt="" width="40" height="40"><span>Orbis Napoleonicus</span></a>
<nav class="scroll">{nav}</nav>
</div></header>
<main>
{body}
</main>
<footer class="foot"><div class="wrap">
<p><strong>Orbis Napoleonicus</strong> · An alternate history, MDCCCXII–MMXXV. Everything on this site after 1812 is fiction.</p>
<p><a href="timeline.html">Timeline</a> · <a href="eras.html">Eras</a> · <a href="events.html">Events</a> · <a href="countries.html">Countries</a> · <a href="maps.html">Maps</a> · <a href="about.html">About</a></p>
</div></footer>
<script src="app.js"></script>
</body>
</html>
'''
    open(f'{OUT}/{fname}', 'w', encoding='utf-8').write(doc)


def entry_html(e, items=None, skip=None, show_era=False):
    items = items or e['items']
    lis = ''.join(f'<li>{linkify(i, e["start"], skip)}</li>' for i in items)
    era = f'<a class="tag" href="era-{e["era"]["slug"]}.html">{E(e["era"]["title"])}</a>' if show_era else ''
    return f'<li class="ent" id="{e["id"]}"><a class="yr" href="timeline.html#{e["id"]}">{E(e["label"])}</a><div><ul>{lis}</ul>{era}</div></li>'


def era_range(x):
    return f'{x["start"]}–{x["end"]}'


def ribbon(active=None):
    total = ERAS[-1]['end'] - ERAS[0]['start'] + 1
    segs = ''.join(
        f'<a href="era-{x["slug"]}.html" style="flex:{x["end"] - x["start"] + 1}"{" aria-current=page" if x is active else ""} title="{E(x["title"])}, {era_range(x)}"><b>{x["start"]}</b><span>{E(x["title"])}</span></a>'
        for x in ERAS)
    return f'<nav class="ribbon" aria-label="Eras">{segs}</nav>'


def figure_map(y, caption=''):
    return f'<figure class="map"><a href="map-{y}.html"><img src="img/maps/map-{y}.webp" alt="Political map of the world in {y}" loading="lazy"></a><figcaption>{E(caption or f"The world in {y}")} · <a href="map-{y}.html">Map and legend</a></figcaption></figure>'


def ev_card(v):
    return f'<a class="card" href="event-{v["slug"]}.html"><small>{E(v["kind"])} · {E(v["dates"])}</small><strong>{E(v["title"])}</strong><span>{E(v["lede"])}</span></a>'


# ---------- home ----------
featured = ['divergence-of-1812', 'treaty-of-vienna', 'american-civil-war', 'great-european-war', 'projet-lune', 'fall-of-the-nationalist-bloc']
body = f'''
<section class="hero"><div class="wrap hero-in">
<img class="hero-logo" src="img/logo.webp" alt="Orbis Napoleonicus emblem: a golden imperial eagle on a globe" width="480" height="480">
<div>
<h1>Orbis Napoleonicus</h1>
<p class="lede">An encyclopedia of the world in which Napoleon did not march on Moscow. In 1812 the Emperor chose his alliances over Russia; two centuries later, the French Empire, the Confederate States and a Europe united under French leadership have written a different history.</p>
<p class="cta"><a class="btn" href="timeline.html">Read the timeline</a> <a class="btn ghost" href="event-divergence-of-1812.html">Start at the divergence</a></p>
</div></div></section>
<section class="band"><div class="wrap">
<h2>Eight eras, 1804 to 2025</h2>
{ribbon()}
</div></section>
<section class="wrap">
<h2>Turning points</h2>
<div class="cards">{''.join(ev_card(EV[s]) for s in featured)}</div>
<p><a href="events.html">All {len(EVENTS)} event articles</a></p>
</section>
<section class="wrap split">
<div>
<h2>The world in 2025</h2>
<p>The French Empire is a constitutional monarchy under Napoleon VII; the Federal Republic of Germany has recovered the Rhineland and Baden; the United States has been whole again since 2005; Russia and China are democracies. Explore the political map of every period from 1816 onwards.</p>
<p><a href="maps.html">Open the atlas</a></p>
</div>
{figure_map(2025)}
</section>
'''
page('index.html', 'Home', body, 'Encyclopedia of Orbis Napoleonicus, an alternate history where France wins in 1812.')

# ---------- timeline ----------
parts = []
for x in ERAS:
    es = [e for e in ENTRIES if e['era'] is x]
    parts.append(f'<section class="era-block" id="{x["slug"]}"><h2><a href="era-{x["slug"]}.html">{E(x["title"])}</a> <small>{era_range(x)}</small></h2><ol class="tl">{"".join(entry_html(e) for e in es)}</ol></section>')
body = f'''
<section class="head"><div class="wrap">
<h1>Timeline</h1>
<p class="lede">Every dated event of Orbis Napoleonicus from 1804 to 2025, grouped by era. Underlined names open the full article.</p>
<div class="tools"><label for="q">Filter the timeline</label><input id="q" type="search" placeholder="A name, a country, a year…" autocomplete="off"><span id="count" aria-live="polite"></span></div>
{ribbon()}
</div></section>
<div class="wrap">{"".join(parts)}</div>
'''
page('timeline.html', 'Timeline', body, 'Complete chronology of Orbis Napoleonicus, 1804–2025.', 'timeline.html')

# ---------- eras ----------
body = '<section class="head"><div class="wrap"><h1>Eras</h1><p class="lede">The history of Orbis Napoleonicus in eight periods, from the coronation of 1804 to the present day.</p>' + ribbon() + '</div></section><div class="wrap eras">' + ''.join(
    f'<a class="era-card" href="era-{x["slug"]}.html"><img src="img/maps/map-{x["maps"][0]}.webp" alt="" loading="lazy"><div><small>{era_range(x)}</small><strong>{E(x["title"])}</strong><span>{E(x["lede"])}</span></div></a>' for x in ERAS) + '</div>'
page('eras.html', 'Eras', body, 'The eight eras of Orbis Napoleonicus.', 'eras.html')

for i, x in enumerate(ERAS):
    es = [e for e in ENTRIES if e['era'] is x]
    evs = [v for v in EVENTS if v['era'] is x or (v['years'][0] <= x['end'] and v['years'][1] >= x['start'] and v['kind'] in ('Theme', 'Conflict'))]
    prev = f'<a href="era-{ERAS[i-1]["slug"]}.html">← {E(ERAS[i-1]["title"])}</a>' if i else '<span></span>'
    nxt = f'<a href="era-{ERAS[i+1]["slug"]}.html">{E(ERAS[i+1]["title"])} →</a>' if i < len(ERAS) - 1 else '<span></span>'
    maps = ''.join(figure_map(y, f'The world in {y}') for y in x['maps'])
    body = f'''
<section class="head"><div class="wrap">
<p class="crumb"><a href="eras.html">Eras</a> · {era_range(x)}</p>
<h1>{E(x["title"])}</h1>
<p class="lede">{E(x["lede"])}</p>
{ribbon(x)}
</div></section>
<div class="wrap split">
<article class="prose">{"".join(f"<p>{E(p)}</p>" for p in x["intro"])}
{"<h2>Articles</h2><div class='cards small'>" + "".join(ev_card(v) for v in evs) + "</div>" if evs else ""}
</article>
<div>{maps}</div>
</div>
<section class="wrap"><h2>Chronology, {era_range(x)}</h2><ol class="tl">{"".join(entry_html(e) for e in es)}</ol>
<nav class="pager">{prev}{nxt}</nav></section>
'''
    page(f'era-{x["slug"]}.html', x['title'], body, x['lede'], 'eras.html')

# ---------- events ----------
body = '<section class="head"><div class="wrap"><h1>Events</h1><p class="lede">Wars, treaties and turning points of Orbis Napoleonicus, in chronological order.</p></div></section><div class="wrap">' + ''.join(
    f'<h2 class="era-h"><a href="era-{x["slug"]}.html">{E(x["title"])}</a> <small>{era_range(x)}</small></h2><div class="cards">{"".join(ev_card(v) for v in EVENTS if v["era"] is x)}</div>'
    for x in ERAS if any(v['era'] is x for v in EVENTS)) + '</div>'
page('events.html', 'Events', body, 'Event articles of Orbis Napoleonicus.', 'events.html')

for v in EVENTS:
    x = v['era']
    if v.get('doc'):
        art = lore_html(v['doc'], v.get('drop', 0))
        src = f'Lore: {v["doc"]}'
    else:
        art = ''.join(f'<p>{E(p)}</p>' for p in v['overview'])
        src = 'Timeline'
    chron = ''.join(entry_html(e, items, v['slug'], True) for e, items in v['chron'])
    rel = ''.join(ev_card(EV[s]) for s in v.get('related', []) if s in EV)
    mp = min(MAPS, key=lambda y: abs(y - int(re.search(r'\d{4}', v['dates']).group())) + (0 if y >= int(re.search(r'\d{4}', v['dates']).group()) else 0.5))
    body = f'''
<section class="head"><div class="wrap">
<p class="crumb"><a href="events.html">Events</a> · <a href="era-{x["slug"]}.html">{E(x["title"])}</a></p>
<h1>{E(v["title"])}</h1>
<p class="lede">{E(v["lede"])}</p>
</div></section>
<div class="wrap split">
<article class="prose">{art}</article>
<aside>
<dl class="info"><dt>Date</dt><dd>{E(v["dates"])}</dd><dt>Type</dt><dd>{E(v["kind"])}</dd><dt>Era</dt><dd><a href="era-{x["slug"]}.html">{E(x["title"])}</a></dd><dt>Source</dt><dd>{E(src)}</dd></dl>
{figure_map(mp, f"The world in {mp}")}
</aside>
</div>
<section class="wrap">
{"<h2>In the timeline</h2><ol class='tl'>" + chron + "</ol>" if chron else ""}
{"<h2>See also</h2><div class='cards small'>" + rel + "</div>" if rel else ""}
</section>
'''
    page(f'event-{v["slug"]}.html', v['title'], body, v['lede'], 'events.html')


# ---------- countries (List of Leaders 2025) ----------
def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

_d = docx.Document(f'{SRC}/Leaders/List of Leaders 2025.docx')
COUNTRIES, _sec = [], None
for el in _d.element.body.iterchildren():
    tag = el.tag.split('}')[1]
    if tag == 'p':
        p = Paragraph(el, _d)
        if p.style.name.startswith('Heading') and p.text.strip():
            _sec = p.text.strip()
    elif tag == 'tbl':
        t = Table(el, _d)
        hdr = [c.text.strip() for c in t.rows[0].cells]
        for r in t.rows[1:]:
            row = dict(zip(hdr, [re.sub(r'\s+', ' ', c.text).strip() for c in r.cells]))
            if row.get('Name'):
                row['region'] = _sec
                COUNTRIES.append(row)
for x in EXTRA_COUNTRIES:
    COUNTRIES.append(dict(x, extra=True))
BYNAME = {}
for c in COUNTRIES:
    c['display'] = LONG_NAME.get(c['Name'], c['Name'])
    c['slug'] = slugify(c['display'])
    BYNAME[c['Name']] = c
    pats = TL_ALIAS.get(c['Name'], [r'\b' + re.escape(c['Name']) + r'\b'])
    if c['display'] != c['Name'] and c['Name'] not in TL_ALIAS:
        pats = pats + [re.escape(c['display'])]
    c['rx'] = [re.compile(x) for x in pats]
    c['chron'] = []
    for e in ENTRIES:
        its = [i for i in e['items'] if any(r.search(i) for r in c['rx'])]
        if its:
            c['chron'].append((e, its))
g25 = json.load(open(f'{SRC}/map/nl2 legend 2025.json', encoding='utf-8'))['groups']
for col, v in g25.items():
    c = BYNAME.get(MAP_ALIAS.get(v['label'], v['label']))
    if c:
        c['color'] = col
MAP_ONLY_2025 = sorted(v['label'] for v in g25.values() if MAP_ALIAS.get(v['label'], v['label']) not in BYNAME)
LDR_ONLY_2025 = sorted(c['Name'] for c in COUNTRIES if 'color' not in c)


def country_of(label):
    return BYNAME.get(MAP_ALIAS.get(label, label))


REGIONS = []
for c in COUNTRIES:
    if c['region'] not in REGIONS:
        REGIONS.append(c['region'])


def sw(col):
    return f'<i class="sw" style="background:{E(col)}"></i>' if col else '<i class="sw none"></i>'


rows = ''
for rg in REGIONS:
    cs = sorted((c for c in COUNTRIES if c['region'] == rg), key=lambda c: c['display'])
    trs = ''.join(
        f'<tr><td>{sw(c.get("color"))}<a href="country-{c["slug"]}.html">{E(c["display"])}</a></td>'
        f'<td>{E(c.get("Capital", ""))}</td><td>{E(c.get("Leader", ""))}</td><td>{E(c.get("Political Status", ""))}</td></tr>'
        for c in cs)
    rows += (f'<h2 id="{slugify(rg)}">{E(rg)} <small>{len(cs)}</small></h2><table class="stack ctab"><thead><tr>'
             f'<th>Country</th><th>Capital</th><th>Head of state</th><th>Government</th></tr></thead><tbody>{trs}</tbody></table>')
jump = ' · '.join(f'<a href="#{slugify(rg)}">{E(rg)}</a>' for rg in REGIONS)
body = (f'<section class="head"><div class="wrap"><h1>Countries</h1><p class="lede">The {len(COUNTRIES)} states of the world in 2025, '
        f'with their capital, head of state and form of government. The colour is the one each state has on the '
        f'<a href="map-2025.html">2025 map</a>.</p>'
        f'<div class="tools"><label for="cq">Find a country</label><input id="cq" type="search" placeholder="A country, a capital, a leader…" autocomplete="off"></div>'
        f'<p class="scroll jump">{jump}</p></div></section><div class="wrap">{rows}</div>')
page('countries.html', 'Countries', body, 'The states of Orbis Napoleonicus in 2025.', 'countries.html')

for c in COUNTRIES:
    est = c.get('Established', '')
    info = [('Region', E(c['region'])), ('Capital', E(c.get('Capital', ''))), ('Head of state', E(c.get('Leader', ''))),
            ('Head of government', E(c.get('Head of Government', ''))), ('Government', E(c.get('Political Status', ''))),
            ('Established', E(est)), ('Category', E(c.get('Status', ''))),
            ('On the 2025 map', sw(c.get('color')) + ('<a href="map-2025.html">see the map</a>' if c.get('color') else 'not shown separately'))]
    info = ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in info if v)
    chron = ''.join(entry_html(e, its, None, True) for e, its in c['chron'])
    hos, hog = c.get('Leader', ''), c.get('Head of Government', '')
    gov = c.get('Political Status', '').lower()
    art = 'an' if gov[:1] in 'aeiou' else 'a'
    summary = f'{c["display"]} is {art} {gov} in {c["region"]}' + (f', with its capital at {c["Capital"]}' if c.get('Capital') else '') + '.'
    if hos:
        summary += f' In 2025 its head of state is {hos}' + (f', and its head of government {hog}' if hog and hog != hos else '') + '.'
    if est:
        summary += f' The state in its current form dates from {est}.'
    tl = ("<h2>In the timeline</h2><ol class='tl'>" + chron + "</ol>") if chron else "<p class='small'>The timeline does not mention this country yet.</p>"
    if c['Name'] in NATION_SHEETS:
        cfgn = NATION_SHEETS[c['Name']]
        box, art, fields = nation.render(c, cfgn, SRC, OUT, HERE, TMP, link_titles)
        fam_links = ' · '.join(f'<a href="person-{nation._slug(d)}.html">{E(d)}</a>' for d in cfgn.get('family_docs', []) if os.path.exists(f'{SRC}/{cfgn.get("family_dir", "")}/{d}.odt'))
        if fam_links:
            art = art.replace('<div class="rulers">', f'<p>Imperial family: {fam_links}</p><div class="rulers">', 1)
        tlh = ("<details class='tl-all'><summary><h2>In the timeline <small>" + str(len(c['chron'])) + " entries</small></h2></summary><ol class='tl'>" + chron + "</ol></details>") if chron else ''
        body = (f'<section class="head"><div class="wrap"><p class="crumb"><a href="countries.html">Countries</a> · '
                f'<a href="countries.html#{slugify(c["region"])}">{E(c["region"])}</a></p><h1>{E(c["display"])}</h1>'
                f'<p class="lede">{E(fields.get("Official Name", ""))}</p></div></section>'
                f'<div class="wrap nation">{box}<article class="prose"><p class="intro">{E(summary)}</p>{art}{tlh}'
                f'{figure_map(2025, "The world in 2025")}<p class="small">Sources: {E(c["Name"])} country sheet; List of Leaders 2025; Timeline.</p></article></div>')
    else:
        body = (f'<section class="head"><div class="wrap"><p class="crumb"><a href="countries.html">Countries</a> · '
                f'<a href="countries.html#{slugify(c["region"])}">{E(c["region"])}</a></p><h1>{E(c["display"])}</h1></div></section>'
                f'<div class="wrap split"><article class="prose"><p>{E(summary)}</p>{tl}</article>'
                f'<aside><dl class="info">{info}</dl>{figure_map(2025, "The world in 2025")}<p class="small">{'Source: 2025 map. Not yet in the List of Leaders 2025: leaders and dates are provisional.' if c.get('extra') else 'Source: List of Leaders 2025.'}</p></aside></div>')
    page(f'country-{c["slug"]}.html', c['display'], body, f'{c["display"]} in Orbis Napoleonicus, 2025.', 'countries.html')


# ---------- people (rulers and family of nations with a detailed sheet) ----------
for cname, cfg in NATION_SHEETS.items():
    ctry = BYNAME[cname]
    fam = cfg.get('family_dir')
    if not fam:
        continue
    rulers = cfg.get('_rulers', [])
    extras = [(d, nation._slug(d)) for d in cfg.get('family_docs', []) if os.path.exists(f'{SRC}/{fam}/{d}.odt')]
    see_also = ' · '.join(f'<a href="person-{s}.html">{E(d)}</a>' for d, s in extras)
    for i, (name, dates, desc, pic) in enumerate(rulers):
        p = f'{SRC}/{fam}/{name}.odt'
        if not os.path.exists(p):
            continue
        _, sub, h = nation.doc_html(p, TMP, link_titles)
        prev = f'<a href="person-{nation._slug(rulers[i-1][0])}.html">← {E(rulers[i-1][0])}</a>' if i else '<span></span>'
        nxt = f'<a href="person-{nation._slug(rulers[i+1][0])}.html">{E(rulers[i+1][0])} →</a>' if i < len(rulers) - 1 else '<span></span>'
        img_html = f'<img class="portrait" src="{pic}" alt="Portrait of {E(name)}">' if pic else ''
        box = (f'<aside class="infobox"><p class="ib-name">{E(name)}</p>{img_html}<table>'
               f'<tr><th>Reign</th><td>{E(dates)}</td></tr><tr><th>Country</th><td><a href="country-{ctry["slug"]}.html">{E(ctry["display"])}</a></td></tr>'
               f'<tr><th>Dynasty</th><td>{E(cfg.get("dynasty", ""))}</td></tr></table><p class="small">{E(desc)}</p></aside>')
        body = (f'<section class="head"><div class="wrap"><p class="crumb"><a href="country-{ctry["slug"]}.html">{E(ctry["display"])}</a> · Monarchs</p>'
                f'<h1>{E(name)}</h1>{f"<p class=lede>{E(sub)}</p>" if sub else ""}</div></section>'
                f'<div class="wrap nation">{box}<article class="prose">{h}{f"<p class=small>See also: {see_also}</p>" if see_also else ""}'
                f'<nav class="pager">{prev}{nxt}</nav><p class="small">Source: {E(name)} ({E(ctry["display"])} imperial family sheet).</p></article></div>')
        page(f'person-{nation._slug(name)}.html', name, body, f'{name}, {dates}, ruler of {ctry["display"]} in Orbis Napoleonicus.', 'countries.html')
    for d, s in extras:
        title, sub, h = nation.doc_html(f'{SRC}/{fam}/{d}.odt', TMP, link_titles)
        title = title or d
        others = ' · '.join(f'<a href="person-{s2}.html">{E(d2)}</a>' for d2, s2 in extras if s2 != s)
        body = (f'<section class="head"><div class="wrap"><p class="crumb"><a href="country-{ctry["slug"]}.html">{E(ctry["display"])}</a> · Imperial family</p>'
                f'<h1>{E(title)}</h1>{f"<p class=lede>{E(sub)}</p>" if sub else ""}</div></section>'
                f'<div class="wrap"><article class="prose">{h}<p class="small">See also: {others}</p></article></div>')
        page(f'person-{s}.html', title, body, f'{title} in Orbis Napoleonicus.', 'countries.html')

# ---------- maps ----------
body = '<section class="head"><div class="wrap"><h1>Atlas</h1><p class="lede">Political maps of the world from the Treaty of Vienna to the present day. Open a map to see it at full size with its list of states.</p></div></section><div class="wrap eras">' + ''.join(
    f'<a class="era-card" href="map-{y}.html"><img src="img/maps/map-{y}.webp" alt="" loading="lazy"><div><strong>The world in {y}</strong><span>{len(MAPINFO[y])} states and territories</span></div></a>' for y in MAPS) + '</div>'
page('maps.html', 'Atlas', body, 'Historical maps of Orbis Napoleonicus.', 'maps.html')
for i, y in enumerate(MAPS):
    era = next(x for x in ERAS if x['start'] <= y <= x['end'])
    def li(l, c):
        k = country_of(l) if y == 2025 else BYNAME.get(l)
        name = f'<a href="country-{k["slug"]}.html">{E(l)}</a>' if k else E(l)
        return f'<li><i style="background:{E(c)}"></i>{name}</li>'
    leg = ''.join(li(l, c) for l, c in MAPINFO[y])
    prev = f'<a href="map-{MAPS[i-1]}.html">← {MAPS[i-1]}</a>' if i else '<span></span>'
    nxt = f'<a href="map-{MAPS[i+1]}.html">{MAPS[i+1]} →</a>' if i < len(MAPS) - 1 else '<span></span>'
    body = f'''
<section class="head"><div class="wrap"><p class="crumb"><a href="maps.html">Atlas</a> · <a href="era-{era["slug"]}.html">{E(era["title"])}</a></p><h1>The world in {y}</h1></div></section>
<div class="wrap"><figure class="map big"><a href="img/maps/map-{y}.webp"><img src="img/maps/map-{y}.webp" alt="Political map of the world in {y}"></a></figure>
<h2>States and territories ({len(MAPINFO[y])})</h2><input id="lq" type="search" placeholder="Find a state…" aria-label="Find a state"><ul class="legend">{leg}</ul>
<nav class="pager">{prev}{nxt}</nav></div>
'''
    page(f'map-{y}.html', f'The world in {y}', body, f'Political map of Orbis Napoleonicus in {y}.', 'maps.html')

# ---------- about ----------
body = f'''
<section class="head"><div class="wrap"><h1>About this encyclopedia</h1><p class="lede">Orbis Napoleonicus is an alternate history. Its point of divergence is 1812, when Napoleon chooses not to invade Russia. Everything after that date is fiction.</p></div></section>
<div class="wrap prose">
<h2>Sources and canon</h2>
<p>The site is built from the project's working documents. The <strong>Timeline</strong> is the reference: when two documents disagree, the Timeline wins, except for a country's own leaders, where the country's sheet wins. Event articles marked “Lore” reproduce the lore documents (Treaty of Vienna, Great European War, Cold War, The Space Race, Projet Lune); the others are written from the Timeline.</p>
<h2>Conventions</h2>
<p>OTL means “our timeline”, the real history. Abbreviations used in the articles: CSA, Confederate States of America; NGC, North German Confederation; SGF, South German Federation; TTS, Kingdom of the Two Sicilies; UCA, United Central America; AUH, Austria-Hungary; DF, Danubian Federation; FRG, Federal Republic of Germany.</p>
<h2>Install</h2>
<p>This site is a progressive web app: when it is served from a web host, your browser can install it and keep it available offline.</p>
<p class="small">{len(ENTRIES)} timeline entries · {len(EVENTS)} articles · {len(MAPS)} maps.</p>
</div>
'''
page('about.html', 'About', body, 'About the Orbis Napoleonicus encyclopedia.', 'about.html')

# ---------- static assets ----------
shutil.copy(f'{HERE}/style.css', f'{OUT}/style.css')
shutil.copy(f'{HERE}/app.js', f'{OUT}/app.js')
json.dump({
    'name': 'Orbis Napoleonicus', 'short_name': 'Orbis Nap.', 'start_url': 'index.html', 'scope': './',
    'display': 'standalone', 'background_color': '#14244b', 'theme_color': '#14244b',
    'description': 'Encyclopedia of an alternate history where France wins in 1812.',
    'icons': [{'src': 'img/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
              {'src': 'img/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'}],
}, open(f'{OUT}/manifest.webmanifest', 'w'), indent=1)
files = sorted(os.path.relpath(os.path.join(d, f), OUT) for d, _, fs in os.walk(OUT) for f in fs if f != 'sw.js')
core = [f for f in files if not f.startswith(('img/maps/', 'audio/'))]
ver = hashlib.sha1(''.join(hashlib.sha1(open(f'{OUT}/{f}', 'rb').read()).hexdigest() + f for f in core).encode()).hexdigest()[:10]
sw = open(f'{HERE}/sw.js').read().replace('__VERSION__', ver).replace('__CORE__', json.dumps(core))
open(f'{OUT}/sw.js', 'w').write(sw)
print('map only:', MAP_ONLY_2025, 'LDR only:', LDR_ONLY_2025)
print(len(COUNTRIES), 'countries;', len(ENTRIES), 'entries;', len(files) + 1, 'files; version', ver)
for v in EVENTS:
    print(f"{v['slug']:32} {len(v['chron'])} chron")
