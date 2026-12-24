package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up fixture names only.
class PipelinePortfolioRulesTest {
    private fun deal(id: String, stage: String, flag: String = "active") = PipelineDeal(id, "Fixture $id", stage, flag)
    private fun pipeline(vararg deals: PipelineDeal) = PipelineResponse(PIPELINE_SCHEMA, deals.toList())
    private fun company(id: String, move: String, manager: String? = null, managerId: String? = null, office: String? = null) =
        PortfolioCompany(id, "Fixture $id", move, manager = manager, managerId = managerId, managerOffice = office)
    private fun portfolio(vararg companies: PortfolioCompany) = PortfolioResponse(PORTFOLIO_SCHEMA, companies.toList())

    @Test fun `stages keep the order and default moves of deal_stage py`() {
        assertEquals(
            listOf("intro_call", "diligence_list_sent", "data_room_review", "investor_call", "term_sheet_out", "underwriting_and_loan_docs", "closed"),
            DealStage.entries.map { it.wire },
        )
        assertEquals(listOf("you", "them", "you", "you", "them", "you", "done"), DealStage.entries.map { it.defaultMove.wire })
        assertNull(dealStageOf("Intro call"))
    }

    @Test fun `a stalled deal is stalled whatever its stage and a passed deal has no move`() {
        assertEquals(DealMove.STALLED, whoseMove(DealStage.INTRO_CALL, "stalled"))
        assertEquals(DealMove.THEM, whoseMove(DealStage.TERM_SHEET_OUT, "active"))
        assertNull(whoseMove(DealStage.INTRO_CALL, "passed"))
        assertNull(whoseMove(DealStage.INTRO_CALL, "anything else"))
    }

    @Test fun `groups come as your move then waiting then stalled then done and passed deals are hidden`() {
        val view = pipelineView(pipeline(
            deal("a", "diligence_list_sent"), deal("b", "data_room_review"), deal("c", "closed"),
            deal("d", "intro_call", "stalled"), deal("e", "intro_call", "passed"), deal("f", "intro_call"),
        ))!!
        assertEquals(listOf(DealMove.YOU, DealMove.THEM, DealMove.STALLED, DealMove.DONE), view.groups.map { it.move })
        assertEquals(listOf("b", "f"), view.groups[0].rows.map { it.deal.id })
        assertEquals(5, view.total)
        assertEquals(2, view.needsYou)
        assertEquals(listOf(2, 1, 1, 0, 0, 0, 1), view.funnel.map { it.count })
    }

    @Test fun `a stage filter narrows the rows but the funnel still counts everything`() {
        val view = pipelineView(pipeline(deal("a", "intro_call"), deal("b", "closed")), DealStage.CLOSED)!!
        assertEquals(listOf(DealMove.DONE), view.groups.map { it.move })
        assertEquals(2, view.total)
        assertEquals(1, view.funnel.first().count)
        assertEquals(emptyList<PipelineGroup>(), pipelineView(pipeline(deal("a", "intro_call")), DealStage.CLOSED)!!.groups)
    }

    @Test fun `an unknown stage flag schema or a repeated id refuses the whole pipeline`() {
        assertNull(pipelineView(pipeline(deal("a", "term_sheet"))))
        assertNull(pipelineView(pipeline(deal("a", "intro_call", "paused"))))
        assertNull(pipelineView(pipeline(deal("a", "intro_call"), deal("a", "closed"))))
        assertNull(pipelineView(PipelineResponse("treehouse-pipeline-v2", emptyList())))
        assertNotNull(pipelineView(pipeline()))
    }

    @Test fun `a row says its stage and how long and marks a stalled deal`() {
        val row = pipelineView(pipeline(deal("a", "data_room_review").copy(since = "Opened 3 days ago")))!!.groups[0].rows[0]
        assertEquals("Data room review · Opened 3 days ago", pipelineRowDetail(row))
        val stalled = pipelineView(pipeline(deal("a", "intro_call", "stalled")))!!.groups[0].rows[0]
        assertEquals("Intro call · Stalled", pipelineRowDetail(stalled))
    }

    @Test fun `portfolio shows your companies first and groups the rest under each colleague`() {
        val view = portfolioView(portfolio(
            company("a", "done"), company("b", "you"),
            company("c", "team", "Fixture Zed", "m2", "Fixture office two"), company("d", "team", "Fixture Amy", "m1"),
            company("e", "team", "Fixture Zed", "m2"),
        ))!!
        assertEquals(listOf("b"), view.yourMove.map { it.id })
        assertEquals(listOf("a"), view.caughtUp.map { it.id })
        assertEquals(2, view.yoursCount)
        assertEquals(listOf("Fixture Amy", "Fixture Zed"), view.colleagues.map { it.manager })
        assertEquals(listOf("c", "e"), view.colleagues[1].companies.map { it.id })
        assertEquals("Fixture office two", view.colleagues[1].office)
        assertEquals("", view.colleagues[0].office)
    }

    @Test fun `a colleague company can never be your move and yours never has a manager`() {
        assertNull(portfolioView(portfolio(company("a", "you", "Fixture Amy", "m1"))))
        assertNull(portfolioView(portfolio(company("a", "team"))))
        assertNull(portfolioView(portfolio(company("a", "done", managerId = "m1"))))
        assertNull(portfolioView(portfolio(company("a", "team", "Fixture Amy", "m1"), company("b", "team", "Fixture Other", "m1"))))
        assertNull(portfolioView(portfolio(company("a", "later"))))
    }

    @Test fun `needs you adds your-move deals and your-move clients`() {
        val p = pipelineView(pipeline(deal("a", "intro_call"), deal("b", "closed")))
        val q = portfolioView(portfolio(company("c", "you"), company("d", "team", "Fixture Amy", "m1")))
        assertEquals(2, needsYouCount(p, q))
        assertEquals(0, needsYouCount(null, null))
        assertEquals("Pipeline, 2", pipelineTabLabel(p))
        assertEquals("Portfolio, 1", portfolioTabLabel(q))
        assertEquals("Pipeline", pipelineTabLabel(null))
    }
}
