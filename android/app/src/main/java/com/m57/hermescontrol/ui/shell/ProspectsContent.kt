package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.Column
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier

// Draft, not compiled. Prospects and All fundings, matched on Dec 24 to
// design/screens/30-prospects.png. Work side only. The list comes from
// prospects_auto.py through Punch's reader; this file reads nothing itself.
// The Dec 18 app already has ProfessionalProspectsContent: this is the new look
// for the same list, and Punch decides whether it replaces or restyles that one.
// "Add" hands the tap back to the caller, who saves it.

internal data class FundingRow(
    val id: String,
    val name: String,
    val round: String,
    val leadInvestor: String,
    val prospect: ProspectMark,
    /** "today" in the prototype. Empty when the day is not known. */
    val addedOn: String,
    /** False for a round outside the funded company pages (a new fund, a late round): the row then does not open. */
    val hasPage: Boolean,
)

@Composable
internal fun ProspectsContent(
    rows: List<FundingRow>?,
    updated: String,
    onBack: (() -> Unit)?,
    onOpenCompany: (String) -> Unit,
    onAdd: (String) -> Unit,
    startOnAllFundings: Boolean = false,
) {
    var showAll by remember { mutableStateOf(startOnAllFundings) }
    DealsPage {
        DealsPageHead(if (updated.isBlank()) "Prospects" else "Prospects · $updated", "Prospects", onBack)
        DealsSeg("Prospects", "All fundings", showAll) { showAll = it }
        if (rows == null) {
            DealsDim("Prospects are unavailable right now.")
        } else if (showAll) {
            DealsCard(null) {
                rows.forEachIndexed { index, row ->
                    DealsRow(divider = index > 0, onClick = if (row.hasPage) ({ onOpenCompany(row.id) }) else null) {
                        Column(Modifier.weight(1f)) {
                            DealsBody(row.name, strong = true)
                            DealsDim(fundingRowLine(row.round, row.leadInvestor))
                        }
                        if (row.prospect == ProspectMark.NOT_A_PROSPECT) DealsLineButton("Add") { onAdd(row.id) } else DealsTag("In Prospects")
                    }
                }
            }
            DealsDim("Every round and new fund is recorded here, even outside your area. Only good fits become Prospects.")
        } else {
            val mine = rows.filter { it.prospect != ProspectMark.NOT_A_PROSPECT }
            DealsCard(null) {
                if (mine.isEmpty()) DealsDim("Nothing here yet.")
                mine.forEachIndexed { index, row ->
                    val line = prospectRowLine(row.prospect, row.addedOn, row.round).orEmpty()
                    if (row.hasPage) {
                        DealsLinkRow(row.name, line, divider = index > 0) { onOpenCompany(row.id) }
                    } else {
                        DealsRow(divider = index > 0, onClick = null) {
                            Column(Modifier.weight(1f)) {
                                DealsBody(row.name, strong = true)
                                DealsDim(line)
                            }
                        }
                    }
                }
            }
            DealsDim("Punch adds West Coast companies from pre-seed to Series D by himself. You can remove any of them.")
        }
    }
}
