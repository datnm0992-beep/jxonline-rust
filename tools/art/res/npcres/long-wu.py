"""Long Ngũ (龙五), the swordsman, as an own model with twice the pixels of the original. One script makes all five actions. No pixel of the original art is used.
The original gives only the look to keep: a slim man in worn blue clothes with an open chest, a leather guard on the left shoulder with a strap under
the chest, a dark blue belt, wide trousers, brown boots, red brown hair tied up on the head, a sword in the right hand and the scabbard in the left.
  tools/art/art draft long-wu-st         a fast look next to the original; also long-wu-wlk, -at, -bat, -die
  tools/art/art render long-wu-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
ACTION = RID.rsplit('-', 1)[1]
GAMMA, GAIN = 1.80, (1.34, 1.30, 1.30)              # brings the mean colour to that of the original
BLUE, PALE, NAVY, WINE, CREAM = map(np.array, ((.112, .155, .205), (.170, .215, .262), (.012, .015, .070), (.150, .060, .062), (.520, .460, .370)))
SKIN, HAIR, BOOT, WOOD, STEEL, DARK = map(np.array, ((.520, .310, .190), (.120, .036, .030), (.250, .080, .028), (.230, .105, .058), (.400, .325, .310), (.050, .026, .024)))
LIFT = {'wlk': -5.5, 'at': 3}                          # brings the feet to the place of the original
UPPER, FORE, THIGH, SHIN = 16.2, 15.8, 25.8, 25.6
CHEST = np.array([(-2, 7.0, 5.2), (0, 6.7, 4.9), (4, 6.9, 5.2), (9, 8.1, 5.8), (14, 9.3, 6.2), (18, 9.2, 5.9), (21, 7.6, 4.8), (23, 4.9, 3.8), (25, 3.1, 3.1), (28, 2.6, 2.7)]).T
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)

# ---------- poses ----------
# All places are seen from the ground under the belt, before "yaw" turns the whole man. r = right, l = left; h = wrist, f = ankle.
STAND = dict(belt=(0, 0, 59.2), yaw=0, lean=(0, 0), chest=(0, 0, 0), head=(0, -.10), rh=(-13.6, -5, 50), sword=(-.66, -.42, -.66), lh=(14.2, -4, 49.5), sheath=(-.09, .84, .53),
             rf=(-6, 3.5, 4.6), rt=(-.65, 0), lf=(4.6, -7.5, 4.6), lt=(.12, 0), drop=0)
pose = lambda t, **k: (t, STAND | k)
KEYS = {
    'at': [pose(0),                                     # one whole turn on the foot, then a deep lunge with a wide cut
        pose(1.5, belt=(0, -4, 56), yaw=.5, lean=(.12, 0), chest=(.3, .05, 0), rh=(-6, -19, 66), sword=(-.5, -.8, -.1), lh=(14, -2, 58), sheath=(.3, .85, -.2), rf=(-7, 10, 6), rt=(-.5, .2), lf=(5, -12, 4.6)),
        pose(3, belt=(0, -3, 55), yaw=2.5, lean=(.1, 0), chest=(.2, 0, 0), rh=(-7, -14, 80), sword=(.35, -.9, .15), lh=(22, 1, 70), sheath=(.95, .2, -.1), rf=(-8, 3, 8), rt=(-.3, .4), lf=(4, -5, 4.6)),
        pose(4.5, belt=(0, 0, 59), yaw=3.8, lean=(.05, 0), chest=(.1, 0, 0), rh=(-9, -10, 85), sword=(.85, -.4, .25), lh=(25, 2, 75), sheath=(.97, -.1, .08), rf=(-9, -12, 24), rt=(-.2, .5), lf=(3, 0, 4.6)),
        pose(6.5, belt=(0, 0, 57), yaw=4.9, lean=(.1, 0), chest=(.15, .05, 0), rh=(3, -11, 86), sword=(.45, .25, .86), lh=(12, -13, 79), sheath=(.7, -.45, -.55), rf=(-7, -5, 8), rt=(-.3, -.2), lf=(4, 3, 4.6)),
        pose(9, belt=(0, 0, 55), yaw=TAU, lean=(.1, 0), chest=(0, .05, 0), rh=(-3, -12, 76), sword=(.25, -.05, .97), lh=(18, -8, 80), sheath=(-.35, 0, .93), rf=(-7, 4, 4.6), rt=(-.4, 0), lf=(6, -5, 6)),
        pose(10.5, belt=(0, -2, 50), yaw=TAU, lean=(.3, 0), chest=(.3, .1, 0), rh=(-2, -18, 64), sword=(.8, -.45, .4), lh=(16, -9, 60), sheath=(.9, .1, .35), rf=(-7, 13, 5), rt=(-.5, .15), lf=(7, -16, 5)),
        pose(11.5, belt=(0, -5, 45), yaw=TAU, lean=(.42, 0), chest=(-.4, .15, 0), rh=(-22, -18, 64), sword=(-.9, -.4, .08), lh=(15, -8, 53), sheath=(.5, .1, -.86), rf=(-8, 22, 6), rt=(-.7, .3), lf=(6, -21, 4.6)),
        pose(12.3, belt=(0, -6, 43), yaw=TAU, lean=(.42, 0), chest=(.05, .1, 0), rh=(-9, -21, 88), sword=(-.62, -.52, .58), lh=(16, -6, 52), sheath=(.2, .5, -.8), rf=(-8, 24, 6), rt=(-.7, .3), lf=(6, -22, 4.6)),
        pose(13.2, belt=(0, -6, 43), yaw=TAU, lean=(.40, 0), chest=(.4, .1, 0), rh=(5, -14, 91), sword=(.62, .5, .6), lh=(17, -4, 51), sheath=(0, .6, -.75), rf=(-8, 25, 6), rt=(-.7, .3), lf=(6, -22, 4.6)),
        pose(14.2, belt=(0, -5, 45), yaw=TAU, lean=(.34, 0), chest=(.5, .05, 0), rh=(8, 3, 84), sword=(.55, .78, .25), lh=(17, -3, 51), sheath=(0, .5, -.85), rf=(-8, 22, 6), rt=(-.7, .3), lf=(6, -20, 4.6)),
        pose(15.2, belt=(0, -2, 53), yaw=TAU, lean=(.16, 0), chest=(-.35, 0, 0), rh=(-17, 9, 64), sword=(-.45, .88, -.15), lh=(15, -3, 50), sheath=(0, .8, -.2), rf=(-7, 12, 5), rt=(-.65, .1), lf=(5, -13, 4.6)),
        pose(16, yaw=TAU)],
    'bat': [pose(0),                                    # he bends back, the sword flies up, the scabbard comes in front of the belly
        pose(1.2, belt=(.5, 2, 59), chest=(0, -.12, .05), head=(0, .1), rh=(-16, -12, 58), sword=(-.95, -.2, .2), lh=(12, -5, 54), sheath=(.5, .8, -.2)),
        pose(3.2, belt=(1, 4, 57.5), lean=(-.08, .03), chest=(-.1, -.36, .20), head=(.2, .28), rh=(-16, -13, 73), sword=(-.06, -.12, 1), lh=(6, -8, 62), sheath=(.55, -.15, -.83)),
        pose(4.8, belt=(1, 4, 57), lean=(-.08, .03), chest=(-.05, -.30, .17), head=(.15, .32), rh=(-16, -13, 70), sword=(-.2, -.2, .96), lh=(6, -9, 61), sheath=(.6, -.1, -.8)),
        pose(6.6, belt=(.4, 1.5, 58.6), chest=(0, -.08, .05), head=(0, .08), rh=(-15, -8, 57), sword=(-.9, -.35, -.2), lh=(12, -5, 53), sheath=(.45, .85, -.15)), pose(8)],
    'die': [pose(0, rh=(-14.5, -9, 58), sword=(-.6, -.5, .65), lh=(14, -5, 52), sheath=(.2, .97, -.05), chest=(0, -.12, 0)),      # the sword drops, he kneels, rises once more and falls on his face
        pose(1.2, belt=(0, 1, 50), lean=(.08, 0), chest=(0, .05, 0), head=(0, .25), rh=(-17, -7, 47), sword=(-.95, -.2, .1), lh=(16, -5, 46), sheath=(.25, .95, .1), rf=(-7, 13, 7), rt=(-.2, .7), lf=(5, -9, 4.6), drop=1),
        pose(2.4, belt=(0, 2, 33.5), lean=(.12, 0), chest=(0, .20, 0), head=(0, .32), rh=(-16, -8, 33), lh=(16, -6, 36), sheath=(.25, .92, .3), rf=(-7, 25, 8), rt=(0, 1.35), lf=(6, -10, 4.6), drop=1),
        pose(5, belt=(0, 2, 32.5), lean=(.14, 0), chest=(.05, .28, .04), head=(-.1, .42), rh=(-16, -9, 31), lh=(16, -7, 35), sheath=(.3, .92, .25), rf=(-7, 25, 8), rt=(0, 1.35), lf=(6, -10, 4.6), drop=1),
        pose(6, belt=(0, 0, 33.5), lean=(0, 0), chest=(.1, -.25, 0), head=(0, -.25), rh=(-22, -2, 48), lh=(23, -4, 58), sheath=(.5, .55, .67), rf=(-7, 24, 8), rt=(0, 1.35), lf=(6, 21, 8), lt=(0, 1.2), drop=1),
        pose(7, belt=(0, -2, 26), lean=(.95, 0), chest=(0, .15, 0), head=(.2, .1), rh=(-19, -27, 25), lh=(21, -16, 33), sheath=(.25, .2, .95), rf=(-7, 24, 9), rt=(0, 1.5), lf=(7, 23, 10), lt=(0, 1.5), drop=1),
        pose(7.8, belt=(0, 1, 8), lean=(1.50, 0), chest=(0, .02, 0), head=(.9, -.15), rh=(-19, -31, 3.5), lh=(20, -15, 6), sheath=(.25, .2, .93), rf=(-6, 27, 20), rt=(0, 2.5), lf=(8, 22, 24), lt=(0, 2.6), drop=1),
        pose(8.2, belt=(0, 1, 8.8), lean=(1.47, 0), chest=(0, .02, 0), head=(.9, -.15), rh=(-19, -31, 4), lh=(20, -15, 6.5), sheath=(.3, .2, .93), rf=(-6, 28, 17), rt=(0, 2.3), lf=(8, 23, 22), lt=(0, 2.5), drop=1),
        pose(9, belt=(0, 1, 8), lean=(1.50, 0), chest=(0, .02, 0), head=(.9, -.15), rh=(-19, -31, 3.5), lh=(20, -15, 6), sheath=(.28, .2, .93), rf=(-6, 28, 15), rt=(0, 2.2), lf=(8, 23, 21), lt=(0, 2.4), drop=1)]}
for time, k in KEYS['at']:                       # he turns to his right, hops a little in the turn and stays further back in the lunge
    move = np.array([0, np.interp(time, (9, 11.5, 14.2, 16), (0, 14, 14, 0)), np.interp(time, (1.5, 4.5, 7, 9), (0, 6, 8, 0))]); k['yaw'] = -k['yaw']
    for n in ('belt', 'rh', 'lh', 'rf', 'lf'): k[n] = np.array(k[n], float) + move
LONG = {'at': 16, 'bat': 8, 'die': 9}            # length in frames of the original


def pose_at(t):
    """The pose at t from 0 to 1."""
    if ACTION in KEYS: return between(KEYS[ACTION], t * LONG[ACTION])
    p = TAU * t; s = lambda k, lag=0.: math.sin(k * p - lag); q = {k: np.array(v, float) for k, v in STAND.items()}
    if ACTION == 'wlk':
        c = math.cos(p); q |= dict(belt=np.array([.7 * s(1), -.5, 60.0 - .9 * math.cos(2 * p)]), lean=np.array([.07, .025 * s(1)]), chest=np.array([.16 * c, .02, 0]), head=np.array([-.12 * c, -.10 + .02 * s(2)]), rh=np.array([-16., -4 - 9 * c, 52 + 2.5 * abs(c)]), lh=np.array([15., -2 + 5.5 * c, 50 + 1.5 * c]), sheath=np.array([.05, .9, .34 + .42 * c]))
        for k, h in (('l', 0), ('r', math.pi)):
            c, w = math.cos(p + h), math.sin(p + h); a = .18 - .44 * c; q[k + 'f'] = np.array([4.2 if k == 'l' else -4.2, -1 - 12.5 * c, 4.6 + 5.5 * max(0, -w) + 8.5 * max(0, math.sin(a))]); q[k + 't'] = np.array([.08 if k == 'l' else -.08, a])
        return q
    look = float(ease((t - .20) / .12) * ease((.80 - t) / .13)); lift = float(ease((t - .30) / .14) * ease((.76 - t) / .16)); br = .5 - .5 * math.cos(2 * p)       # standing: he breathes, shifts his weight, looks aside and weighs the sword in his hand
    q['belt'] += (.7 * s(1), .2 * s(2), .35 * s(2) - .2); q['lean'] = np.array([0, .012 * s(1)]); q['chest'] = np.array([-.10 * look, -.03 * br, -.03 * s(1)]); q['head'] = np.array([-.55 * look + .06 * s(1), -.10 + .03 * s(2) + .05 * lift])
    q['rh'] += (-.5 * lift, -3.5 * lift, .5 * br + 4.5 * lift); q['sword'] += (-.10 * lift + .015 * s(3), -.16 * lift, .30 * lift + .02 * s(2)); q['lh'] += (.2 * s(1), .5 * s(2, 1), .5 * br); q['sheath'] += (0, 0, .035 * s(2, .8)); return q


class Man:
    """The joints of one pose."""
    def __init__(s, t):
        q = s.q = pose_at(t); s.root = rot(float(q['yaw'])); s.at = s.root @ q['belt']; s.hip = s.root @ rot(0, *q['lean']); s.chest = s.hip @ rot(*q['chest']); s.arms = {}
        for k, n in ((-1, 'rh'), (1, 'lh')): S = s.at + s.chest @ (k * 9.0, .5, 19.6); s.arms[k] = (S, *limb(S, s.root @ q[n], s.chest @ np.array((k * .55, .85, -.35)), UPPER, FORE))
        P = s.arms[-1][2]; T = unit(P[-1] - P[-5]); d = unit(s.root @ q['sword']); s.sword_dir = d; s.grip = P[-1] + T * 2.5
        if ACTION == 'die':                                          # it falls and stays on the ground
            k = float(ease(q['drop'])); s.sword_dir = unit(lerp(d, (-.99, .10, .0), k)); s.grip = lerp(s.grip, (-20, -9, 1.0), k) + np.array([0, 0, 5 * math.sin(math.pi * k)])
    def body(s, P):                                                  # from the belt up; the waist bends softly
        w = ease((P[..., 2:] + 2) / 13); return (P @ s.hip.T) * (1 - w) + (P @ s.chest.T) * w + s.at


# ---------- the parts ----------
def pipe(B, P, r, C, side, m=48, flat=1.): B.tube(P, r, C, m, flat, ('carried', side))


def leg(B, man, k, t):
    q = man.q; n = 'l' if k > 0 else 'r'; H = man.at + man.hip @ (k * 4.0, .3, -6); A = man.root @ q[n + 'f']; v, P, _ = limb(H, A, man.hip @ np.array((k * .16, -1, -.05)), THIGH, SHIN); side = man.hip @ np.array((1., 0, 0)); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = math.sin(TAU * 2 * t - .8 + k)
    j = v < .79; w = v[j][:, None]; r = np.interp(w[:, 0], (0, .12, .30, .50, .62, .70, .745, .775, .79), (6.0, 6.8, 7.0, 7.0, 7.3, 7.5, 6.6, 3.6, 2.5))[:, None]; low = ease((w - .40) / .3)
    f = .045 * np.sin(5 * th + 7 * w + k) * low + .050 * np.sin(9 * th - 3 * w + .4 * flow) * low + .040 * np.sin(20 * th) * ease((w - .64) / .1) + .055 * np.sin(58 * w + 1.9 * np.sin(th + k)) * np.exp(-((w - .52) / .10) ** 2) * .45 + .03 * np.sin(3 * th + 14 * w)      # long folds, creases at the knee, gathers at the hem
    C = np.broadcast_to(BLUE, (len(w), m, 3)) * (1 + 2.4 * f)[..., None]; seam = np.abs(np.sin(th / 2 - .2)) < .035; C = np.where((seam & (w < .74))[..., None], C * .62, C); C = np.where((w > .765)[..., None], NAVY * 1.6, C); C = C * (1 - .30 * ease((w - .5) / .28) * (.5 + .6 * noise((len(w), m), (4, 9), 11 + k)))[..., None]; pipe(B, P[j], r * (1 + f), worn(C, 60 + k, .30), side, m)
    j = v > .74; w = v[j][:, None]; wrap = np.sin(w * 190 + 1.0 * np.sin(th)); C = np.broadcast_to(BOOT, (j.sum(), m, 3)) * (.9 + .25 * wrap)[..., None]; pipe(B, P[j], np.interp(w[:, 0], (.74, .85, 1), (2.6, 2.45, 2.1))[:, None] * (1 + .035 * wrap), worn(C, 66 + k, .25), side, m)
    R = man.root @ rot(float(q[n + 't'][0]), float(q[n + 't'][1])); A = P[-1]; u = np.linspace(0, 1, 46); a = th; y = 3.4 - 13.0 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.9, 2.7, 3.1, 1.9, 1.15, .75, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.2, 1.75, 1.9, 2.2, 2.35, 1.5, .15))      # the shoe
    up = np.sin(a); z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 3.5 + .35 * np.clip(u - .85, 0, 1)[:, None] * 6; Q = xyz([k * .25 * np.sin(u * 3)[:, None] + half[:, None] * np.cos(a), y[:, None] + 0 * a, z], -1); C = np.where((up > .30)[..., None], CREAM * .92, BOOT); C = np.broadcast_to(C, Q.shape) * 1.; C = np.where((u[:, None] < .30)[..., None], BOOT * .95, C); C = np.where((up < -.45)[..., None], DARK, C); C = np.where(((np.abs(up - .30) < .10) & (u[:, None] > .3))[..., None], BOOT * .45, C); C = np.where((np.abs(np.cos(a)) < .07)[..., None] & (u[:, None] > .3)[..., None] & (up > 0)[..., None], CREAM * .55, C); B.grid(Q @ R.T + A, worn(C, 68 + k, .28))


def arm(B, man, k, t):
    S, v, P, _ = man.arms[k]; side = man.chest @ np.array((0, 1., 0)); m = 60; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .955; w = v[j][:, None]; flow = math.sin(TAU * 2 * t - 1 + k); r = np.interp(w[:, 0], (0, .10, .30, .48, .62, .76, .85, .90, .955), (3.2, 3.6, 3.5, 3.3, 4.1, 4.9, 4.5, 3.1, 1.9))[:, None]; low = ease((w - .5) / .25)
    f = .06 * np.sin(4 * th + 8 * w + .5 * flow) * low + .05 * np.sin(11 * th) * ease((w - .74) / .12) + .08 * np.sin(50 * w + 1.8 * np.sin(th + k)) * np.exp(-((w - .53) / .10) ** 2) + .045 * np.sin(26 * w + 2 * th) * (1 - low)
    C = np.broadcast_to(lerp(BLUE, PALE, .35), (len(w), m, 3)) * (1 + 1.9 * f)[..., None]; C = np.where((w > .905)[..., None], WINE * 1.25, C); C = np.where((np.abs(w - .905) < .008)[..., None], CREAM * .8, C); P2 = P[j].copy(); P2[:, 2] -= 1.0 * np.exp(-((w[:, 0] - .76) / .12) ** 2) * (1 + .3 * flow); pipe(B, P2, r * (1 + f), worn(C, 40 + k, .24), side, m)
    T = unit(P[-1] - P[-5]); pipe(B, [P[-6], P[-1] + T * .4], (1.45, 1.3), SKIN * .92, side, 14)
    item = man.sword_dir if k < 0 else unit(man.root @ man.q['sheath']); empty = k < 0 and (ACTION == 'wlk' or ACTION == 'die' and man.q['drop'] > .25)
    if empty: hand(B, k, P[-1] + T * .2, T, .45, man.chest @ np.array((k * 1., .2, .1)), SKIN)
    else: aim = unit(T - .75 * item * (T @ item)); hand(B, k, P[-1] + T * .2, aim, 1.15, np.cross(item, aim), SKIN)


def sword(B, at, d, whole=True):
    """at is the middle of the grip, d the way the blade points. Without the blade when it is in the scabbard."""
    ref = unit(np.cross(d, (.3, .2, 1.)) + 1e-6); u = np.linspace(0, 1, 26); wind = (.5 + .5 * np.sin(u * 60))[:, None]; pipe(B, at + np.outer(-4 + 8 * u, d), .62 + .08 * wind[:, 0], DARK * (1 + 2.2 * wind), ref, 12, .8); B.ball(at - d * 4.5, (.95, .95, .95), STEEL * .55, 10); g = np.cross(d, ref); pipe(B, [at + d * 4.1 - g * 2.3, at + d * 4.4 - g, at + d * 4.4 + g, at + d * 4.1 + g * 2.3], (.45, .75, .75, .45), STEEL * np.array((.62, .50, .42)), d, 10, .8)
    if not whole: return
    n = 90; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, 16, endpoint=False)[None]; edge = np.abs(np.cos(th)) > .75; rust = np.clip(noise((n, 16), (16, 4), 91) + .15, 0, 1)[..., None]; C = lerp(np.broadcast_to(STEEL, (n, 16, 3)) * (.62 + .85 * edge)[..., None], np.array((.24, .12, .09)), .55 * rust); pipe(B, at + np.outer(4.6 + 46 * u, d), np.interp(u, (0, .9, 1), (1.45, 1.2, .06)), C, ref, 16, .42)


def scabbard(B, man, t):
    P = man.arms[1][2]; T = unit(P[-1] - P[-5]); d = unit(man.root @ man.q['sheath']); at = P[-1] + T * 2.5; ref = unit(np.cross(d, (.3, .2, 1.)) + 1e-6); n = 100; u = np.linspace(0, 1, n); th = np.linspace(0, TAU, 20, endpoint=False)[None]; w = u[:, None]; band = (np.abs(w - .03) < .03) | (np.abs(w - .30) < .012) | (np.abs(w - .34) < .012) | (np.abs(w - .72) < .012) | (w > .955)
    grain = .16 * np.sin(5 * th + 18 * w + 2 * np.sin(9 * w)) + .12 * np.sin(60 * w + 3 * th); C = np.broadcast_to(WOOD, (n, 20, 3)) * (1 + grain)[..., None]; C = np.where((np.abs(np.sin(th)) < .16)[..., None], WOOD * .42, C); C = np.where(band[..., None], np.array((.21, .15, .095)), C); pipe(B, at + np.outer(-6 + 46 * u, d), 1.45 * (1 + .14 * band) * np.interp(u, (0, .95, 1), (1, .88, .5))[:, None], worn(C, 95, .30), ref, 20, .52)
    if ACTION == 'wlk': sword(B, at - d * 10.6, d, False)


def trunk(B, man, t):
    m = 260; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .92; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); br = .5 - .5 * math.cos(TAU * 2 * t)
    # the skin of the chest and the neck, then the jacket over it with a wide open collar
    n = 150; z = np.linspace(-2, 28, n)[:, None]; a, b = np.interp(z, CHEST[0], CHEST[1]), np.interp(z, CHEST[0], CHEST[2]); x = a * X; front = Y < 0; g = lambda cx, cz, wx, wz: np.exp(-((np.abs(x) - cx) / wx) ** 2 - ((z - cz) / wz) ** 2)
    muscle = np.where(front, .55 * g(3.1, 15.8, 2.5, 2.6) - .35 * np.exp(-(x / .55) ** 2) * (z > 5) * (z < 19) - .32 * g(3.2, 12.4, 2.6, .6) + .25 * g(3.4, 20.8, 2.8, .55) - .2 * g(1.7, 8.6, 1.5, .35) - .2 * g(1.7, 5.6, 1.5, .35), .35 * g(3.6, 17, 2.2, 3.2) - .35 * np.exp(-(x / .6) ** 2)); grow = 1 + .018 * br * np.sin(np.clip(z / 22, 0, 1) * math.pi)
    P = xyz([(a + .3 * muscle) * X * grow, (b + muscle) * Y * grow, z], -1); B.grid(man.body(P), worn(np.broadcast_to(SKIN, P.shape) * (1 + .42 * muscle)[..., None], 21, .10))
    n = 190; v = np.linspace(0, 1, n)[:, None]; open_front = np.clip((z0 := -2 + 24.5 * v) * .43 - 2.3, 0, 7.2); open_back = np.clip((z0 - 15.5) * .95, 0, 7.0); a, b = np.interp(z0, CHEST[0], CHEST[1]), np.interp(z0, CHEST[0], CHEST[2]); x = a * X; gap = np.where(front, open_front, open_back) - np.abs(x); cloth = gap < 0; tuck = np.exp(-(z0 / 4.5) ** 2)
    f = .060 * np.sin(17 * ph + 2 * np.sin(3 * ph)) * tuck + .035 * np.sin(6 * ph + .7 * z0) + .028 * np.sin(1.25 * z0 + 2.4 * np.sin(2 * ph)); d = np.where(cloth, .55 + 5.5 * np.clip(f, -.08, .12) + .35 * np.exp(-(gap / .8) ** 2), -.9); P = xyz([(a + d) * X * grow[0, 0] * (1 + .018 * br * np.sin(np.clip(z0 / 22, 0, 1) * math.pi)), (b + d) * Y * (1 + .03 * br * np.sin(np.clip(z0 / 22, 0, 1) * math.pi)), z0], -1)
    C = np.broadcast_to(lerp(BLUE, PALE, .30), P.shape) * (1 + 2.6 * f)[..., None]; C = np.where((np.abs(gap + .55) < .50)[..., None], CREAM * .80, C); C = np.where((np.abs(gap + 1.15) < .16)[..., None], NAVY * 1.4, C); B.grid(man.body(P), worn(C, 25, .28))
    # the leather strap: under the left chest up to the shoulder guard, round the back
    s = np.linspace(-1, 1, 15)[:, None]; w = np.linspace(0, TAU, 200, endpoint=False)[None]; c, q = np.cos(w), np.sin(w); wide = 1.9 + 1.1 * np.exp(-((w - 5.0) / .5) ** 2); zz = 13.2 + 6.4 * c + wide * s; aa, bb = np.interp(zz, CHEST[0], CHEST[1]), np.interp(zz, CHEST[0], CHEST[2]); e = np.abs(s) > .72; P = xyz([(aa + 1.55 - .3 * e) * c, (bb + 1.75 - .3 * e) * q, zz], -1); C = np.where(e[..., None], CREAM, WINE * 1.15) * np.ones_like(P); C = np.where((np.abs(np.abs(s) - .58) < .06)[..., None] & (np.sin(w * 60) > 0)[..., None], CREAM * .7, C); B.grid(man.body(P), worn(C, 27, .30))
    # the hips under the belt, and the short tail of the jacket
    n = 40; v = np.linspace(0, 1, n)[:, None]; z = 1 - 13.5 * v; f = .05 * np.sin(9 * ph + 3 * v); r = np.interp(v, (0, .25, .6, .85, 1), (1, 1.12, 1.12, .8, .05)); B.grid(man.body(xyz([7.6 * r * X * (1 + f), 5.7 * r * Y * (1 + f), z], -1)), worn(np.broadcast_to(BLUE * .9, (n, m, 3)) * (1 + 2 * f)[..., None], 29, .28))
    n = 50; v = np.linspace(0, 1, n)[:, None]; split = np.abs(np.angle(np.exp(1j * (ph + math.pi / 2 - .25)))); drop = 8.2 - 3.0 * np.exp(-(split / .30) ** 2) + .4 * np.sin(4 * ph); z = .5 - drop * v; f = np.sin(14 * ph + .6 * math.sin(TAU * 2 * t)) * .32 * v; r = 1.2 + 2.6 * v ** .8 + f; sway = .5 * v ** 2 * math.sin(TAU * 2 * t - .8); P = xyz([(6.9 + r) * X + sway, (5.1 + r) * Y, z], -1); edge = drop * (1 - v)
    C = np.broadcast_to(lerp(BLUE, PALE, .30), P.shape) * (1 + .40 * f)[..., None]; C = np.where((edge < .75)[..., None], CREAM * .8, C); C = np.where((np.abs(edge - 1.05) < .22)[..., None], NAVY * 1.4, C); C = np.where((split < .07)[..., None], C * .4, C); P = man.body(P); B.grid(P, worn(C, 23, .26))
    # the belt with a knot and two loose ends
    z = np.linspace(-1, 1, 22)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); line = np.sin(z * 9 + .8 * np.sin(5 * ph)); P = xyz([(7.0 + 1.1 * k + .10 * line) * X, (5.2 + 1.1 * k + .10 * line) * Y, .6 + 1.75 * z], -1); B.grid(man.body(P), worn(np.broadcast_to(NAVY, P.shape) * (1.15 + .35 * line)[..., None], 30, .25)); G = Body(); G.ball((-1.4, -6.7, .5), (1.3, 1.0, 1.2), NAVY * 1.5, 12); v = np.linspace(0, 1, 26)
    for i, l in ((-1, 9.5), (1, 12)): sw = math.sin(TAU * 2 * t - 1.1 - .4 * i); G.tube(xyz([-1.4 + i * (.5 + .9 * v) + 1.0 * sw * v ** 2, -6.9 - 2.4 * np.sin(v * 1.4) - .4 * sw * v ** 2, .3 - l * v], -1), .55 + .45 * v, NAVY * np.where(v > .9, 3.2, 1.35)[:, None], 10, .3)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(man.body(V)); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def guard(B, man):
    """The leather guard on the left shoulder: three plates, cream edges and rivets. It follows the upper arm a little."""
    S, v, P, _ = man.arms[1]; up = man.chest @ np.array((0, 0, 1.)); out = man.chest @ np.array((1., 0, 0)); d = unit(P[24] - S); ax = unit(.62 * unit(out * .8 + up * .75) + .38 * unit(out - d * .4)); fw = unit(np.cross(up, ax)); dn = np.cross(ax, fw); dn = dn if dn @ up < 0 else -dn; n, m = 60, 120; f = np.linspace(0, 1, n)[:, None]; th = np.linspace(0, TAU, m, endpoint=False)[None]; long = 1 + .50 * np.clip(np.cos(th), 0, 1); a = f * 1.38; step = .16 * np.sin(np.clip(f * 3.2, 0, 3.2) * TAU / 2) ** 2
    q = S - ax * .8; r = 5.7 + step; Q = q + (r * np.cos(a))[..., None] * ax * .98 + (r * np.sin(a) * np.cos(th) * long)[..., None] * dn + (r * np.sin(a) * np.sin(th) * .98)[..., None] * fw; C = np.broadcast_to(WINE * 1.2, Q.shape) * (1 + .22 * np.sin(6 * th) * f + 1.0 * (step - .08))[..., None]; C = np.where((np.abs(np.sin(1.5 * th)) < .07)[..., None] & (f < .86)[..., None], WINE * .4, C); C = np.where((f > .87)[..., None], CREAM, C); C = np.where((np.abs(f - .86) < .015)[..., None], DARK, C); C = np.where(((np.abs(f - .74) < .035) & (np.sin(12 * th) > .80))[..., None], CREAM * 1.1, C); B.grid(Q, worn(C, 33, .30)); B.grid(Q - ax * .5, C * .4)


BOB = ((5.8, .1, .5, .1), (5.4, 2.0, .6, 2.2), (4.3, 3.25, .7, 3.6), (2.5, 3.95, .85, 4.3), (0, 4.15, 1.1, 4.4), (-3, 4.05, 1.5, 4.1), (-5.5, 3.5, 1.9, 3.3), (-7.6, 2.5, 2.2, 2.2), (-9.2, .2, 2.5, .2))


def head(B, man, t, blink):
    G = Body(); face(G, SKIN, HAIR * .55, blink); sw = lambda lag: math.sin(TAU * 2 * t - lag); hair_mass(G, HAIR, lambda lag: .55 * sw(lag), BOB, 3.1)
    for s in (-1, 1): G.ball((s * 3.35, .2, -.3), (.5, .9, 1.3), SKIN * .95, 10)
    # the tuft on the head: tied with a cord, it bends back in one soft piece
    v = np.linspace(0, 1, 44); m = 80; th = np.linspace(0, TAU, m, endpoint=False)[None]; w = v[:, None]; push = 1.6 if ACTION == 'at' else 1.
    P = xyz([.9 * push * sw(1.5) * v ** 2, 1.2 + .9 * v + 6.2 * v ** 2, 5.0 + 7.0 * v - 4.6 * v ** 2.6 + .5 * sw(1.0) * v ** 2], -1); g = strands(th, 4 * w); r = np.interp(v, (0, .16, .24, .45, .75, 1), (1.5, 1.15, 1.2, 1.9, 1.5, .08))[:, None]; G.tube(P, r * (1 + .05 * g + .13 * np.sin(4 * th + 3 * w) * w), HAIR * (.95 + .22 * g + .2 * np.sin(4 * th + 3 * w) * w)[..., None], m, .85, ('carried', (1, 0, 0))); G.tube(P[7:11], (1.38, 1.5, 1.5, 1.38), WINE * 2.0, 16, 1., ('carried', (1, 0, 0)))
    yaw, nod = man.q['head']; at = man.at + man.chest @ (0, -.9, 30.2)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V, float(yaw), float(nod)) @ man.chest.T + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def trail(B, t):
    """The blue light behind the blade. It comes from the real path of the sword and gets stronger with its speed."""
    n, m = 60, 40; back = 2.6 / 16; T = np.linspace(max(t - back, 5.6 / 16), t, n)
    if T[-1] - T[0] < .004: return
    M = [Man(float(x)) for x in T]; hilt, d = np.array([a.grip for a in M]), np.array([a.sword_dir for a in M]); u = np.linspace(0, 1, m)[None]; ker = np.hanning(13)[1:-1]; ker /= ker.sum(); soft = lambda a: xyz([np.convolve(np.pad(a[:, i], 5, 'edge'), ker, 'valid') for i in range(3)], 1); mix = np.linspace(0, 1, n)[:, None] ** 6; hilt, d = lerp(soft(hilt), hilt, mix), lerp(soft(d), d, mix); P = hilt[:, None] + d[:, None] * (15 + 35.5 * u)[..., None]; speed = np.linalg.norm(np.gradient(P[:, -1], T * 16, axis=0), axis=1); k = np.clip((speed - 12) / 45, 0, 1)[:, None]; age = np.clip((t - T) / back, 0, 1)[:, None]
    streak = .5 + .30 * np.sin(u * 13 + 1.5 * np.sin(u * 5) + age * 2.5) + .20 * np.sin(u * 37 + 2 * age); C = lerp(np.array((.012, .085, .55)), np.array((.11, .74, .80)), (np.clip(1.5 * streak * (1 - .75 * age) - .12, 0, 1))[..., None]); alpha = k * (1 - age) ** 1.1 * (.72 + .28 * streak) * ease(u / .30)
    B.light(P, np.concatenate([C, np.clip(alpha, 0, .95)[..., None]], -1))


def person(f):
    t = f / FRAMES if ACTION != 'die' else f / (FRAMES - 1); man = Man(t); B = Body(); trunk(B, man, t); guard(B, man); blink = ACTION == 'die' and t > .7 or ACTION == 'bat' and .25 < t < .7 or ACTION == 'st' and f in (6, 7, 30, 31, 57, 58)
    for k in (-1, 1): leg(B, man, k, t); arm(B, man, k, t)
    head(B, man, t, blink); scabbard(B, man, t)
    if ACTION != 'wlk': sword(B, man.grip, man.sword_dir)
    if ACTION == 'at': trail(B, t)
    return B


render(RID, person, SIZE, (FOOT[0] - 2, FOOT[1]), FRAMES, gamma=GAMMA, gain=GAIN, lift=LIFT.get(ACTION, -2))
