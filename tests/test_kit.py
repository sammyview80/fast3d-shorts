"""Fast checks without a GPU: .venv/bin/python tests/test_kit.py"""
import json, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
def test_normals_point_outward():
    for v, f in (sphere(24), tube(np.c_[np.linspace(0, 3, 9), np.zeros((9, 2))], .2)):
        c = v-v.mean(0); c[:, 0] *= .2 if np.ptp(c[:, 0]) > 2.5 else 1; assert ((normals(v, f)*c).sum(1) > 0).mean() > .9
def test_rotations():
    for a, b in (((0, 1, 0), (1, 2, 3)), ((0, 1, 0), (0, -1, 0)), ((1, 0, 0), (-1, 0, 0))): assert np.allclose(align(a, b) @ unit(a), unit(b), atol=1e-6)
    Q = quats([rotm((0, 1, 0), a) for a in range(0, 720, 30)]); assert (np.sum(Q[1:]*Q[:-1], 1) > 0).all()
def test_scene_file():
    d = os.getcwd()
    with tempfile.TemporaryDirectory() as t:
        os.chdir(t)
        try:
            S = Scene("01", 12); S.studio((0, 0, 5), (0, 0, 0), floor=-1); v, f = sphere(16); S.add(S.morph(np.array([v*(1+.1*np.sin(x*9)) for x in S.T]), f, flesh())); S.add(hand(S, gap=.2)); S.add(organ(S, "heart", size=1.)); S.camera(np.c_[S.T, S.T, 5+S.T], (0, 0, 0)); S.save(); j = json.load(open("s01.json")); assert {"k_env", "k_dome", "k_floor", "k_flesh"} <= set(j["programs"])
            def files(x):
                if isinstance(x, dict): yield from ([x["file"]] if "file" in x else []); yield from (q for y in x.values() for q in files(y))
                elif isinstance(x, list): yield from (q for y in x for q in files(y))
            assert all(os.path.exists(p) for p in files(j))
        finally: os.chdir(d)
def test_films():
    """The rules every film.py must keep: beats in order, takes that exist in scenes.py, sounds that exist."""
    from kit import film, sound; d = os.getcwd(); root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for n in sorted(os.listdir(root+"/films")):
        if not os.path.exists(f"{root}/films/{n}/film.py"): continue
        os.chdir(f"{root}/films/{n}")
        try:
            F = film.load(); src = open("scenes.py").read(); b = [x[0] for c in F.TAKES for x in c["beats"]]; assert b == sorted(b), n; assert all(f"def take{c['id']}(" in src and c["join"] in film.OV for c in F.TAKES), n
            assert all((q[2] if isinstance(q[2], str) else q[2][0]) in sound.SOUNDS for q in F.CUES), n
            for q in F.CUES: k = [q[2]] if isinstance(q[2], str) else q[2]; x = sound.SOUNDS[k[0]](*(k[1:] or sound.DEFAULT.get(k[0], ()))); assert np.isfinite(x).all() and np.abs(x).max() > 0, q
        finally: os.chdir(d)
if __name__ == "__main__":
    for k, t in list(globals().items()):
        if k.startswith("test_"): t(); print("ok", k)
