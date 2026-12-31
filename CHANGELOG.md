# Change log

## 0.8.0 - 2026-12-31
First public release. The disc is identical to test build 0.1.1; only the version number changed.

## 0.1.1 - 2026-12-30
- Machine selection: robot names stay on one line inside their black band. Before, two-word names and "TWIN DRIVE MODE" covered the pictures.
- New tool `tools/ptest.py` for playtests with their own memory card. Report of the first playtest: `docs/PLAYTEST.md`.
- The disc can be rebuilt from a fresh copy of the repository: new `tools/extract.py` and `tools/package.py`, and `tools/strip_jp.py unpack`. The built disc is unchanged.

## 0.1.0 - 2026-12-30
First English build of Shinkon Gattai Godannar!! (PS2, SLPS-20380).

- All 1,180 text records are in English: both story routes, After-School Battle, battle lines, system and memory card messages, viewer menus.
- Menus, stage titles, speaker names, robot names, gauge labels, the After-School Battle logo and the staff roll are redrawn in English.
- Timed English subtitles for the opening song, both launch movies and the combination movie, drawn by the game itself; the video files are unchanged.
- New proportional Latin font (Roboto Condensed Bold). Story text appears at two frames per letter instead of four.
- Fixed a bug of the original game: in Tale of Love stage 4 the boxes after the battle stayed empty (the movie before the battle overwrites the text colours in video memory). The lines now appear.
- The save file is called "Godannar!!" in the console's memory card browser.
- The Japanese title logo is kept: it already contains the word GODANNAR.
