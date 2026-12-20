"""Load a 24 x 24 symbol SVG and strip it down to bare geometry.

Design apps (Inkscape, Figma, Affinity, Illustrator) save their own fill, stroke,
style and editor metadata. All of that is removed so the composer's white
2.0 stroke applies to every symbol the same way.
"""

import math
import re
from io import BytesIO
from pathlib import Path

import cairosvg
from lxml import etree
from PIL import Image

SVG_NS = "http://www.w3.org/2000/svg"
INKSCAPE_LABEL = "{http://www.inkscape.org/namespaces/inkscape}label"

DROP_TAGS = {"title", "desc", "metadata", "style", "clipPath"}  # CSS and frame clips are never needed
FORBIDDEN_TAGS = {"text", "image", "use", "linearGradient", "radialGradient", "pattern",
                  "mask", "filter"}
STRIP_ATTRS = {"fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin",
               "style", "class", "id", "opacity", "stroke-opacity", "fill-opacity",
               "display", "visibility", "clip-path"}
HIDDEN_RE = re.compile(r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*hidden)", re.IGNORECASE)
TRANSFORM_RE = re.compile(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)")
GRID_TOLERANCE = 0.25  # grid units of ink allowed past the 0..24 edge
HELPER_LAYER_RE = re.compile(r"guide|preview", re.IGNORECASE)


class SymbolError(ValueError):
    pass


def _local(tag) -> str | None:
    if not isinstance(tag, str):
        return None  # comments, processing instructions
    q = etree.QName(tag)
    return q.localname if q.namespace in (None, SVG_NS) else None


def _is_hidden(el) -> bool:
    return (bool(HIDDEN_RE.search(el.get("style", ""))) or el.get("display") == "none"
            or el.get("visibility") == "hidden")


def _is_rigid(transform: str) -> bool:
    """True if the transform only moves, rotates or mirrors (so the 2.0 stroke keeps its width)."""
    a, b, c, d = 1.0, 0.0, 0.0, 1.0
    for kind, raw in TRANSFORM_RE.findall(transform):
        v = [float(x) for x in re.split(r"[\s,]+", raw.strip()) if x]
        if kind == "translate":
            m = (1, 0, 0, 1)
        elif kind == "rotate":
            t = math.radians(v[0])
            m = (math.cos(t), math.sin(t), -math.sin(t), math.cos(t))
        elif kind == "scale":
            m = (v[0], 0, 0, v[1] if len(v) > 1 else v[0])
        elif kind == "matrix":
            m = tuple(v[:4])
        else:  # skewX / skewY
            return False
        a, b, c, d = (a * m[0] + c * m[1], b * m[0] + d * m[1], a * m[2] + c * m[3], b * m[2] + d * m[3])
    ok = lambda x, y: abs(x - y) < 1e-3
    return ok(a * a + b * b, 1) and ok(c * c + d * d, 1) and ok(a * c + b * d, 0)


def _clean(el, name: str) -> None:
    for child in list(el):
        local = _local(child.tag)
        if local is None or local in DROP_TAGS or _is_hidden(child):
            el.remove(child)
            continue
        if child.get("transform") and not _is_rigid(child.get("transform")):
            raise SymbolError(f"{name}: transform {child.get('transform')!r} resizes or skews the symbol, "
                              "which would change the line weight; flatten transforms / ungroup before saving")
        if local in FORBIDDEN_TAGS:
            raise SymbolError(f"{name}: <{local}> is not allowed in a symbol; draw it with strokes")
        if local == "g":
            label = f"{child.get(INKSCAPE_LABEL, '')} {child.get('id', '')}"
            if HELPER_LAYER_RE.search(label):
                raise SymbolError(f"{name}: delete the guides/preview layer ({label.strip()!r}) "
                                  "before saving the symbol")
        if local == "defs":
            _clean(child, name)
            if len(child) == 0:
                el.remove(child)
                continue
        for attr in list(child.attrib):
            if etree.QName(attr).namespace is not None or attr in STRIP_ATTRS:
                del child.attrib[attr]
        _clean(child, name)


def _bare_copy(el):
    """Copy an element tree with plain tag names and no namespace declarations."""
    copy = etree.Element(etree.QName(el).localname, dict(el.attrib))
    copy.text = el.text
    for child in el:
        sub = _bare_copy(child)
        sub.tail = child.tail
        copy.append(sub)
    return copy


def load_symbol(path: Path) -> str:
    path = Path(path)
    name = path.name
    try:
        root = etree.parse(str(path), etree.XMLParser(remove_comments=True)).getroot()
    except (etree.XMLSyntaxError, OSError) as err:
        raise SymbolError(f"{name}: not a readable SVG ({err})") from err
    if _local(root.tag) != "svg":
        raise SymbolError(f"{name}: root element must be <svg>")
    try:
        view_box = [float(v) for v in re.split(r"[\s,]+", root.get("viewBox", "").strip()) if v]
    except ValueError:
        view_box = []
    if view_box != [0, 0, 24, 24]:
        raise SymbolError(f"{name}: viewBox must be '0 0 24 24' (found {root.get('viewBox')!r})")
    _clean(root, name)
    parts = [etree.tostring(_bare_copy(child), encoding="unicode") for child in root]
    if not parts:
        raise SymbolError(f"{name}: the symbol is empty")
    markup = "".join(parts)
    _check_inside_grid(markup, name)
    return markup


def _check_inside_grid(markup: str, name: str) -> None:
    """Render with the real stroke; ink past the 24 x 24 grid means leftover helper shapes or a stray point."""
    pad, scale = 4, 10
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {24 + 2 * pad} {24 + 2 * pad}" '
           f'width="{(24 + 2 * pad) * scale}" height="{(24 + 2 * pad) * scale}"><g fill="none" stroke="#000" '
           f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{markup}</g></svg>')
    try:
        png = cairosvg.svg2png(bytestring=svg.encode())
    except Exception as err:  # malformed geometry
        raise SymbolError(f"{name}: could not draw the symbol ({err})") from err
    box = Image.open(BytesIO(png)).getchannel("A").point(lambda a: 255 if a > 64 else 0).getbbox()
    if box is None:
        raise SymbolError(f"{name}: the symbol draws nothing")
    lo, hi = (pad - GRID_TOLERANCE) * scale, (pad + 24 + GRID_TOLERANCE) * scale
    if box[0] < lo or box[1] < lo or box[2] > hi or box[3] > hi:
        raise SymbolError(f"{name}: part of the symbol is outside the 24 x 24 grid "
                          "(delete leftover guide or preview shapes)")
