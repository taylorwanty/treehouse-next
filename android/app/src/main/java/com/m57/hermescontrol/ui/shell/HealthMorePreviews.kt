package com.m57.hermescontrol.ui.shell

import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview

// Draft, not compiled. Previews of the Training and Food views of the Health
// page with the made-up data of design/prototype.html. There is no reference
// picture of either view: set these beside the prototype itself (Intelligence,
// Health, then Training or Food). Every name and number here is invented.
// Nothing is read, and every tap does nothing.

private const val PHONE_WIDTH = 412 // the width the reference pictures were taken at

private val previewTraining = HealthTrainingPage(
    updated = "Today",
    nudge = HealthNudge(
        "F45 at 5:30 PM may fit your day",
        "Recovery is good, and you haven’t done upper body in 9 days. Based on the calendar Treehouse can see.",
        true,
    ),
    workouts = 1,
    workoutTarget = 3,
    byType = listOf(WorkoutType("Lower body", 5), WorkoutType("Cardio", 4), WorkoutType("Upper body", 1), WorkoutType("Yoga", 2)),
    fullBar = 6,
    caesarLine = "Caesar: upper body is your gap.",
    classes = listOf(
        RecentClass("class-1", "Monday, F45 lower body", "Squats, lunges, sled push, 45 min", true),
        RecentClass("class-2", "Saturday, yoga", "Gentle flow, 60 min", false),
    ),
)

private val previewFood = HealthFoodPage(
    updated = "Today",
    totalSoFar = 1000,
    meals = listOf(HealthMeal("meal-1", "Eggs and toast", 380), HealthMeal("meal-2", "Chicken rice bowl", 620)),
    week = listOf(1850, 2100, 0, 1920, 1780, 2040).mapIndexed { index, calories ->
        CalorieDay("FSSMTW".substring(index, index + 1), calories.takeIf { it > 0 })
    },
)

@Preview(name = "Health, Training", widthDp = PHONE_WIDTH)
@Composable
private fun HealthTrainingPreview() {
    HealthTrainingContent(previewTraining, {}, {}, {}, {}, {}, {})
}

@Preview(name = "Health, Training, a workout logged today and nothing to open", widthDp = PHONE_WIDTH)
@Composable
private fun HealthTrainingLoggedPreview() {
    val logged = RecentClass("class-3", loggedTodayTitle("Yoga"), loggedDetail(null), false)
    val page = previewTraining.copy(nudge = null, workouts = 2, classes = listOf(previewTraining.classes[0], logged, previewTraining.classes[1]))
    HealthTrainingContent(page, {}, {}, {}, {}, {}, {})
}

@Preview(name = "Health, Food", widthDp = PHONE_WIDTH)
@Composable
private fun HealthFoodPreview() {
    HealthFoodContent(previewFood, {}, {}, {}, {})
}

@Preview(name = "Health, Food, nothing logged yet today", widthDp = PHONE_WIDTH)
@Composable
private fun HealthFoodEmptyPreview() {
    HealthFoodContent(previewFood.copy(totalSoFar = null, meals = emptyList()), {}, {}, {}, {})
}
