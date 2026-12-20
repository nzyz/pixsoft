from lxml import etree

from generator.catalog import IconEntry
from generator.xmlout import appfilter_xml, drawable_xml


def e(drawable, category="A", components=()):
    return IconEntry(drawable, drawable.title(), category, 10, 50, tuple(components))


def parse(xml):
    return etree.fromstring(xml.encode())


def test_appfilter_items():
    root = parse(appfilter_xml([
        e("phone", components=[":PHONE", "ComponentInfo{com.x/com.x.Dial}"]),
        e("maps", components=["ComponentInfo{com.m/com.m.Main}"]),
    ]))
    pairs = [(i.get("component"), i.get("drawable")) for i in root.findall("item")]
    assert pairs == [(":PHONE", "phone"), ("ComponentInfo{com.x/com.x.Dial}", "phone"),
                     ("ComponentInfo{com.m/com.m.Main}", "maps")]


def test_appfilter_iconback_and_scale():
    root = parse(appfilter_xml([]))
    assert root.tag == "resources"
    assert root.find("iconback").get("img1") == "iconback"
    assert root.find("scale").get("factor") == "0.64"
    assert root.find("iconmask") is None and root.find("iconupon") is None


def test_appfilter_escapes():
    comp = "ComponentInfo{com.google.android.youtube/com.google.android.youtube.app.honeycomb.Shell$HomeActivity}"
    root = parse(appfilter_xml([e("youtube", components=[comp])]))
    assert root.find("item").get("component") == comp


def test_drawable_categories_grouped():
    root = parse(drawable_xml([e("a1", "A"), e("b1", "B"), e("a2", "A")]))
    assert root.find("version").text == "1"
    seq = [(c.tag, c.get("title") or c.get("drawable")) for c in root if c.tag in ("category", "item")]
    assert seq == [("category", "A"), ("item", "a1"), ("item", "a2"), ("category", "B"), ("item", "b1")]


def test_unmapped_entry_in_drawable_not_appfilter():
    entries = [e("lonely")]
    assert parse(appfilter_xml(entries)).find("item") is None
    assert [i.get("drawable") for i in parse(drawable_xml(entries)).findall("item")] == ["lonely"]
