from pathlib import Path

import pytest

from generator.symbols import SymbolError, load_symbol

FIX = Path(__file__).parent / "fixtures"
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>'


def write(tmp_path, body, vb="0 0 24 24", name="s.svg"):
    p = tmp_path / name
    p.write_text(SVG.format(vb=vb, body=body))
    return p


def assert_clean(markup):
    assert "<path" in markup
    for bad in ("style=", "stroke=", "fill=", "class=", "sodipodi", "inkscape", "<title", "<metadata", "<defs", "xmlns"):
        assert bad not in markup, bad


def test_inkscape_export_normalized():
    assert_clean(load_symbol(FIX / "inkscape_plain.svg"))


def test_figma_export_normalized():
    assert_clean(load_symbol(FIX / "figma_copy.svg"))


def test_rejects_leftover_guides_layer():
    with pytest.raises(SymbolError, match=r"with_guides\.svg.*guides|guides.*with_guides\.svg"):
        load_symbol(FIX / "with_guides.svg")


def test_rejects_wrong_viewbox(tmp_path):
    with pytest.raises(SymbolError, match="viewBox"):
        load_symbol(write(tmp_path, '<path d="M0 0h10"/>', vb="0 0 100 100"))


def test_accepts_viewbox_with_commas(tmp_path):
    assert "<path" in load_symbol(write(tmp_path, '<path d="M0 0h10"/>', vb="0,0,24,24"))


def test_rejects_text(tmp_path):
    with pytest.raises(SymbolError, match="text"):
        load_symbol(write(tmp_path, '<text x="1" y="1">20</text>'))


def test_keeps_dasharray_and_transform(tmp_path):
    out = load_symbol(write(tmp_path, '<g transform="rotate(45 12 12)"><circle cx="12" cy="12" r="9" stroke-dasharray="2 2" fill="#000"/></g>'))
    assert 'transform="rotate(45 12 12)"' in out
    assert 'stroke-dasharray="2 2"' in out
    assert "fill=" not in out


def test_not_svg_fails_with_name(tmp_path):
    p = tmp_path / "broken.svg"
    p.write_text("not xml")
    with pytest.raises(SymbolError, match="broken.svg"):
        load_symbol(p)


def test_garbage_viewbox_is_symbol_error(tmp_path):
    with pytest.raises(SymbolError, match="viewBox"):
        load_symbol(write(tmp_path, '<path d="M0 0h10"/>', vb="auto"))
