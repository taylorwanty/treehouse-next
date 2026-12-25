package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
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

// Draft, not compiled. Thin screen over TripPageRules.kt. Mount it once per
// side: a work trip under AgentRoute.PUNCH, a personal one under
// AgentRoute.CAESAR. Nothing here books, buys or sends. The two plain links
// (Taylor, Dec 25) are handed back through onOpenLink with their fixed
// address; this file opens nothing itself, and the shell that mounts it opens
// the address in the phone's browser.
//
// Written Dec 24 against design/screens/33-trip-page.png and the prototype's
// markup, with every colour, text style, corner and space taken from
// TreehouseTokens. Top to bottom: the dates in the side's colour, the place,
// the dim line saying who is helping, a card each for Flight and Hotel with
// "Not booked" in the warning colour or a "Booked" tag, and on a step still
// to do the filled link ("Open Delta", "Open Marriott") beside the outlined
// "I booked it", as the prototype has them; "People to see" with "Draft"
// (outlined) on each row, and "After the trip".
// It knowingly does NOT look like picture 33 in three places, all written down
// in ASSUMPTIONS.md: the flight and hotel cards have no options and no prices;
// the dim line does not say where the trip came from; and "People to see" has
// no "Open times" line. The page's own edges, the Back row and the top bar
// belong to the shell around this and are not drawn here.

private val pageColors = TreehouseTokens.Colors
private val pageType = TreehouseTokens.Type
private val pageSpace = TreehouseTokens.Space
private val pageSizes = TreehouseTokens.Sizes
private val pageButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)
private val pageButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)

@Composable
internal fun TripPageContent(
    trip: TripSummary?,
    agent: AgentRoute,
    today: LocalDate,
    people: TripPeopleResponse?,
    onBooked: (tripId: String, step: String) -> Unit,
    onOpenLink: (address: String) -> Unit,
    onOpenPerson: (personId: String) -> Unit,
    onDraft: (tripId: String, personId: String) -> Unit,
    onPreviewDebrief: (tripId: String) -> Unit,
) {
    val view = trip?.let { tripPageView(it, agent, today, people) }
    if (view == null) {
        Text("This trip is unavailable right now.", style = pageType.small, color = pageColors.dim)
        return
    }
    val side = if (agent == AgentRoute.PUNCH) pageColors.work else pageColors.personal
    Column(Modifier.fillMaxWidth()) {
        Text(view.datesLine, style = pageType.label, color = side)
        Text(view.place, style = pageType.title, color = pageColors.ink, modifier = Modifier.padding(top = pageSpace.s2, bottom = pageSpace.s6))
        Text(view.helper, style = pageType.small, color = pageColors.dim, modifier = Modifier.padding(bottom = pageSpace.s14))
        for (step in view.steps) {
            TripPageCard {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(pageSpace.s12)) {
                    Text(step.title, style = pageType.cardTitle, color = pageColors.ink, modifier = Modifier.weight(1f))
                    if (step.booked) PrototypeTag(step.status) else Text(step.status, style = pageType.small, color = pageColors.gold)
                }
                if (!step.booked) {
                    Row(Modifier.padding(top = pageSpace.s12), horizontalArrangement = Arrangement.spacedBy(pageSpace.s8)) {
                        step.link?.let { link -> TripPageFilledButton(link.label) { onOpenLink(link.address) } }
                        TripPageOutlinedButton("I booked it") { onBooked(view.id, step.key) }
                    }
                }
            }
        }
        view.people?.let { card ->
            TripPageCard {
                Text(TRIP_PEOPLE_TITLE, style = pageType.cardTitle, color = pageColors.ink)
                card.empty?.let { Text(it, style = pageType.small, color = pageColors.dim) }
                card.rows.forEachIndexed { index, person ->
                    val last = index == card.rows.lastIndex && card.more == null
                    HorizontalDivider(thickness = pageSizes.border, color = pageColors.line)
                    Row(
                        Modifier.fillMaxWidth().heightIn(min = pageSizes.row).padding(top = pageSpace.s11, bottom = if (last) pageSpace.s2 else pageSpace.s11),
                        horizontalArrangement = Arrangement.spacedBy(pageSpace.s12),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        // The name and its line open the person; "Draft" is a button of its own beside them.
                        Column(Modifier.weight(1f).clickable(role = Role.Button, onClick = { onOpenPerson(person.id) })) {
                            Text(person.name, style = pageType.button, color = pageColors.ink)
                            Text(person.line, style = pageType.small, color = pageColors.dim)
                        }
                        if (person.offersDraft) TripPageOutlinedButton("Draft") { onDraft(view.id, person.id) }
                    }
                }
                card.more?.let { Text(it, style = pageType.small, color = pageColors.dim, modifier = Modifier.padding(top = pageSpace.s8)) }
            }
        }
        view.after?.let { words ->
            TripPageCard {
                Text(TRIP_AFTER_TITLE, style = pageType.cardTitle, color = pageColors.ink)
                Text(words, style = pageType.small, color = pageColors.dim)
                Row(Modifier.padding(top = pageSpace.s10)) {
                    TripPageOutlinedButton("Preview the trip debrief") { onPreviewDebrief(view.id) }
                }
            }
        }
    }
}

/** The shared card of the match passes (PrototypeCard, in HomeMatchContent.kt) with the 10 of space the prototype leaves under a card. */
@Composable
private fun TripPageCard(content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.padding(bottom = pageSpace.s10)) { PrototypeCard(content = content) }
}

/** The prototype's filled button: green, with the page's dark green for its words. */
@Composable
private fun TripPageFilledButton(label: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.buttonColors(containerColor = pageColors.green, contentColor = pageColors.page)
    val height = Modifier.heightIn(min = pageSizes.touch)
    Button(onClick = onClick, modifier = height, shape = pageButtonShape, colors = colors, elevation = null, contentPadding = pageButtonPadding) {
        Text(label, style = pageType.button)
    }
}

@Composable
private fun TripPageOutlinedButton(label: String, onClick: () -> Unit) {
    val colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent, contentColor = pageColors.green)
    val height = Modifier.heightIn(min = pageSizes.touch)
    val edge = BorderStroke(pageSizes.border, pageColors.line)
    Button(onClick = onClick, modifier = height, shape = pageButtonShape, colors = colors, elevation = null, border = edge, contentPadding = pageButtonPadding) {
        Text(label, style = pageType.button)
    }
}

// Previews. Made-up data, copied from the prototype (TRIP.sf, TRIP.wi and the
// three people of the San Francisco trip), to hold beside
// design/screens/33-trip-page.png, knowing the three differences listed above.
// A tap on a link does nothing in a preview.
// The people are in the order trip_people.py puts them (a prospect never
// contacted first), which is not the order of the picture. The dates behind
// "Last contact Oct 2" and the message sent three days ago are made up to fit.

private val tripPagePreviewToday: LocalDate = LocalDate.parse("2026-12-24")

private fun tripPagePreviewWork(left: List<String>) =
    TripSummary("sf", "work", "San Francisco", "planned", "2027-01-12", "2027-01-14", left = left, peopleToSee = 3)

private val tripPagePreviewPeople = TripPeopleResponse(
    trip = "sf",
    place = "San Francisco",
    people = listOf(
        TripPerson("prospect", "ana", "Ana Reyes", "Founder", "harbor", null, null, "Harbor Robotics", action = "draft", needsConfirmation = true),
        TripPerson("prospect", "priya", "Priya Shah", "Founder", "brightline", "2026-11-12", 61, "Dinner", outreach = "sent", sentOn = "2026-12-21"),
        TripPerson("quiet_contact", "jonah", "Jonah Kim", "Partner", null, "2026-10-02", 102, "Conference", action = "draft", needsConfirmation = true),
    ),
    note = TRIP_FOOTER,
)

@Composable
private fun TripPagePreviewPage(content: @Composable () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .background(pageColors.page)
            .padding(start = pageSpace.s14, top = pageSpace.s8, end = pageSpace.s14, bottom = pageSpace.s20),
    ) { content() }
}

@Preview(name = "Trip page, San Francisco, nothing booked (33)", widthDp = 412)
@Composable
private fun TripPageWorkPreview() {
    TripPagePreviewPage {
        TripPageContent(tripPagePreviewWork(listOf("flights", "hotel", "meetings")), AgentRoute.PUNCH, tripPagePreviewToday, tripPagePreviewPeople, { _, _ -> }, {}, {}, { _, _ -> }, {})
    }
}

@Preview(name = "Trip page, San Francisco, flight booked", widthDp = 412)
@Composable
private fun TripPageFlightBookedPreview() {
    TripPagePreviewPage {
        TripPageContent(tripPagePreviewWork(listOf("hotel", "meetings")), AgentRoute.PUNCH, tripPagePreviewToday, tripPagePreviewPeople, { _, _ -> }, {}, {}, { _, _ -> }, {})
    }
}

@Preview(name = "Trip page, Wisconsin, a personal trip", widthDp = 412)
@Composable
private fun TripPagePersonalPreview() {
    val trip = TripSummary("wi", "personal", "Wisconsin, family", "planned", "2027-07-02", "2027-07-06", left = listOf("flights"))
    TripPagePreviewPage {
        TripPageContent(trip, AgentRoute.CAESAR, tripPagePreviewToday, null, { _, _ -> }, {}, {}, { _, _ -> }, {})
    }
}
