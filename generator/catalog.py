"""The icon catalog: icons/icons.toml, one [[icon]] table per drawable."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

DRAWABLE_RE = re.compile(r"^[a-z][a-z0-9_]*$")
COMPONENT_RE = re.compile(r"^ComponentInfo\{[A-Za-z0-9_.]+/[A-Za-z0-9_.$]+\}$")
GENERIC_RE = re.compile(r"^:[A-Z_]+$")


class CatalogError(ValueError):
    pass


@dataclass(frozen=True)
class IconEntry:
    drawable: str
    label: str
    category: str
    hue: int
    sat: int
    components: tuple[str, ...]


def _entry(raw: dict, index: int) -> IconEntry:
    drawable = raw.get("drawable")
    where = f"icon #{index + 1} ({drawable!r})"
    if not isinstance(drawable, str) or not DRAWABLE_RE.match(drawable):
        raise CatalogError(f"{where}: drawable name {drawable} must be lowercase letters, digits and "
                           "underscores, starting with a letter")
    for key in ("label", "category"):
        if not isinstance(raw.get(key), str) or not raw[key]:
            raise CatalogError(f"{where}: missing {key}")
    hue, sat = raw.get("hue"), raw.get("sat")
    if not isinstance(hue, int) or not 0 <= hue <= 359:
        raise CatalogError(f"{where}: hue {hue} must be 0-359")
    if not isinstance(sat, int) or not 0 <= sat <= 100:
        raise CatalogError(f"{where}: sat {sat} must be 0-100")
    components = raw.get("components", [])
    for comp in components:
        if not isinstance(comp, str) or not (COMPONENT_RE.match(comp) or GENERIC_RE.match(comp)):
            raise CatalogError(f"{where}: component {comp!r} must look like "
                               "ComponentInfo{package/activity} or :NAME")
    return IconEntry(drawable, raw["label"], raw["category"], hue, sat, tuple(components))


def load_catalog(path: Path) -> list[IconEntry]:
    try:
        data = tomllib.loads(Path(path).read_text())
    except tomllib.TOMLDecodeError as err:
        raise CatalogError(f"{path}: {err}") from err
    entries = [_entry(raw, i) for i, raw in enumerate(data.get("icon", []))]
    seen_drawables: set[str] = set()
    owner: dict[str, str] = {}
    for e in entries:
        if e.drawable in seen_drawables:
            raise CatalogError(f"drawable {e.drawable} is listed twice")
        seen_drawables.add(e.drawable)
        for comp in e.components:
            if comp in owner:
                raise CatalogError(f"component {comp} is claimed by both {owner[comp]} and {e.drawable}")
            owner[comp] = e.drawable
    return entries
