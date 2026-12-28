"""Eleven recipes. Copy one into your own scenes.py and change it. Look at one: ./short look cookbook 06"""
from kit import *
from kit.people import stand, swing, bend
EYE, TGT = np.array([.5, 1.75, 4.3]), np.array([0, .95, 0]); CH = .30      # height of the button cap over the box

def desk(S, press, tip):
    """01 and 11: a thing that is pushed. The cap follows the finger."""
    T = S.T; w = 2*np.pi*(T+S.start)*7/19.625; eye = EYE+np.c_[.16*np.sin(w), .07*np.sin(2*w), 0*w]; m = smooth(S.at(.75), S.at(1.3), T)[:, None] if S.id == "01" else np.zeros((len(T), 1)); tgt = TGT*(1-m)+np.array([0, .6, 0])*m; eye = eye*(1-m)+np.array([.1, 1.0, 1.0])*m
    S.studio(eye, tgt, floor=0); S.add(S.box((1.7, .45, 1.3), plain((.16, .17, .19), .45), r=.12), pos=(0, .225, 0)); S.add(S.rod((0, .4, 0), (0, .50, 0), .50, STEEL))
    v, f = lathe(spline([(1e-3, CH), (.12, CH), (.25, CH-.008), (.38, CH-.06), (.41, CH-.14), (.41, 0)], 50), 120); red = S.material({**glossy((.80, .02, .02)), "inputs": {**glossy((.80, .02, .02))["inputs"], "emission_color": [1., .08, .04], "emission_luminance": 0.}}, emission_luminance=.9*(press > .05)); S.add(S.mesh((v, facing(v, f, v*[1, .2, 1]+[0, .02, 0])), red), pos=np.c_[0*T, .50-.13*press, 0*T])
    S.add(hand(S, pos=np.c_[0*T, tip, 0*T], pose="point", idle=.4), rot=euler(-20)); S.camera(eye, tgt, 60, fstop=8)
def take01(S):
    T = S.T; p = keys(T, (0, 0), (S.at(.56), 0), (S.at(.68), 1), (9, 1)); desk(S, p, keys(T, (0, 1.05), (S.at(.40), 1.05), (S.at(.56), .81), (S.at(.68), .68), (9, .68)))
def take11(S): T = S.T; desk(S, 0*T, keys(T, (0, 2.6), (.75, 1.05), (9, 1.05)))

def take02(S):
    """A beating organ: two quick swellings, then rest. scale takes one number for each axis."""
    T = S.T; b = sum(np.exp(-((T-t0)/.055)**2)+.55*np.exp(-((T-t0-.20)/.07)**2) for t0 in (.16, .86)); eye = orbit(keys(T, (0, -35), (3, 60)), 8, keys(T, (0, 5.2), (.3, 7.4), (3, 7.0)), (0, 0, 0))
    S.studio(eye, (0, 0, 0), size=1.6, floor=None); S.add(organ(S, "heart", size=2.), scale=np.c_[1+.10*b, 1-.05*b, 1+.10*b], rot=euler(0, 0, -8)); S.camera(eye, (0, 0, 0), 60, fstop=9)

def take03(S):
    """Organs in their real places (center=False): they fit together. Growing about a point: pos = point * (1 - scale)."""
    T = S.T; c = np.array([0, 12., 1.]); br = smooth(S.at(3.0), S.at(4.7), T); q = 1+.13*br; lungs = np.array([0, 12.7, .9]); eye = orbit(keys(T, (0, -50), (4, 40)), 4, keys(T, (0, 11.5), (1.3, 10.), (4, 8.6)), c); S.studio(eye, c, center=c, size=3., floor=None)
    rib = np.c_[1+.05*br, 1+.025*br, 1+.07*br]; top = np.array([0, 13.6, .3]); S.add(organ(S, "ribs", center=False), scale=rib, pos=top*(1-rib)); S.add(organ(S, "spine", center=False)); S.add(organ(S, "heart", center=False)); S.add(organ(S, "lungs", center=False), scale=.90*q, pos=lungs*(1-.90*q)[:, None]); S.camera(eye, c, 60, fstop=11)

def take04(S):
    """Cutaway: cut removes a part of an organ. A material whose glow changes over time."""
    T = S.T; c = np.array([0, 15.35, .85]); on = smooth(S.at(6.4), S.at(6.8), T)*(1+.25*np.sin(9*T)); half = lambda v: v[:, 0] > .02; eye = orbit(keys(T, (0, 5), (1.0, 62), (4, 88)), 6, keys(T, (0, 9.), (1.2, 7.6), (4, 5.6)), c); tgt = c+np.array([0, .25, 0])*smooth(1., 2., T)[:, None]; S.studio(eye, tgt, center=c, size=2., floor=None)
    for n in ("skull", "jaw", "teeth"): S.add(organ(S, n, center=False, cut=half))
    m = S.material(flesh((.95, .55, .50), (.72, .30, .30), 9., veins=.7), glow=.42*on); [S.add(organ(S, n, center=False, mat=m)) for n in ("brain", "cerebellum", "brainstem")]; S.camera(eye, tgt, 60, fstop=11)

def take05(S):
    """A person with an own pose and a face that changes. 17 units tall."""
    T = S.T; stop = .95
    def step(h, t):
        stand(h, t); k = 1-float(smooth(stop-.25, stop+.1, t)); p = 2*np.pi*t*.95+.6
        for s, q in (("L", p), ("R", p+np.pi)): swing(h, "upperleg01", s, pitch=k*24*np.sin(q)); bend(h, "lowerleg01", s, k*(6+36*max(0, np.cos(q))**1.5)); swing(h, "upperarm01", s, pitch=-k*20*np.sin(q))
    z = keys(T, (0, -9), (stop, 0), (9, 0)); m = smooth(S.at(8.15), S.at(8.85), T)[:, None]; face = np.array([0, 15.6, .8]); eye = np.array([10., 11., 44.])*(1-m)+np.array([2.6, 15.9, 11.])*m; tgt = np.c_[0*T, 0*T+9., z]*(1-m)+face*m; S.studio(eye, tgt, floor=0, center=(0, 9, 0), size=9.)
    S.add(person(S, step, gender="female", hair="long", suit="female_casualsuit01", face={"smile": smooth(S.at(8.45), S.at(8.75), T)}), pos=np.c_[0*T, 0*T, z]); S.camera(eye, tgt, 60, fstop=5.6)

def take06(S):
    """Melting: all vertices for every frame. A cube is a ball with a high exponent; it falls to 2 while the block sinks."""
    T = S.T; u = smooth(-.1, 1.15, T); v, f = sphere(90); V = []
    for q in u: p = 9-6.6*q; w = v/((np.abs(v)**p).sum(1)**(1/p))[:, None]*[.55+.18*q, .55*(1-.80*q), .55+.18*q]; w[:, 1] += .55*(1-.80*q)+.02; V.append(w+.03*q*(fbm(v*3, 3, 2)-.5)[:, None]*v)
    eye = orbit(keys(T, (0, -20), (2, 35)), 14, 5.4, (0, .4, 0)); S.studio(eye, (0, .45, 0), floor=0, size=1.); S.add(S.morph(np.array(V), f, plain((.72, .90, .98), .07, transmission_weight=.80, specular_ior=1.31, coat_weight=1., coat_roughness=.03)))
    S.add(S.ball(1., plain((.62, .84, .93), .04, transmission_weight=.7, specular_ior=1.33)), scale=np.c_[.5+.75*u, .012+.02*u, .5+.65*u]); S.camera(eye, (0, .45, 0), 60, fstop=8)

def take07(S):
    """Things that fall and come to rest: a resting place for each, a start time for each, one small bounce."""
    T = S.T; C = [(.85, .05, .04), (.95, .60, .04), (.05, .35, .80), (.05, .55, .25)]; eye = orbit(keys(T, (0, -30), (3, 45)), 10, keys(T, (0, 5.2), (3, 4.)), (0, .7, 0)); S.studio(eye, (0, .72, 0), floor=0); S.add(jar(S, r=.5, h=1.3))
    for i in range(12): k, a = i//4, np.pi/2*(i % 4)+np.pi/4*(i//4); x, z, y = .22*np.cos(a), .22*np.sin(a), .17+.252*k; t = .28+.09*i; S.add(S.ball(.148, glossy(C[(i+k) % 4])), pos=np.c_[0*T+x, keys(T, (t-.28, 3.4), (t, y), (t+.07, y+.10), (t+.14, y), (9, y)) if t > .28 else keys(T, (0, 3.4), (t, y), (t+.07, y+.10), (t+.14, y), (9, y)), 0*T+z])
    S.camera(eye, (0, .72, 0), 60, fstop=8)

def take08(S):
    """Flame and smoke. Smoke = soft particles."""
    T = S.T; out = S.at(12.95); on = T < out+.08; v, f = lathe(spline([(1e-3, 0), (.075, .08), (.085, .17), (.05, .32), (1e-3, .52)], 50), 48); lean = 5*np.sin(11*T)+3*np.sin(23*T)+38*smooth(out-.10, out+.06, T); eye = keys(T, (0, (.3, 1.5, 3.4)), (out, (.2, 1.5, 3.0)), (3, (-.3, 2.3, 3.5))); tgt = keys(T, (0, (0, 1.25, 0)), (out, (0, 1.3, 0)), (3, (0, 1.75, 0)))
    S.studio(eye, tgt, floor=0, k=.55, key=.7); wax = spline([(1e-3, .98), (.18, .97), (.27, 1.02), (.30, .98), (.31, .90), (.31, .6), (.31, .3), (.31, 0)], 120); g = lathe(wax, 96); S.add(S.mesh((g[0], facing(g[0], g[1], np.c_[g[0][:, 0], g[0][:, 1]-.5, g[0][:, 2]])), plain((.93, .88, .74), .4, subsurface_weight=.6, subsurface_color=(1., .82, .55), subsurface_radius=.12)))
    S.add(string(S, spline([(0, .95, 0), (.01, 1.08, 0), (.03, 1.17, 0)], 20), .014, plain((.03, .025, .02), .9))); S.add(S.mesh((v, f), glow((1., .42, .07), 2.4), visible_shadow=False), pos=(.02, 1.13, 0), rot=np.array([rotm((0, 0, 1), -a) for a in lean]), show=on)
    r = np.random.default_rng(5); n = 260; b = out+.02+np.sort(r.uniform(0, 1.2, n)); S.add(S.particles(np.c_[.03+.015*r.normal(0, 1, n), 1.2+0*b, .015*r.normal(0, 1, n)], np.c_[.10*np.sin(9*b), r.uniform(.9, 1.1, n), .08*np.cos(7*b)], b, r.uniform(.7, 1.1, n), .055, (.9, .92, .95), gravity=.1, drag=.5, wobble=.05, soft=1., alpha=.30, glow=.15)); S.camera(eye, tgt, 60, fstop=8)

def take09(S):
    """Something that grows: a tube along a path, cut off at the length it has reached."""
    T = S.T; g = smooth(S.at(14.75), S.at(15.75), T); r = np.random.default_rng(3); eye = keys(T, (0, (.3, .8, 4.6)), (.9, (.1, -.55, 3.0)), (1.6, (.2, .0, 4.0)), (4, (.3, .25, 4.2))); tgt = keys(T, (0, (0, .2, 0)), (.9, (0, -.65, 0)), (1.6, (0, -.1, 0)), (4, (0, .05, 0))); S.studio(eye, tgt, floor=None, size=1.4)
    v, f = sphere(150); p = 14; w = v/((np.abs(v)**p).sum(1)**(1/p))[:, None]*[1.6, .9, .7]; w = w+(fbm(w*3, 4, 2)-.5)[:, None]*.13*v; S.add(S.mesh((w, f), rough((.27, .145, .07), (.115, .062, .034), 7., .9, .1)), pos=(0, -.9, -.72)); n = 90; a, b = sphere(10); S.add(S.copies((a*(1+.25*(fbm(a*2, 2, 1)-.5))[:, None], b), rough((.42, .36, .30), (.24, .20, .16), 3.), np.c_[r.uniform(-1.5, 1.5, n), r.uniform(-1.6, -.1, n), r.uniform(-.06, .02, n)], None, r.uniform(.02, .07, n)))
    seed = np.array([0, -.75, .06]); V, F = sphere(60); V = V*[.20, .15, .13]; S.add(S.mesh((V-np.exp(-((V[:, 0])**2/.006))[:, None]*[0, .03, 0]*np.sign(V[:, 1:2]), F), glossy((.62, .22, .07), .3)), pos=seed, rot=rotm((0, 0, 1), 20))
    def grow(pts, r0, col, late=0.):
        P = spline([seed+np.array(q) for q in pts], 200); q = np.clip((g-late)/(1-late), .002, 1); s = np.linspace(0, 1, 60); S.add(string(S, np.array([np.stack([np.interp(s*x, np.linspace(0, 1, 200), P[:, j]) for j in range(3)], 1) for x in q]), r0, col)); return np.array([[np.interp(x, np.linspace(0, 1, 200), P[:, j]) for j in range(3)] for x in q])
    green, white = plain((.25, .58, .10), .4, coat_weight=.4), plain((.93, .88, .74), .5); tip = grow([(0, .08, .03), (.10, .45, .05), (-.05, .85, .03), (.02, 1.45, .02)], .045, green, .15); grow([(0, -.08, .03), (-.05, -.35, .05), (.06, -.75, .03)], .03, white); [grow([(0, -.04, 0), (.17*s, -.32, .05), (.36*s, -.5, .03)], .016, white, .4) for s in (-1, 1)]
    leaf, lf = sphere(40); leaf = leaf*[.30, .03, .15]+[.30, 0, 0]; leaf[:, 1] += .12*np.sin(leaf[:, 0]*4); [S.add(S.mesh((leaf*[s, 1, 1], lf if s > 0 else lf[:, ::-1]), green), pos=tip, scale=smooth(.55, 1., g)+1e-3, rot=rotm((0, 0, 1), 18*s)) for s in (-1, 1)]; S.camera(eye, tgt, 60, fstop=8)

def take10(S):
    """A ball with a slice taken out: shells without the slice, plus flat rings on the two cut faces."""
    T = S.T; on = smooth(S.at(16.9), S.at(17.6), T); c = np.zeros(3); eye = orbit(keys(T, (0, 15), (4, 62)), 16, keys(T, (0, 3.4), (.7, 8.4), (4, 7.6)), c); S.studio(eye, c, size=1.8, floor=None); v, f = sphere(150); keep = f[~((v[f].mean(1)[:, 0] > 0) & (v[f].mean(1)[:, 2] > 0))]; land = fbm(v*2.1, 5, 4); high = smooth(.50, .56, land)
    sea = plain((.02, .16, .42), .16, coat_weight=.6); S.add(S.mesh((v*1.5, keep), {**sea, "double_sided": True})); S.add(S.mesh((v*(1.485+.035*high)[:, None], keep), rough((.20, .42, .12), (.46, .38, .20), 3., .5, .2)))
    hot = lambda c0, p: S.material({"inputs": {"base_color": list(c0), "specular_roughness": .7, "emission_color": list(c0), "emission_luminance": 0.}}, emission_luminance=p*(.15+on))
    for r0, r1, m in ((1.41, 1.5, rough((.36, .25, .17), (.20, .13, .09), 6.)), (.80, 1.41, hot((.80, .16, .03), .28)), (.42, .80, hot((1., .42, .04), .7))):
        a = np.linspace(-np.pi/2, np.pi/2, 121); q = np.linspace(r0, r1, 12); y = np.outer(q, np.sin(a)).ravel(); x = np.outer(q, np.cos(a)).ravel(); g = gridf(12, 121); [S.add(S.mesh((P, facing(P, g, d)), {**m, "double_sided": True} if isinstance(m, dict) else m)) for P, d in ((np.c_[0*x, y, x], [1., 0, 0]), (np.c_[x, y, 0*x], [0, 0, 1.]))]
    S.add(S.ball(.42, hot((1., .70, .22), 1.8))); S.camera(eye, c, 60, fstop=11)
