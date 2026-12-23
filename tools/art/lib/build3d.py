"""Shared kit for buildings: shapes, old and dirty materials, the game's camera and light, and the cut into pieces.
Plan axes: a runs down-right on the screen, b runs up-right, z is up. One unit of a or b is one pixel sideways."""
import bpy, math, struct, zlib
from pathlib import Path
import numpy as np
from mathutils import Vector

SS, R2, TAU = 3, math.sqrt(2), 2 * math.pi
RNG = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
ORG, GROUPS, OUT, MAT = [0, 0], {}, [Path('.')], {}


def M(p):
    a, b, z = np.asarray(p, float).reshape(-1, 3).T
    return np.stack([ORG[0] + a + b, -2 * ORG[1] - a + b, z], -1)


def material(name, rough=.9, var=.35, grain=.35, bump=.6, moss=0., dirt=.6, crack=0., peel=0., streak=0., metal=0.):
    """The vertex colour, made old: large stains, fine grain, dark corners, dirt at the foot, moss, cracks, rain marks, lost plaster."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value, bs.inputs['Metallic'].default_value = rough, metal
    geo = N.new('ShaderNodeNewGeometry')

    def vec(scale):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; L.new(geo.outputs['Position'], n.inputs[0]); n.inputs[1].default_value = scale; return n.outputs[0]

    def noise(s, detail=6, v=(1, 1, 1)):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .65; L.new(vec(v), n.inputs['Vector']); return n.outputs[0]

    def rng(x, a, b, lo, hi):
        r = N.new('ShaderNodeMapRange'); L.new(x, r.inputs[0])
        for k, v in zip((1, 2, 3, 4), (a, b, lo, hi)): r.inputs[k].default_value = v
        return r.outputs[0]

    def times(x, y):
        n = N.new('ShaderNodeMath'); n.operation = 'MULTIPLY'; L.new(x, n.inputs[0]); L.new(y, n.inputs[1]); return n.outputs[0]

    def scale(c, f):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; L.new(c, n.inputs[0]); L.new(f, n.inputs['Scale']); return n.outputs[0]

    def mix(c, f, d):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(f, n.inputs[0]); L.new(c, n.inputs[6])
        if isinstance(d, tuple): n.inputs[7].default_value = (*d, 1)
        else: L.new(d, n.inputs[7])
        return n.outputs[2]
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'c'; c = at.outputs[0]; h = noise(.45, 8)
    c = scale(c, rng(noise(.07), .3, .7, 1 - var, 1 + var)); c = scale(c, rng(noise(.9, 4), .3, .7, 1 - grain, 1 + grain))
    if streak: c = scale(c, rng(noise(.22, 5, (1, 1, .07)), .42, .62, 1, 1 - streak))
    if peel:
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .16; L.new(vec((1, 1, 1.9)), v.inputs['Vector']); e = N.new('ShaderNodeTexVoronoi'); e.feature = 'DISTANCE_TO_EDGE'; e.inputs['Scale'].default_value = .16; L.new(vec((1, 1, 1.9)), e.inputs['Vector'])
        sep = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sep.inputs[0]); comb = N.new('ShaderNodeVectorMath'); comb.operation = 'SCALE'; comb.inputs[0].default_value = (.17, .145, .105); L.new(times(rng(sep.outputs[0], 0, 1, .45, 1.35), rng(e.outputs[0], .02, .12, .25, 1)), comb.inputs['Scale'])
        z = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], z.inputs[0]); low = N.new('ShaderNodeMath'); low.operation = 'ADD'; L.new(noise(.05, 9), low.inputs[0]); L.new(rng(z.outputs[2], 30, 75, .10, 0), low.inputs[1])
        c = mix(c, rng(low.outputs[0], .60 - peel * .1, .63 - peel * .1, 0, 1), comb.outputs[0])
    if crack:
        v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .035; w = N.new('ShaderNodeVectorMath'); w.operation = 'ADD'; L.new(vec((1, 1, 1)), w.inputs[0]); nn = N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .12; L.new(geo.outputs['Position'], nn.inputs['Vector'])
        k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs['Scale'].default_value = 14; L.new(nn.outputs[1], k.inputs[0]); L.new(k.outputs[0], w.inputs[1]); L.new(w.outputs[0], v.inputs['Vector'])
        c = scale(c, times(rng(v.outputs[0], .008, .03, 1 - crack, 1), rng(noise(.02), .4, .6, 1, 1)))
    if moss: c = mix(c, times(rng(noise(.06, 9), .50, .62, 0, moss), rng(h, .4, .6, .35, 1)), (.075, .072, .018))
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 9; c = scale(c, rng(ao.outputs['AO'], .15, .95, 1 - dirt, 1.05))
    z = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], z.inputs[0]); c = mix(c, times(rng(z.outputs[2], 0, 26, .75, 0), rng(noise(.11, 6), .35, .6, .2, 1)), (.055, .050, .028))
    L.new(c, bs.inputs['Base Color'])   # the last colour
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 1.6; L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], bs.inputs['Normal']); return m


MAT.update(stone=material('stone', moss=.35, crack=.6, streak=.35, dirt=.75), rubble=material('rubble', var=.4, grain=.4, bump=.9, moss=.25, dirt=.75),
           plaster=material('plaster', var=.2, grain=.16, bump=.35, peel=.62, streak=.35), wood=material('wood', .85, .35, .4, .8, streak=.45), slate=material('slate', .8, .35, .45, .9, moss=.55), dark=material('dark', 1, .3, .3, .2))


class Batch:
    """Collects shapes, then makes one mesh for each material."""
    def __init__(s, group='all'): s.group, s.d = group, {}

    def add(s, mat, V, F, col, smooth=False, true=False):
        V = np.asarray(V, float).reshape(-1, 3) if true else M(V)
        d = s.d.setdefault((mat, smooth), [[], [], [], 0])
        d[0].append(V); d[1] += [tuple(i + d[3] for i in f) for f in F]; d[2].append(np.broadcast_to(np.asarray(col, float), V.shape)); d[3] += len(V)

    def box(s, mat, a, b, z, col, jitter=0., bent=0.):
        """bent moves each corner a little, so nothing is quite straight."""
        (a0, a1), (b0, b1), (z0, z1) = a, b, z; c = np.array(col) * (1 + RNG.uniform(-jitter, jitter))
        V = np.array([(x, y, h) for h in (z0, z1) for x, y in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]) + (RNG.uniform(-bent, bent, (8, 3)) if bent else 0)
        s.add(mat, V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)

    def turn(s, mat, at, prof, col, m=20, axis='z'):
        """A turned shape: prof is a list of (radius, height) in real length."""
        t = np.linspace(0, TAU, m, endpoint=False); c = M(at)[0]; V = []; u, v = np.array([1, -1, 0]) / R2, np.array([1, 1, 0]) / R2
        e0, e1, e2 = {'z': (u, v, np.array([0, 0, 1.])), 'a': (v, np.array([0, 0, 1.]), u), 'b': (u, np.array([0, 0, 1.]), -v)}[axis]
        for r, h in prof: V.append(c + np.outer(np.cos(t) * r, e0) + np.outer(np.sin(t) * r, e1) + e2 * h)
        n = len(prof); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        s.add(mat, np.concatenate(V), F + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))], col, True, True)

    def tube(s, mat, P, r, col, m=8, rough=0.):
        P = M(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; ref = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([1, 0, 0.])
        A = np.cross(T, ref); A /= np.linalg.norm(A, axis=1, keepdims=True); D = np.cross(A, T); t = np.linspace(0, TAU, m, endpoint=False); r = np.broadcast_to(r, len(P)) * (1 + RNG.uniform(-rough, rough, len(P)))
        V = P[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * A[:, None] + np.sin(t)[None, :, None] * D[:, None]); n = len(P)
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        s.add(mat, V, F + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))], col, True, True)

    def slabs(s, mat, surf, q0, q1, col, under, row=7.5, width=(5, 10), limit=None, spots=(), wear=1.):
        """Rough slabs of slate on surf(q, t), t from 0 (eave) to 1 (ridge). limit(q) is the lowest t of a row that a valley cuts."""
        L = np.linalg.norm(M(surf((q0 + q1) / 2, 1)) - M(surf((q0 + q1) / 2, 0))); n = round(L / row); sg = np.sign(q1 - q0)
        for k in range(n + 1):
            q = q0 - RNG.uniform(0, 5)
            while q < q1:
                w = RNG.uniform(*width); a, b = max(q, q0), min(q + w, q1); q += w; t = k / n + RNG.uniform(-.011, .011) * wear; mid = (a + b) / 2
                if b - a < 1 or (limit and t < limit(mid) - .02) or t > 1: continue
                t0, t1 = max(t, 0) - .012 * RNG.random(), min(t + 1.55 / n, 1.02); up = RNG.uniform(1.4, 2.6); tw = RNG.uniform(-.9, .9) * wear
                P = [M(surf(x, y))[0] for x, y in ((a + .25, t0), (b - .25, t0), (b - .25, t1), (a + .25, t1))]; nn = np.cross(P[1] - P[0], P[3] - P[0]); nn /= np.linalg.norm(nn); nn *= np.sign(nn[2])
                V = [P[0] + nn * (up + tw), P[1] + nn * (up - tw), P[2] + nn * .3, P[3] + nn * .3] + [P[0] - nn * .6, P[1] - nn * .6, P[2] - nn * .6, P[3] - nn * .6]
                c = np.array(col) * RNG.uniform(.55, 1.45) * RNG.uniform(.93, 1.07, 3)
                if spots and RNG.random() < .05: c = np.array(spots) * RNG.uniform(.6, 1.2)
                s.add(mat, V, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], c, False, True)
        qs = np.linspace(q0, q1, 40); ts = np.linspace(0, 1, 9)
        s.add('dark', [np.array(surf(q, max(t, limit(q) if limit else 0))) - (0, 0, .8) for q in qs for t in ts], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(39) for j in range(8)], under)

    def out(s):
        for (mat, smooth), (V, F, C, n) in s.d.items():
            me = bpy.data.meshes.new(mat); me.from_pydata(np.concatenate(V).tolist(), [], F); me.polygons.foreach_set('use_smooth', [smooth] * len(F))
            at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c = np.ones((n, 4)); c[:, :3] = np.concatenate(C); at.data.foreach_set('color', c.ravel())
            me.materials.append(MAT[mat]); o = bpy.data.objects.new(mat, me); SC.collection.objects.link(o); GROUPS.setdefault(s.group, []).append(o)


def carve(text, at, size, col, depth=.5):
    """Letters on a wall that faces the viewer side of b."""
    font = next((p for p in ('/System/Library/Fonts/Supplemental/Songti.ttc', 'C:/Windows/Fonts/simkai.ttf', '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc') if Path(p).exists()), None)
    m = bpy.data.materials.new('ink'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1
    for (a, bb, z), ch in zip(at, text):
        c = bpy.data.curves.new('t', 'FONT'); c.body, c.size, c.extrude, c.align_x, c.align_y, c.offset = ch, size, depth, 'CENTER', 'CENTER', .35
        if font: c.font = bpy.data.fonts.load(font, check_existing=True)
        c.materials.append(m); o = bpy.data.objects.new('t', c); SC.collection.objects.link(o); GROUPS.setdefault('up', []).append(o); q = M((a, bb, z))[0]
        from mathutils import Matrix
        o.matrix_world = Matrix(((1 / R2, 0, -1 / R2, q[0]), (-1 / R2, 0, -1 / R2, q[1]), (0, 1, 0, q[2]), (0, 0, 0, 1)))


def setup(w, h, samples):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); SC.collection.objects.link(cam); SC.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.data.clip_end = 9000
    cam.rotation_euler = (math.radians(60), 0, 0); cam.location = np.array([w / 2, -h, 0]) + 3000 * np.array([0, -math.cos(math.pi / 6), .5])
    for d, e, size, col in (((-1, -.55, 1.15), 4.2, 4, (1, .95, .85)), ((1, -1, .8), .35, 40, (.70, .82, 1))):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.angle, l.color = e, math.radians(size), col; o = bpy.data.objects.new('sun', l); SC.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; SC.world = wd; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.62, .74, 1, 1); bg.inputs[1].default_value = .42
    r = SC.render; r.engine = 'CYCLES'; SC.cycles.samples = max(1, samples); SC.cycles.use_denoising = False; SC.cycles.max_bounces = 3; r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = w * SS, h * SS, 100; SC.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'


def shot(name, w, h, show=('all',), sharp=.9, grain=.05, tone=(1, 1, 1), gamma=1.):
    """Renders one layer. tone and gamma set the mood after the render. With 0 samples it takes the last render, to try a tone fast."""
    for g, L in GROUPS.items():
        for o in L: o.visible_camera = g in show
    p = OUT[0] / f'{name}.png'; SC.render.filepath = str(p)
    if SC.cycles.samples > 1 or not p.exists(): bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(p)); a = np.empty(w * SS * h * SS * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h * SS, w * SS, 4)[::-1].copy()
    a[..., :3] *= a[..., 3:]; a = a.reshape(h, SS, w, SS, 4).mean((1, 3)); al = np.maximum(a[..., 3:], 1e-4); rgb = a[..., :3] / al
    pad = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); blur = sum(pad[1 + y:h + 1 + y, 1 + x:w + 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)); rgb = rgb + sharp * (rgb - blur[..., :3] / np.maximum(blur[..., 3:], 1e-4))
    rgb = np.clip(rgb, 0, 1) ** gamma * np.array(tone) * (1 + RNG.normal(0, grain, (h, w, 1))); return np.concatenate([np.clip(rgb, 0, 1), a[..., 3:]], -1) * 255


def save(rid, k, im, W, H):
    full = np.zeros((H, W, 4)); full[:im.shape[0], :im.shape[1]] = im; full = np.clip(full.round(), 0, 255).astype(np.uint8); p = OUT[0] / rid; p.mkdir(parents=True, exist_ok=True)
    ck = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    (p / f'frame_{k:03}.png').write_bytes(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)) + ck(b'IDAT', zlib.compress(np.concatenate([np.zeros((H, 1), np.uint8), full.reshape(H, -1)], 1).tobytes(), 6)) + ck(b'IEND', b''))


def cut(im, x, y, w, h):     # a part of the picture; outside of it there is nothing
    out = np.zeros((h, w, 4)); part = im[y:y + h, x:x + w]; out[:part.shape[0], :part.shape[1]] = part; return out
