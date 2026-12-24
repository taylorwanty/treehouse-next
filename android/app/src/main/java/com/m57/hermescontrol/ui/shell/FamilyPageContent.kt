package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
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

// Draft, not compiled. Thin screens over FamilyPageRules.kt. Personal side
// only: mount them under Caesar. Nothing here orders, buys or sends.
//
// Written Dec 24 against design/screens/34-family-and-friends.png and the
// prototype's markup, with every colour, text style, corner and space taken
// from TreehouseTokens. The list, top to bottom: the label in the personal
// colour, the title, "Coming up" (birthdays, then personal trips), "Keep in
// touch", and the dim line that says only Caesar sees this. A person's page
// (no picture; from the prototype's markup): who they are to Taylor in the
// personal colour, the name, the birthday line, "Add a note" (filled), "Gift
// ideas from Caesar" with "Pick" (outlined) on each, "What you’ve noted" and
// "Given before". The page's own edges, the Back row and the top bar belong to
// the shell around this and are not drawn here.

private val familyColors = TreehouseTokens.Colors
private val familyType = TreehouseTokens.Type
private val familySpace = TreehouseTokens.Space
private val familySizes = TreehouseTokens.Sizes
private val familyButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)
private val familyButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)

@Composable
internal fun FamilyPageContent(
    response: FamilyPageResponse?,
    agent: AgentRoute,
    today: LocalDate,
    trips: List<TripSummary>,
    onOpenPerson: (String) -> Unit,
    onOpenTrip: (TripRowView) -> Unit,
) {
    val view = response?.let { familyPageView(it, agent, today, trips) }
    if (view == null) {
        Text("Family and friends is unavailable right now.", style = familyType.small, color = familyColors.dim)
        return
    }
    Column(Modifier.fillMaxWidth()) {
        Text(view.label, style = familyType.label, color = familyColors.personal)
        Text(FAMILY_TITLE, style = familyType.title, color = familyColors.ink, modifier = Modifier.padding(top = familySpace.s2, bottom = familySpace.s14))
        if (view.comingUp.isNotEmpty() || view.trips.isNotEmpty()) {
            FamilyCard {
                Text(FAMILY_COMING_UP, style = familyType.cardTitle, color = familyColors.ink)
                view.comingUp.forEachIndexed { index, row ->
                    FamilyOpenRow(last = view.trips.isEmpty() && index == view.comingUp.lastIndex, onClick = { onOpenPerson(row.id) }) {
                        Text(row.title, style = familyType.button, color = familyColors.ink)
                        Text(row.line, style = familyType.small, color = familyColors.dim)
                        row.second?.let { Text(it, style = familyType.small, color = familyColors.dim) }
                    }
                }
                view.trips.forEachIndexed { index, trip ->
                    FamilyOpenRow(last = index == view.trips.lastIndex, onClick = { onOpenTrip(trip) }) {
                        Text(trip.title, style = familyType.button, color = familyColors.ink)
                        Text(trip.datesLine, style = familyType.small, color = familyColors.dim)
                        Text(trip.statusLine, style = familyType.small, color = if (trip.warn) familyColors.gold else familyColors.dim)
                    }
                }
            }
        }
        if (view.keepInTouch.isNotEmpty()) {
            FamilyCard {
                Text(FAMILY_KEEP_IN_TOUCH, style = familyType.cardTitle, color = familyColors.ink)
                view.keepInTouch.forEachIndexed { index, row ->
                    FamilyOpenRow(last = index == view.keepInTouch.lastIndex, onClick = { onOpenPerson(row.id) }) {
                        Text(row.title, style = familyType.button, color = familyColors.ink)
                        Text(row.line, style = familyType.small, color = familyColors.dim)
                    }
                }
            }
        }
        Text(view.foot, style = familyType.small, color = familyColors.dim)
    }
}

@Composable
internal fun FamilyPersonContent(
    response: FamilyPersonResponse?,
    agent: AgentRoute,
    personId: String,
    today: LocalDate,
    onAddNote: (personId: String) -> Unit,
    onPick: (personId: String, ideaId: String) -> Unit,
) {
    val view = response?.let { familyPersonView(it, agent, personId, today) }
    if (view == null) {
        Text("This page is unavailable right now.", style = familyType.small, color = familyColors.dim)
        return
    }
    Column(Modifier.fillMaxWidth()) {
        view.label?.let { Text(it, style = familyType.label, color = familyColors.personal) }
        Text(view.name, style = familyType.title, color = familyColors.ink, modifier = Modifier.padding(top = familySpace.s2, bottom = familySpace.s6))
        view.line?.let { Text(it, style = familyType.body, color = familyColors.ink) }
        Row(Modifier.padding(vertical = familySpace.s12), horizontalArrangement = Arrangement.spacedBy(familySpace.s8)) {
            val filled = ButtonDefaults.buttonColors(containerColor = familyColors.green, contentColor = familyColors.page)
            val touch = Modifier.heightIn(min = familySizes.touch)
            Button(onClick = { onAddNote(view.id) }, modifier = touch, shape = familyButtonShape, colors = filled, elevation = null, contentPadding = familyButtonPadding) {
                Text("Add a note", style = familyType.button)
            }
        }
        if (view.ideas.isNotEmpty()) {
            FamilyCard {
                Text(FAMILY_IDEAS_TITLE, style = familyType.cardTitle, color = familyColors.ink)
                view.ideas.forEachIndexed { index, idea ->
                    FamilyRowFrame(last = index == view.ideas.lastIndex, onClick = null) {
                        Column(Modifier.weight(1f)) {
                            Text(idea.name, style = familyType.button, color = familyColors.ink)
                            idea.about?.let { Text(it, style = familyType.small, color = familyColors.dim) }
                        }
                        if (idea.picked) {
                            // Already a task of his. The prototype has no picture of this; the words are the start of its toast.
                            Text("Added to tasks", style = familyType.small, color = familyColors.dim)
                        } else {
                            val outlined = ButtonDefaults.buttonColors(containerColor = Color.Transparent, contentColor = familyColors.green)
                            val edge = BorderStroke(familySizes.border, familyColors.line)
                            val touch = Modifier.heightIn(min = familySizes.touch)
                            Button(onClick = { onPick(view.id, idea.id) }, modifier = touch, shape = familyButtonShape, colors = outlined, elevation = null, border = edge, contentPadding = familyButtonPadding) {
                                Text("Pick", style = familyType.button)
                            }
                        }
                    }
                }
            }
        }
        FamilyCard {
            Text(FAMILY_NOTED_TITLE, style = familyType.cardTitle, color = familyColors.ink)
            for (note in view.notes) Text(note, style = familyType.body, color = familyColors.ink, modifier = Modifier.padding(top = familySpace.s6))
        }
        if (view.given.isNotEmpty()) {
            FamilyCard {
                Text(FAMILY_GIVEN_TITLE, style = familyType.cardTitle, color = familyColors.ink)
                for (gift in view.given) Text(gift, style = familyType.body, color = familyColors.ink, modifier = Modifier.padding(top = familySpace.s6))
            }
        }
    }
}

/** The shared card of the match passes (PrototypeCard, in HomeMatchContent.kt) with the 10 of space the prototype leaves under a card. */
@Composable
private fun FamilyCard(content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.padding(bottom = familySpace.s10)) { PrototypeCard(content = content) }
}

/** A row with a line above it. When it opens something, the whole row is the button and an arrow ends it. */
@Composable
private fun FamilyRowFrame(last: Boolean, onClick: (() -> Unit)?, content: @Composable RowScope.() -> Unit) {
    val whole = Modifier.fillMaxWidth().heightIn(min = familySizes.row)
    val tappable = if (onClick == null) whole else whole.clickable(role = Role.Button, onClick = onClick)
    HorizontalDivider(thickness = familySizes.border, color = familyColors.line)
    Row(
        tappable.padding(top = familySpace.s11, bottom = if (last) familySpace.s2 else familySpace.s11),
        horizontalArrangement = Arrangement.spacedBy(familySpace.s12),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        content()
        if (onClick != null) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = familyColors.dim, modifier = Modifier.size(familySizes.icon))
        }
    }
}

@Composable
private fun FamilyOpenRow(last: Boolean, onClick: () -> Unit, lines: @Composable ColumnScope.() -> Unit) {
    FamilyRowFrame(last = last, onClick = onClick) { Column(Modifier.weight(1f), content = lines) }
}

// Previews. Made-up data, copied from the prototype (KIN and TRIP.wi), so the
// list can be held beside design/screens/34-family-and-friends.png. The
// prototype's "Given before" lines ("Last birthday: building bricks") are
// worded differently here; see ASSUMPTIONS.md.

private val familyPreviewToday: LocalDate = LocalDate.parse("2026-12-24")

private val familyPreviewList = FamilyPageResponse(
    comingUp = listOf(FamilyComingUp("theo", "Theo", "Your nephew", "2027-01-16", 23, turns = 8, giftIdeas = 2)),
    keepInTouch = listOf(FamilyTouch("ruth", "Grandma Ruth", "Family", "2026-12-06", "called", 18, everyDays = 14, due = true)),
    people = 2,
)

private val familyPreviewTrips = listOf(
    TripSummary("wi", "personal", "Wisconsin, family", "planned", "2027-07-02", "2027-07-06", left = listOf("flights")),
)

private fun familyPreviewTheo(picked: Boolean) = FamilyPersonResponse(
    id = "theo",
    side = "personal",
    agent = "caesar",
    name = "Theo",
    relation = "Your nephew",
    birthday = FamilyBirthday("2027-01-16", 23, turns = 8),
    giftIdeas = listOf(
        FamilyGiftIdea("g1", "Model rocket kit", 3500, notedOn = "2026-12-20", picked = picked, taskId = if (picked) "t1" else null),
        FamilyGiftIdea("g2", "Marble run", 4500, notedOn = "2026-12-20"),
    ),
    ideasBy = "caesar",
    notes = listOf(
        FamilyNote("n1", "2026-12-01", "Loves space and anything with wheels."),
        FamilyNote("n2", "2026-11-20", "Already has the big train set."),
    ),
    given = listOf(
        FamilyGiven("2026-01-16", "birthday", "building bricks"),
        FamilyGiven("2025-12-25", "holiday", "dinosaur book"),
    ),
)

@Composable
private fun FamilyPreviewPage(content: @Composable () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .background(familyColors.page)
            .padding(start = familySpace.s14, top = familySpace.s8, end = familySpace.s14, bottom = familySpace.s20),
    ) { content() }
}

@Preview(name = "Family and friends (34)", widthDp = 412)
@Composable
private fun FamilyPagePreview() {
    FamilyPreviewPage { FamilyPageContent(familyPreviewList, AgentRoute.CAESAR, familyPreviewToday, familyPreviewTrips, {}, {}) }
}

@Preview(name = "Family and friends, one person", widthDp = 412)
@Composable
private fun FamilyPersonPreview() {
    FamilyPreviewPage { FamilyPersonContent(familyPreviewTheo(false), AgentRoute.CAESAR, "theo", familyPreviewToday, {}, { _, _ -> }) }
}

@Preview(name = "Family and friends, one person with a gift picked", widthDp = 412)
@Composable
private fun FamilyPersonPickedPreview() {
    FamilyPreviewPage { FamilyPersonContent(familyPreviewTheo(true), AgentRoute.CAESAR, "theo", familyPreviewToday, {}, { _, _ -> }) }
}
