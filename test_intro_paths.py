from unittest import TestCase
from intro_paths import rank_paths

CO = dict(investors=[dict(id='tide', name='Tidewater Ventures', role='lead'), dict(id='long', name='Longshore Capital', role='participant')])
MINE = [dict(name='Maya Example', investor_id='long', last_contact='2026-06-03', source='your records'),
        dict(name='Devon Example', investor_id='tide', last_contact='2026-09-12', source='your records')]
TEAM = [dict(name='Dana Example', office='Boston', knows=[dict(investor_id='tide', source='your note', as_of='2026-10-14')]),
        dict(name='Raj Example', office='Seattle', knows=[])]
PORT = [dict(name='Marlow Systems', investor_id='tide', manager='Dana Example', source='firm list', as_of='2026-12-20'),
        dict(name='Cascade Aerospace', investor_id='long', manager='Raj Example', source='firm list', as_of='2026-12-20'),
        dict(name='Kestrel Optics', investor_id='long', manager=None, source='firm list', as_of='2026-12-20')]
ok = lambda: True


class Paths(TestCase):
    def run_it(self, **kw):
        args = dict(authorize=ok, company=CO, contacts=MINE, colleagues=TEAM, portfolio=PORT); args.update(kw)
        return rank_paths(**args)

    def test_order_confirmed_first_lead_first(self):
        r = self.run_it()
        self.assertEqual([(x['kind'], x['person']) for x in r], [('own_contact', 'Devon Example'), ('own_contact', 'Maya Example'), ('colleague_knows', 'Dana Example'), ('shared_investor', 'Raj Example')])

    def test_shared_investor_is_only_possible(self):
        r = self.run_it(contacts=[], colleagues=[dict(name='Raj Example', office='Seattle', knows=[])])
        self.assertEqual(len(r), 2)
        self.assertTrue(all(x['confirmed'] is False and x['kind'] == 'shared_investor' for x in r))
        self.assertEqual(r[0]['via'], 'Marlow Systems')  # lead investor first

    def test_no_duplicate_possible_when_colleague_confirmed(self):
        self.assertEqual([x['kind'] for x in self.run_it() if x['person'] == 'Dana Example'], ['colleague_knows'])

    def test_own_client_is_not_a_path(self):
        self.assertFalse([x for x in self.run_it() if x['via'] == 'Kestrel Optics'])

    def test_every_path_has_source_and_date(self):
        for x in self.run_it():
            self.assertTrue(x['source']); self.assertRegex(x['as_of'], r'^\d{4}-\d\d-\d\d$')

    def test_none(self):
        self.assertEqual(self.run_it(contacts=[], colleagues=[], portfolio=[]), [])

    def test_owner_and_dates(self):
        with self.assertRaises(PermissionError): self.run_it(authorize=lambda: False)
        with self.assertRaises(ValueError): self.run_it(contacts=[dict(MINE[0], last_contact='June 3')])
