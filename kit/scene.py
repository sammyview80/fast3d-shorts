"""One take as one Vork scene. S = Scene("01"); add things; S.camera(...); S.save() writes s01.json in the film folder.
S.T is the time of every frame in seconds, 0 = first frame of the take. Everything that moves is given as an array over S.T."""
import json, os
import numpy as np
from .geo import *
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ASSETS = HERE+"/assets"
SRC = open(HERE+"/kit/shaders/kit.slang").read()
_num = lambda v: np.round(np.asarray(v, float), 6).tolist()

# ---- materials: plain ones are Vork's own surface; pm() ones come from kit/shaders/kit.slang
def plain(c, rough=.45, metal=0., **k):
    """Any simple surface. Extra inputs by Vork name, for example coat_weight=1, subsurface_weight=.3, emission_luminance=2."""
    return {"inputs": {"base_color": _num(c), "specular_roughness": rough, "base_metalness": metal, **{a: _num(v) if not isinstance(v, (dict, bool)) else v for a, v in k.items()}}}
def pm(kind, double=False, **k): return {"program": "k_"+kind, "inputs": {a: _num(v) for a, v in k.items()}, **({"double_sided": True} if double else {})}
def glossy(c, rough=.18): return plain(c, rough, coat_weight=1., coat_roughness=.05)
def metal(c=(.83, .56, .22), rough=.2): return plain(c, rough, 1.)
GLASS = plain((1, 1, 1), .02, transmission_weight=1., specular_ior=1.45); BRASS = metal(); STEEL = metal((.62, .64, .66), .24)
def flesh(c0=(.90, .33, .28), c1=(.74, .18, .18), scale=9., **k): """Wet living tissue. c0 high parts, c1 valleys; scale = size of the detail (bigger = finer); glow 0 to .3 for places without light."""; return pm("flesh", c0=c0, c1=c1, scale=scale, **k)
def rough(c0, c1, scale=8., bump=.5, sheen=.3, **k): """Dry matte natural surface in two colours: food, stone, bread, soil, bone."""; return pm("rough", c0=c0, c1=c1, scale=scale, bump=bump, sheen=sheen, **k)
def wood(c0=(.70, .55, .39), c1=(.50, .35, .22), **k): return pm("wood", c0=c0, c1=c1, **k)
def liquid(tint=(.75, .93, .95), **k): """Clear or tinted thin skin of a liquid. Use one layer only: nested clear bodies give black pixels."""; return pm("liquid", True, tint=tint, **k)
def glow(c, power=1.): return plain((0, 0, 0), 1., specular_weight=0., emission_color=c, emission_luminance=power)

class Scene:
    def __init__(s, id, frames=None):
        s.id = id
        q = {"frames": frames, "start": 0} if frames else next(x for x in json.load(open("shots.json")) if x["id"] == id)
        frames = q["frames"]; s.start = q["start"]/24; s.frames = frames; s.T = np.arange(frames+2)/24; s.nodes, s.images, s.materials, s.programs, s.tracks = [], {}, {}, {}, []; s.n = 0; s.cam = None; os.makedirs("geo", exist_ok=True)
    def at(s, film_second):
        """Second of the film (as in vo.words.json) to second in this take."""
        return film_second-s.start
    # ---- low level
    def buf(s, a, ty):
        a = np.ascontiguousarray(a, "<u4" if ty in ("u32", "uvec4") else "<f4"); assert ty in ("u32", "uvec4") or np.isfinite(a).all(), "nan in a buffer"; s.n += 1; fn = f"geo/{s.id}_{s.n}.bin"; a.tofile(fn); return {"file": fn, "type": ty, "count": len(a)}
    def img(s, path, data=False):
        """Picture for a material input. data=True for normal and roughness maps."""
        p = os.path.relpath(path); n = p.replace("/", "_").replace(".", "_"); s.images[n] = {"file": p, **({"color_space": "Non-Color"} if data else {})}; return {"image": n}
    def fabric(s, name="rough_linen", tint=(1, 1, 1), rough=.9): t = f"{ASSETS}/tex/{name}"; return {"inputs": {"base_color": {**s.img(t+"_Diffuse.jpg"), "factor": _num(tint)}, "geometry_normal": s.img(t+"_nor_gl.jpg", True), "specular_roughness": rough, "specular_weight": .4, "fuzz_weight": .25, "fuzz_color": _num(tint)}, "double_sided": True}
    def track(s, path, vals, T=None, **k): T = s.T if T is None else T; return {"path": path, "keys": [[round(float(t), 5), v if isinstance(v, bool) else _num(v)] for t, v in zip(T, vals)], **k}
    def name(s, k="n"): s.n += 1; return f"{k}_{s.n}"
    def animate(s, node, *tr): node.setdefault("name", s.name()); node.setdefault("animation", []).append({"tracks": list(tr)}); return node
    def geometry(s, v, f, n=None, uv=None, **attr): return {"attributes": {"POSITION": s.buf(v, "vec3"), "NORMAL": s.buf(normals(v, f) if n is None else n, "vec3"), **({"TEXCOORD_0": s.buf(uv, "vec2")} if uv is not None else {}), **attr}, "indices": s.buf(np.ravel(f), "u32")}
    # ---- things
    def put(s, node, pos=None, rot=None, scale=None, show=None):
        """Place or move a node: pos (3) or (n,3), rot (3,3) or (n,3,3), scale number, (n) or (n,3), show = booleans over T."""
        n = len(s.T); tr = []; node.setdefault("name", s.name())
        for k, v in (("translation", pos), ("rotation", rot), ("scale", scale)):
            if v is None: continue
            v = np.asarray(v, float)
            if k == "rotation": v = quat(v) if v.ndim == 2 else quats(v)
            if k == "scale" and v.ndim < 2 and v.size != 3: v = np.repeat(v[..., None], 3, -1)
            if v.ndim == 1: node[k] = _num(v)
            else: assert len(v) == n, (k, len(v), n); node[k] = _num(v[0]); tr += [s.track([k], v)] if np.ptp(v, 0).max() > 1e-7 else []
        if show is not None:
            on = np.broadcast_to(show, n); i = [0]+[j for j in range(1, n) if on[j] != on[j-1]]; tr.append(s.track(["visible"], [bool(on[j]) for j in i], np.maximum(s.T[i]-.5/24, 0), interpolation="STEP"))
        return s.animate(node, *tr) if tr else node
    def add(s, node, **k): s.nodes.append(s.put(node, **k)); return node
    def group(s, *kids, **k):
        """Several nodes that move together."""
        return s.put({"type": "node", "children": [q for x in kids for q in (x if isinstance(x, (list, tuple)) else [x])]}, **k)
    def mesh(s, m, mat, pos=None, rot=None, scale=None, show=None, uv=None, n=None, **k): """A (v, f) mesh, or a ready shape like {"std": "sphere", "radius": 1.}"""; return s.put({"type": "mesh", "geometry": m if isinstance(m, dict) else s.geometry(*m, uv=uv, n=n), "materials": [mat], **k}, pos, rot, scale, show)
    def box(s, size, mat, r=.03, **k): return s.mesh({"std": "rounded_box", "size": _num(size), "radius": float(min(r, min(size)/2.01)), "segments": 4}, mat, **k)
    def ball(s, r, mat, **k): return s.mesh({"std": "sphere", "radius": float(r), "segments": 64, "rings": 32}, mat, **k)
    def rod(s, a, b, r, mat, **k): a, b = np.array(a, float), np.array(b, float); return s.mesh({"std": "cylinder", "radius": float(r), "height": float(np.linalg.norm(b-a)), "segments": 48}, mat, pos=(a+b)/2, rot=align((0, 1, 0), b-a), **k)
    def morph(s, V, f, mat, tol=.002, kmax=24, **k):
        """Mesh whose vertices are given for every frame, V (n frames, n vertices, 3): anything that bends, melts, grows or stretches."""
        V = np.asarray(V, float); n = len(V); assert n == len(s.T), (n, len(s.T)); N = np.array([normals(v, f) for v in V]); g = s.geometry(V[0], f, N[0]); node = {"type": "mesh", "name": s.name("morph"), "geometry": g, "materials": [mat]}; m = V[0].size; X = np.concatenate([(V-V[0]).reshape(n, -1), .02*(N-N[0]).reshape(n, -1)], 1)
        if np.abs(X).max() > 1e-7:
            w, U = np.linalg.eigh(X @ X.T); U = U[:, np.argsort(-w)]; q = 1; err = lambda q: np.abs(X[:, :m]-U[:, :q] @ (U[:, :q].T @ X[:, :m])).max()
            while q < min(kmax, n-1) and err(q) > tol: q += 1
            if err(q) > 5*tol: print(f"warning: morph in take {s.id} is off by {err(q):.4f} units; split it in two shorter morphs or raise kmax")
            C = U[:, :q].T @ X; g["morphs"], node["morph_weights"], tr = {}, {}, []
            for j in range(q): a = np.abs(U[:, j]).max(); g["morphs"][f"m{j}"] = {"POSITION": s.buf((C[j, :m]*a).reshape(-1, 3), "vec3"), "NORMAL": s.buf((C[j, m:]*a/.02).reshape(-1, 3), "vec3")}; node["morph_weights"][f"m{j}"] = _num(U[0, j]/a); tr.append(s.track(["morph_weights", f"m{j}"], U[:, j]/a))
            s.animate(node, *tr)
        return s.put(node, **k)
    def copies(s, m, mat, pos, rot=None, scale=1., **k):
        """Many copies of one mesh: pos (n,3), rot quaternions (n,4), scale number or (n)."""
        n = len(pos); return s.put({"type": "mesh", "geometry": m if isinstance(m, dict) else s.geometry(*m), "materials": [mat], "instances": {"attributes": {"TRANSLATION": s.buf(pos, "vec3"), "ROTATION": s.buf(np.tile([0, 0, 0, 1.], (n, 1)) if rot is None else rot, "vec4"), "SCALE": s.buf(np.repeat(np.broadcast_to(scale, n)[:, None], 3, 1), "vec3")}}}, **k)
    def particles(s, pos, vel, t0, life, size, color=(.8, .8, .8), gravity=-9.8, drag=0., wobble=0., wet=0., glow=0., alpha=1., soft=0., stretch=(1, 1, 1), seed=0):
        """Crumbs, drops, dust, sparks, bubbles (gravity=0, vel up). One row per particle: start, speed, birth second, life in seconds, radius.
        Steam, smoke, dust clouds: soft=1 (edges fade away), alpha .3, a few hundred, big (.1 to .2), glow=.4, gravity=.2, drag=2."""
        r = np.random.default_rng(seed); g = (1+5**.5)/2; V = unit([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
        if len(pos) < 4000: V, F = split(V, F); V = unit(V)
        n, m = len(pos), len(V); z = np.broadcast_to(size, n)[:, None]*np.asarray(stretch, float)*r.uniform(.75, 1.25, (n, 3)); rep = lambda a: np.repeat(np.asarray(np.broadcast_to(a, (n, *np.shape(a)[1:])), float), m, 0); P = (np.asarray(pos, float)[:, None]+V[None]*z[:, None]).reshape(-1, 3); f = (F[None]+m*np.arange(n)[:, None, None]).reshape(-1, 3)
        at = {"org": s.buf(rep(pos), "vec3"), "vel": s.buf(rep(vel), "vec3"), "rnd": s.buf(rep(r.random((n, 3))), "vec3"), "born": s.buf(rep(np.asarray(t0, float)), "f32"), "life": s.buf(rep(np.asarray(life, float)), "f32")}
        c = np.asarray(color, float); mt = pm("particle", c0=c, gravity=gravity, drag=drag, wobble=wobble, wet=wet, glow=glow, alpha=alpha, soft=soft); mt["inputs"].update({k: {"attribute": k} for k in at}); return {"type": "mesh", "name": s.name("bits"), "geometry": s.geometry(P, f, np.tile(V, (n, 1)), **at), "materials": [mt], "visible_shadow": False, **({"visible_diffuse": False, "visible_glossy": False} if soft else {})}      # steam in bounce light doubles the render time and cannot be seen
    def light(s, pos, tgt, energy, size=1., color=(1, 1, 1), **k): return {"type": "light", "shape": "rectangle", "translation": _num(pos), "target": _num(tgt), "energy": float(energy), "size": float(size), "color": _num(color), "visible_camera": False, **k}
    def material(s, mat, **tracks):
        """Named material with inputs that change over time, for example S.material(flesh(), glow=array)."""
        n = s.name("m"); mat = {**mat, "inputs": dict(mat["inputs"])}
        for k, v in tracks.items(): v = np.asarray(v, float); mat["inputs"][k] = _num(v[0]); s.tracks.append(s.track(["materials", n, "inputs", k], v))
        s.materials[n] = mat; return n
    # ---- the bright studio
    def studio(s, eye, tgt, floor=None, center=(0, 0, 0), size=1., color=(.018, .29, .40), k=1., halo=1., key=1.):
        """Seamless coloured backdrop with a soft white glow that stays behind the subject, plus key, fill and rim light.
        eye, tgt: the camera's own path. size: how big the subject is in units (1 = 10 cm). floor: height of a floor that melts into the backdrop."""
        n = len(s.T); v = unit(np.broadcast_to(np.asarray(tgt, float)-np.asarray(eye, float), (n, 3))); c = np.array(center, float); L = lambda p, e, z, col: s.nodes.append(s.light(c+np.array(p)*size, c, e*key*size**2, z*size, col))
        s.nodes.append({"type": "light", "shape": "environment", "name": "env", "energy": 1, "material": s.material(pm("env", teal=color, k=k*.95, halo=halo, neutral=.8), view=v)})
        s.nodes.append(s.mesh({"std": "sphere", "radius": 60.*size, "segments": 64, "rings": 32}, s.material(pm("dome", True, teal=color, k=k*.95, halo=halo), view=v), pos=c, visible_diffuse=False, visible_glossy=False, visible_shadow=False)); L([-2.2, 2.6, 2.0], 80, 1.6, (1., .97, .92)); L([2.8, 1.2, 1.6], 26, 2., (.90, .97, 1.)); L([1.2, 2.2, -2.6], 70, 1.2, (.95, 1., 1.))
        if floor is not None: q = np.asarray(color, float)*[2.8, 1.24, 1.1]; s.nodes.append(s.mesh({"std": "cylinder", "radius": 9.*size, "height": .02, "segments": 96}, pm("floor", c0=q, r0=.9*size, r1=3.6*size), pos=(c[0], floor-.01, c[2])))
    def camera(s, eye, tgt, lens=60, focus=None, fstop=5.6, up=None):
        """Paths (n,3) or one point; lens in mm (24 wide, 85 tight). focus: point that is sharp, default the target."""
        n = len(s.T); eye, tgt = (np.broadcast_to(np.asarray(x, float), (n, 3)) for x in (eye, tgt)); w = unit(tgt-eye); f = np.broadcast_to(np.asarray(tgt if focus is None else focus, float), (n, 3)); d = np.maximum(((f-eye)*w).sum(1), .01)
        s.materials["cam"] = {"program": "std/camera", "inputs": {"clip_start": .002, "use_dof": True}}
        for k, v in (("focus_distance", d), ("lens", np.broadcast_to(lens, n)), ("aperture_fstop", np.broadcast_to(fstop, n))): s.materials["cam"]["inputs"][k] = _num(v[0]); s.tracks.append(s.track(["materials", "cam", "inputs", k], v))
        s.cam = {"type": "camera", "name": "cam", "material": "cam", "translation": _num(eye[0]), "animation": [{"tracks": [s.track(["translation"], eye)]}]}
        if up is None: s.cam["target"] = _num(tgt[0]); s.cam["animation"][0]["tracks"].append(s.track(["target"], tgt))
        else: x = unit(np.cross(w, np.broadcast_to(up, (n, 3)))); Q = quats(np.stack([x, np.cross(x, w), -w], 2)); s.cam["rotation"] = _num(Q[0]); s.cam["animation"][0]["tracks"].append(s.track(["rotation"], Q))
    def save(s, exposure=0., shutter=.5):
        assert s.cam, "no camera"; js = json.dumps([s.nodes, s.materials]); s.programs = {k: {"source": f"#define {k[2:].upper()}\n"+SRC} for k in ("k_env", "k_dome", "k_floor", "k_flesh", "k_rough", "k_wood", "k_liquid", "k_particle") if f'"{k}"' in js}
        json.dump({"version": 2, "images": s.images, "programs": s.programs, "materials": s.materials, "nodes": s.nodes+[s.cam], "animation": [{"tracks": s.tracks}], "composition": {"view": {"program": "std/agx", "inputs": {"exposure": exposure, "look": "medium_high_contrast"}}}, "render": {"resolution": [1080, 1920], "fps": 24, "duration": s.frames/24, "motion_blur": {"shutter": shutter}}}, open(f"s{s.id}.json", "w")); print(f"s{s.id}.json, {s.frames} frames")
