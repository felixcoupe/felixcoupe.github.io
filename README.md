# Side sites

Source for three websites on Cloudflare Workers. This branch is separate from the CV site on `main`; do not merge it.

| Folder | Address |
| --- | --- |
| `data-centre-map/` | https://data-centre-map.laneswim.workers.dev |
| `global-emissions/` | https://global-emissions.laneswim.workers.dev |
| `before-it-expires/` | https://before-it-expires.laneswim.workers.dev (not listed by search engines until its rules are reviewed by a lawyer or licensed consultant) |

To change one: edit the folder, run `python3 tools/build.py <folder>`, commit both the folder and `dist/`, and push. The Worker (`worker/worker.js`) picks it up within about ten minutes of a visit, after checking every file. `/health` shows the version it serves.

Data:
- Map: `tools/map/`, see `tools/map/README.md`.
- Emissions: `tools/emissions/build.py`, explained at its top. Companies (`const C`) and reporting rules (`const R`) are written in `global-emissions/story.html`, and the script copies them to the dashboard.
- Permit guide: everything is in `before-it-expires/index.html`. `const NEWS` is the news list, newest first: date, who it is for (`work`, `study`, `pr`), title, text, who is affected, what to do, link, link text. `const PLAN` and `const DOCS` hold the steps, dates, fees and documents: change those only with Felix's yes.

Data licences: the map's site list is under the ODbL. Sources and credits are in each site's About or Method section.
