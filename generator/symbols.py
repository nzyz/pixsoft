"""Load a 24 x 24 symbol SVG and strip it down to bare geometry.

Design apps (Inkscape, Figma, Affinity, Illustrator) save their own fill, stroke,
style and editor metadata. All of that is removed so the composer's white
2.0 stroke applies to every symbol the same way.
"""

import re
from pathlib import Path

from lxml import etree

SVG_NS = "http://www.w3.org/2000/svg"
INKSCAPE_LABEL = "{http://www.inkscape.org/namespaces/inkscape}label"

DROP_TAGS = {"title", "desc", "metadata"}
FORBIDDEN_TAGS = {"text", "image", "use", "linearGradient", "radialGradient", "pattern",
                  "mask", "clipPath", "filter"}
STRIP_ATTRS = {"fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin",
               "style", "class", "id"}
HELPER_LAYER_RE = re.compile(r"guide|preview", re.IGNORECASE)


class SymbolError(ValueError):
    pass


def _local(tag) -> str | None:
    if not isinstance(tag, str):
        return None  # comments, processing instructions
    q = etree.QName(tag)
    return q.localname if q.namespace in (None, SVG_NS) else None


def _clean(el, name: str) -> None:
    for child in list(el):
        local = _local(child.tag)
        if local is None or local in DROP_TAGS:
            el.remove(child)
            continue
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
    return "".join(parts)
