# New app icon and README icon row — design

Date: 2026-12-21 · Status: approved by the owner

## Intent

Make Pixsoft's own icon original and matched to the new README header, and show
off the pack's look right under the header.

## Goals

1. **App icon (option B, "soft color clouds"):** a white lowercase **p** (Fredoka
   Bold, as in the header) centered on the pack squircle, over soft blended clouds
   of the header's seven colors (`LETTERS`), with the pack's top highlight and a
   faint shadow under the p. Replaces `icons/symbols/pixsoft_logo.svg` everywhere
   the build used it: `mipmap-*/ic_launcher.png` (48–192 px),
   `ic_splash_screen.png` (576), `profile_picture.png` (512).
2. **Icon row:** one row of seven icons directly under the header, one per color
   family, in the header's letter order so each sits under its matching letter:
   Calendar (red), Photos (orange), Keep (yellow), Phone (green), Messages (blue),
   Gemini (purple), Instagram (pink). All seven must be different colors (owner).
   Same width as the header image (1200 px PNG, shown at 600), evenly spaced,
   transparent background.
3. `python -m generator wordmark` writes the header and the row; `build` writes the
   app icon.

## Non-goals

A full icon grid; changing any other icon.

## Anti-goals

Gray icons in the row; a borrowed brand mark in the app icon; live text or web
fonts in images.

## Approaches

App icon backgrounds shown to the owner as mockups: A smooth rainbow, **B soft color
clouds (chosen by the owner)**, C seven stripes. Row: a full 9 × 5 grid was offered;
the owner chose one row of core apps, all different colors.

## Builder's calls

Cloud positions and sizes, the base color under the clouds (averaged from the seven
colors), the shadow (an offset translucent copy, since CairoSVG ignores SVG filters),
the icon size and gaps in the row.
