"""Things in front of the houses, as own models: baskets with a carrying pole, ladders, and the frames of the medicine shop. No pixel of the original art is used.
From the original files come only where each thing stands on the picture, the size of the frames, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P fang-wu-dao-ju.py -- OUT_FOLDER RESOURCE_ID [samples]"""
import runpy, sys, zlib
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 24
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib'); SRC = A['load'](A['original'](A['res'](RID))); FR = [SRC['frame'](k) for k in range(SRC['n'])]
R = np.random.default_rng(zlib.crc32(RID.encode())); ORG[:] = [0, 0]; g = None
MAT.update(cane=material('cane', .8, .3, .4, .5, dirt=.5), timber=material('timber', .85, .30, .45, .9, streak=.35, dirt=.7), cord=material('cord', 1, .3, .4, .5), ink=material('ink', .9, .2, .2, .2, dirt=0.))
CANE, WOOD, PALE, CORD, INK = np.array((.40, .255, .115)), np.array((.088, .053, .035)), np.array((.170, .130, .100)), np.array((.050, .046, .044)), (.006, .006, .006)


def at(x, y, z=0.): d = y + .866 * z; return x / 2 + d, x / 2 - d, z      # the thing is z high at the point (x, y) of the picture
def tube(mat, Q, r, col, m=7, rough=.06): g.tube(mat, [at(*q) for q in Q], r, col, m, rough)
def bough(q0, q1, r, col, bend=.5, n=8, m=8):
    k = np.linspace(0, 1, n)[:, None]; P = np.array(q0, float) * (1 - k) + np.array(q1, float) * k; P[1:-1] += R.normal(0, bend, (n - 2, 3)); tube('timber', P, np.interp(k[:, 0], (0, 1), np.broadcast_to(r, 2)) * R.uniform(.88, 1.1, n), col * R.uniform(.85, 1.15), m)


def basket(x, y, r=14, h=19, handles=True):
    """Woven cane. (x, y) is the middle of the bottom."""
    n = 28; rad = lambda z: r * (.90 + .13 * math.sin(math.pi * (z / h) * .75)); p = lambda t, z, d=0.: (x + math.cos(t) * (rad(z) + d), y + math.sin(t) * (rad(z) + d) / 2 - .866 * z, z)
    for i in range(int(h / 1.75)):
        z = .8 + i * 1.75; T = np.linspace(0, TAU, n * 2 + 1); tube('cane', [p(t, z, .55 * (1 if (j // 2 + i) % 2 else -1)) for j, t in enumerate(T)], .95, CANE * R.uniform(.6, 1.35), 5, .1)
    for k in range(n): t = (k + .5) * TAU / n; tube('cane', [p(t, z) for z in (0, h / 2, h)], .75, CANE * R.uniform(.35, .8), 5)
    for z, k in ((h, 1.5), (h * .62, .8)): tube('cord', [p(t, z, .7) for t in np.linspace(0, TAU, 33)], k, CORD * 1.6, 6)
    g.turn('dark', at(x, y, .5), [(r * .85, 0), (r * .85, 1)], (.03, .022, .014), 20)
    for t in ((.35, math.pi + .35) if handles else ()): a = np.array(p(t, h)); tube('cord', [a + (-3, 0, 0), a + (-2, -4.6, 3), a + (2, -4.6, 3), a + (3, 0, 0)], 1, CORD * 2, 6)


def rope(*Q):                                                    # a slack cord through some points
    k = np.linspace(0, len(Q) - 1, 6 * len(Q)); P = np.array(Q, float); T = np.stack([np.interp(k, range(len(Q)), P[:, i]) for i in range(2)], -1); T[1:-1] = (T[:-2] + 2 * T[1:-1] + T[2:]) / 4; T[1:-1] = (T[:-2] + 2 * T[1:-1] + T[2:]) / 4; tube('cord', [(x, y, 1.) for x, y in T], .75, CORD * 1.3, 5, .2)


def load(b0, b1, p0, p1, *ropes): basket(*b0, h=13.5); basket(*b1, h=13.5); bough((*p0, 24), (*p1, 24), (2.6, 2.9), PALE, .3); tube('cord', [(p1[0] - 2.5, p1[1] - 2.6, 25), (p1[0] + 1, p1[1] + 2.6, 25)], 1.4, CORD * 2, 6); [rope(*q) for q in ropes]
def sticks(x, y, *tips): basket(x, y, 14.5, 22); [bough((x + i * 4 - 4, y - 8, 8), (*t, 40), (3, 2.8), WOOD * 1.25, .3, 6) for i, t in enumerate(tips)]


def ladder(a0, a1, b0, b1, rungs=8):
    high = (a0[1] - a1[1]) * .85; f = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, high * t)
    for p, q in ((a0, a1), (b0, b1)): bough(f(p, q, 0), f(p, q, 1), (3.6, 3.1), WOOD, .35, 9, 9)
    for k in range(rungs): t = .05 + .68 * k / (rungs - 1) + R.uniform(-.008, .008); bough(f(a0, a1, t + R.uniform(-.006, .006)), f(b0, b1, t), 1.7, WOOD * 1.3, .15, 5, 7)


def frame(TL, TR, BR, BL):
    """The frame of the medicine shop: woven cane with the word for medicine in ink."""
    C = np.array([TL, TR, BR, BL], float); low = C[:, 1].max(); p = lambda s, t, d=0.: (lambda q: (q[0], q[1], (low - q[1]) * .8 + d * 1.6))((C[0] * (1 - s) + C[1] * s) * (1 - t) + (C[3] * (1 - s) + C[2] * s) * t)
    for n, m, way in ((17, 24, 0), (24, 17, 1)):
        for i in range(n):
            s = (i + .5) / n + R.normal(0, .003); L = np.linspace(.01, .99, m * 2 + 1); T = [p(*((s, t) if way == 0 else (t, s)), .8 * math.sin(t * m * math.pi + (i + way) * math.pi)) for t in L]; R.random() > .04 and tube('cane', T, 1.15, np.array((.30, .165, .060)) * R.uniform(.55, 1.3), 5, .1)
    e = .07
    for a, b in (((0, -e), (0, 1 + e)), ((1, -e), (1, 1 + e)), ((-e * 1.4, 0), (1 + e * 1.4, 0)), ((-e * 1.4, 1), (1 + e * 1.4, 1))): q0, q1 = p(*a, 1.5), p(*b, 1.5); bough(q0, q1, 4.3, WOOD * .95, .35, 9, 5)
    word = [[(.10, .90), (.5, .915), (.92, .94)], [(.33, 1.02), (.31, .82)], [(.68, 1.03), (.66, .83)], [(.52, .82), (.46, .76)], [(.37, .75), (.38, .52), (.63, .53), (.64, .76), (.37, .75)], [(.39, .64), (.62, .645)], [(.25, .79), (.13, .66), (.27, .65), (.11, .50), (.29, .50)], [(.79, .80), (.70, .67), (.85, .67), (.71, .51), (.90, .52)], [(.04, .37), (.5, .39), (.97, .42)], [(.5, .49), (.51, .2), (.49, -.03)], [(.45, .36), (.28, .17), (.05, .04)], [(.55, .36), (.73, .18), (.98, .03)]]
    for Q in word:                                              # strokes of a brush: thick where it starts, thin where it leaves
        k = np.linspace(0, len(Q) - 1, 5 * len(Q)); P = np.array(Q); x, y = (np.interp(k, range(len(Q)), P[:, i]) for i in (0, 1)); r = np.interp(np.linspace(0, 1, len(k)), (0, .25, .7, 1), (3.7, 2.8, 3.1, 1.2)) * R.uniform(.85, 1.15); tube('ink', [p(.17 + .66 * a, .80 - .60 * b, 2.6) for a, b in zip(x, y)], r, INK, 7, .12)


def rack(flip):
    """The same frame seen from its edge: two bent rails with dark cane between them."""
    X = (lambda x: 192 - x) if flip else (lambda x: x); B = lambda Q, n=26: [(X(np.interp(t, [q[0] for q in Q], [q[1] for q in Q])), np.interp(t, [q[0] for q in Q], [q[2] for q in Q])) for t in np.linspace(0, 1, n)]
    up, lo = B(((0, 7, 7), (.27, 58, 27), (.56, 110, 55), (.78, 148, 82), (1, 186, 115))), B(((0, 9, 9), (.25, 46, 40), (.46, 84, 70), (.72, 134, 94), (1, 184, 119))); z = lambda y: (125 - y) * .7
    for i in range(len(up) - 1): g.add('cane', [at(*up[i], z(up[i][1]) - 5), at(*lo[i], z(lo[i][1]) - 5), at(*lo[i + 1], z(lo[i + 1][1]) - 5), at(*up[i + 1], z(up[i + 1][1]) - 5)], [(0, 1, 2, 3)], (.020, .016, .013))
    for k in range(1, 48): t = k / 48; i = t * (len(up) - 1); j = int(i); u, l = np.array(up[j]), np.array(lo[j]); tube('cane', [(*u, z(u[1]) - 3), (*((u + l) / 2 + R.normal(0, .8, 2)), z(u[1]) - 6), (*l, z(l[1]) - 3)], .7, (.085, .062, .040), 5)
    for Q, r, c in ((up, 3.4, 1.05), (lo, 3.0, .85)): tube('timber', [(x, y, z(y)) for x, y in Q], r, WOOD * c, 8, .09)
    for (x, y), (a, b), r in (((101, 48), (120, 61), 5), ((82, 66), (92, 73), 4), ((2, 3), (14, 12), 5), ((178, 112), (188, 120), 5.4)): tube('timber', [(X(x), y, z(y) + 4), (X(a), b, z(b) + 4)], r, WOOD * 1.2, 6, .05)


THINGS = {'fang-wu-dao-ju-079': [lambda: sticks(24.5, 32, (7, 3), (24, 14), (18, 16)), lambda: sticks(24, 41, (8, 13), (28, 3), (34, 14)), lambda: sticks(20, 39, (8, 12), (18, 2), (34, 14)),
                                 lambda: load((21, 22), (93, 56), (47, 19), (96, 35), ((34, 8), (43, 20), (50, 27), (60, 22)), ((82, 42), (68, 41), (72, 50), (76, 44))), lambda: load((22, 57), (93, 22), (29, 38), (83, 5), ((80, 12), (66, 22), (60, 32), (74, 34), (88, 28))),
                                 lambda: load((22, 53), (90, 18), (31, 40), (97, 31), ((76, 6), (73, 22), (84, 37), (100, 33), (106, 10)), ((36, 45), (44, 52), (53, 46), (50, 41))), lambda: load((23, 19), (94, 53), (20, 9), (70, 55), ((36, 6), (42, 18), (44, 30)), ((54, 54), (66, 58), (78, 46), (84, 34), (100, 34)))],
          'fang-wu-dao-ju-089': [lambda: ladder((38, 173), (5, 14), (61, 163), (28, 4)), lambda: ladder((38, 131), (5, 4), (61, 143), (28, 16)), lambda: ladder((5, 163), (37, 4), (28, 174), (60, 14)), lambda: ladder((6, 141), (39, 14), (29, 130), (62, 4)),
                                 lambda: rack(False), lambda: rack(True), lambda: frame((13, 58), (112, 11), (181, 142), (87, 188)), lambda: frame((84, 10), (181, 59), (107, 187), (12, 137))]}
# the soft shadows on the ground: outline, darkness, softness
SHADE = {'fang-wu-dao-ju-079': [((22, 38, 17, 6),), ((22, 46, 17, 6),), ((20, 43, 17, 6),), ((24, 27, 18, 7), (92, 59, 18, 6), (74, 40, 26, 6)), ((26, 60, 18, 6), (96, 28, 18, 7), (58, 38, 26, 6)), ((26, 57, 18, 6), (96, 24, 18, 7), (68, 44, 28, 5)), ((26, 24, 18, 7), (97, 57, 18, 6), (54, 40, 18, 8))],
         'fang-wu-dao-ju-089': [((40, 174), (62, 165), (106, 92), (84, 84)), ((40, 131), (62, 143), (104, 108), (80, 88)), ((8, 162), (34, 175), (140, 104), (108, 86)), ((8, 141), (32, 133), (140, 94), (132, 88)), ((12, 74), (84, 70), (186, 118), (142, 134)), ((8, 120), (108, 70), (228, 77), (108, 134)), ((18, 130), (60, 120), (92, 186), (150, 168), (150, 76), (90, 100)), ((120, 180), (160, 100), (224, 128))]}

W, H = max(f[0] for f in FR), max(f[1] for f in FR); B = []
for k, make in enumerate(THINGS[RID]): g = Batch(f'f{k}'); make(); B.append(g)
[b.out() for b in B]; setup(W, H, SAMPLES); (OUT[0] / 'raw').mkdir(parents=True, exist_ok=True); out, OUT[0] = OUT[0], OUT[0] / 'raw'; P = []
for k in range(len(B)):
    for name, L in GROUPS.items():                              # the other things must not throw a shadow on this one
        for q in L: q.hide_render = name != f'f{k}'
    P.append(shot(f'{RID}-{k}', W, H, show=(f'f{k}',), sharp=.7, grain=.04))
OUT[0] = out
o = np.concatenate([[p for p in f[4] if p and p[3] > 200] for f in FR]).astype(float)[:, :3]; n = np.concatenate([im[im[..., 3] > 200][:, :3] for im in P]); gam = float(np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .75, 1.35)); f = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam; gain = o.mean(0) / f(n).mean(0); print('TONE', RID, 'old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(gam, 2), 'gain', gain.round(2))
yy, xx = np.mgrid[0:H, 0:W] + .5; ker = np.exp(-np.arange(-8, 9) ** 2 / 24.); ker /= ker.sum()
for k, im in enumerate(P):
    w, h = FR[k][:2]; im[..., :3] = np.clip(f(im[..., :3]) * gain, 0, 255); Q = SHADE[RID][k]; m = np.zeros((H, W))
    if len(Q[0]) == 4 and RID.endswith('079'): m = np.max([np.clip(1.6 - 1.6 * np.hypot((xx - x) / rx, (yy - y) / ry), 0, 1) for x, y, rx, ry in Q], 0) * 105
    else:
        c = np.zeros((H, W), bool)                              # inside the outline: count the edges to the right
        for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]): c ^= ((y0 > yy) != (y1 > yy)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0 + 1e-9) + x0)
        m = c * 96.
        for ax in (0, 1): m = np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), ax, m)
    m *= np.clip(np.minimum(np.minimum(xx, w - xx) / 8, np.minimum(yy, h - yy) / 6), 0, 1); al = im[..., 3] / 255; full = al * 255 + m * (1 - al); im[..., :3] *= (al * 255 / np.maximum(full, 1e-6))[..., None]; im[..., 3] = full; save(RID, k, cut(im, 0, 0, w, h), *SRC['size'])
