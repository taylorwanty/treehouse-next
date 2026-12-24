package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. Home as the Dec 24 prototype shows it (design/screens/01
// to 03, 41 and 42). It reads the reply of select_home() in home_select.py for
// which cards show and in what order, and holds the prototype's wording for
// each card. It orders nothing itself: a reply it does not fully understand is
// refused. The app's own DynamicHomeRules.kt stays as it is; Punch decides
// whether this replaces it or sits beside it.

internal const val HOME_MATCH_CAP = 6
internal const val HOME_MATCH_HEADLINE_HELP = "Tap to read. It moves to News once you have."
internal const val HOME_MATCH_COPIED_NOTE = "Work meetings copied Friday. Newer invites may be missing."
internal const val HOME_MATCH_TOMORROW_EMPTY = "Pick up to three things. They lead your morning."

internal enum class HomeMatchBand(val wire: String, val greeting: String) {
    MORNING("morning", "Good morning"),
    MIDDAY("midday", "This afternoon"),
    EVENING("evening", "Wrap up the day"),
}

internal enum class HomeMatchSide { WORK, PERSONAL, BOTH }

/** The side of each card is read from the prototype's Home: which cards go when the switch says Work or Personal. */
internal enum class HomeMatchKind(val wire: String, val side: HomeMatchSide) {
    BRIEFING("briefing", HomeMatchSide.WORK),
    HEADLINE("headline", HomeMatchSide.PERSONAL),
    RETURNING("returning", HomeMatchSide.BOTH),
    TASKS("tasks", HomeMatchSide.BOTH),
    TODAY("today", HomeMatchSide.BOTH),
    NEXT("next", HomeMatchSide.BOTH),
    DEALS("deals", HomeMatchSide.WORK),
    NUDGE("nudge", HomeMatchSide.PERSONAL),
    RECAP("recap", HomeMatchSide.WORK),
    TOMORROW("tomorrow", HomeMatchSide.BOTH),
    PEOPLE("people", HomeMatchSide.WORK),
    READING("reading", HomeMatchSide.PERSONAL),
    NEEDS_BOOKING("needs_booking", HomeMatchSide.BOTH),
    HABITS("habits", HomeMatchSide.PERSONAL),
}

/** Top to bottom at each time of day. The same lists as ORDER in home_select.py; test_home_match.py holds them equal. */
internal val HOME_MATCH_ORDER: Map<HomeMatchBand, List<String>> = mapOf(
    HomeMatchBand.MORNING to listOf("briefing", "headline", "tasks", "today", "deals", "people", "reading", "habits"),
    HomeMatchBand.MIDDAY to listOf("headline", "returning", "next", "deals", "nudge", "recap", "tasks", "people", "habits"),
    HomeMatchBand.EVENING to listOf("headline", "returning", "tomorrow", "reading", "people", "needs_booking", "habits"),
)

@Serializable
data class HomeMatchCardRow(val kind: String, val rows: List<String> = emptyList(), val confirmed: Boolean = false)

@Serializable
data class HomeMatchResponse(
    val band: String,
    val cards: List<HomeMatchCardRow>,
    val headline: String? = null,
    /** Kinds the server dropped to keep six. Not shown. */
    val gaveWay: List<String> = emptyList(),
)

internal data class HomeMatchCard(val kind: HomeMatchKind, val title: String?, val returning: List<String>, val confirmed: Boolean)

internal data class HomeMatchView(val band: HomeMatchBand, val greeting: String, val cards: List<HomeMatchCard>, val headline: String?)

/** Null for a reply this does not fully understand, or one holding a card the switch must not show. */
internal fun homeMatchView(reply: HomeMatchResponse, mode: V83ShellMode): HomeMatchView? {
    val band = HomeMatchBand.entries.firstOrNull { it.wire == reply.band } ?: return null
    val order = HOME_MATCH_ORDER.getValue(band)
    if (reply.cards.size > HOME_MATCH_CAP) return null
    var last = -1
    val cards = mutableListOf<HomeMatchCard>()
    for (row in reply.cards) {
        val kind = HomeMatchKind.entries.firstOrNull { it.wire == row.kind } ?: return null
        val place = order.indexOf(row.kind)
        if (place <= last) return null // not on Home at this time of day, out of order, or twice
        last = place
        if (mode == V83ShellMode.WORK && kind.side == HomeMatchSide.PERSONAL) return null
        if (mode == V83ShellMode.PERSONAL && kind.side == HomeMatchSide.WORK) return null
        if (kind == HomeMatchKind.DEALS && mode != V83ShellMode.WORK) return null // in All, deals are one line inside tasks
        if (row.rows.any { it.isBlank() }) return null
        cards += HomeMatchCard(kind, homeMatchTitle(kind, band), row.rows, row.confirmed)
    }
    val shown = cards.any { it.kind == HomeMatchKind.HEADLINE }
    if (shown != (reply.headline != null) || reply.headline?.isBlank() == true) return null
    return HomeMatchView(band, band.greeting, cards, reply.headline)
}

/** The card's heading as the prototype words it. Null where the heading is made from the card's own contents. */
internal fun homeMatchTitle(kind: HomeMatchKind, band: HomeMatchBand): String? = when (kind) {
    HomeMatchKind.BRIEFING -> "Briefing"
    HomeMatchKind.TASKS -> when (band) {
        HomeMatchBand.MORNING -> "Today’s plan"
        HomeMatchBand.MIDDAY -> "Still to do"
        HomeMatchBand.EVENING -> "Still open"
    }
    HomeMatchKind.TODAY, HomeMatchKind.RETURNING -> "Today"
    HomeMatchKind.NEXT -> "Next"
    HomeMatchKind.DEALS -> "Deals and clients"
    HomeMatchKind.RECAP -> "Just out of a meeting?"
    HomeMatchKind.TOMORROW -> "Set up tomorrow"
    HomeMatchKind.PEOPLE -> if (band == HomeMatchBand.MORNING) "Reach out today" else "Follow-ups"
    HomeMatchKind.READING -> if (band == HomeMatchBand.EVENING) "Investment read" else "Morning reading"
    HomeMatchKind.NEEDS_BOOKING -> "Needs booking"
    HomeMatchKind.HEADLINE, HomeMatchKind.NUDGE, HomeMatchKind.HABITS -> null
}

/** The button at the top right of a card, or null for none. count is the number of deals and clients that need him. */
internal fun homeMatchAction(kind: HomeMatchKind, count: Int = 0): String? = when (kind) {
    HomeMatchKind.TODAY, HomeMatchKind.NEEDS_BOOKING -> "Calendar"
    HomeMatchKind.PEOPLE -> "Review all"
    HomeMatchKind.DEALS -> if (count > 0) "See all $count" else null
    HomeMatchKind.RECAP -> "Record"
    HomeMatchKind.TOMORROW -> "Plan it"
    else -> null
}

/** "Confirmed · Wall Street Journal · 11:02 AM". An unconfirmed headline carries no first word. */
internal fun homeHeadlineKicker(confirmed: Boolean, source: String, time: String): String? {
    if (source.isBlank() || time.isBlank()) return null
    return listOfNotNull(if (confirmed) "Confirmed" else null, source.trim(), time.trim()).joinToString(" · ")
}

/** The last row of the tasks card when the switch says All. Null when nothing needs him, or on Work and Personal. */
internal fun homeDealsLine(count: Int, mode: V83ShellMode): String? = when {
    mode != V83ShellMode.ALL || count < 1 -> null
    count == 1 -> "1 deal or client needs you" // guessed: the prototype only shows the plural
    else -> "$count deals and clients need you"
}

/** The "Morning Briefing, not read yet" row sits in the tasks card at midday only, and never on Personal. */
internal fun homeBriefingReminderShown(band: HomeMatchBand, mode: V83ShellMode, read: Boolean?): Boolean =
    band == HomeMatchBand.MIDDAY && mode != V83ShellMode.PERSONAL && read == false

/** "Sam Ortega, CFO · 2 things to raise". */
internal fun homeMeetingLine(who: String, toRaise: Int): String? {
    val raise = when {
        toRaise < 1 -> null
        toRaise == 1 -> "1 thing to raise" // guessed: the prototype only shows the plural
        else -> "$toRaise things to raise"
    }
    return listOfNotNull(who.trim().ifEmpty { null }, raise).joinToString(" · ").ifEmpty { null }
}

/** "Habits 2/5 · Workouts 1/3". Null when the counts make no sense. */
internal fun homeHabitsTitle(done: Int, habits: Int, workouts: Int, goal: Int): String? {
    if (habits < 1 || goal < 1 || done !in 0..habits || workouts < 0) return null
    return "Habits $done/$habits · Workouts $workouts/$goal"
}

/** Heading and dim line of the meals row: "2 meals logged" and "Last: Chicken rice bowl". */
internal fun homeMealsLines(meals: Int, last: String?): Pair<String, String>? {
    if (meals < 0 || (meals == 0) != last.isNullOrBlank()) return null
    return "$meals meals logged" to "Last: ${last?.trim() ?: "none yet"}"
}

/** The evening line: "0 tasks done · 0 messages sent · 2 of 5 habits · 2 meals logged". Work parts leave on Personal and the reverse. */
internal fun homeEveningTally(mode: V83ShellMode, tasksDone: Int, messagesSent: Int, habitsDone: Int, habits: Int, meals: Int): String? {
    if (tasksDone < 0 || messagesSent < 0 || meals < 0 || habits < 1 || habitsDone !in 0..habits) return null
    val work = mode != V83ShellMode.PERSONAL
    val personal = mode != V83ShellMode.WORK
    return listOfNotNull(
        "$tasksDone task${if (tasksDone == 1) "" else "s"} done",
        if (work) "$messagesSent message${if (messagesSent == 1) "" else "s"} sent" else null,
        if (personal) "$habitsDone of $habits habits" else null,
        if (personal) "$meals meals logged" else null,
    ).joinToString(" · ")
}

// What each card is given to show. The caller fills these from the readers
// Punch and Caesar already have; nothing here is fetched. A side the switch is
// not showing is simply left empty by the caller.

internal data class HomeMatchTask(val id: String, val title: String, val due: String, val overdue: Boolean = false, val done: Boolean = false)

internal data class HomeMatchMeeting(val id: String, val time: String, val title: String, val who: String = "", val toRaise: Int = 0, val opens: Boolean = true)

internal data class HomeMatchLink(val id: String, val title: String, val line: String? = null, val gold: String? = null, val second: String? = null)

internal data class HomeMatchHeadline(val confirmed: Boolean, val source: String, val time: String, val title: String)

internal data class HomeMatchFunded(val id: String, val name: String, val line: String, val inProspects: Boolean)

internal data class HomeMatchData(
    val dayLine: String,
    val briefingLine: String? = null,
    val briefingRead: Boolean? = null,
    val briefingReminder: String? = null,
    val funded: List<HomeMatchFunded> = emptyList(),
    val portfolioLine: String? = null,
    val tasks: List<HomeMatchTask> = emptyList(),
    val needYou: Int = 0,
    val meetings: List<HomeMatchMeeting> = emptyList(),
    val workCalendarNote: Boolean = false,
    val people: List<HomeMatchLink> = emptyList(),
    val reading: List<HomeMatchLink> = emptyList(),
    val booking: List<HomeMatchLink> = emptyList(),
    val returning: List<HomeMatchLink> = emptyList(),
    val deals: List<HomeMatchLink> = emptyList(),
    val headline: HomeMatchHeadline? = null,
    val nudgeTitle: String? = null,
    val nudgeBody: String? = null,
    val tomorrow: List<String> = emptyList(),
    val tomorrowNote: String? = null,
    val habitsTitle: String? = null,
    val habitsShare: Float = 0f,
    val meals: Pair<String, String>? = null,
    val tally: String? = null,
)
