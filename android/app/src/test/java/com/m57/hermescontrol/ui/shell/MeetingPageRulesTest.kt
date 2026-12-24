package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.time.LocalDate

// Draft, not compiled or run. Made-up fixture names only.
class MeetingPageRulesTest {
    private val commitment = MeetingCommitment("c1", "Send two references", "you", "2026-12-23", "Fixture call notes", "t1")
    private val bring = MeetingBringUp("b1", "When does the data room open?")
    private val topic = MeetingTopic("q1", "“Does that change your timing?”", "Fixture outlet", "2026-12-24", "Rates came up last time")
    private val last = MeetingLast("2026-12-23", "Intro call")
    private fun full() = MeetingPageResponse("m1", "deal:d1", listOf("goal", "open", "bring_up", "topics", "last"),
        "Find out when the data room opens", listOf(commitment), listOf(bring), listOf(topic), listOf(last))

    @Test fun `sections come in the page order with the goal first`() {
        val view = meetingPageView(full(), "m1")!!
        assertEquals(listOf("Goal", "Still open from last time", "Bring up", "Worth mentioning", "What you’ve touched on"), view.sections.map { it.title })
        assertEquals(MeetingAbout("deal", "d1"), view.about)
    }

    @Test fun `an empty section is left out and must not be listed`() {
        val noTopics = full().copy(topics = emptyList(), sections = listOf("goal", "open", "bring_up", "last"))
        assertEquals(4, meetingPageView(noTopics, "m1")!!.sections.size)
        assertNull(meetingPageView(full().copy(topics = emptyList()), "m1"))
        assertNull(meetingPageView(full().copy(sections = listOf("goal", "open")), "m1"))
        assertNull(meetingPageView(full().copy(sections = listOf("open", "goal", "bring_up", "topics", "last")), "m1"))
    }

    @Test fun `nothing known means no prep page at all`() {
        assertNull(meetingPageView(MeetingPageResponse("m1", sections = emptyList()), "m1"))
        assertNull(meetingPageView(MeetingPageResponse("m1", sections = listOf("goal"), goal = "  "), "m1"))
    }

    @Test fun `a reply for another meeting is refused`() {
        assertNull(meetingPageView(full(), "m2"))
    }

    @Test fun `at most two topics and each must be a question with a source and a reason`() {
        val three = listOf(topic, topic.copy(id = "q2"), topic.copy(id = "q3"))
        assertNull(meetingPageView(full().copy(topics = three), "m1"))
        assertNull(meetingPageView(full().copy(topics = listOf(topic.copy(question = "Rates are steady."))), "m1"))
        assertNull(meetingPageView(full().copy(topics = listOf(topic.copy(source = " "))), "m1"))
        assertNull(meetingPageView(full().copy(topics = listOf(topic.copy(fits = ""))), "m1"))
        assertNull(meetingPageView(full().copy(topics = listOf(topic.copy(asOf = "Dec 24"))), "m1"))
        assertEquals(true, isMeetingQuestion("Is it open yet? "))
        assertEquals(false, isMeetingQuestion("?  It is open."))
    }

    @Test fun `a commitment needs an owner a source and a real date`() {
        assertNull(meetingPageView(full().copy(open = listOf(commitment.copy(owner = "someone"))), "m1"))
        assertNull(meetingPageView(full().copy(open = listOf(commitment.copy(source = ""))), "m1"))
        assertNull(meetingPageView(full().copy(open = listOf(commitment.copy(madeOn = "2026-13-01"))), "m1"))
    }

    @Test fun `one task is one record and cannot show under both headings`() {
        assertNull(meetingPageView(full().copy(bringUp = listOf(bring.copy(taskId = "t1"))), "m1"))
        assertNull(meetingPageView(full().copy(open = listOf(commitment, commitment.copy(id = "c2"))), "m1"))
        assertNull(meetingPageView(full().copy(bringUp = listOf(bring, bring)), "m1"))
    }

    @Test fun `only a deal or a portfolio company can be opened from a meeting`() {
        assertEquals(MeetingAbout("port", "k1"), meetingAbout("port:k1"))
        assertNull(meetingAbout("person:p1"))
        assertNull(meetingAbout("deal:"))
        assertNull(meetingAbout("deal:a:b"))
        assertNull(meetingAbout(null))
    }

    @Test fun `lines under rows`() {
        assertEquals("You owe this · Fixture call notes · 2026-12-23", commitmentLine(commitment))
        assertEquals("They owe this · Fixture call notes · 2026-12-23", commitmentLine(commitment.copy(owner = "them")))
        val view = meetingPageView(full().copy(bringUp = listOf(bring, bring.copy(id = "b2"), bring.copy(id = "b3", done = true))), "m1")!!
        assertEquals("2 things to raise", thingsToRaise(view))
        assertEquals("1 thing to raise", thingsToRaise(meetingPageView(full(), "m1")!!))
        assertEquals("Nothing left to raise", thingsToRaise(meetingPageView(full().copy(bringUp = listOf(bring.copy(done = true))), "m1")!!))
    }

    @Test fun `a topic says where it came from and how new it is in plain words`() {
        val today = LocalDate.parse("2026-12-24")
        assertEquals("Fixture outlet, today", topicLine(topic, today))
        assertEquals("Fixture outlet, yesterday", topicLine(topic.copy(asOf = "2026-12-23"), today))
        assertEquals("Fixture outlet, Dec 20", topicLine(topic.copy(asOf = "2026-12-20"), today))
        assertEquals("Fixture outlet, Dec 30, 2025", topicLine(topic.copy(asOf = "2025-12-30"), today))
    }

    @Test fun `what was touched on leads with a short date and adds the year only when it differs`() {
        val today = LocalDate.parse("2026-12-24")
        assertEquals("Dec 23: Intro call", lastLine(last, today))
        assertEquals("Aug 20, 2025: Intro call", lastLine(last.copy(on = "2025-08-20", text = " Intro call "), today))
        assertEquals("Nov 18", meetingDayLabel("2026-11-18", today))
        assertNull(meetingDayLabel("Nov 18", today))
    }
}
