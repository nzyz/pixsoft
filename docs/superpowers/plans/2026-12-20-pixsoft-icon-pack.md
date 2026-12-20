# Pixsoft Icon Pack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build Pixsoft, an Android icon pack app on the CandyBar dashboard, with 45 starter icons in the approved A2 style. Every icon is generated from one style definition, and the result is a signed APK the owner sideloads and applies in Lawnchair.

**Architecture:** A Python generator (`generator/`) reads `icons/icons.toml` and one SVG symbol per app (`icons/symbols/`). It composes each icon as an SVG (A2 squircle, gradient, highlight, symbol), renders 192 × 192 PNGs with CairoSVG, and writes them straight into the Android project's resources. It also writes `appfilter.xml`, `drawable.xml`, the app's own launcher icon and a contact-sheet preview. The Android app (`android/`) is the CandyBar sample (zixpo/candybar-sample), renamed and configured. Gradle builds it into a release APK signed with the owner's personal key.

**Tech Stack:** Python 3.13, CairoSVG, lxml, pytest, tomllib (stdlib); CandyBar library `com.github.zixpo:candybar:3.23.0`; AGP 9.2.1; Gradle wrapper 9.4.1; Android SDK platform 36; JDK 17 toolchain.

**Spec:** `docs/superpowers/specs/2026-12-20-pixsoft-icon-pack-design.md`. The visual source of truth is `docs/mockups/icon-styles-v2.html`, panel A2. The per-app brief (hue, saturation, symbol description) is the table in section 6 of `docs/icon-design-guide.md`.

## Global Constraints

- App name **Pixsoft**. Package / applicationId / namespace **`dev.pixsoft.icons`**.
- Canvas 100 × 100. Shape: superellipse n = 5, radius 50, centered at (50, 50), sampled every 2°.
- Gradient: linear, x1 0, y1 0 → x2 0.35, y2 1 (objectBoundingBox). S = sat × 0.55. Top `hsl(hue+8, S, 63%)`, bottom `hsl(hue−8, S, 45%)`. If sat < 20: lightness 60% → 36%.
- Highlight: same shape, vertical gradient white, opacity 0.22 at offset 0 → 0 at offset 0.5.
- Symbol: 24 × 24 grid placed with `translate(23 23) scale(2.25)`. Stroke `#FFFFFF`, width 2, round caps and joins, fill none.
- Icons: 192 × 192 RGBA PNG in `android/app/src/main/res/drawable-nodpi/`.
- `appfilter.xml` and `drawable.xml` are generated into `android/app/src/main/res/xml/`. The sample's `copyXMLs` Gradle task copies them to `assets/`; never edit the assets copies.
- Drawable names match `^[a-z][a-z0-9_]*$`.
- No real logo files are traced or imported. Brand symbols are drawn from scratch from the guide's descriptions.
- The keystore and its passwords never enter git. The keystore lives at `~/pixsoft-keys/` and is handed to the owner.
- Base the app on zixpo/candybar-sample at commit `3bf109cf50f304de81d8fc735d3f02ed19f55f15`, keeping its CandyBar version (3.23.0), SDK levels (min 21, target and compile 36) and Gradle setup.
- Python commands run from the repo root `/home/user/pixsoft` in a virtualenv at `.venv`.

## Review Focus

1. **Symbol SVGs exported by Inkscape, Figma or Affinity carry their own fill, stroke, style, class, transform and editor metadata.** The owner will save files this way (guide section 3). The loader must normalize them, so the rendered icon still uses the global white 2.0 stroke. Covered in Task 3 by `test_inkscape_export_normalized` and `test_figma_export_normalized`.
2. **A guides or preview layer was left in a symbol file.** The build must fail and name the file, instead of rendering the guides into the icon. Covered in Task 3 by `test_rejects_leftover_guides_layer`.
3. **A manual PNG has the wrong size or isn't a PNG.** The build must fail and name the drawable, rather than Android or the launcher showing a blurry or broken icon. Covered in Task 6 by `test_manual_png_wrong_size_fails`.
4. **Two catalog entries claim the same component, or a drawable name is invalid for Android.** The error must be caught before Gradle, which would otherwise fail with an unreadable message or silently pick one icon. Covered in Task 2 by `test_duplicate_component_rejected` and `test_invalid_drawable_name_rejected`.
5. **An app is removed from the catalog.** Its old PNG must not linger in `res/drawable-nodpi`. Covered in Task 6 by `test_stale_generated_png_removed`.

---

## File structure

```
pixsoft/
  README.md                        # how to build, add icons, install (Task 9)
  requirements.txt                 # cairosvg, lxml, pytest (Task 1)
  .gitignore                       # .venv, build/, android build outputs, keystore files (Task 1)
  generator/
    __init__.py
    __main__.py                    # CLI: python -m generator build [--root PATH] (Task 6)
    style.py                       # A2 constants, squircle_path, gradient_colors (Task 1)
    catalog.py                     # IconEntry, load_catalog, CatalogError (Task 2)
    symbols.py                     # load_symbol, SymbolError (Task 3)
    compose.py                     # compose_icon_svg, compose_plain_svg (Task 4)
    render.py                      # render_png (Task 4)
    xmlout.py                      # appfilter_xml, drawable_xml (Task 5)
    sheet.py                       # contact_sheet_html (Task 6)
    build.py                       # build(), BuildError, BuildReport (Task 6)
  tests/
    fixtures/                      # sample symbol exports (Task 3)
    test_style.py test_catalog.py test_symbols.py test_compose.py
    test_xmlout.py test_build.py test_starter_set.py
  icons/
    icons.toml                     # the catalog (Task 7)
    symbols/<drawable>.svg         # one per app + pixsoft_logo.svg (Task 7)
    manual/                        # optional hand-made 192 px PNG overrides (.gitkeep)
  android/                         # CandyBar sample, renamed (Task 8)
  templates/  docs/                # already exist
```

---

### Task 1: Repo scaffold and A2 style module

**Files:**
- Create: `requirements.txt`, `.gitignore`, `generator/__init__.py`, `generator/style.py`
- Test: `tests/test_style.py`

**Interfaces:**
- Produces:
  - `SQUIRCLE_N = 5`, `MUTE = 0.55`, `INSET = 23`, `SYMBOL_SCALE = 2.25`, `STROKE_WIDTH = 2`, `HIGHLIGHT_OPACITY = 0.22`, `ICON_PX = 192`
  - `squircle_path(n: float = 5, r: float = 50, cx: float = 50, cy: float = 50, step_deg: int = 2) -> str`: an SVG path `"M x,y L x,y … Z"` with 2-decimal coordinates, starting at angle 0.
  - `gradient_colors(hue: int, sat: int) -> tuple[str, str]`: uppercase `#RRGGBB` (top, bottom), from the formula in Global Constraints.

- [ ] **Step 1:** `git init` in `/home/user/pixsoft` (docs, templates and mockups already exist there). Create `.venv`, `requirements.txt` (`cairosvg`, `lxml`, `pytest`), then `pip install -r requirements.txt`. Add a `.gitignore` covering `.venv/`, `build/`, `__pycache__/`, `android/.gradle/`, `android/**/build/`, `android/local.properties`, `*.jks`, `*.keystore` and `keystore.properties`.
- [ ] **Step 2: Write the failing tests** in `tests/test_style.py`:
  - `test_gradient_phone`: `gradient_colors(142, 70) == ("#7CC5A1", "#479F5B")`
  - `test_gradient_neutral_camera`: `gradient_colors(230, 10) == ("#93949F", "#575A61")`
  - `test_gradient_hue_wraps`: `gradient_colors(4, 85) == ("#CD8675", "#A83D44")`. Bottom hue 4 − 8 = −4 must wrap to 356.
  - `test_squircle_starts_at_right_middle`: `squircle_path().startswith("M100.00,50.00")`, ends with `"Z"`, and has 180 points.
  - `test_squircle_corner_point`: the point at 44° and 46° lies within 0.5 of (93.5, 93.5).
- [ ] **Step 3:** Run `.venv/bin/pytest tests/test_style.py -v`. Expected: FAIL (module not found).
- [ ] **Step 4:** Implement `generator/style.py`. HSL → RGB with `colorsys.hls_to_rgb` (note the argument order is h, l, s), rounding each channel with `round(x * 255)`.
- [ ] **Step 5:** Run the tests. Expected: 5 passed.
- [ ] **Step 6:** Commit `chore: scaffold generator and A2 style constants`, including the existing `docs/` and `templates/`.

### Task 2: Catalog loader

**Files:**
- Create: `generator/catalog.py`
- Test: `tests/test_catalog.py`

**Interfaces:**
- Produces:
  - `@dataclass(frozen=True) class IconEntry: drawable: str; label: str; category: str; hue: int; sat: int; components: tuple[str, ...]`
  - `class CatalogError(ValueError)`
  - `load_catalog(path: Path) -> list[IconEntry]`: reads `[[icon]]` tables in file order.
- Catalog format: see `docs/icon-design-guide.md` section 4.

- [ ] **Step 1: Write the failing tests.** Each error test asserts `pytest.raises(CatalogError, match=<drawable name or component>)`.
  - `test_loads_entries_in_order`: two entries round-trip with all fields.
  - `test_invalid_drawable_name_rejected`: `"YouTube"`, `"1app"`, `"you-tube"`.
  - `test_duplicate_drawable_rejected`
  - `test_duplicate_component_rejected`: the same component in two entries. The message names both drawables.
  - `test_component_format`: accepts `ComponentInfo{com.a.b/com.a.b.Main$Home}` and `:PHONE`. Rejects `com.a.b/Main` and `ComponentInfo{com.a.b}`. Use the patterns `^ComponentInfo\{[A-Za-z0-9_.]+/[A-Za-z0-9_.$]+\}$` and `^:[A-Z_]+$`.
  - `test_hue_sat_ranges`: hue must be 0–359 and sat 0–100. Out-of-range values are rejected.
  - `test_entry_without_components_allowed`: an icon can be listed in the app before it is mapped.
- [ ] **Step 2:** Run the tests. Expected: FAIL.
- [ ] **Step 3:** Implement `load_catalog` using `tomllib`. Check every rule above.
- [ ] **Step 4:** Run the tests. Expected: all pass.
- [ ] **Step 5:** Commit `feat: catalog loader with validation`.

### Task 3: Symbol loader and normalizer

**Files:**
- Create: `generator/symbols.py`, `tests/fixtures/inkscape_plain.svg`, `tests/fixtures/figma_copy.svg`, `tests/fixtures/with_guides.svg`
- Test: `tests/test_symbols.py`

**Interfaces:**
- Produces:
  - `class SymbolError(ValueError)`
  - `load_symbol(path: Path) -> str`: returns the inner SVG markup (children of the root `<svg>`), normalized and ready to sit inside the composer's styled `<g>`.
- Normalization rules:
  - The root `viewBox` must be `0 0 24 24`. Whitespace or commas may vary.
  - Drop elements and attributes outside the SVG namespace (`sodipodi:*`, `inkscape:*`, `<metadata>`, `<title>`, `<desc>`), and empty `<defs>`.
  - On every element, remove `fill`, `stroke`, `stroke-width`, `stroke-linecap`, `stroke-linejoin`, `style` and `class`. Keep `stroke-dasharray`, `transform` and the geometry.
  - Reject `<text>`, `<image>`, `<use>`, `<linearGradient>`, `<radialGradient>`, `<pattern>`, `<mask>`, `<clipPath>` and `<filter>`.
  - Reject any `<g>` whose `inkscape:label` or `id` contains `guide` or `preview` (case-insensitive).

- [ ] **Step 1: Create the fixtures.**
  - `inkscape_plain.svg`: what Inkscape's "Plain SVG" writes from `templates/pixsoft-symbol-template.svg` after the two helper layers are deleted. That's a layer `<g>` with a `style="fill:none;stroke:#ffffff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round"` path plus a `<sodipodi:namedview>`.
  - `figma_copy.svg`: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 12h16" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>`
  - `with_guides.svg`: the unmodified symbol template.
- [ ] **Step 2: Write the failing tests.**
  - `test_inkscape_export_normalized`: the result contains `<path`, and contains no `style=`, `stroke=`, `fill=` or `sodipodi`.
  - `test_figma_export_normalized`: same assertions.
  - `test_rejects_leftover_guides_layer`: `SymbolError` whose message contains `with_guides.svg` and `guides`.
  - `test_rejects_wrong_viewbox`: viewBox `0 0 100 100` → `SymbolError`.
  - `test_rejects_text`: a `<text>` element → `SymbolError`.
  - `test_keeps_dasharray_and_transform`
- [ ] **Step 3:** Run the tests. Expected: FAIL.
- [ ] **Step 4:** Implement with `lxml.etree`. Serialize the children with `etree.tostring(child, encoding="unicode")` after removing namespace declarations (`etree.cleanup_namespaces`).
- [ ] **Step 5:** Run the tests. Expected: all pass.
- [ ] **Step 6:** Commit `feat: symbol loader normalizes editor exports`.

### Task 4: Icon composer and PNG renderer

**Files:**
- Create: `generator/compose.py`, `generator/render.py`
- Test: `tests/test_compose.py`

**Interfaces:**
- Consumes: `squircle_path`, `gradient_colors` and the constants from Task 1.
- Produces:
  - `compose_icon_svg(hue: int, sat: int, symbol_markup: str) -> str`: a full `<svg viewBox="0 0 100 100">` document with three layers in this order: background squircle with the gradient, highlight squircle, then `<g transform="translate(23 23) scale(2.25)" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">` containing the symbol.
  - `compose_plain_svg(hue: int, sat: int) -> str`: background and highlight only. Used for `iconback` with hue 225, sat 8.
  - `render_png(svg: str, out: Path, size: int = 192) -> None`: CairoSVG `svg2png` with `output_width` and `output_height` set to `size`.

- [ ] **Step 1: Write the failing tests.**
  - `test_compose_contains_layers`: the result contains `squircle_path()`, both gradient colors of (142, 70), `translate(23 23) scale(2.25)`, `stop-opacity="0.22"`, and the symbol markup inside the `<g>` (in that order).
  - `test_render_size_and_transparent_corner`: render to `tmp_path`. Pillow: the size is (192, 192), the mode is RGBA, and pixel (0, 0) has alpha 0.
  - `test_render_symbol_is_white`: with symbol `<circle cx="12" cy="12" r="9"/>`, pixel (96, 57) has R, G and B all ≥ 235. That is the ring at grid radius 9, which is 20.25 canvas units, or 38.9 px from center at 192.
  - `test_render_background_matches_gradient`: pixel (96, 96) of `compose_plain_svg(142, 70)` is within 12 per channel of the average of `#7CC5A1` and `#479F5B`. Allow for the highlight being 0 at the center.
- [ ] **Step 2:** Run the tests. Expected: FAIL.
- [ ] **Step 3:** Implement both modules. Gradient ids must be unique per document (fixed ids are fine, since each icon is its own document).
- [ ] **Step 4:** Run the tests. Expected: all pass.
- [ ] **Step 5:** Commit `feat: compose and render A2 icons`.

### Task 5: appfilter.xml and drawable.xml writers

**Files:**
- Create: `generator/xmlout.py`
- Test: `tests/test_xmlout.py`

**Interfaces:**
- Consumes: `IconEntry` (Task 2).
- Produces:
  - `appfilter_xml(entries: list[IconEntry]) -> str`: an XML declaration, then `<resources>` containing:
    - `<iconback img1="iconback" />`
    - `<scale factor="0.64" />`
    - for each entry in order, one `<item component="…" drawable="…" />` per component
    - no `iconmask` or `iconupon`
  - `drawable_xml(entries: list[IconEntry]) -> str`: `<resources><version>1</version>`, then for each category in order of first appearance, `<category title="…" />` followed by that category's `<item drawable="…" />` entries in catalog order.

- [ ] **Step 1: Write the failing tests** (parse the output with lxml):
  - `test_appfilter_items`: 2 entries with 3 components in total give 3 `item` elements, with the right component/drawable pairs.
  - `test_appfilter_iconback_and_scale`
  - `test_appfilter_escapes`: a component containing `$` round-trips exactly.
  - `test_drawable_categories_grouped`: entries in categories A, B, A give the order A, A, B under two category tags.
  - `test_unmapped_entry_in_drawable_not_appfilter`
- [ ] **Step 2:** Run the tests. Expected: FAIL.
- [ ] **Step 3:** Implement with `lxml.etree`, pretty-printed with a 4-space indent.
- [ ] **Step 4:** Run the tests. Expected: all pass.
- [ ] **Step 5:** Commit `feat: appfilter and drawable XML writers`.

### Task 6: Build orchestrator, contact sheet and CLI

**Files:**
- Create: `generator/build.py`, `generator/sheet.py`, `generator/__main__.py`
- Test: `tests/test_build.py`

**Interfaces:**
- Consumes: everything from Tasks 1–5.
- Produces:
  - `class BuildError(RuntimeError)`
  - `@dataclass class BuildReport: icons: int; generated: list[str]; manual: list[str]; removed: list[str]`
  - `build(root: Path) -> BuildReport`
  - `contact_sheet_html(entries: list[IconEntry], icon_dir: Path) -> str`
  - CLI: `python -m generator build [--root PATH]`. It prints `Built N icons (G generated, M manual, R removed)` and exits 0. On `CatalogError`, `SymbolError` or `BuildError`, it prints `error: <message>` to stderr and exits 1.
- Paths, all relative to `root`:
  - Inputs: `icons/icons.toml`, `icons/symbols/`, `icons/manual/`
  - Res root: `android/app/src/main/res/`
  - Icons: `<res>/drawable-nodpi/<drawable>.png` and `<res>/drawable-nodpi/iconback.png`
  - XML: `<res>/xml/appfilter.xml`, `<res>/xml/drawable.xml`
  - Pixsoft's own icon from `icons/symbols/pixsoft_logo.svg` (hue 250, sat 60):
    - `<res>/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png` at 48 / 72 / 96 / 144 / 192 px
    - `<res>/drawable-nodpi/ic_splash_screen.png` at 576 px
    - `<res>/drawable-nodpi/profile_picture.png` at 512 px
  - Manifest of files the generator wrote: `build/generated.txt`
  - Preview: `build/contact-sheet.html`
- Rules:
  - A manual PNG wins over a symbol.
  - A manual PNG must be a PNG exactly 192 × 192, or the build stops with `BuildError` naming it.
  - An entry with neither a symbol nor a manual PNG stops the build with `BuildError` naming the drawable.
  - Files listed in the previous manifest but not written this run are deleted and reported in `removed`.
  - The contact sheet shows every icon at 192 px and 48 px on a dark (`#2a2d3a`) and a light (`#eceef3`) background, grouped by category, labelled.

- [ ] **Step 1: Write the failing tests** in `tests/test_build.py`, using a `tmp_path` project with a 2-entry catalog. Entry 1 has a symbol; entry 2 has a manual 192 px PNG made with Pillow. Include `pixsoft_logo.svg`.
  - `test_build_writes_icons_and_xml`: both PNGs, `iconback.png`, both XML files and all 5 mipmaps exist. `report.icons == 2`.
  - `test_manual_png_copied_verbatim`: the bytes are identical.
  - `test_manual_png_wrong_size_fails`: 128 px → `BuildError` matching the drawable name.
  - `test_missing_symbol_fails`
  - `test_stale_generated_png_removed`: build, delete entry 1 from the catalog, build again. The PNG is gone and `report.removed` lists it. Files not in the manifest (e.g. `nav_head.png`) are untouched.
  - `test_cli_exit_codes`: `subprocess.run([sys.executable, "-m", "generator", "build", "--root", tmp])` → 0 and prints `Built 2 icons`. With a broken catalog → 1 and stderr starts with `error:`.
  - `test_contact_sheet_lists_labels`
- [ ] **Step 2:** Run the tests. Expected: FAIL.
- [ ] **Step 3:** Implement. Write PNGs to a temp file, then `os.replace`, so a failed run never leaves half-written icons.
- [ ] **Step 4:** Run `.venv/bin/pytest -v`. Expected: every test in Tasks 1–6 passes.
- [ ] **Step 5:** Commit `feat: build orchestrator, contact sheet and CLI`.

### Task 7: Starter set — 45 symbols and the catalog

**Files:**
- Create: `icons/icons.toml`, `icons/symbols/*.svg` (45 apps plus `pixsoft_logo.svg`), `icons/manual/.gitkeep`
- Test: `tests/test_starter_set.py`

**Interfaces:**
- Consumes: `load_catalog`, `load_symbol` and `build`.
- Data source: `docs/icon-design-guide.md` section 6. Take the drawable, label, category, hue and sat from it exactly. Draw each symbol from its description, following the guide's rules in section 2 (keylines, live area 2–22, gaps ≥ 1.5, rect corner radius 2.5, dots as `M x y h0`, letters as strokes).
- Pixsoft logo: a rounded square outline 18 × 18 (rx 5) with a four-point sparkle (as Gemini's, smaller, r ≈ 5) centered inside.

- [ ] **Step 1: Write the failing test** `tests/test_starter_set.py`:
  - `test_catalog_has_45_entries_matching_guide`: parse the guide's section 6 table and compare (drawable, hue, sat) with the catalog, set for set.
  - `test_every_symbol_loads`: `load_symbol` succeeds for every entry and for `pixsoft_logo.svg`.
  - `test_symbols_stay_in_live_area`: each symbol's geometry bounding box (CairoSVG render of the 24-grid at 240 px, non-transparent pixel bounds), grown by the 1-unit half-stroke, lies within 2–22 grid units. Allow a tolerance of 0.25 unit.
- [ ] **Step 2:** Run the test. Expected: FAIL.
- [ ] **Step 3: Write the catalog.**
  - Every system and Google entry gets its stock Pixel `ComponentInfo`. Popular third-party apps get their Play Store `ComponentInfo`.
  - Add these generic launcher entries:
    - `phone` → `:PHONE`
    - `messages` → `:SMS`
    - `contacts` → `:CONTACTS`
    - `camera` → `:CAMERA`
    - `calendar` → `:CALENDAR`
    - `clock` → `:CLOCK`
    - `calculator` → `:CALCULATOR`
    - `photos` → `:GALLERY`
    - `gmail` → `:EMAIL`
    - `chrome` → `:BROWSER`
  - Check each `ComponentInfo` against a public, current icon-pack appfilter (for example the `appfilter.xml` in the Arcticons-Team/Arcticons repository). Leave a component out rather than guess. The owner's request export (Task 9) fills the gaps.
- [ ] **Step 4:** Draw the 46 symbols.
- [ ] **Step 5:** Run `.venv/bin/pytest tests/test_starter_set.py -v`. Expected: all pass.
- [ ] **Step 6:** Run `.venv/bin/python -m generator build`. It needs `android/` from Task 8. Before Task 8 exists, run it with `--root` pointing at a temp copy that holds an empty `android/app/src/main/res/`. Screenshot `build/contact-sheet.html` with Playwright at deviceScaleFactor 2 and send it to the owner. **Checkpoint:** the owner approves the symbols, or asks for changes, before Task 8. Pay particular attention to the low-contrast yellows and greens (Snapchat, Keep, Drive, Maps, Spotify).
- [ ] **Step 7:** Commit `feat: starter set of 45 icons`.

### Task 8: Android app on CandyBar, signed release build

**Files:**
- Create: `android/` (copied from candybar-sample @ `3bf109c`, without its `.git`), `android/keystore.properties` (gitignored)
- Modify:
  - `android/app/build.gradle`
  - `android/app/src/main/AndroidManifest.xml`
  - `android/app/src/main/java/**`
  - `android/app/src/main/res/xml/shortcuts.xml`
  - `android/app/src/main/res/xml/theme_resources.xml`
  - `android/app/src/main/res/values/dashboard_icon_pack.xml`
  - `android/app/src/main/res/values/dashboard_configurations.xml`
- Delete: `android/app/src/main/res/drawable-nodpi/icon_{1..10}.png`, `home_image.png`, `nav_head.png`

**Interfaces:**
- Consumes: the generator output (Task 6), written into `android/app/src/main/res/`.
- Produces: `android/app/build/outputs/apk/release/*.apk`, signed with `~/pixsoft-keys/pixsoft-release.jks`.

- [ ] **Step 1: Install the Android SDK.**
  - Install the command-line tools to `/opt/android-sdk`.
  - Run `sdkmanager --licenses` (accept all), then `sdkmanager "platforms;android-36" "build-tools;36.0.0" "platform-tools"`.
  - Write `android/local.properties` with `sdk.dir=/opt/android-sdk`.
- [ ] **Step 2: Copy the sample and rename it.**
  - Copy candybar-sample @ `3bf109c` into `android/`.
  - Change `namespace` and `applicationId` to `dev.pixsoft.icons`.
  - Move the Java sources to `dev/pixsoft/icons/…` and update their `package` lines.
  - Update `shortcuts.xml` `targetPackage` / `targetClass`.
  - Set `app_name` to `Pixsoft`.
  - Set `theme_resources.xml` `<Label value="Pixsoft" />`.
- [ ] **Step 3: Configure the dashboard** (`dashboard_configurations.xml`):
  - `home_title` = `Pixsoft`
  - `navigation_view_header_title` = `Pixsoft`
  - `home_image` and `navigation_view_header` = the colors `#3D3550` and `#232A3D`
  - `enable_premium_request` = false
  - `enable_donation` = false
  - `enable_check_update` = false
  - `regular_request_email` = the address the owner gives (**ask the owner**; never use their account email without asking)
  - `about_title` = `Pixsoft`
  - `about_image` = `#3D3550`
  - empty `about_social_links`
  - `wallpaper_json` = empty string

  Remove the `com.android.vending.BILLING` permission from the manifest, as the sample's own comment says to do when donation and premium request are off.
- [ ] **Step 4: Set up signing.**
  - Generate the key: `keytool -genkeypair -v -keystore ~/pixsoft-keys/pixsoft-release.jks -alias pixsoft -keyalg RSA -keysize 4096 -validity 36500 -dname "CN=Pixsoft"`. Use random passwords and store them in `android/keystore.properties` (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`).
  - Add a `signingConfigs.release` block to `app/build.gradle` that reads that file, and set `buildTypes.release.signingConfig` to it.
- [ ] **Step 5:** Run `.venv/bin/python -m generator build`. Expected: `Built 45 icons (45 generated, 0 manual, 0 removed)`.
- [ ] **Step 6:** Run `cd android && ./gradlew :app:assembleRelease --no-daemon`. Expected: `BUILD SUCCESSFUL`. If the JDK 17 toolchain can't be downloaded, run `apt-get install -y openjdk-17-jdk-headless` and retry.
- [ ] **Step 7: Verify the APK.**
  - `/opt/android-sdk/build-tools/36.0.0/aapt2 dump badging <apk>` shows `package: name='dev.pixsoft.icons'` and `application-label:'Pixsoft'`.
  - `apksigner verify --print-certs <apk>` shows `CN=Pixsoft`.
  - `unzip -p <apk> assets/appfilter.xml` is byte-equal to `android/app/src/main/res/xml/appfilter.xml`.
- [ ] **Step 8:** Commit `feat: Pixsoft app on CandyBar 3.23.0`. Check that `git status` shows no `.jks` or `keystore.properties` file.

### Task 9: README, Lawnchair checklist and handover

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write `README.md`.** It should cover:
  - Setup (venv, SDK)
  - `python -m generator build`
  - `./gradlew :app:assembleRelease`
  - Where the APK lands
  - Adding an icon (link to `docs/icon-design-guide.md` section 4)
  - Keeping the keystore safe: losing it means updates can't be installed over the old app, and the Play Store will refuse updates
  - The Lawnchair checklist below
- [ ] **Step 2: Lawnchair checklist.** Look up the current Lawnchair release's setting names in Lawnchair's own docs or source; don't guess. Cover:
  - where to choose the icon pack
  - which icon-shape setting leaves Pixsoft's squircle untouched
  - turning off any "adaptive/wrap icons" option that would shrink Pixsoft icons onto a second background
  - how to check `iconback` on an app with no Pixsoft icon
- [ ] **Step 3: Hand over to the owner.**
  - Send the APK, the contact sheet, and the keystore with `keystore.properties`. Tell the owner to store the keystore outside this cloud session; it is deleted when the session ends.
  - The owner installs the APK, applies the pack in Lawnchair, then uses **Request** to export the apps that still lack icons. That list feeds the next batch.
- [ ] **Step 4:** Commit `docs: README and Lawnchair checklist`.
