import re
import shutil
from pathlib import Path

import pytest
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from PIL import Image

from generator.style import gradient_colors
from generator.catalog import load_catalog
from generator.wordmark import (FONT, LETTERS, SHOWCASE, WordmarkError, wordmark_svg, write_showcase,
                                write_wordmark)

ROOT = Path(__file__).resolve().parent.parent
FONT_PATH = ROOT / FONT


def _viewbox(svg: str) -> tuple[float, float, float, float]:
    return tuple(float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())


def test_letters_spell_pixsoft():
    assert LETTERS == (("p", 2, 90), ("i", 30, 100), ("x", 46, 100), ("s", 150, 70),
                       ("o", 210, 80), ("f", 262, 80), ("t", 335, 80))


def test_no_text_elements():
    svg = wordmark_svg(FONT_PATH)
    assert "<text" not in svg and "font-family" not in svg and "@font-face" not in svg
    assert len(re.findall(r'<path class="letter"', svg)) == 7


def test_colors_follow_style():
    svg = wordmark_svg(FONT_PATH)
    for _, hue, sat in LETTERS:
        top, bottom = gradient_colors(hue, sat)
        assert top in svg and bottom in svg


def test_each_letter_has_own_gradient():
    svg = wordmark_svg(FONT_PATH)
    fills = re.findall(r'<path class="letter"[^>]*fill="url\(#([^)]+)\)"', svg)
    assert len(fills) == 7 and len(set(fills)) == 7
    for gid in fills:
        assert f'id="{gid}"' in svg


def test_viewbox_fits_glyphs():
    svg = wordmark_svg(FONT_PATH)
    x, y, w, h = _viewbox(svg)
    font = TTFont(FONT_PATH)
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    pen = BoundsPen(glyphs)
    widths = 0
    for c, _, _ in LETTERS:
        glyphs[cmap[ord(c)]].draw(pen)
        widths += glyphs[cmap[ord(c)]].width
    _, y_min, _, y_max = pen.bounds
    assert (x, y) == (0, 0)
    assert w >= widths
    assert h >= y_max - y_min
    # Each letter sits fully inside the canvas: translate(x baseline) with the glyph's bounds.
    for tx, ty in re.findall(r'<g transform="translate\(([\d.]+) ([\d.]+)\) scale\(1 -1\)"', svg):
        assert float(ty) - y_max >= 0 and float(ty) - y_min <= h
        assert float(tx) >= 0


def test_missing_font_errors(tmp_path):
    with pytest.raises(WordmarkError, match="Fredoka-Bold-latin.woff"):
        wordmark_svg(tmp_path / FONT)


def _project(root: Path) -> Path:
    (root / FONT).parent.mkdir(parents=True)
    shutil.copy(FONT_PATH, root / FONT)
    shutil.copytree(ROOT / "icons", root / "icons")
    return root


def test_png_transparent(tmp_path):
    _project(tmp_path)
    svg_path, png_path, _ = write_wordmark(tmp_path)
    assert svg_path == tmp_path / "docs/brand/pixsoft-wordmark.svg" and svg_path.is_file()
    img = Image.open(png_path)
    assert png_path == tmp_path / "docs/brand/pixsoft-wordmark.png"
    assert img.width == 1200 and img.mode == "RGBA"
    assert img.getpixel((0, 0))[3] == 0


def test_cli_wordmark(tmp_path, capsys):
    from generator.__main__ import main
    assert main(["wordmark", "--root", str(tmp_path)]) == 1
    assert "Fredoka-Bold-latin.woff" in capsys.readouterr().err
    _project(tmp_path)
    assert main(["wordmark", "--root", str(tmp_path)]) == 0
    assert (tmp_path / "docs/brand/pixsoft-wordmark.svg").is_file()
    assert (tmp_path / "docs/brand/pixsoft-wordmark.png").is_file()
    assert (tmp_path / "docs/brand/pixsoft-showcase.png").is_file()


def _hue_gap(a: int, b: int) -> int:
    return min(abs(a - b), 360 - abs(a - b))


def test_showcase_follows_letter_colors():
    """One app per letter, each in that letter's color family: no grays, no repeats."""
    assert SHOWCASE == ("calendar", "photos", "keep", "phone", "messages", "gemini", "instagram")
    catalog = {e.drawable: e for e in load_catalog(ROOT / "icons/icons.toml")}
    for app, (_, hue, _) in zip(SHOWCASE, LETTERS, strict=True):
        assert catalog[app].sat >= 50, app
        assert _hue_gap(catalog[app].hue, hue) <= 30, app


def test_showcase_png(tmp_path):
    path = write_showcase(_project(tmp_path))
    assert path == tmp_path / "docs/brand/pixsoft-showcase.png"
    img = Image.open(path)
    assert img.width == 1200 and img.mode == "RGBA"
    assert img.getpixel((0, 0))[3] == 0 and img.getpixel((img.width - 1, img.height - 1))[3] == 0
    middle = [img.getpixel((x, img.height // 2))[3] > 0 for x in range(img.width)]
    runs = sum(1 for i, on in enumerate(middle) if on and (i == 0 or not middle[i - 1]))
    assert runs == 7


def test_showcase_unknown_app_errors(tmp_path, monkeypatch):
    monkeypatch.setattr("generator.wordmark.SHOWCASE", ("phone", "no_such_app"))
    with pytest.raises(WordmarkError, match="no_such_app"):
        write_showcase(_project(tmp_path))


def test_cli_wordmark_bad_row_writes_nothing(tmp_path, capsys):
    from generator.__main__ import main
    _project(tmp_path)
    (tmp_path / "icons/symbols/keep.svg").unlink()
    assert main(["wordmark", "--root", str(tmp_path)]) == 1
    assert "keep" in capsys.readouterr().err
    assert not (tmp_path / "docs/brand/pixsoft-wordmark.svg").exists()
    assert not (tmp_path / "docs/brand/pixsoft-showcase.png").exists()
