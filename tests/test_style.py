import math
import re

from generator.style import gradient_colors, squircle_path


def test_gradient_phone():
    assert gradient_colors(142, 70) == ("#7CC5A1", "#479F5B")


def test_gradient_neutral_camera():
    assert gradient_colors(230, 10) == ("#93949F", "#575A61")


def test_gradient_hue_wraps():
    assert gradient_colors(4, 85) == ("#CD8675", "#A83D44")


def _points(path):
    return [tuple(map(float, p.split(","))) for p in re.findall(r"-?\d+\.\d+,-?\d+\.\d+", path)]


def test_squircle_starts_at_right_middle():
    path = squircle_path()
    assert path.startswith("M100.00,50.00")
    assert path.endswith("Z")
    assert len(_points(path)) == 180


def test_squircle_corner_point():
    pts = _points(squircle_path())
    for idx in (22, 23):  # 44 and 46 degrees at a 2 degree step
        x, y = pts[idx]
        assert math.hypot(x - 93.5, y - 93.5) < 0.5
