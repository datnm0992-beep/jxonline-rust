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

# leaf: shape and length in pixels. cover: how many leaves lie over each other. lead: how far the trunk goes up in the crown. cell: how coarse the outline of the crown is read.
KIND = {
    'xiao-ye-guo-shu': dict(leaf='lobed', size=5.0, cover=2.4, lead=.36, cell=2),
    'ju-zi-shu': dict(leaf='oval', size=5.6, cover=2.2, lead=.42, cell=2, fruit='orange'),
    'xiang-shu': dict(leaf='lobed', size=7.8, cover=2.9, lead=.96, cell=4),
    'fu-rong-shu': dict(leaf='maple', size=11.0, cover=3.1, lead=.80, cell=4, fruit='flower'),
    'pu-ti-shu': dict(leaf='oval', size=8.0, cover=2.0, lead=.60, cell=4),
    'feng-shu': dict(leaf='maple', size=7.5, cover=3.2, lead=.70, cell=4, red=True),
    'shan-shu': dict(leaf=((.030, .052, .030), (.020, .038, .024), (.05, .07, .035)), size=(6.5, .9), trunk=1.0, light=1.6),
}
# half outlines of the leaves: (along the leaf, to the side), the leaf stalk is at 0,0
SHAPE = {
    'oval': ((0, 0), (.25, .20), (.55, .25), (.85, .13), (1, 0)),
    'lobed': ((0, 0), (.12, .08), (.10, .44), (.34, .13), (.44, .56), (.60, .13), (.84, .36), (.80, .10), (1, 0)),
    'maple': ((0, 0), (-.08, .32), (.14, .15), (.22, .64), (.38, .18), (.74, .48), (.62, .11), (1, 0)),
}
K = KIND[next(k for k in KIND if k in RID)]


def leaf_material():
    m = bpy.data.materials.new('leaf'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    c, d, t, x, o = (N.new('ShaderNode' + k) for k in ('VertexColor', 'BsdfDiffuse', 'BsdfTranslucent', 'MixShader', 'OutputMaterial')); c.layer_name = 'c'; x.inputs[0].default_value = .30
    L.new(c.outputs[0], d.inputs[0]); L.new(c.outputs[0], t.inputs[0]); L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m


MAT['leaf'] = leaf_material(); MAT['bark'] = material('bark', 1, .4, .5, 1, moss=.4, dirt=.5, streak=.3)
BARK = (.066, .046, .028)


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


def blades(g, P, nn, d, size, cols):
    """Leaves with a real outline: lobed, pointed or oval, with a light rib in the middle and a small fold."""
    H = np.array(SHAPE[K['leaf']]); H = np.concatenate([H, (H[1:-1] * (1, -1))[::-1]]); m = len(H); n = len(P); s = unit(np.cross(nn, d)); d = np.cross(s, nn); k = (size * build3d.RNG.uniform(.70, 1.20, n))[:, None, None]
    V = P[:, None] + k * (H[None, :, :1] * d[:, None] + H[None, :, 1:] * s[:, None] - .60 * np.abs(H[None, :, 1:]) * nn[:, None]); mid = P[:, None] + k * .42 * d[:, None] + .3 * nn[:, None]; V = np.concatenate([mid, V], 1).reshape(-1, 3)
    i = (np.arange(n) * (m + 1))[:, None]; a = np.arange(m)[None]; F = np.stack([np.broadcast_to(i, (n, m)), i + 1 + a, i + 1 + (a + 1) % m], -1).reshape(-1, 3).tolist(); C = np.repeat(cols[:, None], m + 1, 1); C[:, 0] *= 1.30; C[:, 1:] *= build3d.RNG.uniform(.50, 1.30, (n, m, 1)); g.add('leaf', V, F, C.reshape(-1, 3), False, True)


def blur(a, r):
    ker = np.hanning(2 * r + 3)[1:-1]; ker /= ker.sum(); a = np.apply_along_axis(np.convolve, 0, np.pad(a, r), ker, 'same'); return np.apply_along_axis(np.convolve, 1, a, ker, 'same')[r:-r, r:-r]


def grown(g, im, solid, foot, y1, base):
    """A tree that grows into the outline of the crown of the original frame. From the picture come only numbers: where the crown is (blurred), the width of the trunk and four colours."""
    R = build3d.RNG; c = im[..., :3]; green = solid & ((c[..., 0] > c[..., 1] + 25) if K.get('red') else (c[..., 1] > c[..., 0] + 6)); room = blur(green.astype(float), K['cell'])
    ys, xs = np.nonzero(room > .30); lum = c[green].mean(1); q = np.percentile(lum, (0, 30, 60, 85, 100)); pal = np.array([c[green][(lum >= a) & (lum <= b)].mean(0) for a, b in zip(q, q[1:])]); pal[0] *= .72; pal[3] *= 1.12; pal = np.clip(pal.mean(1, keepdims=True) + 1.05 * (pal - pal.mean(1, keepdims=True)), 2, 250); pal = (pal / 255) ** 2.2 * 1.5
    top, low = np.percentile(ys, .5), np.percentile(ys, 99); rows = [np.count_nonzero(solid[y] & ~green[y]) for y in range(int(y1) - 26, int(y1) - 9)]; r = float(np.clip(np.median(rows) / 2, 2.5, 9)); half = np.ones(len(room))
    for y in range(int(top), int(low) + 1): x = xs[np.abs(ys - y) < 5]; half[y] = max(6, (x.max() - x.min()) / 2) if len(x) else 6
    mid = np.array([xs[np.abs(ys - y) < 5].mean() if (np.abs(ys - y) < 5).any() else foot for y in range(len(room))])
    def place(x, y, back):                               # a point of the picture and its depth give a place in space
        return np.stack([base[0] + x - foot, base[1] + back, np.maximum((y1 - y - back / 2) / .866, 3)], -1)
    def depth(x, y): u = np.clip(np.abs(x - mid[y]) / half[y], 0, 1); return .62 * half[y] * np.sqrt(1 - u * u) + 2
    # twigs: points with a distance between them, in three layers from the back to the front
    T = []; gap = K['size'] * 1.05
    for layer in (-.85, 0, .85):
        L = []
        for i in R.permutation(len(xs))[:6000]:
            x, y = xs[i], ys[i]
            if all((x - a) ** 2 + (y - b) ** 2 > gap * gap for a, b, _ in L): L.append((x, y, -depth(x, y) * (layer + R.uniform(-.25, .25))))
        T += L
    T = np.array(T); tip = place(T[:, 0] + .5, T[:, 1] + .5, T[:, 2])
    # the trunk, then branches that start from the nearest wood below
    end = place(np.array(float(.8 * foot + .2 * mid[int(top) + 8] if K['lead'] > .75 else .7 * foot + .3 * mid[int((top + low) / 2)])), np.array(y1 - (y1 - top) * K['lead']), np.array(0.)); u = np.linspace(0, 1, 16)[:, None]; wood = base + (end - base) * np.concatenate([u ** 1.3, u, u], 1); wood[2:-1, :2] += R.normal(0, .35 if K['lead'] > .75 else .8, (13, 2)); tube(g, wood, (r * (1.02 + .35 * np.exp(-u * 26) - (.86 if K['lead'] > .75 else .5) * u ** .9))[:, 0]); roots(g, base, r * .95)
    N = [p for p in wood if p[2] > wood[-1][2] * .30]; up = [-1] * len(N); far = [0.] * len(N); order = np.argsort(np.linalg.norm(tip[:, :2] - base[:2], axis=1)); order = order[np.sort(R.permutation(len(order))[:110 if K['lead'] > .75 else 65])]; bits = []
    for o in order:
        e = tip[o]; A = np.array(N); dist = np.linalg.norm(A - e, axis=1) + .35 * np.array(far) + 2.2 * np.maximum(0, A[:, 2] + (4 if K['lead'] > .9 else 20) - e[2]); k = int(np.argmin(dist)); a = A[k]; L = np.linalg.norm(e - a); m = (a + e) / 2 + R.normal(0, .07 * L, 3) + (0, 0, .07 * L); was = k
        for s in np.linspace(0, 1, 5)[1:]: w = (1 - s) ** 2 * a + 2 * s * (1 - s) * m + s * s * e; N.append(w); up.append(was); far.append(far[k] + s * L); was = len(N) - 1
        if L < (999 if K['lead'] > .75 else 60): bits.append((k, was))
    load = np.zeros(len(N)); load[[b for _, b in bits]] = 1
    for i in range(len(N) - 1, -1, -1):
        if up[i] >= 0: load[up[i]] += load[i]
    thick = np.minimum(.25 * np.sqrt(load) + .10, r * .42)
    for k, b in bits:
        line = [b]
        while line[-1] != k: line.append(up[line[-1]])
        line = line[::-1]; tube(g, np.array([N[i] for i in line]), np.array([min(thick[i], thick[line[1]]) for i in line]))
    # leaves: a flat spray around each twig, kept inside the outline and away from the edge of the picture
    area = {'oval': .30, 'lobed': .46, 'maple': .48}[K['leaf']] * K['size'] ** 2 * .55; n = int(K['cover'] * len(xs) / area); w = np.arange(n * 2) % len(T); off = R.normal(0, 1, (n * 2, 2)) * K['size'] * (.62, .42); x, y = T[w, 0] + off[:, 0], T[w, 1] + off[:, 1]; X, Y = np.clip(x.astype(int), 0, room.shape[1] - 1), np.clip(y.astype(int), 0, len(room) - 1); m = K['size'] * .55; ok = np.nonzero((room[Y, X] > (.36 if K['cell'] > 3 else .30)) & (y > top + m * .6) & (y > m) & (x > m) & (x < room.shape[1] - m))[0][:n]; w, x, y = w[ok], x[ok], y[ok]; n = len(ok)
    P = place(x, y, T[w, 2] + R.normal(0, 3, n)); out = unit(P - (base + (0, 0, (y1 - (top + low) / 2) / .866))); nn = unit(out * .30 + np.array((-.05, -.40, .85)) + R.normal(0, .62, (n, 3))); d = unit(unit(off[ok] @ np.array([[1., 0, 0], [0, -.35, -.7]])) + out * .5 + R.normal(0, .45, (n, 3)) - (0, 0, .25)); front = -T[w, 2] / (.62 * half[np.clip(y.astype(int), 0, len(half) - 1)] + 2)
    twig = R.uniform(-.9, .9, len(T))[w]; tone = np.clip(1.40 + .95 * front + 1.0 * twig + R.normal(0, .85, n), 0, 2.99); a = tone.astype(int); f = (tone - a)[:, None]; blades(g, P - d * K['size'] * .4, nn, d, K['size'], (pal[a] * (1 - f) + pal[a + 1] * f) * R.uniform(.70, 1.30, (n, 1)))
    spots = []                                           # fruit or flowers in front of the leaves, with a distance between them
    for i in R.permutation(len(T)):
        x, y = T[i, 0] + R.uniform(-2, 2), T[i, 1] + R.uniform(0, 4)
        if 'fruit' in K and len(spots) < 24 and m < x < room.shape[1] - m and top + 5 < y < low and all((x - a) ** 2 + (y - b) ** 2 > (190 if len(spots) % 4 else 40) for a, b in spots): spots.append((x, y))
    return spots


def stamp(a, x, y, seed):
    """An orange (5 pixels) or a pink flower (6 pixels). They are so small that they are drawn in the picture, with the size and tone that they have in the original."""
    R = np.random.default_rng(seed); flower = K['fruit'] == 'flower'; ripe = R.random() > .2; r = R.uniform(2.1, 3.1) if flower else R.uniform(2.2, 2.6) if ripe else 1.9; x0, y0 = int(x) - 5, int(y) - 5; v = (np.arange(44) + .5) / 4 - .5; X, Y = np.meshgrid(v + x0 - x + .5, v + y0 - y + .5); d = np.hypot(X, Y) / r; w = np.arctan2(Y, X)
    if (a[max(0, y0 + 1):y0 + 9, max(0, x0 + 1):x0 + 9, 3] > 200).mean() < .45: return   # not in the air beside the leaves
    if flower:
        pale, rose = np.array((184, 158, 164.)), np.array((168, 106, 132.)); k = np.clip(.5 + 1.6 * (np.cos(5 * w + R.uniform(0, 6)) * d + .75 * d - R.uniform(.35, 1.05)), 0, 1)[..., None]; C = pale * (1 - k) + rose * k; inside = d < .92 + .12 * np.cos(5 * w)
        if R.random() < .5: u = R.uniform(-1.2, 1.2, 2); C = np.where((np.hypot(X - u[0], Y - u[1]) < .55)[..., None], (128, 165, 72), C)
    else:
        k = np.clip(.55 * d ** 2 + .28 * (Y + X * .4) / r, 0, 1)[..., None]; C = np.array((178, 112, 68.) if ripe else (172, 164, 92.)) * (1 - k) + np.array((116, 70, 40.) if ripe else (118, 104, 52.)) * k; inside = d < 1
    al = inside.reshape(11, 4, 11, 4).mean((1, 3)); C = (C * inside[..., None]).reshape(11, 4, 11, 4, 3).sum((1, 3)) / np.maximum(inside.reshape(11, 4, 11, 4).sum((1, 3)), 1)[..., None] * R.uniform(.92, 1.04)
    for j in range(11):
        for i in range(11):
            yy, xx = y0 + j, x0 + i
            if al[j, i] > .15 and 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1]: q = 1. if al[j, i] > .8 else al[j, i]; base = a[yy, xx, :3] if a[yy, xx, 3] > 120 else C[j, i] * .75; a[yy, xx, :3] = base * (1 - q) + C[j, i] * q; a[yy, xx, 3] = max(a[yy, xx, 3], 255 if q > .45 else 0)


def tube(g, P, r):
    T = unit(np.gradient(P, axis=0)); a = unit(np.cross(T, (.31, .83, .46))); b = np.cross(a, T); w = np.linspace(0, TAU, 6, endpoint=False); V = P[:, None] + np.asarray(r)[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])
    g.add('bark', V, [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j) for i in range(len(P) - 1) for j in range(6)], BARK, True, True)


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
    sun = [o for o in SC.objects if o.type == 'LIGHT'][0]; sun.data.angle = math.radians(9); sun.rotation_euler = Vector((-.20, -.58, 1) if 'shan-shu' not in RID else (-1, -.55, 2.5)).to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=6000); ground = bpy.context.object; ground.is_shadow_catcher = True; ims, want, got, shade, fruit = {}, [], [], [], {}
    for f in range(src['n']):
        w, h, ox, oy, px = src['frame'](f); ox += cx0; oy += cy0; im = np.array([p or (0, 0, 0, 0) for p in px], float).reshape(h, w, 4); solid = im[..., 3] > 200; want.append(im[solid][:, :3]); shade.append(im[..., 3][(im[..., 3] > 20) & ~solid])
        if ONLY and f not in ONLY: continue
        if not solid.any():   # some trees end with a shadow-only frame
            mask = (im[..., 3] > 20) & (im[..., 3] <= 200)
            ys, xs = np.nonzero(mask); weights = im[mask, 3]; points = np.stack([xs, ys], 1).astype(float)
            center = np.average(points, axis=0, weights=weights); delta = points - center
            cov = (delta * weights[:, None]).T @ delta / weights.sum(); vals, vecs = np.linalg.eigh(cov); order = np.argsort(vals)[::-1]
            axes = vecs[:, order]; radii = np.maximum(np.sqrt(vals[order]) * 2.15, 1.)
            yy, xx = np.mgrid[0:H, 0:W]; d = np.stack([xx - ox - center[0], yy - oy - center[1]], -1) @ axes
            dist = ((d / radii) ** 2).sum(-1); shadow = np.zeros((H, W, 4), float)
            shadow[..., :3] = (4, 5, 3); shadow[..., 3] = np.clip(1 - dist, 0, 1) ** .65 * np.clip(np.average(weights), 1, 150)
            ims[f] = shadow; fruit[f] = []
            continue
        ys, xs = np.nonzero(solid); y1 = np.percentile(ys, 99.9); foot = xs[ys > y1 - 5].mean(); l, r = np.percentile(xs, (1, 99)); t = np.percentile(ys, .7)
        build3d.RNG = np.random.default_rng([f, *RID.encode()]); ORG[:] = [0, 0]; GROUPS.clear(); g = Batch('all')
        base = np.array([ox + foot, -2 * (oy + y1 - 2), 0.]); spots = fir(g, base, (l + r) / 2 - foot, (r - l) / 2, y1 - t) if 'shan-shu' in RID else grown(g, im, solid, foot, y1, base); fruit[f] = [(ox + x, oy + y) for x, y in spots or ()]; g.out()
        a = shot(f'{RID}-{f}', W, H, sharp=.6, grain=.03); yy, xx = np.mgrid[0:H, 0:W] + .5; edge = np.minimum.reduce([(W - xx) / 40, (yy - oy) / 10, (H - yy) / 14, (xx - ox) / 14])
        dark = a[..., :3].max(-1) < 8; a[..., 3] = np.where(dark, np.clip(a[..., 3] - 34, 0, 255) * np.clip(edge, 0, 1) * 1, a[..., 3]); a[:oy] = 0; a[:, :ox] = 0; ims[f] = a; got.append(a[(a[..., 3] > 200) & ~dark][:, :3])
        for o in [o for o in SC.objects if o.type == 'MESH' and o is not ground]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    old = np.percentile(np.concatenate(shade), 75); new = np.concatenate([a[..., 3][(a[..., 3] > 12) & (a[..., :3].max(-1) < 8)] for a in ims.values()]); new = max(1, np.percentile(new, 75))   # the shadow gets the strength of the original
    for a in ims.values(): dark = (a[..., :3].max(-1) < 8) & (a[..., 3] < 254); a[..., 3] = np.where(dark, np.minimum(a[..., 3] * old / new, 175), a[..., 3])
    want, got = np.concatenate(want), np.concatenate(got); lw, lg = want.mean(0), got.mean(0); gam = np.clip((want.std() / want.mean()) / (got.std() / got.mean()), 1.0, 1.6)   # the same mean colour and a similar contrast
    adj = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam
    k = lw / adj(got).mean(0); print('TONE', RID, 'old', lw.round(), 'raw', lg.round(), 'gamma', round(float(gam), 2), 'gain', k.round(2))
    for f, a in ims.items():                              # the colour correction is for the leaves; wood gets only the brightness, a little warmer
        leaf = 1 if K.get('red') or 'shan-shu' in RID else np.clip((a[..., 1:2] - a[..., :1]) / 22, 0, 1); a[..., :3] = np.clip(adj(a[..., :3]) * (k * leaf + k.mean() * .68 * np.array((1.06, .98, .88)) * (1 - leaf)), 0, 255)
        for n, (x, y) in enumerate(fruit[f]): stamp(a, x, y, [f, n])
        save(RID, f, a, W, H)


main()
