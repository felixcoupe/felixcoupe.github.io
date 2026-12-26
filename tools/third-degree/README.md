# Third Degree

A daily guessing game. Eight themes (`history football science games music screen places books`, in this order), each with three answers a day: easy, medium, hard. A player starts each answer with 10 points and one free clue, and turns over five clue cards in any order for 1, 1, 2, 2 and 3 points. A wrong guess costs 1 point. Everything a player does stays in their browser.

| File | What it is |
| --- | --- |
| `days/YYYY-MM-DD.json` | The puzzles, one file for each day. Edit these. |
| `build.py` | Checks every day and writes the files in `third-degree/`. `python3 tools/build.py third-degree` runs it for you. |
| `test.py DATE...` | Plays those days in a browser at phone, iPad and computer size. |
| `look.py` | Looks facts up in saved Wikipedia pages. |
| `../../third-degree/match.js` | Decides whether a guess is right, close or wrong. |

A day changes at midnight where the player is, so the first players get it at 10:00 UTC the day before. Keep at least three days ready. Never leave out a day.

## One puzzle

```json
{"kind": "Person", "answer": "Cleopatra", "ok": ["cleopatra vii"], "free": "the free clue, vague and intriguing",
 "clues": [[1, "Family", "..."], [1, "Capital", "..."], [2, "Died", "..."], [2, "Afterwards", "..."], [3, "Partners", "..."]],
 "fact": "one surprising line, shown at the end", "source": "https://en.wikipedia.org/wiki/Cleopatra"}
```

- `kind` is always visible: Person, Event, Song, Film, Club, Theorem, Animal and so on. At most 16 characters.
- `ok` holds every other name that a fair player might type: surname, nickname, original title, common misspelling, spelled-out or shortened form. Small slips in spelling are allowed for already.
- The label (at most 24 characters) shows on the back of the card, so that players can choose. It must not give the answer away.
- The free clue is at most 110 characters, a clue 90, the fact 180.
- The free clue should fit many things, the two 1-point cards narrow it down, the 2-point cards let a fan get it, and after the 3-point card most people know.

## His wishes

- The site is always light, also on a device in dark mode. (26 December 2026)
- It is made for phones, iPads (both ways round) and computers. `--z` in `app.css` enlarges the page on bigger screens. (26 December 2026)
