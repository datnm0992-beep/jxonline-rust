"""Ngan Dao Xa Nguyet (340), v4: small golden throwing knives fall from the sky into the moon seal of skill 339, and it breaks in rings of light. Original model, no pixels from the game.
The size is that of the original: the seal is 58 wide with its middle 34 above the ground point, the knives come from 260 above and 180 at the sides."""
from stage import *
from plate import *
bg.inputs[0].default_value = (1, .60, .16, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .82, .50); o.data.energy *= .8
material('gold', .25, .25, .30); material('hot', 0, .5, .95)
WHITE, HOT, GOLD, ORANGE, DARK = map(np.array, ((1, .92, .50), (1, .56, .02), (1, .30, .0), (.70, .10, .0), (.10, .010, .0))); MID = np.array([0, 0, 39.3])
rng = np.random.default_rng(12); n = 46; m = 16          # all knives, and those that come from the sides
LAND = np.concatenate([np.linspace(1.6, 7.8, n - m), np.linspace(2.2, 7.4, m)]); TILT = np.concatenate([rng.uniform(-.42, .42, n - m), rng.uniform(.8, 1.35, m) * np.tile((-1, 1), m // 2)]); HIT = np.stack([rng.uniform(-20, 20, n), rng.uniform(-17, 13, n)], -1); SIZE = rng.uniform(.85, 1.2, n)
GRAIN = rng.random((n, 10, 6)); BURST = rng.random((190, 7)); a = np.linspace(0, TAU, 721)[:-1]; r = np.linspace(.02, 1, 220); RR, AA = np.meshgrid(r, a, indexing='ij'); MASK = seal(RR * np.cos(AA), RR * np.sin(AA), .004); SF = np.array(grid_faces(220, 720)); ON = MASK.ravel()[SF].mean(1) > .5; BITS = rng.random((10, 24)).repeat(22, 0).repeat(30, 1).ravel()[SF[:, 0]]
flat = lambda x, y, d=0.: MID + np.asarray(x)[..., None] * RIGHT + np.asarray(y)[..., None] * UP + np.asarray(d)[..., None] * VIEWER


def knife(b, h, tip, d, s, k):
    """A small throwing knife: a leaf blade with two edges, a short wrapped grip, a ring and two silk threads. tip: its point, d: the direction of the point, s: across, k: size."""
    t = np.linspace(0, 1, 30); L = 16 * k; P = tip - np.outer(L * (1 - t), d); w = k * np.interp(t, (0, .06, .16, .36, .62, 1), (1.2, 1.3, 3.0, 3.7, 2.5, .0)); blade(b, P, s, w, w, 1.0 * k, GOLD, ORANGE, DARK); lift = VIEWER * 1.1 * k
    for v, c in ((-1, HOT), (1, WHITE)): tube(h, P + np.outer(w * .95 * v, s) + lift * .4, k * .36 * np.interp(t, (0, .1, .9, 1), (.3, 1, 1, .3)), c, c, 5)          # both edges shine
    tube(b, (P + lift)[4:21], np.full(17, .34 * k), DARK, DARK, 4); g = P[0]; blade(b, [g - s * 2.4 * k, g - s * .8 * k, g + s * .8 * k, g + s * 2.4 * k], d, .75 * k, .75 * k, .9 * k, HOT, HOT)
    u = np.linspace(0, 1, 22); H = g - np.outer(5.4 * k * u, d); tube(b, H, k * (1.0 + .24 * np.sin(u * TAU * 4)), ORANGE, GOLD, 8); q = np.linspace(0, TAU, 16); c = H[-1] - d * 1.8 * k; tube(b, c + np.outer(1.8 * k * np.cos(q), d) + np.outer(1.8 * k * np.sin(q), s), np.full(16, .55 * k), HOT, None, 6)
    for v in (-1, 1): u = np.linspace(0, 1, 9); tube(b, c - d * 1.6 * k - np.outer(4.6 * k * u, d) + np.outer(v * k * (.3 + 1.1 * u) * np.cos(3 * u + v), s), k * .34 * (1 - .8 * u), ORANGE, ORANGE, 4)


def way(i): d = -(math.sin(TILT[i]) * RIGHT + math.cos(TILT[i]) * UP); return d, np.cross(VIEWER, d)
def far(i, f): return (LAND[i] - f) * (92 if abs(TILT[i]) < .6 else 58)


def build(f):
    b, h = Batch(), Batch(); shake = 1.1 * math.sin(f * 2.4) if 1 < f < 9 else 0; gone = float(np.interp(f, (6.5, 10.5), (0, 1.02)))
    if gone < 1:
        V = [flat(29 * RR * np.cos(AA) + shake, 27 * RR * np.sin(AA), z) for z in (0., -1.5)]; keep = SF[ON & (BITS > gone)].tolist(); C = GOLD + (HOT - GOLD) * np.clip(1.15 - RR.ravel() + .25 * min(f, 6) / 6, 0, 1)[:, None]
        if keep: h.add(V[0], keep, C); h.add(V[1] + np.array([.5, 0, -.5]), keep, DARK)
    for i in range(n):
        d, s = way(i); g = far(i, f); limit = 215 if abs(TILT[i]) < .6 else 128
        if f < 1 or g > limit or f - LAND[i] > 2.6: continue
        knife(b, h, flat(*HIT[i], 2.5 + .12 * i) - d * max(g, 0) + d * 3 * min(1, max(0, f - LAND[i] + .5)), d, s, SIZE[i] * (1 if f - LAND[i] < 1.8 else .8))
    for i in range(n):          # the grains that jump out where a knife hits
        for q in GRAIN[i]:
            t = f - LAND[i] - .4 * q[0]; life = 2.6 + 3.8 * q[1]
            if 0 < t < life: v = 9 * (q[2] - .5), 2 + 8 * q[3]; grain(h, flat(HIT[i][0] + v[0] * t, HIT[i][1] + v[1] * t - 1.7 * t * t, 5), (.7 + 1.3 * q[4]) * (1 - t / life) ** .5, HOT if q[5] < .4 else GOLD)
    for q in BURST:          # the seal itself becomes sparks
        t = f - 7.2 - 2.6 * q[0]; life = 2.5 + 4 * q[1]
        if 0 < t < life: a0, r0 = TAU * q[2], 27 * math.sqrt(q[3]); grain(h, flat(r0 * math.cos(a0) * (1 + .16 * t), r0 * math.sin(a0) * (1 + .10 * t) + (3 * q[4]) * t - .8 * t * t, 3), (.6 + 1.2 * q[5]) * (1 - t / life) ** .5, HOT if q[6] < .4 else GOLD)
    for start, life, r0, r1, up in ((8.2, 5.4, 22, 89, 0), (9.6, 5.2, 20, 60, 0), (9.8, 5.0, 26, 58, 1)):          # two rings on the ground and one that faces the viewer
        t = (f - start) / life
        if 0 <= t < 1: q = np.linspace(0, TAU, 161); rad = r0 + (r1 - r0) * (1 - (1 - t) ** 1.6); P = flat(rad * np.cos(q), rad * .98 * np.sin(q)) if up else MID * .82 + np.stack([rad * np.cos(q), rad * np.sin(q), 0 * q], -1); tube(h, P, (.75 * (1 - t) ** .5 + .22) * (1 + .35 * np.sin(24 * q)), HOT, HOT, 5)
    b.out('gold', 'gold', False); h.out('hot', 'hot')


def flames(f, yaw):
    """Light behind each knife, fire where it hits, and a glow behind the seal."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); k = float(np.interp(f, (0, 3, 7, 9.5, 12), (.10, .30, .60, .55, 0))); c = MID[None]; splat(heat, project(c, yaw), project(c, yaw), [15 * DEN], [k])
    for i in range(n):
        d, s = way(i); g = far(i, f); limit = 215 if abs(TILT[i]) < .6 else 128; t = f - LAND[i]
        if f >= 1 and 0 < g <= limit: P = (flat(*HIT[i]) - d * (g + 24))[None]; splat(heat, project(P, yaw), project(P - d * 34, yaw), [1.3 * DEN], [.5])
        if 0 <= t < 3: P = flat(*HIT[i])[None]; splat(heat, project(P, yaw), project(P + UP * 9, yaw), [(2.4 + 1.3 * t) * DEN], [.38 * (1 - t / 3)])
    return heat, emb


run(build, flames)
