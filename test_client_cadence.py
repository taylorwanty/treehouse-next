from unittest import TestCase

import client_items
from client_cadence import (cadence, add_months, key_for, KINDS, TITLES, LAST, MONTHS, STATUSES, COMES_UP,
                            DUE_DAYS, SOON_DAYS, RAISED_WITHOUT_A_DATE, NO_DATE)

YES = lambda: True
TODAY = '2026-12-24'
# Made-up data, the prototype's three clients and its dates.
KESTREL = dict(company_id='kestrel', name='Kestrel Optics', client_since='2025-03-01', last_call='2026-11-18',
               last_investor_check_in='2026-06-03')
NIMBUS = dict(company_id='nimbus', name='Nimbus Farms', client_since='2024-05-01', last_call='2026-09-02',
              last_investor_check_in=None)
TERN = dict(company_id='tern', name='Tern Logistics', client_since='2025-02-01', last_call='2026-12-10',
            last_investor_check_in='2026-09-12')
CLIENTS = [KESTREL, NIMBUS, TERN]


def run(clients=CLIENTS, items=(), today=TODAY):
    return cadence(authorize=YES, read_clients=lambda: list(clients), read_items=lambda: list(items), today=today)


def one(client, kind='quarterly_call', items=(), today=TODAY):
    return run([client], items, today)['clients'][0][kind]


def client(**dates):
    return dict(dict(company_id='c1', name='Orbit Labs', client_since=None, last_call=None,
                     last_investor_check_in=None), **dates)


def calls(result):
    """The quarterly calls among the new items: the tests that are about a call read these."""
    return [i for i in result['new_items'] if i['kind'] == 'quarterly_call']


def saved(item, item_id):
    """What the caller does with a new item: gives it an id and keeps it."""
    return dict(item, id=item_id)


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                cadence(authorize=lambda: answer, read_clients=reader, read_items=reader, today=TODAY)
        self.assertEqual(calls, [])


class Months(TestCase):
    def test_the_prototypes_dates(self):
        self.assertEqual(add_months('2026-11-18', 3), '2027-02-18')  # "Next quarterly call by Feb 18"
        self.assertEqual(add_months('2026-09-02', 3), '2026-12-02')  # "Was due by Dec 2"
        self.assertEqual(add_months('2026-12-10', 3), '2027-03-10')  # "Next quarterly call by Mar 10"

    def test_a_month_with_no_such_day_gives_its_last_day(self):
        self.assertEqual(add_months('2026-11-30', 3), '2027-02-28')
        self.assertEqual(add_months('2027-11-30', 3), '2028-02-29')
        self.assertEqual(add_months('2026-08-31', 3), '2026-11-30')
        self.assertEqual(add_months('2026-08-31', 6), '2027-02-28')

    def test_the_year_turns_over(self):
        self.assertEqual(add_months('2026-10-15', 3), '2027-01-15')
        self.assertEqual(add_months('2026-12-31', 12), '2027-12-31')
        self.assertEqual(add_months('2026-09-30', 3), '2026-12-30')

    def test_bad_input_is_refused(self):
        for day in ('2026-02-30', '11/18/2026', None, '2026-11-18T09:00'):
            with self.assertRaises(ValueError):
                add_months(day, 3)
        for months in (0, -3, 1.5, '3', True, None):
            with self.assertRaises(ValueError):
                add_months('2026-11-18', months)


class Status(TestCase):
    def test_the_prototypes_three_clients(self):
        got = {c['company_id']: c for c in run()['clients']}
        self.assertEqual(got['nimbus']['quarterly_call'], dict(
            last='2026-09-02', counted_from='last', due_by='2026-12-02', status='late', days_late=22, weeks_late=3,
            open_item=None))  # "Quarterly call is 3 weeks late"
        self.assertEqual((got['kestrel']['quarterly_call']['status'], got['kestrel']['quarterly_call']['due_by']),
                         ('not_due', '2027-02-18'))
        self.assertEqual((got['kestrel']['investor_check_in']['status'],
                          got['kestrel']['investor_check_in']['due_by']), ('late', '2026-09-03'))  # "Due now."
        self.assertEqual(got['nimbus']['investor_check_in'], dict(
            last=None, counted_from=None, due_by=None, status='no_record', days_late=0, weeks_late=0,
            open_item=None))  # "No investor contact on record."
        # Every quarter (Taylor, Dec 25): Sep 12 was due by Dec 12, so it is late. The prototype's made-up
        # page, drawn on the six-month guess, shows it as not due; see design/NOTES.md.
        self.assertEqual([got['tern'][k]['status'] for k in KINDS], ['not_due', 'late'])
        self.assertEqual((got['tern']['investor_check_in']['due_by'], got['tern']['investor_check_in']['days_late']),
                         ('2026-12-12', 12))

    def test_each_edge_of_late_due_and_due_soon(self):
        row = lambda today: one(client(last_call='2026-09-01'), today=today)  # due by Dec 1
        self.assertEqual((DUE_DAYS, SOON_DAYS), (14, 30))
        self.assertEqual(row('2026-10-31')['status'], 'not_due')    # 31 days before
        self.assertEqual(row('2026-11-01')['status'], 'due_soon')   # 30 days before
        self.assertEqual(row('2026-11-16')['status'], 'due_soon')   # 15 days before
        self.assertEqual(row('2026-11-17')['status'], 'due')        # 14 days before
        self.assertEqual(row('2026-12-01')['status'], 'due')        # the day itself is not late
        self.assertEqual((row('2026-12-02')['status'], row('2026-12-02')['days_late']), ('late', 1))
        self.assertEqual((row('2026-12-08')['days_late'], row('2026-12-08')['weeks_late']), (7, 1))
        self.assertEqual(row('2026-11-17')['days_late'], 0)

    def test_a_call_today_is_not_due(self):
        self.assertEqual(one(client(last_call=TODAY))['status'], 'not_due')

    def test_the_two_intervals(self):
        # Taylor, Dec 25: "we require portfolio company and their investor calls every quarter".
        self.assertEqual(MONTHS, dict(quarterly_call=3, investor_check_in=3))
        both = client(last_call='2026-01-10', last_investor_check_in='2026-01-10')
        self.assertEqual(one(both, 'quarterly_call', today='2026-02-01')['due_by'], '2026-04-10')
        self.assertEqual(one(both, 'investor_check_in', today='2026-02-01')['due_by'], '2026-04-10')

    def test_a_new_clients_first_call_counts_from_the_day_they_became_one(self):
        got = one(client(client_since='2026-09-20'))
        self.assertEqual((got['last'], got['counted_from'], got['due_by'], got['status']),
                         (None, 'client_since', '2026-12-20', 'late'))

    def test_a_check_in_never_counts_from_the_client_date(self):
        self.assertEqual(one(client(client_since='2020-01-01'), 'investor_check_in')['status'], 'no_record')

    def test_no_date_at_all_is_no_record_and_no_date_is_made_up(self):
        got = run([client()])
        self.assertEqual([got['clients'][0][k]['status'] for k in KINDS], ['no_record', 'no_record'])
        self.assertEqual(got['counts'], dict(late=0, due=0, due_soon=0))
        self.assertEqual(calls(got), [])  # a call with no date to count from is still not raised
        self.assertEqual([i['due'] for i in got['new_items']], [None])

    def test_every_status_it_gives_is_a_known_one(self):
        for c in run()['clients']:
            for kind in KINDS:
                self.assertIn(c[kind]['status'], STATUSES)
        self.assertTrue(set(COMES_UP) < set(STATUSES))


class ComesUp(TestCase):
    def test_late_and_due_come_up_and_nothing_else_does(self):
        got = run()
        self.assertEqual(got['new_items'], [
            dict(company_id='kestrel', kind='investor_check_in', title='Investor check-in', move='you',
                 due='2026-09-03', key='kestrel:investor_check_in:2026-09-03', raised_on=TODAY),
            dict(company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='you', due='2026-12-02',
                 key='nimbus:quarterly_call:2026-12-02', raised_on=TODAY),
            dict(company_id='tern', kind='investor_check_in', title='Investor check-in', move='you',
                 due='2026-12-12', key='tern:investor_check_in:2026-12-12', raised_on=TODAY),
            dict(company_id='nimbus', kind='investor_check_in', title='Investor check-in', move='you',
                 due=None, key='nimbus:investor_check_in:none_on_record', raised_on=TODAY)])
        self.assertEqual(got['counts'], dict(late=3, due=0, due_soon=0))  # the one with no record is not "late"

    def test_due_comes_up_and_due_soon_does_not(self):
        self.assertEqual(len(calls(run([client(last_call='2026-09-30')]))), 1)          # due by Dec 30
        soon = run([client(last_call='2026-10-20')])                                    # due by Jan 20
        self.assertEqual((soon['clients'][0]['quarterly_call']['status'], calls(soon), soon['counts']),
                         ('due_soon', [], dict(late=0, due=0, due_soon=1)))

    def test_a_new_item_has_no_id(self):
        self.assertTrue(all('id' not in i for i in run()['new_items']))

    def test_one_open_item_per_client_per_kind(self):
        first = run()
        items = [saved(i, 'i%d' % n) for n, i in enumerate(first['new_items'])]
        again = run(items=items)
        self.assertEqual(again['new_items'], [])
        by_id = {c['company_id']: c for c in again['clients']}
        self.assertEqual(by_id['kestrel']['investor_check_in']['open_item'], 'i0')
        self.assertEqual(by_id['nimbus']['quarterly_call']['open_item'], 'i1')
        self.assertEqual(by_id['tern']['investor_check_in']['open_item'], 'i2')
        self.assertEqual(by_id['nimbus']['investor_check_in']['open_item'], 'i3')
        self.assertEqual(run(items=items, today='2027-01-15')['new_items'], [])  # weeks on, still the one item

    def test_an_open_item_made_by_hand_counts_too(self):
        by_hand = dict(id='i7', company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='them')
        got = run([NIMBUS], [by_hand])
        self.assertEqual((calls(got), got['clients'][0]['quarterly_call']['open_item']), ([], 'i7'))

    def test_an_open_item_of_the_other_kind_or_another_client_blocks_nothing(self):
        others = [dict(id='i1', company_id='nimbus', kind='investor_check_in', title='Investor check-in', move='you'),
                  dict(id='i2', company_id='kestrel', kind='quarterly_call', title='Quarterly call', move='you'),
                  dict(id='i3', company_id='nimbus', kind='deal', title='Venture loan', move='you',
                       stage='intro_call'),
                  dict(id='i4', company_id='nimbus', kind='request', title='Letter of credit', move='you')]
        self.assertEqual([i['key'] for i in run([NIMBUS], others)['new_items']], ['nimbus:quarterly_call:2026-12-02'])

    def test_an_item_done_before_the_date_on_record_caught_up_is_not_raised_again(self):
        done = dict(saved(calls(run([NIMBUS]))[0], 'i1'), move='done')
        got = run([NIMBUS], [done])
        self.assertEqual(calls(got), [])
        self.assertIsNone(got['clients'][0]['quarterly_call']['open_item'])
        self.assertEqual(got['clients'][0]['quarterly_call']['status'], 'late')  # the page still tells the truth

    def test_after_the_call_the_next_one_comes_up_a_quarter_later_with_a_new_key(self):
        done = dict(saved(calls(run([NIMBUS]))[0], 'i1'), move='done')
        called = dict(NIMBUS, last_call='2026-12-28')
        self.assertEqual(calls(run([called], [done], today='2026-12-29')), [])
        later = calls(run([called], [done], today='2027-03-20'))
        self.assertEqual([(i['key'], i['due']) for i in later], [('nimbus:quarterly_call:2027-03-28', '2027-03-28')])

    def test_a_done_item_without_a_key_does_not_block(self):
        old = dict(id='i1', company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='done')
        self.assertEqual(len(calls(run([NIMBUS], [old]))), 1)

    def test_running_twice_gives_the_same_answer_and_changes_nothing_it_was_given(self):
        clients, items = [dict(c) for c in CLIENTS], [dict(id='i7', company_id='tern', kind='request',
                                                           title='Wire limits', move='you')]
        before = ([dict(c) for c in clients], [dict(i) for i in items])
        self.assertEqual(run(clients, items), run(clients, items))
        self.assertEqual((clients, items), before)

    def test_the_key(self):
        self.assertEqual(key_for('nimbus', 'quarterly_call', '2026-12-02'), 'nimbus:quarterly_call:2026-12-02')


class NoInvestorContactOnRecord(TestCase):
    """Taylor, Dec 25: a client with no investor contact on record gets one raised."""

    def test_one_is_raised_with_no_due_date_because_none_is_known(self):
        got = run([NIMBUS])
        row = got['clients'][0]['investor_check_in']
        self.assertEqual((row['status'], row['due_by'], row['days_late']), ('no_record', None, 0))
        raised = [i for i in got['new_items'] if i['kind'] == 'investor_check_in']
        self.assertEqual(raised, [dict(company_id='nimbus', kind='investor_check_in', title='Investor check-in',
                                       move='you', due=None, key='nimbus:investor_check_in:none_on_record',
                                       raised_on=TODAY)])
        self.assertEqual((RAISED_WITHOUT_A_DATE, NO_DATE), (('investor_check_in',), 'none_on_record'))

    def test_only_the_investor_check_in_is_raised_without_a_date(self):
        self.assertEqual([i['kind'] for i in run([client()])['new_items']], ['investor_check_in'])

    def test_it_is_raised_once_open_or_done(self):
        item = saved(run([NIMBUS])['new_items'][-1], 'i9')
        self.assertEqual(item['kind'], 'investor_check_in')
        still_open = run([NIMBUS], [item], today='2027-02-01')
        self.assertEqual([i['kind'] for i in still_open['new_items']], ['quarterly_call'])
        self.assertEqual(still_open['clients'][0]['investor_check_in']['open_item'], 'i9')
        done = run([NIMBUS], [dict(item, move='done')], today='2027-02-01')
        self.assertEqual([i['kind'] for i in done['new_items']], ['quarterly_call'])

    def test_one_made_by_hand_and_still_open_stops_a_second(self):
        by_hand = dict(id='i4', company_id='nimbus', kind='investor_check_in', title='Investor check-in', move='them')
        self.assertEqual([i['kind'] for i in run([NIMBUS], [by_hand])['new_items']], ['quarterly_call'])

    def test_once_a_check_in_is_on_record_the_next_is_due_a_quarter_later(self):
        item = dict(saved(run([NIMBUS])['new_items'][-1], 'i9'), move='done')
        met = dict(NIMBUS, last_call='2026-12-20', last_investor_check_in='2026-12-20')
        self.assertEqual(run([met], [item], today='2027-02-01')['new_items'], [])
        later = run([met], [item], today='2027-03-10')['new_items']  # due by Mar 20, so "due" from Mar 6
        self.assertEqual([(i['kind'], i['due']) for i in later],
                         [('quarterly_call', '2027-03-20'), ('investor_check_in', '2027-03-20')])

    def test_a_dated_item_comes_before_the_one_with_no_date(self):
        self.assertIsNone(run()['new_items'][-1]['due'])

    def test_client_items_shows_it_with_no_due_date(self):
        item = saved(run([NIMBUS])['new_items'][-1], 'i9')
        page = client_items.client_items(authorize=YES, read_items=lambda: [item], read_actions=lambda: [],
                                         company_id='nimbus')
        self.assertEqual([(r['id'], r['kind'], r['move']) for r in page['items']], [('i9', 'investor_check_in', 'you')])


class Order(TestCase):
    def test_the_client_furthest_behind_is_first(self):
        # Kestrel's investor call was due by Sep 3, so it is furthest behind now that both are every quarter.
        self.assertEqual([c['company_id'] for c in run()['clients']], ['kestrel', 'nimbus', 'tern'])

    def test_late_then_due_then_due_soon_then_the_rest_by_name(self):
        clients = [client(company_id='a', name='Zephyr'), client(company_id='b', name='Alder'),
                   client(company_id='c', name='Soon Co', last_call='2026-10-20'),
                   client(company_id='d', name='Due Co', last_call='2026-09-30'),
                   client(company_id='e', name='Late Co', last_call='2026-09-01'),
                   client(company_id='f', name='Fine Co', last_call='2026-12-20')]
        self.assertEqual([c['name'] for c in run(clients)['clients']],
                         ['Late Co', 'Due Co', 'Soon Co', 'Fine Co', 'Alder', 'Zephyr'])

    def test_new_items_are_soonest_due_first(self):
        self.assertEqual([i['due'] for i in run()['new_items']], ['2026-09-03', '2026-12-02', '2026-12-12', None])


class Refused(TestCase):
    def test_bad_today(self):
        for today in ('2026-02-30', 'today', None, '2026-12-24T09:00'):
            with self.assertRaises(ValueError):
                run(today=today)

    def test_a_date_on_record_after_today_or_badly_written(self):
        for dates in (dict(last_call='2026-12-25'), dict(last_investor_check_in='2027-01-01'),
                      dict(client_since='2027-01-01'), dict(last_call='Nov 18'), dict(last_call='2026-11-31')):
            with self.assertRaises(ValueError):
                run([client(**dates)])

    def test_a_client_listed_twice_or_without_a_name(self):
        with self.assertRaises(ValueError):
            run([NIMBUS, dict(NIMBUS)])
        with self.assertRaises(ValueError):
            run([dict(NIMBUS, name=' ')])
        with self.assertRaises(ValueError):
            run([dict(NIMBUS, company_id=None)])

    def test_bad_items(self):
        item = dict(id='i1', company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='you')
        with self.assertRaises(ValueError):
            run(items=[item, dict(item)])
        with self.assertRaises(ValueError):
            run(items=[dict(item, move='later')])

    def test_personal_records(self):
        with self.assertRaises(ValueError):
            run([dict(NIMBUS, side='personal')])
        with self.assertRaises(ValueError):
            run(items=[dict(id='i1', company_id='x', kind='deal', title='Loan', move='you', side='personal')])
        self.assertEqual(len(calls(run([dict(NIMBUS, side='work')]))), 1)


class FitsClientItems(TestCase):
    def test_the_kinds_and_titles_are_client_items_own(self):
        self.assertTrue(set(KINDS) < set(client_items.KINDS))
        self.assertEqual((tuple(TITLES), tuple(LAST), tuple(MONTHS)), (KINDS, KINDS, KINDS))

    def test_a_saved_item_shows_on_the_client_page_and_is_counted_as_needing_him(self):
        items = [saved(i, 'i%d' % n) for n, i in enumerate(run()['new_items'])]
        page = client_items.client_items(authorize=YES, read_items=lambda: items, read_actions=lambda: [],
                                         company_id='nimbus')
        self.assertEqual(sorted((r['id'], r['kind'], r['title'], r['move']) for r in page['items']),
                         [('i1', 'quarterly_call', 'Quarterly call', 'you'),
                          ('i3', 'investor_check_in', 'Investor check-in', 'you')])
        self.assertEqual((page['needs_you'], page['in_pipeline']), (2, False))  # two items at one client count twice
        self.assertEqual(client_items.needs_you(authorize=YES, read_items=lambda: items), 4)

    def test_nothing_in_the_result_is_a_message_or_a_booking(self):
        for item in run()['new_items']:
            self.assertEqual(sorted(item), ['company_id', 'due', 'key', 'kind', 'move', 'raised_on', 'title'])
