# 79 requested icons: implementation plan

**Goal:** map all 79 apps of the 2026-12-21 icon request, with 75 new symbols.

**Spec:** `docs/superpowers/specs/2026-12-22-icon-request-79-design.md`

**Constraints:** the drawing rules in `docs/icon-design-guide.md` §2; no generator changes; no brand artwork committed.

**Review focus:** a requested app left unmapped; two symbols that look alike at phone size; Pixsoft's manual icon going stale when the app icon changes.

- [x] **1. Tests:** `tests/test_icon_request.py` checks every requested ID against its drawable, and `icons/manual/pixsoft.png` against `app_icon_svg`. Expect failure.
- [x] **2. Reuse:** add the three fork IDs to `youtube`, `camera` and `maps`; add `pixsoft` with a manual PNG.
- [x] **3. Draw:** 75 files in `icons/symbols/` and their `icons/icons.toml` entries, grouped by category.
- [x] **4. Build and verify:** `python -m generator build`, `pytest`, then review every icon at full and phone size and redraw the weak ones.
