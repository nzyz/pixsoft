"""Render a composed SVG to a square PNG."""

from pathlib import Path

import cairosvg


def render_png(svg: str, out: Path, size: int = 192) -> None:
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out), output_width=size,
                     output_height=size)
