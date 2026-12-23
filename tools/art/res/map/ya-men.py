"""The old yamen front beside the brick yard, as an own model. No pixel of the original art is used.
From the original file come only the footprint, the cut into pieces, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P ya-men.py -- OUT_FOLDER [samples]
It writes OUT_FOLDER/ya-men-fang-zi-092/frame_*.png, the input of "art png"."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], SAMPLES = Path(argv[0]).resolve(), int(argv[1]) if len(argv) > 1 else 40
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib')
RID, W, H = 'ya-men-fang-zi-092', 652, 506
AT = ((0, 0, 88, 30), (88, 1, 278, 155), (366, 0, 286, 156), (0, 30, 88, 350), (88, 156, 278, 350), (366, 156, 286, 350))   # where each frame stands
MAT.update(tile=material('tile', .85, .38, .42, .9, moss=.26, dirt=.7, streak=.2), lacquer=material('lacquer', .7, .4, .35, .5, streak=.30, crack=.5, dirt=.7, moss=.12), wall=material('wall', var=.30, grain=.30, bump=.6, streak=.14, crack=.30, peel=.18, dirt=.7))
RED, RED2, WOOD, STONE, STONE2, WALL, TILE, RIDGE = (.076, .027, .019), (.046, .020, .016), (.075, .050, .034), (.215, .205, .185), (.135, .128, .112), (.37, .315, .225), (.262, .118, .060), (.190, .172, .135)
L, D, O = 283, 192, 16                    # length, depth, overhang of the roof
ZE, ZR, MID, IN = 220, 310, D / 2, 44      # eave, ridge, middle of the depth, width of the side roofs
RUN = MID + O


def rise(t): return ZE + (ZR - ZE) * (.52 * t + .48 * t * t)


def roof(g):
    ph = RNG.uniform(0, 6, 3); sag = lambda a, b: 1.3 * math.sin(a * .035 + ph[0]) + .8 * math.sin(b * .06 + ph[1] + a * .02) - 3.5 * math.sin(math.pi * (a + L) / L) * (0 <= a + L <= L)
    lift = lambda e: 11 * max(0, 1 - e / 46) ** 2           # the corners turn up; e is the distance to the nearest corner along the eave

    def main_(sd):                                            # sd 1: the side of the yard, -1: the back
        def f(q, t): e = min(q + L + O, O - q); return (q, -O + RUN * t if sd > 0 else D + O - RUN * t, rise(t) + sag(q, RUN * t) + lift(e) * (1 - t) ** 3)
        return f

    def side(sd):                                             # the small roofs at the two ends
        def f(q, t): e = min(q + O, D + O - q); return (O - IN * t if sd > 0 else -L - O + IN * t, q, rise(t * IN / RUN) + sag(0, q) * .4 + lift(e) * (1 - t) ** 3)
        return f

    def cover(f, q0, q1, top, rows):
        n = round((q1 - q0) / 7.1); step = (q1 - q0) / n
        for k in range(n):
            q = q0 + (k + .5) * step; T = min(1, top(q))
            if T < .03: continue
            m = max(1, round(rows * T))
            for r in range(m):                                # one round tile on the next
                t0, t1 = T * r / m, T * min(1.0, (r + 1.22) / m); dq = RNG.normal(0, .28); lost = RNG.random() < .012 and r > 0
                if lost: continue
                c = np.array(TILE) * RNG.uniform(.68, 1.30) * RNG.uniform(.95, 1.05, 3); c = np.array((.170, .118, .075)) * RNG.uniform(.7, 1.25) if RNG.random() < .22 else c
                p, s = np.array(f(q + dq, t0)), np.array(f(q + RNG.normal(0, .2), t1)); g.tube('tile', [p + (0, 0, 2.0 + RNG.uniform(-.3, .5)), (p + s) / 2 + (0, 0, 1.5), s + (0, 0, .7)], (2.75, 2.65, 2.45), c, 8)
            p = np.array(f(q, 0)); g.turn('stone', tuple(p + (0, 0, .4)), [(3.3, -1.0), (3.5, 0), (3.3, 1.0)], (.085, .080, .072), 10, 'b' if f(q0, 0)[0] != f(q1, 0)[0] else 'a')
        qs = np.linspace(q0, q1, 90); ts = np.linspace(0, 1, 9)
        g.add('tile', [np.array(f(q, t * max(.001, min(1, top(q))))) - (0, 0, .7) for q in qs for t in ts], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(89) for j in range(8)], (.085, .040, .022), False, False)
    ga, gb = O - IN + 13, -L - O + IN - 13                   # the ends of the upper roof
    top = lambda q: 1 if gb <= q <= ga else min(O - q, q + L + O) / RUN
    F, B, Rr, Lf = main_(1), main_(-1), side(1), side(-1); st = lambda q: min(q + O, D + O - q) / IN
    cover(B, -L - O, O, top, 17); cover(F, -L - O, O, top, 17); cover(Rr, -O, D + O, st, 7); cover(Lf, -O, D + O, st, 7)

    for a0, s in ((ga - 13, 1), (gb + 13, -1)):              # the gable: old boards, and a carved board below the tiles
        ts = np.linspace(IN / RUN, 1, 9); pts = [(a0, *F(a0, t)[1:]) for t in ts] + [(a0, *B(a0, t)[1:]) for t in ts[::-1]]; pts = [(x, y, z - 2) for x, y, z in pts]; g.add('wood', pts, [tuple(range(len(pts)))], (.090, .078, .062), False, False)
        for f in (F, B):
            for t in np.linspace(IN / RUN, .97, 15): x, y, z = f(a0, t); g.tube('wood', [(a0 - s * 2, y, z - 4), (a0 + s * 12, y, z - 3)], 1.5, WOOD, 6)
            g.tube('stone', [np.array(f(a0 + s * 13, t)) + (0, 0, 2.5) for t in np.linspace(.30, 1, 12)], 3.3, RIDGE, 8, .10); g.tube('stone', [np.array(f(a0 + s * 10, t)) + (0, 0, 5.4) for t in np.linspace(.32, 1, 12)], 2.0, RIDGE, 6, .16)
        for k in range(3): g.tube('wood', [(a0 + s * .8, MID - 40 + k * 13, rise(.42) + 3 + k * 13), (a0 + s * .8, MID + 40 - k * 13, rise(.42) + 3 + k * 13)], 1.3, WOOD, 6)

    def beast(p, d):                                           # a worn stone cloud that curls up from the ridge
        p = np.array(p, float); d = np.array(d, float); t = np.linspace(0, 1, 16)
        g.tube('stone', [p + d * (9 * math.sin(3.6 * v)) * (1 - .3 * v) + (0, 0, 27 * v) for v in t], np.linspace(5.6, 1.5, 16), RIDGE, 9, .13); g.tube('stone', [p - d * (5 + 4.5 * math.sin(4.2 * v)) + (0, 0, 15 * v) for v in t[:12]], np.linspace(4.4, 1.5, 12), RIDGE, 8, .15)
        for k in range(4): g.tube('stone', [p + d * (7 - 2 * k) + (0, 0, 9 + 4 * k), p + d * (13 - 2 * k) + (0, 0, 12.5 + 4.6 * k)], (2.0, .6), STONE, 6, .1)
    zr = lambda a: F(a, 1)[2]; n = 26
    for k in range(n):                                       # the ridge: a wall of old bricks with a cap
        a, b = gb + (ga - gb) * k / n, gb + (ga - gb) * (k + 1) / n; z = zr((a + b) / 2); g.box('stone', (a + .15, b - .15), (MID - 2.6, MID + 2.6), (z - 3, z + 8 + RNG.uniform(-.4, .4)), (.120, .132, .135), .28, .3); g.box('stone', (a + .1, b - .1), (MID - 4, MID + 4), (z + 8, z + 11.5 + RNG.uniform(-.5, .5)), RIDGE, .22, .5)
    beast((ga - 7, MID, zr(ga) + 9), (-1.25, .5, 0)); beast((gb + 9, MID, zr(gb) + 8), (1, 0, 0))
    for sa in (1, -1):
        for f in (F, B):                                       # the four corner ridges run out into a horn
            P = []
            for t in np.linspace(1, 0, 12): q = (O - IN * t) if sa > 0 else (-L - O + IN * t); P.append(np.array(f(q, t * IN / RUN)) + (0, 0, 3.4))
            v = (P[-1] - P[-3]) * (1, 1, 0); v = v / np.linalg.norm(v); P += [P[11] + v * u + (0, 0, .020 * u * u) for u in (5, 10, 16, 21)]
            g.tube('stone', P, [3.3] * 12 + [2.9, 2.3, 1.6, .8], RIDGE, 8, .09); q = P[10]
            for k in range(2): g.tube('stone', [q - v * 9 * k, q - v * (9 * k - 1.5) + (0, 0, 6), q - v * (9 * k - 4.5) + (0, 0, 9)], (2.7, 2.3, .9), STONE, 7, .15)
    for k in range(43): a = -L - 8 + k * 7.0; g.tube('wood', [(a, -O + 2, ZE - 3), (a, 26, ZE + 19)], 1.7, RED2, 6)
    for k in range(29): b = -8 + k * 7.4; g.tube('wood', [(O - 2, b, ZE - 3), (-22, b, ZE + 14)], 1.7, RED2, 6)


def body(g):
    P = 42                                                      # depth of the porch
    # the porch: worn slabs, uneven at the edge
    g.box('stone', (-L - 8, 6), (-8, P + 4), (-2, 1.5), STONE2)
    for r in range(4):
        x = -L - 9 - RNG.uniform(0, 14)
        while x < 7: w = RNG.uniform(22, 38); y = -10 + r * 13.2; g.box('stone', (max(x, -L - 9) + .3, min(x + w, 8) - .3), (y + (RNG.uniform(-1, 1) if r == 0 else .2), y + 12.9), (1, 4.6 + RNG.uniform(-.8, .5)), (.300, .310, .325), .26, .4); x += w
    def coursed(ax, c, u0, u1, z0, z1, d):                     # stone foot of a wall
        z = z0
        while z < z1 - 1:
            u = u0 - RNG.uniform(0, 12); dz = min(7.2, z1 - z)
            while u < u1:
                w = RNG.uniform(13, 24); a, b = max(u, u0) + .2, min(u + w, u1) - .2; u += w
                if b - a > 1: v = (c - d + RNG.uniform(-.4, .3), c + 2); g.box('stone', *(((a, b), v) if ax == 'a' else ((c - 2, c + d + RNG.uniform(-.3, .4)), (a, b))), (z + .15, z + dz - .15), STONE2, .28, .3)
            z += dz
    for a in (0, -L): g.box('wall', (a - 5, a), (0, D), (0, ZE + 8), WALL)
    coursed('b', 0, 6, D, -2, 19, 2.4); coursed('b', -L, 6, P, 3, 19, 2.4); g.box('wall', (-L, 0), (D - 5, D), (0, ZE), WALL)
    door, panels = (-193, -90, 10, 158), ((-260, -211), (-72, -23))
    for u, z in (((-L, door[0]), (0, ZE + 10)), ((door[1], 0), (0, ZE + 10)), (door[:2], (door[3], ZE + 10))): g.box('wall', u, (P, P + 5), z, WALL)
    coursed('a', P, -L, door[0] - 6, 3, 20, 2.4); coursed('a', P, door[1] + 6, 0, 3, 20, 2.4)
    for a0, a1 in panels:                                       # wooden screens with a crooked lattice
        z0, z1 = 44, 156; g.box('dark', (a0, a1), (P - 1.6, P), (z0, z1), (.030, .036, .038))
        for u, z in (((a0 - 3, a0), (z0 - 3, z1 + 3)), ((a1, a1 + 3), (z0 - 3, z1 + 3)), ((a0, a1), (z0 - 3, z0)), ((a0, a1), (z1, z1 + 3))): g.box('lacquer', u, (P - 4, P), z, RED, .15, .3)
        for k in range(1, 6): u = a0 + (a1 - a0) * k / 6; g.box('wood', (u - .7, u + .7), (P - 2.8, P - 1), (z0, z1), (.085, .100, .095), .3, .3)
        for k in range(1, 13):
            z = z0 + (z1 - z0) * k / 13; c = (k % 3) * 8; g.box('wood', (a0 + c, a1 - (16 - c if k % 3 else 0)), (P - 3, P - 1.2), (z - .7, z + .7), (.085, .100, .095), .3, .3)
        g.box('lacquer', (a0, a1), (P - 3.4, P), (z0, z0 + 17), RED2, .1, .3)
    a0, a1, z0, z1 = door                                       # the double door, one leaf a little open, the paint is worn away at the foot
    for u, z in (((a0 - 8, a0), (4, z1 + 9)), ((a1, a1 + 8), (4, z1 + 9)), ((a0 - 11, a1 + 11), (z1, z1 + 11)), ((a0 - 2, a1 + 2), (3, z0))): g.box('wood', u, (P - 5, P + 4), z, WOOD, .15, .5)
    g.box('dark', (a0, a1), (P + 14, P + 15), (z0, z1), (.012, .010, .009)); mid = (a0 + a1) / 2
    for i, (u0, u1) in enumerate(((a0, mid - .6), (mid + 2.6, a1))):
        n = 7
        for k in range(n):
            x0, x1 = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n; h = z0 + RNG.uniform(.4, 2.5); worn = z0 + RNG.uniform(10, 34); g.box('lacquer', (x0 + .15, x1 - .15), (P, P + 2.4), (worn, z1), RED, .22, .15); g.box('wood', (x0 + .15, x1 - .15), (P + .3, P + 2.4), (h, worn), (.130, .078, .046), .3, .2)
        for r in range(9):
            for k in range(5):
                if RNG.random() < .07: continue                # a lost stud
                g.turn('stone', (u0 + (u1 - u0) * (k + .5) / 5, P, z0 + 11 + r * 16.4), [(2.0, 0), (1.7, 1.0), (.5, 1.9)], np.array((.30, .22, .10)) * RNG.uniform(.4, 1.25), 9, 'b')
        x = mid + (-6 if i == 0 else 8); g.turn('stone', (x, P - .5, 78), [(5.0, 0), (4.4, 1.4), (1.6, 3.2)], (.17, .13, .065), 14, 'b'); t = np.linspace(0, TAU, 15); g.tube('stone', np.stack([x + 4.4 * np.cos(t) / 1.1, np.full(15, P - 4.), 71.5 + 5.6 * np.sin(t)], -1), .75, (.15, .115, .06), 6)
    for x in (a0 - 5, a1 + 5): g.box('stone', (x - 6, x + 6), (P - 21, P - 3), (3, 13), STONE, .1, .8); g.turn('stone', (x, P - 14, 21), [(7.0, -4), (9.2, -3), (9.2, 3), (7.0, 4)], STONE, 20, 'a')
    for a in (-L, -L + 59, -59, 0):                            # pillars on stone feet, not quite straight
        lean = RNG.uniform(-1, 1, 2); g.turn('stone', (a, 0, 2), [(11, 0), (12.6, 2.5), (12.4, 5), (10.4, 8)], STONE, 24); z = np.linspace(8, ZE - 8, 14); g.tube('lacquer', np.stack([a + lean[0] * z / 200, lean[1] * z / 200, z], -1), 9.2 - .8 * z / 200, RED, 20, .012)
        for q in (24, ZE - 30): g.turn('lacquer', (a + lean[0] * q / 200, lean[1] * q / 200, q), [(9.3, 0), (9.6, .5), (9.6, 2.0), (9.3, 2.5)], RED2, 20)
        g.box('wood', (a - 12, a + 12), (-6, 6), (ZE - 24, ZE - 17), RED2, .1, .4); g.box('wood', (a - 7, a + 7), (-14, 14), (ZE - 17, ZE - 11), RED2, .1, .4)
    g.tube('lacquer', [(0, D, -2), (0, D, ZE - 8)], 8.5, RED2, 18, .01)
    g.box('lacquer', (-L, 0), (-5, 5), (ZE - 40, ZE - 25), RED2, 0, .5); g.box('lacquer', (-L, 0), (-6, 6), (ZE - 12, ZE - 2), RED2, 0, .4); g.box('lacquer', (-5, 5), (0, D), (ZE - 15, ZE - 2), RED2, 0, .4)
    for a in (-L, -L + 59, -59):                               # carved corner pieces below the beam
        for k in range(5): r = 26 * (1 - (k / 5) ** 1.5); g.box('wood', (a + 8, a + 8 + r), (-1.6, 1.6), (ZE - 44 - k * 4, ZE - 40 - k * 4), WOOD, .2, .4); g.box('wood', (a + (51 if a != -L + 59 else 157) - r, a + (51 if a != -L + 59 else 157)), (-1.6, 1.6), (ZE - 44 - k * 4, ZE - 40 - k * 4), WOOD, .2, .4)


def main():
    src = A['load'](A['original'](A['res'](RID))); old = np.zeros((H, W, 4))
    for k in (3, 4, 5, 0, 1, 2): w, h, ox, oy, px = src['frame'](k); f = np.array([p or (0, 0, 0, 0) for p in px], float).reshape(h, w, 4); x, y = AT[k][:2]; m = f[..., 3] > 0; old[y:y + h, x:x + w][m] = f[m]
    ORG[:] = [361, 497]; g = Batch(); roof(g); body(g); g.out(); setup(W, H, SAMPLES); im = shot('ya-men', W, H, sharp=.65, grain=.045)
    o, n = old[old[..., 3] > 200][:, :3], im[im[..., 3] > 200][:, :3]; gam = np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .75, 1.35); adj = lambda x: 255 * (x / 255) ** gam; k = o.mean(0) / adj(n).mean(0)
    print('TONE old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(float(gam), 2), 'gain', k.round(2)); im[..., :3] = np.clip(adj(im[..., :3]) * k, 0, 255)
    print('OUTLINE new not old', int(((im[..., 3] > 128) & (old[..., 3] < 128)).sum()), 'old not new', int(((im[..., 3] < 128) & (old[..., 3] > 128)).sum())); a = im[..., 3]; lost = a.copy()
    for i, (x, y, w, h) in enumerate(AT): save(RID, i, cut(im, x, y, w, h), 286, 350); lost[y:y + h, x:x + w] = 0
    print('LOST', int((lost > 40).sum())); w, h, ox, oy, _ = src['frame'](6); yy, xx = np.mgrid[0:h, 0:w] + .5; P = ((36, 4), (112, 36), (270, 118), (110, 218), (6, 226)); d = np.full(xx.shape, 99.)   # the seventh frame is only a shadow
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): d = np.minimum(d, ((x1 - x0) * (yy - y0) - (y1 - y0) * (xx - x0)) / math.hypot(x1 - x0, y1 - y0))
    f6 = np.array([p or (0, 0, 0, 0) for p in src['frame'](6)[4]], float); save(RID, 6, np.stack([xx * 0] * 3 + [np.clip(d / 4 + .5, 0, 1) * f6[:, 3].max()], -1), 286, 350); save('sheet', 0, np.where(im[..., 3:] > 0, im, 0), W, H)


OUT[0].mkdir(parents=True, exist_ok=True)
main()
