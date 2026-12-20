"""The shipped catalog and symbols match the icon design guide and the drawing rules."""

import re
from pathlib import Path

import cairosvg
import pytest
from PIL import Image

from generator.catalog import load_catalog
from generator.symbols import load_symbol

REPO = Path(__file__).resolve().parent.parent
CATALOG = load_catalog(REPO / "icons/icons.toml")
SYMBOLS = REPO / "icons/symbols"
ROW = re.compile(r"^\| `([a-z0-9_]+)` \| [^|]+ \| [^|]+ \| (\d+) \| (\d+) \|", re.M)


def guide_rows():
    section = (REPO / "docs/icon-design-guide.md").read_text().split("## 6.")[1].split("## 7.")[0]
    return {(d, int(h), int(s)) for d, h, s in ROW.findall(section)}


def test_catalog_has_45_entries_matching_guide():
    assert len(CATALOG) == 45
    assert {(e.drawable, e.hue, e.sat) for e in CATALOG} == guide_rows()


def test_every_entry_is_mapped():
    assert all(e.components for e in CATALOG)


@pytest.mark.parametrize("name", [e.drawable for e in CATALOG] + ["pixsoft_logo"])
def test_every_symbol_loads(name):
    assert load_symbol(SYMBOLS / f"{name}.svg")


@pytest.mark.parametrize("name", [e.drawable for e in CATALOG] + ["pixsoft_logo"])
def test_symbols_stay_in_live_area(name):
    """Render with the real 2.0 round stroke at 10 px per grid unit; ink must stay within 2..22."""
    inner = load_symbol(SYMBOLS / f"{name}.svg")
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="240" height="240">'
           '<g fill="none" stroke="#000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           f"{inner}</g></svg>")
    png = cairosvg.svg2png(bytestring=svg.encode())
    from io import BytesIO
    img = Image.open(BytesIO(png)).getchannel("A").point(lambda a: 255 if a > 64 else 0)
    left, top, right, bottom = img.getbbox()
    tol = 2.5  # 0.25 grid unit
    assert left >= 20 - tol and top >= 20 - tol, (name, img.getbbox())
    assert right <= 220 + tol and bottom <= 220 + tol, (name, img.getbbox())
