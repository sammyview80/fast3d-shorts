---
name: make-3d-short
description: Makes a finished vertical 3D explainer short (1080x1920, 15 to 60 s) from a topic, entirely in code on this computer - script, voice, realistic 3D scenes, camera moves, seamless transitions, captions, sound effects, music, endless loop. Bright teal studio, cutaways, realistic hands and organs, no hard cuts. Use when the user asks for a 3D short, a viral 3D explainer, a "what happens inside" or "how it works" video, or wants to add to or fix a film made with this kit. Free and local, no account, no credits.
---
# Make a 3D short

What the user typed after the command is the topic. If there is nothing, offer three topics (step 1).

The kit is the repository that holds this file:

```bash
REPO=$(cd "$(dirname "$(readlink -f PATH_OF_THIS_FILE)")/../.." && pwd)     # the folder with ./short and ./install.sh
```

If `$REPO/.venv` is missing, run `$REPO/install.sh` once. If something fails later, run `$REPO/short doctor`.

Read `$REPO/docs/STYLE.md` before you write the script and `$REPO/docs/KIT.md` before you write scenes. Look at `$REPO/films/popcorn` for the level of detail that is expected, and copy from `$REPO/films/cookbook/scenes.py`: one recipe each for pressing, beating, breathing organs, cutaway, walking and smiling, melting, falling, flame and smoke, growing, layers.

## Steps

1. **Topic and facts.** If the user gave no topic, offer three: something ordinary with an inside nobody has seen, or a true story with a good ending. Open pages that support every claim.
2. `./short new NAME`. Write `VOICE` in `films/NAME/film.py`. Show the user the script if they want a say; otherwise go on.
3. `./short voice NAME`. Read `audio/vo.words.json`: the time of every word.
4. Write `TAKES`: 4 to 8 takes, a beat at most every 2 s, times on the words. `./short plan NAME` prints the plan and style warnings. Fix the warnings.
5. Write `scenes.py`, one take after the other. After each: `./short look NAME 01` and **open `out/look.jpg` with your image viewer tool**. Fix what looks fake, floating, empty or unclear, and look again. Expect 3 to 6 rounds per take. This step decides the quality.
6. Write `CUES`: one sound for every contact you can see.
7. `./short make NAME --draft` (half size). Look at `out/film_*.jpg` and `out/join_*.jpg`. Fix.
8. `./short make NAME`. It takes a while (time a few frames first and tell the user); run it in the background and check the log. It can be stopped and started again: finished frames are kept.
9. Review with `docs/REVIEW.md`, the last time by a fresh agent that has not seen the scenes. Fix, run `./short make NAME` again: only changed takes are rendered.
10. Hand over `films/NAME/out/NAME.mp4`, with: the fact sources, the credit line from CREDITS.md if an organ or bone is shown, a note that the voice is AI (most platforms want a label), and what you could not check. If you cannot hear, say that you have not listened to the sound.

Never post or upload the film without a clear yes from the user.

## Rules
- Do not copy footage, voice, characters, logo or sentences of any channel. The method is free, their work is not.
- No likeness of a real person. No gore; insides look like a clean, wet anatomical model.
- One render at a time: the kit takes a lock on the GPU by itself.
