"""Ngan Dao Xa Nguyet (340), v3: golden sabres fall from the sky into the moon seal of skill 339, and it breaks in rings of light. Original model, no pixels from the game.
The size is that of the original: the seal is 58 wide with its middle 34 above the ground point, the sabres come from 260 above and 180 at the sides."""
from stage import *
from plate import *
bg.inputs[0].default_value = (1, .60, .16, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .82, .50); o.data.energy *= .8
material('gold', .25, .25, .30); material('hot', 0, .5, .95)
WHITE, HOT, GOLD, ORANGE, DARK = map(np.array, ((1, .92, .50), (1, .56, .02), (1, .30, .0), (.70, .10, .0), (.10, .010, .0))); MID = np.array([0, 0, 39.3])
rng = np.random.default_rng(12); n = 17
LAND = np.concatenate([np.linspace(1.6, 7.6, n - 5), (2.6, 3.4, 4.2, 4.8, 5.6)]); TILT = np.concatenate([rng.uniform(-.42, .42, n - 5), (-1.25, 1.20, -1.05, 1.32, -.85)]); HIT = np.stack([rng.uniform(-17, 17, n), rng.uniform(-15, 9, n)], -1); SIZE = rng.uniform(.82, 1.18, n)
GRAIN = rng.random((n, 26, 6)); BURST = rng.random((190, 7)); a = np.linspace(0, TAU, 721)[:-1]; r = np.linspace(.02, 1, 220); RR, AA = np.meshgrid(r, a, indexing='ij'); MASK = seal(RR * np.cos(AA), RR * np.sin(AA), .004); SF = np.array(grid_faces(220, 720)); ON = MASK.ravel()[SF].mean(1) > .5; BITS = rng.random((10, 24)).repeat(22, 0).repeat(30, 1).ravel()[SF[:, 0]]
flat = lambda x, y, d=0.: MID + np.asarray(x)[..., None] * RIGHT + np.asarray(y)[..., None] * UP + np.asarray(d)[..., None] * VIEWER


def sabre(b, h, tip, d, s, k):
    """A broad curved sabre with a ring at the end of the grip. tip: its point, d: the direction of the point, s: the side of the cutting edge, k: size."""
    t = np.linspace(0, 1, 44); L = 29 * k; P = tip - np.outer(L * (1 - t), d) + np.outer(-4.5 * k * t ** 2 + 4.5 * k, s) * .9          # the back is curved, the point is long and thin
    back, belly = k * np.interp(t, (0, .1, .62, .80, 1), (2.6, 3.0, 3.0, 1.9, .0)), k * np.interp(t, (0, .08, .50, .70, .86, 1), (2.8, 3.9, 6.4, 7.2, 4.4, .0)); blade(b, P, s, back, belly, .8 * k, GOLD, ORANGE, DARK)
    T = unit(np.gradient(P, axis=0)); S2 = unit(s - T * (T @ s)[:, None]); lift = VIEWER * 1.1 * k          # a hard white line along the cutting edge, a thin one along the back and a dark line inside
    for w, r, c in ((belly * .93, .42, WHITE), (-back * .95, .20, HOT)): tube(h, P + S2 * w[:, None] + lift * .4, k * 1.15 * r * np.interp(t, (0, .05, .9, 1), (.3, 1, 1, .15)), c, c, 5)
    q = slice(5, 32); tube(b, (P + S2 * (belly * .48)[:, None] + lift)[q], np.full(27, .30 * k), DARK, DARK, 4)
    g = P[0]; blade(b, [g - s * 6.8 * k + d * 2.4 * k, g - s * 2 * k, g + s * 2 * k, g + s * 6.8 * k + d * 2.4 * k], d, k * np.array([.1, 1, 1, .1]), k * np.array([.1, 1, 1, .1]), .9 * k, ORANGE, HOT); u = np.linspace(0, 1, 26); H = g - np.outer(8 * k * u, d) - np.outer(1.8 * k * u ** 2, s); tube(b, H, k * (1.3 + .25 * np.sin(u * TAU * 5)), ORANGE, GOLD, 8); q = np.linspace(0, TAU, 18); tube(b, H[-1] - d * 2.1 * k + np.outer(2.1 * k * np.cos(q), d) + np.outer(2.1 * k * np.sin(q), s), np.full(18, .6 * k), HOT, None, 6)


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
        sabre(b, h, flat(*HIT[i], 2.5 + .3 * i) - d * max(g, 0) + d * 7 * min(1, max(0, f - LAND[i] + .5)), d, s, SIZE[i] * (1 if f - LAND[i] < 1.8 else .8))
    for i in range(n):          # the grains that jump out where a sabre hits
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
    """Light behind each sabre, fire where it hits, and a glow behind the seal."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); k = float(np.interp(f, (0, 3, 7, 9.5, 12), (.10, .30, .60, .55, 0))); c = MID[None]; splat(heat, project(c, yaw), project(c, yaw), [15 * DEN], [k])
    for i in range(n):
        d, s = way(i); g = far(i, f); limit = 215 if abs(TILT[i]) < .6 else 128; t = f - LAND[i]
        if f >= 1 and 0 < g <= limit: P = (flat(*HIT[i]) - d * (g + 26))[None]; splat(heat, project(P, yaw), project(P - d * 34, yaw), [2.2 * DEN], [.55])
        if 0 <= t < 3: P = flat(*HIT[i])[None]; splat(heat, project(P, yaw), project(P + UP * 9, yaw), [(3.5 + 2 * t) * DEN], [.55 * (1 - t / 3)])
    return heat, emb


run(build, flames)
