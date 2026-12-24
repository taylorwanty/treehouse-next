package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.tooling.preview.Preview
import com.m57.hermescontrol.theme.TreehouseTokens
import com.m57.hermescontrol.ui.common.ExpressiveButton as Button
import com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton

// Draft, not compiled. Thin screen over TripPlanRules.kt.
// Mount it once per side: with Punch's reply under AgentRoute.PUNCH, or with
// Caesar's reply under AgentRoute.CAESAR. There are no booking buttons here.
//
// Match pass, Dec 24: laid out against the prototype's markup for a trip that
// is still an idea ("Punch started a plan"), with every colour, text style,
// corner and space taken from TreehouseTokens. There is no reference picture of
// this state: design/screens/33-trip-page.png is the booked-or-not trip page,
// which has no draft here yet. Top to bottom: the dates in the side's colour,
// the place, the dim line saying where it came from, then one card: who
// started the plan (a small label in the side's colour), "Here’s what I’d line
// up", a row for each step with an empty round tick, the lessons used in the
// warning colour, the buttons, and the dim "Nothing is booked or sent" line.
// One button is not in the prototype: "Keep this plan". There the plan starts
// as soon as the reminder is saved; here a proposal waits for Taylor, so the
// card needs a way to say yes. See ASSUMPTIONS.md.

private val tripColors = TreehouseTokens.Colors
private val tripType = TreehouseTokens.Type
private val tripSpace = TreehouseTokens.Space
private val tripSizes = TreehouseTokens.Sizes
private val tripButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)
private val tripButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun TripPlanContent(
    response: TripPlanResponse?,
    agent: AgentRoute,
    onOpenTrip: (String) -> Unit,
    onKeepPlan: () -> Unit,
    onSetDates: () -> Unit,
    onDrop: () -> Unit,
) {
    when (val view = response?.let { tripPlanView(it, agent) }) {
        null -> Text("This trip plan is unavailable right now.", style = tripType.small, color = tripColors.dim)
        is TripPlanView.Open -> LaunchedEffect(view.tripId) { onOpenTrip(view.tripId) }
        is TripPlanView.Proposal -> Column(Modifier.fillMaxWidth()) {
            val side = if (agent == AgentRoute.PUNCH) tripColors.work else tripColors.personal
            Text(tripHeaderLine(view), style = tripType.label, color = side)
            Text(view.place, style = tripType.title, color = tripColors.ink, modifier = Modifier.padding(top = tripSpace.s2, bottom = tripSpace.s6))
            Text(view.sourceLine, style = tripType.small, color = tripColors.dim, modifier = Modifier.padding(bottom = tripSpace.s14))
            // The shared card of the match passes (PrototypeCard, in HomeMatchContent.kt).
            PrototypeCard {
                Text(view.heading, style = tripType.label, color = side)
                Text("Here’s what I’d line up", style = tripType.cardTitle, color = tripColors.ink)
                for (step in view.steps) {
                    // Every step is still to do (the rules refuse any other), so each has an empty tick and bold words.
                    Row(
                        Modifier.fillMaxWidth().padding(vertical = tripSpace.s7),
                        horizontalArrangement = Arrangement.spacedBy(tripSpace.s12),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Box(Modifier.size(tripSizes.checkBox).border(tripSizes.borderStrong, tripColors.dim, TreehouseTokens.Radius.round))
                        Text(step.label, style = tripType.strong, color = tripColors.ink, modifier = Modifier.weight(1f))
                    }
                }
                for (lesson in tripLessonLines(view)) {
                    Text(lesson, style = tripType.small, color = tripColors.gold, modifier = Modifier.padding(top = tripSpace.s10))
                }
                FlowRow(
                    Modifier.padding(top = tripSpace.s10),
                    horizontalArrangement = Arrangement.spacedBy(tripSpace.s8),
                    verticalArrangement = Arrangement.spacedBy(tripSpace.s8),
                ) {
                    val touch = Modifier.heightIn(min = tripSizes.touch)
                    val filled = ButtonDefaults.buttonColors(containerColor = tripColors.green, contentColor = tripColors.page)
                    val outlined = ButtonDefaults.buttonColors(containerColor = Color.Transparent, contentColor = tripColors.green)
                    val plain = ButtonDefaults.textButtonColors(contentColor = tripColors.green)
                    val edge = BorderStroke(tripSizes.border, tripColors.line)
                    Button(onClick = onSetDates, modifier = touch, shape = tripButtonShape, colors = filled, elevation = null, contentPadding = tripButtonPadding) {
                        Text("Set the dates", style = tripType.button)
                    }
                    Button(onClick = onKeepPlan, modifier = touch, shape = tripButtonShape, colors = outlined, elevation = null, border = edge, contentPadding = tripButtonPadding) {
                        Text("Keep this plan", style = tripType.button)
                    }
                    TextButton(onClick = onDrop, modifier = touch, shape = tripButtonShape, colors = plain, contentPadding = tripButtonPadding) {
                        Text("Drop this trip", style = tripType.button)
                    }
                }
                Text(view.footer, style = tripType.small, color = tripColors.dim, modifier = Modifier.padding(top = tripSpace.s10))
            }
        }
    }
}

// Previews. Made-up data, copied from the prototype (TRIP.sea, the Seattle
// idea from a reminder), plus the same card with a lesson from an earlier trip
// and a personal idea in Caesar's colour.

private fun tripPreviewSteps(side: String, lessonOn: String? = null) = buildList {
    add(TripStep("flights", "Flights", "to_do", if (lessonOn == null) emptyList() else listOf(lessonOn)))
    add(TripStep("hotel", "Hotel", "to_do"))
    if (side == "work") add(TripStep("meetings", "Meetings set up", "to_do"))
}

private fun tripPreviewIdea(side: String, place: String, weekOf: String, lesson: TripLesson? = null) = TripPlanResponse(
    action = "propose",
    needsConfirmation = true,
    plan = TripPlan(side, place, "r1", "2026-12-24", TripDates(weekOf = weekOf), tripPreviewSteps(side, lesson?.id), listOfNotNull(lesson)),
)

@Composable
private fun TripPreviewPage(response: TripPlanResponse, agent: AgentRoute) {
    Box(
        Modifier
            .fillMaxWidth()
            .background(tripColors.page)
            .padding(start = tripSpace.s14, top = tripSpace.s8, end = tripSpace.s14, bottom = tripSpace.s20),
    ) {
        TripPlanContent(response, agent, {}, {}, {}, {})
    }
}

@Preview(name = "Trip plan, Seattle idea from a reminder", widthDp = 412)
@Composable
private fun TripPlanIdeaPreview() {
    TripPreviewPage(tripPreviewIdea("work", "Seattle", "2027-02-08"), AgentRoute.PUNCH)
}

@Preview(name = "Trip plan, with a lesson from the last trip", widthDp = 412)
@Composable
private fun TripPlanLessonPreview() {
    val lesson = TripLesson("l1", "Fly in the night before", "change", "flights", "sf", null, "2027-01-14")
    TripPreviewPage(tripPreviewIdea("work", "Seattle", "2027-02-08", lesson), AgentRoute.PUNCH)
}

@Preview(name = "Trip plan, a personal idea", widthDp = 412)
@Composable
private fun TripPlanPersonalPreview() {
    TripPreviewPage(tripPreviewIdea("personal", "Wisconsin, family", "2027-06-28"), AgentRoute.CAESAR)
}
