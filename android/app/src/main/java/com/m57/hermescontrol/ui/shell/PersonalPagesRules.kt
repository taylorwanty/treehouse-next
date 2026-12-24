package com.m57.hermescontrol.ui.shell

// Draft, not compiled. Wording and number rules for the personal pages of the
// Dec 24 prototype: Health (Today), Investment check, Money with points and
// perks, and the daily habits. Personal side only: these pages are Caesar's,
// and nothing here may be shown from a work route.
// Pure rules: nothing here fetches, saves or changes its inputs.

internal enum class HealthBand { GOOD, MID, LOW }

/** The colour band of a recovery number, as the prototype's week chart draws it: under 40 low, under 67 mid. */
internal fun recoveryBand(recovery: Int): HealthBand? = when {
    recovery !in 0..100 -> null
    recovery < 40 -> HealthBand.LOW
    recovery < 67 -> HealthBand.MID
    else -> HealthBand.GOOD
}

/** "Normal" or "Watch" from health_day.py's compare value. Anything else shows no tag. */
internal fun compareTagLabel(compare: String?): String? = when (compare) {
    "normal" -> "Normal"
    "watch" -> "Watch"
    else -> null
}

/** How far round a ring is drawn, in degrees. A reading that is not known draws none. */
internal fun ringSweep(percent: Int?): Float = (percent?.coerceIn(0, 100) ?: 0) * 3.6f

/** Where a day's point sits across the week chart, as a share of its width. The prototype draws seven, 50 apart, in a box 336 wide. */
internal fun weekChartX(index: Int): Float = (18 + index.coerceIn(0, 6) * 50) / 336f

/** Where a recovery number sits down the week chart, as a share of its height (the prototype's box is 148 tall). */
internal fun weekChartY(recovery: Int): Float = (118 - recovery.coerceIn(0, 100)) / 148f

/** The quiet word beside a habit. Not known is said, never shown as not done. */
internal fun habitDetail(done: Boolean?): String = when (done) {
    true -> "Done"
    false -> "Today"
    null -> "Not known right now"
}

/** "1 of 3 this week". */
internal fun workoutsLine(count: Int?, target: Int?): String = when {
    count == null -> "Not known right now"
    target == null -> "$count this week"
    else -> "$count of $target this week"
}

/** The gold count at the top of Points and perks. */
internal fun endSoonLabel(count: Int): String = "${count.coerceAtLeast(0)} end soon"

/**
 * The quiet line under a balance. Taylor's decision (Dec 24): the balance only, and no
 * value beside it until he gives Caesar a rate. So worth is shown only when the reply carries one.
 */
internal fun balanceLine(program: String, worth: String?): String {
    val value = worth?.trim().orEmpty()
    return if (value.isEmpty()) program.trim() else "${program.trim()} · $value"
}

/** "$146,900", and "−$2,300" for what is owed, written as the prototype writes them. Whole dollars. */
internal fun dollars(amount: Long): String {
    val digits = (if (amount < 0) -amount else amount).toString()
    val grouped = digits.reversed().chunked(3).joinToString(",").reversed()
    return (if (amount < 0) "−" else "") + "$" + grouped
}

/** "28%": one account's share of the investments. Null when there is no total to take a share of. */
internal fun shareLabel(part: Long, total: Long): String? =
    if (total <= 0 || part < 0 || part > total) null else "${(part * 100 + total / 2) / total}%"

/** "Investments, $141,000". With a part missing there is no total (money_overview.py), and the title says only "Investments". */
internal fun investmentsTitle(total: Long?): String = if (total == null) "Investments" else "Investments, ${dollars(total)}"

/** "4%, plan 12%". */
internal fun mixLine(have: Int, plan: Int): String = "$have%, plan $plan%"

/** Gold when a share is five points or more from the plan, as the prototype marks it. */
internal fun mixStandsOut(have: Int, plan: Int): Boolean = (if (have > plan) have - plan else plan - have) >= 5

internal fun planCardTitle(hasPlan: Boolean): String = if (hasPlan) "Your goals are saved" else "You don’t have a plan yet"

internal fun planButtonLabel(hasPlan: Boolean): String = if (hasPlan) "Change my answers" else "Answer Caesar’s questions"

/** The first button on "What stands out". Review later puts it in Act for Taylor; nothing is traded. */
internal fun reviewLaterLabel(inAct: Boolean): String = if (inAct) "In Act" else "Review later"
