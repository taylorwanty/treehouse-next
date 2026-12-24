from unittest import TestCase
import colleagues
import portfolio_news
import investor_page as module
from investor_page import investor_page, RECENT_DAYS, MAX_DEALS, ORDER, YOURS, NO_ONE, WAY_IN
from intro_paths import rank_paths
from tools import firm_list_import
from tools.firm_list_import import import_firm_list

YES = lambda: True
TODAY = '2026-12-24'
SRC = 'Firm portfolio list, exported by Taylor'

# The prototype's made-up investors, people, colleagues and rounds. Ids are firm-list keys.
TIDE, LONG, KEEL = 'tidewater-ventures', 'longshore-capital', 'keel-seed-fund'
FIRMS = {
    TIDE: dict(id=TIDE, name='Tidewater Ventures', about='Early-stage hardware and robotics.',
               note='Three hardware deals since October.'),
    LONG: dict(id=LONG, name='Longshore Capital', about='Seed and Series A, industrial technology.',
               note='In both of today\u2019s local rounds.'),
    KEEL: dict(id=KEEL, name='Keel Seed Fund', about='First checks into manufacturing.', note='New to your records.'),
}
CONTACTS = [
    dict(id='maya', name='Maya Ortiz', title='Partner', investor_id=LONG, last_contact='2026-06-03', source='Text'),
    dict(id='devon', name='Devon Clarke', title='Principal', investor_id=TIDE, last_contact='2026-09-12',
         source='Email'),
]
TEAM = [
    dict(name='Dana Whitfield', office='Boston office',
         knows=[dict(investor_id=TIDE, investor='Tidewater Ventures', source='Taylor\u2019s note', as_of='2026-10-14')],
         notes=[dict(id='n1', on='2026-10-14', text='Knows the Tidewater partners well.')]),
    dict(name='Raj Mehta', office='Seattle office', knows=[], notes=[]),
]
PORT = [
    dict(name='Orbit Loom', investor='Longshore Capital', investor_id=LONG, manager=None, source=SRC, as_of='2026-12-20'),
    dict(name='Nimbus Farms', investor='Keel Seed Fund', investor_id=KEEL, manager=None, source=SRC, as_of='2026-12-20'),
    dict(name='Northwind Bio', investor='Tidewater Ventures', investor_id=TIDE, manager='Dana Whitfield', source=SRC,
         as_of='2026-12-20'),
    dict(name='Pine Street Robotics', investor='Tidewater Ventures', investor_id=TIDE, manager='Raj Mehta', source=SRC,
         as_of='2026-12-20'),
]


def backers(lead, *others):
    return [dict(id=lead, name=FIRMS[lead]['name'], role='lead')] + \
           [dict(id=o, name=FIRMS[o]['name'], role='participant') for o in others]


def funding(id, name, round, lead, *others, announced=TODAY, source='Term sheet newsletter', **more):
    return dict(id=id, company_id=name.split()[0].lower(), name=name, round=round, announced=announced, source=source,
                investors=backers(lead, *others), **more)


FUNDINGS = [funding('f1', 'Harbor Robotics', '$18M Series A', TIDE, LONG),
            funding('f2', 'Lattice Forge', '$6M seed', KEEL, LONG, source='Deep tech newsletter')]


def page(investor_id=TIDE, firms=FIRMS, contacts=CONTACTS, team=TEAM, port=PORT, fundings=FUNDINGS, today=TODAY,
         **more):
    return investor_page(authorize=YES, read_investor=lambda i: firms.get(i), read_contacts=lambda: list(contacts),
                         read_colleagues=lambda: list(team), read_portfolio=lambda: list(port),
                         read_fundings=lambda: list(fundings), investor_id=investor_id, today=today, **more)


def names(rows):
    return [r['name'] for r in rows]


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda *a: calls.append(a) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                investor_page(authorize=lambda: answer, read_investor=reader, read_contacts=reader,
                              read_colleagues=reader, read_portfolio=reader, read_fundings=reader,
                              investor_id=TIDE, today=TODAY)
        self.assertEqual(calls, [])

    def test_unknown_investor_reads_nothing_else(self):
        calls = []
        reader = lambda: calls.append(1) or []
        got = investor_page(authorize=YES, read_investor=lambda i: None, read_contacts=reader, read_colleagues=reader,
                            read_portfolio=reader, read_fundings=reader, investor_id='nobody', today=TODAY)
        self.assertIsNone(got)
        self.assertEqual(calls, [])

    def test_the_investor_reader_gets_the_id_asked_for(self):
        asked = []
        page(firms={TIDE: FIRMS[TIDE]}, investor_id=TIDE)
        investor_page(authorize=YES, read_investor=lambda i: asked.append(i), read_contacts=list, read_colleagues=list,
                      read_portfolio=list, read_fundings=list, investor_id=KEEL, today=TODAY)
        self.assertEqual(asked, [KEEL])

    def test_bad_input(self):
        for bad in (dict(today='Dec 24'), dict(today='2026-12-24T09:00'), dict(today=None), dict(today='2026-02-30'),
                    dict(recent_days=-1), dict(recent_days=True), dict(recent_days='180'), dict(limit=-1),
                    dict(limit=2.5), dict(investor_id=None)):
            with self.assertRaises(ValueError, msg=bad):
                page(**bad)
        with self.assertRaises(ValueError):  # the reader answered with another investor
            page(firms={TIDE: FIRMS[LONG]})
        with self.assertRaises(ValueError):
            page(firms={TIDE: dict(id=TIDE, name='  ')})


class Prototype(TestCase):
    def test_tidewater(self):
        got = page(TIDE)
        self.assertEqual((got['id'], got['name'], got['side'], got['agent']),
                         (TIDE, 'Tidewater Ventures', 'work', 'punch'))
        self.assertEqual((got['about'], got['note']),
                         ('Early-stage hardware and robotics.', 'Three hardware deals since October.'))
        self.assertEqual(got['know'], [dict(id='devon', name='Devon Clarke', title='Principal',
                                            last_contact='2026-09-12', days_since=103, source='Email')])
        self.assertEqual((got['know_note'], got['way_in'], got['not_contacted']), (None, None, 0))
        self.assertEqual([(c['name'], c['label']) for c in got['portfolio']],
                         [('Northwind Bio', 'Dana Whitfield \u00b7 Boston office'),
                          ('Pine Street Robotics', 'Raj Mehta \u00b7 Seattle office')])
        self.assertEqual(got['colleagues'], [dict(id='dana-whitfield', name='Dana Whitfield', office='Boston office',
                                                  source='Taylor\u2019s note', as_of='2026-10-14')])
        self.assertEqual(got['recent_deals'], [dict(
            funding_id='f1', company_id='harbor', name='Harbor Robotics', round='$18M Series A', role='lead',
            lead=True, announced=TODAY, source='Term sheet newsletter')])
        self.assertEqual((got['deals_note'], got['older_deals']), (None, 0))
        self.assertEqual(got['sections'], list(ORDER))

    def test_longshore_is_in_both_rounds_and_backs_one_of_his_own(self):
        got = page(LONG)
        self.assertEqual(names(got['know']), ['Maya Ortiz'])
        self.assertEqual([(c['name'], c['yours'], c['label'], c['manager']) for c in got['portfolio']],
                         [('Orbit Loom', True, YOURS, None)])
        self.assertEqual(got['colleagues'], [])
        self.assertEqual([(d['name'], d['role'], d['lead']) for d in got['recent_deals']],
                         [('Harbor Robotics', 'participant', False), ('Lattice Forge', 'participant', False)])
        self.assertEqual(got['sections'], ['know', 'portfolio', 'recent_deals'])

    def test_keel_where_he_knows_no_one(self):
        got = page(KEEL)
        self.assertEqual((got['know'], got['know_note']), ([], NO_ONE))
        self.assertEqual(got['way_in'], dict(label=WAY_IN, needs_taylor=True))
        self.assertEqual(names(got['portfolio']), ['Nimbus Farms'])
        self.assertEqual(names(got['recent_deals']), ['Lattice Forge'])
        self.assertEqual(got['sections'], ['know', 'portfolio', 'recent_deals'])


class WhoYouKnow(TestCase):
    def test_most_recent_contact_first_then_by_name(self):
        people = [dict(id='a', name='Zed Ames', investor_id=TIDE, last_contact='2026-03-01', source='Email'),
                  dict(id='b', name='Bea Cole', investor_id=TIDE, last_contact='2026-11-01', source='Email'),
                  dict(id='c', name='Abe Dunn', investor_id=TIDE, last_contact='2026-03-01', source='Text')]
        self.assertEqual(names(page(contacts=people)['know']), ['Bea Cole', 'Abe Dunn', 'Zed Ames'])

    def test_someone_never_contacted_is_counted_not_listed(self):
        people = CONTACTS + [dict(id='lena', name='Lena Brooks', investor_id=TIDE, last_contact=None, source=None)]
        got = page(contacts=people)
        self.assertEqual((names(got['know']), got['not_contacted'], got['way_in']), (['Devon Clarke'], 1, None))

    def test_only_never_contacted_people_still_means_no_one(self):
        got = page(contacts=[dict(id='lena', name='Lena Brooks', investor_id=TIDE, last_contact=None)])
        self.assertEqual((got['know'], got['know_note'], got['not_contacted']), ([], NO_ONE, 1))
        self.assertEqual(got['way_in'], dict(label=WAY_IN, needs_taylor=True))

    def test_people_at_other_investors_are_left_out_unchecked(self):
        other = dict(name='', investor_id=LONG, last_contact='2099-01-01')  # broken, but not this page's
        self.assertEqual(names(page(contacts=CONTACTS + [other])['know']), ['Devon Clarke'])

    def test_contact_today_and_a_missing_id(self):
        got = page(contacts=[dict(name='Devon Clarke', investor_id=TIDE, last_contact=TODAY, source='Call')])
        self.assertEqual(got['know'], [dict(id='devon-clarke', name='Devon Clarke', title=None, last_contact=TODAY,
                                            days_since=0, source='Call')])

    def test_bad_contacts(self):
        devon = CONTACTS[1]
        for bad in (dict(devon, last_contact='2026-12-25'), dict(devon, last_contact='Sep 12'),
                    dict(devon, name=' '), dict(devon, source=''), dict(devon, source=None)):
            with self.assertRaises(ValueError, msg=bad):
                page(contacts=[bad])
        with self.assertRaises(ValueError):
            page(contacts=[devon, dict(devon, name='Devon C.')])  # the same id twice


class Portfolio(TestCase):
    def test_only_this_investors_companies_by_name(self):
        port = PORT + [dict(name='Alder Systems', investor_id=TIDE, manager=None, source=SRC, as_of='2026-12-20')]
        got = page(port=port)['portfolio']
        self.assertEqual(names(got), ['Alder Systems', 'Northwind Bio', 'Pine Street Robotics'])
        self.assertEqual(got[0], dict(id='alder-systems', name='Alder Systems', yours=True, label=YOURS, manager=None,
                                      source=SRC, as_of='2026-12-20'))
        self.assertEqual(got[1]['manager'], dict(id='dana-whitfield', name='Dana Whitfield', office='Boston office'))

    def test_a_manager_who_is_not_a_colleague_on_record_has_no_office(self):
        port = [dict(name='Cedar Works', investor_id=TIDE, manager='Marcus Bell', source=SRC, as_of='2026-12-20')]
        got = page(port=port)['portfolio'][0]
        self.assertEqual((got['label'], got['manager']), ('Marcus Bell', dict(id='marcus-bell', name='Marcus Bell',
                                                                           office=None)))

    def test_the_same_line_twice_is_one_company(self):
        self.assertEqual(names(page(port=PORT + [dict(PORT[2])])['portfolio']),
                         ['Northwind Bio', 'Pine Street Robotics'])

    def test_two_managers_for_one_company_is_refused(self):
        for other in ('Raj Mehta', None):
            with self.assertRaises(ValueError):
                page(port=PORT + [dict(PORT[2], manager=other)])

    def test_bad_rows(self):
        for bad in (dict(PORT[2], manager='  '), dict(PORT[2], manager=7), dict(PORT[2], as_of='12/20/2026'),
                    dict(PORT[2], name='')):
            with self.assertRaises(ValueError, msg=bad):
                page(port=[bad])

    def test_empty_portfolio_drops_the_section(self):
        got = page(port=[])
        self.assertEqual((got['portfolio'], got['sections']), ([], ['know', 'colleagues', 'recent_deals']))

    def test_reads_the_firm_list_rows_as_they_are(self):
        text = ('company,investor,relationship manager\nOrbit Loom,Longshore Capital; Tidewater Ventures,\n'
                'Northwind Bio,Tidewater Ventures,Dana Whitfield\n')
        rows = import_firm_list(authorize=YES, work_allows=True, text=text, source=SRC, as_of='2026-12-20',
                                today=TODAY, seen_digests=())['rows']
        got = page(port=rows)['portfolio']
        self.assertEqual([(c['name'], c['label']) for c in got],
                         [('Northwind Bio', 'Dana Whitfield \u00b7 Boston office'), ('Orbit Loom', YOURS)])


class Colleagues(TestCase):
    def test_only_relationships_on_record(self):
        # Raj manages a company Tidewater backs. That shows under the portfolio, not here.
        self.assertEqual(names(page()['colleagues']), ['Dana Whitfield'])

    def test_most_recently_noted_first(self):
        raj = dict(TEAM[1], knows=[dict(investor_id=TIDE, investor='Tidewater Ventures', source='Raj said so',
                                        as_of='2026-12-01')])
        self.assertEqual(names(page(team=[TEAM[0], raj])['colleagues']), ['Raj Mehta', 'Dana Whitfield'])

    def test_none_drops_the_section(self):
        got = page(LONG)
        self.assertNotIn('colleagues', got['sections'])

    def test_bad_colleagues(self):
        knows = TEAM[0]['knows'][0]
        for bad in (dict(knows, source=''), dict(knows, as_of=None), dict(knows, as_of='October'),
                    dict(knows, as_of='2026-12-25')):
            with self.assertRaises(ValueError, msg=bad):
                page(team=[dict(TEAM[0], knows=[bad])])
        with self.assertRaises(ValueError):
            page(team=[dict(TEAM[0], knows=[knows, knows])])
        with self.assertRaises(ValueError):
            page(team=[TEAM[0], dict(TEAM[0], office='Denver office')])

    def test_matches_who_knows_in_colleagues(self):
        same = colleagues.who_knows(authorize=YES, read_colleagues=lambda: list(TEAM), read_portfolio=lambda: list(PORT),
                                    investor_id=TIDE)
        self.assertEqual(page()['colleagues'], same)

    def test_manager_label_matches_colleagues(self):
        theirs = colleagues.relationship_manager(authorize=YES, read_colleagues=lambda: list(TEAM),
                                                 read_portfolio=lambda: list(PORT), company='Northwind Bio')
        mine = page()['portfolio'][0]
        self.assertEqual((mine['id'], mine['label'], mine['manager']),
                         (theirs['id'], theirs['label'], theirs['manager']))


class RecentDeals(TestCase):
    def test_newest_first_and_same_day_by_id(self):
        rounds = [funding('f3', 'Cobalt Grid', '$25M Series B', TIDE, announced='2026-11-02'),
                  funding('f9', 'Summit Grid', '$9M seed', TIDE), funding('f1', 'Harbor Robotics', '$18M Series A', TIDE)]
        self.assertEqual(names(page(fundings=rounds)['recent_deals']), ['Harbor Robotics', 'Summit Grid', 'Cobalt Grid'])

    def test_older_rounds_are_counted_not_shown(self):
        edge = funding('f3', 'Cobalt Grid', '$25M Series B', TIDE, announced='2026-06-27')   # 180 days ago
        old = funding('f4', 'Quarry Data', '$22M Series A', TIDE, announced='2026-06-26')    # 181 days ago
        got = page(fundings=FUNDINGS + [edge, old])
        self.assertEqual((names(got['recent_deals']), got['older_deals']), (['Harbor Robotics', 'Cobalt Grid'], 1))
        self.assertEqual(RECENT_DAYS, 180)

    def test_at_most_five_and_the_rest_counted(self):
        rounds = [funding('f%d' % n, 'Company %d' % n, '$1M seed', TIDE, announced='2026-12-%02d' % n)
                  for n in range(1, 9)]
        got = page(fundings=rounds)
        self.assertEqual((len(got['recent_deals']), got['older_deals'], MAX_DEALS), (5, 3, 5))
        self.assertEqual(got['recent_deals'][0]['name'], 'Company 8')
        self.assertEqual(len(page(fundings=rounds, limit=2)['recent_deals']), 2)

    def test_none_says_so_plainly(self):
        got = page(fundings=[])
        self.assertEqual((got['recent_deals'], got['deals_note'], got['older_deals']),
                         ([], 'No deals on record in the last 180 days.', 0))
        self.assertIn('recent_deals', got['sections'])
        only_old = page(fundings=[funding('f4', 'Quarry Data', '$22M Series A', TIDE, announced='2025-01-10')])
        self.assertEqual((only_old['recent_deals'], only_old['older_deals']), ([], 1))
        self.assertIsNotNone(only_old['deals_note'])

    def test_a_new_fund_and_a_round_dated_ahead_are_left_out(self):
        fund = funding('f5', 'Tidewater Fund III', '$120M new fund', TIDE, kind='fund')
        ahead = funding('f6', 'Early Bird', '$3M seed', TIDE, announced='2026-12-25')
        got = page(fundings=FUNDINGS + [fund, ahead])
        self.assertEqual((names(got['recent_deals']), got['older_deals']), (['Harbor Robotics'], 0))

    def test_a_round_with_no_investors_listed_is_not_this_investors(self):
        bare = dict(id='f7', company_id='x', name='No Names Inc', round='$2M seed', announced=TODAY, source='Wire')
        self.assertEqual(names(page(fundings=[bare])['recent_deals']), [])

    def test_role_defaults_to_participant(self):
        row = dict(FUNDINGS[0], investors=[dict(id=TIDE, name='Tidewater Ventures')])
        deal = page(fundings=[row])['recent_deals'][0]
        self.assertEqual((deal['role'], deal['lead']), ('participant', False))

    def test_bad_fundings(self):
        first = FUNDINGS[0]
        for bad in ([first, dict(first)],                                                      # one id twice
                    [dict(first, announced='today')], [dict(first, announced=None)],
                    [dict(first, investors=[dict(id=TIDE, role='owner')])],
                    [dict(first, investors=backers(TIDE) + backers(TIDE))]):
            with self.assertRaises(ValueError):
                page(fundings=bad)


class WorkOnly(TestCase):
    def test_a_record_marked_personal_is_refused_wherever_it_is(self):
        mark = dict(side='personal')
        cases = (dict(firms={TIDE: dict(FIRMS[TIDE], **mark)}),
                 dict(contacts=[dict(CONTACTS[1], **mark)]),
                 dict(contacts=[dict(CONTACTS[0], **mark)]),          # even one about another investor
                 dict(team=[dict(TEAM[0], **mark)]),
                 dict(team=[dict(TEAM[0], knows=[dict(TEAM[0]['knows'][0], **mark)])]),
                 dict(port=[dict(PORT[0], **mark)]),
                 dict(fundings=[dict(FUNDINGS[1], **mark)]),
                 dict(fundings=[dict(FUNDINGS[0], investors=[dict(backers(TIDE)[0], **mark)])]))
        for bad in cases:
            with self.assertRaises(ValueError, msg=bad):
                page(**bad)

    def test_records_marked_work_are_accepted(self):
        mark = dict(side='work')
        got = page(firms={TIDE: dict(FIRMS[TIDE], **mark)}, contacts=[dict(c, **mark) for c in CONTACTS],
                   team=[dict(t, **mark) for t in TEAM], port=[dict(p, **mark) for p in PORT],
                   fundings=[dict(f, **mark) for f in FUNDINGS])
        self.assertEqual(got, page())

    def test_nothing_is_sent_and_nothing_personal_is_named(self):
        def flat(value):
            if isinstance(value, dict):
                for k, v in value.items():
                    yield k
                    yield from flat(v)
            elif isinstance(value, list):
                for v in value:
                    yield from flat(v)
            else:
                yield value
        for investor in FIRMS:
            seen = list(flat(page(investor)))
            for word in ('personal', 'caesar', 'sent', 'sends'):
                self.assertNotIn(word, seen)

    def test_readers_are_not_changed(self):
        import copy
        before = copy.deepcopy((FIRMS, CONTACTS, TEAM, PORT, FUNDINGS))
        for investor in FIRMS:
            page(investor)
        self.assertEqual(before, (FIRMS, CONTACTS, TEAM, PORT, FUNDINGS))


class SharedShapes(TestCase):
    def test_the_firm_list_key_is_the_same_in_every_copy(self):
        for name in ('Tidewater Ventures', 'Pine Street  Robotics, Inc.', 'ÉCOLE 42', 'a-b_c'):
            keys = {module._key(name), colleagues._key(name), portfolio_news._firm_key(name),
                    firm_list_import._key(name)}
            self.assertEqual(len(keys), 1, name)

    def test_the_contacts_and_fundings_also_feed_best_way_in(self):
        # the same contact, colleague and portfolio records rank the paths into a company this investor led
        paths = rank_paths(authorize=YES, company=dict(investors=FUNDINGS[0]['investors']), contacts=CONTACTS,
                           colleagues=TEAM, portfolio=PORT)
        self.assertEqual([(p['kind'], p['person']) for p in paths][:3],
                         [('own_contact', 'Devon Clarke'), ('own_contact', 'Maya Ortiz'),
                          ('colleague_knows', 'Dana Whitfield')])
        self.assertEqual({p['person'] for p in paths if p['investor'] == 'Tidewater Ventures' and p['confirmed']},
                         set(names(page()['know'])) | set(names(page()['colleagues'])))
