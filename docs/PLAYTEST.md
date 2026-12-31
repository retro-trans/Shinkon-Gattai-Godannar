# Playtest report: Godannar English patch, 2026-12-30

Result: three stages cleared, every menu reachable in that span visited, one deliberate defeat with retry, one defect found and fixed (B01). No crash, hang, missing letter or untranslated text was seen in the scenes played.
The screenshots are kept outside the repository because they show the game's artwork.

## Setup
| | |
| --- | --- |
| Game | Shinkon Gattai Godannar!! (PS2, SLPS-20380), English |
| First build | v0.1.0, sha1 `081e949b800431e63161854e1b17216daf5fc4ff` |
| Fixed build | v0.1.1, sha1 `c9eee7aec49707e1f4b0cb504c0bff37c5917a6e`, released as v0.8.0 |
| Emulator | [headless PCSX2 fork](https://github.com/headless-emu/pcsx2), BIOS scph10000, no window, no sound output |
| Command | `py -3.11 tools/ptest.py work/playtests/RUN NAME [-l STATE] [-i IMAGE] CMD...` (commands are explained at the top of the file) |
| Controls | START confirms and skips scenes, Cross cancels, directions move; square, triangle, circle, L1, R1 fight |
| Memory cards | a separate card folder per session; no personal save was touched |

## Cheats
- Battles: own health held full, enemy health set to 1 (0x2A9264 + 0x90 * n), then random attacks.
- Extra modes, machines, maps and the helmet option: progress words set in memory (`work/emu/unlock.txt`). They were not earned by play.
- Defeats: these assists off; own health lowered to 50 so that the enemy wins soon.

## Route
| Part | Build | Result |
| --- | --- | --- |
| Boot without a card (NO and YES), new card, card with a save | 0.1.0, 0.1.1 | good |
| Love stage 1: all scenes, launch movie with subtitles, battle, victory scene | 0.1.0 | cleared |
| Love stage 1: defeat, CONTINUE, second defeat, GO MENU | 0.1.0 | retry and return work |
| Save after stage 1, cold boot, stage 2 open in the list | 0.1.0, then 0.1.1 | progress kept |
| Love stage 2: scenes, machine selection, battle, victory scene | 0.1.0 and 0.1.1 | cleared |
| Love stage 3: scenes, battle, victory scene | 0.1.1 | cleared |

## Menus
| Menu | State |
| --- | --- |
| Main menu, fresh and with everything unlocked | visited |
| Tale of Love and Tale of Sorrow: difficulty, stage list | visited |
| Options: sound, volumes, screen position, controls, 3D cut-ins, pilot helmets | visited; changing a button assignment not confirmed |
| Save / Load: format, save, overwrite NO and YES, load, cancel | visited |
| Versus: 1P vs CPU played to the victory line, 1P vs 2P machine selection, CPU vs CPU match | visited |
| Co-op Versus: 1P & CPU played to the time attack result with rank; 1P & 2P machine selection | visited |
| Survival: win, defeat, result | visited |
| Mini-Robo Versus (hidden entry): match with victory line | visited |
| Ranking: three tables | visited |
| After-School Battle: opening, defeat, result, closing scene | visited |
| Pause menu | visited |
| Two-player matches | blocked: the test driver has one controller |
| "... is now available" messages, load errors, card full, damaged save | not seen |

## Defects
### B01 Machine names leave their black band (fixed in v0.1.1)
- Seen: machine selection of Survival, Versus and Co-op, v0.1.0. Two-word names stood on two lines, and TWIN DRIVE MODE below its name, so white letters covered the pictures.
- Expected: one line inside the band, as on the Japanese disc.
- Cause: `robots()` in `tools/gfx.py` stacked the words.
- Fix: words are placed side by side on one sloped baseline, at most as wide as the Japanese name or 226 units; mode text is small at the right. Only `psel_rb*.tmz/.spz` changed; no code changed.
- Replay: cold boot of v0.1.1, all 17 machines looked at in Survival, and one of the changed pictures in Versus. Clean. `tools/verify.py`: PASS.

### Looked at and left alone (same on the Japanese disc)
- Long names in unselected rows of the machine list run off the right edge; the selected row slides in and shows the whole name.
- The times in the time attack ranking cover the left machine plate.

### Emulator only
- "No memory card (PS2) is inserted." appears after a save state is loaded with another card folder. It does not happen after a normal boot.

## Limits
Emulator only, no real console. Pictures were taken every 50 frames in scenes, so a short line can be missed. Stages 4-15 and Tale of Sorrow were not replayed in this run; see [COVERAGE.md](COVERAGE.md) for the earlier tour.
