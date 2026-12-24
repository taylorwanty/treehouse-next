package com.m57.hermescontrol.ui.shell

import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. The "Best way in" card for a funded company's page.
// Work side only. A button only opens a draft for Taylor: nothing is sent.

@Composable
internal fun BestWayInCard(paths: List<IntroPath>?, onDraft: (IntroPathRow) -> Unit) {
    val rows = paths?.let { bestWayIn(it) } ?: return
    CommandCard("Best way in") {
        if (rows.isEmpty()) Text(NO_WAY_IN, style = MaterialTheme.typography.bodySmall)
        for (row in rows) {
            HorizontalDivider()
            Text(row.badge, style = MaterialTheme.typography.labelMedium,
                color = if (row.confirmed) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.tertiary)
            Text(row.sentence)
            Text(row.sourceLine, style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = { onDraft(row) }) { Text(row.actionLabel) }
        }
    }
}
