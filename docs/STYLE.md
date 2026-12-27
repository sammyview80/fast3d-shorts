# The style: script, camera, colour, joins, captions, sound

Numbers marked (m) were measured frame by frame on ten very popular shorts of one 3D explainer channel in December 2026. They describe what the style is. They do not prove what causes views.

## Script
- 73 to 107 words for 25 to 33 s (m), 166 to 193 words a minute (m). `./short plan` prints yours.
- **First sentence = an event**, at most 10 words: person or creature + physical verb + odd object. "He dropped a ball into a glass jar." Never a question, a greeting, "did you know" or the topic name.
- Then: why that is a problem ("but", "now"), three to six physical steps ("then", "so", "until"), a turn, and a last line. One clause is one picture that can be filmed.
- Say the wrong guess before the truth. Name the topic late, as a reward. No call to action.
- **Happy ending**: a win, a rescue, a relief or a warm joke.
- **Endless loop** (`LOOP = True`): the last sentence is left open and the first one completes it ("It tasted so good, that" ... "she dropped one hard kernel into hot oil"), or it is a question that the first sentence answers. The last picture is the first picture.
- Every claim rests on a page you have opened. Put its address at the top of `film.py`. If you cannot confirm a number, leave the number out.
- Real people: tell the event, never show a likeness of the person. `person()` makes invented adults.

## Camera and takes
- **No hard cuts** (0 in all ten (m)). 4 to 8 takes, each one set with several beats.
- A fast move or a new action every 1.1 to 1.9 s (m). At rest the camera still drifts. Never a held picture.
- Close-ups fill the frame: hand, tool, creature, cutaway. Whole bodies only to set the place.
- If the story has an inside, show it within the first 5 s: cut the thing open or fly in.
- The camera follows the thing that moves. Ease in and out with `keys()`; start the move a few frames before the word.
- The subject sits in the upper two thirds. Keep the caption band (74 to 82 % of the height) free of the important part.
- Lens 60 for objects, 24 to 35 inside a body, 85 for faces.

## Joins (`"join"` in film.py)
| join | length | use |
|---|---|---|
| none: fly there in the same take | | first choice: the next thing happens two hand widths away |
| `dissolve` | 4 frames | most changes of set. Both sides move in the same direction, best with the subject at the same place and size |
| `zoom` | 4 frames and blur | going into something or out of a micro view. The camera should already be diving |
| `cube` | 8 frames | "then", "finally". Once a film, twice at most |
| `loop` | last 4 frames | the last take of a looping film: it ends in the pose of the first picture |

## Colour and light
- `S.studio()`: one flat teal backdrop with a soft white glow behind the subject, floor melting into it. Bright, soft light; dark pictures only for a moment.
- **One marker colour** through the whole film for the thing to follow (yellow kernel, red ball, green germ). Everything else grey, white, skin or wood.
- Red and orange light only for heat, danger or the inside of a body.
- Materials a little richer than life: wet things shine, dry things have pores. No plain plastic look.

## Captions
Made by `./short film` from the word times: one line, one to four words, white with a thin dark edge, 78 % height, no colour words, no animation. Do not add other text, except a big number in the scene when the number is the point.

## Sound
- Every visible contact gets a sound at its frame (`CUES`): taps, wet, snap, splash, whoosh on fast moves. About one a second, 7 to 14 dB under the voice; the one big moment at 0 dB.
- Quiet thumb piano under it all. `SILENCE` stops it for half a second before the big moment.
- The mix is set to -14 LUFS and wraps round the loop by itself.
