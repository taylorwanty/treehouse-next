package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. The status menu, Routines, Usage, Connections and the
// offline banner as the Dec 24 prototype lays them out (design/screens/13, 17
// to 19 and 43). The three pages read the replies of routines(), usage() and
// connections() in status_pages.py and show the lines those write; nothing
// here works out a status. All of it is view only, except "Reconnect", which
// only opens a sheet telling Taylor to sign in himself on the Mac.

internal const val STATUS_MENU_TITLE = "Status"
internal const val ROUTINES_TITLE = "Routines"
internal const val ROUTINES_HELP = "What runs by itself, and whether it ran. View only."
internal const val USAGE_TITLE = "Usage"
internal const val USAGE_HELP = "How much of each plan is used."
internal const val CONNECTIONS_TITLE = "Connections"
internal const val RECONNECT_BUTTON = "Reconnect"
internal const val RECONNECT_BODY = "You’d sign in yourself on the Mac’s own browser. Your agents never see the password."
internal const val RECONNECT_DONE = "I’ve signed in"
internal const val SHEET_CLOSE = "Close"

internal val ROUTINE_STATUSES = setOf("ran", "ran_nothing_new", "ran_not_delivered", "missed", "due", "not_due_yet", "unknown")

/** One line of a status sheet: a name, the line under it, gold when it needs him. */
internal data class StatusLine(val id: String, val name: String, val line: String, val attention: Boolean, val bar: Int? = null, val reconnect: Boolean = false, val right: String? = null)

internal data class StatusSheetView(val title: String, val help: String?, val lines: List<StatusLine>, val summary: String?)

@Serializable
data class RoutineRow(val id: String, val name: String, val schedule: String, val status: String, val line: String, val attention: Boolean = false)

@Serializable
data class RoutinesResponse(val rows: List<RoutineRow>, val scheduled: Int, val missed: Int = 0, val notDelivered: Int = 0, val summary: String, val viewOnly: Boolean = false)

/** Routines: the name, its schedule under it, and what happened at the right. Null unless the reply says view only. */
internal fun routinesView(reply: RoutinesResponse): StatusSheetView? {
    if (!reply.viewOnly || reply.scheduled != reply.rows.size || reply.summary.isBlank()) return null
    if (reply.missed < 0 || reply.notDelivered < 0 || reply.rows.map { it.id }.toSet().size != reply.rows.size) return null
    val lines = reply.rows.map {
        if (it.name.isBlank() || it.line.isBlank() || it.status !in ROUTINE_STATUSES) return null
        StatusLine(it.id, it.name.trim(), it.schedule.trim(), it.attention, right = it.line.trim())
    }
    return StatusSheetView(ROUTINES_TITLE, ROUTINES_HELP, lines, reply.summary.trim())
}

@Serializable
data class UsageRow(val id: String, val name: String, val percent: Int? = null, val bar: Int? = null, val line: String, val reportedBy: String, val attention: Boolean = false)

@Serializable
data class UsageResponse(val rows: List<UsageRow>, val summary: String? = null)

/** Usage: a bar only where a number was read. A plan he reports himself has a line and no bar. */
internal fun usageView(reply: UsageResponse): StatusSheetView? {
    val lines = reply.rows.map {
        if (it.name.isBlank() || it.line.isBlank() || it.reportedBy !in setOf("agent", "you")) return null
        if ((it.percent == null) != (it.bar == null) || (it.bar != null && it.bar !in 0..100)) return null
        StatusLine(it.id, it.name.trim(), it.line.trim(), it.attention, bar = it.bar?.takeIf { bar -> bar > 0 })
    }
    if (lines.map { it.id }.toSet().size != lines.size) return null
    return StatusSheetView(USAGE_TITLE, USAGE_HELP, lines, reply.summary?.trim()?.ifEmpty { null })
}

@Serializable
data class ConnectionRow(val id: String, val name: String, val how: String, val state: String? = null, val line: String, val attention: Boolean = false, val reconnect: Boolean = false)

@Serializable
data class ConnectionsResponse(val rows: List<ConnectionRow>, val needsReconnecting: Int = 0, val notKnown: Int = 0, val summary: String)

/** Connections: the Reconnect button shows only where the reply says so, and only on a line that needs him. */
internal fun connectionsView(reply: ConnectionsResponse): StatusSheetView? {
    if (reply.summary.isBlank() || reply.needsReconnecting != reply.rows.count { it.reconnect }) return null
    val lines = reply.rows.map {
        if (it.name.isBlank() || it.line.isBlank() || it.how !in setOf("live", "web_signin", "copy", "file")) return null
        if (it.state != null && it.state !in setOf("working", "not_working", "not_set_up", "later")) return null
        if (it.reconnect && (!it.attention || it.how != "web_signin")) return null
        StatusLine(it.id, it.name.trim(), it.line.trim(), it.attention, reconnect = it.reconnect)
    }
    if (lines.map { it.id }.toSet().size != lines.size) return null
    return StatusSheetView(CONNECTIONS_TITLE, null, lines, reply.summary.trim())
}

/** The heading of the sheet "Reconnect" opens, or null for a connection with no name. */
internal fun reconnectTitle(name: String): String? = name.trim().ifEmpty { null }?.let { "Reconnect $it" }

/** The Mac's line in the status menu. checked is a clock time such as "9:41 AM", used when the check is not fresh. */
internal fun macStatusLine(online: Boolean, since: String?, minutesOld: Int?, checked: String?): String = when {
    !online -> since?.trim()?.ifEmpty { null }?.let { "Offline since $it" } ?: "Offline"
    minutesOld == 0 -> "Connected, checked just now"
    !checked.isNullOrBlank() -> "Connected, checked ${checked.trim()}" // guessed: the prototype only shows "just now"
    else -> "Connected"
}

internal fun agentsStatusLine(online: Boolean): String = if (online) "Online" else "Can’t be reached"

/** The four pages the status menu opens, top to bottom, each with the summary its own page gives. */
internal enum class StatusPage(val label: String) { PROJECTS("Projects"), ROUTINES("Routines"), USAGE("Usage"), CONNECTIONS("Connections") }

internal fun statusMenuRows(projects: String?, routines: String?, usage: String?, connections: String?): List<Pair<StatusPage, String?>> =
    listOf(StatusPage.PROJECTS to projects, StatusPage.ROUTINES to routines, StatusPage.USAGE to usage, StatusPage.CONNECTIONS to connections)
        .map { (page, line) -> page to line?.trim()?.ifEmpty { null } }

/** The banner under the top bar while the Mac cannot be reached. Null while it can. */
internal fun offlineBannerLine(online: Boolean, since: String?): String? {
    if (online) return null
    val lead = since?.trim()?.ifEmpty { null }?.let { "Mac offline since $it." } ?: "Mac offline."
    return "$lead Showing saved information. New messages will wait and send once."
}
