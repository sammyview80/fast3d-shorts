"""The pictures: one function per take. S.T = seconds in the take for every frame, S.at(film second) = that moment in this take. 1 unit = 10 cm."""
from kit import *
RED = glossy((.85, .06, .04)); EYE, TGT = np.array([.2, 1.5, 4.]), np.array([0, 1., 0])      # start = end of the loop
HOLD = np.array([0, 1.55, 0])

def take01(S):
    T = S.T; t = S.at(.45); y = keys(T, (0, 1.55), (t, 1.55), (t+.35, .17), (t+.55, .55), (t+.75, .17), (t+.87, .27), (t+1., .17), (9, .17)); ball = np.c_[0*T, y, 0*T]
    eye = keys(T, (0, EYE), (t, EYE), (t+.6, (.6, 1.0, 3.0)), (3, (1.4, 1., 2.8))); tgt = keys(T, (0, TGT), (t, TGT), (t+.6, (0, .5, 0)), (3, (0, .5, 0)))
    S.studio(eye, tgt, floor=0); S.add(jar(S, r=.45, h=.9)); S.add(S.ball(.15, RED), pos=ball)
    up = keys(T, (0, 0), (t+.1, 0), (t+.7, 1.8)); S.add(hand(S, pos=HOLD+up[:, None]*[.2, 1, 0], gap=np.interp(T, [t-.08, t+.05], [.28, .42]), idle=.4)); S.camera(eye, tgt, 60, fstop=8)

def take02(S):
    T = S.T; b = S.at(2.9); az = keys(T, (0, 20), (b, 180), (b+.6, 363), (9, 363)); m = smooth(b, b+.6, T)[:, None]; tgt = np.array([0, .5, 0])*(1-m)+TGT*m; eye = orbit(az, 10, 3.2, (0, .5, 0))*(1-m)+EYE*m
    S.studio(eye, tgt, floor=0); S.add(jar(S, r=.45, h=.9)); S.add(S.ball(.15, RED), pos=keys(T, (0, (0, .17, 0)), (.5, (.15, .17, .1)), (9, (.18, .17, .1))), show=T < b+.2)
    q = keys(T, (0, 3.6), (b+.1, 3.6), (b+.6, 1.55), (9, 1.55)); p = np.c_[0*T, q, 0*T]; S.add(hand(S, pos=p, gap=.28, idle=.4)); S.add(S.ball(.15, RED), pos=p, show=T >= b); S.camera(eye, tgt, 60, fstop=8)
