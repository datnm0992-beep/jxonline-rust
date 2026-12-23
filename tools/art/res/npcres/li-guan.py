"""Lễ Quan (礼官), the official in the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: wide chest, narrow waist, draped dark blue apron that is open at the sides, soft cap with a bent tail, clean face.
  blender -b --factory-startup --python-exit-code 1 -P li-guan.py -- OUT_FOLDER [samples] [directions, for example 0,1] [frames, for example 0,30]
It writes OUT_FOLDER/li-guan-st/frame_*.png, the input of "art png"."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, W, H, FOOT, FRAMES = 'li-guan-st', 72, 80, (24, 70), 64      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.90, .80, .84)                                                      # brings the mean colour to that of the original
GREEN, PALE, NAVY, BLUE, OCHRE = map(np.array, ((.185, .285, .165), (.225, .270, .200), (.027, .031, .060), (.056, .068, .140), (.175, .100, .060)))
CREAM, SKIN, HAIR, WHITE, HEM, JADE = map(np.array, ((.470, .400, .215), (.600, .365, .235), (.012, .010, .011), (.560, .545, .480), (.190, .135, .070), (.030, .200, .080)))


Z1, A1, B1 = np.array([(40.0, 6.1, 4.3), (42, 6.3, 4.4), (45, 7.2, 5.0), (49, 8.4, 5.7), (52.5, 9.0, 5.9), (55, 8.8, 5.3), (57, 7.2, 4.4), (58.6, 4.9, 3.6), (59.8, 3.2, 2.9), (60.8, 2.7, 2.6)]).T      # the chest
Z2, A2, B2 = np.array([(1.6, 8.3, 6.7), (8, 8.0, 6.4), (18, 7.7, 6.1), (30, 7.1, 5.5), (37, 6.4, 4.8), (41.5, 5.9, 4.3)]).T                                                                              # the long robe


def arm(B, s, S, wrist, pole, aim, curl, up):
    v, P, D = limb(S, wrist, pole, 11.6, 10.4)
    m = 40; t = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; bend = math.exp(-((D - 14) / 7) ** 2); r = np.interp(v, (0, .1, .3, .52, .75, .90, .95, 1), (2.9, 3.0, 2.6, 2.15, 2.15, 2.45, 2.85, 3.3))[:, None]
    fold = np.sin(w * 40 + 1.8 * np.sin(t + s) + s) * np.exp(-((w - .52) / .17) ** 2) * (.09 + .10 * bend) + np.sin(w * 26 + 2 * t + 2 * s) * .035 + np.sin(5 * t + 6 * w) * .03 * (w > .6) + .05 * np.sin(w * 60 + t) * np.exp(-((w - .84) / .08) ** 2)
    C = np.broadcast_to(GREEN, (74, m, 3)) * (1 + .38 * ((np.sin(9 * t + 3 * (np.round(w * 17) % 2)) > .45) & (np.abs(w * 17 - np.round(w * 17)) < .24)))[..., None]; C = np.where(((w > .915) | (w < .035))[..., None], BLUE, C); C = np.where(((w > .885) & (w < .915))[..., None], OCHRE * 1.6, C); B.tube(P, r * (1 + fold), worn(C, 40 + s), m)
    T = P[-1] - P[-4]; T /= np.linalg.norm(T); B.tube([P[-1] - T * 2.2, P[-1] + T * .5], (2.4, 2.1), WHITE * .7, 14); hand(B, s, P[-1] - T * .3, aim, curl, up, SKIN)


def panel(B, mid, half, hem, off, t, seed, swag, low):
    """One half of the apron: it hangs from the belt, its middle sags in deep round folds."""
    n, m = 110, 100; v, w = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]; hz = hem + low * np.abs(w) ** 1.35 + .35 * np.sin(5 * w + seed); z = 42.0 + (hz - 42.0) * v; ph = mid + w * half
    wave = TAU * (swag * (v + .42 * w * w) - .10 * math.sin(TAU * 2 * t)) + .5 * np.sin(3 * w + seed); f = (np.sin(wave) + .38 * np.sin(2 * wave + .7)) * (1 - np.abs(w) ** 2.5) * np.clip(v * 5, 0, 1) * (1.05 - .45 * v); side = np.sin(9 * w + 1.3 * seed + .5 * math.sin(TAU * 2 * t + 1)) * np.abs(w) ** 1.5 * v
    d = off + .62 * f + .42 * side + 1.0 * v * (1 - v) * (1 - w * w) + v ** 2 * (.35 + .55 * math.sin(TAU * 2 * t - 1.1 + seed)) ; a, b = np.interp(z, Z2, A2) + d, np.interp(z, Z2, B2) + d; swing = v ** 2 * .75 * np.sin(TAU * 2 * t - .8 - 1.2 * v + .4 * seed)
    P = xyz([a * np.cos(ph) + swing, b * np.sin(ph), z], -1); drop = (z - hz); edge = np.minimum(drop, (1 - np.abs(w)) * half * 7.2); C = np.broadcast_to(NAVY, P.shape) * (1.15 + .45 * f)[..., None]
    q = (np.sin(7 * ph + 2 * np.floor(z / 3.2)) > .82) & (np.abs(z % 3.2 - 1.6) < .5); C = np.where(q[..., None], NAVY * 2.6, C); C = np.where(((edge > 1.9) & (edge < 2.4))[..., None], OCHRE * .85, C); C = np.where((edge < 1.0)[..., None], OCHRE * 1.15, C); C = worn(C, 60 + int(seed), .20)
    B.grid(P, C, False); B.grid(P - xyz([np.cos(ph), np.sin(ph), 0 * ph], -1) * .35, C * .5, False)


def head(B, at, yaw, nod, blink, t):
    """A clean, lined face; hair behind it; the soft cap."""
    G = Body(); face(G, SKIN, HAIR * 1.5, blink)
    for s in (-1, 1): G.ball((s * 3.3, .5, -.2), (.55, 1.0, 1.35), SKIN * .95, 10); G.tube([(s * 3.1, -1.3, 2.0), (s * 3.25, -1.2, -.6), (s * 3.05, -.9, -3.0)], (.62, .55, .15), HAIR, 8, .7)
    f, p = np.meshgrid(np.linspace(0, math.pi, 90), np.linspace(0, TAU, 120, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); k = 1 + .035 * np.sin(22 * p); G.grid(xyz([X * 3.85 * k, 1.3 + Y * 3.45 * k, .7 + Z * 4.7], -1), HAIR * (1.0 + .9 * (np.sin(22 * p) > .6))[..., None])
    v = np.linspace(0, 1, 34)                                                                                       # long hair on the back
    for j in range(7):
        x = (j - 3) * .62; lag = math.sin(TAU * 2 * t - 1.6 - j * .3); G.tube(xyz([x * (1 - .45 * v) + .55 * lag * v ** 2, 3.6 + 2.2 * np.sin(v * 1.9) + 3.1 * v + .25 * lag * v, -1.5 - (13.5 + 1.8 * math.cos(j * 2.1)) * v], -1), np.interp(v, (0, .3, .8, 1), (.9, .75, .45, .1)), HAIR * (1 + .8 * (j % 2)), 8)
    c = np.array([(.2, 2.3, 3.95, 4.35), (.1, 3.7, 3.95, 4.35), (.1, 4.9, 3.75, 4.0), (.3, 6.1, 3.85, 3.4), (1.0, 7.3, 4.15, 2.5), (2.5, 8.0, 4.0, 1.9), (4.3, 7.8, 3.3, 1.6), (5.8, 6.6, 2.4, 1.3), (6.6, 5.0, 1.6, .95), (6.7, 3.6, .8, .5)]); s = np.linspace(0, len(c) - 1, 90); i = np.minimum(s.astype(int), len(c) - 2); u = (s - i)[:, None]; pt = lambda k: c[np.clip(i + k, 0, len(c) - 1)]
    q = .5 * (2 * pt(0) + (pt(1) - pt(-1)) * u + (2 * pt(-1) - 5 * pt(0) + 4 * pt(1) - pt(2)) * u ** 2 + (3 * pt(0) - pt(-1) - 3 * pt(1) + pt(2)) * u ** 3); tail = np.clip(s / 9 - .5, 0, 1) * 2; bob = math.sin(TAU * 2 * t - 1.0)
    m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; dy, dz = np.gradient(q[:, 0]), np.gradient(q[:, 1]); L = np.hypot(dy, dz) + 1e-9; ny, nz = dz / L, -dy / L; sq = lambda x: np.sign(x) * np.abs(x) ** .82; w = (s / 9)[:, None]; k = 1 + .05 * np.sin(4 * th + 14 * w) * (w > .3) + .045 * np.sin(38 * w + 1.5 * np.cos(th)) * (w > .25)
    P = xyz([q[:, 2:3] * sq(np.cos(th)) * k + (tail ** 2 * .7 * bob)[:, None], q[:, :1] + (q[:, 3] * ny)[:, None] * sq(np.sin(th)) * k, q[:, 1:2] + (q[:, 3] * nz)[:, None] * sq(np.sin(th)) * k + (tail ** 2 * .45 * math.sin(TAU * 4 * t))[:, None]], -1); C = np.broadcast_to(NAVY * 1.5, P.shape); C = np.where((w < .20)[..., None], NAVY * 1.05, C); C = np.where(((w > .195) & (w < .235))[..., None], BLUE * 1.3, C); C = np.where((np.abs(np.cos(th)) < .05)[..., None] & (w[..., None] > .23), NAVY * 1.1, C); G.grid(P, worn(C, 90, .16))
    G.ball((0, -4.45, 3.4), (.75, .45, .85), JADE * 1.6, 10); G.ball((0, -4.2, 3.4), (1.1, .4, 1.2), CREAM * .7, 10)
    for V, C, F in zip(G.V, G.C, G.F):
        V = V.copy(); c, s = math.cos(nod), math.sin(nod); V[:, 1], V[:, 2] = c * V[:, 1] - s * V[:, 2], s * V[:, 1] + c * V[:, 2]; B.V.append(turn(V, np.zeros(3), yaw) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); hip = float(ease((f - 12) / 12) * ease((56 - f) / 12)); look = float(ease((f - 24) / 7) * ease((47 - f) / 8)); shift = .7 * hip; m = 240; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .90; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); lean = lambda z: shift * np.sin(np.clip(z / 41, 0, 1.4) * math.pi / 2)[..., None] * np.array([1., 0, 0])
    # the long pale robe: pleats, a dark line at the open side, a wide brown hem with dirt
    n = 130; z = np.linspace(1.6, 41.5, n)[:, None]; u = 1 - z / 41.5; k = 1 + u ** .8 * (.040 * np.sin(17 * ph + 1.2 * np.sin(3 * ph)) + .030 * np.sin(29 * ph + 5 * u) + .025 * np.sin(6 * ph + 1.5 + .5 * math.sin(TAU * 2 * t))); wind = u ** 2 * .55 * np.sin(TAU * 2 * t - 1.4 * u)
    P = xyz([np.interp(z, Z2, A2) * X * k + wind, np.interp(z, Z2, B2) * Y * k, z + .25 * np.sin(4 * ph + 1) * (z < 4)], -1) + lean(z); C = np.broadcast_to(PALE, P.shape) * (1 + .20 * np.sin(17 * ph + 1.2 * np.sin(3 * ph)) * u + .10 * np.sin(29 * ph + 5 * u))[..., None]
    C = np.where((np.abs(np.abs(np.cos(ph)) - .985) < .006)[..., None], OCHRE * .7, C); C = np.where((z < 6.2)[..., None], HEM, C); C = np.where(((z > 6.2) & (z < 6.9) | (z > 3.6) & (z < 4.0))[..., None], OCHRE * .8, C); C = C * (1 - .60 * np.clip(1 - z / 15, 0, 1) * (.6 + .6 * noise((n, m), (5, 16), 5)))[..., None]; B.grid(P, worn(C, 10))
    for s in (-1, 1): B.ball((s * 3.6, -4.6, 1.3), (2.1, 4.3, 1.6), HAIR * 1.6); B.ball((s * 3.6, -4.7, .45), (2.3, 4.6, .6), WHITE * .7)
    b0 = len(B.V); panel(B, math.pi / 2, 1.22, 15.5, .75, t, 2., 3.6, 11.0); panel(B, -math.pi / 2, 1.30, 19.0, .55, t, 5., 2.2, 6.0); panel(B, -math.pi / 2, 1.12, 14.0, 1.25, t, 1., 4.3, 13.0)
    for i in range(b0, len(B.V)): B.V[i] = B.V[i] + (shift, 0, 0)
    # the chest in green brocade, full above the belt, the crossed collar with a blue edge
    n = 150; z = np.linspace(40.4, 60.8, n)[:, None]; w = (z - 40.4) / 20.4; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.05; q = 1 + .050 * np.sin(21 * ph + 2 * np.sin(4 * ph)) * np.exp(-w * 5) + .022 * np.sin(5 * ph + 12 * w) * (w < .75) + .020 * np.sin(18 * w - 2.5 * x / 8) * front
    lap = x - (z - 47.5) * .78 + .4; band = front & (np.abs(lap) < .95) & (z < 60); neck = front & (np.abs(x) < (z - 55.4) * .50) ; under = front & (np.abs(x + (z - 54.6) * .62) < .85) & (z > 54.6); seam = (np.abs(np.abs(x) - 7.2 + .25 * np.abs(z - 55)) < .30) & (z > 50.5); tail = (np.abs(x) < .16) & ~front
    d = .28 * band + .20 * under + .12 * seam - .35 * neck; grow = 1 + .022 * br * np.sin(np.clip(w * 1.25, 0, 1) * math.pi); P = xyz([a * X * q * grow + d * X, b * Y * q * (1 + 1.6 * (grow - 1)) + d * Y, z + .5 * br * w], -1); row = np.round(z / 1.7); flower = (np.sin(20 * ph + math.pi * (row % 2)) > .35) & (np.abs(z / 1.7 - row) < .27); leaf = (np.sin(40 * ph + 9 * z) > .8)
    C = np.broadcast_to(GREEN, P.shape) * (1 + .42 * flower + .16 * leaf - .35 * tail)[..., None]; C = np.where(seam[..., None], BLUE, C); C = np.where(under[..., None], BLUE, C); C = np.where(neck[..., None], WHITE, C); C = np.where(band[..., None], BLUE * (1 + .5 * (np.abs(lap) > .7))[..., None], C); P = turn(P, np.array([0, 0, 41.]), .10 * hip * 0 - .05 * look, .035 * hip) + (shift, 0, 0); B.grid(P, worn(C, 20))
    # the belt: a twisted cream sash with a knot, a jade ring and a tassel at the left hip
    z = np.linspace(-1, 1, 26)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); e = .16 * np.sin(5 * z + 3 * np.sin(ph) + 2 * ph); P = xyz([(6.15 + (.85 + e) * k) * X, (4.4 + (.85 + e) * k) * Y, 41.4 + 1.35 * z - .35 * np.cos(ph) ** 2], -1) + (shift, 0, 0); B.grid(P, worn(np.broadcast_to(CREAM, P.shape) * (1 + 1.1 * e)[..., None], 30))
    v = np.linspace(0, 1, 26); kx = 5.1 + shift; B.ball((kx, -4.0, 41.2), (1.1, .9, 1.2), CREAM * 1.05)
    for j, (dx, l) in enumerate(((-.5, 8.5), (.55, 10.5))): B.tube(xyz([kx + dx + dx * 1.2 * v + .8 * v ** 2 * math.sin(TAU * 2 * t - 1.3 - j * .5), -4.6 - 1.3 * v, 40.8 - l * v], -1), .62 + .28 * v, CREAM * (.95 - .1 * j), 10, .35)
    jx = 7.2 + shift + .5 * math.sin(TAU * 2 * t - 1.0); s = np.linspace(0, TAU, 25); B.tube([(6.4 + shift, -2.6, 40.6), (jx, -3.0, 36.6)], .22, JADE * .6, 6); B.tube(xyz([jx + 1.15 * np.cos(s), np.full(25, -3.1), 35.3 + 1.25 * np.sin(s)], -1), .46, JADE * 1.5, 8); B.tube([(jx, -3.1, 34), (jx + .3 * math.sin(TAU * 2 * t - 1.6), -3.2, 31.6), (jx + .8 * math.sin(TAU * 2 * t - 2.0), -3.3, 27.5)], (.35, .62, .75), HAIR * 2, 10)
    # the arms: the left hand goes to the hip and back
    up = .5 * br * .75; roll = .035 * hip; at = np.array([0, 0, 41.])
    for s in (-1, 1):
        S = turn(np.array([[s * 7.7, .2, 54.4 + up]]), at, 0, roll)[0] + (shift, 0, 0); k = hip if s > 0 else 0.; idle = .45 * math.sin(TAU * 2 * t - .5 + s * .4); W0 = np.array([s * 10.0 + idle * .5, -2.2 + idle * .4 - .6 * hip * (s < 0), 34.4 + up * .5]); W1 = np.array([9.4 + shift, -.9, 42.6 + up * .4]); wrist = lerp(W0, W1, k) + np.array([4.2, -1.6, 0]) * math.sin(math.pi * k)
        arm(B, s, S, wrist, lerp((s * .32, 1, 0), (1, .45, -.05), k), lerp((s * .08, -.18, -1), (-.80, -.62, -.28), k), lerp(.30 + .06 * idle, .42, k), lerp((s * -1., -.25, 0), (.55, -.80, .1), k))
    top = turn(np.array([[0, -.3, 60.3 + .5 * br]]), at, 0, roll)[0] + (shift, 0, 0); B.tube([top - (0, -.3, 3), top + (0, -.3, 3)], (2.2, 2.0), SKIN * .85, 14); head(B, top + (0, -.5, 4.1), .42 * look - .10 * math.sin(TAU * t) * (1 - look), -.20 + .03 * math.sin(TAU * 2 * t) - .03 * look, f in (7, 8, 34, 35), t); return B


render(RID, person, (W, H), FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=1.2, tall=.96)
