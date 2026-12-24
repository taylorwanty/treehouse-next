package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. The prototype's made-up stories only.
class NewsRulesTest {
    private fun row(id: String, side: String, kind: String, whose: String? = null, read: Boolean = false) =
        NewsRow(id, side, kind, "Story $id", "2026-12-24T06:10", whose, false, read, false, if (read) "Read" else "New", "Summary $id")

    private fun all() = NewsListResponse(
        "all", "All", listOf("All", "Portfolio", "Funding", "The Economist", "Saved"),
        listOf(row("n1", "work", "Funding"), row("n2", "personal", "The Economist"), row("n7", "work", "Portfolio", "yours")),
        null, 1, false, true,
    )

    private fun portfolio() = all().copy(
        show = "Portfolio", grouped = true, pastBriefings = false,
        rows = listOf(row("n7", "work", "Portfolio", "yours"), row("n8", "work", "Portfolio", "yours"), row("n9", "work", "Portfolio", "Dana Whitfield", true)),
    )

    @Test fun `the list keeps the server order chips and the link to past briefings`() {
        val view = newsListView(all(), V83ShellMode.ALL)!!
        assertEquals(listOf("All", "Portfolio", "Funding", "The Economist", "Saved"), view.filters)
        assertEquals("All", view.show)
        assertEquals(listOf("n1", "n2", "n7"), view.stories.map { it.id })
        assertEquals(listOf(true, false, true), view.stories.map { it.work })
        assertEquals(true, view.pastBriefings)
        assertNull(view.routineButton)
        assertNull(view.empty)
    }

    @Test fun `a story label names whose company it is`() {
        assertEquals("Funding", newsStoryLabel("Funding", null))
        assertEquals("Portfolio · yours", newsStoryLabel("Portfolio", "yours"))
        assertEquals("Portfolio · Dana’s company", newsStoryLabel("Portfolio", "Dana Whitfield"))
        assertEquals("Read", newsListView(portfolio(), V83ShellMode.ALL)!!.colleagues[0].state)
    }

    @Test fun `the portfolio filter groups his companies then colleagues and offers routine news`() {
        val view = newsListView(portfolio(), V83ShellMode.ALL)!!
        assertEquals(true, view.grouped)
        assertEquals(listOf("n7", "n8"), view.yours.map { it.id })
        assertEquals(listOf("n9"), view.colleagues.map { it.id })
        assertEquals(emptyList<NewsStoryView>(), view.stories)
        assertEquals("Show routine news on colleagues’ companies, 1", view.routineButton)
        assertEquals(false, view.pastBriefings)
        assertNull(newsRoutineButton(0))
        assertEquals("Your companies", NEWS_YOURS)
        assertEquals("Big changes at colleagues’ companies", NEWS_COLLEAGUES)
    }

    @Test fun `a reply for another switch or with a story from the other side is refused`() {
        assertEquals("work", newsScopeWire(V83ShellMode.WORK))
        assertEquals("personal", newsScopeWire(V83ShellMode.PERSONAL))
        assertNull(newsListView(all(), V83ShellMode.WORK))
        assertNull(newsListView(all().copy(scope = "work"), V83ShellMode.WORK))
        assertNull(newsListView(all().copy(scope = "personal"), V83ShellMode.PERSONAL))
        val work = all().copy(scope = "work", rows = listOf(row("n1", "work", "Funding")))
        assertEquals(listOf("n1"), newsListView(work, V83ShellMode.WORK)!!.stories.map { it.id })
        assertNull(newsListView(all().copy(rows = listOf(row("n2", "personal", "The Economist", "yours"))), V83ShellMode.ALL))
    }

    @Test fun `chips that do not add up or a wrong read mark refuse the list`() {
        assertNull(newsListView(all().copy(filters = listOf("Portfolio", "All", "Saved")), V83ShellMode.ALL))
        assertNull(newsListView(all().copy(filters = listOf("All", "Funding")), V83ShellMode.ALL))
        assertNull(newsListView(all().copy(show = "Defense"), V83ShellMode.ALL))
        assertNull(newsListView(all().copy(rows = listOf(row("n1", "work", "Funding").copy(state = "Read"))), V83ShellMode.ALL))
        assertNull(newsListView(all().copy(rows = listOf(row("n1", "work", "Funding"), row("n1", "work", "Funding"))), V83ShellMode.ALL))
        assertNull(newsListView(portfolio().copy(rows = listOf(row("n7", "work", "Portfolio"))), V83ShellMode.ALL))
    }

    @Test fun `an empty list shows the server words`() {
        val saved = all().copy(show = "Saved", rows = emptyList(), empty = "Nothing saved yet. Open a story and tap Save.")
        assertEquals("Nothing saved yet. Open a story and tap Save.", newsListView(saved, V83ShellMode.ALL)!!.empty)
    }

    @Test fun `the story sheet lines read as the prototype does`() {
        assertEquals("Google News alert · Today", newsSourceLine("Google News alert", "Today"))
        assertEquals("Wall Street Journal", newsSourceLine("Wall Street Journal", " "))
        assertEquals("Why it matters: Your client.", newsWhyLine(" Your client. "))
        assertNull(newsWhyLine(" "))
        assertEquals("Managed by Dana Whitfield", newsCompanyLine("Dana Whitfield"))
        assertEquals("Your client", newsCompanyLine(null))
        assertEquals("Give Dana a heads-up", newsNoteLabel("Dana Whitfield", "Lee Park"))
        assertEquals("Draft a note to Nina", newsNoteLabel(null, "Nina Alvarez"))
        assertNull(newsNoteLabel(null, " "))
    }

    @Test fun `save turns into remove and ask starts the chat box`() {
        assertEquals("Save", newsSaveLabel(false))
        assertEquals("Remove from saved", newsSaveLabel(true))
        assertEquals("About “Kestrel Optics wins”: ", newsAskStart(" Kestrel Optics wins "))
        assertEquals("From the Google News alerts Punch receives by email. Last checked 6 10 AM.", newsCheckedLine("6 10 AM"))
        assertEquals("From the Google News alerts Punch receives by email.", newsCheckedLine(null))
    }
}
