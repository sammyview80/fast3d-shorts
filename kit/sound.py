"""Contact sounds, whooshes and a soft music bed, all made by code, under the voice. Writes audio/mix.wav at -14 LUFS.
The cue sheet is CUES in film.py: (take, second in the take, sound, dB against the voice, pan -1 to 1, what is seen).
sound is a name from SOUNDS, or (name, arguments...), for example "tap" or ("whoosh", .6)."""
import re, subprocess
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from .film import load, shots, end, FPS
SR = 48000; r = np.random.default_rng(11)
T = lambda d: np.arange(int(d*SR))/SR
def lp(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X/(1+(q/f)**4), len(x))
bp = lambda x, a, b: lp(x, b)-lp(x, a)
norm = lambda x: x/max(1e-9, np.abs(x).max())
noise = lambda d, a, b: norm(bp(r.standard_normal(int(d*SR)), a, b))
hump = lambda d, p=.5: np.sin(np.pi*(T(d)/d)**(np.log(.5)/np.log(p)))   # rises and falls, top at p
def put(x, at, s): k = int(at*SR); s = s[:max(0, len(x)-k)]; x[k:k+len(s)] += s
def wrap(x, at, s): np.add.at(x, (int(at*SR)+np.arange(len(s))) % len(x), s)   # what runs over the end is heard again at the start: the loop has no hole
def add(*X): x = np.zeros(max(map(len, X))); [put(x, 0, y) for y in X]; return norm(x)   # sounds of any length, started together
def grains(d, rate, make, p=.5):
    """Many tiny sounds, most of them around p of the length."""
    x = np.zeros(int(d*SR)+2400)
    for q in r.beta(1+2*p, 3-2*p, int(rate*d)): put(x, q*d, make()*r.uniform(.2, 1))
    return norm(x)
def ring(d, f, q): return norm(sum(a*np.sin(2*np.pi*f*m*T(d))*np.exp(-T(d)*z*q) for m, a, z in ((1, 1, 1), (2.32, .5, 1.6), (4.25, .3, 2.6), (6.63, .15, 4)))*(1-np.exp(-T(d)*2500)))
def chirp(): f, d = r.uniform(280, 1300), r.uniform(.012, .035); return np.sin(2*np.pi*(f*T(d)+f*r.uniform(4, 14)*T(d)**2))*np.exp(-T(d)*130)
def tick(): d = .008; return r.standard_normal(int(d*SR))*np.exp(-T(d)*r.uniform(500, 1500))
# ---- the sounds
def wet(d, p=.5, rate=120): x = grains(d, rate, chirp, p); x[:int(d*SR)] += .45*noise(d, 220, 1900)*hump(d, p)*(.6+.4*np.abs(lp(r.standard_normal(int(d*SR)), 25))/.03).clip(0, 1.4); return norm(x)   # squish, slime
def tap(f=900, body=170): return add(.8*ring(.12, f, 45), .7*np.sin(2*np.pi*body*T(.18))*np.exp(-T(.18)*34), .5*noise(.02, 900, 6000)*np.exp(-T(.02)*220))
def snap(): return add(noise(.012, 1200, 7000), .8*np.sin(2*np.pi*(500*T(.062)-2600*T(.062)**2))*np.exp(-T(.062)*70))
def stretch(d): return add(grains(d, 170, chirp, .75), .25*noise(d, 500, 1500)*hump(d, .8))
def dust(d, p=.35): return add(norm(bp(grains(d, 900, tick, p), 1800, 9000)), .1*noise(d, 2500, 8000)*hump(d, p))
def dry(d): return norm(bp(grains(d, 70, tick), 900, 6000))   
def crack(): return norm(bp(grains(.3, 110, tick, .7), 500, 7500))
def pop(): return add(np.sin(2*np.pi*(150*T(.16)+3.2*(1-np.exp(-T(.16)*45))))*np.exp(-T(.16)*26), .4*noise(.015, 700, 6000))
def plop(f=260, d=.2): return norm(np.sin(2*np.pi*(f*T(d)+f*4.5*T(d)**2))*np.exp(-T(d)*17)*(1-np.exp(-T(d)*400)))
def splash(): x = noise(.9, 350, 6500)*np.exp(-T(.9)*15)*(1-np.exp(-T(.9)*90)); return norm(x+.5*grains(.9, 40, lambda: plop(r.uniform(700, 1900), .05), .45)[:len(x)])
def bubbles(d, rate, lo=350, hi=1100): return grains(d, rate, lambda: plop(r.uniform(lo, hi), r.uniform(.04, .1)), .35)
def rustle(d): return norm(noise(d, 1200, 7000)*hump(d, .4)*np.abs(lp(r.standard_normal(int(d*SR)), 28))**1.5)
def crunch(): x = grains(.11, 260, tick, .35); return norm(bp(x, 700, 7500)+.5*bp(x, 180, 700))
def roll(d):   # a hard thing rolling out: knocks that come faster and softer
    x = np.zeros(int(d*SR)+9000); q, g = 0., 1.
    while q < d: put(x, q, tap(1150+r.uniform(-60, 60), 260)*g); q += .05+.10*g; g *= .82
    return norm(x)
def breath(d): return noise(d, 90, 420)*hump(d, .4)
def snore():   # in with a small rattle, out with a thin whistle
    a, b = .5, .5; k = T(a); buzz = np.maximum(0, np.sin(2*np.pi*(64*k+14*k*k)))**6; i = norm(bp(buzz*(1+.5*noise(a, 200, 1500)), 180, 1100))*hump(a, .7)
    k = T(b); o = (.5*np.sin(2*np.pi*(1150*k-260*k*k+.8*np.sin(2*np.pi*6*k)/6))+.6*noise(b, 700, 2600))*hump(b, .3); return np.r_[i, np.zeros(int(.07*SR)), o*.6]
def whoosh(d, f=1500): return lp(noise(d, 120, f*2), f)*hump(d, .55)**2
def sizzle(d): return norm(bp(grains(d, 400, tick), 2500, 11000)[:len(T(d))]+.25*noise(d, 3500, 9000)*hump(d, .4))
def boom(d=.7): return norm(np.sin(2*np.pi*(70*T(d)+9*(1-np.exp(-T(d)*18))))*np.exp(-T(d)*6)+.3*noise(d, 60, 400)*np.exp(-T(d)*12))
def heartbeat(): return add(.9*boom(.3), np.r_[np.zeros(int(.22*SR)), .6*boom(.3)])
def riser(d): return norm(lp(noise(d, 200, 5000), 3500)*(T(d)/d)**2.2)
def ding(f=1320): return ring(.9, f, 5)
SOUNDS = dict(wet=wet, tap=tap, snap=snap, stretch=stretch, dust=dust, crackle=dry, crack=crack, pop=pop, plop=plop, splash=splash, bubbles=bubbles, rustle=rustle, crunch=crunch, roll=roll, breath=breath, snore=snore, whoosh=whoosh, sizzle=sizzle, boom=boom, heartbeat=heartbeat, riser=riser, ding=ding)
DEFAULT = dict(wet=(.5,), stretch=(.4,), dust=(.6,), crackle=(.5,), bubbles=(.8, 28), rustle=(.4,), roll=(.5,), breath=(.4,), whoosh=(.5,), sizzle=(.8,), riser=(.8,))
def mix():
    F = load(); S = shots(); A = {s["id"]: s["start"]/FPS for s in S}; D = end()/FPS; n = int(round(SR*D)); t = np.arange(n)/SR; a, sr = sf.read("audio/vo.wav"); g = np.gcd(SR, sr); a = resample_poly(a, SR//g, sr//g)[:n]; vo = np.zeros(n); vo[:len(a)] = a
    rms = lambda x, d: np.sqrt(np.maximum(0, _run(x**2, int(d*SR))))
    vo = vo-lp(vo, 70); vo /= np.sqrt((vo[rms(vo, .05) > .01]**2).mean()); vo = np.tanh(vo*.55)/.55; talk = (rms(vo, .05) > .16).astype(float); duck = _run(talk, int(.16*SR)); fx = np.zeros((n, 2))
    for id, at, what, db, pan, *_ in F.CUES:
        name, *q = [what] if isinstance(what, str) else what; assert name in SOUNDS, f"{name}: choose one of {sorted(SOUNDS)}"; assert id in A, f"cue for unknown take {id}"; x = SOUNDS[name](*(q or DEFAULT.get(name, ()))); x = np.pad(x, 2400); x = x*10**(db/20)/max(rms(x, .05).max(), 1e-9); wrap(fx[:, 0], (A[id]+at) % D, x*(1-max(pan, 0))); wrap(fx[:, 1], (A[id]+at) % D, x*(1+min(pan, 0)))
    # ---- music: soft thumb piano; the tempo is bent so that a whole number of bars fills the film and the loop never stumbles
    mu = np.zeros(n); bars = max(4, 4*round(D/(4*60/108)/4)) if D > 12 else max(1, round(D/(4*60/108))); beat = D/bars/4; hz = lambda m: 440*2**((m-69)/12); key = lambda m, d=1.1: (np.sin(2*np.pi*hz(m)*T(d))*np.exp(-T(d)*4.5)+.18*np.sin(2*np.pi*3*hz(m)*T(d))*np.exp(-T(d)*14))*(1-np.exp(-T(d)*350))
    CH = ((60, 64, 67, 72), (57, 60, 64, 69), (65, 69, 72, 77), (55, 62, 65, 71)); PAT = (0, 2, 1, 3, None, 2, 1, None)
    for i in range(bars*8):
        c, m = CH[i//8 % 4], PAT[i % 8]
        if m is not None: wrap(mu, i*beat/2, key(c[m])*(.8 if i % 2 else 1.))
        if i % 8 == 0: wrap(mu, i*beat/2, sum(np.sin(2*np.pi*hz(q-12)*T(4*beat)) for q in c[:3])*hump(4*beat, .3)*.16)
    gate = np.ones(n)
    for x, y in getattr(F, "SILENCE", []): gate *= 1-np.interp(t, [x-.25, x, y, y+.3], [0, 1, 1, 0])      # music stops for a joke or a shock
    mu = mu/np.sqrt((mu**2).mean())*10**(getattr(F, "MUSIC", -20)/20)*gate; bed = noise(D+.01, 120, 900)[:n]; bed = bed/np.sqrt((bed**2).mean())*10**(-44/20)
    m = fx*(1-.25*duck)[:, None]+(bed+mu*(1-.5*duck)+vo)[:, None]
    if not F.LOOP: m *= np.minimum(1, (D-t)/.05)[:, None]
    assert np.isfinite(m).all(); m3 = np.r_[m, m, m]; q = -14.      # master three rounds and keep the middle one, so the limiter also loops
    for _ in range(7):
        p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"volume={q:.3f}dB,aresample=192000,alimiter=limit=.8:attack=2:release=60:level=false,aresample={SR},atrim=start_sample={n}:end_sample={2*n},asetpts=PTS-STARTPTS,ebur128=peak=true:framelog=quiet", "-c:a", "pcm_s16le", "audio/mix.wav"], input=m3.astype("<f4").tobytes(), capture_output=True, check=True).stderr.decode(); I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", p)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", p)[-1])
        if abs(I+14) <= .1: break
        q += -14-I
    print(f"audio/mix.wav {I} LUFS, true peak {P} dB"); assert abs(I+14) <= .5 and P < -1, "loudness not reached"
def _run(x, k): c = np.cumsum(np.r_[0, x]); h = max(1, k//2); i = np.arange(len(x)); return (c[np.minimum(i+h, len(x))]-c[np.maximum(i-h, 0)])/(2*h)
