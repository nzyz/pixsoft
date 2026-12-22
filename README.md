<h1 align="center">
  <img src="docs/brand/pixsoft-wordmark.svg" alt="pixsoft" width="600">
</h1>

<p align="center">
  <img src="docs/brand/pixsoft-showcase.png" alt="Pixsoft icons for Calendar, Photos, Keep, Phone, Messages, Gemini and Instagram" width="600">
</p>

<p align="center">
  An Android icon pack with soft, muted icons that blend the look of iOS and stock Pixel apps.<br>
  Built on the open-source <a href="https://github.com/zixpo/candybar">CandyBar</a> dashboard.
</p>

- **Look:** style A2: a rounded-square ("squircle") shape, a gentle color gradient, a light highlight across the top, and white line symbols. See `docs/mockups/icon-styles-v2.html`.
- **Make or change icons:** see [`docs/icon-design-guide.md`](docs/icon-design-guide.md).
- **Design and plan:** see `docs/superpowers/`.

## How it works

```
icons/icons.toml          which apps exist: name, category, color, component names
icons/symbols/<name>.svg  the white line symbol for each app (24 x 24 grid)
icons/manual/<name>.png   optional hand-made 192 x 192 PNG, used instead of the symbol
        │
        ▼  python -m generator build
android/app/src/main/res/ icons (drawable-nodpi), appfilter.xml + drawable.xml (xml),
                          Pixsoft's own app icon (mipmap-*)
build/contact-sheet.html  preview of every icon at full size and phone size
        │
        ▼  ./gradlew :app:assembleRelease
android/app/build/outputs/apk/release/android-<versionCode>-release.apk
```

Every icon is drawn from one style definition (`generator/style.py`). Change a number there, rebuild, and the whole pack updates.

`icons/generated.txt` records which files the generator wrote, so it can remove icons for apps you delete from the catalog. Commit it along with the icons.

## Setup (once)

1. Python 3.13:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
2. Android SDK command-line tools, then install the build pieces:
   ```bash
   sdkmanager "platforms;android-36" "build-tools;36.0.0" "platform-tools"
   ```
   Then write `android/local.properties` with `sdk.dir=/path/to/android-sdk`.
3. Signing key: put your `keystore.properties` in `android/`. It's git-ignored and contains `storeFile`, `storePassword`, `keyAlias` and `keyPassword`. `storeFile` must point at your `pixsoft-release.jks`.

## Build

```bash
.venv/bin/pytest                        # tests: style, catalog, symbols, rendering, build, starter set, wordmark
.venv/bin/python -m generator build     # icons + XML + contact sheet
.venv/bin/python -m generator wordmark  # README header and icon row (docs/brand/)
cd android && ./gradlew :app:assembleRelease
```

The signed APK lands in `android/app/build/outputs/apk/release/`.

## Adding an app

The full step-by-step for contributors, with a pull-request checklist, is in [`CONTRIBUTING.md`](CONTRIBUTING.md). In short:

1. Draw its symbol (guide, sections 2–3) and save it as `icons/symbols/<name>.svg`. Alternatively, save a finished 192 × 192 PNG as `icons/manual/<name>.png`.
2. Add an `[[icon]]` entry to `icons/icons.toml` (guide, section 4).
3. Run the build commands above, check `build/contact-sheet.html`, and install the new APK over the old one.

To find the component names of the apps on your phone that still lack icons, open Pixsoft, go to **Request**, select the apps, and send. The request lists each app's `ComponentInfo{…}` line.

## Your signing key: keep it safe

`pixsoft-release.jks` and its passwords prove that an update comes from you.

- **If you lose the key:** Android will refuse to install a new Pixsoft over the old one, so you'd have to uninstall it first. The Play Store will refuse updates to a published Pixsoft forever.
- **Backups:** keep a copy in your password manager or another safe place outside this repository.
- **Git:** never commit the key or its passwords. `.gitignore` already blocks `*.jks`, `*.keystore` and `keystore.properties`.

## Using Pixsoft in Lawnchair

These setting names come from Lawnchair's source (`15-dev` branch, checked 2026-12-20). Older versions may word them slightly differently.

1. **Install:** copy the APK to your phone and open it. Allow "Install unknown apps" for your file manager or browser when Android asks.
2. **Choose the pack:** long-press the home screen → **Home settings** → **General** → under *Icons*, **Icon style** → **Icon pack** → **Pixsoft**.
   - You can also open Pixsoft → **Apply** → **Lawnchair**.
3. **Keep Pixsoft's own shape:** Pixsoft icons are already squircles, so Lawnchair shouldn't reshape them.
   - Under **General**, set **Icon shape** to **System** (the default).
   - If an icon looks cropped, try **Squircle**, which is closest to Pixsoft's shape.
4. **Auto-adaptive icons** (**General**, "For all non-adaptive icons"): turn this **off**. Otherwise Lawnchair may shrink Pixsoft icons onto a second background.
5. **Themed icons:** under **Icon style**, set themed icons to **Off**. Pixsoft has no single-color "themed" variants yet, and themed mode would override the colors.
6. **Check apps without a Pixsoft icon:** find an app the pack doesn't cover. Pixsoft's `iconback` setting places the app's own icon, at 64% size, on a neutral gray squircle. Not every launcher honors this. If Lawnchair shows the app's normal icon instead, that's expected; request the app instead.

## License

Pixsoft uses two licenses: one for the code, one for the artwork.

| What | License | Files |
|---|---|---|
| **Icon artwork** | [CC BY-SA 4.0](LICENSE-ICONS) | `icons/symbols/`, `icons/manual/`, `templates/`, the rendered icons in `android/app/src/main/res/drawable-nodpi/` and `mipmap-*/`, and the images in `docs/brand/`, `docs/mockups/` and `docs/guide-assets/` |
| **Code and everything else** | [Apache License 2.0](LICENSE) | the generator, tests, Android project, build files and documentation |
| **Fredoka font** | SIL Open Font License 1.1 | `docs/brand/fonts/` (see `OFL.txt` there) |

- **Using the icons:** you may copy, change and share them, also commercially, if you credit "Pixsoft by nzyz" with a link to this repository, and share changed icons under CC BY-SA 4.0 too.
- **Brands:** the licenses cover Pixsoft's drawings only. App names and brand marks belong to their owners and are not licensed here.
- **Contributions** are accepted under the same licenses (see [`CONTRIBUTING.md`](CONTRIBUTING.md)).

Copyright 2026 nzyz and Pixsoft contributors.

## Credits

- The `android/` project is based on [zixpo/candybar-sample](https://github.com/zixpo/candybar-sample) (commit `3bf109c`), Apache License 2.0, Copyright (c) 2014-2016 Dani Mahardhika. CandyBar library 3.23.0.
- The component names in `icons/icons.toml` were collected from the public `appfilter.xml` files of [Arcticons](https://github.com/Arcticons-Team/Arcticons) and [Lawnicons](https://github.com/LawnchairLauncher/lawnicons). All icon artwork in this repository is drawn from scratch for Pixsoft.
- Brand names belong to their owners. Pixsoft's symbols are simplified, original line drawings that help you recognize each app. They are not the brands' logo files.
- The README header is drawn with [Fredoka](https://github.com/hafontia/Fredoka-One) Bold, Copyright 2016 The Fredoka Project Authors, licensed under the SIL Open Font License 1.1 (`docs/brand/fonts/OFL.txt`). Each letter uses one of the pack's seven color families: red, orange, yellow, green, blue, purple and pink.
