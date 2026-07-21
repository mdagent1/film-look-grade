#!/usr/bin/env python3
"""
Film-Look Grade
===============
Give a video (or photo) a cinematic color grade with one command. Pick a look,
optionally add film grain and a vignette. Audio is preserved untouched.
ffmpeg + Python stdlib only. No LUT files, no external tools.

Usage:
  python3 film_look.py --in clip.mp4 --out graded.mp4 --look teal-orange
  python3 film_look.py --in photo.jpg --out graded.jpg --look kodak --grain 0.2
  python3 film_look.py --in ./footage --look noir            # batch a folder
  python3 film_look.py --list                                # show all looks

Looks: teal-orange, kodak, bleach, noir, vintage, cyberpunk
"""
import argparse
import os
import shutil
import subprocess
import sys

VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}

# Each look is an ffmpeg filter chain. Kept subtle — grading should flatter, not shout.
LOOKS = {
    "teal-orange": (
        "colorbalance=rs=-0.10:gs=0.02:bs=0.10:rh=0.10:gh=0.02:bh=-0.10,"
        "eq=contrast=1.07:saturation=1.15"
    ),
    "kodak": (
        "curves=all='0/0.04 0.5/0.5 1/0.98',"
        "colorbalance=rs=0.04:rh=0.05:bs=-0.03:bh=-0.05,"
        "eq=saturation=1.08:contrast=1.04"
    ),
    "bleach": (
        "eq=saturation=0.35:contrast=1.32:brightness=-0.02,"
        "curves=all='0/0 0.25/0.18 0.75/0.86 1/1'"
    ),
    "noir": (
        "hue=s=0,eq=contrast=1.28:brightness=-0.02,"
        "curves=all='0/0 0.2/0.12 0.8/0.9 1/1'"
    ),
    "vintage": (
        "curves=all='0/0.08 0.5/0.5 1/0.95',"
        "colorbalance=rs=0.03:gs=0.05:bh=-0.04,"
        "eq=saturation=0.82:contrast=0.96"
    ),
    "cyberpunk": (
        "colorbalance=rs=-0.08:gs=0.00:bs=0.12:rh=0.10:gh=-0.04:bh=0.06,"
        "eq=contrast=1.12:saturation=1.35"
    ),
}

LOOK_BLURB = {
    "teal-orange": "the modern blockbuster look — teal shadows, warm skin",
    "kodak": "warm, gentle film emulation — flattering on people",
    "bleach": "bleach-bypass — desaturated, gritty, high contrast",
    "noir": "high-contrast black & white",
    "vintage": "faded, warm, lifted blacks — old-photo mood",
    "cyberpunk": "neon — cyan shadows, magenta highlights, punchy",
}


def die(msg):
    print(f"\n[film-look] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def have(binary):
    return shutil.which(binary) is not None


def has_audio(path):
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "a:0",
             "-show_entries", "stream=codec_type", "-of", "csv=p=0", path],
            stderr=subprocess.DEVNULL).decode().strip()
        return out == "audio"
    except Exception:
        return False


def build_chain(look, grain, vignette):
    chain = [LOOKS[look]]
    if grain > 0:
        # temporal luma grain; 0..1 maps to a tasteful 0..26
        chain.append(f"noise=alls={round(grain * 26)}:allf=t")
    if vignette:
        chain.append("vignette=PI/5")
    chain.append("format=yuv420p")
    return ",".join(chain)


def run(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr.decode(errors="replace"))
        die(f"ffmpeg failed (exit {proc.returncode})")


def grade_one(src, dst, chain):
    ext = os.path.splitext(src)[1].lower()
    if ext in IMAGE_EXTS:
        run(["ffmpeg", "-y", "-i", src, "-vf", chain, "-frames:v", "1", dst])
    else:
        cmd = ["ffmpeg", "-y", "-i", src, "-vf", chain,
               "-c:v", "libx264", "-crf", "18", "-preset", "medium",
               "-movflags", "+faststart"]
        cmd += (["-c:a", "copy"] if has_audio(src) else ["-an"])
        cmd += [dst]
        run(cmd)


def main():
    ap = argparse.ArgumentParser(description="Cinematic color grade for video or photos.")
    ap.add_argument("--in", dest="src", help="input video/photo, or a folder to batch")
    ap.add_argument("--out", help="output file (single input) — default: <name>_<look>.<ext>")
    ap.add_argument("--look", default="teal-orange", choices=list(LOOKS),
                    help="grade to apply (default: teal-orange)")
    ap.add_argument("--grain", type=float, default=0.10,
                    help="film grain 0..1 (default 0.10; 0 = none)")
    ap.add_argument("--vignette", action="store_true", help="add a subtle vignette")
    ap.add_argument("--list", action="store_true", help="list looks and exit")
    args = ap.parse_args()

    if args.list:
        print("Available looks:")
        for name in LOOKS:
            print(f"  {name:12} {LOOK_BLURB[name]}")
        return
    if not have("ffmpeg") or not have("ffprobe"):
        die("ffmpeg and ffprobe must be installed and on PATH.")
    if not args.src:
        die("--in is required (a video, a photo, or a folder).")
    args.grain = max(0.0, min(1.0, args.grain))
    chain = build_chain(args.look, args.grain, args.vignette)

    if os.path.isdir(args.src):
        items = sorted(f for f in os.listdir(args.src)
                       if os.path.splitext(f)[1].lower() in VIDEO_EXTS | IMAGE_EXTS
                       and not f.startswith("."))
        if not items:
            die(f"no video/image files in {args.src}")
        outdir = os.path.join(args.src, f"graded_{args.look}")
        os.makedirs(outdir, exist_ok=True)
        print(f"[film-look] '{args.look}' -> {len(items)} files in {outdir}")
        for f in items:
            grade_one(os.path.join(args.src, f), os.path.join(outdir, f), chain)
            print(f"  - {f}")
        print(f"[film-look] done -> {outdir}")
        return

    if not os.path.isfile(args.src):
        die(f"not a file or folder: {args.src}")
    if args.out:
        out = args.out
    else:
        stem, ext = os.path.splitext(args.src)
        out = f"{stem}_{args.look}{ext}"
    print(f"[film-look] '{args.look}'"
          + (f" + grain {args.grain}" if args.grain else "")
          + (" + vignette" if args.vignette else "")
          + f" -> {out}")
    grade_one(args.src, out, chain)
    print(f"[film-look] done -> {out}")


if __name__ == "__main__":
    main()
