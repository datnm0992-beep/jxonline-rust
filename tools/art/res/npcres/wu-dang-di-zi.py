"""Đệ tử Võ Đang (武当道人), the Taoist swordsman near the brick yard, as an own model with twice the pixels of the original. No pixel of the original art is used.
The original gives only the look to keep: a blue vest and robe with white edges, a yin-yang on the front panel and a large one on the back, wide orange
sleeves with blue cuffs, black wrist guards, hair tied up with a gold pin, a short dark beard, a sword with a red tassel on the back.
The left hand is in front of the belt and goes up to the beard.
  tools/art/art draft wu-dang-di-zi-st         a fast look next to the original
  tools/art/art render wu-dang-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
GAMMA, GAIN = 1.70, (.96, .92, .96)
BLUE, NAVY, WHITE, ORANGE, GOLD = map(np.array, ((.140, .172, .245), (.028, .033, .062), (.560, .545, .500), (.560, .285, .065), (.560, .290, .075)))
BRONZE = np.array((.330, .200, .078))
SKIN, HAIR, BLACK, RED, PURPLE, SHOE = map(np.array, ((.560, .350, .235), (.075, .038, .024), (.018, .017, .020), (.620, .020, .016), (.105, .070, .150), (.085, .050, .036)))
Z1, A1, B1 = np.array([(40.6, 6.4, 4.5), (43, 6.6, 4.7), (46, 7.3, 5.2), (50, 8.5, 5.7), (53.5, 9.0, 5.8), (56, 8.6, 5.2), (58, 6.6, 4.3), (59.4, 4.3, 3.5), (60.6, 3.1, 2.9), (61.8, 2.7, 2.6)]).T      # the chest
Z2, A2, B2 = np.array([(1.4, 9.9, 7.4), (8, 9.3, 6.9), (18, 8.5, 6.3), (30, 7.5, 5.5), (38, 6.7, 4.8), (42.5, 6.3, 4.5)]).T                                                                              # the robe
BELT = 42.0
paint = lambda C, where, col: np.where(where[..., None], col, C)


def yin_yang(C, x, z, r):
    """A worn embroidered yin-yang with the radius r in the middle of x, z."""
    d = np.hypot(x, z); top, low = np.hypot(x, z - r * .47), np.hypot(x, z + r * .47); dark = ((x > 0) & (top > r * .47)) | (low < r * .47); dark = (dark | (top < r * .15)) & ~(low < r * .15)
    C = paint(C, d < r, WHITE * .92); C = paint(C, (d < r * .94) & dark, BLACK); return paint(C, np.abs(d - r) < .22, WHITE * .62)


def robe(B, t, br):
    """The long robe: deep pleats, white edges beside the open front, a white hem; then the front panel over it."""
    n, m = 210, 420; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); z = np.linspace(1.4, 42.5, n)[:, None]; u = 1 - z / 42.5; soft = 1 - .8 * np.exp(-((ph - math.pi / 2) / .55) ** 2); sw = math.sin(TAU * t * 2 - .8)
    k = u ** .75 * (.050 * np.sin(11 * ph + 1.3 * np.sin(2 * ph) + .25 * sw) + .030 * np.sin(23 * ph + 3 * u) + .014 * np.sin(41 * ph)) * soft; wind = u ** 2 * .7 * np.sin(TAU * 2 * t - 1.4 * u); a, b = np.interp(z, Z2, A2), np.interp(z, Z2, B2); hem = .35 * np.sin(4 * ph + 1) * (z < 5)
    x = a * X; front = Y < 0; slit = np.interp(z, (2, 42), (5.9, 4.3)); gap = np.abs(x) - slit; open_ = front & (gap < 0); P = xyz([a * X * (1 + k) + wind - .45 * open_ * X, b * Y * (1 + k) - .55 * open_ * Y, z + hem], -1)
    C = np.broadcast_to(BLUE, P.shape) * (1 + 3.4 * k)[..., None]; C = paint(C, np.abs(np.abs(np.cos(ph)) - .72) * np.ones_like(z) < .012, BLUE * .42); C = yin_yang(C, np.where(front, 99., x), z - 18, 6.6); C = paint(C, z < 5.2, WHITE * .90); C = paint(C, np.abs(z - 5.5) < .28, NAVY * 1.6)
    C = paint(C, open_, ORANGE * .55); C = paint(C, front & (gap > 0) & (gap < 1.35), WHITE); C = paint(C, front & (np.abs(gap - 1.55) < .18), NAVY * 1.4); C = C * (1 - .55 * np.clip(1 - z / 11, 0, 1) * (.45 + .7 * noise((n, m), (5, 18), 5)))[..., None]; B.grid(P, worn(C, 10, .30))
    n, m = 190, 120; v = np.linspace(0, 1, n)[:, None]; w = np.linspace(-1, 1, m)[None]; z = 41.2 - 38.4 * v; half = 3.7 + 1.35 * v; x = half * w; b = np.interp(z, Z2, B2); a = np.interp(z, Z2, A2); f = .16 * np.sin(5 * w + 2 * v) * v + .22 * np.sin(9 * w + 1) * v ** 2; lift = v ** 2 * (.6 + .7 * math.sin(TAU * 2 * t - 1.1))
    P = xyz([x + v ** 2 * .8 * np.sin(TAU * 2 * t - 1.0 - 1.2 * v), -b * np.sqrt(np.clip(1 - (x / a) ** 2, 0, 1)) - .75 - f - lift, z], -1); edge = (1 - np.abs(w)) * half; C = np.broadcast_to(BLUE, P.shape) * (1.02 + .8 * f)[..., None]; C = yin_yang(C, x, z - 17.5, 3.7)
    e = np.hypot(x / 3.0, (z - 29.6) / 1.6); C = paint(C, e < 1, BLACK * 1.3); C = paint(C, (e < .92) & (np.abs(np.sin(2.4 * x) * .7 - (z - 29.6)) < .33), ORANGE); C = paint(C, edge < .95, WHITE); C = paint(C, np.abs(edge - 1.12) < .16, NAVY * 1.4); C = paint(C, z - 2.8 < 2.6, WHITE * .90); C = C * (1 - .5 * np.clip(1 - z / 11, 0, 1) * (.45 + .7 * noise((n, m), (5, 5), 7, False)))[..., None]; C = worn(C, 14, .28); B.grid(P, C, False); B.grid(P + (0, .35, 0), C * .5, False)
    for s in (-1, 1): B.tube([(s * 4.3, 2.0, 1.1), (s * 4.4, -2, 1.5), (s * 4.6, -6.2, 1.2), (s * 4.8, -9.2, .9), (s * 4.8, -10.4, .7)], (1.7, 2.1, 2.1, 1.7, .5), SHOE, 16, .62)


def chest(B, br, roll):
    """The vest with wide white edges over an orange shirt."""
    n, m = 190, 340; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .92; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); z = np.linspace(40.6, 61.8, n)[:, None]; w = (z - 40.6) / 21.2; a, b = np.interp(z, Z1, A1), np.interp(z, Z1, B1); x = a * X; front = Y < -.03; dist = np.abs(x) - np.clip((z - 41.5) * .215 + .7, 0, 9)
    vest = front & (dist < 0); band = front & (dist >= 0) & (dist < 1.75) & (z < 60); collar = ~front & (z > 58.6) & (z < 60.4); neck = front & (np.abs(x) < (z - 56.4) * .55)
    k = .050 * np.sin(19 * ph + 2 * np.sin(4 * ph)) * np.exp(-w * 5) + .022 * np.sin(5 * ph + 11 * w) * (w < .75) + .020 * np.sin(16 * w - 2.2 * np.abs(x) / 8) * ~front; grow = 1 + .020 * br * np.sin(np.clip(w * 1.2, 0, 1) * math.pi); d = .42 * band + .3 * collar - .40 * vest - .3 * neck; P = xyz([a * X * (1 + k) * grow + d * X, b * Y * (1 + k) * (1 + 1.6 * (grow - 1)) + d * Y, z + .5 * br * w], -1)
    C = np.broadcast_to(BLUE, P.shape) * (1 + 2.6 * k)[..., None]; C = paint(C, np.abs(np.cos(ph)) * np.ones_like(z) < .02, BLUE * .55); C = paint(C, vest, ORANGE); lap = x - (z - 47) * .42; C = paint(C, vest & (np.abs(lap) < .45), ORANGE * .45); C = paint(C, vest & (np.abs(lap - .75) < .28), ORANGE * 1.35); C = paint(C, band | collar, WHITE); C = paint(C, front & (np.abs(dist - 1.9) < .20) | front & (np.abs(dist) < .14), NAVY * 1.4); C = paint(C, neck, SKIN * .8)
    B.grid(turn(P, np.array([0, 0, BELT]), 0, roll), worn(C, 20, .28))
    for s in (-1, 1):                                                                                              # the vest ends in a short flap on each shoulder
        n, m = 40, 110; v = np.linspace(0, 1, n)[:, None]; g = np.linspace(-1.62, 1.62, m)[None]; o = 5.0 * np.sin(v * 1.42); P = xyz([s * (4.6 + o * np.cos(g * .60)), .2 + (1.6 + 3.5 * v) * np.sin(g) * .98, 59.0 - .7 * v - 2.2 * v ** 2.4 - .9 * np.abs(g) * v + .16 * np.sin(8 * g) * v + .5 * br], -1); e = np.minimum((1 - v) * 6.4, (1.62 - np.abs(g)) * 3.4); C = np.broadcast_to(BLUE, P.shape) * (1 + .12 * np.sin(8 * g))[..., None]; C = paint(C, e < 1.45, WHITE); C = paint(C, np.abs(e - 1.62) < .18, NAVY * 1.4); P = turn(P, np.array([0, 0, BELT]), 0, roll); C = worn(C, 50 + s, .24); B.grid(P, C, False); B.grid(P - (0, 0, .4), C * .45, False)


def belt(B):
    ph = np.linspace(0, TAU, 220, endpoint=False)[None]; z = np.linspace(-1, 1, 40)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); f = .10 * np.sin(4 * z + 3 * np.sin(2 * ph)); P = xyz([(6.45 + (.95 + f) * k) * np.cos(ph), (4.6 + (.95 + f) * k) * np.sin(ph), BELT + 2.1 * z], -1); C = np.broadcast_to(NAVY * 1.5, P.shape) * (1 + 1.6 * f)[..., None]; C = paint(C, np.abs(z + .05) * np.ones_like(ph) < .17, WHITE); C = paint(C, np.abs(z - .80) * np.ones_like(ph) < .09, BLUE * 1.3); B.grid(P, worn(C, 30, .20))


def arm(B, s, S, wrist, pole, aim, curl, up, t):
    """A wide orange sleeve that hangs down from the lower arm, a blue cuff, and a black wrist guard with a white band."""
    v, P, D = limb(S, wrist, pole, 11.8, 11.0); m = 60; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .845; w = v[j][:, None]; flow = math.sin(TAU * 2 * t - 1 + s); T = P[-1] - P[-4]; T /= np.linalg.norm(T); flat = math.sqrt(max(0, 1 - T[2] ** 2)); r = np.interp(w, (0, .12, .35, .52, .66, .78, .845), (3.0, 3.2, 2.9, 2.8, 3.2, 3.8, 4.2))
    f = .08 * np.sin(w * 46 + 1.8 * np.sin(th + s)) * np.exp(-((w - .52) / .14) ** 2) + .045 * np.sin(w * 26 + 2 * th + 2 * s) + .065 * np.sin(5 * th + 5 * w + .4 * flow) * np.clip(w * 3 - 1.4, 0, 1); C = np.broadcast_to(ORANGE, (len(w), m, 3)) * (1 + 2.2 * f)[..., None]; C = paint(C, np.broadcast_to(w > .775, C.shape[:2]), BLUE * .95); C = paint(C, np.broadcast_to(np.abs(w - .772) < .008, C.shape[:2]), NAVY * 1.5); C = paint(C, np.broadcast_to(w > .836, C.shape[:2]), BLUE * 1.7)
    def hang(Q, c, g): z = Q[..., 2] - c[:, None, 2]; Q[..., 2] += np.where(z < 0, z * g, 0); Q[..., 1] += np.where(z < 0, -z * g * .10 * flow, 0); return Q
    g = 2.6 * flat * ease((w - .42) / .38); B.tube(P[j], r * (1 + f), worn(C, 40 + s, .24), m); q = B.V[-1].reshape(-1, m, 3); B.V[-1] = hang(q, np.concatenate([P[j][:1], P[j], P[j][-1:]]), np.concatenate([g[:1], g, g[-1:]])).reshape(-1, 3)
    i = v > .60; w = v[i]; C = np.where(((w > .87) & (w < .985))[:, None], BLACK * 1.4, SKIN); C = np.where((np.abs(w - .925) < .018)[:, None], WHITE * .95, C); B.tube(P[i], np.interp(w, (.6, .865, .875, .98, 1), (1.7, 1.6, 1.95, 1.75, 1.4)), C, 18); hand(B, s, P[-1] + T * .1, aim, curl, up, SKIN)


def sword(B, t, br):
    """A straight sword in a flat lacquered scabbard, across the back from the right shoulder to the left hip and well away from the head, with a red tassel.
    The wide side lies on the back. Fittings are aged bronze: knob, guard with wings to the blade, mouth, two bands with rings, a long tip."""
    top, tip = np.array((-25.6, 7.4, 72.4 + .5 * br)), np.array((15.6, 7.9, 32.4 + .3 * br)); d = tip - top; L = np.linalg.norm(d); d /= L; at = lambda x: top + d * x; g = np.cross(d, (0, 1., 0)); g /= np.linalg.norm(g); ref = ('carried', g); m = 28; th = np.linspace(0, TAU, m, endpoint=False)[None]
    def part(x0, x1, u, r, C, flat, seed=95, k=.30): B.tube([at(x0 + (x1 - x0) * q) for q in u], r, worn(np.broadcast_to(C, (len(u), m, 3)) * 1., seed, k), m, flat, ref)
    rim = lambda u: (1 + .55 * (np.abs(np.cos(th)) > .93) - .35 * np.abs(np.sin(th)) ** 6) * np.ones_like(u)                                                          # worn bright edges
    u = np.linspace(0, 1, 26); w = u[:, None]; part(-.4, 2.4, u, np.interp(w, (0, .12, .35, .6, .82, 1), (.15, .95, 1.55, 1.65, 1.15, .80)) * (1 + .10 * np.abs(np.cos(2 * th))), BRONZE * (rim(w) * (1 - .45 * (np.abs(w - .72) < .07)))[..., None], .62)      # the knob
    u = np.linspace(0, 1, 90); w = u[:, None]; cord = np.maximum(np.sin(w * 40 + 2 * th), np.sin(w * 40 - 2 * th)); part(2.2, 10.4, u, np.interp(w, (0, .3, .55, 1), (.88, 1.08, 1.08, .92)) * (1 + .07 * cord), PURPLE * (.62 + 1.0 * np.clip(cord, 0, 1))[..., None], .70, 93, .2)
    u = np.linspace(-1, 1, 44); a = np.abs(u); P = [at(11.0 + 1.5 * q ** 2.2) + g * 3.7 * k for k, q in zip(u, a)]; r = np.interp(a, (0, .22, .5, .82, .95, 1), (1.25, 1.05, .72, .95, .70, .10)); C = BRONZE * (1 + .5 * (np.abs(np.sin(th)) > .9) - .4 * (np.abs(a[:, None] - .30) < .05))[..., None]; B.tube(P, r, worn(C, 94, .3), m, .85, ('carried', d))      # the guard
    n = 150; u = np.linspace(0, 1, n); w = u[:, None]; metal = (w < .055) | (np.abs(w - .20) < .017) | (np.abs(w - .44) < .017) | (w > .885); line = (np.abs(w - .068) < .006) | (np.abs(w - .872) < .006) | (np.abs(np.abs(w - .20) - .024) < .005) | (np.abs(np.abs(w - .44) - .024) < .005); lacquer = np.array((.040, .030, .036)) * (1 + 2.6 * np.exp(-((np.sin(th) + .45) / .22) ** 2) + .5 * noise((n, m), (22, 6), 92))[..., None]
    C = np.where(metal[..., None], BRONZE * (rim(w) * (1 + .25 * np.sin(w * 260) * (w > .885)))[..., None], lacquer); C = np.where(line[..., None], BRONZE * .35, C); part(12.0, L, u, 1.62 * (1 + .13 * metal) * np.interp(w, (0, .8, .96, 1), (1, .86, .74, .20)), C, .50)
    for x in (.20, .44): c = at(12 + (L - 12) * x) + g * -2.3; q = np.linspace(0, TAU, 17); B.tube([c + d * .75 * math.cos(k) + g * .75 * math.sin(k) for k in q], .24, BRONZE * 1.1, 7, 1., ('carried', (0, 1., 0)))
    s = lambda lag: math.sin(TAU * 2 * t - lag); v = np.linspace(0, 1, 30); x0 = at(-.6); B.tube(xyz([x0[0] + .5 * s(.4) * v, x0[1] + .2 * v, x0[2] - 6.4 * v], -1), .24, WHITE * .8, 7); x1 = x0 + (.5 * s(.4), .2, -6.4); B.ball(x1, (.62, .62, .70), BRONZE * 1.2, 10); Q = np.random.default_rng(3).random((22, 4))
    for i, q in enumerate(Q): a = i * 2.4; o = .95 * math.sqrt(q[0]); B.tube(xyz([x1[0] + o * math.cos(a) * np.sin(v * 1.7) + 1.3 * s(1.2 + .4 * q[1]) * v ** 1.5, x1[1] + o * math.sin(a) * np.sin(v * 1.7), x1[2] - .3 - (9.8 + 1.6 * q[2]) * v], -1),   .36 * (1 - .5 * v), RED * (.7 + .7 * q[3]), 6)


KNOT = np.random.default_rng(8).random((170, 5))


def head(B, at, yaw, nod, blink, t):
    """A calm bearded face; the hair is combed up to a knot with a cord and a gold pin."""
    G = Body(); man_face(G, SKIN, HAIR * .8, blink); sw = lambda lag: math.sin(TAU * 2 * t - lag); T0 = np.array((0, 1.3, 6.1))
    for s in (-1, 1): G.ball((s * 3.25, .35, -.35), (.42, .85, 1.25), SKIN * .82, 12)
    line = lambda a: np.interp(np.abs(a), (0, .45, .72, .92, 1.08, 1.30, 1.55, 1.9, 2.4, math.pi), (3.5, 3.4, 2.9, 1.9, .4, -1.7, .9, -1.6, -3.2, -3.6)); shell = lambda a, z, o: xyz([np.sin(a) * (3.25 + o) * np.sqrt(np.clip(1 - ((z - .2) / (5.35 + o)) ** 2, .02, 1)), .35 - np.cos(a) * (3.85 + o) * np.sqrt(np.clip(1 - ((z - .2) / (5.35 + o)) ** 2, .02, 1)), z], -1)
    n, m = 90, 260; a = np.linspace(-math.pi, math.pi, m, endpoint=False)[None]; v = np.linspace(0, 1, n)[:, None]; z = 5.45 + (line(a) - 5.45) * v; g = strands(a * 1.6, 1.5 * v); G.grid(shell(a, z, .02 + .08 * g + .14 * np.sin(math.pi * v) ** .6), HAIR * (1 + .42 * g)[..., None])
    v = np.linspace(0, 1, 16)
    for i, q in enumerate(KNOT[:130]):                                                                              # fine combed hair, from the hairline up to the knot
        a = -math.pi + TAU * (i + q[0]) / 130; z = line(a) - .15 + (5.5 - line(a)) * v ** .85; G.tube(shell(a + .10 * (q[1] - .5) * np.sin(v * 3), z, .12 + .22 * q[2]), np.interp(v, (0, .15, 1), (.06, .26, .20)) * (.7 + .6 * q[3]), HAIR * (.6 + 1.5 * q[4] ** 1.6), 6)
    G.tube([T0 + (0, 0, -.9), T0, T0 + (0, .1, .8)], (1.75, 1.55, 1.45), BLACK * 1.6, 20, 1., ('carried', (1, 0, 0)))
    for i, q in enumerate(KNOT[130:]):                                                                              # the knot: hair that goes up, over and back
        a = i * 2.4; o = 1.45 * math.sqrt(q[0]); u = np.linspace(0, 1, 14); G.tube(xyz([math.cos(a) * o * (1 + .55 * np.sin(u * 3)), 1.4 + math.sin(a) * o * (1 + .55 * np.sin(u * 3)) + .35 * u, 6.6 + 2.8 * np.sin(u * 1.6) - .5 * o * u], -1), np.interp(u, (0, .5, 1), (.42, .52, .25)), HAIR * (.7 + 1.3 * q[4]), 7)
    G.tube([(-5.2, 1.5, 6.9), (-1, 1.4, 7.0), (4.4, 1.3, 7.1), (5.3, 1.3, 7.2)], (.22, .42, .44, .70), GOLD * 1.15, 9)
    v = np.linspace(0, 1, 18); Q = np.random.default_rng(12).random((74, 5))                                       # the beard along the jaw, longest at the chin
    for i, q in enumerate(Q):
        a = (i / 73 - .5) * 2.1; long = 5.2 * math.exp(-(a / .36) ** 2) + .5; x, y = 2.75 * math.sin(a), -.1 - 3.25 * math.cos(a); G.tube(xyz([x * (1 - .55 * v) + (.4 * sw(1.1 + q[0]) * v ** 2 + .35 * (q[1] - .5) * v), y - .45 * np.sin(v * 2.2) + .25 * v, -3.5 + .75 * abs(a) - (.8 + long * (.72 + .4 * q[2])) * v], -1), np.interp(v, (0, .3, 1), (.20, .27, .03)), HAIR * (.6 + 1.2 * q[3]), 6)
    for s in (-1, 1):
        for q in Q[:9]: G.tube(xyz([s * (.25 + 1.75 * v), -3.95 + .75 * v ** 1.5 - .1 * q[0], -1.75 - .15 * q[1] - (1.7 + .7 * q[2]) * v ** 1.7], -1), np.interp(v, (0, .4, 1), (.16, .22, .03)), HAIR * (.6 + q[3]), 6)
    for V, C, F in zip(G.V, G.C, G.F): c, s = math.cos(nod), math.sin(nod); V = np.stack([V[:, 0], c * V[:, 1] - s * V[:, 2], s * V[:, 1] + c * V[:, 2]], -1); B.V.append(turn(V * 1.04, np.zeros(3), yaw) + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = f / FRAMES; B = Body(); br = .5 - .5 * math.cos(TAU * 2 * t); up = float(ease((f - 9) / 10) * ease((42 - f) / 10)); stroke = up * math.sin(TAU * 4 * t); roll = .012 * math.sin(TAU * t)
    robe(B, t, br); chest(B, br, roll); belt(B); b0 = len(B.V); sword(B, t, br); at = np.array([0, 0, BELT])
    for i in range(b0, len(B.V)): B.V[i] = turn(B.V[i], at, 0, roll)
    for s in (-1, 1):
        S = turn(np.array([[s * 7.9, .2, 55.4 + .4 * br]]), at, 0, roll)[0]; idle = .35 * math.sin(TAU * 2 * t - .5 + s * .4)
        if s < 0: arm(B, s, S, np.array((-11.6 + .4 * idle, -2.2 + .4 * idle, 36.2 + .4 * br)), np.array((-.45, 1, 0)), np.array((-.05, -.20, -1.)), .32 + .05 * idle, np.array((-1., -.25, 0)), t)
        else: arm(B, s, S, lerp((4.9, -11.6, 41.4 + .4 * br), (3.6, -9.6, 55.2 + .9 * stroke), up) + np.array((1.6, -1.8, 0)) * math.sin(math.pi * up), lerp((1, .7, -.3), (1, -.1, -.9), up), lerp((-.62, -.75, .05), (-.45, .30, .84), up), lerp(.50, .42 + .10 * stroke, up), lerp((.45, -.45, .75), (.35, -.95, .1), up), t)
    top = turn(np.array([[0, -.3, 61.0 + .5 * br]]), at, 0, roll)[0]; B.tube([top - (0, -.3, 3), top + (0, -.3, 3)], (2.3, 2.1), SKIN * .8, 14); head(B, top + (0, -.7, 4.9), .05 * math.sin(TAU * t), -.13 + .025 * math.sin(TAU * 2 * t) - .03 * up, f in (5, 6, 30, 31), t); return B


render(RID, person, SIZE, FOOT, FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.4)
