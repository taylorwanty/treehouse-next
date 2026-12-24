package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton
import java.time.LocalDate

// Draft, not compiled. Thin screen over CalendarWeekRules.kt. Read-only:
// nothing here books, holds or changes an event.
// How the phone reads Caesar's personal calendar is not on the Dec 18
// branches (see ASSUMPTIONS.md), so the reply and both title maps are passed in.

@Composable
internal fun CalendarWeekContent(
    response: CalendarWeekResponse?,
    mode: V83ShellMode,
    today: LocalDate,
    workTitles: Map<String, String>,
    personalTitles: Map<String, String>,
    onOpenMeeting: (String) -> Unit,
) {
    val view = response?.let { calendarWeekView(it, mode, today, workTitles, personalTitles) }
    if (view == null) {
        Text("This week is unavailable right now.")
        return
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        for (day in view.days) {
            CommandCard(day.title) {
                day.empty?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
                for (row in day.rows) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Column {
                            Text(if (row.tentative) "${row.time} · tentative" else row.time, style = MaterialTheme.typography.bodySmall)
                            val meeting = row.meeting
                            if (meeting != null) TextButton(onClick = { onOpenMeeting(meeting) }) { Text(row.title) }
                            else Text(row.title)
                        }
                        Text(row.sideLabel, style = MaterialTheme.typography.labelMedium)
                    }
                }
                day.openLine?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
                day.note?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
            }
        }
        view.footer?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        CommandCard("Where this comes from") { for (line in view.sources) Text(line) }
    }
}
