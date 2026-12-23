"""Đệ tử Thiên Vương (天王将领), the captain near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a strong man with the feet wide apart, a dark gold tunic with bright yellow edges and two bands on each shoulder,
an open neck, a pale belt, rust trousers tied under the knee, grey leg wraps, black and white shoes, a red cap with its tip to the back, black hair.
The left hand goes up beside the forehead.
  tools/art/art draft tian-wang-di-zi-st         a fast look next to the original
  tools/art/art render tian-wang-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.75, (.84, .89, .86)
CLOTH, EDGE, RUST, PALE, WRAP, CAP = map(np.array, ((.285, .165, .014), (.700, .590, .190), (.255, .108, .068), (.500, .500, .520), (.300, .300, .310), (.430, .125, .062)))
SKIN, HAIR, BLACK, WHITE = map(np.array, ((.640, .395, .275), (.030, .028, .030), (.022, .020, .022), (.700, .690, .660)))
Z1, A1, B1 = np.array([(35.5, 7.2, 5.0), (39, 7.2, 5.2), (43, 7.8, 5.7), (47, 8.4, 6.0), (50.5, 8.6, 5.7), (53, 7.9, 4.9), (54.8, 5.8, 4.0), (56, 4.0, 3.4), (57.4, 3.1, 3.0), (59.5, 2.9, 2.9)]).T      # the chest
BELT = 37.0
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)
side = ('carried', (1., 0, 0))


def leg(B, k, t):
    """Wide trousers that are tied under the knee and hang over the tie, grey wraps, a black shoe with a white top."""
    H, A = np.array((k * 3.7, .3, 32.5)), np.array((k * 8.0, .3, 3.6)); v, P, _ = limb(H, A, np.array((k * .5, -1, 0)), 14.6, 14.6); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k)
    j = v < .765; w = v[j][:, None]; r = np.interp(w, (0, .12, .30, .48, .535, .56, .60, .67, .73, .765), (3.9, 4.2, 4.2, 4.1, 3.8, 3.6, 4.3, 4.7, 4.1, 2.6)); f = .05 * np.sin(5 * th + 8 * w + k) + .035 * np.sin(11 * th - 4 * w + .3 * flow) + .05 * np.sin(22 * th) * np.exp(-((w - .56) / .06) ** 2) + .05 * np.sin(40 * w + 1.9 * np.sin(th + k)) * (w < .5)
    C = np.broadcast_to(RUST, (len(w), m, 3)) * (1 + 2.6 * f)[..., None]; C = paint(C, np.abs(w - .558) < .020, EDGE * .85); C = paint(C, np.abs(w - .585) < .008, RUST * .35); C = C * (1 - .28 * ease((w - .3) / .4) * (.4 + .7 * noise((len(w), m), (4, 9), 11 + k)))[..., None]; B.tube(P[j], r * (1 + f), worn(C, 60 + k, .28), m, 1., side)
    j = v > .70; w = v[j][:, None]; wrap = np.sin(w * 150 + 1.1 * np.sin(th + k)); C = np.broadcast_to(WRAP, (j.sum(), m, 3)) * (.95 + .38 * wrap)[..., None]; B.tube(P[j], np.interp(w, (.70, .80, .92, 1), (2.9, 2.85, 2.5, 2.7)) * (1 + .035 * wrap), worn(C, 66 + k, .34), m, 1., side)
    R = rot(k * .42, 0); u = np.linspace(0, 1, 50); y = 3.0 - 11.6 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.9, 2.8, 3.1, 2.0, 1.35, .9, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.3, 1.85, 2.0, 2.25, 2.4, 1.6, .15)); up = np.sin(th)
    z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 2.6; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(BLACK, Q.shape); C = paint(C, (up > .42) & (u[:, None] > .28) & (u[:, None] < .90), WHITE); C = paint(C, (np.abs(np.cos(th)) < .08) & (up > 0) & (u[:, None] > .3) & (u[:, None] < .9), WHITE * .45); C = paint(C, up < -.55, BLACK * 2.2); B.grid(Q @ R.T + A, worn(C, 68 + k, .24))


def tunic(B, t, br, roll):
    at = np.array([0, 0, BELT]); body = lambda P: turn(P, at, 0, roll); flow = lambda lag: math.sin(TAU * 2 * t - lag)
    m = 200; ph = np.linspace(0, TAU, m, endpoint=False)[None]; z = np.linspace(22.8, 36.5, 40)[:, None]; r = np.interp(z, (22.8, 25, 36.5), (.15, .95, 1)); B.grid(xyz([6.9 * r * np.cos(ph), 4.8 * r * np.sin(ph), z], -1), worn(np.broadcast_to(RUST * .7, (40, m, 3)), 9, .2))
    for face in (-1, 1):                                                                                           # the skirt: a front and a back part, open at both sides
        n, m = 100, 200; v = np.linspace(0, 1, n)[:, None]; w = np.linspace(-1, 1, m)[None]; hem = 21.8 + .9 * np.abs(w) ** 2 + .25 * np.sin(6 * w); z = 37.0 + (hem - 37.0) * v; ph = face * math.pi / 2 + w * (math.pi / 2 - .02 - .16 * v); a, b = 7.4 + 2.3 * v, 5.2 + (3.1 if face < 0 else 2.9) * v ** .7
        droop = z + 2.6 * (1 - w ** 2); swag = np.sin(droop * 1.55 + (1.2 if face > 0 else 0)) * np.exp(-((v - .42) / .34) ** 2) * (1 - np.abs(w) ** 3) * (.80 if face < 0 else .38); f = swag + .22 * v * np.sin(8 * w + 1 + face) + .12 * np.sin(19 * w) * np.exp(-v * 7); lift = v ** 2 * (.35 + .45 * flow(1.0 + .5 * face)); curl = np.abs(w) ** 6 * v * .9
        P = xyz([(a + f + curl) * np.cos(ph) + v ** 2 * .35 * flow(.9), (b + f + curl + lift) * np.sin(ph), z], -1); edge = np.minimum((z - hem) * 1.0, (1 - np.abs(w)) * 12.0); C = np.broadcast_to(CLOTH, P.shape) * (1 + .75 * f)[..., None]; C = paint(C, edge < 1.15, EDGE); C = paint(C, np.abs(edge - 1.32) < .17, CLOTH * .30); C = C * (1 - .30 * v * (.4 + .7 * noise((n, m), (4, 9), 5 + face, False)))[..., None]; C = worn(C, 14 + face, .42); B.grid(P, C, False); B.grid(P * (.95, .93, 1), C * .4, False)
    n, m = 200, 340; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .90; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); z = np.linspace(35.5, 59.5, n)[:, None]; w = (z - 35.5) / 24; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.03; open_ = np.where(front, np.clip((z - 48.2) * .70, 0, 6), np.clip((z - 53.6) * 1.5, 0, 6)); dist = np.abs(x) - open_; low = np.where(front, 48.2, 53.6); skin = (dist < 0) & (z > low)
    droop = z + .055 * x ** 2 * front; f = (.075 * np.sin(droop * 1.25 + .5) * np.exp(-((z - 42.5) / 4.5) ** 2) * (1 - .4 * np.abs(X))) * np.where(front, 1.2, .7) + .045 * np.sin(17 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 7) + .018 * np.sin(5 * ph + 9 * w); grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi)
    band = ~skin & ((dist < 1.45) & (z > low - 1.0)) | front & (np.abs(x) < .62) & (z > 45.4) & (z < 48.8); d = .42 * band - .45 * skin; muscle = np.where(front, .25 * np.exp(-((np.abs(x) - 3.0) / 2.4) ** 2 - ((z - 48.5) / 2.4) ** 2) - .12 * np.exp(-(x / .5) ** 2) * (z > 47), 0); P = xyz([a * X * (1 + f) * grow + d * X, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y + muscle * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(CLOTH, P.shape) * (1 + 3.6 * f)[..., None]; piping = np.abs(np.abs(x) - 6.0 - .02 * (z - 47) ** 2) < .28; C = paint(C, front & piping & (z > 41), EDGE * .62); C = paint(C, skin, SKIN * (1 + .4 * muscle)[..., None]); C = paint(C, band, EDGE); C = paint(C, ~skin & (np.abs(dist - 1.6) < .17) & (z > low), CLOTH * .3); B.grid(body(P), worn(C, 20, .42))
    z = np.linspace(-1, 1, 34)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); line = np.sin(z * 8 + .9 * np.sin(3 * ph)); P = xyz([(7.2 + .95 * k + .08 * line) * np.cos(ph), (5.05 + .95 * k + .08 * line) * np.sin(ph), BELT + 1.55 * z - .25 * np.sin(ph) * -1], -1); B.grid(P, worn(np.broadcast_to(PALE, P.shape) * (1 + .22 * line)[..., None], 30, .26))


def arm(B, s, S, wrist, pole, aim, curl, up, t):
    """A loose sleeve with two yellow bands at the shoulder; it ends in the middle of the lower arm with a pale cuff."""
    v, P, _ = limb(S, wrist, pole, 11.3, 10.3); m = 60; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .80; w = v[j][:, None]; flow = math.sin(TAU * 2 * t - 1 + s); r = np.interp(w, (0, .06, .20, .42, .58, .72, .80), (2.5, 3.0, 3.05, 2.6, 2.7, 3.1, 3.2)); T = P[-1] - P[-4]; T /= np.linalg.norm(T); flat = math.sqrt(max(0, 1 - T[2] ** 2))
    f = .075 * np.sin(w * 46 + 1.8 * np.sin(th + s)) * np.exp(-((w - .52) / .14) ** 2) + .045 * np.sin(w * 26 + 2 * th + 2 * s) + .055 * np.sin(5 * th + 5 * w + .4 * flow) * np.clip(w * 3 - 1.3, 0, 1); bands = (np.abs(w - .115) < .030) | (np.abs(w - .265) < .028); C = np.broadcast_to(CLOTH, (len(w), m, 3)) * (1 + 2.8 * f)[..., None]; C = paint(C, bands, EDGE); C = paint(C, (np.abs(w - .155) < .008) | (np.abs(w - .303) < .008), CLOTH * .3); C = paint(C, w > .770, PALE * 1.15)
    ref = ('carried', (0, 1., 0)); B.tube(P[j], r * (1 + f + .045 * bands), worn(C, 40 + s, .38), m, 1., ref); q = B.V[-1].reshape(-1, m, 3); c = np.concatenate([P[j][:1], P[j], P[j][-1:]])[:, None, 2]; g = .8 * flat * ease((w - .42) / .34); g = np.concatenate([g[:1], g, g[-1:]]); q[..., 2] += np.where(q[..., 2] < c, (q[..., 2] - c) * g, 0); B.V[-1] = q.reshape(-1, 3)
    i = v > .62; w = v[i]; C = np.where(((w > .84) & (w < .97))[:, None], PALE * (1 + .3 * np.sin(w * 230))[:, None], SKIN); B.tube(P[i], np.interp(w, (.6, .83, .85, .97, 1), (2.0, 1.75, 1.95, 1.75, 1.45)), C, 18, 1., ref); hand(B, s, P[-1] + T * .1, aim, curl, up, SKIN)


BOB = ((5.0, .8, .6, .9), (4.3, 2.9, .7, 3.4), (2.5, 3.6, .85, 4.2), (0, 3.75, 1.0, 4.25), (-2.4, 3.55, 1.3, 3.8), (-3.8, 3.1, 1.7, 3.2), (-5.0, 2.1, 2.0, 2.1), (-5.8, .2, 2.2, .2))


def head(B, at, yaw, nod, blink, t):
    G = Body(); man_face(G, SKIN, HAIR, blink); sw = lambda lag: .45 * math.sin(TAU * 2 * t - lag); hair_mass(G, HAIR, sw, BOB, 3.0); locks(G, HAIR * 1.6, sw, 150, 5, 3.7, -2.6, 1.45)
    for s in (-1, 1): G.ball((s * 3.2, -.1, -.45), (.42, .85, 1.3), SKIN * .8, 12); G.tube([(s * 3.05, -1.2, 2.2), (s * 3.2, -1.1, .2), (s * 3.05, -1.0, -1.7)], (.55, .5, .12), HAIR, 8, .6)
    # the soft cap: a yellow band round the forehead, a stripe in the middle, the tip falls to the back
    n, m = 110, 160; v = np.linspace(0, 1, n)[:, None]; th = np.linspace(0, TAU, m, endpoint=False)[None]; k = v[:, 0]; keys = (0, .10, .16, .34, .55, .74, .88, 1); cy = np.interp(k, keys, (.45, .45, .5, .9, 1.9, 3.9, 5.9, 7.2)); cz = np.interp(k, keys, (2.0, 3.0, 3.5, 4.7, 5.5, 5.7, 5.0, 4.1)); rx = np.interp(k, keys, (4.05, 4.15, 4.2, 4.6, 4.2, 2.8, 1.4, .15)); ry = np.interp(k, keys, (4.65, 4.75, 4.8, 4.6, 3.8, 2.3, 1.2, .12)); ker = np.hanning(13)[1:-1]; ker /= ker.sum()
    cy, cz, rx, ry = (np.convolve(np.pad(q, 5, 'edge'), ker, 'valid')[:, None] for q in (cy, cz, rx, ry)); tilt = np.interp(k, (0, .2, .5, .8, 1), (.10, .10, .35, .95, 1.25))[:, None]; f = (.034 * np.sin(5 * th + 6 * v) + .034 * np.sin(21 * v + 1.6 * np.cos(th))) * (v > .16) + .012 * np.sin(20 * th) * (v < .16); y = ry * np.sin(th) * (1 + f); tail = np.clip(v * 2 - 1, 0, 1) ** 2
    P = xyz([rx * np.cos(th) * (1 + f) + tail * 1.2 * sw(1.1), cy + y * np.cos(tilt), cz - y * np.sin(tilt) + tail * .8 * sw(.6)], -1); C = np.broadcast_to(CAP, P.shape) * (1 + 3 * f)[..., None]; C = paint(C, v < .13, EDGE * .85); C = paint(C, np.abs(v - .145) < .016, CAP * .3); C = paint(C, (np.abs(P[..., 0]) < .62) & (np.sin(th) < 0) & (v > .13) & (v < .62), EDGE * .85); C = paint(C, (v < .13) & (np.abs(np.sin(9 * th + 24 * v)) < .28), EDGE * .45); G.grid(P, worn(C, 90, .22)); G.ball((0, -4.45, 2.6), (.75, .5, .75), CAP * .9, 10)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * .95, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); up = float(ease((f - 8) / 13) * ease((43 - f) / 13)); rub = up * math.sin(TAU * 4 * t); roll = .012 * math.sin(TAU * t); at = np.array([0, 0, BELT])
    for k in (-1, 1): leg(B, k, t)
    tunic(B, t, br, roll)
    for s in (-1, 1):
        S = turn(np.array([[s * 8.3, .2, 51.2 + .4 * br]]), at, 0, roll)[0]; idle = .35 * math.sin(TAU * 2 * t - .5 + s * .4); W0 = np.array((s * 10.7 + .4 * idle, -1.6 + .5 * idle, 32.4 + .4 * br)); k = up if s > 0 else 0.
        W1 = np.array((7.4 + .5 * rub, -7.2, 59.6 + .4 * br + .3 * rub)); wrist = lerp(W0, W1, k) + np.array((6.5, -7.5, 0)) * math.sin(math.pi * k); arm(B, s, S, wrist, lerp((s * .55, 1, 0), (1, .1, -.75), k), lerp((s * .02, -.16, -1.), (-.50, .05, .86), k), lerp(.34 + .05 * idle, .22 + .10 * rub, k), lerp((s * 1., -.25, 0), (.35, -.90, .25), k), t)
    top = turn(np.array([[0, -.3, 56.8 + .5 * br]]), at, 0, roll)[0]; head(B, top + (0, -.9, 4.6), .05 * math.sin(TAU * t), -.10 + .025 * math.sin(TAU * 2 * t) + .03 * up, f in (4, 5, 28, 29), t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-3.4, tall=1.085)
