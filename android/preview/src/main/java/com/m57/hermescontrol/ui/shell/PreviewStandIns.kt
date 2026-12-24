package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

// Draft, not compiled. FOR THE PREVIEW APP ONLY: never copy this file into :app.
// The drafts lean on three names from the real app's ui/shell package. The preview app does
// not include the real app, so it carries these stand-ins under the same names, written down
// from the Dec 18 reference branch (f22d1c4). If the real ones have changed since, the real
// app is right and these are stale.

/** As in ui/shell/PunchShell.kt on the reference branch. */
enum class AgentRoute(val label: String, val profileId: String, val detail: String) {
    PUNCH("Punch", "default", "Operations agent"),
    CAESAR("Caesar", "personal-agent", "Personal agent"),
}

/** As in ui/shell/V83ShellState.kt on the reference branch, with only what the drafts use. */
internal enum class V83ShellMode(val label: String) {
    ALL("All"),
    WORK("Work"),
    PERSONAL("Personal"),
}

/** As in ui/shell/TodayScreenContent.kt on the reference branch. */
@Composable
internal fun CommandCard(title: String, content: @Composable () -> Unit) {
    Card(Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainer)) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge)
            content()
        }
    }
}
