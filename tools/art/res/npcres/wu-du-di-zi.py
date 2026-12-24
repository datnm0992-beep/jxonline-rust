"""Đệ tử Ngũ Độc (五毒教徒), the guard near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a man in a dark blue suit without sleeves, a hood with a mask that leaves only the eyes free and a loose end behind,
rust brown edges at the shoulders, a light blue sash, strong bare arms with dark wrist guards, wide trousers tied under the knee, grey leg wraps, and a short
dagger in the left hand before the belly. The person only breathes.
  tools/art/art draft wu-du-di-zi-st         a fast look next to the original
  tools/art/art render wu-du-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.98, .96, .98)
NAVY, DARK, RUST, SKY, WRAP, PALE, STEEL, BRASS = map(np.array, ((.026, .044, .092), (.014, .017, .030), (.200, .062, .022), (.070, .225, .330), (.150, .152, .172), (.400, .400, .410), (.480, .495, .520), (.250, .165, .055)))
SKIN, HAIR = np.array((.600, .365, .235)), np.array((.024, .020, .020))
BELT = 38.0
ZT, AT, BT = np.array([(34, 6.0, 4.7), (38, 5.6, 4.3), (42, 6.4, 4.9), (46, 7.5, 5.4), (48.8, 7.5, 5.0), (50.6, 5.4, 4.1), (52, 3.8, 3.6), (56, 3.0, 3.0)]).T
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Wide trousers that are tied under the knee, a leg wrap with crossed bands, and a cloth shoe."""
    H, A = np.array((k * 3.3, .2, 36.0)), np.array((k * 6.0 + .5, .8 - 2.4 * k, 3.6)); v, P, _ = limb(H, A, np.array((k * .3, -1, 0)), 16.7, 16.4); m = 84; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k)
    j = v < .62; w = v[j][:, None]; low = ease((w - .28) / .2); f = .058 * np.sin(5 * th + 6 * w + k + .25 * flow) * (.4 + low) + .032 * np.sin(11 * th - 5 * w) + .05 * np.sin(22 * th) * ease((w - .50) / .06) + .035 * np.sin(36 * w + 1.9 * np.sin(th + k)) * (1 - low); r = np.interp(w, (0, .10, .25, .40, .49, .55, .59, .62), (3.9, 4.1, 4.2, 4.5, 4.6, 4.0, 3.0, 2.3)); C = np.broadcast_to(NAVY, (len(w), m, 3)) * (1 + 3.4 * f)[..., None]; C = C * (1 - .35 * np.exp(-((np.cos(th) * k + 1) / .45) ** 2))[..., None]; B.tube(P[j], r * (1 + f), worn(C, 60 + k, .28), m, 1., side)
    j = v > .56; w = v[j][:, None]; q = (w - .56) / .44; band = np.abs(((q * 6.0 + .22 * np.cos(th)) % 1) - .5); cross = (np.abs(np.abs((q * 3.2) % 1 - .5) * 2 - np.abs(np.sin(th / 2 + .8))) < .10) & (q > .12) & (q < .88); C = np.broadcast_to(WRAP, (j.sum(), m, 3)) * (1.05 - .55 * (band < .08) + .15 * np.sin(3 * th + 9 * q))[..., None]; C = paint(C, cross, NAVY * 1.1); C = paint(C, q < .085, PALE); C = paint(C, (q > .085) & (q < .115), DARK); B.tube(P[j], np.interp(q, (0, .08, .1, .35, .8, 1), (3.0, 3.0, 2.7, 2.75, 2.2, 2.15)) * (1 + .03 * (band > .2) + .05 * cross), worn(C, 66 + k, .28), m, 1., side)
    e = P[int(74 * .60)]; x = np.linspace(0, 1, 16)
    for i in (0, 1): B.tube(xyz([e[0] + k * (2.6 + 1.3 * np.sin(x * 2.6) + .4 * i), e[1] - 1.4 + i * .9, e[2] + .5 - (3.4 + 1.3 * i) * x + .3 * flow * x], -1), .26, PALE * .9, 7)
    R = rot(k * .30, 0); u = np.linspace(0, 1, 50); y = 2.8 - 10.4 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.7, 2.6, 2.9, 2.0, 1.6, 1.2, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.3, 1.75, 1.85, 2.05, 2.15, 1.5, .15)); up = np.sin(th); z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 2.7; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(WRAP * .85, Q.shape); C = paint(C, up < -.5, DARK * 1.5); C = paint(C, (np.abs(u[:, None] - .40) < .035) & (up > -.4), NAVY * 1.2); C = paint(C, (np.abs(np.cos(th)) < .10) & (up > 0) & (u[:, None] > .42), WRAP * .4); B.grid(Q @ R.T + A, worn(C, 68 + k, .24))


def trunk(B, t, br, bend):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 210, 330; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(33, 56, n)[:, None]; w = (z - 33) / 23; a, b = np.interp(z, ZT, AT), np.interp(z, ZT, BT); x = a * X; front = Y < -.03; grow = 1 + .022 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi)
    f = .040 * np.sin(17 * ph + 2 * np.sin(3 * ph)) * np.exp(-((z - 39) / 3.5) ** 2) + .020 * np.sin(5 * ph + 10 * w) + .018 * np.sin(15 * w - 2.4 * np.abs(x) / 8); chest = .5 * front * np.exp(-((np.abs(x) - 3.2) / 2.4) ** 2 - ((z - 45.6) / 2.4) ** 2); lap = x + (z - 46) * .62; seam = front & (np.abs(lap) < .55) & (z > 39.5); P = xyz([a * X * (1 + f) * grow, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) - chest - .2 * seam, z + .5 * br * w], -1)
    C = np.broadcast_to(NAVY, P.shape) * (1 + 3.4 * f + .30 * chest)[..., None]; C = paint(C, seam, NAVY * 2.0); C = paint(C, np.abs(np.abs(lap) - .75) * 1. + 9 * ~front + 9 * (z < 39.5) < .14, DARK); C = paint(C, front & (np.abs(x + 1.1) < .13) & (z < 36), DARK); C = C * (1 - .30 * np.exp(-((z - 41) / 1.2) ** 2))[..., None]; B.grid(bend(P), worn(C, 20, .24))
    z = np.linspace(-1, 1, 44)[:, None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); g = .10 * np.sin(8 * z + 2.4 * np.sin(2 * ph) + 1); P = xyz([(5.3 + (.75 + g) * k) * X, (4.0 + (.75 + g) * k) * Y, BELT + 1.75 * z + .15 * np.sin(ph)], -1); C = np.broadcast_to(SKY, P.shape) * (1 + 2.6 * g)[..., None]; C = paint(C, np.abs(z) > .93, SKY * .4); B.grid(P, worn(C, 30, .26)); v = np.linspace(0, 1, 24); B.ball((5.5, 2.9, BELT), (1.1, 1.1, 1.0), SKY * .9, 12)
    for j, l in ((0, 7.0), (1, 9.0)): B.tube(xyz([5.9 + .5 * v + .9 * j * v, 3.4 + .6 * v + .5 * v ** 2 * flow(1.1 + .4 * j), BELT - .3 - l * v], -1), .42 + .25 * v, SKY * (.95 - .15 * j), 8, .4)
    # the neck part of the hood: soft folds on the shoulders
    n, m = 80, 240; v = np.linspace(0, 1, n)[:, None]; ph = np.linspace(0, TAU, m, endpoint=False)[None]; q = v * (2.9 + .5 * np.abs(np.cos(ph)) + 1.5 * np.clip(-np.sin(ph), 0, 1)); fold = .22 * np.sin(q * 2.6 + 1.5 * np.sin(2 * ph + .7)) + .10 * np.sin(9 * ph + q); r = 3.5 + np.interp(q, (0, 1.4, 3, 7), (0, 1.0, 2.0, 4.2)); P = xyz([(r + fold) * np.cos(ph), (r * .92 + fold) * np.sin(ph), 53.6 - np.interp(q, (0, 1.4, 3, 7), (0, .7, 2.2, 5.0)) + .5 * br], -1); C = np.broadcast_to(NAVY * 1.15, P.shape) * (1 + 1.1 * fold)[..., None]; C = paint(C, v > .95, DARK); P = bend(P); C = worn(C, 24, .28); B.grid(P, C); B.grid(P - (0, 0, .45), C * .4)


def arm(B, s, S, wrist, pole, aim, bend, up):
    """A strong bare arm with a rust brown edge at the shoulder and a dark wrist guard."""
    v, P, _ = limb(S, wrist, pole, 10.3, 9.6); m = 48; th = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; ref = ('carried', (0, 1., 0)); r = np.interp(w, (0, .10, .28, .46, .54, .66, .85, .95, 1), (1.0, 2.75, 2.55, 1.95, 1.95, 2.2, 1.55, 1.38, 1.32)) * (1 + .05 * np.sin(2 * th + 5 * w)); guard = (w > .72) & (w < .95); C = np.broadcast_to(SKIN, (len(v), m, 3)) * (1 + .10 * np.sin(2 * th + 9 * w) - .10 * np.exp(-((w - .5) / .04) ** 2))[..., None]; C = paint(C, w < .09, NAVY); C = paint(C, guard, WRAP * .42 * (1 + .5 * np.sin(w * 160))[..., None]); C = paint(C, (np.abs(w - .725) < .010) | (np.abs(w - .945) < .010), PALE * .55); B.tube(P, r * (1 + .10 * guard), worn(C, 40 + s, .12), m, 1., ref)
    j = v < .125; q = v[j][:, None]; edge = q > .075; B.tube(P[j], np.interp(q, (0, .02, .05, .09, .125), (1.4, 2.3, 2.85, 3.08, 3.1)), worn(paint(np.broadcast_to(NAVY, (j.sum(), m, 3)), edge, RUST), 44 + s, .3), m, 1., ref); T = unit(P[-1] - P[-4]); return easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


def dagger(B, at, d):
    d = unit(d); up = unit(np.array((0, -1., .2)) - d * (d @ np.array((0, -1., .2)))); g = np.cross(d, up); ref = ('carried', up); u = np.linspace(0, 1, 26); wind = .5 + .5 * np.sin(u * 50); B.tube([at + d * (-3.0 + 4.7 * q) for q in u], .56 + .07 * wind, DARK * (1 + 2.4 * wind)[:, None], 12, .8, ref); B.tube([at + d * x for x in (-4.1, -3.7, -3.2, -2.8)], (.15, .72, .75, .45), BRASS, 12, .7, ref); q = np.linspace(-1, 1, 18); B.tube([at + d * (1.9 + .5 * k * k) + g * 1.75 * k for k in q], np.interp(np.abs(q), (0, .8, 1), (.62, .48, .1)), BRASS, 10, .8, ('carried', d))
    n, m = 60, 16; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, m, endpoint=False)[None]; e = np.abs(np.cos(th)); B.tube([at + d * (2.1 + 9.6 * x) for x in u], np.interp(u, (0, .12, .65, 1), (.80, .95, .85, .04)), np.broadcast_to(STEEL, (n, m, 3)) * (.75 + .6 * (e > .72) - .25 * np.exp(-(np.cos(th) / .2) ** 2))[..., None], m, .30, ('carried', g))


def head(B, at, yaw, nod, blink, t):
    G = Body(); man_face(G, SKIN * .92, HAIR, blink, 0.); f, p = np.meshgrid(np.linspace(0, math.pi, 170), np.linspace(0, TAU, 240, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); x = np.abs(X); front = Y < -.1; slot = front & (x < .70) & (np.abs(Z - .125 - .05 * x) < .175 - .06 * x); rim = front & (x < .80) & (np.abs(Z - .125 - .05 * x) < .245 - .06 * x) & ~slot; fold = .022 * np.sin(13 * Z + 3.2 * x + 1) * (Z < .0) + .020 * np.sin(9 * Z - 4 * x + 2) * (Z > .3) + .012 * np.sin(7 * p + 5 * Z)
    nose = .13 * np.exp(-(X / .13) ** 2) * np.interp(Z, (-.36, -.22, -.02, .05), (0, 1, .55, 0)) * front; jaw = 1 - .08 * ease((-Z - .1) / .4) - .20 * np.clip(-Z - .45, 0, 1); r = (1.10 + fold + nose + .035 * rim) * np.where(slot, .84, 1); P = xyz([X * 3.2 * jaw * r, Y * 3.75 * r, Z * 5.0 * (1.03 + .5 * fold)], -1); C = np.broadcast_to(NAVY * 1.15, P.shape) * (1 + 9 * fold)[..., None]; C = paint(C, rim, NAVY * 1.9); C = paint(C, front & (np.abs(Z - .42 - .10 * x) < .018), DARK); G.grid(P, worn(C, 80, .24))
    # the loose end of the hood: tied behind the head, falls on the back
    n, m = 70, 60; v = np.linspace(0, 1, n)[:, None]; w = np.linspace(-1, 1, m)[None]; sway = math.sin(TAU * 2 * t - 1.0)
    for j, (long, wide, out) in enumerate(((17.5, 2.9, 6.6), (13.5, 2.3, 4.8))): a = v * long; half = np.interp(v, (0, .15, .8, 1), (.7, 1.4, wide, wide * 1.05)); P = xyz([(-.5 + 1.4 * j) + w * half + .5 * sway * v ** 2 + (.5 - j) * 2 * v, 3.7 + out * np.sin(v * 1.6) + .35 * np.sin(5 * w + 3 * v + j) * v + .5 * sway * v ** 2, 1.0 - a + 1.2 * v ** 2 * w * (-1) ** j], -1); C = np.broadcast_to(NAVY * 1.05, P.shape) * (1 + .5 * np.sin(5 * w + 3 * v + j) * v)[..., None]; C = paint(C, (np.abs(w) > .93) | (v > .96), DARK); C = worn(C, 84 + j, .28); G.grid(P, C, False); G.grid(P - (0, .3, 0), C * .5, False)
    G.ball((0, 4.0, 1.0), (1.3, .9, 1.1), NAVY * 1.3, 14)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * .94, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t - .5); R = rot(-.10, .10); mid = np.array((0, 0, BELT)); [leg(B, k, t) for k in (-1, 1)]
    def bend(P): Q = (np.asarray(P, float) - mid) @ R.T + mid; w = ease((np.asarray(P)[..., 2:3] - 36.5) / 5); return np.asarray(P) * (1 - w) + Q * w
    trunk(B, t, br, bend); SL, SR = (bend(np.array([[s * 7.9, .3, 47.7 + .45 * br]]))[0] for s in (1, -1))
    arm(B, -1, SR, np.array((-12.4 - .2 * idle, -3.6 + .3 * idle, 29.6 + .3 * br)), np.array((-.35, 1, 0)), unit((-.12, -.25, -.96)), .24 + .03 * idle, unit((-1., -.25, .1)))
    hold = arm(B, 1, SL, np.array((4.6, -8.9 + .2 * idle, 33.0 + .3 * br)), np.array((1., .7, -.4)), unit((-.88, -.42, -.18)), .85, unit((-.28, -.80, .50))); dagger(B, hold, np.array((.42, -.34, -.84)))
    top = bend(np.array([[0, -.5, 57.4 + .5 * br]]))[0]; head(B, top, -.12 + .04 * math.sin(TAU * 2 * t), -.06 + .025 * math.sin(TAU * 2 * t), False, t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.4, tall=1.14)
