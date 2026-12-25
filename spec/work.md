# Build spec, part 1: the work side

For Punch, who builds it, and for Taylor, who decides when each screen is done. Written Dec 24, 2026 from `design/prototype.html`, the decisions in `BUILD_QUEUE.md`, and the modules in this repository.

## How to read this
- **What it shows** is the screen as the prototype draws it, in the order it draws it.
- **Rules** name the module and function that already hold each rule. Those are written and logic-tested with made-up data. None has run on the Mac or against the real app.
- **Punch still has to supply** lists what no module here does: the reader behind each function, the wording an agent writes, and the Android screen.
- **Done when** is a test Taylor does on his Pixel with the Mac running. A screen is done only when every step passes on the phone. Until then the words are: written and logic-tested (this repository), mounted (Punch has wired it in), seen on the Pixel (Taylor).

Every work screen follows three rules, tested in `test_boundary.py`: only Punch's side reads work records; the owner check comes before any reader; nothing sends, books, buys or trades. An agent proposes and Taylor confirms.

The made-up names in the tests below (Harbor Robotics, Vela, Dana Whitfield) are the prototype's. On the Pixel, use whatever real record is in the same state.

---

## 1. Home

### What it shows
- At most six cards, ordered by time of day. Morning: Briefing first, then tasks, today, deals, people, reading, habits. Midday: what is next, deals, a nudge, a recap to record, tasks. Evening: tomorrow, reading, people, what still needs booking.
- One headline strip, only when something big has happened.
- Later in the day, things he has not opened or acted on come back, inside a card that is already there.
- The All, Work, Personal switch. In Work, no personal card shows.

### Rules
- Order by time of day, six as a ceiling, empty cards left out: `home_select.select_home()`. The part of the day comes from the phone's hour: `home_select.band()`.
- One headline at a time; it leaves once read or when it runs out; it is not shown above a Briefing that leads with the same story: `home_select.pick_headline()`. Morning runs until 11:00 AM and midday until 5:00 PM (`home_select.band()`); in the morning a headline shows only if it is newer than the Briefing (Taylor, Dec 25).
- The headline itself: three outlets, 7 AM and 1 PM, the lead story of one outlet confirmed by a second: `tools.headline_check.check()`. It decides only. The routine that reads the three front pages is Punch's.
- What comes back and when, by type; each item returns once; dismiss and snooze are respected; about three a day: `resurface.resurface()`. A returning item never adds a seventh card.
- In All, deals are one line inside the tasks card. The deals card shows only in Work.

### Punch still has to supply
- `read_cards(scope)`: one row per card with its kind, side and whether it is empty. Home's card contents are the existing cards; nothing here writes them.
- `read_items(side)` for the returning rows, and saving the mark for each item that came back.
- The routine that reads the three outlets twice a day, and whether Taylor wants that routine at all (it is a new scheduled job).

### Done when (on the Pixel)
1. Open Home before 11 AM on a weekday with a Briefing published. The Briefing is the first card. Count the cards: six or fewer.
2. Switch to Work. No habits or reading card is shown. Switch to Personal. No deals or people card is shown.
3. Leave the morning Briefing unread. Open Home at midday. The Briefing is listed again, inside the tasks card, and the card count is still six or fewer.
4. Dismiss a returning item. Open Home in the evening. It has not come back.
5. On a day with no big story, there is no headline strip and no empty space where it would be.

---

## 2. Morning Briefing

### What it shows
- The day's date and three groups: Funded companies, Your portfolio, Other stories.
- Each funded company opens its page (section 3). Each portfolio story opens the story with its sources.
- Opening the Briefing counts as reading it.

### Rules
- The three groups are always in that order, a group with nothing in it is left out, and nothing is listed twice: a company is one row under Funded companies however many newsletters carried its round, that round's story is not repeated lower down, and a portfolio story is not repeated under Other stories. A routine story at a colleague's company stays behind its one tap and does not come back under Other stories. A day with no Briefing has no page: `briefing_sections.briefing()`.
- Opening the Briefing counts as reading it; the first time he opened it is kept: `briefing_sections.open_briefing()`.
- Funded companies that fit become Prospects by themselves; every round stays visible in "All fundings": `prospects_auto.propose_adds()`, `prospects_auto.prospects_view()`.
- Your portfolio: his companies show all news; colleagues' companies show big changes only, with the routine stories counted behind one tap: `portfolio_news.portfolio_news()`.
- The same story from several outlets is shown once with every source: `portfolio_news.merge()`.
- "Read the Morning Briefing" on the work rhythm card is worked out from this, never ticked: `work_rhythm.work_rhythm()`.

### Punch still has to supply
- The Briefing itself. It is the existing 6:10 AM routine; nothing here writes or changes it.
- The day's funded companies and stories as separate records. On Dec 18 the Briefing reaches the phone as one block of text; `briefing_sections.py` needs them apart.
- Saving the read mark `briefing_sections.open_briefing()` hands back, with the time.

### Done when (on the Pixel)
1. Open today's Briefing. It has the three groups in that order, and a group with nothing in it is not shown.
2. Tap a funded company. Its page opens (section 3) and Back returns to the same place in the Briefing.
3. Go to Act > Daily in Work. "Read the Morning Briefing" now says Read, without having ticked anything.
4. On a day the Briefing did not run, Home does not show an empty Briefing card, and the work rhythm card has no Briefing row.

---

## 3. Funded company and "Best way in"

### What it shows
- Place and sector, name, one line on what the company does.
- Buttons: Add to Prospects (or "Added to Prospects by Punch" with Remove), Draft outreach, Add to tasks, Move to pipeline.
- **Best way in**: each path marked Confirmed or Possible, with its source and date. With none: "No known way in yet."
- The round: size, when it was announced, the source, who led and who else invested. Each investor opens the investor page (section 9).

### Rules
- Paths ranked best first: his own contact, then a colleague who knows the investor, then a colleague's company that shares the investor. Only a relationship on record is Confirmed. A shared investor alone is never more than Possible: `intro_paths.rank_paths()`.
- Who added a prospect and when; Remove; a company he removed is not added again: `prospects_auto.propose_adds()`, `prospects_auto.add_by_hand()`, `prospects_auto.remove()`.
- Whether Punch may add it by himself (pre-seed through Series D, West Coast): `prospects_auto.fit()`.
- "Draft outreach" makes a draft under Act. Nothing is sent: section 4.
- "Move to pipeline" proposes one new deal at the first stage, and the deal exists only after Taylor confirms: `pipeline_move.propose_move()`, `pipeline_move.confirm_move()`. What the button says: "Move to pipeline", "In pipeline" for a company with a deal already open (never proposed twice), or a question first for a company he passed on: `pipeline_move.move_state()`.

### Punch still has to supply
- The company page itself is the existing funded-company screen. Only the "Best way in" card is new.
- Readers for his contacts, colleagues and the firm list rows. The firm list comes in once through `tools.firm_list_import.import_firm_list()`, and only after Taylor confirms that work allows it.
- For "Move to pipeline": the reader of deals (the one `client_items.py` uses, with deals he passed on left in), the Confirm step on the phone, the saving of the one deal `confirm_move()` hands back, and the deal's title (it comes back as "New deal").

### Done when (on the Pixel)
1. Open a company funded by an investor where Taylor has a contact. "Best way in" lists that contact first, marked Confirmed, with a source and a date.
2. Open a company where the only link is a colleague's company sharing the investor. The path is marked Possible, never Confirmed.
3. Open a company with no link at all. The card says "No known way in yet." and nothing else.
4. On a company Punch added, the page says "Added to Prospects by Punch". Tap Remove. It leaves Prospects, and the next morning it has not been added again.
5. Tap Draft outreach. A draft appears under Act. Check the phone's messages and email: nothing was sent.
6. On a company with no deal, tap Move to pipeline. It asks for a Confirm first. Before confirming, open Pipeline: the company is not there. Confirm: one deal appears under Your move at "Intro call". Go back to the company: the button now says "In pipeline", and tapping it opens that deal and makes no second one.
7. Open a company he passed on. The button asks before bringing it back; nothing is proposed until he says so.

---

## 4. Act

### What it shows
- Three parts: Commitments, Suggested, Daily.
- Commitments: the open actions on deals and clients, soonest due first, and outreach: drafts, then one collapsed row "Waiting on 3 replies".
- A message with no reply after a week comes back to the top as its own row with: Draft a nudge, Got a reply, Let it go.
- Daily (Work): the Work rhythm card, four rows, "Tracked for you from what you do. Nothing to tick off."

### Rules
- One record per action. The same action shows on Home, Act, Pipeline, Portfolio and the company page; completing it once completes it everywhere: `client_items.open_actions()`, `client_items.complete()`.
- Drafts, sent, waiting, back after seven days, one live message per person: `outreach_followup.outreach_list()`.
- His word is the only signal. He says when he sent it and when they replied: `outreach_followup.mark_sent()`, `outreach_followup.mark_replied()`, `outreach_followup.let_go()`.
- A nudge is an empty draft for Punch to write: `outreach_followup.propose_nudge()`.
- Work rhythm rows worked out from activity; a row with nothing to do today is left out; a source that could not be read says so: `work_rhythm.work_rhythm()`.

### Punch still has to supply
- Readers for actions, outreach records and the day's activity.
- The words of each draft. No module here writes a message.
- Suggested: the one suggestion format is its own queue item (`suggestions.py`) and is not covered by this spec yet.

### Done when (on the Pixel)
1. Complete an action in Act. Open the same deal in Pipeline and the company page. The action is gone from both, and from Home.
2. Mark a draft as sent. It moves into "Waiting on N replies" and the count goes up by one.
3. Find a message sent seven or more days ago with no reply. It is at the top as its own row. Tap "Got a reply". It leaves the list.
4. Tap "Draft a nudge". A draft appears. Nothing is sent until Taylor sends it himself, outside Treehouse.
5. Open Act > Daily in Work. No row can be ticked by tapping it. Send one message and mark it sent: "Reach out to someone" updates by itself.

---

## 5. Meeting prep and recap

### What it shows
- Time, who the meeting is with, and two buttons: Record recap, Open company.
- In this order: Goal; Still open from last time; Bring up (tickable); Worth mentioning; what was discussed before.
- A section with nothing in it is not shown. A meeting with nothing known shows no prep.

### Rules
- The order, the trimming, and returning nothing when nothing is known: `meeting_prep.prepare()`.
- Open commitments keep who owes them, the source and the date. A commitment that is also a task is one record.
- One or two topics, each a question, each with its source, its date and why it fits; nothing older than a week; awkward openers such as layoffs are never offered: `meeting_prep.pick_topics()`.
- Only a work event opens meeting prep: `calendar_week.calendar_week()`.
- A call recording added in chat offers the existing post-meeting recap before anything uploads: `attachments.plan_attachment()`.
- "Recap today's meetings" on the work rhythm card follows from the recap being saved: `work_rhythm.work_rhythm()`.

### Punch still has to supply
- `read_meeting(meeting_id)`: the goal, commitments, bring-up items and candidate topics. Punch writes these; the module only checks and orders them.
- The recap itself is the existing post-meeting flow. Nothing here changes it.

### Done when (on the Pixel)
1. Open a meeting that has a goal, an open commitment and a topic. The sections appear in the order above.
2. Each "Worth mentioning" line is a question and shows where it came from and when.
3. Tick a "Bring up" item that is also a task. Open Act. The task is ticked there too.
4. Open a meeting Punch knows nothing about. The page shows the meeting and no prep, not empty headings.
5. Record a recap. Open Act > Daily. "Recap today's meetings" counts it.

---

## 6. Pipeline and Portfolio

### What it shows
- One page under Intelligence > Work with two views: Pipeline and Portfolio.
- Pipeline: "Where everything is", a count per stage that filters when tapped; then deals grouped Your move, Waiting on them, Stalled, Done.
- A deal page: whose move, the next step, "Tell Punch what happened", the seven stages with the current one marked, People, "Mark as stalled", "We passed".
- Portfolio: Your move, All caught up, then Colleagues' companies grouped by colleague.
- A client page: whose move, "Also open with this client", Keeping in touch (last call, when the next was due, investor contact), In the news.

### Rules
- The seven stages, in Taylor's words, and who has the next move at each: `deal_stage.whose_move()`.
- Grouping by whose move; a deal he passed on is hidden: `deal_stage.group_for_view()`.
- Taylor says what happened and Punch proposes the stage; it changes only when he confirms; "the data room isn't open yet" never moves a deal: `deal_stage.propose_stage()`.
- A client with several open items appears in both views; each item keeps its own actions: `client_items.client_items()`.
- "3 deals and clients need you": `client_items.needs_you()`.
- Whose each portfolio company is: `colleagues.relationship_manager()`.
- Quarterly calls and investor check-ins come up by themselves: from each client's last call and last investor check-in, what is late, due (within 14 days) or due soon (within 30), and the items to add for what is late or due; one open item per client per kind, never a second for the same due date: `client_cadence.cadence()`. A quarterly call and an investor check-in are each due three months after the last one (Taylor, Dec 25: both every quarter). A client with no investor check-in on record gets one raised, with no due date. The due date itself: `client_cadence.add_months()`.
- Decided Dec 24: when a deal closes, Punch proposes moving it to Portfolio and Taylor confirms, the same as a stage change: `deal_stage.propose_portfolio()`.
- Decided Dec 24: Treehouse should connect to Trello. Which board list is which stage: a list is a stage only when it has the stage's name or Taylor has pinned it, never by a near match: `trello_pipeline.stage_map()`. The board's cards read as deals, by name, list and last-changed time only: `trello_pipeline.board_deals()`. After a stage change he has confirmed, the matching card move is proposed and, on his yes, handed back as one change for Punch to carry out; a card that changed on the board in between is not moved: `trello_pipeline.propose_card_move()`, `trello_pipeline.confirm_card_move()`. Where the board and Treehouse disagree is listed for him and nothing is changed: `trello_pipeline.out_of_step()`.

### Punch still has to supply
- Where deals and clients are kept. The plan says: reuse the Trello "Venture Deal Pipeline" board and the vault's portfolio records, no new CRM. Still open for Taylor: whether deal status and notes may be kept here at all (proposed: stage, next step and short notes only).
- The next-step line and "Opened 3 days ago" are Punch's words; the phone shows them as sent.
- For calls and check-ins coming up: the reader of each client's dates (`client_since`, `last_call`, `last_investor_check_in`), a daily run that saves the new items `client_cadence.cadence()` hands back with their `key`, and the update of `last_call` when a call is recapped. The words "3 weeks late" and "Due now" are built on the phone or by Punch from `weeks_late` and `status`.

### Done when (on the Pixel)
1. Open Pipeline. Every deal is under exactly one of Your move, Waiting on them, Stalled, Done. Tap a stage count: only deals at that stage remain.
2. On a deal, tap "Tell Punch what happened" and say "Sent the term sheet this morning". Punch proposes "Term sheet out". The stage does not change until Confirm is tapped.
3. Say "the data room isn't open yet". Nothing is proposed.
4. Tap "We passed". The deal leaves Pipeline, and its open actions leave Act and Home.
5. Open a client that also has an open deal. The client page lists the deal under "Also open with this client", and the client appears in both views.
6. Open a colleague's company. It says "Managed by" with the colleague's name and office, and offers no "Your move".
7. Confirm a deal's move to Closed. Punch proposes moving it to Portfolio. It stays in Pipeline under Done until Confirm is tapped.
8. Find a client whose last call was more than three months ago. Without anyone adding it, "Quarterly call" is under Your move in Portfolio and on the client page, saying how late it is. The next day there is still one, not two.
9. Recap a call with that client. The quarterly call item is gone, and the client page says when the next one is due, three months on. Check messages and email: nothing was sent to the client.

---

## 7. Portfolio news

### What it shows
- A Portfolio filter in News: "Your companies", then "Big changes at colleagues' companies", then one button "Show routine news on colleagues' companies, N".
- A line saying where it comes from and when it was last checked.
- "In the news" on each company page.

### Rules
- His companies: all news. Colleagues' companies: big changes only. Routine stories counted and behind one tap: `portfolio_news.portfolio_news()`.
- A big change is layoffs, a leadership exit, funding, an acquisition, a lawsuit or a shutdown: `portfolio_news.classify()`.
- One story from several outlets is shown once: `portfolio_news.merge()`.
- The News list around it: filters in the order All, Portfolio, the other kinds that have a story, Saved; every row New or Read; colleagues' routine stories counted and not listed: `news_feed.news_list()`. Opening a story marks it read and tapping Save keeps or removes it; each hands back one change for the caller to keep: `news_feed.open_story()`, `news_feed.toggle_saved()`. A headline is in News only once he has read it or its time on Home has ended: `news_feed.on_home()`.
- A big story at a colleague's company may offer a heads-up draft. Taylor writes and sends it himself. No colleague is alerted automatically.

### Punch still has to supply
- `read_alerts()`: the Google News alerts already arriving in Punch's inbox. No new source.
- Today those alerts cover West Coast portfolio companies only. Colleagues' news in other regions needs new alerts first, which is Taylor's decision.
- The "last checked" time.

### Done when (on the Pixel)
1. Open News > Portfolio. A story about one of Taylor's own companies shows even when it is routine.
2. A routine story about a colleague's company is not listed, and the button's count includes it. Tap the button: it appears.
3. A layoff or funding story about a colleague's company is listed under "Big changes" without tapping anything.
4. The same story from two outlets appears once, with both sources on it.
5. A big story at a colleague's company offers a heads-up draft. Check the phone: no message went to the colleague.

---

## 8. Colleagues

### What it shows
- Colleague and office, with two buttons: Draft a note, Tell Punch something.
- Their companies; Investors they know ("None noted yet." when empty, with a line on how to add one); Your notes, newest first.

### Rules
- The list and each page: `colleagues.colleague_list()`, `colleagues.colleague_page()`.
- Their companies come from the firm list by relationship manager name. A manager who is only a name on that list still gets a page, with the office left empty.
- "Knows" means a relationship on record with a source and a date. Sharing an investor is not knowing them: `colleagues.who_knows()`.
- The firm list: one file Taylor exports himself, three columns only, held by Punch only, with its source and date: `tools.firm_list_import.import_firm_list()`.

### Punch still has to supply
- Saving a note when Taylor tells Punch something about a colleague.
- "Draft a note" is Punch's writing. No module drafts it.
- Colleagues are matched by name. Two colleagues with the same name would need an id from Punch.

### Done when (on the Pixel)
1. Open a colleague who manages companies on the firm list. Their companies are listed and each opens its page.
2. Tell Punch "Dana knows the partners at Longshore." Reopen the page: Longshore is under Investors she knows, with today's date and the source.
3. Open a colleague with no notes and no investors. The page says so plainly and has no empty headings.
4. Before the firm list is imported, the import asks Taylor to confirm that work allows it. Answer no: nothing is imported.

---

## 9. Investor page

Not in the queue's list for this part; added because every funded company, deal and client page links to it.

### What it shows
- Name, one line on what they invest in, Punch's one-line note.
- Who you know there (or "No one yet." with "Ask Punch for a way in"); In our portfolio, each company with "Yours" or its manager and office; Colleagues who know them; Recent deals.

### Rules
- All four lists, their order, and which sections are left off when empty: `investor_page.investor_page()`.
- Only people he has been in contact with are listed. Others on record are counted.
- Recent deals: the last 180 days, five at most, lead rounds marked.

### Punch still has to supply
- Funding records that name their investors. Without that, Recent deals stays empty.
- The investor's one-line note. Nothing here counts deals to write it.

### Done when (on the Pixel)
1. Open an investor where Taylor has a contact. The contact is listed with the date of the last contact.
2. Open an investor where he knows no one. It says "No one yet." and offers "Ask Punch for a way in". Tapping it opens the chat with Punch; nothing is sent to anyone else.
3. "In our portfolio" lists only companies this investor backs, each marked "Yours" or with the manager's name.
4. Open an investor with no colleagues on record. There is no "Colleagues who know them" heading.

---

## Gaps: in the prototype, with no module behind them
Each needs a decision or a queue item before Punch builds it. None is covered by the tests above.
- **The Pipeline, Portfolio and deal page replies.** The Kotlin drafts expect them (see `DATA_SHAPES.md`, "For the Kotlin drafts"); only the rules exist in Python.
- **The Trello connection itself.** The rules exist (`trello_pipeline.py`), on made-up lists. Reading the real board and moving a card are not built here: the connection is Taylor's and Punch's to set up on the Mac, and a card move is a new kind of write for Taylor to approve.
- **"Add to tasks"** and **"Tell Punch something"** are the existing capture path; see part 2 for quick add and chat.
- **Suggested, under Act.** Waiting for `suggestions.py`.
