"""Shapes of a person without a scene: cloth, arms, hands, face, hair, poses. NPC scripts get it through person3d.py; a skill model imports it directly.
Units: one unit is one pixel of the original art. x is the left hand side of the person, y is behind the person, z is up; the person looks to -y."""
import math
import numpy as np

TAU = 2 * math.pi
xyz = lambda L, axis: np.stack(np.broadcast_arrays(*L), axis)
lerp = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def ease(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)


def noise(shape, cells, seed, wrap=True):
    """Soft noise from -1 to 1 that is fixed to the cloth, so stains do not swim when the person moves."""
    g = np.random.default_rng(seed).uniform(-1, 1, (cells[0] + 2, cells[1] + 1)); g[:, -1] = g[:, 0] if wrap else g[:, -1]
    y, x = np.linspace(0, cells[0], shape[0]), np.linspace(0, cells[1], shape[1]); i, j = np.minimum(y.astype(int), cells[0] - 1), np.minimum(x.astype(int), cells[1] - 1); u, v = (y - i), (x - j); u, v = (u * u * (3 - 2 * u))[:, None], (v * v * (3 - 2 * v))[None]
    return g[i][:, j] * (1 - u) * (1 - v) + g[i + 1][:, j] * u * (1 - v) + g[i][:, j + 1] * (1 - u) * v + g[i + 1][:, j + 1] * u * v


def worn(C, seed, k=.36):   # faded and stained cloth
    s = C.shape[:2]; return C * (1 + k * noise(s, (4, 6), seed) + k * .7 * noise(s, (14, 20), seed + 1) + k * .5 * np.random.default_rng(seed).uniform(-1, 1, s))[..., None]


def carried(T, side):
    """A side direction for each point of a path, carried along without twist. Use it as ref=('carried', side) for limbs that can point anywhere."""
    U = []; u = np.asarray(side, float)
    for d in T: u = u - d * (u @ d); u = u / (np.linalg.norm(u) + 1e-9); U.append(u)
    return np.array(U)


class Body:
    """x is the left hand side of the person, y is behind the person, z is up. The person looks to -y, at the viewer."""
    def __init__(s): s.V, s.F, s.C, s.n, s.glow = [], [], [], 0, []
    def grid(s, P, C, closed=True):
        a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b if closed else b - 1), indexing='ij'); k = (j + 1) % b
        s.F.append((xyz([i * b + j, i * b + k, (i + 1) * b + k, (i + 1) * b + j], -1) + s.n).reshape(-1, 4)); s.V.append(P.reshape(-1, 3)); s.C.append(np.broadcast_to(C, P.shape).reshape(-1, 3)); s.n += a * b
    def light(s, P, C):
        """A surface that shines and is partly clear, such as the trail of a sword. C has four values: colour and strength."""
        a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); s.glow.append((P.reshape(-1, 3), xyz([i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j], -1).reshape(-1, 4), C.reshape(-1, 4)))
    def ball(s, c, r, col, n=14):
        f, t = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, 2 * n, endpoint=False), indexing='ij'); s.grid(xyz([np.sin(f) * np.cos(t), np.sin(f) * np.sin(t), np.cos(f)], -1) * r + np.asarray(c, float), np.asarray(col, float))
    def tube(s, P, r, col, m=16, flat=1., ref=(0, 1., 0)):
        """r and col: one value, one for each point of the path, or one for each point and angle."""
        P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; U = carried(T, ref[1]) if ref[0] == 'carried' else np.cross(T, np.array(ref, float)); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; X = np.cross(U, T); t = np.linspace(0, TAU, m, endpoint=False)
        r = np.asarray(r, float); r = r[:, None] if r.ndim == 1 else r; r = np.broadcast_to(r, (n, m)); col = np.asarray(col, float); col = col[:, None] if col.ndim == 2 else col; col = np.broadcast_to(col, (n, m, 3))
        Q = P[:, None] + r[..., None] * (np.cos(t)[None, :, None] * U[:, None] + flat * np.sin(t)[None, :, None] * X[:, None]); s.grid(np.concatenate([P[:1, None].repeat(m, 1), Q, P[-1:, None].repeat(m, 1)]), np.concatenate([col[:1], col, col[-1:]]))


def turn(P, at, yaw, roll=0.):
    c, s = math.cos(yaw), math.sin(yaw); P = P - at; x, y, z = P[..., 0], P[..., 1], P[..., 2]; x, y = c * x - s * y, s * x + c * y; c, s = math.cos(roll), math.sin(roll); return xyz([c * x - s * z, y, s * x + c * z], -1) + at


def rot(yaw=0., pitch=0., roll=0.):
    """yaw turns to the left hand side, pitch leans forward, roll leans to the left hand side. Use it as P @ rot(...).T"""
    c, s = math.cos(yaw), math.sin(yaw); Z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); c, s = math.cos(pitch), math.sin(pitch); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); c, s = math.cos(roll), math.sin(roll); return Z @ X @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def between(keys, t):
    """The pose at time t. keys: [(time, {name: value or list})]; each has all names. Smooth, and without overshoot at a stop."""
    T = np.array([k[0] for k in keys], float); i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); h = T[i + 1] - T[i]; u = float(np.clip((t - T[i]) / h, 0, 1)); out = {}
    for n in keys[0][1]:
        V = np.array([np.asarray(k[1][n], float) for k in keys]); D = (V[1:] - V[:-1]) / np.diff(T).reshape(-1, *[1] * (V.ndim - 1)); a, b = D[:-1], D[1:]; m = np.zeros_like(V); same = a * b > 0; m[1:-1] = np.where(same, 2 * a * b / np.where(same, a + b, 1), 0)
        out[n] = (2 * u ** 3 - 3 * u ** 2 + 1) * V[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (3 * u ** 2 - 2 * u ** 3) * V[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]
    return out


def limb(S, wrist, pole, l1, l2):
    """The path of an arm. Both parts keep their length; the elbow goes to the side of "pole"."""
    d = wrist - S; D = min(np.linalg.norm(d), l1 + l2 - .05); d /= np.linalg.norm(d); k = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(l1 * l1 - k * k, 0)); p = pole - d * (pole @ d); p /= np.linalg.norm(p); E = S + d * k + p * h; wrist = S + d * D
    v = np.linspace(0, 1, 74); P = np.where(v[:, None] < .52, lerp(0, 1, v[:, None] / .52) * (E - S) + S, (v[:, None] - .52) / .48 * (wrist - E) + E); Q = np.pad(P, ((9, 9), (0, 0)), 'reflect', reflect_type='odd'); ker = np.hanning(19)[1:-1]; ker /= ker.sum(); P = xyz([np.convolve(Q[:, i], ker, 'same')[9:-9] for i in range(3)], 1); return v, P, D


def hand(B, s, h, aim, curl, up, skin):
    """An open hand from the wrist h. up is the side of the back of the hand."""
    aim = aim / np.linalg.norm(aim); side = np.cross(aim, up); side /= np.linalg.norm(side); nrm = np.cross(side, aim)
    B.tube([h, h + aim * 1.3, h + aim * 2.6], (1.05, 1.45, 1.35), skin, 12, .62, nrm)
    for j in range(4):
        q = h + aim * 2.4 + side * (j - 1.5) * .68; a1 = aim * math.cos(curl) - nrm * math.sin(curl); a2 = aim * math.cos(2 * curl) - nrm * math.sin(2 * curl); l = (1.15, 1.4, 1.35, 1.05)[j]; B.tube([q, q + a1 * l, q + a1 * l + a2 * l], (.42, .40, .30), skin * (1.0 - .07 * (j % 2)), 8)
    q = h + aim * .8 - side * 1.2 * s; B.tube([q, q + aim * 1.1 - side * .7 * s - nrm * .3, q + aim * 2.3 - side * .7 * s - nrm * .7], (.5, .46, .32), skin * 1.05, 8)


def easy_hand(B, s, h, aim, bend, up, skin):
    """A natural hand from the wrist h: the thumb is on the front side, each finger has three bones and bends in a soft arc, more at the little finger.
    up is the side of the back of the hand. bend is the angle of one joint: about .2 for a loose hand, .85 for a hand round a grip. Returns the middle of the grip."""
    aim = aim / np.linalg.norm(aim); side = np.cross(aim, up); side /= np.linalg.norm(side); nrm = np.cross(side, aim); thumb = side * s; ref = ('carried', nrm)
    B.tube([h - aim * .9, h, h + aim * .9, h + aim * 2.0, h + aim * 2.7], (1.30, 1.30, 1.32, 1.36, 1.20), skin, 14, .68, ref)
    for j, long in enumerate((2.55, 2.85, 2.65, 2.10)):
        q = h + aim * (2.55 - .10 * abs(j - 1)) + thumb * (.96 - .64 * j); P, a = [q], 0.
        for k, part in enumerate((.42, .32, .26)): a += bend * (.80 + .10 * j) * (.75, 1.1, .9)[k]; P.append(P[-1] + (aim * math.cos(a) - nrm * math.sin(a) - thumb * .05 * (j - 1)) * long * part)
        B.tube(P, (.40, .38, .34, .25), skin * (1.0 - .06 * (j % 2)), 8)
    q = h + aim * .7 + thumb * .95; k = min(bend, 1.); B.tube([q, q + aim * .95 + thumb * .55 - nrm * .25, q + aim * 1.9 + thumb * (.62 - .35 * k) - nrm * (.40 + .55 * k), q + aim * 2.5 + thumb * (.50 - .75 * k) - nrm * (.50 + .85 * k)], (.50, .48, .40, .28), skin * 1.04, 8)
    return h + aim * 2.45 - nrm * .80


def face(G, skin, brow, blink, white=(.42, .409, .36)):
    n, m = 90, 120; f, p = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, m, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); g = lambda x, z, a, b: np.exp(-((X - x) / a) ** 2 - ((Z - z) / b) ** 2) * (Y < 0); two = lambda x, z, a, b: g(x, z, a, b) + g(-x, z, a, b)
    jaw = 1 - .30 * np.clip(-Z - .1, 0, 1) ** 1.3; r = 1 + .26 * g(0, -.10, .13, .20) + .10 * g(0, .12, .10, .22) - .10 * two(.36, .13, .20, .13) + .07 * two(.38, .36, .28, .09) + .06 * two(.50, -.12, .22, .18) - .05 * two(.52, -.45, .16, .22) + .05 * g(0, -.47, .24, .05) + .05 * g(0, -.60, .20, .06) + .10 * g(0, -.85, .25, .14)
    P = xyz([X * 3.35 * jaw * r, Y * 3.95 * (1 - .12 * np.clip(-Z, 0, 1)) * r, Z * 4.75], -1); C = np.broadcast_to(skin, P.shape) * (1 + .22 * two(.5, -.1, .25, .2) + .18 * g(0, -.05, .14, .2) - .30 * two(.36, .13, .20, .12) - .22 * two(.30, -.33, .07, .16))[..., None]; front = Y < -.2
    eye = front & (np.abs(np.abs(X) - .37) < .20) & (np.abs(Z - .12) < (.035 if blink else .075)); C = np.where(eye[..., None], np.array((.012, .010, .011)) if blink else np.array(white), C); C = np.where((eye & (np.abs(np.abs(X) - .36) < .10))[..., None], np.array((.012, .010, .011)), C); C = np.where((front & (np.abs(np.abs(X) - .38) < .27) & (np.abs(Z - .335 - .10 * (np.abs(X) - .3)) < .050))[..., None], brow, C)
    C = np.where((front & (np.abs(X) < .23) & (np.abs(Z + .52) < .055))[..., None], np.array((.26, .075, .055)), C); C = C * (1 - .22 * (front & (Z < -.62) & (np.abs(X) < .6)))[..., None]; G.grid(P, C)


def man_face(G, skin, brow, blink, stubble=1.):
    """A natural face of a man: long, with a brow ridge, deep small eyes, a narrow nose bridge, cheekbones, a firm jaw and some stubble. It has no ears: let hair cover them, see "side_hair", or use "ears". stubble: 0 for a smooth face."""
    f, p = np.meshgrid(np.linspace(0, math.pi, 170), np.linspace(0, TAU, 220, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); front = Y < -.1; x = np.abs(X); g = lambda a, z, s, h: np.exp(-((x - a) / s) ** 2 - ((Z - z) / h) ** 2) * front
    nose = np.interp(Z, (-.30, -.235, -.17, .08, .26), (0, .10, .19, .075, 0)) * np.exp(-(X / np.interp(Z, (-.25, -.15, .1), (.16, .125, .07))) ** 2) * front; jaw = 1 - .10 * ease((-Z - .1) / .4) - .34 * np.clip(-Z - .45, 0, 1) ** 1.1
    r = 1 + nose + .055 * g(0, .30, .55, .07) - .085 * g(.34, .13, .17, .085) + .055 * g(.50, -.08, .16, .11) - .055 * g(.48, -.36, .16, .16) + .035 * g(0, -.455, .17, .03) + .04 * g(0, -.535, .15, .035) + .10 * g(0, -.80, .20, .12); P = xyz([X * 3.2 * jaw * r, Y * 3.75 * (1 - .07 * np.clip(-Z, 0, 1)) * r, Z * 5.0], -1)
    tone = 1 - .50 * g(.33, .13, .17, .085) - .24 * g(.13, .03, .05, .14) - .22 * g(.47, -.38, .15, .16) + .14 * g(.48, -.06, .15, .09) + .12 * g(0, -.04, .06, .16) - .30 * g(0, -.265, .13, .03) - .25 * g(0, -.63, .16, .04) - .28 * ease((x - .55) / .35) * front; C = np.broadcast_to(skin, P.shape) * tone[..., None]
    beard = front * np.clip(ease((-Z - .36) / .16) * (1 - g(0, -.49, .24, .085)) + .8 * g(0, -.37, .24, .045), 0, 1); C = C * (1 - .36 * stubble * beard[..., None] * np.array((1.1, .95, .80)))
    eye = front & (np.abs(x - .345) < .165) & (np.abs(Z - .105 - .05 * (x - .34)) < (.018 if blink else .050)); C = np.where(eye[..., None], np.asarray(skin) * .10 if blink else np.array((.21, .18, .155)), C); C = np.where((eye & (np.abs(x - .335) < .085))[..., None], np.array((.018, .012, .010)), C); lid = front & (np.abs(x - .35) < .20) & (np.abs(Z - .158 - .05 * (x - .34)) < .020); C = np.where(lid[..., None], np.asarray(skin) * .10, C)
    C = np.where((front & (np.abs(x - .37) < .24) & (np.abs(Z - .265 - .16 * (x - .35)) < .042 * np.clip(1.5 - 1.8 * np.abs(x - .30), .4, 1)))[..., None], brow, C); C = np.where((front & (x < .21) & (np.abs(Z + .495) < .065 * (1 - (x / .23) ** 2)))[..., None], np.asarray(skin) * np.array((.70, .42, .40)), C); C = np.where((front & (x < .23) & (np.abs(Z + .492) < .014))[..., None], np.asarray(skin) * .16, C); G.grid(P, C)


def woman_face(G, skin, brow, blink):
    """A natural face of a woman: a smooth oval with a small chin, soft cheeks, a small nose, thin curved brows, longer eyes and soft red lips. Same size and place as "man_face". Use a neck of less than half the width of the head."""
    f, p = np.meshgrid(np.linspace(0, math.pi, 170), np.linspace(0, TAU, 220, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); front = Y < -.1; x = np.abs(X); g = lambda a, z, s, h: np.exp(-((x - a) / s) ** 2 - ((Z - z) / h) ** 2) * front
    nose = np.interp(Z, (-.27, -.21, -.15, .06, .22), (0, .065, .12, .035, 0)) * np.exp(-(X / np.interp(Z, (-.22, -.12, .1), (.115, .09, .06))) ** 2) * front; jaw = 1 - .08 * ease((-Z - .05) / .5) - .22 * np.clip(-Z - .45, 0, 1) ** 1.1
    r = 1 + nose - .045 * g(.34, .10, .17, .09) + .035 * g(.46, -.16, .20, .15) + .035 * g(0, -.44, .12, .03) + .035 * g(0, -.51, .11, .03) + .05 * g(0, -.78, .15, .10); P = xyz([X * 3.2 * jaw * r, Y * 3.75 * (1 - .10 * np.clip(-Z, 0, 1)) * r, Z * 5.0], -1)
    tone = 1 - .22 * g(.34, .13, .18, .08) - .10 * g(.12, .0, .05, .12) + .08 * g(0, -.05, .05, .14) - .20 * g(0, -.245, .09, .025) - .14 * g(0, -.60, .13, .035) - .16 * ease((x - .62) / .3) * front; C = np.broadcast_to(skin, P.shape) * tone[..., None] * (1 + g(.46, -.20, .16, .12)[..., None] * np.array((.10, -.04, -.03)))
    lift = .10 * (x - .34); eye = front & (np.abs(x - .345) < .155) & (np.abs(Z - .09 - lift) < (.014 if blink else .046)); C = np.where(eye[..., None], np.asarray(skin) * .12 if blink else np.array((.34, .30, .27)), C); C = np.where((eye & (np.abs(x - .335) < .078))[..., None], np.array((.022, .014, .012)), C)
    C = np.where((front & (np.abs(x - .355) < .185) & (np.abs(Z - .148 - lift) < .026))[..., None], np.asarray(skin) * .10, C); C = np.where((front & (np.abs(x - .36) < .20) & (np.abs(Z - .215 - .10 * np.cos((x - .37) * 6)) < .030))[..., None], brow, C)
    C = np.where((front & (x < .19) & (np.abs(Z + .475) < .075 * (1 - (x / .205) ** 2)))[..., None], np.asarray(skin) * np.array((.74, .30, .30)), C); C = np.where((front & (x < .15) & (np.abs(Z + .472) < .010))[..., None], np.asarray(skin) * np.array((.35, .13, .13)), C); G.grid(P, C)


def ears(G, skin):
    """Flat ears with a rim and a lobe, close to the head, for a person whose hair does not cover them. Use them together with "man_face"."""
    q = np.linspace(0, 1, 22)
    for s in (-1, 1):
        rim = np.stack([s * (3.12 + .34 * np.sin(q * math.pi) + .10 * q), .15 + .78 * np.sin(q * 3.9 - .35), 1.15 - 2.55 * q + .25 * np.sin(q * math.pi)], -1); G.tube(rim, np.interp(q, (0, .15, .6, .9, 1), (.10, .22, .20, .27, .12)), np.asarray(skin) * .92, 8)
        G.tube([(s * 3.05, .30, .95), (s * 3.20, .42, 0), (s * 3.10, .20, -1.0)], (.25, .52, .20), np.asarray(skin) * .62, 10, .35, (1, 0, 0))


def side_hair(G, col, sway, wide=4.4, end=-6.4):
    """Loose hair on both sides of the face, from the parting to the jaw. It covers the ears and makes the face narrow. Use it together with "hair_mass"."""
    n, m = 90, 64; v = np.linspace(0, 1, n)[:, None]
    for s in (-1, 1):
        u = np.linspace(0, 1, m)[None]; a0 = np.interp(v, (0, .10, .28, .55, .82, 1), (.04, .32, .56, .66, .70, .80)); a = a0 + (1.75 - a0) * u; low = end + .95 * np.sin(7 * a + 1.5 * s) + .7 * np.sin(16 * a + s) + 1.3 * (1 - u); z = 5.1 + (low - 5.1) * v; g = strands(a * 1.3 + s, 4 * v); lock = np.sin(9 * a + 2.2 * v + s) * np.clip(v * 2 - .2, 0, 1); b = np.array([[sway(.8 + 1.5 * k + .4 * s)] for k in v[:, 0]]) * v ** 2; rx = np.interp(v, (0, .12, .35, .7, 1), (1.6, 3.3, wide, wide, wide - .55)); ry = np.interp(v, (0, .12, .35, .7, 1), (1.9, 3.7, 4.5, 4.4, 4.0))
        layer = lambda q, d: xyz([s * (rx - d) * (1 + .025 * g + .055 * lock) * np.sin(a) + .8 * b, .55 - (ry - d) * (1 + .025 * g + .055 * lock) * np.cos(a) + .25 * b, z], -1); thick = .75 * np.sin(math.pi * np.clip(u * .96 + .02, 0, 1)) ** .5; C = np.asarray(col) * ((.95 + .30 * g + .34 * lock) * (1.12 - .50 * v))[..., None]; G.grid(np.concatenate([layer(0, 0), layer(0, thick)[:, ::-1]], 1), np.concatenate([C, C[:, ::-1] * .5], 1))


def strands(p, v):
    """Fine combed hair, from -1 to 1. p is the angle around the head, v goes along the hair. Uneven, so that it does not look like sticks."""
    return .45 * np.sin(17 * p + 1.6 * v + .8 * np.sin(3 * p)) + .33 * np.sin(31 * p - 2.1 * v + 1.3 * np.sin(5 * p)) + .22 * np.sin(53 * p + 3 * v)


def locks(G, col, sway, n=230, seed=5, wide=4.4, end=-6.2, front=.62):
    """Fine loose locks over "hair_mass" and "side_hair", from the crown to the jaw and the neck. Each has its own length, colour and bend, so the hair does not look like a helmet. front: the angle beside the face where they start; about 1.3 leaves the cheeks free."""
    v = np.linspace(0, 1, 26); Q = np.random.default_rng(seed).random((n, 7))
    for i, q in enumerate(Q):
        a = (front + (TAU - 2 * front) * (i + q[0]) / n); s = math.sin(a); c = math.cos(a); back = max(0, -c); low = end - 2.6 * back - 3.4 * q[1] ** 2.5 + 2.2 * (q[1] < .3); z = 5.35 + (low - 5.35) * v ** (1.12 - .2 * q[2]); k = np.interp(z, (-9, -5, 0, 2.6, 4.4, 5.4), (.74, .90, 1, .97, .72, .34)); out = .10 + .42 * q[3]; b = np.array([sway(.8 + 1.5 * x + .8 * q[4]) for x in v]) * v ** 2; bend = .30 * np.sin(5 * v + 6 * q[5]) * v
        P = np.stack([s * (wide + out) * k + .9 * b + bend * c, .6 - c * ((4.4 if c > 0 else 4.7) + out) * k + .3 * b + bend * s, z], -1); tone = (.55 + 1.15 * q[6] ** 1.6) * (1.12 - .45 * v + .30 * np.exp(-((v - .22) / .10) ** 2)); G.tube(P, np.interp(v, (0, .2, .7, 1), (.22, .40, .34, .03)) * (.65 + .6 * q[4]), np.asarray(col)[None] * tone[:, None], 6)


LONG_HAIR = ((5.75, .1, .7, .1), (5.35, 1.9, .75, 2.1), (4.3, 3.1, .8, 3.4), (2.5, 3.8, .9, 4.1), (0, 4.0, 1.15, 4.25), (-3, 3.9, 1.8, 4.1), (-6, 3.65, 3.3, 3.9), (-9, 3.3, 4.8, 3.3), (-12, 2.8, 6.2, 2.5), (-15, 2.1, 7.1, 1.8), (-18, 1.25, 7.6, 1.1), (-20.5, .15, 7.8, .15))


def hair_mass(G, col, sway, rows=LONG_HAIR, line=2.9):
    """Long hair as one surface from the crown to the tip: no rim and no separate sticks. It leaves the face free below the hairline "line".
    rows: height, half width, middle of the depth, half depth, all from the middle of the head. It must lie outside the collar and the back.
    sway(lag) goes from -1 to 1."""
    R = np.array(rows, float); n, m = 190, 260; v = np.linspace(0, 1, n)[:, None]; p = np.linspace(0, TAU, m, endpoint=False)[None]; k = np.linspace(0, 1, len(R)); ker = np.hanning(15)[1:-1]; at = lambda i: np.convolve(np.pad(np.interp(v[:, 0], k, R[:, i]), 6, 'reflect', reflect_type='odd'), ker / ker.sum(), 'valid')[:, None]
    z = at(0); low = np.clip((-z - 1) / 17, 0, 1); g = strands(p, 5 * v); lock = np.sin(5 * p + 2.4 * v + .6) * low; q = 1 + .022 * g * np.clip(v * 5, 0, 1) + .085 * lock; b = np.array([[sway(.9 + 1.4 * x)] for x in v[:, 0]]); open_face = 1 - .72 * ease((line + .9 - z) / 1.6)
    d = np.where(np.sin(p) < 0, at(3) * open_face, at(3)); P = xyz([at(1) * q * np.cos(p) + .9 * b * low ** 2, at(2) + d * q * np.sin(p) + .25 * b * low ** 2, z + (.9 * np.sin(5 * p + 1) + .5 * np.sin(11 * p)) * low ** 3], -1)
    G.grid(P, np.asarray(col) * (.88 + .17 * g + .16 * lock)[..., None])


def nod_and_turn(V, yaw, nod):
    """Moves the head around its middle. Long hair hangs down: its lower part follows the head only a little, so it stays outside the back."""
    x, y, z = V.T; k = 1 - .88 * ease((-z - 2) / 9) * ease((y - .5) / 2.5); c, s = np.cos(nod * k), np.sin(nod * k); y, z = c * y - s * z, s * y + c * z; c, s = np.cos(yaw * k), np.sin(yaw * k); return np.stack([c * x - s * y, s * x + c * y, z], -1)


def back_sword(B, top, tip, lacquer, metal, grip, gem, wide=1.15, cord=7.5, seed=95):
    """A straight sword in a scabbard on the back, from the knob "top" to the end "tip". Keep it clear of the head. The flat side lies on the back.
    lacquer, metal, grip and gem are colours; wide is half the width of the scabbard, cord the length of the grip."""
    top, tip = np.asarray(top, float), np.asarray(tip, float); d = tip - top; L = np.linalg.norm(d); d /= L; g = np.cross(d, (0, 1., 0)); g /= np.linalg.norm(g); ref = ('carried', g); m = 26; th = np.linspace(0, TAU, m, endpoint=False)[None]; k = wide; at = lambda x: top + d * x; end = cord + 1.6
    def part(x0, x1, n, r, C, flat, fade=.26): w = np.linspace(0, 1, n)[:, None]; B.tube([at(x0 + (x1 - x0) * q) for q in w[:, 0]], r(w), worn(C(w) * np.ones((n, m, 1)), seed, fade), m, flat, ref)
    edge = lambda w: (1 + .5 * (np.abs(np.cos(th)) > .93) - .3 * np.abs(np.sin(th)) ** 6)[..., None] * np.ones_like(w)[..., None]; twist = lambda w: np.maximum(np.sin(w * 36 + 2 * th), np.sin(w * 36 - 2 * th))
    part(-.3, 1.7, 22, lambda w: k * np.interp(w, (0, .15, .4, .65, .85, 1), (.1, .65, 1.0, 1.0, .7, .5)), lambda w: metal * edge(w), .62); part(1.5, cord + .4, 80, lambda w: k * np.interp(w, (0, .3, .6, 1), (.56, .68, .68, .60)) * (1 + .07 * twist(w)), lambda w: grip * (.62 + np.clip(twist(w), 0, 1))[..., None], .72)
    u = np.linspace(-1, 1, 40); a = np.abs(u); B.tube([at(cord + .8 + .9 * q ** 2.2) + g * 2.35 * k * x for x, q in zip(u, a)], k * np.interp(a, (0, .25, .55, .85, .96, 1), (.85, .68, .46, .62, .42, .06)), worn(metal * np.ones((40, m, 1)), seed - 1, .3), m, .85, ('carried', d)); B.ball(at(cord + .8) + (0, .75 * k, 0), (.62 * k, .4 * k, .62 * k), gem, 10)
    band = lambda w: (w < .07) | (np.abs(w - .27) < .016) | (np.abs(w - .52) < .016) | (w > .90); line = lambda w: (np.abs(w - .083) < .006) | (np.abs(w - .887) < .006) | (np.abs(np.abs(w - .27) - .023) < .005) | (np.abs(np.abs(w - .52) - .023) < .005)
    def coat(w): C = lacquer * (1 + 1.1 * np.exp(-((np.sin(th) + .45) / .24) ** 2) + .5 * noise((len(w), m), (20, 6), seed + 2) + .14 * np.sin(130 * w + 3 * np.sin(2 * th)))[..., None]; C = np.where(np.broadcast_to(band(w), C.shape[:2])[..., None], metal * edge(w), C); return np.where(np.broadcast_to(line(w), C.shape[:2])[..., None], metal * .3, C)
    part(end, L, 140, lambda w: k * (1 + .12 * band(w)) * np.interp(w, (0, .8, .96, 1), (1, .88, .76, .2)), coat, .52)
