"""Shared kit for the pictures of items in the bag, the stash and the shops: shapes, metal, and a flat view without a ground.
Units: one unit is one pixel of the original picture. x is right, y is down as in the picture, z is up to the viewer. The light comes from the upper left.
A script in res/item draws a family of items: it calls render({ID: function}); "art item ID ..." starts it."""
import sys
from build3d import *
from figure import *

unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)


class Item(Body):
    """Shapes with a gloss for each: 0 is cloth or old wood, 1 is polished metal or a gem."""
    def __init__(s): super().__init__(); s.G, s.gloss = [], .5; s.move = np.zeros(3)      # move: puts the next parts aside or above, for a second blade
    def grid(s, P, C, closed=True): super().grid(P + s.move, C, closed); s.G.append(np.full(P.shape[0] * P.shape[1], s.gloss))
    def wear(s, gloss): s.gloss = gloss; return s


class Long:
    """A long thing such as a sword: l goes from the top to the tip, a goes across it (to the right), h to the viewer."""
    def __init__(s, B, top, tip): s.B, s.top, s.tip = B, np.array((*top, 0.)), np.array((*tip, 0.)); s.L = np.linalg.norm(s.tip - s.top); s.d = (s.tip - s.top) / s.L; s.e = np.array((s.d[1], -s.d[0], 0.)); s.e *= np.sign(s.e[0])
    def at(s, l, a=0., h=0.): l, a, h = np.broadcast_arrays(*(np.asarray(q, float) for q in (l, a, h))); return s.top + l[..., None] * s.d + a[..., None] * s.e + h[..., None] * np.array((0, 0, 1.))
    def blade(s, l0, l1, half, thick, colour, shape='ridge', n=700, m=101, lift=0.):
        """half(t) and thick are half the width and the height; half can give two values, left and right. colour(t, a, l): a goes from -1 (left edge) to 1."""
        t, a = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]; w = half(t); L, R = w if isinstance(w, tuple) else (w, w); q = np.abs(a)
        h = {'ridge': lambda: 1 - q, 'groove': lambda: np.interp(q, (0, .16, .28, .62, 1), (.45, .5, 1, .9, 0)), 'sabre': lambda: np.interp(a, (-1, -.90, -.25, .20, .93, 1), (.45, .95, 1, .95, .75, 0)), 'flat': lambda: np.interp(q, (0, .60, .66, 1), (1, 1, .92, 0))}[shape](); l = l0 + (l1 - l0) * t
        s.B.grid(s.at(l + 0 * a, np.where(a < 0, a * L, a * R), lift + thick * h * np.clip(np.minimum(L, R) / (.35 * np.max(L)), 0, 1)), np.clip(colour(t, a, l), 0, 1), False)
    def plate(s, l, outline, thick, colour, a=0., lift=0., bevel=.25):
        """A flat piece with a rounded edge. outline: (across, along) points around its middle, seen from there without a gap."""
        O = np.array(outline, float); k = np.linspace(0, len(O), 320, endpoint=False); O = np.stack([np.interp(k, np.arange(len(O) + 1), np.append(O[:, i], O[0, i])) for i in (0, 1)], -1); r = np.linspace(0, 1, 44)[:, None]; h = np.sqrt(np.clip(1 - (np.clip((r - 1 + bevel) / bevel, 0, 1)) ** 2, 0, 1)); P = O[None] * r[..., None]
        s.B.grid(s.at(l + P[..., 1], a + P[..., 0], lift + thick * h), np.clip(colour(r, P[..., 0], P[..., 1]) * np.ones((44, 320, 1)), 0, 1))
    def carve(s, l, outline, thick, relief, col, dark, light, a=0., lift=0., bevel=.3, deep=2.4, paint=None):
        """A carved piece. relief(x, y) gives the height in pixels: dark colour goes into the hollows, light colour on the ridges. paint(C, x, y, z) can change the colours."""
        O = curve(np.array(outline, float), 480, True); r = np.linspace(0, 1, 130)[:, None]; P = O[None] * r[..., None]; x, y = P[..., 0], P[..., 1]; step = .07; lo = O.min(0) - 1; n = np.ceil((O.max(0) + 1 - lo) / step).astype(int)
        X, Y = np.meshgrid(lo[0] + step * np.arange(n[0]), lo[1] + step * np.arange(n[1])); Z = relief(X, Y); near = lambda q: sum(np.roll(Z, (round(q * np.sin(k) / step), round(q * np.cos(k) / step)), (0, 1)) for k in np.arange(12) * TAU / 12) / 12; K = np.clip(.5 + deep * (Z - .5 * near(.35) - .5 * near(.8)), 0, 1)
        i, j = np.clip(((y - lo[1]) / step).round().astype(int), 0, n[1] - 1), np.clip(((x - lo[0]) / step).round().astype(int), 0, n[0] - 1); z, k = Z[i, j], K[i, j][..., None]; C = lerp(lerp(np.asarray(dark, float), np.asarray(col, float), np.clip(k * 2, 0, 1)), np.asarray(light, float), np.clip(k * 2 - 1, 0, 1)); C = paint(C, x, y, z) if paint else C
        s.B.grid(s.at(l + y, a + x, lift + (thick + z) * np.sqrt(np.clip(1 - np.clip((r - 1 + bevel) / bevel, 0, 1) ** 2, 0, 1))), np.clip(C, 0, 1))
    def rod(s, l0, l1, r, colour, n=90, m=36, flat=.9, lift=0.):
        t, th = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU, m, endpoint=False)[None]; s.B.tube(s.at(l0 + (l1 - l0) * t[:, 0], 0, lift), r(t) * np.ones((1, m)), np.clip(colour(t, th) * np.ones((n, m, 1)), 0, 1), m, flat, ('carried', s.e))
    def ball(s, l, r, col, a=0., h=0., n=20): s.B.ball(s.at(l, a, h), r, np.asarray(col, float), n)


# ---------- strokes for carved pieces ----------
def curve(P, n=40, closed=False):
    """A smooth line near the points, as n points at equal steps."""
    P = np.asarray(P, float)
    for _ in range(3): N = np.roll(P, -1, 0); Q = np.stack([.75 * P + .25 * N, .25 * P + .75 * N], 1).reshape(-1, 2); P = Q if closed else np.concatenate([P[:1], Q[:-2], P[-1:]])
    if closed: P = np.concatenate([P, P[:1]])
    d = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))); k = np.linspace(0, d[-1], n, endpoint=not closed); return np.stack([np.interp(k, d, P[:, i]) for i in (0, 1)], -1)


def ridge(x, y, P, r, h=1., end=.3, n=40):
    """The height of a round ridge along the points P; r is half its width and end is the part of r that stays at the end."""
    Q = curve(P, n); m = np.full(np.broadcast(x, y).shape, 9.)
    for (px, py), k in zip(Q, r * np.linspace(1, end, n)): m = np.minimum(m, ((x - px) ** 2 + (y - py) ** 2) / k ** 2)
    return h * np.sqrt(np.clip(1 - m, 0, 1))


def volute(x0, y0, r, start, turns=1.4, inner=.18):
    """The points of a spiral that goes in. A negative number of turns goes the other way."""
    u = np.linspace(0, 1, 26); w = start + TAU * turns * u; k = r * (1 - (1 - inner) * u); return np.stack([x0 + k * np.cos(w), y0 + k * np.sin(w)], -1)


# ---------- signs cut into metal: each gives 0 to 1 for x (across) and l (along), in pixels of the original ----------
def stroke(d, w=.17, soft=.10): return np.clip(.5 + (w - np.abs(d)) / soft, 0, 1)


def meander(x, l, size=2.2, w=.15):
    """The square hooks of old bronze."""
    p = ((l / size) % 1 - .5) * 2; q = x / size * 2; f = size / 2; box = (np.abs(q) < .95) & (np.abs(p) < .95); out = stroke((q - .8) * f, w) * (p > -.8) + stroke((p - .8) * f, w) * (np.abs(q) < .85) + stroke((q + .8) * f, w) * (p > -.35) + stroke((p + .35) * f, w) * (q < .35) * (q > -.85) + stroke((q - .35) * f, w) * (np.abs(p) < .4)
    return np.clip(out, 0, 1) * box


def scales(x, l, size=1.3, w=.13):
    """The scales of a dragon."""
    row = np.floor(l / (size * .6)); out = 0
    for k in (0, -1): c = (row + k) * size * .6; px = (x / size + .5 * ((row + k) % 2) + .5) % 1 - .5; out = np.maximum(out, stroke(np.hypot(px * size, l - c) - size * .55, w))
    return out


def clouds(x, l, size=3.0, w=.16):
    """Curls that change sides."""
    j = np.floor(l / size); sd = np.where(j % 2 < 1, 1, -1); px, pl = x - sd * size * .10, l - (j + .5) * size; d = np.hypot(px, pl); curl = stroke(((d / (size * .21) - np.arctan2(pl, px * sd) / TAU) % 1 - .5) * size * .21, w) * (d < size * .42)
    return np.maximum(curl, stroke(x + sd * size * .28 * np.cos(pl / size * math.pi), w))


def lattice(x, l, size=2.4, w=.12):
    """The double diamonds of an old royal sword. Do not cut signs that look like letters: at this size they read as Latin text."""
    a, b = (l / size + x / size * 1.25) % 1 - .5, (l / size - x / size * 1.25) % 1 - .5; return np.maximum(stroke(a * size * .62, w), stroke(b * size * .62, w))


def braid(x, l, size=3.0, w=.14, wide=.75):
    """Two lines that cross, with a point in each eye."""
    a = l / size * math.pi; k = np.abs(np.sin(a)); return np.clip(stroke(x - wide * np.sin(a), w) + stroke(x + wide * np.sin(a), w) + stroke(np.hypot(x, ((l / size) % 1 - .5) * size) - .12, w) * (k > .5), 0, 1)


def cut_in(C, sign, x, l, col, depth=.85, where=True, **k):
    """Cuts a sign into the colour C: filled with col, with a dark edge at the upper left and a bright one at the lower right."""
    x, l = np.broadcast_arrays(x, l); on = np.broadcast_to(where, x.shape)[..., None]; m, up, low = (sign(x + d, l + d, **k)[..., None] * on for d in (0, .22, -.22)); C = C * (1 - .5 * depth * np.clip(up - m, 0, 1)) * (1 + .5 * depth * np.clip(low - m, 0, 1)); return lerp(C, np.broadcast_to(np.asarray(col, float), C.shape), depth * m)


STEEL, WHITE, GOLD, BRASS, RUST, BLACK = map(np.array, ((.62, .64, .67), (.93, .94, .95), (.80, .56, .16), (.52, .38, .16), (.30, .115, .055), (.022, .022, .026)))
point = lambda w, end=.10, k=.8: lambda t: w(t) * np.clip((1 - t) / end, 0, 1) ** k      # a blade that ends in a point
line = lambda a, b=None: (lambda t: a + ((a if b is None else b) - a) * t)


def steel(seed, col=STEEL, core=None, core_w=.24, edge=WHITE, edge_w=.80, rust=0., pit=.10, dark=.55, stain=RUST, right=.72, fold=.11, sign=None):
    """Old steel: a light left side, a darker right side, bright ground edges, a groove of another colour, scratches along the blade and rust."""
    def f(t, a, l):
        n = (len(t), a.shape[1]); C = np.asarray(col) * np.where(a < 0, 1.08, dark)[..., None] * np.ones((*n, 1)); C = C * (1 + pit * noise(n, (90, 5), seed, False) + pit * noise(n, (14, 9), seed + 1, False) + .10 * np.sin(2.6 * l + 3 * a))[..., None]
        wave = l * 1.15 + 2.2 * noise(n, (16, 3), seed + 6, False) + 1.6 * a; C = C * (1 + fold * np.sin(5.2 * wave) + .5 * fold * np.sin(11.7 * wave + 3 * a))[..., None]      # the layers of folded steel
        if core is not None: C = paint(C, np.abs(a) < core_w, np.asarray(core) * (1 + .22 * noise(n, (40, 4), seed + 2, False))[..., None]); C = paint(C, np.abs(np.abs(a) - core_w) < .05, np.asarray(core) * .35)
        C = lerp(C, np.asarray(edge) * np.where(a < 0, 1.06, right)[..., None], ease((np.abs(a) - edge_w + .05) / .1)[..., None])
        if rust: k = ease((noise(n, (26, 5), seed + 3, False) * .6 + noise(n, (80, 14), seed + 4, False) * .5 + rust - .42) / .45); C = lerp(C, np.asarray(stain) * (1 + .5 * noise(n, (120, 20), seed + 5, False))[..., None], .85 * k[..., None])
        return sign(C, t, a, l) if sign else C
    return f


def wrapped(col, turns=10, under=None):
    """A grip with a flat cord that crosses over itself. The skin of the grip shows in the diamonds between."""
    def f(t, th):
        p, q = t * turns * math.pi + 2 * th, t * turns * math.pi - 2 * th; a, b = np.sin(p), np.sin(q); w = np.maximum(a, b); twist = .82 + .30 * np.sin(np.where(a > b, q, p) * 5); C = np.asarray(col) * ((.75 + .65 * np.clip(w, 0, 1)) * twist)[..., None]
        return np.where((w > .25)[..., None], C, (np.asarray(col) * .22 if under is None else np.asarray(under, float)) * np.ones_like(C))
    return f


metal = lambda col, seed=1, k=.25: (lambda *q: np.asarray(col) * (1 + k * noise((q[1].shape[0] if q[1].ndim > 1 and q[1].shape[0] > 1 else q[0].shape[0], q[1].shape[1]), (6, 9), seed))[..., None])
ring = lambda S, l, a, R, r, col, h=0., n=60: S.B.tube(S.at(l + R * np.sin(np.linspace(0, TAU, n)), a + R * np.cos(np.linspace(0, TAU, n)), h), np.full(n, r), np.asarray(col, float), 12, 1., ('carried', (0, 0, 1.)))


class Bent(Long):
    """A long thing along a curve, such as a sabre: points from the top to the tip. It has the same functions as Long."""
    def __init__(s, B, *points):
        s.B = B; P = np.array(points, float); d = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))); t = np.linspace(0, d[-1], 400); n = len(d); W = np.zeros((n, n)); W[0, 0] = W[-1, -1] = 1; h = np.diff(d)      # a natural cubic spline
        for i in range(1, n - 1): W[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        m = np.linalg.solve(W, np.vstack([[0, 0], *[6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1]) for i in range(1, n - 1)], [0, 0]])); k = np.clip(np.searchsorted(d, t) - 1, 0, n - 2); u, v = (d[k + 1] - t)[:, None], (t - d[k])[:, None]; H = h[k][:, None]
        Q = (m[k] * u ** 3 + m[k + 1] * v ** 3) / (6 * H) + (P[k] / H - m[k] * H / 6) * u + (P[k + 1] / H - m[k + 1] * H / 6) * v; s.P = Q; s.l = np.append(0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))); s.L = s.l[-1]; T = unit(np.gradient(Q, axis=0)); s.T = T; s.N = np.stack([T[:, 1], -T[:, 0]], -1); s.N = s.N * np.sign(s.N[len(T) // 3, 0]); s.e = np.array((*unit(s.N.mean(0)), 0.))
    def at(s, l, a=0., h=0.):
        l, a, h = np.broadcast_arrays(*(np.asarray(q, float) for q in (l, a, h))); c = np.clip(l, 0, s.L); g = lambda V: np.stack([np.interp(c, s.l, V[:, i]) for i in (0, 1)], -1); q = g(s.P) + a[..., None] * g(s.N) + (l - c)[..., None] * g(s.T); return np.concatenate([q, h[..., None]], -1)


def sabre(seed, body, back=None, edge=WHITE, line=.22, sign=None, stain=0., wave=.035, soft=.10, tip=None, fold=.13):
    """Steel with one cutting edge on the right: a dull back, a wavy line where the hard steel begins, a bright edge.
    soft: the width of the change to the bright steel; more than .3 gives smooth plain steel. fold: the layers of folded steel. tip: from this place on the whole tip is bright."""
    def f(t, a, l):
        n = (len(t), a.shape[1]); flow = l * 1.1 + 2.2 * noise(n, (14, 3), seed, False) + 1.5 * a; C = np.asarray(body, float) * (1 + fold * np.sin(4.6 * flow) + .55 * fold * np.sin(10.3 * flow) + .16 * noise(n, (60, 6), seed + 1, False))[..., None]
        if back is not None: C = lerp(C, np.asarray(back, float) * (1 + .25 * noise(n, (40, 5), seed + 4, False))[..., None], ease((-a - .12) / .5)[..., None])
        if stain: C = lerp(C, RUST * (1 + .4 * noise(n, (90, 16), seed + 2, False))[..., None], .8 * ease((noise(n, (22, 5), seed + 3, False) * .7 + noise(n, (70, 12), seed + 5, False) * .4 + stain - .5) / .3)[..., None])
        if sign: C = sign(C, t, a, l)
        w = line + wave * (np.sin(1.3 * l) + .5 * np.sin(3.1 * l + 1)); k = a - w + (0 if tip is None else 1.7 * ease((t - tip) / .12)); C = lerp(C, np.asarray(edge, float) * (1.25 - .35 * np.clip(1 - k / .30, 0, 1))[..., None], ease(k / soft + .5)[..., None]); return C * (1 - .30 * (soft < .2) * stroke(k + .05, .02, .05))[..., None]
    return f


# ---------- shafts of spears and staffs ----------
widths = lambda *k: (lambda t: np.interp(t, [q[0] for q in k], [q[1] for q in k]))      # (place from 0 to 1, half width)
bands = lambda col, n, dark=.55: (lambda t, th: np.asarray(col) * (1.1 - dark * (np.abs((t * n) % 1 - .5) < .13))[..., None] * np.ones((*np.broadcast_shapes(t.shape, th.shape), 1)))
UP = ('carried', (0, 0, 1.))


def pole(S, l0, l1, col, worn=None, r=1.05, seed=1, stripes=0, gloss=.45):
    """An old shaft: grain, dark stains, and places where hands rubbed the colour off, so that the colour worn shows. stripes: the number of bands of the colour worn that wind around it."""
    def f(t, th):
        n = (len(t), th.shape[1]); long = l1 - l0; k = lambda a, b, i: noise(n, (max(3, int(long / a)), b), seed + i); C = np.asarray(col, float) * (1 + .34 * k(2.2, 5, 0) + .26 * k(9, 14, 1) + .20 * k(.7, 7, 2))[..., None]
        if worn is not None: C = lerp(C, np.asarray(worn, float) * (1 + .2 * k(1, 6, 3))[..., None], (.85 * ease((k(3.2, 6, 4) * .8 + k(.8, 9, 5) * .5 - .10) / .30))[..., None])
        if stripes: C = lerp(C, np.asarray(worn, float) * (1 + .3 * k(2, 5, 6))[..., None], (.9 * ease((np.cos(t * stripes * TAU + th) - .25) / .25))[..., None])
        return C * (1 - .55 * ease((k(4, 5, 7) - .22) / .3))[..., None]
    S.B.wear(gloss); S.rod(l0, l1, lambda t: r * (1 + .05 * np.sin(t * (l1 - l0) * .5 + seed)), f, max(90, int(6 * (l1 - l0))), 40)


def collar(S, l, r=1.6, col=GOLD, w=.7, n=1):
    """A metal ring around the shaft."""
    S.B.wear(.8)
    for i in range(n): S.rod(l + i * 1.9 * w - w, l + i * 1.9 * w + w, lambda t: r + .22 * np.sin(math.pi * t), bands(np.asarray(col, float), 1, .35))


def foot(S, l0, col=GOLD, r=1.35):
    """The metal end of the shaft."""
    S.B.wear(.75); S.rod(l0, S.L, lambda t: r * np.where(t < .55, 1 + .15 * np.sin(t * 22), np.sqrt(np.clip(1 - ((t - .55) / .47) ** 2, .01, 1))), bands(np.asarray(col, float), 4, .5)); collar(S, l0, r + .25, col)


def spike(S, points, r, col, h=1., end=.04):
    """A curved horn through the points (l, a) of the spear."""
    P = curve(points, 40); u = np.linspace(0, 1, 40); S.B.wear(.75); S.B.tube(S.at(P[:, 0], P[:, 1], h), r * (1 - u) ** .7 + end, np.asarray(col, float)[None] * (.75 + .45 * u)[:, None], 14, .85, UP)


def hair(B, x, y, dx, dy, col, seed, n=60, width=1.6):
    """A tassel of horse hair that hangs down."""
    g = np.random.default_rng(seed); u = np.linspace(0, 1, 18); B.wear(.12)
    for i in range(n): q = g.uniform(-1, 1, 3); B.tube(np.stack([x + dx * u + width * q[0] * np.sin(u * 2.3) + .25 * np.sin(5 * u + 6 * q[2]) * u, y + dy * u * (.80 + .2 * q[1]), 1.0 + .9 * q[2] * u ** .5], -1), .24 * (1 - .65 * u), np.asarray(col) * (.55 + .8 * g.random()), 6, 1., UP)


def carved_rod(S, l0, l1, half, sign, col, cut, gloss=.7, **k):
    """A metal part with a sign cut around it."""
    def f(t, th): l = l0 + (l1 - l0) * t; C = np.asarray(col, float) * (1 + .16 * noise((len(t), th.shape[1]), (max(3, int(l1 - l0)), 6), 7))[..., None]; return cut_in(C, sign, ((th / TAU + .25) % 1 - .5) * TAU * 1.5, l, cut, .9, **k)      # the middle of the sign looks to the viewer
    S.B.wear(gloss); S.rod(l0, l1, half, f, max(120, int(10 * (l1 - l0))), 96)


sides = lambda left, right: (lambda t: (left(t), right(t)))
oval = lambda a, b, n=48, wave=0., k=8: np.stack([a * np.cos(q := np.linspace(0, TAU, n, endpoint=False)) * (1 + wave * np.cos(k * q)), b * np.sin(q) * (1 + wave * np.cos(k * q))], -1)


def cord(B, points, r, col, seed=1):
    """A thin twisted cord through points (x, y)."""
    S = Bent(B, *points); B.wear(.15); S.rod(0, S.L, lambda t: r * (1 + .12 * np.sin(t * S.L * 5)), lambda t, th: np.asarray(col) * (.75 + .5 * (np.sin(t * S.L * 5 + 2 * th) > 0))[..., None], 200, 12, 1., 1.6); return S


def tassel(B, x, y, dx, dy, col, seed, n=16, width=.9):
    """A short tuft of threads."""
    g = np.random.default_rng(seed); u = np.linspace(0, 1, 14); B.wear(.15)
    for i in range(n): q = g.uniform(-1, 1, 3); B.tube(np.stack([x + dx * u + width * q[0] * u ** .6, y + dy * u + .4 * q[1] * u, 1.5 + .4 * q[2] * u], -1), .26 * (1 - .6 * u), np.asarray(col) * (.7 + .6 * g.random()), 6, 1., ('carried', (0, 0, 1.)))


def surface():
    """Colour from the points; the gloss makes it matt or polished."""
    m = bpy.data.materials.new('item'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 1.6; L.new(c.outputs[0], ao.inputs['Color']); L.new(ao.outputs['Color'], b.inputs['Base Color'])
    for k, x in (('Roughness', (.80, .24)), ('Metallic', (0, .55))): q = N.new('ShaderNodeMapRange'); q.inputs[3].default_value, q.inputs[4].default_value = x; L.new(c.outputs[1], q.inputs[0]); L.new(q.outputs[0], b.inputs[k])
    return m


def render(items, tone=(1, 1, 1), gamma=1.):
    """items: {ID: function(B)}. Writes OUT_FOLDER/ID/frame_*.png for the IDs in the command."""
    argv = sys.argv[sys.argv.index('--') + 1:]; OUT[0] = Path(argv[0]).resolve(); OUT[0].mkdir(parents=True, exist_ok=True); mat = surface()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); SC.collection.objects.link(cam); SC.camera = cam; cam.data.type = 'ORTHO'; r = SC.render; r.engine = 'CYCLES'; SC.cycles.samples = int(argv[1]); SC.cycles.use_denoising = False; SC.cycles.max_bounces = 4; r.film_transparent = True; r.resolution_percentage = 100; SC.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    for d, e, size, col in (((-.8, .75, 1.), 3.6, 14, (1, .97, .90)), ((1, -.3, .5), .7, 30, (.60, .75, 1))):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.angle, l.color = e, math.radians(size), col; o = bpy.data.objects.new('sun', l); SC.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; SC.world = wd; N, L = wd.node_tree.nodes, wd.node_tree.links; bg = next(n for n in N if n.type == 'BACKGROUND'); g = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; v.inputs[1].default_value = (-.62, .55, .56); L.new(g.outputs['Generated'], v.inputs[0]); q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = -.2, .95, .10, 1.25; L.new(v.outputs['Value'], q.inputs[0]); L.new(q.outputs[0], bg.inputs[1])      # the sky is bright at the upper left, so polished metal shows a light and a dark side
    for arg in argv[2:]:
        i, w, h, k = arg.split(','); w, h, k = int(w), int(h), int(k); W, H = w // k, h // k; B = Item(); items[i](B); V, F, C, G = np.concatenate(B.V) * (1, -1, 1), np.concatenate(B.F), np.concatenate(B.C), np.concatenate(B.G)
        me = bpy.data.meshes.new('p'); me.from_pydata(V.tolist(), [], F[:, ::-1].tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), G[:, None]], 1).ravel()); me.materials.append(mat); o = bpy.data.objects.new('p', me); SC.collection.objects.link(o); GROUPS.clear(); GROUPS['all'] = [o]
        cam.location, cam.data.ortho_scale = (W / 2, -H / 2, 200), max(W, H); r.resolution_x, r.resolution_y = w * SS, h * SS; save(i, 0, shot(f'{i}-tmp', w, h, sharp=.55, grain=0, tone=tone, gamma=gamma), w, h); bpy.data.objects.remove(o)
