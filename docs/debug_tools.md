# Debug tools

Run everything from the project folder with `py -3.11`. PCSX2 runs headless and silent. Put the path of the fork's `pcsx2-gsrunner` folder in `PCSX2_RUNNER` or in `work/emu/runner.txt`, and the BIOS file in `PS2_BIOS`.

| Command | Does |
| --- | --- |
| `tools/extract.py` | checks the Japanese disc and extracts it to work/source |
| `tools/build.py [VERSION]` | builds the English disc (20 s) |
| `tools/verify.py [IMAGE]` | compares a build with the original disc and with the translation |
| `tools/package.py [VERSION]` | makes the xdelta patch and tests it on the Japanese disc |
| `tools/text.py` | checks codes, widths, line counts and glyph limits of every record |
| `tools/font.py` | builds the font and saves simulated text boxes |
| `tools/review.py FILE [FROM TO]` | Japanese and English side by side (needs work/source) |
| `tools/gfx.py`, `tools/gfxview.py` | redraw / preview textures |
| `tools/fontpair.py` | puts a font preview under the real game picture: work/ui/font_pair.png |
| `tools/uimap.py` | UI coordinates and labelled screenshots: work/ui |
| `tools/movsub.py` | size of the subtitle table and code |
| `tools/mkglossary.py` | writes the glossary, finds contradicting spellings |
| `tools/strip_jp.py` | writes the committable `.en.json` files; run before a commit. `unpack` does the reverse in a fresh clone |
| `tools/emu.py -i IMAGE -l STATE CMD...` | scripted input, screenshots, memory pokes, save states |
| `tools/play.py ROUTE STAGE` | plays a stage by itself and saves contact sheets in work/emu/play |
| `tools/win.py NAME SEED ENEMIES` | wins the battle in state eNAME with random attacks, for the scenes after it |
| `tools/ptest.py RUN NAME CMD...` | playtest session with its own memory card, full-size pictures, win and lose commands |
| `tools/ref.py ADDRESS`, `tools/dis.sh START END` | code references, disassembly |

## Useful addresses (SLPS-20380)
- 0x2A98C0: progress block (0xAFC bytes). Words set to 1 unlock modes, machines and stages: `work/emu/unlock.txt`, poked on the title screen.
- 0x2A9264 + 0x90*n: health (float, 1000 = full). n = 0 player, 1 enemy, 2 partner, 3 second enemy.
- 0x2ABEAC: 1 while lock-on is active in battle.
- 0x2757D0 + 16*n: names of the story movies (testing another clip = change the digit).
- 0x27CBFC: movie player object, +0x74 = frame number. 0x2A3BC0: resident font.

- 0x28A890 (512 bytes) and 0x28A810 (128 bytes): lists of textures and palettes the game believes are in video memory. Zero them if something is drawn invisible. 0x28A888 is the font's palette.
- 0x1A3900 draws a text object; +0x14 = text position, +0x44/0x46 = x/y, +0x48 = width, +0x4A = lines, +0x1E = letters shown.

`GAME=<image>` in the environment makes `tools/play.py` use another image, for example the original disc.

Save states hold the old executable: make new ones after changing code (`n0` title, `n3` main menu with everything unlocked).
