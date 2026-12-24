package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. The fixtures are the prototype's made-up Briefing.
class BriefingMatchRulesTest {
    private val day = "2026-12-24"
    private val funded = BriefingMatchSection("funded", "Funded companies", listOf(
        BriefingMatchRow(companyId = "harbor", name = "Harbor Robotics", line = "$18M Series A · Led by Tidewater Ventures"),
        BriefingMatchRow(companyId = "lattice", name = "Lattice Forge", line = "$6M seed · Led by Keel Seed Fund"),
        BriefingMatchRow(companyId = "third", name = "Third Fixture", line = null),
    ))
    private val portfolio = BriefingMatchSection("portfolio", "Your portfolio", listOf(
        BriefingMatchRow(id = "n7", title = "Kestrel Optics wins a $12M Air Force contract", source = "Google News alert"),
        BriefingMatchRow(id = "n9", title = "Marlow Systems cuts a fifth of its staff", source = "Google News alert"),
    ))
    private val other = BriefingMatchSection("other", "Other stories", listOf(
        BriefingMatchRow(id = "n5", title = "Navy opens $40M call for autonomous inspection", source = "Defense newsletter"),
    ))
    private fun reply(vararg sections: BriefingMatchSection) =
        BriefingMatchResponse(day, "work", "punch", true, false, sections.toList(), "2 funded, 3 on your portfolio", "Not read yet · 2 funded companies")
    private val known = setOf("harbor", "lattice")

    @Test fun `the sheet reads as picture 04 with its three groups in order`() {
        val view = briefingMatchView(reply(funded, portfolio, other), day, known)!!
        assertEquals("Thursday, December 24", view.dayLine)
        assertEquals("Morning Briefing", view.title)
        assertEquals(listOf("Funded companies", "Your portfolio", "Other stories"), view.parts.map { it.group.label })
        assertEquals(BriefingMatchLine("n5", "Navy opens $40M call for autonomous inspection", "Defense newsletter", null, false), view.parts[2].lines[0])
    }

    @Test fun `a funded company shows In Prospects or an Add button and never both`() {
        val lines = briefingMatchView(reply(funded), day, known)!!.parts[0].lines
        assertEquals(BriefingMatchLine("harbor", "Harbor Robotics", "$18M Series A · Led by Tidewater Ventures", "In Prospects", false), lines[0])
        assertEquals(BriefingMatchLine("third", "Third Fixture", null, null, true), lines[2])
        assertEquals("In Prospects", BRIEFING_MATCH_IN_PROSPECTS)
        assertEquals("Add", BRIEFING_MATCH_ADD)
    }

    @Test fun `an empty group is left out and a group out of order is refused`() {
        assertEquals(2, briefingMatchView(reply(funded, other), day, known)!!.parts.size)
        assertNull(briefingMatchView(reply(portfolio, funded), day, known))
        assertNull(briefingMatchView(reply(funded, funded), day, known))
        assertNull(briefingMatchView(reply(funded.copy(rows = emptyList())), day, known))
        assertNull(briefingMatchView(reply(funded.copy(label = "Funded")), day, known))
        assertNull(briefingMatchView(reply(other.copy(key = "sport")), day, known))
        assertNull(briefingMatchView(reply(), day, known))
    }

    @Test fun `a reply for another day or the personal side or a day with no Briefing is refused`() {
        assertNull(briefingMatchView(reply(funded), "2026-12-25", known))
        assertNull(briefingMatchView(reply(funded).copy(side = "personal"), day, known))
        assertNull(briefingMatchView(reply(funded).copy(agent = "other"), day, known))
        assertNull(briefingMatchView(reply(funded).copy(ran = false), day, known))
        assertNull(briefingDayLine("Dec 24"))
    }

    @Test fun `a row with no name or no headline is refused`() {
        assertNull(briefingMatchView(reply(funded.copy(rows = listOf(BriefingMatchRow(companyId = "harbor", name = " ")))), day, known))
        assertNull(briefingMatchView(reply(funded.copy(rows = listOf(BriefingMatchRow(name = "Harbor Robotics")))), day, known))
        assertNull(briefingMatchView(reply(other.copy(rows = listOf(BriefingMatchRow(id = "n5")))), day, known))
        assertNull(briefingMatchView(reply(other.copy(rows = listOf(BriefingMatchRow(title = "A headline")))), day, known))
    }

    @Test fun `the Home card shows the first two funded companies and the line the reply gives`() {
        val card = briefingHomeCard(reply(funded, portfolio, other), day, known, "2 on your companies · 1 big change at Dana’s")!!
        assertEquals("2 funded, 3 on your portfolio", card.line)
        assertEquals(listOf("Harbor Robotics", "Lattice Forge"), card.funded.map { it.title })
        assertEquals("2 on your companies · 1 big change at Dana’s", card.portfolioLine)
        assertEquals("Read", briefingHomeCard(reply(funded).copy(read = true, line = "Read"), day, known, null)!!.line)
        assertNull(briefingHomeCard(reply(funded).copy(line = null), day, known, null))
        assertNull(briefingHomeCard(reply(funded).copy(side = "personal"), day, known, null))
        assertEquals(emptyList<BriefingMatchLine>(), briefingHomeCard(reply(other), day, known, null)!!.funded)
        assertEquals("Portfolio news", BRIEFING_MATCH_PORTFOLIO_ROW)
    }

    @Test fun `a portfolio story offers a heads up for a colleague or a note to his own client`() {
        assertEquals("Give Dana a heads-up", storyNoteButton("Dana Whitfield", null))
        assertEquals("Draft a note to Nina", storyNoteButton(null, "Nina Cole, CFO"))
        assertEquals("Give Dana a heads-up", storyNoteButton("Dana Whitfield", "Nina Cole"))
        assertNull(storyNoteButton(null, " "))
    }

    @Test fun `the heads up note reads as picture 06 and says nothing goes out from here`() {
        val note = headsUpNote("Dana Whitfield", "Marlow Systems cuts a fifth of its staff", "Google News alert")!!
        assertEquals("Note to Dana Whitfield", note.title)
        assertEquals("Hi Dana, in case you haven’t seen it: “Marlow Systems cuts a fifth of its staff” (Google News alert, today). Happy to help if useful.", note.text)
        assertEquals("Nothing goes to Dana from here. You send it yourself.", note.footer)
        assertNull(headsUpNote(" ", "A headline", "A source"))
        assertNull(headsUpNote("Dana Whitfield", " ", "A source"))
    }
}
