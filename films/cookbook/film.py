"""Eleven small scenes, one technique each, to copy from. Together they make a 20 s loop. The recipes are in scenes.py."""
TITLE = "Press a button"
LOOP = True
SPEED = 1.04
VOICE = [("Press a button, and a heart starts beating.", .05), ("The ribs rise, and the lungs fill with air.", .05), ("Deep in the skull, a brain lights up.", .05), ("Someone takes a step, and smiles.", .08), ("Ice melts.", .12), ("Marbles drop into a jar.", .08), ("A candle goes out.", .10), ("Down in the soil, a seed wakes up.", .05), ("And far below it, the whole planet glows.", .08), ("All you had to do was", .02)]
TAKES = [
    {"id": "01", "at": 0., "join": "zoom", "set": "Red button", "beats": [(0., "sways", "a finger waits over the button"), (.45, "pushes in", "press")]},
    {"id": "02", "at": 1.15, "join": "dissolve", "set": "Heart", "beats": [(1.15, "half circle", "it beats")]},
    {"id": "03", "at": 2.5, "join": "zoom", "set": "Rib cage, lungs, heart, in their real places", "beats": [(2.5, "circles", "ribs lift"), (3.8, "closer", "lungs fill")]},
    {"id": "04", "at": 5.08, "join": "cube", "set": "Half a skull with the brain", "beats": [(5.08, "from the front to the side", "skull turns"), (6.3, "pushes in", "the brain glows")]},
    {"id": "05", "at": 7.4, "join": "dissolve", "set": "A person", "beats": [(7.4, "whole figure", "one step"), (8.35, "flies to the face", "smile")]},
    {"id": "06", "at": 9.3, "join": "dissolve", "set": "Ice cube", "beats": [(9.3, "low", "it melts to a puddle")]},
    {"id": "07", "at": 10.28, "join": "dissolve", "set": "Glass jar", "beats": [(10.28, "circles", "twelve marbles fall"), (11.5, "closer", "they come to rest")]},
    {"id": "08", "at": 12.18, "join": "dissolve", "set": "Candle", "beats": [(12.18, "close", "the flame dances"), (12.95, "rises with the smoke", "it goes out")]},
    {"id": "09", "at": 13.62, "join": "dissolve", "set": "Soil cut open", "beats": [(13.62, "goes down into the soil", "the seed lies still"), (14.7, "up with the shoot", "root, shoot and leaves grow")]},
    {"id": "10", "at": 15.72, "join": "dissolve", "set": "The planet with a slice taken out", "beats": [(15.72, "flies out", "layers"), (17.1, "circles", "the core glows")]},
    {"id": "11", "at": 18.2, "join": "loop", "set": "The button again", "beats": [(18.2, "first picture", "the finger comes back")]}]
CUES = [("01", .72, "tap", -2, 0, "press"), ("01", .8, ("whoosh", .5), -9, 0, "zoom"), ("02", .10, "heartbeat", -3, 0, "beat"), ("02", .80, "heartbeat", -3, 0, "beat"), ("03", .2, "stretch", -11, 0, "ribs"), ("03", 1.3, ("breath", 1.), -7, 0, "air"), ("04", 1.2, ("riser", .7), -11, 0, "light"), ("04", 1.65, "ding", -9, 0, "brain on"), ("05", .1, "tap", -8, 0, "step"), ("05", .62, "tap", -8, 0, "step"), ("05", .9, ("whoosh", .5), -10, 0, "fly to the face"), ("06", .15, "wet", -8, 0, "melting"), ("06", .7, "plop", -9, 0, "drop"),
        *[("07", .28+.09*i, "tap", -9, (-1)**i*.3, "marble") for i in range(12)], ("08", .72, ("breath", .4), -7, 0, "blown out"), ("09", 1.1, "crunch", -9, 0, "seed opens"), ("09", 1.3, "stretch", -10, 0, "it grows"), ("10", .0, ("whoosh", .7), -9, 0, "fly out"), ("10", 1.2, ("riser", .9), -11, 0, "glow"), ("10", 1.9, "boom", -7, 0, "core"), ("11", .1, ("whoosh", .5), -12, 0, "hand comes back")]
