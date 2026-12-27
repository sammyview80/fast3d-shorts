"""./short COMMAND FILM ...   FILM is a folder name in films/ (or any path).
  new FILM              start a film from the template
  voice FILM            script to voice and word times
  plan FILM             timing plan (PLAN.md) and style warnings
  look FILM 02:0,.5,1   quick stills of take 02 at these seconds, joined to out/look.jpg (02 alone = 6 stills over the take)
  render FILM [02 03]   full frames, resumable; only takes that changed are rendered again. --draft = half size, fast
  joins FILM            strips of every join and of the loop
  sound FILM            effects, music, mix
  film FILM             join, grade, captions, sound: out/FILM.mp4
  check FILM            automatic fault finder and contact sheets
  make FILM             everything above in order, voice only if it is missing or the script changed
  doctor                is everything installed"""
import fcntl, glob, hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["PATH"] = os.path.expanduser("~/.local/bin")+os.pathsep+os.environ["PATH"]
DRAFT = "--draft" in sys.argv; RES, SPP = ("405x720", 12) if DRAFT else (os.environ.get("RES", "810x1440"), int(os.environ.get("SPP", 24)))
def vork(js, out, *a, res=RES, spp=SPP):
    with open(os.environ.get("FAST3D_LOCK") or tempfile.gettempdir()+"/fast3d-gpu.lock", "w") as l:      # one render at a time: two can run out of GPU memory
        fcntl.flock(l, fcntl.LOCK_EX); p = subprocess.run(["vork", "render", js, "--out", out, *map(str, a), "--profile", "std/path", "--set", f"resolution={res}", "--set", f"samples={spp}", "--set", "denoise=true"], capture_output=True, text=True, timeout=3600)
    return next((l for l in (p.stderr+p.stdout).splitlines() if "rror" in l or "refus" in l), "") or ("" if p.returncode == 0 else f"vork exit {p.returncode}")
def build(ids):
    """Runs scenes.py for these takes: one function takeNN(S) for each take."""
    from .scene import Scene
    from .film import plan
    if not os.path.exists("shots.json") or os.path.getmtime("shots.json") < max(map(os.path.getmtime, ("film.py", "audio/vo.wav"))): plan()
    sys.path.insert(0, os.getcwd()); sp = importlib.util.spec_from_file_location("scenes", "scenes.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for i in ids: S = Scene(i); getattr(m, "take"+i)(S); S.save()
def ids(a): return [x for x in a if x != "--draft"] or [s["id"] for s in json.load(open("shots.json"))]
def look(a):
    import cv2, numpy as np
    want = []; L = {}
    for x in a:
        if x == "--draft": continue
        i, _, t = x.partition(":"); L[i] = t
    build(L); os.makedirs("out", exist_ok=True); T = {s["id"]: s["frames"]/24 for s in json.load(open("shots.json"))}
    for i, t in L.items():
        for q in ([float(z) for z in t.split(",")] if t else np.linspace(.02, T[i]-.06, 6).round(2)):
            f = f"out/look_{i}_{q:g}.png"; e = vork(f"s{i}.json", f, "--at", q, res=os.environ.get("RES", "360x640"), spp=int(os.environ.get("SPP", 16))); print(i, q, e or "ok"); im = cv2.imread(f) if not e else None
            if im is not None: want.append(cv2.putText(im, f"{i} {q:g}", (8, 26), 0, .7, (0, 255, 0), 2))
    if want: rows = [want[k:k+6] for k in range(0, len(want), 6)]; h = np.zeros_like(want[0]); cv2.imwrite("out/look.jpg", np.vstack([np.hstack(r+[h]*((6 if len(rows) > 1 else len(r))-len(r))) for r in rows])); print(os.path.abspath("out/look.jpg"))
def render(a):
    L = ids(a); build(L); S = {s["id"]: s["frames"] for s in json.load(open("shots.json"))}; bad = 0
    for i in L:
        h = hashlib.sha256(f"{RES} {SPP}".encode()); [h.update(open(f, "rb").read()) for f in [f"s{i}.json", *sorted(glob.glob(f"geo/{i}_*.bin"))]]; d = f"frames/{i}"; k = d+"/scene.sha"
        if not os.path.exists(k) or open(k).read() != h.hexdigest(): shutil.rmtree(d, ignore_errors=True); os.makedirs(d); open(k, "w").write(h.hexdigest())      # frames of an older version of this take
        for size in (12, 12, 1, 1):      # later rounds: only what is missing, frame by frame
            miss = [n for n in range(S[i]) if not os.path.exists(f"{d}/{n:06d}.png")]
            while miss:
                j = 1
                while j < min(size, len(miss)) and miss[j] == miss[0]+j: j += 1
                p, t = d+"_part", time.time(); shutil.rmtree(p, ignore_errors=True); e = vork(f"s{i}.json", p, "--frame-start", miss[0], "--frame-end", miss[j-1]); got = sorted(glob.glob(p+"/*.png"))
                if len(got) == j: [shutil.move(f, f"{d}/{n:06d}.png") for f, n in zip(got, miss)]
                print(f"take {i} frames {miss[0]}-{miss[j-1]} {'ok' if len(got) == j else 'FAILED '+e[:200]} {time.time()-t:.0f}s", flush=True); shutil.rmtree(p, ignore_errors=True); miss = miss[j:]
        bad += any(not os.path.exists(f"{d}/{n:06d}.png") for n in range(S[i]))
    if bad: sys.exit(f"{bad} takes are not complete: run the same command again")
def voice():
    from .film import load
    from .voice import speak
    v = repr((load().VOICE, getattr(load(), "SPEAKER", 0), getattr(load(), "SPEED", 0)))
    if not (os.path.exists("audio/vo.words.json") and os.path.exists("audio/said") and open("audio/said").read() == v): speak(); open("audio/said", "w").write(v)
def doctor():
    ok = True
    for n, t in (("ffmpeg", shutil.which("ffmpeg")), ("vork", shutil.which("vork")), ("voice model", os.path.exists((os.environ.get("FAST3D_MODELS") or HERE+"/models")+"/kokoro-v1.0.onnx")), ("word timing model", glob.glob((os.environ.get("FAST3D_MODELS") or HERE+"/models")+"/sherpa-onnx-nemo-parakeet*/tokens.txt")), *((m, importlib.util.find_spec(m)) for m in ("numpy", "scipy", "cv2", "PIL", "soundfile", "kokoro_onnx", "sherpa_onnx"))): print("ok     " if t else "MISSING", n); ok &= bool(t)
    with tempfile.TemporaryDirectory() as d:
        json.dump({"version": 2, "nodes": [{"type": "mesh", "geometry": {"std": "sphere", "radius": 1.}, "materials": [{"inputs": {"base_color": [.8, .2, .1]}}]}, {"type": "light", "shape": "rectangle", "translation": [2, 3, 3], "target": [0, 0, 0], "energy": 200., "size": 1.}, {"type": "camera", "translation": [0, 0, 5], "target": [0, 0, 0]}]}, open(d+"/t.json", "w")); e = vork(d+"/t.json", d+"/t.png", "--at", 0, res="180x320", spp=4) if shutil.which("vork") else "no vork"; print("ok      test picture on the GPU" if not e else "MISSING the renderer cannot draw a picture: "+e)
    sys.exit(not (ok and not e))
def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"): return print(__doc__)
    if a[0] == "doctor": return doctor()
    if len(a) < 2: sys.exit(__doc__)
    c, d, a = a[0], a[1], a[2:]; d = d if os.path.isdir(d) or "/" in d else f"{HERE}/films/{d}"
    if c == "new": shutil.copytree(HERE+"/films/_template", d, ignore=shutil.ignore_patterns("__pycache__")); return print("edit", d+"/film.py", "then", f"./short voice {d if not d.startswith(HERE+'/films/') else os.path.basename(d)}")
    if not os.path.exists(d+"/film.py"): sys.exit(f"no film.py in {d}: ./short new NAME")
    os.chdir(d); out = f"out/{os.path.basename(os.path.abspath('.'))}{'_draft' if DRAFT else ''}.mp4"; os.makedirs("out", exist_ok=True)
    def film(): from .post import film as f, joins; joins(); f(out)
    def sound(): from .sound import mix; mix()
    def plan(): from .film import plan as f; f()
    def check(): from .check import run; run(a[0] if a and a[0] != "--draft" else out)
    def joins(): from .post import joins as f; f()
    def make(): voice(); plan(); sound(); render(a); film(); check()
    C = dict(voice=voice, plan=plan, look=lambda: look(a), render=lambda: render(a), joins=joins, sound=sound, film=film, check=check, make=make)
    if c not in C: sys.exit(__doc__)
    C[c]()
if __name__ == "__main__": main()
