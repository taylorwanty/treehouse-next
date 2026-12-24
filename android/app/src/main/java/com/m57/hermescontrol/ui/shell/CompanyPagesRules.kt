package com.m57.hermescontrol.ui.shell

// Draft, not compiled. Wording rules for four pages the Dec 24 prototype shows
// and the first drafts left out: the funded company page, the investor page,
// the client page (Taylor's own client, or a colleague's company) and Prospects.
// Work side only. Pure rules: nothing here fetches, saves or changes its inputs.
// The pages take plain values that Punch's reader fills in; no reply shape is
// set here, because no Python module in treehouse-next returns a whole page.

internal enum class ProspectMark { NOT_A_PROSPECT, ADDED_BY_PUNCH, ADDED_BY_TAYLOR }

/** The tag on a funded company's page, or null when it is not in Prospects and the page offers "Add to Prospects". */
internal fun prospectTagLabel(mark: ProspectMark): String? = when (mark) {
    ProspectMark.NOT_A_PROSPECT -> null
    ProspectMark.ADDED_BY_PUNCH -> "Added to Prospects by Punch"
    ProspectMark.ADDED_BY_TAYLOR -> "In Prospects"
}

/**
 * The quiet line under a company in Prospects: "Added by Punch today · $18M Series A".
 * Null for a company that is not a prospect. An unknown day or round is left out, never guessed.
 */
internal fun prospectRowLine(mark: ProspectMark, addedOn: String, round: String): String? {
    val who = when (mark) {
        ProspectMark.NOT_A_PROSPECT -> return null
        ProspectMark.ADDED_BY_PUNCH -> "Added by Punch"
        ProspectMark.ADDED_BY_TAYLOR -> "Added by you"
    }
    val added = listOf(who, addedOn.trim()).filter { it.isNotEmpty() }.joinToString(" ")
    return listOf(added, round.trim()).filter { it.isNotEmpty() }.joinToString(" · ")
}

/** The quiet line under a company in All fundings: "$18M Series A · Led by Tidewater Ventures". */
internal fun fundingRowLine(round: String, leadInvestor: String): String =
    listOf(round.trim(), leadInvestor.trim().let { if (it.isEmpty()) "" else "Led by $it" })
        .filter { it.isNotEmpty() }.joinToString(" · ")

/** The last button on a funded company's page. Moving is a proposal Taylor confirms (pipeline_move.py). */
internal fun pipelineButtonLabel(inPipeline: Boolean): String = if (inPipeline) "In your pipeline" else "Move to pipeline"

internal fun investorRoleLine(ledTheRound: Boolean): String = if (ledTheRound) "Led the round" else "Also invested"

/** "Announced today · Term sheet newsletter, today". */
internal fun roundSourceLine(announced: String, source: String): String =
    listOf(announced.trim(), source.trim()).filter { it.isNotEmpty() }.joinToString(" · ")

/** Under a portfolio company on an investor's page: who manages it, or "Yours". */
internal fun portfolioOwnerLine(manager: String?, office: String?): String {
    val name = manager?.trim().orEmpty()
    if (name.isEmpty()) return "Yours"
    val place = office?.trim().orEmpty()
    return if (place.isEmpty()) name else "$name · $place"
}

/** The small line at the top of a client's card. A client is never "Waiting on them": that is for deals. */
internal fun clientStatusLabel(yourMove: Boolean): String = if (yourMove) "Your move" else "Nothing due"

/**
 * The name of a second open item on a client's page. A deal named
 * "Kestrel Optics, growth loan" reads "Growth loan" there, since the page is already Kestrel's.
 */
internal fun openItemTitle(dealName: String): String {
    val name = dealName.trim()
    val tail = name.substringAfter(", ", "").trim()
    val shown = tail.ifEmpty { name }
    return shown.replaceFirstChar { it.uppercase() }
}

/** "Intro call · Hold the intro call on the new loan". */
internal fun openItemLine(stage: DealStage, nextStep: String): String =
    listOf(stage.label, nextStep.trim()).filter { it.isNotEmpty() }.joinToString(" · ")

/** What follows the contact's name in Keeping in touch: "Last call Nov 18. Next quarterly call by Feb 18." */
internal fun keepingInTouchLine(lastCall: String, nextCall: String): String =
    listOf(lastCall, nextCall).map { it.trim().trimEnd('.') }.filter { it.isNotEmpty() }.joinToString(" ") { "$it." }

internal fun managedByTitle(manager: String): String = "Managed by ${manager.trim()}"

/** Under the colleague on one of their companies: "Boston office · what Dana covers". */
internal fun coversLine(manager: String, office: String): String {
    val covers = "what ${firstName(manager)} covers"
    return if (office.isBlank()) covers else "${office.trim()} · $covers"
}
