"""The ten spears (枪, obj-spear*.spr) as pictures for the bag, the stash and the shops, with three pixels for one of the original. No pixel of the original art is used.
The original gives only the look to keep: the slope, the length, the outline and the colours of each spear.
  tools/art/art item v1 qiang-01 qiang-02 ...    draws and packs them"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from item3d import *

SILVER, RED, TEAL = map(np.array, ((.66, .68, .71), (.60, .04, .03), (.03, .34, .40)))
widths = lambda *k: (lambda t: np.interp(t, [q[0] for q in k], [q[1] for q in k]))      # (place from 0 to 1, half width)
bands = lambda col, n, dark=.55: (lambda t, th: np.asarray(col) * (1.1 - dark * (np.abs((t * n) % 1 - .5) < .13))[..., None] * np.ones((*np.broadcast_shapes(t.shape, th.shape), 1)))
UP = ('carried', (0, 0, 1.))
needle = lambda wide, neck=.9, at=.80, k=1.35: (lambda t: np.where(t < at, .02 + wide * np.clip(t / at, 0, 1) ** k, neck + (wide - neck) * np.clip(1 - (t - at) / (1 - at), 0, 1) ** .8))      # half the width of a slim point with hollow sides; at: the widest place


def pole(S, l0, l1, col, worn=None, r=1.05, seed=1, stripes=0, gloss=.45):
    """An old shaft: grain, dark stains, and places where hands rubbed the colour off, so that the colour worn shows. stripes: the number of bands of the colour worn that wind around it."""
    def f(t, th):
        n = (len(t), th.shape[1]); long = l1 - l0; k = lambda a, b, i: noise(n, (max(3, int(long / a)), b), seed + i); C = np.asarray(col, float) * (1 + .34 * k(2.2, 5, 0) + .26 * k(9, 14, 1) + .20 * k(.7, 7, 2))[..., None]
        if worn is not None: C = lerp(C, np.asarray(worn, float) * (1 + .2 * k(1, 6, 3))[..., None], (.85 * ease((k(3.2, 6, 4) * .8 + k(.8, 9, 5) * .5 - .10) / .30))[..., None])
        if stripes: C = lerp(C, np.asarray(worn, float) * (1 + .3 * k(2, 5, 6))[..., None], (.9 * ease((np.cos(t * stripes * TAU + th) - .25) / .25))[..., None])
        return C * (1 - .55 * ease((k(4, 5, 7) - .22) / .3))[..., None]
    S.B.wear(gloss); S.rod(l0, l1, lambda t: r * (1 + .05 * np.sin(t * (l1 - l0) * .5 + seed)), f, max(90, int(6 * (l1 - l0))), 40)


def collar(S, l, r=1.6, col=GOLD, w=.7, n=1):
    """A metal ring around the shaft."""
    S.B.wear(.8)
    for i in range(n): S.rod(l + i * 1.9 * w - w, l + i * 1.9 * w + w, lambda t: r + .22 * np.sin(math.pi * t), bands(np.asarray(col, float), 1, .35))


def foot(S, l0, col=GOLD, r=1.35):
    """The metal end of the shaft."""
    S.B.wear(.75); S.rod(l0, S.L, lambda t: r * np.where(t < .55, 1 + .15 * np.sin(t * 22), np.sqrt(np.clip(1 - ((t - .55) / .47) ** 2, .01, 1))), bands(np.asarray(col, float), 4, .5)); collar(S, l0, r + .25, col)


def spike(S, points, r, col, h=1., end=.04):
    """A curved horn through the points (l, a) of the spear."""
    P = curve(points, 40); u = np.linspace(0, 1, 40); S.B.wear(.75); S.B.tube(S.at(P[:, 0], P[:, 1], h), r * (1 - u) ** .7 + end, np.asarray(col, float)[None] * (.75 + .45 * u)[:, None], 14, .85, UP)


def moon(S, points, half, col=(.62, .64, .67), core=(.20, .22, .25), h=.3, seed=5):
    """A side blade like a moon through the points (l, a): bright edges, a dark middle."""
    P = S.at(*np.array(points, float).T)[:, :2]; M = Bent(S.B, *P); S.B.wear(.5); M.blade(0, M.L, widths((0, .04), (.18, half * .62), (.5, half), (.82, half * .62), (1, .04)), .75, steel(seed, col, core, .22, edge_w=.62, fold=.05, right=.9), 'ridge', 260, 61, h)


def hair(B, x, y, dx, dy, col, seed, n=60, width=1.6):
    """A tassel of horse hair that hangs down."""
    g = np.random.default_rng(seed); u = np.linspace(0, 1, 18); B.wear(.12)
    for i in range(n): q = g.uniform(-1, 1, 3); B.tube(np.stack([x + dx * u + width * q[0] * np.sin(u * 2.3) + .25 * np.sin(5 * u + 6 * q[2]) * u, y + dy * u * (.80 + .2 * q[1]), 1.0 + .9 * q[2] * u ** .5], -1), .24 * (1 - .65 * u), np.asarray(col) * (.55 + .8 * g.random()), 6, 1., UP)


def q01(B):      # Điểm Cang: a silver leaf with a green and dark red heart, a cyan collar, a pale shaft with brown parts
    S = Long(B, (2.4, 1), (19.8, 100.4)); B.wear(.45); heart = lambda C, t, a, l: cut_in(paint(C, (np.abs(a) < .36) & (t > .30), lerp(np.array((.05, .42, .28)), np.array((.36, .05, .04)), ease((t - .55) / .2)[..., None]) * np.ones_like(C)), braid, a * 1.8, l, (.72, .86, .76), .8, (np.abs(a) < .33) & (t > .42) & (t < .9), size=3.2, w=.13, wide=.38)
    S.blade(0, 17.5, needle(2.35, 1.0, .82, 1.15), 1.3, steel(11, core=(.05, .42, .28), core_w=.36, edge_w=.66, fold=.05, sign=heart), 'ridge', 700)
    for s in (-1, 1): spike(S, ((17.2, s * .6), (16.7, s * 2.1), (14.0, s * 3.0)), .65, (.10, .60, .72), 1.0)
    pole(S, 24, 97, (.62, .74, .76), (.24, .13, .07), seed=12); pole(S, 25.5, 31, (.40, .19, .06), (.80, .56, .16), 1.12, 13); pole(S, 48, 58, (.30, .15, .08), (.74, .76, .74), 1.12, 14)
    B.wear(.75); S.rod(16.4, 25.5, lambda t: 1.75 - .45 * t + .12 * np.sin(t * 30), bands(GOLD, 5)); collar(S, 17.2, 2.0, (.12, .56, .66), .9); collar(S, 25.2, 1.6); collar(S, 31.4, 1.5, (.08, .12, .55)); collar(S, 48, 1.45, SILVER); collar(S, 58, 1.45, SILVER); collar(S, 93.6, 1.5, (.08, .12, .55)); foot(S, 95)


def q02(B):      # Hoàn Tử: a wavy snake blade between two moons, a rose stone in green leaves, a striped shaft, crowns of fur at the end
    S = Long(B, (4.4, 6), (19.3, 97.8)); k = np.linspace(0, 1, 31); W = Bent(B, *S.at(21 * k, 1.6 * np.sin(k / .86 * TAU * 2.5) * np.interp(k, (0, .10, .25, .70, .86, 1), (0, .4, .9, 1, 0, 0)))[:, :2]); B.wear(.5)      # the tip and the base are on the line of the shaft
    W.blade(0, W.L, widths((0, .02), (.10, .55), (.45, .95), (1, 1.25)), 1.0, steel(21, core=(.16, .17, .20), core_w=.24, edge_w=.62, fold=.05), 'ridge', 700, 61, .4)
    for s, P in ((-1, ((17.6, -5.6), (21.5, -3.9), (25.5, -3.9), (29.6, -5.7))), (1, ((19.2, 5.6), (22.5, 3.9), (26, 3.9), (30.6, 6.6)))):
        moon(S, P, 1.25, seed=22)
        for l in (22.0, 25.2): spike(S, ((l, 0), (l - .5, s * 2), (l, s * 4)), .62, (.62, .50, .10), .4, .3)
        spike(S, ((25.5, s * .6), (23.4, s * 2.0), (20.6, s * 2.3)), .72, (.05, .42, .10), 1.4); spike(S, ((25.6, s * .6), (27.0, s * 1.9), (29.6, s * 2.1)), .66, (.07, .48, .12), 1.4)
    pole(S, 21, 80, (.55, .10, .05), (.82, .60, .13), 1.05, 23, 7); pole(S, 78, 92, (.10, .07, .07), (.80, .56, .16), 1.05, 24); B.wear(.8); S.rod(18.0, 21.5, lambda t: 1.15 + .5 * t, bands(GOLD, 2)); collar(S, 18.2, 1.25, GOLD, .5); collar(S, 20.4, 1.7, GOLD, .8); collar(S, 28.4, 1.5, GOLD, .6, 2); B.wear(1.); S.ball(23.6, (1.35, 2.3, 1.1), (.86, .26, .36), 0, 1.4)
    g = np.random.default_rng(26); u = np.linspace(0, 1, 16)
    for l, long in ((79.5, 7.0), (87.0, 6.4)):      # two crowns of white and grey fur
        B.wear(.08)
        for i in range(150):
            w, q, h = g.uniform(-1, 1), g.uniform(.45, 1), g.uniform(-.3, 1); out = w * (2.2 + 2.4 * q); tone = np.array(((.86, .85, .82), (.60, .61, .63), (.88, .86, .84), (.24, .20, .20), (.70, .42, .42))[i % 5]) * g.uniform(.75, 1.1)
            B.tube(S.at(l + long * q * (1 - .30 * abs(w)) * u ** 1.15 + .25 * np.sin(4 * u + i), w * .9 + (out - w * .9) * np.sin(u * 1.75) + .3 * np.sin(5 * u + 2 * i) * u, .9 + h * np.sin(u * 2.2)), .27 * (1 - .8 * u), tone[None] * (.62 + .5 * u)[:, None], 6, 1., UP)
        collar(S, l, 1.6, GOLD, .7)
    foot(S, 89.5)


def q03(B):      # Báo Vĩ: a black barbed head with silver edges, a guard of silver claws, a golden socket, orange hair, a green shaft
    S = Long(B, (4.2, 1), (22, 101)); B.wear(.5); half = lambda t: np.interp(t, (0, .28, .50, .52, .60, .72, .74, .84, 1), (.05, 1.3, 1.9, 3.1, 1.7, 2.2, 3.3, 1.8, 1.1)); S.blade(0, 23.5, half, 1.2, steel(31, (.09, .09, .10), (.02, .02, .025), .22, edge_w=.70, fold=.06, right=.9, sign=lambda C, t, a, l: cut_in(C, clouds, a * 2.0, l, (.48, .50, .53), .9, (np.abs(a) < .60) & (t > .32) & (t < .92), size=3.6, w=.13)), 'ridge', 800)
    pole(S, 36, 89, (.02, .26, .19), (.72, .56, .20), seed=33); B.wear(.8); S.rod(23, 36.5, lambda t: 1.55 - .15 * t + .16 * np.sin(t * 34), bands(GOLD, 6))
    for s, up in ((-1, 3.6), (1, 1.6)):
        spike(S, ((23.6, 0), (23.0, s * 2.6), (23.4, s * 5.0), (23.4 + up, s * 6.8)), 1.05, SILVER * 1.05, 1.0); spike(S, ((23.4, s * 2.2), (21.6, s * 3.4), (19.2, s * 3.3)), .72, SILVER, 1.1); spike(S, ((23.8, s * 1.4), (25.8, s * 2.7), (28.4, s * 2.6)), .68, SILVER * .9, 1.1)
    B.wear(.9); S.plate(23.6, [(0, -2.4), (1.7, 0), (0, 2.4), (-1.7, 0)], 1.0, lambda r, x, y: GOLD * (1.1 - .6 * (np.abs(r - .7) < .08))[..., None], 0, 1.4, .5); hair(B, 10.2, 37.2, 1.0, 13.5, (.86, .26, .03), 34); collar(S, 36.6, 1.75, GOLD, .8); collar(S, 52, 1.5); foot(S, 88)


def q04(B):      # Phá Thiên Kích: a white and gold point, two large moons on golden arms, red stones, red hair, a bright green shaft
    S = Long(B, (4.2, 1.5), (21, 99.4)); B.wear(.5); S.blade(0, 23.5, needle(1.6, 1.1, .86, 1.25), 1.4, steel(41, (.70, .71, .72), (.88, .66, .24), .30, edge_w=.72, fold=.04, right=.9), 'ridge', 700)
    pole(S, 32, 84.5, (.24, .52, .035), (.82, .72, .22), 1.15, 42); B.wear(.85); S.rod(22, 34, lambda t: 1.35 + .35 * np.cos(t * TAU) + .10 * np.sin(t * 30), bands(GOLD, 5))
    for s, d in ((-1, 0), (1, 0)):
        moon(S, ((15.6, s * 7.3), (20.5, s * 5.4), (26.5, s * 4.9), (32.5, s * 5.9), (36.6, s * 7.6)), 1.65, (.72, .74, .77), (.36, .38, .42), .3, 43)
        for l, e in ((23.4, 21.8), (30.6, 31.6)): spike(S, ((l, 0), (l + .3, s * 2.2), (e, s * 5.0)), .95, GOLD * 1.1, .9, .35)
        spike(S, ((25.4, s * 1.2), (27.0, s * 2.9), (29.0, s * 1.3)), .5, GOLD, 1.1, .2)
    B.wear(1.)
    for l in (23.4, 31.0): S.ball(l, (.95, 1.15, .8), RED * 1.1, 0, 1.7)
    hair(B, 9.0, 33.4, -.9, 11, (.82, .12, .03), 44, 46, 1.2); collar(S, 33.2, 1.6); collar(S, 84.6, 1.55, GOLD, .8, 2); pole(S, 86, 97, (.66, .66, .64), (.36, .34, .32), 1.05, 45); foot(S, 95, SILVER)


def q11(B):      # Thiết Thương: a plain black iron leaf with worn bright edges, a dark brown shaft
    S = Long(B, (2.2, 2.8), (21.4, 73.8)); B.wear(.4); S.blade(0, 17.5, widths((0, .05), (.30, 1.7), (.62, 2.6), (.86, 1.9), (1, 1.0)), 1.2, steel(51, (.15, .14, .14), (.025, .022, .022), .34, (.80, .74, .72), .68, .18, .12, right=.85), 'ridge', 700)
    pole(S, 20, 70, (.23, .095, .035), None, 1.05, 52); B.wear(.5); S.rod(16.5, 24.5, lambda t: 1.35 - .1 * t, bands((.17, .15, .15), 3, .5))
    collar(S, 17.4, 1.5, (.34, .31, .30)); collar(S, 24.4, 1.45, (.42, .38, .36)); pole(S, 40, 48, (.10, .045, .025), (.34, .16, .07), 1.15, 53, 6); collar(S, 40, 1.35, (.34, .31, .30), .4); collar(S, 48, 1.35, (.34, .31, .30), .4); foot(S, 69.8, GOLD * .9)


def q13(B):      # Nhạn Linh: a slim pale golden point, three pairs of wings like a goose in flight, a red stone, a shaft of old gold
    S = Long(B, (2.0, .3), (21.9, 74.2)); pale = np.array((.80, .74, .42)); B.wear(.5); S.blade(0, 20, needle(1.55, 1.0, .84, 1.1), 1.3, steel(61, (.72, .66, .40), (.48, .30, .05), .22, (.98, .96, .78), .66, fold=.05, right=.62, stain=(.4, .3, .1)), 'ridge', 700)
    pole(S, 34, 71, (.46, .43, .19), (.86, .74, .30), .95, 62); B.wear(.8); S.rod(18.5, 36, lambda t: 1.25 + .28 * np.sin(t * 19) - .15 * t, bands(GOLD * .95, 7))
    for l, k in ((19.5, 1.15), (27.2, 1.), (35.4, .95)):
        for s in (-1, 1):
            for i, (out, up) in enumerate(((4.3, 5.2), (3.6, 2.4), (2.6, .2))): spike(S, ((l + .5 * i, s * .4), (l + .9 * i + .6, s * out * .62 * k), (l + .7 * i - up * k, s * out * k)), (.78 - .1 * i) * k, pale * (1.1 - .13 * i), 1.0 - .2 * i)
        collar(S, l + .8, 1.5, GOLD)
    B.wear(1.); S.ball(20.2, (.95, 1.25, .8), RED * 1.2, 0, 1.8); foot(S, 67.5)


def q14(B):      # Hỏa Nhuệ: a head of fire, red to yellow, with golden flames at its sides, a lavender shaft
    S = Long(B, (2.2, 1.2), (21.6, 74.2)); B.wear(.45)
    def fire(C, t, a, l):
        n = C.shape[:2]; k = np.clip(.95 - 1.35 * np.abs(a + .12 * np.sin(1.1 * l)) + .55 * (t - .45) + .20 * noise(n, (16, 4), 72, False), 0, 1)[..., None]; hot = lerp(lerp(np.array((.50, .025, .01)), np.array((.95, .22, .015)), np.clip(k * 2, 0, 1)), np.array((1., .80, .20)), np.clip(k * 2 - 1, 0, 1)); hot = hot * (1 - .45 * stroke(((l * .32 + 1.1 * np.abs(a) + .25 * np.sin(3 * a)) % 1 - .5) * 3, .12, .2))[..., None]
        return lerp(hot, np.array((1., .62, .16)) * np.ones_like(C), ease((np.abs(a) - .84) / .08)[..., None])
    S.blade(0, 25.5, needle(2.15, 1.1, .62, 1.2), 1.5, lambda t, a, l: fire(np.ones((len(t), a.shape[1], 3)), t, a, l), 'ridge', 800, 121)
    for s in (-1, 1):
        for P, r in ((((21.5, .3), (18.5, 2.6), (15.6, 2.7), (11.8, 3.9)), 1.05), (((23.5, .3), (21.0, 2.3), (19.2, 2.6), (16.6, 4.2)), .9), (((25, .3), (23.6, 1.6), (22.0, 1.9), (20.8, 3.4)), .8)): spike(S, [(l, s * a) for l, a in P], r, (.98, .70, .15), .9)
    pole(S, 38, 67, (.34, .27, .58), (.80, .78, .90), 1.1, 73); pole(S, 27, 39, (.42, .16, .07), (.90, .78, .56), 1.15, 74); collar(S, 25.8, 1.6, (.46, .38, .74), .8); collar(S, 30, 1.5, (.46, .38, .74), .5); collar(S, 38.6, 1.5, GOLD); foot(S, 66.5, (.80, .34, .06), 1.5)


def q21(B):      # Trường Thương: a plain old leaf of grey steel with a groove, a blue cloth with two ribbons, a thick shaft of yellow wood
    S = Long(B, (3.3, .8), (44.2, 100.4)); B.wear(.4); S.blade(0, 21, widths((0, .05), (.35, 2.0), (.66, 2.8), (.88, 2.0), (1, 1.2)), 1.3, steel(81, (.52, .49, .45), (.20, .17, .13), .22, (.88, .85, .80), .72, .12, .13, right=.75), 'ridge', 700)
    pole(S, 34, 107.5, (.38, .32, .11), (.66, .60, .30), 1.45, 82, gloss=.3); B.wear(.5); S.rod(19.5, 25, lambda t: 1.4 + .15 * t, bands(SILVER * .8, 3))
    for i, l in enumerate((52, 69, 86)): collar(S, l, 1.6, (.30, .21, .07), .5, 2)
    B.wear(.12); cloth = np.array((.115, .155, .235)); S.rod(23, 38, lambda t: 1.75 + .16 * np.sin(t * 40), lambda t, th: cloth * (1 + .45 * np.sin(t * 40 + 1.2 * np.sin(th)) + .25 * noise((len(t), th.shape[1]), (12, 7), 83))[..., None], 200)
    for P, c, sd in (((15.4, 33), (14.6, 39), (15.6, 45), (13.0, 50), (12.4, 55.5)), 1., 0), (((16.0, 33), (17.2, 40), (16.8, 47), (18.8, 53), (19.6, 59.5)), 1.35, 1):      # the ends of the cloth hang down
        R = Bent(B, *P); R.blade(0, R.L, lambda t: (.90 + .35 * np.sin(t * 9 + sd) * t) * np.where(t > .93, .75 + .25 * np.sin(t * 400), 1), .35, lambda t, a, l, c=c: lerp(cloth * c, np.array((.40, .40, .43)), .55 * ease(noise((len(t), a.shape[1]), (14, 5), 85 + sd, False) + .35)[..., None]) * (1.05 + .5 * np.sin(l * .75 + 1.4 * a + sd) + .15 * np.sin(9 * l) - .35 * (np.abs(np.abs(a) - .74) < .08))[..., None], 'flat', 300, 41, 1.7)
    collar(S, 37.6, 1.95, (.56, .54, .50), .5); foot(S, 103.5, (.40, .30, .10), 1.6)


def q22(B):      # Câu Liêm: a leaf with a teal heart, a long cross blade with hooks, a cream and maroon shaft with teal bands
    S = Long(B, (4.3, .2), (45.4, 101)); B.wear(.5); dark = (.10, .11, .12); S.blade(0, 20.5, widths((0, .05), (.35, 1.9), (.70, 3.0), (.90, 2.0), (1, 1.1)), 1.3, steel(91, (.17, .18, .19), TEAL, .30, edge_w=.66, fold=.06, right=.9, sign=lambda C, t, a, l: paint(C, np.abs(a) < .05, np.array((.30, .72, .76)))), 'ridge', 700)
    c = np.array((15.2, 26.0)); d = np.array((15.6, -6.0)) / 16.7      # the cross blade is not at a right angle: it climbs to the right
    for s, long in ((-1, 14.8), (1, 16.2)):
        T = Long(B, c + d * s * .6, c + d * s * long); B.wear(.5); T.blade(0, T.L, widths((0, .9), (.22, 1.1), (.55, 1.9), (.80, 1.35), (1, .05)), .9, steel(92 + s, (.20, .21, .22), (.035, .037, .042), .30, edge_w=.62, fold=.06, right=.95), 'ridge', 500, 81, .2)
        for q in (-1, 1): B.wear(.75); P = curve(((3.0, q * .7), (4.4, q * 2.3), (2.6, q * 3.6)), 30); u = np.linspace(0, 1, 30); B.tube(T.at(P[:, 0], P[:, 1], .5), .72 * (1 - u) ** .7 + .04, SILVER[None] * (.7 + .5 * u)[:, None], 12, .85, UP)
    pole(S, 21, 55, (.66, .52, .34), (.38, .24, .12), 1.25, 94); pole(S, 54, 80, (.27, .075, .085), (.62, .44, .22), 1.2, 95); pole(S, 79, 107, (.72, .58, .38), (.42, .27, .14), 1.25, 96); collar(S, 20.2, 1.6, TEAL * 1.3, .9); collar(S, 40.5, 1.6, TEAL * 1.3, .9); collar(S, 54.5, 1.5, GOLD); collar(S, 79.5, 1.5, GOLD); collar(S, 26.4, 1.7, SILVER, .6); collar(S, 30.6, 1.7, SILVER, .6); foot(S, 104.5, (.62, .48, .26))
    B.wear(.85); S.plate(28.4, [(0, -2.6), (1.9, -1.2), (1.9, 1.2), (0, 2.6), (-1.9, 1.2), (-1.9, -1.2)], .9, lambda r, x, y: SILVER * .8 * (1.1 + .4 * (r > .88) - .6 * (np.abs(r - .74) < .07))[..., None], 0, 1.2, .5); B.wear(1.); S.ball(28.4, (.85, 1.0, .7), TEAL * 1.6, 0, 2.1)


def q23(B):      # Tú Cốt: a broad three edged head, white, green and ice blue, with barbs, a red bronze shaft with a guard of four leaves
    S = Long(B, (3.3, 1), (43.2, 99.6)); B.wear(.5)
    def col(t, a, l): n = (len(t), a.shape[1]); C = lerp(np.array((.86, .90, .86)), np.array((.20, .33, .13)), ease((a + .72) / .30)[..., None]) * np.ones((*n, 1)); C = C * (1 + .16 * noise(n, (30, 5), 101, False) + .10 * np.sin(3 * l + 4 * a))[..., None]; C = cut_in(C, clouds, a * 3.2 + .5, l, (.68, .80, .50), .9, (a > -.38) & (a < .22) & (t > .30) & (t < .93), size=3.6, w=.14); C = paint(C, np.abs(a - .36) < .07, np.array((.02, .05, .05))); C = lerp(C, np.array((.42, .66, .84)) * np.ones_like(C), ease((a - .44) / .08)[..., None]); return lerp(C, np.array((.92, .98, 1.)) * np.ones_like(C), ease((np.abs(a) - .82) / .08)[..., None])
    S.blade(0, 21, needle(3.3, 1.2, .90, 1.2), 1.5, col, 'ridge', 800)
    for s in (-1, 1): spike(S, ((16.6, s * 1.6), (18.8, s * 3.3), (22.6, s * 4.0)), .85, (.60, .72, .56), .6)
    copper = np.array((.56, .19, .12)); pole(S, 20, 80, copper * .85, (.92, .56, .44), 1.35, 102); pole(S, 79, 106, (.24, .07, .04), (.80, .42, .30), 1.35, 103); collar(S, 21.4, 1.7, copper * 1.3, .8)
    def petal(points, half, h):      # a copper leaf with a rib, dark veins and a bright rim
        M = Bent(B, *S.at(*np.array(points, float).T)[:, :2]); B.wear(.6); M.blade(0, M.L, widths((0, .5), (.38, half), (.70, half * .55), (1, .03)), .9, lambda t, a, l: copper * (1.05 + .55 * (np.abs(a) > .74) + .5 * (np.abs(a) < .10) - .62 * (np.sin((l * .75 - 1.0 * np.abs(a)) * TAU) > .60) * (np.abs(a) < .70) * (np.abs(a) > .14))[..., None] * lerp(np.ones(3), np.array((1.25, 1.7, 1.5)), ease((t - .55) / .4)[..., None]), 'ridge', 260, 61, h)
    for s in (-1, 1): petal(((33.6, s * .5), (35.0, s * 3.2), (33.2, s * 6.6)), 1.35, .7); petal(((32.0, s * .5), (30.4, s * 3.0), (26.0, s * 4.6)), 1.45, 1.0)
    collar(S, 29.6, 1.7, copper * 1.5, .6); collar(S, 35.4, 1.7, copper * 1.5, .6); B.wear(.7); S.carve(32.5, [(0, -2.9), (1.9, -1.2), (1.9, 1.2), (0, 2.9), (-1.9, 1.2), (-1.9, -1.2)], .9, lambda x, y: .9 * np.clip(1 - np.abs(x) / 1.7 - np.abs(y) / 2.7, 0, 1) + .35 * ridge(x, y, ((0, -2.4), (0, 0), (0, 2.4)), .3, 1., 1.), copper * 1.3, (.10, .02, .012), (1., .68, .50), lift=1.3, bevel=.35)
    collar(S, 79, 1.8, copper * 1.4, .8); B.wear(.7); S.rod(80, 88, lambda t: 1.5 + .95 * np.sin(math.pi * t) ** 1.3, lambda t, th: copper * 1.35 * (1 - .60 * (np.sin(4 * th + 7 * t) > .55))[..., None]); collar(S, 88.6, 1.8, copper * 1.4, .8); foot(S, 102, copper * 1.5, 1.6)


render({'qiang-01': q01, 'qiang-02': q02, 'qiang-03': q03, 'qiang-04': q04, 'qiang-11': q11, 'qiang-13': q13, 'qiang-14': q14, 'qiang-21': q21, 'qiang-22': q22, 'qiang-23': q23}, tone=(1.16, 1.16, 1.16), gamma=1.25)
