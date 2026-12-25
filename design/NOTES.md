# Notes on the prototype

`prototype.html` is the design source and is left as Taylor last saw it, except for the lighter green he chose on Dec 24 (below). Where a later decision differs from what the prototype shows, it is listed here, and the modules follow the decision.

## Taylor's four answers, Dec 24, 08:56 PT (as recorded in `BUILD_QUEUE.md`)
| Decision | What the prototype shows | What the modules now do |
|---|---|---|
| "Looks open" stops 30 minutes before a personal event | Tuesday: "11:00 AM to 5:00 PM" before a 5:30 PM class (already matches). Sunday: "until 5:00 PM" before a 5:00 PM dinner | `calendar_week.py`: Tuesday 11:00 AM to 5:00 PM; **Sunday until 4:30 PM**. The prototype's Sunday line is now out of date |
| Points and miles show the balance only, until Taylor gives Caesar a rate | "About $1,260 toward travel" beside a balance | `points_perks.py`: no dollar value. **The prototype's "About $1,260" line is out of date** until he gives a rate |
| A closed deal: Punch proposes moving it to Portfolio, Taylor confirms | "Closed. Ready to move to Portfolio" | `deal_stage.propose_portfolio()` returns that proposal with the same words; nothing moves until he confirms |
| The "+" sheet has six choices: Task or reminder, Note, Post-meeting, Meal, Workout, Ask | More choices, with "Remind me" and "Task" apart and a company or person entry | `capture_route.py`: the six, in that order. **"Company or person" is found through search**, which is not built here |

## Already noted in `REVIEW.md`
- The prototype's chat shows five delivery steps; four states are built (`offline_states.py`).
- The prototype's quick-add word lists include made-up company words; the module takes known names from the phone instead.
- Flight and hotel prices with links out are not built. (Changed by Taylor, Dec 25: the two plain links, "Open Delta" and "Open Marriott", are allowed and drafted; prices and options are still not built. See the last section.)

## Lighter green (Taylor, Dec 24, about 10:00 PT)
Taylor compared the two and chose the lighter one. Only the green backgrounds changed, each one step lighter. Text, accents, layout and behavior are the same. `prototype.html` now carries these values.

| Used for | Was | Now |
|---|---|---|
| Behind the phone, top strip | `#0a1813` | `#10241c` |
| Page background; dark text on light buttons | `#10251e` | `#17342a` |
| Rows, bars and wells inside cards | `#17332a` | `#1f4236` |
| Cards | `#254236` | `#2e5142` |
| Divider lines and borders | `#3a5a4b` | `#476b59` |

For Punch: the Kotlin drafts take their colors from the app's own theme, so nothing under `android/` changes. Matching the real app to these values is a theme change on the Mac. It has been seen only in the prototype, on the Home screen, not on the Pixel.

## Class suggestion (`class_suggestion.py`, Dec 24)
The queue says "View class" only and never book. Where that differs from the prototype, the module follows the queue.

| What the prototype shows | What the module does |
|---|---|
| "View class" opens a sheet with "Confirm this class"; confirming signs him up (in the prototype only) and adds a prep task | The sheet shows the class and the calendar line. **No confirm button and no prep task**: signing up is his own step outside Treehouse |
| On a low day the button reads "See yoga times" | The button always reads "View class" and opens the one gentle class that fits; with none, only the "take it easy" line shows |
| "you haven’t done upper body in 9 days" | "No upper body logged in 9 days." |

## News and the headline (`news_feed.py`, Dec 24)
| What the prototype shows | What the module does |
|---|---|
| Home's headline strip says "It moves to News once you have" read it. The prototype's News list also shows the headline at midday and in the evening before it is read | `news_feed.py` follows the words on the strip and the queue item: **a headline is in News only once read, or once its time on Home has ended**. It is never in both places. For Taylor to say if he wants it in both |
| Filter chips in the order the sample stories happen to be written, with Portfolio moved to second | Portfolio second, then the other kinds by their newest story. The prototype has no times to order by |
| Saved lists saved stories from the same list All shows | The same. A saved routine story at a colleague's company is therefore not under Saved; raised under "Later ideas" in `BUILD_QUEUE.md` |

## Match pass, companies and deals (Dec 24)
Where the Kotlin drafts for these screens still differ from the prototype. Each is a rule in `BUILD_QUEUE.md` or a fact the reply does not carry; none is a new idea. The Kotlin is not compiled.

| Screen | What the prototype shows | What the draft shows | Why |
|---|---|---|---|
| Deal page | "Move to Diligence list sent" moves the deal at once, with a toast and Undo | The button asks "Move … to …?" with "Move it" and "Cancel" | Proposals always need Taylor's confirmation |
| Deal page | "We passed" removes the deal at once | It asks first | The same rule |
| Deal page | "Nina asked on Dec 18. Then call their investor." | Only the first part | The deal record has no "then" step (`deal_stage.py`) |
| Best way in | "Last contact Sep 12 · your records" | "Your records · 2026-09-12" | Every path shows its source and its date as the reply carries them |
| Best way in | "Firm portfolio list · no relationship confirmed" | The same, with the date | The same |
| Colleague page | Under each company, its latest headline | Where the pairing came from, and the date | `colleagues.py` hands back no headline |
| Colleague page | A note as plain text | The note with its date in front | Notes carry their date |
| Colleague page | Under an investor the colleague knows, what the investor does | Where that was learned, and the date | "Knows" always shows its source |
| Pipeline | With no deals at all, nothing is said | "No deals at this stage." | The prototype's only empty line; it has no state with no deals |
| All screens | Nothing for a reply that cannot be trusted | One quiet "… is unavailable right now." line | The app's existing pattern |

For Taylor: the first two rows are the only place his taps work differently from the prototype. If he would rather a stage move at once with Undo, as the prototype does, that is a change to the rule in the queue, not to this code alone.

## Match pass, personal (Dec 24)
Where the Kotlin drafts of the personal pages differ from the prototype. Each follows a decision already written in `BUILD_QUEUE.md` or a fact the modules do not have. The Kotlin is not compiled.

| Page | What the prototype shows | What the draft shows | Why |
|---|---|---|---|
| Money | "Travel card · About $1,260 toward travel", "About 5 free nights", "About one round trip in the US" | The program only: "Travel card" | Taylor, Dec 24: the balance only, no value until he gives Caesar a rate |
| Money | "Made-up numbers." before the line about where balances come from | The line without those two words | The app's numbers are his own |
| Money | A Subscriptions card with an idea to review | Not drawn | It is one of the prototype's Act ideas; no module here supplies it |
| Health | "Steps so far" as a third row under Compared with your usual | Two rows | The file he downloads has no steps (`health_day.py`) |
| Health | On a low day the button reads "See yoga times" | No buttons on a low day unless there is a class to open; the button always reads "View class" | The queue: "View class" only, never book |
| Health | A dashed "Preview: a low-recovery day" button | Not drawn | It switches the prototype's sample data; it is not part of the app |
| Health | Training and Food views | Drawn afterwards from the markup (`HealthTrainingFoodContent.kt`). Every day's calorie bar stops at 72 tall, and today with nothing logged shows the dashed box | No reference picture exists for either view; the two small differences keep a bar inside the chart and keep "not logged" from looking like zero |
| Habits | Every habit is ticked or not | A habit that could not be read says "Not known right now" and cannot be tapped | `daily_habits.py` never shows not-read as not-done |

## Taylor's nine answers, Dec 25: where the frozen prototype still shows the old guess
The design is frozen, so `design/prototype.html` was not changed. Its made-up data was drawn before these answers; the modules follow the answers.

| Where | What the prototype shows | What the modules now do | Why |
|---|---|---|---|
| Portfolio, the third made-up client (Tern Logistics in `test_client_cadence.py`, last investor check-in Sep 12) | Recorded in `ASSUMPTIONS.md` as not due on Dec 24; this run did not find the row in the prototype's file to re-read it | Late: due by Dec 12 | Taylor, Dec 25: investor calls every quarter, not six months (`client_cadence.py`) |
| Portfolio, Nimbus Farms | "No investor contact on record." with nothing to do | The same line, and one Investor check-in item raised with no due date | Taylor, Dec 25: a client with none on record gets one raised |
| Portfolio, Kestrel Optics | Investor check-in "Due now" (last one Jun 3) | Late since Sep 3 | Every quarter |
| Home | Recorded in `ASSUMPTIONS.md`: the headline strip from midday only; no hours are written in the prototype | Morning until 11:00 AM; a headline in the morning only if newer than the Briefing | Taylor, Dec 25 (`home_select.py`) |
| Trip page (picture 33) | Two flight and two hotel options with made-up prices; buttons that open `https://www.delta.com` and `https://www.marriott.com` | One plain link per step still to do, to the site's front page; no options; a price only with the time it was checked, and nothing reads one yet | Taylor, Dec 25: links only (`trip_plan.step_links()`, `trip_plan.price_shown()`). The Kotlin draft has the two links since Dec 25, not compiled |
| Suggested tab | Recorded in `ASSUMPTIONS.md`: says only Caesar stops at three (not re-read by this run) | Both sides stop at three; his own commitments are never capped | Taylor, Dec 25 (`suggestions.py`) |
| Chat and "+" | No block is drawn: this run found no wording for one in the prototype's file | Held, and he is asked to pick | Taylor, Dec 25 (`capture_route.py`) |
| Prospects | "Punch adds West Coast companies from pre-seed to Series D by himself." It names no states | California, Oregon, Washington, New Mexico and Arizona; the page's line still says "West Coast companies" | Taylor, Dec 25 (`prospects_auto.py`) |
