package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.time.LocalDate

// Draft, not compiled or run. Made-up fixture names only.
class FamilyPageRulesTest {
    private val today = LocalDate.parse("2026-12-24")
    private val child = FamilyComingUp("a1", "Fixture Child", "Your nephew", "2027-01-16", 23, turns = 8, giftIdeas = 2)
    private val elder = FamilyTouch("a2", "Fixture Elder", "Family", "2026-12-06", "called", 18, everyDays = 14, due = true)
    private val ownTrip = TripSummary("t2", "personal", "Fixture Lake", "planned", "2027-07-02", "2027-07-06", left = listOf("flights"))
    private val workTrip = TripSummary("t1", "work", "Fixture City", "planned", "2027-01-12", "2027-01-14")
    private fun list() = FamilyPageResponse(listOf(child), listOf(elder), 2)
    private val idea = FamilyGiftIdea("g1", "Fixture kit", 3500, notedOn = "2026-12-20")
    private fun person() = FamilyPersonResponse("a1", "personal", "caesar", "Fixture Child", "Your nephew", FamilyBirthday("2027-01-16", 23, turns = 8),
        listOf(idea), "caesar", listOf(FamilyNote("n1", "2026-12-01", " Likes fixtures. ")), listOf(FamilyGiven("2026-01-16", "birthday", "fixture bricks")))

    @Test fun `the list shows birthdays then personal trips then who to keep in touch with`() {
        val view = familyPageView(list(), AgentRoute.CAESAR, today, listOf(ownTrip))!!
        assertEquals("Family and friends · 2 gift ideas", view.label)
        assertEquals(listOf(FamilyRow("a1", "Fixture Child", "Turns 8 on Sat, Jan 16", "2 gift ideas saved")), view.comingUp)
        assertEquals(listOf("Fixture Lake"), view.trips.map { it.title })
        assertEquals("No flight yet", view.trips[0].statusLine)
        assertEquals(listOf(FamilyRow("a2", "Fixture Elder", "Last called Dec 6", null)), view.keepInTouch)
        assertEquals("Only Caesar sees this. Add notes whenever something comes up, and he brings them back at the right time.", view.foot)
    }

    @Test fun `nothing here is ever shown under Punch`() {
        assertNull(familyPageView(list(), AgentRoute.PUNCH, today))
        assertNull(familyPersonView(person(), AgentRoute.PUNCH, "a1", today))
    }

    @Test fun `a work trip is never listed with family`() {
        assertNull(familyPageView(list(), AgentRoute.CAESAR, today, listOf(workTrip)))
        assertNull(familyPageView(list(), AgentRoute.CAESAR, today, listOf(ownTrip, ownTrip)))
    }

    @Test fun `a list that does not add up is refused`() {
        assertNull(familyPageView(list().copy(comingUp = listOf(child, child)), AgentRoute.CAESAR, today))
        assertNull(familyPageView(list().copy(comingUp = listOf(child.copy(name = " "))), AgentRoute.CAESAR, today))
        assertNull(familyPageView(list().copy(comingUp = listOf(child.copy(days = 22))), AgentRoute.CAESAR, today))
        assertNull(familyPageView(list().copy(comingUp = listOf(child.copy(picked = 3))), AgentRoute.CAESAR, today))
        assertNull(familyPageView(list().copy(comingUp = listOf(child.copy(giftIdeas = 4))), AgentRoute.CAESAR, today))
        val sooner = child.copy(id = "a3", date = "2026-12-30", days = 6)
        assertNull(familyPageView(list().copy(comingUp = listOf(child, sooner), people = 3), AgentRoute.CAESAR, today))
        assertEquals(2, familyPageView(list().copy(comingUp = listOf(sooner, child), people = 3), AgentRoute.CAESAR, today)!!.comingUp.size)
        assertNull(familyPageView(list().copy(keepInTouch = listOf(elder.copy(id = null))), AgentRoute.CAESAR, today))
        assertNull(familyPageView(list().copy(keepInTouch = listOf(elder.copy(daysSince = 17))), AgentRoute.CAESAR, today))
        assertNull(familyPageView(list().copy(people = 1), AgentRoute.CAESAR, today))
    }

    @Test fun `birthday lines never guess an age`() {
        assertEquals("Turns 8 on Sat, Jan 16", birthdayLine("2027-01-16", 23, 8, false, today))
        assertEquals("Birthday on Sat, Jan 16", birthdayLine("2027-01-16", 23, null, false, today))
        assertEquals("Turns 40 today", birthdayLine("2026-12-24", 0, 40, true, today))
        assertEquals("Birthday today", birthdayLine("2026-12-24", 0, null, true, today))
        assertNull(birthdayLine("2026-12-24", 0, 40, false, today))
        assertNull(birthdayLine("Jan 16", 23, 8, false, today))
        assertNull(birthdayLine("2027-01-16", 23, -1, false, today))
    }

    @Test fun `last contact lines`() {
        assertEquals("Last called Dec 6", lastContactLine(elder, today))
        assertEquals("Last saw Dec 6", lastContactLine(elder.copy(how = "saw"), today))
        assertEquals("Last wrote Dec 6", lastContactLine(elder.copy(how = "wrote"), today))
        assertEquals("Last contact Dec 6", lastContactLine(elder.copy(how = null), today))
        assertEquals("Last called Dec 6, 2025", lastContactLine(elder.copy(lastContact = "2025-12-06", daysSince = 383), today))
        assertEquals("Never contacted", lastContactLine(FamilyTouch(everyDays = 30, due = true), today))
        assertNull(lastContactLine(FamilyTouch(everyDays = 30, due = false), today))
        assertNull(lastContactLine(elder.copy(how = "texted"), today))
        assertNull(lastContactLine(elder.copy(due = false), today))
        assertNull(lastContactLine(elder.copy(everyDays = 0), today))
    }

    @Test fun `gift idea counts and prices`() {
        assertNull(giftIdeasLine(0))
        assertEquals("1 gift idea saved", giftIdeasLine(1))
        assertEquals("3 gift ideas saved", giftIdeasLine(3))
        assertEquals("About $35", aboutPrice(3500))
        assertEquals("About $1,200", aboutPrice(119950))
        assertEquals("About $0", aboutPrice(49))
        assertNull(aboutPrice(null))
        assertNull(aboutPrice(-1))
        assertEquals("Family and friends", familyPageView(list().copy(comingUp = listOf(child.copy(giftIdeas = 0))), AgentRoute.CAESAR, today)!!.label)
        assertEquals("Family and friends · 1 gift idea", familyPageView(list().copy(comingUp = listOf(child.copy(giftIdeas = 1))), AgentRoute.CAESAR, today)!!.label)
    }

    @Test fun `one person shows the birthday the ideas the notes and what was given`() {
        val view = familyPersonView(person(), AgentRoute.CAESAR, "a1", today)!!
        assertEquals("Your nephew", view.label)
        assertEquals("Turns 8 on Sat, Jan 16", view.line)
        assertEquals(listOf(FamilyIdeaRow("g1", "Fixture kit", "About $35", false)), view.ideas)
        assertEquals(listOf("Likes fixtures."), view.notes)
        assertEquals(listOf("Birthday 2026: fixture bricks"), view.given)
        val quiet = person().copy(birthday = null, keepInTouch = FamilyTouch(lastContact = "2026-12-06", how = "called", daysSince = 18, everyDays = 14, due = true))
        assertEquals("Last called Dec 6", familyPersonView(quiet, AgentRoute.CAESAR, "a1", today)!!.line)
        assertNull(familyPersonView(person().copy(birthday = null), AgentRoute.CAESAR, "a1", today)!!.line)
    }

    @Test fun `a picked idea must carry its task and is not offered again`() {
        val picked = person().copy(giftIdeas = listOf(idea.copy(picked = true, taskId = "t1")))
        assertEquals(true, familyPersonView(picked, AgentRoute.CAESAR, "a1", today)!!.ideas[0].picked)
        assertNull(familyPersonView(person().copy(giftIdeas = listOf(idea.copy(picked = true))), AgentRoute.CAESAR, "a1", today))
        assertNull(familyPersonView(person().copy(giftIdeas = listOf(idea.copy(taskId = "t1"))), AgentRoute.CAESAR, "a1", today))
    }

    @Test fun `a page for someone else or not marked personal is refused`() {
        assertNull(familyPersonView(person(), AgentRoute.CAESAR, "a2", today))
        assertNull(familyPersonView(person().copy(side = "work"), AgentRoute.CAESAR, "a1", today))
        assertNull(familyPersonView(person().copy(agent = "punch"), AgentRoute.CAESAR, "a1", today))
        assertNull(familyPersonView(person().copy(ideasBy = "punch"), AgentRoute.CAESAR, "a1", today))
        assertNull(familyPersonView(person().copy(giftIdeas = listOf(idea, idea)), AgentRoute.CAESAR, "a1", today))
        assertNull(familyPersonView(person().copy(giftIdeas = List(4) { idea.copy(id = "g$it") }), AgentRoute.CAESAR, "a1", today))
        assertNull(familyPersonView(person().copy(notes = listOf(FamilyNote("n1", "yesterday", "Text"))), AgentRoute.CAESAR, "a1", today))
    }

    @Test fun `given lines say what it was for`() {
        assertEquals("Holiday 2025: fixture book", givenLine(FamilyGiven("2025-12-25", "holiday", " fixture book ")))
        assertEquals("Mar 3, 2026: fixture card", givenLine(FamilyGiven("2026-03-03", "other", "fixture card")))
        assertNull(givenLine(FamilyGiven("2026-03-03", "wedding", "fixture card")))
        assertNull(givenLine(FamilyGiven("2026-03-03", "other", " ")))
        assertNull(givenLine(FamilyGiven("March", "other", "fixture card")))
    }
}
