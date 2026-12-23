"""Bạch Bào Tẩu (野叟), the old man in white in the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: white hair and beard, both hands behind the back, a white coat with teal edges, wide shoulder flaps,
an open front with embroidery, a robe that lies in soft rolls on the ground. The right hand comes to the front with an open palm.
  blender -b --factory-startup --python-exit-code 1 -P ye-sou.py -- OUT_FOLDER [samples] [directions, for example 0,1] [frames, for example 0,30]
It writes OUT_FOLDER/ye-sou-st/frame_*.png, the input of "art png"."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, W, H, FOOT, FRAMES = 'ye-sou-st', 88, 90, (32, 78), 64      # one unit is one pixel of the original
GAMMA, GAIN = 1.75, (.98, .94, .94)                              # brings the mean colour to that of the original
LINEN, SHADE, TEAL, DEEP, INNER = map(np.array, ((.540, .530, .495), (.400, .400, .395), (.075, .175, .200), (.034, .088, .110), (.235, .285, .300)))
SKIN, HAIR, DARK = map(np.array, ((.500, .315, .225), (.600, .600, .585), (.030, .030, .032)))
Z1, A1, B1 = np.array([(44.0, 7.6, 5.4), (47, 7.9, 5.6), (51, 8.9, 6.2), (55, 9.9, 6.5), (59, 10.3, 6.3), (62, 9.6, 5.5), (64.2, 7.0, 4.5), (65.8, 4.2, 3.6), (67.2, 3.2, 3.0), (68.4, 2.8, 2.8)]).T     # the chest
Z2, A2, B2 = np.array([(0.0, 13.2, 10.6), (3, 13.4, 10.8), (6, 12.7, 10.2), (12, 11.9, 9.4), (22, 10.4, 8.0), (34, 8.6, 6.4), (45.5, 7.4, 5.3)]).T                                                     # the robe
BELT = 45.0


def coat(B, f, t, wind):
    """The long outer coat below the belt. It is open in front; a wide teal band runs along the opening and the hem."""
    n, m = 130, 260; v = np.linspace(0, 1, n)[:, None]; gap = .09 + .56 * v ** 1.1; w = np.linspace(0, 1, m)[None]; ph = -math.pi / 2 + gap + w * (TAU - 2 * gap); front = np.exp(-(np.minimum(w, 1 - w) / .16) ** 2)
    hem = 12.6 - 5.2 * front + .5 * np.sin(5 * ph + 1); z = BELT + (hem - BELT) * v; a, b = np.interp(z, Z2, A2), np.interp(z, Z2, B2)
    d = 1.0 + 1.1 * v + v * (.75 * np.sin(8 * ph + .7 + .5 * math.sin(TAU * 2 * t)) + .42 * np.sin(15 * ph + 3 * v) + .25 * np.sin(27 * ph + 2)) + .9 * v ** 2 * (1 + .5 * math.sin(TAU * 2 * t - 1.0)) + .35 * front * v; sx, sy = wind(z)
    P = xyz([(a + d) * np.cos(ph) + sx, (b + d) * np.sin(ph) + sy, z], -1); edge = np.minimum(z - hem, np.minimum(w, 1 - w) * (TAU - 2 * gap) * (a + b) / 2)
    C = np.broadcast_to(LINEN, P.shape) * (1 + .16 * v * np.sin(8 * ph + .7) + .08 * np.sin(15 * ph + 3 * v))[..., None]; stitch = (np.sin(z * 4.5 + ph * 24) > .55)
    C = np.where((edge < 2.7)[..., None], TEAL * (1 + .5 * (np.abs(edge - 1.4) < .35) * stitch)[..., None], C); C = np.where((np.abs(edge - 2.75) < .22)[..., None], DEEP, C); C = np.where((edge < .35)[..., None], TEAL * 1.5, C); C = C * (1 - .30 * np.clip(1 - z / 20, 0, 1) * (.6 + .6 * noise((n, m), (5, 16), 5)))[..., None]; C = worn(C, 70, .32)
    B.grid(P, C, False); B.grid(P - xyz([np.cos(ph), np.sin(ph), 0 * ph], -1) * .4, C * .45, False)


def arm(B, s, S, wrist, pole, aim, curl, up, front):
    """A wide sleeve with a tuck at the elbow and a bell with a teal edge."""
    v, P, D = limb(S, wrist, pole, 14.2, 13.0); m = 48; t = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; r = np.interp(v, (0, .12, .35, .52, .60, .72, .90, 1), (3.4, 3.6, 3.2, 2.75, 2.35, 2.9, 3.9, 4.6))[:, None]
    fold = .09 * np.sin(w * 44 + 1.8 * np.sin(t + s)) * np.exp(-((w - .54) / .13) ** 2) + .05 * np.sin(w * 24 + 2 * t + 2 * s) + .07 * np.sin(4 * t + 5 * w) * np.clip(w * 3 - 1.8, 0, 1); T = P[-1] - P[-4]; T /= np.linalg.norm(T); drop = np.clip(w - .62, 0, 1) ** 1.2 * 5.0 * front       # the open bell hangs down
    C = np.broadcast_to(LINEN * .97, (len(v), m, 3)) * (1 + .5 * fold)[..., None]; C = np.where((w > .945)[..., None], TEAL, C); C = np.where(((w > .925) & (w < .945))[..., None], DEEP, C); C = np.where((np.abs(w - .60) < .014)[..., None], TEAL * 1.2, C)
    Q = P.copy(); Q[:, 2] -= drop[:, 0] * .45; B.tube(Q, r * (1 + fold), worn(C, 40 + s, .22), m); e = Q[-1]; B.tube([e - T * 2.4, e + T * .02], (3.2, 4.35), DEEP * .7, 24); k = P[-1]; B.tube([k - T * 3, k + T * .6], (1.5, 1.35), SKIN * .9, 14); hand(B, s, k + T * .2, aim, curl, up, SKIN)


def head(B, at, yaw, nod, blink, t):
    """An old, lined face, white hair to the neck, white brows, moustache and beard."""
    G = Body(); face(G, SKIN, SKIN * .72, blink, (.26, .24, .21)); sw = lambda lag: math.sin(TAU * 2 * t - lag)
    f, p = np.meshgrid(np.linspace(0, math.pi, 90), np.linspace(0, TAU, 160, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); g = np.sin(26 * p + 5 * f); C = HAIR * (.88 + .22 * g + .10 * np.sin(61 * p))[..., None]; cut = np.where((Y < -.30) & (Z < .62), .80, 1)
    G.grid(xyz([X * 3.85 * (1 + .03 * g) * cut, .85 + Y * 4.15 * (1 + .03 * g) * cut, .85 + Z * 4.75], -1), C)
    v = np.linspace(0, 1, 24)
    for j in range(11):                                                                                            # hair over the ears and on the neck
        a = -.25 + (math.pi + .5) * j / 10; x, y = 3.55 * math.cos(a), 1.2 + 3.3 * math.sin(a); l = 7.6 + .9 * math.cos(j * 2.3); G.tube(xyz([x * (1 - .16 * v) + .22 * sw(1.3 + j * .2) * v ** 2, y + .7 * v + .2 * sw(1.5) * v ** 2, 1.6 - l * v], -1), np.interp(v, (0, .3, .8, 1), (.8, .95, .7, .12)), HAIR * (.80 + .16 * (j % 3)), 9, .8)
    for s in (-1, 1):
        G.ball((s * 3.25, .3, -.3), (.55, .95, 1.35), SKIN * .95, 10); G.tube([(s * .6, -4.05, 1.65), (s * 1.6, -3.95, 1.95), (s * 2.3, -3.35, 1.55), (s * 2.6, -3.2, .8 + .06 * sw(1))], (.20, .30, .24, .08), HAIR * 1.1, 7)
        G.tube(xyz([s * (.35 + 1.9 * v), -4.35 + .7 * v, -1.75 - 3.6 * v ** 1.4], -1), np.interp(v, (0, .3, 1), (.42, .5, .1)), HAIR * 1.05, 8)
        for q in range(3): G.tube(xyz([s * (3.0 - .75 * q) * (1 - .45 * v), -1.4 - .75 * q - 1.0 * v, -1.2 - .55 * q - (4.4 + .8 * q) * v], -1), np.interp(v, (0, .4, 1), (.6, .8, .12)), HAIR * (.86 + .08 * q), 8)
    for j in range(9):                                                                                             # the beard
        x = (j - 4) * .52; l = 8.6 - abs(j - 4) * .95; G.tube(xyz([x * (1 - .55 * v) + .55 * sw(1.0 + .1 * j) * v ** 2, -3.35 - 1.15 * np.sin(v * 1.7) + .35 * v + .3 * sw(1.6) * v ** 2, -3.0 - l * v], -1), np.interp(v, (0, .25, .7, 1), (.65, .8, .5, .08)), HAIR * (.86 + .13 * (j % 2)), 8)
    for V, C, F in zip(G.V, G.C, G.F):
        V = V.copy(); c, s = math.cos(nod), math.sin(nod); V[:, 1], V[:, 2] = c * V[:, 1] - s * V[:, 2], s * V[:, 1] + c * V[:, 2]; B.V.append(turn(V, np.zeros(3), yaw) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); show = float(ease((f - 10) / 13) * ease((58 - f) / 13)); look = float(ease((f - 16) / 9) * ease((54 - f) / 9)); talk = look * math.sin(TAU * 5 * t); m = 300; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .90; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); at = np.array([0, 0, BELT]); bend = .045 * show
    wind = lambda z: ((1 - z / BELT) ** 2 * .7 * np.sin(TAU * 2 * t - 1.3 * (1 - z / BELT)), (1 - z / BELT) ** 2 * .3 * np.sin(TAU * 2 * t - .6))
    # the inner robe: embroidery in the front opening, soft rolls on the ground
    n = 150; z = np.linspace(.2, BELT, n)[:, None]; u = 1 - z / BELT; roll = np.exp(-z / 7.5) * np.clip((14 - z) / 6, 0, 1) * (1.0 * np.sin(z * 1.45 + 1.1 * np.sin(2 * ph + 1) + .35 * np.sin(3 * ph))); k = 1 + (.03 * np.sin(13 * ph + 2 * u) + .018 * np.sin(31 * ph)) * u * np.clip(z / 9 - .4, 0, 1); sx, sy = wind(z); P = xyz([(np.interp(z, Z2, A2) * k + roll) * X + sx * .5, (np.interp(z, Z2, B2) * k + roll) * Y + sy * .5, z], -1)
    C = np.broadcast_to(LINEN, P.shape) * (1 + .10 * np.sin(13 * ph + 2 * u) * u * (z > 8) + .22 * roll)[..., None]; mid = (np.cos(ph + math.pi / 2) > .62) & (z > 9); x = P[..., 0] - sx * .5; zig = np.abs((z * .5 + np.abs((x * .55) % 2 - 1)) % 2 - 1) < .20; C = np.where(mid[..., None], INNER * (1 + .22 * np.sin(13 * ph))[..., None], C); C = np.where((mid & zig)[..., None], TEAL * 1.25, C); C = np.where((mid & (np.abs(x) < .28))[..., None], DEEP * 1.3, C)
    C = C * (1 - .42 * np.clip(1 - z / 6, 0, 1) * (.5 + .7 * noise((n, m), (4, 18), 6)))[..., None]; B.grid(P, worn(C, 10, .30)); coat(B, f, t, wind)
    # the short skirt of the jacket, split in front, with a teal edge
    n = 60; v = np.linspace(0, 1, n)[:, None]; hem = 37.6 + .5 * np.sin(4 * ph) + 1.2 * np.exp(-((np.cos(ph / 2 + math.pi / 4)) / .10) ** 2); z = BELT + .6 + (hem - BELT - .6) * v; d = 1.9 + 1.0 * v + .35 * v * np.sin(11 * ph + .5 * math.sin(TAU * 2 * t)); sx, sy = wind(z); P = xyz([(np.interp(z, Z2, A2) + d) * X + sx, (np.interp(z, Z2, B2) + d) * Y + sy, z], -1); split = (np.abs(P[..., 0] - sx) < .95) & (Y < 0)
    C = np.broadcast_to(LINEN, P.shape) * (1 + .12 * np.sin(11 * ph) * v)[..., None]; C = np.where(((z - hem) < 1.35)[..., None], TEAL, C); C = np.where(split[..., None], TEAL * 1.15, C); C = np.where((np.abs(z - hem - 1.45) < .16)[..., None], DEEP, C); B.grid(P, worn(C, 20, .20)); B.grid(P * (.97, .97, 1), C * .5)
    # the chest: a white jacket over a grey blue shirt, a wide teal collar down to the belt
    n = 170; z = np.linspace(44.0, 68.4, n)[:, None]; w = (z - 44) / 24.4; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.02; dist = np.abs(x) - np.clip((z - 49.0) * .345, 0, 9); vest = front & (dist < 0) & (z > 49); band = (front & (np.abs(dist - .75) < .95) & (z > 46)) | ((z > 65.6) & (z < 67.4) & ~front)
    q = 1 + .045 * np.sin(19 * ph + 2 * np.sin(4 * ph)) * np.exp(-w * 6) + .025 * np.sin(5 * ph + 11 * w) * (w < .75) + .020 * np.sin(15 * w - 2 * np.abs(x) / 8) * ~front; grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); d = .40 * band - .40 * vest; P = xyz([a * X * q * grow + d * X, b * Y * q * (1 + 1.6 * (grow - 1)) + d * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(LINEN, P.shape) * (1 + 2.0 * (q - 1))[..., None]; lattice = (np.abs(((x + z) * .55) % 1 - .5) < .10) | (np.abs(((x - z) * .55) % 1 - .5) < .10); C = np.where(vest[..., None], INNER * (1 - .22 * lattice)[..., None], C); C = np.where(band[..., None], TEAL * (1 + .45 * (np.abs(dist - .75) > .68))[..., None], C); B.grid(turn(P, at, 0, -bend), worn(C, 25, .30))
    # the belt
    z = np.linspace(-1, 1, 22)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); P = xyz([(7.7 + .95 * k) * X, (5.5 + .95 * k) * Y, 45.4 + 1.25 * z], -1); C = np.broadcast_to(TEAL * .9, P.shape) * (1 + .7 * (np.abs(np.abs(z) - .62) < .13))[..., None]; B.grid(P, worn(C, 30, .20)); B.tube(xyz([1.05 * np.cos(ph[0, ::12]), np.full(25, -6.7), 45.4 + 1.25 * np.sin(ph[0, ::12])], -1), .33, np.array((.30, .36, .27)), 8)
    v = np.linspace(0, 1, 26)
    for j, l in ((-1, 14.5), (1, 17)): B.tube(xyz([j * (.7 + .5 * v) + .8 * v ** 2 * math.sin(TAU * 2 * t - 1.2 - j * .3), -6.7 - 2.3 * np.sin(v * 1.5) - .4 * v, 44.2 - l * v], -1), .62 + .30 * v, worn((TEAL * np.where(v > .9, 1.9, 1.15)[:, None])[:, None], 31, .1)[:, 0], 10, .30)
    # the wide shoulder flaps
    for s in (-1, 1):
        n, m2 = 40, 90; v = np.linspace(0, 1, n)[:, None]; g = np.linspace(-1.75, 1.75, m2)[None]; o = 9.3 * np.sin(v * 1.45); lift = 1.0 * math.sin(TAU * 2 * t - .9) * .12; P = xyz([s * (4.6 + o * np.cos(g * .62) * (1.02 + .05 * np.sin(5 * g))), .2 + (1.5 + 5.4 * v) * np.sin(g) * .98, 66.0 - 1.4 * v - 4.2 * v ** 2.6 - 1.5 * np.abs(g) * v + .25 * np.sin(7 * g) * v + lift * v + .5 * br], -1)
        C = np.broadcast_to(LINEN * 1.04, P.shape) * (1 + .10 * np.sin(6 * g + 3 * v))[..., None]; e = np.minimum(1 - v, (1.75 - np.abs(g)) * .5); C = np.where((e < .115)[..., None], TEAL, C); C = np.where((np.abs(e - .13) < .016)[..., None], DEEP, C); P = turn(P, at, 0, -bend); C = worn(C, 50 + s, .20); B.grid(P, C, False); B.grid(P - (0, 0, .45), C * .5, False)
    # the arms: both hands behind the back; the right hand comes round to the front and shows its palm
    for s in (-1, 1):
        S = turn(np.array([[s * 9.4, .4, 60.6 + .45 * br]]), at, 0, -bend)[0]; k = show if s < 0 else 0.; idle = .3 * math.sin(TAU * 2 * t - .5); W0 = np.array([s * 4.6, 9.6 + .2 * idle, 37.6 + .4 * br]); W1 = np.array([-14.6, -9.4 + .5 * talk, 45.0 + 1.0 * talk]); wrist = lerp(W0, W1, k) + np.array([-9.5, 0, 1.5]) * math.sin(math.pi * k)
        arm(B, s, S, wrist, lerp((s * 1., .25, -.1), (-.7, .8, -.5), k), lerp((-s * .75, .25, -.75), (-.45, -.85, .12 + .10 * talk), k), lerp(.35, .10, k), lerp((s * .2, 1., .2), (-.25, .15, -1.), k), k)
    top = turn(np.array([[0, -.3, 67.6 + .5 * br]]), at, 0, -bend)[0]; B.tube([top - (0, -.3, 3), top + (0, -.6, 3)], (2.4, 2.1), SKIN * .85, 14); head(B, top + (0, -1.0, 3.9), -.38 * look + .08 * math.sin(TAU * t) * (1 - look), -.13 + .03 * math.sin(TAU * 2 * t) + .06 * talk, f in (6, 7, 33, 34, 60, 61), t); return B


render(RID, person, (W, H), FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.2)
