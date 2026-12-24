package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class DealPageRulesTest {
    private fun page(stage: String, flag: String = "active", since: String = "") =
        DealPageResponse(DEAL_PAGE_SCHEMA, PipelineDeal("d1", "Fixture deal", stage, flag, since = since))

    @Test fun `the stage list marks earlier stages done the current one now and the rest ahead`() {
        val steps = stageSteps(DealStage.DATA_ROOM_REVIEW)
        assertEquals(7, steps.size)
        assertEquals(listOf(StageStepState.DONE, StageStepState.DONE, StageStepState.NOW, StageStepState.AHEAD), steps.take(4).map { it.state })
        assertEquals("Data room review · now", steps[2].text)
        assertEquals("Intro call", steps[0].text)
    }

    @Test fun `move offers the next stage only and nothing once closed`() {
        assertEquals(DealStage.DILIGENCE_LIST_SENT, nextStage(DealStage.INTRO_CALL))
        assertEquals(DealStage.CLOSED, nextStage(DealStage.UNDERWRITING_AND_LOAN_DOCS))
        assertNull(nextStage(DealStage.CLOSED))
    }

    @Test fun `a closed deal offers the move to Portfolio and only when it asks first`() {
        val closed = dealPageView(page("closed"))!!
        val ok = PortfolioProposal("d1", "to_portfolio", "Closed. Ready to move to Portfolio", needsConfirmation = true)
        assertEquals(true, portfolioOffer(ok, closed))
        assertEquals(false, portfolioOffer(null, closed))
        assertEquals(false, portfolioOffer(ok.copy(needsConfirmation = false), closed))
        assertEquals(false, portfolioOffer(ok.copy(deal = "d2"), closed))
        assertEquals(false, portfolioOffer(ok.copy(move = "to_archive"), closed))
        assertEquals(false, portfolioOffer(ok, dealPageView(page("underwriting_and_loan_docs"))!!))
        assertEquals(false, portfolioOffer(ok, dealPageView(page("closed", "stalled"))!!))
        assertEquals("Move Fixture deal to Portfolio?", portfolioConfirmQuestion("Fixture deal"))
    }

    @Test fun `the page says whose move it is`() {
        assertEquals("Your move", dealPageView(page("intro_call"))!!.status)
        assertEquals("Waiting on them", dealPageView(page("term_sheet_out"))!!.status)
        assertEquals("Done", dealPageView(page("closed"))!!.status)
        val stalled = dealPageView(page("intro_call", "stalled", "Sent 6 days ago"))!!
        assertEquals("Stalled", stalled.status)
        assertEquals("Stalled · Sent 6 days ago", stalled.detail)
        assertEquals(true, stalled.stalled)
    }

    @Test fun `a passed deal an unknown stage or another schema has no page`() {
        assertNull(dealPageView(page("intro_call", "passed")))
        assertNull(dealPageView(page("somewhere")))
        assertNull(dealPageView(page("intro_call").copy(schema = "other")))
    }

    @Test fun `blank people and notes are dropped`() {
        val view = dealPageView(page("intro_call").copy(contact = "  ", investor = DealLink("", "Fixture fund"),
            client = DealLink("c1", "Fixture client"), touched = listOf(" ", "Fixture note ")))!!
        assertNull(view.contact)
        assertNull(view.investor)
        assertEquals("c1", view.client?.id)
        assertEquals(listOf("Fixture note"), view.touched)
    }

    @Test fun `a proposal is offered only when it asks for confirmation and starts from the current stage`() {
        val ok = StageProposal("intro_call", "diligence_list_sent", "Diligence list sent", true)
        assertEquals(DealStage.DILIGENCE_LIST_SENT, proposedStage(ok, DealStage.INTRO_CALL))
        assertNull(proposedStage(ok.copy(needsConfirmation = false), DealStage.INTRO_CALL))
        assertNull(proposedStage(ok, DealStage.DATA_ROOM_REVIEW))
        assertNull(proposedStage(ok.copy(to = "intro_call", label = "Intro call"), DealStage.INTRO_CALL))
        assertNull(proposedStage(ok.copy(to = "somewhere"), DealStage.INTRO_CALL))
        assertNull(proposedStage(ok.copy(label = "Closed"), DealStage.INTRO_CALL))
    }

    @Test fun `button and question wording`() {
        assertEquals("Move Fixture deal to Closed?", stageConfirmQuestion("Fixture deal", DealStage.CLOSED))
        assertEquals("Mark as stalled", stalledButtonLabel(false))
        assertEquals("Not stalled anymore", stalledButtonLabel(true))
    }
}
