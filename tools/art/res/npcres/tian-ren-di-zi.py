"""Đệ tử Thiên Nhẫn (天忍教徒), the guard near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a man with a wide straw hat low over the face, a rust brown shoulder cape with a light edge, a dark purple coat that opens
over a grey green cloth on the left leg, a pale sash with gold edges and an orange cord, dark boots, and a curved blade across the back with the grip over the left
shoulder. The person only breathes.
  tools/art/art draft tian-ren-di-zi-st         a fast look next to the original
  tools/art/art render tian-ren-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.72, (1.22, 1.20, 1.17)
COAT, DARK, RUST, MOSS, PALE, GOLD, ORANGE, STRAW, STEEL = map(np.array, ((.062, .050, .072), (.020, .018, .024), (.170, .058, .026), (.225, .240, .205), (.480, .455, .480), (.420, .255, .055), (.330, .135, .035), (.350, .320, .185), (.430, .450, .480)))
SKIN, HAIR = np.array((.560, .355, .255)), np.array((.022, .020, .022))
BELT = 36.0
ZT, AT, BT = np.array([(33, 6.9, 5.1), (36, 6.6, 4.9), (40, 6.9, 5.1), (44, 7.7, 5.5), (48, 8.3, 5.4), (50.5, 6.6, 4.6), (52, 3.6, 3.4), (56, 2.7, 2.7)]).T
ZS, AS, BS = np.array([(12.5, 8.5, 6.2), (20, 7.9, 5.9), (29, 7.1, 5.4), (36, 6.4, 4.9)]).T      # the skirt of the coat
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def boots(B, k):
    A = np.array((k * 4.7, .8 - .5 * k, 3.6)); v, P, _ = limb(np.array((k * 3.4, .3, 34.)), A, np.array((k * .2, -1, 0)), 15.25, 15.2); m = 60; th = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; f = .05 * np.sin(5 * th + 7 * w) + .05 * np.sin(34 * w + 1.7 * np.sin(th + k)); r = np.interp(w, (0, .3, .62, .70, .72, .85, 1), (3.0, 3.0, 2.85, 2.8, 3.2, 2.7, 2.55)); C = np.broadcast_to(COAT * .8, (len(v), m, 3)) * (1 + 2.5 * f)[..., None]; C = paint(C, w > .705, DARK * 1.6); C = paint(C, (np.abs(w - .73) < .012) | (np.abs(w - .86) < .010), RUST * .8); B.tube(P, r * (1 + f), worn(C, 60 + k, .25), m, 1., side)
    R = rot(k * .28, 0); u = np.linspace(0, 1, 50); y = 2.9 - 10.8 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.8, 2.7, 3.1, 2.2, 1.7, 1.3, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.3, 1.8, 1.95, 2.15, 2.25, 1.6, .15)); up = np.sin(th); z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 2.7 + 2.4 * np.clip(u - .85, 0, 1)[:, None]; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(COAT * 1.25, Q.shape); C = paint(C, up < -.55, DARK * 2.2); C = paint(C, (np.abs(up - .15) < .10) & (u[:, None] > .1), RUST * .55); B.grid(Q @ R.T + A, worn(C, 68 + k, .24))


def skirt(B, t):
    """The grey green cloth round the legs, and over it the coat, which is open on the left leg."""
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 170, 300; z = np.linspace(12.2, 36.5, n)[:, None]; u = np.clip(1 - z / 36.5, 0, 1) / .64; a, b = np.interp(z, ZS, AS), np.interp(z, ZS, BS); ph = np.linspace(0, TAU, m, endpoint=False)[None]
    f = u ** .8 * (.055 * np.sin(8 * ph + 1.1 * np.sin(2 * ph) + .25 * flow(.4)) + .025 * np.sin(17 * ph + 3 * u)); P = xyz([(a - .8) * np.cos(ph) * (1 + f) + .35 * u ** 2 * flow(.8), (b - .8) * np.sin(ph) * (1 + f), z], -1); C = np.broadcast_to(MOSS, P.shape) * (1 + 3 * f)[..., None]; row = np.round(z / 2.6); C = paint(C, (np.sin(13 * ph + math.pi * (row % 2)) > .72) & (np.abs(z / 2.6 - row) < .20), MOSS * .80); C = paint(C, np.abs(z - 13.4) < .4, MOSS * .5); C = C * (1 - .30 * u ** 3 * noise((n, m), (5, 14), 5))[..., None]; B.grid(P, worn(C, 10, .26))
    v = np.linspace(0, 1, n)[:, None]; w = np.linspace(0, 1, m)[None]; z = 36.6 - 25.0 * v; a, b = np.interp(z, ZS, AS), np.interp(z, ZS, BS); start = np.interp(v, (0, .25, 1), (-.80, .05, .38)); end = 1.5 * math.pi + np.arcsin(np.clip(np.interp(v, (0, .3, .7, 1), (4.8, 3.2, .6, -1.6)) / a, -1, 1)); ph = start + (end - start) * w
    f = v ** .8 * (.55 * np.sin(8 * ph + 1.1 * np.sin(2 * ph) + .3 * flow(.6)) + .26 * np.sin(17 * ph + 2 * v)); d = f + .35 * v ** 2 * (1 + flow(1.)); P = xyz([(a + d) * np.cos(ph) + .5 * v ** 2 * flow(1.1 * v[:, 0].mean()), (b + d) * np.sin(ph), z + .5 * np.sin(3 * ph + 1) * v ** 6], -1); edge = np.minimum(np.minimum(w * (end - start), (1 - w) * (end - start)) * 7.2, (1 - v) * 24)
    C = np.broadcast_to(COAT, P.shape) * (1 + .34 * f)[..., None]; C = paint(C, edge < .75, DARK * 1.5); C = paint(C, np.abs(edge - .95) < .17, COAT * 2.6); C = C * (1 + .5 * v ** 4 * (noise((n, m), (5, 14), 6, False) - .2))[..., None]; C = worn(C, 14, .32); B.grid(P, C, False); B.grid(P - xyz([np.cos(ph), np.sin(ph), 0 * ph], -1) * .35, C * .45, False)


def trunk(B, t, br):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 200, 320; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(33, 56, n)[:, None]; w = (z - 33) / 23; a, b = np.interp(z, ZT, AT), np.interp(z, ZT, BT); x = a * X; front = Y < -.03; grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); f = .035 * np.sin(15 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 5) + .024 * np.sin(12 * w - 2 * np.abs(x) / 7 + 1) + .015 * np.sin(6 * ph + 9 * w)
    lap = x - (z - 45.5) * .75; band = front & (np.abs(lap) < .8) & (z > 40); wrap = (np.abs(z - 43.2 - .10 * x) < 1.75); d = .35 * wrap + .2 * band; P = xyz([a * X * (1 + f) * grow + d * X, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(COAT * 1.1, P.shape) * (1 + 3 * f)[..., None]; C = paint(C, band, DARK * 1.6); C = paint(C, wrap, MOSS * 1.15 * (1 + .30 * np.sin(5 * (z - .10 * x)) + .10 * np.sin(23 * ph))[..., None]); C = paint(C, np.abs(np.abs(z - 43.2 - .10 * x) - 1.75) < .22, DARK * 2); C = paint(C, z > 51.6, SKIN * .55); C = C * (1 - .35 * np.exp(-w * 8))[..., None]; B.grid(P, worn(C, 20, .26))
    # the pale sash with gold edges, and the orange cord with its long ends
    z = np.linspace(-1, 1, 60)[:, None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); g = .09 * np.sin(9 * z + 2.4 * np.sin(2 * ph)); P = xyz([(6.3 + (.75 + g) * k) * X, (4.65 + (.75 + g) * k) * Y, BELT + .4 + 4.1 * z], -1); C = np.broadcast_to(PALE, P.shape) * (1 + 1.8 * g)[..., None]; C = paint(C, np.abs(z) > .80, GOLD); C = paint(C, np.abs(np.abs(z) - .78) < .035, GOLD * .35); B.grid(P, worn(C, 30, .24)); s = np.linspace(0, TAU, 80); B.tube(xyz([7.25 * np.cos(s), 5.6 * np.sin(s), BELT + 2.0 + .25 * np.sin(s)], -1), .42, ORANGE * (.75 + .5 * (np.sin(40 * s) > 0))[:, None], 8); B.ball((.3, -5.8, BELT + 2.0), (1.0, .7, .9), ORANGE * .9, 14); v = np.linspace(0, 1, 26)
    for j, l in ((-1, 8.6), (1, 10.6)): B.tube(xyz([.3 + j * (.25 + .5 * v) + .6 * v ** 2 * flow(1.2 + .3 * j), -5.9 - .9 * np.sin(v * 2.2), BELT + 1.5 - l * v], -1), np.where(v > .86, .62, .36), np.where((v > .84)[:, None], GOLD * .9, ORANGE), 8, .7)


def cape(B, br):
    """The rust brown leather cape: to the points of the shoulders, with a light seam and a white lace in front."""
    n, m = 90, 280; v = np.linspace(0, 1, n)[:, None]; ph = np.linspace(-math.pi / 2 + .10, 1.5 * math.pi - .10, m)[None]; X, Y = np.cos(ph), np.sin(ph); wide = np.abs(X) ** 1.5; q = v * (4.2 + 5.6 * wide + 1.2 * np.clip(Y, 0, 1)); r = 3.3 + np.interp(q, (0, 1.2, 4, 10), (0, 1.0, 3.5, 8.3)); z = 53.3 - np.interp(q, (0, 1.2, 4, 10), (0, 1.0, 2.7, 6.6)); f = .16 * np.sin(7 * ph + q) * v + .07 * np.sin(19 * ph); P = xyz([(r + f) * X, (r * (.92 - .10 * v) + f) * Y, z + .5 * br + .35 * v * np.sin(5 * ph)], -1); long = 4.2 + 5.6 * wide + 1.2 * np.clip(Y, 0, 1); e = (1 - v) * long
    C = np.broadcast_to(RUST, P.shape) * (1 + .5 * f + .25 * np.exp(-((v - .55) / .2) ** 2))[..., None]; C = paint(C, e < .55, PALE * .75); C = paint(C, np.abs(e - .72) < .16, DARK); C = paint(C, np.abs(e - 1.7) < .12, RUST * .4); C = paint(C, (np.abs(e - 2.5) < .28) & (np.sin(13 * ph) > .90), GOLD); C = worn(C, 24, .36); B.grid(P, C, False); B.grid(P - (0, 0, .5), C * .35, False)
    for i in range(3): x = np.linspace(-1, 1, 12); B.tube(xyz([x * 1.0, -4.5 - .45 * i - .3 * (1 - x * x), 51.3 - 1.4 * i + .5 * br + .5 * x * (-1) ** i], -1), .20, PALE * 1.1, 7)
    x = np.linspace(0, 1, 14); B.tube(xyz([.3 + .3 * x, -5.7 - .3 * np.sin(x * 3), 48.4 - 4.2 * x + .5 * br], -1), .26, PALE * 1.1, 7)


def arm(B, s, S, wrist, pole, aim, bend, up, t):
    v, P, _ = limb(S, wrist, pole, 9.7, 9.1); m = 60; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .955; w = v[j][:, None]; ref = ('carried', (0, 1., 0)); f = .05 * np.sin(5 * th + 7 * w + s) + .06 * np.sin(38 * w + 1.8 * np.sin(th + s)) * np.exp(-((w - .5) / .2) ** 2); r = np.interp(w, (0, .10, .28, .5, .75, .90, .955), (2.7, 3.0, 2.8, 2.5, 2.7, 3.2, 3.35)); C = np.broadcast_to(COAT * 1.15, (len(w), m, 3)) * (1 + 2.6 * f)[..., None]; C = paint(C, w > .905, DARK * 1.6); C = paint(C, np.abs(w - .895) < .010, PALE * .5); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .30), m, 1., ref); T = unit(P[-1] - P[-4]); e = P[j][-1]; B.tube([e - T * 2.0, e + T * .04], (2.4, 3.25), DARK * .8, 24)
    i = v > .74; q = v[i]; B.tube(P[i], np.interp(q, (.74, .92, 1), (1.7, 1.45, 1.35)), np.where((np.abs((q * 60) % 1 - .5) < .22)[:, None], PALE * .45, PALE * .75), 16, 1., ref); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


def blade(B, t):
    """A broad curved blade on the back, in a leather loop; the grip has a cord, a dull brass ring and a flat end."""
    a, b = np.array((11.2, 7.2, 62.6)), np.array((-14.2, 8.4, 30.5)); d = unit(b - a); flat = unit(np.array((0, 1., 0)) - d * d[1]); g = np.cross(d, flat); g = g * np.sign(g[0] + 1e-9); long = np.linalg.norm(b - a); ref = ('carried', flat); u = np.linspace(0, 1, 40); wind = .5 + .5 * np.sin(u * 80); B.tube([a + d * 7.6 * q for q in u], .85 + .10 * wind, ORANGE * (.35 + .75 * wind)[:, None], 12, .8, ref); B.tube([a + d * x for x in (-1.6, -1.2, -.2, .3)], (.3, 1.05, 1.1, .7), GOLD * .75, 14, .7, ref); q = np.linspace(-1, 1, 22); B.tube([a + d * (7.8 - .7 * k * k) + g * 2.3 * k for k in q], np.interp(np.abs(q), (0, .8, 1), (.95, .75, .1)), GOLD * .7, 10, .8, ('carried', d))
    n, m = 110, 20; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, m, endpoint=False)[None]; c = np.array([a + d * (8 + (long - 8) * x) + g * 2.6 * math.sin(x * math.pi) for x in u]); edge = np.cos(th); C = np.broadcast_to(STEEL, (n, m, 3)) * (.70 + .55 * (np.abs(edge) > .75) - .22 * np.exp(-(edge / .25) ** 2) + .10 * np.sin(31 * u)[:, None])[..., None]; B.tube(c, np.interp(u, (0, .1, .6, .82, 1), (.95, 1.05, 1.30, 1.15, .06)), worn(C, 90, .16), m, .22, ('carried', g))
    for k in (.24, .56): p = c[int(k * n)]; s = np.linspace(0, TAU, 24); B.tube(np.array([p + g * 1.4 * math.cos(x) + flat * .75 * math.sin(x) + d * .2 * math.sin(2 * x) for x in s]), .42, RUST * .75, 8)


def head(B, at, yaw, nod, blink):
    G = Body(); man_face(G, SKIN * .8, HAIR, blink); hair_mass(G, HAIR, lambda lag: 0, ((4.6, .1, 1.0, .1), (4.0, 2.4, .9, 2.6), (2.5, 3.3, .95, 3.8), (0, 3.4, 1.3, 4.0), (-3, 3.3, 2.2, 3.4), (-6, 2.6, 2.8, 2.2), (-7.5, .15, 3.0, .15)), 2.9)
    # the straw hat: rings of plaited straw on a shallow dome, a worn brim, a dark lining and a chin cord
    n, m = 120, 300; v = np.linspace(0, 1, n)[:, None]; ph = np.linspace(0, TAU, m, endpoint=False)[None]; r = 9.4 * v; z = 6.7 - np.interp(v, (0, .08, .25, .5, .75, .92, 1), (0, .10, .65, 2.0, 3.8, 5.3, 5.9)); rag = v ** 14 * (.30 * np.sin(37 * ph) + .25 * np.sin(23 * ph + 1) + .35 * np.sin(5 * ph)); ring = np.abs((v * 11) % 1 - .5); plait = np.sin(np.round(v * 11) * math.pi + 46 * ph * (.35 + .65 * v)); d = .10 * (ring < .33) + .07 * plait * (v > .08); P = xyz([(r + rag) * np.cos(ph), (r + rag) * np.sin(ph), z + d + .35 * np.sin(2 * ph + .6) * v ** 2], -1); C = np.broadcast_to(STRAW, P.shape) * (1 + .28 * plait - .42 * (ring > .40))[..., None]; spot = noise((n, m), (6, 9), 8); C = C * (1 - .60 * np.clip(spot, 0, 1)[..., None] * np.array((1., .72, .95))); C = paint(C, v > .965, STRAW * .45); G.grid(P, worn(C, 80, .30)); G.grid(P - (0, 0, .45), np.broadcast_to(DARK * 1.4, P.shape))
    for s in (-1, 1): x = np.linspace(0, 1, 16); G.tube(xyz([s * (3.7 * (1 - x ** 3)), -.8 - 1.6 * x, 1.5 - 6.6 * x], -1), .20, ORANGE * .6, 6)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * .88, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t - .5); [boots(B, k) for k in (-1, 1)]; skirt(B, t); trunk(B, t, br); cape(B, br); blade(B, t)
    SL, SR = np.array((8.3, .3, 47.6 + .45 * br)), np.array((-8.3, .3, 47.6 + .45 * br)); arm(B, -1, SR, np.array((-13.4 - .2 * idle, -2.0 + .3 * idle, 30.4 + .3 * br)), np.array((-.25, 1, 0)), np.array((-.08, -.22, -.97)), .24 + .03 * idle, np.array((-1., -.25, .1)), t)
    arm(B, 1, SL, np.array((13.4 + .2 * idle, -2.0 + .3 * idle, 30.4 + .3 * br)), np.array((.25, 1, 0)), np.array((.08, -.22, -.97)), .24 + .03 * idle, np.array((1., -.25, .1)), t)
    head(B, np.array((0, -.9, 55.6 + .5 * br)), .05 * math.sin(TAU * 2 * t), -.05 + .025 * math.sin(TAU * 2 * t), False); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.4, tall=1.16)
