package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class ProjectsRulesTest {
    private fun row(id: String, state: String) = TreehouseProjectRow(id, "Fixture $id", state, "Fixture status", state == "waiting_on_you")
    private fun list(vararg rows: TreehouseProjectRow) = TreehouseProjectsResponse(rows.toList(), rows.count { it.state != "closed" }, rows.count { it.waitingOnYou })
    private fun page() = ProjectPageResponse("p1", "work", "punch", "Fixture project", "waiting_on_you", "Waiting on you",
        "someone logs in", true, "yesterday", "Mo", listOf("Add a second way in", " "), listOf(ProjectChatRow("c1", "Fixture chat", "Yesterday")))

    @Test fun `the list keeps the server order and says how many are open and waiting`() {
        val view = projectsListView(list(row("a", "waiting_on_you"), row("b", "active"), row("c", "not_started"), row("d", "closed")))!!
        assertEquals(listOf("a", "b", "c", "d"), view.projects.map { it.id })
        assertEquals("3 open · 1 waiting on you", view.summary)
        assertEquals("2 open", projectsSummary(2, 0))
        assertEquals("No open projects", projectsSummary(0, 0))
    }

    @Test fun `counts that do not match the rows refuse the list`() {
        val ok = list(row("a", "waiting_on_you"), row("b", "active"))
        assertNull(projectsListView(ok.copy(open = 3)))
        assertNull(projectsListView(ok.copy(waitingOnYou = 0)))
        assertNull(projectsListView(list(row("a", "paused"))))
        assertNull(projectsListView(list(row("a", "active"), row("a", "active"))))
        assertNull(projectsListView(list(row("a", "active").copy(waitingOnYou = true)).copy(waitingOnYou = 1)))
    }

    @Test fun `a project page shows status next step who chats and decisions`() {
        val view = projectPageView(page(), "p1", AgentRoute.PUNCH)!!
        assertEquals("Next: someone logs in", view.nextLine)
        assertEquals("Mo · updated yesterday", view.whoLine)
        assertEquals(listOf("Add a second way in"), view.decisions)
        assertEquals(listOf("c1"), view.chats.map { it.id })
        assertNull(view.chatsEmpty)
        assertEquals(true, view.waitingOnYou)
        assertEquals("None yet.", projectPageView(page().copy(chats = emptyList()), "p1", AgentRoute.PUNCH)!!.chatsEmpty)
    }

    @Test fun `a work project never opens under Caesar and a personal one never under Punch`() {
        assertNull(projectPageView(page(), "p1", AgentRoute.CAESAR))
        assertNull(projectPageView(page().copy(agent = "caesar"), "p1", AgentRoute.PUNCH))
        assertNull(projectPageView(page().copy(side = "personal"), "p1", AgentRoute.PUNCH))
        assertEquals("p1", projectPageView(page().copy(side = "personal", agent = "caesar"), "p1", AgentRoute.CAESAR)?.id)
        assertNull(projectPageView(page(), "p2", AgentRoute.PUNCH))
        assertEquals(listOf("work", "punch"), listOf(projectSideFor(AgentRoute.PUNCH), projectAgentWire(AgentRoute.PUNCH)))
        assertEquals(listOf("personal", "caesar"), listOf(projectSideFor(AgentRoute.CAESAR), projectAgentWire(AgentRoute.CAESAR)))
    }

    @Test fun `a closed project keeps its page`() {
        val view = projectPageView(page().copy(state = "closed", waitingOnYou = false), "p1", AgentRoute.PUNCH)!!
        assertEquals(true, view.closed)
        assertNull(projectPageView(page().copy(state = "closed"), "p1", AgentRoute.PUNCH))
    }

    @Test fun `a new project chat starts empty and already knows the project`() {
        val fresh = NewProjectChatResponse("p1", "work", "punch", "", knows = ProjectChatKnows("Fixture project", "Waiting on you"))
        val view = newProjectChatView(fresh, "p1", AgentRoute.PUNCH)!!
        assertEquals("New chat", view.title)
        assertEquals("New chat. Punch already knows this project’s status, decisions and files.", view.opening)
        assertEquals("Message Punch in this project", view.placeholder)
        assertNull(newProjectChatView(fresh.copy(messages = listOf("hello")), "p1", AgentRoute.PUNCH))
        assertNull(newProjectChatView(fresh, "p1", AgentRoute.CAESAR))
        assertNull(newProjectChatView(fresh, "p2", AgentRoute.PUNCH))
    }
}
