"""Nghiep Hoa Phan Thanh (363), v3: the ground breaks into plates of earth, melted stone shines in the gaps, and fire comes up two times. Original model, no pixels from the game.
Place, size and time follow the original: one large break with four small ones round it, a column of fire that leaves the ground, a second column out of the same fire, then small fires, then the cracks close.
The skill lasts 54 ticks and the original shows its 35 frames again from the start. Here one frame is one tick: the ground stays open between the two columns."""
from stage import *
from flame import *
material('crust', 0, .95, .04); material('lava', 0, .6, 1.1); T = Tongues(21, 3.4, 5.5)
# x, y on the ground, half width, half depth, plates in each ring, width of a crack, frame when it opens, frames when it burns, frame when it closes
SPOTS = ((-1, -20, 81, 92, (6, 10, 14, 17), 6.2, 0, 3, 26, 28.5), (98, 68, 56, 52, (4, 7, 9), 3.4, 7.6, 10.5, 25, 28), (118, -38, 36, 44, (4, 7, 8), 2.8, 6.6, 10.5, 26, 28), (-83, 114, 40, 40, (4, 7, 8), 2.8, 8.2, 11, 24, 27.5), (-101, -96, 42, 36, (4, 7, 8), 2.8, 9.0, 11, 26, 28))


SECOND = 19      # frames from the first column to the second
held = lambda f, t: f if f < t else max(t, f - SECOND)      # the time of a break: it opens, waits open for the second column, then closes


def bend(P, seed):
    """Moves a point a little. Two plates that share an edge get the same broken line."""
    x, y = P[:, 0], P[:, 1]; return P + np.stack([.016 * np.sin(17 * y + 9 * x + seed) + .011 * np.sin(61 * x - 43 * y + 2 * seed) + .007 * np.sin(97 * y + 71 * x), .016 * np.sin(15 * x - 8 * y + 2 * seed) + .011 * np.sin(57 * y + 39 * x + seed) + .007 * np.sin(103 * x - 67 * y)], -1)


def plates(seed, w, h, rings):
    """The ground round one break: closed plates of earth, small in the middle and large outside, as after a hard blow. Units: 1 is the edge of the break."""
    g = np.random.default_rng(seed); n = len(rings); C = [(0., 0.)]; step = 1.12 / n
    for k, m in enumerate(tuple(rings) + (rings[-1] + 4, rings[-1] + 6)):
        a0 = TAU * g.random()
        for i in range(m): a = a0 + TAU * (i + .62 * (g.random() - .5)) / m; r = step * (k + .80 + .42 * (g.random() - .5)); C.append((r * math.cos(a), r * math.sin(a)))
    C = np.array(C); far = g.random(8) * TAU; edge = lambda a: .91 + .08 * np.sin(3 * a + far[0]) + .09 * np.sin(5 * a + far[1]) + .07 * np.sin(9 * a + far[2]); out = []
    for i, c in enumerate(C):
        if np.hypot(*c) > 1.15: continue
        P = [np.array(q) for q in ((-3., -3.), (3., -3.), (3., 3.), (-3., 3.))]; N = [-1] * 4      # N: the plate on the other side of each edge
        for j, d in enumerate(C):
            if j == i: continue
            nrm = d - c; lim = nrm @ (c + d) / 2; s = [q @ nrm - lim for q in P]; A, M = [], []
            for k in range(len(P)):
                q, e, sq, se = P[k], P[(k + 1) % len(P)], s[k], s[(k + 1) % len(P)]
                if sq <= 0:
                    A.append(q); M.append(N[k])
                    if se > 0: A.append(q + (e - q) * sq / (sq - se)); M.append(j)
                elif se <= 0: A.append(q + (e - q) * sq / (sq - se)); M.append(N[k])
            P, N = A, M
            if not P: break
        if len(P) < 3: continue
        L, W = [], []
        for k in range(len(P)):
            q, e = P[k], P[(k + 1) % len(P)]; m = max(3, int(np.hypot(*(e - q)) / .035)); u = np.arange(m) / m; pair = np.random.default_rng(seed * 100003 + min(i, N[k]) * 997 + max(i, N[k])).random(2); mid = np.hypot(*(q + e) / 2); L.append(q + (e - q) * u[:, None]); W.append(np.full(m, 0. if pair[0] < .55 * np.clip((mid - .45) / .5, 0, 1) else .55 + .75 * pair[1]))
        L, W = np.concatenate(L), np.concatenate(W); r = np.hypot(L[:, 0], L[:, 1]) / edge(np.arctan2(L[:, 1], L[:, 0])); W = (W + np.roll(W, 1) + np.roll(W, -1)) / 3 * np.clip(1 - r, 0, 1) ** .62
        rc = np.hypot(*c) / edge(math.atan2(c[1], c[0])); out.append(dict(P=bend(L, seed) * (w, h), W=W, r=r, c=c * (w, h), rc=rc, slab=i > 0 and rc < .74 + .16 * g.random(), rnd=g.random(6)))
    return out


NET = [plates((47 if i == 0 else 31) + i, s[2], s[3], s[4]) for i, s in enumerate(SPOTS)]; rng = np.random.default_rng(9); PLATE = rng.random((44, 6)); Q = rng.random((420, 8)); S = rng.random((4, 90, 7)); A = rng.random((2, 70, 6)); E = rng.random((150, 8)); STONE = rng.random((26, 8))
EARTH = np.array((.080, .040, .022))


def build(f):
    dark, lava = Batch(), Batch(); warm = lambda h: lerp(h, [0, .3, .55, .8, 1], [(.05, .003, .002), (.30, .008, .002), (.75, .035, .004), (1, .16, .012), (1, .52, .07)])
    for i, (s, net) in enumerate(zip(SPOTS, NET)):
        o, thick, t0, tb, te, tc = np.array(s[:2]), s[5], s[6], s[7], s[8], s[9]
        h = held(f, 16)
        if h < t0 or h > tc + 1.2: continue
        grow = min(1.3, 1.3 * (h - t0 + 1.0) / 2.6); shut = float(np.clip((tc + 1.2 - h) / 2.6, 0, 1)); heat = float(np.interp(h, (t0, t0 + 1, tb - .3, tb + 3, te, tc, tc + 1), (.45, .6, .9, 1., .85, .5, .3)))
        for k, c in enumerate(net):
            w = c['W'] * thick * np.clip((grow - c['r']) * 5, 0, 1) * (.15 + .85 * shut)
            if w.max() < .18: continue
            P, m = c['P'] + o, len(w); d = c['c'] + o - P; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; w = np.minimum(w, .55 * l[:, 0]); ins = lambda q: P + d / l * (w * q)[:, None] * (1, 1.5); glow = np.clip(heat * (1.05 - .55 * c['r']) + .12 * np.sin(1.1 * f + 5 * c['r'] + k), 0, 1); z = lambda q, v: np.concatenate([q, np.broadcast_to(np.asarray(v, float), (m,))[:, None]], -1)
            # the gap: melted stone deep in the middle, dark burned walls
            lava.add(np.concatenate([z(ins(0), .20), z(ins(.55), .22), z(ins(1.0), .24)]), grid_faces(3, m), np.concatenate([warm(glow), warm(glow * .72), warm(glow * .30)])); dark.add(np.concatenate([z(ins(.95), .26), z(ins(1.0) + d / l * np.minimum(.9, w * .5)[:, None], .30)]), grid_faces(2, m), (.022, .010, .007))
            if not c['slab']: continue
            # a plate of earth that the blow has lifted: thick, tilted away from the middle, with a broken edge
            q = c['rnd']; rise = (1.6 + (6.5 if i == 0 else 3.5) * (1 - c['rc']) * (.4 + .9 * q[0])) * float(np.clip((grow - c['rc']) * 4, 0, 1)) * (.25 + .75 * shut); g = c['c'] / (np.hypot(*c['c']) + 1e-6); sp = np.abs((P - o - c['c']) @ g).max() + 1e-6; T = [ins(1.05), ins(1.12), ins(1.12) + (o + c['c'] - ins(1.12)) * .10, ins(1.12) + (o + c['c'] - ins(1.12)) * .45, ins(1.12) + (o + c['c'] - ins(1.12)) * .80]; H = lambda X, a: np.maximum(rise * (1 - .75 * ((X - o - c['c']) @ g) / sp) + a, .3); soil = lambda X: np.clip(.5 + .22 * np.sin(.55 * X[:, 0] + .8 * np.sin(.31 * X[:, 1])) + .20 * np.sin(.83 * X[:, 1] - .47 * X[:, 0] + 1) + .16 * np.sin(1.9 * X[:, 0] + 1.3 * X[:, 1]), 0, 1); n1 = [soil(X) for X in T[1:]]
            V = np.concatenate([z(T[0], .25), z(T[1], H(T[1], -.5)), z(T[2], H(T[2], .15 + .5 * n1[1])), z(T[3], H(T[3], .1 + .8 * n1[2])), z(T[4], H(T[4], .2 + .5 * n1[3]))]); e = EARTH * (.75 + .5 * q[1]) * (1 - .35 * (1 - c['rc'])); B = lambda k, a: e * (k * (.70 + .6 * a))[:, None]; hot = glow[:, None] * np.array((.55, .035, .006))
            dark.add(V, grid_faces(5, m) + [tuple(range(4 * m, 5 * m))], np.concatenate([hot * .9, hot * .22 + B(np.full(m, .55), n1[0]), B(np.full(m, 1.55), n1[1]), B(np.full(m, 1.0), n1[2]), B(np.full(m, .95), n1[3])]))
        if i == 0:         # the open middle: melted stone, and pieces of earth that float on it
            m = 60; a = np.linspace(0, TAU, m, endpoint=False); q = np.linspace(0, 1, 10)[:, None]; k = min(1, grow) * (.2 + .8 * shut) * (1 + .20 * np.sin(5 * a + 1) + .13 * np.sin(11 * a + 2)); V = np.stack([o[0] + 13 * q * k * np.cos(a), o[1] + 17 * q * k * np.sin(a), .5 + 0 * q * a], -1); lava.add(V, grid_faces(10, m), warm(np.clip(heat * (1.0 - .35 * q) + .12 * np.sin(7 * q * np.cos(a) + .5 * f) * np.sin(8 * q * np.sin(a) - .4 * f), 0, 1)).reshape(-1, 3))
            for c in PLATE[:16]:
                r = c[0] ** .55 * .9 * min(1, grow); b = TAU * c[1] + .02 * f; k = 4 + int(c[2] * 3); u = np.linspace(0, TAU, k, endpoint=False) + 6 * c[3]; g = (1.5 + 2.2 * c[4]) * shut * (.7 + .6 * np.random.default_rng(int(c[5] * 1e6)).random(k)); x, y = o[0] + 12 * r * math.cos(b), o[1] + 16 * r * math.sin(b); V = np.concatenate([np.stack([x + g * np.cos(u), y + 1.4 * g * np.sin(u), np.full(k, .8)], -1), np.stack([x + .8 * g * np.cos(u), y + 1.1 * g * np.sin(u), np.full(k, 2.2)], -1)]); dark.add(V, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k, 2 * k))], np.concatenate([np.tile((.30 * heat, .02, .004), (k, 1)), np.tile(EARTH * .7, (k, 1))]))
    for c in STONE:        # clods of earth that the blow throws up
        t = f - .8 - 5 * c[0]; v = 9 + 9 * c[1]; z = v * t - 1.05 * t * t
        if t < 0 or z < 0: continue
        a = TAU * c[2]; d = (3 + 5.5 * c[3]) * t; g = .9 + 1.6 * c[4]; o = np.array([-1 + d * math.cos(a), -20 + d * math.sin(a), z + 1]); V = np.array([(1, 0, 0), (-1, .2, 0), (0, 1, .1), (.1, -1, 0), (0, 0, 1), (.2, 0, -1)]) * g; q = c[5] * 6 + .9 * t; m = np.array([[math.cos(q), 0, math.sin(q)], [0, 1, 0], [-math.sin(q), 0, math.cos(q)]]); dark.add(V @ m.T + o, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], EARTH * 1.4)
    dark.out('crust', 'crust', False); lava.out('lava', 'lava')


def flames(f, yaw):
    heat = np.zeros((CW * DEN,) * 2); emb = np.zeros_like(heat); put = lambda P, up, s, w, I=heat: splat(I, project(P, yaw), project(P + up, yaw), s * DEN, w); zs = lambda x, z: np.stack([0 * x, 0 * x, z], -1)
    # the column: it grows for ten frames, then its foot leaves the ground and it gets thin; the second one is already growing then
    for g, q in ((f, Q[:230]), (f - SECOND, Q[:230, ::-1])):
        born = 2.4 + 12.5 * q[:, 0] ** 1.1; t = g - born; life = 7 + 9 * q[:, 1]; a = t / life; on = (a > 0) & (a < 1); mid = q[:, 2] ** 1.6; k = 2 * q[:, 3] - 1; top = (400 - 275 * np.abs(k) ** .55) * (.45 + .55 * q[:, 4]); z = 2 + top * np.clip(a, 0, 1) ** .85; x = -15 + 14 + k * np.interp(z, (0, 60, 170, 390), (44, 36, 21, 8)) + 5 * np.sin(z / 30 - .5 * f); y = -20 + (q[:, 5] - .5) * 60 * np.clip(1 - z / 200, .1, 1); w = np.where(on, np.sin(math.pi * np.clip(a, 0, 1) ** .55) ** .8, 0) * .46 * float(np.interp(g, (2, 6, 18, 23, 26.5), (.9, 1.35, 1.2, .7, 0))); put(np.stack([x, y, z], -1), zs(x, 14 + 16 * q[:, 6]), np.interp(z, (0, 90, 220, 390), (6.2, 6.2, 5.0, 3.4)) * (.75 + .5 * q[:, 7]), w)
    # the fire on the large break
    q = Q[230:]; per = 6 + 5 * q[:, 0]; a = ((f + 11 * q[:, 1]) % per) / per; r = q[:, 2] ** .6; b = TAU * q[:, 3]; x, y = -15 + 52 * r * np.cos(b), -20 + 58 * r * np.sin(b); x += np.where(q[:, 4] > .8, 32, 0); z = 1 + (22 + 46 * q[:, 5] * (1.2 - r)) * a; w = .52 * np.sin(math.pi * a ** .7) * float(np.interp(held(f, 18), (2.6, 6, 18, 25, 29, 31), (0, 1, 1, .45, .12, 0))); put(np.stack([x, y, z], -1), zs(x, 8 + 9 * q[:, 6]), 3.3 + 2.8 * q[:, 7], w)
    # the four small breaks: fire first, at the end one last cloud rises
    for (cx, cy, hw, hd, _, _, _, tb, te, _), q in zip(SPOTS[1:], S):
        per = 5 + 4 * q[:, 0]; a = ((f + 9 * q[:, 1]) % per) / per; x, y = cx + (2 * q[:, 2] - 1) * hw * .72, cy + (2 * q[:, 3] - 1) * hd * .55; z = 1 + (13 + 24 * q[:, 4]) * a; w = .60 * np.sin(math.pi * a ** .7) * float(np.interp(held(f, 16), (tb - 1.2, tb + 2, te - 4, te), (0, 1, .85, 0))); n = 58; put(np.stack([x, y, z], -1)[:n], zs(x, 6 + 7 * q[:, 5])[:n], (2.9 + 2.3 * q[:, 6])[:n], w[:n])
        p = f - SECOND - (te - 6); u = float(np.clip(p / 13, 0, 1)); w = float(np.interp(p, (0, 3, 9, 15.5), (0, .85, 1.0, .35))); e = q[n:]; b = TAU * e[:, 0]; r = 9 + 8 * u; put(np.stack([cx + r * e[:, 1] ** .5 * np.cos(b) * 1.3, cy + 0 * b, 8 + 50 * u ** .7 + r * e[:, 2] ** .5 * np.sin(b)], -1), zs(b, 4 + 5 * e[:, 3]), 3.0 + 1.8 * e[:, 4], w * (.45 + .4 * e[:, 5]))
    # two arcs of fire jump out of the column, to the left and later to the right
    for (t0, dx, hi), q in zip(((6., -128, 205), (13.5, 135, 165), (6. + SECOND, 122, 195), (13.5 + SECOND, -132, 160)), (*A, *A[::-1])):
        u = (f - t0) / 13 - .34 * q[:, 0]; on = (u > 0) & (u < 1); c = np.clip(u, 0, 1); x = -5 + dx * c ** .9 + 7 * (q[:, 1] - .5) * (1 + 2 * c); z = 20 + hi * np.sin(math.pi * c * .70) ** 1.1 - 40 * c ** 3 + 9 * (q[:, 2] - .5) * (1 + 2 * c); put(np.stack([x, -20 + 0 * x, z], -1), np.stack([-dx * .06 + 0 * x, 0 * x, 2 + 5 * q[:, 3]], -1), 2.2 + 2.2 * q[:, 4], np.where(on, .50 * np.sin(math.pi * c ** .8) ** .7, 0))
    # sparks, with each column
    for g in (f, f - SECOND):
        t = g - 3 - 17 * E[:, 0]; life = 6 + 9 * E[:, 1]; a = t / life; on = (a > 0) & (a < 1); c = np.clip(a, 0, 1); b = TAU * E[:, 2]; put(np.stack([-10 + np.cos(b) * (12 + 100 * E[:, 3] * c) + 5 * np.sin(7 * c + 6 * E[:, 4]), -20 + np.sin(b) * 60 * E[:, 3] * c, 5 + (60 + 230 * E[:, 5] ** 1.5) * c], -1), zs(c, 2 + 3 * E[:, 6]), .45 + .45 * E[:, 7], np.where(on, 1.1 * (1 - c) ** .5, 0), emb)
    return T.tear(heat, 9.5 * f) * .95, emb


run(build, flames, lambda f: float(np.interp(f - SECOND, (26, 29.5), (1, 0))))
