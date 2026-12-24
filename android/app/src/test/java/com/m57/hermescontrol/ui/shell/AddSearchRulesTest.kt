package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class AddSearchRulesTest {
    private fun item(side: String, kind: String, id: String, title: String, detail: String? = null) =
        SearchMatchItem(side, kind, id, title, detail, "$kind:$id")

    private fun reply(scope: String, vararg items: SearchMatchItem, message: String? = null) =
        SearchMatchResponse(scope, "ke", if (scope == "all") listOf("work", "personal") else listOf(scope), items.toList(), 0, message)

    @Test fun `the add sheet has the six choices in the order Taylor gave`() {
        assertEquals(listOf("Task or reminder", "Note", "Post-meeting", "Meal", "Workout", "Ask"), addChoices(V83ShellMode.ALL).map { it.label })
        assertEquals(listOf("task", "note", "post_meeting", "meal", "workout", "ask"), AddChoice.entries.map { it.wire })
        assertEquals("Add", ADD_SHEET_TITLE)
    }

    @Test fun `under Work the personal choices go and under Personal the work one`() {
        assertEquals(listOf("Task or reminder", "Note", "Post-meeting", "Ask"), addChoices(V83ShellMode.WORK).map { it.label })
        assertEquals(listOf("Task or reminder", "Note", "Meal", "Workout", "Ask"), addChoices(V83ShellMode.PERSONAL).map { it.label })
    }

    @Test fun `the line under the title says who it goes to`() {
        assertEquals("Either one. Treehouse picks, you can switch.", addSheetLine(V83ShellMode.ALL))
        assertEquals("Goes to Punch", addSheetLine(V83ShellMode.WORK))
        assertEquals("Goes to Caesar", addSheetLine(V83ShellMode.PERSONAL))
    }

    @Test fun `a choice goes to its own agent and never to the other side`() {
        assertEquals(AgentRoute.PUNCH, addChoiceAgent(AddChoice.POST_MEETING, V83ShellMode.ALL))
        assertEquals(AgentRoute.CAESAR, addChoiceAgent(AddChoice.MEAL, V83ShellMode.ALL))
        assertEquals(AgentRoute.CAESAR, addChoiceAgent(AddChoice.WORKOUT, V83ShellMode.PERSONAL))
        assertNull(addChoiceAgent(AddChoice.MEAL, V83ShellMode.WORK))
        assertNull(addChoiceAgent(AddChoice.POST_MEETING, V83ShellMode.PERSONAL))
        assertNull(addChoiceAgent(AddChoice.TASK, V83ShellMode.ALL))
        assertEquals(AgentRoute.PUNCH, addChoiceAgent(AddChoice.NOTE, V83ShellMode.WORK))
        assertEquals(AgentRoute.CAESAR, addChoiceAgent(AddChoice.ASK, V83ShellMode.PERSONAL))
    }

    @Test fun `search rows keep the order of the reply and open where it says`() {
        val view = searchMatchView(reply("all", item("work", "deal", "d1", "Fixture Optics, growth loan", "Intro call"), item("personal", "family", "k1", "Fixture Nephew")), V83ShellMode.ALL, "fix")!!
        assertEquals(listOf("deal:d1", "family:k1"), view.rows.map { it.target })
        assertEquals(SearchMatchRow("deal:d1", "Fixture Optics, growth loan", "Intro call", AgentRoute.PUNCH), view.rows[0])
        assertEquals(AgentRoute.CAESAR, view.rows[1].agent)
        assertNull(view.rows[1].detail)
        assertEquals("Companies, people, stories", SEARCH_SHEET_HINT)
        assertEquals("Search", SEARCH_SHEET_TITLE)
    }

    @Test fun `an empty box shows nothing and an empty answer says No matches`() {
        assertEquals(SearchMatchView(emptyList(), null), searchMatchView(reply("all"), V83ShellMode.ALL, " "))
        assertEquals(SearchMatchView(emptyList(), "No matches."), searchMatchView(reply("all", message = "No matches."), V83ShellMode.ALL, "zz"))
        assertNull(searchMatchView(reply("all"), V83ShellMode.ALL, "zz"))
    }

    @Test fun `a reply for another switch or holding the other side is refused whole`() {
        val work = item("work", "deal", "d1", "Fixture deal")
        assertNull(searchMatchView(reply("all", work), V83ShellMode.WORK, "fix"))
        assertNull(searchMatchView(reply("work", work), V83ShellMode.PERSONAL, "fix"))
        assertNull(searchMatchView(reply("personal", work), V83ShellMode.PERSONAL, "fix"))
        assertNull(searchMatchView(reply("work", work).copy(sides = listOf("work", "personal")), V83ShellMode.WORK, "fix"))
        assertEquals("work", searchScopeWire(V83ShellMode.WORK))
        assertEquals("all", searchScopeWire(V83ShellMode.ALL))
        assertEquals("personal", searchScopeWire(V83ShellMode.PERSONAL))
    }

    @Test fun `a row with no name or a target that is not its own is refused`() {
        assertNull(searchMatchView(reply("work", item("work", "deal", "d1", " ")), V83ShellMode.WORK, "fix"))
        assertNull(searchMatchView(reply("work", item("work", "deal", "d1", "Fixture deal").copy(target = "deal:d2")), V83ShellMode.WORK, "fix"))
        assertNull(searchMatchView(reply("work", item("work", "deal", "d1", "Fixture deal")).copy(more = -1), V83ShellMode.WORK, "fix"))
    }
}
