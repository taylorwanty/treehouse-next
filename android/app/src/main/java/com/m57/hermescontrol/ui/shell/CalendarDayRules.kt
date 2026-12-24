package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale

// Draft, not compiled. Calendar, "Today and next" (Dec 24 prototype, picture 31),
// and the row a trip gets there and under Family and friends.
// No Python module here returns this page, so both reply shapes below are new
// and guessed (see ASSUMPTIONS.md). Like the week, the reply holds ids, sides
// and times only: titles are asked from each side separately and handed in as
// two maps, and work trips and personal trips arrive as two lists, so nothing
// from one side travels with the other. Read-only: nothing is booked or held.

internal const val CALENDAR_TITLE = "Calendar and trips"
internal const val CALENDAR_LABEL = "Calendar and trips · Next 6 months"
internal const val CALENDAR_NEXT_TITLE = "Next"
internal const val CALENDAR_TRIPS_TITLE = "Trips"
internal const val CALENDAR_SOURCES_TITLE = "Where this comes from"
internal const val CALENDAR_DAY_MAX_ROWS = 20

/** The two views of the page, in the order of the switch under the title. */
internal enum class CalendarPageTab(val label: String) {
    DAY("Today and next"),
    WEEK("This week"),
}

@Serializable
data class CalendarNextEvent(
    val id: String,
    val side: String,
    val start: String,
    val allDay: Boolean = false,
    val meeting: String? = null,
)

@Serializable
data class CalendarDayResponse(
    val scope: String,
    val next: List<CalendarNextEvent> = emptyList(),
    val workCopy: CalendarWorkCopy? = null,
    val personal: String? = null,
)

/** One trip as a row needs it: what trip_plan.py saves, with the steps steps_left() says are still to do. */
@Serializable
data class TripSummary(
    val id: String,
    val side: String,
    val place: String,
    val status: String,
    val start: String? = null,
    val end: String? = null,
    val weekOf: String? = null,
    val left: List<String> = emptyList(),
    val peopleToSee: Int = 0,
)

internal data class TripRowView(val id: String, val work: Boolean, val title: String, val datesLine: String, val statusLine: String, val warn: Boolean)

internal data class CalendarNextRow(
    val id: String,
    val work: Boolean,
    val title: String,
    /** The dim line over the title of a row that opens a meeting page: "11:00 AM". */
    val over: String?,
    /** The dim line under the title: who and what to raise for a meeting, else when it is. */
    val line: String?,
    /** "Work" or "Personal" at the right. A meeting row has an arrow there and no word. */
    val sideLabel: String?,
    val meeting: String?,
)

internal data class CalendarDayView(val next: List<CalendarNextRow>, val nextEmpty: String?, val trips: List<TripRowView>, val sources: List<String>)

private val nextClock = DateTimeFormatter.ofPattern("h:mm a", Locale.US)
private val nextDay = DateTimeFormatter.ofPattern("EEE, MMM d", Locale.US)

private fun nextDate(value: String): LocalDate? = runCatching { LocalDate.parse(value) }.getOrNull()?.takeIf { it.toString() == value }
private fun nextMoment(value: String): LocalDateTime? = runCatching { LocalDateTime.parse(value) }.getOrNull()

/** "Today, 3:00 PM", "Thu, Jan 7, 6:00 PM", or for an all-day event "Today" and "Sat, Jan 16". */
internal fun nextWhenLine(day: LocalDate, time: LocalDateTime?, today: LocalDate): String {
    val name = if (day == today) "Today" else day.format(nextDay)
    return if (time == null) name else "$name, ${time.format(nextClock)}"
}

/**
 * The row of one trip, or null when it cannot be shown: it is for the other
 * side, it is over or cancelled, its dates make no sense, or a step it says is
 * left is not on that side's checklist. The line under the dates is the
 * prototype's: "No flight or hotel yet", "No flight yet", "No hotel yet" or
 * "Booked", then for a work trip how many people there are to see. Meetings
 * still to set up are not said here; the people to see stand for them.
 */
internal fun tripRowView(trip: TripSummary, agent: AgentRoute): TripRowView? {
    val side = tripSideFor(agent)
    if (trip.side != side || trip.id.isBlank() || trip.place.isBlank()) return null
    if (trip.status !in setOf("idea", "planned")) return null
    val checklist = tripChecklist(side) ?: return null
    if (trip.left.toSet().size != trip.left.size || trip.left != checklist.filter { it in trip.left }) return null
    val work = side == "work"
    if (trip.peopleToSee < 0 || (!work && trip.peopleToSee != 0)) return null
    val dates = tripDatesLine(TripDates(trip.start, trip.end, trip.weekOf)) ?: return null
    val missing = listOfNotNull("flight".takeIf { "flights" in trip.left }, "hotel".takeIf { "hotel" in trip.left })
    val booked = if (missing.isEmpty()) "Booked" else "No ${missing.joinToString(" or ")} yet"
    val people = when (trip.peopleToSee) {
        0 -> ""
        1 -> " · 1 person to see"
        else -> " · ${trip.peopleToSee} people to see"
    }
    return TripRowView(trip.id, work, trip.place.trim(), dates, booked + people, missing.isNotEmpty())
}

/**
 * "Today and next", or null when the reply cannot be shown. A reply is refused
 * when its scope is not the one on screen, when an event or a trip from a side
 * the switch is not showing is in it, when a personal event links to meeting
 * prep, when an event is over before today, or when a trip row is refused.
 * Rows come out in time order whatever order the reply had them in.
 */
internal fun calendarDayView(
    response: CalendarDayResponse,
    mode: V83ShellMode,
    today: LocalDate,
    workTitles: Map<String, String> = emptyMap(),
    personalTitles: Map<String, String> = emptyMap(),
    meetingLines: Map<String, String> = emptyMap(),
    workTrips: List<TripSummary> = emptyList(),
    personalTrips: List<TripSummary> = emptyList(),
): CalendarDayView? {
    val scope = when (mode) {
        V83ShellMode.ALL -> "all"
        V83ShellMode.WORK -> "work"
        V83ShellMode.PERSONAL -> "personal"
    }
    val seesWork = scope != "personal"
    val seesPersonal = scope != "work"
    if (response.scope != scope || response.next.size > CALENDAR_DAY_MAX_ROWS) return null
    val copy = response.workCopy
    if (seesWork != (copy != null) || seesPersonal != (response.personal == "live")) return null
    if (copy != null && !copy.mayBeMissing) return null
    if ((!seesWork && workTrips.isNotEmpty()) || (!seesPersonal && personalTrips.isNotEmpty())) return null

    val seen = mutableSetOf<String>()
    val rows = response.next.map { event ->
        val work = when (event.side) {
            "work" -> true
            "personal" -> false
            else -> return null
        }
        if ((work && !seesWork) || (!work && !seesPersonal)) return null
        if (!work && event.meeting != null) return null
        if (event.id.isBlank() || !seen.add("${event.side}|${event.id}")) return null
        val time = if (event.allDay) null else nextMoment(event.start) ?: return null
        val day = time?.toLocalDate() ?: nextDate(event.start) ?: return null
        if (day.isBefore(today)) return null
        val title = (if (work) workTitles else personalTitles)[event.id]?.trim().orEmpty()
            .ifEmpty { if (work) "Work event" else "Personal event" }
        val meeting = event.meeting?.takeIf { it.isNotBlank() }
        // A meeting today reads as on Home: the time over the title, who and what to raise under it.
        val row = if (meeting != null && time != null && day == today) {
            CalendarNextRow(event.id, true, title, time.format(nextClock), meetingLines[meeting]?.trim()?.takeIf { it.isNotEmpty() }, null, meeting)
        } else {
            CalendarNextRow(event.id, work, title, null, nextWhenLine(day, time, today), if (work) "Work" else "Personal", meeting)
        }
        Triple(day, time ?: day.atStartOfDay(), row)
    }.sortedWith(compareBy({ it.first }, { it.second })).map { it.third }

    val trips = workTrips.map { tripRowView(it, AgentRoute.PUNCH) ?: return null } +
        personalTrips.map { tripRowView(it, AgentRoute.CAESAR) ?: return null }
    if (trips.map { "${it.work}|${it.id}" }.toSet().size != trips.size) return null
    val sources = buildList {
        if (seesPersonal) add("Personal calendar: live, read-only.")
        if (copy != null) add(workCopyLine(copy))
    }
    return CalendarDayView(rows, if (rows.isEmpty()) "Nothing on the calendar." else null, trips, sources)
}
