package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

// Draft, not compiled. Family and friends (Dec 24 prototype, picture 34) and
// one person's page. Personal side only: it reads the replies of family_page()
// and person_page() in family_notes.py, and a reply shown under any agent but
// Caesar is refused. Nothing is ordered or bought from here. "Pick" hands the
// tap back; the server answers with a task for Taylor to confirm, and he does
// the ordering himself.

internal const val FAMILY_TITLE = "Family and friends"
internal const val FAMILY_COMING_UP = "Coming up"
internal const val FAMILY_KEEP_IN_TOUCH = "Keep in touch"
internal const val FAMILY_FOOT = "Only Caesar sees this. Add notes whenever something comes up, and he brings them back at the right time."
internal const val FAMILY_IDEAS_TITLE = "Gift ideas from Caesar"
internal const val FAMILY_NOTED_TITLE = "What you’ve noted"
internal const val FAMILY_GIVEN_TITLE = "Given before"
internal const val FAMILY_MAX_IDEAS = 3

@Serializable
data class FamilyComingUp(
    val id: String,
    val name: String,
    val relation: String? = null,
    val date: String,
    val days: Int,
    val turns: Int? = null,
    val today: Boolean = false,
    val giftIdeas: Int = 0,
    val picked: Int = 0,
)

@Serializable
data class FamilyTouch(
    val id: String? = null,
    val name: String? = null,
    val relation: String? = null,
    val lastContact: String? = null,
    val how: String? = null,
    val daysSince: Int? = null,
    val everyDays: Int,
    val due: Boolean,
)

@Serializable
data class FamilyPageResponse(val comingUp: List<FamilyComingUp> = emptyList(), val keepInTouch: List<FamilyTouch> = emptyList(), val people: Int)

@Serializable
data class FamilyBirthday(val date: String, val days: Int, val turns: Int? = null, val today: Boolean = false)

@Serializable
data class FamilyGiftIdea(
    val id: String,
    val name: String,
    val aboutCents: Int? = null,
    val why: String? = null,
    val notedOn: String,
    val picked: Boolean = false,
    val taskId: String? = null,
)

@Serializable
data class FamilyNote(val id: String, val on: String, val text: String)

@Serializable
data class FamilyGiven(val on: String, val occasion: String, val name: String)

@Serializable
data class FamilyPersonResponse(
    val id: String,
    val side: String,
    val agent: String,
    val name: String,
    val relation: String? = null,
    val birthday: FamilyBirthday? = null,
    val giftIdeas: List<FamilyGiftIdea> = emptyList(),
    val ideasBy: String,
    val notes: List<FamilyNote> = emptyList(),
    val given: List<FamilyGiven> = emptyList(),
    val keepInTouch: FamilyTouch? = null,
)

/** A row of the list: the name, a dim line, and for a birthday how many gift ideas are saved. */
internal data class FamilyRow(val id: String, val title: String, val line: String, val second: String?)

internal data class FamilyPageView(val label: String, val comingUp: List<FamilyRow>, val trips: List<TripRowView>, val keepInTouch: List<FamilyRow>, val foot: String)

internal data class FamilyIdeaRow(val id: String, val name: String, val about: String?, val picked: Boolean)

internal data class FamilyPersonView(
    val id: String,
    val label: String?,
    val name: String,
    val line: String?,
    val ideas: List<FamilyIdeaRow>,
    val notes: List<String>,
    val given: List<String>,
)

private val familyDay = DateTimeFormatter.ofPattern("EEE, MMM d", Locale.US)
private val familyShortDay = DateTimeFormatter.ofPattern("MMM d", Locale.US)
private val familyShortDayWithYear = DateTimeFormatter.ofPattern("MMM d, yyyy", Locale.US)

private fun familyDate(value: String?): LocalDate? = value?.let { runCatching { LocalDate.parse(it) }.getOrNull() }?.takeIf { it.toString() == value }

/** "Turns 8 on Sat, Jan 16" as the prototype words it. With no year on record no age is shown or guessed. Null when the birthday makes no sense. */
internal fun birthdayLine(date: String, days: Int, turns: Int?, isToday: Boolean, today: LocalDate): String? {
    val day = familyDate(date) ?: return null
    if (days < 0 || day != today.plusDays(days.toLong()) || isToday != (days == 0) || (turns != null && turns < 0)) return null
    val on = if (isToday) "today" else "on ${day.format(familyDay)}"
    return if (turns == null) "Birthday $on" else "Turns $turns $on"
}

/** "2 gift ideas saved", or null when there are none. */
internal fun giftIdeasLine(count: Int): String? = when {
    count <= 0 -> null
    count == 1 -> "1 gift idea saved"
    else -> "$count gift ideas saved"
}

/** "Last called Dec 6", "Last contact Dec 6" when how is not on record, "Never contacted". Null when it makes no sense. */
internal fun lastContactLine(touch: FamilyTouch, today: LocalDate): String? {
    if (touch.everyDays < 1) return null
    val raw = touch.lastContact
    if (raw == null) return if (touch.how == null && touch.daysSince == null && touch.due) "Never contacted" else null
    val last = familyDate(raw) ?: return null
    val since = touch.daysSince ?: return null
    if (since < 0 || last != today.minusDays(since.toLong()) || touch.due != (since >= touch.everyDays)) return null
    val word = when (touch.how) {
        "called" -> "Last called"
        "saw" -> "Last saw"
        "wrote" -> "Last wrote"
        null -> "Last contact"
        else -> return null
    }
    return "$word ${last.format(if (last.year == today.year) familyShortDay else familyShortDayWithYear)}"
}

/** "About $35", in whole dollars as the prototype shows it. Null with no price on record. */
internal fun aboutPrice(cents: Int?): String? {
    if (cents == null || cents < 0) return null
    val dollars = (cents + 50) / 100
    return "About $" + String.format(Locale.US, "%,d", dollars)
}

/** One line of "Given before": what it was for and the year, then the gift. */
internal fun givenLine(given: FamilyGiven): String? {
    val on = familyDate(given.on) ?: return null
    if (given.name.isBlank()) return null
    val what = when (given.occasion) {
        "birthday" -> "Birthday ${on.year}"
        "holiday" -> "Holiday ${on.year}"
        "other" -> on.format(familyShortDayWithYear)
        else -> return null
    }
    return "$what: ${given.name.trim()}"
}

/**
 * Family and friends, or null when the reply must not be shown: the screen is
 * not Caesar's, a person has no id or name or is listed twice, a birthday or a
 * last contact does not add up, birthdays are not soonest first, more gift
 * ideas are picked than there are, or a trip that is not a personal one is
 * handed in. Personal trips sit under "Coming up", after the birthdays.
 */
internal fun familyPageView(response: FamilyPageResponse, agent: AgentRoute, today: LocalDate, trips: List<TripSummary> = emptyList()): FamilyPageView? {
    if (agent != AgentRoute.CAESAR) return null
    val ids = response.comingUp.map { it.id }
    if (ids.toSet().size != ids.size || response.comingUp.map { it.days } != response.comingUp.map { it.days }.sorted()) return null
    val coming = response.comingUp.map { person ->
        if (person.id.isBlank() || person.name.isBlank()) return null
        if (person.giftIdeas !in 0..FAMILY_MAX_IDEAS || person.picked !in 0..person.giftIdeas) return null
        val line = birthdayLine(person.date, person.days, person.turns, person.today, today) ?: return null
        FamilyRow(person.id, person.name.trim(), line, giftIdeasLine(person.giftIdeas))
    }
    val touchIds = response.keepInTouch.map { it.id }
    if (touchIds.toSet().size != touchIds.size) return null
    val touch = response.keepInTouch.map { person ->
        val id = person.id?.takeIf { it.isNotBlank() } ?: return null
        val name = person.name?.trim()?.takeIf { it.isNotEmpty() } ?: return null
        FamilyRow(id, name, lastContactLine(person, today) ?: return null, null)
    }
    if (response.people < (ids + touchIds).toSet().size) return null
    val tripRows = trips.map { tripRowView(it, AgentRoute.CAESAR) ?: return null }
    if (tripRows.map { it.id }.toSet().size != tripRows.size) return null
    val count = response.comingUp.sumOf { it.giftIdeas }
    val label = when (count) {
        0 -> FAMILY_TITLE
        1 -> "$FAMILY_TITLE · 1 gift idea"
        else -> "$FAMILY_TITLE · $count gift ideas"
    }
    return FamilyPageView(label, coming, tripRows, touch, FAMILY_FOOT)
}

/**
 * One person's page, or null when the reply must not be shown: the screen is
 * not Caesar's, the reply is for someone else or not marked personal and
 * Caesar's, the ideas are not Caesar's or there are more than three, an idea
 * or a note is listed twice, or a date in it is not a date. The line under the
 * name is the birthday when there is one, else the last contact.
 */
internal fun familyPersonView(response: FamilyPersonResponse, agent: AgentRoute, personId: String, today: LocalDate): FamilyPersonView? {
    if (agent != AgentRoute.CAESAR || personId.isBlank() || response.id != personId) return null
    if (response.side != "personal" || response.agent != "caesar" || response.ideasBy != "caesar" || response.name.isBlank()) return null
    if (response.giftIdeas.size > FAMILY_MAX_IDEAS) return null
    if (response.giftIdeas.map { it.id }.toSet().size != response.giftIdeas.size || response.notes.map { it.id }.toSet().size != response.notes.size) return null
    val ideas = response.giftIdeas.map { idea ->
        if (idea.id.isBlank() || idea.name.isBlank() || familyDate(idea.notedOn) == null) return null
        if (idea.picked != (idea.taskId != null) || (idea.aboutCents != null && idea.aboutCents < 0)) return null
        FamilyIdeaRow(idea.id, idea.name.trim(), aboutPrice(idea.aboutCents), idea.picked)
    }
    if (response.notes.any { it.text.isBlank() || familyDate(it.on) == null }) return null
    val given = response.given.map { givenLine(it) ?: return null }
    val birthday = response.birthday?.let { birthdayLine(it.date, it.days, it.turns, it.today, today) ?: return null }
    val touch = response.keepInTouch?.let { lastContactLine(it, today) ?: return null }
    return FamilyPersonView(
        id = personId,
        label = response.relation?.trim()?.takeIf { it.isNotEmpty() },
        name = response.name.trim(),
        line = birthday ?: touch,
        ideas = ideas,
        notes = response.notes.map { it.text.trim() },
        given = given,
    )
}
