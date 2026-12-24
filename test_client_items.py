from unittest import TestCase
from client_items import client_items, open_actions, needs_you, complete, KINDS, VIEWS

YES = lambda: True
TODAY = '2026-01-05'
# Made-up data. Kestrel is a portfolio client with a letter of credit request and a new loan in the pipeline.
ITEMS = [
    dict(id='i1', company_id='kestrel', kind='request', title='Letter of credit', move='you'),
    dict(id='i2', company_id='kestrel', kind='deal', title='New equipment loan', move='them', stage='diligence_list_sent'),
    dict(id='i3', company_id='kestrel', kind='quarterly_call', title='Quarterly call', move='done'),
    dict(id='i4', company_id='orbit', kind='deal', title='Growth loan', move='you', stage='data_room_review'),
    dict(id='i5', company_id='vela', kind='investor_check_in', title='Investor check-in', move='you'),
]
ACTIONS = [
    dict(id='a1', item_id='i1', company_id='kestrel', title='Collect their signed form', due='2026-01-05', done_at=None),
    dict(id='a2', item_id='i2', company_id='kestrel', title='Chase the diligence list', due='2026-01-09', done_at=None),
    dict(id='a3', item_id='i4', company_id='orbit', title='Review the data room', due='2026-01-02', done_at=None),
    dict(id='a4', item_id='i5', company_id='vela', title='Call the lead investor', due=None, done_at=None),
    dict(id='a5', item_id='i1', company_id='kestrel', title='Send the blank form', due='2025-12-20', done_at='2025-12-21T10:00'),
]


def view(company_id='kestrel', items=ITEMS, actions=ACTIONS):
    return client_items(authorize=YES, read_items=lambda: list(items), read_actions=lambda: list(actions), company_id=company_id)


def shown(v, key=None, items=ITEMS, actions=ACTIONS, today=TODAY):
    return [a['id'] for a in open_actions(authorize=YES, read_items=lambda: list(items), read_actions=lambda: list(actions),
                                          view=v, key=key, today=today)]


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                client_items(authorize=lambda: answer, read_items=reader, read_actions=reader, company_id='kestrel')
            with self.assertRaises(PermissionError):
                open_actions(authorize=lambda: answer, read_items=reader, read_actions=reader, view='act')
            with self.assertRaises(PermissionError):
                needs_you(authorize=lambda: answer, read_items=reader)
        self.assertEqual(calls, [])


class Client(TestCase):
    def test_several_open_items_your_move_first(self):
        v = view()
        self.assertEqual(v['items'], [
            dict(id='i1', kind='request', title='Letter of credit', stage=None, move='you', actions=['a1']),
            dict(id='i2', kind='deal', title='New equipment loan', stage='diligence_list_sent', move='them', actions=['a2']),
        ])
        self.assertEqual((v['company_id'], v['needs_you'], v['in_pipeline'], v['possible_duplicates']), ('kestrel', 1, True, []))

    def test_company_and_deal_are_separate_records(self):
        # The portfolio client is also in the pipeline; a client with no deal is not.
        self.assertTrue(view('kestrel')['in_pipeline'])
        self.assertFalse(view('vela')['in_pipeline'])
        closed = [dict(ITEMS[1], move='done')] + ITEMS[:1]
        self.assertFalse(view(items=closed, actions=ACTIONS[:1])['in_pipeline'])

    def test_done_item_shows_only_while_an_action_is_open(self):
        self.assertNotIn('i3', [i['id'] for i in view()['items']])
        late = ACTIONS + [dict(id='a6', item_id='i3', company_id='kestrel', title='Send the recap', due=None, done_at=None)]
        v = view(actions=late)
        self.assertEqual(v['items'][-1], dict(id='i3', kind='quarterly_call', title='Quarterly call', stage=None, move='done', actions=['a6']))

    def test_other_clients_are_not_shown(self):
        ids = {a for i in view()['items'] for a in i['actions']}
        self.assertEqual(ids, {'a1', 'a2'})
        self.assertEqual(view('nobody')['items'], [])

    def test_same_action_written_twice_is_shown_once_and_reported(self):
        twice = ACTIONS + [dict(id='a9', item_id='i1', company_id='kestrel', title='collect their signed form.', due=None, done_at=None)]
        v = view(actions=twice)
        self.assertEqual((v['items'][0]['actions'], v['possible_duplicates']), (['a1'], [['a1', 'a9']]))
        self.assertEqual(view('orbit', actions=twice)['possible_duplicates'], [])
        self.assertNotIn('a9', shown('act', actions=twice))

    def test_same_words_on_another_item_is_a_different_action(self):
        other = ACTIONS + [dict(id='a9', item_id='i2', company_id='kestrel', title='Collect their signed form', due=None, done_at=None)]
        self.assertEqual(view(actions=other)['possible_duplicates'], [])

    def test_bad_records(self):
        with self.assertRaises(ValueError): view(items=ITEMS + [dict(ITEMS[0])])
        with self.assertRaises(ValueError): view(actions=ACTIONS + [dict(ACTIONS[0])])
        with self.assertRaises(ValueError): view(items=[dict(ITEMS[0], kind='favor')], actions=[])
        with self.assertRaises(ValueError): view(items=[dict(ITEMS[0], move='stalled')], actions=[])
        with self.assertRaises(ValueError): view(actions=[dict(ACTIONS[0], item_id='gone')])
        with self.assertRaises(ValueError): view(actions=[dict(ACTIONS[0], company_id='orbit')])


class OneRecord(TestCase):
    def test_each_view(self):
        self.assertEqual(shown('act'), ['a3', 'a1', 'a2', 'a4'])  # soonest first, no date last
        self.assertEqual(shown('home'), ['a3', 'a1'])             # due today or overdue
        self.assertEqual(shown('pipeline'), ['a3', 'a2'])
        self.assertEqual(shown('portfolio'), ['a1', 'a4'])
        self.assertEqual(shown('item', 'i1'), ['a1'])
        self.assertEqual(shown('company', 'kestrel'), ['a1', 'a2'])
        self.assertEqual(set(VIEWS), {'home', 'act', 'pipeline', 'portfolio', 'item', 'company'})

    def test_every_view_shows_the_same_record(self):
        everywhere = {'a1': [('act', None), ('home', None), ('portfolio', None), ('item', 'i1'), ('company', 'kestrel')]}
        act = {a['id']: a for a in open_actions(authorize=YES, read_items=lambda: ITEMS, read_actions=lambda: ACTIONS, view='act')}
        for v, key in everywhere['a1']:
            rows = open_actions(authorize=YES, read_items=lambda: ITEMS, read_actions=lambda: ACTIONS, view=v, key=key, today=TODAY)
            self.assertIs(next(a for a in rows if a['id'] == 'a1'), ACTIONS[0])
        self.assertIs(act['a1'], ACTIONS[0])

    def test_pipeline_and_portfolio_split_act_exactly(self):
        self.assertEqual(sorted(shown('pipeline') + shown('portfolio')), sorted(shown('act')))
        self.assertEqual(set(shown('pipeline')) & set(shown('portfolio')), set())

    def test_completing_once_completes_everywhere(self):
        change = complete(ACTIONS, 'a1', at='2026-01-05T14:30')
        self.assertEqual(change, dict(id='a1', done_at='2026-01-05T14:30'))
        after = [dict(a, done_at=change['done_at']) if a['id'] == change['id'] else a for a in ACTIONS]
        for v, key in (('act', None), ('home', None), ('pipeline', None), ('portfolio', None), ('item', 'i1'), ('company', 'kestrel')):
            self.assertNotIn('a1', shown(v, key, actions=after), v)
        self.assertEqual(view(actions=after)['items'][0]['actions'], [])
        self.assertEqual(shown('act', actions=after), ['a3', 'a2', 'a4'])  # nothing else moved

    def test_complete_does_not_write(self):
        before = [dict(a) for a in ACTIONS]
        complete(ACTIONS, 'a1', at='2026-01-05T14:30')
        self.assertEqual(ACTIONS, before)

    def test_completing_twice_changes_nothing(self):
        self.assertIsNone(complete(ACTIONS, 'a5', at='2026-01-05T14:30'))

    def test_complete_bad_input(self):
        with self.assertRaises(ValueError): complete(ACTIONS, 'nope', at='2026-01-05T14:30')
        with self.assertRaises(ValueError): complete(ACTIONS + [dict(ACTIONS[0])], 'a1', at='2026-01-05T14:30')
        for bad in ('', None, 5):
            with self.assertRaises(ValueError): complete(ACTIONS, 'a1', at=bad)

    def test_view_input(self):
        with self.assertRaises(ValueError): shown('inbox')
        with self.assertRaises(ValueError): shown('item')
        with self.assertRaises(ValueError): shown('company')
        for bad in (None, 'today', '2026-1-5', 20260105):
            with self.assertRaises(ValueError): shown('home', today=bad)
        self.assertEqual(shown('act', today=None), ['a3', 'a1', 'a2', 'a4'])

    def test_done_actions_never_show(self):
        for v, key in (('act', None), ('home', None), ('portfolio', None), ('item', 'i1'), ('company', 'kestrel')):
            self.assertNotIn('a5', shown(v, key))


class Needs(TestCase):
    def test_counts_items_waiting_on_taylor(self):
        self.assertEqual(needs_you(authorize=YES, read_items=lambda: ITEMS), 3)
        two = ITEMS + [dict(id='i9', company_id='kestrel', kind='deal', title='Second loan', move='you')]
        self.assertEqual(needs_you(authorize=YES, read_items=lambda: two), 4)  # one client, two things to move
        self.assertEqual(needs_you(authorize=YES, read_items=lambda: []), 0)
        with self.assertRaises(ValueError): needs_you(authorize=YES, read_items=lambda: [dict(ITEMS[0], move='maybe')])

    def test_kinds(self):
        self.assertEqual(KINDS, ('deal', 'request', 'quarterly_call', 'investor_check_in'))
