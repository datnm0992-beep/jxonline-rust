"""Thien Ngoai Luu Tinh (362), v3: a red burning stone falls from the sky. Original model, no pixels from the game.
The size is that of the original: the stone is 22 wide and stands on the ground point, the fire above it is 125 high and gets torn."""
from stage import *
from flame import *
material('crust', 0, .95, .10); material('lava', 0, .6, 1.25); rng = np.random.default_rng(4); BUMP = rng.normal(size=(26, 3)); BUMP /= np.linalg.norm(BUMP, axis=1, keepdims=True); DEPTH = rng.random(26); CELL = rng.normal(size=(20, 3)); CELL /= np.linalg.norm(CELL, axis=1, keepdims=True); Q = rng.random((250, 8)); E = rng.random((34, 7)); T = Tongues(11, 2.7, 4.2)
R, Z = 10.6, 3.4


def build(f):
    """A lump of stone with a dark broken crust; the melted inside shines in the cracks. It turns once in the loop."""
    n, m = 110, 200; p = np.linspace(.01, math.pi - .01, n)[:, None]; a = np.linspace(0, TAU, m, endpoint=False)[None]; D = np.stack(np.broadcast_arrays(np.sin(p) * np.cos(a), np.sin(p) * np.sin(a), np.cos(p)), -1); r = 1 - .20 * sum(d * np.exp((D @ b - 1) * 14) for b, d in zip(BUMP, DEPTH))
    w = D + .10 * np.sin(D[..., [1, 2, 0]] * 9 + 1) + .05 * np.sin(D[..., [2, 0, 1]] * 21); g = np.sort(w @ CELL.T, -1); gap = g[..., -1] - g[..., -2]; crack = np.clip(1 - gap / .085, 0, 1); hot = np.clip(crack * 1.3 + .55 * np.clip(-D[..., 2] - .1, 0, 1), 0, 1); r = r - .07 * crack + .02 * np.sin(D[..., 0] * 30 + 3 * np.sin(D[..., 1] * 17))
    C = lerp(hot, [0, .3, .6, 1], [(.13, .005, .004), (.42, .007, .004), (.80, .012, .005), (1, .055, .010)]); q = TAU * f / NF; c, s = math.cos(q), math.sin(q); V = D * r[..., None] * R; V = np.stack([V[..., 0], V[..., 1] * c - V[..., 2] * s, V[..., 1] * s + V[..., 2] * c + Z], -1)
    F = grid_faces(n, m); mesh('stone', V, F, 'lava', C)


def flames(f, yaw):
    ph = f / NF; heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); wob = lambda a: 5.5 * a ** .7 * np.sin(TAU * (1.1 * a - ph) + .6) + 2.5 * a * np.sin(TAU * (2.6 * a - 2 * ph))
    a = (Q[:, 0] + (1 + (Q[:, 1] > .5)) * ph) % 1; tall = 48 + 72 * Q[:, 2] ** 2; z = Z - 6 + (tall + 6) * a ** 1.05; side = (Q[:, 3] - .5) * 2; x = side * np.interp(a, (0, .12, .4, 1), (10.5, 12.5, 7.5, 3.0)) + wob(a) - 2 * a; P = np.stack([x, 0 * x, z], -1); up = np.stack([wob(np.clip(a + .05, 0, 1)) - wob(a), 0 * a, 9 + 9 * Q[:, 4]], -1); splat(heat, project(P, yaw), project(P + up, yaw), np.interp(a, (0, .2, .6, 1), (4.0, 4.6, 3.3, 1.8)) * DEN * (.7 + .6 * Q[:, 5]), .34 * np.sin(math.pi * np.clip(a * .93 + .07, 0, 1)) ** .6 * (1 - a) ** .75)
    ring = TAU * np.arange(26) / 26; P = np.stack([np.cos(ring) * 9.6, 0 * ring, Z + np.sin(ring) * 10.8], -1); splat(heat, project(P, yaw), project(P + (0, 0, 7), yaw), [3.0 * DEN] * 26, .55 + .25 * np.sin(ring * 3 + TAU * ph))
    k = (E[:, 0] + ph * (1 + (E[:, 1] > .6))) % 1; P = np.stack([wob(k) + (E[:, 2] - .5) * 2 * (8 + 15 * k), 0 * k, Z + 8 + (70 + 62 * E[:, 3]) * k], -1); splat(emb, project(P, yaw), project(P + np.stack([0 * k, 0 * k, 1.5 + 2 * E[:, 4]], -1), yaw), (.42 + .38 * E[:, 5]) * DEN, 1.1 * np.sin(math.pi * k) ** .6 * (.4 + .6 * np.sin(TAU * (2 * ph + E[:, 6])) ** 2))
    # the solid body of the fire: it stands on the stone in every frame, so that the meteor burns from the first moment in the sky
    core = np.zeros_like(heat); u = np.linspace(0, 1, 26); b = u * .55; P = np.stack([wob(b) * (.35 + .65 * u) + 1.5 * np.sin(TAU * (2 * u - 2 * ph)), 0 * u, Z + 4 + 62 * u], -1); splat(core, project(P, yaw), project(P + (0, 0, 7), yaw), np.interp(u, (0, .25, 1), (4.6, 4.4, 1.8)) * DEN, np.interp(u, (0, .5, 1), (.62, .50, .12)) * (.88 + .12 * np.sin(TAU * (3 * u - 3 * ph))))
    return T.tear(heat + .6 * core, ph * CW) * .95 + T.tear(core, ph * CW) * .3 + .62 * core, emb


run(build, flames)
