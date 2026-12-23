"""Bang Tung Vo Anh (336), v1: a blade of ice with snow dust. Original model, no pixels from the game.
The size is that of the original: the blade is 38 long, the dust ends 58 behind the middle."""
from stage import *
HZ = 42.0
bg.inputs[0].default_value = (.35, .60, 1, 1); bg.inputs[1].default_value = .45
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (.80, .93, 1); o.data.energy *= .75
material('ice', .10, .10, .16); material('core', 0, .3, .9); material('snow', 0, .5, .75)
WHITE, PALE, CYAN, DEEP = map(np.array, ((.92, .98, 1), (.60, .86, 1), (.26, .64, .96), (.07, .30, .66)))
rng = np.random.default_rng(5); DUST = rng.random((150, 7)); SHARD = rng.random((9, 5)); NICK = rng.uniform(-1, 1, (40, 6))
# x, half height, half width; the tip points forward
BLADE = np.array([(26, .05, .05), (19, 1.0, .9), (11, 1.9, 1.6), (3, 2.7, 2.1), (-4, 3.0, 2.3), (-9, 2.5, 2.0), (-12, 2.8, 1.9), (-15, .3, .3)])


def crystal(b, prof, H, nick=.10, twist=0., tone=1.):
    """A six sided crystal with flat faces: each face has its own tone, with pale edges and small breaks."""
    x = np.linspace(prof[0, 0], prof[-1, 0], 24); k = prof[::-1]; h, w = np.interp(x, k[:, 0], k[:, 1]), np.interp(x, k[:, 0], k[:, 2]); a = np.arange(6) * TAU / 6 + twist
    P = np.stack([np.broadcast_to(x[:, None], (24, 6)), w[:, None] * np.cos(a) * (1 + nick * NICK[:24]), h[:, None] * np.sin(a) * (1 + nick * NICK[:24])], -1)
    for j in range(6):
        q = (j + 1) % 6; V = np.concatenate([P[:, j], P[:, q]]); F = [(i, i + 1, i + 25, i + 24) for i in range(23)]; t = (.5 + .5 * math.sin(j * 2.4 + 1)) * .55 + .25 + .20 * np.abs(NICK[:24, j]); C = CYAN * (1 - t[:, None]) + WHITE * t[:, None]; C = np.where((np.abs(NICK[:24, j]) > .86)[:, None], DEEP * 1.4, C); b.add(H(V), F, np.concatenate([C, C]) * tone)
        tube(b, H(P[:, j]), np.full(24, .17) * np.clip(h / 2, .3, 1), WHITE, PALE, 5)


def star(b, c, r, turn, tilt, col):
    """A small snow star with six arms and side needles."""
    u = np.array([math.cos(tilt), 0, math.sin(tilt)]); v = np.array([0, 1., 0])
    for j in range(6):
        a = turn + j * TAU / 6; d = u * math.cos(a) + v * math.sin(a); n = u * -math.sin(a) + v * math.cos(a); tube(b, [c, c + d * r], np.array([.13, .07]) * r + .06, col, WHITE, 4)
        for s in (-1, 1): tube(b, [c + d * r * .5, c + d * r * .82 + n * s * r * .28], np.array([.08, .04]) * r + .04, col, WHITE, 4)


def dust(f):
    """Place of each grain. It leaves the end of the blade and drifts back; the loop is closed."""
    t = (f / NF + DUST[:, 0]) % 1; a = TAU * DUST[:, 1] + 1.2 * t; r = (1.5 + 12.5 * DUST[:, 2] ** .7) * (.35 + .75 * t ** .7); return t, np.stack([-4 - (22 + 52 * DUST[:, 3]) * t, r * 1.15 * np.cos(a), HZ + r * np.sin(a) * .9], -1)


def build(f):
    ph = TAU * f / NF; ice, core, snow = Batch(), Batch(), Batch(); spin = lambda V, a: np.stack([V[..., 0], V[..., 1] * math.cos(a) - V[..., 2] * math.sin(a), V[..., 1] * math.sin(a) + V[..., 2] * math.cos(a)], -1)
    crystal(ice, BLADE, lambda V: spin(np.asarray(V, float), ph) + (0, 0, HZ)); tube(core, [(16, 0, HZ), (0, 0, HZ), (-13, 0, HZ)], [.3, 1.2, .5], WHITE)
    for i, q in enumerate(SHARD):          # splinters that grow out of the end, and three that fly along
        a = TAU * i / 9 + ph; l = 5 + 5 * q[0]; out = .30 + .35 * q[1]; k = np.array([(l, .03, .03), (l * .55, .75, .6), (0, 1.0, .8), (-l * .3, .05, .05)]); o = np.array([0, math.cos(a), math.sin(a)]); base = np.array([-10. - 3 * q[2], 0, HZ]) + o * 1.8 if i % 3 else np.array([-16 - 9 * q[2], 0, HZ]) + o * (5.5 + 1.5 * q[3]); d = np.array([-1, 0, 0]) * math.cos(out) + o * math.sin(out) if i % 3 else np.array([1., 0, 0]); n = np.cross(d, o); n /= np.linalg.norm(n) + 1e-9; m = np.cross(n, d)
        crystal(ice, k, lambda V, b=base, d=d, n=n, m=m: np.asarray(V)[..., :1] * d + np.asarray(V)[..., 1:2] * n + np.asarray(V)[..., 2:3] * m + b, .06, i, .95)
    t, P = dust(f); size = np.sin(math.pi * np.clip(t * 1.02, 0, 1)) ** .6
    for i in range(len(P)):
        s = size[i] * (.60 + 1.1 * DUST[i, 4] ** 2)
        if s < .15: continue
        if i % 5 == 0: star(snow, P[i], s * 1.9, ph + i, DUST[i, 5] * 2, PALE)
        else: v = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * s * .72; snow.add(P[i] + v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], WHITE if i % 3 else PALE)
    ice.out('ice', 'ice', False); core.out('core', 'core'); snow.out('snow', 'snow', False)


Q = np.random.default_rng(3).random((130, 6))
def flames(f, yaw):
    """Thin cold mist behind the blade, and fine bright grains."""
    t = (f / NF + Q[:, 0]) % 1; a = TAU * Q[:, 1]; r = 3 + 9 * Q[:, 2] * t; P = np.stack([4 - (18 + 44 * Q[:, 3]) * t, r * np.cos(a), HZ + r * np.sin(a)], -1); heat = np.zeros((CW * DEN,) * 2); w = np.sin(math.pi * t); splat(heat, project(P, yaw), project(P - (7, 0, 0), yaw), (3.0 + 2.5 * Q[:, 4]) * DEN * .7, w * .055)
    td, D = dust(f); emb = np.zeros_like(heat); D = D[::2] + (3, 0, 2); splat(emb, project(D, yaw), project(D - (1.5, 0, 0), yaw), np.full(len(D), .36 * DEN), np.sin(math.pi * td[::2]) * .9); return heat, emb


run(build, flames)
