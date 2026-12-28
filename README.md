<div align="center">

# fast3d-shorts

**Type a topic. Get a finished vertical 3D explainer short.**

Script, voice, realistic 3D, moving camera, transitions without a hard cut, captions, sound effects, music and an endless loop.
All in code, all on your own computer. No Blender, no account, no credits.

![Licence: MIT](https://img.shields.io/badge/code-MIT-blue) ![Output: 1080x1920](https://img.shields.io/badge/output-1080x1920-teal) ![Runs locally](https://img.shields.io/badge/runs-locally-orange)

![Frames of the popcorn film](docs/popcorn.jpg)

[Watch the popcorn film (17 s)](docs/popcorn.mp4) · [Watch the cookbook film (20 s)](docs/cookbook.mp4) · [Install](#install) · [The command](#the-command) · [Examples](#examples) · [Topics to try](#topics-to-try)

</div>

## Install

```bash
git clone https://github.com/sammyview80/fast3d-shorts && cd fast3d-shorts && ./install.sh
```

The installer adds the [Vork](https://github.com/voyager-so/vork) renderer, a Python environment, the voice models and the `/make-3d-short` command for your coding agents. Then it draws a test picture.

You need `ffmpeg`, `curl`, about 3 GB of disk, and a GPU with ray tracing that Vork supports.

| System | State |
|---|---|
| Linux, NVIDIA (RTX 5050 laptop, 8 GB) | tested |
| Linux with AMD, Mac with Apple Silicon, Windows through WSL | not tested; [tell us](https://github.com/sammyview80/fast3d-shorts/issues) how it went |

## The command

```text
/make-3d-short why your fingers wrinkle in water
```

The agent checks the facts, writes the script, builds the scenes, looks at its own pictures, fixes them and renders the film. Without a topic it offers three.

| Agent | Type | State |
|---|---|---|
| Claude Code | `/make-3d-short TOPIC` | command found |
| Codex | `$make-3d-short TOPIC`, or pick it in `/skills` | command found |
| Antigravity (app and CLI) | `/make-3d-short TOPIC` | command found (CLI) |
| OpenCode | `/make-3d-short TOPIC` | command found |
| Gemini CLI | "Use the make-3d-short skill. Topic: ..." | command found |
| Cursor, GitHub Copilot | "Use the make-3d-short skill. Topic: ..." | linked, not tested |
| Anything else that reads `AGENTS.md` | "Follow skills/make-3d-short/SKILL.md. Topic: ..." | not tested |

"Command found" means that the agent lists it after the install. How good the film gets depends on the model: it must be able to **see pictures**, because it judges its own renders.

Only want the command, for example after you moved the folder? `./install.sh --link`. It works inside this folder without any install step too.

## Examples

### Films made with this repository

| | Film | Shows | Source |
|---|---|---|---|
| <img src="docs/gallery/popcorn.webp" width="160" alt="Popcorn film clip"> | **Popcorn**, 17 s | hand, cutaway of a kernel, steam, 6 takes, loop | [films/popcorn](films/popcorn) |
| <img src="docs/cookbook/04-cutaway.webp" width="160" alt="Cookbook film clip"> | **Cookbook**, 20 s | one technique per scene, 11 takes, all join types | [films/cookbook](films/cookbook) |
| | **Template**, 2 takes | the smallest film that works; `./short new` copies it | [films/_template](films/_template) |

### Cookbook: ten recipes to copy

Each one is a few lines in [films/cookbook/scenes.py](films/cookbook/scenes.py). Look at one with `./short look cookbook 06`.

| | | | | |
|:-:|:-:|:-:|:-:|:-:|
| <img src="docs/cookbook/01-press.webp" width="150" alt="A finger presses a red button"> | <img src="docs/cookbook/02-beat.webp" width="150" alt="A beating heart"> | <img src="docs/cookbook/03-breathe.webp" width="150" alt="Lungs fill inside the ribs"> | <img src="docs/cookbook/04-cutaway.webp" width="150" alt="Half a skull with a glowing brain"> | <img src="docs/cookbook/05-person.webp" width="150" alt="A person steps and smiles"> |
| `take01` press | `take02` beat | `take03` breathe | `take04` cutaway, glow | `take05` walk, smile |
| <img src="docs/cookbook/06-melt.webp" width="150" alt="An ice cube melts"> | <img src="docs/cookbook/07-fall.webp" width="150" alt="Marbles fall into a jar"> | <img src="docs/cookbook/08-smoke.webp" width="150" alt="A candle goes out"> | <img src="docs/cookbook/09-grow.webp" width="150" alt="A seed grows in the soil"> | <img src="docs/cookbook/10-layers.webp" width="150" alt="A planet with a slice taken out"> |
| `take06` melt | `take07` fall, bounce | `take08` flame, smoke | `take09` grow | `take10` layers |

Heart, lungs, ribs, skull and brain: BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution 4.0 International.

### Where it came from

These older films were made with the same renderer and the same method, before this kit existed. Their scene code is **not** in this repository; the clips show what the method can reach with more modelling work.

| You never wake up | You wake up in a coffin | Your seat left the plane | Your ship flipped over | The toad and the beetle |
|:-:|:-:|:-:|:-:|:-:|
| <img src="docs/gallery/sleep.webp" width="150" alt="Clear body with its organs"> | <img src="docs/gallery/coffin.webp" width="150" alt="A person in a coffin"> | <img src="docs/gallery/plane.webp" width="150" alt="A person falls in a plane seat"> | <img src="docs/gallery/ship.webp" width="150" alt="Two hands under water"> | <img src="docs/gallery/toad.webp" width="150" alt="A toad on moss"> |

Organs in the first clip: BodyParts3D, same credit as above.

## Topics to try

Paste one after the command. They are questions, not facts: the agent has to open sources and check before it writes.

| Body | Everyday things | Nature | Big and far |
|---|---|---|---|
| why your fingers wrinkle in water | how a ballpoint pen writes | how a seed knows which way is up | what is under your feet, down to the core |
| what a hiccup is | what happens inside a lock when the key turns | how a gecko walks on glass | why the Moon always shows one side |
| why your ears pop on a plane | how a zipper closes | how a chick breathes inside the egg | how a black box survives a crash |
| what happens when you crack a knuckle | why an ice cube cracks in a drink | how a tree lifts water to the top | how a lighthouse was seen so far with one lamp |
| how a cut closes itself | how a match lights | how a spider makes its thread | what a stone does when it hits a lake |
| what your stomach does when it growls | how a microwave heats soup | how a firefly makes light | how a tunnel is dug under a river |

More control in one line:

```text
/make-3d-short how a zipper closes. 20 seconds, a curious child as the listener, end on something kind.
/make-3d-short a true rescue story from the sea, 40 seconds, happy ending. Show me the script first.
/make-3d-short fix take 03 of films/zipper: the hand floats above the table.
/make-3d-short one scene only: a heart beating in the rib cage, for my biology class.
```

## By hand

```bash
./short new zipper            # copies the template: edit films/zipper/film.py and scenes.py
./short voice zipper          # script to voice and word times
./short plan zipper           # timing table and style warnings
./short look zipper 01        # quick stills of take 01
./short make zipper --draft   # the whole film, half size
./short make zipper           # everything: films/zipper/out/zipper.mp4
```

A scene is one Python function. This is a whole one, a beating heart:

```python
def take02(S):
    """A beating organ: two quick swellings, then rest. scale takes one number for each axis."""
    T = S.T; b = sum(np.exp(-((T-t0)/.055)**2)+.55*np.exp(-((T-t0-.20)/.07)**2) for t0 in (.16, .86)); eye = orbit(keys(T, (0, -35), (3, 60)), 8, keys(T, (0, 5.2), (.3, 7.4), (3, 7.0)), (0, 0, 0))
    S.studio(eye, (0, 0, 0), size=1.6, floor=None); S.add(organ(S, "heart", size=2.), scale=np.c_[1+.10*b, 1-.05*b, 1+.10*b], rot=euler(0, 0, -8)); S.camera(eye, (0, 0, 0), 60, fstop=9)
```

And a join, a caption and a sound are one entry each in `film.py`:

```python
VOICE = [("Press a button, and a heart starts beating.", .05), ...]                      # captions follow the spoken words
TAKES = [{"id": "02", "at": 1.15, "join": "dissolve", "set": "Heart", "beats": [...]}]    # dissolve, zoom, cube or loop
CUES  = [("02", .10, "heartbeat", -3, 0, "beat")]                                        # take, second, sound, dB, left/right
```

## What is inside

| | |
|---|---|
| 3D | path tracing, depth of field, motion blur; a hand with five poses, 28 human organs and bones, dressed people with hair, props, particles, morphs |
| Look | teal studio with a soft glow, one marker colour, wet and dry natural materials, film grade |
| Transitions | dissolve in motion, zoom blur, cube spin, seamless loop |
| Captions | timed on the spoken word, one to four words |
| Sound | 22 effects made by code, thumb piano that fits the loop, -14 LUFS |
| Checks | finds hard cuts, frozen pictures, broken loops, wrong loudness |
| Guides | [STYLE](docs/STYLE.md) script and camera, [KIT](docs/KIT.md) 3D reference and traps, [REVIEW](docs/REVIEW.md) checklist |

## How long it takes

The popcorn film (17 s, 418 frames, 1080x1920) took about 35 minutes on the laptop GPU above, a half-size draft about 7. The render can be stopped and started again, and only changed takes are drawn again.

## Good to know

- An agent is not a studio. It has hands, organs, people, light, camera, joins and sound from the kit; what is special in your story it must model itself. Expect a few rounds.
- The voice is synthetic. Label it where the platform asks for that.
- **If your film shows an organ or bone, add the BodyParts3D line above to its description.**
- This project is not connected to any channel. Do not use it to copy someone's footage, voice or characters, or to show a real person.

## Contributing

Recipes, films, reports from other GPUs and CC0 models are welcome: [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Code: [MIT](LICENSE). Assets: CC0, CC BY 4.0 and OFL, see [CREDITS.md](CREDITS.md).
