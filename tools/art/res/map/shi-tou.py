"""Stones of Chu Tiên Trấn, as own models: the big mossy rocks, the scattered stones, the millstones with their poles, and the old paving.
No pixel of the original art is used. From the original files come only the outline of each stone, the size of the frames, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P shi-tou.py -- OUT_FOLDER RESOURCE_ID [samples]"""
import runpy, sys, zlib
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib')); sys.path.insert(0, str(Path(__file__).resolve().parent))
from build3d import *
from sculpt import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve() / 'raw', argv[1], int(argv[2]) if len(argv) > 2 else 48
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib'); SRC = A['load'](A['original'](A['res'](RID))); FR = [SRC['frame'](k) for k in range(SRC['n'])]
R = np.random.default_rng(zlib.crc32(RID.encode())); LIFT = 60; g = Batch()
def pixels(f): w, h = f[:2]; return np.array([p if p else (0, 0, 0, 0) for p in f[4]], float).reshape(h, w, 4)
PIX = [pixels(f) for f in FR]; GAP, COLS = 40, 6; CW, CH = max(f[0] for f in FR) + GAP, max(f[1] for f in FR) + 24; ROWS = -(-len(FR) // COLS); W, H = CW * min(COLS, len(FR)), CH * ROWS
SPOT = [((k % COLS) * CW + GAP - 6, (k // COLS) * CH + 14) for k in range(len(FR))]                 # all frames stand in one picture, far from each other
linear = lambda c: (np.asarray(c, float) / 255) ** 2.2
def at(x, y, h=0.): h = h + LIFT; return np.array((x, -2 * (y + .8660254 * h), h))                 # the point (x, y) of the picture, h above the ground


def blur(m, r):
    k = np.exp(-np.arange(-int(3 * r) - 1, int(3 * r) + 2) ** 2 / (2 * r * r)); k /= k.sum()
    for ax in (0, 1): m = np.apply_along_axis(lambda v: np.convolve(v, k, 'same') if len(v) >= len(k) else np.convolve(np.pad(v, len(k)), k, 'same')[len(k):-len(k)], ax, m)
    return m


def parts(m):                                                   # numbers the separate stones of a picture
    L = np.where(m, np.arange(1, m.size + 1).reshape(m.shape), 0)
    while True:
        P = np.pad(L, 1); N = np.max([P[1 + y:P.shape[0] - 1 + y, 1 + x:P.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)], 0) * m
        if (N == L).all(): return L
        L = N


# ---- rocks: the front of the stone, seen by the camera, stands out from its outline
def rock(m, ox, oy, col, mat, rough=1., Z=4):
    """m: the outline, one number for each pixel. Z: points for one pixel."""
    ys, xs = np.nonzero(m); y0, x0 = ys.min() - 2, xs.min() - 2; p = np.zeros((ys.max() - y0 + 3, xs.max() - x0 + 3)); p[ys - y0, xs - x0] = 1; n = Z if m.sum() < 900 else 2
    s = np.kron(p, np.ones((n, n))); s = blur(s, .9 * n); yy, xx = np.mgrid[0:s.shape[0], 0:s.shape[1]] / n; Q = np.stack([xx + ox, yy + oy, 0 * xx], -1); s = s + .24 * (lumps(Q, 3.4, 5) - .5); inside = s > .5
    if inside.sum() < 12: return
    e = inside & ~(np.roll(inside, 1, 0) & np.roll(inside, -1, 0) & np.roll(inside, 1, 1) & np.roll(inside, -1, 1)); E = np.argwhere(e) / n; D = np.zeros(s.shape); I = np.argwhere(inside)
    for i in range(0, len(I), 4000): J = I[i:i + 4000]; D[J[:, 0], J[:, 1]] = np.sqrt(((J[:, None] / n - E[None]) ** 2).sum(-1).min(1))
    T = D.max(); r = np.clip(D / T, 0, 1); t = T * 1.1 * np.sqrt(1 - (1 - r) ** 2); q = min(1., T / 24); turn = lambda s: np.array(((math.cos(s), -.8 * math.sin(s), .3), (math.sin(s), .8 * math.cos(s), .5), (0, 0, 1))); w = lambda size, seed: lumps(Q @ turn(.5 + seed) + 91 * seed, size, seed) - .5; ridge = lambda size, seed: 1 - np.abs(w(size, seed)) * 4      # ridge: sharp crests, wide hollows

    def facets(count, jitter):                                  # broken faces: the lowest of many leaning planes, a little rounded
        G = np.gradient(blur(t, 1.5 * n), 1 / n); F, soft = 0., .5 + 1.6 * q; low = np.full(s.shape, 1e9); L_ = []
        for a, b in I[R.choice(len(I), min(len(I), count), replace=False)]: ga, gb = np.clip((G[0][a, b], G[1][a, b]), -2.2, 2.2) + R.normal(0, jitter, 2); f = t[a, b] + ga * (yy - a / n) + gb * (xx - b / n); L_.append(f); low = np.minimum(low, f)
        for f in L_: F = F + np.exp(-np.clip((f - low) / soft, 0, 40))
        return low - soft * np.log(F) * .6
    big, mid, small = facets(int(np.clip(T * .17, 4, 7)), .62), facets(int(np.clip(T * .7, 7, 22)), .45), facets(int(np.clip(T * 2.5, 12, 60)), .6); t = np.clip(.12 * t + .46 * big + .30 * mid + .12 * small, 0, None); near = np.minimum(D, 3) / 3
    c, d, calm = ridge(17 * q + 4, 3), ridge(8 * q + 2.4, 4), smooth(w(15 * q + 4, 16), -.22, .22); e = .30 + .9 * calm; t = t + rough * near * ((4.2 * c + 1.7 * d * e) * q * .62 + (1.0 * w(3.4, 6) + .6 * w(1.7, 7)) * e * (.4 + .6 * q) + .25 * w(1.2, 8)); hollow = smooth(.6 * c + .4 * d, .45, -.35)
    C = np.asarray(col) * np.clip((1 + 1.0 * w(12 * q + 3, 17) + .9 * w(4, 11) + .8 * w(1.8, 12) + .4 * w(1.3, 15)) * (1 - .5 * hollow) * (.62 + .38 * smooth(D, 0, 1 + 6 * q)), .15, 2.4)[..., None]; crest = t - blur(t, 1.4 * n); C = C * np.clip(1 + (.9 / (.5 + q)) * crest * near, .35, 2.)[..., None]; hue = 1. if mat == 'rock' and q > .5 else .35; C = C * (1 + .55 * hue * w(3, 13)[..., None] * np.array((1, -.5, -.3)) + .5 * hue * w(8, 14)[..., None] * np.array((-.5, .6, -.7)))
    X, Y = xx + ox + x0 + 0., yy + oy + y0 + 0.; V = np.stack([X, 2000 - .866 * t - 0 * X, (-1000 - Y) / .8660254 + .5 * t], -1); V[..., 1] -= 4000; V[..., 2] += 4000 / 2 / .8660254; idx = np.arange(s.size).reshape(s.shape); ok = inside[:-1, :-1] & inside[1:, :-1] & inside[1:, 1:] & inside[:-1, 1:]
    f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[ok]; u, inv = np.unique(f, return_inverse=True); g.add(mat, V.reshape(-1, 3)[u], [tuple(int(z) for z in a) for a in inv.reshape(-1, 4)], C.reshape(-1, 3)[u], True, True)


def tuft(x, y, size, n):                                        # grass at the foot of a rock
    for _ in range(n):
        a = R.normal(0, .55); l = size * R.uniform(.5, 1.1); px, py = x + R.normal(0, 2.4), y + R.normal(0, 1.1); t = np.linspace(0, 1, 5); X, Y = px + l * np.sin(a) * t ** 1.4, py - l * np.cos(a) * t * (1 - .15 * t); w = .62 * (1 - t) ** .6 + .05; q = np.array((.060, .125, .018)) * R.uniform(.4, 2.1) * (1, R.uniform(.85, 1.1), 1)
        P = np.stack([np.concatenate([X - w, X + w]), np.full(10, -2000 - 30 + R.uniform(-3, 3)), 0 * np.concatenate([Y, Y])], -1); P[:, 2] = (-np.concatenate([Y, Y]) - P[:, 1] / 2) / .8660254; g.add('grass', P, [(i, i + 1, i + 6, i + 5) for i in range(4)], np.concatenate([q * (.45 + .8 * t[:, None])] * 2), False, True)


def rocks(big):
    MAT.update(rock=material('rock', .95, .22, .30, .5, dirt=.75), grass=material('grass', .8, .1, .1, .1, dirt=.3))
    if big: grow(MAT['rock'], .36, .55, (.060, .072, .020))
    masks = []
    for k, (p, (ox, oy)) in enumerate(zip(PIX, SPOT)):
        green = (p[..., 1] > p[..., 0] + 14) & (p[..., 1] > p[..., 2] + 22) if big else np.zeros(p.shape[:2], bool); m = p[..., 3] > 200; L = parts(m & ~green if big else m); keep = np.zeros(m.shape, int); j = 0
        for i in np.unique(L[L > 0]):
            q = L == i
            if q.sum() < (60 if big else 7) or (big and q.sum() < .3 * m.sum()): continue
            j += 1; keep[q] = j; c = p[q][:, :3].mean(0); rock(q, ox, oy, linear(c) * 1.9 + .02, 'rock', 1. if big else .8)
        if big:                                                 # grass where the rock meets the ground, most of it at the two ends
            q = keep > 0; X = np.nonzero(q.any(0))[0]; low = {x: np.nonzero(q[:, x])[0].max() for x in X}; w = len(X)
            for _ in range(int(4 + w / 5)): x = int(X[0] + w * np.clip(R.beta(.75, .75), .03, .97)); x = min(max(x, X[0]), X[-1]); tuft(ox + x, oy + low[x] + (.5 if w > 60 else -.5), 6.5 if w > 60 else 4.6, int(R.integers(8, 17)))
        masks.append(keep)
    return masks


def shade(q, long, strong):                                     # the soft shadow of a rock: its outline slides to the right and a little up
    s = np.zeros(q.shape); h = np.nonzero(q.any(1))[0]; h = len(h) * long
    for t in np.linspace(0, 1, 10):
        dx, dy = int(round(h * .85 * t)), int(round(-h * .12 * t)); z = np.zeros(q.shape); y0 = max(0, -dy); src = q[y0:, :q.shape[1] - dx]; z[:q.shape[0] - y0, dx:] = src; s = np.maximum(s, z * (1 - .25 * t))
    return blur(s, 1.6) * strong


# ---- millstones
WOOD, POLE = np.array((.115, .088, .070)), np.array((.062, .046, .036))
def disc(ox, oy, x, y, n, r, thick, col, hole=.33):
    """A stone ring. (x, y) is the middle of its upper face on the picture, n the way it looks: right, to the viewer, up."""
    n = np.array((n[0], -n[1], n[2]), float); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.) if abs(n[2]) < .95 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); h = r * math.sqrt(max(0, 1 - n[2] ** 2)) + thick * abs(n[2]); c = at(ox + x, oy + y, h); s = R.uniform(0, 90)
    prof = [(hole, -1), (hole, -.5), (hole, -.08), (hole + .035, 0), (hole + .12, .02), (.55, .03), (.75, .03), (.94, .01), (.99, -.05), (1, -.12), (1., -.5), (1, -.9), (.98, -1)]; q = np.linspace(0, 1, 90); a = np.linspace(0, TAU, 220, endpoint=False); P0 = curve(np.array(prof), q); rr, zz = P0[:, :1] * r, P0[:, 1:] * thick
    P = c + (rr * np.cos(a))[..., None] * u + (rr * np.sin(a))[..., None] * v + zz[..., None] * n; k = lumps(P + s, 4.5, 5) - .5; f = lumps(P + s, 1.7, 6) - .5; top = (smooth(P0[:, 0], hole + .04, hole + .12) * smooth(P0[:, 0], .97, .90) * (P0[:, 1] > -.06))[:, None]; cut_ = smooth(np.abs((a * 16 / TAU + .6 * rr / r * 3) % 1 - .5), .10, .05) * top      # the grooves that grind
    edge = smooth(P0[:, 0], .93, .99)[:, None] * smooth(-P0[:, 1], .25, .0)[:, None]; P = P + n * (1.2 * k + 1. * f - .22 * cut_)[..., None] - (np.cos(a)[None, :, None] * u + np.sin(a)[None, :, None] * v) * (1.6 * np.clip(k, 0, 1) * edge)[..., None]; C = np.asarray(col) * np.clip((1 + .9 * k + 1.5 * f) * (1 - .12 * cut_) * (1 + .25 * edge), .2, 2)[..., None]; m = 220
    g.add('stone2', P.reshape(-1, 3), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(89) for j in range(m)], C.reshape(-1, 3), True, True)


def pole(ox, oy, p, q, r, up=15):                               # a log: p is its foot, q its upper end
    a, b = at(ox + p[0], oy + p[1], r * .8), at(ox + q[0], oy + q[1], up); t = np.linspace(0, 1, 9)[:, None]; P = a * (1 - t) + b * t; P[1:-1] += R.normal(0, .22, (7, 3))
    bark = lambda u, v, X: ((lambda w: (.14 * w + .5 * (lumps(X, 2., 8) - .5), .85 + .14 * w + .8 * (lumps(X * (1, 1, .5), 1.8, 9) - .5)))(np.sin(u * TAU * 9 + 3 * np.sin(v * 9) + 4 * lumps(X * (1, 1, .4), 5, 7))))
    rope(g, 'log', P, r * R.uniform(.92, 1.08, 9), POLE, bark, (50, 120)); d = (b - a) / np.linalg.norm(b - a)
    for e, s in ((a, -1), (b, 1)): x = np.cross(d, (0, 0, 1.)); x /= np.linalg.norm(x); y = np.cross(d, x); skin(g, 'log', [(e + d * s * .05, x * r * .9, y * r * .9), (e + d * s * .35, x * r * .72, y * r * .72)], WOOD * 1.3, lambda u, v, X: (0 * u, .8 + .3 * np.sin(v * 9)), (24, 8))


def mill():
    MAT.update(stone2=material('stone2', .9, .22, .30, .6, dirt=.9), log=material('log', .9, .2, .25, .5, dirt=.8)); DARK, PALE, TEAL = np.array((.075, .066, .060)), np.array((.225, .210, .185)), np.array((.105, .135, .130)); lead = np.array((.075, .070, .066))
    S = SPOT[0]; disc(*S, 44, 13.5, (.05, .14, .98), 17.6, 8, DARK * 1.35); disc(*S, 77.5, 16.5, (.46, .78, .43), 16.6, 8, DARK * .8, .38); pole(*S, (44.5, 37), (47.5, 9), 2., 21); pole(*S, (58.5, 34.5), (51.5, 5), 1.7, 21); pole(*S, (3, 37), (48, 3.5), 2.7, 24)
    S = SPOT[1]; disc(*S, 22, 23.5, (.05, .18, .97), 17.4, 7, PALE); disc(*S, 56.5, 26.5, (.48, .77, .43), 16.6, 8, lead * 1.5, .36); pole(*S, (3.5, 46), (34, 3), 3., 26); pole(*S, (23, 53.5), (31, 14.5), 3.2, 22)
    S = SPOT[2]; disc(*S, 27.5, 10.5, (-.06, -.08, .99), 17.4, 8, TEAL); disc(*S, 17, 24.5, (-.35, .60, .71), 16.4, 6, TEAL * 1.08, .40); pole(*S, (61, 16.8), (35.5, 2), 1.7, 8)
    S = SPOT[3]; disc(*S, 33, 19, (.1, .12, .98), 18.4, 5, PALE); disc(*S, 18, 8.8, (-.36, -.24, .90), 18, 7, PALE * 1.1, .30); pole(*S, (56.5, 38), (46.2, 12), 1.9, 17); pole(*S, (65.5, 32.2), (47.5, 10.5), 1.8, 16); pole(*S, (8, 48.8), (33, 9), 3.3, 27)


# ---- paving
def paving():
    """Rows of worn slabs; at the rim the loose ones lie in any direction. They fill the outline of the original."""
    MAT['flag'] = material('flag', .9, .24, .34, .7, crack=.35, dirt=.8); grow(MAT['flag'], .28, .35, (.060, .062, .026)); A2 = np.stack(np.meshgrid(np.linspace(-.48, .48, 11), np.linspace(-.46, .46, 7), indexing='ij'), -1).reshape(-1, 2); base = linear(np.concatenate([p[p[..., 3] > 200] for p in PIX])[:, :3].mean(0)) * 2.4
    def brick(ox, oy, c, u, v, z, j):                           # c: middle in plan (a, b); u and v: its sides
        n = (14, 9); s, t = np.meshgrid(np.linspace(-.5, .5, n[0] * 2), np.linspace(-.5, .5, n[1] * 2), indexing='ij'); e = np.minimum(.5 - np.abs(s), (.5 - np.abs(t)) * .6) * 16; P2 = np.asarray(c) + s[..., None] * u + t[..., None] * v; Q = np.concatenate([P2, 0 * P2[..., :1]], -1) + ox; w = lumps(Q, 3.2, 5) - .5; f = lumps(Q, 1.4, 6) - .5
        h = z + .9 * w + .5 * f - 1.3 * (1 - smooth(e, 0, 1.1)) + (s * j[0] + t * j[1]); tone_ = base * j[2] * np.clip((1 + .8 * w + .9 * f) * (1 + .55 * np.exp(-((e - .9) / .45) ** 2) * (.4 + 1.2 * (lumps(Q, 6, 9)))), .3, 2.2)[..., None]; x, y = P2[..., 0] + P2[..., 1], (P2[..., 0] - P2[..., 1]) / 2
        V = np.stack([x, -2 * (y + .8660254 * LIFT), h + LIFT], -1); m0, m1 = s.shape; I = np.arange(m0 * m1).reshape(m0, m1); g.add('flag', V.reshape(-1, 3), [(I[i, k], I[i + 1, k], I[i + 1, k + 1], I[i, k + 1]) for i in range(m0 - 1) for k in range(m1 - 1)], tone_.reshape(-1, 3), True, True)
        rim = np.concatenate([I[:, 0], I[-1, 1:], I[-2::-1, -1], I[0, -2:0:-1]]); top = V.reshape(-1, 3)[rim]; low = top.copy(); low[:, 2] = LIFT - 1.6; k = len(rim); g.add('flag', np.concatenate([top, low]), [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], base * .30, False, True)
    for p, (ox, oy) in zip(PIX, SPOT):
        m = p[..., 3] > 170; h, w = m.shape; cover = np.zeros(m.shape, bool); yy, xx = np.mgrid[0:h, 0:w] + .5; pa, pb = xx / 2 + yy, xx / 2 - yy
        def look(c, u, v): P = c + A2 @ np.stack([u, v]); x, y = (P[:, 0] + P[:, 1]).astype(int), ((P[:, 0] - P[:, 1]) / 2).astype(int); ok = (x >= 0) & (y >= 0) & (x < w) & (y < h); return x, y, ok
        def lay(c, u, v, z, j): brick(ox, oy, np.asarray(c) + (ox / 2 + oy, ox / 2 - oy), u, v, z, j); M2 = np.linalg.inv(np.stack([u, v], 1)); q = np.einsum('ij,jhw->ihw', M2, np.stack([pa - c[0], pb - c[1]])); cover[(np.abs(q) < .5).all(0)] = True
        r = 0; a = pa.min()
        while a < pa.max():                                     # the rows run up to the right
            b = pb.min() - R.uniform(0, 14); d = 7.6
            while b < pb.max():
                l = R.uniform(11, 17); c = np.array((a + d / 2, b + l / 2)); u, v = np.array((0, l - .35)), np.array((d - .35, 0)); x, y, ok = look(c, u, v)
                if ok.all() and m[y, x].mean() > .97: lay(c, u, v, 2.2 + R.normal(0, .25), (R.normal(0, .5), R.normal(0, .4), R.uniform(.62, 1.35)))
                b += l
            a += d
        for _ in range(110):
            free = np.argwhere(m & ~cover)
            if len(free) < 40: break
            best = (6, None)
            for y, x in free[R.integers(0, len(free), 90)]:
                c = np.array((x / 2 + y, x / 2 - y)) + R.normal(0, 2, 2); th = R.uniform(0, math.pi); l, d = R.uniform(9.5, 12), R.uniform(5.4, 6.6); u, v = np.array((math.cos(th), math.sin(th))) * l, np.array((-math.sin(th), math.cos(th))) * d; X, Y, ok = look(c, u, v); s = np.where(ok, 0., -2.2); X, Y = np.clip(X, 0, w - 1), np.clip(Y, 0, h - 1); s = s + ok * np.where(m[Y, X], np.where(cover[Y, X], -.25, 1.), -2.2)
                if s.sum() > best[0]: best = (s.sum(), (c, u, v))
            if best[1] is None: break
            lay(*best[1], 3.2 + R.normal(0, .4), (R.normal(0, .6), R.normal(0, .5), R.uniform(.65, 1.3)))


BIG = RID == 'shan-shi'; ROCK = BIG or RID == 'xiao-shi-kuai'
keep = rocks(BIG) if ROCK else (mill() if RID == 'stone-1011' else paving()); g.out(); setup(W, H, SAMPLES); OUT[0].mkdir(parents=True, exist_ok=True); im = shot(RID, W, H, sharp=.9, grain=.02)
if not ROCK: im = tone(im, FR, RID, .7, 1.7)
if RID == 'stone-1011': im = ground_shadow(RID, W, H, im, .62, LIFT, (.75, .10), fade=(1, 1))
OUT[0] = OUT[0].parent; cw, ch = SRC['size']; old, new = [], []
for k, (f, (ox, oy)) in enumerate(zip(FR, SPOT)):
    w, h, fx, fy = f[:4]; p = cut(im, ox, oy, w, h)
    if ROCK:
        q = keep[k]; yy, xx = np.mgrid[0:h, 0:w]; a = p[..., 3:] / 255; sh = np.zeros((h, w))
        for i in range(1, q.max() + 1):                         # each stone gets the mean colour of the old one
            z = (q == i) & (p[..., 3] > 200)
            if z.sum() < 5: continue
            o = PIX[k][q == i][:, :3]; n = p[z][:, :3]; c = float(np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .8, 1.6)); near = (blur((q == i) * 1., 1.5) > .02) & ((q == 0) | (q == i)); fn = lambda v: 255 * (np.clip(v, 0, 255) / 255) ** c; gain = np.clip(o.mean(0) / np.maximum(fn(n).mean(0), 1), .4, 2.5); v = np.clip(fn(p[near, :3]) * gain, 0, 255); gr = np.clip((v[:, 1:2] - v[:, 0:1] - 6) / 14, 0, 1); lum = v.mean(1, keepdims=True) * o.mean(0) / o.mean(); p[near, :3] = v * (.45 + .55 * gr) + lum * (.55 - .55 * gr); sh = np.maximum(sh, shade((q == i) * 1., .30 if BIG else .20, 140 if BIG else 125))
        e = np.clip((w - 1 - xx) / 5, 0, 1) * np.clip((h - 1 - yy) / 3, 0, 1) * np.clip(xx / 3, 0, 1); al = a[..., 0]; full = 255 * al + sh * e * (1 - al); p = np.concatenate([p[..., :3] * (255 * al / np.maximum(full, 1e-6))[..., None], full[..., None]], -1)
    out = np.zeros((h + fy, w + fx, 4)); out[fy:, fx:] = p; save(RID, k, out, cw, ch)
