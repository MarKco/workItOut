#!/usr/bin/env python3
"""Builds the Play Store promo slides (1080x2160) in Italian and English.

    python3 design/build_promo.py

Writes, for each locale (it-IT, en-US), into play-store/promo/<locale>/:
  <name>.svg   source; the screenshot is linked, not embedded (../../screenshots/<locale>/phone/...)
  <name>.png   1080x2160, rendered with rsvg-convert

Slides: 00-cover (icon + wordmark + claim), then one per screenshot with a headline and a subtitle.
Needs rsvg-convert, Pillow and the fonts "Inter ProPortion Black" / "Inter ProPortion SemiBold"
(static TTFs in ~/Library/Fonts, used here to measure the text so the headline never leaves the canvas).
The mark comes from build_icon.py. Edit SLIDES / CLAIM below to change copy or colours.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_icon  # noqa: E402

ROOT = build_icon.ROOT
W, H = 1080, 2160
MARGIN = 72
MAX_TEXT = W - 2 * MARGIN

FONT_TITLE = "Inter ProPortion Black"
FONT_SUB = "Inter ProPortion SemiBold"
FILE_TITLE = Path.home() / "Library/Fonts/Inter-Black-static.ttf"
FILE_SUB = Path.home() / "Library/Fonts/Inter-SemiBold-static.ttf"

FRAME = "#1D1410"
INK = "#321300"

# name, screenshot, gradient (3 stops), title colour, subtitle colour, glow, shadow tint, dark
SLIDES = [
    ("01-home", "01-home.png", ("#FFF1D1", "#FEC254", "#FDA506"), INK, "#7A3A00", "#FFFFFF", "#B35F00"),
    ("02-notification", "08-notification.png", ("#FFE3D2", "#FD9A55", "#FA6101"), INK, "#6E2A00", "#FFFFFF", "#9C3A00"),
    ("03-history", "02-history.png", ("#FFF3E0", "#FFD79A", "#F2A94E"), INK, "#6B4300", "#FFFFFF", "#A86A12"),
    ("04-edit-day", "03-edit-day.png", ("#FFE9DC", "#FFC2A0", "#F08B5C"), INK, "#7A2F10", "#FFFFFF", "#A8461A"),
    ("05-statistics", "04-statistics.png", ("#FFF6D6", "#FFDC73", "#F0B323"), INK, "#6B4B00", "#FFFFFF", "#A87A00"),
    ("06-dark", "07-home-dark.png", ("#4A2A14", "#2C1A10", "#1A120D"), "#FFE9DA", "#FFB783", "#FD831E", "#000000"),
]

TEXT = {
    "it-IT": {
        "claim": "Sai sempre quando puoi uscire.",
        "01-home": ("A che ora si esce?", "Ingresso, pause e uscita stimata."),
        "02-notification": ("Ti avvisa lei.", "Una notifica all'ora di uscita."),
        "03-history": ("Ogni giornata, al suo posto.", "Storico con pause e straordinari."),
        "04-edit-day": ("Dimenticato di timbrare?", "Correggi orari e pause in un tocco."),
        "05-statistics": ("Quante ore hai fatto?", "Settimana, mese, totale e saldo."),
        "06-dark": ("Comoda anche di sera.", "Tema chiaro, scuro o dinamico."),
    },
    "en-US": {
        "claim": "Always know when you can leave.",
        "01-home": ("When can you leave?", "Entry, breaks and estimated exit."),
        "02-notification": ("It tells you itself.", "A notification at your exit time."),
        "03-history": ("Every day on record.", "History with breaks and overtime."),
        "04-edit-day": ("Forgot to clock in?", "Fix times and breaks in a tap."),
        "05-statistics": ("How many hours so far?", "Week, month, total and balance."),
        "06-dark": ("Easy on the eyes.", "Light, dark or dynamic theme."),
    },
}


def fit(text, font_file, size, min_size):
    """Largest font size <= size at which the text fits the canvas width."""
    from PIL import ImageFont
    while size > min_size:
        if ImageFont.truetype(str(font_file), size).getlength(text) <= MAX_TEXT:
            return size
        size -= 1
    return min_size


def slide_svg(locale, shot, grad, title_c, sub_c, glow, tint, title, subtitle):
    ts = fit(title, FILE_TITLE, 84, 60)
    ss = fit(subtitle, FILE_SUB, 42, 32)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{grad[0]}" />
      <stop offset="0.55" stop-color="{grad[1]}" />
      <stop offset="1" stop-color="{grad[2]}" />
    </linearGradient>
    <filter id="shadow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="26" />
    </filter>
    <clipPath id="screen">
      <rect x="147" y="476" width="786" height="1604" rx="48" />
    </clipPath>
  </defs>

  <rect width="{W}" height="{H}" fill="url(#bg)" />
  <circle cx="930" cy="120" r="260" fill="{glow}" opacity="0.22" />
  <circle cx="80" cy="2020" r="340" fill="{tint}" opacity="0.16" />

  <text id="h" x="{MARGIN}" y="266" font-family="{FONT_TITLE}" font-weight="900" font-size="{ts}" fill="{title_c}">{title}</text>
  <text x="{MARGIN}" y="342" font-family="{FONT_SUB}" font-weight="600" font-size="{ss}" fill="{sub_c}">{subtitle}</text>

  <ellipse cx="540" cy="2130" rx="360" ry="40" fill="#000000" opacity="0.28" filter="url(#shadow)" />
  <rect x="131" y="460" width="818" height="1636" rx="64" fill="{FRAME}" />
  <image xlink:href="../../screenshots/{locale}/phone/{shot}" x="147" y="476" width="786" height="1604"
    preserveAspectRatio="xMidYMid slice" clip-path="url(#screen)" />
</svg>
"""


def cover_svg(claim):
    scale = 1.5
    tx = W / 2 - build_icon.C * scale
    ty = 700 - build_icon.C * scale
    cs = fit(claim, FILE_SUB, 46, 34)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FFF8F5" />
      <stop offset="0.55" stop-color="#FFDCC4" />
      <stop offset="1" stop-color="#FEC254" />
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#bg)" />
  <circle cx="930" cy="120" r="260" fill="#FFFFFF" opacity="0.30" />
  <circle cx="80" cy="2020" r="340" fill="#FA6101" opacity="0.14" />
  <g transform="translate({tx:.2f} {ty:.2f}) scale({scale})">
    <circle cx="{build_icon.C}" cy="{build_icon.C}" r="{build_icon.R_HOLE + 1}" fill="#FFF8F5" />
{build_icon.mark_svg_body("    ")}
  </g>
  <text x="{W // 2}" y="1360" text-anchor="middle" font-family="{FONT_TITLE}" font-weight="900" font-size="132" fill="{INK}">Work<tspan fill="#FA6101">It</tspan>Out</text>
  <text x="{W // 2}" y="1460" text-anchor="middle" font-family="{FONT_SUB}" font-weight="600" font-size="{cs}" fill="#7A3A00">{claim}</text>
</svg>
"""


def render(svg_path):
    """rsvg-convert 2.63 embeds a fully transparent image for device-captured PNGs, with no error.
    Work around it by rendering a throwaway SVG that points at a metadata-free copy of the screenshot."""
    from PIL import Image
    png = svg_path.with_suffix(".png")
    with tempfile.TemporaryDirectory() as tmp:
        text = svg_path.read_text()

        def strip(m):
            src = (svg_path.parent / m.group(1)).resolve()
            dst = Path(tmp) / f"{src.parent.parent.name}-{src.name}"
            Image.open(src).convert("RGB").save(dst)
            return f'xlink:href="{dst}"'

        tmp_svg = Path(tmp) / "slide.svg"
        tmp_svg.write_text(re.sub(r'xlink:href="([^"]+)"', strip, text))
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(tmp_svg), "-o", str(png)], check=True)
    Image.open(png).convert("RGB").save(png)


def main():
    for locale, text in TEXT.items():
        out = ROOT / "play-store/promo" / locale
        out.mkdir(parents=True, exist_ok=True)
        jobs = [("00-cover", cover_svg(text["claim"]))]
        for name, shot, grad, tc, sc, glow, tint in SLIDES:
            title, subtitle = text[name]
            jobs.append((name, slide_svg(locale, shot, grad, tc, sc, glow, tint, title, subtitle)))
        for name, svg in jobs:
            path = out / f"{name}.svg"
            path.write_text(svg)
            render(path)
            print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
