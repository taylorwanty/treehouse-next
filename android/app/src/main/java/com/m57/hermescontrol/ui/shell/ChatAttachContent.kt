package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. The "Add to chat" sheet body over ChatAttachRules.kt.
// It only decides where an attachment goes and hands off: onPick opens the
// existing picker and AttachmentTray; onRunRecap hands a call recording to the
// existing meeting capture. Nothing is uploaded from this file.
//
// Match pass, Dec 24 (design/screens/21): the sheet heading, the helper line,
// the two side-by-side choices in card green, each kind as one row with its
// line under it and a chevron, and Close at the bottom right, with colours,
// text and gaps from TreehouseTokens. What it decides is unchanged.

@Composable
internal fun ChatAttachSheetContent(
    mode: V83ShellMode,
    project: AgentRoute? = null,
    onPick: (ChatAttachKind, AgentRoute) -> Unit,
    onRunRecap: () -> Unit,
    onClose: () -> Unit,
) {
    var chosen by remember(mode, project) { mutableStateOf<AgentRoute?>(null) }
    var offerRecap by remember(mode, project) { mutableStateOf(false) }
    val agent = chatAttachTarget(mode, chosen, project)
    Column(Modifier.fillMaxWidth()) {
        when {
            agent == null -> {
                ChatAttachHeading("Add to chat")
                AncDim(CHAT_ATTACH_ASK)
                ChatAttachPair(
                    "Work, to Punch", { chosen = AgentRoute.PUNCH }, false,
                    "Personal, to Caesar", { chosen = AgentRoute.CAESAR },
                )
            }
            offerRecap -> {
                ChatAttachHeading("This looks like a call")
                Text(
                    "Punch can run the same recap you get from Post-meeting download: summary, what each side promised, and proposed tasks for you to approve.",
                    style = TreehouseTokens.Type.body,
                    color = TreehouseTokens.Colors.ink,
                )
                ChatAttachPair(
                    "Run the recap", onRunRecap, true,
                    "Just attach it", { onPick(ChatAttachKind.CALL_RECORDING, agent) },
                )
            }
            else -> {
                ChatAttachHeading("Add to chat")
                AncDim(chatAttachOnlyLine(agent))
                for (kind in chatAttachOptions(agent)) AncRow(
                    title = kind.title,
                    detail = kind.detail,
                    onClick = {
                        when (chatAttachStep(kind, agent)) {
                            ChatAttachStep.ATTACH -> onPick(kind, agent)
                            ChatAttachStep.OFFER_RECAP -> { offerRecap = true }
                            ChatAttachStep.REFUSED -> Unit
                        }
                    },
                )
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            AncButton("Close", AncButtonKind.PLAIN, onClick = onClose)
        }
    }
}

@Composable
private fun ChatAttachHeading(text: String) {
    Text(
        text,
        style = TreehouseTokens.Type.sheetTitle,
        color = TreehouseTokens.Colors.ink,
        modifier = Modifier.padding(bottom = TreehouseTokens.Space.s6),
    )
}

/** Two choices side by side, 58 high: card green with green words, or filled green for the main one. */
@Composable
private fun ChatAttachPair(first: String, onFirst: () -> Unit, firstFilled: Boolean, second: String, onSecond: () -> Unit) {
    Row(
        Modifier.padding(top = TreehouseTokens.Space.s12).fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s10),
    ) {
        ChatAttachChoice(first, firstFilled, Modifier.weight(1f), onFirst)
        ChatAttachChoice(second, false, Modifier.weight(1f), onSecond)
    }
}

@Composable
private fun ChatAttachChoice(label: String, filled: Boolean, modifier: Modifier, onClick: () -> Unit) {
    Box(
        modifier = modifier
            .heightIn(min = TreehouseTokens.Sizes.sheetChoice)
            .clip(RoundedCornerShape(TreehouseTokens.Radius.button))
            .background(if (filled) TreehouseTokens.Colors.green else TreehouseTokens.Colors.card)
            .clickable(onClick = onClick)
            .padding(horizontal = TreehouseTokens.Space.s14),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, style = TreehouseTokens.Type.button, color = if (filled) TreehouseTokens.Colors.page else TreehouseTokens.Colors.green)
    }
}

// ---- Previews ----

@Composable
private fun ChatAttachPreviewSheet(mode: V83ShellMode) {
    Column(Modifier.background(TreehouseTokens.Colors.sheet).padding(TreehouseTokens.Space.s18)) {
        ChatAttachSheetContent(mode, null, { _, _ -> }, {}, {})
    }
}

@Preview(name = "Add to chat, all: work or personal", widthDp = 412)
@Composable
private fun ChatAttachAskPreview() = ChatAttachPreviewSheet(V83ShellMode.ALL)

@Preview(name = "Add to chat, work", widthDp = 412)
@Composable
private fun ChatAttachWorkPreview() = ChatAttachPreviewSheet(V83ShellMode.WORK)

@Preview(name = "Add to chat, personal", widthDp = 412)
@Composable
private fun ChatAttachPersonalPreview() = ChatAttachPreviewSheet(V83ShellMode.PERSONAL)
