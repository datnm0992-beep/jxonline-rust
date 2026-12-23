"""Nhiep Hon Nguyet Anh (339), v1: the dark moon seal that glides over the ground. Original drawing, no pixels from the game.
The size is that of the original: 46 wide on the ground. It is a shadow: black and mostly clear, as in the original."""
from stage import *
from plate import *


def build(f): pass          # nothing stands on the ground: the seal is drawn in flames()


def flames(f, yaw):
    """The seal, seen on the ground. Each pixel is the mean of nine points, so that the thin lines stay clean. A soft wave of shadow runs around the edge."""
    turn = TAU * f / NF; emb = np.zeros((CW * DEN,) * 2)
    for u in (-1, 0, 1):
        for v in (-1, 0, 1): x = ((xx + .5 + u / 3) / DEN - RX) / 23; y = (RY - (yy + .5 + v / 3) / DEN) / 11.5; c, s = math.cos(turn), math.sin(turn); emb += seal(c * x + s * y, -s * x + c * y, .05) / 9
    x, y = ((xx + .5) / DEN - RX) / 23, (RY - (yy + .5) / DEN) / 11.5; r, a = np.hypot(x, y), np.arctan2(y, x); wave = .5 + .5 * np.sin(5 * a - turn * 5); rim = np.exp(-((r - 1.02 - .06 * wave) / .10) ** 2); return np.zeros_like(emb), np.clip(.27 * emb + .07 * np.clip((1 - r) / .05, 0, 1) + .11 * rim * wave, 0, .32)


run(build, flames)
