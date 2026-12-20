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
    assert "<path" in load_symbol(write(tmp_path, '<path d="M4 12h16"/>', vb="0,0,24,24"))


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


# --- final review fixes -------------------------------------------------------

def test_rejects_scaling_transform(tmp_path):
    p = write(tmp_path, '<g transform="matrix(0.5,0,0,0.5,6,6)"><circle cx="12" cy="12" r="9" style="stroke-width:4"/></g>')
    with pytest.raises(SymbolError, match="transform"):
        load_symbol(p)


@pytest.mark.parametrize("t", ["scale(2)", "skewX(10)", "translate(1 2) scale(0.5)"])
def test_rejects_non_rigid_transforms(tmp_path, t):
    with pytest.raises(SymbolError, match="transform"):
        load_symbol(write(tmp_path, f'<path transform="{t}" d="M4 12h16"/>'))


@pytest.mark.parametrize("t", ["translate(1 2)", "rotate(45 12 12)", "matrix(0,1,-1,0,24,0)", "translate(1,2) rotate(90 12 12)"])
def test_accepts_rigid_transforms(tmp_path, t):
    assert "transform" in load_symbol(write(tmp_path, f'<path transform="{t}" d="M4 12h16"/>'))


def test_hidden_layer_dropped(tmp_path):
    p = write(tmp_path, '<g style="display:none"><rect x="1" y="1" width="22" height="22"/></g>'
                        '<g visibility="hidden"><circle cx="2" cy="2" r="1"/></g><path d="M4 12h16"/>')
    out = load_symbol(p)
    assert "<rect" not in out and "<circle" not in out and "<path" in out


@pytest.mark.parametrize("attr", ['opacity="0.3"', 'stroke-opacity="0.3"', 'fill-opacity="0.3"', 'display="inline"', 'visibility="visible"'])
def test_opacity_and_visibility_attrs_stripped(tmp_path, attr):
    out = load_symbol(write(tmp_path, f'<path {attr} d="M4 12h16"/>'))
    assert attr.split("=")[0] + "=" not in out


def test_css_style_element_dropped(tmp_path):
    p = write(tmp_path, '<defs><style>path{stroke:red;stroke-width:6px}</style></defs><path d="M4 12h16"/>')
    out = load_symbol(p)
    assert "<style" not in out and "red" not in out


def test_figma_frame_copy_with_clip_accepted():
    out = load_symbol(FIX / "figma_frame.svg")
    assert "clip" not in out.lower() and "<path" in out


def test_rejects_geometry_outside_grid(tmp_path):
    # e.g. a leftover preview background rect that has no layer name (Figma copies have none)
    p = write(tmp_path, '<rect x="-1" y="-1" width="26" height="26"/><path d="M4 12h16"/>')
    with pytest.raises(SymbolError, match="outside"):
        load_symbol(p)
