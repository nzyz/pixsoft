# Contributing to Pixsoft

Thanks for helping. Pixsoft grows one app at a time, and most of the work is drawing a
small white line symbol. The build does the rest: the squircle, the color gradient, the
highlight, every size, and the launcher mapping.

- **Design rules and exact numbers:** [`docs/icon-design-guide.md`](docs/icon-design-guide.md)
- **How the build works:** [`README.md`](README.md)

## What you can contribute

| Contribution | What you change |
|---|---|
| **A new icon** | A symbol in `icons/symbols/` and an entry in `icons/icons.toml` |
| **A missing app ID** for an existing icon (e.g. another Gallery app for `photos`) | One more line in that entry's `components` list |
| **A better version** of an existing icon | The symbol file. Say what was wrong in the pull request |
| **A list of apps that need icons** | No code: open an issue with the app names and their app IDs |

## Access

Anyone can contribute: fork the repository on GitHub (**Fork** at the top of the repository
page), work in your fork, and open a pull request back into `nzyz/pixsoft`.

## 1. Set up (once)

You need Python 3.13 and Git. You only need the Android tools to build the app, not to add icons.

```bash
git clone https://github.com/<your-username>/pixsoft.git    # your fork
cd pixsoft
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest        # everything should pass before you start
```

## 2. Find the app ID

Every app has an ID made of a package and an activity, `package/activity`. Launchers use it
to match your icon to the app. In `icons.toml` it is written as `ComponentInfo{package/activity}`.

- **In Pixsoft:** open the app → **Request**, tick the apps without an icon and send. The
  request lists each app's `ComponentInfo{…}` line.
- **With `adb`** and the phone connected:
  ```bash
  adb shell cmd package resolve-activity --brief -c android.intent.category.LAUNCHER <package.name>
  ```
  The last line printed is the `package/activity` pair. Find the package name in the app's
  Play Store link (`?id=…`) or with `adb shell pm list packages | grep <name>`.

## 3. Draw the symbol

Draw **only the white symbol** (Route A in the design guide). Use a hand-made PNG (Route B)
only when the line style can't express the app.

1. Open [`templates/pixsoft-symbol-template.svg`](templates/pixsoft-symbol-template.svg) in
   Inkscape (free), Figma, Affinity or Illustrator. Guide §3 has step-by-step instructions
   for each.
2. Follow the drawing rules (guide §2):
   - White stroke, width **2**, **round** caps and joins, **no fill**
   - Stay inside the live area: grid **2 → 22**
   - Size it with a keyline: circle r 9, square 18 × 18, portrait 14 × 18, landscape 18 × 14
   - About **3 shapes** at most, at least **1.5 units** between parallel lines,
     rectangle corners radius **2.5**
3. Delete the template's preview and guide layers, then save as plain SVG:
   `icons/symbols/<drawable>.svg`.

**Brand apps:** draw a simplified version of the app's mark from scratch. Never trace, import
or copy a real logo file, and never copy artwork from another icon pack.

## 4. Add the app to `icons/icons.toml`

```toml
[[icon]]
drawable = "firefox"           # lowercase letters, digits and _; starts with a letter; = the file name
label = "Firefox"
category = "Web"               # existing ones: System, Google, Social, Media, Productivity, Shopping & money
hue = 25                       # 0–359: the app's main color
sat = 85                       # 0–100; under 20 gives the neutral gray look
components = ["ComponentInfo{org.mozilla.firefox/org.mozilla.firefox.App}"]
```

- **Picking the color:** `hue` and `sat` only nod to the brand color. The build mutes them to
  fit the pack. Start from an existing app with a similar color: guide §6 lists them all.
- **One icon, several apps:** list every matching app ID in `components`, for example
  forks or the same app from different stores.
- **Order:** keep entries grouped by category, as in the rest of the file.

## 5. Build and check

```bash
.venv/bin/python -m generator build    # draws your icon at every size, updates appfilter.xml and drawable.xml
.venv/bin/pytest                       # checks every symbol loads and stays inside the live area
```

- **Check by eye:** open `build/contact-sheet.html` and compare your icon with its neighbors,
  at full size and at phone size.
- **Fix build errors:** the build names the file and the problem, for example a symbol
  outside the grid or a resized group. Guide §3a explains the common Inkscape fixes.

## 6. Open a pull request

1. Create a branch: `git switch -c icons/<drawable>`, for example `icons/firefox`.
2. Commit these files:
   - `icons/symbols/<drawable>.svg` (or `icons/manual/<drawable>.png`)
   - `icons/icons.toml`
   - everything `generator build` changed: the new PNG in
     `android/app/src/main/res/drawable-nodpi/`, `android/app/src/main/res/xml/appfilter.xml`,
     `android/app/src/main/res/xml/drawable.xml` and `icons/generated.txt`
3. Use a message like `feat: Firefox icon` (or `fix: sharper Gmail icon` for a change).
4. Push the branch to your fork and open a pull request into `nzyz/pixsoft` `main`. Include a
   screenshot of your icon from the contact sheet.

### Checklist (copy into your pull request)

- [ ] The symbol stays inside the live area and matches its keyline.
- [ ] Every line is a 2.0 stroke with round caps and joins. No fills, no outlined strokes.
- [ ] No gap between strokes is smaller than 1.5 units.
- [ ] At phone size on the contact sheet, the icon still reads as the app.
- [ ] Next to its neighbors, it looks the same size and weight.
- [ ] Brand symbols are redrawn from scratch: nothing traced, imported or copied.
- [ ] The file name matches `drawable` and follows the naming rules (guide §5).
- [ ] `pytest` passes and `generator build` ran without errors.

## License of your contribution

By opening a pull request you agree that your contribution is licensed like the rest of
Pixsoft: icon artwork under [CC BY-SA 4.0](LICENSE-ICONS), code under the
[Apache License 2.0](LICENSE). Only contribute work you made yourself.

## Never commit

- Signing keys or passwords: `*.jks`, `*.keystore`, `keystore.properties`. `.gitignore`
  blocks them, so don't force-add them.
- `android/local.properties`, `.venv/` or `build/`.
