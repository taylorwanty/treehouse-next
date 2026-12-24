package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight

// Draft, not compiled. Thin screen over DealPageRules.kt, matched on Dec 24 to
// design/screens/10-deal-page.png. Work side only.
// Every change is a callback for the caller to save after Taylor's tap.
// Moving a stage and passing each ask first. The prototype moves at once and
// offers Undo; asking first is the rule in BUILD_QUEUE.md, so the two question
// lines below are the one place this page shows words the prototype does not.

@Composable
internal fun DealPageContent(
    response: DealPageResponse?,
    onBack: (() -> Unit)?,
    onTellPunch: (dealId: String) -> Unit,
    onConfirmMove: (dealId: String, to: DealStage) -> Unit,
    onSetStalled: (dealId: String, stalled: Boolean) -> Unit,
    onConfirmPassed: (dealId: String) -> Unit,
    onOpenInvestor: (String) -> Unit,
    onOpenClient: (String) -> Unit,
) {
    val view = response?.let { dealPageView(it) }
    if (view == null) {
        DealsPage { DealsDim("This deal is unavailable right now.") }
        return
    }
    var askMove by remember(view.deal.id, view.stage) { mutableStateOf(false) }
    var askPassed by remember(view.deal.id) { mutableStateOf(false) }
    DealsPage {
        DealsPageHead(view.deal.about, view.deal.name, onBack, DealsLook.titleBelowText)
        DealsCard(null) {
            DealsMoveLine(view.status, yours = view.move == DealMove.YOU)
            if (view.deal.nextStep.isNotBlank()) DealsHeading(view.deal.nextStep)
            if (view.detail.isNotBlank()) DealsDim(view.detail)
            Box(Modifier.padding(top = DealsLook.actsMargin)) {
                DealsActsTight {
                    DealsFillButton("Tell Punch what happened") { onTellPunch(view.deal.id) }
                    view.next?.let { next -> DealsLineButton("Move to ${next.label}") { askMove = true } }
                }
            }
            val next = view.next
            if (askMove && next != null) {
                DealsParagraph(stageConfirmQuestion(view.deal.name, next))
                Box(Modifier.padding(top = DealsLook.actsGap)) {
                    DealsActsTight {
                        DealsFillButton("Move it") { askMove = false; onConfirmMove(view.deal.id, next) }
                        DealsPlainButton("Cancel") { askMove = false }
                    }
                }
            }
        }
        DealsCard("Stage") {
            for (step in view.steps) {
                Row(
                    Modifier.padding(vertical = DealsLook.stepPad),
                    horizontalArrangement = Arrangement.spacedBy(DealsLook.rowGap),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    DealsCheck(done = step.state == StageStepState.DONE)
                    Text(
                        step.text,
                        color = if (step.state == StageStepState.AHEAD) DealsLook.dim else DealsLook.ink,
                        fontSize = DealsLook.bodySize,
                        lineHeight = DealsLook.bodyLine,
                        fontWeight = if (step.state == StageStepState.NOW) FontWeight.Bold else FontWeight.Normal,
                    )
                }
            }
        }
        if (view.touched.isNotEmpty()) DealsCard("What you’ve touched on") { for (line in view.touched) DealsParagraph(line) }
        if (view.contact != null || view.investor != null || view.client != null) DealsCard("People") {
            view.contact?.let { DealsParagraph(it) }
            view.investor?.let { investor ->
                DealsLinkRow(investor.name, "Their investor", divider = false) { onOpenInvestor(investor.id) }
            }
            view.client?.let { client ->
                DealsLinkRow(client.name, "Existing client. See the whole relationship", divider = view.investor != null) {
                    onOpenClient(client.id)
                }
            }
        }
        Column {
            DealsActs {
                DealsPlainButton(stalledButtonLabel(view.stalled)) { onSetStalled(view.deal.id, !view.stalled) }
                DealsPlainButton("We passed") { askPassed = true }
            }
            if (askPassed) {
                DealsBody("Mark ${view.deal.name} as passed? It leaves the pipeline.")
                Box(Modifier.padding(top = DealsLook.actsGap)) {
                    DealsActsTight {
                        DealsFillButton("We passed") { askPassed = false; onConfirmPassed(view.deal.id) }
                        DealsPlainButton("Cancel") { askPassed = false }
                    }
                }
            }
        }
    }
}
