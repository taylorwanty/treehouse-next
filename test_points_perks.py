from unittest import TestCase
from points_perks import points_perks, credit_state, reminder_due, compare, REMIND_AT, KINDS

YES = lambda: True
TODAY = '2026-12-05'
# Made-up numbers throughout.
BAL = [dict(id='b3', program='Airline program', kind='airline_miles', balance=61500, as_of='2026-11-20', source='screenshot'),
       dict(id='b1', program='Travel card', kind='card_points', balance=84200, as_of='2026-12-01', source='told'),
       dict(id='b2', program='Hotel program', kind='hotel_points', balance=212000, as_of='2026-08-01', source='told')]


def credit(id, ends='2026-12-31', amount=15000, used=0, **more):
    return dict(id=id, name='Credit ' + id, card='Travel card', amount_cents=amount, used_cents=used, ends=ends, **more)


CRED = [credit('c1'), credit('c2', amount=30000, used=18000), credit('c4', '2027-03-14', amount=None),
        credit('c5', '2026-11-30'), credit('c6', used=15000), credit('c7', marked_used=True)]


def page(credits=CRED, balances=BAL, today=TODAY):
    return points_perks(authorize=YES, read_balances=lambda: list(balances), read_credits=lambda: list(credits), today=today)


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                points_perks(authorize=lambda: answer, read_balances=reader, read_credits=reader, today=TODAY)
        self.assertEqual(calls, [])


class Credits(TestCase):
    def test_states(self):
        self.assertEqual(credit_state(credit('c'), TODAY), dict(state='ends_soon', left_cents=15000, days_left=26))
        self.assertEqual(credit_state(credit('c', amount=30000, used=18000), TODAY), dict(state='ends_soon', left_cents=12000, days_left=26))
        self.assertEqual(credit_state(credit('c', '2027-03-14', amount=None), TODAY), dict(state='open', left_cents=None, days_left=99))
        self.assertEqual(credit_state(credit('c', '2026-12-04'), TODAY)['state'], 'ended')
        self.assertEqual(credit_state(credit('c', used=15000), TODAY), dict(state='used', left_cents=0, days_left=26))
        self.assertEqual(credit_state(credit('c', marked_used=True), TODAY), dict(state='used', left_cents=0, days_left=26))
        self.assertEqual(credit_state(credit('c', amount=None, marked_used=True), TODAY)['left_cents'], None)

    def test_edges(self):
        self.assertEqual(credit_state(credit('c', TODAY), TODAY), dict(state='ends_soon', left_cents=15000, days_left=0))  # last day still counts
        self.assertEqual(credit_state(credit('c', '2027-01-04'), TODAY)['state'], 'ends_soon')  # 30 days
        self.assertEqual(credit_state(credit('c', '2027-01-05'), TODAY)['state'], 'open')       # 31 days
        self.assertEqual(credit_state(credit('c', '2026-11-01', marked_used=True), TODAY)['state'], 'used')  # used wins over ended
        self.assertEqual(credit_state(credit('c', marked_used='yes'), TODAY)['state'], 'ends_soon')

    def test_bad_credit(self):
        for bad in (dict(used=15001), dict(used=-1), dict(amount=-5), dict(used=1.5), dict(amount=True), dict(ends='2026-13-01'),
                    dict(ends='20261231'), dict(ends='Dec 31')):
            with self.assertRaises(ValueError): credit_state(credit('c', **bad), TODAY)
        with self.assertRaises(ValueError): credit_state(credit('c'), 'today')

    def test_page_order_and_count(self):
        r = page()
        self.assertEqual([(c['id'], c['state']) for c in r['credits']],
                         [('c1', 'ends_soon'), ('c2', 'ends_soon'), ('c4', 'open'), ('c6', 'used'), ('c7', 'used'), ('c5', 'ended')])
        self.assertEqual(r['ending_soon'], 2)
        self.assertEqual(r['credits'][1], dict(id='c2', name='Credit c2', card='Travel card', ends='2026-12-31',
                                               benefit_checked=None, state='ends_soon', left_cents=12000, days_left=26))

    def test_benefit_check_date_is_kept_and_checked(self):
        self.assertEqual(page([credit('c', benefit_checked='2026-12-01')])['credits'][0]['benefit_checked'], '2026-12-01')
        with self.assertRaises(ValueError): page([credit('c', benefit_checked='last week')])

    def test_duplicates_refused(self):
        with self.assertRaises(ValueError): page([credit('c'), credit('c')])
        with self.assertRaises(ValueError): page(balances=BAL + [dict(BAL[0])])


class Reminders(TestCase):
    def test_steps(self):
        self.assertEqual(REMIND_AT, (30, 7, 1))
        c = credit('c')  # ends Dec 31
        self.assertFalse(reminder_due(c, '2026-11-30'))  # 31 days left
        self.assertTrue(reminder_due(c, '2026-12-01'))   # 30
        self.assertTrue(reminder_due(c, '2026-12-24'))   # 7
        self.assertTrue(reminder_due(c, '2026-12-30'))   # 1
        self.assertTrue(reminder_due(c, '2026-12-31'))   # last day, never reminded

    def test_one_reminder_per_step(self):
        c = credit('c', last_reminded='2026-12-01')
        for day in ('2026-12-01', '2026-12-02', '2026-12-23'):
            self.assertFalse(reminder_due(c, day), day)
        self.assertTrue(reminder_due(c, '2026-12-24'))
        c = credit('c', last_reminded='2026-12-24')
        self.assertFalse(reminder_due(c, '2026-12-29'))
        self.assertTrue(reminder_due(c, '2026-12-30'))
        self.assertFalse(reminder_due(credit('c', last_reminded='2026-12-30'), '2026-12-31'))

    def test_missed_days_are_caught_up_once(self):
        # Caesar was off from Dec 20 to Dec 27: the 7-day step is offered late, once.
        c = credit('c', last_reminded='2026-12-01')
        self.assertTrue(reminder_due(c, '2026-12-27'))
        self.assertFalse(reminder_due(credit('c', last_reminded='2026-12-27'), '2026-12-28'))
        # Off across two steps: one reminder, not two.
        self.assertTrue(reminder_due(c, '2026-12-31'))
        self.assertFalse(reminder_due(credit('c', last_reminded='2026-12-31'), '2026-12-31'))

    def test_nothing_for_used_or_ended(self):
        for c in (credit('c', used=15000), credit('c', marked_used=True), credit('c', '2026-12-04')):
            self.assertFalse(reminder_due(c, TODAY))

    def test_partly_used_and_no_dollar_value_still_remind(self):
        self.assertTrue(reminder_due(credit('c', amount=30000, used=18000), TODAY))
        self.assertTrue(reminder_due(credit('c', '2027-01-04', amount=None), TODAY))

    def test_page_reminders_wait_for_taylor(self):
        r = page(CRED + [credit('c8', '2026-12-08'), credit('c9', last_reminded='2026-12-02')])
        self.assertEqual(r['reminders'], [dict(credit_id='c8', days_left=3, ends='2026-12-08', needs_taylor=True),
                                          dict(credit_id='c1', days_left=26, ends='2026-12-31', needs_taylor=True),
                                          dict(credit_id='c2', days_left=26, ends='2026-12-31', needs_taylor=True)])


class Balances(TestCase):
    def test_source_date_and_stale(self):
        r = page()
        self.assertEqual([b['id'] for b in r['balances']], ['b1', 'b2', 'b3'])
        self.assertEqual(r['balances'][0], dict(id='b1', program='Travel card', kind='card_points', balance=84200,
                                                as_of='2026-12-01', source='told', stale=False,
                                                worth=None))
        self.assertEqual([b['stale'] for b in r['balances']], [False, True, False])  # Aug 1 is over 90 days old
        self.assertEqual(len(KINDS), 3)

    def test_stale_edge(self):
        at = lambda day: page(balances=[dict(BAL[0], as_of=day)])['balances'][0]['stale']
        self.assertEqual((at('2026-09-06'), at('2026-09-05')), (False, True))  # 90 days, 91 days

    def test_bad_balance(self):
        for bad in (dict(kind='cash'), dict(source='bank_link'), dict(balance=-1), dict(balance='84,200'), dict(balance=1.5),
                    dict(as_of='2026-12-06'), dict(as_of='yesterday')):
            with self.assertRaises(ValueError): page(balances=[dict(BAL[0], **bad)])

    def test_empty(self):
        self.assertEqual(page([], []), dict(credits=[], ending_soon=0, reminders=[], balances=[]))


class Compare(TestCase):
    def setUp(self):
        self.balances = page()['balances']

    def test_shows_the_numbers_best_value_first(self):
        r = compare(49800, [dict(balance_id='b3', points=38000), dict(balance_id='b1', points=33200)], self.balances)
        self.assertEqual((r['cash_cents'], r['needs_taylor']), (49800, True))
        self.assertEqual(r['options'], [
            dict(balance_id='b1', program='Travel card', points=33200, fees_cents=0, cents_per_point=1.5, enough=True,
                 short_by=0, as_of='2026-12-01', stale=False),
            dict(balance_id='b3', program='Airline program', points=38000, fees_cents=0, cents_per_point=1.3, enough=True,
                 short_by=0, as_of='2026-11-20', stale=False)])

    def test_fees_lower_the_value(self):
        r = compare(49800, [dict(balance_id='b3', points=38000, fees_cents=1120)], self.balances)
        self.assertEqual(r['options'][0]['cents_per_point'], 1.3)
        self.assertEqual(compare(49800, [dict(balance_id='b3', points=38000, fees_cents=11800)], self.balances)['options'][0]['cents_per_point'], 1.0)

    def test_not_enough_points_is_said_not_hidden(self):
        o = compare(90000, [dict(balance_id='b3', points=70000)], self.balances)['options'][0]
        self.assertEqual((o['enough'], o['short_by']), (False, 8500))

    def test_stale_balance_is_flagged(self):
        o = compare(60000, [dict(balance_id='b2', points=40000)], self.balances)['options'][0]
        self.assertEqual((o['stale'], o['as_of']), (True, '2026-08-01'))

    def test_option_that_saves_nothing_is_left_out(self):
        r = compare(5000, [dict(balance_id='b3', points=10000, fees_cents=5000), dict(balance_id='b1', points=10000, fees_cents=6000)], self.balances)
        self.assertEqual(r['options'], [])
        self.assertEqual(compare(0, [dict(balance_id='b1', points=10)], self.balances)['options'], [])

    def test_never_chooses(self):
        r = compare(49800, [dict(balance_id='b1', points=33200)], self.balances)
        self.assertEqual(set(r), {'cash_cents', 'options', 'needs_taylor'})
        for word in ('pick', 'choice', 'recommended', 'book', 'redeem'):
            self.assertNotIn(word, str(r).lower())

    def test_bad_input(self):
        for cash, opts in ((-1, []), (49800.5, []), (49800, [dict(balance_id='nope', points=10)]),
                           (49800, [dict(balance_id='b1', points=0)]), (49800, [dict(balance_id='b1', points=10, fees_cents=-1)]),
                           (49800, [dict(balance_id='b1', points='many')])):
            with self.assertRaises(ValueError): compare(cash, opts, self.balances)

    def test_inputs_not_changed(self):
        opts = [dict(balance_id='b3', points=38000)]
        before = ([dict(o) for o in opts], [dict(b) for b in self.balances])
        compare(49800, opts, self.balances)
        self.assertEqual((opts, self.balances), before)
