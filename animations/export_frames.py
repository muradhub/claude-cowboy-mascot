"""export_frames.py <frames.ts>: writes the animations of make_gifs.py as terminal cells for the mod."""
import json, sys
out = sys.argv.pop(1)
import make_gifs as m
Q = ' ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█'
COL = {**m.COL, 'C': 'claude'}
def rows(frame):
    g, gl = frame; res = []
    for y in range(0, m.GH, 2):
        cells = []
        for x in range(0, m.GW, 2):
            px = [g[y][x], g[y][x+1], g[y+1][x], g[y+1][x+1]]
            gly = [q for q in gl if q[:2] == (x//2, y//2)]
            if gly:
                cells.append((gly[-1][2], gly[-1][3], None if px[0] == '.' else COL[px[0]])); continue
            names = sorted(set(px), key=lambda c: c != '.')
            if names == ['.']: cells.append((' ', None, None)); continue
            ink = max((c for c in names if c != '.'), key=lambda c: (c != 'C', c)); ground = [c for c in names if c != ink]
            cells.append((Q[sum(1 << i for i, p in enumerate(px) if p == ink)], COL[ink], COL[ground[0]] if ground and ground[0] != '.' else None))
        while cells and cells[-1][0] == ' ': cells.pop()
        runs = []
        for ch, f, b in cells:
            if runs and runs[-1][1:] == [f, b]: runs[-1][0] += ch
            else: runs.append([ch, f, b])
        res.append([r if r[2] else r[:2] if r[1] else r[:1] for r in runs])
    return res
table, index = [], {}
def ref(f):
    k = json.dumps(rows(f))
    if k not in index: index[k] = len(table); table.append(rows(f))
    return index[k]
ref(m.REST)
anims = [[n[3:], [[ref(f), ms] for f, ms in fr]] for n, (_, fr) in m.A.items()]
j = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
open(out, 'w', encoding='utf8', newline='\n').write(
    '// Written by export_frames.py, from the drawings of make_gifs.py.\n\n'
    '// [text, color, background]; text alone is blank cells.\nexport type Run = [string, string?, string?]\n'
    f'export const COLUMNS = {m.GW//2}\nexport const ROWS = {m.GH//2}\n\n// Frame 0 is the mascot at rest.\nexport const FRAMES: Run[][][] = [\n'
    + ''.join(f'  {j(t)},\n' for t in table) + ']\n\n// [name, [frame, milliseconds][]]\nexport const ANIMATIONS: [string, [number, number][]][] = [\n'
    + ''.join(f'  {j(a)},\n' for a in anims) + ']\n')
print(len(table), 'frames')
