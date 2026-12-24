"""The seven pairs of double blades (双刀, obj-adsd*.spr) as pictures for the bag, the stash and the shops, with three pixels for one of the original. No pixel of the original art is used.
The original gives only the look to keep: the place and the slope of the two blades, the outline and the colours.
  tools/art/art item v1 shuang-01 shuang-02 ...    draws and packs them"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from item3d import *

SILVER = np.array((.55, .57, .60)); mirror = lambda f: (lambda t, a, l: f(t, -a, l))      # mirror: the cutting edge on the left
one = lambda n: np.ones((*n, 1))


def cloudy(P, size, seed, n=9):
    """Uneven spots from about -1 to 1 that depend only on the place, so they run on from one part to the next."""
    g = np.random.default_rng(seed); z = 0.
    for i in range(n): a, k = g.uniform(0, TAU), TAU / (size * g.uniform(.5, 1.6)); z = z + np.sin(P[..., 0] * k * np.cos(a) + P[..., 1] * k * np.sin(a) + P[..., 2] * k * .6 + g.uniform(0, TAU) + 1.3 * np.sin(P[..., 1] * k * .7 + i))
    return z / n ** .5 / 1.2


def aged(B, colour=.88, dirt=.20, spots=1., seed=5):
    """Everything drawn after this is muted and dirty: less colour, uneven tone, brown dirt in spots."""
    draw, wear = B.grid, B.wear; B.wear = lambda gloss: wear(gloss * .85)
    def grid(P, C, closed=True):
        C = np.broadcast_to(np.asarray(C, float), P.shape); Q = P + B.move; grey = C @ np.array((.30, .59, .11)); C = grey[..., None] + (C - grey[..., None]) * colour; C = C * (1 + spots * (.13 * cloudy(Q, 7, seed) + .10 * cloudy(Q, 2.2, seed + 1) + .04 * cloudy(Q, .8, seed + 2)))[..., None]
        C = lerp(C, C * np.array((.50, .38, .27)) + np.array((.012, .008, .004)), (dirt * ease((cloudy(Q, 4.5, seed + 3) + .5 * cloudy(Q, 1.3, seed + 4) - .25) / .9))[..., None]); draw(P, np.clip(C, 0, 1), closed)
    B.grid = grid


def edges(half, body, wide, thin=.5, white=(1., .98, .94), grey=(.42, .44, .48), seed=1, sign=None, rough=.45):
    """Used steel with a ground edge on the right (about wide pixels). The light on it is uneven, the back is blunt and dark, scratches run along the blade."""
    def f(t, a, l):
        n = (len(t), a.shape[1]); w = half(t); L_, R = w if isinstance(w, tuple) else (w, w); x = np.where(a < 0, L_, R) * a; er, el = R - x, x + L_; flow = l * 1.1 + 2.0 * noise(n, (14, 3), seed + 2, False) + 1.4 * x
        C = np.asarray(body, float) * (1 + .22 * rough * noise(n, (60, 5), seed, False) + rough * (.16 * np.sin(4.4 * flow) + .08 * np.sin(10.1 * flow)) + .30 * noise(n, (7, 2), seed + 3, False))[..., None]
        if sign: C = sign(C, x, l, er, el)
        q = wide * (1 + .07 * noise(n, (6, 1), seed + 4, False)); g = np.clip((q - er) / wide, 0, 1); shine = np.clip(.82 + .38 * noise(n, (7, 2), seed + 5, False) + .20 * rough * noise(n, (70, 3), seed + 6, False), .40, 1.12); bevel = lerp(np.asarray(grey, float) * .75 * one(n), np.asarray(white, float) * .97 * one(n), (ease(g / .9) * shine)[..., None]); C = lerp(C, bevel, ease((q - er) / (.55 * wide) + .15)[..., None] * .95)
        back = np.asarray(body, float) * .5 + np.asarray(grey, float) * .22; C = lerp(C, back * (1 + .5 * noise(n, (40, 3), seed + 7, False))[..., None], (.85 * ease((.75 - el) / .5))[..., None])
        lines = noise(n, (6, 60), seed + 8, False); C = C * (1 + .11 * ease((lines - .35) / .3) - .11 * ease((-lines - .35) / .3))[..., None]
        return lerp(C, np.asarray(white, float) * .7 * one(n), (.5 * ease((t - .93) / .05))[..., None])
    return f


def ribbon(B, points, half, col, seed=1):
    """A strip of cloth with soft folds."""
    S = Bent(B, *points); B.wear(.1); S.blade(0, S.L, half, .5, lambda t, a, l: np.asarray(col) * (1 + .45 * np.sin(1.1 * l + 1.8 * a + seed) + .25 * noise((len(t), a.shape[1]), (30, 4), seed, False) - .35 * (np.abs(a) > .82))[..., None], 'ridge', 260, 41, .8); return S


def grip(S, l0, l1, col, r=1.0, turns=8, under=None): S.B.wear(.2); S.rod(l0, l1, lambda t: r + .06 * np.sin(t * turns * TAU), wrapped(np.asarray(col, float), turns, under))


def keen(half, face, shade, wide, back=.5, fuller=None, groove=lambda l: 0 * l, white=(1., .97, .95), grey=(.50, .50, .54), mid=lambda l: 0 * l, seed=1, end=None):
    """Hard polished steel: two planes that meet in a sharp ridge, long reflections, an optional groove, a clear ground bevel and a very thin bright cutting edge. end: the length, for a blade that is cut off flat; the bevel then goes along the cut."""
    def f(t, a, l):
        n = (len(t), a.shape[1]); w = half(t); L_, R = w if isinstance(w, tuple) else (w, w); x = np.where(a < 0, L_, R) * a; er, el = R - x, x + L_; er = er if end is None else np.minimum(er, end - l); u = x - mid(l); see = lambda k, p: .5 + .5 * np.sin(k * (l + 1.7 * x) + p + .8 * noise(n, (5, 1), seed, False))
        C = lerp(np.asarray(shade, float) * (.70 + .75 * see(.31, seed + 2.)[..., None]), np.asarray(face, float) * (.70 + .60 * see(.24, seed)[..., None]), ease((.06 - u) / .12 + .5)[..., None]) * (1 + .13 * noise(n, (5, 70), seed + 1, False) + .16 * noise(n, (16, 4), seed + 6, False))[..., None]
        if fuller is not None: g = groove(l); C = lerp(C, np.asarray(fuller, float) * (.7 + .8 * see(.4, seed + 1.))[..., None], (ease((g - np.abs(u)) / .10 + .5) * (g > .05))[..., None]); C = lerp(C, np.asarray(white, float) * .8 * one(n), (.75 * stroke(u - g - .10, .06, .08) * (g > .15))[..., None])
        for e, k, bright in ((er, wide, .92), (el, back, .30)):
            if k: q = np.clip((k - e) / k, 0, 1)[..., None]; b = lerp(np.asarray(grey, float) * one(n), np.asarray(white, float) * bright * one(n), ease(q * (.75 + .5 * see(.36, seed + 3.))[..., None])); C = lerp(C, b, ease((k - e) / .10 + .5)[..., None]); C = lerp(C, np.asarray(shade, float) * .35 * one(n), (.7 * stroke(e - k - .06, .05, .07))[..., None]); C = lerp(C, np.asarray(white, float) * bright * one(n), ease((.22 - e) / .1)[..., None])
        return C
    return f


def point_of(B, points, width, col, lift=.3, thick=.8, base=.8):
    """A sharp steel point along a curve, with a ridge in the middle: teeth, hooks, the arms of a guard."""
    S = Bent(B, *points); B.wear(.6); S.blade(0, S.L, widths((0, width * base), (.25, width), (1, .02)), thick, lambda t, a, l: np.asarray(col, float) * (.62 + .75 * t ** 1.5 + .22 * ease((np.abs(a) - .78) / .16) - .30 * stroke(a, .05, .08) + .14 * noise((len(t), a.shape[1]), (9, 4), 77, False))[..., None], 'ridge', 160, 41, lift)


def gem(S, l, size, col, lift):
    """A cut stone in a steel setting."""
    O = [(0, -size * 1.35), (size * .9, -size * .45), (size * .9, size * .45), (0, size * 1.35), (-size * .9, size * .45), (-size * .9, -size * .45)]; side = np.array((.6, .35, .9, 1.7, 2.1, 1.3)); S.B.wear(.8); S.plate(l, np.array(O) * 1.38, .5, lambda r, x, y: np.array((.42, .41, .43)) * (1. + .5 * (r > .9))[..., None], 0, lift, .3)
    S.B.wear(.9); S.plate(l, O, .7, lambda r, x, y: np.asarray(col, float) * np.where(r < .48, 1.25, side[(np.floor(np.arctan2(y, x) / TAU * 6) % 6).astype(int)])[..., None] + .30 * (stroke(r - .48, .03, .04))[..., None], 0, lift + .4, .35)


def s01(B):      # Nga Mi Thích: dark red steel with a wide bright edge and a slim side point, a slender rose steel guard with a cut ruby, a corded grip, a white cord
    aged(B, .92, .14, .75); rose = np.array((.36, .115, .165))
    def draw(z, top, mid, tip, side, bar, string):
        B.move[2] = z; G = Long(B, top, mid); half = widths((0, 2.3), (.10, 2.5), (.55, 2.1), (.86, 1.0), (1, .02)); thin = widths((0, .9), (.15, 1.1), (.6, .75), (1, .02)); cols = dict(white=(1., .97, .95), grey=(.40, .33, .33))
        P = Long(B, *side); B.wear(.7); P.blade(0, P.L, thin, .5, keen(thin, (.22, .060, .040), (.12, .030, .022), .50, .22, seed=3, **cols), 'ridge', 400, 81, -.5)
        S = Long(B, mid, tip); S.blade(0, S.L, half, .7, keen(half, (.185, .042, .026), (.105, .022, .016), 1.45, .35, (.045, .010, .010), lambda l: .42 * np.clip((S.L * .70 - l) / 6, 0, 1), mid=lambda l: -.45 + 0 * l, seed=5, **cols), 'ridge', 900, 141)
        K = Bent(B, *string); B.wear(.15); K.rod(0, K.L, lambda t: .34 + .05 * np.sin(t * K.L * 5), lambda t, th: np.array((.80, .79, .75)) * (.75 + .4 * (np.sin(t * K.L * 5 + 2 * th) > 0))[..., None], 200, 12)
        grip(G, 1.2, G.L - 1.4, (.46, .35, .22), .95, 9, (.27, .19, .115)); B.wear(.7); G.rod(-.6, 1.5, lambda t: .45 + .85 * np.sin(math.pi * np.clip(t * .8 + .1, 0, 1)), bands(rose * 1.2, 2, .4)); collar(G, G.L - 1.7, 1.15, rose * 1.2, .4)
        Q = Long(B, *bar); c = Q.L / 2; at = lambda l, a=0.: Q.at(l, a)[:2]; into = np.sign(np.dot(Q.e, S.d)) or 1.      # the arms bend a little to the tip
        for s in (-1, 1): point_of(B, (at(c - s * .6), at(c + s * c * .55, -.35 * into), at(c + s * (c + .3), .9 * into)), 1.15, rose, .7, .9, 1.)
        gem(Q, c, 1.0, (.50, .010, .030), 1.3)
    draw(0, (31.4, 12.6), (24.0, 21.2), (1.2, 41.4), ((21.6, 20.8), (7.0, 30.0)), ((19.6, 17.4), (27.6, 24.6)), ((31.6, 12.0), (31.6, 9.4), (34.6, 6.0), (34.2, 1.6), (39.6, .9), (37.6, 4.6)))
    draw(6, (37.6, 12.4), (34.2, 22.0), (21.6, 49.4), ((31.4, 22.8), (21.6, 37.6)), ((29.2, 20.8), (38.6, 24.8)), ((37.6, 12.0), (37.4, 9.0), (40.8, 8.4), (41.4, 10.4), (44.4, 8.2), (43.6, 5.6), (39.4, 5.4)))


def s02(B):      # Hắc Bạch: two broad blades of white steel with a black groove, dark steel sockets, green and gold grips, red cloth
    aged(B)
    def draw(z, path, half, top, cloth, seed):
        B.move[2] = z; S = Bent(B, *path); L = S.L
        def sign(C, x, l, er, el):
            C = lerp(C, np.array((.80, .90, .95)) * one(x.shape), (.85 * ease((1.5 - el) / 1.2))[..., None]); on = np.clip((l - 5.5) / 1.5, 0, 1) * np.clip((L * .84 - l) / 5, 0, 1); C = lerp(C, np.array((.018, .032, .042)) * one(x.shape), (.95 * stroke(x - .1 - .25 * np.sin(l * .3), .62, .16) * on)[..., None])
            C = cut_in(C, clouds, x, l, (.05, .09, .12), .85, (l < 5.2) & (l > .8) & (er > .9) & (el > .7), size=3.4, w=.18); C = lerp(C, C * np.array((.42, .52, .60)), (1. * (l < 5.4))[..., None]); return lerp(C, np.array((.10, .15, .18)) * one(x.shape), (.9 * stroke(l - 5.5, .16))[..., None])
        B.wear(.5); S.blade(0, L, half, .62, edges(half, (.27, .39, .46), 1.45, .22, (.98, 1., 1.), (.40, .53, .60), seed, sign), 'ridge', 900, 121)
        G = Long(B, top, S.at(1.2)[:2]); r = ribbon(B, ((top[0], top[1]), *cloth), widths((0, .7), (.12, 1.0), (.55, .95), (1, .35)), (.58, .062, .024), seed); grip(G, .4, G.L - .8, (.13, .40, .19), .95, 5, (.42, .32, .08)); collar(G, .4, 1.15, SILVER, .6); collar(G, G.L * .55, 1.1, GOLD, .35); collar(G, G.L - 1.0, 1.5, SILVER * .9, .7)
    draw(0, ((21.8, 17.6), (20.9, 25), (18.2, 32), (12.8, 37), (2.0, 41.2)), sides(widths((0, 1.6), (.10, 2.3), (.45, 2.1), (.72, 3.2), (.86, 1.5), (1, .05)), widths((0, 1.6), (.10, 2.4), (.45, 2.4), (.74, 2.7), (.88, 1.2), (1, .05))), (26.4, 12.6), ((27.7, 10.4), (26.3, 7.0), (29.6, 5.2), (35.6, 1.3)), 11)
    draw(7, ((29.8, 22.6), (25.6, 28.2), (20.2, 34.4), (15.0, 41.4), (7.6, 48.4)), widths((0, 2.2), (.09, 3.6), (.22, 3.5), (.50, 2.6), (.78, 2.2), (.92, 1.1), (1, .05)), (36.2, 19.2), ((38.4, 17.2), (39.0, 13.8), (43.2, 13.8), (49.2, 12.7)), 14)


def s03(B):      # Phù Dung: two crossed sabres, one green and one violet, bright edges on the outer sides of the curve, orange grips
    aged(B)
    gold = np.array((.78, .58, .24))
    def draw(z, path, top, body, white, left, seed):
        B.move[2] = z; S = Bent(B, *path); L = S.L; half = widths((0, 2.15), (.5, 2.35), (.80, 2.0), (.93, 1.05), (1, .05)); light = np.clip(np.array(body) * 3.2 + .05, 0, 1)
        def sign(C, x, l, er, el): C = lerp(C, light * one(x.shape), (.65 * np.exp(-((x + 1.35) / .34) ** 2))[..., None]); C = cut_in(C, clouds, x + .55, l, gold * .62, .60, (np.abs(x + .55) < 1.0) & (l > 3) & (l < L * .62), size=3.6, w=.13); return lerp(C, np.array((.010, .012, .020)) * one(x.shape), (.8 * stroke(er - 1.55, .13))[..., None])
        f = edges(half, body, 1.45, .30, white, (.50, .56, .58), seed, sign); B.wear(.55); S.blade(0, L, half, .55, mirror(f) if left else f, 'ridge', 900, 121)
        G = Long(B, top, path[0]); grip(G, 1.6, G.L - 2.6, (.74, .21, .075), 1.0, 9, (.24, .06, .025)); B.wear(.85); G.rod(-.4, 1.9, lambda t: 1.35 * np.clip(np.sin(math.pi * (.10 + .75 * t)), .1, 1) ** .6, bands(SILVER * 1.1, 2, .35)); collar(G, G.L - 3.0, 1.45, SILVER * 1.1, .5)
        disc = lambda r, x, y: SILVER * (1.1 + .4 * (r > .88) - .45 * (np.abs(r - .80) < .05))[..., None]; G.plate(G.L - 1.7, oval(2.95, .85), 1.7, disc, bevel=.5); carved_rod(G, G.L - 1.2, G.L + 1.5, lambda t: 2.0 + .15 * np.sin(math.pi * t), meander, gold, (.26, .13, .03), size=1.9, w=.15)
    draw(0, ((29.7, 16.4), (24.8, 26.6), (18.9, 36.0), (12.6, 43.3), (5.0, 48.3)), (38.1, 3.0), (.012, .105, .036), (.90, 1., .95), False, 21)
    draw(7, ((19.9, 16.4), (25.4, 26.2), (31.4, 35.2), (37.0, 42.8), (43.9, 48.3)), (11.0, 3.0), (.040, .028, .115), (.95, .95, 1.), True, 24)


def s11(B):      # Tấn Thiết: black iron with pale ground edges, a carved grey guard, a jade green collar, bone grips, teal cloth
    aged(B)
    jade = np.array((.30, .56, .50))
    def draw(z, path, top, mid, cloth, tail, seed):
        B.move[2] = z; S = Bent(B, *path); L = S.L; half = sides(widths((0, 2.6), (.45, 2.7), (.75, 2.1), (.92, .9), (1, .05)), widths((0, 2.7), (.40, 3.0), (.68, 2.9), (.86, 1.7), (.95, .7), (1, .05)))
        def sign(C, x, l, er, el): C = cut_in(C, clouds, x + .25, l, (.10, .13, .13), .80, (np.abs(x + .25) < 1.4) & (l > 7) & (l < L * .66), size=3.4, w=.13); return lerp(C, np.array((.30, .37, .34)) * one(x.shape), (.8 * stroke(el - 1.05, .10))[..., None])
        B.wear(.6); S.blade(0, L, half, .62, edges(half, (.016, .019, .020), 1.55, .60, (.98, 1., .95), (.38, .43, .41), seed, sign), 'ridge', 900, 121)
        for k, (q, w) in enumerate(((cloth, 1.15), (tail, .8))): ribbon(B, (top, *q), widths((0, .6), (.35, w), (.75, w * .9), (1, .25)), (.14, .40, .41), seed + k)
        G = Long(B, top, mid); grip(G, .3, G.L - 1.6, (.62, .52, .36), 1.12, 6, (.40, .30, .17)); collar(G, .4, 1.25, SILVER, .5)
        S.carve(2.6, [(-2.9, -1.6), (2.9, -1.6), (2.8, 1.0), (1.4, 1.5), (0, 3.4), (-1.4, 1.8), (-2.4, 2.0), (-2.7, 3.9), (-3.1, 1.0)], .8, lambda x, y: np.maximum(ridge(np.abs(x), y, ((.1, -.9), (1.4, -.8), (2.2, .1), (1.3, .7), (.7, .1)), .40, .7), ridge(x, y, ((0, .4), (0, 3.0)), .4, .7)), jade, (.03, .12, .11), (.74, .95, .88), lift=.9, deep=1.25)
        B.wear(.6); bolt = lambda x, y: np.maximum(ridge(np.abs(x), y, ((.6, .1), (2.4, -.3), (4.0, .3), (5.2, -.5)), .62, .8, .5), np.maximum(ridge(np.abs(x), y, ((3.4, 1.0), (4.6, 1.2), (5.5, .5)), .40, .6), .9 * np.exp(-((x / 1.2) ** 2 + (y / 1.1) ** 2)))); G.carve(G.L - .6, [(-5.7, -1.3), (-3.4, -1.2), (-1.4, -1.8), (1.4, -1.8), (3.4, -1.2), (5.7, -1.3), (6.1, .4), (5.0, 1.8), (2.6, 1.2), (0, 1.7), (-2.6, 1.2), (-5.0, 1.8), (-6.1, .4)], 1.4, bolt, (.40, .39, .43), (.055, .055, .070), (.86, .85, .90), lift=.9, deep=1.25)
    draw(0, ((15.3, 23.6), (13.6, 34), (11.8, 43), (9.2, 52), (4.6, 61.2)), (20.0, 10.0), (15.9, 23.2), ((22.4, 7.4), (25.6, 5.6), (29.0, 3.2)), ((22.6, 8.4), (25.6, 8.2), (28.9, 8.6)), 31)
    draw(7, ((29.2, 42.6), (23.4, 51.6), (18.8, 58.6), (13.8, 65.2), (7.6, 72.4)), (38.0, 30.4), (30.0, 42.0), ((40.6, 28.8), (44.4, 28.6), (48.9, 27.8)), ((41.4, 30.0), (44.0, 31.4), (47.0, 32.2)), 35)


def s12(B):      # Tuyết Hoa: wine red steel with a wide white edge, a saw of silver steel on the back, a steel ring as the pommel
    aged(B, .92, .14, .75)
    for z, dx, dy in ((0, 0, 0), (7, 16.0, 9.8)):
        B.move[:] = dx, dy, z; S = Bent(B, (23.2, 26.0), (22.4, 37), (19.6, 48.6), (14.4, 57.6), (4.6, 65.8)); L = S.L; half = sides(widths((0, 2.1), (.40, 2.4), (.70, 2.2), (.88, 1.1), (1, .02)), widths((0, 2.3), (.40, 2.9), (.66, 3.1), (.84, 2.0), (.94, .8), (1, .02)))
        for i in range(12): l = 4.4 + i * 2.95; e = float(half(np.array(l / L))[0]); k = 3.5 * (1 - .35 * (i / 11) ** 2); point_of(B, [S.at(l + p * 1.0, -(e - .9) - q * (k + .9))[:2] for p, q in ((.7, 0), (.2, .45), (-1.5, 1))], 1.05, (.42, .44, .47), -.2, .8, 1.)      # the saw: every tooth points back to the grip
        B.wear(.7); S.blade(0, L, half, .7, keen(half, (.150, .030, .050), (.100, .016, .030), 1.75, .30, (.055, .008, .016), lambda l: .48 * np.clip(l / 3, 0, 1) * np.clip((L * .80 - l) / 8, 0, 1), (1., .98, .99), (.42, .33, .37), lambda l: -.35 + 0 * l, 41), 'ridge', 1100, 141)
        G = Long(B, (25.8, 11.0), (23.4, 25.6)); grip(G, .6, G.L - 1.6, (.24, .062, .095), 1.02, 10, (.13, .032, .050)); steel_ = (.56, .54, .55); B.wear(.8); ring(G, -2.6, 0, 2.15, .78, steel_); collar(G, .3, 1.15, steel_, .5); collar(G, G.L - 1.8, 1.2, steel_, .4)
        Q = Long(B, G.at(G.L - .3, -5)[:2], G.at(G.L - .3, 5)[:2]); at = lambda l, a=0.: G.at(G.L - .3 + a, l)[:2]
        for s in (-1, 1): point_of(B, (at(-s * .5), at(s * 1.7, -.1), at(s * 3.4, 1.0)), 1.15, (.40, .25, .20), .8, .9, 1.)
        B.wear(.6); G.plate(G.L - .3, [(0, -1.3), (1.2, 0), (0, 1.5), (-1.2, 0)], .9, lambda r, x, y: np.array((.34, .22, .18)) * (1. + .5 * (r > .86) - .4 * (np.abs(r - .78) < .06))[..., None], 0, 1.3, .5)


def s13(B):      # Thu Vũ: broad pale steel with fine lines like slanting rain, a green back, golden guards and golden heads, blue grips
    aged(B)
    gold, dark, light = np.array((.80, .47, .080)), (.20, .060, .012), (.98, .82, .34)
    for z, dx, dy in ((0, 0, 0), (7, 14.0, 7.9)):
        B.move[:] = dx, dy, z; S = Bent(B, (18.3, 27.0), (17.0, 38), (14.2, 48.2), (10.2, 56.2), (3.4, 63.8)); L = S.L; half = sides(widths((0, 3.3), (.45, 3.4), (.75, 2.7), (.92, 1.2), (1, .05)), widths((0, 3.3), (.45, 3.7), (.70, 3.6), (.86, 2.3), (.95, .9), (1, .05)))
        def sign(C, x, l, er, el):
            g = np.random.default_rng(9); rain = np.zeros(x.shape)
            for _ in range(46): p, q, m = g.uniform(-2.2, 2.2), g.uniform(2, L * .86), g.uniform(1.4, 3.4); rain = np.maximum(rain, stroke(x - p + .34 * (l - q), .07, .12) * np.clip((m - np.abs(l - q)) * 2, 0, 1) * g.uniform(.5, 1))
            C = lerp(C, np.array((.30, .36, .60)) * one(x.shape), (.42 * rain * (el > 1.5))[..., None]); back = np.array((.16, .48, .25)) * (1 + .5 * np.exp(-((el - .6) / .25) ** 2))[..., None]; return lerp(lerp(C, back, ease((1.65 - el) / .3)[..., None]), np.array((.05, .16, .10)) * one(x.shape), (.8 * stroke(el - 1.75, .09))[..., None])
        B.wear(.6); S.blade(0, L, half, .62, edges(half, (.80, .84, .98), 2.0, 0, (1., 1., 1.), (.70, .75, .90), 51, sign, .22), 'ridge', 900, 141)
        G = Long(B, (26.2, 8.0), (20.6, 25.0)); grip(G, 1.0, G.L - 2.0, (.13, .23, .40), 1.15, 9, (.38, .48, .62)); collar(G, 1.4, 1.45, SILVER * 1.1, .5); collar(G, G.L - 3.2, 1.45, SILVER * 1.1, .5)
        Q = Long(B, (18.6, 17.6), (18.6, 27.6)); B.wear(.7); W = Long(B, (15.0, 22.2), (25.2, 24.8)); W.rod(0, W.L, lambda t: .78 + .12 * np.cos(t * TAU * 5), bands((.58, .55, .50), 5, .3), 90, 24, .9, .8)      # the pale bar above the guard
        def cloud(x, y): q = y - .30 * x; m = np.abs(x); z = ridge(m, q, list(volute(2.4, .15, 1.45, 3.4, 1.3)), .50, .9, .6, 60); z = np.maximum(z, ridge(m, q, ((3.6, 1.2), (5.0, .6), (6.6, 1.0), (7.3, 2.4)), .60, .8, .4)); return np.maximum(z, ridge(m, q, ((0, 1.7), (.55, .3), (0, -1.4)), .45, .8))
        Q.carve(8.0, [(-7.3, -2.6), (-4.0, -3.2), (0, -2.0), (4.0, -.8), (6.9, .1), (7.4, 2.2), (6.9, 4.4), (5.2, 3.0), (2.4, 2.7), (0, 2.5), (-2.4, 1.3), (-4.8, .3), (-7.4, .1), (-7.8, -1.2)], 1.6, cloud, gold, dark, light, lift=1.0, deep=1.25)
        K = Long(B, (27.0, 6.0), (27.0, 16.0)); flames = (((-1.6, 2.6), (-.9, .4), (-.6, -2.2), (.5, -4.6)), ((0, 2.7), (.9, .6), (1.3, -1.2), (3.2, -2.9)), ((1.2, 2.6), (2.2, 1.5), (3.0, .5), (4.4, .3)), ((-2.4, 2.4), (-2.3, .6), (-2.5, -.6), (-3.3, -1.7)))      # the head at the end of the grip: cast flames
        K.carve(0, [(-3.6, -2.3), (-2.0, -1.2), (-1.0, -2.6), (.5, -5.4), (.7, -3.0), (1.6, -2.4), (3.7, -3.6), (2.9, -1.0), (4.9, .1), (3.2, 1.6), (1.7, 3.2), (-.6, 3.4), (-2.7, 3.0), (-3.2, .6)], 1.5, lambda x, y: np.maximum.reduce([ridge(x, y, f, .52, .9, .35) for f in flames]), gold, dark, light, lift=1.0, deep=1.25)
        curl = Bent(B, (25.6, 8.4), (23.2, 8.2), (21.4, 9.4), (20.2, 9.0), (20.0, 7.6)); B.wear(.7); curl.rod(0, curl.L, lambda t: 1.15 * (1 - t) ** .6 + .12, lambda t, th: gold * (1.15 - .4 * (np.sin(t * 22) > .6))[..., None] * one(np.broadcast_shapes(t.shape, th.shape)), 90, 16, .9, 1.2)


class Slant(Long):
    """A straight blade whose end is cut off on a slant: across the blade, the places move along it, more and more from the place l0."""
    def cut(s, l0, slope): s.l0, s.slope = l0, slope; return s
    def at(s, l, a=0., h=0.): l = np.asarray(l, float); return super().at(l - s.slope * np.clip((l - s.l0) / (s.L - s.l0), 0, 1) * a, a, h)


def s14(B):      # Thôn Nhật, the strongest: violet rose steel with silver edges and a crimson groove, a row of steel teeth, a great sharp hook, a winged guard with a cut blue stone, a pommel of three points
    aged(B, .92, .12, .75); arm, wine = np.array((.34, .070, .205)), (.150, .001, .012)
    for z, top, tip in ((0, (28.6, 3.4), (3.4, 66.6)), (7, (38.5, 4.6), (38.4, 73.4))):
        B.move[2] = z; S = Long(B, top, tip); k = S.L / 68.8; q = lambda *p: (lambda t: np.interp(26 + 41.0 * t, [a for a, _ in p], [b for _, b in p])); at = lambda l, a: S.at(l * k, a)[:2]
        half = sides(q((26, 1.7), (30, 2.0), (48, 2.2), (50.5, 3.2), (53, 4.3), (57, 4.4), (62, 3.7), (67, 2.5)), q((26, 1.7), (30, 1.8), (50, 1.7), (56, 1.8), (59, 2.4), (62, 3.8), (64.5, 4.9), (67, 5.9)))
        for i in range(7): l = 31.8 + 3.3 * i; point_of(B, (at(l + 1.1, .6), at(l + .3, 2.7), at(l - 1.9, 5.0)), 1.45, arm * 1.15, -.3, .9, 1.)      # the teeth
        point_of(B, (at(62.6, 2.6), at(61.0, 4.5), at(57.8, 5.3), at(52.6, 5.8)), 1.7, arm * 1.25, .05, .9, 1.)      # the hook grows out of the corner of the cut
        B.wear(.75); Slant(B, top, tip).cut(50 * k, .85).blade(26 * k, 67 * k, half, .8, keen(half, (.27, .046, .160), (.130, .014, .078), 1.05, .55, wine, lambda l: np.interp(l / k, (27, 32, 50, 59, 63, 65.4), (.10, .50, .62, 1.0, .85, .05)), (1., .90, .96), (.46, .24, .38), lambda l: np.interp(l / k, (26, 50, 56, 61, 66), (0, 0, -.9, -.2, .9)), 62, 67 * k), 'ridge', 1200, 161)
        grip(S, 6.2, 19.4, (.26, .070, .140), 1.0, 9, (.14, .032, .075)); silver = (.46, .42, .45)
        for l in (6.2, 19.4): collar(S, l, 1.25, silver, .45)
        for s in (-1, 1): point_of(B, (at(5.4, s * .5), at(3.2, s * 1.9), at(.2, s * .75)), 1.25, arm, .3, .8, .8)      # the pommel
        point_of(B, (at(5.6, 0), at(2.6, 0), at(-1.6, 0)), 1.35, arm * 1.2, 1.0, .9, .8)
        for pts, w in ((((-.6, 21.6), (3.2, 21.4), (6.0, 19.6)), 1.6), (((.6, 21.8), (-3.4, 21.8), (-5.9, 24.6)), 1.7), (((.2, 23.4), (1.5, 25.6), (.9, 29.4)), 1.5), (((-.2, 23.4), (-1.6, 25.6), (-1.0, 29.4)), 1.5)): point_of(B, [at(l, a) for a, l in pts], w, arm * 1.1, .9, 1., 1.)      # the wings of the guard
        gem(S, 23.0 * k, 1.45, (.040, .085, .36), 1.7)


render({'shuang-01': s01, 'shuang-02': s02, 'shuang-03': s03, 'shuang-11': s11, 'shuang-12': s12, 'shuang-13': s13, 'shuang-14': s14}, tone=(1.16, 1.16, 1.16), gamma=1.25)
