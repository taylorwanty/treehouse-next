package com.taylorwanty.treehouse.preview

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.PreviewActivity
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. The one screen of Treehouse Preview: a plain list of every drafted
// screen. Tapping a line opens that draft's own @Preview, with the prototype's made-up data,
// through the Compose tooling's PreviewActivity. Nothing here reads a file, an account or the
// network, and the app has no network permission.

/** What PreviewActivity reads to know which preview to draw: "package.FileKt.functionName". */
internal const val PREVIEW_TARGET_KEY = "composable"

internal const val PREVIEW_APP_NOTE = "Made-up data. Not connected to anything."

/** One line of the list: a group heading, or a preview under it. */
internal sealed interface PreviewLine {
    data class Heading(val group: String) : PreviewLine
    data class Screen(val entry: PreviewEntry) : PreviewLine
}

/** The entries in the order given, with a heading wherever the group changes. */
internal fun previewLines(entries: List<PreviewEntry>): List<PreviewLine> {
    val lines = mutableListOf<PreviewLine>()
    var group: String? = null
    for (entry in entries) {
        if (entry.group != group) {
            group = entry.group
            lines.add(PreviewLine.Heading(entry.group))
        }
        lines.add(PreviewLine.Screen(entry))
    }
    return lines
}

class PreviewListActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            PreviewList(previewLines(PREVIEW_ENTRIES)) { entry ->
                startActivity(Intent(this@PreviewListActivity, PreviewActivity::class.java).putExtra(PREVIEW_TARGET_KEY, entry.target))
            }
        }
    }
}

@Composable
private fun PreviewList(lines: List<PreviewLine>, onOpen: (PreviewEntry) -> Unit) {
    LazyColumn(
        Modifier
            .fillMaxSize()
            .background(TreehouseTokens.Colors.page)
            .systemBarsPadding()
            .padding(horizontal = TreehouseTokens.Space.s14),
    ) {
        item {
            Column(Modifier.padding(top = TreehouseTokens.Space.s8, bottom = TreehouseTokens.Space.s12)) {
                Text("Treehouse Preview", style = TreehouseTokens.Type.title, color = TreehouseTokens.Colors.ink)
                Text(PREVIEW_APP_NOTE, style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.dim)
            }
        }
        items(lines) { line ->
            when (line) {
                is PreviewLine.Heading -> Text(
                    line.group,
                    style = TreehouseTokens.Type.label,
                    color = TreehouseTokens.Colors.sage,
                    modifier = Modifier.padding(top = TreehouseTokens.Space.s14, bottom = TreehouseTokens.Space.s4),
                )
                is PreviewLine.Screen -> Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(min = TreehouseTokens.Sizes.row)
                        .clickable { onOpen(line.entry) },
                    contentAlignment = Alignment.CenterStart,
                ) {
                    Text(line.entry.title, style = TreehouseTokens.Type.button, color = TreehouseTokens.Colors.ink)
                }
            }
        }
    }
}
