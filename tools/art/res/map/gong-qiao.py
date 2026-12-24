"""The two arched bridges of Chu Tiên Trấn with their railing, and a mossy canal railing, worn and dark, as own models.
Both bridges are one model, turned to the two sides. No pixel of the original art is used. From the original files come only
the footprint, the cut into pieces, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P gong-qiao.py -- OUT_FOLDER RESOURCE_ID [samples]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 24
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib'); SRC = A['load'](A['original'](A['res'](RID))); FR = [SRC['frame'](k) for k in range(SRC['n'])]
MAT.update(flag=material('flag', .85, .20, .26, .7, moss=.10, crack=.45, dirt=.55), brick=material('brick', .92, .34, .50, 1.3, moss=.18, streak=.25, dirt=.7), curb=material('curb', .95, .24, .50, .9, moss=.22, crack=.3, dirt=.5),
           carved=material('carved', .85, .30, .38, .8, moss=.12, streak=.30, dirt=.95), rail=material('rail', .85, .22, .34, .6, streak=.25, dirt=.8), mossy=material('mossy', .95, .35, .5, 1.2, moss=.45, dirt=.9))
FLAG, BLOCK, BAND, CURB, FOOT = map(np.array, ((.215, .215, .232), (.165, .160, .168), (.125, .130, .126), (.150, .142, .122), (.245, .172, .143))); DARK, TEAL = (.012, .013, .015), np.array((.085, .125, .135))
if RID == 'gong-qiao-045-a': BLOCK = BLOCK * (1.15, 1.02, .86); BAND = BAND * (1.12, 1.02, .88)      # its front looks away from the sun, and the sky would make it blue
BROWN, GREY, PALE = map(np.array, ((.205, .150, .120), (.130, .138, .138), (.330, .345, .330)))
TIGHT = .955 if RID == 'gong-qiao-045-a1' else 1      # the second bridge is a little shorter
AX = {'gong-qiao-045-a': 'b', 'gong-qiao-045-b': 'b', 'gong-qiao-045-a1': 'a', 'gong-qiao-045-b1': 'a'}.get(RID, 'r'); g = Batch()
at = {'b': lambda u, v, z: (-v, u, z), 'a': lambda u, v, z: (-u * TIGHT, v, z), 'r': lambda u, v, z: (u, v, z)}[AX]      # u: along the bridge. v: into the picture. z: up


def box(mat, u, v, z, col, j=0., bent=0.): a, b = {'b': ((-v[1], -v[0]), u), 'a': ((-u[1] * TIGHT, -u[0] * TIGHT), v), 'r': (u, v)}[AX]; g.box(mat, a, b, z, col, j, bent)
def tube(mat, Q, r, col, m=7, rough=.06): g.tube(mat, [at(*q) for q in Q], r, col, m, rough)
def hexa(mat, P, col, j=.25, bent=.3, hue=.03): g.add(mat, np.array([at(*p) for p in P], float) + RNG.uniform(-bent, bent, (8, 3)), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], np.array(col) * RNG.uniform(1 - j, 1 + j) * RNG.uniform(1 - hue, 1 + hue, 3))
def rows(lo, hi, size):
    x = lo
    while x < hi - .5:
        w = min(RNG.uniform(*size), hi - x); w = hi - x if hi - x - w < size[0] * .45 else w; yield x, x + w; x += w


def block(u0, u1, z0, z1, col, face=0.):
    """A rough stone in the front wall: eight corners at the back, and a smaller face before it."""
    c = min(3.2, (z1 - z0) * .28, (u1 - u0) * .22); q = [(u0 + c, z0), (u1 - c, z0), (u1, z0 + c), (u1, z1 - c), (u1 - c, z1), (u0 + c, z1), (u0, z1 - c), (u0, z0 + c)]; q = [(u + RNG.uniform(-.6, .6), z + RNG.uniform(-.6, .6)) for u, z in q]; mu, mz = (u0 + u1) / 2, (z0 + z1) / 2; ku, kz = 1 - 3.4 / (u1 - u0), 1 - 3.4 / (z1 - z0); d = RNG.uniform(1.3, 2.2); tip = RNG.uniform(-.35, .35, 2)
    V = [at(u, face + 1.5, z) for u, z in q] + [at(u, face - .4, z) for u, z in q] + [at(mu + (u - mu) * ku, face - d + tip[0] * (u - mu) / 9 + tip[1] * (z - mz) / 9, mz + (z - mz) * kz) for u, z in q]
    g.add('brick', V, [(8 * k + i, 8 * k + (i + 1) % 8, 8 * k + 8 + (i + 1) % 8, 8 * k + 8 + i) for k in (0, 1) for i in range(8)] + [tuple(range(16, 24))], np.array(col) * RNG.uniform(.85, 1.15) * RNG.uniform(.96, 1.04, 3))


def bridge():
    """The water is z = 0, the front wall is v = 0 from u = 0 to L. The road is level between the steps, and spreads out to both banks."""
    W, H = SRC['size'][0], FR[0][1] + FR[1][1]; ORG[:] = [208, 402] if AX == 'b' else [497, 404]; L, V, T, E, G, S = 410, 103, 204, 139, 111, 82; C, RI, RO, SPRING, RISE = 205, 73, 82, 55, 98 / 73
    top = lambda u: np.interp(u, (0, S, L - S, L), (E, T, T, E)); half = lambda z, r: r if z <= SPRING else r * math.sqrt(max(0, 1 - ((z - SPRING) / (r * RISE)) ** 2))
    def path(r, n=70): t = np.linspace(math.pi, 0, n); return np.array([(C - r, 0)] + [(C + r * math.cos(x), SPRING + r * RISE * math.sin(x)) for x in t] + [(C + r, 0)])
    def along(P, s):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; p = np.array([np.interp(s, d, P[:, k]) for k in (0, 1)]); q = np.array([np.interp(min(s + .5, d[-1]), d, P[:, k]) - np.interp(max(s - .5, 0), d, P[:, k]) for k in (0, 1)]); q /= np.hypot(*q) + 1e-9
        return p, np.array([-q[1], q[0]]), d[-1]

    # the road. sheet() gives the place for (s, t): s along the bridge, t from the front curb to the back one
    def paved(u0, u1, place, width=(8, 11.5), length=(14, 29)):
        for a, b in rows(u0, u1, width):
            for t0, t1 in rows(-RNG.uniform(0, 12), V, length):
                t0 = max(t0, 0)
                if t1 - t0 < 3: continue
                m = (t0 + t1) / 2 / V - .5; worn = (1.08 - .8 * m * m) * (1 + .12 * math.sin(t0 / 19 + a / 31) * math.sin(a / 23 - t0 / 41 + 1)); e = .12; q = [place(s, t) for s, t in ((a + e, t0 + e), (b - e, t0 + e), (b - e, t1 - e), (a + e, t1 - e))]; q = [(x + RNG.uniform(-.45, .45), y + RNG.uniform(-.45, .45), z + RNG.uniform(-.06, .05)) for x, y, z in q]; c = np.mean(q, 0)
                hexa('flag', [tuple(c + (np.array(p) - c) * (.96, .97, 1)) for p in q] + [(x, y, z - 1.5) for x, y, z in q], FLAG * worn, .13, .06, .012)
    box('dark', (S, L - S), (1, V - 1), (T - 12, T - 2.6), (.05, .05, .055)); paved(S, L - S, lambda s, t: (s, t, T - 1))
    n = 9
    for far in (0, 1):
        m = (lambda u: L - u) if far else (lambda u: u); seg = lambda a, b: tuple(sorted((m(a), m(b))))
        for k in range(n):                                    # the steps
            z = E + (T - E) * (k + 1) / n - 1
            for t0, t1 in rows(5, V - 5, (30, 52)): c = FLAG * RNG.uniform(1.05, 1.25); box('flag', seg(S * k / n - 1.6, S * (k + 1) / n + 1), (t0 + .2, t1 - .2), (z - 2.4, z + RNG.uniform(-.2, .2)), c, .05, .4); box('curb', seg(S * k / n, S * (k + 1) / n + 1), (t0, t1), (z - 10, z - 2.2), c * .42, .05, .3)
        def spread(s, t): k = s / 63; s = s * ((.90 if AX == 'b' else 1.08) if far else 1); return m(-s), t * (1 + 75 / V * k) - 38 * k, E + (G - E) * k - 1      # from the steps to the bank it gets wider
        P = [spread(s, t) for s, t in ((0, 0), (63, 0), (63, V), (0, V))]; g.add('dark', [at(u, v, z - 1.4) for u, v, z in P], [(0, 1, 2, 3)], (.05, .05, .055)); paved(0, 63, spread, (8, 12), (12, 24))
        for i, j in ((0, 1), (1, 2), (3, 2)):                 # its sides: long low stones down to the bank
            p, q = np.array(P[i]), np.array(P[j])
            for a, b in rows(0, 100, (18, 32) if i == 1 else (34, 50)):
                x, y = p + (q - p) * a / 100, p + (q - p) * b / 100; o = np.array((0, 4, 0)) if j == 1 and i == 0 else np.array((-4 if far else 4, 0, 0)) if i == 1 else np.array((0, -4, 0)); hexa('curb', [(*x[:2], G - 14), (*y[:2], G - 14), (*y[:2], y[2] - .5), (*x[:2], x[2] - .5)] + [tuple(np.array(r) + o) for r in ((*x[:2], G - 14), (*y[:2], G - 14), (*y[:2], y[2] - .5), (*x[:2], x[2] - .5))], FLAG * .72, .12, .25)
        for t, w in ((0, 7), (V, -7)):                        # curbs beside the steps and the spread, dark blue-green with a row of small inlays
            line = [(np.array((m(S - 2), t, T + 2)), np.array((m(-1), t, E + 5))), (np.array((m(-1), t, E + 4)), np.array(spread(62, t)) + (0, 0, 1))]
            for p, q in line:
                size = np.linalg.norm(q - p); d = (q - p) / size
                for a, b in rows(0, size, (26, 44)):
                    x, y = p + d * (a + .25), p + d * (b - .25); o = np.array((0, w, 0)); hexa('curb', [tuple(x + (0, 0, -6)), tuple(y + (0, 0, -6)), tuple(y + (0, 0, 4)), tuple(x + (0, 0, 4))] + [tuple(r + o) for r in (x + (0, 0, -6), y + (0, 0, -6), y + (0, 0, 4), x + (0, 0, 4))], TEAL * .45 + CURB * .30 if far else TEAL, .12, .3)
                for i in range(int(size / 3.4)):
                    c = p + d * (i + .5) * 3.4 + (0, w * (.5 + .22 * (-1) ** i), 4.2); r = 1.0 + .3 * RNG.random(); hexa('carved', [tuple(c + d * a * r + (0, b * r * .8, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [tuple(c + d * a * r * 1.2 + (0, b * r, -1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], TEAL * RNG.choice((.5, 1.7, 2.2)), .2, .1)
    for t0, t1 in ((-1.5, 6.5), (V - 6.5, V + 1)):
        for a, b in rows(S, L - S, (40, 60)): box('curb', (a + .3, b - .3), (t0, t1), (T - 8, T + 2.4 + RNG.uniform(-.4, .4)), CURB, .12, .4)

    # the front wall
    low = lambda u: SPRING + RI * RISE * math.sqrt(1 - ((u - C) / RI) ** 2) if abs(u - C) < RI - .01 else 0
    X = np.unique(np.r_[np.arange(0, L + .1, 1.5), C - RI - .02, C - RI + .02, C + RI - .02, C + RI + .02])
    for a, b in zip(X, X[1:]): g.add('dark', [at(a, 1, low(a)), at(b, 1, low(b)), at(b, 1, top(b) - 6), at(a, 1, top(a) - 6)], [(0, 1, 2, 3)], (.020, .020, .023))
    over = lambda u: SPRING + RO * RISE * math.sqrt(max(0, 1 - ((u - C) / RO) ** 2))
    def wedge(u0, u1, a0, a1, b0, b1):                       # a stone with a slanting edge
        a0, a1, b0, b1 = a0 + .5, a1 + .5, b0 - .5, b1 - .5
        if max(b0 - a0, b1 - a1) < 2.5: return
        F = [(u0 + .5, min(a0, b0)), (u1 - .5, min(a1, b1)), (u1 - .5, max(a1, b1) if b1 > a1 else b1), (u0 + .5, max(a0, b0) if b0 > a0 else b0)]; hexa('brick', [(u, -1.6 + RNG.uniform(-.3, .3), z) for u, z in F] + [(u, 1.5, z) for u, z in F], BLOCK * RNG.choice((.6, .85, 1.05, 1.3)), .1, .25)
    PIL = ((-1, 7), (80, 90), (320, 330), (403, 411))
    for u0, u1 in PIL:
        z, hi = 0, min(top(u0), top(u1)) - 6
        while z < hi - 1: h = min(RNG.uniform(28, 46), hi - z); h = hi - z if hi - z - h < 10 else h; box('curb', (u0, u1), (-3.2 + RNG.uniform(-.2, .2), 2), (z + .25, z + h - .25), BAND, .12, .35); z += h
    z = 0
    while z < T - 8:
        if 87 <= z < 99: z, dz = 87, 12; mat = 'band'
        else: dz = RNG.uniform(13, 18.5); dz = 87 - z if z < 87 and 87 - z - dz < 9 else min(dz, T - 7.5 - z); mat = 'stone'
        zm = z + dz / 2; h = max(half(z, RO), half(z + dz, RO)); cuts = sorted([(-9, 7), (80, 90), (320, 330), (403, 430)] + ([(C - h, C + h)] if zm < SPRING + RO * RISE else [])); x = -9
        spans = []
        for a, b in cuts:
            if a > x: spans.append((x, a))
            x = max(x, b)
        for a, b in spans:
            for u0, u1 in rows(a, b, (18, 36) if mat == 'stone' else (34, 60)):
                hi = min(z + dz, top(u0 + 2) - 7, top(u1 - 2) - 7)
                if hi < z + dz - .5 and mat == 'stone': wedge(u0, u1, z, z, min(z + dz, top(u0) - 7), min(z + dz, top(u1) - 7)); continue
                if hi - z < 4: continue
                if mat == 'band': box('curb', (u0 + .2, u1 - .2), (-2.2, 2), (z + .3, hi - .3), BAND * 1.05, .1, .3)
                else: block(u0 + .5, u1 - .5, z + .5, hi - .5, BLOCK * RNG.choice((.6, .85, 1.05, 1.35)))
        if zm < SPRING + RO * RISE and z + dz > SPRING:       # cut stones along the arch
            for a, b in rows(C - h, C + h, (13, 22)): sag = over((a + b) / 2) - (over(a) + over(b)) / 2; wedge(a, b, max(z, over(a) + sag), max(z, over(b) + sag), z + dz, z + dz)
        z += dz

    P, Q = path(RI), path(RO); n = along(P, 0)[2]; k = round(n / 15)
    for j in range(k):                                       # the ring of the arch
        q = [along(P, n * (j + e) / k) for e in (.02, .98)]; r = RO - RI + RNG.uniform(-.4, .5); f = -3 + RNG.uniform(-.4, .4); F = [(*q[0][0],), (*q[1][0],), (*(q[1][0] + q[1][1] * r),), (*(q[0][0] + q[0][1] * r),)]; hexa('curb', [(p[0], f, p[1]) for p in F] + [(p[0], 5, p[1]) for p in F], BAND * 1.15, .14, .2)
    Z = np.linspace(0, n, 80); g.add('dark', [at(*(lambda w: (w[0], v, w[1]))(along(P, s)[0] + along(P, s)[1] * 1.6)) for s in Z for v in (1, V)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(79)], DARK)
    for s0, s1 in rows(0, n, (12, 16)):                       # the vault
        for a0, a1 in rows(3, V, (18, 32)):
            p, q = along(P, s0 + .5), along(P, s1 - .5); d = RNG.uniform(-.2, .9); I = [p[0] - p[1] * d, q[0] - q[1] * d]; O = [p[0] + p[1] * 2, q[0] + q[1] * 2]; deep = .62 - .30 * min(1, a0 / 70)
            hexa('brick', [(w[0], v, w[1]) for w, v in ((I[0], a0 + .5), (I[0], a1 - .5), (I[1], a1 - .5), (I[1], a0 + .5), (O[0], a0 + .5), (O[0], a1 - .5), (O[1], a1 - .5), (O[1], a0 + .5))], BLOCK * deep, .3, .25)
    for u0, u1 in ((-2, C - RI + 5), (C + RI - 5, L + 2)):    # the foot: two steps of reddish stone in the water
        for v, z0, z1, d in ((-10, -5, 8, 0), (-6.5, 8, 15, 3)):
            for a, b in rows(u0 + d, u1 - d, (14, 24)): box('brick', (a + .25, b - .25), (v, 1), (z0, z1 + RNG.uniform(-.5, .3)), FOOT, .2, .45)
            for a, b in rows(1, V, (16, 28)): e = u0 if u0 > 9 else u1; s = 1 if u0 > 9 else -1; box('brick', tuple(sorted((e + s * d, e + s * 9))), (a + .25, b - .25), (z0, z1 + RNG.uniform(-.5, .3)), FOOT * .62, .2, .4)
    for c in (107, 303):                                     # a small carved plate with a flower, rusty red
        box('carved', (c - 12, c + 12), (-1.6, 1), (28, 56), BAND * .9, 0, .3)
        for z in (29, 55): tube('curb', [(c - 12, -2.2, z), (c + 12, -2.2, z)], 1.1, BAND * 1.3)
        for u in (c - 12, c + 12): tube('curb', [(u, -2.2, 29), (u, -2.2, 55)], 1.1, BAND * 1.3)
        for i in range(3):
            for j in range(3):
                cu, cz, sg, x0 = c - 7.2 + i * 7.2, 33 + j * 9, RNG.choice((-1, 1)), RNG.uniform(0, TAU); tube('carved', [(cu + math.cos(x0 + sg * w) * (3.7 - w * .42), -2.1 - .15 * w, cz + math.sin(x0 + sg * w) * (4.7 - w * .55)) for w in np.linspace(0, 6.2, 13)], np.linspace(1.15, .7, 13), np.array((.24, .125, .085)) * RNG.uniform(.6, 1.35), 6)
    g.out(); setup(W, H, SAMPLES); im = shot(RID, W, H, sharp=.75, grain=.04); im = tone([im])[0]
    yy, xx = np.mgrid[0:H, 0:W] + .5; sx = (xx - ORG[0]) * (1 if AX == 'b' else -1); h = 2 * (ORG[1] - yy); u, v = (h + sx) / 2, (h - sx) / 2      # the place on the water
    dark = 190 * np.clip(v / 24, 0, 1) * np.clip((V + 6 - v) / 14, 0, 1) * ((u > 40) & (u < L * TIGHT - 4) & (sx > 0)); al = im[..., 3] / 255; out = al * 255 + dark * (1 - al); im[..., :3] *= (al * 255 / np.maximum(out, 1e-6))[..., None]; im[..., 3] = out
    im[..., 3] *= np.where(sx > -4, np.clip(ORG[1] - 81 + sx * .55 - yy, 0, 1), 1)      # the bank of the canal covers the rest
    y = 0
    for k in range(2): save(RID, k, im[y:y + FR[k][1], :FR[k][0]], *SRC['size']); y += FR[k][1]


def tone(ims, soft=.75, hard=1.35):
    o = np.concatenate([[p for p in f[4] if p and p[3] > 200] for f in FR]).astype(float)[:, :3]; o = o[o.max(1) > 12]; x = np.concatenate([i[(i[..., 3] > 200) & (i[..., :3].max(-1) > 2)][:, :3] for i in ims]); q = float(np.clip((o.std() / o.mean()) / (x.std() / x.mean()), soft, hard)); f = lambda v: 255 * (np.clip(v, 0, 255) / 255) ** q; k = o.mean(0) / f(x).mean(0)
    print('TONE', RID, 'old', o.mean(0).round(), 'raw', x.mean(0).round(), 'gamma', round(q, 2), 'gain', k.round(2)); return [np.concatenate([np.clip(f(i[..., :3]) * k, 0, 255), i[..., 3:]], -1) for i in ims]


def plate(mat, u, z, t, col, solid, step=.45, v=0.):       # an upright plate with holes
    zs = np.arange(z[0], z[1] + 1e-6, step)
    for x in np.arange(u[0], u[1], step):
        on = [solid(x + step / 2, q + step / 2) for q in zs[:-1]]; k = 0
        while k < len(on):
            if on[k]:
                e = k
                while e < len(on) and on[e]: e += 1
                box(mat, (x, x + step + .01), (v - t, v + t), (zs[k], zs[e] if e < len(zs) else z[1]), col); k = e
            else: k += 1


def pyramid(u, prof, mat, col): V = [(u + a * r, b * r, z) for r, z in prof for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = len(prof) - 1; g.add(mat, [at(*p) for p in V], [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n) for j in range(4)] + [tuple(range(4 * n, 4 * n + 4))], col)


def railing():
    """Six posts with pointed caps, and plates with half moons between them."""
    N, S = 5, 48.6; ORG[:] = [6.2, 161.6] if AX == 'b' else [247, 162.6]
    for i in range(N + 1):
        u = i * S; box('rail', (u - 3.1, u + 3.1), (-3.1, 3.1), (-1, 3), BROWN * .8, .08, .2); box('carved', (u - 2.1, u + 2.1), (-2.1, 2.1), (3, 38), GREY * 1.1, .08)
        for a in (-1, 1):
            for b in (-1, 1): box('rail', tuple(sorted((u + a * 2.6, u + a * 1.7))), tuple(sorted((b * 2.6, b * 1.7))), (3, 38), BROWN * .95, .1, .1)
        for z in (3.4, 36.6): box('rail', (u - 2.5, u + 2.5), (-2.5, 2.5), (z, z + 1.6), BROWN, .1, .1)
        pyramid(u, ((2.4, 38), (2.9, 39.2), (2.9, 41.4), (2.4, 42), (2.6, 43.2), (1.4, 46.6), (.25, 50)), 'carved', PALE * RNG.uniform(.85, 1.1))
        if i == N: break
        a, b = u + 2.5, u + S - 2.5; box('carved', (a, b), (-1.0, 1.0), (3, 20), GREY * .85, .05); box('rail', (a, b), (-1.8, 1.8), (.6, 3.8), BROWN * .95, .08, .15); box('rail', (a, b), (-1.6, 1.6), (19.4, 21.6), BROWN, .08, .15)
        moons = lambda x, z: not any((x - a - 7.3 - 14.5 * k) ** 2 + ((z - 29.6) * .95) ** 2 < 5.0 ** 2 and z < 29.6 for k in range(3)); plate('carved', (a, b), (21.4, 31), .9, PALE * .62, moons)
        for k in range(3): c = a + 7.3 + 14.5 * k; t = np.linspace(math.pi, TAU, 14); tube('carved', [(c + math.cos(x) * 5.2, -1.1, 29.6 + math.sin(x) * 5.4) for x in t], .6, PALE * 1.3, 5)
        box('carved', (a - .4, b + .4), (-1.7, 1.7), (29.6, 32.4), PALE * 1.25, .06, .2)
        for z in (7, 16): tube('carved', [(a + 3, -1.2, z), (b - 3, -1.2, z)], .4, GREY * 1.3, 5)


def canal():
    """A post and a plate of old mossy stone. The second frame is the last post."""
    GREEN = np.array((.185, .185, .145)); ORG[:] = [6.4, 45.6]; r = 2.75
    box('mossy', (-r - .7, r + .7), (-r - .7, r + .7), (-1, 3), GREEN * .85, 0, .35); box('mossy', (-r, r), (-r, r), (3, 33), GREEN, 0, .35); box('mossy', (-r - .8, r + .8), (-r - .8, r + .8), (31, 34.4), GREEN * 1.1, 0, .3); g.turn('mossy', at(0, 0, 34), [(3.9, 0), (3.5, 1.4), (4.1, 3), (4.3, 9), (3.9, 11.4), (2.2, 12.4)], GREEN * 1.05, 14)
    post, h = g, Batch('panel'); globals()['g'] = h; a, b = r, 50
    box('mossy', (a, b), (-1.7, 1.7), (27, 30.5), GREEN * 1.15, 0, .3); box('mossy', (a, b), (-1.8, 1.8), (2, 6), GREEN * .9, 0, .3); box('mossy', (a, b), (-1.3, 1.3), (14, 16.6), GREEN, 0, .25)
    hole = lambda x, z: ((x - 20) / 6.5) ** 2 + ((z - 21.5) / 3.2) ** 2 < 1 or ((x - 20) / 2.8) ** 2 + ((z - 22) / 4.6) ** 2 < 1 or (abs(x - 8.5) < 2.6 and abs(z - 23) < 1.8) or (abs(x - 39.5) < 2.6 and abs(z - 23) < 1.8); plate('mossy', (a, b), (16, 28), .9, GREEN * .95, lambda x, z: not hole(x, z))
    plate('mossy', (a, b), (5.5, 14.5), .9, GREEN * .8, lambda x, z: not (8.2 < z < 9.6 and (x - 4) % 13 > 3)); globals()['g'] = post; post.out(); h.out()
    W, H = FR[0][:2]; setup(W, H, SAMPLES); full = shot(RID + '-full', W, H, show=('all', 'panel'), sharp=.6, grain=.04)
    for o in GROUPS['panel']: o.hide_render = True
    only = shot(RID + '-post', W, H, sharp=.6, grain=.04); return full, only


OUT[0] = OUT[0] / 'raw'; OUT[0].mkdir(parents=True, exist_ok=True); RAW = OUT[0]
def finish(ims):
    OUT[0] = RAW.parent
    for k, im in enumerate(ims): save(RID, k, im[:FR[k][1], :FR[k][0]], *SRC['size'])
if RID.startswith('gong-qiao-045-a'):
    render = shot
    def shot(*a, **k): im = render(*a, **k); OUT[0] = RAW.parent; return im
    bridge()
elif RID.startswith('gong-qiao'): railing(); g.out(); W, H = FR[0][:2]; setup(W, H, SAMPLES); finish(tone([shot(RID, W, H, sharp=.6, grain=.035)]))
else:
    full, only = tone(canal()); end = np.zeros_like(only); W, H = FR[0][:2]; dx, dy = 2, 21; end[dy:, dx:] = only[:H - dy, :W - dx]; finish([full, end])
