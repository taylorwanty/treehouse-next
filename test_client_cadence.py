from unittest import TestCase

import client_items
from client_cadence import (cadence, add_months, key_for, KINDS, TITLES, LAST, MONTHS, STATUSES, COMES_UP,
                            DUE_DAYS, SOON_DAYS)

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
                          got['kestrel']['investor_check_in']['due_by']), ('late', '2026-12-03'))  # "Due now."
        self.assertEqual(got['nimbus']['investor_check_in'], dict(
            last=None, counted_from=None, due_by=None, status='no_record', days_late=0, weeks_late=0,
            open_item=None))  # "No investor contact on record."
        self.assertEqual([got['tern'][k]['status'] for k in KINDS], ['not_due', 'not_due'])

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
        self.assertEqual(MONTHS, dict(quarterly_call=3, investor_check_in=6))
        both = client(last_call='2026-01-10', last_investor_check_in='2026-01-10')
        self.assertEqual(one(both, 'quarterly_call', today='2026-02-01')['due_by'], '2026-04-10')
        self.assertEqual(one(both, 'investor_check_in', today='2026-02-01')['due_by'], '2026-07-10')

    def test_a_new_clients_first_call_counts_from_the_day_they_became_one(self):
        got = one(client(client_since='2026-09-20'))
        self.assertEqual((got['last'], got['counted_from'], got['due_by'], got['status']),
                         (None, 'client_since', '2026-12-20', 'late'))

    def test_a_check_in_never_counts_from_the_client_date(self):
        self.assertEqual(one(client(client_since='2020-01-01'), 'investor_check_in')['status'], 'no_record')

    def test_no_date_at_all_is_no_record_and_nothing_is_made_up(self):
        got = run([client()])
        self.assertEqual([got['clients'][0][k]['status'] for k in KINDS], ['no_record', 'no_record'])
        self.assertEqual((got['new_items'], got['counts']), ([], dict(late=0, due=0, due_soon=0)))

    def test_every_status_it_gives_is_a_known_one(self):
        for c in run()['clients']:
            for kind in KINDS:
                self.assertIn(c[kind]['status'], STATUSES)
        self.assertTrue(set(COMES_UP) < set(STATUSES))


class ComesUp(TestCase):
    def test_late_and_due_come_up_and_nothing_else_does(self):
        got = run()
        self.assertEqual(got['new_items'], [
            dict(company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='you', due='2026-12-02',
                 key='nimbus:quarterly_call:2026-12-02', raised_on=TODAY),
            dict(company_id='kestrel', kind='investor_check_in', title='Investor check-in', move='you',
                 due='2026-12-03', key='kestrel:investor_check_in:2026-12-03', raised_on=TODAY)])
        self.assertEqual(got['counts'], dict(late=2, due=0, due_soon=0))

    def test_due_comes_up_and_due_soon_does_not(self):
        self.assertEqual(len(run([client(last_call='2026-09-30')])['new_items']), 1)   # due by Dec 30
        soon = run([client(last_call='2026-10-20')])                                    # due by Jan 20
        self.assertEqual((soon['clients'][0]['quarterly_call']['status'], soon['new_items'], soon['counts']),
                         ('due_soon', [], dict(late=0, due=0, due_soon=1)))

    def test_a_new_item_has_no_id(self):
        self.assertTrue(all('id' not in i for i in run()['new_items']))

    def test_one_open_item_per_client_per_kind(self):
        first = run()
        items = [saved(i, 'i%d' % n) for n, i in enumerate(first['new_items'])]
        again = run(items=items)
        self.assertEqual(again['new_items'], [])
        by_id = {c['company_id']: c for c in again['clients']}
        self.assertEqual(by_id['nimbus']['quarterly_call']['open_item'], 'i0')
        self.assertEqual(by_id['kestrel']['investor_check_in']['open_item'], 'i1')
        self.assertEqual(run(items=items, today='2027-01-15')['new_items'], [])  # weeks on, still the one item

    def test_an_open_item_made_by_hand_counts_too(self):
        by_hand = dict(id='i7', company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='them')
        got = run([NIMBUS], [by_hand])
        self.assertEqual((got['new_items'], got['clients'][0]['quarterly_call']['open_item']), ([], 'i7'))

    def test_an_open_item_of_the_other_kind_or_another_client_blocks_nothing(self):
        others = [dict(id='i1', company_id='nimbus', kind='investor_check_in', title='Investor check-in', move='you'),
                  dict(id='i2', company_id='kestrel', kind='quarterly_call', title='Quarterly call', move='you'),
                  dict(id='i3', company_id='nimbus', kind='deal', title='Venture loan', move='you',
                       stage='intro_call'),
                  dict(id='i4', company_id='nimbus', kind='request', title='Letter of credit', move='you')]
        self.assertEqual([i['key'] for i in run([NIMBUS], others)['new_items']], ['nimbus:quarterly_call:2026-12-02'])

    def test_an_item_done_before_the_date_on_record_caught_up_is_not_raised_again(self):
        done = dict(saved(run([NIMBUS])['new_items'][0], 'i1'), move='done')
        got = run([NIMBUS], [done])
        self.assertEqual(got['new_items'], [])
        self.assertIsNone(got['clients'][0]['quarterly_call']['open_item'])
        self.assertEqual(got['clients'][0]['quarterly_call']['status'], 'late')  # the page still tells the truth

    def test_after_the_call_the_next_one_comes_up_a_quarter_later_with_a_new_key(self):
        done = dict(saved(run([NIMBUS])['new_items'][0], 'i1'), move='done')
        called = dict(NIMBUS, last_call='2026-12-28')
        self.assertEqual(run([called], [done], today='2026-12-29')['new_items'], [])
        later = run([called], [done], today='2027-03-20')['new_items']
        self.assertEqual([(i['key'], i['due']) for i in later], [('nimbus:quarterly_call:2027-03-28', '2027-03-28')])

    def test_a_done_item_without_a_key_does_not_block(self):
        old = dict(id='i1', company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='done')
        self.assertEqual(len(run([NIMBUS], [old])['new_items']), 1)

    def test_running_twice_gives_the_same_answer_and_changes_nothing_it_was_given(self):
        clients, items = [dict(c) for c in CLIENTS], [dict(id='i7', company_id='tern', kind='request',
                                                           title='Wire limits', move='you')]
        before = ([dict(c) for c in clients], [dict(i) for i in items])
        self.assertEqual(run(clients, items), run(clients, items))
        self.assertEqual((clients, items), before)

    def test_the_key(self):
        self.assertEqual(key_for('nimbus', 'quarterly_call', '2026-12-02'), 'nimbus:quarterly_call:2026-12-02')


class Order(TestCase):
    def test_the_client_furthest_behind_is_first(self):
        self.assertEqual([c['company_id'] for c in run()['clients']], ['nimbus', 'kestrel', 'tern'])

    def test_late_then_due_then_due_soon_then_the_rest_by_name(self):
        clients = [client(company_id='a', name='Zephyr'), client(company_id='b', name='Alder'),
                   client(company_id='c', name='Soon Co', last_call='2026-10-20'),
                   client(company_id='d', name='Due Co', last_call='2026-09-30'),
                   client(company_id='e', name='Late Co', last_call='2026-09-01'),
                   client(company_id='f', name='Fine Co', last_call='2026-12-20')]
        self.assertEqual([c['name'] for c in run(clients)['clients']],
                         ['Late Co', 'Due Co', 'Soon Co', 'Fine Co', 'Alder', 'Zephyr'])

    def test_new_items_are_soonest_due_first(self):
        self.assertEqual([i['due'] for i in run()['new_items']], ['2026-12-02', '2026-12-03'])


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
        self.assertEqual(len(run([dict(NIMBUS, side='work')])['new_items']), 1)


class FitsClientItems(TestCase):
    def test_the_kinds_and_titles_are_client_items_own(self):
        self.assertTrue(set(KINDS) < set(client_items.KINDS))
        self.assertEqual((tuple(TITLES), tuple(LAST), tuple(MONTHS)), (KINDS, KINDS, KINDS))

    def test_a_saved_item_shows_on_the_client_page_and_is_counted_as_needing_him(self):
        items = [saved(i, 'i%d' % n) for n, i in enumerate(run()['new_items'])]
        page = client_items.client_items(authorize=YES, read_items=lambda: items, read_actions=lambda: [],
                                         company_id='nimbus')
        self.assertEqual([(r['id'], r['kind'], r['title'], r['move']) for r in page['items']],
                         [('i0', 'quarterly_call', 'Quarterly call', 'you')])
        self.assertEqual((page['needs_you'], page['in_pipeline']), (1, False))
        self.assertEqual(client_items.needs_you(authorize=YES, read_items=lambda: items), 2)

    def test_nothing_in_the_result_is_a_message_or_a_booking(self):
        for item in run()['new_items']:
            self.assertEqual(sorted(item), ['company_id', 'due', 'key', 'kind', 'move', 'raised_on', 'title'])
