package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screen over ColleaguePageRules.kt. Work side only.
// "Draft a note" opens a draft for Taylor to read and send himself.

@Composable
internal fun ColleaguePageContent(
    response: ColleaguePageResponse?,
    colleagueId: String,
    onDraftNote: (String) -> Unit,
    onTellPunch: (String) -> Unit,
    onOpenCompany: (String) -> Unit,
    onOpenInvestor: (String) -> Unit,
) {
    val view = response?.let { colleaguePageView(it, colleagueId) }
    if (view == null) {
        Text("This colleague’s page is unavailable right now.")
        return
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(view.label, style = MaterialTheme.typography.labelMedium)
        Text(view.name, style = MaterialTheme.typography.headlineSmall)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { onDraftNote(view.id) }) { Text("Draft a note") }
            TextButton(onClick = { onTellPunch(view.id) }) { Text("Tell Punch something") }
        }
        CommandCard(view.companiesTitle) {
            if (view.companies.isEmpty()) Text("None on the firm’s list.", style = MaterialTheme.typography.bodySmall)
            for (company in view.companies) {
                TextButton(onClick = { onOpenCompany(company.id) }) { Text(company.name) }
                if (company.headline.isNotBlank()) Text(company.headline, style = MaterialTheme.typography.bodySmall)
            }
        }
        CommandCard(view.knowsTitle) {
            view.knowsEmpty?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
            for (investor in view.knows) {
                TextButton(onClick = { onOpenInvestor(investor.id) }) { Text(investor.name) }
                Text(colleagueInvestorLine(investor), style = MaterialTheme.typography.bodySmall)
            }
            Text(view.knowsHint, style = MaterialTheme.typography.bodySmall)
        }
        if (view.notes.isNotEmpty()) CommandCard("Your notes") { for (note in view.notes) Text(note) }
    }
}
