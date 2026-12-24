# Hardening: what the break-it reviews found

Each section is one review. A finding is fixed only where a test proves it; the rest is listed for a decision.

## Personal side (Dec 24)

Tests: `test_hardening_personal.py`. Written and logic-tested; nothing here has run on the Mac or against real records.

**How it was done.** Every Caesar-only module was given awkward records and arguments: a field removed, `None`, the wrong kind of value, a list that is not a list, an id that is a list, dates that are not dates or do not exist, numbers that are not numbers, 5,000 characters of text. The sweep reuses the sample calls `test_boundary.py` keeps for each module (several thousand calls), so a new Caesar-only module is swept as soon as it joins `ONE_SIDE`. Hand-written tests then cover the cases the queue names: empty lists, missing fields, duplicates, dates in the wrong order, very long text, the same thing said two ways.

**The rule held.** An awkward record is refused with a `ValueError`. It never stops the page with another kind of error, and it is never quietly read as something else. Before this review 21 of the 28 new tests failed.

### What broke, and is fixed
| Module | What happened | Now |
|---|---|---|
| All eight | A record with a field missing, a list that was not a list, a date that was not text, or an id that was a list crashed with `KeyError`, `TypeError` or `AttributeError` (about 160 field and call pairs). Nothing wrong was shown, but a route would have answered "server error" where it should say "bad record" | Each module checks a record's shape where it is read (`_need`, `_rows`, and a text check in its date helper) and refuses it |
| `investment_plan.py` | A holding's share given as `True` counted as 1 percent; text or a missing share crashed | A share must be a real number, 0 or more. Shares used as weights (300 and 100) still work |
| `investment_plan.py` | `answer()` accepted an answer of any length, and crashed on answers that were not a dictionary | An answer over 2,000 characters is refused, not cut (`MAX_ANSWER`, **guessed**) |
| `daily_habits.py` | A workout note of any length was accepted | A note over 500 characters is refused, not cut (`MAX_NOTE`, **guessed**) |
| `family_notes.py` | `gift_ideas()` crashed on a past gift with no name | A past gift with no name hides no idea |
| `whoop_csv.py` | A file handed over with no download date crashed | Refused |
| `class_suggestion.py` | A timed event with no end, a recovery reading with no time, or rest days that were not a list crashed | Refused |
| `money_overview.py` | An account with no id, kind or label, or a proposal with no date, crashed | Refused |

### Checked and already right (now pinned by a test)
- Empty lists are a real nothing, not "not known": `Habits 0/5 · Workouts 0/3 this week`.
- The same habit said another way ("Reading", "read") is refused, not guessed.
- The same gift written two ways ("Wooden train-set", "wooden  trainset") is one idea.
- Dates in the wrong order are refused: a class or event that ends before it starts, a workout, a balance, a last contact or a birthday after today.
- A credit used for more than it is worth, a negative amount, or half a cent is refused.

### Found and left as it is (for Taylor, Punch or Caesar to decide)
- **Text that comes from Caesar's own records is not limited in length**: a person's name, a note about them, where a check-in came from. Only what Taylor types here (a workout note, a planning answer) has a limit. Cutting or refusing a saved note is a display choice for the phone.
- **Ids `1` and `'1'` are two different records.** Nothing here mixes numbers and text for ids, but a store that did would show two rows.
- **A habit check-in dated after today is ignored without a word**, while a workout dated after today stops the class suggestion. Neither shows anything wrong; they are just not alike.
- **A weekly workout target can be any whole number**, so `Workouts 0/1000000000 this week` is possible. The target is Taylor's own number.
- **`choose_mix()` reads only the first ten characters of the day**, so `'2026-12-24 and more'` is taken as Dec 24.

## Work side (Dec 24)

Tests: `test_hardening_work.py`. Written and logic-tested; nothing here has run on the Mac or against real records.

**How it was done.** Every Punch-only module was read line by line for the six kinds of awkward input the queue names, and each suspicion was written as a test before anything was changed. Then the personal-side sweep was run over the work side: every field of every sample record `test_boundary.py` keeps is removed or given each of 22 awkward values, and every sample call is made (more than 10,000 calls). A new Punch-only module is swept as soon as it joins `ONE_SIDE`. Modules covered: `briefing_sections`, `client_cadence`, `client_items`, `colleagues`, `deal_stage`, `intro_paths`, `investor_page`, `meeting_prep`, `outreach_followup`, `pipeline_move`, `portfolio_news`, `prospects_auto`, `trello_pipeline`, `trip_people`, `work_rhythm`, and `tools/firm_list_import`. `briefing_sections` and `trello_pipeline` were written while this review ran: they are swept, but were not read line by line.

Before the fixes, 38 of the first 74 hand-written tests failed, and the sweep found 164 field crashes and about 40 argument crashes.

### What broke, and is fixed
| Module | What happened | Now |
|---|---|---|
| `deal_stage.py`, `portfolio_news.py` | **Very long text hung.** A note or headline of 100,000 characters took 6 to 18 seconds in the keyword rules, and the time grows with the square of the length | A note over 5,000 characters is not judged (`MAX_NOTE`, **guessed**) and proposes nothing. A headline is read for its first 300 characters (`MAX_TITLE`) |
| `deal_stage.py` | **A note could move a deal backwards.** "We sent the diligence list back in May" on a closed deal proposed reopening it at "Diligence list sent" | A proposal is only ever for a later stage |
| `intro_paths.py` | One contact with no last-contact date stopped the whole page | A contact he has never contacted is not a way in and is left out, as on the investor page. A portfolio line with no date is kept, after the dated ones |
| `intro_paths.py` | The same person showed twice: a contact listed twice, a manager on two lines of the firm list, or a colleague written "Dana Whitfield" in one place and "dana  whitfield" in another (shown as confirmed and again as possible) | One path per person per investor, with the newest date |
| `client_items.py` | **Two actions with no title hid each other.** Both read as the same action, so the second vanished and was reported as a duplicate. Titles of only punctuation did the same | An action with no words in its title is never taken for another |
| `client_items.py` | A due date written another way ("12/31/2026") was compared as text and showed on Home as due today | A due date must be `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM`; anything else is refused. Home's `today` must be a real day |
| `client_items.py`, `prospects_auto.py` | `complete()` and `remove()` saved any text as the time ("yesterday") | The time must be `YYYY-MM-DDTHH:MM` |
| `client_items.py` | `needs_you()` counted the same item twice where the page refuses it | Refused in both |
| `client_cadence.py`, `pipeline_move.py` | **A stray space made a second record.** An open quarterly call saved under `' c1 '` was not seen for client `c1`, so a second call was raised; an open or passed deal saved under `'c1 '` was not seen, so a second deal was proposed | Company ids are compared without the stray spaces |
| `portfolio_news.py` | An alert with no headline or no time stopped the page | Left out and counted in a new `unreadable` number. A time written another way is refused, as everywhere else |
| `portfolio_news.py` | The firm list was refused when one manager was written two ways on two lines, though `colleagues.py` accepted the same list. The summary named that manager twice | One manager, named once. Two different managers are still refused |
| `meeting_prep.py` | **Awkward openers got through when spelled another way**: "lay-offs", "lay offs", "laying off", "sue", "sues", "suing" | Added to the words that are never offered. Taylor still has to confirm the full list |
| `meeting_prep.py`, `outreach_followup.py`, `work_rhythm.py`, `colleagues.py`, `trip_people.py` | A missing date (a "last time" line, a sent message, a meeting, a note) crashed | Refused. A replied message now needs its sent date too |
| `colleagues.py`, `investor_page.py`, `portfolio_news.py`, `trip_people.py`, `tools/firm_list_import.py` | **Names not in Latin letters lost their letters in the key.** Two different companies or colleagues written in another alphabet became one, and the firm list reported a manager conflict between them. "Zoë Labs" and "Zo Labs" were the same company | The key keeps letters and digits of any alphabet. Keys for plain names are unchanged (tested for all copies). A name with no letters or digits is refused |
| `prospects_auto.py` | **"California" was outside the West Coast.** Only "CA", "OR", "WA" were known, so a state written in full was skipped with the reason "outside West Coast" | The three states are known in full and in the old short forms. "Washington, DC" is still outside |
| `prospects_auto.py` | "Seed round" and "Series A round" were an unknown stage, so the company was never added | The word "round" after a stage is dropped |
| `investor_page.py` | Two contacts with one name and no ids stopped the page | Both are shown; the second gets the id `name-2` |
| `tools/firm_list_import.py` | **A company with two managers on file came out as Taylor's own.** Its lines were handed on with no manager, and everything that reads them takes "no manager" to mean "Yours" | Its lines are left out of `rows` and stay listed under `conflicts` until that is settled. One older test was changed to say so |
| All fifteen modules | A record with a field missing, text where a list belongs, or a number where text belongs crashed with `KeyError`, `TypeError` or `AttributeError`. Nothing wrong was shown, but a route would have answered "server error" | Every public function refuses such a record with a `ValueError` that names what was missing and keeps the first error attached. The owner check and a plain "not found" come through unchanged |

**How the last row was done, and its cost.** The personal side checks each record's shape field by field. With fifteen modules, this review did it at the door instead: each public function turns those three kinds of error into a `ValueError`. It is blunter. A real mistake inside a module would also come out as "a record is not in the shape this reads", though the first error is still attached to it. Punch may prefer field-by-field checks when he brings a piece in.

### Checked and already right (now pinned by a test)
- Nothing at all (no items, no alerts, no clients, no contacts, headings only) is an empty answer in every module, never an error.
- Every way of saying no ("isn't", "haven't", "never", "not") stops a stage proposal.
- Dates in the wrong order are refused: a last call after today, a trip that ends before it starts, a sent date or a last contact in the future. A funding dated in the future is left out.
- One story from two outlets, with different capitals and the outlet's name on the end, is one story.
- Two messages to one person are one live message. One company with two rounds is added once, from the newer.
- A missing stage or place is never guessed. A person with no city or no date is counted, not guessed.
- A firm list cell that is too long or is not a name is skipped by line number, and one manager written two ways is one manager.

### Found and left as it is (for Taylor or Punch to decide)
- **The keyword rules can be fooled by ordinary sentences.** "They closed the data room" proposes Closed; "signed the NDA" proposes Underwriting; a headline with "plans to buy new machines" reads as an acquisition, and "CEO fired up about the launch" as a leadership exit. Every stage change still waits for Taylor's confirmation, and `ASSUMPTIONS.md` already says the headline rules are keywords only. A fix means better rules or Punch's own reading, which is a design choice.
- **One wrong date still stops a whole list.** A single client with a last call dated after today refuses the entire cadence list, and one malformed alert time refuses all portfolio news. That is the repository's rule (refuse loudly, show nothing wrong), but on the phone it means a blank page from one typo. Punch to decide whether a route should skip and count the one bad record.
- **A city is matched by its name alone.** A contact in "Seattle, WA" is not found for a trip to "Seattle", and nothing tells Portland, Oregon from Portland, Maine.
- **Text from Punch's records has no length limit**: a goal, a commitment, a title, a note about a colleague. Only the two places where long text cost time were limited.
- **The same commitment written twice** under two ids shows twice on the meeting page, and a bring-up item that repeats a commitment in other words shows in both lists. Only a shared `task_id` joins them.
- **A proposal dated after the day it is confirmed** is accepted by `pipeline_move.confirm_move()`.
- **Company ids come from two places** (the firm-list key, and Punch's own ids), as `DATA_SHAPES.md` already says. The key change above touches only names outside the Latin alphabet.

