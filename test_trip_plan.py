from unittest import TestCase
from trip_plan import (start_plan, debrief_due, lessons_from_debrief, pick_lessons, find_existing,
                       mentions_trip, STEPS, MAX_LESSONS)

YES = lambda: True
TODAY = '2026-01-05'


def idea(**more):
    d = dict(id='r1', side='work', place='Seattle', noted_on=TODAY, start=None, end=None, week_of='2026-02-08')
    d.update(more)
    return d


def trip(id='t1', place='Seattle', status='planned', start='2026-02-09', end='2026-02-11', side='work', **more):
    return dict(id=id, side=side, place=place, status=status, start=start, end=end, **more)


def lesson(id, step='flights', saved_on='2025-12-01', text='Take the earlier flight', side='work', **more):
    d = dict(id=id, side=side, trip_id='t0', place='San Francisco', step=step, kind='change', text=text,
             saved_on=saved_on, confirmed=True, place_only=False)
    d.update(more)
    return d


def plan(trips=(), lessons=(), side='work', idea_side='work', **more):
    return start_plan(authorize=YES, read_trips=lambda s: list(trips), read_lessons=lambda s: list(lessons),
                      side=side, idea=idea(side=idea_side, **more), today=TODAY)


class Owner(TestCase):
    def test_nothing_read_without_owner(self):
        calls = []
        read = lambda s: calls.append(s) or []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError):
                start_plan(authorize=no, read_trips=read, read_lessons=read, side='work', idea=idea(), today=TODAY)
            with self.assertRaises(PermissionError):
                debrief_due(authorize=no, read_trips=read, side='work', today=TODAY)
            with self.assertRaises(PermissionError):
                lessons_from_debrief(authorize=no, side='work', trip=trip(), answers={}, confirmed=True, today=TODAY)
        self.assertEqual(calls, [])


class Sides(TestCase):
    def test_readers_asked_for_one_side_only(self):
        calls = []
        start_plan(authorize=YES, read_trips=lambda s: calls.append(('trips', s)) or [],
                   read_lessons=lambda s: calls.append(('lessons', s)) or [],
                   side='personal', idea=idea(side='personal'), today=TODAY)
        self.assertEqual(calls, [('trips', 'personal'), ('lessons', 'personal')])

    def test_other_side_records_refused(self):
        with self.assertRaises(ValueError): plan(side='personal')  # a work idea on the personal side
        with self.assertRaises(ValueError): plan(trips=[trip(side='personal')])
        with self.assertRaises(ValueError): plan(trips=[trip(place='Boston', side='personal')])
        with self.assertRaises(ValueError): plan(lessons=[lesson('l1', side='personal')])
        with self.assertRaises(ValueError): plan(side='both')
        with self.assertRaises(ValueError):
            debrief_due(authorize=YES, read_trips=lambda s: [trip(side='personal')], side='work', today=TODAY)
        with self.assertRaises(ValueError):
            lessons_from_debrief(authorize=YES, side='work', trip=trip(side='personal'), answers={}, confirmed=True, today=TODAY)

    def test_personal_trip_has_no_meetings_step(self):
        r = plan(side='personal', idea_side='personal')
        self.assertEqual([s['key'] for s in r['plan']['steps']], ['flights', 'hotel'])


class Reminder(TestCase):
    def test_trip_words(self):
        for text in ('Plan a Seattle trip in February', 'Fly to Boston for the offsite', 'visit the Denver office',
                     'Book flights home', 'TRAVEL to Austin?'):
            self.assertTrue(mentions_trip(text), text)
        for text in ('Follow up with Sam', 'Send the butterfly photos', 'Revisit the forecast', 'Strip the old paint', '', None, 7):
            self.assertFalse(mentions_trip(text), text)


class Existing(TestCase):
    def test_same_place_overlapping_dates_opens_the_trip(self):
        self.assertEqual(plan(trips=[trip()]), dict(action='open', trip='t1'))
        self.assertEqual(plan(trips=[trip()], start='2026-02-11', end='2026-02-13', week_of=None),
                         dict(action='open', trip='t1'))

    def test_lessons_not_read_when_trip_exists(self):
        calls = []
        start_plan(authorize=YES, read_trips=lambda s: [trip()], read_lessons=lambda s: calls.append(s) or [],
                   side='work', idea=idea(), today=TODAY)
        self.assertEqual(calls, [])

    def test_place_match_ignores_case_and_spacing(self):
        self.assertEqual(plan(trips=[trip(place='  san   FRANCISCO ')], place='San Francisco')['action'], 'open')

    def test_other_place_or_other_dates_is_a_new_plan(self):
        self.assertEqual(plan(trips=[trip(place='Boston')])['action'], 'propose')
        self.assertEqual(plan(trips=[trip(start='2026-03-02', end='2026-03-04')])['action'], 'propose')
        self.assertEqual(plan(trips=[trip(start='2026-02-15', end='2026-02-16')])['action'], 'propose')  # the day after the week

    def test_edges_of_the_week_count(self):
        self.assertEqual(plan(trips=[trip(start='2026-02-14', end='2026-02-16')])['action'], 'open')
        self.assertEqual(plan(trips=[trip(start='2026-02-05', end='2026-02-08')])['action'], 'open')

    def test_no_dates_on_either_side_matches_on_place(self):
        self.assertEqual(plan(trips=[trip(start='2026-06-01', end='2026-06-03')], week_of=None)['action'], 'open')
        undated = trip('t2', status='idea', start=None, end=None, week_of=None)
        self.assertEqual(plan(trips=[undated])['trip'], 't2')

    def test_over_cancelled_and_past_trips_ignored(self):
        old = [trip('t1', status='over'), trip('t2', status='cancelled'),
               trip('t3', start='2025-12-01', end='2025-12-03')]
        self.assertEqual(plan(trips=old, week_of=None)['action'], 'propose')

    def test_dated_and_soonest_trip_preferred(self):
        trips = [trip('t3', status='idea', start=None, end=None), trip('t2', start='2026-05-01', end='2026-05-02'),
                 trip('t1', start='2026-03-01', end='2026-03-02')]
        self.assertEqual(plan(trips=trips, week_of=None)['trip'], 't1')

    def test_bad_trips(self):
        with self.assertRaises(ValueError): plan(trips=[trip(status='maybe')])
        with self.assertRaises(ValueError): plan(trips=[trip(), trip()])
        with self.assertRaises(ValueError): plan(trips=[trip(place='')])
        with self.assertRaises(ValueError): plan(trips=[trip(start='2026-02-11', end='2026-02-09')])
        self.assertIsNone(find_existing([], side='work', place='Seattle', window=None, today=TODAY))


class Proposal(TestCase):
    def test_usual_checklist_and_tentative_dates(self):
        r = plan()
        self.assertEqual((r['action'], r['needs_confirmation']), ('propose', True))
        p = r['plan']
        self.assertEqual([(s['key'], s['label'], s['state']) for s in p['steps']],
                         [('flights', 'Flights', 'to_do'), ('hotel', 'Hotel', 'to_do'), ('meetings', 'Meetings set up', 'to_do')])
        self.assertEqual(STEPS['work'], ('flights', 'hotel', 'meetings'))
        self.assertEqual(p['dates'], dict(start=None, end=None, week_of='2026-02-08', tentative=True))
        self.assertEqual((p['side'], p['place'], p['from_reminder'], p['noted_on'], p['lessons_used']),
                         ('work', 'Seattle', 'r1', TODAY, []))

    def test_exact_dates_kept_and_still_tentative(self):
        p = plan(start='2026-02-09', end='2026-02-11')['plan']
        self.assertEqual(p['dates'], dict(start='2026-02-09', end='2026-02-11', week_of=None, tentative=True))
        self.assertEqual(plan(start='2026-02-09')['plan']['dates']['end'], '2026-02-09')

    def test_bad_ideas(self):
        for bad in (dict(place=' '), dict(place=None), dict(noted_on='today'), dict(week_of='Feb 8'),
                    dict(start='2026-02-11', end='2026-02-09'), dict(end='2026-02-09'),
                    dict(start='2025-12-01', end='2025-12-02'), dict(week_of='2025-12-20')):
            with self.assertRaises(ValueError, msg=bad): plan(**bad)

    def test_nothing_is_booked_or_marked_done(self):
        r = plan(lessons=[lesson('l1')])
        self.assertTrue(all(s['state'] == 'to_do' for s in r['plan']['steps']))
        self.assertNotIn('trip', r)


class Lessons(TestCase):
    def test_plan_says_which_lesson_it_used(self):
        p = plan(lessons=[lesson('l1'), lesson('l2', step='hotel', text='Stay near the office', kind='keep')])['plan']
        self.assertEqual({s['key']: s['lessons'] for s in p['steps']}, dict(flights=['l1'], hotel=['l2'], meetings=[]))
        self.assertEqual(p['lessons_used'][0], dict(id='l1', text='Take the earlier flight', kind='change', step='flights',
                                                    from_trip='t0', from_place='San Francisco', saved_on='2025-12-01'))

    def test_unconfirmed_and_blank_lessons_not_used(self):
        p = plan(lessons=[lesson('l1', confirmed=False), lesson('l2', confirmed='yes'), lesson('l3', text='  ')])['plan']
        self.assertEqual(p['lessons_used'], [])

    def test_newest_lesson_for_a_step_wins(self):
        got = pick_lessons([lesson('l1', saved_on='2025-06-01'), lesson('l2', saved_on='2025-12-01'),
                            lesson('l3', saved_on='2025-09-01')], side='work', place='Seattle')
        self.assertEqual([l['id'] for l in got], ['l2'])

    def test_general_lessons_all_kept_up_to_the_limit(self):
        many = [lesson('l%d' % i, step=None, saved_on='2025-1%d-01' % (i % 3)) for i in range(5)]
        got = pick_lessons(many, side='work', place='Seattle')
        self.assertEqual(len(got), MAX_LESSONS)
        self.assertEqual([l['id'] for l in got], ['l2', 'l1', 'l4'])
        self.assertEqual(plan(lessons=many)['plan']['steps'][0]['lessons'], [])

    def test_place_only_lesson_needs_the_same_place(self):
        here = lesson('l1', place_only=True, place='seattle')
        there = lesson('l2', step='hotel', place_only=True)
        self.assertEqual([l['id'] for l in pick_lessons([here, there], side='work', place='Seattle')], ['l1'])

    def test_meeting_lesson_skipped_on_a_personal_trip(self):
        got = pick_lessons([lesson('l1', step='meetings', side='personal')], side='personal', place='Madison')
        self.assertEqual(got, [])

    def test_bad_lessons(self):
        for bad in (dict(kind='rule'), dict(step='packing'), dict(saved_on='Dec 1')):
            with self.assertRaises(ValueError, msg=bad): plan(lessons=[lesson('l1', **bad)])
        with self.assertRaises(ValueError): plan(lessons=[lesson('l1'), lesson('l1')])


class Debrief(TestCase):
    def due(self, trips, today=TODAY):
        return debrief_due(authorize=YES, read_trips=lambda s: list(trips), side='work', today=today)

    def test_asked_on_the_last_day_only(self):
        t = trip(end='2026-01-05', start='2026-01-03')
        self.assertEqual(self.due([t]), 't1')
        self.assertIsNone(self.due([t], today='2026-01-04'))
        self.assertIsNone(self.due([t], today='2026-01-06'))

    def test_one_prompt_per_trip(self):
        for state in ('asked', 'dismissed', 'saved'):
            self.assertIsNone(self.due([trip(end=TODAY, start='2026-01-03', debrief=state)]))

    def test_ideas_cancelled_and_undated_trips_not_asked(self):
        self.assertIsNone(self.due([trip('t1', status='idea', end=TODAY), trip('t2', status='cancelled', end=TODAY),
                                    trip('t3', start=None, end=None)]))

    def test_one_at_a_time(self):
        self.assertEqual(self.due([trip('t2', end=TODAY), trip('t1', end=TODAY)]), 't1')

    def test_bad_input(self):
        with self.assertRaises(ValueError): self.due([trip(status='maybe')])
        with self.assertRaises(ValueError): self.due([trip(end='Jan 5')])
        with self.assertRaises(ValueError): self.due([], today='Jan 5')


class SavingLessons(TestCase):
    ANSWERS = dict(worked=[dict(text=' Staying near the office ', step='hotel')],
                   change=[dict(text='Take the earlier flight', step='flights'), dict(text='  '),
                           dict(text='Skip the Marriott here', step='hotel', place_only=True)])

    def make(self, confirmed, answers=None, **kw):
        return lessons_from_debrief(authorize=YES, side='work', trip=trip(place='San  Francisco'),
                                    answers=self.ANSWERS if answers is None else answers, confirmed=confirmed, today=TODAY, **kw)

    def test_nothing_to_save_until_he_confirms(self):
        for answer in (False, None, 'yes', 1):
            self.assertEqual(self.make(answer), dict(save=[], needs_confirmation=True))

    def test_confirmed_answers_become_lessons(self):
        r = self.make(True)
        self.assertFalse(r['needs_confirmation'])
        self.assertEqual([(l['id'], l['kind'], l['step'], l['text'], l['place_only']) for l in r['save']],
                         [('t1:keep:1', 'keep', 'hotel', 'Staying near the office', False),
                          ('t1:change:2', 'change', 'flights', 'Take the earlier flight', False),
                          ('t1:change:3', 'change', 'hotel', 'Skip the Marriott here', True)])
        self.assertTrue(all((l['side'], l['trip_id'], l['place'], l['saved_on'], l['confirmed']) ==
                            ('work', 't1', 'San Francisco', TODAY, True) for l in r['save']))

    def test_saved_lessons_shape_the_next_plan(self):
        saved = self.make(True)['save']
        p = plan(lessons=saved)['plan']  # the next trip is to Seattle
        self.assertEqual({s['key']: s['lessons'] for s in p['steps']},
                         dict(flights=['t1:change:2'], hotel=['t1:keep:1'], meetings=[]))
        back = plan(lessons=saved, place='San Francisco')['plan']
        self.assertEqual(len(back['lessons_used']), 2)

    def test_empty_answers(self):
        self.assertEqual(self.make(False, answers={}), dict(save=[], needs_confirmation=False))
        self.assertEqual(self.make(True, answers=dict(worked=[dict(text='')])), dict(save=[], needs_confirmation=False))

    def test_unknown_step_refused(self):
        with self.assertRaises(ValueError): self.make(True, answers=dict(change=[dict(text='x', step='packing')]))
