# Montréal Patch Notes

Montreal's week, written like a game update, in English and French. One issue a week, Monday to Sunday, numbered by year and week (`26.51`). It goes live without anyone reading it first, so the rules below come before everything else, a full page included.

| File | What it is |
| --- | --- |
| `../../montreal-patch-notes/index.html`, `fr.html` | The issue, in English and French. Words and pictures are edited here by hand. |
| `../../montreal-patch-notes/switch.js` | The language switch. Leave it alone. |
| `issues/26.51.json` | One file a week: dates, maps, and the safety log of every story. The newest one counts. |
| `maps.py` | Draws the maps from the issue file. |
| `test.py` | Opens the pages at nine sizes and tries the switch. `--preview` also makes the two link pictures again. |
| `check.py` | The last gate. `--draft` leaves out the question whether `test.py` ran. |
| `../build.py montreal-patch-notes` | Runs `check.py`, and builds nothing if one line fails. |

## What may be published

The page is a cheerful, useful, neutral note on how the city works: streets, transit, parks, pools, rinks, libraries, prices, services, opening dates, weather that already happened, small historical facts. **If you have to think about whether a story is safe, it is not: leave it out.** Nobody misses a story that is not there. These rules lower the risk. They are not legal advice, and no rule removes it all.

Answer eight questions for each story, in its `risk`. Only a plain `"no"` lets a story in.

1. `person`: does it name, show or let people recognise a private person, or say anything about a named person? Name no one at all, politicians and spokespeople included: "the city", "the borough", "the STM". In Quebec, using a name for anything but the legitimate information of the public can invade privacy (Civil Code, art. 36).
2. `crime`: is it about a crime, an accident with people hurt, a death, a fire in a home, a missing person or the police? Also no transit stop that may have been caused by someone hurt or ill.
3. `court`: is it about a trial, a lawsuit, an investigation, a complaint against someone, a tribunal or a labour dispute's rights and wrongs?
4. `blame`: could a person, business, union or group say that it harms their reputation? **In Quebec even a true statement can be a fault** if it is published without good reason or care (Civil Code, art. 1457; Prud'homme v. Prud'homme, 2002 SCC 85; Néron, 2004 SCC 53). So no fault, motive, waste, incompetence, delay "because of" someone, and nothing negative about a private business, a contractor included. A public service can have a "known bug" if the service itself says so.
5. `private`: does it use something that is not public: a leak, a private group, a document behind a login, a post by a private person?
6. `copied`: does it hold sentences, a photo, a map, a logo, a drawing, a character or a chart taken from somewhere? Write every sentence yourself and draw every picture yourself. Facts are free, wording is not. Never a logo, a mascot, a game's name or art. Always name and link the source.
7. `divisive`: would two reasonable neighbours fall out over it? No parties, politicians, elections, polls, language law, secularism, immigration, religion, war, protests, policing, homelessness, drugs, gender, race, the budget's merits. A council decision may appear only for what changes in daily life (a price, a date, a service), with no side taken and no vote count.
8. `harm`: could somebody be hurt, lose money or miss a right by relying on it? No health, safety, legal or money advice, and nothing on an emergency or a closure for danger. For a deadline or a price, link the official page.

Jokes are about cones, potholes, winter and game words, never about people, a neighbourhood, a group, an accent or a language.

In an election period (municipal, provincial or federal) leave out every announcement by a government or a politician.

## Sources

- Each story needs one official source (the city, a borough, the STM, the REM, the ARTM, a park, a museum, the government), or two independent news sources. Open every page yourself in the run. A search excerpt is not a source.
- Every number, name and date must be in a source you opened. If two sources disagree, say whose number it is, or leave it out. A promise is a promise ("the city plans"), not a fact.
- Good places to start: montreal.ca news and notices for the city and all boroughs, stm.info, rem.info, artm.quebec, parcjeandrapeau.com, espacepourlavie.ca, the open data portal, then CityNews, La Presse, Radio-Canada, Noovo, Métro, MTL Blog, The Gazette. Mix boroughs: not only the centre.
- If a site refuses a request, use another source. Never go around a block or a paywall.

## Writing an issue

- 5 to 11 stories in four sections, always in this order: Buffed, Nerfed, Known bugs, Fixed and small print. A section has at least one story. Then 4 (or 2) coming items. Aim for 9 stories. If fewer than 5 are safe and well sourced, publish nothing that week.
- A story: a big number, a title, 2 to 4 short sentences, sources, a picture. Under 360 characters in English and 420 in French. At most one game word in a story, where it helps.
- The French is written for Montrealers, not translated word by word: "nid-de-poule", "stationnement", "arrondissement", "la Ville". French spacing: a no-break space before `: % $ »`, inside `17 000` and `8 h 33`, and `1<sup>er</sup>`. Decimals take a comma. `?` and `!` take no space before them. Read it aloud once more at the end.
- Say "in French" or "en anglais" after a source in the other language.
- Update everywhere: the patch number and dates (header, `description`, `og:title`, `og:description`), the one-line summary, and the three name tags in the street picture if they no longer fit the week. A tag's `textLength` belongs to its width: keep the words about as long.
- Never change the styles, `switch.js`, the menu or the footer's notice and credits.

## Pictures

- Every story has one. If it has a place, it gets a map. Otherwise draw a small flat picture in the same style: SVG, `viewBox="0 0 300 200"`, dark outline `#1f1726`, orange `#ff7a2b`, cream `#fbf2e0`, teal `#7fb0b5`, brick `#98382a`, `var(--glass)`. Look at the ones in the page and in git history. A picture that counts things must show exactly that many. Give each an `aria-label`.
- An `id` in a drawing must be used once in the page. Delete the ones that the old stories used.
- Maps come from the issue file. In the page put `<!--map NAME--><!--/map-->`, then run `maps.py`:

```json
"arena": {"centre": [-73.5859, 45.4699], "km": 10, "on": ["Le Sud-Ouest"],
  "pins": [{"at": [-73.59552, 45.466947], "in": "Le Sud-Ouest", "en": "Label", "fr": "Étiquette", "side": "below"}],
  "words": [{"at": [-73.5693, 45.4883], "en": "Le Sud-Ouest", "fr": "Le Sud-Ouest"}],
  "alt": {"en": "Map of …", "fr": "Carte de …"}}
```

  Longitude first. `km` is the width, 5 or more. `on` colours boroughs. `side` is below, above, left or right. Take the coordinates from a source (the city's open data, OpenStreetMap, Wikipedia), never from memory, and always give `in`, which checks that the pin is in that borough. `"rem": "rem"` draws the whole REM network.

## Correcting a mistake

A mistake in the live issue is corrected the same day in both files, with the story's `claims`. If someone asks for a correction, or a story turns out to break a rule, take the story out first and discuss it later.

## His wishes

- Published automatically every week, nothing too controversial, and the legal risk checked every time. (26 December 2026)
- French and English on one page, with a switch that does not reload. A small stylised map for anything with a place, and plenty of pictures. Good on phone, iPad and computer. (26 December 2026)
