package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. The Morning Briefing sheet (design/screens/04) and the
// heads-up note sheet (06), laid out as the prototype lays them out. Thin
// screens over BriefingMatchRules.kt. Work side only. Nothing is fetched and
// nothing leaves the phone from here: every tap goes back to the caller.
// The story sheet itself (05) belongs to the News match pass; its filled
// button takes its words from storyNoteButton().

@Composable
internal fun BriefingMatchContent(
    view: BriefingMatchView?,
    onOpenCompany: (companyId: String) -> Unit,
    onOpenStory: (storyId: String) -> Unit,
    onAddProspect: (companyId: String) -> Unit,
    onClose: () -> Unit,
) {
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(topStart = TreehouseTokens.Radius.sheet, topEnd = TreehouseTokens.Radius.sheet)).background(TreehouseTokens.Colors.sheet).padding(TreehouseTokens.Space.s18)) {
        if (view == null) {
            Text(BRIEFING_MATCH_TITLE, style = PrototypeText.sheetTitle)
            Text("The Briefing is unavailable right now.", style = PrototypeText.small)
        } else {
            Text(view.dayLine, style = PrototypeText.label, color = TreehouseTokens.Colors.work)
            Text(view.title, style = PrototypeText.sheetTitle)
            for (part in view.parts) {
                Text(part.group.label, style = PrototypeText.label, modifier = Modifier.padding(top = TreehouseTokens.Space.s12))
                for (line in part.lines) {
                    val funded = part.group == BriefingMatchGroup.FUNDED
                    BriefingMatchRowLine(
                        line, opens = !funded,
                        onClick = { if (funded) onOpenCompany(line.opens) else onOpenStory(line.opens) },
                        onAdd = { onAddProspect(line.opens) },
                    )
                }
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            TextButton(onClick = onClose) { Text("Close", color = TreehouseTokens.Colors.green) }
        }
    }
}

/** One line of the sheet. The sheet draws no divider between lines, unlike a card on Home. */
@Composable
private fun BriefingMatchRowLine(line: BriefingMatchLine, opens: Boolean, onClick: () -> Unit, onAdd: () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(vertical = TreehouseTokens.Space.s11), horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
        Column(Modifier.weight(1f).clickable(onClick = onClick)) {
            Text(line.title, style = PrototypeText.rowTitle)
            line.sub?.let { Text(it, style = PrototypeText.small) }
        }
        when {
            line.chip != null -> PrototypeTag(line.chip)
            line.add -> Button(onClick = onAdd) { Text(BRIEFING_MATCH_ADD) }
            opens -> Text("›", style = PrototypeText.h2, color = TreehouseTokens.Colors.dim)
        }
    }
}

/**
 * The note sheet. He edits the draft and copies it. The prototype also shows a second button that would mail the draft
 * to his own work address, and a microphone beside the box; neither is drawn here (see ASSUMPTIONS.md, "Home and
 * Briefing match pass"), because a build session writes nothing that sends.
 */
@Composable
internal fun HeadsUpNoteContent(note: HeadsUpNote?, text: String, onTextChange: (String) -> Unit, onCopy: (String) -> Unit, onClose: () -> Unit) {
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(topStart = TreehouseTokens.Radius.sheet, topEnd = TreehouseTokens.Radius.sheet)).background(TreehouseTokens.Colors.sheet).padding(TreehouseTokens.Space.s18), verticalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
        if (note == null) {
            Text("This note is unavailable right now.", style = PrototypeText.small)
        } else {
            Text(note.title, style = PrototypeText.sheetTitle)
            OutlinedTextField(value = text, onValueChange = onTextChange, minLines = 6, shape = RoundedCornerShape(TreehouseTokens.Radius.field), modifier = Modifier.fillMaxWidth())
            Button(onClick = { onCopy(text) }) { Text("Copy") }
            Text(note.footer, style = PrototypeText.small)
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            TextButton(onClick = onClose) { Text("Close", color = TreehouseTokens.Colors.green) }
        }
    }
}

// Previews with the prototype's made-up data.

@Preview(name = "Morning Briefing (04)", widthDp = 412)
@Composable
private fun BriefingMatchPreview() {
    val reply = BriefingMatchResponse(
        "2026-12-24", "work", "punch", true, true,
        listOf(
            BriefingMatchSection("funded", "Funded companies", listOf(
                BriefingMatchRow(companyId = "harbor", name = "Harbor Robotics", line = "$18M Series A · Led by Tidewater Ventures"),
                BriefingMatchRow(companyId = "lattice", name = "Lattice Forge", line = "$6M seed · Led by Keel Seed Fund"),
            )),
            BriefingMatchSection("portfolio", "Your portfolio", listOf(
                BriefingMatchRow(id = "n7", title = "Kestrel Optics wins a $12M Air Force contract", source = "Google News alert"),
                BriefingMatchRow(id = "n8", title = "Nimbus Farms’ finance chief is leaving", source = "Google News alert"),
                BriefingMatchRow(id = "n9", title = "Marlow Systems cuts a fifth of its staff", source = "Google News alert"),
            )),
            BriefingMatchSection("other", "Other stories", listOf(
                BriefingMatchRow(id = "n5", title = "Navy opens $40M call for autonomous inspection", source = "Defense newsletter"),
            )),
        ),
        "Read",
    )
    BriefingMatchContent(briefingMatchView(reply, "2026-12-24", setOf("harbor", "lattice")), {}, {}, {}, {})
}

@Preview(name = "Heads-up note (06)", widthDp = 412)
@Composable
private fun HeadsUpNotePreview() {
    val note = headsUpNote("Dana Whitfield", "Marlow Systems cuts a fifth of its staff", "Google News alert")
    HeadsUpNoteContent(note, note?.text.orEmpty(), {}, {}, {})
}
