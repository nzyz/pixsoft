# 79 requested icons: design

**Status:** approved 2026-12-22.

- **Intent:** cover every app in the icon request of 2026-12-21, so none of them falls back to the gray `iconback` look.
- **Goals:** all 79 requested component IDs mapped; each new icon readable at phone size and consistent with the A2 style.
- **Non-goals:** style changes, new generator features, a signed APK (the key is not in the repository).
- **Anti-goal:** traced, imported or committed brand artwork. The logos in the request are visual reference only.

## Approaches

| Approach | Trade-off |
|---|---|
| **Pictures for name-only logos (chosen)** | Easy to tell apart; less tied to the brand |
| Letters for name-only logos | Matches Uber's "U", but Shop and Skip would both be "S" |

## Design

- **Reuse:** YouTube (Morphe) → `youtube`, Pixel Camera (Morphe) → `camera`, Ungoogled Maps → `maps`.
- **Pixsoft:** its own "p" app icon, through `icons/manual/pixsoft.png`.
- **75 new symbols:** drawn from scratch under the rules in `docs/icon-design-guide.md`. Apps with a clear mark get a simplified redraw; name-only logos get a picture of what the app does.
- **Categories:** the existing ones, plus "Tools" and "Home".
- **Checks:** generator build, full test suite, every requested ID mapped, and a visual check at full and phone size.
- **Left to the builder:** each drawing, and its hue and saturation.
