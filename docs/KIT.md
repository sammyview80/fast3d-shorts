# The 3D kit

`from kit import *` in `scenes.py`. One function per take: `def take01(S): ...`. Units: 1 = 10 cm, Y up, the front looks along +Z. Read the docstrings in `kit/*.py` for all parameters; the working examples are `films/_template`, `films/cookbook` (one technique per take) and `films/popcorn`.

## Time
- `S.T`: seconds in the take, one value per frame. Everything that moves is an array over `S.T`.
- `S.at(2.88)`: a second of the film (as in `audio/vo.words.json`) as a second in this take. Use it for everything that belongs to a word.
- `keys(S.T, (0, a), (.4, b), ...)` soft curve through values (numbers or 3D points). `smooth(a, b, T)` 0 to 1. `orbit(az, el, dist, center)` camera path round a point.

## Scene
| call | what |
|---|---|
| `S.studio(eye, tgt, floor=, center=, size=, color=)` | teal backdrop, glow, three lamps. `size` = size of the subject in units |
| `S.add(node, pos=, rot=, scale=, show=)` | put something in; each value fixed or per frame |
| `S.group(a, b, ...)` | things that move together |
| `S.mesh((v, f), mat)`, `S.box`, `S.ball`, `S.rod` | shapes |
| `S.morph(V, f, mat)` | anything that bends, melts, grows: `V` = all vertices for every frame |
| `S.copies(mesh, mat, pos, rot, scale)` | thousands of the same |
| `S.particles(pos, vel, t0, life, size, color, ...)` | crumbs, drops, sparks. Steam and smoke: a few hundred, size .1 to .2, `soft=1, alpha=.3, glow=.4, gravity=.2, drag=2` |
| `S.light(pos, tgt, energy, size)` appended to `S.nodes` | an extra lamp for sparkle |
| `S.material(mat, coat=array)` | a material whose inputs change over time |
| `S.camera(eye, tgt, lens, focus=, fstop=)` | last line of every take |

Materials: `plain glossy metal GLASS BRASS STEEL flesh rough wood liquid glow`, `S.fabric()`, `S.img()` for your own pictures.

Shapes: `sphere tube lathe spline gridf implicit` (any formula to a mesh, for organic forms), `relax split join`, `noise fbm`. Bend a `sphere(120)` with numpy: that is how the corn kernel and the popcorn are made.

## Ready parts
- `hand(S, pos, rot, pose="pinch|point|open|cup|fist", gap=, to=, mix=, mirror=)`: realistic hand with a sleeve. Keep the upper end of the sleeve out of the picture.
- `organ(S, name, size=, cut=)`: `ORGANS` lists 28 real human organs and bones. Needs the credit line in CREDITS.md.
- `cavity(S)`: inside of a stomach or gut. Put a lamp in it.
- `person(S, pose, gender=, age=, race=, suit=, hair=, face={"smile": 1})`: an invented adult, 1.7 m = 17 units. Poses `stand walk sit` from `kit.people`, or your own `pose(h, t)`.
- `magnifier jar pan string`.

What is not here you model with shapes: look at reference photos first, build the outline, then three sizes of detail, then a material with pores or wetness.

## Traps, each one cost us hours
- **Look at pictures after every step** (`./short look FILM 02:0,.5,1`). Never go on from numbers alone.
- Do not run `look` for a film while `render` or `make` works on the same film: both write the same scene files.
- Fingers hold a thing only if `gap` = its width at the pads, and it moves with the same `pos` array.
- Things resting on a floor: lowest vertex on the floor, plus a small bounce when they land. Shake things that boil or strain.
- Clear bodies inside clear bodies give black pixels. A liquid is one thin skin (`liquid`), never a filled block.
- `flesh` and `rough` patterns sit on the first shape of a morph. If the thing starts ten times smaller, use ten times the `scale`.
- White or cream things burn out in the studio: base colour below .95, or `key=.8`.
- Hard particles look like dots or beads. Smoke and steam need `soft=1`. Thousands of see-through layers over each other make a frame ten times slower.
- Particles do not collide. Throw away those whose end point is outside the container (see take 02 of popcorn).
- Fast spins in one frame step blur into mush: at most 40 degrees a frame.
- `morph` warns if it cannot follow the motion: split it into two shorter ones.
- Error "out of memory": close other GPU programs, or run with `RES=720x1280`. `./short render` keeps finished frames.
