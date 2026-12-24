package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

// Draft, not compiled or run. Made-up numbers only.
class PersonalPagesRulesTest {
    @Test fun `recovery is low under 40 and mid under 67 and refused outside 0 to 100`() {
        assertEquals(HealthBand.LOW, recoveryBand(39))
        assertEquals(HealthBand.MID, recoveryBand(40))
        assertEquals(HealthBand.MID, recoveryBand(66))
        assertEquals(HealthBand.GOOD, recoveryBand(67))
        assertEquals(HealthBand.LOW, recoveryBand(0))
        assertEquals(HealthBand.GOOD, recoveryBand(100))
        assertNull(recoveryBand(101))
        assertNull(recoveryBand(-1))
    }

    @Test fun `a reading is tagged Normal or Watch and anything else gets no tag`() {
        assertEquals("Normal", compareTagLabel("normal"))
        assertEquals("Watch", compareTagLabel("watch"))
        assertNull(compareTagLabel(null))
        assertNull(compareTagLabel("fine"))
    }

    @Test fun `a ring goes all the way round at 100 and draws nothing when not known`() {
        assertEquals(360f, ringSweep(100), 0.001f)
        assertEquals(316.8f, ringSweep(88), 0.001f)
        assertEquals(0f, ringSweep(null), 0.001f)
        assertEquals(360f, ringSweep(140), 0.001f)
        assertEquals(0f, ringSweep(-5), 0.001f)
    }

    @Test fun `the week chart puts seven points where the prototype puts them`() {
        assertEquals(18f / 336f, weekChartX(0), 0.0001f)
        assertEquals(318f / 336f, weekChartX(6), 0.0001f)
        assertEquals(318f / 336f, weekChartX(9), 0.0001f)
        assertEquals(44f / 148f, weekChartY(74), 0.0001f)
        assertTrue(weekChartY(82) < weekChartY(59))
        assertEquals(118f / 148f, weekChartY(-3), 0.0001f)
    }

    @Test fun `a habit that could not be read is not shown as not done`() {
        assertEquals("Done", habitDetail(true))
        assertEquals("Today", habitDetail(false))
        assertEquals("Not known right now", habitDetail(null))
    }

    @Test fun `workouts are counted against the goal when there is one`() {
        assertEquals("1 of 3 this week", workoutsLine(1, 3))
        assertEquals("2 this week", workoutsLine(2, null))
        assertEquals("Not known right now", workoutsLine(null, 3))
    }

    @Test fun `a balance shows no value until Taylor has given a rate`() {
        assertEquals("Travel card", balanceLine(" Travel card ", null))
        assertEquals("Travel card", balanceLine("Travel card", " "))
        assertEquals("Travel card · About \$1,260 at your rate", balanceLine("Travel card", "About \$1,260 at your rate"))
        assertEquals("2 end soon", endSoonLabel(2))
        assertEquals("0 end soon", endSoonLabel(-1))
    }

    @Test fun `dollars are grouped in threes and a debt has a minus sign in front`() {
        assertEquals("\$146,900", dollars(146900))
        assertEquals("−\$2,300", dollars(-2300))
        assertEquals("\$118", dollars(118))
        assertEquals("\$0", dollars(0))
        assertEquals("\$1,000,000", dollars(1000000))
    }

    @Test fun `a share is a rounded percent and is left out when there is no total`() {
        assertEquals("29%", shareLabel(41000, 141000))
        assertEquals("45%", shareLabel(63000, 141000))
        assertEquals("100%", shareLabel(5, 5))
        assertNull(shareLabel(5, 0))
        assertNull(shareLabel(6, 5))
        assertNull(shareLabel(-1, 5))
        assertEquals("Investments, \$141,000", investmentsTitle(141000))
        assertEquals("Investments", investmentsTitle(null))
    }

    @Test fun `a share five points from the plan stands out`() {
        assertEquals("4%, plan 12%", mixLine(4, 12))
        assertTrue(mixStandsOut(4, 12))
        assertTrue(mixStandsOut(62, 50))
        assertTrue(mixStandsOut(15, 20))
        assertFalse(mixStandsOut(14, 15))
        assertFalse(mixStandsOut(5, 3))
    }

    @Test fun `the plan card asks for answers until there is a plan`() {
        assertEquals("You don’t have a plan yet", planCardTitle(false))
        assertEquals("Answer Caesar’s questions", planButtonLabel(false))
        assertEquals("Your goals are saved", planCardTitle(true))
        assertEquals("Change my answers", planButtonLabel(true))
        assertEquals("Review later", reviewLaterLabel(false))
        assertEquals("In Act", reviewLaterLabel(true))
    }
}
