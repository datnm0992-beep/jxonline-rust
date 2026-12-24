"""Bé gái Tiểu Ngư (小鱼), the fisher girl near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a girl with black hair and two plaits before the shoulders, a white cloth with blue waves round the shoulders, a loose yellow
jacket with long sleeves, dark flowers and a pointed hem, wide grey brown patched trousers with worn hems, bare feet, and a red tassel at the left hip.
She only breathes.
  tools/art/art draft xiao-yu-st         a fast look next to the original
  tools/art/art render xiao-yu-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.66, (1.13, 1.14, 1.16)
YELLOW, OCHRE, CLOTH, WAVE, WOOL, PATCH, RED, BLACK = map(np.array, ((.430, .290, .050), (.200, .115, .025), (.450, .445, .405), (.110, .130, .165), (.155, .110, .078), (.260, .195, .145), (.300, .022, .016), (.022, .020, .020)))
SKIN, HAIR = np.array((.660, .400, .290)), np.array((.034, .031, .033))
ZT, AT, BT = np.array([(24, 7.3, 5.6), (30, 6.5, 5.1), (36, 6.3, 4.9), (42, 6.9, 5.1), (46.5, 7.2, 4.9), (49, 5.4, 4.1), (50.4, 3.2, 3.1), (52, 2.3, 2.4), (56, 2.0, 2.1)]).T
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Wide trousers of patched wool with a worn hem, and a bare foot."""
    H, A = np.array((k * 3.0, .2, 28.5)), np.array((k * 5.6, .9 - .9 * k, 3.6)); v, P, _ = limb(H, A, np.array((k * .2, -1, 0)), 12.7, 12.4); m = 96; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k); j = v < .93; w = v[j][:, None]; low = ease((w - .25) / .5); f = .058 * np.sin(5 * th + 5 * w + k + .3 * flow) * (.4 + low) + .032 * np.sin(12 * th - 5 * w) + .022 * np.sin(30 * w + 1.9 * np.sin(th + k)) * (1 - low); r = np.interp(w, (0, .15, .45, .75, .93), (3.5, 3.5, 3.2, 3.6, 4.3)); rag = .10 * np.sin(23 * th + 2 * np.sin(5 * th)) * ease((w - .84) / .09)
    a, b = th * 7 / TAU * 1.0, w * 9; tile = np.sin(np.floor(a) * 12.9 + np.floor(b + .5 * (np.floor(a) % 2)) * 4.7 + k); seam = (np.abs((a % 1) - .5) > .46) | (np.abs(((b + .5 * (np.floor(a) % 2)) % 1) - .5) > .45); C = np.broadcast_to(WOOL, (len(w), m, 3)) * (1 + 3 * f + .16 * tile)[..., None]; C = paint(C, tile > .62, PATCH * .8) * (1 + f)[..., None]; C = paint(C, seam, WOOL * .55); C = paint(C, w > .915, PATCH * 1.2); C = C * (1 - .28 * np.exp(-((np.cos(th) * k + 1) / .45) ** 2))[..., None]; B.tube(P[j], r * (1 + f + rag), worn(C, 60 + k, .32), m, 1., side)
    i = v > .78; B.tube(P[i], np.interp(v[i], (.78, .92, 1), (2.0, 1.45, 1.5)), SKIN * .92, 16, 1., side); R = rot(k * .28, 0); n = 50; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, 40, endpoint=False)[None]; up = np.sin(th); y = 2.0 - 8.6 * u; top = np.interp(u, (0, .06, .2, .45, .75, .93, 1), (.1, 1.9, 2.6, 1.7, 1.0, .75, .1)); h = np.interp(u, (0, .06, .3, .7, .9, 1), (.1, 1.2, 1.35, 1.9, 1.75, .3)); Q = xyz([h[:, None] * np.cos(th), y[:, None] + 0 * th, np.where(up > 0, up * top[:, None], up * .8) - 2.8], -1); C = np.broadcast_to(SKIN * .95, Q.shape); toes = (u[:, None] > .82) & (np.abs(((np.cos(th) * 2.5) % 1) - .5) > .40) & (up > 0); C = paint(C, toes, SKIN * .5); C = paint(C, up < -.3, SKIN * .45); B.grid(Q @ R.T + A, worn(C, 68 + k, .12))


def jacket(B, t, br):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 230, 340; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); v = np.linspace(0, 1, n)[:, None]; low = 26.0 - 3.4 * np.exp(-((X + .10) / .42) ** 2) * (Y < 0) + .4 * np.sin(5 * ph); z = low + (56 - low) * v; a, b = np.interp(z, ZT, AT), np.interp(z, ZT, BT); u = np.clip((38 - z) / 14, 0, 1); f = u * (.050 * np.sin(8 * ph + 1.1 * np.sin(2 * ph) + .3 * flow(.5)) + .022 * np.sin(17 * ph)) + .026 * np.sin(.75 * z - 2 * np.abs(X) + 1) * (z < 46) + .016 * np.sin(6 * ph + .3 * z); grow = 1 + .018 * br * np.exp(-((z - 43) / 5) ** 2); x = a * X; front = Y < -.05; P = xyz([x * (1 + f) * grow + .35 * u ** 2 * flow(.8), b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + .25 * u ** 2 * Y * (1 + flow(1.)), z + .4 * br * np.clip((z - 34) / 16, 0, 1)], -1)
    C = np.broadcast_to(YELLOW, P.shape) * (1 + 3.4 * f)[..., None]; flower = np.zeros(P.shape[:2], bool)
    for x0, z0, r0 in ((-1.6, 31.2, 1.75), (1.9, 29.6, 1.45), (-.2, 27.0, 1.25)): q = np.hypot(x - x0, z - z0) / r0; ang = np.arctan2(z - z0, x - x0); flower |= front & (q < .62 + .38 * np.abs(np.cos(2.5 * ang))) & (q > .30)
    stem = front & (np.abs(z - 29.3 - .5 * x - .5 * np.sin(1.6 * x)) < .22) & (np.abs(x) < 3.4); C = paint(C, flower | stem, BLACK * 1.8); C = paint(C, front & (np.abs(x - 1.9 - .10 * (z - 36)) < .16) & (z < 46), OCHRE * .6); C = paint(C, v < .022, OCHRE * .7); C = paint(C, np.abs(z - low - 1.5) < .16, OCHRE); C = paint(C, np.abs(z - 33.6 - .25 * np.sin(ph)) < .55, YELLOW * .55); C = paint(C, z > 50.6, SKIN * .92); C = worn(C, 14, .26); B.grid(P, C); B.grid(P[:120] * (.94, .94, 1), C[:120] * .3)
    # the white cloth with blue waves: round the neck, wide on the shoulders, longer at the back
    n, m = 100, 300; v = np.linspace(0, 1, n)[:, None]; wide = np.abs(X[:, ::1]) ** 1.4; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); wide = np.abs(X) ** 1.4; long = 7.0 + 3.4 * wide + 1.6 * np.clip(Y, 0, 1); q = v * long; fold = .16 * np.sin(7 * ph + .8 * q) * v + .10 * np.sin(1.9 * q + 2 * np.sin(2 * ph)); r = 2.7 + np.interp(q, (0, 1.5, 4, 9), (0, 1.6, 4.4, 7.4)) - 2.0 * v * np.abs(Y) ** 2; z = 51.4 - np.interp(q, (0, 1.5, 4, 9), (0, .8, 2.6, 6.6)); P = xyz([(r + fold) * X, (r * .90 + fold) * Y, z + .45 * br], -1); wave = np.sin(ph * r * 1.5 + 1.3 * np.sin(q * 2.2 + 2 * ph)) * np.sin(q * 2.3); C = np.broadcast_to(CLOTH, P.shape) * (1 + .9 * fold)[..., None]; dense = .30 + .75 * np.clip(-Y, 0, 1); C = paint(C, wave > dense, WAVE * 1.2); C = paint(C, (long - q) < .40, WAVE); C = worn(C, 24, .18); B.grid(P, C); B.grid(P - (0, 0, .4), C * .35)
    v = np.linspace(0, 1, 20); x0, y0 = 5.4, -4.0; B.tube(xyz([x0 + .2 * v, y0 - .9 * np.sin(v * 1.6), 33.4 - 3.6 * v], -1), .22, BLACK * 3, 7); B.ball((x0 + .2, y0 - .95, 29.4), (.7, .6, .7), RED * 1.2, 12)
    for j in range(7): c = (j - 3) / 3; B.tube(xyz([x0 + .2 + c * .75 * v ** .6 + .35 * flow(1.3) * v ** 2, y0 - .95 + .3 * math.sin(j * 2.4) * v, 29.2 - 5.6 * v], -1), .30 - .10 * v, RED * (.8 + .35 * (j % 2)), 6)


def arm(B, s, S, wrist, pole, aim, bend, up, t):
    v, P, _ = limb(S, wrist, pole, 9.3, 8.9); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .965; w = v[j][:, None]; ref = ('carried', (0, 1., 0)); f = .05 * np.sin(5 * th + 7 * w + s) + .06 * np.sin(38 * w + 1.8 * np.sin(th + s)) * np.exp(-((w - .55) / .25) ** 2); r = np.interp(w, (0, .06, .14, .3, .5, .75, .965), (1.5, 2.3, 2.6, 2.5, 2.35, 2.55, 2.95)); C = np.broadcast_to(YELLOW, (len(w), m, 3)) * (1 + 3 * f)[..., None]; C = paint(C, w > .90, OCHRE * 1.2); C = paint(C, (np.abs(w - .892) < .008) | (np.abs(w - .935) < .006), OCHRE * .5); C = paint(C, (np.sin(4 * th + 1) * np.sin(w * 42) > .86) & (w > .2), OCHRE * .8); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .26), m, 1., ref); T = unit(P[-1] - P[-4]); e = P[j][-1]; B.tube([e - T * 2.2, e + T * .04], (2.0, 2.85), OCHRE * .3, 24)
    i = v > .74; q = v[i]; B.tube(P[i], np.interp(q, (.74, .92, 1), (1.5, 1.25, 1.2)), SKIN, 16, 1., ref); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


CAPROWS = ((5.9, .1, 1.0, .1), (5.3, 2.1, .9, 2.4), (3.6, 3.25, .95, 3.8), (1.2, 3.5, 1.2, 4.1), (-1.4, 3.35, 1.7, 3.7), (-3.4, 2.7, 2.3, 2.7), (-4.8, 1.7, 2.6, 1.6), (-5.6, .1, 2.8, .1))


def head(B, at, yaw, nod, blink, t):
    sway = lambda lag: .45 * math.sin(TAU * 2 * t - lag); G = Body(); woman_face(G, SKIN, HAIR * 1.4, blink); hair_mass(G, HAIR, sway, CAPROWS, 5.0); locks(G, HAIR * 1.7, sway, 150, 7, 3.0, -2.2, 1.40)
    v = np.linspace(0, 1, 24); q = np.random.default_rng(3).random((46, 4))                                        # a middle parting: strands go from the crown to the temples
    for i in range(46): s = 1 if i % 2 else -1; e = (i // 2) / 22; a = v ** .85; G.tube(xyz([s * (.10 + 3.42 * np.sin(a * 1.5) * (1 - .10 * e)), -1.0 - 2.35 * (1 - e) * np.cos(a * 1.25) + 1.5 * a * (1 - .2 * e) + .8 * e, 5.1 - .6 * (1 - e) - 1.3 * a - (3.6 + q[i, 0]) * a ** 2], -1), np.interp(v, (0, .3, .8, 1), (.22, .40, .34, .08)), HAIR * (.8 + 1.1 * q[i, 1]), 6)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * .90, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n; u = np.linspace(0, 1, 70); top = nod_and_turn(np.array([[2.9, .9, -2.6], [-2.9, .9, -2.6]]) * .90, yaw, nod) + at
    for s, a in ((1, top[0]), (-1, top[1])):                                                                       # a plait: three strands that cross
        e = np.array((s * 3.7 + .3 * sway(1.0), -7.3, 42.4)); mid = np.array((s * 4.0, -6.0, 50.8)); c = ((1 - u) ** 2)[:, None] * a + (2 * u * (1 - u))[:, None] * mid + (u ** 2)[:, None] * e
        for k in range(3): g = TAU * (u * 5.0 + k / 3); B.tube(c + xyz([.62 * np.cos(g), .36 * np.sin(2 * g), 0 * u], -1), np.interp(u, (0, .1, .8, 1), (.56, .58, .48, .38)), HAIR * (1.7 + 1.5 * np.sin(g * 2))[:, None], 9)
        B.tube([c[-1] + (0, 0, .5), c[-1] - (0, 0, .7)], (.95, .90), RED * .6, 12)
        for k in range(5): h = np.linspace(0, 1, 10); B.tube(xyz([c[-1][0] + (k - 2) * .24 * h, c[-1][1] - .15 * h, c[-1][2] - .6 - 2.6 * h], -1), .30 * (1 - .7 * h), HAIR * 1.4, 6)


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t - .5); [leg(B, k, t) for k in (-1, 1)]; jacket(B, t, br); SL, SR = np.array((6.5, .3, 45.9 + .4 * br)), np.array((-6.5, .3, 45.9 + .4 * br))
    arm(B, 1, SL, np.array((10.6 + .2 * idle, -2.2 + .3 * idle, 29.0 + .3 * br)), np.array((.3, 1, 0)), np.array((.02, -.22, -.97)), .22 + .03 * idle, np.array((1., -.25, .1)), t)
    arm(B, -1, SR, np.array((-10.6 - .2 * idle, -2.2 + .3 * idle, 29.0 + .3 * br)), np.array((-.3, 1, 0)), np.array((-.02, -.22, -.97)), .22 + .03 * idle, np.array((-1., -.25, .1)), t)
    head(B, np.array((0, -.7, 55.6 + .45 * br)), .05 * math.sin(TAU * 2 * t), -.04 + .025 * math.sin(TAU * 2 * t), False, t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=3.0, tall=.975)
