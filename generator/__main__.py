"""Command line: python -m generator build [--root PATH]"""

import argparse
import sys
from pathlib import Path

from .build import BuildError, build
from .catalog import CatalogError
from .symbols import SymbolError


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m generator")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("build", help="generate icons, XML and the contact sheet")
    cmd.add_argument("--root", type=Path, default=Path.cwd(), help="project root (default: current folder)")
    args = parser.parse_args(argv)
    try:
        report = build(args.root)
    except (CatalogError, SymbolError, BuildError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print(f"Built {report.icons} icons ({len(report.generated)} generated, {len(report.manual)} manual, "
          f"{len(report.removed)} removed)")
    for path in report.removed:
        print(f"  removed {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
