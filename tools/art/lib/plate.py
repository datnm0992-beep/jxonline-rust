"""Shapes for hidden weapons: blades, toothed rings, seals and round grains. No scene is needed: all functions only add points and faces to a Batch of stage.py.
1 unit = 1 pixel of the original sprite."""
import math
import numpy as np
TAU = 2 * math.pi
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
# the plane of the screen: right, up and towards the viewer. A shape in this plane is not seen from the side
RIGHT, UP, VIEWER = np.array([1., 0, 0]), np.array([0, .5, .8660254]), np.array([0, -.8660254, .5])


def ball_shape(n=6, m=8):
    P = [(math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p)) for p in np.linspace(.02, math.pi - .02, n) for a in np.arange(m) * TAU / m]
    return np.array(P), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]


BALL, BALL_FACES = ball_shape()


def grain(b, at, r, col): b.add(BALL * r + np.asarray(at, float), BALL_FACES, col)


def blade(b, P, side, left, right, thick, face, edge, groove=None):
    """A blade along the path P. side: the direction across it. left, right: the width on each side for each point. thick: half thickness.
    The middle has a groove, then a flat face, then a bevel to the bright cutting edge."""
    P = np.asarray(P, float); n = len(P); T = unit(np.gradient(P, axis=0)); S = np.broadcast_to(np.asarray(side, float), P.shape); S = unit(S - T * (S * T).sum(-1, keepdims=True)); N = np.cross(T, S); L, R, H = (np.broadcast_to(np.asarray(v, float), n)[:, None] for v in (left, right, thick)); face, edge = np.asarray(face, float), np.asarray(edge, float); groove = face * .45 if groove is None else np.asarray(groove, float)
    row = [(-1, 0, edge), (-.55, 1, face), (-.16, 1, face), (0, .45, groove), (.16, 1, face), (.55, 1, face), (1, 0, edge), (.55, -1, face * .6), (0, -.6, groove), (-.55, -1, face * .6)]; V = np.stack([P + S * (w * (L if w < 0 else R)) + N * (h * H) for w, h, _ in row], 1); C = np.broadcast_to(np.stack([c for *_, c in row]), V.shape); m = len(row)
    b.add(V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)], C.reshape(-1, 3))


def band(b, H, inner, outer, thick, col, edge, n=240):
    """A flat ring around z. inner, outer: a radius or a function of the angle, for example with teeth. H puts the points in their place."""
    a = np.arange(n) * TAU / n; get = lambda r: np.broadcast_to(r(a) if callable(r) else float(r), n); i, o = get(inner), get(outer); mid = i + (o - i) * np.array([[.12], [.5], [.8]]); col, edge = np.asarray(col, float), np.asarray(edge, float)
    row = [(i, 0, edge), (mid[0], thick, col), (mid[1], thick * .55, col * .6), (mid[2], thick, col), (o, 0, edge), (mid[1], -thick, col * .4)]; m = len(row); V = np.stack([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, float(z))], -1) for r, z, _ in row], 1); C = np.broadcast_to(np.stack([c for *_, c in row]), V.shape)
    b.add(H(V), [(k * m + j, (k + 1) % n * m + j, (k + 1) % n * m + (j + 1) % m, k * m + (j + 1) % m) for k in range(n) for j in range(m)], C.reshape(-1, 3))


def seal(x, y, soft=.02):
    """The moon seal of Duong Mon, from 0 to 1, for x and y from -1 to 1: a crescent moon over clouds, and a sabre that points at it."""
    r, a = np.hypot(x, y), np.arctan2(y, x); on = lambda d: np.clip(.5 + d / soft, 0, 1); line = lambda d, w: on(w - np.abs(d)); m = np.maximum
    out = m(line(r - .955, .040), line(r - .80, .016)); out = m(out, line(r - .875, .030) * on(np.sin(18 * a) * .1)); inside = on(.76 - r)
    moon = np.minimum(on(.30 - np.hypot(x + .02, y - .36)), on(np.hypot(x - .10, y - .43) - .235)); star = sum(on(.045 - np.abs(x - u) - np.abs(y - v)) for u, v in ((.30, .52), (.46, .30), (-.46, .38), (.24, .24)))
    half = np.interp(y, (-.70, -.62, -.10, -.02, .06), (.0, .045, .060, .045, .0)); sabre = np.minimum(on(half - np.abs(x)), on(np.abs(x) - .012 + .05 * (y > -.12))); guard = line(y + .50, .022) * on(.15 - np.abs(x)); cloud = 0
    for s in (-1, 1):
        for u, v, size, w in ((.36, -.22, .25, 1), (.48, .05, .17, -1), (.27, -.53, .16, -1)): p, q = s * x - u, y - v; d = np.hypot(p, q); turn = (np.arctan2(q, p) * w / TAU) % 1; cloud = m(cloud, on(size - d) * line(((d / .085 - turn) % 1) - .5, .21))
        cloud = m(cloud, line(y + .36 - .03 * np.sin(14 * x), .018) * on(s * x - .12) * on(.66 - s * x) * on(np.hypot(s * x - .36, y + .22) - .25))
    return m(out, inside * np.clip(m(m(moon, star), m(m(sabre, guard), cloud)), 0, 1))
