"""The stone tablets of Chu Tiên Trấn, as own models: the tall one on a dragon turtle, the turtle with the coiled snake, the road tablet and two small boundary stones.
No pixel of the original art is used. From the original files come only where the parts stand, the size and the cut of the frames, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P shi-bei.py -- OUT_FOLDER RESOURCE_ID [samples]"""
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
R = np.random.default_rng(zlib.crc32(RID.encode())); W, H = FR[0][0] + FR[1][0], FR[0][1]; LIFT = 60; g = Batch()       # LIFT: away from the brown mud that the materials have near z = 0
MAT.update(old=material('old', .85, .38, .42, .9, streak=.22, dirt=.9), fine=material('fine', .85, .26, .30, .5, streak=.25, dirt=.9), mossy=material('mossy', .9, .24, .28, .7, streak=.25, dirt=.8)); grow(MAT['mossy'], .40, .75, (.085, .088, .022)); wear(MAT['old'], .70, 1.25); wear(MAT['fine'], *((.30, 2.) if RID == 'shi-bei-1' else (.5, 1.45)))
GREY, PALE, BLUE, BROWN, EARTH, GREEN = np.array((.230, .245, .250)), np.array((.30, .32, .33)), np.array((.135, .165, .200)), np.array((.170, .128, .100)), np.array((.215, .195, .160)), np.array((.016, .034, .030))
def foot(x, y): ORG[:] = [x, y + LIFT * .8660254]               # the left corner of the thing on the picture
def block(a, b, z, col, side=None, chip=1., mat='old', top=None): slab(g, mat, a, b, (z[0] + LIFT, z[1] + LIFT), col, side, chip, R, top=top, step=.4)


def carved(w, h, n):                                            # a band of leaves and curls between two lines
    def f(x, y): c = x / w * n; i = np.floor(c); q = np.where(i % 2, 1, -1); dx, dy = (c - i - .5) * w / n, y - h / 2; d = np.hypot(dx, dy); s = .5 + .5 * np.sin(d * 1.5 - q * np.arctan2(dy, dx)); e = np.minimum(y, h - y); r = 1 - smooth(e, .5, 1.1); m = lumps(np.stack([x, y, 0 * x], -1), 3.5, 5); return (.8 * s * (1 - r) + .8 * r) * m * 1.6, (.38 + .7 * s * (1 - r) + .7 * r) * (.5 + m)
    return f


def turtle(c, z, k, col, shell, high=1.):
    """The dragon turtle. It looks along -b. c: the middle (a, b) of the shell, z: the ground under it, k: the size."""
    o, F, S, U = M((*c, z + LIFT))[0], np.array((-1, -1, 0)) / R2, np.array((1, -1, 0)) / R2, np.array((0, 0, 1.)); ax = (F, S, U); w = lambda f, s, h: o + k * (F * f + S * s + U * h); B = []
    def b(f, s, h, r): B.append((w(f, s, h), np.broadcast_to(r, 3) * k * (1.22 if f > 25 and h > 18 * high else 1), ax))
    def chain(P, r, n=6):
        P = np.array(P, float); T = np.linspace(0, len(P) - 1, n)
        for t in T: q = [np.interp(t, range(len(P)), P[:, i]) for i in range(3)]; b(*q, np.interp(t, range(len(P)), r))
    def scutes(u, v, P):                                        # six-sided plates, and short ribs on the rim
        f, s = ((P - o) @ F) / k, ((P - o) @ S) / k; q = 10.5; h = np.full(f.shape, 9.); h2 = h.copy()
        for i in range(-5, 6):
            for j in range(-4, 5): d = np.hypot(f - (i + .5 * (j % 2)) * q, s - j * q * .866); h2 = np.where(d < h, h, np.minimum(h2, d)); h = np.minimum(h, d)
        e = smooth(h2 - h, .3, 1.5); rim = v < .42; rib = smooth(np.abs((u * 34) % 1 - .5), .42, .30); return k * np.where(rim, .5 * rib, 1.1 * e + .5 * smooth(h, 3.2, 1.5)), np.where(rim, .6 + .5 * rib, .42 + .7 * e)
    skin(g, 'old', [(w(0, 0, h), F * rf * k, S * rs * k) for h, rf, rs in ((8.5, 25, 16.5), (11, 31, 21), (13.4, 31.5, 21.4), (15, 29.5, 19.8), (20, 26, 17.2), (25, 18.5, 12.2), (28, 9.5, 6), (29, 2, 1.4))], shell, scutes, (300, 220))
    b(0, 0, 8, (25, 16.5, 6)); chain(((22, 0, 11), (28, 0, 16), (32, 0, 22 * high)), (8.5, 8, 7.4), 6)
    for q in (-1, 1):
        chain(((17, q * 13, 9), (22, q * 18, 8)), (7, 7.2), 4); chain(((23, q * 18.5, 5), (28, q * 19, 2.6)), (4.6, 4), 3); chain(((-19, q * 13, 9), (-21, q * 18, 6), (-18, q * 20, 2.6)), (7, 5.6, 3.8), 6)
        for i in (-1, 0, 1): chain(((30, q * 19 + i * 2.7, 2.4), (33.6, q * 19 + i * 3.3, 1.)), (1.7, .9), 3)
    chain(((-29, 0, 9), (-35, 2, 7), (-38, 5, 10)), (3.4, 2.4, 1.), 7)
    z1 = 30 * high; w0 = w; w = lambda f, s, h: w0(32 + (f - 32) * 1.12, s * 1.28, z1 + (h - z1) * 1.25)      # the head is large
    z1 = 30 * high; b(34, 0, z1, (8.6, 7.6, 7)); b(42, 0, z1 - .4, (6.4, 6.6, 4.3)); b(46.6, 0, z1 + 1.8, (2.6, 4.4, 2.5)); b(40, 0, z1 - 7.6, (6.4, 5, 2.1)); b(33, 0, z1 - 6, (4, 6, 5)); b(45, 0, z1 - 8, (1.8, 3, 1.4))
    for q in (-1, 1):
        b(47.4, q * 2.2, z1 + 3, 1.5); b(39.6, q * 5.1, z1 + 4.2, (2.1, 1.7, 1.9)); chain(((36, q * 6.4, z1 + 5.4), (40, q * 5.2, z1 + 7), (43.4, q * 3, z1 + 5.6)), (1.7, 1.8, 1.), 6); chain(((31, q * 6.6, z1 + 1), (28, q * 8.8, z1 + 2.4)), (2.4, 1.2), 5)
        chain(((34, q * 3.4, z1 + 6), (30.5, q * 4.4, z1 + 8.4), (27, q * 5., z1 + 9.4)), (2.4, 1.9, .9), 8); chain(((30, q * 6.4, z1 - 3), (25, q * 8.4, z1 - 3), (21, q * 9, z1 + .4)), (2.6, 1.9, .8), 7); chain(((45, q * 4.6, z1 - 1.6), (47, q * 7, z1 - 4), (45, q * 8.6, z1 - 8)), (1.2, .9, .6), 7)
        for i in range(3): chain(((44.5 - i * 3, q * 4.4, z1 - 3.6), (44.5 - i * 3, q * 4.2, z1 - 5.8)), (1., .6), 3)
    for i in range(4): chain(((37 - i * 3.4, 0, z1 + 6.4 - .3 * i), (34.6 - i * 3.6, 0, z1 + 9.8 - i * 1.4)), (2.1, .9), 4)
    for q in (-2, 0, 2): chain(((41, q, z1 - 9), (39, q * 1.5, z1 - 15)), (1.5, .6), 4)
    clay(g, 'fine', B, col, .42)
    for q in (-1, 1): clay(g, 'fine', [(w(41.0, q * 5.6, z1 + 4.4), .9 * k)], (.02, .02, .02), .3)


def tall():                                                     # the tablet on the turtle
    foot(4, 180); block((0, 45), (0, 64), (0, 2.4), PALE); block((1.4, 43.6), (1.4, 62.6), (2.4, 8.4), GREY * .55, lambda x, y: carved(42 if x.max() < 50 else 61, 6, 7 if x.max() < 50 else 10)(x, y)); block((.4, 44.6), (.4, 63.6), (8.4, 10.6), GREY, top=GREY * .9)
    turtle((22.5, 35.5), 10.6, 1., GREY * .85, GREY * .85)
    block((5.5, 39.5), (30.5, 44.5), (28, 150), GREY * .95, chip=1.3); X, Z = (10.2, 34.8), (44, 140)
    slab(g, 'fine', X, (30.1, 32), (Z[0] + LIFT, Z[1] + LIFT), GREEN, None, .5, R, step=.4)
    for p, q in (((X[0], Z[0]), (X[1], Z[0])), ((X[1], Z[0]), (X[1], Z[1])), ((X[1], Z[1]), (X[0], Z[1])), ((X[0], Z[1]), (X[0], Z[0]))): g_tube(g, 'fine', M([(p[0] + (q[0] - p[0]) * t, 30.1, p[1] + (q[1] - p[1]) * t + LIFT) for t in np.linspace(0, 1, 12)]), 1., PALE)
    text = '天地玄黃宇宙洪荒日月盈昃辰宿列張寒來暑往秋收冬藏閏餘成歲律呂調陽雲騰致雨露結為霜金生麗水玉出崑岡劍號巨闕珠稱夜光果珍李柰'; spots = [(32.2 - 4.85 * c, 29.9, 131 - 7.6 * r + LIFT) for c in range(5) for r in range(12)]; letters(text, spots, 5.6, (.20, .155, .075), depth=.12, bold=.02)
    Q = np.array([(5.5, 148), (2.6, 154), (2.6, 162), (7, 169), (12.4, 172), (14.6, 180), (20, 186), (26, 187.5), (31.5, 184), (34.5, 177), (40, 172.5), (44.6, 167), (45.6, 159), (43, 151), (39.5, 148), (22, 147.5)], float); C = np.concatenate([Q, Q[:1]])
    def edge(u): return curve(C, u)
    put = lambda x, y, d: M(np.stack([x, 28.6 + d, y + LIFT], -1).reshape(-1, 3)).reshape(*np.shape(x), 3)
    prism(g, 'old', edge, (24, 164), 17.5, put, GREY * 1.05, lambda x, y: (0 * x, .62 + 0 * x)); t = np.linspace(0, 1, 120); E = edge(t); m = np.array((24, 165)); at = lambda P, d=28.2: M(np.stack([P[:, 0], np.full(len(P), d), P[:, 1] + LIFT], -1))
    g_tube(g, 'fine', at(m + (E - m) * .90), 1.15, PALE)
    for x, y, r, q, tail in ((9, 158, 5, 1, (16, 152)), (38.5, 160, 5, -1, (31, 153)), (16.5, 170, 4.6, 1, (22, 163)), (31.5, 172, 4.4, -1, (27, 164)), (24.2, 178.5, 4.4, 1, (24, 171))):      # clouds
        a = np.linspace(0, 3.4 * math.pi, 50); P = np.stack([x + q * np.cos(a) * r * (1 - a / 13), y + np.sin(a) * r * (1 - a / 13)], -1)[::-1]; P = np.concatenate([P, [(P[-1] + np.array(tail)) / 2 + (0, 1.2), tail]]); g_tube(g, 'fine', at(P), .85, PALE)
    for s in (0, 3.4): g_tube(g, 'fine', at(np.array([(14 + s, 151.5), (21 + s * .4, 160 - s * .6), (24.5, 163.5 - s), (28 - s * .4, 160 - s * .6), (34.5 - s, 151.5)])), .8, PALE)


def snake():                                                    # the turtle with the snake that carries a drum
    foot(4, 93); block((0, 33.5), (0, 47.5), (0, 3.6), EARTH, mat='mossy'); block((1.6, 31.9), (1.6, 45.9), (3.6, 12), BLUE * .75, lambda x, y: carved(30 if x.max() < 35 else 44, 8.4, 5 if x.max() < 35 else 7)(x, y)); block((.2, 33.3), (.2, 47.3), (12, 17), EARTH, mat='mossy')
    turtle((16.8, 27.5), 17, .68, BROWN * .80, BROWN * .85, .82); c = M((16.8, 26.5, LIFT))[0]; U = np.array((0, 0, 1.)); X, Y = np.eye(3)[:2]
    scale = lambda n, m: lambda u, v, P: (lambda a, b: (.35 * np.clip(1.1 - np.hypot(a - .5, b - .4) * 1.9, 0, 1), .55 + .6 * np.clip(1.15 - np.hypot(a - .5, b - .4) * 1.7, 0, 1)))((u * n + .5 * (np.floor(v * m) % 2)) % 1, (v * m) % 1)
    t = np.linspace(0, 1, 60); a = math.radians(200) + t * TAU * 3.1; r = 18.5 - 8.5 * t; P = np.stack([c[0] + np.cos(a) * r, c[1] + np.sin(a) * r, c[2] + 36.5 + 21 * t], -1); rope(g, 'fine', P, 4.6 - .9 * t, BLUE * 1.25, scale(9, 130), (110, 1000))
    skin(g, 'fine', [(c + U * z, X * q, Y * q) for z, q in ((32, 17), (45, 13), (60, 8.5))], BLUE * .5, None, (60, 30))
    h = c + (-17.5, -10, 0); rope(g, 'fine', [c + (-13, 6, 52), c + (-17, 0, 50), c + (-19, -6, 50), c + (-21, -9, 54)], (3.2, 3.1, 2.8, 2.6), BLUE * 1.25, scale(8, 14), (70, 160))      # the neck and the head of the snake
    q = c + (-22, -10, 57); d = np.array((-.75, -.35, .55)); d /= np.linalg.norm(d); s = np.cross(d, U); s /= np.linalg.norm(s); u = np.cross(s, d); clay(g, 'fine', [(q - d * 1.5, (3.8, 3.2, 2.8), (d, s, u)), (q + d * 3.4 + u * .7, (3.4, 2.3, 1.3), (d, s, u)), (q + d * 2.6 - u * 2.2, (3.2, 1.9, 1.), (d, s, u))] + [(q + d * .8 + s * e * 2.4 + u * 1.6, .9) for e in (-1, 1)], BLUE * 1.7, .3)
    rope(g, 'fine', [c + (9, -9, 45), c + (17, -7, 42), c + (20.5, -1, 47), c + (18.5, 3, 54), c + (20, 3, 59)], (3., 2.6, 2.1, 1.5, .5), BLUE * 1.25, scale(7, 16), (60, 160))      # the tail
    def wall(u, v, P): return .5 * smooth(np.abs(v - .5), .30, .36), .6 + .4 * smooth(np.abs(v - .5), .30, .36)
    skin(g, 'fine', [(c + U * z, X * q, Y * q) for z, q in ((56, 9.6), (59, 11.2), (66, 12), (74, 12), (77, 11))], BLUE * 1.15, wall, (160, 90)); studs = []
    for z, q, n in ((67, 12.1, 21), (70.4, 12.2, 21), (73.8, 12.1, 21), (76.8, 10.9, 18)): studs += [c + U * z + X * q * math.cos(x) + Y * q * math.sin(x) for x in np.linspace(0, TAU, n, endpoint=False) + z]
    for p in studs: V = M((0, 0, 0)); f, y = np.meshgrid(np.linspace(.05, math.pi - .05, 7), np.linspace(0, TAU, 10, endpoint=False), indexing='ij'); n = np.stack([np.sin(f) * np.cos(y), np.sin(f) * np.sin(y), np.cos(f)], -1).reshape(-1, 3) * 1.45; g.add('fine', p + n, [(i * 10 + j, (i + 1) * 10 + j, (i + 1) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10) for i in range(6) for j in range(10)], PALE * .75, True, True)
    clay(g, 'fine', [(c + U * 82, 6.4)], PALE * .85, .35); g_tube(g, 'fine', [c + U * 77.6 + X * 6.6 * math.cos(x) + Y * 6.6 * math.sin(x) for x in np.linspace(0, TAU, 40)], 1.1, BLUE * 1.5)


def arch(w, spring, top, side, D, at0, col=EARTH, front=None, broken=False, mat='mossy', z0=0):
    """A flat stone with a round top. side: 'b' looks down-left, 'a' looks down-right. at0: where its lower left corner stands (a, b)."""
    def edge(u):
        s = np.clip((u * 4) % 4, 0, 4); x = np.select([s < 1, s < 2.6, s < 3.4], [0 * s, (1 - np.cos((s - 1) / 1.6 * math.pi)) / 2 * w, w + 0 * s], w * (1 - (s - 3.4) / .6)); a = np.abs(2 * x / w - 1); y = np.select([s < 1, s < 2.6, s < 3.4], [s * spring, spring + (top - spring) * np.clip(1 - a ** 2.4, 0, 1) ** .55, spring * (3.4 - s) / .8], 0 * s)
        if broken: y = np.where((x > w * .72) & (y > spring * .93), y - 1.6 * (x / w - .72) / .28, y)
        return np.stack([x, y], -1)
    put = (lambda x, y, d: M(np.stack([at0[0] + x, at0[1] + d, y + z0 + LIFT], -1).reshape(-1, 3)).reshape(*np.shape(x), 3)) if side == 'b' else (lambda x, y, d: M(np.stack([at0[0] - d, at0[1] + x, y + z0 + LIFT], -1).reshape(-1, 3)).reshape(*np.shape(x), 3))
    prism(g, mat, edge, (w / 2, spring * .55), D, put, col, front, seed=int(w))


def road():                                                     # the road tablet on its base, full of small writing
    foot(5, 75.5); block((0, 35), (0, 16), (0, 11.5), EARTH, lambda x, y: carved(35 if x.max() > 20 else 16, 11.5, 6 if x.max() > 20 else 3)(x, y), 1.4, 'mossy')
    block((3, 32), (4.4, 12), (11.5, 15.5), EARTH * .95, None, 1.2, 'mossy'); arch(24, 57, 67, 'b', 7, (5.6, 4.9), EARTH * .95, lambda x, y: (.7 * (1 - smooth(np.minimum(np.minimum(x, 24 - x), y), 1.6, 2.4)), .8 + .35 * (1 - smooth(np.minimum(x, 24 - x), 1.6, 2.4))), z0=13)
    for a in (2.8, 28.6): B = [(M((a + 1.8, 8 + 0 * t, 15.5 + 7 * t + LIFT))[0], (3.4 - 1.5 * t)) for t in np.linspace(0, 1, 5)]; clay(g, 'mossy', B, EARTH, .4)      # the two feet beside it
    text = '南無阿彌陀佛行人至此下馬大宋紹興十年岳家軍過此地'; letters(text, [(26.6 - 4.6 * c, 4.2, 67 - 6.4 * r + LIFT) for c in range(5) for r in range(8)][:len(text) + 14], 4.9, (.050, .043, .034), depth=.2, bold=.06); letters(text[::-1], [(26.6 - 4.6 * c, 4.2, 67 - 6.4 * r + LIFT) for c in range(5) for r in range(8)][24:], 4.9, (.050, .043, .034), depth=.2, bold=.06)


def small(left):                                                # a boundary stone with two red characters
    RED = (.21, .024, .018)
    if left: foot(4, 36); arch(16, 21, 29, 'a', 5.4, (5.2, 0)); letters('山界', [(5.55, 8.4, 19.5 + LIFT), (5.55, 8.4, 10.5 + LIFT)], 7.6, RED, 'a', .2, .06)
    else:
        foot(3, 31); arch(14.5, 22, 30, 'b', 6.6, (0, 0), broken=True); letters('入山', [(7.2, -.35, 20.5 + LIFT), (7.2, -.35, 10.5 + LIFT)], 7.6, RED, 'b', .2, .06)
        g_tube(g, 'fine', M([(9.6, .1, 25.6 + LIFT), (11, .1, 23.6 + LIFT), (12.4, .1, 23.9 + LIFT), (14.6, .1, 21.8 + LIFT), (14.7, 3, 21.4 + LIFT), (14.6, 6, 21.9 + LIFT)]), .5, (.03, .027, .02))      # the broken corner


DO = {'shi-bei-1': (tall, .75), 'shi-shi-zi-036-zuo': (snake, .7), 'lu-biao-040-you': (road, .72), 'xiao-shi-bei-041-zuo': (lambda: small(True), .7), 'xiao-shi-bei-041-you': (lambda: small(False), .7)}
make, dark = DO[RID]; make(); g.out(); setup(W, H, SAMPLES); OUT[0].mkdir(parents=True, exist_ok=True); im = tone(shot(RID, W, H, sharp=.95, grain=.015), FR, RID, .8, 1.8); im = ground_shadow(RID, W, H, im, dark, LIFT, (.17, .62) if RID == 'shi-bei-1' else (.42, .50)); OUT[0] = OUT[0].parent
x = 0
for k, f in enumerate(FR): save(RID, k, cut(im, x, 0, f[0], f[1]), *SRC['size']); x += f[0]
