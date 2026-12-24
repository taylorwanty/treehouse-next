package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle

// Draft, not compiled. A portfolio company's page, matched on Dec 24 to
// design/screens/09-client-with-two-open-items.png (Taylor's own client) and
// 27-colleague-company.png (a colleague's company). Work side only.
// It takes plain values Punch's reader has filled in (client_items.py and
// client_cadence.py for the open items and the dates) and reads nothing itself.
// "Record a call" opens the existing post-meeting recap. Nothing is sent.

internal data class ClientOpenItem(val dealId: String, val dealName: String, val stage: DealStage, val nextStep: String)

internal data class ClientPage(
    val id: String,
    val name: String,
    /** "Client since 2025" */
    val about: String,
    val yourMove: Boolean,
    val headline: String,
    val since: String,
    val openItems: List<ClientOpenItem>,
    /** "Nina Cole, CFO" */
    val contact: String,
    val lastCall: String,
    val nextCall: String,
    val investorNote: String,
    val investor: DealLink?,
    val news: List<StoryLink>,
    val touched: List<String>,
)

/** A company a colleague manages. Taylor sees who covers it, big news and the investor: no moves, no notes. */
internal data class ColleagueCompanyPage(
    val id: String,
    val name: String,
    val about: String,
    val managerId: String,
    val manager: String,
    val office: String,
    val news: List<StoryLink>,
    val investor: DealLink?,
)

@Composable
private fun BoldLead(lead: String, rest: String) {
    Box(Modifier.padding(top = DealsLook.paragraphAbove)) {
        Text(
            buildAnnotatedString {
                withStyle(SpanStyle(fontWeight = FontWeight.Medium)) { append("$lead:") }
                append(" $rest")
            },
            color = DealsLook.ink, fontSize = DealsLook.bodySize, lineHeight = DealsLook.bodyLine,
        )
    }
}

@Composable
private fun NewsCard(title: String, news: List<StoryLink>, onOpenStory: (String) -> Unit) {
    if (news.isEmpty()) return
    DealsCard(title) {
        for (story in news) DealsLinkRow(story.title, story.source, divider = true) { onOpenStory(story.id) }
    }
}

@Composable
internal fun ClientPageContent(
    page: ClientPage?,
    onBack: (() -> Unit)?,
    onTellPunch: (String) -> Unit,
    onRecordCall: (String) -> Unit,
    onOpenDeal: (String) -> Unit,
    onOpenInvestor: (String) -> Unit,
    onOpenStory: (String) -> Unit,
) {
    if (page == null || page.id.isBlank() || page.name.isBlank()) {
        DealsPage { DealsDim("This client is unavailable right now.") }
        return
    }
    DealsPage {
        DealsPageHead(page.about, page.name, onBack, DealsLook.titleBelowText)
        DealsCard(null) {
            DealsMoveLine(clientStatusLabel(page.yourMove), yours = page.yourMove)
            if (page.headline.isNotBlank()) DealsHeading(page.headline)
            if (page.since.isNotBlank()) DealsDim(page.since)
            Box(Modifier.padding(top = DealsLook.actsMargin)) {
                DealsActsTight {
                    DealsFillButton("Tell Punch what happened") { onTellPunch(page.id) }
                    DealsLineButton("Record a call") { onRecordCall(page.id) }
                }
            }
        }
        if (page.openItems.isNotEmpty()) DealsCard("Also open with this client") {
            for (item in page.openItems) {
                DealsLinkRow(openItemTitle(item.dealName), openItemLine(item.stage, item.nextStep), divider = true) { onOpenDeal(item.dealId) }
            }
        }
        DealsCard("Keeping in touch") {
            val calls = keepingInTouchLine(page.lastCall, page.nextCall)
            if (page.contact.isNotBlank() && calls.isNotEmpty()) BoldLead(page.contact.trim(), calls)
            if (page.investorNote.isNotBlank()) BoldLead("Investor", page.investorNote.trim())
            page.investor?.let { investor ->
                DealsLinkRow(investor.name, "See who you know there", divider = false) { onOpenInvestor(investor.id) }
            }
        }
        NewsCard("In the news", page.news, onOpenStory)
        if (page.touched.isNotEmpty()) DealsCard("What you’ve touched on") { for (line in page.touched) DealsParagraph(line) }
    }
}

@Composable
internal fun ColleagueCompanyContent(
    page: ColleagueCompanyPage?,
    onBack: (() -> Unit)?,
    onOpenColleague: (String) -> Unit,
    onOpenInvestor: (String) -> Unit,
    onOpenStory: (String) -> Unit,
) {
    if (page == null || page.id.isBlank() || page.name.isBlank() || page.managerId.isBlank() || page.manager.isBlank()) {
        DealsPage { DealsDim("This company is unavailable right now.") }
        return
    }
    DealsPage {
        DealsPageHead(page.about, page.name, onBack, DealsLook.titleBelowButtons)
        DealsCard(null) {
            DealsDim("Not your client")
            DealsHeading(managedByTitle(page.manager))
            DealsLinkRow(page.manager.trim(), coversLine(page.manager, page.office), divider = true) { onOpenColleague(page.managerId) }
        }
        NewsCard("In the news", page.news, onOpenStory)
        page.investor?.let { investor ->
            DealsCard("Investor") {
                DealsLinkRow(investor.name, "See who you know there", divider = true) { onOpenInvestor(investor.id) }
            }
        }
        DealsDim("From the firm’s portfolio list.")
    }
}
