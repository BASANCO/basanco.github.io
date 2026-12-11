"""Draws the Basan Co mark (logo.svg + PNG/ICO sizes + social preview). Run: python3 make_logo.py
Mark: amber gradient tile, a white geometric "B" drawn from strokes (no font), and a dark dot = the "Co." period."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)
TOP, BOT = (245, 158, 11), (180, 83, 9)      # amber-500 -> amber-700
INK, BG = (255, 255, 255), (11, 12, 16)
# geometry in a 100x100 box
STEM_X, Y0, YM, Y1, W = 33, 24, 49, 76, 10.5
UP_R, LO_R = (YM - Y0) / 2, (Y1 - YM) / 2
UP_X, LO_X = 52, 55                          # where the bowls start curving
DOT = (77, 71, 5.2)

SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="Basan Co">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f59e0b"/><stop offset="1" stop-color="#b45309"/></linearGradient></defs>
  <rect width="100" height="100" rx="22" fill="url(#g)"/>
  <path d="M{STEM_X} {Y0} V{Y1} M{STEM_X} {Y0} H{UP_X} A{UP_R} {UP_R} 0 0 1 {UP_X} {YM} H{STEM_X} M{STEM_X} {YM} H{LO_X} A{LO_R} {LO_R} 0 0 1 {LO_X} {Y1} H{STEM_X}"
        fill="none" stroke="#fff" stroke-width="{W}" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{DOT[0]}" cy="{DOT[1]}" r="{DOT[2]}" fill="#0b0c10"/>
</svg>
"""


def tile(size, rounded=True):
    s = size * 4                              # supersample, then shrink for smooth edges
    k = s / 100
    grad = Image.new("RGB", (s, s))
    gd = ImageDraw.Draw(grad)
    for i in range(2 * s):                    # diagonal gradient
        t = i / (2 * s)
        c = tuple(int(TOP[j] + (BOT[j] - TOP[j]) * t) for j in range(3))
        gd.line([(i, 0), (0, i)], fill=c, width=2)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=int(22 * k) if rounded else 0, fill=255)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    w = int(W * k)

    def cap(x, y): d.ellipse([x * k - w / 2, y * k - w / 2, x * k + w / 2, y * k + w / 2], fill=INK)

    def seg(x0, y0, x1, y1):
        d.line([(x0 * k, y0 * k), (x1 * k, y1 * k)], fill=INK, width=w); cap(x0, y0); cap(x1, y1)

    seg(STEM_X, Y0, STEM_X, Y1)
    seg(STEM_X, Y0, UP_X, Y0); seg(STEM_X, YM, LO_X, YM); seg(STEM_X, YM, UP_X, YM); seg(STEM_X, Y1, LO_X, Y1)
    for cx, r, ytop in ((UP_X, UP_R, Y0), (LO_X, LO_R, YM)):
        box = [(cx - r) * k - w / 2, ytop * k - w / 2, (cx + r) * k + w / 2, (ytop + 2 * r) * k + w / 2]
        d.arc(box, start=-90, end=90, fill=INK, width=w)
    x, y, r = DOT
    d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=BG)
    return img.resize((size, size), Image.LANCZOS)


def font(px, weight="Bold"):
    f = ImageFont.truetype("/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf", px)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def social():
    img = Image.new("RGB", (1200, 630), BG)
    d = ImageDraw.Draw(img)
    for i in range(630):                      # faint warm glow on the left
        a = max(0, 1 - i / 630) * 0.10
        d.line([(0, i), (1200, i)], fill=tuple(int(BG[j] + (TOP[j] - BG[j]) * a) for j in range(3)))
    t = tile(220)
    img.paste(t, (110, 205), t)
    d.text((375, 228), "Basan Co", font=font(108), fill=(243, 244, 246))
    d.text((380, 355), "Independent media and publishing", font=font(40, "Regular"), fill=(156, 163, 175))
    d.text((380, 420), "ShadowMindex · QuietEscapeCanopy · FixWisely · Smart Shelf Picks", font=font(26, "Regular"), fill=(252, 211, 77))
    img.save(OUT / "og-image.png", optimize=True)


if __name__ == "__main__":
    (OUT / "logo.svg").write_text(SVG)
    tile(1024).save(OUT / "logo-1024.png", optimize=True)          # Meta/TikTok app icon (1024x1024)
    tile(512).save(OUT / "logo-512.png", optimize=True)
    full = tile(180, rounded=False).convert("RGB")                  # iOS rounds corners itself
    full.save(OUT / "apple-touch-icon.png", optimize=True)
    tile(32).save(OUT / "favicon-32.png", optimize=True)
    tile(256).save(Path(__file__).parent / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    social()
    print(sorted(p.name for p in OUT.iterdir()), "favicon.ico")
