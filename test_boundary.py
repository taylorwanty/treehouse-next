"""Boundary review, Dec 24, 2026. See BOUNDARY.md.

Three things are held here, across every module in the repository:
1. A work-side (Punch) module refuses a record marked personal, and a
   personal-side (Caesar) module refuses a record marked work.
2. A module that serves both sides keeps them apart: a call for one side never
   returns, or hands on, the other side's records.
3. Nothing sends, books, buys or trades: no module can reach outside itself,
   no function takes a callback that could write or send, and everything that
   proposes an outside step waits for Taylor.

Made-up records only. A record's side is what its 'side' field says; a record
with no 'side' is taken as belonging to the module that was handed it.
"""
import ast
import builtins
import importlib
import inspect
from pathlib import Path
from unittest import TestCase

YES = lambda: True
HERE = Path(__file__).resolve().parent
TODAY = '2026-12-24'
NOW = '2026-12-24T13:00'
PERSONAL, WORK = dict(side='personal'), dict(side='work')


def module_files():
    files = [p for folder in (HERE, HERE / 'tools') for p in sorted(folder.glob('*.py'))]
    return [p for p in files if not p.name.startswith('test_') and p.name != '__init__.py']


def module_name(path):
    return ('tools.' if path.parent.name == 'tools' else '') + path.stem


def side_of(path):
    """Every module says whose it is in the first line of its docstring."""
    first = (ast.get_docstring(ast.parse(path.read_text())) or '').split('\n')[0]
    if not first.startswith('Unmounted '):
        return None
    if first.startswith('Unmounted Punch '):
        return 'work'
    if first.startswith('Unmounted Caesar '):
        return 'personal'
    return 'both'


def walk(value):
    """Every key and every plain value inside a result."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from walk(v)
    elif isinstance(value, (list, tuple, set)):
        for v in value:
            yield from walk(v)
    else:
        yield value


# ---------------------------------------------------------------- 1. one-side modules

def with_mark(record, marks, slot):
    return dict(record, **marks.get(slot, {}))


def client_calls(marks):
    import client_items as m
    items = [with_mark(dict(id='i1', company_id='c1', kind='deal', title='Venture loan', move='you',
                            stage='intro_call'), marks, 'item')]
    actions = [with_mark(dict(id='a1', item_id='i1', company_id='c1', title='Send the list', due=TODAY,
                              done_at=None), marks, 'action')]
    readers = dict(authorize=YES, read_items=lambda: list(items))
    both = dict(readers, read_actions=lambda: list(actions))
    return [lambda: m.client_items(company_id='c1', **both),
            lambda: m.open_actions(view='home', today=TODAY, **both),
            lambda: m.needs_you(**readers),
            lambda: m.complete(actions, 'a1', at=NOW)], ('item', 'action')


def intro_calls(marks):
    import intro_paths as m
    company = with_mark(dict(investors=[with_mark(dict(id='v1', name='Tidewater Capital', role='lead'),
                                                  marks, 'investor')]), marks, 'company')
    contacts = [with_mark(dict(name='Sam Reyes', investor_id='v1', last_contact='2026-11-02', source='Taylor'),
                          marks, 'contact')]
    team = [with_mark(dict(name='Dana Whitfield', office='Boston office',
                           knows=[with_mark(dict(investor_id='v1', source='note', as_of='2026-10-14'),
                                            marks, 'knows')]), marks, 'colleague')]
    port = [with_mark(dict(name='Orbit Labs', investor_id='v1', manager='Raj Mehta', source='firm list',
                           as_of='2026-12-01'), marks, 'portfolio')]
    return [lambda: m.rank_paths(authorize=YES, company=company, contacts=contacts, colleagues=team,
                                 portfolio=port)], ('company', 'investor', 'contact', 'colleague', 'knows',
                                                    'portfolio')


def deal_calls(marks):
    import deal_stage as m
    deals = [with_mark(dict(id='d1', stage='intro_call', flag='active'), marks, 'deal')]
    return [lambda: m.group_for_view(deals), lambda: m.propose_portfolio(deals[0])], ('deal',)


def news_calls(marks):
    import portfolio_news as m
    port = [with_mark(dict(id='orbit', name='Orbit Labs', manager='Dana Whitfield'), marks, 'company')]
    alerts = [with_mark(dict(id='n1', company_id='orbit', title='Orbit Labs opens an office', source='Example Wire',
                             url=None, at='2026-12-24T06:00'), marks, 'alert')]
    return [lambda: m.portfolio_news(authorize=YES, read_alerts=lambda: list(alerts),
                                     read_portfolio=lambda: list(port)),
            lambda: m.merge(alerts)], ('company', 'alert')


def prospect_calls(marks):
    import prospects_auto as m
    fundings = [with_mark(dict(id='f1', company_id='harbor', name='Harbor Robotics', stage='Series A', state='CA',
                               announced=TODAY, round='$18M Series A', source='Newsletter'), marks, 'funding')]
    prospects = [with_mark(dict(company_id='lattice', name='Lattice Forge', added_by='you', added_on='2026-12-20'),
                           marks, 'prospect')]
    readers = dict(authorize=YES, read_fundings=lambda: list(fundings), read_prospects=lambda: list(prospects))
    return [lambda: m.propose_adds(read_removed=lambda: [], read_clients=lambda: [], today=TODAY, **readers),
            lambda: m.prospects_view(today=TODAY, view='prospects', **readers),
            lambda: m.prospects_view(today=TODAY, view='all', **readers),
            lambda: m.fit(fundings[0]),
            lambda: m.add_by_hand(prospects, 'quarry', name='Quarry Data', today=TODAY),
            lambda: m.remove(prospects, 'lattice', at=NOW)], ('funding', 'prospect')


def investor_calls(marks):
    import investor_page as m
    firm = with_mark(dict(id='v1', name='Tidewater Ventures', about='Hardware.', note=None), marks, 'investor')
    contacts = [with_mark(dict(id='devon', name='Devon Clarke', investor_id='v1', last_contact='2026-09-12',
                               source='Email'), marks, 'contact')]
    team = [with_mark(dict(name='Dana Whitfield', office='Boston office',
                           knows=[with_mark(dict(investor_id='v1', investor='Tidewater Ventures', source='note',
                                                 as_of='2026-10-14'), marks, 'knows')]), marks, 'colleague')]
    port = [with_mark(dict(name='Northwind Bio', investor_id='v1', manager='Dana Whitfield', source='firm list',
                           as_of='2026-12-01'), marks, 'portfolio')]
    fundings = [with_mark(dict(id='f1', company_id='harbor', name='Harbor Robotics', round='$18M Series A',
                               announced=TODAY, source='Newsletter',
                               investors=[with_mark(dict(id='v1', name='Tidewater Ventures', role='lead'),
                                                    marks, 'backer')]), marks, 'funding')]
    return [lambda: m.investor_page(authorize=YES, read_investor=lambda i: firm, read_contacts=lambda: list(contacts),
                                    read_colleagues=lambda: list(team), read_portfolio=lambda: list(port),
                                    read_fundings=lambda: list(fundings), investor_id='v1', today=TODAY)], \
        ('investor', 'contact', 'colleague', 'knows', 'portfolio', 'funding', 'backer')


def colleague_calls(marks):
    import colleagues as m
    team = [with_mark(dict(name='Dana Whitfield', office='Boston office',
                           knows=[with_mark(dict(investor_id='v1', investor='Tidewater Capital', source='note',
                                                 as_of='2026-10-14'), marks, 'knows')],
                           notes=[with_mark(dict(id='n1', on='2026-10-14', text='Knows the partners.'),
                                            marks, 'note')]), marks, 'colleague')]
    port = [with_mark(dict(name='Orbit Labs', manager='Dana Whitfield', source='firm list', as_of='2026-12-01'),
                      marks, 'portfolio')]
    readers = dict(authorize=YES, read_colleagues=lambda: list(team), read_portfolio=lambda: list(port))
    return [lambda: m.colleague_list(**readers),
            lambda: m.colleague_page(colleague_id='dana-whitfield', **readers),
            lambda: m.relationship_manager(company='Orbit Labs', **readers),
            lambda: m.who_knows(investor_id='v1', **readers)], ('colleague', 'knows', 'note', 'portfolio')


def rhythm_calls(marks):
    import work_rhythm as m
    activity = with_mark(dict(
        briefing=dict(published=True, read=True),
        reach_outs=[with_mark(dict(id='o1', sent_on=TODAY, sent=True), marks, 'reach_out')],
        meetings=[with_mark(dict(id='m1', on=TODAY, held=True, recapped=True), marks, 'meeting')],
        moves=[with_mark(dict(id='d1', whose='you', cleared=False), marks, 'move')]), marks, 'activity')
    return [lambda: m.work_rhythm(authorize=YES, read_activity=lambda d: activity, day=TODAY)], \
        ('activity', 'reach_out', 'meeting', 'move')


def prep_calls(marks):
    import meeting_prep as m
    meeting = with_mark(dict(
        id='m1', side='work', about='deal:vela', goal='Find out when the data room opens',
        commitments=[with_mark(dict(id='c1', owner='you', made_on='2026-12-20', text='Send two references',
                                    source='recap'), marks, 'commitment')],
        bring_up=[with_mark(dict(id='b1', text='When will the data room open?'), marks, 'bring_up')],
        topics=[with_mark(dict(id='t1', question='Does the rate hold change your timing?', as_of=TODAY,
                               source='Wall Street Journal', fits='They are timing a round'), marks, 'topic')],
        last=[]), marks, 'meeting')
    return [lambda: m.prepare(authorize=YES, read_meeting=lambda i: meeting, meeting_id='m1', today=TODAY),
            lambda: m.pick_topics(meeting['topics'], today=TODAY)], ('meeting', 'commitment', 'bring_up', 'topic')


def outreach_calls(marks):
    import outreach_followup as m
    rows = [with_mark(dict(id='o1', side='work', person='ana', channel='email', state='draft', drafted_by='punch',
                           sent_on=None), marks, 'draft'),
            with_mark(dict(id='o2', side='work', person='priya', channel='linkedin', state='sent', drafted_by=None,
                           sent_on='2026-12-21'), marks, 'sent')]
    readers = dict(authorize=YES, read_outreach=lambda: list(rows), today=TODAY)
    return [lambda: m.outreach_list(**readers), lambda: m.mark_sent(id='o1', **readers),
            lambda: m.mark_replied(id='o2', **readers), lambda: m.let_go(id='o2', **readers),
            lambda: m.propose_nudge(id='o2', **readers)], ('draft', 'sent')


def family_calls(marks):
    import family_notes as m
    people = [with_mark(dict(
        id='p1', side='personal', name='Theo', relation='nephew', birthday='2019-01-16',
        ideas=[with_mark(dict(id='g1', name='Wooden train set', about_cents=4500, why='He likes trains',
                              noted_on='2026-12-01'), marks, 'idea')],
        given=[with_mark(dict(on='2025-12-25', occasion='holiday', name='Picture book'), marks, 'given')],
        notes=[with_mark(dict(id='n1', on='2026-11-30', text='Started school.'), marks, 'note')],
        last_contact='2026-12-01', last_contact_how='called', keep_in_touch_days=30), marks, 'person')]
    readers = dict(authorize=YES, read_people=lambda: list(people), today=TODAY)
    return [lambda: m.family_page(**readers), lambda: m.person_page(person_id='p1', **readers),
            lambda: m.pick_gift(person_id='p1', idea_id='g1', **readers),
            lambda: m.gift_ideas(people[0], TODAY)], ('person', 'idea', 'given', 'note')


MIXES = [dict(id='steady', name='Steadier', shares=dict(us_large=50, bonds=45, cash=5), gives_up='Less growth.'),
         dict(id='growth', name='Growth', shares=dict(us_large=85, bonds=10, cash=5), gives_up='Bigger drops.')]


def plan_calls(marks):
    import investment_plan as m
    answers = dict(purpose='Freedom to stop working', horizon='More than 10 years', drop='Do nothing',
                   cash_months='6', never='Nothing comes to mind', cadence='Monthly')
    mixes = [with_mark(MIXES[0], marks, 'mix'), MIXES[1]]
    choice = with_mark(dict(mix_id='steady', chosen_on='2026-12-01'), marks, 'choice')
    holdings = [with_mark(dict(asset_class='us_large', percent=60), marks, 'holding'),
                dict(asset_class='bonds', percent=40)]
    opinions = [with_mark(dict(id='o1', kind='view', text='Favors small companies.', source='Newsletter',
                               date='2026-12-04', asset_class='us_large'), marks, 'opinion')]
    return [lambda: m.plan_state(authorize=YES, read_answers=lambda: dict(answers), read_mixes=lambda: list(mixes),
                                 read_choice=lambda: choice, read_holdings=lambda: list(holdings),
                                 read_opinions=lambda: list(opinions)),
            lambda: m.choose_mix(mixes, 'steady', on=TODAY)], ('mix', 'choice', 'holding', 'opinion')


def points_calls(marks):
    import points_perks as m
    balances = [with_mark(dict(id='b1', program='Travel card', kind='card_points', balance=84200,
                               as_of='2026-12-01', source='told'), marks, 'balance')]
    credits = [with_mark(dict(id='c1', name='Travel credit', card='Travel card', amount_cents=15000, used_cents=0,
                              ends='2026-12-31'), marks, 'credit')]
    options = [with_mark(dict(balance_id='b1', points=30000, fees_cents=1100), marks, 'option')]

    def compare():
        page = m.points_perks(authorize=YES, read_balances=lambda: [dict(balances[0], side='personal')],
                              read_credits=lambda: [], today=TODAY)
        return m.compare(60000, options, [with_mark(b, marks, 'balance') for b in page['balances']])

    return [lambda: m.points_perks(authorize=YES, read_balances=lambda: list(balances),
                                   read_credits=lambda: list(credits), today=TODAY),
            lambda: m.credit_state(credits[0], TODAY), lambda: m.reminder_due(credits[0], TODAY),
            compare], ('balance', 'credit', 'option')


def trip_people_calls(marks):
    import trip_people as m
    trip = with_mark(dict(id='sea', side='work', place='Seattle', status='idea', start=None, end=None,
                          week_of='2027-02-08'), marks, 'trip')
    contacts = [with_mark(dict(id='tess', name='Tess Nakamura', city='Seattle', company_id='pinecrest', role=None,
                               last_contact=None, source='funding list'), marks, 'contact')]
    prospects = [with_mark(dict(company_id='pinecrest', added_by='punch', added_on=TODAY), marks, 'prospect')]
    team = [with_mark(dict(name='Raj Mehta', office='Seattle office'), marks, 'colleague')]
    out = [with_mark(dict(id='o1', side='work', person='tess', channel='email', state='sent', drafted_by=None,
                          sent_on='2026-12-21'), marks, 'outreach')]
    return [lambda: m.people_to_see(authorize=YES, read_contacts=lambda: list(contacts),
                                    read_prospects=lambda: list(prospects), read_colleagues=lambda: list(team),
                                    read_outreach=lambda: list(out), trip=trip, today=TODAY),
            lambda: m.for_caesar(trip)], ('trip', 'contact', 'prospect', 'colleague', 'outreach')


def habit_calls(marks):
    import daily_habits as m
    week = with_mark(dict(
        side='personal', workout_target=3,
        checkins=[with_mark(dict(habit='reading', on=TODAY, source='manual_tap'), marks, 'checkin')],
        workouts=[with_mark(dict(id='w1', on=TODAY, kind='Yoga'), marks, 'workout')]), marks, 'week')
    readers = dict(authorize=YES, read_checkins=lambda first, last: week, today=TODAY)
    return [lambda: m.habits_today(**readers), lambda: m.tap_habit(habit='reading', **readers),
            lambda: m.log_workout(kind='Yoga', **readers)], ('week', 'checkin', 'workout')


def whoop_calls(marks):
    import whoop_csv as m
    text = ('Cycle start time,Wake onset,Recovery score %,Day Strain,Heart rate variability (ms),'
            'Asleep duration (min)\n2026-12-23 22:40:00,2026-12-24 06:30:00,74,9.6,68,425\n')
    file = with_mark(dict(side='personal', name='physiological_cycles.csv', text=text, downloaded_on=TODAY),
                     marks, 'file')
    return [lambda: m.read_whoop_file(authorize=YES, read_file=lambda: file, today=TODAY)], ('file',)


def health_calls(marks):
    import health_day as m
    rows = [with_mark(dict(day=TODAY, recovery=74, sleep_minutes=425, sleep_need_minutes=465, load=9.7,
                           hrv_ms=68, load_of=21, as_of=TODAY), marks, 'row')]
    reply = with_mark(dict(side='personal', rows=rows, wake_time='06:30'), marks, 'reply')
    return [lambda: m.health_today(authorize=YES, read_days=lambda first, last: reply, today=TODAY)], \
        ('reply', 'row')


def briefing_calls(marks):
    import briefing_sections as m
    funded = [with_mark(dict(id='f1', company_id='harbor', name='Harbor Robotics', round='$18M Series A',
                             lead='Tidewater Ventures', source='Newsletter', story_ids=['n1']), marks, 'funding')]
    yours = [with_mark(dict(id='n7', company_id='kestrel', company='Kestrel Optics', manager=None,
                            title='Kestrel Optics wins a contract', big=None, label=None,
                            sources=[dict(source='Example Wire', url=None, at='2026-12-24T05:00')]),
                       marks, 'portfolio_story')]
    stories = [with_mark(dict(id='n5', title='Navy opens a call', kind='Defense', source='Newsletter',
                              company_id=None), marks, 'story')]
    edition = with_mark(dict(day=TODAY, published_at='2026-12-24T06:10', read_at=None, funded=funded,
                             portfolio=dict(yours=yours, colleagues_big=[], routine_count=0),
                             portfolio_ids=['kestrel'], stories=stories), marks, 'edition')
    readers = dict(authorize=YES, read_briefing=lambda day: edition, day=TODAY)
    return [lambda: m.briefing(**readers), lambda: m.open_briefing(now='2026-12-24T07:40', **readers)], \
        ('edition', 'funding', 'portfolio_story', 'story')


def trello_calls(marks):
    import trello_pipeline as m
    board_id, list_a, list_b, card_id = 'b' * 24, '1' * 24, '2' * 24, 'c' * 24
    names = list(m.LABELS.values())
    lists = [with_mark(dict(id='%x' % (n + 1) * 24, name=name, closed=False), marks, 'list')
             for n, name in enumerate(names)]
    board = with_mark(dict(board_id=board_id, lists=lists), marks, 'board')
    cards = [with_mark(dict(id=card_id, board_id=board_id, list_id=list_a, name='Vela Robotics',
                            revision='2026-12-23T18:04:11.000Z', closed=False), marks, 'card')]
    deals = [with_mark(dict(id='d1', stage='investor_call', card_id=card_id), marks, 'deal')]
    readers = dict(authorize=YES, read_lists=lambda: board, read_cards=lambda: list(cards))
    proposal = with_mark({'action_key': '%s:%s:2026-12-23T18:04:11.000Z' % (card_id, list_b), 'card_id': card_id,
                          'board_id': board_id, 'title': 'Vela Robotics', 'from': 'intro_call',
                          'to': 'diligence_list_sent', 'from_list': list_a, 'to_list': list_b,
                          'revision': '2026-12-23T18:04:11.000Z', 'label': 'Move Vela Robotics to Diligence list sent',
                          'proposed_on': TODAY, 'needs_confirmation': True}, marks, 'proposal')
    return [lambda: m.stage_map(authorize=YES, read_lists=lambda: board),
            lambda: m.board_deals(**readers),
            lambda: m.propose_card_move(card_id=card_id, to_stage='diligence_list_sent', today=TODAY, **readers),
            lambda: m.confirm_card_move(proposal=proposal, confirmed=True, **readers),
            lambda: m.out_of_step(read_deals=lambda: list(deals), **readers)], \
        ('board', 'list', 'card', 'deal', 'proposal')


def money_calls(marks):
    import money_overview as m
    accounts = [with_mark(dict(id='a1', label='Checking', kind='cash', balance_cents=820000, as_of=TODAY,
                               access='read_only', approved_on='2026-12-01'), marks, 'account')]
    spending = [with_mark(dict(category='Dining', cents=62000, last_month_cents=40000), marks, 'spending')]
    money = with_mark(dict(side='personal', accounts=accounts, spending=spending, spending_month='2026-12'),
                      marks, 'money')
    proposal = with_mark(dict(label='Savings', kind='cash', access='read_only', proposed_on=TODAY,
                              needs_confirmation=True, needs_taylor=True), marks, 'proposal')
    readers = dict(authorize=YES, read_money=lambda: money, today=TODAY)
    return [lambda: m.money_overview(**readers), lambda: m.summary_for_model(**readers),
            lambda: m.propose_connection(label='Savings', kind='cash', **readers),
            lambda: m.confirm_connection(authorize=YES, proposal=proposal, confirmed=True, today=TODAY)], \
        ('money', 'account', 'spending', 'proposal')


def pipeline_move_calls(marks):
    import pipeline_move as m
    items = [with_mark(dict(id='i1', company_id='c2', kind='deal', title='Venture loan', move='passed',
                            stage='intro_call'), marks, 'item')]
    company = with_mark(dict(company_id='c1', name='Harbor Robotics'), marks, 'company')
    proposal = with_mark(dict(company_id='c1', name='Harbor Robotics', move='to_pipeline', stage='intro_call',
                              label='Move Harbor Robotics to pipeline', again=False, proposed_on=TODAY,
                              needs_confirmation=True), marks, 'proposal')
    readers = dict(authorize=YES, read_items=lambda: list(items))
    return [lambda: m.move_state(company_id='c1', **readers),
            lambda: m.propose_move(company=company, today=TODAY, **readers),
            lambda: m.confirm_move(proposal=proposal, confirmed=True, today=TODAY, **readers)], \
        ('item', 'company', 'proposal')


def cadence_calls(marks):
    import client_cadence as m
    clients = [with_mark(dict(company_id='c1', name='Nimbus Farms', client_since='2024-05-01',
                              last_call='2026-09-02', last_investor_check_in=None), marks, 'client')]
    items = [with_mark(dict(id='i1', company_id='c2', kind='quarterly_call', title='Quarterly call', move='you'),
                       marks, 'item')]
    return [lambda: m.cadence(authorize=YES, read_clients=lambda: list(clients), read_items=lambda: list(items),
                              today=TODAY)], ('client', 'item')


def class_calls(marks):
    import class_suggestion as m
    day = with_mark(dict(
        side='personal', city='Newport Beach', workout_target=3, rest_days=[], declined_on=None,
        classes=[with_mark(dict(id='k1', name='Strength class', start=TODAY + 'T17:30', end=TODAY + 'T18:15',
                                city='Newport Beach', effort='hard', focus='Upper body',
                                source='Typed in by Taylor', as_of=TODAY), marks, 'class')],
        events=[with_mark(dict(id='e1', start=TODAY + 'T15:00', end=TODAY + 'T16:00'), marks, 'event')],
        workouts=[with_mark(dict(id='w1', on='2026-12-15', focus='Upper body'), marks, 'workout')],
        recovery=with_mark(dict(level='good', updated_at=TODAY + 'T07:10'), marks, 'recovery')), marks, 'day')
    readers = dict(authorize=YES, read_day=lambda first, last: day, now=NOW)
    return [lambda: m.class_suggestion(**readers), lambda: m.view_class(class_id='k1', **readers),
            lambda: m.decline(**readers)], ('day', 'class', 'event', 'workout', 'recovery')


ONE_SIDE = dict(
    money_overview=(money_calls, 'personal'),
    briefing_sections=(briefing_calls, 'work'),
    client_cadence=(cadence_calls, 'work'),
    pipeline_move=(pipeline_move_calls, 'work'), trello_pipeline=(trello_calls, 'work'),
    client_items=(client_calls, 'work'), intro_paths=(intro_calls, 'work'), deal_stage=(deal_calls, 'work'),
    portfolio_news=(news_calls, 'work'), prospects_auto=(prospect_calls, 'work'),
    colleagues=(colleague_calls, 'work'), work_rhythm=(rhythm_calls, 'work'), meeting_prep=(prep_calls, 'work'),
    outreach_followup=(outreach_calls, 'work'), trip_people=(trip_people_calls, 'work'),
    family_notes=(family_calls, 'personal'), investment_plan=(plan_calls, 'personal'),
    investor_page=(investor_calls, 'work'),
    points_perks=(points_calls, 'personal'), daily_habits=(habit_calls, 'personal'),
    whoop_csv=(whoop_calls, 'personal'), health_day=(health_calls, 'personal'),
    class_suggestion=(class_calls, 'personal'),
)
OTHER = dict(work=PERSONAL, personal=WORK)
MINE = dict(work=WORK, personal=PERSONAL)
OTHER_WORDS = dict(work=('personal', 'caesar'), personal=('work', 'punch'))


class EveryModuleHasASide(TestCase):
    def test_first_line_says_whose_it_is(self):
        for path in module_files():
            self.assertIn(side_of(path), ('work', 'personal', 'both'), path.name)

    def test_every_one_side_module_is_checked_here(self):
        """A new Punch or Caesar module fails this until its crossing cases are added to ONE_SIDE."""
        declared = {module_name(p): side_of(p) for p in module_files() if side_of(p) in ('work', 'personal')}
        declared.pop('tools.firm_list_import')  # takes a file's text and no records; see FirmList below
        self.assertEqual(declared, {name: side for name, (calls, side) in ONE_SIDE.items()},
                         'A Punch or Caesar module is missing from ONE_SIDE in test_boundary.py. Add a function '
                         'like client_calls() that returns its sample calls and the records to mark, and list '
                         'it in ONE_SIDE with its side. See "For new modules" in BOUNDARY.md.')

    def test_no_module_imports_another(self):
        """Nothing is shared by import, so a Caesar module cannot reach a Punch one, or the reverse."""
        names = {p.stem for p in module_files()} | {'tools'}
        for path in module_files():
            for node in ast.walk(ast.parse(path.read_text())):
                found = ([a.name for a in node.names] if isinstance(node, ast.Import)
                         else [node.module or ''] if isinstance(node, ast.ImportFrom) else [])
                for name in found:
                    self.assertNotIn(name.split('.')[0], names, path.name)
                if isinstance(node, ast.ImportFrom):
                    self.assertEqual(node.level, 0, path.name)


class OneSideModulesRefuseTheOtherSide(TestCase):
    def test_sample_records_are_accepted(self):
        for name, (build, side) in ONE_SIDE.items():
            calls, slots = build({})
            for n, call in enumerate(calls):
                with self.subTest(module=name, call=n):
                    call()

    def test_a_record_marked_with_its_own_side_is_accepted(self):
        for name, (build, side) in ONE_SIDE.items():
            for slot in build({})[1]:
                for n, call in enumerate(build({slot: MINE[side]})[0]):
                    with self.subTest(module=name, slot=slot, call=n):
                        call()

    def test_a_record_marked_with_the_other_side_is_refused(self):
        """Each kind of record a module takes, marked for the other side, is refused by at least
        one function, and every function that reads that record refuses it."""
        for name, (build, side) in ONE_SIDE.items():
            for slot in build({})[1]:
                refused = 0
                for n, call in enumerate(build({slot: OTHER[side]})[0]):
                    try:
                        call()
                    except ValueError:
                        refused += 1
                with self.subTest(module=name, slot=slot):
                    self.assertGreater(refused, 0, 'accepted a record marked for the other side')

    def test_every_function_given_the_marked_record_refuses_it(self):
        """No function lets it through: for each slot, a call either refuses the marked record or
        returns exactly what it returns when that record is not there to be read."""
        for name, (build, side) in ONE_SIDE.items():
            for slot in build({})[1]:
                plain = build({})[0]
                for n, call in enumerate(build({slot: dict(OTHER[side], _crossing='x')})[0]):
                    with self.subTest(module=name, slot=slot, call=n):
                        try:
                            got = call()
                        except ValueError:
                            continue
                        self.assertNotIn('_crossing', list(walk(got)))
                        self.assertEqual(got, plain[n](), 'the marked record changed the result')

    def test_no_reader_result_names_the_other_side_or_its_agent(self):
        for name, (build, side) in ONE_SIDE.items():
            for n, call in enumerate(build({})[0]):
                seen = [v for v in walk(call()) if isinstance(v, str)]
                for word in OTHER_WORDS[side]:
                    self.assertNotIn(word, seen, (name, n))

    def test_a_missing_side_is_not_enough_where_the_record_must_say_it(self):
        """Five modules demand the mark itself, because their records are saved with one."""
        import daily_habits, family_notes, meeting_prep, outreach_followup, whoop_csv
        with self.assertRaises(ValueError):
            whoop_csv.read_whoop_file(authorize=YES, today=TODAY, read_file=lambda: dict(
                name='a.csv', text='Cycle start time,Day Strain\n', downloaded_on=TODAY))
        with self.assertRaises(ValueError):
            daily_habits.habits_today(authorize=YES, today=TODAY,
                                      read_checkins=lambda first, last: dict(checkins=[], workouts=[]))
        with self.assertRaises(ValueError):
            family_notes.family_page(authorize=YES, read_people=lambda: [dict(id='p1', name='Theo')], today=TODAY)
        with self.assertRaises(ValueError):
            meeting_prep.prepare(authorize=YES, read_meeting=lambda i: dict(id='m1', about='deal:vela'),
                                 meeting_id='m1', today=TODAY)
        with self.assertRaises(ValueError):
            outreach_followup.outreach_list(authorize=YES, today=TODAY, read_outreach=lambda: [
                dict(id='o1', person='ana', channel='email', state='draft', drafted_by='you', sent_on=None)])


class FirmList(TestCase):
    """The one Punch module that takes no records: it reads the text of a file Taylor exported."""

    def test_only_the_three_work_columns_and_only_with_his_word(self):
        from tools.firm_list_import import import_firm_list
        args = dict(authorize=YES, source='Exported by Taylor', as_of='2026-12-20', today=TODAY, seen_digests=())
        good = 'company,investor,relationship manager\nOrbit Labs,Tidewater Capital,Dana Whitfield\n'
        with self.assertRaises(PermissionError):
            import_firm_list(work_allows=False, text=good, **args)
        with self.assertRaises(ValueError):
            import_firm_list(work_allows=True, text=good.replace('investor', 'investor,home address'), **args)
        out = import_firm_list(work_allows=True, text=good, **args)
        for word in OTHER_WORDS['work']:
            self.assertNotIn(word, [v for v in walk(out) if isinstance(v, str)])


# ---------------------------------------------------------------- 2. modules that serve both sides

class BothSideModulesKeepThemApart(TestCase):
    def sides(self):
        return (('work', 'personal', 'punch', 'caesar'), ('personal', 'work', 'caesar', 'punch'))

    def test_projects(self):
        import projects as m
        for side, other, agent, other_agent in self.sides():
            mine = dict(id='p1', side=side, name='Build', state='active', status='Going', updated=NOW)
            theirs = dict(mine, id='p2', side=other)
            chat = dict(id='c1', side=side, agent=agent, project='p1', title='Notes', updated=NOW)
            calls = []
            args = dict(authorize=YES, side=side, read_projects=lambda s: calls.append(s) or [mine],
                        read_chats=lambda s: calls.append(s) or [chat])
            page = m.project_page(project_id='p1', **args)
            self.assertEqual((page['side'], page['agent']), (side, agent))
            self.assertEqual(set(calls), {side})
            for projects, chats in (([mine, theirs], [chat]), ([mine], [dict(chat, side=other)]),
                                    ([mine], [dict(chat, agent=other_agent)])):
                bad = dict(args, read_projects=lambda s: projects, read_chats=lambda s: chats)
                with self.assertRaises(ValueError):
                    m.list_projects(**bad)
                with self.assertRaises(ValueError):
                    m.pick_up(project_id='p1', now=NOW, **bad)
            new = m.new_chat(authorize=YES, read_projects=lambda s: [mine], side=side, project_id='p1', now=NOW)
            self.assertEqual((new['side'], new['agent']), (side, agent))

    def test_resurface(self):
        import resurface as m
        for side, other, agent, other_agent in self.sides():
            calls = []
            item = dict(id='i1', type='briefing', side=other, seen_at='2026-12-24T06:10')
            with self.assertRaises(ValueError):
                m.resurface(authorize=YES, read_items=lambda s: calls.append(s) or [item], side=side,
                            band='midday', now=NOW)
            self.assertEqual(calls, [side])

    def test_trip_plan(self):
        import trip_plan as m
        for side, other, agent, other_agent in self.sides():
            idea = dict(id='r1', side=side, place='Seattle', noted_on=TODAY, start=None, end=None,
                        week_of='2027-02-08')
            trip = dict(id='t1', side=other, place='Seattle', status='planned', start='2027-02-09',
                        end='2027-02-11')
            lesson = dict(id='l1', side=other, trip_id='t0', place='Seattle', step=None, kind='change',
                          text='Leave a day earlier', saved_on='2026-11-01', confirmed=True, place_only=False)
            args = dict(authorize=YES, side=side, today=TODAY)
            with self.assertRaises(ValueError):
                m.start_plan(read_trips=lambda s: [], read_lessons=lambda s: [], idea=dict(idea, side=other), **args)
            with self.assertRaises(ValueError):
                m.start_plan(read_trips=lambda s: [trip], read_lessons=lambda s: [], idea=idea, **args)
            with self.assertRaises(ValueError):
                m.start_plan(read_trips=lambda s: [], read_lessons=lambda s: [lesson], idea=idea, **args)
            with self.assertRaises(ValueError):
                m.debrief_due(read_trips=lambda s: [trip], **args)
            with self.assertRaises(ValueError):
                m.lessons_from_debrief(trip=trip, answers={}, confirmed=True, **args)
            with self.assertRaises(ValueError):
                m.pick_lessons([lesson], side=side, place='Seattle')
            plan = m.start_plan(read_trips=lambda s: [], read_lessons=lambda s: [], idea=idea, **args)
            self.assertNotIn(other, [v for v in walk(plan) if isinstance(v, str)])

    def test_calendar_week(self):
        import calendar_week as m
        work = dict(id='w1', side='work', start='2026-12-24T11:00', end='2026-12-24T12:00', meeting='m1')
        home = dict(id='p1', side='personal', start='2026-12-24T15:00', end='2026-12-24T16:00')
        calls = []

        def week(scope, work_events=(work,), home_events=(home,)):
            return m.calendar_week(
                authorize=YES, now=NOW, scope=scope,
                read_work=lambda a, b: calls.append('work') or dict(copied_on='2026-12-23', covers_through=None,
                                                                    events=list(work_events)),
                read_personal=lambda a, b: calls.append('personal') or dict(events=list(home_events)))

        for scope, other in (('work', 'personal'), ('personal', 'work')):
            del calls[:]
            got = week(scope)
            self.assertEqual(calls, [scope], 'the other calendar was read')
            self.assertEqual({e['side'] for d in got['days'] for e in d['events']}, {scope})
        for scope in ('all', 'work'):
            with self.assertRaises(ValueError):
                week(scope, work_events=(dict(home, id='x'),))
        for scope in ('all', 'personal'):
            with self.assertRaises(ValueError):
                week(scope, home_events=(dict(work, id='x', meeting=None),))
        with self.assertRaises(ValueError):  # meeting prep is a Punch page; a personal event cannot open it
            week('personal', home_events=(dict(home, meeting='m1'),))

    def test_news_feed(self):
        import news_feed as m
        items = [dict(id='w1', side='work', kind='Funding', title='A round', at='2026-12-24T06:10'),
                 dict(id='p1', side='personal', kind='Fundstrat', title='A note', at='2026-12-24T07:00')]
        for scope, other in (('work', 'personal'), ('personal', 'work')):
            calls = []
            args = dict(authorize=YES, scope=scope, now=NOW,
                        read_stories=lambda s: calls.append(s) or [i for i in items if i['side'] == s])
            got = m.news_list(**args)
            self.assertEqual(calls, [scope], 'the other side was read')
            self.assertEqual({r['side'] for r in got['rows']}, {scope})
            self.assertNotIn(other, [v for v in walk(got) if isinstance(v, str)])
            mine = got['rows'][0]['id']
            for fn in (m.open_story, m.toggle_saved):
                self.assertEqual(fn(story_id=mine, **args)['change']['keep_with'], [scope])
                with self.assertRaises(ValueError):
                    fn(story_id='w1' if scope == 'personal' else 'p1', **args)
            with self.assertRaises(ValueError):
                m.news_list(**dict(args, read_stories=lambda s: [dict(items[0], side=other)]))

    def test_home(self):
        import home_select as m
        cards = [dict(kind='deals', side='work'), dict(kind='habits', side='personal'),
                 dict(kind='today', side='both')]
        news = [dict(id='h1', side='work', at='2026-12-24T12:00', expires='2026-12-24T20:00', confirmed=True),
                dict(id='h2', side='personal', at='2026-12-24T12:30', expires='2026-12-24T20:00', confirmed=True)]
        back = [dict(id='r1', side='work', into='deals'), dict(id='r2', side='personal', into='habits')]
        for scope, hidden_card, shown_headline, hidden_row in (('work', 'habits', 'h1', 'r2'),
                                                               ('personal', 'deals', 'h2', 'r1')):
            got = m.select_home(authorize=YES, read_cards=lambda s: list(cards), hour=13, now=NOW, scope=scope,
                                headlines=news, returning=back)
            self.assertNotIn(hidden_card, [c['kind'] for c in got['cards']])
            self.assertEqual(got['headline'], shown_headline)
            self.assertNotIn(hidden_row, [r for c in got['cards'] for r in c['rows']])

    def test_capture_route(self):
        import capture_route as m
        got = m.route(authorize=YES, text='Follow up on the term sheet and buy a birthday gift for mum',
                      scope='all', kind='ask', chosen=None, work_names=(), personal_names=())
        punch, caesar = m.for_agent(got['parts'], 'punch'), m.for_agent(got['parts'], 'caesar')
        self.assertEqual((punch, caesar), (['Follow up on the term sheet'], ['buy a birthday gift for mum']))
        unclear = m.route(authorize=YES, text='remember the thing', scope='all', kind='note', chosen=None,
                          work_names=(), personal_names=())
        self.assertEqual((m.for_agent(unclear['parts'], 'punch'), m.for_agent(unclear['parts'], 'caesar')), ([], []))
        picked = [m.pick(unclear['parts'][0], 'caesar')]
        self.assertEqual((m.for_agent(picked, 'punch'), m.for_agent(picked, 'caesar')), ([], ['remember the thing']))
        for kind, agent, other in (('post_meeting', 'punch', 'caesar'), ('meal', 'caesar', 'punch')):
            # a kind that belongs to one agent is not offered under the other side's switch,
            # and in All it goes to its own agent whatever the words look like
            args = dict(authorize=YES, text='lunch with the Vela founders', kind=kind, chosen=None,
                        work_names=(), personal_names=())
            with self.assertRaises(ValueError):
                m.route(scope=m.SIDE[other], **args)
            part = m.route(scope='all', **args)['parts']
            self.assertEqual(m.for_agent(part, other), [])
            # Taylor, Dec 25: work-looking text headed to Caesar is held for his pick, a meal included
            self.assertEqual(m.for_agent(part, agent), ['lunch with the Vela founders'] if agent == 'punch' else [])
            if agent == 'caesar':
                self.assertEqual(m.for_agent([m.pick(part[0], 'caesar')], 'caesar'), ['lunch with the Vela founders'])

    def test_attachments(self):
        import attachments as m
        args = dict(authorize=YES, name='notes.pdf', size=1000, kind='file')
        for side, other, agent, other_agent in self.sides():
            asked = []
            got = m.plan_attachment(read_session=lambda a: asked.append(a) or dict(id='s1', agent=a, side=side),
                                    scope=side, **args)
            self.assertEqual((asked, got['agent'], got['side']), ([agent], agent, side))
            for session in (dict(id='s1', agent=other_agent, side=other), dict(id='s1', agent=agent, side=other),
                            dict(id='s1', agent=other_agent, side=side)):
                with self.assertRaises(ValueError):
                    m.plan_attachment(read_session=lambda a: session, scope=side, **args)
            with self.assertRaises(ValueError):  # the switch and the pick disagree
                m.plan_attachment(read_session=lambda a: dict(id='s1', agent=a, side=side), scope=side,
                                  agent=other_agent, **args)
        with self.assertRaises(ValueError):  # a call recording is a work item
            m.plan_attachment(authorize=YES, read_session=lambda a: None, scope='personal', kind='call',
                              name='call.m4a', size=1000)
        waiting = m.plan_attachment(read_session=lambda a: self.fail('read before a pick'), scope='all', **args)
        self.assertEqual((waiting['step'], waiting['upload']), ('pick_destination', False))

    def test_offline_queue(self):
        import offline_states as m

        def item(key, agent, **more):
            return dict(dict(key=key, agent=agent, created_at='2026-12-24T12:10', external=False, attempts=0,
                             last_attempt_at=None, receipt=None, due=None), **more)

        queue = [item('k1', 'punch'), item('k2', 'caesar'),
                 item('k3', 'punch', attempts=1, last_attempt_at='2026-12-24T12:20'),
                 item('k4', 'caesar', attempts=1, last_attempt_at='2026-12-24T12:20'),
                 item('k5', 'punch', external=True), item('k6', 'caesar', external=True)]
        whose = {i['key']: i['agent'] for i in queue}
        for agent in ('punch', 'caesar'):
            plan = m.reconnect_plan(authorize=YES, read_queue=lambda: list(queue), now=NOW, agent=agent)
            keys = plan['deliver'] + plan['check'] + [a['key'] for a in plan['ask']]
            self.assertTrue(keys)
            self.assertEqual({whose[k] for k in keys}, {agent})
        for scope, agent in (('work', 'punch'), ('personal', 'caesar')):
            view = m.queue_view(authorize=YES, read_queue=lambda: list(queue), now=NOW, online=False,
                                last_refresh=None, scope=scope)
            self.assertEqual({r['agent'] for r in view['rows']}, {agent})
            self.assertEqual(sum(view['counts'].values()), 3)

    def test_headline_check_gives_public_news_only_the_side_it_was_asked_for(self):
        from tools import headline_check as m
        with self.assertRaises(ValueError):
            m.check(read_feed=lambda outlet: [], now=NOW, last_run=None, shown=[], side='punch')
        for side in ('work', 'personal', 'both'):
            got = m.check(read_feed=lambda outlet: [], now=NOW, last_run=None, shown=[], side=side)
            self.assertIsNone(got['headline'])


# ---------------------------------------------------------------- 3. nothing sends, books, buys or trades

ALLOWED_IMPORTS = {'re', 'datetime', 'hashlib', 'csv', 'io'}
REACHES_OUT = {'open', 'exec', 'eval', 'compile', '__import__', 'input', 'print', 'breakpoint', 'globals',
               'getattr', 'setattr', 'delattr', 'vars'}
ACTS = ('send', 'book', 'buy', 'trade', 'sell', 'order', 'pay', 'purchase', 'transfer', 'email', 'post',
        'write', 'save', 'delete', 'upload', 'submit')
CALLBACKS = ('authorize', 'read_')


class NothingReachesOutside(TestCase):
    def trees(self):
        return [(p, ast.parse(p.read_text())) for p in module_files()]

    def test_imports_are_text_and_dates_only(self):
        """No network, file, process or operating-system module can be imported anywhere."""
        for path, tree in self.trees():
            for node in ast.walk(tree):
                found = ([a.name for a in node.names] if isinstance(node, ast.Import)
                         else [node.module or ''] if isinstance(node, ast.ImportFrom) else [])
                for name in found:
                    self.assertIn(name.split('.')[0], ALLOWED_IMPORTS, '%s imports %s' % (path.name, name))

    def test_no_file_or_code_is_opened(self):
        for path, tree in self.trees():
            for node in ast.walk(tree):
                if isinstance(node, ast.Name):
                    self.assertNotIn(node.id, REACHES_OUT, '%s uses %s()' % (path.name, node.id))
                    self.assertTrue(not node.id.startswith('__') or node.id == '__name__', path.name)
                if isinstance(node, ast.Attribute):
                    self.assertFalse(node.attr.startswith('__'), '%s reaches %s' % (path.name, node.attr))
        self.assertTrue(REACHES_OUT <= set(dir(builtins)))

    def test_the_only_callbacks_are_the_owner_check_and_readers(self):
        """A function can be handed 'authorize' and 'read_...' and nothing else that it calls: no
        sender, saver or booker. Whatever it returns, the caller saves after Taylor confirms."""
        for path, tree in self.trees():
            for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.Lambda))]:
                params = {a.arg for a in fn.args.args + fn.args.kwonlyargs}
                called = {n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
                for name in params & called:
                    self.assertTrue(name.startswith(CALLBACKS), '%s calls its argument %s' % (path.name, name))

    def test_no_function_is_named_for_an_outside_action(self):
        for path in module_files():
            module = importlib.import_module(module_name(path))
            for name, fn in inspect.getmembers(module, inspect.isfunction):
                if fn.__module__ != module.__name__:
                    continue
                self.assertNotIn(name.strip('_').split('_')[0], ACTS, '%s.%s' % (path.name, name))
                for arg in inspect.signature(fn).parameters:
                    self.assertNotIn(arg.split('_')[0], ACTS, '%s.%s(%s)' % (path.name, name, arg))

    def test_owner_check_comes_before_any_reader(self):
        """Every function that takes a reader takes 'authorize', and calls no reader when it says no."""
        for path in module_files():
            if path.stem == 'headline_check':
                continue  # public news only, no reader of Taylor's data; listed in DATA_SHAPES.md
            module = importlib.import_module(module_name(path))
            for name, fn in inspect.getmembers(module, inspect.isfunction):
                params = inspect.signature(fn).parameters
                readers = [p for p in params if p.startswith('read_')]
                if fn.__module__ != module.__name__ or name.startswith('_') or not readers:
                    continue
                self.assertIn('authorize', params, '%s.%s' % (path.name, name))
                calls = []
                args = {p: (lambda *a, **k: calls.append(1)) for p in readers}
                args.update({p: None for p, v in params.items()
                             if p not in readers and v.default is inspect.Parameter.empty})
                for answer in (False, None, 1, 'yes'):
                    args['authorize'] = lambda: answer
                    with self.assertRaises(PermissionError, msg='%s.%s' % (path.name, name)):
                        fn(**args)
                self.assertEqual(calls, [], '%s.%s read before the owner check' % (path.name, name))


class ProposalsWaitForTaylor(TestCase):
    def test_a_stage_change_is_only_proposed(self):
        import deal_stage
        got = deal_stage.propose_stage('Sent the term sheet this morning', 'investor_call')
        self.assertIs(got['needs_confirmation'], True)

    def test_a_move_to_pipeline_is_only_proposed_and_saved_by_the_caller_after_his_confirm(self):
        import pipeline_move as m
        args = dict(authorize=YES, read_items=lambda: [])
        got = m.propose_move(company=dict(company_id='c1', name='Harbor Robotics'), today=TODAY, **args)
        self.assertIs(got['needs_confirmation'], True)
        self.assertIsNone(m.confirm_move(proposal=got, confirmed=False, today=TODAY, **args))

    def test_a_call_that_is_due_only_comes_up_as_his_own_item(self):
        got = cadence_calls({})[0][0]()['new_items']
        self.assertEqual([(i['kind'], i['move']) for i in got], [('quarterly_call', 'you'), ('investor_check_in', 'you')])
        self.assertNotIn(True, [v for i in got for k, v in i.items() if k in ('booked', 'books', 'sends', 'sent')])

    def test_logging_a_workout_books_no_class_and_a_tap_only_returns_the_change(self):
        calls = habit_calls({})[0]
        self.assertEqual(sorted(calls[2]()), ['count', 'record', 'target'])
        self.assertEqual(calls[1]()['change'], 'remove')

    def test_a_class_is_only_suggested_and_viewed_never_booked(self):
        import class_suggestion
        calls, _ = class_calls({})
        card, sheet, no = (call() for call in calls)
        self.assertEqual(card['suggestion']['action'], dict(kind='open', label='View class', target='class:k1'))
        self.assertIs(card['suggestion']['books'], False)
        self.assertIs(sheet['books'], False)
        self.assertIs(sheet['needs_taylor'], True)
        self.assertEqual(sorted(no), ['agent', 'change', 'declined_on', 'line', 'side'])
        self.assertEqual([n for n, f in inspect.getmembers(class_suggestion, inspect.isfunction)
                          if not n.startswith('_')], ['class_suggestion', 'decline', 'view_class'])

    def test_a_gift_is_never_bought(self):
        got = family_calls({})[0][2]()
        self.assertEqual((got['needs_confirmation'], got['buys']), (True, False))

    def test_a_heads_up_is_his_to_write(self):
        import portfolio_news as m
        got = m.portfolio_news(
            authorize=YES, read_portfolio=lambda: [dict(id='orbit', name='Orbit Labs', manager='Dana Whitfield')],
            read_alerts=lambda: [dict(id='n1', company_id='orbit', title='Orbit Labs lays off 40 people',
                                      source='Example Wire', url=None, at='2026-12-24T06:00')])
        self.assertEqual(got['colleagues_big'][0]['heads_up'], dict(to='Dana Whitfield', needs_taylor=True))

    def test_a_nudge_is_an_empty_draft(self):
        got = outreach_calls({})[0][4]()
        self.assertEqual((got['state'], got['sent_on']), ('draft', None))

    def test_marking_sent_records_his_word_and_the_day(self):
        got = outreach_calls({})[0][1]()
        self.assertEqual((got['state'], got['sent_on']), ('sent', TODAY))

    def test_a_trip_plan_books_nothing(self):
        import trip_plan as m
        idea = dict(id='r1', side='work', place='Seattle', noted_on=TODAY, start=None, end=None,
                    week_of='2027-02-08')
        got = m.start_plan(authorize=YES, read_trips=lambda s: [], read_lessons=lambda s: [], side='work',
                           idea=idea, today=TODAY)
        self.assertIs(got['needs_confirmation'], True)
        self.assertNotIn(True, [v for k, v in self.pairs(got) if k in ('booked', 'books', 'sends', 'buys')])
        trip = dict(id='t1', side='work', status='planned', steps=[dict(key=k, state='to_do') for k in m.STEPS['work']])
        self.assertEqual(m.mark_step(trip, 'flights', done=True), dict(trip='t1', key='flights', state='done'))

    def test_points_and_credits_only_remind_and_compare(self):
        import points_perks as m
        page = points_calls({})[0][0]()
        self.assertTrue(all(r['needs_taylor'] is True for r in page['reminders']))
        self.assertIs(points_calls({})[0][3]()['needs_taylor'], True)

    def test_choosing_a_mix_moves_nothing(self):
        got = plan_calls({})[0][1]()
        self.assertEqual(got, dict(mix_id='steady', chosen_on=TODAY))

    def test_an_outside_action_is_never_queued_or_replayed(self):
        import offline_states as m
        self.assertEqual(m.on_tap(external=True, online=False), 'refuse')
        self.assertEqual(m.on_tap(external=False, online=False), 'save_on_phone')
        late = dict(key='k1', agent='punch', created_at='2026-12-24T12:10', external=True, attempts=0,
                    last_attempt_at=None, receipt=None, due=None)
        tried = dict(late, key='k2', attempts=1, last_attempt_at='2026-12-24T12:20')
        plan = m.reconnect_plan(authorize=YES, read_queue=lambda: [late, tried], now=NOW, agent='punch')
        self.assertEqual(plan['deliver'], [])
        self.assertEqual(plan['check'], ['k2'])
        self.assertEqual([a['key'] for a in plan['ask']], ['k1'])

    def test_nothing_uploads_before_the_destination_is_known(self):
        import attachments as m
        got = m.attach_options(authorize=YES, scope='all', agent=None)
        self.assertEqual((got['step'], got['upload']), ('pick_destination', False))

    def test_the_firm_list_needs_his_confirmation_that_work_allows_it(self):
        from tools.firm_list_import import import_firm_list
        for word in (None, False, 'yes', 1):
            with self.assertRaises(PermissionError):
                import_firm_list(authorize=YES, work_allows=word, text='company,investor,relationship manager\n',
                                 source='x', as_of=TODAY, today=TODAY, seen_digests=())

    def pairs(self, value):
        if isinstance(value, dict):
            for k, v in value.items():
                yield k, v
                yield from self.pairs(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                yield from self.pairs(v)
