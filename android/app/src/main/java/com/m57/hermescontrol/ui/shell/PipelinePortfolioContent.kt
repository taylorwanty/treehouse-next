package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp

// Draft, not compiled. Thin screen over PipelinePortfolioRules.kt, matched on
// Dec 24 to design/screens/25-pipeline.png and 26-portfolio.png.
// It takes replies that Punch's reader has already fetched; it does no reading
// of its own, so there is no server path or Retrofit call in this file.
// Work side only. Mount it only behind the Punch owner check (see ManualMeetingPrepContent).

internal const val DEALS_PAGE_TITLE = "Pipeline and portfolio"

@Composable
internal fun PipelinePortfolioContent(
    pipeline: PipelineResponse?,
    portfolio: PortfolioResponse?,
    /** The word after the dot in the small blue line: "Today" in the prototype. Empty leaves it out. */
    updated: String,
    onBack: (() -> Unit)?,
    onOpenDeal: (String) -> Unit,
    onOpenCompany: (String) -> Unit,
    onOpenColleague: (String) -> Unit,
    startOnPortfolio: Boolean = false,
) {
    var showPortfolio by remember { mutableStateOf(startOnPortfolio) }
    var filter by remember { mutableStateOf<DealStage?>(null) }
    val pipelineView = pipeline?.let { pipelineView(it, filter) }
    val portfolioView = portfolio?.let { portfolioView(it) }
    DealsPage {
        DealsPageHead(if (updated.isBlank()) DEALS_PAGE_TITLE else "$DEALS_PAGE_TITLE · $updated", DEALS_PAGE_TITLE, onBack)
        DealsSeg(pipelineTabLabel(pipelineView), portfolioTabLabel(portfolioView), showPortfolio) { showPortfolio = it }
        if (showPortfolio) PortfolioList(portfolioView, onOpenCompany, onOpenColleague)
        else PipelineList(pipelineView, onFilter = { filter = if (filter == it) null else it }, onOpenDeal = onOpenDeal)
    }
}

@Composable
private fun PipelineList(view: PipelineView?, onFilter: (DealStage) -> Unit, onOpenDeal: (String) -> Unit) {
    if (view == null) {
        DealsDim("Pipeline is unavailable right now.")
        return
    }
    DealsCard("Where everything is") {
        Row(Modifier.fillMaxWidth().padding(top = DealsLook.funnelAbove), horizontalArrangement = Arrangement.spacedBy(DealsLook.stageBarGap)) {
            for (entry in view.funnel) {
                val chosen = view.filter == entry.stage
                Column(
                    Modifier.weight(1f).heightIn(min = DealsLook.funnelMin).clip(RoundedCornerShape(DealsLook.funnelRadius))
                        .background(if (chosen) DealsLook.workFill else DealsLook.well)
                        .clickable { onFilter(entry.stage) }.padding(horizontal = 1.dp, vertical = 6.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text("${entry.count}", color = if (chosen) DealsLook.onWorkFill else DealsLook.ink,
                        fontSize = DealsLook.funnelCountSize, fontWeight = FontWeight.Bold)
                    Text(entry.stage.shortLabel, color = if (chosen) DealsLook.onWorkFill else DealsLook.dim,
                        fontSize = DealsLook.tagSize, textAlign = TextAlign.Center, maxLines = 1)
                }
            }
        }
        view.filter?.let { stage ->
            Row(Modifier.padding(top = 10.dp), verticalAlignment = Alignment.CenterVertically) {
                DealsBody(stage.label)
                DealsPlainButton("Show all") { onFilter(stage) }
            }
        }
    }
    if (view.groups.isEmpty()) DealsDim("No deals at this stage.")
    for (group in view.groups) {
        DealsCard(group.move.heading) {
            for (row in group.rows) {
                DealsRow(divider = true, onClick = { onOpenDeal(row.deal.id) }) {
                    Column(Modifier.weight(1f)) {
                        DealsBody(row.deal.name, strong = true)
                        if (row.deal.nextStep.isNotBlank()) DealsMoveLine(row.deal.nextStep, yours = row.move == DealMove.YOU)
                        DealsDim(pipelineRowDetail(row))
                        DealsStageBar(row.stage)
                    }
                    DealsChevron()
                }
            }
        }
    }
    DealsDim("Your Trello pipeline board would stay in step with this.")
}

@Composable
private fun PortfolioRows(companies: List<PortfolioCompany>, onOpenCompany: (String) -> Unit) {
    for (company in companies) {
        DealsRow(divider = true, onClick = { onOpenCompany(company.id) }) {
            Column(Modifier.weight(1f)) {
                DealsBody(company.name, strong = true)
                if (company.headline.isNotBlank()) DealsMoveLine(company.headline, yours = company.move == "you")
                if (company.since.isNotBlank()) DealsDim(company.since)
            }
            DealsChevron()
        }
    }
}

@Composable
private fun PortfolioList(view: PortfolioView?, onOpenCompany: (String) -> Unit, onOpenColleague: (String) -> Unit) {
    if (view == null) {
        DealsDim("Portfolio is unavailable right now.")
        return
    }
    if (view.yourMove.isNotEmpty()) DealsCard("Your move") { PortfolioRows(view.yourMove, onOpenCompany) }
    if (view.caughtUp.isNotEmpty()) DealsCard("All caught up") { PortfolioRows(view.caughtUp, onOpenCompany) }
    DealsDim("Quarterly calls and investor check-ins come up by themselves when they’re due.")
    if (view.colleagues.isNotEmpty()) {
        // The prototype sets this label 18px below the line above it and 8px above the first card.
        Box(Modifier.padding(top = 18.dp, bottom = 8.dp)) { DealsLabel("Colleagues’ companies") }
        for (group in view.colleagues) {
            DealsCard(null) {
                Row(
                    Modifier.fillMaxWidth().heightIn(min = DealsLook.buttonMin).clickable { onOpenColleague(group.managerId) },
                    horizontalArrangement = Arrangement.spacedBy(DealsLook.rowGap),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(Modifier.weight(1f)) { DealsHeading(group.manager) }
                    if (group.office.isNotBlank()) DealsDim(group.office)
                    DealsChevron()
                }
                PortfolioRows(group.companies, onOpenCompany)
            }
        }
        DealsDim("From the firm’s portfolio list. You only hear about big changes at these.")
    }
}
