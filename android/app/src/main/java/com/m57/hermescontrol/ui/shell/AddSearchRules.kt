package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. The "+" sheet and the search sheet as the Dec 24
// prototype lays them out (design/screens/11 and 12). The "+" sheet shows the
// six choices Taylor decided on Dec 24, in his order, which is not what
// picture 11 shows: the choices and their labels are KINDS and LABELS in
// capture_route.py. Search reads the reply of one_list() in search_index.py.
// Nothing here orders, searches or routes; a reply it does not fully
// understand is refused.

internal const val ADD_SHEET_TITLE = "Add"
internal const val SEARCH_SHEET_TITLE = "Search"
internal const val SEARCH_SHEET_HINT = "Companies, people, stories"

/** The six choices in Taylor's order. owner is the wire name of the one agent a choice belongs to, or null for either. */
internal enum class AddChoice(val wire: String, val label: String, val help: String, val owner: String?) {
    TASK("task", "Task or reminder", "Something you need to do", null),
    NOTE("note", "Note", "What you learned, or a gift idea", null),
    POST_MEETING("post_meeting", "Post-meeting", "Talk it through, then check the recap", "punch"),
    MEAL("meal", "Meal", "Photo, repeat or type", "caesar"),
    WORKOUT("workout", "Workout", "Counts toward this week", "caesar"),
    ASK("ask", "Ask", "Anything else", null),
}

/** The line under the title: who a new item goes to under this switch. */
internal fun addSheetLine(mode: V83ShellMode): String = when (mode) {
    V83ShellMode.ALL -> "Either one. Treehouse picks, you can switch."
    V83ShellMode.WORK -> "Goes to Punch"
    V83ShellMode.PERSONAL -> "Goes to Caesar"
}

/** Under Work the two personal choices go, and under Personal the work one, as the prototype's sheet does. */
internal fun addChoices(mode: V83ShellMode): List<AddChoice> = AddChoice.entries.filter {
    when (mode) {
        V83ShellMode.ALL -> true
        V83ShellMode.WORK -> it.owner != "caesar"
        V83ShellMode.PERSONAL -> it.owner != "punch"
    }
}

/** Who a choice goes to: its own agent, else the switch's. Null means Treehouse picks and he can switch. */
internal fun addChoiceAgent(choice: AddChoice, mode: V83ShellMode): AgentRoute? = when {
    choice.owner == "punch" -> if (mode == V83ShellMode.PERSONAL) null else AgentRoute.PUNCH
    choice.owner == "caesar" -> if (mode == V83ShellMode.WORK) null else AgentRoute.CAESAR
    mode == V83ShellMode.WORK -> AgentRoute.PUNCH
    mode == V83ShellMode.PERSONAL -> AgentRoute.CAESAR
    else -> null
}

@Serializable
data class SearchMatchItem(val side: String, val kind: String, val id: String, val title: String, val detail: String? = null, val target: String)

@Serializable
data class SearchMatchResponse(
    val scope: String,
    val query: String,
    val sides: List<String>,
    val items: List<SearchMatchItem> = emptyList(),
    val more: Int = 0,
    val message: String? = null,
)

internal data class SearchMatchRow(val target: String, val title: String, val detail: String?, val agent: AgentRoute)

internal data class SearchMatchView(val rows: List<SearchMatchRow>, val message: String?)

internal fun searchScopeWire(mode: V83ShellMode): String = when (mode) {
    V83ShellMode.ALL -> "all"
    V83ShellMode.WORK -> "work"
    V83ShellMode.PERSONAL -> "personal"
}

/**
 * The list under the search box. Null for a reply made for another switch, or one holding a row from a side the
 * switch is not showing, or a row with no name or nowhere to open. An empty box shows nothing at all.
 */
internal fun searchMatchView(reply: SearchMatchResponse, mode: V83ShellMode, typed: String): SearchMatchView? {
    if (typed.isBlank()) return SearchMatchView(emptyList(), null)
    if (reply.scope != searchScopeWire(mode)) return null
    val allowed = when (mode) {
        V83ShellMode.ALL -> setOf("work", "personal")
        V83ShellMode.WORK -> setOf("work")
        V83ShellMode.PERSONAL -> setOf("personal")
    }
    if (reply.sides.toSet() != allowed || reply.more < 0) return null
    val rows = mutableListOf<SearchMatchRow>()
    for (item in reply.items) {
        if (item.side !in allowed || item.title.isBlank() || item.target.isBlank()) return null
        if (item.target != "${item.kind}:${item.id}") return null
        rows += SearchMatchRow(item.target, item.title.trim(), item.detail?.trim()?.ifEmpty { null }, if (item.side == "work") AgentRoute.PUNCH else AgentRoute.CAESAR)
    }
    val message = reply.message?.trim()?.ifEmpty { null }
    if (rows.isEmpty() && message == null) return null // an empty list always says why
    return SearchMatchView(rows, message)
}
