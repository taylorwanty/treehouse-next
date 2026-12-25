package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

// Draft, not compiled. The trip page (Dec 24 prototype, picture 33, "trip:<id>").
// One side at a time: a work trip belongs to Punch and a personal trip to
// Caesar, and a trip for the other side is refused. "People to see" is work
// only and reads the reply of people_to_see() in trip_people.py.
// Nothing is booked, bought, held or sent from this page. Picture 33 shows
// flight and hotel options with prices, and a button on each card that opens
// the airline's or the hotel's site. Taylor, Dec 25: the two plain links are
// allowed, links only. So a step still to do carries one fixed link, the
// same two as LINKS in trip_plan.py, with nothing about the trip in it. The
// options and prices are still not here: nothing reads a price, and one may
// show only with the time it was checked. "I booked it" records his word
// and nothing else.

internal const val TRIP_PEOPLE_TITLE = "People to see"
internal const val TRIP_AFTER_TITLE = "After the trip"
internal const val TRIP_PAGE_MAX_PEOPLE = 5

@Serializable
data class TripPerson(
    val kind: String,
    val id: String,
    val name: String,
    val role: String? = null,
    val companyId: String? = null,
    val lastContact: String? = null,
    val daysQuiet: Int? = null,
    val source: String? = null,
    val outreach: String? = null,
    val sentOn: String? = null,
    val action: String? = null,
    val needsConfirmation: Boolean = false,
)

@Serializable
data class TripColleague(val kind: String, val id: String, val name: String, val office: String, val action: String, val needsTaylor: Boolean)

@Serializable
data class TripPeopleResponse(
    val trip: String,
    val place: String,
    val people: List<TripPerson> = emptyList(),
    /** Colleagues in that office. Read and checked, but the trip page in the prototype does not list them. */
    val colleagues: List<TripColleague> = emptyList(),
    val more: Int = 0,
    val counts: Map<String, Int> = emptyMap(),
    val leftOut: Map<String, Int> = emptyMap(),
    val note: String,
    val nobody: String? = null,
)

/** A plain link on a step still to do: its words and one fixed address. Opening it is his own tap and books nothing. */
internal data class TripStepLink(val label: String, val address: String)

/** The only two links the page has (Taylor, Dec 25). Fixed here, so no reply can put another address on the page. */
internal val TRIP_STEP_LINKS: Map<String, TripStepLink> = mapOf(
    "flights" to TripStepLink("Open Delta", "https://www.delta.com"),
    "hotel" to TripStepLink("Open Marriott", "https://www.marriott.com"),
)

/** "Flight" or "Hotel", with "Booked" or "Not booked" at the right. A step not booked offers its link and "I booked it". */
internal data class TripStepCard(val key: String, val title: String, val booked: Boolean, val status: String, val link: TripStepLink? = null)

internal data class TripPersonRow(val id: String, val name: String, val line: String, val offersDraft: Boolean)

internal data class TripPeopleCard(val rows: List<TripPersonRow>, val empty: String?, val more: String?)

internal data class TripPageView(
    val id: String,
    val agent: AgentRoute,
    val datesLine: String,
    val place: String,
    val helper: String,
    val steps: List<TripStepCard>,
    val people: TripPeopleCard?,
    /** The dim line of "After the trip". Null for a trip that is still an idea, which has no such card. */
    val after: String?,
)

private val tripPersonDay = DateTimeFormatter.ofPattern("MMM d", Locale.US)
private val tripPersonDayWithYear = DateTimeFormatter.ofPattern("MMM d, yyyy", Locale.US)
private fun tripPageDate(value: String?): LocalDate? = value?.let { runCatching { LocalDate.parse(it) }.getOrNull() }?.takeIf { it.toString() == value }

/** The card for one step of the checklist. Flights and hotel have one; "meetings" does not, because "People to see" stands for it. */
internal fun tripStepCard(key: String, left: List<String>): TripStepCard? {
    val title = when (key) {
        "flights" -> "Flight"
        "hotel" -> "Hotel"
        else -> return null
    }
    val booked = key !in left
    return TripStepCard(key, title, booked, if (booked) "Booked" else "Not booked", if (booked) null else TRIP_STEP_LINKS[key])
}

/**
 * The dim line under a person's name, as the prototype words it: "You wrote
 * today" or "Hasn’t replied to you" once a message is sent and unanswered,
 * else "Last contact Oct 2" or "Never contacted". Null when the row makes no sense.
 */
internal fun tripPersonLine(person: TripPerson, today: LocalDate): String? {
    val last = person.lastContact?.let { tripPageDate(it) ?: return null }
    if (last != null && last.isAfter(today)) return null
    return when (person.outreach) {
        "sent" -> {
            val sent = tripPageDate(person.sentOn) ?: return null
            if (sent.isAfter(today)) null else if (sent == today) "You wrote today" else "Hasn’t replied to you"
        }
        "draft", null -> when {
            person.sentOn != null -> null
            last == null -> "Never contacted"
            else -> "Last contact ${last.format(if (last.year == today.year) tripPersonDay else tripPersonDayWithYear)}"
        }
        else -> null
    }
}

/**
 * "People to see", or null when the reply must not be shown: it is for
 * another trip, it lists more people than the page takes, a person is listed
 * twice or is not a prospect or a quiet contact, or a draft is offered where
 * a message already exists or without asking for Taylor's go-ahead.
 */
internal fun tripPeopleCard(response: TripPeopleResponse, tripId: String, today: LocalDate): TripPeopleCard? {
    if (response.trip != tripId || response.more < 0 || response.people.size > TRIP_PAGE_MAX_PEOPLE) return null
    if (response.people.map { it.id }.toSet().size != response.people.size) return null
    if (response.colleagues.any { it.kind != "colleague" || it.name.isBlank() || it.action != "heads_up" || !it.needsTaylor }) return null
    val rows = response.people.map { person ->
        if (person.kind !in setOf("prospect", "quiet_contact") || person.id.isBlank() || person.name.isBlank()) return null
        val offers = person.action == "draft"
        if (person.action != null && !offers) return null
        if (offers != (person.outreach == null) || offers != person.needsConfirmation) return null
        TripPersonRow(person.id, person.name.trim(), tripPersonLine(person, today) ?: return null, offers)
    }
    val nobody = response.nobody?.trim()?.takeIf { it.isNotEmpty() }
    if ((nobody != null) != (rows.isEmpty() && response.colleagues.isEmpty())) return null
    val more = when (response.more) {
        0 -> null
        1 -> "1 more not shown."
        else -> "${response.more} more not shown."
    }
    return TripPeopleCard(rows, nobody, more)
}

/**
 * The trip page, or null when it must not be shown: the trip is for the other
 * side, is over or cancelled, or its row is refused; people are handed in for
 * a personal trip; or the people are refused. A trip with dates gets "After
 * the trip"; an idea does not.
 */
internal fun tripPageView(trip: TripSummary, agent: AgentRoute, today: LocalDate, people: TripPeopleResponse? = null): TripPageView? {
    val row = tripRowView(trip, agent) ?: return null
    if (people != null && agent != AgentRoute.PUNCH) return null
    val card = people?.let { tripPeopleCard(it, trip.id, today) ?: return null }
    val checklist = tripChecklist(trip.side) ?: return null
    return TripPageView(
        id = trip.id,
        agent = agent,
        datesLine = row.datesLine,
        place = row.title,
        helper = "${agent.label} is helping with this one.",
        steps = checklist.mapNotNull { tripStepCard(it, trip.left) },
        people = card,
        after = if (trip.status == "planned") "On your last day, ${agent.label} asks what worked and what to change. Your answers shape the next trip plan." else null,
    )
}
