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


def face(G, skin, brow, blink, white=(.42, .409, .36)):
    n, m = 90, 120; f, p = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, m, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); g = lambda x, z, a, b: np.exp(-((X - x) / a) ** 2 - ((Z - z) / b) ** 2) * (Y < 0); two = lambda x, z, a, b: g(x, z, a, b) + g(-x, z, a, b)
    jaw = 1 - .30 * np.clip(-Z - .1, 0, 1) ** 1.3; r = 1 + .26 * g(0, -.10, .13, .20) + .10 * g(0, .12, .10, .22) - .10 * two(.36, .13, .20, .13) + .07 * two(.38, .36, .28, .09) + .06 * two(.50, -.12, .22, .18) - .05 * two(.52, -.45, .16, .22) + .05 * g(0, -.47, .24, .05) + .05 * g(0, -.60, .20, .06) + .10 * g(0, -.85, .25, .14)
    P = xyz([X * 3.35 * jaw * r, Y * 3.95 * (1 - .12 * np.clip(-Z, 0, 1)) * r, Z * 4.75], -1); C = np.broadcast_to(skin, P.shape) * (1 + .22 * two(.5, -.1, .25, .2) + .18 * g(0, -.05, .14, .2) - .30 * two(.36, .13, .20, .12) - .22 * two(.30, -.33, .07, .16))[..., None]; front = Y < -.2
    eye = front & (np.abs(np.abs(X) - .37) < .20) & (np.abs(Z - .12) < (.035 if blink else .075)); C = np.where(eye[..., None], np.array((.012, .010, .011)) if blink else np.array(white), C); C = np.where((eye & (np.abs(np.abs(X) - .36) < .10))[..., None], np.array((.012, .010, .011)), C); C = np.where((front & (np.abs(np.abs(X) - .38) < .27) & (np.abs(Z - .335 - .10 * (np.abs(X) - .3)) < .050))[..., None], brow, C)
    C = np.where((front & (np.abs(X) < .23) & (np.abs(Z + .52) < .055))[..., None], np.array((.26, .075, .055)), C); C = C * (1 - .22 * (front & (Z < -.62) & (np.abs(X) < .6)))[..., None]; G.grid(P, C)


def strands(p, v):
    """Fine combed hair, from -1 to 1. p is the angle around the head, v goes along the hair. Uneven, so that it does not look like sticks."""
    return .45 * np.sin(17 * p + 1.6 * v + .8 * np.sin(3 * p)) + .33 * np.sin(31 * p - 2.1 * v + 1.3 * np.sin(5 * p)) + .22 * np.sin(53 * p + 3 * v)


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
