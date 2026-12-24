package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run.
class ChatAttachRulesTest {
    @Test fun `in all the target is asked for and never guessed`() {
        assertNull(chatAttachTarget(V83ShellMode.ALL))
        assertEquals(AgentRoute.CAESAR, chatAttachTarget(V83ShellMode.ALL, chosen = AgentRoute.CAESAR))
        assertEquals("Is this work or personal? It only goes to that agent.", CHAT_ATTACH_ASK)
    }

    @Test fun `work goes to Punch and personal to Caesar whatever was chosen before`() {
        assertEquals(AgentRoute.PUNCH, chatAttachTarget(V83ShellMode.WORK, chosen = AgentRoute.CAESAR))
        assertEquals(AgentRoute.CAESAR, chatAttachTarget(V83ShellMode.PERSONAL, chosen = AgentRoute.PUNCH))
        assertEquals("Goes to Punch only.", chatAttachOnlyLine(AgentRoute.PUNCH))
    }

    @Test fun `inside a project chat the attachment stays with the agent of that project`() {
        assertEquals(AgentRoute.PUNCH, chatAttachTarget(V83ShellMode.PERSONAL, chosen = AgentRoute.CAESAR, project = AgentRoute.PUNCH))
        assertEquals("Message Punch in this project", chatBoxPlaceholder(V83ShellMode.ALL, AgentRoute.CAESAR, AgentRoute.PUNCH))
    }

    @Test fun `a call recording is offered to Punch only`() {
        assertEquals(listOf(ChatAttachKind.PHOTO, ChatAttachKind.FILE, ChatAttachKind.CALL_RECORDING), chatAttachOptions(AgentRoute.PUNCH))
        assertEquals(listOf(ChatAttachKind.PHOTO, ChatAttachKind.FILE), chatAttachOptions(AgentRoute.CAESAR))
        assertEquals(ChatAttachStep.REFUSED, chatAttachStep(ChatAttachKind.CALL_RECORDING, AgentRoute.CAESAR))
    }

    @Test fun `a call recording offers the recap before anything is attached`() {
        assertEquals(ChatAttachStep.OFFER_RECAP, chatAttachStep(ChatAttachKind.CALL_RECORDING, AgentRoute.PUNCH))
        assertEquals(ChatAttachStep.ATTACH, chatAttachStep(ChatAttachKind.PHOTO, AgentRoute.PUNCH))
        assertEquals(ChatAttachStep.ATTACH, chatAttachStep(ChatAttachKind.FILE, AgentRoute.CAESAR))
    }

    @Test fun `empty oversized and wrong-kind files are refused with a reason`() {
        assertEquals(ChatAttachCheck.OK, chatAttachCheck(ChatAttachKind.PHOTO, "image/PNG", 10, maxBytes = 100))
        assertEquals(ChatAttachCheck.EMPTY, chatAttachCheck(ChatAttachKind.FILE, "application/pdf", 0, maxBytes = 100))
        assertEquals(ChatAttachCheck.TOO_LARGE, chatAttachCheck(ChatAttachKind.FILE, "application/pdf", 101, maxBytes = 100))
        assertEquals(ChatAttachCheck.OK, chatAttachCheck(ChatAttachKind.FILE, "application/pdf", 100, maxBytes = 100))
        assertEquals(ChatAttachCheck.WRONG_KIND, chatAttachCheck(ChatAttachKind.PHOTO, "application/pdf", 10, maxBytes = 100))
        assertEquals("That file is too large to attach.", ChatAttachCheck.TOO_LARGE.message)
        assertNull(ChatAttachCheck.OK.message)
    }

    @Test fun `the chat box hint follows the switch`() {
        assertEquals("Ask Treehouse", chatBoxPlaceholder(V83ShellMode.ALL, AgentRoute.PUNCH))
        assertEquals("Ask Punch", chatBoxPlaceholder(V83ShellMode.WORK, AgentRoute.CAESAR))
        assertEquals("Ask Caesar", chatBoxPlaceholder(V83ShellMode.PERSONAL, AgentRoute.PUNCH))
    }

    @Test fun `a message sent while the Mac is offline waits`() {
        assertEquals("Waiting for the Mac", chatSendStatus(false))
        assertEquals("Sent", chatSendStatus(true))
    }
}
