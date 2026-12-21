"""The "pixsoft" wordmark for the README header: one pack color per letter.

Each glyph of Fredoka Bold is outlined into an SVG path (no live text, so GitHub
shows it the same everywhere) and filled like an icon background: the pack's
gradient for that color family, plus the soft white highlight across the top.
"""

import io
from pathlib import Path

import cairosvg
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from PIL import Image

from .catalog import CatalogError, load_catalog
from .compose import compose_icon_svg
from .style import HIGHLIGHT_OPACITY, gradient_colors
from .symbols import SymbolError, load_symbol

# Letter, hue, saturation: the pack's seven color families (icons/icons.toml).
LETTERS = (("p", 2, 90), ("i", 30, 100), ("x", 46, 100), ("s", 150, 70),
           ("o", 210, 80), ("f", 262, 80), ("t", 335, 80))
FONT = Path("docs/brand/fonts/Fredoka-Bold-latin.woff")
SVG_OUT = Path("docs/brand/pixsoft-wordmark.svg")
PNG_OUT = Path("docs/brand/pixsoft-wordmark.png")
PNG_WIDTH = 1200
# The row of icons under the header: one app per letter, in that letter's color.
SHOWCASE = ("calendar", "photos", "keep", "phone", "messages", "gemini", "instagram")
SHOWCASE_OUT = Path("docs/brand/pixsoft-showcase.png")
SHOWCASE_ICON = 128     # px in the 1200 px row (64 px on the README at width 600)
SHOWCASE_MARGIN = 14    # px at each end: the header's padding at 1200 px wide
PAD = 40        # font units around the word
TRACKING = 12   # extra font units between letters


class WordmarkError(RuntimeError):
    pass


def load_glyphs(font_path: Path):
    """The font's glyph set and character map; raises WordmarkError when the font is missing."""
    if not font_path.is_file():
        raise WordmarkError(f"missing font {font_path} (Fredoka Bold, see docs/brand/fonts/OFL.txt)")
    font = TTFont(font_path)
    return font.getGlyphSet(), font.getBestCmap()


def wordmark_svg(font_path: Path) -> str:
    glyphs, cmap = load_glyphs(font_path)

    bounds = BoundsPen(glyphs)
    for char, _, _ in LETTERS:
        glyphs[cmap[ord(char)]].draw(bounds)
    _, y_min, _, y_max = bounds.bounds
    baseline = PAD + y_max

    defs, body, x = [], [], PAD
    for i, (char, hue, sat) in enumerate(LETTERS):
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        top, bottom = gradient_colors(hue, sat)
        defs.append(f'<linearGradient id="fill-{char}" x1="0" y1="1" x2="0.35" y2="0">'
                    f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/>'
                    f'</linearGradient>')
        body.append(f'<g transform="translate({x:g} {baseline:g}) scale(1 -1)">'
                    f'<path class="letter" d="{pen.getCommands()}" fill="url(#fill-{char})"/>'
                    f'<path class="shine" d="{pen.getCommands()}" fill="url(#shine)"/></g>')
        x += glyph.width + TRACKING
    width, height = x - TRACKING + PAD, baseline - y_min + PAD

    # The glyphs are drawn y-up and flipped, so gradient y=1 is the letter's top.
    shine = (f'<linearGradient id="shine" x1="0" y1="1" x2="0" y2="0">'
             f'<stop offset="0" stop-color="#FFFFFF" stop-opacity="{HIGHLIGHT_OPACITY}"/>'
             f'<stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
            f'width="{width:g}" height="{height:g}" role="img" aria-label="pixsoft">\n'
            f'  <title>pixsoft</title>\n  <defs>{shine}{"".join(defs)}</defs>\n  '
            + "\n  ".join(body) + "\n</svg>\n")


def showcase_image(root: Path) -> Image.Image:
    """The SHOWCASE apps as one evenly spaced row, as wide as the header PNG (nothing written)."""
    try:
        return _showcase_image(root)
    except (CatalogError, SymbolError, OSError) as err:
        raise WordmarkError(f"icon row: {err}") from err


def _showcase_image(root: Path) -> Image.Image:
    catalog = {e.drawable: e for e in load_catalog(root / "icons/icons.toml")}
    row = Image.new("RGBA", (PNG_WIDTH, SHOWCASE_ICON), (0, 0, 0, 0))
    gap = (PNG_WIDTH - 2 * SHOWCASE_MARGIN - len(SHOWCASE) * SHOWCASE_ICON) / (len(SHOWCASE) - 1)
    for i, app in enumerate(SHOWCASE):
        if app not in catalog:
            raise WordmarkError(f"showcase app {app!r} is not in icons/icons.toml")
        manual = root / "icons/manual" / f"{app}.png"
        if manual.is_file():
            icon = Image.open(manual).convert("RGBA").resize((SHOWCASE_ICON, SHOWCASE_ICON), Image.LANCZOS)
        else:
            entry = catalog[app]
            svg = compose_icon_svg(entry.hue, entry.sat, load_symbol(root / "icons/symbols" / f"{app}.svg"))
            png = cairosvg.svg2png(bytestring=svg.encode(), output_width=SHOWCASE_ICON,
                                   output_height=SHOWCASE_ICON)
            icon = Image.open(io.BytesIO(png)).convert("RGBA")
        row.alpha_composite(icon, (round(SHOWCASE_MARGIN + i * (SHOWCASE_ICON + gap)), 0))
    return row


def write_showcase(root: Path) -> Path:
    return _save_showcase(root, showcase_image(root))


def _save_showcase(root: Path, row: Image.Image) -> Path:
    out = root / SHOWCASE_OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    row.save(out)
    return out


def write_wordmark(root: Path) -> list[Path]:
    """Write the header SVG and PNG and the icon row; checks every input before writing any file."""
    svg = wordmark_svg(root / FONT)
    row = showcase_image(root)
    svg_path, png_path = root / SVG_OUT, root / PNG_OUT
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(png_path), output_width=PNG_WIDTH)
    return [svg_path, png_path, _save_showcase(root, row)]
