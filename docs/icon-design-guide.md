# Pixsoft icon design guide

How every Pixsoft icon is laid out, and how to make one yourself with free or paid design software.

- **Style:** A2, as approved in `docs/mockups/icon-styles-v2.html`.
- **Templates:** `templates/pixsoft-icon-template.svg` (the whole icon) and `templates/pixsoft-symbol-template.svg` (the symbol only).
- **Diagram:** `docs/guide-assets/icon-anatomy.png`.

![Icon anatomy](guide-assets/icon-anatomy.png)

---

## 1. The two ways to make an icon

| | **Route A: draw only the symbol (recommended)** | **Route B: build the whole icon by hand** |
|---|---|---|
| What you draw | The white line symbol on a 24 × 24 grid | The background, highlight and symbol, exported as a PNG |
| What the generator does | Adds the squircle, the app's gradient and the highlight, then exports every size | Nothing. Your PNG is used as is |
| Consistency | Guaranteed. One style setting drives every icon | Up to you. Check against the numbers below |
| Global restyle later (e.g. "10% brighter") | Automatic | You redo the icon by hand |
| Save the file as | `icons/symbols/<drawable>.svg` | `icons/manual/<drawable>.png` (192 × 192) |

Use Route B only for an icon the symbol rules can't express. A PNG in `icons/manual/` replaces the generated icon of the same name.

---

## 2. Layout: the exact numbers

All design numbers use a **100 × 100 canvas**. The other columns are the same layout at the sizes you'll actually work in.

| Element | Canvas units (100) | Export PNG (192 px) | Large working file (1024 px) |
|---|---|---|---|
| Canvas | 100 × 100 | 192 × 192 | 1024 × 1024 |
| Background shape | Superellipse n = 5, fills canvas | same | same |
| Symbol box (= the 24 × 24 grid) | x/y 23 → 77, 54 × 54 | 44.16 → 147.84, 103.68 px | 235.52 → 788.48, 552.96 px |
| 1 grid unit | 2.25 | 4.32 px | 23.04 px |
| Symbol stroke (2.0 grid units) | 4.5 | 8.64 px | 46.08 px |
| Live area (keep the symbol inside) | grid 2 → 22 (20 × 20) | 52.8 → 139.2 px | 281.6 → 742.4 px |

### Layer 1: background
- **Shape:** superellipse `|x|⁵ + |y|⁵ = 1`, scaled to fill the canvas. It is close to, but slightly rounder than, Apple's icon shape. Always copy the shape from the template rather than drawing it again.
- **Gradient:** linear, from the **top-left corner (0%, 0%)** to the point **35% across the bottom edge (35%, 100%)**.
  - The two colors come from each app's **base hue** and **base saturation**:
    - Effective saturation **S = base saturation × 0.55**
    - **Top color** = HSL(hue + 8, S, 63%)
    - **Bottom color** = HSL(hue − 8, S, 45%)
    - **Neutral apps** (base saturation under 20, e.g. Camera, Clock, Settings) use lightness **60% → 36%** instead.
  - Ready-made hex values for every starter app are in section 6.

### Layer 2: highlight
- The same squircle, filled with a **vertical** linear gradient:
  - white at **22% opacity** at the top (0%)
  - white at **0% opacity** at half height (50%)
  - nothing below that
- Identical on every icon. Never recolor it.

### Layer 3: symbol
- Drawn on a **24 × 24 grid**, then placed into the 54 × 54 symbol box (scale ×2.25, offset 23, 23).
- **Stroke only:** white `#FFFFFF`, width **2.0** grid units, **round caps**, **round joins**, **no fill**.
- **Dots** (eyes, the Instagram lens dot): a zero-length line with a round cap (`M x y h0` in SVG). This keeps them stroke-only and the same weight.
- **Letters** (Facebook f, Netflix N, LinkedIn in…): drawn as strokes, never typed in a font.

### Keylines (sizing shapes, on the guides layer)
Keylines make different symbols *look* the same size. Pick the keyline that matches the symbol's overall shape:

| Keyline | Grid position | Use for |
|---|---|---|
| Live area (dashed) | 2 → 22, 20 × 20 | Nothing may cross it |
| Circle | center 12, 12, r = 9 | Round symbols (clock, Spotify, Pinterest) |
| Square | 3 → 21, 18 × 18, corner r 2.5 | Square symbols (Instagram, gear) |
| Portrait rectangle | 14 × 18 (x 5 → 19) | Tall symbols (notes, calculator) |
| Landscape rectangle | 18 × 14 (y 5 → 19) | Wide symbols (mail, camera, YouTube) |

Note that the stroke is centered on the path, so a circle drawn at r = 9 reaches r = 10 on its outer edge, which touches the live area. That is intended.

### Symbol drawing rules
1. **Simple:** at most about 3 shapes. The symbol shows at about 48 dp on a phone.
2. **Gaps:** keep at least **1.5 grid units** between parallel strokes, or they merge into one blob at small sizes.
3. **Corners:** rectangles get corner radius **2.5**. Small inner shapes get **1–2**.
4. **Center by eye:** center the symbol optically, not mathematically. A play triangle, for example, sits about 0.5 unit right of center.
5. **Brand apps:** draw a **simplified version of the app's own mark**, from scratch, in this line style. Never trace or import the real logo file, and never copy its exact proportions or colors. The base hue only nods to the brand color.

---

## 3. Software

All four apps below open and export SVG. Pick one.

| Software | Price | Platforms | Best for |
|---|---|---|---|
| **Inkscape** 1.x | Free, open source | Windows, macOS, Linux | Route A. Its native file format is SVG, so the template works with no conversion |
| **Figma** | Free plan | Browser, desktop app | Both routes. Easy grid and exports |
| **Affinity by Canva** | Free with a Canva account (AI tools need Canva Premium) | Windows, macOS (iPad: see note) | Both routes. Uses its Vector (former Designer) mode |
| **Adobe Illustrator** | Paid subscription | Windows, macOS | Both routes |

### 3a. Inkscape (Route A)
1. **File → Open** `templates/pixsoft-symbol-template.svg`. The document is 24 × 24 px, so **1 px = 1 grid unit**. Zoom to fit with **5**.
2. Open the **Layers and Objects** panel (**Ctrl+Shift+L**). Draw only on the **2 Symbol** layer. The guides layer is locked.
3. Draw with the **Pen/Bézier** tool (**B**), plus **Rectangle** (**R**) and **Ellipse** (**E**) for basic shapes.
4. **Object → Fill and Stroke** (**Ctrl+Shift+F**):
   - Fill: **none (X)**
   - Stroke paint: **#FFFFFF**
   - Stroke style: width **2 px**, **round** join, **round** cap
5. Turn on **snapping** (**%**) and the grid (**#**). Set the grid spacing to 1 px under **File → Document Properties** (**Ctrl+Shift+D**) → **Grids**, so points land on the grid.
6. When done, delete layers **0 Preview background** and **1 Guides**.
7. **File → Save As… → Plain SVG**, named `<drawable>.svg` (for example `youtube.svg`), into `icons/symbols/`.
8. **Do not** use **Path → Stroke to Path**. The generator needs real strokes.
9. If the build says a **transform resizes the symbol**, you scaled a group. Select all and **Object → Ungroup** (**Ctrl+Shift+G**), then reset the stroke width to 2 and save again.

### 3b. Figma (Route A or B)
1. Drag the template SVG onto the canvas. Figma imports it as a frame, with each layer as a group.
2. **Route A:** use the symbol template. Its frame is 24 × 24, so set strokes to **2**, **Round** cap and **Round** join in the stroke settings. Then:
   - Delete the **0 Preview background** and **1 Guides** layers.
   - Select the **frame** (not the layer, so the file keeps the 24 × 24 size) → right-click → **Copy/Paste as → Copy as SVG**.
   - Paste into a text editor.
   - Save as `<drawable>.svg`. Figma's frame clipping is removed automatically.
3. **Route B:** use the icon template. Its frame is 100 × 100.
   - Edit the background gradient stops with the app's top and bottom colors (section 6).
   - Draw the symbol at **4.5** stroke inside the symbol box. Alternatively, draw at 24 px with a 2 stroke and enlarge it with the **Scale tool (K)** to 225%. The Scale tool scales strokes too.
   - Hide **4 Guides**.
   - Select the frame → **Export** → **PNG**, size **192w** → name it `<drawable>.png`.
4. **Figma's own squircle** (rectangle + corner smoothing "iOS" 60%) is close but not identical to n = 5. Keep the template's shape.

### 3c. Affinity by Canva (Route A or B)
1. **File → Open** the template SVG. Work in **Vector** mode.
2. Set strokes in the **Stroke** panel: width **2 pt** on the 24-unit symbol template (or **4.5** on the 100-unit icon template), **round cap**, **round join**.
3. Turn on **View → Show Grid** with a spacing of 1 unit on the symbol template.
4. **Route A:** delete the guides and preview layers, then **File → Export → SVG** with *Flatten transforms* on. Keep strokes; don't convert them to curves.
5. **Route B:** hide guides, then **File → Export → PNG**, 192 × 192 px, transparent background.

### 3d. Adobe Illustrator (Route A or B)
1. **File → Open** the template SVG. Layers appear in the **Layers** panel. Lock the guides layer.
2. **Stroke** panel: weight **2 px** (symbol template), **Round Cap**, **Round Join**, **Align stroke to center**.
3. **Route A:** delete the guides and preview layers, then **File → Export → Export As… → SVG** with Styling: *Presentation Attributes*. Don't outline strokes.
4. **Route B:** hide guides, then **File → Export → Export for Screens** → PNG at **192 × 192 px**.

---

## 4. Adding a finished icon to the pack

1. Save the file:
   - Route A: `icons/symbols/<drawable>.svg`
   - Route B: `icons/manual/<drawable>.png`
2. Add the app to `icons/icons.toml`:
   ```toml
   [[icon]]
   drawable = "youtube"          # lowercase letters, digits, underscores; must start with a letter
   label = "YouTube"
   category = "Google"
   hue = 2
   sat = 90
   components = ["ComponentInfo{com.google.android.youtube/com.google.android.youtube.app.honeycomb.Shell$HomeActivity}"]
   ```
3. Run `python -m generator build`. It does the rest:
   - draws the icon (Route A) or copies your PNG (Route B)
   - updates `appfilter.xml` and `drawable.xml`
   - refreshes the preview sheet `build/contact-sheet.html`
4. Check the preview sheet next to its neighbors (section 7).
5. Build the APK as described in the README.

### Finding an app's component name
This is the `package/activity` pair that launchers match on. Any one of these works:
- **In Pixsoft itself:** open the app → **Request** tab, tick the apps that are missing icons, and send the request. The email lists each app's exact component line.
- **With a computer and USB debugging:** `adb shell cmd package resolve-activity --brief -c android.intent.category.LAUNCHER <package.name>` prints the `package/activity` pair on its last line.
- A component line in `icons.toml` is written as `ComponentInfo{package/activity}`.

---

## 5. Naming rules
- Drawable names use lowercase letters, digits and underscores only, and start with a letter (an Android resource rule). Examples: `youtube_music`, `play_store`.
- One file per drawable name. Several apps may share one drawable, for example the stock Gallery and Google Photos both use `photos`. To do that, list more than one component line.

---

## 6. Starter set: the layout of each icon

The table below gives everything needed to build each of the 45 starter icons. Hue and saturation are the inputs. The top and bottom colors are already computed for Route B. The symbol column is the brief for the drawing.

| Drawable name | App | Category | Hue | Sat | Top color | Bottom color | Symbol |
|---|---|---|---|---|---|---|---|
| `phone` | Phone | System | 142 | 70 | `#7CC5A1` | `#479F5B` | Handset, tilted, earpiece top-left |
| `messages` | Messages | System | 212 | 95 | `#6F90D2` | `#377FAF` | Rounded-rectangle speech bubble, tail bottom-left |
| `contacts` | Contacts | System | 28 | 80 | `#CAA977` | `#A56240` | Person: head circle r≈3.5 over a shoulders arc |
| `camera` | Camera | System | 230 | 10 | `#93949F` | `#575A61` | Camera body (18×14 rect, raised bump on top) + lens circle r≈3.6 |
| `calendar` | Calendar | System | 4 | 85 | `#CD8675` | `#A83D44` | Page (17×16 rect), two binder rings on top, a 3×2 grid of dots (no date number) |
| `clock` | Clock | System | 250 | 12 | `#9692A0` | `#565662` | Circle r≈8.6, hands at 12 and 2 |
| `calculator` | Calculator | System | 30 | 14 | `#A19B91` | `#635A55` | Portrait rect 14×18; plus, minus, times and equals marks in a 2×2 layout |
| `settings` | Settings | System | 225 | 8 | `#95969D` | `#585B60` | Gear: ring r≈6.6 with 8 short teeth, inner circle r≈2.6 |
| `files` | Files | System | 210 | 60 | `#8298C0` | `#4D7D99` | Folder: rect with a tab on the top-left |
| `weather` | Weather | System | 200 | 90 | `#72A4CF` | `#3A95AC` | Small sun (circle + 4 rays) behind a cloud |
| `recorder` | Recorder | System | 355 | 75 | `#C87E7A` | `#A24358` | Microphone capsule + stand arc + base line |
| `chrome` | Chrome | Google | 210 | 80 | `#7796CA` | `#4080A5` | Ring r≈9, inner circle r≈3.5, three short lines from inner circle out to the ring (Y-shaped spokes) |
| `gmail` | Gmail | Google | 4 | 80 | `#CA8877` | `#A54047` | Envelope 18×14 whose flap lines form an M |
| `maps` | Maps | Google | 168 | 70 | `#7CC5C0` | `#479F81` | Map pin (teardrop) with a circle inside |
| `play_store` | Play Store | Google | 150 | 70 | `#7CC5AA` | `#479F67` | Rounded play triangle (outline), pointing right |
| `photos` | Photos | Google | 32 | 95 | `#D2B16F` | `#AF6737` | Pinwheel: four rounded petals around the center |
| `youtube` | YouTube | Google | 2 | 90 | `#CF8272` | `#AC3A45` | Wide rounded rectangle 18×13, play triangle inside |
| `youtube_music` | YouTube Music | Google | 348 | 85 | `#CD757A` | `#A83D61` | Circle ring r≈9 with a play triangle inside |
| `google` | Google | Google | 220 | 80 | `#7788CA` | `#406FA5` | Open 'G': three-quarter circle arc r≈8 with a horizontal bar into the middle |
| `gemini` | Gemini | Google | 260 | 70 | `#9E7CC5` | `#58479F` | Four-point sparkle star with concave sides |
| `drive` | Drive | Google | 45 | 90 | `#CFC472` | `#AC803A` | Rounded triangle outline, flat bottom |
| `keep` | Keep Notes | Google | 46 | 100 | `#D5CA6D` | `#B28434` | Lightbulb: round bulb + two short base lines |
| `whatsapp` | WhatsApp | Social | 150 | 65 | `#7FC2AA` | `#4A9C68` | Round speech bubble, tail bottom-left, small handset inside |
| `telegram` | Telegram | Social | 200 | 80 | `#77A3CA` | `#4091A5` | Paper plane pointing up-right |
| `signal` | Signal | Social | 214 | 80 | `#7790CA` | `#4079A5` | Round speech bubble, tail bottom-left, drawn as a dashed ring (only exception to solid lines) |
| `messenger` | Messenger | Social | 265 | 80 | `#A577CA` | `#5D40A5` | Round speech bubble, tail bottom-left, lightning zig-zag inside |
| `instagram` | Instagram | Social | 330 | 80 | `#CA7796` | `#A54080` | Camera outline: rounded square 18×18 (rx 5), lens circle r≈4.2, dot top-right |
| `facebook` | Facebook | Social | 220 | 75 | `#7A89C8` | `#4370A2` | Lowercase 'f' drawn with two strokes (hooked stem + crossbar) |
| `x` | X | Social | 0 | 0 | `#999999` | `#5C5C5C` | Two crossing diagonal strokes (an X) |
| `reddit` | Reddit | Social | 16 | 100 | `#D5966D` | `#B24434` | Alien head: wide ellipse face, two eye dots, antenna with a ball |
| `discord` | Discord | Social | 235 | 86 | `#7874CD` | `#3C54A9` | Controller-shaped face outline with two eye dots |
| `snapchat` | Snapchat | Social | 56 | 100 | `#CED56D` | `#B29934` | Ghost outline with wavy bottom |
| `tiktok` | TikTok | Social | 345 | 15 | `#A19193` | `#63545A` | Musical note shaped like a 'd' with a hook at the top right |
| `pinterest` | Pinterest | Social | 338 | 80 | `#CA778B` | `#A54073` | Letter 'P' inside a circle r≈9; the P's stem extends below the bowl |
| `linkedin` | LinkedIn | Social | 201 | 75 | `#7AA2C8` | `#438EA2` | Letters 'in' drawn as strokes: dot + stem for i, stem + arch for n |
| `spotify` | Spotify | Media | 141 | 73 | `#7BC79F` | `#45A159` | Circle r≈9 with three stacked arcs inside, shortest at the bottom |
| `netflix` | Netflix | Media | 357 | 90 | `#CF7A72` | `#AC3A4F` | Letter 'N' from three strokes |
| `twitch` | Twitch | Media | 264 | 80 | `#A377CA` | `#5B40A5` | Speech box with a notch bottom-left, two short vertical lines inside |
| `amazon` | Amazon | Shopping & money | 30 | 100 | `#D5AE6D` | `#B26234` | Smile arc with an arrowhead on the right end, under a small box outline |
| `paypal` | PayPal | Shopping & money | 215 | 80 | `#778FCA` | `#4078A5` | Letter 'P' with a second, offset P behind it (two strokes) |
| `uber` | Uber | Shopping & money | 200 | 12 | `#9299A0` | `#565F62` | Letter 'U' (single stroke) |
| `outlook` | Outlook | Productivity | 210 | 90 | `#7294CF` | `#3A82AC` | Envelope with a ring on its left half |
| `slack` | Slack | Productivity | 330 | 45 | `#B8899A` | `#8F567A` | Hash '#' made of four rounded strokes |
| `zoom` | Zoom | Productivity | 222 | 90 | `#7282CF` | `#3A6BAC` | Video camera: rounded body + side triangle lens |
| `duolingo` | Duolingo | Productivity | 100 | 80 | `#88CA77` | `#6FA540` | Owl face: two large eye circles + small beak triangle |

**About the near-matching colors:** apps in different categories that share a hue (e.g. Chrome and Outlook) are told apart by their symbol. Within a category, keep hues at least about 10° apart.

**About contrast:** white on the light top of yellow and green icons (Snapchat, Keep, Drive, Maps, Spotify) is the weakest spot of the style. Check those on the preview sheet and simplify the symbol before you change the colors.

---

## 7. Quality checklist (for every new icon)

- [ ] The symbol stays inside the 20 × 20 live area and matches its keyline.
- [ ] Every line is a 2.0 stroke with round caps and joins. No fills, no outlined strokes.
- [ ] No gap between strokes is smaller than 1.5 units.
- [ ] At 48 px (the preview sheet's small row), the symbol still reads as what it is.
- [ ] Next to its neighbors, it looks the same visual size and weight.
- [ ] Brand apps are recognizable, but redrawn from scratch: no traced or imported logo.
- [ ] File name = drawable name and follows the naming rules.
- [ ] No hidden layers, guide shapes or resized groups left in the file. The build rejects scaled or skewed transforms and anything outside the 24 × 24 grid, and ignores hidden layers, opacity and CSS.

---

## Sources
- CandyBar sample icon pack: 192 × 192 px icons in `res/drawable-nodpi`, `appfilter.xml` and `drawable.xml` in `res/xml` ([zixpo/candybar-sample](https://github.com/zixpo/candybar-sample), checked 2026-12-20 at commit `3bf109c`).
- Figma's "iOS" corner smoothing is 60% ([Figma help: adjust corner radius and smoothing](https://help.figma.com/hc/en-us/articles/360050986854); [Figma plugin API: cornerSmoothing](https://developers.figma.com/docs/plugins/api/properties/nodes-cornersmoothing)).
- Affinity by Canva is free, combining Photo, Designer and Publisher, with AI features needing Canva Premium ([TechRadar](https://www.techradar.com/pro/software-services/affinity-takes-on-adobe-in-the-best-way-possible-by-making-all-its-software-free-for-everyone); [MacRumors](https://www.macrumors.com/2025/10/31/canva-relaunches-affinity-free-app/); [TidBITS](https://tidbits.com/2025/10/31/canvas-affinity-combines-photo-designer-and-publisher-into-one-free-app/)). iPad availability was unclear in the coverage found.
