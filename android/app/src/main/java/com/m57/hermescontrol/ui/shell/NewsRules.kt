package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. News (Dec 24 prototype, design/screens/22, 23 and 05):
// the filter chips, the list, the Portfolio filter's two groups and the story
// sheet. It reads the reply of news_list() in news_feed.py and shows it as
// given: the server decides the filters, the order and what is left out.
// One side at a time: a reply holding a story from a side the switch is not
// showing is refused whole. Opening and saving are handed back to the caller.

internal const val NEWS_TITLE = "News"
internal const val NEWS_ALL = "All"
internal const val NEWS_PORTFOLIO = "Portfolio"
internal const val NEWS_SAVED = "Saved"
internal const val NEWS_YOURS = "Your companies"
internal const val NEWS_COLLEAGUES = "Big changes at colleagues’ companies"
internal const val NEWS_PAST_BRIEFINGS = "Past Briefings"
internal const val NEWS_PAST_BRIEFINGS_LINE = "Every morning, newest first"
internal const val NEWS_ASK = "Ask about this"
internal const val NEWS_UNAVAILABLE = "News is unavailable right now."

@Serializable
data class NewsRow(
    val id: String,
    val side: String,
    val kind: String,
    val title: String,
    val at: String = "",
    val whose: String? = null,
    val headline: Boolean = false,
    val read: Boolean = false,
    val saved: Boolean = false,
    val state: String = "New",
    val summary: String = "",
)

@Serializable
data class NewsListResponse(
    val scope: String,
    val show: String,
    val filters: List<String>,
    val rows: List<NewsRow> = emptyList(),
    val empty: String? = null,
    val routineHidden: Int = 0,
    val grouped: Boolean = false,
    val pastBriefings: Boolean = false,
)

internal data class NewsStoryView(
    val id: String,
    val work: Boolean,
    val label: String,
    val state: String,
    val saved: Boolean,
    val title: String,
    val summary: String,
    val yours: Boolean,
)

internal data class NewsListView(
    val filters: List<String>,
    val show: String,
    val grouped: Boolean,
    val stories: List<NewsStoryView>,
    val yours: List<NewsStoryView>,
    val colleagues: List<NewsStoryView>,
    val empty: String?,
    val routineButton: String?,
    val pastBriefings: Boolean,
)

internal fun newsScopeWire(mode: V83ShellMode): String = when (mode) {
    V83ShellMode.ALL -> "all"
    V83ShellMode.WORK -> "work"
    V83ShellMode.PERSONAL -> "personal"
}

/** "Funding", "Portfolio · yours" or "Portfolio · Dana’s company". */
internal fun newsStoryLabel(kind: String, whose: String?): String {
    val owner = whose?.trim().orEmpty()
    return when {
        owner.isEmpty() -> kind
        owner == "yours" -> "$kind · yours"
        else -> "$kind · ${owner.substringBefore(' ')}’s company"
    }
}

/** "Show routine news on colleagues’ companies, 1", or null when none was left out. */
internal fun newsRoutineButton(hidden: Int): String? =
    if (hidden > 0) "Show routine news on colleagues’ companies, $hidden" else null

/**
 * The News list, or null when the reply does not add up: it answers another
 * switch, the chips do not start with All and end with Saved, the chip shown
 * as chosen is not one of them, a story is from a side the switch is not
 * showing, or a story's New or Read disagrees with its read mark.
 */
internal fun newsListView(response: NewsListResponse, mode: V83ShellMode): NewsListView? {
    if (response.scope != newsScopeWire(mode)) return null
    val filters = response.filters
    if (filters.size < 2 || filters.first() != NEWS_ALL || filters.last() != NEWS_SAVED) return null
    if (filters.toSet().size != filters.size || response.show !in filters || response.routineHidden < 0) return null
    val rows = response.rows
    if (rows.size > 500 || rows.map { it.id }.toSet().size != rows.size) return null
    for (row in rows) {
        if (row.id.isBlank() || row.title.isBlank() || row.kind.isBlank()) return null
        if (row.side != "work" && row.side != "personal") return null
        if (mode != V83ShellMode.ALL && row.side != newsScopeWire(mode)) return null
        if (row.state != (if (row.read) "Read" else "New")) return null
        if (row.whose != null && row.side != "work") return null
    }
    val grouped = response.grouped && response.show == NEWS_PORTFOLIO
    if (grouped && rows.any { it.whose.isNullOrBlank() }) return null
    val stories = rows.map {
        NewsStoryView(it.id, it.side == "work", newsStoryLabel(it.kind, it.whose), it.state, it.saved, it.title, it.summary, it.whose == "yours")
    }
    return NewsListView(
        filters = filters,
        show = response.show,
        grouped = grouped,
        stories = if (grouped) emptyList() else stories,
        yours = if (grouped) stories.filter { it.yours } else emptyList(),
        colleagues = if (grouped) stories.filter { !it.yours } else emptyList(),
        empty = if (rows.isEmpty()) response.empty else null,
        routineButton = if (grouped) newsRoutineButton(response.routineHidden) else null,
        pastBriefings = response.pastBriefings && !grouped,
    )
}

/** "From the Google News alerts Punch receives by email. Last checked 6:10 AM." */
internal fun newsCheckedLine(lastChecked: String?): String {
    val base = "From the Google News alerts Punch receives by email."
    return if (lastChecked.isNullOrBlank()) base else "$base Last checked ${lastChecked.trim()}."
}

/** What the story sheet needs beyond the row. The caller fills it; News itself never fetches a story. */
internal data class NewsStoryDetail(
    val source: String,
    val day: String,
    val body: String,
    val why: String = "",
    val company: String = "",
    val manager: String? = null,
    val contact: String? = null,
)

/** "Google News alert · Today". */
internal fun newsSourceLine(source: String, day: String): String =
    listOf(source.trim(), day.trim()).filter { it.isNotEmpty() }.joinToString(" · ")

internal fun newsWhyLine(why: String): String? = if (why.isBlank()) null else "Why it matters: ${why.trim()}"

/** "Managed by Dana Whitfield" under a colleague's company, "Your client" under his own. */
internal fun newsCompanyLine(manager: String?): String = if (manager.isNullOrBlank()) "Your client" else "Managed by ${manager.trim()}"

/** "Give Dana a heads-up" for a colleague's company, "Draft a note to Nina" for his own; null with no one to name. */
internal fun newsNoteLabel(manager: String?, contact: String?): String? = when {
    !manager.isNullOrBlank() -> "Give ${manager.trim().substringBefore(' ')} a heads-up"
    !contact.isNullOrBlank() -> "Draft a note to ${contact.trim().substringBefore(' ')}"
    else -> null
}

internal fun newsSaveLabel(saved: Boolean): String = if (saved) "Remove from saved" else "Save"

/** What "Ask about this" puts in the chat box, for him to finish. */
internal fun newsAskStart(title: String): String = "About “${title.trim()}”: "
