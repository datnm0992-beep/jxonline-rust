"""Đệ tử Côn Lôn (昆仑护法), the swordsman in Ba Lăng Huyện, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a bright blue long robe with full sleeves, a wide white collar over a pale shirt, white cuffs, a white belt with two
long ends, a white hem, a slit at the right side over grey-brown trousers, white leg wraps, tied up black hair, a sword on the back.
Both arms hang relaxed. He only breathes.
  tools/art/art draft kun-lun-di-zi-st         a fast look next to the original
  tools/art/art render kun-lun-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.90, (.88, .94, .92)
BLUE, DEEP, WHITE, CREAM, DUN, NAVY, GOLD, HAIR, SKIN = map(np.array, ((.012, .205, .300), (.006, .060, .095), (.560, .560, .565), (.560, .530, .400), (.290, .240, .170), (.030, .050, .100), (.620, .370, .040), (.034, .031, .034), (.600, .370, .245)))
Z1, A1, B1 = np.array([(45.4, 6.0, 4.6), (48, 6.3, 4.8), (52, 7.6, 5.5), (55.5, 8.2, 5.6), (58, 7.6, 4.9), (59.6, 5.6, 4.0), (60.8, 3.9, 3.4), (62, 2.9, 2.9), (63.6, 2.6, 2.6)]).T      # the chest
Z2, A2, B2 = np.array([(12.4, 9.0, 7.0), (22, 8.4, 6.4), (34, 7.4, 5.5), (42, 6.4, 4.8), (47.2, 5.9, 4.5)]).T                                                                  # the robe
BELT = 46.6; SLIT = -math.pi / 2 - .62
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Dun trousers that go into white wraps with a dark cord, a white shoe with a dark blue front and sole."""
    H, A = np.array((k * 2.7, .3, 40.0)), np.array((k * 5.6, .3, 3.4)); v, P, _ = limb(H, A, np.array((k * .3, -1, 0)), 18.4, 18.4); m = 64; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .80; w = v[j][:, None]
    f = .05 * np.sin(5 * th + 7 * w + k) + .05 * np.sin(44 * w + 1.9 * np.sin(th + k)) * np.exp(-((w - .70) / .10) ** 2); C = np.broadcast_to(DUN, (len(w), m, 3)) * (1 + 2.8 * f)[..., None]; B.tube(P[j], np.interp(w, (0, .3, .6, .72, .77, .80), (2.6, 2.7, 2.8, 2.9, 2.6, 2.1)) * (1 + f), worn(C, 60 + k, .30), m, 1., side)
    j = v > .74; w = v[j][:, None]; wrap = np.sin(w * 130 + 1.2 * np.sin(th + k)); C = np.broadcast_to(WHITE, (j.sum(), m, 3)) * (.92 + .14 * wrap)[..., None]; cross = np.minimum(np.abs(np.sin(24 * w + th)), np.abs(np.sin(24 * w - th))) < .10; C = paint(C, cross, WHITE * .55); C = C * (1 - .30 * ease((w - .88) / .12))[..., None]; B.tube(P[j], np.interp(w, (.74, .82, .92, 1), (2.7, 2.7, 2.3, 2.5)) * (1 + .02 * wrap), worn(C, 66 + k, .26), m, 1., side)
    R = rot(k * .25, 0); u = np.linspace(0, 1, 50); y = 3.0 - 11.2 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.9, 2.8, 3.0, 2.0, 1.4, 1.0, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.3, 1.8, 1.95, 2.1, 2.25, 1.6, .15)); up = np.sin(th); q = u[:, None]
    z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 2.4; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(WHITE, Q.shape); C = paint(C, (up < .12) | (q > .80 + .05 * np.cos(2 * th)), NAVY * 1.3); C = paint(C, (np.abs(np.cos(th)) < .10) & (up > 0) & (q > .35) & (q < .82), NAVY * 1.8); C = paint(C, up < -.6, NAVY * .8 + .03); B.grid(Q @ R.T + A, worn(C, 68 + k, .22))


def robe(B, t, br, roll):
    at = np.array([0, 0, BELT]); body = lambda P: turn(P, at, 0, roll); flow = lambda lag: math.sin(TAU * 2 * t - lag)
    n, m = 220, 420; v = np.linspace(0, 1, n)[:, None]; w = np.linspace(0, 1, m)[None]; z = 47 - 34.4 * v; gap = .06 + .46 * v ** .9; ph = SLIT + gap * .55 + w * (TAU - gap); X, Y = np.cos(ph), np.sin(ph); a, b = np.interp(z, Z2, A2), np.interp(z, Z2, B2); lift = v ** 2 * (.5 + .6 * flow(1.)) * np.exp(-np.minimum(w, 1 - w) * 9)                         # the skirt, open at the slit
    f = v ** .75 * (.052 * np.sin(9 * ph + 1.3 * np.sin(2 * ph) + .25 * flow(.6)) + .026 * np.sin(21 * ph + 3 * v) + .012 * np.sin(40 * ph)) + .035 * np.sin(25 * ph + 2 * np.sin(3 * ph)) * np.exp(-v * 9); wind = v ** 2 * .6 * np.sin(TAU * 2 * t - 1.4 * v); P = xyz([(a + lift) * X * (1 + f) + wind, (b + lift) * Y * (1 + f), z + .35 * np.sin(4 * ph + 1) * v ** 6], -1)
    edge = np.minimum(w, 1 - w) * (TAU - gap) * (a + b) / 2; C = np.broadcast_to(BLUE, P.shape) * (1 + 3.6 * f)[..., None]; cloud = np.sin(13 * ph + 2.2 * np.sin(z * .55)) * np.sin(z * .95 + 1.6 * np.sin(5 * ph)); C = C * (1 + .16 * (np.abs(cloud - .42) < .10))[..., None]; band = (z < 15.4) | (edge < 1.05); C = paint(C, band, WHITE * .88 * (1 + 1.5 * f)[..., None]); C = paint(C, (np.abs(z - 15.75) < .24) & (edge > 1.05) | (np.abs(edge - 1.25) < .17) & (z > 15.4), DEEP)
    C = paint(C, (np.abs(z - 14.0) < .30) & (np.sin(44 * ph) > .1) & (edge > 1.3), WHITE * .58); C = C * (1 - .34 * v ** 4 * (.4 + .7 * noise((n, m), (5, 18), 5, False)))[..., None]; B.grid(P, worn(C, 10, .26), False); B.grid(P * (.955, .945, 1), C * .30, False)
    n, m = 210, 360; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda q: np.sign(q) * np.abs(q) ** .92; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); z = np.linspace(45.4, 63.6, n)[:, None]; w = (z - 45.4) / 18.2; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.03
    left = x - np.interp(z, (46, 49.8, 61), (-3.4, -1.6, 4.0)); right = -np.interp(z, (49.8, 61), (1.4, 3.9)) - x; dist = np.maximum(left, right); shirt = front & (dist < 0) & (z > 49.8); collar = front & ~shirt & (((left >= 0) & (left < 2.0)) | ((right >= 0) & (right < 1.7) & (left < 0))) | ~front & (z > 59.4) & (z < 62); neck = front & (np.abs(x) < (z - 58.6) * .9) | (z > 62)
    f = (.050 * np.sin(z * 1.3 + .5 + .3 * x) * np.exp(-((z - 50.5) / 3.6) ** 2)) + .045 * np.sin(21 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 8) + .018 * np.sin(5 * ph + 9 * w); f = np.where(neck, 0, f); grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); d = .34 * collar - .30 * shirt - .3 * neck; P = xyz([a * X * (1 + f) * grow + d * X, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(BLUE, P.shape) * (1 + 3.4 * f)[..., None]; C = paint(C, np.abs(np.cos(ph)) > .9994, DEEP); C = paint(C, shirt, CREAM * (1 + .10 * np.sin(5 * x + .4 * z))[..., None]); C = paint(C, shirt & (np.abs(x - .15) < .16), CREAM * .4); C = paint(C, shirt & (np.abs(x - .15) < 1.0) & (np.abs((z - 51.2) % 2.5 - 1.2) < .24), CREAM * .45); C = paint(C, collar, WHITE); C = paint(C, collar & front & (np.abs(left - 1.0) < .13), WHITE * .62); C = paint(C, front & ((np.abs(left - 2.15) < .18) | (np.abs(right - 1.85) < .16) & (left < 0) & (z > 49.8)), DEEP); C = paint(C, collar & (dist < .16) & front, WHITE * .35); C = worn(C, 20, .24); C = paint(C, neck, SKIN * .9); B.grid(body(P), C)
    ph = np.linspace(0, TAU, 240, endpoint=False)[None]; z = np.linspace(-1, 1, 40)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); g = .08 * np.sin(6 * z + 2.5 * np.sin(2 * ph)); P = xyz([(6.0 + (.75 + g) * k) * np.cos(ph), (4.55 + (.75 + g) * k) * np.sin(ph), BELT + 1.6 * z], -1); C = np.broadcast_to(WHITE, P.shape) * (1 + 1.8 * g)[..., None]; C = paint(C, np.abs(np.abs(z) - .62) < .06, WHITE * .5); B.grid(P, worn(C, 30, .18)); B.ball((5.2, -3.4, BELT), (1.15, .8, 1.0), WHITE, 12)
    v = np.linspace(0, 1, 40)
    for j, l in ((0, 15.0), (1, 18.5)): y = -3.6 - 2.6 * v ** .8 + .5 * v ** 2 * flow(1.1 + .4 * j); q = v[:, None]; th = np.linspace(0, TAU, 20, endpoint=False)[None]; B.tube(xyz([4.9 + 1.9 * j + (.5 + .4 * j) * v + .7 * v ** 2 * flow(1.3 + .5 * j), y + .5 * j, BELT - .5 - l * v], -1), np.interp(q, (0, .08, .5, 1), (.45, .60, .70, .85)) * np.ones((1, 20)), worn(WHITE * (.95 + .12 * np.sin(17 * q + 2 * j) - .45 * (np.abs(q - .93) < .012))[..., None] * np.ones((40, 20, 1)), 33 + j, .16), 20, .26)


def arm(B, s, S, wrist, pole, aim, bend, up, t):
    """A full blue sleeve, wide at the shoulder and gathered on the lower arm, then a long white cuff."""
    v, P, _ = limb(S, wrist, pole, 10.8, 10.1); m = 64; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .80; w = v[j][:, None]; flow = math.sin(TAU * 2 * t - 1 + s); T = P[-1] - P[-4]; T /= np.linalg.norm(T); ref = ('carried', (0, 1., 0)); r = np.interp(w, (0, .07, .20, .42, .58, .70, .765, .80), (1.9, 2.8, 3.2, 3.0, 2.95, 3.05, 2.6, 1.9))
    f = .06 * np.sin(5 * th + 5 * w + .3 * flow) * np.clip(w * 2, 0, 1) + .065 * np.sin(42 * w + 1.8 * np.sin(th + s)) * np.exp(-((w - .52) / .13) ** 2) + .05 * np.sin(13 * th + 3 * w) * np.exp(-((w - .77) / .05) ** 2) + .05 * np.sin(11 * th) * np.exp(-(w / .10) ** 2); C = np.broadcast_to(BLUE, (len(w), m, 3)) * (1 + 3.4 * f)[..., None]; B.tube(P[j], r * (1 + f), worn(C, 40 + s, .24), m, 1., ref)
    j = (v > .74) & (v < .965); w = v[j][:, None]; wrap = np.sin(w * 150 + 1.1 * np.sin(th)); C = np.broadcast_to(WHITE, (len(w), m, 3)) * (.95 + .13 * wrap)[..., None]; C = paint(C, w > .945, WHITE * .5); B.tube(P[j], np.interp(w, (.74, .80, .965), (2.0, 1.95, 1.65)) * (1 + .02 * wrap), worn(C, 44 + s, .16), m, 1., ref); B.tube(P[v > .9], np.interp(v[v > .9], (.9, 1), (1.4, 1.25)), SKIN, 16, 1., ref); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


KNOT = np.random.default_rng(8).random((210, 5))


def head(B, at, yaw, nod, t):
    """The hair is combed up to a small knot with a white band; some thin locks fall in front of the ears."""
    G = Body(); man_face(G, SKIN, HAIR * .8, False, .35); ears(G, SKIN); sw = lambda lag: math.sin(TAU * 2 * t - lag); T0 = np.array((0, 1.8, 5.2))
    line = lambda a: np.interp(np.abs(a), (0, .45, .72, .92, 1.08, 1.30, 1.55, 1.9, 2.4, math.pi), (3.3, 3.2, 2.6, 1.5, .2, -.9, 1.1, -1.8, -3.4, -3.8)); shell = lambda a, z, o: xyz([np.sin(a) * (3.3 + o) * np.sqrt(np.clip(1 - ((z - .2) / (5.35 + o)) ** 2, .02, 1)), .40 - np.cos(a) * (3.95 + o) * np.sqrt(np.clip(1 - ((z - .2) / (5.35 + o)) ** 2, .02, 1)), z], -1)
    n, m = 90, 260; a = np.linspace(-math.pi, math.pi, m, endpoint=False)[None]; v = np.linspace(0, 1, n)[:, None]; z = 5.45 + (line(a) - 5.45) * v; g = strands(a * 1.6, 1.5 * v); G.grid(shell(a, z, .05 + .08 * g + .22 * np.sin(math.pi * v) ** .6), HAIR * (1 + .42 * g)[..., None]); v = np.linspace(0, 1, 16)
    for i, q in enumerate(KNOT[:160]): a = -math.pi + TAU * (i + q[0]) / 160; z = line(a) - .15 + (5.5 - line(a)) * v ** .85; G.tube(shell(a + .10 * (q[1] - .5) * np.sin(v * 3), z, .18 + .28 * q[2]), np.interp(v, (0, .15, 1), (.06, .26, .20)) * (.7 + .6 * q[3]), HAIR * (.6 + 2.6 * q[4] ** 2.2), 6)
    G.tube([T0 + (0, 0, -.8), T0, T0 + (0, .15, .8)], (1.55, 1.35, 1.25), WHITE * .85, 20, 1., ('carried', (1, 0, 0)))
    for i, q in enumerate(KNOT[160:]): a = i * 2.4; o = 1.15 * math.sqrt(q[0]); u = np.linspace(0, 1, 14); G.tube(xyz([math.cos(a) * o * (1 + .55 * np.sin(u * 3)), 1.9 + math.sin(a) * o * (1 + .55 * np.sin(u * 3)) + 1.1 * u, 5.6 + 1.7 * np.sin(u * 1.7) - .5 * o * u], -1), np.interp(u, (0, .5, 1), (.42, .52, .22)), HAIR * (.7 + 1.8 * q[4]), 7)
    for s in (-1, 1):
        for q in KNOT[:9]: G.tube(xyz([s * (3.05 + .35 * q[0] + .4 * np.sin(v * 2.4)) + .35 * sw(1 + q[1]) * v ** 2, -1.3 - .8 * q[2] - .2 * v, 2.6 - (5.0 + 2.4 * q[3]) * v], -1), np.interp(v, (0, .3, 1), (.14, .22, .03)), HAIR * (.7 + 1.4 * q[4]), 6)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * (1, 1, .95), yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); roll = .010 * math.sin(TAU * 2 * t); at = np.array([0, 0, BELT])
    for k in (-1, 1): leg(B, k, t)
    robe(B, t, br, roll); back_sword(B, (9.6, 6.2, 71.5 + .4 * br), (-6.2, 6.4, 33.6 + .2 * br), np.array((.230, .095, .026)), GOLD * .85, np.array((.110, .085, .070)), np.array((.050, .330, .170)), 1.15, 8.5)
    for s in (-1, 1):
        S = turn(np.array([[s * 7.6, .2, 56.6 + .4 * br]]), at, 0, roll)[0]; idle = .35 * math.sin(TAU * 2 * t - .5 + s * .4); arm(B, s, S, np.array((s * 12.2 + .4 * idle, -1.5 + .5 * idle, 36.2 + .4 * br)), np.array((s * .4, 1, 0)), np.array((s * .08, -.18, -1.)), .27 + .04 * idle, np.array((s * 1., -.25, 0)), t)
    top = turn(np.array([[0, -.3, 62.4 + .5 * br]]), at, 0, roll)[0]; B.tube([top - (0, -.4, 3), top, top + (0, -.2, 2.6)], (2.5, 2.3, 2.2), SKIN * .84, 16); head(B, top + (0, -.8, 4.5), .03 * math.sin(TAU * 2 * t), -.12 + .02 * math.sin(TAU * 2 * t), t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.4, tall=1.045)
