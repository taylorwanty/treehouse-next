package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

// Draft, not compiled. Trip plan (Dec 24 prototype, "Punch started a plan").
// It reads the reply of start_plan() in trip_plan.py. One side at a time: a
// work trip belongs to Punch and a personal trip to Caesar, and a reply for
// the other side is refused. Nothing is booked, held or sent from this page.

internal const val TRIP_FOOTER = "Nothing is booked or sent. Each step waits for you."
internal const val TRIP_LESSON_USED = "I’ve planned around that."

@Serializable
data class TripDates(val start: String? = null, val end: String? = null, val weekOf: String? = null, val tentative: Boolean = true)

@Serializable
data class TripStep(val key: String, val label: String, val state: String, val lessons: List<String> = emptyList())

@Serializable
data class TripLesson(
    val id: String,
    val text: String,
    val kind: String,
    val step: String? = null,
    val fromTrip: String? = null,
    val fromPlace: String? = null,
    val savedOn: String? = null,
)

@Serializable
data class TripPlan(
    val side: String,
    val place: String,
    val fromReminder: String? = null,
    val notedOn: String? = null,
    val dates: TripDates,
    val steps: List<TripStep>,
    val lessonsUsed: List<TripLesson> = emptyList(),
)

@Serializable
data class TripPlanResponse(val action: String, val trip: String? = null, val needsConfirmation: Boolean = false, val plan: TripPlan? = null)

internal data class TripStepRow(val key: String, val label: String, val lessons: List<String>)

internal sealed interface TripPlanView {
    /** The trip already exists: open it. A second one is never made. */
    data class Open(val tripId: String) : TripPlanView

    /** A proposal. It is saved only after Taylor confirms it. */
    data class Proposal(
        val agent: AgentRoute,
        val place: String,
        val heading: String,
        val datesLine: String,
        val tentative: Boolean,
        val sourceLine: String,
        val steps: List<TripStepRow>,
        val footer: String,
        /** False while the trip is an idea with a week, or with no dates at all. */
        val datesSet: Boolean = false,
    ) : TripPlanView
}

private val tripDay = DateTimeFormatter.ofPattern("EEE, MMM d", Locale.US)
private val tripWeek = DateTimeFormatter.ofPattern("MMM d", Locale.US)
private fun tripDate(value: String?): LocalDate? = value?.let { runCatching { LocalDate.parse(it) }.getOrNull() }

internal fun tripSideFor(agent: AgentRoute): String = if (agent == AgentRoute.PUNCH) "work" else "personal"

/** Taylor's usual checklist: flights, hotel, and for work trips, meetings set up. */
internal fun tripChecklist(side: String): List<String>? = when (side) {
    "work" -> listOf("flights", "hotel", "meetings")
    "personal" -> listOf("flights", "hotel")
    else -> null
}

/** "Tue, Jan 12 to Thu, Jan 14", "Idea: week of Feb 8, dates not set" or "Dates not set". Null when the dates make no sense. */
internal fun tripDatesLine(dates: TripDates): String? {
    val start = tripDate(dates.start)
    val end = tripDate(dates.end)
    val week = tripDate(dates.weekOf)
    if ((dates.start != null && start == null) || (dates.end != null && end == null) || (dates.weekOf != null && week == null)) return null
    return when {
        start != null && end != null -> if (end.isBefore(start)) null else if (start == end) start.format(tripDay) else "${start.format(tripDay)} to ${end.format(tripDay)}"
        start != null || end != null -> null
        week != null -> "Idea: week of ${week.format(tripWeek)}, dates not set"
        else -> "Dates not set"
    }
}

/**
 * What to show for a "Start a trip plan" reply, or null when it must not be
 * shown: it is for the other side, it is a proposal that does not ask for
 * confirmation, its checklist is not Taylor's usual one, a step is already
 * marked as anything but to do, or a step cites a lesson the reply does not carry.
 */
internal fun tripPlanView(response: TripPlanResponse, agent: AgentRoute): TripPlanView? {
    if (response.action == "open") {
        val trip = response.trip?.takeIf { it.isNotBlank() } ?: return null
        return if (response.plan == null) TripPlanView.Open(trip) else null
    }
    val plan = response.plan ?: return null
    if (response.action != "propose" || !response.needsConfirmation || response.trip != null) return null
    if (plan.side != tripSideFor(agent) || plan.place.isBlank()) return null
    if (plan.steps.map { it.key } != tripChecklist(plan.side)) return null
    if (plan.steps.any { it.state != "to_do" || it.label.isBlank() }) return null
    val lessons = plan.lessonsUsed.associateBy { it.id }
    if (lessons.size != plan.lessonsUsed.size || plan.lessonsUsed.any { it.text.isBlank() || it.kind !in setOf("keep", "change") }) return null
    val datesLine = tripDatesLine(plan.dates) ?: return null
    val steps = plan.steps.map { step ->
        TripStepRow(step.key, step.label.trim(), step.lessons.map { id ->
            val lesson = lessons[id] ?: return null
            val from = lesson.fromPlace?.trim().orEmpty()
            (if (from.isEmpty()) "From your last trip: “${lesson.text.trim()}”" else "From your $from trip: “${lesson.text.trim()}”") + " $TRIP_LESSON_USED"
        })
    }
    val noted = tripDate(plan.notedOn)
    return TripPlanView.Proposal(
        agent = agent,
        place = plan.place.trim(),
        heading = "${agent.label} started a plan",
        datesLine = datesLine,
        tentative = plan.dates.tentative,
        sourceLine = (if (noted == null) "From your reminder" else "From your reminder on ${noted.format(tripDay)}") + ". ${agent.label} is helping with this one.",
        steps = steps,
        footer = TRIP_FOOTER,
        datesSet = plan.dates.start != null,
    )
}

/**
 * The coloured line above the place. The prototype shows an idea as "Idea: week
 * of Feb 8, dates not set" and nothing more; "tentative" is added only once
 * there are dates for it to say something about.
 */
internal fun tripHeaderLine(view: TripPlanView.Proposal): String =
    if (view.tentative && view.datesSet) "${view.datesLine} · tentative" else view.datesLine

/** Every lesson the plan used, in step order, each said once. The prototype shows them under the list, not inside it. */
internal fun tripLessonLines(view: TripPlanView.Proposal): List<String> = view.steps.flatMap { it.lessons }.distinct()
