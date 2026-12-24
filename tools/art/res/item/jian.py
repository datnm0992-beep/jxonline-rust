"""The ten straight swords (剑, obj-sword*.spr) as pictures for the bag, the stash and the shops, with three pixels for one of the original. No pixel of the original art is used.
The original gives only the look to keep: the slope, the length, the outline and the colours of each sword.
  tools/art/art item jian-01 jian-02 ...    draws them; add --use VER to pack and activate"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from item3d import *

STEEL, WHITE, GOLD, BRASS, RUST, BLACK = map(np.array, ((.62, .64, .67), (.93, .94, .95), (.80, .56, .16), (.52, .38, .16), (.30, .115, .055), (.022, .022, .026)))
point = lambda w, end=.10, k=.8: lambda t: w(t) * np.clip((1 - t) / end, 0, 1) ** k      # a blade that ends in a point
line = lambda a, b=None: (lambda t: a + ((a if b is None else b) - a) * t)


def steel(seed, col=STEEL, core=None, core_w=.24, edge=WHITE, edge_w=.80, rust=0., pit=.10, dark=.55, stain=RUST, right=.72, fold=.11, sign=None):
    """Old steel: a light left side, a darker right side, bright ground edges, a groove of another colour, scratches along the blade and rust."""
    def f(t, a, l):
        n = (len(t), a.shape[1]); C = np.asarray(col) * np.where(a < 0, 1.08, dark)[..., None] * np.ones((*n, 1)); C = C * (1 + pit * noise(n, (90, 5), seed, False) + pit * noise(n, (14, 9), seed + 1, False) + .10 * np.sin(2.6 * l + 3 * a))[..., None]
        wave = l * 1.15 + 2.2 * noise(n, (16, 3), seed + 6, False) + 1.6 * a; C = C * (1 + fold * np.sin(5.2 * wave) + .5 * fold * np.sin(11.7 * wave + 3 * a))[..., None]      # the layers of folded steel
        if core is not None: C = paint(C, np.abs(a) < core_w, np.asarray(core) * (1 + .22 * noise(n, (40, 4), seed + 2, False))[..., None]); C = paint(C, np.abs(np.abs(a) - core_w) < .05, np.asarray(core) * .35)
        C = lerp(C, np.asarray(edge) * np.where(a < 0, 1.06, right)[..., None], ease((np.abs(a) - edge_w + .05) / .1)[..., None])
        if rust: k = ease((noise(n, (26, 5), seed + 3, False) * .6 + noise(n, (80, 14), seed + 4, False) * .5 + rust - .42) / .45); C = lerp(C, np.asarray(stain) * (1 + .5 * noise(n, (120, 20), seed + 5, False))[..., None], .85 * k[..., None])
        return sign(C, t, a, l) if sign else C
    return f


def wrapped(col, turns=10, under=None):
    """A grip with a flat cord that crosses over itself. The skin of the grip shows in the diamonds between."""
    def f(t, th):
        p, q = t * turns * math.pi + 2 * th, t * turns * math.pi - 2 * th; a, b = np.sin(p), np.sin(q); w = np.maximum(a, b); twist = .82 + .30 * np.sin(np.where(a > b, q, p) * 5); C = np.asarray(col) * ((.75 + .65 * np.clip(w, 0, 1)) * twist)[..., None]
        return np.where((w > .25)[..., None], C, (np.asarray(col) * .22 if under is None else np.asarray(under, float)) * np.ones_like(C))
    return f


metal = lambda col, seed=1, k=.25: (lambda *q: np.asarray(col) * (1 + k * noise((q[1].shape[0] if q[1].ndim > 1 and q[1].shape[0] > 1 else q[0].shape[0], q[1].shape[1]), (6, 9), seed))[..., None])
ring = lambda S, l, a, R, r, col, h=0., n=60: S.B.tube(S.at(l + R * np.sin(np.linspace(0, TAU, n)), a + R * np.cos(np.linspace(0, TAU, n)), h), np.full(n, r), np.asarray(col, float), 12, 1., ('carried', (0, 0, 1.)))


def s01(B):      # an old rusty broad sword with a ring at the end and a cross guard
    S = Long(B, (16.3, 7), (5.2, 75)); B.wear(.35); S.blade(17.5, S.L, lambda t: (point(line(4.3, 2.9), .16)(t), point(line(4.6, 2.5), .16)(t)), 1.5, steel(11, (.60, .52, .46), (.33, .20, .14), .15, (.86, .80, .74), .84, .40, .16, .30, (.33, .16, .09), .42, .06, lambda C, t, a, l: cut_in(paint(C, noise(C.shape[:2], (60, 9), 19, False) > .95, np.array((.10, .05, .035))), meander, a * 3.6, l, (.15, .08, .05), .75, (t > .04) & (t < .50), size=3.0, w=.15)), 'flat')
    B.wear(.2); S.rod(4.2, 14.5, lambda t: 1.15 + .12 * np.sin(t * 40), wrapped((.42, .12, .07), 9)); B.wear(.5); ring(S, 1.6, 0, 2.1, .52, (.36, .40, .38)); ring(S, 4.3, 0, .95, .4, (.42, .36, .30))
    S.plate(15.6, [(-7.2, -1.5), (0, -1.1), (7.2, -1.5), (7.4, 1.6), (0, 2.1), (-7.4, 1.6)], 1.9, lambda r, x, y: np.array((.58, .43, .37)) * (1 + .35 * noise((44, 320), (5, 12), 5) - .30 * (r > .86))[..., None]); S.plate(15.7, [(-5.6, -.5), (5.6, -.5), (5.6, .6), (-5.6, .6)], .5, lambda r, x, y: cut_in(np.array((.40, .07, .05)) * np.ones((*x.shape, 1)), meander, y, x + 40, (.80, .55, .34), .9, size=1.15, w=.13), 0, 1.7)
    for a in (-5.9, 0, 5.9): S.ball(15.7, (.62, .62, .6), (.78, .66, .52), a, 2.)


def s02(B):      # a fine steel sword: green stone, pale grip, dark blue guard, a gold plate on the blade
    S = Long(B, (18.8, 3), (3.4, 75.4)); B.wear(.75); S.blade(17, S.L, point(line(3.2, 2.2), .14), 1.5, steel(21, (.70, .73, .78), (.10, .13, .24), .14, (.95, .98, 1.), .72, 0, .10, .16, right=.50, sign=lambda C, t, a, l: cut_in(C, clouds, a * 2.9, l, (.20, .25, .42), .55, (l > 28.5) & (l < 60), size=3.2, w=.15))); B.wear(.7); S.blade(17.2, 26.5, lambda t: 2.0 - .5 * t - 1.3 * ease((t - .75) / .25), 1.0, lambda t, a, l: paint(cut_in(GOLD * 1.15 * np.ones((len(t), a.shape[1], 1)), scales, a * 1.8, l, (.24, .11, .02), .95, size=1.3), np.abs(a) > .84, GOLD * 1.5), 'flat', 120, 41, 1.0)
    B.wear(.35); S.rod(4.4, 14.2, lambda t: 1.0 + .10 * np.sin(t * 34), wrapped((.60, .62, .30), 10)); B.wear(1.); S.ball(2.2, (1.55, 1.75, 1.4), (.02, .52, .14)); B.wear(.7); ring(S, 4.1, 0, .75, .42, GOLD * .9); S.ball(.1, (.6, .6, .6), GOLD)
    for s in (-1, 1): t = np.linspace(0, 1, 30); B.tube(S.at(16 - 1.5 * np.sin(t * 2.6), s * (.8 + 5.2 * t), .9), 1.35 * (1 - .75 * t), np.array((.13, .15, .30)), 14, .9, ('carried', (0, 0, 1.))); S.ball(15.1, (.55, .55, .5), (.45, .48, .70), s * 6, 1.)
    S.plate(16, [(-2.4, -1.6), (0, -2.2), (2.4, -1.6), (2.9, 0), (2.3, 1.6), (0, 2.3), (-2.3, 1.6), (-2.9, 0)], 2.1, metal((.20, .23, .42), 7)); B.wear(1.); S.ball(16, (.9, .9, .7), (.60, .78, .95), 0, 1.9)


def s03(B):      # a jade green blade with white edges, a green guard with a red stone
    S = Long(B, (20, 4.5), (1.9, 75.4)); B.wear(.7); S.blade(20, S.L, point(line(2.9, 2.1), .12), 1.4, steel(31, (.16, .50, .42), (.010, .16, .12), .32, (.90, 1., .97), .70, 0, .14, .60, right=1., sign=lambda C, t, a, l: cut_in(C, clouds, a * 2.6, l, (.50, .95, .82), 1., (np.abs(a) < .33) & (t > .10) & (t < .90), size=2.3, w=.13)), 'groove'); B.wear(.3); S.rod(3.2, 15.5, lambda t: .95 + .12 * np.sin(t * 30), wrapped((.50, .46, .34), 11)); B.wear(.7); S.ball(1.7, (1.5, 1.7, 1.3), BRASS * 1.2); ring(S, 3.5, 0, .7, .35, GOLD); S.rod(15, 17, lambda t: 1.5 + .35 * np.sin(t * math.pi), lambda t, th: GOLD * np.ones((*np.broadcast_shapes(t.shape, th.shape), 1)))
    S.plate(20.2, [(-1.3, -4), (0, -4.6), (1.3, -4), (2.3, -2.6), (5.0, -2.2), (3.6, -.4), (5.2, 1.4), (2.8, 2.2), (2.0, 4.6), (0, 6), (-2.0, 4.6), (-2.8, 2.2), (-5.2, 1.4), (-3.6, -.4), (-5.0, -2.2), (-2.3, -2.6)], 2.0, lambda r, x, y: cut_in(np.array((.10, .46, .38)) * (1 + .8 * (r > .86) - .5 * (np.abs(r - .80) < .04))[..., None], lambda u, w: stroke(np.sin(7 * np.arctan2(u, w * .8)) * .5, .14), x, y, (.55, .85, .62), .8, (r > .38) & (r < .78))); B.wear(1.); S.ball(19.4, (1.05, 2.2, .9), (.62, .02, .04), 0, 1.8); S.ball(24.8, (.75, 1.5, .7), (.62, .02, .04), 0, 1.4)


def s04(B):      # a narrow sword with a guard like two dark wings
    S = Long(B, (17.9, 10.2), (1.7, 71.2)); B.wear(.85); S.blade(12.5, S.L, point(line(2.1, 1.5), .11), 1.2, steel(41, (.66, .72, .82), (.03, .04, .09), .24, (.93, .98, 1.), .60, 0, .12, .45, right=1., sign=lambda C, t, a, l: cut_in(C, scales, a * 1.9, l, (.40, .58, .84), .9, (np.abs(a) < .24) & (t < .86), size=.95, w=.11)), 'groove'); B.wear(.35); S.rod(.8, 10.4, lambda t: .95 + .10 * np.sin(t * 34), wrapped((.30, .44, .50), 9)); B.wear(.7); S.ball(.5, (1.1, 1.2, 1.), (.26, .42, .48))
    for s in (-1, 1):
        for j, (len_, up) in enumerate(((7.8, 3.4), (6.0, 1.7), (4.2, .2))): t = np.linspace(0, 1, 34); B.tube(S.at(12.2 + .9 * j - up * t ** 1.4 + .8 * np.sin(t * math.pi), s * (.4 + len_ * t), 1.5 - .35 * j), 1.05 * (1 - t) ** .6 + .04, np.array((.09, .22, .27)) * ((1.7 - .25 * j + .6 * t) * (.60 + .65 * (np.sin(22 * t + j) > -.2)))[:, None], 12, .7, ('carried', (0, 0, 1.)))
    S.plate(12.6, [(-1.7, -1.6), (0, -2.4), (1.7, -1.6), (2.0, .6), (0, 3.6), (-2.0, .6)], 2.1, metal((.16, .32, .38), 8)); B.wear(1.); S.ball(12.4, (.85, 1.1, .7), (.80, .74, .30), 0, 1.9)


def s05(B):      # a long thin dark sword without a guard, with a gold collar
    S = Long(B, (18, 5), (3.3, 73)); B.wear(.55); S.blade(11.5, S.L, point(line(1.65, 1.35), .07), 1.0, steel(51, (.30, .29, .31), (.07, .065, .07), .20, (.72, .71, .74), .74, .16, .20, .55, (.16, .11, .09), fold=.20, sign=lambda C, t, a, l: C * (1 + .7 * stroke(a - .50 - .10 * np.sin(1.7 * l) - .05 * np.sin(4.1 * l), .05, .06) + .5 * stroke(a + .52 + .10 * np.sin(1.9 * l), .05, .06))[..., None])); B.wear(.25); S.rod(.6, 9.4, lambda t: 1.05 + .10 * np.sin(t * 40), wrapped((.085, .070, .065), 9)); B.wear(.7); S.ball(.5, (1.15, .8, 1.1), (.24, .23, .24)); S.rod(9.2, 12.6, lambda t: 1.45 + .22 * np.cos(t * TAU * 2), lambda t, th: np.array((.78, .42, .13)) * (1.1 - .7 * (np.abs((t * 5) % 1 - .5) < .14) * (np.abs(t - .5) < .42) - .35 * (np.sin(8 * th + 18 * t) > .6))[..., None])


def s06(B):      # Ô Kim: an olive core, white edges and a guard of two rows of blue violet clouds
    S = Long(B, (20, 2.6), (4.8, 75)); B.wear(.75); S.blade(20, S.L, point(line(2.55, 1.9), .11), 1.3, steel(61, (.26, .31, .09), (.13, .17, .03), .40, (.97, 1., .92), .62, 0, .16, .75, right=1., sign=lambda C, t, a, l: cut_in(C, clouds, a * 2.3, l, (.76, .68, .28), .9, (np.abs(a) < .39) & (t > .07) & (t < .88), size=2.4, w=.12)), 'groove'); B.wear(.3); S.rod(2.4, 15.5, lambda t: 1.05 + .10 * np.sin(t * 44), wrapped((.60, .38, .23), 12)); B.wear(.6); S.ball(1.2, (1.25, 1.6, 1.2), (.24, .34, .20))
    for l, w, n, h in ((22.8, 3.9, 3, 1.5), (18.3, 5.2, 4, 2.1)):
        a = np.linspace(0, TAU, 72, endpoint=False); O = np.stack([w * np.cos(a) * (1 + .10 * np.cos(2 * n * a)), 2.5 * np.sin(a) * (1 + .16 * np.cos(2 * n * a))], -1); S.plate(l, O, h, lambda r, x, y: np.array((.30, .35, .78)) * (1 + .85 * (r > .88) - .55 * (np.abs(r - .82) < .035) + .5 * (np.abs(r - .66) < .04) - .3 * (np.abs(r - .58) < .035))[..., None], 0, 0, .4)
        for s in (-1, 1): ring(S, l + .1, s * w * .52, .95, .30, (.70, .74, .96), h - .1)
    B.wear(1.); S.ball(18.3, (.95, 1.1, .8), (.92, .94, 1.), 0, 2.)


def s21(B):      # a shorter sword, golden above and pale green at the wide slanted tip
    S = Long(B, (17.6, 9), (3.9, 71.4)); top, green = np.array((.52, .42, .10)), np.array((.52, .80, .42)); B.wear(.6)
    def col(t, a, l): C = steel(71, (.7, .7, .7), None, 0, (.92, .92, .78), .82, 0, .22, .62)(t, a, l); C = C * lerp(top, green, ease((t - .45) / .45)[..., None]) * np.where(a < -.1, 1.65, .95)[..., None]; k = ease((noise(C.shape[:2], (40, 9), 75, False) - .28) / .25) * (1 - ease((t - .5) / .3)); C = lerp(C, np.array((.30, .10, .03)), .7 * k[..., None]); return cut_in(C, lattice, a * 2.8, l, (.17, .11, .02), .85, (np.abs(a) < .74) & (t > .05) & (t < .74), size=2.9)
    S.blade(17, S.L, lambda t: (np.interp(t, (0, .6, .86, .95, 1), (2.6, 2.8, 3.4, 2.9, .2)), np.interp(t, (0, .6, .84, 1), (2.6, 2.8, 3.1, .1))), 1.4, col); B.wear(.3); S.rod(3, 14.6, lambda t: 1.15 + .12 * np.sin(t * 40), wrapped((.60, .27, .06), 11)); B.wear(.55); S.plate(1.6, [(-2, -.6), (-1, -1.8), (1, -1.8), (2, -.6), (1.7, 1.4), (-1.7, 1.4)], 1.6, metal((.22, .22, .09), 3)); S.plate(16, [(-3.2, -.5), (-1.4, -1.4), (1.4, -1.4), (3.2, -.5), (2.6, 1.3), (0, 1.9), (-2.6, 1.3)], 1.9, metal((.60, .46, .18), 4)); ring(S, 16, 0, .95, .3, (.25, .15, .06), 1.8)


def s22(B):      # a long dark blade with rust brown marks, one white edge, a small silver guard
    S = Long(B, (19.7, 5), (4.4, 75)); B.wear(.7)
    def col(t, a, l): C = steel(81, (.055, .045, .045), None, 0, (.95, .95, .96), 2., .30, .2, .9, (.34, .12, .04))(t, a, l); C = lerp(C, WHITE, ease((-a - .42) / .12)[..., None]); C = lerp(C, STEEL * .75, ease((a - .74) / .1)[..., None]); return cut_in(C, braid, a * 1.9 - .30, l, (.80, .38, .13), .95, (np.abs(a - .16) < .52) & (t > .05) & (t < .86), size=3.4, w=.14, wide=.72)
    S.blade(14.5, S.L, point(line(2.0, 1.7), .08), 1.2, col); B.wear(.35); S.rod(1.4, 11, lambda t: .95 + .10 * np.sin(t * 36), wrapped((.52, .44, .32), 10)); B.wear(.8); S.ball(1, (1., 1.3, 1.), (.72, .66, .55)); S.plate(13, [(-1.7, -2.6), (0, -3.1), (1.7, -2.6), (2.9, -.6), (2.2, 1.6), (0, 3.4), (-2.2, 1.6), (-2.9, -.6)], 2., lambda r, x, y: np.array((.62, .56, .50)) * (1.1 - .6 * (np.abs(r - .84) < .035) - .45 * ((r > .45) & (r < .78) & (np.sin(12 * np.arctan2(x, y)) > .35)))[..., None]); B.wear(1.); S.ball(13, (.8, 1., .7), (.36, .10, .05), 0, 1.8)


def s23(B):      # Xỉ Khiếp: a very thin blade with red teeth, larger near the tip, and a ring at the guard
    S = Long(B, (17.2, 3.2), (7.6, 75.3)); red = np.array((.78, .06, .07)); B.wear(.7); S.blade(13.5, S.L, point(line(1.45, 1.15), .06), 1.1, lambda t, a, l: np.where((a < -.12)[..., None], WHITE * np.array((1., .93, .93)), np.where((np.sin(l * 1.9 + 2.5 * a + .8 * np.sin(l * .7)) > .1)[..., None], BLACK * 1.5, red * (.55 + .4 * (np.sin(l * 9 + 6 * a) > 0))[..., None])) * np.ones((len(t), a.shape[1], 1)))
    g = np.random.default_rng(6)
    for i, l in enumerate(np.linspace(18, S.L - 4, 17)):      # single teeth, uneven, larger in the lower third
        k = (1 + 1.1 * ease((l - 42) / 12)) * g.uniform(.65, 1.15); s = -1 if i % 2 else 1; t = np.linspace(0, 1, 14); q = l + g.uniform(-.8, .8); B.tube(S.at(q - 1.3 * k * t ** 1.6, s * (.6 + 1.25 * k * t), .5), 1.05 * k ** .5 * (1 - t) ** .8 + .03, red * (1.1 + .3 * t)[:, None], 12, .7, ('carried', (0, 0, 1.)))
    B.wear(.35); S.rod(1, 10, lambda t: .85 + .13 * np.sin(t * 50), wrapped((.50, .62, .66), 11)); B.wear(.85); S.ball(.6, (.85, 1.2, .9), (.72, .84, .88)); S.plate(12, [(-1.5, -2.4), (0, -3), (1.5, -2.4), (3.6, -1.6), (2.2, .2), (3.2, 2), (1.2, 2.6), (0, 4.2), (-1.2, 2.6), (-3.2, 1.4), (-2.2, 0), (-3.6, -2)], 1.8, lambda r, x, y: np.array((.55, .66, .70)) * (1.15 - .6 * (np.abs(r - .84) < .04) - .5 * ((r > .42) & (r < .78) & (np.sin(9 * np.arctan2(x, y)) > .3)))[..., None]); ring(S, 13.4, 3.4, 1.35, .36, (.80, .84, .86), .6); B.wear(1.); S.ball(12, (.8, 1.2, .7), red, 0, 1.6)


def s24(B):      # Huyền Thiết: broad black iron with a silver left edge, a gold guard with a dark stone
    S = Long(B, (17.4, 4), (5.5, 74.2)); B.wear(.6)
    def col(t, a, l):
        n = (len(t), a.shape[1]); C = np.ones((*n, 1)) * np.array((.012, .012, .016)) * (1 + .8 * noise(n, (50, 6), 91, False))[..., None]; C = lerp(C, np.array((.88, .90, .93)), ease((-a - .60) / .1)[..., None]); C = lerp(C, np.array((.44, .47, .52)), ease((a - .74) / .1)[..., None]); C = paint(C, (np.abs(np.abs(a) - .36) < .035) & (t < .86), np.array((.11, .115, .14)))
        C = cut_in(C, clouds, a * 3.2, l, (.88, .70, .28), .95, (np.abs(a) < .34) & (t > .07) & (t < .80), size=2.7, w=.14); return lerp(C, np.array((.86, .70, .26)), .85 * ease((t - .90) / .05)[..., None])
    S.blade(19, S.L, point(line(3.5, 2.7), .13), 1.5, col, 'flat'); B.wear(.7); B.wear(.35); S.rod(2.2, 13.8, lambda t: 1.18 + .14 * np.sin(math.pi * t), lambda t, th: lerp(np.array((.060, .052, .055)) * (1 + .5 * noise((len(t), th.shape[1]), (30, 8), 93) + .5 * np.sin(t * 7 * TAU + th))[..., None], np.array((.62, .64, .67)), stroke(((t * 7 + th / TAU) % 1 - .5) * 1.7, .13)[..., None])); B.wear(.85)      # dark leather with a silver wire that winds around it
    for l, h in ((2.0, 1.25), (8.0, 1.36), (13.4, 1.45)): S.rod(l - .55, l + .55, lambda t, h=h: h + .18 * np.sin(math.pi * t), lambda t, th: np.array((.60, .62, .64)) * (1.05 - .55 * (np.abs(t - .5) < .12))[..., None] * np.ones((*np.broadcast_shapes(t.shape, th.shape), 1)))
    ring(S, .8, 0, 1.0, .36, (.60, .62, .62)); a = np.linspace(0, TAU, 60, endpoint=False); S.plate(17.6, np.stack([4.3 * np.cos(a) * (1 + .07 * np.cos(8 * a)), 4.0 * np.sin(a) * (1 + .07 * np.cos(8 * a))], -1), 2.0, lambda r, x, y: np.array((.66, .54, .28)) * (1.15 - .65 * (np.abs(r - .86) < .035) - .5 * ((r > .60) & (r < .80) & (np.sin(16 * np.arctan2(x, y)) > .25)))[..., None], 0, 0, .35); ring(S, 17.6, 0, 2.2, .42, (.86, .76, .46), 1.9); B.wear(1.); S.ball(17.6, (1.7, 1.7, 1.2), (.05, .04, .12), 0, 1.7); S.plate(22, [(-3.4, -1), (3.4, -1), (3.6, .8), (0, 1.8), (-3.6, .8)], 2., metal((.60, .48, .24), 6))


render({'jian-01': s01, 'jian-02': s02, 'jian-03': s03, 'jian-04': s04, 'jian-05': s05, 'jian-06': s06, 'jian-21': s21, 'jian-22': s22, 'jian-23': s23, 'jian-24': s24}, tone=(1.16, 1.16, 1.16), gamma=1.25)
