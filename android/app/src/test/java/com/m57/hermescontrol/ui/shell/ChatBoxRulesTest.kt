package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

// Draft, not compiled or run. The prototype's made-up messages only.
class ChatBoxRulesTest {
    private val asked = ChatLine("m1", true, AgentRoute.PUNCH, "What do we know about Harbor Robotics?", "Sent")
    private val answer = ChatLine("m2", false, AgentRoute.PUNCH, "Here is what I have.")
    private val meal = ChatLine("m3", true, AgentRoute.CAESAR, "Log eggs and toast", "Waiting for the Mac")

    @Test fun `the title is Ask Treehouse in all and the agent otherwise`() {
        assertEquals("Ask Treehouse", chatTitle(V83ShellMode.ALL))
        assertEquals(AgentRoute.PUNCH.label, chatTitle(V83ShellMode.WORK))
        assertEquals(AgentRoute.CAESAR.label, chatTitle(V83ShellMode.PERSONAL))
        assertEquals("Just ask. It goes to the right agent, and you can switch it before it sends.", CHAT_ALL_HINT)
    }

    @Test fun `his messages are coloured by where they went and a reply is not`() {
        assertEquals(ChatBubble.MINE_TO_PUNCH, chatBubble(asked))
        assertEquals(ChatBubble.MINE_TO_CAESAR, chatBubble(meal))
        assertEquals(ChatBubble.THEIRS, chatBubble(answer))
    }

    @Test fun `in all every line names its agent and with one agent only his status shows`() {
        assertEquals("Sent · ${AgentRoute.PUNCH.label}", chatStatusLine(asked, V83ShellMode.ALL))
        assertEquals(AgentRoute.PUNCH.label, chatStatusLine(answer, V83ShellMode.ALL))
        assertEquals("Waiting for the Mac · ${AgentRoute.CAESAR.label}", chatStatusLine(meal, V83ShellMode.ALL))
        assertEquals("Sent", chatStatusLine(asked, V83ShellMode.WORK))
        assertEquals("", chatStatusLine(answer, V83ShellMode.WORK))
        assertEquals(AgentRoute.PUNCH.label, chatStatusLine(asked.copy(status = ""), V83ShellMode.ALL))
    }

    @Test fun `a switch never shows the other agent messages`() {
        val lines = listOf(asked, answer, meal, asked.copy(id = "m4", text = " "))
        assertEquals(listOf("m1", "m2", "m3"), chatLinesFor(lines, V83ShellMode.ALL).map { it.id })
        assertEquals(listOf("m1", "m2"), chatLinesFor(lines, V83ShellMode.WORK).map { it.id })
        assertEquals(listOf("m3"), chatLinesFor(lines, V83ShellMode.PERSONAL).map { it.id })
    }

    @Test fun `starters show only on an empty page in all`() {
        assertTrue(chatShowsStarters(V83ShellMode.ALL, 0, 0))
        assertFalse(chatShowsStarters(V83ShellMode.ALL, 1, 0))
        assertFalse(chatShowsStarters(V83ShellMode.ALL, 0, 1))
        assertFalse(chatShowsStarters(V83ShellMode.WORK, 0, 0))
    }

    @Test fun `the routing box waits for a pick before anything can go`() {
        val unpicked = ChatRoute("r1", "Prep my Harbor meeting and move my workout", null)
        assertEquals("Work or personal? Pick one.", chatRouteLine(unpicked))
        assertFalse(chatRouteCanGo(unpicked))
        val picked = unpicked.copy(agent = AgentRoute.PUNCH, why = " It mentions a meeting. ")
        assertEquals("Goes to ${AgentRoute.PUNCH.label}. It mentions a meeting.", chatRouteLine(picked))
        assertTrue(chatRouteCanGo(picked))
        assertFalse(chatRouteCanGo(picked.copy(text = " ")))
        assertEquals("Goes to ${AgentRoute.CAESAR.label}.", chatRouteLine(unpicked.copy(agent = AgentRoute.CAESAR)))
    }

    @Test fun `the box goes only with something typed and its buttons are named`() {
        assertFalse(chatBoxCanGo("  "))
        assertTrue(chatBoxCanGo("Log eggs and toast"))
        assertEquals(listOf("Add a photo, file or recording", "Message", "Speak", "Send"), listOf(CHAT_BOX_ADD, CHAT_BOX_MESSAGE, CHAT_BOX_SPEAK, CHAT_BOX_SEND))
        assertEquals("Cancel", CHAT_ROUTE_CANCEL)
    }

    @Test fun `a project chat names its agent and the way back`() {
        assertEquals("Project chat with ${AgentRoute.PUNCH.label}", projectChatLabel(AgentRoute.PUNCH))
        assertEquals("‹ Treehouse login", projectChatBack(" Treehouse login "))
        assertEquals("New chat. ${AgentRoute.PUNCH.label} already knows this project’s status, decisions and files.", projectChatEmpty(AgentRoute.PUNCH))
    }
}
