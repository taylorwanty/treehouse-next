package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. The five daily habits and the week's workouts, as the
// Dec 24 prototype lists them on Act's Daily view (design/screens/40-act-daily.png)
// and on the habits sheet. Personal side only: Caesar's. It is the rows only, for
// the Act screen or the sheet to place inside its own card or sheet.
// It takes the reply of habits_today() in daily_habits.py as plain values and
// reads nothing itself. A tap hands the habit's key back for the caller to save.
// Today only: no streaks.

internal data class DailyHabitLine(val key: String, val label: String, val done: Boolean?)

internal data class DailyHabits(val rows: List<DailyHabitLine>, val workouts: Int?, val workoutTarget: Int?)

/** The round tick of a habit: green with a dark tick when done, an empty ring when not, or when not known. */
@Composable
private fun HabitTick(done: Boolean) {
    if (done) {
        DealsCheck(done = true)
    } else {
        Box(
            Modifier.size(TreehouseTokens.Sizes.checkBox).clip(CircleShape)
                .background(TreehouseTokens.Colors.card).border(TreehouseTokens.Sizes.borderStrong, TreehouseTokens.Colors.dim, CircleShape),
            contentAlignment = Alignment.Center,
        ) {}
    }
}

/** firstDivider: true when a heading sits right above the rows, as in the sheet; false at the top of a card. */
@Composable
internal fun DailyHabitsRows(habits: DailyHabits?, firstDivider: Boolean, onTapHabit: (String) -> Unit, onLogWorkout: () -> Unit) {
    if (habits == null) {
        DealsDim("Habits are unavailable right now.")
        return
    }
    habits.rows.forEachIndexed { index, habit ->
        // A habit that is not known cannot be ticked from here: the tap would save over what was not read.
        DealsRow(divider = firstDivider || index > 0, onClick = if (habit.done != null) ({ onTapHabit(habit.key) }) else null) {
            HabitTick(habit.done == true)
            Box(Modifier.weight(1f)) { DealsBody(habit.label, strong = true) }
            DealsDim(habitDetail(habit.done))
        }
    }
    DealsRow(divider = firstDivider || habits.rows.isNotEmpty(), onClick = null) {
        val met = habits.workouts != null && habits.workoutTarget != null && habits.workouts >= habits.workoutTarget
        HabitTick(met)
        Column(Modifier.weight(1f)) {
            DealsBody("Workouts", strong = true)
            DealsDim(workoutsLine(habits.workouts, habits.workoutTarget))
        }
        DealsLineButton("Log", onLogWorkout)
    }
}
