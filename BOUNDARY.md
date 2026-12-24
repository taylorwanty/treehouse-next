# Boundary review

Every module checked for two things, Dec 24, 2026: that work and personal records cannot cross, and that nothing sends, books, buys or trades. The checks are in `test_boundary.py` and run with the rest. Nothing here has run on the Mac or been seen on the Pixel.

## What "side" means here
A record's side is what its `side` field says: `'work'` or `'personal'`. A record with no `side` is taken as belonging to the module it was handed to. So these checks stop a record that is **marked** for the other side. They cannot notice personal words inside an unmarked work record, or the reverse. The real guard against that is still the mounting: Punch's routes call only Punch modules with Punch's readers, and Caesar's only Caesar's.

## What the review changed, each with a test that failed before
Before this review, 28 kinds of record were accepted by a module of the wrong side. A personal record handed to these functions went straight through, and in two cases came back out in the result (`client_items.open_actions()` and `prospects_auto.remove()`).

| Module | Side | Records that are now refused when marked for the other side |
|---|---|---|
| `client_items.py` | work | items, actions (also in `needs_you()` and `complete()`) |
| `intro_paths.py` | work | the company, its investors, contacts, colleagues, what a colleague knows, portfolio rows |
| `deal_stage.py` | work | deals in `group_for_view()` |
| `portfolio_news.py` | work | portfolio rows, alerts (also in `merge()`) |
| `prospects_auto.py` | work | fundings, prospects (also in `fit()`, `add_by_hand()`, `remove()`) |
| `colleagues.py` | work | what a colleague knows, notes (colleagues and portfolio rows were already checked) |
| `meeting_prep.py` | work | commitments, bring-up items, topics, last-meeting lines (the meeting itself was already checked) |
| `family_notes.py` | personal | gift ideas, past gifts, notes (the person was already checked) |
| `investment_plan.py` | personal | mixes, the saved choice, holdings, opinions |
| `points_perks.py` | personal | balances, credits, the options in `compare()` |
| `daily_habits.py` | personal | the week's reply, check-ins, workouts (written after the review with these checks from the start; the reply must carry the mark) |

The refusal is a `ValueError`: `'work records only'` or `'personal records only'`. `work_rhythm.py` and `outreach_followup.py` already refused everything and were not changed.

## Modules that serve both sides
No code changed here. Each already kept the sides apart; the review added one cross-check per module.

| Module | How the sides stay apart | Checked |
|---|---|---|
| `projects.py` | One side per call. A project or chat of the other side, or a chat with the other side's agent, is refused. | Yes |
| `resurface.py` | One side per call; the reader is given that side; an item of the other side is refused. | Yes |
| `trip_plan.py` | One side per call. An idea, trip or lesson of the other side is refused. | Yes |
| `calendar_week.py` | In Work the personal calendar is not read at all, and the reverse. An event on the wrong calendar is refused. Only a work event opens meeting prep. | Yes |
| `home_select.py` | In Work, personal cards, headlines and returning rows are left out, and the reverse. | Yes |
| `capture_route.py` | Each agent is given only its own parts. A part waiting for a pick is given to nobody. A kind that belongs to one agent is not offered under the other side's switch. | Yes |
| `attachments.py` | The chat must belong to the agent and side chosen. A call recording is work only. Nothing is worked out before a destination is picked. | Yes |
| `offline_states.py` | `reconnect_plan()` lists one agent's keys only; the queue view follows the switch. It holds keys and times, never contents. | Yes |
| `status_pages.py` | No work or personal records: connection names, routine names and usage numbers. | Read only |
| `tools/headline_check.py` | Public news. The side is only a label for where the headline shows. | Yes |
| `tools/firm_list_import.py` | Work only. Takes the text of a file Taylor exported, only the three allowed columns, and only when he has confirmed work allows it. | Yes |

No module imports another, so no Caesar module can reach a Punch one through code. **Tested.**

## Nothing sends, books, buys or trades
| Check | How |
|---|---|
| No module can reach the network, a file, or another program | Every import in the repository is one of `re`, `datetime`, `hashlib`, `csv`, `io`. No `open`, `exec`, `eval`, `print` or similar is used anywhere. **Tested** by reading the source. |
| No function can be handed something that sends or saves | The only arguments any function calls are `authorize` and `read_...`. **Tested.** |
| No function or argument is named for an outside action | None starts with send, book, buy, trade, sell, order, pay, purchase, transfer, email, post, write, save, delete, upload or submit. **Tested.** |
| The owner check comes first | Every function that takes a reader refuses with `PermissionError` before any reader is called. **Tested** for all of them at once. |
| Proposals wait for Taylor | A stage change, a trip plan and a gift pick carry `needs_confirmation: True`; a heads-up, a credit reminder and a points comparison carry `needs_taylor: True`; a gift pick says `buys: False`; a nudge is an empty draft; "I booked it" and "I sent it" only record his word. **Tested.** |
| Nothing outside is replayed after the Mac comes back | An outside action tapped offline is refused on the spot, is never in `deliver`, and at most has its receipt checked. **Tested.** |

"Tested by reading the source" means the test parses each file and fails if a forbidden import or call appears. It is a strong check for these plain modules, but it is not a sandbox: when Punch mounts a module, the route around it is his code and is not covered here.

## Left as it is
- **A missing `side` is accepted** by every module except `family_notes.py` (people), `meeting_prep.py` (the meeting), `daily_habits.py` (the week's reply) and `outreach_followup.py`, which demand the mark. Firm list rows have no `side`, so demanding it everywhere would break the firm list import. Punch may want to stamp `side` in his readers and make it required later.
- **Only city and dates may cross for a trip** (design review). Nothing here passes anything from one side to the other; `trip_people.py`, still queued, is where that rule will first need a test.
- **The Kotlin drafts were not part of this review.** They were never compiled, and they hold no side checks of their own.

## For new modules
`test_boundary.py` reads the first line of each module: "Unmounted Punch ..." is work, "Unmounted Caesar ..." is personal, anything else that starts "Unmounted" serves both. A new Punch or Caesar module fails `test_every_one_side_module_is_checked_here` until its sample calls are added to `ONE_SIDE` in that file; the crossing tests then run on it by themselves.

## Added after the review
- `trip_people.py` (Punch only): in `ONE_SIDE` with five kinds of record (trip, contact, prospect, colleague, outreach). It is the one place where something is meant to cross: `for_caesar()` hands over a work trip's city and dates and nothing else, and refuses a personal trip. `test_trip_people.py` (`Crossing`) holds that to four fields. Who calls it, and whether Taylor wants a work trip shown on the personal side at all, is not decided.
- `health_day.py` (Caesar only): in `ONE_SIDE` with two kinds of record (the reader's reply, a daily row). The reply must say `side: 'personal'` itself; a row marked for work stops the page even when it is too old to be shown. The first event tomorrow is handed in as a time only, from the personal calendar; a work meeting's time must not be passed here, and nothing in the code can tell.
- `news_feed.py` (both sides, one reader call per side): in 'work' scope the personal reader is not called and the reverse; a story marked for the side that was not asked is refused; a read or saved mark names only the side that holds the story. Checked in `test_boundary.py` (`test_news_feed`) and `test_news_feed.py` (`SidesStayApart`). In 'all' scope both sides' titles are in one list, which is a list for the phone to show, not for either agent to read.
- `briefing_sections.py` (Punch only): in `ONE_SIDE` with four kinds of record (the day's Briefing, a funded company, a portfolio story, another story). A story marked personal is refused even when it would have been left out as a repeat, so The Economist and Fundstrat items never reach the Briefing page.
- `money_overview.py` (Caesar only): in `ONE_SIDE` with four kinds of record (the reader's reply, an account, a spending row, a connection proposal); the reply must carry the mark. It also refuses any account that is not read-only and any record with a field beyond a summary, so an account number or a transaction cannot pass through it. `summary_for_model()` is the one thing meant to leave: short sentences with no amounts. Nothing in the code can stop a caller from sending the page itself to a model; that is the mounting's job.
- `suggestions.py` (both sides, one side per call): the reader is given that side, a suggestion of the other side is refused even when it would never be shown, and an action can only open, draft, add a task, remind or ask. Checked in `test_suggestions.py` (`Owner`, `OneAction`), not in `test_boundary.py`'s both-side class.
- `class_suggestion.py` (Caesar only): in `ONE_SIDE` with five kinds of record (the day's reply, class, event, workout, recovery reading); the reply must carry the mark. It reads the personal calendar only, and both the card and the class sheet say work is not covered. It books nothing: the one action opens the class, `view_class()` says `books: False` and `needs_taylor: True`, and "Not today" only returns the change. **Tested** in `test_boundary.py` and `test_class_suggestion.py` (`NeverBooks`, `PersonalOnly`).
- `search_index.py` (both sides, one side per call): `find_new()` asks the reader for that side's kinds only, demands the mark on every record and refuses one of the other side even when it does not match the query. `one_list()` is for the display layer: it refuses an answer from a side the switch does not show. It does not search what the existing app's two searches already cover. **Tested** in `test_search_index.py` (`SidesStayApart`, `TheSwitch`), not in `test_boundary.py`'s both-side class.
