package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import java.time.LocalDate

// Draft, not compiled. Thin screen over CalendarDayRules.kt. Read-only:
// nothing here books, holds or changes an event or a trip.
//
// Written Dec 24 against design/screens/31-calendar-today-and-next.png and the
// prototype's markup, with every colour, text style, corner and space taken
// from TreehouseTokens. Top to bottom: the page's label in the personal colour
// (the prototype files Calendar and trips under Personal), the title, the
// switch between "Today and next" and "This week", then three cards: "Next",
// "Trips" and "Where this comes from". CalendarPageHead is the top of both
// views, so the page that holds them draws it once and then this screen or
// CalendarWeekContent under it. The page's own edges, the Back row and the top
// bar belong to the shell around this and are not drawn here.

private val dayColors = TreehouseTokens.Colors
private val dayType = TreehouseTokens.Type
private val daySpace = TreehouseTokens.Space
private val daySizes = TreehouseTokens.Sizes
private val daySwitchShape = RoundedCornerShape(TreehouseTokens.Radius.field)

/** The label, the title and the two-way switch that sit above both views of the calendar. */
@Composable
internal fun CalendarPageHead(tab: CalendarPageTab, onTab: (CalendarPageTab) -> Unit) {
    Column(Modifier.fillMaxWidth()) {
        Text(CALENDAR_LABEL, style = dayType.label, color = dayColors.personal)
        Text(CALENDAR_TITLE, style = dayType.title, color = dayColors.ink, modifier = Modifier.padding(top = daySpace.s2, bottom = daySpace.s14))
        Row(Modifier.fillMaxWidth().padding(bottom = daySpace.s12).clip(daySwitchShape).background(dayColors.card)) {
            for (choice in CalendarPageTab.entries) {
                val on = choice == tab
                Box(
                    Modifier
                        .weight(1f)
                        .heightIn(min = daySizes.segment)
                        .clip(daySwitchShape)
                        .background(if (on) dayColors.sage else Color.Transparent)
                        .selectable(selected = on, role = Role.Tab, onClick = { onTab(choice) }),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(choice.label, style = dayType.button, color = if (on) dayColors.page else dayColors.dim)
                }
            }
        }
    }
}

@Composable
internal fun CalendarDayContent(
    response: CalendarDayResponse?,
    mode: V83ShellMode,
    today: LocalDate,
    workTitles: Map<String, String>,
    personalTitles: Map<String, String>,
    meetingLines: Map<String, String>,
    workTrips: List<TripSummary>,
    personalTrips: List<TripSummary>,
    onOpenMeeting: (String) -> Unit,
    onOpenTrip: (TripRowView) -> Unit,
) {
    val view = response?.let { calendarDayView(it, mode, today, workTitles, personalTitles, meetingLines, workTrips, personalTrips) }
    if (view == null) {
        Text("Your calendar is unavailable right now.", style = dayType.small, color = dayColors.dim)
        return
    }
    Column(Modifier.fillMaxWidth()) {
        DayCard {
            Text(CALENDAR_NEXT_TITLE, style = dayType.cardTitle, color = dayColors.ink)
            view.nextEmpty?.let { Text(it, style = dayType.small, color = dayColors.dim, modifier = Modifier.padding(top = daySpace.s4)) }
            view.next.forEachIndexed { index, row ->
                val meeting = row.meeting
                DayRow(last = index == view.next.lastIndex, onClick = if (meeting == null) null else ({ onOpenMeeting(meeting) })) {
                    Column(Modifier.weight(1f)) {
                        row.over?.let { Text(it, style = dayType.small, color = dayColors.dim) }
                        Text(row.title, style = dayType.button, color = dayColors.ink)
                        row.line?.let { Text(it, style = dayType.small, color = dayColors.dim) }
                    }
                    row.sideLabel?.let { Text(it, style = dayType.label, color = if (row.work) dayColors.work else dayColors.personal) }
                }
            }
        }
        if (view.trips.isNotEmpty()) {
            DayCard {
                Text(CALENDAR_TRIPS_TITLE, style = dayType.cardTitle, color = dayColors.ink)
                view.trips.forEachIndexed { index, trip ->
                    DayRow(last = index == view.trips.lastIndex, onClick = { onOpenTrip(trip) }) {
                        Column(Modifier.weight(1f)) {
                            Text(trip.title, style = dayType.button, color = dayColors.ink)
                            Text(trip.datesLine, style = dayType.small, color = dayColors.dim)
                            Text(trip.statusLine, style = dayType.small, color = if (trip.warn) dayColors.gold else dayColors.dim)
                        }
                    }
                }
            }
        }
        DayCard {
            Text(CALENDAR_SOURCES_TITLE, style = dayType.cardTitle, color = dayColors.ink)
            for (line in view.sources) DaySource(calendarSourceLine(line))
        }
    }
}

/** The shared card of the match passes (PrototypeCard, in HomeMatchContent.kt) with the 10 of space the prototype leaves under a card. */
@Composable
private fun DayCard(content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.padding(bottom = daySpace.s10)) { PrototypeCard(content = content) }
}

/** A row with a line above it. When it opens something, the whole row is the button and an arrow ends it. */
@Composable
private fun DayRow(last: Boolean, onClick: (() -> Unit)?, content: @Composable RowScope.() -> Unit) {
    val whole = Modifier.fillMaxWidth().heightIn(min = daySizes.row)
    val tappable = if (onClick == null) whole else whole.clickable(role = Role.Button, onClick = onClick)
    HorizontalDivider(thickness = daySizes.border, color = dayColors.line)
    Row(
        tappable.padding(top = daySpace.s11, bottom = if (last) daySpace.s2 else daySpace.s11),
        horizontalArrangement = Arrangement.spacedBy(daySpace.s12),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        content()
        if (onClick != null) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = dayColors.dim, modifier = Modifier.size(daySizes.icon))
        }
    }
}

/** "Personal calendar:" in bold with the rest plain; for work, the rest is in the warning colour at the smaller size. */
@Composable
private fun DaySource(line: CalendarSourceLine) {
    val words = buildAnnotatedString {
        if (line.name.isNotEmpty()) {
            withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(line.name) }
            append(" ")
        }
        if (line.warn) withStyle(SpanStyle(color = dayColors.gold, fontSize = dayType.small.fontSize)) { append(line.text) }
        else append(line.text)
    }
    Text(words, style = dayType.body, color = dayColors.ink, modifier = Modifier.padding(top = daySpace.s6))
}

// Previews. Made-up data, copied from the prototype (MEET, the "Next" card and
// TRIP), so each can be held beside design/screens/31-calendar-today-and-next.png.

private val dayPreviewToday: LocalDate = LocalDate.parse("2026-12-24")

private val dayPreviewWorkTitles = mapOf(
    "w1" to "Vela Thermal check-in",
    "w2" to "Kestrel Optics, letter of credit",
    "w7" to "Hardware founders dinner",
)

private val dayPreviewPersonalTitles = mapOf(
    "p1" to "Dentist",
    "p5" to "Theo’s birthday",
)

private val dayPreviewMeetingLines = mapOf(
    "m1" to "Sam Ortega, CFO · 2 things to raise",
    "m2" to "Nina Cole, CFO · 3 things to raise",
)

private val dayPreviewWorkTrips = listOf(
    TripSummary("sf", "work", "San Francisco", "planned", "2027-01-12", "2027-01-14", left = listOf("flights", "hotel", "meetings"), peopleToSee = 3),
)

private val dayPreviewPersonalTrips = listOf(
    TripSummary("wi", "personal", "Wisconsin, family", "planned", "2027-07-02", "2027-07-06", left = listOf("flights")),
)

private fun dayPreviewResponse(scope: String): CalendarDayResponse {
    val seesWork = scope != "personal"
    val seesPersonal = scope != "work"
    val next = listOf(
        CalendarNextEvent("w1", "work", "2026-12-24T11:00", meeting = "m1"),
        CalendarNextEvent("w2", "work", "2026-12-24T14:00", meeting = "m2"),
        CalendarNextEvent("p1", "personal", "2026-12-24T15:00"),
        CalendarNextEvent("w7", "work", "2027-01-07T18:00"),
        CalendarNextEvent("p5", "personal", "2027-01-16", allDay = true),
    )
    return CalendarDayResponse(
        scope = scope,
        next = next.filter { if (it.side == "work") seesWork else seesPersonal },
        workCopy = if (seesWork) CalendarWorkCopy("2026-12-18", 6, "2026-12-31", stale = false, mayBeMissing = true) else null,
        personal = if (seesPersonal) "live" else null,
    )
}

@Composable
private fun DayPreviewPage(scope: String, mode: V83ShellMode) {
    Column(
        Modifier
            .fillMaxWidth()
            .background(dayColors.page)
            .padding(start = daySpace.s14, top = daySpace.s8, end = daySpace.s14, bottom = daySpace.s20),
    ) {
        CalendarPageHead(CalendarPageTab.DAY, {})
        CalendarDayContent(
            dayPreviewResponse(scope),
            mode,
            dayPreviewToday,
            dayPreviewWorkTitles,
            dayPreviewPersonalTitles,
            dayPreviewMeetingLines,
            if (mode == V83ShellMode.PERSONAL) emptyList() else dayPreviewWorkTrips,
            if (mode == V83ShellMode.WORK) emptyList() else dayPreviewPersonalTrips,
            {},
            {},
        )
    }
}

@Preview(name = "Calendar, today and next (31)", widthDp = 412)
@Composable
private fun CalendarDayAllPreview() {
    DayPreviewPage("all", V83ShellMode.ALL)
}

@Preview(name = "Calendar, today and next, Work only", widthDp = 412)
@Composable
private fun CalendarDayWorkPreview() {
    DayPreviewPage("work", V83ShellMode.WORK)
}

@Preview(name = "Calendar, today and next, Personal only", widthDp = 412)
@Composable
private fun CalendarDayPersonalPreview() {
    DayPreviewPage("personal", V83ShellMode.PERSONAL)
}
