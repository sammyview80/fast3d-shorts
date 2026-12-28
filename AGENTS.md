# For coding agents

This repository makes vertical 3D explainer shorts in code. To make a film, follow `skills/make-3d-short/SKILL.md` step by step.

- Install once: `./install.sh`. Check: `./short doctor`. All commands: `./short help`.
- Copy techniques from `films/cookbook/scenes.py`, one recipe per take.
- One film = one folder in `films/` with `film.py` (script, times, joins, sounds) and `scenes.py` (3D). Everything else in that folder is made by the commands and is not in git.
- `kit/`: `film` plan, `voice` speech and word times, `scene` + `geo` + `shaders` 3D, `parts` + `people` ready models, `sound`, `post` joins, grade, captions, `check`, `cli`.
- After a change in `kit/`: `.venv/bin/python tests/test_kit.py`, then `./short look popcorn` and look at the picture.
- You must look at rendered pictures. If you have no way to see images, say so to the user before you start.
