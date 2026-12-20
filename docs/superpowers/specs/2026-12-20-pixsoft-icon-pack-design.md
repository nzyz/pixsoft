# Pixsoft icon pack: design

Date: 2026-12-20
Status: draft, awaiting owner approval

## 1. Intent

The owner wants an Android icon pack whose look is a hybrid of iOS and stock Pixel app icons. It is built for the owner's own phone first, and is meant to be published on the Google Play Store later. The first version must already be structured as the Store app, so that "going public" means adding icons and Store listing work, not rebuilding.

## 2. Goals, non-goals, anti-goals

**Goals**
- One consistent visual style across every icon (the chosen "A2" style, section 4).
- Installable APK the owner can sideload and apply in a launcher that supports icon packs.
- Built on the CandyBar dashboard so the app has an icon browser, apply-to-launcher, icon requests and wallpapers from day one.
- Icons generated from a single style definition, so a global tweak (color strength, line weight, highlight) regenerates the whole pack.
- Adding an app = adding one symbol file + one line of config.

**Non-goals (for this first version)**
- Full coverage of popular apps (hundreds of icons). That comes before the Store release, not now.
- Play Store listing, store graphics, release signing on Google Play, monetization.
- Android 13+ "themed" monochrome icons.
- Wallpapers content (the feature stays available in CandyBar, but no wallpapers are made now).

**Anti-goals (failure even if it technically works)**
- Icons that look inconsistent with each other (different weights, sizes, shapes, gradient directions).
- Copying Apple's, Google's or any brand's actual icon artwork. No logo files are copied.
- A pack that is painful to extend: icons hand-edited one at a time in a drawing tool with no shared style source.

## 3. Constraints

- **Launcher (decided by the owner):** the owner uses **Lawnchair**, which supports icon packs. Lawnchair is the target launcher for testing. Check its icon-shape and "adapt/wrap icons" settings, and document the settings that keep the pack's own squircle intact (no extra mask, no shrinking onto a second background). Other icon-pack launchers (Nova, Niagara, Smart Launcher) should work but are not tested now. The stock Pixel Launcher does not support icon packs.
- **Play Store identity is permanent:** the app's package name and its signing key cannot change after first Store publish. Pick the package name before the first build that will ever be distributed, and keep the signing key safe.
- **Environment:** the build runs in a Linux cloud container with Java and Gradle installed but no Android SDK; the Android SDK command-line tools must be installed there. The APK is delivered to the owner as a file; they sideload it.
- **Mapping:** launchers match icons to apps through `appfilter.xml` entries of the form `ComponentInfo{package/activity}`. Correct component names are required per app.

## 4. The look (decided by the owner): style "A2"

Reference rendering: `docs/mockups/icon-styles-v2.html`, panel **A2** ("Squircle, more muted"). That file is the visual source of truth; the numbers below are taken from it.

All coordinates are on a 100 × 100 canvas.

- **Shape:** superellipse ("squircle"), exponent n = 5, filling the full canvas (radius 50, centred at 50,50).
- **Background gradient:** linear, from (0,0) to (0.35,1) in object-bounding-box units (top to bottom, slightly diagonal).
  - Each app has a base hue `h` and base saturation `s`.
  - Effective saturation `S = s × 0.55` (the "more muted" level).
  - Top stop: `hsl(h + 8, S, 63%)`; bottom stop: `hsl(h − 8, S, 45%)`.
  - Neutral apps (base `s < 20`, e.g. Camera, Clock, Settings): top lightness 60%, bottom 36%.
- **Highlight:** the same squircle filled with a vertical white gradient, opacity 0.22 at the top fading to 0 at 50% height.
- **Symbol:** white (`#fff`), drawn as rounded line art on a 24 × 24 grid, stroke width 2.0 (grid units), round caps and joins, no fill (small text such as the calendar date is filled white). The 24-unit grid is placed with an inset of 23 on each side of the 100 canvas (symbol area 54 × 54).
- **Base colors used in the mockup** (hue, saturation): Phone 142/70, Messages 212/95, Camera 230/10, Photos 32/95, Mail 218/85, Maps 168/70, Music 348/90, Calendar 4/85, Clock 250/12, Weather 200/90, Notes 46/100, Settings 225/8. Other apps pick a base hue close to their brand's recognizable color.
- **Brand apps (decided by the owner): simplified brand marks.** Third-party apps (YouTube, WhatsApp, Instagram, Spotify…) get a simplified version of their own recognizable mark, redrawn from scratch as white line art under the same rules, on a gradient in the brand's hue. The goal is recognition at a glance. Generic stand-in symbols are not used for brand apps.
- **Mockup symbols are placeholders.** They set the style (weight, roundness, simplicity) but are expected to be refined.

## 5. Approaches considered

1. **CandyBar dashboard (chosen by the owner).** Open-source icon pack dashboard still used by live packs in 2026 (e.g. Appstract on F-Droid is built on a maintained CandyBar fork). Provides icon browser, apply-to-launcher, icon requests, wallpapers. Larger setup and slower first build, but the personal build is already the Store app.
2. **Bare-bones icon pack APK.** Only manifest + `appfilter.xml` + drawables, no UI. Fastest to the phone, but would need moving into a dashboard before the Store. Not chosen because the Store is the goal.
3. **Blueprint and other older dashboards.** Dropped: their maintenance status in 2026 could not be confirmed.

## 6. How it gets made (calls made so far)

These are the design author's calls, made on the owner's behalf because the owner talked about outcomes, not tooling. The owner can override any of them.

- **Style-driven generation:** a script (language left to the builder) reads a per-app config (symbol file, hue, saturation, component names) plus the global A2 parameters and renders every icon. No icon is hand-drawn as a finished image.
- **Symbols as SVG files** on the 24-unit grid, one per app, stroke-only, so they inherit the global stroke width.
- **Generated outputs** go into the CandyBar project in whatever format and size CandyBar documents for icons, along with the files it needs to list and map them (e.g. `appfilter.xml`, and the companion files CandyBar's docs call for).
- **A contact sheet:** the generator also outputs an HTML/PNG preview of all icons on a phone-like grid, used to check consistency before building the APK.
- **Unthemed apps:** use the icon pack's "icon back" fallback so apps without a custom icon are shrunk onto a neutral A2 squircle (Clock/Settings-style neutral gradient). Launcher support for this varies; it is a nice-to-have, not a requirement.
- **Starter set:** roughly 40 common apps (dialer, messages, camera, gallery, mail, maps, browser, music, calendar, clock, weather, notes, settings, Play Store, YouTube, popular messaging/social/media apps), using component names that ship on typical Pixel phones and popular Play Store apps.
- **Collecting the owner's own apps:** after the first install, the owner uses CandyBar's built-in icon request feature to export the list of their unthemed apps with component names; those become the next batch.
- **Builds:** debug APK for personal use first. A release signing key is created once and stored outside the container before anything is shared.

## 7. Left to the builder

- Which CandyBar fork and version to base on (must be maintained and build with current Android tooling).
- Generator language and libraries; rendering pipeline from SVG to the icon format CandyBar needs.
- Exact symbol drawings for each app, within the A2 rules.
- Exact component names for the starter set.
- Project layout, build scripts and how the APK is handed over.

## 8. Name

- **Pack name: Pixsoft**, chosen by the owner (Pixel + soft, muted color).
- **Package name: `dev.pixsoft.icons`.** Used for the personal builds. It must be confirmed (or changed) before the APK is shared with anyone else, because it becomes permanent on the Play Store.
- The owner keeps using one personal signing key from the first build, so updates install over each other.
