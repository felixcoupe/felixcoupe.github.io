"""Checks an issue of Montréal Patch Notes before it can go live: python3 tools/patch-notes/check.py
tools/build.py runs it too, and builds nothing if one line fails. It can only find what a program can find:
the judgement is in README.md, under "What may be published". Never weaken a check to get an issue past it. Change the issue."""
import datetime, glob, hashlib, html, json, os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(here + '/../..'); site = root + '/montreal-patch-notes/'
bad = []; no = bad.append
issues = sorted(glob.glob(here + '/issues/*.json')); I = json.load(open(issues[-1], encoding='utf-8'))
P = {'en': open(site + 'index.html', encoding='utf-8').read(), 'fr': open(site + 'fr.html', encoding='utf-8').read()}
stamp = lambda: hashlib.sha256((P['en'] + P['fr'] + open(site + 'switch.js', encoding='utf-8').read()).encode()).hexdigest()[:16]
RISKS = ('person', 'crime', 'court', 'blame', 'private', 'copied', 'divisive', 'harm')

# ---- the issue file
first, last = (datetime.date.fromisoformat(I[k]) for k in ('from', 'to'))
if first.weekday() or (last - first).days != 6: no('the week must run from a Monday to a Sunday')
if I['patch'] != first.strftime('%G.%V')[2:] or not issues[-1].endswith(I['patch'] + '.json'): no(f'the patch number for this week is {first.strftime("%G.%V")[2:]}')

clean = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)).replace('\u00a0', ' ').replace('\u202f', ' ')).strip()
def parts(page):
    b = re.sub(r'<style>.*?</style>|<!--(?!/?map).*?-->', '', page[page.index('</head>'):], flags=re.S)
    body = re.sub(r'<svg.*?</svg>', lambda m: ' '.join(re.findall(r'aria-label="([^"]*)"', m[0]) + re.findall(r'<text[^>]*>(.*?)</text>', m[0])).join('  '), b, flags=re.S)
    return b, body
RAW, TXT = {}, {}
for l in P: RAW[l], TXT[l] = parts(P[l])
blocks = {l: re.findall(r'<article>.*?</article>|<div>\s*(?:<!--map|\s).*?</dd></div>', TXT[l], flags=re.S) for l in P}
for l in P:
    n = len(re.findall('<article>', TXT[l])); d = len(re.findall('<dt>', TXT[l]))
    if len(blocks[l]) != n + d: no(f'{l}: a story is not built like the others')
    if not 5 <= n <= 11: no(f'{l}: {n} stories. An issue has 5 to 11')
    if d not in (2, 4): no(f'{l}: {d} coming items. Use 4, or 2, so that no item stands alone on a tablet')
    for x in blocks[l]:
        t = clean(x)[:50]
        if not re.search(r'href="https?://', x): no(f'{l}: no source link in "{t}"')
        if x.startswith('<article>'):
            if not all(k in x for k in ('class="stat"', '<h3>', 'class="src"', '<figure>')): no(f'{l}: "{t}" needs a number, a title, a source and a picture')
            if len(clean(re.search(r'<p>(.*?)</p>', x, re.S)[1])) > (420 if l == 'fr' else 360): no(f'{l}: "{t}" is too long')

# ---- both languages: the same blocks, links, numbers and look
shape = lambda t: re.findall(r'<(/?(?:header|section|article|figure|figcaption|h\d|dl|dt|dd|footer|nav)\b)', t)
if shape(TXT['en']) != shape(TXT['fr']): no('the two pages do not have the same blocks in the same order, so the language switch would jump')
css = {l: ''.join(re.findall(r'<style>.*?</style>', P[l], re.S)) for l in P}
if css['en'] != css['fr']: no('the style is not the same in both pages')
def numbers(t, l):
    t = clean(re.sub(r'<p class="src">.*?</p>', '', t, flags=re.S)).lower()
    if l == 'en':
        t = re.sub(r'(?<=\d),(?=\d{3})', '', t); t = re.sub(r'\bnoon\b', '12 h', t); t = re.sub(r'\bmidnight\b', '0 h', t)
        late = lambda h: str(int(h) % 12 + 12)
        t = re.sub(r'(\d+)((?::\d\d)?) (to|and) (\d+)((?::\d\d)?) p\.m\.', lambda m: f'{late(m[1]) if int(m[1]) <= int(m[4]) and "h" not in t[m.end(1):m.end(1)+2] else m[1]}{m[2]} {m[3]} {late(m[4])}{m[5]}', t)
        t = re.sub(r'(\d+)((?::\d\d)?) p\.m\.', lambda m: late(m[1]) + m[2], t)
    else: t = re.sub(r'(?<=\d) (?=\d{3}\b)', '', t); t = re.sub(r'(?<=\d),(?=\d)', '.', t)
    return sorted(re.findall(r'\d+(?:\.\d+)?', t))
for a, b in zip(blocks['en'], blocks['fr']):
    x, y = numbers(a, 'en'), numbers(b, 'fr'); t = clean(re.search(r'<(?:h3|dt)>(.*?)</', a, re.S)[1])
    if x != y and t not in I.get('numbers_differ', {}): no(f'"{t}": the numbers differ. English {x}, French {y}. If that is right, say why in "numbers_differ"')

# ---- the safety log: every story, judged and sourced
S = I['stories']; titles = [clean(re.search(r'<(?:h3|dt)>(.*?)</', b, re.S)[1]) for b in blocks['en']]
if [s['title'] for s in S] != titles: no(f'"stories" must list every story in the order of the English page: {titles}')
for s, b, c in zip(S, blocks['en'], blocks['fr']):
    t = s['title']; src = s['sources']; known = {x['url'] for x in src}
    for k in RISKS:
        if s['risk'].get(k) != 'no': no(f'"{t}": risk "{k}" is {s["risk"].get(k)!r}. Anything but a plain "no" means: leave the story out')
    if not (any(x['official'] for x in src) or len({re.sub(r"^https?://(www\.)?", "", x["url"]).split("/")[0] for x in src}) > 1): no(f'"{t}": needs one official source, or two independent ones')
    if any(not x.get('opened') for x in src): no(f'"{t}": every source must have been opened')
    if len(s.get('claims', [])) < 1: no(f'"{t}": list what it claims, and what the source says')
    for u in re.findall(r'href="(https?://[^"]+)"', b + c):
        if html.unescape(u) not in known: no(f'"{t}": the link {u} is not among its checked sources')

# ---- words that do not belong in a cheerful city page
STOP = {'en': r'arrest\w*|accus\w*|alleg\w*|suspect\w*|convict\w*|guilty|lawsuit\w*|sued|sues|indict\w*|murder\w*|homicid\w*|kill\w*|stabb\w*|shoot\w*|shot|gun\w*|assault\w*|rape\w*|sexual\w*|harass\w*|abuse\w*|suicid\w*|overdos\w*|corrupt\w*|fraud\w*|bribe\w*|scandal\w*|incompeten\w*|liar\w*|lied|lying|cover-up|negligen\w*|illegal\w*|terror\w*|racis\w*|racial\w*|abortion\w*|gaza|israel\w*|palestin\w*|ukrain\w*|russia\w*|hijab\w*|secularism|bill 21|bill 96|sovereignt\w*|separatis\w*|referendum\w*|immigra\w*|refugee\w*|asylum|homeless\w*|encampment\w*|victim\w*|died|dead|death\w*|fatal\w*|injur\w*|police|spvm|protest\w*|party leader|vote for|idiot\w*|stupid\w*|shame\w*|disgrac\w*|damn|crap|hell',
 'fr': r'(?:été|personnes?|hommes?|femmes?|suspects?) arrêté\w*|arrestation\w*|accus\w*|allég\w*|présumé\w*|suspect\w*|condamn\w*|coupable\w*|poursuite\w*|meurtr\w*|homicid\w*|tué\w*|poignard\w*|fusillade\w*|armes?|armée?s?|agress\w*|viols?|violeur\w*|violen\w*|sexuel\w*|harcèl\w*|abus\w*|suicid\w*|surdose\w*|corrompu\w*|corruption|fraud\w*|pot-de-vin|pots-de-vin|scandal\w*|incompéten\w*|menteu\w*|menti|néglig\w*|illég\w*|terror\w*|racis\w*|raciste\w*|avortement\w*|gaza|israël\w*|palestin\w*|ukrain\w*|russ\w*|hijab\w*|laïcité|loi 21|loi 96|souverain\w*|séparatis\w*|référendum\w*|immigra\w*|réfugié\w*|asile|itinéran\w*|sans-abri|campement\w*|victime\w*|mort\w*|décès|décéd\w*|blessé\w*|police|policier\w*|spvm|manifestation\w*|votez|idiot\w*|stupid\w*|honte\w*|maudit\w*|merde'}
for l in P:
    words = clean(TXT[l]) + ' ' + ' '.join(re.findall(r'content="([^"]*)"', P[l][:P[l].index('</head>')]))
    for m in re.finditer(rf'(?<![\w-])(?:{STOP[l]})(?![\w-])', words, re.I): no(f'{l}: "{m[0]}" in "…{words[max(0, m.start()-35):m.end()+25]}…". Leave that story out, or write the sentence without it if the story is harmless')
    for q in re.findall(r'“([^”]*)”|«([^»]*)»|"([^"]*)"', clean(TXT[l])):
        q = ''.join(q).strip()
        if len(q.split()) > 6: no(f'{l}: a quotation of more than 6 words: "{q[:60]}"')
    for m in re.finditer(r'\b(?:Mayor|Councillor|Minister|Mr\.?|Mrs\.?|Ms\.?|Dr\.?|Premier|mairesse|maire|conseiller|conseillère|ministre|M\.|Mme)\s+(?!M\$)[A-ZÉÈÎ][\w’\'-]+', words): no(f'{l}: names a person: "{m[0]}". Name the city, the borough or the service instead')

# ---- nothing foreign in the page
for l in P:
    p = P[l]
    if re.findall(r'<script[^>]*>[^<]*', p) != ['<script src="switch.js">']: no(f'{l}: the only script is switch.js')
    for x in re.findall(r'<(?:img|image|iframe|video|audio|object|embed|form|input|foreignObject)\b[^>]*', p): no(f'{l}: not allowed: {x[:60]}')
    if re.search(r'\son\w+=|javascript:', p): no(f'{l}: no code inside tags')
    for u in re.findall(r'(?:src|href)="([^"#][^"]*)"', p):
        if not u.startswith(('http', 'data:image/svg', './', 'fr.html', 'switch.js')): no(f'{l}: unknown link {u[:60]}')
    ids = re.findall(r'\sid="([^"]+)"', p); two = {i for i in ids if ids.count(i) > 1}
    if two: no(f'{l}: ids used twice: {two}')
    lost = set(re.findall(r'href="#([\w-]+)"', p)) - set(ids)
    if lost: no(f'{l}: drawings that point at nothing: {lost}')
    for need in (('Unofficial, and not made by the Ville de Montréal', 'CC BY 4.0', 'OpenStreetMap contributors') if l == 'en' else ('Page non officielle, qui ne vient pas de la Ville de Montréal', 'CC BY 4.0', 'contributeurs d’OpenStreetMap')):
        if need not in clean(TXT[l]): no(f'{l}: the footer lost "{need}"')
    if P[l].count(I['patch']) < 2: no(f'{l}: patch {I["patch"]} must be in the header and in og:title')
    for svg in re.findall(r'<svg(?![^>]*aria-hidden)[^>]*>', RAW[l]):
        if not re.search(r'aria-label="[^"]{8,}"', svg): no(f'{l}: a picture has no description')
left = re.findall(r'\b(?:the|and|with|from|in French)\b.{0,30}', re.sub(r'\b(?:The|the) \w+ ?”', '', clean(TXT['fr'])))
if left: no(f'fr: still in English: {left[:4]}')

# ---- a new issue, not the old one again, and the same design
def old(path):
    r = subprocess.run(['git', '-C', root, 'show', 'HEAD:' + path], capture_output=True, text=True); return r.stdout
was = old('montreal-patch-notes/index.html')
if was and I['patch'] not in was:
    prev = {clean(b) for b in re.findall(r'<article>.*?</article>', parts(was)[1], flags=re.S)}
    for b in blocks['en']:
        if clean(b) in prev: no(f'"{clean(b)[:50]}" was in the last issue already')
if was and I.get('design_change') is None and ''.join(re.findall(r'<style>.*?</style>', was, re.S)) != css['en']: no('the style changed. An issue changes words, pictures and maps only')
if '--tested' in sys.argv or __name__ == '__main__' and '--draft' not in sys.argv:
    if I.get('tested') != stamp(): no('run tools/patch-notes/test.py after the last change to a page')

if __name__ == '__main__':
    names = sorted(set(re.findall(r'(?<![.!?:] )(?<!^)\b[A-ZÉÎ][\w’-]+(?: (?:de |des |du |la |le )*[A-ZÉÎ][\w’-]+)+', ' | '.join(clean(x) for x in re.split(r'<[^>]+>|(?<=[.:,])\s', TXT['en'])))))
    print('NAMES IN THE PAGE. Make sure that none is a private person or a business shown in a bad light:\n  ' + '; '.join(names))
    print('PROBLEMS\n- ' + '\n- '.join(bad) if bad else f'Patch {I["patch"]}: {len(S)} stories, every check passed'); sys.exit(bool(bad))
