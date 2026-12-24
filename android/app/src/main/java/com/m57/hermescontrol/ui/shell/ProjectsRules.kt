package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. Projects (Dec 24 prototype: list, project page, project chat).
// It reads the replies of list_projects(), project_page() and new_chat() in
// projects.py. One side at a time: a work project's chats go to Punch only and
// a personal project's to Caesar only; a reply for the other side is refused.
// If Hermes's own Projects feature can group chats, Punch may prefer it; this
// file is the fallback (see ASSUMPTIONS.md).

internal val PROJECT_STATES = listOf("waiting_on_you", "active", "not_started", "closed")

@Serializable
data class TreehouseProjectRow(
    val id: String,
    val name: String,
    val state: String,
    val status: String = "",
    val waitingOnYou: Boolean = false,
    val updated: String = "",
    val chats: Int = 0,
)

@Serializable
data class ProjectChatRow(val id: String, val title: String, val updated: String = "")

@Serializable
data class TreehouseProjectsResponse(
    val projects: List<TreehouseProjectRow>,
    val open: Int,
    val waitingOnYou: Int,
    val mainChats: List<ProjectChatRow> = emptyList(),
)

@Serializable
data class ProjectPageResponse(
    val id: String,
    val side: String,
    val agent: String,
    val name: String,
    val state: String,
    val status: String = "",
    val nextStep: String = "",
    val waitingOnYou: Boolean = false,
    val updated: String = "",
    val who: String = "",
    val decisions: List<String> = emptyList(),
    val chats: List<ProjectChatRow> = emptyList(),
)

internal data class ProjectsListView(val summary: String, val projects: List<TreehouseProjectRow>)

internal data class ProjectPageView(
    val id: String,
    val agent: AgentRoute,
    val name: String,
    val status: String,
    val waitingOnYou: Boolean,
    val nextLine: String?,
    val whoLine: String,
    val chats: List<ProjectChatRow>,
    val chatsEmpty: String?,
    val decisions: List<String>,
    val closed: Boolean,
)

internal fun projectSideFor(agent: AgentRoute): String = if (agent == AgentRoute.PUNCH) "work" else "personal"
internal fun projectAgentWire(agent: AgentRoute): String = if (agent == AgentRoute.PUNCH) "punch" else "caesar"

/** "4 open · 1 waiting on you", or "No open projects". */
internal fun projectsSummary(open: Int, waiting: Int): String = when {
    open <= 0 -> "No open projects"
    waiting <= 0 -> "$open open"
    else -> "$open open · $waiting waiting on you"
}

/**
 * The Projects list, in the server's order (waiting on Taylor first), or null
 * when the reply does not add up: an unknown state, a "waiting" mark that
 * disagrees with the state, or counts that do not match the rows.
 */
internal fun projectsListView(response: TreehouseProjectsResponse): ProjectsListView? {
    val rows = response.projects
    if (rows.size > 200 || rows.map { it.id }.toSet().size != rows.size) return null
    if (rows.any { it.id.isBlank() || it.name.isBlank() || it.state !in PROJECT_STATES || it.chats < 0 }) return null
    if (rows.any { it.waitingOnYou != (it.state == "waiting_on_you") }) return null
    if (response.open != rows.count { it.state != "closed" } || response.waitingOnYou != rows.count { it.waitingOnYou }) return null
    return ProjectsListView(projectsSummary(response.open, response.waitingOnYou), rows)
}

/** One project's page, or null when it is for the other side or another project. */
internal fun projectPageView(response: ProjectPageResponse, projectId: String, agent: AgentRoute): ProjectPageView? {
    if (response.id != projectId || projectId.isBlank() || response.name.isBlank()) return null
    if (response.side != projectSideFor(agent) || response.agent != projectAgentWire(agent)) return null
    if (response.state !in PROJECT_STATES || response.waitingOnYou != (response.state == "waiting_on_you")) return null
    if (response.chats.any { it.id.isBlank() } || response.chats.map { it.id }.toSet().size != response.chats.size) return null
    val next = response.nextStep.trim()
    return ProjectPageView(
        id = projectId,
        agent = agent,
        name = response.name.trim(),
        status = response.status.trim(),
        waitingOnYou = response.waitingOnYou,
        nextLine = if (next.isEmpty()) null else "Next: $next",
        whoLine = listOf(response.who.trim(), response.updated.trim().let { if (it.isEmpty()) "" else "updated $it" })
            .filter { it.isNotEmpty() }.joinToString(" · "),
        chats = response.chats,
        chatsEmpty = if (response.chats.isEmpty()) "None yet." else null,
        decisions = response.decisions.map { it.trim() }.filter { it.isNotEmpty() },
        closed = response.state == "closed",
    )
}

@Serializable
data class ProjectChatKnows(val name: String, val status: String = "", val nextStep: String = "", val decisions: List<String> = emptyList())

@Serializable
data class NewProjectChatResponse(
    val project: String,
    val side: String,
    val agent: String,
    val title: String,
    val updated: String = "",
    val messages: List<String> = emptyList(),
    val knows: ProjectChatKnows,
)

internal data class NewProjectChatView(val project: String, val agent: AgentRoute, val title: String, val opening: String, val placeholder: String)

/**
 * A fresh chat in a project. It starts empty and already knows the project's
 * status, next step and decisions; nothing has been sent. Null when the reply
 * is for another project or side, or already holds messages.
 */
internal fun newProjectChatView(response: NewProjectChatResponse, projectId: String, agent: AgentRoute): NewProjectChatView? {
    if (response.project != projectId || response.side != projectSideFor(agent) || response.agent != projectAgentWire(agent)) return null
    if (response.messages.isNotEmpty() || response.knows.name.isBlank()) return null
    return NewProjectChatView(
        project = projectId,
        agent = agent,
        title = response.title.trim().ifEmpty { "New chat" },
        opening = "New chat. ${agent.label} already knows this project’s status, decisions and files.",
        placeholder = "Message ${agent.label} in this project",
    )
}
