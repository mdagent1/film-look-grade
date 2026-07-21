# Film-Look Grade — a Claude skill

Give a **video or photo** a **cinematic color grade** with one command. Six looks,
optional film grain and vignette, audio preserved. `ffmpeg` + Python 3 only —
no LUT files, no build step.

## Quick start
```bash
python3 scripts/film_look.py --in clip.mp4 --out graded.mp4 --look teal-orange
python3 scripts/film_look.py --in photo.jpg --look kodak --grain 0.2
python3 scripts/film_look.py --list
```

## Looks
`teal-orange` · `kodak` · `bleach` · `noir` · `vintage` · `cyberpunk`

See [`SKILL.md`](SKILL.md) for the full option reference.

## Install as a Claude skill
Copy this folder into your Claude skills directory (e.g. `~/.claude/skills/film-look-grade/`),
then ask Claude to "give this clip a teal and orange grade."

## Requirements
`ffmpeg` + `ffprobe` on PATH · Python 3 (standard library only)

---
Part of the **Dunham Motion Skills** series — free craft skills for people new to Claude.
