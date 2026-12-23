"""The village house and the stone gate of Ba Lăng Huyện, old and weathered, as own models. No pixel of the original art is used.
Only the footprint and the cut into pieces follow the original files, so the art fits on the map.
  blender -b --factory-startup --python-exit-code 1 -P ba-lang.py -- OUT_FOLDER house|gate [samples]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], WHAT, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 96
WOOD, WOOD2, STONE, STONE2, PLASTER, BRICK, SLATE, MOSS = (.115, .085, .055), (.06, .042, .028), (.235, .215, .155), (.16, .145, .105), (.52, .50, .44), (.21, .19, .15), (.076, .078, .078), (.082, .066, .020)


def house():
    ORG[:] = [141.5, 318]; g = Batch(); W, H = 640, 366

    def part(ax, c, u, z, mat, col, d=0., th=3, j=0., bent=0.):    # a piece of a wall along a (at b = c) or along b (at a = c)
        if ax == 'a': g.box(mat, u, (c - d, c - d + th), z, col, j, bent)
        else: g.box(mat, (c + d - th, c + d), u, z, col, j, bent)

    def rubble(ax, c, u0, u1, z0, z1, holes=(), size=(5, 11), high=(3.4, 5.4), d=1.2):
        z = z0
        while z < z1 - 1:
            u, dz = u0, min(RNG.uniform(*high), z1 - z)
            while u < u1 - .5:
                w = RNG.uniform(*size); a, b = u, min(u + w, u1); u += w
                if b - a > .8 and not any(a < h[1] and b > h[0] for h in holes): part(ax, c, (a + .25, b - .25), (z + .25, z + dz - .2), 'rubble', BRICK, d + RNG.uniform(-.5, .6), 3, .45, .35)
            z += dz

    def gaps(u0, u1, holes):
        x, o = u0, []
        for h in sorted(holes):
            if h[0] > x: o.append((x, h[0]))
            x = h[1]
        return o + ([(x, u1)] if x < u1 else [])

    def wall(ax, c, u0, u1, z1, holes, corners=(1, 1)):
        for a, b in gaps(u0, u1, [h for h in holes if h[2] < 30]): part(ax, c, (a, b), (4, 34), 'dark', (.05, .045, .035))
        rubble(ax, c, u0, u1, 4, 33, [h for h in holes if h[2] < 30])
        for a, b in gaps(u0, u1, holes): part(ax, c, (a, b), (30, z1), 'plaster', PLASTER)
        for h in holes: part(ax, c, h[:2], (h[3], z1), 'plaster', PLASTER); h[2] > 30 and part(ax, c, h[:2], (30, h[2]), 'plaster', PLASTER)
        for on, u in zip(corners, (u0, u1)):                 # corner stones of uneven length
            z = 33
            while on and z < z1 - 3: dz = RNG.uniform(4, 6.5); w = RNG.uniform(5, 12); part(ax, c, (u, u + w) if u == u0 else (u - w, u), (z + .3, z + dz - .2), 'rubble', BRICK, .9, 3, .4, .4); z += dz

    def frame(ax, c, h, w=2.4):
        a, b, z0, z1 = h
        for u, z in (((a - w, a), (z0 - 1, z1 + w)), ((b, b + w), (z0 - 1, z1 + w)), ((a - w - 2, b + w + 2), (z1, z1 + w * 1.4)), ((a - w - 1, b + w + 1), (z0 - w, z0))): part(ax, c, u, z, 'wood', WOOD, 1.5, 4, .2, .35)

    def window(ax, c, h, missing=0):
        frame(ax, c, h); a, b, z0, z1 = h; part(ax, c, (a, b), (z0, z1), 'dark', (.020, .020, .022), -3, 1); n = max(2, round((b - a) / 4.6))
        for k in range(1, n):
            if k == missing: continue                        # a broken bar
            u = a + (b - a) * k / n; part(ax, c, (u - .5, u + .5), (z0, z1), 'wood', WOOD, .2, 1.2, .3, .25)
        for f in (.3, .7): z = z0 + (z1 - z0) * f; part(ax, c, (a, b), (z - .6, z + .6), 'wood', WOOD, .3, 1.2, .3, .25)

    def planks(ax, c, u0, u1, z0, z1, d):
        n = max(2, round((u1 - u0) / 3.4))
        for k in range(n): a = u0 + (u1 - u0) * k / n; part(ax, c, (a + .15, a + (u1 - u0) / n - .15), (z0 + RNG.uniform(0, 1.2), z1), 'wood', WOOD, d, 1.4, .35, .2)
        for f in (.2, .8): z = z0 + (z1 - z0) * f; part(ax, c, (u0, u1), (z - 1.3, z + 1.3), 'wood', WOOD2, d + .8, 1.2, .2, .2)

    def door(ax, c, h, leaves=(1, 1)):
        frame(ax, c, h, 3); a, b, z0, z1 = h; part(ax, c, (a - 1, b + 1), (z0, z1), 'dark', (.030, .024, .018), -22, 1); part(ax, c, (a, b), (3.5, 4.6), 'wood', (.10, .08, .06), 0, 22)
        for u in (a, b): (g.box('dark', (u - .4, u + .4), (c, c + 22), (z0, z1), (.06, .05, .04)) if ax == 'a' else g.box('dark', (c - 22, c), (u - .4, u + .4), (z0, z1), (.06, .05, .04)))
        lw = (b - a) * .36
        if leaves[0]: planks(ax, c, a, a + lw, z0, z1, .2)
        if leaves[1]: planks(ax, c, b - lw, b, z0, z1, .2)

    # worn floor slabs, some of them sunk
    g.box('stone', (-133, -2), (-2, 249), (0, 3), STONE2); g.box('stone', (-3, 208), (118, 249), (0, 3), STONE2)
    for k in range(13): x = k * 10 - 2; g.box('stone', (-26, -2 + RNG.uniform(-1, .6)), (x, x + 9.6), (2, 5 + RNG.uniform(-1, .5)), (.27, .26, .23), .3, .4)
    for k in range(21): x = k * 10.4 - 10; g.box('stone', (x, x + 10), (118 + RNG.uniform(-.6, 1), 142), (2, 5 + RNG.uniform(-1, .5)), (.27, .26, .23), .3, .4)
    zr, ze, ra, rb = 182, 97, -79, 194
    w1 = (-98, -66, 54, 80); wall('a', 0, -131, -27, 101, [w1]); window('a', 0, w1, 3)
    d1, w2 = (70, 104, 4, 76), (18, 50, 46, 76); wall('b', -27, 0, 141, 101, [w2, d1], (1, 0)); window('b', -27, w2, 2); door('b', -27, d1, (0, 1))
    d2, w3 = (58, 110, 4, 78), (140, 176, 46, 76); wall('a', 141, -27, 206, 101, [d2, w3], (0, 1)); door('a', 141, d2); window('a', 141, w3, 5)
    wall('b', 206, 141, 247, 101, [])
    for tri in (((-131, 0, 98), (-27, 0, 98), (ra, 0, zr - 5)), ((206, 141, 98), (206, 247, 98), (206, rb, zr - 5))): g.add('plaster', tri, [(0, 1, 2)], PLASTER)
    for ax, c, m, u0, u1 in (('a', 0, ra, -131, -27), ('b', 206, rb, 141, 247)):   # crooked gable timbers
        part(ax, c, (u0, u1), (97, 101.5), 'wood', WOOD, 1.5, 4, .1, .7); part(ax, c, (m - 1.8, m + 1.8), (101, zr - 8), 'wood', WOOD, 1.2, 3, .1, .6); part(ax, c, (m - 27, m + 27), (134, 137.5), 'wood', WOOD, 1.2, 3, .1, .7)
    # the ends of the rafters
    for k in range(18): b = 4 + k * 7; g.tube('wood', [(-30, b, 111), (-15, b + RNG.uniform(-.5, .5), 94)], 1.3, WOOD, 6)
    for k in range(29): a = -12 + k * 7.4; g.tube('wood', [(a, 143, 111), (a + RNG.uniform(-.5, .5), 129, 94)], 1.3, WOOD, 6)
    # the roof sags and is not even
    ph = RNG.uniform(0, 6, 4); wob = lambda x, y: 1.5 * math.sin(x * .045 + ph[0]) * math.sin(y * .05 + ph[1]) + .8 * math.sin(x * .13 + ph[2] + y * .09)
    ea, eb, el, ek = -14, 128, -134, 258; Z = lambda t, x, y: ze + (zr - ze) * t - 6 * math.sin(math.pi * t) + wob(x, y)

    def S(fix, e, r, ax):
        def f(q, t):
            v = e + (r - e) * t; return (v, q, Z(t, v, q)) if ax == 'b' else (q, v, Z(t, q, v))
        return f
    sA, sB, sL, sK = S(0, ea, ra, 'b'), S(0, eb, rb, 'a'), S(0, el, ra, 'b'), S(0, ek, rb, 'a'); under = (.03, .03, .028)
    g.slabs('slate', sA, -7, rb, SLATE, under, limit=lambda q: max(0, (q - eb) / (rb - eb)), spots=MOSS); g.slabs('slate', sB, ra, 215, SLATE, under, limit=lambda q: max(0, (ea - q) / (ea - ra)), spots=MOSS)
    g.slabs('slate', sL, -7, rb, SLATE, under, spots=MOSS); g.slabs('slate', sK, ra, 215, SLATE, under, spots=MOSS)
    def crest(p, q):                                         # broken slabs that lean on the crest
        n = int(np.hypot(q[0] - p[0], q[1] - p[1]) / 6)
        for k in range(n):
            x, y = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n; z = Z(1, x, y); along = (6.4, 0) if q[0] != p[0] else (0, 6.4)
            g.box('slate', (x - (2.6 if along[1] else 0), x + (2.6 if along[1] else along[0])), (y - (2.6 if along[0] else 0), y + (2.6 if along[0] else along[1])), (z + .4, z + RNG.uniform(2.6, 4.4)), (.135, .135, .128), .4, .6)
    crest((ra, -7), (ra, rb)); crest((ra, rb), (215, rb))
    for f, q in ((sA, -8), (sL, -8), (sB, 216), (sK, 216)): g.tube('wood', [np.array(f(q, t)) - (0, 0, 1) for t in np.linspace(0, 1, 14)], 2.5, WOOD, 7, .12)
    g.tube('slate', [np.array(sA(eb + (rb - eb) * t, t)) + (0, 0, 1) for t in np.linspace(0, 1, 14)], 2.2, (.07, .068, .06), 6, .2)
    for k in range(9):                                       # chimney of field stones
        for a0, a1, b0, b1 in ((-106, -99, 128, 136), (-99, -92, 128, 136), (-106, -99, 136, 143), (-99, -92, 136, 143)): g.box('rubble', (a0, a1), (b0, b1), (146 + k * 6.4, 152.2 + k * 6.4), BRICK, .45, .7)
    g.box('dark', (-103, -95), (131, 140), (203, 204.2), (.01, .01, .01))
    g.out(); setup(W, H, SAMPLES); im = shot('house', W, H, tone=(.96, .965, .96), gamma=1.15)
    for k, x in enumerate((0, 142, 258, 471)): save('nha-tap-hoa', k, cut(im, x, 0, (142, 116, 213, W - 471)[k], H), 272, 366)
    yy, xx = np.mgrid[0:176, 0:272] + .5; P = ((1, 58), (114, 1), (270, 95), (194, 175)); ins = np.ones(xx.shape, bool)   # the fifth frame is a flat black floor
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): ins &= (x1 - x0) * (yy - y0) - (y1 - y0) * (xx - x0) >= 0
    save('nha-tap-hoa', 4, np.stack([xx * 0, xx * 0, xx * 0, ins * 255.], -1), 272, 366)


def gate():
    ORG[:] = [65, 397]; lo, up = Batch('lo'), Batch('up'); W, H = 480, 590; PALE = (.28, .26, .19)
    post = [(0, 100, 384), (80, 100, 462), (221, 100, 462), (304, 125, 384)]
    for a, zc, top in post:
        lo.box('stone', (a - 9, a + 9), (-43, 43), (0, 6), STONE2, 0, .3); lo.box('stone', (a - 8, a + 8), (-41, 41), (6, 18), STONE); lo.box('stone', (a - 9, a + 9), (-42, 42), (18, 22), STONE, 0, .5)
        for k in range(-3, 4): lo.box('stone', (a - 8.6, a + 8.6), (k * 11.5 - 4.4, k * 11.5 + 4.4), (8.5, 15.5), STONE2, .25, .3)
        for sd in (-1, 1):                                   # worn drum stones
            b = sd * 25; lo.box('stone', (a - 5, a + 5), (b - 9, b + 9), (22, 28), STONE, .1, .5); lo.turn('stone', (a, b, 41), [(11, -5.6), (13.4, -5), (14.4, -3.6), (14.4, 3.6), (13.4, 5), (11, 5.6)], STONE, 26, 'a'); lo.turn('stone', (a, b, 41), [(3, -7.6), (5.5, -6.8), (5.5, 6.8), (3, 7.6)], PALE, 16, 'a')
            lo.tube('stone', [(a, sd * (6 + 8 * math.sin(t * 1.5)), 88 - 40 * t) for t in np.linspace(0, 1, 9)], np.linspace(3, 6, 9), STONE, 8, .1)
        for g, z0, z1 in ((lo, 22, zc + 3), (up, zc, top)):
            g.box('stone', (a - 7, a + 7), (-7, 7), (z0, z1), STONE)
            for sa in (-1, 1): g.box('stone', (a + sa * 7 - 1, a + sa * 7 + 1), (-7.6, -5.6), (z0, z1), PALE, .1); g.box('stone', (a + 5.8, a + 7.6), (sa * 7 - 1, sa * 7 + 1), (z0, z1), STONE, .1)
        up.box('stone', (a - 8, a + 8), (-8, 8), (top, top + 5), STONE, .1, .8); up.turn('stone', (a, 0, top + 5), [(4, 0), (6, 3), (5.6, 7), (2.6, 11), (.6, 17)], PALE, 12)
        for k in range(4): up.turn('stone', (a + (k % 2) * 4 - 2, -7.4, top - 14 - k * 5), [(3.2 - k * .3, 0), (1.4, 1.5)], PALE, 10, 'b')

    def beam(a0, a1, z0, z1, t=5):
        n = max(1, round((a1 - a0) / 45))
        for k in range(n): x0, x1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; up.box('stone', (x0 + .2, x1 - .2), (-t, t), (z0, z1), STONE, .12, .4)
        up.box('stone', (a0, a1), (-t - .9, t), (z1 - 2.2, z1), PALE, 0, .3)

    def relief(a0, a1, z0, z1):                              # a worn stone carving: curls between two posts
        up.box('stone', (a0, a1), (-2, 2), (z0, z1), STONE2); n = max(2, round((a1 - a0) / 20)); h = z1 - z0
        for k in range(n):
            x, s = a0 + (a1 - a0) * (k + .5) / n, 1 if k % 2 else -1
            t = np.linspace(0, 2.1 * math.pi, 22); r = h * .40 * (1 - t / 8.5); up.tube('stone', np.stack([x + s * np.cos(t) * r / R2, np.full(22, -2.4), (z0 + z1) / 2 + np.sin(t) * r], -1), np.linspace(2.1, 1.2, 22), PALE, 6, .15)
            up.tube('stone', [(x - s * 8 + s * 5 * v, -2.4, z0 + 3 + (h - 7) * v * v) for v in np.linspace(0, 1, 8)], np.linspace(1.9, .8, 8), STONE, 6, .15)

    def board(a0, a1, z0, z1, text, size):
        up.box('stone', (a0, a1), (-3, 3), (z0, z1), PALE); n = len(text)
        for u, z in (((a0, a1), (z0, z0 + 1.6)), ((a0, a1), (z1 - 1.6, z1)), ((a0, a0 + 1.6), (z0, z1)), ((a1 - 1.6, a1), (z0, z1))): up.box('stone', u, (-4.2, -3), z, STONE, 0, .3)
        carve(text, [(a0 + (a1 - a0) * (k + .5) / n, -3.1, (z0 + z1) / 2) for k in range(n)], size, (.085, .075, .052), .3)

    def roof(a0, a1, bh, z0, zr):                            # stone ribs that copy tiles
        mid, L = (a0 + a1) / 2, a1 - a0; ph = RNG.uniform(0, 6)
        for sd in (-1, 1):
            f = lambda q, t: (q, sd * bh * (1 - t), z0 + (zr - z0) * (t * .55 + .45 * t * t) + 3 * (abs(q - mid) / (L / 2)) ** 4 * (1 - t) + .6 * math.sin(q * .2 + ph))
            up.slabs('stone', f, a0, a1, (.27, .255, .19), (.05, .045, .03), row=9, width=(3.6, 4.6), wear=.4); n = round(L / 4.6)
            for k in range(n + 1):
                q = a0 + L * k / n; ts = np.linspace(-.02, 1, 9); up.tube('stone', [np.array(f(q, t)) + (0, 0, 1.2) for t in ts], 1.55, np.array((.30, .285, .215)) * RNG.uniform(.7, 1.2), 6, .16)
            up.box('stone', (a0 + 1, a1 - 1), tuple(sorted((sd * bh * .2, sd * bh * .85))), (z0 - 4, z0 + 1), STONE2, 0, .4)
        n = round(L / 12)
        for k in range(n): x0 = a0 + L * k / n; up.box('stone', (x0 + .2, x0 + L / n - .2), (-3, 3), (zr - 1, zr + 5 + RNG.uniform(-.6, .6)), STONE, .2, .5)

    def corbels(a0, a1, z, bh):
        n = max(3, round((a1 - a0) / 13))
        for k in range(n):
            x = a0 + (a1 - a0) * (k + .5) / n
            for j in range(3): w = 1.8 + 1.4 * j; up.box('stone', (x - w, x + w), (-4 - j * bh * .2, 4 + j * bh * .2), (z + j * 4, z + 3.6 + j * 4), STONE2 if k % 2 else STONE, .2, .4)
    for a0, a1, t in ((7, 73, '安康'), (228, 297, '和乐')):
        beam(a0, a1, 172, 186); board(a0, a1, 187, 211, t, 15); beam(a0, a1, 212, 225); corbels(a0, a1, 225, 17); roof(a0 - (9 if a0 < 9 else 0), a1 + (12 if a0 > 9 else 0), 20, 238, 266); relief(a0, a1, 268, 294); beam(a0, a1, 295, 304, 4)
    beam(87, 214, 200, 215); beam(87, 214, 242, 254); board(110, 191, 216, 241, '顺雨调风', 13); board(87, 109, 216, 241, '', 1); board(192, 214, 216, 241, '', 1); board(87, 214, 255, 297, '平太下天', 28); beam(87, 214, 298, 312); corbels(87, 214, 312, 24); roof(76, 225, 30, 324, 364); relief(87, 214, 366, 398); beam(87, 214, 399, 411, 4)
    for a, zc, _ in post:                                    # carved corner pieces below the beams
        for sd in (-1, 1):
            if (a == 0 and sd < 0) or (a == 304 and sd > 0): continue
            zt = 200 if (a, sd) in ((80, 1), (221, -1)) else 172
            for k in range(6): r = 22 * (1 - (k / 6) ** 1.6); up.box('stone', tuple(sorted((a + sd * 6, a + sd * (6 + r)))), (-3, 3), (zt - 4.4 - k * 4.2, zt - k * 4.2), STONE, .15, .5)
            up.turn('stone', (a + sd * 9, 0, zt - 28), [(4.4, -4), (5.4, 0), (4.4, 4)], PALE, 12, 'b')
    lo.out(); up.out(); setup(W, H, SAMPLES); old = dict(tone=(.95, .92, .86), gamma=1.2); U, Lw = shot('gate_up', W, H, ('up',), **old), shot('gate_lo', W, H, ('lo',), **old)
    for k, (x, w) in enumerate(((36, 100), (136, 140), (276, 75), (351, 129))): save('cong-chao-dinh', k, cut(U, x, 9, w, 440), 140, 440)
    yy, xx = np.mgrid[0:H, 0:W] + .5; app = ((xx - 65) + 2 * (yy - 397)) / 2; free = np.ones((H, W), bool)
    for k, ((a, _, _), (x, y), w1, h) in enumerate(zip(post, ((8, 287), (90, 325), (228, 394), (310, 433)), (95, 96, 97, 95), (151, 151, 151, 150))):
        mine = free & (xx - 65 - a < 61) & (app - a < 14); free &= ~mine; P = Lw * mine[..., None]; wf = (21, 20, 21, 21)[k]; f0, f1 = cut(P, x, y, wf, h), cut(P, x + wf, y, w1, h)
        print('LOST', k + 1, (P[..., 3] > 40).sum() - (f0[..., 3] > 40).sum() - (f1[..., 3] > 40).sum()); save(f'cong-chao-chan-{k + 1}', 0, f0, w1, h); save(f'cong-chao-chan-{k + 1}', 1, f1, w1, h)
    print('LOST top', (U[..., 3] > 40).sum() - (U[9:449, 36:480, 3] > 40).sum())


OUT[0].mkdir(parents=True, exist_ok=True)
{'house': house, 'gate': gate}[WHAT]()
