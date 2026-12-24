package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class ColleaguePageRulesTest {
    private val knows = ColleagueKnows("f1", "Fixture Fund", "Your note", "2026-10-01")
    private fun page() = ColleaguePageResponse("m1", "Sam Sample", "Fixture office", "Sam Sample · Fixture office",
        listOf(ColleagueCompany("k1", "Fixture Client", "Firm portfolio list", "2026-12-16")),
        listOf(knows), null, "Add more by telling Punch.",
        listOf(ColleagueNote("n1", "2026-10-01", "Told you about the fund.")), null)

    @Test fun `headings use the first name of the colleague`() {
        val view = colleaguePageView(page(), "m1")!!
        assertEquals("Colleague · Fixture office", view.label)
        assertEquals("Sam’s companies", view.companiesTitle)
        assertEquals("Investors Sam knows", view.knowsTitle)
        assertEquals("Add more by telling Punch.", view.addMore)
        assertNull(view.knowsEmpty)
        assertNull(view.notesEmpty)
        assertEquals(listOf("n1"), view.notes.map { it.id })
    }

    @Test fun `nothing noted says so and an unknown office is left out`() {
        val view = colleaguePageView(page().copy(knows = emptyList(), notes = emptyList(), office = "", knowsNote = "None noted yet."), "m1")!!
        assertEquals("None noted yet.", view.knowsEmpty)
        assertEquals("No notes yet.", view.notesEmpty)
        assertEquals("Colleague", view.label)
    }

    @Test fun `an investor with no source or date is a guess and refuses the page`() {
        assertNull(colleaguePageView(page().copy(knows = listOf(knows.copy(source = " "))), "m1"))
        assertNull(colleaguePageView(page().copy(knows = listOf(knows.copy(asOf = "October"))), "m1"))
        assertNull(colleaguePageView(page().copy(knows = listOf(knows, knows)), "m1"))
    }

    @Test fun `another colleague a blank name or repeated companies are refused`() {
        assertNull(colleaguePageView(page(), "m2"))
        assertNull(colleaguePageView(page().copy(name = " "), "m1"))
        val twice = ColleagueCompany("k1", "Fixture Client", "Firm portfolio list", "2026-12-16")
        assertNull(colleaguePageView(page().copy(companies = listOf(twice, twice)), "m1"))
    }

    @Test fun `a note needs its text and a real date`() {
        assertNull(colleaguePageView(page().copy(notes = listOf(ColleagueNote("n1", "2026-10-01", " "))), "m1"))
        assertNull(colleaguePageView(page().copy(notes = listOf(ColleagueNote("n1", "yesterday", "Fixture"))), "m1"))
    }

    @Test fun `the knows line keeps where it came from and when`() {
        assertEquals("Your note · 2026-10-01", colleagueKnowsLine(knows))
    }
}
