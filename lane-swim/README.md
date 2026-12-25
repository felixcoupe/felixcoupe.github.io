# Montreal lane swim finder

A map of Montreal's indoor pools with lane swimming. English at `/`, French at `/fr/`.

- `pools.json` holds the pools, times and prices. The format is explained at the top of `refresh.py`.
- `refresh.py` rebuilds the city pools from their montreal.ca pages. Pools marked `"own":1` are read by hand.
- `map.js` draws the map (MapLibre GL in `vendor/`, tiles from OpenFreeMap). `app.js` does everything else.
- Travel times are estimated in the browser from distances and the metro and REM lines.

The site is served by a Cloudflare Worker, which copies the branch `lane-swim-finder` every hour at 23 minutes past.
Changes are tried on the branch `lane-swim-next` first.

Licences: MapLibre GL JS (BSD, `vendor/`), Archivo (OFL, `fonts/`), map data © OpenStreetMap contributors, City of Montreal open data (CC BY 4.0).
