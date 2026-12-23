"""Loan Hoan Kich (352), v1: the trap of skill 351 breaks: rings of light, flying hooks, white sparks and violet smoke. Original model, no pixels from the game.
The size is that of the original in each part of the time: the large ring is 266 wide in frame 9, then the smoke stays inside 160."""
from stage import *
from plate import *
bg.inputs[0].default_value = (.9, .4, 1, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .75, 1)
material('ring', 0, .4, .9); material('hook', .3, .3, .35); material('core', 0, .4, 1.0)
WHITE, PINK, VIOLET, DEEP = map(np.array, ((1, .88, 1), (1, .17, 1), (1, .008, 1), (.26, .0, .38))); rng = np.random.default_rng(8); SPARK = rng.random((330, 8)); HOOK = rng.random((22, 7)); PUFF = rng.random((30, 8)); SUB = rng.normal(size=(30, 6, 3))
# middle x and y, start and end in frames, radius at the start and at the end
RINGS = ((0, 0, 1, 10, None, None), (-20, 6, 0, 8, 4, 48), (22, 14, 0, 8.5, 5, 58), (-6, -22, .6, 7.5, 3, 40), (30, -10, 1.6, 8, 4, 46))


def build(f):
    r, k, h = Batch(), Batch(), Batch()
    for i, (x, y, s, e, r0, r1) in enumerate(RINGS):
        if not s <= f < e: continue
        t = (f - s) / (e - s); rad = float(np.interp(f, (1, 3, 5, 7, 8, 9), (38, 58, 66, 83, 107, 132))) if r0 is None else r0 + (r1 - r0) * t ** .75; w = (2.1 if i == 0 else 1.5) * (1 - .55 * t); a = (.05 + .02 * i) * f * (-1) ** i; teeth = 36 if i == 0 else 24
        band(r, lambda V, a=a, x=x, y=y: np.stack([V[..., 0] * math.cos(a) - V[..., 1] * math.sin(a) + x, V[..., 0] * math.sin(a) + V[..., 1] * math.cos(a) + y, V[..., 2] + 1.5], -1), rad - w, lambda q, teeth=teeth, rad=rad, w=w: rad + w * 1.6 * ((q * teeth / TAU) % 1) ** 2, .5 * w, PINK * (1 - .4 * t), WHITE, teeth * 12)
    for q in HOOK:          # pieces of the saw ring fly away and turn
        t = f - .5 - q[0]; life = 6 + 5 * q[1]
        if not 0 < t < life: continue
        a = TAU * q[2]; d = (14 + (38 + 34 * q[3]) * (1 - math.exp(-t / 3.5))); o = np.array([d * math.cos(a), d * math.sin(a), max(1, 3 + (5 + 7 * q[4]) * t - 1.0 * t * t)]); u = np.linspace(0, 1, 12); b = a + 1.1 * t * (1 if q[5] < .5 else -1); g = (5 + 4 * q[6]) * min(1, 2 * (1 - t / life)); w = b + 1.7 * u; P = o + np.stack([g * (np.cos(w) - math.cos(b)), g * (np.sin(w) - math.sin(b)), g * .35 * np.sin(3 * u + t)], -1); T = unit(np.gradient(P, axis=0)); blade(k, P, np.cross(T, (0, 0, 1.)), 1.5 * (1 - u) + .1, 1.5 * (1 - u) + .1, .6 * (1 - u) + .1, VIOLET, WHITE, DEEP)
    for q in SPARK:          # white sparks: dense in the middle at first, then wide and falling
        s = 7.5 * q[0] ** 1.2; t = f - s; life = 3.5 + 8.5 * q[1] ** 1.5
        if not 0 <= t < life: continue
        a = TAU * q[2]; d = 92 * q[3] ** .75 * (1 - math.exp(-t / (5 + 3 * q[4]))) + 6 * q[5]; z = max(.6, 4 + (2 + 7.5 * q[6]) * t - .55 * t * t); grain(h, (d * math.cos(a), d * math.sin(a), z), (.75 + 1.35 * q[7]) * (1 - t / life) ** .45, WHITE if q[5] < .75 else PINK * 1.2)
    b0 = float(np.interp(f, (0, 1, 4, 8, 10), (3.5, 6, 8, 6, 0)))
    if b0 > 0:
        for i in range(16): q = HOOK[i]; a = TAU * i / 16 + .3 * f; l = b0 * (1 + 1.1 * q[(f + i) % 7]); d = unit([math.cos(a), math.sin(a), .3 + .8 * q[1]]); t = np.linspace(0, 1, 5); blade(h, np.outer(l * t, d) + (0, 0, 4), np.cross(d, (.3, .2, 1)), 1.0 * (1 - t), 1.0 * (1 - t), .7 * (1 - t), WHITE, WHITE, PINK)
    r.out('ring', 'ring'); k.out('hook', 'hook', False); h.out('core', 'core')


def flames(f, yaw):
    """The flash, and violet smoke in torn puffs that rises slowly and gets thin."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); c = np.array([[0, 0, 5.]]); splat(heat, project(c, yaw), project(c, yaw), [(9 + 1.6 * min(f, 9)) * DEN], [float(np.interp(f, (0, 1, 5, 9, 12), (.2, .7, .8, .5, 0)))])
    s = 2 + 8 * PUFF[:, 0]; t = (f - s) / (10 + 9 * PUFF[:, 1]); a = TAU * PUFF[:, 2]; far = (30 + 50 * PUFF[:, 3]) * (.5 + .5 * np.clip(t, 0, 1) ** .6); P = np.stack([far * np.cos(a), far * np.sin(a) * 1.1, 2 + (10 + 34 * PUFF[:, 4]) * np.clip(t, 0, 1)], -1); w = np.where((t > 0) & (t < 1), np.sin(math.pi * np.clip(t, 0, 1) ** .6) ** 1.2, 0)
    for j in range(6): D = P + SUB[:, j] * np.array([5.5, 5.5, 9]) * (.6 + .7 * np.clip(t, 0, 1))[:, None]; splat(heat, project(D, yaw), project(D + np.stack([0 * a, 0 * a, 4 + 6 * PUFF[:, 5]], -1), yaw), (1.9 + 1.9 * PUFF[:, 6]) * DEN, w * (.22 + .20 * PUFF[:, 7]))
    return heat, emb


run(build, flames)
