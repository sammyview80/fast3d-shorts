"""Numpy meshes, noise and motion curves. A mesh is (v, f): vertices (n,3) and triangles (m,3). Y up, 1 unit = 10 cm."""
import numpy as np
from scipy import sparse as sp
from scipy.interpolate import CubicSpline, PchipInterpolator

# ---- motion
def smooth(a, b, t):
    """0 before a, 1 after b, soft in between."""
    x = np.clip((np.asarray(t, float)-a)/(b-a), 0, 1); return x*x*(3-2*x)
def keys(T, *p):
    """Smooth curve through (time, value) pairs, without overshoot. Values may be numbers or tuples."""
    t, v = [q[0] for q in p], np.array([q[1] for q in p], float); return PchipInterpolator(t, v)(np.clip(T, t[0], t[-1]))
def orbit(az, el, dist, center=(0, 0, 0)):
    """Camera positions round a point. az 0 = in front (+Z), 90 = from the right (+X); el up; degrees. Numbers or arrays."""
    az, el, dist = np.broadcast_arrays(np.radians(az), np.radians(el), dist); return np.asarray(center, float)+np.stack([np.sin(az)*np.cos(el), np.sin(el), np.cos(az)*np.cos(el)], -1)*dist[..., None]
def unit(v): v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

# ---- rotations
def rotm(axis, deg):
    a = unit(axis); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def euler(yaw=0, pitch=0, roll=0): return rotm((0, 1, 0), yaw) @ rotm((1, 0, 0), pitch) @ rotm((0, 0, 1), roll)
def quat(m):
    """Rotation matrix to [x, y, z, w]; also right for half turns."""
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(np.asarray(m, float)).as_quat()
def quats(R):
    Q = np.array([quat(r) for r in R])
    for i in range(1, len(Q)):
        if Q[i]@Q[i-1] < 0: Q[i] = -Q[i]
    return Q
def align(a, b):
    """Rotation matrix that turns direction a to b."""
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c)
    if s < 1e-7: return np.eye(3) if a@b > 0 else rotm(np.cross(a, [1, 0, 0] if abs(a[0]) < .9 else [0, 1, 0]), 180)
    return rotm(c/s, np.degrees(np.arctan2(s, a@b)))

# ---- noise
def noise(p, seed=0):
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p-i; f = f*f*f*(f*(f*6-15)+10); r = 0
    def h(a, b, c): n = ((a*73856093) ^ (b*19349663) ^ (c*83492791) ^ (seed*2654435)) & 0xffffffff; n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff)/16777215.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r+h(i[..., 0]+a, i[..., 1]+b, i[..., 2]+c)*(f[..., 0] if a else 1-f[..., 0])*(f[..., 1] if b else 1-f[..., 1])*(f[..., 2] if c else 1-f[..., 2])
    return r
def fbm(p, octaves=4, seed=0): p = np.asarray(p, float); return sum(.5**(k+1)*noise(p*2.03**k+7.3*k, seed+k) for k in range(octaves))/(1-.5**octaves)

# ---- meshes
def normals(v, f):
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); o = np.zeros_like(v, float)
    for k in range(3): np.add.at(o, f[:, k], n)
    return unit(o)
def gridf(n, m, wrap=False):
    """Triangles of an n x m grid of vertices; wrap closes the second direction."""
    i, j = np.meshgrid(np.arange(n-1), np.arange(m if wrap else m-1), indexing="ij"); k = (j+1) % m; a, b, c, d = i*m+j, i*m+k, (i+1)*m+k, (i+1)*m+j; return np.stack([a, b, c, a, c, d], -1).reshape(-1, 3)
def facing(v, f, d):
    """Flip all triangles if needed so that they look along d (one vector per vertex, or one for all)."""
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); d = np.broadcast_to(d, v.shape); return f if (n*d[f[:, 0]]).sum() > 0 else f[:, ::-1]
def join(*M):
    o, V, F = 0, [], []
    for v, f in M: V.append(v); F.append(f+o); o += len(v)
    return np.vstack(V), np.vstack(F)
def sphere(n=64, r=1.):
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2*np.pi, 2*n, endpoint=False), indexing="ij"); v = r*np.stack([np.sin(a)*np.cos(b), np.cos(a), np.sin(a)*np.sin(b)], -1).reshape(-1, 3); return v, facing(v, gridf(n, 2*n, True), v)
def lathe(profile, seg=96):
    """Turn a profile of (radius, height) points round the Y axis: bottles, pans, coins, bowls."""
    p = np.array(profile, float); a = np.linspace(0, 2*np.pi, seg, endpoint=False); return np.stack([p[:, :1]*np.cos(a), np.repeat(p[:, 1:], seg, 1), -p[:, :1]*np.sin(a)], -1).reshape(-1, 3), gridf(len(p), seg, True)
def spline(points, n):
    q = np.array(points, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return CubicSpline(s, q)(np.linspace(0, s[-1], n))
def tube(path, r, seg=16):
    """Tube with closed ends along a polyline; r is one radius or one per point. Strings, pipes, vessels, tentacles."""
    p = np.asarray(path, float); r = np.broadcast_to(r, len(p)); t = unit(np.gradient(p, axis=0)); u = unit(np.cross(t[0], [0, 0, 1.] if abs(t[0][2]) < .9 else [1., 0, 0])); a = np.linspace(0, 2*np.pi, seg, endpoint=False); V = []
    for q, ti, ri in zip(p, t, r): u = unit(u-ti*(u@ti)); V.append(q+ri*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*np.cross(ti, u)))
    n = len(p); j = np.arange(seg); k = (j+1) % seg; F = np.vstack([gridf(n, seg, True), np.c_[0*j+n*seg, k, j], np.c_[0*j+n*seg+1, (n-1)*seg+j, (n-1)*seg+k]]); return np.vstack(V+[p[:1], p[-1:]]), F
def _adj(f, n):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = sp.coo_matrix((np.ones(2*len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
def relax(v, f, k=8):
    """Smooth a mesh without shrinking it (Taubin)."""
    A = _adj(f, len(v))
    for _ in range(k): v = v+.5*(A @ v-v); v = v-.53*(A @ v-v)
    return v
def split(v, f):
    """Cut every triangle into four. Follow with relax() for a rounder shape."""
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); a, b, c = i.reshape(3, -1)+len(v); return np.vstack([v, v[u].mean(1)]), np.vstack([np.c_[f[:, 0], a, c], np.c_[f[:, 1], b, a], np.c_[f[:, 2], c, b], np.c_[a, b, c]])
def implicit(fun, lo, hi, h):
    """Mesh of the surface fun(points) = 0 (negative inside) in the box lo..hi, cell size h. Blobs, foam, bones, anything that is easier as a formula."""
    lo = np.array(lo, float); n = np.ceil((np.array(hi)-lo)/h).astype(int)+1; G = np.stack(np.meshgrid(*[np.arange(k)*h+o for k, o in zip(n, lo)], indexing="ij"), -1); D = fun(G); s = D < 0
    assert s.any(), "nothing inside the box"
    C = np.stack(np.meshgrid([0, 1], [0, 1], [0, 1], indexing="ij"), -1).reshape(-1, 3); c = lambda A, d: A[d[0]:n[0]-1+d[0], d[1]:n[1]-1+d[1], d[2]:n[2]-1+d[2]]; cnt = sum(c(s, d).astype(int) for d in C); act = (cnt > 0) & (cnt < 8); idx = np.full(act.shape, -1); idx[act] = np.arange(act.sum()); P = np.zeros((act.sum(), 3)); m = np.zeros(len(P))
    for a in range(8):
        for b in range(a+1, 8):
            if np.abs(C[a]-C[b]).sum() == 1: da, db = c(D, C[a])[act], c(D, C[b])[act]; x = (da < 0) != (db < 0); t = np.where(x, da/np.where(x, da-db, 1), 0)[:, None]; P += x[:, None]*(C[a]*(1-t)+C[b]*t); m += x
    P = (np.argwhere(act)+P/m[:, None])*h+lo; F = []
    for ax in range(3):
        o1, o2 = (ax+1) % 3, (ax+2) % 3; q = [slice(1, -1)]*3; q[ax] = slice(0, -1); A = s[tuple(q)]; q[ax] = slice(1, None); B = s[tuple(q)]; e = np.argwhere(A != B); e[:, o1] += 1; e[:, o2] += 1; w = A[A != B]
        def g(i, j): r = e.copy(); r[:, o1] -= i; r[:, o2] -= j; return idx[r[:, 0], r[:, 1], r[:, 2]]
        Q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1); Q[~w] = Q[~w][:, ::-1]; F += [Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]
    return P, np.vstack(F)
