# Credits and licences

The code of this repository is MIT (see LICENSE). The assets keep their own licences.

| What | From | Licence | Changed |
|---|---|---|---|
| `assets/anatomy/organs.npz` | [BodyParts3D](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html) | CC BY 4.0 | subdivided, smoothed, scaled; the lungs are grown as the free space in the rib cage |
| organ pictures in `docs/` (cookbook 02, 03, 04 and `gallery/sleep.webp`) | BodyParts3D, as above | CC BY 4.0 | rendered |
| `assets/hand/`, `assets/people/` | [MakeHuman](https://static.makehumancommunity.org/) base mesh, rig, skins and clothes | CC0 | poses baked, sleeve modelled, prints removed from shirts, pictures converted to JPG |
| `assets/tex/rough_linen*`, `cotton_jersey*` | [Poly Haven](https://polyhaven.com/) | CC0 | colour made neutral |
| `assets/fonts/NotoSans-Bold.ttf` | Google Noto | SIL OFL 1.1, `assets/fonts/OFL.txt` | no |
| method in `kit/voice.py: times()` | claude-animation-skills, (c) 2026 Artem Novitckii | MIT, same text as LICENSE | rewritten |

Fetched by `install.sh`, not part of this repository: [Vork](https://github.com/voyager-so/vork) (renderer), [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (voice), [Parakeet through sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (word times). Read their licences before commercial use.

## Put this under every video that shows an organ, bone or skull from `organ()`

> BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution 4.0 International
