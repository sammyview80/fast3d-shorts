"""The edit. Reads film.py and the recorded voice in the current folder, writes shots.json and PLAN.md, and checks the rules of the style."""
import importlib.util, json, os, wave
FPS, OV = 24, {"dissolve": 4, "zoom": 4, "cube": 8, "loop": 4, "end": 0}
def load():
    s = importlib.util.spec_from_file_location("film", "film.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.LOOP = getattr(m, "LOOP", True); return m
def end():
    """Length of the film in frames = length of the voice."""
    w = wave.open("audio/vo.wav"); return round(w.getnframes()/w.getframerate()*FPS)
def words(): return json.load(open("audio/vo.words.json"))
def shots(): return json.load(open("shots.json"))
def plan():
    F = load(); N = end(); fr = lambda s: round(s*FPS); W = words(); S = []; C = F.TAKES; bad = []
    if F.LOOP: assert C[-1]["join"] == "loop", 'a looping film ends with join="loop"'
    for i, c in enumerate(C):
        # a looping film: the last take dissolves into the first 4 frames of take 01, which are rendered before film frame 0
        a = fr(c["at"])-(4 if F.LOOP and i == 0 else 0); n = fr(C[i+1]["at"]) if i+1 < len(C) else N; ov = 0 if i+1 == len(C) else OV[c["join"]]; b = [fr(x[0]) for x in c["beats"]]+[n]
        assert b[0] == fr(c["at"]), f"take {c['id']}: the first beat must start with the take"; assert n > a and b == sorted(b), f"take {c['id']}: times out of order (film ends at {N/FPS:.2f} s)"
        S.append({"id": c["id"], "start": a, "frames": n+ov-a, "join": c["join"], "overlap": ov, "set": c.get("set", ""), "beats": [{"start": p, "frames": q-p, "t": round((p-a)/FPS, 3), "camera": x[1], "action": x[2], "voice": " ".join(w["w"] for w in W if p <= w["s"]*FPS < q)} for x, p, q in zip(c["beats"], b, b[1:])]})
    B = [b for s in S for b in s["beats"]]; first = F.VOICE[0][0].split(); wpm = len(W)/(W[-1]["e"]-W[0]["s"])*60
    for ok, t in ((len(first) <= 10, f"first sentence has {len(first)} words, at most 10"), (not F.VOICE[0][0].endswith("?") and first[0].lower() not in ("did", "imagine", "welcome", "today"), "start with an event, not a question or an introduction"), (165 <= wpm <= 198, f"{wpm:.0f} words a minute, aim for 172 to 190"), (all(b["frames"] <= 48 for b in B), f"a beat is longer than 2 s: {[b['start']/FPS for b in B if b['frames'] > 48]}"), (N/FPS/len(B) <= 1.6, f"a new move or action every {N/FPS/len(B):.2f} s, aim for 1.5 or faster"), (sum(s["join"] == "cube" for s in S) <= 2, "at most two cube spins")): bad += [] if ok else [t]
    json.dump(S, open("shots.json", "w"), indent=1)
    t = f"# {F.TITLE}\n\n{N} frames, {N/FPS:.2f} s, {len(S)} takes, {len(B)} beats, {wpm:.0f} words a minute. Made by `./short plan`: edit film.py, not this file.\n"
    for s in S: t += f"\n## Take {s['id']}\n{s['set']}\n\n{s['frames']} frames from film frame {s['start']}, join to next: {s['join']}\n\n| film s | take s | length s | camera | action | voice |\n|---|---|---|---|---|---|\n"+"\n".join(f"| {b['start']/FPS:.2f} | {b['t']:.2f} | {b['frames']/FPS:.2f} | {b['camera']} | {b['action']} | {b['voice'] or '(pause)'} |" for b in s["beats"])+"\n"
    open("PLAN.md", "w").write(t); print(t); [print("STYLE WARNING:", x) for x in bad]
