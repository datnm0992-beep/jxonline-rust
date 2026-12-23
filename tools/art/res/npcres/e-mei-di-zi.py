"""Đệ tử Nga Mi (峨嵋锦衣尼), the nun near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a slim nun with a shaved head, a long green figured robe with a dark crossed collar, a pale sash with a blue cord,
a white open coat with dark red edges and wide sleeves that trail behind the arms, a thin sword in the right hand and the blue scabbard in the left.
Both hands come up with the sword and the scabbard, then go down again.
One script makes both actions. In the attack, the sword goes up, swings far to the right in a crouch, and then thrusts to the front with a long step.
  tools/art/art draft e-mei-di-zi-st         a fast look next to the original; also e-mei-di-zi-at
  tools/art/art render e-mei-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
ACTION = RID.rsplit('-', 1)[1]
GAMMA, GAIN = 1.65, (.86, .87, .86)
WHITE, GREEN, LIGHT, DARK, WINE, NAVY, STEEL, GOLD = map(np.array, ((.640, .635, .625), (.165, .188, .122), (.280, .285, .195), (.040, .042, .036), (.120, .030, .030), (.022, .030, .066), (.520, .530, .560), (.480, .340, .060)))
SKIN = np.array((.660, .455, .345))
ZC, AC, BC = np.array([(9.5, 8.6, 7.0), (18, 7.9, 6.3), (30, 7.0, 5.5), (41, 6.1, 5.2), (47, 6.2, 4.8), (50.8, 6.6, 4.6), (52.9, 5.4, 4.0), (54.2, 3.5, 3.2), (55.3, 2.45, 2.7)]).T      # the coat
ZR, AR, BR = np.array([(3.4, 7.1, 5.1), (15, 6.5, 4.8), (30, 5.7, 4.3), (40, 4.4, 3.6), (44, 4.6, 3.8), (49, 5.2, 4.3), (51.8, 4.8, 3.7), (54.0, 2.9, 2.6), (55.4, 1.7, 1.8), (56.6, 1.45, 1.55), (61.2, 1.45, 1.55)]).T      # the robe
BELT = 41.0
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)


def bust(x, y, z):
    """How far the chest of a woman moves the cloth to the front: a soft rise from the shoulder, a rounder lower side, and the robe stretched between."""
    s = np.where(z > 47.6, 3.3, 2.0); return (2.2 * np.exp(-((np.abs(x) - 2.35) / 1.65) ** 2) + .25 * np.exp(-(x / 1.4) ** 2)) * np.exp(-((z - 47.6) / s) ** 2) * ease(-y / 2.4)


def robe(B, t, br):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 300, 360; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(3.4, 61.2, n)[:, None]; u = np.clip(1 - z / BELT, 0, 1); a, b = np.interp(z, ZR, AR), np.interp(z, ZR, BR); x = a * X; front = Y < -.02; top = z > BELT; w = np.clip((z - BELT) / 18, 0, 1)
    f = u ** .8 * (.045 * np.sin(9 * ph + 1.2 * np.sin(2 * ph) + .2 * flow(.5)) + .024 * np.sin(21 * ph + 3 * u)) + top * (.035 * np.sin(17 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 8) + .016 * np.sin(14 * w - 2 * np.abs(x) / 5)); wind = u ** 2 * .6 * np.sin(TAU * 2 * t - 1.4 * u); grow = 1 + .018 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi)
    lap = x - (z - 47.5) * .62; band = front & (np.abs(lap) < .85) & (z > 43) & (z < 57); under = front & (np.abs(x + (z - 51.6) * .62) < .8) & (z > 48.9) & (lap < 0) & (z < 57); neck = front & (np.abs(x) < (z - 52.6) * .52); d = .26 * band + .16 * under - .22 * neck; P = xyz([a * X * (1 + f) * grow + d * X + wind, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) + d * Y - .5 * u ** 2 * (1 + flow(1.)) * front, z + .5 * br * w * top], -1)
    P[..., 1] -= bust(P[..., 0], P[..., 1], z)
    row = np.round(z / 3.1); q = np.abs(z / 3.1 - row); flower = (np.sin(11 * ph + math.pi * (row % 2)) > .55) & (q < .26); leaf = np.sin(22 * ph + 7 * np.sin(z * .9)) > .86; C = np.broadcast_to(GREEN, P.shape) * (1 + 3.0 * f)[..., None]; C = paint(C, leaf, GREEN * 1.35); C = paint(C, flower, LIGHT * .82)
    q = np.exp(-((np.abs(x) - 2.3) / 1.5) ** 2) * front; C = C * (1 + .42 * q * np.exp(-((z - 49.2) / 1.7) ** 2) - .42 * np.exp(-((np.abs(x) - 2.2) / 2.1) ** 2) * front * np.exp(-((z - 45.0) / 1.0) ** 2) - .22 * front * np.exp(-(x / .7) ** 2) * np.exp(-((z - 47.4) / 2.0) ** 2))[..., None]
    C = paint(C, front & (np.abs(x - 3.6 * (1 - .25 * w)) < .16) & ~top, DARK * 1.6); C = paint(C, z < 6.2, DARK * 1.4); C = paint(C, np.abs(z - 6.5) < .22, LIGHT * .8); C = paint(C, under | band, DARK * 1.3); C = paint(C, front & (np.abs(np.abs(lap) - .95) < .13) & (z > 43) & (z < 57), LIGHT * .9); C = paint(C, neck, SKIN * .92); C = paint(C, front & (np.abs(np.abs(x) - (z - 52.6) * .52 - .35) < .38) & (z > 52.4), WHITE * .95); C = paint(C, z > 55.6, SKIN * .90); C = C * (1 - .35 * u ** 4 * (.4 + .7 * noise((n, m), (5, 18), 5)))[..., None]; B.grid(P, worn(C, 10, .22))
    z = np.linspace(-1, 1, 40)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); g = .08 * np.sin(7 * z + 2.5 * np.sin(2 * ph)); P = xyz([(4.5 + (.75 + g) * k) * X, (3.9 + (.75 + g) * k) * Y, BELT + 1.9 * z], -1); C = np.broadcast_to(WHITE * .82, P.shape) * (1 + 1.6 * g)[..., None]; C = paint(C, np.abs(z) < .22, NAVY * 1.3); C = paint(C, np.abs(np.abs(z) - .27) < .05, WHITE * .4); B.grid(P, worn(C, 30, .16)); v = np.linspace(0, 1, 24); B.ball((.4, -4.75, BELT), (.95, .6, .85), NAVY * 1.8, 12)
    for j, l in ((-1, 6.5), (1, 8.5)): B.tube(xyz([.4 + j * (.3 + .5 * v) + .7 * v ** 2 * flow(1.2 + .3 * j), -4.9 - 1.0 * np.sin(v * 1.5) - .2 * v, BELT - .4 - l * v], -1), .30 + .10 * v, NAVY * 1.6, 8, .5)
    x0 = 3.1 + .4 * flow(1.0); B.tube([(2.9, -4.0, BELT - 1.6), (x0, -4.7, BELT - 5.6)], .16, WINE * 2, 6); B.ball((x0, -4.85, BELT - 6.6), (.75, .40, 1.05), GOLD, 12); B.tube([(x0, -4.9, BELT - 7.6), (x0 + .3 * flow(1.6), -5.0, BELT - 10.8)], (.22, .42), GOLD * np.array((1.1, .7, .8)), 8)


def shoes(B, feet):
    for s in (-1, 1):                                                                                              # small cloth shoes
        u = np.linspace(0, 1, 40); th = np.linspace(0, TAU, 40, endpoint=False)[None]; up = np.sin(th); y = 2.4 - 9.0 * u; tp = np.interp(u, (0, .05, .2, .45, .75, .93, 1), (.05, 1.6, 2.2, 1.7, 1.2, .8, .1)); h = np.interp(u, (0, .05, .3, .6, .85, .96, 1), (.05, 1.2, 1.55, 1.8, 1.7, 1.0, .1)); fx, fy = feet[s]; Q = xyz([fx + s * .8 * u[:, None] + h[:, None] * np.cos(th), fy + y[:, None] + 0 * th, .75 + np.where(up > 0, up * tp[:, None], up * .7)], -1); C = np.broadcast_to(WHITE * .8, Q.shape); C = paint(C, up < -.1, NAVY * 1.2); C = paint(C, (np.abs(u[:, None] - .62) < .05) & (up > 0) | (u[:, None] > .86), NAVY * 2.2); B.grid(Q, worn(C, 66 + s, .2))


def coat(B, t, br):
    """The white coat: open in front from the neck to the hem, with a dark red edge; loose folds on the back."""
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 220, 320; v = np.linspace(0, 1, n)[:, None]; w = np.linspace(-1, 1, m)[None]; z0 = 55.2 - 45.3 * v; gap = np.interp(z0, (9.5, 25, 41, 48, 51.7, 53.9, 55.3), (1.02, .98, .92, .80, .72, .74, .60)); ph = math.pi / 2 + w * (math.pi - gap); u = np.clip(1 - z0 / 50, 0, 1); a, b = np.interp(z0, ZC, AC), np.interp(z0, ZC, BC)
    f = u ** .7 * (.62 * np.sin(8 * ph + 1.0 * np.sin(2 * ph) + .3 * flow(.6)) + .30 * np.sin(17 * ph + 2 * u)) + .10 * np.sin(5 * ph + 6 * v); d = f + .5 * u ** 2 * (1 + flow(1.0)) * np.clip(np.sin(ph), 0, 1); wind = u ** 2 * .8 * np.sin(TAU * 2 * t - 1.3 * u); hem = .6 * np.sin(3 * ph + 1) * v ** 6; P = xyz([(a + d) * np.cos(ph) + wind, (b + d) * np.sin(ph), z0 + hem + .5 * br * np.clip((z0 - 41) / 16, 0, 1)], -1)
    P[..., 1] -= bust(P[..., 0], P[..., 1], z0)
    side = (1 - np.abs(w)) * (math.pi - gap) * (a + b) / 2; edge = np.minimum(side, np.minimum((1 - v) * 47.0, v * 47.0 + .1)); C = np.broadcast_to(WHITE, P.shape) * (.94 + .42 * f)[..., None]; C = paint(C, edge < .95, WINE * (1.2 + .5 * np.sin(z0 * 3 + 9 * ph) * 1.)[..., None]); C = paint(C, np.abs(edge - 1.12) < .16, WHITE * .35); C = paint(C, np.abs(edge - 2.0) < .14, WINE * 2.4); C = C * (1 - .22 * v ** 3 * (.4 + .7 * noise((n, m), (5, 12), 6, False)))[..., None]; C = worn(C, 70, .06); B.grid(P, C, False); B.grid(P - xyz([np.cos(ph), np.sin(ph), 0 * ph], -1) * .32, C * .45, False)


def arm(B, s, S, wrist, pole, aim, curl, up, t):
    """A white sleeve that gets very wide and trails behind the lower arm; two thin red lines before its edge."""
    v, P, _ = limb(S, wrist, pole, 10.8, 10.2); m = 90; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .955; w = v[j][:, None]; flow = math.sin(TAU * 2 * t - 1 + .4 * s); T = unit(P[-1] - P[-4]); down = np.array((s * .10 + .10 * flow, .80, -.62)); down = unit(down - T * (down @ T)); r = np.interp(w, (0, .10, .30, .55, .80, .955), (2.0, 2.3, 2.25, 2.2, 2.35, 2.45)); wide = 12.5 * ease((w - .22) / .70) ** 1.25
    f = .05 * np.sin(5 * th + 6 * w) + .06 * np.sin(40 * w + 1.8 * np.sin(th + s)) * np.exp(-((w - .50) / .16) ** 2); C = np.broadcast_to(WHITE, (len(w), m, 3)) * (1 + 2.6 * f)[..., None]; C = paint(C, w > .940, WHITE * .55); C = paint(C, (np.abs(w - .875) < .007) | (np.abs(w - .840) < .005), WINE * 2.6)
    ref = ('carried', (0, 1., 0)); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .06), m, 1., ref); Q = B.V[-1].reshape(-1, m, 3); c = np.concatenate([P[j][:1], P[j], P[j][-1:]])[:, None]; rr = np.concatenate([r[:1], r, r[-1:]]); wd = np.concatenate([wide[:1], wide, wide[-1:]]); D = Q - c; e = np.clip((D @ down) / rr, 0, 1.2); ww = np.concatenate([w[:1], w, w[-1:]]); wave = np.sin(e * 5 + 9 * ww + flow) * e * ease((ww - .4) / .4) * .95; side = np.cross(T, down); squeeze = (D @ side)[..., None] * side; Q = Q + (e * wd)[..., None] * down - squeeze * (.45 * e)[..., None] + wave[..., None] * side; B.V[-1] = Q.reshape(-1, 3)
    i = v > .70; q = v[i]; B.tube(P[i], np.interp(q, (.7, .92, 1), (1.6, 1.35, 1.15)), np.where((q < .965)[:, None], DARK * 2, SKIN), 16, 1., ref); return easy_hand(B, s, P[-1] + T * .1, aim, curl, up, SKIN)


def sword(B, at, d):
    d = unit(d); up = unit(np.array((0, 0, 1.)) - d * d[2]); g = np.cross(d, up); ref = ('carried', up); u = np.linspace(0, 1, 34); wind = .5 + .5 * np.sin(u * 60); B.tube([at + d * (-4.4 + 7 * q) for q in u], .66 + .08 * wind, NAVY * (.7 + 1.8 * wind)[:, None], 12, .8, ref); B.tube([at + d * x for x in (-6.0, -5.5, -4.8, -4.3)], (.2, .85, .9, .5), STEEL * .6, 12, .7, ref); q = np.linspace(-1, 1, 22); B.tube([at + d * (3.0 + .9 * k * k) + up * 2.3 * k for k in q], np.interp(np.abs(q), (0, .7, .95, 1), (.85, .60, .62, .08)), STEEL * .62, 10, .8, ('carried', d)); m = 16; th = np.linspace(0, TAU, m, endpoint=False)[None]; n = 90; u = np.linspace(0, 1, n)
    B.tube([at + d * (3.2 + 35.5 * x) for x in u], np.interp(u, (0, .90, 1), (.98, .80, .05)), np.broadcast_to(STEEL, (n, m, 3)) * (.72 + .75 * (np.abs(np.cos(th)) > .72) + .30 * np.exp(-(np.cos(th) / .12) ** 2) * -1)[..., None], m, .34, ref)


def scabbard(B, at, d):
    d = unit(d); up = unit(np.array((0, 0, 1.)) - d * d[2] + 1e-6); ref = ('carried', up); n, m = 100, 20; u = np.linspace(0, 1, n); w = u[:, None]; th = np.linspace(0, TAU, m, endpoint=False)[None]; metal = (w < .05) | (np.abs(w - .22) < .014) | (np.abs(w - .40) < .014) | (w > .92); C = np.broadcast_to(NAVY * 1.25, (n, m, 3)) * (1 + 1.1 * np.exp(-((np.cos(th) - .5) / .25) ** 2) + .15 * np.sin(70 * w))[..., None]; C = paint(C, metal, STEEL * .50); B.tube([at + d * (-20 + 35 * x) for x in u], 1.12 * (1 + .12 * metal) * np.interp(w, (0, .06, .95, 1), (.45, .85, 1, 1)), worn(C, 95, .2), m, .55, ref)


def head(B, at, yaw, nod, blink, t):
    G = Body(); woman_face(G, SKIN, SKIN * .30, blink); ears(G, SKIN); G.V[1:] = [E * (.925, .9, .85) for E in G.V[1:]]; V = G.V[0]; G.C[0] = G.C[0] * (1 - .10 * ease((V[:, 2] - 2.2) / 1.2) * (1 + .5 * np.sin(31 * V[:, 0]) * np.sin(29 * V[:, 1])))[:, None]
    for V, C, F in zip(G.V, G.C, G.F): c, s = math.cos(nod), math.sin(nod); V = V * (.93, .92, .85); V = np.stack([V[:, 0], c * V[:, 1] - s * V[:, 2], s * V[:, 1] + c * V[:, 2]], -1); B.V.append(turn(V, np.zeros(3), yaw) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


REST = dict(pel=(0, 0, 41), chest=(0, 0, 0), look=(0, 0), fr=(-3.1, 0), fl=(3.1, 0), rh=(-9.8, -1.2, 31.6), lh=(9.8, -1.2, 31.6), sd=(.02, -1, .03), cd=(.03, -.97, .20))
key = lambda **k: {**REST, **k}
# places are seen from the ground under the belt. pel = belt, chest = yaw, pitch, roll, look = yaw and nod of the head, f = foot, h = wrist, sd and cd = the way that sword and scabbard point; r = right, l = left
CUT = [(0, key()),
       (1.0, key(chest=(.25, 0, 0), rh=(-5, -15, 40.5), sd=(.72, -.42, .55), cd=(.03, -.99, .05))),
       (2.6, key(chest=(.55, 0, 0), look=(.10, 0), rh=(9, -12, 49.5), lh=(10.5, 3, 34), sd=(.38, .22, .90), cd=(.03, -.99, -.05))),
       (4.0, key(pel=(-1, 4, 35), chest=(.15, .22, 0), fr=(-8.5, 14), fl=(3.8, -.5), rh=(0, -17, 43), lh=(11, -2, 30), sd=(.90, -.12, .42), cd=(.03, -.85, .50))),
       (5.3, key(pel=(-2, 8.5, 24.5), chest=(-1.0, .82, 0), look=(-.10, .10), fr=(-9.5, 21), fl=(4, -1), rh=(-26, 6, 36), lh=(4, -18, 37), sd=(-.88, -.05, -.42), cd=(-.05, .62, .75))),
       (7.0, key(pel=(-2, 8.5, 24.5), chest=(-1.1, .72, 0), look=(-.10, .10), fr=(-9.5, 21), fl=(4, -1), rh=(-24, 15, 41), lh=(5, -17, 36), sd=(-.78, .35, -.45), cd=(-.05, .62, .75))),
       (8.4, key(pel=(-2, 7, 32), chest=(-.85, .30, 0), fr=(-9, 19), fl=(4, -1), rh=(-13, 13, 47), lh=(6, -13, 34), sd=(-.28, -.88, -.34), cd=(-.10, .10, .95))),
       (9.5, key(pel=(-2, 2, 36), chest=(-.55, .10, 0), fr=(-8, 9), fl=(4, -1), rh=(-11, 1, 51), lh=(14, -5, 34), sd=(0, -1, 0), cd=(-.25, -.72, .55))),
       (10.6, key(pel=(-1, -6, 36.5), chest=(.10, .10, 0), fr=(-6.5, -10), fl=(4, 0), rh=(-3, -22, 47), lh=(20, 3, 38), sd=(.02, -1, .02), cd=(-.75, -.60, -.15))),
       (11.4, key(pel=(-1, -13, 34.5), chest=(.62, .16, 0), look=(.05, 0), fr=(-5.5, -27), fl=(4, 1), rh=(3, -39, 44.5), lh=(17, 5, 40), sd=(.04, -1, -.02), cd=(-.42, -.86, -.26))),
       (12.6, key(pel=(-1, -13, 34.5), chest=(.62, .16, 0), look=(.05, 0), fr=(-5.5, -27), fl=(4, 1), rh=(3, -39, 44.0), lh=(17, 5, 39), sd=(.04, -1, -.02), cd=(-.42, -.86, -.26))),
       (13.8, key(pel=(0, -7, 38), chest=(.30, .06, 0), fr=(-4.5, -14), fl=(3.6, .5), rh=(-5, -24, 41), lh=(15, 2, 37), sd=(.03, -1, .10), cd=(-.15, -.97, .02))),
       (15.0, key())]


def posed(q):
    """Returns warp and chest: how a pose moves the points of the standing figure. The robe spans both feet, and the front knee pushes it out."""
    pel, R = q['pel'], rot(*q['chest']); fl, fr = np.array(q['fl']), np.array(q['fr']); mid, D = (fl + fr) / 2, (fl - fr) / 2; L = np.linalg.norm(D)
    chest = lambda P: (np.asarray(P, float) - (0, 0, BELT)) @ R.T + pel
    def warp(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; h = np.clip(z / BELT, 0, 1); k = (1 - h) ** .9; pull = np.tanh(.40 * (x * D[0] + y * D[1]) / L * 1.); rest = np.tanh(.40 * x); knee = (BELT - pel[2]) * .50 * np.exp(-((h - .60) / .24) ** 2) * np.clip(-y / 5, 0, 1.2)
        low = np.stack([x + mid[0] * (1 - h) + pel[0] * h + (pull * D[0] - rest * 3.1) * k, y + mid[1] * (1 - h) + pel[1] * h + pull * D[1] * k - knee, np.where(z < BELT, z * (1 - h) + z * pel[2] / BELT * h, z - BELT + pel[2])], -1); w = ease((z - 37) / 9)[..., None]; return low * (1 - w) + chest(P) * w
    return warp, chest, R


def person(f):
    t = f / FRAMES; B = Body(); at_ = ACTION == 'at'; br = 0. if at_ else .5 - .5 * math.cos(TAU * 2 * t); idle = 0. if at_ else math.sin(TAU * 2 * t - .5); robe(B, t, br); coat(B, t, br)
    if at_: q = between(CUT, 15 * t); warp, chest, R = posed(q); B.V = [warp(V) for V in B.V]; shoes(B, {-1: q['fr'], 1: q['fl']})
    else:
        up = float(ease((f - 8) / 13) * ease((43 - f) / 13)); chest, R = (lambda P: np.asarray(P, float)), np.eye(3); shoes(B, {-1: (-3.1, 0), 1: (3.1, 0)}); q = dict(look=(.04 * math.sin(TAU * t), .025 * math.sin(TAU * 2 * t) + .06 * up))
        q['lh'] = lerp((9.8 + .2 * idle, -1.2 + .3 * idle, 31.6 + .3 * br), (10.4, -8.2, 38.6), up); q['rh'] = lerp((-9.8 + .2 * idle, -1.2 + .3 * idle, 31.6 + .3 * br), (-9.4, -7.4, 38.4), up); q['cd'] = lerp((.03, -.970, .20 + .015 * idle), (.34, -.40, .85), up); q['sd'] = lerp((.02, -1., .03 + .02 * idle), (.16, -.95, .17), up)
    for s in (-1, 1):
        S = chest((s * 5.8, .2, 51.6 + .45 * br)); wrist, d = (q['lh'], unit(q['cd'])) if s > 0 else (q['rh'], unit(q['sd'])); rest = unit(np.asarray(wrist) - S) if at_ else lerp((s * .05, -.15, -1.), (0, -.85, -.35), up); aim = unit(rest - .8 * d * (rest @ d)); hold = arm(B, s, S, np.asarray(wrist, float), R @ np.array((s * .15, 1, -.1)), aim, .85, np.cross(d, aim) * s if at_ else np.array((s * 1., -.1, .2)), t); (scabbard if s > 0 else sword)(B, hold, d)
    yaw, nod = q['look']; blink = not at_ and f in (4, 5, 27, 28)
    if at_: at = chest((0, -.7, 60.7)); head(B, at, float(yaw) + .35 * float(q['chest'][0]), -.10 + float(nod) + .45 * float(q['chest'][1]), blink, t); B.tube([chest((0, .3, 55.2)), lerp(chest((0, 0, 60)), at, .5)], (1.45, 1.35), SKIN * .90, 14)
    else: head(B, np.array((0, -.8, 60.9 + .5 * br)), yaw, -.10 + nod, blink, t)
    return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-4.0, tall=1.065)
