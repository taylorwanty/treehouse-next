from unittest import TestCase
from calendar_week import calendar_week, open_times, HIDDEN, MIN_OPEN, STALE_AFTER_DAYS

YES = lambda: True
NOW = '2026-12-24T13:00'  # a Thursday


def ev(id, side, start, end=None, **more):
    return dict(id=id, side=side, start=start, end=end, **more)


# The prototype's made-up week, Thu Dec 24 to Wed Dec 30.
WORK = [ev('w1', 'work', '2026-12-24T11:00', '2026-12-24T12:00', meeting='m1'),
        ev('w2', 'work', '2026-12-24T14:00', '2026-12-24T15:00', meeting='m2'),
        ev('w3', 'work', '2026-12-28T09:30', '2026-12-28T10:30'),
        ev('w4', 'work', '2026-12-28T13:00', '2026-12-28T14:00'),
        ev('w5', 'work', '2026-12-29T10:00', '2026-12-29T11:00'),
        ev('w6', 'work', '2026-12-30T12:00', '2026-12-30T13:30')]
PERSONAL = [ev('p1', 'personal', '2026-12-24T15:00', '2026-12-24T16:00'),
            ev('p2', 'personal', '2026-12-25', all_day=True),
            ev('p3', 'personal', '2026-12-27T17:00', '2026-12-27T19:00'),
            ev('p4', 'personal', '2026-12-29T17:30', '2026-12-29T18:30')]


def week(scope='all', work=WORK, personal=PERSONAL, copied_on='2026-12-18', now=NOW, through=None, **more):
    return calendar_week(authorize=YES, now=now, scope=scope,
                         read_work=lambda a, b: dict(copied_on=copied_on, covers_through=through, events=list(work)),
                         read_personal=lambda a, b: dict(events=list(personal)), **more)


def spans(day):
    return [(s['start'], s['end'], s['kind']) for s in day['open']]


def ids(day):
    return [e['id'] for e in day['events']]


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                calendar_week(authorize=lambda: answer, now=NOW,
                              read_work=lambda a, b: calls.append('w') or {},
                              read_personal=lambda a, b: calls.append('p') or {})
        self.assertEqual(calls, [])

    def test_bad_input(self):
        for bad in (dict(scope='everyone'), dict(days=0), dict(days=15), dict(days=True), dict(days='7'),
                    dict(now='soon'), dict(now='2026-12-24'), dict(start='Thursday'), dict(start='2026-12-24T09:00'),
                    dict(copied_on='2026-12-25'), dict(copied_on='last Friday'),
                    dict(through='2026-12-17')):
            with self.assertRaises(ValueError, msg=bad): week(**bad)

    def test_bad_events(self):
        for bad in ([ev('a', 'work', '2026-12-24T11:00', '2026-12-24T11:00')],
                    [ev('a', 'work', '2026-12-24T11:00', '2026-12-24T10:00')],
                    [ev('a', 'work', '2026-12-24T11:00', '2026-12-24')],
                    [ev('a', 'work', '2026-12-25', '2026-12-24', all_day=True)],
                    [ev('a', 'work', '2026-12-24T11:00', '2026-12-24T12:00'), ev('a', 'work', '2026-12-25', all_day=True)]):
            with self.assertRaises(ValueError, msg=bad): week(work=bad)
        with self.assertRaises(ValueError): week(personal=[ev('w1', 'personal', '2026-12-26', all_day=True)])
        with self.assertRaises(ValueError): week(personal=[ev('p', 'personal', '2026-12-26', all_day=True, meeting='m1')])
        with self.assertRaises(ValueError): week(work=WORK, copied_on=None)  # events with no copy date


class Sides(TestCase):
    def test_reader_for_the_other_side_is_never_called(self):
        for scope, expect in (('work', ['w']), ('personal', ['p']), ('all', ['w', 'p'])):
            calls = []
            calendar_week(authorize=YES, now=NOW, scope=scope,
                          read_work=lambda a, b: calls.append('w') or dict(copied_on='2026-12-18', events=[]),
                          read_personal=lambda a, b: calls.append('p') or dict(events=[]))
            self.assertEqual(calls, expect)

    def test_readers_get_the_first_and_last_day(self):
        calls = []
        calendar_week(authorize=YES, now=NOW, start='2026-12-28', days=3,
                      read_work=lambda a, b: calls.append((a, b)) or dict(copied_on='2026-12-18'),
                      read_personal=lambda a, b: calls.append((a, b)) or {})
        self.assertEqual(calls, [('2026-12-28', '2026-12-30')] * 2)

    def test_nothing_crosses(self):
        w, p = week('work'), week('personal')
        self.assertEqual({e['side'] for d in w['days'] for e in d['events']}, {'work'})
        self.assertEqual({e['side'] for d in p['days'] for e in d['events']}, {'personal'})
        self.assertIsNone(w['personal'])
        self.assertIsNone(p['work_copy'])
        self.assertTrue(all(d['work_copied'] is None for d in p['days']))

    def test_event_from_the_wrong_reader_is_refused(self):
        with self.assertRaises(ValueError): week(work=[ev('x', 'personal', '2026-12-26', all_day=True)])
        with self.assertRaises(ValueError): week(personal=[ev('x', 'work', '2026-12-26', all_day=True)])
        with self.assertRaises(ValueError): week(personal=[ev('x', 'both', '2026-12-26', all_day=True)])
        with self.assertRaises(ValueError): week(work=[dict(id='x', start='2026-12-26', all_day=True)])

    def test_only_ids_sides_and_times_come_back(self):
        r = week(work=[dict(ev('w', 'work', '2026-12-24T11:00', '2026-12-24T12:00'), title='Made-up Co', notes='x')])
        self.assertEqual(set(r['days'][0]['events'][0]),
                         {'id', 'side', 'start', 'end', 'all_day', 'tentative', 'meeting'})

    def test_open_times_only_in_all(self):
        for scope in ('work', 'personal'):
            r = week(scope)
            self.assertEqual((r['open_shown'], r['open_hidden']), (False, 'scope'))
            self.assertTrue(all(d['open'] is None for d in r['days']))


class Week(TestCase):
    def test_seven_days_from_today_by_default(self):
        r = week()
        self.assertEqual([d['date'] for d in r['days']],
                         ['2026-12-%d' % n for n in range(24, 31)])
        self.assertEqual((r['start'], r['scope'], r['personal']), ('2026-12-24', 'all', 'live'))

    def test_work_and_personal_together_earliest_first(self):
        r = week(work=list(reversed(WORK)), personal=list(reversed(PERSONAL)))
        self.assertEqual([ids(d) for d in r['days']],
                         [['w1', 'w2', 'p1'], ['p2'], [], ['p3'], ['w3', 'w4'], ['w5', 'p4'], ['w6']])
        self.assertEqual(r['days'][0]['events'][0]['meeting'], 'm1')
        self.assertIsNone(r['days'][0]['events'][2]['meeting'])

    def test_all_day_first_and_ties_in_a_fixed_order(self):
        r = week(work=[ev('b', 'work', '2026-12-26T09:00', '2026-12-26T10:00')],
                 personal=[ev('a', 'personal', '2026-12-26T09:00', '2026-12-26T09:30'),
                           ev('z', 'personal', '2026-12-26', all_day=True)])
        self.assertEqual(ids(r['days'][2]), ['z', 'a', 'b'])

    def test_events_outside_the_week_are_left_out(self):
        r = week(work=[ev('old', 'work', '2026-12-23T11:00', '2026-12-23T12:00'),
                       ev('late', 'work', '2026-12-31T00:00', '2026-12-31T01:00')])
        self.assertEqual([i for d in r['days'] for i in ids(d) if i in ('old', 'late')], [])

    def test_event_over_midnight_and_several_days(self):
        r = week(work=[], personal=[ev('night', 'personal', '2026-12-26T22:00', '2026-12-27T02:00'),
                                    ev('trip', 'personal', '2026-12-28', '2026-12-29', all_day=True)])
        self.assertEqual([ids(d) for d in r['days']], [[], [], ['night'], ['night'], ['trip'], ['trip'], []])
        self.assertEqual(spans(r['days'][3]), [('09:00', '18:00', 'all_day')])  # over by 02:00
        self.assertEqual((r['days'][4]['open'], r['days'][5]['open']), ([], []))

    def test_one_day_and_a_later_start(self):
        r = week(start='2026-12-28', days=1)
        self.assertEqual([(d['date'], ids(d)) for d in r['days']], [('2026-12-28', ['w3', 'w4'])])


class LooksOpen(TestCase):
    def test_the_prototype_week(self):
        r = week()
        self.assertEqual((r['open_shown'], r['open_hidden']), (True, None))
        self.assertEqual([spans(d) for d in r['days']], [
            [('16:00', '18:00', 'after')],                                    # Thu: after 4:00 PM
            [],                                                               # Fri: Christmas, all day
            [('09:00', '18:00', 'all_day')],                                  # Sat: all day
            [('09:00', '16:30', 'until')],                                    # Sun: stops 30 minutes before a 5:00 PM dinner
            [('10:30', '13:00', 'between'), ('14:00', '18:00', 'after')],     # Mon
            [('11:00', '17:00', 'between')],                                  # Tue: stops 30 minutes before a 5:30 PM class
            [('09:00', '12:00', 'until'), ('13:30', '18:00', 'after')]])      # Wed: morning, and after 1:30 PM

    def test_today_starts_at_the_next_half_hour(self):
        for now, expect in (('2026-12-26T07:00', [('09:00', '18:00', 'all_day')]),
                            ('2026-12-26T10:00', [('10:00', '18:00', 'after')]),
                            ('2026-12-26T10:01', [('10:30', '18:00', 'after')]),
                            ('2026-12-26T16:30', [('16:30', '18:00', 'after')]),
                            ('2026-12-26T16:31', []),
                            ('2026-12-26T23:59', [])):
            self.assertEqual(spans(week(now=now, start='2026-12-26', days=1, copied_on='2026-12-24')['days'][0]), expect, now)

    def test_past_days_offer_nothing(self):
        r = week(now='2026-12-27T08:00', start='2026-12-26', days=2, copied_on='2026-12-24')
        self.assertEqual(r['days'][0]['open'], [])
        self.assertEqual(spans(r['days'][1]), [('09:00', '16:30', 'until')])

    def test_short_gaps_are_not_offered(self):
        self.assertEqual(MIN_OPEN, 90)
        self.assertEqual(open_times([(600, 660)]), [dict(start='11:00', end='18:00', kind='after')])  # 9 to 10 is too short
        self.assertEqual(open_times([(630, 660)])[0], dict(start='09:00', end='10:30', kind='until'))
        self.assertEqual(open_times([(540, 600), (689, 1080)]), [])  # 89 minutes
        self.assertEqual(open_times([(540, 600), (690, 1080)]), [dict(start='10:00', end='11:30', kind='between')])

    def test_overlapping_and_out_of_hours_events(self):
        self.assertEqual(open_times([(600, 720), (660, 780), (700, 710)]),
                         [dict(start='13:00', end='18:00', kind='after')])
        self.assertEqual(open_times([(0, 480), (1140, 1200), (1300, 1400)]),
                         [dict(start='09:00', end='18:00', kind='all_day')])
        self.assertEqual(open_times([(480, 600), (1020, 1200)]), [dict(start='10:00', end='17:00', kind='between')])
        self.assertEqual(open_times([(0, 1440)]), [])
        self.assertEqual(open_times([]), [dict(start='09:00', end='18:00', kind='all_day')])

    def test_tentative_is_shown_but_does_not_block(self):
        hold = [ev('hold', 'work', '2026-12-26', '2026-12-27', all_day=True, tentative=True),
                ev('maybe', 'work', '2026-12-26T12:00', '2026-12-26T13:00', tentative=True)]
        r = week(work=hold, personal=[])
        self.assertEqual(ids(r['days'][2]), ['hold', 'maybe'])
        self.assertTrue(all(e['tentative'] for e in r['days'][2]['events']))
        self.assertEqual(spans(r['days'][2]), [('09:00', '18:00', 'all_day')])

    def test_open_times_carry_no_event_details(self):
        for d in week()['days']:
            for s in d['open']:
                self.assertEqual(set(s), {'start', 'end', 'kind'})


class WorkCopy(TestCase):
    def test_date_and_age_always_shown_with_work(self):
        for scope in ('all', 'work'):
            self.assertEqual(week(scope)['work_copy'],
                             dict(copied_on='2026-12-18', age_days=6, covers_through=None, stale=False, may_be_missing=True))

    def test_fresh_copy_still_says_invites_may_be_missing(self):
        c = week(copied_on='2026-12-24')['work_copy']
        self.assertEqual((c['age_days'], c['stale'], c['may_be_missing']), (0, False, True))

    def test_old_copy_hides_open_times_but_keeps_events(self):
        self.assertEqual(STALE_AFTER_DAYS, 7)
        ok, old = week(copied_on='2026-12-17'), week(copied_on='2026-12-16')
        self.assertEqual((ok['work_copy']['stale'], ok['open_shown']), (False, True))
        self.assertEqual((old['work_copy']['stale'], old['open_shown'], old['open_hidden']), (True, False, 'work_copy_stale'))
        self.assertTrue(all(d['open'] is None for d in old['days']))
        self.assertEqual(ids(old['days'][0]), ['w1', 'w2', 'p1'])

    def test_no_copy_at_all(self):
        r = week(work=[], copied_on=None)
        self.assertEqual(r['work_copy'], dict(copied_on=None, age_days=None, covers_through=None, stale=True, may_be_missing=True))
        self.assertEqual((r['open_shown'], r['open_hidden']), (False, 'no_work_copy'))
        self.assertTrue(all(d['open'] is None and d['work_copied'] is False for d in r['days']))
        self.assertEqual(ids(r['days'][1]), ['p2'])  # personal still shows

    def test_days_past_the_copy_offer_no_open_times(self):
        r = week(through='2026-12-27')
        self.assertEqual([d['work_copied'] for d in r['days']], [True] * 4 + [False] * 3)
        self.assertEqual([d['open'] is None for d in r['days']], [False] * 4 + [True] * 3)
        self.assertTrue(r['open_shown'])
        self.assertEqual(r['work_copy']['covers_through'], '2026-12-27')

    def test_hidden_reasons_are_the_listed_ones(self):
        seen = {week('work')['open_hidden'], week(work=[], copied_on=None)['open_hidden'],
                week(copied_on='2026-12-01')['open_hidden']}
        self.assertEqual(seen, set(HIDDEN))


class ReadOnly(TestCase):
    def test_inputs_are_not_changed(self):
        import copy
        w, p = copy.deepcopy(WORK), copy.deepcopy(PERSONAL)
        week(work=w, personal=p)
        self.assertEqual((w, p), (WORK, PERSONAL))

    def test_same_answer_twice(self):
        self.assertEqual(week(), week())
