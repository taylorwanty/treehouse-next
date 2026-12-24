package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screen over TripPlanRules.kt.
// Mount it once per side: with Punch's reply under AgentRoute.PUNCH, or with
// Caesar's reply under AgentRoute.CAESAR. There are no booking buttons here.

@Composable
internal fun TripPlanContent(
    response: TripPlanResponse?,
    agent: AgentRoute,
    onOpenTrip: (String) -> Unit,
    onKeepPlan: () -> Unit,
    onSetDates: () -> Unit,
    onDrop: () -> Unit,
) {
    when (val view = response?.let { tripPlanView(it, agent) }) {
        null -> Text("This trip plan is unavailable right now.")
        is TripPlanView.Open -> LaunchedEffect(view.tripId) { onOpenTrip(view.tripId) }
        is TripPlanView.Proposal -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(view.datesLine + if (view.tentative) " · tentative" else "", style = MaterialTheme.typography.labelMedium)
            Text(view.place, style = MaterialTheme.typography.headlineSmall)
            Text(view.sourceLine, style = MaterialTheme.typography.bodySmall)
            CommandCard(view.heading) {
                Text("Here’s what I’d line up")
                for (step in view.steps) {
                    Text("○ ${step.label}")
                    for (lesson in step.lessons) Text(lesson, style = MaterialTheme.typography.bodySmall)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = onKeepPlan) { Text("Keep this plan") }
                    TextButton(onClick = onSetDates) { Text("Set the dates") }
                    TextButton(onClick = onDrop) { Text("Drop this trip") }
                }
                Text(view.footer, style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}
