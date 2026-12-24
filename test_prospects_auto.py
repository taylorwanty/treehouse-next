from unittest import TestCase
from prospects_auto import (propose_adds, prospects_view, add_by_hand, remove, fit, stage_key,
                            AUTO_STAGES, LATER_STAGES, WEST_COAST, REASONS, SKIPS, NOTE, ALL_NOTE)

YES = lambda: True
TODAY = '2026-01-05'
# Made-up companies and rounds, after the prototype.
FUNDINGS = [
    dict(id='f1', company_id='harbor', name='Harbor Robotics', stage='Series A', state='CA', announced='2026-01-05',
         round='$18M Series A', source='Term sheet newsletter'),
    dict(id='f2', company_id='lattice', name='Lattice Forge', stage='seed', state='CA', announced='2026-01-05',
         round='$6M seed', source='Deep tech newsletter'),
    dict(id='f3', company_id='pinecrest', name='Pinecrest Robotics', stage='Series B', state='WA', announced='2026-01-03',
         round='$40M Series B', source='Term sheet newsletter'),
    dict(id='f4', company_id='quarry', name='Quarry Data', stage='Series A', state='NY', announced='2026-01-04',
         round='$22M Series A', source='Term sheet newsletter'),
    dict(id='f5', company_id='summit', name='Summit Grid', stage='Series E', state='CA', announced='2026-01-04',
         round='$150M Series E', source='Term sheet newsletter'),
    dict(id='f6', company_id=None, name='Keel Seed Fund II', stage=None, state='CA', announced='2026-01-02',
         round='$90M fund', source='Investor newsletter', kind='fund'),
]


def adds(fundings=FUNDINGS, prospects=(), removed=(), clients=(), today=TODAY):
    return propose_adds(authorize=YES, read_fundings=lambda: list(fundings), read_prospects=lambda: list(prospects),
                        read_removed=lambda: list(removed), read_clients=lambda: list(clients), today=today)


def view(v='prospects', fundings=FUNDINGS, prospects=(), today=TODAY):
    return prospects_view(authorize=YES, read_fundings=lambda: list(fundings), read_prospects=lambda: list(prospects),
                          today=today, view=v)


def funding(**changes):
    return dict(FUNDINGS[0], **changes)


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                propose_adds(authorize=lambda: answer, read_fundings=reader, read_prospects=reader,
                             read_removed=reader, read_clients=reader, today=TODAY)
            with self.assertRaises(PermissionError):
                prospects_view(authorize=lambda: answer, read_fundings=reader, read_prospects=reader, today=TODAY)
        self.assertEqual(calls, [])


class Fit(TestCase):
    def test_pre_seed_through_series_d_on_the_west_coast_fits(self):
        for stage in ('Pre-Seed', 'preseed', 'pre_seed', 'Seed', 'Series A', 'series-b', 'SERIES C', 'Series D'):
            for state in WEST_COAST:
                self.assertEqual(fit(funding(stage=stage, state=state)), (True, 'fits'), (stage, state))

    def test_series_d_is_the_last_stage_added(self):
        self.assertEqual(AUTO_STAGES[0], 'pre_seed')
        self.assertEqual(AUTO_STAGES[-1], 'series_d')
        for stage in ('Series E', 'Series F', 'Growth', 'IPO'):
            self.assertEqual(fit(funding(stage=stage)), (False, 'stage_too_late'), stage)
        self.assertFalse(set(AUTO_STAGES) & set(LATER_STAGES))

    def test_outside_the_west_coast_is_not_added_automatically(self):
        for state in ('NY', 'TX', 'MA', 'ny'):
            self.assertEqual(fit(funding(state=state)), (False, 'outside_west_coast'), state)
        self.assertEqual(fit(funding(state=' wa ')), (True, 'fits'))

    def test_unknown_stage_or_place_is_not_guessed(self):
        for stage in (None, '', 'Venture round', 'Series A extension', 'debt'):
            self.assertEqual(fit(funding(stage=stage)), (False, 'stage_unknown'), stage)
        for state in (None, '', '  '):
            self.assertEqual(fit(funding(state=state)), (False, 'place_unknown'), state)

    def test_a_new_investor_fund_is_not_a_prospect(self):
        self.assertEqual(fit(FUNDINGS[5]), (False, 'not_a_round'))
        self.assertEqual(fit(funding(kind='fund')), (False, 'not_a_round'))

    def test_stage_key(self):
        self.assertEqual([stage_key(s) for s in ('Series A', 'series_d', 'Pre Seed', 'Seed', 'Series Z', None)],
                         ['series_a', 'series_d', 'pre_seed', 'seed', None, None])

    def test_every_reason_is_a_known_word(self):
        for f in FUNDINGS:
            self.assertIn(fit(f)[1], REASONS)


class Adds(TestCase):
    def test_good_fits_are_added_by_punch_with_date_and_source(self):
        r = adds()
        self.assertEqual(r['add'], [
            dict(company_id='harbor', name='Harbor Robotics', added_by='punch', added_on=TODAY, funding_id='f1',
                 round='$18M Series A', source='Term sheet newsletter'),
            dict(company_id='lattice', name='Lattice Forge', added_by='punch', added_on=TODAY, funding_id='f2',
                 round='$6M seed', source='Deep tech newsletter'),
            dict(company_id='pinecrest', name='Pinecrest Robotics', added_by='punch', added_on=TODAY, funding_id='f3',
                 round='$40M Series B', source='Term sheet newsletter'),
        ])

    def test_everything_else_is_skipped_with_a_reason(self):
        self.assertEqual(adds()['skipped'], [
            dict(funding_id='f4', company_id='quarry', reason='outside_west_coast'),
            dict(funding_id='f5', company_id='summit', reason='stage_too_late'),
            dict(funding_id='f6', company_id=None, reason='not_a_round'),
        ])

    def test_already_a_prospect_is_not_added_twice(self):
        have = [dict(company_id='harbor', added_by='you', added_on='2025-12-30')]
        r = adds(prospects=have)
        self.assertNotIn('harbor', [a['company_id'] for a in r['add']])
        self.assertIn(dict(funding_id='f1', company_id='harbor', reason='already_a_prospect'), r['skipped'])

    def test_running_it_again_after_saving_adds_nothing(self):
        first = adds()['add']
        saved = [dict(company_id=a['company_id'], added_by=a['added_by'], added_on=a['added_on']) for a in first]
        self.assertEqual(adds(prospects=saved)['add'], [])

    def test_a_company_taylor_removed_is_not_added_again(self):
        r = adds(removed=['lattice'])
        self.assertNotIn('lattice', [a['company_id'] for a in r['add']])
        self.assertIn(dict(funding_id='f2', company_id='lattice', reason='removed_by_you'), r['skipped'])
        # Even after a newer round.
        newer = FUNDINGS + [dict(FUNDINGS[1], id='f9', announced='2026-02-01', stage='Series A', round='$20M Series A')]
        r = adds(fundings=newer, removed=['lattice'], today='2026-02-01')
        self.assertNotIn('lattice', [a['company_id'] for a in r['add']])

    def test_an_existing_client_is_not_a_prospect(self):
        r = adds(clients=['pinecrest'])
        self.assertNotIn('pinecrest', [a['company_id'] for a in r['add']])
        self.assertIn(dict(funding_id='f3', company_id='pinecrest', reason='already_a_client'), r['skipped'])
        for s in r['skipped']:
            self.assertIn(s['reason'], REASONS + SKIPS)

    def test_two_rounds_one_company_one_record_from_the_newest(self):
        two = [dict(FUNDINGS[0], id='f0', announced='2025-06-01', stage='seed', round='$4M seed')] + FUNDINGS
        got = [a for a in adds(fundings=two)['add'] if a['company_id'] == 'harbor']
        self.assertEqual([(a['funding_id'], a['round']) for a in got], [('f1', '$18M Series A')])

    def test_newest_round_decides_when_a_company_has_grown_past_series_d(self):
        grown = FUNDINGS + [dict(FUNDINGS[2], id='f8', announced='2026-01-05', stage='Series E', round='$200M Series E')]
        r = adds(fundings=grown)
        self.assertNotIn('pinecrest', [a['company_id'] for a in r['add']])
        self.assertIn(dict(funding_id='f8', company_id='pinecrest', reason='stage_too_late'), r['skipped'])

    def test_nothing_is_changed_and_no_one_is_contacted(self):
        before = [dict(f) for f in FUNDINGS]
        r = adds()
        self.assertEqual(FUNDINGS, before)
        for a in r['add']:
            self.assertEqual(set(a), {'company_id', 'name', 'added_by', 'added_on', 'funding_id', 'round', 'source'})

    def test_bad_records_are_refused(self):
        with self.assertRaises(ValueError):
            adds(fundings=FUNDINGS + [dict(FUNDINGS[0])])  # same funding id twice
        with self.assertRaises(ValueError):
            adds(fundings=[funding(announced='Jan 5')])
        with self.assertRaises(ValueError):
            adds(today='today')
        with self.assertRaises(ValueError):
            adds(prospects=[dict(company_id='harbor', added_by='caesar', added_on=TODAY)])
        with self.assertRaises(ValueError):
            adds(prospects=[dict(company_id='harbor', added_by='you', added_on=TODAY)] * 2)


SAVED = [
    dict(company_id='harbor', added_by='punch', added_on=TODAY),
    dict(company_id='lattice', added_by='punch', added_on=TODAY),
    dict(company_id='quarry', added_by='you', added_on='2026-01-04'),
    dict(company_id='oldco', name='Old Mill Sensors', added_by='you', added_on='2025-11-02'),
]


class View(TestCase):
    def test_prospects_show_who_added_each_one(self):
        v = view(prospects=SAVED)
        self.assertEqual([(r['company_id'], r['added_by'], r['added_on'], r['added_today']) for r in v['rows']], [
            ('harbor', 'punch', TODAY, True), ('lattice', 'punch', TODAY, True),
            ('quarry', 'you', '2026-01-04', False), ('oldco', 'you', '2025-11-02', False)])
        self.assertEqual(v['rows'][0], dict(company_id='harbor', name='Harbor Robotics', added_by='punch', added_on=TODAY,
                                            added_today=True, round='$18M Series A'))
        self.assertEqual((v['view'], v['note']), ('prospects', NOTE))

    def test_headline_counts_only_what_punch_added_today(self):
        self.assertEqual(view(prospects=SAVED)['headline'], 'Punch added 2 companies')
        self.assertEqual(view(prospects=SAVED[1:])['headline'], 'Punch added 1 company')
        self.assertIsNone(view(prospects=SAVED[2:])['headline'])
        self.assertIsNone(view(prospects=SAVED, today='2026-01-06')['headline'])

    def test_a_prospect_with_no_funding_on_record_still_shows(self):
        row = view(prospects=SAVED)['rows'][-1]
        self.assertEqual((row['name'], row['round']), ('Old Mill Sensors', None))

    def test_empty_list_is_empty_not_an_error(self):
        v = view()
        self.assertEqual((v['rows'], v['headline']), ([], None))

    def test_all_fundings_shows_every_round_even_outside_his_area(self):
        v = view('all', prospects=SAVED)
        self.assertEqual([r['funding_id'] for r in v['rows']], ['f1', 'f2', 'f4', 'f5', 'f3', 'f6'])
        self.assertEqual(v['note'], ALL_NOTE)
        by = {r['funding_id']: r for r in v['rows']}
        self.assertEqual((by['f1']['in_prospects'], by['f1']['can_add']), (True, False))
        self.assertEqual((by['f4']['in_prospects'], by['f4']['fits'], by['f4']['reason']), (True, False, 'outside_west_coast'))

    def test_he_can_add_any_company_by_hand_but_not_a_fund(self):
        by = {r['funding_id']: r for r in view('all')['rows']}
        self.assertEqual([by[k]['can_add'] for k in ('f1', 'f4', 'f5', 'f6')], [True, True, True, False])

    def test_unknown_view_is_refused(self):
        with self.assertRaises(ValueError):
            view('pipeline')


class ByHand(TestCase):
    def test_add_by_hand_is_marked_as_his(self):
        self.assertEqual(add_by_hand(SAVED, 'summit', name=' Summit Grid ', today=TODAY),
                         dict(company_id='summit', name='Summit Grid', added_by='you', added_on=TODAY))

    def test_adding_twice_changes_nothing(self):
        self.assertIsNone(add_by_hand(SAVED, 'harbor', name='Harbor Robotics', today=TODAY))

    def test_add_needs_a_company_and_a_day(self):
        for bad in (dict(company_id=None, name='X'), dict(company_id='x', name=' ')):
            with self.assertRaises(ValueError):
                add_by_hand(SAVED, bad['company_id'], name=bad['name'], today=TODAY)
        with self.assertRaises(ValueError):
            add_by_hand(SAVED, 'summit', name='Summit Grid', today='soon')

    def test_remove_works_on_punchs_adds_and_his_own_and_can_be_undone(self):
        for company in ('harbor', 'quarry'):
            r = remove(SAVED, company, at='2026-01-05T09:10')
            self.assertEqual((r['company_id'], r['removed_at']), (company, '2026-01-05T09:10'))
            self.assertEqual(r['restore'], [p for p in SAVED if p['company_id'] == company][0])
        self.assertEqual(len(SAVED), 4)  # the list itself is untouched

    def test_removed_then_saved_means_punch_leaves_it_alone(self):
        r = remove(SAVED, 'harbor', at='2026-01-05T09:10')
        left = [p for p in SAVED if p['company_id'] != r['company_id']]
        again = adds(prospects=left, removed=[r['company_id']])
        self.assertNotIn('harbor', [a['company_id'] for a in again['add']])
        # He can still put it back himself.
        self.assertEqual(add_by_hand(left, 'harbor', name='Harbor Robotics', today=TODAY)['added_by'], 'you')

    def test_remove_refuses_what_is_not_there(self):
        with self.assertRaises(ValueError):
            remove(SAVED, 'nobody', at='2026-01-05T09:10')
        with self.assertRaises(ValueError):
            remove(SAVED, 'harbor', at='')
