# Build queue

Work through this top to bottom. One piece at a time. A piece is done only when its tests pass and it is pushed.

## Rules
- Design source: `design/prototype.html` (the clickable prototype, made-up data) and the Treehouse HQ project docs: `claude/treehouse-design-review-2026-12-24.md` and `claude/treehouse-build-plan-2026-12-24.md`.
- Match treehouse-dashboard conventions as of Dec 18: unmounted functions, `authorize` and reader callbacks, minimal dictionaries, `unittest`.
- New files only. Never change treehouse-android, treehouse-dashboard or hermes-agent-local.
- No real data, no credentials, no network calls in tests, no new connections.
- Work-side modules are for Punch only. Personal-side modules are for Caesar only. Nothing crosses.
- Nothing sends, books, buys or trades. Proposals always need Taylor's confirmation.
- Record every guess about the current app in `ASSUMPTIONS.md`.
- Status words: "written and logic-tested". Never "done" or "working" until it has run on the Mac and Taylor has seen it on his Pixel.

## Done (written and logic-tested)
- [x] `intro_paths.py`: ranked introduction paths, confirmed and possible
- [x] `deal_stage.py`: stages, stage proposals, whose move, stalled and passed

## Decisions to honor
- Prospects are added automatically from pre-seed through Series D, mainly West Coast.
- Taylor's usual trip checklist: flights, hotel, meetings set up.
- Headline check: Wall Street Journal, New York Times, The Economist; twice a day.
- Five daily habits, including a morning walk in sunlight.

## Next, server side (Python)
- [x] `home_select.py`: what Home shows by time of day; six-card ceiling; replacement rule; headline strip once; Briefing first in the morning (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `resurface.py`: unread and read-but-unresolved items by type; dismiss and snooze respected (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `portfolio_news.py`: yours (all) and colleagues' (big changes only); duplicate stories merged; big-change definition (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `meeting_prep.py`: goal, open commitments, bring up, one or two topics as questions; omit when nothing fits (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `calendar_week.py`: combined week, "looks open" times, work copy date shown (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `trip_plan.py`: plan from a reminder, existing-trip check, debrief lessons applied to the next plan (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `client_items.py`: a client with several open items; one record per action (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `projects.py`: project status, chats grouped per project (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `points_perks.py`: balances, credits with end dates, reminders before they end (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `work_rhythm.py`: daily work rhythm tracked from activity (Briefing read, reach-outs sent, meetings recapped, moves cleared); no manual ticking (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)

## Tools
- [x] `tools/headline_check.py`: three outlets, twice a day, high bar, second-source confirmation; fake feeds in tests (written and logic-tested, Dec 24; decides only, does not fetch; guesses in `ASSUMPTIONS.md`)
- [x] `tools/firm_list_import.py`: one-time file with company, investor and relationship manager names; source and date kept (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)

## Android (Kotlin, not compiled here)
- [x] Read the Dec 18 branches for names and patterns; write `ASSUMPTIONS.md` (written, Dec 24: read-only notes in `android/README.md`, guesses in `ASSUMPTIONS.md` under \"Android\"; no Kotlin yet, not compiled)
- [ ] Screens as new files: Pipeline and Portfolio, deal page, meeting page, funded company "Best way in", colleague page, calendar week, trip plan, projects, chat box with attachments (in progress since 2026-12-24 15:51 UTC)

## Documents
- [ ] Build spec per screen with a test for "done"
- [ ] Recovery kit for the Mac
- [ ] Canopy roadmap update (after the Treehouse design is frozen)
