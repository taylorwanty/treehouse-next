import copy
from pathlib import Path
from unittest import TestCase
from class_suggestion import (class_suggestion, view_class, decline, EFFORTS, LEVELS, LEAD, SOON, WINDOW_DAYS,
                              GAP_DAYS, STALE_AFTER_DAYS, ACTION_LABEL, DECLINE_LABEL, CALENDAR, CLEAR, NOT_CLEAR,
                              NOT_READ, EASY, DECLINED, REASONS)

YES = lambda: True
TODAY = '2026-12-24'   # a Thursday; the week began Monday Dec 21
NOW = TODAY + 'T13:00'
# Made-up classes, events, workouts and readings throughout.


def at(clock, day=TODAY):
    return '%sT%s' % (day, clock)


def cls(id='f45', name='F45 upper body', start='17:30', end='18:15', day=TODAY, city='Newport Beach',
        effort='hard', focus='Upper body', source='Class times typed in by Taylor', as_of='2026-12-22', **more):
    one = dict(id=id, name=name, start=at(start, day), end=at(end, day), city=city, place='Near home',
               effort=effort, focus=focus, link=None, source=source, as_of=as_of)
    one.update(more)
    return one


YOGA = dict(id='yoga', name='Gentle yoga', start='18:00', end='18:45', effort='gentle', focus='Yoga')


def event(id, start, end, day=TODAY, **more):
    one = dict(id=id, start=at(start, day), end=at(end, day), all_day=False, tentative=False)
    one.update(more)
    return one


def workout(id, on, focus=None, **more):
    return dict(id=id, on=on, focus=focus, **more)


def reading(level='good', updated='07:10', day=TODAY, **more):
    return dict(level=level, updated_at=at(updated, day), **more)


def store(classes=(cls(),), events=(), workouts=(), target=3, city='Newport Beach', recovery=None,
          rest_days=(), declined_on=None, **more):
    got = dict(side='personal', city=city, classes=None if classes is None else list(classes),
               events=None if events is None else list(events),
               workouts=None if workouts is None else list(workouts), workout_target=target,
               rest_days=list(rest_days), declined_on=declined_on, recovery=recovery)
    got.update(more)
    return got


def reader(data):
    return lambda first, last: copy.deepcopy(data)


def ask(data=None, now=NOW, **over):
    return class_suggestion(authorize=YES, read_day=reader(store(**over) if data is None else data), now=now)


def view(class_id='f45', now=NOW, **over):
    return view_class(authorize=YES, read_day=reader(store(**over)), now=now, class_id=class_id)


def no(now=NOW, **over):
    return decline(authorize=YES, read_day=reader(store(**over)), now=now)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        read = lambda first, last: calls.append(1) or store()
        for answer in (False, None, 1, 'yes'):
            deny = lambda: answer
            with self.assertRaises(PermissionError):
                class_suggestion(authorize=deny, read_day=read, now=NOW)
            with self.assertRaises(PermissionError):
                view_class(authorize=deny, read_day=read, now=NOW, class_id='f45')
            with self.assertRaises(PermissionError):
                decline(authorize=deny, read_day=read, now=NOW)
        self.assertEqual(calls, [])

    def test_owner_is_checked_before_what_was_asked_for(self):
        deny = lambda: False
        with self.assertRaises(PermissionError):
            class_suggestion(authorize=deny, read_day=reader(store()), now='half past five')
        with self.assertRaises(PermissionError):
            view_class(authorize=deny, read_day=reader(store()), now=NOW, class_id='no such class')

    def test_the_reader_is_asked_for_thirty_days_up_to_today(self):
        asked = []
        class_suggestion(authorize=YES, read_day=lambda first, last: asked.append((first, last)) or store(), now=NOW)
        self.assertEqual(asked, [('2026-11-24', TODAY)])
        self.assertEqual(WINDOW_DAYS, 30)


class PersonalOnly(TestCase):
    def test_a_day_that_is_not_marked_personal_is_refused_everywhere(self):
        for side in ('work', 'all', 'both', None):
            data = store(side=side)
            for call in (lambda: ask(data), lambda: view_class(authorize=YES, read_day=reader(data), now=NOW,
                                                               class_id='f45'),
                         lambda: decline(authorize=YES, read_day=reader(data), now=NOW)):
                with self.assertRaises(ValueError):
                    call()

    def test_a_day_with_no_mark_is_refused(self):
        data = store()
        del data['side']
        with self.assertRaises(ValueError):
            ask(data)

    def test_any_record_marked_for_work_is_refused(self):
        for over in (dict(classes=[cls(side='work')]), dict(events=[event('e1', '09:00', '10:00', side='work')]),
                     dict(workouts=[workout('w1', '2026-12-20', side='work')]),
                     dict(recovery=reading(side='work'))):
            with self.subTest(over=sorted(over)):
                with self.assertRaises(ValueError):
                    ask(**over)
                with self.assertRaises(ValueError):
                    view(**over)
                with self.assertRaises(ValueError):
                    no(**over)

    def test_a_work_record_is_refused_even_when_it_would_never_be_used(self):
        # A class in another city, an event on another day, a workout outside the week, an old reading.
        for over in (dict(classes=[cls(), cls(id='x', city='Boston', side='work')]),
                     dict(events=[event('e1', '09:00', '10:00', day='2026-12-28', side='work')]),
                     dict(workouts=[workout('w1', '2026-11-25', side='work')]),
                     dict(recovery=reading(day='2026-12-23', side='work'))):
            with self.assertRaises(ValueError):
                ask(**over)

    def test_the_answer_is_caesars_and_names_no_work_side(self):
        got = ask()
        self.assertEqual((got['side'], got['agent']), ('personal', 'caesar'))
        self.assertNotIn('punch', repr(got).lower())

    def test_the_reply_is_not_changed(self):
        data = store(events=[event('e1', '09:00', '10:00')], workouts=[workout('w1', '2026-12-22', 'Cardio')],
                     recovery=reading())
        before = copy.deepcopy(data)
        class_suggestion(authorize=YES, read_day=lambda first, last: data, now=NOW)
        view_class(authorize=YES, read_day=lambda first, last: data, now=NOW, class_id='f45')
        decline(authorize=YES, read_day=lambda first, last: data, now=NOW)
        self.assertEqual(data, before)


class MayFit(TestCase):
    def test_the_prototypes_card(self):
        got = ask(recovery=reading('good'), workouts=[workout('w1', '2026-12-15', 'upper body'),
                                                       workout('w2', '2026-12-21', 'Lower body')])
        s = got['suggestion']
        self.assertEqual(s['what'], 'F45 upper body at 5:30 PM may fit your day')
        self.assertEqual(s['why'], 'Recovery is good (updated 7:10 AM). No upper body logged in 9 days. '
                                   '1 of 3 workouts logged this week. Based on the calendar Treehouse can see.')
        self.assertEqual(s['action'], dict(kind='open', label='View class', target='class:f45'))
        self.assertEqual(s['decline'], 'Not today')
        self.assertEqual(s['key'], 'class:f45:2026-12-24')
        self.assertIs(s['gentle'], False)
        self.assertIsNone(got['reason'])
        self.assertIsNone(got['line'])
        self.assertEqual(got['day'], TODAY)

    def test_the_reason_always_says_which_calendar(self):
        for over in (dict(), dict(target=None), dict(recovery=reading('mid'))):
            s = ask(**over)['suggestion']
            self.assertTrue(s['why'].endswith(CALENDAR))
            self.assertEqual(s['basis'][-1], dict(kind='calendar', text=CALENDAR))

    def test_with_nothing_else_known_the_reason_is_the_calendar_alone(self):
        s = ask(target=None)['suggestion']
        self.assertEqual(s['why'], CALENDAR)

    def test_every_part_of_the_reason_says_what_kind_of_fact_it_is(self):
        s = ask(recovery=reading(), workouts=[workout('w1', '2026-12-10', 'Upper body')])['suggestion']
        self.assertEqual([b['kind'] for b in s['basis']], ['measured', 'logged', 'logged', 'calendar'])
        self.assertEqual(s['why'], ' '.join(b['text'] for b in s['basis']))

    def test_it_carries_where_the_class_times_came_from_and_their_date(self):
        s = ask()['suggestion']
        self.assertEqual((s['source'], s['as_of']), ('Class times typed in by Taylor', '2026-12-22'))
        self.assertEqual(s['class']['minutes'], 45)
        self.assertEqual(s['class']['place'], 'Near home')

    def test_one_suggestion_at_most(self):
        got = ask(classes=[cls(), cls(id='b', start='15:00', end='15:45'), cls(**YOGA)])
        self.assertIsInstance(got['suggestion'], dict)
        self.assertEqual(got['suggestion']['class']['id'], 'b')   # the earliest when nothing else tells them apart

    def test_times_show_the_way_the_phone_shows_them(self):
        for start, end, shown in (('14:00', '14:45', '2:00 PM'), ('13:30', '14:00', '1:30 PM'),
                                  ('23:05', '23:50', '11:05 PM')):
            s = ask(classes=[cls(start=start, end=end)])['suggestion']
            self.assertIn(' at %s may fit' % shown, s['what'])
        s = ask(classes=[cls(start='06:00', end='06:45'), cls(id='n', start='12:00', end='12:45')],
                now=at('05:00'))['suggestion']
        self.assertIn('6:00 AM', s['what'])
        s = ask(classes=[cls(start='12:00', end='12:45')], now=at('05:00'))['suggestion']
        self.assertIn('12:00 PM', s['what'])
        s = ask(classes=[cls(start='00:40', end='01:10')], now=at('00:05'))['suggestion']
        self.assertIn('12:40 AM', s['what'])


class NeverBooks(TestCase):
    def test_the_only_action_opens_the_class(self):
        s = ask()['suggestion']
        self.assertEqual(s['action']['kind'], 'open')
        self.assertEqual(s['action']['label'], ACTION_LABEL)
        self.assertIs(s['books'], False)
        self.assertNotIn('needs_confirmation', s)   # nothing is proposed for saving

    def test_viewing_books_nothing_and_leaves_the_sign_up_to_him(self):
        got = view()
        self.assertIs(got['books'], False)
        self.assertIs(got['needs_taylor'], True)
        self.assertNotIn('needs_confirmation', got)
        self.assertNotIn('change', got)             # nothing to save

    def test_no_word_for_booking_is_offered_anywhere(self):
        text = repr([ask(), view(), no()]).lower()
        for word in ('confirm this class', 'sign up', 'signed up', 'reserve', 'book now'):
            self.assertNotIn(word, text)

    def test_a_link_is_passed_through_as_text_and_nothing_follows_it(self):
        got = view(classes=[cls(link='https://example.invalid/classes/f45')])
        self.assertEqual(got['class']['link'], 'https://example.invalid/classes/f45')
        self.assertIsNone(view()['class']['link'])

    def test_not_today_only_returns_the_change(self):
        self.assertEqual(no(), dict(change='add', declined_on=TODAY, side='personal', agent='caesar', line=DECLINED))


class Calendar(TestCase):
    def test_an_event_over_the_class_means_it_does_not_fit(self):
        got = ask(events=[event('e1', '17:00', '18:00')])
        self.assertIsNone(got['suggestion'])
        self.assertEqual(got['reason'], 'nothing_fits')

    def test_half_an_hour_is_kept_clear_before_and_after(self):
        self.assertEqual(LEAD, 30)
        # The class is 17:30 to 18:15.
        self.assertIsNone(ask(events=[event('e1', '16:00', '17:01')])['suggestion'])
        self.assertIsNotNone(ask(events=[event('e1', '16:00', '17:00')])['suggestion'])
        self.assertIsNone(ask(events=[event('e1', '18:44', '19:30')])['suggestion'])
        self.assertIsNotNone(ask(events=[event('e1', '18:45', '19:30')])['suggestion'])

    def test_the_prototypes_day_with_a_dentist_at_three(self):
        self.assertIsNotNone(ask(events=[event('dentist', '15:00', '16:00')])['suggestion'])

    def test_a_tentative_event_does_not_block(self):
        self.assertIsNotNone(ask(events=[event('e1', '17:00', '18:00', tentative=True)])['suggestion'])
        self.assertIsNone(ask(events=[event('e1', '17:00', '18:00', tentative=False)])['suggestion'])

    def test_a_firm_all_day_event_takes_the_day(self):
        got = ask(events=[dict(id='xmas', start=TODAY, all_day=True, tentative=False)])
        self.assertEqual((got['suggestion'], got['reason']), (None, 'day_taken'))
        got = ask(events=[dict(id='trip', start='2026-12-22', end='2026-12-26', all_day=True)])
        self.assertEqual(got['reason'], 'day_taken')

    def test_an_all_day_event_on_another_day_or_a_tentative_one_does_not(self):
        self.assertIsNotNone(ask(events=[dict(id='xmas', start='2026-12-25', all_day=True)])['suggestion'])
        self.assertIsNotNone(ask(events=[dict(id='maybe', start=TODAY, all_day=True, tentative=True)])['suggestion'])

    def test_the_next_fitting_class_is_offered_when_the_first_clashes(self):
        got = ask(classes=[cls(id='early', start='15:00', end='15:45'), cls()],
                  events=[event('dentist', '15:00', '16:00')])
        self.assertEqual(got['suggestion']['class']['id'], 'f45')

    def test_an_unread_calendar_means_no_suggestion_and_says_so(self):
        got = ask(events=None)
        self.assertEqual((got['suggestion'], got['reason']), (None, 'calendar_not_read'))

    def test_an_event_from_last_night_that_runs_into_today_counts(self):
        late = dict(id='e1', start='2026-12-23T22:00', end=at('17:10'), all_day=False, tentative=False)
        self.assertIsNone(ask(events=[late])['suggestion'])

    def test_view_class_says_what_the_calendar_shows_now(self):
        self.assertEqual((view()['clear'], view()['calendar_line']), (True, CLEAR))
        got = view(events=[event('e1', '17:00', '18:00')])
        self.assertEqual((got['clear'], got['calendar_line']), (False, NOT_CLEAR))
        got = view(events=None)
        self.assertEqual((got['clear'], got['calendar_line']), (None, NOT_READ))
        got = view(events=[dict(id='xmas', start=TODAY, all_day=True)])
        self.assertIs(got['clear'], False)

    def test_every_calendar_line_says_work_is_not_covered(self):
        for line in (CLEAR, NOT_CLEAR):
            self.assertIn('Work isn\u2019t connected', line)
        self.assertIn('check it yourself', NOT_READ)
        self.assertIn('Treehouse can see', CALENDAR)


class WhereHeIs(TestCase):
    def test_a_class_in_another_city_is_not_offered(self):
        got = ask(city='Seattle')
        self.assertEqual((got['suggestion'], got['reason']), (None, 'nothing_fits'))
        got = ask(city='Seattle', classes=[cls(), cls(id='sea', name='Yoga flow', city='Seattle')])
        self.assertEqual(got['suggestion']['class']['id'], 'sea')

    def test_the_city_is_matched_whatever_the_capitals_and_spaces(self):
        self.assertIsNotNone(ask(city='  newport   beach ')['suggestion'])

    def test_a_place_that_is_not_known_means_no_suggestion(self):
        for city in (None, '', '   '):
            got = ask(city=city)
            self.assertEqual((got['suggestion'], got['reason']), (None, 'place_not_known'))

    def test_a_class_with_no_city_is_never_assumed_to_be_near(self):
        self.assertIsNone(ask(classes=[cls(city=None)])['suggestion'])


class RestAndGoal(TestCase):
    def test_nothing_on_a_rest_day(self):
        got = ask(rest_days=['2026-12-20', TODAY])
        self.assertEqual((got['suggestion'], got['reason']), (None, 'rest_day'))
        self.assertIsNone(ask(rest_days=[TODAY], classes=[cls(**YOGA)])['suggestion'])   # not even a gentle one

    def test_another_days_rest_does_not_count(self):
        self.assertIsNotNone(ask(rest_days=['2026-12-23', '2026-12-25'])['suggestion'])

    def test_nothing_once_the_weekly_goal_is_met(self):
        three = [workout('w1', '2026-12-21'), workout('w2', '2026-12-22'), workout('w3', '2026-12-23')]
        got = ask(workouts=three)
        self.assertEqual((got['suggestion'], got['reason']), (None, 'goal_met'))
        self.assertEqual(got['week'], dict(count=3, target=3, week_start='2026-12-21'))
        self.assertIsNotNone(ask(workouts=three, target=4)['suggestion'])

    def test_last_weeks_workouts_do_not_count_toward_this_week(self):
        old = [workout('w1', '2026-12-18'), workout('w2', '2026-12-19'), workout('w3', '2026-12-20')]
        got = ask(workouts=old)
        self.assertIsNotNone(got['suggestion'])
        self.assertEqual(got['week']['count'], 0)
        self.assertIn('0 of 3 workouts logged this week.', got['suggestion']['why'])

    def test_the_week_is_the_same_week_as_the_habits_page(self):
        import daily_habits
        for day in ('2026-12-21', '2026-12-24', '2026-12-27', '2026-12-28'):
            self.assertEqual(ask(now=day + 'T06:00', classes=[], workouts=[])['week']['week_start'],
                             daily_habits.week_start(day))

    def test_no_goal_is_invented(self):
        many = [workout('w%d' % n, '2026-12-2%d' % n) for n in (1, 2, 3)]
        got = ask(workouts=many, target=None)
        self.assertIsNotNone(got['suggestion'])
        self.assertIsNone(got['week']['target'])
        self.assertNotIn('workouts logged this week', got['suggestion']['why'])

    def test_a_workout_already_logged_today_means_no_class(self):
        got = ask(workouts=[workout('w1', TODAY)])
        self.assertEqual((got['suggestion'], got['reason']), (None, 'worked_out_today'))

    def test_unread_workouts_mean_no_suggestion_not_a_count_of_zero(self):
        got = ask(workouts=None)
        self.assertEqual((got['suggestion'], got['reason']), (None, 'workouts_not_read'))
        self.assertIsNone(got['week']['count'])
        self.assertEqual(ask(workouts=None, target=None)['reason'], 'workouts_not_read')

    def test_a_goal_that_is_not_a_whole_number_is_refused(self):
        for target in (0, -1, 2.5, '3', True):
            with self.assertRaises(ValueError):
                ask(target=target)


class Recovery(TestCase):
    def test_a_low_day_keeps_a_hard_class_back(self):
        got = ask(recovery=reading('low'))
        self.assertEqual((got['suggestion'], got['reason']), (None, 'recovery_low'))
        self.assertEqual(got['line'], EASY)
        self.assertEqual(got['recovery'], dict(level='low', updated_at=at('07:10')))

    def test_a_low_day_lets_a_gentle_class_through_and_says_why(self):
        got = ask(recovery=reading('low'), classes=[cls(), cls(**YOGA)])
        s = got['suggestion']
        self.assertEqual(s['what'], 'Gentle yoga at 6:00 PM may fit your day')
        self.assertTrue(s['why'].startswith('Recovery is low, so a gentle class suits today better than a hard one '
                                            '(updated 7:10 AM).'))
        self.assertIs(s['gentle'], True)
        self.assertEqual(s['action']['label'], 'View class')   # never "See yoga times" with a booking behind it
        self.assertIsNone(got['line'])

    def test_a_class_whose_effort_is_not_known_counts_as_hard(self):
        got = ask(recovery=reading('low'), classes=[cls(effort=None)])
        self.assertEqual(got['reason'], 'recovery_low')
        self.assertEqual(ask(classes=[cls(effort=None)])['suggestion']['class']['effort'], 'hard')

    def test_fair_and_good_do_not_hold_a_hard_class_back(self):
        for level, said in (('mid', 'fair'), ('good', 'good')):
            s = ask(recovery=reading(level))['suggestion']
            self.assertIn('Recovery is %s (updated 7:10 AM).' % said, s['why'])

    def test_every_reading_used_shows_its_update_time(self):
        for level in LEVELS:
            got = ask(recovery=reading(level, updated='11:45'), classes=[cls(**YOGA)])
            self.assertIn('(updated 11:45 AM)', got['suggestion']['why'])

    def test_a_reading_from_another_day_is_not_used(self):
        got = ask(recovery=reading('low', day='2026-12-23'))
        self.assertIsNotNone(got['suggestion'])                 # yesterday's low does not decide today
        self.assertIsNone(got['recovery'])
        self.assertNotIn('Recovery', got['suggestion']['why'])

    def test_no_reading_never_blocks_and_is_never_mentioned(self):
        s = ask(recovery=None)['suggestion']
        self.assertNotIn('Recovery', s['why'])
        self.assertNotIn('measured', [b['kind'] for b in s['basis']])

    def test_recovery_alone_never_makes_a_suggestion(self):
        # A good reading with no class, no calendar or a met goal still suggests nothing.
        self.assertIsNone(ask(recovery=reading('good'), classes=[])['suggestion'])
        self.assertIsNone(ask(recovery=reading('good'), events=None)['suggestion'])
        self.assertIsNone(ask(recovery=reading('good'), rest_days=[TODAY])['suggestion'])

    def test_the_words_are_not_a_bands(self):
        self.assertEqual(LEVELS, ('low', 'mid', 'good'))
        import class_suggestion as m
        source = Path(m.__file__).read_text(encoding='utf-8').lower()
        for word in ('whoop', 'oura', 'garmin', 'fitbit'):
            self.assertNotIn(word, source)

    def test_the_levels_are_the_health_pages_recovery_bands(self):
        import health_day
        bands = {health_day._band('recovery', value, None)[1] for value in range(0, 101)}
        self.assertEqual(bands, set(LEVELS))
        for value in (10, 50, 90):
            band = health_day._band('recovery', value, None)[1]
            self.assertIsNotNone(ask(recovery=reading(band), classes=[cls(**YOGA)])['suggestion'])

    def test_an_unknown_level_or_a_reading_from_the_future_is_refused(self):
        for bad in (reading('red'), reading('fair'), reading(None), reading(day='2026-12-25'), dict(level='good'),
                    dict(level='good', updated_at=TODAY)):
            with self.assertRaises((ValueError, KeyError)):
                ask(recovery=bad)


class FocusGap(TestCase):
    def test_the_focus_he_has_gone_longest_without_comes_first(self):
        classes = [cls(id='legs', name='F45 lower body', start='15:00', end='15:45', focus='Lower body'), cls()]
        logged = [workout('w1', '2026-12-21', 'Lower body'), workout('w2', '2026-12-15', 'Upper body')]
        got = ask(classes=classes, workouts=logged)
        self.assertEqual(got['suggestion']['class']['id'], 'f45')
        self.assertIn('No upper body logged in 9 days.', got['suggestion']['why'])

    def test_the_latest_matching_workout_is_the_one_counted(self):
        logged = [workout('w1', '2026-12-01', 'Upper body'), workout('w2', '2026-12-16', 'UPPER  body')]
        self.assertIn('logged in 8 days.', ask(workouts=logged)['suggestion']['why'])

    def test_a_gap_under_a_week_is_not_mentioned_and_does_not_reorder(self):
        self.assertEqual(GAP_DAYS, 7)
        classes = [cls(id='legs', name='F45 lower body', start='15:00', end='15:45', focus='Lower body'), cls()]
        got = ask(classes=classes, workouts=[workout('w1', '2026-12-18', 'Upper body')])   # 6 days
        self.assertEqual(got['suggestion']['class']['id'], 'legs')
        self.assertNotIn('logged in', got['suggestion']['why'])
        got = ask(classes=classes, workouts=[workout('w1', '2026-12-17', 'Upper body')])   # 7 days
        self.assertEqual(got['suggestion']['class']['id'], 'f45')

    def test_a_focus_never_logged_is_not_called_a_gap(self):
        # No record in thirty days does not mean he never did it.
        s = ask(workouts=[workout('w1', '2026-12-15', 'Cardio')])['suggestion']
        self.assertNotIn('logged in', s['why'])
        s = ask(workouts=[workout('w1', '2026-12-15')])['suggestion']
        self.assertNotIn('logged in', s['why'])

    def test_a_class_with_no_focus_has_no_gap(self):
        s = ask(classes=[cls(focus=None)], workouts=[workout('w1', '2026-12-01', 'Upper body')])['suggestion']
        self.assertNotIn('logged in', s['why'])


class NotToday(TestCase):
    def test_after_not_today_nothing_is_suggested_for_the_day(self):
        got = ask(declined_on=TODAY)
        self.assertEqual((got['suggestion'], got['reason']), (None, 'declined_today'))

    def test_saving_the_change_is_what_stops_it(self):
        change = no()
        self.assertIsNone(ask(declined_on=change['declined_on'])['suggestion'])

    def test_yesterdays_no_does_not_carry_over(self):
        self.assertIsNotNone(ask(declined_on='2026-12-23')['suggestion'])

    def test_a_second_tap_changes_nothing(self):
        self.assertIsNone(no(declined_on=TODAY))

    def test_a_no_dated_in_the_future_is_refused(self):
        with self.assertRaises(ValueError):
            ask(declined_on='2026-12-25')

    def test_he_can_still_open_a_class_himself_after_saying_no(self):
        self.assertEqual(view(declined_on=TODAY)['class']['id'], 'f45')


class ClassTimes(TestCase):
    def test_a_class_that_starts_too_soon_or_has_started_is_not_offered(self):
        self.assertEqual(SOON, 30)
        self.assertIsNotNone(ask(now=at('17:00'))['suggestion'])
        self.assertEqual(ask(now=at('17:01'))['reason'], 'nothing_fits')
        self.assertEqual(ask(now=at('19:00'))['reason'], 'nothing_fits')

    def test_only_todays_classes(self):
        got = ask(classes=[cls(day='2026-12-25'), cls(id='y', day='2026-12-23')])
        self.assertEqual((got['suggestion'], got['reason']), (None, 'nothing_fits'))
        self.assertEqual(got['left_out'], dict(no_source=0, stale=0, other_day=2))

    def test_a_class_with_no_source_or_no_date_is_left_out_and_counted(self):
        got = ask(classes=[cls(source=''), cls(id='b', source=None), cls(id='c', as_of=None)])
        self.assertIsNone(got['suggestion'])
        self.assertEqual(got['left_out']['no_source'], 3)

    def test_class_times_read_more_than_a_week_ago_are_not_trusted(self):
        self.assertEqual(STALE_AFTER_DAYS, 7)
        self.assertIsNotNone(ask(classes=[cls(as_of='2026-12-17')])['suggestion'])
        got = ask(classes=[cls(as_of='2026-12-16')])
        self.assertEqual((got['suggestion'], got['left_out']['stale']), (None, 1))

    def test_unread_class_times_are_said_to_be_unread(self):
        got = ask(classes=None)
        self.assertEqual((got['suggestion'], got['reason'], got['left_out']), (None, 'classes_not_read', None))

    def test_no_classes_at_all_is_nothing_fits(self):
        self.assertEqual(ask(classes=[])['reason'], 'nothing_fits')

    def test_bad_classes_are_refused(self):
        for bad in (cls(start='18:15', end='17:30'), cls(start='17:30', end='17:30'), cls(effort='brutal'),
                    cls(name=''), cls(name=None), cls(as_of='2026-12-25'), cls(as_of='Dec 22')):
            with self.assertRaises(ValueError):
                ask(classes=[bad])
        with self.assertRaises(ValueError):
            ask(classes=[cls(), cls()])          # the same id twice

    def test_view_class_refuses_a_class_that_is_not_one_of_todays(self):
        for over in (dict(), dict(classes=None), dict(classes=[cls(day='2026-12-25')])):
            with self.assertRaises(ValueError):
                view('nope' if not over else 'f45', **over)

    def test_view_class_says_when_it_has_started(self):
        self.assertIs(view()['started'], False)
        self.assertIs(view(now=at('17:30'))['started'], True)

    def test_efforts(self):
        self.assertEqual(EFFORTS, ('hard', 'gentle'))


class DatesAndTimes(TestCase):
    def test_now_must_be_written_the_one_way(self):
        for bad in (TODAY, '2026-12-24 13:00', '2026-12-24T13:00:00', '2026-12-24T13:00+00:00', '2026-W52-4T13:00',
                    None, 1300):
            with self.assertRaises((ValueError, TypeError)):
                ask(now=bad)

    def test_oddly_written_times_and_dates_in_records_are_refused(self):
        for over in (dict(classes=[dict(cls(), start='2026-12-24 17:30')]),
                     dict(events=[dict(event('e1', '09:00', '10:00'), end='2026-12-24T10:00:00')]),
                     dict(events=[event('e1', '10:00', '09:00')]),
                     dict(events=[dict(id='a', start='2026-12-26', end='2026-12-24', all_day=True)]),
                     dict(events=[event('e1', '09:00', '10:00'), event('e1', '11:00', '12:00')]),
                     dict(workouts=[workout('w1', '2026-02-30')]),
                     dict(workouts=[workout('w1', '2026-12-25')]),
                     dict(workouts=[workout('w1', '2026-12-20'), workout('w1', '2026-12-21')]),
                     dict(rest_days=['24 Dec']),
                     dict(recovery=reading(updated='7:10'))):
            with self.subTest(over=sorted(over)):
                with self.assertRaises(ValueError):
                    ask(**over)

    def test_a_reply_that_is_not_a_dictionary_is_refused(self):
        with self.assertRaises(ValueError):
            class_suggestion(authorize=YES, read_day=lambda first, last: [], now=NOW)


class Reasons(TestCase):
    def test_every_reason_is_one_of_the_listed_ones_and_each_can_happen(self):
        cases = dict(
            declined_today=dict(declined_on=TODAY), rest_day=dict(rest_days=[TODAY]),
            workouts_not_read=dict(workouts=None), worked_out_today=dict(workouts=[workout('w', TODAY)]),
            goal_met=dict(workouts=[workout('a', '2026-12-22')], target=1), classes_not_read=dict(classes=None),
            calendar_not_read=dict(events=None), place_not_known=dict(city=None),
            day_taken=dict(events=[dict(id='x', start=TODAY, all_day=True)]),
            recovery_low=dict(recovery=reading('low')), nothing_fits=dict(classes=[]))
        self.assertEqual(sorted(cases), sorted(REASONS))
        for reason, over in cases.items():
            got = ask(**over)
            self.assertEqual((got['reason'], got['suggestion']), (reason, None), reason)

    def test_his_own_no_and_his_rest_day_come_before_anything_measured(self):
        self.assertEqual(ask(declined_on=TODAY, recovery=reading('low'))['reason'], 'declined_today')
        self.assertEqual(ask(rest_days=[TODAY], recovery=reading('low'))['reason'], 'rest_day')
        self.assertIsNone(ask(rest_days=[TODAY], recovery=reading('low'))['line'])


class FitsTheSuggestionFormat(TestCase):
    """The card is one of Caesar's suggestions, so it must pass the one format and count toward three a day."""

    def test_nothing_is_missing(self):
        import suggestions
        for over in (dict(), dict(target=None), dict(recovery=reading('low'), classes=[cls(**YOGA)])):
            s = ask(**over)['suggestion']
            self.assertEqual(suggestions.missing(s), [])
            self.assertIn(s['action']['kind'], suggestions.ACTION_KINDS)

    def test_saved_as_a_suggestion_it_is_shown_with_review_later_and_skip(self):
        import suggestions
        s = ask()['suggestion']
        saved = dict(id=s['key'], side='personal', what=s['what'], why=s['why'], source=s['source'],
                     as_of=s['as_of'], kind=s['kind'], action=s['action'], made_on=TODAY, state='new',
                     shown_on=None, expires_on=TODAY)
        got = suggestions.todays_suggestions(authorize=YES, read_suggestions=lambda side: [saved],
                                             side='personal', today=TODAY)
        self.assertEqual([r['what'] for r in got['show']], ['F45 upper body at 5:30 PM may fit your day'])
        self.assertEqual(got['show'][0]['action']['label'], 'View class')
        self.assertEqual(got['agent'], 'caesar')

    def test_the_gap_before_a_class_is_the_calendars_gap_before_a_personal_event(self):
        import calendar_week
        self.assertEqual(LEAD, calendar_week.PERSONAL_LEAD)
        self.assertEqual(STALE_AFTER_DAYS, calendar_week.STALE_AFTER_DAYS)

    def test_labels(self):
        self.assertEqual((ACTION_LABEL, DECLINE_LABEL), ('View class', 'Not today'))
