# Translator guide

Read [BASE_RULES.md](../BASE_RULES.md) and the names in [work/glossary](../work/glossary) first. Set the project up with the commands under
"Translate it" in the [README](../README.md).

## Edit a line
1. Find it: `python tools/review.py story01 128 144` shows the number, speaker, Japanese and English. To find a line you saw in the game,
   search the `.txt` files in `work/translation/en`.
2. Edit the `.txt` file. One record per line: a four-digit number, a space, the text. Do not add, remove or join records.
3. Run `python tools/text.py`. It must end with `problems 0`.
4. Build, verify, and look at the line in the game.
5. Before a commit, run `python tools/strip_jp.py`. Git only takes the `.en.json` copies, and the tool refuses text with Japanese in it.

## Format
- Story text is wrapped by the tool, so write it as one line. `|` forces a line break. In `system` and `sample` nothing is wrapped: place every break yourself.
- `{xxxx}` is a control code. Keep it, in the matching place.
- Do not write the speaker's name. The game shows it from the original record.
- Letters: ASCII, é è à ä ö ü ç É and a few symbols, as listed in `SLOT` in `tools/font.py`.

| Files | Width | Lines |
| --- | --- | --- |
| `story00`, `story01`, `story02` | 402 px, about 45 letters | up to 4; two are visible and longer text scrolls by itself |
| `vs`, `minivs` | 402 px | up to 3 |
| `system` | 402 px | up to 5 |
| `sample` | 402 px | up to 6 |

## Other text
- **Movie subtitles**: `subtitles/movies.txt`, `movie start end text`, times in seconds. At most 470 px a line.
- **Staff roll**: `graphics/credits.txt`; the format is explained in its first line.
- **Menus, titles and robot names** are pictures. Their text is in `tools/gfx.py`; run it again after a change and look at `work/gfx/preview`.
- **Names and terms**: change them in `tools/mkglossary.py` and run it. It also reports lines that contradict the glossary.

## Style
- Spoken, natural English. Each character's voice is described in `work/glossary/characters.json`.
- Honorifics stay (Shizuru-san, Goh-chin). Possessed or berserk speech is in CAPITALS.
- Keep shouts, threats and insults at full strength.

## Another language
Copy `work/translation/en`, point `EN` in `tools/text.py` and `tools/strip_jp.py`, `CUES` in `tools/movsub.py` and the credits path in
`tools/gfx.py` to your folder, and add any missing letters to `SLOT` in `tools/font.py`. A text file may not grow past 64 KB; the largest English one is at 80% of that.
