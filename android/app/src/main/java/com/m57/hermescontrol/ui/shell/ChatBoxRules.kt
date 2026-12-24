package com.m57.hermescontrol.ui.shell

// Draft, not compiled. The Chat page and its box (Dec 24 prototype,
// design/screens/20, 21 and 16): the title for the switch, who a message is
// from, the routing box that asks before anything reaches an agent, and the
// project chat. Where a message goes is decided by capture_route.py on the
// server; this file only words what the phone shows. The box's own
// placeholder and "Sent" or "Waiting for the Mac" are in ChatAttachRules.kt.

internal const val CHAT_ALL_TITLE = "Ask Treehouse"
internal const val CHAT_ALL_HINT = "Just ask. It goes to the right agent, and you can switch it before it sends."
internal const val CHAT_BOX_ADD = "Add a photo, file or recording"
internal const val CHAT_BOX_MESSAGE = "Message"
internal const val CHAT_BOX_SPEAK = "Speak"
internal const val CHAT_BOX_SEND = "Send"
internal const val CHAT_ROUTE_PICK = "Work or personal? Pick one."
internal const val CHAT_ROUTE_CANCEL = "Cancel"

/** "Ask Treehouse" in All; in Work or Personal the agent he is talking to. */
internal fun chatTitle(mode: V83ShellMode): String = when (mode) {
    V83ShellMode.ALL -> CHAT_ALL_TITLE
    V83ShellMode.WORK -> AgentRoute.PUNCH.label
    V83ShellMode.PERSONAL -> AgentRoute.CAESAR.label
}

/** One message as the page shows it. `mine` is Taylor's own; `agent` is who it went to or came from. */
internal data class ChatLine(val id: String, val mine: Boolean, val agent: AgentRoute, val text: String, val status: String = "")

internal enum class ChatBubble { THEIRS, MINE_TO_PUNCH, MINE_TO_CAESAR }

/** His own messages are blue to Punch and purple to Caesar; an agent's reply is card green. */
internal fun chatBubble(line: ChatLine): ChatBubble = when {
    !line.mine -> ChatBubble.THEIRS
    line.agent == AgentRoute.CAESAR -> ChatBubble.MINE_TO_CAESAR
    else -> ChatBubble.MINE_TO_PUNCH
}

/**
 * The small line under a message. In All a reply names its agent and his own
 * message names where it went ("Sent · Punch"); with one agent showing, a
 * reply has no line and his own shows only its status.
 */
internal fun chatStatusLine(line: ChatLine, mode: V83ShellMode): String {
    val all = mode == V83ShellMode.ALL
    return when {
        !line.mine -> if (all) line.agent.label else ""
        all && line.status.isNotBlank() -> "${line.status} · ${line.agent.label}"
        all -> line.agent.label
        else -> line.status
    }
}

/** The messages one switch may show: everything in All, otherwise that side's agent only. */
internal fun chatLinesFor(lines: List<ChatLine>, mode: V83ShellMode): List<ChatLine> = lines.filter {
    it.text.isNotBlank() && when (mode) {
        V83ShellMode.ALL -> true
        V83ShellMode.WORK -> it.agent == AgentRoute.PUNCH
        V83ShellMode.PERSONAL -> it.agent == AgentRoute.CAESAR
    }
}

/** Starters show only in All, on an empty page, with nothing waiting to be routed. */
internal fun chatShowsStarters(mode: V83ShellMode, lines: Int, routing: Int): Boolean =
    mode == V83ShellMode.ALL && lines == 0 && routing == 0

/** A message waiting in the routing box: the server's pick, if it made one, and its reason. */
internal data class ChatRoute(val id: String, val text: String, val agent: AgentRoute?, val why: String = "")

/** "Goes to Punch. It mentions a company." or, with no pick, "Work or personal? Pick one." */
internal fun chatRouteLine(route: ChatRoute): String = when (val agent = route.agent) {
    null -> CHAT_ROUTE_PICK
    else -> listOf("Goes to ${agent.label}.", route.why.trim()).filter { it.isNotEmpty() }.joinToString(" ")
}

/** Nothing leaves the routing box until an agent is picked and there is something to say. */
internal fun chatRouteCanGo(route: ChatRoute): Boolean = route.agent != null && route.text.isNotBlank()

/** The round button at the end of the box is live only with something typed. */
internal fun chatBoxCanGo(text: String): Boolean = text.isNotBlank()

/** "Project chat with Punch". */
internal fun projectChatLabel(agent: AgentRoute): String = "Project chat with ${agent.label}"

/** "‹ Treehouse login", the way back to the project. */
internal fun projectChatBack(project: String): String = "‹ ${project.trim()}"

/** What an empty project chat says. */
internal fun projectChatEmpty(agent: AgentRoute): String =
    "New chat. ${agent.label} already knows this project’s status, decisions and files."
