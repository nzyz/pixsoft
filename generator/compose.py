"""Compose a full A2 icon as an SVG document: background, highlight, symbol."""

from .style import (HIGHLIGHT_OPACITY, INSET, STROKE_WIDTH, SYMBOL_SCALE, gradient_colors,
                    squircle_path)


def _layers(hue: int, sat: int) -> str:
    top, bottom = gradient_colors(hue, sat)
    shape = squircle_path()
    return f"""<defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0.35" y2="1">
      <stop offset="0" stop-color="{top}"/>
      <stop offset="1" stop-color="{bottom}"/>
    </linearGradient>
    <linearGradient id="hl" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="{HIGHLIGHT_OPACITY}"/>
      <stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="{shape}" fill="url(#bg)"/>
  <path d="{shape}" fill="url(#hl)"/>"""


def _document(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">\n  {body}\n</svg>\n'


def compose_icon_svg(hue: int, sat: int, symbol_markup: str) -> str:
    symbol = (f'<g transform="translate({INSET} {INSET}) scale({SYMBOL_SCALE})" fill="none" '
              f'stroke="#FFFFFF" stroke-width="{STROKE_WIDTH}" stroke-linecap="round" '
              f'stroke-linejoin="round">{symbol_markup}</g>')
    return _document(_layers(hue, sat) + "\n  " + symbol)


def compose_plain_svg(hue: int, sat: int) -> str:
    return _document(_layers(hue, sat))
