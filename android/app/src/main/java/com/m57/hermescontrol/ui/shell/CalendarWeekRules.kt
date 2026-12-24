package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale

// Draft, not compiled. Calendar, "This week" (Dec 24 prototype).
// It reads the reply of calendar_week() in calendar_week.py. That reply holds
// ids, sides and times only. Titles are asked from each side separately and
// handed in as two maps, so a work title never travels with personal data.
// "Looks open" shows only in All, and never from a missing or old work copy.

internal const val CALENDAR_WEEK_MAX_DAYS = 14

@Serializable
data class CalendarWeekEvent(
    val id: String,
    val side: String,
    val start: String,
    val end: String,
    val allDay: Boolean = false,
    val tentative: Boolean = false,
    val meeting: String? = null,
)

@Serializable
data class CalendarOpenTime(val start: String, val end: String, val kind: String)

@Serializable
data class CalendarWeekDay(
    val date: String,
    val events: List<CalendarWeekEvent> = emptyList(),
    val open: List<CalendarOpenTime>? = null,
    val workCopied: Boolean? = null,
)

@Serializable
data class CalendarWorkCopy(
    val copiedOn: String? = null,
    val ageDays: Int? = null,
    val coversThrough: String? = null,
    val stale: Boolean,
    val mayBeMissing: Boolean,
)

@Serializable
data class CalendarWeekResponse(
    val scope: String,
    val start: String,
    val days: List<CalendarWeekDay>,
    val workCopy: CalendarWorkCopy? = null,
    val personal: String? = null,
    val openShown: Boolean,
    val openHidden: String? = null,
)

internal data class CalendarWeekRow(
    val id: String,
    val work: Boolean,
    val time: String,
    val title: String,
    val sideLabel: String,
    val tentative: Boolean,
    /** The meeting page to open. Work events only. */
    val meeting: String?,
)

internal data class CalendarWeekDayView(val title: String, val rows: List<CalendarWeekRow>, val empty: String?, val openLine: String?, val note: String?)

internal data class CalendarWeekView(val days: List<CalendarWeekDayView>, val footer: String?, val sources: List<String>)

private val dayTitle = DateTimeFormatter.ofPattern("EEE, MMM d", Locale.US)
private val todayTitle = DateTimeFormatter.ofPattern("EEE MMM d", Locale.US)
private val copyWeekday = DateTimeFormatter.ofPattern("EEEE", Locale.US)
private val copyDay = DateTimeFormatter.ofPattern("EEEE, MMM d", Locale.US)
private val weekClock = DateTimeFormatter.ofPattern("h:mm a", Locale.US)

private fun weekDate(value: String): LocalDate? = runCatching { LocalDate.parse(value) }.getOrNull()?.takeIf { it.toString() == value }
private fun weekMoment(value: String): LocalDateTime? = runCatching { LocalDateTime.parse(value) }.getOrNull()

/** "09:30" becomes "9:30 AM". Null when the text is not a time of day. */
internal fun clockLabel(hhmm: String): String? {
    val parts = hhmm.split(":")
    if (parts.size != 2 || hhmm.length != 5) return null
    val hour = parts[0].toIntOrNull() ?: return null
    val minute = parts[1].toIntOrNull() ?: return null
    if (hour !in 0..23 || minute !in 0..59) return null
    return LocalDateTime.of(2000, 1, 1, hour, minute).format(weekClock)
}

/**
 * "Looks open all day", "Looks open until 5:00 PM", "Looks open 10:30 AM to
 * 1:00 PM, and after 2:00 PM". Null when open times are not offered for the
 * day, when nothing is open, or when a row is not understood. It only ever
 * lists times; it never says what fills the rest of the day.
 */
internal fun looksOpenLine(open: List<CalendarOpenTime>?): String? {
    if (open.isNullOrEmpty()) return null
    val parts = open.map { slot ->
        val start = clockLabel(slot.start) ?: return null
        val end = clockLabel(slot.end) ?: return null
        when (slot.kind) {
            "all_day" -> "all day"
            "until" -> "until $end"
            "after" -> "after $start"
            "between" -> "$start to $end"
            else -> return null
        }
    }
    return "Looks open " + if (parts.size == 1) parts[0] else parts.dropLast(1).joinToString(", ") + ", and " + parts.last()
}

/**
 * "Work: copied Friday. Newer invites may be missing." as the prototype words
 * it, while the copy is under a week old and the weekday can mean one day
 * only. Any older, too old to use, or of unknown age, and the date is written out.
 */
internal fun workCopyLine(copy: CalendarWorkCopy): String {
    val copied = copy.copiedOn?.let { weekDate(it) } ?: return "Work: no copy of your work calendar yet."
    val age = copy.ageDays
    val day = if (!copy.stale && age != null && age in 0..6) copied.format(copyWeekday) else copied.format(copyDay)
    val text = "Work: copied $day. Newer invites may be missing."
    return if (copy.stale) "$text This copy is too old to show open times." else text
}

/** One line of "Where this comes from": the bold name, and what follows it. Work lines are the ones in the warning colour. */
internal data class CalendarSourceLine(val name: String, val text: String, val warn: Boolean)

/** Splits "Work: copied Friday. ..." into "Work:" and the rest. A line with no name is shown whole, not bold. */
internal fun calendarSourceLine(line: String): CalendarSourceLine {
    val at = line.indexOf(": ")
    if (at <= 0) return CalendarSourceLine("", line.trim(), false)
    val name = line.substring(0, at + 1)
    return CalendarSourceLine(name, line.substring(at + 2).trim(), name == "Work:")
}

/**
 * The week, or null when the reply cannot be shown. A reply is refused when
 * its scope is not the one on screen, when an event from the other side is in
 * it, when a personal event links to meeting prep, when the days are not
 * consecutive, or when it offers open times it should not (outside All, or
 * from a missing or stale work copy).
 */
internal fun calendarWeekView(
    response: CalendarWeekResponse,
    mode: V83ShellMode,
    today: LocalDate,
    workTitles: Map<String, String> = emptyMap(),
    personalTitles: Map<String, String> = emptyMap(),
): CalendarWeekView? {
    val scope = when (mode) {
        V83ShellMode.ALL -> "all"
        V83ShellMode.WORK -> "work"
        V83ShellMode.PERSONAL -> "personal"
    }
    val seesWork = scope != "personal"
    val seesPersonal = scope != "work"
    if (response.scope != scope || response.days.isEmpty() || response.days.size > CALENDAR_WEEK_MAX_DAYS) return null
    val first = weekDate(response.start) ?: return null
    val copy = response.workCopy
    if (seesWork != (copy != null) || seesPersonal != (response.personal == "live")) return null
    if (copy != null && !copy.mayBeMissing) return null
    val mustHide = when {
        scope != "all" -> "scope"
        copy == null || copy.copiedOn == null -> "no_work_copy"
        copy.stale -> "work_copy_stale"
        else -> null
    }
    if (response.openHidden != mustHide || response.openShown != (mustHide == null)) return null

    val seen = mutableSetOf<String>()
    val days = response.days.mapIndexed { index, entry ->
        val date = weekDate(entry.date) ?: return null
        if (date != first.plusDays(index.toLong())) return null
        if (mustHide != null && entry.open != null) return null
        if (seesWork != (entry.workCopied != null)) return null
        if (entry.workCopied == false && entry.open != null) return null
        val rows = entry.events.map { event ->
            val work = when (event.side) {
                "work" -> true
                "personal" -> false
                else -> return null
            }
            if ((work && !seesWork) || (!work && !seesPersonal)) return null
            if (!work && event.meeting != null) return null
            if (event.id.isBlank() || !seen.add("${entry.date}|${event.side}|${event.id}")) return null
            val time = if (event.allDay) {
                if (weekDate(event.start) == null || weekDate(event.end) == null) return null
                "All day"
            } else {
                val start = weekMoment(event.start) ?: return null
                val end = weekMoment(event.end) ?: return null
                if (!end.isAfter(start)) return null
                if (start.toLocalDate() == date) start.format(weekClock) else "Until ${end.format(weekClock)}"
            }
            val title = (if (work) workTitles else personalTitles)[event.id]?.trim().orEmpty()
                .ifEmpty { if (work) "Work event" else "Personal event" }
            CalendarWeekRow(event.id, work, time, title, if (work) "Work" else "Personal", event.tentative, event.meeting)
        }
        val name = date.format(dayTitle)
        CalendarWeekDayView(
            title = if (date == today) "Today, ${date.format(todayTitle)}" else name,
            rows = rows,
            empty = if (rows.isEmpty()) "Nothing on the calendar." else null,
            openLine = looksOpenLine(entry.open),
            note = if (entry.workCopied == false) "The work copy does not reach this day." else null,
        )
    }
    val sources = buildList {
        if (seesPersonal) add("Personal calendar: live, read-only.")
        if (copy != null) add(workCopyLine(copy))
    }
    val footer = when (mustHide) {
        "scope" -> "Switch to All to see open times across work and personal."
        "no_work_copy" -> "Open times need a copy of your work calendar."
        "work_copy_stale" -> "Open times are hidden until the work copy is refreshed."
        else -> null
    }
    return CalendarWeekView(days, footer, sources)
}
