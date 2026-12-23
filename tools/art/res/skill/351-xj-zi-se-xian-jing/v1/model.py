"""Loan Hoan Kich (351), v1: the trap on the ground, a violet ring with saw teeth and turning rings inside. Original model, no pixels from the game.
The size is that of the original: 40 wide and 20 high, with a soft violet halo around it."""
from stage import *
from plate import *
bg.inputs[0].default_value = (.9, .4, 1, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .75, 1)
material('ring', .2, .3, .60); material('core', 0, .3, 1.0)
WHITE, PINK, VIOLET, DEEP = map(np.array, ((1, .90, 1), (1, .13, 1), (.95, .004, .95), (.22, .0, .30))); Q = np.random.default_rng(5).random((46, 6)); GEM = np.random.default_rng(6).random((13, 5))


def turned(a, z=0., tilt=0., way=0.):
    def H(V):
        P = np.asarray(V, float); x, y = P[..., 0] * math.cos(a) - P[..., 1] * math.sin(a), P[..., 0] * math.sin(a) + P[..., 1] * math.cos(a); u = x * math.cos(way) + y * math.sin(way); return np.stack([x, y, P[..., 2] + z + tilt * u], -1)
    return H


def build(f):
    p = f / NF; b, h = Batch(), Batch(); saw = lambda a: 16.6 + 3.7 * ((a * 24 / TAU) % 1) ** 1.6
    band(b, turned(TAU * p / 6, 1.2), 14.4, saw, 1.2, VIOLET, PINK, 24 * 16); band(b, turned(-TAU * p / 3, 1.7), 11.4, lambda a: 12.6 + .7 * (np.sin(9 * a) > 0), .8, DEEP * 1.6, PINK, 216)
    for i in range(3): q = TAU * i / 3 + TAU * p / 3; c = np.array([4.2 * math.cos(q), 4.2 * math.sin(q), 0]); band(b, lambda V, c=c, q=q: turned(0, 2.4, .32, q + 1.5)(V) + c, 5.6, 6.5, .6, VIOLET, PINK, 90)          # three small rings that hold each other
    for i, g in enumerate(GEM):          # a heap of bright crystals in the middle
        q = TAU * i / 13 + .5 * g[0]; k = .72 + .28 * math.sin(TAU * (2 * p + g[1])); l = (2.4 + 4.2 * g[2]) * k; d = unit([math.cos(q) * (.5 + g[3]), math.sin(q) * (.5 + g[3]), .45 + .7 * g[4]]); t = np.linspace(0, 1, 6); blade(h, np.outer(l * t, d) + (0, 0, 2), np.cross(d, (.3, .2, 1)), .75 * (1 - t), .75 * (1 - t), .55 * (1 - t), WHITE, WHITE, PINK)
    grain(h, (0, 0, 2.6), 1.9, WHITE); b.out('ring', 'ring'); h.out('core', 'core', False)


def flames(f, yaw):
    """The round halo, light in the middle, and grains that rise from the ring."""
    p = f / NF; heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); d = np.hypot((xx / DEN - RX) / 31, (yy / DEN - RY + 2) / 28.5); heat += .085 * np.clip((1 - d) / .10, 0, 1) * (.75 + .5 * d ** 3); c = np.array([[0, 0, 3.]]); splat(heat, project(c, yaw), project(c, yaw), [5.5 * DEN], [.95 + .2 * math.sin(2 * TAU * p)])
    t = (p * (1 + (Q[:, 5] > .5)) + Q[:, 0]) % 1; a = TAU * Q[:, 1] + 1.2 * t; r = 5 + 13 * Q[:, 2] * (1 - .3 * t); P = np.stack([r * np.cos(a), r * np.sin(a), 1 + (7 + 12 * Q[:, 3]) * t], -1); splat(emb, project(P, yaw), project(P, yaw), (.24 + .26 * Q[:, 4]) * DEN, np.sin(math.pi * t) * .9); return heat, emb


run(build, flames)
