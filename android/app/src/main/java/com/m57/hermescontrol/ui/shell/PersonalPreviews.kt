package com.m57.hermescontrol.ui.shell

import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview

// Draft, not compiled. Previews of the personal pages with the made-up data of
// design/prototype.html, so Punch can hold Android Studio's preview beside
// design/screens/35, 36, 37 and 40. Every name and number here is invented:
// no real health reading, balance or holding. Nothing is read, and every tap does nothing.
// Where Taylor's decisions differ from the prototype the previews follow the decisions:
// a points balance shows no value beside it, and the class card always says "View class".

private const val PHONE_WIDE = 412 // the width the reference pictures were taken at

private val previewNudge = HealthNudge(
    "F45 at 5:30 PM may fit your day",
    "Recovery is good, and you haven’t done upper body in 9 days. Based on the calendar Treehouse can see.",
    true,
)

private val previewHealth = HealthTodayPage(
    updated = "Today",
    rings = listOf(
        HealthRing(HealthRingKind.SLEEP, "Sleep", "88%", 88),
        HealthRing(HealthRingKind.RECOVERY, "Recovery", "74%", 74),
        HealthRing(HealthRingKind.LOAD, "Recent load", "Mid", 46),
    ),
    sleepLine = "Slept 7h 05m. Sleep debt is 40 min.",
    sourceLine = "Sample numbers, updated 7:02 AM. No wearable is connected yet.",
    nudge = previewNudge,
    week = listOf(68, 59, 82, 77, 61, 79, 74).mapIndexed { index, recovery -> HealthWeekDay("FSSMTWT".substring(index, index + 1), recovery) },
    compared = listOf(
        HealthCompared("Heart rate variability", "68", "usually 65", "normal"),
        HealthCompared("Resting heart rate", "57", "usually 58", "normal"),
    ),
    tonightLine = "Lights out by 10:30 PM for a 6:30 wake-up.",
    tonightReason = "Your first event tomorrow is at 9:00 AM.",
    checkIn = listOf(HealthCheckIn("Late caffeine", null), HealthCheckIn("Ate close to bedtime", false), HealthCheckIn("Feeling sore", true)),
)

private val previewLowDay = previewHealth.copy(
    rings = listOf(
        HealthRing(HealthRingKind.SLEEP, "Sleep", "66%", 66),
        HealthRing(HealthRingKind.RECOVERY, "Recovery", "34%", 34),
        HealthRing(HealthRingKind.LOAD, "Recent load", "High", 82),
    ),
    sleepLine = "Slept 5h 20m. Sleep debt is 2h 10m.",
    nudge = HealthNudge("Take it easy today", "Recovery is low. A walk or gentle yoga would suit you better than F45.", false),
    week = listOf(68, 59, 82, 77, 61, 79, 34).mapIndexed { index, recovery -> HealthWeekDay("FSSMTWT".substring(index, index + 1), recovery) },
    compared = listOf(
        HealthCompared("Heart rate variability", "41", "usually 65", "watch"),
        HealthCompared("Resting heart rate", "66", "usually 58", "watch"),
    ),
    tonightLine = "Lights out by 9:45 PM for a 6:30 wake-up.",
    tonightReason = "Earlier than usual, to pay back sleep.",
)

private val previewPerks = PointsPerks(
    endingSoon = 2,
    credits = listOf(
        PerkCredit("c1", "$150 event ticket credit", "Travel card · Jul to Dec", "Unused · ends Dec 31", true, false),
        PerkCredit("c2", "$300 travel credit", "Travel card · this year", "$180 used · $120 left · ends Dec 31", true, false),
        PerkCredit("c3", "$10 monthly ride credit", "Travel card · December", "Unused · ends Dec 31", false, false),
        PerkCredit("c4", "Free hotel night", "Hotel card · yearly", "Ends Mar 14", false, false),
    ),
    balances = listOf(
        PointsBalance("p1", "Card points", "Travel card", "84,200", null),
        PointsBalance("p2", "Hotel points", "Hotel program", "212,000", null),
        PointsBalance("p3", "Airline miles", "Airline program", "61,500", null),
    ),
)

private val previewMoney = MoneyPage(
    updated = "Later idea",
    perks = previewPerks,
    total = 146900,
    accounts = listOf(
        MoneyAccount("Checking", 8200), MoneyAccount("Brokerage", 41000), MoneyAccount("401(k)", 63000),
        MoneyAccount("Roth IRA", 22000), MoneyAccount("Employee stock", 15000), MoneyAccount("Credit cards", -2300),
    ),
    investmentsTotal = 141000,
    investments = listOf(
        MoneyShare("Brokerage", 41000, 141000, "29%"), MoneyShare("401(k)", 63000, 141000, "45%"),
        MoneyShare("Roth IRA", 22000, 141000, "16%"), MoneyShare("Employee stock", 15000, 141000, "11%"),
    ),
    spending = listOf(
        MoneyShare("Travel", 900, 900, "$900"), MoneyShare("Dining", 620, 900, "$620"),
        MoneyShare("Groceries", 410, 900, "$410"), MoneyShare("Subscriptions", 118, 900, "$118"),
    ),
    spendingNote = "Caesar: for the February trip, set aside $150 a week.",
)

private val previewNoPlan = InvestmentCheckPage(
    updated = "Later idea",
    sampleNote = "Made-up holdings. The real version waits for read-only account access.",
    hasPlan = false,
    answers = emptyList(),
    mix = emptyList(),
    mixNote = "",
    standsOut = "",
    standsOutInAct = false,
    newOnList = listOf("Alder Rail", "Bright Harbor Bank", "Cinder Power", "Delta Forge Tools", "Evergreen Freight")
        .map { ListedStock(it, "Not in any account", false) },
    newOnListNote = "You own none of these five.",
    offList = listOf(
        ListedStock("Fennel Foods", "Brokerage", false), ListedStock("Granite Cloud", "Brokerage", false),
        ListedStock("Hollis Health", "Roth IRA", true), ListedStock("Ivy Circuits", "Brokerage", false),
    ),
)

private val previewWithPlan = previewNoPlan.copy(
    hasPlan = true,
    answers = listOf(
        PlanAnswer("What is this money for, first?", "Freedom to stop working"),
        PlanAnswer("When might you need a good part of it?", "More than 10 years"),
        PlanAnswer("If it fell 25% in a year, what would you do?", "Do nothing"),
        PlanAnswer("How many months of cash do you want set aside?", "6"),
        PlanAnswer("What do you never want to own, or never sell?", "Nothing comes to mind"),
        PlanAnswer("How often do you want ideas?", "Monthly"),
    ),
    mix = listOf(
        MixRow("Large US companies", 62, 50), MixRow("Small US companies", 4, 12), MixRow("International", 15, 20),
        MixRow("Bonds", 14, 15), MixRow("Cash", 5, 3),
    ),
    mixNote = "Your company stock is left out.",
    standsOut = "Fundstrat favors small US companies right now. You have 4% against a sample target of 12%, and your 401(k) has none.",
)

private val previewHabits = DailyHabits(
    rows = listOf(
        DailyHabitLine("meditate", "Meditate", true), DailyHabitLine("voice_journal", "Voice journal", false), DailyHabitLine("spanish", "Spanish", true),
        DailyHabitLine("read", "Read 20 min", false), DailyHabitLine("morning_walk", "Morning walk in sunlight", false),
    ),
    workouts = 1,
    workoutTarget = 3,
)

// design/screens/35-health.png
@Preview(name = "35 Health, today", widthDp = PHONE_WIDE)
@Composable
private fun HealthTodayPreview() {
    HealthTodayContent(previewHealth, {}, {}, {}, {}, {}, { _, _ -> })
}

@Preview(name = "35 Health, a low-recovery day", widthDp = PHONE_WIDE)
@Composable
private fun HealthLowDayPreview() {
    HealthTodayContent(previewLowDay, {}, {}, {}, {}, {}, { _, _ -> })
}

// design/screens/36-investment-check.png
@Preview(name = "36 Investment check, no plan yet", widthDp = PHONE_WIDE)
@Composable
private fun InvestmentCheckPreview() {
    InvestmentCheckContent(previewNoPlan, {}, {}, {}, {}, {})
}

@Preview(name = "36 Investment check, with a plan", widthDp = PHONE_WIDE)
@Composable
private fun InvestmentCheckPlanPreview() {
    InvestmentCheckContent(previewWithPlan, {}, {}, {}, {}, {})
}

// design/screens/37-money-points-and-perks.png
@Preview(name = "37 Money, points and perks", widthDp = PHONE_WIDE)
@Composable
private fun MoneyPreview() {
    MoneyContent(previewMoney, {}, {}, {})
}

// design/screens/40-act-daily.png
@Preview(name = "40 Act, daily: the habits card", widthDp = PHONE_WIDE)
@Composable
private fun DailyHabitsPreview() {
    DealsPage {
        DealsCard("Habits") { DailyHabitsRows(previewHabits, true, {}, {}) }
    }
}

@Preview(name = "40 Habits when they could not be read", widthDp = PHONE_WIDE)
@Composable
private fun DailyHabitsUnknownPreview() {
    val unknown = previewHabits.copy(rows = previewHabits.rows.map { it.copy(done = null) }, workouts = null)
    DealsPage {
        DealsCard("Habits") { DailyHabitsRows(unknown, true, {}, {}) }
    }
}
