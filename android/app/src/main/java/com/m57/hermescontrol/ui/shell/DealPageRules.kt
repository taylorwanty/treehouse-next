package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. The deal page (Dec 24 prototype, "deal:<id>").
// Work side only. Pure rules. A stage never moves by itself: a move is a
// proposal that Taylor confirms, matching propose_stage in deal_stage.py.

internal const val DEAL_PAGE_SCHEMA = "treehouse-deal-page-v1"

@Serializable
data class DealLink(val id: String, val name: String)

@Serializable
data class DealPageResponse(
    val schema: String,
    val deal: PipelineDeal,
    val contact: String? = null,
    val investor: DealLink? = null,
    /** Set when the deal belongs to an existing client, so the page can link the whole relationship. */
    val client: DealLink? = null,
    val touched: List<String> = emptyList(),
)

internal enum class StageStepState { DONE, NOW, AHEAD }
internal data class StageStep(val stage: DealStage, val text: String, val state: StageStepState)

internal data class DealPageView(
    val deal: PipelineDeal,
    val stage: DealStage,
    val move: DealMove,
    val status: String,
    val detail: String,
    val steps: List<StageStep>,
    val next: DealStage?,
    val contact: String?,
    val investor: DealLink?,
    val client: DealLink?,
    val touched: List<String>,
    val stalled: Boolean,
)

/** The seven stages, each marked done, now or ahead. */
internal fun stageSteps(current: DealStage): List<StageStep> = DealStage.entries.map { stage ->
    when {
        stage.ordinal < current.ordinal -> StageStep(stage, stage.label, StageStepState.DONE)
        stage == current -> StageStep(stage, "${stage.label} · now", StageStepState.NOW)
        else -> StageStep(stage, stage.label, StageStepState.AHEAD)
    }
}

/** The stage a "Move to …" button offers, or null once the deal is closed. */
internal fun nextStage(current: DealStage): DealStage? = DealStage.entries.getOrNull(current.ordinal + 1)

/**
 * The deal page, or null when the reply cannot be shown: wrong schema, unknown
 * stage, or a deal that was passed on (it has left the pipeline).
 */
internal fun dealPageView(response: DealPageResponse): DealPageView? {
    val deal = response.deal
    if (response.schema != DEAL_PAGE_SCHEMA || deal.id.isBlank() || deal.name.isBlank()) return null
    val stage = dealStageOf(deal.stage) ?: return null
    if (deal.flag !in setOf("active", "stalled")) return null
    val move = whoseMove(stage, deal.flag) ?: return null
    fun link(value: DealLink?) = value?.takeIf { it.id.isNotBlank() && it.name.isNotBlank() }
    val since = deal.since.trim()
    return DealPageView(
        deal = deal,
        stage = stage,
        move = move,
        status = move.heading,
        detail = if (move == DealMove.STALLED && since.isNotEmpty()) "Stalled · $since" else since,
        steps = stageSteps(stage),
        next = nextStage(stage),
        contact = response.contact?.trim()?.takeIf { it.isNotEmpty() },
        investor = link(response.investor),
        client = link(response.client),
        touched = response.touched.map { it.trim() }.filter { it.isNotEmpty() },
        stalled = deal.flag == "stalled",
    )
}

/** What Punch proposes after Taylor says what happened. Shape of propose_stage in deal_stage.py. */
@Serializable
data class StageProposal(val from: String, val to: String, val label: String, val needsConfirmation: Boolean)

/**
 * The stage a proposal would move the deal to, or null when it must not be
 * offered: it does not ask for confirmation, it starts from a stage the deal
 * is no longer at, or it names a stage this app does not know.
 */
internal fun proposedStage(proposal: StageProposal, current: DealStage): DealStage? {
    if (!proposal.needsConfirmation || proposal.from != current.wire) return null
    val to = dealStageOf(proposal.to) ?: return null
    return to.takeIf { it != current && proposal.label == it.label }
}

/**
 * What Punch proposes once a deal is closed (Taylor, Dec 24): move it to Portfolio.
 * Shape of propose_portfolio in deal_stage.py. The page shows it instead of a
 * "Move to …" button, and nothing moves until Taylor confirms.
 */
@Serializable
data class PortfolioProposal(val deal: String, val move: String, val label: String, val needsConfirmation: Boolean)

internal const val PORTFOLIO_MOVE = "to_portfolio"

/** True when the proposal may be offered on this page: a closed, active deal, this deal, asking first. */
internal fun portfolioOffer(proposal: PortfolioProposal?, view: DealPageView): Boolean =
    proposal != null && proposal.needsConfirmation && proposal.move == PORTFOLIO_MOVE &&
        proposal.deal == view.deal.id && view.stage == DealStage.CLOSED && !view.stalled && proposal.label.isNotBlank()

internal fun portfolioConfirmQuestion(dealName: String): String = "Move $dealName to Portfolio?"
internal fun stageConfirmQuestion(dealName: String, to: DealStage): String = "Move $dealName to ${to.label}?"
internal fun stalledButtonLabel(stalled: Boolean): String = if (stalled) "Not stalled anymore" else "Mark as stalled"
