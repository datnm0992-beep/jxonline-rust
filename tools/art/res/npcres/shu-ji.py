"""Thư ký (书记), the clerk near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a young servant with two knots of brown hair and a violet band on the forehead; a white jacket with short wide sleeves
and dark green edges that cross on the chest; a violet belt; khaki trousers to the knee, pale green leg wraps, black slippers with pale socks. He only breathes.
  tools/art/art draft shu-ji-st         a fast look next to the original
  tools/art/art render shu-ji-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.68, (.95, .97, .95)
WHITE, GREEN, KHAKI, STRIPE, WRAP, VIOLET, BLACK, SOCK = map(np.array, ((.470, .470, .460), (.022, .075, .025), (.270, .205, .085), (.190, .138, .050), (.150, .270, .165), (.200, .085, .280), (.018, .017, .018), (.560, .480, .300)))
SKIN, HAIR = np.array((.600, .370, .290)), np.array((.060, .042, .012))
BELT = 35.4
ZT, AT, BT = np.array([(33, 6.3, 4.9), (36, 6.2, 4.8), (40, 6.8, 5.2), (45, 7.6, 5.4), (47.4, 7.0, 4.8), (49.2, 5.0, 4.0), (50.6, 3.1, 3.1), (52, 2.5, 2.6), (56, 2.2, 2.3)]).T
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Trousers to below the knee, a wrapped calf and a slipper."""
    H, A = np.array((k * 3.1, .2, 33.5)), np.array((k * 5.9, .9 - .7 * k, 3.4)); v, P, _ = limb(H, A, np.array((k * .2, -1, 0)), 15.2, 15.2); m = 96; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k); j = v < .57; w = v[j][:, None]; f = .050 * np.sin(5 * th + 6 * w + k + .2 * flow) * (.4 + w) + .030 * np.sin(11 * th - 5 * w) + .026 * np.sin(40 * w + 1.9 * np.sin(th + k)) * np.exp(-((w - .08) / .12) ** 2); r = np.interp(w, (0, .12, .3, .5, .57), (3.7, 3.8, 3.6, 3.5, 3.4)); C = np.broadcast_to(KHAKI, (len(w), m, 3)) * (1 + 3 * f)[..., None]; C = paint(C, np.abs(((th * 13 / TAU) % 1) - .5) < .10, STRIPE); C = paint(C, w > .545, STRIPE * .7); C = C * (1 - .30 * np.exp(-((np.cos(th) * k + 1) / .45) ** 2))[..., None]; B.tube(P[j], r * (1 + f), worn(C, 60 + k, .30), m, 1., side)
    e = P[j][-1]; B.tube([e + (0, 0, 1.6), e - (0, 0, .02)], (2.9, 3.3), STRIPE * .3, 24)
    i = v > .5; q = v[i][:, None]; wrap = q * 34 + th / TAU; edge = np.abs((wrap % 1) - .5) > .42; bulge = .10 * np.abs(np.sin(wrap * math.pi)); C = np.broadcast_to(WRAP, (len(q), m, 3)) * (.82 + 2.2 * bulge)[..., None]; C = paint(C, edge, WRAP * .45); C = paint(C, q > .955, SOCK); B.tube(P[i], np.interp(q, (.5, .66, .85, 1), (2.3, 2.5, 1.95, 1.75)) * (1 + bulge), worn(C, 64 + k, .24), m, 1., side)
    R = rot(k * .34, 0); n = 50; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, 40, endpoint=False)[None]; up = np.sin(th); y = 2.4 - 9.4 * u; top = np.interp(u, (0, .06, .2, .45, .75, .93, 1), (.1, 2.3, 2.4, 1.7, 1.2, .9, .1)); h = np.interp(u, (0, .06, .3, .7, .9, 1), (.1, 1.5, 1.75, 2.0, 1.6, .2)); Q = xyz([h[:, None] * np.cos(th), y[:, None] + 0 * th, np.where(up > 0, up * top[:, None], up * .85) - 2.55], -1); C = np.broadcast_to(BLACK * 1.4, Q.shape); C = paint(C, (up > .55) & (u[:, None] > .12) & (u[:, None] < .56), SOCK * .9); C = paint(C, up < -.75, SOCK * .4); B.grid(Q @ R.T + A, worn(C, 68 + k, .16))


def jacket(B, t, br):
    n, m = 220, 340; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(33.4, 56, n)[:, None]; a, b = np.interp(z, ZT, AT), np.interp(z, ZT, BT); x = a * X; front = Y < -.03; w = (z - 33.4) / 22; grow = 1 + .018 * br * np.exp(-((z - 43) / 5) ** 2)
    puff = .07 * np.exp(-((z - 38.6) / 1.8) ** 2); f = .050 * np.sin(14 * ph + 2 * np.sin(3 * ph)) * np.exp(-((z - 36) / 3) ** 2) + .026 * np.sin(.8 * z - 2 * np.abs(x) / 7 + 1) + .018 * np.sin(6 * ph + 9 * w); s = np.where(x > 0, 1, -1); line = (z - 43.2) * .50; vee = np.abs(x) - line; low = front & (z <= 43.4) & (np.abs(x - (z - 43.2) * .62) < .62) & (z > 36.4); rim = front & (np.abs(vee - .45) < .66) & (z > 43.0) & (z < 51.2); skin = front & (vee < -.1) & (z > 43.2); P = xyz([a * X * (1 + f + puff) * grow, b * Y * (1 + f + puff) * (1 + 1.6 * (grow - 1)) - .28 * (rim | low) + .30 * skin, z + .45 * br * np.clip(w * 1.5, 0, 1)], -1)
    C = np.broadcast_to(WHITE, P.shape) * (1 + 3.0 * f)[..., None]; C = paint(C, skin | (z > 51.0), SKIN * (1 - .25 * np.exp(-(x / .5) ** 2))[..., None]); C = paint(C, rim | low, GREEN); C = paint(C, (~front) & (z > 49.4) & (z < 51.2), GREEN); B.grid(P, worn(C, 20, .20))
    z = np.linspace(-1, 1, 44)[:, None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); g = .09 * np.sin(8 * z + 2.4 * np.sin(2 * ph)); P = xyz([(6.0 + (.8 + g) * k) * X, (4.6 + (.8 + g) * k) * Y, BELT + 1.05 * z + .2 * np.sin(ph)], -1); C = np.broadcast_to(VIOLET, P.shape) * (1 + 2.6 * g)[..., None]; B.grid(P, worn(C, 30, .22))
    v = np.linspace(0, 1, 40); u = np.linspace(-1, 1, 14)[None]; sway = lambda q: math.sin(TAU * 2 * t - q)      # both belt ends hang at the right hip
    for j, (x0, long) in enumerate(((-6.2, 7.6), (-5.1, 5.8))): c = xyz([x0 - .5 * v + .35 * v ** 2 * sway(1. + j), -3.4 - .9 * np.sin(v * 2) + .3 * j, BELT - .6 - long * v], -1); d = np.array((.55, -.6, 0)) * (.9 + .3 * j); P = c[:, None] + u[..., None] * d + xyz([0 * u, .16 * np.sin(4 * u + 5 * v[:, None]), 0 * u], -1); C = np.broadcast_to(VIOLET * 1.15, P.shape) * (1 + .25 * np.sin(4 * u + 5 * v[:, None]))[..., None]; B.grid(P, worn(C, 34 + j, .2), False)


def arm(B, s, S, wrist, aim, bend, up, t):
    v, P, _ = limb(S, wrist, np.array((s * .25, 1, 0)), 9.6, 9.3); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; ref = ('carried', (0, 1., 0)); i = v > .2; q = v[i]; B.tube(P[i], np.interp(q, (.2, .42, .52, .62, .8, .94, 1), (1.8, 1.7, 1.55, 1.7, 1.4, 1.15, 1.15)), worn(np.broadcast_to(SKIN, (int(i.sum()), 24, 3)), 44 + s, .10), 24, 1., ref)
    j = v < .47; w = v[j][:, None]; f = .055 * np.sin(5 * th + 9 * w + s) + .035 * np.sin(26 * w + 1.8 * np.sin(th + s)); r = np.interp(w, (0, .06, .14, .28, .42, .47), (1.6, 2.4, 2.7, 2.8, 2.75, 2.6)); C = np.broadcast_to(WHITE, (len(w), m, 3)) * (1 + 3 * f)[..., None]; C = paint(C, w > .425, GREEN); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .20), m, 1., ref); T = unit(P[j][-1] - P[j][-4]); e = P[j][-1]; B.tube([e - T * 2.0, e + T * .04], (1.9, 2.5), WHITE * .25, 24)
    T = unit(P[-1] - P[-4]); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


CAPROWS = ((5.9, .1, .9, .1), (5.3, 2.1, .8, 2.4), (3.6, 3.35, .9, 3.9), (1.6, 3.55, 1.2, 4.1), (0, 3.4, 1.8, 3.4), (-1.3, 2.9, 2.3, 2.6), (-2.2, 1.8, 2.6, 1.6), (-2.6, .1, 2.7, .1))


def head(B, at, yaw, nod, blink, t):
    sway = lambda lag: .3 * math.sin(TAU * 2 * t - lag); G = Body(); man_face(G, SKIN, HAIR, blink, 0.); hair_mass(G, HAIR, sway, CAPROWS, 3.4); locks(G, HAIR * 1.7, sway, 130, 7, 3.2, .4, 1.40); s = np.linspace(0, TAU, 80, endpoint=False)
    z = np.linspace(-1, 1, 18)[:, None]; ph = s[None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); g = .05 * np.sin(6 * z + 3 * np.sin(2 * ph)); P = xyz([(3.55 + (.55 + g) * k) * np.cos(ph), .8 + (4.55 + (.50 + g) * k) * np.sin(ph), 2.35 + .85 * z - .35 * np.sin(ph)], -1); G.grid(P, worn(np.broadcast_to(VIOLET * 1.5, P.shape) * (1 + 3 * g)[..., None], 80, .22))
    for x in (-1, 1):                                                                                             # a knot: hair wound round itself, with a short loose end
        c = np.array((x * 2.15, 1.0, 6.1)); n = 60; u = np.linspace(0, 1, n)[:, None]; th = np.linspace(0, TAU, 60, endpoint=False)[None]; tw = np.sin(5 * th + 9 * u * x); r = np.interp(u, (0, .12, .35, .6, .85, 1), (1.3, 1.75, 2.0, 1.7, .95, .05)) * (1 + .07 * tw); lean = x * .75 * u; P = xyz([c[0] + r * np.cos(th) + lean, c[1] + r * np.sin(th), c[2] - 1.3 + 4.5 * u + 0 * th], -1); G.grid(P, np.broadcast_to(HAIR, P.shape) * (1.15 + .75 * tw)[..., None]); q = np.linspace(0, TAU, 24); G.tube(xyz([c[0] + 1.75 * np.cos(q), c[1] + 1.75 * np.sin(q), np.full(24, c[2] - .75)], -1), .26, VIOLET * .8, 7)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * .92, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t - .5); [leg(B, k, t) for k in (-1, 1)]; jacket(B, t, br)
    for s in (1, -1): arm(B, s, np.array((s * 7.0, .3, 46.2 + .4 * br)), np.array((s * (10.6 + .2 * idle), -2.2 + .3 * idle, 28.2 + .3 * br)), np.array((s * .04, -.22, -.97)), .22 + .03 * idle, np.array((s, -.25, .1)), t)
    head(B, np.array((0, -.7, 55.4 + .45 * br)), .07 * math.sin(TAU * 2 * t), -.04 + .025 * math.sin(TAU * 2 * t), False, t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.5, tall=1.08)
