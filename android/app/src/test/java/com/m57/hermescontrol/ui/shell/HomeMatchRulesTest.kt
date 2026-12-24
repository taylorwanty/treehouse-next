package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

// Draft, not compiled or run. The fixtures are the prototype's made-up Home.
class HomeMatchRulesTest {
    private fun reply(band: String, vararg kinds: String, headline: String? = null) =
        HomeMatchResponse(band, kinds.map { HomeMatchCardRow(it) }, headline)

    private fun titles(view: HomeMatchView?) = view!!.cards.map { it.title }

    @Test fun `morning in All reads as picture 01 from the Briefing down`() {
        val view = homeMatchView(reply("morning", "briefing", "tasks", "today", "people", "reading", "habits"), V83ShellMode.ALL)
        assertEquals("Good morning", view!!.greeting)
        assertEquals(listOf("Briefing", "Today’s plan", "Today", "Reach out today", "Morning reading", null), titles(view))
    }

    @Test fun `midday with a headline reads as picture 02`() {
        val view = homeMatchView(reply("midday", "headline", "next", "nudge", "recap", "tasks", "people", headline = "n11"), V83ShellMode.ALL)
        assertEquals("This afternoon", view!!.greeting)
        assertEquals(listOf(null, "Next", null, "Just out of a meeting?", "Still to do", "Follow-ups"), titles(view))
        assertEquals("n11", view.headline)
    }

    @Test fun `evening reads as picture 03`() {
        val view = homeMatchView(reply("evening", "headline", "returning", "tomorrow", "reading", "people", "needs_booking", headline = "n11"), V83ShellMode.ALL)
        assertEquals("Wrap up the day", view!!.greeting)
        assertEquals(listOf(null, "Today", "Set up tomorrow", "Investment read", "Follow-ups", "Needs booking"), titles(view))
        assertEquals("Still open", homeMatchTitle(HomeMatchKind.TASKS, HomeMatchBand.EVENING))
    }

    @Test fun `work only shows the deals card and no personal card`() {
        val view = homeMatchView(reply("morning", "briefing", "tasks", "today", "deals", "people"), V83ShellMode.WORK)
        assertEquals(listOf("Briefing", "Today’s plan", "Today", "Deals and clients", "Reach out today"), titles(view))
        assertNull(homeMatchView(reply("morning", "briefing", "tasks", "reading"), V83ShellMode.WORK))
        assertNull(homeMatchView(reply("morning", "tasks", "habits"), V83ShellMode.WORK))
        assertNull(homeMatchView(reply("morning", "briefing", "tasks", "today", "deals"), V83ShellMode.ALL))
    }

    @Test fun `personal only shows no work card`() {
        val view = homeMatchView(reply("morning", "tasks", "today", "reading", "habits"), V83ShellMode.PERSONAL)
        assertEquals(listOf("Today’s plan", "Today", "Morning reading", null), titles(view))
        assertNull(homeMatchView(reply("morning", "briefing", "tasks"), V83ShellMode.PERSONAL))
        assertNull(homeMatchView(reply("midday", "next", "recap"), V83ShellMode.PERSONAL))
        assertNull(homeMatchView(reply("morning", "tasks", "people"), V83ShellMode.PERSONAL))
    }

    @Test fun `a reply that is out of order or holds a seventh card or an unknown one is refused`() {
        assertNull(homeMatchView(reply("morning", "tasks", "briefing"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("morning", "tasks", "tasks"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("morning", "briefing", "headline", "tasks", "today", "people", "reading", "habits", headline = "n11"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("morning", "weather"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("late", "tasks"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("morning", "next"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("midday", "headline", "next"), V83ShellMode.ALL))
        assertNull(homeMatchView(reply("midday", "next", headline = "n11"), V83ShellMode.ALL))
        assertEquals(6, HOME_MATCH_CAP)
    }

    @Test fun `returning items stay inside the card the reply put them in`() {
        val view = homeMatchView(HomeMatchResponse("evening", listOf(HomeMatchCardRow("returning", listOf("n8")), HomeMatchCardRow("people"))), V83ShellMode.ALL)
        assertEquals(listOf("n8"), view!!.cards[0].returning)
        assertNull(homeMatchView(HomeMatchResponse("evening", listOf(HomeMatchCardRow("returning", listOf(" ")))), V83ShellMode.ALL))
    }

    @Test fun `card buttons are worded as the prototype words them`() {
        assertEquals("Calendar", homeMatchAction(HomeMatchKind.TODAY))
        assertEquals("Calendar", homeMatchAction(HomeMatchKind.NEEDS_BOOKING))
        assertEquals("Review all", homeMatchAction(HomeMatchKind.PEOPLE))
        assertEquals("See all 5", homeMatchAction(HomeMatchKind.DEALS, 5))
        assertNull(homeMatchAction(HomeMatchKind.DEALS))
        assertEquals("Record", homeMatchAction(HomeMatchKind.RECAP))
        assertEquals("Plan it", homeMatchAction(HomeMatchKind.TOMORROW))
        assertNull(homeMatchAction(HomeMatchKind.TASKS))
    }

    @Test fun `the headline strip says who confirmed it and when`() {
        assertEquals("Confirmed · Wall Street Journal · 11:02 AM", homeHeadlineKicker(true, "Wall Street Journal", "11:02 AM"))
        assertEquals("Wall Street Journal · 11:02 AM", homeHeadlineKicker(false, "Wall Street Journal", "11:02 AM"))
        assertNull(homeHeadlineKicker(true, " ", "11:02 AM"))
        assertEquals("Tap to read. It moves to News once you have.", HOME_MATCH_HEADLINE_HELP)
    }

    @Test fun `the deals line shows in All only and the Briefing reminder at midday only`() {
        assertEquals("5 deals and clients need you", homeDealsLine(5, V83ShellMode.ALL))
        assertEquals("1 deal or client needs you", homeDealsLine(1, V83ShellMode.ALL))
        assertNull(homeDealsLine(0, V83ShellMode.ALL))
        assertNull(homeDealsLine(5, V83ShellMode.WORK))
        assertNull(homeDealsLine(5, V83ShellMode.PERSONAL))
        assertTrue(homeBriefingReminderShown(HomeMatchBand.MIDDAY, V83ShellMode.ALL, false))
        assertFalse(homeBriefingReminderShown(HomeMatchBand.MIDDAY, V83ShellMode.ALL, true))
        assertFalse(homeBriefingReminderShown(HomeMatchBand.MIDDAY, V83ShellMode.ALL, null))
        assertFalse(homeBriefingReminderShown(HomeMatchBand.MORNING, V83ShellMode.ALL, false))
        assertFalse(homeBriefingReminderShown(HomeMatchBand.MIDDAY, V83ShellMode.PERSONAL, false))
    }

    @Test fun `a meeting row names who and how much there is to raise`() {
        assertEquals("Sam Ortega, CFO · 2 things to raise", homeMeetingLine("Sam Ortega, CFO", 2))
        assertEquals("Nina Cole, CFO · 1 thing to raise", homeMeetingLine("Nina Cole, CFO", 1))
        assertEquals("Sam Ortega, CFO", homeMeetingLine("Sam Ortega, CFO", 0))
        assertNull(homeMeetingLine(" ", 0))
    }

    @Test fun `habits meals and the evening tally read as the prototype`() {
        assertEquals("Habits 2/5 · Workouts 1/3", homeHabitsTitle(2, 5, 1, 3))
        assertNull(homeHabitsTitle(6, 5, 1, 3))
        assertEquals("2 meals logged" to "Last: Chicken rice bowl", homeMealsLines(2, "Chicken rice bowl"))
        assertEquals("0 meals logged" to "Last: none yet", homeMealsLines(0, null))
        assertNull(homeMealsLines(0, "Toast"))
        assertEquals("0 tasks done · 0 messages sent · 2 of 5 habits · 2 meals logged", homeEveningTally(V83ShellMode.ALL, 0, 0, 2, 5, 2))
        assertEquals("1 task done · 1 message sent", homeEveningTally(V83ShellMode.WORK, 1, 1, 2, 5, 2))
        assertEquals("3 tasks done · 2 of 5 habits · 2 meals logged", homeEveningTally(V83ShellMode.PERSONAL, 3, 9, 2, 5, 2))
        assertNull(homeEveningTally(V83ShellMode.ALL, -1, 0, 2, 5, 2))
    }
}
