"""Picture and checks of a person: the new frames next to the original. "art draft" and "art render" start it in Blender, for numpy.
argv: JSON{old: original sprite, new: folder with frame_*.png or a sprite, out, dirs, frames, per, density, ref: foot of the original, foot, zoom, narrow, all}"""
import json, struct, sys, zlib
from pathlib import Path
import numpy as np

J = json.loads(sys.argv[sys.argv.index('--') + 1])
K, PER, FOOT, REF = J['density'], J['per'], J['foot'], J['ref']
GREY = (100, 97, 92)


def sprite(p):
    b = Path(p).read_bytes()
    W, H, _, _, n, nc, dirs, _ = struct.unpack_from('<2H2h4H', b, 4)
    pal = np.frombuffer(b, np.uint8, nc * 3, 32).reshape(-1, 3)
    t = 32 + nc * 3

    def frame(i):
        q = t + 8 * n + struct.unpack_from('<I', b, t + 8 * i)[0]
        w, h, ox, oy = struct.unpack_from('<2H2h', b, q)
        q, x, a = q + 8, 0, np.zeros((h * w, 4), np.uint8)
        while x < w * h:
            c, al = b[q], b[q + 1]
            q += 2
            if al:
                a[x:x + c, :3] = pal[np.frombuffer(b, np.uint8, c, q)]
                a[x:x + c, 3] = al
                q += c
            x += c
        out = np.zeros((max(H, oy + h), max(W, ox + w), 4), np.uint8)
        out[oy:oy + h, ox:ox + w] = a.reshape(h, w, 4)
        return out
    return n, max(dirs, 1), frame


def png(p):
    b = Path(p).read_bytes()
    q, d = 8, b''
    while q < len(b):
        l, = struct.unpack_from('>I', b, q)
        kind = b[q + 4:q + 8]
        if kind == b'IHDR':
            w, h = struct.unpack_from('>II', b, q + 8)
        if kind == b'IDAT':
            d += b[q + 8:q + 8 + l]
        q += 12 + l
    return np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, -1)[:, 1:].reshape(h, w, 4)


def write(p, a):
    h, w = a.shape[:2]
    k = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    rows = np.concatenate([np.zeros((h, 1), np.uint8), a.clip(0, 255).astype(np.uint8).reshape(h, -1)], 1)
    Path(p).write_bytes(b'\x89PNG\r\n\x1a\n' + k(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + k(b'IDAT', zlib.compress(rows.tobytes(), 6)) + k(b'IEND', b''))


def cell(f, x, y, size):
    """One frame on grey, clipped to the cell."""
    c = np.zeros((*size, 3)) + GREY
    h, w = f.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, size[1]), min(y + h, size[0])
    if x1 > x0 and y1 > y0:
        g = f[y0 - y:y1 - y, x0 - x:x1 - x].astype(float)
        a = g[..., 3:] / 255
        c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - a) + g[..., :3] * a
    return c


big = lambda a, k: a.repeat(k, 0).repeat(k, 1)
body = lambda f: (f[..., 3] > 200) & (f[..., :3].max(-1) > 9)       # without the ground shadow


def extent(f, foot, k):
    ys, xs = np.nonzero(body(f))
    return np.array([(xs[ys > ys.max() - 6 * k].mean() + .5) / k - foot[0], (ys.max() + 1) / k - foot[1], ys.min() / k - foot[1]])


def tone(frames):
    p = np.concatenate([f[body(f)][:, :3] for f in frames]).astype(float)
    return p.mean(0), p.std() / p.mean()


n0, d0, old_frame = sprite(J['old'])
per0 = n0 // d0
old = {d: old_frame(d * d0 // 8 * per0) for d in J['dirs']}
moment = {(d, f): old_frame(d * d0 // 8 * per0 + f * per0 // PER) for d in J['dirs'] for f in J['frames']}      # the same moment of the action
new = (lambda i: png(f"{J['new']}/frame_{i:03}.png")) if Path(J['new']).is_dir() else sprite(J['new'])[2]
got = {(d, f): new(d * PER + f) for d in J['dirs'] for f in J['frames']}

# the picture: the original in the first row, then one row for each frame; a draft of an action shows the original at the same moment above each row
Z = J['zoom']
h, w = next(iter(got.values())).shape[:2]
w = min(w, int((FOOT[0] + 26) * K)) if J['narrow'] and len(J['dirs']) > 1 else w
row = lambda pick, k, x=0, y=0: np.concatenate([cell(big(pick(d), k), x, y, (h, w)) for d in J['dirs']], 1)
at = round((FOOT[0] - REF[0]) * K), round((FOOT[1] - REF[1]) * K)
rows = [row(lambda d: old[d], K, *at)] if J['narrow'] else []
for f in J['frames']:
    rows += ([] if J['narrow'] else [row(lambda d: moment[d, f], K, *at)]) + [row(lambda d: got[d, f], 1)]
write(J['out'], big(np.concatenate(rows), Z))

m = np.mean([extent(g, FOOT, K) - extent(moment[i], REF, 1) for i, g in got.items()], 0)
print('place, new minus old in pixels of the original: foot x %.1f, foot y %.1f, top %.1f' % tuple(m), '' if np.abs(m).max() < 3 else '<- too far, change the model')
(a, ca), (b, cb) = tone(moment.values()), tone(got.values())
print('colour: old', a.round(), 'contrast %.2f, new' % ca, b.round(), 'contrast %.2f' % cb, '' if np.abs(a - b).max() < 14 else '<- change GAIN and GAMMA in the script')
if J['all']:
    for d in (0, 3, 6) if len(J['dirs']) > 1 else (0,):
        F = [new(d * PER + f).astype(float) for f in range(PER)]
        s = np.array([np.abs(F[f] - F[f - 1]).mean() for f in range(PER)])      # s[0] is the step from the last frame to the first
        print(f'movement, direction {d}: mean {s.mean():.2f}, largest {s.max():.2f} at frame {s.argmax()}, last to first {s[0]:.2f}', '' if s[0] < 2.5 * np.median(s) + .3 else '<- the loop jumps at its end')
