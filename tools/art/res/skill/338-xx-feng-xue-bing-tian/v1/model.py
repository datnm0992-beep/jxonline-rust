"""Phong Tuyet Bang Thien (338), v1: a fall of snow stars. Original model, no pixels from the game.
The cloud has the size of the original in each part of the time: 200 wide, it starts 280 above the ground and lands in a ring of the same width."""
from stage import *
bg.inputs[0].default_value = (.45, .55, 1, 1); bg.inputs[1].default_value = .5
for o in sc.objects:
    if o.type == 'LIGHT': o.data.color = (.86, .90, 1); o.data.energy *= .5
material('star', 0, .5, .62)
WHITE, PALE, BLUE = map(np.array, ((.50, .60, 1), (.17, .25, 1), (.08, .13, .95)))
N = 330; R = np.random.default_rng(21); Q = R.random((N, 9)); SPEED = 16 + 8 * Q[:, 0]; RAD = 104 * np.sqrt(Q[:, 2]); ANG = TAU * Q[:, 3]; TOP = np.minimum(288 + 40 * (Q[:, 4] - .5), (288 - RAD * np.sin(ANG) * .5) / .8660254)     # not above the top of the original
CLOCK = np.linspace(0, 40, 801); drop = lambda t, v: v * t * (.34 + .66 * np.clip(t / 17, 0, 1))      # slow at first, then faster
LAND = np.array([np.interp(h, drop(CLOCK, v), CLOCK) for v, h in zip(SPEED, TOP)]); START = np.where(Q[:, 1] < .14, -1.5 + 1.5 * Q[:, 1] / .14, (38.5 - LAND) * (Q[:, 1] - .14) / .86)
SIZE = np.where(np.arange(N) % 19 == 0, 10 + 2 * Q[:, 5], np.where(np.arange(N) % 4 == 0, 5.0 + 2 * Q[:, 5], 2.4 + 1.9 * Q[:, 5]))


def pattern(kind):
    """One star in the plane, radius 1. Four kinds: needles, ferns, plates and split tips."""
    V, F, C = [], [], []

    def bar(a, b, w0, w1, c0, c1):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); k = len(V); V.extend([a - n * w0, a + n * w0, b + n * w1, b - n * w1]); F.append((k, k + 1, k + 2, k + 3)); C.extend([c0, c0, c1, c1])
    for j in range(6):
        t = j * TAU / 6; d = np.array([math.cos(t), math.sin(t)]); n = np.array([-d[1], d[0]]); bar(d * 0, d, .090, .042, WHITE, PALE)
        for r, l in (((.42, .22), (.66, .20)), ((.30, .20), (.46, .27), (.62, .24), (.78, .14)), ((.36, .16), (.80, .13)), ((.55, .14), (.74, .30)))[kind]:
            for s in (-1, 1): bar(d * r, d * (r + l * .62) + n * s * l * .80, .050, .026, WHITE, BLUE)
        if kind == 2: e = np.array([math.cos(t + TAU / 6), math.sin(t + TAU / 6)]); bar(d * .40, e * .40, .045, .045, PALE, PALE); bar(d * .22, e * .22, .04, .04, WHITE, WHITE)
        if kind == 3: bar(d * .96, d * 1.0 + n * .12, .03, .02, WHITE, PALE); bar(d * .96, d * 1.0 - n * .12, .03, .02, WHITE, PALE)
    return np.array(V), F, np.array(C)


KIND = [pattern(k) for k in range(4)]


def place(f):
    t = f - START; fall = drop(t, SPEED); z = np.maximum(TOP - fall, 1.0); late = np.clip((fall - TOP) / SPEED, 0, 9); on = np.clip((t + .6) / 1.6, 0, 1) * np.clip(1 - late / 2.6, 0, 1); sway = 5 * np.sin(.35 * t + TAU * Q[:, 6]); return on, late, np.stack([RAD * np.cos(ANG) + sway, RAD * np.sin(ANG) + sway * .5, z], -1)


def build(f):
    b = Batch(); on, late, P = place(f)
    for i in range(N):
        if on[i] < .05: continue
        V, F, C = KIND[i % 4]; r = SIZE[i] * on[i]; a = TAU * Q[i, 7] + (.10 + .10 * Q[i, 8]) * f * (1 if i % 2 else -1); x, y = V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a), V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a); tx, ty = .38 * math.sin(.30 * f + 9 * Q[i, 6]) * (late[i] == 0), .30 * math.cos(.26 * f + 7 * Q[i, 8]) * (late[i] == 0); wide = 1.3 if SIZE[i] < 4 else 1.0
        for dz in (0, .35): b.add(P[i] + np.stack([x, y, x * tx + y * ty + dz], -1) * r * np.array([wide, wide, 1]), F, C if dz else C * .7)
    b.out('star', 'star', False)


def flames(f, yaw):
    """A soft halo for the large stars, thin streaks of cold air, and fine grains between the stars."""
    on, late, P = place(f); heat = np.zeros((CW * DEN,) * 2); big = SIZE > 4; splat(heat, project(P[big], yaw), project(P[big] + (0, 0, 9), yaw), SIZE[big] * DEN * .38, on[big] * .10); emb = np.zeros_like(heat); G = P[::2] * np.array([.92, .92, 1]) + np.stack([7 * np.sin(5 * ANG[::2]), 6 * np.cos(3 * ANG[::2]), 9 * np.sin(7 * ANG[::2])], -1); G[:, 2] = np.maximum(G[:, 2], 1); splat(emb, project(G, yaw), project(G + (0, 0, 3), yaw), np.full(len(G), .42 * DEN), on[::2] * .75); return heat, emb


run(build, flames)
