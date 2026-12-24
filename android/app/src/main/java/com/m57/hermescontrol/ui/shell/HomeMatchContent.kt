package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Home laid out as the Dec 24 prototype lays it out:
// the same order, words, spacing and colours as design/screens/01 to 03, 41
// and 42. Thin screen over HomeMatchRules.kt. It fetches nothing and every tap
// goes back to the caller. Every colour, size and text style comes from
// TreehouseTokens (design/TOKENS.md), so the look does not depend on the app's
// theme and there is one list of values. No number is written here.

/** The prototype's text styles, each with the colour the prototype draws it in. Sizes and weights are the tokens'. */
internal object PrototypeText {
    val h1 = TreehouseTokens.Type.title.copy(color = TreehouseTokens.Colors.ink)
    val h2 = TreehouseTokens.Type.cardTitle.copy(color = TreehouseTokens.Colors.ink)
    val sheetTitle = TreehouseTokens.Type.sheetTitle.copy(color = TreehouseTokens.Colors.ink)
    val body = TreehouseTokens.Type.body.copy(color = TreehouseTokens.Colors.ink)
    val rowTitle = TreehouseTokens.Type.button.copy(color = TreehouseTokens.Colors.ink)
    val small = TreehouseTokens.Type.small.copy(color = TreehouseTokens.Colors.dim)
    val label = TreehouseTokens.Type.label.copy(color = TreehouseTokens.Colors.sage)
    val tag = TreehouseTokens.Type.caption.copy(color = TreehouseTokens.Colors.page)
}

@Composable
internal fun PrototypeCard(outline: Color? = null, onClick: (() -> Unit)? = null, content: @Composable ColumnScope.() -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.card)
    var modifier = Modifier.fillMaxWidth().clip(shape).background(TreehouseTokens.Colors.card)
    if (outline != null) modifier = modifier.border(BorderStroke(TreehouseTokens.Sizes.border, outline), shape)
    if (onClick != null) modifier = modifier.clickable(onClick = onClick)
    Column(modifier.padding(horizontal = TreehouseTokens.Space.s16, vertical = TreehouseTokens.Space.s14), content = content)
}

/** A card's heading with its button at the right, as the prototype's ".row" does it. */
@Composable
internal fun PrototypeCardHead(title: String, action: String? = null, outlined: Boolean = false, onAction: () -> Unit = {}) {
    Row(Modifier.fillMaxWidth().heightIn(min = TreehouseTokens.Sizes.touch), verticalAlignment = Alignment.CenterVertically) {
        Text(title, style = PrototypeText.h2, modifier = Modifier.weight(1f))
        if (action != null) {
            if (outlined) {
                Button(onClick = onAction) { Text(action) }
            } else {
                TextButton(onClick = onAction) { Text(action, color = TreehouseTokens.Colors.green) }
            }
        }
    }
}

/** One row inside a card: a line above it, a title, a dim line, an optional gold line, and a chevron when it opens. */
@Composable
internal fun PrototypeRow(
    title: String,
    line: String? = null,
    over: String? = null,
    gold: String? = null,
    second: String? = null,
    lineColor: Color = TreehouseTokens.Colors.dim,
    opens: Boolean = true,
    onClick: () -> Unit = {},
    lead: @Composable () -> Unit = {},
    trail: @Composable () -> Unit = {},
) {
    HorizontalDivider(color = TreehouseTokens.Colors.line, thickness = TreehouseTokens.Sizes.border)
    var modifier = Modifier.fillMaxWidth().heightIn(min = TreehouseTokens.Sizes.row)
    if (opens) modifier = modifier.clickable(onClick = onClick)
    Row(
        modifier.padding(vertical = TreehouseTokens.Space.s11),
        horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        lead()
        Column(Modifier.weight(1f)) {
            if (over != null) Text(over, style = PrototypeText.small)
            Text(title, style = PrototypeText.rowTitle)
            if (line != null) Text(line, style = PrototypeText.small, color = lineColor)
            if (gold != null) Text(gold, style = PrototypeText.small, color = TreehouseTokens.Colors.gold)
            if (second != null) Text(second, style = PrototypeText.small)
        }
        trail()
        if (opens) Text("›", style = PrototypeText.h2, color = TreehouseTokens.Colors.dim)
    }
}

@Composable
private fun TaskBox(done: Boolean) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.check)
    Box(
        Modifier.size(TreehouseTokens.Sizes.checkBox).clip(shape)
            .background(if (done) TreehouseTokens.Colors.green else Color.Transparent)
            .border(BorderStroke(TreehouseTokens.Sizes.borderStrong, if (done) TreehouseTokens.Colors.green else TreehouseTokens.Colors.dim), shape),
        contentAlignment = Alignment.Center,
    ) { if (done) Text("✓", color = TreehouseTokens.Colors.page) }
}

@Composable
internal fun PrototypeTag(text: String) {
    Text(
        text,
        style = PrototypeText.tag,
        modifier = Modifier.clip(RoundedCornerShape(TreehouseTokens.Radius.tag)).background(TreehouseTokens.Colors.sage).padding(horizontal = TreehouseTokens.Space.s9, vertical = TreehouseTokens.Space.s2),
    )
}

@Composable
internal fun HomeMatchContent(
    view: HomeMatchView?,
    mode: V83ShellMode,
    data: HomeMatchData,
    onOpen: (kind: HomeMatchKind, id: String) -> Unit,
    onAction: (HomeMatchKind) -> Unit,
    onToggleTask: (HomeMatchTask) -> Unit,
    onAddProspect: (HomeMatchFunded) -> Unit,
    onNudge: (view: Boolean) -> Unit,
) {
    Column(
        Modifier.fillMaxWidth().background(TreehouseTokens.Colors.page).padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s8),
        verticalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s10),
    ) {
        Column {
            Text(data.dayLine, style = PrototypeText.label)
            Text(view?.greeting ?: "Home", style = PrototypeText.h1, modifier = Modifier.padding(top = TreehouseTokens.Space.s2, bottom = TreehouseTokens.Space.s4))
        }
        if (view == null) {
            Text("Home is unavailable right now.", style = PrototypeText.small)
            return@Column
        }
        for (card in view.cards) {
            val title = card.title
            val action = homeMatchAction(card.kind, data.needYou)
            when (card.kind) {
                HomeMatchKind.HEADLINE -> data.headline?.let { headline ->
                    PrototypeCard(outline = TreehouseTokens.Colors.gold, onClick = { onOpen(card.kind, view.headline.orEmpty()) }) {
                        homeHeadlineKicker(card.confirmed, headline.source, headline.time)?.let { Text(it, style = PrototypeText.small, color = TreehouseTokens.Colors.gold) }
                        Text(headline.title, style = PrototypeText.h2, modifier = Modifier.padding(vertical = TreehouseTokens.Space.s4))
                        Text(HOME_MATCH_HEADLINE_HELP, style = PrototypeText.small)
                    }
                }
                HomeMatchKind.BRIEFING -> PrototypeCard {
                    Row(Modifier.fillMaxWidth().heightIn(min = TreehouseTokens.Sizes.touch).clickable { onAction(card.kind) }, verticalAlignment = Alignment.CenterVertically) {
                        Text(title.orEmpty(), style = PrototypeText.h2, modifier = Modifier.weight(1f))
                        data.briefingLine?.let { Text(it, style = PrototypeText.small) }
                        Text("›", style = PrototypeText.h2, color = TreehouseTokens.Colors.dim, modifier = Modifier.padding(start = TreehouseTokens.Space.s12))
                    }
                    for (company in data.funded.take(BRIEFING_MATCH_HOME_FUNDED)) {
                        PrototypeRow(company.name, company.line, opens = false, trail = {
                            if (company.inProspects) {
                                PrototypeTag(BRIEFING_MATCH_IN_PROSPECTS)
                            } else {
                                Button(onClick = { onAddProspect(company) }) { Text(BRIEFING_MATCH_ADD) }
                            }
                        })
                    }
                    data.portfolioLine?.let { PrototypeRow(BRIEFING_MATCH_PORTFOLIO_ROW, it, onClick = { onOpen(card.kind, "portfolio") }) }
                }
                HomeMatchKind.TASKS -> PrototypeCard {
                    Text(title.orEmpty(), style = PrototypeText.h2, modifier = Modifier.padding(bottom = TreehouseTokens.Space.s4))
                    for (task in data.tasks.take(3)) {
                        PrototypeRow(
                            task.title, task.due,
                            lineColor = if (task.overdue && !task.done) TreehouseTokens.Colors.red else TreehouseTokens.Colors.dim,
                            opens = false, lead = { Box(Modifier.clickable { onToggleTask(task) }) { TaskBox(task.done) } },
                        )
                    }
                    homeDealsLine(data.needYou, mode)?.let { PrototypeRow(it, onClick = { onAction(HomeMatchKind.DEALS) }) }
                    if (homeBriefingReminderShown(view.band, mode, data.briefingRead)) {
                        PrototypeRow(BRIEFING_MATCH_TITLE, gold = data.briefingReminder, onClick = { onAction(HomeMatchKind.BRIEFING) })
                    }
                }
                HomeMatchKind.TODAY, HomeMatchKind.NEXT -> PrototypeCard {
                    PrototypeCardHead(title.orEmpty(), action) { onAction(card.kind) }
                    for (meeting in data.meetings) {
                        PrototypeRow(meeting.title, homeMeetingLine(meeting.who, meeting.toRaise), over = meeting.time, opens = meeting.opens, onClick = { onOpen(card.kind, meeting.id) })
                    }
                    if (data.workCalendarNote && mode != V83ShellMode.PERSONAL) {
                        Text(HOME_MATCH_COPIED_NOTE, style = PrototypeText.small, modifier = Modifier.padding(top = TreehouseTokens.Space.s6))
                    }
                }
                HomeMatchKind.RETURNING -> PrototypeCard {
                    Text(title.orEmpty(), style = PrototypeText.h2, modifier = Modifier.padding(bottom = TreehouseTokens.Space.s4))
                    for (item in data.returning.filter { it.id in card.returning }) {
                        PrototypeRow(item.title, gold = item.gold, onClick = { onOpen(card.kind, item.id) })
                    }
                    data.tally?.let { Text(it, style = PrototypeText.body, modifier = Modifier.padding(top = TreehouseTokens.Space.s8)) }
                }
                HomeMatchKind.TOMORROW -> PrototypeCard {
                    PrototypeCardHead(title.orEmpty(), action, outlined = true) { onAction(card.kind) }
                    Text(data.tomorrow.joinToString(", ").ifEmpty { HOME_MATCH_TOMORROW_EMPTY }, style = PrototypeText.small)
                    if (mode != V83ShellMode.WORK) {
                        data.tomorrowNote?.let { Text(it, style = PrototypeText.small, color = TreehouseTokens.Colors.gold, modifier = Modifier.padding(top = TreehouseTokens.Space.s6)) }
                    }
                }
                HomeMatchKind.NUDGE -> PrototypeCard {
                    Text(AgentRoute.CAESAR.label, style = PrototypeText.label, color = TreehouseTokens.Colors.personal)
                    Text(data.nudgeTitle.orEmpty(), style = PrototypeText.h2)
                    data.nudgeBody?.let { Text(it, style = PrototypeText.small) }
                    Row(Modifier.padding(top = TreehouseTokens.Space.s12), horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s10)) {
                        Button(onClick = { onNudge(true) }) { Text("View class") }
                        TextButton(onClick = { onNudge(false) }) { Text("Not today", color = TreehouseTokens.Colors.green) }
                    }
                }
                HomeMatchKind.RECAP -> PrototypeCard {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(title.orEmpty(), style = PrototypeText.h2)
                            Text("Talk it through while it’s fresh", style = PrototypeText.small)
                        }
                        Button(onClick = { onAction(card.kind) }) { Text(action.orEmpty()) }
                    }
                }
                HomeMatchKind.DEALS, HomeMatchKind.PEOPLE, HomeMatchKind.READING, HomeMatchKind.NEEDS_BOOKING -> PrototypeCard {
                    PrototypeCardHead(title.orEmpty(), action) { onAction(card.kind) }
                    val rows = when (card.kind) {
                        HomeMatchKind.DEALS -> data.deals.take(3)
                        HomeMatchKind.PEOPLE -> data.people.take(if (mode == V83ShellMode.WORK) 3 else 2)
                        HomeMatchKind.READING -> data.reading
                        else -> data.booking
                    }
                    for (item in rows) PrototypeRow(item.title, item.line, gold = item.gold, second = item.second, onClick = { onOpen(card.kind, item.id) })
                }
                HomeMatchKind.HABITS -> PrototypeCard {
                    Row(Modifier.fillMaxWidth().heightIn(min = TreehouseTokens.Sizes.touch).clickable { onAction(card.kind) }, verticalAlignment = Alignment.CenterVertically) {
                        Text(data.habitsTitle.orEmpty(), style = PrototypeText.h2, modifier = Modifier.weight(1f))
                        Text("›", style = PrototypeText.h2, color = TreehouseTokens.Colors.dim)
                    }
                    Box(Modifier.padding(top = TreehouseTokens.Space.s4, bottom = TreehouseTokens.Space.s12).fillMaxWidth().height(TreehouseTokens.Sizes.barHeight).clip(RoundedCornerShape(TreehouseTokens.Radius.bar)).background(TreehouseTokens.Colors.well)) {
                        Box(Modifier.fillMaxWidth(data.habitsShare.coerceIn(0f, 1f)).height(TreehouseTokens.Sizes.barHeight).background(TreehouseTokens.Colors.green))
                    }
                    data.meals?.let { (heading, last) ->
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Column(Modifier.weight(1f).clickable { onOpen(card.kind, "health") }) {
                                Text(heading, style = PrototypeText.h2)
                                Text(last, style = PrototypeText.small)
                            }
                            Button(onClick = { onOpen(card.kind, "meal") }) { Text("Log meal") }
                        }
                    }
                }
            }
        }
    }
}

// Previews with the prototype's made-up data, one per state the queue names.

private val previewTasks = listOf(
    HomeMatchTask("t1", "Send Lattice Forge intro to Maya", "Due today"),
    HomeMatchTask("t2", "Reply to the Tidewater team", "Overdue since Monday", overdue = true),
    HomeMatchTask("t3", "Book the vet", "Due Friday"),
)
private val previewMeetings = listOf(
    HomeMatchMeeting("m1", "11:00 AM", "Vela Thermal check-in", "Sam Ortega, CFO", 2),
    HomeMatchMeeting("m2", "2:00 PM", "Kestrel Optics, letter of credit", "Nina Cole, CFO", 3),
    HomeMatchMeeting("p1", "3:00 PM", "Dentist", opens = false),
)
private val previewPeople = listOf(
    HomeMatchLink("maya", "Maya Ortiz", "Last contact Jun 3 · Due to reconnect"),
    HomeMatchLink("harbor", "Harbor Robotics", "New Series A · No contact yet"),
    HomeMatchLink("devon", "Devon Clarke", "Last contact Sep 12 · Due to reconnect"),
)
private val previewReading = listOf(
    HomeMatchLink("n2", "Trade talks resume after a two-month pause", "The World in Brief"),
    HomeMatchLink("n4", "Small caps lead as rate worries ease", "Fundstrat, morning note"),
)
private val previewAll = HomeMatchData(
    dayLine = "Thursday, December 24",
    briefingLine = "2 funded, 3 on your portfolio",
    briefingRead = false,
    briefingReminder = "Not read yet · 2 funded companies",
    funded = listOf(
        HomeMatchFunded("harbor", "Harbor Robotics", "$18M Series A · Led by Tidewater Ventures", true),
        HomeMatchFunded("lattice", "Lattice Forge", "$6M seed · Led by Keel Seed Fund", true),
    ),
    portfolioLine = "2 on your companies · 1 big change at Dana’s",
    tasks = previewTasks,
    needYou = 5,
    meetings = previewMeetings,
    workCalendarNote = true,
    people = previewPeople,
    reading = previewReading,
    booking = listOf(
        HomeMatchLink("sf", "San Francisco", "Tue, Jan 12 to Thu, Jan 14", "No flight or hotel yet · 3 people to see"),
        HomeMatchLink("theo", "Theo", "Turns 8 on Sat, Jan 16", second = "2 gift ideas saved"),
    ),
    returning = listOf(HomeMatchLink("n8", "Nimbus Farms’ finance chief is leaving", gold = "Unread since this morning · your client")),
    headline = HomeMatchHeadline(true, "Wall Street Journal", "11:02 AM", "Fed holds rates steady and signals one cut next year"),
    nudgeTitle = "F45 at 5:30 PM may fit your day",
    nudgeBody = "Recovery is good, and you haven’t done upper body in 9 days. Based on the calendar Treehouse can see.",
    tomorrowNote = "Caesar: take the chicken out tonight for tomorrow’s dinner.",
    habitsTitle = homeHabitsTitle(2, 5, 1, 3),
    habitsShare = 0.4f,
    meals = homeMealsLines(2, "Chicken rice bowl"),
    tally = homeEveningTally(V83ShellMode.ALL, 0, 0, 2, 5, 2),
)

private fun previewReply(band: String, vararg kinds: String, headline: String? = null) =
    HomeMatchResponse(band, kinds.map { HomeMatchCardRow(it, if (it == "returning") listOf("n8") else emptyList(), it == "headline") }, headline)

@Composable
private fun HomeMatchPreview(reply: HomeMatchResponse, mode: V83ShellMode, data: HomeMatchData) {
    HomeMatchContent(homeMatchView(reply, mode), mode, data, { _, _ -> }, {}, {}, {}, {})
}

@Preview(name = "Home, morning (01)", widthDp = 412)
@Composable
private fun HomeMatchMorningPreview() {
    HomeMatchPreview(previewReply("morning", "briefing", "tasks", "today", "people", "reading", "habits"), V83ShellMode.ALL, previewAll)
}

@Preview(name = "Home, midday with headline (02)", widthDp = 412)
@Composable
private fun HomeMatchMiddayPreview() {
    HomeMatchPreview(
        previewReply("midday", "headline", "next", "nudge", "recap", "tasks", "people", headline = "n11"),
        V83ShellMode.ALL,
        previewAll.copy(meetings = previewMeetings.drop(1)),
    )
}

@Preview(name = "Home, evening (03)", widthDp = 412)
@Composable
private fun HomeMatchEveningPreview() {
    HomeMatchPreview(
        previewReply("evening", "headline", "returning", "tomorrow", "reading", "people", "needs_booking", headline = "n11"),
        V83ShellMode.ALL,
        previewAll.copy(reading = previewReading.drop(1) + HomeMatchLink("invest", "Caesar’s take and ideas", "Connects Fundstrat with The Economist")),
    )
}

@Preview(name = "Home, work only (41)", widthDp = 412)
@Composable
private fun HomeMatchWorkOnlyPreview() {
    HomeMatchPreview(
        previewReply("morning", "briefing", "tasks", "today", "deals", "people"),
        V83ShellMode.WORK,
        previewAll.copy(
            tasks = previewTasks.take(2), meetings = previewMeetings.take(2), reading = emptyList(), booking = emptyList(),
            headline = null, nudgeTitle = null, nudgeBody = null, tomorrowNote = null, habitsTitle = null, meals = null, tally = null,
            briefingLine = "Read", briefingRead = true,
            deals = listOf(
                HomeMatchLink("orbit", "Orbit Loom", gold = "Finish reviewing the data room", second = "Data room review · Opened 3 days ago"),
                HomeMatchLink("kestrel", "Kestrel Optics, growth loan", gold = "Hold the intro call on the new loan", second = "Intro call · Nina asked on Dec 18"),
                HomeMatchLink("ridgeline", "Ridgeline Storage", gold = "Send comments on the loan documents", second = "Underwriting and loan docs · Due Tue, Dec 29"),
            ),
        ),
    )
}

@Preview(name = "Home, personal only (42)", widthDp = 412)
@Composable
private fun HomeMatchPersonalOnlyPreview() {
    HomeMatchPreview(
        previewReply("morning", "tasks", "today", "reading", "habits"),
        V83ShellMode.PERSONAL,
        HomeMatchData(
            dayLine = "Thursday, December 24", tasks = previewTasks.drop(2), meetings = previewMeetings.drop(2), reading = previewReading,
            habitsTitle = homeHabitsTitle(2, 5, 1, 3), habitsShare = 0.4f, meals = homeMealsLines(2, "Chicken rice bowl"),
        ),
    )
}
