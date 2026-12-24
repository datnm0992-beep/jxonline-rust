"""Đệ tử Thúy Yên (翠烟花使), the swordswoman in Ba Lăng Huyện, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: black hair pinned up with a gold pin, a pink jacket with a light blue collar, a pale belt and a pale hem,
olive upper sleeves with a brown band, pale green lower sleeves, a long skirt in rose, blue and grey-green, a slim sword on the back.
The left hand is in front of the hip, the right arm hangs. She only breathes.
  tools/art/art draft cui-yan-di-zi-st         a fast look next to the original
  tools/art/art render cui-yan-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.86, .92, .88)
PINK, PLUM, PALE, SKY, OLIVE, TAN, MINT = map(np.array, ((.470, .190, .380), (.200, .065, .155), (.500, .420, .470), (.200, .400, .470), (.115, .130, .052), (.330, .150, .030), (.430, .540, .455)))
ROSE, BLUE, SAGE, NAVY, GOLD, HAIR, SKIN = map(np.array, ((.300, .135, .120), (.125, .140, .270), (.235, .285, .215), (.045, .050, .120), (.640, .430, .050), (.026, .024, .032), (.660, .440, .330)))
ZR, AR, BR = np.array([(1.2, 6.8, 5.2), (12, 6.4, 4.9), (24, 5.9, 4.5), (32, 5.3, 4.1), (39, 4.3, 3.4)]).T                                                                                             # the skirt
ZJ, AJ, BJ = np.array([(26.0, 6.8, 5.2), (31, 6.2, 4.7), (36, 5.0, 3.9), (39, 4.6, 3.6), (42.5, 5.0, 3.9), (47, 5.7, 4.3), (50.2, 6.2, 4.2), (52.2, 5.2, 3.6), (53.6, 3.3, 2.8), (54.6, 2.1, 2.2), (55.6, 1.7, 1.8)]).T      # the jacket
BELT = 38.8
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)


def bust(x, y, z):
    s = np.where(z > 46.4, 3.2, 2.1); return (1.9 * np.exp(-((np.abs(x) - 2.2) / 1.6) ** 2) + .25 * np.exp(-(x / 1.4) ** 2)) * np.exp(-((z - 46.4) / s) ** 2) * ease(-y / 2.4)


def skirt(B, t):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 190, 420; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(1.2, 39, n)[:, None]; u = 1 - z / 39; a, b = np.interp(z, ZR, AR), np.interp(z, ZR, BR); wind = u ** 2 * .6 * np.sin(TAU * 2 * t - 1.4 * u)
    pleat = np.abs(((ph * 22 / TAU + .02 * np.sin(5 * u + 3 * ph)) % 1) - .5) * 2; f = u ** .55 * (.075 * (pleat ** .7 - .55) + .030 * np.sin(5 * ph + 1.2 * np.sin(2 * ph) + .25 * flow(.5))); P = xyz([a * X * (1 + f) + wind, b * Y * (1 + f) - .3 * u ** 2 * (1 + flow(1.)), z + .25 * np.sin(5 * ph) * (z < 4)], -1); x = a * X + .25 * np.sin(6 * u)
    C = np.where((x > 0)[..., None], SAGE, ROSE) * np.ones((n, 1, 1)); C = paint(C, np.abs(x) < 2.1, BLUE); C = C * (1 + 5.2 * f)[..., None]; C = paint(C, np.abs(np.abs(x) - 2.1) < .16, C * .45); vine = np.abs(z - 5.6 - .8 * np.sin(12 * ph)) < .24; leaf = np.hypot(((ph * 12 / TAU + .25) % 1 - .5) * 3.2, z - 6.4) < .55; C = paint(C, vine | leaf, C * 1.55 + .02); C = paint(C, z < 2.6, C * .55); C = paint(C, np.abs(z - 2.9) < .22, PALE * .7)
    B.grid(P, worn(C * (1 - .34 * u ** 4 * (.4 + .7 * noise((n, m), (5, 18), 5)))[..., None], 10, .22))
    for s in (-1, 1): th = np.linspace(0, TAU, 36, endpoint=False)[None]; q = np.linspace(0, 1, 36)[:, None]; up = np.sin(th); h = np.interp(q, (0, .05, .3, .6, .85, .96, 1), (.05, 1.2, 1.55, 1.75, 1.6, .9, .1)); tp = np.interp(q, (0, .2, .5, .75, .93, 1), (.05, 2.0, 1.7, 1.3, 1.1, .1)); C = np.broadcast_to(NAVY, (36, 36, 3)); C = paint(C, (up > .3) & (np.abs(q - .72) < .04), PALE * .8); B.grid(xyz([s * (3.4 + .9 * q) + h * np.cos(th), 1.5 - 9.0 * q, .9 + np.where(up > 0, up * tp, up * .8)], -1), worn(C, 66 + s, .2))


def jacket(B, t, br):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 250, 380; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(26, 55.6, n)[:, None]; a, b = np.interp(z, ZJ, AJ), np.interp(z, ZJ, BJ); x = a * X; front = Y < -.02; top = z > BELT; w = np.clip((z - BELT) / 17, 0, 1); u = np.clip((BELT - z) / 12.8, 0, 1)
    f = u ** .8 * (.055 * np.sin(8 * ph + 1.2 * np.sin(2 * ph) + .2 * flow(.6)) + .030 * np.sin(19 * ph + 2 * u)) + .040 * np.sin(21 * ph + 2 * np.sin(3 * ph)) * np.exp(-np.abs(z - BELT) / 2.4) + top * (.016 * np.sin(13 * w - 2 * np.abs(x) / 5 + .6)); grow = 1 + .018 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); hem = .45 * np.sin(4 * ph + 1) * u ** 5
    vee = (z - 45.2) * .37; dist = np.abs(x) - vee; neck = front & (dist < 0) & (z > 45.2) | (z > 54.0); closed = front & (dist < 0) & (z > 45.2) & (z < 51.6 - .25 * np.abs(x)); neck = neck & ~closed; collar = closed | ~neck & (front & (dist < 1.25) & (z > 44.0) | ~front & (z > 52.7)); d = .26 * (collar & ~closed) - .22 * neck; P = xyz([a * X * (1 + f) * grow + d * X + .35 * u ** 2 * flow(.9), b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y - .35 * u ** 2 * (1 + flow(1.)) * front, z + hem + .5 * br * w * top], -1); P[..., 1] -= bust(P[..., 0], P[..., 1], z)
    C = np.broadcast_to(PINK, P.shape) * (1 + 3.4 * f)[..., None]; low = ease((46.0 - z) / 1.6) * top + 0 * ph; C = lerp(C, PLUM * (1 + 3 * f)[..., None], low[..., None] * .85); C = lerp(C, PLUM * 1.7 * (1 + 3 * f)[..., None], (.45 * (~top) * (1 - u) * np.ones_like(ph))[..., None])
    row = np.round(z / 2.9); q = np.abs(z / 2.9 - row); flower = (np.sin(12 * ph + math.pi * (row % 2)) > .62) & (q < .22); C = paint(C, flower, C * 1.35 + .012); gap = x + 3.4 + .8 * u; C = paint(C, front & ~top & (np.abs(gap) < .85), PALE * .92); C = paint(C, front & ~top & (np.abs(np.abs(gap) - 1.0) < .15), PLUM * .7); C = paint(C, z < 28.2, PALE); C = paint(C, np.abs(z - 28.45) < .22, PLUM * .8); C = paint(C, (np.abs(z - 27.2) < .22) & (np.sin(40 * ph) > 0), PLUM * 1.6)
    C = paint(C, collar, SKY); C = paint(C, closed, SKY * .72); C = paint(C, closed & (np.abs(x - .9 * (z - 48.4) * .44) < .14), SKY * .35); C = paint(C, collar & front & (np.abs(dist - .62) < .14), SKY * 1.5); C = paint(C, front & (np.abs(dist - 1.40) < .17) & (z > 44.0) & (z < 54), PLUM * .7); C = worn(C, 20, .22); C = paint(C, neck, SKIN * .93); B.grid(P, C)
    z = np.linspace(-1, 1, 40)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); g = .08 * np.sin(7 * z + 2.5 * np.sin(2 * ph)); P = xyz([(4.65 + (.65 + g) * k) * X, (3.65 + (.65 + g) * k) * Y, BELT + 1.7 * z], -1); C = np.broadcast_to(PALE * 1.1, P.shape) * (1 + 1.8 * g)[..., None]; C = paint(C, np.abs(z) < .10, PINK * .8); B.grid(P, worn(C, 30, .16)); v = np.linspace(0, 1, 24); B.ball((-2.4, -4.2, BELT), (.95, .6, .85), PALE, 12)
    for j, l in ((-1, 8.5), (1, 10.5)): B.tube(xyz([-2.5 + j * (.35 + .5 * v) + .6 * v ** 2 * flow(1.2 + .3 * j), -4.4 - 1.5 * np.sin(v * 1.5) - .3 * v, BELT - .4 - l * v], -1), .32 + .22 * v, PALE * (1.0 - .25 * v)[:, None], 8, .45)


def arm(B, s, S, wrist, pole, aim, bend, up, t):
    """A pink shoulder, an olive upper sleeve with a brown band, a full pale green lower sleeve that is tied at the wrist."""
    v, P, _ = limb(S, wrist, pole, 10.2, 9.9); m = 60; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .955; w = v[j][:, None]; flow = math.sin(TAU * 2 * t - 1 + s); T = P[-1] - P[-4]; T /= np.linalg.norm(T); ref = ('carried', (0, 1., 0)); r = np.interp(w, (0, .08, .20, .36, .43, .47, .56, .70, .84, .90, .925, .955), (1.5, 2.0, 2.15, 2.10, 2.25, 1.9, 2.15, 2.40, 2.25, 1.75, 1.45, 1.65))
    f = .05 * np.sin(5 * th + 6 * w + .3 * flow) * (w > .45) + .05 * np.sin(44 * w + 1.8 * np.sin(th + s)) * np.exp(-((w - .52) / .07) ** 2) + .045 * np.sin(9 * th + 2 * w) * np.exp(-((w - .88) / .06) ** 2) + .03 * np.sin(24 * w + 2 * th) * (w < .4); C = np.where((w < .455)[..., None], OLIVE, MINT) * np.ones((1, m, 1)); C = C * (1 + 3.2 * f)[..., None]
    C = paint(C, w < .085 + .02 * np.sin(2 * th), PINK * .92); C = paint(C, np.abs(w - .088 - .02 * np.sin(2 * th)) < .008, PLUM); C = paint(C, (w > .345) & (w < .455), TAN); C = paint(C, (np.abs(w - .40) < .014) & (np.sin(12 * th) > -.2), GOLD * .8); C = paint(C, (np.abs(w - .345) < .008) | (np.abs(w - .455) < .008), TAN * .35); C = paint(C, w > .918, MINT * .62); C = paint(C, np.abs(w - .915) < .007, SAGE * .5); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .16), m, 1., ref)
    B.tube(P[v > .9], np.interp(v[v > .9], (.9, 1), (1.25, 1.10)), SKIN, 16, 1., ref); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


UP = ((5.3, .3, .5, .3), (4.9, 1.9, .6, 2.2), (3.9, 3.0, .7, 3.4), (2.2, 3.6, .85, 4.1), (0, 3.75, 1.05, 4.25), (-1.8, 3.4, 1.4, 3.7), (-3.0, 2.8, 1.7, 2.9), (-4.0, 1.7, 1.8, 1.7), (-4.5, .2, 1.8, .2))


def head(B, at, yaw, nod, t):
    """Hair combed up to a knot that leans to her left, a gold pin with small flowers, one lock beside each cheek."""
    G = Body(); woman_face(G, SKIN, SKIN * .22, False); sw = lambda lag: .4 * math.sin(TAU * 2 * t - lag); hair_mass(G, HAIR, sw, UP, 3.1); locks(G, HAIR * 1.9, sw, 150, 5, 3.6, -1.4, 1.30); v = np.linspace(0, 1, 22)
    for s in (-1, 1):
        for q in range(7): G.tube(xyz([s * (2.7 + .10 * q + .45 * np.sin(v * 2.6)), -1.9 + .28 * q - .25 * v, 2.7 - (5.6 + .35 * (q % 3)) * v], -1), np.interp(v, (0, .3, 1), (.22, .30, .04)), HAIR * (1 + .5 * (q % 3)), 6)
    Q = np.random.default_rng(8).random((90, 5))
    for i, q in enumerate(Q):                                                                                      # the knot: loops of hair from the crown, over and back
        a = i * 2.4; o = 1.35 * math.sqrt(q[0]); u = np.linspace(0, 1, 16); k = np.sin(u * math.pi) * .9; G.tube(xyz([.5 + 1.2 * u + math.cos(a) * o * (1 + .4 * k), 1.6 + math.sin(a) * o * (1 + .4 * k) + .5 * u, 4.6 + 3.7 * np.sin(u * 1.75) - .3 * o * u], -1), np.interp(u, (0, .5, 1), (.42, .55, .25)), HAIR * (.8 + 1.7 * q[4]), 7)
    th = np.linspace(0, TAU, 40); G.tube(xyz([.75 + 1.65 * np.cos(th), 1.7 + 1.65 * np.sin(th), 5.35 + 0 * th], -1), .32, GOLD * .9, 8); G.tube([(-2.9, .4, 5.7), (.6, .6, 6.4), (3.6, .8, 7.2), (4.8, .9, 7.5)], (.18, .30, .32, .50), GOLD, 9)
    for c, r in (((-1.5, -.9, 5.3), .62), ((-2.5, -.3, 4.7), .50), ((-.5, -1.1, 5.7), .46)):
        for a in range(5): G.ball((c[0] + r * .8 * math.cos(a * TAU / 5), c[1] - .15, c[2] + r * .8 * math.sin(a * TAU / 5)), (r * .55, r * .4, r * .55), GOLD * (1.15 if a % 2 else .85), 7)
        G.ball((c[0], c[1] - .3, c[2]), r * .4, PINK, 7)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * (.93, .92, .86), yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t - .5); skirt(B, t); jacket(B, t, br); back_sword(B, (9.0, 5.3, 62.5 + .4 * br), (-5.2, 6.2, 26.5 + .2 * br), np.array((.165, .070, .022)), GOLD * .75, np.array((.060, .085, .090)), np.array((.060, .360, .170)), .95, 8.0)
    S = lambda s: np.array((s * 5.5, .2, 50.7 + .45 * br))
    arm(B, -1, S(-1), np.array((-8.6 + .2 * idle, -1.2 + .3 * idle, 31.2 + .3 * br)), np.array((-.35, 1, 0)), np.array((.02, -.18, -1.)), .24, np.array((-1., -.2, 0)), t); arm(B, 1, S(1), np.array((5.6 + .15 * idle, -7.0, 35.6 + .35 * br)), np.array((1, .55, -.1)), np.array((-.80, -.38, -.42)), .26, np.array((.35, -.80, .50)), t)
    B.tube([(0, .2, 53.4), (0, -.1, 55.6), (0, -.4, 58.0)], (1.75, 1.55, 1.5), SKIN * .90, 16); head(B, np.array((0, -.8, 59.7 + .5 * br)), .03 * math.sin(TAU * 2 * t), -.11 + .02 * math.sin(TAU * 2 * t), t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=0., tall=1.085)
