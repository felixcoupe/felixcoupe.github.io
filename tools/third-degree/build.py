"""Check every day of Third Degree and write the files that the website reads.
  python3 tools/third-degree/build.py [--check]
Source: tools/third-degree/days/YYYY-MM-DD.json. Output: third-degree/YYYY-MM-DD.json (encoded, so that nobody sees an
answer by accident) and third-degree/days.json. It writes nothing if a check fails. --check only checks."""
import sys, os, re, json, glob, base64, datetime, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'third-degree')
THEMES = ['history', 'football', 'science', 'games', 'music', 'screen', 'places', 'books']
PRICES = [1, 1, 2, 2, 3]
PLAIN = set('the and for with from into over that this what when where which battle treaty peace lake river mount mountain city king queen great game world stone wall league stadium limit theorem novel song band film story comet hole years hundred last first black blue third wild'.split())
def norm(s):
    s = unicodedata.normalize('NFD', s.lower().replace('&', ' and ')); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', re.sub(r"['’.]", '', s))).strip()
bad = []; seen = {}; days = {}
for f in sorted(glob.glob(HERE + '/days/*.json')):
    name = os.path.basename(f)[:-5]
    try: d = json.load(open(f, encoding='utf-8')); datetime.date.fromisoformat(name)
    except Exception as e: bad.append(f'{name}: cannot be read: {e}'); continue
    if d.get('date') != name: bad.append(f'{name}: "date" is not the file name')
    if list(d.get('themes', {})) != THEMES: bad.append(f'{name}: themes must be {THEMES}, in this order')
    for t, items in d.get('themes', {}).items():
        if len(items) != 3: bad.append(f'{name} {t}: needs 3 answers, easiest first')
        for n, p in enumerate(items):
            at = f'{name} {t} {n + 1} ({p.get("answer")})'; say = lambda m: bad.append(f'{at}: {m}')
            miss = [k for k in ('kind', 'answer', 'ok', 'free', 'clues', 'fact', 'source') if k not in p]
            if miss: say(f'missing {miss}'); continue
            key = norm(p['answer'])
            if key in seen: say(f'already used on {seen[key]}')
            seen[key] = name
            if [c[0] for c in p['clues']] != PRICES: say(f'clue prices must be {PRICES}')
            for what, text, top in [('kind', p['kind'], 16), ('free clue', p['free'], 110), ('fact', p['fact'], 180)] + [x for c in p['clues'] for x in (('label', c[1], 24), ('clue', c[2], 90))]:
                if not text.strip() or len(text) > top: say(f'{what} has {len(text)} characters, at most {top}: {text}')
            if not re.match(r'https://', p['source']): say('source must be a web address')
            shown = [norm(p['free'])] + [norm(c[1] + ' ' + c[2]) for c in p['clues']]
            for s in shown:
                for w in key.split():
                    if len(w) > 3 and w not in PLAIN and re.search(rf'\b{w}s?\b', s): say(f'a clue gives away "{w}": {s}')
                for a in [key] + [norm(o) for o in p['ok']]:
                    if len(a) > 3 and f' {a} ' in f' {s} ': say(f'a clue contains the accepted answer "{a}"')
    days[name] = d
names = sorted(days)
for a, b in zip(names, names[1:]):
    if (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days != 1: bad.append(f'no day between {a} and {b}')
if bad: print('NOT WRITTEN\n' + '\n'.join(bad)); sys.exit(1)
if '--check' not in sys.argv:
    for f in glob.glob(OUT + '/2*.json'): os.remove(f)
    for n in names:
        raw = json.dumps(days[n]['themes'], ensure_ascii=False, separators=(',', ':')).encode()
        json.dump(base64.b64encode(raw).decode(), open(f'{OUT}/{n}.json', 'w'))
    json.dump({'days': names}, open(OUT + '/days.json', 'w'))
print(f'{len(names)} days, {len(seen)} answers, {names[0]} to {names[-1]}: all checks passed')
