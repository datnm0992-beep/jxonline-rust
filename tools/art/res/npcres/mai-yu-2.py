"""Bán tôm cá 2 (卖鱼), the fish seller near the brick yard, as an own scene with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a fishing net that hangs over two crossed pairs of old poles and lies in folds on the ground; a barefoot man with a wide straw
hat, a blue jacket with pale edges and white cuffs, a yellow green sash and dark violet knee trousers, who folds his arms; five wooden tubs, one full of silver fish.
  tools/art/art draft mai-yu-2-st         a fast look next to the original
  tools/art/art render mai-yu-2-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.52, (1.12, 1.10, 1.14)
BLUE, EDGE, WHITE, SASH, PANTS, WOOD, POLE, STRAW, WATER, FISH, BLACK = map(np.array, ((.020, .075, .160), (.240, .330, .240), (.560, .580, .600), (.200, .180, .010), (.022, .012, .045), (.070, .044, .040), (.085, .052, .050), (.330, .220, .080), (.010, .070, .120), (.520, .600, .630), (.015, .014, .016)))
SKIN, HAIR = np.array((.430, .215, .105)), np.array((.020, .018, .018))
UP = 1 / .8660254
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
at = lambda px, py, h=0.: np.array((px - 95., -2 * (py - 81.), h * UP))      # a point on the ground of the original frame, and its height, in pixels
rng = np.random.default_rng(6); N1, N2 = rng.random((400, 6)), rng.random((60, 6))


def pole(B, a, b, r, k):
    v = np.linspace(0, 1, 40); P = a + (b - a) * v[:, None] + np.stack([.5 * np.sin(5 * v + k), .5 * np.sin(4 * v + 2 * k), 0 * v], -1); th = np.linspace(0, TAU, 28, endpoint=False)[None]; w = v[:, None]; g = np.sin(7 * th + 3 * np.sin(9 * w + k)) * .5 + np.sin(13 * th + 20 * w) * .3; knot = np.exp(-((w - .3 - .11 * k % .5) / .02) ** 2); r = r * (1 - .18 * w) * (1 + .05 * g + .14 * knot); C = np.broadcast_to(POLE, (40, 28, 3)) * (1 + .35 * g + .5 * w)[..., None]; B.tube(P, r, worn(C, 5 + k, .35), 28)


def binding(B, c, d, k):
    """Old rope round a place where two poles cross."""
    s = np.linspace(0, TAU * 5, 90); d = unit(d); e = unit(np.cross(d, (0, .3, 1))); g = np.cross(d, e); B.tube(c + np.outer(np.cos(s), e) * 2.3 + np.outer(np.sin(s), g) * 2.3 + np.outer((s / s[-1] - .5) * 3.2, d), .36, np.array((.20, .145, .070)) * (.8 + .3 * np.sin(s * 9))[:, None], 6)


RIDGE = at(27, 69, 61), at(50, 83, 60.5), at(72, 99, 60)
curve = lambda Q: (lambda k: (lambda u: np.stack([np.interp(u, k, Q[:, i]) for i in range(3)], -1)))(np.linspace(0, 1, len(Q)))


def smooth(Q):
    Q = np.array(Q, float); n = 200; u = np.linspace(0, 1, n); R = curve(Q)(u); ker = np.hanning(41)[1:-1]; ker /= ker.sum(); return curve(np.stack([np.convolve(np.pad(R[:, i], 19, 'reflect', reflect_type='odd'), ker, 'valid') for i in range(3)], -1))


TOP = smooth([at(28, 69, 60), at(38, 75, 61), at(50, 83, 59), at(62, 91, 60), at(73, 98, 62)])
NEAR = smooth([at(8, 72), at(18, 84), at(34, 93), at(52, 97), at(70, 96), at(82, 92)]); EDGE_N = smooth([at(2, 71, 4), at(7, 86), at(22, 100), at(40, 108), at(58, 110), at(76, 106), at(85, 99)])
FAR = smooth([at(12, 62), at(34, 62), at(56, 68), at(78, 76), at(91, 82)]); EDGE_F = smooth([at(3, 60, 3), at(30, 58), at(58, 64), at(82, 73), at(93, 82)])


def sheet_at(u, v, back, sway):
    """A point of the net. v: 0 on the beam, .68 where it meets the ground, 1 at its edge. It hangs in long folds and lies in small ones."""
    a, g, e = TOP(u), (FAR if back else NEAR)(u), (EDGE_F if back else EDGE_N)(u); h = np.clip(v / .68, 0, 1)[:, None]; q = np.clip((v - .68) / .32, 0, 1)[:, None]; P = a + (g - a) * h ** 1.15; sag = np.sin(math.pi * h[:, 0]) ; P[:, 2] -= 5 * sag * (1 + .5 * np.sin(9 * u + 1)); P = P + (e - g) * q; fold = np.sin(24 * u + 3 * np.sin(5 * u) + 2.2 * h[:, 0]); P[:, 1] += (-1, 1)[back] * 3.4 * fold * h[:, 0] * (1 - .4 * q[:, 0]) + 1.2 * sway * sag; P[:, 0] += 1.6 * np.cos(24 * u + 1) * h[:, 0] + .5 * sway * sag
    P[:, 2] += q[:, 0] * (1 - q[:, 0]) * (4 + 3.5 * np.sin(31 * u + 7 * v)) + .5 + .7 * (np.sin(47 * u + 19 * v) + 1) * (q[:, 0] > 0); P[:, 2] = np.maximum(P[:, 2], .35); return P


def net(B, t):
    sway = math.sin(TAU * 2 * t); c0, c1 = np.array((.030, .066, .070)), np.array((.105, .112, .088)); n = 70; s = np.linspace(0, 1, n); k = 0
    for back in (0, 1):
        m = 13 if back else 19
        for d in (-1, 1):
            for i in range(-m // 2, m + m // 2):
                u = (i + .5 * (d > 0)) / m + d * .46 * s; on = (u >= 0) & (u <= 1)
                if on.sum() < 4: continue
                w = s[on]; v = 1 - (1 - w) ** 1.8; q = N1[k % 400]; k += 1; zig = .35 / m * np.sin(TAU * (w * 13 + q[0])); P = sheet_at(np.clip(u[on] + zig, 0, 1), v, back, sway); mix = np.clip(.25 + .75 * v * q[1] + .15 * np.sin(17 * w + 6 * q[2]), 0, 1)[:, None]; B.tube(P, .30 + .08 * q[3], (c0 * (1 - mix) + c1 * mix) * (.75 + .5 * q[4]), 5)
        u = np.linspace(0, 1, 120); B.tube(sheet_at(u, np.ones(120), back, sway), .50, np.array((.070, .066, .048)) * (1 + .4 * np.sin(u * 230))[:, None], 7)
    u = np.linspace(.0, 1, 90); B.tube(TOP(u) + np.array([[0, 0, .9]]), .45, np.array((.075, .080, .060)), 7)
    # the end of the net is gathered at the left: strands that run together
    for i in range(13): a = (i - 6) / 6; q = N2[i]; x = np.linspace(0, 1, 16); p0, p1 = at(16, 68, 6.5 + a * 1.4), at(1.5 + 2.2 * a * a, 66, 5 + 9.5 * a); B.tube(p0 + (p1 - p0) * x[:, None] + np.stack([0 * x, 0 * x, 1.0 * np.sin(math.pi * x) * a + .3 * sway * x], -1), .28, c0 + (c1 - c0) * q[0], 5)


TUBS = ((135.3, 67.2, 8.6, 1), (144.4, 73.2, 9.7, 2), (138.0, 82.5, 11.2, 3), (127.4, 93.2, 11.3, 9), (97.2, 101.6, 10.0, 0))


def fish(B, c, a, size, bend, tilt, k):
    """A small silver fish: dark back, pale belly, tail and an eye."""
    n, m = 26, 20; v = np.linspace(0, 1, n); th = np.linspace(0, TAU, m, endpoint=False)[None]; w = np.interp(v, (0, .06, .25, .5, .8, .92, 1), (.02, .45, .95, 1, .42, .30, .75)) * size * .24; h = np.interp(v, (0, .06, .25, .5, .8, .92, 1), (.02, .4, .9, 1, .38, .55, 1.15)) * size * .25; x = (v - .5) * size; y = bend * size * .22 * (v ** 2 - .3); th2 = np.sin(th); L = np.stack([np.broadcast_to(x[:, None], (n, m)), y[:, None] + np.where(v > .88, .25, 1)[:, None] * w[:, None] * np.cos(th), h[:, None] * th2], -1); ct, st = math.cos(tilt), math.sin(tilt); L = np.stack([L[..., 0], L[..., 1] * ct - L[..., 2] * st, L[..., 1] * st + L[..., 2] * ct], -1); L[..., 0] *= -1; ca, sa = math.cos(a), math.sin(a); P = np.stack([L[..., 0] * ca - L[..., 1] * sa, L[..., 0] * sa + L[..., 1] * ca, L[..., 2]], -1) + c
    C = lerp3(np.clip(th2 * .5 + .5, 0, 1), FISH * 1.25, FISH * .62) * (1 + .22 * np.sin(v[:, None] * 60) * np.sin(5 * th))[..., None]; C = paint(C, (np.abs(v[:, None] - .09) < .03) & (np.abs(th2) < .45), BLACK); C = paint(C, np.abs(v[:, None] - .20) < .016, FISH * .4); B.grid(P, C)


def lerp3(x, a, b): x = np.asarray(x, float)[..., None]; return a + (b - a) * x


def tub(B, px, py, r, kind, t, k):
    c = at(px, py + 8.2); H = 9.6; m = 216; th = np.linspace(0, TAU, m, endpoint=False)[None]; stave = th * 17 / TAU; seam = np.abs((stave % 1) - .5) > .455; tone = .8 + .45 * ((np.floor(stave) * .618 + .3 * k) % 1); grain = .10 * np.sin(60 * th + 3 * np.sin(9 * th))
    prof = np.array([(.86, 0), (.90, .2), (1.0, H), (1.0, H + .25), (.90, H + .25), (.89, H - .2), (.82, 3.)]); j = np.concatenate([np.linspace(0, 1, 5), np.linspace(1, 2, 26)[1:], np.arange(3, 5), np.linspace(5, 6, 12)]); R = np.interp(j, range(7), prof[:, 0])[:, None] * r; z = np.interp(j, range(7), prof[:, 1])[:, None]; out = (j <= 2)[:, None]; hoop = out & ((np.abs(z - 2.0) < .55) | (np.abs(z - 7.4) < .55)); R = R * (1 - .018 * seam) + .22 * hoop; P = np.stack([c[0] + R * np.cos(th), c[1] + R * np.sin(th), np.broadcast_to(z, (len(j), m))], -1); C = np.broadcast_to(WOOD, P.shape) * (tone + grain + .10 * np.sin(z * 5 + 6 * tone))[..., None]; C = paint(C, seam, WOOD * .30); C = paint(C, hoop, np.array((.050, .046, .044)) * 1.2); C = paint(C, (j > 2)[:, None] & (j < 5)[:, None], WOOD * 1.9); C = np.where((z < 2)[..., None] & out[..., None], C * .65, C); B.grid(P, worn(C, 90 + k, .30))
    n = 40; q = np.linspace(0, 1, n)[:, None] * .895 * r; th = np.linspace(0, TAU, 120, endpoint=False)[None]; x, y = q * np.cos(th), q * np.sin(th); lev = H - (1.7 if kind < 9 else 2.6); f = lambda x, y: .16 * np.sin(1.1 * x + .5 * y + TAU * t * 2 + k) + .13 * np.sin(-.7 * x + 1.0 * y - TAU * t * 3 + 2 * k) + .07 * np.sin(2.2 * x - 1.6 * y + TAU * t * 4); h = f(x, y); glint = np.clip((h - .20) / .08, 0, 1) * (np.sin(1.3 * x + k) * np.sin(1.1 * y + 2 * k) > .15); C = lerp3(np.clip(.5 + 1.6 * h, 0, 1), WATER * .55, WATER * 1.7); C = lerp3(glint, C, np.array((.30, .46, .54))); C = np.where((q > .80 * r)[..., None], C * .55, C); B.grid(np.stack([c[0] + x, c[1] + y, lev + h], -1), C)
    if kind == 9:                                                                               # full of fish
        for i in range(17): g = N2[20 + i]; layer = i // 9; b = TAU * (i / (9 if layer == 0 else 8) + .13 * g[0]); d = r * (.52 if layer == 0 else .28) * (.8 + .4 * g[1]); fish(B, c + (d * math.cos(b), d * math.sin(b), lev + .6 + 1.7 * layer + .3 * g[2]), b + 1.3 + 1.6 * g[3], 7.4 + 1.8 * g[4], .5 * math.sin(TAU * (2 * t + g[5])) * (g[2] > .45) + .5 * (g[0] - .5), .9 * (g[1] - .3), i)
    for i in range(kind if kind < 9 else 0): g = N2[40 + 4 * k + i]; b = TAU * (g[0] + i / 3 + (1, -1)[k % 2] * t); d = r * (.34 + .22 * g[1]); fish(B, c + (d * math.cos(b), d * math.sin(b), lev + .12), b + math.pi / 2 * (1, -1)[k % 2], 6.2 + 1.5 * g[2], .55 * math.sin(TAU * (6 * t + g[3])), .15, i)


ZT, AT, BT = np.array([(38, 5.9, 4.6), (41, 5.9, 4.6), (46, 6.9, 5.1), (50.5, 7.5, 5.2), (53, 6.8, 4.6), (54.8, 4.6, 3.8), (56, 2.9, 2.9), (60, 2.3, 2.4)]).T


def man(M, t):
    br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t); side = ('carried', (1., 0, 0))
    for k in (-1, 1):
        H, A = np.array((k * 2.9, .3, 38.5)), np.array((k * 4.0, .8 - .8 * k, 3.4)); v, P, _ = limb(H, A, np.array((k * .2, -1, 0)), 18., 17.6); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; i = v > .4; q = v[i][:, None]; calf = np.interp(q, (.4, .5, .56, .68, .88, 1), (2.2, 2.25, 2.0, 2.35, 1.45, 1.45)); M.tube(P[i], calf, worn(np.broadcast_to(SKIN, (len(q), m, 3)), 60 + k, .14), m, 1., side)
        j = v < .53; w = v[j][:, None]; f = .055 * np.sin(5 * th + 7 * w + k) * (.4 + w) + .03 * np.sin(12 * th - 6 * w) + .02 * np.sin(38 * w + 2 * np.sin(th)); rag = .09 * np.sin(17 * th + 2 * np.sin(5 * th)) * np.clip((w - .48) / .05, 0, 1); C = np.broadcast_to(PANTS, (len(w), m, 3)) * (1 + 3.4 * f)[..., None]; C = paint(C, w > .497, WHITE * .30); M.tube(P[j], np.interp(w, (0, .15, .4, .53), (3.9, 4.0, 3.9, 4.2)) * (1 + f + rag), worn(C, 62 + k, .26), m, 1., side); e = P[j][-1]; M.tube([e + (0, 0, 1.5), e - (0, 0, .02)], (3.4, 4.0), PANTS * .4, 20)
        R = rot(k * .30, 0); n = 50; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, 40, endpoint=False)[None]; up = np.sin(th); y = 2.1 - 9.0 * u; top = np.interp(u, (0, .06, .2, .45, .75, .93, 1), (.1, 1.9, 2.5, 1.7, 1.0, .75, .1)); h = np.interp(u, (0, .06, .3, .7, .9, 1), (.1, 1.3, 1.45, 2.0, 1.85, .3)); Q = xyz([h[:, None] * np.cos(th), y[:, None] + 0 * th, np.where(up > 0, up * top[:, None], up * .8) - 2.6], -1); C = np.broadcast_to(SKIN * 1.1, Q.shape); C = paint(C, (u[:, None] > .80) & (np.abs(((np.cos(th) * 2.5) % 1) - .5) > .40) & (up > 0), SKIN * .5); C = paint(C, up < -.3, SKIN * .4); M.grid(Q @ R.T + A, worn(C, 68 + k, .12))
    n, m = 190, 300; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(38, 60, n)[:, None]; a, b = np.interp(z, ZT, AT), np.interp(z, ZT, BT); x = a * X; front = Y < -.03; w = (z - 38) / 18; f = .045 * np.sin(13 * ph + 2 * np.sin(3 * ph)) * np.exp(-((z - 41) / 3) ** 2) + .026 * np.sin(.9 * z - 2 * np.abs(x) / 7) + .018 * np.sin(6 * ph + 8 * w); line = (z - 45.5) * .46; vee = np.abs(x) - line; low = front & (z <= 45.6) & (np.abs(x + (z - 45.4) * .62) < .60); rim = front & (np.abs(vee - .45) < .62) & (z > 45.4) & (z < 56); skin = front & (vee < -.1) & (z > 45.5) | (z > 55.9); P = xyz([a * X * (1 + f), b * Y * (1 + f) * (1 + .03 * br * np.exp(-((z - 47) / 5) ** 2)) - .25 * (rim | low), z + .4 * br * np.clip(w * 1.5, 0, 1)], -1); C = np.broadcast_to(BLUE, P.shape) * (1 + 3 * f)[..., None]; C = paint(C, skin, SKIN); C = paint(C, rim | low, EDGE); M.grid(P, worn(C, 20, .30))
    z = np.linspace(-1, 1, 44)[:, None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); g = .09 * np.sin(8 * z + 2.4 * np.sin(2 * ph)); P = xyz([(5.7 + (.9 + g) * k) * X, (4.4 + (.9 + g) * k) * Y, 40 + 1.5 * z + .3 * np.sin(ph)], -1); M.grid(P, worn(np.broadcast_to(SASH, P.shape) * (1 + 2.6 * g)[..., None], 30, .24))
    v = np.linspace(0, 1, 40); u = np.linspace(-1, 1, 14)[None]
    for j, (x0, long) in enumerate(((-3.6, 13.5), (-2.4, 9.5))): c = xyz([x0 - 1.0 * v + .5 * v ** 2 * math.sin(TAU * 2 * t - 1 - j), -5.2 - 1.2 * np.sin(v * 2) + .3 * j, 39.6 - long * v], -1); P = c[:, None] + u[..., None] * np.array((.95, -.35, 0)) + xyz([0 * u, .22 * np.sin(4 * u + 5 * v[:, None]), 0 * u], -1); M.grid(P, worn(np.broadcast_to(SASH * 1.1, P.shape) * (1 + .25 * np.sin(4 * u + 5 * v[:, None]))[..., None], 34 + j, .2), False)
    # folded arms: the left one lies under the right one, whose hand stays below the chin
    lift = .55 + .20 * math.sin(TAU * 2 * t - .5); arms = ((1, np.array((-2.6, -7.6, 43.6 + .4 * br)), (.9, .4, -.5), (-.97, -.10, .10), (0, -.6, .8)), (-1, np.array((1.0 - 3.2 * lift, -9.6 + .6 * lift, 46.4 + .4 * br + 5.4 * lift)), (-.9, .3, -.6), unit(np.array((.95 - .5 * lift, -.12, .15 + .85 * lift))), (0, -.6, .8)))
    for s, wrist, pl, aim, hup in arms:
        Sh = np.array((s * 7.0, .2, 51.6 + .4 * br)); v, P, _ = limb(Sh, wrist, np.array(pl), 9.6, 9.2); m = 64; th = np.linspace(0, TAU, m, endpoint=False)[None]; ref = ('carried', (0, 1., 0)); i = v > .3; M.tube(P[i], np.interp(v[i], (.3, .52, .62, .8, .95, 1), (1.9, 1.8, 1.9, 1.55, 1.2, 1.2)), worn(np.broadcast_to(SKIN, (int(i.sum()), 24, 3)), 44 + s, .12), 24, 1., ref); j = v < .56; w = v[j][:, None]; f = .05 * np.sin(5 * th + 9 * w + s) + .035 * np.sin(30 * w + 1.8 * np.sin(th + s)); C = np.broadcast_to(BLUE, (len(w), m, 3)) * (1 + 3 * f)[..., None]; C = paint(C, w > .45, WHITE); C = paint(C, np.abs(w - .45) < .008, WHITE * .4); M.tube(P[j], np.interp(w, (0, .06, .14, .3, .56), (1.6, 2.5, 2.8, 2.7, 2.85)) * (1 + f + .06 * (w > .45)), worn(C, 40 + s, .24), m, 1., ref); T = unit(P[-1] - P[-4]); easy_hand(M, s, P[-1] + T * .1, np.array(aim), .30, unit(hup), SKIN)
    # the head under the hat
    G = Body(); man_face(G, SKIN, HAIR, False, 1.); hair_mass(G, HAIR, lambda q: 0., ((5.6, .1, 1., .1), (4.6, 2.6, .9, 2.9), (2, 3.5, 1., 4.0), (-1, 3.4, 1.7, 3.6), (-3, 2.7, 2.4, 2.4), (-4.2, .1, 2.7, .1)), 2.8); n, m = 90, 260; q = np.linspace(0, 1, n)[:, None]; ph = np.linspace(0, TAU, m, endpoint=False)[None]; rad = 13.2 * q; edge = 1 + .015 * np.sin(9 * ph) + .010 * np.sin(23 * ph); z = np.interp(q, (0, .10, .20, .27, .33, .6, 1), (8.7, 8.4, 7.2, 5.2, 4.3, 2.8, .5)) + .25 * q * np.sin(2 * ph + 1) + .10 * np.sin(rad * TAU / .85); weave = .5 + .5 * np.sin(rad * TAU / .85) * np.sin(ph * 46 + 2.2 * np.floor(rad / .85)); C = np.broadcast_to(STRAW, (n, m, 3)) * (.55 + .7 * weave)[..., None]; C = paint(C, q < .17, np.array((.52, .36, .20)) * 1.1); C = paint(C, np.abs(q - .28) < .018, STRAW * .35); C = paint(C, q > .97, STRAW * .5); C = C * (1 - .32 * noise((n, m), (5, 16), 3))[..., None]; P = xyz([rad * edge * np.cos(ph), rad * edge * np.sin(ph) + .3, z], -1); G.grid(P, C); G.grid(P * (.985, .985, 1) - (0, 0, .35), C * .35)
    for x in (-1, 1): G.tube(xyz([x * np.interp(v, (0, .5, 1), (3.8, 3.4, .3)), -1.2 - 2.0 * v ** 2, 3.4 - 9.0 * v], -1), .22, BLACK * 2, 6)
    for V, C, F in zip(G.V, G.C, G.F): M.V.append(nod_and_turn(V * .92, .05 * idle, .10 + .03 * math.sin(TAU * 2 * t)) + (0, -.9, 59.4 + .4 * br)); M.C.append(C); M.F.append(F + M.n)
    M.n += G.n


def person(f):
    t = .5 * f / FRAMES; B, M = Body(), Body(); man(M, t); a = -.72; c, s = math.cos(a), math.sin(a)
    for V, C, F in zip(M.V, M.C, M.F): V = np.asarray(V); B.V.append(np.stack([V[..., 0] * c - V[..., 1] * s, V[..., 0] * s + V[..., 1] * c, V[..., 2] * UP], -1) + (-.5, -1., 0)); B.C.append(C); B.F.append(F + B.n)
    B.n += M.n; A0, B0, C0, D0 = at(29.8, 70), at(62, 94), at(11, 73), at(46, 97); A1, B1, C1, D1 = at(29, 70, 69), at(61.4, 94, 70), at(38.5, 67, 60), at(73.5, 91, 62)
    for k, (p, q, r) in enumerate(((A0, A1, 1.45), (B0, B1, 1.35), (C0, C1, 1.25), (D0, D1, 1.25), (at(26, 69, 61), at(72.5, 99, 60), 1.35))): pole(B, p, q, r, k)
    binding(B, at(29.4, 70, 59), (.4, -.5, .8), 0); binding(B, at(62, 93, 58), (.4, -.5, .8), 1); net(B, 0.)
    for k, (x, y, r, kind) in enumerate(TUBS): tub(B, x, y, r, kind, 0., k)
    return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=0., tall=1., dirs=1)
