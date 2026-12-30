# Notes for real hardware

Everything was tested in PCSX2 only. These are the changes that could matter on a console.

| Change | Why it should be safe | Risk if wrong |
| --- | --- | --- |
| Heap starts 1 KB later (0x1001D8) to make room for the subtitle code at 0x2B8C00 | a normal ELF segment; the game has 32 MB and the heap is only 1 KB smaller | out of memory in the heaviest scene |
| Executable is 592 bytes longer; still 762 sectors; size corrected in the root directory; section headers dropped | the loader only uses program headers | the game does not boot |
| Subtitles are written by the CPU into the decoded movie picture right after the game's own copy, through the same uncached address | no data cache involved; about 35,000 word writes per picture for a full two-line cue, an estimated few milliseconds of a 41 ms picture time | the movie stutters while a cue is shown |
| The font's 64-byte palette is sent to video memory again for every text box drawn (0x1A3924) | uses the game's own upload routine, which already sends the letters the same way in every frame | text flickers |
| Stage titles and some labels reach the right screen edge, as in the original | the original's longest titles end at the same place | an old TV may cut the last letter of a title that is not selected |
| Text files are up to 1.9 times larger | still under the format's 64 KB limit (largest 0xCDAA) and loaded by size | none known |
| No file moved on the disc except 8 entries inside DATA.AFS, whose tables are updated | the loader computes positions from sizes | loading error |
| Sector checksums (EDC/ECC) are recomputed for every changed sector | verified by `tools/verify.py` | read errors |

The disc is a CD image (MODE2/2352). Burn it as such.
