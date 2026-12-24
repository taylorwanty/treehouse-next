package com.m57.hermescontrol.ui.shell

import com.m57.hermescontrol.ui.chat.MAX_CHAT_ATTACHMENT_BYTES

// Draft, not compiled. The chat box "+" (Dec 24 prototype, "Add to chat").
// Pure rules for where an attachment may go. The picking, the tray and the
// upload stay with the existing AttachmentTray, ChatComposer and MeetingUpload.
// An attachment goes to exactly one agent. In All, Taylor is asked "work or
// personal" first; it is never guessed and never sent to both.

internal enum class ChatAttachKind(val title: String, val detail: String) {
    PHOTO("Photo or screenshot", "From your camera or gallery"),
    FILE("File", "A document, spreadsheet or PDF"),
    CALL_RECORDING("Call recording or meeting notes", "Punch can turn it into a recap"),
}

internal const val CHAT_ATTACH_ASK = "Is this work or personal? It only goes to that agent."

/** Who an attachment goes to, or null when Taylor has to choose first (All). */
internal fun chatAttachTarget(mode: V83ShellMode, chosen: AgentRoute? = null, project: AgentRoute? = null): AgentRoute? = when {
    project != null -> project
    mode == V83ShellMode.WORK -> AgentRoute.PUNCH
    mode == V83ShellMode.PERSONAL -> AgentRoute.CAESAR
    else -> chosen
}

internal fun chatAttachOnlyLine(agent: AgentRoute): String = "Goes to ${agent.label} only."

/** What "+" offers. A call recording is work only, so Caesar never sees that row. */
internal fun chatAttachOptions(agent: AgentRoute): List<ChatAttachKind> =
    if (agent == AgentRoute.PUNCH) listOf(ChatAttachKind.PHOTO, ChatAttachKind.FILE, ChatAttachKind.CALL_RECORDING)
    else listOf(ChatAttachKind.PHOTO, ChatAttachKind.FILE)

internal enum class ChatAttachStep { ATTACH, OFFER_RECAP, REFUSED }

/**
 * What happens after a kind is picked. A call recording to Punch offers the
 * same recap as Post-meeting download before anything is attached ("Run the
 * recap" or "Just attach it"). A call recording to Caesar is refused.
 */
internal fun chatAttachStep(kind: ChatAttachKind, agent: AgentRoute): ChatAttachStep = when {
    kind !in chatAttachOptions(agent) -> ChatAttachStep.REFUSED
    kind == ChatAttachKind.CALL_RECORDING -> ChatAttachStep.OFFER_RECAP
    else -> ChatAttachStep.ATTACH
}

internal enum class ChatAttachCheck(val message: String?) {
    OK(null),
    EMPTY("That file is empty."),
    TOO_LARGE("That file is too large to attach."),
    WRONG_KIND("That isn’t a photo or screenshot."),
}

/** Checks one picked file before it reaches the tray. size is in bytes; 0 or less means unknown and is refused. */
internal fun chatAttachCheck(kind: ChatAttachKind, mimeType: String, size: Long, maxBytes: Long = MAX_CHAT_ATTACHMENT_BYTES): ChatAttachCheck = when {
    size <= 0L -> ChatAttachCheck.EMPTY
    size > maxBytes -> ChatAttachCheck.TOO_LARGE
    kind == ChatAttachKind.PHOTO && !mimeType.trim().lowercase().startsWith("image/") -> ChatAttachCheck.WRONG_KIND
    else -> ChatAttachCheck.OK
}

/** The hint in the chat box. */
internal fun chatBoxPlaceholder(mode: V83ShellMode, active: AgentRoute, project: AgentRoute? = null): String = when {
    project != null -> "Message ${project.label} in this project"
    mode == V83ShellMode.ALL -> "Ask Treehouse"
    else -> "Ask ${(chatAttachTarget(mode) ?: active).label}"
}

/** Under a message Taylor sent: while the Mac is offline it waits and sends once. */
internal fun chatSendStatus(macOnline: Boolean): String = if (macOnline) "Sent" else "Waiting for the Mac"
