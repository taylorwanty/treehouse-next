package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. Health, the Today view, matched on Dec 24 to
// design/screens/35-health.png. Personal side only: Caesar's page.
// It takes plain values Caesar's reader has filled in from health_day.py and
// class_suggestion.py, and reads nothing itself. Every tap goes back to the caller.
// "View class" only opens the class: nothing here signs Taylor up for anything.
// The Training and Food views are in HealthTrainingFoodContent.kt; a tap on their word
// in the switch hands the view back for the caller to show. Not drawn: the prototype's
// dashed "Preview: a low-recovery day" button, which is a device of the prototype and
// not part of the app.

internal enum class HealthRingKind { SLEEP, RECOVERY, LOAD }

internal data class HealthRing(val kind: HealthRingKind, val label: String, val text: String, val percent: Int?)

/** Caesar's class card. The words come from class_suggestion.py; canView is false on a day with nothing to open. */
internal data class HealthNudge(val title: String, val line: String, val canView: Boolean)

internal data class HealthWeekDay(val letter: String, val recovery: Int?)

internal data class HealthCompared(val label: String, val value: String, val usual: String, val compare: String?)

internal data class HealthCheckIn(val question: String, val answer: Boolean?)

internal data class HealthTodayPage(
    /** The word after the dot in the small line: "Today" in the prototype. */
    val updated: String,
    val rings: List<HealthRing>,
    /** "Slept 7h 05m. Sleep debt is 40 min." */
    val sleepLine: String,
    /** Where the numbers came from and when: "Sample numbers, updated 7:02 AM. No wearable is connected yet." */
    val sourceLine: String,
    val nudge: HealthNudge?,
    val week: List<HealthWeekDay>,
    val compared: List<HealthCompared>,
    val tonightLine: String,
    val tonightReason: String,
    val checkIn: List<HealthCheckIn>,
)

/** The small purple line above a personal page's title, and the title. */
@Composable
internal fun PersonalPageHead(label: String, title: String, onBack: (() -> Unit)?) {
    Column(Modifier.padding(bottom = TreehouseTokens.Space.s14)) {
        if (onBack != null) DealsPlainButton("‹ Back", onBack)
        if (label.isNotBlank()) Text(label, style = TreehouseTokens.Type.label, color = TreehouseTokens.Colors.personal)
        Text(title, style = TreehouseTokens.Type.title, color = TreehouseTokens.Colors.ink)
    }
}

/** The purple "Caesar" label at the top of a card. */
@Composable
internal fun PersonalCardLabel(text: String) {
    Text(text, style = TreehouseTokens.Type.label, color = TreehouseTokens.Colors.personal)
}

/** The three views of the Health page, in the order of the switch. */
internal enum class HealthView(val label: String) { TODAY("Today"), TRAINING("Training"), FOOD("Food") }

/** The three-part switch under the title: the view being shown is sage with dark text. A tap on another hands it back. */
@Composable
internal fun HealthViews(showing: HealthView, onChoose: (HealthView) -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.field)
    Row(Modifier.fillMaxWidth().padding(bottom = TreehouseTokens.Space.s12).clip(shape).background(TreehouseTokens.Colors.card)) {
        for (view in HealthView.entries) {
            val chosen = view == showing
            Box(
                Modifier.weight(1f).heightIn(min = TreehouseTokens.Sizes.segment).clip(shape)
                    .background(if (chosen) TreehouseTokens.Colors.sage else TreehouseTokens.Colors.card)
                    .clickable { if (!chosen) onChoose(view) },
                contentAlignment = Alignment.Center,
            ) {
                Text(view.label, style = TreehouseTokens.Type.button, textAlign = TextAlign.Center,
                    color = if (chosen) TreehouseTokens.Colors.page else TreehouseTokens.Colors.dim)
            }
        }
    }
}

/** Caesar's class card, on Today and on Training. It only opens the class; with nothing to open it has no buttons. */
@Composable
internal fun HealthNudgeCard(nudge: HealthNudge, onViewClass: () -> Unit, onNotToday: () -> Unit) {
    DealsCard(null) {
        PersonalCardLabel("Caesar")
        DealsHeading(nudge.title)
        if (nudge.line.isNotBlank()) DealsDim(nudge.line)
        if (nudge.canView) Box(Modifier.padding(top = TreehouseTokens.Space.s12)) {
            DealsActsTight {
                DealsFillButton("View class", onViewClass)
                DealsLineButton("Not today", onNotToday)
            }
        }
    }
}

@Composable
private fun Ring(ring: HealthRing) {
    val color = when (ring.kind) {
        HealthRingKind.SLEEP -> TreehouseTokens.Colors.work
        HealthRingKind.LOAD -> TreehouseTokens.Colors.gold
        HealthRingKind.RECOVERY -> when (ring.percent?.let { recoveryBand(it) }) {
            HealthBand.LOW -> TreehouseTokens.Colors.red
            HealthBand.MID -> TreehouseTokens.Colors.gold
            else -> TreehouseTokens.Colors.green
        }
    }
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Box(Modifier.widthIn(max = TreehouseTokens.Sizes.ringMax).fillMaxWidth().aspectRatio(1f), contentAlignment = Alignment.Center) {
            Canvas(Modifier.fillMaxSize()) {
                // The prototype draws a circle of radius 42 in a box of 100, with a line 8 thick.
                val line = size.width * 0.08f
                val inset = size.width * 0.08f
                val box = Size(size.width - inset * 2, size.height - inset * 2)
                drawArc(TreehouseTokens.Colors.well, 0f, 360f, false, Offset(inset, inset), box, style = Stroke(line))
                drawArc(color, -90f, ringSweep(ring.percent), false, Offset(inset, inset), box, style = Stroke(line, cap = StrokeCap.Round))
            }
            Text(ring.text, style = TreehouseTokens.Type.ringNumber, color = TreehouseTokens.Colors.ink)
        }
        Text(ring.label, style = TreehouseTokens.Type.strong, color = TreehouseTokens.Colors.ink)
    }
}

/** The week of recovery: a line through seven points, each ringed in its band's colour, its number above and its day below. */
@Composable
private fun WeekChart(week: List<HealthWeekDay>) {
    val days = week.take(7)
    BoxWithConstraints(Modifier.fillMaxWidth().padding(top = TreehouseTokens.Space.s8).aspectRatio(336f / 148f)) {
        val wide = maxWidth
        val tall = maxHeight
        val slot = wide * (50f / 336f)
        Canvas(Modifier.fillMaxSize()) {
            val unit = size.width / 336f
            var last: Offset? = null
            days.forEachIndexed { index, day ->
                val at = day.recovery?.let { Offset(size.width * weekChartX(index), size.height * weekChartY(it)) }
                val from = last
                if (at != null && from != null) drawLine(TreehouseTokens.Colors.dim, from, at, unit * 2f, StrokeCap.Round)
                last = at
            }
            days.forEachIndexed { index, day ->
                val recovery = day.recovery ?: return@forEachIndexed
                val at = Offset(size.width * weekChartX(index), size.height * weekChartY(recovery))
                val color = when (recoveryBand(recovery)) {
                    HealthBand.LOW -> TreehouseTokens.Colors.red
                    HealthBand.MID -> TreehouseTokens.Colors.gold
                    else -> TreehouseTokens.Colors.green
                }
                drawCircle(TreehouseTokens.Colors.card, unit * 5f, at)
                drawCircle(color, unit * 5f, at, style = Stroke(unit * 3f))
            }
        }
        days.forEachIndexed { index, day ->
            val left = wide * weekChartX(index) - slot / 2
            day.recovery?.let { recovery ->
                // The number sits above its point: the prototype puts its baseline 12 above, in a box 148 tall.
                Text("$recovery", style = TreehouseTokens.Type.caption, fontWeight = FontWeight.Bold, color = TreehouseTokens.Colors.ink,
                    textAlign = TextAlign.Center, modifier = Modifier.width(slot).offset(x = left, y = tall * (weekChartY(recovery) - 30f / 148f)))
            }
            Text(day.letter, style = TreehouseTokens.Type.caption, color = TreehouseTokens.Colors.dim, textAlign = TextAlign.Center,
                modifier = Modifier.width(slot).offset(x = left, y = tall * (126f / 148f)))
        }
    }
}

@Composable
private fun AnswerChip(text: String, chosen: Boolean, onClick: () -> Unit) {
    val shape = RoundedCornerShape(TreehouseTokens.Radius.chip)
    Box(
        Modifier.heightIn(min = TreehouseTokens.Sizes.touch).clip(shape)
            .background(if (chosen) TreehouseTokens.Colors.sage else TreehouseTokens.Colors.card)
            .border(TreehouseTokens.Sizes.border, if (chosen) TreehouseTokens.Colors.sage else TreehouseTokens.Colors.line, shape)
            .clickable(onClick = onClick).padding(horizontal = TreehouseTokens.Space.s15),
        contentAlignment = Alignment.Center,
    ) {
        Text(text, style = TreehouseTokens.Type.button, color = if (chosen) TreehouseTokens.Colors.page else TreehouseTokens.Colors.dim)
    }
}

@Composable
private fun WatchTag(text: String) {
    Text(
        text, style = TreehouseTokens.Type.caption, color = TreehouseTokens.Colors.page,
        modifier = Modifier.clip(RoundedCornerShape(TreehouseTokens.Radius.tag)).background(TreehouseTokens.Colors.gold)
            .padding(horizontal = TreehouseTokens.Space.s9, vertical = TreehouseTokens.Space.s2),
    )
}

@Composable
internal fun HealthTodayContent(
    page: HealthTodayPage?,
    onBack: (() -> Unit)?,
    onChooseView: (HealthView) -> Unit,
    onViewClass: () -> Unit,
    onNotToday: () -> Unit,
    onCheckIn: (index: Int, yes: Boolean) -> Unit,
) {
    if (page == null) {
        DealsPage { DealsDim("Health is unavailable right now.") }
        return
    }
    DealsPage {
        PersonalPageHead(if (page.updated.isBlank()) "Health" else "Health · ${page.updated}", "Health", onBack)
        HealthViews(HealthView.TODAY, onChooseView)
        DealsCard(null) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s8)) {
                for (ring in page.rings.take(3)) Box(Modifier.weight(1f), contentAlignment = Alignment.TopCenter) { Ring(ring) }
            }
            if (page.sleepLine.isNotBlank()) Box(Modifier.padding(top = TreehouseTokens.Space.s12)) { DealsBody(page.sleepLine) }
            if (page.sourceLine.isNotBlank()) DealsDim(page.sourceLine)
        }
        page.nudge?.let { HealthNudgeCard(it, onViewClass, onNotToday) }
        if (page.week.any { it.recovery != null }) DealsCard("Recovery this week") { WeekChart(page.week) }
        if (page.compared.isNotEmpty()) DealsCard("Compared with your usual") {
            for (row in page.compared) {
                DealsRow(divider = true, onClick = null) {
                    Box(Modifier.weight(1f)) { DealsBody(row.label, strong = true) }
                    Column(horizontalAlignment = Alignment.End) {
                        DealsBody(row.value, strong = true)
                        if (row.usual.isNotBlank()) DealsDim(row.usual)
                    }
                    val tag = compareTagLabel(row.compare)
                    if (tag != null) {
                        if (row.compare == "watch") WatchTag(tag) else DealsTag(tag)
                    }
                }
            }
        }
        if (page.tonightLine.isNotBlank()) DealsCard("Tonight") {
            DealsBody(page.tonightLine)
            if (page.tonightReason.isNotBlank()) DealsDim(page.tonightReason)
        }
        if (page.checkIn.isNotEmpty()) DealsCard("Quick check-in") {
            DealsDim("Optional. Three taps, and it never becomes overdue.")
            page.checkIn.forEachIndexed { index, check ->
                DealsRow(divider = index > 0, onClick = null) {
                    Box(Modifier.weight(1f)) { DealsBody(check.question, strong = true) }
                    AnswerChip("No", chosen = check.answer == false) { onCheckIn(index, false) }
                    AnswerChip("Yes", chosen = check.answer == true) { onCheckIn(index, true) }
                }
            }
        }
    }
}
