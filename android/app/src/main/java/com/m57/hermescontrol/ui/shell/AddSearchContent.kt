package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. The "+" sheet and the search sheet, laid out as the
// prototype lays out its sheets (design/screens/11 and 12). Thin screens over
// AddSearchRules.kt. Every colour and size is from TreehouseTokens. A tap on a
// choice or a result goes back to the caller; nothing is saved or searched here.

@Composable
internal fun AddSheetContent(mode: V83ShellMode, onChoose: (choice: AddChoice, agent: AgentRoute?) -> Unit, onClose: () -> Unit) {
    PrototypeSheet(ADD_SHEET_TITLE, onClose = onClose) {
        Text(addSheetLine(mode), style = PrototypeText.label, modifier = Modifier.padding(top = TreehouseTokens.Space.s8))
        for (choice in addChoices(mode)) {
            PrototypeSheetRow(choice.label, choice.help, onClick = { onChoose(choice, addChoiceAgent(choice, mode)) })
        }
    }
}

@Composable
internal fun SearchSheetContent(
    typed: String,
    onType: (String) -> Unit,
    reply: SearchMatchResponse?,
    mode: V83ShellMode,
    onOpen: (SearchMatchRow) -> Unit,
    onClose: () -> Unit,
) {
    PrototypeSheet(SEARCH_SHEET_TITLE, onClose = onClose) {
        OutlinedTextField(
            value = typed,
            onValueChange = onType,
            singleLine = true,
            placeholder = { Text(SEARCH_SHEET_HINT, style = PrototypeText.body, color = TreehouseTokens.Colors.dim) },
            shape = RoundedCornerShape(TreehouseTokens.Radius.field),
            modifier = Modifier.fillMaxWidth(),
        )
        if (typed.isBlank()) return@PrototypeSheet
        val view = reply?.let { searchMatchView(it, mode, typed) }
        if (view == null) {
            Text("Search unavailable", style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s12))
            return@PrototypeSheet
        }
        for (row in view.rows) PrototypeSheetRow(row.title, row.detail, onClick = { onOpen(row) })
        view.message?.let { Text(it, style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s12)) }
    }
}

// Previews. The "+" sheet shows Taylor's six choices, so it differs from picture 11 on purpose.

@Preview(name = "Add sheet, All (11)", widthDp = 412)
@Composable
private fun AddSheetAllPreview() {
    AddSheetContent(V83ShellMode.ALL, { _, _ -> }, {})
}

@Preview(name = "Add sheet, Work (11)", widthDp = 412)
@Composable
private fun AddSheetWorkPreview() {
    AddSheetContent(V83ShellMode.WORK, { _, _ -> }, {})
}

@Preview(name = "Add sheet, Personal (11)", widthDp = 412)
@Composable
private fun AddSheetPersonalPreview() {
    AddSheetContent(V83ShellMode.PERSONAL, { _, _ -> }, {})
}

@Preview(name = "Search, empty (12)", widthDp = 412)
@Composable
private fun SearchEmptyPreview() {
    SearchSheetContent("", {}, null, V83ShellMode.ALL, {}, {})
}

@Preview(name = "Search, with results (12)", widthDp = 412)
@Composable
private fun SearchResultsPreview() {
    val reply = SearchMatchResponse(
        "all", "kestrel", listOf("work", "personal"),
        listOf(
            SearchMatchItem("work", "story", "n7", "Kestrel Optics wins a $12M Air Force contract", "Portfolio", "story:n7"),
            SearchMatchItem("work", "deal", "kestrel", "Kestrel Optics, growth loan", "Intro call", "deal:kestrel"),
        ),
    )
    SearchSheetContent("kestrel", {}, reply, V83ShellMode.ALL, {}, {})
}
