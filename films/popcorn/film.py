"""The edit of the film. Times are seconds of the film; read audio/vo.words.json for the time of every word.
Fact source (steam, softened starch, hull breaks, foam sets at once): https://www.sciencealert.com/mystery-solved-how-popcorn-pops"""
TITLE = "One kernel"
SPEED = 1.1
LOOP = True                                   # the last sentence runs into the first one, the last picture into the first
VOICE = [("She dropped one hard kernel into hot oil.", .12),      # (sentence, pause after it in seconds)
         ("Inside it, a tiny drop of water turned into steam.", .06),
         ("But the shell kept it trapped,", .0), ("so the pressure kept rising,", .0), ("until the hard starch went soft as jelly.", .10),
         ("Then the shell cracked. Pop!", .22),
         ("The jelly blew up into foam,", .0), ("and set in a blink.", .08),
         ("It tasted so good, that", .02)]
TAKES = [      # beats: (film second, camera, action). join: how this take goes into the next: dissolve, zoom, cube; the last one: loop
    {"id": "01", "at": 0., "join": "zoom", "set": "Teal studio, black pan with hot oil, a hand with a grey sleeve.", "beats": [
        (0., "close on the fingers", "the hand holds one yellow kernel over the pan"), (.40, "falls with the kernel", "the kernel drops"), (1.15, "low, close to the oil", "splash, bubbles"), (2.0, "dives into the kernel", "the kernel sizzles")]},
    {"id": "02", "at": 2.88, "join": "dissolve", "set": "The kernel as big as a hand, cut open.", "beats": [
        (2.88, "front", "the front half of the shell flies off"), (3.84, "pushes in on the big drop", "drops of water sit in the starch"), (4.96, "holds close", "the drop bursts into steam"), (5.92, "pulls back", "steam hits the shell and turns round"), (7.36, "slow turn to the left", "the kernel swells and shakes"), (8.88, "pushes in low", "the starch is still dull and hard"), (10., "close", "a wave goes through it: wet, shining, soft")]},
    {"id": "03", "at": 11.36, "join": "cube", "set": "Back in the pan.", "beats": [
        (11.36, "very close", "the kernel quakes in the bubbles"), (12., "still, tense", "a crack runs over the shell"), (12.48, "flies up with it", "pop: the shell bursts, white lobes shoot out"), (13.3, "half circle round it, slow motion", "it turns in the air"), (14.1, "the same move goes on", "a second row of lobes swells"), (14.8, "falls with it", "it is stiff now and drops into the pan")]},
    {"id": "04", "at": 15.92, "join": "loop", "set": "Same place and camera as the start of take 01.", "beats": [
        (15.92, "the camera of the first picture", "the fingers take the popcorn away, up out of the picture"), (16.72, "the same", "they come back with the next kernel")]}]
CUES = [      # (take, second in the take, sound, dB against the voice, pan, what is seen)
    ("01", .95, "tap", -7, 0, "kernel hits the pan"), ("01", .96, "splash", -8, 0, "oil"), ("01", 1.0, ("sizzle", 2.), -13, 0, "sizzling"), ("01", 2.5, ("whoosh", .7), -9, 0, "dive"),
    ("02", .05, "snap", -9, .2, "shell opens"), ("02", .1, ("whoosh", .5), -11, .4, "half flies off"), ("02", 1.0, ("whoosh", .6), -13, 0, "push in"), ("02", 2.08, "plop", -8, 0, "drop bursts"), ("02", 2.1, ("breath", .9), -9, 0, "steam"), ("02", 3.5, "tap", -10, -.4, "steam hits the shell"), ("02", 4.4, ("riser", 2.6), -13, 0, "pressure"), ("02", 5.0, "heartbeat", -9, 0, "it swells"), ("02", 7.1, "wet", -8, 0, "starch softens"), ("02", 7.7, "stretch", -11, 0, "jelly"),
    ("03", 0., ("sizzle", 1.1), -14, 0, "oil"), ("03", .1, ("roll", .5), -10, 0, "quake"), ("03", .64, "crack", -6, 0, "crack"), ("03", 1.12, "pop", 0, 0, "pop"), ("03", 1.12, "boom", -5, 0, "pop"), ("03", 1.3, ("whoosh", .8), -10, 0, "flies up"), ("03", 2.75, "rustle", -9, 0, "second lobes"), ("03", 4.2, "tap", -9, 0, "lands"),
    ("04", .30, "crunch", -7, 0, "taken"), ("04", .35, ("whoosh", .4), -13, 0, "hand up"), ("04", .9, ("whoosh", .4), -14, 0, "hand down")]
SILENCE = [(12.0, 12.45)]                     # the music stops just before the pop
