# README wordmark header — design

Date: 2026-12-21 · Status: approved by the owner

## Intent

Give the GitHub page a real identity: the README opens with an image of the name
**pixsoft** in lowercase, in a bold, playful font, each letter a different color.
The colors are the pack's own seven most common color families, rendered the way
the icons are (soft gradient, faint top highlight), so the header looks like part
of the pack.

## Goals

- Wordmark image `docs/brand/pixsoft-wordmark.svg` (+ `@2x` PNG) at the top of `README.md`.
- Letters p i x s o f t = red, orange, yellow, green, blue, purple, pink, using these
  catalog colors (hue / sat): 2/90, 28/80, 46/100, 150/70, 210/80, 262/80, 335/80.
- Each letter: vertical gradient from `generator.style.gradient_colors(hue, sat)`
  plus a white top highlight at `HIGHLIGHT_OPACITY`, clipped to the letter.
- Letters are outlined paths (no `<text>`, no web font), so GitHub renders them
  identically everywhere; readable on light and dark themes; no background.
- Regenerable by one command that reuses the style code.

## Non-goals

- Changing the app's launcher icon (`pixsoft_logo.svg`) — separate, later.
- Rewriting the rest of the README.

## Anti-goals

- Copying any brand's wordmark, or primary colors that imitate a brand palette.
- An image that breaks or falls back to a system font on GitHub.

## Constraints

- Font: Fredoka Bold (700), SIL Open Font License 1.1, from the Fontsource npm
  package. Font file and `OFL.txt` are vendored in `docs/brand/fonts/`.
- Python 3.13 + fontTools (added to `requirements.txt`) + CairoSVG (already used).

## Approaches

1. Hand-drawn letters — rejected: costly, hard to update.
2. A one-off exported image — rejected: nothing can regenerate it when the style changes.
3. **Chosen:** a small generator module (`python -m generator wordmark`) that
   outlines the font's glyphs with fontTools and colors them with `style.py`.

## Left to the builder

Letter spacing, image size and highlight geometry, within the look above.

## Amendment (2026-12-21, during the build)

- Letter **i** uses hue 30 / sat 100 (Amazon in the catalog), not 28/80: after the
  pack's muting, 28/80 rendered brown rather than orange.
- Letter gradients use `objectBoundingBox` (as `compose.py` does), so each letter
  shades over its own height.
