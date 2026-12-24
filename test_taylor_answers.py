"""Taylor's four answers to the design review's questions (Dec 24, 08:56 PT), as recorded
under "Decisions to honor" in BUILD_QUEUE.md. One class per answer. Made-up records only."""
from unittest import TestCase
import calendar_week
import capture_route
import deal_stage
import points_perks

YES = lambda: True
NOW = '2026-12-28T07:00'   # a Monday, before the day opens
DAY = '2026-12-28'


def ev(id, side, start, end, **more):
    return dict(id=id, side=side, start='%sT%s' % (DAY, start), end='%sT%s' % (DAY, end), **more)


def looks_open(*events, now=NOW, scope='all'):
    work = [e for e in events if e['side'] == 'work']
    mine = [e for e in events if e['side'] == 'personal']
    got = calendar_week.calendar_week(
        authorize=YES, now=now, scope=scope, start=DAY, days=1,
        read_work=lambda a, b: dict(copied_on='2026-12-27', covers_through=None, events=work),
        read_personal=lambda a, b: dict(events=mine))
    open_ = got['days'][0]['open']
    return open_ if open_ is None else [(o['start'], o['end'], o['kind']) for o in open_]


class OpenTimesStopBeforeAPersonalEvent(TestCase):
    """1. "Looks open" stops 30 minutes before a personal event."""

    def test_the_lead_is_thirty_minutes(self):
        self.assertEqual(calendar_week.PERSONAL_LEAD, 30)

    def test_the_prototypes_class(self):
        self.assertEqual(looks_open(ev('p', 'personal', '17:30', '18:30')), [('09:00', '17:00', 'until')])

    def test_a_work_event_has_no_lead(self):
        self.assertEqual(looks_open(ev('w', 'work', '17:30', '18:30')), [('09:00', '17:30', 'until')])

    def test_open_time_starts_again_when_the_event_ends_not_later(self):
        self.assertEqual(looks_open(ev('p', 'personal', '12:00', '13:00')),
                         [('09:00', '11:30', 'until'), ('13:00', '18:00', 'after')])

    def test_the_lead_can_make_a_gap_too_short_to_offer(self):
        # 9:00 to 10:30 is 90 minutes and would be offered; the lead leaves 60.
        self.assertEqual(looks_open(ev('w', 'work', '10:30', '18:00')), [('09:00', '10:30', 'until')])
        self.assertEqual(looks_open(ev('p', 'personal', '10:30', '18:00')), [])

    def test_a_lead_that_runs_into_an_earlier_work_event(self):
        # work ends 12:00, personal starts 12:15: nothing between, and no time is counted twice
        self.assertEqual(looks_open(ev('w', 'work', '11:00', '12:00'), ev('p', 'personal', '12:15', '13:00')),
                         [('09:00', '11:00', 'until'), ('13:00', '18:00', 'after')])

    def test_a_tentative_personal_event_blocks_nothing_and_has_no_lead(self):
        self.assertEqual(looks_open(ev('p', 'personal', '12:00', '13:00', tentative=True)),
                         [('09:00', '18:00', 'all_day')])

    def test_an_early_morning_event_does_not_reach_back_past_midnight(self):
        self.assertEqual(looks_open(ev('p', 'personal', '00:10', '01:00')), [('09:00', '18:00', 'all_day')])

    def test_an_event_that_began_yesterday_has_no_lead_today(self):
        late = dict(id='p', side='personal', start='2026-12-27T22:00', end='2026-12-28T09:00')
        self.assertEqual(looks_open(late), [('09:00', '18:00', 'all_day')])

    def test_an_evening_event_after_the_day_closes_still_takes_its_lead(self):
        self.assertEqual(looks_open(ev('p', 'personal', '18:15', '19:00')), [('09:00', '17:45', 'until')])
        self.assertEqual(looks_open(ev('p', 'personal', '18:30', '19:00')), [('09:00', '18:00', 'all_day')])

    def test_the_event_itself_is_shown_at_its_real_time(self):
        got = calendar_week.calendar_week(
            authorize=YES, now=NOW, scope='all', start=DAY, days=1,
            read_work=lambda a, b: dict(copied_on='2026-12-27', covers_through=None, events=[]),
            read_personal=lambda a, b: dict(events=[ev('p', 'personal', '17:30', '18:30')]))
        shown = got['days'][0]['events'][0]
        self.assertEqual((shown['start'], shown['end']), (DAY + 'T17:30', DAY + 'T18:30'))

    def test_open_times_still_only_in_all(self):
        self.assertIsNone(looks_open(ev('p', 'personal', '17:30', '18:30'), scope='personal'))


BAL = dict(id='b1', program='Travel card', kind='card_points', balance=84000, as_of='2026-12-01', source='told')


def balances(*rows, today='2026-12-24'):
    return points_perks.points_perks(authorize=YES, read_balances=lambda: list(rows), read_credits=lambda: [],
                                     today=today)['balances']


class PointsShowTheBalanceOnly(TestCase):
    """2. Points and miles show the balance only. No dollar value until Taylor gives Caesar a rate."""

    def test_no_rate_no_value(self):
        for row in (BAL, dict(BAL, taylor_rate=None)):
            self.assertIsNone(balances(row)[0]['worth'])

    def test_no_dollar_figure_anywhere_on_a_balance_without_a_rate(self):
        row = balances(BAL)[0]
        self.assertEqual(sorted(row), ['as_of', 'balance', 'id', 'kind', 'program', 'source', 'stale', 'worth'])
        self.assertFalse(any('cents' in key or 'value' in key or 'dollar' in key for key in row))

    def test_a_rate_from_anyone_else_is_not_read(self):
        for stray in (dict(rate=1.5), dict(cents_per_point=1.5), dict(caesar_rate=dict(cents_per_1000=1500, given_on='2026-12-20')),
                      dict(about_cents=126000), dict(worth=dict(about_cents=126000))):
            self.assertIsNone(balances(dict(BAL, **stray))[0]['worth'], stray)

    def test_with_taylors_rate_the_value_says_the_rate_and_the_day(self):
        row = balances(dict(BAL, taylor_rate=dict(cents_per_1000=1500, given_on='2026-12-20')))[0]
        # the prototype's "About $1,260 toward travel"
        self.assertEqual(row['worth'], dict(about_cents=126000, cents_per_1000=1500, given_on='2026-12-20'))
        self.assertEqual(row['balance'], 84000)

    def test_the_value_is_rounded_down_to_a_whole_cent(self):
        row = balances(dict(BAL, balance=333, taylor_rate=dict(cents_per_1000=1250, given_on='2026-12-20')))[0]
        self.assertEqual(row['worth']['about_cents'], 416)  # 416.25

    def test_one_rated_balance_does_not_value_the_others(self):
        rows = balances(dict(BAL, taylor_rate=dict(cents_per_1000=1500, given_on='2026-12-20')),
                        dict(BAL, id='b2', program='Hotel program', kind='hotel_points'))
        self.assertEqual([r['worth'] is None for r in rows], [False, True])

    def test_bad_rates_are_refused(self):
        for bad in (dict(cents_per_1000=0, given_on='2026-12-20'), dict(cents_per_1000=1.5, given_on='2026-12-20'),
                    dict(cents_per_1000=-5, given_on='2026-12-20'), dict(cents_per_1000=True, given_on='2026-12-20'),
                    dict(cents_per_1000=1500, given_on='2026-12-25'), dict(cents_per_1000=1500, given_on='last week'),
                    dict(cents_per_1000=1500, given_on='2026-12-20', side='work')):
            with self.assertRaises(ValueError, msg=bad):
                balances(dict(BAL, taylor_rate=bad))
        for missing in (dict(cents_per_1000=1500), dict(given_on='2026-12-20')):
            with self.assertRaises(KeyError):
                balances(dict(BAL, taylor_rate=missing))

    def test_comparing_points_with_cash_never_needed_a_rate(self):
        got = points_perks.compare(60000, [dict(balance_id='b1', points=30000, fees_cents=1100)], balances(BAL))
        self.assertEqual((got['options'][0]['cents_per_point'], got['needs_taylor']), (2.0, True))


class AClosedDealIsProposedForPortfolio(TestCase):
    """3. When a deal closes, Punch proposes moving it to Portfolio and Taylor confirms."""

    def test_a_closed_deal_is_proposed_and_waits_for_him(self):
        self.assertEqual(deal_stage.propose_portfolio(dict(id='d1', stage='closed')),
                         dict(deal='d1', move='to_portfolio', label='Closed. Ready to move to Portfolio',
                              needs_confirmation=True))

    def test_no_other_stage_is_proposed(self):
        for stage in deal_stage.STAGES[:-1]:
            self.assertIsNone(deal_stage.propose_portfolio(dict(id='d1', stage=stage)), stage)

    def test_a_stalled_or_passed_deal_is_never_proposed(self):
        for flag in ('stalled', 'passed'):
            self.assertIsNone(deal_stage.propose_portfolio(dict(id='d1', stage='closed', flag=flag)))
        self.assertIsNotNone(deal_stage.propose_portfolio(dict(id='d1', stage='closed', flag='active')))

    def test_not_proposed_twice_once_it_is_in_portfolio(self):
        self.assertIsNone(deal_stage.propose_portfolio(dict(id='d1', stage='closed', in_portfolio=True)))
        for not_yet in (False, None, 'yes', 1):
            self.assertIsNotNone(deal_stage.propose_portfolio(dict(id='d1', stage='closed', in_portfolio=not_yet)))

    def test_the_deal_is_not_changed_and_still_shows_as_done(self):
        deal = dict(id='d1', stage='closed')
        deal_stage.propose_portfolio(deal)
        self.assertEqual(deal, dict(id='d1', stage='closed'))
        self.assertEqual(deal_stage.group_for_view([deal])['done'], ['d1'])

    def test_it_follows_the_stage_proposal_one_confirmation_each(self):
        step = deal_stage.propose_stage('We closed yesterday', 'underwriting_and_loan_docs')
        self.assertEqual((step['to'], step['needs_confirmation']), ('closed', True))
        # only once he has confirmed that, and the deal is saved as closed, is the second step offered
        self.assertIsNone(deal_stage.propose_portfolio(dict(id='d1', stage=step['from'])))
        self.assertIs(deal_stage.propose_portfolio(dict(id='d1', stage=step['to']))['needs_confirmation'], True)

    def test_unknown_stage_or_flag_and_personal_records_are_refused(self):
        for bad in (dict(id='d1', stage='won'), dict(id='d1', stage='closed', flag='lost'),
                    dict(id='d1', stage='closed', side='personal')):
            with self.assertRaises(ValueError):
                deal_stage.propose_portfolio(bad)


def route(text, **more):
    return capture_route.route(authorize=YES, text=text, **more)


class ThePlusSheetHasSixChoices(TestCase):
    """4. Task or reminder, Note, Post-meeting, Meal, Workout, Ask. "Company or person" moves to search."""

    def test_the_six_in_his_order_with_his_words(self):
        self.assertEqual([capture_route.LABELS[k] for k in capture_route.KINDS],
                         ['Task or reminder', 'Note', 'Post-meeting', 'Meal', 'Workout', 'Ask'])
        self.assertEqual(sorted(capture_route.LABELS), sorted(capture_route.KINDS))

    def test_who_each_goes_to(self):
        self.assertEqual(capture_route.KINDS, dict(task=None, note=None, post_meeting='punch', meal='caesar',
                                                   workout='caesar', ask=None))

    def test_the_dropped_choices_are_refused(self):
        for gone in ('remind', 'company_or_person'):
            with self.assertRaises(ValueError):
                route('Harbor Robotics', scope='work', kind=gone)

    def test_a_reminder_is_a_task_and_still_goes_by_its_words(self):
        self.assertEqual(route('Remind me to follow up with the founder', scope='all', kind='task')['parts'][0]['agent'],
                         'punch')
        self.assertEqual(route('Remind me about the vet', scope='all', kind='task')['parts'][0]['agent'], 'caesar')
        self.assertEqual(route('Remind me on Friday', scope='all', kind='task')['needs_pick'], 1)

    def test_what_each_switch_offers(self):
        offered = lambda scope: [k for k in capture_route.KINDS if self.ok(k, scope)]
        self.assertEqual(offered('all'), ['task', 'note', 'post_meeting', 'meal', 'workout', 'ask'])
        self.assertEqual(offered('work'), ['task', 'note', 'post_meeting', 'ask'])
        self.assertEqual(offered('personal'), ['task', 'note', 'meal', 'workout', 'ask'])

    def ok(self, kind, scope):
        try:
            route('Something to keep', scope=scope, kind=kind)
        except ValueError:
            return False
        return True
