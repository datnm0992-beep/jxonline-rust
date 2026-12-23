"""Đệ tử Đường Môn (唐门侍卫), the guard near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a tall man with long black hair, a cream vest with a striped front, a grey cloth over the neck and the right shoulder,
a red brown leather guard on the left shoulder, bare arms with black straps, a black belt, wide cream trousers, high blue boots with straps, and a long thin
curved sabre with a purple guard in the right hand.
  tools/art/art draft tang-men-di-zi-st         a fast look next to the original
  tools/art/art render tang-men-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.95, .92, .92)
CREAM, GREY, LEATHER, NAVY, STRAP, STEEL, PURPLE = map(np.array, ((.455, .430, .385), (.150, .143, .135), (.225, .085, .055), (.036, .042, .108), (.100, .125, .240), (.330, .370, .450), (.105, .048, .125)))
SKIN, HAIR, BLACK = map(np.array, ((.580, .375, .275), (.024, .023, .026), (.022, .019, .020)))
Z1, A1, B1 = np.array([(41, 6.7, 4.8), (44, 6.5, 4.7), (48, 7.2, 5.3), (53, 8.4, 6.0), (57.5, 8.9, 5.9), (60.5, 7.8, 5.1), (62.5, 5.4, 4.1), (64, 3.5, 3.3), (66, 2.9, 2.9)]).T      # the chest
BELT = 43.0
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Wide trousers that are gathered in the high boot; the boot has light straps and a loose lace."""
    H, A = np.array((k * 3.6, .2, 40.0)), np.array((k * 6.6, .4 - .6 * k, 3.8)); v, P, _ = limb(H, A, np.array((k * .3, -1, 0)), 18.4, 18.2); m = 84; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k)
    j = v < .60; w = v[j][:, None]; r = np.interp(w, (0, .10, .25, .38, .46, .515, .56, .60), (4.6, 5.1, 5.9, 6.8, 7.2, 6.3, 4.0, 2.6)); low = ease((w - .28) / .2); f =   .062 * np.sin(5 * th + 6 * w + k + .25 * flow) * (.4 + low) + .035 * np.sin(11 * th - 5 * w) + .055 * np.sin(24 * th) * ease((w - .47) / .06) + .03 * np.sin(38 * w + 1.9 * np.sin(th + k)) * (1 - low)
    C = np.broadcast_to(CREAM, (len(w), m, 3)) * (1 + 2.6 * f)[..., None]; inner = np.exp(-((np.cos(th) * k + 1) / .45) ** 2); C = C * (1 - .45 * inner)[..., None]; C = C * (1 - .62 * ease((w - .46) / .06))[..., None]; C = C * (1 - .24 * low * (.4 + .7 * noise((len(w), m), (4, 9), 11 + k)))[..., None]; B.tube(P[j], r * (1 + f), worn(C, 60 + k, .15), m, 1., side)
    j = v > .53; w = v[j][:, None]; q = (w - .53) / .47; s = np.abs(((q * 6.5 + .10 * np.sin(th)) % 1) - .5) < .13; s = s & (q > .06) & (q < .86); C = np.broadcast_to(NAVY, (j.sum(), m, 3)) * (1 + .35 * np.sin(9 * q + 2 * np.sin(th)))[..., None]; C = paint(C, s, STRAP); C = paint(C, q < .055, STRAP * 1.2); C = paint(C, (np.abs(np.abs(np.cos(th)) - .02) < .06) & (np.sin(th) < 0), NAVY * .45); B.tube(P[j], np.interp(q, (0, .08, .35, .8, 1), (3.5, 3.4, 3.3, 2.65, 2.7)) * (1 + .05 * s), worn(C, 66 + k, .24), m, 1., side)
    R = rot(k * .30, 0); u = np.linspace(0, 1, 50); y = 3.2 - 12.0 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.9, 2.9, 3.3, 2.3, 1.7, 1.2, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.4, 1.95, 2.1, 2.3, 2.45, 1.7, .15)); up = np.sin(th)
    z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 2.8 + .4 * np.clip(u - .85, 0, 1)[:, None] * 6; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(NAVY * 1.15, Q.shape); C = paint(C, (up < -.55), BLACK * 1.5); C = paint(C, (np.abs(u[:, None] - .42) < .035) & (up > -.4), STRAP); B.grid(Q @ R.T + A, worn(C, 68 + k, .24))
    x = np.linspace(0, 1, 18); e = P[int(74 * .55)]
    for i in (0, 1): B.tube(xyz([e[0] + k * (3.4 + 1.5 * np.sin(x * 3) + .5 * i), e[1] + .5 + i - .4 * x, e[2] + .6 - (5.2 + 2 * i) * x + .3 * flow * x], -1), .24, STRAP * 1.1, 7)


def trunk(B, t, br, roll):
    at = np.array([0, 0, BELT]); body = lambda P: turn(P, at, 0, roll); n, m = 200, 340; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .92; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); z = np.linspace(41, 66, n)[:, None]; w = (z - 41) / 25; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.03
    f = .045 * np.sin(17 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 6) + .022 * np.sin(5 * ph + 10 * w) + .018 * np.sin(15 * w - 2.4 * np.abs(x) / 8); grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); placket = front & (np.abs(x) < 2.3); d = .30 * placket + .22 * ((np.abs(np.abs(x) - 1.15) < .30) & placket); P = xyz([a * X * (1 + f) * grow + d * X, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(CREAM, P.shape) * (1 + 3.0 * f)[..., None]; C = paint(C, placket, CREAM * 1.12); C = paint(C, front & (np.abs(np.abs(x) - 1.15) < .30), GREY * 1.15); C = paint(C, front & (np.abs(np.abs(x) - 2.45) < .20), GREY * .7); C = paint(C, front & (np.abs(x) < .14), GREY * .6); knot = placket & (np.abs((z % 3.4) - 1.7) < .32) & (np.abs(x) < 1.0) & (z < 60); C = paint(C, knot, LEATHER * 1.1); C = paint(C, front & (np.abs(np.abs(x) - 5.0 - .10 * (z - 50)) < .15) & (z < 58), GREY * .9); C = paint(C, ~front & (np.abs(x) < .16), GREY * .9); C = C * (1 - .35 * np.exp(-w * 7))[..., None]; B.grid(body(P), worn(C, 20, .17))
    # the grey cloth: round the neck, and wide over the right shoulder
    n, m = 90, 260; v = np.linspace(0, 1, n)[:, None]; ph = np.linspace(0, TAU, m, endpoint=False)[None]; right = np.clip(-np.cos(ph), 0, 1) ** .7; long = 3.2 + 1.4 * np.clip(-np.sin(ph), 0, 1) + 6.2 * right; q = v * long; z = 65.4 - .10 * q - np.interp(q, (0, 1.6, 4, 11), (0, .9, 3.0, 6.0)) + .16 * np.sin(6 * ph); rr = 3.6 + np.interp(q, (0, 1.6, 4, 11), (0, 1.4, 3.4, 9.6)); rr = rr * (1 - .16 * np.clip(np.sin(ph), 0, 1) ** 2); f = .22 * np.sin(q * 2.4 + 1.6 * np.sin(2 * ph)) + .14 * np.sin(9 * ph + q); P = xyz([(rr + f) * np.cos(ph), (rr * .92 + f) * np.sin(ph) * (1 - .10 * v), z + .5 * br], -1); C = np.broadcast_to(GREY, P.shape) * (1 + 1.0 * f)[..., None]; C = paint(C, v > .95, GREY * .5); P = body(P); C = worn(C, 24, .36); B.grid(P, C); B.grid(P - (0, 0, .4), C * .4)
    # the belt: black leather over a brown strap, with a buckle
    ph = np.linspace(0, TAU, 220, endpoint=False)[None]; z = np.linspace(-1, 1, 40)[:, None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); P = xyz([(6.9 + .75 * k) * np.cos(ph), (4.95 + .75 * k) * np.sin(ph), BELT + .3 + 1.5 * z], -1); C = np.broadcast_to(BLACK * 1.3, P.shape); C = paint(C, np.abs(np.abs(z) - .70) < .07, BLACK * 4); B.grid(P, worn(C, 30, .25)); P = xyz([(7.0 + .65 * k) * np.cos(ph), (5.05 + .65 * k) * np.sin(ph), BELT - 1.9 + .85 * z + .25 * np.sin(ph)], -1); B.grid(P, worn(np.broadcast_to(LEATHER * .75, P.shape), 31, .3))
    s = np.linspace(0, TAU, 25); B.tube(xyz([1.35 * np.cos(s), np.full(25, -6.0), BELT + .3 + 1.15 * np.sin(s)], -1), .32, STEEL * .7, 8)


def arm(B, s, S, wrist, pole, aim, curl, up, t):
    """A bare strong arm with thin black straps; the right one has a wide grey sleeve to the middle of the upper arm."""
    v, P, _ = limb(S, wrist, pole, 12.5, 11.7); m = 48; th = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; ref = ('carried', (0, 1., 0)); r = np.interp(w, (0, .10, .28, .46, .54, .66, .85, .95, 1), (2.7, 2.9, 2.75, 2.05, 2.0, 2.25, 1.65, 1.40, 1.35)) * (1 + .05 * np.sin(2 * th + 5 * w)); guard = (w > .60) & (w < .93); lines = guard & (np.abs(((w - .60) * 16 + .12 * np.sin(th)) % 1 - .5) < .26) | (np.abs(w - .40) < .014)
    C = np.broadcast_to(SKIN, (len(v), m, 3)) * (1 + .10 * np.sin(2 * th + 9 * w))[..., None]; C = paint(C, guard, CREAM * .75); C = paint(C, lines, BLACK * 1.5); C = paint(C, (w < .355) & (s < 0), GREY * .8); B.tube(P, r * (1 + .07 * lines + .04 * guard), C, m, 1., ref); T = unit(P[-1] - P[-4]); hand(B, s, P[-1] + T * .1, aim, curl, up, SKIN)
    if s < 0:
        j = v < .37; w = v[j][:, None]; f = .06 * np.sin(5 * th + 8 * w) + .06 * np.sin(48 * w + 1.8 * np.sin(th)); C = np.broadcast_to(GREY, (len(w), m, 3)) * (1 + 3 * f)[..., None]; C = paint(C, w > .355, GREY * .45); B.tube(P[j], np.interp(w, (0, .08, .22, .33, .37), (3.4, 4.1, 4.4, 4.1, 3.7)) * (1 + f), worn(C, 41, .34), m, 1., ref)
    return P


def guard(B, S, t):
    """The leather guard on the left shoulder: a bent plate with a dark rim and rivets, and a second plate under it."""
    ax, dn, fw = unit((.62, 0, .78)), unit((.78, 0, -.62)), np.array((0, 1., 0)); n, m = 60, 120; f = np.linspace(0, 1, n)[:, None]; th = np.linspace(0, TAU, m, endpoint=False)[None]
    for k, (r, long, col, drop) in enumerate(((7.0, 1.30, LEATHER * .5, 1.3), (7.6, 1.10, LEATHER, 0.))):
        a = f * .92; q = S - ax * 3.4 + dn * (drop + .4); e = 1 + (long - 1) * np.clip(np.cos(th), 0, 1); step = .12 * (f > .88); Q = q + ((r + step) * np.cos(a))[..., None] * ax + ((r + step) * np.sin(a) * np.cos(th) * e)[..., None] * dn + ((r + step) * np.sin(a) * np.sin(th))[..., None] * fw; C = np.broadcast_to(col, Q.shape) * (1 + .20 * np.sin(5 * th) * f + .5 * np.exp(-((f - .45) / .2) ** 2) * np.clip(-np.cos(th), 0, 1))[..., None]; C = paint(C, f > .89, BLACK * 1.4); C = paint(C, (np.abs(f - .80) < .035) & (np.sin(14 * th) > .80), CREAM * .8); B.grid(Q, worn(C, 33 + k, .34)); B.grid(Q - ax * .7, C * .25)


def sabre(B, at, d):
    """A long, thin, slightly curved blade; a dark wrapped grip; a purple guard with four points."""
    d = unit(d); up = unit(np.array((0, 0, 1.)) - d * d[2]); g = np.cross(d, up); ref = ('carried', up); u = np.linspace(0, 1, 40); wind = .5 + .5 * np.sin(u * 70); m = 16; th = np.linspace(0, TAU, m, endpoint=False)[None]; B.tube([at + d * (-6.5 + 9 * q) for q in u], .85 + .10 * wind, NAVY * (.5 + 1.6 * wind)[:, None], 14, .8, ref)
    B.tube([at + d * x for x in (-8.2, -7.6, -6.8, -6.3)], (.3, 1.15, 1.2, .7), PURPLE * 1.2, 12, .7, ref); B.tube([at + d * x for x in (2.3, 2.9, 3.8, 5.6, 7.2)], (.9, 1.5, 1.35, 1.1, .8), PURPLE, 14, .7, ref); q = np.linspace(-1, 1, 30); a = np.abs(q)
    for axis, l in ((up, 5.2), (g, 3.6)): B.tube([at + d * (3.0 + 3.0 * k ** 2) + axis * l * j for j, k in zip(q, a)], np.interp(a, (0, .5, .8, 1), (1.25, .95, .75, .06)), PURPLE * (1 + 1.1 * (a > .55))[:, None] + NAVY * .5, 10, .7, ref)
    n = 110; u = np.linspace(0, 1, n); c = [at + d * (6.5 + 47.5 * x) + up * (2.6 * x ** 2 - 1.2 * x) for x in u]; edge = np.cos(th) < -.55; back = np.cos(th) > .8; C = np.broadcast_to(STEEL, (n, m, 3)) * (.80 + .85 * edge - .35 * back + .16 * np.sin(23 * u)[:, None])[..., None]; B.tube(c, np.interp(u, (0, .85, 1), (1.10, .85, .05)), C, m, .40, ref)


LONG = ((6.2, .1, 1.0, .1), (5.8, 1.7, 1.0, 1.9), (4.6, 2.9, .9, 3.3), (2.5, 3.5, .95, 4.0), (0, 3.65, 1.4, 4.2), (-3, 3.6, 2.6, 4.0), (-6, 3.6, 4.6, 3.4), (-9, 3.4, 5.9, 2.5), (-12, 2.8, 6.7, 1.8), (-15, 1.6, 7.2, 1.0), (-17, .15, 7.4, .15))


def head(B, at, yaw, nod, blink, t):
    G = Body(); man_face(G, SKIN * .95, HAIR, blink); sw = lambda lag: .6 * math.sin(TAU * 2 * t - lag); hair_mass(G, HAIR, sw, LONG, 3.1); side_hair(G, HAIR, sw, 3.6, -5.2); locks(G, HAIR * 1.7, sw, 210, 5, 3.6, -4.6, .75)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * t); roll = .012 * math.sin(TAU * t); at = np.array([0, 0, BELT]); idle = math.sin(TAU * t - .6)
    for k in (-1, 1): leg(B, k, t)
    trunk(B, t, br, roll); L, R = (turn(np.array([[s * 9.3, .2, 59.3 + .45 * br]]), at, 0, roll)[0] for s in (1, -1))
    arm(B, 1, L, np.array((12.6 + .3 * idle, -8.6 + .5 * idle, 38.6 + .4 * br)), np.array((.45, 1, -.1)), np.array((.10, -.55, -.85)), .34 + .06 * idle, np.array((1., -.2, .15)), t); guard(B, L, t)
    d = unit((-.700, -.660, -.265 + .030 * idle)); P = arm(B, -1, R, np.array((-13.6 - .2 * idle, 3.0, 39.6 + .5 * br)), np.array((-.5, 1, 0)), unit(np.array((-.12, -.35, -.93)) + .2 * d), 1.15, np.array((-.75, .60, .15)), t); T = unit(P[-1] - P[-5]); sabre(B, P[-1] + T * 2.5, d)
    top = turn(np.array([[0, -.3, 63.6 + .5 * br]]), at, 0, roll)[0]; head(B, top + (0, -.9, 4.6), .04 * math.sin(TAU * t), -.10 + .03 * math.sin(TAU * t + .5), f in (18, 19), t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.4, tall=1.065)
