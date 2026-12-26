# Side sites

Source for five websites on Cloudflare Workers. This branch is separate from the CV site on `main`; do not merge it.

| Folder | Address |
| --- | --- |
| `data-centre-map/` | https://data-centre-map.laneswim.workers.dev |
| `global-emissions/` | https://global-emissions.laneswim.workers.dev |
| `before-it-expires/` | https://before-it-expires.laneswim.workers.dev (not listed by search engines until its rules are reviewed by a lawyer or licensed consultant) |
| `montreal-patch-notes/` | https://montreal-patch-notes.laneswim.workers.dev (not listed by search engines while Felix tests it with ten readers) |
| `third-degree/` | https://third-degree.laneswim.workers.dev (a daily guessing game; not listed by search engines yet) |

To change one: edit the folder, run `python3 tools/build.py <folder>`, commit both the folder and `dist/`, and push. The Worker (`worker/worker.js`) picks it up within about ten minutes of a visit, after checking every file. `/health` shows the version it serves.

Data:
- Map: `tools/map/`, see `tools/map/README.md`.
- Emissions: `tools/emissions/build.py`, explained at its top. Companies (`const C`) and reporting rules (`const R`) are written in `global-emissions/story.html`, and the script copies them to the dashboard.
- Permit guide: everything is in `before-it-expires/index.html`. `const NEWS` is the news list, newest first: date, who it is for (`work`, `study`, `pr`), title, text, who is affected, what to do, link, link text. `const PLAN` and `const DOCS` hold the steps, dates, fees and documents: change those only with Felix's yes.
- Patch notes: the text is written by hand in `montreal-patch-notes/index.html` (English) and `fr.html` (French). A correction goes in both, and both keep the same blocks in the same order, because `switch.js` swaps one for the other without reloading. The maps come from `tools/patch-notes/maps.py`, which fills the gaps between `<!--map ...-->` and `<!--/map-->`.
- Third Degree: the puzzles are in `tools/third-degree/days/`, see `tools/third-degree/README.md`. Its Worker runs the newest `worker/worker.js`, which allows more files, as every day is a file of its own.

Data licences: the map's site list is under the ODbL. Patch notes maps: shorelines and streets from OpenStreetMap (ODbL), borough limits from the Ville de Montréal (CC BY 4.0). Sources and credits are in each site's About or Method section.
