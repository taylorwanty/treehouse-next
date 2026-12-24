package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class TripPlanRulesTest {
    private val lesson = TripLesson("l1", "Book the earlier flight", "change", "flights", "t0", "Fixture City", "2026-11-02")
    private fun steps(vararg keys: String) = keys.map { TripStep(it, it.replaceFirstChar { c -> c.uppercase() }, "to_do") }
    private fun workPlan() = TripPlan("work", "Fixture Town", "r1", "2026-12-24", TripDates(weekOf = "2027-02-08"),
        listOf(TripStep("flights", "Flights", "to_do", listOf("l1")), TripStep("hotel", "Hotel", "to_do"), TripStep("meetings", "Meetings set up", "to_do")),
        listOf(lesson))
    private fun propose(plan: TripPlan = workPlan()) = TripPlanResponse("propose", needsConfirmation = true, plan = plan)

    @Test fun `a work plan follows the usual checklist and says which lesson it used`() {
        val view = tripPlanView(propose(), AgentRoute.PUNCH) as TripPlanView.Proposal
        assertEquals("Punch started a plan", view.heading)
        assertEquals("Idea: week of Feb 8, dates not set", view.datesLine)
        assertEquals("From your reminder on Thu, Dec 24. Punch is helping with this one.", view.sourceLine)
        assertEquals(listOf("Flights", "Hotel", "Meetings set up"), view.steps.map { it.label })
        assertEquals(listOf("From your Fixture City trip: “Book the earlier flight” I’ve planned around that."), view.steps[0].lessons)
        assertEquals("Nothing is booked or sent. Each step waits for you.", view.footer)
        assertTrue(view.tentative)
    }

    @Test fun `an existing trip is opened and never proposed twice`() {
        assertEquals(TripPlanView.Open("t7"), tripPlanView(TripPlanResponse("open", trip = "t7"), AgentRoute.PUNCH))
        assertNull(tripPlanView(TripPlanResponse("open", trip = " "), AgentRoute.PUNCH))
        assertNull(tripPlanView(TripPlanResponse("open", trip = "t7", plan = workPlan()), AgentRoute.PUNCH))
    }

    @Test fun `a proposal must ask for confirmation`() {
        assertNull(tripPlanView(propose().copy(needsConfirmation = false), AgentRoute.PUNCH))
        assertNull(tripPlanView(propose().copy(action = "book"), AgentRoute.PUNCH))
    }

    @Test fun `a work plan never shows under Caesar and a personal plan never under Punch`() {
        assertNull(tripPlanView(propose(), AgentRoute.CAESAR))
        val personal = workPlan().copy(side = "personal", steps = steps("flights", "hotel"), lessonsUsed = emptyList())
        assertNull(tripPlanView(propose(personal), AgentRoute.PUNCH))
        val view = tripPlanView(propose(personal), AgentRoute.CAESAR) as TripPlanView.Proposal
        assertEquals("Caesar started a plan", view.heading)
        assertEquals(2, view.steps.size)
    }

    @Test fun `a checklist that is not the usual one or a step already ticked is refused`() {
        assertNull(tripPlanView(propose(workPlan().copy(steps = steps("flights", "hotel"))), AgentRoute.PUNCH))
        assertNull(tripPlanView(propose(workPlan().copy(steps = steps("hotel", "flights", "meetings"))), AgentRoute.PUNCH))
        val ticked = workPlan().steps.map { if (it.key == "hotel") it.copy(state = "booked") else it }
        assertNull(tripPlanView(propose(workPlan().copy(steps = ticked)), AgentRoute.PUNCH))
    }

    @Test fun `a step cannot cite a lesson the plan does not carry`() {
        assertNull(tripPlanView(propose(workPlan().copy(lessonsUsed = emptyList())), AgentRoute.PUNCH))
        assertNull(tripPlanView(propose(workPlan().copy(lessonsUsed = listOf(lesson.copy(kind = "maybe")))), AgentRoute.PUNCH))
    }

    @Test fun `an idea shows its week alone and tentative is said only once dates are set`() {
        val idea = tripPlanView(propose(), AgentRoute.PUNCH) as TripPlanView.Proposal
        assertEquals("Idea: week of Feb 8, dates not set", tripHeaderLine(idea))
        val dated = workPlan().copy(dates = TripDates("2027-02-09", "2027-02-11"))
        assertEquals("Tue, Feb 9 to Thu, Feb 11 · tentative", tripHeaderLine(tripPlanView(propose(dated), AgentRoute.PUNCH) as TripPlanView.Proposal))
        val firm = workPlan().copy(dates = TripDates("2027-02-09", "2027-02-11", tentative = false))
        assertEquals("Tue, Feb 9 to Thu, Feb 11", tripHeaderLine(tripPlanView(propose(firm), AgentRoute.PUNCH) as TripPlanView.Proposal))
    }

    @Test fun `lessons are listed once under the steps in step order`() {
        val twice = workPlan().copy(steps = listOf(TripStep("flights", "Flights", "to_do", listOf("l1")), TripStep("hotel", "Hotel", "to_do", listOf("l1")),
            TripStep("meetings", "Meetings set up", "to_do")))
        val view = tripPlanView(propose(twice), AgentRoute.PUNCH) as TripPlanView.Proposal
        assertEquals(listOf("From your Fixture City trip: “Book the earlier flight” I’ve planned around that."), tripLessonLines(view))
        val none = workPlan().copy(steps = steps("flights", "hotel", "meetings").map { it.copy(label = "Step") }, lessonsUsed = emptyList())
        assertEquals(emptyList<String>(), tripLessonLines(tripPlanView(propose(none), AgentRoute.PUNCH) as TripPlanView.Proposal))
    }

    @Test fun `dates lines`() {
        assertEquals("Tue, Jan 12 to Thu, Jan 14", tripDatesLine(TripDates("2027-01-12", "2027-01-14", tentative = false)))
        assertEquals("Tue, Jan 12", tripDatesLine(TripDates("2027-01-12", "2027-01-12")))
        assertEquals("Dates not set", tripDatesLine(TripDates()))
        assertNull(tripDatesLine(TripDates("2027-01-14", "2027-01-12")))
        assertNull(tripDatesLine(TripDates("2027-01-12")))
        assertNull(tripDatesLine(TripDates(weekOf = "next month")))
    }

    @Test fun `checklists by side`() {
        assertEquals(listOf("flights", "hotel", "meetings"), tripChecklist("work"))
        assertEquals(listOf("flights", "hotel"), tripChecklist("personal"))
        assertNull(tripChecklist("all"))
        assertEquals("work", tripSideFor(AgentRoute.PUNCH))
        assertEquals("personal", tripSideFor(AgentRoute.CAESAR))
    }
}
