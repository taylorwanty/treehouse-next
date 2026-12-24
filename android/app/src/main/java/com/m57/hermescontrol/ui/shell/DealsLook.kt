package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. The look of the companies and deals screens, read from
// the styles in design/prototype.html (frozen Dec 24, with the lighter green).
// Every value below names the prototype style it was read from, and
// test_match_companies_deals.py holds each one to that style. One CSS pixel is
// written as one dp, and one pixel of text as one sp.
//
// These values are kept here only until TreehouseTokens.kt (its own queue
// item) is in the app: Punch then points DealsLook at it, or drops this object.
// Nothing here reads data, and nothing here is specific to Punch or Caesar.

internal object DealsLook {
    val page = Color(0xFF17342A) // css: --bg
    val card = Color(0xFF2E5142) // css: --card
    val line = Color(0xFF476B59) // css: --line
    val ink = Color(0xFFF7F1E5) // css: --ink
    val dim = Color(0xFFAFC4B6) // css: --dim
    val green = Color(0xFFA9CF83) // css: --green
    val sage = Color(0xFFA9C4A4) // css: --sage
    val work = Color(0xFF8FC1EA) // css: --work
    val workFill = Color(0xFF2F6F9F) // css: --workf
    val gold = Color(0xFFE6BD69) // css: --gold
    val well = Color(0xFF1F4236) // css: .pipe i background:#1f4236
    val onFill = Color(0xFF17342A) // css: .btn.fill color:#17342a
    val onWorkFill = Color(0xFFFFFFFF) // css: .fun [aria-pressed=true] color:#fff

    val bodySize = 16.sp // css: body font:16px
    val bodyLine = 23.2.sp // 16px at the prototype's line height of 1.45
    val titleSize = 26.sp // css: h1 font-size:26px
    val titleLine = 29.9.sp // 26px at the prototype's line height of 1.15
    val headingSize = 17.sp // css: h2 font-size:17px
    val smallSize = 14.sp // css: .dim font-size:14px
    val tagSize = 13.sp // css: .tag font-size:13px
    val funnelCountSize = 20.sp // css: .fun b font-size:20px

    val pageSide = 14.dp // css: #main padding:8px 14px 20px
    val pageTop = 8.dp // css: #main padding:8px 14px 20px
    val pageBottom = 20.dp // css: #main padding:8px 14px 20px
    val titleBelow = 14.dp // css: h1 margin:2px 0 14px
    val titleBelowText = 6.dp // pages where a line of text or a card follows the title: margin-bottom:6px
    val titleBelowButtons = 10.dp // pages where buttons or a "managed by" card follow it: margin-bottom:10px
    val cardRadius = 18.dp // css: .card border-radius:18px
    val cardPadTop = 14.dp // css: .card padding:14px 16px
    val cardPadSide = 16.dp // css: .card padding:14px 16px
    val cardGap = 10.dp // css: .card margin-bottom:10px
    val rowPad = 11.dp // css: .it padding:11px 0
    val rowMin = 48.dp // css: .it min-height:48px
    val rowGap = 12.dp // css: .it gap:12px
    val buttonMin = 44.dp // css: .btn min-height:44px
    val buttonSide = 14.dp // css: .btn padding:0 14px
    val buttonRadius = 12.dp // css: .btn border-radius:12px
    val actsGap = 8.dp // css: .acts gap:8px
    val actsMargin = 12.dp // css: .acts margin:12px 0
    val segRadius = 14.dp // css: .seg border-radius:14px
    val segMin = 46.dp // css: .seg button min-height:46px
    val segBelow = 12.dp // css: .seg margin-bottom:12px
    val tagRadius = 10.dp // css: .tag border-radius:10px
    val tagPadSide = 9.dp // css: .tag padding:2px 9px
    val tagPadTop = 2.dp // css: .tag padding:2px 9px
    val stageBarHeight = 7.dp // css: .pipe i height:7px
    val stageBarGap = 4.dp // css: .pipe gap:4px
    val stageBarAbove = 8.dp // css: .pipe margin-top:8px
    val funnelMin = 62.dp // css: .fun button min-height:62px
    val funnelRadius = 10.dp // css: .fun button border-radius:10px
    val funnelAbove = 10.dp // css: .fun margin-top:10px
    val stepPad = 7.dp // css: .st7 padding:7px 0
    val checkSize = 26.dp // css: .ck width:26px
    val checkLine = 2.dp // css: .ck border:2px solid
    val chevronSize = 18.dp // the prototype's row arrow is drawn 18px wide
    val paragraphAbove = 6.dp // the prototype's paragraphs in a card sit 6px below the line above
}

/**
 * A page on the prototype's dark green, with its padding. Spacing works as it does in the
 * prototype: each card leaves 10px under itself, and the title says how much it leaves.
 * The caller supplies the scrolling, as the app's other screens do.
 */
@Composable
internal fun DealsPage(content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxWidth().background(DealsLook.page)
            .padding(start = DealsLook.pageSide, end = DealsLook.pageSide, top = DealsLook.pageTop, bottom = DealsLook.pageBottom),
        content = content,
    )
}

/**
 * "‹ Back", the small blue line above the title, and the title. Back is left out when the app's own bar has one.
 * The prototype leaves 14px under a title, less on pages where a line of text or buttons follow it.
 */
@Composable
internal fun DealsPageHead(label: String, title: String, onBack: (() -> Unit)?, below: Dp = DealsLook.titleBelow) {
    Column(Modifier.padding(bottom = below)) {
        if (onBack != null) DealsPlainButton("‹ Back", onBack)
        if (label.isNotBlank()) DealsLabel(label)
        Text(title, color = DealsLook.ink, fontSize = DealsLook.titleSize, lineHeight = DealsLook.titleLine, fontWeight = FontWeight.Bold)
    }
}

@Composable
internal fun DealsCard(title: String?, content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.padding(bottom = DealsLook.cardGap).fillMaxWidth().clip(RoundedCornerShape(DealsLook.cardRadius))
            .background(DealsLook.card).padding(horizontal = DealsLook.cardPadSide, vertical = DealsLook.cardPadTop),
    ) {
        if (title != null) DealsHeading(title)
        content()
    }
}

@Composable
internal fun DealsHeading(text: String) {
    Text(text, color = DealsLook.ink, fontSize = DealsLook.headingSize, lineHeight = DealsLook.bodyLine, fontWeight = FontWeight.Bold)
}

/** The blue work label: 14px, medium. */
@Composable
internal fun DealsLabel(text: String) {
    Text(text, color = DealsLook.work, fontSize = DealsLook.smallSize, fontWeight = FontWeight.Medium)
}

@Composable
internal fun DealsBody(text: String, strong: Boolean = false) {
    Text(text, color = DealsLook.ink, fontSize = DealsLook.bodySize, lineHeight = DealsLook.bodyLine,
        fontWeight = if (strong) FontWeight.Medium else FontWeight.Normal)
}

/** A paragraph inside a card, with the prototype's 6px above it. */
@Composable
internal fun DealsParagraph(text: String) {
    Box(Modifier.padding(top = DealsLook.paragraphAbove)) { DealsBody(text) }
}

/** The quiet 14px helper line. */
@Composable
internal fun DealsDim(text: String) {
    Text(text, color = DealsLook.dim, fontSize = DealsLook.smallSize)
}

/** The gold 14px line that marks Taylor's move. */
@Composable
internal fun DealsWarn(text: String) {
    Text(text, color = DealsLook.gold, fontSize = DealsLook.smallSize)
}

/** Gold when it is Taylor's move, quiet otherwise. */
@Composable
internal fun DealsMoveLine(text: String, yours: Boolean) {
    if (yours) DealsWarn(text) else DealsDim(text)
}

@Composable
internal fun DealsTag(text: String) {
    Text(
        text, color = DealsLook.onFill, fontSize = DealsLook.tagSize,
        modifier = Modifier.clip(RoundedCornerShape(DealsLook.tagRadius)).background(DealsLook.sage)
            .padding(horizontal = DealsLook.tagPadSide, vertical = DealsLook.tagPadTop),
    )
}

/** The tag at button size: 11px above and below and 14px each side, with the button's corners. */
@Composable
internal fun DealsPill(content: @Composable () -> Unit) {
    Box(
        Modifier.clip(RoundedCornerShape(DealsLook.buttonRadius)).background(DealsLook.sage)
            .padding(horizontal = DealsLook.buttonSide, vertical = DealsLook.rowPad),
    ) { content() }
}

@Composable
internal fun DealsDivider() {
    HorizontalDivider(thickness = 1.dp, color = DealsLook.line)
}

private val dealsButtonShape = RoundedCornerShape(DealsLook.buttonRadius)
private val dealsButtonPadding = PaddingValues(horizontal = DealsLook.buttonSide)
private val dealsButtonHeight = Modifier.heightIn(min = DealsLook.buttonMin)
private val dealsButtonBorder = BorderStroke(1.dp, DealsLook.line)

@Composable
private fun DealsButtonText(text: String) {
    Text(text, fontSize = DealsLook.bodySize, fontWeight = FontWeight.Medium)
}

/** The filled green button with dark text: one per page at most, for the main thing to do. */
@Composable
internal fun DealsFillButton(text: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.buttonColors(containerColor = DealsLook.green, contentColor = DealsLook.onFill)
    Button(onClick = onClick, modifier = dealsButtonHeight, shape = dealsButtonShape, colors = colors,
        contentPadding = dealsButtonPadding) { DealsButtonText(text) }
}

/** The outlined button: green text, a thin line around it. */
@Composable
internal fun DealsLineButton(text: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent, contentColor = DealsLook.green)
    Button(onClick = onClick, modifier = dealsButtonHeight, shape = dealsButtonShape, colors = colors,
        border = dealsButtonBorder, contentPadding = dealsButtonPadding) { DealsButtonText(text) }
}

/** Green text alone. */
@Composable
internal fun DealsPlainButton(text: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.textButtonColors(contentColor = DealsLook.green)
    TextButton(onClick = onClick, modifier = dealsButtonHeight, shape = dealsButtonShape, colors = colors,
        contentPadding = dealsButtonPadding) { DealsButtonText(text) }
}

/** A row of buttons that wraps onto the next line, as the prototype's does. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun DealsActs(content: @Composable () -> Unit) {
    FlowRow(
        Modifier.padding(vertical = DealsLook.actsMargin),
        horizontalArrangement = Arrangement.spacedBy(DealsLook.actsGap),
        verticalArrangement = Arrangement.spacedBy(DealsLook.actsGap),
    ) { content() }
}

/** The same wrapping row with no space above or below, for buttons that end a card. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun DealsActsTight(content: @Composable () -> Unit) {
    FlowRow(
        horizontalArrangement = Arrangement.spacedBy(DealsLook.actsGap),
        verticalArrangement = Arrangement.spacedBy(DealsLook.actsGap),
    ) { content() }
}

/** The small arrow at the end of a row that opens something. */
@Composable
internal fun DealsChevron() {
    Canvas(Modifier.size(DealsLook.chevronSize)) {
        val w = size.width
        val stroke = w / 12f
        drawLine(DealsLook.dim, Offset(w * 0.375f, w * 0.21f), Offset(w * 0.67f, w * 0.5f), stroke, StrokeCap.Round)
        drawLine(DealsLook.dim, Offset(w * 0.67f, w * 0.5f), Offset(w * 0.375f, w * 0.79f), stroke, StrokeCap.Round)
    }
}

/** One row in a card: 48px at least, a line above it when it is not the first thing in the card. */
@Composable
internal fun DealsRow(divider: Boolean, onClick: (() -> Unit)?, content: @Composable RowScope.() -> Unit) {
    if (divider) DealsDivider()
    Row(
        Modifier.fillMaxWidth().heightIn(min = DealsLook.rowMin)
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(vertical = DealsLook.rowPad),
        horizontalArrangement = Arrangement.spacedBy(DealsLook.rowGap),
        verticalAlignment = Alignment.CenterVertically,
        content = content,
    )
}

/** The prototype's link row: a name, one quiet line under it, and the arrow. */
@Composable
internal fun DealsLinkRow(name: String, detail: String, divider: Boolean, onClick: () -> Unit) {
    DealsRow(divider, onClick) {
        Column(Modifier.weight(1f)) {
            DealsBody(name, strong = true)
            if (detail.isNotBlank()) DealsDim(detail)
        }
        DealsChevron()
    }
}

/** The two-part switch at the top of a page: the chosen side is sage with dark text. */
@Composable
internal fun DealsSeg(first: String, second: String, secondChosen: Boolean, onChoose: (second: Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth().padding(bottom = DealsLook.segBelow).clip(RoundedCornerShape(DealsLook.segRadius)).background(DealsLook.card)) {
        for ((label, isSecond) in listOf(first to false, second to true)) {
            val chosen = isSecond == secondChosen
            Box(
                Modifier.weight(1f).heightIn(min = DealsLook.segMin).clip(RoundedCornerShape(DealsLook.segRadius))
                    .background(if (chosen) DealsLook.sage else Color.Transparent).clickable { onChoose(isSecond) },
                contentAlignment = Alignment.Center,
            ) {
                Text(label, color = if (chosen) DealsLook.onFill else DealsLook.dim, fontSize = DealsLook.bodySize,
                    fontWeight = FontWeight.Medium, textAlign = TextAlign.Center)
            }
        }
    }
}

/** The seven-part bar under a deal: blue for stages behind it, gold for the one it is at. */
@Composable
internal fun DealsStageBar(stage: DealStage) {
    Row(Modifier.fillMaxWidth().padding(top = DealsLook.stageBarAbove), horizontalArrangement = Arrangement.spacedBy(DealsLook.stageBarGap)) {
        for (each in DealStage.entries) {
            val color = when {
                each.ordinal < stage.ordinal -> DealsLook.workFill
                each == stage -> DealsLook.gold
                else -> DealsLook.well
            }
            Box(Modifier.weight(1f).height(DealsLook.stageBarHeight).clip(RoundedCornerShape(DealsLook.stageBarGap)).background(color))
        }
    }
}

/** The round mark beside a stage: filled green with a dark tick when done, an empty ring otherwise. */
@Composable
internal fun DealsCheck(done: Boolean) {
    Box(
        Modifier.size(DealsLook.checkSize).clip(CircleShape)
            .then(if (done) Modifier.background(DealsLook.green) else Modifier.border(DealsLook.checkLine, DealsLook.dim, CircleShape)),
        contentAlignment = Alignment.Center,
    ) {
        if (done) Canvas(Modifier.size(DealsLook.chevronSize)) {
            val w = size.width
            val stroke = w / 8f
            drawLine(DealsLook.onFill, Offset(w * 0.21f, w * 0.5f), Offset(w * 0.42f, w * 0.71f), stroke, StrokeCap.Round)
            drawLine(DealsLook.onFill, Offset(w * 0.42f, w * 0.71f), Offset(w * 0.79f, w * 0.29f), stroke, StrokeCap.Round)
        }
    }
}
