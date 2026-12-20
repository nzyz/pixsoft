"""A2 style: the single source of truth for how every Pixsoft icon looks."""

import colorsys
import math

SQUIRCLE_N = 5
MUTE = 0.55
INSET = 23
SYMBOL_SCALE = 2.25
STROKE_WIDTH = 2
HIGHLIGHT_OPACITY = 0.22
ICON_PX = 192

NEUTRAL_SAT = 20
LIGHTNESS = (63, 45)
NEUTRAL_LIGHTNESS = (60, 36)
HUE_SHIFT = 8


def squircle_path(n: float = SQUIRCLE_N, r: float = 50, cx: float = 50, cy: float = 50,
                  step_deg: int = 2) -> str:
    """Superellipse |x|^n + |y|^n = 1 as an SVG path, starting at angle 0."""
    points = []
    for deg in range(0, 360, step_deg):
        t = math.radians(deg)
        c, s = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** (2 / n), c) * r + cx
        y = math.copysign(abs(s) ** (2 / n), s) * r + cy
        points.append(f"{x:.2f},{y:.2f}")
    return "M" + "L".join(points) + "Z"


def _hsl_hex(hue: float, sat: float, light: float) -> str:
    r, g, b = colorsys.hls_to_rgb((hue % 360) / 360, light / 100, sat / 100)
    return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))


def gradient_colors(hue: int, sat: int) -> tuple[str, str]:
    """Top and bottom gradient colors for an app's base hue and saturation."""
    muted = sat * MUTE
    top_l, bottom_l = NEUTRAL_LIGHTNESS if sat < NEUTRAL_SAT else LIGHTNESS
    return (_hsl_hex(hue + HUE_SHIFT, muted, top_l), _hsl_hex(hue - HUE_SHIFT, muted, bottom_l))
