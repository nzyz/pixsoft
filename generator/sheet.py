"""A preview page with every icon at full and phone size on dark and light backgrounds."""

import html
import os
from pathlib import Path

from .catalog import IconEntry

DARK, LIGHT = "#2a2d3a", "#eceef3"


def contact_sheet_html(entries: list[IconEntry], icon_dir: Path, sheet_dir: Path | None = None) -> str:
    base = Path(os.path.relpath(icon_dir, sheet_dir)) if sheet_dir else Path(icon_dir)
    categories: dict[str, list[IconEntry]] = {}
    for entry in entries:
        categories.setdefault(entry.category, []).append(entry)
    sections = []
    for title, members in categories.items():
        cells = []
        for e in members:
            src = html.escape((base / f"{e.drawable}.png").as_posix())
            label = html.escape(e.label)
            cells.append(f'<figure><img src="{src}" width="192" height="192" alt="{label}">'
                         f'<div class="row"><img src="{src}" width="48" height="48" alt="">'
                         f'<span class="lt"><img src="{src}" width="48" height="48" alt=""></span></div>'
                         f'<figcaption>{label}<br><code>{html.escape(e.drawable)}</code></figcaption></figure>')
        sections.append(f"<h2>{html.escape(title)}</h2><div class=\"grid\">{''.join(cells)}</div>")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Pixsoft contact sheet</title>
<style>
body {{ margin: 0; padding: 24px; background: {DARK}; color: #fff; font-family: system-ui, sans-serif; }}
h1 {{ margin: 0 0 4px; }} h2 {{ margin: 28px 0 12px; font-size: 18px; }}
.grid {{ display: flex; flex-wrap: wrap; gap: 18px; }}
figure {{ margin: 0; width: 200px; text-align: center; }}
.row {{ display: flex; justify-content: center; gap: 10px; margin-top: 8px; }}
.lt {{ background: {LIGHT}; padding: 6px; border-radius: 10px; display: inline-flex; }}
.row > img {{ padding: 6px; }}
figcaption {{ font-size: 13px; margin-top: 6px; }} code {{ color: #b9bccb; font-size: 11px; }}
</style></head><body>
<h1>Pixsoft — {len(entries)} icons</h1>
{''.join(sections)}
</body></html>
"""
