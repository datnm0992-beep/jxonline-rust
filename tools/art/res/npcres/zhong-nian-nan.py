"""Nam trung niên (中年男), the man near the brick yard who speaks about the city war, as an own model with twice the pixels of the original. No pixel of the original
art is used. The original gives only the look to keep: a man with a soft brown cloth hat that folds to the back, a green stone on its front and long black hair; a mauve
brown figured coat with a white collar, a lilac sash and a pointed hem; under it a black robe with gold woven squares and a wide blue grey hem; a green jade pendant at
the left hip. He only breathes.
  tools/art/art draft zhong-nian-nan-st         a fast look next to the original
  tools/art/art render zhong-nian-nan-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.98, .95, .93)
COAT, FIG, BLACK, GOLD, SLATE, LILAC, JADE, WHITE, CAP = map(np.array, ((.118, .078, .070), (.230, .160, .145), (.022, .019, .018), (.330, .215, .025), (.080, .110, .150), (.330, .215, .380), (.030, .130, .065), (.580, .570, .550), (.105, .082, .076)))
SKIN, HAIR = np.array((.560, .355, .255)), np.array((.020, .018, .019))
BELT = 39.5
ZT, AT, BT = np.array([(36, 6.2, 4.9), (39.5, 5.8, 4.6), (43, 7.0, 5.3), (47, 8.0, 5.6), (49.6, 7.5, 4.9), (51.2, 4.8, 3.9), (52.6, 3.3, 3.3), (56, 2.6, 2.7)]).T
ZS, AS, BS = np.array([(14, 7.8, 6.6), (22, 7.3, 6.2), (32, 6.6, 5.6), (39.5, 6.0, 4.8)]).T
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)


def figured(ph, z, r):
    """The woven pattern of the coat: small curled leaves in rows."""
    row = np.round(z / 2.7); a = ph * r / 2.7 + .5 * (row % 2); u, v = (a % 1) - .5, z / 2.7 - row; q = np.hypot(u, v); return (np.abs(np.sin(np.arctan2(v, u) * 1.5 + 9 * q)) < .52) & (q < .43)


def robe(B, t):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 200, 340; z = np.linspace(1.3, 38, n)[:, None]; u = np.clip(1 - z / 38, 0, 1); ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); f = u ** .8 * (.045 * np.sin(8 * ph + 1.1 * np.sin(2 * ph) + .2 * flow(.5)) + .020 * np.sin(17 * ph + 3 * u)); a = np.interp(z, (1.3, 14, 38), (7.0, 6.4, 5.2)); b = np.interp(z, (1.3, 14, 38), (6.0, 5.4, 4.2)); back = 2.4 * u ** 4 * np.clip(Y, 0, 1); P = xyz([a * X * (1 + f) + .4 * u ** 2 * flow(.9), b * Y * (1 + f) + back, z], -1)
    q = z / 3.7; cell = (np.abs(q - np.round(q)) < .27) & (np.abs(((ph * 9 / TAU * 1.6666667) % 1) - .5) < .30); broken = np.sin(np.round(q) * 7 + np.floor(ph * 9 / TAU * 1.6666667) * 5) > -.55; C = np.broadcast_to(BLACK * 1.5, P.shape) * (1 + 3 * f)[..., None]; C = paint(C, cell & broken & (z > 5.4), GOLD); C = paint(C, cell & broken & (z > 5.4) & (np.abs(q - np.round(q)) < .08), GOLD * .35); hem = z < 5.0; C = paint(C, hem, SLATE); C = paint(C, np.abs(z - 5.1) < .28, GOLD * .7); C = paint(C, np.abs(z - 3.6) < .16, SLATE * 1.8); C = C * (1 - .3 * u ** 6 * noise((n, m), (4, 16), 5))[..., None]; B.grid(P, worn(C, 10, .28))
    for k in (-1, 1):
        u = np.linspace(0, 1, 40); th = np.linspace(0, TAU, 36, endpoint=False)[None]; up = np.sin(th); y = 1.5 - 8.8 * u; top = np.interp(u, (0, .1, .5, .85, 1), (.05, 2.0, 1.7, 1.5, .1)); h = np.interp(u, (0, .1, .55, .9, 1), (.05, 1.6, 2.0, 1.6, .1)); Q = xyz([k * 3.2 + k * .8 * u[:, None] + h[:, None] * np.cos(th), y[:, None] + 0 * th, .75 + np.where(up > 0, up * top[:, None], up * .7)], -1); C = np.broadcast_to(BLACK * 2, Q.shape); C = paint(C, up < -.1, WHITE * .6); B.grid(Q, worn(C, 66 + k, .2))


def coat(B, t, br):
    flow = lambda lag: math.sin(TAU * 2 * t - lag); n, m = 190, 340; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); v = np.linspace(0, 1, n)[:, None]; low = 20.5 - 5.2 * np.abs(Y) ** 2.2 + .5 * np.sin(5 * ph); z = 40.3 - (40.3 - low) * v; a, b = np.interp(z, ZS, AS), np.interp(z, ZS, BS); f = v ** .8 * (.055 * np.sin(8 * ph + 1.1 * np.sin(2 * ph) + .25 * flow(.4)) + .024 * np.sin(17 * ph + 2 * v)) + .028 * np.sin(3.2 * z + 2.2 * np.cos(ph * 2)) * np.exp(-((v - .3) / .3) ** 2); P = xyz([a * X * (1 + f) + .45 * v ** 2 * flow(.8), b * Y * (1 + f) + .4 * v ** 2 * Y * (1 + flow(1.)) * .5, z], -1)
    C = np.broadcast_to(COAT, P.shape) * (1 + 3.4 * f)[..., None]; C = paint(C, figured(ph, z, 6.8), FIG * .82) * (1 + 1.2 * f)[..., None]; C = paint(C, (Y < 0) & (np.abs(a * X - 2.2 * (1 - v)) < .20), BLACK * 1.6); C = paint(C, v > .955, BLACK * 2.2); C = C * (1 - .30 * v ** 4 * noise((n, m), (4, 14), 6))[..., None]; C = worn(C, 14, .30); B.grid(P, C, True); B.grid(P * (.95, .95, 1), C * .3)
    n = 200; z = np.linspace(37, 56, n)[:, None]; w = (z - 37) / 19; a, b = np.interp(z, ZT, AT), np.interp(z, ZT, BT); x = a * X; front = Y < -.03; grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); f = .040 * np.sin(15 * ph + 2 * np.sin(3 * ph)) * np.exp(-w * 7) + .026 * np.sin(12 * w - 2 * np.abs(x) / 7 + 1) + .016 * np.sin(6 * ph + 9 * w); vee = np.abs(x) - (z - 47.4) * .60; neck = front & (vee < 0) & (z > 47.4); rim = front & (np.abs(vee - .55) < .60) & (z > 46.8) & (z < 52.6); P = xyz([a * X * (1 + f) * grow, b * Y * (1 + f) * (1 + 1.6 * (grow - 1)) - .25 * rim + .2 * neck, z + .5 * br * w], -1)
    C = np.broadcast_to(COAT * 1.05, P.shape) * (1 + 3.4 * f)[..., None]; C = paint(C, figured(ph, z, 6.6), FIG * .88) * (1 + 1.2 * f)[..., None]; C = paint(C, rim, BLACK * 2.2); C = paint(C, neck, WHITE); C = paint(C, front & (np.abs(x) < (z - 49.6) * .50) & (z > 49.6) | (z > 52.8), SKIN * .85); B.grid(P, worn(C, 20, .24))
    z = np.linspace(-1, 1, 50)[:, None]; k = np.sqrt(np.clip(1 - z ** 6, 0, 1)); g = .09 * np.sin(8 * z + 2.4 * np.sin(2 * ph)); P = xyz([(5.6 + (.7 + g) * k) * X, (4.4 + (.7 + g) * k) * Y, BELT + 1.45 * z + .2 * np.sin(ph)], -1); C = np.broadcast_to(LILAC, P.shape) * (1 + 2.6 * g)[..., None]; C = paint(C, np.abs(z) > .92, LILAC * .4); B.grid(P, worn(C, 30, .22))
    v = np.linspace(0, 1, 22); x0, y0 = 4.9, -4.6; B.tube(xyz([x0 + .3 * v, y0 - 1.0 * np.sin(v * 1.6), BELT - 1.0 - 4.6 * v], -1), .22, JADE * .8, 7); s = np.linspace(0, TAU, 26); c = np.array((x0 + .35 + .2 * flow(1.0), y0 - 1.25, BELT - 7.0)); B.tube(np.array([c + (1.05 * math.cos(q), 0, 1.25 * math.sin(q)) for q in s]), .46, JADE * (1 + .5 * np.sin(s * 2))[:, None], 9)
    for j in (-1, 0, 1): B.tube(np.array([c + (j * .3 + .25 * flow(1.5) * q, -.05, -1.4 - 3.4 * q) for q in v]), .22, JADE * .9, 6)


def arm(B, s, S, wrist, pole, aim, bend, up, t):
    v, P, _ = limb(S, wrist, pole, 9.6, 9.3); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .965; w = v[j][:, None]; ref = ('carried', (0, 1., 0)); f = .05 * np.sin(5 * th + 7 * w + s) + .06 * np.sin(38 * w + 1.8 * np.sin(th + s)) * np.exp(-((w - .5) / .2) ** 2); r = np.interp(w, (0, .06, .14, .3, .5, .75, .90, .965), (1.6, 2.5, 2.9, 2.8, 2.6, 2.9, 3.5, 3.8)); C = np.broadcast_to(COAT * 1.05, (len(w), m, 3)) * (1 + 3 * f)[..., None]; C = paint(C, figured(th, w * 19, 2.9), FIG * .88) * (1 + f)[..., None]; C = paint(C, w > .925, BLACK * 2.0); C = paint(C, np.abs(w - .915) < .008, FIG * 1.2); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .26), m, 1., ref); T = unit(P[-1] - P[-4]); e = P[j][-1]; B.tube([e - T * 2.2, e + T * .04], (2.7, 3.7), BLACK * 1.2, 24)
    i = v > .74; q = v[i]; B.tube(P[i], np.interp(q, (.74, .92, 1), (1.7, 1.45, 1.35)), np.where((q < .97)[:, None], WHITE * .7, SKIN), 16, 1., ref); easy_hand(B, s, P[-1] + T * .1, aim, bend, up, SKIN)


CAPROWS = ((5.6, .1, 1.0, .1), (4.8, 2.5, .9, 2.8), (2.5, 3.4, .95, 3.9), (0, 3.55, 1.4, 4.1), (-3, 3.4, 2.4, 3.5), (-6, 2.6, 3.4, 2.4), (-9, 2.0, 4.4, 1.6), (-12, 1.4, 4.9, 1.1), (-14.5, .1, 5.1, .1))


def head(B, at, yaw, nod, blink, t):
    sway = lambda lag: .45 * math.sin(TAU * 2 * t - lag); G = Body(); man_face(G, SKIN, HAIR, blink, 1.2); hair_mass(G, HAIR, sway, CAPROWS, 2.7); side_hair(G, HAIR, sway, 3.4, -4.2)
    x = np.linspace(0, 1, 14)
    for i in range(11): a = (i - 5) / 5; G.tube(xyz([a * 1.0 * (1 - .5 * x) + .1 * np.sin(9 * i), -3.25 - .25 * np.sin(x * 3) - .3 * (1 - a * a), -3.9 - (2.6 + 1.0 * (1 - a * a)) * x], -1), .26 * (1 - .7 * x), HAIR * (1 + .5 * (i % 3)), 6)
    for s in (-1, 1): G.tube(xyz([s * (.15 + 1.35 * x), -3.75 + .55 * x ** 2, -1.95 - 1.5 * x ** 1.6], -1), .24 * (1 - .6 * x), HAIR * 1.3, 6)
    # the cloth hat: a band, a soft crown that is wide and flat at the top, and a fold that hangs to the back
    n, m = 130, 220; v = np.linspace(0, 1, n)[:, None]; ph = np.linspace(0, TAU, m, endpoint=False)[None]; k = (0, .12, .18, .45, .68, .84, .94, 1); zc = np.interp(v, k, (1.3, 2.8, 3.1, 5.2, 6.7, 7.2, 7.4, 7.45)); yc = np.interp(v, k, (.1, .1, .2, .6, 1.2, 1.5, 1.6, 1.6)); a = np.interp(v, k, (3.78, 3.90, 3.80, 4.05, 4.45, 3.7, 2.0, .05)); b = np.interp(v, k, (4.2, 4.3, 4.2, 3.9, 3.2, 2.3, 1.2, .05)); f = .045 * np.sin(7 * ph + 6 * v) * v + .035 * np.sin(24 * v + 2 * np.sin(ph)); P = xyz([a * np.cos(ph) * (1 + f), yc + b * np.sin(ph) * (1 + f), zc + .25 * np.sin(ph) * (v < .2) + .5 * np.abs(np.cos(ph)) ** 3 * np.exp(-((v - .7) / .15) ** 2)], -1); C = np.broadcast_to(CAP, P.shape) * (1 + 3.5 * f)[..., None]; C = paint(C, v < .13, BLACK * 1.8); C = paint(C, np.abs(v - .14) < .012, FIG); G.grid(P, worn(C, 80, .30)); w = np.linspace(-1, 1, 60)[None]; v = np.linspace(0, 1, 50)[:, None]; half = np.interp(v, (0, .3, .8, 1), (3.9, 4.0, 3.2, 1.6)); g = .12 * np.sin(5 * w + 4 * v); P = xyz([half * w, 3.3 + 2.3 * np.sin(v * 1.9) - .9 * w ** 2 + g, 7.0 - 5.2 * v ** 1.5], -1); C = np.broadcast_to(CAP, P.shape) * (1 + 1.6 * g)[..., None]; C = paint(C, (np.abs(w) > .94) | (v > .95), BLACK * 2); C = worn(C, 82, .30); G.grid(P, C, False); G.grid(P - (0, .4, 0), C * .4, False); G.ball((0, -4.3, 2.3), (.75, .40, .80), JADE * 2.2, 14); s = np.linspace(0, TAU, 20); G.tube(xyz([.9 * np.cos(s), np.full(20, -4.2), 2.3 + .95 * np.sin(s)], -1), .2, GOLD, 7)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V * .92, yaw, nod) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = .5 * f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); idle = math.sin(TAU * 2 * t - .5); robe(B, t); coat(B, t, br); SL, SR = np.array((7.6, .3, 48.4 + .45 * br)), np.array((-7.6, .3, 48.4 + .45 * br))
    arm(B, -1, SR, np.array((-10.6 - .2 * idle, -2.0 + .3 * idle, 30.8 + .3 * br)), np.array((-.2, 1, 0)), np.array((-.06, -.20, -.97)), .24 + .03 * idle, np.array((-1., -.25, .1)), t)
    arm(B, 1, SL, np.array((10.6 + .2 * idle, -2.0 + .3 * idle, 30.8 + .3 * br)), np.array((.2, 1, 0)), np.array((.06, -.20, -.97)), .24 + .03 * idle, np.array((1., -.25, .1)), t)
    head(B, np.array((0, -.7, 57.0 + .5 * br)), .05 * math.sin(TAU * 2 * t), -.04 + .025 * math.sin(TAU * 2 * t), False, t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.4, tall=1.145)
