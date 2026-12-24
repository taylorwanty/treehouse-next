package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

// Draft, not compiled. The meeting page (Dec 24 prototype, "meet:<id>").
// Work side only. It reads the reply of prepare() in meeting_prep.py and
// writes no text of its own. The existing ManualMeetingPrep.kt stays as it is;
// Punch decides whether this page extends it or sits beside it.

internal const val MEETING_PAGE_MAX_TOPICS = 2
internal const val MEETING_PAGE_MAX_LAST = 3

internal enum class MeetingSection(val wire: String, val title: String) {
    GOAL("goal", "Goal"),
    OPEN("open", "Still open from last time"),
    BRING_UP("bring_up", "Bring up"),
    TOPICS("topics", "Worth mentioning"),
    LAST("last", "What you’ve touched on"),
}

@Serializable
data class MeetingCommitment(
    val id: String,
    val text: String,
    val owner: String,
    val madeOn: String,
    val source: String,
    val taskId: String? = null,
)

@Serializable
data class MeetingBringUp(val id: String, val text: String, val done: Boolean = false, val taskId: String? = null)

@Serializable
data class MeetingTopic(val id: String, val question: String, val source: String, val asOf: String, val fits: String)

@Serializable
data class MeetingLast(val on: String, val text: String)

@Serializable
data class MeetingPageResponse(
    val meeting: String,
    val about: String? = null,
    val sections: List<String>,
    val goal: String? = null,
    val open: List<MeetingCommitment> = emptyList(),
    val bringUp: List<MeetingBringUp> = emptyList(),
    val topics: List<MeetingTopic> = emptyList(),
    val last: List<MeetingLast> = emptyList(),
    /** Counts of topics the server dropped, by reason. Not shown. */
    val leftOut: Map<String, Int> = emptyMap(),
)

internal data class MeetingAbout(val kind: String, val id: String)

internal data class MeetingPageView(
    val meeting: String,
    val about: MeetingAbout?,
    val sections: List<MeetingSection>,
    val goal: String?,
    val open: List<MeetingCommitment>,
    val bringUp: List<MeetingBringUp>,
    val topics: List<MeetingTopic>,
    val last: List<MeetingLast>,
)

private fun validDay(value: String): Boolean = runCatching { LocalDate.parse(value).toString() == value }.getOrDefault(false)

/** "deal:vela" or "port:kestrel". Anything else has no company to open. */
internal fun meetingAbout(about: String?): MeetingAbout? {
    val parts = about?.split(":") ?: return null
    if (parts.size != 2 || parts[0] !in setOf("deal", "port") || parts[1].isBlank()) return null
    return MeetingAbout(parts[0], parts[1])
}

/**
 * The page for one meeting, or null when there is no prep to show. A reply is
 * refused when it is for another meeting, lists a section it left empty (or
 * the reverse), puts sections out of order, offers more than two topics or a
 * topic that is not a question, or carries a commitment with no source.
 */
internal fun meetingPageView(response: MeetingPageResponse, meetingId: String): MeetingPageView? {
    if (response.meeting != meetingId || meetingId.isBlank()) return null
    val goal = response.goal?.trim()?.takeIf { it.isNotEmpty() }
    val present = MeetingSection.entries.filter { section ->
        when (section) {
            MeetingSection.GOAL -> goal != null
            MeetingSection.OPEN -> response.open.isNotEmpty()
            MeetingSection.BRING_UP -> response.bringUp.isNotEmpty()
            MeetingSection.TOPICS -> response.topics.isNotEmpty()
            MeetingSection.LAST -> response.last.isNotEmpty()
        }
    }
    if (present.isEmpty() || response.sections != present.map { it.wire }) return null
    if (response.topics.size > MEETING_PAGE_MAX_TOPICS || response.last.size > MEETING_PAGE_MAX_LAST) return null
    if (response.open.any { it.owner !in setOf("you", "them") || it.text.isBlank() || it.source.isBlank() || !validDay(it.madeOn) }) return null
    if (response.topics.any { !isMeetingQuestion(it.question) || it.source.isBlank() || it.fits.isBlank() || !validDay(it.asOf) }) return null
    if (response.bringUp.any { it.text.isBlank() } || response.last.any { it.text.isBlank() || !validDay(it.on) }) return null
    val ids = response.open.map { "c:" + it.id } + response.bringUp.map { "b:" + it.id } + response.topics.map { "t:" + it.id }
    if (ids.toSet().size != ids.size) return null
    // One record per action: a task shows once, under "Still open", never again under "Bring up".
    val tasks = response.open.mapNotNull { it.taskId }
    if (tasks.toSet().size != tasks.size || response.bringUp.any { it.taskId != null && it.taskId in tasks }) return null
    return MeetingPageView(meetingId, meetingAbout(response.about), present, goal, response.open, response.bringUp, response.topics, response.last)
}

internal fun isMeetingQuestion(text: String): Boolean = text.trim().trimEnd('"', '”', '’', '\'', ' ').endsWith("?")

/** "You promised · Nov 18 call notes · 2026-11-18" style line under a commitment. */
internal fun commitmentLine(commitment: MeetingCommitment): String =
    "${if (commitment.owner == "you") "You owe this" else "They owe this"} · ${commitment.source.trim()} · ${commitment.madeOn}"

private val meetingDay = DateTimeFormatter.ofPattern("MMM d", Locale.US)
private val meetingDayWithYear = DateTimeFormatter.ofPattern("MMM d, yyyy", Locale.US)

/** "Nov 18" in the year the page is read, "Nov 18, 2025" in any other. Null when the text is not a day. */
internal fun meetingDayLabel(day: String, today: LocalDate): String? {
    if (!validDay(day)) return null
    val date = LocalDate.parse(day)
    return date.format(if (date.year == today.year) meetingDay else meetingDayWithYear)
}

/** The dim line under a topic, as the prototype words it: "Google News alert, today". */
internal fun topicLine(topic: MeetingTopic, today: LocalDate): String {
    val day = when (topic.asOf) {
        today.toString() -> "today"
        today.minusDays(1).toString() -> "yesterday"
        else -> meetingDayLabel(topic.asOf, today) ?: topic.asOf
    }
    return "${topic.source.trim()}, $day"
}

/** A line of "What you’ve touched on", as the prototype words it: "Nov 18: quarterly call." */
internal fun lastLine(item: MeetingLast, today: LocalDate): String =
    "${meetingDayLabel(item.on, today) ?: item.on}: ${item.text.trim()}"

/** "Sam Ortega, CFO · 2 things to raise" under a meeting row on Home or Calendar. */
internal fun thingsToRaise(view: MeetingPageView): String {
    val count = view.bringUp.count { !it.done }
    return when (count) {
        0 -> "Nothing left to raise"
        1 -> "1 thing to raise"
        else -> "$count things to raise"
    }
}
