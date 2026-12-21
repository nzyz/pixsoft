"""Pixsoft's own app icon: a white lowercase "p" on soft clouds of the header's colors."""

from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen

from .style import HIGHLIGHT_OPACITY, gradient_colors, squircle_path
from .wordmark import LETTERS, load_glyphs

# One soft cloud per letter color: center (x, y) on the 100 x 100 tile, red at the
# top left turning clockwise to pink, purple in the middle.
CLOUDS = ((12, 14), (55, 2), (98, 26), (92, 82), (48, 100), (4, 70), (50, 48))
CLOUD_RADIUS = 48
P_HEIGHT = 58          # the "p" is 58 % of the tile height
SHADOW = (0, 1.2, 0.22)  # dx, dy, opacity of the soft shadow under the "p"


def _average(hexes: list[str]) -> str:
    rgb = [[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in hexes]
    return "#{:02X}{:02X}{:02X}".format(*(round(sum(c) / len(c)) for c in zip(*rgb)))


def app_icon_svg(font_path: Path) -> str:
    glyphs, cmap = load_glyphs(font_path)
    glyph = glyphs[cmap[ord("p")]]
    pen, bounds = SVGPathPen(glyphs), BoundsPen(glyphs)
    glyph.draw(pen)
    glyph.draw(bounds)
    x0, y0, x1, y1 = bounds.bounds
    scale = P_HEIGHT / (y1 - y0)
    tx, ty = 50 - (x0 + x1) / 2 * scale, 50 + (y0 + y1) / 2 * scale
    p_path = pen.getCommands()

    tops = [gradient_colors(hue, sat)[0] for _, hue, sat in LETTERS]
    shape = squircle_path()
    clouds_defs = "".join(
        f'<radialGradient id="cloud{i}"><stop offset="0" stop-color="{c}"/>'
        f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for i, c in enumerate(tops))
    clouds = "".join(f'<circle cx="{x}" cy="{y}" r="{CLOUD_RADIUS}" fill="url(#cloud{i})"/>'
                     for i, (x, y) in enumerate(CLOUDS))
    dx, dy, opacity = SHADOW

    def p(x: float, y: float, fill: str, extra: str = "") -> str:
        return (f'<g transform="translate({x:.3f} {y:.3f}) scale({scale:.5f} {-scale:.5f})">'
                f'<path d="{p_path}" fill="{fill}"{extra}/></g>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <defs>
    <clipPath id="tile"><path d="{shape}"/></clipPath>
    <linearGradient id="hl" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="{HIGHLIGHT_OPACITY}"/>
      <stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    {clouds_defs}
  </defs>
  <g clip-path="url(#tile)"><rect width="100" height="100" fill="{_average(tops)}"/>{clouds}</g>
  <path d="{shape}" fill="url(#hl)"/>
  {p(tx + dx, ty + dy, "#000000", f' fill-opacity="{opacity}"')}
  {p(tx, ty, "#FFFFFF")}
</svg>
"""
