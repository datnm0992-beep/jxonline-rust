"""Shared kit for people: soft worn cloth, arms, hands, a face, and the render of all directions. Used by the NPC scripts in res/npcres.
Units: one unit is one pixel of the original art. x is the left hand side of the person, y is behind the person, z is up; the person looks to -y.
"art draft" and "art render" start a script with: OUT_FOLDER [samples] [directions, for example 0,1] [frames, for example 0,30], and the resource in ART_ID."""
import os, sys, tomllib
from build3d import *
from figure import *


def material(name, rough, bump):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough
    c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'; ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 3; ao.samples = 4; L.new(c.outputs[0], ao.inputs['Color'])
    p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.5; L.new(ao.outputs['AO'], p.inputs[0]); s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; L.new(c.outputs[0], s.inputs[0]); L.new(p.outputs[0], s.inputs['Scale']); L.new(s.outputs[0], b.inputs['Base Color']); return m


def shine():
    """The material for Body.light."""
    m = bpy.data.materials.new('light'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'; e, k, x, o = (N.new('ShaderNode' + q) for q in ('Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); L.new(c.outputs[0], e.inputs[0]); L.new(c.outputs[1], x.inputs[0]); L.new(k.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m


def spec(script):
    """ID, size, foot point and frame count of the resource in ART_ID, from its res.toml. Sizes are in pixels of the original."""
    i = os.environ.get('ART_ID') or sys.exit('start it with: art draft ID, or art render ID VER')
    c = next(c for p in Path(script).resolve().parent.glob('*/res.toml') if (c := tomllib.loads(p.read_text(encoding='utf-8')))['id'] == i)['sprite']; k = c['density']
    return i, (c['size'][0] // k, c['size'][1] // k), (c['center'][0] // k, c['center'][1] // k), c['frames']


def use_gpu():
    """Cycles on the graphics chip when there is one; if not, the processor does the work."""
    try: p = bpy.context.preferences.addons['cycles'].preferences
    except KeyError: bpy.ops.preferences.addon_enable(module='cycles'); p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = kind; p.get_devices()
        except TypeError: continue
        if any(d.type == kind for d in p.devices):
            for d in p.devices: d.use = d.type == kind
            SC.cycles.device = 'GPU'; return


def render(rid, person, size, foot, frames, gamma=1., gain=(1, 1, 1), lift=0., tall=1., density=2, dirs=8):
    """Renders person(frame) in all directions into OUT_FOLDER/rid/frame_*.png, the input of "art png"."""
    argv = sys.argv[sys.argv.index('--') + 1:]; samples = int(argv[1]) if len(argv) > 1 else 16; pick = lambda i, n: [int(x) for x in argv[i].split(',')] if len(argv) > i else list(range(n)); OUT[0] = Path(argv[0]).resolve(); OUT[0].mkdir(parents=True, exist_ok=True); W, H = size
    setup(W, H, samples); os.environ.get('ART_CPU') or use_gpu(); w, h = W * density, H * density; SC.render.resolution_x, SC.render.resolution_y = w * SS, h * SS
    for o in SC.objects:
        if o.type == 'LIGHT': key = o.data.energy > 1; o.rotation_euler = Vector((-.62, -.50, 1.22) if key else (1, -1, .8)).to_track_quat('Z', 'Y').to_euler(); o.data.angle = math.radians(4 if key else 50); o.data.energy = 4.6 if key else .55
    bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.is_shadow_catcher = True; mat = material('cloth', .78, .3); raw = []; tmp = f'{rid}-tmp-{"-".join(argv[2:]).replace(",", "_")[:40]}'
    for f in pick(3, frames):
        B = person(f); me = bpy.data.meshes.new('p'); V, F, C = np.concatenate(B.V), np.concatenate(B.F), np.concatenate(B.C); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4)); c[:, :3] = np.clip(C, 0, 1); at.data.foreach_set('color', c.ravel()); me.materials.append(mat)
        o = bpy.data.objects.new('p', me); SC.collection.objects.link(o); o.location = (foot[0] + .5, -2 * (foot[1] - lift), 0); o.scale = (1, 1, tall); GROUPS.clear(); GROUPS['all'] = [o]; lights = []
        for V, F, C in B.glow:
            g = bpy.data.meshes.new('g'); g.from_pydata(V.tolist(), [], F.tolist()); q = g.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.asarray(C, float).ravel()); g.materials.append(bpy.data.materials.get('light') or shine()); x = bpy.data.objects.new('g', g); SC.collection.objects.link(x); x.location, x.scale = o.location, o.scale; x.visible_shadow = x.visible_diffuse = x.visible_glossy = False; GROUPS['all'].append(x); lights.append(x)
        for d in pick(2, dirs):                                   # 0 looks at the viewer, then clockwise from above
            o.rotation_euler = (0, 0, -d * TAU / dirs)
            for x in lights: x.rotation_euler = o.rotation_euler
            a = shot(tmp, w, h, sharp=.55, grain=0); dark = (a[..., :3].max(-1) < 7) & (a[..., 3] < 235); a[..., 3] = np.where(dark, np.clip(a[..., 3] - 40, 0, 255), a[..., 3]); raw.append(a[a[..., 3] > 235][:, :3]); a[..., :3] = np.clip(255 * (np.clip(a[..., :3], 0, 255) / 255) ** gamma * gain, 0, 255); save(rid, d * frames + f, a, w, h)
            for i in list(bpy.data.images): bpy.data.images.remove(i)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        for x in lights: g = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(g)
    raw = np.concatenate(raw); print('TONE raw mean', raw.mean(0).round(1), 'contrast', round(float(raw.std() / raw.mean()), 2))
