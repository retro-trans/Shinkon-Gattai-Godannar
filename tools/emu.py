"""Batch PCSX2 driver (headless, silent).
usage: emu.py [-i IMAGE] [-l STATE] [-o SHEET.png] [-c COLS] [-s SCALE] CMD...
 CMD: N            advance N frames, capture
      N:btn+btn    hold buttons N frames, then release 10 frames (no capture)
      Nx:btn       same, with capture after release
      REP*N:btn    repeat press REP times
      save=NAME    save state work/emu/NAME.p2s
      poke=HEXADDR:VALUE:BYTES[,...]  write memory
      ram=FILE     dump EE RAM;  shot=FILE full-size png
"""
import os, sys, time, argparse
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
BIOS = Path(os.environ.get('PS2_BIOS') or Path.home()/'Documents/PCSX2/bios/scph10000.bin')
ORIG = ROOT/'Shinkon Gattai Godannar!! (Japan).bin'
CUR = Path(os.environ.get('GAME') or max((ROOT/'work/output').glob('*.bin'), default=ORIG))
EMU = ROOT/'work/emu'
def Session(*a, **k):
    """headless.py of the PCSX2 fork; its folder is in PCSX2_RUNNER or in work/emu/runner.txt"""
    f = EMU/'runner.txt'; p = os.environ.get('PCSX2_RUNNER') or (f.read_text().strip() if f.exists() else '')
    if not p: sys.exit('Set PCSX2_RUNNER to the pcsx2-gsrunner folder of the headless PCSX2 fork.')
    if p not in sys.path: sys.path.insert(0, p)
    from headless import Session as S
    return S(*a, **k)
def statepath(n): return ROOT/(n+'.p2s') if '/' in n else EMU/(n+'.p2s')
def step(g, n, btn=()):
    im = None
    while n > 0:
        k = min(n, 600); im = g.step(k, btn)[0] or im; n -= k
    return im
def press(g, spec):
    n, b = spec.split(':'); b = b.split('+')
    step(g, int(n), b); return step(g, 10)
def run(g, cmds, shots):
    for c in cmds:
        im = None
        if '=' in c:
            k, v = c.split('=', 1)
            if k == 'save': g.save_state(statepath(v))
            elif k == 'ram': open(v, 'wb').write(g.read_memory(0, 32 << 20))
            elif k == 'poke':
                for q in v.split(','): a, x, n = q.split(':'); g.write_memory(int(a, 16), (int(x, 0) & (1 << 8*int(n))-1).to_bytes(int(n), 'little'))
            elif k == 'shot': (step(g, 1) or step(g, 2)).save(v)
            continue
        rep = 1
        if '*' in c: r, c = c.split('*'); rep = int(r)
        cap = 'x' in c or ':' not in c; c = c.replace('x', '')
        for _ in range(rep): im = press(g, c) if ':' in c else step(g, int(c))
        if cap and im: shots.append((c, im))
def sheet(shots, out, cols, scale):
    if not shots: return
    w, h = int(640*scale), int(480*scale)
    rows = (len(shots)+cols-1)//cols
    s = Image.new('RGB', (cols*w, rows*(h+12)), 'navy'); d = ImageDraw.Draw(s)
    for i, (c, im) in enumerate(shots):
        x, y = i % cols*w, i//cols*(h+12)
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y+12)); d.text((x+2, y), f'{i}: {c}', fill='yellow')
    s.save(out)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('-i', default=str(ORIG)); p.add_argument('-l')
    p.add_argument('-o', default=str(EMU/'sheet.png')); p.add_argument('-c', type=int, default=3); p.add_argument('-s', type=float, default=.5)
    p.add_argument('--card'); p.add_argument('-f', help='folder: also save every captured frame full size'); p.add_argument('cmds', nargs='*'); a = p.parse_args()
    t = time.time(); shots = []
    with Session(BIOS, a.i, storage=a.card) as g:
        if a.l: g.load_state(statepath(a.l))
        try: run(g, a.cmds, shots)
        finally:
            sheet(shots, a.o, a.c, a.s)
            if a.f:
                Path(a.f).mkdir(parents=True, exist_ok=True)
                for i, (c, im) in enumerate(shots): im.save(Path(a.f)/f'{i:03d}.png')
    print(len(shots), 'shots', a.o, f'{time.time()-t:.1f}s')
