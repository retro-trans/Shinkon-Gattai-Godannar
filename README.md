# Shinkon Gattai Godannar!! — translation project

An English translation of **Shinkon Gattai Godannar!!** (PlayStation 2, Bandai, 2004), and the tools it is built with.
It supports the original Japanese release, **SLPS-20380**.

## Contribute

The whole script is translated, but no human has proofread it yet, and nobody has played the game in English from start to finish
without cheats. To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Shinkon-Gattai-Godannar/releases/tag/v0.8.0)**, the first public one. It covers:

- All dialogue and messages: 1,180 text records. That is both story routes, After-School Battle, battle and victory lines, and system
  and memory card messages.
- Text in pictures: menus, 30 stage titles, speaker and robot names, gauges, the After-School Battle logo and the staff roll. The
  Japanese title logo stays, because it already contains the word GODANNAR.
- English subtitles in all four movies, 21 in total. The voices stay in Japanese.
- A proportional English font.
- A fix for a bug in the original game: the dialogue boxes after the battle in Tale of Love stage 4 were empty.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, click
**Refresh catalog**, select your Japanese `.bin` or CHD, choose **Latest** and click **Patch**. Or patch it yourself:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation 2 (CD) | Original (SLPS-20380) | Japanese disc as one raw `.bin` (2352 bytes per sector) | [`Godannar_EN_v0.8.0.xdelta`](https://github.com/retro-trans/Shinkon-Gattai-Godannar/releases/download/v0.8.0/Godannar_EN_v0.8.0.xdelta) |

The patch refuses any other disc. Your Japanese `.bin` must match these values:

| | |
| --- | --- |
| Size | 622,353,312 bytes |
| SHA-1 | `991d80ddea9e414d16b582485d825ee33cfcfcd0` |
| MD5 | `1f0225c36e36ebf02f4a1417d34a0869` |
| SHA-256 | `d4bc105f3e14f7cf551f84658f65b42fe753d38a5843a96d6d41f8edd985b352` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Shinkon Gattai Godannar!! (Japan).bin" Godannar_EN_v0.8.0.xdelta Godannar_EN_v0.8.0.bin

The result must have the SHA-1 `c9eee7aec49707e1f4b0cb504c0bff37c5917a6e`. Put `Godannar_EN_v0.8.0.cue`
from the release next to it and open the `.cue`.

**Start the patched game from a cold boot and load a memory card save.** Emulator save states from another version keep the old program
in memory. Back up your memory card: saves made with the Japanese version have not been tested.

## Check the translation

With your own disc extracted (the first two commands [below](#translate-it)), this prints the speaker, the Japanese and our English:

```sh
python tools/review.py story01 128 144     # records 128 to 144 of Tale of Love
python tools/review.py system              # a whole file
```

The files are `story01` (Tale of Love), `story02` (Tale of Sorrow), `story00` (After-School Battle), `vs` and `minivs` (battle lines),
`system` and `sample`. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translator_guide.md](docs/translator_guide.md)**.

Put `Shinkon Gattai Godannar!! (Japan).bin` in this folder, then:

```sh
python tools/extract.py            # check and extract the disc
python tools/strip_jp.py unpack    # write the English as .txt files
#   ... edit work/translation/en/*.txt, one "ID text" per line ...
python tools/font.py               # make the English font
python tools/gfx.py                # draw the English pictures
python tools/text.py               # check width, length and letters
python tools/build.py              # build the disc in work/output
python tools/verify.py             # read the disc back and check it
python tools/package.py            # make the xdelta patch and test it
python tools/strip_jp.py           # update the JSON files before a commit
```

With no edits, this gives exactly the v0.8.0 disc above. The font has Latin letters and a few accented ones (é è à ä ö ü ç É). Other
letters must be added in `tools/font.py`.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translator_guide.md](docs/translator_guide.md) | **start here**: how to edit lines, format rules, style |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, and shortcuts for testing scenes |
| [docs/FORMATS.md](docs/FORMATS.md) | how the disc, archives, text, font and pictures are stored |
| [docs/MOVIES.md](docs/MOVIES.md) | the movies and their subtitles |
| [docs/HARDWARE.md](docs/HARDWARE.md) | changes that could matter on a real console |
| [docs/COVERAGE.md](docs/COVERAGE.md) | what is translated, what has been tested, and doubtful wording |
| [docs/PLAYTEST.md](docs/PLAYTEST.md) | report of the last playtest |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation, movie subtitles and staff roll |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

They are tested with Python 3.11 on Windows 11:

```sh
pip install numpy pillow opencv-python
```

- You need `gcc` on the PATH, for example from MinGW-w64. The first build compiles the packer `tools/lzs.c` with it.
- `gfx.py` draws some text with the Noto Sans JP font that comes with Windows 11 (`C:\Windows\Fonts\NotoSansJP-VF.ttf`).
- `package.py` needs [xdelta3](https://github.com/jmacd/xdelta) on the PATH, or its location in `XDELTA3_EXE`.
- The tools read the Japanese disc image and never change it. The patched copy goes to `work/output`.
- The playtest tools (`emu.py`, `play.py`, `ptest.py`, `win.py`) also need a PS2 BIOS and the
  [headless PCSX2 fork](https://github.com/headless-emu/pcsx2). You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game that belongs to Bandai and Project GODANNAR. This repository has no disc image and no
Japanese script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

Fonts, both under the [SIL Open Font License 1.1](tools/fonts/OFL.txt): Roboto Condensed by The Roboto Project Authors, and Noto Sans JP
by Adobe. Character names follow [Wikipedia](https://en.wikipedia.org/wiki/Godannar).

## Status

| | |
| --- | --- |
| Translation | 1,180 of 1,180 text records, all pictures with Japanese text that the game shows, all four movies |
| Human proofreading | not started. The script has had machine passes for accuracy, editing and proofreading |
| Playtesting | all 30 story stages and every mode started, in PCSX2 only and with cheats to win the battles |

**Played in English:** all 30 stages of both story routes on test build v0.1.0, with both endings and the staff roll. On v0.1.1, Tale of
Love stages 2 and 3 and the other modes were played again; only robot name pictures changed between those two. v0.8.0 is the same disc
as v0.1.1.

**Not tested yet:** a normal playthrough without cheats, two-player matches, the messages for newly unlocked content, a full or damaged
memory card, and anything on a real PlayStation 2. On a real console, check the movies first.

**Doubtful wording:** 14 names in the staff roll have no published spelling, and two shouted lines in the combination movie were
transcribed by ear. [docs/COVERAGE.md](docs/COVERAGE.md) lists them.
