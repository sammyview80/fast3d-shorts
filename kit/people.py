"""Realistic people from raw MakeHuman files (CC0). Inside this file: metres, feet at 0, facing +Z. person() is the simple way in."""
import gzip, json, numpy as np
from functools import lru_cache
from .geo import rotm, quat, smooth, unit
from .scene import ASSETS
D = U = ASSETS+"/people"

@lru_cache(None)
def obj(path):
    v, vt, f, ft, g, fg = [], [], [], [], "", []
    for l in (gzip.open(path, "rt") if path.endswith(".gz") else open(path)):
        p = l.split()
        if not p: continue
        if p[0] == "v": v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt": vt.append([float(x) for x in p[1:3]])
        elif p[0] == "g": g = p[1] if len(p) > 1 else ""
        elif p[0] == "f":
            q = [x.split("/") for x in p[1:]]; q = q if len(q) == 4 else q+[q[-1]]
            f.append([int(x[0])-1 for x in q]); ft.append([int(x[1])-1 if len(x) > 1 and x[1] else 0 for x in q]); fg.append(g)
    return np.array(v), np.array(vt or [[0, 0]]), np.array(f), np.array(ft), np.array(fg)
def target(rel, w, out):
    p = f"{D}/targets/{rel}.target.gz"
    a = np.array([l.split() for l in gzip.open(p, "rt") if l.strip() and l[0] != "#"], float).reshape(-1, 4); out[a[:, 0].astype(int)] += w*a[:, 1:4]
def subdivide(f, ft, vals, uv):
    """One Catmull-Clark step on quads. vals = list of per-vertex arrays (first one is smoothed, the rest linear)."""
    def topo(f, n):
        e = np.sort(np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2), 1); ue, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1, 4)
        F, E = n+np.arange(len(f)), n+len(f)+inv
        return ue, inv, np.stack([np.stack([f[:, k], E[:, k], F, E[:, k-1]], 1) for k in range(4)], 1).reshape(-1, 4)
    n = len(vals[0]); ue, inv, nf = topo(f, n); out = []
    tri = f[:, 2] == f[:, 3]
    fm = lambda a, f: np.where(tri[:, None], a[f[:, :3]].mean(1), a[f].mean(1))
    for i, a in enumerate(vals):
        fp = fm(a, f); mid = a[ue].mean(1)
        if i: out.append(np.vstack([a, fp, mid])); continue
        cnt = np.bincount(inv.ravel(), minlength=len(ue)); s = np.zeros_like(mid); np.add.at(s, inv.ravel(), np.repeat(fp, 4, 0)); ed = cnt >= 2
        ep = np.where(ed[:, None], (mid*2+s)/(2+cnt[:, None]), mid); val = np.bincount(ue.ravel(), minlength=n)
        Q, R = np.zeros_like(a), np.zeros_like(a); nfv = np.bincount(f.ravel(), minlength=n); np.add.at(Q, f.ravel(), np.repeat(fp, 4, 0)); np.add.at(R, ue.ravel(), np.repeat(mid, 2, 0))
        bnd = np.zeros(n, bool); bnd[ue[~ed].ravel()] = True; k = np.maximum(val, 1)[:, None]
        vp = np.where(nfv[:, None] > 0, (Q/np.maximum(nfv, 1)[:, None]+2*R/k+(k-3)*a)/k, a); B, bc = np.zeros_like(a), np.zeros(n)
        be = ue[~ed]; np.add.at(B, be[:, 0], a[be[:, 1]]); np.add.at(B, be[:, 1], a[be[:, 0]]); np.add.at(bc, be.ravel(), 1)
        vp = np.where((bnd & (bc == 2))[:, None], .75*a+.125*B, np.where(bnd[:, None], a, vp)); out.append(np.vstack([vp, fp, ep]))
    tu, _, nft = topo(ft, len(uv)); return nf, nft, out, np.vstack([uv, fm(uv, ft), uv[tu].mean(1)])
def normals(v, f):
    n = np.cross(v[f[:, 2]]-v[f[:, 0]], v[f[:, 3]]-v[f[:, 1]]); o = np.zeros_like(v); np.add.at(o, f.ravel(), np.repeat(n, 4, 0)); return o/np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)
class Person:
    def __init__(s, name, gender="male", old=.16, race=(.15, .7, .15), muscle=.55, weight=.5, shape={}, suit="male_casualsuit06", skin="middleage_caucasian_male", brow="eyebrow001", lash="eyelashes04", expr={}, shoes=None):
        s.name = name; v, s.uv, s.f, s.ft, g = obj(D+"/base.obj.gz"); v = v.copy(); s.g = g; s.skin = skin
        for r, rw in zip(("asian", "caucasian", "african"), race):
            for a, aw in (("young", 1-old), ("old", old)):
                if rw*aw: target(f"macrodetails/{r}-{gender}-{a}", rw*aw, v)
        for a, aw in (("young", 1-old), ("old", old)):
            for m, mw in (("minmuscle", max(0, 1-2*muscle)), ("averagemuscle", 1-abs(2*muscle-1)), ("maxmuscle", max(0, 2*muscle-1))):
                for q, qw in (("minweight", max(0, 1-2*weight)), ("averageweight", 1-abs(2*weight-1)), ("maxweight", max(0, 2*weight-1))):
                    if aw*mw*qw: target(f"macrodetails/universal-{gender}-{a}-{m}-{q}", aw*mw*qw, v)
        for k, w in shape.items(): target(k, w, v)
        s.v = v*.1; s.expr = expr
        rig = json.load(open(D+"/rig.json")); s.B = rig.get("bones", rig); cubes = {k: np.unique(s.f[g == k]) for k in set(g) if k.startswith("joint")}
        def pos(h):
            if h["strategy"] == "CUBE": return s.v[cubes[h["cube_name"]]].mean(0)
            if h["strategy"] == "VERTEX": return s.v[h["vertex_index"]]
            if h["strategy"] == "MEAN": return s.v[h["vertex_indices"]].mean(0)
            raise ValueError(h["strategy"])
        s.head = {k: pos(b["head"]) for k, b in s.B.items()}; s.tail = {k: pos(b["tail"]) for k, b in s.B.items()}
        s.order, seen = [], set()
        def walk(k):
            if k in seen or not k: return
            walk(s.B[k]["parent"]); seen.add(k); s.order.append(k)
        for k in s.B: walk(k)
        s.ix = {k: i for i, k in enumerate(s.order)}; s.kids = {k: [q for q in s.order if s.B[q]["parent"] == k] for k in s.order}
        W = np.zeros((len(v), len(s.order)))
        for k, a in json.load(gzip.open(D+"/weights.json.gz"))["weights"].items():
            if k in s.ix and a: a = np.array(a); W[a[:, 0].astype(int), s.ix[k]] = a[:, 1]
        # eyes follow only the eye bones; everything else is normalised
        W[W.sum(1) == 0, s.ix["head"]] = 1; s.W = W/W.sum(1, keepdims=True); s.reset(); s.parts = []
        dele = np.zeros(len(v), bool)
        if suit: dele |= s.fit(f"{U}/clothes/{suit}/{suit}", "suit")
        if shoes: dele |= s.fit(f"{U}/clothes/{shoes}/{shoes}", "shoes")
        s.fit(f"{U}/eyes/high-poly/high-poly", "eyes"); s.fit(f"{U}/teeth/teeth_base/teeth_base", "teeth")
        if brow: s.fit(f"{U}/eyebrows/{brow}/{brow}", "brow")
        if lash: s.fit(f"{U}/eyelashes/{lash}/{lash}", "lash")
        b = g == "body"; b &= ~dele[s.f].all(1); s.parts.append(("body", s.v, s.W, s.uv, s.f[b], s.ft[b]))
    def fit(s, stem, kind):
        """Fit a MakeHuman asset (mhclo) to this body. Returns the body vertices it hides."""
        ov, uv, f, ft, _ = obj(stem+".obj"); sc, vs, dl, mode = np.ones(3), [], np.zeros(len(s.v), bool), ""
        for l in open(stem+".mhclo"):
            p = l.split()
            if not p or p[0][0] == "#": continue
            if p[0] in ("x_scale", "y_scale", "z_scale"): i = "xyz".index(p[0][0]); sc[i] = abs(s.v[int(p[1]), i]-s.v[int(p[2]), i])/float(p[3])
            elif p[0] in ("verts", "delete_verts"): mode = p[0]
            elif mode == "verts" and p[0].isdigit() and len(p) in (1, 9): vs.append([float(x) for x in p] if len(p) == 9 else [int(p[0])]*3+[1, 0, 0, 0, 0, 0])
            elif mode == "delete_verts":
                q = " ".join(p).replace(" - ", "-").split()
                for r in q: a, *b_ = r.split("-"); dl[int(a):int(b_[0] if b_ else a)+1] = True
        vs = np.array(vs); assert len(vs) == len(ov), (stem, len(vs), len(ov)); ij, w = vs[:, :3].astype(int), vs[:, 3:6]
        v = (s.v[ij]*w[..., None]).sum(1)+vs[:, 6:]*sc; W = (s.W[ij]*w[..., None]).sum(1).clip(0)
        if kind == "eyes": c = uv[ft].mean(1); q = ~((c[:, 0] > .87) & (c[:, 1] < .13)); f, ft = f[q], ft[q]      # without the clear front shell, which would be black
        if kind == "eyes": W[:] = 0; W[np.arange(len(v)), np.where(v[:, 0] > 0, s.ix["eye.L"], s.ix["eye.R"])] = 1
        s.parts.append((kind, v, W/W.sum(1, keepdims=True), uv, f, ft)); s.__dict__.setdefault("tex", {})[kind] = stem; return dl
    # ---- posing: every bone has a global delta matrix, rotations are about model axes through the bone head
    def reset(s): s.M = {k: np.eye(4) for k in s.order}; return s
    def rot(s, bone, axis, deg):
        h = (s.M[bone] @ np.append(s.head[bone], 1))[:3]; T = np.eye(4); T[:3, :3] = rotm(axis, deg); T[:3, 3] = h-T[:3, :3] @ h; q = [bone]
        while q: k = q.pop(); s.M[k] = T @ s.M[k]; q += s.kids[k]
        return s
    def at(s, bone, tail=False): return (s.M[bone] @ np.append((s.tail if tail else s.head)[bone], 1))[:3]
    def verts(s, part="body"):
        """Posed vertices and quads in model space, for collisions."""
        _, v, W, _, f, _ = next(p for p in s.parts if p[0] == part); A = np.einsum("vj,jab->vab", W, np.stack([s.M[k] for k in s.order])); return np.einsum("vab,vb->va", A[:, :3, :3], v)+A[:, :3, 3], f
    def nodes(s, B, keys, mats, xf=np.eye(4), sub={"body": 1, "suit": 1}):
        """keys: [(time, M dict)] sampled poses. Returns [joint nodes..., mesh nodes...] under one root with transform xf."""
        used = np.zeros(len(s.order), bool); mesh = []
        ex = {}
        for k, tg in s.expr.items(): d = np.zeros_like(s.v); target(tg, .1, d); ex[k] = d
        for kind, v, W, uv, f, ft in s.parts:
            idx = np.unique(f); re = np.zeros(len(v), int); re[idx] = np.arange(len(idx)); f = re[f]; vals = [v[idx], W[idx]]
            mor = {k: d[idx] for k, d in ex.items()} if kind == "body" else {}
            vals += list(mor.values())
            for _ in range(sub.get(kind, 0)): f, ft, vals, uv = subdivide(f, ft, vals, uv)
            N = normals(vals[0], f); pair, inv = np.unique(np.stack([f.ravel(), ft.ravel()], 1), axis=0, return_inverse=True); inv = inv.reshape(-1, 4); a = pair[:, 0]
            tri = np.concatenate([inv[:, [0, 1, 2]], inv[f[:, 2] != f[:, 3]][:, [0, 2, 3]]]); w = vals[1]; top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1); tw /= tw.sum(1, keepdims=True); used[np.unique(top[tw > 0])] = True
            t = uv[pair[:, 1]].copy(); t[:, 1] = 1-t[:, 1]
            geo = {"attributes": {"POSITION": B(vals[0][a], "vec3"), "NORMAL": B(N[a], "vec3"), "TEXCOORD_0": B(t, "vec2"), "JOINTS_0": B(top[a], "uvec4"), "WEIGHTS_0": B(tw[a], "vec4")}, "indices": B(tri.ravel(), "u32")}
            if mor: geo["morphs"] = {k: {"POSITION": B(d[a], "vec3")} for k, d in zip(mor, vals[2:])}
            mesh.append({"type": "mesh", "name": f"{s.name}_{kind}", "geometry": geo, "materials": [mats[kind]], "skin": {"joints": [f"{s.name}_j_{k}" for k in s.order], "inverse_bind_matrices": None}, **({"morph_weights": {k: 0 for k in mor}} if mor else {})})
        ib = np.stack([np.eye(4)]*len(s.order)); ib[:, :3, 3] = [-s.head[k] for k in s.order]; ibb = B(ib.transpose(0, 2, 1).reshape(-1, 16), "mat4")
        for m in mesh: m["skin"]["inverse_bind_matrices"] = ibb
        js = []
        for k in s.order:
            H = [M[k] for _, M in keys]; T = [(m @ np.append(s.head[k], 1))[:3].round(6).tolist() for m in H]; Q = [quat(m[:3, :3]).round(6).tolist() for m in H]
            for i in range(1, len(Q)):
                if np.dot(Q[i], Q[i-1]) < 0: Q[i] = [-x for x in Q[i]]
            n = {"type": "node", "name": f"{s.name}_j_{k}", "translation": T[0], "rotation": Q[0]}
            tr = [{"path": [p], "keys": [[round(t, 5), x] for (t, _), x in zip(keys, S)]} for p, S in (("translation", T), ("rotation", Q)) if np.ptp(np.array(S), 0).max() > 1e-6]
            if tr: n["animation"] = [{"tracks": tr}]
            js.append(n)
        return {"type": "node", "name": s.name, "translation": xf[:3, 3].tolist(), "rotation": quat(xf[:3, :3]).tolist(), "children": js+mesh}
    # ---- hair
    def strands(s, B, count, seg, dens, shape, r0, seed=1):
        """Curves rooted on the body, in head-joint space, to be a child of the head joint. dens(p, n) and shape(P, N, n, seg, rng, eye) get rest-pose arrays."""
        r = np.random.default_rng(seed); _, v, _, _, f, _ = s.parts[-1]; n = normals(v, f); tri = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); eye = s.head["eye.L"]*[0, 1, 1]
        w = dens(v-eye, n); A = np.linalg.norm(np.cross(v[tri[:, 1]]-v[tri[:, 0]], v[tri[:, 2]]-v[tri[:, 0]]), axis=1)*w[tri].mean(1)*(w[tri].min(1) > 0); t = tri[r.choice(len(tri), count, p=A/A.sum())]
        u = r.random((count, 2)); u[u.sum(1) > 1] = 1-u[u.sum(1) > 1]; bc = np.c_[1-u.sum(1), u][..., None]; P, Nn = (v[t]*bc).sum(1), (n[t]*bc).sum(1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
        pts = P[:, None]+shape(P-eye, Nn, count, seg, r)-s.head["head"]
        return {"topology": "curves", "attributes": {"POSITION": B(pts.reshape(-1, 3), "vec3")}, "widths": B(np.tile(np.linspace(2, .7, seg)*r0, count), "f32"), "curve_vertex_counts": B(np.full(count, seg), "u32")}
# ---- hair as real strands; places are relative to the point between the eyes (x right, y up, z forward)
def scalp(p, n): y0 = np.interp(p[:, 2], [-.21, -.13, -.11, -.085, -.055, -.03, .03], [-.05, -.045, .0, .018, .022, .05, .066]); return np.clip((p[:, 1]-y0)/.012, 0, 1)
def lumpy(P, s, r): k = r.normal(0, s, (8, 3)); a = r.uniform(0, 6.3, (8, 3)); return sum(np.sin(P@k[i][:, None]+a[i]) for i in range(8))/3
def hair_shape(L0=.010, L1=.026, mess=.5):
    def f(P, N, n, seg, r):
        top = np.clip((P[:, 1:2]-.05)/.05, 0, 1); L = (L0+L1*top)*(1+.35*(r.random((n, 1))-.5)); cl = lumpy(P, 38, r); comb = np.c_[np.sign(P[:, 0])*.25+.35*top[:, 0], -.75+.7*top[:, 0], np.full(n, .55)]
        tan = comb-(comb*N).sum(1, keepdims=True)*N; d0 = unit(N*(.45+.45*top)+tan*.75+cl*mess+r.normal(0, .1, (n, 3))); d1 = unit(tan*1.1+N*.12+cl*mess*.9+[0, -.35, 0]); s = np.linspace(0, 1, seg)[None, :, None]
        return L[:, None]*(d0[:, None]*(s-s**2*.5)+d1[:, None]*s**2*.55)
    return f
def long_hair(L=.26, mess=.12):
    """Falls from a middle parting, over the skull and down the back and sides."""
    def f(P, N, n, seg, r):
        c, R = np.array([0, .035, -.085]), np.array([.088, .118, .118]); step = L*(1+.25*r.random((n, 1)))/(seg-1); side = np.sign(P[:, :1]+r.normal(0, .004, (n, 1))); cl = lumpy(P, 30, r)*mess; wide = r.random((n, 1)); p = P+N*.001; X = [p]
        for k in range(1, seg):
            q = k/(seg-1); d = unit(np.c_[side*.55*(1-q)**5-np.sign(p[:, :1])*np.clip(np.abs(p[:, :1])-.088, 0, .03)*12, np.full(n, -.9), np.full(n, -.55*(1-q)**2)]+cl); p = p+d*step; u = (p-c)/R; l = np.linalg.norm(u, axis=1, keepdims=True); lay = 1.01+.06*r.random((n, 1)) if k == 1 else lay
            p = np.where(l < lay, c+u/l*lay*R, p); front = np.clip((.062-p[:, 1:2])/.05, 0, 1)*np.clip((p[:, 2:]+.075)/.03, 0, 1); p[:, :1] = side*np.maximum(np.abs(p[:, :1]), (.074+.016*wide)*front**.6); low = p[:, 1:2] < -.11; p[:, 2:] = np.where(low & (p[:, 2:] > -.10), p[:, 2:]-.35*step, p[:, 2:]); X.append(p)
        return np.stack(X, 1)-P[:, None]
    return f
HAIR = {"short": (hair_shape(), 26000, 7), "crop": (hair_shape(.006, .012, .3), 30000, 7), "long": (long_hair(), 45000, 18)}

# ---- poses: functions that turn the bones. `side` is "L" (their left, +X) or "R".
def swing(h, bone, side, pitch=0., out=0., twist=0.):
    """pitch + = forwards and up, out + = away from the body, twist = about the bone. Degrees, about the bone's head."""
    k = 1 if side == "L" else -1; b = f"{bone}.{side}"
    if twist: h.rot(b, h.at(b, True)-h.at(b), k*twist)
    if out: h.rot(b, (0, 0, 1), k*out)
    if pitch: h.rot(b, (1, 0, 0), -pitch)
def bend(h, joint, side, deg):
    """Bend an elbow (lowerarm01: hand comes up and forwards) or a knee (lowerleg01: heel goes back)."""
    b = f"{joint}.{side}"; h.rot(b, (1, 0, 0), deg if joint.startswith("lowerleg") else -deg)
def stand(h, t=0.):
    """Relaxed, arms down, breathing."""
    for s in "LR": swing(h, "upperarm01", s, out=-38, pitch=2+1.*np.sin(1.7*t)); bend(h, "lowerarm01", s, 14)
    h.rot("spine03", (1, 0, 0), .6*np.sin(1.7*t)); h.rot("head", (0, 1, 0), 3*np.sin(.9*t))
def walk(h, t, speed=1.):
    """Walking on the spot; move the person with pos (about 1.3 m a second at speed 1)."""
    p = 2*np.pi*speed*t*.95; stand(h, t)
    for s, q in (("L", p), ("R", p+np.pi)): swing(h, "upperleg01", s, pitch=24*np.sin(q)+4); bend(h, "lowerleg01", s, 8+38*np.clip(np.cos(q), 0, 1)**1.5); swing(h, "upperarm01", s, pitch=-20*np.sin(q))
def sit(h, t=0.):
    """On a chair whose seat is about .45 m high: put the person at pos y = -.4 or so and look at a still."""
    stand(h, t)
    for s in "LR": swing(h, "upperleg01", s, pitch=86, out=4); bend(h, "lowerleg01", s, 84); swing(h, "upperarm01", s, pitch=24); bend(h, "lowerarm01", s, 52)
EX = "expression/units/caucasian/"
FACE = {"smile": ["mouth-corner-puller"], "open": ["mouth-open"], "blink": ["eye-left-closure", "eye-right-closure"], "wide": ["eye-left-opened-up", "eye-right-opened-up"], "worry": ["eyebrows-left-inner-up", "eyebrows-right-inner-up"], "angry": ["eyebrows-left-down", "eyebrows-right-down"], "surprise": ["eyebrows-left-up", "eyebrows-right-up"], "sad": ["mouth-depression"]}
def person(S, pose=stand, gender="male", age=.3, race="caucasian", suit="male_casualsuit06", shoes="shoes01", weight=.5, muscle=.55, hair="short", hair_color=(.86, .5), eyes="brownlight", face={}, pos=(0, 0, 0), rot=np.eye(3), scale=1., fps=12, seed=1, **k):
    """An invented adult, never a likeness of a real one. pose(h, t) turns bones for time t: stand, walk, sit or your own with h.rot(bone, axis, degrees).
    age 0 (young) to 1 (old). race asian, caucasian, african. suit: a folder in assets/people/clothes or None (male_elegantsuit01 and male_casualsuit01 bring their own shoes). hair: short, crop, long, None. hair_color (melanin 0 to 1, redness).
    face: {"smile": 0 to 1, or an array over S.T, ...}, names in FACE. Returned node: feet at pos, facing +Z, 10 units = 1 m."""
    tag = S.name("man"); race_ = tuple(float(r == race) for r in ("asian", "caucasian", "african")); skin = f"{'old' if age > .65 else 'middleage' if age > .3 else 'young'}_{race}_{gender}"
    if suit and gender == "female" and suit.startswith("male"): suit = "female_casualsuit01"
    h = Person(tag, gender=gender, old=age, race=race_, muscle=muscle, weight=weight, suit=suit, shoes=None if suit in (None, "male_elegantsuit01", "male_casualsuit01") else shoes, skin=skin, expr={m: EX+m for q in face for m in FACE[q]}); I = lambda f, d=False: S.img(f"{U}/{f}", d); col = I(f"skins/{skin}.jpg")
    mats = {"body": {"inputs": {"base_color": col, "subsurface_color": col, "subsurface_weight": .35, "subsurface_radius": .0035, "subsurface_radius_scale": [1, .37, .2], "specular_roughness": .44, "specular_ior": 1.4}}, "eyes": {"inputs": {"base_color": I(f"eyes/{eyes}.jpg"), "specular_roughness": .12, "coat_weight": 1, "coat_roughness": .02}}, "teeth": {"inputs": {"base_color": I("teeth/teeth.jpg"), "specular_roughness": .25}}}
    if "shoes" in h.tex: mats["shoes"] = {"inputs": {"base_color": I(f"clothes/{shoes}/diffuse.jpg"), "specular_roughness": .5}}
    if suit:
        import os
        mats["suit"] = {"inputs": {"base_color": I(f"clothes/{suit}/diffuse.jpg"), "specular_roughness": .9, "specular_weight": .3, "fuzz_weight": .2}, "double_sided": True}
        if os.path.exists(f"{U}/clothes/{suit}/normal.jpg"): mats["suit"]["inputs"]["geometry_normal"] = I(f"clothes/{suit}/normal.jpg", True)
    for q in ("brow", "lash"): mats[q] = {"inputs": {"base_color": [.05, .03, .02], "specular_roughness": .6, "geometry_opacity": {**S.img(h.tex[q]+".png"), "channel": "a"}}, "double_sided": True}
    ts = np.arange(0, S.T[-1]+1/fps, 1/fps); K = []
    for t in ts: h.reset(); pose(h, t); K.append((float(t), {a: m.copy() for a, m in h.M.items()}))
    node = h.nodes(S.buf, K, mats); body = next(c for c in node["children"] if c["name"] == tag+"_body")
    for q, w in face.items():
        for m in FACE[q]:
            w_ = np.broadcast_to(np.asarray(w, float), len(S.T)); body["morph_weights"][m] = float(w_[0])
            if np.ptp(w_) > 0: S.animate(body, S.track(["morph_weights", m], w_))
    if hair: f, n, seg = HAIR[hair]; g = h.strands(S.buf, n, seg, scalp, f, .0004*scale, seed); j = next(c for c in node["children"] if c["name"] == tag+"_j_head"); j["children"] = [{"type": "mesh", "name": tag+"_hair", "geometry": g, "materials": [{"program": "std/hair", "inputs": {"parametrization": "melanin", "melanin": hair_color[0], "melanin_redness": hair_color[1], "roughness": .35, "random_color": .35}}]}]
    node["translation"] = [0, -float(min(v.min(0)[1] for q, v, *_ in h.parts if q == "shoes") if "shoes" in h.tex else h.v[np.unique(h.f[h.g == "body"])][:, 1].min()), 0]      # soles on the ground
    return S.group(node, pos=pos, rot=rot, scale=10.*scale, **k)
