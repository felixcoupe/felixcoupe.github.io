# Side sites

Source for three websites on Cloudflare Workers. This branch is separate from the CV site on `main`; do not merge it.

| Folder | Address |
| --- | --- |
| `data-centre-map/` | https://data-centre-map.laneswim.workers.dev |
| `global-emissions/` | https://global-emissions.laneswim.workers.dev |
| `before-it-expires/` | https://before-it-expires.laneswim.workers.dev (pinned to one commit, not listed by search engines) |

To change the first two: edit the folder, run `python3 tools/build.py <folder>`, commit both the folder and `dist/`, and push. The Worker (`worker/worker.js`) picks it up within about ten minutes of a visit, after checking every file. `/health` shows the version it serves.

Data for the map is rebuilt with `tools/map/`; see `tools/map/README.md`.

Data licences: the map's site list is under the ODbL. Sources and credits are in each site's About or Method section.
