"""Local voice (Kokoro) and word times (Parakeet), no account and no cost. Writes audio/vo.wav and audio/vo.words.json."""
import difflib, glob, json, os, re
import numpy as np, soundfile as sf
from .film import load
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MODELS = os.environ.get("FAST3D_MODELS") or HERE+"/models"
def speak():
    from kokoro_onnx import Kokoro
    F = load(); k = Kokoro(MODELS+"/kokoro-v1.0.onnx", MODELS+"/voices-v1.0.bin"); out = []; os.makedirs("audio", exist_ok=True)
    for i, (say, pause) in enumerate(F.VOICE):
        a, sr = k.create(say, voice=getattr(F, "SPEAKER", "am_michael"), speed=getattr(F, "SPEED", 1.04)*(1 if i else .95), lang="en-us"); j = np.where(np.abs(a) > .01)[0]; a = a[max(0, j[0]-int(.02*sr)):j[-1]+int(.06*sr)]      # the hook a little slower
        a = np.r_[np.zeros(int(.12*sr) if i == 0 else 0), a, np.zeros(int(pause*sr))]; out.append(np.pad(a, (0, -len(a) % (sr//24))))      # whole film frames
    sf.write("audio/vo.wav", np.concatenate(out), sr); times(" ".join(s for s, _ in F.VOICE)); print(f"audio/vo.wav, {sum(map(len, out))/sr:.2f} s")
def times(script):
    # word timing method after words.py of claude-animation-skills, MIT, (c) 2026 Artem Novitckii
    import sherpa_onnx
    from scipy.signal import resample_poly
    d = glob.glob(MODELS+"/sherpa-onnx-nemo-parakeet*")[0]; rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+"/encoder.int8.onnx", decoder=d+"/decoder.int8.onnx", joiner=d+"/joiner.int8.onnx", tokens=d+"/tokens.txt", model_type="nemo_transducer")
    a, sr = sf.read("audio/vo.wav", dtype="float32"); g = np.gcd(16000, sr); s = rec.create_stream(); s.accept_waveform(16000, resample_poly(a, 16000//g, sr//g).astype("float32")); rec.decode_stream(s); H = []
    for tok, t in zip(s.result.tokens, s.result.timestamps):
        if tok[:1] in " ▁" or not H: H.append([tok.strip(" ▁"), float(t)])
        else: H[-1][0] += tok
    norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); W = script.split(); T = [None]*len(W); m = difflib.SequenceMatcher(a=[norm(w) for w in W], b=[norm(w[0]) for w in H], autojunk=False); hit = 0
    for b in m.get_matching_blocks():
        for k in range(b.size): T[b.a+k] = H[b.b+k][1]; hit += 1
    if hit < .8*len(W): print(f"warning: only {hit} of {len(W)} words were recognised, check the caption times")
    x = [i for i, t in enumerate(T) if t is not None]; T = np.interp(range(len(W)), x, [T[i] for i in x]); T = np.maximum.accumulate(T); E = [*T[1:], len(a)/sr]
    json.dump([{"w": w, "s": round(float(t), 3), "e": round(float(min(e, t+1.2)), 3)} for w, t, e in zip(W, T, E)], open("audio/vo.words.json", "w"), indent=0)
