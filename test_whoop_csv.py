"""Tests for whoop_csv.py. Made-up readings only; no file is opened and nothing is fetched."""
from unittest import TestCase

import whoop_csv as m

YES = lambda: True
TODAY = '2026-12-24'
HEAD = ('Cycle start time,Cycle end time,Cycle timezone,Recovery score %,Resting heart rate (bpm),'
        'Heart rate variability (ms),Skin temp (celsius),Day Strain,Sleep onset,Wake onset,'
        'Sleep performance %,Asleep duration (min),Sleep need (min),Sleep debt (min)')


def line(start='2026-12-23 22:40:11', end='2026-12-24 22:10:00', zone='UTC-08:00', recovery='74', rhr='57',
         hrv='68', skin='33.4', strain='9.6', onset='2026-12-23 22:40:11', wake='2026-12-24 06:31:05',
         perf='88', asleep='425', need='465', debt='40'):
    return ','.join((start, end, zone, recovery, rhr, hrv, skin, strain, onset, wake, perf, asleep, need, debt))


def read(*lines, head=HEAD, side='personal', downloaded_on=TODAY, today=TODAY, name='physiological_cycles.csv',
         authorize=YES):
    text = '\n'.join((head,) + lines) + '\n'
    return m.read_whoop_file(authorize=authorize, today=today, read_file=lambda: dict(
        side=side, name=name, text=text, downloaded_on=downloaded_on))


class GoodRows(TestCase):
    def test_one_row_per_day_with_the_four_readings(self):
        got = read(line())
        self.assertEqual(got['bad'], [])
        self.assertEqual(got['rows'], [dict(
            day='2026-12-24', recovery=74, sleep_minutes=425, load=9.6, hrv_ms=68, sleep_percent=88,
            sleep_need_minutes=465, sleep_debt_minutes=40, resting_hr=57, woke_at='2026-12-24T06:31',
            load_of=21, source='file_download', as_of=TODAY, line=2, side='personal')])
        self.assertEqual((got['side'], got['agent'], got['device'], got['source'], got['file'], got['as_of']),
                         ('personal', 'caesar', 'whoop', 'file_download', 'physiological_cycles.csv', TODAY))

    def test_the_day_is_the_morning_he_woke(self):
        got = read(line(start='2026-12-22 23:55:00', wake='2026-12-23 07:02:00'))
        self.assertEqual(got['rows'][0]['day'], '2026-12-23')

    def test_with_no_wake_time_the_day_is_the_day_the_cycle_started(self):
        got = read(line(start='2026-12-22 08:00:00', wake='', onset='', perf='', asleep='', need='', debt=''))
        self.assertEqual((got['rows'][0]['day'], got['rows'][0]['woke_at']), ('2026-12-22', None))

    def test_rows_come_back_oldest_first_whatever_the_file_order(self):
        got = read(line(), line(start='2026-12-21 22:00:00', wake='2026-12-22 06:00:00'),
                   line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00'))
        self.assertEqual([r['day'] for r in got['rows']], ['2026-12-22', '2026-12-23', '2026-12-24'])
        self.assertEqual([r['line'] for r in got['rows']], [3, 4, 2])
        self.assertEqual((got['first_day'], got['last_day'], got['days_missing']), ('2026-12-22', '2026-12-24', 0))

    def test_an_empty_cell_is_not_known_and_never_zero(self):
        row = read(line(recovery='', hrv='', debt=''))['rows'][0]
        self.assertIsNone(row['recovery'])
        self.assertIsNone(row['hrv_ms'])
        self.assertIsNone(row['sleep_debt_minutes'])
        self.assertEqual(row['load'], 9.6)

    def test_a_real_zero_stays_zero(self):
        row = read(line(debt='0', strain='0.0'))['rows'][0]
        self.assertEqual((row['sleep_debt_minutes'], row['load']), (0, 0))

    def test_numbers_are_kept_as_written(self):
        row = read(line(recovery='74.0', strain='14.25', hrv='68.5'))['rows'][0]
        self.assertEqual((row['recovery'], row['load'], row['hrv_ms']), (74, 14.25, 68.5))
        self.assertIsInstance(row['recovery'], int)

    def test_headings_match_in_any_case_order_and_spacing(self):
        head = '\ufeffDAY  STRAIN, recovery score % ,Cycle Start Time'
        got = read('9.6,74,2026-12-24 06:00:00', head=head)
        self.assertEqual((got['rows'][0]['load'], got['rows'][0]['recovery']), (9.6, 74))
        self.assertEqual(got['columns_missing'], ['hrv_ms', 'resting_hr', 'sleep_debt_minutes', 'sleep_minutes',
                                                  'sleep_need_minutes', 'sleep_percent', 'woke'])
        self.assertIsNone(got['rows'][0]['hrv_ms'])

    def test_columns_it_was_not_asked_for_are_not_kept(self):
        got = read(line(skin='36.9'))
        self.assertNotIn(36.9, got['rows'][0].values())
        self.assertNotIn('UTC-08:00', got['rows'][0].values())
        self.assertEqual(set(got['rows'][0]), {'day', 'woke_at', 'load_of', 'source', 'as_of', 'line', 'side'}
                         | set(m.READINGS) | set(m.EXTRAS))

    def test_blank_lines_are_skipped_and_line_numbers_still_match_the_file(self):
        got = read(line(), '', line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00'), ',,,,,,,,,,,,,', '')
        self.assertEqual(sorted(r['line'] for r in got['rows']), [2, 4])
        self.assertEqual(got['bad'], [])

    def test_a_gap_in_the_days_is_counted_and_not_filled(self):
        got = read(line(), line(start='2026-12-19 22:00:00', wake='2026-12-20 06:00:00'))
        self.assertEqual(len(got['rows']), 2)
        self.assertEqual(got['days_missing'], 3)

    def test_names_carry_nothing_of_the_band(self):
        row = read(line())['rows'][0]
        for key in row:
            self.assertNotIn('whoop', key)
            self.assertNotIn('strain', key)
        self.assertNotIn('whoop', [v for v in row.values() if isinstance(v, str)])


class BadRows(TestCase):
    def only_bad(self, text_line, reason, column):
        got = read(line(), text_line)
        self.assertEqual(got['bad'], [dict(line=3, reason=reason, column=column)])
        self.assertEqual([r['line'] for r in got['rows']], [2], 'the good row beside it is kept')
        self.assertIn(reason, m.REASONS)
        return got

    def test_a_reading_that_is_not_a_number(self):
        self.only_bad(line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', recovery='high'),
                      'not_a_number', 'Recovery score %')
        self.only_bad(line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', hrv='nan'),
                      'not_a_number', 'Heart rate variability (ms)')
        self.only_bad(line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', strain='inf'),
                      'not_a_number', 'Day Strain')

    def test_a_reading_out_of_range_is_not_pulled_back_into_it(self):
        for field, value, column in (('recovery', '104', 'Recovery score %'), ('recovery', '-1', 'Recovery score %'),
                                     ('strain', '21.4', 'Day Strain'), ('hrv', '0', 'Heart rate variability (ms)'),
                                     ('asleep', '1500', 'Asleep duration (min)'),
                                     ('rhr', '12', 'Resting heart rate (bpm)'), ('perf', '101', 'Sleep performance %'),
                                     ('debt', '-5', 'Sleep debt (min)'), ('need', '2000', 'Sleep need (min)')):
            with self.subTest(field=field, value=value):
                self.only_bad(line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', **{field: value}),
                              'out_of_range', column)

    def test_the_edges_of_each_range_are_good(self):
        got = read(line(recovery='0', strain='21', perf='100', asleep='1440', hrv='1', rhr='20'),
                   line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', recovery='100', strain='0', rhr='250',
                        hrv='500', asleep='0'))
        self.assertEqual((got['bad'], len(got['rows'])), ([], 2))

    def test_a_bad_extra_reading_drops_the_whole_row(self):
        got = self.only_bad(line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', rhr='fast'),
                            'not_a_number', 'Resting heart rate (bpm)')
        self.assertEqual(len(got['rows']), 1)

    def test_no_date_and_a_date_that_cannot_be_read(self):
        self.only_bad(line(start=''), 'no_date', 'Cycle start time')
        self.only_bad(line(start='12/23/2026 10pm'), 'bad_date', 'Cycle start time')
        self.only_bad(line(start='2026-02-30 22:00:00'), 'bad_date', 'Cycle start time')
        self.only_bad(line(start='2026-12-22 22:00:00', wake='yesterday'), 'bad_date', 'Wake onset')

    def test_a_day_after_today_is_reported(self):
        self.only_bad(line(start='2026-12-24 22:00:00', wake='2026-12-25 06:00:00'), 'future_day', 'Wake onset')
        self.only_bad(line(start='2027-01-02 08:00:00', wake=''), 'future_day', 'Cycle start time')

    def test_a_row_with_none_of_the_four_readings(self):
        self.only_bad(line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00', recovery='', asleep='',
                           strain='', hrv=''), 'no_readings', None)

    def test_the_wrong_number_of_cells(self):
        self.only_bad(line(start='2026-12-22 22:00:00') + ',extra', 'wrong_cell_count', None)
        self.only_bad('2026-12-22 22:00:00,74', 'wrong_cell_count', None)

    def test_two_different_rows_for_one_day_are_both_reported_and_neither_is_picked(self):
        got = read(line(), line(recovery='31'), line(start='2026-12-22 22:00:00', wake='2026-12-23 06:00:00'))
        self.assertEqual(got['bad'], [dict(line=2, reason='duplicate_day', column='Cycle start time'),
                                      dict(line=3, reason='duplicate_day', column='Cycle start time')])
        self.assertEqual([r['day'] for r in got['rows']], ['2026-12-23'])

    def test_the_same_row_twice_is_one_row_and_no_report(self):
        got = read(line(), line())
        self.assertEqual((len(got['rows']), got['bad'], got['repeats']), (1, [], 1))
        self.assertEqual(got['rows'][0]['line'], 2)

    def test_a_report_never_repeats_a_reading(self):
        got = read(line(recovery='secret-104'), line(start='2026-12-22 22:00:00', wake='2026-12-23', hrv='999'))
        self.assertEqual(len(got['bad']), 2)
        for report in got['bad']:
            self.assertEqual(set(report), {'line', 'reason', 'column'})
            self.assertNotIn('secret-104', str(report))
            self.assertNotIn('999', str(report))

    def test_every_row_bad_gives_no_rows_and_no_days(self):
        got = read(line(recovery='x'))
        self.assertEqual((got['rows'], got['first_day'], got['last_day'], got['days_missing']), ([], None, None, 0))

    def test_headings_only_is_an_empty_result(self):
        got = read()
        self.assertEqual((got['rows'], got['bad']), ([], []))


class NotTheFile(TestCase):
    def test_refused_whole(self):
        for head, rows in (('Recovery score %,Day Strain', ('74,9.6',)),                 # no date column
                           ('Cycle start time,Skin temp (celsius)', ('2026-12-24 06:00:00,33',)),   # no reading
                           ('Cycle start time,Day Strain,day strain', ('2026-12-24 06:00:00,9,9',)),  # twice
                           ('', ())):
            with self.subTest(head=head):
                with self.assertRaises(ValueError):
                    read(*rows, head=head)

    def test_too_large(self):
        with self.assertRaises(ValueError):
            read(*[line()] * (m.MAX_ROWS + 1))
        with self.assertRaises(ValueError):
            read(line(zone='x' * m.MAX_BYTES))

    def test_text_must_be_text_and_the_file_a_dictionary(self):
        with self.assertRaises(ValueError):
            m.read_whoop_file(authorize=YES, today=TODAY, read_file=lambda: dict(
                side='personal', name='a.csv', text=b'bytes', downloaded_on=TODAY))
        with self.assertRaises(ValueError):
            m.read_whoop_file(authorize=YES, today=TODAY, read_file=lambda: HEAD)

    def test_dates_must_be_real_and_the_download_not_after_today(self):
        with self.assertRaises(ValueError):
            read(line(), downloaded_on='2026-12-25')
        with self.assertRaises(ValueError):
            read(line(), downloaded_on='Dec 24')
        with self.assertRaises(ValueError):
            read(line(), today='2026-12-32')


class Owner(TestCase):
    def test_owner_required_before_the_file_is_read(self):
        calls = []
        with self.assertRaises(PermissionError):
            m.read_whoop_file(authorize=lambda: False, today=TODAY, read_file=lambda: calls.append(1))
        with self.assertRaises(PermissionError):
            m.read_whoop_file(authorize=lambda: 'yes', today=TODAY, read_file=lambda: calls.append(1))
        self.assertEqual(calls, [])

    def test_personal_only_and_the_file_must_say_so(self):
        with self.assertRaises(ValueError):
            read(line(), side='work')
        with self.assertRaises(ValueError):
            m.read_whoop_file(authorize=YES, today=TODAY, read_file=lambda: dict(
                name='a.csv', text=HEAD, downloaded_on=TODAY))

    def test_it_takes_one_reader_and_nothing_that_could_save_or_send(self):
        import inspect
        self.assertEqual(sorted(inspect.signature(m.read_whoop_file).parameters), ['authorize', 'read_file', 'today'])
        source = inspect.getsource(m)
        for word in ('open(', 'urllib', 'requests', 'socket', 'subprocess', 'os.'):
            self.assertNotIn(word, source)
