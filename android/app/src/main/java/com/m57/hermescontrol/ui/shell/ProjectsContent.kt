package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screens over ProjectsRules.kt.
// Mount once per side, with that side's replies and that side's AgentRoute.

@Composable
internal fun ProjectsListContent(response: TreehouseProjectsResponse?, onOpenProject: (String) -> Unit) {
    val view = response?.let { projectsListView(it) }
    if (view == null) {
        Text("Projects are unavailable right now.")
        return
    }
    CommandCard("Projects") {
        Text("Where each one stands. Open one to pick it back up.", style = MaterialTheme.typography.bodySmall)
        Text(view.summary, style = MaterialTheme.typography.bodySmall)
        for (project in view.projects) {
            TextButton(onClick = { onOpenProject(project.id) }) { Text(project.name) }
            if (project.status.isNotBlank()) Text(project.status,
                color = if (project.waitingOnYou) MaterialTheme.colorScheme.tertiary else MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
internal fun ProjectPageContent(
    response: ProjectPageResponse?,
    projectId: String,
    agent: AgentRoute,
    onOpenChat: (String) -> Unit,
    onNewChat: (String) -> Unit,
    onAllProjects: () -> Unit,
) {
    val view = response?.let { projectPageView(it, projectId, agent) }
    if (view == null) {
        Text("This project is unavailable right now.")
        return
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Project", style = MaterialTheme.typography.labelMedium)
        Text(view.name, style = MaterialTheme.typography.headlineSmall)
        if (view.status.isNotBlank()) Text(view.status,
            color = if (view.waitingOnYou) MaterialTheme.colorScheme.tertiary else MaterialTheme.colorScheme.onSurface)
        view.nextLine?.let { Text(it) }
        if (view.whoLine.isNotBlank()) Text(view.whoLine, style = MaterialTheme.typography.bodySmall)
        CommandCard("Chats in this project") {
            view.chatsEmpty?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
            for (chat in view.chats) {
                TextButton(onClick = { onOpenChat(chat.id) }) { Text(chat.title.ifBlank { "Chat" }) }
                if (chat.updated.isNotBlank()) Text(chat.updated, style = MaterialTheme.typography.bodySmall)
            }
            Button(onClick = { onNewChat(view.id) }) { Text("New chat in this project") }
        }
        if (view.decisions.isNotEmpty()) CommandCard("Decisions so far") { for (line in view.decisions) Text(line) }
        TextButton(onClick = onAllProjects) { Text("All projects") }
    }
}
