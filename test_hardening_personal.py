"""Break-it review, personal side (Dec 24). See HARDENING.md.

Awkward records and arguments for every Caesar-only module: missing fields, the wrong kind of
value, lists that are not lists, ids that cannot be told apart, dates that are not dates, very
long text. The rule held here: an awkward record is refused with a ValueError. It never crashes
the page with another kind of error, and it is never quietly read as something else.

The sweep uses the sample calls test_boundary.py already keeps for each module, so a new
Caesar-only module is swept as soon as it is added to ONE_SIDE. Made-up records only.
"""
import importlib
import inspect
from unittest import TestCase

import test_boundary as tb

YES = lambda: True
TODAY = '2026-12-24'
DROP = object()
AWKWARD = (None, '', '   ', 0, -1, 1.5, True, 'x' * 5000, [], {}, 'not a date', '2026-02-30', '2031-01-01',
           '1900-01-01', float('nan'), float('inf'), 10 ** 12, ['a'], {'a': 1}, '2026-12-24T25:00',
           '2026-12-24 13:00', '\u202e\x00', DROP)
PERSONAL = sorted(name for name, (build, side) in tb.ONE_SIDE.items() if side == 'personal')


def show(value):
    return 'field removed' if value is DROP else repr(value)[:30]


class EveryFieldOfEveryRecord(TestCase):
    def fields(self, build):
        """{slot: field names} of the sample records, found by watching with_mark."""
        found, keep = {}, tb.with_mark

        def watch(record, marks, slot):
            found.setdefault(slot, set()).update(record)
            return keep(record, marks, slot)
        tb.with_mark = watch
        try:
            build({})
        finally:
            tb.with_mark = keep
        return found

    def test_the_personal_modules_are_all_here(self):
        self.assertEqual(PERSONAL, ['class_suggestion', 'daily_habits', 'family_notes', 'health_day',
                                    'investment_plan', 'money_overview', 'points_perks', 'whoop_csv'],
                         'A new Caesar-only module is swept by itself; add its findings to HARDENING.md.')

    def test_an_awkward_value_in_any_field_is_refused_or_read_but_never_a_crash(self):
        keep, tried = tb.with_mark, 0
        for name in PERSONAL:
            build = tb.ONE_SIDE[name][0]
            for slot, keys in sorted(self.fields(build).items()):
                for key in sorted(keys):
                    for bad in AWKWARD:
                        def change(record, marks, at, slot=slot, key=key, bad=bad):
                            record = dict(record)
                            if at == slot:
                                record.pop(key, None) if bad is DROP else record.update({key: bad})
                            return record
                        tb.with_mark = change
                        try:
                            calls = build({})[0]
                            for n, call in enumerate(calls):
                                tried += 1
                                try:
                                    call()
                                except (ValueError, PermissionError):
                                    pass
                                except Exception as error:  # the finding: any other error is a crash
                                    self.fail('%s call %d, %s.%s = %s: %s %s' % (
                                        name, n, slot, key, show(bad), type(error).__name__, error))
                        finally:
                            tb.with_mark = keep
        self.assertGreater(tried, 5000)

    def test_an_awkward_argument_is_refused_or_read_but_never_a_crash(self):
        tried = 0
        for name in PERSONAL:
            module, build = importlib.import_module(name), tb.ONE_SIDE[name][0]
            own = {n: f for n, f in vars(module).items()
                   if inspect.isfunction(f) and not n.startswith('_') and f.__module__ == name}
            for fname, fn in sorted(own.items()):
                signature = inspect.signature(fn)
                for arg in signature.parameters:
                    if arg == 'authorize' or arg.startswith('read_'):
                        continue
                    for bad in AWKWARD[:-1]:
                        def changed(*a, _fn=fn, _sig=signature, _arg=arg, _bad=bad, **k):
                            bound = _sig.bind(*a, **k)
                            bound.arguments[_arg] = _bad
                            return _fn(*bound.args, **bound.kwargs)
                        setattr(module, fname, changed)
                        try:
                            for n, call in enumerate(build({})[0]):
                                tried += 1
                                try:
                                    call()
                                except (ValueError, PermissionError):
                                    pass
                                except Exception as error:
                                    self.fail('%s.%s(%s=%s): %s %s' % (name, fname, arg, show(bad),
                                                                       type(error).__name__, error))
                        finally:
                            setattr(module, fname, fn)
        self.assertGreater(tried, 1000)


def week(**more):
    return lambda first, last: dict(dict(side='personal', checkins=[], workouts=[], workout_target=3), **more)


class DailyHabits(TestCase):
    def today(self, **more):
        import daily_habits as m
        return m.habits_today(authorize=YES, today=TODAY, read_checkins=week(**more))

    def test_a_check_in_or_workout_with_a_field_missing_is_refused(self):
        for more in (dict(checkins=[dict(on=TODAY)]), dict(checkins=[dict(habit='reading')]),
                     dict(workouts=[dict(on=TODAY, kind='Yoga')]), dict(workouts=[dict(id='w1', kind='Yoga')]),
                     dict(workouts=[dict(id='w1', on=TODAY)]), dict(checkins=['reading']), dict(workouts=[None])):
            with self.assertRaises(ValueError):
                self.today(**more)

    def test_check_ins_and_workouts_must_be_lists(self):
        for more in (dict(checkins='reading'), dict(workouts=3), dict(checkins={'reading': True})):
            with self.assertRaises(ValueError):
                self.today(**more)

    def test_a_date_that_is_not_text_and_an_id_that_is_a_list(self):
        with self.assertRaises(ValueError):
            self.today(checkins=[dict(habit='reading', on=20261224)])
        with self.assertRaises(ValueError):
            self.today(workouts=[dict(id=['w1'], on=TODAY, kind='Yoga')])
        with self.assertRaises(ValueError):
            self.today(workouts=[dict(id=True, on=TODAY, kind='Yoga')])

    def test_a_very_long_workout_note_is_refused_not_cut(self):
        import daily_habits as m
        args = dict(authorize=YES, today=TODAY, kind='Yoga', read_checkins=week())
        self.assertEqual(len(m.log_workout(note='n' * m.MAX_NOTE, **args)['record']['note']), m.MAX_NOTE)
        with self.assertRaises(ValueError):
            m.log_workout(note='n' * (m.MAX_NOTE + 1), **args)

    def test_the_same_habit_said_another_way_is_not_guessed(self):
        for habit in ('Reading', 'read', 'morning walk', ' reading'):
            with self.assertRaises(ValueError):
                self.today(checkins=[dict(habit=habit, on=TODAY, source='manual_tap')])

    def test_empty_lists_are_a_real_nothing_not_unknown(self):
        got = self.today()
        self.assertEqual((got['done'], got['workouts']['count'], got['line']), (0, 0, 'Habits 0/5 \u00b7 Workouts 0/3 this week'))


class FamilyNotes(TestCase):
    def page(self, **more):
        import family_notes as m
        person = dict(dict(id='p1', side='personal', name='Theo', birthday='2019-01-16'), **more)
        return m.person_page(authorize=YES, today=TODAY, person_id='p1', read_people=lambda: [person])

    def test_ideas_gifts_and_notes_must_be_lists_of_whole_records(self):
        for more in (dict(ideas='train'), dict(given='book'), dict(notes=7), dict(ideas=None),
                     dict(ideas=[dict(name='Train', noted_on='2026-12-01')]), dict(ideas=[dict(id='g1', name='Train')]),
                     dict(given=[dict(name='Book')]), dict(notes=[dict(on='2026-12-01', text='x')]),
                     dict(notes=[dict(id='n1', text='x')]), dict(ideas=['train']), dict(notes=[None])):
            with self.assertRaises(ValueError, msg=str(more)):
                self.page(**more)

    def test_an_id_that_cannot_be_told_apart_is_refused(self):
        for bad in (['p1'], {'a': 1}, None, True, ''):
            with self.assertRaises(ValueError):
                self.page(id=bad)
            with self.assertRaises(ValueError):
                self.page(ideas=[dict(id=bad, name='Train', noted_on='2026-12-01')])

    def test_a_date_that_is_not_text(self):
        for more in (dict(last_contact=20261201, keep_in_touch_days=30),
                     dict(notes=[dict(id='n1', on=20261201, text='x')]),
                     dict(given=[dict(on=None, name='Book')])):
            with self.assertRaises(ValueError):
                self.page(**more)

    def test_gift_ideas_takes_the_same_care_when_called_by_itself(self):
        import family_notes as m
        for person in ('Theo', None, dict(ideas='train'), dict(given=[dict(name='Book')]),
                       dict(ideas=[dict(id=['g'], name='Train', noted_on='2026-12-01')])):
            with self.assertRaises(ValueError):
                m.gift_ideas(person, TODAY)

    def test_a_gift_given_with_no_name_does_not_hide_an_idea(self):
        import family_notes as m
        got = m.gift_ideas(dict(ideas=[dict(id='g1', name='Train', noted_on='2026-12-01')],
                                given=[dict(on='2025-12-25')]), TODAY)
        self.assertEqual([i['id'] for i in got], ['g1'])

    def test_the_same_gift_written_two_ways_is_one_idea(self):
        import family_notes as m
        got = m.gift_ideas(dict(ideas=[dict(id='a', name='Wooden train-set', noted_on='2026-12-01'),
                                       dict(id='b', name='wooden  trainset', noted_on='2026-12-02')]), TODAY)
        self.assertEqual(len(got), 1)

    def test_dates_in_the_wrong_order(self):
        with self.assertRaises(ValueError):
            self.page(last_contact='2027-01-05', keep_in_touch_days=30)   # contact after today
        with self.assertRaises(ValueError):
            self.page(birthday='2030-01-01')                              # born after today


class PointsPerks(TestCase):
    def page(self, balances=(), credits=()):
        import points_perks as m
        return m.points_perks(authorize=YES, today=TODAY, read_balances=lambda: balances, read_credits=lambda: credits)

    BALANCE = dict(id='b1', program='Travel card', kind='card_points', balance=84200, as_of='2026-12-01', source='told')
    CREDIT = dict(id='c1', name='Travel credit', card='Travel card', amount_cents=15000, used_cents=0, ends='2026-12-31')

    def test_a_balance_or_credit_with_a_field_missing_is_refused(self):
        for field in self.BALANCE:
            with self.assertRaises(ValueError, msg=field):
                self.page(balances=[{k: v for k, v in self.BALANCE.items() if k != field}])
        for field in ('id', 'name', 'card', 'ends'):
            with self.assertRaises(ValueError, msg=field):
                self.page(credits=[{k: v for k, v in self.CREDIT.items() if k != field}])

    def test_the_lists_must_be_lists_and_dates_text(self):
        for balances, credits in (('b1', ()), ((), 5), ([None], ()), ((), ['c1']),
                                  ([dict(self.BALANCE, as_of=20261201)], ()), ((), [dict(self.CREDIT, ends=None)]),
                                  ([dict(self.BALANCE, id=['b1'])], ()), ((), [dict(self.CREDIT, id={})])):
            with self.assertRaises(ValueError):
                self.page(balances, credits)

    def test_compare_refuses_half_an_option(self):
        import points_perks as m
        balances = self.page(balances=[self.BALANCE])['balances']
        for options in ([dict(points=30000)], [dict(balance_id='b1')], [dict(balance_id=['b1'], points=30000)],
                        'b1', [None]):
            with self.assertRaises(ValueError):
                m.compare(60000, options, balances)
        with self.assertRaises(ValueError):
            m.compare(60000, [dict(balance_id='b1', points=30000)], 'balances')

    def test_dates_in_the_wrong_order_and_amounts_that_cannot_be(self):
        with self.assertRaises(ValueError):
            self.page(balances=[dict(self.BALANCE, as_of='2027-01-01')])          # a balance from the future
        for more in (dict(used_cents=20000), dict(amount_cents=-1), dict(used_cents=1.5), dict(amount_cents=True)):
            with self.assertRaises(ValueError):
                self.page(credits=[dict(self.CREDIT, **more)])


class InvestmentPlan(TestCase):
    def state(self, holdings=(), opinions=(), mixes=None, choice=dict(mix_id='steady', chosen_on=TODAY)):
        import investment_plan as m
        answers = {key: 'An answer' for key in m.KEYS}
        return m.plan_state(authorize=YES, read_answers=lambda: answers,
                            read_mixes=lambda: tb.MIXES if mixes is None else mixes, read_choice=lambda: choice,
                            read_holdings=lambda: holdings, read_opinions=lambda: opinions)

    def test_a_share_that_is_not_a_number_is_refused(self):
        """Before: True counted as 1 percent, and text or a missing percent crashed the page."""
        for percent in (True, '40', None, float('nan'), float('inf'), -1, [40]):
            with self.assertRaises(ValueError, msg=repr(percent)):
                self.state(holdings=[dict(asset_class='us_large', percent=percent)])
        for holding in (dict(percent=40), dict(asset_class='us_large'), dict(asset_class='', percent=40),
                        dict(asset_class=['us_large'], percent=40), 'us_large'):
            with self.assertRaises(ValueError):
                self.state(holdings=[holding])

    def test_shares_as_weights_still_work(self):
        got = self.state(holdings=[dict(asset_class='us_large', percent=300), dict(asset_class='bonds', percent=100)])
        have = {row['asset_class']: row['have'] for row in got['comparison']}
        self.assertEqual((have['us_large'], have['bonds']), (75, 25))

    def test_a_mix_an_opinion_or_a_choice_with_a_field_missing_is_refused(self):
        whole = tb.MIXES[0]
        for field in ('id', 'name', 'shares'):
            with self.assertRaises(ValueError, msg=field):
                self.state(mixes=[{k: v for k, v in whole.items() if k != field}, tb.MIXES[1]])
        for shares in ('half and half', [50, 50], {1: 100}, {'': 100}):
            with self.assertRaises(ValueError):
                self.state(mixes=[dict(whole, shares=shares), tb.MIXES[1]])
        with self.assertRaises(ValueError):
            self.state(choice=dict(chosen_on=TODAY))
        opinion = dict(id='o1', kind='left_list', text='A view', source='Newsletter', date=TODAY)
        for field in ('id', 'kind', 'text'):
            with self.assertRaises(ValueError, msg=field):
                self.state(opinions=[{k: v for k, v in opinion.items() if k != field}])
        with self.assertRaises(ValueError):
            self.state(opinions=[dict(opinion, asset_class=['bonds'])])
        for many in ('mixes', 5):
            with self.assertRaises(ValueError):
                self.state(holdings=many)

    def test_a_very_long_answer_is_refused_not_cut(self):
        import investment_plan as m
        self.assertEqual(len(m.answer({}, m.KEYS[0], 'a' * m.MAX_ANSWER)[m.KEYS[0]]), m.MAX_ANSWER)
        with self.assertRaises(ValueError):
            m.answer({}, m.KEYS[0], 'a' * (m.MAX_ANSWER + 1))
        with self.assertRaises(ValueError):
            m.answer(['not', 'answers'], m.KEYS[0], 'Fine')
        self.assertEqual(m.answer(None, m.KEYS[0], ' Fine '), {m.KEYS[0]: 'Fine'})


class HealthAndClasses(TestCase):
    def test_health_rows_must_be_a_list_of_rows_with_a_day(self):
        import health_day as m
        for rows in ('rows', 5, [dict(recovery=70)], [None], [dict(day=20261224)], [dict(day=None)]):
            with self.assertRaises(ValueError, msg=repr(rows)):
                m.health_today(authorize=YES, today=TODAY, read_days=lambda a, b: dict(side='personal', rows=rows))

    def test_a_whoop_file_with_no_download_date_is_refused(self):
        import whoop_csv as m
        for more in ({}, dict(downloaded_on=None), dict(downloaded_on=20261224)):
            with self.assertRaises(ValueError):
                m.read_whoop_file(authorize=YES, today=TODAY, read_file=lambda: dict(
                    dict(side='personal', name='a.csv', text='Cycle start time,Day Strain\n'), **more))

    def day(self, **more):
        import class_suggestion as m
        reply = dict(dict(side='personal', classes=[], events=[], workouts=[], workout_target=3), **more)
        return m.class_suggestion(authorize=YES, now='2026-12-24T13:00', read_day=lambda a, b: reply)

    def test_class_day_records_with_a_field_missing_or_the_wrong_kind_are_refused(self):
        for more in (dict(classes='F45'), dict(events=5), dict(workouts='yoga'), dict(rest_days=20261224),
                     dict(classes=[dict(start='2026-12-24T17:30', end='2026-12-24T18:15')]),
                     dict(classes=[dict(id='k1', end='2026-12-24T18:15')]),
                     dict(classes=[dict(id=['k1'], start='2026-12-24T17:30', end='2026-12-24T18:15')]),
                     dict(events=[dict(id='e1', start='2026-12-24T15:00')]), dict(events=[dict(start='2026-12-24T15:00')]),
                     dict(workouts=[dict(id='w1')]), dict(workouts=[dict(on='2026-12-22')]), dict(workouts=[None]),
                     dict(recovery='good'), dict(recovery=dict(level='good'))):
            with self.assertRaises(ValueError, msg=str(more)):
                self.day(**more)

    def test_dates_in_the_wrong_order(self):
        for more in (dict(classes=[dict(id='k1', name='F45', start='2026-12-24T18:15', end='2026-12-24T17:30')]),
                     dict(events=[dict(id='e1', start='2026-12-24T16:00', end='2026-12-24T15:00')]),
                     dict(workouts=[dict(id='w1', on='2026-12-25')]), dict(declined_on='2026-12-25')):
            with self.assertRaises(ValueError, msg=str(more)):
                self.day(**more)
