"""The eight old stone statues (four officials, four warriors) that stand around Chu Tiên Trấn, as own models. No pixel of the original art is used.
From the original files come only the pose, where the parts stand on the picture, the cut into pieces, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P diao-xiang.py -- OUT_FOLDER RESOURCE_ID [samples]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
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
R = np.random.default_rng(zlib.crc32(RID.encode())); W, H = 179, max(f[1] for f in FR) + (79 if RID == 'wu-guan-02bf' else 0)
MAT.update(old=material('old', .9, .22, .22, .55, streak=.30, dirt=.85), base=material('base', .92, .28, .34, .8, streak=.25, dirt=.8)); wear(MAT['old'], .45, 1.5); [grow(MAT[k], *v) for k, v in {'old': (.45, .85), 'base': (.43, .92)}.items()]
STONE, PALE, DARK, SIDE, BREAK = np.array((.265, .270, .262)), np.array((.36, .37, .365)), np.array((.050, .048, .046)), np.array((.135, .122, .122)), np.array((.37, .325, .300))
LIFT = 60                                                       # the model stands this high, away from the brown mud that the materials have near z = 0
g, CX, GY, TOP = Batch(), 89.5, H - 45.7 + LIFT * .8660254, 53 + LIFT      # the middle of the statue, the ground at its left corner, the top of the plinth
ORG[:] = [0, GY]
at = lambda x, y, d=0.: np.array((x, -2 * GY - d, (GY + d / 2 - y) / .8660254))     # the point (x, y) of the picture, d nearer to the viewer than the middle


# ---- the plinth
def plinth(framed):
    def scrolls(x, y, w, h):                                    # clouds and curls, half worn away
        s = 0.
        for i, (cx, cy, r, q) in enumerate(((.18, .55, .30, 1), (.40, .38, .26, -1), (.62, .60, .30, 1), (.84, .42, .28, -1), (.05, .15, .2, -1), (.52, .92, .2, 1), (.97, .85, .2, 1), (.28, .95, .18, -1), (.74, .08, .18, 1))):
            dx, dy = (x / w - cx) * w / h, y / h - cy; d = np.hypot(dx, dy); s = np.maximum(s, np.clip(1.25 - d / r / .75, 0, 1) * (.5 + .5 * np.sin(d / r * 9 - q * np.arctan2(dy, dx))))
        return s
    def face(w, h):
        def f(x, y):
            n = lumps(np.stack([x, y, 0 * x], -1), 7, 3); e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); q = scrolls(x, y, w, h) * (.45 + n)
            if framed: rim = smooth(e, 4.6, 3.6) * smooth(e, .4, 1.3); inner = smooth(e, 5.4, 6.4); return 1.5 * rim + 1.7 * q * inner, .55 + .75 * rim + .75 * q * inner
            return 2. * q + 1.4 * n, .48 + .95 * q
        return f
    flat = lambda x, y: (0 * x, .9 + .2 * lumps(np.stack([x, y, 0 * x], -1), 11, 5))
    for lo, hi, z0, z1, side, col, chip in ((0, 89.5, 0, 3, flat, SIDE * .6, 3.4), (10, 79.5, 4, 10, flat, SIDE * .8, 1.6), (17.5, 72, 10, 19, flat, SIDE * .75, 1.3)):
        slab(g, 'base', (lo, hi), (lo, hi), (z0 + LIFT, z1 + LIFT), col, side, chip, R, top=PALE)
    c, r = 44.75, 25.4; slab(g, 'base', (c - r, c + r), (c - r, c + r), (19 + LIFT, TOP), SIDE, face(2 * r, 34), 1.6, R, top=PALE)


# ---- parts of a figure
class Fig:
    """s goes to the left hand of the figure, f to its front, z up from the plinth. yaw turns the front from the viewer to the left of the picture."""
    def __init__(k, yaw, lean=(0, 0)): y = math.radians(yaw); k.S, k.F, k.U, k.lean = np.array((math.cos(y), -math.sin(y), 0)), np.array((-math.sin(y), -math.cos(y), 0)), np.array((0, 0, 1.)), lean
    def __call__(k, s, f, z): return np.array((CX, -2 * GY, TOP)) + (s + k.lean[0] * z) * k.S + (f + k.lean[1] * z) * k.F + z * k.U
    def loft(k, rows, col=STONE, relief=None, n=(200, 220), pw=1., cut=None, mat='old'):      # rows: z, s, f, half width, half depth
        skin(g, mat, [(k(s, f, z), k.F * rf, k.S * rs) for z, s, f, rs, rf in rows], col, relief, n, pw, cut=cut)


def limb(P, r, col=STONE, relief=None, n=(90, 110), ref=(0, 0, 1.), cut=None): rope(g, 'old', P, r, col, relief, n, ref, cut)


def ring(C, a, b, r, col=PALE, n=60):                           # a rim around an opening
    t = np.linspace(0, TAU, n + 1); g_tube(g, 'old', [C + a * math.cos(x) + b * math.sin(x) for x in t], r, col)


def fist(c, rod, out, k=1., col=STONE):
    """A closed hand: rod is what it holds, out is the side of the fingers."""
    c = np.asarray(c, float); r = np.asarray(rod, float); r /= np.linalg.norm(r); o = np.asarray(out, float); o = o - r * (o @ r); o /= np.linalg.norm(o); t = np.cross(r, o); B = [(c - o * 1.5 * k, 3.6 * k)]
    for i in range(4):
        q = c + r * (i - 1.5) * 2.1 * k
        for x, y, s in ((2.6, -2.2, 1.35), (3.6, .2, 1.4), (2.6, 2.4, 1.3), (.4, 3.2, 1.2)): B.append((q + o * x * k + t * y * k, s * k))
    for i in range(4): B.append((c + r * (3.6 + .5 * i) * k + o * (i * .9 - .5) * k - t * (2.4 - i * .6) * k, 1.35 * k))
    clay(g, 'old', B, col, .4)


def head(k, c, helmet=None, beard=False, col=STONE, tilt=0., cut=None):
    """c is the middle of the head. The face is made of balls that grow together."""
    F, S, U = k.F * math.cos(tilt) - k.U * math.sin(tilt), k.S, k.U * math.cos(tilt) + k.F * math.sin(tilt); B = []
    def b(f, s, z, r): B.append((c + F * f + S * s + U * z, np.broadcast_to(r, 3), (F, S, U)))
    b(-.5, 0, 2.5, (10.6, 9.2, 10.8)); b(3, 0, -5.5, (7.4, 7.2, 7.2)); b(8.2, 0, 5.5, (2.2, 6, 3.5)); b(7.4, 0, -10.4, (2.8, 3.2, 2.6))
    for q in (-1, 1): b(9., q * 3.7, 1.7, (1.9, 3.4, 1.2)); b(8., q * 3.8, -1.0, (1.5, 2., 1.1)); b(7.2, q * 5, -4, (2.4, 2.4, 2.4)); b(.2, q * 9.3, -.8, (2.3, 1.2, 3.6))
    for t in np.linspace(0, 1, 6): b(9.6 + 2.2 * t, 0, 1.6 - 5.2 * t, (1.3 + .7 * t, 1.0 + .8 * t, 1.3))
    b(9.4, 0, -7.0, (1.3, 2.6, .8)); b(9.0, 0, -8.6, (1.3, 2.1, .8)); clay(g, 'old', B, col, .38, cut=cut); w = lambda f, s, z: c + F * f + S * s + U * z
    if beard:
        for q in (-1, 1):
            limb([w(10.6, q * .8, -5.6), w(10.2, q * 4, -7), w(8.4, q * 6.2, -11), w(8.6, q * 6.6, -18), w(8.8, q * 6.0, -24)], (1.1, 1.5, 1.4, 1.1, .5), PALE, None, (14, 40)); limb([w(1, q * 9.2, -3), w(3.5, q * 8.6, -9), w(5.5, q * 7.4, -16), w(7, q * 6, -24)], (.8, 1.8, 1.6, .6), PALE, None, (14, 40))
        for i in range(17): q = R.uniform(-1, 1); z = R.uniform(-46, -31) * (1 - .25 * q * q); limb([w(9.2 - abs(q) * 2, q * 4.6, -9.6), w(10.2 - abs(q), q * 5.2, -17), w(9.6, q * 4.2, -27), w(8.8, q * 1.6 + R.normal(0, .7), z)], (1.5, 1.9, 1.5, .4), PALE * R.uniform(.72, 1.1), None, (12, 40))
    return w


def stump(k, z, s=0., f=0., r=(7.5, 6.5), slope=(0, 0)):        # what is left of the neck
    skin(g, 'old', [(k(s, f, z - 9), k.F * r[1] * 1.25, k.S * r[0] * 1.35), (k(s, f, z - 3), k.F * r[1], k.S * r[0]), (k(s, f, z + 5), k.F * r[1], k.S * r[0])], BREAK, None, (70, 60), cut=(k(s, f, z), k.U + k.S * slope[0] + k.F * slope[1], 1.3, BREAK))


# ---- the official: a long robe, wide sleeves, hands joined in front
def official(yaw, hat, tablet=False, broken=False):
    k = Fig(yaw); hem = lambda v: smooth(v, .055, .035)
    def robe(u, v, P):                                          # straight folds that open toward the foot
        a = u * TAU; low = np.clip(1 - v / .60, 0, 1); n = lumps(P, 13, 7) - .5; m = lumps(P * (1, 1, 2.2), 5, 9) - .5; f = np.sin(a * 9 + 5 * n + 1.) * .5 + np.sin(a * 15 - 4 * n) * .35; cx = np.abs(np.where(a > math.pi, a - TAU, a)); strip = smooth(np.abs(cx - .26), .05, .02) * (v < .56)
        h = 1.5 * low ** .7 * f + 1.7 * n + 1.5 * m - 1.3 * strip + 1.3 * hem(v) - .9 * smooth(np.abs(v - .062), .010, .004); return h, np.clip(1 + .30 * f * low + .9 * m, .4, 1.5) * (1 - .55 * strip) * (1 - .5 * smooth(np.abs(v - .062), .012, .005))
    k.loft([(0, 0, 0, 28, 24.5), (12, 0, 0, 27, 23.5), (40, 0, 0, 25, 21), (70, 0, 0, 22.5, 18), (96, 0, 0, 20, 15.5), (118, 0, 0, 21.5, 15.5), (136, 0, -1, 21.5, 14), (147, 0, -1.5, 16.5, 11.5), (154, 0, -1, 9.5, 8.5), (160, 0, 0, 7.4, 7)], relief=robe, n=(320, 420))
    for z, r in ((92, 1.5), (97, 1.1), (103, 1.6)): ring(k(0, 0, z), k.F * 17., k.S * 21.6, r)
    for i in range(10): a = math.pi * (.62 + .76 * i / 9); q = k(21.8 * math.sin(a), 17.2 * math.cos(a), 97.5); clay(g, 'old', [(q, (2.2, 2.2, 2.6), (k.F, k.S, k.U))], PALE, .5)      # plates of the belt at the back
    for q in (-1, 1): limb([k(q * 7.8, -2, 158), k(q * 7.6, 7, 153), k(q * 3.5, 13.4, 143), k(-q * 1.5, 15.8, 128), k(-q * 3, 16.6, 112)], ((1.2, 2.2), (1.3, 2.4), (1.2, 2.6), (1.1, 2.6), (1., 2.4)), PALE, None, (20, 60), ref=k.S)
    if yaw < 90:
        for q in (-1, 1): clay(g, 'old', [(k(q * 10, 25 + i, 2.5 + .7 * i), (3.6, 4.6, 2.6 + .5 * i), (k.F, k.S, k.U)) for i in range(5)], STONE * .8, .5)
    for q in (-1, 1):                                           # the sleeves hang down like bags
        K = [((q * 13, -1, 141), (9, 9)), ((q * 21, -1.5, 132), (9.5, 14)), ((q * 26.5, 0, 116), (9.4, 23)), ((q * 27.5, 6, 101), (8.5, 31)), ((q * 22.5, 14, 93), (7.5, 35)), ((q * 17, 20, 91), (6.5, 36)), ((q * 11, 25, 91), (5.5, 36))]; P = [k(*c) for c, _ in K]; T = np.gradient(np.array(P) * (1, 1, 0), axis=0); L = []
        for (c, (t, h)), p, d in zip(K, P, T): d = d / np.linalg.norm(d); a = np.cross(d, k.U); L.append((p, a * t * q, k.U * h))
        def fold(u, v, X, q=q): n = lumps(X, 10, 21) - .5; m = lumps(X * (1, 1, 1.8), 4.5, 23) - .5; w = np.sin(v * 24 + 5 * np.sin(u * TAU) + 7 * n); s = np.clip(v * 3 - .3, 0, 1) * np.clip((1.05 - v) * 5, 0, 1); return (.95 * w + 2. * n) * s + 1.3 * m, np.clip(1 + .22 * w * s + .8 * m, .45, 1.45)
        skin(g, 'old', L, STONE, fold, (240, 240), cap=(True, False)); p, a, b = L[-1]; back = L[-2][0] - p; back /= np.linalg.norm(back)
        skin(g, 'old', [(p, a, b), (p + back * 3, a * .7, b * .92), (p + back * 5.5, a * .5, b * .8)], STONE * .6, None, (60, 20), cap=(False, True)); ring(p, a, b, 1.7, PALE)
    m = k(0, 29, 118); stick = k.U * .97 + k.F * .1
    if tablet: skin(g, 'old', [(m - stick * 8, k.F * 1.2, k.S * 3.1), (m + stick * 10, k.F * 1.2, k.S * 3.4), (m + stick * 34, k.F * 1.1, k.S * 3.9)], PALE, None, (60, 60), pw=.35)
    for q in (-1, 1): limb([k(q * 11, 23, 114), k(q * 3.4, 28.5, 117)], (3.6, 3.2), STONE, None, (24, 16)); fist(m + k.S * q * 1.2 - k.U * (q * 2.5 if tablet else q * 1.6), stick if tablet else k.S * .4 + k.U, k.F + k.S * q * .7, .95)
    if not broken: limb([k(0, -.5, 150), k(0, .5, 159), k(0, 2, 169)], (8, 7.6, 7.6))      # the neck
    c = k(0, 3, 172); ax = lambda f, s, z: c + k.F * f + k.S * s + k.U * z
    if broken:                                                  # the head is gone
        stump(k, 160, 0, 1, (8.4, 8), (.30, -.25)); ring(k(0, -.5, 157), k.F * 9.6, k.S * 10.4, 1.5); return
    head(k, c, beard=hat == 'bun')
    if hat == 'bun':
        clay(g, 'old', [(ax(-2.6 - i * .2, 0, 5 + i * .8), (10.2 - i * .7, 9.9 - i * .6, 8.4), (k.F, k.S, k.U)) for i in range(4)], STONE * .8, .5); limb([ax(-1, 0, 13), ax(-1, 0, 16), ax(-1.5, 0, 20.5), ax(-2, 0, 23)], (3.4, 3., 4.6, 1.6), STONE, lambda u, v, P: (.5 * np.sin(u * TAU * 7), 1 + .25 * np.sin(u * TAU * 7)), (70, 40), ref=k.F)
        limb([ax(3.5, 11, 18.5), ax(-6, -11, 17.4)], (.75, .75), PALE, None, (10, 8)); ring(ax(-1, 0, 13.6), k.F * 4., k.S * 4., .9)
    else:                                                       # the black gauze cap: a low front, two lobes behind
        skin(g, 'old', [(ax(-.8, 0, .2), k.F * 11.3, k.S * 10.4), (ax(-.8, 0, 6), k.F * 11.7, k.S * 10.8), (ax(-1.4, 0, 11.5), k.F * 11, k.S * 10.2), (ax(-2, 0, 14.5), k.F * 8, k.S * 7.6), (ax(-2, 0, 15.6), k.F * 3, k.S * 3)], STONE, lambda u, v, P: (.6 * (lumps(P, 5, 31) - .5), .8 + .4 * lumps(P, 5, 31)), (120, 80)); ring(ax(-.8, 0, .8), k.F * 11.6, k.S * 10.7, 1.1)
        clay(g, 'old', [(ax(-6 - .3 * i, q * (3.6 + .2 * i), 13 + 1.1 * i), (5., 4.2, 4.6), (k.F, k.S, k.U)) for q in (-1, 1) for i in range(3)], STONE, .5)
        if hat == 'wings': limb([ax(-11, 31, 1), ax(-11.5, 0, 1.6), ax(-11, -31, 1)], ((.8, 1.5), (1., 1.7), (.8, 1.5)), DARK * 1.6, None, (24, 30))
        else: skin(g, 'old', [(ax(-4, 0, -17), k.F * 13, k.S * 14.5), (ax(-2.4, 0, -11), k.F * 11, k.S * 11.6), (ax(-1, 0, 1.5), k.F * 11, k.S * 10.2)], STONE * .92, cloth(9, .9, 33), (150, 70), arc=(.20, .80), cap=(False, False))      # a cloth hangs from the cap over the neck


# ---- parts of the warriors
def plates(nu, nv, h=1.1, g_=.10, shift=False, seed=1):         # small plates tied in rows; each row lies on the one below
    def f(u, v, P):
        y = v * nv; x = u * nu + (.5 * (np.floor(y) % 2) if shift else 0); a, b = x % 1, y % 1; e = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b) * .8); s = smooth(e, .02, g_ + .05); r = np.modf(np.sin(np.floor(x) % nu * 12.9 + np.floor(y) * 78.2 + seed) * 43758.5)[0]; n = lumps(P, 6, seed) - .5
        return h * (s - .5) + .7 * h * (.5 - b) + 1. * n, (.28 + .85 * s) * (1 + .22 * r) * (1 + .5 * n)
    return f


def cloth(n, h=1.2, seed=3, stretch=(1, 1, 2)): return lambda u, v, P: ((lambda w, m: (h * w + 1.6 * m, np.clip(1 + .25 * w + .8 * m, .4, 1.5)))(np.sin(u * TAU * n + 7 * (lumps(P, 9, seed) - .5)), lumps(P * stretch, 4.5, seed + 1) - .5))
def bands(n, h=.9, seed=5): return lambda u, v, P: (h * np.abs(np.sin(v * n * math.pi)) ** .5 - .5 * h + .8 * (lumps(P, 5, seed) - .5), .45 + .7 * np.abs(np.sin(v * n * math.pi)) ** .5)


def leg(k, hip, knee, foot, toe, puff=11.5, shin='bands'):
    """hip, knee and foot are (s, f, z); toe turns the foot out, in degrees."""
    h, n, a = k(*hip), k(*knee), k(*foot); w = lambda t: h * (1 - t) + n * t
    limb([w(0), w(.5), n * .85 + w(.8) * .15, n * .8 + a * .2, n * .68 + a * .32], (puff * .95, puff * 1.05, puff * 1.08, puff * .92, 6.6), STONE, cloth(8, .9), (130, 120), ref=k.F)
    q = n * .68 + a * .32; ring(q, k.F * 6.9, k.S * 6.9, 1.3); d = math.radians(toe); F = k.F * math.cos(d) + k.S * math.sin(d); S = np.cross(k.U, F)
    limb([q, (q * .6 + a * .4), q * .2 + a * .8, a + k.U * 2], (6.6, 6.9, 5.4, 5.8), STONE * .82, bands(8) if shin == 'bands' else plates(7, 6, .8), (110, 130), ref=k.F)
    clay(g, 'old', [(a + F * x + k.U * z, r, (F, S, k.U)) for x, z, r in ((-2, 3.5, (6, 5.2, 4.2)), (3, 4.4, (6, 5.2, 4.8)), (8, 3.4, (6, 5.4, 3.8)), (12.5, 2.8, (5, 5, 3.2)), (15.5, 3.2, (3, 3.8, 2.8)))] + [(a + F * x + k.U * .6, (6, 5.6, 1.4), (F, S, k.U)) for x in (-2, 3, 8, 12)], STONE * .95, .45)


def torso(k, skirt=(104, 76), wide=1., chest=True, hem=True):
    r = plates(26, 5.6, 1.2); k.loft([(100, 0, 0, 17 * wide, 13.5), (112, 0, .5, 18 * wide, 14.5), (128, 0, 1, 20.5 * wide, 15), (140, 0, 0, 20 * wide, 13), (148, 0, -1, 15, 10.5), (153, 0, -1, 9, 8)], relief=r, n=(320, 300))
    z0, z1 = skirt; k.loft([(z1, 0, 0, 25.5 * wide, 20.5), ((z0 + z1) / 2, 0, 0, 23 * wide, 18.5), (z0, 0, 0, 18.5 * wide, 15)], relief=plates(24, max(2, round((z0 - z1) / 9)), 1.2, seed=4), n=(320, 160))
    if hem: ring(k(0, 0, z1), k.F * 20.6, k.S * 25.6 * wide, 1.5)
    for z, q in ((101, 1.7), (105, 1.5)): ring(k(0, 0, z), k.F * 15.4, k.S * 19. * wide, q)


def pauldron(k, a, b, r=(9, 13.5), n=(11, 4)):                  # a hood of plates over the shoulder
    a, b = np.asarray(a, float), np.asarray(b, float); limb([a + (a - b) * .46, a + (a - b) * .32, a, a * .6 + b * .4, b], ((.8, .8), (r[0] * .62, r[0] * .62), (r[0], r[0]), (r[0] * 1.12, r[0] * 1.12), (r[1], r[1])), STONE, plates(*n, 1.1, seed=8), (170, 130), ref=k.F)
    d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, k.F); x /= np.linalg.norm(x); ring(b, x * r[1], np.cross(d, x) * r[1], 1.35)


def scarf(k, z=150, r=(12, 10.5)):
    for i in range(3): n = 50; t = np.linspace(0, TAU, n); P = [k(r[0] * (1.12 - .14 * i) * math.sin(x), r[1] * (1.12 - .14 * i) * math.cos(x) + 1, z + 3.1 * i + 1.4 * math.sin(3 * x + i * 2)) for x in t]; g_tube(g, 'old', P, 2.9 + .4 * np.sin(t * 7 + i), STONE * (1.05 - .1 * i))


def swordsman(yaw, broken):
    k = Fig(yaw); hand, tip = k(-13, 30, 122), k(-5, 28, 0); d = (hand - tip) / np.linalg.norm(hand - tip)
    leg(k, (-10, 0, 74), (-12, 5, 46), (-12, 2, 0), -48, shin='plates'); leg(k, (11, 0, 74), (13, 6, 46), (14, 7, 0), 14, shin='plates'); torso(k, (104, 76))
    def wrap(u, v, P):                                          # a hide tied around the hips, open in front: cloth behind, fur at the left hip
        n = lumps(P, 9, 41) - .5; m = lumps(P * (1.6, 1.6, .9), 2.6, 43) - .5; fur = smooth(np.cos(u * TAU - 3.2), .45, .75); w = np.sin(u * TAU * 7 + 6 * n) * (1 - v); return 1.1 * w * (1 - fur) + 2. * n + (4.2 * m + .8) * fur, np.clip(1 + .25 * w * (1 - fur) + (.7 + 1.6 * fur) * m - .15 * fur, .3, 1.5)
    n = 200; K = [(k(0, 0, z), k.F * rf, k.S * rs) for z, rs, rf in ((58, 28.5, 23.5), (69, 27.5, 22.5), (81, 25, 20), (93, 20.5, 16.5))]
    def hang(P, u, v): e = (1 - v) ** 2; P = P.copy(); P[..., 2] += (1 - v) * 24 * np.exp(-((((u + .5) % 1 - .5) + .05) / .06) ** 2) + e * (3.6 * np.sin(u * TAU * 11) * np.sin(u * TAU * 3 + 1) + 9 * np.cos(u * TAU + .2) - 2 + 3. * (lumps(P * (1, 1, 0), 2.5, 47) - .5) * 2); return P
    skin(g, 'old', K, STONE, wrap, (420, 200), arc=(-.075, .93), cap=(False, False), move=hang); limb([k(8, 17.5, 92), k(4, 20, 78), k(1, 22, 62), k(0, 23.5, 50)], ((1.2, 5), (1.3, 6), (1.2, 6.5), (.8, 5)), STONE, cloth(3), (50, 80), ref=k.S)
    for q, sh, el in ((-1, (-21, -1, 142), (-31, 8, 126)), (1, (21, -1, 142), (32, 10, 114))):
        a, b = k(*sh), k(*el); w = hand + d * (2 + 2.5 * q) - k.F * 5 + k.S * q * 3; limb([a - (b - a) * .15, a * .6 + b * .4, b, b * .65 + w * .35, b * .2 + w * .8], (8, 8.2, 7.6, 6.6, 5), STONE, cloth(5, .8), (100, 110), ref=k.F); limb([b * .55 + w * .45, b * .2 + w * .8, w], (6.6, 5.6, 4.6), STONE * .8, bands(6, .8), (80, 60), ref=k.F)
        c = b * .45 + w * .55; e = (w - b) / np.linalg.norm(w - b); x = np.cross(e, k.F); x /= np.linalg.norm(x); ring(c, x * 6.8, np.cross(e, x) * 6.8, 1.4); pauldron(k, a + k.U * 1.2, a * .5 + b * .5, (8.8, 10.8), (9, 3))
    fist(hand + d * 5.6, d + k.F * .5, k.F - k.S * .3, 1.); fist(hand + d * 2, d + k.F * .5, k.F + k.S * .4, 1.05)
    limb([tip, tip + d * 9, tip + d * 9.1], (3.9, 3.9, 3.0), PALE * .9, None, (30, 12)); limb([tip + d * 9, tip + d * 55, tip + d * 103], ((2.4, 3.), (2.5, 3.1), (2.6, 3.2)), STONE * .75, lambda u, v, P: (-.7 * smooth(np.abs(v * 5 % 1 - .5), .06, .03), 1 - .6 * smooth(np.abs(v * 5 % 1 - .5), .07, .03)), (40, 150), ref=k.F)
    m = tip + d * 101; e = k.S * .85 - k.F * .5; limb([m + e * 12 + d * 4.5, m + e * 9 + d * .5, m + e * 4, m, m - e * 4, m - e * 9 + d * .5, m - e * 12 + d * 4.5], ((1., 2), (1.3, 2.4), (1.4, 2.4), (2.6, 3), (1.4, 2.4), (1.3, 2.4), (1., 2)), PALE, None, (30, 60), ref=k.F); limb([m, hand + d * 9], (1.9, 2.1), STONE * .8, bands(9, .5), (30, 60)); clay(g, 'old', [(hand + d * 10, 3.)], PALE, .4)
    scarf(k); limb([k(-3, 16, 151), k(-6, 18.4, 140), k(-8, 18.4, 128), k(-7, 17.6, 114)], ((1, 3.4), (1.2, 4), (1.2, 4.4), (.7, 4)), PALE, None, (30, 60), ref=k.S); limb([k(-1, 16, 150), k(0, 18.2, 138), k(1, 18, 124)], ((1, 3), (1.1, 3.4), (.7, 3.6)), PALE * .85, None, (30, 60), ref=k.S)
    if broken: stump(k, 160, 0, 0, (7.6, 7), (.12, -.10)); return
    c = k(0, 2, 170); w = head(k, c); bowl = lambda u, v, P: ((.7 * smooth(np.abs(u * 6 % 1 - .5), .07, .03) + 1.1 * smooth(v, .16, .10)), 1 + .3 * smooth(v, .16, .10) - .35 * smooth(np.abs(v - .18), .03, .01))
    skin(g, 'old', [(w(-.6, 0, 3.4), k.F * 11.8, k.S * 10.6), (w(-.8, 0, 8), k.F * 11.8, k.S * 10.6), (w(-1, 0, 13), k.F * 9.4, k.S * 8.5), (w(-1, 0, 16.4), k.F * 5, k.S * 4.6), (w(-1, 0, 18), k.F * 2, k.S * 2)], STONE, bowl, (150, 90)); limb([w(-1, 0, 16), w(-1, 0, 20), w(-1.4, 0, 29)], (2.6, 1.7, .3), PALE, None, (24, 24), ref=k.F)
    skin(g, 'old', [(w(-1.4, 0, -13), k.F * 13.6, k.S * 13.4), (w(-1, 0, -4), k.F * 12, k.S * 11.6), (w(-.6, 0, 4), k.F * 11.6, k.S * 10.5)], STONE * .9, plates(18, 3, 1., seed=12), (200, 90), arc=(.17, .83), cap=(False, False)); limb([w(11.8, 0, 9), w(12.6, 0, 5), w(11.8, 0, 1)], ((.8, 1.6), (.9, 2), (.6, .8)), PALE, None, (16, 20), ref=k.S)


def halberd():
    k = Fig(-42, (.02, .02)); hip = at(74, 144, 20); hand = at(151, 116, -6); top, foot = at(157, 70, -8), at(129, 236, 0); d = (top - foot) / np.linalg.norm(top - foot)
    leg(k, (-10, 0, 72), (-12, 3, 42), (-14, -4, 0), -40, 12.5); leg(k, (10, 0, 72), (10, 8, 42), (8, 8, 0), 8, 12.5, 'plates')
    k.loft([(98, 0, 0, 18.5, 15.5), (108, 0, 2, 20, 18), (122, 0, 3, 22, 19), (138, 0, 2, 23, 17.5), (149, 0, 0, 20.5, 14), (157, 0, -1, 16, 12), (165, 0, -1, 13, 10)], relief=lambda u, v, P: (lambda a, b: (a[0] * .7 + 2. * (lumps(P, 11, 51) - .5), a[1] * (.8 + .4 * lumps(P, 6, 53))))(plates(22, 7, .8, .08, True, 7)(u, v, P), 0), n=(300, 300), cut=(k(0, 2, 153), k.U + k.F * .25 - k.S * .10, 2.8, BREAK))
    t = np.linspace(-1.9, 1.9, 40); g_tube(g, 'old', [k(24. * math.sin(x), 21. * math.cos(x) + 1, 116 - 9 * math.cos(x) + 9 * (abs(x) / 1.9) ** 3 + 1.2 * math.sin(4 * x)) for x in t], 1.6, PALE)      # the edge of the breast plate
    for z, q in ((94, 2.), (98.5, 2.2), (103, 1.8)): ring(k(0, 0, z), k.F * 17.2, k.S * 20.4, q, STONE)
    clay(g, 'old', [(k(0, 18, 98), (2.4, 6, 5.2), (k.F, k.S, k.U)), (k(0, 20, 98), (1.6, 3, 2.8), (k.F, k.S, k.U))], PALE, .4)
    k.loft([(44, 0, 0, 25, 21.5), (60, 0, 0, 26, 22), (78, 0, 0, 23.5, 19.5), (94, 0, 0, 19.5, 16.5)], relief=plates(30, 7, 1.3, .16, True, 6), n=(340, 260)); ring(k(0, 0, 44), k.F * 21.8, k.S * 25.4, 1.5)
    skin(g, 'old', [(k(0, 0, z), k.F * rf, k.S * rs) for z, rs, rf in ((64, 28, 24), (78, 26, 22), (94, 20.5, 17.5))], STONE, cloth(6, 1.1, 14), (260, 130), arc=(.02, .60), cap=(False, False), move=lambda P, u, v: P + (1 - v)[..., None] ** 2 * np.array((0, 0, 1)) * (5 * np.sin(u * 19))[..., None])
    K = [at(80, 146, 22), at(75, 160, 26), at(69, 178, 27), at(64, 189, 26)]; limb(K, ((7, 1.6), (10, 1.6), (12, 1.5), (12.5, 1)), STONE, cloth(3, 1., 16, (2, 2, .6)), (110, 110), ref=(0, 1, 0)); limb([at(72, 178, 28.6), at(70, 160, 28.6), at(75, 150, 26), at(81, 153, 25), at(83, 166, 25)], (1, 1.2, 1.3, 1.2, .8), PALE, None, (16, 50))      # a cloth tucked in the belt
    a, b = at(68, 113, 13), at(49, 121, 21); w = hip; limb([a, a * .5 + b * .5, b * .93 + w * .07, b * .6 + w * .4], (9, 9, 8.6, 6.8), STONE, cloth(5, .8), (100, 100), ref=k.F); limb([b * .7 + w * .3, w * .9 + b * .1], (6.8, 5), STONE * .85, plates(8, 5, .8), (80, 70), ref=k.F); fist(w, k.F * .4 + k.U * .5, k.S, 1.); limb([a + (4, 0, 9), a + (1, 0, 6), a + (-1, 0, 1), a * .5 + b * .5, a * .22 + b * .78], (1, 6.5, 9.8, 10.4, 10.8), STONE, plates(12, 3, 1., seed=8), (150, 100), ref=k.F)
    a, b = at(103, 112, -10), at(126, 134, -4); w = hand - (hand - b) * .12; limb([a, a * .5 + b * .5, b, b * .6 + w * .4], (9.5, 9.5, 8, 6.4), STONE, cloth(5, .8, 9), (100, 100), ref=k.F)
    c = at(121, 129, -6); limb([a * .9 + c * .1, a * .5 + c * .5, c + (c - a) * .08], (9, 10, 10.6), STONE, plates(12, 3, 1., seed=9), (150, 100), ref=k.F); e = (c - a) / np.linalg.norm(c - a); x = np.cross(e, k.F); x /= np.linalg.norm(x); ring(c + (c - a) * .08, x * 10.7, np.cross(e, x) * 10.7, 1.3)
    limb([b * .75 + w * .25, b * .1 + w * .9], (6.6, 4.8), STONE * .85, bands(6, .8), (80, 70), ref=k.F); fist(hand, d, at(153, 118, 10) - at(150, 118, -6), 1.05); stump(k, 158, -1, -3, (8.5, 7.5), (-.10, .2))
    limb([foot, foot + d * 5, foot + d * 11], (.6, 2.2, 2.7), PALE, None, (20, 20)); limb([foot + d * 10, foot + d * 16, foot + d * 22], (3.5, 4, 3), STONE, bands(3, .6), (30, 40)); limb([foot + d * 20, top], (2.35, 2.35), STONE * .85, lambda u, v, P: (-.6 * smooth(np.abs(v * 14 % 1 - .5), .10, .04), 1 - .55 * smooth(np.abs(v * 14 % 1 - .5), .12, .05)), (24, 300))
    j = at(158, 66, -8); limb([j - d * 5, j - d * 1, j + d * 3], (3.4, 4.2, 3), PALE, bands(2, .6), (30, 30)); limb([at(147, 69, -8), at(151, 65.5, -8), j, at(166, 66, -8), at(170, 61, -8)], ((.8, 1.2), (1.2, 2.2), (1.6, 3), (1.2, 2.2), (.8, 1)), PALE, None, (24, 50), ref=(0, 1, 0))
    blade([(157, 65), (155, 58), (152.5, 51), (149, 45.5), (153, 46), (155.5, 44.5), (154.5, 39), (150, 34), (154, 35), (157, 32.5), (156, 27.5), (152.5, 22.5), (157, 24), (160.5, 20.5), (163, 13), (162.5, 1.5), (166, 4), (169.5, 9), (173, 20), (174.2, 33), (172, 47), (167, 58), (163.5, 65)], -8, 1.9, (.16, .5))


def blade(Q, d, thick, line):                                   # a flat blade: thin edge, thicker middle
    from mathutils.geometry import tessellate_polygon
    Q = np.array(Q, float); m = Q.mean(0); n = len(Q); rim = [at(x, y, d) for x, y in Q]; ins = [at(*(q + (m - q) / np.linalg.norm(m - q) * min(3., .4 * np.linalg.norm(m - q))), d) for q in Q]; f = np.array((0, -thick, 0)); V = rim + [p + f for p in ins] + [p - f for p in ins]; T = [tuple(t) for t in tessellate_polygon([[Vector(p) for p in ins]])]
    for s in (n, 2 * n): g.add('old', V, [(i, (i + 1) % n, s + (i + 1) % n, s + i) for i in range(n)], PALE * 1.1, False, True); g.add('old', V, [tuple(s + i for i in t) for t in T], STONE * .34, False, True)


def spearman():
    k = Fig(-28); top, foot = at(99, 2, 34), at(87, 221, 34); d = (top - foot) / np.linalg.norm(top - foot); on = lambda y: foot + (top - foot) * (221 - y) / 219.
    leg(k, (-10, 0, 74), (-13, 5, 46), (-15, 4, 0), 0, 11); leg(k, (10, 0, 74), (12, 3, 46), (13, -3, 0), 26, 11); torso(k, (104, 60), 1.02)
    k.loft([(58, 0, 0, 27.5, 22.4), (61, 0, 0, 27.3, 22.2), (64, 0, 0, 26.4, 21.4)], PALE, None, (120, 20)); skin(g, 'old', [(k(0, 0, z), k.F * rf, k.S * rs) for z, rs, rf in ((46, 27, 23.5), (70, 26.5, 22.6), (100, 19.6, 16.8))], STONE, plates(44, 7, 1.1, seed=14), (420, 240), arc=(-.085, .085), cap=(False, False))      # the front flap
    a, b, w = k(-21, 0, 141), at(64, 114, 14), on(121) - (1.5, 3, 0); limb([a, a * .5 + b * .5, b, b * .6 + w * .4], (8, 8, 7, 6), STONE, cloth(5, .8), (100, 100), ref=k.F); limb([b * .7 + w * .3, b * .1 + w * .9], (6.6, 4.6), STONE * .95, bands(5, .7), (80, 70), ref=k.F); fist(on(121), d, (.4, -1, 0), 1.05); pauldron(k, a + k.U * 2, a * .30 + b * .70 + (-3, 0, 0), (10, 13), (11, 4))
    a, b, w = k(21, -1, 141), at(116, 95, -6), at(126, 118, 14); limb([a, a * .5 + b * .5, b, b * .6 + w * .4, w], (8, 7.6, 6.4, 5.4, 4.2), STONE, cloth(5, .8, 19), (100, 120), ref=k.F); fist(w, (.5, .8, 0), (.3, -1, -.6), 1.05); pauldron(k, a + k.U * 2, a * .42 + b * .58 + (2, 0, 0), (9.5, 13), (10, 3))
    limb([k(-9, 3, 156), k(-9.4, 11, 150), k(-4, 16.5, 136), k(5, 17.8, 122), k(12, 16.5, 112)], (1., 1.3, 1.4, 1.3, 1.3), PALE, None, (16, 60)); clay(g, 'old', [(k(13, 17, 109), (3, 4.2, 5), (k.F, k.S, k.U))], PALE, .4); limb([k(12, -2, 156), k(13, -4, 164), k(12.5, 1, 160), k(10, 8, 153)], (1.2, 1.4, 1.3, 1.2), PALE * .8, None, (16, 40)); stump(k, 157, 0, 0, (8.6, 7.8), (.2, -.16))
    # the shield: a tall plate with cut corners, it stands on its lower edge
    q = [(113, 134), (121, 124), (131, 118), (134, 121), (131, 190), (124, 205), (113.5, 211), (110.5, 205)]; n = len(q); dp = lambda x, y: 26 - (x - 110) * 1.0 + (y - 118) * .02; f = np.cross(at(131, 120, dp(131, 120)) - at(111, 135, dp(111, 135)), at(111, 205, dp(111, 205)) - at(111, 135, dp(111, 135))); f /= np.linalg.norm(f); f *= -np.sign(f[1]); m = np.mean(q, 0)
    from mathutils.geometry import tessellate_polygon
    out = [at(x, y, dp(x, y)) for x, y in q]; ins = [at(*(m + (np.array(p) - m) * .80), dp(*(m + (np.array(p) - m) * .80))) for p in q]; V = [p + f * 1.8 for p in out] + [p - f * 1.8 for p in out] + [p + f * 2.2 for p in ins] + [p + f * .3 for p in ins]; T = [tuple(t) for t in tessellate_polygon([[Vector(p) for p in ins]])]
    ringq = lambda a, b: [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]; g.add('old', V, ringq(0, n), STONE, False, True); g.add('old', V, ringq(0, 2 * n), PALE, False, True); g.add('old', V, ringq(2 * n, 3 * n), DARK, False, True); g.add('old', V, [tuple(3 * n + i for i in t) for t in T], STONE * .42, False, True); g.add('old', V, [tuple(n + i for i in t) for t in T], STONE * .5, False, True)
    for x0, y0, r, z in ((.5, .24, 7.5, 1), (.5, .50, 9, -1), (.5, .76, 7.5, 1)):      # curls in the middle of the shield
        X = lambda s, y: (110.5 + (s * 21), 134 - s * 14 + y * 72); t = np.linspace(0, 4.4 * math.pi, 60); g_tube(g, 'old', [at(*(X(x0 + z * r * (1 - i / 16) / 21 * math.cos(i) * .85, y0 + r * (1 - i / 16) / 72 * math.sin(i))), dp(*X(x0, y0)) + 2.) for i in t], .75, STONE * .95)
    limb([foot, foot + d * 6, foot + d * 14], (.5, 2.2, 2.6), PALE, None, (20, 20)); limb([foot + d * 13, foot + d * 20, foot + d * 27], (3.2, 3.6, 2.8), STONE, bands(3, .6), (30, 40)); limb([foot + d * 25, on(42)], (2.2, 2.2), STONE * .85, lambda u, v, P: (-.5 * smooth(np.abs(v * 12 % 1 - .5), .10, .04), 1 - .5 * smooth(np.abs(v * 12 % 1 - .5), .12, .05)), (24, 300))
    limb([on(50), on(45), on(40)], (2.8, 3.4, 2.4), PALE, bands(2, .5), (30, 30)); limb([on(41), on(30), on(16), on(2)], ((1.4, 1.4), (2.4, 1.1), (2.4, 1.), (.3, .2)), PALE, None, (24, 60), ref=(0, 1, 0)); blade([(97.5, 38), (93, 33), (88, 27), (85.5, 23.5), (90, 25), (95, 29), (98, 31)], 34, 1.1, None); blade([(99, 42), (106, 47), (109.5, 42), (110, 35.5), (106.5, 40), (103, 40.5), (99.5, 36)], 34, 1.1, None)


FRAMED = ('wu-guan-02bf', 'wen-guan-04ab', 'wen-guan-05af')
MAKE = {'wu-guan-01ab': lambda: swordsman(35, False), 'wu-guan-01bd': lambda: swordsman(132, True), 'wu-guan-02bf': halberd, 'wu-guan-03bh': spearman,
        'wen-guan-04ab': lambda: official(36, 'bun'), 'wen-guan-04bh': lambda: official(-42, None, True, True), 'wen-guan-05af': lambda: official(214, 'cap'), 'wen-guan-06ad': lambda: official(146, 'wings')}
CUT = {'wu-guan-02bf': ((0, 0), (90, 0), (0, 79), (90, 79)), 'wu-guan-01bd': ((0, 0), (88, 0))}.get(RID, ((0, 0), (FR[0][0], 0)))      # where each frame lies on the whole picture
plinth(RID in FRAMED); MAKE[RID](); g.out(); setup(W, H, SAMPLES); OUT[0].mkdir(parents=True, exist_ok=True); im = shot(RID, W, H, sharp=.85, grain=.02)
im = tone(im, FR, RID); OUT[0] = OUT[0].parent
for k, (x, y) in enumerate(CUT): w, h = FR[k][:2]; save(RID, k, cut(im, x, y, w, h), *SRC['size'])
