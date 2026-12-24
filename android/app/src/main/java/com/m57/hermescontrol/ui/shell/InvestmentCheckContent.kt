package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. Investment check, matched on Dec 24 to
// design/screens/36-investment-check.png. Personal side only: Caesar's page.
// It takes plain values Caesar's reader has filled in from investment_plan.py
// and reads nothing itself. No comparison is drawn until Taylor has his own plan.
// "Review later" puts a line in Act for him; nothing here trades, and no button
// is worded as one.

internal data class PlanAnswer(val question: String, val answer: String)

internal data class MixRow(val name: String, val have: Int, val plan: Int)

internal data class ListedStock(val name: String, val detail: String, val inAct: Boolean)

internal data class InvestmentCheckPage(
    val updated: String,
    /** The gold line under the title while the holdings are made up. Empty once they are real. */
    val sampleNote: String,
    val hasPlan: Boolean,
    val answers: List<PlanAnswer>,
    val mix: List<MixRow>,
    /** "Your company stock is left out." */
    val mixNote: String,
    val standsOut: String,
    val standsOutInAct: Boolean,
    val newOnList: List<ListedStock>,
    val newOnListNote: String,
    val offList: List<ListedStock>,
)

/** A share drawn as a purple bar, with a pale upright line where the plan puts it. */
@Composable
private fun MixBar(have: Int, plan: Int) {
    BoxWithConstraints(
        Modifier.fillMaxWidth().padding(top = TreehouseTokens.Space.s6, bottom = TreehouseTokens.Space.s2).height(TreehouseTokens.Sizes.meterHeight),
    ) {
        val shape = RoundedCornerShape(TreehouseTokens.Radius.meter)
        Box(Modifier.fillMaxWidth().height(TreehouseTokens.Sizes.meterHeight).clip(shape).background(TreehouseTokens.Colors.well))
        Box(Modifier.fillMaxWidth(have.coerceIn(0, 100) / 100f).height(TreehouseTokens.Sizes.meterHeight).clip(shape).background(TreehouseTokens.Colors.personal))
        // The marker is 18 tall on a bar 10 tall, so it stands 4 above and 4 below.
        Box(
            Modifier.offset(x = maxWidth * (plan.coerceIn(0, 100) / 100f), y = -TreehouseTokens.Space.s4)
                .width(TreehouseTokens.Sizes.markerWidth).height(TreehouseTokens.Sizes.iconCheck)
                .clip(RoundedCornerShape(TreehouseTokens.Radius.marker)).background(TreehouseTokens.Colors.ink),
        )
    }
}

@Composable
private fun StockRows(stocks: List<ListedStock>, onOpen: (String) -> Unit) {
    stocks.forEachIndexed { index, stock ->
        DealsRow(divider = index > 0, onClick = { onOpen(stock.name) }) {
            Column(Modifier.weight(1f)) {
                DealsBody(stock.name, strong = true)
                if (stock.detail.isNotBlank()) DealsDim(stock.detail)
            }
            if (stock.inAct) DealsTag("In Act") else DealsChevron()
        }
    }
}

@Composable
internal fun InvestmentCheckContent(
    page: InvestmentCheckPage?,
    onBack: (() -> Unit)?,
    onAnswerQuestions: () -> Unit,
    onReviewLater: () -> Unit,
    onAskCaesar: () -> Unit,
    onOpenStock: (String) -> Unit,
) {
    if (page == null) {
        DealsPage { DealsDim("The investment check is unavailable right now.") }
        return
    }
    DealsPage {
        PersonalPageHead(if (page.updated.isBlank()) "Investment check" else "Investment check · ${page.updated}", "Investment check", onBack)
        if (page.sampleNote.isNotBlank()) Box(Modifier.padding(bottom = TreehouseTokens.Space.s12)) { DealsWarn(page.sampleNote) }
        DealsCard(planCardTitle(page.hasPlan)) {
            if (page.hasPlan) {
                for (answer in page.answers) {
                    Column(Modifier.padding(top = TreehouseTokens.Space.s6)) {
                        DealsDim(answer.question)
                        DealsBody(answer.answer)
                    }
                }
                Box(Modifier.padding(top = TreehouseTokens.Space.s10)) {
                    DealsDim("Next, once accounts are connected, Caesar shows two or three mixes and what each gives up. You choose.")
                }
            } else {
                DealsDim("Caesar has six questions about what you want. Speak or type your answers.")
            }
            Box(Modifier.padding(top = TreehouseTokens.Space.s10)) {
                if (page.hasPlan) DealsLineButton(planButtonLabel(true), onAnswerQuestions) else DealsFillButton(planButtonLabel(false), onAnswerQuestions)
            }
        }
        if (page.hasPlan && page.mix.isNotEmpty()) {
            DealsCard("Everything you own, against a sample plan") {
                DealsDim("The white line is a made-up target.")
                for (row in page.mix) {
                    Column(Modifier.padding(top = TreehouseTokens.Space.s12)) {
                        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                            Box(Modifier.weight(1f)) { DealsBody(row.name) }
                            DealsMoveLine(mixLine(row.have, row.plan), yours = mixStandsOut(row.have, row.plan))
                        }
                        MixBar(row.have, row.plan)
                    }
                }
                if (page.mixNote.isNotBlank()) Box(Modifier.padding(top = TreehouseTokens.Space.s12)) { DealsDim(page.mixNote) }
            }
            if (page.standsOut.isNotBlank()) DealsCard("What stands out") {
                DealsParagraph(page.standsOut)
                Box(Modifier.padding(top = TreehouseTokens.Space.s12)) {
                    DealsActsTight {
                        DealsLineButton(reviewLaterLabel(page.standsOutInAct), onReviewLater)
                        DealsPlainButton("Ask Caesar", onAskCaesar)
                    }
                }
            }
        } else {
            // The prototype sets this line 4px in from each side, with 14px beneath it.
            Box(Modifier.padding(start = TreehouseTokens.Space.s4, end = TreehouseTokens.Space.s4, bottom = TreehouseTokens.Space.s14)) {
                DealsDim("No comparison is shown until you have your own plan.")
            }
        }
        if (page.newOnList.isNotEmpty()) DealsCard("New on Fundstrat’s list this month") {
            if (page.newOnListNote.isNotBlank()) DealsDim(page.newOnListNote)
            StockRows(page.newOnList, onOpenStock)
        }
        if (page.offList.isNotEmpty()) DealsCard("You own these, no longer on the list") {
            DealsDim("Leaving a list isn’t a reason to sell by itself.")
            StockRows(page.offList, onOpenStock)
        }
    }
}
