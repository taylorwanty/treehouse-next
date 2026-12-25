# Build spec, part 2: personal and shared screens

For Punch and Caesar, who build it, and for Taylor, who decides when each screen is done. Written Dec 24, 2026 from `design/prototype.html`, the decisions in `BUILD_QUEUE.md`, and the modules in this repository. Part 1 (`spec/work.md`) covers the work side.

## How to read this
- **What it shows** is the screen as the prototype draws it.
- **Rules** name the module and function that already hold each rule. Those are written and logic-tested with made-up data. None has run on the Mac or against the real app.
- **Still to supply** lists what no module here does: the reader behind each function, the wording an agent writes, and the Android screen. Personal readers are Caesar's and work readers are Punch's.
- **Done when** is a test Taylor does on his Pixel with the Mac running. A screen is done only when every step passes on the phone. Until then the words are: written and logic-tested (this repository), mounted (wired into the real app), seen on the Pixel (Taylor).

Every screen here follows the same rules, tested in `test_boundary.py`: work records go to Punch only and personal records to Caesar only; the owner check comes before any reader; nothing sends, books, buys or trades. An agent proposes and Taylor confirms. A fact shows its source and date, and something that could not be read says "Not known right now" instead of looking like zero, done or fine.

The made-up names in the tests below are the prototype's. On the Pixel, use whatever real record is in the same state. Guesses about the current app are in `ASSUMPTIONS.md`, by module.

---

## 1. Calendar

### What it shows
- "Today and next" stays the default. "This week" shows each day with work and personal events together, earliest first.
- In All, each day also lists "Looks open" times.
- The date the work calendar was copied, with "newer invites may be missing".
- Tapping a work event that has a meeting opens its meeting prep (part 1).

### Rules
- The Work and Personal switch filters the calendar without closing it. In Work the personal calendar is not read at all, and the reverse: `calendar_week.calendar_week()`.
- "Looks open" shows only in All, because it needs both calendars. It is a list of times and never says what fills the rest: `calendar_week.calendar_week()`.
- A time looks open when it is at least 90 minutes long, between 9:00 AM and 6:00 PM. Today starts from the next half hour; past days offer nothing: `calendar_week.open_times()`.
- An open time stops 30 minutes before a personal event (Taylor, Dec 24): `calendar_week.calendar_week()`.
- An all-day event blocks the whole day. A tentative event is shown and marked, and does not block.
- The work calendar is a copy. With no copy, or one older than 7 days, its events still show with their date but no open times are offered.
- Read-only. Nothing is booked, held or changed.

### Still to supply
- Punch: a reader for the dated work copy. Caesar: a reader for the live personal calendar.
- Event titles. The module returns ids, sides and times only; the phone asks each side for its own titles.
- The Android screen. `CalendarWeekContent.kt` is a draft.
- Taylor: the hours a day counts as open (9 to 6 is a guess, weekends included), and whether the work calendar is copied daily instead of weekly.

### Done when (on the Pixel)
1. Open Calendar, tap "This week", with the switch on All. *Each day shows work and personal events in time order, and the work copy's date is on screen.*
2. Find a day with a personal event in the afternoon. *The "Looks open" time before it ends 30 minutes before that event starts, and no open time is shorter than 90 minutes.*
3. Switch to Work, then Personal. *The calendar stays open. Work shows only work events, Personal only personal ones, and "Looks open" is gone in both.*
4. Tap a work meeting. *Its meeting prep opens.*
5. Try to change or add an event from this screen. *There is no way to.*

---

## 2. Trips

### What it shows
- A trips list. Each row: place, dates, and what is still open ("No flight or hotel yet", or "Booked"), plus how many people there are to see on a work trip.
- A reminder that mentions a trip offers "Start a trip plan".
- A trip page: the checklist (Flights, Hotel, and for work trips Meetings set up), any lesson from an earlier trip that shaped this plan, and for a work trip "People to see".
- On the trip's last day, one question: what worked and what to change.

### Rules
- A reminder whose words suggest a trip offers the plan: `trip_plan.mentions_trip()`.
- If the trip already exists (same place, overlapping dates), that trip opens. A second one is never made: `trip_plan.start_plan()`, `trip_plan.find_existing()`.
- The plan is a proposal with his usual checklist, kept only when he confirms. Dates from a reminder are tentative until he sets them: `trip_plan.start_plan()`.
- "I booked it" records his word. Nothing is booked for him and nothing checks a booking: `trip_plan.mark_step()`, `trip_plan.steps_left()`.
- Plain links that open Delta and Marriott (Taylor, Dec 25): one for flights and one for hotel while that step is still to do, each the site's front page with nothing about the trip in the address: `trip_plan.step_links()`. Links only; nothing books or buys. A price shows only with the time it was checked: `trip_plan.price_shown()`. No module here reads a price yet.
- The debrief is asked once, on the last day, and can be dismissed. He checks his answers before they are saved: `trip_plan.debrief_due()`, `trip_plan.lessons_from_debrief()`.
- Saved lessons shape the next plan, three at most, and the plan says which lesson it used: `trip_plan.pick_lessons()`.
- People to see, work trips only: someone at a company in Prospects, a contact not seen in about three months by the time of the trip, and a colleague in that city's office. Five people at most, plus a count of the rest: `trip_people.people_to_see()`.
- A person with no city on record, or no last-contact date, is left out and counted. Nobody is placed by guess: `trip_people.people_to_see()`.
- A prospect or contact offers "Draft"; Punch drafts and Taylor sends. Someone he has already written to, or who has a draft waiting, offers no second draft. A colleague offers only a heads-up, which is his own to write: `trip_people.people_to_see()`.
- Only the city and the dates of a work trip may be given to Caesar. Names, companies and meetings never are: `trip_people.for_caesar()`.

### Still to supply
- Punch: readers for work trips, lessons, work contacts (with a city each), Prospects, colleagues and outreach. Caesar: readers for personal trips and lessons.
- The words of each draft. No module here writes a message.
- Flight and hotel options. None are looked up here: prices need a real source and a checked time. The two plain links are allowed since Dec 25 (above); a link that searched his dates is not built.
- The Android screen. `TripPlanContent.kt` is a draft without "People to see" or the debrief.
- Taylor: whether a work trip's city and dates should show on the personal side at all.

### Done when (on the Pixel)
1. Add a reminder: "Seattle trip the week of Feb 8". *It is saved, and "Start a trip plan" is offered.*
2. Tap it. *A proposed plan appears with Flights, Hotel and Meetings set up, dates marked tentative, and the line "Nothing is booked or sent."*
3. Keep the plan, then add the same reminder again. *The existing Seattle trip opens. There is still one Seattle trip in the list.*
4. On the trip page, tap "I booked it" on Flights. *Flights no longer shows as open on the trip row; Hotel still does. Nothing was booked for you.*
5. Look at "People to see". *Each person is in that city and shows why they are listed (in Prospects, or last contact with its date). A colleague in that office is listed apart with a heads-up, not a draft.*
6. Tap "Draft" on one person. *A draft opens for you to edit. Nothing goes to them.*
7. Switch to Personal and ask Caesar what he knows about the Seattle trip. *At most the city and the dates. No names or companies.*
8. On a trip's last day. *You are asked once what worked and what to change, you see your answers before saving, and the next plan names the lesson it used.*

---

## 3. Family and friends

### What it shows
- "Coming up": birthdays in the next 45 days, soonest first, with how many days away and, when the year is known, the age the person turns.
- A person page: birthday, gift ideas from Caesar, what was given before, Taylor's notes, and "Keep in touch".
- "Keep in touch": only the people he asked to be reminded about, the ones due first.

### Rules
- Caesar only. A work record stops the page: `family_notes.family_page()`, `family_notes.person_page()`.
- A birthday with no year shows no age. None is guessed: `family_notes.next_birthday()`.
- Gift ideas: three at most, newest first. Something already given is not suggested again, and an idea he dismissed stays gone. A price is approximate and shows the date it was noted: `family_notes.gift_ideas()`.
- Picking an idea buys nothing. It proposes a task ("Order ... for ...") due five days before the birthday, saved only when he confirms. He orders it himself: `family_notes.pick_gift()`.
- Notes and past gifts are his own words, newest first: `family_notes.person_page()`.

### Still to supply
- Caesar: a reader for the people Taylor has told him about. No contacts or calendar connection is assumed.
- Where a gift's price comes from. No shop is looked up here.
- The wording of dates ("Turns 8 on Sat, Jan 16") and the Android screen. There is no Kotlin draft.

### Done when (on the Pixel)
1. Open Family and friends. *The next birthday is at the top with the right date and days away. A person whose birth year Caesar does not know shows no age.*
2. Open that person. *You see gift ideas, what you gave before, and your notes. Nothing you already gave appears as an idea.*
3. Pick a gift idea. *You are asked to confirm a task to order it. After you confirm, the task is in Act with a date a few days before the birthday. Nothing was ordered.*
4. Dismiss another idea, leave the page and come back. *It is still gone.*
5. Switch to Work. *None of this is visible.*

---

## 4. Health

### What it shows
- The five daily habits: Meditate, Voice journal, Spanish, Read 20 min, Morning walk in sunlight. Each is ticked or not for today.
- The week's workout count, kept apart from the habits, with his target when he has set one.
- One line on Home: "Habits 2/5 · Workouts 1/3 this week".
- Today: three readings (Sleep, Recovery, Recent load), each beside his usual and with the time it was last updated; last night in a line ("Slept 7h 05m. Sleep debt is 40 min."); heart rate variability and resting heart rate tagged Normal or Watch; recovery for the last seven days; tonight's lights-out.
- At most one class card from Caesar: "F45 upper body at 5:30 PM may fit your day", the reason, "View class" and "Not today".

### Rules
- Caesar only. Today only: nothing is overdue, yesterday's unticked habit is not shown, and no streak is kept: `daily_habits.habits_today()`.
- A tap ticks a habit and a second tap unticks it. A tick that came from somewhere other than his own tap (a saved journal entry, say) is not his to untick here: `daily_habits.tap_habit()`.
- An unlogged workout is not a missed one; the count says what was logged. With no target set the count stands alone: `daily_habits.log_workout()`, `daily_habits.habits_today()`.
- The week starts on Monday: `daily_habits.week_start()`.
- When check-ins could not be read, a row says "Not known right now". It is neither done nor not done: `daily_habits.habits_today()`.
- It reads yes or no check-ins and workout kinds only, never a journal entry.
- The file Taylor downloads from Whoop becomes one row per day: recovery, sleep, load and heart-rate variability. A bad row is reported with its line and left out, never guessed; an empty cell is "not known", never zero. Nothing is connected and nothing is saved: `whoop_csv.read_whoop_file()`.
- The Today view is built from those rows as they are, and no name in it belongs to one band. Sleep and Recovery are today's row; Recent load is yesterday's, the last full day. His usual is his own average over the 28 days before, and with fewer than 7 of them there is no usual. A reading more than a tenth worse than usual is tagged Watch. Sleep debt is the device's figure when the row has one, otherwise last night's shortfall, marked estimated. Lights-out is worked back from his own wake-up time and moves earlier, by at most an hour, only when sleep debt is an hour or more; with no wake-up time there is no suggestion. No row for today reads "Not known right now": `health_day.health_today()`.
- A class "may fit" only when it is today, where he is, and clear on his personal calendar with 30 minutes either side. Nothing on a rest day, once the weekly goal is met, or after "Not today". A low recovery reading from today holds a hard class back. Every reason ends "Based on the calendar Treehouse can see.": `class_suggestion.class_suggestion()`, `class_suggestion.decline()`.
- "View class" opens the class and says whether his personal calendar is clear; work is not covered. It never books: `class_suggestion.view_class()`.

### Still to supply
- Caesar: a reader for today's check-ins and the week's workouts, and the saving of each tap.
- Taylor: the weekly workout target (the prototype says 3, the older ledger says 4).
- The Android screen. There is no Kotlin draft.
- Not in this repository (the existing app, or a later stage of the build plan): meal logging and groceries, workout suggestions from recovery.
- Taylor: his approval before the rows from a Whoop file are kept anywhere (new health storage), and a first real file to check the headings against.
- Taylor: his wake-up time, and his own sleep goal if he wants one used when the file gives no sleep need. Caesar: the reader that hands the kept rows to the Today view. Steps so far, which the prototype shows, are not in the file and are not shown.
- A source of class times that Taylor approves; until then no class is suggested. Taylor: his rest days.

### Done when (on the Pixel)
1. Open Health, or tap the habits line on Home. *All five habits are listed in the order above, with today's state.*
2. Tap "Morning walk in sunlight", then tap it again. *It ticks, then unticks. The Home line's count follows each time.*
3. Log a workout. *This week's count goes up by one. The habit count does not change.*
4. Look for yesterday. *There is no "missed" mark, no streak and no backlog.*
5. Switch to Work. *The habits are not shown.*
6. After a file has been brought in today, open Health, Today. *Sleep, Recovery and Recent load each show a value, "usually" beside it, and when it was updated.*
7. Open Health, Today on a day with no file. *The three readings say "Not known right now". No older number is shown as today's.*

---

## 5. Money and points

### What it shows
- Points and perks: card credits with their end dates and what is left, soonest first; loyalty balances, each with its source and date.
- A reminder before an unused credit ends.
- Investment plan: Caesar's six questions about what the money is for, then, later, two or three mixes to choose from.
- Research opinions (a newsletter's list, a view on a kind of holding), kept apart from his own decisions.
- Money, a later idea: every account he has said yes to with its balance and date, everything together, his investments with each one's share, spending this month by kind, and the accounts still waiting for his OK.

### Rules
- Caesar only and read-only. Nothing is redeemed, booked, bought, sold or moved: `points_perks.points_perks()`, `investment_plan.plan_state()`.
- A balance comes from what he tells Caesar or a screenshot, so it shows its source and date. One older than 90 days is marked as possibly out of date: `points_perks.points_perks()`.
- Points and miles show the balance only. No dollar value until Taylor gives Caesar a rate (Taylor, Dec 24): `points_perks.points_perks()`.
- A credit that is unused or partly used gets a reminder 30, 7 and 1 days before it ends. "I used it" is his word. A missed reminder is caught up once, not once per missed step: `points_perks.credit_state()`, `points_perks.reminder_due()`.
- Points or cash for one cost: the numbers side by side, marked when he does not have enough points. It does not choose, and he books it himself: `points_perks.compare()`.
- The six questions can be answered before any account is connected: `investment_plan.answer()`.
- No comparison of what he owns against a target is shown until his own plan exists. Holdings are not even read before then: `investment_plan.plan_state()`.
- Choosing a mix is his own tap and moves nothing: `investment_plan.choose_mix()`.
- An opinion can be reviewed later or asked about. It never becomes a trade. Company stock is left out: `investment_plan.plan_state()`.
- Money: every account is read-only, and one that says otherwise stops the page. An account without the day he said yes is not shown and not added up. A reader hands over one total per account and per kind of spending; a record carrying an account number, a transaction, a holding or a sign-in detail is refused whole. A total is given only when every part of it is known, with the date of its oldest part; nothing is estimated. Company stock is shown and never gets a trade idea: `money_overview.money_overview()`.
- Caesar's AI model gets at most three short sentences, such as "Dining is up this month", with no amount, account or date: `money_overview.summary_for_model()`.
- Connecting an account is asked one at a time and changes nothing; only his exact yes hands back a record of his OK, always read-only. He sets the connection up himself: `money_overview.propose_connection()`, `money_overview.confirm_connection()`.

### Still to supply
- Caesar: readers for balances, credits, his answers, the offered mixes, his choice and research opinions; and the saving of each answer.
- The mixes themselves, each saying what it gives up. No module here writes one.
- The Android screens. There is no Kotlin draft.
- Money has rules only (`money_overview.py`). Still needed before any of it shows a real number: separate protected storage (build plan stage 5), Taylor's OK for each account, and the program on the Mac that adds each account up. Not built at all: holdings, subscriptions to review, and Caesar's savings suggestions.

### Done when (on the Pixel)
1. Open Points and perks. *Credits are listed with the one ending soonest first, each with an end date and what is left. Each balance shows where the number came from and its date, and no dollar value.*
2. Mark a credit "I used it". *It moves below the open ones and no more reminders come for it.*
3. Tell Caesar a new balance in chat, then reopen the page. *The new number shows with today's date and that you told him.*
4. Open the investment plan before choosing a mix. *You see the six questions and the line "No comparison is shown until you have your own plan." No holdings and no targets.*
5. Answer one question by voice or text. *Your answer is shown back and the next question comes up.*
6. Open a research opinion. *The only choices are to review it later or ask Caesar. There is no way to trade.*

---

## 6. Chat and attachments

### What it shows
- The chat box "+": Photo or screenshot, File, and, for Punch, Call recording or meeting notes.
- In All, a first question: "Is this work or personal? It only goes to that agent."
- For a call recording: "This looks like a call", with "Run the recap" or "Just attach it".
- Under each message, one of four states (see Offline).

### Rules
- The destination is chosen before anything is attached. In Work it is Punch and in Personal it is Caesar. In All he picks first, and until he does nothing is planned: `attachments.attach_options()`.
- An attachment only goes to that agent's chat. A chat from the other side is refused: `attachments.plan_attachment()`.
- A call recording is a work choice. It offers the existing Post-meeting recap, not a second summarizer, and nothing is chosen for him: `attachments.plan_attachment()`.
- It decides from a kind, a file name and a size. The file's contents never reach it. A file too large, or of a kind not accepted, is refused before any upload: `attachments.plan_attachment()`.

### Still to supply
- Uploads themselves. Chat attachments are not enabled in the live app today (BUG-11 in the technical appendix); this piece decides where a file may go and does not make uploads possible.
- A way for the caller to say which open chat belongs to which agent.
- One size limit. This module says 25 MB and the phone's existing limit is 10 MB.
- The Android screen. `ChatAttachContent.kt` is a draft.

### Done when (on the Pixel)
1. In All, tap "+" in the chat box. *You are asked work or personal before anything else. No file picker opens first.*
2. Pick Personal. *Photo and File are offered. Call recording is not.*
3. Attach a photo to Caesar's chat. *It appears in Caesar's chat only. Punch's chat does not show it.*
4. In Work, choose Call recording and pick a recording. *You are offered "Run the recap" or "Just attach it". Nothing has run yet, and any message you were typing is still there.*
5. Choose "Run the recap". *The same recap you get from Post-meeting download arrives, with proposed tasks for you to approve.*

---

## 7. Quick add

### What it shows
- The "+" sheet with six choices: Task or reminder, Note, Post-meeting, Meal, Workout, Ask (Taylor, Dec 24). "Company or person" moves to search.
- Before anything is saved or sent, where it will go (Punch or Caesar), with a way to switch.
- "Work or personal? Pick one." when the words do not decide it.

### Rules
- He always sees where an item goes before it is saved, and can change it: `capture_route.route()`, `capture_route.pick()`.
- Order: his own pick, then a kind that belongs to one agent (Post-meeting is Punch's; Meal and Workout are Caesar's), then an agent's name said first, then the words, then the switch: `capture_route.route()`, `capture_route.where()`.
- Words from both sides, or from neither side in All, need a pick. An item waiting for a pick is given to nobody: `capture_route.for_agent()`.
- One message with a work half and a personal half is split in two, and each agent gets only its own half: `capture_route.route()`, `capture_route.for_agent()`.
- The decision is made on the phone from fixed word lists and names already there. Work words are never handed to Caesar to be sorted, and the reverse.

### Still to supply
- The saving and sending. Nothing here does either; the caller gives each agent its own parts after Taylor confirms.
- The lists of known names on the phone (companies for work, family for personal), and Taylor's real words: the word lists are short and come from the prototype.
- The Android sheet. There is no Kotlin draft for quick add.

### Done when (on the Pixel)
1. Tap "+". *Exactly six choices, as listed above.*
2. In All, add a note: "Call the vet about the dog". *It shows Caesar as the destination before you save.*
3. Add a note: "Punch, remind me to send the term sheet". *It shows Punch.*
4. Add a note with nothing work or personal in it, such as "Remember the blue folder". *You are asked to pick. Close the sheet without picking: nothing was saved to either agent.*
5. In chat, in All, type "Prep for the Kestrel meeting and log two eggs for breakfast". *It is shown as two parts, one for each agent. After sending, Punch's chat has only the meeting half and Caesar's only the breakfast half.*
6. Tap the destination on any item and switch it. *It goes where you switched it.*

---

## 8. Projects

### What it shows
- A projects list: name, the agent's one-line status, how many are open and how many are waiting on Taylor.
- A project page: status, next step, who is on it, decisions so far, and its own chats, newest first.
- "Pick up where I left off" and "New chat in this project".

### Rules
- One side per call. A work project's chats go to Punch only and a personal project's to Caesar only: `projects.list_projects()`, `projects.project_page()`.
- A project chat is separate from the main chat with that agent, and it is kept when he leaves. A closed project keeps its page and its chats: `projects.project_page()`.
- "New chat in this project" starts a fresh chat that already knows the project's status, next step and decisions, so he does not repeat them: `projects.new_chat()`.
- "Pick up where I left off" opens the project's newest chat. With no chat yet it starts one: `projects.pick_up()`.

### Still to supply
- First, a check: whether the Hermes app's own Projects feature already keeps chats grouped by project. If it does, use that and keep only the list order and counts from here.
- Readers for projects and chats on each side, and the saving of a new chat.
- The Android screen. `ProjectsContent.kt` is a draft.

### Done when (on the Pixel)
1. Open Projects. *Open projects are listed with a status line each, and the count waiting on you matches what you see.*
2. Open a project and send a message in one of its chats. Leave the app and come back. *The message is still in that project's chat and is not in the main chat with that agent.*
3. Tap "New chat in this project" and ask "Where are we?". *The agent answers with the project's status and next step without asking you for them.*
4. Go back and tap "Pick up where I left off". *The chat you used last opens.*
5. Switch to Personal. *Work projects are not listed.*

---

## 9. Status pages

### What it shows
Behind the person icon:
- **Connections:** each connection, whether it still works, and when it last worked. "Reconnect" is offered on one that stopped.
- **Routines:** what runs by itself, its schedule, and whether it ran.
- **Usage:** each agent's plan usage, with the date of the number.

### Rules
- View only. Nothing here reconnects, reruns or changes a plan. "Reconnect" is a step Taylor does himself: `status_pages.connections()`.
- Ran, delivered and missed are different. "Ran, nothing new" must not look broken. A routine counts as missed 30 minutes after it was due: `status_pages.routines()`.
- A usage number that cannot be read automatically is shown as "reported by you" with its date, never as if it were live. 80 percent and over is pointed out: `status_pages.usage()`.
- When a state could not be read the row says "Not known right now" and counts as neither fine nor broken.
- It is given names, times and yes or no states only. An account name, a token or a routine's output is dropped.

### Still to supply
- Readers for the connection list, the routines' run history and each agent's usage.
- Punch to verify: which usage numbers each agent can read, and whether the Mac's jobs record delivery apart from running.
- Not built: the per-day run history Taylor asked for on Dec 22 (only about 12.5 hours of run rows are kept today).
- The Android screens. There is no Kotlin draft.

### Done when (on the Pixel)
1. Open Connections. *Every connection you know of is listed, each with working or not and a last-worked time. None shows an account name or a password.*
2. Open Routines after 7:30 AM. *The 7 AM headline check shows that it ran, or shows as missed. It is not blank.*
3. Find a routine that ran with nothing new. *It reads as fine, not as a problem.*
4. Open Usage. *Each agent has a number with a date. A number you gave yourself says "reported by you".*
5. Look for a button that reruns a routine or changes a plan. *There is none.*

---

## 10. Offline

### What it shows
- On each capture or message, one of four states: **Saved on your phone**, **Sent**, **Done**, **Needs attention**.
- When each screen was last refreshed. Old data is marked.
- A count while the Mac is away: "3 saved on your phone".

### Rules
- A capture made while the Mac cannot be reached is kept on the phone and says so: `offline_states.on_tap()`, `offline_states.queue_view()`.
- Sent means handed over and not yet confirmed. It becomes Done only when the Mac confirms that same item; nothing is called done on a guess. Sent with no confirmation for 24 hours becomes Needs attention: `offline_states.state_of()`, `offline_states.after_attempt()`.
- After reconnecting, a saved capture is delivered once. One that was already tried is checked, not sent a second time: `offline_states.reconnect_plan()`.
- Anything that would reach outside Treehouse (a message to someone, a booking, a purchase) is never saved for later and never replayed. Offline, it is refused on the spot with "This needs the Mac. Try again when it's back.": `offline_states.on_tap()`, `offline_states.reconnect_plan()`.
- A reminder whose time passed while offline asks him instead of arriving late and quietly: `offline_states.state_of()`.
- A screen is marked old when offline, or when not refreshed for 15 minutes: `offline_states.refresh_line()`.
- Punch's waiting items and Caesar's are never handed to the other: `offline_states.reconnect_plan()`.

### Still to supply
- The phone's own saved list. This module is the rule to copy into the Android app, not something to mount on the Mac.
- Punch to check: whether 2.4.40 keeps anything on the phone while offline, and whether chat messages and notes get the same repeat-safe key that quick add has. Without it, delivering once cannot be promised.
- The server's answer when asked about one item (done, failed or conflict). Those names are guesses.

### Done when (on the Pixel)
Needs the Mac asleep, or the phone in airplane mode.
1. With the Mac unreachable, add a task. *It says "Saved on your phone" and the screen shows when it was last refreshed, marked as old.*
2. Add two more. *The count says "3 saved on your phone".*
3. Bring the Mac back. *Each of the three becomes Sent, then Done. Each appears once in your tasks. None is doubled.*
4. With the Mac unreachable again, try something that reaches another person. *It is refused with "This needs the Mac", and nothing goes out later by itself.*
5. Add a reminder for five minutes from now, keep the Mac unreachable for ten, then bring it back. *It shows Needs attention and asks you. It does not fire late.*

---

## 11. Suggestions

Shared by both sides, one side at a time. Part 1 lists the work "Suggested" tab under Act; this is the format both sides use.

### What it shows
- Each suggestion: what, why, where it came from and its date, one action, "Review later" and "Skip".
- At most three a day per side, with the line "Caesar stops at three suggestions a day."

### Rules
- A suggestion missing its why, source, date or action is not shown. It is listed for the agent that made it: `suggestions.todays_suggestions()`, `suggestions.missing()`.
- The one action can open something, start a draft, add a task, set a reminder or ask the agent. It can never send, book, buy or trade: `suggestions.todays_suggestions()`.
- What he already saw today counts toward the three, whatever he answered. Skipping one does not pull in a fourth: `suggestions.todays_suggestions()`.
- "Review later" moves it to Act, where it stays until he acts or skips. "Skip" is final: `suggestions.respond()`, `suggestions.later_list()`.

### Still to supply
- The suggestions. Each agent writes its own in its existing runs; no module here writes one.
- A reader per side, and the saving of each answer.
- Taylor: whether Punch's follow-ups are held to three a day as well. The prototype only says so for Caesar.
- The Android screen. There is no Kotlin draft.

### Done when (on the Pixel)
1. Open Act, Suggested, in Personal. *No more than three suggestions. Each has a reason, a source with a date, one action button, "Review later" and "Skip".*
2. Skip one. *It goes, and no new one takes its place today.*
3. Tap "Review later" on another. *It leaves Suggested and is in Act.*
4. Open the same tab tomorrow. *The skipped one has not come back.*

---

## Gaps: in the prototype, with no module behind them
Each needs a decision or a queue item before anyone builds it. None is covered by the tests above.
- **Flight and hotel options** on a trip page, with prices and links to an airline and a hotel site.
- **Meals, groceries and workout suggestions** from recovery. The build plan keeps these in the existing app or stage 4.
- **Money:** accounts, holdings, spending and subscriptions. Stage 5, after separate protected storage.
- **Points worth in dollars.** Waiting for a rate from Taylor.
- **"Company or person" in search.** It left the "+" sheet on Dec 24; nothing here adds it to search.
- **A per-day run history** for each routine.
- **Sharing into Treehouse from another app**, and several attachments at once.
- **Time zones on travel days** in the calendar.
