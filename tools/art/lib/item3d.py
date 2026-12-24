"""Shared kit for the pictures of items in the bag, the stash and the shops: shapes, metal, and a flat view without a ground.
Units: one unit is one pixel of the original picture. x is right, y is down as in the picture, z is up to the viewer. The light comes from the upper left.
A script in res/item draws a family of items: it calls render({ID: function}); "art item ID ..." starts it."""
import sys
from build3d import *
from figure import *

unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)


class Item(Body):
    """Shapes with a gloss for each: 0 is cloth or old wood, 1 is polished metal or a gem."""
    def __init__(s): super().__init__(); s.G, s.gloss = [], .5
    def grid(s, P, C, closed=True): super().grid(P, C, closed); s.G.append(np.full(P.shape[0] * P.shape[1], s.gloss))
    def wear(s, gloss): s.gloss = gloss; return s


class Long:
    """A long thing such as a sword: l goes from the top to the tip, a goes across it (to the right), h to the viewer."""
    def __init__(s, B, top, tip): s.B, s.top, s.tip = B, np.array((*top, 0.)), np.array((*tip, 0.)); s.L = np.linalg.norm(s.tip - s.top); s.d = (s.tip - s.top) / s.L; s.e = np.array((s.d[1], -s.d[0], 0.)); s.e *= np.sign(s.e[0])
    def at(s, l, a=0., h=0.): l, a, h = np.broadcast_arrays(*(np.asarray(q, float) for q in (l, a, h))); return s.top + l[..., None] * s.d + a[..., None] * s.e + h[..., None] * np.array((0, 0, 1.))
    def blade(s, l0, l1, half, thick, colour, shape='ridge', n=700, m=101, lift=0.):
        """half(t) and thick are half the width and the height; half can give two values, left and right. colour(t, a, l): a goes from -1 (left edge) to 1."""
        t, a = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]; w = half(t); L, R = w if isinstance(w, tuple) else (w, w); q = np.abs(a)
        h = {'ridge': lambda: 1 - q, 'groove': lambda: np.interp(q, (0, .16, .28, .62, 1), (.45, .5, 1, .9, 0)), 'flat': lambda: np.interp(q, (0, .60, .66, 1), (1, 1, .92, 0))}[shape](); l = l0 + (l1 - l0) * t
        s.B.grid(s.at(l + 0 * a, np.where(a < 0, a * L, a * R), lift + thick * h * np.clip(np.minimum(L, R) / (.35 * np.max(L)), 0, 1)), np.clip(colour(t, a, l), 0, 1), False)
    def plate(s, l, outline, thick, colour, a=0., lift=0., bevel=.25):
        """A flat piece with a rounded edge. outline: (across, along) points around its middle, seen from there without a gap."""
        O = np.array(outline, float); k = np.linspace(0, len(O), 320, endpoint=False); O = np.stack([np.interp(k, np.arange(len(O) + 1), np.append(O[:, i], O[0, i])) for i in (0, 1)], -1); r = np.linspace(0, 1, 44)[:, None]; h = np.sqrt(np.clip(1 - (np.clip((r - 1 + bevel) / bevel, 0, 1)) ** 2, 0, 1)); P = O[None] * r[..., None]
        s.B.grid(s.at(l + P[..., 1], a + P[..., 0], lift + thick * h), np.clip(colour(r, P[..., 0], P[..., 1]) * np.ones((44, 320, 1)), 0, 1))
    def rod(s, l0, l1, r, colour, n=90, m=36, flat=.9, lift=0.):
        t, th = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU, m, endpoint=False)[None]; s.B.tube(s.at(l0 + (l1 - l0) * t[:, 0], 0, lift), r(t) * np.ones((1, m)), np.clip(colour(t, th) * np.ones((n, m, 1)), 0, 1), m, flat, ('carried', s.e))
    def ball(s, l, r, col, a=0., h=0., n=20): s.B.ball(s.at(l, a, h), r, np.asarray(col, float), n)


# ---------- signs cut into metal: each gives 0 to 1 for x (across) and l (along), in pixels of the original ----------
def stroke(d, w=.17, soft=.10): return np.clip(.5 + (w - np.abs(d)) / soft, 0, 1)


def meander(x, l, size=2.2, w=.15):
    """The square hooks of old bronze."""
    p = ((l / size) % 1 - .5) * 2; q = x / size * 2; f = size / 2; box = (np.abs(q) < .95) & (np.abs(p) < .95); out = stroke((q - .8) * f, w) * (p > -.8) + stroke((p - .8) * f, w) * (np.abs(q) < .85) + stroke((q + .8) * f, w) * (p > -.35) + stroke((p + .35) * f, w) * (q < .35) * (q > -.85) + stroke((q - .35) * f, w) * (np.abs(p) < .4)
    return np.clip(out, 0, 1) * box


def scales(x, l, size=1.3, w=.13):
    """The scales of a dragon."""
    row = np.floor(l / (size * .6)); out = 0
    for k in (0, -1): c = (row + k) * size * .6; px = (x / size + .5 * ((row + k) % 2) + .5) % 1 - .5; out = np.maximum(out, stroke(np.hypot(px * size, l - c) - size * .55, w))
    return out


def clouds(x, l, size=3.0, w=.16):
    """Curls that change sides."""
    j = np.floor(l / size); sd = np.where(j % 2 < 1, 1, -1); px, pl = x - sd * size * .10, l - (j + .5) * size; d = np.hypot(px, pl); curl = stroke(((d / (size * .21) - np.arctan2(pl, px * sd) / TAU) % 1 - .5) * size * .21, w) * (d < size * .42)
    return np.maximum(curl, stroke(x + sd * size * .28 * np.cos(pl / size * math.pi), w))


def lattice(x, l, size=2.4, w=.12):
    """The double diamonds of an old royal sword. Do not cut signs that look like letters: at this size they read as Latin text."""
    a, b = (l / size + x / size * 1.25) % 1 - .5, (l / size - x / size * 1.25) % 1 - .5; return np.maximum(stroke(a * size * .62, w), stroke(b * size * .62, w))


def braid(x, l, size=3.0, w=.14, wide=.75):
    """Two lines that cross, with a point in each eye."""
    a = l / size * math.pi; k = np.abs(np.sin(a)); return np.clip(stroke(x - wide * np.sin(a), w) + stroke(x + wide * np.sin(a), w) + stroke(np.hypot(x, ((l / size) % 1 - .5) * size) - .12, w) * (k > .5), 0, 1)


def cut_in(C, sign, x, l, col, depth=.85, where=True, **k):
    """Cuts a sign into the colour C: filled with col, with a dark edge at the upper left and a bright one at the lower right."""
    x, l = np.broadcast_arrays(x, l); on = np.broadcast_to(where, x.shape)[..., None]; m, up, low = (sign(x + d, l + d, **k)[..., None] * on for d in (0, .22, -.22)); C = C * (1 - .5 * depth * np.clip(up - m, 0, 1)) * (1 + .5 * depth * np.clip(low - m, 0, 1)); return lerp(C, np.broadcast_to(np.asarray(col, float), C.shape), depth * m)


def surface():
    """Colour from the points; the gloss makes it matt or polished."""
    m = bpy.data.materials.new('item'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 1.6; L.new(c.outputs[0], ao.inputs['Color']); L.new(ao.outputs['Color'], b.inputs['Base Color'])
    for k, x in (('Roughness', (.80, .24)), ('Metallic', (0, .55))): q = N.new('ShaderNodeMapRange'); q.inputs[3].default_value, q.inputs[4].default_value = x; L.new(c.outputs[1], q.inputs[0]); L.new(q.outputs[0], b.inputs[k])
    return m


def render(items, tone=(1, 1, 1), gamma=1.):
    """items: {ID: function(B)}. Writes OUT_FOLDER/ID/frame_*.png for the IDs in the command."""
    argv = sys.argv[sys.argv.index('--') + 1:]; OUT[0] = Path(argv[0]).resolve(); OUT[0].mkdir(parents=True, exist_ok=True); mat = surface()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); SC.collection.objects.link(cam); SC.camera = cam; cam.data.type = 'ORTHO'; r = SC.render; r.engine = 'CYCLES'; SC.cycles.samples = int(argv[1]); SC.cycles.use_denoising = False; SC.cycles.max_bounces = 4; r.film_transparent = True; r.resolution_percentage = 100; SC.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    for d, e, size, col in (((-.8, .75, 1.), 3.6, 14, (1, .97, .90)), ((1, -.3, .5), .7, 30, (.60, .75, 1))):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.angle, l.color = e, math.radians(size), col; o = bpy.data.objects.new('sun', l); SC.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; SC.world = wd; N, L = wd.node_tree.nodes, wd.node_tree.links; bg = next(n for n in N if n.type == 'BACKGROUND'); g = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; v.inputs[1].default_value = (-.62, .55, .56); L.new(g.outputs['Generated'], v.inputs[0]); q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = -.2, .95, .10, 1.25; L.new(v.outputs['Value'], q.inputs[0]); L.new(q.outputs[0], bg.inputs[1])      # the sky is bright at the upper left, so polished metal shows a light and a dark side
    for arg in argv[2:]:
        i, w, h, k = arg.split(','); w, h, k = int(w), int(h), int(k); W, H = w // k, h // k; B = Item(); items[i](B); V, F, C, G = np.concatenate(B.V) * (1, -1, 1), np.concatenate(B.F), np.concatenate(B.C), np.concatenate(B.G)
        me = bpy.data.meshes.new('p'); me.from_pydata(V.tolist(), [], F[:, ::-1].tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), G[:, None]], 1).ravel()); me.materials.append(mat); o = bpy.data.objects.new('p', me); SC.collection.objects.link(o); GROUPS.clear(); GROUPS['all'] = [o]
        cam.location, cam.data.ortho_scale = (W / 2, -H / 2, 200), max(W, H); r.resolution_x, r.resolution_y = w * SS, h * SS; save(i, 0, shot(f'{i}-tmp', w, h, sharp=.55, grain=0, tone=tone, gamma=gamma), w, h); bpy.data.objects.remove(o)
