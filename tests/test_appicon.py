import io
from pathlib import Path

import cairosvg
from PIL import Image

from generator.appicon import app_icon_svg
from generator.style import gradient_colors
from generator.wordmark import FONT, LETTERS

FONT_PATH = Path(__file__).resolve().parent.parent / FONT


def _render(px: int) -> Image.Image:
    png = cairosvg.svg2png(bytestring=app_icon_svg(FONT_PATH).encode(), output_width=px, output_height=px)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def test_app_icon_no_text():
    svg = app_icon_svg(FONT_PATH)
    assert "<text" not in svg and "font-family" not in svg


def test_app_icon_cloud_colors():
    svg = app_icon_svg(FONT_PATH)
    for _, hue, sat in LETTERS:
        assert gradient_colors(hue, sat)[0] in svg


def test_app_icon_has_white_p():
    img = _render(192)
    white = [(x, y) for y in range(192) for x in range(192)
             if all(c >= 245 for c in img.getpixel((x, y))[:3]) and img.getpixel((x, y))[3] == 255]
    assert len(white) >= 0.08 * 192 * 192
    cx = sum(x for x, _ in white) / len(white)
    cy = sum(y for _, y in white) / len(white)
    assert abs(cx - 96) <= 10 and abs(cy - 96) <= 10


def test_app_icon_transparent_corners():
    img = _render(48)
    for corner in ((0, 0), (47, 0), (0, 47), (47, 47)):
        assert img.getpixel(corner)[3] == 0
    assert img.getpixel((24, 4))[3] == 255
