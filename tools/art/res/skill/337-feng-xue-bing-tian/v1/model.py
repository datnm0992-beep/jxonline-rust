"""Bang Tam Tien Tu (337), v1: the ice fairy who flies behind her sword. Original model, no pixels from the game.
The size is that of the original: the tip of the sword is 74 in front, the ribbons end 90 behind, her head is 95 above the ground."""
from stage import *
import figure as fg
from figure import Body, xyz, ease, limb, hand, face, hair_mass, rot, strands
mix = fg.lerp
bg.inputs[0].default_value = (.42, .45, 1, 1); bg.inputs[1].default_value = .55
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (.88, .86, 1); o.data.energy *= .62


def ghost(name, emit, rim):
    """Light cloth with a blue edge: the colour turns to deep blue where the surface turns away from the viewer."""
    material(name, 0, .55, emit); nt = mats[name].node_tree; p = nt.nodes['Principled BSDF']; a = next(n for n in nt.nodes if n.type == 'VERTEX_COLOR'); w = nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .42; k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = rim; nt.links.new(w.outputs['Facing'], k.inputs[0]); m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs[7].default_value = (.055, .075, .80, 1); nt.links.new(k.outputs[0], m.inputs[0]); nt.links.new(a.outputs[0], m.inputs[6])
    for i in ('Base Color', 'Emission Color'): nt.links.new(m.outputs[2], p.inputs[i])


ghost('silk', .34, .95); ghost('skin', .42, .55); material('steel', .3, .2, .75)
LILAC, SILK, BLUE, DEEP, ROSE = map(np.array, ((.62, .50, .96), (.42, .40, .98), (.17, .19, .92), (.045, .055, .50), (.90, .28, .62)))
SKIN, HAIR = np.array((.80, .60, .96)), np.array((.20, .17, .72))
HIP = np.array([0, 20., 60.]); LEAN = rot(0, .30); UP = np.array([(-3, 6.3, 4.9), (0, 6.0, 4.6), (4, 4.7, 3.7), (8, 3.9, 3.1), (12, 4.6, 3.8), (16, 5.4, 4.3), (20, 5.5, 3.6), (22.5, 3.4, 2.6), (24.5, 1.7, 1.8), (29, 1.6, 1.7)]).T


def add(b, B):
    """From the person, who looks to -y, to the stage, where the flight goes to +x."""
    n = 0
    for V, F, C in zip(B.V, B.F, B.C): b.add(np.stack([-V[:, 1], V[:, 0], V[:, 2]], -1), (F - n).tolist(), C); n += len(V)


def strip(B, P, wide, col, side, k=.25):
    """A thin ribbon along a path."""
    B.tube(P, wide, col, 10, k, ('carried', side))


def build(f):
    ph = TAU * f / NF; w = lambda lag, n=1: math.sin(n * ph - lag); S, K, T = Body(), Body(), Batch(); hip = HIP + (0, 0, .9 * w(0)); M = LEAN; body = lambda P: P @ M.T + hip
    # the gown: from the hips it flows back over both legs, the front knee pushes it forward
    n, m = 110, 200; v = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(a), np.sin(a); fold = (.10 * np.sin(9 * a + 2 * v - ph) + .06 * np.sin(17 * a - 4 * v + 2 * ph) + .035 * np.sin(31 * a)) * v ** .8; knee = np.exp(-((v - .46) / .26) ** 2) * np.clip(-Y, 0, 1) ** 1.5 * (1 + .25 * X); rx, ry = np.interp(v, (0, .15, .5, .8, 1), (5.8, 8.2, 10.8, 12.8, 14.6)), np.interp(v, (0, .15, .5, .8, 1), (4.7, 7.0, 10.2, 13.2, 16.2)); back = 24 * v ** 1.35; hem = 1 + (.10 * np.sin(5 * a + 1) + .06 * np.sin(11 * a + ph)) * v ** 3
    P = xyz([rx * (1 + fold) * X + 1.6 * v ** 2 * np.sin(ph - 2.2 * v), ry * (1 + fold) * Y + back - 13 * knee, -35 * v * hem + 1.6 * v ** 2 * np.sin(ph - 2.6 * v + Y) + 9 * np.clip(Y, 0, 1) * v ** 2], -1) + hip
    C = mix(LILAC, SILK, np.broadcast_to(ease((v - .15) / .75)[..., None], P.shape)) * (1 + 3.2 * fold)[..., None]; e = 1 - v; C = np.where((e < .05)[..., None], BLUE * 1.5, C); C = np.where(((np.abs(e - .085) < .012) | (np.abs(e - .115 - .018 * np.sin(24 * a)) < .010))[..., None], BLUE, C); vine = (np.abs(e - .20 - .045 * np.sin(12 * a)) < .013) | ((np.abs(e - .20) < .05) & (np.sin(24 * a) > .93)); C = np.where(vine[..., None], mix(C, BLUE, .65), C); S.grid(P, C); S.grid(P * (1, 1, 1) - xyz([X * .4, Y * .4, 0 * a], -1), C * .45)
    # an open over-skirt, a second lighter layer that flies further back
    v2 = np.linspace(0, 1, 70)[:, None]; a2 = np.linspace(-.35, math.pi + .35, 120)[None]; fd = (.13 * np.sin(7 * a2 - 1.3 * ph * 0 + 3 * v2 - ph) + .06 * np.sin(15 * a2 + ph)) * v2; P = xyz([(6.4 + 7 * v2) * (1 + fd) * np.cos(a2), (5.4 + 8 * v2) * (1 + fd) * np.sin(a2) + 27 * v2 ** 1.3, 1 - 24 * v2 + 2.4 * v2 ** 2 * np.sin(ph - 3 * v2 + a2)], -1) + hip; C = np.broadcast_to(mix(SILK, LILAC, .5), P.shape) * (1 + 2.2 * fd)[..., None]; C = np.where((np.minimum(1 - v2, np.minimum(a2 + .35, math.pi + .35 - a2) * .35) < .05)[..., None], BLUE * 1.3, C); S.grid(P, C, False); S.grid(P - (0, .3, .3), C * .5, False)
    # the feet: the rear one is stretched back, both in small rose shoes
    for s, q, d in ((1, (3.5, 32.5 + .6 * w(1), -36), (.05, .75, -.65)), (-1, (-3.5, 6 + .5 * w(2), -33.5), (0, -.35, -.93))):
        q, d = np.array(q) + hip, np.array(d); d = d / np.linalg.norm(d); K.tube([q - d * 9, q - d * 3, q], (1.9, 1.35, 1.2), SKIN, 14, 1, (1., 0, 0)); u = np.linspace(0, 1, 16); toe = q + np.outer(u * 6.5, mix(d, (0, -.55, -.5), .35)) ; K.tube(toe, np.interp(u, (0, .3, .75, 1), (1.35, 1.6, 1.2, .1)), ROSE * np.where(u < .2, .6, 1)[:, None], 14, .8, (1., 0, 0))
    # the bodice: crossed collar, embroidered edge, wide sash
    n, m = 120, 180; z = np.linspace(-3, 29, n)[:, None]; a = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(a), np.sin(a); rx, ry = np.interp(z, UP[0], UP[1]), np.interp(z, UP[0], UP[2]); x = rx * X; front = Y < 0; bust = np.where(front, 1.5 * np.exp(-((np.abs(x) - 2.3) / 1.7) ** 2 - ((z - 15.4) / 2.6) ** 2), 0); neck = np.where(front, (z - 15.5) * .42, (z - 20.5) * .9) - np.abs(x); bare = neck > 0; cloth = np.where(bare, 0, .35); crease = .035 * np.sin(5 * a + 1.2 * z) + .03 * np.sin(13 * a) * np.exp(-((z - 7) / 3) ** 2); P = xyz([(rx + cloth) * X * (1 + crease), (ry + bust + cloth) * Y * (1 + crease), z], -1)
    C = np.where(bare[..., None], SKIN, LILAC * (1 + 3 * crease)[..., None]); C = np.where((np.abs(neck + .55) < .50)[..., None], BLUE * 1.35, C); C = np.where((np.abs(neck + 1.25) < .13)[..., None], np.array((.85, .82, 1)), C); K.grid(body(P), np.where((z > 21.5)[..., None], SKIN, C))
    z = np.linspace(0, 1, 40)[:, None]; tie = np.sin(z * 26 + .7 * np.sin(3 * a)); zz = 2.2 + 6.2 * z; rx, ry = np.interp(zz, UP[0], UP[1]), np.interp(zz, UP[0], UP[2]); P = xyz([(rx + .75 + .12 * tie) * X, (ry + .75 + .12 * tie) * Y, zz], -1); C = np.broadcast_to(BLUE, P.shape) * (1.1 + .30 * tie)[..., None]; C = np.where((np.minimum(z, 1 - z) < .07)[..., None], np.array((.70, .68, 1)), C); S.grid(body(P), C)
    # the arms: the right one leads with the sword, the left one opens to the back; both with wide falling sleeves
    v = np.linspace(0, 1, 74)
    for s, wrist, pole in ((-1, (-4.5, -5.5 + .4 * w(.4), 83.5 + .7 * w(.4)), (-.5, .1, -1)), (1, (24 + .4 * w(1), 17 + .6 * w(1), 79 + 1.2 * w(1)), (.2, .6, -1))):
        sh = body(np.array([s * 5.2, 0, 20.2])); _, A, _ = limb(sh, np.array(wrist, float), np.array(pole, float), 12.4, 12.0); side = np.array((0, 0, 1.)); j = v < .93; q = v[j][:, None]; th = np.linspace(0, TAU, 44, endpoint=False)[None]; r = np.interp(q[:, 0], (0, .15, .5, .7, .93), (2.3, 2.2, 1.9, 2.6, 4.4))[:, None]; fd = .09 * np.sin(4 * th + 7 * q - ph) * ease((q - .35) / .4) + .05 * np.sin(24 * q + 2 * th); C = np.broadcast_to(mix(LILAC, SILK, .4), (len(q), 44, 3)) * (1 + 2.6 * fd)[..., None]; C = np.where((q > .875)[..., None], BLUE * 1.4, C); Pj = A[j].copy(); Pj[:, 2] -= 2.6 * np.clip(q[:, 0] - .5, 0, 1) ** 1.3 * 2.2; Pj[:, 1] += 3.5 * np.clip(q[:, 0] - .6, 0, 1); S.tube(Pj, r * (1 + fd), C, 44, 1., ('carried', side))
        d = A[-1] - A[-5]; d /= np.linalg.norm(d); K.tube([A[-14], A[-6], A[-1] + d * .4], (1.15, 1.0, .85), SKIN, 14, 1, ('carried', side)); G = Body()
        if s < 0:
            blade = np.array([-.03, -1, -.030 + .012 * w(.6)]); blade /= np.linalg.norm(blade); hand(G, s, np.zeros(3), (d - .75 * blade * (d @ blade)), 1.15, np.cross(blade, d) + (0, 0, .2), SKIN); grip = A[-1] + d * 1.6
        else: hand(G, s, np.zeros(3), d, .28, np.array((.1, .2, 1.)), SKIN)
        for V, F, C in zip(G.V, G.F, G.C): K.V.append(V * .72 + A[-1] + d * .1); K.F.append(F - 0 + (K.n)); K.C.append(C)
        K.n += G.n
    # the sword: narrow blade with a bright ridge, a cloud guard and a tassel
    D = lambda p: np.stack([-np.asarray(p)[..., 1], np.asarray(p)[..., 0], np.asarray(p)[..., 2]], -1); u = np.linspace(0, 1, 40); L = 74 + grip[1]; path = grip + np.outer(3.4 + (L - 3.4) * u, blade); up = np.array([0, 0, 1.]); wd = np.interp(u, (0, .92, 1), (1.05, .75, .04)); V = np.stack([path + up * wd[:, None], path + np.array([.32, 0, 0]) * (wd / 1.05)[:, None], path - up * wd[:, None], path - np.array([.32, 0, 0]) * (wd / 1.05)[:, None]], 1); C = np.broadcast_to(np.array([(.10, .14, .95), (.48, .52, 1), (.10, .14, .95), (.48, .52, 1)]), (40, 4, 3)); T.add(D(V), grid_faces(40, 4), C.reshape(-1, 3))
    tube(T, D(np.array([grip - blade * 3.2, grip, grip + blade * 2.8])), [.5, .62, .5], DEEP * 3, DEEP * 2, 10); tube(T, D(np.array([grip + blade * 3 + up * 2.3, grip + blade * 3.5 + up, grip + blade * 3.5 - up, grip + blade * 3 - up * 2.3])), [.3, .65, .65, .3], (.72, .70, 1), None, 8); t = np.linspace(0, 1, 14); tube(T, D(grip - blade * 3.2 + np.stack([.5 * np.sin(ph - 3 * t) * t, 5.5 * t, -4.2 * t + .8 * np.sin(ph - 2 * t) * t], -1)), np.interp(t, (0, .5, .55, 1), (.14, .14, .6, .25)), ROSE, ROSE, 8)
    # two long ribbons from the shoulders, and the ends of the sash
    t = np.linspace(0, 1, 90)
    for s, z0, end, lag in ((-1, 19, (-13, 78, 8), 0.), (1, 17, (13, 71, -5), 1.6)): o = body(np.array([s * 4.8, 2.2, z0])); wv = np.sin(3.1 * TAU * t * .55 - ph - lag) * t ** .7; P = o + np.outer(t, end) + np.stack([2.8 * np.cos(2.6 * TAU * t * .6 - ph - lag) * t, 0 * t, 4.8 * wv - 9 * t * (1 - t)], -1); strip(S, P, np.interp(t, (0, .1, .8, .95, 1), (.5, 1.7, 2.2, 3.0, .2)), mix(SILK, BLUE, t[:, None]) * (1 + .22 * np.sin(40 * t))[:, None], (1., 0, .25))
    for s, l in ((-1, 27), (1, 33)): o = body(np.array([s * 1.2, 4.4, 4.6])); strip(S, o + np.stack([s * 3 * t + 1.6 * np.sin(ph - 4 * t + s) * t, l * t ** .9, -20 * t + 3.2 * np.sin(ph - 5 * t + s) * t], -1), np.interp(t, (0, .2, .9, 1), (.6, 1.3, 1.7, .4)), BLUE * np.where(t > .9, 1.9, 1.2)[:, None], (1., 0, .2))
    # the head: soft face, hair that flies back, a bun with a pin and two loops
    G = Body(); face(G, SKIN, HAIR * .8, False, (.95, .92, 1)); hair_mass(G, HAIR * 1.5, lambda lag: math.sin(ph - lag), ((5.8, .1, .6, .1), (5.4, 2, .75, 2.2), (4.3, 3.25, .85, 3.6), (2.4, 3.9, 1.0, 4.3), (0, 4.0, 1.4, 4.3), (-3, 3.8, 2.6, 3.9), (-6, 3.4, 4.8, 3.2), (-9, 2.9, 7.6, 2.4), (-12, 2.1, 10.6, 1.6), (-15, .2, 13.4, .2)), 2.9)
    G.ball((0, 1.8, 7.4), (2.5, 2.5, 2.3), HAIR * 1.7, 16); G.tube([(-4.6, 1.8, 8.0), (4.6, 1.8, 7.2)], (.22, .22), (.9, .88, 1), 8); G.ball((4.9, 1.8, 7.2), .7, ROSE, 8)
    for s in (-1, 1): r = np.linspace(0, TAU * .92, 30); G.tube(xyz([s * (1.2 + 1.3 * np.sin(r / 2) * 1.4), 2.2 + .9 * np.sin(r), 9.6 + 1.9 * (1 - np.cos(r)) * .8], -1), .62, HAIR * 1.6, 9)
    at = body(np.array([0, -.4, 32.4])); H = M @ rot(0, -.34 + .03 * w(1))
    for V, F, C in zip(G.V, G.F, G.C): K.V.append(V * .92 @ H.T + at); K.F.append(F + K.n); K.C.append(C)
    K.n += G.n; b, c = Batch(), Batch(); add(b, S); add(c, K); b.out('silk', 'silk'); c.out('skin', 'skin'); T.out('steel', 'steel', False)


Q = np.random.default_rng(8).random((170, 7))
def flames(f, yaw):
    """Cold light that leaves the hem and the ribbons, and grains of ice."""
    t = (f / NF + Q[:, 0]) % 1; low = Q[:, 1] < .62; P = np.stack([np.where(low, -30 - 22 * Q[:, 2] - 16 * t, -22 - 58 * Q[:, 2] - 8 * t), 22 * (Q[:, 3] - .5) * np.where(low, 1, .7), np.where(low, 24 + 20 * Q[:, 4], 78 + 9 * (Q[:, 4] - .5)) + 5 * t], -1); heat = np.zeros((CW * DEN,) * 2); k = np.sin(math.pi * t); splat(heat, project(P, yaw), project(P - (7, 0, 0), yaw), (2.2 + 2 * Q[:, 5]) * DEN * .8, k * .085); e = Q[:, 6] < .40; emb = np.zeros_like(heat); splat(emb, project(P[e] + (6, 0, 3), yaw), project(P[e] + (3, 0, 3), yaw), np.full(e.sum(), .42 * DEN), k[e]); return heat, emb


run(build, flames)
