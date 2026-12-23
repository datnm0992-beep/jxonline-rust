"""Cuu Cung Phi Tinh (342), v1: a small golden ring with nine points that spins in flight; the same picture is its hit. Original model, no pixels from the game.
The size is that of the original: 12 wide, 38 above the ground."""
from stage import *
from plate import *
bg.inputs[0].default_value = (1, .85, .30, 1); bg.inputs[1].default_value = .6
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (1, .92, .60)
material('gold', .3, .3, .45); HOT, GOLD, DARK = map(np.array, ((1, .84, .02), (1, .55, .0), (.45, .16, .0))); HZ = 44.4


def build(f):
    b = Batch(); a = -TAU / 3 * f / NF; c, s = math.cos(a), math.sin(a); H = lambda V: (lambda P: np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2] + HZ], -1))(np.asarray(V, float))
    band(b, H, 3.5, lambda q: 4.7 + 1.5 * (.5 + .5 * np.cos(9 * q)) ** 2.5, .8, GOLD, HOT, 216)          # the ring with nine points
    for i in range(3): q = TAU * i / 3; t = np.linspace(0, 1, 10); w = q + .7 * t; P = np.stack([3.8 * t * np.cos(w), 3.8 * t * np.sin(w), .2 + 0 * t], -1); T = unit(np.gradient(P, axis=0)); k = Batch(); blade(k, P, np.stack([-T[:, 1], T[:, 0], 0 * t], -1), .5 + .4 * (1 - t), .5 + .4 * (1 - t), .4, GOLD, HOT, DARK); b.add(H(np.concatenate(k.V)), k.F, np.concatenate(k.C))
    grain(b, (0, 0, HZ + .5), 1.0, HOT); b.out('gold', 'gold', False)


Q = np.random.default_rng(9).random((16, 4))
def flames(f, yaw):
    """The light that the points leave behind while they turn, and a few sparks."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); q = TAU * np.arange(9) / 9 - TAU / 3 * f / NF; A = np.stack([6 * np.cos(q), 6 * np.sin(q), 0 * q + HZ], -1); B = np.stack([6 * np.cos(q + .5), 6 * np.sin(q + .5), 0 * q + HZ], -1); splat(heat, project(A, yaw), project(B, yaw), np.full(9, .55 * DEN), np.full(9, .35)); t = (f / NF + Q[:, 0]) % 1; w = TAU * Q[:, 1] + t; r = 4 + 5 * t; P = np.stack([r * np.cos(w), r * np.sin(w), HZ + 3 * (Q[:, 2] - .5) - 2 * t], -1); splat(emb, project(P, yaw), project(P, yaw), np.full(16, .3 * DEN), np.sin(math.pi * t) * .9); return heat, emb


run(build, flames)
