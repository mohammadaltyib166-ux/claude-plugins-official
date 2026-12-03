# mohammad (محمد)

Skill that builds a 23-second vertical Arabic intro video in the "محمد" style: a live-typed greeting,
the person's photo drawn by a pen tool and filled as a black silhouette, giant Cairo titles that invert
over it, a before/after toggle, services on the beat, connected work steps, and a live-typed CTA.

```bash
python3 skills/mohammad/scripts/build.py --config config.json --photo photo.png --out intro.mp4 --preview
python3 skills/mohammad/scripts/build.py --config config.json --photo photo.png --out intro.mp4
```

See `skills/mohammad/SKILL.md` and `skills/mohammad/assets/example-config.json`.
Requires ffmpeg, node + playwright, python3 + opencv-python-headless + numpy.
