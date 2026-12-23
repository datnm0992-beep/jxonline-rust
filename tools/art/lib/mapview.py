"""Draws a part of a map from the game files, as the client places it. No game, no server. "art map" starts it in Blender, for numpy.
argv: JSON{data, map, out, swaps: [[game path, new sprite]], find: game path or "", at: [x, y] or null, size: [w, h]}
It writes old.png and new.png. All sprites are the original ones, apart from the swaps in new.png."""
import json, os, re, struct, sys, zlib
from pathlib import Path
import numpy as np

J = json.loads(sys.argv[sys.argv.index('--') + 1]); D = Path(J['data']); M = Path(J['map']); OUT = Path(J['out'])
DIRS = {}
def locate(k):      # the game ignores upper and lower case; look only into the folders that are needed
    p = D
    for part in k.split('/'):
        if p not in DIRS: DIRS[p] = {e.name.lower(): p / e.name for e in os.scandir(p)} if p.is_dir() else {}
        p = DIRS[p].get(part)
        if p is None: return None
    return p
def key(n): return re.sub('/+','/',n.replace('\\','/')).strip('/').lower()
OVER={}
C={}
def spr(n):
    k=key(n)
    if k in C:return C[k]
    p=OVER.get(k) or locate(k); C[k]=dec(Path(p).read_bytes()) if p else None
    return C[k]
class Frames:       # decodes a frame when it is needed
    def __init__(s, b, pal, t, n): s.b, s.pal, s.t, s.base, s.got = b, pal, t, t + 8 * n, {}
    def __getitem__(s, i):
        if i in s.got: return s.got[i]
        b = s.b; o, l = struct.unpack_from('<II', b, s.t + 8 * i); q = s.base + o; w, h, ox, oy = struct.unpack_from('<2H2h', b, q); q += 8; e = s.base + o + l; x = 0; a = np.zeros((h * w, 4), np.uint8)
        while q < e and x < w * h:
            c, al = b[q], b[q + 1]; q += 2
            if al: a[x:x + c, :3] = s.pal[np.frombuffer(b, np.uint8, c, q)]; a[x:x + c, 3] = al; q += c
            x += c
        s.got[i] = ox, oy, a.reshape(h, w, 4); return s.got[i]
def dec(b):
    W, H, cx, cy, n, nc, dirs, iv = struct.unpack_from('<2H2h4H', b, 4); t = 32 + nc * 3
    return dict(W=W, H=H, cx=cx, cy=cy, n=n, dirs=dirs, iv=iv, f=Frames(b, np.frombuffer(b, np.uint8, nc * 3, 32).reshape(-1, 3), t, n))
def sec(d,i):
    n=struct.unpack_from('<I',d)[0]; o,l=struct.unpack_from('<II',d,4+i*8); return d[4+n*8+o:4+n*8+o+l]
def nm(b): return b.split(b'\0')[0].decode('gb18030','replace')
def regions():
    out={}
    for v in M.iterdir():
        m=re.match(r'v_(\d+)$',v.name.lower())
        if m:
            for f in v.iterdir():
                g=re.match(r'(\d+)_region_c\.dat$',f.name.lower())
                if g: out[int(g[1]),int(m[1])]=f
    return out
def bios(d):
    b=sec(d,5)
    if len(b)<16:return []
    nb=struct.unpack_from('<I',b)[0]; na=struct.unpack_from('<H',b,10)[0]; o=[]
    for i in range(nb):
        r=b[16+i*228:16+(i+1)*228]
        if len(r)<228:break
        p=struct.unpack_from('<I',r)[0]; im=struct.unpack_from('<3i',r,4); fr,=struct.unpack_from('<H',r,188); sp,order=struct.unpack_from('<2H',r,192)
        o1=struct.unpack_from('<3i',r,196); o2=struct.unpack_from('<3i',r,208); fd=sp==0; s=im if fd else o1
        o.append(dict(name=nm(r[56:184]),frame=fr,x=s[0],y=(s[1]>>1)-((s[2]*887)>>10),foot=o1[1]*.5 if not p&0x300 else (o1[1]+o2[1])*.25,order=order,above=i>=nb-na,fd=fd))
    return o
def covers(d):
    g=sec(d,4); o=[]
    if len(g)<12:return o
    _,n,off=struct.unpack_from('<3I',g)
    for i in range(n):
        r=g[off+i*146:off+(i+1)*146]
        if len(r)<146:break
        x,y=struct.unpack_from('<2i',r); o.append(dict(name=nm(r[8:136]),frame=struct.unpack_from('<H',r,140)[0],x=x,y=y>>1,z=(r[143],struct.unpack_from('<h',r,144)[0],y)))
    return o
def blit(c,a,x,y):
    H,W=c.shape[:2]; h,w=a.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x0>=x1 or y0>=y1:return
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32); al=s[...,3:]/255; t=c[y0:y1,x0:x1]; t[...]=s[...,:3]*al+t*(1-al)
def render(X0,Y0,W,H,reg=None):
    reg=reg or regions(); c=np.zeros((H,W,3),np.float32); B=[];Cv=[]
    for (rx,ry),f in reg.items():
        if rx*512>X0+W+512 or rx*512+1024<X0 or ry*512>Y0+H+512 or ry*512+1024<Y0:continue
        d=f.read_bytes(); g=sec(d,4); n=struct.unpack_from('<I',g)[0] if len(g)>=12 else 0; p=12
        for _ in range(n):
            h,v,fr,l=struct.unpack_from('<4H',g,p); s=spr(nm(g[p+8:p+8+l])); p+=8+l
            if s and fr<s['n']: ox,oy,a=s['f'][fr]; blit(c,a,rx*512+h*32+ox-X0,ry*512+v*32+oy-Y0)
        Cv+=covers(d);B+=bios(d)
    for o in sorted(Cv,key=lambda o:o['z']):
        s=spr(o['name'])
        if s: ox,oy,a=s['f'][o['frame'] if o['frame']<s['n'] else 0]; blit(c,a,o['x']-X0,o['y']-Y0)
    for o in sorted(B,key=lambda o:(o['above'],o['order'] if o['above'] else 0,o['foot'])):
        s=spr(o['name'])
        if not s:continue
        ox,oy,a=s['f'][o['frame'] if o['frame']<s['n'] else 0]; x,y=o['x'],o['y']
        if not o['fd']:
            cx,cy=(s['cx'],s['cy']) if s['cx'] or s['cy'] else ((160,192) if s['W']>160 else (0,0)); x+=ox-cx;y+=oy-cy
        blit(c,a,x-X0,y-Y0)
    return c
def png(p, a):
    a = np.clip(a, 0, 255).astype(np.uint8); h, w, _ = a.shape; ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    Path(p).write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(), 6)) + ch(b'IEND', b''))


reg = regions(); W, H = J['size']
if J['at']: cx, cy = J['at']
else:
    k = key(J['find']); hit = [(o['x'], o['y']) for f in reg.values() for o in bios(f.read_bytes()) + covers(f.read_bytes()) if key(o['name']) == k]
    assert hit, 'this map does not use the sprite'
    s = spr(J['find']); x0, y0 = min(hit); near = [p for p in hit if abs(p[0] - x0) < 700 and abs(p[1] - y0) < 700]
    cx, cy = (x0 + max(p[0] for p in near) + s['W']) // 2, (min(p[1] for p in near) + max(p[1] for p in near) + s['H']) // 2
    print('PLACE', cx, cy, len(hit), 'pieces on this map')
box = cx - W // 2, cy - H // 2, W, H; png(OUT / 'old.png', render(*box, reg))
for path, new in J['swaps']: OVER[key(path)] = new
C.clear(); png(OUT / 'new.png', render(*box, reg))
