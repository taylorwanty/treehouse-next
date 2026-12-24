package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import java.time.LocalDate

// Draft, not compiled. Thin screen over CalendarWeekRules.kt. Read-only:
// nothing here books, holds or changes an event.
// How the phone reads Caesar's personal calendar is not on the Dec 18
// branches (see ASSUMPTIONS.md), so the reply and both title maps are passed in.
//
// Match pass, Dec 24: laid out against design/screens/32-calendar-this-week.png
// and the prototype's markup, with every colour, text style, corner and space
// taken from TreehouseTokens. One card a day. In a card: the day as the
// heading, then a row for each event with a line above it (the time, dim, over
// the title; "Work" or "Personal" in its colour at the right; an arrow when the
// row opens a meeting page), then the dim "Looks open" line. Under the days,
// the dim line that says why open times are hidden, then "Where this comes
// from". The page's own edges, the Back row, the page title and the "Today and
// next / This week" switch belong to the page around this and are not drawn here.

private val weekColors = TreehouseTokens.Colors
private val weekType = TreehouseTokens.Type
private val weekSpace = TreehouseTokens.Space
private val weekSizes = TreehouseTokens.Sizes

@Composable
internal fun CalendarWeekContent(
    response: CalendarWeekResponse?,
    mode: V83ShellMode,
    today: LocalDate,
    workTitles: Map<String, String>,
    personalTitles: Map<String, String>,
    onOpenMeeting: (String) -> Unit,
) {
    val view = response?.let { calendarWeekView(it, mode, today, workTitles, personalTitles) }
    if (view == null) {
        Text("This week is unavailable right now.", style = weekType.small, color = weekColors.dim)
        return
    }
    Column(Modifier.fillMaxWidth()) {
        for (day in view.days) {
            WeekCard {
                Text(day.title, style = weekType.cardTitle, color = weekColors.ink)
                day.empty?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(top = weekSpace.s4)) }
                day.rows.forEachIndexed { index, row ->
                    val last = index == day.rows.lastIndex && day.openLine == null && day.note == null
                    WeekRow(row, last, onOpenMeeting)
                }
                day.openLine?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(top = weekSpace.s8)) }
                day.note?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(top = weekSpace.s8)) }
            }
        }
        view.footer?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(bottom = weekSpace.s12)) }
        WeekCard {
            Text("Where this comes from", style = weekType.cardTitle, color = weekColors.ink)
            for (line in view.sources) WeekSource(calendarSourceLine(line))
        }
    }
}

/** The shared card of the match passes (PrototypeCard, in HomeMatchContent.kt) with the 10 of space the prototype leaves under a card. */
@Composable
private fun WeekCard(content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.padding(bottom = weekSpace.s10)) { PrototypeCard(content = content) }
}

@Composable
private fun WeekRow(row: CalendarWeekRow, last: Boolean, onOpenMeeting: (String) -> Unit) {
    val meeting = row.meeting
    val whole = Modifier.fillMaxWidth().heightIn(min = weekSizes.row)
    val tappable = if (meeting == null) whole else whole.clickable(role = Role.Button, onClick = { onOpenMeeting(meeting) })
    HorizontalDivider(thickness = weekSizes.border, color = weekColors.line)
    Row(
        tappable.padding(top = weekSpace.s11, bottom = if (last) weekSpace.s2 else weekSpace.s11),
        horizontalArrangement = Arrangement.spacedBy(weekSpace.s12),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(if (row.tentative) "${row.time} · tentative" else row.time, style = weekType.small, color = weekColors.dim)
            Text(row.title, style = weekType.button, color = weekColors.ink)
        }
        Text(row.sideLabel, style = weekType.label, color = if (row.work) weekColors.work else weekColors.personal)
        if (meeting != null) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = weekColors.dim, modifier = Modifier.size(weekSizes.icon))
        }
    }
}

/** "Personal calendar:" in bold with the rest plain; for work, the rest is in the warning colour at the smaller size. */
@Composable
private fun WeekSource(line: CalendarSourceLine) {
    val words = buildAnnotatedString {
        if (line.name.isNotEmpty()) {
            withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(line.name) }
            append(" ")
        }
        if (line.warn) withStyle(SpanStyle(color = weekColors.gold, fontSize = weekType.small.fontSize)) { append(line.text) }
        else append(line.text)
    }
    Text(words, style = weekType.body, color = weekColors.ink, modifier = Modifier.padding(top = weekSpace.s6))
}

// Previews. Made-up data, copied from the prototype (WEEK), so each can be
// held beside design/screens/32-calendar-this-week.png. The prototype gives
// each event a start only, so the ends here are made up too. The open times
// are the ones calendar_week.py gives for these events when read at 1:00 PM
// (a reading check holds them to it). Two lines differ from the picture on
// purpose, both written down in design/NOTES.md and ASSUMPTIONS.md: Sunday
// reads "until 4:30 PM" (Taylor, Dec 24: open times stop 30 minutes before a
// personal event), and Wednesday reads "until 12:00 PM" where the prototype
// says "morning", a word the reply has no way to send.

private val weekPreviewToday: LocalDate = LocalDate.parse("2026-12-24")

private val weekPreviewWorkTitles = mapOf(
    "w1" to "Vela Thermal check-in",
    "w2" to "Kestrel Optics, letter of credit",
    "w3" to "Team pipeline review",
    "w4" to "Orbit Loom, data room questions",
    "w5" to "Ridgeline Storage, loan documents",
    "w6" to "Lunch with Maya Ortiz",
)

private val weekPreviewPersonalTitles = mapOf(
    "p1" to "Dentist",
    "p2" to "Christmas",
    "p3" to "Dinner with Ruth",
    "p4" to "F45 class",
)

private fun weekPreviewWork(id: String, day: String, from: String, to: String, meeting: String? = null) =
    CalendarWeekEvent(id, "work", "${day}T$from", "${day}T$to", meeting = meeting)

private fun weekPreviewPersonal(id: String, day: String, from: String, to: String) =
    CalendarWeekEvent(id, "personal", "${day}T$from", "${day}T$to")

/** The prototype week for one view. Open times are sent in All only, as the reply does. */
private fun weekPreviewResponse(scope: String): CalendarWeekResponse {
    val seesWork = scope != "personal"
    val seesPersonal = scope != "work"
    val all = scope == "all"
    fun day(date: String, events: List<CalendarWeekEvent>, open: List<CalendarOpenTime>) = CalendarWeekDay(
        date = date,
        events = events.filter { if (it.side == "work") seesWork else seesPersonal },
        open = if (all) open else null,
        workCopied = if (seesWork) true else null,
    )
    return CalendarWeekResponse(
        scope = scope,
        start = "2026-12-24",
        days = listOf(
            day(
                "2026-12-24",
                listOf(
                    weekPreviewWork("w1", "2026-12-24", "11:00", "11:30", meeting = "m1"),
                    weekPreviewWork("w2", "2026-12-24", "14:00", "14:45", meeting = "m2"),
                    weekPreviewPersonal("p1", "2026-12-24", "15:00", "16:00"),
                ),
                listOf(CalendarOpenTime("16:00", "18:00", "after")),
            ),
            day("2026-12-25", listOf(CalendarWeekEvent("p2", "personal", "2026-12-25", "2026-12-25", allDay = true)), emptyList()),
            day("2026-12-26", emptyList(), listOf(CalendarOpenTime("09:00", "18:00", "all_day"))),
            day("2026-12-27", listOf(weekPreviewPersonal("p3", "2026-12-27", "17:00", "19:00")), listOf(CalendarOpenTime("09:00", "16:30", "until"))),
            day(
                "2026-12-28",
                listOf(weekPreviewWork("w3", "2026-12-28", "09:30", "10:30"), weekPreviewWork("w4", "2026-12-28", "13:00", "14:00")),
                listOf(CalendarOpenTime("10:30", "13:00", "between"), CalendarOpenTime("14:00", "18:00", "after")),
            ),
            day(
                "2026-12-29",
                listOf(weekPreviewWork("w5", "2026-12-29", "10:00", "11:00"), weekPreviewPersonal("p4", "2026-12-29", "17:30", "18:30")),
                listOf(CalendarOpenTime("11:00", "17:00", "between")),
            ),
            day(
                "2026-12-30",
                listOf(weekPreviewWork("w6", "2026-12-30", "12:00", "13:30")),
                listOf(CalendarOpenTime("09:00", "12:00", "until"), CalendarOpenTime("13:30", "18:00", "after")),
            ),
        ),
        workCopy = if (seesWork) CalendarWorkCopy("2026-12-18", 6, "2026-12-31", stale = false, mayBeMissing = true) else null,
        personal = if (seesPersonal) "live" else null,
        openShown = all,
        openHidden = if (all) null else "scope",
    )
}

@Composable
private fun WeekPreviewPage(scope: String, mode: V83ShellMode) {
    Box(
        Modifier
            .fillMaxWidth()
            .background(weekColors.page)
            .padding(start = weekSpace.s14, top = weekSpace.s8, end = weekSpace.s14, bottom = weekSpace.s20),
    ) {
        CalendarWeekContent(weekPreviewResponse(scope), mode, weekPreviewToday, weekPreviewWorkTitles, weekPreviewPersonalTitles, {})
    }
}

@Preview(name = "This week, All, as in screen 32", widthDp = 412)
@Composable
private fun CalendarWeekAllPreview() {
    WeekPreviewPage("all", V83ShellMode.ALL)
}

@Preview(name = "This week, Work only", widthDp = 412)
@Composable
private fun CalendarWeekWorkPreview() {
    WeekPreviewPage("work", V83ShellMode.WORK)
}

@Preview(name = "This week, Personal only", widthDp = 412)
@Composable
private fun CalendarWeekPersonalPreview() {
    WeekPreviewPage("personal", V83ShellMode.PERSONAL)
}

@Preview(name = "This week, nothing to show", widthDp = 412)
@Composable
private fun CalendarWeekUnavailablePreview() {
    Box(Modifier.fillMaxWidth().background(weekColors.page).padding(weekSpace.s14)) {
        CalendarWeekContent(null, V83ShellMode.ALL, weekPreviewToday, emptyMap(), emptyMap(), {})
    }
}
