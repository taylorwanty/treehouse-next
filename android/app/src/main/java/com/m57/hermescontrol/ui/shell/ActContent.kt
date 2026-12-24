package com.m57.hermescontrol.ui.shell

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
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. Act as the Dec 24 prototype draws it (design/screens/38
// to 40), over ActRules.kt, with every colour, text style, corner and gap taken
// from TreehouseTokens. Each tap is handed back to the caller; nothing here
// saves, sends or ticks anything by itself.
//
// The Anc... pieces at the bottom (card, row, button, tick box) are the
// prototype's building blocks. NewsContent.kt and ChatBoxContent.kt use them too.

/** One row inside an Act card: a bold line, the line under it and how that line is coloured. */
internal data class ActRow(val id: String, val title: String, val detail: String, val tone: ActTone = ActTone.DIM, val note: String = "")

internal data class ActDecision(val id: String, val title: String, val why: String)

internal data class ActMeal(val id: String, val name: String, val detail: String)

internal data class ActClassNudge(val title: String, val why: String, val primary: String?, val secondary: String?)

/** Everything Act shows. The caller fills each part from its own reader; an empty part leaves its card out. */
internal data class ActData(
    val day: String,
    val tasks: List<ActTask> = emptyList(),
    val moves: List<ActRow> = emptyList(),
    val groceryItems: Int? = null,
    val groceryApproved: Boolean = false,
    val decisions: List<ActDecision> = emptyList(),
    val noReply: List<ActRow> = emptyList(),
    val drafts: List<ActRow> = emptyList(),
    val followUps: List<ActRow> = emptyList(),
    val contactsAsOf: String = "",
    val waiting: List<ActRow> = emptyList(),
    val classNudge: ActClassNudge? = null,
    val ideas: List<ActRow> = emptyList(),
    val rhythm: WorkRhythmResponse? = null,
    val habits: HabitsTodayResponse? = null,
    val meals: List<ActMeal> = emptyList(),
)

@Composable
internal fun ActContent(
    mode: V83ShellMode,
    segment: ActSegment,
    data: ActData,
    onSegment: (ActSegment) -> Unit,
    onTask: (String) -> Unit,
    onOpen: (ActSection, String) -> Unit,
    onDecision: (String, Boolean) -> Unit,
    onHabit: (String) -> Unit,
    onLog: (ActSection) -> Unit,
    onClass: (Boolean) -> Unit,
) {
    Column(Modifier.fillMaxWidth()) {
        AncHead(data.day, ACT_TITLE)
        AncSegments(ActSegment.entries.map { it.label }, segment.ordinal) { onSegment(ActSegment.entries[it]) }
        for (section in actSections(segment, mode)) {
            when (section) {
                ActSection.TASKS -> {
                    val tasks = actTasks(data.tasks, mode)
                    if (tasks.isNotEmpty()) AncCard {
                        AncTitle(section.title)
                        for (task in tasks) AncRow(
                            title = task.title,
                            detail = task.due,
                            tone = actTaskTone(task),
                            struck = task.done,
                            lead = { AncTick(task.done, round = false) },
                            chevron = false,
                            onClick = { onTask(task.id) },
                        )
                    }
                }
                ActSection.MOVES -> if (data.moves.isNotEmpty()) AncCard {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
                        AncTitle(section.title, Modifier.weight(1f))
                        AncButton(ACT_SEE_ALL, AncButtonKind.PLAIN, onClick = { onOpen(section, "") })
                    }
                    ActRows(data.moves) { onOpen(section, it) }
                }
                ActSection.GROCERY -> data.groceryItems?.let { items ->
                    AncCard(onClick = { onOpen(section, "") }) {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
                            Column(Modifier.weight(1f)) {
                                AncTitle(section.title)
                                AncDim(actGroceryLine(items, data.groceryApproved))
                            }
                            AncChevron()
                        }
                    }
                }
                ActSection.DECISIONS -> if (data.decisions.isNotEmpty()) AncCard {
                    AncTitle(section.title)
                    for (decision in data.decisions) Column(Modifier.padding(top = TreehouseTokens.Space.s8)) {
                        Text(decision.title, style = TreehouseTokens.Type.button, color = TreehouseTokens.Colors.ink)
                        AncDim(decision.why)
                        Row(Modifier.padding(top = TreehouseTokens.Space.s8), horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
                            AncButton(ACT_KEEP, AncButtonKind.LINE, onClick = { onDecision(decision.id, true) })
                            AncButton(ACT_STOP, AncButtonKind.LINE, onClick = { onDecision(decision.id, false) })
                        }
                    }
                }
                ActSection.NO_REPLY -> ActListCard(section.title, data.noReply) { onOpen(section, it) }
                ActSection.DRAFTS -> ActListCard(section.title, data.drafts) { onOpen(section, it) }
                ActSection.FOLLOW_UPS -> AncCard {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
                        AncTitle(actFollowUpsTitle(data.followUps.size), Modifier.weight(1f))
                        if (data.contactsAsOf.isNotBlank()) AncDim(data.contactsAsOf)
                    }
                    ActRows(data.followUps) { onOpen(section, it) }
                }
                ActSection.WAITING -> ActListCard(section.title, data.waiting) { onOpen(section, it) }
                ActSection.CLASS -> data.classNudge?.let { nudge ->
                    AncCard {
                        AncLabel(section.title, work = false)
                        AncTitle(nudge.title)
                        AncDim(nudge.why)
                        if (nudge.primary != null || nudge.secondary != null) {
                            Row(Modifier.padding(top = TreehouseTokens.Space.s12), horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s8)) {
                                nudge.primary?.let { AncButton(it, AncButtonKind.FILL, onClick = { onClass(true) }) }
                                nudge.secondary?.let { AncButton(it, AncButtonKind.LINE, onClick = { onClass(false) }) }
                            }
                        }
                    }
                }
                ActSection.IDEAS -> {
                    if (data.ideas.isNotEmpty()) AncCard {
                        AncTitle(section.title)
                        for (idea in data.ideas) AncRow(idea.title, idea.detail, over = idea.note, onClick = { onOpen(section, idea.id) })
                    }
                    AncDim(ACT_CAESAR_LIMIT)
                }
                ActSection.RHYTHM -> data.rhythm?.let { reply ->
                    val view = workRhythmView(reply)
                    AncCard {
                        AncTitle(section.title)
                        if (view == null) {
                            AncDim(ACT_UNAVAILABLE)
                        } else {
                            AncDim(view.note)
                            for (row in view.rows) AncRow(
                                title = row.label,
                                detail = row.detail,
                                lead = { AncTick(row.done, round = true) },
                                onClick = { onOpen(section, row.opens) },
                            )
                        }
                    }
                }
                ActSection.HABITS -> data.habits?.let { reply ->
                    val view = habitsView(reply)
                    AncCard {
                        AncTitle(section.title)
                        if (view == null) {
                            AncDim(ACT_UNAVAILABLE)
                        } else {
                            for (row in view.rows) AncRow(
                                title = row.label,
                                detail = "",
                                lead = { AncTick(row.done, round = true) },
                                trail = { AncDim(row.detail) },
                                chevron = false,
                                onClick = { onHabit(row.key) },
                            )
                            AncRow(
                                title = "Workouts",
                                detail = view.workoutsLine,
                                lead = { AncTick(view.workoutsMet, round = true) },
                                trail = { AncButton(ACT_LOG_WORKOUT, AncButtonKind.LINE, onClick = { onLog(section) }) },
                                chevron = false,
                            )
                        }
                    }
                }
                ActSection.MEALS -> AncCard {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12)) {
                        AncTitle(section.title, Modifier.weight(1f))
                        AncButton(ACT_LOG_MEAL, AncButtonKind.LINE, onClick = { onLog(section) })
                    }
                    if (data.meals.isEmpty()) AncDim(ACT_NO_MEALS)
                    for (meal in data.meals) AncRow(
                        title = meal.name,
                        detail = meal.detail,
                        trail = { AncButton(ACT_EDIT, AncButtonKind.PLAIN, onClick = { onOpen(section, meal.id) }) },
                        chevron = false,
                    )
                }
            }
        }
    }
}

@Composable
private fun ActListCard(title: String, rows: List<ActRow>, onOpen: (String) -> Unit) {
    if (rows.isEmpty()) return
    AncCard {
        AncTitle(title)
        ActRows(rows, onOpen)
    }
}

@Composable
private fun ColumnScope.ActRows(rows: List<ActRow>, onOpen: (String) -> Unit) {
    for (row in rows) AncRow(row.title, row.detail, tone = row.tone, under = row.note, onClick = { onOpen(row.id) })
}

// ---- The prototype's building blocks, shared by the Act, News and Chat drafts ----

internal enum class AncButtonKind { PLAIN, FILL, LINE }

internal fun ancToneColor(tone: ActTone): Color = when (tone) {
    ActTone.DIM -> TreehouseTokens.Colors.dim
    ActTone.RED -> TreehouseTokens.Colors.red
    ActTone.GOLD -> TreehouseTokens.Colors.gold
}

/** The date in sage over the page title (the prototype's `head`). */
@Composable
internal fun AncHead(day: String, title: String) {
    if (day.isNotBlank()) Text(day, style = TreehouseTokens.Type.label, color = TreehouseTokens.Colors.sage)
    Text(
        title,
        style = TreehouseTokens.Type.title,
        color = TreehouseTokens.Colors.ink,
        modifier = Modifier.padding(top = TreehouseTokens.Space.s2, bottom = TreehouseTokens.Space.s14),
    )
}

/** A card: 18 corners, 14 by 16 inside, 10 under it. */
@Composable
internal fun AncCard(onClick: (() -> Unit)? = null, content: @Composable ColumnScope.() -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.card)
    Column(
        modifier = Modifier
            .padding(bottom = TreehouseTokens.Space.s10)
            .fillMaxWidth()
            .clip(shape)
            .background(TreehouseTokens.Colors.card)
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(horizontal = TreehouseTokens.Space.s16, vertical = TreehouseTokens.Space.s14),
        content = content,
    )
}

@Composable
internal fun AncTitle(text: String, modifier: Modifier = Modifier) {
    Text(text, style = TreehouseTokens.Type.cardTitle, color = TreehouseTokens.Colors.ink, modifier = modifier)
}

@Composable
internal fun AncDim(text: String, modifier: Modifier = Modifier) {
    Text(text, style = TreehouseTokens.Type.small, color = TreehouseTokens.Colors.dim, modifier = modifier)
}

/** The coloured label at the top of a card: blue for work, purple for personal. */
@Composable
internal fun AncLabel(text: String, work: Boolean, modifier: Modifier = Modifier) {
    val color = if (work) TreehouseTokens.Colors.work else TreehouseTokens.Colors.personal
    Text(text, style = TreehouseTokens.Type.label, color = color, modifier = modifier)
}

@Composable
internal fun AncChevron() {
    Text("›", style = TreehouseTokens.Type.stepper, color = TreehouseTokens.Colors.dim)
}

/** The three-part bar under a page title. */
@Composable
internal fun AncSegments(labels: List<String>, selected: Int, onSelect: (Int) -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.field)
    Row(
        Modifier
            .padding(bottom = TreehouseTokens.Space.s12)
            .fillMaxWidth()
            .clip(shape)
            .background(TreehouseTokens.Colors.card),
    ) {
        labels.forEachIndexed { index, label ->
            val on = index == selected
            Box(
                modifier = Modifier
                    .weight(1f)
                    .heightIn(min = TreehouseTokens.Sizes.segment)
                    .clip(shape)
                    .background(if (on) TreehouseTokens.Colors.sage else Color.Transparent)
                    .clickable { onSelect(index) },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    label,
                    style = TreehouseTokens.Type.button,
                    color = if (on) TreehouseTokens.Colors.page else TreehouseTokens.Colors.dim,
                    textAlign = TextAlign.Center,
                )
            }
        }
    }
}

/** A tick box: square for a task, round for a habit or a tracked row. */
@Composable
internal fun AncTick(on: Boolean, round: Boolean) {
    val shape = if (round) TreehouseTokens.Radius.round else RoundedCornerShape(TreehouseTokens.Radius.check)
    Box(
        modifier = Modifier
            .size(TreehouseTokens.Sizes.checkBox)
            .clip(shape)
            .background(if (on) TreehouseTokens.Colors.green else Color.Transparent)
            .border(TreehouseTokens.Sizes.borderStrong, if (on) TreehouseTokens.Colors.green else TreehouseTokens.Colors.dim, shape),
        contentAlignment = Alignment.Center,
    ) {
        if (on) Text("✓", style = TreehouseTokens.Type.strong, color = TreehouseTokens.Colors.page)
    }
}

/**
 * A row inside a card, with a line above it: an optional tick, a small line
 * over the title, the bold title, one or two lines under it, then a button or
 * the chevron. At least 48 high.
 */
@Composable
internal fun AncRow(
    title: String,
    detail: String,
    tone: ActTone = ActTone.DIM,
    over: String = "",
    under: String = "",
    struck: Boolean = false,
    lead: (@Composable () -> Unit)? = null,
    trail: (@Composable () -> Unit)? = null,
    chevron: Boolean = true,
    onClick: (() -> Unit)? = null,
) {
    Box(Modifier.fillMaxWidth().height(TreehouseTokens.Sizes.border).background(TreehouseTokens.Colors.line))
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .heightIn(min = TreehouseTokens.Sizes.row)
            .padding(vertical = TreehouseTokens.Space.s11),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s12),
    ) {
        lead?.invoke()
        Column(Modifier.weight(1f)) {
            if (over.isNotBlank()) AncDim(over)
            Text(
                title,
                style = TreehouseTokens.Type.button,
                color = if (struck) TreehouseTokens.Colors.dim else TreehouseTokens.Colors.ink,
                textDecoration = if (struck) TextDecoration.LineThrough else null,
            )
            if (detail.isNotBlank()) Text(detail, style = TreehouseTokens.Type.small, color = ancToneColor(tone))
            if (under.isNotBlank()) AncDim(under)
        }
        trail?.invoke()
        if (chevron && trail == null) AncChevron()
    }
}

/** A button: green words, a green fill with dark words, or an outline. At least 44 high. */
@Composable
internal fun AncButton(
    text: String,
    kind: AncButtonKind,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.button)
    Box(
        modifier = modifier
            .alpha(if (enabled) 1f else TreehouseTokens.Sizes.disabledAlpha)
            .heightIn(min = TreehouseTokens.Sizes.touch)
            .clip(shape)
            .background(if (kind == AncButtonKind.FILL) TreehouseTokens.Colors.green else Color.Transparent)
            .then(if (kind == AncButtonKind.LINE) Modifier.border(TreehouseTokens.Sizes.border, TreehouseTokens.Colors.line, shape) else Modifier)
            .clickable(enabled = enabled, onClick = onClick)
            .padding(horizontal = TreehouseTokens.Space.s14),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text,
            style = TreehouseTokens.Type.button,
            color = if (kind == AncButtonKind.FILL) TreehouseTokens.Colors.page else TreehouseTokens.Colors.green,
        )
    }
}

// ---- Previews: the prototype's made-up data ----

private val ActPreviewData = ActData(
    day = "Thursday, December 24",
    tasks = listOf(
        ActTask("t1", true, "Send Lattice Forge intro to Maya", "Due today"),
        ActTask("t2", true, "Reply to the Tidewater team", "Overdue since Monday", overdue = true),
        ActTask("t3", false, "Book the vet", "Due Friday"),
    ),
    moves = listOf(
        ActRow("deal:orbit", "Orbit Loom", "Finish reviewing the data room", ActTone.GOLD, "Data room review · Opened 3 days ago"),
        ActRow("deal:kestrel", "Kestrel Optics, growth loan", "Hold the intro call on the new loan", ActTone.GOLD, "Intro call · Nina asked on Dec 18"),
        ActRow("deal:ridgeline", "Ridgeline Storage", "Send comments on the loan documents", ActTone.GOLD, "Underwriting and loan docs · Due Tue, Dec 29"),
        ActRow("port:kestrel", "Kestrel Optics", "Letter of credit: collect their signed form", ActTone.GOLD, "Started last week"),
        ActRow("port:nimbus", "Nimbus Farms", "Quarterly call is 3 weeks late", ActTone.GOLD, "Last call Sep 2"),
    ),
    groceryItems = 5,
    decisions = listOf(ActDecision("d1", "Keep the Wednesday reading digest?", "You haven’t opened it in four weeks.")),
    classNudge = ActClassNudge(
        "F45 at 5:30 PM may fit your day",
        "Recovery is good. No upper body logged in 9 days. Based on the calendar Treehouse can see.",
        "View class",
        "Not today",
    ),
    ideas = listOf(
        ActRow("i1", "Small-cap fund: consider adding", "Fundstrat’s December list favors small caps. You hold very little.", note = "Trade idea"),
        ActRow("i3", "Streaming bundle, \$24 a month", "Not used in 60 days.", note = "Subscription"),
    ),
    contactsAsOf = "Contacts as of Dec 16",
    rhythm = WorkRhythmResponse(
        "2026-12-24", "Tracked for you from what you do. Nothing to tick off.",
        listOf(
            WorkRhythmRow("briefing", "Read the Morning Briefing", false, "Not yet", "briefing"),
            WorkRhythmRow("reach_out", "Reach out to someone", false, "0 sent today", "outreach"),
            WorkRhythmRow("recaps", "Recap today’s meetings", false, "0 of 2 recapped", "calendar"),
            WorkRhythmRow("moves", "Clear your moves on deals and clients", false, "5 left", "deals"),
        ),
        0, 4,
    ),
    habits = HabitsTodayResponse(
        "2026-12-24", "personal", "caesar",
        listOf(
            HabitRow("meditate", "Meditate", true, "Done"),
            HabitRow("voice_journal", "Voice journal", false, "Today"),
            HabitRow("spanish", "Spanish", true, "Done"),
            HabitRow("reading", "Read 20 min", false, "Today"),
            HabitRow("morning_walk", "Morning walk in sunlight", false, "Today"),
        ),
        2, 5, HabitWorkouts(1, 3, false),
    ),
)

@Composable
private fun ActPreviewPage(mode: V83ShellMode, segment: ActSegment) {
    Column(Modifier.background(TreehouseTokens.Colors.page).padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s8)) {
        ActContent(mode, segment, ActPreviewData, {}, {}, { _, _ -> }, { _, _ -> }, {}, {}, {})
    }
}

@Preview(name = "Act, commitments", widthDp = 412)
@Composable
private fun ActCommitmentsPreview() = ActPreviewPage(V83ShellMode.ALL, ActSegment.COMMITMENTS)

@Preview(name = "Act, suggested", widthDp = 412)
@Composable
private fun ActSuggestedPreview() = ActPreviewPage(V83ShellMode.ALL, ActSegment.SUGGESTED)

@Preview(name = "Act, daily", widthDp = 412)
@Composable
private fun ActDailyPreview() = ActPreviewPage(V83ShellMode.ALL, ActSegment.DAILY)

@Preview(name = "Act, daily, work only", widthDp = 412)
@Composable
private fun ActDailyWorkPreview() = ActPreviewPage(V83ShellMode.WORK, ActSegment.DAILY)
