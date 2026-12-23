"""Lễ Quan (礼官), the official in the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: wide chest, narrow waist, draped dark blue apron that is open at the sides, soft cap with a bent tail, clean face.
  blender -b --factory-startup --python-exit-code 1 -P li-guan.py -- OUT_FOLDER [samples] [directions, for example 0,1] [frames, for example 0,30]
It writes OUT_FOLDER/li-guan-st/frame_*.png, the input of "art png"."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], SAMPLES = Path(argv[0]).resolve(), int(argv[1]) if len(argv) > 1 else 32
pick = lambda i, n: [int(x) for x in argv[i].split(',')] if len(argv) > i else list(range(n))
RID, W, H, FOOT, DENSITY, DIRS, FRAMES = 'li-guan-st', 72, 80, (24, 70), 2, 8, 64      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.90, .80, .84)                                                      # brings the mean colour to that of the original
GREEN, PALE, NAVY, BLUE, OCHRE = map(np.array, ((.185, .285, .165), (.225, .270, .200), (.027, .031, .060), (.056, .068, .140), (.175, .100, .060)))
CREAM, SKIN, HAIR, WHITE, HEM, JADE = map(np.array, ((.470, .400, .215), (.600, .365, .235), (.012, .010, .011), (.560, .545, .480), (.190, .135, .070), (.030, .200, .080)))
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


def material(name, rough, bump):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough
    c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'; ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 3; ao.samples = 4; L.new(c.outputs[0], ao.inputs['Color'])
    p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.5; L.new(ao.outputs['AO'], p.inputs[0]); s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; L.new(c.outputs[0], s.inputs[0]); L.new(p.outputs[0], s.inputs['Scale']); L.new(s.outputs[0], b.inputs['Base Color']); return m


class Body:
    """x is the left hand side of the person, y is behind the person, z is up. The person looks to -y, at the viewer."""
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def grid(s, P, C, closed=True):
        a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b if closed else b - 1), indexing='ij'); k = (j + 1) % b
        s.F.append((xyz([i * b + j, i * b + k, (i + 1) * b + k, (i + 1) * b + j], -1) + s.n).reshape(-1, 4)); s.V.append(P.reshape(-1, 3)); s.C.append(np.broadcast_to(C, P.shape).reshape(-1, 3)); s.n += a * b
    def ball(s, c, r, col, n=14):
        f, t = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, 2 * n, endpoint=False), indexing='ij'); s.grid(xyz([np.sin(f) * np.cos(t), np.sin(f) * np.sin(t), np.cos(f)], -1) * r + np.asarray(c, float), np.asarray(col, float))
    def tube(s, P, r, col, m=16, flat=1., ref=(0, 1., 0)):
        """r and col: one value, one for each point of the path, or one for each point and angle."""
        P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; U = np.cross(T, np.array(ref, float)); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; X = np.cross(U, T); t = np.linspace(0, TAU, m, endpoint=False)
        r = np.asarray(r, float); r = r[:, None] if r.ndim == 1 else r; r = np.broadcast_to(r, (n, m)); col = np.asarray(col, float); col = col[:, None] if col.ndim == 2 else col; col = np.broadcast_to(col, (n, m, 3))
        Q = P[:, None] + r[..., None] * (np.cos(t)[None, :, None] * U[:, None] + flat * np.sin(t)[None, :, None] * X[:, None]); s.grid(np.concatenate([P[:1, None].repeat(m, 1), Q, P[-1:, None].repeat(m, 1)]), np.concatenate([col[:1], col, col[-1:]]))


def turn(P, at, yaw, roll=0.):
    c, s = math.cos(yaw), math.sin(yaw); P = P - at; x, y, z = P[..., 0], P[..., 1], P[..., 2]; x, y = c * x - s * y, s * x + c * y; c, s = math.cos(roll), math.sin(roll); return xyz([c * x - s * z, y, s * x + c * z], -1) + at


Z1, A1, B1 = np.array([(40.0, 6.1, 4.3), (42, 6.3, 4.4), (45, 7.2, 5.0), (49, 8.4, 5.7), (52.5, 9.0, 5.9), (55, 8.8, 5.3), (57, 7.2, 4.4), (58.6, 4.9, 3.6), (59.8, 3.2, 2.9), (60.8, 2.7, 2.6)]).T      # the chest
Z2, A2, B2 = np.array([(1.6, 8.3, 6.7), (8, 8.0, 6.4), (18, 7.7, 6.1), (30, 7.1, 5.5), (37, 6.4, 4.8), (41.5, 5.9, 4.3)]).T                                                                              # the long robe


def arm(B, s, S, wrist, pole, aim, curl, up):
    """Upper arm and forearm keep their length; the elbow goes to the side of "pole"."""
    l1, l2 = 11.6, 10.4; d = wrist - S; D = min(np.linalg.norm(d), l1 + l2 - .05); d /= np.linalg.norm(d); k = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(l1 * l1 - k * k, 0)); p = pole - d * (pole @ d); p /= np.linalg.norm(p); E = S + d * k + p * h; wrist = S + d * D
    v = np.linspace(0, 1, 74); P = np.where(v[:, None] < .52, lerp(0, 1, v[:, None] / .52) * (E - S) + S, (v[:, None] - .52) / .48 * (wrist - E) + E); Q = np.pad(P, ((9, 9), (0, 0)), 'reflect', reflect_type='odd'); ker = np.hanning(19)[1:-1]; ker /= ker.sum(); P = xyz([np.convolve(Q[:, i], ker, 'same')[9:-9] for i in range(3)], 1)
    m = 40; t = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; bend = math.exp(-((D - 14) / 7) ** 2); r = np.interp(v, (0, .1, .3, .52, .75, .90, .95, 1), (2.9, 3.0, 2.6, 2.15, 2.15, 2.45, 2.85, 3.3))[:, None]
    fold = np.sin(w * 40 + 1.8 * np.sin(t + s) + s) * np.exp(-((w - .52) / .17) ** 2) * (.09 + .10 * bend) + np.sin(w * 26 + 2 * t + 2 * s) * .035 + np.sin(5 * t + 6 * w) * .03 * (w > .6) + .05 * np.sin(w * 60 + t) * np.exp(-((w - .84) / .08) ** 2)
    C = np.broadcast_to(GREEN, (74, m, 3)) * (1 + .38 * ((np.sin(9 * t + 3 * (np.round(w * 17) % 2)) > .45) & (np.abs(w * 17 - np.round(w * 17)) < .24)))[..., None]; C = np.where(((w > .915) | (w < .035))[..., None], BLUE, C); C = np.where(((w > .885) & (w < .915))[..., None], OCHRE * 1.6, C); B.tube(P, r * (1 + fold), worn(C, 40 + s), m)
    T = P[-1] - P[-4]; T /= np.linalg.norm(T); B.tube([P[-1] - T * 2.2, P[-1] + T * .5], (2.4, 2.1), WHITE * .7, 14); aim = aim / np.linalg.norm(aim); side = np.cross(aim, up); side /= np.linalg.norm(side); nrm = np.cross(side, aim); h = P[-1] - T * .3
    B.tube([h, h + aim * 1.3, h + aim * 2.6], (1.05, 1.45, 1.35), SKIN, 12, .62, nrm)
    for j in range(4):
        q = h + aim * 2.4 + side * (j - 1.5) * .68; a1 = aim * math.cos(curl) - nrm * math.sin(curl); a2 = aim * math.cos(2 * curl) - nrm * math.sin(2 * curl); l = (1.15, 1.4, 1.35, 1.05)[j]; B.tube([q, q + a1 * l, q + a1 * l + a2 * l], (.42, .40, .30), SKIN * (1.0 - .07 * (j % 2)), 8)
    q = h + aim * .8 - side * 1.2 * s; B.tube([q, q + aim * 1.1 - side * .7 * s - nrm * .3, q + aim * 2.3 - side * .7 * s - nrm * .7], (.5, .46, .32), SKIN * 1.05, 8)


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
    G = Body(); n, m = 90, 120; f, p = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, m, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); g = lambda x, z, a, b: np.exp(-((X - x) / a) ** 2 - ((Z - z) / b) ** 2) * (Y < 0); two = lambda x, z, a, b: g(x, z, a, b) + g(-x, z, a, b)
    jaw = 1 - .30 * np.clip(-Z - .1, 0, 1) ** 1.3; r = 1 + .26 * g(0, -.10, .13, .20) + .10 * g(0, .12, .10, .22) - .10 * two(.36, .13, .20, .13) + .07 * two(.38, .36, .28, .09) + .06 * two(.50, -.12, .22, .18) - .05 * two(.52, -.45, .16, .22) + .05 * g(0, -.47, .24, .05) + .05 * g(0, -.60, .20, .06) + .10 * g(0, -.85, .25, .14)
    P = xyz([X * 3.35 * jaw * r, Y * 3.95 * (1 - .12 * np.clip(-Z, 0, 1)) * r, Z * 4.75], -1); C = np.broadcast_to(SKIN, P.shape) * (1 + .22 * two(.5, -.1, .25, .2) + .18 * g(0, -.05, .14, .2) - .30 * two(.36, .13, .20, .12) - .22 * two(.30, -.33, .07, .16))[..., None]; front = Y < -.2
    eye = front & (np.abs(np.abs(X) - .37) < .20) & (np.abs(Z - .12) < (.035 if blink else .075)); C = np.where(eye[..., None], HAIR if blink else WHITE * .75, C); C = np.where((eye & (np.abs(np.abs(X) - .36) < .10))[..., None], HAIR, C); C = np.where((front & (np.abs(np.abs(X) - .38) < .27) & (np.abs(Z - .335 - .10 * (np.abs(X) - .3)) < .050))[..., None], HAIR * 1.5, C)
    C = np.where((front & (np.abs(X) < .23) & (np.abs(Z + .52) < .055))[..., None], np.array((.26, .075, .055)), C); C = C * (1 - .22 * (front & (Z < -.62) & (np.abs(X) < .6)))[..., None]; G.grid(P, C)
    for s in (-1, 1): G.ball((s * 3.3, .5, -.2), (.55, 1.0, 1.35), SKIN * .95, 10); G.tube([(s * 3.1, -1.3, 2.0), (s * 3.25, -1.2, -.6), (s * 3.05, -.9, -3.0)], (.62, .55, .15), HAIR, 8, .7)
    f = f[:, :]; k = 1 + .035 * np.sin(22 * p); G.grid(xyz([X * 3.85 * k, 1.3 + Y * 3.45 * k, .7 + Z * 4.7], -1), HAIR * (1.0 + .9 * (np.sin(22 * p) > .6))[..., None])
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


def main():
    setup(W, H, SAMPLES); w, h = W * DENSITY, H * DENSITY; SC.render.resolution_x, SC.render.resolution_y = w * SS, h * SS
    for o in SC.objects:
        if o.type == 'LIGHT': key = o.data.energy > 1; o.rotation_euler = Vector((-.62, -.50, 1.22) if key else (1, -1, .8)).to_track_quat('Z', 'Y').to_euler(); o.data.angle = math.radians(4 if key else 50); o.data.energy = 4.6 if key else .55
    bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.is_shadow_catcher = True; mat = material('cloth', .78, .3); raw = []; tmp = f'{RID}-tmp-{"-".join(argv[2:]).replace(",", "_")[:40]}'
    for f in pick(3, FRAMES):
        B = person(f); me = bpy.data.meshes.new('p'); V, F, C = np.concatenate(B.V), np.concatenate(B.F), np.concatenate(B.C); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4)); c[:, :3] = np.clip(C, 0, 1); at.data.foreach_set('color', c.ravel()); me.materials.append(mat)
        o = bpy.data.objects.new('p', me); SC.collection.objects.link(o); o.location = (FOOT[0] + .5, -2 * (FOOT[1] - 1.2), 0); o.scale = (1, 1, .96); GROUPS.clear(); GROUPS['all'] = [o]
        for d in pick(2, DIRS):                                   # 0 looks at the viewer, then clockwise from above
            o.rotation_euler = (0, 0, -d * TAU / DIRS); a = shot(tmp, w, h, sharp=.55, grain=0); dark = (a[..., :3].max(-1) < 7) & (a[..., 3] < 235); a[..., 3] = np.where(dark, np.clip(a[..., 3] - 40, 0, 255), a[..., 3]); raw.append(a[a[..., 3] > 235][:, :3]); a[..., :3] = np.clip(255 * (np.clip(a[..., :3], 0, 255) / 255) ** GAMMA * GAIN, 0, 255); save(RID, d * FRAMES + f, a, w, h)
            for i in list(bpy.data.images): bpy.data.images.remove(i)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    raw = np.concatenate(raw); print('TONE raw mean', raw.mean(0).round(1), 'contrast', round(float(raw.std() / raw.mean()), 2))


OUT[0].mkdir(parents=True, exist_ok=True)
main()
