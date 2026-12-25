"""Design review, Dec 24. The prototype's own made-up examples are put through the
modules, and the decisions in BUILD_QUEUE.md are checked against the constants.
Gaps this turned up are listed in REVIEW.md. Made-up names and numbers throughout."""
from unittest import TestCase

import attachments
import calendar_week
import colleagues
import deal_stage
import investment_plan
import meeting_prep
import projects
import prospects_auto
import trip_plan
import work_rhythm
from tools import headline_check
from test_projects import PROJECTS, CHATS

YES = lambda: True


class DecisionsToHonor(TestCase):
    def test_prospects_are_pre_seed_through_series_d_on_the_west_coast(self):
        self.assertEqual(prospects_auto.AUTO_STAGES, ('pre_seed', 'seed', 'series_a', 'series_b', 'series_c', 'series_d'))
        self.assertEqual(prospects_auto.WEST_COAST, ('CA', 'OR', 'WA', 'NM', 'AZ'))  # his five states (Taylor, Dec 25)

    def test_the_prototypes_fundings_sort_the_way_the_prototype_shows(self):
        rows = [('Series A', 'CA', 'round', (True, 'fits')),                   # El Segundo robotics company
                ('seed', 'CA', 'round', (True, 'fits')),                       # Long Beach seed round
                ('Series B', 'MA', 'round', (False, 'outside_west_coast')),    # Boston, in "All fundings" only
                ('', 'NY', 'fund', (False, 'not_a_round')),                    # a new fund, not a company round
                ('Series E', 'CA', 'round', (False, 'stage_too_late'))]        # San Francisco, too late a stage
        for stage, state, kind, want in rows:
            self.assertEqual(prospects_auto.fit(dict(stage=stage, state=state, kind=kind)), want, (stage, state))

    def test_usual_trip_checklist(self):
        self.assertEqual(trip_plan.STEPS['work'], ('flights', 'hotel', 'meetings'))
        self.assertEqual([trip_plan.LABELS[k] for k in trip_plan.STEPS['work']], ['Flights', 'Hotel', 'Meetings set up'])

    def test_headline_check_is_three_outlets_twice_a_day(self):
        self.assertEqual([name for name, _ in headline_check.OUTLETS.values()],
                         ['Wall Street Journal', 'New York Times', 'The Economist'])
        self.assertEqual(headline_check.SLOTS, ('07:00', '13:00'))  # the prototype's Routines row: "7 AM and 1 PM"


class PrototypeWording(TestCase):
    def test_deal_stages_and_whose_move(self):
        self.assertEqual([deal_stage.LABELS[s] for s in deal_stage.STAGES],
                         ['Intro call', 'Diligence list sent', 'Data room review', 'Investor call', 'Term sheet out',
                          'Underwriting and loan docs', 'Closed'])
        self.assertEqual([deal_stage.DEFAULT_MOVE[s] for s in deal_stage.STAGES],
                         ['you', 'them', 'you', 'you', 'them', 'you', 'done'])

    def test_the_six_planning_questions(self):
        self.assertEqual([q['text'] for q in investment_plan.QUESTIONS],
                         ['What is this money for, first?', 'When might you need a good part of it?',
                          'If it fell 25% in a year, what would you do?', 'How many months of cash do you want set aside?',
                          'What do you never want to own, or never sell?', 'How often do you want ideas?'])

    def test_work_rhythm_rows(self):
        day = '2026-12-24'
        activity = dict(briefing=dict(published=True, read=False), reach_outs=[],
                        meetings=[dict(id='m1', on=day, held=True, recapped=False)],
                        moves=[dict(id='d1', whose='you', cleared=False)])
        got = work_rhythm.work_rhythm(authorize=YES, read_activity=lambda d: activity, day=day)
        self.assertEqual([r['label'] for r in got['rows']],
                         ['Read the Morning Briefing', 'Reach out to someone', 'Recap today’s meetings',
                          'Clear your moves on deals and clients'])
        self.assertEqual(got['note'], 'Tracked for you from what you do. Nothing to tick off.')
        self.assertTrue(all(r['can_tick'] is False for r in got['rows']))

    def test_add_to_chat_sheet(self):
        self.assertEqual(attachments.PICK, 'Is this work or personal? It only goes to that agent.')
        self.assertEqual([o[1] for o in attachments.OPTIONS], ['Photo or screenshot', 'File', 'Call recording or meeting notes'])
        self.assertEqual(attachments.OFFER_TITLE, 'This looks like a call')
        self.assertEqual(attachments.LABELS, dict(recap='Run the recap', attach='Just attach it'))

    def test_colleague_and_meeting_page_wording(self):
        self.assertEqual(colleagues.NOTE, 'From the firm’s portfolio list. You only hear about big changes at these.')
        self.assertEqual(colleagues.NONE_NOTED, 'None noted yet.')
        self.assertEqual(meeting_prep.ORDER, ('goal', 'open', 'bring_up', 'topics', 'last'))  # Goal, Still open, Bring up, Worth mentioning, touched on
        self.assertEqual(meeting_prep.MAX_TOPICS, 2)


class PrototypeWeek(TestCase):
    """The prototype's "This week", viewed on the afternoon of Thu Dec 24. Lengths are guessed: an
    hour each, half an hour for the check-in, 90 minutes for lunch, two hours for dinner."""

    def week(self, scope='all'):
        w = lambda id, start, end, **m: dict(id=id, side='work', start=start, end=end, **m)
        p = lambda id, start, end, **m: dict(id=id, side='personal', start=start, end=end, **m)
        work = [w('w1', '2026-12-24T11:00', '2026-12-24T11:30', meeting='m1'), w('w2', '2026-12-24T14:00', '2026-12-24T15:00', meeting='m2'),
                w('w3', '2026-12-28T09:30', '2026-12-28T10:30'), w('w4', '2026-12-28T13:00', '2026-12-28T14:00'),
                w('w5', '2026-12-29T10:00', '2026-12-29T11:00'), w('w6', '2026-12-30T12:00', '2026-12-30T13:30')]
        mine = [p('p1', '2026-12-24T15:00', '2026-12-24T16:00'), p('p2', '2026-12-25', '2026-12-25', all_day=True),
                p('p3', '2026-12-27T17:00', '2026-12-27T19:00'), p('p4', '2026-12-29T17:30', '2026-12-29T18:30')]
        return calendar_week.calendar_week(
            authorize=YES, now='2026-12-24T13:00', scope=scope,
            read_work=lambda a, b: dict(copied_on='2026-12-18', covers_through=None, events=work),
            read_personal=lambda a, b: dict(events=mine))

    def open(self, day):
        return [(o['kind'], o['start'], o['end']) for o in self.week()['days'][day]['open']]

    def test_looks_open_matches_the_prototype(self):
        self.assertEqual(self.open(0), [('after', '16:00', '18:00')])            # "after 4:00 PM"
        self.assertEqual(self.open(1), [])                                       # Christmas, all day: nothing offered
        self.assertEqual(self.open(2), [('all_day', '09:00', '18:00')])          # "all day"
        self.assertEqual(self.open(5), [('between', '11:00', '17:00')])          # "11:00 AM to 5:00 PM", before a 5:30 PM class
        self.assertEqual(self.open(4), [('between', '10:30', '13:00'), ('after', '14:00', '18:00')])  # "10:30 AM to 1:00 PM, and after 2:00 PM"
        self.assertEqual(self.open(6), [('until', '09:00', '12:00'), ('after', '13:30', '18:00')])   # "morning, and after 1:30 PM"

    def test_one_day_differs_from_the_prototype(self):
        # Taylor, Dec 24: open times stop 30 minutes before a personal event. That makes Tuesday
        # match. It also moves Sunday: the prototype says "until 5:00 PM" right up to a 5:00 PM
        # dinner, and the rule stops at 4:30 PM. Listed in design/NOTES.md.
        self.assertEqual(self.open(3), [('until', '09:00', '16:30')])

    def test_open_times_only_in_all_and_the_copy_is_dated(self):
        got = self.week()
        self.assertEqual((got['work_copy']['copied_on'], got['work_copy']['stale'], got['work_copy']['may_be_missing']),
                         ('2026-12-18', False, True))  # "copied Friday. Newer invites may be missing."
        for scope in ('work', 'personal'):
            self.assertTrue(all(d['open'] is None for d in self.week(scope)['days']))
        self.assertEqual([e['meeting'] for e in got['days'][0]['events']], ['m1', 'm2', None])


class PickUpWhereILeftOff(TestCase):
    def pick(self, project_id, chats=CHATS, projects_=PROJECTS, **more):
        return projects.pick_up(authorize=YES, read_projects=lambda s: list(projects_), read_chats=lambda s: list(chats),
                                side='work', project_id=project_id, now='2026-12-24T13:00', **more)

    def test_opens_the_newest_chat_in_the_project(self):
        got = self.pick('build')
        self.assertEqual((got['action'], got['chat']['id'], got['agent'], got['side']), ('open', 'c1', 'punch', 'work'))

    def test_with_no_chat_yet_it_hands_back_a_fresh_one_that_knows_the_project(self):
        got = self.pick('vault')
        self.assertEqual((got['action'], got['chat']['messages'], got['chat']['project']), ('new', [], 'vault'))
        self.assertEqual(got['chat']['knows']['status'], 'Starts Jan 7')
        self.assertEqual(got['chat']['updated'], '2026-12-24T13:00')

    def test_a_closed_project_with_no_chats_has_nothing_to_pick_up(self):
        closed = [dict(p, state='closed') if p['id'] == 'vault' else p for p in PROJECTS]
        self.assertEqual(self.pick('vault', projects_=closed), dict(project='vault', side='work', agent='punch', action='none', chat=None))
        done = [dict(p, state='closed') if p['id'] == 'build' else p for p in PROJECTS]
        self.assertEqual(self.pick('build', projects_=done)['action'], 'open')  # a closed project keeps its chats

    def test_owner_side_and_unknown_project(self):
        calls = []
        reader = lambda s: calls.append(s) or []
        with self.assertRaises(PermissionError):
            projects.pick_up(authorize=lambda: False, read_projects=reader, read_chats=reader, side='work',
                             project_id='build', now='2026-12-24T13:00')
        self.assertEqual(calls, [])
        with self.assertRaises(LookupError):
            self.pick('nothing')
        with self.assertRaises(ValueError):  # a work project is never opened from the personal side
            projects.pick_up(authorize=YES, read_projects=lambda s: list(PROJECTS), read_chats=lambda s: [],
                             side='personal', project_id='build', now='2026-12-24T13:00')


class TripSteps(TestCase):
    def trip(self, side='work', status='planned', **states):
        keys = trip_plan.STEPS[side]
        return dict(id='t1', side=side, place='Fixture City', status=status,
                    steps=[dict(key=k, state=states.get(k, 'to_do')) for k in keys])

    def test_a_new_plan_has_everything_left(self):
        self.assertEqual(trip_plan.steps_left(self.trip()), dict(left=['flights', 'hotel', 'meetings'], done=[], all_done=False))
        self.assertEqual(trip_plan.steps_left(self.trip('personal')), dict(left=['flights', 'hotel'], done=[], all_done=False))

    def test_the_row_says_what_is_still_open(self):
        self.assertEqual(trip_plan.steps_left(self.trip(flights='done'))['left'], ['hotel', 'meetings'])
        self.assertEqual(trip_plan.steps_left(self.trip(flights='done', hotel='done', meetings='done')),
                         dict(left=[], done=['flights', 'hotel', 'meetings'], all_done=True))

    def test_a_step_missing_from_the_record_is_still_to_do(self):
        self.assertEqual(trip_plan.steps_left(dict(id='t1', side='work', steps=[dict(key='hotel', state='done')])),
                         dict(left=['flights', 'meetings'], done=['hotel'], all_done=False))
        self.assertEqual(trip_plan.steps_left(dict(id='t1', side='personal'))['left'], ['flights', 'hotel'])

    def test_a_plan_he_confirmed_feeds_it(self):
        idea = dict(id='r1', side='work', place='Fixture Town', noted_on='2026-12-24', start=None, end=None, week_of='2027-02-08')
        plan = trip_plan.start_plan(authorize=YES, read_trips=lambda s: [], read_lessons=lambda s: [], side='work',
                                    idea=idea, today='2026-12-24')['plan']
        self.assertEqual(trip_plan.steps_left(dict(id='t1', side=plan['side'], steps=plan['steps']))['left'],
                         ['flights', 'hotel', 'meetings'])

    def test_i_booked_it_records_his_word_and_books_nothing(self):
        trip = self.trip()
        self.assertEqual(trip_plan.mark_step(trip, 'flights'), dict(trip='t1', key='flights', state='done'))
        self.assertEqual(trip, self.trip())  # the record is not changed here; the caller saves
        self.assertIsNone(trip_plan.mark_step(self.trip(flights='done'), 'flights'))
        self.assertEqual(trip_plan.mark_step(self.trip(flights='done'), 'flights', done=False),
                         dict(trip='t1', key='flights', state='to_do'))
        self.assertIsNone(trip_plan.mark_step(trip, 'hotel', done=False))

    def test_bad_steps(self):
        with self.assertRaises(ValueError):
            trip_plan.mark_step(self.trip('personal'), 'meetings')  # not on the personal checklist
        with self.assertRaises(ValueError):
            trip_plan.mark_step(self.trip(), 'dinner')
        for status in ('over', 'cancelled', None):
            with self.assertRaises(ValueError):
                trip_plan.mark_step(self.trip(status=status), 'flights')
        for bad in (1, None, 'yes'):
            with self.assertRaises(ValueError):
                trip_plan.mark_step(self.trip(), 'flights', done=bad)
        with self.assertRaises(ValueError):
            trip_plan.steps_left(dict(id='t1', side='work', steps=[dict(key='hotel'), dict(key='hotel')]))
        with self.assertRaises(ValueError):
            trip_plan.steps_left(dict(id='t1', side='work', steps=[dict(key='hotel', state='booked')]))
        with self.assertRaises(ValueError):
            trip_plan.steps_left(dict(id='t1', side='both', steps=[]))
        with self.assertRaises(ValueError):
            trip_plan.steps_left(dict(id='t1', side='personal', steps=[dict(key='meetings')]))
