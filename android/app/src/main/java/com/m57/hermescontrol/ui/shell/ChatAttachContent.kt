package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. The "Add to chat" sheet body over ChatAttachRules.kt.
// It only decides where an attachment goes and hands off: onPick opens the
// existing picker and AttachmentTray; onRunRecap hands a call recording to the
// existing meeting capture. Nothing is uploaded from this file.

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
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Add to chat", style = MaterialTheme.typography.titleLarge)
        when {
            agent == null -> {
                Text(CHAT_ATTACH_ASK, style = MaterialTheme.typography.bodySmall)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    TextButton(onClick = { chosen = AgentRoute.PUNCH }) { Text("Work, to Punch") }
                    TextButton(onClick = { chosen = AgentRoute.CAESAR }) { Text("Personal, to Caesar") }
                }
            }
            offerRecap -> {
                Text("This looks like a call", style = MaterialTheme.typography.titleMedium)
                Text("Punch can run the same recap you get from Post-meeting download: summary, what each side promised, and proposed tasks for you to approve.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = onRunRecap) { Text("Run the recap") }
                    TextButton(onClick = { onPick(ChatAttachKind.CALL_RECORDING, agent) }) { Text("Just attach it") }
                }
            }
            else -> {
                Text(chatAttachOnlyLine(agent), style = MaterialTheme.typography.bodySmall)
                for (kind in chatAttachOptions(agent)) {
                    TextButton(onClick = {
                        when (chatAttachStep(kind, agent)) {
                            ChatAttachStep.ATTACH -> onPick(kind, agent)
                            ChatAttachStep.OFFER_RECAP -> { offerRecap = true }
                            ChatAttachStep.REFUSED -> Unit
                        }
                    }) { Text(kind.title) }
                    Text(kind.detail, style = MaterialTheme.typography.bodySmall)
                }
            }
        }
        TextButton(onClick = onClose) { Text("Close") }
    }
}
