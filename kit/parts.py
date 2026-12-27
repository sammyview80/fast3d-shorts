"""Ready parts: a posable realistic hand, human organs and bones, and a few props. Each takes the Scene first and returns a node to S.add()."""
import numpy as np
from .geo import *
from .scene import *
_CACHE = {}
def _npz(p): return _CACHE.setdefault(p, np.load(f"{ASSETS}/{p}"))

def hand(S, pos=(0, 0, 0), rot=np.eye(3), pose="pinch", gap=.3, to=None, mix=0., mirror=False, sleeve=(.44, .45, .47), idle=1., scale=1.):
    """Left hand with a sleeve, real size (scale 1 = 10 cm units). mirror=True gives a right hand.
    pose: "pinch" (index finger and thumb hold something `gap` units wide, .005 to .5), "point", "open", "cup", "fist".
    pos: for pinch the point between the two finger pads, for point the fingertip, for the others the middle of the palm.
    With rot = 1 the wrist is above (+Y) and the fingers hang down; pinch: index at -X, thumb at +X; open, cup, fist: the palm looks along +Z.
    to, mix: blend to a second pose, mix 0 to 1 over S.T (open to fist = grab)."""
    z = _npz("hand/hand.npz"); names, heads, n = z["names"], z["heads"], len(S.T)
    def state(name):
        if name != "pinch": M = np.broadcast_to(z[name], (n, *z[name].shape))
        else: g = np.clip(np.broadcast_to(gap, n), z["gap"][0], z["gap"][-1]); i = np.clip(np.searchsorted(z["gap"], g)-1, 0, len(z["gap"])-2); u = ((g-z["gap"][i])/(z["gap"][i+1]-z["gap"][i]))[:, None, None, None]; M = z["pinch"][i]*(1-u)+z["pinch"][i+1]*u
        return M
    M = np.array(state(pose))
    if to: u = np.broadcast_to(mix, n)[:, None, None, None]; M = M*(1-u)+state(to)*u
    P = np.einsum("tbij,bj->tbi", M[..., :3, :3], heads)+M[..., :3, 3]; q, _, r = np.linalg.svd(M[..., :3, :3]); Q = q @ r   # nearest rotation: a blend of two is not quite one
    v, nr, f, h, h0, mi = z["v"], z["n"], z["f"], heads, heads, np.array([-1., 1, 1]) if mirror else np.ones(3); Q = Q*mi[:, None]*mi; P = P*mi; h = h*mi; tag = S.name("hand"); js = []
    if sleeve is not None: w, e = (h0[list(names).index(q)] for q in ("wrist.L", "lowerarm01.L")); f = f[~((z["v"]-w) @ unit(e-w) > .08)[f].any(1)]      # no bare arm behind the sleeve
    side = f[:, ::-1] if mirror else f
    for b, k in enumerate(names):
        wob = np.array([rotm((1, 0, 0), a) for a in idle*1.2*np.sin(2.1*S.T+b)]) if k[:7] in ("finger3", "finger4", "finger5") and "-2" in k else None
        R = Q[:, b] if wob is None else Q[:, b] @ wob; js.append(S.put({"type": "node", "name": f"{tag}_{k}"}, pos=P[:, b], rot=R))
    A = f"{ASSETS}/hand/"; col = {**S.img(A+"skin.jpg"), "factor": [.93, .93, .90]}; ib = np.tile(np.eye(4), (len(names), 1, 1)); ib[:, 3, :3] = -h      # column-major
    skin = {"inputs": {"base_color": col, "subsurface_color": col, "subsurface_weight": .28, "subsurface_radius": .012, "subsurface_radius_scale": [1, .37, .2], "specular_roughness": .46, "specular_weight": .7, "specular_ior": 1.4, "geometry_normal": S.img(A+"skin_normal.jpg", True)}}
    body = {"type": "mesh", "name": tag+"_skin", "geometry": S.geometry(v*mi, side, nr*mi, z["uv"], JOINTS_0=S.buf(z["j"], "uvec4"), WEIGHTS_0=S.buf(z["w"], "vec4")), "materials": [skin], "skin": {"joints": [j["name"] for j in js], "inverse_bind_matrices": S.buf(ib.reshape(-1, 16), "mat4")}}
    if sleeve is not None: js[list(names).index("lowerarm02.L")]["children"] = [S.mesh((z["sv"]*mi, z["sf"][:, ::-1] if mirror else z["sf"]), S.fabric(tint=sleeve), uv=z["suv"], n=z["sn"]*mi)]
    return S.group(js, body, pos=pos, rot=rot, scale=10.*scale)

ORGANS = "heart brain cerebellum brainstem lungs liver stomach esophagus trachea kidneys spleen pancreas gallbladder bladder duodenum small_intestine colon diaphragm tongue skull jaw teeth ribs spine arm_bones leg_bones aorta eyeball_left".split()
BONE = rough((.86, .80, .66), (.70, .60, .44), 6., .35, .45, soft=.25)
TISSUE = dict(heart=flesh((.62, .10, .08), (.40, .04, .04), 7.), lungs=flesh((.86, .46, .42), (.70, .28, .27), 8.), brain=flesh((.86, .58, .52), (.66, .32, .30), 9., veins=.8), liver=flesh((.46, .12, .08), (.32, .06, .045), 6.), stomach=flesh((.86, .42, .36), (.70, .24, .22), 6.), kidneys=flesh((.52, .13, .10), (.36, .07, .06), 7.))
def organ(S, name, center=True, size=None, mat=None, cut=None, smooth_=6, **k):
    """A real human organ or bone group from BodyParts3D (CC BY 4.0: put the credit from CREDITS.md in the post). Names: ORGANS.
    center=False keeps the place in the body (feet at 0, standing, facing +Z), so several organs fit together. size: scale the longest side to this many units.
    cut: a function v -> True for the triangles' vertices to remove, for a cutaway, for example lambda v: v[:, 2] > 0."""
    v, f = _mesh(name, smooth_); v = v*10.
    if center: v = v-(v.min(0)+v.max(0))/2
    if size: v = v*size/np.ptp(v, 0).max()
    if cut is not None: f = f[~cut(v)[f].any(1)]
    mat = mat or (BONE if name in ("skull", "jaw", "teeth", "ribs", "spine", "arm_bones", "leg_bones") else TISSUE.get(name, flesh())); mat = {**mat, "double_sided": True} if cut is not None else mat; return S.mesh((v, f), mat, **k)
def _mesh(name, k=6):
    """Smoothed (v, f) in metres."""
    if (name, k) not in _CACHE:
        assert name in ORGANS, f"{name}: choose one of {ORGANS}"; z = _npz("anatomy/organs.npz"); v, f = z[name+"_v"].astype(float), z[name+"_f"].astype(int)
        while len(f) < 40000: v, f = split(v, f)
        _CACHE[name, k] = relax(v, f, k), f
    return _CACHE[name, k]
def cavity(S, mat=None, r=1., folds=.10, squeeze=0., n=200, **k):
    """The inside of a stomach, gut or throat: a wet room of radius r with deep folds, seen from inside. squeeze (n) 0 to 1: the walls close in waves."""
    v, f = sphere(n); a = np.arctan2(v[:, 2], v[:, 0]); w = a*5+1.6*fbm(v*2.2, 3, 2)*6; h = folds*(np.abs(np.sin(w))**.6)*(1-v[:, 1]**2)+.5*folds*fbm(v*4, 3, 5); base = v*(r*(1-h))[:, None]; sq = np.broadcast_to(squeeze, len(S.T)); wave = [base*(1-.45*q*(.5+.5*np.sin(5*v[:, 1]+4*t))[:, None]*[1, .25, 1]) for q, t in zip(sq, S.T)]
    mat = mat or flesh((.92, .42, .36), (.76, .22, .21), 7., glow=.16); f = f[:, ::-1]; return S.morph(wave, f, mat, tol=.004*r, **k) if np.ptp(sq) > 0 or sq[0] > 0 else S.mesh((base, f), mat, **k)

# ---- props
def magnifier(S, r=.45, **k):
    """Brass magnifying glass: ring round the origin in the XY plane, handle down (-Y)."""
    a = np.linspace(0, 2*np.pi, 160, endpoint=False); ring = tube(np.c_[r*np.cos(a), r*np.sin(a), 0*a][np.r_[0:160, 0]], .035*r/.45, 20); lens = lathe(np.r_[[(1e-4, .012)], np.c_[(r-.01)*np.linspace(.05, 1, 20), .012*(1-np.linspace(.05, 1, 20)**2)], np.c_[(r-.01)*np.linspace(1, .05, 20), -.012*(1-np.linspace(1, .05, 20)**2)], [(1e-4, -.012)]]); q = lens[0] @ rotm((1, 0, 0), 90).T; return S.group(S.mesh(ring, BRASS), S.mesh((q, facing(q, lens[1], q*[1, 1, 60])), GLASS, visible_shadow=False), S.rod((0, -r, 0), (0, -r-1., 0), .055, BRASS), **k)
def jar(S, r=.6, h=1.4, wall=.03, **k):
    """Open clear glass jar standing on y = 0. Thin glass: things inside stay clear."""
    p = [(1e-3, .02), (r*.9, .02), (r, .10), (r, h*.88), (r*.94, h*.95), (r*.97, h)]; return S.mesh(lathe(spline(p, 90), 160), pm("liquid", True, tint=(.80, .95, .95), body=.02, edge=.6), visible_shadow=False, **k)
def pan(S, r=1.4, h=.32, mat=None, handle=True, **k):
    """Frying pan, its cooking surface on y = 0, handle to +X."""
    mat = mat or plain((.035, .036, .04), .32, coat_weight=.4, coat_roughness=.2); a = np.linspace(0, np.pi/2, 14); c = .12; p = [(1e-3, 0), *[(r-c+c*np.sin(q), c-c*np.cos(q)) for q in a], (r+.08, h), (r+.13, h+.005), (r+.13, h-.03), (r+.05, .05), (r-.10, -.06), (1e-3, -.06)]; v, f = lathe(p, 200); m = [S.mesh((v, facing(v, f, [0, 0, 0]+np.where(np.arange(len(v))[:, None] < 200*15, [0, 1., 0], [0, -1., 0]))), mat)]
    if handle: m.append(S.mesh(tube(spline([(r+.05, h-.08, 0), (r+.6, h+.02, 0), (r+1.6, h+.22, 0), (r+2.4, h+.26, 0)], 60), np.interp(np.linspace(0, 1, 60), [0, .2, .6, 1], [.09, .10, .14, .11]), 24), plain((.05, .05, .055), .5)))
    return S.group(m, **k)
def string(S, path, r=.02, mat=None, **k):
    """Rope or thread. path (n frames, m points, 3) moves; (m, 3) stands still."""
    path = np.asarray(path, float); mat = mat or plain((.95, .62, .02), .6)
    if path.ndim == 2: return S.mesh(tube(path, r), mat, **k)
    V = [tube(p, r) for p in path]; return S.morph([v for v, _ in V], V[0][1], mat, **k)
