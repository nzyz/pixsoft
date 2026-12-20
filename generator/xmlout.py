"""Write the launcher mapping (appfilter.xml) and the in-app icon list (drawable.xml)."""

from lxml import etree

from .catalog import IconEntry

ICONBACK = "iconback"
SCALE = "0.64"


def _serialize(root) -> str:
    etree.indent(root, space="    ")
    return etree.tostring(root, encoding="utf-8", xml_declaration=True).decode() + "\n"


def appfilter_xml(entries: list[IconEntry]) -> str:
    root = etree.Element("resources")
    etree.SubElement(root, "iconback", img1=ICONBACK)
    etree.SubElement(root, "scale", factor=SCALE)
    for entry in entries:
        for component in entry.components:
            etree.SubElement(root, "item", component=component, drawable=entry.drawable)
    return _serialize(root)


def drawable_xml(entries: list[IconEntry]) -> str:
    root = etree.Element("resources")
    etree.SubElement(root, "version").text = "1"
    categories: dict[str, list[IconEntry]] = {}
    for entry in entries:
        categories.setdefault(entry.category, []).append(entry)
    for title, members in categories.items():
        etree.SubElement(root, "category", title=title)
        for entry in members:
            etree.SubElement(root, "item", drawable=entry.drawable)
    return _serialize(root)
