package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class CompanyPagesRulesTest {
    @Test fun `a company Punch added says so and one Taylor added only says it is in Prospects`() {
        assertEquals("Added to Prospects by Punch", prospectTagLabel(ProspectMark.ADDED_BY_PUNCH))
        assertEquals("In Prospects", prospectTagLabel(ProspectMark.ADDED_BY_TAYLOR))
        assertNull(prospectTagLabel(ProspectMark.NOT_A_PROSPECT))
    }

    @Test fun `a prospect row says who added it and when and leaves out what is not known`() {
        assertEquals("Added by Punch today · \$18M Series A", prospectRowLine(ProspectMark.ADDED_BY_PUNCH, "today", "\$18M Series A"))
        assertEquals("Added by you · \$25M Series B", prospectRowLine(ProspectMark.ADDED_BY_TAYLOR, " ", " \$25M Series B "))
        assertEquals("Added by you", prospectRowLine(ProspectMark.ADDED_BY_TAYLOR, "", ""))
        assertNull(prospectRowLine(ProspectMark.NOT_A_PROSPECT, "today", "\$6M seed"))
    }

    @Test fun `a funding row names the lead investor only when there is one`() {
        assertEquals("\$6M seed · Led by Fixture Fund", fundingRowLine("\$6M seed", "Fixture Fund"))
        assertEquals("\$120M new fund", fundingRowLine("\$120M new fund", " "))
        assertEquals("", fundingRowLine("", ""))
    }

    @Test fun `the pipeline button says where the company already is`() {
        assertEquals("Move to pipeline", pipelineButtonLabel(false))
        assertEquals("In your pipeline", pipelineButtonLabel(true))
    }

    @Test fun `an investor in a round either led it or also invested`() {
        assertEquals("Led the round", investorRoleLine(true))
        assertEquals("Also invested", investorRoleLine(false))
        assertEquals("Announced today · Fixture newsletter, today", roundSourceLine("Announced today", "Fixture newsletter, today"))
        assertEquals("Announced today", roundSourceLine("Announced today", ""))
    }

    @Test fun `a portfolio company on an investor page is yours or names who manages it`() {
        assertEquals("Yours", portfolioOwnerLine(null, null))
        assertEquals("Yours", portfolioOwnerLine(" ", "Fixture office"))
        assertEquals("Sam Sample · Fixture office", portfolioOwnerLine("Sam Sample", "Fixture office"))
        assertEquals("Sam Sample", portfolioOwnerLine("Sam Sample", null))
    }

    @Test fun `a client is either your move or nothing due`() {
        assertEquals("Your move", clientStatusLabel(true))
        assertEquals("Nothing due", clientStatusLabel(false))
    }

    @Test fun `a second open item drops the client name it repeats`() {
        assertEquals("Growth loan", openItemTitle("Fixture Client, growth loan"))
        assertEquals("Fixture Client", openItemTitle(" Fixture Client "))
        assertEquals("Fixture Client,", openItemTitle("Fixture Client, "))
        assertEquals("Intro call · Hold the intro call", openItemLine(DealStage.INTRO_CALL, " Hold the intro call "))
        assertEquals("Closed", openItemLine(DealStage.CLOSED, ""))
    }

    @Test fun `keeping in touch ends each part with one full stop`() {
        assertEquals("Last call Nov 18. Next quarterly call by Feb 18.", keepingInTouchLine("Last call Nov 18", "Next quarterly call by Feb 18"))
        assertEquals("Last call Nov 18.", keepingInTouchLine("Last call Nov 18.", " "))
        assertEquals("", keepingInTouchLine("", ""))
    }

    @Test fun `a colleague company says who manages it and what they cover`() {
        assertEquals("Managed by Sam Sample", managedByTitle(" Sam Sample "))
        assertEquals("Fixture office · what Sam covers", coversLine("Sam Sample", "Fixture office"))
        assertEquals("what Sam covers", coversLine("Sam Sample", ""))
    }
}
