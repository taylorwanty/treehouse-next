import copy
import re
from pathlib import Path
from unittest import TestCase
from health_day import (health_today, READINGS, LABELS, COMPARED, UNKNOWN, USUAL_DAYS, MIN_USUAL_DAYS,
                        RED_BELOW, GREEN_FROM, PAYBACK_FROM, PAYBACK_MOST)

YES = lambda: True
TODAY = '2026-12-24'
YESTERDAY = '2026-12-23'
AT = '2026-12-24T07:02'
# Made-up readings throughout. No real health data.


def on(back):
    """The date `back` days before TODAY."""
    from datetime import date, timedelta
    return (date.fromisoformat(TODAY) - timedelta(days=back)).isoformat()


def row(day=TODAY, **more):
    """A good day, the prototype's: slept 7h 05m against a need of 7h 45m."""
    got = dict(day=day, recovery=74, sleep_minutes=425, sleep_need_minutes=465, load=9.7, hrv_ms=68,
               resting_hr=57)
    got.update(more)
    return got


def low(day=TODAY, **more):
    """The prototype's low-recovery day: slept 5h 20m against a need of 7h 30m."""
    return row(day, recovery=34, sleep_minutes=320, sleep_need_minutes=450, hrv_ms=41, resting_hr=66, **more)


def history(days=10, **more):
    """Earlier days, yesterday first: his usual. Recovery 70, heart rate variability 65, resting 58."""
    values = dict(recovery=70, sleep_minutes=420, sleep_need_minutes=465, load=10.5, hrv_ms=65, resting_hr=58)
    values.update(more)
    return [row(on(back), **values) for back in range(1, days + 1)]


USUAL = object()


def store(days=USUAL, **more):
    """days=None means the rows could not be read."""
    got = dict(side='personal', rows=[row()] + history() if days is USUAL else days, source='File you downloaded',
               updated_at=AT, load_of=21, sleep_goal_minutes=None, wake_time='06:30')
    got.update(more)
    return got


def page(data=None, day=TODAY, **more):
    data = store() if data is None else data
    return health_today(authorize=YES, read_days=lambda first, last: copy.deepcopy(data), today=day, **more)


def reading(got, key):
    return next(r for r in got['readings'] + got['compared'] if r['key'] == key)


class Owner(TestCase):
    def test_owner_is_checked_before_anything_is_read(self):
        def never(first, last):
            raise AssertionError('read before the owner check')
        for answer in (False, None, 'yes', 1):
            with self.assertRaises(PermissionError):
                health_today(authorize=lambda: answer, read_days=never, today=TODAY)

    def test_it_reads_once_and_asks_for_the_days_it_needs(self):
        asked = []

        def read(first, last):
            asked.append((first, last))
            return store()
        health_today(authorize=YES, read_days=read, today=TODAY)
        self.assertEqual(asked, [(on(USUAL_DAYS + 1), TODAY)])

    def test_the_reader_s_records_are_not_changed(self):
        data = store()
        before = copy.deepcopy(data)
        health_today(authorize=YES, read_days=lambda first, last: data, today=TODAY)
        self.assertEqual(data, before)


class PersonalOnly(TestCase):
    def test_the_reply_must_say_personal(self):
        for side in ('work', None, 'both', ''):
            with self.assertRaises(ValueError):
                page(store(side=side))
        data = store()
        del data['side']
        with self.assertRaises(ValueError):
            page(data)

    def test_a_row_marked_for_work_is_refused_even_when_it_is_an_old_one(self):
        with self.assertRaises(ValueError):
            page(store([row(side='work')]))
        with self.assertRaises(ValueError):
            page(store([row(), row(on(200), side='work')]))

    def test_the_page_says_whose_it_is(self):
        got = page()
        self.assertEqual((got['side'], got['agent'], got['day']), ('personal', 'caesar', TODAY))

    def test_nothing_in_the_file_names_one_device_or_reaches_outside(self):
        """A new band fits by writing the same rows: no maker's name, no import but dates."""
        source = Path(__file__).with_name('health_day.py').read_text().lower()
        for word in ('whoop', 'oura', 'garmin', 'fitbit', 'apple', 'strain'):
            self.assertNotIn(word, source)
        imports = re.findall(r'^(?:from|import) (\w+)', source, re.M)
        self.assertEqual(imports, ['datetime'])
        for word in ('open(', 'requests', 'urllib', 'socket', 'subprocess'):
            self.assertNotIn(word, source)


class ThreeReadings(TestCase):
    def test_always_the_three_in_order(self):
        for data in (store(), store([]), store(None), store([row(recovery=None, sleep_minutes=None)])):
            got = page(data)
            self.assertEqual([r['key'] for r in got['readings']], list(READINGS))
            self.assertEqual([r['label'] for r in got['readings']], ['Sleep', 'Recovery', 'Recent load'])

    def test_the_prototype_s_good_day(self):
        got = page(store([row()] + history(load=9.7)))
        sleep, recovery, load = got['readings']
        self.assertEqual((recovery['value'], recovery['text'], recovery['band'], recovery['percent']),
                         (74, '74%', 'good', 74))
        self.assertEqual((sleep['value'], sleep['text']), (91, '91%'))     # 425 of 465 minutes
        self.assertEqual((load['text'], load['band'], load['percent']), ('Mid', 'mid', 46))

    def test_the_device_s_own_sleep_score_is_used_when_the_row_has_one(self):
        got = page(store([row(sleep_percent=88)] + history()))
        self.assertEqual((got['readings'][0]['value'], got['readings'][0]['kind']), (88, 'measured'))

    def test_sleep_worked_out_from_minutes_says_it_is_estimated(self):
        got = page()
        self.assertEqual(got['readings'][0]['kind'], 'estimated')
        self.assertEqual(got['readings'][1]['kind'], 'measured')
        self.assertEqual(got['readings'][2]['kind'], 'measured')

    def test_sleep_longer_than_needed_is_not_more_than_all_of_it(self):
        got = page(store([row(sleep_minutes=520)] + history()))
        self.assertEqual(got['readings'][0]['value'], 100)

    def test_sleep_with_no_need_on_record_has_no_percent(self):
        got = page(store([row(sleep_need_minutes=None)] + history()))
        self.assertIsNone(got['readings'][0]['value'])
        self.assertEqual(got['readings'][0]['detail'], UNKNOWN)
        self.assertEqual(got['sleep']['slept_text'], 'Slept 7h 05m.')       # the time slept is still known

    def test_his_own_sleep_goal_is_used_when_the_row_has_no_need(self):
        got = page(store([row(sleep_need_minutes=None)] + history(), sleep_goal_minutes=450))
        self.assertEqual(got['readings'][0]['value'], 94)                    # 425 of 450
        self.assertEqual(got['sleep']['need_minutes'], 450)

    def test_the_row_s_need_comes_before_his_goal(self):
        got = page(store([row()] + history(), sleep_goal_minutes=400))
        self.assertEqual(got['sleep']['need_minutes'], 465)

    def test_recovery_colors_are_the_prototype_s(self):
        for value, band in ((0, 'low'), (RED_BELOW - 1, 'low'), (RED_BELOW, 'mid'), (GREEN_FROM - 1, 'mid'),
                            (GREEN_FROM, 'good'), (100, 'good')):
            self.assertEqual(page(store([row(recovery=value)]))['readings'][1]['band'], band, value)

    def test_recent_load_is_yesterday_s_the_last_full_day(self):
        got = page(store([row(load=1.0), row(YESTERDAY, load=17.2)]))
        load = got['readings'][2]
        self.assertEqual((load['value'], load['text'], load['day']), (17.2, 'High', YESTERDAY))
        self.assertEqual(got['readings'][1]['day'], TODAY)

    def test_load_bands(self):
        """The band goes by the whole percent the ring shows: 14 of 21 is 67."""
        for value, text in ((0, 'Low'), (7, 'Low'), (7.2, 'Mid'), (13.9, 'Mid'), (14, 'High'), (21, 'High')):
            got = page(store([row(), row(YESTERDAY, load=value)]))
            self.assertEqual(got['readings'][2]['text'], text, value)

    def test_load_with_no_scale_is_a_number_not_a_guess_at_low_mid_or_high(self):
        got = page(store([row(), row(YESTERDAY, load=9.7)], load_of=None))
        load = got['readings'][2]
        self.assertEqual((load['value'], load['text'], load['band'], load['percent']), (9.7, '9.7', None, None))

    def test_another_band_s_scale_fits(self):
        got = page(store([row(), row(YESTERDAY, load=82)], load_of=100))
        self.assertEqual((got['readings'][2]['text'], got['readings'][2]['percent']), ('High', 82))


class NotKnown(TestCase):
    def test_no_row_for_today_is_not_known_and_older_numbers_are_not_shown_as_today_s(self):
        got = page(store(history()))
        sleep, recovery, load = got['readings']
        for r in (sleep, recovery):
            self.assertEqual((r['value'], r['text'], r['detail'], r['kind'], r['usual'], r['updated_at']),
                             (None, None, UNKNOWN, None, None, None))
        self.assertEqual(load['day'], YESTERDAY)                 # yesterday's load is still yesterday's
        self.assertEqual(got['compared'], [])
        self.assertEqual(got['latest_day'], YESTERDAY)
        self.assertIsNone(got['sleep']['line'])

    def test_rows_that_could_not_be_read(self):
        for data in (store(None),):
            got = page(data)
            self.assertFalse(got['known'])
            self.assertEqual([r['detail'] for r in got['readings']], [UNKNOWN] * 3)
            self.assertIsNone(got['latest_day'])
            self.assertIsNone(got['updated_line'])
        data = store()
        del data['rows']
        self.assertFalse(page(data)['known'])

    def test_no_rows_at_all_is_read_but_empty(self):
        got = page(store([]))
        self.assertTrue(got['known'])
        self.assertEqual([r['value'] for r in got['readings']], [None] * 3)
        self.assertEqual([d['value'] for d in got['week']], [None] * 7)

    def test_a_missing_number_is_never_zero(self):
        got = page(store([dict(day=TODAY)] + history()))
        for r in got['readings'][:2]:
            self.assertIsNone(r['value'])
            self.assertIsNone(r['percent'])
        self.assertEqual(got['sleep']['debt_minutes'], None)
        self.assertEqual(got['week'][-1], dict(day=TODAY, value=None, band=None))

    def test_a_zero_is_a_reading(self):
        got = page(store([row(recovery=0)]))
        self.assertEqual((got['readings'][1]['value'], got['readings'][1]['text']), (0, '0%'))


class Usual(TestCase):
    def test_each_reading_is_set_beside_his_own_average(self):
        got = page()
        self.assertEqual((reading(got, 'recovery')['usual'], reading(got, 'recovery')['usual_text']),
                         (70, 'usually 70%'))
        self.assertEqual((reading(got, 'hrv_ms')['usual'], reading(got, 'hrv_ms')['usual_text']), (65, 'usually 65'))
        self.assertEqual(reading(got, 'resting_hr')['usual_text'], 'usually 58')
        self.assertEqual(reading(got, 'sleep')['usual_text'], 'usually 90%')      # 420 of 465
        self.assertEqual(reading(got, 'load')['usual_text'], 'usually Mid')

    def test_today_is_not_part_of_his_usual(self):
        got = page(store([row(recovery=10)] + history()))
        self.assertEqual(reading(got, 'recovery')['usual'], 70)

    def test_too_few_earlier_days_means_no_usual_and_no_tag(self):
        got = page(store([row()] + history(MIN_USUAL_DAYS - 1)))
        for key in ('recovery', 'sleep', 'hrv_ms', 'resting_hr'):
            r = reading(got, key)
            self.assertEqual((r['usual'], r['usual_text'], r['compare'], r['tag']), (None, None, None, None), key)
        got = page(store([row()] + history(MIN_USUAL_DAYS)))
        self.assertEqual(reading(got, 'recovery')['usual'], 70)

    def test_days_with_no_number_do_not_count_toward_the_seven(self):
        days = [row()] + history(MIN_USUAL_DAYS)
        days[3]['hrv_ms'] = None
        got = page(store(days))
        self.assertIsNone(reading(got, 'hrv_ms')['usual'])
        self.assertEqual(reading(got, 'recovery')['usual'], 70)

    def test_days_older_than_the_window_are_left_out(self):
        old = [row(on(back), recovery=10) for back in range(USUAL_DAYS + 1, USUAL_DAYS + 20)]
        got = page(store([row()] + history() + old))
        self.assertEqual(reading(got, 'recovery')['usual'], 70)

    def test_load_s_usual_is_the_days_before_the_day_it_is_for(self):
        days = [row(), row(YESTERDAY, load=20)] + [row(on(back), load=4) for back in range(2, 12)]
        load = reading(page(store(days)), 'load')
        self.assertEqual((load['text'], load['usual'], load['usual_text']), ('High', 4, 'usually Low'))
        self.assertIsNone(load['compare'])       # load is neither good nor bad by itself

    def test_the_prototype_s_tags(self):
        good = page()
        self.assertEqual((reading(good, 'hrv_ms')['tag'], reading(good, 'resting_hr')['tag']),
                         ('Normal', 'Normal'))
        bad = page(store([low()] + history()))
        self.assertEqual((reading(bad, 'hrv_ms')['tag'], reading(bad, 'resting_hr')['tag']),
                         ('Watch', 'Watch'))
        self.assertEqual(reading(bad, 'recovery')['compare'], 'watch')

    def test_watch_is_only_the_worse_side(self):
        got = page(store([row(hrv_ms=120, resting_hr=40, recovery=99)] + history()))
        for key in ('hrv_ms', 'resting_hr', 'recovery'):
            self.assertEqual(reading(got, key)['compare'], 'normal', key)

    def test_within_a_tenth_of_usual_is_normal(self):
        got = page(store([row(hrv_ms=59, resting_hr=63)] + history()))     # 65 less 9%; 58 plus 9%
        self.assertEqual((reading(got, 'hrv_ms')['compare'], reading(got, 'resting_hr')['compare']),
                         ('normal', 'normal'))
        got = page(store([row(hrv_ms=58, resting_hr=64)] + history()))
        self.assertEqual((reading(got, 'hrv_ms')['compare'], reading(got, 'resting_hr')['compare']),
                         ('watch', 'watch'))

    def test_compared_lists_only_what_today_s_row_has(self):
        got = page(store([row(resting_hr=None)] + history()))
        self.assertEqual([r['key'] for r in got['compared']], ['hrv_ms'])
        self.assertEqual([r['key'] for r in page()['compared']], list(COMPARED))
        self.assertEqual(page()['compared'][0]['label'], LABELS['hrv_ms'])


class SleepDebt(TestCase):
    def test_the_prototype_s_two_lines(self):
        self.assertEqual(page()['sleep']['line'], 'Slept 7h 05m. Sleep debt is 40 min.')
        self.assertEqual(page(store([low()] + history()))['sleep']['line'], 'Slept 5h 20m. Sleep debt is 2h 10m.')

    def test_worked_out_debt_says_it_is_estimated(self):
        got = page()['sleep']
        self.assertEqual((got['debt_minutes'], got['debt_kind'], got['slept_minutes']), (40, 'estimated', 425))

    def test_the_device_s_own_debt_figure_wins_and_is_measured(self):
        got = page(store([row(sleep_debt_minutes=95)] + history()))['sleep']
        self.assertEqual((got['debt_minutes'], got['debt_kind'], got['debt_text']),
                         (95, 'measured', 'Sleep debt is 1h 35m.'))

    def test_no_need_on_record_means_no_debt_figure(self):
        got = page(store([row(sleep_need_minutes=None)] + history()))['sleep']
        self.assertEqual((got['debt_minutes'], got['debt_text'], got['debt_kind']), (None, None, None))
        self.assertEqual(got['line'], 'Slept 7h 05m.')

    def test_sleeping_past_the_need_is_no_debt_not_a_negative_one(self):
        got = page(store([row(sleep_minutes=500)] + history()))['sleep']
        self.assertEqual((got['debt_minutes'], got['debt_text']), (0, 'No sleep debt.'))

    def test_no_sleep_reading_means_no_line(self):
        got = page(store([row(sleep_minutes=None)] + history()))['sleep']
        self.assertEqual((got['slept_minutes'], got['debt_minutes'], got['line']), (None, None, None))


class Tonight(TestCase):
    def test_the_prototype_s_good_day(self):
        got = page(first_event_tomorrow='2026-12-25T09:00')['tonight']
        self.assertEqual(got['line'], 'Lights out by 10:30 PM for a 6:30 wake-up.')
        self.assertEqual(got['reason'], 'Your first event tomorrow is at 9:00 AM.')
        self.assertEqual((got['lights_out_at'], got['wake_at'], got['earlier_by_minutes'], got['kind']),
                         ('2026-12-24T22:30', '2026-12-25T06:30', 0, 'suggested'))

    def test_the_prototype_s_low_day_goes_earlier_to_pay_back_sleep(self):
        got = page(store([low()] + history()), first_event_tomorrow='2026-12-25T09:00')['tonight']
        self.assertEqual(got['line'], 'Lights out by 9:45 PM for a 6:30 wake-up.')
        self.assertEqual(got['reason'], 'Earlier than usual, to pay back sleep.')
        self.assertEqual(got['earlier_by_minutes'], 60)

    def test_no_wake_up_time_means_no_suggestion(self):
        self.assertIsNone(page(store(wake_time=None))['tonight'])

    def test_no_sleep_need_means_no_suggestion(self):
        self.assertIsNone(page(store([row(sleep_need_minutes=None)] + history()))['tonight'])

    def test_his_goal_and_wake_up_time_are_enough_when_today_has_no_row(self):
        got = page(store([], sleep_goal_minutes=450))['tonight']
        self.assertEqual((got['lights_out_at'], got['earlier_by_minutes'], got['reason']),
                         ('2026-12-24T22:45', 0, None))

    def test_debt_under_an_hour_does_not_move_it(self):
        got = page(store([row(sleep_debt_minutes=PAYBACK_FROM - 1)] + history()))['tonight']
        self.assertEqual(got['earlier_by_minutes'], 0)

    def test_it_moves_by_half_the_debt_in_quarter_hours_and_never_more_than_an_hour(self):
        for debt, earlier in ((60, 30), (89, 30), (90, 45), (120, 60), (130, 60), (600, PAYBACK_MOST)):
            got = page(store([row(sleep_debt_minutes=debt)] + history()))['tonight']
            self.assertEqual(got['earlier_by_minutes'], earlier, debt)

    def test_a_late_wake_up_can_put_lights_out_after_midnight(self):
        got = page(store(wake_time='09:00'))['tonight']
        self.assertEqual((got['lights_out_at'], got['line']),
                         ('2026-12-25T01:00', 'Lights out by 1:00 AM for a 9:00 wake-up.'))

    def test_noon_and_midnight_are_written_as_twelve(self):
        got = page(first_event_tomorrow='2026-12-25T12:05')['tonight']
        self.assertEqual(got['reason'], 'Your first event tomorrow is at 12:05 PM.')

    def test_the_first_event_must_be_tomorrow_and_written_as_a_time(self):
        for bad in ('2026-12-24T09:00', '2026-12-26T09:00', '2026-12-25 09:00', '2026-12-25', '09:00', 9):
            with self.assertRaises(ValueError):
                page(first_event_tomorrow=bad)

    def test_a_bad_wake_up_time_stops_the_page(self):
        for bad in ('6:30', '25:00', '06:30:00', 630, ''):
            with self.assertRaises(ValueError):
                page(store(wake_time=bad))


class UpdateTimes(TestCase):
    def test_every_reading_carries_its_day_and_update_time(self):
        got = page()
        for r in got['readings'] + got['compared']:
            self.assertEqual(r['updated_at'], AT, r['key'])
            self.assertIn(r['day'], (TODAY, YESTERDAY))
        self.assertEqual((got['updated_at'], got['updated_line']), (AT, 'Updated 7:02 AM'))
        self.assertEqual(got['sleep']['updated_at'], AT)
        self.assertEqual(got['source'], 'File you downloaded')

    def test_a_row_s_own_time_comes_before_the_file_s(self):
        got = page(store([row(updated_at='2026-12-24T06:15')] + history()))
        self.assertEqual(reading(got, 'recovery')['updated_at'], '2026-12-24T06:15')
        self.assertEqual(reading(got, 'load')['updated_at'], AT)
        self.assertEqual(got['updated_at'], AT)       # the newest of what is shown

    def test_an_update_from_another_day_says_which(self):
        got = page(store(history(), updated_at='2026-12-23T21:40'))
        self.assertEqual(got['updated_line'], 'Updated Dec 23, 9:40 PM')

    def test_no_update_time_is_none_not_now(self):
        got = page(store(updated_at=None))
        self.assertEqual((got['updated_at'], got['updated_line']), (None, None))
        self.assertIsNone(reading(got, 'recovery')['updated_at'])

    def test_times_must_be_written_the_shared_way(self):
        for bad in ('2026-12-24 07:02', '2026-12-24T07:02:00', '2026-12-24', 'this morning', 7):
            with self.assertRaises(ValueError):
                page(store(updated_at=bad))
            with self.assertRaises(ValueError):
                page(store([row(updated_at=bad)]))


class Week(TestCase):
    def test_seven_days_ending_today_oldest_first(self):
        got = page()['week']
        self.assertEqual([d['day'] for d in got], [on(back) for back in range(6, -1, -1)])
        self.assertEqual([d['value'] for d in got], [70] * 6 + [74])
        self.assertEqual(got[-1]['band'], 'good')

    def test_a_day_with_no_row_is_a_gap_not_a_zero(self):
        days = [row()] + [r for r in history() if r['day'] != on(3)]
        got = page(store(days))['week']
        self.assertEqual(got[3], dict(day=on(3), value=None, band=None))


class BadRows(TestCase):
    """Nothing is clipped, rounded into range or guessed: a bad row stops the page."""

    def test_numbers_out_of_range(self):
        for field, value in (('recovery', 101), ('recovery', -1), ('sleep_minutes', 1441), ('sleep_minutes', -5),
                             ('sleep_need_minutes', -1), ('sleep_need_minutes', 1441), ('sleep_percent', 120), ('sleep_debt_minutes', -1),
                             ('load', 21.5), ('load', -0.1), ('hrv_ms', 0), ('hrv_ms', 900),
                             ('resting_hr', 5), ('resting_hr', 300)):
            with self.assertRaises(ValueError, msg=(field, value)):
                page(store([row(**{field: value})]))

    def test_things_that_are_not_numbers(self):
        for value in ('74', '74%', True, [74], float('nan')):
            with self.assertRaises(ValueError, msg=repr(value)):
                page(store([row(recovery=value)]))

    def test_two_rows_for_one_day(self):
        with self.assertRaises(ValueError):
            page(store([row(), row(recovery=50)]))

    def test_a_row_dated_after_today(self):
        with self.assertRaises(ValueError):
            page(store([row('2026-12-25')]))

    def test_dates_must_be_real_and_written_one_way(self):
        for bad in ('2026-02-30', '20261224', '12/24/2026', '2026-12-24T07:02'):
            with self.assertRaises(ValueError):
                page(store([row(bad)]))
        with self.assertRaises(ValueError):
            page(day='20261224')

    def test_a_bad_scale_or_goal(self):
        for bad in (0, -21, '21', True):
            with self.assertRaises(ValueError):
                page(store(load_of=bad))
            with self.assertRaises(ValueError):
                page(store([row(load_of=bad)]))
        for bad in (-1, 2000, '450', True):
            with self.assertRaises(ValueError):
                page(store(sleep_goal_minutes=bad))

    def test_the_reply_must_be_a_dictionary(self):
        for bad in (None, [], 'rows'):
            with self.assertRaises(ValueError):
                health_today(authorize=YES, read_days=lambda first, last: bad, today=TODAY)


class RowsFromTheFileReader(TestCase):
    """The rows whoop_csv.py hands back are read here unchanged. Made-up file."""

    HEAD = ('Cycle start time,Wake onset,Recovery score %,Day Strain,Heart rate variability (ms),'
            'Resting heart rate (bpm),Asleep duration (min),Sleep performance %,Sleep need (min),Sleep debt (min)\n')

    def file_rows(self):
        import whoop_csv
        from datetime import date, timedelta
        lines = []
        for back in range(10, -1, -1):
            woke = date.fromisoformat(on(back))
            lines.append('%s 22:40:00,%s 06:30:00,%s,%s,%s,%s,%s,%s,465,%s' % (
                woke - timedelta(days=1), woke, 74 if back == 0 else 70, 9.7, 68 if back == 0 else 65,
                57 if back == 0 else 58, 425, 88, 40))
        got = whoop_csv.read_whoop_file(authorize=YES, today=TODAY, read_file=lambda: dict(
            side='personal', name='physiological_cycles.csv', text=self.HEAD + '\n'.join(lines) + '\n',
            downloaded_on=TODAY))
        self.assertEqual((len(got['rows']), got['bad']), (11, []))
        return got['rows']

    def test_the_page_is_built_from_those_rows_as_they_are(self):
        rows = self.file_rows()
        got = page(dict(side='personal', rows=rows, wake_time='06:30'))
        sleep, recovery, load = got['readings']
        self.assertEqual((sleep['text'], sleep['kind']), ('88%', 'measured'))
        self.assertEqual((recovery['text'], recovery['usual_text'], recovery['tag']), ('74%', 'usually 70%', 'Normal'))
        self.assertEqual((load['text'], load['day']), ('Mid', YESTERDAY))        # 9.7 of the row's own 21
        self.assertEqual([(r['key'], r['text'], r['usual_text'], r['tag']) for r in got['compared']],
                         [('hrv_ms', '68', 'usually 65', 'Normal'), ('resting_hr', '57', 'usually 58', 'Normal')])
        self.assertEqual(got['sleep']['line'], 'Slept 7h 05m. Sleep debt is 40 min.')
        self.assertEqual(got['sleep']['debt_kind'], 'measured')
        self.assertEqual(got['tonight']['line'], 'Lights out by 10:30 PM for a 6:30 wake-up.')

    def test_a_file_has_a_date_and_no_time_so_the_page_says_as_of(self):
        got = page(dict(side='personal', rows=self.file_rows()))
        self.assertEqual((got['updated_at'], got['as_of'], got['updated_line']), (None, TODAY, 'As of Dec 24'))
        for r in got['readings'] + got['compared']:
            self.assertEqual((r['updated_at'], r['as_of']), (None, TODAY), r['key'])

    def test_every_name_the_page_reads_is_one_the_file_reader_writes(self):
        import health_day
        self.assertLessEqual(set(health_day.LIMITS) | {'day', 'load_of', 'as_of'}, set(self.file_rows()[0]))


class Scales(TestCase):
    def test_a_row_s_own_scale_comes_before_the_reply_s(self):
        got = page(store([row(), row(YESTERDAY, load=82, load_of=100)]))
        self.assertEqual((got['readings'][2]['text'], got['readings'][2]['percent']), ('High', 82))

    def test_load_above_its_own_scale_is_refused(self):
        with self.assertRaises(ValueError):
            page(store([row(), row(YESTERDAY, load=30)]))
        page(store([row(), row(YESTERDAY, load=30)], load_of=None))       # no scale known: a number only

    def test_his_usual_load_does_not_mix_two_bands_scales(self):
        """After a change of band, the old band's days are not averaged with the new one's."""
        old = [row(on(back), load=10, load_of=21) for back in range(4, 14)]
        new = [row(on(back), load=60, load_of=100) for back in range(1, 4)]
        load = reading(page(store([row()] + new + old, load_of=None)), 'load')
        self.assertEqual((load['text'], load['usual'], load['usual_text']), ('Mid', None, None))
        more = [row(on(back), load=60, load_of=100) for back in range(1, 9)]
        load = reading(page(store([row()] + more + old[5:], load_of=None)), 'load')
        self.assertEqual((load['usual'], load['usual_text']), (60, 'usually Mid'))

    def test_a_sleep_need_of_nothing_is_no_need_on_record(self):
        got = page(store([row(sleep_need_minutes=0)]))
        self.assertIsNone(got['readings'][0]['value'])
        self.assertIsNone(got['sleep']['debt_minutes'])
        self.assertIsNone(got['tonight'])
        self.assertIsNone(page(store(sleep_goal_minutes=0, rows=[]))['tonight'])
