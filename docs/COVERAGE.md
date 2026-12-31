# Coverage of build 0.8.0

The same disc as test build 0.1.1, sha1 `c9eee7aec49707e1f4b0cb504c0bff37c5917a6e`, from the original image `991d80ddea9e414d16b582485d825ee33cfcfcd0`.

## Translation

| Source of text | Amount | State |
| --- | --- | --- |
| Tale of Love (`story01`) | 448 records | translated, reviewed, in the build |
| Tale of Sorrow (`story02`) | 319 records | same |
| After-School Battle (`story00`) | 64 records | same |
| Battle and victory lines (`vs`, `minivs`) | 137 + 110 records | same |
| System and memory card messages (`system`) | 56 records | same |
| Viewer and sample texts (`sample`) | 46 records | same |
| Textures with Japanese | menus, 30 stage titles, speaker and robot names, gauges, After-School logo, staff roll | redrawn |
| Movies | 4 clips, 21 cues | subtitled |
| Save title in the console browser | 1 | translated |

1,180 text records, 0 missing; `tools/verify.py` reads them back from the finished disc. The executable holds no Japanese text.
Review: accuracy, editorial and proofreading passes on every record. The translation has not been checked by a second person.

Kept on purpose: the Japanese title logo (it contains the word GODANNAR), and leftover textures the game never shows (`dm_title*`, `dm_tttl_*`, `psel_img0`, `dm_ttl_txt`).

Uncertain:
- Readings of staff names that have no published romanisation: Teruhiko Uemura, Yoshito Motogashi, Tetsunari Watanabe, Seiji Handa, Kazumaro Akagi, Hidetaka Nakajima, Nobuo Hase, Masaru Matsuoka, Michio Nakata, Hitoshi Yagi, Kimihiko Inotani, Takatoshi Hamano, Nobuko Fujimura, Toshiyasu Miyabe.
- Movie `rb02`: "Dannar, on!" and "Revolver, open!" were transcribed by ear.

## Playtest (PCSX2, headless)

(T) = seen on an early 0.1.0 build, (F) = seen on the final 0.1.0 build, which adds the empty-box fix, the save title and one credits name. (P) = seen in the playtest [PLAYTEST.md](PLAYTEST.md) on 0.1.0 or 0.1.1. Build 0.1.1 differs from 0.1.0 only in the machine name pictures.

| Part | Checked | Result |
| --- | --- | --- |
| Boot without a card, boot with a card, title, main menu | T, F | good |
| Format card, save, overwrite prompt, cold reboot, automatic and manual load | T; automatic load also F | progress kept |
| Tale of Love, stages 1-15 | all started; stages 1-3 again on P; every battle won and the scene after it seen, except that some were seen on T only. Stages 1, 4, 11, 13 on F | good; stage 4 needed the fix |
| Tale of Sorrow, stages 1-15 | same. Stages 1, 4, 7-11, 13, 14 on F | good |
| Both endings, whole staff roll (after Tale of Love) | T | good |
| After-School Battle | title, first scene, battle chatter up to 78 wins, F; defeat, result and closing scene, P | good |
| Mini-Robo | one match with victory line, T, P | good; other pilots' lines not seen |
| Co-op Versus | five battles, time attack result, P | good; two-player match not tested |
| Survival | win, defeat, result, P | good |
| Versus | selection screens, F; match to the victory line, P | good; other pilots' victory lines and two-player match not seen |
| Ranking | time attack, survival and Mini-Robo tables, F | good |
| Options, Controls | T | good |
| Movies and subtitles | all 4 clips, every cue, T; stage 1 and 4 movies in normal story play on F | good |

Contact sheets were checked by sampling a picture about every 110 frames, so not every single line was read on screen. Lines not seen are covered by the width check in `tools/text.py` (0 problems) only.
Battles were won with health changed in memory. No test on a real console, and no complete normal playthrough.

## Test pictures (`work/ui`)
`font_pair.png` font preview against the game (`tools/font.py`, then `tools/fontpair.py`); `labelled_*.png` and `ui.json` element positions (`tools/uimap.py`); `movie_rb00_sub.png`, `controls.png`, `staff_roll.png`.
