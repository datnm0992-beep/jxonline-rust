"""Lễ Quan (礼官), the old official in the brick yard, as an own model. No pixel of the original art is used. From the original
files come only the size, the place of the feet, the number of frames and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P li-guan.py -- OUT_FOLDER st|pst [samples] [frames of one direction, for example 0,8] 
It writes OUT_FOLDER/li-guan-<action>/frame_*.png, the input of "art png"."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
import build3d
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], ACT, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 32
ONLY = [int(x) for x in argv[3].split(',')] if len(argv) > 3 else None
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib')
RID = f'li-guan-{ACT}'
GREEN, PALE, NAVY, GOLD, CREAM, SKIN, BLACK, HAIR, WHITE = (.150, .250, .140), (.225, .280, .210), (.030, .036, .076), (.34, .20, .085), (.55, .46, .25), (.62, .36, .23), (.012, .013, .024), (.075, .070, .066), (.50, .49, .44)


def cloth():
    m = bpy.data.materials.new('cloth'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .85
    c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'; ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 3.5; L.new(c.outputs[0], ao.inputs['Color']); L.new(ao.outputs['Color'], b.inputs['Base Color']); return m


class Body:
    """x is the left hand side of the person, y is behind the person, z is up. The person looks to -y, at the viewer."""
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def add(s, V, F, C): V = np.asarray(V, float).reshape(-1, 3); s.V.append(V); s.F += [tuple(int(i) + s.n for i in f) for f in F]; s.C.append(np.broadcast_to(np.asarray(C, float), V.shape)); s.n += len(V)
    def grid(s, P, C, closed):
        a, b = P.shape[:2]; k = b if closed else b - 1; s.add(P, [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(k)], C.reshape(-1, 3))
    def ball(s, c, r, col, n=12): f, t = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, 2 * n, endpoint=False), indexing='ij'); P = np.stack([np.sin(f) * np.cos(t), np.sin(f) * np.sin(t), np.cos(f)], -1) * r + np.array(c); s.grid(P, np.broadcast_to(np.array(col, float), P.shape), True)
    def tube(s, P, r, col, m=12, flat=None):
        P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; ref = np.array([0, 1., 0]) if abs(T[:, 1]).mean() < .8 else np.array([1., 0, 0]); U = np.cross(T, ref); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(U, T); t = np.linspace(0, TAU, m, endpoint=False); r = np.broadcast_to(r, n)
        Q = P[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * U[:, None] + (flat or 1) * np.sin(t)[None, :, None] * W[:, None]); col = np.asarray(col, float); C = np.broadcast_to(col if col.ndim == 1 else col[:, None], Q.shape); s.grid(Q, C, True); s.add(Q[[0, -1]].reshape(-1, 3), [tuple(range(m))[::-1], tuple(range(m, 2 * m))], C[[0, -1]].reshape(-1, 3))


def speck(shape, seed, k): return 1 + np.random.default_rng(seed).normal(0, k, shape)[..., None]


def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def person(t, hand):
    """t: 0 to 1, one slow breath. hand: 0 the arm hangs, 1 the right hand is at the beard."""
    B = Body(); br = .5 - .5 * math.cos(TAU * t); sway = math.sin(TAU * t); ph = np.linspace(0, TAU, 96, endpoint=False); X, Y = np.cos(ph), np.sin(ph); up = .45 * br; front = np.clip(-Y, 0, 1)
    ring = lambda z, a, b, f, k, s0, cy=0: np.stack([a * X * (1 + f * np.cos(k * ph + s0)), cy + b * Y * (1 + f * np.cos(k * ph + s0)), np.full(96, z)], -1)
    # the long pale robe with folds
    z = np.linspace(1.2, 35, 24); P, C = [], []
    for i, h in enumerate(z):
        u = 1 - h / 35; P.append(ring(h, 5.9 + 2.5 * u ** 1.3, 4.5 + 2.3 * u ** 1.2, .015 + .060 * u, 7, .4 + .16 * sway * u, 0) * (1 + .030 * u * np.cos(17 * ph + 2)[:, None] * (1, 1, 0)) + (.22 * sway * u, 0, 0)); C.append(np.outer(1 + .16 * np.cos(7 * ph + .4) * u + .10 * np.cos(17 * ph + 2) * u, PALE) * (.72 if h < 3 else 1) * (1 if h > 5.4 or h < 3 else .80))
    B.grid(np.array(P), np.array(C) * speck((24, 96), 1, .06), True)
    for s in (-1, 1): B.ball((s * 2.9, -3.6, 1.2), (2.3, 4.6, 1.6), (.050, .034, .026)); B.ball((s * 2.9, -3.4, .4), (2.5, 4.9, .7), (.34, .28, .19))
    # the dark blue apron: it hangs lower in the middle, a pale brown band is its edge
    n = 20; P, C = np.zeros((n, 96, 3)), np.zeros((n, 96, 3))
    low = 11.5 + 9.5 * np.abs(X) ** 1.5 - 1.5 * front                          # the hem
    for i in range(n):
        v = i / (n - 1); h = 35.6 + (low - 35.6) * v; fold = np.sin(v * 17 - 7.0 * np.abs(X) ** 1.4); sag = .55 * fold * (.25 + v) * front; u = 1 - h / 35; a = 6.5 + 2.5 * np.clip(u, 0, 1) ** 1.2 + sag; b = 5.1 + 2.4 * np.clip(u, 0, 1) ** 1.2 + sag; f = 1 + (.012 + .035 * v) * np.cos(9 * ph + 1.1 + .16 * sway)
        P[i] = np.stack([a * X * f + .20 * sway * v, b * Y * f, h], -1); C[i] = np.array(GOLD) * .72 if v > .93 else np.array(NAVY) * (1.6 if .80 < v < .86 else 1.0) * (1.05 + .55 * fold * front + .18 * np.cos(9 * ph + 1.1) * v)[:, None]
        C[i][np.abs(np.abs(X) - .93) < .035] = np.array(GOLD) * .55
    B.grid(P, C * speck((n, 96), 2, .10), True)
    # the body in green brocade: a pattern of small flowers
    zs = np.array([34.5, 37, 40, 43, 45.6, 47.4, 48.8, 49.8, 50.6]) ; aa = np.array([6.3, 6.5, 7.2, 8.2, 8.9, 8.6, 6.6, 4.3, 3.0]); bb = np.array([4.9, 5.0, 5.4, 5.7, 5.4, 4.9, 4.0, 3.2, 2.7]); hs = np.linspace(34.5, 50.6, 46); P, C = [], []
    for h in hs:
        a, b = np.interp(h, zs, aa) + .22 * br, np.interp(h, zs, bb) + .30 * br; P.append(ring(h + up * (h - 34) / 16, a, b, .012, 7, h * .25)); q = (np.sin(ph * 13 + (h // 2.4 % 2) * 1.6) > .55) & (abs(h % 2.4 - 1.2) < .62); C.append(np.where(q[:, None], np.array(GREEN) * 1.55, np.array(GREEN)))
        xx, ff = P[-1][:, 0], Y < -.1; k = h - 40.2; band = lambda sg: np.abs(xx * sg - (k * .42)) < 1.0      # the crossed collar
        C[-1][ff & (h > 40) & (np.abs(xx) < k * .42 - .4)] = WHITE; C[-1][ff & (h > 39.6) & band(-1)] = np.array(NAVY) * 1.6; C[-1][ff & (h > 36.5) & (np.abs(xx - (h - 41.0) * .50) < 1.15)] = np.array(NAVY) * 1.6
    B.grid(np.array(P), np.array(C) * speck((46, 96), 3, .08), True)
    P = [ring(h, 6.9 + d, 5.4 + d, 0, 1, 0) for h, d in ((33.8, -.3), (34.0, .35), (36.6, .35), (36.8, -.3))]; B.grid(np.array(P), np.broadcast_to(np.array(CREAM), (4, 96, 3)) * speck((4, 96), 4, .10), True)
    B.ball((0, -6.0, 35.3), (1.5, .7, 1.5), (.20, .34, .24)); B.tube([(1.9 + .25 * sway * v, -6.2 - .9 * v, 34.6 - 12 * v) for v in np.linspace(0, 1, 6)], [.45, .4, .4, .55, .9, 1.0], CREAM, 6); B.ball((1.9, -6.7, 29.8), (1.05, .5, 1.3), (.20, .40, .28))
    # the arms: wide sleeves with a blue edge
    hold = np.array([-1.2, -7.6, 49.0 + .8 * math.sin(3 * math.pi * hand) * hand])
    for s in (-1, 1):
        sh = np.array([s * 7.9, .2, 46.4 + up]); k = hand if s < 0 else 0; down = np.array([s * 10.2 + s * .15 * sway, -1.8, 27.6 + .3 * br]); wrist = down * (1 - k) + (hold + (-2.0, -.1, -2.6)) * k + np.array([-2.5, -2.8, 0]) * math.sin(math.pi * k); el = np.array([s * 10.6, .9, 37.2 + .3 * br]) * (1 - k) + np.array([-12.4, -3.0, 39.0]) * k
        v = np.linspace(0, 1, 22)[:, None]; P = (1 - v) ** 2 * sh + 2 * v * (1 - v) * (2 * el - (sh + wrist) / 2) + v * v * wrist; v = v[:, 0]; r = np.interp(v, (0, .15, .5, .85, 1), (2.6, 2.7, 2.4, 3.0, 3.5)) * (1 + .060 * np.sin(v * 26 + s)); c = np.array([np.array(NAVY) * 2.0 if x > .90 else np.array(GREEN) * (1.12 + .22 * math.sin(x * 26 + s)) for x in v]); B.tube(P, r, c, 18)
        T = P[-1] - P[-3]; T /= np.linalg.norm(T); drop = np.array([0, 0, -1.]) * 4.6 * k; B.tube([P[-5] + drop * .35, P[-1] + drop * .55], (2.5, 3.0), np.array(GREEN) * .8, 12) if k > .3 else None
        B.tube([P[-1] - T * .5, P[-1] + T * 1.2], (1.35, 1.2), WHITE, 10); B.ball(P[-1] + T * 2.3, (1.35, 1.35, 1.75), SKIN, 8)
        for j in range(3): B.ball(P[-1] + T * 3.6 + np.array([(j - 1) * .75, -.2, 0]), (.5, .6, 1.0), SKIN, 6)
    # the head: a lined face, a long beard, a black official's hat with two ribbons
    nod = .35 * br + .5 * hand; H = np.array([0, -.9 - nod * .5, 55.6 + up - nod * .3]); B.tube([(0, .3, 49.5), (0, -.2, 53)], (2.2, 2.0), SKIN, 12); B.ball(H, (3.65, 4.1, 4.9), SKIN, 16); B.ball(H + (0, -4.1, -.5), (.75, 1.0, 1.25), np.array(SKIN) * 1.12, 8); B.ball(H + (0, -2.4, -3.0), (2.4, 1.9, 1.7), np.array(SKIN) * .92, 10)
    for s in (-1, 1):
        B.ball(H + (s * 1.55, -3.65, .75), (.72, .4, .34), (.02, .016, .014), 6); B.tube([H + (s * .7, -4.0, 1.55), H + (s * 1.6, -3.9, 1.95), H + (s * 2.7, -3.1, 1.35)], (.34, .42, .25), np.array(HAIR) * 1.4, 6); B.ball(H + (s * 3.65, .1, -.3), (.6, 1.0, 1.4), SKIN, 8); B.ball(H + (s * 2.0, -2.9, -.9), (1.0, .9, .8), np.array(SKIN) * 1.10, 8)
        B.tube([H + (s * .5, -4.2, -1.9), H + (s * 1.7, -3.9, -2.7), H + (s * 2.2, -3.6, -5.0 - .1 * sway)], (.5, .45, .12), HAIR, 6); B.tube([H + (s * 3.3, -1.0, -.6), H + (s * 3.0, -1.9, -3.2), H + (s * 1.9, -2.8, -5.0)], (.55, .8, .5), HAIR, 7)
    v = np.linspace(0, 1, 10); B.tube([H + (.25 * sway * x, -3.5 - 1.6 * x + 1.0 * x * x, -4.0 - 8.6 * x) for x in v], np.interp(v, (0, .25, .7, 1), (1.5, 1.75, 1.0, .18)), HAIR, 10, .6)
    B.ball(H + (0, 1.2, .9), (3.95, 3.7, 4.6), (.016, .014, .014), 12)
    P = [np.stack([(4.25 + d) * X, .35 + (4.55 + d) * Y, np.full(96, h) + .55 * Y], -1) + H * (1, 1, 1) for h, d in ((2.0, -.2), (2.1, .15), (4.3, .1), (4.5, -.1))]; B.grid(np.array(P), np.broadcast_to(np.array(NAVY) * .8, (4, 96, 3)), True)
    P = [np.stack([a * np.sign(X) * np.abs(X) ** .7, cy + b * np.sign(Y) * np.abs(Y) ** .7, np.full(96, h)], -1) + H for h, a, b, cy in ((4.2, 3.9, 4.1, .4), (5.4, 3.7, 3.4, .9), (5.5, 3.7, 2.3, 1.9), (7.4, 4.1, 2.0, 2.4), (7.9, 3.6, 1.6, 2.4), (8.0, .1, .1, 2.4))]; B.grid(np.array(P), np.broadcast_to(np.array(NAVY) * .62, (6, 96, 3)), True); B.ball(H + (0, -4.2, 3.4), (.9, .5, .9), (.30, .42, .30), 8)
    for s in (-1, 1): B.tube([H + (s * (1.2 + 1.3 * x) + .3 * sway * x, 4.4 + 1.4 * math.sin(2.2 * x), 3.6 - 10.5 * x) for x in np.linspace(0, 1, 9)], np.linspace(.9, 1.15, 9), np.array(NAVY) * .7, 8, .35)
    return B


def main():
    src = A['load'](A['original'](A['res'](RID))); (W, H), dirs = src['size'], src['dirs']; per = src['n'] // dirs; foot = np.array(src['ref'], float); setup(W, H, SAMPLES)
    for o in SC.objects:
        if o.type == 'LIGHT': key = o.data.energy > 1; o.rotation_euler = Vector((-.56, -.42, 1.0) if key else (1, -1, .8)).to_track_quat('Z', 'Y').to_euler(); o.data.angle = math.radians(6 if key else 50); o.data.energy = 3.1 if key else .95
    bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.is_shadow_catcher = True; MAT['cloth'] = cloth(); ims = {}
    for f in ONLY or range(per):
        hand = 0. if ACT == 'st' else float(smooth(f / (per * .30)) * smooth((per - f) / (per * .30))); B = person(f / per, hand); me = bpy.data.meshes.new('p'); V = np.concatenate(B.V) * (.92, .95, 1.10); me.from_pydata(V.tolist(), [], B.F); me.polygons.foreach_set('use_smooth', [True] * len(B.F)); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4)); c[:, :3] = np.concatenate(B.C); at.data.foreach_set('color', c.ravel()); me.materials.append(MAT['cloth'])
        o = bpy.data.objects.new('p', me); SC.collection.objects.link(o); o.location = (foot[0] + .5, -2 * (foot[1] + 1.5), 0); GROUPS.clear(); GROUPS['all'] = [o]
        for d in range(dirs):                                   # 0 looks at the viewer, then clockwise from above
            o.rotation_euler = (0, 0, -d * TAU / dirs); a = shot(f'{RID}-tmp', W, H, sharp=.75, grain=.02); dark = a[..., :3].max(-1) < 7; soft = np.where(dark, np.clip(a[..., 3] - 40, 0, 255) * 1.0, a[..., 3]); xx = np.arange(W)[None] + .5; soft = np.where(dark, soft * np.clip((W - xx) / 5, 0, 1), soft); a[..., 3] = soft; ims[d * per + f] = a
            for i in list(bpy.data.images): bpy.data.images.remove(i)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    old = np.concatenate([[p for p in src['frame'](i)[4] if p and p[3] > 200] for i in range(0, src['n'], 7)]).astype(float)[:, :3]; new = np.concatenate([a[(a[..., 3] > 200)][:, :3] for a in ims.values()]); gam = np.clip((old.std() / old.mean()) / (new.std() / new.mean()), .75, 1.35); adj = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam; k = old.mean(0) / adj(new).mean(0)
    print('TONE', RID, 'old', old.mean(0).round(), 'raw', new.mean(0).round(), 'gamma', round(float(gam), 2), 'gain', k.round(2))
    for i, a in ims.items(): a[..., :3] = np.clip(adj(a[..., :3]) * k, 0, 255); save(RID, i, a, W, H)


OUT[0].mkdir(parents=True, exist_ok=True)
main()
