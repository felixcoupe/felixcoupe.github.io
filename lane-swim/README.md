# Montreal lane swim finder

The files behind montreallaneswim.com: a static page, in English and French, that shows lane swims at Montreal's public indoor pools.

- `index.html`, `fr/index.html`, `style.css`, `app.js`: the site. No build step.
- `pools.json`: the timetables, one pool per line.
- `refresh.py`: rebuilds `pools.json` from saved copies of the pools' pages on montreal.ca. Its first lines explain the format.

Pool names, addresses, phone numbers and positions are adapted from City of Montreal open data,
[Lieux et bâtiments à vocation publique](https://www.donneesquebec.ca/recherche/dataset/vmtl-lieux-batiments-vocation-publique), CC BY 4.0.
Independent, and not endorsed by the City of Montreal.
