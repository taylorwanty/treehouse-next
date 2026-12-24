package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextAlign
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. Money, with points and perks, matched on Dec 24 to
// design/screens/37-money-points-and-perks.png. Personal side only: Caesar's page.
// Money is a later idea and nothing is connected: storage, each connection and
// the program that adds accounts up all still wait on Taylor (money_overview.py).
// This file is the look only. It takes plain values and reads nothing itself.
// "I used it" hands the tap back for the caller to save. Nothing is bought,
// moved or traded from here, and no account number is ever shown.

internal data class PerkCredit(
    val id: String,
    /** "$150 event ticket credit" */
    val name: String,
    /** "Travel card · Jul to Dec" */
    val card: String,
    /** "Unused · ends Dec 31" */
    val state: String,
    val endsSoon: Boolean,
    val markedUsed: Boolean,
)

internal data class PointsBalance(
    val id: String,
    /** "Card points" */
    val name: String,
    /** "Travel card" */
    val program: String,
    /** "84,200" */
    val balance: String,
    /** A value in Taylor's own rate, when he has given one. Null otherwise: no value is shown. */
    val worth: String?,
)

internal data class PointsPerks(val endingSoon: Int, val credits: List<PerkCredit>, val balances: List<PointsBalance>)

internal data class MoneyAccount(val name: String, val amount: Long)

internal data class MoneyShare(val name: String, val part: Long, val of: Long, val shown: String)

internal data class MoneyPage(
    val updated: String,
    val perks: PointsPerks?,
    /** Null when a part is missing: no total is shown rather than a wrong one. */
    val total: Long?,
    val accounts: List<MoneyAccount>,
    val investmentsTotal: Long?,
    val investments: List<MoneyShare>,
    val spending: List<MoneyShare>,
    /** "Caesar: for the February trip, set aside $150 a week." Empty leaves it out. */
    val spendingNote: String,
)

/** The prototype's bar row: a name 104 wide, a bar, and a figure 62 wide at the right. */
@Composable
internal fun PersonalBarRow(name: String, share: Float, shown: String) {
    Row(
        Modifier.fillMaxWidth().padding(vertical = TreehouseTokens.Space.s7),
        horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s10),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(name, style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.ink, modifier = Modifier.width(TreehouseTokens.Sizes.ringMax))
        Box(
            Modifier.weight(1f).height(TreehouseTokens.Sizes.barHeight).clip(RoundedCornerShape(TreehouseTokens.Radius.bar))
                .background(TreehouseTokens.Colors.well),
        ) {
            Box(Modifier.fillMaxWidth(share.coerceIn(0f, 1f)).height(TreehouseTokens.Sizes.barHeight).background(TreehouseTokens.Colors.green))
        }
        // 62 wide in the prototype. The tokens hold 62 once, under the name of the Pipeline cell's height.
        Text(shown, style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.dim, textAlign = TextAlign.End,
            modifier = Modifier.width(TreehouseTokens.Sizes.stageCell))
    }
}

@Composable
internal fun PointsPerksCard(perks: PointsPerks, onUsed: (String) -> Unit, onSeeTripExample: () -> Unit) {
    DealsCard(null) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f)) { DealsHeading("Points and perks") }
            DealsWarn(endSoonLabel(perks.endingSoon))
        }
        if (perks.credits.isNotEmpty()) {
            Box(Modifier.padding(top = TreehouseTokens.Space.s10)) { PerksLabel("Use before they’re gone") }
            perks.credits.forEachIndexed { index, credit ->
                DealsRow(divider = index > 0, onClick = null) {
                    Column(Modifier.weight(1f)) {
                        DealsBody(credit.name, strong = true)
                        if (credit.card.isNotBlank()) DealsDim(credit.card)
                        if (credit.markedUsed) DealsDim("Marked as used") else DealsMoveLine(credit.state, yours = credit.endsSoon)
                    }
                    if (!credit.markedUsed) DealsLineButton("I used it") { onUsed(credit.id) }
                }
            }
        }
        if (perks.balances.isNotEmpty()) {
            Box(Modifier.padding(top = TreehouseTokens.Space.s14)) { PerksLabel("Balances") }
            perks.balances.forEachIndexed { index, balance ->
                DealsRow(divider = index > 0, onClick = null) {
                    Column(Modifier.weight(1f)) {
                        DealsBody(balance.name, strong = true)
                        DealsDim(balanceLine(balance.program, balance.worth))
                    }
                    DealsBody(balance.balance, strong = true)
                }
            }
        }
        Box(Modifier.padding(top = TreehouseTokens.Space.s8)) {
            DealsDim("From what you tell Caesar or a screenshot, with the date. Card benefits are checked on the card’s own site.")
        }
        Box(Modifier.padding(top = TreehouseTokens.Space.s10)) {
            DealsLineButton("See how Caesar would use these on a trip", onSeeTripExample)
        }
    }
}

/** The sage label inside a card: 14px, medium. */
@Composable
private fun PerksLabel(text: String) {
    Text(text, style = TreehouseTokens.Type.label, color = TreehouseTokens.Colors.sage)
}

@Composable
internal fun MoneyContent(
    page: MoneyPage?,
    onBack: (() -> Unit)?,
    onUsed: (String) -> Unit,
    onSeeTripExample: () -> Unit,
) {
    if (page == null) {
        DealsPage { DealsDim("Money is unavailable right now.") }
        return
    }
    DealsPage {
        PersonalPageHead(if (page.updated.isBlank()) "Money" else "Money · ${page.updated}", "Money", onBack)
        // The prototype pulls this gold line 6px up under the title and leaves 12px beneath it.
        Box(Modifier.padding(bottom = TreehouseTokens.Space.s12)) {
            DealsWarn("A later idea. Every connection would be read-only and need your OK.")
        }
        page.perks?.let { PointsPerksCard(it, onUsed, onSeeTripExample) }
        if (page.accounts.isNotEmpty()) DealsCard(null) {
            if (page.total != null) {
                DealsDim("Everything together")
                Text(dollars(page.total), style = TreehouseTokens.Type.bigNumber, color = TreehouseTokens.Colors.ink)
            }
            for (account in page.accounts) {
                Row(Modifier.fillMaxWidth().padding(vertical = TreehouseTokens.Space.s7), verticalAlignment = Alignment.CenterVertically) {
                    Text(account.name, style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.ink, modifier = Modifier.weight(1f))
                    Text(dollars(account.amount), style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.dim)
                }
            }
        }
        if (page.investments.isNotEmpty()) DealsCard(investmentsTitle(page.investmentsTotal)) {
            for (row in page.investments) PersonalBarRow(row.name, if (row.of > 0) row.part.toFloat() / row.of else 0f, row.shown)
        }
        DealsCard("How this would stay private") {
            Box(Modifier.padding(top = TreehouseTokens.Space.s4)) {
                DealsBody("Each account sits in its own locked space on your Mac. A program there adds things up.")
            }
            Box(Modifier.padding(top = TreehouseTokens.Space.s6)) {
                DealsDim("Caesar’s AI model gets only a short summary, such as “dining is up this month”, never account numbers or transactions. Company stock is shown but never gets a trade idea.")
            }
        }
        if (page.spending.isNotEmpty()) DealsCard("Spending this month") {
            for (row in page.spending) PersonalBarRow(row.name, if (row.of > 0) row.part.toFloat() / row.of else 0f, row.shown)
            if (page.spendingNote.isNotBlank()) Box(Modifier.padding(top = TreehouseTokens.Space.s8)) { DealsBody(page.spendingNote) }
        }
    }
}
