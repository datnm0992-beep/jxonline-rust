"""The banks of the canals: a wall of worn stone blocks with a paved top, a bank of rough rock, and the dim picture of the wall
in the water, as own models. No pixel of the original art is used. From the original files come only the footprint, the cut into
pieces, and the mean colour, contrast and transparency.
  blender -b --factory-startup --python-exit-code 1 -P he-ti.py -- OUT_FOLDER RESOURCE_ID [samples]
It writes OUT_FOLDER/<resource id>/frame_*.png, the input of "art png"."""
import runpy, sys, zlib
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from build3d import *

argv = sys.argv[sys.argv.index('--') + 1:]
OUT[0], RID, SAMPLES = Path(argv[0]).resolve(), argv[1], int(argv[2]) if len(argv) > 2 else 24
sys.argv = ['art', 'list']; A = runpy.run_path(str(ART / 'art'), run_name='lib'); SRC = A['load'](A['original'](A['res'](RID))); FR = [SRC['frame'](k) for k in range(SRC['n'])]
R = np.random.default_rng(zlib.crc32(RID.encode())); AX = 'b' if RID.endswith('-45') else 'a'; g = None
MAT.update(block=material('block', .95, .38, .55, 1.5, moss=.20, streak=.2, dirt=.75, crack=.2), rock=material('rock', .95, .36, .6, 1.8, moss=.12, streak=.35, dirt=.6, crack=.35))
WARM, COLD, ROCK = map(np.array, ((.215, .165, .135), (.250, .195, .150) if AX == 'b' else (.185, .160, .140), (.200, .178, .162))); GREEN = np.array((.150, .152, .112))      # the side away from the sun gets lighter stones
at = (lambda u, v, z: (-v, u, z)) if AX == 'b' else (lambda u, v, z: (-u, v, z))      # u: along the bank from the near corner. v: into the land. z: up


def rows(lo, hi, size):
    x = lo
    while x < hi - .5:
        w = min(R.uniform(*size), hi - x); w = hi - x if hi - x - w < size[0] * .5 else w; yield x, x + w; x += w


def stone(place, x0, x1, y0, y1, col, deep=1.9, gap=.7):
    """A worn block. place(x, y, d) gives the point for x and y on the face, d in front of it."""
    x0, x1, y0, y1 = x0 + gap, x1 - gap, y0 + gap, y1 - gap; c = min(R.uniform(1.2, 2.6), (y1 - y0) * .2, (x1 - x0) * .18); q = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    q = [(x + R.uniform(-1, 1), y + R.uniform(-.8, .8)) for x, y in q]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; kx, ky = max(.4, 1 - 3.2 / (x1 - x0)), max(.4, 1 - 3.2 / (y1 - y0)); d = deep * R.uniform(.65, 1.3); tip = R.uniform(-.35, .35, 2)
    V = [at(*place(x, y, -3)) for x, y in q] + [at(*place(x, y, .3)) for x, y in q] + [at(*place(mx + (x - mx) * kx, my + (y - my) * ky, d + tip[0] * (x - mx) / 9 + tip[1] * (y - my) / 9)) for x, y in q]
    col = np.array(col) * R.choice((.6, .85, 1.05, 1.35), p=(.2, .3, .3, .2)) * R.uniform(.94, 1.06, 3); col = GREEN * R.uniform(.7, 1.1) if R.random() < .035 else col
    g.add('block', V, [(8 * k + i, 8 * k + (i + 1) % 8, 8 * k + 8 + (i + 1) % 8, 8 * k + 8 + i) for k in (0, 1) for i in range(8)] + [tuple(range(16, 24))], col)


L, TOP, LOW = 101, 125, 114                                   # the pieces stand 101 apart, so the pattern ends where the next one starts


def cap():
    a, b, c, d = -6, L - 5, -3, 45; box = np.array([(x, y, z) for z in (LOW + 1, TOP - 1.2) for x, y in ((a + 1, c + 1), (b, c + 1), (b, d), (a + 1, d))], float); g.add('dark', [at(*p) for p in box], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], (.030, .026, .023))
    for v0, v1 in rows(c, d, (10, 14)):
        for u0, u1 in rows(a, b, (13, 26)): stone(lambda x, y, k: (x, y, TOP - 1.4 + k), u0, u1, v0, v1, WARM * 1.05, 1.7, .8)
    for u0, u1 in rows(a, b, (12, 22)): stone(lambda x, y, k: (x, c + 1 - k, y), u0, u1, LOW, TOP - .5, WARM * .85, 1.2, .5)
    for v0, v1 in rows(c, d, (10, 16)): stone(lambda x, y, k: (a + 1 - k, x, y), v0, v1, LOW, TOP - .5, WARM * .85, 1.2, .5)


def wall():
    V = [(u, v, z) for z in (-2, LOW + 1) for u, v in ((0, 0), (L - 3, 0), (L - 3, 12), (0, 12))]; g.add('dark', [at(*p) for p in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], (.022, .020, .018))
    for z0, z1 in rows(-1, LOW, (13, 17)):
        for u0, u1 in rows(9, L - 2, (11, 21)): stone(lambda x, y, k: (x, -k, y), u0, u1, z0, z1, COLD)
    for z0, z1 in rows(-2, LOW, (9, 19)):                     # a pier at every joint
        stone(lambda x, y, k: (x, -2.2 - k, y), -1, 9.5, z0, z1, WARM * .95, 1.4, .4); stone(lambda x, y, k: (-1 - k, x, y), -3, 11.5, z0, z1, WARM * .8, 1.2, .4)


def noise(x, y, size):                                       # smooth random hills between -1 and 1
    G = R.uniform(-1, 1, (40, 40)); x, y = x / size + 9, y / size + 9; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); q = lambda m, n: G[m % 40, n % 40]
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b


def cliff(place, x0, x1, y0, y1, size, shade=1., deep=1.):
    """A sheet of split rock: big tilted faces with cracks between them, thin layers, pale veins and rust. place(x, y, d) as in stone()."""
    n, m = max(3, int((x1 - x0) / .8)), max(3, int((y1 - y0) / .8)); y, x = np.mgrid[y0:y1:m * 1j, x0:x1:n * 1j]; wx, wy = x + 3.5 * noise(x, y, 13) + 1.2 * noise(x, y, 4), y + 3.5 * noise(x, y, 13) + 1.2 * noise(x, y, 4)
    P = np.array([(a, b) for a in np.arange(x0 - size, x1 + size, size) for b in np.arange(y0 - size, y1 + size, size * 1.25)]) + R.uniform(-.42, .42, (1, 2)) * size; P = P + R.uniform(-.42, .42, P.shape) * size
    q = lambda a, b: ((a * .82 + b * .57) * 1.15) ** 2 + ((b * .82 - a * .57) * .80) ** 2; D = np.sqrt(np.stack([q(wx - a, wy - b) for a, b in P])); k = D.argmin(0); s = np.sort(D, 0); gap = s[1] - s[0]
    tilt = R.uniform(-.13, .13, (len(P), 2)); lift = R.uniform(-1.6, 1.6, len(P)); turn = R.uniform(-.5, 1.1, len(P))[k]; layer = (wx * np.sin(turn) + wy * np.cos(turn) + 2.5 * noise(x, y, 9)) / R.uniform(3.2, 6., len(P))[k]; saw = layer % 1
    d = lift[k] + tilt[k, 0] * (wx - P[k, 0]) + tilt[k, 1] * (wy - P[k, 1]) + .9 * saw + .5 * noise(x, y, 3) - 3.6 * np.exp(-(gap / 1.7) ** 2); d = np.clip(d, -4, 3) * deep
    c = ROCK * (shade * R.uniform(.72, 1.28, len(P))[k] * (1 + .16 * noise(x, y, 6)) * (.68 + .55 * saw) * (1 - .72 * np.exp(-(gap / 1.3) ** 2)))[..., None]; mix = lambda c, w, col: c * (1 - w[..., None]) + np.array(col) * w[..., None]
    rust = np.clip(noise(x, y, 26) * 1.6 - .15, 0, 1) * np.clip(noise(x, y, 7) + .6, 0, 1); c = mix(c, .45 * rust, (.235, .150, .105)); c = mix(c, .4 * np.clip(noise(x, y, 19) * 1.8 - .5, 0, 1), GREEN * .9)
    vein = (np.abs(saw - .5) < .13) * np.clip(noise(x, y, 11) * 3 - .6, 0, 1) * (gap > 1.2); c = mix(c, .75 * vein, (.60, .575, .52)); V = [at(*place(a, b, e)) for a, b, e in zip(x.ravel(), y.ravel(), d.ravel())]
    g.add('rock', V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)], c.reshape(-1, 3))


def crag(body):
    """The rough bank: a long edge of rock, and under it the wall. The near end shows its small side."""
    e, lo, hi, w = 1.5, 119, 133, 11                          # the edge: e is how much it stands out
    def over(x, s, d): r = 4.; h = hi - lo - r; f = s - h; return (x, -e - d, lo + s) if f < 0 else (x, -e + r - (r + d) * math.cos(f / r), hi - r + (r + d) * math.sin(f / r)) if f < r * 1.57 else (x, -e + r + f - r * 1.57, hi + d)
    cliff(over, -1.5, 108.5, 0, hi - lo - 4 + 6.3 + w, 13, 1.08, .7); cliff(lambda x, y, d: (-1.5 - d, x, y), -e, w, lo, hi - 1, 9, 1.5, .5)
    box = lambda a, b, c, d, z0, z1: g.add('dark', [at(*p) for p in [(u, v, z) for z in (z0, z1) for u, v in ((a, c), (b, c), (b, d), (a, d))]], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], (.030, .027, .024)); box(1, 107, 2, w, lo - 1, hi - 4)
    if not body: return
    box(3, 106, 7, w, 2, lo); cliff(lambda x, y, d: (x, 1.5 - d, y), 6, 107.5, 0, lo + 2, 25)
    cliff(lambda x, y, d: (x, -.5 - d, y), 0, 8.5, -1, lo + 1, 11, .95, .7); cliff(lambda x, y, d: (-d, x, y), -.5, w, -1, lo + 1, 11, 1.35, .7); cliff(lambda x, y, d: (x, -d, y), 99.5, 108, 1, lo + 1, 11, .8, .6)      # a pier at both ends


def ripple(k, wall_):                                         # the wall upside down in moving water
    w, h = FR[k][:2]; r = np.random.default_rng(1000 + k); src = FR[k][4]; px = np.array([p if p else (0, 0, 0, 0) for p in src], float); vis = px[px[:, 3] > 60]; mean, spread, alpha = vis[:, :3].mean(0), vis[:, :3].std(), np.median(vis[:, 3])
    y, x = np.mgrid[0:h, 0:w] + .5; q = r.uniform(0, 6, 8); wob = 2.6 * np.sin(y * .52 + x * .10 + q[0]) + 1.7 * np.sin(y * .83 - x * .17 + q[1]) + 1.4 * np.sin(x * .33 + y * .21 + q[2]); hob = 3.2 * noise(x, y, 9) + 1.8 * noise(x, y, 3.5)
    up = AX == 'b'; edge = (lambda x: 49 - x * .5) if up else (lambda x: x * .5 + 1); d = y - edge(x) + hob; H, W = wall_.shape[:2]; X = np.clip(x + wob + (41 if up else 1), 0, W - 1).astype(int); foot = (lambda x: 181 - (x - 50) * .5) if up else (lambda x: 181 - (98.5 - x) * .5); Y = np.clip(foot(X + .5) - 3 - np.clip(d, 0, 101) * .93, 0, H - 1).astype(int)
    s = wall_[Y, X]; c = np.where(s[..., 3:] > 128, s[..., :3], 30.); n = 0
    for i in (-2, -1, 0, 1, 2): n = n + np.roll(c, i, 1) / 5
    lum = n.mean(-1); lum = (lum - lum.mean()) / lum.std(); shine = np.sin(y * .9 + 2.4 * np.sin(x * .16 + q[5]) + q[6]) * np.sin(x * .12 + y * .07 + q[7]); lum = lum * .75 + .55 * shine; c = mean * (1 + (lum / max(lum.std(), .1) * spread / mean.mean() * .7)[..., None])
    m = np.clip(d * .9 + .5, 0, 1) * np.clip((101 + 3 * noise(x, y, 6) - d) * .9, 0, 1) * np.clip((x + wob * .6 + 1) * .9, 0, 1) * np.clip((w - 2.5 - x + wob * .6) * .9, 0, 1); fine = (np.random.default_rng(5).random((h, w)) < .003) * 35
    x0, y0 = FR[k][2:4]; save(RID, k, np.pad(np.concatenate([np.clip(c + fine[..., None], 0, 255), (m * alpha)[..., None]], -1), ((y0, 0), (x0, 0), (0, 0))), *SRC['size'])


rough = '1014' in RID; ORG[:] = [110.5, 176] if rough else [50, 181] if AX == 'b' else [98.5, 181]; raw = OUT[0] / 'raw'; raw.mkdir(parents=True, exist_ok=True)
for k in range(4):                                            # four pieces, each with other stones
    g = Batch(f'f{k}')
    if rough: crag(k > 1)
    else: cap(); k < 2 and wall()
    g.out()
W, H = max(f[0] for f in FR[:4]), max(f[1] for f in FR[:4]) + 2; setup(W, H, SAMPLES); P = []; out, OUT[0] = OUT[0], raw
for k in range(4):
    for name, L_ in GROUPS.items():                            # the other pieces must not throw a shadow on this one
        for q in L_: q.hide_render = name != f'f{k}'
    P.append(shot(f'{RID}-{k}', W, H, show=(f'f{k}',), sharp=.75, grain=.045))
OUT[0] = out; o = np.concatenate([[p for p in f[4] if p and p[3] > 200] for f in FR[:4]]).astype(float)[:, :3]; n = np.concatenate([i[i[..., 3] > 200][:, :3] for i in P]); gam = float(np.clip((o.std() / o.mean()) / (n.std() / n.mean()), .75, 1.35)); f = lambda x: 255 * (np.clip(x, 0, 255) / 255) ** gam; gain = o.mean(0) / f(n).mean(0); print('TONE', RID, 'old', o.mean(0).round(), 'raw', n.mean(0).round(), 'gamma', round(gam, 2), 'gain', gain.round(2))
for i in P: i[..., :3] = np.clip(f(i[..., :3]) * gain, 0, 255)
for k, i in enumerate(P): dy = 0 if rough or k < 2 else 2; save(RID, k, cut(i, 0, dy, *FR[k][:2]), *SRC['size'])
for k in range(4, SRC['n']): ripple(k, P[k % 2])
