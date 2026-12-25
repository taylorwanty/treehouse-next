# Handoff for Punch

How to bring the pieces in this repository into the real app. Written Dec 24, 2026, while the Mac was offline.

**Status of everything here: written and logic-tested.** Nothing has run on the Mac, nothing has been checked against 2.4.36 to 2.4.40, and Taylor has seen none of it on his Pixel. The newest code these pieces were matched to is treehouse-dashboard `main` as of Dec 18 and the Dec 18 Android branches.

## Before the first piece
1. Reliability comes first (build plan, step 0): Mac back, code on GitHub, a second way in, outside alerts. Nothing here is urgent enough to jump that.
2. 2.4.41 (the agreed fixes plus News) ships before any of this. One stage at a time, each used for a week before the next goes live.
3. Push the real 2.4.36 to 2.4.40 code to GitHub. Every "check against 2.4.40" below was written without seeing it.
4. In this repository run `python3 -m unittest`. Every test must pass before you copy anything. If one fails here, stop and say so; do not copy from a failing tree.
5. Read `DATA_SHAPES.md` (how shared records are written), `BOUNDARY.md` (what the side checks can and cannot see), `REVIEW.md` (where the pieces differ from the prototype) and `MOUNTING.md` (where each piece would go in the Dec 18 `api.py`, with a proposed route, switch and readers; a proposal to check against the current file).

## Rules that do not change
- Work-side pieces are called only from your routes with your readers. Personal-side pieces are called only from Caesar's routes with Caesar's readers. Nothing crosses. The one exception is a work trip's city and dates (`trip_people.for_caesar()`), which Taylor allowed on Dec 25: city and dates only.
- You never see real health, family or money data. Wire Caesar-side pieces with made-up sample data only; Caesar binds his own readers (the pattern `release/personal_bindings.py` already uses).
- Nothing sends, books, buys or trades. Every function hands back a result or one change for the caller to save. A result with `needs_confirmation: True` is saved only after Taylor confirms; one with `needs_taylor: True` is his own step and nothing is saved for it.
- No new connection, credential, account, storage location or spending without Taylor's approval. Several pieces below wait on exactly that; they are marked.
- Do not bypass the owner check, the feature switches or the corporate-access limits to make a piece show up. If a gate blocks you, report it and let Taylor decide.

## How to bring in one piece
1. Copy the module and its test into treehouse-dashboard. No module imports another, so each can move alone.
2. Run the copied test there (`python3 -m unittest test_<name> -v`). It needs no network, no files and no real data.
3. Write the readers it names (`read_...`). A reader returns the plain dictionaries in the function's docstring. Stamp `side: 'work'` on your records; `daily_habits.py`, `family_notes.py`, `meeting_prep.py` and `outreach_followup.py` refuse a record without the mark.
4. Mount it behind the existing owner check, with its own switch in `state/punch-briefing/owner-readers.json`, **default off and failing closed**, the way `owner_features()` in `api.py` already works. Pass the existing owner admission as `authorize`. Functions listed in `DATA_SHAPES.md` under "Functions with no owner check" take no reader; mount them behind the same check anyway.
5. Add the route to a mounted-routes test with made-up fixtures (as `tests/test_api_owner_routes_mounted.py` does): the owner gets an answer, anyone else is denied, and no private text appears.
6. Go through each line under the piece's heading in `ASSUMPTIONS.md` and write beside it: confirmed, corrected (and how), or still unknown. That file is the checklist; the tables below only name the first thing to look at.
7. Report with the four labels kept apart: **agent-reported**, **staged** (on the Mac, switch off), **deployed** (switch on), **Pixel-verified** (Taylor saw it). Do not call a piece done or working before the last one.

## Order, smallest first
Lines are each module's length on Dec 24, as a guide to size.

### A. Pure rules: no reader, no storage
The safest start. Each is a handful of functions over values the caller already holds.

| # | Piece | Lines | Check against 2.4.40 first | Waits on |
|---|---|---|---|---|
| 1 | `deal_stage.py` | 93 | Whether the Trello "Venture Deal Pipeline" lists match the seven stages; where a deal's `flag` and `in_portfolio` would be kept | Nothing |
| 2 | `intro_paths.py` | 92 | Investor ids: the firm list makes them from names; the vault's real ids are unknown, so your readers translate | Thin until the firm list is imported (24) |
| 3 | `capture_route.py` | 157 | The Dec 18 app has `CaptureRouting.kt`. Say whether the live rule sits on the phone or the server and which one stays; do not run two | Answered Dec 25: blocked, and he is asked to pick. Applied |

### B. Work-side readers over records you already hold
Read-only. Each needs readers but no new storage beyond what is noted.

| # | Piece | Lines | Readers you write | Check against 2.4.40 first | Waits on |
|---|---|---|---|---|---|
| 4 | `work_rhythm.py` | 121 | `read_activity` | Whether you can report all four today: Briefing read, messages sent, meetings recapped, open moves | Nothing |
| 5 | `meeting_prep.py` | 186 | `read_meeting` | Whether the pre-meeting skill can give the brief in parts, or only text. It sits beside `release/meeting_prep_projection.py` and does not replace it | Answered Dec 25: layoffs, executive exits, lawsuits, missed targets, personal matters. Applied |
| 6 | `portfolio_news.py` | 194 | `read_alerts`, `read_portfolio` | How an alert email is matched to a portfolio company today; the vault's field for the relationship manager | Nothing (colleagues' sections stay thin: alerts cover the West Coast only) |
| 7 | `client_items.py` | 198 | `read_items`, `read_actions` | Whether anything like an item id or an action id exists in the app or on Trello; where a done time is saved | Answered Dec 25: items. Already so |
| 8 | `outreach_followup.py` | 188 | `read_outreach` | Where drafts and sent marks are stored; how a reply is detected | Nothing. Settle the seven-day count with `resurface.py` (by the day here, by the minute there) |
| 9 | `prospects_auto.py` | 229 | `read_fundings`, `read_prospects`, `read_removed`, `read_clients` | How Prospects are stored today (`ProfessionalProspectsContent`); the real funding field names; somewhere to keep three small lists | Answered Dec 25: California, Oregon, Washington, New Mexico, Arizona. Applied |
| 10 | `colleagues.py` | 171 | `read_colleagues`, `read_portfolio` | Where colleague records and Taylor's notes about them live in the vault | Firm list (24) for anything beyond what Taylor told you |
| 11 | `investor_page.py` | 251 | `read_investor`, `read_contacts`, `read_colleagues`, `read_portfolio`, `read_fundings` | Whether funding records hold their investors; without that "Recent deals" stays empty | Firm list (24) |
| 12 | `trip_people.py` | 225 | `read_contacts`, `read_prospects`, `read_colleagues`, `read_outreach` | Whether a work contact has a city on record; contacts without one are left out and counted | Answered Dec 25: yes, city and dates only, so `for_caesar()` may be called. Who calls it is yours to design |
| 13 | `pipeline_move.py` | 157 | `read_items` | The same items as `client_items.py` (7), with deals he passed on still in the list; whether the funded-company screen knows the company id your deal records use; what a new deal's title should be | Where a new deal is saved (Trello card, vault record or both) is yours to design with Taylor |
| 14 | `client_cadence.py` | 163 | `read_clients`, `read_items` | Where each client's last call and last investor check-in dates are kept, and whether a recap updates them; whether a saved item can carry the `key` that stops a second one | Answered Dec 25: both calls every quarter; a client with no investor contact on record gets one raised, with no due date. Applied |

### C. Pieces that need storage, a decision or a second look first

| # | Piece | Lines | Check against 2.4.40 first | Waits on |
|---|---|---|---|---|
| 15 | `home_select.py` | 143 | `read_cards` gives kinds and sides only. The live Home card names, and where Home is assembled (per agent, or one display layer) | Answered Dec 25: morning until 11:00 AM, midday until 5:00 PM; a morning headline only if newer than the Briefing. Applied. Your reader must give the briefing card its `at` time, or no headline shows in the morning |
| 16 | `resurface.py` | 140 | The live item types; there is nowhere yet to save that an item already came back | A place to save the `mark` for each returned item |
| 17 | `suggestions.py` | 218 | Where the agents store suggestions from their scheduled runs | Answered Dec 25: yes; what he has committed to is never capped (`committed: True`). Applied. Only his own commitments get that mark |
| 18 | `status_pages.py` | 229 | Screens for routines and usage may already exist from the original fork. If they do, use those and keep only the wording rules | Which usage numbers each agent can actually read |
| 19 | `projects.py` | 170 | Whether Hermes's own Projects feature can group chats by project. If it can, use that and keep only the list order and counts | That check |
| 20 | `calendar_week.py` | 217 | How the phone gets Caesar's live personal calendar without passing it through you; whether the phone already holds both sets of titles | The work calendar copy existing at all; Taylor: daily or weekly copy |
| 21 | `trip_plan.py` | 296 | Where trips and lessons are stored (the Dec 23 note says a trip page comes "from the travel sheet") | Storage for trips and lessons |
| 22 | `attachments.py` | 148 | BUG-11: chat attachments are gated in the shared gateway. This piece only decides where a file may go | A specific gateway proposal to Taylor first. Settle 25 MB here against the phone's existing 10 MB |
| 23 | `offline_states.py` | 197 | Whether 2.4.40 keeps any capture on the phone while offline; whether chat messages and notes have a replay guard like quick add's | This is a rule to copy into Kotlin on the phone, not something to mount |
| 24 | `tools/firm_list_import.py` | 159 | The real export's columns and layout | **Gate, Taylor each time:** his confirmation that work allows the list to leave the internal platform, and the file he exports himself. No connection to the internal platform |
| 25 | `tools/headline_check.py` | 187 | Whether the newsletters you already receive can supply a front-page rank and a kind | **Gate:** it does not fetch. Reading three front pages is a new connection for Taylor to approve |
| 26 | `news_feed.py` | 229 | Saved exists already: `release/saved_items.py` and its owner routes. Map a `saved` or `not_saved` change onto that queue; do not add a second one. 2.4.41 ships News first, and this was written without sight of it. If that News already has filters and Read, use it and keep only the rules here (the filter order, a headline in News only once read or once its time on Home ends, colleagues' routine stories counted and not listed). `read_stories(side)` is one reader per side: yours for work, Caesar's for personal | Somewhere to keep a read mark for a story that is not saved (the Dec 18 queue marks only saved items). Taylor: should a saved routine story show under Saved? (Later ideas in `BUILD_QUEUE.md`) |
| 27 | `briefing_sections.py` | 274 | On Dec 18 the Briefing reaches the phone as one block of text (`release/live_morning_source.py`, `release/delivery_snapshot.py`). Whether 2.4.40 or the 6:10 AM routine already holds funded companies and stories as separate records; if not, that is the first job, and this piece waits. The `portfolio` part is `portfolio_news.py`'s result, unchanged | Somewhere to keep the time he first opened each Briefing. Nothing from Taylor |
| 28 | `search_index.py` | 213 | Search is already mounted on Dec 18: `/owner/search` and `/owner/personal-search`. Keep both; this adds only the kinds they do not know (colleagues, deals, clients, trips, family) through one reader, `read_records(side, kind)`, and the rule for showing both answers in one sheet. Check whether 2.4.40 already merged the two searches on the phone; if it did, keep that and use only `find_new()` | Records for the new kinds existing at all (colleagues, deals, clients, trips, family each wait on their own piece). Taylor: nothing |
| 29 | `trello_pipeline.py` | 287 | The Trello boundary exists already (`release/scoped_trello.py`, `release/trello_actions.py`), fixed to one board and one list, with one write: closing a card. Moving a card between lists is not there. The real names of the "Venture Deal Pipeline" lists: any that is not exactly a stage's name needs Taylor to pin it. Your readers are `read_lists`, `read_cards` and `read_deals` | **Gate:** the Trello connection for this board is Taylor's and yours to set up on the Mac, and a card move is a new kind of write for him to approve. The queue asked for a writer callback; this hands back one change instead, because the side checks allow only the owner check and readers |

### D. Caesar-side pieces
You mount the code with made-up data; Caesar owns the readers and the real records.

| # | Piece | Lines | Check against 2.4.40 first | Waits on |
|---|---|---|---|---|
| 30 | `daily_habits.py` | 208 | Habit ids against `habits_shadow.py` (`morning_walk` is new); workouts are a habit in the Dec 18 ledger and separate records here; on Dec 18 `api.py` mounts habits read-only and `habits_routes.write_checkin` is not mounted | Fix habit logging in 2.4.41 first. Taylor: three workouts a week or four? |
| 31 | `family_notes.py` | 292 | Where Caesar keeps a record per person | Caesar's storage for people |
| 32 | `points_perks.py` | 200 | Nothing exists in the app | Money's separate protected storage (build plan, last stage) |
| 33 | `investment_plan.py` | 217 | Nothing exists in the app | Money's storage; Taylor confirming the six questions' wording. Do not mount before both |
| 34 | `whoop_csv.py` | 225 | Nothing reads a Whoop file in the Dec 18 app (`habits_shadow.py` only names `whoop` as a source of a check-in). The headings were written without sight of a real export: try it on made-up rows shaped like the file Taylor downloads before anything else | **Gate:** keeping the rows is new health storage, for Taylor to approve. Health readings stay with Caesar; you mount this with made-up rows only |
| 35 | `health_day.py` | 393 | Nothing in the Dec 18 app shows sleep, recovery or load. It reads the rows `whoop_csv.py` hands back, unchanged, through `read_days`; where those rows are kept is not decided | **Gate:** the same as `whoop_csv.py`: no rows are kept until Taylor approves the storage. Taylor: his wake-up time and, if he wants one, his own sleep goal. Caesar binds the reader; you mount this with made-up rows only |
| 36 | `class_suggestion.py` | 374 | Nothing suggests a class in the Dec 18 app. No source of class times exists: F45 is "Not set up yet" and no connection is confirmed, so with no reader for class times this piece says `classes_not_read` and suggests nothing. Whether Caesar can say which city Taylor is in today | **Gate:** class times need a source Taylor approves (typing them in, or a connection). Taylor: rest days and the weekly goal. A recovery word needs `health_day.py` and the approved health storage. Mount after `suggestions.py` (17), so the card counts toward three a day |
| 37 | `money_overview.py` | 322 | Nothing exists in the app: no account, balance or spending is read anywhere on Dec 18. This is rules only, for the last stage of the build plan | **Gate, Taylor each time:** his OK for each account, read-only, set up by him; and Money's separate protected storage, which does not exist. Do not mount before both. No sign-in details ever pass through this piece or through you |

### E. Android drafts
The Kotlin under `android/` is a set of drafts. Read `android/README.md` and the "Android" sections of `ASSUMPTIONS.md` first, and the notes on the "Android compile" line in `BUILD_QUEUE.md` for how far a build got. Until a file has compiled and its JUnit test has run, treat it as unread code. Bring a screen in only after the Python piece behind it is deployed, and check every new name against 2.4.40: they were compared with one Dec 18 branch only.

## Things to settle between pieces
From `DATA_SHAPES.md`, "Differences left as they are". None breaks a test here; each needs one answer from you before two pieces share real records.
- **Company ids.** The firm list makes a key from the name; `client_items.py`, `prospects_auto.py` and news alerts take whatever ids your records use. If those differ, your readers translate.
- **`person`** is a name in `intro_paths.py` and an id in `outreach_followup.py`.
- **Two portfolio shapes.** One line per company with an id, or one line per company and investor with none. `colleagues.py` and `portfolio_news.py` take either.
- **A sent message waits seven days** in both `resurface.py` and `outreach_followup.py`, counted differently.
- **A missing `side`** is accepted by most pieces. Stamp it in your readers so it can be made required later.

## Waiting on Taylor
Still open, collected from `ASSUMPTIONS.md` so they can be asked once, not piece by piece: daily or weekly work calendar copy; three workouts a week or four; the six investment questions' wording; whether the headline strip shows in Work.

**Answered Dec 25 (nine answers, applied in the Python and tested in `test_taylor_answers_dec25.py`):** Delta and Marriott links on the trip page, links only, a price only with the time it was checked; a work trip's city and dates may show on the personal side; work-looking text headed to Caesar is blocked and he picks; "need you" counts items; company calls and their investor calls both every quarter, and a client with no investor contact on record gets one raised; West Coast is California, Oregon, Washington, New Mexico and Arizona; morning until 11:00 AM, midday until 5:00 PM, a morning headline only if newer than the Briefing; suggested follow-ups count toward three a day and his commitments are never capped; meeting prep avoids layoffs, executive exits, lawsuits, missed targets and personal matters. In the Kotlin drafts the trip page has the two links (`android/app/src/main/java/com/m57/hermescontrol/ui/shell/TripPageRules.kt`, not compiled; you wire `onOpenLink` to the browser); the other eight needed no Kotlin change, as `test_kotlin_nine_answers.py` records. The smaller guesses made while applying them are at the end of `ASSUMPTIONS.md` for him to confirm.

His four answers of Dec 24 (30 minutes before a personal event, balance only for points, a closed deal proposed for Portfolio, six choices on the "+" sheet) are already applied; see `design/NOTES.md`. They were taken as recorded in `BUILD_QUEUE.md`; if the wording there is not what he said, the four tests in `test_taylor_answers.py` are where to change it.

## What this repository does not give you
- No routes, no readers, no storage, no screens that have been built.
- No check that a record without a `side` mark belongs where it was sent. The guard is your mounting.
- Nothing for meals and groceries, Money's accounts and spending, tasks, events, or flight and hotel prices. Search stays the existing one; `search_index.py` only adds the new kinds to it. Those stay in the existing app or in later stages (`REVIEW.md`, last section).
