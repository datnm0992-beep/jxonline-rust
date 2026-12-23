"""Phong Tuyet Bang Thien (338), v2: a fall of round snow flowers. Original model, no pixels from the game.
The cloud has the size of the original in each part of the time: 200 wide, it starts 280 above the ground and lands in a ring of the same width."""
from stage import *
bg.inputs[0].default_value = (.45, .55, 1, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (.86, .90, 1); o.data.energy *= .5
material('star', 0, .5, .42)
WHITE, PALE, BLUE = map(np.array, ((.46, .56, 1), (.12, .19, 1), (.05, .09, .90)))
N = 215; R = np.random.default_rng(21); Q = R.random((N, 9)); SPEED = 16 + 8 * Q[:, 0]; RAD = 104 * np.sqrt(Q[:, 2]); ANG = TAU * Q[:, 3]; TOP = np.minimum(288 + 40 * (Q[:, 4] - .5), (288 - RAD * np.sin(ANG) * .5) / .8660254)     # not above the top of the original
CLOCK = np.linspace(0, 40, 801); drop = lambda t, v: v * t * (.34 + .66 * np.clip(t / 17, 0, 1))      # slow at first, then faster
LAND = np.array([np.interp(h, drop(CLOCK, v), CLOCK) for v, h in zip(SPEED, TOP)]); START = np.where(Q[:, 1] < .14, -1.5 + 1.5 * Q[:, 1] / .14, (38.5 - LAND) * (Q[:, 1] - .14) / .86)
SIZE = np.where(np.arange(N) % 19 == 0, 8.6 + 1.8 * Q[:, 5], np.where(np.arange(N) % 4 == 0, 4.5 + 1.8 * Q[:, 5], 2.7 + 1.7 * Q[:, 5]))


def pattern(kind):
    """One flower, radius 1, a little open like a cup. Four kinds: six round petals, a plum flower, a double flower and eight small petals."""
    V, F, C = [], [], []; rings = np.array([.30, .62, .88, 1.]); a = np.arange(16) * TAU / 16
    for count, size, wide, turn, lift, notch in (((6, 1., .36, 0, .0, 0),), ((5, 1., .43, 0, .0, .14),), ((6, 1., .37, 0, .0, .06), (6, .62, .24, TAU / 12, .10, 0)), ((8, 1., .28, 0, .0, 0),))[kind]:
        for j in range(count):
            t = turn + TAU * j / count; d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); k = len(V); far = 1 - notch * np.exp(-(np.angle(np.exp(1j * a)) / .38) ** 2); L = [(.56, 0.)] + [(.56 + .44 * r * math.cos(q) * (far[i] if r > .7 else 1), wide * r * math.sin(q) * (1 + .18 * math.cos(q))) for r in rings for i, q in enumerate(a)]
            for i, (x, y) in enumerate(L): p = (d * x + n * y) * size; r = 0 if i == 0 else rings[(i - 1) // 16]; tone = np.clip(1.15 * (x - .12), 0, 1) * .75 + .25 * r ** 3; V.append((*p, lift + .03 * (j % 2) + .15 * x ** 2 * size - .10 * (y / wide) ** 2)); C.append(PALE * 1.7 if r == 1 else WHITE * (1 - tone) + PALE * tone if tone < .8 else PALE * (1.8 - tone) + BLUE * (tone - .8) * 2)
            F += [(k, k + 1 + i, k + 1 + (i + 1) % 16) for i in range(16)] + [(k + 1 + 16 * r + i, k + 17 + 16 * r + i, k + 17 + 16 * r + (i + 1) % 16, k + 1 + 16 * r + (i + 1) % 16) for r in range(3) for i in range(16)]
    k = len(V)          # the round middle
    for r, z in ((.19, .08), (.15, .19), (.07, .25)): V += [(r * math.cos(q), r * math.sin(q), z + (.1 if kind == 2 else 0)) for q in a]; C += [WHITE * 1.5] * 16
    F += [(k + 16 * r + i, k + 16 * r + (i + 1) % 16, k + 16 * r + 16 + (i + 1) % 16, k + 16 * r + 16 + i) for r in range(2) for i in range(16)] + [tuple(k + 32 + i for i in range(16))]
    return np.array(V), F, np.array(C)


KIND = [pattern(k) for k in range(4)]


def place(f):
    t = f - START; fall = drop(t, SPEED); z = np.maximum(TOP - fall, 1.0); late = np.clip((fall - TOP) / SPEED, 0, 9); on = np.clip((t + .6) / 1.6, 0, 1) * np.clip(1 - late / 2.6, 0, 1); sway = 5 * np.sin(.35 * t + TAU * Q[:, 6]); return on, late, np.stack([RAD * np.cos(ANG) + sway, RAD * np.sin(ANG) + sway * .5, z], -1)


def build(f):
    b = Batch(); on, late, P = place(f)
    for i in range(N):
        if on[i] < .05: continue
        V, F, C = KIND[i % 4]; r = SIZE[i] * on[i]; a = TAU * Q[i, 7] + (.10 + .10 * Q[i, 8]) * f * (1 if i % 2 else -1); x, y = V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a), V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a); air = float(np.clip((P[i, 2] - 1) / 30, 0, 1)); tx, ty = .34 * math.sin(.30 * f + 9 * Q[i, 6]) * air, (.46 + .30 * math.cos(.26 * f + 7 * Q[i, 8])) * air      # in the air the flower looks at the viewer, on the ground it lies flat
        b.add(P[i] + np.stack([x, y, x * tx + y * ty + V[:, 2]], -1) * r, F, C)
    b.out('star', 'star')


def flames(f, yaw):
    """A soft halo for the large stars, thin streaks of cold air, and fine grains between the stars."""
    on, late, P = place(f); heat = np.zeros((CW * DEN,) * 2); big = SIZE > 4; splat(heat, project(P[big], yaw), project(P[big] + (0, 0, 9), yaw), SIZE[big] * DEN * .38, on[big] * .10); emb = np.zeros_like(heat); G = P[::2] * np.array([.92, .92, 1]) + np.stack([7 * np.sin(5 * ANG[::2]), 6 * np.cos(3 * ANG[::2]), 9 * np.sin(7 * ANG[::2])], -1); G[:, 2] = np.maximum(G[:, 2], 1); splat(emb, project(G, yaw), project(G + (0, 0, 3), yaw), np.full(len(G), .42 * DEN), on[::2] * .75); return heat, emb


run(build, flames)
