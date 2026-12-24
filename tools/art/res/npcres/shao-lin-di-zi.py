"""Đệ tử Thiếu Lâm (少林罗汉), the monk in Ba Lăng Huyện, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a shaved head, bare strong arms, a worn teal vest with dark red edges and a deep open neck, a thin dark belt,
wide brown trousers that end under the knee, teal leg wraps, dark red shoes, shining black wrist guards.
Both arms hang relaxed. He only breathes.
  tools/art/art draft shao-lin-di-zi-st         a fast look next to the original
  tools/art/art render shao-lin-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.95, (1.08, 1.05, 1.02)
TEAL, EDGE, BROWN, WRAP, SHOE, BELTC = map(np.array, ((.195, .400, .390), (.210, .026, .024), (.165, .140, .105), (.270, .540, .520), (.130, .042, .045), (.030, .036, .062)))
SKIN, BROW, BLACK, STEEL = map(np.array, ((.700, .340, .150), (.040, .024, .018), (.020, .020, .024), (.520, .530, .540)))
Z1, A1, B1 = np.array([(40.0, 7.1, 5.0), (43, 7.3, 5.2), (47, 8.3, 5.8), (51, 9.3, 6.2), (54, 9.5, 5.9), (56.2, 8.6, 5.0), (57.8, 6.2, 4.0), (59, 4.1, 3.4), (60.4, 3.1, 3.0), (63, 2.8, 2.8)]).T      # the chest
BELT = 41.4
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Wide trousers that hang over the top of the wraps, teal wraps, a dark red cloth shoe."""
    H, A = np.array((k * 3.9, .3, 36.0)), np.array((k * 6.7, .3, 3.4)); v, P, _ = limb(H, A, np.array((k * .4, -1, 0)), 16.4, 16.4); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k)
    j = v < .715; w = v[j][:, None]; r = np.interp(w, (0, .12, .30, .48, .60, .66, .695, .715), (3.9, 4.4, 4.5, 4.4, 4.5, 4.4, 3.9, 2.7)); f = .045 * np.sin(5 * th + 7 * w + k) + .035 * np.sin(11 * th - 4 * w + .3 * flow) + .050 * np.sin(38 * w + 1.9 * np.sin(th + k)) * np.exp(-((w - .60) / .10) ** 2) + .03 * np.sin(24 * w + 1.6 * np.sin(th)) * (w < .5)
    C = np.broadcast_to(BROWN, (len(w), m, 3)) * (1 + 2.8 * f)[..., None]; C = paint(C, np.abs(w - .675) < .006, BROWN * .4); C = paint(C, np.abs(np.cos(th)) > .996, BROWN * .55); C = C * (1 + .30 * np.random.default_rng(3 + k).uniform(-1, 1, C.shape[:2]))[..., None]; C = C * (1 - .32 * ease((w - .3) / .4) * (.4 + .7 * noise((len(w), m), (4, 9), 11 + k)))[..., None]; B.tube(P[j], r * (1 + f), worn(C, 60 + k, .30), m, 1., side)
    j = v > .64; w = v[j][:, None]; wrap = np.sin(w * 120 + 1.2 * np.sin(th + k)); C = np.broadcast_to(WRAP, (j.sum(), m, 3)) * (.95 + .10 * wrap)[..., None]; C = C * (1 - .35 * ease((w - .86) / .14))[..., None]; B.tube(P[j], np.interp(w, (.64, .76, .90, 1), (3.2, 3.1, 2.5, 2.6)) * (1 + .018 * wrap), worn(C, 66 + k, .34), m, 1., side)
    R = rot(k * .22, 0); u = np.linspace(0, 1, 50); y = 3.0 - 11.2 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.9, 2.8, 3.1, 2.0, 1.4, 1.0, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.3, 1.85, 2.0, 2.25, 2.4, 1.7, .15)); up = np.sin(th)
    z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 2.4; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(SHOE, Q.shape); C = paint(C, (np.abs(np.cos(th)) < .09) & (up > 0) & (u[:, None] > .4), SHOE * .4); C = paint(C, (up > .2) & (np.abs(u[:, None] - .42) < .025), SHOE * 2.2); C = paint(C, up < -.55, SHOE * .5 + .035); B.grid(Q @ R.T + A, worn(C, 68 + k, .24))


def lap(z): return np.interp(z, (31, 41, 42, 52.5, 60), (-1.6, -4.0, -4.2, 0.6, 5.2))                            # the edge of the left side, that lies over the right one


def vest(B, t, br, roll):
    at = np.array([0, 0, BELT]); body = lambda P: turn(P, at, 0, roll); flow = lambda lag: math.sin(TAU * 2 * t - lag)
    m = 200; ph = np.linspace(0, TAU, m, endpoint=False)[None]; z = np.linspace(28.6, 41, 40)[:, None]; r = np.interp(z, (28.6, 31, 41), (.15, .95, 1)); B.grid(xyz([7.0 * r * np.cos(ph), 4.8 * r * np.sin(ph), z], -1), worn(np.broadcast_to(BROWN * .8, (40, m, 3)), 9, .2))
    n, m = 110, 380; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); v = np.linspace(0, 1, n)[:, None]; hem = 30.6 + .30 * np.sin(4 * ph + 1); z = 41.6 + (hem - 41.6) * v; a, b = 7.15 + 2.2 * v ** .8, 5.05 + 1.9 * v ** .8                              # the short skirt
    f = v * (.045 * np.sin(9 * ph + 1.4 * np.sin(2 * ph) + .2 * flow(.8)) + .022 * np.sin(20 * ph + 2 * v)) + .035 * np.sin(23 * ph + 2 * np.sin(3 * ph)) * np.exp(-v * 6) + .018 * np.sin(z * 1.3 + 2 * X) * v; x = a * X; front = Y < 0; over = x - lap(z); d = .35 * (front & (over > 0)) + v ** 2 * (.25 + .3 * flow(1.0)) * front
    P = xyz([a * X * (1 + f) + .2 * v ** 2 * flow(.9), b * Y * (1 + f) + d * Y, z], -1); C = np.broadcast_to(TEAL, P.shape) * (1 + 3.4 * f)[..., None]; C = C * (1 - .30 * v * (.4 + .7 * noise((n, m), (4, 14), 5)))[..., None]; e = np.where(front & (over > 0), np.minimum(over, z - hem), z - hem); C = paint(C, e < 1.05, EDGE); C = paint(C, np.abs(e - 1.22) < .17, TEAL * .35); C = worn(C, 14, .44); B.grid(P, C); B.grid(P * (.955, .94, 1), C * .4)
    n, m = 210, 380; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda q: np.sign(q) * np.abs(q) ** .88; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); z = np.linspace(40.0, 63, n)[:, None]; w = (z - 40) / 23; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.03
    left = x - lap(z); right = -np.interp(z, (50.3, 60), (.4, 5.0)) - x; dist = np.where(front, np.where(z > 50.3, np.maximum(left, right), 1e3), np.abs(x) - np.clip((z - 57.6) * 2.4, 0, 9)); skin = np.where(front, (dist < 0) & (z > 50.3), (z > 58.4)); skin = skin | (z > 60)
    f = (.055 * np.sin((z + .05 * x ** 2 * front) * 1.25 + .5 + .35 * x) * np.exp(-((z - 46.5) / 4.6) ** 2)) * np.where(front, 1.1, .7) + .045 * np.sin(19 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 8) + .018 * np.sin(5 * ph + 9 * w); f = np.where(skin, 0, f); grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi)
    band = ~skin & np.where(front, ((left >= 0) & (left < 1.15)) | ((right >= 0) & (right < 1.15) & (z > 50.3) & (left < 0)), z > 57.2); over = front & (left >= 0); pec = front * (.50 * np.exp(-((np.abs(x) - 3.4) / 2.6) ** 2 - ((z - 52.4) / 2.6) ** 2) - .25 * np.exp(-(x / .55) ** 2) * (z > 49) * (z < 56)); bone = front * np.exp(-((z - 57.6 - .12 * np.abs(x)) / .5) ** 2) * (np.abs(x) > .8) * skin
    d = .30 * band + .28 * over - .40 * skin + .22 * bone; P = xyz([a * X * (1 + f) * grow + d * X, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y + pec * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(TEAL, P.shape) * (1 + 3.4 * f + .22 * pec)[..., None]; C = paint(C, np.abs(np.cos(ph)) > .9994, TEAL * .4); C = worn(C, 20, .46); S = np.broadcast_to(SKIN, P.shape) * (1 + .55 * pec + .22 * bone + .08 * noise((n, m), (9, 14), 77))[..., None]; C = paint(C, skin, S); C = paint(C, band, worn(np.broadcast_to(EDGE, P.shape), 23, .3)); C = paint(C, ~skin & front & (np.abs(left - 1.32) < .17), TEAL * .3); C = paint(C, over & (left < .16), EDGE * .3); B.grid(body(P), C)
    for s in (-1, 1):                                                                                              # the vest ends on the shoulder with a wide red edge round the arm hole
        n, m = 40, 120; v = np.linspace(0, 1, n)[:, None]; g = np.linspace(-2.35, 2.35, m)[None]; o = 4.7 * np.sin(v * 1.45); P = xyz([s * (5.0 + o * np.cos(g * .52)), .2 + (1.6 + 3.9 * v) * np.sin(g) * .98, 58.2 - .7 * v - 2.0 * v ** 2.2 - 1.6 * np.clip(np.abs(g) - .5, 0, 3) ** 1.6 * (.45 + .55 * v) + .10 * np.sin(9 * g) * v + .5 * br], -1); e = (1 - v) * 6.0 * np.ones_like(g)
        C = np.broadcast_to(TEAL, P.shape) * (1.04 + .12 * np.sin(8 * g + 3 * v))[..., None]; C = worn(C, 50 + s, .42); C = paint(C, e < 1.6, EDGE); C = paint(C, np.abs(e - 1.77) < .17, TEAL * .35); P = body(P); B.grid(P, C, False); B.grid(P - (0, 0, .45), C * .45, False)
    ph = np.linspace(0, TAU, 220, endpoint=False)[None]; z = np.linspace(-1, 1, 30)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); line = np.sin(z * 7 + .9 * np.sin(3 * ph)); P = xyz([(7.05 + .75 * k + .06 * line) * np.cos(ph), (5.0 + .85 * k + .06 * line) * np.sin(ph), BELT + 1.05 * z], -1); B.grid(P, worn(np.broadcast_to(BELTC, P.shape) * (1 + .45 * line)[..., None], 30, .26))
    for q, lag in ((-.5, 0), (.7, .7)): u = np.linspace(0, 1, 16); B.tube(xyz([-5.0 + q * (.4 + u) + .2 * u ** 2 * flow(lag), -5.0 - .5 * u + .25 * u ** 2 * flow(lag + .4), BELT - .3 - (4.6 + q) * u], -1), np.interp(u, (0, .2, 1), (.5, .42, .5)), BELTC * 1.5, 8, .4)
    B.ball((-5.0, -4.75, BELT), (.85, .6, .85), BELTC * 1.3, 10)


def arm(B, s, S, wrist, pole, aim, bend, up, t):
    """A strong bare arm: shoulder, biceps, elbow, lower arm; a polished black wrist guard with cords."""
    v, P, _ = limb(S, wrist, pole, 12.0, 11.2); m = 48; th = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; r = np.interp(w, (0, .08, .20, .32, .44, .52, .62, .74, .86, .95, 1), (2.6, 2.8, 2.7, 2.6, 2.25, 2.08, 2.25, 2.05, 1.65, 1.4, 1.35)); T = P[-1] - P[-4]; T /= np.linalg.norm(T); ref = ('carried', (0, 1., 0)); out = np.cos(th) * -s
    cut = .045 * np.sin(2 * th + .6) * np.exp(-((w - .29) / .12) ** 2) - .022 * np.exp(-((w - .19 - .05 * np.cos(th - 1.2)) / .045) ** 2) * np.clip(-np.sin(th), 0, 1) - .03 * np.exp(-((np.sin(th) - .1) / .22) ** 2) * np.exp(-((w - .66) / .12) ** 2); C = np.broadcast_to(SKIN, (len(v), m, 3)) * (1 + 4.2 * cut + .07 * noise((len(v), m), (8, 5), 31 + s))[..., None]
    B.tube(P, r * (1 + cut), C, m, 1., ref); j = (v > .715) & (v < .965); w = v[j][:, None]; q = (w - .715) / .25; cord = np.abs(np.sin(q * math.pi * 5)) ** 14; plate = np.exp(-((np.sin(th + .9 * s) + .55) / .30) ** 2)
    C = BLACK * (1 + 1.2 * cord)[..., None] + STEEL * (1.25 * plate * (1 - .7 * cord) * (.75 + .25 * noise((len(w), m), (5, 9), 35 + s)))[..., None]; C = paint(C, (q < .07) | (q > .93), BLACK * .6); B.tube(P[j], np.interp(w, (.715, .74, .94, .965), (2.2, 2.4, 1.9, 1.7)) * (1 - .05 * cord), C, m, 1., ref); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


def head(B, at, yaw, nod, t):
    """A shaved head: a grey shade where the hair was, strong brows, flat ears."""
    G = Body(); man_face(G, SKIN, BROW, False, .5); P, C = G.V[0], G.C[0]; x, y, z = P.T; line = np.interp(np.arctan2(np.abs(x), -y), (0, .6, .95, 1.25, 1.6, 2.2, math.pi), (3.0, 2.8, 1.7, 1.2, .8, -1.6, -2.4)); k = ease((z - line) / .9); grain = np.random.default_rng(6).uniform(-1, 1, len(x)); G.C[0] = C * (1 - k[:, None] * np.array((.15, .11, .05)) * (1 + .5 * grain[:, None])) * (1 + .10 * ease((z - 3) / 2))[:, None]
    back = ease((y - .2) / 2.5) * np.exp(-((z - 1.0) / 3.4) ** 2); G.V[0] = np.stack([x * (1 + .05 * np.exp(-((z - 2) / 2) ** 2)), y + .45 * back, z], -1); ears(G, SKIN)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * (1.02, 1.0, .93), yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); roll = .010 * math.sin(TAU * 2 * t); at = np.array([0, 0, BELT])
    for k in (-1, 1): leg(B, k, t)
    vest(B, t, br, roll)
    for s in (-1, 1):
        S = turn(np.array([[s * 9.6, .3, 54.6 + .4 * br]]), at, 0, roll)[0]; idle = .35 * math.sin(TAU * 2 * t - .5 + s * .4); wrist = np.array((s * 14.6 + .4 * idle, -1.4 + .5 * idle, 32.6 + .4 * br))
        arm(B, s, S, wrist, np.array((s * .35, 1, 0)), np.array((s * .10, -.18, -1.)), .30 + .05 * idle, np.array((s * 1., -.25, 0)), t)
    top = turn(np.array([[0, -.3, 61.2 + .5 * br]]), at, 0, roll)[0]; B.tube([top - (0, -.5, 4), top + (0, -.2, 0), top + (0, -.2, 3.2)], (2.95, 2.75, 2.5), SKIN * .86, 20); head(B, top + (0, -.9, 4.6), .03 * math.sin(TAU * 2 * t), -.12 + .02 * math.sin(TAU * 2 * t), t); return B


render(RID, person, SIZE, (FOOT[0] - 2, FOOT[1]), FRAMES, gamma=GAMMA, gain=GAIN, lift=1.3, tall=1.05)
