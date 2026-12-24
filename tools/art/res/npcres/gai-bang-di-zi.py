"""Đệ tử Cái Bang (丐帮弟子), the swordsman, as an own model with twice the pixels of the original. One script makes all five actions. No pixel of the original art is used.
The original gives only the look to keep: loose black hair to the shoulder blades with a small knot in a white band, a cream vest with dark blue edges over a
dark green shirt with short sleeves, cream lower sleeves with blue cuffs, a thin dark belt with a hanging end, the vest long in front like an apron and
blue at the sides and the back, wide dark green trousers tied under the knee, dark blue boots, a straight sword in the right hand.
  tools/art/art draft gai-bang-di-zi-st         a fast look next to the original; also -wlk, -at, -bat, -die
  tools/art/art render gai-bang-di-zi-st VER    all frames, the sprite and the checks"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / 'lib'))
from person3d import *

RID, SIZE, FOOT, FRAMES = spec(__file__)      # one unit is one pixel of the original
ACTION = RID.rsplit('-', 1)[1]
GAMMA, GAIN = 1.70, (.81, .83, .85)
CREAM, GREEN, NAVY, BLUE, BOOT = map(np.array, ((.560, .470, .370), (.090, .106, .088), (.018, .023, .048), (.100, .117, .176), (.066, .075, .112)))
SKIN, HAIR, STEEL, WOOD, WHITE = map(np.array, ((.660, .430, .300), (.024, .022, .024), (.560, .560, .575), (.210, .085, .040), (.600, .590, .560)))
UPPER, FORE, THIGH, SHIN = 14.6, 14.0, 21.2, 21.0
CHEST = np.array([(-2, 6.9, 5.0), (0, 6.6, 4.8), (4, 7.0, 5.0), (9, 8.1, 5.5), (13, 8.8, 5.7), (16.5, 8.5, 5.3), (19, 6.5, 4.4), (20.6, 4.2, 3.5), (22, 2.8, 2.9), (25.5, 2.5, 2.6)]).T
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
paint = lambda C, where, col: np.where(np.broadcast_to(where, C.shape[:2])[..., None], col, C)

# ---------- poses ----------
# All places are seen from the ground under the belt. r = right, l = left; h = wrist, f = ankle, t = yaw and pitch of the foot; belt = the waist.
STAND = dict(belt=(0, 0, 52), lean=(0, 0), chest=(-.14, 0, 0), head=(.10, -.14), rh=(-15.0, 7.5, 41.5), sword=(-.46, -.72, -.52), lh=(11.8, -8.5, 42.5), rf=(-7, 3.5, 4.6), rt=(-.55, 0), lf=(5, -4, 4.6), lt=(.08, 0))
pose = lambda t, **k: (t, STAND | k)
SEAT = dict(belt=(0, 27, 12), lean=(-.38, 0), chest=(0, .10, 0), rh=(-20, 41, 4.4), sword=(-.04, -1, .0), lh=(20, 42, 3.4), rf=(-5.5, -1, 4.6), rt=(-.15, 0), lf=(5.5, -4, 4.6), lt=(.10, 0))
KEYS = {
    'at': [pose(0),                                     # as in the original: he winds up at the left shoulder, then one low cut to the right, and rises slowly
        pose(1.8, belt=(0, 0, 51.5), chest=(.10, 0, 0), rh=(-3, -13.5, 51), sword=(.80, -.10, .45), lh=(11, -13, 50), head=(.05, -.05)),
        pose(4, belt=(.5, 1, 49), lean=(.02, 0), chest=(.70, 0, 0), head=(-.55, 0), rh=(15.5, -9.5, 61), sword=(-.16, .90, .40), lh=(17, -10, 55), rf=(-7, 6, 4.6), lf=(5.5, -6, 4.6)),
        pose(6.9, belt=(.5, 1.5, 48.4), lean=(.02, 0), chest=(.76, 0, 0), head=(-.60, 0), rh=(16, -9, 61.5), sword=(-.06, .92, .36), lh=(17, -10, 55), rf=(-7, 6, 4.6), lf=(5.5, -6, 4.6)),
        pose(7.8, belt=(.3, 0, 47), lean=(.14, 0), chest=(.42, .06, 0), head=(-.30, 0), rh=(9, -17, 60), sword=(.80, -.30, .40), lh=(16, -13, 51), rf=(-7, 6.5, 4.6), lf=(5.5, -6.5, 4.6)),
        pose(8.5, belt=(0, -1, 44), lean=(.42, 0), chest=(.02, .12, 0), head=(-.05, -.15), rh=(-10, -22, 46), sword=(.46, -.86, -.22), lh=(15, -17, 42), rf=(-7.5, 8, 4.8), rt=(-.5, .08), lf=(5.5, -7, 4.6)),
        pose(9.4, belt=(0, -1, 43.6), lean=(.44, 0), chest=(-.45, .10, 0), head=(.25, -.18), rh=(-24.5, -4, 48), sword=(-.82, -.48, -.26), lh=(14, -19, 41), rf=(-7.5, 8, 4.8), rt=(-.5, .08), lf=(5.5, -7, 4.6)),
        pose(10.5, belt=(0, -.5, 45.5), lean=(.36, 0), chest=(-.55, .06, 0), head=(.35, -.15), rh=(-25.5, 2, 55), sword=(-.93, -.34, -.10), lh=(14, -18, 42), rf=(-7.5, 7, 4.7), rt=(-.5, .04), lf=(5.5, -6.5, 4.6)),
        pose(12.5, belt=(0, 0, 48.6), lean=(.20, 0), chest=(-.42, .03, 0), head=(.28, -.10), rh=(-23, 4.5, 52), sword=(-.82, -.48, -.26), lh=(13.5, -14, 42), rf=(-7, 5, 4.6), lf=(5, -5, 4.6)),
        pose(15)],
    'bat': [pose(0),                                    # he bends forward over the wound, the left arm goes out
        pose(1, belt=(0, .4, 51.5), lean=(.08, 0), chest=(-.14, .12, 0), head=(.08, .14), rh=(-15.8, 6, 41), lh=(15.5, -4, 42.5), sword=(-.36, -.78, -.50)),
        pose(2.2, belt=(0, 2.6, 50), lean=(.24, 0), chest=(-.10, .32, .05), head=(.05, .24), rh=(-16.5, 1.5, 40), lh=(20.5, 3, 47), sword=(-.20, -.84, -.48)),
        pose(3.4, belt=(0, 3, 49.6), lean=(.26, 0), chest=(-.08, .35, .06), head=(.02, .28), rh=(-16.5, 1, 39.6), lh=(21, 4, 47.5), sword=(-.16, -.86, -.46)),
        pose(4.8, belt=(0, 1, 51), lean=(.12, 0), chest=(-.12, .18, .02), head=(.08, .18), rh=(-16, 5, 41), lh=(16.5, -3, 43), sword=(-.34, -.78, -.50)), pose(6)],
    'die': [pose(0),                                    # he staggers back with the arms out, sits down hard, holds himself up for a moment and falls on his back
        pose(1, belt=(0, 3, 50.5), lean=(-.06, 0), chest=(-.05, 0, 0), head=(0, .02), rh=(-19, -3, 45), sword=(-.10, -.98, .05), lh=(23, -1, 52), rf=(-6.5, 5, 4.6)),
        pose(2, belt=(0, 6, 48.5), lean=(-.12, 0), chest=(0, .05, 0), head=(0, -.02), rh=(-20, -4, 49), sword=(-.06, -.82, .55), lh=(25, 1, 55), rf=(-6.5, 5.5, 5), rt=(-.45, .12)),
        pose(3, belt=(0, 13.5, 37), lean=(-.04, 0), chest=(0, .10, 0), head=(0, .05), rh=(-22, 3, 45), sword=(-.05, -.55, .82), lh=(24, 6, 45), rf=(-6.5, 3.5, 5.4), rt=(-.3, .20)),
        pose(4, belt=(0, 21, 22), lean=(-.22, 0), chest=(0, .12, 0), head=(0, .08), rh=(-23, 24, 27), sword=(-.05, -.80, .58), lh=(23, 26, 25), rf=(-6, 1, 4.8), rt=(-.2, .05)),
        pose(4.9, **SEAT), pose(5.4, **SEAT | dict(belt=(0, 27, 12.8), head=(0, .16))), pose(8, **SEAT | dict(belt=(0, 27, 11.8), head=(.05, .24))), pose(9.4, **SEAT | dict(belt=(0, 27, 11.6), lean=(-.46, 0), head=(.08, .18))),
        pose(10.4, belt=(0, 26, 8.4), lean=(-1.20, 0), chest=(0, .10, 0), head=(.12, -.05), rh=(-22, 43, 3.6), sword=(-.04, -1, 0), lh=(21, 44, 3.2), rf=(-5.5, -10, 5), rt=(-.3, -.35), lf=(5.5, -12, 5), lt=(.25, -.35)),
        pose(11, belt=(0, 25, 6.4), lean=(-1.47, 0), chest=(0, .02, 0), head=(.30, -.04), rh=(-22, 41, 2.8), sword=(-.04, -1, 0), lh=(21, 43, 2.6), rf=(-6, -15, 5.2), rt=(-.55, -1.1), lf=(6, -16, 5.2), lt=(.5, -1.1))]}
LONG = {'at': 15, 'bat': 6, 'die': 11}            # length in frames of the original


def step(u):
    """One foot in a walk: the heel lands first, the leg on the ground is almost straight, the other one bends when it swings forward. Gives the place, the lift and the angle of the foot."""
    get = lambda V: float(np.mean([np.interp((u + o) % 1, (0, .10, .25, .42, .56, .68, .80, .92, 1), V) for o in np.linspace(-.035, .035, 9)]))
    return get((-14, -9.4, -2, 6.6, 13.6, 11, -1, -12, -14)), get((0, 0, 0, 0, .5, 3.8, 3.6, 1.9, 0)), get((-.34, -.04, 0, .06, .62, .72, .22, -.26, -.34))


def pose_at(t):
    if ACTION in KEYS: return between(KEYS[ACTION], t * LONG[ACTION])
    p = TAU * t; s = lambda k, lag=0.: math.sin(k * p - lag); q = {k: np.array(v, float) for k, v in STAND.items()}
    if ACTION == 'wlk':
        c = math.cos(p); q |= dict(belt=np.array([.6 * s(1), 0, 51.3 - .7 * math.cos(2 * p)]), lean=np.array([.05, .015 * s(1)]), chest=np.array([.13 * c, .02, 0]), head=np.array([-.10 * c, -.06]), rh=np.array([-14.6, 1.5 - 9 * c, 42 + 1.4 * abs(c)]), lh=np.array([14.0, .5 + 8 * c, 42 + 1.2 * abs(c)]), sword=np.array([-.12, -1, -.06 + .32 * c]))
        for k, h in (('l', 0), ('r', .5)):
            y, lift, toe = step(t + h); a = 1 if k == 'l' else -1; q[k + 'f'] = np.array([3.6 * a, y, 4.6 + lift + 8. * max(0, math.sin(toe)) + 3.0 * max(0, -math.sin(toe))]); q[k + 't'] = np.array([.08 * a, toe])
        return q
    br = .5 - .5 * math.cos(2 * p)       # standing: one breath, no gesture
    q['belt'][2] -= .25 * br; q['chest'] += (0, -.020 * br, 0); q['rh'] += (-.2 * br, 0, .5 * br); q['lh'] += (.2 * br, 0, .5 * br); q['sword'][2] += .012 * s(2, .6); return q


class Man:
    """The joints of one pose."""
    def __init__(s, t):
        q = s.q = pose_at(t); s.at = np.array(q['belt'], float); s.hip = rot(0, *q['lean']); s.chest = s.hip @ rot(*q['chest']); s.arms, s.legs = {}, {}
        for k, n in ((-1, 'rh'), (1, 'lh')): S = s.at + s.chest @ (k * 8.1, .4, 15.7); s.arms[k] = (S, *limb(S, np.array(q[n], float), s.chest @ np.array({'at': (k * .6, .85, -.25), 'bat': (k * .3, .6, -.75), 'die': (k * .3, .6, -.75)}.get(ACTION, (k * .22, .85, -.25))), UPPER, FORE))
        for k, n in ((-1, 'rf'), (1, 'lf')): H = s.at + s.hip @ (k * 3.7, .3, -6); s.legs[k] = (H, *limb(H, np.array(q[n], float), s.hip @ np.array((k * .18, -1, -.02)) + (0, 0, .35 if ACTION == 'die' else 0), THIGH, SHIN))
        s.blade = unit(q['sword']); s.flow = lambda lag: math.sin(TAU * (2 if ACTION != 'at' else 1) * t - lag)
    def body(s, P):                                                  # from the belt up; the waist bends softly
        w = ease((P[..., 2:] + 2) / 12); return (P @ s.hip.T) * (1 - w) + (P @ s.chest.T) * w + s.at


# ---------- the parts ----------
def leg(B, man, k):
    q = man.q; n = 'l' if k > 0 else 'r'; H, v, P, _ = man.legs[k]; side = ('carried', man.hip @ np.array((1., 0, 0))); m = 72; th = np.linspace(0, TAU, m, endpoint=False)[None]; j = v < .74; w = v[j][:, None]; r = np.interp(w, (0, .12, .30, .48, .58, .65, .69, .715, .74), (4.3, 4.6, 4.7, 4.6, 4.9, 4.8, 4.1, 3.0, 2.4)); low = ease((w - .32) / .3)
    f = .045 * np.sin(5 * th + 6 * w + k) * (.35 + .65 * low) + .040 * np.sin(9 * th - 3 * w + .3 * man.flow(k)) * low + .045 * np.sin(18 * th) * ease((w - .58) / .1) + .045 * np.sin(55 * w + 1.9 * np.sin(th + k)) * np.exp(-((w - .52) / .09) ** 2)
    C = np.broadcast_to(GREEN, (len(w), m, 3)) * (1 + 3.0 * f)[..., None]; C = paint(C, (np.abs(np.sin(th / 2 - .2)) < .035) & (w < .66), GREEN * .5); C = paint(C, w > .715, NAVY * 1.6); C = C * (1 - .30 * ease((w - .42) / .25) * (.4 + .7 * noise((len(w), m), (4, 9), 11 + k)))[..., None]; B.tube(P[j], r * (1 + f), worn(C, 60 + k, .30), m, 1., side)
    j = v > .69; w = v[j][:, None]; wrap = np.sin(w * 150 + 1.1 * np.sin(th + k)); C = np.broadcast_to(BOOT, (j.sum(), m, 3)) * (1 + .14 * wrap)[..., None]; C = paint(C, np.abs(np.cos(th / 2 - .9)) < .05, BOOT * .45); B.tube(P[j], np.interp(w, (.69, .78, .90, 1), (2.6, 2.75, 2.45, 2.3)) * (1 + .022 * wrap), worn(C, 66 + k, .26), m, 1., side)
    R = rot(float(q[n + 't'][0]), float(q[n + 't'][1])); A = P[-1]; u = np.linspace(0, 1, 46); y = 3.3 - 12.2 * u; top = np.interp(u, (0, .04, .10, .28, .45, .70, .90, 1), (.05, 1.9, 2.8, 3.1, 2.1, 1.5, 1.1, .15)); half = np.interp(u, (0, .04, .10, .3, .55, .78, .93, 1), (.05, 1.3, 1.8, 1.95, 2.15, 2.3, 1.6, .15)); up = np.sin(th); c = u[:, None]      # the shoe
    z = np.where(up > 0, up * top[:, None], np.maximum(up * 1.5, -.95) * np.clip(u / .04, 0, 1)[:, None]) - 3.5 + .30 * np.clip(u - .85, 0, 1)[:, None] * 6; Q = xyz([half[:, None] * np.cos(th), y[:, None] + 0 * th, z], -1); C = np.broadcast_to(BOOT * 1.15, Q.shape); C = paint(C, (np.abs(np.cos(th)) < .08) & (up > 0) & (c > .35), BOOT * .5); C = paint(C, np.abs(c - .50 - .06 * np.cos(2 * th)) < .018, BOOT * .5); C = paint(C, up < -.35, np.array((.09, .075, .06))); B.grid(Q @ R.T + A, worn(C, 68 + k, .28))


def arm(B, man, k):
    """A short green sleeve over a full cream one, which goes into a blue cuff."""
    S, v, P, _ = man.arms[k]; ref = ('carried', man.chest @ np.array((0, 1., 0))); m = 64; th = np.linspace(0, TAU, m, endpoint=False)[None]; flow = man.flow(1 + .4 * k)
    j = v < .47; w = v[j][:, None]; r = np.interp(w, (0, .06, .16, .30, .42, .47), (2.8, 3.4, 3.65, 3.5, 3.75, 3.85)); f = .05 * np.sin(5 * th + 9 * w + k) * np.clip(w * 5, 0, 1) + .05 * np.sin(11 * th) * np.exp(-(w / .07) ** 2) + .035 * np.sin(8 * th + .3 * flow) * ease((w - .3) / .15); C = np.broadcast_to(GREEN * 1.1, (len(w), m, 3)) * (1 + 3.4 * f)[..., None]; C = paint(C, (w > .415) | (w < .035), NAVY * 1.3); C = paint(C, np.abs(w - .40) < .008, GREEN * .45); B.tube(P[j], r * (1 + f), worn(C, 40 + k, .28), m, 1., ref); B.tube(P[j][-6:], r[-6:] * .93, NAVY * .4, m, 1., ref)
    j = (v > .36) & (v < .90); w = v[j][:, None]; r = np.interp(w, (.36, .52, .66, .78, .85, .90), (2.7, 2.75, 2.95, 3.15, 2.95, 2.2)); f = .05 * np.sin(6 * th + 6 * w + k) + .07 * np.sin(46 * w + 1.8 * np.sin(th + k)) * np.exp(-((w - .53) / .10) ** 2) + .05 * np.sin(14 * th) * ease((w - .80) / .07); Q = P[j].copy(); Q[:, 2] -= .5 * np.exp(-((w[:, 0] - .78) / .10) ** 2); C = np.broadcast_to(CREAM, (len(w), m, 3)) * (1 + 1.9 * f)[..., None]; C = C * (1 - .22 * ease((w - .62) / .25) * (.4 + .7 * noise((len(w), m), (4, 8), 15 + k)))[..., None]; B.tube(Q, r * (1 + f), worn(C, 44 + k, .20), m, 1., ref)
    j = (v > .85) & (v < .985); w = v[j][:, None]; wrap = np.sin(w * 170 + th); C = np.broadcast_to(BLUE, (len(w), m, 3)) * (.95 + .16 * wrap)[..., None]; C = paint(C, (w < .868) | (w > .968), NAVY * 1.6); B.tube(P[j], np.interp(w, (.85, .87, .93, .985), (2.7, 2.95, 2.5, 2.25)) * (1 + .015 * wrap), worn(C, 48 + k, .20), m, 1., ref)
    T = unit(P[-1] - P[-5]); B.tube(P[-9:], (1.45,) * 9, SKIN, 16, 1., ref)
    if k > 0: easy_hand(B, k, P[-1] + T * .1, unit(T + man.chest @ np.array((0, -.12, -.10))), .30, man.chest @ np.array((1., -.2, .1)), SKIN); return
    d = man.blade; aim = unit(T - .80 * d * (T @ d)); up = np.cross(aim, d); g = easy_hand(B, k, P[-1] + T * .1, aim, .85, up, SKIN); sword(B, g, d, up)


def sword(B, at, d, flat):
    """A straight steel sword: at is the middle of the grip, d the way the blade points, flat the normal of its flat side."""
    e = unit(np.cross(d, flat)); ref = ('carried', e); m = 24; th = np.linspace(0, TAU, m, endpoint=False)[None]; u = np.linspace(0, 1, 60)[:, None]; at = np.array(at, float); at[2] = max(at[2], 1.3); twist = np.maximum(np.sin(u * 34 + 2 * th), np.sin(u * 34 - 2 * th)); line = lambda a, b, n: at + np.outer(np.linspace(a, b, n), d)
    B.tube(line(-3.9, 3.0, 60), np.interp(u, (0, .3, .6, 1), (.62, .74, .74, .66)) * (1 + .06 * twist), WOOD * (.55 + np.clip(twist, 0, 1))[..., None], m, .75, ref); B.tube(line(-5.5, -3.7, 12), np.interp(np.linspace(0, 1, 12), (0, .2, .5, .8, 1), (.2, .8, 1.0, .7, .55)), STEEL * .55, m, .7, ref)
    x = np.linspace(-1, 1, 30); B.tube([at + d * (3.4 + .8 * abs(q) ** 2) + e * 2.3 * q for q in x], np.interp(np.abs(x), (0, .3, .7, .92, 1), (.95, .75, .55, .62, .08)), np.array((.26, .19, .11)), m, .9, ('carried', d))
    n = 150; u = np.linspace(0, 1, n)[:, None]; c, s = np.cos(th), np.sin(th); wide = 1.55 * np.interp(u, (0, .86, .95, 1), (1, .84, .58, .03)); k = wide / np.maximum(np.abs(c) + np.abs(s) * 4.2, 1e-6)      # the section is a flat diamond, so the ridge and the edges are sharp
    M = at + np.outer(3.9 + 40.5 * u[:, 0], d); Q = M[:, None] + (k * c)[..., None] * e + (k * s)[..., None] * unit(flat); a = np.abs(c); C = np.broadcast_to(STEEL, (n, m, 3)) * (.80 + .75 * (a > .97) - .52 * (a < .20) + .22 * ((a > .20) & (a < .34)) + .14 * noise((n, m), (26, 4), 91))[..., None]; C = C * (1 - .35 * np.exp(-u / .03))[..., None]; B.grid(Q, C)


def skirt(B, man):
    """The part of the vest under the belt: long and cream in front, blue and shorter at the sides and the back. It lies on the thighs when a leg goes forward."""
    n, m = 90, 330; v = np.linspace(0, 1, n)[:, None]; ph = np.linspace(0, TAU, m, endpoint=False)[None]; X, Y = np.cos(ph), np.sin(ph); fr = np.abs(np.angle(np.exp(1j * (ph + math.pi / 2)))); apron = fr < 1.22; long = np.where(apron, 18.6 + .35 * np.sin(5 * ph), 14.6 + .3 * np.sin(7 * ph)); s = long * v
    f = v ** .7 * (.045 * np.sin(8 * ph + 1.2 * np.sin(2 * ph) + .25 * man.flow(.6)) + .022 * np.sin(19 * ph + 3 * v)) + .035 * np.sin(23 * ph + 2 * np.sin(3 * ph)) * np.exp(-v * 7); f = f * np.where(apron, .6, 1.); out = 1.9 * ease(v / .45) + np.where(apron, .1, .8) * v; top = xyz([(6.5 + .5 * apron + out) * X * (1 + f), (4.7 + .55 * apron + out * .9) * Y * (1 + f), 0 * v], -1)
    down = np.array((0, 0, -1.)); D = np.zeros((1, m, 3)); w = ease(.5 + X / 1.1)[..., None]      # how much a point follows the left leg
    for k, q in ((1, w), (-1, 1 - w)):
        H, _, P, _ = man.legs[k]; T = unit(P[38] - H) @ man.hip; ahead = -T[1]; g = np.clip(-Y[..., None] * 1.6, -1, 1); follow = np.clip(np.where(g * ahead > 0, 1.02, .25) * np.abs(g), 0, 1); hang = down @ man.hip; hang = unit(hang * .5 + down * .5) if ACTION != 'die' else down; D = D + q * (hang * (1 - follow) + T * follow)
    D = D / np.linalg.norm(D, axis=-1, keepdims=True); soft = ease(v / .5)[..., None]; P = top + (down * (1 - soft) + D * soft) * s[..., None] + np.array((0, 0, -.2)); P = P + v[..., None] ** 2 * np.array((.45 * man.flow(.9), 0, 0))
    lie = np.zeros((n, m, 3)); raised = np.zeros((n, m, 1))      # on a raised thigh the apron follows the shape of the thigh
    for k, q in ((1, w), (-1, 1 - w)):
        H, _, Q, _ = man.legs[k]; T = unit(Q[38] - H) @ man.hip; h = (H - man.at) @ man.hip; N = unit(np.cross(T, (1., 0, 0))); g = ease((-T[1] - .40) / .35); g = max(g, ease((man.t - .22) / .15)) if ACTION == 'die' else g; dx = top[..., 0] - h[0]; round_ = 5.2 * np.sqrt(np.clip(1 - (dx / 7.2) ** 2, .08, 1)) + .3
        lie += q * (h + T * np.clip(s - 3.5, 0, None)[..., None] + N * round_[..., None] + dx[..., None] * np.array((1., 0, 0))); raised = raised + q * g
    P = lerp(P, lie, raised * ease((v - .12) / .35)[..., None] * ease((1.38 - fr) / .22)[..., None])
    C = np.where(apron[..., None], CREAM, BLUE) * (1 + np.where(apron, 2.2, 3.2) * f)[..., None]; e = long * (1 - v); C = paint(C, ~apron & (e < .7), NAVY * 1.6); C = paint(C, np.abs(fr - 1.22) < .045, NAVY * 1.5); C = paint(C, apron & (np.abs(e - .8) < .13), CREAM * .62)
    patch = (np.abs(ph - 4.95 - .02 * np.sin(9 * v)) < .20) & (np.abs(v - .62) < .13); rim = patch & ~((np.abs(ph - 4.95) < .175) & (np.abs(v - .62) < .112)); C = paint(C, patch, CREAM * np.array((.80, .80, .82))); C = paint(C, rim & (np.sin(ph * 130 + v * 90) > 0), CREAM * .42); C = C * (1 - .30 * v ** 3 * (.4 + .7 * noise((n, m), (5, 16), 5)))[..., None]; P = P @ man.hip.T + man.at; B.grid(P, worn(C, 23, .24)); B.grid(P - (P - P.mean(1, keepdims=True)) * .05, C * .3)
    z = np.linspace(-1, 1, 24)[:, None]; k = np.sqrt(np.clip(1 - z ** 4, 0, 1)); r = np.linspace(0, TAU, 200, endpoint=False)[None]; g = .08 * np.sin(8 * z + 2 * np.sin(3 * r)); P = xyz([(6.9 + (.5 + g) * k) * np.cos(r), (5.1 + (.5 + g) * k) * np.sin(r), .3 + .85 * z], -1); B.grid(man.body(P), worn(np.broadcast_to(NAVY, P.shape) * (1.1 + 1.5 * g)[..., None], 30, .2))      # the belt, its knot and its ends
    G = Body(); G.ball((6.2, 3.6, .2), (1.0, .9, .95), NAVY * 1.4, 12); u = np.linspace(0, 1, 26)
    for i, l in ((0, 10.), (1, 13.5)): G.tube(xyz([6.6 + 1.9 * u ** .6 + .5 * man.flow(1.1 + .4 * i) * u ** 2, 3.6 + .9 * i + 1.3 * u, -.1 - l * u], -1), .45 + .35 * u, NAVY * np.where(u > .92, 2.2, 1.35)[:, None], 10, .3)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(V @ man.hip.T + man.at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def trunk(B, man):
    n, m = 210, 360; ph = np.linspace(0, TAU, m, endpoint=False)[None]; sq = lambda x: np.sign(x) * np.abs(x) ** .92; X, Y = sq(np.cos(ph)), sq(np.sin(ph)); z = np.linspace(-1.6, 25, n)[:, None]; a, b = np.interp(z, CHEST[0], CHEST[1]), np.interp(z, CHEST[0], CHEST[2]); x = a * X; front = Y < -.02; br = .5 - .5 * math.cos(TAU * 2 * man.t) if ACTION == 'st' else .3
    open_v = np.where(front, np.interp(z, (4, 10, 19.4, 21), (-4, 0, 5.0, 6.5)), np.interp(z, (10, 18.2, 19.6), (-6, 0, 7))) - np.abs(x); shirt = open_v > 0; neck = front & (np.abs(x) < (z - 17.2) * .85) | (z > 21.4); f = .042 * np.sin(z * 1.1 + 2.2 * np.sin(2 * ph)) * np.exp(-((z - 4) / 5) ** 2) + .035 * np.sin(18 * ph + 2 * np.sin(3 * ph)) * np.exp(-((z + 1.6) / 3.5) ** 2) + .016 * np.sin(5 * ph + .6 * z); f = np.where(neck, 0, f); bust = .40 * np.exp(-((np.abs(x) - 3.6) / 2.6) ** 2 - ((z - 13.2) / 3) ** 2) * front
    d = np.where(shirt, -.35, .30) - .25 * neck + .28 * np.exp(-(open_v / .55) ** 2) * ~neck + bust; grow = 1 + .018 * br * np.sin(np.clip(z / 20, 0, 1) * math.pi); P = xyz([(a + d) * X * (1 + f) * grow, (b + d) * Y * (1 + f) * (1 + 1.6 * (grow - 1)), z], -1)
    C = np.broadcast_to(CREAM, P.shape) * (1 + 2.4 * f)[..., None]; C = C * (1 - .16 * np.clip(noise((n, m), (7, 12), 17), 0, 1))[..., None]; C = paint(C, front & (np.abs(x - .1) < .10) & ~shirt, CREAM * .55); C = paint(C, (np.abs(np.abs(X) - .93) < .016) & (z > 10) & (z < 18.5), NAVY * 1.4); C = paint(C, shirt, GREEN * (1.15 + 2.5 * f)[..., None]); C = paint(C, np.abs(open_v + .1) < .62, NAVY * 1.4); C = paint(C, np.abs(open_v + .1) < .10, NAVY * 2.6); C = worn(C, 20, .22); C = paint(C, neck, SKIN * .86); B.grid(man.body(P), C)


HAIR_ROWS = ((5.75, .1, .7, .1), (5.35, 1.9, .75, 2.1), (4.3, 3.0, .8, 3.4), (2.5, 3.5, .9, 4.1), (0, 3.6, 1.15, 4.25), (-2.5, 3.45, 1.7, 4.0), (-4.5, 3.1, 2.6, 3.6), (-6.5, 2.6, 3.8, 2.8), (-8.3, 1.8, 4.8, 1.9), (-9.8, .15, 5.5, .15))
TAIL = np.random.default_rng(21).random((90, 6))
KNOT = np.random.default_rng(8).random((50, 5))


COMB = np.random.default_rng(33).random((150, 5))
def combed(G, sw, knot):
    """The front hair: combed up and back from a hairline across the forehead and the temples to the knot, so the face is free. A few thin locks fall in front of the ears."""
    R = np.array((3.42, 3.95, 5.55)); v = np.linspace(0, 1, 24)[:, None]; e = knot / R; e = e / np.linalg.norm(e)
    for layer in (0, 1):      # a closed layer below, single strands of uneven colour above
        for i, q in enumerate(COMB[:90 + 60 * layer]):
            a = ((i + q[0]) / (90 + 60 * layer) * 2 - 1) * 1.62; x = abs(a); z = np.interp(x, (0, .30, .62, .85, 1.0, 1.25, 1.62), (3.55, 3.75, 3.80, 3.0, 1.7, .30, -1.2)) + (.45 * (q[1] - .5) if layer else .15); k = z / R[2]; d = np.array((math.sin(a) * math.sqrt(1 - k * k), -math.cos(a) * math.sqrt(1 - k * k), k)); P = d + (e - d) * v; P = P / np.linalg.norm(P, axis=1, keepdims=True) * R * (1.0 + .035 * layer * (1 + q[2]) + .05 * np.sin(math.pi * v)); P[:, 2] = np.minimum(P[:, 2], 5.75)
            G.tube(P, np.interp(v[:, 0], (0, .10, .7, 1), (.10, .34, .30, .22)) * ((.7 + .5 * q[3]) if layer else 1.25), HAIR * ((.7 + 2.3 * q[4] ** 2) * (1 + .5 * np.sin(math.pi * v)) if layer else .85), 6)
    w = np.linspace(0, 1, 24)
    for s in (-1, 1):
        for i, q in enumerate(COMB[7:13] if s > 0 else COMB[20:25]): z = 1.6 - (8.4 + 2.4 * q[1]) * w; G.tube(xyz([s * (3.25 + .40 * np.sin(2.6 * w) + .30 * q[0]) + .7 * sw(1 + q[2]) * w ** 2, -1.35 + .9 * q[3] - .5 * w + .25 * np.sin(4 * w + 6 * q[4]), z], -1), np.interp(w, (0, .2, .7, 1), (.10, .36, .30, .04)), HAIR * (.7 + 1.3 * q[4]), 6)


def head(B, man, blink):
    """Long loose hair; the upper hair goes into a small knot with a white band, whose two ends fall on the hair at the back."""
    G = Body(); man_face(G, SKIN, HAIR * .8, blink, .5); sw = lambda lag: .5 * man.flow(lag); hair_mass(G, HAIR, sw, HAIR_ROWS, 3.4); locks(G, HAIR * 1.7, sw, 210, 5, 3.55, -7.2, 1.62); u = np.linspace(0, 1, 16); T = np.array((0, 2.2, 5.5)); combed(G, sw, T)
    v = np.linspace(0, 1, 26)
    for i, q in enumerate(TAIL):      # loose locks of different length on the back
        a = (i + q[0]) / len(TAIL) * 2 - 1; low = -9.2 - 5.6 * q[1] ** 1.3 * (1 - .45 * a * a); z = -1.0 + (low + 1.0) * v; y = np.interp(z, (-15, -10, -7, -4.5, -2, 0), (7.4, 7.2, 6.75, 6.2, 5.75, 5.45)) * (1 - .30 * a * a) + .45 * q[2]; G.tube(xyz([3.7 * a * (1 - .32 * v) + .7 * (q[3] - .5) * np.sin(4 * v + 6 * q[4]) * v + .8 * sw(1 + 1.2 * q[2]) * v ** 2, y, z], -1), np.interp(v, (0, .15, .7, 1), (.10, .42, .36, .03)) * (.7 + .6 * q[4]), HAIR * (.6 + 1.9 * q[5] ** 1.6), 6)
    for i, q in enumerate(KNOT[:26]): a = i * 2.4; o = 1.05 * math.sqrt(q[0]); G.tube(xyz([math.cos(a) * o * (1 + .6 * np.sin(u * 3)), T[1] + math.sin(a) * o * (1 + .6 * np.sin(u * 3)) + .9 * u, T[2] + 1.9 * np.sin(u * 1.7) - .5 * o * u], -1), np.interp(u, (0, .5, 1), (.42, .50, .20)), HAIR * (.8 + 1.8 * q[4]), 7)
    w = np.linspace(0, 1, 26)[:, None]; th = np.linspace(0, TAU, 40, endpoint=False)[None]; fold = .10 * np.sin(5 * th + 5 * w) + .06 * np.sin(11 * th - 3 * w); G.tube(T + xyz([0 * w[:, 0], .9 * w[:, 0], -.5 + 3.0 * w[:, 0]], -1), np.interp(w, (0, .15, .30, .60, .85, 1), (1.35, 1.40, 1.05, 1.50, 1.25, .5)) * (1 + fold), WHITE * (1 + 1.8 * fold)[..., None], 40, 1., ('carried', (1, 0, 0))); u = np.linspace(0, 1, 40)
    for s, l in ((-1, 10.5), (1, 12.5)): z = T[2] - l * u ** 1.15; y = np.interp(z, (-13, -8, -5.5, -3, 0, 2.5, 4.3, 5.4), (7.8, 7.9, 7.3, 6.5, 5.95, 5.55, 4.75, 3.2)) + .25; G.tube(xyz([s * (.35 + 1.0 * u) + .8 * sw(1.2 + .5 * s) * u ** 2, y, z], -1), .42 + .25 * u, WHITE * (.95 + .10 * np.sin(17 * u))[:, None], 10, .30, ('carried', (1., 0, 0)))
    yaw, nod = man.q['head']; at = man.at + man.chest @ (0, -.9, 27.2)
    for V, C, F in zip(G.V, G.C, G.F): B.V.append(nod_and_turn(V, float(yaw), float(nod)) @ man.chest.T + at); B.C.append(C); B.F.append(F + B.n)
    B.n += G.n


def person(f):
    t = f / (FRAMES - 1) if ACTION == 'die' else .5 * f / FRAMES if ACTION == 'st' else f / FRAMES; man = Man(t); man.t = t; B = Body(); trunk(B, man); skirt(B, man)
    for k in (-1, 1): leg(B, man, k); arm(B, man, k)
    head(B, man, ACTION == 'die' and t > .86 or ACTION == 'bat' and .25 < t < .72)
    if ACTION == 'die': B.V = [np.concatenate([V[:, :2], np.where(V[:, 2:] < 1.2, .15 + 1.05 * np.exp((np.minimum(V[:, 2:], 1.2) - 1.2) / 1.05), V[:, 2:])], 1) for V in B.V]      # nothing goes into the ground
    return B


render(RID, person, SIZE, (FOOT[0] - .7, FOOT[1]), FRAMES, gamma=GAMMA, gain=GAIN, lift=-1.6, tall=.945)
