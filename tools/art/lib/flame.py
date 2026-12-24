"""Real fire for skill effects: a heat field made of many small streaks, then torn into tongues and threads by a noise that moves up with the fire.
  T = Tongues(seed); heat = T.tear(heat, up)      up: pixels of the game that the noise has moved. One canvas height is one full loop."""
from stage import *


def cloud(seed, sx, sy, n):
    """Smooth noise from 0 to 1 that repeats at the edges. sx, sy: the size of one spot in sprite pixels."""
    k = np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))); fx, fy = np.fft.fftfreq(n)[None], np.fft.fftfreq(n)[:, None]; g = np.fft.ifft2(k * np.exp(-2 * (math.pi ** 2) * ((fx * sx) ** 2 + (fy * sy) ** 2))).real; g = (g - g.mean()) / g.std(); return .5 + .5 * np.tanh(.8 * g)


class Tongues:
    def __init__(s, seed=1, wide=3.2, warp=5.0, deep=1.0):
        n = CW * DEN; w = wide * DEN; s.n, s.warp, s.deep = n, warp * DEN, deep; r = lambda a: 1 - np.abs(2 * a - 1)      # r: bright ridges, the threads in a flame
        s.push = cloud(seed, w * 1.5, w * 2.6, n) - .5; s.big = cloud(seed + 1, w, w * 2.8, n); s.fine = .6 * r(cloud(seed + 2, w * .45, w * 1.5, n)) + .4 * r(cloud(seed + 3, w * .22, w * .8, n))
        s.y, s.x = np.mgrid[0:n, 0:n]

    def tear(s, heat, up):
        k = int(round(up * DEN)); m = lambda a, q=1.: np.roll(a, -int(k * q) if q != 1 else -k, 0); d = (m(s.push) * 2 * s.warp).astype(int); h = heat[s.y, np.clip(s.x + d, 0, s.n - 1)]
        cut = .62 - .62 * np.clip(h / 1.1, 0, 1); body = np.clip((m(s.big) - cut * s.deep) * 1.9, 0, 1.1); return h * body * (.26 + 1.35 * m(s.fine) ** 1.9)
