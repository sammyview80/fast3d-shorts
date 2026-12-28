# Contributing

Good first contributions:

- **A recipe**: one small scene with one technique, as a new take in `films/cookbook/`.
- **A film**: a folder in `films/` with `film.py` and `scenes.py`. List the source of each fact in the pull request.
- **A test on your machine**: the kit is only tested on Linux with an NVIDIA card. Open an issue with your system, GPU and the output of `./short doctor`, also when everything works.
- **A model for the kit**: only CC0 or CC BY sources. Add it to `CREDITS.md`.

## Before a pull request

```bash
.venv/bin/python tests/test_kit.py     # must pass
./short look popcorn                   # after a change in kit/: look at the pictures
./short make YOURFILM --draft          # for a film: the checks must pass
```

Add one or two stills to the pull request. Do not commit rendered films or anything else from `out/`.

## Rules for films

- Every claim is true, and you read the source yourself.
- No real person's face, no footage, voice or characters from someone else, no brands.
- The film ends well and loops: the last line leads into the first.
- No hard cuts. See [docs/STYLE.md](docs/STYLE.md) and [docs/REVIEW.md](docs/REVIEW.md).
