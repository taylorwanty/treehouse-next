package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.time.LocalDate

// Draft, not compiled or run. Made-up fixture names only.
class CalendarWeekRulesTest {
    private val today = LocalDate.parse("2026-12-24")
    private val copy = CalendarWorkCopy("2026-12-18", 6, "2026-12-31", stale = false, mayBeMissing = true)
    private val work = CalendarWeekEvent("w1", "work", "2026-12-24T11:00", "2026-12-24T11:30", meeting = "m1")
    private val personal = CalendarWeekEvent("p1", "personal", "2026-12-24T15:00", "2026-12-24T16:00")
    private val holiday = CalendarWeekEvent("p2", "personal", "2026-12-25", "2026-12-25", allDay = true)

    private fun all() = CalendarWeekResponse("all", "2026-12-24", listOf(
        CalendarWeekDay("2026-12-24", listOf(work, personal), listOf(CalendarOpenTime("16:00", "18:00", "after")), true),
        CalendarWeekDay("2026-12-25", listOf(holiday), emptyList(), true),
    ), copy, "live", openShown = true)

    private fun workOnly() = CalendarWeekResponse("work", "2026-12-24",
        listOf(CalendarWeekDay("2026-12-24", listOf(work), null, true)), copy, null, openShown = false, openHidden = "scope")

    private fun personalOnly() = CalendarWeekResponse("personal", "2026-12-24",
        listOf(CalendarWeekDay("2026-12-24", listOf(personal), null, null)), null, "live", openShown = false, openHidden = "scope")

    @Test fun `all shows both sides with titles from each side and the open line`() {
        val view = calendarWeekView(all(), V83ShellMode.ALL, today, mapOf("w1" to "Fixture check-in"), mapOf("p1" to "Fixture appointment"))!!
        assertEquals(listOf("Today, Thu Dec 24", "Fri, Dec 25"), view.days.map { it.title })
        val rows = view.days[0].rows
        assertEquals(listOf("11:00 AM", "3:00 PM"), rows.map { it.time })
        assertEquals(listOf("Fixture check-in", "Fixture appointment"), rows.map { it.title })
        assertEquals(listOf("Work", "Personal"), rows.map { it.sideLabel })
        assertEquals("m1", rows[0].meeting)
        assertEquals("Looks open after 4:00 PM", view.days[0].openLine)
        assertEquals("All day", view.days[1].rows[0].time)
        assertEquals("Personal event", view.days[1].rows[0].title)
        assertNull(view.days[1].openLine)
        assertNull(view.footer)
        assertEquals(listOf("Personal calendar: live, read-only.", "Work: copied Friday. Newer invites may be missing."), view.sources)
    }

    @Test fun `a title is never taken from the map of the other side`() {
        val view = calendarWeekView(all(), V83ShellMode.ALL, today, mapOf("p1" to "Wrong side"), mapOf("w1" to "Wrong side"))!!
        assertEquals(listOf("Work event", "Personal event"), view.days[0].rows.map { it.title })
    }

    @Test fun `work and personal views never show open times and say why`() {
        val view = calendarWeekView(workOnly(), V83ShellMode.WORK, today)!!
        assertNull(view.days[0].openLine)
        assertEquals("Switch to All to see open times across work and personal.", view.footer)
        assertEquals(listOf("Work: copied Friday. Newer invites may be missing."), view.sources)
        val mine = calendarWeekView(personalOnly(), V83ShellMode.PERSONAL, today)!!
        assertEquals(listOf("Personal calendar: live, read-only."), mine.sources)
    }

    @Test fun `an event from the other side refuses the whole week`() {
        assertNull(calendarWeekView(workOnly().copy(days = listOf(CalendarWeekDay("2026-12-24", listOf(personal), null, true))), V83ShellMode.WORK, today))
        assertNull(calendarWeekView(personalOnly().copy(days = listOf(CalendarWeekDay("2026-12-24", listOf(work), null, null))), V83ShellMode.PERSONAL, today))
        assertNull(calendarWeekView(workOnly(), V83ShellMode.PERSONAL, today))
        assertNull(calendarWeekView(workOnly().copy(personal = "live"), V83ShellMode.WORK, today))
        assertNull(calendarWeekView(personalOnly().copy(workCopy = copy), V83ShellMode.PERSONAL, today))
    }

    @Test fun `a personal event can never link to meeting prep`() {
        val bad = personal.copy(meeting = "m9")
        assertNull(calendarWeekView(personalOnly().copy(days = listOf(CalendarWeekDay("2026-12-24", listOf(bad), null, null))), V83ShellMode.PERSONAL, today))
    }

    @Test fun `open times are refused outside all and from a missing or stale work copy`() {
        val open = listOf(CalendarOpenTime("09:00", "18:00", "all_day"))
        assertNull(calendarWeekView(workOnly().copy(days = listOf(CalendarWeekDay("2026-12-24", listOf(work), open, true))), V83ShellMode.WORK, today))
        assertNull(calendarWeekView(all().copy(workCopy = copy.copy(stale = true)), V83ShellMode.ALL, today))
        val stale = all().copy(workCopy = copy.copy(stale = true), openShown = false, openHidden = "work_copy_stale",
            days = all().days.map { it.copy(open = null) })
        val view = calendarWeekView(stale, V83ShellMode.ALL, today)!!
        assertEquals("Open times are hidden until the work copy is refreshed.", view.footer)
        assertEquals("Work: copied Friday, Dec 18. Newer invites may be missing. This copy is too old to show open times.", view.sources[1])
        val none = stale.copy(workCopy = CalendarWorkCopy(null, null, null, stale = true, mayBeMissing = true), openHidden = "no_work_copy",
            days = listOf(CalendarWeekDay("2026-12-24", listOf(personal), null, false)))
        val bare = calendarWeekView(none, V83ShellMode.ALL, today)!!
        assertEquals("Work: no copy of your work calendar yet.", bare.sources[1])
        assertEquals("The work copy does not reach this day.", bare.days[0].note)
    }

    @Test fun `days must be consecutive from the start`() {
        val gap = all().copy(days = listOf(all().days[0], all().days[1].copy(date = "2026-12-26", events = emptyList())))
        assertNull(calendarWeekView(gap, V83ShellMode.ALL, today))
        assertNull(calendarWeekView(all().copy(start = "2026-12-23"), V83ShellMode.ALL, today))
    }

    @Test fun `an empty day says so`() {
        val quiet = all().copy(days = listOf(CalendarWeekDay("2026-12-24", emptyList(), listOf(CalendarOpenTime("09:00", "18:00", "all_day")), true)))
        val view = calendarWeekView(quiet, V83ShellMode.ALL, today)!!
        assertEquals("Nothing on the calendar.", view.days[0].empty)
        assertEquals("Looks open all day", view.days[0].openLine)
    }

    @Test fun `looks open lists times only`() {
        assertEquals("Looks open until 5:00 PM", looksOpenLine(listOf(CalendarOpenTime("09:00", "17:00", "until"))))
        assertEquals("Looks open 10:30 AM to 1:00 PM, and after 2:00 PM",
            looksOpenLine(listOf(CalendarOpenTime("10:30", "13:00", "between"), CalendarOpenTime("14:00", "18:00", "after"))))
        assertNull(looksOpenLine(emptyList()))
        assertNull(looksOpenLine(null))
        assertNull(looksOpenLine(listOf(CalendarOpenTime("09:00", "17:00", "busy with something"))))
        assertNull(looksOpenLine(listOf(CalendarOpenTime("9am", "17:00", "until"))))
    }

    @Test fun `the work copy line always says when it was copied`() {
        assertEquals("Work: copied Friday. Newer invites may be missing.", workCopyLine(copy))
        assertEquals("Work: copied Friday, Dec 18. Newer invites may be missing.", workCopyLine(copy.copy(ageDays = 7)))
        assertEquals("Work: copied Friday, Dec 18. Newer invites may be missing.", workCopyLine(copy.copy(ageDays = null)))
        assertEquals("Work: no copy of your work calendar yet.", workCopyLine(copy.copy(copiedOn = null)))
        assertEquals("Work: no copy of your work calendar yet.", workCopyLine(copy.copy(copiedOn = "last week")))
    }

    @Test fun `a source line splits into its bold name and the rest and only work is a warning`() {
        assertEquals(CalendarSourceLine("Work:", "copied Friday. Newer invites may be missing.", true), calendarSourceLine(workCopyLine(copy)))
        assertEquals(CalendarSourceLine("Personal calendar:", "live, read-only.", false), calendarSourceLine("Personal calendar: live, read-only."))
        assertEquals(CalendarSourceLine("", "No name here", false), calendarSourceLine(" No name here "))
    }

    @Test fun `clock labels`() {
        assertEquals("12:00 AM", clockLabel("00:00"))
        assertEquals("12:05 PM", clockLabel("12:05"))
        assertNull(clockLabel("24:00"))
        assertNull(clockLabel("9:00"))
    }
}
