package com.m57.hermescontrol.ui.shell

// Draft, not compiled. Wording and number rules for the Training and Food views
// of the Health page (Dec 24 prototype). Personal side only: Caesar's.
// Pure rules: nothing here fetches, saves or changes its inputs.

/** "1 of 3 this week. Last 30 days by type:" above the bars. */
internal fun workoutsByTypeLine(count: Int?, target: Int?): String = "${workoutsLine(count, target)}. Last 30 days by type:"

/** How full a type's bar is: its count against the largest count the bars are drawn to. */
internal fun typeShare(count: Int, most: Int): Float = if (most <= 0 || count <= 0) 0f else (count.toFloat() / most).coerceAtMost(1f)

/** "Today, Yoga" for a workout logged today. */
internal fun loggedTodayTitle(kind: String): String = "Today, ${kind.trim()}"

/** What he said about a workout, or "No details" when he said nothing. */
internal fun loggedDetail(note: String?): String = note?.trim().orEmpty().ifEmpty { "No details" }

private fun grouped(number: Int): String = number.toString().reversed().chunked(3).joinToString(",").reversed()

/**
 * "About 1,000 cal logged so far. Unlogged meals aren’t counted."
 * Null when the total is not known: no number is shown rather than a zero.
 */
internal fun caloriesSoFarLine(total: Int?): String? =
    if (total == null || total < 0) null else "About ${grouped(total)} cal logged so far. Unlogged meals aren’t counted."

/** "About 380 cal, estimated" under a meal. Empty for a meal with no estimate yet. */
internal fun mealLine(calories: Int?): String = if (calories == null || calories < 0) "" else "About $calories cal, estimated"

/**
 * How tall a day's bar is, in dp: one for every 30 calories, as the prototype draws it,
 * and never taller than 72 so it stays inside the chart. Null for a day with nothing
 * logged: that day gets the dashed box, which means "not logged", not zero.
 */
internal fun calorieBarHeight(calories: Int?): Float? =
    if (calories == null || calories <= 0) null else (calories / 30f).coerceAtMost(72f)
