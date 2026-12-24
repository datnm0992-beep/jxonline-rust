"""Bao Vu Le Hoa (302), v3: a star of curved throwing blades on two levels, five large ones below and four small ones above, that turns in the air. Original model, no pixels from the game.
It turns twice in 21 frames, 34 degrees for each frame; the original turns 36. A little less than half the angle between two blades (36), so that the eye sees which way it turns.
The size is that of the original: 52 wide, its middle is 34 pixels above the ground point."""
from stage import *
from plate import *
bg.inputs[0].default_value = (1, .92, .74, 1); bg.inputs[1].default_value = .55
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .95, .82)
material('steel', .5, .28, .20); material('dark', .5, .45, .05)
IVORY, BRIGHT, STEEL, SHADE, BRONZE = map(np.array, ((1, .96, .82), (.50, .45, .32), (.17, .14, .085), (.06, .045, .028), (.13, .095, .045))); HZ = 36.0
Q = np.random.default_rng(3).random((60, 5))


def place(f):
    a = -2 * TAU * f / NF; w = .16 * math.sin(TAU * f / NF); c, s = math.cos(a), math.sin(a); return lambda V: (lambda P: np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2] + .06 * (P[..., 0] * s + P[..., 1] * c) + w * P[..., 0] * .3 + HZ + 1.3 * math.sin(2 * TAU * f / NF)], -1))(np.asarray(V, float))


def star(b, d, H, n, z, r0, r1, wide, turn, sweep, high, tone=1.):
    """One level: n sickle blades around the middle. Each has a dark socket, a groove, and an outer edge that shines."""
    t = np.linspace(0, 1, 30)
    for i in range(n):
        a = TAU * i / n + turn + sweep * t ** 1.5; r = r0 + (r1 - r0) * t; P = np.stack([r * np.cos(a), r * np.sin(a), z + high * np.sin(math.pi * t) - .5 * t], -1); T = unit(np.gradient(P, axis=0)); side = np.stack([-T[:, 1], T[:, 0], 0 * t], -1); w = wide * np.interp(t, (0, .12, .38, .70, 1), (.55, .72, 1, .62, .02))
        for out, part, c, e, g in ((b, slice(6, 30), BRIGHT, IVORY, STEEL), (d, slice(0, 8), BRONZE * 1.5, STEEL, SHADE)): k = Batch(); blade(k, P[part], side[part], (w * .75)[part], (w * 1.15)[part], (wide * .36 * (1 - t) + .15)[part], c * tone, e, g * tone); out.add(H(np.concatenate(k.V)), k.F, np.concatenate(k.C))


def build(f):
    """Two levels: five large blades below, and four small ones above them on a raised hub."""
    b, d = Batch(), Batch(); H = place(f); lift = lambda z: (lambda V: H(V + np.array([0, 0, z]))); star(b, d, H, 5, 0, 4, 26.6, 4.5, 0, .85, 1.0); star(b, d, H, 4, 9.0, 1.8, 13.5, 2.7, .5, .95, .6, .55)
    band(d, lift(1.4), 4.4, lambda a: 7.4 + .7 * np.cos(10 * a), 1.5, BRONZE, STEEL, 120); band(d, lift(4.8), 1.5, 4.2, 3.6, BRONZE * .8, STEEL, 80); band(d, lift(10.0), 1.2, lambda a: 3.3 + .4 * np.cos(8 * a), .9, BRONZE * 1.3, IVORY * .8, 96); grain(d, H((0, 0, 11.2)), 1.5, np.array([.80, .30, .08]))
    for i in range(5): a = TAU * (i + .5) / 5; grain(d, H((6.0 * math.cos(a), 6.0 * math.sin(a), 2.9)), .7, IVORY * .9)
    b.out('steel', 'steel', False); d.out('dark', 'dark')


def flames(f, yaw):
    """The light that the points leave behind, and some white petals of a pear tree."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); H = place(f)
    for i in range(5):
        a = TAU * i / 5 + .85 + np.linspace(.05, .62, 9); P = H(np.stack([25.5 * np.cos(a), 25.5 * np.sin(a), 0 * a + .6], -1)); splat(heat, project(P[:-1], yaw), project(P[1:], yaw), np.full(8, 1.0 * DEN), np.linspace(.34, .03, 8))
    t = (f / NF + Q[:, 0]) % 1; a = TAU * Q[:, 1] - 2.2 * t; r = 12 + 15 * Q[:, 2]; P = np.stack([r * np.cos(a), r * np.sin(a), HZ + 9 * (Q[:, 3] - .5) - 5 * t], -1); q = P + np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * 1.6; splat(emb, project(P, yaw), project(q, yaw), np.full(len(P), .42 * DEN), np.sin(math.pi * t) * .8); return heat, emb


run(build, flames)
