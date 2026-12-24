"""The small houses and sheds of Chu Tiên Trấn, old and poor, as own models. No pixel of the original art is used.
From the original files come only the footprint, the cut into pieces, the outline of the flat shadows, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P min-fang.py -- OUT_FOLDER RESOURCE_ID [samples]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
import runpy, sys, zlib
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 24
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib'); SRC = A['load'](A['original'](A['res'](RID))); FR = [SRC['frame'](k) for k in range(SRC['n'])]
R = np.random.default_rng(zlib.crc32(RID.encode())); g = Batch()
MAT.update(tile=material('tile', .85, .50, .70, 1.8, moss=.9, dirt=.8, streak=.5), lime=material('lime', .95, .26, .24, 1.3, peel=.06, streak=.12, crack=.25, dirt=.6), timber=material('timber', .85, .28, .40, .9, streak=.35, dirt=.75),
           foot=material('foot', .95, .34, .6, 1.8, moss=.3, dirt=.7), brick=material('brick', .9, .3, .45, 1.1, dirt=.6), paving=material('paving', .9, .30, .35, .7, crack=.4, dirt=.65), rag=material('rag', 1, .5, .5, .8, moss=.5, dirt=.9), straw=material('straw', 1, .3, .4, .4, dirt=.35))
TILE, UNDER, CREST = np.array((.100, .108, .125)), (.010, .010, .011), np.array((.20, .19, .175))
WOOD, WOOD2, PALE, DARK = np.array((.100, .078, .056)), np.array((.055, .044, .034)), np.array((.24, .20, .155)), (.009, .009, .010)
BLUE, WHITE, SAND = np.array((.36, .39, .44)), np.array((.50, .51, .50)), np.array((.40, .355, .285)); EARTH, SLAB, BRICK, STONE = np.array((.165, .145, .098)), np.array((.40, .41, .42)), np.array((.085, .096, .118)), np.array((.42, .40, .36))

# id: where the near corner is on the picture, the way the ridge runs, the length, the depth, and the section of the roof as (v, z): near eave, ridge, far eave
P = {'min-fang-066-1c': (248, 352, 'a', 230, 156, (-9, 133), (76, 221), (161, 133)), 'min-fang-070-b1': (248, 341, 'a', 220, 145, (-8, 133), (70, 217), (151, 135)), 'min-fang-070-d2': (240, 338, 'a', 220, 145, (-6, 131), (71, 212), (151, 134)),
     'min-fang-071-1': (244, 337, 'a', 221, 140, (-11, 132), (70, 216), (147, 136)), 'min-fang-076-2': (172, 350, 'b', 228, 158, (-29, 124), (84, 211), (169, 131)), 'min-fang-077-2': (301, 366, 'a', 270, 107, (-15, 119), (57, 196), (132, 121)),
     'min-fang-078-2': (190, 307, 'b', 203, 131, (-8, 117), (64, 192), (141, 118)), 'min-fang-078-5': (219, 306, 'a', 200, 132, (-8, 117), (64, 192), (141, 118)),
     'min-fang-066-2b': (240, 347, 'a', 228, 144, (-9, 134), (72, 218), (152, 133)), 'min-fang-066-2c': (240, 347, 'a', 228, 144, (-9, 134), (72, 218), (152, 133)), 'min-fang-070-a4': (150, 272, 'b', 173, 115, (-13, 112), (57, 165), (129, 119)), 'min-fang-070-b3': (217, 276, 'a', 169, 118, (-13, 112), (58, 165), (131, 119)),
     'min-fang-078-1': (300, 334, 'a', 270, 70, (-4, 156), (30, 201), (72, 132)), 'min-fang-078-3': (340, 343, 'a', 308, 81, (-3, 128), (38, 181), (112, 88)), 'min-fang-059-1b': (168, 272, 'a', 132, 116, (0, 150), (58, 150), (116, 150)), 'min-fang-067-d': (270, 433, 'b', 253, 216, (68, 178), (148, 252), (256, 168))}
CUT = {'min-fang-066-1c': ((0, 0), (128, 1), (250, 1)), 'min-fang-070-b1': ((0, 0), (246, 0)), 'min-fang-070-d2': ((0, 0), (236, 0)), 'min-fang-071-1': ((0, 0), (236, 0)), 'min-fang-076-2': ((0, 0), (196, 0)), 'min-fang-077-2': ((0, 0), (210, 0), (302, 0)),
       'min-fang-078-2': ((0, 0), (212, 0), (215, 0), (377, 0)), 'min-fang-078-5': ((0, 1), (202, 0)), 'min-fang-066-2b': ((0, 0), (236, 0)), 'min-fang-066-2c': ((0, 0), (236, 0)), 'min-fang-070-a4': ((0, 0), (170, 0)), 'min-fang-070-b3': ((0, 1), (215, 0)),
       'min-fang-078-1': ((0, 0), (294, 0)), 'min-fang-078-3': ((0, 0), (284, 0)), 'min-fang-059-1b': ((0, 0), (65, 0), (145, 0), (167, 0), (249, 0)), 'min-fang-067-d': ((0, 0), (320, 1), (0, 162), (320, 162))}
X, Y, AX, L, D, EN, RI, EF = P[RID]; ORG[:] = [X, Y]; KIND = RID[9:]
at = (lambda u, v, z: (-u, v, z)) if AX == 'a' else (lambda u, v, z: (-v, u, z))   # u: along the ridge from the near corner. v: into the house. z: up
SG = 1 if AX == 'a' else -1


def box(mat, u, v, z, col, j=0., bent=0.):
    a, b = ((-u[1], -u[0]), v) if AX == 'a' else ((-v[1], -v[0]), u); g.box(mat, a, b, z, col, j, bent)


def tube(mat, Q, r, col, m=7, rough=.1): g.tube(mat, [at(*q) for q in Q], r, col, m, rough)
def turn(mat, q, prof, col, m=14): g.turn(mat, at(*q), prof, col, m)
def on(face, c, s, z, mat, col, d=0., th=3., j=0., bent=0.):
    """A piece on the front (v = c) or on the end wall (u = c). d is how far it stands out."""
    box(mat, *((s, (c - d, c - d + th)) if face == 'f' else ((c - d, c - d + th), s)), z, col, j, bent)


def plate(u0, u1, Q, mat, col):                             # an upright plate across the house, with the outline Q of (v, z)
    n = len(Q); g.add(mat, [at(u, v, z) for u in (u0, u1) for v, z in Q], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], col)


ph = R.uniform(0, 6, 4); wob = lambda u, v: 1.2 * np.sin(u * .045 + ph[0]) * np.sin(v * .05 + ph[1]) + .8 * np.sin(u * .13 + ph[2] + v * .08)
def slope(e, r, knee=None):                                  # t = 0 is the eave, t = 1 the ridge
    def f(u, t):
        if knee: k = .27; v, z = (e[0] + (knee[0] - e[0]) * t / k, e[1] + (knee[1] - e[1]) * t / k) if t < k else (knee[0] + (r[0] - knee[0]) * (t - k) / (1 - k), knee[1] + (r[1] - knee[1]) * (t - k) / (1 - k))
        else: v, z = e[0] + (r[0] - e[0]) * t, e[1] + (r[1] - e[1]) * t - 3.5 * math.sin(math.pi * t)
        return at(u, v, z + wob(u, v))
    return f


def grass(f, u0, u1, n):                                    # old grass and moss between the slates
    for _ in range(n):
        q, t = R.uniform(u0, u1), R.uniform(.05, .97); c0 = np.array((.150, .118, .020) if R.random() < .4 else (.095, .095, .030))
        for _ in range(R.integers(10, 30)):
            x, y = float(np.clip(q + R.normal(0, 5), u0 + 2, u1 - 2)), float(np.clip(t + R.normal(0, .035), 0, 1)); p0, p1 = np.array(f(x, y)), np.array(f(x + R.normal(0, 1.6), max(y - R.uniform(.012, .034), 0))); g.tube('foot', [p0 + (0, 0, 1.0), (p0 + p1) / 2 + (0, 0, R.uniform(1.8, 2.8)), p1 + (0, 0, 1.6)], (R.uniform(.6, 1.2), .7, .15), c0 * R.uniform(.5, 1.5), 5)


def roof(u0, u1, en, ri, ef, edge=WOOD, crest=None, knee=None, moss=60):
    near, far = slope(en, ri, knee), slope(ef, ri); s = (lambda f, c: g.slabs('tile', f, u0, u1, c, UNDER, row=15.5, width=(7.5, 12), wear=1.3)); s(near, TILE); s(far, TILE * .75); grass(near, u0 + 4, u1 - 4, moss); u = u0 - 1
    while u < u1:                                            # broken slates or mortar on the ridge
        w = min(R.uniform(11, 24), u1 + 1 - u); z = ri[1] + wob(u, ri[0]); box('foot' if crest is not None else 'tile', (u + .2, u + w - .2), (ri[0] - 4, ri[0] + 3.4), (z - 3, z + 3 + R.uniform(-.6, 1.2)), TILE * 1.3 if crest is None else crest, .2, .8); u += w
    for q, k in ((u0 - 1, 1), (u1 + 1, .8)):
        g.tube('timber', [np.array(near(q, t)) + (0, 0, 1) for t in np.linspace(-.02, 1, 14)], 2.9, edge * k, 8, .12); g.tube('timber', [np.array(far(q, t)) + (0, 0, 1) for t in np.linspace(-.02, 1, 14)], 3.1, edge * k * .75, 8, .12)
    for k in range(int((u1 - u0) / 10)): u = u0 + 6 + k * 10; p, q = np.array(near(u, .0)), np.array(near(u, .16)); g.tube('timber', [p - (0, 0, 3), q - (0, 0, 3)], 1.4, WOOD2, 6)


def bricks(face, c, s0, s1, z0, z1, much, col=BRICK, d=.35, size=(14, 8.4)):
    """Bricks that show where much(s, z) is high. The edge of such a place is ragged."""
    q = R.uniform(0, 6, 4); n = int((z1 - z0) / size[1])
    for i in range(n):
        z = z0 + i * size[1]; s = s0 - (size[0] / 2 if i % 2 else 0)
        while s < s1:
            a, b = max(s, s0), min(s + size[0], s1); m = (a + b) / 2; s += size[0]; wave = .30 * math.sin(m * .11 + q[0] + z * .05) * math.sin(z * .13 + q[1]) + .18 * math.sin(m * .23 + q[2] - z * .17)
            if b - a > 1.5 and (face == 'f' or z + size[1] < min(LINE(a), LINE(b)) - 6) and much(m, z) + wave + R.uniform(-.16, .16) > .5: on(face, c, (a + .6, b - .6), (z + .6, z + size[1] - .6), 'brick', col * R.choice((.45, .7, .9, 1.2, 1.8), p=(.25, .3, .25, .14, .06)), d + R.uniform(-.2, .25), 3, .15, .4)


def quoins(z0, z1, col, u=0., v=0., faces='fs', out=1.0):   # uneven stones at a corner
    z, k = z0, 0
    while z < z1 - 3:
        h = R.uniform(4.6, 6.6); a, b = (R.uniform(9, 14), R.uniform(4, 7)) if k % 2 else (R.uniform(4, 7), R.uniform(9, 14))
        box('brick', (u - out, u + a if 'f' in faces else u + 4), (v - out, v + b if 's' in faces else v + 4), (z + .3, z + h - .3), col, .3, .5); z += h; k += 1


def base(face, c, s0, s1, h=33, col=EARTH, d=2.2):          # rough field stones at the foot
    z = 0
    while z < h - 2:
        dz = min(R.uniform(8, 12), h - z); s = s0 - R.uniform(0, 6)
        while s < s1: w = R.uniform(10, 21); a, b = max(s, s0), min(s + w, s1); s += w; b - a > 1.5 and on(face, c, (a + .2, b - .2), (z + .2, z + dz - .2), 'foot', col, d + R.uniform(-.7, .8), 5, .3, .7)
        z += dz


def lattice(face, c, s0, s1, z0, z1, col=PALE, frame=3.4):
    bar = lambda s, z, d=0.: on(face, c, s, z, 'timber', col, d, 1.5, .15, .15); on(face, c, (s0, s1), (z0, z1), 'dark', DARK, -3, 1)
    for s in ((s0 - frame, s0), (s1, s1 + frame)): on(face, c, s, (z0 - frame, z1 + frame), 'timber', WOOD * 1.3, 2, 5, .15, .6)
    for z in ((z0 - frame, z0), (z1, z1 + frame)): on(face, c, (s0 - frame, s1 + frame), z, 'timber', WOOD * 1.3, 2.2, 5, .15, .6)
    n = max(3, round((s1 - s0) / 5)); m = max(3, round((z1 - z0) / 5.5))
    for i in range(1, n): s = s0 + (s1 - s0) * i / n; bar((s - .5, s + .5), (z0, z1))
    for i in range(1, m): z = z0 + (z1 - z0) * i / m; bar((s0, s1), (z - .5, z + .5))
    for i in range(3):                                       # open squares in the pattern
        s, z = s0 + (s1 - s0) * (.2 + .3 * i), z0 + (z1 - z0) * R.choice((.25, .5)); on(face, c, (s - 3, s + 3), (z - 3.4, z + 3.4), 'dark', DARK, .8, 1); [bar(q, w, 1.2) for q, w in (((s - 3.6, s + 3.6), (z - 4, z - 3)), ((s - 3.6, s + 3.6), (z + 3, z + 4)), ((s - 3.6, s - 2.6), (z - 4, z + 4)), ((s + 2.6, s + 3.6), (z - 4, z + 4)))]


def planks(face, c, s0, s1, z0, z1, w=7, col=WOOD, d=0., lying=False):
    lo, hi = (z0, z1) if lying else (s0, s1); n = max(1, round((hi - lo) / w))
    for k in range(n): q = (lo + (hi - lo) * k / n + .25, lo + (hi - lo) * (k + 1) / n - .25); on(face, c, *(((s0, s1), q) if lying else (q, (z0, z1))), 'timber', col, d + R.uniform(-.3, .3), 1.6, .3, .25)


def post(u, v, z0, z1, r=3.6, col=WOOD): tube('timber', [(u + R.uniform(-.6, .6), v + R.uniform(-.6, .6), z) for z in np.linspace(z0, z1, 6)], r, col, 9, .09)
KNEE = (6, 136) if KIND == '076-2' else None
def under(v, en=EN, ri=RI, ef=EF):
    if KNEE and v < ri[0]: return en[1] + (KNEE[1] - en[1]) * (v - en[0]) / (KNEE[0] - en[0]) if v < KNEE[0] else KNEE[1] + (ri[1] - KNEE[1]) * (v - KNEE[0]) / (ri[0] - KNEE[0])
    return en[1] + (ri[1] - en[1]) * (v - en[0]) / (ri[0] - en[0]) if v < ri[0] else ef[1] + (ri[1] - ef[1]) * (ef[0] - v) / (ef[0] - ri[0])


LINE = lambda v: under(v)
def shell(col, thick=12, u0=0., u1=None, d=None, beam=None, sec=None):
    """The two end walls up to the roof, the back wall, and the crooked timbers of the gable that we see."""
    u1, d, sec = u1 or L, d or D, sec or (EN, RI, EF); top = lambda v: under(v, *sec) - 6; beam = beam or sec[0][1] - 1; Q = [(0, 0), (d, 0), (d, top(d)), (sec[1][0], sec[1][1] - 8)] + ([(KNEE[0], KNEE[1] - 6)] if KNEE else []) + [(0, top(0))]
    for a in (u0, u1 - thick): plate(a, a + thick, Q, 'lime', col)
    box('dark', (u0 + 2, u1 - 2), (d - 4, d - 1), (0, top(d) - 2), (.05, .046, .04)); n = 5; Z = [beam + R.uniform(-1.8, 1.8) for _ in range(n + 1)]
    for k in range(n): tube('timber', [(u0 - 1, d * k / n, Z[k]), (u0 - 1, d * (k + 1) / n, Z[k + 1])], 2.4, WOOD, 7)
    m = sec[1][0]; tube('timber', [(u0 - 1, m + R.uniform(-1.5, 1.5), z) for z in np.linspace(beam, sec[1][1] - 8, 6)], 2.3, WOOD, 7)


def feet(us, v=0., high=50, reach=27, thick=11):              # the brick buttress that steps down in front of an end wall
    Q = [(v + 1, 0), (v - reach, 0), (v - reach, 8), (v - reach + 7, 14), (v - reach + 11, 27), (v - 9, 35), (v - 4, high), (v + 1, high)]
    for u in us:
        plate(u, u + thick, Q, 'brick', BRICK * 1.1)
        for (v0, z0), (v1, z1) in zip(Q[1:], Q[2:]): tube('foot', [(u + thick / 2 - 3, v0, z0), (u + thick / 2 - 3, v1, z1)], 2.6, STONE * 1.15, 6, .15); tube('foot', [(u + thick / 2 + 3, v0, z0), (u + thick / 2 + 3, v1, z1)], 2.6, STONE * .8, 6, .15)
        for i in range(4): bricks('s', u, v - reach + (0, 7, 11, 17)[i], v, i * 8.4, i * 8.4 + 8.5, lambda s, z: 1.2, BRICK, .8)


def table(u, v, z, w=14, d=20, h=17):
    box('timber', (u, u + w), (v, v + d), (z + h - 2, z + h), PALE * .8, .1, .4)
    for a in (1, w - 3): [box('timber', (u + a, u + a + 2), (v + b, v + b + 2), (z, z + h - 2), PALE * .55) for b in (1, d - 3)]


def stool(u, v, z): table(u, v, z, 7, 7, 10)
def lamp(q, power): l = bpy.data.lights.new('fill', 'POINT'); l.energy, l.shadow_soft_size, l.color = power, 25, (1, .92, .82); o = bpy.data.objects.new('fill', l); SC.collection.objects.link(o); o.location = M(at(*q))[0]


def inside(u0, u1, d, floor=8, v0=0, col=(.075, .066, .055), wall=(.060, .054, .047)):      # a dark room with an earth floor
    box('paving', (u0, u1), (v0, d), (floor - 3, floor), col, 0, .2); box('lime', (u0, u1), (d - 6, d - 4), (0, 125), wall)


def h066():
    r = 18; shell(SAND * .85); roof(-4, L + 7, EN, RI, EF); lamp((158, 60, 80), 9e4); inside(12, L - 12, D, 4, r, (.17, .17, .175)); wall = lambda s, z: box('lime', s, (r, r + 5), z, SAND)
    for s in ((12, 34), (106, 130), (186, 219)): wall(s, (0, 134))
    wall((34, 106), (0, 38)); base('f', r, 12, 131, 33); base('f', r, 184, 219, 33); base('f', 0, 0, 13, 33); base('f', 0, 218, 230, 33); base('s', 0, 0, D, 33); base('s', L - 12, -1, r + 2, 33); lattice('f', r, 40, 100, 42, 112)
    RED = np.array((.20, .105, .070)); near = lambda s0, w: (lambda s, z: 1.25 - abs(s - s0) / w); SMALL = (10.5, 6.2)
    bricks('f', r, 106, 130, 34, 128, near(127, 14), RED, size=SMALL); bricks('f', r, 12, 34, 34, 128, near(20, 22), size=SMALL); bricks('f', r, 186, 218, 34, 128, near(192, 22), RED * .8, size=SMALL); bricks('f', r, 100, 118, 34, 60, near(104, 20), size=SMALL); bricks('f', r, 30, 108, 33, 38, lambda s, z: 1)
    bricks('s', 0, 0, D, 34, 128, lambda s, z: .95 - min(s, D - s) / 60 + (.2 if z < 60 else 0), size=SMALL); bricks('s', 0, 6, 60, 136, 175, near(20, 30), size=SMALL)
    for u in (0, L - 12): quoins(33, 134, SAND, u, 0, 'fs' if u == 0 else 'f')
    for s in ((130, 134), (182, 186)): on('f', r, s, (0, 130), 'timber', WOOD * 1.2, 3, 12, .1, .5)
    on('f', r, (132, 184), (0, 9), 'timber', PALE, 3.5, 5, .1, .4); planks('s', 182, r, r + 34, 8, 122, 8, WOOD * .8)
    for k in range(6): [box('paving', (134 + i * 12, 145.6 + i * 12), (r + 4 + k * 14, r + 17.6 + k * 14), (5, 7.5), (.20, .20, .21), .25, .3) for i in range(4)]
    for k in range(10):                                      # chimney
        z = 150 + k * 7; [box('brick', u, v, (z + .3, z + 6.7), BRICK * R.choice((.8, 1.2, 2.2, 3.2)), .2, .4) for u, v in (((1, 10), (112, 117)), ((10.4, 20), (112, 117)), ((1, 6), (117, 125)), ((1, 6), (125.4, 133)), ((15, 20), (117, 133)), ((1, 20), (128, 133)))]
    box('dark', (3, 18), (114, 131), (150, 213), DARK)


def h070b():
    r = 19; shell(BLUE); roof(-4, L + 6, EN, RI, EF); wall = lambda s, z: box('lime', s, (r, r + 5), z, WHITE * .62)
    for s in ((12, 42), (79, 140), (177, 209)): wall(s, (0, 130)); base('f', r, *s, 33)
    for s in ((42, 79), (140, 177)):
        on('f', r, s, (0, 126), 'dark', DARK, -7, 1); [on('f', r, q, (14, 126), 'timber', WOOD * 1.2, 2.5, 9, .15, .5) for q in ((s[0], s[0] + 4), (s[1] - 4, s[1]))]; planks('f', r, s[0] + 4, s[0] + 22, 20, 124, 5, WOOD2 * .9, -2); on('f', r, s, (12, 20), 'timber', PALE, 3, 9, .1, .5); on('f', r, (s[0] + 22, s[1] - 4), (20, 124), 'timber', WOOD2 * .5, -5, 1)
    for u in (0, 98, 208): box('lime', (u + .5, u + 11.5), (-.5, r), (0, 131), WHITE); base('f', 0, u - .5, u + 12.5, 33); base('s', u, -1, r, 33)
    for s0, s1 in ((12, 98), (110, 208)):
        s = s0
        while s < s1: w = min(R.uniform(15, 27), s1 - s); box('paving', (s + .3, s + w - .3), (3 + R.uniform(-1, 1), r - 1), (0, 14 + R.uniform(-1, .6)), SLAB, .25, .9); s += w
    base('s', 0, 0, D, 34); bricks('s', 0, 28, 62, 40, 70, lambda s, z: .85 - ((s - 45) / 26) ** 2 - ((z - 55) / 22) ** 2, np.array((.20, .15, .085)))
    for u in (0, 208): quoins(33, 131, STONE * 1.05, u, 0, 'fs' if u == 0 else 'f')
    for z in np.arange(36, 90, 6): box('brick', (0, 5), (D - R.uniform(5, 12), D + 1.2), (z, z + 5), STONE * .7, .3, .4)


def h070d():
    shell(BLUE); roof(-4, L + 6, EN, RI, EF); box('lime', (.5, L - .5), (-.5, 5), (0, 130), WHITE); base('f', 0, 0, L, 33, EARTH * 1.1); base('s', 0, 0, D, 33)
    bricks('f', 0, 150, 200, 33, 62, lambda s, z: .8 - ((s - 172) / 28) ** 2 - ((z - 42) / 14) ** 2, np.array((.26, .20, .12))); bricks('s', 0, 4, D - 4, 136, 200, lambda s, z: .42, STONE * .55, 1.0, (13, 7.5)); bricks('s', 0, 64, D, 40, 125, lambda s, z: .28, STONE * .7, 1.0, (13, 7))
    s0, s1, z0, z1 = 24, 60, 54, 103; on('s', 0, (s0, s1), (z0, z1), 'dark', DARK, .7, 1)
    for s in ((s0 - 3, s0 + 1), (s1 - 1, s1 + 3)): on('s', 0, s, (z0 - 3, z1 + 3), 'timber', WOOD * 1.2, 2.4, 3, .1, .9)
    for z in ((z0 - 4, z0), (z1 - 1, z1 + 3)): on('s', 0, (s0 - 3, s1 + 3), z, 'timber', WOOD * 1.2, 2.8, 3, .1, .9)
    tube('timber', [(-2, 41, z0), (-2, 43, 74), (-2, 40, 90), (-2, 42, z1)], 1.9, WOOD * 1.5, 6); tube('timber', [(-2, s0, 80), (-2, 40, 77), (-2, s1, 82)], 1.9, WOOD * 1.5, 6)
    for z in np.arange(56, 84, 6): box('brick', (-1.4, 4), (s1 + 1 - R.uniform(0, 5), s1 + R.uniform(6, 13)), (z, z + 5), STONE * .8, .3, .5)
    quoins(33, 62, STONE * 1.15); [box('brick', (-1, 4), (D - R.uniform(4, 11), D + 1.2), (z, z + 5), STONE * .75, .3, .4) for z in np.arange(50, 126, 6.5)]
    s = 0.
    while s < D: w = min(R.uniform(8, 15), D - s); box('brick', (-1.6, 3), (s + .3, s + w - .3), (131, 137.5 + R.uniform(-.8, .8)), STONE * .95, .2, .5); s += w
    for k in range(3): box('brick', (L - 6, L + 1), (-1.2, 4), (44 + k * 8, 50 + k * 8), STONE * .6, .3, .5)


def h071():
    r = 47; grey = np.array((.140, .134, .146)); shell(grey, 9, beam=133); roof(-4, L + 6, EN, RI, EF, CREST * 1.1, CREST * 1.25); box('foot', (9, L - 9), (9, r + 5), (0, 9), SLAB * .5, 0, .5); lamp((110, 30, 90), 4e4)
    for i in range(3):
        s = 9 - R.uniform(0, 9)
        while s < L - 9: w = R.uniform(14, 23); a, b = max(s, 9), min(s + w, L - 9); s += w; b - a > 2 and box('paving', (a + .3, b - .3), (10 + i * 12.4, 22 + i * 12.4), (8, 14 + R.uniform(-.4, .4)), SLAB * (.95, .8, .6)[i], .25, .4)
    for u in (0, L - 10): box('lime', (u - .4, u + 10), (-3, 4), (0, 131), grey * 1.7, 0, .5); base('f', -3, u - .5, u + 10.5, 36, SLAB * .55); base('s', u, -4, r if u else D, 34, SLAB * .45, 1.4)
    planks('f', r, 9, L - 9, 14, 150, 11, WOOD * .85, lying=True)
    for u in (62, 92, 122): on('f', r, (u, u + 22), (15, 122), 'lime', grey * (1.0, 1.4, 1.1)[(u - 62) // 30], 3 + (u % 4) * 2, 2)
    for u in (55, 86, 116, 148): on('f', r, (u, u + 5), (14, 150), 'timber', WOOD2, 6, 6, .1, .4)
    for z in (131, 138): on('s', 0, (0, D), (z - 2, z + 2), 'timber', grey, 2.5, 4, 0, .8)
    for s, h in ((48, 30), (94, 36)): tube('timber', [(-1, s, 139), (-1, s, 139 + h)], 3, grey * 2.4, 7); tube('timber', [(-1, s - 1, 138 + h), (-1, s + 15, 147 + h)], 3, grey * 2.4, 7)
    on('s', 0, (0, D), (34, 41), 'timber', grey * .6, 1.6, 3, 0, .8)
    c, zc = 76, 86; INK = np.array((.045, .085, .108)); line = lambda Q, rr=2.0, col=INK: tube('foot', [(-.6, c + s, zc + z) for s, z in Q], rr, col, 7, .12)      # the word for a pawn shop, in old writing
    for Q in (((0, 38), (0, 28)), ((-11, 35), (-9, 30), (-5, 27)), ((11, 35), (9, 30), (5, 27)), ((-19, 10), (-17, 20), (-12, 24), (12, 24), (17, 20), (19, 10)), ((-7, 18), (7, 18), (7, 8), (-7, 8), (-7, 18)), ((-9, 2), (9, 2), (13, -5), (13, -20), (8, -29), (-8, -29), (-13, -20), (-13, -5), (-9, 2)), ((0, 2), (0, -29)), ((-13, -13), (13, -13))): line(Q)
    for a, b in ((-1.1, 1.1), (2.04, 4.24)): t = np.linspace(a, b, 24); line(np.stack([np.cos(t) * 37, 2 + np.sin(t) * 40], -1), 1.1, grey * .45)
    for a, h in ((90, 23), (195, 15), (330, 17), (262, 21)): k = math.radians(a); tube('timber', [(-2, 26, 80), (-1, 26 + math.cos(k) * h, 80 + math.sin(k) * h)], (5, .8), grey * 2.6, 6)      # a star of wood
    for s, z in ((118, 96), (122, 62)): line([(s - c - 7, z - zc), (s - c, z - zc + 9), (s - c + 7, z - zc)], 1.1, grey * .55)


def h076():
    shell(WHITE, 12, beam=133); roof(-3, L + 6, EN, RI, EF, WOOD * 1.3, None, KNEE, 80); lamp((110, 12, 70), 1.1e5); r = 31; box('dark', (12, L - 12), (0, r + 4), (0, 6), DARK); box('lime', (12, L - 12), (r, r + 4), (0, 160), BLUE * .75)
    for k in range(18): [box('brick', (12 + k * 11.4, 22.8 + k * 11.4), (i * 9 - 4, i * 9 + 4.6), (4, 9 + R.uniform(-.4, .4)), BRICK * 1.2, .35, .4) for i in range(4)]
    bricks('f', r, 12, L - 12, 9, 125, lambda s, z: 1.2 - z / 95); bricks('s', 0, 0, D, 0, 125, lambda s, z: 1.45 - z / 42 + (.55 if min(s, D - s) < 26 and z < 75 else 0)); bricks('f', -4, 0, L, 0, 6, lambda s, z: 1.2); bricks('s', 0, 78, D - 10, 138, 195, lambda s, z: .5, BRICK * 1.4)
    s = 0.
    while s < D: w = min(R.uniform(9, 17), D - s); box('brick', (-1.8, 3), (s + .3, s + w - .3), (134, 141 + R.uniform(-1, 1)), SAND * 1.05, .2, .6); s += w
    bricks('s', L - 12, -2, r, 0, 125, lambda s, z: 1.3 - z / 75); feet((0, L - 11)); quoins(48, 126, STONE * 1.1); quoins(48, 126, STONE * .6, L - 12, 0, 'f')
    t = np.linspace(0, TAU, 34); RUST = np.array((.42, .25, .20))         # a faded red mark, painted long ago
    for a, b, k in ((17, 32, 1), (14, 28, .9)): tube('lime', [(-.15, 88 + math.cos(x) * a, 76 + math.sin(x) * b) for x in t], .8, RUST * k, 5, .4)
    for z in (60, 70, 80, 90): tube('lime', [(-.15, 78 + R.uniform(-2, 2), z), (-.15, 97 + R.uniform(-2, 2), z + 1)], .8, RUST, 5, .5)
    for z in (62, 80): tube('lime', [(-.15, 88, z - 6), (-.15, 88, z + 9)], .8, RUST, 5, .5)
    for z in (9, 27, 45, 62): box('timber', (14, 40), (3, 17), (z, z + 2.6), PALE * 1.7, .1, .3)      # shelf
    for u, v in ((13, 2), (13, 15), (38, 2), (38, 15)): box('timber', (u, u + 2.4), (v, v + 2.4), (6, 74), PALE * 1.5, .1, .3)
    planks('f', r - 2, 44, 72, 8, 78, 7, WOOD * .7); on('f', r, (100, 160), (78, 95), 'timber', WOOD2 * .8, 3, 3, 0, .8)
    for k in range(4): turn('timber', (134, 14, 8 + k * 8), [(8.5, 0), (9.5, 2), (9.2, 6), (8.2, 8)], PALE * (.9 if k % 2 else .7), 14)      # baskets
    turn('timber', (176, 14, 8), [(9, 0), (15, 6), (17, 14), (15.6, 14.5), (8, 5)], PALE * .55, 16); [turn('timber', (158, 17, 8 + i * 4), [(12, 0), (13, 3), (12, 6)], PALE * .45, 14) for i in range(5)]
    turn('foot', (201, -3, 3), [(4, 0), (13, 0), (14.5, 3), (14.5, 10), (13, 12), (9, 12), (8, 7), (0, 7)], STONE * 1.5, 20); box('foot', (178, 192), (-9, 1), (2, 9), STONE * 1.3, .1, 1)


def h077():
    u0, r = 62, 3; main = ((-15, 119), (57, 196), (132, 121)); ann = ((-11, 117), (54, 184), (117, 115)); d = 118; lamp((165, 30, 85), 5e4)
    shell(SAND, 12, u0, 268, d, None, main); roof(58, 276, *main, WOOD * 1.3); box('lime', (.5, 64), (-.5, 5), (0, 112), SAND); plate(0, 10, [(0, 0), (107, 0), (107, 112), (0, 112)], 'lime', SAND * .85); roof(-1, 60, *ann, WOOD * 1.2, moss=18)
    for k in range(7): post(5, 10 + k * 15, 108, under(10 + k * 15, *ann) - 4, 1.8, WOOD)      # the open gable
    tube('timber', [(3, 0, 114), (3, 107, 114)], 2.6, WOOD); bricks('s', 0, 0, 107, 0, 112, lambda s, z: 1.45 - z / 38 + (.5 if min(s, 107 - s) < 20 else 0) * (z < 90)); bricks('f', 0, 0, 62, 0, 110, lambda s, z: 1.3 - z / 50 + (.35 if s < 14 else 0)); quoins(8, 108, STONE * .7)
    inside(74, 256, d, 8, 0, (.10, .088, .07)); box('foot', (74, 256), (-3, 13), (0, 8), SAND * 1.5, .1, 1)
    for u in (62, 256): bricks('f', 0, u, u + 12, 0, 112, lambda s, z: 1.1 - z / 60); quoins(46, 116, SAND * 1.1, u, 0, 'fs' if u < 99 else 'f')
    bricks('s', 256, 0, 60, 0, 118, lambda s, z: 1.25 - z / 80); feet((62, 257)); PINE = np.array((.150, .112, .080))
    for k in range(14): on('f', 13, (150.2 + k * 7.6, 157.4 + k * 7.6), (10, 48), 'timber', PINE * .8, R.uniform(-.3, .3), 2, .12, .3)      # low wall of boards
    for z in ((10, 15), (46, 51)): on('f', 13, (148, 256), z, 'timber', PINE * .9, 2, 5, .05, .5)
    for z in range(4): on('f', 2, (76, 149), (6 + z * 10, 15.7 + z * 10), 'timber', PINE * 1.05, R.uniform(-.2, .2), 3, .08, .4)      # the work table
    for s in range(4): on('f', 1, (74, 151), (46, 49), 'timber', PINE * 1.25, 1 - s * 7, 6.8, .1, .4)
    box('timber', (145, 149), (3, 28), (6, 46), PINE * .6); planks('f', 60, 74, 256, 8, 130, 10, WOOD2 * .8); STEEL, POLE = np.array((.42, .44, .47)), PALE * 1.4
    for u in (104, 202): post(u, 9 if u > 150 else 20, 8 if u > 150 else 49, 122, 4.6, WOOD2)
    for u, v, w in ((92, 8, 9), (118, 6, -9), (138, 14, 9)): tube('brick', [(u, v, 51), (u + w * 2.4, v + 3, 54)], (2, .4), STEEL * 1.2, 6); tube('timber', [(u, v, 51), (u - w * .7, v - 1, 51)], 1.5, WOOD, 6)      # blades
    for u, x in ((236, 10), (222, 6)): tube('timber', [(u, -6, 14), (u - x, 11, 66)], 1.6, POLE, 6); turn('brick', (u, -7, 1), [(.8, 0), (5.4, 3), (6, 9), (3, 15), (1, 17)], STEEL * .7, 10)
    for u, h in ((214, 22), (204, 30)): tube('brick', [(u, -8, 1), (u, -3, h)], (2.4, .8), STEEL, 6)
    for u, x in ((276, 5), (284, 2)): tube('timber', [(u, 6, 6), (u - x, 14, 60)], 1.7, POLE * .8, 6); turn('brick', (u, 5, 0), [(1, 0), (4.4, 3), (4, 10), (1, 14)], STEEL * .5, 8)
    q = (86, -23); IRON = STEEL * .55; box('brick', (q[0] - 14, q[0] + 16), (q[1] - 6, q[1] + 6), (0, 5), IRON, .05, 1.4); turn('brick', (*q, 5), [(8, 0), (6.5, 3), (6.5, 14), (9, 18)], IRON, 12); box('brick', (q[0] - 15, q[0] + 13), (q[1] - 6.5, q[1] + 6.5), (22, 31), IRON * 1.2, .05, 1.2)      # anvil and hammer
    tube('brick', [(q[0] + 12, q[1], 27), (q[0] + 27, q[1], 29)], (5, 1.6), IRON * 1.2, 8); tube('timber', [(122, -20, 5), (102, -26, 5)], 1.5, POLE, 6); box('brick', (118, 126), (-25, -15), (1, 9), IRON, .05, .8); tube('brick', [(96, -14, 28), (90, -11, 56)], (2.6, .5), STEEL * 1.2, 6)
    for k in range(9):                                       # chimney
        z = 160 + k * 8.4; [box('brick', u, v, (z + .3, z + 8), BRICK * R.choice((1, 1.6, 2.6, 3.4)), .2, .4) for u, v in (((232, 241), (62, 67)), ((241.4, 250), (62, 67)), ((232, 237), (67, 80)), ((245, 250), (67, 80)), ((232, 250), (75, 80)))]
    box('dark', (235, 247), (65, 77), (160, 233), DARK)


def h078():
    shell(SAND, 12); roof(-3, L + 6, EN, RI, EF, CREST * 1.05, CREST * 1.1); inside(12, L - 12, D, 14, 0, (.135, .115, .09)); lamp((L * .5, 40, 80), 7e4); box('foot', (12, L - 12), (-5, 9), (0, 14), SAND * .62, .1, 1); s = 12
    while s < L - 12: w = min(R.uniform(20, 40), L - 12 - s); box('paving', (s + .2, s + w - .2), (-6, 9), (12, 16 + R.uniform(-.5, .5)), SAND * .8, .12, .6); s += w
    bricks('s', 0, 0, D, 0, 112, lambda s, z: 1.5 - z / 34 + (.45 if min(s, D - s) < 24 else 0) * (z < 95) + (.25 if z < 60 else 0)); bricks('s', L - 12, -2, 60, 0, 118, lambda s, z: 1.3 - z / 75); bricks('s', 0, 20, D - 20, 122, 175, lambda s, z: .45, BRICK * 1.3)
    for u in (0, L - 12): bricks('f', 0, u, u + 12, 0, 118, lambda s, z: .8); quoins(46, 114, SAND * 1.15, u, 0, 'fs' if u == 0 else 'f')
    feet((0, L - 11), 0, 44, 19); s = 0.
    while s < D: w = min(R.uniform(8, 14), D - s); box('brick', (-1.4, 3), (s + .3, s + w - .3), (117, 122.5 + R.uniform(-.8, .8)), SAND, .2, .5); s += w
    for u, r in ((33, 4.2), (118, 4.4), (172, 4.0)): post(u, 2, 14, 118, r, WOOD * .9)
    for u in (55, 92): post(u, 3, 14, 118, 2.2, PALE * .8)
    for z in (44, 58): tube('timber', [(121, 3, z), (L - 12, 3, z + 1)], 1.7, PALE * .8, 6)
    for u, v in ((22, 30), (62, 52), (100, 34), (146, 46)): table(u, v, 14, 20, 26, 20)
    for u, v in ((48, 34), (88, 22), (128, 60), (168, 24), (40, 72)): stool(u, v, 14)
    # a torn cloth on two posts behind the house
    for u, h in ((30, 133), (177, 129)): post(u, 186, 0, h, 5, WOOD2 * 1.2)
    nu, nv = 60, 26; U, V = np.meshgrid(np.linspace(14, 198, nu), np.linspace(96, 197, nv), indexing='ij'); t = (V - 96) / 101; sag = 112 - 3 * t + 9 * np.exp(-((U - 30) / 24) ** 2 - ((V - 186) / 26) ** 2) + 9 * np.exp(-((U - 177) / 24) ** 2 - ((V - 186) / 26) ** 2) - 7 * np.sin(math.pi * np.clip(t, 0, 1)) + 2.2 * np.sin(U * .11) * np.sin(V * .13) + R.normal(0, .25, U.shape)
    V = V + 3 * np.sin(U * .09) * t; Q = [at(u, v, z) for u, v, z in zip(U.ravel(), V.ravel(), sag.ravel())]; gone = {(R.integers(2, nu - 3), R.integers(8, nv - 2)) for _ in range(34)}
    g.add('rag', Q, [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1) if (i, j) not in gone], (.080, .078, .070), True)
    for _ in range(170):                                     # dead leaves and dirt on the cloth
        i, j = R.integers(2, nu - 3), R.integers(2, nv - 2); u, v, z = U[i, j], V[i, j], sag[i, j] + .5; x, y = R.normal(0, 1.7, 2); tube('foot', [(u, v, z), (u + x, v + y, sag[min(nu - 1, i + round(x / 3))][min(nv - 1, j + round(y / 4))] + .6)], (R.uniform(.5, 1.3), .3), np.array([(.022, .021, .019), (.13, .10, .02), (.16, .16, .15)][R.choice(3, p=(.55, .25, .2))]), 5)


def thatch(e, r, u0, u1, n, ln, w=1.7, knee=None, hang=14, lean=.16, lift=4., col=(.275, .218, .155), moss=.05, edge=(1, 1), dark=1.):
    """Straw on a roof from the eave e over the knee to the ridge r. Every straw is a thin strip that lies on the ones below."""
    Q = np.array([e] + ([knee] if knee else []) + [r], float); c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); s1 = c[-1]; out = np.sign(e[0] - r[0])
    f = lambda q, s, h: at(q, np.interp(s, c, Q[:, 0]) + out * (np.minimum(s, 0) * -.12 + h * .35), np.interp(s, c, Q[:, 1]) + np.minimum(s, 0) + h * .9 + wob(q, np.interp(s, c, Q[:, 0])))
    def put(q, s, l, d, low):
        k = np.array([0, .5, 1]); m = len(q); ss = np.maximum(s[:, None] - l[:, None] * k, -hang * R.uniform(.35, 1.1, m)[:, None]); qq = q[:, None] + d[:, None] * k ** 1.3; h = lift * (R.uniform(.1, .5, m)[:, None] + R.uniform(.3, 1., m)[:, None] * np.sin(k * 2.2)) - low[:, None] * k
        b = np.array([1, .9, .3]) * w * R.uniform(.6, 1.3, m)[:, None] / 2 / 1.2; tw = R.uniform(-.8, .8, m)[:, None]; P = [np.stack(np.broadcast_arrays(*f(qq + x * b, ss, h + x * tw)), -1) for x in (-1, 1)]; V = np.stack(P, 2).reshape(-1, 3)
        patch = .86 + .30 * np.sin(q * .075 + ph[0]) * np.sin(s * .07 + ph[1]) + .26 * np.sin(q * .21 + ph[2] + s * .06) * np.sin(s * .13 + ph[3]); a = R.random(m); C = np.array(col) * (R.uniform(.45, 1.5, m) * patch)[:, None]; C[a < .05] = C[a < .05].mean(1, keepdims=True) * (.95, .95, .95); g0 = (a > .9) & (np.sin(q * .09 + ph[3]) * np.sin(s * .11 + ph[0]) > .3 - moss * 4); C[g0] = np.array((.105, .10, .025)) * R.uniform(.6, 1.6, g0.sum())[:, None]
        C = (C[:, None] * np.array([.55, .95, 1.15])[None, :, None] * dark).repeat(2, 1).reshape(-1, 3); i = np.arange(m)[:, None] * 6; F = np.concatenate([i + (0, 1, 3, 2), i + (2, 3, 5, 4)]); g.add('straw', V, F.tolist(), C)
    q = R.uniform(u0, u1, n); put(q, R.uniform(0, s1 + ln * .25, n), ln * R.uniform(.55, 1.3, n), R.normal(0, lean, n) * ln, np.zeros(n)); m = n // 7; put(R.uniform(u0, u1, m), R.uniform(0, ln * .7, m), np.full(m, ln * 1.2), R.normal(0, lean, m) * ln, np.zeros(m))
    for x, sg, on_ in ((u0, -1, edge[0]), (u1, 1, edge[1])):              # straw that hangs over the ends
        if on_: m = int(s1 * 5); put(x - sg * R.uniform(0, 5, m), R.uniform(0, s1, m), ln * R.uniform(.5, 1, m), sg * R.uniform(1, 8, m), R.uniform(2, 15, m))
    qs, ts = np.linspace(u0 + 1, u1 - 1, 40), np.linspace(0, s1, 9); g.add('dark', [f(q, s, -1.) for q in qs for s in ts], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(39) for j in range(8)], np.array(col) * .16)


def stick(q0, q1, r=2.2, col=WOOD, bend=1.2, m=7):               # a branch, never quite straight
    k = np.linspace(0, 1, 7)[:, None]; P = np.array(q0, float) * (1 - k) + np.array(q1, float) * k; P[1:-1] += R.normal(0, bend, (5, 3)) * (.7, .7, 1); tube('timber', P, r * R.uniform(.85, 1.12, 7), np.array(col) * R.uniform(.85, 1.2), m, .06)


def rubble(face, c, s0, s1, z0, z1, hole=lambda s, z: False, d=.8):      # small stones and bricks of all kinds
    z = z0
    while z < z1:
        h = R.uniform(4.6, 6.4); s = s0 - R.uniform(0, 6)
        while s < s1:
            w = R.uniform(5, 12); a, b = max(s, s0), min(s + w, s1); s += w
            if b - a > 1.5 and (face == 'f' or z + h < min(LINE(a), LINE(b)) - 6) and not hole((a + b) / 2 + R.normal(0, 2), z + R.normal(0, 2)): on(face, c, (a + .3, b - .3), (z + .3, z + h - .3), 'brick', np.array([(.175, .170, .160), (.120, .128, .143), (.075, .078, .086), (.25, .243, .23), (.125, .105, .078)][R.choice(5, p=(.3, .27, .2, .1, .13))]), d + R.uniform(-.5, .7), 4, .25, .6)
        z += h


GREY, ASH = np.array((.145, .133, .122)), np.array((.225, .198, .168))
def tie(q, r, col=(.33, .28, .20), n=3): [tube('straw', [(q[0] + math.cos(x) * r * .7, q[1] + math.sin(x) * r * .7, q[2] + (i - n / 2) * 2.2 + math.sin(x + i) * 1.2) for x in np.linspace(0, TAU, 9)], .9, np.array(col) * R.uniform(.7, 1.2), 5) for i in range(n)]
def wheel(u, v, z, r, tilt, col=ASH):
    e1, e2 = np.array((-r / 2, r / 2, 0)), np.array((-r / 2 * math.cos(tilt), -r / 2 * math.cos(tilt), -r * math.sin(tilt))); c = np.array((u, v, z), float); p = lambda x, k=1.: c + (math.cos(x) * e1 + math.sin(x) * e2) * k
    for k, w in ((1, 1.9), (.9, 1.9)): tube('timber', [p(x, k) for x in np.linspace(0, TAU, 33)], w, col, 7, .06)
    for i in range(8): tube('timber', [p(i * TAU / 8, .12), p(i * TAU / 8, .92)], 1.4, col * R.uniform(.7, 1.1), 6, .1)
    turn('timber', c - (0, 0, 2.5), [(4, 0), (4.4, 2), (4, 6), (2, 7)], col * 1.1, 12)


def h0662():
    open_ = KIND == '066-2b'; grey = np.array((.120, .118, .118)); shell(grey, 12); lamp((158, 60, 80), 6e4); patch = (lambda s, z: ((s - 88) / 24) ** 2 + ((z - 74) / 26) ** 2 < 1) if open_ else (lambda s, z: ((s - 40) / 34) ** 2 + ((z - 62) / 24) ** 2 < 1)
    rubble('s', 0, 0, D, 33, 200, patch); base('s', 0, 0, D, 33, EARTH * .8); [stick((-3, v0, z0), (-3, v1, z1), 2.7, WOOD) for v0, z0, v1, z1 in ((62, 98, 104, 101), (84, 118, 142, 122))]
    if open_:
        r = 18; inside(12, L - 12, D, 4, r, (.17, .17, .175)); base('f', 0, 216, 228, 33); base('s', L - 12, -1, r + 2, 33); rubble('f', 0, 216, 228, 33, 128); rubble('s', L - 12, 0, r, 33, 128); base('f', r, 8, 134, 33); base('f', r, 184, 217, 33); box('foot', (0, 9), (-1.5, r + 2), (0, 33), EARTH, .1, 1.5); box('lime', (.5, 9), (-.4, r), (30, 128), SAND * .4)
        for s in ((8, 50), (108, 134), (184, 217)): box('lime', s, (r, r + 5), (0, 130), grey); rubble('f', r, *s, 33, 126)
        box('lime', (50, 108), (r, r + 5), (0, 42), grey); rubble('f', r, 50, 108, 33, 42); on('f', r, (50, 108), (40, 126), 'dark', DARK, -2, 1)
        for k in range(11): stick((49 + R.uniform(-3, 2), r - 1, 45 + k * 7), (109 + R.uniform(-2, 3), r - 1, 45 + k * 7 + R.uniform(-2, 2)), 3.4, WOOD * R.uniform(1, 2.4), .5)      # a window closed with old wood
        for s in (47, 111): on('f', r, (s - 2.5, s + 2.5), (33, 126), 'timber', WOOD2, 3, 4, .1, .6)
        for s in ((130, 134), (182, 186)): on('f', r, s, (0, 130), 'timber', WOOD * 1.1, 3, 12, .1, .5)
        planks('s', 182, r, r + 34, 8, 122, 8, PALE * .55); on('f', r, (132, 184), (0, 8), 'timber', PALE * .9, 3.5, 5, .1, .4)
        for k in range(6): [box('paving', (134 + i * 12, 145.6 + i * 12), (r + 4 + k * 14, r + 17.6 + k * 14), (5, 7.5), (.20, .20, .21), .25, .3) for i in range(4)]
    else: box('lime', (.5, L - .5), (-.3, 5), (0, 128), grey); rubble('f', 0, 0, L, 33, 128); base('f', 0, 0, L, 33, EARTH * 1.15)
    quoins(33, 130, STONE * .75); thatch(EF, RI, -8, L + 8, 6500, 24, dark=.6); thatch(EN, RI, -9, L + 8, 13000, 24, w=1.5, hang=19, lift=5); thatch((RI[0] - 12, RI[1] - 9), (RI[0] + 4, RI[1] + 2), -6, L + 5, 1500, 20, w=1.5, hang=2, lean=.35, lift=5, col=(.24, .20, .15), edge=(0, 0))


def h070s():
    F_ = lambda u, v: (u, v, 0); floor = 1700; q, v = R.uniform(-2, L - 4, floor), R.uniform(0, D + 6, floor); l = R.uniform(18, 60, floor); a = R.normal(0, 3, floor); w = R.uniform(.7, 1.5, floor); Q = np.stack([np.stack(np.broadcast_arrays(*at(q + s * w + k * a, v - k * l * .7, 1 + k * 1.5 + s * .4)), -1) for k in (0, 1) for s in (-1, 1)], 1).reshape(-1, 3)
    g.add('straw', Q, (np.arange(floor)[:, None] * 4 + (0, 1, 3, 2)).tolist(), (np.array((.215, .185, .150)) * R.uniform(.25, 1.3, floor)[:, None]).repeat(4, 0)); g.add('straw', [at(2, 4, .2), at(L - 6, 4, .2), at(L - 6, D, .2), at(2, D, .2)], [(0, 1, 2, 3)], (.060, .052, .044)); lamp((L * .6, 45, 70), 5e4)      # straw on the ground
    for u in (0, L):
        for v in (0, D): stick((u, v, 0), (u + R.uniform(-1, 1), v, 112), 5.4, GREY, .8, 9)
        stick((u, -4, 107), (u, D + 5, 110), 3.4, GREY * .8, .7); stick((u, 0, 47), (u, D, 51), 2.6, GREY * .8); stick((u, 57, 108), (u, 57, 163), 2.8, GREY * .7)
        for k in range(4): v = D * (.13 + .235 * k) + R.uniform(-3, 3); h = R.uniform(60, 74); on('s', u - 1.5, (v - 3.6, v + 3.6), (3, h), 'timber', GREY * .75, 1, 2.2, .25, 1.)
    stick((-3, 0, 105), (L + 3, 0, 105), 3.6, GREY * .8); stick((-3, D, 110), (L + 3, D, 110), 3.4, GREY * .6); stick((0, D, 48), (L, D, 50), 2.4, GREY * .6)
    for u in (25, 60, 96, 130): on('f', D, (u - 3.5, u + 3.5), (3, R.uniform(58, 70)), 'timber', GREY * .6, 1, 2, .25, 1.)
    A0, A1 = (-13, L + 12); reed = dict(lean=.03, w=1.5, lift=2.4, hang=3, col=(.215, .178, .118), edge=(0, 0)); thatch(EF, RI, A0, A1, 2600, 60, dark=.62, **reed); thatch(EN, RI, A0, A1, 4200, 60, **reed); mid = lambda e, k: (e[0] + (RI[0] - e[0]) * k, e[1] + (RI[1] - e[1]) * k)
    for e, ks in ((EN, (.05, .52)), (EF, (.05, .5))): [stick((A0 + R.uniform(-3, 2), mid(e, k)[0], mid(e, k)[1] + 5), (A1 + R.uniform(-2, 4), mid(e, k)[0], mid(e, k)[1] + 5), 2.4 if k < .1 else 1.7, GREY * (1 if e is EN else .7), .6) for k in ks]
    for u in (A0, A1): stick((u, EN[0] - 5, EN[1] - 1), (u, RI[0] + 1, RI[1] + 5), 3, GREY, .5); stick((u, EF[0] + 4, EF[1]), (u, RI[0] - 1, RI[1] + 5), 3.6, GREY * .8, .5)
    stick((A0 - 2, RI[0], RI[1] + 4), (A1 + 3, RI[0], RI[1] + 5), 2.6, GREY * .8, .7); [box('timber', (A0 + 4, A0 + 9), (v - 3, v + 3), (100, 113), GREY * .7, .2, .8) for v in (6, 50, 95, 120)]
    u0, u1 = (16, 94) if KIND == '070-a4' else (76, 160); W = GREY * 1.5                         # trough
    box('timber', (u0, u1), (-19, -3), (9, 13), W * .5); [box('timber', (u0 + (0 if i else 0), u1), v, (9, 34), W * k, .1, .7) for i, (v, k) in enumerate((((-22, -19), 1.), ((-3, 0), .8)))]; [box('timber', (u, u + 3), (-21, -1), (9, 35), W, .1, .7) for u in (u0, u1 - 3)]
    for z in (17, 26): on('f', -22, (u0 + 1, u1 - 1), (z - .5, z + .3), 'dark', DARK, .3, 1)
    near = (u0 - 8, u1 + 1) if KIND == '070-a4' else (u0 - 3, u1 + 4); [stick((u, -10, 0), (u, -10, 42), 4.2, GREY * 1.15, .5, 8) for u in near]; stick((near[0], -12, 9), (near[1], -12, 9), 2.4, GREY)


def forked(u, v, h, r=4.6):                                      # a post on small roots
    stick((u, v, 0), (u + R.uniform(-2, 2), v, h), r, ASH * .75, 1.2, 9)
    for a, b in ((9, -5), (-8, -6), (-7, 8)): stick((u, v, 13), (u + a, v + b, -1), 1.6, ASH, .5, 6)


def h078s():
    fence = KIND == '078-1'; E, zb = (-10, L + 8), 114 if fence else 93
    for u in (0, L * .535, L): forked(u, 0, EN[1] - 8)
    for u in (0, L): forked(u, D, zb + 4); stick((u, -3, zb), (u, D + 5, zb), 3.4, ASH, .8); stick((u, D / 2 - 4, zb), (u, RI[0], RI[1] - 4), 3.2, ASH * .7); stick((u, 5, 62), (u, D * .45, zb), 2.3, ASH * .8); stick((u, D * .98, 60), (u, D * .55, zb), 2.3, ASH * .8)
    stick((-4, 0, EN[1] - 9), (L + 4, 0, EN[1] - 9), 3, ASH * .7); [stick((-6, 0, z), (L + 4, 0, z), 3.0, ASH * 1.15, 1., 8) for z in ((21, 68) if fence else (15,))]
    if fence:
        for k in range(12): u = L * (k + .55) / 12 + R.uniform(-4, 4); abs(u - L * .535) > 8 and stick((u, -1, R.uniform(3, 9)), (u + R.uniform(-3, 3), -1, R.uniform(73, 84)), 2.1, ASH * .85, 1.1, 6)
        for z in (15, 66): stick((-4, D, z), (L, D, z), 2.6, ASH * .7, 1.)
        for k in range(11): u = L * (k + .5) / 11 + R.uniform(-4, 4); stick((u, D, 2), (u, D, R.uniform(70, 80)), 2, ASH * .55, 1, 6)
        wheel(-3, D - 14, 46, 23, .35, ASH * .8)
    else:
        stick((0, 0, 46), (0, D, 48), 2.7, ASH); W = np.array((.092, .082, .072)); u0, u1 = 12, 270
        for z in range(4): on('f', 9, (u0, u1), (1 + z * 11.5, 12.2 + z * 11.5), 'timber', W * R.uniform(.85, 1.2), R.uniform(-.4, .4), 3, .1, .5); on('s', u0, (9, 62), (1 + z * 11.5, 12.2 + z * 11.5), 'timber', W * R.uniform(.7, 1.1), R.uniform(-.4, .4), 3, .1, .5)
        box('timber', (u0, u1), (59, 62), (0, 47), W * .8); box('timber', (u1 - 3, u1), (9, 62), (0, 47), W * .9); box('straw', (u0 + 3, u1 - 3), (12, 59), (30, 33), (.10, .082, .055)); box('timber', (u0 - 1, u1 + 1), (7.5, 12.5), (46, 49), W * 1.35, .1, .6)
        for u in (40, 88, 122, 180, 226): turn_ = [(u + math.cos(x) * 3.2, 8.2, R.uniform(12, 34) * 0 + 24 + math.sin(x) * 3.6) for x in np.linspace(0, TAU, 12)]; tube('timber', turn_, .9, W * .4, 5)
        wheel(120, -28, 6, 29, .16, ASH * 1.5); BEAM = ASH * 1.4; v = -46                                         # sawhorse with a hide
        g.box('timber', *((lambda p, q: ((min(p[0], q[0]), max(p[0], q[0])), (min(p[1], q[1]), max(p[1], q[1]))))(at(-10, v - 4, 0), at(66, v + 4, 0))), (34, 43), BEAM, .05, 1.)
        for u in (-8, 62): [stick((u, v + s * 3, 48), (u, v + s * 20, 0), 4.2, BEAM, .4, 5) for s in (-1, 1)]
        nu, ns = 22, 30; U, T = np.meshgrid(np.linspace(14, 41, nu), np.linspace(-1, 1, ns), indexing='ij'); U = U + 3 * T * np.sin(T * 3 + 1) + 1.5 * np.sin(U + T * 9); half = np.minimum(np.abs(T) * 34, 7); down = np.maximum(np.abs(T) * 34 - 7, 0) * np.where(T < 0, 1, .75); V = v + np.sign(T) * half + np.sign(T) * down * .10 + .8 * np.sin(U * .7 + T * 6); Z = 45.5 - down + .5 * np.sin(U * .9)
        n_ = np.sin(U * .55 + 1) * np.sin(T * 7 + .6 * U) + R.normal(0, .35, U.shape); C = np.where((n_ > .45)[..., None], (.30, .225, .19), (.60, .54, .50)); g.add('rag', np.stack(at(U.ravel(), V.ravel(), Z.ravel()), -1), [(i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j) for i in range(nu - 1) for j in range(ns - 1)], C.reshape(-1, 3), True)
        for u in (17, 38): tube('straw', [(u, v - 8 - k % 2, 40 - k * 6) for k in range(7)], 1, (.33, .29, .24), 5); turn('straw', (u, v - 8, -1), [(1, 0), (2.6, 3), (1, 6)], (.36, .32, .27), 8)
    if fence: thatch(EF, RI, *E, 1500, 24, dark=.6)
    else: [stick((E[0], EF[0] + (RI[0] - EF[0]) * k, EF[1] + (RI[1] - EF[1]) * k), (E[1], EF[0] + (RI[0] - EF[0]) * k, EF[1] + (RI[1] - EF[1]) * k), 2.5, GREY * 1.2, .5, 7) for k in np.linspace(0, .98, 17)]
    thatch(EN, RI, *E, 16000, 25, w=1.5, lean=.15, hang=38 if fence else 42, col=(.285, .235, .135), moss=.06, lift=4.5); stick((E[0] - 4, EN[0] - 5, EN[1] + 6), (E[1] + 3, EN[0] - 5, EN[1] + 6), 2.6, GREY * 1.3, .7); stick((E[0] - 3, RI[0], RI[1] + 4), (E[1] + 3, RI[0], RI[1] + 5), 2.6, GREY * 1.2, .7)


def h059():
    BARK = np.array((.150, .125, .092)); hts = {(0, 0): 140, (132, 0): 150, (0, 116): 140}
    for (u, v), h in hts.items(): stick((u + (3 if u else 0), v, 0), (u, v, h), 5.6, BARK * 1.15, .8, 10); tie((u, v, h - 10), 7); tie((u, v, h - 48 if u < 9 and v < 9 else h - 36), 7, n=2)
    nu, nv = 50, 46; U, V = np.meshgrid(np.linspace(-3, 137, nu), np.linspace(-3, 121, nv), indexing='ij'); s, t = np.clip(U / 132, 0, 1), np.clip(V / 116, 0, 1); Z = 146 * (1 - s) * (1 - t) + 155 * s * (1 - t) + 146 * (1 - s) * t + 172 * s * t - 15 * np.sin(math.pi * s) * np.sin(math.pi * t) + 1.6 * np.sin(U * .13 + 1) * np.sin(V * .16) + R.normal(0, .3, U.shape); Z -= 9 * np.exp(-((U - 34) / 20) ** 2 - (V / 14) ** 2)
    n_ = R.normal(0, .16, U.shape) + .25 * np.sin(U * .07 + 2) * np.sin(V * .08); g.add('rag', np.stack(at(U.ravel(), V.ravel(), Z.ravel()), -1), [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)], np.array((.150, .118, .072)) * (1 + n_.ravel()[:, None]), True); top = lambda u, v: Z[int(np.clip((u + 3) / 140 * (nu - 1), 0, nu - 1)), int(np.clip((v + 3) / 124 * (nv - 1), 0, nv - 1))]
    for _ in range(420):                                     # leaves and moss that fell on it
        k = R.integers(4); u, v = np.clip(np.array(((40, 60), (80, 40), (100, 90), (50, 95))[k]) + R.normal(0, 17, 2), 2, 112); x, y = R.normal(0, 1.5, 2); tube('foot', [(u, v, top(u, v) + .6), (u + x, v + y, top(u + x, v + y) + .8)], (R.uniform(.5, 1.2), .3), np.array([(.050, .042, .026), (.17, .125, .02), (.08, .08, .03)][R.choice(3, p=(.4, .3, .3))]), 5)
    for q0, q1, r in (((-6, 1, 0), (142, 1, 0), 4), ((-5, 40, 0), (141, 34, 0), 3), ((-7, 76, 0), (140, 88, 0), 3), ((1, -8, 0), (1, 126, 0), 4), ((44, -5, 0), (40, 124, 0), 2.6), ((92, -6, 0), (98, 124, 0), 2.8), ((132, -8, 0), (132, 123, 0), 4.2), ((-4, 116, 0), (139, 116, 0), 3.4)):
        k = np.linspace(0, 1, 9)[:, None]; P = np.array(q0) * (1 - k) + np.array(q1) * k; z0, z1 = top(*q0[:2]), top(*q1[:2]); zz = [max(z0 * (1 - i) + z1 * i, top(a, b)) + 3 for i, (a, b, _) in zip(k[:, 0], P)]; P[:, 2] = np.convolve(np.pad(zz, 1, 'edge'), (.25, .5, .25), 'valid'); P[1:-1] += R.normal(0, .7, (7, 3)); tube('timber', P, r, BARK * R.uniform(.8, 1.2), 8, .08)
    for u, v in ((1, 1), (132, 1), (1, 116), (1, 36), (132, 36), (43, 1), (95, 1)): tie((u, v, top(u, v) + 3), 6, n=3)
    stick((0, 2, 88), (0, 64, 143), 3, BARK); stick((1, 1, 72), (0, 32, 114), 2.4, BARK * .8); stick((0, 114, 95), (0, 72, 136), 2.6, BARK); stick((138, -5, 120), (126, 8, 122), 2.4, BARK); stick((130, 2, 116), (104, 2, 146), 2.4, BARK)


def barrel(e, r, u0, u1, sag, col=np.array((.098, .108, .122)), moss=40, flip=3.):
    """A roof of round tiles. It bends down in the middle and turns up at the eave."""
    f = lambda u, t: at(u, e[0] + (r[0] - e[0]) * t, e[1] + (r[1] - e[1]) * t - sag * math.sin(math.pi * t) + flip * max(0, 1 - t * 7) ** 2 + .6 * wob(u, e[0] + 90 * t)); s = math.hypot(r[0] - e[0], r[1] - e[1]); rows = round(s / 9.5); n = round((u1 - u0) / 7.6)
    qs, ts = np.linspace(u0, u1, 40), np.linspace(0, 1, 9); g.add('dark', [np.array(f(q, t)) - (0, 0, 1) for q in qs for t in ts], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(39) for j in range(8)], UNDER)
    for i in range(n):
        u = u0 + (i + .5) * (u1 - u0) / n
        for k in range(rows):
            t0, t1 = k / rows, (k + 1.12) / rows; c = col * R.uniform(.55, 1.5) * R.uniform(.94, 1.06, 3); x = u + R.normal(0, .25); p0, p1 = np.array(f(x, t0)), np.array(f(x, t1)); g.tube('tile', [p0 + (0, 0, 2.2 + R.uniform(-.3, .4)), p1 + (0, 0, 1.2)], (3.0, 2.5), c, 9)
            q0, q1, q2, q3 = (np.array(f(a, b)) for a, b in ((u + 1, t0), (u + 6.6, t0), (u + 6.6, t1), (u + 1, t1))); g.add('tile', [q0 + (0, 0, 1.5), q1 + (0, 0, 1.5), q2, q3], [(0, 1, 2, 3)], c * .6)
    grass(f, u0 + 4, u1 - 4, moss); return f


def pine(u, v, z0, high, wide):
    real = lambda x, y, z: at(u + ((x - y) if AX == 'b' else -(x + y)) / 2, v + (-(x + y) if AX == 'b' else (x - y)) / 2, z); tube('timber', [(u, v, z0 - 4), (u + .6, v, z0 + high * .5), (u, v, z0 + high * .97)], (3.4, 2, .6), WOOD, 8, .1); V, C = [], []
    for k in np.linspace(.03, .99, 230):
        a, l = R.uniform(0, TAU), wide * (1 - k) ** .85 * R.uniform(.7, 1.12) + 2; tip = np.array((math.cos(a) * l, math.sin(a) * l, -l * .28)); m = int(24 + l * 5); s = R.uniform(.12, 1.05, m)[:, None]; root = tip * s + np.array((0, 0, z0 + high * k)) - np.array((0, 0, 1)) * s * s * l * .12; d = R.normal(0, 1, (m, 3)) * (1, 1, .55) + tip / max(l, 1) * .9; d /= np.linalg.norm(d, axis=1, keepdims=True); ln = R.uniform(2.5, 5.5, m)[:, None]
        sd = np.cross(d, R.normal(0, 1, (m, 3))); sd *= .42 / np.linalg.norm(sd, axis=1, keepdims=True); P = np.stack([root - sd, root + sd, root + d * ln], 1).reshape(-1, 3); V.append(np.stack(np.broadcast_arrays(*real(P[:, 0], P[:, 1], P[:, 2])), -1)); C.append((np.array((.125, .205, .100)) * R.uniform(.35, 1.5, m)[:, None] * (.55 + .6 * s)).repeat(3, 0)); tube('timber', [(u, v, z0 + high * k), tuple(np.array((u, v, 0)) + ((((tip[0] - tip[1]) if AX == 'b' else -(tip[0] + tip[1])) / 2, (-(tip[0] + tip[1]) if AX == 'b' else (tip[0] - tip[1])) / 2, z0 + high * k + tip[2])))], (.8, .3), WOOD, 5)
    V = np.concatenate(V); g.add('straw', V, (np.arange(len(V)).reshape(-1, 3)).tolist(), np.concatenate(C))


def h067():
    global LINE
    BLOCK, PALE_S, r, fl = np.array((.095, .118, .138)), np.array((.33, .32, .31)), 26, 45; main, porch = ((68, 176), (148, 250), (258, 166)), ((-36, 176), (23, 226), (68, 178)); LINE = lambda v: under(v, *porch) if v < 68 else under(v, *main); Q = [(0, 0), (D, 0), (D, LINE(D) - 6), (148, 240), (68, 168), (23, 216), (0, LINE(0) - 6)]
    for u in (0, L - 14): plate(u, u + 14, Q, 'lime', (.20, .21, .21))
    def ashlar(face, c, s0, s1, z0, z1):                       # neat big bricks with thin joints
        n = round((z1 - z0) / 9.6)
        for i in range(n):
            z = z0 + i * 9.6; s = s0 - (11 if i % 2 else 0)
            while s < s1: a, b = max(s, s0), min(s + 22, s1); s += 22; b - a > 1 and (face == 'f' or z + 9.6 < min(LINE(a), LINE(b)) - 4) and on(face, c, (a + .3, b - .3), (z + .3, z + 9.3), 'brick', BLOCK * R.choice((.62, .85, 1, 1.18, 1.5), p=(.15, .25, .3, .2, .1)), .5 + R.uniform(-.15, .15), 3, .1, .12)
    ashlar('s', 0, 0, D, 30, 240); base('s', 0, 0, D, 29, SLAB * .42, 3); on('s', 0, (-1, D), (28.5, 32), 'foot', PALE_S * .8, 4, 5, 0, .4); box('dark', (3, L - 3), (D - 4, D - 1), (0, 165), (.05, .046, .04))
    on('s', 0, (62, D), (160, 168), 'timber', WOOD2 * 1.2, 2.4, 4, 0, .6); on('s', 0, (155, 162), (168, 230), 'timber', WOOD2 * 1.2, 2.2, 4, 0, .5)
    wz, wv = (97, 152), (19, 43); on('s', 0, wv, wz, 'dark', DARK, .8, 1)                         # a small window of pale stone
    for s in np.linspace(wv[0], wv[1], 5): on('s', 0, (s - 1.3, s + 1.3), wz, 'foot', PALE_S * 1.5, 2, 2, .1, .3)
    for i, z in enumerate(np.linspace(wz[0], wz[1], 10)): on('s', 0, wv if i in (0, 9) else ((wv[0], wv[0] + 9 + 7 * (i % 2)) if i % 3 else (wv[1] - 13, wv[1])), (z - 1.2, z + 1.2), 'foot', PALE_S * 1.5, 2.2, 2, .1, .3)
    # the porch: floor, dark wooden front, one leaf of the door stands open
    box('paving', (14, L - 14), (-9, r + 1), (30, fl), (.13, .125, .13), 0, .3); box('dark', (14, L - 14), (r + 30, r + 34), (0, 200), DARK); lamp((120, 8, 110), 4.5e4); W = np.array((.090, .062, .045))
    ashlar('f', r, 206, L - 14, fl, 180); box('lime', (206, L - 14), (r + .5, r + 6), (fl, 180), (.13, .14, .15)); ashlar('s', L - 14, -1, r, fl, 175)
    def leaf(s0, s1, carved):
        on('f', r, (s0, s1), (fl, 180), 'timber', W * .8, 0, 3, .05, .2)
        for s in ((s0, s0 + 4), (s1 - 4, s1)): on('f', r, s, (fl, 180), 'timber', W * 1.3, 2, 3, .1, .3)
        for z in (fl, fl + 34, 150): on('f', r, (s0, s1), (z, z + 4), 'timber', W * 1.3, 1.8, 3, .1, .3)
        if carved:
            c, rr = (s0 + s1) / 2, (s1 - s0) / 2 - 7
            for k in (1, .55): tube('timber', [(c + math.cos(x) * rr * k, r - 1.6, 112 + math.sin(x) * rr * 1.25 * k) for x in np.linspace(0, TAU, 25)], 1.5, W * 1.8, 6)
            for x in np.linspace(0, TAU, 9)[:-1]: tube('timber', [(c + math.cos(x + j * .35) * rr * (.15 + j * .2), r - 1.4, 112 + math.sin(x + j * .35) * rr * 1.25 * (.15 + j * .2)) for j in range(5)], 1.1, W * 1.6, 5)
    leaf(14, 52, True); leaf(104, 128, False); leaf(128, 152, False); leaf(154, 206, True)
    for s in (52, 100, 152): on('f', r, (s - 2.5, s + 2.5), (fl, 180), 'timber', WOOD2 * 1.3, 4, 6, 0, .3)
    on('f', r, (54, 100), (fl, fl + 7), 'timber', W * 1.4, 3, 5, .1, .4); box('paving', (54, 100), (r + 4, r + 30), (fl - 4, fl + 1), (.07, .06, .055)); planks('s', 97, r + 2, r + 28, fl + 2, 178, 9, W)
    for u in (54, 152): turn('foot', (u, -5, fl), [(5.4, 0), (6.4, 3), (5, 6)], PALE_S * .8, 14); post(u, -5, fl + 5, 184, 3.8, W * .9)
    tube('timber', [(4, -5, 172), (L - 4, -5, 172)], 3.4, W * .8)
    # steps between two beds with a pine
    for k in range(6): box('paving', (68, 186), (-46 + k * 6.6, -8), (k * 7.5, k * 7.5 + 7.5), np.array((.80, .775, .76)) * (1 - .03 * k), .08, .5)
    for u0, u1 in ((2, 66), (188, 246)):
        base('f', -48, u0, u1, 22, SLAB * .6, 1); base('s', u0, -48, -1, 22, SLAB * .5, .5); box('foot', (u0, u1), (-49, -41), (21, 26), PALE_S * .9, .1, .7); box('foot', (u1 - 7 if u0 < 9 else u0, u1 if u0 < 9 else u0 + 7), (-49, -2), (21, 26), PALE_S * .85, .1, .7); box('foot', (u0, u1), (-46, 0), (2, 23), (.10, .066, .036))
        for _ in range(420): u, v = R.uniform(u0 + 2, u1 - 2), R.uniform(-41, -3); a = R.uniform(0, TAU); tube('straw', [(u, v, 23.4), (u + math.cos(a) * 3.4, v + math.sin(a) * 3.4, 23 + R.uniform(.4, 2.2))], .55, np.array((.24, .135, .055)) * R.uniform(.4, 1.5), 4)
    pine(33, -22, 24, 134, 45); pine(206, -27, 24, 128, 44)
    x = np.linspace(0, 1, 23); k0, kv, kz = zip(*((0, 1, 74), (.12, -7, 80), (.3, -23, 86), (.42, -32, 79), (.55, -37, 58), (.72, -45, 38), (.86, -55, 31), (1, -61, 27))); prof = [(np.interp(k, k0, kv), np.interp(k, k0, kz)) for k in x] + [(-61, 0), (1, 0)]      # the curved cheeks beside the beds
    for u in (-4, L - 5):
        plate(u, u + 8, prof, 'foot', SLAB * .55)
        for o in (0, 1, 7, 8): tube('foot', [(u + o, v, z) for v, z in prof[:-1]], 1.7, PALE_S * 1.2, 7, .12)
        tube('foot', [(u - .5, v * .8 - 1, z * .78 + 1) for v, z in prof[1:-2]], 1.2, PALE_S, 6, .1)
    # balcony behind the house
    box('paving', (2, 40), (D, D + 36), (58, 66), PALE_S * .9, .1, .6); box('foot', (4, 40), (D, D + 34), (44, 58), SLAB * .5, 0, .5); box('foot', (3, 40), (D, D + 36), (38, 44), PALE_S * .7, 0, .5); turn('foot', (8, D + 29, 4), [(6, 0), (5.4, 4), (5, 34)], PALE_S * 1.1, 12); post(4, D + 32, 66, 162, 3.6, PALE * .8); tube('timber', [(4, D, 158), (4, D + 34, 158)], 2.6, WOOD2)
    for z in (74, 92, 118): tube('timber', [(4, D, z), (4, D + 32, z)], 1.7, PALE * .9)
    for k in range(6): tube('timber', [(4, D + 3 + k * 5, 74), (4, D + 3 + k * 5, 118)], 1.1, PALE * .7, 6)
    for k in range(3): tube('timber', [(4, D, 98 + k * 6), (4, D + 32, 98 + k * 6)], 1.0, PALE * .7, 6)
    A0, A1 = -10, L + 5; fs = [barrel(main[2], main[1], A0, A1, 5), barrel(main[0], main[1], A0, A1, 6, moss=60), barrel(porch[2], porch[1], A0, A1, 3, moss=10), barrel(porch[0], porch[1], A0, A1, 5, moss=60)]; CAP = np.array((.215, .205, .195))
    for f in fs:
        for u in (A0 - 1, A1 + 1):
            for o, h, rr in ((0, 3.6, 3), (3.4 if u < 0 else -3.4, 4.2, 2.6)): g.tube('foot', [np.array(f(u + o, t)) + (0, 0, h) for t in np.linspace(-.03, 1, 18)], rr, CAP, 8, .1)
    for v, z in ((main[1]), (porch[1])):
        s = A0 - 2
        while s < A1 + 2: w = min(R.uniform(16, 30), A1 + 2 - s); zz = z + .6 * wob(s, v); box('foot', (s + .2, s + w - .2), (v - 3.4, v + 3.4), (zz - 2, zz + 9), CAP * .8, .15, .6); box('foot', (s, s + w), (v - 4.6, v + 4.6), (zz + 8.5, zz + 12), CAP * 1.15, .1, .5); s += w
        for u, d in ((A0 - 2, 1), (A1 + 2, -1)):                 # the ends of the ridge turn up
            box('foot', (min(u, u + d * 15), max(u, u + d * 15)), (v - 4.4, v + 4.4), (z + 10, z + 19), CAP * 1.1, 0, .9); tube('foot', [(u + d * 13, v, z + 19), (u + d * 7, v, z + 22), (u, v, z + 20), (u - d * 3, v, z + 15), (u + d * 1, v, z + 11)], 3.4, CAP * 1.25, 8, .1)


{'067-d': h067, '066-2b': h0662, '066-2c': h0662, '070-a4': h070s, '070-b3': h070s, '078-1': h078s, '078-3': h078s, '059-1b': h059, '066-1c': h066, '070-b1': h070b, '070-d2': h070d, '071-1': h071, '076-2': h076, '077-2': h077, '078-2': h078, '078-5': h078}[KIND]()
C = CUT[RID]; W, H = max(x + FR[k][0] for k, (x, _) in enumerate(C)), max(y + FR[k][1] for k, (_, y) in enumerate(C)); g.out(); setup(W, H, SAMPLES); (OUT[0] / 'raw').mkdir(parents=True, exist_ok=True); out, OUT[0] = OUT[0], OUT[0] / 'raw'; im = shot(RID, W, H, sharp=.75, grain=.04); OUT[0] = out
o = np.concatenate([[p for p in FR[k][4] if p and p[3] > 200] for k in range(len(C))]).astype(float)[:, :3]; n = im[im[..., 3] > 200][:, :3]
gam = float(np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .75, 1.35)); f = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam; k = o.mean(0) / f(n).mean(0); im[..., :3] = np.clip(f(im[..., :3]) * k, 0, 255); print('TONE', RID, 'old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(gam, 2), 'gain', k.round(2))
yy, xx = np.mgrid[0:H, 0:W] + .5; s, h = SG * (xx - X), 2 * (Y - yy); u, v = (h - s) / 2, (h + s) / 2; shade = 0.      # soft shade on the ground
for u0, u1, v0, v1, far, dark in ((-1, L, 0, D, 6, 90), (6, L - 60, D - 4, D, 30, 110)): d = np.hypot(np.maximum(np.maximum(u0 - u, u - u1), 0), np.maximum(np.maximum(v0 - v, v - v1), 0)); shade = np.maximum(shade, dark * np.clip(1 - d / far, 0, 1) ** 1.6)
shade = shade * (KIND != '059-1b') * np.clip(np.minimum(np.minimum(xx, W - xx) / 14, (H - yy) / 5), 0, 1); al = im[..., 3] / 255; full = al * 255 + shade * (1 - al); im[..., :3] *= (al * 255 / np.maximum(full, 1e-6))[..., None]; im[..., 3] = full
for k, (x, y) in enumerate(C): save(RID, k, cut(im, x, y, *FR[k][:2]), *SRC['size'])
for k in range(len(C), SRC['n']):                           # flat shadows: the outline at some columns, filled again
    w, h = FR[k][:2]; a = np.array([p[3] if p else 0 for p in FR[k][4]]).reshape(h, w); top = a.max(); on_ = a > top / 2; cs = [x for x in range(0, w, 6) if on_[:, x].any()]; lo, hi = [on_[:, x].argmax() for x in cs], [h - on_[::-1, x].argmax() for x in cs]
    x, y = np.arange(w), np.arange(h)[:, None]; m = ((x >= cs[0]) & (x <= cs[-1]) & (y >= np.interp(x, cs, lo)) & (y < np.interp(x, cs, hi))).astype(float); ker = np.exp(-np.arange(-3, 4) ** 2 / 3.); ker /= ker.sum()
    for ax in (0, 1): m = np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), ax, m)
    o = np.zeros((h, w, 4)); o[..., 3] = m * top; save(RID, k, o, *SRC['size'])
