"""The old brick yard behind the gate: 11 diamond tiles of worn herringbone bricks. No pixel of the original art is used.
From the original file come only the place of the kerbs, the outline of the tile and the mean colour.
  blender -b --factory-startup --python-exit-code 1 -P dao-lu.py -- OUT_FOLDER
It writes OUT_FOLDER/dao-lu-005/frame_*.png, the input of "art png"."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
import numpy as np
import build3d
build3d.OUT[0] = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib')
RID, W, H, SS, N = 'dao-lu-005', 256, 128, 4, 20        # N cells on one side of a tile; a brick is 2 x 1 cells
# the kerbs of each frame: a = upper left, b = upper right, c = lower right, d = lower left
KERB = ['', 'bd', 'd', 'ac', 'a', 'ab', 'b', 'c', 'ad', 'bc', 'cd']
R = np.random.default_rng(5)


def noise(u, v, n, seed):          # smooth noise that repeats after one tile, so the tiles join
    g = np.random.default_rng(seed).random((n, n)); x, y = u * n, v * n; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, h = x - i, y - j; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    at = lambda a, b: g[a % n, b % n]
    return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - h) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * h


def fbm(u, v, n, seed, k=4): return sum(noise(u, v, n * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(k)) / (1 - .5 ** k)


def bricks(u, v):
    """Height, tone and joint of the floor. u and v run along the two sides of the tile."""
    wob = .15; x = u * N + wob * (noise(u, v, 40, 1) - .5) * 2; y = v * N + wob * (noise(u, v, 40, 2) - .5) * 2
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); k = (i - j) % 4; fx, fy = x - i, y - j; flat = k < 2
    bi, bj = np.where(k == 1, i - 1, i) % N, np.where(k == 2, j - 1, j) % N
    l = np.where(flat, fx + (k == 1), fy + (k == 2)); w = np.where(flat, fy, fx); gap = np.minimum(np.minimum(l, 2 - l), np.minimum(w, 1 - w))
    t = R_TONE[bi, bj]; worn = fbm(u, v, 6, 20); joint = np.clip(gap / (.07 + .26 * worn ** 2), 0, 1); joint = joint * joint * (3 - 2 * joint)
    chip = np.clip((fbm(u, v, 44, 30, 2) - .60) * 7, 0, 1) * (gap < .36); crack = np.clip(1 - np.abs(noise(u, v, 26, 31) - .5) / .035, 0, 1) * R_BROKE[bi, bj]; tilt = (l - 1) * R_TILT[bi, bj, 0] + (w - .5) * R_TILT[bi, bj, 1]
    h = joint * (1 + .22 * tilt + .30 * (R_TILT[bi, bj, 2])) - .55 * chip - .7 * crack - .5 * R_BROKE[bi, bj] * (noise(u, v, 18, 32) > .5) + .22 * fbm(u, v, 64, 40, 3)
    return h, t, joint * (1 - .6 * chip) * (1 - .7 * crack)


R_TONE = R.normal(1, .065, (N, N)); R_TONE[R.random((N, N)) < .05] *= .84; R_BROKE = R.random((N, N)) < .13; R_TILT = R.normal(0, 1, (N, N, 3)).clip(-1.6, 1.6)


def tile(kerbs):
    y, x = np.mgrid[0:H * SS, 0:W * SS]; x = (x + .5) / SS; y = (y + .5) / SS
    u, v = (x + 2 * (y - H / 2)) / W, (x - 2 * (y - H / 2)) / W        # u goes down right, v goes up right
    h, t, joint = bricks(u, v); damp = fbm(u, v, 3, 50); dust = fbm(u, v, 5, 60); moss = np.clip((fbm(u, v, 7, 70) - .56) * 6, 0, 1) * (1 - .75 * joint)
    earth = np.clip((fbm(u, v, 11, 60, 5) - .46) * 3.2, 0, 1) * (.55 + .45 * fbm(u, v, 40, 65, 3)); grime = np.clip((fbm(u, v, 13, 50, 4) - .48) * 3, 0, 1); mix = lambda c, to, k: c * (1 - k[..., None]) + np.array(to) * k[..., None]
    base = np.stack([t * c for c in (.98, .96, .96)], -1); base = mix(base, (.50, .45, .37), 1 - joint)      # earth fills the joints
    base = mix(base, (1.10, .93, .68), .42 * earth); base = base * (1 - .20 * grime * (1 - earth))[..., None]; base = mix(base, (.55, .62, .38), .45 * moss)
    base = base * (1 + .16 * (fbm(u, v, 60, 66, 3) - .5) * 2)[..., None]; h = h * (1 - .35 * earth)          # the earth hides the edges of the bricks
    for k in kerbs:                                        # a row of long worn stones on the edge
        d, s = {'a': (u, v), 'b': (1 - v, u), 'c': (1 - u, v), 'd': (v, u)}[k]; low = k in 'cd'; wide = .052; n = 9; q = s * n + .30 * (noise(s, s * 0, 30, 80) - .5); i = np.floor(q).astype(int) % n; f = q - np.floor(q)
        e = d + .026 * (noise(s, d, 34, 81) - .5) + .022 * np.clip((noise(s, d * 0, 13, 84) - .62) * 5, 0, 1); on = np.clip((wide - e) / .006, 0, 1); gap = np.clip(np.minimum(f, 1 - f) / .035, 0, 1); tone = np.random.default_rng(90).normal(.92, .13, n)[i]
        face = np.clip((.020 - e) / .006, 0, 1) if low else np.clip((e - .040) / .006, 0, 1)        # the side of the kerb that the light does not reach
        col = np.stack([tone * c for c in (.97, .95, .92)], -1) * (.42 + .58 * gap)[..., None] * (1 - .52 * face)[..., None] * ((.62 + .76 * fbm(u, v, 40, 82, 3)) * (1 - .30 * earth))[..., None]
        shade = 1 - .38 * np.clip(1 - (d - wide) / .030, 0, 1) * (d >= wide) * (not low); base = base * shade[..., None]; base = base * (1 - on[..., None]) + col * on[..., None]; h = h * (1 - on) + (1.5 + .5 * gap + .4 * fbm(u, v, 50, 83, 3)) * on
    gy, gx = np.gradient(h); light = np.clip(1 - (gx * 1.0 + gy * 1.3) * 1.15, .5, 1.45)          # the light comes from the upper left
    im = base * light[..., None] * (1 + .05 * R.normal(0, 1, h.shape))[..., None]
    return im.reshape(H, SS, W, SS, 3).mean((1, 3))


def main():
    src = A['load'](A['original'](A['res'](RID))); ims, want, masks = [], [], []
    for f in range(src['n']):
        w, h, ox, oy, px = src['frame'](f); a = np.zeros((H, W, 4)); a[oy:oy + h, ox:ox + w] = np.array([p or (0, 0, 0, 0) for p in px], float).reshape(h, w, 4); masks.append(a[..., 3]); want.append(a)
        ims.append(tile(KERB[f]))
    d = lambda f, k: np.abs(want[f][..., :3] - want[0][..., :3]).mean(-1); y, x = np.mgrid[0:H, 0:W]; u, v = (x + 2 * (y - H / 2)) / W, (x - 2 * (y - H / 2)) / W
    for f in range(src['n']): m = masks[f] > 200; print('EDGE', f, KERB[f], {k: int(d(f, k)[m & (e < .05) & (e > .015) & (g > .1) & (g < .9)].mean()) for k, e, g in (('a', u, v), ('b', 1 - v, u), ('c', 1 - u, v), ('d', v, u))}, int(m.sum()))
    m = masks[0] > 200; o = want[0][m][:, :3]; g = ims[0][m]; lo, lg = o.mean(0), g.mean(0); gam = np.clip((o.std() / o.mean()) / (g.std() / g.mean()), .78, 1.25); k = lo / ((g / lg.mean()) ** gam).mean(0); print('TONE old', lo.round(), 'contrast', round(o.std() / o.mean(), 3), 'raw', round(g.std() / g.mean(), 3))
    for f, im in enumerate(ims): a = np.zeros((H, W, 4)); a[..., :3] = np.clip((im / lg.mean()) ** gam * k, 0, 255); a[..., 3] = masks[f]; build3d.save(RID, f, a, W, H)


main()
