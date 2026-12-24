from unittest import TestCase
import colleagues
import outreach_followup
import trip_plan
import trip_people
from trip_people import people_to_see, for_caesar, QUIET_DAYS, MAX_PEOPLE, NOTE, NOBODY, CROSSES

YES = lambda: True
TODAY = '2026-12-24'

# The prototype's made-up trips and people.
SF = dict(id='sf', side='work', place='San Francisco', status='planned', start='2027-01-12', end='2027-01-14',
          week_of=None)
SEA = dict(id='sea', side='work', place='Seattle', status='idea', start=None, end=None, week_of='2027-02-08')
CONTACTS = [
    dict(id='priya', name='Priya Shah', city='San Francisco', company_id='brightline', role='Founder, Brightline Sensors',
         last_contact='2026-11-12', source='Taylor\u2019s note'),
    dict(id='jonah', name='Jonah Kim', city='San Francisco', company_id=None, role='Partner, Fogline Capital',
         last_contact='2026-10-02', source='Taylor\u2019s note'),
    dict(id='ana', name='Ana Reyes', city='San Francisco', company_id='harbor', role='Founder, Harbor Robotics',
         last_contact=None, source='Funding list'),
    dict(id='tess', name='Tess Nakamura', city='Seattle', company_id='pinecrest', role='Founder, Pinecrest Robotics',
         last_contact=None, source='Funding list'),
    dict(id='lena', name='Lena Brooks', city='Seattle', company_id=None, role='Partner, Keel Seed Fund',
         last_contact='2026-03-09', source='Taylor\u2019s note'),
]
PROSPECTS = [dict(company_id=c, added_by='punch', added_on='2026-12-24') for c in ('brightline', 'harbor', 'pinecrest')]
TEAM = [dict(name='Dana Whitfield', office='Boston office', knows=[], notes=[]),
        dict(name='Raj Mehta', office='Seattle office', knows=[], notes=[])]
OUT = [dict(id='o1', side='work', person='priya', state='sent', channel='email', sent_on='2026-12-21',
            drafted_by='punch')]


def run(trip=SF, contacts=CONTACTS, prospects=PROSPECTS, team=TEAM, out=OUT, today=TODAY, authorize=YES):
    return people_to_see(authorize=authorize, read_contacts=lambda: list(contacts),
                         read_prospects=lambda: list(prospects), read_colleagues=lambda: list(team),
                         read_outreach=lambda: list(out), trip=trip, today=today)


def person(**change):
    return dict(dict(id='p', name='Pat Lee', city='Seattle', company_id=None, role=None,
                     last_contact='2026-01-05', source='note'), **change)


class Owner(TestCase):
    def test_no_reader_is_called_without_the_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                people_to_see(authorize=lambda: answer, read_contacts=reader, read_prospects=reader,
                              read_colleagues=reader, read_outreach=reader, trip=SF, today=TODAY)
        self.assertEqual(calls, [])

    def test_a_personal_trip_is_refused_before_any_reader(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for side in ('personal', None, 'all', 'both'):
            with self.assertRaises(ValueError):
                people_to_see(authorize=YES, read_contacts=reader, read_prospects=reader, read_colleagues=reader,
                              read_outreach=reader, trip=dict(SF, side=side), today=TODAY)
        self.assertEqual(calls, [])

    def test_a_personal_record_from_any_reader_stops_everything(self):
        for side in ('personal', 'all', None):
            with self.assertRaises(ValueError): run(contacts=CONTACTS + [person(side=side)])
            with self.assertRaises(ValueError):
                run(prospects=PROSPECTS + [dict(company_id='x', added_by='you', added_on=TODAY, side=side)])
            with self.assertRaises(ValueError): run(team=TEAM + [dict(name='Mom', office='Seattle office', side=side)])
            with self.assertRaises(ValueError): run(out=[dict(OUT[0], side=side)])
        with self.assertRaises(ValueError): run(out=[{k: v for k, v in OUT[0].items() if k != 'side'}])
        # a personal contact in another city is still refused, not skipped
        with self.assertRaises(ValueError): run(contacts=[person(city='Madison', side='personal')])


class Prototype(TestCase):
    def test_san_francisco(self):
        r = run()
        self.assertEqual((r['trip'], r['place']), ('sf', 'San Francisco'))
        self.assertEqual([(p['id'], p['kind']) for p in r['people']],
                         [('ana', 'prospect'), ('priya', 'prospect'), ('jonah', 'quiet_contact')])
        self.assertEqual(r['colleagues'], [])
        self.assertEqual(r['counts'], dict(prospect=2, quiet_contact=1, colleague=0))
        self.assertEqual((r['more'], r['note'], r['nobody']), (0, NOTE, None))

    def test_seattle_two_people_and_raj_in_the_office(self):
        r = run(trip=SEA)
        self.assertEqual([(p['id'], p['kind']) for p in r['people']], [('tess', 'prospect'), ('lena', 'quiet_contact')])
        self.assertEqual(r['colleagues'], [dict(kind='colleague', id='raj-mehta', name='Raj Mehta',
                                                office='Seattle office', action='heads_up', needs_taylor=True)])
        self.assertEqual(r['counts'], dict(prospect=1, quiet_contact=1, colleague=1))

    def test_a_full_row(self):
        jonah = run()['people'][2]
        self.assertEqual(jonah, dict(kind='quiet_contact', id='jonah', name='Jonah Kim', role='Partner, Fogline Capital',
                                     company_id=None, last_contact='2026-10-02', days_quiet=102, source='Taylor\u2019s note',
                                     outreach=None, sent_on=None, action='draft', needs_confirmation=True))


class Quiet(TestCase):
    def test_measured_on_the_trips_first_day(self):
        # Oct 2 is 83 days before today and 102 before the trip: quiet by the time he is there.
        self.assertEqual(run(trip=dict(SF, status='idea', start=None, end=None))['people'][-1]['id'], 'priya')
        self.assertIn('jonah', [p['id'] for p in run()['people']])

    def test_the_boundary_is_ninety_days(self):
        trip = dict(SEA, week_of='2027-02-08')
        for last, listed in (('2026-11-10', True), ('2026-11-11', False)):  # 90 and 89 days before Feb 8
            r = run(trip=trip, contacts=[person(last_contact=last)], team=[])
            self.assertEqual(bool(r['people']), listed, last)
            self.assertEqual(r['left_out']['seen_lately'], 0 if listed else 1)
        self.assertEqual(QUIET_DAYS, 90)

    def test_week_of_and_no_dates(self):
        r = run(trip=SEA, contacts=[person(last_contact='2026-11-01')], team=[])
        self.assertEqual(r['people'][0]['days_quiet'], 99)  # to Feb 8
        r = run(trip=dict(SEA, week_of=None), contacts=[person(last_contact='2026-09-25')], team=[])
        self.assertEqual(r['people'][0]['days_quiet'], 90)  # to today
        r = run(trip=dict(SEA, week_of=None), contacts=[person(last_contact='2026-09-26')], team=[])
        self.assertEqual(r['people'], [])

    def test_a_trip_already_under_way_measures_from_today(self):
        trip = dict(SEA, status='planned', week_of=None, start='2026-12-22', end='2026-12-26')
        self.assertEqual(run(trip=trip, contacts=[person(last_contact='2026-09-25')], team=[])['people'][0]['days_quiet'], 90)

    def test_a_contact_with_no_date_is_left_out_not_guessed(self):
        r = run(trip=SEA, contacts=[person(last_contact=None)], team=[])
        self.assertEqual((r['people'], r['left_out']), ([], dict(no_city=0, no_date=1, seen_lately=0)))
        self.assertEqual(r['nobody'], NOBODY)

    def test_a_prospect_needs_no_date_and_no_gap(self):
        r = run(trip=SEA, contacts=[person(company_id='pinecrest', last_contact=TODAY)], team=[])
        self.assertEqual((r['people'][0]['kind'], r['people'][0]['days_quiet']), ('prospect', 46))
        r = run(trip=SEA, contacts=[person(company_id='pinecrest', last_contact=None)], team=[])
        self.assertEqual((r['people'][0]['kind'], r['people'][0]['days_quiet']), ('prospect', None))

    def test_a_company_that_is_not_in_prospects_does_not_make_a_prospect(self):
        r = run(trip=SEA, contacts=[person(company_id='someone-else')], team=[])
        self.assertEqual(r['people'][0]['kind'], 'quiet_contact')


class Place(TestCase):
    def test_case_and_spacing_ignored(self):
        r = run(trip=dict(SEA, place='  seattle '), contacts=[person(city='SEATTLE')])
        self.assertEqual((len(r['people']), r['place'], len(r['colleagues'])), (1, 'seattle', 1))
        r = run(trip=dict(SF, place='san  francisco'))
        self.assertEqual(len(r['people']), 3)

    def test_another_city_is_not_listed_and_not_counted(self):
        r = run(trip=SEA, contacts=[person(city='Portland')], team=[])
        self.assertEqual((r['people'], sum(r['left_out'].values())), ([], 0))

    def test_short_names_do_not_match(self):
        self.assertEqual(run(trip=dict(SF, place='SF'))['people'], [])  # the reader must use one name per place

    def test_no_city_on_record_is_left_out_and_counted(self):
        for city in (None, '', '   ', 7):
            r = run(trip=SEA, contacts=[person(city=city)], team=[])
            self.assertEqual((r['people'], r['left_out']['no_city']), ([], 1), city)
        # someone who would not be listed anyway is not counted
        r = run(trip=SEA, contacts=[person(city=None, last_contact=None)], team=[])
        self.assertEqual(r['left_out']['no_city'], 0)

    def test_colleague_office(self):
        team = [dict(name='A One', office='Seattle office'), dict(name='B Two', office='seattle'),
                dict(name='C Three', office='Seattle Office '), dict(name='D Four', office=None),
                dict(name='E Five', office='office'), dict(name='F Six', office='West Seattle office'),
                dict(name='G Seven', office='')]
        r = run(trip=SEA, contacts=[], team=team)
        self.assertEqual([c['id'] for c in r['colleagues']], ['a-one', 'b-two', 'c-three'])
        self.assertEqual(r['counts']['colleague'], 3)

    def test_a_manager_who_is_only_a_name_has_no_office_and_is_not_guessed(self):
        self.assertEqual(run(trip=SEA, contacts=[], team=[dict(name='Lena Ortiz')])['colleagues'], [])


class Outreach(TestCase):
    def test_already_written_to_offers_no_second_draft(self):
        priya = [p for p in run()['people'] if p['id'] == 'priya'][0]
        self.assertEqual((priya['outreach'], priya['sent_on'], priya['action'], priya['needs_confirmation']),
                         ('sent', '2026-12-21', None, False))

    def test_a_waiting_draft_offers_no_second_draft(self):
        out = [dict(id='o2', side='work', person='ana', state='draft', channel='linkedin', sent_on=None,
                    drafted_by='punch')]
        ana = run(out=out)['people'][0]
        self.assertEqual((ana['id'], ana['outreach'], ana['sent_on'], ana['action']), ('ana', 'draft', None, None))

    def test_sent_outranks_draft_and_the_newest_sent_is_shown(self):
        d = dict(id='d', side='work', person='ana', state='draft', sent_on=None)
        s1 = dict(id='s1', side='work', person='ana', state='sent', sent_on='2026-12-01')
        s2 = dict(id='s2', side='work', person='ana', state='sent', sent_on='2026-12-10')
        for order in ([d, s1, s2], [s2, s1, d], [s1, d, s2]):
            ana = run(out=order)['people'][0]
            self.assertEqual((ana['outreach'], ana['sent_on']), ('sent', '2026-12-10'))

    def test_replied_and_closed_are_finished(self):
        for state in ('replied', 'closed'):
            out = [dict(id='o', side='work', person='ana', state=state, sent_on='2026-12-01')]
            ana = run(out=out)['people'][0]
            self.assertEqual((ana['outreach'], ana['action'], ana['needs_confirmation']), (None, 'draft', True))

    def test_bad_outreach(self):
        with self.assertRaises(ValueError): run(out=[dict(OUT[0], state='queued')])
        with self.assertRaises(ValueError): run(out=[dict(OUT[0], person=None)])
        with self.assertRaises(ValueError): run(out=[dict(OUT[0], sent_on='Dec 21')])

    def test_reads_outreach_followups_own_records(self):
        # the same records pass outreach_followup's checks
        got = outreach_followup._records(YES, lambda: OUT, TODAY)[0]
        self.assertEqual(list(got), ['o1'])
        self.assertEqual(('draft', 'sent', 'replied', 'closed'), outreach_followup.STATES)


class Order(TestCase):
    def test_prospects_first_then_longest_quiet(self):
        contacts = [person(id='c1', last_contact='2026-06-01'), person(id='c2', last_contact='2026-02-01'),
                    person(id='p1', company_id='pinecrest', last_contact='2026-12-01'),
                    person(id='p2', company_id='pinecrest', last_contact=None),
                    person(id='p3', company_id='pinecrest', last_contact='2026-05-01'),
                    person(id='c0', last_contact='2026-02-01')]
        for rows in (contacts, contacts[::-1]):
            self.assertEqual([p['id'] for p in run(trip=SEA, contacts=rows)['people']],
                             ['p2', 'p3', 'p1', 'c0', 'c2'])

    def test_limit_and_more(self):
        contacts = [person(id='c%02d' % i, last_contact='2026-01-%02d' % (i + 1)) for i in range(8)]
        r = run(trip=SEA, contacts=contacts)
        self.assertEqual((len(r['people']), r['more'], r['counts']['quiet_contact']), (MAX_PEOPLE, 3, 8))
        self.assertEqual(r['people'][0]['id'], 'c00')
        self.assertEqual(len(r['colleagues']), 1)  # colleagues are not cut by the limit

    def test_nobody(self):
        r = run(trip=dict(SEA, place='Denver'))
        self.assertEqual((r['people'], r['colleagues'], r['nobody'], r['more']), ([], [], NOBODY, 0))
        self.assertIsNone(run(trip=SEA, contacts=[])['nobody'])  # Raj alone is somebody


class Offers(TestCase):
    def test_nothing_is_written_or_sent(self):
        for trip in (SF, SEA):
            r = run(trip=trip)
            for p in r['people']:
                self.assertIn(p['action'], ('draft', None))
                self.assertEqual(p['needs_confirmation'], p['action'] == 'draft')
                self.assertFalse({'text', 'body', 'message', 'to', 'send'} & set(p))
            for c in r['colleagues']:
                self.assertEqual((c['action'], c['needs_taylor']), ('heads_up', True))
                self.assertNotIn('needs_confirmation', c)

    def test_the_readers_records_are_not_changed(self):
        import copy
        before = copy.deepcopy((SF, CONTACTS, PROSPECTS, TEAM, OUT))
        run()
        self.assertEqual(before, (SF, CONTACTS, PROSPECTS, TEAM, OUT))

    def test_the_module_reaches_nothing_outside(self):
        with open(trip_people.__file__, encoding='utf-8') as f:
            code = f.read()
        for word in ('import os', 'open(', 'socket', 'urllib', 'requests', 'http', 'subprocess', 'smtplib'):
            self.assertNotIn(word, code, word)


class BadInput(TestCase):
    def test_trip(self):
        for change in (dict(status='over'), dict(status='cancelled'), dict(status=None), dict(place=''),
                       dict(place=None), dict(start='Jan 12'), dict(end='2027-01-11'),
                       dict(start=None, end='2027-01-14'), dict(start=None, end=None, week_of='2027-W06')):
            with self.assertRaises(ValueError, msg=change): run(trip=dict(SF, **change))
        with self.assertRaises(ValueError): run(today='24 Dec')

    def test_contacts(self):
        with self.assertRaises(ValueError): run(contacts=[person(), person()])
        with self.assertRaises(ValueError): run(contacts=[person(name='  ')])
        with self.assertRaises(ValueError): run(contacts=[person(name=None)])
        with self.assertRaises(ValueError): run(contacts=[person(last_contact='2026-13-01')])
        with self.assertRaises(ValueError): run(contacts=[person(last_contact='2026-12-25')])  # tomorrow
        with self.assertRaises(ValueError): run(contacts=[person(city='Portland', last_contact='March')])

    def test_prospects_and_colleagues(self):
        with self.assertRaises(ValueError): run(prospects=PROSPECTS + PROSPECTS[:1])
        with self.assertRaises(ValueError): run(team=TEAM + [dict(name='raj  MEHTA', office='Boston office')])
        with self.assertRaises(ValueError): run(team=[dict(name=' ', office='Seattle office')])


class Crossing(TestCase):
    def test_only_city_and_dates(self):
        self.assertEqual(for_caesar(SF), dict(place='San Francisco', start='2027-01-12', end='2027-01-14', week_of=None))
        self.assertEqual(for_caesar(SEA), dict(place='Seattle', start=None, end=None, week_of='2027-02-08'))
        self.assertEqual(tuple(for_caesar(SF)), CROSSES)

    def test_nothing_else_rides_along(self):
        loaded = dict(SF, people=['Priya Shah'], company='Brightline Sensors', notes='Meet Jonah at Fogline',
                      steps=[dict(key='meetings', state='done')], lessons=['x'], from_reminder='r1')
        got = for_caesar(loaded)
        self.assertEqual(set(got), set(CROSSES))
        text = repr(got)
        for secret in ('Priya', 'Brightline', 'Jonah', 'Fogline', 'meetings', 'r1', "'sf'"):
            self.assertNotIn(secret, text)

    def test_one_set_of_dates(self):
        both = dict(SF, week_of='2027-01-11')
        self.assertIsNone(for_caesar(both)['week_of'])  # exact dates win
        self.assertEqual(for_caesar(dict(SF, end=None))['end'], None)
        self.assertEqual(for_caesar(dict(SEA, place=' Seattle  '))['place'], 'Seattle')

    def test_finished_and_cancelled_trips_give_nothing_and_personal_trips_are_refused(self):
        for change in (dict(status='over'), dict(status='cancelled'), dict(status=None)):
            self.assertIsNone(for_caesar(dict(SF, **change)), change)
        for side in ('personal', None, 'all'):  # not this module's to read, so refused rather than passed on
            with self.assertRaises(ValueError): for_caesar(dict(SF, side=side))

    def test_a_bad_trip_is_refused(self):
        with self.assertRaises(ValueError): for_caesar(dict(SF, place=' '))
        with self.assertRaises(ValueError): for_caesar(dict(SF, start='soon'))

    def test_people_never_cross(self):
        # nothing people_to_see returns is shaped like what Caesar may be given
        r = run()
        self.assertFalse(set(r) & {'start', 'end', 'week_of'})
        self.assertNotIn('side', for_caesar(SF))


class SharedShapes(TestCase):
    def test_same_trip_states_as_trip_plan(self):
        self.assertEqual(trip_people.OPEN_STATES, trip_plan.OPEN_STATES)

    def test_takes_a_trip_that_trip_plan_knows(self):
        self.assertIs(trip_plan.find_existing([SF], side='work', place='San Francisco', window=None, today=TODAY), SF)

    def test_colleague_ids_match_colleagues_py(self):
        team = TEAM + [dict(name='Mary-Jo O\u2019Neil', office='Seattle office', knows=[], notes=[])]
        ours = [c['id'] for c in run(trip=SEA, team=team)['colleagues']]
        self.assertEqual(ours, [colleagues._key('Mary-Jo O\u2019Neil'), 'raj-mehta'])
        theirs = colleagues.colleague_list(authorize=YES, read_colleagues=lambda: team, read_portfolio=lambda: [])
        self.assertTrue(set(ours) <= {c['id'] for c in theirs['colleagues']})
