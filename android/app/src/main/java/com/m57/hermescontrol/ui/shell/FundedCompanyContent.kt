package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

// Draft, not compiled. The funded company page, matched on Dec 24 to
// design/screens/07-funded-company-best-way-in.png. Work side only.
// It takes plain values Punch's reader has already filled in and reads nothing itself.
// Every button hands a tap back to the caller. Adding to Prospects, adding a task
// and moving to the pipeline are the caller's to carry out; a pipeline move is a
// proposal Taylor confirms (pipeline_move.py). Nothing is sent from here.

internal data class RoundInvestor(val id: String, val name: String, val ledTheRound: Boolean)

internal data class StoryLink(val id: String, val title: String, val source: String)

internal data class FundedCompanyPage(
    val id: String,
    val name: String,
    /** "El Segundo · Robotics" */
    val placeLine: String,
    val about: String,
    val prospect: ProspectMark,
    val inPipeline: Boolean,
    val paths: List<IntroPath>?,
    /** "$18M Series A" */
    val round: String,
    val announced: String,
    val roundSource: String,
    val investors: List<RoundInvestor>,
    val logged: List<String>,
    val known: List<String>,
    /** "Dec 16": the day the records were last brought up to date. Empty leaves the line out. */
    val recordsAsOf: String,
    val news: List<StoryLink>,
)

@Composable
internal fun FundedCompanyContent(
    page: FundedCompanyPage?,
    onBack: (() -> Unit)?,
    onAddProspect: (String) -> Unit,
    onRemoveProspect: (String) -> Unit,
    onDraftOutreach: (String) -> Unit,
    onAddTask: (String) -> Unit,
    onPipeline: (String) -> Unit,
    onOpenPerson: (IntroPathRow) -> Unit,
    onDraftPath: (IntroPathRow) -> Unit,
    onOpenInvestor: (String) -> Unit,
    onOpenStory: (String) -> Unit,
    onAskPunch: (String) -> Unit,
    onTellPunch: (String) -> Unit,
) {
    if (page == null || page.id.isBlank() || page.name.isBlank()) {
        DealsPage { DealsDim("This company is unavailable right now.") }
        return
    }
    DealsPage {
        DealsPageHead(page.placeLine, page.name, onBack, DealsLook.titleBelowText)
        if (page.about.isNotBlank()) DealsBody(page.about)
        DealsActs {
            val tag = prospectTagLabel(page.prospect)
            if (tag != null) {
                ProspectPill(tag)
                DealsPlainButton("Remove") { onRemoveProspect(page.id) }
            } else {
                DealsFillButton("Add to Prospects") { onAddProspect(page.id) }
            }
            DealsLineButton("Draft outreach") { onDraftOutreach(page.id) }
            DealsLineButton("Add to tasks") { onAddTask(page.id) }
            DealsLineButton(pipelineButtonLabel(page.inPipeline)) { onPipeline(page.id) }
        }
        BestWayInCard(page.paths, onOpenPerson, onDraftPath)
        DealsCard(page.round.ifBlank { "Funding" }) {
            val source = roundSourceLine(page.announced, page.roundSource)
            if (source.isNotEmpty()) DealsDim(source)
            page.investors.forEachIndexed { index, investor ->
                DealsLinkRow(investor.name, investorRoleLine(investor.ledTheRound), divider = index > 0) { onOpenInvestor(investor.id) }
            }
        }
        if (page.logged.isNotEmpty()) DealsCard("What you’ve logged") {
            for (line in page.logged) DealsParagraph(line)
            Box(Modifier.padding(top = 6.dp)) { DealsDim("Logged today") }
        }
        DealsCard("What we already know") {
            for (line in page.known) DealsParagraph(line)
            if (page.recordsAsOf.isNotBlank()) Box(Modifier.padding(top = 6.dp)) { DealsDim("Your records as of ${page.recordsAsOf.trim()}.") }
        }
        if (page.news.isNotEmpty()) DealsCard("In the news") {
            for (story in page.news) DealsLinkRow(story.title, story.source, divider = true) { onOpenStory(story.id) }
        }
        DealsActsTight {
            DealsLineButton("Ask Punch about them") { onAskPunch(page.id) }
            DealsLineButton("Tell Punch something") { onTellPunch(page.id) }
        }
    }
}

/** The sage block that says the company is already in Prospects: button-sized, not a button. */
@Composable
private fun ProspectPill(text: String) {
    DealsPill { Text(text, color = DealsLook.onFill, fontSize = DealsLook.tagSize) }
}
