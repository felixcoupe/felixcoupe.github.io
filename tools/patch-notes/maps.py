"""Draws the small maps in montreal-patch-notes: python3 tools/patch-notes/maps.py
Each map fills the gap between <!--map NAME--> and <!--/map-->, so everything else in the page is written by hand.
To place something new, give xy() its longitude and latitude, and add a map to MAPS."""
import json, os, re
here = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(here + '/shapes.json'))
folder = here + '/../../montreal-patch-notes/'
PAGES = {'index.html': {}, 'fr.html': {  # the French page gets the same maps, with these words swapped
 'St. Lawrence River': 'Fleuve Saint-Laurent', 'Rue Gordon': 'Rue Gordon', '3e Avenue': '3e Avenue', 'Downtown': 'Centre-ville', 'Old Montréal': 'Vieux-Montréal',
 'Street map of Verdun by the river. The rebuilt part of boulevard LaSalle, from 3e Avenue to rue Gordon, is marked in orange.': 'Plan de Verdun au bord du fleuve. La partie refaite du boulevard LaSalle, de la 3e Avenue à la rue Gordon, est en orange.',
 'Map of central Montréal with the number of housing projects in each borough: ': 'Carte du centre de Montréal avec le nombre de projets de logements par arrondissement : ', ', and 1 further up the island.': ', et 1 plus loin dans l’île.',
 'Map of Montréal with pins on Saint-Laurent and Parc Jean-Drapeau.': 'Carte de Montréal avec des repères à Saint-Laurent et au parc Jean-Drapeau.',
 'Map of southwest Montréal with a pin on Aréna Georges-Mantha.': 'Carte du sud-ouest de Montréal avec un repère à l’aréna Georges-Mantha.',
 'Map of the REM light rail network, from Deux-Montagnes and Anse-à-l’Orme in the west, through downtown, to Brossard on the South Shore.': 'Carte du REM, de Deux-Montagnes et de l’Anse-à-l’Orme, à l’ouest, jusqu’à Brossard, sur la Rive-Sud, en passant par le centre-ville.',
 'Map of downtown Montréal with a pin on Place de la Grande-Paix in Old Montréal.': 'Carte du centre-ville de Montréal avec un repère à la place de la Grande-Paix, dans le Vieux-Montréal.',
 'Map with Le Sud-Ouest borough marked.': 'Carte où l’arrondissement du Sud-Ouest est indiqué.'}}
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

paix = xy(-73.5548492, 45.5019892); arena = xy(-73.59552, 45.466947); e67 = xy(-73.5340211, 45.5115782)
MAPS = {
 'defs': defs,
 'lasalle': lasalle(),
 'homes': base(-118, -192, 420, 330, 'Map of central Montréal with the number of housing projects in each borough: Plateau 5, Sud-Ouest 5, Mercier–Hochelaga-Maisonneuve 3, Ville-Marie 2, Villeray–Saint-Michel–Parc-Extension 2, Verdun 2, Rosemont 1, Outremont 1, Ahuntsic-Cartierville 1, and 1 further up the island.', homes, [h[0] for h in HOMES]),
 'winter': base(-215, -170, 460, 345, 'Map of Montréal with pins on Saint-Laurent and Parc Jean-Drapeau.', lambda k: pin(k, -98, 14) + pin(k, *e67) + tag(k, -98, 42, 'Saint-Laurent', 'middle') + tag(k, 236, 2, 'Parc Jean-Drapeau', 'end'), ['Saint-Laurent']),
 'arena': base(0, -8, 200, 150, 'Map of southwest Montréal with a pin on Aréna Georges-Mantha.', lambda k: pin(k, *arena) + tag(k, arena[0], arena[1] + 17 * k, 'Aréna Georges-Mantha', 'middle') + tag(k, 126, 26, 'Le Sud-Ouest', 'middle', 13), ['Le Sud-Ouest']),
 'rem': base(-450, -330, 850, 637, 'Map of the REM light rail network, from Deux-Montagnes and Anse-à-l’Orme in the west, through downtown, to Brossard on the South Shore.', rem),
 'paix': base(70, -50, 112, 84, 'Map of downtown Montréal with a pin on Place de la Grande-Paix in Old Montréal.', lambda k: pin(k, *paix) + tag(k, paix[0] - 13 * k, paix[1] - 8 * k, 'Old Montréal', 'end') + tag(k, 122, -36, 'Ville-Marie', 'middle', 13), ['Ville-Marie']),
 'sudouest': base(-20, -52, 260, 195, 'Map with Le Sud-Ouest borough marked.', lambda k: tag(k, 107, 72, 'Le Sud-Ouest', 'middle', 17), ['Le Sud-Ouest']),
}
for name, words in PAGES.items():
    s = open(folder + name).read()
    for n, m in MAPS.items():
        for a in sorted(words, key=len, reverse=True): m = m.replace(a, words[a])
        s, c = re.subn(rf'(<!--map {n}-->).*?(<!--/map-->)', lambda q: q[1] + m + q[2], s, flags=re.S)
        if c != 1: print(name, n, f'FOUND {c} TIMES')
    open(folder + name, 'w').write(s); print(name, 'done')
