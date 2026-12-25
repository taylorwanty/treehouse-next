"""Taylor's nine answers of Dec 25 (10:28 Central European Time), as recorded under "Apply Taylor's
nine answers" in BUILD_QUEUE.md. One class per answer, numbered as there. Made-up records only.
The fuller tests sit with each module; these hold the nine in one place."""
from unittest import TestCase

import capture_route
import client_cadence
import client_items
import home_select
import meeting_prep
import prospects_auto
import suggestions
import trip_people
import trip_plan
from test_prospects_auto import funding
from test_suggestions import sug, run as suggest
from test_meeting_prep import topic

YES = lambda: True
TODAY = '2026-12-24'
TRIP = dict(id='sf', side='work', place='San Francisco', status='planned', start='2027-01-12', end='2027-01-14',
            week_of=None, steps=[])


class TripPageLinks(TestCase):
    """1. Plain links that open Delta and Marriott are allowed. Links only; nothing books or buys;
    a price shows only with the time it was checked."""

    def test_a_link_for_each_of_flights_and_hotel_still_to_do(self):
        self.assertEqual(trip_plan.step_links(TRIP), [
            dict(key='flights', label='Open Delta', url='https://www.delta.com/'),
            dict(key='hotel', label='Open Marriott', url='https://www.marriott.com/')])
        self.assertEqual(trip_plan.step_links(dict(TRIP, side='personal')), trip_plan.step_links(TRIP))

    def test_no_link_for_meetings_or_for_a_step_he_says_is_booked(self):
        booked = dict(TRIP, steps=[dict(key='flights', state='done'), dict(key='meetings', state='to_do')])
        self.assertEqual([link['key'] for link in trip_plan.step_links(booked)], ['hotel'])
        self.assertNotIn('meetings', trip_plan.LINKS)
        self.assertEqual(sorted(trip_plan.LINKS), ['flights', 'hotel'])

    def test_no_link_on_a_trip_that_is_over_or_cancelled(self):
        for status in ('over', 'cancelled'):
            self.assertEqual(trip_plan.step_links(dict(TRIP, status=status)), [])
        for status in (None, 'booked', 'done'):
            with self.assertRaises(ValueError):
                trip_plan.step_links(dict(TRIP, status=status))

    def test_the_address_is_the_front_page_with_nothing_about_the_trip_in_it(self):
        loaded = dict(TRIP, place='Seattle', start='2027-02-08', end='2027-02-10', people=['Priya Shah'], notes='Fogline')
        links = trip_plan.step_links(loaded)
        self.assertEqual([link['url'] for link in links], ['https://www.delta.com/', 'https://www.marriott.com/'])
        for link in links:
            self.assertEqual(sorted(link), ['key', 'label', 'url'])
            for part in ('?', '&', '=', '#', 'Seattle', '2027', 'Priya', 'Fogline', 'sf'):
                self.assertNotIn(part, link['url'])
            self.assertTrue(link['url'].startswith('https://www.'))

    def test_a_link_is_not_a_booking_and_changes_nothing(self):
        trip = dict(TRIP, steps=[dict(key='hotel', state='to_do')])
        before = repr(trip)
        links = trip_plan.step_links(trip)
        self.assertEqual(repr(trip), before)
        self.assertEqual(trip_plan.steps_left(trip)['left'], ['flights', 'hotel', 'meetings'])  # still his word alone
        for word in ('book', 'buy', 'pay', 'reserve', 'checkout', 'cart'):
            self.assertNotIn(word, repr(links).lower())

    def test_a_bad_trip_is_refused(self):
        for bad in (None, 'sf', dict(side='work', status='planned'), dict(TRIP, side='all'),
                    dict(TRIP, steps=[dict(key='car', state='to_do')])):
            with self.assertRaises(ValueError):
                trip_plan.step_links(bad)

    def test_a_price_shows_only_with_the_time_it_was_checked(self):
        self.assertEqual(trip_plan.price_shown(dict(cents=41200, checked_at='2026-12-24T09:10')),
                         dict(cents=41200, checked_at='2026-12-24T09:10'))
        for unchecked in (dict(cents=41200), dict(cents=41200, checked_at=None), dict(cents=41200, checked_at='')):
            self.assertIsNone(trip_plan.price_shown(unchecked))
        self.assertIsNone(trip_plan.price_shown(None))

    def test_only_the_amount_and_the_time_come_back(self):
        got = trip_plan.price_shown(dict(cents=18900, checked_at='2026-12-24T09:10', url='https://x', seller='Y'))
        self.assertEqual(sorted(got), ['cents', 'checked_at'])

    def test_a_badly_written_price_is_refused_not_guessed(self):
        for bad in (dict(checked_at='2026-12-24T09:10'), dict(cents='412', checked_at='2026-12-24T09:10'),
                    dict(cents=412.5, checked_at='2026-12-24T09:10'), dict(cents=True, checked_at='2026-12-24T09:10'),
                    dict(cents=-1, checked_at='2026-12-24T09:10'), dict(cents=1, checked_at='Dec 24'),
                    dict(cents=1, checked_at='2026-12-24'), dict(cents=1, checked_at=20261224), 412):
            with self.assertRaises(ValueError):
                trip_plan.price_shown(bad)


class WorkTripCityAndDatesOnThePersonalSide(TestCase):
    """2. A work trip's city and dates may show on the personal side. City and dates only."""

    def test_for_caesar_gives_exactly_the_city_and_the_dates(self):
        loaded = dict(TRIP, people=['Priya Shah'], company='Brightline Sensors', notes='Meet Jonah at Fogline',
                      steps=[dict(key='meetings', state='done')])
        got = trip_people.for_caesar(loaded)
        self.assertEqual(got, dict(place='San Francisco', start='2027-01-12', end='2027-01-14', week_of=None))
        self.assertEqual(tuple(got), trip_people.CROSSES)
        self.assertEqual(trip_people.CROSSES, ('place', 'start', 'end', 'week_of'))

    def test_what_crosses_has_no_link_step_or_person_in_it(self):
        got = trip_people.for_caesar(dict(TRIP, steps=[dict(key='flights', state='done')]))
        for word in ('delta', 'marriott', 'flights', 'Priya', 'sf'):
            self.assertNotIn(word, repr(got))


class WorkLookingTextForCaesarIsBlocked(TestCase):
    """3. Work-looking text headed to Caesar is blocked and Taylor is asked to pick."""

    def test_blocked_then_his_pick_decides(self):
        r = capture_route.route(authorize=YES, text='Caesar, notes on the Harbor deal', scope='all')
        self.assertEqual((r['needs_pick'], r['parts'][0]['agent'], r['parts'][0]['check']), (1, None, 'looks_like_work'))
        self.assertEqual(capture_route.for_agent(r['parts'], 'caesar'), [])
        to_punch = capture_route.pick(r['parts'][0], 'punch')
        self.assertEqual(capture_route.for_agent([to_punch], 'punch'), ['Caesar, notes on the Harbor deal'])
        self.assertEqual(capture_route.for_agent([to_punch], 'caesar'), [])


class NeedYouCountsItems(TestCase):
    """4. "N need you" counts items, not companies."""

    def test_one_client_with_two_items_waiting_on_him_counts_twice(self):
        items = [dict(id='i1', company_id='nimbus', kind='quarterly_call', title='Quarterly call', move='you'),
                 dict(id='i2', company_id='nimbus', kind='investor_check_in', title='Investor check-in', move='you'),
                 dict(id='i3', company_id='nimbus', kind='request', title='Letter of credit', move='them'),
                 dict(id='i4', company_id='tern', kind='request', title='Wire limits', move='you')]
        self.assertEqual(client_items.needs_you(authorize=YES, read_items=lambda: items), 3)  # two companies, three items


class InvestorCallsEveryQuarter(TestCase):
    """5. Portfolio company calls and their investor calls are both required every quarter."""

    def run_(self, **dates):
        c = dict(dict(company_id='c1', name='Orbit Labs', client_since=None, last_call=None,
                      last_investor_check_in=None), **dates)
        return client_cadence.cadence(authorize=YES, read_clients=lambda: [c], read_items=lambda: [], today=TODAY)

    def test_both_are_due_three_months_after_the_last(self):
        self.assertEqual(client_cadence.MONTHS, dict(quarterly_call=3, investor_check_in=3))
        row = self.run_(last_call='2026-12-01', last_investor_check_in='2026-08-01')['clients'][0]['investor_check_in']
        self.assertEqual((row['due_by'], row['status']), ('2026-11-01', 'late'))  # six months would have said Feb 1

    def test_no_investor_contact_on_record_gets_one_raised(self):
        got = self.run_(last_call='2026-12-01')
        self.assertEqual([(i['kind'], i['due'], i['move']) for i in got['new_items']],
                         [('investor_check_in', None, 'you')])


class WestCoastStates(TestCase):
    """6. California, Oregon, Washington, New Mexico and Arizona."""

    def test_the_five_states_fit_however_they_are_written(self):
        self.assertEqual(prospects_auto.WEST_COAST, ('CA', 'OR', 'WA', 'NM', 'AZ'))
        for state in ('CA', 'OR', 'WA', 'NM', 'AZ', 'nm', ' az ', 'New Mexico', 'new mexico', 'N.M.', 'N. Mex.',
                      'Arizona', 'ARIZONA', 'Ariz.', 'California', 'Oregon', 'Washington'):
            self.assertEqual(prospects_auto.fit(funding(state=state)), (True, 'fits'), state)

    def test_its_neighbours_and_look_alikes_do_not(self):
        for state in ('NV', 'Nevada', 'UT', 'CO', 'TX', 'ID', 'HI', 'AK', 'Mexico', 'New York', 'NY', 'NJ', 'AR',
                      'Arkansas', 'Washington, DC', 'DC', 'N', 'NM, Mexico'):
            self.assertEqual(prospects_auto.fit(funding(state=state)), (False, 'outside_west_coast'), state)

    def test_a_new_mexico_company_is_added_automatically_and_can_still_be_removed(self):
        reads = dict(read_prospects=lambda: [], read_removed=lambda: [], read_clients=lambda: [])
        got = prospects_auto.propose_adds(authorize=YES, read_fundings=lambda: [funding(state='NM')], today=TODAY, **reads)
        self.assertEqual(len(got['add']), 1)
        company = funding()['company_id']
        got = prospects_auto.propose_adds(authorize=YES, read_fundings=lambda: [funding(state='NM')], today=TODAY,
                                          **dict(reads, read_removed=lambda: [company]))
        self.assertEqual(got['add'], [])


class HomeBands(TestCase):
    """7. Morning until 11:00 AM, midday until 5:00 PM, then evening. A headline may show in the
    morning only if it is newer than the Briefing."""

    def test_the_hours(self):
        self.assertEqual([home_select.band(h) for h in range(5, 24)],
                         ['morning'] * 6 + ['midday'] * 6 + ['evening'] * 7)

    def home(self, hour, written, at):
        cards = [dict(kind='briefing', side='work', lead_story='s1', at=written), dict(kind='tasks', side='both')]
        headline = dict(id='h1', side='work', at=at, expires='2026-12-24T22:00')
        return home_select.select_home(authorize=YES, read_cards=lambda s: cards, hour=hour, now='2026-12-24T10:45',
                                       headlines=[headline])['headline']

    def test_a_morning_headline_must_be_newer_than_the_briefing(self):
        self.assertEqual(self.home(10, '2026-12-24T06:10', '2026-12-24T09:30'), 'h1')
        self.assertIsNone(self.home(10, '2026-12-24T06:10', '2026-12-24T05:55'))
        self.assertIsNone(self.home(10, None, '2026-12-24T09:30'))


class FollowUpsCountAndCommitmentsDoNot(TestCase):
    """8. Suggested follow-ups count toward about three suggestions a day. Things he has committed
    to are never capped."""

    def follow_up(self, n, **more):
        return sug('f%d' % n, side='work', what='Follow up with Brightline', kind='Follow-up',
                   action=dict(kind='draft', label='Draft the follow-up', target='outreach:%d' % n), **more)

    def test_punchs_follow_ups_stop_at_three_like_any_suggestion(self):
        got = suggest([self.follow_up(n) for n in range(5)], side='work')
        self.assertEqual((len(got['show']), got['waiting'], got['limit']), (3, 2, 3))

    def test_a_follow_up_uses_one_of_the_three(self):
        rows = [self.follow_up(0, state='acted', shown_on=TODAY)] + [sug('s%d' % n, side='work') for n in range(4)]
        self.assertEqual(len(suggest(rows, side='work')['show']), 2)

    def test_what_he_committed_to_is_always_shown_and_uses_none_of_the_three(self):
        promised = [self.follow_up(n, committed=True) for n in range(5)]
        got = suggest(promised + [sug('s%d' % n, side='work') for n in range(4)], side='work')
        self.assertEqual([r['id'] for r in got['show'][:5]], ['f0', 'f1', 'f2', 'f3', 'f4'])  # first, all of them
        self.assertEqual((len(got['show']), got['waiting']), (8, 1))                           # and still three others
        self.assertTrue(all(r.get('committed') is True for r in got['show'][:5]))
        self.assertTrue(all('committed' not in r for r in got['show'][5:]))
        self.assertEqual(got['mark_shown'][:5], ['f0', 'f1', 'f2', 'f3', 'f4'])

    def test_a_commitment_shown_today_does_not_use_up_the_day(self):
        rows = [self.follow_up(n, committed=True, state='shown', shown_on=TODAY) for n in range(3)]
        got = suggest(rows + [sug('s%d' % n, side='work') for n in range(3)], side='work')
        self.assertEqual((len(got['show']), got['mark_shown']), (6, ['s0', 's1', 's2']))

    def test_a_commitment_is_shown_even_with_the_limit_at_nothing(self):
        got = suggest([self.follow_up(0, committed=True), sug('s1', side='work')], side='work', limit=0)
        self.assertEqual([r['id'] for r in got['show']], ['f0'])

    def test_a_commitment_he_acted_on_or_skipped_is_gone_and_one_for_later_is_in_act(self):
        rows = [self.follow_up(0, committed=True, state='acted', shown_on=TODAY),
                self.follow_up(1, committed=True, state='skipped', shown_on=TODAY),
                self.follow_up(2, committed=True, state='later', shown_on=TODAY)]
        got = suggest(rows, side='work')
        self.assertEqual((got['show'], got['later']), ([], 1))

    def test_only_true_marks_a_commitment(self):
        self.assertEqual(len(suggest([self.follow_up(n, committed=False) for n in range(5)], side='work')['show']), 3)
        for bad in ('yes', 1, 'true', []):
            with self.assertRaises(ValueError):
                suggest([self.follow_up(0, committed=bad)], side='work')

    def test_a_commitment_from_the_other_side_is_still_refused(self):
        with self.assertRaises(ValueError):
            suggest([self.follow_up(0, committed=True)], side='personal')

    def test_a_commitment_must_still_be_whole_to_show(self):
        got = suggest([self.follow_up(0, committed=True, why='')], side='work')
        self.assertEqual((got['show'], got['incomplete']), ([], [dict(id='f0', missing=['why'])]))


class OpenersMeetingPrepAvoids(TestCase):
    """9. Layoffs, executive exits, lawsuits, missed targets and personal matters."""

    def pick(self, topics):
        return meeting_prep.pick_topics(topics, today='2026-01-05')

    def test_his_five_are_tags_that_are_never_offered(self):
        self.assertEqual(meeting_prep.AVOID, ('layoffs', 'executive_exit', 'lawsuit', 'missed_targets', 'personal'))
        self.assertTrue(set(meeting_prep.AVOID) <= meeting_prep.AWKWARD)
        chosen, left = self.pick([topic('t%d' % n, kind=k) for n, k in enumerate(meeting_prep.AVOID)])
        self.assertEqual((chosen, left['awkward']), ([], 5))

    def test_an_untagged_question_about_one_of_them_is_caught_by_its_words(self):
        questions = ('How are people taking the layoffs?', 'Why has the CFO stepped down?', 'Is it true the CEO resigned?',
                     'Was the founder ousted?', 'Is the lawsuit settled?', 'Are the lawsuits behind you?',
                     'How will you recover from the missed targets?', 'What happened with the missed forecast?',
                     'How is the divorce going?', 'How was the funeral?', 'Is his illness serious?')
        chosen, left = self.pick([topic('q%d' % n, question=q) for n, q in enumerate(questions)])
        self.assertEqual((chosen, left['awkward']), ([], len(questions)))

    def test_ordinary_questions_are_still_offered(self):
        questions = ('Does the rate hold change your timing for the Series B?',
                     'How are you thinking about the new tariff on sensors?',
                     'Has the designed target market changed since the launch?',
                     'Did the team hit its personal best on uptime this quarter?')
        for n, q in enumerate(questions):
            chosen, left = self.pick([topic('q%d' % n, question=q)])
            self.assertEqual((len(chosen), left['awkward']), (1, 0), q)
