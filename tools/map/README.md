# Data for the data centre map

Fetch these into one folder, then run `python3 tools/map/build_sites.py <folder> data-centre-map <YYYY-MM-DD>`:

| File name | Source | Licence |
| --- | --- | --- |
| `osm.json` | `public/data/data-centers.json` in github.com/koala73/worldmonitor (clone with git) | OpenStreetMap, ODbL; power from PNNL, CC BY 4.0, with the S&P notice shown in the About tab |
| `epoch.csv` | https://epoch.ai/data/data_centers/data_centers.csv | Epoch AI, CC BY 4.0 |
| `epoch-timelines.csv` | https://epoch.ai/data/data_centers/data_center_timelines.csv | Epoch AI, CC BY 4.0 |
| `europe.csv` | https://mechana.ai/dcmap/data/dcmap_sites.csv | mechana.ai and DCWatch by Hubblo, ODbL |
| `us.csv` | https://mechana.ai/dcmap/data/us/dcmap_us_sites.csv | mechana.ai, SueDataCenters.org, Compute Atlas, Epoch AI, CC BY 4.0 |
| `atlas.csv` | https://kiankyars.github.io/datacenter-atlas/downloads/latest/projects.csv | Data Center Atlas, CC BY 4.0 |

A CSV can also be a saved web_fetch result (JSON with `full_content`): name it as above and the script unpacks it.

When `sites.json` has changed, `tools/build.py data-centre-map` first runs `tools/map/layout.py` (numpy and OpenCV, about 20 seconds). That rebuilds `view-count.json`, `view-power.json` and `view-size.json`, the islands and plots of the infographic. Commit them with the rest.

- `edits.json`: corrections found in the news, applied last. `set` changes a site by id, `add` adds one, `"drop": true` removes one. Fields: `n` name, `o` owner, `mw`, `st` (0 running, 1 being built, 2 approved, 3 proposed), `yr` opened, `ex` due, `an` announced, `u` source link, `la`, `lo`, `ap` 1 if the place is only the town. An added site also needs an `id` that starts with `n-`.
- `epoch-coords.txt`: name, MW, owner, users, place, country, latitude, longitude. The MW is only a fallback.
- `osm-extra.json`: building outlines and start years from OpenStreetMap. `natural-earth.json`: city names and borders.
- `countries.py`: makes `data-centre-map/countries.json`, the drawn globe. Only needed if the borders change.
- `data-centre-map/news.json`: the News tab, newest first.
- `data-centre-map/logos.json`: optional, `{"Owner name": "file.svg"}` for logo files Felix has permission to use. Never add one yourself.
- `continents.json`: which continent each country is drawn with on the infographic.
