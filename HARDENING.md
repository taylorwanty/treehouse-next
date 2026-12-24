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
