package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

// Draft, not compiled. The "Best way in" card for a funded company's page,
// matched to design/screens/07-funded-company-best-way-in.png on Dec 24.
// Work side only. A button only opens a page or a draft for Taylor: nothing is sent.

@Composable
internal fun BestWayInCard(paths: List<IntroPath>?, onOpenPerson: (IntroPathRow) -> Unit, onDraft: (IntroPathRow) -> Unit) {
    val rows = paths?.let { bestWayIn(it) } ?: return
    DealsCard("Best way in") {
        if (rows.isEmpty()) Box(Modifier.padding(top = 4.dp, bottom = 10.dp)) { DealsDim(NO_WAY_IN) }
        for (row in rows) {
            DealsDivider()
            // The prototype gives each path 12px above and below its dividing line.
            Column(Modifier.padding(vertical = 12.dp)) {
                if (row.confirmed) DealsTag(row.badge) else DealsWarn(row.badge)
                Box(Modifier.padding(top = 8.dp, bottom = 2.dp)) { DealsBody(row.sentence) }
                DealsDim(row.sourceLine)
                Box(Modifier.padding(top = 10.dp)) {
                    BestWayInButtons(row, onOpenPerson, onDraft)
                }
            }
        }
    }
}

@Composable
private fun BestWayInButtons(row: IntroPathRow, onOpenPerson: (IntroPathRow) -> Unit, onDraft: (IntroPathRow) -> Unit) {
    DealsActsTight {
        openPersonLabel(row)?.let { label -> DealsLineButton(label) { onOpenPerson(row) } }
        DealsLineButton(row.actionLabel) { onDraft(row) }
    }
}
