# Phial Design Language

Phial is a lightweight Windows clip recorder built around a single physical metaphor: **a faceted obsidian-and-sapphire glass phial holding luminous starlight elixir** (with live switching to **Elderbloom**, **Cloud**, **Séance**, **Flashpoint**, **Rimebound**, **Liberty**, the light **Watchpoint** and classic crimson **Vial**).

Every surface, control, and accent should feel carved from dark celestial glass with burnished antique-gold rims—restrained, legible, and completely still when untouched.

---

## 1. Core Principles

- **Materiality over icons**: Express Phial's magic through **layered obsidian glass, the real swirling `ASTRAL` nebula texture, specular upper-edge light, and color temperature**—never by pasting decorative star glyphs, potion cartoons, or ornamental brackets onto flat boxes.
- **Cut glass, not flat cards**: Panels and buttons are dark glass that catch subtle light along their upper beveled edge (`edge()`, `glass_rim`).
- **Elixir only on what matters**: Active states, filled progress, recordings in progress, and primary actions fill with luminous textured **Astral** sapphire energy (`ASTRAL` texture from `tools/skin.py` + dark scrim so white text stays crisp). Everything idle stays dark obsidian glass.
- **Burnished gold is the clasp**: Interactive buttons, trim grips, win accents, and subtle hairline highlights use warm antique starlight gold (`#e0c284` / `#f0cd86`) rather than harsh neon cyan or flat gray borders.
- **Clean modern sans UI typography**: Keep the in-app UI strictly in crisp system sans (`Segoe UI Variable` / `Segoe UI`, tabular numerals for timestamps and sizes, clean weight hierarchy). Reserve editorial serif strictly for external hero/marketing wordmarks, never inside app controls or cards.
- **Tight glow, never wide halos**: Light falls off quickly (`REACH = 8` px in `library/skin.blood`). Wide radial glows band on 8-bit displays and look cheap.
- **Zero idle motion**: Nothing pulses, breathes, or animates by itself. An untouched window is never redrawn.
- **No layout shift**: Pages and controls reserve their space up front so dragging trim handles or loading thumbnails never moves elements under the pointer.

---

## 2. Color Tokens

### Astral (Default)

| Role | Hex / Alpha | Usage |
| --- | --- | --- |
| Window backdrop | `#060912` (top dusk `#0d1428`) | Main canvas and title bar |
| Glass surface | `#0f1629` · border `#b0ceff` @ 17% | Settings cards, bands, glass containers |
| Interactive key (`key_glass`) | `#16213d` (hover `#22345e`, press `#0c1324`) | Buttons, controls, steppers |
| Interactive key rim | `#e0c284` @ 28% (hover `#ebd29a` @ 54%) | Burnished antique-gold hairline border |
| Upper-edge sheen (`edge`) | `#e8d09a` @ 30% | 1 px top highlight on sheets and popovers |
| Etched groove (`groove`) | `#04060c` → `#0d1426` · border `#223055` | Recessed tracks: timeline, sliders, chip trays |
| Primary accent / elixir | `#4c7dff` / `#163894` + `ASTRAL` texture | Active toggles, primary CTA, played timeline, kills |
| Tight accent bloom (`halo`) | `#6b9aff` (8 px falloff) | Active/primary buttons and selected cards only |
| Starlight gold | `#f0cd86` / `#e8a838` / `#ffc24d` | Wins, Baron/objectives, manual bookmarks, voice waveform, disk floor |
| Text hierarchy | `#eef3fc` / `#9eb0cf` / `#6e80a3` | Primary / muted / subtle |
| Danger / error | `#ff8078` | Delete actions, error notices, hotkey conflicts |
| Reactions | `#ff7a90` | Laughter & excitement timeline marks |
| Pearl bead (`bead`) | `#fffaf0` → `#b0b8cc` | Slider thumbs and switch toggles |

### Elderbloom and Cloud

- Elderbloom uses pine glass (`#05110e`, `#102921`), brass rims (`#d8b879`) and green sap (`#7ecf69`). Gold pollen rises among fern fronds during playback.
- Cloud uses cool glass (`#0a101e`, `#212b42`), silver rims (`#d4dfef`) and white milk (`#d4e3fa`). Use dark ink on milk, including the played waveform, and light ink on unplayed glass. Keep the milk free of lilac.
- Both follow Astral's playback clock and use its chimes. Each has its own header, window and tray bottle. Only the current theme needs timeline images.

### Liberty

Use black and charcoal surfaces, fine neutral borders and square keys with a 2 px radius. Selected tabs use bold amber lettering. Primary actions use dark lettering on solid amber (#ffb022). Keep the waveform white and the voice track amber. The street map scrolls with playback and freezes on pause. Use the same map in the Appearance sample and keep the controls free of texture and glow.

### Watchpoint

The light theme, after the menus of hero shooters. It has none of their names, logos or art.

- Backdrop `#fbfdff` to `#e6edf6`, white panes and keys with `#c3d0e2` hairlines and a 4 px radius, ink `#14213a`. Small words are `#34455f` and `#43546f`: dark letters look thinner than light ones, so they are darker than the numbers ask for. No glow, no texture in controls.
- One orange (`#cb4708`, white on it) for what matters most, and a brighter one (`#f06414`) for the trim grips and the edge of what is pointed at. Blue (`#0160ae`) is for what is on, with a cyan line (`#19e9ff`) at its foot. Selected tabs are leaning plates of that blue.
- The timeline is drawn, not laid with a picture (`library/facets.blood`): large triangles drift to the left over royal blue at 4 to 9 points a second of the clip's time, with a few loose squares and the cyan edge. Behind the needle solid facets go from orange through coral and violet back to blue, so the two never mix to brown. What is ahead is the same wall under a pale veil. A pause freezes it.
- The sound is white with a fine shadow where it was played and ink where it was not, in the middle of the bar. Each bar changes over 7 px as the needle passes.
- What is said on a picture, and full screen, is light on navy (`Skin.Night`), as a light bar over a game would dazzle.
- Words keep a contrast of 4.5 on every ground they stand on. A test in `skin.blood` holds them to it.

### Séance, Flashpoint and Rimebound

- Séance is occult noir: green glass (`#061314`, `#122d29`), brass rims (`#e7c081`) and ectoplasm (`#4cc797`). Seals and a blinking eye hang in halftone smoke over a skyline with amber windows. The waveform sits higher here, so the rooftops show. Buttons hold only the smoke.
- Flashpoint is graphite (`#101112`, `#242426`), copper rims (`#edaa65`) and ember (`#ef7928`). A few small sparks rise from lower left to upper right through the smoke. No single bright source travels through it.
- Rimebound is deep blue glass (`#080f19`, `#14263b`), pale steel rims (`#bbdaee`) and ice (`#62b1ec`). The ice and its soft, faded cracks stand still. Only a faint reflection moves.
- Their glass is mixed from Astral's by lightness (`brewed` in `library/skin.blood`): gold becomes the theme's metal, greys stay grey. A new theme like these needs six colours in `BREWS`, a loop, a fill and a bottle.

### Preview

Settings > Appearance shows the picked theme on a sample clip: a card, a key of every kind, a keycap, a switch, a slider, and the timeline with its marks, sound and elixir. It uses the real components, so a change to one shows there too. When a new kind of control is added to Phial, consider whether it belongs in the preview.

### Classic Vial

Preserves the original dark crimson glass aesthetic (`Skin.Vial` in `library/skin.blood`):
- Backdrop `#0b0708` (top dusk `#1b0b0e`), surface `#1b1113`, border `#38262a`.
- Interactive key `#271619` with warm rose-white rim `#ffc4bc` @ 22%.
- Active fills use the crimson `BLOOD` texture (`#8c0a18` / `#d61f2c`) with `#e8202e` tight bloom.
- Every new UI element must read from `Skin` / `look()` / helper functions in `library/skin.blood` so Astral and Vial stay first-class and switch instantaneously.

---

## 3. Signature Visual Motifs

- **The Vessel Timeline**: The clip scrubber is a recessed dark-glass tube (`TUBE_H = 40`, `TUBE_R = 10`) sealed by smoked gold-rimmed trim grips (`grip()`), filled up to the needle with Celestial Mist in Astral. The clouds and dust blend through a ten-second loop sampled from playback time. Pausing freezes the fill and seeking returns to the same frame. Classic Vial keeps its crimson flow. Both have dual-channel audio waveforms inside (cool ice-blue `#cee8ff` for Game, warm gold `#f4ce86` for Voice). Trim duration pills and hover scrub timecodes are quiet frosted dark-glass chips over a thin light-refraction slit.
- **One Bar (`library/top.blood`)**: Windows' title bar is gone. The 60 px header holds the crest (a 14 × 36 px cut of the bottle with its shadows lifted), the name on the page of clips from 900 px, a gold hairline, what the page says and offers, and the window's keys: minimize, maximize and close in one piece of cut glass with the same rim as other buttons. Pointed at, a key lights and its sign turns gold; only close turns red.
- **Beside the Picture**: The arrows to the clips beside an open one are dark round glass, 40 px, at the sides of the picture. They are only there while the pointer is on it, and in full screen with the controls. There is none where the list ends.
- **What Is Pointed At (`library/skim.blood`)**: A clip in the list shows the place under the pointer over a 3 px line in the accent, with the time in place of its other words. Above the timeline the same is a picture of at most 192 x 108 px with an 8 px radius, over the foot of the clip and with the time under it. It only appears once it is there.
- **Nothing but the Picture (`library/full.blood`)**: In full screen the clip lies on pure black. The timeline and playback controls are the same as on the page, over a night shade 148 px high at the bottom, and go with the pointer after 2.5 s. They stay while the clip is paused or the pointer rests on them.
- **Nocturnal Dusk Cards with Texture Shimmer (`library/match.blood`, `library/grid.blood`)**: Match and highlight cards fade smoothly into `#050812` with a faint whisper of the `ASTRAL` texture tucked inside the shadow and a 2 px tapered sapphire or starlight-gold edge line—zero extra decorative icons.
- **Tiered Timeline Marks (`library/signs.blood`)**: Visual weight matches moment importance (**Major** multikills/objectives/bookmarks/bosses > **Notable** kills/reactions > **Minor** routine assists/deaths/towers), across four user-selectable styles (`Constellation`, `Notches`, `Ribbons`, `Skyline`).
- **Shadowed Labels over Elixir**: White labels over bright Astral fills (`shadowed_label()`) carry a dark `#02040d` scrim and 1 px drop shadow so text stays readable over any part of the swirling texture.
- **Folded Lines (`fold_row`)**: A page of settings shows what most people change. The rest is under one 44 px line with its name, how it is set now in quiet words (`1080p · 60 fps · 15 Mbps · H.264`) and a small arrow. One lit choice per row, and few such rows on a page: many glowing choices at once look crowded.
- **The Control Is the Vessel**: Capacity and export states (like Discord's 10/50/100 MB cap) fill the **button's own glass interior** proportionally—warm champagne-gold glaze for instant lossless copy, real swirling `ASTRAL` texture for GPU compression, and calm gold-rimmed obsidian glass (`Discord | Frame 30 s`) that frames 30 seconds around the playhead when a recording is too long—keeping `Delete` as the only red control in the bar.

- **Lit, Not Glowing**: What is only switched on (Loop, Game, Voice, a speed other than 1×) is lit from within: a deep sapphire fill, a sapphire edge and a 14 × 2 px line at its foot, so it is told by more than colour. Things that belong together are words in one strip of glass. The textured fill with its glow is kept for the one thing that matters most: stopping a recording, or saving a trim.

- **Keys Say What They Do (`library/tips.blood`)**: When the pointer rests on a key for 450 ms, a 26 px label over it says what it does and, quieter, what does the same on the keyboard. It is below keys in the header, stays inside the window, and goes for good once anything is pressed. A key that is only a picture always has one (`face_button`); one with a word has one when the word leaves something out.
- **Where One Landed**: Going to the next big moment names it above the bar for 3 s, `3 kills at 12:31`, before the length of the trim is there again.

---

## 4. Layout & Ergonomics

- **Responsive widths (`760 px` min → `1080 px` vertical → `2560 px` ultrawide)**:
  - Never allow numeric readouts (timestamps, percentages, file sizes) to wrap vertically; measure and fix their width.
  - The keys under a clip (`library/controls.blood`) are one row, 24 px above the edge of the window. `fit_of` measures them and takes the first way that fits: a trim's keys beside the file's, in place of them, with fewer words, with pictures for the markers, loop and tracks, with pictures for the file too, and two rows at last. It counts the most each key can take and never looks at what is trimmed, so nothing moves while a grip is dragged.
- **League recordings** keep the summary at 64 px. Only confirmed augments add a 20 px row. Champion art fades into the left edge, timed items share one connected rail, and Details turn the band over: in the same place it shows only what its front leaves out, so nothing covers the picture. The band stays as high as it was when the recording was opened, also when results come later; those fade in once. Reserve icon slots before downloads finish. Augments show a 20 px icon and the name; its colour is the rarity. Items move closer together, down to 6 px, when names need the room, and where they still do not fit there are icons alone, with the name of the one pointed at. Runes are shown the same way in Details, and the main one is a 17 px icon beside the champion's name. What has no room for its name in Details shares a line of icons, so nothing is left out. An icon that cannot be had leaves no gap: a quiet dot parts that name from the one before.
- **Iconography**:
  - Faceted crystal phial (`assets/phial.ico`, `assets/render/astral-cutout.png`) for app, tray, and Stream Deck.
  - Crisp 1.5–2 px vector line art (`ui.canvas`) for game event glyphs and Windows `Segoe MDL2 Assets` (`ICONS`) for system controls.
- **Sound Design**:
  - Astral Starlight chimes (`assets/sounds/astral-*.wav`) pair crystalline harmonic bells with instant feedback before disk I/O begins; classic Vial chimes remain available when Vial theme is active.
