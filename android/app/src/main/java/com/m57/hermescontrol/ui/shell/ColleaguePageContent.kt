package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

// Draft, not compiled. Thin screen over ColleaguePageRules.kt, matched on Dec 24
// to design/screens/28-colleague-page.png. Work side only.
// "Draft a note" opens a draft for Taylor to read and send himself.

@Composable
internal fun ColleaguePageContent(
    response: ColleaguePageResponse?,
    colleagueId: String,
    onBack: (() -> Unit)?,
    onDraftNote: (String) -> Unit,
    onTellPunch: (String) -> Unit,
    onOpenCompany: (String) -> Unit,
    onOpenInvestor: (String) -> Unit,
) {
    val view = response?.let { colleaguePageView(it, colleagueId) }
    if (view == null) {
        DealsPage { DealsDim("This colleague’s page is unavailable right now.") }
        return
    }
    DealsPage {
        DealsPageHead(view.label, view.name, onBack, DealsLook.titleBelowButtons)
        DealsActs {
            DealsFillButton("Draft a note") { onDraftNote(view.id) }
            DealsLineButton("Tell Punch something") { onTellPunch(view.id) }
        }
        DealsCard(view.companiesTitle) {
            if (view.companies.isEmpty()) Box(Modifier.padding(top = 6.dp)) { DealsDim("None on the firm’s list.") }
            for (company in view.companies) {
                // The prototype's second line is the company's latest headline. The reply has no
                // headline, so the line says where the pairing came from and when.
                DealsLinkRow(company.name, "${company.source.trim()} · ${company.asOf}", divider = true) { onOpenCompany(company.id) }
            }
        }
        DealsCard(view.knowsTitle) {
            view.knowsEmpty?.let { Box(Modifier.padding(top = 6.dp)) { DealsDim(it) } }
            for (knows in view.knows) {
                DealsLinkRow(knows.investor, colleagueKnowsLine(knows), divider = true) { onOpenInvestor(knows.investorId) }
            }
            Box(Modifier.padding(top = 8.dp)) { DealsDim(view.addMore) }
        }
        DealsCard("Your notes") {
            view.notesEmpty?.let { DealsParagraph(it) }
            for (note in view.notes) DealsParagraph("${note.on}: ${note.text}")
        }
    }
}
