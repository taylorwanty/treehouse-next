package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. News and the story sheet as the Dec 24 prototype draws
// them (design/screens/22, 23 and 05), over NewsRules.kt, with colours, text
// and gaps from TreehouseTokens and the building blocks in ActContent.kt.
// Every tap is handed back: this file opens no link and saves nothing.

@Composable
internal fun NewsContent(
    mode: V83ShellMode,
    day: String,
    response: NewsListResponse?,
    lastChecked: String?,
    onFilter: (String) -> Unit,
    onStory: (String) -> Unit,
    onRoutine: () -> Unit,
    onPastBriefings: () -> Unit,
) {
    val view = response?.let { newsListView(it, mode) }
    if (view == null) {
        Column(Modifier.fillMaxWidth()) {
            AncHead(day, NEWS_TITLE)
            AncDim(NEWS_UNAVAILABLE)
        }
        return
    }
    Column(Modifier.fillMaxWidth()) {
        AncHead(day, NEWS_TITLE)
        Row(
            modifier = Modifier
                .padding(bottom = TreehouseTokens.Space.s12)
                .horizontalScroll(rememberScrollState())
                .padding(vertical = TreehouseTokens.Space.s2),
            horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s8),
        ) {
            for (filter in view.filters) NewsChip(filter, filter == view.show) { onFilter(filter) }
        }
        if (view.grouped) {
            AncLabel(NEWS_YOURS, work = true, modifier = Modifier.padding(top = TreehouseTokens.Space.s6, bottom = TreehouseTokens.Space.s8))
            for (story in view.yours) NewsStoryCard(story) { onStory(story.id) }
            AncLabel(NEWS_COLLEAGUES, work = true, modifier = Modifier.padding(top = TreehouseTokens.Space.s14, bottom = TreehouseTokens.Space.s8))
            for (story in view.colleagues) NewsStoryCard(story) { onStory(story.id) }
            view.routineButton?.let { AncButton(it, AncButtonKind.LINE, onClick = onRoutine) }
            AncDim(newsCheckedLine(lastChecked), Modifier.padding(top = TreehouseTokens.Space.s12))
        } else {
            for (story in view.stories) NewsStoryCard(story) { onStory(story.id) }
            view.empty?.let { AncDim(it) }
        }
        if (view.pastBriefings) AncCard(onClick = onPastBriefings) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
                Column(Modifier.weight(1f)) {
                    Text(NEWS_PAST_BRIEFINGS, style = TreehouseTokens.Type.strong, color = TreehouseTokens.Colors.ink)
                    AncDim(NEWS_PAST_BRIEFINGS_LINE)
                }
                AncChevron()
            }
        }
    }
}

/** A filter chip: 44 high, 22 corners, sage when chosen. */
@Composable
private fun NewsChip(label: String, on: Boolean, onClick: () -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.chip)
    Box(
        modifier = Modifier
            .heightIn(min = TreehouseTokens.Sizes.touch)
            .clip(shape)
            .background(if (on) TreehouseTokens.Colors.sage else Color.Transparent)
            .border(TreehouseTokens.Sizes.border, if (on) TreehouseTokens.Colors.sage else TreehouseTokens.Colors.line, shape)
            .clickable(onClick = onClick)
            .padding(horizontal = TreehouseTokens.Space.s15),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, style = TreehouseTokens.Type.button, color = if (on) TreehouseTokens.Colors.page else TreehouseTokens.Colors.dim)
    }
}

/** One story: its label in the side's colour, Saved in gold, New or Read, the title, then the summary. */
@Composable
private fun NewsStoryCard(story: NewsStoryView, onClick: () -> Unit) {
    AncCard(onClick = onClick) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
            AncLabel(story.label, work = story.work, modifier = Modifier.weight(1f))
            if (story.saved) Text(NEWS_SAVED, style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.gold)
            AncDim(story.state)
        }
        AncTitle(story.title, Modifier.padding(vertical = TreehouseTokens.Space.s4))
        if (story.summary.isNotBlank()) AncDim(story.summary)
    }
}

/** The body of the story sheet. The caller puts it in the app's bottom sheet. */
@Composable
internal fun NewsStorySheetContent(
    story: NewsStoryView,
    detail: NewsStoryDetail,
    onCompany: () -> Unit,
    onNote: () -> Unit,
    onSave: () -> Unit,
    onAsk: (String) -> Unit,
    onClose: () -> Unit,
) {
    Column(Modifier.fillMaxWidth()) {
        AncLabel(newsSourceLine(detail.source, detail.day), work = story.work)
        Text(
            story.title,
            style = TreehouseTokens.Type.sheetTitle,
            color = TreehouseTokens.Colors.ink,
            modifier = Modifier.padding(top = TreehouseTokens.Space.s4, bottom = TreehouseTokens.Space.s10),
        )
        Text(detail.body, style = TreehouseTokens.Type.body, color = TreehouseTokens.Colors.ink)
        newsWhyLine(detail.why)?.let { AncDim(it, Modifier.padding(top = TreehouseTokens.Space.s12)) }
        if (story.work && detail.company.isNotBlank()) {
            val shape = RoundedCornerShape(TreehouseTokens.Radius.field)
            Row(
                modifier = Modifier
                    .padding(top = TreehouseTokens.Space.s14)
                    .fillMaxWidth()
                    .clip(shape)
                    .border(TreehouseTokens.Sizes.border, TreehouseTokens.Colors.line, shape)
                    .clickable(onClick = onCompany)
                    .heightIn(min = TreehouseTokens.Sizes.row)
                    .padding(horizontal = TreehouseTokens.Space.s12, vertical = TreehouseTokens.Space.s11),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12),
            ) {
                Column(Modifier.weight(1f)) {
                    Text(detail.company, style = TreehouseTokens.Type.button, color = TreehouseTokens.Colors.ink)
                    AncDim(newsCompanyLine(detail.manager))
                }
                AncChevron()
            }
            newsNoteLabel(detail.manager, detail.contact)?.let {
                AncButton(it, AncButtonKind.FILL, onClick = onNote, modifier = Modifier.padding(top = TreehouseTokens.Space.s12).fillMaxWidth())
            }
        }
        Row(Modifier.padding(top = TreehouseTokens.Space.s12), horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s10)) {
            NewsSheetChoice(newsSaveLabel(story.saved), Modifier.weight(1f), onSave)
            NewsSheetChoice(NEWS_ASK, Modifier.weight(1f)) { onAsk(newsAskStart(story.title)) }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            AncButton("Close", AncButtonKind.PLAIN, onClick = onClose)
        }
    }
}

/** One of the two side-by-side choices at the foot of a sheet: card colour, 58 high. */
@Composable
private fun NewsSheetChoice(label: String, modifier: Modifier, onClick: () -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.button)
    Box(
        modifier = modifier
            .heightIn(min = TreehouseTokens.Sizes.sheetChoice)
            .clip(shape)
            .background(TreehouseTokens.Colors.card)
            .clickable(onClick = onClick)
            .padding(horizontal = TreehouseTokens.Space.s14),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, style = TreehouseTokens.Type.button, color = TreehouseTokens.Colors.green)
    }
}

// ---- Previews: the prototype's made-up stories ----

private fun newsPreviewRow(id: String, side: String, kind: String, title: String, summary: String, whose: String? = null, read: Boolean = false) =
    NewsRow(id, side, kind, title, "2026-12-24T06:10", whose, false, read, false, if (read) "Read" else "New", summary)

private val NewsPreviewKestrel = newsPreviewRow(
    "n7", "work", "Portfolio", "Kestrel Optics wins a \$12M Air Force contract",
    "The three-year award covers sensors for cargo aircraft. Deliveries start next summer.", "yours",
)
private val NewsPreviewNimbus = newsPreviewRow(
    "n8", "work", "Portfolio", "Nimbus Farms’ finance chief is leaving",
    "The company says a search is under way. No reason was given.", "yours",
)
private val NewsPreviewMarlow = newsPreviewRow(
    "n9", "work", "Portfolio", "Marlow Systems cuts a fifth of its staff",
    "The Boston company says it is narrowing to two product lines after a slow year.", "Dana Whitfield", read = true,
)
private val NewsPreviewFilters = listOf("All", "Portfolio", "Funding", "The Economist", "Fundstrat", "Defense", "Saved")

@Composable
private fun NewsPreviewPage(response: NewsListResponse) {
    Column(Modifier.background(TreehouseTokens.Colors.page).padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s8)) {
        NewsContent(V83ShellMode.ALL, "Thursday, December 24", response, "6:10 AM", {}, {}, {}, {})
    }
}

@Preview(name = "News, all", widthDp = 412)
@Composable
private fun NewsAllPreview() = NewsPreviewPage(
    NewsListResponse(
        "all", "All", NewsPreviewFilters,
        listOf(
            newsPreviewRow("n1", "work", "Funding", "Harbor Robotics raises \$18M Series A for port inspection",
                "The El Segundo company sells robots that check cranes and hulls. The round will double its field team."),
            newsPreviewRow("n2", "personal", "The Economist", "Trade talks resume after a two-month pause",
                "Negotiators agreed on an agenda but not on tariffs. A first text is expected next month."),
            NewsPreviewKestrel, NewsPreviewNimbus, NewsPreviewMarlow,
        ),
        null, 1, false, true,
    ),
)

@Preview(name = "News, portfolio", widthDp = 412)
@Composable
private fun NewsPortfolioPreview() = NewsPreviewPage(
    NewsListResponse("all", "Portfolio", NewsPreviewFilters, listOf(NewsPreviewKestrel, NewsPreviewNimbus, NewsPreviewMarlow), null, 1, true, false),
)

@Preview(name = "News, nothing saved", widthDp = 412)
@Composable
private fun NewsSavedPreview() = NewsPreviewPage(
    NewsListResponse("all", "Saved", NewsPreviewFilters, emptyList(), "Nothing saved yet. Open a story and tap Save.", 0, false, false),
)

@Preview(name = "Story on a colleague company", widthDp = 412)
@Composable
private fun NewsStorySheetPreview() {
    Column(Modifier.background(TreehouseTokens.Colors.sheet).padding(TreehouseTokens.Space.s18)) {
        NewsStorySheetContent(
            story = NewsStoryView("n9", true, "Portfolio · Dana’s company", "Read", false, "Marlow Systems cuts a fifth of its staff", "", false),
            detail = NewsStoryDetail(
                "Google News alert", "Today",
                "The Boston company says it is narrowing to two product lines after a slow year.",
                "Not yours. Dana Whitfield manages it and may not have seen this yet.",
                "Marlow Systems", "Dana Whitfield",
            ),
            onCompany = {}, onNote = {}, onSave = {}, onAsk = {}, onClose = {},
        )
    }
}
