"""Bao Vu Le Hoa (302), v1: a star of six curved throwing blades that turns in the air. Original model, no pixels from the game.
The size is that of the original: 52 wide, its middle is 34 pixels above the ground point."""
from stage import *
from plate import *
bg.inputs[0].default_value = (1, .92, .74, 1); bg.inputs[1].default_value = .55
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .95, .82)
material('steel', .55, .28, .16); material('dark', .5, .45, .05)
IVORY, STEEL, SHADE, BRONZE = map(np.array, ((1, .95, .78), (.36, .32, .22), (.06, .045, .028), (.13, .085, .04))); HZ = 38.5
Q = np.random.default_rng(3).random((60, 5))


def place(f):
    a = -TAU * f / NF; w = .16 * math.sin(TAU * f / NF); c, s = math.cos(a), math.sin(a); return lambda V: (lambda P: np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2] + .06 * (P[..., 0] * s + P[..., 1] * c) + w * P[..., 0] * .3 + HZ + 1.3 * math.sin(2 * TAU * f / NF)], -1))(np.asarray(V, float))


def build(f):
    b, d = Batch(), Batch(); H = place(f); t = np.linspace(0, 1, 26)
    for i in range(6):          # a sickle: narrow at the foot, wide in the middle, a thin point; and a small barb between two blades
        a = TAU * i / 6 + .95 * t ** 1.5; r = 5 + 21.5 * t; P = np.stack([r * np.cos(a), r * np.sin(a), 1.2 - .5 * t], -1); wide = np.interp(t, (0, .10, .35, .7, 1), (1.5, 1.7, 3.1, 2.0, .05)); k = Batch(); blade(k, P, (0, 0, 1), .75 * t * (1 - t) + .10, .75 * t * (1 - t) + .10, wide, STEEL, STEEL); T = unit(np.gradient(P, axis=0)); side = np.stack([-T[:, 1], T[:, 0], 0 * t], -1); k = Batch(); blade(k, P, side, wide * .75, wide * 1.15, 1.0 * (1 - t) + .15, STEEL, IVORY, SHADE); b.add(H(np.concatenate(k.V)), k.F, np.concatenate(k.C))
        a = TAU * (i + .42) / 6 + .5 * t; r = 5 + 6.5 * t; P = np.stack([r * np.cos(a), r * np.sin(a), .6 + 0 * t], -1); T = unit(np.gradient(P, axis=0)); side = np.stack([-T[:, 1], T[:, 0], 0 * t], -1); k = Batch(); blade(k, P, side, 1.5 * (1 - t) ** .7, 1.5 * (1 - t) ** .7, .5, BRONZE * 1.4, IVORY * .5, SHADE); d.add(H(np.concatenate(k.V)), k.F, np.concatenate(k.C))
    lift = lambda z: (lambda V: H(V + np.array([0, 0, z]))); band(d, lift(1.2), 4.6, lambda a: 7.2 + .5 * np.cos(12 * a), 1.3, BRONZE, IVORY * .7, 120); band(d, lift(2.4), 1.9, 4.2, 1.1, BRONZE * 1.2, IVORY * .7, 80); grain(d, H((0, 0, 2.8)), 1.7, BRONZE)
    for i in range(6): a = TAU * (i + .5) / 6; grain(d, H((5.8 * math.cos(a), 5.8 * math.sin(a), 2.4)), .55, IVORY)
    b.out('steel', 'steel', False); d.out('dark', 'dark')


def flames(f, yaw):
    """The light that the points leave behind, and some white petals of a pear tree."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); H = place(f)
    for i in range(6):
        a = TAU * i / 6 + .95 + np.linspace(.05, .62, 9); P = H(np.stack([25.5 * np.cos(a), 25.5 * np.sin(a), 0 * a + .6], -1)); splat(heat, project(P[:-1], yaw), project(P[1:], yaw), np.full(8, 1.0 * DEN), np.linspace(.42, .03, 8))
    t = (f / NF + Q[:, 0]) % 1; a = TAU * Q[:, 1] - 2.2 * t; r = 12 + 15 * Q[:, 2]; P = np.stack([r * np.cos(a), r * np.sin(a), HZ + 9 * (Q[:, 3] - .5) - 5 * t], -1); q = P + np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * 1.6; splat(emb, project(P, yaw), project(q, yaw), np.full(len(P), .42 * DEN), np.sin(math.pi * t) * .8); return heat, emb


run(build, flames)
