package com.m57.hermescontrol.ui.shell

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import com.m57.hermescontrol.theme.TreehouseTokens

// Draft, not compiled. The Training and Food views of the Health page, written
// on Dec 24 from the prototype's markup: there is no reference picture of either.
// Personal side only: Caesar's. They take plain values and read nothing themselves.
// No Python module in treehouse-next returns workouts by type, recent classes or
// meals yet, so what fills these pages is still to be written.
// Every tap goes back to the caller. "View class" only opens the class.

internal data class WorkoutType(val name: String, val count: Int)

internal data class RecentClass(
    val id: String,
    /** "Monday, F45 lower body" */
    val title: String,
    /** "Squats, lunges, sled push, 45 min" */
    val detail: String,
    /** True when there is a class plan to open. */
    val hasPlan: Boolean,
)

internal data class HealthTrainingPage(
    val updated: String,
    val nudge: HealthNudge?,
    val workouts: Int?,
    val workoutTarget: Int?,
    val byType: List<WorkoutType>,
    /** The count a full bar stands for: 6 in the prototype. */
    val fullBar: Int,
    /** "Caesar: upper body is your gap." Empty leaves it out. */
    val caesarLine: String,
    val classes: List<RecentClass>,
)

internal data class HealthMeal(val id: String, val name: String, val calories: Int?)

internal data class CalorieDay(val letter: String, val calories: Int?)

internal data class HealthFoodPage(
    val updated: String,
    val totalSoFar: Int?,
    val meals: List<HealthMeal>,
    /** The six days before today, oldest first. Today is drawn after them as "Now". */
    val week: List<CalorieDay>,
)

@Composable
private fun CardHead(title: String, action: String, onAction: () -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.weight(1f)) { DealsHeading(title) }
        DealsLineButton(action, onAction)
    }
}

@Composable
internal fun HealthTrainingContent(
    page: HealthTrainingPage?,
    onBack: (() -> Unit)?,
    onChooseView: (HealthView) -> Unit,
    onViewClass: () -> Unit,
    onNotToday: () -> Unit,
    onLogWorkout: () -> Unit,
    onOpenClass: (String) -> Unit,
) {
    if (page == null) {
        DealsPage { DealsDim("Training is unavailable right now.") }
        return
    }
    DealsPage {
        PersonalPageHead(if (page.updated.isBlank()) "Health" else "Health · ${page.updated}", "Health", onBack)
        HealthViews(HealthView.TRAINING, onChooseView)
        page.nudge?.let { HealthNudgeCard(it, onViewClass, onNotToday) }
        DealsCard(null) {
            CardHead("Workouts", "Log workout", onLogWorkout)
            DealsDim(workoutsByTypeLine(page.workouts, page.workoutTarget))
            for (type in page.byType) PersonalBarRow(type.name, typeShare(type.count, page.fullBar), "${type.count}")
            if (page.caesarLine.isNotBlank()) Box(Modifier.padding(top = TreehouseTokens.Space.s8)) { DealsBody(page.caesarLine) }
        }
        if (page.classes.isNotEmpty()) DealsCard("Recent classes") {
            for (item in page.classes) {
                DealsRow(divider = true, onClick = if (item.hasPlan) ({ onOpenClass(item.id) }) else null) {
                    Column(Modifier.weight(1f)) {
                        DealsBody(item.title, strong = true)
                        if (item.detail.isNotBlank()) DealsDim(item.detail)
                    }
                    if (item.hasPlan) DealsChevron()
                }
            }
        }
    }
}

/** One day of the calorie chart: a purple bar from the foot of the chart, or a dashed box for a day with nothing logged. */
@Composable
private fun CalorieBar(calories: Int?, letter: String, faded: Boolean) {
    Column(
        Modifier.fillMaxHeight(),
        verticalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s4, Alignment.Bottom),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        val tall = calorieBarHeight(calories)
        if (tall != null) {
            val shape = RoundedCornerShape(
                topStart = TreehouseTokens.Radius.meter, topEnd = TreehouseTokens.Radius.meter,
                bottomEnd = TreehouseTokens.Radius.marker, bottomStart = TreehouseTokens.Radius.marker,
            )
            Box(
                Modifier.fillMaxWidth().height(tall.dp).alpha(if (faded) TreehouseTokens.Sizes.nowBarAlpha else 1f)
                    .clip(shape).background(TreehouseTokens.Colors.personal),
            )
        } else {
            // The prototype's "nothing logged" box: 18 tall, a dashed line the colour of quiet text.
            Canvas(Modifier.fillMaxWidth().height(TreehouseTokens.Sizes.iconCheck)) {
                val line = TreehouseTokens.Sizes.border.toPx()
                val corner = TreehouseTokens.Radius.meter.toPx()
                drawRoundRect(
                    color = TreehouseTokens.Colors.dim,
                    cornerRadius = CornerRadius(corner, corner),
                    style = Stroke(line, pathEffect = PathEffect.dashPathEffect(floatArrayOf(line * 3, line * 3))),
                )
            }
        }
        Text(letter, style = TreehouseTokens.Type.caption, color = TreehouseTokens.Colors.dim)
    }
}

@Composable
internal fun HealthFoodContent(
    page: HealthFoodPage?,
    onBack: (() -> Unit)?,
    onChooseView: (HealthView) -> Unit,
    onLogMeal: () -> Unit,
    onEditMeal: (String) -> Unit,
) {
    if (page == null) {
        DealsPage { DealsDim("Food is unavailable right now.") }
        return
    }
    DealsPage {
        PersonalPageHead(if (page.updated.isBlank()) "Health" else "Health · ${page.updated}", "Health", onBack)
        HealthViews(HealthView.FOOD, onChooseView)
        DealsCard(null) {
            CardHead("Meals", "Log meal", onLogMeal)
            caloriesSoFarLine(page.totalSoFar)?.let { DealsDim(it) }
            if (page.meals.isEmpty()) DealsDim("Nothing logged yet today.")
            page.meals.forEachIndexed { index, meal ->
                DealsRow(divider = index > 0, onClick = null) {
                    Column(Modifier.weight(1f)) {
                        DealsBody(meal.name, strong = true)
                        val line = mealLine(meal.calories)
                        if (line.isNotEmpty()) DealsDim(line)
                    }
                    DealsPlainButton("Edit") { onEditMeal(meal.id) }
                }
            }
        }
        DealsCard("Logged calories, last 7 days") {
            Row(
                Modifier.fillMaxWidth().padding(top = TreehouseTokens.Space.s12).height(TreehouseTokens.Sizes.weekChart),
                horizontalArrangement = Arrangement.spacedBy(TreehouseTokens.Space.s6),
            ) {
                for (day in page.week.takeLast(6)) Box(Modifier.weight(1f)) { CalorieBar(day.calories, day.letter, faded = false) }
                Box(Modifier.weight(1f)) { CalorieBar(page.totalSoFar, "Now", faded = true) }
            }
            Box(Modifier.padding(top = TreehouseTokens.Space.s8)) { DealsDim("Dashed means nothing was logged, not zero.") }
        }
    }
}
