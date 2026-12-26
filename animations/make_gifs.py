"""Draws the mascot animations as GIFs. One grid pixel = a quarter of a terminal cell."""
import os, sys
from functools import lru_cache
OUT = os.path.dirname(os.path.abspath(__file__))
GW, GH = 26, 10                # 13 x 5 cells; the mascot rests in the lower 3 rows
OX, OY = 4, 4                  # even, so his cells are the terminal's
PW, PH = 10, 20
BG = '#1e1e1e'
COL = {'C': '#d77757', 'K': '#000000', 'S': '#8f4a36', 'D': '#6b4430', 'M': '#8f5540', 'L': '#c08058'}
COL.update({'R': '#df4d57', 'W': '#f0e7d5', 'Y': '#f7cb66', 'T': '#daa574'})

@lru_cache
def preview_font(name, size, fallback):
    from PIL import ImageFont

    for candidate in (name, fallback):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)

def pose(dx=0, dy=0, body=(3, 14), eyes=(5, 12), shut=(), smile=False, L='mid', R='mid',
         legs=(4, 6, 11, 13), extra=(), glyphs=(), squash=False):
    g = [['.'] * GW for _ in range(GH)]
    def px(x, y, c):
        x, y = x + OX + dx, y + OY + dy
        if 0 <= x < GW and 0 <= y < GH: g[y][x] = c
    a, b = body
    for y in range(1 if squash else 0, 4):
        for x in range(a, b + 1): px(x, y, 'C')
    arms = {'none': [], 'mid': [(1, 2), (2, 2)], 'up': [(2, 1), (1, 0)], 'high': [(2, 0), (2, -1)],
            'out': [(2, 1), (1, 1), (0, 0)], 'down': [(2, 3), (1, 3)],
            # forearm raised, hand by the brow with a gap between; then the flick away
            'salute': [(2, 2), (1, 2), (0, 2), (0, 1), (0, 0), (1, 0)], 'flick': [(2, 2), (1, 2), (0, 1), (-1, 0)]}
    for x, y in arms[L]: px(x, y, 'C')
    for x, y in arms[R]: px(17 - x, y, 'C')
    for x in legs: px(x, 4, 'C')
    ey = 2 if squash else 1
    for x in eyes: px(x, ey, 'K')
    for x in shut: px(x, ey, 'S')
    for x, y, c in extra: px(x, y, c)
    if smile:   # line characters on the body's middle row
        glyphs = [*glyphs, *((5 + i, 3 + dy // 2, ch, COL['K']) for i, ch in enumerate('╰─╯'))]
    return g, tuple(glyphs)

REST = pose()
HEART, Z = '#e0486a', '#9aa7b8'
A = {}
turn = [pose(), pose(eyes=(8, 13), R='none'), pose(body=(5, 12), eyes=(11,), L='none', R='none', legs=(6, 11)),
        pose(eyes=()), pose(body=(5, 12), eyes=(6,), L='none', R='none', legs=(6, 11)), pose(eyes=(4, 9), L='none')]
A['01_spin'] = ('Spin around', [(f, 130) for f in turn * 2] + [(REST, 200)])
A['02_smile'] = ('Smile', [(REST, 300), (pose(smile=True), 900), (pose(smile=True, eyes=(), shut=(5, 12)), 150), (pose(smile=True), 900)])
AT = (5, 7, 10, 12)             # heels together
A['03_salute'] = ('Salute', [(REST, 250), (pose(legs=AT), 200), (pose(legs=AT, R='out'), 100), (pose(legs=AT, R='salute'), 1200),
    (pose(legs=AT, R='flick'), 260), (pose(legs=AT), 250)])
A['04_wave'] = ('Wave hello', [(REST, 200)] + [(pose(R=r, smile=True), 170) for r in ['up', 'high', 'out'] + ['high', 'out'] * 3] + [(pose(R='up'), 120)])
A['05_wink'] = ('Wink', [(REST, 400), (pose(eyes=(5,), shut=(12,), smile=True), 550), (pose(smile=True), 400), (REST, 150)])
hop = [(pose(squash=True), 120), (pose(dy=-1, L='up', R='up'), 90), (pose(dy=-2, L='up', R='up'), 160), (pose(dy=-1), 90), (pose(squash=True), 120), (REST, 120)]
A['06_jump'] = ('Happy jump', hop * 2)
A['07_dance'] = ('Dance', [(pose(dx=-1, L='up', R='down', legs=(4, 6, 11, 14)), 200), (REST, 100), (pose(dx=1, L='down', R='up', legs=(3, 6, 11, 13)), 200), (REST, 100)] * 4)
def nap(gl, squash): return pose(eyes=(), shut=(5, 12), squash=squash, L='down', R='down', glyphs=gl)
A['08_sleep'] = ('Falls asleep', [(REST, 200), (pose(eyes=(), shut=(5, 12)), 250), (REST, 200)]
    + [(nap([], True), 350), (nap([(11, 2, 'z', Z)], False), 400), (nap([(12, 1, 'z', Z)], True), 400), (nap([(11, 2, 'z', Z), (12, 1, 'Z', Z)], False), 400)] * 2
    + [(pose(L='up', R='up'), 250)])
A['09_hearts'] = ('Sends hearts', [(pose(smile=True, glyphs=g), 260) for g in
    [[], [(11, 2, '♥', HEART)], [(12, 1, '♥', HEART)], [(1, 2, '♥', HEART)], [(0, 1, '♥', HEART), (11, 2, '♥', HEART)], [(12, 1, '♥', HEART)], []]])
A['10_look'] = ('Looks around', [(REST, 200), (pose(eyes=(4, 11)), 600), (REST, 120), (pose(eyes=(6, 13)), 600), (REST, 120), (pose(eyes=(), shut=(5, 12)), 120), (REST, 150)])
A['11_peekaboo'] = ('Peekaboo', [(pose(dy=d), t) for d, t in [(0, 200), (1, 80), (2, 80), (3, 80), (4, 80), (6, 600), (4, 700), (6, 350)]]
    + [(pose(dy=2, L='up', R='up'), 80), (pose(dy=-2, L='up', R='up', smile=True), 250), (pose(L='up', R='up', smile=True), 600)])
def hat(up=0):
    return ([(x, -3 - up, 'M') for x in range(4, 14)] + [(x, -2 - up, 'L') for x in range(4, 14)]
        + [(x, -2 - up, 'D') for x in (0, 1, 16, 17)] + [(x, -1 - up, 'D') for x in range(18)])
A['12_cowboy_hat'] = ('Cowboy hat', [(REST, 200), (pose(extra=hat(2)), 110), (pose(extra=hat(1)), 110), (pose(extra=hat(), L='down', R='down'), 130), (pose(extra=hat()), 500),
    (pose(extra=hat(), R='up'), 160), (pose(extra=hat(1), R='up', smile=True), 700), (pose(extra=hat(), R='up', smile=True), 160), (pose(extra=hat(), smile=True), 900),
    (pose(extra=hat(1)), 110), (pose(extra=hat(2)), 110)])

def pixels(x, y, drawing):
    return [(x + column, y + row, color) for row, line in enumerate(drawing)
            for column, color in enumerate(line) if color != '.']


SANTA_HAT = ('....RRRR..WW', '..RRRRRRRRWW', 'RRRRRRRRRR..', 'WWWWWWWWWW..')
A['13_santa_hat'] = ('Santa Hat', [
    (REST, 250),
    (pose(extra=pixels(4, -6, SANTA_HAT), eyes=(6, 13)), 200),
    (pose(extra=pixels(4, -4, SANTA_HAT), squash=True), 150),
    (pose(extra=pixels(4, -4, SANTA_HAT), L='up', smile=True), 350),
    (pose(extra=pixels(4, -4, SANTA_HAT), smile=True,
          glyphs=[(2, 0, '✦', COL['Y']), (11, 1, '✧', COL['W'])]), 400),
    (pose(extra=pixels(4, -4, SANTA_HAT), smile=True), 500),
    (pose(extra=pixels(4, -6, SANTA_HAT), L='up'), 150), (REST, 250),
])


ICE = '#a8dafe'
A['14_snowflake_catch'] = ('Snowflake Catch', [(REST, 250)]
    + [(pose(eyes=eyes, glyphs=[(x, y, '✳', ICE), (0, speck, '·', COL['W']), (12, 2, '·', ICE)]), 230)
       for x, y, eyes, speck in [(11, 0, (6, 13), 0), (9, 0, (6, 13), 1), (8, 0, (6, 13), 2),
                                (7, 1, (5, 12), 3), (6, 1, (5, 12), 4)]]
    + [(pose(eyes=(), shut=(5, 12), L='up', R='up', glyphs=[(6, 1, '·', ICE)]), 200),
       (pose(smile=True), 600), (REST, 250)])


LASSO_LOOPS = [
    (12, ('..TTTT..', '.T....T.', '..TTTT..', '....T...')),
    (8, ('...TTTTTT...', '.TT......TT.', '..TTTTTTTT..', '..........T.')),
    (10, ('..TTTTTT..', '.T......T.', '..TTTTTT..', '.......T..')),
]
A['15_lasso_loop'] = ('Lasso Loop', [(REST, 200), (pose(R='high', glyphs=[(10, 1, '○', COL['T'])]), 200)]
    + [(pose(R='out', extra=pixels(x, -4, loop)), 150) for x, loop in LASSO_LOOPS * 3]
    + [(pose(R='out', glyphs=[(11, 1, '╱', COL['T']), (12, 0, '○', COL['T'])]), 230),
       (pose(R='up', glyphs=[(10, 1, '◦', COL['T'])]), 150), (pose(smile=True), 450), (REST, 250)])


A['16_tumbleweed'] = ('Tumbleweed', [(REST, 250)]
    + [(pose(dy=height, L='up' if height else 'mid', eyes=(6, 13) if x > 6 else (4, 11),
             glyphs=[(x, 4, '◉' if x % 2 else '⊛', COL['T'])]), 130)
       for x, height in zip(range(12, -1, -1), (0, 0, 0, -1, -2, -2, -2, -2, -2, -1, 0, 0, 0))]
    + [(pose(eyes=(4, 11), glyphs=[(0, 4, '·', COL['T'])]), 250), (pose(smile=True), 400), (REST, 250)])


def equation(text, answer=False):
    return [(2 + x, 0, ch, '#86f4cc' if answer and ch == '5' else '#eee7dc')
            for x, ch in enumerate(text) if ch != ' ']


A['17_quick_math'] = ('Quick Math', [
    (REST, 250), (pose(eyes=(4, 11), glyphs=equation('2')), 200),
    (pose(glyphs=equation('2 + 3')), 300),
    (pose(eyes=(6, 13), glyphs=equation('2 + 3 = ?')), 500),
    (pose(squash=True, glyphs=equation('2 + 3 =')), 150),
    (pose(dy=-1, L='up', R='up', glyphs=equation('2 + 3 = 5', answer=True)), 190),
    (pose(smile=True, glyphs=equation('2 + 3 = 5', answer=True)), 650),
    (REST, 250),
])


def check(name, frame):
    g, gl = frame
    for y in range(0, GH, 2):
        for x in range(0, GW, 2):
            c = {g[y][x], g[y][x+1], g[y+1][x], g[y+1][x+1]}
            if len(c) > 2: sys.exit(f'{name}: cell {x//2},{y//2} needs {c}')
            if any((x//2, y//2) == q[:2] for q in gl) and len(c) > 1: sys.exit(f'{name}: glyph over body {x//2},{y//2}')

def draw(frame, label=None):
    from PIL import Image, ImageDraw

    font = preview_font('seguisym.ttf', 26, 'DejaVuSans.ttf')
    mono = preview_font('consola.ttf', 36, 'DejaVuSansMono.ttf')
    label_font = preview_font('segoeui.ttf', 20, 'DejaVuSans.ttf')
    g, gl = frame; top = 34 if label else 10
    im = Image.new('RGB', (GW * PW + 20, top + GH * PH + 14), BG); d = ImageDraw.Draw(im)
    for y in range(GH):
        for x in range(GW):
            if g[y][x] != '.': d.rectangle([10+x*PW, top+y*PH, 9+(x+1)*PW, top-1+(y+1)*PH], fill=COL[g[y][x]])
    for cx, cy, ch, c in gl: d.text((10 + cx*20 + 10, top + cy*40 + 20), ch, font=mono if ch in '╰─╯' else font, fill=c, anchor='mm')
    d.line([0, top + GH*PH + 5, im.width, top + GH*PH + 5], fill='#666666', width=2)
    if label: d.text((10, 5), label, font=label_font, fill='#dddddd')
    return im

def save(path, ims, ms):
    pal = [i.quantize(32, dither=0) for i in ims]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=ms, loop=0, disposal=1)

def at(frames, t):
    for f, ms in frames:
        if t < ms: return f
        t -= ms
    return REST

def write_sheet(animations, filename, columns, *, show_ids=False):
    from PIL import Image

    sequences = [(f'{name[:2]}  {label}' if show_ids else label, frames)
                 for name, (label, frames) in animations.items()]
    sheet = []
    step = 80
    duration = max(sum(ms for _, ms in frames) for _, frames in sequences) + 500
    for time in range(0, duration, step):
        tiles = [draw(at(frames, time), label) for label, frames in sequences]
        width, height = tiles[0].size
        tile_rows = (len(tiles) + columns - 1) // columns
        canvas = Image.new('RGB', (columns * (width + 10) + 10, tile_rows * (height + 10) + 10), '#3a3a3a')
        for index, tile in enumerate(tiles):
            canvas.paste(tile, (10 + index % columns * (width + 10), 10 + index // columns * (height + 10)))
        sheet.append(canvas)
    save(f'{OUT}/{filename}', sheet, step)


def write_preview():
    for name, (_, frames) in A.items():
        for frame, _ in frames:
            check(name, frame)

    featured = ('01_spin', '04_wave', '06_jump', '08_sleep', '12_cowboy_hat',
                '13_santa_hat', '14_snowflake_catch', '15_lasso_loop', '16_tumbleweed', '17_quick_math')
    write_sheet(A, 'all_animations.gif', 4, show_ids=True)
    write_sheet({name: A[name] for name in featured}, 'preview.gif', 5)


if __name__ == '__main__':
    write_preview()
