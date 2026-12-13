"""Parse the Timeline (pandoc markdown, --wrap=none) into a sorted list of entries."""
import re

YEAR = re.compile(r'^(1[789]\d\d|20\d\d)(?:\s*(?:--|-|–|—)\s*(1[789]\d\d|20\d\d))?(?=\s*(?::|--|–|—|-|$))\s*(?::|--|–|—|-)?\s*(.*)$')
SPLIT = re.compile(r'\.\s+(?=(?:1[89]\d\d|20\d\d):\s)')


def clean(t):
    t = re.sub(r'\[\]\{#[^}]*\}', '', t)
    t = t.replace('**', '').replace('\\\'', "'").replace("\\'", "'")
    t = re.sub(r'(?<![\w*])\*([^*]+)\*(?![\w*])', r'\1', t)
    t = t.replace('\\', '')
    t = t.replace('--', '–')
    t = re.sub(r'\^(\w+)\^', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()


def parse(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    entries, cur, in_html = [], None, False
    for raw in lines[1:]:
        if raw.startswith('```'):
            in_html = not in_html
            continue
        if in_html or not raw.strip() or raw.startswith('#') or raw.startswith('>'):
            continue
        t = re.sub(r'^\s*(?:[-*]|\d+\.)\s+', '', raw)
        t = clean(t)
        if not t:
            continue
        parts = SPLIT.split(t)
        for p in parts:
            m = YEAR.match(p)
            if m:
                a, b, rest = int(m.group(1)), m.group(2), m.group(3).strip(' :–-')
                b = int(b) if b else None
                cur = {'start': a, 'end': b, 'items': []}
                entries.append(cur)
                if rest:
                    cur['items'].append(rest[0].upper() + rest[1:])
            elif cur is not None:
                cur['items'].append(p)
    # sort chronologically (stable), then merge identical labels that end up adjacent
    entries.sort(key=lambda e: (e['start'], e['end'] or e['start']))
    merged = []
    for e in entries:
        if merged and merged[-1]['start'] == e['start'] and merged[-1]['end'] == e['end']:
            merged[-1]['items'] += e['items']
        else:
            merged.append(e)
    for e in merged:
        e['label'] = f"{e['start']}–{e['end']}" if e['end'] else str(e['start'])
        e['id'] = f"y{e['start']}" + (f"-{e['end']}" if e['end'] else '')
        e['items'] = [i if i.endswith(('.', '!', '?', ')')) else i + '.' for i in e['items'] if i]
    return [e for e in merged if e['items']]


if __name__ == '__main__':
    import sys
    for e in parse(sys.argv[1]):
        print(e['label'])
        for i in e['items']:
            print('   ·', i[:110])
