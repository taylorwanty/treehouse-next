# Mounting guide

Where each piece in this repository would go in treehouse-dashboard's `api.py`, as a proposed change for Punch to read. Written Dec 24, 2026.

**Status: a proposal. Nothing is mounted, and nothing in treehouse-dashboard was changed.** The pieces are written and logic-tested here with made-up data. This guide was written against `api.py` as it stood on Dec 18 (commit `e20582c`); 2.4.36 to 2.4.40 were not seen, so every place named below has to be found again in the current file before anything is added. Every route and switch name marked proposed is a suggestion, not something that exists.

Read `HANDOFF_FOR_PUNCH.md` first for the order to bring pieces in, and `BOUNDARY.md` for what the side checks can and cannot see.

## How the Dec 18 `api.py` mounts a route
These are facts read from the Dec 18 file, and the pattern every proposal below follows.

- Hermes imports `api.py` by path. Everything is mounted inside `if root.name == '.hermes' and root.is_absolute():`, and the code is imported from the private package `_punch_briefing_dashboard_release` (the `release/` folder). A new piece goes into `release/` and is imported the same way. No module here imports another, so each can be copied alone.
- Each feature is a small file with a `create_router(...)` factory that takes `features` and its readers as arguments, and `api.py` adds it with `router.include_router(...)`. `release/home_priorities.py` is the shortest full example.
- Routes are served under `/api/plugins/punch-briefing`, and every owner route begins `/owner/`. Personal routes begin `/owner/personal/`. A route checks its exact path and refuses a query string, so a scope, a day or an id goes in the path.
- **The owner check** is `_owner_session(request)` from `release/owner_projection.py`, tested first; anyone else gets `_owner_denied(request, _reply)`. A route that changes something also requires `_owner_write_origin_ok(request)`. Every function here that reads Taylor's data takes `authorize`: pass `lambda: _owner_session(request) is True`, so the check is made again at the moment of the read.
- **Switches** are read on every request by `owner_features()` from `state/punch-briefing/owner-readers.json`. A missing or unreadable file, or any value but `true`, is off. `owner_features()` only returns the keys in its own fixed list, so a new switch does nothing until its name is added to that list. A piece whose switch is off answers as `release/pipeline_serving.py` does (404), before any reader is called.
- A reader that fails answers "unavailable" with no detail from the provider, as `release/home_priorities.py` does. Nothing is cached or filled in from another source.
- The route is added to a mounted-routes test with made-up fixtures, as `tests/test_api_owner_routes_mounted.py` does: the owner gets an answer, anyone else is denied, and the switch off gives nothing.

### The shape of one proposed mount
A sketch, not tested code. `work_rhythm.py` is used because it is small.

```python
# release/next_work_rhythm.py (proposed)
from fastapi import APIRouter, Request
from . import work_rhythm            # the module copied from treehouse-next, unchanged

ROUTE = '/owner/next/work-rhythm/{day}'
SWITCH = 'next_work_rhythm_enabled'  # must also be added to the key list in owner_features()

def create_router(*, features, read_activity):
    from .owner_projection import _owner_denied, _owner_session, _reply
    router = APIRouter()

    @router.get(ROUTE, include_in_schema=False)
    def page(request: Request, day: str):
        if not _owner_session(request):
            return _owner_denied(request, _reply)
        if features().get(SWITCH) is not True:
            return _reply(404)
        try:
            body = work_rhythm.work_rhythm(authorize=lambda: _owner_session(request) is True,
                                           read_activity=read_activity, day=day)
        except Exception:
            return _reply(503)
        return _reply(200, body)

    return router

# api.py, at place E (proposed):
#   router.include_router(create_work_rhythm_router(features=owner_features, read_activity=...))
```
The exact-path check the Dec 18 routes make (`request.scope.get('raw_path')`) is left out of the sketch and belongs in the real route.

## Places in the Dec 18 `api.py`
Each place is one line of the Dec 18 file, quoted exactly so it can be searched for. "After" means the new `include_router` call would follow that statement.

| Place | For | The line in `api.py` | Why here |
|---|---|---|---|
| A | Company records | `router.include_router(create_vault_router(features=owner_features, snapshot=audited_vault))` | `vault_snapshot`, `audited_vault` and `read_professional(lane)` are defined just above this line, so a reader for companies, investors, contacts, prospects or the portfolio can be built from them here. |
| B | Tasks and the Trello board | `router.include_router(create_home_priorities_router(features=owner_features, read_tasks=list_tasks,` | `list_tasks`, the Trello providers and `owner_trello_enabled` are already in scope here. Deals, client items and board lists would be read the same way, after the owner is admitted and that switch is on. |
| C | The Briefing | `read_briefing=lambda: open_owner_briefing(root), execute_trello_action=action_executor))` | This is where the owner's Briefing reader is handed to `create_owner_router`, which serves `/owner/briefing`. That route stays as it is. |
| D | Caesar's pieces | `router.include_router(create_personal_home_router(**personal_sources(root, Path(__file__).parent)))` | The only place personal readers are bound. Caesar's reviewed readers are loaded by `release/personal_bindings.py`, and a store's location comes only from `state/punch-briefing/personal-adapters.json`; with no entry there the route answers 503. |
| E | Home and shared pages | `router.include_router(create_your_day_router(lambda: owner_features() | (personal_features() if personal else {}), list_tasks, read_personal_tasks=read_personal_tasks))` | The one Dec 18 route that is given both sets of switches, so it is the model for a page that can show either side. |
| F | News and Saved | `router.include_router(channels_router)` | `channels_router` already serves the channels and `/owner/saved`, from `saved_path`. |
| G | Meetings | `router.include_router(create_meeting_prep_router(` | The verified meeting handoff and `resolve_meeting_ids` are in scope here. |
| H | Search | `router.include_router(create_search_router(features=owner_features, snapshot=audited_vault,` | The existing universal search at `/owner/search`. |
| Q | Quick add and chat | `router.include_router(create_quick_add_router(owner_features, Capture(` | The existing quick add at `/owner/tasks/quick-add`. |

## Proposed routes
Every new route here starts `/owner/next/` (Punch-side and shared) or `/owner/personal/next/` (Caesar-side), so none can collide with a route the Dec 18 app already serves. Punch renames them when mounting. The only routes named below that already exist are the two habit routes, which are reused. In the tables: "Route" is the method, the proposed path and the function it calls; "No route of its own" lists the functions that are called from inside a route or by other code and are not served by themselves; "Readers" are the callbacks the piece takes, and who writes them.

### Punch-side pieces
Mounted with `owner_features` and Punch's readers. No personal reader is in scope at any of these places.

| Piece | Side | Place | Route | No route of its own | Switch | Readers | Notes and gates |
|---|---|---|---|---|---|---|---|
| `briefing_sections.py` | Punch | C | GET `/owner/next/briefing/{day}` → `briefing_sections.briefing()`<br>POST `/owner/next/briefing/{day}/read` → `briefing_sections.open_briefing()` | None | `next_briefing_sections_enabled` | `read_briefing` (Punch) | Also needs `owner_briefing_enabled`, as the existing Briefing does. On Dec 18 `open_owner_briefing(root)` returns the Briefing as text; `read_briefing` needs its funded companies and stories as separate records, which is new work. The POST saves the read mark it is handed, so it waits on somewhere to keep that. |
| `portfolio_news.py` | Punch | A | GET `/owner/next/portfolio-news` → `portfolio_news.portfolio_news()` | `portfolio_news.classify()`, `portfolio_news.merge()` | `next_portfolio_news_enabled` | `read_alerts`, `read_portfolio` (Punch) | `read_portfolio` can come from `read_professional('portfolio')`, which the prospects route already uses. `read_alerts` has no source on Dec 18. |
| `prospects_auto.py` | Punch | A | GET `/owner/next/prospects/{view}` → `prospects_auto.prospects_view()`<br>POST `/owner/next/prospects/propose` → `prospects_auto.propose_adds()` | `prospects_auto.stage_key()`, `prospects_auto.fit()`, `prospects_auto.add_by_hand()`, `prospects_auto.remove()` | `next_prospects_auto_enabled` | `read_clients`, `read_fundings`, `read_prospects`, `read_removed` (Punch) | A prospects route already exists (`professional_vault.create_prospect_router`, with `briefing_reader`). Bring the rules into that one or replace it; do not serve two prospect lists. The three small lists (added, removed, clients) have nowhere to live yet. |
| `intro_paths.py` | Punch | A | GET `/owner/next/companies/{company_id}/paths` → `intro_paths.rank_paths()` | None | `next_intro_paths_enabled` | None | It takes records, not readers: the route gathers the company, contacts, colleagues and portfolio rows from the vault snapshot and hands them in. |
| `investor_page.py` | Punch | A | GET `/owner/next/investors/{investor_id}` → `investor_page.investor_page()` | None | `next_investor_page_enabled` | `read_colleagues`, `read_contacts`, `read_fundings`, `read_investor`, `read_portfolio` (Punch) | The `firms` lane (`vc_firms`) already serves investors at `/owner/company-intelligence/vc-firms/v1`. If that page can carry these rows, add them there. |
| `colleagues.py` | Punch | A | GET `/owner/next/colleagues` → `colleagues.colleague_list()`<br>GET `/owner/next/colleagues/{colleague_id}` → `colleagues.colleague_page()` | `colleagues.relationship_manager()`, `colleagues.who_knows()` | `next_colleagues_enabled` | `read_colleagues`, `read_portfolio` (Punch) | `relationship_manager()` and `who_knows()` are called by the company and investor routes with the same readers; they need no route of their own. |
| `client_items.py` | Punch | B | GET `/owner/next/clients/{company_id}/items` → `client_items.client_items()`<br>GET `/owner/next/actions/{view}` → `client_items.open_actions()`<br>GET `/owner/next/needs-you` → `client_items.needs_you()` | `client_items.complete()` | `next_client_items_enabled` | `read_actions`, `read_items` (Punch) | `complete()` hands back a change; marking an action done needs a writer and a POST, and neither exists. |
| `client_cadence.py` | Punch | B | GET `/owner/next/clients/cadence` → `client_cadence.cadence()` | `client_cadence.add_months()`, `client_cadence.key_for()` | `next_client_cadence_enabled` | `read_clients`, `read_items` (Punch) | The items it hands back are for the caller to save; until there is a store for items, serve them read-only. |
| `deal_stage.py` | Punch | B | No route | `deal_stage.propose_stage()`, `deal_stage.propose_portfolio()`, `deal_stage.whose_move()`, `deal_stage.group_for_view()` | None | None | Pure rules with no reader and no owner check of their own. They are called inside the pipeline routes, which sit behind the owner check. |
| `pipeline_move.py` | Punch | B | GET `/owner/next/companies/{company_id}/pipeline-move` → `pipeline_move.move_state()`<br>POST `/owner/next/companies/{company_id}/pipeline-move/propose` → `pipeline_move.propose_move()`<br>POST `/owner/next/companies/{company_id}/pipeline-move/confirm` → `pipeline_move.confirm_move()` | None | `next_pipeline_move_enabled` | `read_items` (Punch) | The confirm route saves one deal, so it waits on where a new deal is kept. |
| `trello_pipeline.py` | Punch | B | GET `/owner/next/pipeline/board` → `trello_pipeline.board_deals()`<br>GET `/owner/next/pipeline/board/stages` → `trello_pipeline.stage_map()`<br>GET `/owner/next/pipeline/board/out-of-step` → `trello_pipeline.out_of_step()`<br>POST `/owner/next/pipeline/board/propose` → `trello_pipeline.propose_card_move()`<br>POST `/owner/next/pipeline/board/confirm` → `trello_pipeline.confirm_card_move()` | None | `next_trello_pipeline_enabled` | `read_cards`, `read_deals`, `read_lists` (Punch) | Also needs `owner_trello_enabled`. **Gate:** reading a second board is Taylor's and Punch's to set up on the Mac; this piece only takes readers. A confirmed move is handed back as one change: carrying it out would go through the existing `TrelloActionExecutor`, which is a change to review on its own. |
| `meeting_prep.py` | Punch | G | GET `/owner/next/meeting-prep/{meeting_id}` → `meeting_prep.prepare()` | `meeting_prep.pick_topics()` | `next_meeting_prep_page_enabled` | `read_meeting` (Punch) | Also needs `meeting_prep_enabled`. `/owner/meeting-prep` stays. `read_meeting` would be built on `read_verified_handoff`. |
| `outreach_followup.py` | Punch | A | GET `/owner/next/outreach` → `outreach_followup.outreach_list()`<br>POST `/owner/next/outreach/{id}/sent` → `outreach_followup.mark_sent()`<br>POST `/owner/next/outreach/{id}/replied` → `outreach_followup.mark_replied()`<br>POST `/owner/next/outreach/{id}/let-go` → `outreach_followup.let_go()`<br>POST `/owner/next/outreach/{id}/nudge` → `outreach_followup.propose_nudge()` | None | `next_outreach_enabled` | `read_outreach` (Punch) | Nothing is sent by any of these. The four POSTs each hand back one change and wait on a store for drafts and sent marks. |
| `trip_people.py` | Punch | A | POST `/owner/next/trips/people` → `trip_people.people_to_see()` | `trip_people.for_caesar()` | `next_trip_people_enabled` | `read_colleagues`, `read_contacts`, `read_outreach`, `read_prospects` (Punch) | `for_caesar()` is not mounted. Whether a work trip's city and dates may show on the personal side is Taylor's to decide first. |
| `work_rhythm.py` | Punch | E | GET `/owner/next/work-rhythm/{day}` → `work_rhythm.work_rhythm()` | None | `next_work_rhythm_enabled` | `read_activity` (Punch) | Work side only, although it sits with the Home pages: bind it with `owner_features` alone. |
| `tools/firm_list_import.py` | Punch | Not mounted | No route | `tools.firm_list_import.import_firm_list()` | None | None | Not mounted. A one-time tool Punch runs on the Mac on a file Taylor exported himself. **Gate, Taylor each time:** `work_allows` is his word at the time of the import. |

### Caesar-side pieces
All at place D. Punch writes the route with made-up fixtures and never sees the real records. Caesar binds the reader in `release/personal_bindings.py`. The switch is a key in `state/punch-briefing/personal-adapters.json`: no key, no binding, and the route answers 503. Key names other than `habits_ledger` are proposed.

| Piece | Side | Place | Route | No route of its own | Switch | Readers | Notes and gates |
|---|---|---|---|---|---|---|---|
| `daily_habits.py` | Caesar | D | GET `/owner/personal/habits/today` → `daily_habits.habits_today()`<br>POST `/owner/personal/habits/checkin` → `daily_habits.tap_habit()`<br>POST `/owner/personal/next/workouts` → `daily_habits.log_workout()` | `daily_habits.week_start()` | `habits_ledger` | `read_checkins` (Caesar) | The two habit routes exist on Dec 18 (`release/personal_home.py`). Use them; do not add a second pair. The check-in POST has no writer on Dec 18 and answers 503, and it stays that way until habit logging is fixed in 2.4.41. |
| `whoop_csv.py` | Caesar | D | POST `/owner/personal/next/health/file` → `whoop_csv.read_whoop_file()` | None | `health_rows` | `read_file` (Caesar) | **Gate:** keeping the rows is new health storage, for Taylor to approve. Until then there is nothing to mount. The file is one Taylor downloads himself; no connection is made. |
| `health_day.py` | Caesar | D | GET `/owner/personal/next/health/today` → `health_day.health_today()` | None | `health_rows` | `read_days` (Caesar) | Reads the rows `whoop_csv.py` hands back. The same gate. |
| `class_suggestion.py` | Caesar | D | GET `/owner/personal/next/health/class` → `class_suggestion.class_suggestion()`<br>POST `/owner/personal/next/health/class/{class_id}/view` → `class_suggestion.view_class()`<br>POST `/owner/personal/next/health/class/decline` → `class_suggestion.decline()` | None | `class_day` | `read_day` (Caesar) | No source of class times exists on Dec 18. With no reader for them this piece suggests nothing. |
| `family_notes.py` | Caesar | D | GET `/owner/personal/next/family` → `family_notes.family_page()`<br>GET `/owner/personal/next/family/{person_id}` → `family_notes.person_page()`<br>POST `/owner/personal/next/family/{person_id}/gift` → `family_notes.pick_gift()` | `family_notes.next_birthday()`, `family_notes.gift_ideas()` | `family_people` | `read_people` (Caesar) | Buys nothing. Waits on Caesar's storage for people. |
| `points_perks.py` | Caesar | D | GET `/owner/personal/next/points` → `points_perks.points_perks()` | `points_perks.credit_state()`, `points_perks.reminder_due()`, `points_perks.compare()` | `points_store` | `read_balances`, `read_credits` (Caesar) | Waits on Money's separate protected storage. |
| `investment_plan.py` | Caesar | D | GET `/owner/personal/next/investment-plan` → `investment_plan.plan_state()` | `investment_plan.answer()`, `investment_plan.choose_mix()` | `investment_plan_store` | `read_answers`, `read_choice`, `read_holdings`, `read_mixes`, `read_opinions` (Caesar) | Do not mount before Money's storage exists and Taylor has confirmed the six questions. Saving an answer or a choice needs a writer. |
| `money_overview.py` | Caesar | D | GET `/owner/personal/next/money` → `money_overview.money_overview()`<br>POST `/owner/personal/next/money/connections/propose` → `money_overview.propose_connection()`<br>POST `/owner/personal/next/money/connections/confirm` → `money_overview.confirm_connection()` | `money_overview.summary_for_model()` | `money_summaries` | `read_money` (Caesar) | **Gate, Taylor each time:** each account's connection, and Money's storage. `summary_for_model()` is never served to the phone; it is what Caesar's own code may hand a model. |

### Pieces that serve both sides
One call serves one side, or a scope that names which. The work reader is Punch's and the personal reader is Caesar's, bound separately; neither is handed the other's records. A piece with only the work switch on shows work rows and nothing else.

| Piece | Side | Place | Route | No route of its own | Switch | Readers | Notes and gates |
|---|---|---|---|---|---|---|---|
| `home_select.py` | both | E | GET `/owner/next/home/{scope}` → `home_select.select_home()` | `home_select.band()`, `home_select.pick_headline()` | `next_home_select_enabled` | `read_cards` (Punch for work, Caesar for personal) | `read_cards` gives kinds and sides only. `/owner/your-day` and `/owner/home-priorities` stay until this replaces them; do not show two Homes. |
| `resurface.py` | both | E | GET `/owner/next/home/returning/{side}` → `resurface.resurface()` | None | `next_resurface_enabled` | `read_items` (Punch for work, Caesar for personal) | Its result feeds `select_home()` as `returning`; it could be called inside that route instead of having its own. |
| `calendar_week.py` | both | E | GET `/owner/next/calendar/week/{scope}` → `calendar_week.calendar_week()` | `calendar_week.open_times()` | `next_calendar_week_enabled` | `read_personal`, `read_work` (Punch for work, Caesar for personal) | Beside `create_dynamic_home_calendar_router(reader=read_dynamic_home_day)`. Open question from the handoff: how the phone gets Caesar's calendar without it passing through Punch's reader. |
| `capture_route.py` | both | Q | POST `/owner/next/capture/route` → `capture_route.route()` | `capture_route.where()`, `capture_route.pick()`, `capture_route.for_agent()` | `next_capture_route_enabled` | None | The Dec 18 phone has `CaptureRouting.kt`. Decide whether the rule lives on the phone or here; do not run two. |
| `attachments.py` | both | Q | GET `/owner/next/chat/attach/{scope}/{agent}` → `attachments.attach_options()`<br>POST `/owner/next/chat/attach/plan` → `attachments.plan_attachment()` | None | `next_attachments_enabled` | `read_session` (Punch for work, Caesar for personal) | Decides only; uploads nothing. BUG-11: attachments are gated in the shared gateway, and that needs its own proposal to Taylor first. |
| `news_feed.py` | both | F | GET `/owner/next/news/{scope}` → `news_feed.news_list()`<br>POST `/owner/next/news/{scope}/{story_id}/open` → `news_feed.open_story()`<br>POST `/owner/next/news/{scope}/{story_id}/saved` → `news_feed.toggle_saved()` | `news_feed.on_home()` | `next_news_feed_enabled` | `read_stories` (Punch for work, Caesar for personal) | Saved already exists at `/owner/saved`: map a saved change onto that queue, and do not add a second one. 2.4.41 ships News first; if it already has filters and Read, keep only the rules. |
| `offline_states.py` | both | Not mounted | No route | `offline_states.on_tap()`, `offline_states.state_of()`, `offline_states.refresh_line()`, `offline_states.queue_view()`, `offline_states.reconnect_plan()`, `offline_states.after_attempt()` | None | `read_queue` (Punch for work, Caesar for personal) | Not mounted. It describes what the phone does while the Mac cannot be reached, so the rule is copied into Kotlin. |
| `projects.py` | both | E | GET `/owner/next/projects/{side}` → `projects.list_projects()`<br>GET `/owner/next/projects/{side}/{project_id}` → `projects.project_page()`<br>POST `/owner/next/projects/{side}/{project_id}/chats` → `projects.new_chat()`<br>POST `/owner/next/projects/{side}/{project_id}/pick-up` → `projects.pick_up()` | None | `next_projects_enabled` | `read_chats`, `read_projects` (Punch for work, Caesar for personal) | First check whether Hermes's own Projects feature can group chats; if it can, use that. |
| `search_index.py` | both | H | POST `/owner/next/search/{side}` → `search_index.find_new()` | `search_index.normalize()`, `search_index.in_scope()`, `search_index.rank()`, `search_index.one_list()` | `next_search_index_enabled` | `read_records` (Punch for work, Caesar for personal) | Better as extra rows inside the existing `/owner/search` than as a route of its own; `one_list()` is the merge. Personal rows never come through Punch's reader. |
| `status_pages.py` | both | E | GET `/owner/next/status/connections` → `status_pages.connections()`<br>GET `/owner/next/status/routines` → `status_pages.routines()`<br>GET `/owner/next/status/usage` → `status_pages.usage()` | None | `next_status_pages_enabled` | `read_connections`, `read_routines`, `read_usage` (Punch for work, Caesar for personal) | View only. Screens for routines and usage may already exist from the original fork; if so use those. |
| `suggestions.py` | both | E | GET `/owner/next/suggestions/{side}` → `suggestions.todays_suggestions()`<br>GET `/owner/next/suggestions/{side}/later` → `suggestions.later_list()` | `suggestions.missing()`, `suggestions.respond()` | `next_suggestions_enabled` | `read_suggestions` (Punch for work, Caesar for personal) | `respond()` hands back a change; it needs a writer before it gets a POST. |
| `trip_plan.py` | both | E | POST `/owner/next/trips/{side}/plan` → `trip_plan.start_plan()`<br>GET `/owner/next/trips/{side}/debrief` → `trip_plan.debrief_due()`<br>POST `/owner/next/trips/{side}/lessons` → `trip_plan.lessons_from_debrief()` | `trip_plan.mentions_trip()`, `trip_plan.find_existing()`, `trip_plan.pick_lessons()`, `trip_plan.steps_left()`, `trip_plan.mark_step()`, `trip_plan.step_links()`, `trip_plan.price_shown()` | `next_trip_plan_enabled` | `read_lessons`, `read_trips` (Punch for work, Caesar for personal) | Books nothing. Waits on storage for trips and lessons. |
| `tools/headline_check.py` | both | Not mounted | No route | `tools.headline_check.words()`, `tools.headline_check.same_story()`, `tools.headline_check.happened()`, `tools.headline_check.slots()`, `tools.headline_check.due()`, `tools.headline_check.check()` | None | `read_feed` (Punch for work, Caesar for personal) | Not mounted. It would run as a routine twice a day and it does not fetch. **Gate:** reading three front pages is a new connection for Taylor to approve. |

## Rules that hold for every mount
- A POST is listed only where the function hands back a change. None of those changes is saved by the piece itself. Where the notes say it waits on a store or a writer, mount the GET alone and leave the POST unmounted or answering 503, as the Dec 18 habit check-in does.
- Nothing here sends, books, buys or trades, and no route proposed here should. A result with `needs_confirmation: True` is saved only after Taylor confirms on the phone; one with `needs_taylor: True` is his own step.
- A work-side route is given only Punch's readers and a Caesar-side route only Caesar's. A shared route is given one reader per side. No route hands personal records to a work-side function or the reverse; the pieces refuse a marked record, but they cannot see an unmarked one (`BOUNDARY.md`).
- Do not bypass the owner check, a switch, or the corporate-access limits to make a piece show up. If a gate blocks a mount, report it and let Taylor decide.
- No new connection, credential, account or storage location without Taylor's approval. The notes mark every piece that waits on one.
- Report each piece with the four labels kept apart: agent-reported, staged (on the Mac, switch off), switched on, and seen by Taylor on his Pixel.

## What this guide could not check
- Whether any place above still exists in 2.4.40, or whether a route proposed here has since been built another way.
- Whether `_owner_session`, `_owner_denied`, `_reply` and `_owner_write_origin_ok` are still the names of the owner check. On Dec 18 they are private to `release/owner_projection.py` and other routers import them from there.
- What any reader would really be built from. Where the notes name a Dec 18 function as a likely source, that is a starting point, not a finding.
