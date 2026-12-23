"""Bang Tam Tien Tu (337), v2: the ice fairy who flies behind her sword. Original model, no pixels from the game.
The size is that of the original: the tip of the sword is 74 in front, the ribbons end 90 behind, her head is 95 above the ground."""
from stage import *
import figure as fg          # the shapes of a person
from figure import Body, xyz, ease, limb, hand, face, hair_mass, rot, strands
mix = fg.lerp
bg.inputs[0].default_value = (.42, .45, 1, 1); bg.inputs[1].default_value = .55
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (.88, .86, 1); o.data.energy *= .80


def ghost(name, emit, rim):
    """Light cloth with a blue edge: the colour turns to deep blue where the surface turns away from the viewer."""
    material(name, 0, .55, emit); nt = mats[name].node_tree; p = nt.nodes['Principled BSDF']; a = next(n for n in nt.nodes if n.type == 'VERTEX_COLOR'); w = nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .42; k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = rim; nt.links.new(w.outputs['Facing'], k.inputs[0]); m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs[7].default_value = (.055, .075, .80, 1); nt.links.new(k.outputs[0], m.inputs[0]); nt.links.new(a.outputs[0], m.inputs[6])
    for i in ('Base Color', 'Emission Color'): nt.links.new(m.outputs[2], p.inputs[i])


ghost('silk', .26, .95); ghost('skin', .10, .22); ghost('hair', .16, .30); material('steel', .3, .2, .75)
LILAC, SILK, BLUE, DEEP, ROSE = map(np.array, ((.62, .50, .96), (.42, .40, .98), (.17, .19, .92), (.045, .055, .50), (.90, .28, .62)))
SKIN, HAIR = np.array((.92, .69, .90)), np.array((.075, .060, .34)); SILVER = np.array((.80, .82, 1))
HIP = np.array([0, 20., 60.]); LEAN = rot(0, .30); UP = np.array([(-3, 6.3, 4.9), (0, 6.0, 4.6), (4, 4.3, 3.5), (8, 3.35, 2.8), (12, 4.4, 3.6), (16, 5.4, 4.3), (20, 5.5, 3.6), (22.5, 3.4, 2.6), (24.5, 1.7, 1.8), (29, 1.6, 1.7)]).T


def add(b, B):
    """From the person, who looks to -y, to the stage, where the flight goes to +x."""
    n = 0
    for V, F, C in zip(B.V, B.F, B.C): b.add(np.stack([-V[:, 1], V[:, 0], V[:, 2]], -1), (F - n).tolist(), C); n += len(V)


def ribbon(B, path, wide, lag, ph, tail=.10):
    """A long sheet of thin silk: it twists, its edges ripple, the cross section is curved and the end is cut like the tail of a swallow.
    path(t) gives the middle line for t from 0 to 1."""
    n, m = 170, 17; u = np.linspace(-1, 1, m)[None]; t = np.linspace(0, 1, n)[:, None]; tt = t * (1 - tail * (1 - np.abs(u))); Q = path(np.linspace(0, 1, 400)); at = lambda s: np.stack([np.interp(s, np.linspace(0, 1, 400), Q[:, i]) for i in range(3)], -1)
    c = at(tt); T = at(np.clip(tt + .004, 0, 1)) - at(np.clip(tt - .004, 0, 1)); T /= np.linalg.norm(T, axis=-1, keepdims=True) + 1e-9; A = np.cross(T, (1., 0, .15)); A /= np.linalg.norm(A, axis=-1, keepdims=True) + 1e-9; N = np.cross(A, T)
    turn = (.55 + 1.15 * np.sin(TAU * 1.15 * tt - ph - lag) * ease(tt / .25) + .45 * np.sin(TAU * 2.3 * tt - 2 * ph + lag))[..., None]; W = np.cos(turn) * A + np.sin(turn) * N; K = np.cross(W, T); w = wide * np.interp(tt, (0, .06, .25, .6, 1), (.22, .45, .85, 1, 1.12))
    ripple = .16 * np.sin(TAU * 6 * tt - 2 * ph + 1.5 * u + lag) * np.abs(u) ** 1.5 + .07 * np.sin(TAU * 13 * tt + ph + 3 * u); P = c + (u * w * (1 - .10 * np.abs(ripple)))[..., None] * W + (w * (.34 * (u ** 2 - .35) + ripple))[..., None] * K
    e = np.abs(u); s = tt * 26; flower = (np.cos(TAU * s / 2) * .32 + .32 > np.abs(u - .30 * np.sin(TAU * s / 4))) & (np.cos(TAU * s / 2) > .55); C = mix(LILAC * 1.12, SILK, np.broadcast_to(tt, P.shape[:2])[..., None]); C = mix(C, BLUE * 1.5, ease((tt - .45) / .6)[..., None] * .6); C = C * (1 + .12 * np.sin(u * 9 + 14 * tt))[..., None]; C = np.where((flower & (e < .6))[..., None], mix(C, BLUE, .55), C); C = np.where(((e > .66) & (e < .76))[..., None], SILVER, C); C = np.where((e > .82)[..., None], BLUE * 1.35, C); C = np.where((tt > .965)[..., None] & (e > .2)[..., None], BLUE * 1.35, C); B.grid(P, C, False)


def lady(G):
    """The face of a grown woman: long oval, narrow chin, slim eyes with lashes, a fine nose and rose lips."""
    f, p = np.meshgrid(np.linspace(0, math.pi, 230), np.linspace(0, TAU, 280, endpoint=False), indexing='ij'); X, Y, Z = np.sin(f) * np.cos(p), np.sin(f) * np.sin(p), np.cos(f); front = Y < -.15; x = np.abs(X); g = lambda a, z, s, r: np.exp(-((x - a) / s) ** 2 - ((Z - z) / r) ** 2) * front
    jaw = 1 - .46 * np.clip(-Z - .12, 0, 1) ** 1.25; r = 1 + .17 * g(0, -.14, .08, .13) + .06 * g(0, .06, .06, .20) - .055 * g(.34, .07, .17, .10) + .045 * g(.36, .27, .26, .08) + .05 * g(.46, -.16, .20, .15) - .04 * g(.45, -.48, .14, .18) + .05 * g(0, -.455, .15, .035) + .055 * g(0, -.535, .13, .045) + .08 * g(0, -.80, .16, .10)
    P = xyz([X * 3.15 * jaw * r, Y * 3.75 * (1 - .10 * np.clip(-Z, 0, 1)) * r, Z * 4.75], -1); C = np.broadcast_to(SKIN, P.shape) * (1 - .24 * g(.13, .02, .05, .13) - .20 * g(0, -.235, .10, .025) - .16 * g(0, -.63, .13, .04) - .26 * ease((x - .62) / .3) * front)[..., None]; C = mix(C, np.array((.95, .40, .66)), (.40 * g(.46, -.16, .16, .11) + .34 * g(.38, .15, .17, .07))[..., None])
    q = (x - .36) / .215; tilt = Z - .055 - .10 * (x - .35); open_ = np.clip(1 - q ** 2, 0, 1) ** .7; eye = front & (np.abs(q) < 1) & (np.abs(tilt) < .085 * open_); C = np.where(eye[..., None], np.array((.80, .78, .96)), C); C = np.where((eye & (np.abs(x - .355) < .115))[..., None], np.array((.05, .05, .30)), C)
    lash = front & (q > -1.0) & (q < 1.35) & (np.abs(tilt - .085 * open_ - .015 - .04 * np.clip(q - .8, 0, 1)) < .038); C = np.where(lash[..., None], np.array((.020, .016, .10)), C); brow = front & (np.abs(x - .38) < .235) & (np.abs(Z - .285 - .10 * np.clip(x - .2, 0, .24) + .22 * np.clip(x - .46, 0, 1)) < .034 * np.clip(1.3 - (x - .16) * 1.5, .5, 1)); C = np.where(brow[..., None], HAIR * .9, C)
    lip = front & (x < .215) & (np.abs(Z + .492) < .088 * (1 - (x / .225) ** 2)); C = np.where(lip[..., None], np.where((Z > -.492)[..., None], np.array((.55, .05, .20)), np.array((.85, .16, .34))), C); mark = front & (x < .055 * np.clip(1 - np.abs(Z - .44) / .10, 0, 1)); C = np.where(mark[..., None], np.array((.95, .16, .45)), C); G.grid(P, C)


LOCK = np.random.default_rng(6).random((170, 7))
def hair(B, head, ph):
    """Long loose hair: locks of fine strands that leave the back of the head and wave behind her. head(P) puts points of the head on the body."""
    s = np.linspace(0, 1, 26)
    for i, q in enumerate(LOCK):
        k = i % 10; a = (k / 9 - .5) * 2.5 + .30 * (q[0] - .5); o = head(np.array([[3.45 * math.sin(a), 1.7 + 2.5 * math.cos(a), 2.6 - 6.5 * q[1]]]))[0]; l = 21 + 15 * q[2]; lag = 1.1 * math.sin(k * 2.1) + .35 * q[3]
        P = o + np.stack([math.sin(a) * 4.5 * s * (1 - .5 * s) + (1.5 * np.sin(ph - 4.2 * s - lag) + .5 * (q[4] - .5) * 3) * s, l * s ** .92, -(3 + 11 * q[1]) * s - 5 * s ** 2 + 2.3 * np.sin(ph - 5 * s - lag) * s + 4.2 * s * (1 - s)], -1); tone = (.55 + 2.0 * q[5] ** 2) * (1 + .5 * np.sin(math.pi * s) ** 6 + .9 * s ** 2); B.tube(P, np.interp(s, (0, .15, .6, 1), (.34, .40, .30, .03)) * (.7 + .7 * q[6]), HAIR[None] * tone[:, None], 6)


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
    for s, z0, end, lag in ((-1, 19, (-13, 78, 8), 0.), (1, 17, (13, 71, -5), 1.6)):
        o = body(np.array([s * 4.8, 2.2, z0])); ribbon(S, lambda t: o + np.outer(t, end) + np.stack([3.4 * np.cos(TAU * 1.05 * t - ph - lag) * t, 0 * t, (5.6 * np.sin(TAU * 1.25 * t - ph - lag) + 1.6 * np.sin(TAU * 2.6 * t - 2 * ph)) * t ** .7 - 9 * t * (1 - t)], -1), 3.5, lag, ph)
    for s, l in ((-1, 27), (1, 33)): o = body(np.array([s * 1.2, 4.4, 4.6])); ribbon(S, lambda t: o + np.stack([s * 3 * t + 1.6 * np.sin(ph - 4 * t + s) * t, l * t ** .9, -20 * t + 3.2 * np.sin(ph - 5 * t + s) * t], -1), 2.1, s * 1.3, ph, .06)
    # the head: her hair is close to the skull, one high knot with a silver crown, and long loose locks behind
    G, Z = Body(), Body(); lady(G); hair_mass(Z, HAIR * 1.25, lambda lag: math.sin(ph - lag), ((5.5, .1, .6, .1), (5.15, 1.8, .7, 2.0), (4.2, 2.95, .8, 3.35), (2.4, 3.5, 1.1, 3.9), (0, 3.6, 1.3, 4.0), (-2.5, 3.3, 2.1, 3.5), (-5, 2.7, 3.4, 2.7), (-7.5, 1.8, 5.0, 1.8), (-9.5, .2, 6.2, .2)), 3.5)
    for k in (-1, 1):          # hair combed from the middle to the sides: it makes the forehead round
        for j in range(4): u = np.linspace(0, 1, 26); x = 3.25 * np.sin(.04 + 1.42 * u); z = 4.5 - .16 * j * (1 - u) - (3.6 + .25 * j) * u ** 3.2; Z.tube(xyz([k * x, -3.95 * np.sqrt(np.clip(1 - (x / 3.5) ** 2 - (z / 5.3) ** 2, 0, 1)) - .12, z], -1), np.interp(u, (0, .5, 1), (.42, .50, .22)), HAIR * (1.0 + .35 * (j % 3)), 8)
    s = np.linspace(0, 1, 90); a = TAU * 2.6 * s; rr = np.interp(s, (0, .5, 1), (1.9, 1.7, .3)); th = np.linspace(0, TAU, 14, endpoint=False)[None]; Z.tube(xyz([rr * np.cos(a), 1.7 + rr * np.sin(a), 5.0 + 5.4 * s], -1), np.interp(s, (0, .1, .8, 1), (.9, 1.15, .95, .3)), HAIR * (1.3 + .55 * np.sin(5 * th + 30 * s[:, None]))[..., None], 14)
    a = np.linspace(-2.75, -.39, 40); G.tube(xyz([2.55 * np.cos(a), 1.5 + 2.3 * np.sin(a), 5.75 + .9 * np.sin(math.pi * np.linspace(0, 1, 40))], -1), .20 + .16 * np.abs(np.sin(8 * a)), SILVER, 8); G.ball((0, -1.0, 6.9), (.45, .35, .7), ROSE, 9)
    for k in (-2, -1, 0, 1, 2): G.tube(xyz([k * .55 + k * .40 * s[::9], -.8 + 1.2 * s[::9], 6.6 + (2.3 - .32 * abs(k)) * s[::9] ** .8], -1), np.interp(s[::9], (0, .5, 1), (.12, .24, .03)), SILVER, 7)
    for k in (-1, 1):          # a long pin with beads that swing, an ear drop, and a thin lock in front of the ear
        G.tube([(k * 1.2, 1.7, 6.6), (k * 5.2, 2.2, 7.6)], (.14, .20), SILVER, 7); bead = lambda q: np.array([k * 5.1 + .5 * math.sin(ph - q) * q, 2.2 + 2.1 * q + .5 * math.sin(ph - 1.5 * q) * q, 7.3 - 2.3 * q])
        for q in np.linspace(.15, 1.5, 7): G.ball(bead(q), .27 if q < 1.4 else .5, SILVER if q < 1.4 else ROSE, 7)
        G.ball((k * 2.95, .1, -1.9), .30, SILVER, 7); u = np.linspace(0, 1, 30); Z.tube(xyz([k * (2.75 + .35 * np.sin(3 * u)) + .5 * np.sin(ph - 3 * u) * u, -2.0 + 7.5 * u ** 1.7 + .7 * np.sin(ph - 3 * u + k) * u, 2.4 - 10.5 * u], -1), np.interp(u, (0, .3, 1), (.30, .34, .03)), HAIR * 1.5, 7)
    at = body(np.array([0, -.4, 32.4])); H = M @ rot(0, -.60 + .03 * w(1))
    head = lambda V: V * .92 @ H.T + at
    for V, F, C in zip(G.V, G.F, G.C): K.V.append(head(V)); K.F.append(F + K.n); K.C.append(C)
    K.n += G.n; Z.V = [head(V) for V in Z.V]; hair(Z, head, ph); b, c, h = Batch(), Batch(), Batch(); add(b, S); add(c, K); add(h, Z); b.out('silk', 'silk'); c.out('skin', 'skin'); h.out('hair', 'hair'); T.out('steel', 'steel', False)


Q = np.random.default_rng(8).random((170, 7))
def flames(f, yaw):
    """Cold light that leaves the hem and the ribbons, and grains of ice."""
    t = (f / NF + Q[:, 0]) % 1; low = Q[:, 1] < .62; P = np.stack([np.where(low, -30 - 22 * Q[:, 2] - 16 * t, -22 - 58 * Q[:, 2] - 8 * t), 22 * (Q[:, 3] - .5) * np.where(low, 1, .7), np.where(low, 24 + 20 * Q[:, 4], 78 + 9 * (Q[:, 4] - .5)) + 5 * t], -1); heat = np.zeros((CW * DEN,) * 2); k = np.sin(math.pi * t); splat(heat, project(P, yaw), project(P - (7, 0, 0), yaw), (2.2 + 2 * Q[:, 5]) * DEN * .8, k * .085); e = Q[:, 6] < .40; emb = np.zeros_like(heat); splat(emb, project(P[e] + (6, 0, 3), yaw), project(P[e] + (3, 0, 3), yaw), np.full(e.sum(), .42 * DEN), k[e]); return heat, emb


run(build, flames)
