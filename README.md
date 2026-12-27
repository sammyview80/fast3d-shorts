# fast3d-shorts

Give a coding agent a topic, get a finished vertical 3D explainer short: script, voice, realistic 3D, moving camera, transitions without a hard cut, captions, sound effects, music, endless loop. All in code, all on your own computer. No Blender, no accounts, no credits.

![Frames of the example film](docs/popcorn.jpg)

The example film, 17 s, made only with this repository: [docs/popcorn.mp4](docs/popcorn.mp4). Its full render took about 35 minutes on the laptop GPU named below; a half-size draft takes about 8.

## Install

```bash
git clone https://github.com/sammyview80/fast3d-shorts && cd fast3d-shorts && ./install.sh
```

You need Linux, or a Mac with Apple Silicon, `ffmpeg`, about 3 GB of disk, and a GPU with ray tracing that [Vork](https://github.com/voyager-so/vork) supports. The installer adds the renderer, a Python environment, the voice models and a skill for Claude Code, Codex and other agents, then draws a test picture. **Tested only on Linux with an NVIDIA RTX 5050 laptop GPU (8 GB).** Macs, AMD cards and Windows (through WSL) are not tested.

## Use

With an agent (Claude Code, Codex, or any harness that reads `AGENTS.md` and can see pictures):

> Use the make-3d-short skill. Topic: why your fingers wrinkle in water.

By hand:

```bash
./short make popcorn          # the example film
./short new wrinkles          # your own: edit films/wrinkles/film.py and scenes.py
./short voice wrinkles        # script to voice and word times
./short plan wrinkles         # timing table and style warnings
./short look wrinkles 01      # quick stills of take 01
./short make wrinkles         # everything: out/wrinkles.mp4
```

Quality depends on the agent: the kit gives it hands, organs, people, materials, light, camera, joins and sound, but it has to model what is special in your story, and it has to look at its own pictures and fix them.

## What is inside

| | |
|---|---|
| 3D | path tracing, depth of field, motion blur; hand with five poses, 28 human organs and bones, dressed people with hair, props, particles, morphs |
| Look | teal studio with a soft glow, one marker colour, wet and dry natural materials, film grade |
| Transitions | dissolve in motion, zoom blur, cube spin, seamless loop |
| Captions | timed on the spoken word, one to four words |
| Sound | 22 effects made by code, thumb piano that fits the loop, -14 LUFS |
| Guides | [STYLE](docs/STYLE.md) script and camera, [KIT](docs/KIT.md) 3D reference and traps, [REVIEW](docs/REVIEW.md) checklist |

## Licence

Code: MIT. Assets: CC0, CC BY 4.0 and OFL, see [CREDITS.md](CREDITS.md). **If your film shows an organ or bone, add the BodyParts3D credit line.** The voice is synthetic: label it where the platform asks for that. This project is not connected to any channel; do not use it to copy someone's footage, voice or characters.
