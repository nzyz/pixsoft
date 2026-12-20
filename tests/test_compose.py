from PIL import Image

from generator.compose import compose_icon_svg, compose_plain_svg
from generator.render import render_png
from generator.style import squircle_path

RING = '<circle cx="12" cy="12" r="9"/>'


def test_compose_contains_layers():
    svg = compose_icon_svg(142, 70, RING)
    order = [squircle_path(), "#7CC5A1", "#479F5B", 'stop-opacity="0.22"',
             'translate(23 23) scale(2.25)', RING]
    positions = [svg.index(token) for token in order[3:]]
    for token in order:
        assert token in svg
    assert positions == sorted(positions)
    assert 'stroke="#FFFFFF"' in svg and 'stroke-width="2"' in svg
    assert 'stroke-linecap="round"' in svg and 'stroke-linejoin="round"' in svg


def test_render_size_and_transparent_corner(tmp_path):
    out = tmp_path / "a.png"
    render_png(compose_icon_svg(142, 70, RING), out)
    img = Image.open(out)
    assert img.size == (192, 192)
    assert img.mode == "RGBA"
    assert img.getpixel((0, 0))[3] == 0


def test_render_symbol_is_white(tmp_path):
    out = tmp_path / "a.png"
    render_png(compose_icon_svg(142, 70, RING), out)
    r, g, b, a = Image.open(out).getpixel((96, 57))
    assert min(r, g, b) >= 235 and a == 255


def test_render_background_matches_gradient(tmp_path):
    out = tmp_path / "b.png"
    render_png(compose_plain_svg(142, 70), out)
    px = Image.open(out).getpixel((96, 96))
    top, bottom = (0x7C, 0xC5, 0xA1), (0x47, 0x9F, 0x5B)
    for i in range(3):
        assert abs(px[i] - (top[i] + bottom[i]) / 2) <= 12


def test_render_other_size(tmp_path):
    out = tmp_path / "c.png"
    render_png(compose_plain_svg(225, 8), out, size=48)
    assert Image.open(out).size == (48, 48)
