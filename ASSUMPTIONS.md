# Assumptions

Every guess about the current app, by piece. Punch to confirm or correct each one before mounting. Nothing here has been checked against 2.4.36 to 2.4.40.

## home_select.py
- **Where it runs.** Guessed: in the display layer that already assembles Home, not inside Punch or Caesar. It sees card kinds, sides and ids only, never card contents. If Home is assembled per agent today, call it once per side with `scope='work'` or `scope='personal'`.
- **Time bands.** The prototype has three (morning, midday, evening); the Dec 18 Home rules had four. Guessed hours: morning 05:00 to 10:00, midday 10:00 to 17:00, evening from 17:00, and 22:00 to 05:00 treated as evening. Taylor never confirmed the hours. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Card kinds and order** are copied from the prototype's Home, not from the live app: briefing, tasks, today, deals, people, reading, habits, next, nudge, recap, tomorrow, needs_booking. The live card names are unknown.
- **Deals card** shows only in Work scope; in All scope the prototype shows deals as one line inside the tasks card.
- **Headline in the morning.** The prototype shows the strip from midday only. The design review says it must not repeat above a Briefing that leads with the same story, so a different story is allowed in the morning, placed under the Briefing. Taylor to confirm. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **What gives way.** When a headline or a returning card would make seven, the lowest card in the order is dropped (usually habits). Guessed; the review only says a returning item "replaces something".
- **Returning items in the morning** have no reserved place and sit last, so they are the first to give way.
- **Times** are text like `2026-01-05T11:30` in phone local time, compared as text.

## resurface.py
- **Where it runs.** Guessed: called once per side, with Punch's reader for work and Caesar's for personal, and its `returning` list is passed straight to `home_select.select_home`. It sees ids, types and yes/no states only.
- **Item types** are made up from the prototype, not the live app: briefing, client_news, funded_company, outreach_draft, sent_message, news (work); suggestion, reading (personal). Live names unknown.
- **What returns when.** From the prototype: an unread Briefing at midday inside "Still to do"; unread client news and a read-but-not-acted funded company in the evening. Guessed: an untouched outreach draft at midday or evening inside the people card; a personal suggestion read but not acted on in the evening; general news and reading never return.
- **An unread funded company does not return by itself.** Guessed: the unread Briefing row already covers it.
- **"Returns once"** is read as: one part of one day. The caller must save the `mark` for each returned id; the item stays until that part of the day ends. The live app has nowhere to save this yet.
- **Yesterday's items lapse** from Home and live on in Act and News. Guessed; Taylor only described same-day returns.
- **Sent messages.** One count while waiting, then each returns once after seven days without a reply (Taylor's "return after a week"), in any part of the day, then goes back into the count. How a reply is detected is Punch's reader's job and is not known.
- **Limit of three** returning items at a time, from "about three a day" in the build plan; the rest are listed as `held`. Guessed.
- **Dismiss** is forever; **snooze** to a later day means the item lapses (except sent messages, which stay in the count).

## meeting_prep.py
- **Where it runs.** Guessed: beside the existing `release/meeting_prep_projection.py`, which today returns one verified brief as text. This piece needs the brief in parts (goal, commitments, bring up, topics, last time). Whether Punch's pre-meeting skill can supply parts, or only text, is not known. It does not replace the existing projection.
- **It writes no words.** Punch's reader supplies the goal, the questions and the reason each topic fits. This piece only checks, trims and orders.
- **Section order** is the prototype's meeting page: Goal, Still open from last time, Bring up, Worth mentioning, last time. Empty sections are left out; with nothing at all, no prep is shown.
- **Commitments**: yours before theirs, oldest first. Guessed. Each must carry a source.
- **One record per action.** A commitment or bring-up item that is also a task carries `task_id`. A bring-up item whose task is already an open commitment is not listed twice. The live task id format is unknown.
- **Topics**: two at most, newest first; each must end as a question, carry a source, a date and Punch's reason it fits. Older than seven days is dropped (guessed).
- **Awkward openers.** The review names only layoffs. Guessed list of tags: layoffs, lawsuit, investigation, death, departure, down_round, missed_payment; plus a small word check on untagged questions. Taylor to confirm the list. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Bring-up ticks** (`done`) are passed through; where the tick is saved in the live app is unknown.

## portfolio_news.py
- **Source.** Guessed: Punch's reader turns the Google News alert emails it already receives into rows with a company id, headline, outlet, link and time. How Punch matches an alert to a portfolio company today is unknown; an alert whose company is not in the portfolio list is counted and never shown.
- **Whose company.** `manager` is None for Taylor's companies and the relationship manager's name for a colleague's. The live vault field name is unknown.
- **Big change** is decided from the headline only, by keywords, for the six kinds Taylor accepted. It will miss unusual wording and can be fooled by a headline about another company. When a headline fits two kinds, the more serious one is used: shutdown, acquisition, layoffs, leadership exit, lawsuit, funding. That order is a guess.
- **Duplicates.** Same company plus the same link, the same headline (outlet name cut from the end), or the same kind of big change on the same day. Two different leadership exits at one company on one day would show as one story. Guessed.
- **Coverage.** Taylor's alerts cover West Coast companies only today, so colleagues' sections stay thin until new alerts exist. Nothing here creates alerts.
- **Heads-up.** The story only says a draft may be offered to the manager. Nothing is drafted or sent here.

## calendar_week.py
- **Where it runs.** Guessed: in the display layer behind the Calendar's "This week" tab, like `home_select`. It is given two readers, Punch's for the work copy and Caesar's for the personal calendar, and calls only the one the Work or Personal switch allows. Open times are worked out here from times alone, so neither agent sees the other's calendar.
- **No titles.** It returns ids, sides and times; the screen asks each side for its own titles. If the live app already holds both sets of titles on the phone, this can pass them through instead. Punch to say which.
- **Hours a day "looks open".** Guessed: 9:00 AM to 6:00 PM every day, weekends too (the prototype shows open times on Saturday and Sunday). Taylor never gave hours.
- **Shortest gap offered.** Guessed: 90 minutes. Since Taylor's Dec 24 answer, open times stop 30 minutes before a personal event (see "Taylor's four answers" below); work events have no such gap.
- **Today** starts from the next half hour; past days offer nothing.
- **An all-day event blocks the whole day** (the prototype shows no open time on Christmas). A birthday entered as all-day would block too; the live calendars may need a "free" marker, which is not read here.
- **Tentative events** (such as a trip week Punch has pencilled in) are shown and marked, and do not block open times. Guessed.
- **Work copy.** The reader is expected to give the date the copy was made. Guessed: older than 7 days counts as too old and no open times are offered; with no copy at all, the same. The events of an old copy are still shown, with its date.
- **How far the copy reaches** is unknown. If the reader gives `covers_through`, days after it offer no open times; if it does not, every day in the week is treated as covered.
- **Daily copy instead of weekly** is still Taylor's decision; `STALE_AFTER_DAYS` would drop to 1 or 2.
- **Times** are text like `2026-01-05T11:30` in phone local time. Time zones and travel days are not handled.

## client_items.py
- **Records.** Guessed shapes: an item (deal, request, quarterly call or investor check-in) belongs to one company; an action belongs to one item. Whether the live app or the Trello "Venture Deal Pipeline" board has anything like an item or an action id today is unknown.
- **Whose move** comes from Punch's reader as `you`, `them` or `done` (for deals, from `deal_stage.whose_move`; stalled and passed deals are expected to be left out or sent as `done` by the reader). Not checked against the app.
- **One record per action** is enforced by id: two actions with the same id are refused. Two open actions on the same item with the same wording are treated as one written twice: the first in the reader's order is shown, the pair is reported as a possible duplicate, and nothing is deleted.
- **Home** shows an action when it is due today or overdue. Guessed; the review only says items that need him also show on Home and in Act.
- **"Need you" count** counts items, so a client with two items waiting on Taylor counts twice. The prototype counted companies. Taylor to confirm. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Completing** returns the change only. Where the live app stores a done time is unknown.

## trip_plan.py
- **Where it runs.** Guessed: called once per side, with Punch's readers for work trips and Caesar's for personal trips. Where trips and lessons are stored in the live app is unknown; the Dec 23 note says a trip page comes "from the travel sheet".
- **It proposes only.** No flight or hotel options are looked up here; Punch or Caesar fills each step. Nothing is booked, sent or saved.
- **Spotting a trip in a reminder** is a short word list (trip, fly, flight, travel, visit and their forms). Guessed. The agent, not this piece, works out the place and dates.
- **Same trip** means the same place name (case and spacing ignored) and overlapping dates; when the reminder or the trip has no dates yet, the same place is enough. "SF" and "San Francisco" do not match: the reader must use one name per place.
- **"Week of"** covers seven days from the date given.
- **Checklist.** Work: flights, hotel, meetings set up (Taylor, Dec 24). Personal: flights and hotel only. Guessed; he gave one checklist and did not say it differs.
- **Dates from a reminder are always tentative**, even exact ones, until he sets them.
- **Lessons.** Only ones he confirmed. The newest lesson for a step replaces older ones for that step; three at most per plan (guessed). A lesson applies to any place unless marked for that place only; who marks it is not decided.
- **Debrief prompt.** Asked on the trip's last day only. "Around the flight home" needs the flight time, which this piece does not have. If the day passes unasked, it is not asked later. Guessed.
- **Lesson ids** are made from the trip id, kind and position. The live id format is unknown.

## projects.py
- **Hermes may already do this.** The design review asks Punch to check whether the Hermes app's own Projects feature can keep conversations grouped by project. If it can, use that and keep only the list order and counts from here.
- **Where it runs.** Guessed: called once per side, with Punch's readers for work projects and Caesar's for personal ones. The prototype only shows projects with Punch; personal projects are assumed to work the same way.
- **Who a project chat goes to.** Guessed: always that side's agent (Punch for work, Caesar for personal). Mo appears in the prototype's "who" line but has no chat in the app, so `who` is display text only.
- **States** are made up: waiting_on_you, active, not_started, closed. The prototype's status lines ("Starts Jan 7", "Design being tested for a day") are the agent's own free text and are passed through.
- **List order.** Guessed: waiting on Taylor first, then active, then not started, newest first in each. The prototype lists them in a fixed order.
- **"Open"** in "4 open · 1 waiting on you" counts everything not closed, including not started.
- **Closed projects** leave the list, keep their page and chats, and cannot take a new chat. Guessed; the prototype has no closed project.
- **What a new project chat knows:** name, status, next step and decisions. The prototype also says "files"; no file list exists yet, so none is passed.
- **Saving.** `new_chat` returns the chat for the caller to save; where project chats are stored in the live app is unknown. A chat's `project` field is assumed to be how the grouping is kept.
- **Chat contents** are never read here: a chat is an id, a title and a time.

## points_perks.py
- **Not in the live app.** Money has no storage yet; the build plan puts separate protected storage first. This file only shapes and sorts what Caesar's readers hand it. Where balances and credits will be kept is undecided.
- **Source of numbers.** What Taylor tells Caesar or a screenshot, each with a date. Guessed: a balance older than 90 days is marked as possibly out of date.
- **Amounts** are whole cents and points are whole numbers. A perk with no dollar value (a free night) has no amount.
- **"Ends soon"** means 30 days or fewer. Guessed.
- **Reminders** at 30, 7 and 1 days before a credit ends, one per step, and a step missed while the Mac was off is offered once when Caesar is back. Guessed; Taylor only said "before a credit expires". The caller must save the date each reminder was offered.
- **Points or cash** shows cents per point after fees, whether the balance covers it and how old the balance is. It ranks and never chooses. The points price of a flight or room must be looked up by Caesar when asked; nothing here looks anything up.
- **Card benefits.** The date Caesar last checked the card's own page is carried through and shown; the check itself is not here.

## work_rhythm.py
- **Where it runs.** Guessed: Punch's side, feeding the "Work rhythm" card under Act > Daily in Work scope. Whether Punch can report each of the four today is unknown: Briefing read state, messages Taylor sent, which meetings have a recap, and open moves on deals and clients.
- **The four rows and their wording** are copied from the prototype.
- **Reach out** is done after one message sent today. Drafts do not count. How "sent" is detected is Punch's job and not known.
- **Recaps** count only meetings marked as held today; a cancelled or not-yet-held meeting does not count. Who marks a meeting as held is not decided.
- **Moves** counts "your move" items not cleared, the same count the prototype shows on Home.
- **Rows left out.** No Briefing published or no meeting held today: the row is left out rather than shown as missed. Guessed.
- **Source not readable.** The row says "Not known right now" and counts as neither done nor missed. Guessed, from the review's "no record does not mean nothing happened".
- **No streaks or history.** Not asked for.

## capture_route.py
- **Where it runs.** Guessed: on the phone or in the display layer behind quick add and the All-scope chat box, before either agent is called. It takes no reader and no sender, so no agent classifies anything. The Dec 18 app has `CaptureRouting.kt`; whether the live rule sits on the phone or the server is unknown, and this may duplicate it. Punch to say which one stays.
- **Word lists** are the prototype's, minus its made-up company names, plus client, loan, diligence and term sheet. "Portfolio" was moved from personal to work, because the personal page was renamed "Investment check". The lists are short and will misjudge real notes; the direction of error chosen is "ask him to pick".
- **Known names.** Guessed: the phone can pass company names it already holds for Work and family names it holds for Personal, so "Anything on Kestrel" routes without a keyword. Each list comes from its own side and is given to nobody here. If the phone does not hold such lists, leave them empty.
- **Order of rules.** His tap or the chat he is already in, then a quick add kind that belongs to one agent, then a name said first, then the words, then the scope switch. Guessed from the prototype, which lets words beat the scope in quick add.
- **Words from both sides need a pick in every scope**, even Work or Personal. The prototype falls back to the scope here; this is stricter so that a mixed note is never sent by default.
- **Saying a name first** ("Punch, ...", "Caesar ...", also "Cesar") decides it, as in the prototype. A sentence that merely starts with the word "punch" would be read as the name.
- **"Looks like work" note.** When he names or picks Caesar for text with work words (or Punch for personal words), the part carries a `check` for the screen to show. It does not block: his choice stands. Taylor to say whether Caesar should be blocked outright for work-looking text. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Splitting.** Only the prototype's case: exactly two halves joined by "and", each clearly on a different side. Anything else stays one item.
- **Quick add kinds** are the six Taylor chose on Dec 24: task or reminder, note and ask go either way; post-meeting is Punch's; meal and workout are Caesar's (see "Taylor's four answers" below).
- **Nothing is sent here.** `for_agent` returns the texts one agent may be given. The caller sends them after he confirms, and how a send is confirmed or retried is `offline_states.py`'s subject, not this one.

## prospects_auto.py
- **Where it runs.** Guessed: Punch's side, after the funding list is refreshed (the Briefing run already records rounds). It needs somewhere to save three small lists: prospects, companies Taylor removed, and existing clients. The Dec 18 app has `ProfessionalProspectsContent`; how Prospects are stored today is unknown.
- **"Mainly West Coast"** is read as California, Oregon and Washington, by two-letter state. Taylor never listed the states. A company elsewhere is never added automatically but he can add it by hand. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Stage** comes from the reader as text and is matched by name only (pre-seed, seed, Series A to D). "Series A extension", "venture round" or a missing stage counts as unknown and is not added. Series E and later, growth and IPO are too late.
- **Unknown stage or place is not guessed.** The company stays in All fundings with the reason, so it can be added by hand.
- **Newest round decides.** A company with several rounds gets one record, from its newest round; if that round is past Series D it is not added.
- **Removed stays removed.** Guessed: a company Taylor removed is not added again automatically, even after a new round. He can add it back himself.
- **Existing clients are skipped.** Guessed: a portfolio company with a new round is client news, not a prospect. A company in the pipeline is not skipped, because the prototype shows "In Prospects" and "In your pipeline" together.
- **New investor funds** appear in All fundings but can never be a prospect.
- **Who added it** is `punch` or `you`, with the day. "Punch added 2 companies" counts only what Punch added today.
- **Field names** (`company_id`, `stage`, `state`, `announced`, `round`, `source`) are made up; the live funding records may differ.

## investment_plan.py
- **Where it runs.** Guessed: Caesar's side, behind the "Investment check" page under Money. The build plan puts Money last, after separate protected storage exists; nothing here should be mounted before that. No such page exists in the Dec 18 app.
- **The six questions and their choices** are copied from the prototype, which calls them drafts. Taylor has not confirmed the wording.
- **"His own plan exists"** is read as: all six questions answered, Caesar has offered two or three mixes, and Taylor has chosen one. Answering the questions alone is not a plan. The prototype shows a comparison against a made-up sample target as soon as the questions are answered; the design review rejected that, so this shows none until he has chosen.
- **Holdings are not read before the plan exists**, so nothing can be compared by accident.
- **Mixes** come from Caesar's reader: whole percents that add to 100, each with a line saying what it gives up. How Caesar builds them is not decided here, and one or four mixes are refused.
- **Changing answers after choosing** leaves the chosen mix in place until he chooses again. Guessed.
- **Company stock** is dropped and the rest is scaled to 100 before comparing. Guessed from "Your company stock is left out"; the reader may already leave it out.
- **Kinds of holding** (`us_large`, `us_small`, `bonds` and so on) are whatever the reader sends; the names in the tests are made up. 401(k) menu limits are not handled.
- **Five points** over or under plan marks a row, from the prototype.
- **Opinions** are a separate list, each marked as an opinion with source and date; one without a source or date is hidden and counted. They offer only "Review later" and "Ask Caesar". A view about one kind of holding shows beside his plan's number and only once the plan exists.
- **Nothing is traded.** There is no action here that buys, sells or moves money, and no account connection.

## offline_states.py
- **Where it runs.** Guessed: on the phone, since the phone is the only thing still up when the Mac is away. This Python is the rule to copy into Kotlin, not something to mount. Whether 2.4.40 keeps any capture on the phone while offline is unknown; the Dec 18 quick add holds a replay guard on the server only.
- **The queue record** is made up: key, agent, created time, attempts, last attempt time, receipt, whether it reaches outside Treehouse, and an optional due time. It holds no contents.
- **Keys.** Guessed: each capture gets a random key when it is made, and the server answers the same key with the same result, as the Dec 18 quick add does. Delivery after reconnecting relies on that. Chat messages and notes may not have such a guard yet; without one, "deliver once" cannot be promised.
- **Receipts.** `done`, `failed` and `conflict` are guessed names for what the server would answer when asked about a key. Only `done` makes a row Done, and Done is final.
- **Sent with no receipt for 24 hours** becomes Needs attention. The 24 hours is a guess.
- **Outside actions** (anything that sends to another person, books or buys) are refused while offline instead of being saved for later. One found waiting anyway is never delivered; it asks Taylor to do it again. One already attempted may only have its receipt checked. Which actions count as "outside" is for the caller to mark; nothing in the app sends for him today.
- **A reminder whose time passed while offline** is not delivered quietly; it asks him. Guessed.
- **Marked old.** A screen is marked old when offline, or when online and not refreshed for 15 minutes. The 15 minutes is a guess.
- **Times** are text like `2026-01-05T11:30` in phone local time, shown as "12:06 PM", with the date when it is another day.
- **Per agent.** The reconnect list is made once per agent, so Punch's keys and Caesar's keys are never handed to the other.

## tools/firm_list_import.py
- **Gate, Taylor decides.** The firm-wide list is internal company data. The tool refuses to run unless the caller passes his confirmation that work allows it to leave the internal platform. That confirmation has not been given as of Dec 24. Tests use made-up names only.
- **The file.** Guessed: comma separated text with a heading line and three columns (company, investor, relationship manager), several investors in one cell separated by ";". The real export's format is unknown. The tool takes the text, not a path; Punch reads the file.
- **Names only.** Any other column refuses the whole file. A cell with an email, link, money sign or long number is skipped and reported by line number and reason, never by content.
- **Investor ids** are made from the investor's name (lower case, dashes). The vault's real ids are unknown; Punch must map them before `intro_paths.py` can match on them.
- **Two relationship managers for one company** is reported as a conflict and neither is kept. Since the break-it review (Dec 24) the company's lines are also left out of the rows handed on, because a row with no manager means "Taylor's own" downstream; see `HARDENING.md`. Guessed; a company may really have two.
- **"One time"** is read as: no connection, and the same file is not imported twice (by fingerprint). A newer export can be imported. Where fingerprints are kept is not decided.
- **No office column.** The plan lists names only, so colleagues' offices still come from Taylor's notes.

## tools/headline_check.py
- **It does not fetch.** It is given one reader per outlet and decides from what the reader returns. How the three front pages are actually read (the newsletters Punch already receives, an RSS feed, something else) is not decided here and would be a new connection for Taylor to approve.
- **Who runs it.** Guessed: a scheduled routine, not an owner route, so it takes no `authorize` callback. Which agent's schedule it sits on is not decided. It touches public news only.
- **Check times** 7 AM and 1 PM are from the prototype's Routines list. A missed check runs once when next asked, not twice.
- **What a reader returns** is made up: title, link, time, place on the front page (`rank`, 1 leads) and kind (news, opinion, analysis, live). The live feeds may not give a rank or a kind; without them the high bar cannot be applied as written.
- **The high bar**, all guessed from "very high bar" and "second-source confirmation": leads one outlet; a second outlet has it in its top 5; under 12 hours old; news only; no forecast, rumor, question or explainer wording. The word list for that last test is short and will need tuning on real headlines.
- **Same story** is judged by shared words (at least 3, and half of the shorter headline). Two outlets wording one event very differently will be missed, so some real headlines will not show. That is the chosen direction of error.
- **Runs out at the next check.** Guessed; this is what keeps it to one headline at a time. The test fixture in `home_select` used 8 PM.
- **Side** defaults to personal because the prototype hides the strip in Work. Taylor may want it in both.
- **Links** are only passed on if they point to the outlet's own site.
- **Not repeating** relies on the caller saving each headline shown (`id` and `title`). The live app has nowhere to save this yet.
- **`tools/__init__.py`** is an empty file so `python3 -m unittest` finds the tests in `tools/`.

## Android
What the Dec 18 branches show is in `android/README.md`. These are the guesses made on top of it. Punch to confirm or correct each one.
- **The branches are not the live app.** The newest is from Dec 18 (default version 2.4.35); the phone runs 2.4.36 to 2.4.40. Names may have moved since. Guessed: `card/dynamic-home-polish2-20261218` is the closest to what shipped.
- **Package and place.** New Kotlin under `android/` is written for package `com.m57.hermescontrol.ui.shell`, so Punch can copy a file into `app/src/main/java/com/m57/hermescontrol/ui/shell/` and its test into the matching `src/test` folder.
- **Rules first, screens second.** Guessed: each new screen is a pure `<Thing>Rules.kt` (or `<Thing>Contract.kt`) with a JUnit test, plus a thin `<Thing>Content` composable. Only the rules can be logic-checked here, by matching them to the Python tests; the composables cannot be checked at all without a build.
- **Not compiled.** Downloads were switched off for the run that wrote this, so no build was tried then; two later attempts did not get as far as the Kotlin (see "Blocked" in `BUILD_QUEUE.md`). No Kotlin here has been through `./gradlew`. Every Kotlin file should be treated as a draft until Punch builds it.
- **Server routes do not exist yet.** The Python in this repository is unmounted, so any path written in a Kotlin file (for example a pipeline or calendar-week route under `api/plugins/punch-briefing/owner/`) is a placeholder name for Punch to set.
- **JSON names.** Guessed: new routes will send snake_case, which the app's shared `Json` reads without extra marks. If Punch sends camelCase, each such field needs `@JsonNames`, as the calendar did.
- **Work or personal.** Guessed: work screens (pipeline, portfolio, deal, meeting, funded company, colleague) read through `scopedPunchService` only, and become `TreehouseModule` entries owned by `AgentRoute.PUNCH`. Personal screens need a Caesar-scoped service; the only one on these branches is for personal tasks, so a personal calendar or personal trip reader has nothing to copy yet.
- **Calendar week across both sides.** The existing calendar reader goes through Punch's service. How the phone gets Caesar's live personal calendar without passing it through Punch is not shown on these branches.
- **All / Work / Personal.** `V83ShellMode` is the switch to filter by. Guessed: it is still called that in 2.4.40.
- **Five tabs.** The branches show Home, Work, Personal, Chat and Agents in one enum and a v83 bottom bar in another. Which set is live is not clear; new screens are written to open from a `TreehouseModule`, not from a tab.
- **Projects.** Guessed: the prototype's Projects page should sit on Hermes's existing Projects feature if Punch confirms it can group chats by project; `projects.py` and any Kotlin for it are a fallback.
- **Chat box with attachments.** Guessed: the prototype's "+" (photo, file, call recording) maps onto the existing `AttachmentTray` and `ChatComposer`, and a call recording hands off to the existing meeting capture, so little new code is needed.
- **Colors and components.** New screens use `CommandCard` and `ExpressiveButton`. They do **not** use `LocalTreehouseIdentityColors`, though this line first said so (corrected in the second pass, Dec 24), so Punch and Caesar colors are still to be applied. The prototype's dark green look is not reproduced in the drafts. This line first said that look "is not in these branches' theme"; that was wrong (corrected with the design tokens, Dec 24): the reference branch's default theme is a dark green one, with the greens the prototype had before the lighter ones. See "Design tokens" below.

## attachments.py
- **Chat attachments are not enabled in the live app** (BUG-11 in the technical appendix: gated on owner, agent and session binding in the shared gateway). This piece only decides where a file may go; it does not make uploads possible and changes nothing in the gateway.
- **Where it runs.** Guessed: in the display layer behind the chat box "+", before the Android `AttachmentTray` starts any upload. It is given a kind, a file name and a size, never the file.
- **Session check.** Guessed: the caller can say which open chat belongs to which agent (`{'id', 'agent', 'side'}`). How the gateway binds a session to an agent today is unknown.
- **Accepted endings.** Recap endings and size limits are copied from `release/meeting_capture.py` as of Dec 18 (recordings up to 512 MB, notes up to 2 MB). Photo and file endings are guessed. Typed notes go through the existing Post-meeting screen, not through "+".
- **Largest plain attachment: 25 MB.** Guessed; no limit has been set.
- **A recording added as "File" in Work** gets the same recap offer as "Call recording". Guessed. A text document added as "File" does not, because nothing here can tell notes from any other document.
- **Caesar.** No call recording choice and no recap; an audio or video file in Personal is a plain attachment. From the prototype.
- **The recap is handed to `post_meeting`** by name only. Which live route that is (`/owner/post-meeting/capture` on Dec 18) is for Punch to confirm.
- **Not covered:** Android Share into Treehouse, several files at once, cancelling, how long attachments are kept.

## outreach_followup.py
- **Where it runs.** Guessed: Punch's side, behind the outreach rows under Act. Where drafts and sent marks are stored in the live app is unknown; each function hands back one change for the caller to save.
- **Overlap with `resurface.py`.** That piece decides what returns to Home; this one is the Act list. Both use seven days. `resurface` counts by the minute and this counts by the day, so on the seventh day they can disagree for a few hours. The consistency review should settle one.
- **A message a week without a reply stays at the top** until he answers it (got a reply, sent a nudge, or let it go). On Home it returns once (`resurface`); in Act it stays. Guessed.
- **One live message per person.** From the prototype, where a new sent message replaces the earlier one to the same person. Two different open threads with one person would show as one. Guessed to be acceptable.
- **A sent nudge closes the message it follows** and starts a new week. Guessed.
- **"Sent today"** counts messages sent today, including ones already answered; drafts do not count, and neither does a message he let go or replaced the same day. `work_rhythm.py` expects the same number from Punch's reader.
- **Channels:** text, email, LinkedIn (round one feedback). He sends every message himself. Emailing a draft to his own work address (approved Dec 24) is Punch's action and is not in this file.
- **Wording** of each row is copied from the prototype, with "1 day" where the prototype would say "1 days". "Punch drafted a email message" is the prototype's wording, kept as is; the grammar wants fixing on the screen.
- **The nudge's words** come from Punch. `propose_nudge` hands back an empty draft with no id; the caller gives it one.
- **No snooze** on outreach. Not asked for.

## colleagues.py
- **Where it runs.** Guessed: Punch's side, behind the colleague page, the "Colleagues' companies" list and the manager line on a portfolio company. Where colleague records and Taylor's notes about them are kept in the vault is unknown.
- **Colleagues are matched by name**, not by an id, because the firm list has names only and `intro_paths.py` and `portfolio_news.py` already use the manager's name. Two colleagues with the same name would be one page. The page id is made from the name the same way `tools/firm_list_import.py` makes investor ids.
- **Two portfolio shapes exist.** `portfolio_news.py` reads one line per company with an `id`; the firm list and `intro_paths.py` have one line per company and investor with no id. This piece takes either and uses the company name. The consistency review should pick one.
- **Offices** come only from Taylor's own colleague records; the firm list has no office column. A manager known only from the list shows no office.
- **Firm list gate.** Colleagues' companies depend on the firm-wide list. The design review records Taylor's decision that it may leave the internal platform; `firm_list_import.py` still asks for that confirmation each time. Until a file is imported, pages show only what Taylor told Punch.
- **"Investors they know"** takes only entries with a source and a date. Who writes them: Punch, after Taylor says so ("Dana knows the Tidewater partners"). How that sentence becomes a record is not in this file.
- **Notes** are passed through newest first. They are work notes held by Punch; nothing here checks what they say.
- **Two managers for one company** is refused outright here; the import tool already drops such pairs. A company may really have two.
- **"Draft a note" and "Tell Punch something"** on the page are not in this file.

## status_pages.py
- **Where it runs.** Guessed: in the display layer behind the person icon, fed by whatever the dashboard already knows about its own connections, jobs and plans. Whether one place on the Mac can report all three today is unknown. The Dec 22 notes say screens for routines and usage may already exist in the app from the original fork; if they do, use those and keep only the wording rules from here.
- **Not split by Work and Personal.** The prototype shows one list for each page. The pages carry names, times and states only, never contents, so nothing work-side reaches Caesar through them. If a connection's name is itself private, it needs a side; none do in the prototype.
- **Connections.** Four kinds (signed in, signed in through a web page, a scheduled copy, a file he downloads) and four states, all made up from the prototype. The live app's names are unknown. "Reconnect" is offered only for the two signed-in kinds and is his own step; what it opens is not decided.
- **"Weekly copy"** in the prototype is shown here as "Copy", because how often the work calendar is copied is still Taylor's decision. Whether a copy is too old is `calendar_week.py`'s call, not this page's.
- **"Signed out"** is used for any web sign-in that stopped working. It may have stopped for another reason. Guessed.
- **Routines.** A routine counts as missed when it has not run since it was last due and 30 minutes have passed. Guessed. The reader must supply the latest due time; this piece does not read schedules, and the schedule text is shown as given.
- **Ran, delivered, nothing new.** Taken from the Dec 22 Hermes trial notes. Whether the Mac's jobs record delivery apart from running is unknown; when they do not, the row says "delivery not known".
- **No run history strip.** Taylor asked on Dec 22 for a per-day history for each routine. Not built here: the Dec 22 handoff says only about 12.5 hours of run rows are kept. Queue it once that is settled.
- **Usage.** Which numbers each agent can read is still to be verified with Punch (design review). A number Taylor reports is shown with its date and never used for the headline line. 80 percent and over is pointed out. Guessed.
- **Times** are text like `2026-12-24T13:30` in phone local time; the Dec 22 notes say no UTC on screen.

## Added in the design review (trip steps, pick up a project)
- **Trip steps are `to_do` or `done`.** Guessed: "done" covers "I booked it" for flights and hotel and "set up" for meetings. It is Taylor's word only; nothing checks a booking. A saved trip keeps `steps` as the plan gave them.
- **A step missing from a saved trip counts as still to do**, so an older record never looks booked by accident.
- **Pick up where I left off** opens the project's newest chat. The prototype opens the first chat in its list, which is its newest. With no chat yet it starts a fresh one; a closed project with no chats offers nothing.

## family_notes.py
- **Caesar only.** Every person record must say `side: 'personal'`; one that does not stops the whole page, including a page for somebody else.
- **Where people come from.** Guessed: Caesar keeps a small record per person from what Taylor tells him (name, relation, birthday, notes, gifts given, ideas). No contacts or calendar connection is assumed.
- **Birthday without a year** is written `--MM-DD` and shows no age. A Feb 29 birthday is kept on Feb 28 in other years; guessed.
- **"Coming up" window** is 45 days; guessed. The prototype shows a birthday 23 days away.
- **Order by** is 5 days before the birthday, from the prototype ("Jan 16" gift, "By Jan 11"), and never earlier than today.
- **Same gift** means the same letters and digits, so "Building bricks" given before hides an idea called "building BRICKS!". A differently worded idea for the same thing is not caught.
- **Three ideas at most**, newest first; guessed. The prototype shows two.
- **Prices** are whole cents and approximate ("About $35"); the phone writes the words. Where Caesar gets a price is not decided here, and no shop is looked up.
- **Picking an idea buys nothing.** It returns a task for Taylor to confirm ("Order ... for ..."). The caller saves the task and writes its id back on the idea, which is what marks it picked.
- **Keep in touch** lists only people with `keep_in_touch_days` set by Taylor; guessed, since the prototype shows one person there with no rule for how she got on the list. "Due" starts on the day the gap is reached.
- **Dates only.** Wording such as "Turns 8 on Sat, Jan 16" or "Last called Dec 6" is left to the phone.

### Android screens (written Dec 24, not compiled)
Files are listed in `android/README.md`. Punch to confirm or correct each guess.
- **Never compiled, Kotlin tests never run.** Maven Central was refused, so no Gradle build was possible. Expected values in the Kotlin tests were worked out by hand. Treat every file as a draft; the first compile will find mistakes.
- **Screens take replies as parameters.** Guessed: Punch would rather add the reader, Retrofit method and navigation key himself than have them invented here. No path names are written in any Kotlin file.
- **Reply shapes with no Python behind them yet.** The Pipeline list, Portfolio list and deal page shapes (`PipelineResponse`, `PortfolioResponse`, `DealPageResponse`) and their `schema` texts (`treehouse-pipeline-v1` and so on) are invented. `deal_stage.py` only supplies stage names and moves. The meeting, "Best way in", colleague, calendar, trip and projects shapes follow the Python functions' return values and carry no `schema` field, because the Python does not return one.
- **Display text comes from Punch.** A deal's `next_step` ("Finish reviewing the data room") and `since` ("Opened 3 days ago"), and a portfolio company's `headline`, are shown as sent. The phone does not write them.
- **A colleague's company is `move: "team"`** with `manager`, `manager_id` and `manager_office`. Guessed from the prototype; `portfolio_news.py` uses only a manager name. `colleagues.py` (written the same hour) has `relationship_manager()` for this; the Portfolio list here has not been matched to it.
- **Dates on the meeting page and "Best way in" show as sent** (`2026-12-23`). The prototype shows friendlier dates ("Yesterday", "Nov 18"); guessed that Punch will choose the wording.
- **Deal page asks before moving a stage or passing.** The prototype moves at once and offers Undo. Guessed that a confirm step fits "proposals always need Taylor's confirmation" better. Marking stalled does not ask, since it is easily reversed.
- **Funded company page.** Only the "Best way in" card is new. Guessed: the rest of the page stays on the existing `ProfessionalProspectsContent`.
- **Calendar week titles.** The Python reply holds ids and times only. Guessed: the phone asks each side for its own titles and passes two maps; an event with no title shows "Work event" or "Personal event". How the phone reaches Caesar's calendar is still not known (see above).
- **Calendar week needs both `work_copy` and `personal: "live"` in All**, and refuses a reply whose `open_hidden` does not match what the phone works out for itself.
- **Trip plan leaves out flight and hotel options.** The prototype lists made-up prices and links to an airline and a hotel site. Left out: prices need a real source and a checked time, and outside links are a decision for Taylor. "People to see" and the debrief prompt are also not built. A "Keep this plan" button was added, since a proposal needs a way to confirm it; the wording is a guess. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Projects type names.** `TreehouseProjectRow` and `TreehouseProjectsResponse` are named that way because the Dec 18 branch already has a `ProjectRow` and a `ProjectsListResponse` elsewhere in the app.
- **Chat attachments.** The size limit reuses the existing `MAX_CHAT_ATTACHMENT_BYTES` (10 MB on the Dec 18 branch). A photo must be an image type; a file or call recording is not type-checked. A file of unknown size is refused. Guessed: inside a project chat, an attachment goes to that project's agent whatever the switch says. `attachments.py` was written in the same hour by another run and decides the same things on the server; the two were not built from each other and differ in one place Punch should settle: its chat limit is 25 MB, the phone's existing limit is 10 MB.
- **Marks instead of icons.** Stage and checklist rows use plain text marks. Punch to swap in the app's icons.
- **Names checked against one branch only.** New names were compared with `card/dynamic-home-polish2-20261218`. A clash with 2.4.36 to 2.4.40 is possible.

## Added in the boundary review
- **A record's side is its `side` field.** Guessed that Punch's and Caesar's saved records carry `side: 'work'` or `'personal'`, as the prototype's do. A record with no `side` is taken as belonging to the module it was handed to; the firm list rows have none.
- **A wrong-side record is refused, not skipped.** Guessed that one personal record in a work reader means the reader is wired wrongly, so the whole call fails with `ValueError` instead of quietly leaving the record out.
- **Sub-records are checked too** (a colleague's notes, a meeting's topics, a person's gift ideas), in case they are saved separately from their parent and carry their own `side`.

## trip_people.py
- **Punch only.** Work trips only; a personal trip or a personal record from any reader stops the whole reply. Guessed: Punch calls it from the work trip page.
- **Where people come from.** Guessed: Punch keeps a work contact record per person with `id`, `name`, `city`, `company_id`, `role`, `last_contact` and `source`. Whether the live app has a city on each contact is unknown; a contact with no city is left out and counted, never placed by guess.
- **A prospect is a person at a company in Prospects.** Prospects are companies (`prospects_auto.py`); the trip page lists people. A prospect company with no person on record is not listed. Guessed.
- **"Not seen in months" is 90 days**, measured on the trip's first day when it has one, else today. Guessed from the prototype, where a contact last seen Oct 2 is listed for a Jan 12 trip. A contact with no last-contact date is left out and counted.
- **Same city** means the same name, case and spacing ignored. "SF" and "San Francisco" do not match, as in `trip_plan.py`.
- **A colleague's office** is matched by dropping the word "office" ("Seattle office" is Seattle). A manager who is only a name on the firm list has no office and is not listed.
- **Five people at most**, plus a count of the rest; colleagues are not cut. Guessed; the prototype shows three.
- **Order.** Prospects first (never contacted, then longest quiet), then quiet contacts, longest quiet first. The prototype's order is not explained.
- **Already written to.** Someone with a sent message or a waiting draft in `outreach_followup.py` records is listed with that state and no second "Draft". The wording ("You wrote today", "Hasn't replied to you") is left to the phone.
- **Colleague heads-up is Taylor's own step** (`needs_taylor`), not a draft from Punch. Guessed from the prototype's unticked "Let him know you're coming?".
- **Open times are not in this piece.** The prototype shows them beside "People to see"; they come from `calendar_week.py`.
- **What crosses to Caesar.** `for_caesar()` gives the city and the dates only, and nothing for a finished or cancelled trip. How it reaches Caesar (who calls it, and whether Taylor is asked first) is not decided; Taylor to confirm that a work trip's city and dates may show on the personal side at all. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**

## daily_habits.py
- **Caesar only.** The reader's reply must say `side: 'personal'`; one that does not, or one record marked otherwise, stops the page.
- **Habit ids** reuse the four in treehouse-dashboard's `habits_shadow.py` as of Dec 18 (`meditate`, `voice_journal`, `spanish`, `reading`). `morning_walk` is new and its id is a guess. Whether 2.4.39 to 2.4.40 renamed any of them is not known.
- **Workouts are not a sixth habit.** The Dec 18 shadow ledger holds workouts as a habit with check-ins; the prototype and the Health plan count them per week, apart. Here they are their own records with a kind. Punch and Caesar to settle which store is real.
- **The weekly target is not decided here.** The prototype says 3 a week; the Dec 18 shadow ledger says 4. The reader supplies Taylor's number, and with none the count stands alone. **Taylor to say which.**
- **The week starts on Monday**, as in `habits_shadow.py`.
- **No streaks, skip days or weekly percent.** The Dec 18 ledger has them; the Dec 23 Health plan leaves "more streaks" out of v1 and says habits are never overdue. Left out; the old ledger is not touched.
- **Today only.** A tap ticks or unticks today. Ticking a past day is not offered; guessed from "no backlog".
- **Only his own tick can be unticked.** A check-in whose source is not `manual_tap` or `manual_chat` (or has no source) is left alone by a tap. Guessed; if a source turns out to be wrong he would need another way to correct it.
- **Sources are passed through as text.** The Dec 18 names (`health_connect`, `journal_saved`, `camila_completed_session`, `whoop`) are not checked, because none of those connections is confirmed and this piece assumes none.
- **Workout kinds** are the prototype's four (F45, Yoga, Walk or bike, Other). A workout from a band would need a kind; guessed that it arrives as Other until that is designed.
- **A workout note is returned to be saved, never read back.** The page shows id, day and kind only. Journal words are never read at all.
- **"Morning walk in sunlight" has no time-of-day rule.** A tick at any hour counts; nothing checks the hour or the weather.
- **Home line wording** ("Habits 2/5 · Workouts 1/3 this week") is from the Health plan and the prototype. When a part could not be read it is left off the line.
- **Logging F45 books nothing.** It records his word that he did it; the class nudge and "View class" are not part of this piece.

## investor_page.py
- **Funding rows name their investors.** Guessed: each round carries `investors: [{'id', 'name', 'role'}]`, the shape `intro_paths.py` already takes for a company. `prospects_auto.py` reads the same funding rows without it. If Punch's funding records do not hold investors, "Recent deals" stays empty.
- **Investor ids are the firm-list key** (`tidewater-ventures`), so the firm list rows, contacts, colleagues and fundings all point at one investor. If Punch's records use other ids, his readers translate.
- **"Recent" is 180 days, at most five.** The prototype says "Three hardware deals since October" and shows a short list. Older rounds are counted in `older_deals`.
- **"Who you know there" needs a contact on record.** Someone at the firm he has never contacted is counted in `not_contacted`, not listed. The prototype lists only people with a last contact.
- **A contact's `source` is how he was last in touch** ("Email", "Text"), required for anyone listed. `title` and `id` are optional; with no id the firm-list key of the name is used.
- **The investor's `about` and `note` lines come from Punch** and are shown as given. Nothing here counts deals to write "Three hardware deals since October".
- **A new fund (`kind: 'fund'`) is not a deal** and is left off this page. A round dated after today is left off and not counted.
- **"Ask Punch for a way in" is only a flag** (`way_in`, `needs_taylor: True`). The phone opens the chat; nothing is asked from here.

## suggestions.py
- **Where it runs.** Guessed: called once per side, with Punch's reader for work and Caesar's for personal. The agents write suggestions in their existing scheduled runs; where they are stored in the live app is unknown.
- **Whether Punch's follow-ups use it.** The prototype's Suggested tab shows "follow-ups to review" for work and "Ideas from Caesar" for personal, and says only Caesar stops at three. The build plan says one format and about three a day, so the limit is applied to each side. Taylor to confirm that Punch's follow-ups should be held to three as well. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **Three is a ceiling per side per day.** A lower number can be passed; a higher one is refused. What he saw today counts whatever he answered. Guessed.
- **Order.** Newest first by the day the agent made it; the agents' own ranking is not used, because none is known.
- **Incomplete suggestions** (no what, why, source, date or action) are held back and listed for the agent, not shown with gaps. Guessed: Mo or the agent reads that list.
- **One action, five kinds**: open, draft, add a task, set a reminder, ask the agent. Guessed from the prototype's buttons. Any other kind is refused, so a suggestion can never carry "send", "book", "buy" or "trade". "Do it" only hands the action back to be opened.
- **Review later** moves it to Act and it stays there, oldest first, until he acts or skips, as the prototype's "In Act" tag shows. It does not return on a date.
- **Shown but never answered** on an earlier day is offered again like a new one and counts toward that day's three. Guessed.
- **Expiry** is optional (`expires_on`); an expired one is dropped without a note. No age limit is guessed for the rest.
- **Home.** `resurface.py` brings back a personal suggestion in the evening when read but not acted on; this piece does not change that, and work suggestions have no such rule yet.

## Taylor's four answers (applied Dec 24)
The answers are taken as recorded under "Decisions to honor" in `BUILD_QUEUE.md`. What he decided is not a guess; these are the guesses made while applying them.
- **30 minutes before a personal event.** The gap applies to personal events only, tentative ones excepted (they block nothing). It is not added after an event, and not before a work event. An all-day personal event already blocks the day. An event that began the day before carries no gap into the morning.
- **The gap can hide a short opening.** A 90-minute opening that ends at a personal event becomes 60 minutes and is no longer offered. Guessed that this is what he wants.
- **Sunday in the prototype** now reads "until 4:30 PM" (dinner at 5:00 PM); the prototype's own text says 5:00 PM. The prototype file was not changed; see `design/NOTES.md`.
- **Taylor's rate for points.** Guessed shape: `taylor_rate: {cents_per_1000, given_on}` on a balance, one rate per program, saved by Caesar only from Taylor's own words. Whole cents per 1,000 points so no fractions are stored (1500 is 1.5 cents a point). The value is rounded down. No other field is read as a rate, and no default rate exists.
- **The comparison of points with cash is unchanged.** It divides a real price by a real points cost for one booking; that is not a value put on a balance.
- **"In Portfolio" on a deal.** Guessed: Punch's deal record carries `in_portfolio: true` once Taylor has confirmed the move, which is what stops a second proposal. What the move does to the Trello card and the vault record is Punch's to design.
- **A closed deal that is stalled or passed** is not proposed. Guessed; a closed deal should not normally be either.
- **"Task or reminder" is one kind, `task`.** A reminder is a task with a time; the time is not read here. `remind` and `company_or_person` are refused as unknown kinds. Search is not built in this repository.
- **Order of the six** is the order he listed them.
- **Trip plan from a reminder** (`trip_plan.py`) does not use the kind, so it is unaffected: it reads the words of a saved item.

## pipeline_move.py
- **The deal is one of `client_items.py`'s items** (`kind: 'deal'`), read with the same `read_items`. For this module the reader must leave in the deals he passed on (`move: 'passed'`); if Punch's reader drops them, a company he passed on would be proposed again without his say.
- **"Already in the pipeline" means a deal whose move is `you`, `them` or `stalled`.** A closed deal (`done`) does not block a new one, because a client can have a second deal. A request, a quarterly call or an investor check-in is not a deal and blocks nothing.
- **Companies are matched by `company_id`, exactly.** Guessed that the funded-company page and Punch's deal records use the same id. If they do not, his reader translates; nothing here matches by name.
- **"Without his say" is `again=True`**, set only from Taylor's own tap on the question the page asks for a company he passed on. The prototype has no such question; its button only sets a flag. The wording in `BUTTONS` is a guess.
- **The new deal's title is "New deal"**, its move is `you`, and it starts at `intro_call` with `flag: 'active'`. The real title (the kind of loan) is Punch's or Taylor's to give. `opened_on` is the day he confirmed and `added_by` is `'you'`; both field names are guesses.
- **The record comes back with no id.** The caller gives it one when saving. What saving does on Trello or in the vault is Punch's to design; nothing here writes.
- **Confirm reads the items again.** A second tap after the save, or a pass made after the proposal, hands back nothing. This relies on the caller saving the deal before the next read.

## client_cadence.py
- **A quarterly call is due three calendar months after the last one.** This matches all three of the prototype's clients (Nov 18 to Feb 18, Sep 2 to Dec 2, Dec 10 to Mar 10). Where the month has no such day, the month's last day is used.
- **An investor check-in is due six months after the last one. Guessed.** The prototype gives only two cases: Jun 3 is "Due now" on Dec 24, and Sep 12 is not due. Anything from four to six months fits. For Taylor to confirm. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **"Due" starts 14 days before the date and "due soon" 30 days before. Guessed.** Only late and due come up as items; due soon is shown on the client page and counted, with no item. The day itself is due, not late.
- **A client with no investor check-in on record gets none raised.** The prototype says "No investor contact on record." and offers no action. Guessed that Punch should not invent a first check-in; for Taylor to confirm. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **A new client's first quarterly call counts from `client_since`.** With neither date, the status is `no_record` and nothing is raised.
- **Field names are guesses:** `client_since`, `last_call`, `last_investor_check_in` on a client record, all dates. Where these are kept (the vault's portfolio records, most likely) and what updates them is Punch's to say. If a recap does not update `last_call`, a finished call stays "late" on the page, though it is not raised twice.
- **A raised item carries `key` (`<company_id>:<kind>:<due date>`), `due` and `raised_on`.** `client_items.py` ignores the extra fields. The key is what stops a second item after the first is done; a reader that drops it brings the item back the next day until the date on record moves.
- **Any open item of the same kind blocks a new one**, including one added by hand with no key, and one that is waiting on them or stalled.
- **The new item has no id and no action.** The caller gives it an id on saving. Whether an item should also get an action ("Call Omar") is Punch's to decide; `client_items.py` shows an item with none.
- **Nothing reaches the client or the investor.** An item is Taylor's own to-do. "3 weeks late" is `weeks_late`, rounded down.
- **A date on record that is after today is refused**, as a mistake in the record, not treated as a call that happened.

## whoop_csv.py
- **The headings were written without sight of a real file.** They are what Whoop's data export (`physiological_cycles.csv`) is believed to use: "Cycle start time", "Wake onset", "Recovery score %", "Day Strain", "Heart rate variability (ms)", "Resting heart rate (bpm)", "Asleep duration (min)", "Sleep performance %", "Sleep need (min)", "Sleep debt (min)". Check them against the first file Taylor downloads. A file without "Cycle start time", or with none of the four readings, is refused whole; a reading whose column is missing is "not known" for every day and listed in `columns_missing`.
- **Nothing in the Dec 18 dashboard reads this file.** `habits_shadow.py` only names `whoop` as a source of a habit check-in. So all of this piece is new. The Whoop sign-in service on the Mac (`com.caesar.whoop-callback`) is not used: this piece makes no connection.
- **A day is the morning he woke.** A Whoop cycle runs from one sleep to the next, so the row's day is the date of "Wake onset". With no wake time on the row, it is the date the cycle started. Guessed.
- **Times are taken as written.** The export's times are believed to be his local time, with the zone in its own column. Nothing is converted, and the zone column is not read. If the export turns out to be in UTC, a late-evening wake would land on the wrong day; for Punch or Caesar to check on a real file.
- **"Sleep" is minutes asleep** ("Asleep duration (min)"), with the export's sleep percentage, sleep need and sleep debt beside it when the file has them. "Strain" is kept as `load`, out of 21 (`load_of`), so the Health page's names fit another band.
- **Ranges are guesses**, chosen wide: recovery and sleep percent 0 to 100, load 0 to 21, heart-rate variability 1 to 500 ms, resting heart rate 20 to 250, minutes 0 to 1,440. A reading outside its range drops the whole row with a report; it is never pulled back in.
- **One bad cell drops the whole row.** Guessed that a row he cannot trust in one place is better left out than half shown.
- **Two different rows for one day are both left out** and reported; the same row twice is one row and no report (`repeats`).
- **A report holds the line, the reason and the column heading only**, never the cell, so a log of bad rows has no health reading in it.
- **A later file replaces a day's row.** Whoop's export is believed to hold his whole history each time, so the same day comes again in every file. Nothing here remembers an earlier file; the caller keeps one row per day, the newest file's. Guessed.
- **Keeping the rows is new health storage** and waits on Taylor's approval (Dec 23 Health plan). Nothing is saved here.
- **His plan ends in March and he may change bands.** Another band needs its own small reader that hands back the same row; nothing else should have to change.

## health_day.py
- **Nothing in the Dec 18 dashboard shows sleep, recovery or load**, so all of this piece is new. It reads the rows `whoop_csv.py` hands back, unchanged (`test_health_day.py` hands them over). Where those rows are kept, and so what `read_days` reads from, is not decided and waits on Taylor's approval of health storage.
- **Caesar only.** The reader's reply must say `side: 'personal'`; a row marked otherwise stops the page.
- **The three readings are the prototype's rings**: Sleep, Recovery, Recent load. "Heart rate variability" and "Resting heart rate" are the prototype's "Compared with your usual" card. Its third line, "Steps so far", is left out: the file has no steps.
- **Sleep, as a percent.** The device's own sleep score when the row has one (measured). Otherwise minutes asleep against the row's sleep need, or against Taylor's own goal when the row has none (estimated, never above 100). With neither, no percent. Guessed. The prototype's sample (88% for 7h 05m) is not reproduced by either rule and is taken as a sample.
- **Recent load is yesterday's row.** Today's is still adding up when he looks in the morning. Guessed; the prototype does not say which day.
- **Low, Mid, High** are thirds of the device's scale (`load_of`): under 34%, under 67%, the rest. The prototype shows 46 as Mid and 82 as High; the edges are guessed. With no scale the number is shown as it is.
- **Recovery colors** are the prototype's chart: under 40 low, under 67 mid, 67 and up good.
- **His usual** is the plain average of the 28 days before the reading's day, never including that day. Fewer than 7 earlier days with a number: no usual, no tag. Both numbers guessed. Load is averaged only over days on the same scale, so a change of band starts a new usual.
- **Watch** is more than a tenth worse than usual: lower for sleep, recovery and heart rate variability, higher for resting heart rate. Guessed from the prototype's two examples (41 against 65, 66 against 58). Load has no tag: a hard day is not a bad one. Better than usual is Normal.
- **Sleep debt.** The device's own figure when the row has one. Otherwise only last night's shortfall against the sleep need, marked estimated; nothing is carried over from earlier nights. Guessed, and smaller than a real running debt would be.
- **Tonight's lights-out** is his wake-up time, less the sleep need, less 15 minutes to fall asleep. It moves earlier by half the sleep debt, in quarter hours, at most an hour, and only when the debt is an hour or more. All four numbers are guessed so the prototype's two examples come out (10:30 PM and 9:45 PM for a 6:30 wake-up).
- **His wake-up time is his to give.** The reader supplies it (`wake_time`). With none there is no suggestion; 6:30 is not assumed.
- **The first event tomorrow** is handed in by the caller from the personal calendar and only fills the reason line. It does not move lights-out or the wake-up time. Whether a work meeting's time may be passed is not decided; the work calendar is a weekly copy and this piece does not read it.
- **Update times.** A row from the file has a date (`as_of`) and no time, so the page says "As of Dec 24". A row with `updated_at`, which a connected band could write, says "Updated 7:02 AM". With neither it says nothing.
- **No row for today** shows "Not known right now" for Sleep and Recovery, even when yesterday's row exists. `latest_day` says how old the newest row is.
- **A bad row stops the page** (out of range, two rows for a day, a day after today). The file reader has already left such rows out, so this should only happen if rows are changed after it.
- **The week chart** is recovery for the seven days ending today; a day with no row is a gap, not zero.
- **Advisory only.** It suggests a time and tags a reading. It gives no medical advice, and the class nudge ("Take it easy today") is `class_suggestion.py`'s, not this piece's.

## class_suggestion.py
- **Caesar only.** The reader's reply must say `side: 'personal'`; one that does not, or one record marked otherwise, stops the card. It never sees the work calendar; the card and the class sheet both say so.
- **Nothing like it exists in the Dec 18 app.** `habits_shadow.py` and `release/personal_home.py` mention workouts only as a habit. Nothing there lists classes or suggests one.
- **Where class times come from is not known.** The prototype's Connections list says F45 is "Not set up yet", and the project notes say no connection is confirmed. This piece takes a reader and assumes nothing: each class must carry a source and the date it was read, or it is left out and counted. Class times read more than 7 days ago are not trusted (guessed, the same number as the work calendar copy).
- **"View class" only.** The prototype's sheet has a "Confirm this class" button that signs him up "in the prototype only", and on a low day a "See yoga times" button. The queue says view only and never book, so here the one action always opens the class, the label is always "View class", and signing up is his own step on the class's own page. The prototype's prep reminder after signing up ("Take the chicken out of the freezer") is not built, because nothing here knows he signed up.
- **A class's `link`** is passed through as text for the phone to open. Nothing here follows it. Whether a class has a page to open at all is not known.
- **"May fit"** means: today, in the city he is in, starting at least 30 minutes from now, with 30 minutes clear on the personal calendar before and after. The 30 minutes before matches Taylor's answer for "Looks open"; the 30 minutes after, and the 30 minutes from now, are guesses. A firm all-day personal event takes the whole day; a tentative event does not block, as in `calendar_week.py`.
- **Where he is.** The reader says which city Taylor is in today. How Caesar knows is not decided (a personal trip, or his word). It must not come from a work trip unless Taylor allows that crossing (`trip_people.for_caesar()`, still waiting on him). With no city, nothing is suggested. Cities are matched by name, ignoring capitals and spaces; "Newport" and "Newport Beach" do not match.
- **Rest days are days Taylor marked**, as a list of dates. Nothing works out a rest day for him from how many days in a row he trained. On a rest day nothing is suggested, not even a gentle class. Guessed; **Taylor to say** whether a walk or yoga should still be offered then, and whether rest days are fixed weekdays.
- **The weekly goal** is the same number as on the habits page (`workout_target`), and the week starts on Monday. At or over the goal, nothing is suggested. With no goal, a class may still be suggested and no number is shown.
- **A workout already logged today means no class today.** Guessed; the prototype does not show this case.
- **Unread workouts mean no suggestion.** Guessed as the careful reading of "respects the weekly goal".
- **Recovery is one word: low, mid or good**, the band `health_day.py` gives its Recovery reading (shown as "fair" for mid). Which numbers make a day low is decided there, not here. Guessed: Caesar's reader passes that band and its update time across. Only a reading updated today is used. A low day holds hard classes back and lets a gentle one through; with no gentle class it gives the line "Recovery is low. A walk or gentle yoga would suit you better than a hard class." The project notes say no decision from a band's score alone, so recovery never produces a suggestion by itself and Taylor can still open any class.
- **Hard or gentle** comes from the reader with each class. A class with no effort given is treated as hard.
- **The focus gap** ("No upper body logged in 9 days") needs a `focus` on both the class and his logged workouts. `daily_habits.py` workouts have no focus today, and F45 class content has no confirmed source, so this line will not appear until one exists. A gap is mentioned only at 7 days or more (guessed) and only when a workout with that focus is on record in the last 30 days.
- **Wording.** The card says "No upper body logged in 9 days" where the prototype says "you haven't done upper body in 9 days", because an unlogged workout is not a missed one. Each part of the reason is marked measured, logged or calendar.
- **"Not today" lasts the day.** The caller saves `declined_on`; where is Caesar's to decide.
- **One of Caesar's three.** The card has the fields `suggestions.py` checks. Guessed: Caesar's run saves it as a suggestion with `key` as its id and `expires_on` today, so it counts toward three a day. Nothing here saves it.

## news_feed.py
- **Saved already exists in the Dec 18 app and is not rebuilt.** `release/saved_items.py` is a private queue of saved items (channel, id, digest, a read mark on a saved item; 100 at most) with owner routes in `release/treehouse_channels.py` to list, save, mark read and remove. A `saved` or `not_saved` change from `toggle_saved()` is meant to be that queue's save or remove, not a second store. New here: the filters, New or Read on every story, and the headline rule.
- **Written without sight of the app's News.** The handoff says 2.4.41 ships News before any of this. If that News already has filters and Read, Punch keeps it and takes only the rules from here.
- **One story record per row**, with guessed field names: `id`, `side`, `kind` (the label on the chip), `title`, `at`, `read` and `saved` (yes or no, the shape the Saved queue and `home_select.py`'s headline already use); `headline: True` and `expires` for a headline; `manager` and `big` for portfolio news, as `portfolio_news.py` writes them.
- **`kind` is the label shown** ("Funding", "The Economist"). Who decides a story's kind, and the full list of kinds, is Punch's and Caesar's; nothing here classifies.
- **A headline is in News once read, or once its time on Home ends** (`expires`, which `tools/headline_check.py` sets to the next check). The prototype's own list shows it earlier; see `design/NOTES.md`. For Taylor to confirm.
- **A headline cannot be saved before it is opened.** Guessed; Save is on the open story.
- **A headline marked `both`** may come from both readers and is shown once, read if either side says so. Its marks are kept with each side that returned it (`keep_with`). Guessed; no such headline exists yet.
- **Order is newest first**, by the story's own time, and chips follow that order after Portfolio. Guessed: the prototype has no times.
- **"No stories right now."** is a guessed line for a list with nothing in it; the prototype only has the line for nothing saved.
- **A read mark on a story that is not saved is new storage.** The Dec 18 queue marks read only what is saved. Where the rest is kept is Punch's to propose (work stories) and Caesar's (personal). A change carries the time of the tap (`at`) for whoever wants it; `resurface.py` reads a `seen_at` time, so Punch settles one name.
- **The Dec 18 Saved queue is one queue for the owner, not one per side.** Here a mark names the side that holds the story (`keep_with`). Whether personal stories may sit in the same queue as work ones is for Taylor and Punch; nothing here decides it.
- **In 'all' scope the list holds both sides' titles.** It is for the phone to show. Whether one server call may assemble it, or the phone merges two, is the same open question as Home's (`home_select.py`).
- **Portfolio news must be work news**; a personal story of kind "Portfolio" is refused.

## briefing_sections.py
- **The Briefing itself exists; its three groups as records may not.** On Dec 18 the dashboard serves the Briefing as one block of text (`release/live_morning_source.py`, `release/delivery_snapshot.py`). Nothing there holds funded companies, portfolio stories and other stories as separate records, so the reader this piece takes (`read_briefing`) is new, and is the real work. Whether 2.4.36 to 2.4.40 changed that is not known.
- **Punch only.** A record marked `personal` is refused; no mark is taken as work, as in the other work-side pieces.
- **"Nothing listed twice" is decided in page order.** Funded companies are filled first, then Your portfolio, then Other stories; what an earlier group shows is not shown again. Guessed from the prototype, which leaves funding stories out of Other stories.
- **A portfolio company that raised money is listed once, under Funded companies.** Its funding story is then left out of Your portfolio; its other news stays there. Guessed. The other reading (keep it under Your portfolio, since it is his client and not a prospect) is as reasonable: **Taylor or Punch to say.**
- **Other news about a funded company is still shown** under Other stories (the prototype lists the Navy call, which bears on Harbor Robotics). Only a story that is the round itself is left out: one the funded row names in `story_ids`, or one of kind `Funding` about that company.
- **A funding story about a company that is not in the Funded group stays** under Other stories, so nothing is lost if the funded list is ever narrowed to good fits. The prototype's Funded group is every round, where this never happens.
- **The same headline twice is one story**, compared as lower-case letters and digits. Two outlets wording one event differently are not caught here; `portfolio_news.merge()` does that for portfolio alerts, and nothing does it for other stories.
- **A routine story at a colleague's company never appears under Other stories.** The reader supplies every portfolio company's id (`portfolio_ids`); a story about one of them that the portfolio rules did not show is left out and counted in `dropped`. `routine_count` is passed through for the "behind one tap" line.
- **Left-out items are reported** (`dropped`, with a reason), so Punch can check that nothing vanished. The screen does not show them.
- **The Home card's line** ("2 funded, 3 on your portfolio", "Read") and the midday line ("Not read yet · 2 funded companies") are the prototype's wording. With neither funded companies nor portfolio stories it says "1 story"; guessed.
- **`lead_story`** is the first story on the page, for `home_select.py`'s rule that a headline is not shown above a Briefing leading with the same story. For a funded row it is the first of its `story_ids`. Whether the headline check and the Briefing share story ids is not known.
- **Read is the first time he opened it.** `open_briefing()` hands back one change with the time; opening again hands back none. Where that is saved is not decided. A Briefing cannot be read before it was published.
- **One Briefing per day**, asked for by its date. A reply for another day is refused, not shown.

## search_index.py
- **Search already exists, so this is only the new part.** On Dec 18 treehouse-dashboard mounts a work search (`release/universal_search.py`, `/owner/search`: people, notes, companies, portfolio companies, prospects, investor firms, partners, events, Trello tasks, editions, saved items) and a separate personal search (`release/personal_search.py`, `/owner/personal-search`: titles and tasks). Companies, investors and people from the queue's list are already found there and are not searched again here. Whether 2.4.36 to 2.4.40 changed either search is not known.
- **What is new:** colleagues, deals, clients and trips on the work side; trips and family on the personal side. Family is in the prototype's search and not in the queue's list; added because the prototype shows it. None of these records exists in the live app yet; each waits on its own piece.
- **One reader, `read_records(side, kind)`,** returns the name and the one short line under it for every record of that kind, and the piece filters them. Guessed to be fine for tens or hundreds of records. Punch's reader for work, Caesar's for personal; each record must carry its `side`.
- **It matches the name and the line under it** (an office, a stage, a place), as the prototype does. The existing work search matches names only. A match in the line under the name is ranked last. Nothing inside a record is read.
- **The reply uses the existing work search's fields** (`items` with `kind`, `id`, `title`, `detail`; `unavailable` as a list of kinds), the same two-character minimum, 120-character maximum and ceiling of 50, and the same order for name matches. Guessed that Punch adds these rows to what `/owner/search` already returns, or the phone asks for them beside it.
- **`target` is `<kind>:<id>`** for the page to open (`deal:vela`). The prototype uses shorter prefixes (`co:`, `mate:`, `kin:`); the phone maps them.
- **`one_list()` runs where both sides are already on screen** (the phone, or the display layer), never inside Punch or Caesar. It takes what each search answered, stamped with its side. The personal search answers in groups; guessed that the caller flattens each group into rows with the group name as the kind. In Work or Personal it refuses an answer from the other side.
- **Messages.** "No matches." is the prototype's. "Search unavailable" is the live app's wording for a failed search, used here only when no side answered. "Some of Treehouse could not be searched just now." is new wording for when nothing matched and part was not read. Guessed.
- **A work trip and a personal trip are separate records**, each found only on its own side; in All both show, marked with their side. Nothing about a trip crosses here.
- **`normalize()`, `rank()`, `in_scope()` and `one_list()` take no reader and so have no owner check**, like the pure helpers listed in `DATA_SHAPES.md`. Punch mounts them behind the same owner check.

## trello_pipeline.py
- **The Trello boundary already exists in the Dec 18 app and is not rebuilt.** `release/scoped_trello.py` holds a provider fixed to one board and one list, and `release/trello_actions.py` allows one write, closing a card, with no retry. New here: which list is which stage, cards read as deals, and a card move as a proposal. Ids and last-changed times are checked the way those files check them (24 characters; `dateLastActivity`).
- **The board's real list names are not known.** The handoff already asks whether the "Venture Deal Pipeline" lists match the seven stages. So a list is a stage only when its name is exactly the stage's name (case, spacing and punctuation aside) or Taylor has pinned it. "Diligence" is not taken for "Diligence list sent". Where pins are kept is Punch's to say (owner-only configuration, like the fixed ids today).
- **Moving a card between lists is a new kind of write.** The Dec 18 code only closes a card, inside one list. This piece hands back `{'change': 'move_card', 'card_id', 'to_list', 'expect_revision'}`; carrying it out, through the existing boundary and with Taylor's approval of the wider scope, is Punch's.
- **No writer callback.** The queue item asks for "a proposed-change writer callback". The side checks in `test_boundary.py` allow a function only the owner check and readers, so nothing here can be handed something that writes. The change is returned for the caller instead, as in every other piece. If Taylor wants a writer passed in, that check has to change first, and that is his call.
- **One tap or two.** A stage change (`deal_stage.propose_stage`) and its card move are two proposals. Guessed that the screen shows them as one question and passes his one yes to both; nothing here decides that.
- **`expect_revision`** is the card's last-changed time when it was proposed. Guessed that Punch's write checks it again just before moving, as `trello_actions.py` does for closing a card.
- **`action_key` is card, target list and last-changed time.** `done_keys` is the list of keys already carried out, kept by the caller. After a move the card's time changes, so the same proposal cannot be carried out twice even without that list.
- **A deal is tied to its card by `card_id` on the deal record.** Guessed; `client_items.py` items have no such field today. A deal with none is listed as `no_card`, and nothing creates a card.
- **Only name, list, last-changed time and archived are read from a card.** Description, labels, attachments and comments are not, to keep to Taylor's limit of stage, next step and short notes. The next step is therefore not read from Trello here.
- **Cards on other lists** (a parking list, say) are counted, not shown as deals. "Stalled" and "We passed" are flags in Treehouse (`deal_stage.FLAGS`), not lists; whether the board has lists for them is not known, and none is assumed.
- **Which wins when they differ** is not decided. `out_of_step()` only lists the differences for Taylor.

## money_overview.py
- **Nothing in the Dec 18 dashboard reads an account, a balance or spending**, so all of this is new, and it is a later idea: the prototype says so on the page. It is rules only. No connection, storage or program that adds accounts up exists, and each needs Taylor's approval first.
- **Caesar only.** The reader's reply must say `side: 'personal'`; an account or spending row marked otherwise stops the page.
- **Kinds of account** are guessed from the prototype's six rows: `cash` (Checking), `brokerage`, `retirement` (401(k), Roth IRA), `company_stock` (Employee stock), `credit_card`. Investments are the middle three, as the prototype adds them up.
- **"Read-only" is a word on the record** (`access: 'read_only'`). This piece can refuse a record that says anything else; it cannot check what the real connection is able to do. That has to be true where the connection is made.
- **His OK is a date on the account** (`approved_on`). Without it the account's name is listed as waiting and its balance is not read. Where that date is saved is not decided.
- **A proposal is only a question.** `propose_connection()` and `confirm_connection()` record his yes for one account; neither connects anything. He sets up each connection himself on the Mac. Withdrawing an OK is not written here: guessed that removing the saved record is enough.
- **"Summaries only" is held by refusing extra fields.** An account may carry `id`, `label`, `kind`, `balance_cents`, `as_of`, `access`, `approved_on`, `side` and nothing else; a spending row `category`, `cents`, `last_month_cents`, `side`. A label with four or more digits in a row is refused as a likely account number. At most 12 kinds of spending. All guessed.
- **A total with a part missing is not shown.** The prototype always shows "Everything together"; here it is left out when any approved account has no balance, and the page names the account. Guessed from the Health plan's rule that a total must not look complete when it is not.
- **A total's date is its oldest balance's date.** No "out of date" threshold is set; the date is shown and nothing more.
- **Amounts are whole cents**, as `DATA_SHAPES.md` says. What is owed on a card is a negative balance. Text is written as the prototype writes it ("$8,200", "−$2,300"), with cents only when there are some.
- **A share of the investments** is a whole percent, so the four may add to 101, as the prototype's do.
- **What the model gets** is at most three sentences, the biggest changes first, for kinds of spending more than a tenth above or below last month. The tenth and the three are guessed. A kind with no last month gets no sentence. The prototype's example is "dining is up this month".
- **Left out:** the subscription to review ("Streaming bundle, $24 a month"), Caesar's savings suggestion ("set aside $150 a week") and trade ideas. The first two are words an agent writes, and `suggestions.py` and `investment_plan.py` hold the rules for the last. Points and perks on the same page are `points_perks.py`.
- **Company stock never gets a trade idea** (`trade_ideas: False` on its row), matching `investment_plan.py`, which leaves it out of the plan.

## Break-it review, personal side and shared (Dec 24)
- **A workout note stops at 500 characters and a planning answer at 2,000** (`daily_habits.MAX_NOTE`, `investment_plan.MAX_ANSWER`). Guessed. A longer one is refused, not cut, so nothing he said is lost without his knowing. If he speaks long answers, the second number may be too small.
- **"Refused" means a `ValueError`.** Guessed that Punch's and Caesar's routes turn that into "bad record" and anything else into "server error", as the Dec 18 routes do. `projects.py` keeps its `LookupError` for "no such project".
- **An id is text or a whole number.** Guessed from the made-up records; a store that uses another kind of id would be refused everywhere.
- **A list may also be a tuple**, nothing else. A reader that hands back another kind of collection is refused.
- What was found and left alone is in `HARDENING.md`, under each section's last heading.

## Android drafts, second pass (Dec 24)
All 27 Kotlin files under `android/` (18 drafts and 9 tests) were read again against `android/README.md` and against the reference branch `card/dynamic-home-polish2-20261218` (f22d1c4) of treehouse-android, read-only. The drafts are still **not compiled**, and their JUnit tests have still never run. A name check is not a build: it finds a name that does not exist, and it cannot find a wrong type, a missing argument or a Compose mistake.

What was checked, and what it found:
- **No draft uses an app name that is missing from the reference branch.** The drafts lean on six: `AgentRoute` (`ui/shell/PunchShell.kt`, entries `PUNCH` and `CAESAR`, fields `label`, `profileId`, `detail`), `V83ShellMode` (`ui/shell/V83ShellState.kt`, entries `ALL`, `WORK`, `PERSONAL`, marked internal), `CommandCard(title, content)` (`ui/shell/TodayScreenContent.kt`, internal), `ExpressiveButton` and `ExpressiveTextButton` (`ui/common/ExpressiveButtons.kt`, `onClick` first and the content last), and `MAX_CHAT_ATTACHMENT_BYTES` (`ui/chat/AttachmentBase64Encoder.kt`, 10 MB). The drafts use only the entries and fields those have. Nothing needed fixing.
- **Every import line in the drafts also appears somewhere in the reference branch** (Compose, Material 3, kotlinx.serialization, `java.time`, JUnit 4), so no draft asks for a library the app does not already use.
- **None of the 141 names the drafts declare is already taken** in the app's `ui.shell` package on that branch, no two drafts declare the same name, and no draft file has the name of an existing file. Copying them in should not clash by name.
- **Nothing public hands out an internal type.** The reply shapes (`@Serializable data class`) are public, where the app marks almost everything internal. That builds either way; Punch may want them internal to match.
- **Every name in `android/README.md` and in the "Android" section above exists on the reference branch** (177 names checked), including the Gradle settings it quotes (`unsignedPreview`, `PUNCH_CAESAR_SIGNING_PROPERTIES`, SDK 37 and 26) and the counts (89 files in `ui/shell`, 84 tests).
- **Two statements in the notes were wrong and are corrected.** The "Android" section said new screens use `LocalTreehouseIdentityColors`: none of the drafts does, so Punch and Caesar colors are not applied in them. `android/README.md` said Maven Central "is not reachable": it is allowed and reachable, and answers "not found" at random (see "Blocked" in `BUILD_QUEUE.md`).
- **The reply shapes match the Python field for field** for the six screens that have Python behind them (`intro_paths`, `calendar_week`, `colleagues`, `meeting_prep`, `projects`, `trip_plan`), counting on the app's shared `Json` turning `as_of` into `asOf`. The reference branch has that setting (`OkHttpProvider.json`, snake case), and also a second `Json` in `ApiClient.kt` with it switched off. Guessed: the new readers use the first. If they use the second, every two-word field arrives empty and each screen shows "unavailable".

Still guesses, for Punch:
- **The Pipeline, Portfolio and deal page shapes have no Python behind them**, as before (`PipelineDeal`, `PortfolioCompany`, `DealPageResponse`). `trello_pipeline.board_deals()`, written today, returns cards as `card_id`, `title`, `stage`, `label`, `revision`, which is not the shape `PipelineDeal` reads (`id`, `name`, `about`, `next_step`, `since`, `company_id`). Which one feeds the Pipeline screen is Punch's to settle; the draft was not changed to guess.
- **Python pieces written or changed today have no Kotlin**: the class suggestion, the Health day view, News filters, Briefing sections, search for the new kinds, the Trello pipeline, and the `unreadable` count in portfolio news. Nothing under `android/` reads them.
- **The reference branch is Dec 18, not the phone.** A name that exists there may have moved by 2.4.40. The compiler on the Mac is the real check.

## Design tokens (Dec 24)
`design/TOKENS.md` and `android/app/src/main/java/com/m57/hermescontrol/theme/TreehouseTokens.kt`. The values are read from the prototype's CSS, not guessed. **Not compiled**, and nothing uses the file yet.

Guesses, for Punch:
- **One CSS pixel is one dp, and a text size in pixels is that many sp.** That is the usual reading of a page designed at phone width. The prototype was looked at in a browser at 440 wide at most; the Pixel is not exactly that wide, so "the same number" may still look a little larger or smaller on the phone. `PIXEL_CHECK.md` (queued) is where that gets seen.
- **Roboto is `FontFamily.Default` on the Pixel.** True on the reference branch (`theme/Type.kt` uses it for every style). If the current app ships its own font, the text will not match.
- **Line heights are written as the multiple times the size** (16 at 1.45 is 23.2sp). Compose places a line a little differently from a browser, so text blocks may sit a pixel or two off even with the same numbers.
- **The file sits in the app's `theme` package, as one object, `TreehouseTokens`.** No name in that package on the reference branch is `TreehouseTokens`. It is separate from `MaterialTheme` on purpose: nothing changes until a screen is pointed at it. Whether Punch instead puts the colours into the `PunchCaesarScheme` preset is his call; `design/TOKENS.md` lists which preset colour each would replace.
- **Which reference colour plays which part is my reading** of `theme/presets/PunchCaesarScheme.kt` (for example `--card` against `surfaceVariant`). Where the preset had nothing close, the table says "missing" and does not pick one.
- **The reference theme is Dec 18 (f22d1c4).** Versions 2.4.36 to 2.4.40 were not seen; the theme may have moved.
- **44 against 48.** The prototype's smallest touch target is 44; Material's is 48. The tokens carry 44 because the design is frozen. Keeping 48 is Taylor's choice and is asked in `design/TOKENS.md`, not decided.
- **The plate drawing's ten colours are left out of the tokens** as belonging to one picture.

One older test changed to match: `test_android_names.py` counted every Kotlin file under `android/` as one of the 27 drafts. It now counts the 27 in `ui/shell` and expects this one file beside them.

## Home and Briefing match pass (Kotlin, written Dec 24, not compiled)
`HomeMatchRules.kt`, `HomeMatchContent.kt`, `BriefingMatchRules.kt`, `BriefingMatchContent.kt` and their two tests. They have **not compiled** here and have **not been seen** on a phone or in Android Studio's preview pane; "matches the prototype" means the values and words were read from `design/prototype.html` and the pictures, and `test_home_match.py` holds them to it.

- **There was no Home or Briefing draft to fix.** The queue says "compare the drafts", but the nine earlier drafts did not include Home or the Briefing, so these were written new, to the pictures. The app's own `TodayScreenContent.kt` and `DynamicHomeRules.kt` (Dec 18) were not changed and are not used; whether these replace them or sit beside them is Punch's call.
- **Which side a card is on** is read from the prototype's Home, not from a rule Taylor stated: Briefing, deals, people and the recap card are work; the headline, the class nudge, reading and habits are personal; the rest hold both. A reply that puts a personal card under the Work switch (or the reverse) is refused whole.
- **The headline is treated as personal** because the prototype hides it under Work. `home_select.py` takes the headline's side from its record instead. If a work headline is ever wanted, the Kotlin refuses it under Work today.
- **Colours, sizes and text styles all come from `TreehouseTokens.kt`** (the design tokens, written the same day), not the app's theme; these files write no number of their own. The earlier drafts use the theme. `PrototypeText` in `HomeMatchContent.kt` only pairs each text style with the colour the prototype draws it in. If Punch puts the tokens somewhere other than the `theme` package, the one import line in each file changes.
- **A few small gaps are the nearest spacing step**, read from the prototype's inline styles (4, 6, 8 and 12): the tokens hold those steps, but which step a given gap takes was matched by eye to the pictures.
- **Buttons are the app's `ExpressiveButton` and `ExpressiveTextButton`.** Guessed: that they can be made to look like the prototype's three kinds (filled green, outlined, plain green text). The drafts do not set their colours or the 12 dp corner; that needs the buttons' real arguments.
- **The chevron and the tick are text characters** ("›", "✓"), standing in for the app's icons. The search, "+" and person icons, the scope switch, the time-of-day preview strip and the bottom bar are the shell's and are not drawn here.
- **Guessed singular wording**, which the prototype never shows: "1 deal or client needs you", "1 thing to raise".
- **"Home is unavailable right now."**, "The Briefing is unavailable right now." and "This note is unavailable right now." are this draft's words for a refused reply, in the manner of the earlier drafts. The prototype has no such state.
- **The class nudge's words in the preview are the prototype's** ("you haven’t done upper body in 9 days"). The live card takes its words from `class_suggestion.py`, which says it differently (see `design/NOTES.md`).
- **The Briefing card's "Portfolio news" line** ("2 on your companies · 1 big change at Dana’s") is handed in by the caller. No module here writes that sentence yet.
- **The heads-up note leaves two things out on purpose.** The prototype's sheet has a second button, "Send to my work email", and a microphone beside the box. Neither is drawn: a build session writes nothing that sends, and `test_android_sources.py` refuses a button worded that way. The sheet has Copy, the "Nothing goes to Dana from here" line and Close. For Taylor to say whether mailing a draft to himself is wanted; if so it is Punch's to add on the Mac.
- **The story sheet (picture 05) is not drawn here.** It is in the News match pass. Only its filled button's words are here (`storyNoteButton`).
- **Not checked:** dark and light system themes, large font settings, TalkBack labels, and how the sheet's rounded top sits inside the app's own bottom sheet.

## Android match pass, companies and deals (Dec 24)
Still **not compiled**. Each of these is a guess until the Kotlin is built on the Mac and Taylor has held his Pixel beside the picture.

- **One CSS pixel is one dp, and one pixel of text is one sp.** The pictures were taken at 412 px wide, which is the width of his Pixel in dp, so sizes should land the same. If his phone's font size setting is not the default, text in sp will be larger than the picture.
- **The font.** The prototype uses Roboto at weights 400, 500 and 700. The drafts name the weights and leave the family to the app. If the app's theme sets another family, the screens will not match until `DealsLook` or the theme names Roboto.
- **`DealsLook` is a stand-in, and there are now two sets of building blocks.** `TreehouseTokens.kt` is its own queue item and was being written by another session at the same time, so this pass could not use it; the Home and Briefing pass, also running at the same time, wrote its own card, row and tag (`PrototypeCard`, `PrototypeRow`, `PrototypeTag` in `HomeMatchContent.kt`). All three read the same prototype styles, and `test_match_companies_deals.py` holds every `DealsLook` colour to one in `TreehouseTokens`. Still to do, by Punch or a later build session: one set of values and one set of pieces. Until then a change to one is not a change to the other.
- **The app's buttons take a shape, colours, a border and padding.** `android/README.md` records `ExpressiveButton` and `ExpressiveTextButton` as taking `shape`, `colors`, `border` and `contentPadding`. The drafts pass all four, with `ButtonDefaults.buttonColors` and `textButtonColors`. Guessed: that the app's buttons honour them and add no minimum width, elevation or motion that changes the look.
- **Preview needs the tooling library.** `CompaniesDealsPreviews.kt` imports `androidx.compose.ui.tooling.preview.Preview`. The Dec 18 branch was not checked for that dependency. If it is missing the file does not build; it can be left out without touching any screen.
- **`FlowRow`** (buttons that wrap) is marked experimental in some Compose versions; the drafts opt in. If the app's version has made it stable, the opt-in is only a warning.
- **The pages do not scroll themselves.** `DealsPage` is a plain column; the caller supplies scrolling, as the other shell screens do. Guessed from the reference branch's pattern, not checked screen by screen.
- **The back line.** The prototype has "‹ Back" inside the page. The real app may already show a back arrow in its own bar; `onBack = null` leaves the line out. Which one Taylor sees is Punch's call when wiring, and it changes the top of every one of these screens.
- **Prospects already exists in the app** as `ProfessionalProspectsContent`. `ProspectsContent.kt` is the prototype's look for the same list. Whether it replaces the old screen or the old one is restyled is Punch's call; two Prospects screens must not both ship.
- **The four new pages have no reply shape.** They take plain values. The shape of the server reply behind each, and its checks (schema text, `no-store`), are still to be written with the reader.
- **A row that cannot open.** In All fundings, a new fund or a round outside the funded company pages has no page behind it (`hasPage = false`), as in the prototype, where those rows do nothing when tapped.
- **The drawn arrow and tick** are two short lines each, sized from the prototype's icons. They were never seen on a screen.
- **Small things read but not carried over.** The prototype trims the last row of a card to 2px of space beneath it, and sets the count boxes' labels at a tighter line height. The drafts leave both at the ordinary row and text spacing; a few pixels at most, to be judged on the Pixel.

## Match pass, meetings, calendar and trips
Written Dec 24 for the queue item of that name. Three drafts were laid out against the reference pictures and the prototype's markup: `MeetingPageContent.kt` (picture 08), `CalendarWeekContent.kt` (picture 32) and `TripPlanContent.kt` (the "Punch started a plan" card, which has no picture). Still **not compiled**: nothing here has been built, run or seen on a phone, and a reading check cannot tell whether a screen looks right.

**What this pass did not cover.** The item also names the calendar day, the trip page and family. There is no draft of any of the three here, so there was nothing to match: the calendar's "Today and next" view with its Trips card (picture 31), the trip page with flights, hotel, "People to see" and "After the trip" (picture 33), and Family and friends (picture 34). They are queued as their own item. The trip page needs a decision first, listed below.

**Guesses and choices made in this pass**
- **The drafts no longer use the app's `CommandCard` or theme.** `CommandCard` on the reference branch has 12 of padding, a larger heading and the theme's card colour; the prototype's card has 14 and 16, a 17-point heading and its own green. The three screens now draw the shared `PrototypeCard` from the Home match pass and take every value from `TreehouseTokens`. Whether Punch keeps that or changes `CommandCard` and the theme instead is his call; the look is the same either way.
- **Rows are drawn here, not with the shared `PrototypeRow`**, because the prototype gives the last row of a card 2 of space under it instead of 11 and `PrototypeRow` has no way to say so. Worth folding into `PrototypeRow` when the drafts are brought together.
- **The arrow on a row that opens** is the app's own right-arrow icon at the token icon size, in the dim colour. The prototype draws its own arrow; the exact shape was not compared.
- **A commitment under "Still open from last time" shows its words alone**, as the prototype does. Who owes it, the source and the date are still in the reply and `commitmentLine()` is still in the rules, but the page no longer draws that line. If Taylor wants to see who owes what, that is one line to put back.
- **"Google News alert, today".** The prototype shows one case. Guessed for the rest: "yesterday" for the day before, then a short date ("Dec 20"), with the year added only when it is not this year. The same short date leads each line of "What you’ve touched on". The page now takes today's date from its caller to say this.
- **"Work: copied Friday."** The prototype names the weekday alone. The draft does the same only while the copy is under a week old and not stale, when a weekday can mean one day only; otherwise it writes the date as before ("Friday, Dec 18"). The limit of six days is a guess that follows from the copy being weekly.
- **Today's heading** is "Today, Thu Dec 24" as the prototype writes it, with no comma after the weekday; other days keep theirs ("Fri, Dec 25").
- **"morning".** The prototype's Wednesday reads "Looks open morning, and after 1:30 PM". `calendar_week.py` sends times only, so the draft reads "until 12:00 PM, and after 1:30 PM". Not changed: the reply would need a new kind, which is a change to behaviour.
- **Sunday** in the preview reads "until 4:30 PM", following Taylor's answer of Dec 24, where the picture still says 5:00 PM (already noted in `design/NOTES.md`).
- **"tentative"** is still added to an event's time in the week, and to a trip's dates once dates are set. The prototype has no tentative event to compare with, and shows an idea's week with nothing after it, which the draft now matches.
- **Keep this plan.** Not in the prototype, where the plan starts as soon as the reminder is saved. Here a proposal waits for Taylor, so the card keeps a way to say yes. It is drawn outlined between "Set the dates" (filled, as in the prototype) and "Drop this trip" (plain, as in the prototype). Its place and look are guesses.
- **The trip card's steps** are Taylor's usual checklist from `trip_plan.py` (Flights, Hotel, Meetings set up), each with an empty round tick and bold words, which is how the prototype draws a step still to do. The prototype's own list is five made-up lines that mix what Punch did with questions for Taylor; no module sends those.
- **Lessons from an earlier trip** are listed once under the steps in the warning colour, as the prototype places them, each ending "I’ve planned around that." They were under each step before.
- **"From your reminder today."** The prototype says "today"; the draft still says the date ("From your reminder on Thu, Dec 24"), because the trip rules are not given today's date. Left as it was.
- **The quiet lines** "This week is unavailable right now." and "This trip plan is unavailable right now." are not in the prototype, which has no refused reply to show. They are drawn small and dim.
- **Previews** sit at the foot of each screen's file as private functions, 412 wide like the pictures, on the page colour with the page's own edges. The app keeps previews in files of their own (`AchievementsPreview.kt`); these can move when Punch copies them in. The ends of the preview events are made up, since the prototype gives starts only.
- **Not drawn by these screens:** the top bar, the Back row, the page title "Calendar and trips" and the "Today and next / This week" switch. They belong to the page around the week, which has no draft yet.

**For Taylor to decide before the trip page is drafted.** Picture 33 shows flight and hotel prices, "Open Delta" and "Open Marriott" buttons that leave the app, and "I booked it". `REVIEW.md` records that prices with links out are not built, and the rule here is that nothing books or buys. A draft could show the page with "I booked it" as his word only (`trip_plan.mark_step()` already records that) and no prices or outside links, which would not look like picture 33; or the links could be allowed as plain links that only open a site. That is his choice, not one made here. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**

## Sheets and status match pass (Kotlin, written Dec 24, not compiled)
`AddSearchRules.kt`, `AddSearchContent.kt`, `StatusPagesRules.kt`, `StatusPagesContent.kt`, their two tests, and `ProjectsContent.kt` laid out again. They have **not compiled** here and have **not been seen** on a phone or in Android Studio's preview pane; `test_sheets_match.py` holds their words and choices to the modules and the prototype.

- **Only Projects had a draft to fix.** The "+" sheet, search, the status menu, Routines, Usage, Connections and the offline banner are new files. `ProjectsRules.kt` did not change.
- **The "+" sheet does not look like picture 11, on purpose.** Taylor's Dec 24 answer (six choices, in his order) came after the prototype, which shows eight in three groups. The sheet lists the six in his order under the prototype's one line ("Either one. Treehouse picks, you can switch."). **Guessed:** no "Work, goes to Punch" and "Personal, goes to Caesar" group headings, because his order puts Ask after Meal and Workout and the groups would break it; under Work the two personal choices go and under Personal the work one, as the prototype's groups did.
- **Helper lines under the six choices are the prototype's**, matched by guess where his six merged two: "Task or reminder" takes Task's line ("Something you need to do"), "Note" takes "What you learned, or a gift idea", "Ask" takes "Anything else".
- **Search shows the title and the short line** of each result, as the prototype does. It does not show which agent a result came from, a count of matches beyond the limit, or a line for "part could not be searched" beyond the message `search_index.one_list()` hands over. "Search unavailable" is that module's own word.
- **The status menu leaves out the prototype's own tools:** "See what happens when the Mac goes offline", "Your notes" and "Reset the prototype". Likewise "Made-up numbers." on Usage and "Sample statuses." on Connections.
- **The Mac's line.** The prototype shows "Connected, checked just now" and "Offline since 12:06 PM". **Guessed** for a check that is not fresh: "Connected, checked 9:41 AM". `offline_states.refresh_line()` words this differently ("Updated just now", "Offline. Last updated ..."); the Kotlin follows the prototype and takes only the facts (online, since when, how old) from the caller.
- **Routine and connection lines are whatever `status_pages.py` writes.** That module says "Missed. Expected ..." where the prototype's sample says "Missed last night", and "Copy. Last one ..." where the sample says "Weekly copy. Last one Friday". The previews show the prototype's samples; the live pages will show the module's. For the copy list (`design/COPY.md`) to settle.
- **Reconnect opens the prototype's sheet word for word**, including "You’d sign in yourself". "I’ve signed in" only tells the caller; nothing here signs in, stores or sees a password.
- **Projects list order** is the reply's (waiting on you first, as `projects.py` orders it). Picture 14 shows the prototype's own order with "Treehouse build" first.
- **The project page's "Next:" line has no full stop**; the prototype's sample ends with one. The words come from the reply.
- **A closed project shows no "New chat" button.** Guessed; the prototype has no closed project.
- **Project chat (picture 16)** is in the Chat match pass, not here.
- **Buttons, icons and the sheet itself** carry the same guesses as the Home and Briefing pass: the app's buttons are not yet coloured to the prototype, the chevron is a text character, and how `PrototypeSheet` sits inside the app's own bottom sheet (scrim, drag, 88% height) is Punch's.

## Match pass: Act, News and Chat (Dec 24)
New Kotlin drafts `ActRules.kt`, `ActContent.kt`, `NewsRules.kt`, `NewsContent.kt`, `ChatBoxRules.kt`, `ChatBoxContent.kt` with three JUnit files, and `ChatAttachContent.kt` laid out again to the prototype. **Not compiled; the JUnit tests have never been run.** Matched by reading the prototype's markup and styles and three of the reference pictures (38, 23, 21), not by seeing the screens drawn.

What the drafts show that the prototype does not, and why:
- **"Approved."** for an approved grocery list. The prototype says "Approved. Not ordered in this prototype.", which is about the prototype.
- **"Not known right now"** on a Work rhythm or Habits row that could not be read. Those are the Python modules' own words; the prototype always knows.
- **"News is unavailable right now."** when the reply does not add up.
- **"Message"** is only the screen reader's name for the text box, as in the prototype.
- **"2 this week"** for workouts with no target set, since `daily_habits.py` invents none. With a target it is the prototype's "1 of 3 this week".

Guesses, for Punch:
- **The Dec 18 app already has Act, News and Chat screens of its own** (f22d1c4: `PunchFeedContent.kt`, `TodayScreenContent.kt` and others). These drafts are how the prototype draws them, not a replacement that is wired in. Whether to restyle the existing screens from these or swap them in is his call.
- **Two sets of building blocks now exist.** The companies and deals pass wrote `DealsLook.kt` at the same time as this pass wrote the `Anc...` pieces at the bottom of `ActContent.kt` (card, row, button, tick box, segments). Both take their values from `TreehouseTokens`, so they should draw alike, but they are two copies and should become one. Not merged here because the other pass was still being written.
- **News stories have no `summary` in `news_feed.py`.** The prototype shows two lines of text under each title; `NewsRow.summary` is there for it and stays empty until a reader sends one. The story sheet's source, body, "Why it matters", company and contact are likewise not in any Python reply here and come in as `NewsStoryDetail`.
- **"Show routine news" only hands the tap back.** `news_feed.py` counts the routine stories it left out (`routine_hidden`) but has no argument to show them, so "Hide routine news" is not drafted. The Portfolio page's own rules are in `portfolio_news.py`.
- **"Last checked 6:10 AM" needs a time from somewhere.** No Python reply here carries when the alerts were last read; without it the line ends after "by email."
- **Act's tasks, "your move" rows, outreach rows, ideas, decisions, grocery count and meals arrive as plain rows** (`ActData`), not as reply shapes. Tasks, grocery and meals are already in the app; `client_items.py`, `deal_stage.py`, `outreach_followup.py`, `suggestions.py` and `class_suggestion.py` have the rest. Mapping each reply into `ActData` is Punch's, and is where the one-side-at-a-time rule has to hold: `ActContent` leaves out a card of the other side but trusts the rows it is given, except tasks, which it filters itself.
- **A count of one reads "1 follow-ups to review" and "1 items, waiting for your review"**, as the prototype would. Left as the prototype has it because the design is frozen; a one-word fix when Taylor says so.
- **The chevron is the character "›" and the tick "✓"**, drawn as text, where the prototype draws small line icons. The chat box uses the app's own icons (`Icons.Filled.Add`, `Icons.Outlined.Mic`, `Icons.Filled.ArrowUpward`, all imported somewhere on the reference branch). They will look close, not identical.
- **A habit row shows "Done" or "Today" on the right**, as the prototype does; `daily_habits.py` sends that word as `detail`.
- **The chat page's routing box shows what the server decided.** `ChatRoute.agent` and `why` are meant to come from `capture_route.py`; no reply shape is drafted for it.
- **The starters on an empty Chat page are passed in.** The prototype's four name made-up companies, so they are only in the preview.
- **The button that passes his message on reads "Send"**, the prototype's word. `test_android_sources.py` refuses a `Text("Send...")` in a draft so that nothing here sends anything to the outside; this one hands his own message back to the caller for Punch or Caesar, so the word is kept, as a constant (`CHAT_BOX_SEND`), and `test_match_act_news_chat.py` checks it is the only one.
- **"Run the recap" is drawn filled green with dark words.** In the prototype's styles the two-choice grid gives every choice the card colour, which would leave this one with dark words on a dark card; that reads as a slip in the prototype, not a choice, and no reference picture shows that sheet. For Taylor to say if he wants it the other way.
- **Previews are 412 wide, like the reference pictures,** and sit on the page colour or the sheet colour. The top bar, the switch and the five tabs are not in them: those belong to the shell, which the "sheets and status" pass covers.

## Android match pass, personal (Dec 24)
Still **not compiled**. Guesses until the Kotlin is built on the Mac and Taylor has held his Pixel beside the pictures.

- **The drawings were never seen.** The rings, the week chart and the plan marker are drawn from the prototype's own numbers (a circle of 42 in a box of 100; points 50 apart in a box 336 by 148), but where the numbers and day letters sit above and below the chart's points is worked out by hand, since text cannot be measured here. Expect them a few pixels off. The chart uses `BoxWithConstraints` to know its width.
- **A recovery ring between 40 and 66 is gold.** The prototype shows the ring only green (74) and red (34). The week chart in the same prototype colours 40 to 66 gold, so the ring follows the chart.
- **The pieces come from two places.** Values from `TreehouseTokens`; the card, row, buttons and tag from `DealsLook.kt`, which the companies and deals pass wrote and which is named for that pass, not for a side. `test_match_companies_deals.py` holds its colours to the tokens. Joining `DealsLook`, the Home pass's `Prototype…` pieces and the tokens into one set is still to do.
- **62 wide.** The figure column of a bar row is 62 in the prototype. The tokens hold 62 once, as the height of a Pipeline cell (`Sizes.stageCell`), and the bar row borrows it. If that token changes for the Pipeline, this column moves with it.
- **No reply shapes.** The pages take plain values. For Health the reader maps `health_today()`'s `readings` to the three rings and `compared` to the rows; the `text` and `usual_text` it returns are shown as they come.
- **Points show no value** until Taylor gives Caesar a rate: `worth` is shown only when the reply carries one, and how a value at his rate would be worded is not decided.
- **"0 end soon"** is shown when no credit is ending, as the prototype's code would. Whether the gold count should disappear at zero is for Taylor.
- **Workouts with no goal** read "2 this week". The prototype always has a goal of 3.
- **A habit that could not be read** shows "Not known right now" (the module's words) and cannot be tapped. The prototype has no such state.
- **Health storage and Money are gated.** Nothing here stores a health row or a balance. Where health rows are kept still waits on Taylor's approval of health storage, and Money waits on him for storage and every connection.
- **The habit rows now exist twice.** The Act match pass, running at the same time in another session, drew Act's Daily view with its own habit rows (`ActContent.kt`, reading `HabitRow` and `HabitsTodayResponse` in `ActRules.kt`). `DailyHabitsContent.kt` here draws the same rows from plain values (its row is named `DailyHabitLine` so the two do not clash), and adds the state for a habit that could not be read. Punch keeps one: most likely Act's, which already reads the reply, with the not-read state brought across. Two versions must not both ship.
- **Not checked:** large font settings (the rings' numbers and the chart's labels have fixed room), TalkBack labels for the drawings, and a week with fewer than seven days of data (missing days leave a gap in the line).

## Preview app (Dec 24)
`android/preview/` and `android/PREVIEW_APP.md`. **Not compiled**, like the drafts it shows. Guesses, for Punch, most likely to matter first:
- **Opening a preview by name.** The list starts the Compose tooling's `PreviewActivity` with the preview's full name under the key `composable`. That is how Android Studio runs a preview on a phone, and it is written from memory of the library, not read from the version the app uses. Whether it opens a `private` preview function is part of the same guess; every preview in the drafts is private.
- **Adding the drafts to the build** with `sourceSets.getByName("main").java.directories.add(...)`, after the way `app/build.gradle.kts` adds a folder on the Dec 18 branch (f22d1c4). The drafts are copied by name from `:app` into the preview app's build folder first (`syncDrafts`), so only the files in `drafts.txt` come along.
- **The stand-ins** (`AgentRoute`, `V83ShellMode`, `CommandCard`, `ExpressiveButton`, `ExpressiveTextButton`, `MAX_CHAT_ATTACHMENT_BYTES`) are written down from the Dec 18 branch. The two buttons draw the plain Material button, so a draft that still uses them will look a little different here from the real app. `V83ShellMode` carries only its three entries and `label`.
- **The plugin and library names** are the Dec 18 branch's catalog names (`libs.plugins.android.application` and so on). If the catalog has changed by 2.4.40 the build file needs the new names.
- **The Compose tooling library is in the app itself**, not only in debug builds as in the real app, because opening previews is all this app does. That library is why step 4 builds the debug kind.
- **It is signed with the Mac's own debug key.** No signing settings are named in its build file, so it never reads Taylor's private key.
- **No launcher picture.** It shows Android's default one.
- **`android/preview/preview_list.py` is a build helper, not a Treehouse module**: it reads and writes files, which no module here may, so it sits outside `tools/` and has no row in `HANDOFF_FOR_PUNCH.md` or `MOUNTING.md`.

## Calendar day and family drafts
Written Dec 24 for the queue item split off from the match pass on meetings, calendar and trips. Two screens that had no draft now have one: the calendar's "Today and next" (`CalendarDayRules.kt`, `CalendarDayContent.kt`, picture 31) and Family and friends with one person's page (`FamilyPageRules.kt`, `FamilyPageContent.kt`, picture 34). Both are **not compiled**: nothing here has been built, run or seen on a phone. The trip page (picture 33) is still not drafted; it waits on the question at the end of the section above.

**Guesses**
- **The reply for "Today and next" is a new shape.** No Python module here returns that page. `CalendarDayResponse` (a scope, a list of events with id, side, start, all-day and a meeting id, and the same work-copy and personal fields the week sends) is a guess for Punch and Caesar to agree, modelled on `calendar_week.py`. Like the week, it carries no titles: work and personal titles are handed in as two maps.
- **A trip's row is a new shape too.** `TripSummary` is what `trip_plan.py` saves for a trip, with `left` (the steps `steps_left()` says are still to do) and, for a work trip, a count of people to see (from `trip_people.py`). No one function returns it. Work trips and personal trips are handed in as two lists so neither travels with the other.
- **Ids are text.** `family_notes.py` allows an id to be text or a whole number. The Kotlin reads text; whether the shared reader takes a number for a text field was not checked.
- **A meeting today** is drawn as on Home (time over the title, who and what to raise under it, an arrow, no side word). A meeting on a later day is a plain row with "Work" and still opens its page. The prototype has no later meeting to compare with.
- **The line under a meeting** ("Sam Ortega, CFO · 2 things to raise") is handed in by the caller, by meeting id. Who the meeting is with is not in the prep reply.
- **Rows are in time order**, whatever order the reply has them in, with an all-day event first in its day. The prototype's five rows are in that order.
- **How far ahead "Next" looks** is the server's choice. The label says "Next 6 months" as the prototype does; the draft takes at most 20 rows and refuses more. Both numbers are guesses.
- **The label "Calendar and trips · Next 6 months" is in the personal colour** in every view, because the prototype files the calendar under Personal.
- **The "Trips" card is left out when there are no trips to show.** The prototype always has one.
- **"No hotel yet"** and **"1 person to see"** follow the prototype's pattern; it shows only "No flight or hotel yet", "No flight yet" and "3 people to see". Meetings still to set up are not said on a row: the prototype says how many people there are to see instead.
- **"Birthday on Sat, Jan 16"** when no year is on record, and **"Turns 8 today" / "Birthday today"** on the day. The prototype shows only "Turns 8 on Sat, Jan 16".
- **"Last saw" and "Last wrote"** beside the prototype's "Last called"; **"Last contact Dec 6"** when how is not on record and **"Never contacted"**, both borrowed from the prototype's people rows. A date in another year gets its year.
- **"1 gift idea saved"** and the label **"Family and friends · 1 gift idea"**; with none, the label is the title alone.
- **Given before.** The prototype reads "Last birthday: building bricks" and "Christmas: dinosaur book". The reply says only birthday, holiday or other, with a date, so the draft reads "Birthday 2026: building bricks", "Holiday 2025: dinosaur book", and a date for anything else. This does not match the prototype's words; matching them would need the holiday's name in the record.
- **Added to tasks** is shown, small and dim, in place of "Pick" on an idea already picked. The prototype has no picture of that; the words are the start of its toast ("Added to tasks. Nothing was bought.").
- **A person with no birthday** shows the last-contact line under the name instead.
- **"What you’ve noted" is always drawn**, as in the prototype, even with nothing under it. "Coming up" and "Keep in touch" are left out when empty.
- **The quiet lines** "Your calendar is unavailable right now.", "Family and friends is unavailable right now." and "This page is unavailable right now." are not in the prototype.
- **`CalendarPageHead`** (label, title and the "Today and next / This week" switch) is drawn by the page that holds both views, above this screen or `CalendarWeekContent`. That page, and remembering which view was open, is Punch's to wire.
- **The arrow, the rows and the previews** follow the same choices as the match pass above: the app's right-arrow icon, rows drawn in each file for the last-row spacing, previews at the foot of each screen's file.

## Android, Health Training and Food views (Dec 24)
Still **not compiled**, and with no reference picture to hold them to.

- **No module fills these pages.** Nothing in treehouse-next returns workouts by type, recent classes, or meals with calories. The pages take plain values; the Python behind them, and Taylor's approval of where meals and workouts are kept, are still to come. `daily_habits.py` has the week's workout count only.
- **A bar is never taller than 72.** The prototype caps only today's bar at 72 and draws earlier days at one pixel for every 30 calories whatever the number. The draft caps every day at 72 so a very large day cannot run out of the chart, which is 96 tall. With the prototype's own numbers nothing changes.
- **Today with nothing logged shows the dashed box.** The prototype draws an empty bar there. The dashed box already means "nothing was logged, not zero", so the draft uses it for today as well.
- **The dashed box is drawn**, not a border, because a dashed border needs it; its dash length (three line-widths) is a guess at the browser's.
- **A full type bar stands for 6 workouts**, as in the prototype, passed in as `fullBar`. What it should be for his real month is not decided.
- **"Edit" and "Log meal", "Log workout" hand the tap back.** The sheets they open are not drawn here.
- **A recent class opens only when it has a plan**, as in the prototype, where only the F45 class does.

## Trip page draft
Written Dec 24: `TripPageRules.kt` and `TripPageContent.kt`, against picture 33 and the prototype's markup. It is **not compiled**: never built, run or seen on a phone.

**Where it knowingly does not look like picture 33.** The design is frozen and the aim is to match it; these three are held back by the rules of this build, not by taste. Each is for Taylor to decide.
- **No options, no prices and no "Open Delta" or "Open Marriott" button.** The picture lists two flights and two hotels with prices and a filled button that opens the airline's or hotel's site. `REVIEW.md` records prices and links out as not built, no module here reads a price, and nothing in this build books or buys. So a Flight or Hotel card holds its heading, "Not booked" or "Booked", and "I booked it" alone. If Taylor wants the buttons as plain links that only open a site, that is a small addition; prices need a source he has not chosen. **Answered by Taylor, Dec 25: see "Taylor's nine answers, Dec 25" at the end; what this line says is now out of date where the two differ.**
- **No "Open times" line under "People to see".** The picture reads "Open times: Tue 3:00 PM, Wed 11:30 AM, Thu 9:00 AM. Check work, since this copy may be missing invites." No module gives open times for a trip's days. `calendar_week.py` could, for days within its two weeks.
- **The dim line does not say where the trip came from.** The picture reads "From your weekly work copy. Punch is helping with this one." A saved trip in `trip_plan.py` does not record its source, so the line is "Punch is helping with this one." alone.

**Changed Dec 25, after Taylor's answer (links allowed, links only).** A Flight or Hotel card still to do now has the prototype's filled button, "Open Delta" or "Open Marriott", before "I booked it". The address is one of two fixed in `TripPageRules.kt`, the same two as `trip_plan.LINKS` and the prototype's own, with nothing about the trip in it. The screen hands the tap back (`onOpenLink`) and opens nothing itself: **guessed** that Punch's shell opens the address in the phone's browser, which is his to wire. Still no options and no prices. Still **not compiled**.

**Guesses**
- **What the page reads.** No one function returns a trip page. It takes the trip as a `TripSummary` (see "Calendar day and family drafts") and, for a work trip, the reply of `trip_people.people_to_see()`. People handed in for a personal trip refuse the page.
- **"Meetings set up" has no card.** The prototype has cards for the flight and the hotel only; "People to see" stands for the third step of a work trip. Ticking that step off is not on this page.
- **Colleagues in that office are not listed.** `people_to_see()` returns them, and the prototype mentions a colleague only inside the plan card of a trip that is still an idea. The reply's colleagues are checked and then not drawn.
- **A person with a draft already started** shows the last-contact line and no "Draft" button, because `people_to_see()` offers a draft only where no message exists. The prototype shows "Draft" on every row.
- **"You wrote today"** when the message went out today, **"Hasn’t replied to you"** on any later day, as the prototype words the two cases. A reply ends both, since `people_to_see()` then reports no message.
- **"2 more not shown."** when there are more people than the five the reply carries. Not in the prototype.
- **The order of people** is the reply's: prospects first, one never contacted before the rest, then quiet contacts. The picture's order (Priya, Jonah, Ana) differs; the preview follows the reply.
- **"After the trip"** shows for a trip with dates and not for an idea, as in the prototype. "Preview the trip debrief" hands the tap back; what it opens is Punch's to wire. The real debrief is asked on the trip's last day (`trip_plan.debrief_due()`).
- **A personal trip always has a Hotel card.** The prototype shows "Staying with family. No hotel needed." for Wisconsin. `trip_plan.py` has no way to say a hotel is not needed, so in the preview that trip's hotel reads "Booked". "While you’re there", which lists family near a personal trip, is not drawn: nothing links a person to a place.
- **This trip is unavailable right now.** The quiet line for a trip that is refused. Not in the prototype.
- **The dates behind the preview's people** ("Last contact Oct 2", a message sent three days ago) are made up to fit the prototype's lines. A reading check holds the preview rows to what `trip_people.py` returns for them.

## Taylor's nine answers, Dec 25
Taken as recorded in `BUILD_QUEUE.md` (10:28 Central European Time, from the Treehouse HQ chat). The tests are in `test_taylor_answers_dec25.py`, one class per answer, and beside each module's own tests. The Kotlin drafts followed in a second pass the same day: see "Kotlin drafts after the nine answers" below. What was a guess and is now his decision:
- **1. Trip page links.** Plain links that open Delta and Marriott are allowed. `trip_plan.step_links()` gives one for flights and one for hotel while that step is still to do; `trip_plan.price_shown()` lets a price through only with the time it was checked.
- **2. A work trip's city and dates** may show on the personal side. `trip_people.for_caesar()` may be called; it was already limited to city and dates and is unchanged.
- **3. Work-looking text headed to Caesar is blocked** and he is asked to pick (`capture_route.py`). Before, it was a note on the screen and the text went through.
- **4. "N need you" counts items.** Already built that way (`client_items.needs_you()`); now confirmed.
- **5. Investor calls every quarter**, the same as company calls (`client_cadence.MONTHS`), not six months. A client with no investor check-in on record gets one raised.
- **6. "West Coast"** is California, Oregon, Washington, New Mexico and Arizona (`prospects_auto.WEST_COAST`).
- **7. Home:** morning until 11:00 AM, midday until 5:00 PM, then evening (`home_select.band()`). A headline shows in the morning only if it is newer than the Briefing.
- **8. Suggested follow-ups count toward three a day.** What he has committed to is never capped (`suggestions.py`).
- **9. Meeting prep avoids** layoffs, executive exits, lawsuits, missed targets and personal matters (`meeting_prep.AVOID`).

New guesses made while applying them, each for Taylor or Punch to confirm:
- **The links are each site's front page** (`https://www.delta.com`, `https://www.marriott.com`), with no city, date or name in the address, so nothing about a trip leaves the app when he taps one. A link that opens a search for his dates would put a work trip's city and dates into an outside address; not done, and his to decide. They are the two addresses the prototype's own buttons use; neither site was opened from here.
- **A link shows only while that step is still to do**, and not on a trip that is over or cancelled. The prototype's two options per step, and their prices, are still not built: no module reads a price, and a price source is a new connection for him to approve. `price_shown()` only holds the rule for when one exists.
- **Before 5:00 AM is still evening** and the night hours are unchanged; he gave only the 11:00 AM and 5:00 PM edges.
- **"Newer than the Briefing" needs the Briefing's time.** The briefing card may carry `at` (when it was written, `YYYY-MM-DDTHH:MM`). With no `at`, a morning headline is held back, since it cannot be shown to be newer. The same minute is not newer. With no Briefing card showing, there is nothing to be newer than and the headline shows. Punch's reader has to supply `at`; until it does, no headline shows in the morning.
- **An investor check-in raised with none on record has no due date** (`due: None`), because no date is known and none is made up. Its key ends `none_on_record`, so it is raised once per client, open or done. A quarterly call with no date at all to count from is still not raised: he did not ask for that.
- **Tern Logistics now reads late** on the prototype's own made-up dates (last investor check-in Sep 12, due by Dec 12). The prototype's page, drawn on the six-month guess, shows it as not due. The prototype is left as it is; see `design/NOTES.md`.
- **A commitment is a record marked `committed: True`.** Who sets the mark is not decided: guessed that the agent's run sets it only for something Taylor himself said he would do (a recap's "I will send…", a follow-up he asked for). An agent must not mark its own idea as his commitment to get past the three; nothing here can tell the difference, so Punch's and Caesar's readers have to.
- **A commitment still follows the rest of the format** (what, why, source, date, one action) and still leaves when he acts or skips.
- **Words from both sides count as work-looking** when headed to Caesar, so "Dinner with the Kestrel founders" is held for a pick. A meal or workout entry that names work is held too ("Lunch with an investor and eggs"): that is what his answer says, and it may prove a nuisance when logging meals. His to relax if so.
- **After he is asked, his pick of Caesar stands** and the text goes to Caesar with the note still on it. Read from "asked to pick": the block stops Caesar being the one to classify it, not Taylor from deciding. If he meant that work-looking text can never go to Caesar at all, `pick()` is the one place to change.
- **A held meal or workout no longer remembers that its kind belongs to Caesar**, so `pick()` would let it be given to Punch. The screen that holds the kind should offer only what makes sense.
- **Personal-looking text headed to Punch is still only a note.** His answer was about Caesar.
- **Three tags he did not name stay off the opener list**: `investigation`, `down_round`, `missed_payment`, from the earlier guess; `departure` and `death` are kept as cases of executive exits and personal matters. Dropping the three would offer more awkward openers, so they were left in; his to say.
- **The word check for an untagged question** gained guessed words (resigned, stepped down, ousted, missed targets, missed forecast, divorce, funeral, illness, diagnosis). It is a backstop, not a judge of tone: Punch's tag is the real guard.
- **New Mexico and Arizona** are also read as "New Mexico", "N.M.", "N. Mex.", "Arizona" and "Ariz.". The line on the Prospects page still says "West Coast companies", as the prototype does.

## Kotlin drafts after the nine answers
Dec 25, still **not compiled**. Each draft was read against the nine answers; `test_kotlin_nine_answers.py` holds what was found.
- **Trip page (answer 1): changed.** The two links were added; see "Trip page draft". The guard that no draft holds an address (`test_android_sources.py`) now allows exactly those two, once each, in `TripPageRules.kt` and nowhere else.
- **Chat and the routing box (answer 3): no change needed.** A held part comes back with no agent, and `ChatBoxRules.kt` already shows a message with no agent as "Work or personal? Pick one." and keeps Send off until he picks. The prototype has no separate wording for "this looks like work", and the design is frozen, so none was added; the reply's `check` is not shown. **For Punch:** his tap on Caesar in that box must reach the server as `capture_route.pick()` on the held part, not as a new `route(chosen='caesar')`, which would only hold it again.
- **Home (answer 7): no change needed.** The draft takes the band from the reply (`home_select.select_home()`) and holds no hours of its own.
- **Act, Suggested (answer 8): no change, one thing listed.** The draft says "Caesar stops at three suggestions a day." under Caesar's ideas, as the prototype does, and says nothing under Punch's follow-ups. Punch's are now held to three by `suggestions.py` all the same. A line saying so for Punch would be new wording in a frozen design: Taylor's to ask for. A commitment's row (`committed: True`) has no look of its own in the drafts either.
- **Portfolio and client pages (answer 5): no change needed.** The drafts show the lines the reply gives and hold no interval. The preview's made-up "You spoke to Maya there on Jun 3. Due now." still fits. An investor check-in with no due date has no made-up preview.
- **Prospects (answer 6): no change needed.** No draft names a state; the page's line still says "West Coast companies".
- **"Need you" (4), a work trip's city and dates (2), meeting prep's openers (9): no change needed.** The drafts show counts and questions the reply gives. No draft yet shows a work trip's city and dates on the personal side; how that looks is not in the prototype, so it is not drawn.
