package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.time.LocalDate

// Draft, not compiled or run. Made-up fixture names only.
class TripPageRulesTest {
    private val today = LocalDate.parse("2026-12-24")
    private val delta = TripStepLink("Open Delta", "https://www.delta.com")
    private val marriott = TripStepLink("Open Marriott", "https://www.marriott.com")
    private val workTrip = TripSummary("t1", "work", "Fixture City", "planned", "2027-01-12", "2027-01-14", left = listOf("flights", "hotel", "meetings"), peopleToSee = 2)
    private val ownTrip = TripSummary("t2", "personal", "Fixture Lake", "planned", "2027-07-02", "2027-07-06", left = listOf("flights"))
    private val fresh = TripPerson("prospect", "p1", "Fixture Founder", lastContact = null, action = "draft", needsConfirmation = true)
    private val quiet = TripPerson("quiet_contact", "p2", "Fixture Partner", lastContact = "2026-10-02", daysQuiet = 102, action = "draft", needsConfirmation = true)
    private val written = TripPerson("prospect", "p3", "Fixture Maker", lastContact = "2026-11-12", daysQuiet = 61, outreach = "sent", sentOn = "2026-12-21")
    private fun people(vararg rows: TripPerson = arrayOf(fresh, written, quiet)) =
        TripPeopleResponse("t1", "Fixture City", rows.toList(), note = "Nothing is booked or sent. Each step waits for you.")

    @Test fun `a work trip shows its dates its steps the people to see and the debrief line`() {
        val view = tripPageView(workTrip, AgentRoute.PUNCH, today, people())!!
        assertEquals("Tue, Jan 12 to Thu, Jan 14", view.datesLine)
        assertEquals("Fixture City", view.place)
        assertEquals("Punch is helping with this one.", view.helper)
        assertEquals(listOf(TripStepCard("flights", "Flight", false, "Not booked", delta), TripStepCard("hotel", "Hotel", false, "Not booked", marriott)), view.steps)
        assertEquals(listOf("Fixture Founder", "Fixture Maker", "Fixture Partner"), view.people!!.rows.map { it.name })
        assertEquals(listOf("Never contacted", "Hasn’t replied to you", "Last contact Oct 2"), view.people!!.rows.map { it.line })
        assertEquals(listOf(true, false, true), view.people!!.rows.map { it.offersDraft })
        assertEquals("On your last day, Punch asks what worked and what to change. Your answers shape the next trip plan.", view.after)
    }

    @Test fun `a personal trip belongs to Caesar and never carries people to see`() {
        val view = tripPageView(ownTrip, AgentRoute.CAESAR, today)!!
        assertEquals("Caesar is helping with this one.", view.helper)
        assertEquals(listOf("Not booked", "Booked"), view.steps.map { it.status })
        assertNull(view.people)
        assertNull(tripPageView(ownTrip, AgentRoute.CAESAR, today, people().copy(trip = "t2")))
        assertNull(tripPageView(ownTrip, AgentRoute.PUNCH, today))
        assertNull(tripPageView(workTrip, AgentRoute.CAESAR, today))
    }

    @Test fun `an idea has no debrief card and a finished trip has no page`() {
        val idea = workTrip.copy(status = "idea", start = null, end = null, weekOf = "2027-02-08")
        val view = tripPageView(idea, AgentRoute.PUNCH, today)!!
        assertEquals("Idea: week of Feb 8, dates not set", view.datesLine)
        assertNull(view.after)
        assertNull(tripPageView(workTrip.copy(status = "over"), AgentRoute.PUNCH, today))
        assertNull(tripPageView(workTrip.copy(status = "cancelled"), AgentRoute.PUNCH, today))
    }

    @Test fun `a step still to do has its one fixed link and a booked step has none`() {
        assertEquals(mapOf("flights" to delta, "hotel" to marriott), TRIP_STEP_LINKS)
        assertEquals(delta, tripStepCard("flights", listOf("flights", "hotel"))!!.link)
        assertNull(tripStepCard("flights", listOf("hotel"))!!.link)
        val trip = workTrip.copy(place = "Fixture Harbor", start = "2027-02-08", end = "2027-02-10")
        val links = tripPageView(trip, AgentRoute.PUNCH, today)!!.steps.map { it.link!!.address }
        assertEquals(listOf("https://www.delta.com", "https://www.marriott.com"), links)
    }

    @Test fun `step cards are for the flight and the hotel only`() {
        assertEquals(TripStepCard("flights", "Flight", true, "Booked"), tripStepCard("flights", listOf("hotel")))
        assertEquals(TripStepCard("hotel", "Hotel", false, "Not booked", marriott), tripStepCard("hotel", listOf("hotel")))
        assertNull(tripStepCard("meetings", listOf("meetings")))
        assertNull(tripStepCard("dinner", emptyList()))
    }

    @Test fun `the line under a person says the newest thing that is known`() {
        assertEquals("Never contacted", tripPersonLine(fresh, today))
        assertEquals("Last contact Oct 2", tripPersonLine(quiet, today))
        assertEquals("Last contact Oct 2, 2025", tripPersonLine(quiet.copy(lastContact = "2025-10-02"), today))
        assertEquals("Hasn’t replied to you", tripPersonLine(written, today))
        assertEquals("You wrote today", tripPersonLine(written.copy(sentOn = "2026-12-24"), today))
        assertEquals("Last contact Nov 12", tripPersonLine(written.copy(outreach = "draft", sentOn = null), today))
        assertNull(tripPersonLine(written.copy(sentOn = null), today))
        assertNull(tripPersonLine(written.copy(sentOn = "2026-12-25"), today))
        assertNull(tripPersonLine(written.copy(outreach = "replied"), today))
        assertNull(tripPersonLine(quiet.copy(lastContact = "2026-12-25"), today))
        assertNull(tripPersonLine(quiet.copy(lastContact = "October"), today))
        assertNull(tripPersonLine(quiet.copy(sentOn = "2026-12-21"), today))
    }

    @Test fun `a draft is offered only where no message exists and only with his go ahead`() {
        assertNull(tripPeopleCard(people(written.copy(action = "draft", needsConfirmation = true)), "t1", today))
        assertNull(tripPeopleCard(people(fresh.copy(needsConfirmation = false)), "t1", today))
        assertNull(tripPeopleCard(people(fresh.copy(action = null, needsConfirmation = false)), "t1", today))
        assertNull(tripPeopleCard(people(fresh.copy(action = "write")), "t1", today))
        val started = written.copy(outreach = "draft", sentOn = null)
        assertEquals(listOf(false), tripPeopleCard(people(started), "t1", today)!!.rows.map { it.offersDraft })
    }

    @Test fun `people that do not add up are refused`() {
        assertNull(tripPeopleCard(people(), "t9", today))
        assertNull(tripPeopleCard(people(fresh, fresh), "t1", today))
        assertNull(tripPeopleCard(people(fresh.copy(kind = "colleague")), "t1", today))
        assertNull(tripPeopleCard(people(fresh.copy(name = " ")), "t1", today))
        assertNull(tripPeopleCard(people().copy(more = -1), "t1", today))
        assertNull(tripPeopleCard(people(*Array(6) { fresh.copy(id = "p$it") }), "t1", today))
        assertNull(tripPeopleCard(people().copy(nobody = "No one on record there yet."), "t1", today))
        assertNull(tripPeopleCard(people().copy(people = emptyList()), "t1", today))
        val colleague = TripColleague("colleague", "c1", "Fixture Colleague", "Fixture City office", "heads_up", true)
        assertNull(tripPeopleCard(people().copy(colleagues = listOf(colleague.copy(needsTaylor = false))), "t1", today))
        assertEquals(3, tripPeopleCard(people().copy(colleagues = listOf(colleague)), "t1", today)!!.rows.size)
    }

    @Test fun `an empty list says so and a longer one says how many are not shown`() {
        val nobody = tripPeopleCard(people().copy(people = emptyList(), nobody = "No one on record there yet."), "t1", today)!!
        assertEquals("No one on record there yet.", nobody.empty)
        assertEquals(emptyList<TripPersonRow>(), nobody.rows)
        assertEquals("2 more not shown.", tripPeopleCard(people().copy(more = 2), "t1", today)!!.more)
        assertEquals("1 more not shown.", tripPeopleCard(people().copy(more = 1), "t1", today)!!.more)
        assertNull(tripPeopleCard(people(), "t1", today)!!.more)
    }
}
