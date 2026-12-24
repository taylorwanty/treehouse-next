package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate

// Draft, not compiled. "Best way in" on a funded company's page (Dec 24 prototype).
// Work side only. It reads the reply of rank_paths() in intro_paths.py.
// A path is Confirmed only when a relationship is on record; a shared investor
// alone is never more than Possible. Every row shows its source and date.

internal const val BEST_WAY_IN_CAP = 50

@Serializable
data class IntroPath(
    val kind: String,
    val confirmed: Boolean,
    val investor: String,
    val role: String,
    val person: String,
    val via: String? = null,
    val source: String,
    val asOf: String,
)

internal enum class IntroPathAction { DRAFT_MESSAGE, ASK_FOR_INTRO, ASK_IF_CONNECTED }

internal data class IntroPathRow(
    val confirmed: Boolean,
    val badge: String,
    val sentence: String,
    val sourceLine: String,
    val action: IntroPathAction,
    val actionLabel: String,
    val person: String,
)

internal const val NO_WAY_IN = "No known way in yet."

private val introKinds = mapOf("own_contact" to true, "colleague_knows" to true, "shared_investor" to false)

internal fun firstName(name: String): String = name.trim().substringBefore(' ')

/**
 * Rows for the "Best way in" card, in the server's order, or null when the
 * reply cannot be trusted: an unknown kind, a shared investor marked
 * confirmed (or a real relationship marked possible), a path with no source
 * or date, or a Possible path listed above a Confirmed one.
 * An empty list is a fine answer: the card then says there is no known way in.
 */
internal fun bestWayIn(paths: List<IntroPath>): List<IntroPathRow>? {
    if (paths.size > BEST_WAY_IN_CAP) return null
    var seenPossible = false
    val rows = mutableListOf<IntroPathRow>()
    for (path in paths) {
        val shouldBeConfirmed = introKinds[path.kind] ?: return null
        if (path.confirmed != shouldBeConfirmed) return null
        if (path.role !in setOf("lead", "participant")) return null
        if (path.investor.isBlank() || path.person.isBlank() || path.source.isBlank()) return null
        if (runCatching { LocalDate.parse(path.asOf).toString() == path.asOf }.getOrDefault(false).not()) return null
        if (path.kind == "shared_investor" && path.via.isNullOrBlank()) return null
        if (path.confirmed && seenPossible) return null
        if (!path.confirmed) seenPossible = true
        val investor = path.investor.trim()
        val person = path.person.trim()
        val did = if (path.role == "lead") "led the round" else "also invested"
        val first = firstName(person)
        rows += when (path.kind) {
            "own_contact" -> IntroPathRow(true, "Confirmed", "You know $person at $investor, which $did.",
                "${path.source.trim()} · ${path.asOf}", IntroPathAction.DRAFT_MESSAGE, "Draft a message", person)
            "colleague_knows" -> IntroPathRow(true, "Confirmed", "$person knows people at $investor.",
                "${path.source.trim()} · ${path.asOf}", IntroPathAction.ASK_FOR_INTRO, "Ask $first for an intro", person)
            else -> IntroPathRow(false, "Possible", "$investor also backs ${path.via!!.trim()}, which $person manages.",
                "${path.source.trim()} · ${path.asOf} · no relationship confirmed", IntroPathAction.ASK_IF_CONNECTED,
                "Ask $first if there’s a connection", person)
        }
    }
    return rows
}

/**
 * "Open Maya": the first of the two buttons the prototype shows on a path through
 * someone Taylor knows himself. Null on the other kinds, which have one button.
 * (Added in the match pass, Dec 24; not compiled.)
 */
internal fun openPersonLabel(row: IntroPathRow): String? =
    if (row.action == IntroPathAction.DRAFT_MESSAGE) "Open ${firstName(row.person)}" else null
