package com.m57.hermescontrol.theme

// Draft, not compiled. Written Dec 24, 2026 from the CSS of design/prototype.html in treehouse-next,
// without the Android build tools. The Home and Briefing match pass drafts use it. design/TOKENS.md lists every value here with
// the prototype's own, and where the Dec 18 reference theme differs.
// The design is frozen: these are the prototype's values, with the lighter green Taylor chose.

import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** The prototype's look as plain values. One CSS pixel is one dp; a text size in pixels is that many sp. */
object TreehouseTokens {
    object Colors {
        val behind = Color(0xFF10241C) // Behind the phone; the top strip
        val page = Color(0xFF17342A) // Page background (--bg); dark text on light fills
        val well = Color(0xFF1F4236) // Bars, fields, the chat pill and stage cells inside cards
        val card = Color(0xFF2E5142) // Cards (--card); the scope switch; segment bar
        val line = Color(0xFF476B59) // Divider lines and borders (--line)
        val ink = Color(0xFFF7F1E5) // Main text (--ink); the toast background
        val dim = Color(0xFFAFC4B6) // Helper text, unselected chips and tabs (--dim)
        val green = Color(0xFFA9CF83) // Button text and filled buttons, ticks, progress (--green)
        val sage = Color(0xFFA9C4A4) // Card labels; selected chip, segment and All (--sage)
        val work = Color(0xFF8FC1EA) // Work labels (--work)
        val workFill = Color(0xFF2F6F9F) // Work selected; my message to Punch; stage reached (--workf)
        val personal = Color(0xFFC9A9FF) // Personal labels; health bars (--pers)
        val personalFill = Color(0xFF67527E) // Personal selected; my message to Caesar (--persf)
        val gold = Color(0xFFE6BD69) // Current tab, warnings, focus ring, the routing box, next stage (--gold)
        val red = Color(0xFFFFB3A5) // Late or failed; the mic while recording (--red)
        val onFill = Color(0xFFFFFFFF) // Text on a work or personal fill (written #fff)
        val sheet = Color(0xFF1B352B) // Bottom sheet background
        val pillButton = Color(0xFF22463A) // The round "+" button in the chat box
        val navCurrent = Color(0xFF313E2A) // Pill behind the current tab icon
        val offline = Color(0xFF4A3A1C) // Offline banner background
        val onOffline = Color(0xFFFFE2A6) // Offline banner text
        val toastAction = Color(0xFF2B5A16) // The button on a toast
        val scrim = Color(0x99000000) // Behind an open sheet: black at 60%
    }

    /** Roboto is the Pixel's own font. The prototype sets no letter spacing. */
    object Type {
        val body = style(16, FontWeight.Normal, 23.2) // Everything not listed below (body)
        val title = style(26, FontWeight.Bold, 29.9) // Page title (h1)
        val cardTitle = style(17, FontWeight.Bold, 24.65) // Card and section headings (h2)
        val sheetTitle = style(21, FontWeight.Bold, 30.45) // Heading of a bottom sheet (#sheet h2)
        val button = style(16, FontWeight.Medium, 23.2) // Buttons, chips, the scope switch, segments; the bold line of a row (.btn, .chip, .it b)
        val strong = style(16, FontWeight.Bold, 23.2) // The next stage in a stage list; the button on a toast
        val small = style(14, FontWeight.Normal, 20.3) // Helper lines, warnings, late lines, the offline banner, health rows (.dim, .warn, .red)
        val label = style(14, FontWeight.Medium, 20.3) // The coloured label at the top of a card (.lab)
        val caption = style(13, FontWeight.Normal, 18.85) // Top strip, message status, week letters, tags (#strip, .st, .tag)
        val navLabel = style(13, FontWeight.Medium, 18.85) // Words under the five tab icons (#nav button)
        val stageLabel = style(13, FontWeight.Normal, 14.95) // Stage name in a Pipeline cell (.fun button)
        val stageCount = style(20, FontWeight.Bold, 26) // Number in a Pipeline cell (.fun b)
        val ringNumber = style(21, FontWeight.Bold, 30.45) // Number inside a health ring (.rings text)
        val stepper = style(22, FontWeight.Normal, 31.9) // Plus and minus on a stepper (.step button)
        val bigNumber = style(34, FontWeight.Bold, 37.4) // A large figure (.big)

        private fun style(size: Int, weight: FontWeight, line: Double): TextStyle =
            TextStyle(
                fontFamily = FontFamily.Default,
                fontWeight = weight,
                fontSize = size.sp,
                lineHeight = line.sp,
                letterSpacing = 0.sp,
            )
    }

    object Radius {
        val marker = 2.dp // The usual-value marker on a health bar; the foot of a week bar
        val bar = 4.dp // Progress bars and stage bars
        val meter = 5.dp // Health meter; the top of a week bar
        val check = 7.dp // Tick box
        val tag = 10.dp // Tags; Pipeline stage cells
        val button = 12.dp // Buttons
        val field = 14.dp // Text fields, segment bar, mic button, toast
        val box = 16.dp // The routing box; pictures
        val card = 18.dp // Cards, chat messages, the pill behind a tab icon
        val chip = 22.dp // Filter chips
        val sheet = 24.dp // Top corners of a bottom sheet; the scope switch
        val pill = 30.dp // The chat box
        val round = CircleShape // Icon buttons, round ticks, the mic and send buttons in the chat box
    }

    object Space {
        val s1 = 1.dp // Side padding inside a Pipeline cell
        val s2 = 2.dp // Smallest gap: stepper, top bar icons, tab icon to its word
        val s4 = 4.dp // Tight gap: stage bars, inside the chat box; small margins
        val s6 = 6.dp // Gap inside a button; week bars; the commonest small margin
        val s7 = 7.dp // Top and bottom of a stage row and a health row
        val s8 = 8.dp // Gap between chips and buttons; top of the page; chat box edge
        val s9 = 9.dp // Top and bottom of the offline banner; sides of a tag
        val s10 = 10.dp // Space under a card; gap in a two-column grid; inside a message
        val s11 = 11.dp // Top and bottom of a list row and a text field
        val s12 = 12.dp // Gap between an icon and its text; under chips and segments
        val s14 = 14.dp // Left and right of the page; top and bottom inside a card; sides of a button
        val s15 = 15.dp // Sides of a chip
        val s16 = 16.dp // Left and right inside a card; sides of the strip and banner
        val s17 = 17.dp // Sides of the pill behind a tab icon
        val s18 = 18.dp // Inside a bottom sheet, top and sides
        val s20 = 20.dp // Bottom of the page
        val s24 = 24.dp // Bottom of a bottom sheet
    }

    object Sizes {
        val touch = 44.dp // Smallest touch target: buttons, chips, icon buttons, the scope switch, steppers
        val segment = 46.dp // Height of a segment
        val row = 48.dp // Smallest height of a list row and a text field; the square mic button
        val toast = 52.dp // Smallest height of a toast
        val navItem = 54.dp // Height of a tab at the bottom
        val sheetChoice = 58.dp // Height of a choice in the "+" sheet grid
        val stageCell = 62.dp // Height of a Pipeline stage cell
        val icon = 24.dp // Icons
        val iconSmall = 22.dp // Icons in the chat box
        val iconCheck = 18.dp // The tick inside a tick box; the usual-value marker height
        val checkBox = 26.dp // Tick box
        val barHeight = 8.dp // Progress bar
        val stageBarHeight = 7.dp // Stage bar on a deal
        val meterHeight = 10.dp // Health meter
        val markerWidth = 3.dp // Usual-value marker on a health meter
        val weekChart = 96.dp // Height of the week chart
        val ringMax = 104.dp // Largest width of a health ring; the name column of a health row
        val phoneMax = 440.dp // Widest the page gets
        val toastBottom = 92.dp // A toast sits this far above the bottom edge
        val border = 1.dp // Borders and divider lines
        val borderStrong = 2.dp // Tick box border; focus ring and its offset; icon line
        val ringStroke = 8.dp // Line of a health ring
        const val disabledAlpha = 0.45f // A button that cannot be pressed
        const val nowBarAlpha = 0.55f // The "Now" bar of the week chart
        const val messageMaxFraction = 0.84f // Widest a chat message gets
        const val sheetMaxFraction = 0.88f // Tallest a bottom sheet gets
    }
}
