"""The pictures: one function per take. S.T = seconds in the take, S.at(film second) = the same moment in this take."""
import numpy as np
from kit import *
AMBER = plain((.93, .50, .035), .20, coat_weight=1., coat_roughness=.04, subsurface_weight=.35, subsurface_color=(.95, .55, .05), subsurface_radius=.05)
CREAM = (.93, .80, .55)
def corn(v, h=1.):
    """Bends a ball into a corn kernel: tip down, wide flat crown with a dent. h = height."""
    w = .60+.40*smooth(-.9, .5, v[..., 1]); return h*np.stack([.43*v[..., 0]*w, .5*v[..., 1]-.07*np.exp(-(v[..., 0]**2+2*v[..., 2]**2)/.10)*smooth(.1, .95, v[..., 1]), .27*v[..., 2]*w], -1)
def kernel(S, h, **k):
    v, f = sphere(90); return S.group(S.mesh((corn(v, h), f), AMBER), S.ball(.075*h, rough(CREAM, (.80, .62, .34)), pos=(0, -.485*h, 0), scale=(1.1, .9, .9)), **k)
def kitchen(S, eye, tgt, bubbles=None, t0=0., **k):
    S.studio(eye, tgt, floor=-.30, size=1.2, **k); S.add(pan(S, r=1.5, h=.36)); r = np.random.default_rng(4)
    S.add(S.mesh({"std": "cylinder", "radius": 1.42, "height": .004, "segments": 96}, liquid((1., .62, .12), body=.07, edge=.12), pos=(0, .07, 0), visible_shadow=False))
    if bubbles is not None: n = 420; a = r.uniform(0, 6.28, n); q = r.uniform(.8, 1.7, n)*.11; S.add(S.particles(np.c_[bubbles[0]+q*np.cos(a), np.full(n, .07), bubbles[1]+q*np.sin(a)], np.c_[.25*np.cos(a), r.uniform(.05, .3, n), .25*np.sin(a)], t0+r.uniform(0, 3, n)*(S.T[-1]-t0)/3, r.uniform(.10, .26, n), .007, (1., .72, .22), gravity=-1.2, wet=1.))
START = dict(eye=(.15, 1.45, 3.3), tgt=(0, 1.02, 0)); HOLD = np.array([0, .98, 0]); FLAT = euler(20, -58, 0); REST = np.array([.0, .13, .15])

def sway(S): w = 2*np.pi*(S.T+S.start)*6/17.4167; return np.c_[.16*np.sin(w), .07*np.sin(2*w), 0*w]      # six turns in the film, so end and start agree
def take01(S):
    T = S.T; t = S.at(.32); land = S.at(1.1); q = np.clip((T-t)/(land-t), 0, 1)**2; hop = .10*np.maximum(0, np.sin(np.pi*(T-land)/.22))*((T > land) & (T < land+.22))
    pos = HOLD+(REST-HOLD)*q[:, None]+hop[:, None]*[0, 1, 0]+.004*(T > land)[:, None]*np.c_[np.sin(70*T), np.sin(83*T), 0*T]; pos[:, 1] = np.maximum(pos[:, 1], REST[1])
    rot = np.array([euler(20*u, -58*u-360*u*(1-u), 0) for u in q]); c = lambda a, b: keys(T, (0, a), (t+.05, a), (land+.02, b))
    end = S.at(3.05); dive = smooth(S.at(2.1), end, T)**1.6; eye = keys(T, (0, START["eye"]), (t, START["eye"]), (land, (.35, .75, 2.3)), (S.at(2.1), (.10, .62, 1.75)))+0; tgt = keys(T, (0, START["tgt"]), (t, START["tgt"]), (land, (0, .28, .1)), (S.at(2.1), (0, .16, .15)))
    eye = eye+sway(S)*(1-smooth(t, land, T))[:, None]; eye = eye+(np.array([.0, .30, .45])-eye)*dive[:, None]; kitchen(S, eye, tgt, REST[[0, 2]], land)
    S.add(kernel(S, .24), pos=pos, rot=rot); up = keys(T, (0, 0), (t+.1, 0), (t+.6, 1.6)); S.add(hand(S, pos=HOLD+up[:, None]*[.2, 1, 0], gap=np.interp(T, [t-.08, t+.05], [.20, .34]), idle=.4))
    r = np.random.default_rng(2); n = 90; a = r.uniform(0, 6.28, n); S.add(S.particles(np.tile(REST, (n, 1))-[0, .06, 0], np.c_[r.uniform(.2, .8, n)*np.cos(a), r.uniform(.7, 2.3, n), r.uniform(.2, .8, n)*np.sin(a)], np.full(n, land), r.uniform(.3, .6, n), .010, (1., .70, .2), gravity=-6., wet=1.))
    S.camera(eye, tgt, 60, focus=pos, fstop=8)

def take02(S):
    T = S.T; H = 2.4; at = S.at; burst, soft = at(4.96), at(9.95); r = np.random.default_rng(7); n = len(T)
    eye = keys(T, (0, (0, .2, 5.0)), (at(3.84), (.25, .2, 4.4)), (at(4.7), (.10, .16, 2.3)), (at(5.75), (.05, .12, 2.1)), (at(6.7), (-.6, .3, 4.6)), (at(8.8), (-2.0, .6, 4.1)), (at(9.9), (-1.3, -.7, 3.5)), (at(11.36), (.3, -.5, 2.9)), (T[-1]+.01, (.35, -.45, 2.8)))
    tgt = keys(T, (0, (0, 0, 0)), (at(3.84), (0, .05, 0)), (at(4.7), (.08, .22, 0)), (at(5.75), (.05, .24, 0)), (at(6.7), (0, 0, 0)), (at(8.8), (0, 0, 0)), (at(9.9), (0, .05, 0)), (T[-1]+.01, (0, .1, 0)))
    S.studio(eye, tgt, size=1.6); press = smooth(at(6.2), at(11.), T); sh = press*1.6*np.sin(41*T)+.4*np.sin(3*T); beat = 1+.09*press+.018*press*np.sin(2*np.pi*2.2*T)
    v, f = sphere(120); k = corn(v, H); back = S.mesh((k, f[~(v[f][..., 2].mean(1) > .0)]), {**AMBER, "double_sided": True}); a = np.linspace(0, 2*np.pi, 241); rim = corn(np.c_[np.cos(a), np.sin(a), 0*a], H); shell = S.mesh(tube(rim, .055, 14), AMBER)
    # the cut face of the starch, a disc that fills the outline; it becomes wet and wavy
    m = 70; s = np.linspace(0, 1, m)[:, None]; th = np.linspace(0, 2*np.pi, 240, endpoint=False); disc = np.stack([s*np.cos(th), s*np.sin(th), 0*s*th], -1).reshape(-1, 3); face = corn(disc, H*.985); rad = np.repeat(s[:, 0], 240); fc = gridf(m, 240, True); fc = facing(face, fc, [0, 0, 1.])
    b0 = .045*(fbm(face*5, 4, 1)-.5)*(1-rad**6); wet = np.array([smooth(soft, soft+.7, t-.35*(1-(face[:, 1]+H/2)/H)) for t in T]); wave = np.array([.11*np.sin(4.6*face[:, 0]+3.*t+1.5*np.sin(2*face[:, 1]))*np.cos(3.9*face[:, 1]-4.2*t)+.30*(1-rad**2) for t in T])
    V = np.repeat(face[None], n, 0); V[..., 2] += b0*(1-.85*wet)+wave*wet*(1-rad**4); w1 = smooth(soft, soft+.7, T)
    starch = S.morph(V, fc, S.material(flesh(CREAM, (.84, .64, .34), 5., veins=0.), coat=w1, rough=.75-.62*w1, bump=1.-.93*w1, glow=.05+.08*w1, c0=np.array(CREAM)+w1[:, None]*[.03, -.08, -.27], c1=np.array([.84, .64, .34])+w1[:, None]*[.03, -.06, -.16]), tol=.004)
    drops = []; P = [(.10, .24, .17), (-.42, .55, .09), (.45, .62, .10), (-.30, .02, .08), (.42, -.02, .07), (-.12, -.42, .09), (.18, -.62, .06), (-.55, .28, .05), (.02, .72, .06)]
    for i, (x, y, q) in enumerate(P): go = burst+(.0 if i == 0 else .35+.12*i); drops.append(S.ball(q, plain((.62, .88, .97), .03, transmission_weight=.75, specular_ior=1.33, coat_weight=1.), pos=(x, y, .05), scale=np.stack([(1+.25*np.exp(-((T-go)/.05)**2))*(1-smooth(go, go+.22, T))+1e-3]*3, 1)*[1, 1, .7]))
    n2 = 460; i = np.r_[np.zeros(70, int), r.integers(0, 9, n2-70)]; o = np.array([(x, y, .10) for x, y, _ in P])[i]+r.normal(0, .05, (n2, 3)); d = unit(r.normal(0, 1, (n2, 3))*[1, 1, .35]); born = np.r_[burst+np.linspace(0, .28, 70), burst+.35+r.uniform(0, at(9.2)-burst, n2-70)]
    sp, life = d*r.uniform(.25, 1.1, (n2, 1)), r.uniform(.6, 1.2, n2); far = o+sp*((1-np.exp(-2.2*life))/2.2)[:, None]+.175*(life**2)[:, None]*[0, 1, 0]; y = 2*far[:, 1]/H; ok = (far[:, 0]/(.43*H*(.60+.40*smooth(-.9, .5, y))))**2+y**2 < .72      # trapped: only steam that stays inside the shell
    steam = S.particles(o[ok], sp[ok], born[ok], life[ok], .15, (1., 1., 1.), gravity=.35, drag=2.2, wobble=.06, glow=.12, alpha=.20, soft=1.)
    S.add(S.group(back, shell, starch, *drops, steam), rot=np.array([rotm((0, 0, 1), q) for q in sh]), scale=beat)
    u = smooth(at(2.98), at(3.75), T); S.add(S.mesh((k, f[~(v[f][..., 2].mean(1) < .0)]), {**AMBER, "double_sided": True}), pos=u[:, None]*[2.6, .7, 1.6]+[0, 0, .01], rot=np.array([rotm((0, 1, 0), 100*q) for q in u]), show=T < at(3.8)); S.nodes += [S.light((1.6, 1.9, 1.5), (0, 0, 0), 30, .35), S.light((-1.8, -.4, 1.2), (0, 0, 0), 12, .25)]; S.camera(eye, tgt, 60, fstop=7)

def flake_shape(T, t1, t2, R=.31):
    """Popcorn: balls of foam that push out of one middle, the second row later. Every point keeps its direction from the middle."""
    v, f = sphere(170); r = np.random.default_rng(12); m = 30; z = np.linspace(.95, -.9, m); i = np.arange(m); c = unit(np.c_[np.cos(i*2.4)*np.sqrt(1-z*z), z, np.sin(i*2.4)*np.sqrt(1-z*z)]+r.normal(0, .18, (m, 3))); late = i % 3 == 1; go = np.where(late, t2, t1)+r.uniform(0, .10, m); far = r.uniform(.50, .82, m)*R; big = r.uniform(.22, .37, m)*R; tex = R*(.10*(fbm(v*5, 4, 3)-.5)+.05*np.abs(fbm(v*14, 3, 5)-.5)); V = []
    for t in T:
        u = smooth(0, .20, t-go)*(1+.10*np.sin(np.clip((t-go-.1)*22, 0, 2*np.pi))*np.exp(-np.clip(t-go, 0, 9)*7)); d = far*u; q = big*(.25+.75*u); b = v @ c.T*d; h = b*b-(d*d-q*q); x = np.where(h > 0, b+np.sqrt(np.maximum(h, 0)), 0); V.append(v*((np.maximum(x, 0)**16).sum(1)+(.42*R*smooth(0, .2, t-t1)+.10*R)**16)[:, None]**(1/16)+v*tex[:, None]*smooth(0, .2, t-t1))
    return np.array(V), f
def foam_mat(scale): return rough((.95, .90, .78), (.93, .77, .43), scale, .55, .3, soft=.5)      # the pattern sits on the first shape of a morph, which is ten times smaller
def flake(S, t1=-9., t2=-9., **k):
    V, f = flake_shape(S.T, t1, t2); v, g = sphere(60); q = corn(v, .24); foam = S.morph(V, f, foam_mat(60.), tol=.003) if t1 > -1 else S.mesh((V[0], f), foam_mat(7.)); return S.group(foam, *[S.mesh((q, g[~((v[:, 1] > -.25) | (v[:, 2]*s < .1))[g].any(1)]), {**AMBER, "double_sided": True}, pos=(.02, -.13, .08*s), rot=rotm((1, 0, 0), 40*s)) for s in (-1, 1)], **k)
def take03(S):
    T = S.T; at = S.at; pop, two = at(12.5), at(14.15); fall = at(15.0); land = at(15.5); r = np.random.default_rng(3); shake = smooth(0, at(12.2), T)*(T < pop)
    air = keys(T, (0, .0), (pop, .0), (pop+.30, .85), (at(13.4), 1.15), (at(14.3), 1.28), (fall, 1.18), (land, .20), (land+.12, .28), (land+.24, .20), (T[-1]+.3, .20)); pos = REST+np.c_[0*T, air, 0*T]
    eye = keys(T, (0, (.05, .62, 1.35)), (at(12.), (.0, .55, 1.12)), (pop, (.0, .52, 1.10)), (pop+.35, (.3, 1.05, 2.6)), (T[-1]+.3, (.3, 1.05, 2.6))); az = keys(T, (0, 0), (pop+.1, 0), (at(13.3), -25), (at(14.8), 70), (at(15.6), 80), (T[-1]+.3, 84)); m = smooth(pop, pop+.35, T)[:, None]; orb = REST+np.c_[0*T, air*.92+.1, 0*T]+orbit(az, keys(T, (0, 5), (at(14.8), 8), (land, 26), (T[-1]+.3, 28)), keys(T, (0, 2.0), (at(14.), 2.1), (land, 2.2), (T[-1]+.3, 2.7)))
    eye = eye*(1-m)+orb*m; tgt = keys(T, (0, (0, .14, .15)), (pop, (0, .16, .15)), (T[-1]+.3, (0, .16, .15)))*(1-m)+(pos+[0, .02, 0])*m; kitchen(S, eye, tgt, REST[[0, 2]], 0.)
    wob = shake[:, None]*np.c_[np.sin(66*T), np.abs(np.sin(51*T))*1.5, np.sin(73*T)]*.012; rot = np.array([FLAT @ rotm((0, 1, 0), 7*s*np.sin(58*t)) for s, t in zip(shake, T)])
    v, _ = sphere(90); y = np.linspace(.55, -.5, 60); x = .10*np.sign(np.sin(y*23))*np.abs(np.sin(y*23))**.5+.03*np.sin(y*61); line = corn(unit(np.c_[x, y, np.sqrt(np.maximum(.01, 1-x*x-y*y))]), .243); cr = S.at(12.); part = [S.mesh(tube(line[a:a+21], np.interp(np.linspace(0, 1, len(line[a:a+21])), [0, .5, 1], [.0025, .0055, .0025]), 8), glow((1., .93, .72), .9), show=(T >= cr+.05*i)) for i, a in enumerate((0, 20, 39))]
    S.add(S.group(kernel(S, .24), *part), pos=REST+wob, rot=rot, show=T < pop); S.add(flake(S, pop-.10, two), pos=pos, rot=np.array([euler(a, b, 20) for a, b in zip(keys(T, (0, 0), (pop, 0), (pop+.5, 200), (fall, 330), (land, 400), (T[-1]+.3, 404)), keys(T, (0, 0), (pop, 0), (fall, 60), (land, 0), (T[-1]+.3, 0)))]), show=T >= pop)
    n = 70; d = unit(r.normal(0, 1, (n, 3))+[0, .9, 0]); S.add(S.particles(np.tile(REST, (n, 1)), d*r.uniform(1.5, 4., (n, 1)), np.full(n, pop), r.uniform(.5, 1.1, n), .022, (.95, .55, .05), gravity=-3., drag=1.6, stretch=(1.1, .5, .8), seed=5)); n = 60; d = unit(r.normal(0, 1, (n, 3))+[0, .5, 0]); S.add(S.particles(np.tile(REST, (n, 1)), d*r.uniform(.4, 2.2, (n, 1)), np.full(n, pop), r.uniform(.3, .8, n), .16, (1., 1., 1.), gravity=.2, drag=3., glow=.3, alpha=.22, soft=1., seed=6))
    S.camera(eye, tgt, 60, focus=np.where(T[:, None] < pop, REST, pos), fstop=9)

def take04(S):
    T = S.T; at = S.at; grab = at(16.18); back = at(17.15); eye, tgt = np.array(START["eye"]), np.array(START["tgt"]); low = np.array([0, .42, .15]); down = tgt-[0, .42, 0]; m = keys(T, (0, 1), (grab+.06, 1), (at(16.75), 0), (T[-1]+.3, 0))[:, None]
    tg = tgt*(1-m)+down*m; ey = eye*(1-m)+(eye-[0, .1, .2])*m+sway(S); hp = keys(T, (0, (.25, 1.7, .1)), (grab-.03, low), (grab+.04, low), (at(16.62), (.3, 2.7, 0)), (at(16.74), (.3, 2.7, 0)), (back, HOLD), (T[-1]+.3, HOLD)); first = T < at(16.68)
    kitchen(S, ey, tg); S.add(hand(S, pos=hp, gap=np.where(first, np.interp(T, [grab-.06, grab], [.50, .44]), .20), idle=.4)); S.add(flake(S), pos=np.where((T < grab+.02)[:, None], low-[0, .13, 0], hp-[0, .13, 0]), rot=euler(44, 0, 20), show=first); S.add(kernel(S, .24), pos=hp, show=~first)
    S.camera(ey, tg, 60, focus=np.array([0, .9, .1]), fstop=8)
