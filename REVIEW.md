# Design review

Every module compared with `design/prototype.html`, the "Decisions to honor" in `BUILD_QUEUE.md`, and the two project documents (the Dec 24 design review and build plan). Done Dec 24, 2026. Checks that could be run are in `test_design_review.py`; they put the prototype's own made-up examples through the modules. Nothing here has run on the Mac or been seen on the Pixel.

Rows marked "Tested" were checked by running the prototype's examples. The other rows were compared by reading each module's rules and its own tests against the prototype; that is a weaker check.

## Decisions to honor
| Decision | Where | Result |
|---|---|---|
| Prospects added automatically, pre-seed through Series D, mainly West Coast | `prospects_auto.py` | Matches. The prototype's five fundings sort the same way: two added, Boston and the new fund kept in "All fundings" only, the Series E left out as too late. Tested. |
| Usual trip checklist: flights, hotel, meetings set up | `trip_plan.py` | Matches. Tested. |
| Headline check: Wall Street Journal, New York Times, The Economist; twice a day | `tools/headline_check.py` | Matches: 7 AM and 1 PM, as on the prototype's Routines page. Tested. |
| Five daily habits, including a morning walk in sunlight | none | **Gap.** No module holds the habits. `home_select.py` only knows a "habits" card exists. Queued as `daily_habits.py`. |

## Module by module
| Module | Against the prototype | Result |
|---|---|---|
| `home_select.py` | Morning leads with the Briefing; six cards is a ceiling; one headline; trips and birthdays wait for the evening "needs booking" card | Matches. |
| `resurface.py` | Returns by type, once, inside an existing card; one "waiting" count | Matches. |
| `portfolio_news.py` | Yours: all news. Colleagues: big changes only | **Fixed in the consistency review:** the prototype's one big change ("cuts a fifth of its staff") had counted as routine. |
| `meeting_prep.py` | Goal, Still open from last time, Bring up, Worth mentioning, What you've touched on | Matches, in that order. Tested. |
| `calendar_week.py` | "Looks open" per day, only in All; work copy dated | Six of the prototype's seven days match exactly. One differs (Sunday, since question 1 was answered; before that it was Tuesday). Tested. |
| `trip_plan.py` | Plan from a reminder, existing-trip check, lessons, debrief | Matched, with two gaps. **Fixed:** "I booked it" and the trip row's "No flight or hotel yet" had nothing behind them; `steps_left()` and `mark_step()` now record his word (nothing is booked). **Queued:** people worth seeing (`trip_people.py`). |
| `client_items.py` | A client with two open items; one record per action | Matches. **Fixed in the consistency review:** a stalled deal. |
| `projects.py` | Status, next step, who, decisions, chats per project | Matched, with one gap. **Fixed:** "Pick up where I left off" had no function; `pick_up()` opens the newest chat or hands back a fresh one. |
| `points_perks.py` | Credits that end, "I used it", balances with source and date | Matches, except question 2. |
| `work_rhythm.py` | Four rows, nothing to tick | Matches, word for word. Tested. |
| `deal_stage.py` | Seven stages, Stalled and Passed, whose move | Matches, word for word. Tested. See question 3. |
| `intro_paths.py` | "Best way in": Confirmed above Possible, source and date, plain "no known way in" | Matches. |
| `capture_route.py` | Name first, then words, then scope; a two-part message is split; unclear needs a pick | Matches. The prototype's word lists include made-up company words ("robotics", "forge"); the module leaves those out and takes known names from the phone instead. See question 4. |
| `attachments.py` | Photo, file, call recording; pick work or personal first in All; a call offers the existing recap | Matches, word for word. Tested. |
| `outreach_followup.py` | Drafts, one "Waiting on N replies" row, back after a week | Matches. |
| `prospects_auto.py` | "Punch added 2 companies", removable, "All fundings" | Matches. |
| `colleagues.py` | Their companies, investors they know, his notes | Matches. Tested wording. |
| `investment_plan.py` | Six questions; no comparison before his own plan | Matches, all six questions word for word. Tested. |
| `status_pages.py` | Connections, Routines (including a missed one), Usage | Matches. |
| `offline_states.py` | "Saved on your phone" while the Mac is away | Matches the design review's four states. The prototype's chat still shows its older five steps (Sent, Received, Working on it, Answered, Waiting for the Mac); the design review's four are the ones built. |
| `family_notes.py` | Birthday, gift ideas, given before, notes, keep in touch | Matches. |
| `tools/headline_check.py` | One confirmed headline, source and time, expires | Matches. |
| `tools/firm_list_import.py` | Not in the prototype; from the build plan's gate | Matches the gate: names only, his confirmation first, source and date kept. |

## Fixed in this review (each with tests in `test_design_review.py`)
1. `trip_plan.steps_left()` and `trip_plan.mark_step()`: what a trip still needs, and "I booked it" as his word only.
2. `projects.pick_up()`: "Pick up where I left off".

## Queued (too large to fix inside a review)
Added to `BUILD_QUEUE.md` under "From the design review":
1. `daily_habits.py`: the five habits and the weekly workout count. Caesar only.
2. `trip_people.py`: people worth seeing on a work trip (a prospect, a contact not seen in months, a colleague in that office). Punch only. Only the city and dates may cross to Caesar.
3. `investor_page.py`: who Taylor knows there, which portfolio companies the investor backs and who manages each, colleagues who know them, recent deals. Punch only.
4. `suggestions.py`: the build plan's one suggestion format (what, why, source and date, one action, Review later, Skip; about three a day).

## Questions for Taylor (all four answered Dec 24, 08:56 PT, as recorded in `BUILD_QUEUE.md`; applied with tests in `test_taylor_answers.py`)
1. **Time before a personal event.** On the prototype's Tuesday, "Looks open" stops at 5:00 PM before a 5:30 PM class. The module offers the half hour up to 5:30. Should open times stop short of a personal event, and by how much? **Answered:** yes, 30 minutes. `calendar_week.py` now stops open times 30 minutes before a personal event; work events have no gap. Tuesday now matches the prototype; Sunday now reads "until 4:30 PM" where the prototype says 5:00 PM (see `design/NOTES.md`).
2. **What points are worth.** The prototype says "About $1,260 toward travel" beside a balance. The module shows the balance only, because a value needs a rate from somewhere. Leave it out, or use a rate Taylor gives Caesar? **Answered:** balance only, no dollar value until he gives Caesar a rate. `points_perks.py` returns `worth: None` for every balance without his own rate.
3. **A closed deal moving to Portfolio.** The prototype says "Closed. Ready to move to Portfolio". Nothing proposes that move yet. Should Punch propose it for Taylor to confirm, the same way as a stage change? **Answered:** yes. `deal_stage.propose_portfolio()` proposes it and waits for him.
4. **The "+" sheet.** The design review suggests six choices; `capture_route.py` has eight kinds (remind, task, note, ask, post-meeting, company or person, meal, workout). Which six stay is not decided. **Answered:** Task or reminder, Note, Post-meeting, Meal, Workout, Ask. "Company or person" moves to search. `capture_route.KINDS` now holds those six.

## In the prototype but not in this repository, on purpose
The build plan puts these in later stages or keeps them in the existing app, so nothing was written and nothing is queued: meals and groceries, health and workouts logging, Money (accounts, spending, subscriptions), the News list with Saved and Read, tasks, events, the records check ("3 gaps worth filling"), the Trello link for the pipeline, flight and hotel prices with links out, and the trip page's "People to see" until `trip_people.py` exists.
