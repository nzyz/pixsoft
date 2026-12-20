"""Build every icon, the launcher mapping and the preview sheet into the Android project."""

import os
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from .catalog import load_catalog
from .compose import compose_icon_svg, compose_plain_svg
from .render import render_png
from .sheet import contact_sheet_html
from .style import ICON_PX
from .symbols import load_symbol
from .xmlout import ICONBACK, appfilter_xml, drawable_xml

RES = Path("android/app/src/main/res")
MANIFEST = Path("icons/generated.txt")  # tracked in git, so stale icons are found on any clone
SHEET = Path("build/contact-sheet.html")
ICONBACK_COLOR = (225, 8)
LOGO = "pixsoft_logo"
LOGO_COLOR = (250, 60)
MIPMAPS = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}


class BuildError(RuntimeError):
    pass


@dataclass
class BuildReport:
    icons: int = 0
    generated: list[str] = field(default_factory=list)
    manual: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)


def _check_manual(path: Path, drawable: str) -> None:
    try:
        with Image.open(path) as img:
            fmt, size = img.format, img.size
    except (UnidentifiedImageError, OSError) as err:
        raise BuildError(f"{drawable}: {path.name} is not a readable PNG") from err
    if fmt != "PNG" or size != (ICON_PX, ICON_PX):
        raise BuildError(f"{drawable}: {path.name} must be a {ICON_PX} x {ICON_PX} PNG "
                         f"(found {fmt} {size[0]} x {size[1]})")


def _atomic(target: Path, write) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    os.close(fd)
    try:
        write(Path(tmp))
        os.replace(tmp, target)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def build(root: Path) -> BuildReport:
    root = Path(root)
    entries = load_catalog(root / "icons/icons.toml")
    symbols_dir, manual_dir = root / "icons/symbols", root / "icons/manual"
    res = root / RES

    # Phase 1: check every input before writing anything.
    jobs = []  # (relative target, writer)
    report = BuildReport(icons=len(entries))
    for entry in entries:
        manual = manual_dir / f"{entry.drawable}.png"
        symbol = symbols_dir / f"{entry.drawable}.svg"
        if manual.is_file():
            _check_manual(manual, entry.drawable)
            jobs.append((RES / "drawable-nodpi" / manual.name,
                         lambda t, src=manual: shutil.copyfile(src, t)))
            report.manual.append(entry.drawable)
        elif symbol.is_file():
            svg = compose_icon_svg(entry.hue, entry.sat, load_symbol(symbol))
            jobs.append((RES / "drawable-nodpi" / f"{entry.drawable}.png",
                         lambda t, svg=svg: render_png(svg, t)))
            report.generated.append(entry.drawable)
        else:
            raise BuildError(f"{entry.drawable}: no symbol (icons/symbols/{entry.drawable}.svg) "
                             f"and no manual PNG (icons/manual/{entry.drawable}.png)")
    logo_path = symbols_dir / f"{LOGO}.svg"
    if not logo_path.is_file():
        raise BuildError(f"{LOGO}: missing icons/symbols/{LOGO}.svg (the Pixsoft app icon)")
    logo = compose_icon_svg(*LOGO_COLOR, load_symbol(logo_path))
    for density, px in MIPMAPS.items():
        jobs.append((RES / f"mipmap-{density}/ic_launcher.png", lambda t, px=px: render_png(logo, t, px)))
    jobs.append((RES / "drawable-nodpi/ic_splash_screen.png", lambda t: render_png(logo, t, 576)))
    jobs.append((RES / "drawable-nodpi/profile_picture.png", lambda t: render_png(logo, t, 512)))
    back = compose_plain_svg(*ICONBACK_COLOR)
    jobs.append((RES / f"drawable-nodpi/{ICONBACK}.png", lambda t: render_png(back, t)))
    for name, text in (("appfilter.xml", appfilter_xml(entries)), ("drawable.xml", drawable_xml(entries))):
        jobs.append((RES / "xml" / name, lambda t, text=text: t.write_text(text)))

    # Phase 2: write.
    for rel, writer in jobs:
        _atomic(root / rel, writer)

    written = {rel.as_posix() for rel, _ in jobs}
    manifest = root / MANIFEST
    previous = set(manifest.read_text().split()) if manifest.is_file() else set()
    for stale in sorted(previous - written):
        (root / stale).unlink(missing_ok=True)
        report.removed.append(stale)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text("\n".join(sorted(written)) + "\n")
    (root / SHEET).parent.mkdir(parents=True, exist_ok=True)
    (root / SHEET).write_text(contact_sheet_html(entries, res / "drawable-nodpi", (root / SHEET).parent))
    return report
