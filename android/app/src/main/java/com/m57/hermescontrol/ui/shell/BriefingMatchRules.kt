package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.time.format.DateTimeParseException
import java.util.Locale

// Draft, not compiled. The Morning Briefing sheet, the Briefing card on Home,
// and the heads-up note that a story at a colleague's company offers
// (design/screens/04 to 06). Work side only. It reads the reply of briefing()
// in briefing_sections.py and of portfolio_news.py for the heads-up; it orders
// and drops nothing itself, and refuses a reply it does not fully understand.

internal const val BRIEFING_MATCH_TITLE = "Morning Briefing"
internal const val BRIEFING_MATCH_HOME_FUNDED = 2
internal const val BRIEFING_MATCH_IN_PROSPECTS = "In Prospects"
internal const val BRIEFING_MATCH_ADD = "Add"
internal const val BRIEFING_MATCH_PORTFOLIO_ROW = "Portfolio news"

/** The three groups in page order, with the labels LABELS gives them in briefing_sections.py. */
internal enum class BriefingMatchGroup(val wire: String, val label: String) {
    FUNDED("funded", "Funded companies"),
    PORTFOLIO("portfolio", "Your portfolio"),
    OTHER("other", "Other stories"),
}

@Serializable
data class BriefingMatchRow(
    val id: String? = null,
    val companyId: String? = null,
    val name: String? = null,
    val line: String? = null,
    val title: String? = null,
    val source: String? = null,
)

@Serializable
data class BriefingMatchSection(val key: String, val label: String, val rows: List<BriefingMatchRow>)

@Serializable
data class BriefingMatchResponse(
    val day: String,
    val side: String,
    val agent: String,
    val ran: Boolean,
    val read: Boolean? = null,
    val sections: List<BriefingMatchSection> = emptyList(),
    val line: String? = null,
    val unreadLine: String? = null,
)

/** One line of the sheet. A funded company carries a chip or an Add button; a story carries neither and opens. */
internal data class BriefingMatchLine(val opens: String, val title: String, val sub: String?, val chip: String?, val add: Boolean)

internal data class BriefingMatchPart(val group: BriefingMatchGroup, val lines: List<BriefingMatchLine>)

internal data class BriefingMatchView(val dayLine: String, val title: String, val parts: List<BriefingMatchPart>)

/** "Thursday, December 24", or null for a day that is not written YYYY-MM-DD. */
internal fun briefingDayLine(day: String): String? = try {
    LocalDate.parse(day).format(DateTimeFormatter.ofPattern("EEEE, MMMM d", Locale.US))
} catch (error: DateTimeParseException) {
    null
}

private fun parts(reply: BriefingMatchResponse, day: String, inProspects: Set<String>): List<BriefingMatchPart>? {
    if (reply.side != "work" || reply.agent != "punch" || reply.day != day || !reply.ran) return null
    var last = -1
    val out = mutableListOf<BriefingMatchPart>()
    for (section in reply.sections) {
        val group = BriefingMatchGroup.entries.firstOrNull { it.wire == section.key } ?: return null
        if (group.ordinal <= last || section.label != group.label || section.rows.isEmpty()) return null
        last = group.ordinal
        val lines = mutableListOf<BriefingMatchLine>()
        for (row in section.rows) {
            lines += if (group == BriefingMatchGroup.FUNDED) {
                val company = row.companyId?.takeIf { it.isNotBlank() } ?: return null
                val name = row.name?.takeIf { it.isNotBlank() } ?: return null
                val known = company in inProspects
                BriefingMatchLine(company, name, row.line?.takeIf { it.isNotBlank() }, if (known) BRIEFING_MATCH_IN_PROSPECTS else null, !known)
            } else {
                val id = row.id?.takeIf { it.isNotBlank() } ?: return null
                val title = row.title?.takeIf { it.isNotBlank() } ?: return null
                BriefingMatchLine(id, title, row.source?.takeIf { it.isNotBlank() }, null, false)
            }
        }
        out += BriefingMatchPart(group, lines)
    }
    return out
}

/** The sheet. Null when no Briefing ran that day, when the reply is for another day or side, or when it is out of shape. */
internal fun briefingMatchView(reply: BriefingMatchResponse, day: String, inProspects: Set<String>): BriefingMatchView? {
    val dayLine = briefingDayLine(day) ?: return null
    val found = parts(reply, day, inProspects)?.takeIf { it.isNotEmpty() } ?: return null
    return BriefingMatchView(dayLine, BRIEFING_MATCH_TITLE, found)
}

internal data class BriefingMatchHomeCard(val line: String, val funded: List<BriefingMatchLine>, val portfolioLine: String?)

/**
 * The Briefing card on Home: the reply's own line ("2 funded, 3 on your portfolio", or "Read"), the first two funded
 * companies, and the Portfolio news row when the caller has a line for it. Null when there is nothing to show.
 */
internal fun briefingHomeCard(reply: BriefingMatchResponse, day: String, inProspects: Set<String>, portfolioLine: String?): BriefingMatchHomeCard? {
    val found = parts(reply, day, inProspects)?.takeIf { it.isNotEmpty() } ?: return null
    val line = reply.line?.takeIf { it.isNotBlank() } ?: return null
    val funded = found.firstOrNull { it.group == BriefingMatchGroup.FUNDED }?.lines.orEmpty().take(BRIEFING_MATCH_HOME_FUNDED)
    return BriefingMatchHomeCard(line, funded, portfolioLine?.takeIf { it.isNotBlank() })
}

private fun firstName(name: String): String? = name.trim().split(" ").firstOrNull { it.isNotBlank() }

/** The filled button on a portfolio story: a heads-up for the colleague who manages it, or a note to his own client. */
internal fun storyNoteButton(manager: String?, contact: String?): String? {
    if (!manager.isNullOrBlank()) return firstName(manager)?.let { "Give $it a heads-up" }
    if (!contact.isNullOrBlank()) return firstName(contact)?.let { "Draft a note to $it" }
    return null
}

internal data class HeadsUpNote(val title: String, val text: String, val footer: String)

/**
 * The note sheet for a big change at a colleague's company, worded as the prototype words it. It is a draft he copies:
 * nothing leaves the phone from this sheet. Null without a manager, a headline and a source.
 */
internal fun headsUpNote(manager: String, headline: String, source: String): HeadsUpNote? {
    val name = firstName(manager) ?: return null
    if (headline.isBlank() || source.isBlank()) return null
    return HeadsUpNote(
        "Note to ${manager.trim()}",
        "Hi $name, in case you haven’t seen it: “${headline.trim()}” (${source.trim()}, today). Happy to help if useful.",
        "Nothing goes to $name from here. You send it yourself.",
    )
}
