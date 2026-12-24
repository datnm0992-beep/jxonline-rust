"""The nine sabres (刀, obj-blade*.spr) as pictures for the bag, the stash and the shops, with three pixels for one of the original. No pixel of the original art is used.
The original gives only the look to keep: the curve, the length, the outline and the colours of each sabre.
  tools/art/art item v1 dao-01 dao-03 ...    draws and packs them"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from item3d import *

IRON, SILVER, BRONZE, JADE, RED = map(np.array, ((.13, .12, .13), (.66, .68, .71), (.42, .20, .11), (.30, .62, .16), (.55, .035, .03)))
widths = lambda *k: (lambda t: np.interp(t, [q[0] for q in k], [q[1] for q in k]))      # (place from 0 to 1, half width)
sides = lambda left, right: (lambda t: (left(t), right(t)))
oval = lambda a, b, n=48, wave=0., k=8: np.stack([a * np.cos(q := np.linspace(0, TAU, n, endpoint=False)) * (1 + wave * np.cos(k * q)), b * np.sin(q) * (1 + wave * np.cos(k * q))], -1)
rim = lambda col, at=.84: (lambda r, x, y: np.asarray(col) * (1.1 + .45 * (r > at + .04) - .6 * (np.abs(r - at) < .035))[..., None])
bands = lambda col, n, dark=.55: (lambda t, th: np.asarray(col) * (1.1 - dark * (np.abs((t * n) % 1 - .5) < .13))[..., None] * np.ones((*np.broadcast_shapes(t.shape, th.shape), 1)))


def cord(B, points, r, col, seed=1):
    """A thin twisted cord through points (x, y)."""
    S = Bent(B, *points); B.wear(.15); S.rod(0, S.L, lambda t: r * (1 + .12 * np.sin(t * S.L * 5)), lambda t, th: np.asarray(col) * (.75 + .5 * (np.sin(t * S.L * 5 + 2 * th) > 0))[..., None], 200, 12, 1., 1.6); return S


def tassel(B, x, y, dx, dy, col, seed, n=16, width=.9):
    """A short tuft of threads."""
    g = np.random.default_rng(seed); u = np.linspace(0, 1, 14); B.wear(.15)
    for i in range(n): q = g.uniform(-1, 1, 3); B.tube(np.stack([x + dx * u + width * q[0] * u ** .6, y + dy * u + .4 * q[1] * u, 1.5 + .4 * q[2] * u], -1), .26 * (1 - .6 * u), np.asarray(col) * (.7 + .6 * g.random()), 6, 1., ('carried', (0, 0, 1.)))


def d01(B):      # a short dark sabre: iron ring, dark pink grip, a wide iron guard in two steps
    S = Bent(B, (17.0, 17.2), (12.3, 29.5), (8.2, 39.2), (4.8, 44.8), (.5, 48.2)); B.wear(.7); S.blade(0, S.L, widths((0, 2.9), (.55, 3.2), (.80, 2.7), (.93, 1.5), (1, .05)), .75, sabre(11, (.035, .05, .055), (.02, .028, .03), line=.18, tip=.84, sign=lambda C, t, a, l: cut_in(C, meander, (a + .38) * 2.9, l, (.20, .27, .27), .8, (a < .02) & (a > -.80) & (t > .10) & (t < .66), size=2.0, w=.13)), 'sabre')
    G = Long(B, (21.3, 6), (17.4, 16)); B.wear(.3); G.rod(0, 10, lambda t: 1.25 + .12 * np.sin(math.pi * t), wrapped((.46, .10, .17), 8)); B.wear(.6); ring(G, -1.6, 0, 1.75, .48, IRON * 2.4); ring(G, .2, 0, .95, .35, IRON * 2)
    for l, w, h in ((9.6, 3.6, 2.0), (11.6, 6.6, 1.7)): G.plate(l, [(-w, -.3), (-w * .6, -1.0), (0, -1.3), (w * .6, -1.0), (w, -.3), (w, .7), (w * .6, 1.1), (0, 1.3), (-w * .6, 1.1), (-w, .7)], h, rim((.24, .20, .20)))
    for a in (-5.2, 5.2): G.ball(11.7, (.5, .5, .45), (.52, .50, .50), a, 1.5)


def d03(B):      # a small sabre: silver end, bent golden grip, a cup guard of pale gold, a violet back
    S = Bent(B, (12.0, 17.8), (7.9, 30), (5.2, 38.5), (2.7, 46.6)); B.wear(.7); S.blade(0, S.L, sides(widths((0, 2.7), (.5, 3.5), (.80, 2.9), (1, .05)), widths((0, 2.6), (.5, 3.4), (.80, 2.8), (.94, 1.2), (1, .05))), .75, sabre(21, (.36, .33, .52), (.17, .13, .27), line=.04, sign=lambda C, t, a, l: cut_in(C, clouds, (a + .5) * 2.6, l, (.62, .56, .80), .75, (a < -.06) & (t > .10) & (t < .72), size=2.8, w=.13)), 'sabre')
    G = Bent(B, (21.2, 5.4), (18.6, 7.4), (15.6, 10.6), (13.4, 14.8)); B.wear(.55); G.rod(0, G.L, lambda t: .95 + .35 * t, wrapped((.72, .47, .13), 8, (.20, .10, .03))); B.wear(.9); G.ball(-.4, (1.35, 1.35, 1.2), SILVER * 1.1); ring(G, 1.3, 0, .75, .32, GOLD)
    H = Long(B, (14.3, 13.2), (12.2, 21)); B.wear(.55); H.plate(4.2, oval(4.6, 2.7, wave=.04, k=6), 1.9, rim((.80, .62, .34)), bevel=.35); H.plate(3.6, oval(2.4, 1.3), .8, lambda r, x, y: np.array((.30, .23, .10)) * (1 + .3 * (r > .8))[..., None], 0, 1.8); B.wear(.8); H.rod(2.6, 4.4, lambda t: 1.25 - .15 * t, bands(GOLD, 2), lift=2.)


def d12(B):      # plain steel with a golden back line, a flower guard with a green stone between open gold filigree, a large ring
    S = Bent(B, (15.4, 24.5), (11.6, 34), (9.4, 45), (7.7, 55), (5.6, 62.5), (1.3, 70.7)); B.wear(.35); gold = np.array((.74, .48, .13))
    def body(C, t, a, l): C = C * (1 - .50 * np.exp(-((a + .28) / .20) ** 2) * (t < .84))[..., None]; C = lerp(C, np.array((.50, .46, .33)) * np.ones_like(C), .75 * ease((t - .55) / .35)[..., None]); C = cut_in(C, clouds, (a + .28) * 3.7, l, (.40, .37, .29), .55, (np.abs(a + .28) < .26) & (t > .08) & (t < .60), size=3.0, w=.11); C = paint(C, np.abs(a + .62) < .05, np.array((.10, .06, .02))); return lerp(C, gold * (1.35 - .5 * t)[..., None] * np.ones_like(C), (ease((-a - .66) / .06) * (t < .90))[..., None])
    S.blade(0, S.L, widths((0, 3.0), (.22, 3.3), (.45, 3.9), (.66, 4.2), (.82, 3.3), (.94, 1.4), (1, .05)), .85, sabre(31, (.27, .27, .26), None, line=.34, sign=body, soft=.34, tip=.93, wave=.0, fold=.03), 'sabre', 900)
    G = Long(B, (19.9, 7.4), (16.3, 21)); B.wear(.3); G.rod(0, 13.0, lambda t: 1.2 + .15 * np.sin(math.pi * t), wrapped((.12, .14, .30), 9, (.45, .33, .12))); B.wear(.75); ring(G, -2.5, 0, 2.5, .60, gold); ring(G, .1, 0, 1.0, .42, SILVER * .8); G.rod(9.4, 13.2, lambda t: 1.35 + .75 * t, bands(gold * .8, 4))
    def curl(x, y, r, turn, start, rounds=1.35, thick=.50): q = np.linspace(0, 1, 90); w = start + turn * TAU * rounds * q; k = r * (1 - .62 * q); B.tube(np.stack([x + k * np.cos(w), y + k * np.sin(w), 1.3 + 0 * q], -1), thick * (1 - .45 * q), gold[None] * (1.2 - .25 * q)[:, None], 10, .9, ('carried', (0, 0, 1.)))
    B.wear(.6)
    for x, y, r, turn, start in ((9.3, 21.6, 2.2, -1, .4), (8.2, 24.3, 1.75, 1, -.8), (19.6, 21.3, 2.0, 1, 2.6), (21.4, 24.6, 1.8, 1, -1.6), (20.9, 28.7, 1.9, -1, -1.2)): curl(x, y, r, turn, start)
    for P in (((14.5, 21.0), (12.2, 19.4), (9.4, 19.4)), ((14.3, 24.0), (12.0, 25.8), (8.6, 26.0)), ((17.0, 21.6), (19.0, 19.6), (21.4, 20.4), (22.8, 24.0), (22.5, 28.2))): R = Bent(B, *P); R.rod(0, R.L, lambda t: .58 - .16 * t, lambda t, th: gold * np.ones((*np.broadcast_shapes(t.shape, th.shape), 1)), 60, 12, .9, 1.2)
    C = Long(B, (16.4, 18), (15.0, 28)); B.wear(.8); C.plate(4.9, [(1.5, -2.6), (3.6, -3.0), (5.0, -1.2), (4.8, 1.2), (3.2, 2.8), (1.5, 2.4)], 1.5, lambda r, x, y: np.array((.38, .47, .60)) * (1.1 + .5 * (r > .86) - .4 * (np.sin(4 * y + 2 * x) > .5))[..., None], 0, 0, .4)
    B.wear(.6); C.plate(4.9, oval(3.1, 3.4, 80, .12, 8), 2.2, lambda r, x, y: np.array((.76, .27, .03)) * (1.15 - .55 * (np.abs(r - .62) < .04) - .35 * (np.sin(8 * np.arctan2(x, y)) > .75) * (r > .6))[..., None], bevel=.45); B.wear(1.); C.ball(4.9, (1.2, 1.2, 1.), (.06, .60, .42), 0, 2.0)


def d13(B):      # a crescent tip, a blade carved with a cloud dragon in old gold over green, a sky blue edge, an orange collar
    S = Bent(B, (15.2, 27), (13.6, 40), (11.2, 52), (8.0, 61), (.7, 67.3)); sky = np.array((.42, .74, .90)); B.wear(.65)
    def carve_(C, t, a, l): C = cut_in(C, clouds, (a + .30) * 3.2, l, (.72, .66, .36), .95, (a < .28) & (t > .05) & (t < .62), size=4.4, w=.24); d = np.hypot((a + .30) * 4.2, l - 30.5); curl = stroke(((d / 1.25 - np.arctan2(l - 30.5, (a + .30) * 4.2) / TAU) % 1 - .5) * 1.25, .26) * (d < 3.5); return lerp(C, np.array((.80, .74, .44)) * np.ones_like(C), .95 * curl[..., None])
    S.blade(0, S.L, sides(widths((0, 2.8), (.35, 3.0), (.55, 3.4), (.70, 4.6), (.84, 2.7), (1, .05)), widths((0, 2.9), (.40, 2.9), (.70, 3.8), (.86, 2.2), (1, .05))), .95, sabre(41, (.10, .22, .16), (.09, .16, .10), sky, .42, carve_, wave=.05), 'sabre')
    G = Long(B, (20.6, 8), (16.6, 21)); B.wear(.35); G.rod(0, 12, lambda t: 1.15 + .12 * np.sin(math.pi * t), wrapped((.10, .36, .55), 9, (.03, .10, .17))); B.wear(.6); green = np.array((.20, .50, .30))
    G.plate(-.9, [(-1.0, 2.0), (-1.7, 1.2), (-2.7, .7), (-2.9, -.5), (-2.0, -1.4), (-1.0, -1.2), (-.5, -2.1), (.7, -2.4), (1.6, -1.6), (2.6, -1.6), (3.1, -.4), (2.5, .7), (1.5, .9), (1.0, 2.0)], 1.5, lambda r, x, y: green * (1.15 + .6 * (r > .88) - .6 * (np.abs(r - .80) < .05) + .35 * (np.abs(r - .45) < .08))[..., None], 0, 0, .5)      # one flat cloud, no balls
    C = Long(B, (17.0, 18), (15.0, 29)); fire = np.array((.78, .27, .04)); B.wear(.55); C.rod(1.2, 8.2, lambda t: 2.3 + .3 * np.cos(t * TAU * 2), bands(fire, 5, .45))
    for l, w in ((2.2, 3.2), (8.6, 4.4)): C.plate(l, [(-w, -.6), (-w * .5, -1.2), (0, -.8), (w * .5, -1.2), (w, -.6), (w * .8, .9), (0, 1.5), (-w * .8, .9)], 2.6, rim((.85, .45, .08)))
    B.wear(1.); C.ball(5.2, (.9, 1.1, .8), (.86, .74, .30), 0, 2.4)


def d14(B):      # a broad heavy sabre: golden studs along the black back, a red burn low on the blade, a hook at the edge
    S = Long(B, (16.8, 21), (6.9, 71.6)); B.wear(.65)
    def body(C, t, a, l): n = C.shape[:2]; C = cut_in(C, clouds, (a + .28) * 4.2, l, (.34, .27, .22), .9, (a < .20) & (a > -.72) & (t > .08) & (t < .58), size=4.0, w=.20); k = np.exp(-((l - 31) / 4.0) ** 2 - ((a + .50) / .30) ** 2) * (.75 + .9 * noise(n, (50, 14), 55, False)); C = lerp(C, np.array((.80, .16, .05)), np.clip(k, 0, 1)[..., None]); return lerp(C, np.array((.42, .33, .31)), ease((t - .66) / .12 - .25 * a)[..., None])
    left = widths((0, 2.9), (.30, 4.3), (.60, 5.9), (.685, 7.2), (.70, 7.3), (.80, 5.0), (.90, 2.9), (1, .05)); right = widths((0, 2.0), (.08, 2.2), (.10, 3.9), (.50, 4.0), (.74, 4.2), (.77, 5.4), (.80, 3.9), (1, .05)); S.blade(0, S.L, sides(left, right), .95, sabre(51, (.075, .055, .05), (.035, .028, .028), line=.30, sign=body), 'sabre', 900)
    B.wear(.8)
    for l in np.arange(2.5, 33, 2.75): t = l / S.L; S.plate(l, [(-.62, 0), (0, -.62), (.62, 0), (0, .62)], .75, lambda r, x, y: np.array((.86, .68, .14)) * (1.1 - .3 * r + 0 * x)[..., None], -float(left(t)) + .35, .5)      # square studs
    G = Long(B, (20.4, 5.4), (17.3, 18)); B.wear(.3); G.rod(0, 11.6, lambda t: 1.25 + .12 * np.sin(math.pi * t), wrapped((.40, .20, .12), 9)); B.wear(.75); ring(G, -1.9, 0, 1.9, .52, (.82, .64, .14)); G.rod(-.4, .7, lambda t: 1.4 + 0 * t, bands(SILVER, 1)); G.rod(10.8, 16.2, lambda t: 1.75 + .5 * t + .15 * np.cos(t * TAU * 3), bands((.62, .49, .15), 4))


def d21(B):      # a long smooth handle in brown and pink, a bronze disc, a plain sabre of smooth grey steel with a soft bright edge
    S = Bent(B, (16.8, 43.5), (16.4, 57), (15.0, 70), (12.6, 80), (8.4, 88.5), (.3, 95.6)); B.wear(.35)
    def body(C, t, a, l): keep = (1 - ease((t - .74) / .14)); C = C * (1 - (.55 * np.exp(-((a + .46) / .075) ** 2) + .50 * np.exp(-((a + .10) / .10) ** 2)) * keep)[..., None] * (1 + .35 * np.exp(-((a + .30) / .09) ** 2))[..., None]; return lerp(C, np.array((.66, .66, .67)) * np.ones_like(C), .8 * np.exp(-((a + .84) / .10) ** 2)[..., None])
    S.blade(0, S.L, widths((0, 3.6), (.30, 3.9), (.62, 4.1), (.78, 3.6), (.91, 1.9), (1, .05)), 1.0, sabre(61, (.28, .28, .29), None, line=.40, sign=body, soft=.50, wave=.0, tip=.93, fold=.03), 'sabre', 900)
    G = Long(B, (19.8, 5), (17.0, 42)); pink, brown = np.array((.60, .31, .26)), np.array((.24, .17, .10)); wood = lambda col, k: (lambda t, th: np.asarray(col) * (1 + .28 * noise((len(t), th.shape[1]), (5, 14), k) + .10 * np.sin(38 * t + np.sin(th)))[..., None]); B.wear(.5)
    for a, b, r, col in ((3, 7, 1.45, pink), (7, 14.5, 1.05, brown), (14.5, 19.5, 1.25, pink), (20.5, 27, 1.30, pink * 1.15), (27.5, 34.5, 1.15, brown * 1.2)): G.rod(a, b, lambda t, r=r: r + .12 * np.sin(math.pi * t), wood(col, int(a) + 3))
    B.wear(.9); G.rod(.4, 3.2, lambda t: 1.55 * np.clip(np.sin(math.pi * np.clip(t * .7 + .08, 0, 1)), .1, 1) ** .4, bands(SILVER * 1.1, 1, .3))
    for l, r in ((7, 1.55), (14.6, 1.35), (20, 1.6), (27.2, 1.55), (34.4, 1.5)): G.rod(l - .55, l + .55, lambda t, r=r: r + .14 * np.sin(math.pi * t), bands((.72, .62, .54), 1, .3))
    B.wear(.6); disc = np.array((.62, .29, .23)); G.plate(37.4, oval(4.1, 2.5), 2.3, lambda r, x, y: disc * (1.0 + .5 * (r > .90) - .5 * (np.abs(r - .84) < .03) - .22 * ((r < .78) & (r > .42) & (np.sin(9 * np.arctan2(x, y) + 5 * r) > .2)))[..., None], bevel=.5); G.plate(36.9, oval(1.5, .9), .8, lambda r, x, y: np.array((.85, .72, .60)) * (1.1 - .3 * r)[..., None] * np.ones((*x.shape, 1)), 0, 2.1, .6); G.rod(34.6, 36.4, lambda t: 1.5 + .9 * t, bands(disc, 1))


def d22(B):      # Yển Nguyệt: a pale shaft with a ring and a red cord, flowing bronze that holds a jade plate, a large black moon blade with a sharp hook
    S = Bent(B, (14.5, 34), (14.4, 50), (14.1, 66), (13.4, 78), (10.6, 88.5), (3.0, 99)); B.wear(.35); L = S.L; q = lambda l: l / L; hook = 35.2
    left = widths((0, 2.8), (q(20), 3.3), (q(33), 3.7), (q(37), 4.3), (q(42), 5.0), (q(51), 5.2), (q(60), 3.7), (1, .05)); right = widths((0, 3.2), (q(20), 3.6), (q(27), 3.5), (q(32), 3.0), (q(35), 3.1), (q(36.4), 4.3), (q(38), 6.4), (q(40), 7.0), (q(46), 6.7), (q(54), 5.6), (q(62), 3.0), (1, .05))
    def col(t, a, l):      # w: the distance from the middle, e: the distance from the edge, both in pixels
        n = (len(t), a.shape[1]); R, L_ = right(t), left(t); w = np.where(a < 0, L_, R) * a; er, el = R - w, w + L_; one = np.ones((*n, 1)); moon = ease((l - 35) / 3)
        C = np.array((.014, .017, .024)) * (1 + .6 * noise(n, (50, 6), 71, False) + .25 * np.sin(5 * l + 2 * w))[..., None]; C = lerp(C, np.array((.025, .055, .075)) * one, (.7 * np.exp(-((w - .4) / 2.2) ** 2) * moon)[..., None])
        inner = (er > 3.1) & (el > 1.7); C = cut_in(C, clouds, w - .4, l, (.62, .78, .82), .95, (np.abs(w - .4) < 2.3) & inner & (l > 39.5) & (l < 60), size=4.6, w=.17); C = lerp(C, np.array((.80, .62, .24)) * one, (stroke(er - 3.05, .10) * moon * (l < 63))[..., None]); C = lerp(C, np.array((.80, .62, .24)) * one, (stroke(el - 1.55, .09) * moon * (l < 63))[..., None])
        neck = ease((l - 25) / 5); cyan, white = np.array((.30, .66, .72)), np.array((.97, 1., 1.)); k = np.where(l < 36, 1.2, 2.75); g = np.clip((k - er) / k, 0, 1)[..., None]; bevel = lerp(lerp(cyan * .75, np.array((.62, .80, .86)), np.clip(g * 2.2, 0, 1)), white, ease((g - .38) / .22)); C = lerp(C, bevel * (1 + .05 * noise(n, (120, 5), 78, False))[..., None], (neck * ease((k - er) / .15))[..., None])      # a real bevel: dark cyan, pale steel, then the white edge
        C = lerp(C, np.array((.40, .52, .56)) * one, (moon * ease((1.25 - el) / .15))[..., None]); C = lerp(C, np.array((.88, .92, .93)) * one, (moon * ease((.55 - el) / .20))[..., None]); C = lerp(C, np.array((.40, .15, .06)) * (.55 + .75 * np.exp(-((el - .65) / .32) ** 2) + .25 * np.sin(4.2 * l + 2 * el))[..., None], ((1 - moon) * ease((1.35 - el) / .15))[..., None]); C = lerp(C, np.array((.80, .62, .24)) * one, ((1 - moon) * stroke(el - 1.55, .09))[..., None]); return lerp(C, white * one, ease((t - .915) / .05)[..., None])
    S.blade(0, L, sides(left, right), .7, col, 'sabre', 1500, 161)
    H = Bent(B, (16.2, 82.0), (18.3, 75.6), (20.2, 71.6), (23.0, 66.8)); H.blade(0, H.L, widths((0, 2.8), (.40, 2.9), (.62, 2.1), (.80, 1.1), (1, .04)), .3, lambda t, a, l: np.array((.97, 1., 1.)) * (1 - .20 * stroke(a + .1, .10))[..., None] * np.ones((len(t), 1, 1)), 'flat', 300, 81, -.45)      # the hook grows out from under the blade
    B.wear(.85); S.plate(22.0, [(-1.4, -4.2), (0, -4.8), (1.4, -4.2), (1.4, 4.2), (0, 4.8), (-1.4, 4.2)], 1.1, lambda r, x, y: cut_in(np.array((.42, .66, .13)) * (1.1 + .5 * (r > .88) - .5 * (np.abs(r - .82) < .04))[..., None], braid, x, y + 40, (.17, .32, .05), .8, r < .74, size=2.8, w=.12, wide=.5), 0, 1.0, .3)
    G = Long(B, (17.0, 6.5), (14.5, 33)); B.wear(.55); G.rod(2.4, 27.5, lambda t: 1.0 + .05 * np.sin(t * 40), lambda t, th: np.array((.74, .70, .63)) * (1 + .20 * noise((len(t), th.shape[1]), (18, 6), 74) - .45 * (np.abs((t * 9) % 1 - .5) < .05))[..., None]); B.wear(.7); ring(G, -.8, 0, 2.9, .75, (.62, .36, .29))
    for l in (2.9, 24.8): G.rod(l - 1.0, l + 1.0, lambda t: 1.35 + .2 * np.sin(math.pi * t), bands((.60, .50, .26), 2))
    red = np.array((.62, .10, .09)); cord(B, ((18.6, 3.4), (20.6, 9), (21.8, 16), (19.0, 21.5), (13, 23.4), (8.6, 24.2), (5.4, 26.6)), .42, red); cord(B, ((15.0, 23.0), (12.6, 24.6), (11, 25.4)), .34, red); tassel(B, 5.2, 26.2, -1.6, 4.8, (.55, .74, .16), 3); tassel(B, 11.8, 24.6, -2.0, 3.8, (.55, .74, .16), 4)
    B.wear(.55); tone = dict(col=(.56, .25, .13), dark=(.055, .018, .010), light=(1., .66, .46))      # the bronze: two leaves that hold the blade, and a collar of cloud scrolls above them
    leaf = lambda x, y, k: np.maximum(ridge(x, y, ((0, -k), (.25, -k * .3), (0, k * .5), (-.1, k)), .42, .55), np.maximum(ridge(x, y, ((-.9, -k * .8), (-1.0, -k * .2), (-.3, k * .6)), .36, .4), ridge(x, y, ((.9, -k * .8), (1.0, -k * .2), (.3, k * .6)), .36, .4)))
    for l, a, k, w in ((12.0, 3.3, 7.2, 1.7), (10.6, -3.1, 5.6, 1.6)): S.carve(l, [(-w * .8, -k), (w * .8, -k), (w, -k * .3), (w * .75, k * .4), (.15, k * 1.12), (-.15, k * 1.12), (-w * .75, k * .4), (-w, -k * .3)], .9, lambda x, y, k=k: leaf(x, y, k), a=a, lift=.5, **tone)
    def scroll(x, y):
        z = ridge(x, y, [(0, 4.9), (.5, 2.6), (1.2, .8)] + list(volute(2.75, -1.5, 1.75, 2.2, 1.35)), .62, 1., .75, 70); z = np.maximum(z, ridge(x, y, ((.35, -5.0), (1.6, -4.7), (3.6, -4.6), (4.9, -3.0), (5.0, -.8), (4.0, 1.2), (2.4, 2.4), (1.5, 4.2)), .50, .85, .5)); z = np.maximum(z, ridge(x, y, ((.1, -3.9), (.75, -2.4), (.6, -.8), (0, .4)), .42, .75, .5))
        return np.maximum(z, ridge(x, y, ((3.9, 2.5), (3.4, 3.9), (2.3, 5.0)), .45, .7, .4))
    S.carve(4.6, [(0, -5.6), (2.6, -5.5), (4.9, -4.9), (5.8, -2.6), (5.6, -.2), (4.8, 1.8), (4.2, 3.6), (2.6, 5.2), (1.0, 5.4), (0, 6.6), (-1.0, 5.4), (-2.6, 5.2), (-4.2, 3.6), (-4.8, 1.8), (-5.6, -.2), (-5.8, -2.6), (-4.9, -4.9), (-2.6, -5.5)], 1.4, lambda x, y: scroll(np.abs(x), y), a=.1, lift=.8, **tone)


def lion(B, S, l, lift=.7):
    """The carved head of a lion as a collar: mane, brows, eyes, broad nose, lips and fangs. It bites the blade."""
    locks = (((.7, -3.6), (.7, -5.6), (1.9, -7.2)), ((2.0, -3.9), (2.5, -6.2), (4.4, -7.3)), ((3.5, -3.6), (4.8, -5.3), (6.9, -5.9)), ((4.9, -2.7), (6.3, -3.5), (7.8, -3.2)), ((5.7, -1.0), (6.9, -1.4), (7.9, -.3)), ((5.8, .9), (6.9, .9), (7.6, 2.3)), ((5.6, 2.6), (6.6, 3.1), (6.7, 4.9)))
    def face(x, y):
        x = np.abs(x); z = .9 * np.exp(-((x / 4.2) ** 2 + ((y - .6) / 4.2) ** 2)); top = lambda *q, **k: np.maximum(z, .45 + ridge(x, y, *q, **k))
        for P in locks: z = np.maximum(z, ridge(x, y, P, .92, .95, .35)); z = z - .30 * ridge(x, y, P, .16, 1., .6)      # each lock has a parting
        z = z - 1.1 * ridge(x, y, ((1.3, .7), (2.7, -.1), (4.3, .1)), .95, 1., .7)
        z = top(((.75, .5), (1.7, -.9), (3.4, -1.7), (5.2, -1.1), (6.0, -2.2)), .72, 1.25, .35); z = top(((0, -1.0), (0, .6), (0, 1.9)), .72, .85, 1.3); z = top(((0, 2.2), (.8, 2.1), (1.5, 2.6)), .72, 1.25, .7)
        z = top(((.35, 3.6), (1.7, 3.3), (3.2, 3.9), (4.0, 5.3), (3.5, 6.6)), .98, 1.15, .55); z = top(((2.1, 1.7), (3.6, 1.9), (4.9, 3.2), (5.1, 5.0)), .50, .75, .5); return z - .9 * ridge(x, y, ((.75, 2.75), (1.05, 2.85)), .34, 1., .9)
    def paint_(C, x, y, z):
        x = np.abs(x); u, v = (x - 2.75) * .96 + (y - .15) * -.26, (y - .15) * .96 + (x - 2.75) * .26; e = np.hypot(u / 1.15, v / .58); C = paint(C, e < 1.35, np.array((.03, .012, .005))); C = lerp(C, np.array((1., .74, .16)) * (1.1 - .45 * e)[..., None], ease((1 - e) / .2)[..., None]); return paint(C, np.abs(u + .1) < .20 * (e < .85), np.array((.02, .01, .0)))
    half_ = [(1.4, -7.7), (3.2, -7.6), (4.7, -7.9), (6.0, -6.6), (7.5, -6.4), (7.5, -4.6), (8.5, -3.2), (7.7, -1.9), (8.5, -.2), (7.5, .9), (8.2, 2.5), (7.1, 3.6), (7.0, 5.6), (5.4, 6.0), (4.6, 7.5), (2.9, 7.4), (1.7, 5.4), (.6, 4.8)]; B.wear(.5)
    S.carve(l, half_ + [(-x, y) for x, y in half_[::-1]], 1.5, face, (.62, .26, .085), (.060, .016, .006), (1., .66, .30), lift=lift, bevel=.22, paint=paint_, deep=1.9); u = np.linspace(0, 1, 30); B.wear(.8); ivory = np.array((.92, .90, .82))
    for s in (-1, 1):      # a large and a small fang on each side
        for a, y, long, r, out in ((5.7, 4.6, 6.6, 1.15, .75), (2.3, 5.8, 2.6, .62, .1)): B.tube(S.at(l + y + long * u, s * (a + out * np.sin(u * 3.0) - .35 * u), 1.5 + .4 * lift), r * (1 - u) ** .65 + .04, ivory[None] * (.55 + .5 * ease(u / .35))[:, None], 14, .9, ('carried', (0, 0, 1.)))


def d23(B):      # Thanh Long: a silver shaft with orange grips, a carved lion with fangs and a green stone, silver panels, a green blade with jade clouds and silver hooks on its back
    S = Bent(B, (13.6, 52), (13.4, 65), (12.2, 77.5), (9.3, 88), (1.0, 98)); B.wear(.4); L = S.L
    left = widths((0, 3.1), (.35, 3.2), (.40, 4.7), (.60, 5.2), (.78, 4.3), (.90, 2.1), (1, .05)); right = widths((0, 3.1), (.30, 3.4), (.50, 4.2), (.70, 4.5), (.84, 3.1), (.94, 1.3), (1, .05)); u = np.linspace(0, 1, 60)
    def col(t, a, l):
        n = (len(t), a.shape[1]); R, L_ = right(t), left(t); w = np.where(a < 0, L_, R) * a; er, el = R - w, w + L_; one = np.ones((*n, 1)); body = ease((l - 18.2) / .4); silver = np.array((.66, .73, .74))
        C = lerp(np.array((.004, .075, .060)), np.array((.02, .46, .33)), (np.clip((w + 4.2) / 6.6, 0, 1) ** 1.5)[..., None]) * (1 + .22 * noise(n, (46, 6), 82, False) + .10 * np.sin(3.4 * l + 1.6 * w))[..., None]      # green steel, brighter near the edge
        inner = (er > 3.0) & (el > 1.5) & (l > 19.6)
        for q in (-2.9, -2.45, .55, 1.0): C = lerp(C, np.array((.10, .62, .48)) * one, (.55 * stroke(w - q - .35 * np.sin(l * .45), .07) * inner * np.clip((44 - l) / 6, 0, 1))[..., None])      # thin lines of wind
        C = cut_in(C, clouds, w + 1.0, l + .6, (.74, .96, .82), .95, (np.abs(w + 1.0) < 2.5) & inner & (l < 43.5), size=5.0, w=.21); C = lerp(C, np.array((.86, .68, .28)) * one, (stroke(el - 1.25, .09) * body * (t < .93))[..., None]); C = lerp(C, np.array((.86, .68, .28)) * one, (stroke(er - 2.85, .09) * body * (t < .93))[..., None])
        top = np.array((.018, .075, .075)) * one; panel = ((l > 3) & (l % 5.0 > .9)); plate_ = silver * (.80 + .35 * noise(n, (60, 6), 84, False) - .05 * np.abs(w))[..., None]; plate_ = cut_in(plate_, clouds, w + .5, l, (.03, .12, .12), .92, np.abs(w + .5) < 1.9, size=5.0, w=.20); top = lerp(top, plate_, (panel & (el > .85) & (er > 2.0))[..., None] * 1.); top = lerp(top, np.array((.80, .62, .26)) * one, stroke(l % 5.0 - .45, .16)[..., None] * (l > 3)[..., None]); C = lerp(top, C, body[..., None]); C = lerp(C, np.array((.80, .62, .26)) * one, stroke(l - 18.2, .22)[..., None])
        k = np.interp(l, (0, 18, 24, 60), (1.7, 1.8, 2.5, 2.5)); g = np.clip((k - er) / k, 0, 1)[..., None]; bevel = lerp(lerp(np.array((.05, .50, .42)), np.array((.52, .90, .86)), np.clip(g * 2.6, 0, 1)), np.array((.99, 1., .99)), ease((g - .34) / .18)); C = lerp(C, bevel * (1 + .05 * noise(n, (120, 5), 83, False))[..., None], ease((k - er) / .15)[..., None])
        C = lerp(C, np.array((.34, .50, .48)) * one, ease((.55 - el) / .20)[..., None]); return lerp(C, np.array((.96, 1., .98)) * one, ease((t - .915) / .05)[..., None])
    S.blade(0, L, sides(left, right), .9, col, 'sabre', 1500, 181); B.wear(.7)
    for c, k in ((21.6, 1.), (29.2, 1.), (37.0, .9)):      # silver cloud hooks on the blunt back
        e = float(left(c / L)); v = volute(0, 0, 1.55 * k, 1.2, -1.05, .30); g = np.linspace(0, 1, len(v)); B.tube(S.at(c - .2 + np.interp(u, g, v[:, 1]), -(e + .55 * k) + np.interp(u, g, v[:, 0]), .6), .92 * k * (1 - .5 * u), np.array((.84, .87, .86))[None] * (1.08 - .3 * u)[:, None], 14, .9, ('carried', (0, 0, 1.)))
    G = Long(B, (15.6, 4), (14.4, 44)); B.wear(.85); G.rod(0, 38, lambda t: .95 + .10 * np.sin(t * 60), bands(SILVER, 14, .35)); B.wear(.35); fire = np.array((.74, .13, .02))
    for a, b in ((9.6, 18.6), (23.2, 29)): G.rod(a, b, lambda t: 1.6 + 0 * t, wrapped(fire, round((b - a) * .9), fire * .35))
    B.wear(.8)
    for l in (9.3, 18.8, 22.9, 29.2): G.rod(l - .5, l + .5, lambda t: 1.75 + .1 * np.sin(math.pi * t), bands((.70, .56, .20), 1))
    cord(B, ((16.2, 14.2), (18.6, 15.2), (20.8, 17.6)), .36, (.72, .70, .66)); tassel(B, 20.6, 17.4, 2.4, 2.8, fire * 1.1, 6, 12, .5)
    H = Long(B, (14.5, 38), (13.7, 60)); lion(B, H, 9.2); B.wear(.8); H.plate(5.6, oval(1.55, 1.9), .8, lambda r, x, y: np.array((.86, .62, .20)) * (1.1 - .5 * (np.abs(r - .8) < .06))[..., None], 0, 2.5, .5); B.wear(1.); H.ball(5.6, (1.05, 1.35, .9), (.05, .56, .28), 0, 3.0)


def d24(B):      # Đại Phong, the strongest: a broad blade with a wide polished gold edge, a red heart with a silver blue groove, a thick dark back and a broad head, a heavy gold guard
    S = Bent(B, (15.6, 31.5), (13.0, 49), (10.0, 67), (6.4, 83), (.9, 99.6)); B.wear(.4); gold = np.array((.92, .72, .24)); L = S.L
    left = widths((0, 2.7), (.40, 2.9), (.75, 2.9), (.90, 2.0), (.97, .8), (1, .05)); right = widths((0, 4.2), (.30, 4.3), (.60, 4.9), (.78, 5.5), (.87, 5.1), (.93, 3.8), (.975, 1.9), (1, .05))
    def col(t, a, l):
        n = (len(t), a.shape[1]); R, L_ = right(t), left(t); w = np.where(a < 0, L_, R) * a; er, el = R - w, w + L_; one = np.ones((*n, 1)); f = lambda *k, sd: (1 + .35 * noise(n, k, sd, False))[..., None]
        C = lerp(np.array((.42, .055, .025)) * f(40, 5, sd=95), np.array((.11, .27, .13)) * f(30, 5, sd=96), ease((t - .56) / .20)[..., None]); C = cut_in(C, clouds, w - .55, l, (.98, .74, .26), .95, (np.abs(w - .55) < 1.55) & (t > .05) & (t < .60), size=3.6, w=.17)
        for k, q in ((1.9, .10), (2.45, .06)): C = lerp(C, np.array((.70, .80, .50)) * one, (.8 * stroke(er - k - 1.2, q) * ease((t - .66) / .04) * (1 - ease((t - .90) / .04)))[..., None])
        C = lerp(C, np.array((.58, .70, .80)) * (1 + .3 * np.sin(2.2 * l))[..., None], (stroke(el - 1.75, .30) * (1 - ease((t - .80) / .06)))[..., None]); C = paint(C, (np.abs(el - 2.2) < .10) | (np.abs(el - 1.3) < .10), np.array((.07, .022, .012)))
        C = lerp(C, np.array((.20, .105, .055)) * (1 + .5 * np.exp(-((el - .6) / .25) ** 2) + .25 * noise(n, (90, 5), 97, False))[..., None], ease((1.2 - el) / .12)[..., None])      # the blunt back: dark bronze
        k = np.interp(t, (0, .6, .85, 1), (2.2, 2.3, 2.7, 2.7)) + .10 * np.sin(1.3 * l); g = np.clip((k - er) / k, 0, 1)[..., None]; pale = ease((t - .62) / .22)[..., None]; bevel = lerp(lerp(gold * .62, lerp(gold * 1.05, np.array((.90, .86, .62)), pale), np.clip(g * 2.4, 0, 1)), lerp(np.array((1., .90, .46)), np.array((1., .99, .90)), pale), ease((g - .36) / .2)); C = lerp(C, bevel * f(120, 5, sd=98) ** .2, ease((k - er) / .15)[..., None]); return paint(C, np.abs(er - k - .10) < .09, np.array((.10, .035, .015)))
    S.blade(0, L, sides(left, right), 1.25, col, 'sabre', 1500, 181)
    G = Long(B, (19.9, 10), (16.6, 30)); B.wear(.35); G.rod(.4, 17, lambda t: 1.55 + .15 * np.sin(math.pi * t), wrapped((.06, .32, .34), 12, (.70, .55, .20))); B.wear(.85); ring(G, -2.7, 0, 2.45, .85, (.26, .48, .38)); ring(G, -2.7, 0, 2.45, .30, gold, .75)
    for l, r in ((.2, 1.9), (8.8, 1.95), (16.6, 2.1)): G.rod(l - .8, l + .8, lambda t, r=r: r + .2 * np.sin(math.pi * t), bands(gold * .85, 2))
    H = Long(B, (17.1, 24), (15.5, 38)); B.wear(.75); u = np.linspace(0, 1, 40)
    H.plate(7.2, [(-3.4, -2.6), (-1.6, -3.4), (0, -4.0), (1.6, -3.4), (3.4, -2.8), (3.9, .2), (2.8, 3.2), (1.2, 4.4), (0, 6.2), (-1.2, 4.4), (-2.8, 3.4), (-3.9, .4)], 2.0, lambda r, x, y: gold * .72 * (1.05 + .6 * (r > .88) - .6 * (np.abs(r - .81) < .035) - .35 * ((r < .76) & (np.sin(8 * np.arctan2(x, y) + 7 * r) > .35)))[..., None], 0, 0, .45)
    for s in (-1, 1):      # two pairs of horns
        for l0, w, up, r in ((5.6, 6.0, 3.0, 1.25), (8.6, 5.2, 1.4, .95)): B.tube(H.at(l0 + 1.1 * np.sin(u * math.pi) - up * u ** 2, s * (1.6 + (w - 1.6) * u), 1.7), r * (1 - u) ** .65 + .05, gold * (.95 + .35 * u)[:, None] * (1 - .35 * (np.sin(u * 26) > .6))[:, None], 14, .9, ('carried', (0, 0, 1.)))
    B.wear(1.); H.ball(6.8, (1.45, 1.75, 1.2), (.66, .02, .02), 0, 2.0); B.wear(.8); ring(H, 6.8, 0, 1.75, .30, gold, 2.0)


render({'dao-01': d01, 'dao-03': d03, 'dao-12': d12, 'dao-13': d13, 'dao-14': d14, 'dao-21': d21, 'dao-22': d22, 'dao-23': d23, 'dao-24': d24}, tone=(1.16, 1.16, 1.16), gamma=1.25)
