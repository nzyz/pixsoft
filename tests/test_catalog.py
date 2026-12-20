from pathlib import Path

import pytest

from generator.catalog import CatalogError, IconEntry, load_catalog


def write(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "icons.toml"
    p.write_text(body)
    return p


def entry(drawable="youtube", hue=2, sat=90, components='["ComponentInfo{com.a.b/com.a.b.Main}"]', label="YouTube", category="Google"):
    return f"""
[[icon]]
drawable = "{drawable}"
label = "{label}"
category = "{category}"
hue = {hue}
sat = {sat}
components = {components}
"""


def test_loads_entries_in_order(tmp_path):
    p = write(tmp_path, entry() + entry("phone", 142, 70, '[":PHONE", "ComponentInfo{com.x/com.x.Dial}"]', "Phone", "System"))
    got = load_catalog(p)
    assert got == [
        IconEntry("youtube", "YouTube", "Google", 2, 90, ("ComponentInfo{com.a.b/com.a.b.Main}",)),
        IconEntry("phone", "Phone", "System", 142, 70, (":PHONE", "ComponentInfo{com.x/com.x.Dial}")),
    ]


@pytest.mark.parametrize("name", ["YouTube", "1app", "you-tube"])
def test_invalid_drawable_name_rejected(tmp_path, name):
    with pytest.raises(CatalogError, match=name):
        load_catalog(write(tmp_path, entry(drawable=name)))


def test_duplicate_drawable_rejected(tmp_path):
    p = write(tmp_path, entry() + entry(components='[]'))
    with pytest.raises(CatalogError, match="youtube"):
        load_catalog(p)


def test_duplicate_component_rejected(tmp_path):
    p = write(tmp_path, entry("aaa") + entry("bbb"))
    with pytest.raises(CatalogError, match=r"aaa.*bbb|bbb.*aaa"):
        load_catalog(p)


@pytest.mark.parametrize("comp", ["ComponentInfo{com.a.b/com.a.b.Main$Home}", ":PHONE"])
def test_component_format_accepts(tmp_path, comp):
    assert load_catalog(write(tmp_path, entry(components=f'["{comp}"]')))[0].components == (comp,)


@pytest.mark.parametrize("comp", ["com.a.b/Main", "ComponentInfo{com.a.b}"])
def test_component_format_rejects(tmp_path, comp):
    with pytest.raises(CatalogError, match="youtube"):
        load_catalog(write(tmp_path, entry(components=f'["{comp}"]')))


@pytest.mark.parametrize("hue,sat", [(360, 50), (-1, 50), (10, 101), (10, -1)])
def test_hue_sat_ranges(tmp_path, hue, sat):
    with pytest.raises(CatalogError, match="youtube"):
        load_catalog(write(tmp_path, entry(hue=hue, sat=sat)))


def test_entry_without_components_allowed(tmp_path):
    p = write(tmp_path, entry().replace('components = ["ComponentInfo{com.a.b/com.a.b.Main}"]\n', ""))
    assert load_catalog(p)[0].components == ()
