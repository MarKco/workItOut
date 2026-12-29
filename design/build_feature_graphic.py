#!/usr/bin/env python3
"""Builds the Play Store feature graphic (1024x500) in Italian and English.

    python3 design/build_feature_graphic.py

Writes, for each language:
  design/feature_graphic_<lang>.svg                    source, text converted to outlines when Inkscape is present
  play-store/feature-graphic/<locale>/feature-graphic.png   1024x500, 24-bit RGB (the Play Console rejects alpha)

The mark comes from build_icon.py, so it follows any change to the icon. Needs rsvg-convert and Pillow;
Inkscape is optional and only used to outline the text, so the SVG renders the same on machines without
the font. Text is set in Inter (installed as "Inter ProPortion"); change FONT_* to use another family.
"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_icon  # noqa: E402

ROOT = build_icon.ROOT
W, H = 1024, 500

BG_FROM, BG_TO = "#FFF8F5", "#FFDCC4"   # background / primaryContainer of the app theme
HOLE = "#FFF8F5"                         # fills the ring so it reads as a clock face
INK = "#321300"                          # onPrimaryContainer
ACCENT = "#FA6101"                       # inner_dark of the mark
SUB = "#9C4A00"                          # primary

FONT_TITLE = "Inter ProPortion Black"
FONT_SUB = "Inter ProPortion SemiBold"

MARK_SCALE = 0.72
MARK_CX, MARK_CY = 215, 250
TEXT_X = 440

LANGS = {
    "it": {
        "locale": "it-IT",
        "lines": ["Timbra ingresso e pause,", "scopri quando puoi uscire."],
    },
    "en": {
        "locale": "en-US",
        "lines": ["Clock in, take your breaks,", "know when you can leave."],
    },
}


def svg(lines):
    tx = MARK_CX - build_icon.C * MARK_SCALE
    ty = MARK_CY - build_icon.C * MARK_SCALE
    sub = "\n".join(
        f'  <text x="{TEXT_X}" y="{292 + i * 44}" font-family="{FONT_SUB}, sans-serif" font-size="32" '
        f'fill="{SUB}">{line}</text>'
        for i, line in enumerate(lines)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_FROM}"/>
      <stop offset="1" stop-color="{BG_TO}"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <g transform="translate({tx:.2f} {ty:.2f}) scale({MARK_SCALE})">
    <circle cx="{build_icon.C}" cy="{build_icon.C}" r="{build_icon.R_HOLE + 1}" fill="{HOLE}"/>
{build_icon.mark_svg_body("    ")}
  </g>
  <text x="{TEXT_X}" y="214" font-family="{FONT_TITLE}, sans-serif" font-size="92" fill="{INK}">Work<tspan fill="{ACCENT}">It</tspan>Out</text>
{sub}
</svg>
"""


def outline_text(path):
    inkscape = shutil.which("inkscape")
    if not inkscape:
        print("inkscape not found: text left as text in", path.name)
        return
    subprocess.run(
        [inkscape, str(path), "--export-text-to-path", "--export-plain-svg", "--export-filename", str(path)],
        check=True, capture_output=True,
    )


def main():
    from PIL import Image  # the Play Console wants 24-bit, no alpha

    for lang, cfg in LANGS.items():
        src = ROOT / f"design/feature_graphic_{lang}.svg"
        src.write_text(svg(cfg["lines"]))
        out_dir = ROOT / "play-store/feature-graphic" / cfg["locale"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / "feature-graphic.png"
        # render from the text version (fonts are installed here), then outline the shipped SVG
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(src), "-o", str(out)], check=True)
        Image.open(out).convert("RGB").save(out)
        outline_text(src)
        print("wrote", src.relative_to(ROOT), "and", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
