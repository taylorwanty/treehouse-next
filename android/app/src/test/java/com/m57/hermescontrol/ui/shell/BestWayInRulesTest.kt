package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class BestWayInRulesTest {
    private val own = IntroPath("own_contact", true, "Fixture Fund", "lead", "Pat Example", null, "Your records", "2026-06-03")
    private val colleague = IntroPath("colleague_knows", true, "Fixture Fund", "participant", "Sam Sample", null, "Your note", "2026-10-01")
    private val shared = IntroPath("shared_investor", false, "Fixture Fund", "lead", "Sam Sample", "Fixture Client", "Firm portfolio list", "2026-12-16")

    @Test fun `each kind reads as its own sentence with its source and date`() {
        val rows = bestWayIn(listOf(own, colleague, shared))!!
        assertEquals("You know Pat Example at Fixture Fund, which led the round.", rows[0].sentence)
        assertEquals("Your records · 2026-06-03", rows[0].sourceLine)
        assertEquals("Draft a message", rows[0].actionLabel)
        assertEquals("Sam Sample knows people at Fixture Fund.", rows[1].sentence)
        assertEquals("Ask Sam for an intro", rows[1].actionLabel)
        assertEquals("Fixture Fund also backs Fixture Client, which Sam Sample manages.", rows[2].sentence)
        assertEquals("Firm portfolio list · 2026-12-16 · no relationship confirmed", rows[2].sourceLine)
        assertEquals("Ask Sam if there’s a connection", rows[2].actionLabel)
        assertEquals(listOf("Confirmed", "Confirmed", "Possible"), rows.map { it.badge })
        assertEquals("You know Pat Example at Fixture Fund, which also invested.", bestWayIn(listOf(own.copy(role = "participant")))!![0].sentence)
    }

    @Test fun `a shared investor alone is never confirmed`() {
        assertNull(bestWayIn(listOf(shared.copy(confirmed = true))))
        assertNull(bestWayIn(listOf(own.copy(confirmed = false))))
        assertNull(bestWayIn(listOf(shared.copy(via = " "))))
    }

    @Test fun `possible never ranks above confirmed`() {
        assertNull(bestWayIn(listOf(shared, own)))
    }

    @Test fun `a path with no source no date or an unknown kind refuses the card`() {
        assertNull(bestWayIn(listOf(own.copy(source = ""))))
        assertNull(bestWayIn(listOf(own.copy(asOf = "June"))))
        assertNull(bestWayIn(listOf(own.copy(kind = "friend_of_friend"))))
        assertNull(bestWayIn(listOf(own.copy(role = "board"))))
    }

    @Test fun `no paths is a real answer`() {
        assertEquals(emptyList<IntroPathRow>(), bestWayIn(emptyList()))
        assertEquals("No known way in yet.", NO_WAY_IN)
    }

    @Test fun `first name`() {
        assertEquals("Sam", firstName("  Sam Sample "))
        assertEquals("Cher", firstName("Cher"))
    }

    @Test fun `only a path through someone Taylor knows offers to open that person`() {
        val rows = bestWayIn(listOf(own, colleague, shared))!!
        assertEquals("Open Pat", openPersonLabel(rows[0]))
        assertNull(openPersonLabel(rows[1]))
        assertNull(openPersonLabel(rows[2]))
    }
}
