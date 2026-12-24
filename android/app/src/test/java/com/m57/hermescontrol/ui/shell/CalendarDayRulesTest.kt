package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime

// Draft, not compiled or run. Made-up fixture names only.
class CalendarDayRulesTest {
    private val today = LocalDate.parse("2026-12-24")
    private val copy = CalendarWorkCopy("2026-12-18", 6, "2026-12-31", stale = false, mayBeMissing = true)
    private val meeting = CalendarNextEvent("w1", "work", "2026-12-24T11:00", meeting = "m1")
    private val appointment = CalendarNextEvent("p1", "personal", "2026-12-24T15:00")
    private val dinner = CalendarNextEvent("w2", "work", "2027-01-07T18:00")
    private val birthday = CalendarNextEvent("p2", "personal", "2027-01-16", allDay = true)
    private val workTrip = TripSummary("t1", "work", "Fixture City", "planned", "2027-01-12", "2027-01-14", left = listOf("flights", "hotel", "meetings"), peopleToSee = 3)
    private val ownTrip = TripSummary("t2", "personal", "Fixture Lake", "planned", "2027-07-02", "2027-07-06", left = listOf("flights"))
    private fun all(vararg events: CalendarNextEvent = arrayOf(birthday, dinner, appointment, meeting)) =
        CalendarDayResponse("all", events.toList(), copy, "live")
    private fun workOnly() = CalendarDayResponse("work", listOf(meeting, dinner), copy, null)
    private fun personalOnly() = CalendarDayResponse("personal", listOf(appointment, birthday), null, "live")

    @Test fun `rows come out in time order with a meeting today read as on Home`() {
        val view = calendarDayView(all(), V83ShellMode.ALL, today, mapOf("w1" to "Fixture check-in", "w2" to "Fixture dinner"),
            mapOf("p1" to "Fixture appointment", "p2" to "Fixture birthday"), mapOf("m1" to "Fixture Person, CFO · 2 things to raise"))!!
        assertEquals(listOf("Fixture check-in", "Fixture appointment", "Fixture dinner", "Fixture birthday"), view.next.map { it.title })
        assertEquals("11:00 AM", view.next[0].over)
        assertEquals("Fixture Person, CFO · 2 things to raise", view.next[0].line)
        assertNull(view.next[0].sideLabel)
        assertEquals("m1", view.next[0].meeting)
        assertEquals(listOf("Today, 3:00 PM", "Thu, Jan 7, 6:00 PM", "Sat, Jan 16"), view.next.drop(1).map { it.line })
        assertEquals(listOf("Personal", "Work", "Personal"), view.next.drop(1).map { it.sideLabel })
        assertNull(view.nextEmpty)
        assertEquals(listOf("Personal calendar: live, read-only.", "Work: copied Friday. Newer invites may be missing."), view.sources)
    }

    @Test fun `a title is never taken from the map of the other side`() {
        val view = calendarDayView(all(), V83ShellMode.ALL, today, mapOf("p1" to "Wrong side"), mapOf("w1" to "Wrong side", "w2" to "Wrong side"))!!
        assertEquals(listOf("Work event", "Personal event", "Work event", "Personal event"), view.next.map { it.title })
        assertNull(view.next[0].line)
    }

    @Test fun `an event or a trip from the other side refuses the whole page`() {
        assertNull(calendarDayView(workOnly().copy(next = listOf(appointment)), V83ShellMode.WORK, today))
        assertNull(calendarDayView(personalOnly().copy(next = listOf(meeting)), V83ShellMode.PERSONAL, today))
        assertNull(calendarDayView(workOnly(), V83ShellMode.PERSONAL, today))
        assertNull(calendarDayView(workOnly().copy(personal = "live"), V83ShellMode.WORK, today))
        assertNull(calendarDayView(personalOnly().copy(workCopy = copy), V83ShellMode.PERSONAL, today))
        assertNull(calendarDayView(workOnly(), V83ShellMode.WORK, today, personalTrips = listOf(ownTrip)))
        assertNull(calendarDayView(personalOnly(), V83ShellMode.PERSONAL, today, workTrips = listOf(workTrip)))
        assertNull(calendarDayView(all(), V83ShellMode.ALL, today, workTrips = listOf(ownTrip)))
        assertNull(calendarDayView(all(), V83ShellMode.ALL, today, personalTrips = listOf(workTrip)))
    }

    @Test fun `a personal event can never link to meeting prep`() {
        assertNull(calendarDayView(personalOnly().copy(next = listOf(appointment.copy(meeting = "m1"))), V83ShellMode.PERSONAL, today))
    }

    @Test fun `an event that is past or doubled or not understood refuses the page`() {
        assertNull(calendarDayView(all(appointment.copy(start = "2026-12-23T15:00")), V83ShellMode.ALL, today))
        assertNull(calendarDayView(all(appointment, appointment), V83ShellMode.ALL, today))
        assertNull(calendarDayView(all(appointment.copy(start = "3 PM")), V83ShellMode.ALL, today))
        assertNull(calendarDayView(all(birthday.copy(start = "2027-01-16T09:00")), V83ShellMode.ALL, today))
        assertNull(calendarDayView(all(appointment.copy(side = "family")), V83ShellMode.ALL, today))
        assertNull(calendarDayView(all(appointment.copy(id = " ")), V83ShellMode.ALL, today))
    }

    @Test fun `a meeting on a later day is a plain work row that still opens`() {
        val later = meeting.copy(start = "2026-12-28T09:30")
        val row = calendarDayView(all(later), V83ShellMode.ALL, today, mapOf("w1" to "Fixture review"), meetingLines = mapOf("m1" to "Not shown"))!!.next[0]
        assertNull(row.over)
        assertEquals("Mon, Dec 28, 9:30 AM", row.line)
        assertEquals("Work", row.sideLabel)
        assertEquals("m1", row.meeting)
    }

    @Test fun `an empty calendar says so and still says where it comes from`() {
        val view = calendarDayView(personalOnly().copy(next = emptyList()), V83ShellMode.PERSONAL, today)!!
        assertEquals("Nothing on the calendar.", view.nextEmpty)
        assertEquals(listOf("Personal calendar: live, read-only."), view.sources)
        assertTrue(view.trips.isEmpty())
    }

    @Test fun `trips are listed work first and each side only when it is on screen`() {
        val view = calendarDayView(all(), V83ShellMode.ALL, today, workTrips = listOf(workTrip), personalTrips = listOf(ownTrip))!!
        assertEquals(listOf("Fixture City", "Fixture Lake"), view.trips.map { it.title })
        assertEquals(listOf(true, false), view.trips.map { it.work })
        val mine = calendarDayView(personalOnly(), V83ShellMode.PERSONAL, today, personalTrips = listOf(ownTrip))!!
        assertEquals(listOf("Fixture Lake"), mine.trips.map { it.title })
        assertNull(calendarDayView(all(), V83ShellMode.ALL, today, workTrips = listOf(workTrip, workTrip)))
    }

    @Test fun `a trip row says what is not booked yet and who there is to see`() {
        val row = tripRowView(workTrip, AgentRoute.PUNCH)!!
        assertEquals("Tue, Jan 12 to Thu, Jan 14", row.datesLine)
        assertEquals("No flight or hotel yet · 3 people to see", row.statusLine)
        assertTrue(row.warn)
        assertEquals("No flight yet", tripRowView(ownTrip, AgentRoute.CAESAR)!!.statusLine)
        assertEquals("No hotel yet · 1 person to see", tripRowView(workTrip.copy(left = listOf("hotel"), peopleToSee = 1), AgentRoute.PUNCH)!!.statusLine)
        val booked = tripRowView(workTrip.copy(left = listOf("meetings"), peopleToSee = 0), AgentRoute.PUNCH)!!
        assertEquals("Booked", booked.statusLine)
        assertEquals(false, booked.warn)
        assertEquals("Idea: week of Feb 8, dates not set", tripRowView(workTrip.copy(status = "idea", start = null, end = null, weekOf = "2027-02-08"), AgentRoute.PUNCH)!!.datesLine)
    }

    @Test fun `a trip row is refused for the other side or when it makes no sense`() {
        assertNull(tripRowView(workTrip, AgentRoute.CAESAR))
        assertNull(tripRowView(ownTrip, AgentRoute.PUNCH))
        assertNull(tripRowView(workTrip.copy(status = "over"), AgentRoute.PUNCH))
        assertNull(tripRowView(workTrip.copy(status = "cancelled"), AgentRoute.PUNCH))
        assertNull(tripRowView(workTrip.copy(left = listOf("hotel", "flights")), AgentRoute.PUNCH))
        assertNull(tripRowView(workTrip.copy(left = listOf("flights", "flights")), AgentRoute.PUNCH))
        assertNull(tripRowView(ownTrip.copy(left = listOf("meetings")), AgentRoute.CAESAR))
        assertNull(tripRowView(ownTrip.copy(peopleToSee = 2), AgentRoute.CAESAR))
        assertNull(tripRowView(workTrip.copy(peopleToSee = -1), AgentRoute.PUNCH))
        assertNull(tripRowView(workTrip.copy(end = "2027-01-10"), AgentRoute.PUNCH))
        assertNull(tripRowView(workTrip.copy(place = " "), AgentRoute.PUNCH))
    }

    @Test fun `when lines`() {
        assertEquals("Today", nextWhenLine(today, null, today))
        assertEquals("Today, 3:00 PM", nextWhenLine(today, LocalDateTime.parse("2026-12-24T15:00"), today))
        assertEquals("Fri, Dec 25", nextWhenLine(today.plusDays(1), null, today))
        assertEquals(listOf("Today and next", "This week"), CalendarPageTab.entries.map { it.label })
    }
}
