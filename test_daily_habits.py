import copy
from unittest import TestCase
from daily_habits import (habits_today, tap_habit, log_workout, week_start,
                          HABITS, LABELS, KINDS, HIS_OWN, UNKNOWN)

YES = lambda: True
TODAY = '2026-12-24'   # a Thursday; the week began Monday Dec 21
MONDAY = '2026-12-21'
# Made-up check-ins and workouts throughout.


def tick(habit, on=TODAY, source='manual_tap', **more):
    return dict(habit=habit, on=on, source=source, **more)


def workout(id, on=TODAY, kind='F45', **more):
    return dict(id=id, on=on, kind=kind, **more)


def store(checkins=(), workouts=(), target=3, **more):
    got = dict(side='personal', checkins=None if checkins is None else list(checkins),
               workouts=None if workouts is None else list(workouts), workout_target=target)
    got.update(more)
    return got


def reader(data):
    return lambda first, last: copy.deepcopy(data)


def today(data=None, day=TODAY):
    return habits_today(authorize=YES, read_checkins=reader(store() if data is None else data), today=day)


def tap(habit, data=None, day=TODAY):
    return tap_habit(authorize=YES, read_checkins=reader(store() if data is None else data), habit=habit, today=day)


def log(kind='Yoga', data=None, day=TODAY, **more):
    return log_workout(authorize=YES, read_checkins=reader(store() if data is None else data), kind=kind,
                       today=day, **more)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        read = lambda first, last: calls.append(1) or store()
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError):
                habits_today(authorize=no, read_checkins=read, today=TODAY)
            with self.assertRaises(PermissionError):
                tap_habit(authorize=no, read_checkins=read, habit='meditate', today=TODAY)
            with self.assertRaises(PermissionError):
                log_workout(authorize=no, read_checkins=read, kind='Yoga', today=TODAY)
        self.assertEqual(calls, [])

    def test_owner_is_checked_before_what_was_asked_for(self):
        no = lambda: False
        with self.assertRaises(PermissionError):
            tap_habit(authorize=no, read_checkins=reader(store()), habit='floss', today=TODAY)
        with self.assertRaises(PermissionError):
            log_workout(authorize=no, read_checkins=reader(store()), kind='Deal review', today=TODAY)


class PersonalOnly(TestCase):
    def test_a_store_that_is_not_personal_is_refused_everywhere(self):
        for side in ('work', 'all', 'both', None):
            data = store(side=side)
            with self.assertRaises(ValueError):
                today(data)
            with self.assertRaises(ValueError):
                tap('meditate', data)
            with self.assertRaises(ValueError):
                log('Yoga', data)

    def test_a_store_with_no_side_is_refused(self):
        data = store()
        del data['side']
        with self.assertRaises(ValueError):
            today(data)

    def test_one_work_record_stops_the_page(self):
        with self.assertRaises(ValueError):
            today(store([tick('meditate'), tick('spanish', side='work')]))
        with self.assertRaises(ValueError):
            today(store(workouts=[workout('w1', side='work')]))

    def test_everything_returned_is_caesars(self):
        got = today()
        self.assertEqual((got['side'], got['agent']), ('personal', 'caesar'))
        change = tap('meditate')
        self.assertEqual((change['side'], change['agent']), ('personal', 'caesar'))
        record = log()['record']
        self.assertEqual((record['side'], record['agent']), ('personal', 'caesar'))

    def test_reader_must_return_a_dictionary(self):
        for bad in (None, [], 'personal'):
            with self.assertRaises(ValueError):
                habits_today(authorize=YES, read_checkins=lambda first, last: bad, today=TODAY)


class TheFiveHabits(TestCase):
    def test_the_five_in_the_prototypes_order_and_words(self):
        self.assertEqual([LABELS[k] for k in HABITS],
                         ['Meditate', 'Voice journal', 'Spanish', 'Read 20 min', 'Morning walk in sunlight'])
        got = today()
        self.assertEqual([r['key'] for r in got['rows']], list(HABITS))
        self.assertEqual([r['label'] for r in got['rows']], [LABELS[k] for k in HABITS])
        self.assertEqual(got['of'], 5)

    def test_nothing_ticked(self):
        got = today()
        self.assertEqual(got['done'], 0)
        self.assertEqual({(r['done'], r['detail'], r['source'], r['can_untick']) for r in got['rows']},
                         {(False, 'Today', None, False)})

    def test_ticked_rows_say_done_and_where_from(self):
        got = today(store([tick('meditate', source='health_connect'), tick('reading')]))
        rows = {r['key']: r for r in got['rows']}
        self.assertEqual(got['done'], 2)
        self.assertEqual((rows['meditate']['done'], rows['meditate']['detail'], rows['meditate']['source']),
                         (True, 'Done', 'health_connect'))
        self.assertEqual((rows['reading']['done'], rows['reading']['source']), (True, 'manual_tap'))
        self.assertEqual(rows['spanish']['done'], False)

    def test_all_five(self):
        got = today(store([tick(k) for k in HABITS]))
        self.assertEqual((got['done'], got['of']), (5, 5))
        self.assertTrue(all(r['done'] for r in got['rows']))

    def test_only_today_counts_no_backlog(self):
        got = today(store([tick('meditate', on='2026-12-23'), tick('spanish', on=MONDAY)]))
        self.assertEqual(got['done'], 0)
        self.assertEqual([r['key'] for r in got['rows']], list(HABITS))  # nothing extra for yesterday
        self.assertFalse(any('overdue' in str(v).lower() or 'missed' in str(v).lower()
                             for r in got['rows'] for v in r.values()))

    def test_a_tick_dated_tomorrow_does_not_count_today(self):
        self.assertEqual(today(store([tick('meditate', on='2026-12-25')]))['done'], 0)

    def test_no_streaks_are_kept(self):
        got = today(store([tick('meditate', on=d) for d in (MONDAY, '2026-12-22', '2026-12-23', TODAY)]))
        self.assertFalse(any('streak' in key for key in list(got) + [k for r in got['rows'] for k in r]))

    def test_a_missing_source_is_none_and_spaces_are_tidied(self):
        got = today(store([dict(habit='spanish', on=TODAY), tick('reading', source='  manual_chat ')]))
        rows = {r['key']: r for r in got['rows']}
        self.assertEqual((rows['spanish']['done'], rows['spanish']['source']), (True, None))
        self.assertEqual(rows['reading']['source'], 'manual_chat')

    def test_unknown_habit_duplicate_and_bad_date_are_refused(self):
        with self.assertRaises(ValueError):
            today(store([tick('floss')]))
        with self.assertRaises(ValueError):
            today(store([tick('meditate'), tick('meditate', source='health_connect')]))
        for bad in ('2026-12-24T07:00', '20261224', '2026-02-30', '2026-W52-4'):
            with self.assertRaises(ValueError):
                today(store([tick('meditate', on=bad)]))
            with self.assertRaises(ValueError):
                today(day=bad)

    def test_same_habit_on_two_days_is_not_a_duplicate(self):
        got = today(store([tick('meditate', on='2026-12-23'), tick('meditate')]))
        self.assertEqual(got['done'], 1)

    def test_journal_words_never_come_back(self):
        secret = 'Fixture journal words that must stay with the entry'
        got = today(store([tick('voice_journal', source='journal_saved', text=secret, transcript=secret)],
                          [workout('w1', note=secret)]))
        self.assertNotIn(secret, repr(got))
        self.assertNotIn(secret, repr(tap('meditate', store([tick('voice_journal', text=secret)]))))


class NotKnown(TestCase):
    def test_unreadable_checkins_are_not_known_rather_than_not_done(self):
        for data in (store(checkins=None), {'side': 'personal', 'workouts': [], 'workout_target': 3}):
            got = today(data)
            self.assertIsNone(got['done'])
            self.assertEqual({(r['done'], r['detail'], r['can_untick']) for r in got['rows']}, {(None, UNKNOWN, False)})
            self.assertEqual(len(got['rows']), 5)
            self.assertEqual(got['line'], 'Workouts 0/3 this week')

    def test_unreadable_workouts_have_no_count(self):
        got = today(store([tick('meditate')], workouts=None))
        self.assertEqual((got['workouts']['count'], got['workouts']['met'], got['workouts']['logged']),
                         (None, None, None))
        self.assertEqual(got['line'], 'Habits 1/5')

    def test_nothing_readable_gives_no_line(self):
        self.assertIsNone(today({'side': 'personal'})['line'])


class Workouts(TestCase):
    def test_the_week_starts_on_monday(self):
        self.assertEqual(week_start(TODAY), MONDAY)
        self.assertEqual(week_start(MONDAY), MONDAY)
        self.assertEqual(week_start('2026-12-27'), MONDAY)       # Sunday closes the week
        self.assertEqual(week_start('2026-12-28'), '2026-12-28')
        self.assertEqual(week_start('2027-01-01'), '2026-12-28')  # a week across the new year

    def test_reader_is_asked_for_monday_to_today_once(self):
        asked = []
        read = lambda first, last: asked.append((first, last)) or store()
        habits_today(authorize=YES, read_checkins=read, today=TODAY)
        self.assertEqual(asked, [(MONDAY, TODAY)])

    def test_counts_this_week_only(self):
        got = today(store(workouts=[workout('w0', on='2026-12-20'),                # last week's Sunday
                                    workout('w1', on=MONDAY), workout('w2', on=TODAY, kind='Yoga'),
                                    workout('w3', on='2026-12-25')]))              # dated tomorrow
        w = got['workouts']
        self.assertEqual((w['count'], w['target'], w['met'], w['week_start']), (2, 3, False, MONDAY))
        self.assertEqual(w['logged'], [dict(id='w1', on=MONDAY, kind='F45'), dict(id='w2', on=TODAY, kind='Yoga')])

    def test_two_on_one_day_both_count(self):
        got = today(store(workouts=[workout('b', kind='Yoga'), workout('a')]))
        self.assertEqual(got['workouts']['count'], 2)
        self.assertEqual([w['id'] for w in got['workouts']['logged']], ['a', 'b'])

    def test_target_met_and_passed(self):
        three = [workout('w%d' % i, on=MONDAY) for i in range(3)]
        self.assertIs(today(store(workouts=three))['workouts']['met'], True)
        four = three + [workout('w9')]
        got = today(store(workouts=four))
        self.assertEqual((got['workouts']['count'], got['workouts']['met']), (4, True))
        self.assertEqual(got['line'], 'Habits 0/5 \u00b7 Workouts 4/3 this week')

    def test_no_target_is_never_invented(self):
        got = today(store(workouts=[workout('w1')], target=None))
        self.assertEqual((got['workouts']['count'], got['workouts']['target'], got['workouts']['met']), (1, None, None))
        self.assertEqual(got['line'], 'Habits 0/5 \u00b7 Workouts 1 this week')
        data = store()
        del data['workout_target']
        self.assertIsNone(today(data)['workouts']['target'])

    def test_an_empty_week_is_a_count_of_zero_not_a_miss(self):
        got = today(day='2026-12-27')  # Sunday, nothing logged all week
        self.assertEqual((got['workouts']['count'], got['workouts']['met']), (0, False))
        self.assertNotIn('miss', repr(got).lower())

    def test_bad_target_kind_duplicate_and_date_are_refused(self):
        for bad in (0, -1, True, 2.5, '3'):
            with self.assertRaises(ValueError):
                today(store(target=bad))
        with self.assertRaises(ValueError):
            today(store(workouts=[workout('w1', kind='Deal review')]))
        with self.assertRaises(ValueError):
            today(store(workouts=[workout('w1'), workout('w1', on=MONDAY)]))
        with self.assertRaises(ValueError):
            today(store(workouts=[workout('w1', on='2026-12-24T17:30')]))

    def test_the_prototypes_home_line(self):
        got = today(store([tick('meditate'), tick('reading')], [workout('w1', on=MONDAY)]))
        self.assertEqual(got['line'], 'Habits 2/5 \u00b7 Workouts 1/3 this week')


class Tap(TestCase):
    def test_a_tap_ticks_and_returns_the_change_to_save(self):
        self.assertEqual(tap('morning_walk'),
                         dict(change='add', habit='morning_walk', on=TODAY, source='manual_tap',
                              side='personal', agent='caesar', done=True))

    def test_a_second_tap_unticks_his_own_tick(self):
        for source in HIS_OWN:
            got = tap('spanish', store([tick('spanish', source=source)]))
            self.assertEqual((got['change'], got['done'], got['on']), ('remove', False, TODAY))

    def test_a_tick_from_elsewhere_is_not_his_to_untick(self):
        for source in ('health_connect', 'journal_saved', 'camila_completed_session', None):
            data = store([dict(habit='meditate', on=TODAY, source=source)])
            self.assertIsNone(tap('meditate', data))
            row = today(data)['rows'][0]
            self.assertEqual((row['done'], row['can_untick']), (True, False))

    def test_can_untick_matches_what_a_tap_would_do(self):
        data = store([tick('meditate', source='health_connect'), tick('reading')])
        for row in today(data)['rows']:
            change = tap(row['key'], data)
            if row['done']:
                self.assertEqual(row['can_untick'], change is not None and change['change'] == 'remove')
            else:
                self.assertEqual((row['can_untick'], change['change']), (False, 'add'))

    def test_yesterdays_tick_does_not_make_today_a_removal(self):
        self.assertEqual(tap('meditate', store([tick('meditate', on='2026-12-23')]))['change'], 'add')

    def test_a_tap_only_ever_touches_today(self):
        for day in (MONDAY, TODAY, '2026-12-27'):
            self.assertEqual(tap('reading', day=day)['on'], day)

    def test_when_not_known_a_tap_adds(self):
        got = tap('reading', store(checkins=None))
        self.assertEqual((got['change'], got['done']), ('add', True))

    def test_unknown_habit_is_refused_before_anything_is_read(self):
        calls = []
        read = lambda first, last: calls.append(1) or store()
        for bad in ('workouts', 'floss', None, ''):
            with self.assertRaises(ValueError):
                tap_habit(authorize=YES, read_checkins=read, habit=bad, today=TODAY)
        self.assertEqual(calls, [])

    def test_nothing_is_saved_by_a_tap(self):
        data = store([tick('spanish')])
        before = copy.deepcopy(data)
        tap_habit(authorize=YES, read_checkins=lambda first, last: data, habit='spanish', today=TODAY)
        tap_habit(authorize=YES, read_checkins=lambda first, last: data, habit='reading', today=TODAY)
        self.assertEqual(data, before)


class LogWorkout(TestCase):
    def test_the_prototypes_four_kinds(self):
        self.assertEqual(KINDS, ('F45', 'Yoga', 'Walk or bike', 'Other'))
        for kind in KINDS:
            self.assertEqual(log(kind)['record']['kind'], kind)

    def test_returns_the_record_and_the_new_count(self):
        got = log('Yoga', store(workouts=[workout('w1', on=MONDAY)]), note='  Felt   good. ')
        self.assertEqual(got, dict(record=dict(on=TODAY, kind='Yoga', note='Felt good.', side='personal',
                                               agent='caesar'), count=2, target=3))

    def test_note_is_optional(self):
        self.assertIsNone(log()['record']['note'])
        self.assertIsNone(log(note='   ')['record']['note'])
        with self.assertRaises(ValueError):
            log(note=45)

    def test_last_weeks_workouts_do_not_inflate_the_count(self):
        self.assertEqual(log(data=store(workouts=[workout('w0', on='2026-12-20')]))['count'], 1)

    def test_unknown_week_gives_no_count_but_still_a_record(self):
        got = log('F45', store(workouts=None))
        self.assertEqual((got['count'], got['record']['kind']), (None, 'F45'))

    def test_no_target_stays_none(self):
        self.assertIsNone(log(data=store(target=None))['target'])

    def test_unknown_kind_is_refused_before_anything_is_read(self):
        calls = []
        read = lambda first, last: calls.append(1) or store()
        for bad in ('Deal review', 'yoga', None):
            with self.assertRaises(ValueError):
                log_workout(authorize=YES, read_checkins=read, kind=bad, today=TODAY)
        self.assertEqual(calls, [])

    def test_nothing_is_saved_or_booked(self):
        data = store()
        before = copy.deepcopy(data)
        got = log_workout(authorize=YES, read_checkins=lambda first, last: data, kind='F45', today=TODAY)
        self.assertEqual(data, before)
        self.assertNotIn('id', got['record'])      # the caller gives it one when it saves
        self.assertNotIn('class', repr(got).lower())  # logging F45 does not sign him up for one
