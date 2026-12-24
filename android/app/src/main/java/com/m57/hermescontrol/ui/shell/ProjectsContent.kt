package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screens over ProjectsRules.kt.
// Mount once per side, with that side's replies and that side's AgentRoute.
// Match pass, Dec 24: laid out as the prototype's two sheets (design/screens/14
// and 15), with every colour and size from TreehouseTokens. The rules did not
// change. The list no longer repeats the "4 open" summary, which the prototype
// shows in the status menu only.

@Composable
internal fun ProjectsListContent(response: TreehouseProjectsResponse?, onOpenProject: (String) -> Unit, onClose: () -> Unit) {
    val view = response?.let { projectsListView(it) }
    PrototypeSheet("Projects", "Where each one stands. Open one to pick it back up.", onClose) {
        if (view == null) {
            Text("Projects are unavailable right now.", style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s12))
            return@PrototypeSheet
        }
        for (project in view.projects) {
            PrototypeSheetRow(project.name, project.status.ifBlank { null }, gold = project.waitingOnYou, onClick = { onOpenProject(project.id) })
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
    onClose: () -> Unit,
) {
    val view = response?.let { projectPageView(it, projectId, agent) }
    val labelColor = if (agent == AgentRoute.PUNCH) TreehouseTokens.Colors.work else TreehouseTokens.Colors.personal
    // The prototype's project sheet has two buttons in its last row, so it draws its own instead of the shared Close.
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(topStart = TreehouseTokens.Radius.sheet, topEnd = TreehouseTokens.Radius.sheet)).background(TreehouseTokens.Colors.sheet)
            .padding(start = TreehouseTokens.Space.s18, end = TreehouseTokens.Space.s18, top = TreehouseTokens.Space.s18, bottom = TreehouseTokens.Space.s24),
    ) {
        Text("Project", style = PrototypeText.label, color = labelColor)
        if (view == null) {
            Text("This project is unavailable right now.", style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s12))
        } else {
            Text(view.name, style = PrototypeText.sheetTitle, modifier = Modifier.padding(bottom = TreehouseTokens.Space.s6))
            if (view.status.isNotBlank()) {
                Text(view.status, style = PrototypeText.body, color = if (view.waitingOnYou) TreehouseTokens.Colors.gold else TreehouseTokens.Colors.ink, modifier = Modifier.padding(top = TreehouseTokens.Space.s8))
            }
            view.nextLine?.let { Text(it, style = PrototypeText.body, modifier = Modifier.padding(top = TreehouseTokens.Space.s6)) }
            if (view.whoLine.isNotBlank()) Text(view.whoLine, style = PrototypeText.small, modifier = Modifier.padding(top = TreehouseTokens.Space.s6))
            Text("Chats in this project", style = PrototypeText.label, modifier = Modifier.padding(top = TreehouseTokens.Space.s16))
            view.chatsEmpty?.let { Text(it, style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s6)) }
            for (chat in view.chats) {
                PrototypeSheetRow(chat.title.ifBlank { "Chat" }, chat.updated.ifBlank { null }, onClick = { onOpenChat(chat.id) })
            }
            if (!view.closed) {
                Button(onClick = { onNewChat(view.id) }, modifier = Modifier.fillMaxWidth().padding(top = TreehouseTokens.Space.s12)) { Text("New chat in this project") }
            }
            if (view.decisions.isNotEmpty()) {
                Text("Decisions so far", style = PrototypeText.label, modifier = Modifier.padding(top = TreehouseTokens.Space.s16))
                for (line in view.decisions) Text(line, style = PrototypeText.body, modifier = Modifier.padding(top = TreehouseTokens.Space.s6))
            }
        }
        Row(Modifier.fillMaxWidth().padding(top = TreehouseTokens.Space.s8), horizontalArrangement = Arrangement.SpaceBetween) {
            TextButton(onClick = onAllProjects) { Text("All projects", color = TreehouseTokens.Colors.green) }
            TextButton(onClick = onClose) { Text(SHEET_CLOSE, color = TreehouseTokens.Colors.green) }
        }
    }
}

// Previews with the prototype's made-up data.

@Preview(name = "Projects (14)", widthDp = 412)
@Composable
private fun ProjectsListPreview() {
    val rows = listOf(
        TreehouseProjectRow("p2", "Mac reliability", "waiting_on_you", "Waiting on you", true),
        TreehouseProjectRow("p1", "Treehouse build", "active", "Design being tested for a day"),
        TreehouseProjectRow("p3", "Vault review", "not_started", "Starts Jan 7"),
        TreehouseProjectRow("p4", "Canopy roadmap", "not_started", "Not started"),
    )
    ProjectsListContent(TreehouseProjectsResponse(rows, 4, 1), {}, {})
}

@Preview(name = "Project page (15)", widthDp = 412)
@Composable
private fun ProjectPagePreview() {
    val page = ProjectPageResponse(
        "p1", "work", "punch", "Treehouse build", "active", "Design being tested for a day", "freeze the design, then the build spec",
        false, "today", "Punch, Mo", listOf("Five tabs stay", "Pipeline and Portfolio come in the second build"),
        listOf(ProjectChatRow("c1", "Design review and next round", "Today"), ProjectChatRow("c2", "Home rules", "Dec 18")),
    )
    ProjectPageContent(page, "p1", AgentRoute.PUNCH, {}, {}, {}, {})
}
