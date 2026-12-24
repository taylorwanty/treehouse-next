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
- **Buttons** come from `ui/common`: `ExpressiveButton`, `ExpressiveTextButton` (imported `as Button`, `as TextButton`). Cards on Home use `CommandCard(title) { ... }`. Punch and Caesar colors come from `LocalTreehouseIdentityColors`.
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
