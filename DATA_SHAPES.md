# Data shapes

Consistency review of every module in this repository, Dec 24, 2026. This page says how the shared things are written, what the review changed, and what still differs. The rules marked **tested** are held by `test_data_shapes.py`, which hands one module's records to another. Nothing here has run against the real app.

## Rules every module follows
| Thing | Written as | Notes |
|---|---|---|
| Date | `'YYYY-MM-DD'` | A real day, written exactly this way. **Tested** for every module's date check. |
| Time | `'YYYY-MM-DDTHH:MM'` | Phone local time. No seconds, no time zone, no space instead of `T`. **Tested.** Several modules compare times as text, so one spelling matters. |
| Side | `'work'` or `'personal'` | Cards and headlines may also be `'both'`. A Punch module refuses a record marked `'personal'` and a Caesar module one marked `'work'`; see `BOUNDARY.md`. **Tested** in `test_boundary.py`. |
| Scope (the switch) | `'all'`, `'work'`, `'personal'` | **Tested** to be the same tuple in every module that has it. |
| Agent | `'punch'` (work) or `'caesar'` (personal) | **Tested**: every side-to-agent map agrees. |
| Owner check | `authorize() is True`, else `PermissionError('owner required')` | Checked before any reader is called. Pure helpers that take no reader take no `authorize` (see below). |
| Proposal | `'needs_confirmation': True` | Something the caller saves only after Taylor confirms. |
| His own step | `'needs_taylor': True` | Something only Taylor does (a heads-up note, a booking). Nothing is saved for it. |
| Money | whole cents, `..._cents` | `points_perks.py`, `family_notes.py`. A funding round's size is text (`'$18M Series A'`). |
| Whose move | `'you'` or `'them'` | Plus `'stalled'`, `'done'` and `'passed'` for deals. |

Field name endings: `_on` is a date, `_at` is a time, `as_of` is the date a fact was true or noted.

## Shared things
### Company
| Field | Where | Meaning |
|---|---|---|
| `company_id` | `client_items`, `portfolio_news` (alerts and stories), `prospects_auto` | The company's id. |
| `name` | firm list rows, `colleagues`, `intro_paths` portfolio rows, `prospects_auto` | The company's name. |
| `manager` | firm list rows, `colleagues`, `intro_paths`, `portfolio_news` | The relationship manager's **name**, or `None` when the company is Taylor's. |
| `source`, `as_of` | firm list rows and everything read from them | Where the row came from and its date. |

**The firm list row is the shared portfolio row**: `{'name', 'investor', 'investor_id', 'manager', 'source', 'as_of', 'line'}`, one line per investor. **Tested**: `colleagues.py`, `intro_paths.py` and `portfolio_news.py` all read the rows of `tools/firm_list_import.py` unchanged. A company with no id gets the firm-list key made from its name (lower case, anything that is not a letter or digit becomes `-`); the three copies of that key function are **tested** to agree.

### Investor
`investor_id` everywhere. `investor_page.py` reads the same firm list rows, colleague records and contacts, and takes funding rows that carry `investors: [{'id', 'name', 'role'}]` (**tested** in `test_investor_page.py`; the fourth copy of the firm-list key is tested to agree). The name is `investor` on a firm list row and in a colleague's `knows`, and `name` inside `company['investors']` in `intro_paths.py`.

### Colleague
`{'name', 'office', 'knows': [{'investor_id', 'investor', 'source', 'as_of'}], 'notes': [{'id', 'on', 'text'}]}`. **Tested**: the same records feed `colleagues.py` and `intro_paths.py`. A colleague's id is the firm-list key of the name.

### Deal
| Field | Values |
|---|---|
| `stage` | the seven in `deal_stage.STAGES` |
| `flag` | `'active'`, `'stalled'`, `'passed'` |
| `move` | `deal_stage.whose_move(stage, flag)`: `'you'`, `'them'`, `'done'`, `'stalled'`, `'passed'` |

**Tested**: every move `deal_stage.py` can give is accepted by `client_items.py`.

A deal made by "Move to pipeline" (`pipeline_move.confirm_move()`, added after the review) is a `client_items.py` item with `flag`, `opened_on` (a date) and `added_by: 'you'`; it has no id until the caller saves it. An item raised by `client_cadence.cadence()` is a `client_items.py` item with `due` (a date), `key` and `raised_on`, also with no id. **Tested** in `test_pipeline_move.py`: `client_items.py` and `deal_stage.py` read it unchanged.

### Person (outside contact, family)
`last_contact` is a date in `intro_paths.py` (contacts) and `family_notes.py`. Outreach to a person is in `outreach_followup.py` (`sent_on`, a date).

### Meeting
A work calendar event carries `meeting`: the id `meeting_prep.prepare()` takes. **Tested.** A meeting's `about` is `'deal:<id>'` or `'port:<id>'`.

### Trip
`{'id', 'side', 'place', 'status', 'start', 'end', 'week_of'}`. **Tested**: the lessons `lessons_from_debrief()` returns are the records `start_plan()` reads.

### Daily health row (Caesar only)
`whoop_csv.py` writes it and `health_day.py` reads it unchanged (**tested** in `test_health_day.py`, `RowsFromTheFileReader`): `{'day', 'recovery', 'sleep_minutes', 'sleep_percent', 'sleep_need_minutes', 'sleep_debt_minutes', 'load', 'load_of', 'hrv_ms', 'resting_hr', 'as_of', 'side': 'personal'}`, any reading `None` when not known. `day` is the morning he woke. `load_of` is the top of the device's load scale. `as_of` is the date the file was downloaded; a row may also carry `updated_at`, a time, which no file row has yet. The file reader's reply calls the list `rows`, and so does the reply `health_day.py` takes.

### Home
**Tested**: `resurface()`'s `returning` rows are what `select_home()` reads. `tools/headline_check.py` already tests that its headline is what `pick_headline()` reads. A sent message waits 7 days in both `resurface.py` and `outreach_followup.py` (**tested** to be the same number).

## What the review changed, each with a test that failed before
1. **A stalled deal broke the client page.** `deal_stage.whose_move()` returns `'stalled'`, and `client_items.py` refused it as an unknown move. Now `'stalled'` is a move (shown after "waiting on them", not counted as needing Taylor), and a deal he passed on is left out together with its open actions, as the Pipeline already does. One old test used `'stalled'` as its example of an unknown move; it now uses `'later'`.
2. **Portfolio news could not read the firm list.** It needed an `id` the firm list never had, and refused the list's one-line-per-investor repeats. Now a row with no id uses the firm-list key, repeats are merged, and two managers for one company are refused.
3. **The prototype's own big change counted as routine.** "Marlow Systems cuts a fifth of its staff" was not seen as layoffs, so it would have sat behind the routine count. Fractions of staff ("a fifth", "half", "one-third") now count; "cuts a fifth of its prices" still does not.
4. **An expired headline could stay on Home, and a snooze could be ignored.** `home_select.py` and `resurface.py` compare times as text and did not check how they were written. A time written with a space (`'2026-12-24 13:00'`) sorts before every time written with `T`. Both now refuse a time that is not written the one way.
5. **A time with a zone crashed the offline list.** `offline_states.py` accepted it, then failed inside a comparison with a `TypeError`. It now refuses it up front with a clear `ValueError`, along with a bare date or seconds. `status_pages.py` had the same gap and is closed the same way.
6. **A date that does not exist was accepted.** `prospects_auto.py` checked digits only, so `'2026-02-30'` passed. `calendar_week.py` accepted a week date (`'2026-W52-4'`) and both it and `tools/headline_check.py` accepted a space for `T`. All now refuse.

## Differences left as they are
No test shows these breaking anything, and renaming a field would break the callers and the Kotlin drafts for no gain. Punch should know them when he writes the readers.
- **`person` means two things.** In `intro_paths.py` it is a name; in `outreach_followup.py` it is an id. `family_notes.py` uses `person_id`.
- **Three words for "whose turn".** `move` (`deal_stage`, `client_items`), `whose` (`work_rhythm`), `owner` (`meeting_prep` commitments). The values are the same.
- **Three words for a record's condition.** A deal has a `flag`, a trip a `status`, a project and an outreach message a `state`.
- **Dated facts have several names.** `as_of` in most places; `on` for notes and meetings; `noted_on`, `made_on`, `saved_on`, `added_on`, `announced` where the verb matters; `date` on an opinion in `investment_plan.py`.
- **`as_of` is a time in one place.** In `status_pages.usage()` it is a time, because usage is reported by the minute. Everywhere else it is a date.
- **`updated` on a project is "sortable text"**, not required to be a date or a time. `projects.py` only sorts by it.
- **Company ids come from two places.** The firm list makes a key from the name; `client_items.py`, `prospects_auto.py` and news alerts take whatever id Punch's records use. If those are not the firm-list key, Punch's reader has to translate. Not tested here, because the real ids are not known.
- **A deal's `stage` is not checked by `client_items.py`.** It passes through whatever the reader gives. `deal_stage.py` is the only place the seven stages are enforced.
- **Record ids are not prefixed, links are.** `meeting_prep`'s `about` is `'deal:<id>'`; `client_items` items are plain ids. The caller adds or strips the prefix.
- **Two views of a sent message.** `outreach_followup.py` holds the record (dates); `resurface.py` reads a lighter item for Home (`seen_at`, a time). Guessed: Punch builds the Home item from the outreach record.
- **Functions with no owner check, on purpose.** They take no reader of Taylor's data, only records the caller already holds (or, for the headline check, public news). Punch mounts them behind the same owner check as the readers. By module: `calendar_week.py`: `open_times`; `capture_route.py`: `for_agent`, `pick`, `where`; `client_items.py`: `complete`; `daily_habits.py`: `week_start`; `deal_stage.py`: `group_for_view`, `propose_portfolio`, `propose_stage`, `whose_move`; `family_notes.py`: `gift_ideas`, `next_birthday`; `home_select.py`: `band`, `pick_headline`; `investment_plan.py`: `answer`, `choose_mix`; `meeting_prep.py`: `pick_topics`; `offline_states.py`: `after_attempt`, `on_tap`, `refresh_line`, `state_of`; `points_perks.py`: `compare`, `credit_state`, `reminder_due`; `portfolio_news.py`: `classify`, `merge`; `prospects_auto.py`: `add_by_hand`, `fit`, `remove`, `stage_key`; `trip_plan.py`: `find_existing`, `mentions_trip`, `pick_lessons`; `tools/headline_check.py`: `check`, `due`, `happened`, `same_story`, `slots`, `words`.

## For the Kotlin drafts
The drafts under `android/` follow the Python return shapes and assume snake_case JSON. Two things from this review touch them: `PipelineDeal.flag` uses the same three flags, and the colleague page reads `colleague_page()` as it is. The Pipeline, Portfolio and deal page replies still have no Python behind them.
