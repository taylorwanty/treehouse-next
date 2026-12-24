package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screen over PipelinePortfolioRules.kt.
// It takes replies that Punch's reader has already fetched; it does no reading
// of its own, so there is no server path or Retrofit call in this file.
// Mount it only behind the Punch owner check (see ManualMeetingPrepContent).

@Composable
internal fun PipelinePortfolioContent(
    pipeline: PipelineResponse?,
    portfolio: PortfolioResponse?,
    onOpenDeal: (String) -> Unit,
    onOpenCompany: (String) -> Unit,
    onOpenColleague: (String) -> Unit,
) {
    var showPortfolio by remember { mutableStateOf(false) }
    var filter by remember { mutableStateOf<DealStage?>(null) }
    val pipelineView = pipeline?.let { pipelineView(it, filter) }
    val portfolioView = portfolio?.let { portfolioView(it) }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            TextButton(onClick = { showPortfolio = false }) { Text(pipelineTabLabel(pipelineView)) }
            TextButton(onClick = { showPortfolio = true }) { Text(portfolioTabLabel(portfolioView)) }
        }
        if (showPortfolio) PortfolioList(portfolioView, onOpenCompany, onOpenColleague)
        else PipelineList(pipelineView, onFilter = { filter = if (filter == it) null else it }, onOpenDeal = onOpenDeal)
    }
}

@Composable
private fun PipelineList(view: PipelineView?, onFilter: (DealStage) -> Unit, onOpenDeal: (String) -> Unit) {
    if (view == null) {
        Text("Pipeline is unavailable right now.")
        return
    }
    CommandCard("Where everything is") {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            for (entry in view.funnel) {
                TextButton(onClick = { onFilter(entry.stage) }) { Text("${entry.count}\n${entry.stage.shortLabel}") }
            }
        }
        view.filter?.let { stage ->
            Row {
                Text(stage.label)
                TextButton(onClick = { onFilter(stage) }) { Text("Show all") }
            }
        }
    }
    if (view.groups.isEmpty()) Text(if (view.filter == null) "No deals in your pipeline." else "No deals at this stage.")
    for (group in view.groups) {
        CommandCard(group.move.heading) {
            for (row in group.rows) {
                TextButton(onClick = { onOpenDeal(row.deal.id) }) { Text(row.deal.name) }
                if (row.deal.nextStep.isNotBlank()) Text(row.deal.nextStep)
                Text(pipelineRowDetail(row), style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

@Composable
private fun PortfolioList(view: PortfolioView?, onOpenCompany: (String) -> Unit, onOpenColleague: (String) -> Unit) {
    if (view == null) {
        Text("Portfolio is unavailable right now.")
        return
    }
    @Composable
    fun rows(companies: List<PortfolioCompany>) {
        for (company in companies) {
            TextButton(onClick = { onOpenCompany(company.id) }) { Text(company.name) }
            if (company.headline.isNotBlank()) Text(company.headline)
            if (company.since.isNotBlank()) Text(company.since, style = MaterialTheme.typography.bodySmall)
        }
    }
    if (view.yourMove.isNotEmpty()) CommandCard("Your move") { rows(view.yourMove) }
    if (view.caughtUp.isNotEmpty()) CommandCard("All caught up") { rows(view.caughtUp) }
    Text("Quarterly calls and investor check-ins come up by themselves when they’re due.", style = MaterialTheme.typography.bodySmall)
    if (view.colleagues.isNotEmpty()) {
        Text("Colleagues’ companies", style = MaterialTheme.typography.titleMedium)
        for (group in view.colleagues) {
            CommandCard(group.manager) {
                TextButton(onClick = { onOpenColleague(group.managerId) }) {
                    Text(if (group.office.isBlank()) "Open ${group.manager}" else group.office)
                }
                rows(group.companies)
            }
        }
        Text("From the firm’s portfolio list. You only hear about big changes at these.", style = MaterialTheme.typography.bodySmall)
    }
}
