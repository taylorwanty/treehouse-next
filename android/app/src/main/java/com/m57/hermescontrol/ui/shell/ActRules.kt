package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. Act (Dec 24 prototype, design/screens/38 to 40): the three
// views, which cards each shows for the switch, and the two Daily cards.
// It reads the replies of work_rhythm() in work_rhythm.py (Punch) and
// habits_today() in daily_habits.py (Caesar). Tasks, deals and clients, outreach
// and ideas come from readers the app already has or Punch still has to write,
// so they arrive here as plain rows (see ASSUMPTIONS.md, "Match pass: Act, News
// and Chat"). Nothing here saves, sends or ticks anything by itself.

internal enum class ActSegment(val label: String) {
    COMMITMENTS("Commitments"),
    SUGGESTED("Suggested"),
    DAILY("Daily"),
}

/** The cards of Act, each with the heading the prototype gives it. */
internal enum class ActSection(val title: String, val work: Boolean) {
    TASKS("Tasks", true),
    MOVES("Deals and clients, your move", true),
    GROCERY("Grocery list", false),
    DECISIONS("Needs your decision", true),
    NO_REPLY("No reply after a week", true),
    DRAFTS("Drafts ready", true),
    FOLLOW_UPS("follow-ups to review", true),
    WAITING("Waiting for a reply", true),
    CLASS("Caesar", false),
    IDEAS("Ideas from Caesar", false),
    RHYTHM("Work rhythm", true),
    HABITS("Habits", false),
    MEALS("Meals", false),
}

internal const val ACT_TITLE = "Act"
internal const val ACT_SEE_ALL = "See all"
internal const val ACT_KEEP = "Keep"
internal const val ACT_STOP = "Stop it"
internal const val ACT_CAESAR_LIMIT = "Caesar stops at three suggestions a day."
internal const val ACT_LOG_WORKOUT = "Log"
internal const val ACT_LOG_MEAL = "Log meal"
internal const val ACT_NO_MEALS = "Nothing logged yet today."
internal const val ACT_EDIT = "Edit"
internal const val ACT_UNAVAILABLE = "Not known right now"
internal val WORK_RHYTHM_ROWS = listOf("briefing", "reach_out", "recaps", "moves")
internal val DAILY_HABITS = listOf("meditate", "voice_journal", "spanish", "reading", "morning_walk")

/**
 * The cards of one view, top to bottom, as the prototype orders them. Tasks is
 * the one card both sides share; every other card belongs to one side and is
 * left out when the switch shows the other.
 */
internal fun actSections(segment: ActSegment, mode: V83ShellMode): List<ActSection> {
    val all = when (segment) {
        ActSegment.COMMITMENTS -> listOf(ActSection.TASKS, ActSection.MOVES, ActSection.GROCERY, ActSection.DECISIONS)
        ActSegment.SUGGESTED -> listOf(
            ActSection.NO_REPLY, ActSection.DRAFTS, ActSection.FOLLOW_UPS, ActSection.WAITING,
            ActSection.CLASS, ActSection.IDEAS,
        )
        ActSegment.DAILY -> listOf(ActSection.RHYTHM, ActSection.HABITS, ActSection.MEALS)
    }
    return all.filter { section ->
        section == ActSection.TASKS || when (mode) {
            V83ShellMode.ALL -> true
            V83ShellMode.WORK -> section.work
            V83ShellMode.PERSONAL -> !section.work
        }
    }
}

/** A task as Act shows it. The caller fills it from the app's own tasks. */
internal data class ActTask(
    val id: String,
    val work: Boolean,
    val title: String,
    val due: String,
    val overdue: Boolean = false,
    val done: Boolean = false,
)

internal enum class ActTone { DIM, RED, GOLD }

/** Tasks for the switch, in the order given. A task of the other side is never shown. */
internal fun actTasks(tasks: List<ActTask>, mode: V83ShellMode): List<ActTask> = tasks.filter {
    it.id.isNotBlank() && it.title.isNotBlank() && when (mode) {
        V83ShellMode.ALL -> true
        V83ShellMode.WORK -> it.work
        V83ShellMode.PERSONAL -> !it.work
    }
}

/** The line under a task is red only while it is late and still open. */
internal fun actTaskTone(task: ActTask): ActTone = if (task.overdue && !task.done) ActTone.RED else ActTone.DIM

/** "3 follow-ups to review", the heading of the follow-ups card. */
internal fun actFollowUpsTitle(count: Int): String = "${count.coerceAtLeast(0)} ${ActSection.FOLLOW_UPS.title}"

/** "5 items, waiting for your review", or "Approved." once he has approved the list. */
internal fun actGroceryLine(items: Int, approved: Boolean): String = when {
    approved -> "Approved."
    else -> "${items.coerceAtLeast(0)} items, waiting for your review"
}

@Serializable
data class WorkRhythmRow(
    val key: String,
    val label: String,
    val done: Boolean? = null,
    val detail: String = "",
    val opens: String = "",
    val canTick: Boolean = false,
)

@Serializable
data class WorkRhythmResponse(
    val day: String,
    val note: String = "",
    val rows: List<WorkRhythmRow> = emptyList(),
    val done: Int = 0,
    val of: Int = 0,
)

internal data class ActDailyRow(val key: String, val label: String, val detail: String, val done: Boolean, val opens: String)

internal data class WorkRhythmView(val note: String, val rows: List<ActDailyRow>)

/**
 * The Work rhythm card, or null when the reply does not add up: a row the card
 * does not know, rows out of order or twice, a row that says it can be ticked
 * by hand, or counts that disagree with the rows. A row whose state is not
 * known is shown unticked with the server's own words.
 */
internal fun workRhythmView(response: WorkRhythmResponse): WorkRhythmView? {
    val rows = response.rows
    val places = rows.map { WORK_RHYTHM_ROWS.indexOf(it.key) }
    if (places.any { it < 0 } || places != places.sorted() || places.toSet().size != places.size) return null
    if (rows.any { it.canTick || it.label.isBlank() }) return null
    if (response.done != rows.count { it.done == true } || response.of != rows.count { it.done != null }) return null
    return WorkRhythmView(
        note = response.note,
        rows = rows.map { ActDailyRow(it.key, it.label, it.detail.ifBlank { ACT_UNAVAILABLE }, it.done == true, it.opens) },
    )
}

@Serializable
data class HabitRow(
    val key: String,
    val label: String,
    val done: Boolean? = null,
    val detail: String = "",
    val source: String? = null,
    val canUntick: Boolean = false,
)

@Serializable
data class HabitWorkouts(val count: Int? = null, val target: Int? = null, val met: Boolean? = null)

@Serializable
data class HabitsTodayResponse(
    val day: String,
    val side: String,
    val agent: String,
    val rows: List<HabitRow> = emptyList(),
    val done: Int? = null,
    val of: Int = 5,
    val workouts: HabitWorkouts = HabitWorkouts(),
    val line: String? = null,
)

internal data class HabitsView(val rows: List<ActDailyRow>, val workoutsLine: String, val workoutsMet: Boolean)

/** "1 of 3 this week"; with no target of his own the count stands alone. */
internal fun actWorkoutsLine(count: Int?, target: Int?): String = when {
    count == null || count < 0 -> ACT_UNAVAILABLE
    target == null || target <= 0 -> "$count this week"
    else -> "$count of $target this week"
}

/**
 * The Habits card, or null unless the reply is Caesar's and holds exactly the
 * five habits in their order. Workouts is a sixth row with its own weekly count.
 */
internal fun habitsView(response: HabitsTodayResponse): HabitsView? {
    if (response.side != "personal" || response.agent != "caesar") return null
    if (response.rows.map { it.key } != DAILY_HABITS || response.rows.any { it.label.isBlank() }) return null
    val workouts = response.workouts
    return HabitsView(
        rows = response.rows.map { ActDailyRow(it.key, it.label, it.detail.ifBlank { ACT_UNAVAILABLE }, it.done == true, "") },
        workoutsLine = actWorkoutsLine(workouts.count, workouts.target),
        workoutsMet = workouts.met == true,
    )
}
