"""The seven staffs (棍, obj-staff*.spr) as pictures for the bag, the stash and the shops, with three pixels for one of the original. No pixel of the original art is used.
The original gives only the look to keep: the slope, the length, the outline and the colours of each staff.
  tools/art/art item v1 gun-01 gun-02 ...    draws and packs them"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from item3d import *

SILVER = np.array((.66, .68, .71))


def bark(S, l0, l1, half, col, deep, light, seed=1, ribs=5, twist=.25, rough=.16, m=72):
    """Rough wood: ribs that wind along it, knots and cracks. half(t) is half the width."""
    n = max(120, int(9 * (l1 - l0))); t, th = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU, m, endpoint=False)[None]; l = l0 + (l1 - l0) * t; k = lambda a, b, i: noise((n, m), (max(3, int((l1 - l0) / a)), b), seed + i)
    z = .55 * np.sin(ribs * th + twist * l + 2.2 * k(6, 3, 0)) + .8 * k(2.2, 9, 1) + .5 * k(.8, 14, 2); z = z - 1.1 * ease((np.abs(k(5, 8, 3)) < .035) * 1.); C = lerp(np.asarray(deep, float), np.asarray(col, float), np.clip(.62 + .75 * z, 0, 1)[..., None]); C = lerp(C, np.asarray(light, float), np.clip(1.1 * z - .35, 0, 1)[..., None])
    S.B.wear(.15); S.B.tube(S.at(l[:, 0], 0, 0), half(t) * (1 + rough * z), np.clip(C, 0, 1), m, .9, ('carried', getattr(S, 'e', (0, 0, 1.))))


def carved_rod(S, l0, l1, half, sign, col, cut, gloss=.7, **k):
    """A metal part with a sign cut around it."""
    def f(t, th): l = l0 + (l1 - l0) * t; C = np.asarray(col, float) * (1 + .16 * noise((len(t), th.shape[1]), (max(3, int(l1 - l0)), 6), 7))[..., None]; return cut_in(C, sign, ((th / TAU + .25) % 1 - .5) * TAU * 1.5, l, cut, .9, **k)      # the middle of the sign looks to the viewer
    S.B.wear(gloss); S.rod(l0, l1, half, f, max(120, int(10 * (l1 - l0))), 96)


def g01(B):      # Thiêu Hỏa Côn: a poker from the kitchen: charred wood with glowing cracks, a grip of grey cloth, a thin end
    S = Bent(B, (10.6, 8.6), (18.6, 24), (30.4, 46), (41.6, 66.2)); L = S.L; bark(S, 0, L, widths((0, .7), (.035, 1.9), (.10, 2.5), (.30, 2.65), (.55, 2.3), (.70, 1.6), (.88, 1.25), (.98, .9), (1, .3)), (.105, .080, .058), (.012, .010, .009), (.40, .33, .25), 11, 5, .22, .15)
    g = np.random.default_rng(4); u = np.linspace(0, 1, 24)
    for l, a, long in ((3.2, -.6, 4.2), (7.5, .9, 5.0), (12.6, -.8, 3.6)):      # the last heat in the cracks near the burnt end
        w = np.cumsum(g.uniform(-1, 1, 24)) * .13; B.wear(.1); B.tube(S.at(l + long * u, a + w - w.mean(), 2.15), .22 * np.sin(np.pi * u) ** .5 + .02, lerp(np.array((.80, .16, .02)), np.array((1., .55, .12)), np.sin(np.pi * u)[:, None]), 6, .5, UP)
    cloth = np.array((.27, .27, .28)); a, b = L * .665, L * .885; B.wear(.1); S.rod(a, b, lambda t: 1.75 - .30 * t + .05 * np.sin(t * 62), lambda t, th: cloth * (1 - .50 * ease((np.cos(t * 62 + th) - .72) / .2) + .45 * noise((len(t), th.shape[1]), (9, 6), 12) + .20 * noise((len(t), th.shape[1]), (60, 20), 13))[..., None], 260, 60)
    for l in (a + .3, b - .3): S.rod(l - .45, l + .45, lambda t: 1.95 + .1 * np.sin(math.pi * t), lambda t, th: np.array((.17, .13, .09)) * (1 + .5 * np.sin(6 * t * math.pi + 2 * th))[..., None])


def g02(B):      # Tề Mi Côn: pale pink wood, polished by hands, red brown lacquer at both ends, dark iron rings
    S = Long(B, (2.8, .4), (47.2, 75.6)); L = S.L; pole(S, 10, L - 10, (.92, .66, .56), (1., .93, .86), 1.75, 21, gloss=.75)
    for l0, l1 in ((.3, 12), (L - 12, L - .3)): pole(S, l0, l1, (.36, .115, .05), (.56, .24, .13), 1.95, 22)
    for l in (.5, L - .5): S.B.wear(.6); S.rod(l - .7, l + .7, lambda t: 1.75 + .35 * np.sin(math.pi * t), bands((.30, .13, .07), 1, .3))
    for l in (11.8, L - 11.8): collar(S, l, 1.95, (.14, .12, .12), 1.0); collar(S, l - 1.8, 1.95, (.56, .40, .16), .4); collar(S, l + 1.8, 1.8, (.56, .40, .16), .4)


def g03(B):      # Hổ Vĩ Côn: orange and gold with the stripes of a tiger, white rings, tiger hair at the top, a flame of gold at the end
    S = Long(B, (5.0, 1.6), (46.8, 75.6)); L = S.L; gold, fur = np.array((.94, .68, .16)), np.array((.86, .36, .06))
    def skin(t, th):
        n = (len(t), th.shape[1]); l = 12 + (L - 26) * t; k = np.clip(np.abs(((th / TAU + .25) % 1) - .5) * 4, 0, 1); C = lerp(lerp(np.array((.66, .20, .03)), fur, ease(k / .35)[..., None]), gold, ease((k - .35) / .45)[..., None]) * (1 + .22 * noise(n, (60, 9), 31))[..., None]      # orange in the middle, gold at the sides
        side = np.where((th / TAU + .25) % 1 < .5, 0., 1.); p = l / 4.6 + .5 * side + .45 * k + .22 * noise(n, (14, 3), 32); w = np.abs((p % 1) - .5); long = .42 + .26 * np.abs(np.sin(np.floor(p) * 2.7 + side)); half_ = .27 * np.clip((k - 1 + long * 1.5) / (long * 1.5), 0, 1); C = C * (1 - .25 * np.exp(-((k - .55) / .14) ** 2))[..., None]
        return lerp(C, np.array((.20, .045, .012)), (.90 * ease((half_ - w) / .07 + .5) * (half_ > .01))[..., None])
    B.wear(.35); S.rod(11, L - 13, lambda t: 2.05 + 0 * t, skin, 500, 80); g = np.random.default_rng(5); u = np.linspace(0, 1, 22); B.wear(.1)
    for i in range(190):      # the hair stands up at the top and one lock falls to the right
        q, w, h = g.uniform(.5, 1), g.uniform(-1, 1), g.uniform(-.5, 1.4); tone = (gold * 1.05, fur, np.array((.52, .10, .02)), gold)[i % 4] * g.uniform(.7, 1.15)
        if i % 3: P = S.at(10.5 - 10.8 * q * u, w * (1.2 + 1.8 * np.sin(u * 2.2)) + .4 * np.sin(5 * u + i) * u, h * np.sin(u * 2.4) + .4)
        else: P = np.stack([10.2 + 8.6 * q * u + .3 * np.sin(5 * u + i), 9.6 - 3.0 * np.sin(u * 2.0) + 8.8 * q * u ** 2.2 + .9 * w * np.sin(u * 2.4), 1.2 + h * np.sin(u * 2)], -1)
        B.tube(P, .30 * (1 - .8 * u), tone[None] * (.65 + .5 * u)[:, None], 6, 1., UP)
    ivory = np.array((.86, .82, .76))
    for l in (11.4, L - 13): carved_rod(S, l - 2, l + 2, lambda t: 2.0 + .35 * np.sin(math.pi * t), meander, ivory, (.40, .24, .12), size=1.9, w=.13); collar(S, l - 2.1, 2.05, GOLD * 1.15, .5); collar(S, l + 2.1, 2.05, GOLD * 1.15, .5)
    B.wear(.75); S.rod(L - 11, L, lambda t: 2.0 * (1 - t) ** .8 * (1 + .10 * np.sin(t * 20)) + .04, lambda t, th: gold * (1.1 - .60 * (np.sin(t * 9 + 3 * th) > .62) + .15 * np.sin(th))[..., None], 160, 60)      # a flame of cast gold
    for s in (-1, 1):
        for P, r in ((((L - 11, .7), (L - 9.4, 2.5), (L - 6.6, 2.9)), 1.35), (((L - 8.6, .7), (L - 6.8, 1.9), (L - 4.0, 2.0)), 1.05)): spike(S, [(l, s * a) for l, a in P], r, gold * 1.05, .7)


def g04(B):      # Tiêu Bổng: violet lacquer with two thick carved parts between golden rings, a checked grip in red and gold, golden ends
    S = Long(B, (1.7, 1.0), (48.9, 75.2)); L = S.L; violet, pale, gold = np.array((.30, .17, .42)), np.array((.78, .66, .88)), GOLD * 1.15
    for l0, l1 in ((1.5, 33), (L - 33, L - 1.5)): pole(S, l0, l1, violet * 1.1, pale, 1.35, 41, gloss=.6)
    for l0, l1 in ((13.6, 24.6), (L - 24.6, L - 13.6)):
        carved_rod(S, l0, l1, lambda t: 1.85 + .55 * np.sin(math.pi * t) ** .6, clouds, violet * 1.35, pale, .6, size=3.7, w=.17)
        for l in (l0, l1): collar(S, l, 2.05, gold, .8); collar(S, l - 1.35, 1.55, gold, .35); collar(S, l + 1.35, 1.75, gold, .35)
    B.wear(.3); S.rod(L * .5 - 11.5, L * .5 + 11.5, lambda t: 1.6 + 0 * t, lambda t, th: lerp(np.array((.36, .025, .015)), np.array((.86, .46, .12)), ease((np.sin(t * 15 * math.pi) * np.sin(3 * th + .5) + .05) / .25)[..., None]) * (1 + .22 * noise((len(t), th.shape[1]), (40, 7), 42))[..., None], 260, 48)
    for l in (L * .5 - 11.6, L * .5 + 11.6): collar(S, l, 1.65, gold, .7)
    for l0, e in ((3.2, 0), (L - 3.2, L)): B.wear(.75); S.rod(l0, e, lambda t: 1.45 * np.sqrt(np.clip(1 - t ** 2, .004, 1)), bands(gold, 2, .4))


def g11(B):      # Can Bổng: a club of knotty old wood with a vine, a silver fitting with a leaf at its side, a grip with studs, a golden end
    S = Bent(B, (7.6, 10.6), (8.9, 24), (11.8, 44), (14.6, 62), (20.2, 94.2)); L = S.L; wood = ((.36, .29, .115), (.10, .070, .024), (.66, .58, .31)); bark(S, 0, 47, widths((0, .8), (.03, 2.8), (.10, 4.0), (.19, 4.3), (.30, 3.3), (.42, 3.0), (.60, 2.9), (.80, 2.6), (1, 1.9)), *wood, 51, 5, .30, .17, 96)
    for l, a, r in ((8.0, -2.2, 1.9), (20.5, 1.6, 1.5), (35.0, -1.2, 1.2)): bark(Bent(B, *S.at(np.array((l - r * 1.5, l, l + r * 1.6)), np.array((a * .8, a * 1.15, a * .7)), 0)[:, :2] ), 0, r * 3.1, lambda t, r=r: r * np.sin(math.pi * np.clip(t, .02, .98)) ** .6, *wood, 56 + int(l), 3, .5, .2, 40)      # knots
    u = np.linspace(0, 1, 260); w = u * TAU * 2.6 + 1.1; rad = np.interp(u, (0, .45, 1), (3.5, 3.2, 2.3)); B.wear(.3); B.tube(S.at(14.5 + 33 * u, rad * np.sin(w), rad * 1.0 * np.cos(w)), .75 - .20 * u, np.array((.70, .40, .13))[None] * (1 + .25 * np.sin(u * 90))[:, None], 10, 1., UP)
    carved_rod(S, 44.5, 57, lambda t: 1.75 + .45 * np.cos(t * math.pi) ** 2, clouds, SILVER * 1.1, (.20, .21, .24), .8, size=3.6, w=.16)
    for l in (44.4, 48.3, 57): collar(S, l, 2.1, SILVER * 1.15, .55)
    leaf = Bent(B, *S.at(np.array((49.6, 50.6, 53.6, 55.4)), np.array((-1.0, -4.2, -7.2, -10.6)))[:, :2]); B.wear(.6); leaf.blade(0, leaf.L, widths((0, 1.2), (.30, 2.7), (.62, 2.2), (.85, 1.0), (1, .04)), .9, steel(53, (.66, .67, .69), (.30, .31, .34), .14, edge_w=.72, fold=.05, right=.95), 'ridge', 400, 81, .3)      # the leaf blade
    spike(S, ((50.4, 1.2), (52.2, 3.0), (55.6, 3.1)), .95, SILVER * 1.15, .6); leather = np.array((.085, .075, .070)); B.wear(.3); S.rod(57.5, 71, lambda t: 1.75 + 0 * t, wrapped(leather * 1.5, 8, leather * .5)); B.wear(.9); q = np.linspace(0, TAU, 25)
    for i in range(9):      # flat studs of silver, not round
        l = 59 + 1.42 * i
        for a in ((-.95, .95) if i % 2 else (0,)): S.plate(l, [(-.42, 0), (0, -.55), (.42, 0), (0, .55)], .45, lambda r, x, y: SILVER * 1.25 * np.ones((*x.shape, 1)), a, 1.45 - .25 * abs(a), .6)
    collar(S, 71.3, 1.85, SILVER, .6); bark(S, 71, L - 3, widths((0, 1.5), (1, 1.05)), *wood, 55, 4, .4, .10); foot(S, L - 4.5, GOLD, 1.25)


def g12(B):      # Lang Nha Bổng: green bamboo with its joints, a middle part of rose wood, a ring of pale blue jade
    S = Long(B, (3.6, 1.8), (20.6, 99.8)); L = S.L; green = np.array((.17, .31, .045)); joints = (0, 9, 21, 34.5), (65, 78, 90, L)
    for part in joints:
        for a, b in zip(part, part[1:]):
            def f(t, th, a=a, b=b): n = (len(t), th.shape[1]); C = green * (1 + .22 * np.cos(9 * th + 2 * noise(n, (3, 7), int(a) + 61)) + .32 * noise(n, (4, 11), int(a) + 62))[..., None]; pale = np.clip((abs((a + b) / 2 - L / 2) - 30) / 22, 0, 1); C = lerp(C, np.array((.42, .62, .36)), .55 * pale); C = lerp(C, np.array((.62, .66, .26)), (.75 * np.exp(-((t - .02) / .06) ** 2) + .45 * np.exp(-((t - .97) / .05) ** 2) + .55 * ease((noise(n, (6, 7), int(a) + 63) - .20) / .2))[..., None]); return C * (1 - .55 * np.exp(-((t - .985) / .012) ** 2))[..., None]
            B.wear(.4); S.rod(a, b, lambda t: 1.42 + .24 * np.exp(-(t / .035) ** 2) + .24 * np.exp(-((1 - t) / .035) ** 2) - .05 * np.sin(math.pi * t), f, 160, 48)
    pole(S, 34.5, 65, (.40, .17, .115), (.76, .48, .38), 1.4, 64); carved_rod(S, 46.5, 53.5, lambda t: 1.65 + .15 * np.sin(math.pi * t), braid, (.42, .66, .72), (.10, .30, .36), .7, size=3.4, w=.15, wide=.7)
    for l in (34.6, 65): collar(S, l, 1.55, GOLD, .8); collar(S, l + (1.6 if l < 50 else -1.6), 1.45, GOLD, .35)
    for l in (46.3, 53.7): collar(S, l, 1.65, SILVER * 1.1, .55)
    for l, e in ((1.2, 0), (L - 1.2, L)): B.wear(.5); S.rod(l, e, lambda t: 1.5 * np.sqrt(np.clip(1 - t ** 2, .02, 1)), lambda t, th: np.array((.50, .68, .44)) * np.ones((len(t), th.shape[1], 1)))


def g13(B):      # Giác Hải: old silver iron with a cream shine, dark carved ends, a white knob near the top
    S = Long(B, (2.4, 1.2), (20.4, 100.4)); L = S.L; dark, bone = np.array((.115, .105, .095)), np.array((.62, .57, .46)); pole(S, 12, 84, (.64, .61, .52), (.98, .95, .86), 1.3, 71, gloss=.7)
    carved_rod(S, 1.5, 11.5, lambda t: 1.75 - .25 * t, clouds, dark, (.70, .66, .56), .6, size=3.3, w=.18); carved_rod(S, 82, L - 1.5, lambda t: 1.35 + .50 * t, clouds, dark, (.78, .70, .55), .6, size=3.6, w=.19)
    carved_rod(S, 11.6, 17.4, lambda t: 1.45 + .85 * np.sin(math.pi * t) ** .8, meander, (.84, .83, .80), (.34, .32, .30), .8, size=2.0, w=.15)
    for l, r in ((11.6, 1.7), (17.4, 1.6), (82, 1.6)): collar(S, l, r, (.80, .74, .58), .6)
    for l in (34, 50, 66): collar(S, l - .9, 1.35, bone * 1.1, .35); collar(S, l + .9, 1.35, bone * 1.1, .35); carved_rod(S, l - .6, l + .6, lambda t: 1.4 + 0 * t, lambda x, l: stroke(np.sin(4 * x), .3), dark * 1.4, (.70, .64, .50), .6)
    for l, e, r in ((1.6, 0, 1.75), (L - 1.6, L, 1.85)): B.wear(.7); S.rod(l, e, lambda t, r=r: r * np.sqrt(np.clip(1 - .8 * t ** 2, .02, 1)), bands((.66, .60, .46), 1, .4)); collar(S, l, r + .1, (.80, .74, .58), .5)


render({'gun-01': g01, 'gun-02': g02, 'gun-03': g03, 'gun-04': g04, 'gun-11': g11, 'gun-12': g12, 'gun-13': g13}, tone=(1.16, 1.16, 1.16), gamma=1.25)
