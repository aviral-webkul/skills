# Usage: python3 frame_shots.py [post-dir] [raw.png=framed.png ...]   (default: current directory)
# Frames the raw shot-*.png captures in <post-dir>/raw/ with window chrome and a shadow on a
# light backdrop, and writes them to <post-dir>/images/. Pass raw=framed pairs, or edit MAP below.
# Requires Pillow: pip install Pillow
from PIL import Image, ImageDraw, ImageFilter
import os
import sys

ARGS = [a for a in sys.argv[1:] if "=" not in a]
PAIRS = [tuple(a.split("=", 1)) for a in sys.argv[1:] if "=" in a]
POST = os.path.abspath(ARGS[0] if ARGS else os.getcwd())
SHOTS = os.path.join(POST, "raw") if os.path.isdir(os.path.join(POST, "raw")) else POST
OUT = os.path.join(POST, "images")
os.makedirs(OUT, exist_ok=True)

# (raw screenshot in raw/, framed output name in images/), EDIT PER POST
MAP = [
    # ("shot-feature-settings.png", "feature-settings-bagisto.png"),
]

# (raw banner file, output name) or None if the post has no separate banner resize
BANNER = None  # e.g. ("shot-banner.png", "feature-guide-banner.png")

MAP = PAIRS or MAP

if not MAP:
    sys.exit("Pass raw.png=framed.png pairs, or fill in MAP, before running.")

CANVAS_W = 1400
PAD_X, PAD_TOP, PAD_BOT = 60, 60, 70
BAR_H = 40

def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *img.size], radius=radius, fill=255)
    out = Image.new("RGBA", img.size)
    out.paste(img, (0, 0), mask)
    return out

for src, dst in MAP:
    p = os.path.join(SHOTS, src)
    if not os.path.exists(p):
        print("MISSING:", src); continue
    shot = Image.open(p).convert("RGB")
    inner_w = CANVAS_W - 2 * PAD_X
    shot = shot.resize((inner_w, int(shot.height * inner_w / shot.width)), Image.LANCZOS)

    win_w, win_h = inner_w, shot.height + BAR_H
    win = Image.new("RGB", (win_w, win_h), (255, 255, 255))
    d = ImageDraw.Draw(win)
    d.rectangle([0, 0, win_w, BAR_H], fill=(238, 239, 242))
    for i, c in enumerate([(248, 113, 113), (251, 191, 36), (52, 211, 153)]):
        d.ellipse([16 + i * 24, BAR_H // 2 - 6, 28 + i * 24, BAR_H // 2 + 6], fill=c)
    win.paste(shot, (0, BAR_H))
    win = rounded(win, 12)

    H = win_h + PAD_TOP + PAD_BOT
    canvas = Image.new("RGBA", (CANVAS_W, H), (246, 247, 249, 255))
    shadow = Image.new("RGBA", (CANVAS_W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([PAD_X - 4, PAD_TOP + 10, PAD_X + win_w + 4, PAD_TOP + win_h + 18], radius=14, fill=(15, 23, 42, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.paste(win, (PAD_X, PAD_TOP), win)
    canvas.convert("RGB").save(os.path.join(OUT, dst), optimize=True)
    print("framed:", dst)

if BANNER:
    src, dst = BANNER
    banner = Image.open(os.path.join(SHOTS, src)).convert("RGB")
    banner = banner.resize((1600, int(banner.height * 1600 / banner.width)), Image.LANCZOS)
    banner.save(os.path.join(OUT, dst), optimize=True)
    print("banner saved:", dst)
