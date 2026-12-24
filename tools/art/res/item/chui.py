"""The eight pairs of hammers (锤, obj-adha*.spr) as pictures for the bag, the stash and the shops, with three pixels for one of the original. No pixel of the original art is used.
The original gives only the look to keep: the place and the slope of the two hammers, the outline and the colours.
  tools/art/art item v1 chui-01 chui-02 ...    draws and packs them"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from item3d import *

SILVER = np.array((.66, .68, .71)); COPPER = np.array((.56, .27, .10)); one = lambda x: np.ones((*x.shape, 1))
globe = lambda r: (lambda t: r * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)))


def pair(B, back, front, draw):
    """Two hammers of one kind. back and front: the points (x, y) of the top and of the end; the front one lies over the other."""
    for z, q in ((0, back), (24, front)): S = Long(B, *q); S.top[2] = S.tip[2] = z; draw(S)


def head(S, l0, l1, half, f, gloss=.6, n=240, m=240):
    """The round head. f(t, x, l) gives (height in pixels, colour): x is the angle around it, 0 looks to the viewer."""
    t = ((1 - np.cos(np.linspace(0, math.pi, n))) / 2)[:, None]; x = np.linspace(-math.pi, math.pi, m, endpoint=False)[None]; l = l0 + (l1 - l0) * t; z, C = f(t, x, l); r = half(t) + z * np.clip(half(t) / 2, 0, 1); S.B.wear(gloss)
    S.B.grid(S.at(l, 0, 0) + (r * np.sin(x))[..., None] * S.e + (r * np.cos(x))[..., None] * np.array((0, 0, 1.)), np.clip(C * one(r), 0, 1))


def out(S, l, r, x, up=0.):
    """A point at the distance r from the axis at the angle x."""
    l, r, x = np.broadcast_arrays(*(np.asarray(q, float) for q in (l, r, x))); return S.at(l - up, 0, 0) + (r * np.sin(x))[..., None] * S.e + (r * np.cos(x))[..., None] * np.array((0, 0, 1.))


def worn(n, seed, k=.25): return (1 + k * noise(n, (14, 14), seed, False) + .5 * k * noise(n, (50, 40), seed + 1, False))[..., None]


def c01(B):      # Toán Đầu: old bronze like a bulb of garlic: deep ribs that close at the neck, thin black iron handles
    def draw(S):
        L = S.L; bronze = np.array((.30, .165, .040)); pole(S, 26, L - .5, (.085, .075, .075), (.38, .34, .33), 1.0, 11, gloss=.6)
        def ribs(t, x, l): k = np.abs(np.cos(6.5 * x + .35 * np.sin(5 * t))) ** .8; C = lerp(np.array((.075, .040, .012)), bronze, np.clip(k * 1.35, 0, 1)[..., None]); C = lerp(C, np.array((.62, .40, .13)), (.6 * ease((k - .82) / .18))[..., None]); C = lerp(C, np.array((.17, .29, .20)), (.45 * ease((noise(k.shape, (9, 12), 12, False) - .15) / .3) * (1 - k))[..., None]); return 1.0 * k - .6, C * worn(k.shape, 13, .35)      # green rust in the grooves
        head(S, .6, 25.5, lambda t: 7.7 * np.interp(t, np.linspace(0, 1, 11), (.0, .62, .87, .985, 1., .93, .80, .64, .47, .32, .20)) ** 1., ribs, .55); B.wear(.6)
        S.rod(24.2, 29, lambda t: 1.75 - .35 * t + .15 * np.sin(t * 22), bands(COPPER * 1.1, 3)); collar(S, 24.6, 1.8, COPPER * 1.3, .6); collar(S, L - 13, 1.15, (.34, .30, .28), .5); collar(S, L - 1.6, 1.35, (.16, .14, .14), .9, 1); B.wear(.7); S.rod(L - 3, L, lambda t: 1.35 * np.sqrt(np.clip(1.02 - t ** 2, 0, 1)), bands((.11, .10, .10), 2))
    pair(B, ((3.2, 24.8), (46.0, 47.4)), ((27.2, 1.4), (46.9, 48.4)), draw)


def c02(B):      # Lượng Ngân: polished copper globes with a small point, cut bands of petals, a handle with cloth, copper and silver
    def draw(S):
        L = S.L; gold = np.array((.70, .36, .085)); c = 10.4
        def skin(t, x, l):
            n = (len(t), x.shape[1]); C = gold * worn(n, 21, .16); w = x * 8 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, .02, 1)); petal = stroke(np.abs(((x * 7 / math.pi) % 1) - .5) * 2 - np.sqrt(np.clip((l - 12.8) / 4.2, 0, 1)), .10, .12) * (l > 12.6) * (l < 17); belt = stroke(l - 9.6, .10) + stroke(l - 12.4, .10)
            C = cut_in(C, meander, w, l - 9.9, (.22, .085, .015), .9, (l > 9.9) & (l < 12.1), size=2.2, w=.14); C = lerp(C, np.array((.20, .075, .012)) * one(C[..., 0]), (.85 * np.clip(belt + petal, 0, 1))[..., None]); return -.12 * np.clip(belt + petal, 0, 1), C
        head(S, 2.2, 18.6, globe(8.1), skin, .9); B.wear(.8); S.rod(3.4, .2, lambda t: 1.3 * (1 - t) ** .8 + .06, bands(COPPER * 1.2, 2)); pole(S, 22, L - 1, (.40, .42, .44), (.72, .70, .66), 1.25, 22)
        S.rod(18, 24, lambda t: 2.0 - .7 * t + .22 * np.sin(t * 24), bands(COPPER * 1.2, 4)); B.wear(.15); S.rod(24.5, 32, lambda t: 1.5 + 0 * t, wrapped((.38, .46, .52), 5, (.10, .14, .18))); B.wear(.7); S.rod(32, 41, lambda t: 1.3 + .75 * np.sin(math.pi * t) ** 1.2, lambda t, th: COPPER * (1.15 - .5 * (np.sin(4 * th + 5 * t) > .6))[..., None])
        for l in (24.4, 32.2, 40.8): collar(S, l, 1.6, COPPER * 1.4, .5)
        collar(S, L - 3.4, 1.4, SILVER, .5); B.wear(.8); S.rod(L - 3.2, L, lambda t: 1.75 * np.sqrt(np.clip(1.02 - (1.7 * t - .7) ** 2, 0, 1)), bands(COPPER * 1.3, 2))
    pair(B, ((3.8, 12.8), (39.4, 48.2)), ((29.8, 2.2), (47.0, 49.2)), draw)


def c03(B):      # Ngũ Tinh: blue steel with golden bands that wind around it, rows of stars, a golden cone at the top, golden handles with silver ends
    def draw(S):
        L = S.L; blue, gold = np.array((.27, .34, .44)), np.array((.78, .53, .17))
        def skin(t, x, l):
            n = (len(t), x.shape[1]); p = (l / 4.3 + x / math.tau) % 1; band = np.abs(p - .5); on = ease((band - .33) / .05); C = blue * worn(n, 31, .3); C = lerp(C, np.array((.70, .80, .90)), (.75 * np.exp(-((band - .12) / .05) ** 2))[..., None])
            u, v = ((x * 7.5 / math.pi + np.floor(l / 4.3 + x / math.tau) * .5) % 1 - .5) * 3.0, (p - .5) * 4.3; a = np.arctan2(v, u); star = np.hypot(u, v) * (1 + .38 * np.cos(5 * a + math.pi / 2)); C = lerp(C, np.array((.94, .84, .50)), ease((.80 - star) / .14)[..., None]); C = lerp(C, np.array((.03, .035, .045)), (.85 * stroke(star - .98, .10, .12))[..., None])
            C = lerp(C, gold * (1.0 - .45 * (np.sin(18 * x + 3 * l) > .55))[..., None], on[..., None]); return .75 * on - .25, C
        head(S, 2.6, 19.4, lambda t: 9.0 * np.interp(t, np.linspace(0, 1, 11), (.0, .42, .66, .84, .95, 1., .99, .93, .80, .58, .26)), skin, .7); B.wear(.8); S.rod(5.2, 0, lambda t: 2.7 * (1 - t) ** .9 + .06, bands(gold, 4)); pole(S, 21, L - 5, (.50, .32, .10), (.86, .66, .30), 1.25, 32, gloss=.7)
        S.rod(18.6, 23.5, lambda t: 2.6 - 1.1 * t + .30 * np.sin(t * 20), bands(SILVER * 1.15, 3)); collar(S, 23.8, 1.65, gold, .5); collar(S, 33.5, 1.5, gold, .5, 2); collar(S, L - 7, 1.5, gold, .5); foot(S, L - 6.4, SILVER * 1.25, 1.3)
    pair(B, ((5.0, 13.4), (38.4, 45.8)), ((31.6, 3.0), (43.2, 48.4)), draw)


def c04(B):      # Phá Thiên, the strongest: large silver globes with a dark crown, cut rings and clouds, a steel point, green handles with golden fittings
    def draw(S):
        L = S.L; steel_, dark, gold = np.array((.84, .85, .89)), np.array((.055, .058, .066)), GOLD * 1.15
        def skin(t, x, l):
            n = (len(t), x.shape[1]); R = 10.1 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, .0, 1)); u, v = R * np.sin(x), l - 12.2; d = np.hypot(u, v); a = np.arctan2(v, u); front = np.cos(x) > 0; C = steel_ * worn(n, 41, .18); cut_ = np.zeros(n)
            for q in (2.0, 5.6, 6.3): cut_ = np.maximum(cut_, stroke(d - q, .12) * front)
            cut_ = np.maximum(cut_, clouds(d - 3.8, a / math.tau * 24, 4.0, .20) * front * (d > 2.4) * (d < 5.3)); cut_ = np.maximum(cut_, stroke(np.hypot(u, v) * np.cos(((a + math.pi / 8) % (math.pi / 4)) - math.pi / 8) - .95, .14) * front)
            belt = (l < 5.4); C = lerp(C, dark * 1.5, (.92 * np.clip(cut_, 0, 1))[..., None]); C = lerp(C, np.array((.05, .30, .20)), (ease((.75 - d) / .15) * front)[..., None]); crown = dark * (1 + .8 * (np.abs(((x * 8 / math.pi) % 1) - .5) < .10))[..., None]; C = lerp(C, crown, (belt * 1.)[..., None]); C = lerp(C, gold, stroke(l - 5.5, .28)[..., None]); return -.18 * np.clip(cut_, 0, 1) + .3 * stroke(l - 5.5, .3), C
        head(S, 3.0, 21.2, globe(10.1), skin, .9); B.wear(.8); S.rod(3.8, 0, lambda t: 1.15 * (1 - t) ** .7 + .05, bands(SILVER * 1.2, 2)); collar(S, 3.6, 1.6, COPPER * 1.4, .5); pole(S, 23, L - 6, (.095, .20, .10), (.36, .47, .32), 1.65, 42)
        carved_rod(S, 20.4, 26.4, lambda t: 2.5 - .7 * t, meander, gold * .95, (.24, .10, .02), size=2.0, w=.14); collar(S, 20.6, 2.6, gold, .6); collar(S, 26.5, 1.95, gold, .6); carved_rod(S, L - 8.4, L - 2.2, lambda t: 1.75 + 0 * t, braid, gold * .9, (.24, .10, .02), size=2.9, w=.13, wide=.7); collar(S, L - 8.5, 1.9, gold, .6); B.wear(.8); S.rod(L - 2.6, L, lambda t: 2.1 * np.sqrt(np.clip(1.02 - t ** 2, 0, 1)), bands(gold, 2))
    pair(B, ((5.0, 14.4), (36.9, 46.4)), ((37.0, 3.0), (41.4, 48.2)), draw)


def c11(B):      # Bát Lăng: brown iron globes full of pale spikes, a copper neck, green cloth, red lacquer handles with white ends
    def draw(S):
        L = S.L; c, r = 13.0, 7.7; iron = np.array((.15, .066, .020))
        head(S, c - r, c + r, globe(r), lambda t, x, l: (0 * x + .15 * noise((len(t), x.shape[1]), (20, 20), 51, False), lerp(iron * worn((len(t), x.shape[1]), 52, .8), COPPER * 1.1, (.5 * ease((noise((len(t), x.shape[1]), (12, 12), 54, False) - .05) / .3))[..., None])), .5)
        u = np.linspace(0, 1, 16); g = np.random.default_rng(7)
        for i in range(46):      # the spikes, at equal distances on the globe
            y = 1 - 2 * (i + .5) / 46; w = i * 2.39996 + .4; q = math.sqrt(1 - y * y)
            if y > .90 or y < -.96: continue
            long = 2.5 + .7 * g.random(); k = r - .5 + (long + .5) * u; B.wear(.65); B.tube(out(S, c + y * k, q * k, w), 1.35 * (1 - u) ** .9 + .05, lerp(np.array((.50, .24, .10)), np.array((.94, .84, .74)), ease((u - .30) / .55)[:, None]), 10, 1., ('carried', tuple(S.d * 1.0 + np.array((.01, .02, .03)))))
        spike(S, ((c - r + .6, 0), (c - r - 2, 0), (.2, 0)), 1.4, (.86, .72, .60), 0); B.wear(.7); S.rod(c + r - .8, 26.5, lambda t: 1.9 - .4 * t + .2 * np.sin(t * 22), bands(COPPER * 1.2, 3)); collar(S, c + r - .2, 2.1, (.07, .34, .27), .7)
        B.wear(.15); S.rod(26, 33, lambda t: 1.65 + .05 * np.sin(t * 44), wrapped((.07, .36, .28), 5, (.02, .10, .08))); pole(S, 33, L - 3, (.42, .060, .018), (.74, .24, .09), 1.55, 53, gloss=.65); collar(S, 26, 1.8, COPPER * 1.4, .5); collar(S, 33.4, 1.8, (.84, .80, .74), .7); collar(S, L - 13, 1.65, GOLD, .4)
        ivory = np.array((.86, .82, .84)); collar(S, L - 4.2, 1.75, ivory, .6); B.wear(.7); S.rod(L - 4, L, lambda t: 1.6 + .75 * np.sin(np.clip(t * 1.25, 0, 1) * math.pi * .62) * np.sqrt(np.clip(1.02 - np.clip(t * 2.2 - 1.2, 0, 1) ** 2, 0, 1)) - 1.55 * ease((t - .9) / .1), bands(ivory, 2, .4))
    pair(B, ((7.6, 4.0), (23.6, 56.6)), ((42.6, 18.8), (26.6, 71.4)), draw)


def c12(B):      # Lang Nha: large globes of beaten gold with a pink lotus, teal lacquer handles that end in silver points
    def draw(S):
        L = S.L; c = 14.2; gold, light = np.array((.95, .50, .055)), np.array((1., .84, .30))
        def skin(t, x, l):
            n = (len(t), x.shape[1]); g = noise(n, (9, 14), 61, False) + .7 * noise(n, (18, 26), 62, False); dent = np.clip(.5 + .8 * g, 0, 1); C = lerp(np.array((.62, .26, .025)), gold, np.clip(dent * 1.8, 0, 1)[..., None]); C = lerp(C, light, (.8 * np.clip(dent * 2 - 1.05, 0, 1))[..., None]); w = x * 10.8 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, .02, 1))
            C = cut_in(C, clouds, l - c, w, (.30, .105, .012), .85, np.abs(l - c) < 2.4, size=5.2, w=.17); ring_ = stroke(l - c + 3.1, .13) + stroke(l - c - 3.1, .13); C = lerp(C, np.array((.26, .09, .012)), (.85 * ring_)[..., None]); C = lerp(C, np.array((.70, .13, .07)), (.40 * ease((noise(n, (11, 11), 63, False) - .38) / .2))[..., None]); return .45 * g - .15 * ring_, C
        head(S, c - 9.7, c + 9.7, globe(10.9), skin, .45); u = np.linspace(0, 1, 30)
        for row, m, long, wide, tone in ((0, 7, 5.2, 1.55, (.86, .30, .28)), (1, 5, 4.2, 1.45, (.98, .58, .54))):      # the lotus
            for i in range(m):
                w = (i / (m - 1) - .5) * 2; a = w * (4.0 - .9 * row); F = Long(B, S.at(5.4 + .3 * row, a * .25)[:2], S.at(5.6 - long * (1 - .38 * abs(w)), a)[:2]); F.top[2] = F.tip[2] = S.top[2]; B.wear(.2); F.blade(0, F.L, widths((0, .5), (.45, wide), (.8, wide * .6), (1, .04)), .5, lambda t, a, l, tone=tone: lerp(np.array(tone) * (1 - .30 * (np.abs(a) < .10))[..., None], np.array((1., .88, .84)), (.7 * ease((np.abs(a) - .62) / .3) + .5 * ease((t - .7) / .3))[..., None]), 'ridge', 120, 31, 2.0 + 1.4 * row - .5 * abs(w))
        F = Long(B, S.at(3.6)[:2], S.at(-.4)[:2]); F.top[2] = F.tip[2] = S.top[2]; F.blade(0, F.L, widths((0, .4), (.4, 1.0), (1, .04)), .4, lambda t, a, l: np.array((.05, .28, .34)) * (1 + .6 * (np.abs(a) < .15))[..., None], 'ridge', 60, 21, 3.0)
        pole(S, 25, L - 11, (.035, .17, .235), (.22, .56, .62), 1.7, 64, gloss=.7); B.wear(.8); S.rod(c + 9.2, 28.6, lambda t: 2.4 - .5 * t + .2 * np.sin(t * 20), bands(SILVER * 1.1, 3)); collar(S, 28.8, 2.0, (.80, .40, .36), .7); collar(S, 30.4, 1.9, SILVER * 1.2, .4)
        S.rod(L - 12, L, lambda t: 1.75 * (1 - t) ** .7 + .10 + .10 * np.sin(t * 30) * (1 - t), bands((.80, .77, .78), 6, .45)); collar(S, L - 12, 1.95, (.80, .40, .36), .6)
    pair(B, ((9.1, 4.4), (23.4, 56.6)), ((43.6, 23.0), (21.9, 73.6)), draw)


def c13(B):      # Kim Qua: globes of cut crystal in ice blue, a golden pagoda point, golden necks, dark grips, golden ends
    def draw(S):
        L = S.L; c, r = 18.2, 9.8; gold = np.array((.80, .58, .19)); N = [(0, 0, -1), (0, 0, 1)] + [(math.cos(e) * math.sin(w), math.cos(e) * math.cos(w), math.sin(e)) for e, k, s in ((-.88, 6, .5), (0, 8, 0), (.88, 6, .5)) for w in (np.arange(k) + s) * TAU / k]; N = np.array(N)
        t = np.linspace(1e-3, math.pi - 1e-3, 300)[:, None]; x = np.linspace(-math.pi, math.pi, 420, endpoint=False)[None]; D = np.stack(np.broadcast_arrays(np.sin(t) * np.sin(x), np.sin(t) * np.cos(x), -np.cos(t)), -1); dots = D @ N.T; k = dots.argmax(-1); first = dots.max(-1); second = np.sort(dots, -1)[..., -2]; R = r * .90 / np.maximum(first, .5); R = np.minimum(R, r * 1.02); near = (first - second) * r      # flat faces; near is the distance to the next edge
        P = D * R[..., None]; q = P - N[k] * np.sum(P * N[k], -1)[..., None]; slope = (-q[..., 0] * .6 - q[..., 2] * -.7) / 5; g = np.random.default_rng(3); tone = g.uniform(-.25, .25, len(N))[k]; deep, ice = np.array((.16, .38, .72)), np.array((.50, .82, 1.)); m = np.clip(.60 + .75 * slope + tone + .22 * noise(k.shape, (9, 12), 81, False), 0, 1)[..., None]
        C = lerp(deep, ice, np.clip(m * 1.6, 0, 1)); C = lerp(C, np.array((.95, 1., 1.)), ease((m - .55) / .3)); C = lerp(C, np.array((.07, .17, .36)), (.85 * ease((.62 - near) / .35))[..., None]); C = lerp(C, np.array((.80, .95, 1.)), (.8 * stroke(near - 1.0, .12, .15))[..., None]); B.wear(.35)
        B.grid(S.at(c + P[..., 2], 0, 0) + P[..., :1] * S.e + P[..., 1:2] * np.array((0, 0, 1.)), np.clip(C, 0, 1)); B.wear(.8)
        S.rod(9.4, 0, lambda t: np.interp(t, (0, .10, .16, .34, .40, .46, .62, .68, 1), (3.5, 3.3, 2.5, 2.0, 2.4, 1.6, 1.0, 1.25, .05)), bands(gold, 5, .45)); S.rod(c + r - 1.6, c + r + 1.4, lambda t: 3.0 - .9 * t, bands(gold, 2, .4))
        carved_rod(S, c + r + 1, 39.6, lambda t: 1.75 + .12 * np.cos(t * TAU * 2), braid, gold, (.26, .13, .02), size=3.2, w=.14, wide=.75); B.wear(.8); S.rod(38.8, 41.4, lambda t: 1.9 + 1.2 * np.sin(math.pi * t) ** .7, bands(gold * 1.1, 1, .3)); B.wear(.3); S.rod(41, L - 7, lambda t: 1.65 + 0 * t, wrapped((.10, .125, .12), 8, (.025, .035, .035)))
        carved_rod(S, L - 7.4, L - 1.6, lambda t: 1.85 + 0 * t, meander, gold * .92, (.26, .13, .02), size=2.0, w=.14); collar(S, L - 7.5, 2.0, gold * 1.1, .6); B.wear(.8); S.rod(L - 2.2, L, lambda t: 2.9 - 1.0 * (1 - t) ** 2, bands(gold, 1, .3)); S.rod(L - .3, L + .1, lambda t: 2.7 * (1 - t), bands(gold * .8, 1, .1))
    pair(B, ((7.6, 4.8), (28.2, 60.8)), ((37.4, 12.8), (37.0, 72.6)), draw)


def c14(B):      # Nghiệt Long: golden heads with silver bands and red dragon horns, a steel point, slim handles that end in rings, joined by a golden chain
    gold, red = np.array((.88, .63, .13)), np.array((.46, .050, .020))
    def draw(S):
        L = S.L; u = np.linspace(0, 1, 22); half = lambda t: 5.7 * np.interp(t, np.linspace(0, 1, 11), (.10, .42, .62, .80, .94, 1., 1., .93, .80, .66, .50))
        def skin(t, x, l): n = (len(t), x.shape[1]); p = (l / 5.2 + x / math.tau) % 1; on = ease((np.abs(p - .5) - .27) / .05); C = lerp(gold * worn(n, 71, .35), np.array((.72, .75, .82)) * worn(n, 73, .3), on[..., None]); C = lerp(C, np.array((.20, .10, .02)), (.8 * stroke(np.abs(p - .5) - .27, .035, .03))[..., None]); w = x * 5.5; mark = scales(w, l, 1.9, .13) * (1 - on); C = lerp(C, np.array((.32, .16, .02)), (.7 * mark)[..., None]); return .45 * on - .1 * mark, C
        head(S, 9.2, 29.6, half, skin, .75)
        for row, (l, m, long) in enumerate(((13.8, 7, 4.3), (18.8, 8, 5.2), (23.8, 8, 4.6), (28.0, 6, 3.2))):      # the horns bend up to the point
            r = float(half((l - 9.2) / 20.4))
            for i in range(m): w = (i + .5 * (row % 2)) * TAU / m + .25; B.wear(.6); B.tube(out(S, l, r - .4 + long * .82 * np.sin(u * 1.75), w, -.6 + long * .85 * u ** 1.8), .88 * (1 - u) ** .75 + .05, lerp(red, np.array((.95, .50, .26)), ease((u - .25) / .6)[:, None]), 10, 1., ('carried', tuple(S.d + np.array((.01, .02, .03)))))
        S.blade(10.6, 0, lambda t: .05 + 1.05 * (1 - t) ** .8, 1.0, steel(74, (.80, .82, .85), (.36, .38, .42), .16, edge_w=.7, fold=.03, right=.8), 'ridge', 260, 61, .2); B.wear(.8); S.rod(11.2, 7.6, lambda t: 2.0 - .8 * t + .2 * np.sin(t * 16), bands(gold * 1.1, 2))
        carved_rod(S, 29, 36.4, lambda t: 2.5 - 1.0 * t, clouds, np.array((.46, .55, .64)), (.10, .14, .20), size=3.6, w=.16); collar(S, 29.4, 2.7, gold, .6); collar(S, 36.4, 1.7, red * 1.6, .5)
        for s in (-1, 1): spike(S, ((34.0, s * 1.4), (34.6, s * 2.8), (32.6, s * 3.6)), .8, (.80, .30, .16), .5)
        pole(S, 36, L - 8, (.20, .20, .19), (.52, .52, .48), 1.05, 75, gloss=.7); collar(S, 41.0, 1.75, gold * 1.1, .8); collar(S, 42.8, 1.4, gold, .35); B.wear(.8); S.rod(L - 11, L - 6, lambda t: 1.25 + .8 * np.sin(math.pi * t), bands(gold, 3, .45))
        q = np.linspace(0, TAU, 60); S.B.tube(S.at(L - 3.0 + 3.3 * np.sin(q), 2.1 * np.cos(q), 0), np.full(60, .62), np.array((.94, .74, .50)), 12, 1., UP)
    pair(B, ((2.4, 12.4), (25.8, 66.8)), ((27.2, 3.2), (32.6, 66.0)), draw)
    K = Bent(B, (32.6, 66.2), (34.8, 69.6), (38.6, 63.6), (44.0, 60.0), (48.0, 63.4), (47.8, 68.8), (41.8, 72.8), (33.6, 74.2), (28.6, 71.4), (26.0, 67.0)); n = int(K.L / 1.75); B.wear(.7); q = np.linspace(0, TAU, 26)
    for i in range(n):      # the links lie flat and upright in turn
        l = (i + .5) * K.L / n; flat_ = i % 2; B.tube(K.at(l + 1.35 * np.sin(q), (.80 if flat_ else .12) * np.cos(q), 26 + (.12 if flat_ else .80) * np.cos(q)), np.full(26, .34), np.array((.66, .50, .11)) * (1.1 if flat_ else .8), 8, 1., ('carried', (.1, .2, 1.)))


render({'chui-01': c01, 'chui-02': c02, 'chui-03': c03, 'chui-04': c04, 'chui-11': c11, 'chui-12': c12, 'chui-13': c13, 'chui-14': c14}, tone=(1.16, 1.16, 1.16), gamma=1.25)
