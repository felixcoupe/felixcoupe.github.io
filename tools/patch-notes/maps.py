"""Draws the small maps in montreal-patch-notes: python3 tools/patch-notes/maps.py
Each map fills the gap between <!--map NAME--> and <!--/map-->, so everything else in the page is written by hand.
The maps of the week are described under "maps" in the newest file in tools/patch-notes/issues (see README.md).
"defs" (the shapes that all maps share) is always drawn. "rem", "lasalle" and "homes" are special maps, drawn below."""
import glob, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(here + '/shapes.json'))
folder = here + '/../../montreal-patch-notes/'
PAGES = {'index.html': {}, 'fr.html': {  # the French page gets the same maps, with these words swapped
 'St. Lawrence River': 'Fleuve Saint-Laurent', 'Rue Gordon': 'Rue Gordon', '3e Avenue': '3e Avenue', 'Downtown': 'Centre-ville',
 'Street map of Verdun by the river. The rebuilt part of boulevard LaSalle, from 3e Avenue to rue Gordon, is marked in orange.': 'Plan de Verdun au bord du fleuve. La partie refaite du boulevard LaSalle, de la 3e Avenue à la rue Gordon, est en orange.',
 'Map of central Montréal with the number of housing projects in each borough: ': 'Carte du centre de Montréal avec le nombre de projets de logements par arrondissement : ', ', and 1 further up the island.': ', et 1 plus loin dans l’île.',
 'Map of the REM light rail network, from Deux-Montagnes and Anse-à-l’Orme in the west, through downtown, to Brossard on the South Shore.': 'Carte du REM, de Deux-Montagnes et de l’Anse-à-l’Orme, à l’ouest, jusqu’à Brossard, sur la Rive-Sud, en passant par le centre-ville.'}}
xy = lambda lon, lat: (round((lon + 73.65) * 1560.51, 1), round(-(lat - 45.5) * 2226.4, 1))
slug = lambda n: 'b-' + re.sub('[^a-z]+', '-', n.lower().translate(str.maketrans('éèêîïôâç', 'eeeiioac')))
defs = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><path id="land" d="{S["land"]}"/><g id="city">' + ''.join(f'<path id="{slug(n)}" d="{p}"/>' for n, p in S['boroughs'].items()) + '</g><g id="pin"><ellipse cx="0" cy="0" rx="13" ry="3.500" fill="#1f1726" opacity=".35"/><path d="M-12-3h24l2 4h-28z" fill="#b8420a"/><path d="M-2.500-32h5L10-3h-20z" fill="#ff7a2b"/><path d="M-4.500-23h9l2 7h-13z" fill="#fff"/></g></defs></svg>'

def base(x, y, w, h, alt, inner, on=()):
    k = w / 300  # map units per pixel at the usual size
    return (f'<svg class="map" viewBox="{x} {y} {w} {h}" role="img" aria-label="{alt}"><use href="#land" fill="var(--far)"/>'
            f'<use href="#city" fill="var(--near)" stroke="var(--edge)" stroke-width="{k*.8:.2f}"/>'
            + ''.join(f'<use href="#{slug(b)}" fill="var(--hit)" stroke="var(--edge)" stroke-width="{k*.8:.2f}"/>' for b in on) + inner(k) + '</svg>')
pin = lambda k, x, y, s=1: f'<use href="#pin" transform="translate({x} {y}) scale({k*s:.3f})"/>'
def tag(k, x, y, t, anchor='start', size=15): return f'<text x="{x}" y="{y}" font-size="{size*k:.1f}" text-anchor="{anchor}" stroke-width="{4*k:.1f}">{t}</text>'

HOMES = [('Le Plateau-Mont-Royal', 5, 0, 0), ('Le Sud-Ouest', 5, -4, 0), ('Mercier-Hochelaga-Maisonneuve', 3, -8, 50), ('Ville-Marie', 2, 0, 2), ('Villeray-Saint-Michel-Parc-Extension', 2, 0, 0), ('Verdun', 2, -12, 12), ('Rosemont-La Petite-Patrie', 1, 0, 0), ('Outremont', 1, 0, 0), ('Ahuntsic-Cartierville', 1, 14, 6)]
AT = {'Le Plateau-Mont-Royal': (108, -58), 'Le Sud-Ouest': (107, 68), 'Mercier-Hochelaga-Maisonneuve': (180, -174), 'Ville-Marie': (139, -22), 'Villeray-Saint-Michel-Parc-Extension': (46, -124), 'Verdun': (132, 97), 'Rosemont-La Petite-Patrie': (109, -119), 'Outremont': (65, -35), 'Ahuntsic-Cartierville': (-43, -99)}
def homes(k):
    o = ''
    for n, c, dx, dy in HOMES:
        x, y = AT[n]; x += dx; y += dy
        o += f'<circle cx="{x}" cy="{y}" r="{(9+c*1.6)*k:.1f}" fill="#1f1726"/><text class="n" x="{x}" y="{y+5.5*k:.1f}" font-size="{16*k:.1f}" text-anchor="middle">{c}</text>'
    x, y = 222, -164
    return o + f'<circle cx="{x}" cy="{y}" r="{10.6*k:.1f}" fill="#1f1726"/><text class="n" x="{x}" y="{y+5.5*k:.1f}" font-size="{16*k:.1f}" text-anchor="middle">1</text><path d="M{x+9} {y-13}l12-14m-10 0h10v10" fill="none" stroke="#1f1726" stroke-width="{2.5*k:.1f}"/>'

TRUNK = [(-93, -52), (-63, -64), (-35, -56), (-18, -48), (8, -38), (24, -31), (59, -23), (120, -7), (130, -3), (173, 66), (284, 73), (337, 118), (343, 138)]
NORTH = [(-410, -102), (-370, -83), (-333, -52), (-317, -44), (-253, -22), (-213, -9)]
WEST = [(-403, 151), (-368, 134), (-289, 87), (-218, 52)]
def rem(k):
    ln = lambda p: 'M' + 'L'.join(f'{x} {y}' for x, y in p)
    way = ln(NORTH + TRUNK) + ln(WEST + [(-140, 6), (-93, -52)])
    o = f'<path d="{way}" fill="none" stroke="#1f1726" stroke-width="{7*k:.1f}" stroke-linejoin="round" stroke-linecap="round"/><path d="{way}" fill="none" stroke="#ff7a2b" stroke-width="{3.5*k:.1f}" stroke-linejoin="round" stroke-linecap="round"/>'
    o += ''.join(f'<circle cx="{x}" cy="{y}" r="{2.6*k:.1f}" fill="#fff" stroke="#1f1726" stroke-width="{1.4*k:.1f}"/>' for x, y in NORTH + TRUNK + WEST)
    return o + tag(k, -432, -140, 'Deux-Montagnes') + tag(k, -432, 196, 'Anse-à-l’Orme') + tag(k, 380, 188, 'Brossard', 'end') + tag(k, 148, -14, 'Downtown')

def lasalle():
    k = 32 / 300; e = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<svg class="map" viewBox="118 79 32 24" role="img" aria-label="Street map of Verdun by the river. The rebuilt part of boulevard LaSalle, from 3e Avenue to rue Gordon, is marked in orange."><path d="{S["lasalle_land"]}" fill="var(--near)"/>'
            f'<path d="{S["lasalle_streets"]}" {e} stroke="var(--edge)" stroke-width=".45"/><path d="{S["lasalle_blvd"]}" {e} stroke="var(--edge)" stroke-width=".9"/>'
            f'<path d="{S["lasalle_new"]}" {e} stroke="#1f1726" stroke-width="1.500"/><path d="{S["lasalle_new"]}" {e} stroke="#ff7a2b" stroke-width=".95"/>'
            + pin(k, 135.3, 91.2, .95) + tag(k, 133.6, 97.4, '3e Avenue', 'end') + tag(k, 133.8, 86.2, 'Rue Gordon', 'end') + tag(k, 149.4, 81.4, 'St. Lawrence River', 'end', 14)
            + '<g transform="translate(144.300 97.600)"><circle r="4.700" fill="var(--water)" stroke="#1f1726" stroke-width=".35"/><g transform="scale(.0098) translate(110 70)"><use href="#city" fill="var(--near)"/><circle cx="135" cy="91" r="46" fill="#ff7a2b" stroke="#1f1726" stroke-width="22"/></g></g></svg>')


def rings(path):  # the outline of a borough as lists of points
    out = []
    for c, a in re.findall(r'([Mlz])([^Mlz]*)', path):
        n = [float(v) for v in re.findall(r'-?\d*\.?\d+', a)]; pts = list(zip(n[::2], n[1::2]))
        if c == 'M': out.append([pts[0]])
        if c == 'l':
            for dx, dy in pts: x, y = out[-1][-1]; out[-1].append((x + dx, y + dy))
    return out
def inside(borough, x, y):
    hit = False
    for r in rings(S['boroughs'][borough]):
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: hit = not hit
    return hit

SIDE = {'below': (0, 17, 'middle'), 'above': (0, -38, 'middle'), 'left': (-15, -8, 'end'), 'right': (15, -8, 'start')}
def drawn(name, m, lang):
    """A map from its description: centre, km, on, pins, words, alt."""
    w = m['km'] * 20; h = w * .75; cx, cy = xy(*m['centre']); x0, y0 = round(cx - w / 2, 1), round(cy - h / 2, 1); k = w / 300
    if m['km'] < 5: sys.exit(f'{name}: at least 5 km wide, because these maps have no streets')
    for b in m.get('on', []) + [p['in'] for p in m.get('pins', []) if p.get('in')]:
        if b not in S['boroughs']: sys.exit(f'{name}: no borough called {b}. Choose from: ' + ', '.join(S['boroughs']))
    o = ''; boxes = []
    def label(x, y, t, anchor, size):
        n = len(t) * size * .47 * k; l = x - (n if anchor == 'end' else n / 2 if anchor == 'middle' else 0)
        if l < x0 + 2 * k or l + n > x0 + w - 2 * k or y > y0 + h - 4 * k or y < y0 + 14 * k: sys.exit(f'{name}: the label "{t}" runs off the map. Change its side, the centre or km')
        for L, T, R, B, u in boxes:
            if l < R and l + n > L and y - size * k < B and y > T: sys.exit(f'{name}: "{t}" and "{u}" overlap')
        boxes.append((l, y - size * k, l + n, y, t)); return tag(k, round(x, 1), round(y, 1), t, anchor, size)
    for p in m.get('pins', []):
        x, y = xy(*p['at'])
        if p.get('in') and not inside(p['in'], x, y): sys.exit(f'{name}: the pin "{p["en"]}" is not in {p["in"]}. Check its longitude and latitude')
        if not (x0 + 12 * k < x < x0 + w - 12 * k and y0 + 34 * k < y < y0 + h - 4 * k): sys.exit(f'{name}: the pin "{p["en"]}" is off the map')
        o += pin(k, x, y); dx, dy, an = SIDE[p.get('side', 'below')]
        if p.get(lang): o += label(x + dx * k, y + dy * k, p[lang], an, 15)
    for t in m.get('words', []): x, y = xy(*t['at']); o += label(x, y, t[lang], 'middle', 13)
    return base(x0, y0, w, h, m['alt'][lang].replace('"', '&quot;'), lambda _: o, m.get('on', []))

def french(m):
    words = PAGES['fr.html']
    for a in sorted(words, key=len, reverse=True): m = m.replace(a, words[a])
    return m
SPECIAL = {'rem': lambda: base(-450, -330, 850, 637, 'Map of the REM light rail network, from Deux-Montagnes and Anse-à-l’Orme in the west, through downtown, to Brossard on the South Shore.', rem),
 'lasalle': lasalle,
 'homes': lambda: base(-118, -192, 420, 330, 'Map of central Montréal with the number of housing projects in each borough: Plateau 5, Sud-Ouest 5, Mercier–Hochelaga-Maisonneuve 3, Ville-Marie 2, Villeray–Saint-Michel–Parc-Extension 2, Verdun 2, Rosemont 1, Outremont 1, Ahuntsic-Cartierville 1, and 1 further up the island.', homes, [h[0] for h in HOMES])}

if __name__ == '__main__':
    issue = json.load(open(sorted(glob.glob(here + '/issues/*.json'))[-1]))
    for name in PAGES:
        lang = 'fr' if name == 'fr.html' else 'en'; s = open(folder + name).read(); M = {'defs': defs}
        for n, m in issue['maps'].items():
            M[n] = drawn(n, m, lang) if isinstance(m, dict) else french(SPECIAL[m]()) if lang == 'fr' else SPECIAL[m]()
        have = re.findall(r'<!--map ([\w-]+)-->', s)
        if sorted(have) != sorted(M): sys.exit(f'{name}: the page has the maps {sorted(have)}, the issue file {sorted(M)}')
        for n, m in M.items(): s = re.sub(rf'(<!--map {n}-->).*?(<!--/map-->)', lambda q: q[1] + m + q[2], s, flags=re.S)
        open(folder + name, 'w').write(s); print(name, len(M) - 1, 'maps drawn')
