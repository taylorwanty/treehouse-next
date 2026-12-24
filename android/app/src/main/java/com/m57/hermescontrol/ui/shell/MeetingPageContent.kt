package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Checkbox
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screen over MeetingPageRules.kt. Work side only.
// The meeting's title, time and attendee come from the calendar row that
// opened this page (HomeCommitment), not from the prep reply.

@Composable
internal fun MeetingPageContent(
    title: String,
    whenLine: String,
    who: String,
    response: MeetingPageResponse?,
    meetingId: String,
    onRecordRecap: (meetingId: String) -> Unit,
    onOpenAbout: (MeetingAbout) -> Unit,
    onToggleBringUp: (MeetingBringUp) -> Unit,
    onTellPunch: (meetingId: String) -> Unit,
) {
    val view = response?.let { meetingPageView(it, meetingId) }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(whenLine, style = MaterialTheme.typography.labelMedium)
        Text(title, style = MaterialTheme.typography.headlineSmall)
        if (who.isNotBlank()) Text(who)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { onRecordRecap(meetingId) }) { Text("Record recap") }
            view?.about?.let { about -> TextButton(onClick = { onOpenAbout(about) }) { Text("Open company") } }
        }
        if (view == null) {
            // No prep is better than an empty page: nothing is shown in its place.
            return@Column
        }
        for (section in view.sections) {
            CommandCard(section.title) {
                when (section) {
                    MeetingSection.GOAL -> Text(view.goal.orEmpty(), style = MaterialTheme.typography.titleMedium)
                    MeetingSection.OPEN -> {
                        for (item in view.open) {
                            Text(item.text)
                            Text(commitmentLine(item), style = MaterialTheme.typography.bodySmall)
                        }
                    }
                    MeetingSection.BRING_UP -> {
                        for (item in view.bringUp) {
                            Row {
                                Checkbox(checked = item.done, onCheckedChange = { onToggleBringUp(item) })
                                Text(item.text)
                            }
                        }
                    }
                    MeetingSection.TOPICS -> {
                        for (topic in view.topics) {
                            Text(topic.question)
                            Text(topicLine(topic), style = MaterialTheme.typography.bodySmall)
                        }
                    }
                    MeetingSection.LAST -> {
                        for (item in view.last) Text("${item.on}: ${item.text}")
                    }
                }
            }
        }
        TextButton(onClick = { onTellPunch(meetingId) }) { Text("Tell Punch something") }
    }
}
