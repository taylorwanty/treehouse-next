package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.ArrowUpward
import androidx.compose.material.icons.outlined.Mic
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. The Chat page, the routing box, the chat box with "+",
// mic and the round go button, and the project chat, as the Dec 24 prototype
// draws them (design/screens/20, 21 and 16), over ChatBoxRules.kt, with
// colours, text and gaps from TreehouseTokens and the building blocks in
// ActContent.kt. This file passes nothing to an agent: typing, the mic, "+",
// a pick in the routing box and the go button are each handed back to the caller.

@Composable
internal fun ChatPageContent(
    mode: V83ShellMode,
    day: String,
    lines: List<ChatLine>,
    routes: List<ChatRoute>,
    starters: List<String>,
    onStarter: (String) -> Unit,
    onPick: (String, AgentRoute) -> Unit,
    onCancelRoute: (String) -> Unit,
    onGoRoute: (String) -> Unit,
) {
    val shown = chatLinesFor(lines, mode)
    Column(Modifier.fillMaxWidth()) {
        AncHead(day, chatTitle(mode))
        if (mode == V83ShellMode.ALL) AncDim(CHAT_ALL_HINT, Modifier.padding(bottom = TreehouseTokens.Space.s12))
        for (line in shown) ChatMessage(line, chatStatusLine(line, mode))
        if (chatShowsStarters(mode, shown.size, routes.size)) {
            for (starter in starters) AncCard(onClick = { onStarter(starter) }) {
                Text(starter, style = TreehouseTokens.Type.body, color = TreehouseTokens.Colors.ink)
            }
        }
        for (route in routes) ChatRouteBox(route, { onPick(route.id, it) }, { onCancelRoute(route.id) }, { onGoRoute(route.id) })
    }
}

/** One message and the small line under it. His own sit on the right. */
@Composable
private fun ChatMessage(line: ChatLine, status: String) {
    val fill = when (chatBubble(line)) {
        ChatBubble.THEIRS -> TreehouseTokens.Colors.card
        ChatBubble.MINE_TO_PUNCH -> TreehouseTokens.Colors.workFill
        ChatBubble.MINE_TO_CAESAR -> TreehouseTokens.Colors.personalFill
    }
    val side = if (line.mine) Alignment.End else Alignment.Start
    Column(Modifier.fillMaxWidth()) {
        Box(
            modifier = Modifier
                .align(side)
                .fillMaxWidth(TreehouseTokens.Sizes.messageMaxFraction)
                .padding(bottom = TreehouseTokens.Space.s4),
            contentAlignment = if (line.mine) Alignment.CenterEnd else Alignment.CenterStart,
        ) {
            Text(
                line.text,
                style = TreehouseTokens.Type.body,
                color = TreehouseTokens.Colors.ink,
                modifier = Modifier
                    .clip(RoundedCornerShape(TreehouseTokens.Radius.card))
                    .background(fill)
                    .padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s10),
            )
        }
        Text(
            status,
            style = TreehouseTokens.Type.caption,
            color = TreehouseTokens.Colors.dim,
            textAlign = if (line.mine) TextAlign.End else TextAlign.Start,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = TreehouseTokens.Space.s6, end = TreehouseTokens.Space.s6, bottom = TreehouseTokens.Space.s12),
        )
    }
}

/** The gold-edged box that asks where a message goes before it goes anywhere. */
@Composable
private fun ChatRouteBox(route: ChatRoute, onPick: (AgentRoute) -> Unit, onCancel: () -> Unit, onGo: () -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.box)
    Column(
        Modifier
            .padding(vertical = TreehouseTokens.Space.s8)
            .fillMaxWidth()
            .border(TreehouseTokens.Sizes.border, TreehouseTokens.Colors.gold, shape)
            .padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s12),
    ) {
        Text(route.text, style = TreehouseTokens.Type.body, color = TreehouseTokens.Colors.ink)
        AncDim(chatRouteLine(route), Modifier.padding(top = TreehouseTokens.Space.s4, bottom = TreehouseTokens.Space.s8))
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s8)) {
            for (agent in listOf(AgentRoute.PUNCH, AgentRoute.CAESAR)) {
                val on = route.agent == agent
                val chip = RoundedCornerShape(TreehouseTokens.Radius.chip)
                Box(
                    modifier = Modifier
                        .heightIn(min = TreehouseTokens.Sizes.touch)
                        .clip(chip)
                        .background(if (on) TreehouseTokens.Colors.sage else Color.Transparent)
                        .border(TreehouseTokens.Sizes.border, if (on) TreehouseTokens.Colors.sage else TreehouseTokens.Colors.line, chip)
                        .clickable { onPick(agent) }
                        .padding(horizontal = TreehouseTokens.Space.s15),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(agent.label, style = TreehouseTokens.Type.button, color = if (on) TreehouseTokens.Colors.page else TreehouseTokens.Colors.dim)
                }
            }
            Box(Modifier.weight(1f))
            AncButton(CHAT_ROUTE_CANCEL, AncButtonKind.PLAIN, onClick = onCancel)
            AncButton(CHAT_BOX_SEND, AncButtonKind.FILL, onClick = onGo, enabled = chatRouteCanGo(route))
        }
    }
}

/**
 * The chat box at the foot of the page: a line above it, then one pill holding
 * the round "+", the text, the mic and the round green go button.
 */
@Composable
internal fun ChatBoxContent(
    text: String,
    placeholder: String,
    listening: Boolean,
    onText: (String) -> Unit,
    onAdd: () -> Unit,
    onMic: () -> Unit,
    onGo: () -> Unit,
) {
    Column(Modifier.fillMaxWidth()) {
        Box(Modifier.fillMaxWidth().height(TreehouseTokens.Sizes.border).background(TreehouseTokens.Colors.line))
        val pill = RoundedCornerShape(TreehouseTokens.Radius.pill)
        Row(
            modifier = Modifier
                .padding(horizontal = TreehouseTokens.Space.s12, vertical = TreehouseTokens.Space.s8)
                .fillMaxWidth()
                .clip(pill)
                .background(TreehouseTokens.Colors.well)
                .border(TreehouseTokens.Sizes.border, TreehouseTokens.Colors.line, pill)
                .padding(TreehouseTokens.Space.s6),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s4),
        ) {
            ChatRoundButton(Icons.Filled.Add, CHAT_BOX_ADD, TreehouseTokens.Colors.pillButton, TreehouseTokens.Colors.ink, onClick = onAdd)
            BasicTextField(
                value = text,
                onValueChange = onText,
                textStyle = TreehouseTokens.Type.body.copy(color = TreehouseTokens.Colors.ink),
                cursorBrush = SolidColor(TreehouseTokens.Colors.green),
                modifier = Modifier
                    .weight(1f)
                    .heightIn(min = TreehouseTokens.Sizes.touch)
                    .padding(horizontal = TreehouseTokens.Space.s6),
                decorationBox = { inner ->
                    Box(contentAlignment = Alignment.CenterStart) {
                        if (text.isEmpty()) Text(placeholder, style = TreehouseTokens.Type.body, color = TreehouseTokens.Colors.dim)
                        inner()
                    }
                },
            )
            ChatRoundButton(
                Icons.Outlined.Mic, CHAT_BOX_SPEAK,
                if (listening) TreehouseTokens.Colors.red else Color.Transparent,
                if (listening) TreehouseTokens.Colors.page else TreehouseTokens.Colors.green,
                onClick = onMic,
            )
            ChatRoundButton(
                Icons.Filled.ArrowUpward, CHAT_BOX_SEND, TreehouseTokens.Colors.green, TreehouseTokens.Colors.page,
                enabled = chatBoxCanGo(text), onClick = onGo,
            )
        }
    }
}

/** A round 44 button with a 22 icon. */
@Composable
private fun ChatRoundButton(icon: ImageVector, label: String, fill: Color, tint: Color, enabled: Boolean = true, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .alpha(if (enabled) 1f else TreehouseTokens.Sizes.disabledAlpha)
            .size(TreehouseTokens.Sizes.touch)
            .clip(TreehouseTokens.Radius.round)
            .background(fill)
            .clickable(enabled = enabled, onClickLabel = label, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Icon(icon, contentDescription = label, tint = tint, modifier = Modifier.size(TreehouseTokens.Sizes.iconSmall))
    }
}

/** A chat inside a project: the way back, whose chat it is, its title, then the messages. */
@Composable
internal fun ProjectChatContent(
    agent: AgentRoute,
    project: String,
    title: String,
    lines: List<ChatLine>,
    onBack: () -> Unit,
) {
    val shown = lines.filter { it.agent == agent && it.text.isNotBlank() }
    Column(Modifier.fillMaxWidth()) {
        Box(Modifier.heightIn(min = TreehouseTokens.Sizes.touch).clickable(onClick = onBack), contentAlignment = Alignment.CenterStart) {
            Text(projectChatBack(project), style = TreehouseTokens.Type.button, color = TreehouseTokens.Colors.green)
        }
        AncLabel(projectChatLabel(agent), work = agent == AgentRoute.PUNCH)
        Text(
            title,
            style = TreehouseTokens.Type.title,
            color = TreehouseTokens.Colors.ink,
            modifier = Modifier.padding(top = TreehouseTokens.Space.s2, bottom = TreehouseTokens.Space.s12),
        )
        if (shown.isEmpty()) AncDim(projectChatEmpty(agent))
        for (line in shown) ChatMessage(line, if (line.mine) line.status else "")
    }
}

// ---- Previews: the prototype's made-up data ----

private val ChatPreviewStarters = listOf(
    "What do we know about Harbor Robotics?",
    "Log eggs and toast",
    "Remind me to follow up with Sam",
    "Prep my Harbor meeting and move my workout",
)

@Composable
private fun ChatPreviewPage(mode: V83ShellMode, lines: List<ChatLine>, routes: List<ChatRoute>, placeholder: String) {
    Column(Modifier.widthIn(max = TreehouseTokens.Sizes.phoneMax).background(TreehouseTokens.Colors.page)) {
        Column(Modifier.padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s8)) {
            ChatPageContent(mode, "Thursday, December 24", lines, routes, ChatPreviewStarters, {}, { _, _ -> }, {}, {})
        }
        ChatBoxContent("", placeholder, false, {}, {}, {}, {})
    }
}

@Preview(name = "Chat, all, empty", widthDp = 412)
@Composable
private fun ChatAllPreview() = ChatPreviewPage(V83ShellMode.ALL, emptyList(), emptyList(), "Ask Treehouse")

@Preview(name = "Chat, all, asking where it goes", widthDp = 412)
@Composable
private fun ChatRoutingPreview() = ChatPreviewPage(
    V83ShellMode.ALL,
    listOf(
        ChatLine("m1", true, AgentRoute.PUNCH, "What do we know about Harbor Robotics?", "Sent"),
        ChatLine("m2", false, AgentRoute.PUNCH, "Harbor Robotics raised \$18M this week. You have one confirmed way in."),
        ChatLine("m3", true, AgentRoute.CAESAR, "Log eggs and toast", "Waiting for the Mac"),
    ),
    listOf(
        ChatRoute("r1", "Prep my Harbor meeting", AgentRoute.PUNCH, "It names a meeting."),
        ChatRoute("r2", "Move my workout", null),
    ),
    "Ask Treehouse",
)

@Preview(name = "Chat, work only", widthDp = 412)
@Composable
private fun ChatWorkPreview() = ChatPreviewPage(
    V83ShellMode.WORK,
    listOf(ChatLine("m1", true, AgentRoute.PUNCH, "What do we know about Harbor Robotics?", "Sent")),
    emptyList(),
    "Ask Punch",
)

@Preview(name = "Project chat", widthDp = 412)
@Composable
private fun ProjectChatPreview() {
    Column(Modifier.background(TreehouseTokens.Colors.page).padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s8)) {
        ProjectChatContent(AgentRoute.PUNCH, "Treehouse login", "Second way in", emptyList(), {})
    }
}
