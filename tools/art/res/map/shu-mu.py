"""Old trees for the towns, as own models. No pixel of the original art is used. From the original file come only numbers:
the place of the trunk, the size of the crown and the mean colour.
  blender -b --factory-startup --python-exit-code 1 -P shu-mu.py -- OUT_FOLDER RESOURCE_ID [samples] [frames, for example 0,1]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
import build3d
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 40
ONLY = [int(x) for x in argv[3].split(',')] if len(argv) > 3 else None
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib')

# leaf colours, leaf length and width, clusters, flatness of a cluster, trunk size, share of open space, extras
KIND = {
    'xiao-ye-guo-shu': dict(leaf=((.105, .165, .022), (.060, .115, .018), (.16, .19, .035)), size=(4.6, 2.5), n=20, flat=.62, trunk=1.0, dens=.30, light=1.9),
    'ju-zi-shu': dict(leaf=((.045, .095, .030), (.030, .070, .026), (.07, .12, .03)), size=(4.8, 2.3), n=24, flat=.60, trunk=.9, dens=.32, light=1.9, fruit=((.55, .17, .02), 34, 1.9)),
    'xiang-shu': dict(leaf=((.085, .140, .020), (.050, .095, .016), (.13, .16, .03)), size=(5.4, 3.2), n=34, flat=.58, trunk=1.0, dens=.34, light=2.2),
    'fu-rong-shu': dict(leaf=((.035, .110, .028), (.022, .075, .022), (.06, .14, .035)), size=(6.6, 4.2), n=26, flat=.52, trunk=.9, dens=.31, light=1.9, fruit=((.55, .30, .32), 16, 2.2)),
    'pu-ti-shu': dict(leaf=((.050, .115, .030), (.030, .078, .024), (.09, .15, .04)), size=(5.6, 3.8), n=32, flat=.50, trunk=1.1, dens=.30, light=2.7, shade=0),
    'feng-shu': dict(leaf=((.36, .062, .016), (.24, .040, .014), (.46, .12, .025)), size=(5.2, 3.4), n=24, flat=.24, trunk=.95, dens=.30, light=.95),
    'shan-shu': dict(leaf=((.030, .052, .030), (.020, .038, .024), (.05, .07, .035)), size=(6.5, .9), trunk=1.0, dens=1, light=1.6),
}
K = KIND[next(k for k in KIND if k in RID)]


def leaf_material():
    m = bpy.data.materials.new('leaf'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    c, d, t, x, o = (N.new('ShaderNode' + k) for k in ('VertexColor', 'BsdfDiffuse', 'BsdfTranslucent', 'MixShader', 'OutputMaterial')); c.layer_name = 'c'; x.inputs[0].default_value = .30
    L.new(c.outputs[0], d.inputs[0]); L.new(c.outputs[0], t.inputs[0]); L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m


MAT['leaf'] = leaf_material(); MAT['bark'] = material('bark', 1, .4, .5, 1, moss=.4, dirt=.5, streak=.3)
BARK = (.105, .082, .058)


def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def leaves(g, P, out, size, cols, droop=.35):
    """One folded blade at each point of P. out is the direction away from the cluster."""
    n = len(P); R = build3d.RNG; nn = unit(out * .7 + np.array([0, 0, .55]) + R.normal(0, .5, (n, 3))); d = unit(np.cross(nn, R.normal(0, 1, (n, 3))) + out * .5 - np.array([0, 0, droop])); s = unit(np.cross(nn, d)); k = R.uniform(.65, 1.25, (n, 1))
    l, w = size[0] * k, size[1] * k / 2; V = np.stack([P, P + d * l * .45 + s * w + nn * .35, P + d * l, P + d * l * .45 - s * w + nn * .35], 1).reshape(-1, 3)
    i = np.arange(n) * 4; F = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]).tolist(); g.add('leaf', V, F, np.repeat(cols, 4, 0), False, True)


def limb(g, p, q, r0, r1, bend=.12, n=9, rough=.10):
    """A crooked branch in true space."""
    R = build3d.RNG; p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = np.linspace(0, 1, n)[:, None]; m = (p + q) / 2 + R.normal(0, bend * L, 3) * (1, 1, .5); P = (1 - t) ** 2 * p + 2 * t * (1 - t) * m + t * t * q
    P[1:-1] += R.normal(0, .02 * L, (n - 2, 3)); T = unit(np.gradient(P, axis=0)); ref = np.array([.31, .83, .46]); a = unit(np.cross(T, ref)); b = np.cross(a, T); w = np.linspace(0, TAU, 8, endpoint=False); r = (r0 + (r1 - r0) * t[:, 0] ** .8) * (1 + R.uniform(-rough, rough, n))
    V = P[:, None] + r[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None]); F = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n - 1) for j in range(8)]
    g.add('bark', V, F, BARK, True, True); return P


def roots(g, base, r):
    for k in range(5): w = k * TAU / 5 + build3d.RNG.uniform(-.4, .4); d = np.array([math.cos(w), math.sin(w), 0]); limb(g, base + d * r * .3 + (0, 0, r * 1.7), base + d * r * build3d.RNG.uniform(1.2, 1.9) - (0, 0, .8), r * .5, r * .2, .06, 6)


def broad(g, base, cx, half, top):
    """base: foot of the trunk. cx, half: middle and half width of the crown. top: screen height above the foot."""
    R = build3d.RNG; H = top / .866; rz = H * (.30 if K['flat'] < .5 else .36); e = math.sqrt((half * .5) ** 2 + (rz * .866) ** 2); cz = (top - e) / .866; c = base + (cx, 0, cz); r = H * .024 * K['trunk'] + 1
    C = []                                                # the clusters keep a distance, so the crown has holes
    for d in np.linspace(1, .45, 40):
        while len(C) < K['n']:
            for _ in range(25):
                p = unit(R.normal(0, 1, 3)) * R.uniform(.22, 1) ** .5
                if all(np.linalg.norm(p - q) > d * .72 for q in C): C.append(p); break
            else: break
    fork = base + (cx * .35, 0, max(cz - rz * .75, H * .22)); trunk = limb(g, base, fork, r * 1.25, r * .95, .05); limb(g, fork, c + (0, 0, rz * .55), r * .9, r * .25, .08); roots(g, base, r * 1.2)
    total = K['dens'] * 4 * half * e; P, D, Q = [], [], []
    for p in C:
        s = R.uniform(.17, .31); q = c + p * (half * (1 - s * .8), half * (1 - s * .8), rz * (1 - s * .8)); rr = np.array([half * s * R.uniform(.85, 1.3), half * s * R.uniform(.85, 1.3), half * s * K['flat']]) * 1.12
        st = fork + (c + (0, 0, rz * .4) - fork) * np.clip((q[2] - fork[2]) / (rz * 2.2), 0, .75); B = limb(g, st, q, r * .42, r * .12, .13)
        for _ in range(5): limb(g, B[R.integers(4, 8)], q + unit(R.normal(0, 1, 3)) * rr * .85, r * .13, .3, .1, 6)
        n = int(total / K['n'] * (s / .24) ** 2); v = unit(R.normal(0, 1, (n, 3)) * (1, 1, 1)); v[:, 2] = np.where(v[:, 2] < -.35, -v[:, 2], v[:, 2]); rad = R.uniform(.25, 1, (n, 1)) ** .45; lump = 1 + .32 * np.sin(v[:, :1] * 5 + s * 40) * np.cos(v[:, 1:2] * 5)
        P.append(q + v * rad * rr * lump); D.append(v); tone = R.uniform(.72, 1.28); mixc = np.array(K['leaf'])[R.choice(3, n, p=(.55, .27, .18))]; Q.append(mixc * tone * R.uniform(.7, 1.3, (n, 1)) * (.45 + .55 * rad) * (.72 + .40 * v[:, 2:]) * K['light'])
    P, D, Q = map(np.concatenate, (P, D, Q)); leaves(g, P, D, K['size'], Q)
    if 'fruit' in K:
        col, n, rr = K['fruit']
        for i in R.choice(len(P), n, False):
            p = P[i] + D[i] * 2.5; t = np.linspace(0, TAU, 8, endpoint=False); V = [p + rr * np.array([math.sin(f) * math.cos(w), math.sin(f) * math.sin(w), math.cos(f)]) for f in np.linspace(.05, math.pi - .05, 6) for w in t]
            g.add('leaf', V, [(a * 8 + j, a * 8 + (j + 1) % 8, (a + 1) * 8 + (j + 1) % 8, (a + 1) * 8 + j) for a in range(5) for j in range(8)], np.array(col) * R.uniform(.6, 1.1), True, True)


def fir(g, base, cx, half, top):
    R = build3d.RNG; H = top / .866; r = H * .019 + 1; limb(g, base, base + (cx * .3, 0, H * .99), r * 1.2, .5, .012, 14); roots(g, base, r * 1.2); z = H * .13; P, D, Q = [], [], []
    while z < H * .985:
        f = 1 - (z - H * .10) / (H * .90); L = half * (f ** .85) * R.uniform(.80, 1.08) + 3
        for k in range(R.integers(6, 9)):
            if R.random() < .10: continue                    # lost branches
            w = R.uniform(0, TAU); l = L * R.uniform(.72, 1.08); d = np.array([math.cos(w), math.sin(w), 0]); a = base + (0, 0, z); q = a + d * l - (0, 0, l * R.uniform(.22, .42)); B = limb(g, a, q, .5 + r * .16 * f, .3, .04, 7)
            n = int(l * 9); u = R.uniform(.12, 1, n); s = np.array([-d[1], d[0], 0]); sp = R.uniform(-1, 1, n) * (1.08 - u) * l * .34; p = a + (q - a) * u[:, None] + s * sp[:, None] - np.array([0, 0, 1]) * (np.abs(sp) * .35 + R.uniform(0, 2.5, n))[:, None]
            P.append(p); D.append(unit(s * np.sign(sp)[:, None] + d * .9)); Q.append(np.array(K['leaf'])[R.choice(3, n, p=(.5, .35, .15))] * R.uniform(.65, 1.4, (n, 1)) * R.uniform(.8, 1.2) * K['light'])
        z += H * .030 + 1.2 * f
    P, D, Q = map(np.concatenate, (P, D, Q)); leaves(g, P, D, K['size'], Q, .5)


def main():
    src = A['load'](A['original'](A['res'](RID))); W, H = src['size']; cx0, cy0 = src['ref']; setup(W, H, SAMPLES)
    sun = [o for o in SC.objects if o.type == 'LIGHT'][0]; sun.data.angle = math.radians(9); sun.rotation_euler = Vector((-1, -.55, 2.5)).to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=6000); ground = bpy.context.object; ground.is_shadow_catcher = True; ims, want, got = {}, [], []
    for f in range(src['n']):
        w, h, ox, oy, px = src['frame'](f); ox += cx0; oy += cy0; im = np.array([p or (0, 0, 0, 0) for p in px], float).reshape(h, w, 4); solid = im[..., 3] > 200; want.append(im[solid][:, :3])
        if ONLY and f not in ONLY: continue
        ys, xs = np.nonzero(solid); y1 = np.percentile(ys, 99.9); foot = xs[ys > y1 - 5].mean(); l, r = np.percentile(xs, (1, 99)); t = np.percentile(ys, .7)
        build3d.RNG = np.random.default_rng([f, *RID.encode()]); ORG[:] = [0, 0]; GROUPS.clear(); g = Batch('all')
        base = np.array([ox + foot, -2 * (oy + y1 - 2), 0.]); (fir if 'shan-shu' in RID else broad)(g, base, (l + r) / 2 - foot, (r - l) / 2, y1 - t); g.out()
        a = shot(f'{RID}-{f}', W, H, sharp=.6, grain=.03); yy, xx = np.mgrid[0:H, 0:W] + .5; edge = np.minimum.reduce([(W - xx) / 40, (yy - oy) / 10, (H - yy) / 14, (xx - ox) / 14])
        dark = a[..., :3].max(-1) < 8; a[..., 3] = np.where(dark, np.clip(a[..., 3] - 34, 0, 255) * np.clip(edge, 0, 1) * K.get('shade', .62), a[..., 3]); a[:oy] = 0; a[:, :ox] = 0; ims[f] = a; got.append(a[(a[..., 3] > 200) & ~dark][:, :3])
        for o in [o for o in SC.objects if o.type == 'MESH' and o is not ground]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    want, got = np.concatenate(want), np.concatenate(got); lw, lg = want.mean(0), got.mean(0); gam = np.clip((want.std() / want.mean()) / (got.std() / got.mean()), .75, 1.35)   # the same mean colour and a similar contrast
    adj = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam
    k = lw / adj(got).mean(0); print('TONE', RID, 'old', lw.round(), 'raw', lg.round(), 'gamma', round(float(gam), 2), 'gain', k.round(2))
    for f, a in ims.items(): a[..., :3] = np.clip(adj(a[..., :3]) * k, 0, 255); save(RID, f, a, W, H)


main()
