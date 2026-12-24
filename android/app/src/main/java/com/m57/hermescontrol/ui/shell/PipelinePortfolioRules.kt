package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. Pipeline and Portfolio (Dec 24 prototype, "Pipeline and portfolio").
// Work side only: read through Punch's service, never from a Caesar route.
// Pure rules: nothing here fetches, saves or changes its inputs.
// Stage names and default moves match deal_stage.py in treehouse-next.

internal const val PIPELINE_SCHEMA = "treehouse-pipeline-v1"
internal const val PORTFOLIO_SCHEMA = "treehouse-portfolio-v1"
internal const val PIPELINE_ROW_CAP = 500

internal enum class DealMove(val wire: String, val heading: String) {
    YOU("you", "Your move"),
    THEM("them", "Waiting on them"),
    STALLED("stalled", "Stalled"),
    DONE("done", "Done"),
}

internal enum class DealStage(val wire: String, val label: String, val shortLabel: String, val defaultMove: DealMove) {
    INTRO_CALL("intro_call", "Intro call", "Intro", DealMove.YOU),
    DILIGENCE_LIST_SENT("diligence_list_sent", "Diligence list sent", "List", DealMove.THEM),
    DATA_ROOM_REVIEW("data_room_review", "Data room review", "Data", DealMove.YOU),
    INVESTOR_CALL("investor_call", "Investor call", "Invest.", DealMove.YOU),
    TERM_SHEET_OUT("term_sheet_out", "Term sheet out", "Terms", DealMove.THEM),
    UNDERWRITING_AND_LOAN_DOCS("underwriting_and_loan_docs", "Underwriting and loan docs", "Docs", DealMove.YOU),
    CLOSED("closed", "Closed", "Closed", DealMove.DONE),
}

internal fun dealStageOf(wire: String): DealStage? = DealStage.entries.firstOrNull { it.wire == wire }

/** Who has the next move. Null means the deal was passed on and is not shown. */
internal fun whoseMove(stage: DealStage, flag: String): DealMove? = when (flag) {
    "active" -> stage.defaultMove
    "stalled" -> DealMove.STALLED
    else -> null
}

@Serializable
data class PipelineDeal(
    val id: String,
    val name: String,
    val stage: String,
    val flag: String = "active",
    val about: String = "",
    val nextStep: String = "",
    val since: String = "",
    val companyId: String? = null,
)

@Serializable
data class PipelineResponse(val schema: String, val deals: List<PipelineDeal>)

internal data class PipelineRow(val deal: PipelineDeal, val stage: DealStage, val move: DealMove)
internal data class PipelineGroup(val move: DealMove, val rows: List<PipelineRow>)
internal data class PipelineStageCount(val stage: DealStage, val count: Int)

internal data class PipelineView(
    val total: Int,
    val needsYou: Int,
    val funnel: List<PipelineStageCount>,
    val filter: DealStage?,
    val groups: List<PipelineGroup>,
)

/**
 * The Pipeline list. Passed deals are left out. Groups come in the order
 * your move, waiting on them, stalled, done; an empty group is left out.
 * The funnel always counts every deal that is shown, whatever the filter.
 * Returns null when the reply is not one this screen understands.
 */
internal fun pipelineView(response: PipelineResponse, filter: DealStage? = null): PipelineView? {
    if (response.schema != PIPELINE_SCHEMA || response.deals.size > PIPELINE_ROW_CAP) return null
    if (response.deals.map { it.id }.toSet().size != response.deals.size) return null
    val rows = mutableListOf<PipelineRow>()
    for (deal in response.deals) {
        val stage = dealStageOf(deal.stage) ?: return null
        if (deal.id.isBlank() || deal.name.isBlank() || deal.flag !in setOf("active", "stalled", "passed")) return null
        val move = whoseMove(stage, deal.flag) ?: continue
        rows += PipelineRow(deal, stage, move)
    }
    val shown = rows.filter { filter == null || it.stage == filter }
    return PipelineView(
        total = rows.size,
        needsYou = rows.count { it.move == DealMove.YOU },
        funnel = DealStage.entries.map { stage -> PipelineStageCount(stage, rows.count { it.stage == stage }) },
        filter = filter,
        groups = DealMove.entries.mapNotNull { move ->
            shown.filter { it.move == move }.takeIf { it.isNotEmpty() }?.let { PipelineGroup(move, it) }
        },
    )
}

/** Second line of a pipeline row: "Data room review · Opened 3 days ago". */
internal fun pipelineRowDetail(row: PipelineRow): String =
    listOf(row.stage.label, if (row.move == DealMove.STALLED) "Stalled" else "", row.deal.since.trim())
        .filter { it.isNotEmpty() }.joinToString(" · ")

@Serializable
data class PortfolioCompany(
    val id: String,
    val name: String,
    /** "you" (something is due from Taylor), "done" (all caught up) or "team" (a colleague's company). */
    val move: String,
    val headline: String = "",
    val since: String = "",
    /** The colleague who manages it, or null when it is Taylor's own client. */
    val manager: String? = null,
    val managerId: String? = null,
    val managerOffice: String? = null,
)

@Serializable
data class PortfolioResponse(val schema: String, val companies: List<PortfolioCompany>)

internal data class ColleagueGroup(val managerId: String, val manager: String, val office: String, val companies: List<PortfolioCompany>)

internal data class PortfolioView(
    val yoursCount: Int,
    val yourMove: List<PortfolioCompany>,
    val caughtUp: List<PortfolioCompany>,
    val colleagues: List<ColleagueGroup>,
)

/**
 * The Portfolio list: Taylor's own companies first (your move, then all caught
 * up), then each colleague's companies under that colleague's name.
 * A colleague's company never shows as Taylor's move, and one of Taylor's
 * never carries a manager. Returns null for a reply that breaks either rule.
 */
internal fun portfolioView(response: PortfolioResponse): PortfolioView? {
    val all = response.companies
    if (response.schema != PORTFOLIO_SCHEMA || all.size > PIPELINE_ROW_CAP) return null
    if (all.map { it.id }.toSet().size != all.size) return null
    for (c in all) {
        if (c.id.isBlank() || c.name.isBlank() || c.move !in setOf("you", "done", "team")) return null
        val managed = !c.manager.isNullOrBlank() && !c.managerId.isNullOrBlank()
        if ((c.move == "team") != managed) return null
        if (c.move != "team" && (c.manager != null || c.managerId != null)) return null
    }
    val team = all.filter { it.move == "team" }
    if (team.groupBy { it.managerId }.values.any { rows -> rows.map { it.manager }.toSet().size != 1 }) return null
    val groups = team.groupBy { it.managerId!! }.map { (id, rows) ->
        ColleagueGroup(id, rows.first().manager!!.trim(), rows.firstNotNullOfOrNull { it.managerOffice }?.trim().orEmpty(), rows)
    }.sortedWith(compareBy({ it.manager }, { it.managerId }))
    return PortfolioView(
        yoursCount = all.count { it.move != "team" },
        yourMove = all.filter { it.move == "you" },
        caughtUp = all.filter { it.move == "done" },
        colleagues = groups,
    )
}

/** "3 deals and clients need you": your-move deals plus your-move clients. */
internal fun needsYouCount(pipeline: PipelineView?, portfolio: PortfolioView?): Int =
    (pipeline?.needsYou ?: 0) + (portfolio?.yourMove?.size ?: 0)

internal fun pipelineTabLabel(view: PipelineView?): String = if (view == null) "Pipeline" else "Pipeline, ${view.total}"
internal fun portfolioTabLabel(view: PortfolioView?): String = if (view == null) "Portfolio" else "Portfolio, ${view.yoursCount}"
