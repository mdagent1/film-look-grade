---
name: film-look-grade
description: >-
  Give a video or photo a cinematic color grade with one command — pick a look
  (teal-orange, kodak, bleach, noir, vintage, cyberpunk), optionally add film
  grain and a vignette. Audio is preserved. Use when the user wants to color
  grade, add a film look, apply a cinematic/LUT-style color, or make footage
  look more filmic. ffmpeg only — no LUT files, no build step.
---

# Film-Look Grade

Apply a cinematic color grade to a video (or photo) in one command. Six built-in
looks, optional film grain and vignette, audio kept untouched.

## When to use
The user wants footage or a photo to look more cinematic / graded / "like film":
color grading, a film look, a LUT-style color, teal-and-orange, black & white, etc.

## Requirements
- `ffmpeg` + `ffprobe` on PATH.
- Python 3 (standard library only).

## How to run
```bash
python3 scripts/film_look.py --in clip.mp4 --out graded.mp4 --look teal-orange
```
Photo, warmer look, more grain:
```bash
python3 scripts/film_look.py --in photo.jpg --look kodak --grain 0.2
```
Batch a whole folder:
```bash
python3 scripts/film_look.py --in ./footage --look noir
```
See all looks: `python3 scripts/film_look.py --list`

## The looks
| Look | Feel |
|------|------|
| `teal-orange` | modern blockbuster — teal shadows, warm skin |
| `kodak` | warm, gentle film emulation — flattering on people |
| `bleach` | bleach-bypass — desaturated, gritty, high contrast |
| `noir` | high-contrast black & white |
| `vintage` | faded, warm, lifted blacks — old-photo mood |
| `cyberpunk` | neon — cyan shadows, magenta highlights, punchy |

## Options
| Flag | Default | What it does |
|------|---------|--------------|
| `--in` | (required) | A video, a photo, or a folder to batch. |
| `--out` | `<name>_<look>.<ext>` | Output file (single input only). |
| `--look` | `teal-orange` | Which grade to apply. |
| `--grain` | `0.10` | Film grain, `0`–`1`. `0` = none. |
| `--vignette` | off | Add a subtle vignette. |
| `--list` | — | Print the looks and exit. |

## Notes
- **Audio is preserved** with `-c:a copy` (no re-encode) when the input has sound.
- **Photos work too** — the same grade renders a single image (great for a quick before/after).
- Grades are intentionally subtle. For a stronger effect, stack: grade once, then run the
  output through another look, or raise `--grain` / add `--vignette`.
- **Colors look wrong / washed?** Some grades (bleach, vintage) are meant to desaturate —
  that's the look. Try `teal-orange` or `kodak` for a truer-to-life cinematic result.
