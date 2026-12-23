"""Pack frames into one SPR (palette of 256, one alpha per run). Runs in Blender, which brings numpy.
Frames are f_*.npy from stage.py, or *.png from an artist, in name order.
argv: OUT FOLDER JSON{w, h, cx, cy, n, dirs, interval, margin, boxes, fixed}
boxes are the frame boxes of the original. A new frame is never smaller, and with "fixed" its top left corner must stay."""
import glob, json, struct, sys
import numpy as np

out, src, job = sys.argv[sys.argv.index('--') + 1:]
J = json.loads(job)
W, H, N = J['w'], J['h'], J['n']


def read_png(p):
    import bpy
    im = bpy.data.images.load(p)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return (a.reshape(h, w, 4)[::-1] * 255).round().astype(np.uint8)


files = sorted(glob.glob(src + '/f_*.npy'))
if files:
    I = [np.load(f) for f in files]
    for i in I:
        assert not i[H:, :, 3].any() and not i[:, W:, 3].any(), f'the drawing goes outside the {W}x{H} canvas'
    I = [i[:H, :W] for i in I]
else:
    files = sorted(glob.glob(src + '/*.png'))
    I = [read_png(f) for f in files]
    for f, i in zip(files, I):
        assert i.shape[:2] == (H, W), f'{f} is {i.shape[1]}x{i.shape[0]}, it must be {W}x{H}'
assert len(I) == N, f'{len(I)} frames in {src}, it must be {N}'

# palette: k-means on visible pixels
g = np.random.default_rng(1)
px = np.concatenate([i[i[..., 3] > 8] for i in I]).astype(np.float32)
assert len(px), 'all frames are empty'
_, same, count = np.unique((px[:, :3].astype(int) >> 3) @ (1024, 32, 1), return_inverse=True, return_counts=True)
w = px[:, 3] / np.sqrt(count[same])   # a small area, such as a belt, must keep its colour next to a large shadow
X = px[g.choice(len(px), 40000, p=w / w.sum()), :3]
C = X[g.choice(len(X), 256, False)].copy()


def near(a, C):
    o = np.empty(len(a), np.int64)
    for k in range(0, len(a), 20000):
        b = a[k:k + 20000]
        o[k:k + 20000] = ((b * b).sum(1)[:, None] - 2 * b @ C.T + (C * C).sum(1)).argmin(1)
    return o


for _ in range(14):
    n = near(X, C)
    for k in range(256):
        m = n == k
        C[k] = X[m].mean(0) if m.any() else X[g.integers(len(X))]
C = C.round().clip(0, 255)
cube = np.stack(np.meshgrid(*[np.arange(64) * 4 + 2] * 3, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
lut = near(cube, C.astype(np.float32)).astype(np.uint8)

B, T, off = [], [], 0
for fi, i in enumerate(I):
    a = (i[..., 3].astype(int) + 4) // 8 * 8
    a = np.where(a < 8, 0, np.minimum(a, 255))
    if a.any():
        ys, xs = np.nonzero(a)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        if J['margin']:
            assert y0 > 0 and x0 > 0 and y1 < H and x1 < W, 'a frame touches the canvas edge; make the canvas larger'
    else:
        y0, y1, x0, x1 = 0, 1, 0, 1
    if J.get('boxes'):
        bx0, by0, bx1, by1 = J['boxes'][fi]
        x0, y0, x1, y1 = (min(x0, bx0), min(y0, by0), max(x1, bx1), max(y1, by1)) if a.any() else (bx0, by0, bx1, by1)
        assert not J['fixed'] or (x0, y0) == (bx0, by0), f'frame {fi} grows to the left or up, so the piece would move on the map'
    a = a[y0:y1, x0:x1]
    q = i[y0:y1, x0:x1, :3].astype(int) >> 2
    idx = lut[q[..., 0] * 4096 + q[..., 1] * 64 + q[..., 2]]
    b = bytearray(struct.pack('<2H2h', x1 - x0, y1 - y0, x0, y0))
    for ra, ri in zip(a, idx):
        cut = np.flatnonzero(np.diff(ra)) + 1
        e = [0, *cut.tolist(), len(ra)]
        for s, t in zip(e, e[1:]):
            v = int(ra[s])
            while s < t:
                n = min(255, t - s)
                b += bytes((n, v))
                if v:
                    b += ri[s:s + n].tobytes()
                s += n
    T.append((off, len(b)))
    off += len(b)
    B.append(bytes(b))
head = b'SPR\0' + struct.pack('<2H2h4H', W, H, J['cx'], J['cy'], N, 256, J['dirs'], J['interval']) + bytes(12)
open(out, 'wb').write(head + C.astype(np.uint8).tobytes() + b''.join(struct.pack('<II', *t) for t in T) + b''.join(B))
print('packed', N, 'frames,', off, 'bytes')
