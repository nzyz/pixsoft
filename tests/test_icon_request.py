"""Every app in the 2026-12-21 icon request is mapped to its icon."""

from pathlib import Path

import pytest
from PIL import Image, ImageChops

from generator.appicon import app_icon_svg
from generator.catalog import load_catalog
from generator.render import render_png
from generator.wordmark import FONT

REPO = Path(__file__).resolve().parent.parent
REQUEST = [line.split() for line in
           (REPO / "tests/fixtures/icon_request_2026_12_21.txt").read_text().splitlines()]
OWNER = {c: e.drawable for e in load_catalog(REPO / "icons/icons.toml") for c in e.components}


def test_request_is_complete():
    assert len(REQUEST) == 79


@pytest.mark.parametrize("drawable, component", REQUEST)
def test_requested_app_is_mapped(drawable, component):
    assert OWNER.get(f"ComponentInfo{{{component}}}") == drawable


def test_pixsoft_icon_matches_app_icon(tmp_path):
    """icons/manual/pixsoft.png is a copy of the generated app icon; re-render it if that changes."""
    render_png(app_icon_svg(REPO / FONT), tmp_path / "logo.png", 192)
    with Image.open(tmp_path / "logo.png") as want, Image.open(REPO / "icons/manual/pixsoft.png") as got:
        diff = ImageChops.difference(want.convert("RGBA"), got.convert("RGBA"))
    assert max(high for _, high in diff.getextrema()) <= 2
