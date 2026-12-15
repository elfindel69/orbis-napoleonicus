"""Detailed country pages built from a nation sheet (DOCX), with an infobox."""
import html, os, re, shutil, subprocess
from PIL import Image

E = html.escape
FIELD = re.compile(r'^-\s+(?:\*\*)?([A-Z][A-Za-z ]{2,30}?)(?::\*\*|\*\*:|:)\s*(.+)$')
SUB = re.compile(r'^\s{2,}-\s+(.+)$')


def clean(t):
    t = t.replace('\\"', '"').replace("\\'", "'").replace('\\', '')
    t = re.sub(r'\*+', '', t).replace('--', '–')
    return re.sub(r'\s+', ' ', t).strip()


def find_file(base):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        if os.path.exists(base + ext):
            return base + ext
    return ''


def _img(src, dst, w, fmt='WEBP', q=84, keep_h=None):
    im = Image.open(src)
    if keep_h:
        im = im.crop((0, 0, im.width, keep_h))
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if fmt == 'WEBP':
        im.save(dst, 'WEBP', quality=q, method=5)
    else:
        im.save(dst, fmt)


def _slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')


def render(c, cfg, SRC, OUT, HERE, TMP, link_events):
    """Return (infobox_html, article_html) for country row c and its NATION_SHEETS entry cfg."""
    key = _slug(c['Name'])
    d = f'{OUT}/img/{key}'
    os.makedirs(d, exist_ok=True)
    os.makedirs(f'{OUT}/audio', exist_ok=True)

    # --- sheet text
    subprocess.run(['pandoc', f'{SRC}/{cfg["docx"]}', '-t', 'markdown', '--wrap=none', '-o', f'{TMP}/nation.md'], check=True)
    md = open(f'{TMP}/nation.md', encoding='utf-8').read()
    md = re.sub(r'!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?', '', md)
    fields, keep, last = {}, [], None
    for line in md.split('\n'):
        if not fields.get('_done'):
            m = FIELD.match(line)
            if m and len(fields) < 24:
                last = m.group(1).strip()
                fields[last] = clean(m.group(2))
                continue
            m = SUB.match(line)
            if m and last:
                fields.setdefault(last + '_sub', []).append(clean(m.group(1)))
                continue
            if line.startswith('#') and fields:
                fields['_done'] = True
        keep.append(line)
    md = '\n'.join(keep)

    # monarch gallery: replaces a flat "Monarchs" list, or tops a list split into periods
    mon_sec = re.search(r'^# Monarchs\s*\n(.*?)(?=^# |\Z)', md, flags=re.S | re.M)
    gallery = ''
    if mon_sec:
        sec = mon_sec.group(1)
        order, info = [], {}
        for line in sec.split('\n'):
            t = clean(line.strip())
            m = re.match(r'^-\s+(.+?)\s*\((\d{4}\s*[–-]\s*(?:\d{4}|[Pp]resent)[^)]*)\)\s*[–—-]+\s*(.+)$', t)
            if not m:
                continue
            full, dates, desc = m.group(1).strip(), m.group(2), m.group(3)
            name = re.sub(r'\s*\(.*?\)', '', full).strip()
            alias = (re.search(r'\((.*?)\)', full) or [None, ''])[1]
            if name not in info:
                order.append(name)
                info[name] = {'dates': [], 'desc': desc, 'alias': alias}
            info[name]['dates'].append(dates)
            info[name]['desc'] = desc if len(info[name]['dates']) == 1 else info[name]['desc']
        split = bool(re.search(r'^## ', sec, flags=re.M))
        cards = []
        for name in order:
            it = info[name]
            # merge consecutive reigns (1950–1972, 1972–2007 -> 1950–2007)
            ds = it['dates']
            dates = ds[0] if len(ds) == 1 else f"{ds[0].split('–')[0].strip()}–{ds[-1].split('–')[-1].strip()}"
            port = find_file(f'{SRC}/{cfg["portraits"]}/{name}')
            pic = ''
            if port:
                fn = f'img/{key}/{_slug(name)}.webp'
                _img(port, f'{OUT}/{fn}', 360, keep_h=cfg.get('crop', {}).get(name))
                pic = f'<img src="{fn}" alt="Portrait of {E(name)}" loading="lazy">'
            has_doc = os.path.exists(f'{SRC}/{cfg.get("family_dir", "")}/{name}.odt')
            if split and not (pic or has_doc):
                continue
            href = f'person-{_slug(name)}.html' if has_doc else ''
            nm = f'<a href="{href}">{E(name)}</a>' if href else E(name)
            pic = f'<a href="{href}" tabindex="-1">{pic}</a>' if href and pic else pic
            sub = f' ({E(it["alias"])})' if it['alias'] else ''
            cards.append(f'<figure class="ruler">{pic}<figcaption><strong>{nm}</strong><small>{E(dates)}{sub}</small><span>{E(it["desc"])}</span></figcaption></figure>')
            cfg.setdefault('_rulers', []).append((name, dates, it['desc'], f'img/{key}/{_slug(name)}.webp' if port else ''))
        gallery = '<div class="rulers">' + ''.join(cards) + '</div>'
        body = ('XGALLERYX\n\n' + sec) if split else 'XGALLERYX\n\n'
        md = md[:mon_sec.start()] + '# Monarchs\n\n' + body + '\n' + md[mon_sec.end():]
    md = re.sub(r'^# Prime Ministers\s*$', '# Prime Ministers\n\n::: {.cols}', md, flags=re.M)
    if '::: {.cols}' in md:
        md = md.rstrip() + '\n:::\n'
    open(f'{TMP}/nation2.md', 'w', encoding='utf-8').write(md)
    subprocess.run(['pandoc', f'{TMP}/nation2.md', '-f', 'markdown', '-t', 'html', '--wrap=none', '-o', f'{TMP}/nation.html'], check=True)
    h = open(f'{TMP}/nation.html', encoding='utf-8').read()
    for a, b in (('h3', 'h4'), ('h2', 'h3'), ('h1', 'h2')):
        h = re.sub(rf'<{a}( id="[^"]*")?>', f'<{b}>', h).replace(f'</{a}>', f'</{b}>')
    h = h.replace('--', '–').replace('<p>XGALLERYX</p>', gallery)
    h = link_events(h)

    # --- infobox media
    def copy_img(rel, name, w, base=SRC, keep_h=None):
        if not rel:
            return ''
        p = f'{base}/{rel}'
        fn = f'img/{key}/{name}.webp'
        _img(p, f'{OUT}/{fn}', w, keep_h=keep_h)
        return fn
    flag = copy_img(cfg.get('flag'), 'flag', 480)
    coa = copy_img(cfg.get('coa'), 'coa', 360)
    hos = copy_img(cfg.get('head_portrait'), 'head-of-state', 360, keep_h=cfg.get('crop', {}).get(cfg.get('head_name')))
    hog = copy_img(cfg.get('pm_photo'), 'head-of-government', 360, HERE)
    audio = ''
    if cfg.get('anthem'):
        fn = f'audio/{os.path.basename(cfg["anthem"])}'
        shutil.copy(f'{HERE}/{cfg["anthem"]}', f'{OUT}/{fn}')
        audio = f'<audio controls preload="none" src="{fn}"></audio><small>{E(cfg.get("anthem_credit", ""))}</small>'

    def strip_title(v, words):
        for w in words:
            v = re.sub(rf'^{w}\s+', '', v)
        return v
    hs = fields.get('Head of State', c.get('Leader', ''))
    hs_name = re.sub(r'\s*\(.*\)$', '', strip_title(hs, ['Emperor', 'King', 'President']))
    hs_note = (re.search(r'\((.*)\)$', hs) or [None, ''])[1]
    hs_name, hs_note = cfg.get('head_name', hs_name), cfg.get('head_note', hs_note)
    hg = fields.get('Head of Government', c.get('Head of Government', ''))
    hg_name = re.sub(r'\s*\(.*\)$', '', strip_title(hg, ['Prime Minister', 'Federal Chancellor', 'Chancellor']))
    hg_party = (re.search(r'\((.*)\)$', hg) or [None, ''])[1]

    rows = []
    def row(k, v, raw=False):
        if v:
            rows.append(f'<tr><th>{E(k)}</th><td>{v if raw else E(v)}</td></tr>')
    row('Motto', fields.get('Motto', '').replace('"', '“', 1).replace('"', '”', 1))
    if fields.get('Anthem') or audio:
        row('Anthem', f'<span>{E(fields.get("Anthem", "").strip(chr(34)))}</span>{audio}', True)
    row('Capital', fields.get('Capital', c.get('Capital', '')))
    gov = fields.get('Political System', c.get('Political Status', ''))
    if ';' in gov:
        g1, g2 = gov.split(';', 1)
        row('Government', f'{E(g1.strip())}<small>{E(g2.strip()[:1].upper() + g2.strip()[1:].rstrip("."))}.</small>', True)
    else:
        row('Government', gov)
    leg = fields.get('Legislative Body', '')
    m = re.match(r'^(.*?)\s*\((.*)\)$', leg)
    if fields.get('Legislative Body_sub'):
        row('Legislature', E(leg.rstrip(':')) + ':' + ''.join(f'<br>{E(x)}' for x in fields['Legislative Body_sub']), True)
    elif m:
        row('Legislature', f'{E(m.group(1))}:<br>{E(m.group(2))}', True)
    else:
        row('Legislature', leg)
    row('Area', fields.get('Surface Area', ''))
    row('Population', fields.get('Population', ''))
    row('Languages', fields.get('Official Languages', ''))
    row('Currency', fields.get('Currency', ''))
    row('Established', c.get('Established', ''))

    def person(photo, role, name, note):
        pic = f'<img src="{photo}" alt="{E(name)}" loading="lazy">' if photo else ''
        return f'<figure class="leader">{pic}<figcaption><small>{E(role)}</small><strong>{E(name)}</strong>{f"<span>{E(note)}</span>" if note else ""}</figcaption></figure>'
    hs_card = person(hos, cfg.get('head_title', 'Head of state'), hs_name, hs_note)
    if cfg.get('head_name'):
        if os.path.exists(f'{SRC}/{cfg.get("family_dir", "")}/{cfg["head_name"]}.odt'):
            hs_card = hs_card.replace(f'<strong>{E(hs_name)}</strong>', f'<strong><a href="person-{_slug(cfg["head_name"])}.html">{E(hs_name)}</a></strong>')
    people = hs_card + person(hog, cfg.get('gov_title', 'Head of government'), hg_name, hg_party)
    symbols = ''.join(f'<figure><img src="{s}" alt="{a}"><figcaption>{a}</figcaption></figure>' for s, a in ((flag, 'Flag'), (coa, 'Coat of arms')) if s)
    official = fields.get('Official Name', c['display'])
    m = re.match(r'^(.*?)\s*\((.*)\)$', official)
    off_html = f'{E(m.group(1))}<br><span>({E(m.group(2))})</span>' if m else E(official)
    box = (f'<aside class="infobox"><p class="ib-name">{off_html}</p><div class="symbols">{symbols}</div>'
           f'<div class="people">{people}</div><table>{"".join(rows)}</table></aside>')
    return box, h, fields


EMOJI = re.compile('[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF️‍⭐↔-⇿]')


def doc_html(path, TMP, link_events, drop_title=True):
    """Clean a free-form biography document into article HTML; returns (title, subtitle, html)."""
    subprocess.run(['pandoc', path, '-t', 'markdown', '--wrap=none', '-o', f'{TMP}/bio.md'], check=True)
    md = open(f'{TMP}/bio.md', encoding='utf-8').read()
    md = re.sub(r'!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?', '', md)
    md = EMOJI.sub('', md)
    md = re.sub(r'\*{3,}', '**', md)
    md = re.sub(r'\*\*[ \t]*\*\*', '', md)
    md = re.sub(r'(?m)^(#+)\s*\*\*(.*?)\*\*\s*:?\s*$', lambda m: f'{m.group(1)} {m.group(2).strip().rstrip(":").strip()}', md)
    md = re.sub(r'(?m)^(#+ .*?)\s*:\s*$', r'\1', md)
    md = md.replace('```{=html}\n<!-- -->\n```', '')
    blocks = [b for b in re.split(r'\n\s*\n', md.strip()) if b.strip()]
    title = sub = ''
    if drop_title and blocks and not blocks[0].startswith('#'):
        title = re.sub(r'[*_\\]', '', blocks.pop(0)).strip()
        if blocks and not blocks[0].startswith(('#', '-')) and len(blocks[0]) < 400:
            sub = re.sub(r'[*_\\]', '', blocks.pop(0)).strip()
    open(f'{TMP}/bio2.md', 'w', encoding='utf-8').write('\n\n'.join(blocks))
    subprocess.run(['pandoc', f'{TMP}/bio2.md', '-f', 'markdown', '-t', 'html', '--wrap=none', '-o', f'{TMP}/bio.html'], check=True)
    h = open(f'{TMP}/bio.html', encoding='utf-8').read()
    for a, b in (('h3', 'h4'), ('h2', 'h3'), ('h1', 'h2')):
        h = re.sub(rf'<{a}( id="[^"]*")?>', f'<{b}>', h).replace(f'</{a}>', f'</{b}>')
    h = h.replace('--', '–').replace('<!-- -->', '')
    h = re.sub(r'<h[234]>\s*</h[234]>', '', h)
    h = re.sub(r'<ul>\s*<li>\s*<ul>', '<ul>', h)
    h = re.sub(r'</ul>\s*</li>\s*</ul>', '</ul>', h)
    return title, sub, link_events(h)
