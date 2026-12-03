---
name: mohammad
description: >-
  "محمد" style: builds a vertical (9:16, 23 s) Arabic kinetic-typography personal intro video in a
  design-tool look. A greeting types itself, a named cursor selects it, a pen tool draws the person's
  photo as a black silhouette, giant Cairo titles invert over the silhouette, a toggle sets up a
  before/after idea, services flash on a 0.5 s beat, steps connect with a wavy line, and it ends on a
  summary card and a CTA typed live. Use this skill whenever the user says "محمد", "ستايل محمد",
  "اسكل محمد", or asks for an Arabic intro/تعريف/بورتفوليو/ريلز/تيك توك video for a person, craftsman,
  freelancer or small business with their name, specialty, years of experience and a call to action,
  or wants "نفس الفيديو" / "نفس الاستايل" for someone else, even if they don't name the skill.
---

# محمد: Arabic personal intro video

This skill rebuilds one specific, proven style: a 23-second vertical intro made of 6 scenes. Everything
is rendered from an HTML template with Playwright, then encoded with ffmpeg. Your job is mostly to
**write good Arabic copy into a config file** and run one script. The template handles the motion.

## What you need from the user

1. **The content**: greeting, name, specialty, years of experience, 5 services, 4 work steps, and a
   call to action. If they only give some of these (often just name, specialty, years and CTA), write
   the rest yourself in their dialect and trade, then show them the full script before building.
2. **A portrait photo** on a plain white or light background (head and shoulders). The pen tool draws it
   and it becomes a black silhouette. If there is no photo, ask for one, since the hero shot depends on it.
   A busy background breaks the cut-out, so ask for a plainer photo, or one with the background removed.
3. Optional: colours (accent, main background, contrast-scene background) and their own music file.

## The 6 scenes (timings in seconds)

| # | Time | Scene | Config keys |
|---|---|---|---|
| 1 | 0 to 2.5 | **Hook**: blinking cursor, greeting types itself, cursor "`first_name`" drags a highlight, selection frame with handles | `greeting`, `first_name` |
| 2 | 2.5 to 5 | **Reveal**: pen tool traces the photo outline point by point, then fills it black | (photo) |
| 3 | 5 to 10 | **Identity**: 3 giant titles with motion-blur slides, inverting colour over the silhouette | `i_am`, `name_line1/2`, `title`, `years`, `title_line1/2`, `years_num`, `years_word`, `years_sub` |
| 4 | 10 to 12.3 | **Contrast**: dark scene, toggle OFF to ON, the caption changes from the weak idea to the strong one | `toggle_label`, `toggle_off`, `toggle_on_a` + `toggle_on_b` |
| 5 | 12.3 to 18.5 | **Proof**: 5 services, one per beat, on backgrounds alternating with the accent. The verb shows only on the first. Then 4 steps stack vertically joined by a wavy arrow | `list_verb`, `services` (exactly 5), `steps_label`, `steps` (exactly 4) |
| 6 | 18.5 to 23 | **Outro**: dense summary card, then a clean name lockup, then the CTA typed live, then a hold | `full_name`, `title`, `offer`, `services_line`, `years`, `badge`, `services_short`, `cta`, `corner_br` |

`assets/example-config.json` is a complete, working example (an aluminium craftsman). Copy it and
replace the values. Do not rename keys.

## Copy rules

These rules come from what the original user asked for. They are why the style reads clean:

- **No full stop at the end of any line.** The design is all display type, and trailing dots look like
  clutter. Mid-sentence "…" is fine.
- **Keep lines short.** Titles are 250 to 520 px tall on a 1080 px-wide screen. `name_line1/2` and
  `title_line1/2` should each be one or two words. The template shrinks overlong text to fit, but short
  text keeps it bold.
- **The toggle is the core idea of the video**: `toggle_off` is the common, weaker version ("looks nice…
  that's it") and `toggle_on_a + toggle_on_b` is the person's promise ("looks + lasts"). Make it specific
  to their trade.
- **`list_verb`** is a single verb that reads naturally before every service ("أصنع", "أصمّم", "أدرّس").
  It appears once, on the first service.
- **Steps** are the person's real process, in order, each one to three words.
- **The CTA** follows from the offer (for example, offer "تعليم وتطبيق" becomes "تابعني… نتعلّم ونطبّق
  خطوة بخطوة"). Use the user's dialect.
- Use Arabic-Indic digits (٨ not 8) to match the type.
- Spell trade words correctly (for example "ألمنيوم"), and mention it if you corrected the user's spelling.

## Build

Requirements: `ffmpeg`, `node` with `playwright`, and `python3` with `opencv-python-headless` and `numpy`
(`pip install opencv-python-headless numpy` if missing).

```bash
SK=<this skill's directory>
python3 $SK/scripts/build.py --config config.json --photo photo.png --out intro.mp4 --preview   # contact sheet first
python3 $SK/scripts/build.py --config config.json --photo photo.png --out intro.mp4             # full video
```

- **Always run `--preview` first and look at `<out>_work/sheet.jpg`.** Check that no text overflows the
  edges, that the silhouette cut-out is clean (`<out>_work/silhouette.png`), and that the Arabic letters
  join correctly. A full render takes about a minute.
- `--music song.mp3` replaces the generated 120 BPM beat. Recommend the user's own trending track at
  about 120 BPM so the cuts stay on the beat. The generated beat is a placeholder.
- Colours: `accent` (default `#4361EE`), `bg`, the main background (default `#F0E0D0`), and `dark`, the
  contrast-scene background (default `#09090F`). Keep `bg` light: the titles use colour inversion over
  the black silhouette, so they read dark on the background and white on the silhouette.

## Fixed parts (edit `assets/template.html` only if the user asks)

- Font: Cairo (300, 400, 700, 900), bundled in `assets/fonts`.
- Format: 1080×1920, 30 fps, 23 s. The scene timing map is `OLD`/`NEW` near `function render` in the
  template. To lengthen a scene, increase its value in `NEW` and its later neighbours. The beat in
  `build.py` (`AUDIO`) uses the same times, so shift those too.
- Small design-tool labels (frame tag, pen "قلم P", auto-layout tags, guides, timecode) are part of the
  look. They are generic UI words, not content.

## Deliver

Send the MP4 to the user. List the script that appears on screen, scene by scene, in a short table, and
note any wording you wrote for them, so they can ask for changes. Offer the usual follow-ups: edit any
line, swap colours, use their own music.
