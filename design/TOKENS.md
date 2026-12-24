# Design tokens

Every colour, text size, weight, corner, spacing step and touch-target size in `design/prototype.html`, read from its CSS, with the value to use in Compose. The design is frozen: these are the prototype's values, not improved ones.

- **Kotlin:** `android/app/src/main/java/com/m57/hermescontrol/theme/TreehouseTokens.kt` holds the same values under the same names. It is a new file, **not compiled**. When it was written no draft used it; the match passes in `BUILD_QUEUE.md` are where the drafts start to.
- **Units:** one CSS pixel is one `dp`; a text size in pixels is the same number of `sp`. A line height written as a multiple (16px at 1.45) is given in `sp` (23.2).
- **Checked by** `test_design_tokens.py`: every value the prototype's CSS uses is in this file, and every row here is in the Kotlin with the same value. It cannot check the Kotlin builds or how anything looks on the Pixel.
- **The lighter green** Taylor chose on Dec 24 is what the prototype now carries and what is listed here (`design/NOTES.md` has the five values it replaced).

## Colours
| Token | Prototype | Compose | Used for |
|---|---|---|---|
| `Colors.behind` | `#10241c` | `Color(0xFF10241C)` | Behind the phone; the top strip |
| `Colors.page` | `#17342a` | `Color(0xFF17342A)` | Page background (`--bg`); dark text on light fills |
| `Colors.well` | `#1f4236` | `Color(0xFF1F4236)` | Bars, fields, the chat pill and stage cells inside cards |
| `Colors.card` | `#2e5142` | `Color(0xFF2E5142)` | Cards (`--card`); the scope switch; segment bar |
| `Colors.line` | `#476b59` | `Color(0xFF476B59)` | Divider lines and borders (`--line`) |
| `Colors.ink` | `#f7f1e5` | `Color(0xFFF7F1E5)` | Main text (`--ink`); the toast background |
| `Colors.dim` | `#afc4b6` | `Color(0xFFAFC4B6)` | Helper text, unselected chips and tabs (`--dim`) |
| `Colors.green` | `#a9cf83` | `Color(0xFFA9CF83)` | Button text and filled buttons, ticks, progress (`--green`) |
| `Colors.sage` | `#a9c4a4` | `Color(0xFFA9C4A4)` | Card labels; selected chip, segment and All (`--sage`) |
| `Colors.work` | `#8fc1ea` | `Color(0xFF8FC1EA)` | Work labels (`--work`) |
| `Colors.workFill` | `#2f6f9f` | `Color(0xFF2F6F9F)` | Work selected; my message to Punch; stage reached (`--workf`) |
| `Colors.personal` | `#c9a9ff` | `Color(0xFFC9A9FF)` | Personal labels; health bars (`--pers`) |
| `Colors.personalFill` | `#67527e` | `Color(0xFF67527E)` | Personal selected; my message to Caesar (`--persf`) |
| `Colors.gold` | `#e6bd69` | `Color(0xFFE6BD69)` | Current tab, warnings, focus ring, the routing box, next stage (`--gold`) |
| `Colors.red` | `#ffb3a5` | `Color(0xFFFFB3A5)` | Late or failed; the mic while recording (`--red`) |
| `Colors.onFill` | `#fff` | `Color(0xFFFFFFFF)` | Text on a work or personal fill (written `#fff`) |
| `Colors.sheet` | `#1b352b` | `Color(0xFF1B352B)` | Bottom sheet background |
| `Colors.pillButton` | `#22463a` | `Color(0xFF22463A)` | The round "+" button in the chat box |
| `Colors.navCurrent` | `#313e2a` | `Color(0xFF313E2A)` | Pill behind the current tab icon |
| `Colors.offline` | `#4a3a1c` | `Color(0xFF4A3A1C)` | Offline banner background |
| `Colors.onOffline` | `#ffe2a6` | `Color(0xFFFFE2A6)` | Offline banner text |
| `Colors.toastAction` | `#2b5a16` | `Color(0xFF2B5A16)` | The button on a toast |
| `Colors.scrim` | `#0009` | `Color(0x99000000)` | Behind an open sheet: black at 60% |

Not tokens of their own: a toast is `ink` with `page` text; a health ring is `red` under 40, `gold` under 67 and `green` from 67 up; a disabled button is at 45% (`Sizes.disabledAlpha`), and the "Now" bar of the week chart at 55% (`Sizes.nowBarAlpha`).

Picture only, not tokens: the drawing of a plate in the meal sheet uses `#8a6a4a`, `#7a5c3f`, `#5f4730`, `#f3eee2`, `#e4dccb`, `#ee8a62`, `#f9b595`, `#fffaf0`, `#5f9a4a`, `#8fc26f`. They belong to that one drawing.

## Text
The font is Roboto, which is the Pixel's own (`FontFamily.Default`). The prototype sets no letter spacing anywhere, so every style has `letterSpacing = 0.sp`.

| Token | Prototype | Compose | Used for |
|---|---|---|---|
| `Type.body` | `16px`, weight 400, line 1.45 | `16.sp`, `FontWeight.Normal`, line `23.2.sp` | Everything not listed below (`body`) |
| `Type.title` | `26px`, weight 700, line 1.15 | `26.sp`, `FontWeight.Bold`, line `29.9.sp` | Page title (`h1`) |
| `Type.cardTitle` | `17px`, weight 700, line 1.45 | `17.sp`, `FontWeight.Bold`, line `24.65.sp` | Card and section headings (`h2`) |
| `Type.sheetTitle` | `21px`, weight 700, line 1.45 | `21.sp`, `FontWeight.Bold`, line `30.45.sp` | Heading of a bottom sheet (`#sheet h2`) |
| `Type.button` | `16px`, weight 500, line 1.45 | `16.sp`, `FontWeight.Medium`, line `23.2.sp` | Buttons, chips, the scope switch, segments; the bold line of a row (`.btn`, `.chip`, `.it b`) |
| `Type.strong` | `16px`, weight 700, line 1.45 | `16.sp`, `FontWeight.Bold`, line `23.2.sp` | The next stage in a stage list; the button on a toast |
| `Type.small` | `14px`, weight 400, line 1.45 | `14.sp`, `FontWeight.Normal`, line `20.3.sp` | Helper lines, warnings, late lines, the offline banner, health rows (`.dim`, `.warn`, `.red`) |
| `Type.label` | `14px`, weight 500, line 1.45 | `14.sp`, `FontWeight.Medium`, line `20.3.sp` | The coloured label at the top of a card (`.lab`) |
| `Type.caption` | `13px`, weight 400, line 1.45 | `13.sp`, `FontWeight.Normal`, line `18.85.sp` | Top strip, message status, week letters, tags (`#strip`, `.st`, `.tag`) |
| `Type.navLabel` | `13px`, weight 500, line 1.45 | `13.sp`, `FontWeight.Medium`, line `18.85.sp` | Words under the five tab icons (`#nav button`) |
| `Type.stageLabel` | `13px`, weight 400, line 1.15 | `13.sp`, `FontWeight.Normal`, line `14.95.sp` | Stage name in a Pipeline cell (`.fun button`) |
| `Type.stageCount` | `20px`, weight 700, line 1.3 | `20.sp`, `FontWeight.Bold`, line `26.sp` | Number in a Pipeline cell (`.fun b`) |
| `Type.ringNumber` | `21px`, weight 700, line 1.45 | `21.sp`, `FontWeight.Bold`, line `30.45.sp` | Number inside a health ring (`.rings text`) |
| `Type.stepper` | `22px`, weight 400, line 1.45 | `22.sp`, `FontWeight.Normal`, line `31.9.sp` | Plus and minus on a stepper (`.step button`) |
| `Type.bigNumber` | `34px`, weight 700, line 1.1 | `34.sp`, `FontWeight.Bold`, line `37.4.sp` | A large figure (`.big`) |

Three weights only: 400 (`FontWeight.Normal`), 500 (`FontWeight.Medium`) and 700 (`FontWeight.Bold`). A crossed-out finished item keeps its style and turns `dim`.

## Corners
| Token | Prototype | Compose | Used for |
|---|---|---|---|
| `Radius.marker` | `2px` | `2.dp` | The usual-value marker on a health bar; the foot of a week bar |
| `Radius.bar` | `4px` | `4.dp` | Progress bars and stage bars |
| `Radius.meter` | `5px` | `5.dp` | Health meter; the top of a week bar |
| `Radius.check` | `7px` | `7.dp` | Tick box |
| `Radius.tag` | `10px` | `10.dp` | Tags; Pipeline stage cells |
| `Radius.button` | `12px` | `12.dp` | Buttons |
| `Radius.field` | `14px` | `14.dp` | Text fields, segment bar, mic button, toast |
| `Radius.box` | `16px` | `16.dp` | The routing box; pictures |
| `Radius.card` | `18px` | `18.dp` | Cards, chat messages, the pill behind a tab icon |
| `Radius.chip` | `22px` | `22.dp` | Filter chips |
| `Radius.sheet` | `24px` | `24.dp` | Top corners of a bottom sheet; the scope switch |
| `Radius.pill` | `30px` | `30.dp` | The chat box |
| `Radius.round` | `50%` | `CircleShape` | Icon buttons, round ticks, the mic and send buttons in the chat box |

## Spacing
The prototype uses these steps and no others. Twice it uses a negative margin (`-14px`, `-6px`): that only lets the chip row run to the page edge and pulls a helper line up under a title, and is `Space.s14` and `Space.s6` taken away.

| Token | Prototype | Compose | Used for |
|---|---|---|---|
| `Space.s1` | `1px` | `1.dp` | Side padding inside a Pipeline cell |
| `Space.s2` | `2px` | `2.dp` | Smallest gap: stepper, top bar icons, tab icon to its word |
| `Space.s4` | `4px` | `4.dp` | Tight gap: stage bars, inside the chat box; small margins |
| `Space.s6` | `6px` | `6.dp` | Gap inside a button; week bars; the commonest small margin |
| `Space.s7` | `7px` | `7.dp` | Top and bottom of a stage row and a health row |
| `Space.s8` | `8px` | `8.dp` | Gap between chips and buttons; top of the page; chat box edge |
| `Space.s9` | `9px` | `9.dp` | Top and bottom of the offline banner; sides of a tag |
| `Space.s10` | `10px` | `10.dp` | Space under a card; gap in a two-column grid; inside a message |
| `Space.s11` | `11px` | `11.dp` | Top and bottom of a list row and a text field |
| `Space.s12` | `12px` | `12.dp` | Gap between an icon and its text; under chips and segments |
| `Space.s14` | `14px` | `14.dp` | Left and right of the page; top and bottom inside a card; sides of a button |
| `Space.s15` | `15px` | `15.dp` | Sides of a chip |
| `Space.s16` | `16px` | `16.dp` | Left and right inside a card; sides of the strip and banner |
| `Space.s17` | `17px` | `17.dp` | Sides of the pill behind a tab icon |
| `Space.s18` | `18px` | `18.dp` | Inside a bottom sheet, top and sides |
| `Space.s20` | `20px` | `20.dp` | Bottom of the page |
| `Space.s24` | `24px` | `24.dp` | Bottom of a bottom sheet |

## Sizes and touch targets
Nothing the prototype lets him tap is smaller than 44 by 44.

| Token | Prototype | Compose | Used for |
|---|---|---|---|
| `Sizes.touch` | `44px` | `44.dp` | Smallest touch target: buttons, chips, icon buttons, the scope switch, steppers |
| `Sizes.segment` | `46px` | `46.dp` | Height of a segment |
| `Sizes.row` | `48px` | `48.dp` | Smallest height of a list row and a text field; the square mic button |
| `Sizes.toast` | `52px` | `52.dp` | Smallest height of a toast |
| `Sizes.navItem` | `54px` | `54.dp` | Height of a tab at the bottom |
| `Sizes.sheetChoice` | `58px` | `58.dp` | Height of a choice in the "+" sheet grid |
| `Sizes.stageCell` | `62px` | `62.dp` | Height of a Pipeline stage cell |
| `Sizes.icon` | `24px` | `24.dp` | Icons |
| `Sizes.iconSmall` | `22px` | `22.dp` | Icons in the chat box |
| `Sizes.iconCheck` | `18px` | `18.dp` | The tick inside a tick box; the usual-value marker height |
| `Sizes.checkBox` | `26px` | `26.dp` | Tick box |
| `Sizes.barHeight` | `8px` | `8.dp` | Progress bar |
| `Sizes.stageBarHeight` | `7px` | `7.dp` | Stage bar on a deal |
| `Sizes.meterHeight` | `10px` | `10.dp` | Health meter |
| `Sizes.markerWidth` | `3px` | `3.dp` | Usual-value marker on a health meter |
| `Sizes.weekChart` | `96px` | `96.dp` | Height of the week chart |
| `Sizes.ringMax` | `104px` | `104.dp` | Largest width of a health ring; the name column of a health row |
| `Sizes.phoneMax` | `440px` | `440.dp` | Widest the page gets |
| `Sizes.toastBottom` | `92px` | `92.dp` | A toast sits this far above the bottom edge |
| `Sizes.border` | `1px` | `1.dp` | Borders and divider lines |
| `Sizes.borderStrong` | `2px` | `2.dp` | Tick box border; focus ring and its offset; icon line |
| `Sizes.ringStroke` | `8px` | `8.dp` | Line of a health ring |
| `Sizes.disabledAlpha` | `.45` | `0.45f` | A button that cannot be pressed |
| `Sizes.nowBarAlpha` | `.55` | `0.55f` | The "Now" bar of the week chart |
| `Sizes.messageMaxFraction` | `84%` | `0.84f` | Widest a chat message gets |
| `Sizes.sheetMaxFraction` | `88%` | `0.88f` | Tallest a bottom sheet gets |

## Against the theme on the Dec 18 reference branch
Read from `card/dynamic-home-polish2-20261218` (f22d1c4) of treehouse-android, read-only: `theme/presets/PunchCaesarScheme.kt` (dark), `theme/TreehouseIdentityColors.kt`, `theme/Type.kt`, `theme/Shapes.kt`, `theme/Spacing.kt`. That branch is not the app Taylor runs today (2.4.36 to 2.4.40 were not seen), so Punch checks each line against the current theme first.

The app's default theme on that branch is already a dark green one, with the greens the prototype had **before** Taylor chose the lighter ones. So matching the prototype is mostly a change of values in that one preset, plus the tokens it has no place for.

### Colours
| Token | Prototype | Reference name | Reference | Verdict |
|---|---|---|---|---|
| `Colors.behind` | `#10241c` | none | none | missing |
| `Colors.page` | `#17342a` | background, surface (Forest) | `#10251e` | differs |
| `Colors.well` | `#1f4236` | none | none | missing |
| `Colors.card` | `#2e5142` | surfaceVariant, surfaceContainer (Canopy) | `#254236` | differs |
| `Colors.line` | `#476b59` | outlineVariant | `#355747` | differs |
| `Colors.ink` | `#f7f1e5` | onBackground, onSurface (Ivory) | `#f4f1e7` | differs |
| `Colors.dim` | `#afc4b6` | onSurfaceVariant (Mist) | `#a6bdad` | differs |
| `Colors.green` | `#a9cf83` | primary (Sage) | `#a3c481` | differs |
| `Colors.sage` | `#a9c4a4` | none | none | missing |
| `Colors.work` | `#8fc1ea` | none | none | missing |
| `Colors.workFill` | `#2f6f9f` | punchAction | `#2f6f9f` | same |
| `Colors.personal` | `#c9a9ff` | tertiary (CaesarPurple) | `#c5a9ff` | differs |
| `Colors.personalFill` | `#67527e` | caesarAction | `#67527e` | same |
| `Colors.gold` | `#e6bd69` | secondary (Gold) | `#e7c47f` | differs |
| `Colors.red` | `#ffb3a5` | status error (from the default theme) | `#ffb4ab` | differs |
| `Colors.onFill` | `#ffffff` | onPunchAction, onCaesarAction | `#f4f1e7` | differs |
| `Colors.sheet` | `#1b352b` | none | none | missing |
| `Colors.pillButton` | `#22463a` | none | none | missing |
| `Colors.navCurrent` | `#313e2a` | none | none | missing |
| `Colors.offline` | `#4a3a1c` | none | none | missing |
| `Colors.onOffline` | `#ffe2a6` | none | none | missing |
| `Colors.toastAction` | `#2b5a16` | none | none | missing |
| `Colors.scrim` | `#0009` | none | none | missing |

"missing" means that preset has no colour playing this part; where the nearest one would go is Punch's call. Two more things for Punch:
- On that branch `outline` is Mist (`#a6bdad`), a light colour. The prototype draws every border in `line` (`#476b59`), a dark one. A component that draws its border with `outline` will look too bright.
- `red` there comes from the default theme the preset copies, not from the preset itself; so does the warning colour (`#ecc248`), which the prototype does not use: its warnings are `gold`.

### Text
The reference `Typography` has fifteen Material styles, each with letter spacing; the prototype has none. Nearest styles:

| Token | Prototype | Reference name | Reference | Verdict |
|---|---|---|---|---|
| `Type.body` | 16sp, 400, line 23.2 | bodyLarge | 16sp, 400, line 24, spacing 0.25 | differs |
| `Type.title` | 26sp, 700, line 29.9 | headlineMedium | 24sp, 600, line 30 | differs |
| `Type.cardTitle` | 17sp, 700, line 24.65 | titleMedium | 16sp, 500, line 22, spacing 0.15 | differs |
| `Type.sheetTitle` | 21sp, 700, line 30.45 | titleLarge | 20sp, 600, line 26, spacing 0.1 | differs |
| `Type.button` | 16sp, 500, line 23.2 | labelLarge | 14sp, 600, line 20, spacing 0.1 | differs |
| `Type.small` | 14sp, 400, line 20.3 | bodyMedium | 14sp, 400, line 20, spacing 0.2 | differs |
| `Type.label` | 14sp, 500, line 20.3 | titleSmall | 14sp, 500, line 20, spacing 0.1 | differs |
| `Type.caption` | 13sp, 400, line 18.85 | bodySmall | 12sp, 400, line 16, spacing 0.4 | differs |
| `Type.navLabel` | 13sp, 500, line 18.85 | labelMedium | 12sp, 500, line 16, spacing 0.5 | differs |
| `Type.bigNumber` | 34sp, 700, line 37.4 | displayMedium | 36sp, 700, line 44, spacing -0.25 | differs |

No reference style is 13sp, 17sp, 21sp, 26sp or 34sp, and none is weight 700 below 36sp, so the prototype's text cannot be had by picking Material styles: the screens take `TreehouseTokens.Type` directly.

### Corners
The reference `HermesShapes` has 4, 8, 12, 16 and 28.

| Token | Prototype | Reference name | Reference | Verdict |
|---|---|---|---|---|
| `Radius.bar` | 4dp | extraSmall | 4dp | same |
| `Radius.button` | 12dp | medium | 12dp | same |
| `Radius.box` | 16dp | large | 16dp | same |
| `Radius.card` | 18dp | large | 16dp | differs |
| `Radius.field` | 14dp | small | 8dp | differs |
| `Radius.chip` | 22dp | extraSmall | 4dp | differs |
| `Radius.sheet` | 24dp | extraLarge | 28dp | differs |

2, 5, 7, 10 and 30 have no reference shape.

### Spacing
The reference `Spacing` object holds 2, 6, 12, 18, 24 and 36 (`xs` to `xxl`). Its own comment says 4, 8, 16, 24, 32 and 48, so the comment and the values disagree on that branch; the values are what the app uses.

| Token | Prototype | Reference name | Reference | Verdict |
|---|---|---|---|---|
| `Space.s2` | 2dp | xs | 2dp | same |
| `Space.s6` | 6dp | sm | 6dp | same |
| `Space.s12` | 12dp | md | 12dp | same |
| `Space.s18` | 18dp | lg | 18dp | same |
| `Space.s24` | 24dp | xl | 24dp | same |

The prototype's other steps (1, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 20) have no reference name, and it never uses 36. The page edge is 14 and a card is 14 by 16, neither of which the reference has.

### Touch targets
The reference theme files set no touch-target size; Material's own smallest is 48dp. The prototype's is 44. A Material button will therefore come out 4dp taller than the prototype's unless its smallest height is set; whether to keep 48 for comfort is a choice for Taylor, not made here.
