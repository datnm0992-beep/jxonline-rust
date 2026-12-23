"""Bang Tam Tuyet Lien (382), v1: the snow lotus that opens where a blade of skill 336 hits, and breaks into round snow. Original model, no pixels from the game.
The size is that of the original: 115 wide, 65 above and 15 below the place of the hit."""
from stage import *
bg.inputs[0].default_value = (.42, .45, 1, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (.88, .88, 1); o.data.energy *= .62
material('petal', 0, .35, .40); material('snow', 0, .5, .80); material('heart', 0, .4, .9)
WHITE, PALE, LILAC, BLUE = map(np.array, ((.93, .92, 1), (.62, .60, 1), (.36, .34, .98), (.13, .14, .90)))
rng = np.random.default_rng(17); n, m = 34, 21; U, X = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing='ij')
FACES = np.array(grid_faces(n, m, False))
SPHERE = np.array([(math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p)) for p in np.linspace(.02, math.pi - .02, 6) for a in np.arange(8) * TAU / 8]); ROUND = grid_faces(6, 8)
# number of petals, start radius, length, angle at the start and at the end (0 is flat, pi/2 is up), half width, turn, height
RINGS = ((9, 7, 65, .02, .86, 16.5, .10, 2), (8, 6, 61, .52, 1.42, 16.5, .45, 3), (7, 5, 65, .95, 1.60, 15.5, .12, 4), (5, 2, 51, 1.25, 1.75, 10.5, .50, 5))
PETALS = []
for r, (k, *q) in enumerate(RINGS):
    for i in range(k): PETALS.append((r, TAU * i / k + q[5] + rng.uniform(-.07, .07), q, rng.uniform(.94, 1.05)))
ORDER = np.array([p[0] * 1.5 + rng.uniform(0, 5.5) for p in PETALS]); BREAK = 5 + 8.6 * (ORDER - ORDER.min()) / np.ptp(ORDER)      # the frame in which a petal starts to break
CRUMB = rng.random((len(PETALS), n, m)); GRAIN = rng.random((len(PETALS), 46, 7))


def petal(p, bloom):
    """The surface of one petal: a spoon with a soft point. Returns the points and the way out of the flower."""
    r, az, (start, length, e0, e1, half, _, z0), big = p; e = e0 + (e1 - e0) * U ** .85 + (1 - bloom) * .45; step = length * big * bloom / (n - 1); R = start + np.cumsum(np.cos(e), 0) * step; Z = z0 + np.cumsum(np.sin(e), 0) * step
    w = half * big * np.sin(math.pi * np.clip(U * .965 + .02, 0, 1) ** .72) ** .62 * (1 - .28 * U ** 7); cup = .40 * w * X ** 2 + .35 * np.sin(5 * X + az * 3) * U; out, side = np.array([math.cos(az), math.sin(az), 0]), np.array([-math.sin(az), math.cos(az), 0])
    P = (R - np.sin(e) * cup)[..., None] * out + (X * w)[..., None] * side + (Z + np.cos(e) * cup)[..., None] * np.array([0, 0, 1.]); return P, out


def build(f):
    b, s, h = Batch(), Batch(), Batch(); bloom = 1 - .10 * max(0, 1 - f / 2.5) ** 2; pulse = float(np.interp(f, (0, 2, 4, 6, 10, 13), (.1, .5, .3, .8, 1, .7)))
    for i, p in enumerate(PETALS):
        P, out = petal(p, bloom); d = (f - BREAK[i]) / 3.2; edge = np.abs(X); thr = .62 * (1 - U) + .38 * CRUMB[i]      # it breaks from the tip to the foot
        t = np.clip(U * 1.05, 0, 1)[..., None]; C = lerp(U.ravel(), [0, .30, .72, 1], [WHITE, PALE, LILAC, BLUE * 1.25]).reshape(n, m, 3); vein = .10 * np.cos(X * 26 + 2 * np.sin(3 * U)) * np.sin(math.pi * U) + .10 * np.exp(-(X / .07) ** 2) * (1 - U); C = C * (1 + vein)[..., None]; rim = np.clip((edge - .84) / .16, 0, 1)[..., None] * .55; C = C * (1 - rim) + PALE * 1.15 * rim; C = C + (WHITE - C) * (.85 * pulse * (1 - t) ** .9); keep = np.ones(len(FACES), bool)
        if d > 0: hot = np.clip(1 - (thr - d) / .22, 0, 1)[..., None]; C = C + (WHITE - C) * hot; keep = (thr.ravel()[FACES] > d).all(1)
        if keep.any(): b.add(P, FACES[keep].tolist(), C.reshape(-1, 3))
        for g in GRAIN[i] if d > 0 else ():          # each grain leaves when the edge of the break comes to its place
            u, x = int(g[0] * (n - 1)), int(g[1] * (m - 1)); age = (d - thr[u, x]) * 3.2; life = 2.6 + 3.8 * g[2] ** 2
            if not 0 <= age < life: continue
            v = out * (1.0 + 2.6 * g[3]) + np.array([g[4] - .5, g[5] - .5, .9 * g[6] - .55]) * 3.2; o = P[u, x] + v * age * (1 - .06 * age); o[2] = max(o[2], .6); size = (.55 + 1.0 * g[2] * g[3]) * min(1, 1.6 * (1 - age / life) ** .7); s.add(o + SPHERE * size, ROUND, WHITE if g[4] < .3 else PALE if g[4] < .7 else LILAC * 1.4)
    b.add(SPHERE * np.array([11, 11, 5]) * float(np.interp(f, (13, 16), (1, 0))) + (0, 0, 5), ROUND, LILAC)          # the foot of the flower
    left = float(np.interp(f, (12, 16), (1, 0)))
    if left > 0:          # the heart: a pod with a ring of stamens
        h.add(SPHERE * np.array([5, 5, 4]) * left + (0, 0, 14), ROUND, WHITE)
        for j in range(22): a = TAU * j / 22; q = np.array([math.cos(a), math.sin(a), 0]); r = 7 + 2 * (j % 2); tube(h, [q * 3 + (0, 0, 10), q * r * .8 + (0, 0, 19), q * r + (0, 0, 24 + 3 * (j % 3))], [.25 * left, .2 * left, .15 * left], PALE, WHITE, 5); h.add(SPHERE * .75 * left + q * r + (0, 0, 24 + 3 * (j % 3)), ROUND, WHITE)
    b.out('petal', 'petal'); s.out('snow', 'snow'); h.out('heart', 'heart')


Q = np.random.default_rng(4).random((90, 6))
def flames(f, yaw):
    """Light in the heart, cold mist where a petal breaks, and fine grains that stay in the air."""
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); k = float(np.interp(f, (0, 3, 6, 11, 15, 18), (.15, .4, .9, 1.1, .5, 0))); heart = np.array([[0, 0, 22.]]); splat(heat, project(heart, yaw), project(heart, yaw), [15 * DEN], [k])
    A = np.array([math.cos(p[1]) for p in PETALS]), np.array([math.sin(p[1]) for p in PETALS]); age = f - BREAK; w = np.where(age > 0, np.clip(age / 1.5, 0, 1) * np.clip(1 - age / 6, 0, 1), 0); r = np.array([(46, 29, 16, 8)[p[0]] for p in PETALS]) + 2.0 * np.clip(age, 0, 6); z = np.array([(20, 34, 42, 40)[p[0]] for p in PETALS]) + 1.2 * np.clip(age, 0, 6); P = np.stack([A[0] * r, A[1] * r, z], -1); splat(heat, project(P, yaw), project(P + (0, 0, 7), yaw), (6 + 1.2 * np.clip(age, 0, 6)) * DEN * .9, w * .34)
    t = (f - 6 - 8 * Q[:, 0]) / (5 + 3 * Q[:, 1]); a = TAU * Q[:, 2]; r = (14 + 38 * Q[:, 3]) * (.8 + .35 * np.clip(t, 0, 1)); D = np.stack([r * np.cos(a), r * np.sin(a), 6 + 46 * Q[:, 4] * (1 - .35 * np.clip(t, 0, 1))], -1); k = np.where((t > 0) & (t < 1), np.sin(math.pi * np.clip(t, 0, 1)), 0); splat(emb, project(D, yaw), project(D, yaw), (.35 + .3 * Q[:, 5]) * DEN, k); return heat, emb


run(build, flames)
