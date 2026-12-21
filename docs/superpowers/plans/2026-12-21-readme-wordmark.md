# README Wordmark Header Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generate a seven-color "pixsoft" wordmark (SVG + PNG) from the pack's own style code and put it at the top of `README.md`.

**Architecture:** A new module `generator/wordmark.py` outlines each glyph of the vendored Fredoka Bold font with fontTools' `SVGPathPen`, fills each letter with a gradient from `style.gradient_colors()` plus a white top highlight, and writes the SVG and a 2× PNG (CairoSVG). A `wordmark` subcommand on `python -m generator` runs it.

**Tech Stack:** Python 3.13, fontTools (new), CairoSVG 2.9.1, pytest.

**Spec:** `docs/superpowers/specs/2026-12-21-readme-wordmark-design.md`

## Global Constraints

- Letters and colors (hue / sat), in order: p 2/90, i 28/80, x 46/100, s 150/70, o 210/80, f 262/80, t 335/80.
- Fill: `gradient_colors(hue, sat)` top→bottom; highlight white at `HIGHLIGHT_OPACITY` fading to 0 at mid-height.
- No `<text>` elements and no font references in the SVG; transparent background.
- Font: Fredoka Bold 700 (Fontsource latin subset), SIL OFL 1.1, vendored with `OFL.txt` in `docs/brand/fonts/`.
- Outputs: `docs/brand/pixsoft-wordmark.svg`, `docs/brand/pixsoft-wordmark.png` (1200 px wide).

## Review Focus

1. Font file missing → a clear `WordmarkError` naming the path, not a fontTools traceback (`test_missing_font_errors`).
2. Gradient ids collide between letters → every letter would show one color (`test_each_letter_has_own_gradient`).
3. Letters overlap or run off the canvas → viewBox must contain every glyph's advance (`test_viewbox_fits_glyphs`).
4. Style change not reflected → colors must come from `gradient_colors`, not hard-coded hexes (`test_colors_follow_style`).
5. PNG background not transparent → corners must have alpha 0 (`test_png_transparent`).

---

### Task 1: Wordmark generator

**Files:**
- Create: `docs/brand/fonts/Fredoka-Bold-latin.woff`, `docs/brand/fonts/OFL.txt` (from `npm pack @fontsource/fredoka`: `files/fredoka-latin-700-normal.woff`, `LICENSE`)
- Create: `generator/wordmark.py`
- Modify: `requirements.txt` (add `fonttools==<installed version>`)
- Test: `tests/test_wordmark.py`

**Interfaces:**
- Produces: `LETTERS: tuple[tuple[str, int, int], ...]`; `FONT = Path("docs/brand/fonts/Fredoka-Bold-latin.woff")`; `class WordmarkError(RuntimeError)`; `wordmark_svg(font_path: Path) -> str`; `write_wordmark(root: Path) -> list[Path]` (returns the SVG and PNG paths).

- [ ] **Step 1: Write the failing tests** — `test_letters_spell_pixsoft` (`"".join(c for c,_,_ in LETTERS) == "pixsoft"`, hues/sats as in Global Constraints); `test_no_text_elements` (no `<text`, no `font-family`, exactly 7 `<path` letter fills); `test_colors_follow_style` (for each letter both `gradient_colors(h, s)` hexes appear); `test_each_letter_has_own_gradient` (7 distinct gradient ids); `test_viewbox_fits_glyphs`; `test_missing_font_errors`; `test_png_transparent` (`write_wordmark(tmp_path)` with font copied in; PNG width 1200, pixel (0,0) alpha 0).
- [ ] **Step 2: Run** `pytest tests/test_wordmark.py -v` — expect FAIL (module missing).
- [ ] **Step 3: Implement** `generator/wordmark.py`: `TTFont`, `getBestCmap`, `SVGPathPen` per glyph, y flipped (`scale(1 -1)` about the baseline), x advanced by `hmtx` advance + small tracking; per letter a `linearGradient` (`userSpaceOnUse`, ascender→baseline) and a highlight gradient over the same path; padding around; PNG via `cairosvg.svg2png(output_width=1200)`.
- [ ] **Step 4: Run** `pytest -q` — all tests pass (142 existing + new).
- [ ] **Step 5: Commit** `feat: seven-color pixsoft wordmark generator`.

### Task 2: CLI command, rendered assets and README header

**Files:**
- Modify: `generator/__main__.py` (subcommand `wordmark`, `--root`)
- Create: `docs/brand/pixsoft-wordmark.svg`, `docs/brand/pixsoft-wordmark.png` (generated)
- Modify: `README.md`
- Test: `tests/test_wordmark.py`

**Interfaces:**
- Consumes: `write_wordmark(root: Path) -> list[Path]`, `WordmarkError` from Task 1.

- [ ] **Step 1: Write the failing test** `test_cli_wordmark` — `main(["wordmark", "--root", str(tmp_path)])` returns 0 and both files exist; with no font returns 1.
- [ ] **Step 2: Run** it — expect FAIL.
- [ ] **Step 3: Implement** the subcommand; run `python -m generator wordmark`.
- [ ] **Step 4: README** — replace `# Pixsoft` with a centered `<h1 align="center"><img src="docs/brand/pixsoft-wordmark.svg" alt="pixsoft" width="600"></h1>` followed by the existing tagline centered; add `python -m generator wordmark` to Build; add a Credits line for Fredoka (OFL 1.1, Copyright 2016 The Fredoka Project Authors).
- [ ] **Step 5: Verify** `pytest -q` passes; view the PNG on white and on GitHub dark (#0D1117) backgrounds.
- [ ] **Step 6: Commit** `docs: wordmark header in README`.

> **Amended during execution:** letter i is 30/100 and gradients use `objectBoundingBox`; see the spec's Amendment section.
