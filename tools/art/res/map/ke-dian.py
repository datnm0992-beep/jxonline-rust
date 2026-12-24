"""The big inn of Chu Tiên Trấn, 得意酒楼, old and dark, as an own model. No pixel of the original art is used.
From the original file come only the footprint, the cut into pieces, and the mean colour and contrast.
  blender -b --factory-startup --python-exit-code 1 -P ke-dian.py -- OUT_FOLDER [samples]
It writes OUT_FOLDER/ke-dian/frame_*.png, the input of "art png"."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve(), 'ke-dian', int(argv[1]) if len(argv) > 1 else 24
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib'); SRC = A['load'](A['original'](A['res'](RID)))
W, H = 1109, 831; ORG[:] = [50, 613]; g = Batch()
MAT.update(tile=material('tile', .85, .42, .60, 1.5, moss=.9, dirt=.8, streak=.2), limewash=material('limewash', .95, .24, .16, .9, peel=.10, streak=.10, crack=.30, dirt=.6), timber=material('timber', .85, .28, .36, .8, streak=.35, dirt=.75), foot=material('foot', .95, .3, .55, 1.3, moss=.15, dirt=.7), paving=material('paving', .9, .30, .35, .7, crack=.4, dirt=.65), cloth=material('cloth', 1, .3, .5, .3))
TILE, UNDER, CREST, LIME, WHITE, FOOT, PAVE = (.084, .092, .108), (.010, .010, .011), (.205, .185, .168), (.37, .395, .445), (.56, .58, .60), (.085, .088, .096), (.46, .47, .48)
WOOD, WOOD2, PALE, GOLD, BRICK = (.052, .043, .035), (.050, .041, .033), (.30, .25, .205), (.36, .23, .05), (.115, .115, .115)


def part(ax, c, u, z, mat, col, d=0., th=3., j=0., bent=0.):
    """A piece of a wall: along a, seen from -b (at b = c), or along b, seen from +a (at a = c). d is how far it stands out."""
    if ax == 'a': g.box(mat, u, (c - d, c - d + th), z, col, j, bent)
    else: g.box(mat, (c + d - th, c + d), u, z, col, j, bent)


def side(a0, a1, P, mat, col):                              # an upright plate across a, with the outline P of (b, z)
    n = len(P); g.add(mat, [(a, b, z) for a in (a0, a1) for b, z in P], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], col)


def boards(ax, c, u0, u1, z0, z1, d=0., w=9, col=WOOD, th=1.6):
    n = max(1, round((u1 - u0) / w))
    for k in range(n): a = u0 + (u1 - u0) * k / n; part(ax, c, (a + .3, a + (u1 - u0) / n - .3), (z0 + RNG.uniform(0, .8), z1), 'timber', col, d + RNG.uniform(-.25, .25), th, .28, .2)


def planks(ax, c, u0, u1, z0, z1, h=11, col=WOOD2):          # the same, lying
    z = z0
    while z < z1: part(ax, c, (u0, u1), (z + .3, min(z + h, z1) - .3), 'timber', col, RNG.uniform(-.3, .3), 1.6, .3, .2); z += h


def lattice(ax, c, u0, u1, z0, z1, col, step=30, d=0.):
    """Old Chinese lattice: frames in frames, with short bars between them."""
    bar = lambda u, z, e=0.: part(ax, c, u, z, 'timber', col, d + e, 1.5, .15, .1); n = max(1, round((u1 - u0) / step)); t = 1.0
    for z in (z0, z1): bar((u0, u1), (z - 1.4, z + 1.4), .7)
    for k in range(n + 1): u = u0 + (u1 - u0) * k / n; bar((u - 1.1, u + 1.1), (z0, z1), .5)
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n + 1.1, u0 + (u1 - u0) * (k + 1) / n - 1.1; w, h, m, q = b - a, z1 - z0, (a + b) / 2, (z0 + z1) / 2
        r = (.18, .16) if k % 2 else (.27, .24); x0, x1, y0, y1 = a + w * r[0], b - w * r[0], z0 + h * r[1], z1 - h * r[1]
        for z in (y0, y1): bar((a, b), (z - t / 2, z + t / 2))
        for x in (x0, x1): bar((x - t / 2, x + t / 2), (z0, z1))
        for x in (m - w * .11, m + w * .11): bar((x - t / 2, x + t / 2), (q - h * .13, q + h * .13)); bar((x - t / 2, x + t / 2), (z0, y0)); bar((x - t / 2, x + t / 2), (y1, z1))
        for z in (q - h * .13, q + h * .13): bar((x0, x1), (z - t / 2, z + t / 2))


def slope(f, q0, q1, col=TILE, limit=None): g.slabs('tile', f, q0, q1, col, UNDER, row=15.5, width=(6.5, 10.5), limit=limit, wear=1.25)


def moss(f, q0, q1, n):                                     # old grass and moss between the slates
    for _ in range(n):
        q, t = RNG.uniform(q0, q1), RNG.uniform(.04, .96)
        for _ in range(RNG.integers(6, 20)):
            x, y = q + RNG.normal(0, 4.5), np.clip(t + RNG.normal(0, .03), 0, 1); c = np.array((.095, .088, .024)) * RNG.uniform(.35, 1.5) * RNG.uniform(.85, 1.15, 3); e = RNG.normal(0, 2.2); p0, p1 = np.array(f(x, y)), np.array(f(x + e, max(y - RNG.uniform(.015, .04), 0))); g.tube('foot', [p0 + (0, 0, 1.0), (p0 + p1) / 2 + (0, 0, RNG.uniform(2.2, 3.6)), p1 + (0, 0, 1.6)], (RNG.uniform(.6, 1.3), .7, .15), c, 5)


def hall(a0, a1, B, corbel):
    """One long house with its ridge along a. The two halls have the same section."""
    ph = RNG.uniform(0, 6, 4); wob = lambda x, y: 1.1 * math.sin(x * .03 + ph[0]) * math.sin(y * .05 + ph[1]) + .6 * math.sin(x * .11 + ph[2] + y * .08)
    near = lambda q, t: (q, B - 33 + 130 * t, 275 + 125 * t - 5 * math.sin(math.pi * t) + wob(q, t * 130)); far = lambda q, t: (q, B + 228 - 131 * t, 262 + 138 * t - 5 * math.sin(math.pi * t) + wob(q, 260 - t * 130))
    lo, hi = a0 - 11, a1 + 5
    slope(near, lo, hi); slope(far, lo, hi, np.array(TILE) * .75); moss(near, lo + 4, hi - 4, 150)
    u = lo - 1
    while u < hi: w = min(RNG.uniform(20, 34), hi + 1 - u); z = 400 + wob(u, 130); g.box('foot', (u + .3, u + w - .3), (B + 97 - 6, B + 97 + 5), (z - 4, z + 5 + RNG.uniform(-.5, .8)), CREST, .12, .8); u += w
    for q, c in ((hi, CREST), (lo, np.array(CREST) * .8)):   # the round edge at each end
        g.tube('foot', [np.array(near(q, t)) + (0, 0, 1) for t in np.linspace(-.02, 1, 18)], 4.0, c, 9, .10); g.tube('foot', [np.array(far(q, t)) + (0, 0, 1) for t in np.linspace(-.02, 1, 18)], 4.2, np.array(CREST) * .45, 9, .12)
    for k in range(int((hi - lo) / 9)): a = lo + 5 + k * 9; g.tube('timber', [(a, B - 30, 270), (a, B - 4, 293)], 1.7, WOOD, 6)
    # the end walls stand out in front, like the head of a horse
    top = [(207, 276), (97, 388), (-22, 279)]; P = [(0, 0), (207, 0)] + top + ([(-22, 214), (-4, 184), (0, 176)] if corbel else [(-22, 0)]); P = [(b + B, z) for b, z in P]
    for x0, x1 in ((a0, a0 + 14), (a1 - 14, a1)):
        side(x0, x1, P, 'limewash', LIME); f = -22 if not corbel else 0
        for b, z0, z1 in ((f, 24 if corbel else 0, 178 if corbel else 279),) + (((-22, 214, 279),) if corbel else ()): g.box('limewash', (x0 + .3, x1 - .3), (B + b - .8, B + b + 1), (z0, z1), WHITE, .05, .3)
    side(a1 - 2, a1 + .8, [(B + b, z) for b, z in ((-4, 262), (207, 262), (207, 274), (97, 386), (-14, 284))], 'limewash', np.array(LIME) * .72)
    for k in range(3): b0, b1 = -6 + k * 72, -6 + (k + 1) * 72; g.box('timber', (a1 - 1, a1 + 4), (B + b0, B + b1), (253 + RNG.uniform(-1.5, 1.5), 262 + RNG.uniform(-1.5, 1.5)), WOOD, .15, 1.0)
    GREY = (.105, .108, .115); post = lambda b0, b1, z0, z1: g.box('timber', (a1, a1 + 3.4), (B + b0, B + b1), (z0, z1), GREY, .15, .9)
    post(93, 101, 262, 384); post(52, 59, 262, 334); post(136, 143, 262, 336); post(59, 93, 306, 312); post(101, 136, 306, 312); post(143, 176, 332 - 26, 338 - 26); post(24, 52, 296, 302)
    u = -2 if corbel else 0
    while u < 211: w = min(RNG.uniform(11, 24), 212 - u); g.box('foot', (a1 - 4, a1 + 3.4 + RNG.uniform(-.5, .5)), (B + u + .2, B + u + w - .2), (0, 12), FOOT, .3, .5); g.box('foot', (a1 - 4, a1 + 3 + RNG.uniform(-.5, .5)), (B + max(0, u - 5) + .2, B + u + w - 5.2), (12, 24 + RNG.uniform(-.8, .8)), FOOT, .3, .5); u += w


def bare(ax, c, u, z, n, holes=0):                          # a place where the plaster fell and the bricks show
    for k in range(n):
        x, y = u + RNG.normal(0, 9), z + RNG.normal(0, 8); y = round(y / 5.2) * 5.2 + (0 if holes else .2); part(ax, c, (x, x + RNG.uniform(8, 12)), (y, y + 4.6), 'rubble', (.165, .128, .085), .9, 3, .4, .4)


def front():
    """The porch, the doors and the board with the name."""
    g.box('foot', (-2, 432), (-2, 60), (0, 14), FOOT, 0, .4); u = 0
    for r, (b0, b1) in enumerate(((.5, 24), (24, 48))):
        u = 1 - r * 14
        while u < 418: w = RNG.uniform(27, 38); x = max(u, 1), min(u + w, 417); x[1] - x[0] > 2 and g.box('paving', (x[0] + .5, x[1] - .5), (b0 + .4, b1 - .4), (10, 16 + RNG.uniform(-.5, .4)), np.array(PAVE) * (1.15 if r == 0 else .8), .18, .5); u += w
    for u in range(18): g.box('foot', (u * 24, u * 24 + 23.6), (-3.2, .4), (0, 14.5 + RNG.uniform(-.4, .4)), np.array(FOOT) * 1.5, .25, .4)
    for a in (-5, 413): g.box('paving', (a, a + 20), (-8, 3), (0, 22), WHITE, .05, .7); g.box('paving', (a + 1, a + 19), (-7, 2), (22, 26), np.array(WHITE) * 1.1, .05, .7)
    for k in range(4): g.box('foot', (13, 15.5), (2 + k * 12, 13.6 + k * 12), (16, 34), np.array(FOOT) * 1.8, .25, .4)
    side(13.6, 14.4, [(0, 34), (48, 34), (48, 250), (0, 250)], 'limewash', np.array(LIME) * 1.1)
    c = 48; planks('a', c + 60, 14, 416, 16, 250, 14, (.012, .011, .010)); g.box('paving', (14, 416), (48, 150), (12, 15.5), (.050, .053, .060))
    for i in range(12):
        for k in range(4): g.box('paving', (150 + i * 13, 162.6 + i * 13), (52 + k * 18, 69.6 + k * 18), (13, 16), (.060, .063, .070), .3, .2)
    g.box('cloth', (170, 280), (60, 136), (16, 17), (.040, .015, .009)); g.box('cloth', (176, 274), (66, 130), (17, 17.4), (.024, .010, .007)); g.box('cloth', (182, 268), (72, 124), (17.4, 17.8), (.046, .018, .010))
    for _ in range(70): a, b = RNG.uniform(184, 266), RNG.uniform(73, 122); g.turn('cloth', (a, b, 17.6), [(RNG.uniform(1, 3), 0), (.5, .5)], np.array((.075, .045, .022)) * RNG.uniform(.4, 1.2), 7)
    for a0, a1 in ((22, 31), (156, 166), (282, 291), (408, 416)): part('a', c, (a0, a1), (16, 250), 'timber', np.array(WOOD) * 1.2, 2.5, 8, .1, .3)
    for a0, a1 in ((31, 156), (291, 408)):
        boards('a', c, a0, a1, 28, 250, 0, 14.5, np.array(WOOD) * 1.15); part('a', c, (a0, a1), (16, 29), 'timber', np.array(WOOD) * 1.25, 2, 5, .1, .3); part('a', c, (a0, a1), (17.5, 19.5), 'timber', WOOD2, 3, 3); part('a', c, (a0, a1), (25.5, 27.5), 'timber', WOOD2, 3, 3)
    for z in (84, 96): part('a', c, (291, 408), (z, z + 4.6), 'timber', np.array(WOOD) * 1.25, 1.8, 4, .1, .3)
    part('a', c, (166, 282), (12, 19), 'timber', WOOD, 1.5, 5, .1, .3)
    boards('a', 1, 14, 416, 199, 290, 0, 16.8, np.array(WOOD) * .95, 2); part('a', 1, (14, 416), (188, 199.5), 'timber', np.array(WOOD) * 1.3, 2.5, 7, 0, .4)   # the band over the porch
    g.add('dark', [(a, b, z) for a in (163, 262) for b, z in ((-6, 178), (-3, 178), (-9, 219), (-12, 219))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], (.002, .002, .002))
    part('a', -12, (161, 264), (217, 221), 'timber', (.03, .024, .02), 1, 5); part('a', -6, (161, 264), (175.5, 179), 'timber', (.03, .024, .02), 1, 5)
    carve('樓酒意得', [(176 + k * 24, -10.2, 198) for k in range(4)], 23, GOLD, .4); bpy.context.view_layer.update()
    for o in GROUPS['up']: o.data.size *= 19 / max(o.dimensions[:2])      # each font has its own idea of the size


def court():
    """The way between the halls with its gallery, and what one sees of the yard."""
    wob = lambda x: .8 * math.sin(x * .08); mix = lambda p, q, k: tuple(np.array(p) * (1 - k) + np.array(q) * k)
    def east(q, t): k = (q - 240) / 210; x, y, z = mix(mix((258, 240, 242), (281, 408, 279), k), mix((180, 240, 313), (180, 450, 319), k), t); return x, y, z - 4 * math.sin(math.pi * t) * (1 - k) + wob(q)
    west = lambda q, t: (102 + 78 * t, q, 242 + 71 * t); slope(east, 240, 450); slope(west, 240, 446, np.array(TILE) * .8); moss(east, 246, 444, 70)
    g.tube('timber', [(180, b, 316 + wob(b)) for b in np.linspace(186, 449, 14)], 5, np.array(TILE) * .8, 8, .12)
    for q in (239, 450): g.tube('timber', [np.array(east(q, t)) + (0, 0, 2) for t in np.linspace(-.01, 1, 12)], 2.6, (.125, .108, .080), 8, .12)
    side(120, 121, [(238, 0), (238, 240), (239, 240), (239, 0)], 'dark', UNDER); g.box('dark', (110, 250), (242, 243), (180, 250), UNDER); g.box('timber', (176, 182), (238, 243), (230, 312), WOOD); g.box('timber', (206, 211), (238, 243), (230, 285), WOOD)
    # upper floor: dark boards behind a carved railing
    planks('b', 186, 232, 536, 100, 262, 11); planks('a', 536, 186, 373, 100, 300, 11); g.box('timber', (186, 229), (232, 536), (96, 100), WOOD); g.box('timber', (186, 373), (494, 536), (96, 100), WOOD); g.tube('timber', [(190, 400, 214), (229, 400, 214)], 2, PALE, 6)
    for a, b in ((229, 292), (229, 348), (229, 443), (229, 496)): g.box('timber', (a - 3.2, a + 3.2), (b - 3.2, b + 3.2), (0, 262 if b < 450 else 300), PALE, .08, .3)
    part('b', 232, (232, 494), (88, 101), 'timber', np.array(PALE) * 1.15, 3, 10, .05, .4); part('a', 494, (229, 373), (88, 101), 'timber', PALE, 2, 10, .05, .4)
    for b0, b1 in ((297, 343), (353, 438), (448, 491)): lattice('b', 232, b0, b1, 104, 133, np.array(PALE) * 1.05, 29)
    lattice('a', 493, 234, 373, 104, 133, np.array(PALE) * .95, 29)
    # lower floor: doors and windows
    boards('b', 226, 232, 447, 0, 88, 0, 12, np.array(PALE) * .8); g.box('dark', (225, 227), (449, 472), (0, 80), (.008, .008, .008)); g.box('dark', (222, 225), (472, 494), (0, 88), UNDER); lattice('b', 226, 474, 491, 28, 80, PALE, 17, 1); part('b', 226, (473, 492), (0, 28), 'timber', PALE, 1, 3)
    g.box('dark', (232, 373), (500, 501), (0, 88), UNDER); part('a', 497, (232, 373), (76, 89), 'timber', np.array(PALE) * 1.2, 1, 3, 0, .3)
    for a in (238, 266, 294, 322, 350): lattice('a', 497, a, a + 25, 30, 74, np.array(PALE) * 1.2, 25, 1); part('a', 497, (a, a + 25), (0, 28), 'timber', PALE, 1, 3)
    g.box('paving', (232, 386), (207, 500), (-1, 0), (.12, .12, .125))
    # the open side of the back hall, left of the way
    g.box('timber', (46, 56), (450, 460), (0, 300), WOOD); planks('a', 500, 39, 186, 0, 300, 12, WOOD); part('a', 499, (74, 110), (150, 215), 'timber', PALE, 1, 3)


def kitchen():
    """A low roof behind the front hall, with a brick chimney."""
    east = lambda q, t: (80 - 65 * t, q, 126 + 59 * t); west = lambda q, t: (-50 + 65 * t, q, 126 + 59 * t); slope(east, 226, 430); slope(west, 226, 430, np.array(TILE) * .8); moss(east, 300, 428, 14)
    g.tube('timber', [(15, b, 188) for b in np.linspace(226, 431, 8)], 4, np.array(TILE) * .8, 8, .1); g.tube('timber', [np.array(east(431, t)) + (0, 0, 2) for t in np.linspace(0, 1, 8)], 2.4, (.125, .108, .080), 8, .1); g.box('limewash', (-34, 64), (425, 428), (0, 130), LIME)
    for k in range(17):
        z = 148 + k * 6; o = 5.5 if k % 2 else 0
        for i in range(-1, 3):
            for ax in 'ab':
                u0 = (-16 if ax == 'a' else 361) + i * 11 + o; lo = -16 if ax == 'a' else 361; u = max(u0, lo), min(u0 + 10.5, lo + 22)
                if u[1] - u[0] > 1: part(ax, 361 if ax == 'a' else 6, u, (z, z + 5.5), 'rubble', np.array(BRICK) * 1.1, RNG.uniform(-.2, .5), 5, .35, .25)
    for a, b in (((-16, 6), (361, 366)), ((-16, 6), (378, 383)), ((-16, -11), (361, 383)), ((1, 6), (361, 383))): g.box('rubble', a, b, (247, 251), np.array(BRICK) * 1.7, .15, .4)
    g.box('dark', (-15, 5), (362, 382), (150, 244), (.010, .010, .010))


def annex():
    """The small side house on the right."""
    east = lambda q, t: (483 - 74 * t, q, 129 + 80 * t - 3 * math.sin(math.pi * t) + .8 * math.sin(q * .07)); west = lambda q, t: (335 + 74 * t, q, 129 + 80 * t); slope(east, 203, 408); slope(west, 203, 408, np.array(TILE) * .8); moss(east, 208, 404, 60)
    u = 200.
    while u < 408: w = min(RNG.uniform(14, 24), 410 - u); g.box('tile', (405, 414), (u + .2, u + w), (207, 212 + RNG.uniform(-.5, .8)), np.array(TILE) * 1.1, .2, .6); u += w
    for q in (202, 409): g.tube('timber', [np.array(east(q, t)) + (0, 0, 2) for t in np.linspace(-.01, 1, 12)], 2.6, (.140, .118, .085), 8, .12)
    g.box('limewash', (466, 470), (206, 412), (0, 140), LIME); g.box('limewash', (430, 470), (206, 210), (0, 128), WHITE); g.add('limewash', [(420, 206, 126), (472, 206, 126), (420, 206, 186)], [(0, 1, 2)], np.array(LIME) * .8); g.box('limewash', (430, 470), (408, 412), (0, 140), LIME)
    part('a', 206, (434, 447), (56, 98), 'dark', (.010, .010, .010), .6, 2)
    for k in range(4): a = 435 + k * 4; part('a', 206, (a - .6, a + .6), (56, 98), 'timber', PALE, 1.6, 1.4)
    for z in (56, 66, 77, 88, 98): part('a', 206, (433, 448), (z - .7, z + .7), 'timber', PALE, 1.9, 1.4)
    part('a', 206, (430, 451), (50, 54), 'rubble', (.25, .21, .16), 2.4, 4)
    for i, z in enumerate(np.arange(29, 78, 5.4)):            # the bare corner stones
        if 50 < z < 56 and i % 3: continue
        w = RNG.uniform(6, 15); part('a', 206, (470 - w, 471), (z, z + 4.8), 'rubble', (.27, .24, .19), 1.2, 4, .25, .4); part('b', 470, (205, 205 + RNG.uniform(5, 13)), (z, z + 4.8), 'rubble', (.17, .14, .10), 1.0, 4, .25, .4)
    for z in (56, 62.5, 69, 80): part('b', 470, (406, 416 + RNG.uniform(-1, 2)), (z, z + 4.8), 'rubble', (.26, .24, .20), .8, 5, .2, .4)
    for z0, z1 in ((0, 13), (13, 27)):
        u = 204. - (z0 > 0) * 5
        while u < 412: w = min(RNG.uniform(10, 22), 414 - u); part('b', 470, (max(u, 204) + .2, u + w - .2), (z0 + .2, z1 - .2), 'foot', np.array(FOOT) * (1.25, 1.2, 1.0), 3 + RNG.uniform(-.5, .5), 6, .3, .5); u += w
        for k in range(3): part('a', 206, (430 + k * 14.4, 444 + k * 14.4), (z0 + .2, z1 - .2), 'foot', np.array(FOOT) * (2.2, 2.0, 1.6), 2.5, 5, .25, .5)


hall(0, 430, 0, True); hall(25, 387, 443, False); front(); court(); kitchen(); annex()
bare('b', 430, 24, 52, 12); bare('b', 387, 624, 78, 14); bare('b', 470, 372, 55, 9); bare('b', 14.4, 22, 90, 4)
g.out(); setup(W, H, SAMPLES); OUT[0].mkdir(parents=True, exist_ok=True); 
for q, power in (((330, 400, 170), 5e5), ((225, 40, 130), 6e4)):      # a little light for the yard and the open door
    l = bpy.data.lights.new('fill', 'POINT'); l.energy, l.shadow_soft_size, l.color = power, 40, (1, .93, .84); o = bpy.data.objects.new('fill', l); SC.collection.objects.link(o); o.location = M(q)[0]
im = shot('inn', W, H, ('all', 'up'), sharp=.75, grain=.04)
o = np.concatenate([[p for p in SRC['frame'](k)[4] if p and p[3] > 200] for k in range(12)]).astype(float)[:, :3]; n = im[im[..., 3] > 200][:, :3]
gam = float(np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .75, 1.35)); f = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam; k = o.mean(0) / f(n).mean(0); im[..., :3] = np.clip(f(im[..., :3]) * k, 0, 255); print('TONE', RID, 'old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(gam, 2), 'gain', k.round(2))
yy, xx = np.mgrid[0:H, 0:W] + .5; a = ((xx - ORG[0]) + 2 * (yy - ORG[1])) / 2; b = (xx - ORG[0]) - a; shade = 0.   # soft shade on the ground
for a0, a1, b0, b1, far, dark in ((-4, 431, 0, 207, 7, 90), (430, 471, 206, 412, 7, 90), (440, 470, 400, 412, 34, 120), (25, 388, 443, 650, 7, 90)): d = np.hypot(np.maximum(np.maximum(a0 - a, a - a1), 0), np.maximum(np.maximum(b0 - b, b - b1), 0)); shade = np.maximum(shade, dark * np.clip(1 - d / far, 0, 1) ** 1.5)
shade = shade * (1 - np.clip((xx - 885) / 38, 0, 1) * (1 - np.clip((657 - yy) / 22, 0, 1))); al = im[..., 3] / 255; out = al * 255 + shade * (1 - al); im[..., :3] *= (al * 255 / np.maximum(out, 1e-6))[..., None]; im[..., 3] = out
for k, (x, y) in enumerate(((0, 0), (210, 0), (480, 0), (690, 0), (729, 1), (924, 0), (0, 302), (210, 431), (480, 431), (690, 352), (729, 353), (924, 257))):
    w, h = SRC['frame'](k)[:2]; p = cut(im, x, y, w, h); q = np.array([c[:3] for c in SRC['frame'](k)[4] if c and c[3] > 200]).mean(0); m = p[p[..., 3] > 200][:, :3].mean(0); print('PIECE', k, 'old', q.round(), 'new', m.round()); save(RID, k, p, *SRC['size'])
save(RID, 12, np.zeros((1, 1, 4)), *SRC['size'])
