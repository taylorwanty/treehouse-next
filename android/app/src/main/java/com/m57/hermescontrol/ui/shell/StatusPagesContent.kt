package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. The status menu, Routines, Usage, Connections, the
// reconnect sheet and the offline banner, laid out as the prototype lays them
// out (design/screens/13, 17 to 19 and 43). Thin screens over
// StatusPagesRules.kt. Every colour and size is from TreehouseTokens. Nothing
// is fetched and every tap goes back to the caller.

/** A bottom sheet as the prototype draws one: its title, its body, and Close at the bottom right. Every sheet uses this. */
@Composable
internal fun PrototypeSheet(title: String, help: String? = null, onClose: () -> Unit, content: @Composable ColumnScope.() -> Unit) {
    val top = RoundedCornerShape(topStart = TreehouseTokens.Radius.sheet, topEnd = TreehouseTokens.Radius.sheet)
    Column(
        Modifier.fillMaxWidth().clip(top).background(TreehouseTokens.Colors.sheet)
            .padding(start = TreehouseTokens.Space.s18, end = TreehouseTokens.Space.s18, top = TreehouseTokens.Space.s18, bottom = TreehouseTokens.Space.s24),
    ) {
        Text(title, style = PrototypeText.sheetTitle, modifier = Modifier.padding(bottom = TreehouseTokens.Space.s6))
        if (help != null) Text(help, style = PrototypeText.small)
        content()
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
            TextButton(onClick = onClose) { Text(SHEET_CLOSE, color = TreehouseTokens.Colors.green) }
        }
    }
}

/** One line of a sheet. A sheet draws no divider between lines, unlike a card. */
@Composable
internal fun PrototypeSheetRow(
    title: String,
    line: String?,
    gold: Boolean = false,
    onClick: (() -> Unit)? = null,
    trail: @Composable () -> Unit = {},
) {
    var modifier = Modifier.fillMaxWidth().heightIn(min = TreehouseTokens.Sizes.row)
    if (onClick != null) modifier = modifier.clickable(onClick = onClick)
    Row(
        modifier.padding(vertical = TreehouseTokens.Space.s11),
        horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(title, style = PrototypeText.rowTitle)
            if (line != null) Text(line, style = PrototypeText.small, color = if (gold) TreehouseTokens.Colors.gold else TreehouseTokens.Colors.dim)
        }
        trail()
        if (onClick != null) Text("›", style = PrototypeText.h2, color = TreehouseTokens.Colors.dim)
    }
}

@Composable
internal fun StatusMenuContent(
    macLine: String,
    macOnline: Boolean,
    rows: List<Pair<StatusPage, String?>>,
    onOpen: (StatusPage) -> Unit,
    onClose: () -> Unit,
) {
    PrototypeSheet(STATUS_MENU_TITLE, onClose = onClose) {
        PrototypeSheetRow("Mac", macLine, gold = !macOnline)
        PrototypeSheetRow("Punch and Caesar", agentsStatusLine(macOnline))
        for ((page, line) in rows) PrototypeSheetRow(page.label, line, onClick = { onOpen(page) })
    }
}

/** Routines and Connections: the same sheet, with what happened or a Reconnect button at the right. */
@Composable
internal fun StatusSheetContent(view: StatusSheetView?, title: String, onReconnect: (StatusLine) -> Unit, onClose: () -> Unit) {
    PrototypeSheet(view?.title ?: title, view?.help, onClose) {
        if (view == null) {
            Text("Not known right now", style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s12))
            return@PrototypeSheet
        }
        for (item in view.lines) {
            PrototypeSheetRow(item.name, item.line, gold = item.attention && item.right == null, trail = {
                item.right?.let { Text(it, style = PrototypeText.small, color = if (item.attention) TreehouseTokens.Colors.gold else TreehouseTokens.Colors.dim) }
                if (item.reconnect) Button(onClick = { onReconnect(item) }) { Text(RECONNECT_BUTTON) }
            })
        }
    }
}

/** Usage: a line above each plan, its name, its line, and a bar where a number was read. */
@Composable
internal fun UsageSheetContent(view: StatusSheetView?, onClose: () -> Unit) {
    PrototypeSheet(view?.title ?: USAGE_TITLE, view?.help, onClose) {
        if (view == null) {
            Text("Not known right now", style = PrototypeText.small, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s12))
            return@PrototypeSheet
        }
        for (item in view.lines) {
            Box(Modifier.fillMaxWidth().height(TreehouseTokens.Sizes.border).background(TreehouseTokens.Colors.line))
            Column(Modifier.fillMaxWidth().padding(vertical = TreehouseTokens.Space.s12)) {
                Text(item.name, style = PrototypeText.rowTitle)
                Text(item.line, style = PrototypeText.small)
                item.bar?.let { bar ->
                    val shape = RoundedCornerShape(TreehouseTokens.Radius.bar)
                    Box(Modifier.padding(top = TreehouseTokens.Space.s8).fillMaxWidth().height(TreehouseTokens.Sizes.barHeight).clip(shape).background(TreehouseTokens.Colors.well)) {
                        Box(Modifier.fillMaxWidth(bar / 100f).height(TreehouseTokens.Sizes.barHeight).background(TreehouseTokens.Colors.green))
                    }
                }
            }
        }
    }
}

@Composable
internal fun ReconnectSheetContent(name: String, onSignedIn: () -> Unit, onClose: () -> Unit) {
    PrototypeSheet(reconnectTitle(name) ?: RECONNECT_BUTTON, onClose = onClose) {
        Text(RECONNECT_BODY, style = PrototypeText.body)
        Button(onClick = onSignedIn, modifier = Modifier.fillMaxWidth().padding(top = TreehouseTokens.Space.s14)) { Text(RECONNECT_DONE) }
    }
}

/** The banner under the top bar. Drawn only while the Mac cannot be reached. */
@Composable
internal fun OfflineBannerContent(online: Boolean, since: String?) {
    val line = offlineBannerLine(online, since) ?: return
    Text(
        line,
        style = TreehouseTokens.Type.small,
        color = TreehouseTokens.Colors.onOffline,
        modifier = Modifier.fillMaxWidth().background(TreehouseTokens.Colors.offline).padding(horizontal = TreehouseTokens.Space.s16, vertical = TreehouseTokens.Space.s9),
    )
}

// Previews with the prototype's made-up data.

@Preview(name = "Status menu (13)", widthDp = 412)
@Composable
private fun StatusMenuPreview() {
    val rows = statusMenuRows("4 open · 1 waiting on you", "6 scheduled · 1 missed last night", "Punch has used 62% of this week", "1 needs reconnecting")
    StatusMenuContent(macStatusLine(true, null, 0, null), true, rows, {}, {})
}

@Preview(name = "Routines (17)", widthDp = 412)
@Composable
private fun RoutinesPreview() {
    val rows = listOf(
        RoutineRow("r1", "Morning Briefing", "Weekdays 6:10 AM", "ran", "Ran today"),
        RoutineRow("r2", "The Economist, World in Brief", "Daily 6:30 AM", "ran", "Ran today"),
        RoutineRow("r3", "Fundstrat summary", "Weekdays 7:00 AM", "ran", "Ran today"),
        RoutineRow("r4", "Headline check", "7 AM and 1 PM", "ran", "Ran at 1:00 PM"),
        RoutineRow("r5", "Portfolio news alerts", "Every morning", "ran", "Ran today"),
        RoutineRow("r6", "Vault backup", "Nightly", "missed", "Missed last night", true),
    )
    StatusSheetContent(routinesView(RoutinesResponse(rows, 6, 1, 0, "6 scheduled · 1 missed last night", true)), ROUTINES_TITLE, {}, {})
}

@Preview(name = "Usage (18)", widthDp = 412)
@Composable
private fun UsagePreview() {
    val rows = listOf(
        UsageRow("u1", "Punch", 62, 62, "62% of this week · resets Monday", "agent"),
        UsageRow("u2", "Caesar", 31, 31, "31% of this week · resets Monday", "agent"),
        UsageRow("u3", "Mo", 18, 18, "18% of today’s limit", "agent"),
        UsageRow("u4", "Your Claude chats", null, null, "Reported by you, not read automatically", "you"),
    )
    UsageSheetContent(usageView(UsageResponse(rows, "Punch has used 62% of this week")), {})
}

@Preview(name = "Connections (19)", widthDp = 412)
@Composable
private fun ConnectionsPreview() {
    val rows = listOf(
        ConnectionRow("c1", "Newsletters", "live", "working", "Working, 8:10 AM today"),
        ConnectionRow("c2", "Personal calendar", "live", "working", "Working, 9:00 AM today"),
        ConnectionRow("c3", "LinkedIn", "web_signin", "not_working", "Signed out. Last worked Nov 13", true, true),
        ConnectionRow("c4", "Work calendar", "copy", "working", "Weekly copy. Last one Friday"),
        ConnectionRow("c5", "Whoop", "file", "working", "File you download. Last one Dec 24"),
        ConnectionRow("c6", "F45", "live", "not_set_up", "Not set up yet"),
        ConnectionRow("c7", "Bank and brokerage", "live", "later", "Later, read-only"),
    )
    StatusSheetContent(connectionsView(ConnectionsResponse(rows, 1, 0, "1 needs reconnecting")), CONNECTIONS_TITLE, {}, {})
}

@Preview(name = "Offline banner (43)", widthDp = 412)
@Composable
private fun OfflineBannerPreview() {
    OfflineBannerContent(false, "12:06 PM")
}
