from unittest import TestCase
from tools.firm_list_import import import_firm_list, MAX_ROWS, MAX_BYTES, REASONS
from intro_paths import rank_paths

YES = lambda: True
TODAY = '2026-01-05'
# Made-up names only.
FILE = ('Company,Investor,Relationship Manager\n'
        'Marlow Systems,Tidewater Ventures,Dana Example\n'
        'Cascade Aerospace,Longshore Capital; Tidewater Ventures,Raj Example\n'
        'Kestrel Optics,Longshore Capital,\n')


def run(text=FILE, **more):
    args = dict(authorize=YES, work_allows=True, text=text, source='Firm list, exported by Taylor',
                as_of='2026-01-02', today=TODAY)
    args.update(more)
    return import_firm_list(**args)


class Gates(TestCase):
    def test_owner_required(self):
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError): run(authorize=lambda: answer)

    def test_refused_until_taylor_confirms_work_allows_it(self):
        for answer in (False, None, 'yes', 1):
            with self.assertRaises(PermissionError): run(work_allows=answer)

    def test_owner_checked_before_the_work_gate(self):
        calls = []
        with self.assertRaises(PermissionError): run(authorize=lambda: calls.append(1), work_allows=False)
        self.assertEqual(calls, [1])

    def test_result_is_a_proposal_held_by_punch(self):
        r = run()
        self.assertEqual((r['held_by'], r['needs_confirmation']), ('punch', True))


class NamesOnly(TestCase):
    def test_any_other_column_refuses_the_whole_file(self):
        for extra in ('Loan amount', 'Notes', 'Office', 'Email', ''):
            text = 'Company,Investor,Relationship Manager,%s\nMarlow Systems,Tidewater Ventures,Dana Example,x\n' % extra
            with self.assertRaises(ValueError, msg=extra): run(text)

    def test_needs_each_column_once(self):
        with self.assertRaises(ValueError): run('Company,Investor\nMarlow Systems,Tidewater Ventures\n')
        with self.assertRaises(ValueError): run('Company,Investor,Investors,Manager\na,b,c,d\n')
        with self.assertRaises(ValueError): run('Company,Company,Investor,RM\na,b,c,d\n')

    def test_headings_in_any_order_and_spelling(self):
        r = run('\ufeffRM , investors,PORTFOLIO COMPANY\nDana Example,Tidewater Ventures,Marlow Systems\n')
        self.assertEqual([(x['name'], x['investor'], x['manager']) for x in r['rows']],
                         [('Marlow Systems', 'Tidewater Ventures', 'Dana Example')])

    def test_cells_that_are_not_names_are_skipped_without_their_contents(self):
        text = ('Company,Investor,Relationship Manager\n'
                'Marlow Systems,Tidewater Ventures,dana@example.com\n'
                'Cascade Aerospace,$4000000 facility,Raj Example\n'
                '=HYPERLINK("x"),Longshore Capital,Raj Example\n'
                'Kestrel Optics,see https://example.com,Raj Example\n'
                '12345,Longshore Capital,Raj Example\n'
                '%s,Longshore Capital,Raj Example\n'
                ',Longshore Capital,Raj Example\n'
                'Too,Many,Cells,Here\n'
                'Few\n'
                '3M Example,Fund 7 Partners,Raj Example\n') % ('A' * 121)
        r = run(text)
        self.assertEqual(r['skipped'], [dict(line=2, reason='not_a_name'), dict(line=3, reason='not_a_name'),
                                        dict(line=4, reason='not_a_name'), dict(line=5, reason='not_a_name'),
                                        dict(line=6, reason='not_a_name'), dict(line=7, reason='too_long'),
                                        dict(line=8, reason='no_company'), dict(line=9, reason='wrong_cell_count'),
                                        dict(line=10, reason='wrong_cell_count')])
        self.assertTrue(all(set(s) == {'line', 'reason'} and s['reason'] in REASONS for s in r['skipped']))
        self.assertEqual([x['name'] for x in r['rows']], ['3M Example'])


class Rows(TestCase):
    def test_one_row_per_company_and_investor_with_source_and_date(self):
        r = run()
        self.assertEqual([(x['name'], x['investor'], x['investor_id'], x['manager'], x['line']) for x in r['rows']],
                         [('Marlow Systems', 'Tidewater Ventures', 'tidewater-ventures', 'Dana Example', 2),
                          ('Cascade Aerospace', 'Longshore Capital', 'longshore-capital', 'Raj Example', 3),
                          ('Cascade Aerospace', 'Tidewater Ventures', 'tidewater-ventures', 'Raj Example', 3),
                          ('Kestrel Optics', 'Longshore Capital', 'longshore-capital', None, 4)])
        self.assertTrue(all((x['source'], x['as_of']) == ('Firm list, exported by Taylor', '2026-01-02') for x in r['rows']))
        self.assertEqual((r['companies'], r['investors'], r['managers']), (3, 2, ['Dana Example', 'Raj Example']))
        self.assertEqual((r['source'], r['as_of'], r['skipped'], r['conflicts']),
                         ('Firm list, exported by Taylor', '2026-01-02', [], []))

    def test_repeats_merged_ignoring_case_and_spacing(self):
        r = run('Company,Investor,Manager\nMarlow Systems,Tidewater Ventures,Dana Example\n'
                'marlow  systems, TIDEWATER ventures ,dana example\nMarlow Systems,Longshore Capital,\n')
        self.assertEqual([(x['name'], x['investor'], x['manager']) for x in r['rows']],
                         [('Marlow Systems', 'Tidewater Ventures', 'Dana Example'),
                          ('Marlow Systems', 'Longshore Capital', 'Dana Example')])
        self.assertEqual((r['companies'], r['conflicts']), (1, []))

    def test_company_with_no_investor_listed(self):
        r = run('Company,Investor,Manager\nMarlow Systems,,Dana Example\nKestrel Optics,,\nKestrel Optics,Longshore Capital,\n')
        self.assertEqual([(x['name'], x['investor'], x['investor_id']) for x in r['rows']],
                         [('Marlow Systems', None, None), ('Kestrel Optics', 'Longshore Capital', 'longshore-capital')])

    def test_two_managers_on_file_is_a_conflict_and_neither_is_kept(self):
        r = run('Company,Investor,Manager\nMarlow Systems,Tidewater Ventures,Dana Example\n'
                'Marlow Systems,Longshore Capital,Raj Example\nKestrel Optics,Longshore Capital,Raj Example\n')
        self.assertEqual(r['conflicts'], [dict(name='Marlow Systems', managers=['Dana Example', 'Raj Example'])])
        # Changed by the break-it review, Dec 24: the company's lines used to be handed on with no manager,
        # which everything downstream reads as "Taylor's own". They are now left out until it is settled.
        self.assertEqual([(x['name'], x['manager']) for x in r['rows']], [('Kestrel Optics', 'Raj Example')])
        self.assertEqual(r['managers'], ['Raj Example'])

    def test_quoted_names_with_commas_and_blank_lines(self):
        r = run('Company,Investor,Manager\n\n"Marlow Systems, Inc.","Tidewater Ventures",Dana Example\n\n\n')
        self.assertEqual([(x['name'], x['line']) for x in r['rows']], [('Marlow Systems, Inc.', 3)])

    def test_rows_fit_intro_paths(self):
        r = run()
        company = dict(investors=[dict(id='tidewater-ventures', name='Tidewater Ventures', role='lead')])
        paths = rank_paths(authorize=YES, company=company, contacts=[], colleagues=[], portfolio=r['rows'])
        self.assertEqual({(p['kind'], p['confirmed'], p['person']) for p in paths},
                         {('shared_investor', False, 'Dana Example'), ('shared_investor', False, 'Raj Example')})
        self.assertTrue(all(p['source'] == 'Firm list, exported by Taylor' and p['as_of'] == '2026-01-02' for p in paths))


class OneTime(TestCase):
    def test_same_file_not_imported_twice(self):
        first = run()
        self.assertEqual(len(first['digest']), 64)
        with self.assertRaises(ValueError): run(seen_digests=[first['digest']])
        self.assertEqual(run(FILE + 'Orbit Loom,Longshore Capital,\n', seen_digests=[first['digest']])['companies'], 4)

    def test_source_and_date_required(self):
        for bad in (dict(source=''), dict(source='  '), dict(source=None), dict(as_of='Jan 2'),
                    dict(as_of='2026-01-06'), dict(today='now')):
            with self.assertRaises(ValueError, msg=bad): run(**bad)

    def test_bad_files(self):
        for bad in ('', '\n\n', None, b'Company', 'Company,Investor,Manager\nA\0B,C,D\n'):
            with self.assertRaises(ValueError, msg=repr(bad)[:20]): run(bad)
        self.assertEqual(run('Company,Investor,Manager\n')['rows'], [])
        with self.assertRaises(ValueError): run('Company,Investor,Manager\n' + 'Marlow Systems,,\n' * (MAX_ROWS + 1))
        with self.assertRaises(ValueError): run('Company,Investor,Manager\n' + 'x' * MAX_BYTES)
