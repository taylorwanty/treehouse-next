package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. Made-up numbers only.
class HealthMoreRulesTest {
    @Test fun `the line above the bars counts the week against the goal`() {
        assertEquals("1 of 3 this week. Last 30 days by type:", workoutsByTypeLine(1, 3))
        assertEquals("2 this week. Last 30 days by type:", workoutsByTypeLine(2, null))
        assertEquals("Not known right now. Last 30 days by type:", workoutsByTypeLine(null, 3))
    }

    @Test fun `a type bar is its count against a full bar and never more than full`() {
        assertEquals(5f / 6f, typeShare(5, 6), 0.0001f)
        assertEquals(1f, typeShare(9, 6), 0.0001f)
        assertEquals(0f, typeShare(0, 6), 0.0001f)
        assertEquals(0f, typeShare(3, 0), 0.0001f)
        assertEquals(0f, typeShare(-1, 6), 0.0001f)
    }

    @Test fun `a workout logged today says its kind and says when there are no details`() {
        assertEquals("Today, Yoga", loggedTodayTitle(" Yoga "))
        assertEquals("No details", loggedDetail(null))
        assertEquals("No details", loggedDetail("  "))
        assertEquals("Felt strong", loggedDetail(" Felt strong "))
    }

    @Test fun `calories so far are grouped in threes and left out when not known`() {
        assertEquals("About 1,000 cal logged so far. Unlogged meals aren’t counted.", caloriesSoFarLine(1000))
        assertEquals("About 380 cal logged so far. Unlogged meals aren’t counted.", caloriesSoFarLine(380))
        assertEquals("About 0 cal logged so far. Unlogged meals aren’t counted.", caloriesSoFarLine(0))
        assertNull(caloriesSoFarLine(null))
        assertNull(caloriesSoFarLine(-5))
    }

    @Test fun `a meal says its estimate or nothing`() {
        assertEquals("About 380 cal, estimated", mealLine(380))
        assertEquals("", mealLine(null))
        assertEquals("", mealLine(-1))
    }

    @Test fun `a day with nothing logged has no bar and a full day stays inside the chart`() {
        assertNull(calorieBarHeight(null))
        assertNull(calorieBarHeight(0))
        assertEquals(70f, calorieBarHeight(2100)!!, 0.0001f)
        assertEquals(1000f / 30f, calorieBarHeight(1000)!!, 0.0001f)
        assertEquals(72f, calorieBarHeight(3000)!!, 0.0001f)
    }
}
