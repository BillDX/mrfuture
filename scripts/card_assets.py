#!/usr/bin/env python3
"""Make the inputs for link-preview cards (assets/cards/).

Hugo draws a 1200x630 preview card for every page at build time
(layouts/_partials/preview-card.html): the picture LinkedIn, Slack, iMessage
and others show when someone shares a link. Hugo can draw text with TrueType
fonts and paste PNG images, but it can't read WOFF2 fonts or draw SVG, so this
script prepares those inputs from the site's own files:

  assets/cards/fonts/*.ttf   TrueType copies of three of the site's WOFF2 fonts
  assets/cards/card.json     the palette (from tokens.css) and each font's
                             letter widths, which the template uses to wrap
                             and size headlines
  assets/cards/base.png      the card artwork, rendered from base.svg
  assets/cards/icons/*.png   the spot-art icons, rendered from static/icons/

Run it again after changing the fonts, the icons, the design tokens or
base.svg (the build itself never runs it):

    /usr/bin/python3 scripts/card_assets.py

Needs fontTools and brotli (pip install fonttools brotli) and Google Chrome.
"""
import json
import pathlib
import re
import shutil
import struct
import subprocess
import tempfile

from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_SRC = ROOT / "static" / "fonts"
ICON_SRC = ROOT / "static" / "icons"
TOKENS_CSS = ROOT / "assets" / "css" / "tokens.css"
OUT = ROOT / "assets" / "cards"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CARD_W, CARD_H = 1200, 630
ICON_PX = 128  # icons are drawn on a 64px grid, so 2x keeps the keylines crisp

# Role -> (WOFF2 file in static/fonts, TTF name in assets/cards/fonts, licence file)
FONTS = {
    "display": ("big-shoulders-display-latin-800-normal", "big-shoulders-display-800",
                "LICENSE-big-shoulders-display.txt"),
    "mono": ("courier-prime-latin-700-normal", "courier-prime-700",
             "LICENSE-courier-prime.txt"),
    "deck": ("old-standard-tt-latin-400-italic", "old-standard-tt-400-italic",
             "LICENSE-old-standard-tt.txt"),
}


def convert_fonts():
    """WOFF2 -> TTF (same glyphs, just unpacked), plus the metrics the template needs."""
    out_dir = OUT / "fonts"
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {}
    for role, (src, name, licence) in FONTS.items():
        font = TTFont(FONT_SRC / f"{src}.woff2")
        font.flavor = None
        ttf = out_dir / f"{name}.ttf"
        font.save(ttf)
        shutil.copyfile(FONT_SRC / licence, out_dir / licence)

        upm = font["head"].unitsPerEm
        cmap = font.getBestCmap()
        hmtx = font["hmtx"]
        widths = {}
        for code, glyph in sorted(cmap.items()):
            ch = chr(code)
            if ch.isprintable() or ch == " ":
                widths[ch] = round(hmtx[glyph][0] / upm, 4)
        caps = [widths[c] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
        meta[role] = {
            "file": f"cards/fonts/{name}.ttf",
            "ascent": round(font["hhea"].ascent / upm, 4),
            "cap": round(font["OS/2"].sCapHeight / upm, 4),
            "fallback": round(sum(caps) / len(caps), 4),
            "widths": widths,
        }
        print(f"  {ttf.relative_to(ROOT)}  {len(widths)} characters")
    return meta


def palette():
    """Colour tokens from tokens.css, so the cards use the same inks as the site."""
    css = TOKENS_CSS.read_text()
    block = css.split("}", 1)[0]  # the first block is :root, the default theme
    return dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;", block))


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError(f"{path} is not a PNG")
    return struct.unpack(">II", head[16:24])


def shoot(html, png, width, height, profile):
    """Render an HTML page to a PNG with headless Chrome, transparent where the page is."""
    page = pathlib.Path(profile) / "page.html"
    page.write_text(html)
    subprocess.run(
        [CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
         "--force-device-scale-factor=1", f"--window-size={width},{height}",
         "--default-background-color=00000000", f"--user-data-dir={profile}/chrome",
         f"--screenshot={png}", page.as_uri()],
        check=True, capture_output=True, timeout=120,
    )
    if png_size(png) != (width, height):
        raise RuntimeError(f"{png} came out {png_size(png)}, expected {(width, height)}")


def page(css, body):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}"
            "html,body{margin:0;padding:0;background:transparent}"
            "svg{display:block}</style></head><body>" + body + "</body></html>")


def render_art(profile):
    tokens = TOKENS_CSS.read_text()
    svg = (OUT / "base.svg").read_text()
    shoot(page(tokens, svg), OUT / "base.png", CARD_W, CARD_H, profile)
    print("  assets/cards/base.png")

    icons = OUT / "icons"
    icons.mkdir(exist_ok=True)
    for old in icons.glob("*.png"):
        old.unlink()
    sizing = f"svg{{width:{ICON_PX}px;height:{ICON_PX}px}}"
    names = sorted(p.stem for p in ICON_SRC.glob("*.svg"))
    for name in names:
        icon = (ICON_SRC / f"{name}.svg").read_text()
        shoot(page(tokens + sizing, icon), icons / f"{name}.png", ICON_PX, ICON_PX, profile)
    print(f"  assets/cards/icons/  {len(names)} icons at {ICON_PX}px")


def main():
    print("Fonts:")
    fonts = convert_fonts()
    print("Artwork (headless Chrome):")
    with tempfile.TemporaryDirectory() as profile:
        render_art(profile)
    card = {
        "about": "Generated by scripts/card_assets.py. Do not edit by hand.",
        "size": [CARD_W, CARD_H],
        "iconSize": ICON_PX,
        "palette": palette(),
        "fonts": fonts,
    }
    (OUT / "card.json").write_text(json.dumps(card, ensure_ascii=False, indent=1) + "\n")
    print("  assets/cards/card.json")


if __name__ == "__main__":
    main()
