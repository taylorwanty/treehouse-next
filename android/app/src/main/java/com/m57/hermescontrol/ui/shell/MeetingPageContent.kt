package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import java.time.LocalDate

// Draft, not compiled. Thin screen over MeetingPageRules.kt. Work side only.
// The meeting's title, time and attendee come from the calendar row that
// opened this page (HomeCommitment), not from the prep reply.
//
// Match pass, Dec 24: laid out against design/screens/08-meeting-page.png and
// the prototype's markup, with every colour, text style, corner and space
// taken from TreehouseTokens. Top to bottom: the time in the work colour, the
// title, who it is with, "Record recap" (filled) beside "Open company"
// (outlined), then one card per section and "Tell Punch something" (outlined).
// The page's own edges (14 at the sides, 8 above, 20 below), the Back row and
// the top bar belong to the shell around this, so they are not drawn here.

private val meetingColors = TreehouseTokens.Colors
private val meetingType = TreehouseTokens.Type
private val meetingSpace = TreehouseTokens.Space
private val meetingSizes = TreehouseTokens.Sizes
private val meetingButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)
private val meetingButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)

@Composable
internal fun MeetingPageContent(
    title: String,
    whenLine: String,
    who: String,
    response: MeetingPageResponse?,
    meetingId: String,
    today: LocalDate,
    onRecordRecap: (meetingId: String) -> Unit,
    onOpenAbout: (MeetingAbout) -> Unit,
    onToggleBringUp: (MeetingBringUp) -> Unit,
    onTellPunch: (meetingId: String) -> Unit,
) {
    val view = response?.let { meetingPageView(it, meetingId) }
    Column(Modifier.fillMaxWidth()) {
        Text(whenLine, style = meetingType.label, color = meetingColors.work)
        Text(title, style = meetingType.title, color = meetingColors.ink, modifier = Modifier.padding(top = meetingSpace.s2, bottom = meetingSpace.s6))
        if (who.isNotBlank()) Text(who, style = meetingType.body, color = meetingColors.ink)
        Row(Modifier.padding(vertical = meetingSpace.s12), horizontalArrangement = Arrangement.spacedBy(meetingSpace.s8)) {
            MeetingFilledButton("Record recap") { onRecordRecap(meetingId) }
            view?.about?.let { about -> MeetingOutlinedButton("Open company") { onOpenAbout(about) } }
        }
        if (view == null) {
            // No prep is better than an empty page: nothing is shown in its place.
            return@Column
        }
        for (section in view.sections) {
            when (section) {
                MeetingSection.GOAL -> MeetingCard {
                    // The one card whose heading is a small label in the work colour, with the goal as the heading under it.
                    Text(section.title, style = meetingType.label, color = meetingColors.work)
                    Text(view.goal.orEmpty(), style = meetingType.cardTitle, color = meetingColors.ink)
                }
                MeetingSection.OPEN -> MeetingCard {
                    MeetingCardTitle(section.title)
                    // The prototype shows the words alone. Who owes it, the source and the date stay in the reply.
                    for (item in view.open) MeetingParagraph(item.text)
                }
                MeetingSection.BRING_UP -> MeetingCard {
                    MeetingCardTitle(section.title)
                    view.bringUp.forEachIndexed { index, item ->
                        HorizontalDivider(thickness = meetingSizes.border, color = meetingColors.line)
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .heightIn(min = meetingSizes.row)
                                .toggleable(value = item.done, role = Role.Checkbox, onValueChange = { onToggleBringUp(item) })
                                .padding(top = meetingSpace.s11, bottom = if (index == view.bringUp.lastIndex) meetingSpace.s2 else meetingSpace.s11),
                            horizontalArrangement = Arrangement.spacedBy(meetingSpace.s12),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            MeetingRoundTick(item.done)
                            Text(item.text, style = meetingType.body, color = meetingColors.ink, modifier = Modifier.weight(1f))
                        }
                    }
                }
                MeetingSection.TOPICS -> MeetingCard {
                    MeetingCardTitle(section.title)
                    for (topic in view.topics) {
                        MeetingParagraph(topic.question)
                        Text(topicLine(topic, today), style = meetingType.small, color = meetingColors.dim)
                    }
                }
                MeetingSection.LAST -> MeetingCard {
                    MeetingCardTitle(section.title)
                    for (item in view.last) MeetingParagraph(lastLine(item, today))
                }
            }
        }
        MeetingOutlinedButton("Tell Punch something") { onTellPunch(meetingId) }
    }
}

/** The shared card of the match passes (PrototypeCard, in HomeMatchContent.kt) with the 10 of space the prototype leaves under a card. */
@Composable
private fun MeetingCard(content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.padding(bottom = meetingSpace.s10)) { PrototypeCard(content = content) }
}

@Composable
private fun MeetingCardTitle(title: String) {
    Text(title, style = meetingType.cardTitle, color = meetingColors.ink)
}

@Composable
private fun MeetingParagraph(text: String) {
    Text(text, style = meetingType.body, color = meetingColors.ink, modifier = Modifier.padding(top = meetingSpace.s6))
}

/** The round tick of "Bring up": an empty ring until it is raised, then filled green with a dark tick. */
@Composable
private fun MeetingRoundTick(on: Boolean) {
    val edge = if (on) meetingColors.green else meetingColors.dim
    Box(
        Modifier
            .size(meetingSizes.checkBox)
            .background(if (on) meetingColors.green else Color.Transparent, TreehouseTokens.Radius.round)
            .border(meetingSizes.borderStrong, edge, TreehouseTokens.Radius.round),
        contentAlignment = Alignment.Center,
    ) {
        if (on) Icon(Icons.Filled.Check, contentDescription = null, tint = meetingColors.page, modifier = Modifier.size(meetingSizes.iconCheck))
    }
}

@Composable
private fun MeetingFilledButton(label: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.buttonColors(containerColor = meetingColors.green, contentColor = meetingColors.page)
    val height = Modifier.heightIn(min = meetingSizes.touch)
    Button(onClick = onClick, modifier = height, shape = meetingButtonShape, colors = colors, elevation = null, contentPadding = meetingButtonPadding) {
        Text(label, style = meetingType.button)
    }
}

@Composable
private fun MeetingOutlinedButton(label: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent, contentColor = meetingColors.green)
    val height = Modifier.heightIn(min = meetingSizes.touch)
    val edge = BorderStroke(meetingSizes.border, meetingColors.line)
    Button(onClick = onClick, modifier = height, shape = meetingButtonShape, colors = colors, elevation = null, border = edge, contentPadding = meetingButtonPadding) {
        Text(label, style = meetingType.button)
    }
}

// Previews. Made-up data, copied from the prototype (MEET.m2 and MEET.m1), so
// the preview can be held beside design/screens/08-meeting-page.png.

private val meetingPreviewToday: LocalDate = LocalDate.parse("2026-12-24")

@Composable
private fun MeetingPreviewPage(content: @Composable () -> Unit) {
    Box(
        Modifier
            .fillMaxWidth()
            .background(meetingColors.page)
            .padding(start = meetingSpace.s14, top = meetingSpace.s8, end = meetingSpace.s14, bottom = meetingSpace.s20),
    ) { content() }
}

private fun previewKestrel(firstRaised: Boolean) = MeetingPageResponse(
    meeting = "m2",
    about = "port:kestrel",
    sections = listOf("goal", "open", "bring_up", "topics", "last"),
    goal = "Get the letter of credit form signed",
    open = listOf(
        MeetingCommitment("c1", "She was going to send updated forecasts. Nothing on record yet.", "them", "2026-11-18", "Quarterly call notes"),
    ),
    bringUp = listOf(
        MeetingBringUp("b1", "Congratulate them on the Air Force contract, in the news today", done = firstRaised),
        MeetingBringUp("b2", "Get the signed form back this week"),
        MeetingBringUp("b3", "How did the second product launch go?"),
    ),
    topics = listOf(
        MeetingTopic("t1", "“Are other sensor makers seeing the same Air Force demand?”", "Google News alert", "2026-12-24", "They make sensors"),
    ),
    last = listOf(
        MeetingLast("2026-11-18", "quarterly call. New supplier wants a letter of credit."),
        MeetingLast("2026-08-20", "second product was slipping to the fall."),
    ),
)

@Preview(name = "Meeting page, as in screen 08", widthDp = 412)
@Composable
private fun MeetingPagePreview() {
    MeetingPreviewPage {
        MeetingPageContent("Kestrel Optics, letter of credit", "Today, 2:00 PM", "Nina Cole, CFO", previewKestrel(false), "m2", meetingPreviewToday, {}, {}, {}, {})
    }
}

@Preview(name = "Meeting page, one thing raised", widthDp = 412)
@Composable
private fun MeetingPageRaisedPreview() {
    MeetingPreviewPage {
        MeetingPageContent("Kestrel Optics, letter of credit", "Today, 2:00 PM", "Nina Cole, CFO", previewKestrel(true), "m2", meetingPreviewToday, {}, {}, {}, {})
    }
}

@Preview(name = "Meeting page, no prep on record", widthDp = 412)
@Composable
private fun MeetingPageNoPrepPreview() {
    MeetingPreviewPage {
        MeetingPageContent("Vela Thermal check-in", "Today, 11:00 AM", "Sam Ortega, CFO", null, "m1", meetingPreviewToday, {}, {}, {}, {})
    }
}
