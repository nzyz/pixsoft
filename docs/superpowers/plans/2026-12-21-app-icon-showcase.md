# App Icon and README Icon Row Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the app icon with a white "p" on soft color clouds, and add a seven-icon row under the README header.

**Architecture:** `generator/wordmark.py` gains `load_glyphs()` (shared font loading) and `write_showcase()`. New `generator/appicon.py` composes the icon SVG; `build.py` renders it instead of `pixsoft_logo.svg`.

**Tech Stack:** Python 3.13, fontTools, CairoSVG, Pillow, pytest.

**Spec:** `docs/superpowers/specs/2026-12-21-app-icon-showcase-design.md`

## Global Constraints

- Colors come only from `LETTERS` + `style.gradient_colors` (no hard-coded hexes except white/black for highlight and shadow).
- Row apps, in order: calendar, photos, keep, phone, messages, gemini, instagram.
- Row PNG: 1200 px wide, transparent background. App icon sizes unchanged (48/72/96/144/192, 576, 512).

## Review Focus

1. Font missing during `build` → `BuildError` naming the font, not a traceback (`test_build_missing_font_fails`).
2. A row app removed from the catalog → clear `WordmarkError` (`test_showcase_unknown_app_errors`).
3. Row colors drift from the letters (e.g. a gray app swapped in) → `test_showcase_follows_letter_colors`.
4. App icon corners not transparent at 48 px → `test_app_icon_transparent_corners`.
5. The "p" missing or off-center → `test_app_icon_has_white_p`.

---

### Task 1: App icon

**Files:** Create `generator/appicon.py`, `tests/test_appicon.py`. Modify `generator/wordmark.py` (add `load_glyphs`), `generator/build.py`, `tests/test_build.py`, `tests/test_starter_set.py`. Delete `icons/symbols/pixsoft_logo.svg`.

**Interfaces:** Produces `load_glyphs(font_path: Path) -> tuple[GlyphSet, dict[int, str]]` (raises `WordmarkError`), `app_icon_svg(font_path: Path) -> str`.

- [ ] Tests: `test_app_icon_no_text`, `test_app_icon_cloud_colors` (each `gradient_colors(h,s)[0]` of LETTERS present), `test_app_icon_has_white_p` (rendered 192 px: ≥ 8 % near-white pixels, centered within ±10 px), `test_app_icon_transparent_corners` (48 px corner alpha 0), `test_build_missing_font_fails`; `make_project` copies the font instead of writing `pixsoft_logo.svg`; starter-set params drop `pixsoft_logo`.
- [ ] Run — FAIL. Implement. Run `pytest -q` — PASS. Rebuild with `python -m generator build`. Commit `feat: original "p" app icon on soft color clouds`.

### Task 2: README icon row

**Files:** Modify `generator/wordmark.py` (`SHOWCASE`, `SHOWCASE_OUT`, `write_showcase(root) -> Path`; `write_wordmark` also writes it), `generator/__main__.py` (help text), `README.md`, `tests/test_wordmark.py`. Create `docs/brand/pixsoft-showcase.png`.

- [ ] Tests: `test_showcase_follows_letter_colors` (each app's catalog hue within 30° of its letter's hue, sat ≥ 50), `test_showcase_png` (width 1200, alpha 0 corners, 7 opaque blobs), `test_showcase_unknown_app_errors`; CLI test also expects the row file.
- [ ] Run — FAIL. Implement. Run `pytest -q` — PASS. Run `python -m generator wordmark`. README: `<p align="center"><img src="docs/brand/pixsoft-showcase.png" alt="Calendar, Photos, Keep, Phone, Messages, Gemini and Instagram icons" width="600"></p>` directly under the header. Commit `docs: icon row under README header`.
