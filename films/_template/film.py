"""The edit. Times are seconds of the film. Order of work: VOICE, then ./short voice, then TAKES with the times from audio/vo.words.json, then scenes.py, then CUES.
Fact sources: (put the address of every page a claim rests on here)"""
TITLE = "Template"
LOOP = True                 # last sentence leads into the first, last picture into the first
# SPEAKER = "am_michael"    # any Kokoro voice;  SPEED = 1.04;  CAPTION_Y = .78;  MUSIC = -20 (dB against the voice)
VOICE = [("He dropped a ball into a glass jar.", .10), ("It bounced twice, and that felt so good that", .05)]      # (sentence, pause after it in seconds)
TAKES = [                   # beats: (film second, camera, action), at most 2 s apart. join to the next take: dissolve, zoom or cube; the last one: loop
    {"id": "01", "at": 0., "join": "dissolve", "set": "Teal studio, glass jar.", "beats": [(0., "close, drifts in", "the hand holds the ball over the jar"), (.45, "falls with it", "the ball drops and bounces")]},
    {"id": "02", "at": 2., "join": "loop", "set": "The same.", "beats": [(2., "half circle round the jar", "the ball rolls out"), (3.2, "back to the first picture", "the hand brings the next ball")]}]
CUES = [("01", .95, "tap", -6, 0, "first bounce"), ("01", 1.3, "tap", -9, 0, "second bounce"), ("02", .1, ("whoosh", .7), -12, 0, "camera flies round")]      # (take, second in the take, sound, dB, pan, what is seen)
SILENCE = []                # (from, to) film seconds without music
