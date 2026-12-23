"""The village house and the stone gate of Ba Lăng Huyện, as own 3D models. No pixel of the original art is used.
Only the footprint and the cut into pieces follow the original files, so the art fits on the map.
  blender -b --factory-startup --python-exit-code 1 -P ba-lang.py -- OUT_FOLDER house|gate [samples]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png".

Plan axes: a runs down-right on the screen, b runs up-right, z is up. One unit of a or b is one pixel sideways."""
import bpy, math, struct, sys, zlib
from pathlib import Path
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, WHAT, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 96
SS, R2, TAU = 3, math.sqrt(2), 2 * math.pi
RNG = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
ORG = [0, 0]


def M(p):
    p = np.asarray(p, float).reshape(-1, 3)
    a, b, z = p.T
    return np.stack([ORG[0] + a + b, -2 * ORG[1] - a + b, z], -1)


# ---------- materials: the vertex colour times soft noise, with a bump ----------
def material(name, rough=.8, var=.35, scale=.08, bump=.3, bscale=.5, metal=0., glow=0., moss=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value, bs.inputs['Metallic'].default_value = rough, metal
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'c'
    geo = N.new('ShaderNodeNewGeometry')

    def noise(s, detail):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = detail
        L.new(geo.outputs['Position'], n.inputs['Vector']); return n.outputs[0]

    def rng(sock, a, b, lo, hi):
        r = N.new('ShaderNodeMapRange'); L.new(sock, r.inputs[0])
        for k, v in zip((1, 2, 3, 4), (a, b, lo, hi)): r.inputs[k].default_value = v
        return r.outputs[0]
    big = rng(noise(scale, 6), .3, .7, 1 - var, 1 + var)
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; L.new(at.outputs[0], mul.inputs[0]); L.new(big, mul.inputs['Scale'])
    col = mul.outputs[0]
    if moss:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(rng(noise(.045, 8), .5, .66, 0, moss), mx.inputs[0])
        L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (.055, .085, .018, 1); col = mx.outputs[2]
    L.new(col, bs.inputs['Base Color'])
    if glow: L.new(col, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = glow
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 1
    L.new(noise(bscale, 5), bp.inputs['Height']); L.new(bp.outputs[0], bs.inputs['Normal'])
    return m


MAT = dict(stone=material('stone', .85, .30, .10, .55, .55, moss=.45), plaster=material('plaster', .9, .16, .05, .25, .5), wood=material('wood', .6, .3, .2, .35, .9),
           tile=material('tile', .5, .28, .12, .25, .8, moss=.5), glaze=material('glaze', .5, .22, .10, .12, .7), gold=material('gold', .32, .1, .3, .1, 1, metal=.75),
           lacquer=material('lacquer', .35, .15, .1, .1, .6), lamp=material('lamp', .5, .05, .1, 0, .5, glow=1.3), soft=material('soft', .8, .35, .3, .2, .9))
GROUPS = {}


class Batch:
    """Collects shapes, then makes one mesh for each material."""
    def __init__(s, group='all'): s.group, s.d = group, {}

    def add(s, mat, V, F, col, smooth=False, true=False):
        V = np.asarray(V, float).reshape(-1, 3) if true else M(V)
        d = s.d.setdefault((mat, smooth), [[], [], [], 0])
        d[0].append(V); d[1] += [tuple(i + d[3] for i in f) for f in F]; d[2].append(np.broadcast_to(np.asarray(col, float), V.shape)); d[3] += len(V)

    def box(s, mat, a, b, z, col, jitter=0.):
        (a0, a1), (b0, b1), (z0, z1) = a, b, z
        c = np.array(col) * (1 + RNG.uniform(-jitter, jitter))
        s.add(mat, [(x, y, h) for h in (z0, z1) for x, y in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))],
              [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)

    def turn(s, mat, at, prof, col, m=20, axis='z'):
        """A turned shape: prof is a list of (radius, height) in real length."""
        t = np.linspace(0, TAU, m, endpoint=False); c = M(at)[0]; V = []
        u, v = np.array([1, -1, 0]) / R2, np.array([1, 1, 0]) / R2
        e0, e1, e2 = {'z': (u, v, np.array([0, 0, 1.])), 'a': (v, np.array([0, 0, 1.]), u), 'b': (u, np.array([0, 0, 1.]), -v)}[axis]
        for r, h in prof: V.append(c + np.outer(np.cos(t) * r, e0) + np.outer(np.sin(t) * r, e1) + e2 * h)
        n = len(prof)
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        s.add(mat, np.concatenate(V), F + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))], col, True, True)

    def tube(s, mat, P, r, col, m=8):
        P = M(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        ref = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([1, 0, 0.])
        A = np.cross(T, ref); A /= np.linalg.norm(A, axis=1, keepdims=True); D = np.cross(A, T); t = np.linspace(0, TAU, m, endpoint=False); r = np.broadcast_to(r, len(P))
        V = P[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * A[:, None] + np.sin(t)[None, :, None] * D[:, None]); n = len(P)
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        s.add(mat, V, F + [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))], col, True, True)

    def slope(s, mat, surf, rows, col, under, step=8, r=2.6, cap='gold', capcol=(.42, .30, .10)):
        """Round tiles on surf(q, t) with t from 0 (eave) to 1 (ridge). rows: list of (q, t0)."""
        for q, t0 in rows:
            if t0 > .985: continue
            L = np.linalg.norm(M(surf(q, 1)) - M(surf(q, t0))); n = max(1, round(L / step)); ts = np.linspace(t0, 1, n + 1)
            for k in range(n):
                p0, p1 = M(surf(q, ts[k]))[0], M(surf(q, min(1, ts[k + 1] + .02)))[0]
                d = (p1 - p0) / np.linalg.norm(p1 - p0); e = M(surf(q + .5, ts[k]))[0] - M(surf(q - .5, ts[k]))[0]; e -= d * (e @ d); e /= np.linalg.norm(e)
                up = np.cross(e, d); up *= np.sign(up[2]); w = np.linspace(0, math.pi, 7); V = []
                for p, rr in ((p0 + up * .5, r), (p1, r * .84)): V.append(p + np.outer(np.cos(w) * rr, e) + np.outer(np.sin(w) * rr, up))
                F = [(j, j + 1, 8 + j, 7 + j) for j in range(6)] + [tuple(range(7))]
                s.add(mat, np.concatenate(V), F, np.array(col) * RNG.uniform(.72, 1.28), False, True)
                if k == 0 and t0 == 0 and cap:
                    w = np.linspace(0, TAU, 12, endpoint=False); c = p0 + up * .6 - d * .5
                    s.add(cap, c + np.outer(np.cos(w) * r, e) + np.outer(np.sin(w) * r, up), [tuple(range(12))], capcol, False, True)
        qs = sorted(q for q, _ in rows); t0 = dict(rows); ts = np.linspace(0, 1, 9); n = len(ts)
        V = [np.array(surf(q, max(t, t0[q]))) - (0, 0, .4) for q in qs for t in ts]
        s.add(mat, V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(qs) - 1) for j in range(n - 1)], under)

    def lantern(s, at, r):
        a, b, z = at; c = z - 7 - r
        s.tube('wood', [(a, b, z), (a, b, c + r)], .5, (.05, .03, .02), 5)
        for k in range(12):          # segments make the ribs
            t = np.linspace(-1.25, 1.25, 9); w0, w1 = k * TAU / 12, (k + 1) * TAU / 12; o = M((a, b, c))[0]; V = []
            for w, q in ((w0, .95), ((w0 + w1) / 2, 1.06), (w1, .95)): V += [o + np.array([math.cos(w) * math.cos(x) * r * q, math.sin(w) * math.cos(x) * r * q, math.sin(x) * r * .95]) for x in t]
            s.add('lamp', V, [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(2) for j in range(8)], (.50, .022, .010), True, True)
        for h in (r * .92, -r * .92): s.turn('gold', (a, b, c + h), [(r * .45, -1), (r * .45, 1)], (.75, .48, .12), 12)
        s.tube('lacquer', [(a, b, c - r), (a, b, c - r - 8)], [.9, 1.5], (.45, .02, .01), 7)

    def out(s):
        for (mat, smooth), (V, F, C, n) in s.d.items():
            me = bpy.data.meshes.new(mat); me.from_pydata(np.concatenate(V).tolist(), [], F)
            me.polygons.foreach_set('use_smooth', [smooth] * len(F)); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c = np.ones((n, 4)); c[:, :3] = np.concatenate(C); at.data.foreach_set('color', c.ravel())
            me.materials.append(MAT[mat]); o = bpy.data.objects.new(mat, me); SC.collection.objects.link(o); GROUPS.setdefault(s.group, []).append(o)


# ---------- light, camera, render ----------
def setup(w, h):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); SC.collection.objects.link(cam); SC.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.data.clip_end = 9000
    cam.rotation_euler = (math.radians(60), 0, 0); c = np.array([w / 2, -h, 0]) + 3000 * np.array([0, -math.cos(math.pi / 6), .5]); cam.location = c
    for d, e, size, col in (((-1, -.75, 1.25), 4.6, 3, (1, .93, .80)), ((1, -1, .8), .7, 40, (.70, .82, 1))):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.angle, l.color = e, math.radians(size), col; o = bpy.data.objects.new('sun', l); SC.collection.objects.link(o)
        from mathutils import Vector
        o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; SC.world = wd; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.60, .72, .95, 1); bg.inputs[1].default_value = .55
    r = SC.render; r.engine = 'CYCLES'; SC.cycles.samples = SAMPLES; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 4; r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = w * SS, h * SS, 100; SC.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'


def shot(name, w, h, show):
    for g, L in GROUPS.items():
        for o in L: o.visible_camera = g in show
    p = OUT / f'{name}.png'; SC.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(p)); a = np.empty(w * SS * h * SS * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h * SS, w * SS, 4)[::-1].copy()
    a[..., :3] *= a[..., 3:]; a = a.reshape(h, SS, w, SS, 4).mean((1, 3)); al = np.maximum(a[..., 3:], 1e-4); rgb = a[..., :3] / al
    pad = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); blur = sum(pad[1 + y:h + 1 + y, 1 + x:w + 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)); rgb = rgb + .45 * (rgb - blur[..., :3] / np.maximum(blur[..., 3:], 1e-4))
    return np.concatenate([np.clip(rgb, 0, 1), a[..., 3:]], -1) * 255


def save(rid, k, im, W, H):
    full = np.zeros((H, W, 4)); full[:im.shape[0], :im.shape[1]] = im; full = np.clip(full.round(), 0, 255).astype(np.uint8); p = OUT / rid; p.mkdir(parents=True, exist_ok=True)
    ck = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    (p / f'frame_{k:03}.png').write_bytes(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)) + ck(b'IDAT', zlib.compress(np.concatenate([np.zeros((H, 1), np.uint8), full.reshape(H, -1)], 1).tobytes(), 6)) + ck(b'IEND', b''))


def cut(im, x, y, w, h):     # a part of the picture; outside of it there is nothing
    out = np.zeros((h, w, 4)); part = im[y:y + h, x:x + w]; out[:part.shape[0], :part.shape[1]] = part; return out


WOOD, DARK, STONE, PLASTER, BRICK, SLATE = (.20, .085, .035), (.07, .035, .02), (.25, .235, .19), (.50, .45, .36), (.19, .165, .13), (.075, .083, .095)


# ---------- the house ----------
def house():
    ORG[:] = [141.5, 318]; g = Batch(); W, H = 640, 366
    # a wall along a (at b = c) or along b (at a = c), with openings (from, to, bottom, top)
    def part(ax, c, u, z, mat, col, d=0., th=3, j=0.):
        # d moves the part towards the viewer side of the wall
        if ax == 'a': g.box(mat, u, (c - d, c - d + th), z, col, j)
        else: g.box(mat, (c + d - th, c + d), u, z, col, j)

    def bricks(ax, c, u0, u1, z0, z1, holes=()):
        z, row = z0, 0
        while z < z1 - .5:
            u = u0 - (row % 2) * 4
            while u < u1:
                a, b = max(u, u0), min(u + 7.4, u1)
                if b - a > .8 and not any(a < h[1] and b > h[0] for h in holes): part(ax, c, (a, b), (z, z + 4.1), 'stone', BRICK, RNG.uniform(.2, .8), 3, .3)
                u += 8
            z += 4.8; row += 1

    def wall(ax, c, u0, u1, z1, holes):
        part(ax, c, (u0, u1), (6, 36), 'stone', (.13, .12, .105), -.4, 3) if not holes else [part(ax, c, (a, b), (6, 36), 'stone', (.13, .12, .105), -.4, 3) for a, b in gaps(u0, u1, [h for h in holes if h[2] < 36])]
        bricks(ax, c, u0, u1, 6, 36, [h for h in holes if h[2] < 36])
        for a, b in gaps(u0, u1, holes): part(ax, c, (a, b), (36, z1), 'plaster', PLASTER)
        for h in holes: part(ax, c, h[:2], (h[3], z1), 'plaster', PLASTER); h[2] > 36 and part(ax, c, h[:2], (36, h[2]), 'plaster', PLASTER)
        part(ax, c, (u0, u1), (36, 39), 'wood', WOOD, 1)

    def gaps(u0, u1, holes):
        x, o = u0, []
        for h in sorted(holes):
            if h[0] > x: o.append((x, h[0]))
            x = h[1]
        return o + ([(x, u1)] if x < u1 else [])

    def frame(ax, c, h, w=2.2):
        a, b, z0, z1 = h
        for u, z in (((a - w, a), (z0, z1 + w)), ((b, b + w), (z0, z1 + w)), ((a - w, b + w), (z1, z1 + w * 1.3)), ((a - w, b + w), (z0 - w, z0))): part(ax, c, u, z, 'wood', WOOD, 1.6, 4)

    def window(ax, c, h):
        frame(ax, c, h); a, b, z0, z1 = h; part(ax, c, (a, b), (z0, z1), 'lamp', (.40, .22, .07), -1.5, 1)
        n = max(2, round((b - a) / 5))
        for k in range(1, n): u = a + (b - a) * k / n; part(ax, c, (u - .45, u + .45), (z0, z1), 'wood', WOOD, .3, 1.4)
        for f in (.18, .36, .64, .82): z = z0 + (z1 - z0) * f; part(ax, c, (a, b), (z - .6, z + .6), 'wood', WOOD, .3, 1.4)
        m = (a + b) / 2; part(ax, c, (m - 1, m + 1), (z0, z1), 'wood', WOOD, .6, 1.8)

    def door(ax, c, h):
        frame(ax, c, h); a, b, z0, z1 = h; part(ax, c, (a - 1, b + 1), (z0, z1), 'lamp', (.17, .075, .02), -20, 1); part(ax, c, (a, b), (5.6, 6.4), 'wood', (.16, .09, .05), 0, 20)
        for u in (a, b): (g.box('plaster', (u - .4, u + .4), (c, c + 20), (z0, z1), (.22, .14, .08)) if ax == 'a' else g.box('plaster', (c - 20, c), (u - .4, u + .4), (z0, z1), (.22, .14, .08)))
        lw = (b - a) * .27
        for u0, u1, red in ((a, a + lw, 1), (b - lw, b, 1)):
            part(ax, c, (u0, u1), (z0, z1), 'wood', (.24, .10, .04), 0, 1.6)
            for q0, q1 in ((.05, .42), (.50, .94)): zz = (z0 + (z1 - z0) * q0, z0 + (z1 - z0) * q1); part(ax, c, (u0 + 1.4, u1 - 1.4), zz, 'wood', DARK if q0 > .4 else (.15, .06, .025), .5, 1)
            for f in (.62, .72, .82): z = z0 + (z1 - z0) * f; part(ax, c, (u0 + 1.4, u1 - 1.4), (z - .5, z + .5), 'wood', WOOD, 1, 1)
        for u in (a - 6.4, b + 6.4):                       # red paper strips beside the door
            part(ax, c, (u - 2.1, u + 2.1), (z0 + 34, z1 - 4), 'lacquer', (.42, .018, .012), 1.2, 1)
            for k in range(5): z = z1 - 10 - k * 7.4; part(ax, c, (u - 1.1, u + 1.1), (z - 2, z + 2), 'gold', (.75, .48, .12), 1.6, 1)

    # stone floor and step
    g.box('stone', (-133, -2), (-2, 249), (0, 5), STONE); g.box('stone', (-3, 208), (118, 249), (0, 5), STONE)
    for k in range(11): g.box('stone', (-27 + .3, -2), (k * 11 - 1, k * 11 + 9.6), (4, 6.2), STONE, .2)
    for k in range(19): g.box('stone', (k * 11 - 2, k * 11 + 8.6), (118, 141), (4, 6.2), STONE, .2)
    zr, ze, ra, rb = 184, 100, -65, 181
    # walls
    round_w = (-92, -66, 66, 92)
    wall('a', 0, -131, -27, 104, [round_w]); window('a', 0, round_w)
    A_d, A_w = (72, 104, 6, 80), (16, 52, 46, 80)
    wall('b', -27, 0, 141, 122, [A_w, A_d]); window('b', -27, A_w); door('b', -27, A_d)
    B1, Bd, B2 = (-14, 28, 46, 82), (56, 108, 6, 82), (138, 184, 46, 82)
    wall('a', 141, -27, 206, 122, [B1, Bd, B2]); window('a', 141, B1); door('a', 141, Bd); window('a', 141, B2)
    wall('b', 206, 141, 247, 104, [(178, 208, 58, 84)]); window('b', 206, (178, 208, 58, 84))
    # gable ends with a timber frame
    for tri, ax in ((((-131, 0, 100), (-27 + 28, 0, 100), (ra, 0, zr - 4)), 'a'), (((206, 118, 100), (206, 247, 100), (206, rb, zr - 4)), 'b')):
        g.add('plaster', tri, [(0, 1, 2)], PLASTER)
    part('a', 0, (-131, 1), (99, 104), 'wood', WOOD, 1.5, 4); part('a', 0, (ra - 2, ra + 2), (104, zr - 6), 'wood', WOOD, 1.2, 3); part('a', 0, (ra - 34, ra + 34), (136, 140), 'wood', WOOD, 1.2, 3)
    part('b', 206, (118, 247), (99, 104), 'wood', WOOD, 1.5, 4); part('b', 206, (rb - 2, rb + 2), (104, zr - 6), 'wood', WOOD, 1.2, 3); part('b', 206, (rb - 34, rb + 34), (136, 140), 'wood', WOOD, 1.2, 3)
    # porch posts on stone feet, beams and brackets
    posts = [(-5, 3), (-5, 60), (-5, 121), (50, 121), (112, 121), (160, 121), (203, 121)]
    for a, b in posts:
        g.turn('stone', (a, b, 5), [(5, 0), (5.6, 2.5), (4.4, 6)], STONE, 16); g.turn('wood', (a, b, 11), [(3.1, 0), (2.9, 92)], (.30, .055, .028), 16)
    g.box('wood', (-7, -3), (0, 122), (94, 101), WOOD); g.box('wood', (-7, 205), (119, 123), (94, 101), WOOD)
    for a, b in posts:
        for k in (1, 2): g.box('wood', (a - 3 - 4 * (b > 100) * k, a + 3 + 4 * (b > 100) * k), (b - 2 - 4 * (b < 100) * k, b + 2 + 4 * (b < 100) * k), (91 - 0 + 3 * k - 6, 91 + 3 * k - 3), (.24, .10, .05))
    # roofs, with a small sag
    sag = lambda t: -7 * math.sin(math.pi * t) * (1 - .25 * t)
    ea, eb, el, ek = 9, 104, -134, 258
    sA = lambda q, t: (ea + (ra - ea) * t, q, ze + (zr - ze) * t + sag(t)); sB = lambda q, t: (q, eb + (rb - eb) * t, ze + (zr - ze) * t + sag(t))
    sL = lambda q, t: (el + (ra - el) * t, q, ze + (zr - ze) * t + sag(t)); sK = lambda q, t: (q, ek + (rb - ek) * t, ze + (zr - ze) * t + sag(t))
    step = 4.6; blue, under = SLATE, (.035, .04, .05)
    g.slope('tile', sA, [(q, max(0, (q - eb) / (rb - eb))) for q in np.arange(-6, rb, step)], blue, under)
    g.slope('tile', sB, [(q, max(0, (ea - q) / (ea - ra))) for q in np.arange(ra + 1, 216, step)], blue, under)
    g.slope('tile', sL, [(q, 0) for q in np.arange(-6, rb, step)], blue, under)
    g.slope('tile', sK, [(q, 0) for q in np.arange(ra, 216, step)], blue, under)
    # ridges: a raised band with round caps, ends that turn up, and barge boards
    def ridge(p, q, ends=(1, 1), n=60):
        P = np.linspace(p, q, n); u = np.linspace(0, 1, n); lift = 9 * (ends[0] * np.clip(1 - u / .16, 0, 1) ** 2 + ends[1] * np.clip(1 - (1 - u) / .16, 0, 1) ** 2); P[:, 2] += 2 + lift
        g.tube('tile', P, 3.4, (.10, .11, .13), 8); P[:, 2] += 4.6; g.tube('tile', P, 2.2, (.15, .16, .18), 8)
        for k in range(0, n, 3): g.turn('tile', P[k], [(2.9, -1), (2.9, 1)], (.18, .19, .21), 10, 'b' if abs(q[1] - p[1]) > 1 else 'a')
        for e, k in zip(ends, (0, -1)): e and g.turn('gold', P[k] + (0, 0, 3), [(.4, -2), (2.6, 0), (2.2, 2.5), (.4, 5)], (.42, .30, .12), 12)
    ridge((ra, -7, zr), (ra, rb, zr), (1, 0)); ridge((ra, rb, zr), (217, rb, zr), (0, 1))
    for f, q in ((sA, -7.5), (sL, -7.5), (sB, 217), (sK, 217)): g.tube('wood', [np.array(f(q, t)) - (0, 0, 1.5) for t in np.linspace(0, 1, 14)], 2.4, WOOD, 6)
    g.tube('tile', [np.array(sA(min(eb + (rb - eb) * t, rb), t)) + (0, 0, 1) for t in np.linspace(0, 1, 14)], 2.4, (.05, .055, .065), 6)
    # chimney
    for k in range(8): g.box('stone', (-98, -84), (122, 136), (156 + k * 6, 161.4 + k * 6), BRICK, .15)
    g.box('stone', (-100, -82), (120, 138), (204, 208), STONE); g.box('stone', (-95, -87), (125, 133), (208, 209), (.02, .02, .02))
    # corn, chilli and garlic that dry below the beam
    for a, b, col in ((8, 119, (.62, .33, .035)), (15, 119, (.40, .02, .012)), (22, 119, (.62, .33, .035)), (176, 119, (.40, .02, .012)), (183, 119, (.60, .54, .42)), (-3, 22, (.40, .02, .012)), (-3, 29, (.62, .33, .035))):
        for k in range(9):
            for j in range(3): t = j * TAU / 3 + k; w = 2.0 * (1 - .06 * k); g.turn('soft', (a + math.cos(t) * w, b + math.sin(t) * w, 91 - k * 3), [(.3, -2), (1.5, -.6), (1.2, 1), (.3, 2)], np.array(col) * RNG.uniform(.75, 1.25), 7)
    for a, b in ((50, 117), (112, 117), (-1, 60)): g.lantern((a, b, 96), 7.5)
    g.out(); setup(W, H); im = shot('house', W, H, ('all',))
    for k, x in enumerate((0, 142, 258, 471)): save('bl-tap-hoa', k, cut(im, x, 0, (142, 116, 213, W - 471)[k], H), 272, 366)
    yy, xx = np.mgrid[0:176, 0:272] + .5                  # the fifth frame is a flat black floor
    P = ((1, 58), (114, 1), (270, 95), (194, 175)); ins = np.ones(xx.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): ins &= (x1 - x0) * (yy - y0) - (y1 - y0) * (xx - x0) >= 0
    save('bl-tap-hoa', 4, np.stack([xx * 0, xx * 0, xx * 0, ins * 255.], -1), 272, 366)


# ---------- the gate ----------
def gate():
    ORG[:] = [65, 397]; lo, up = Batch('lo'), Batch('up'); W, H = 480, 590
    post = [(0, 100, 292), (80, 100, 372), (221, 100, 372), (304, 125, 292)]; G2, RED = (.215, .20, .16), (.30, .022, .014)
    for a, zc, top in post:
        lo.box('stone', (a - 9, a + 9), (-43, 43), (0, 7), STONE); lo.box('stone', (a - 8, a + 8), (-41, 41), (7, 18), G2); lo.box('stone', (a - 9, a + 9), (-42, 42), (18, 22), STONE)
        for k in range(-3, 4): lo.box('stone', (a - 8.7, a + 8.7), (k * 12 - 4.6, k * 12 + 4.6), (9, 16), (.21, .20, .185), .12)
        for sd in (-1, 1):                                # drum stones on both sides
            b = sd * 25; lo.box('stone', (a - 5, a + 5), (b - 9, b + 9), (22, 28), STONE)
            lo.turn('stone', (a, b, 42), [(10, -8), (13, -7), (14.5, -5), (14.5, 5), (13, 7), (10, 8)], STONE, 28, 'a'); lo.turn('stone', (a, b, 42), [(4, -9.4), (6, -8), (6, 8), (4, 9.4)], (.36, .34, .30), 18, 'a')
            for k in range(9): t = k * TAU / 9; lo.turn('stone', (a, b + math.cos(t) * 10.5 / R2, 42 + math.sin(t) * 10.5), [(1.3, -8.4), (1.3, 8.4)], (.36, .34, .30), 8, 'a')
            lo.box('stone', (a - 3.5, a + 3.5), (min(sd * 7, sd * 16), max(sd * 7, sd * 16)), (22, 66), G2)
            lo.turn('stone', (a, sd * 12, 66), [(5, -3), (6, 0), (4, 4), (1, 6)], STONE, 14)
        for g, z0, z1 in ((lo, 22, zc + 3), (up, zc, top)):
            g.box('stone', (a - 6, a + 6), (-6, 6), (z0, z1), G2)
            for sa in (-1, 1):
                for sb in (-1, 1): g.box('stone', (a + sa * 6 - 1.3, a + sa * 6 + 1.3), (sb * 6 - 1.3, sb * 6 + 1.3), (z0, z1), STONE)
        up.box('stone', (a - 8, a + 8), (-8, 8), (140, 145), STONE); up.box('stone', (a - 7.4, a + 7.4), (-7.4, 7.4), (145, 148), G2)
        for k in range(3):                                # a carved cloud on the front of each post
            up.turn('stone', (a + (k - 1) * 2.6, -6.6, 156 + abs(k - 1) * -3), [(2.6, 0), (1.6, 1.4)], (.40, .38, .33), 12, 'b')
    def beam(a0, a1, z0, z1, t=5, col=None):
        up.box('stone', (a0, a1), (-t, t), (z0, z1), col or G2); up.box('stone', (a0, a1), (-t - .8, t + .8), (z1 - 1.6, z1), STONE); up.box('stone', (a0, a1), (-t - .8, t + .8), (z0, z0 + 1.6), STONE)
        n = max(2, round((a1 - a0) / 15))
        for k in range(n):
            x = a0 + (a1 - a0) * (k + .5) / n; up.turn('stone', (x, -t, (z0 + z1) / 2), [(3.4, 0), (3.4, .8), (2, 1.6)], (.40, .38, .33), 14, 'b')
            for d in (-4, 4): up.turn('stone', (x + d, -t, (z0 + z1) / 2), [(1.7, 0), (1, 1.2)], (.38, .36, .31), 10, 'b')
    def board(a0, a1, z0, z1, text, size):
        up.box('lacquer', (a0, a1), (-3, 3), (z0, z1), RED)
        for u, z in (((a0, a1), (z0, z0 + 1.8)), ((a0, a1), (z1 - 1.8, z1)), ((a0, a0 + 1.5), (z0, z1)), ((a1 - 1.5, a1), (z0, z1))): up.box('gold', u, (-4.4, -3), z, (.72, .46, .12))
        for k, ch in enumerate(text):
            c = bpy.data.curves.new('t', 'FONT'); c.body, c.size, c.extrude, c.align_x, c.align_y = ch, size, .8, 'CENTER', 'CENTER'
            f = next((p for p in ('/System/Library/Fonts/STHeiti Medium.ttc', 'C:/Windows/Fonts/simhei.ttf', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if Path(p).exists()), None)
            if f: c.font = bpy.data.fonts.load(f)
            c.offset = .35; m = MAT['gold'].copy(); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .25; c.materials.append(m)
            for n in m.node_tree.nodes:
                if n.type == 'VERTEX_COLOR':
                    for l in list(n.outputs[0].links): s = l.to_socket; m.node_tree.links.remove(l); s.default_value = (.95, .62, .16)
            o = bpy.data.objects.new('t', c); SC.collection.objects.link(o); GROUPS.setdefault('up', []).append(o)
            from mathutils import Matrix
            x = a0 + (a1 - a0) * (k + .5) / len(text); q = M((x, -4, (z0 + z1) / 2))[0]
            o.matrix_world = Matrix(((1 / R2, 0, -1 / R2, q[0]), (-1 / R2, 0, -1 / R2, q[1]), (0, 1, 0, q[2]), (0, 0, 0, 1)))
    def roof(a0, a1, bh, z0, zr, step=4.3):
        L = a1 - a0; mid = (a0 + a1) / 2
        lift = lambda q, t: 9 * (abs(q - mid) / (L / 2)) ** 5 * (1 - t) - 4 * math.sin(math.pi * t)
        for sd in (-1, 1):
            f = lambda q, t, sd=sd: (q, sd * bh * (1 - t), z0 + (zr - z0) * t + lift(q, t))
            up.slope('glaze', f, [(q, 0) for q in np.linspace(a0, a1, round(L / step) + 1)], (.035, .125, .085), (.015, .05, .035), 7, 2.4)
            up.tube('wood', [np.array(f(q, 0)) - (0, -sd * 1.5, 2.6) for q in np.linspace(a0, a1, 24)], 1.8, (.26, .03, .02), 6)
            for q in (a0, a1): up.tube('glaze', [np.array(f(q, t)) + (0, 0, 1.5) for t in np.linspace(0, 1, 9)], 2.6, (.05, .16, .11), 8)
        P = np.array([(q, 0, zr + 3 + 8 * (abs(q - mid) / (L / 2)) ** 6) for q in np.linspace(a0, a1, 40)]); up.tube('glaze', P, 3.4, (.05, .16, .11), 8); P[:, 2] += 4.4; up.tube('gold', P, 1.5, (.55, .36, .10), 8)
        for q in (a0, a1): up.tube('glaze', [(q, 0, zr + 10), (q + (4 if q < mid else -4), 0, zr + 19), (q + (9 if q < mid else -9), 0, zr + 17)], [3.2, 2.2, .8], (.05, .16, .11), 8)
        up.turn('gold', (mid, 0, zr + 7), [(3, 0), (4.6, 3), (3, 6), (1.6, 8), (3, 10.5), (.5, 16)], (.72, .46, .12), 14)
        up.box('wood', (a0 + 5, a1 - 5), (-bh * .45, bh * .45), (z0 - 6, z0 + 4), (.12, .05, .03))
    def brackets(a0, a1, z, bh):
        n = max(3, round((a1 - a0) / 15))
        for k in range(n):
            x = a0 + (a1 - a0) * (k + .5) / n; col = ((.04, .13, .12), (.26, .03, .02))[k % 2]
            for j in range(3): w = 2.2 + 1.7 * j; up.box('wood', (x - w, x + w), (-4 - j * bh * .17, 4 + j * bh * .17), (z + j * 5, z + 3.6 + j * 5), col); up.box('gold', (x - w, x + w), (-4.5 - j * bh * .17, -4 - j * bh * .17), (z + 2.6 + j * 5, z + 3.6 + j * 5), (.6, .4, .1))
    for a0, a1 in ((6, 74), (227, 298)):
        beam(a0, a1, 188, 200); board(a0, a1, 202, 226, '安康' if a0 < 100 else '和乐', 19); beam(a0, a1, 228, 240); brackets(a0 - 6, a1 + 4, 240, 17)
    roof(-9, 72, 17, 260, 286); roof(229, 314, 17, 260, 286)
    beam(86, 215, 206, 220); board(86, 215, 262, 304, '平太下天', 34); beam(86, 215, 248, 260); beam(86, 215, 306, 320)
    for k in range(9):                                    # open stone lattice between the two lower beams
        x = 86 + 129 * (k + .5) / 9; up.box('stone', (x - 1.2, x + 1.2), (-2, 2), (220, 248), G2); up.turn('stone', (x, -2, 234), [(6, 0), (6, 2.4), (4.4, 3)], (.36, .34, .30), 16, 'b')
    brackets(80, 221, 320, 25); roof(70, 231, 25, 342, 382)
    for a, zc, _ in post:                                 # carved corner pieces below the beams
        for sd in (-1, 1):
            if (a == 0 and sd < 0) or (a == 304 and sd > 0): continue
            zt = 206 if (a, sd) in ((80, 1), (221, -1)) else 188
            for k in range(5): up.box('stone', tuple(sorted((a + sd * 6, a + sd * (24 - k * 4)))), (-3, 3), (zt - 4 - k * 4.4, zt - k * 4.4), STONE, .08)
    for a, z, r in ((40, 188, 8), (262, 188, 8), (124, 206, 10), (177, 206, 10)): up.lantern((a, -2, z), r)
    lo.out(); up.out(); setup(W, H); U, Lw = shot('gate_up', W, H, ('up',)), shot('gate_lo', W, H, ('lo',))
    for k, (x, w) in enumerate(((36, 100), (136, 140), (276, 75), (351, 129))): save('bl-cong-dinh', k, cut(U, x, 9, w, 440), 140, 440)
    yy, xx = np.mgrid[0:H, 0:W] + .5; app = ((xx - 65) + 2 * (yy - 397)) / 2; free = np.ones((H, W), bool)
    for k, ((a, _, _), (x, y), w1, h) in enumerate(zip(post, ((8, 287), (90, 325), (228, 394), (310, 433)), (95, 96, 97, 95), (151, 151, 151, 150))):
        mine = free & (xx - 65 - a < 61) & (app - a < 14); free &= ~mine; P = Lw * mine[..., None]; lost = (P[..., 3] > 40).sum(); wf = (21, 20, 21, 21)[k]
        f0, f1 = cut(P, x, y, wf, h), cut(P, x + wf, y, w1, h); print('LOST', k + 1, lost - (f0[..., 3] > 40).sum() - (f1[..., 3] > 40).sum())
        save(f'bl-cong-chan-{k + 1}', 0, f0, w1, h); save(f'bl-cong-chan-{k + 1}', 1, f1, w1, h)
    print('LOST top', (U[..., 3] > 40).sum() - (U[9:449, 36:480, 3] > 40).sum())


OUT.mkdir(parents=True, exist_ok=True)
{'house': house, 'gate': gate}[WHAT]()
