"""What stands around the old brick yard: the white wall, the drum and the two stone lions, as own models. No pixel of the
original art is used. From the original files come only the footprint, the cut into pieces, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P ya-men-wai.py -- OUT_FOLDER [samples] [resource ids]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
import runpy, sys, zlib
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
import build3d
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], SAMPLES, ONLY = Path(argv[0]).resolve(), int(argv[1]) if len(argv) > 1 else 40, argv[2:]
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib')
W, H = 200, 240
MAT.update(tile=material('tile', .85, .38, .42, .9, moss=.30, dirt=.7, streak=.2), lacquer=material('lacquer', .6, .4, .35, .5, streak=.25, crack=.5, dirt=.6), wall=material('wall', var=.26, grain=.34, bump=.6, streak=.06, crack=.25, peel=.10, dirt=.7), carved=material('carved', var=.4, grain=.4, bump=.8, moss=.30, streak=.4, dirt=.95))
STONE, STONE2, WALL, TILE, CAP, RED, WOOD = (.30, .29, .26), (.12, .115, .105), (.44, .375, .27), (.092, .096, .126), (.27, .235, .175), (.200, .020, .018), (.105, .064, .044)


def clear():
    GROUPS.clear()
    for o in [o for o in SC.objects if o.type == 'MESH' and o is not GROUND]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)


def light(high, soft): s = SUN; s.data.angle = math.radians(soft); s.rotation_euler = Vector((-1, -.55, high)).to_track_quat('Z', 'Y').to_euler()


def tone(rid, ims):
    """The mean colour of the original and a similar contrast, over the solid pixels."""
    src = A['load'](A['original'](A['res'](rid))); o = np.concatenate([[p for p in src['frame'](k)[4] if p and p[3] > 200] for k in range(src['n'])]).astype(float)[:, :3]
    n = np.concatenate([i[(i[..., 3] > 200) & (i[..., :3].max(-1) > 7)][:, :3] for i in ims]); gam = np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .75, 1.35); adj = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam; k = o.mean(0) / adj(n).mean(0)
    print('TONE', rid, 'old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(float(gam), 2), 'gain', k.round(2)); w, h = src['size']
    for f, i in enumerate(ims): i = i.copy(); i[..., :3] = np.clip(adj(i[..., :3]) * k, 0, 255); save(rid, f, i[:h, :w], w, h)


def wall(rid):
    """One period is 128 long. The wall runs along a (135) or along b (45). Things repeat, and the picture is blended over the joint."""
    ax = 'a' if rid.endswith('135') else 'b'; ORG[:] = [0, 124] if ax == 'a' else [0, 188 + 44]; GROUND.hide_render = True; light(1.15, 4)

    def model(lo, hi):
        clear(); g = Batch(); s = -1 if ax == 'a' else 1      # the side that we see: -b, or +a
        def box(mat, u, v, z, col, seed, j=0., bent=0.):
            u = (max(u[0], lo), min(u[1], hi))
            if u[1] - u[0] < .4: return
            build3d.RNG = np.random.default_rng(seed); v = tuple(sorted(s * x for x in v)); g.box(mat, *((u, v) if ax == 'a' else (v, u)), z, col, j, bent)
        P = lambda u, v, z: (u, s * v, z) if ax == 'a' else (s * v, u, z)
        box('wall', (lo, hi), (-12, 0), (0, 118), WALL, 1); box('stone', (lo - 2, hi + 2), (-13.5, 1.4), (0, 14), STONE2, 2)
        for r in range(2):                                      # stone foot
            for k in range(-8, 24): n = 16; w = 128 / n; j = k % n; box('stone', (k * w + r * 4 + .2, (k + 1) * w + r * 4 - .2), (-14, 2 + .5 * math.sin(j * 5 + r * 2)), (r * 7 + .2, r * 7 + 6.8), STONE2, (7, r, j), .35, .3)
        ov = 5 if lo > -30 or hi < 150 else 0; n = 27; w = 128 / n
        for k in range(-14, 48):                                # small dark tiles on both slopes, and a pale cap
            j, u = k % n, (k + .5) * w
            if not lo - ov <= u <= hi + ov: continue
            R = np.random.default_rng((9, j)); c0 = np.array(TILE) * R.uniform(.55, 1.5) * R.uniform(.92, 1.08, 3)
            for sd in (1, -1):
                for r in range(4):
                    if R.random() < .04: continue               # a lost tile
                    c = c0 * R.uniform(.7, 1.3); c = np.array((.13, .115, .080)) * R.uniform(.7, 1.3) if R.random() < .15 else c; t0, t1 = r / 4, (r + 1.25) / 4; q = lambda t: (-6 + sd * (14 * (1 - min(t, 1)) + .5), 113 + 15 * t); a, b = q(t0), q(t1); build3d.RNG = np.random.default_rng((8, j, r)); g.tube('tile', [P(u + R.normal(0, .2), a[0], a[1] + 1.6), P(u, b[0], b[1] + .4)], (1.95, 1.75), c, 7)
        for sd in (1, -1): v = tuple(sorted((-6 + sd * 14, -6))); V = [P(x, y, z) for x in (lo - ov, hi + ov) for y, z in ((-6 + sd * 14.5, 112), (-6, 128))]; g.add('dark', V, [(0, 1, 3, 2)], (.022, .022, .026), False, False)
        for k in range(-6, 18): j, w = k % 12, 128 / 12; z = 127 + .5 * math.sin(j * 7); box('stone', (k * w + .12, (k + 1) * w - .12), (-9.6, -2.4), (z - 1, z + 6.6), CAP, (5, j), .25, .5)
        if ov:                                                   # the free end: a small verge of pale stone
            e = lo - ov if lo > -30 else hi + ov
            for sd in (1, -1): g.tube('stone', [P(e, -6 + sd * 15, 114), P(e, -6, 129)], 2.4, CAP, 7, .1)
        g.out(); return shot(f'{rid}-{lo}', W, H, sharp=.55, grain=.045)
    full = model(-70, 230); end = model(41, 230) if ax == 'a' else model(-70, 91); dy, up = (64, 0) if ax == 'a' else (-64, 44); at = lambda im, x, y: cut(np.pad(im, ((64, 64), (0, 0), (0, 0))), x, y + 64 + up, 128, 191)
    def blend(a, b, k): al = a[..., 3:] * (1 - k) + b[..., 3:] * k; return np.concatenate([(a[..., :3] * a[..., 3:] * (1 - k) + b[..., :3] * b[..., 3:] * k) / np.maximum(al, 1e-6), al], -1)
    x = np.arange(128)[None, :, None] + .5; smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    f0 = blend(at(full, 0, 0), at(full, 128, dy), smooth(1 - x / 44))   # its left end is the continuation of its right end
    if ax == 'a': nxt = np.zeros_like(f0); nxt[:159, :64] = f0[32:, 64:]; k = smooth((x - 34) / 28); f1, f2 = blend(f0, nxt, k), blend(at(end, 0, 0), nxt, smooth((x - 48) / 15)); f1[:, 64:] = f2[:, 64:] = 0
    else:
        half, e = np.zeros_like(f0), np.zeros_like(f0); half[:, :64] = f0[:, 64:]; e[:, :64] = at(end, 0, 0)[:, 64:]; prev = np.zeros_like(f0); prev[:159, :64] = f0[32:, :64]; f1, f2 = blend(half, prev, smooth(1 - x / 28)), blend(e, prev, smooth(1 - x / 15)); f1[:, 64:] = f2[:, 64:] = 0
    x0, y0 = A['load'](A['original'](A['res'](rid)))['frame'](2)[2:4]; print('OUTSIDE', rid, int((f2[:y0, :, 3] > 40).sum() + (f2[:, :x0, 3] > 40).sum())); f2[:y0] = 0; f2[:, :x0] = 0   # the top left corner of the end piece must stay
    tone(rid, [f0, f1, f2])


def prop(rid, make, split, w, h):
    build3d.RNG = np.random.default_rng(zlib.crc32(rid.encode())); clear(); GROUND.hide_render = False; light(2.3, 10); g = Batch(); make(g); g.out(); a = shot(rid, W, H, sharp=.6, grain=.04)[:h, :w]
    dark = a[..., :3].max(-1) < 8; yy, xx = np.mgrid[0:h, 0:w] + .5; edge = np.clip(np.minimum.reduce([(w - xx) / 12, (h - yy) / 5 + .1, xx / 5 + .2]), 0, 1); a[..., 3] = np.where(dark, np.clip(a[..., 3] - 30, 0, 255) * edge * .75, a[..., 3])
    tone(rid, [cut(a, 0, 0, split, h), cut(a, split, 0, w - split, h)])


def drum(g):
    ORG[:] = [30, 126]; c = (-13, 14)
    legs = [(sa, sb) for sa in (-1, 1) for sb in (-1, 1)]; at = lambda sa, sb, z: (c[0] + sa * (13 - 4.5 * z / 92), c[1] + sb * (13 - 4.0 * z / 92), z)
    for sa, sb in legs: P = [at(sa, sb, z) for z in (0, 30, 60, 90)]; g.tube('wood', P, (3.5, 3.3, 3.2, 3.0), WOOD, 6, .05)
    for z in (34, 77):
        for s in (-1, 1): g.tube('wood', [at(s, -1, z), at(s, 1, z)], 2.0, WOOD, 6, .06); g.tube('wood', [at(-1, s, z + 3), at(1, s, z + 3)], 2.0, WOOD, 6, .06)
    prof = [(16.5, -25), (18.4, -20), (20.6, -10), (21.2, 0), (20.6, 10), (18.4, 20), (16.5, 25)]; m = (c[0] + 2, c[1] + 1, 103); g.turn('lacquer', m, prof, RED, 30, 'b')
    for h in (-24.2, 24.2): g.turn('wood', (m[0], m[1] + h / R2, m[2]), [(17.6, -1.4), (18.2, 0), (17.6, 1.4)], (.17, .10, .055), 30, 'b')
    g.turn('wood', (m[0], m[1] - 18.1, m[2]), [(16.2, 0), (15.6, .7)], (.155, .100, .062), 30, 'b')
    for k in range(20): t = k * TAU / 20; g.turn('stone', (m[0] + 18.7 * math.cos(t) / R2, m[1] - 15.4, m[2] + 18.7 * math.sin(t)), [(1.0, 0), (.4, 1.0)], (.30, .24, .12), 7, 'b')
    for sa in (-1, 1):                                          # a low stool with the stick
        for sb in (-1, 1): g.tube('wood', [(9 + sa * 7, 15 + sb * 7, 0), (9 + sa * 5.6, 15 + sb * 5.6, 24)], 2.2, WOOD, 6, .06)
    for k in range(3): g.box('wood', (1 + k * 5.4, 6 + k * 5.4), (6.5, 23.5), (24, 27 + RNG.uniform(-.3, .4)), WOOD, .3, .4)
    g.tube('wood', [(5, 12, 28.5), (13, 19, 29)], (1.0, 1.2), (.32, .16, .06), 6); g.turn('wood', (5, 12, 26.6), [(1.2, 0), (2.4, 1.5), (2.2, 3), (.9, 4)], (.40, .27, .14), 10)


def lion(turn, young):
    def make(g):
        ORG[:] = [39, 99]; c = (-17, 16.5)
        def block(r, z, col, j=.08): g.box('carved', (c[0] - r, c[0] + r), (c[1] - r, c[1] + r), z, col, j, .4)
        block(17, (0, 6), STONE); block(14.6, (6, 11), STONE); block(12, (11, 30), STONE2, .1); block(13.2, (11, 13.5), STONE); block(14.4, (30, 34), STONE); block(13, (34, 36.5), STONE)
        for ax in (0, 1):                                       # a carved panel on each side
            for z in (15.5, 27): v = (-9, 9); g.box('carved', *(((c[0] + v[0], c[0] + v[1]), (c[1] - 12.8, c[1] - 11.8)) if ax == 0 else ((c[0] + 11.8, c[0] + 12.8), (c[1] + v[0], c[1] + v[1]))), (z, z + 1.4), STONE)
            t = np.linspace(0, 2.4 * math.pi, 20); r = 5.2 * (1 - t / 10); q = [(c[0] + math.cos(x) * k / 1.1, c[1] - 12.2, 22 + math.sin(x) * k * .8) if ax == 0 else (c[0] + 12.2, c[1] + math.cos(x) * k / 1.1, 22 + math.sin(x) * k * .8) for x, k in zip(t, r)]; g.tube('carved', q, 1.0, STONE, 6)
        o = M((*c, 36.5))[0]; fw, sd, up = np.array([-1, -1, 0]) / R2, np.array([1, -1, 0]) / R2, np.array([0, 0, 1.]); B = []
        def ball(u, s, z, r): B.append((o + fw * u + sd * s + up * z, np.broadcast_to(r, 3)))
        def chain(p, q, r0, r1, n=6):
            for t in np.linspace(0, 1, n): ball(*(np.array(p) * (1 - t) + np.array(q) * t), r0 + (r1 - r0) * t)
        chain((-8, 0, 9), (4, 0, 25), 10.5, 9.0, 7); ball(7, 0, 20, 8)
        for s in (-1, 1): ball(-8, s * 7, 8, 7.5); chain((-6, s * 9, 2.5), (2, s * 9.5, 2.2), 3.6, 3.4, 4); chain((8, s * 6, 20), (11, s * 6.5, 3), 4.3, 3.3); ball(13.5, s * 6.5, 2.4, 3.6)
        h = np.array([math.cos(turn), math.sin(turn)]); hd = lambda u, s, z, r: ball(5 + u * h[0] - s * h[1], u * h[1] + s * h[0], z, r)
        hd(0, 0, 33, 11); hd(6, 0, 36, 8.6); hd(12, 0, 34.5, 5.2); hd(11, 0, 29.5, 3.6); hd(16, 0, 36.5, 2.3)
        for s in (-1, 1): hd(11, s * 4.2, 40.3, 2.5); hd(2, s * 8.5, 42.5, 2.6); hd(13, s * 3.6, 33.4, 2.5)
        for k in range(46):                                      # curls of the mane
            t, f = RNG.uniform(0, TAU), RNG.uniform(-.55, 1); hd(-2 + -4.5 * f + RNG.uniform(-1, 1), 10.8 * math.cos(t) * (1 - .25 * abs(f)), 32.5 + 11.6 * math.sin(t) * (1 - .2 * abs(f)), RNG.uniform(1.8, 2.7))
        for k in range(5): chain((-15, (k - 2) * 1.6, 8), (-19 + abs(k - 2) * 1.6, (k - 2) * 3.4, 31 - abs(k - 2) * 4.5), 3.2, 1.3, 7)
        if young: ball(16, 7, 3.6, 3.8); ball(18, 7, 7.6, 2.9); ball(13, 8, 3, 2.8)
        else: ball(16.5, 6.5, 4.6, 5.0)
        f, t = np.meshgrid(np.linspace(.02, math.pi - .02, 9), np.linspace(0, TAU, 14, endpoint=False), indexing='ij'); U = np.stack([np.sin(f) * np.cos(t), np.sin(f) * np.sin(t), np.cos(f)], -1).reshape(-1, 3); V, F = [], []
        for p, r in B: b = len(V) * 126; V.append(p + U * r); F += [(b + i * 14 + j, b + (i + 1) * 14 + j, b + (i + 1) * 14 + (j + 1) % 14, b + i * 14 + (j + 1) % 14) for i in range(8) for j in range(14)] + [tuple(b + j for j in range(14)), tuple(b + 112 + j for j in range(14))[::-1]]
        me = bpy.data.meshes.new('raw'); me.from_pydata(np.concatenate(V).tolist(), [], F); ob = bpy.data.objects.new('raw', me); SC.collection.objects.link(ob); md = ob.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .55; md.use_smooth_shade = True
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh(); n = len(m2.vertices); X = np.empty(n * 3); m2.vertices.foreach_get('co', X); g.add('carved', X.reshape(-1, 3), [tuple(p.vertices) for p in m2.polygons], STONE, True, True); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return make


OUT[0].mkdir(parents=True, exist_ok=True); setup(W, H, SAMPLES)
SUN = [o for o in SC.objects if o.type == 'LIGHT'][0]; bpy.ops.mesh.primitive_plane_add(size=5000); GROUND = bpy.context.object; GROUND.is_shadow_catcher = True
DO = {'bai-qiang-135': lambda r: wall(r), 'bai-qiang-45': lambda r: wall(r), 'ya-men-gu': lambda r: prop(r, drum, 39, 78, 133), 'shi-shi-da-you': lambda r: prop(r, lion(.25, False), 39, 87, 103), 'shi-shi-da-zuo': lambda r: prop(r, lion(-.25, True), 40, 87, 101)}
for r in ONLY or DO: DO[r](r)
