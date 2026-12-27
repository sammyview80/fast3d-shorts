"""Puts the film together: joins (dissolve, zoom blur, cube spin, loop), upscale, grade, captions, sound."""
import glob, json, os, re, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from .film import load, shots, end, FPS
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920; N = end(); S = shots(); LOOP = load().LOOP
# ---- captions: Noto Sans Bold (SIL Open Font License 1.1); capitals are .714 of the font size
FONT = ImageFont.truetype(HERE+"/assets/fonts/NotoSans-Bold.ttf", round(.028*H/.714)); CAPY = getattr(load(), "CAPTION_Y", .78)
SMALL = {"a", "an", "the", "at", "to", "of", "in", "on", "and", "or", "but", "for", "with", "by", "it", "its", "is", "so", "they", "had", "would", "you'd"}
def captions():
    """One to four words per caption, in the words' own times. Best split of each sentence part: no small word at the end, no lone or very short caption."""
    w, out, part = json.load(open("audio/vo.words.json")), [], []
    def cost(g):
        txt = " ".join(x["w"] for x in g)
        if len(g) > 4 or FONT.getlength(txt) > 900: return 1e9
        return 1+3*(g[-1]["w"].lower() in SMALL)+(len(g) == 1)+1.5*(g[-1]["e"]-g[0]["s"] < .45)
    def split(p): return min(((cost(p[:k])+c, [p[:k]]+r) for k in range(1, min(4, len(p))+1) for c, r in [split(p[k:])]), key=lambda x: x[0]) if p else (0, [])
    for x in w:
        part.append(x)
        if x["w"][-1] in ".,?!": out += split(part)[1]; part = []
    C = [(g[0]["s"], re.sub(r"[.,]+$", "", " ".join(x["w"] for x in g)), g[-1]["e"]) for g in out+([part] if part else [])]
    return [(a if k else 0., txt, min(e+.45, C[k+1][0]) if k+1 < len(C) else e) for k, (a, txt, e) in enumerate(C)]
CAP = captions()
def cap(txt):
    im = Image.new("RGBA", (W, 160)); ImageDraw.Draw(im).text((W/2, 80+.014*H), txt, font=FONT, anchor="ms", fill=(0, 0, 0, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    soft = cv2.GaussianBlur(np.asarray(im)[..., 3].astype(np.float32)/255, (0, 0), 6)*.45   # keeps white letters readable on white
    ImageDraw.Draw(im).text((W/2, 80+.014*H), txt, font=FONT, anchor="ms", fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(22, 26, 28, 255))
    a = np.asarray(im).astype(np.float32)/255; return a[..., 2::-1]*a[..., 3:], np.maximum(a[..., 3], soft)[..., None]
CI = {t: cap(t) for _, t, _ in CAP}
# ---- grade
rng = np.random.default_rng(1); GR = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .9)[..., None]*.014 for _ in range(9)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1-.16*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*1.6, 0, 1))[..., None]
# ---- joins
def zoom(im, z):
    """Enlarge and blur towards the point the camera flies through. z 0 to 1."""
    for k in range(7):   # seven halving steps = 128 samples along the blur
        s = (1+.45*z)**(.5**k); M = np.float32([[s, 0, W/2*(1-s)], [0, s, .45*H*(1-s)]]); b = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        im = b if k == 0 else (im+b)/2
    return im
ease = lambda p: p*p*(3-2*p)
def cube(a, b, k, n):
    """Two faces of a box turning 90 degrees to the left on black, in true perspective; motion blur over half a frame."""
    out = np.zeros((H, W, 3), np.float32); h, d, M = W/2, 2400., 24; src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    for q in range(M):
        th = np.pi/2*ease((k+1+(q/(M-1)-.5)*.5)/(n+1)); back = 650*np.sin(2*th); c, s = np.cos(th), np.sin(th)
        for im, x, z in ((a, (-h, h), (h, h)), (b, (h, h), (h, -h))):   # left and right edge of each face, seen from above
            X = [x[j]*c-z[j]*s for j in (0, 1)]; f = [d/(d+h+back-(x[j]*s+z[j]*c)) for j in (0, 1)]; L, R = (W/2+X[0]*f[0], W/2+X[1]*f[1])
            if R-L < 1: continue
            dst = np.float32([[L, H/2-H/2*f[0]], [R, H/2-H/2*f[1]], [R, H/2+H/2*f[1]], [L, H/2+H/2*f[0]]])
            cv2.scaleAdd(cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR), float(.6+.4*(c if im is a else s))/M, out, out)
    return out
FILES = lambda: {s["id"]: sorted(glob.glob(f"frames/{s['id']}/*.png")) for s in S}
ZOOMS = [(n["start"]+(s["overlap"]-1)/2, s["overlap"]/2+3) for s, n in zip(S, S[1:]) if s["join"] == "zoom"]
_F = {}
def pic(s, i):
    if not _F: _F.update(FILES())
    im = cv2.imread(_F[s["id"]][i-s["start"]]); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
    for c, r in ZOOMS:   # the blur swells and falls over 3 frames more on each side than the overlap
        if abs(i-c) < r: im = zoom(im, (1-((i-c)/r)**2)**2)
    return im
def frame(i):
    on = [s for s in S if s["start"] <= i < s["start"]+s["frames"]]; im = pic(on[0], i)
    if len(on) == 2:
        b = pic(on[1], i); k, n = i-on[1]["start"], on[0]["overlap"]; im = cube(im, b, k, n) if on[0]["join"] == "cube" else im+(b-im)*(k+1)/(n+1)
    if LOOP and i >= N-4: im = im+(pic(S[0], i-N)-im)*(i-N+5)/5      # the last 4 frames melt into the 4 frames before film frame 0
    im = im+.35*(im-cv2.GaussianBlur(im, (0, 0), 1.6)); sm = cv2.resize(np.clip(im-.72, 0, 1), (W//4, H//4), interpolation=cv2.INTER_AREA); im = np.clip(im+cv2.resize(cv2.GaussianBlur(sm, (0, 0), 12), (W, H))*.45, 0, 1)*VIG+GR[(i*5) % 9]
    for a, txt, e in CAP:
        if a <= i/FPS+1e-6 < e: c, m = CI[txt]; y = int(H*CAPY)-80; im[y:y+160] = im[y:y+160]*(1-m)+c
    return (np.clip(im, 0, 1)*255).astype(np.uint8)
def small(i): return cv2.putText(cv2.resize(frame(i % N), (270, 480), interpolation=cv2.INTER_AREA), str(i % N), (8, 28), 0, .8, (0, 255, 0), 2)
def pool(): from multiprocessing import Pool; cv2.setNumThreads(1); return Pool(max(1, min(6, (os.cpu_count() or 2)//2)))      # 6: more needs more than 16 GB of memory
def joins():
    """One strip per join, and the loop: out/join_NN.jpg. Look for ghosts, jumps in size or brightness, and moves that change direction."""
    os.makedirs("out", exist_ok=True); R = [(f"{s['id']}_{n['id']}", range(n["start"]-2, n["start"]+s["overlap"]+2)) for s, n in zip(S, S[1:])]+([("loop", range(N-6, N+2))] if LOOP else [])
    with pool() as q:
        for k, r in R: F = q.map(small, r, chunksize=1); cv2.imwrite(f"out/join_{k}.jpg", np.hstack(F)); print(f"out/join_{k}.jpg")
def film(out):
    assert os.path.exists("audio/mix.wav"), "run ./short sound first"; F = FILES()
    for s in S: assert len(F[s["id"]]) == s["frames"], f"take {s['id']}: {len(F[s['id']])} of {s['frames']} frames"
    # loudness is set in sound.py: a second loudnorm here would pump the levels
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart".split()+[out], stdin=subprocess.PIPE)
    with pool() as q:
        for f in q.imap(frame, range(N), chunksize=4): p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait() == 0; print(out)
