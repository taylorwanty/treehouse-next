package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class ColleaguePageRulesTest {
    private fun page() = ColleaguePageResponse(COLLEAGUE_PAGE_SCHEMA, "m1", "Sam Sample", "Fixture office",
        listOf(ColleagueCompany("k1", "Fixture Client", "Nothing big this week")),
        listOf(ColleagueInvestor("f1", "Fixture Fund", "Early-stage hardware", "Your note", "2026-10-01")),
        listOf(" Told you about the fund. ", ""))

    @Test fun `headings use the first name of the colleague`() {
        val view = colleaguePageView(page(), "m1")!!
        assertEquals("Colleague · Fixture office", view.label)
        assertEquals("Sam’s companies", view.companiesTitle)
        assertEquals("Investors Sam knows", view.knowsTitle)
        assertEquals("Add more by telling Punch who Sam knows.", view.knowsHint)
        assertNull(view.knowsEmpty)
        assertEquals(listOf("Told you about the fund."), view.notes)
    }

    @Test fun `no investors noted says so`() {
        val view = colleaguePageView(page().copy(knows = emptyList(), office = ""), "m1")!!
        assertEquals("None noted yet.", view.knowsEmpty)
        assertEquals("Colleague", view.label)
    }

    @Test fun `an investor with no source is a guess and refuses the page`() {
        assertNull(colleaguePageView(page().copy(knows = listOf(ColleagueInvestor("f1", "Fixture Fund", source = " "))), "m1"))
    }

    @Test fun `another colleague another schema or repeated rows are refused`() {
        assertNull(colleaguePageView(page(), "m2"))
        assertNull(colleaguePageView(page().copy(schema = "other"), "m1"))
        assertNull(colleaguePageView(page().copy(companies = listOf(ColleagueCompany("k1", "A"), ColleagueCompany("k1", "B"))), "m1"))
        assertNull(colleaguePageView(page().copy(name = " "), "m1"))
    }

    @Test fun `investor line keeps what it is where it came from and when`() {
        assertEquals("Early-stage hardware · Your note · 2026-10-01", colleagueInvestorLine(page().knows[0]))
        assertEquals("Your note", colleagueInvestorLine(ColleagueInvestor("f1", "Fixture Fund", source = "Your note")))
    }
}
