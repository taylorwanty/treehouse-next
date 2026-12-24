from unittest import TestCase
import colleagues
from colleagues import (colleague_list, colleague_page, relationship_manager, who_knows,
                        NOTE, NONE_NOTED, NO_NOTES, YOURS)

YES = lambda: True
SRC = 'Firm portfolio list, exported by Taylor'

# The prototype's made-up colleagues and portfolio.
TEAM = [
    dict(name='Dana Whitfield', office='Boston office',
         knows=[dict(investor_id='tidewater', investor='Tidewater Capital', source='Taylor\u2019s note',
                     as_of='2026-10-14')],
         notes=[dict(id='n1', on='2026-10-14', text='Told you in October that she knows the Tidewater partners well.')]),
    dict(name='Raj Mehta', office='Seattle office', knows=[], notes=[]),
]
PORT = [
    dict(name='Kestrel Labs', manager=None, source=SRC, as_of='2026-12-24'),
    dict(name='Northwind Bio', manager='Dana Whitfield', source=SRC, as_of='2026-12-24'),
    dict(name='Alder Systems', manager='Dana Whitfield', source=SRC, as_of='2026-12-24'),
    dict(name='Pine Street Robotics', manager='Raj Mehta', source=SRC, as_of='2026-12-24'),
]


def run(fn, team=TEAM, port=PORT, **more):
    return fn(authorize=YES, read_colleagues=lambda: list(team), read_portfolio=lambda: list(port), **more)


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            for fn, more in ((colleague_list, {}), (colleague_page, dict(colleague_id='raj-mehta')),
                             (relationship_manager, dict(company='Kestrel Labs')),
                             (who_knows, dict(investor_id='tidewater'))):
                with self.assertRaises(PermissionError):
                    fn(authorize=no, read_colleagues=reader, read_portfolio=reader, **more)
        self.assertEqual(calls, [])

    def test_work_records_only(self):
        for side in ('personal', None, 'all'):
            with self.assertRaises(ValueError): run(colleague_list, team=TEAM + [dict(name='Mom', side=side)])
            with self.assertRaises(ValueError):
                run(colleague_list, port=PORT + [dict(name='Family trust', manager=None, side=side)])
        self.assertEqual(len(run(colleague_list, team=[dict(TEAM[1], side='work')])['colleagues']), 2)

    def test_bad_input(self):
        with self.assertRaises(ValueError): run(colleague_list, team=TEAM + [dict(name='dana  whitfield')])
        with self.assertRaises(ValueError): run(colleague_list, team=[dict(name='  ')])
        with self.assertRaises(ValueError): run(colleague_list, team=[dict(name=None)])
        with self.assertRaises(ValueError): run(colleague_list, port=[dict(name='', manager=None)])
        with self.assertRaises(ValueError):
            run(colleague_list, port=[dict(name='A', manager=None, as_of='Dec 24')])
        dup = dict(TEAM[0], notes=TEAM[0]['notes'] * 2)
        with self.assertRaises(ValueError): run(colleague_list, team=[dup])
        with self.assertRaises(ValueError):
            run(colleague_list, team=[dict(name='A', notes=[dict(id='n', on='October', text='x')])])


class List(TestCase):
    def test_the_prototypes_two_colleagues(self):
        r = run(colleague_list)
        self.assertEqual(r['colleagues'], [
            dict(id='dana-whitfield', name='Dana Whitfield', office='Boston office', companies=2, knows=1, notes=1),
            dict(id='raj-mehta', name='Raj Mehta', office='Seattle office', companies=1, knows=0, notes=0)])
        self.assertEqual((r['yours'], r['note']), (1, NOTE))

    def test_a_manager_who_is_only_a_name_on_the_firm_list_still_gets_a_page(self):
        port = PORT + [dict(name='Cobalt Health', manager='Lena Ortiz', source=SRC, as_of='2026-12-24')]
        r = run(colleague_list, port=port)
        self.assertEqual(r['colleagues'][1], dict(id='lena-ortiz', name='Lena Ortiz', office=None, companies=1,
                                                  knows=0, notes=0))
        page = run(colleague_page, port=port, colleague_id='lena-ortiz')
        self.assertEqual((page['office'], page['label']), (None, 'Lena Ortiz'))  # office is not guessed
        self.assertEqual([c['name'] for c in page['companies']], ['Cobalt Health'])

    def test_a_colleague_with_no_companies_is_kept(self):
        r = run(colleague_list, port=[])
        self.assertEqual([(c['id'], c['companies']) for c in r['colleagues']],
                         [('dana-whitfield', 0), ('raj-mehta', 0)])
        self.assertEqual(r['yours'], 0)

    def test_manager_names_match_whatever_the_spacing_or_case(self):
        port = [dict(name='Northwind Bio', manager='dana  WHITFIELD', source=SRC, as_of='2026-12-24')]
        r = run(colleague_list, port=port)
        self.assertEqual([(c['name'], c['companies']) for c in r['colleagues']],
                         [('Dana Whitfield', 1), ('Raj Mehta', 0)])

    def test_nothing_yet(self):
        self.assertEqual(run(colleague_list, team=[], port=[]), dict(colleagues=[], yours=0, note=NOTE))


class Firm_list_lines(TestCase):
    def test_one_line_per_investor_counts_the_company_once(self):
        port = [dict(name='Northwind Bio', investor_id='tidewater', manager='Dana Whitfield', source=SRC,
                     as_of='2026-12-24'),
                dict(name='Northwind Bio', investor_id='longshore', manager='Dana Whitfield', source=SRC,
                     as_of='2026-12-24')]
        self.assertEqual(run(colleague_list, port=port)['colleagues'][0]['companies'], 1)

    def test_two_managers_for_one_company_is_refused(self):
        for other in ('Raj Mehta', None):
            port = [dict(name='Northwind Bio', manager='Dana Whitfield'), dict(name='northwind bio', manager=other)]
            with self.assertRaises(ValueError): run(colleague_list, port=port)


class Page(TestCase):
    def test_dana(self):
        r = run(colleague_page, colleague_id='dana-whitfield')
        self.assertEqual((r['id'], r['name'], r['office'], r['label']),
                         ('dana-whitfield', 'Dana Whitfield', 'Boston office', 'Dana Whitfield \u00b7 Boston office'))
        self.assertEqual(r['companies'], [dict(id='alder-systems', name='Alder Systems', source=SRC, as_of='2026-12-24'),
                                          dict(id='northwind-bio', name='Northwind Bio', source=SRC, as_of='2026-12-24')])
        self.assertEqual(r['knows'], [dict(investor_id='tidewater', investor='Tidewater Capital',
                                           source='Taylor\u2019s note', as_of='2026-10-14')])
        self.assertEqual((r['knows_note'], r['notes_note']), (None, None))
        self.assertEqual([n['id'] for n in r['notes']], ['n1'])

    def test_raj_has_nothing_noted_yet(self):
        r = run(colleague_page, colleague_id='raj-mehta')
        self.assertEqual((r['knows'], r['knows_note'], r['notes'], r['notes_note']),
                         ([], NONE_NOTED, [], NO_NOTES))
        self.assertEqual(r['add_more'], 'Add more by telling Punch.')
        self.assertEqual([c['name'] for c in r['companies']], ['Pine Street Robotics'])

    def test_taylors_own_companies_are_on_nobodys_page(self):
        for who in ('dana-whitfield', 'raj-mehta'):
            self.assertNotIn('Kestrel Labs', [c['name'] for c in run(colleague_page, colleague_id=who)['companies']])

    def test_notes_newest_first(self):
        notes = [dict(id='a', on='2026-10-14', text='one'), dict(id='c', on='2026-12-01', text='three'),
                 dict(id='b', on='2026-12-01', text='two')]
        r = run(colleague_page, team=[dict(TEAM[1], notes=notes)], colleague_id='raj-mehta')
        self.assertEqual([n['id'] for n in r['notes']], ['b', 'c', 'a'])
        self.assertEqual(r['notes'][2], dict(id='a', on='2026-10-14', text='one'))

    def test_unknown_colleague(self):
        with self.assertRaises(LookupError): run(colleague_page, colleague_id='nobody')
        with self.assertRaises(LookupError): run(colleague_page, colleague_id='Dana Whitfield')

    def test_knowing_an_investor_needs_a_source_and_a_date(self):
        for knows in (dict(investor_id='tidewater', as_of='2026-10-14'),
                      dict(investor_id='tidewater', source='', as_of='2026-10-14'),
                      dict(investor_id='tidewater', source='note', as_of='October'),
                      dict(investor_id='tidewater', source='note')):
            with self.assertRaises(ValueError):
                run(colleague_page, team=[dict(TEAM[1], knows=[knows])], colleague_id='raj-mehta')
        twice = TEAM[0]['knows'] * 2
        with self.assertRaises(ValueError): run(colleague_list, team=[dict(TEAM[0], knows=twice)])


class Manager(TestCase):
    def test_yours(self):
        self.assertEqual(run(relationship_manager, company='Kestrel Labs'),
                         dict(id='kestrel-labs', name='Kestrel Labs', yours=True, label=YOURS, manager=None,
                              source=SRC, as_of='2026-12-24'))

    def test_a_colleagues_company_names_the_manager_and_office(self):
        r = run(relationship_manager, company='northwind bio')
        self.assertEqual((r['yours'], r['label']), (False, 'Dana Whitfield \u00b7 Boston office'))
        self.assertEqual(r['manager'], dict(id='dana-whitfield', name='Dana Whitfield', office='Boston office'))
        self.assertEqual(run(colleague_page, colleague_id=r['manager']['id'])['name'], 'Dana Whitfield')

    def test_every_portfolio_company_says_whose_it_is(self):
        for row in PORT:
            r = run(relationship_manager, company=row['name'])
            self.assertEqual(r['yours'], row['manager'] is None)
            self.assertTrue(r['label'])

    def test_not_in_the_list(self):
        with self.assertRaises(LookupError): run(relationship_manager, company='Harbor Robotics')
        with self.assertRaises(ValueError): run(relationship_manager, company='')


class Knows(TestCase):
    def test_colleagues_who_know_an_investor(self):
        self.assertEqual(run(who_knows, investor_id='tidewater'),
                         [dict(id='dana-whitfield', name='Dana Whitfield', office='Boston office',
                               source='Taylor\u2019s note', as_of='2026-10-14')])
        self.assertEqual(run(who_knows, investor_id='longshore'), [])

    def test_sharing_an_investor_is_not_knowing_them(self):
        port = [dict(name='Pine Street Robotics', investor_id='tidewater', manager='Raj Mehta', source=SRC,
                     as_of='2026-12-24')]
        self.assertEqual([r['id'] for r in run(who_knows, port=port, investor_id='tidewater')], ['dana-whitfield'])

    def test_most_recently_noted_first(self):
        team = TEAM[:1] + [dict(TEAM[1], knows=[dict(investor_id='tidewater', source='Taylor\u2019s note',
                                                     as_of='2026-12-01')])]
        self.assertEqual([r['id'] for r in run(who_knows, team=team, investor_id='tidewater')],
                         ['raj-mehta', 'dana-whitfield'])


class Reads_only(TestCase):
    def test_readers_records_are_not_changed(self):
        import copy
        team, port = copy.deepcopy(TEAM), copy.deepcopy(PORT)
        run(colleague_page, team=team, port=port, colleague_id='dana-whitfield')
        run(colleague_list, team=team, port=port)
        self.assertEqual((team, port), (TEAM, PORT))

    def test_no_file_or_network_access(self):
        with open(colleagues.__file__) as f:
            source = f.read()
        imports = [l for l in source.split('\n') if l.startswith(('import ', 'from '))]
        self.assertEqual(imports, ['import re', 'from datetime import date'])
        self.assertNotIn('open(', source)
