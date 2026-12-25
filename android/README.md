# Android: names and patterns read from the Dec 18 branches

Read-only notes from `taylorwanty/treehouse-android`, taken on Dec 24, 2026 so the Kotlin written under `android/` matches the app. Nothing in that repository was changed. Nothing here has been compiled or run. Guesses are in `ASSUMPTIONS.md` under "Android"; this page is only what the branches show.

## What was read
| Branch | Commit | Last change (Pacific) | Read for |
|---|---|---|---|
| `card/dynamic-home-polish2-20261218` | f22d1c4 | Dec 18, 08:35 | Home rules, cards, scope switch, tests (main reference) |
| `card/intel-hub-fix-20261218` | 947516a | Dec 18, 08:07 | Navigation, Intelligence hub |
| `card/calendar-fields-20261218` | 8c2a793 | Dec 18, 06:40 | Calendar reader and JSON field names |
| `card/app-polish-v86-3-fix2-20261218` | 5c8bfc6 | Dec 18, 06:50 | Version numbers |
| `card/tasks-filter-20261218` | d7093a9 | Dec 18, 06:40 | All / Work / Personal filter on Tasks |
| `consolidated-v78` | 12a0320 | Dec 10 | Base the branches are compared with |

These branches are separate lines of work, not one merged app. No single branch holds everything, and none is the live 2.4.36 to 2.4.40 code.

## Project
- One Gradle module, `:app`. Root project name `HermesControl`. Gradle 9.9.1, Android Gradle plugin 9.5.1, Kotlin 2.4.21, Java 21.
- Code package `com.m57.hermescontrol`. Installed app id `com.taylorwanty.punchcaesar` (`.dev` added for debug builds).
- `compileSdk` and `targetSdk` 37, `minSdk` 26. Default version on these branches: 2.4.35, code 53.
- Jetpack Compose with Material 3 (1.5.0-rc01, for the Expressive components), Navigation 3, Retrofit 3 with OkHttp 5, kotlinx.serialization, Room with SQLCipher, Coil 3.
- Debug builds refuse to build without Taylor's private signing settings (`PUNCH_CAESAR_SIGNING_PROPERTIES`), unless `-PunsignedPreview` is passed. Signing stays with Punch.

## Where things live
- `ui/shell/`: every Treehouse screen (89 files). New Treehouse screens belong here. The rest of `ui/` is the Hermes Mobile app the fork came from (chat, kanban, sessions, skills, settings and so on).
- `data/model/`: JSON shapes shared across screens. Shapes used by one screen sit in that screen's file instead.
- `data/remote/`: `HermesApiService` (Retrofit), `ApiClient`, `OkHttpProvider`.
- `NavigationKeys.kt`, `ScreenRegistry.kt`, `Navigation.kt`, `NavigationController.kt` at the package root.
- Tests: `app/src/test/java/com/m57/hermescontrol/ui/shell/` (84 files), same package as the code.

## Names
- A screen body is a composable called `<Thing>Content`: `ManualMeetingPrepContent`, `ProfessionalProspectsContent`, `OwnerRelationshipsContent`, `UnifiedTasksContent`, `TodayScreenContent`. Almost everything is `internal`.
- A file of wire shapes and checks is `<Thing>Contract.kt`; rules with no screen code are `<Thing>Rules.kt` (`DynamicHomeRules.kt`).
- A reader used inside a composable is `remember<Thing>(...)`: `rememberDynamicHomeCalendar`, `rememberHomeChannelListing`.
- Navigation keys are `@Serializable data object <Thing>Screen : NavKey`, or a `data class` when it carries an id: `TreehouseModuleScreen(moduleId, itemId)`.
- Agents: `enum class AgentRoute { PUNCH("Punch", "default", ...), CAESAR("Caesar", "personal-agent", ...) }`. The second value is the Hermes profile id.
- The All / Work / Personal switch: `enum class V83ShellMode { ALL, WORK, PERSONAL }`. Its own comment says it is "visual organization only" and it grants no access.
- Sections under Work and Personal: `enum class TreehouseModule(owner: AgentRoute, label, actionLabel, description)`. Existing entries include `MEETING_PREP`, `COMPANY_INTELLIGENCE`, `PORTFOLIO_COMPANIES`, `RELATIONSHIPS`, `MY_TASKS`, `EVENTS` (Punch) and `PERSONAL_TASKS`, `INVESTMENTS`, `WORLD`, `TRAVEL`, `WEDDING` (Caesar). Opened with `openTreehouseModule(module)`.
- Home: `HomeBand { MORNING, WORKDAY, EVENING, LATE }`, `HomeCardKind`, `HomeSignals`, `HomeCard`, `HomeLayout`, `HOME_CARD_CAP = 6`, `dynamicHomeLayout(now, mode, signals)`. A calendar row or task on Home is a `HomeCommitment(title, source, start, end, id, prepQuery, timing, ...)`.

## Patterns
- **Rules are pure functions** in their own file: no fetching, no clock of their own (the time is passed in), no changes to inputs. Each has a plain JUnit test beside it.
- **Reading data.** A composable calls `rememberHomeOwnerRead(key) { owner -> ... }`. Inside, `scopedPunchService(owner.requestScope, PATH, includeProfileQuery = false)` returns the Retrofit service. `scopedPunchService` stops unless the active profile is Punch's. Personal tasks use a separate `scopedPersonalTasksService`, which stops unless the profile is Caesar's.
- **A reply is used only if** it is a success, is marked `no-store` (the calendar also requires `private`), and passes the screen's own checks. Anything else becomes "no data" and the card disappears or shows a quiet "unavailable" line. `response.errorBody()?.close()` is always called.
- **Server paths** are constants at the top of the file: `"api/plugins/punch-briefing/owner/dynamic-home/calendar"`, `"api/plugins/punch-briefing/owner/meeting-prep/manual"`.
- **JSON names.** The shared `Json` turns Kotlin names into snake_case, and it rewrites `@SerialName` values too. Where the server sends camelCase (`startsAt`, `endsAt`, `isMeeting`), the field is marked `@JsonNames("startsAt")`. The calendar fix on Dec 18 was exactly this.
- **Each reply carries a `schema` text** (`"treehouse-dynamic-home-calendar-v1"`) and the reader refuses any other value.
- **No private text in navigation.** A meeting title is handed to Meeting Prep through a random handle (`HomePrepSeed`), so nothing readable is saved in the back stack.
- **Buttons** come from `ui/common`: `ExpressiveButton`, `ExpressiveTextButton` (imported `as Button`, `as TextButton`). Cards use `CommandCard(title) { ... }`. Punch and Caesar colors come from `LocalTreehouseIdentityColors`.
- **Wording** is written in the Kotlin files as plain English, not in string resources.
- **Tests** use JUnit 4 asserts (`org.junit.Assert.*`), names in backticks that read as sentences, fixed dates with the Pacific offset written out, and small private helpers at the top of the class. MockK and Turbine are available. Compose screen tests are under `androidTest/`.

## Already in the app, to reuse instead of rebuilding
- **Meeting prep:** `ManualMeetingPrep.kt` and the `MEETING_PREP` module. The new meeting page should extend it.
- **Calendar:** `DynamicHomeCalendar.kt` reads today's meetings and tomorrow's first, with a `coverage` value of ready, partial or unavailable for each day.
- **Portfolio and prospects:** `ProfessionalProspectsContent`, `ProfessionalWorkspaceContract.kt`, the `PORTFOLIO_COMPANIES` module.
- **Relationships:** `RelationshipVaultContract.kt`, `RelationshipFollowUpContract.kt`, `OwnerRelationshipsContent`.
- **Projects:** the fork already has Hermes's own Projects (`ui/projects/ProjectsScreen.kt`, `ProjectsViewModel.kt`, `data/model/ProjectModels.kt`: `ProjectInfo` with id, name, folders, archived) plus `PunchProjectsScreen` and `ProjectsMetadataContent`. In Hermes a session belongs to the project whose folder holds it.
- **Chat attachments:** `data/model/Attachment.kt` and `ui/chat/components/AttachmentTray.kt`, `ChatComposer.kt`, `ChatComposerState.kt`.
- **Quick add and capture:** `QuickAdd.kt`, `QuickAddContent.kt`, `CaptureRouting.kt`, `MeetingCapture.kt`, `MeetingUpload.kt`.
- **Trips:** a `TRAVEL` module under Caesar that shows a status page.

## Screens written on Dec 24 (drafts, not compiled)
Kotlin for the nine screens in the queue is under `android/app/src/main/java/com/m57/hermescontrol/ui/shell/`, with JUnit tests under `android/app/src/test/java/com/m57/hermescontrol/ui/shell/`. The folders mirror the app so Punch can copy a file straight across. The build never got as far as the Kotlin here (Maven Central is allowed and reachable, but answers "not found" at random for files that exist; see "Blocked" in `BUILD_QUEUE.md`), so **none of it has been compiled and none of the Kotlin tests have been run**.

| Screen | Rules (pure, tested) | Screen (thin, untested) | Reads the reply of |
|---|---|---|---|
| Pipeline and Portfolio | `PipelinePortfolioRules.kt` | `PipelinePortfolioContent.kt` | `deal_stage.py` for stages; list shapes are new |
| Deal page | `DealPageRules.kt` | `DealPageContent.kt` | `deal_stage.py` (`propose_stage`, `propose_portfolio`); page shape is new |
| Meeting page | `MeetingPageRules.kt` | `MeetingPageContent.kt` | `meeting_prep.py` (`prepare`) |
| Funded company, "Best way in" | `BestWayInRules.kt` | `BestWayInContent.kt` (one card) | `intro_paths.py` (`rank_paths`) |
| Colleague page | `ColleaguePageRules.kt` | `ColleaguePageContent.kt` | `colleagues.py` (`colleague_page`) |
| Calendar week | `CalendarWeekRules.kt` | `CalendarWeekContent.kt` | `calendar_week.py` (`calendar_week`) |
| Trip plan | `TripPlanRules.kt` | `TripPlanContent.kt` | `trip_plan.py` (`start_plan`) |
| Projects | `ProjectsRules.kt` | `ProjectsContent.kt` | `projects.py` (all three functions) |
| Chat box with attachments | `ChatAttachRules.kt` | `ChatAttachContent.kt` (sheet body) | nothing; it decides who an attachment goes to |

How they are built:
- **Each screen takes its reply as a parameter.** No file here fetches anything: there is no server path, no Retrofit method and no `scopedPunchService` call. Punch adds the reader (`remember<Thing>(...)`), the `HermesApiService` method and the navigation key, because those live in existing files and this repository only adds new ones.
- **Rules refuse rather than guess.** Every `<thing>View(...)` function returns null for a reply it does not fully understand, and the screen then shows one quiet "unavailable" line (the meeting page shows no prep at all).
- **Work and personal stay apart.** Pipeline, Portfolio, deal, meeting, "Best way in" and colleague are Punch only. Trip plan and Projects take an `AgentRoute` and refuse a reply for the other side. Calendar week refuses a reply holding an event from a side the switch is not showing, and takes work and personal titles as two separate maps. A chat attachment goes to one agent; in All it asks first.
- **Nothing sends, books or buys.** Buttons hand a tap back to the caller. Moving a deal's stage and marking it passed ask first. The trip plan has no booking buttons or outside links.

What can be checked here: `test_android_sources.py` (run by `python3 -m unittest`) reads the Kotlin and checks that every screen has rules, a screen and a test; that brackets balance; that rules files import only serialization and `java.time`; that no file mentions a network library, a web address or a server path; that work-only files never name Caesar in code; and that every rule function is called by its test. It cannot tell whether the Kotlin builds.

First thing for Punch: copy the files in, run `./gradlew :app:testDebugUnitTest --tests "*RulesTest"`, and fix what the compiler finds.

## After Taylor's four answers (Dec 24)
- **Deal page.** `DealPageRules.kt` gained `PortfolioProposal`, `portfolioOffer()` and `portfolioConfirmQuestion()` for a closed deal, with a test in `DealPageRulesTest.kt`. `DealPageContent.kt` was **not** changed: the button and confirm step are still to be wired. These lines have not been compiled.
- **Calendar week.** No Kotlin change. The phone shows the open times the reply gives, so the 30-minute rule arrives with the reply.
- **Points and the "+" sheet** have no Kotlin drafts here. When the "+" sheet is drafted it takes its six choices and their order from `capture_route.KINDS` and `LABELS`.

## Second pass over the names (Dec 24)
Every file here was read again against this page and the reference branch (f22d1c4). No name the drafts use is missing from that branch, no name they declare is already taken in `ui/shell`, and nothing needed fixing in the Kotlin. Two statements in the notes were corrected. What was checked, and what a name check cannot see, is in `ASSUMPTIONS.md` under "Android drafts, second pass". `test_android_names.py` holds the drafts to the app names written down from that reading. Still **not compiled**.

## Design tokens (Dec 24)
`app/src/main/java/com/m57/hermescontrol/theme/TreehouseTokens.kt` is one new file in the app's `theme` package: the prototype's colours, text styles, corners, spacing steps and sizes as plain values, under one object. **Not compiled.** The Home and Briefing match pass is the first to use it; the other match passes in `BUILD_QUEUE.md` follow. `design/TOKENS.md` in this repository lists every value beside the prototype's own and beside the Dec 18 theme, with what differs. Guesses are in `ASSUMPTIONS.md` under "Design tokens".
## Home and Briefing match pass (Dec 24)
The queue's "look just like the prototype" pass for pictures 01 to 06, 41 and 42. There was no Home or Briefing draft before, so these are new files, still **not compiled**:

| Screen | Rules (pure, tested) | Screen (thin, untested) | Reads the reply of |
|---|---|---|---|
| Home | `HomeMatchRules.kt` | `HomeMatchContent.kt` | `home_select.py` (`select_home`) for which cards and in what order; the cards' contents are handed in |
| Morning Briefing sheet, heads-up note | `BriefingMatchRules.kt` | `BriefingMatchContent.kt` | `briefing_sections.py` (`briefing`) |

- Every colour, size and text style comes from `TreehouseTokens.kt`; the files write no number of their own. `HomeMatchContent.kt` holds the shared pieces `PrototypeCard`, `PrototypeCardHead`, `PrototypeRow`, `PrototypeTag` and `PrototypeText`. The later match passes should use these, not new ones.
- Seven `@Preview`s with the prototype's made-up data: Home morning, midday with headline, evening, work only, personal only; the Briefing sheet; the heads-up note. Open the file in Android Studio to see them beside the pictures in `design/screens/`.
- The app's `TodayScreenContent.kt` and `DynamicHomeRules.kt` are untouched and unused. Home is Punch's to swap.
- `test_home_match.py` holds the Kotlin's order, labels and words to `home_select.py`, `briefing_sections.py` and `design/prototype.html`, and its colours and sizes to the tokens. Guesses are in `ASSUMPTIONS.md` under "Home and Briefing match pass".

## Match pass, companies and deals (Dec 24)
The queue item "Kotlin match pass, companies and deals". The screens below were set beside their reference pictures in `design/screens/` and the prototype's own markup and styles, and rewritten to show the same things in the same order, with the same words, spacing and colours. Still **not compiled**, and no Kotlin test has been run. Nobody has seen any of it on a screen: "matches" here means the numbers and words were read from the prototype and checked by `test_match_companies_deals.py`, not that anyone compared pictures.

| Picture | Screen | File | What changed |
|---|---|---|---|
| `07` | Funded company, with "Best way in" | `FundedCompanyContent.kt` (new), `BestWayInContent.kt` | The whole page is new: the buttons, the round and its investors, what you’ve logged, what we already know, in the news. The card now has the sage "Confirmed" tag, the gold "Possible", outlined buttons, and the second button "Open Maya" |
| `09`, `27` | Client with two open items; a colleague's company | `ClientPageContent.kt` (new) | New. Two screens in one file: `ClientPageContent` and `ColleagueCompanyContent` |
| `10` | Deal page | `DealPageContent.kt` | Gold "Your move" line above the next step, filled and outlined buttons, round stage marks, link rows under People |
| `25`, `26` | Pipeline and Portfolio | `PipelinePortfolioContent.kt` | The two-part switch, the seven count boxes, the seven-part bar under each deal, gold next steps, the Trello line, colleague cards with the office beside the name |
| `28` | Colleague page | `ColleaguePageContent.kt` | Link rows, the filled "Draft a note" |
| `29` | Investor page | `InvestorPageContent.kt` (new) | New |
| `30` | Prospects and All fundings | `ProspectsContent.kt` (new) | New |

Other new files:
- `DealsLook.kt`: the colours, text sizes, corner sizes and spacing these screens use, each written beside the prototype style it was read from, and the small building blocks made from them (card, link row, the three buttons, tag, switch, stage bar, stage mark). The screens above take every colour and text size from it and no longer use `CommandCard` or the app theme.
- `CompanyPagesRules.kt` with `CompanyPagesRulesTest.kt`: the wording rules of the four new pages, pure, with a JUnit test (not run).
- `CompaniesDealsPreviews.kt`: thirteen Compose previews, at least one for each picture above, filled with the prototype's made-up data. This is how Punch sets a screen beside its picture in Android Studio.

Changed signatures, for whoever wires these: `PipelinePortfolioContent`, `DealPageContent` and `ColleaguePageContent` each gained `onBack` (pass null when the app's own bar has a back arrow); `PipelinePortfolioContent` gained `updated`; `BestWayInCard` gained `onOpenPerson`. `BestWayInRules.kt` gained `openPersonLabel()`, with a test.

The four new pages take plain values (`FundedCompanyPage`, `InvestorPage`, `ClientPage`, `ColleagueCompanyPage`, `FundingRow`), not a server reply: no Python module here returns a whole page, so Punch's reader fills them from `intro_paths.py`, `investor_page.py`, `client_items.py`, `client_cadence.py` and `prospects_auto.py`.

Where a screen still differs from its picture, and why, is in `design/NOTES.md` under "Match pass, companies and deals". Guesses are in `ASSUMPTIONS.md` under "Android match pass, companies and deals".

## Match pass, meetings, calendar and trips (Dec 24)
Three of the first drafts were laid out again to the prototype: `MeetingPageContent.kt` (picture 08), `CalendarWeekContent.kt` (picture 32) and `TripPlanContent.kt` (the "started a plan" card; no picture). **Not compiled.**

- They no longer use `CommandCard` or the theme: cards are the shared `PrototypeCard`, and every colour, size and text style is a `TreehouseTokens` value. Rows are drawn in each file, because the last row of a card has less space under it than `PrototypeRow` gives.
- `MeetingPageContent` takes one more value, `today`, so a topic can say "today" and a past note can lead with "Nov 18". "Bring up" is a round tick on a row that is the tick box as a whole. A commitment shows its words alone.
- Rules changed with their tests: `topicLine(topic, today)`, new `lastLine` and `meetingDayLabel`; `workCopyLine` says the weekday alone while the copy is under a week old; new `calendarSourceLine`; today's heading has no comma after the weekday; new `tripHeaderLine` and `tripLessonLines`, and a lesson ends "I’ve planned around that."
- Ten `@Preview`s with the prototype's made-up data sit at the foot of the three screen files. Open a file in Android Studio to see them beside `design/screens/08-meeting-page.png` and `32-calendar-this-week.png`.
- Not covered: the calendar's "Today and next", the trip page and Family and friends had no draft. They are the next item in `BUILD_QUEUE.md`.
- `test_match_meetings_calendar_trips.py` holds the words to `design/prototype.html`, the colours and sizes to the tokens, and the previews to the prototype's data and to `meeting_prep.py`, `calendar_week.py` and `trip_plan.py`. Guesses are in `ASSUMPTIONS.md` under "Match pass, meetings, calendar and trips".

## Sheets and status match pass (Dec 24)
Pictures 11 to 15, 17 to 19 and 43. Still **not compiled**.

| Screen | Rules (pure, tested) | Screen (thin, untested) | Reads the reply of |
|---|---|---|---|
| "+" sheet, search | `AddSearchRules.kt` | `AddSearchContent.kt` | `capture_route.py` (`KINDS`, `LABELS`) for the six choices; `search_index.py` (`one_list`) |
| Status menu, Routines, Usage, Connections, reconnect sheet, offline banner | `StatusPagesRules.kt` | `StatusPagesContent.kt` | `status_pages.py` (`routines`, `usage`, `connections`) |
| Projects list and project page | `ProjectsRules.kt` (unchanged) | `ProjectsContent.kt` (laid out again) | `projects.py` |

- `StatusPagesContent.kt` holds `PrototypeSheet` (title, body, Close at the bottom right) and `PrototypeSheetRow`. Every sheet should use them; the project page is the one exception, because the prototype gives it "All projects" and Close in one row.
- `ProjectsListContent` and `ProjectPageContent` each gained an `onClose` argument.
- The "+" sheet shows Taylor's six choices, so it differs from picture 11 on purpose.
- Fourteen `@Preview`s with the prototype's made-up data. `test_sheets_match.py` holds the words and choices to the modules and the prototype. Guesses are in `ASSUMPTIONS.md` under "Sheets and status match pass".

## Match pass: Act, News and Chat (Dec 24)
Six new files in `ui/shell` and three tests, **not compiled**, the JUnit tests never run:

| Screen | Rules (pure, tested) | Screen and previews | Reads the reply of |
|---|---|---|---|
| Act: Commitments, Suggested, Daily | `ActRules.kt` | `ActContent.kt` (4 previews) | `work_rhythm.py` (`work_rhythm`), `daily_habits.py` (`habits_today`); the other cards take plain rows |
| News, the Portfolio filter, story sheet | `NewsRules.kt` | `NewsContent.kt` (4 previews) | `news_feed.py` (`news_list`) |
| Chat page, routing box, chat box, project chat | `ChatBoxRules.kt` | `ChatBoxContent.kt` (4 previews) | nothing yet; it words what the phone shows |
| "Add to chat" sheet | `ChatAttachRules.kt` (unchanged) | `ChatAttachContent.kt` (laid out again, 3 previews) | nothing |

- Colours, text styles, corners and gaps all come from `theme/TreehouseTokens.kt`; none of these files sets one of its own or uses `MaterialTheme`.
- The prototype's building blocks (card, row, button, tick box, segments, page heading) are the `Anc...` functions at the bottom of `ActContent.kt`. `DealsLook.kt`, from the companies and deals pass, holds a second set written at the same time; they should become one.
- To look at them on the Mac: copy the files in with `TreehouseTokens.kt`, open one in Android Studio and use the preview pane, or run `./gradlew :app:testDebugUnitTest --tests "*ActRulesTest" --tests "*NewsRulesTest" --tests "*ChatBoxRulesTest"` for the rules.
- `test_match_act_news_chat.py` holds the words, the order of the cards and the token each piece uses to `design/prototype.html`. Guesses are in `ASSUMPTIONS.md` under "Match pass: Act, News and Chat".

## Match pass, personal (Dec 24)
The queue item "Kotlin match pass, personal". There were no drafts of these pages, so all of it is new, written from the prototype's markup and styles and the pictures `35`, `36`, `37` and `40`. Still **not compiled**, and no Kotlin test has been run. Nobody has seen any of it on a screen. These pages are Caesar's: mount them only behind the personal owner check, never from a Punch route.

| Picture | Page | File |
|---|---|---|
| `35` | Health, the Today view: three rings, sleep line, Caesar's class card, the week of recovery, compared with your usual, tonight, quick check-in | `HealthTodayContent.kt` |
| `36` | Investment check: the plan card, the mix against the plan (only once he has a plan), what stands out, the two lists | `InvestmentCheckContent.kt` |
| `37` | Money: Points and perks, everything together, investments, how this would stay private, spending | `MoneyContent.kt` |
| `40` | The five habits and the week's workouts, as rows for the habits sheet to place. Act's Daily view has its own habit rows in `ActContent.kt`, written by the Act pass at the same time: keep one of the two | `DailyHabitsContent.kt` |

Also new: `PersonalPagesRules.kt` with `PersonalPagesRulesTest.kt` (the wording and number rules, pure; the test is not run) and `PersonalPreviews.kt` (seven previews with the prototype's made-up data, at least one for each picture).

How they are built:
- **One set of values.** Every colour, text style and size on these four pages comes from `TreehouseTokens.kt`, or from the pieces in `DealsLook.kt` (card, row, buttons, tag); no page writes a number of its own.
- **Plain values in, taps out.** Each page takes values Caesar's reader fills from `health_day.py`, `class_suggestion.py`, `investment_plan.py`, `money_overview.py`, `points_perks.py` and `daily_habits.py`. No file here fetches, and no reply shape is set.
- **Not drawn:** the Subscriptions card on Money, and the prototype's dashed "Preview: a low-recovery day" button, which belongs to the prototype.
- **Money is still a later idea.** The page is the look only. Storage, each connection and the program that adds accounts up all wait on Taylor; Health waits on his approval of health storage.

Health's Training and Food views were written afterwards: see "Health, Training and Food views" below. Where a page differs from its picture, and why, is in `design/NOTES.md` under "Match pass, personal". Guesses are in `ASSUMPTIONS.md` under "Android match pass, personal".

## Preview app (Dec 24)
`preview/` is a separate small app, "Treehouse Preview", that lists every drafted screen and opens each draft's own `@Preview` with the prototype's made-up data. Own app id (`com.taylorwanty.treehouse.preview`), no network permission, none of the real app's code. **Not compiled.** What it is and exactly what to run: `PREVIEW_APP.md` in this folder.

## Calendar day and family (Dec 24)
Two screens that had no draft, written to the prototype as new files. **Not compiled**, and their JUnit tests have never been run.

| Screen | Rules (pure, tested) | Screen (thin, untested) | Reads the reply of |
|---|---|---|---|
| Calendar, "Today and next" (picture 31) | `CalendarDayRules.kt` | `CalendarDayContent.kt`, with `CalendarPageHead` for the top of both calendar views | a new shape, `CalendarDayResponse`; trips as `TripSummary` rows (also new) |
| Family and friends, and one person (picture 34) | `FamilyPageRules.kt` | `FamilyPageContent.kt`: `FamilyPageContent` and `FamilyPersonContent` | `family_notes.py` (`family_page`, `person_page`) |

- Family is Caesar's: both rules refuse any other agent, and a work trip handed in with family refuses the page. "Pick" hands the tap back; `family_notes.pick_gift()` answers with a task for Taylor to confirm. Nothing is ordered or bought.
- The calendar takes work titles, personal titles, work trips and personal trips as four separate values, so nothing from one side travels with the other. `tripRowView` makes a trip's row for both screens.
- Every colour and size is a `TreehouseTokens` value and the cards are `PrototypeCard`. Three previews in each screen file.
- `test_calendar_day_family.py` holds the words to the prototype, the family side to Caesar, and the previews to the prototype's data and to what `family_notes.py` and `trip_plan.py` give for it. Guesses are in `ASSUMPTIONS.md` under "Calendar day and family drafts".
- Still no draft: the trip page (picture 33). Next item in `BUILD_QUEUE.md`.

## Health, Training and Food views (Dec 24)
The queue item the personal pass left for later. Written from the prototype's markup: there is **no reference picture** of either view, so they can only be set beside the prototype itself. Still **not compiled**, no Kotlin test has been run, and nobody has seen them on a screen. Caesar's pages.

- `HealthTrainingFoodContent.kt`: `HealthTrainingContent` (Caesar's class card, workouts this week with a bar for each type and Caesar's line, recent classes) and `HealthFoodContent` (meals with Log meal and Edit, logged calories for the last seven days with a dashed box for a day with nothing logged).
- `HealthMoreRules.kt` with `HealthMoreRulesTest.kt`: the wording and the bar sums, pure; the test is not run.
- `HealthMorePreviews.kt`: four previews with the prototype's made-up data, each view with and without something logged.

One switch and one class card now serve all three views: `HealthViews` and `HealthNudgeCard` in `HealthTodayContent.kt`. `HealthTodayContent` changed to match: its two callbacks for Training and Food became one, `onChooseView`, which hands back the view tapped; the caller shows it.

Every colour and size comes from `TreehouseTokens.kt` or the pieces in `DealsLook.kt`. The one number worked out on the page is a bar's height from a count of calories.

## Trip page (Dec 24)
`TripPageRules.kt` and `TripPageContent.kt`, written to picture 33 as new files. **Not compiled**, and the JUnit test has never been run.

- It takes a trip as a `TripSummary` and, for a work trip only, the reply of `trip_people.people_to_see()`. A trip for the other side, or people handed in for a personal trip, refuses the page.
- "I booked it" hands the tap back with the trip and the step; `trip_plan.mark_step()` records his word. Nothing is booked.
- Since Dec 25 (Taylor: links allowed, links only) a Flight or Hotel card still to do has the filled "Open Delta" or "Open Marriott" before "I booked it". The two addresses are fixed in `TripPageRules.kt` (`TRIP_STEP_LINKS`); the screen hands the tap back through `onOpenLink` and opens nothing itself, so opening the address in the browser is yours to wire. Not compiled.
- It does not look like the picture in three places, on purpose: no options or prices, no "Open times" line, and no "From your weekly work copy". Each is a question for Taylor in `ASSUMPTIONS.md` under "Trip page draft".
- Three previews. `test_trip_page.py` holds the words to the prototype, the people to the work side, and the preview to what `trip_people.py` and `trip_plan.py` give.
