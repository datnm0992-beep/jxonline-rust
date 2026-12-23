"""Truy Tinh Truc Dien (301), v3: the throwing knife that leaves the star of skill 302. Original model, no pixels from the game.
The size is that of the original: 24 long, the point is 3 behind the middle, 41 above the ground."""
from stage import *
from plate import *
bg.inputs[0].default_value = (1, .92, .76, 1); bg.inputs[1].default_value = .6
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .95, .84)
material('steel', .5, .28, .20); material('silk', 0, .7, .15)
IVORY, STEEL, SHADE, RED, GOLD = map(np.array, ((.86, .88, .62), (.38, .39, .25), (.10, .10, .055), (.135, .006, .006), (.36, .33, .19))); HZ = 41.0; BIG = 1.0; MIDDLE = np.array([-14.5, 0, HZ]); large = lambda V: (np.asarray(V, float) - MIDDLE) * BIG + MIDDLE


def build(f):
    ph = TAU * f / NF; b, s = Batch(), Batch(); c, q = math.cos(.35 * math.sin(ph)), math.sin(.35 * math.sin(ph)); spin = lambda V: (lambda P: np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * q, P[..., 1] * q + P[..., 2] * c + HZ], -1))(np.asarray(V, float))
    t = np.linspace(0, 1, 30); x = -16.5 + 13.5 * t; wide = np.interp(t, (0, .06, .30, .62, 1), (1.1, 1.9, 3.9, 2.7, .05)); k = Batch(); blade(k, np.stack([x, 0 * x, 0 * x], -1), (0, 1, 0), wide, wide, 1.5 * (1 - t) + .15, STEEL, IVORY, SHADE); b.add(spin(np.concatenate(k.V)), k.F, np.concatenate(k.C))
    tube(b, spin([(-17.6, 0, 0), (-16.8, 0, 0), (-16.2, 0, 0)]), [1.3, 1.9, 1.3], GOLD, None, 10); u = np.linspace(0, 1, 40); tube(s, spin(np.stack([-23.2 + 5.8 * u, 0 * u, 0 * u], -1)), 1.35 + .18 * np.sin(u * TAU * 6), RED * 1.3, RED, 10)
    a = np.linspace(0, TAU, 24); tube(b, spin(np.stack([-25.2 + 1.8 * np.cos(a), 1.8 * np.sin(a), 0 * a], -1)), np.full(24, .62), GOLD * 1.1, None, 7)
    for i in (-1, 0, 1): v = np.linspace(0, 1, 12); tube(s, np.stack([-26.6 - 1.0 * v, i * 1.1 * v + .9 * np.sin(ph - 4 * v + i) * v, HZ - 1.2 * v + .7 * np.sin(ph - 4 * v + 2 * i) * v], -1), np.interp(v, (0, .6, 1), (.25, .45, .05)), RED * 1.5, RED, 6, .4)
    for q in (b, s): q.V = [large(v) for v in q.V]
    b.out('steel', 'steel', False); s.out('silk', 'silk')


def flames(f, yaw):
    """A thin line of air behind the knife, and a glint that runs along the edge."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); P = np.array([[-18., y, HZ] for y in (-1.6, 1.6)]); splat(heat, project(large(P), yaw), project(large(P - (13, 0, 0)), yaw), [.8 * DEN] * 2, [.16] * 2); x = -15 + 12 * (f / NF); g = np.array([[x, 0, HZ + .8]]); splat(emb, project(large(g), yaw), project(large(g + (1.5, 0, 0)), yaw), [.55 * DEN], [.9 * math.sin(math.pi * (f + .5) / NF)]); return heat, emb


run(build, flames)
