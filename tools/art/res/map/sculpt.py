"""Shapes for carved stone, on top of lib/build3d.py: bent skins with a relief, balls that grow together, slabs with broken edges, and moss."""
from build3d import *

smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def lumps(P, size, seed=0):
    """Soft noise in space, from 0 to 1; size is the length of one lump."""
    P = np.asarray(P, float) / size + seed * 17.31; out, amp = 0., 0.
    for o in (1, 2.1):
        Q = P * o; I = np.floor(Q).astype(np.int64); f = Q - I; f = f * f * (3 - 2 * f); s = 0.
        for c in range(8):
            d = np.array((c & 1, c >> 1 & 1, c >> 2 & 1)); J = I + d; h = (J[..., 0] * 374761393 + J[..., 1] * 668265263 + J[..., 2] * 2147483647 + seed * 974711) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 16)) & 0xffff) / 65535.
            s = s + h * np.prod(np.where(d, f, 1 - f), -1)
        out, amp = out + s / o, amp + 1 / o
    return out / amp


def curve(K, t):                                                # a smooth line through the rows of K, at t from 0 to 1
    K = np.asarray(K, float); n = len(K)
    if n == 2: return K[0] + (K[1] - K[0]) * t[:, None]
    x = np.linspace(0, n - 1, n); y = np.clip(t, 0, 1) * (n - 1); i = np.minimum(y.astype(int), n - 2); f = (y - i)[:, None]; D = np.gradient(K, axis=0)
    return (2 * f ** 3 - 3 * f ** 2 + 1) * K[i] + (f ** 3 - 2 * f ** 2 + f) * D[i] + (3 * f ** 2 - 2 * f ** 3) * K[i + 1] + (f ** 3 - f ** 2) * D[i + 1]


def sliced(P, C, cut):
    """Takes away what lies above a plane and leaves a rough broken face. cut: a point, the direction, the roughness, the colour."""
    p, n, r, col = cut; n = np.asarray(n, float); n = n / np.linalg.norm(n); h = (P - p) @ n + 2 * r * (lumps(P - n * ((P - p) @ n)[..., None], 4.5, 77) - .5); up = h > 0
    P = np.where(up[..., None], P - n * h[..., None], P); return P, np.where(up[..., None], np.asarray(col) * (.75 + .5 * lumps(P, 2.5, 78))[..., None], C)


def skin(g, mat, K, col, relief=None, n=(120, 100), pw=1., cut=None, cap=(True, True), arc=None, move=None):
    """A bent tube. K has rows of (middle, half axis at u = 0, half axis at u = 1/4). relief(u, v, P) gives how far the skin stands out, and its brightness.
    arc keeps only a part of the way around; move shifts the finished points."""
    nu, nv = n; F3 = np.array([np.concatenate([np.asarray(x, float) for x in r]) for r in K]); v = np.linspace(0, 1, nv); T = curve(F3, v); c, a, b = T[:, None, :3], T[:, None, 3:6], T[:, None, 6:]
    u = np.linspace(0, 1, nu, endpoint=False) if arc is None else np.linspace(*arc, nu); q = u * TAU; e = lambda x: (np.sign(x) * np.abs(x) ** pw)[None, :, None]; P = c + a * e(np.cos(q)) + b * e(np.sin(q)); U, V = np.meshgrid(u % 1, v)
    C = np.broadcast_to(np.asarray(col, float), P.shape).copy()
    if relief:
        du = np.roll(P, -1, 1) - np.roll(P, 1, 1) if arc is None else np.gradient(P, axis=1); N = np.cross(du, np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N *= np.sign(((P - c) * N).sum(-1).mean() + 1e-12)
        h, k = relief(U, V, P); P = P + N * np.asarray(h)[..., None]; C = C * np.clip(np.broadcast_to(k, U.shape), .05, 2)[..., None]
    if move: P = move(P, U, V)
    if cut: P, C = sliced(P, C, cut)
    m = nu if arc is None else nu - 1; F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(m)]
    if arc is None: F += ([tuple(range(nu))[::-1]] if cap[0] else []) + ([tuple((nv - 1) * nu + j for j in range(nu))] if cap[1] else [])
    g.add(mat, P.reshape(-1, 3), F, C.reshape(-1, 3), True, True)


def rope(g, mat, P, r, col, relief=None, n=(90, 110), ref=(0, 0, 1.), cut=None, cap=(True, True)):
    """A round part along points of the world. r: one radius for each point, or (across ref, along ref)."""
    P = [np.asarray(p, float) for p in P]; T = np.gradient(np.array(P), axis=0); K = []
    for p, t, q in zip(P, T, r): t = t / np.linalg.norm(t); a = np.cross(t, ref); a /= np.linalg.norm(a) + 1e-9; b = np.cross(a, t); q = np.broadcast_to(q, 2); K.append((p, a * q[0], b * q[1]))
    skin(g, mat, K, col, relief, n, cut=cut, cap=cap)


def g_tube(g, mat, P, r, col, m=9):                             # a round line through points of the world
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; ref = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([1, 0, 0.]); A = np.cross(T, ref); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9; D = np.cross(A, T)
    t = np.linspace(0, TAU, m, endpoint=False); r = np.broadcast_to(r, len(P)); V = P[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * A[:, None] + np.sin(t)[None, :, None] * D[:, None]); n = len(P)
    g.add(mat, V.reshape(-1, 3), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))], col, True, True)


def clay(g, mat, B, col, voxel=.5, cut=None, shade=None):
    """Balls (middle, radius or three radii, axes) that grow together into one smooth body."""
    f, t = np.meshgrid(np.linspace(.02, math.pi - .02, 13), np.linspace(0, TAU, 20, endpoint=False), indexing='ij'); S = np.stack([np.sin(f) * np.cos(t), np.sin(f) * np.sin(t), np.cos(f)], -1).reshape(-1, 3); V, F = [], []
    for q in B:
        p, r, ax = (*q, None)[:3]; b = len(V) * 260; X = S * np.broadcast_to(r, 3); X = X if ax is None else X @ np.array(ax); X = X * np.sign(np.linalg.det(np.array(ax))) if ax is not None and np.linalg.det(np.array(ax)) < 0 else X; V.append(np.asarray(p) + X)
        F += [(b + i * 20 + j, b + (i + 1) * 20 + j, b + (i + 1) * 20 + (j + 1) % 20, b + i * 20 + (j + 1) % 20) for i in range(12) for j in range(20)] + [tuple(b + j for j in range(20)), tuple(b + 240 + j for j in range(20))[::-1]]
    me = bpy.data.meshes.new('raw'); me.from_pydata(np.concatenate(V).tolist(), [], F); ob = bpy.data.objects.new('raw', me); SC.collection.objects.link(ob); md = ob.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.use_smooth_shade = True; sm = ob.modifiers.new('s', 'SMOOTH'); sm.iterations, sm.factor = 2, .5
    m2 = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(m2.vertices); X = np.empty(n * 3); m2.vertices.foreach_get('co', X); X = X.reshape(-1, 3); faces = [tuple(p.vertices) for p in m2.polygons]; C = np.broadcast_to(np.asarray(col, float), X.shape).copy(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    if shade: C = C * shade(X)[:, None]
    if cut: X, C = sliced(X, C, cut)
    g.add(mat, X, faces, C, True, True)


def slab(g, mat, a, b, z, col, side=None, chip=1.5, R=RNG, top=None, step=.55):
    """A cut stone with broken edges. side(x, y) gives relief and brightness of the two faces that the viewer sees; x runs along the face, y up."""
    s = R.uniform(0, 900, 3); lo, hi = np.array((a[0], b[0], z[0]), float), np.array((a[1], b[1], z[1]), float)
    def rough(P):                                               # an edge is where two of the three faces are near
        e = np.clip(np.stack([np.minimum(P[..., 0] - lo[0], hi[0] - P[..., 0]), np.minimum(P[..., 1] - lo[1], hi[1] - P[..., 1]), hi[2] - P[..., 2]], -1), 0, 99); q = np.sort(e, -1)[..., 1]; n = lumps(P + s, 6, 3) * .6 + lumps(P + s, 2.2, 4) * .4
        w = np.clip(chip * 2.4 * (n - .25) - q, 0, chip * 1.3); d = np.sign((lo + hi) / 2 * (1, 1, 0) + np.array((0, 0, lo[2] - 1)) - P) * (e < chip * 2); return P + d * w[..., None] * .62, 1 - .25 * smooth(w, 0, chip)
    def grid(o, ex, ey, lx, ly, n, f, c):
        nx, ny = max(2, int(lx / step)), max(2, int(ly / step)); x, y = np.meshgrid(np.linspace(0, lx, nx), np.linspace(0, ly, ny), indexing='ij'); P = o + x[..., None] * ex + y[..., None] * ey; h, k = f(x, y) if f else (0 * x, 1 + 0 * x); Q, w = rough(P); e = smooth(np.minimum(np.minimum(x, lx - x), np.minimum(y, ly - y)), 0, 1.5); Q = Q + n * (h * e)[..., None]
        g.add(mat, M(Q.reshape(-1, 3)), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], np.asarray(c) * (k * w).reshape(-1, 1), True, True)
    A, B, Z = np.eye(3); n = lambda x, y: (1.1 * (lumps(np.stack([x + s[0], y, 0 * x], -1), 13, 6) - .5), .85 + .3 * lumps(np.stack([x, y + s[1], 0 * x], -1), 9, 8)); lx, ly, lz = hi - lo
    grid(np.array((lo[0], lo[1], hi[2])), A, B, lx, ly, Z, n, col if top is None else top); grid(lo.copy(), A, Z, lx, lz, -B, side, col); grid(np.array((hi[0], lo[1], lo[2])), B, Z, ly, lz, A, side, col)
    V = [(x, y, h) for h in (lo[2] + .3, hi[2] - chip * 1.5) for x, y in ((lo[0] + chip, lo[1] + chip), (hi[0] - chip, lo[1] + chip), (hi[0] - chip, hi[1] - chip), (lo[0] + chip, hi[1] - chip))]; g.add(mat, V, [(3, 2, 6, 7), (0, 3, 7, 4)], np.asarray(col) * .4)


def grow(m, amount, strength, col=(.063, .106, .012)):
    """Moss on a material: more of it where the stone looks up. amount: how much is covered."""
    N, L = m.node_tree.nodes, m.node_tree.links; bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); base = bs.inputs['Base Color'].links[0].from_socket; geo = N.new('ShaderNodeNewGeometry')
    def noise(s, d): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = s, d, .7; L.new(geo.outputs['Position'], n.inputs['Vector']); return n.outputs[0]
    def rng(x, a, b, lo, hi):
        r = N.new('ShaderNodeMapRange'); L.new(x, r.inputs[0])
        for k, v in zip((1, 2, 3, 4), (a, b, lo, hi)): r.inputs[k].default_value = v
        return r.outputs[0]
    z = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], z.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .10; L.new(z.outputs[2], a.inputs[0]); L.new(noise(.10, 9), a.inputs[2]); t = 1 - amount
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(rng(a.outputs[0], t - .05, t + .05, 0, strength), mx.inputs[0]); L.new(base, mx.inputs[6]); s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs[0].default_value = col; L.new(rng(noise(.5, 5), .3, .7, .45, 1.7), s.inputs['Scale']); L.new(s.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bs.inputs['Base Color'])


def wear(m, dark=.40, light=1.75, width=.045):
    """Worn edges are lighter and hollows are darker."""
    N, L = m.node_tree.nodes, m.node_tree.links; bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); base = bs.inputs['Base Color'].links[0].from_socket; geo = N.new('ShaderNodeNewGeometry'); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = .5 - width, (dark / 2,) * 3 + (1,); e[1].position, e[1].color = .5 + width, (light / 2,) * 3 + (1,); q = e.new(.5); q.color = (.5, .5, .5, 1); L.new(geo.outputs['Pointiness'], r.inputs[0])
    x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; L.new(base, x.inputs[0]); L.new(r.outputs[0], x.inputs[1]); y = N.new('ShaderNodeVectorMath'); y.operation = 'SCALE'; y.inputs['Scale'].default_value = 2; L.new(x.outputs[0], y.inputs[0]); L.new(y.outputs[0], bs.inputs['Base Color'])


def tone(im, frames, name, soft=.75, hard=1.4):
    """The mean colour of the original and a similar contrast, over the solid pixels."""
    o = np.concatenate([np.array([p for p in f[4] if p and p[3] > 200], float).reshape(-1, 4) for f in frames])[:, :3]; n = im[im[..., 3] > 200][:, :3]; q = float(np.clip((o.std() / o.mean()) / (n.std() / n.mean()), soft, hard)); f = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** q; k = o.mean(0) / f(n).mean(0)
    print('TONE', name, 'old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(q, 2), 'gain', k.round(2)); return np.concatenate([np.clip(f(im[..., :3]) * k, 0, 255), im[..., 3:]], -1)


def prism(g, mat, outline, mid, depth, put, col, front=None, bend=1.6, n=(260, 60), nd=36, seed=0):
    """A flat stone with any outline. outline(u) gives (x, y) on the front, mid is a point inside of it, put(x, y, d) places a point, d behind the front.
    front(x, y) gives relief and brightness."""
    u = np.linspace(0, 1, n[0], endpoint=False); O = outline(u); t = np.linspace(0, 1, n[1]) ** .8; m = np.asarray(mid, float); X = m + t[:, None, None] * (O[None] - m); L = np.linalg.norm(O - m, axis=1)[None] * (1 - t[:, None]); x, y = X[..., 0], X[..., 1]
    h, k = front(x, y) if front else (0 * x, 1 + 0 * x); w = lumps(np.stack([x, y, 0 * x], -1), 5, 60 + seed) - .5; h = h * smooth(L, 0, bend) + 1.0 * w; d = bend * (1 - np.sqrt(np.clip(1 - (1 - np.clip(L / bend, 0, 1)) ** 2, 0, 1))) - h
    F = [(i * n[0] + j, i * n[0] + (j + 1) % n[0], (i + 1) * n[0] + (j + 1) % n[0], (i + 1) * n[0] + j) for i in range(n[1] - 1) for j in range(n[0])]; g.add(mat, put(x, y, d).reshape(-1, 3), F, (np.asarray(col) * np.clip(k * (.85 + .5 * (w + .3)), .05, 2)[..., None]).reshape(-1, 3), True, True)
    z = np.linspace(0, 1, nd); N = np.roll(O, -1, 0) - np.roll(O, 1, 0); N = np.stack([N[:, 1], -N[:, 0]], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; N *= np.sign(((O - m) * N).sum(1).mean()); q = lumps(np.stack([np.broadcast_to(O[:, 0], (nd, n[0])), np.broadcast_to(O[:, 1], (nd, n[0])), z[:, None] * depth + np.zeros((nd, n[0]))], -1), 5.5, 61 + seed) - .5
    e = np.minimum(z, 1 - z)[:, None] * depth; s = 1.3 * q * smooth(e, 0, 1.5) - .7 * (1 - smooth((1 - z)[:, None] * depth, 0, 1.2)); P = O[None] + N[None] * s[..., None]; h0 = d[-1][None] * (1 - z[:, None]) + z[:, None] * depth
    F = [(i * n[0] + j, i * n[0] + (j + 1) % n[0], (i + 1) * n[0] + (j + 1) % n[0], (i + 1) * n[0] + j) for i in range(nd - 1) for j in range(n[0])]; g.add(mat, put(P[..., 0], P[..., 1], h0).reshape(-1, 3), F, (np.asarray(col) * np.clip(.95 + .7 * q, .3, 1.6)[..., None]).reshape(-1, 3), True, True)


def letters(text, spots, size, col, side='b', depth=.4, bold=.08):
    """Characters on a wall that looks to -b, or to +a. spots: the middle (a, b, z) of each; size: the height of a character."""
    from mathutils import Matrix
    p = next((p for p in ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', '/System/Library/Fonts/Supplemental/Songti.ttc', 'C:/Windows/Fonts/simkai.ttf') if Path(p).exists()), None); m = bpy.data.materials.new('ink'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1
    for ch, q in zip(text, spots):
        c = bpy.data.curves.new('t', 'FONT'); c.body, c.size, c.extrude, c.align_x, c.align_y, c.offset = ch, size / .36, depth, 'CENTER', 'CENTER', bold
        if p: c.font = bpy.data.fonts.load(p, check_existing=True)
        c.materials.append(m); o = bpy.data.objects.new('t', c); SC.collection.objects.link(o); GROUPS.setdefault('all', []).append(o); w = M(q)[0]; r = 1 / R2
        o.matrix_world = Matrix(((r, 0, -r, w[0]), (-r, 0, -r, w[1]), (0, 1, 0, w[2]), (0, 0, 0, 1))) if side == 'b' else Matrix(((r, 0, r, w[0]), (r, 0, -r, w[1]), (0, 1, 0, w[2]), (0, 0, 0, 1)))


def ground_shadow(name, w, h, im, strong, z=0., to=(.42, .50), soft=14, fade=(10, 4)):
    """Adds the soft shadow on the ground at height z. strong: how dark, from 0 to 1. to: how far the shadow of a thing of height 1 goes to the right and to the back. It ends before the right edge and the top of the frame."""
    bpy.ops.mesh.primitive_plane_add(size=5000, location=(0, 0, z)); p = bpy.context.object; p.is_shadow_catcher = True; sun = [o for o in SC.objects if o.type == 'LIGHT'][0]; a, q = sun.data.angle, sun.rotation_euler.copy(); sun.data.angle = math.radians(soft); sun.rotation_euler = Vector((-to[0], -to[1], 1)).to_track_quat('Z', 'Y').to_euler(); s = shot(name + '-shadow', w, h, sharp=0, grain=0); sun.data.angle, sun.rotation_euler = a, q; bpy.data.objects.remove(p)
    k = im[..., 3:] / 255; X, Y = np.arange(w)[None, :, None], np.arange(h)[:, None, None]; e = np.clip((w - 1 - X) / fade[0], 0, 1) * np.clip((h - 1 - Y) / fade[1], 0, 1); d = np.clip(s[..., 3:] / 255 - k, 0, 1); d = np.clip(d / max(.05, np.percentile(d[d > .08], 85) if (d > .08).any() else 1), 0, 1) * 255 * strong * e; out = 255 * k + d * (1 - k); return np.concatenate([im[..., :3] * 255 * k / np.maximum(out, 1e-6), out], -1)
