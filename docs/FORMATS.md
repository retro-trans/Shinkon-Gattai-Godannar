# File formats

- **Disc**: CD, MODE2/2352 form 1. `tools/psxdisc.py` reads, `tools/psxwrite.py` writes with new EDC/ECC.
- **AFS**: archives; entries lie one after another on sector borders. `data.tbl` / `sfd.tbl` (FINF) in BOOT.PAC repeat every size and must agree.
- **PAC** (`add\0`): named files, may contain PACs. **LZS** (`lzs\0`): packed member. `tools/pac.py`, `tools/lzs.py`, `tools/repack.py` (unchanged rebuild is byte-identical for all PACs).
- **FTXT**: text; 16-bit pointers from 0x30, 16-bit codes, end 0xFFFF. `FCnn` speaker, `F300` new line, `F5nn` pause. `tools/ftx.py`, `tools/text.py`.
- **FONT**: width table at 0x4B0, glyphs from 0xC30, 304 bytes each: 16-byte tag + 24x24 4-bit pixels (0-7 outline, 8-15 fill). `tools/font.py`.
- **TIM2** textures: `tools/tm2.py`. **SPR** sprite sheets: `tools/spr.py`.
- **SFD** movies: `tools/movsub.py`.

Text boxes: story 402 px and two visible lines (longer text scrolls by itself), battle lines 402 px and three lines, system windows five lines.
