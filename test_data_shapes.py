"""Consistency review, Dec 24. Each test hands one module's records to another,
or checks that a shared thing is written the same way everywhere. The rules
these tests hold are written down in DATA_SHAPES.md. Made-up names throughout."""
import importlib
from unittest import TestCase

import attachments
import status_pages
import calendar_week
import capture_route
import client_items
import colleagues
import deal_stage
import home_select
import intro_paths
import meeting_prep
import offline_states
import outreach_followup
import portfolio_news
import projects
import prospects_auto
import resurface
import trip_plan
from tools import firm_list_import, headline_check

YES = lambda: True
FIRM_LIST = ('company,investor,relationship manager\n'
             'Fixture Systems,Sample Fund; Other Fund,Sam Sample\n'
             'Fixture Optics,Sample Fund,\n')


def firm_rows():
    got = firm_list_import.import_firm_list(authorize=YES, work_allows=True, text=FIRM_LIST,
                                            source='Fixture export', as_of='2026-12-16', today='2026-12-24')
    return got['rows']


class FirmListFeedsEveryPortfolioReader(TestCase):
    """The firm list is the one source for whose company is whose. Its rows must be
    readable, unchanged, by every module that takes read_portfolio or portfolio."""

    def test_rows_have_the_shared_names(self):
        rows = firm_rows()
        self.assertEqual(len(rows), 3)  # one line per investor
        for row in rows:
            self.assertEqual(sorted(row), ['as_of', 'investor', 'investor_id', 'line', 'manager', 'name', 'source'])
        self.assertEqual({r['manager'] for r in rows}, {'Sam Sample', None})

    def test_colleagues_reads_them(self):
        got = colleagues.colleague_list(authorize=YES, read_colleagues=lambda: [], read_portfolio=firm_rows)
        self.assertEqual([(c['name'], c['companies']) for c in got['colleagues']], [('Sam Sample', 1)])
        self.assertEqual(got['yours'], 1)

    def test_intro_paths_reads_them(self):
        rows = firm_rows()
        fund = next(r['investor_id'] for r in rows if r['investor'] == 'Sample Fund')
        paths = intro_paths.rank_paths(authorize=YES, contacts=[], colleagues=[], portfolio=rows,
                                       company=dict(investors=[dict(id=fund, name='Sample Fund', role='lead')]))
        self.assertEqual([(p['kind'], p['person'], p['via'], p['as_of']) for p in paths],
                         [('shared_investor', 'Sam Sample', 'Fixture Systems', '2026-12-16')])

    def test_portfolio_news_reads_them(self):
        # Before the review this raised KeyError('id'): portfolio_news wanted an id the firm list never had.
        key = colleagues.colleague_page(authorize=YES, read_colleagues=lambda: [], read_portfolio=firm_rows,
                                        colleague_id='sam-sample')['companies'][0]['id']
        alerts = [dict(id='a1', company_id=key, title='Fixture Systems cuts a fifth of its staff', source='Sample alert',
                       url='u1', at='2026-12-24T08:00'),
                  dict(id='a2', company_id='fixture-optics', title='Fixture Optics opens an office', source='Sample alert',
                       url='u2', at='2026-12-24T09:00')]
        got = portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: alerts, read_portfolio=firm_rows)
        self.assertEqual([(s['company'], s['manager'], s['big']) for s in got['colleagues_big']],
                         [('Fixture Systems', 'Sam Sample', 'layoffs')])
        self.assertEqual([s['company_id'] for s in got['yours']], ['fixture-optics'])
        self.assertEqual(got['not_in_portfolio'], 0)

    def test_portfolio_news_refuses_two_managers_for_one_company(self):
        rows = firm_rows() + [dict(name='fixture systems', manager='Pat Example')]
        with self.assertRaises(ValueError):
            portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: [], read_portfolio=lambda: rows)
        with self.assertRaises(ValueError):
            portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: [], read_portfolio=lambda: [dict(name=' ', manager=None)])

    def test_rows_with_ids_still_work_and_still_refuse_a_repeat(self):
        rows = [dict(id='c1', name='Fixture One', manager=None), dict(id='c1', name='Fixture One', manager=None)]
        with self.assertRaises(ValueError):
            portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: [], read_portfolio=lambda: rows)

    def test_colleague_records_feed_intro_paths(self):
        people = [dict(name='Sam Sample', office='Fixture office',
                       knows=[dict(investor_id='sample-fund', investor='Sample Fund', source='Your note', as_of='2026-10-01')],
                       notes=[])]
        paths = intro_paths.rank_paths(authorize=YES, contacts=[], colleagues=people, portfolio=[],
                                       company=dict(investors=[dict(id='sample-fund', name='Sample Fund', role='lead')]))
        self.assertEqual([(p['kind'], p['confirmed'], p['person']) for p in paths], [('colleague_knows', True, 'Sam Sample')])
        page = colleagues.colleague_page(authorize=YES, read_colleagues=lambda: people, read_portfolio=lambda: [],
                                         colleague_id='sam-sample')
        self.assertEqual(page['knows'][0]['investor_id'], 'sample-fund')

    def test_one_key_for_a_name(self):
        for name in ('Fixture Systems', ' fixture  SYSTEMS, Inc. ', 'Ångström & Co'):
            self.assertEqual(colleagues._key(name), firm_list_import._key(name))
            self.assertEqual(portfolio_news._firm_key(name), firm_list_import._key(name.strip()) if name.strip() else None)


class DealsMeanTheSameEverywhere(TestCase):
    def items(self, flag, stage='data_room_review'):
        return [dict(id='d1', company_id='c1', kind='deal', title='Fixture deal', stage=stage,
                     move=deal_stage.whose_move(stage, flag))]

    def view(self, items, actions=()):
        return client_items.client_items(authorize=YES, read_items=lambda: items, read_actions=lambda: list(actions),
                                         company_id='c1')

    def test_every_move_deal_stage_can_give_is_accepted_by_client_items(self):
        # Before the review a stalled deal raised ValueError('unknown item kind or move').
        for stage in deal_stage.STAGES:
            for flag in deal_stage.FLAGS:
                self.view(self.items(flag, stage))

    def test_a_stalled_deal_shows_as_stalled_and_does_not_need_him(self):
        got = self.view(self.items('stalled'))
        self.assertEqual([(i['id'], i['move']) for i in got['items']], [('d1', 'stalled')])
        self.assertEqual((got['needs_you'], got['in_pipeline']), (0, True))

    def test_order_is_you_them_stalled(self):
        items = [dict(id='a', company_id='c1', kind='deal', title='A', stage='intro_call', move='stalled'),
                 dict(id='b', company_id='c1', kind='deal', title='B', stage='term_sheet_out', move='them'),
                 dict(id='c', company_id='c1', kind='request', title='C', move='you')]
        self.assertEqual([i['id'] for i in self.view(items)['items']], ['c', 'b', 'a'])

    def test_a_passed_deal_is_left_out_with_its_actions(self):
        items = self.items('passed') + [dict(id='q1', company_id='c1', kind='quarterly_call', title='Call', move='you')]
        actions = [dict(id='x1', item_id='d1', company_id='c1', title='Send the list', due='2026-12-24'),
                   dict(id='x2', item_id='q1', company_id='c1', title='Hold the call', due='2026-12-24')]
        got = self.view(items, actions)
        self.assertEqual([i['id'] for i in got['items']], ['q1'])
        self.assertEqual(got['in_pipeline'], False)
        shown = client_items.open_actions(authorize=YES, read_items=lambda: items, read_actions=lambda: actions, view='act')
        self.assertEqual([a['id'] for a in shown], ['x2'])
        self.assertEqual(client_items.needs_you(authorize=YES, read_items=lambda: items), 1)
        self.assertEqual(deal_stage.group_for_view([dict(id='d1', stage='data_room_review', flag='passed')]),
                         dict(you=[], them=[], stalled=[], done=[]))

    def test_only_a_deal_can_be_passed_on(self):
        with self.assertRaises(ValueError):
            self.view([dict(id='q1', company_id='c1', kind='quarterly_call', title='Call', move='passed')])

    def test_moves_match(self):
        self.assertEqual(set(client_items.MOVES) | {client_items.PASSED},
                         {deal_stage.whose_move(s, f) for s in deal_stage.STAGES for f in deal_stage.FLAGS})
        self.assertEqual(set(meeting_prep.OWNERS), {'you', 'them'})


class OneWayToWriteADateOrATime(TestCase):
    """Dates are 'YYYY-MM-DD' and times 'YYYY-MM-DDTHH:MM', phone local time. Several
    modules compare them as text, so another spelling would sort wrongly, not just look odd."""
    ODD_TIMES = ('2026-12-24 13:00', '2026-12-24T13:00:30', '2026-12-24T13:00+00:00', '2026-12-24', '2026-W52-4T13:00',
                 '20261224T1300', '2026-12-24T24:00', None, 5)
    ODD_DATES = ('2026-W52-4', '20261224', '2026-12-24T13:00', '2026-02-30', '2026-1-5', None, 5)

    def test_home_refuses_an_oddly_written_time(self):
        # Before: now='2026-12-24 13:00' sorted before expires='2026-12-24T12:00', so an expired headline still showed.
        h = dict(id='h1', side='personal', at='2026-12-24T11:00', expires='2026-12-24T12:00', read=False, confirmed=True)
        self.assertIsNone(home_select.pick_headline([h], now='2026-12-24T13:00', scope='all'))
        for odd in self.ODD_TIMES:
            with self.assertRaises(ValueError):
                home_select.pick_headline([h], now=odd, scope='all')
            with self.assertRaises(ValueError):
                home_select.pick_headline([dict(h, expires=odd)], now='2026-12-24T11:30', scope='all')
            with self.assertRaises(ValueError):
                home_select.pick_headline([dict(h, at=odd)], now='2026-12-24T11:30', scope='all')

    def test_home_refuses_an_oddly_written_snooze(self):
        cards = lambda scope: [dict(kind='briefing', side='work', empty=False, lead_story=None)]
        back = dict(id='r1', side='work', into='briefing', dismissed=False, snoozed_until='2026-12-24 15:00')
        with self.assertRaises(ValueError):
            home_select.select_home(authorize=YES, read_cards=cards, hour=13, now='2026-12-24T13:00', returning=[back])

    def test_resurface_refuses_oddly_written_times(self):
        item = dict(id='i1', type=resurface.SENT, side='work', seen_at='2026-12-10T09:00', read=True, acted=False,
                    dismissed=False, snoozed_until=None, returned=None, replied=False)
        run = lambda now='2026-12-24T13:00', **change: resurface.resurface(
            authorize=YES, read_items=lambda side: [dict(item, **change)], side='work', band='midday', now=now)
        self.assertEqual([r['id'] for r in run()['returning']], ['i1'])
        # Before: a snooze written with a space sorted before every 'T' time, so the snooze was ignored.
        self.assertEqual(run(snoozed_until='2026-12-24T15:00')['returning'], [])
        for odd in self.ODD_TIMES:
            with self.assertRaises(ValueError):
                run(now=odd)
            with self.assertRaises(ValueError):
                run(seen_at=odd)
            if odd is not None:
                with self.assertRaises(ValueError):
                    run(snoozed_until=odd)

    def test_offline_states_refuses_them_with_a_value_error(self):
        item = dict(key='k1', agent='punch', created_at='2026-12-24T11:00', external=False, attempts=0,
                    last_attempt_at=None, receipt=None, due=None)
        self.assertEqual(offline_states.state_of(item, now='2026-12-24T11:05')['state'], 'saved_on_phone')
        for odd in self.ODD_TIMES:
            # Before: a zoned time next to a plain one raised TypeError from inside the comparison.
            with self.assertRaises(ValueError):
                offline_states.state_of(item, now=odd)
            with self.assertRaises(ValueError):
                offline_states.state_of(dict(item, created_at=odd), now='2026-12-24T11:05')

    def test_calendar_headline_check_and_status_pages_refuse_them(self):
        for odd in self.ODD_TIMES:
            with self.assertRaises(ValueError):
                calendar_week._time(odd)
            with self.assertRaises(ValueError):
                headline_check._time(odd)
            with self.assertRaises((ValueError, TypeError)):
                status_pages._time(odd)
        for odd in self.ODD_DATES:
            with self.assertRaises(ValueError):
                calendar_week._date(odd)
        self.assertEqual(calendar_week._time('2026-12-24T13:00').hour, 13)
        self.assertEqual(headline_check._time('2026-12-24T13:00').hour, 13)

    def test_prospects_refuse_a_day_that_does_not_exist(self):
        # Before: '2026-02-30' passed, because only the digits were checked.
        for odd in ('2026-02-30', '2026-13-01', '2026-00-10', None, 5, 'Dec 24'):
            with self.assertRaises(ValueError):
                prospects_auto.add_by_hand([], 'c1', name='Fixture', today=odd)
        self.assertEqual(prospects_auto.add_by_hand([], 'c1', name='Fixture', today='2026-12-24')['added_on'], '2026-12-24')

    def test_every_date_check_refuses_the_odd_ones(self):
        for name in ('colleagues', 'family_notes', 'intro_paths', 'meeting_prep', 'outreach_followup', 'trip_plan',
                     'work_rhythm', 'tools.firm_list_import'):
            check = importlib.import_module(name)._day
            self.assertTrue(check('2026-12-24'), name)
            for odd in self.ODD_DATES:
                with self.assertRaises((ValueError, TypeError), msg='%s accepted %r' % (name, odd)):
                    check(odd)


class SidesAndAgents(TestCase):
    def test_one_spelling_for_scopes_sides_and_agents(self):
        for module in (home_select, calendar_week, capture_route, attachments):
            self.assertEqual(tuple(module.SCOPES), ('all', 'work', 'personal'), module.__name__)
        self.assertEqual(tuple(offline_states.SCOPES), ('all', 'work', 'personal'))
        for module in (resurface, trip_plan, projects):
            self.assertEqual(module.SIDES, ('work', 'personal'), module.__name__)
        self.assertEqual(capture_route.SIDE, dict(punch='work', caesar='personal'))
        self.assertEqual(attachments.SIDE, capture_route.SIDE)
        self.assertEqual(projects.AGENT, {side: agent for agent, side in capture_route.SIDE.items()})
        self.assertEqual(attachments.SCOPE_AGENT, projects.AGENT)
        self.assertEqual(offline_states.SCOPES['work'], ('punch',))
        self.assertEqual(offline_states.SCOPES['personal'], ('caesar',))
        self.assertEqual(tuple(offline_states.AGENTS), capture_route.AGENTS)

    def test_a_week_is_the_same_week(self):
        self.assertEqual(resurface.WAIT_DAYS, outreach_followup.WAIT_DAYS)


class HandOffsBetweenModules(TestCase):
    def test_resurface_rows_are_what_home_reads(self):
        item = dict(id='i1', type=resurface.SENT, side='work', seen_at='2026-12-10T09:00', read=True, acted=False,
                    dismissed=False, snoozed_until=None, returned=None, replied=False)
        back = resurface.resurface(authorize=YES, read_items=lambda side: [item], side='work', band='midday',
                                   now='2026-12-24T13:00')['returning']
        cards = lambda scope: [dict(kind='people', side='work', empty=False, lead_story=None)]
        home = home_select.select_home(authorize=YES, read_cards=cards, hour=13, now='2026-12-24T13:00', returning=back)
        self.assertEqual([(c['kind'], c['rows']) for c in home['cards']], [('people', ['i1'])])

    def test_a_calendar_meeting_id_opens_meeting_prep(self):
        event = dict(id='e1', side='work', start='2026-12-24T11:00', end='2026-12-24T11:30', meeting='m1')
        week = calendar_week.calendar_week(
            authorize=YES, now='2026-12-24T08:00', scope='work', days=1, read_personal=None,
            read_work=lambda a, b: dict(copied_on='2026-12-18', covers_through=None, events=[event]))
        meeting = week['days'][0]['events'][0]['meeting']
        prep = meeting_prep.prepare(authorize=YES, meeting_id=meeting, today=week['days'][0]['date'],
                                    read_meeting=lambda m: dict(id=m, side='work', about='deal:d1', goal='Fixture goal'))
        self.assertEqual((prep['meeting'], prep['about'], prep['sections']), ('m1', 'deal:d1', ['goal']))

    def test_debrief_lessons_are_what_the_next_plan_reads(self):
        trip = dict(id='t1', side='work', place='Fixture City', status='planned', start='2026-12-22', end='2026-12-24',
                    week_of=None)
        answers = dict(worked=[dict(text='Morning flight', step='flights', place_only=False)], change=[])
        saved = trip_plan.lessons_from_debrief(authorize=YES, side='work', trip=trip, answers=answers, confirmed=True,
                                               today='2026-12-24')['save']
        idea = dict(id='r1', side='work', place='Fixture Town', noted_on='2026-12-26', start=None, end=None, week_of='2027-02-08')
        plan = trip_plan.start_plan(authorize=YES, read_trips=lambda side: [], read_lessons=lambda side: saved,
                                    side='work', idea=idea, today='2026-12-26')['plan']
        self.assertEqual([l['text'] for l in plan['lessons_used']], ['Morning flight'])
        self.assertEqual(plan['steps'][0]['lessons'], [saved[0]['id']])


class PrototypeHeadlines(TestCase):
    """The prototype's own portfolio stories must be sorted the way the prototype shows them."""

    def test_big_and_routine(self):
        # Before the review "cuts a fifth of its staff", the prototype's one big change, counted as routine.
        self.assertEqual(portfolio_news.classify('Marlow Systems cuts a fifth of its staff'), 'layoffs')
        self.assertEqual(portfolio_news.classify('Nimbus Farms’ finance chief is leaving'), 'leadership_exit')
        self.assertIsNone(portfolio_news.classify('Cascade Aerospace opens a second plant'))
        self.assertIsNone(portfolio_news.classify('Kestrel Optics wins a $12M Air Force contract'))

    def test_fractions_of_staff(self):
        for title in ('Fixture cuts half of its workforce', 'Fixture cuts one-third of staff', 'Fixture cut a quarter of the team',
                      'Fixture cuts two thirds of its employees'):
            self.assertEqual(portfolio_news.classify(title), 'layoffs', title)
        for title in ('Fixture cuts a fifth of its prices', 'Fixture cuts the ribbon on a plant', 'Fixture cuts a deal with staff'):
            self.assertIsNone(portfolio_news.classify(title), title)
