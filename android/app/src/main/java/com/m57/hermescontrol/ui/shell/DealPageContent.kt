package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screen over DealPageRules.kt. Work side only.
// Every change is a callback for the caller to save after Taylor's tap.
// Moving a stage, marking stalled and passing each ask first.

@Composable
internal fun DealPageContent(
    response: DealPageResponse?,
    onTellPunch: (dealId: String) -> Unit,
    onConfirmMove: (dealId: String, to: DealStage) -> Unit,
    onSetStalled: (dealId: String, stalled: Boolean) -> Unit,
    onConfirmPassed: (dealId: String) -> Unit,
    onOpenInvestor: (String) -> Unit,
    onOpenClient: (String) -> Unit,
) {
    val view = response?.let { dealPageView(it) }
    if (view == null) {
        Text("This deal is unavailable right now.")
        return
    }
    var askMove by remember(view.deal.id, view.stage) { mutableStateOf(false) }
    var askPassed by remember(view.deal.id) { mutableStateOf(false) }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (view.deal.about.isNotBlank()) Text(view.deal.about, style = MaterialTheme.typography.labelMedium)
        Text(view.deal.name, style = MaterialTheme.typography.headlineSmall)
        CommandCard(view.status) {
            if (view.deal.nextStep.isNotBlank()) Text(view.deal.nextStep)
            if (view.detail.isNotBlank()) Text(view.detail, style = MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { onTellPunch(view.deal.id) }) { Text("Tell Punch what happened") }
                view.next?.let { next -> TextButton(onClick = { askMove = true }) { Text("Move to ${next.label}") } }
            }
            val next = view.next
            if (askMove && next != null) {
                Text(stageConfirmQuestion(view.deal.name, next))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { askMove = false; onConfirmMove(view.deal.id, next) }) { Text("Move it") }
                    TextButton(onClick = { askMove = false }) { Text("Cancel") }
                }
            }
        }
        CommandCard("Stage") {
            for (step in view.steps) {
                val mark = when (step.state) {
                    StageStepState.DONE -> "✓ "
                    StageStepState.NOW -> "● "
                    StageStepState.AHEAD -> "○ "
                }
                Text(mark + step.text)
            }
        }
        if (view.touched.isNotEmpty()) CommandCard("What you’ve touched on") { for (line in view.touched) Text(line) }
        if (view.contact != null || view.investor != null || view.client != null) CommandCard("People") {
            view.contact?.let { Text(it) }
            view.investor?.let { investor ->
                TextButton(onClick = { onOpenInvestor(investor.id) }) { Text(investor.name) }
                Text("Their investor", style = MaterialTheme.typography.bodySmall)
            }
            view.client?.let { client ->
                TextButton(onClick = { onOpenClient(client.id) }) { Text(client.name) }
                Text("Existing client. See the whole relationship", style = MaterialTheme.typography.bodySmall)
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            TextButton(onClick = { onSetStalled(view.deal.id, !view.stalled) }) { Text(stalledButtonLabel(view.stalled)) }
            TextButton(onClick = { askPassed = true }) { Text("We passed") }
        }
        if (askPassed) {
            Text("Mark ${view.deal.name} as passed? It leaves the pipeline.")
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { askPassed = false; onConfirmPassed(view.deal.id) }) { Text("We passed") }
                TextButton(onClick = { askPassed = false }) { Text("Cancel") }
            }
        }
    }
}
