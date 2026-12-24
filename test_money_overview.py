import copy
import inspect
import re
from pathlib import Path
from unittest import TestCase
import money_overview as m
from money_overview import (money_overview, summary_for_model, propose_connection, confirm_connection, KINDS,
                            INVESTMENTS, READ_ONLY, LATER_NOTE, STOCK_NOTE, UNKNOWN, MAX_LINES, MAX_CATEGORIES)

YES = lambda: True
TODAY = '2026-12-24'
# Made-up accounts and amounts throughout, the prototype's. No real money data.


def account(id, label, kind, dollars, approved_on='2026-12-01', as_of=TODAY, **more):
    got = dict(id=id, label=label, kind=kind, balance_cents=None if dollars is None else dollars * 100,
               as_of=as_of if dollars is not None else None, access='read_only', approved_on=approved_on)
    got.update(more)
    return got


def accounts():
    return [account('a1', 'Checking', 'cash', 8200), account('a2', 'Brokerage', 'brokerage', 41000),
            account('a3', '401(k)', 'retirement', 63000), account('a4', 'Roth IRA', 'retirement', 22000),
            account('a5', 'Employee stock', 'company_stock', 15000),
            account('a6', 'Credit cards', 'credit_card', -2300)]


def spend(category, dollars, last=None, **more):
    return dict(category=category, cents=None if dollars is None else dollars * 100,
                last_month_cents=None if last is None else last * 100, **more)


def spending():
    return [spend('Travel', 900, 880), spend('Dining', 620, 400), spend('Groceries', 410, 420),
            spend('Subscriptions', 118, 118)]


USUAL = object()


def store(accts=USUAL, spent=USUAL, **more):
    got = dict(side='personal', accounts=accounts() if accts is USUAL else accts,
               spending=spending() if spent is USUAL else spent, spending_month='2026-12')
    got.update(more)
    return got


def page(data=None, day=TODAY):
    data = store() if data is None else data
    return money_overview(authorize=YES, read_money=lambda: copy.deepcopy(data), today=day)


def lines(data=None):
    data = store() if data is None else data
    return summary_for_model(authorize=YES, read_money=lambda: copy.deepcopy(data), today=TODAY)['lines']


def propose(label='Savings', kind='cash', data=None):
    data = store() if data is None else data
    return propose_connection(authorize=YES, read_money=lambda: copy.deepcopy(data), label=label, kind=kind,
                              today=TODAY)


def confirm(proposal, confirmed=True, day=TODAY):
    return confirm_connection(authorize=YES, proposal=proposal, confirmed=confirmed, today=day)


def walk(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from walk(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from walk(v)
    else:
        yield value


class Owner(TestCase):
    def test_owner_is_checked_before_anything_is_read(self):
        def never():
            raise AssertionError('read before the owner check')
        for answer in (False, None, 'yes', 1):
            no = lambda: answer
            with self.assertRaises(PermissionError):
                money_overview(authorize=no, read_money=never, today=TODAY)
            with self.assertRaises(PermissionError):
                summary_for_model(authorize=no, read_money=never, today=TODAY)
            with self.assertRaises(PermissionError):
                propose_connection(authorize=no, read_money=never, label='Savings', kind='cash', today=TODAY)
            with self.assertRaises(PermissionError):
                confirm_connection(authorize=no, proposal=propose(), confirmed=True, today=TODAY)

    def test_the_reader_s_records_are_not_changed(self):
        data = store()
        before = copy.deepcopy(data)
        money_overview(authorize=YES, read_money=lambda: data, today=TODAY)
        summary_for_model(authorize=YES, read_money=lambda: data, today=TODAY)
        self.assertEqual(data, before)


class PersonalOnly(TestCase):
    def test_the_reply_must_say_personal(self):
        for side in ('work', None, 'both'):
            with self.assertRaises(ValueError):
                page(store(side=side))
        data = store()
        del data['side']
        with self.assertRaises(ValueError):
            page(data)

    def test_a_record_marked_for_work_is_refused(self):
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Checking', 'cash', 8200, side='work')]))
        with self.assertRaises(ValueError):
            page(store(spent=[spend('Dining', 620, side='work')]))
        with self.assertRaises(ValueError):
            lines(store(spent=[spend('Dining', 620, side='work')]))
        with self.assertRaises(ValueError):
            confirm(dict(propose(), side='work'))

    def test_the_page_says_whose_it_is(self):
        got = page()
        self.assertEqual((got['side'], got['agent'], got['day'], got['note']), ('personal', 'caesar', TODAY, LATER_NOTE))


class ReadOnly(TestCase):
    def test_an_account_that_is_not_read_only_stops_the_page(self):
        for access in ('read_write', 'trade', 'transfer', None, '', 'READ_ONLY', True):
            with self.assertRaises(ValueError, msg=repr(access)):
                page(store([account('a1', 'Checking', 'cash', 8200, access=access)]))
        data = store()
        del data['accounts'][2]['access']
        with self.assertRaises(ValueError):
            page(data)

    def test_it_stops_the_page_even_for_an_account_waiting_for_his_ok(self):
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Checking', 'cash', 8200, approved_on=None, access='read_write')]))

    def test_every_row_shown_says_read_only(self):
        self.assertEqual({r['access'] for r in page()['accounts']}, {READ_ONLY})

    def test_the_file_has_no_way_to_move_money_or_reach_anything(self):
        source = Path(m.__file__).read_text()
        self.assertEqual(re.findall(r'^(?:from|import) (\w+)', source, re.M), ['re', 'datetime'])
        for word in ('open(', 'requests', 'urllib', 'socket', 'subprocess', 'password', 'token', 'api_key', 'plaid'):
            self.assertNotIn(word, source.lower())
        public = [n for n, f in inspect.getmembers(m, inspect.isfunction) if not n.startswith('_')]
        self.assertEqual(public, ['confirm_connection', 'money_overview', 'propose_connection', 'summary_for_model'])
        for name in public:
            for verb in ('pay', 'transfer', 'buy', 'sell', 'trade', 'send', 'move', 'order', 'connect_'):
                self.assertNotIn(verb, name.replace('connection', ''))

    def test_nothing_returned_is_an_instruction_to_act(self):
        for got in (page(), propose(), confirm(propose())):
            for value in walk(got):
                self.assertNotIn(value, ('buy', 'sell', 'transfer', 'pay', 'trade'))


class EachConnectionNeedsHisOk(TestCase):
    def test_an_account_without_his_ok_is_not_shown_and_not_added_up(self):
        data = store([account('a1', 'Checking', 'cash', 8200),
                      account('a2', 'Brokerage', 'brokerage', 41000, approved_on=None)])
        got = page(data)
        self.assertEqual([r['label'] for r in got['accounts']], ['Checking'])
        self.assertEqual((got['total_cents'], got['total_text']), (820000, '$8,200'))
        self.assertEqual((got['waiting_for_ok'], got['waiting_line']), (['Brokerage'], 'Waiting for your OK: Brokerage'))
        self.assertIsNone(got['investments'])

    def test_its_balance_appears_nowhere_on_the_page(self):
        data = store([account('a2', 'Brokerage', 'brokerage', 41000, approved_on=None)])
        got = page(data)
        seen = list(walk(got))
        self.assertNotIn(4100000, seen)
        self.assertFalse([v for v in seen if isinstance(v, str) and '41,000' in v])
        self.assertEqual((got['accounts'], got['total_cents']), ([], None))

    def test_an_ok_dated_after_today_is_refused(self):
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Checking', 'cash', 8200, approved_on='2026-12-25')]))

    def test_no_accounts_waiting_means_no_line(self):
        self.assertEqual((page()['waiting_for_ok'], page()['waiting_line']), ([], None))

    def test_a_proposal_changes_nothing_and_waits_for_him(self):
        got = propose('Savings', 'cash')
        self.assertEqual(got, dict(label='Savings', kind='cash', access='read_only', proposed_on=TODAY,
                                   side='personal', agent='caesar', needs_confirmation=True, needs_taylor=True,
                                   line='Connect Savings, read-only? You set it up yourself; '
                                        'nothing is connected for you.'))
        self.assertNotIn('approved_on', got)

    def test_an_account_already_there_is_not_proposed_again(self):
        self.assertIsNone(propose('Checking'))
        self.assertIsNone(propose('  checking '))
        waiting = store([account('a2', 'Brokerage', 'brokerage', None, approved_on=None)])
        self.assertIsNone(propose('Brokerage', 'brokerage', waiting))

    def test_a_proposal_must_be_for_a_known_kind_and_a_plain_name(self):
        for kind in ('crypto', None, 'CASH'):
            with self.assertRaises(ValueError):
                propose('Savings', kind)
        for label in ('', '   ', 'Checking 12345678', None):
            with self.assertRaises(ValueError):
                propose(label)

    def test_only_an_exact_yes_records_his_ok(self):
        for answer in (False, None, 'yes', 1, 'true'):
            self.assertIsNone(confirm(propose(), answer))
        self.assertEqual(confirm(propose()), dict(label='Savings', kind='cash', access='read_only',
                                                  approved_on=TODAY, side='personal', agent='caesar'))

    def test_his_ok_can_only_be_for_read_only(self):
        for change in (dict(access='read_write'), dict(access=None), dict(needs_confirmation=False),
                       dict(kind='crypto'), dict(label=' ')):
            with self.assertRaises(ValueError, msg=change):
                confirm(dict(propose(), **change))
        for bad in (None, 'Savings', [propose()]):
            with self.assertRaises(ValueError):
                confirm(bad)

    def test_one_yes_covers_one_account(self):
        with self.assertRaises(ValueError):
            confirm([propose('Savings'), propose('Brokerage two', 'brokerage')])
        self.assertEqual(sorted(confirm(propose())), ['access', 'agent', 'approved_on', 'kind', 'label', 'side'])

    def test_a_proposal_from_the_future_is_refused(self):
        with self.assertRaises(ValueError):
            confirm(propose(), day='2026-12-23')

    def test_the_saved_ok_is_what_the_page_then_reads(self):
        ok = confirm(propose('Savings', 'cash'))
        saved = dict(id='a9', balance_cents=120000, as_of=TODAY, **{k: ok[k] for k in ('label', 'kind', 'access', 'approved_on')})
        got = page(store([saved]))
        self.assertEqual([(r['label'], r['text']) for r in got['accounts']], [('Savings', '$1,200')])


class SummariesOnly(TestCase):
    def test_an_account_carrying_more_than_a_summary_is_refused_whole(self):
        for extra in ('account_number', 'routing_number', 'transactions', 'holdings', 'username', 'password',
                      'token', 'last4', 'institution_id'):
            with self.assertRaises(ValueError, msg=extra):
                page(store([account('a1', 'Checking', 'cash', 8200, **{extra: 'x'})]))

    def test_the_refusal_does_not_repeat_what_it_refused(self):
        try:
            page(store([account('a1', 'Checking', 'cash', 8200, account_number='000123456789')]))
        except ValueError as error:
            self.assertNotIn('000123456789', str(error))
            self.assertIn('account_number', str(error))
        else:
            self.fail('accepted an account number')

    def test_a_spending_row_carrying_more_is_refused(self):
        for extra in ('merchant', 'transactions', 'card', 'date'):
            with self.assertRaises(ValueError, msg=extra):
                page(store(spent=[spend('Dining', 620, **{extra: 'x'})]))

    def test_a_label_that_looks_like_an_account_number_is_refused(self):
        for label in ('Checking 4821', 'x9912345', ''):
            with self.assertRaises(ValueError):
                page(store([account('a1', label, 'cash', 8200)]))
        page(store([account('a1', '401(k)', 'retirement', 63000)]))      # a short number in a name is fine

    def test_a_kind_of_spending_is_a_plain_name(self):
        for category in ('Dinner at Example Grill 12/20', 'Dining $620', '', 'x' * 40, '4821'):
            with self.assertRaises(ValueError, msg=category):
                page(store(spent=[spend(category, 100)]))

    def test_too_many_kinds_of_spending_is_not_a_summary(self):
        many = [spend('Kind ' + 'abcdefghijklmnopqrstuvwxyz'[i], 10) for i in range(MAX_CATEGORIES + 1)]
        with self.assertRaises(ValueError):
            page(store(spent=many))
        page(store(spent=many[:MAX_CATEGORIES]))

    def test_rows_on_the_page_hold_only_the_few_fields(self):
        got = page()
        self.assertEqual(sorted(got['accounts'][0]), ['access', 'as_of', 'balance_cents', 'detail', 'id', 'kind',
                                                      'label', 'text', 'trade_ideas'])
        self.assertEqual(sorted(got['spending']['rows'][0]), ['category', 'cents', 'text'])


class NoNumbersInvented(TestCase):
    def test_the_prototype_s_totals(self):
        got = page()
        self.assertEqual((got['total_cents'], got['total_text']), (14690000, '$146,900'))
        self.assertEqual([(r['label'], r['text']) for r in got['accounts']],
                         [('Checking', '$8,200'), ('Brokerage', '$41,000'), ('401(k)', '$63,000'),
                          ('Roth IRA', '$22,000'), ('Employee stock', '$15,000'), ('Credit cards', '\u2212$2,300')])
        inv = got['investments']
        self.assertEqual((inv['total_cents'], inv['total_text']), (14100000, '$141,000'))
        self.assertEqual([(r['label'], r['percent']) for r in inv['rows']],
                         [('Brokerage', 29), ('401(k)', 45), ('Roth IRA', 16), ('Employee stock', 11)])

    def test_investments_are_the_four_kinds_the_prototype_adds_up(self):
        self.assertEqual(INVESTMENTS, ('brokerage', 'retirement', 'company_stock'))
        self.assertEqual(set(INVESTMENTS) | {'cash', 'credit_card'}, set(KINDS))

    def test_a_total_with_a_part_missing_is_left_out_and_says_which(self):
        data = store()
        data['accounts'][3] = account('a4', 'Roth IRA', 'retirement', None)
        got = page(data)
        self.assertEqual((got['total_cents'], got['total_text'], got['missing']), (None, None, ['Roth IRA']))
        row = got['accounts'][3]
        self.assertEqual((row['balance_cents'], row['text'], row['detail'], row['as_of']), (None, None, UNKNOWN, None))
        inv = got['investments']
        self.assertEqual((inv['total_cents'], inv['missing']), (None, ['Roth IRA']))
        self.assertEqual([r['percent'] for r in inv['rows']], [None] * 4)
        self.assertEqual(got['accounts'][0]['text'], '$8,200')       # what is known is still shown

    def test_a_missing_balance_is_never_zero(self):
        got = page(store([account('a1', 'Checking', 'cash', None)]))
        self.assertNotIn(0, [got['total_cents'], got['accounts'][0]['balance_cents']])

    def test_a_real_zero_is_a_balance(self):
        got = page(store([account('a1', 'Checking', 'cash', 0)]))
        self.assertEqual((got['total_cents'], got['total_text'], got['accounts'][0]['text']), (0, '$0', '$0'))

    def test_the_total_is_as_old_as_its_oldest_balance(self):
        data = store()
        data['accounts'][2]['as_of'] = '2026-12-19'
        got = page(data)
        self.assertEqual((got['total_as_of'], got['investments']['as_of']), ('2026-12-19', '2026-12-19'))
        self.assertEqual(got['accounts'][0]['as_of'], TODAY)

    def test_a_balance_needs_its_date_and_not_one_after_today(self):
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Checking', 'cash', 8200, as_of=None)]))
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Checking', 'cash', 8200, as_of='2026-12-25')]))

    def test_amounts_are_whole_cents_and_nothing_else(self):
        for bad in (8200.0, '8200', '$8,200', True, [820000]):
            with self.assertRaises(ValueError, msg=repr(bad)):
                page(store([dict(account('a1', 'Checking', 'cash', 1), balance_cents=bad)]))
            with self.assertRaises(ValueError, msg=repr(bad)):
                page(store(spent=[dict(spend('Dining', 1), cents=bad)]))

    def test_cents_are_kept_and_shown(self):
        got = page(store([dict(account('a1', 'Checking', 'cash', 1), balance_cents=11850),
                          dict(account('a6', 'Credit cards', 'credit_card', 1), balance_cents=-5)]))
        self.assertEqual([r['text'] for r in got['accounts']], ['$118.50', '\u2212$0.05'])
        self.assertEqual(got['total_cents'], 11845)

    def test_no_share_is_worked_out_of_a_total_that_is_not_above_zero(self):
        got = page(store([account('a2', 'Brokerage', 'brokerage', 0)]))
        self.assertEqual(got['investments']['rows'][0]['percent'], None)

    def test_accounts_that_could_not_be_read(self):
        got = page(store(None))
        self.assertEqual((got['known'], got['accounts'], got['total_cents'], got['investments']),
                         (False, [], None, None))
        self.assertEqual(page(store([]))['known'], True)
        self.assertIsNone(page(store([]))['total_cents'])           # no accounts: no total, not $0

    def test_nothing_is_carried_forward_or_projected(self):
        """The page for another day is built only from what the reader hands over for it."""
        source = Path(m.__file__).read_text().lower()
        for word in ('estimate(', 'project(', 'forecast', 'interpolat', 'average'):
            self.assertNotIn(word, source)

    def test_duplicates_and_unknown_kinds_are_refused(self):
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Checking', 'cash', 1), account('a1', 'Savings', 'cash', 1)]))
        with self.assertRaises(ValueError):
            page(store([account('a1', 'Coins', 'crypto', 1)]))
        with self.assertRaises(ValueError):
            page(store(spent=[spend('Dining', 1), spend('dining', 2)]))


class Spending(TestCase):
    def test_the_prototype_s_month_largest_first(self):
        got = page()['spending']
        self.assertEqual(got['month'], '2026-12')
        self.assertEqual([(r['category'], r['text']) for r in got['rows']],
                         [('Travel', '$900'), ('Dining', '$620'), ('Groceries', '$410'), ('Subscriptions', '$118')])
        self.assertEqual((got['total_cents'], got['total_text']), (204800, '$2,048'))

    def test_a_kind_with_no_amount_is_left_off_and_the_total_is_not_given(self):
        got = page(store(spent=[spend('Travel', 900), spend('Dining', None)]))['spending']
        self.assertEqual([r['category'] for r in got['rows']], ['Travel'])
        self.assertIsNone(got['total_cents'])

    def test_spending_that_could_not_be_read_is_none_not_zero(self):
        self.assertIsNone(page(store(spent=None))['spending'])
        got = page(store(spent=[]))['spending']
        self.assertEqual((got['rows'], got['total_cents']), ([], None))

    def test_spending_needs_its_month(self):
        for month in (None, '2026-13', 'December', '2026-12-01', '2027-01'):
            with self.assertRaises(ValueError, msg=month):
                page(store(spending_month=month))

    def test_money_spent_is_never_negative(self):
        with self.assertRaises(ValueError):
            page(store(spent=[spend('Dining', -5)]))


class WhatTheModelGets(TestCase):
    def test_short_sentences_with_a_kind_and_a_direction(self):
        self.assertEqual(lines(), ['Dining is up this month'])       # 620 against 400; the rest within a tenth

    def test_biggest_change_first_and_no_more_than_three(self):
        data = store(spent=[spend('Travel', 900, 600), spend('Dining', 620, 200), spend('Groceries', 200, 420),
                            spend('Subscriptions', 300, 118), spend('Gifts', 500, 100)])
        got = lines(data)
        self.assertEqual(len(got), MAX_LINES)
        self.assertEqual(got, ['Gifts is up this month', 'Dining is up this month', 'Subscriptions is up this month'])

    def test_down_is_said_too(self):
        self.assertEqual(lines(store(spent=[spend('Groceries', 200, 420)])), ['Groceries is down this month'])

    def test_no_line_holds_a_digit_an_amount_or_an_account(self):
        data = store(spent=[spend('Travel', 900, 600), spend('Dining', 620, 200), spend('Groceries', 200, 420)])
        got = summary_for_model(authorize=YES, read_money=lambda: data, today=TODAY)
        self.assertEqual(sorted(got), ['agent', 'lines', 'side'])
        for line in got['lines']:
            self.assertNotRegex(line, r'[\d$%]')
            for a in accounts():
                self.assertNotIn(a['label'], line)

    def test_nothing_to_compare_means_no_line(self):
        self.assertEqual(lines(store(spent=[spend('Dining', 620)])), [])               # no last month
        self.assertEqual(lines(store(spent=[spend('Dining', 620, 0)])), [])            # nothing last month
        self.assertEqual(lines(store(spent=[spend('Dining', None, 400)])), [])         # this month not known
        self.assertEqual(lines(store(spent=None)), [])

    def test_a_change_within_a_tenth_is_not_mentioned(self):
        self.assertEqual(lines(store(spent=[spend('Dining', 110, 100), spend('Travel', 90, 100)])), [])
        self.assertEqual(lines(store(spent=[spend('Dining', 111, 100)])), ['Dining is up this month'])

    def test_balances_do_not_reach_the_model_even_when_accounts_are_there(self):
        got = summary_for_model(authorize=YES, read_money=lambda: store(), today=TODAY)
        self.assertEqual([v for v in walk(got) if isinstance(v, int)], [])

    def test_the_same_refusals_apply(self):
        with self.assertRaises(ValueError):
            lines(store([account('a1', 'Checking', 'cash', 1, access='read_write')]))
        with self.assertRaises(ValueError):
            lines(store(spent=[spend('Dining', 620, merchant='Example Grill')]))


class CompanyStock(TestCase):
    def test_it_is_shown_and_never_gets_a_trade_idea(self):
        got = page()
        by = {r['label']: r['trade_ideas'] for r in got['accounts']}
        self.assertEqual(by['Employee stock'], False)
        self.assertEqual([k for k, v in by.items() if v is False], ['Employee stock'])
        self.assertEqual(got['stock_note'], STOCK_NOTE)

    def test_no_company_stock_no_note(self):
        self.assertIsNone(page(store([account('a1', 'Checking', 'cash', 8200)]))['stock_note'])


class Dates(TestCase):
    def test_today_must_be_a_real_day_written_one_way(self):
        for bad in ('20261224', '2026-02-30', '12/24/2026', '2026-12-24T07:00'):
            with self.assertRaises(ValueError):
                page(day=bad)

    def test_the_reply_must_be_a_dictionary(self):
        for bad in (None, [], 'money'):
            with self.assertRaises(ValueError):
                money_overview(authorize=YES, read_money=lambda: bad, today=TODAY)
