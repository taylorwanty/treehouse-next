package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

// Draft, not compiled. The investor page, matched on Dec 24 to
// design/screens/29-investor-page.png. Work side only. The facts come from
// investor_page.py through Punch's reader; this file reads nothing itself.
// "Ask Punch for a way in" opens a question to Punch. Nothing is sent to anyone else.

internal data class InvestorContact(val id: String, val name: String, val lastContact: String)

internal data class InvestorHolding(val id: String, val name: String, val manager: String?, val office: String?)

internal data class InvestorColleague(val id: String, val name: String, val office: String)

internal data class InvestorDeal(val companyId: String, val company: String, val round: String)

internal data class InvestorPage(
    val id: String,
    val name: String,
    val about: String,
    /** "Three hardware deals since October." */
    val lately: String,
    val contacts: List<InvestorContact>,
    val holdings: List<InvestorHolding>,
    val colleagues: List<InvestorColleague>,
    val deals: List<InvestorDeal>,
)

@Composable
internal fun InvestorPageContent(
    page: InvestorPage?,
    onBack: (() -> Unit)?,
    onOpenPerson: (String) -> Unit,
    onAskForWayIn: (String) -> Unit,
    onOpenCompany: (String) -> Unit,
    onOpenColleague: (String) -> Unit,
    onOpenFundedCompany: (String) -> Unit,
) {
    if (page == null || page.id.isBlank() || page.name.isBlank()) {
        DealsPage { DealsDim("This investor is unavailable right now.") }
        return
    }
    DealsPage {
        DealsPageHead("Investor", page.name, onBack, DealsLook.titleBelowText)
        if (page.about.isNotBlank()) DealsBody(page.about)
        // The prototype sets this line 4px under the description and 14px above the first card.
        if (page.lately.isNotBlank()) Box(Modifier.padding(top = 4.dp, bottom = 14.dp)) { DealsDim(page.lately) }
        DealsCard("Who you know there") {
            if (page.contacts.isEmpty()) {
                Box(Modifier.padding(top = 4.dp, bottom = 8.dp)) { DealsDim("No one yet.") }
                DealsLineButton("Ask Punch for a way in") { onAskForWayIn(page.id) }
            }
            for (contact in page.contacts) DealsLinkRow(contact.name, contact.lastContact, divider = true) { onOpenPerson(contact.id) }
        }
        if (page.holdings.isNotEmpty()) DealsCard("In our portfolio") {
            for (holding in page.holdings) {
                DealsLinkRow(holding.name, portfolioOwnerLine(holding.manager, holding.office), divider = true) { onOpenCompany(holding.id) }
            }
        }
        if (page.colleagues.isNotEmpty()) DealsCard("Colleagues who know them") {
            for (colleague in page.colleagues) DealsLinkRow(colleague.name, colleague.office, divider = true) { onOpenColleague(colleague.id) }
        }
        DealsCard("Recent deals") {
            for (deal in page.deals) DealsLinkRow(deal.company, deal.round, divider = true) { onOpenFundedCompany(deal.companyId) }
        }
    }
}
