package com.m57.hermescontrol.ui.shell

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

// Draft, not compiled or run. The prototype's made-up data only.
class ActRulesTest {
    private fun rhythm() = WorkRhythmResponse(
        "2026-12-24", "Tracked for you from what you do. Nothing to tick off.",
        listOf(
            WorkRhythmRow("briefing", "Read the Morning Briefing", true, "Read", "briefing"),
            WorkRhythmRow("reach_out", "Reach out to someone", false, "0 sent today", "outreach"),
            WorkRhythmRow("recaps", "Recap today’s meetings", false, "1 of 2 recapped", "calendar"),
            WorkRhythmRow("moves", "Clear your moves on deals and clients", null, "", "deals"),
        ),
        1, 3,
    )

    private fun habits() = HabitsTodayResponse(
        "2026-12-24", "personal", "caesar",
        DAILY_HABITS.mapIndexed { i, key -> HabitRow(key, "Habit $i", i < 2, if (i < 2) "Done" else "Today") },
        2, 5, HabitWorkouts(1, 3, false),
    )

    @Test fun `the three views are in the order the prototype shows`() {
        assertEquals(listOf("Commitments", "Suggested", "Daily"), ActSegment.entries.map { it.label })
        assertEquals("Act", ACT_TITLE)
    }

    @Test fun `commitments in all shows tasks then moves then grocery then decisions`() {
        assertEquals(
            listOf("Tasks", "Deals and clients, your move", "Grocery list", "Needs your decision"),
            actSections(ActSegment.COMMITMENTS, V83ShellMode.ALL).map { it.title },
        )
    }

    @Test fun `work never shows a personal card and personal never a work one`() {
        for (segment in ActSegment.entries) {
            val work = actSections(segment, V83ShellMode.WORK)
            val personal = actSections(segment, V83ShellMode.PERSONAL)
            assertEquals(emptyList<ActSection>(), work.filter { !it.work })
            assertEquals(emptyList<ActSection>(), personal.filter { it.work && it != ActSection.TASKS })
            assertEquals(actSections(segment, V83ShellMode.ALL).toSet(), (work + personal).toSet())
        }
        assertEquals(listOf(ActSection.TASKS, ActSection.GROCERY), actSections(ActSegment.COMMITMENTS, V83ShellMode.PERSONAL))
        assertEquals(listOf(ActSection.RHYTHM), actSections(ActSegment.DAILY, V83ShellMode.WORK))
        assertEquals(listOf(ActSection.HABITS, ActSection.MEALS), actSections(ActSegment.DAILY, V83ShellMode.PERSONAL))
    }

    @Test fun `suggested keeps the outreach cards in the prototype order with Caesar after`() {
        assertEquals(
            listOf(ActSection.NO_REPLY, ActSection.DRAFTS, ActSection.FOLLOW_UPS, ActSection.WAITING, ActSection.CLASS, ActSection.IDEAS),
            actSections(ActSegment.SUGGESTED, V83ShellMode.ALL),
        )
        assertEquals("3 follow-ups to review", actFollowUpsTitle(3))
        assertEquals("0 follow-ups to review", actFollowUpsTitle(-2))
    }

    @Test fun `tasks follow the switch and only a late open task is red`() {
        val tasks = listOf(
            ActTask("t1", true, "Send Lattice Forge intro to Maya", "Due today"),
            ActTask("t2", true, "Reply to the Tidewater team", "Overdue since Monday", overdue = true),
            ActTask("t3", false, "Book the vet", "Due Friday"),
            ActTask("", true, "No id", "Due today"),
        )
        assertEquals(listOf("t1", "t2", "t3"), actTasks(tasks, V83ShellMode.ALL).map { it.id })
        assertEquals(listOf("t1", "t2"), actTasks(tasks, V83ShellMode.WORK).map { it.id })
        assertEquals(listOf("t3"), actTasks(tasks, V83ShellMode.PERSONAL).map { it.id })
        assertEquals(ActTone.RED, actTaskTone(tasks[1]))
        assertEquals(ActTone.DIM, actTaskTone(tasks[1].copy(done = true)))
        assertEquals(ActTone.DIM, actTaskTone(tasks[0]))
    }

    @Test fun `the grocery line counts items until he approves`() {
        assertEquals("5 items, waiting for your review", actGroceryLine(5, false))
        assertEquals("0 items, waiting for your review", actGroceryLine(-1, false))
        assertEquals("Approved.", actGroceryLine(5, true))
    }

    @Test fun `work rhythm shows the rows it is given and a row not known is unticked`() {
        val view = workRhythmView(rhythm())!!
        assertEquals("Tracked for you from what you do. Nothing to tick off.", view.note)
        assertEquals(WORK_RHYTHM_ROWS, view.rows.map { it.key })
        assertEquals(listOf(true, false, false, false), view.rows.map { it.done })
        assertEquals("Not known right now", view.rows[3].detail)
        assertEquals("1 of 2 recapped", view.rows[2].detail)
        assertEquals(listOf("briefing", "moves"), workRhythmView(rhythm().copy(rows = listOf(rhythm().rows[0], rhythm().rows[3]), of = 1))!!.rows.map { it.key })
    }

    @Test fun `work rhythm refuses a row that can be ticked by hand or counts that do not match`() {
        val ok = rhythm()
        assertNull(workRhythmView(ok.copy(rows = ok.rows.map { it.copy(canTick = true) })))
        assertNull(workRhythmView(ok.copy(done = 2)))
        assertNull(workRhythmView(ok.copy(of = 4)))
        assertNull(workRhythmView(ok.copy(rows = ok.rows.reversed())))
        assertNull(workRhythmView(ok.copy(rows = ok.rows + ok.rows[0], done = 2, of = 4)))
        assertNull(workRhythmView(ok.copy(rows = listOf(WorkRhythmRow("steps", "Steps")), done = 0, of = 0)))
    }

    @Test fun `habits are the five in order with workouts as a weekly count`() {
        val view = habitsView(habits())!!
        assertEquals(DAILY_HABITS, view.rows.map { it.key })
        assertEquals(listOf("Done", "Done", "Today", "Today", "Today"), view.rows.map { it.detail })
        assertEquals("1 of 3 this week", view.workoutsLine)
        assertEquals(false, view.workoutsMet)
        assertEquals("2 this week", actWorkoutsLine(2, null))
        assertEquals("Not known right now", actWorkoutsLine(null, 3))
    }

    @Test fun `habits refuse a reply from the work side or with a habit missing`() {
        assertNull(habitsView(habits().copy(side = "work")))
        assertNull(habitsView(habits().copy(agent = "punch")))
        assertNull(habitsView(habits().copy(rows = habits().rows.drop(1))))
        assertNull(habitsView(habits().copy(rows = habits().rows.reversed())))
    }
}
