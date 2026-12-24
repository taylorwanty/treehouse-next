package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

// Draft, not compiled or run. The fixtures are the prototype's made-up status pages.
class StatusPagesRulesTest {
    private val briefing = RoutineRow("r1", "Morning Briefing", "Weekdays 6:10 AM", "ran", "Ran today")
    private val backup = RoutineRow("r2", "Vault backup", "Nightly", "missed", "Missed last night", true)
    private fun routines(vararg rows: RoutineRow) = RoutinesResponse(rows.toList(), rows.size, rows.count { it.status == "missed" }, 0, "${rows.size} scheduled", true)

    private val punch = UsageRow("u1", "Punch", 62, 62, "62% of this week · resets Monday", "agent")
    private val chats = UsageRow("u4", "Your Claude chats", null, null, "Reported by you, not read automatically", "you")

    private val letters = ConnectionRow("c1", "Newsletters", "live", "working", "Working, 8:10 AM today")
    private val linkedin = ConnectionRow("c3", "LinkedIn", "web_signin", "not_working", "Signed out. Last worked Nov 13", true, true)
    private fun connections(vararg rows: ConnectionRow) = ConnectionsResponse(rows.toList(), rows.count { it.reconnect }, 0, "1 needs reconnecting")

    @Test fun `routines read as picture 17 with what happened at the right`() {
        val view = routinesView(routines(briefing, backup))!!
        assertEquals("Routines", view.title)
        assertEquals("What runs by itself, and whether it ran. View only.", view.help)
        assertEquals(StatusLine("r1", "Morning Briefing", "Weekdays 6:10 AM", false, right = "Ran today"), view.lines[0])
        assertTrue(view.lines[1].attention)
        assertEquals("Missed last night", view.lines[1].right)
    }

    @Test fun `a routines reply that is not view only or miscounts is refused`() {
        assertNull(routinesView(routines(briefing).copy(viewOnly = false)))
        assertNull(routinesView(routines(briefing).copy(scheduled = 2)))
        assertNull(routinesView(routines(briefing, briefing)))
        assertNull(routinesView(routines(briefing.copy(status = "paused"))))
        assertNull(routinesView(routines(briefing.copy(line = " "))))
        assertTrue("missed" in ROUTINE_STATUSES)
    }

    @Test fun `usage shows a bar only where a number was read`() {
        val view = usageView(UsageResponse(listOf(punch, chats), "Punch has used 62% of this week"))!!
        assertEquals("Usage", view.title)
        assertEquals("How much of each plan is used.", view.help)
        assertEquals(62, view.lines[0].bar)
        assertNull(view.lines[1].bar)
        assertEquals("Reported by you, not read automatically", view.lines[1].line)
        assertEquals("Punch has used 62% of this week", view.summary)
        assertNull(usageView(UsageResponse(listOf(punch.copy(percent = 0, bar = 0))))!!.lines[0].bar)
    }

    @Test fun `a usage row with a bar and no number or a bar past the end is refused`() {
        assertNull(usageView(UsageResponse(listOf(punch.copy(percent = null)))))
        assertNull(usageView(UsageResponse(listOf(punch.copy(bar = 140)))))
        assertNull(usageView(UsageResponse(listOf(punch.copy(reportedBy = "guess")))))
        assertNull(usageView(UsageResponse(listOf(punch, punch))))
    }

    @Test fun `connections read as picture 19 and Reconnect shows only where the reply says`() {
        val view = connectionsView(connections(letters, linkedin))!!
        assertEquals("Connections", view.title)
        assertNull(view.help)
        assertEquals(listOf(false, true), view.lines.map { it.reconnect })
        assertEquals("Signed out. Last worked Nov 13", view.lines[1].line)
        assertEquals("1 needs reconnecting", view.summary)
        assertEquals("Reconnect", RECONNECT_BUTTON)
    }

    @Test fun `a Reconnect button on a line that does not need him is refused`() {
        assertNull(connectionsView(connections(letters.copy(reconnect = true))))
        assertNull(connectionsView(connections(linkedin.copy(how = "file"))))
        assertNull(connectionsView(connections(letters, linkedin).copy(needsReconnecting = 0)))
        assertNull(connectionsView(connections(letters.copy(state = "asleep"))))
        assertNull(connectionsView(connections(letters.copy(how = "carrier pigeon"))))
    }

    @Test fun `the reconnect sheet tells him to sign in himself`() {
        assertEquals("Reconnect LinkedIn", reconnectTitle("LinkedIn"))
        assertNull(reconnectTitle(" "))
        assertEquals("You’d sign in yourself on the Mac’s own browser. Your agents never see the password.", RECONNECT_BODY)
        assertEquals("I’ve signed in", RECONNECT_DONE)
    }

    @Test fun `the status menu reads as picture 13`() {
        assertEquals("Status", STATUS_MENU_TITLE)
        assertEquals("Connected, checked just now", macStatusLine(true, null, 0, null))
        assertEquals("Connected, checked 9:41 AM", macStatusLine(true, null, 12, "9:41 AM"))
        assertEquals("Connected", macStatusLine(true, null, null, null))
        assertEquals("Offline since 12:06 PM", macStatusLine(false, "12:06 PM", 40, "11:50 AM"))
        assertEquals("Offline", macStatusLine(false, null, null, null))
        assertEquals("Online", agentsStatusLine(true))
        assertEquals("Can’t be reached", agentsStatusLine(false))
        val rows = statusMenuRows("4 open · 1 waiting on you", "6 scheduled · 1 missed", " ", "1 needs reconnecting")
        assertEquals(listOf("Projects", "Routines", "Usage", "Connections"), rows.map { it.first.label })
        assertEquals(listOf("4 open · 1 waiting on you", "6 scheduled · 1 missed", null, "1 needs reconnecting"), rows.map { it.second })
    }

    @Test fun `the offline banner reads as picture 43 and goes when the Mac is back`() {
        assertEquals("Mac offline since 12:06 PM. Showing saved information. New messages will wait and send once.", offlineBannerLine(false, "12:06 PM"))
        assertEquals("Mac offline. Showing saved information. New messages will wait and send once.", offlineBannerLine(false, null))
        assertNull(offlineBannerLine(true, "12:06 PM"))
        assertEquals("Close", SHEET_CLOSE)
    }
}
