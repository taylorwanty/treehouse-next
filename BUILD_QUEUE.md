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
- A new Punch-only or Caesar-only module must be added to `ONE_SIDE` in `test_boundary.py`, or the tests fail on purpose; see "For new modules" in `BOUNDARY.md`. (Added by the boundary review, Dec 24.)
- A new module needs a row in `HANDOFF_FOR_PUNCH.md`, in the group that fits, or `test_handoff.py` fails on purpose. (Added with the handoff, Dec 24.)
- A new module, or a new public function in an old one, needs its place in `MOUNTING.md`, or `test_mounting.py` fails on purpose. (Added with the mounting guide, Dec 24.)
- Status words: "written and logic-tested". Never "done" or "working" until it has run on the Mac and Taylor has seen it on his Pixel.

## Done (written and logic-tested)
- [x] `intro_paths.py`: ranked introduction paths, confirmed and possible
- [x] `deal_stage.py`: stages, stage proposals, whose move, stalled and passed

## Design frozen
Taylor froze the design on Dec 24, 2026 at 11:16 PT: "I'm good on the prototype for now. Let's move forward with it." `design/prototype.html` as of that time, plus the decisions below, is what gets built. Build sessions add no new features and change no behavior the prototype shows. New ideas go under a "Later ideas" heading in this file for Taylor, not into code.

## Decisions to honor
- Prospects are added automatically from pre-seed through Series D, mainly West Coast.
- Taylor's usual trip checklist: flights, hotel, meetings set up.
- Headline check: Wall Street Journal, New York Times, The Economist; twice a day.
- Five daily habits, including a morning walk in sunlight.
- Decided by Taylor, Dec 24, 08:56 PT (answers to REVIEW.md questions 1 to 4):
  - "Looks open" stops 30 minutes before a personal event.
  - Points and miles show the balance only. No dollar value until Taylor gives Caesar a rate.
  - When a deal closes, Punch proposes moving it to Portfolio and Taylor confirms, the same as a stage change.
  - The "+" sheet has six choices: Task or reminder, Note, Post-meeting, Meal, Workout, Ask. "Company or person" moves to search.
- Decided by Taylor, Dec 24, about 09:50 PT (in the build session's chat):
  - Deal status and notes may be kept in Treehouse. Still the proposed limit until he says otherwise: stage, next step and short notes only; no diligence files, financials or term sheets.
  - Work allows the firm-wide list to leave the internal platform. This is his confirmation in principle; `tools/firm_list_import.py` still asks for `work_allows` at the time of the import, and the file is still one he exports himself.
  - Treehouse should connect to Trello. Setting up that connection is for Taylor and Punch on the Mac. Build sessions here still make no new connections and hold no credentials; a Trello piece written here takes a reader, like every other module.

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
- [x] Screens as new files: Pipeline and Portfolio, deal page, meeting page, funded company "Best way in", colleague page, calendar week, trip plan, projects, chat box with attachments (written, Dec 24, **not compiled**: the build tools could not be downloaded, so the Kotlin was never built and its JUnit tests were written but never run. Written and logic-tested applies only to the reading checks in `test_android_sources.py`. Files and how to try them in `android/README.md`; guesses in `ASSUMPTIONS.md` under "Android screens")

## More server side (Python), added 07:55 PT Dec 24
- [x] `capture_route.py`: quick add and chat routing to Punch or Caesar; ambiguous items need a pick before anything reaches an agent; work content never goes to Caesar to be classified (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `attachments.py`: photo, file or call recording added in chat; a call recording offers the existing post-meeting recap; destination chosen before upload (written and logic-tested, Dec 24; decides only, uploads nothing; guesses in `ASSUMPTIONS.md`)
- [x] `outreach_followup.py`: drafts, sent, waiting for a reply; comes back after a week without a reply; one collapsed "waiting" count (written and logic-tested, Dec 24; sends nothing; guesses in `ASSUMPTIONS.md`)
- [x] `prospects_auto.py`: automatic Prospects from pre-seed through Series D, mainly West Coast; shows who added it; removable (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `colleagues.py`: colleague pages: their companies, investors they know, Taylor's notes; relationship manager on each portfolio company (written and logic-tested, Dec 24; matched by name; guesses in `ASSUMPTIONS.md`)
- [x] `investment_plan.py`: Caesar's six planning questions; no comparison shown until Taylor's own plan exists; opinions kept apart from decisions (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `status_pages.py`: Connections (working or not, last worked), Routines (ran or missed), Usage (per agent; "reported by you" when it cannot be read) (written and logic-tested, Dec 24; view only; guesses in `ASSUMPTIONS.md`)
- [x] `offline_states.py`: saved on phone, sent, done, needs attention; last refresh time; nothing external replayed after reconnecting (written and logic-tested, Dec 24; guesses in `ASSUMPTIONS.md`)
- [x] `family_notes.py`: birthdays, gift ideas, past gifts and notes, Caesar only (written and logic-tested, Dec 24; buys nothing; guesses in `ASSUMPTIONS.md`)

## Review (do these with fresh eyes; change code only where a test proves the problem)
- [x] Consistency review: read every module and check that shared things (company, deal, person, colleague, investor, meeting, trip) use the same field names and date formats; write `DATA_SHAPES.md`; fix mismatches with tests (written and logic-tested, Dec 24: `DATA_SHAPES.md` and `test_data_shapes.py`; six mismatches fixed, each with a test that failed before; differences left alone are listed in `DATA_SHAPES.md`)
- [x] Design review: compare each module with `design/prototype.html` and the decisions in this file; list gaps in `REVIEW.md`; fix small ones, queue large ones (written and logic-tested, Dec 24: `REVIEW.md` and `test_design_review.py`; two small gaps fixed with tests, four larger ones queued below, four questions for Taylor in `REVIEW.md`)
- [x] Boundary review: confirm no work-side module can be called with personal data and the reverse; confirm nothing sends, books, buys or trades; add tests that prove it (written and logic-tested, Dec 24: `BOUNDARY.md` and `test_boundary.py`; 28 kinds of record were accepted by a module of the wrong side and are now refused, each with a test that failed before; modules that serve both sides needed no change; what the checks cannot see is listed in `BOUNDARY.md`)

## From the design review (queued Dec 24; see `REVIEW.md`)
- [x] `daily_habits.py`: the five daily habits (Meditate, Voice journal, Spanish, Read 20 min, Morning walk in sunlight) and the weekly workout count; Caesar only (written and logic-tested, Dec 24; today only, no streaks; saves nothing; guesses in `ASSUMPTIONS.md`)
- [x] `trip_people.py`: people worth seeing on a work trip: a prospect, a contact not seen in months, a colleague in that office; Punch only; proposes, sends nothing; only city and dates may cross to Caesar (written and logic-tested, Dec 24; proposes only, sends nothing; guesses in `ASSUMPTIONS.md`)
- [x] `investor_page.py`: who Taylor knows there, the portfolio companies the investor backs and who manages each, colleagues who know them, recent deals; Punch only (written and logic-tested, Dec 24; reads the firm list rows as they are; nothing is asked or sent; guesses in `ASSUMPTIONS.md`)
- [x] `suggestions.py`: one suggestion format (what, why, source and date, one action, Review later, Skip), about three a day; one side at a time (written and logic-tested, Dec 24; checks and picks only, writes no suggestion; guesses in `ASSUMPTIONS.md`)

## Apply Taylor's four answers (Dec 24, 08:56 PT)
- [x] Apply the four decisions above in `calendar_week.py`, `points_perks.py`, `deal_stage.py` or `client_items.py`, and `capture_route.py`, with tests; mark the four questions answered in `REVIEW.md`; update the Kotlin drafts and `design/` notes to match (written and logic-tested, Dec 24: `test_taylor_answers.py`; open times stop 30 minutes before a personal event, a balance has no dollar value without Taylor's own rate, `deal_stage.propose_portfolio()` proposes and waits, the \"+\" sheet is the six; `REVIEW.md` marked; differences from the prototype in `design/NOTES.md`; Kotlin: deal page rules only, **not compiled**, screen not wired; guesses in `ASSUMPTIONS.md`)

## Next batch (added Dec 24, 11:15 PT from the Treehouse HQ chat)
Parts of the prototype with no module yet. Check the Dec 18 dashboard first: if a piece already exists there, write only what is new and say so.
- [x] `whoop_csv.py`: read the CSV file Taylor downloads from Whoop into daily rows (recovery, sleep, strain, heart-rate variability); bad rows reported, never guessed; Caesar only; no connection (written and logic-tested, Dec 24: `test_whoop_csv.py`; reads the text of a file he hands over, returns rows and a list of bad lines, saves nothing; nothing in the Dec 18 dashboard read this file, so all of it is new; headings written without sight of a real export, and keeping the rows waits on Taylor's approval of health storage; in `ONE_SIDE`, `spec/personal_and_shared.md` section 4 and `HANDOFF_FOR_PUNCH.md` row 34; guesses in `ASSUMPTIONS.md`)
- [x] `health_day.py`: the Health page's Today view from those rows: three readings, each compared with his usual, sleep debt, tonight's bedtime, every reading with its update time; nothing device-specific in the names so a new band fits (written and logic-tested, Dec 24: reads the rows `whoop_csv.py` hands back, unchanged; no usual with fewer than 7 earlier days; no lights-out without his own wake-up time; `test_health_day.py`; in `ONE_SIDE`, `spec/personal_and_shared.md` section 4, `DATA_SHAPES.md` and `HANDOFF_FOR_PUNCH.md` group D; "Steps so far" is not built because the file has no steps; guesses in `ASSUMPTIONS.md`. Where the rows are kept still waits on Taylor's approval of health storage)
- [x] `class_suggestion.py`: a class that "may fit" from the calendar Treehouse can see, with the reason; "View class" only; never books; respects rest days and the weekly workout goal (written and logic-tested, Dec 24: suggests one class at most and only opens it; books nothing; nothing like it in the Dec 18 dashboard, so all of it is new; no source of class times exists yet, and without one it suggests nothing; `test_class_suggestion.py`; in `ONE_SIDE`, `spec/personal_and_shared.md` section 4 and `HANDOFF_FOR_PUNCH.md`; where it differs from the prototype is in `design/NOTES.md`; guesses in `ASSUMPTIONS.md`)
- [x] `news_feed.py`: News filters (All, Portfolio, Funding, Saved and the rest), saved stories, and the headline appearing in News once read (written and logic-tested, Dec 24: `test_news_feed.py`; lists and marks only, and each tap hands back one change for the caller to keep; the Dec 18 dashboard already has a Saved queue (`release/saved_items.py`), so Saved is not rebuilt and only the filters, New or Read on every story and the headline rule are new; serves both sides with one reader call per side, checked in `test_boundary.py`; written without sight of the News that ships in 2.4.41, so Punch checks that first; one difference from the prototype's list in `design/NOTES.md`; in `spec/work.md` section 7 and `HANDOFF_FOR_PUNCH.md` row 26, whose later rows moved down one; guesses in `ASSUMPTIONS.md`)
- [x] `briefing_sections.py`: Morning Briefing sections in order: funded companies, Your portfolio, other stories; nothing listed twice (written and logic-tested, Dec 24: the three groups in order, empty ones left out, nothing listed twice and every left-out item reported with its reason; opening it hands back one read mark for the caller to save; `test_briefing_sections.py`; in `ONE_SIDE`, `spec/work.md` section 2 and `HANDOFF_FOR_PUNCH.md` group C. New here: the Dec 18 app serves the Briefing as one block of text, so the reader that supplies funded companies and stories as separate records is still Punch's to write. One guess needs an answer: a portfolio company that raised is listed under Funded companies, not Your portfolio; guesses in `ASSUMPTIONS.md`)
- [x] `search_index.py`: one search across companies, investors, people, colleagues, deals, clients and trips, limited to the current scope (written and logic-tested, Dec 24: **search already exists in the Dec 18 dashboard** (`release/universal_search.py` and `release/personal_search.py`), so only what is new was written: finding the kinds the new modules add (colleagues, deals, clients, trips, family), in the existing search's reply shape, and the rule for one list limited to the switch. Companies, investors and people stay with the existing search and are not searched again; `test_search_index.py`; in `HANDOFF_FOR_PUNCH.md` and `BOUNDARY.md`; guesses in `ASSUMPTIONS.md`)
- [x] `trello_pipeline.py`: Taylor's seven stages mapped to board lists through a reader and a proposed-change writer callback; no credentials, no network; one record per action (written and logic-tested, Dec 24: `test_trello_pipeline.py`, on a made-up board; the Dec 18 dashboard already has the Trello boundary (`release/scoped_trello.py`, `release/trello_actions.py`), so only the stage-to-list match, cards read as deals and the card move as a proposal are new; **no writer callback**: the side checks allow a function only the owner check and readers, so a confirmed move is handed back as one change for Punch to carry out, and passing in a writer would need Taylor to change that check; a list is a stage only by exact name or his pin; in `ONE_SIDE`, `spec/work.md` section 6 and `HANDOFF_FOR_PUNCH.md` row 29, whose later rows moved down one; guesses in `ASSUMPTIONS.md`)
- [x] `money_overview.py`: the later-idea Money page as rules only: every account read-only, each connection needs his OK, summaries only; no numbers invented (written and logic-tested, Dec 24: rules only, nothing connected. An account that is not read-only stops the page; one without the day he said yes is not shown or added up; a record with an account number, a transaction or a sign-in detail is refused whole; a total with a part missing is left out; Caesar's model gets at most three short sentences with no amounts. `test_money_overview.py`; in `ONE_SIDE`, `spec/personal_and_shared.md` section 5 and `HANDOFF_FOR_PUNCH.md` group D; guesses in `ASSUMPTIONS.md`. **Gate:** storage, each connection and the program that adds accounts up all still wait on Taylor)

## Hardening (fresh eyes; these find problems, they do not add features)
- [x] Break-it review, work side: for each work-side module, write tests for awkward inputs (empty lists, missing fields, duplicate names, dates in the wrong order, very long text, the same thing said two ways). Fix what breaks. List what you found in `HARDENING.md` (written and logic-tested, Dec 24: `test_hardening_work.py` and the "Work side" section of `HARDENING.md`. Sixteen modules; nineteen kinds of break fixed, each with a test that failed before, among them a note that could move a deal backwards, a second quarterly call or deal raised by a stray space, "California" read as outside the West Coast, and a company with two managers on file handed on as Taylor's own; every public function now refuses a wrongly shaped record instead of crashing. Two older tests changed to match, both noted. Seven things found and left for Taylor or Punch are listed in `HARDENING.md`)
- [ ] Break-it review, personal side and shared: the same for the personal-side and shared modules (in progress since 2026-12-24 19:25 UTC)
- [x] Mounting guide (`MOUNTING.md`): for each module, the exact place in treehouse-dashboard's Dec 18 `api.py` it would mount, the route, the owner check, and the reader it needs, written as a proposed change Punch can read. Change nothing in treehouse-dashboard (written, Dec 24: `MOUNTING.md` has a row for each of the 37 modules: its place in the Dec 18 `api.py` (nine places, each quoted as one exact line of that file), a proposed route for every function that reads Taylor's data, the functions with no route, a proposed switch, and its readers and who writes them; three pieces are marked not mounted. Written and logic-tested applies only to the reading checks in `test_mounting.py`, which hold the guide to the code here; they cannot read treehouse-dashboard. A proposal: nothing was mounted, treehouse-dashboard was not changed, and it was written against commit `e20582c` without sight of 2.4.36 to 2.4.40)
- [ ] Kotlin drafts second pass: read every file under `android/` against `android/README.md` and the reference branch for names that do not exist there; fix or list them in `ASSUMPTIONS.md`; still "not compiled" (in progress since 2026-12-24 19:35 UTC)

## Documents
- [x] Build spec, part 1 (`spec/work.md`): Home, Briefing, funded company and Best way in, Act, meeting prep and recap, Pipeline and Portfolio, portfolio news, colleagues. For each screen: what it shows, the rules (name the module), and a test Taylor can do on his Pixel to call it done (written, Dec 24: nine screens, each with what it shows, the rules by module and function, what Punch still has to supply, and a Pixel test; the investor page was added; six prototype features with no module behind them are listed at the end. Written and logic-tested applies only to `test_spec_work.py`, which checks that every function and file the spec names exists. No Pixel test has been run)
- [x] Build spec, part 2 (`spec/personal_and_shared.md`): Calendar, trips, family, Health, Money and points, Chat and attachments, quick add, Projects, status pages, offline. Same format (written, Dec 24: eleven screens in part 1's format, each with a Pixel test; `test_spec_personal.py` checks that the modules, functions, numbers and examples it names are real. Written and logic-tested applies to that check; no Pixel test has been run)
- [x] `HANDOFF_FOR_PUNCH.md`: how to bring these pieces into the real app, in order, smallest first; what to run; what each assumption in ASSUMPTIONS.md needs checked against 2.4.40 (written, Dec 24, with reading checks in `test_handoff.py`: 27 pieces in five groups, smallest and safest first; how to bring one in; the first thing to check against 2.4.40 for each, with `ASSUMPTIONS.md` as the full checklist; what waits on Taylor. Written without sight of 2.4.36 to 2.4.40)
- [ ] Android compile: if `./gradlew` can download everything, compile the Kotlin drafts against the Dec 18 reference branch with `-PunsignedPreview`, fix what fails, and record the result. If any download is refused, write the refused host under Blocked and stop (**not compiled** so far; Taylor answered Dec 24, see "Blocked" below: fetching the missing files from the same allowed host is now allowed, within the limits written there. Tried that way at about 10:00 PT: stopped at the first file, which was still missing after five tries; see "Android compile, second attempt" under Blocked. Still **not compiled**)
  - Notes from the Treehouse HQ chat, Dec 24, 09:10 PT: Taylor allowed `*.gradle.org`, `dl.google.com`, `maven.google.com` and `repo.maven.apache.org`. Gradle 9.9.1 now downloads. The Android SDK installs with Google's command-line tools from `dl.google.com` (`sdkmanager "platforms;android-37.0" "build-tools;37.0.0" "platform-tools"`, then set `ANDROID_HOME`). `./gradlew :app:compileDebugKotlin -PunsignedPreview` then fails at dependency resolution with "Could not find" for a different handful of Maven Central artifacts on each run, with no refused host reported, so it looks like intermittent misses through the proxy. Try plain reruns a few times (no `--refresh-dependencies`, so found files stay cached). `repo1.maven.org` is not allowed; do not try other hosts. If it still fails after five reruns, record the missing artifacts under Blocked and stop.
- [x] Recovery kit for the Mac (not for build sessions: written in the Treehouse HQ chat, which has the outage notes)
- [x] Canopy roadmap update (not for build sessions: written in the Treehouse HQ chat after the design is frozen)

## Gaps from the build spec (queued Dec 24, about 09:40 PT; Taylor: "in favor of all of the above")
These are prototype features with no code behind them, listed at the end of `spec/work.md`. Neither needs a new connection.
- [x] `pipeline_move.py`: "Move to pipeline" on a funded company page. Proposes one new deal at the first stage for a company that has none open; Taylor confirms and the caller saves it; a company already in the pipeline, or one he passed on, is not proposed again without his say. Punch only. Add it to `ONE_SIDE` in `test_boundary.py` and to `spec/work.md` (move it out of the gaps list). (written and logic-tested, Dec 24: proposes only, and the caller saves the one deal after Taylor confirms; `test_pipeline_move.py`; in `ONE_SIDE`, `spec/work.md` section 3 and `HANDOFF_FOR_PUNCH.md` row 13, whose later rows moved down one; guesses in `ASSUMPTIONS.md`)
- [x] `client_cadence.py`: quarterly calls and investor check-ins that come up by themselves when due. From each client's last call and last investor check-in dates, works out what is due, due soon or late, and hands back the items `client_items.py` already shows (`quarterly_call`, `investor_check_in`); one open item per client per kind, never a duplicate. Punch only. Record the guessed interval in `ASSUMPTIONS.md`. Add it to `ONE_SIDE` and to `spec/work.md`. (written and logic-tested, Dec 24: works out late, due and due soon, and hands back the items for the caller to save; `test_client_cadence.py`; a call every three months as the prototype shows, an investor check-in every six months **guessed**; in `ONE_SIDE`, `spec/work.md` section 6 and `HANDOFF_FOR_PUNCH.md` row 14; guesses in `ASSUMPTIONS.md`)

## Later ideas (for Taylor; not built)
- **A saved story that News does not list.** A routine story at a colleague's company can be opened from the Portfolio page and saved, but Saved only lists stories that All shows, so it would not be found there. The prototype behaves this way and `news_feed.py` matches it. Should Saved show every story he saved? (From the `news_feed.py` build, Dec 24.)

## Blocked
### Android compile (Dec 24, about 09:20 PT): not compiled
The Kotlin drafts under `android/` have still never been built. Nothing in treehouse-android was changed; the attempt used a separate throwaway copy of `card/dynamic-home-polish2-20261218` (f22d1c4) with the drafts copied in.

What worked: Gradle 9.9.1 downloaded, and the Android SDK (platform 37.0, build tools 37.0.0, platform tools) installed from `dl.google.com`. No host was refused.

What stopped it: the build never got as far as reading the Kotlin. It fails while fetching the build tools' own libraries. `repo.maven.apache.org`, which is allowed, sometimes answers "not found" (404) for a file that exists: asking for the same file three times in a row gave found, not found, found. Gradle remembers a "not found", so after the second run the same 27 files stayed missing on every rerun. Six runs in all (the first and five reruns, one download at a time), as the note above allows; then stopped. The plugin site (`plugins.gradle.org`) does not help, because it sends each request on to the same host.

The 27 files still missing (all on Maven Central): FastInfoset-1.2.16, annotations-13.0, asm-commons-9.9, asm-tree-9.9, asm-util-9.9, bcpkix-jdk18on-1.80.2, commons-io-2.16.1, flatbuffers-java-1.12.0, guava-33.4.0-jre, httpclient-4.5.14, httpcore-4.4.16, javapoet-1.13.0, javax.inject-1, jaxb-runtime-2.3.2, jdom2-2.0.6, jimfs-1.1, jna-platform-5.6.0, juniversalchardet-1.0.3, kotlin-compiler-runner-2.4.21, kotlin-gradle-plugin-api-2.4.21-gradle96, kotlin-klib-commonizer-api-2.4.21, kotlin-reflect-2.4.21, kotlin-stdlib-2.4.21, kxml2-2.3.0, tensorflow-lite-metadata-0.2.0, tink-1.7.0, txw2-2.3.2. These are only the build tools' libraries; the app's own libraries come after and would likely hit the same fault.

For Taylor to decide (none was tried):
1. **Wait for the Mac.** Punch compiles the drafts there. Nothing to allow.
2. **Let a build session fetch each missing file itself from the same allowed host, retrying a "not found", into a folder the throwaway copy reads.** Most likely to get a compile. It uses no new host, but it is a different method from "plain reruns", so it needs his yes.
3. **Let a build session tell Gradle to forget what it remembers (`--refresh-dependencies`) and rerun.** Simple, but every file is asked for again and each can miss again, so it may never finish.

**Taylor's answer (Dec 24, about 09:40 PT, in the build session's chat):** go ahead; he is in favor of what gets the prototype built out for Punch and Mo. So option 2 is allowed, with these limits:
- Only `repo.maven.apache.org`, `dl.google.com`, `maven.google.com` and `*.gradle.org`. No other host, no mirror, no cache site. A host that is refused is written here and the attempt stops.
- Each missing file is asked for at its own official address, one at a time, at most five tries per file. A file still missing after five tries is listed here and the attempt stops.
- Fetched files go into a folder inside the throwaway copy, which that copy's build reads. treehouse-android is never changed, and nothing fetched is committed to treehouse-next.
- If the app's own libraries hit the same fault, the same method and limits apply to them.
- Whatever the result, the status words stay honest: "compiled here against the Dec 18 branch" is not "runs" and is not "seen on the Pixel". Fix only what the compiler proves is wrong in the drafts under `android/`, and record each fix.

### Android compile, second attempt (Dec 24, about 10:00 PT): not compiled
Tried the way Taylor allowed above (his option 2), inside its limits. The Kotlin drafts under `android/` have still never been built. treehouse-android was not changed, and nothing fetched was committed here; the attempt used a new throwaway copy of `card/dynamic-home-polish2-20261218` (f22d1c4) with the drafts copied in.

What worked: Gradle 9.9.1 and the Android SDK (platform 37.0, build tools 37.0.0, platform tools) downloaded again. No host was refused.

What happened: one plain run of `./gradlew :app:compileDebugKotlin -PunsignedPreview` failed as before, while fetching the build tools' own libraries, this time with 33 of them not found (a different set from the 27 above, which fits a fault that comes and goes). The fetch then asked for the first missing file at its own address on `repo.maven.apache.org`, one try at a time:

- `com/google/auto/value/auto-value-annotations/1.6.2/auto-value-annotations-1.6.2.pom`: not found (404) five times in a row, about a second apart.

That is the limit, so the attempt stopped there, as the rule says. No other missing file was asked for, and the compile was not run again.

What this adds to the first attempt: the "not found" answers are not evenly random. The same address can miss many times running (another file missed three of three, a third answered found, found, not found), so five quick tries per file is not enough to get through 33 libraries (a few files each), let alone the app's own libraries after them.

For Taylor to decide (none was tried):
1. **Wait for the Mac.** Punch compiles the drafts there. Nothing to allow. Still the sure way.
2. **Loosen the limit:** more tries per file, with a longer wait between them (for example ten tries, a minute apart). Same hosts, same folder, same rules otherwise. It may get a compile; it may also just take longer to stop.
3. **Stop trying to compile here** and tick this item off as "not compiled, left for Punch", so scheduled runs stop spending time on it.

Until he answers, a build session should not repeat this attempt: the limits above have been used.
