import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

from generator.build import BuildError, build
from generator.wordmark import FONT

REPO = Path(__file__).resolve().parent.parent
RING = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg>'
CATALOG = """
[[icon]]
drawable = "ring"
label = "Ring App"
category = "System"
hue = 142
sat = 70
components = ["ComponentInfo{com.ring/com.ring.Main}"]

[[icon]]
drawable = "handmade"
label = "Handmade App"
category = "Media"
hue = 10
sat = 50
components = [":CAMERA"]
"""
RES = Path("android/app/src/main/res")
REPO = Path(__file__).resolve().parent.parent


def make_project(root: Path, manual_size=192) -> Path:
    (root / "icons/symbols").mkdir(parents=True)
    (root / "icons/manual").mkdir()
    (root / RES).mkdir(parents=True)
    (root / "icons/icons.toml").write_text(CATALOG)
    (root / "icons/symbols/ring.svg").write_text(RING)
    (root / FONT).parent.mkdir(parents=True)
    shutil.copy(REPO / FONT, root / FONT)
    Image.new("RGBA", (manual_size, manual_size), (255, 0, 0, 255)).save(root / "icons/manual/handmade.png")
    return root


def test_build_writes_icons_and_xml(tmp_path):
    report = build(make_project(tmp_path))
    res = tmp_path / RES
    for rel in ["drawable-nodpi/ring.png", "drawable-nodpi/handmade.png", "drawable-nodpi/iconback.png",
                "drawable-nodpi/ic_splash_screen.png", "drawable-nodpi/profile_picture.png",
                "xml/appfilter.xml", "xml/drawable.xml"]:
        assert (res / rel).is_file(), rel
    for density, px in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
        assert Image.open(res / f"mipmap-{density}/ic_launcher.png").size == (px, px)
    assert Image.open(res / "drawable-nodpi/ic_splash_screen.png").size == (576, 576)
    assert Image.open(res / "drawable-nodpi/profile_picture.png").size == (512, 512)
    assert report.icons == 2
    assert report.generated == ["ring"] and report.manual == ["handmade"]
    assert 'drawable="ring"' in (res / "xml/appfilter.xml").read_text()


def test_manual_png_copied_verbatim(tmp_path):
    build(make_project(tmp_path))
    assert (tmp_path / RES / "drawable-nodpi/handmade.png").read_bytes() == \
        (tmp_path / "icons/manual/handmade.png").read_bytes()


def test_manual_png_wrong_size_fails(tmp_path):
    with pytest.raises(BuildError, match="handmade"):
        build(make_project(tmp_path, manual_size=128))


def test_manual_not_png_fails(tmp_path):
    root = make_project(tmp_path)
    (root / "icons/manual/handmade.png").write_text("nope")
    with pytest.raises(BuildError, match="handmade"):
        build(root)


def test_missing_symbol_fails(tmp_path):
    root = make_project(tmp_path)
    (root / "icons/symbols/ring.svg").unlink()
    with pytest.raises(BuildError, match="ring"):
        build(root)


def test_failed_build_writes_nothing(tmp_path):
    root = make_project(tmp_path)
    (root / "icons/symbols/ring.svg").unlink()
    with pytest.raises(BuildError):
        build(root)
    assert not (root / RES / "drawable-nodpi/handmade.png").exists()


def test_stale_generated_png_removed(tmp_path):
    root = make_project(tmp_path)
    (root / RES / "drawable-nodpi").mkdir()
    keep = root / RES / "drawable-nodpi/nav_head.png"
    keep.write_bytes(b"x")
    build(root)
    (root / "icons/icons.toml").write_text(CATALOG.split("[[icon]]")[0] + "[[icon]]" + CATALOG.split("[[icon]]")[2])
    report = build(root)
    assert not (root / RES / "drawable-nodpi/ring.png").exists()
    assert report.removed == [str(RES / "drawable-nodpi/ring.png")]
    assert keep.read_bytes() == b"x"


def test_cli_exit_codes(tmp_path):
    root = make_project(tmp_path / "ok")
    run = subprocess.run([sys.executable, "-m", "generator", "build", "--root", str(root)],
                         cwd=REPO, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert "Built 2 icons (1 generated, 1 manual, 0 removed)" in run.stdout
    (root / "icons/icons.toml").write_text("[[icon]]\ndrawable = 'Bad'\n")
    run = subprocess.run([sys.executable, "-m", "generator", "build", "--root", str(root)],
                         cwd=REPO, capture_output=True, text=True)
    assert run.returncode == 1
    assert run.stderr.startswith("error:")


def test_contact_sheet_lists_labels(tmp_path):
    build(make_project(tmp_path))
    html = (tmp_path / "build/contact-sheet.html").read_text()
    assert "Ring App" in html and "Handmade App" in html
    assert "ring.png" in html and "#2a2d3a" in html and "#eceef3" in html


def test_stale_removed_even_without_build_dir(tmp_path):
    """The record of generated files must survive a fresh clone, where git-ignored build/ is absent."""
    import shutil
    root = make_project(tmp_path)
    build(root)
    shutil.rmtree(root / "build")
    (root / "icons/icons.toml").write_text(CATALOG.split("[[icon]]")[0] + "[[icon]]" + CATALOG.split("[[icon]]")[2])
    report = build(root)
    assert not (root / RES / "drawable-nodpi/ring.png").exists()
    assert str(RES / "drawable-nodpi/ring.png") in report.removed


def test_generated_list_is_not_in_ignored_build_dir(tmp_path):
    root = make_project(tmp_path)
    build(root)
    assert (root / "icons/generated.txt").is_file()


def test_build_missing_font_fails(tmp_path):
    root = make_project(tmp_path)
    (root / FONT).unlink()
    with pytest.raises(BuildError, match="Fredoka-Bold-latin.woff"):
        build(root)
