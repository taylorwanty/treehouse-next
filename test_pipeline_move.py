from unittest import TestCase

import client_items
import deal_stage
from pipeline_move import move_state, propose_move, confirm_move, FIRST_STAGE, BUTTONS, STATES, TITLE

YES = lambda: True
TODAY = '2026-12-24'
# Made-up data, the prototype's names. Harbor is a funded company with nothing open. Vela has a deal
# open. He passed on Lattice. Tern's first deal closed. Kestrel is a client with a request, no deal.
HARBOR = dict(company_id='harbor', name='Harbor Robotics')
ITEMS = [
    dict(id='i1', company_id='vela', kind='deal', title='Venture loan', move='them', stage='diligence_list_sent'),
    dict(id='i2', company_id='lattice', kind='deal', title='Venture loan', move='passed', stage='intro_call'),
    dict(id='i3', company_id='tern', kind='deal', title='Venture loan', move='done', stage='closed'),
    dict(id='i4', company_id='kestrel', kind='request', title='Letter of credit', move='you'),
    dict(id='i5', company_id='orbit', kind='deal', title='Growth loan', move='stalled', stage='data_room_review'),
]


def state(company_id, items=ITEMS):
    return move_state(authorize=YES, read_items=lambda: list(items), company_id=company_id)


def propose(company=HARBOR, items=ITEMS, **more):
    return propose_move(authorize=YES, read_items=lambda: list(items), company=company, today=TODAY, **more)


def confirm(proposal, items=ITEMS, confirmed=True, today=TODAY):
    return confirm_move(authorize=YES, read_items=lambda: list(items), proposal=proposal, confirmed=confirmed,
                        today=today)


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                move_state(authorize=lambda: answer, read_items=reader, company_id='harbor')
            with self.assertRaises(PermissionError):
                propose_move(authorize=lambda: answer, read_items=reader, company=HARBOR, today=TODAY)
            with self.assertRaises(PermissionError):
                confirm_move(authorize=lambda: answer, read_items=reader, proposal=propose(), confirmed=True,
                             today=TODAY)
        self.assertEqual(calls, [])


class Button(TestCase):
    def test_a_company_with_nothing_open_can_be_moved(self):
        self.assertEqual(state('harbor'), dict(company_id='harbor', state='none', label='Move to pipeline',
                                               deal=None, can_propose=True, needs_his_say=False))

    def test_a_company_with_an_open_deal_says_in_pipeline_and_names_the_deal(self):
        got = state('vela')
        self.assertEqual((got['state'], got['label'], got['deal'], got['can_propose']),
                         ('open', 'In pipeline', 'i1', False))

    def test_a_stalled_deal_is_still_open(self):
        self.assertEqual((state('orbit')['state'], state('orbit')['deal']), ('open', 'i5'))

    def test_a_company_he_passed_on_needs_his_say(self):
        got = state('lattice')
        self.assertEqual((got['state'], got['deal'], got['can_propose'], got['needs_his_say']),
                         ('passed', None, True, True))

    def test_a_closed_deal_or_a_request_does_not_count_as_in_the_pipeline(self):
        self.assertEqual(state('tern')['state'], 'none')
        self.assertEqual(state('kestrel')['state'], 'none')

    def test_an_open_deal_wins_over_an_older_pass(self):
        items = ITEMS + [dict(id='i9', company_id='lattice', kind='deal', title='Second look', move='you',
                              stage='intro_call')]
        self.assertEqual((state('lattice', items)['state'], state('lattice', items)['deal']), ('open', 'i9'))

    def test_every_state_has_a_label(self):
        self.assertEqual(tuple(BUTTONS), STATES)


class Propose(TestCase):
    def test_one_new_deal_at_the_first_stage_waiting_for_taylor(self):
        self.assertEqual(propose(), dict(
            company_id='harbor', name='Harbor Robotics', move='to_pipeline', stage='intro_call',
            label='Move Harbor Robotics to pipeline', again=False, proposed_on=TODAY, needs_confirmation=True))

    def test_the_first_stage_is_deal_stages_first(self):
        self.assertEqual(FIRST_STAGE, deal_stage.STAGES[0])
        self.assertEqual(deal_stage.whose_move(FIRST_STAGE), 'you')

    def test_a_company_already_in_the_pipeline_is_not_proposed_even_if_asked_again(self):
        vela = dict(company_id='vela', name='Vela Thermal')
        self.assertIsNone(propose(vela))
        self.assertIsNone(propose(vela, again=True))
        self.assertIsNone(propose(dict(company_id='orbit', name='Orbit Labs')))

    def test_a_company_he_passed_on_is_proposed_only_with_his_say(self):
        lattice = dict(company_id='lattice', name='Lattice Bio')
        self.assertIsNone(propose(lattice))
        got = propose(lattice, again=True)
        self.assertEqual((got['again'], got['needs_confirmation'], got['stage']), (True, True, 'intro_call'))

    def test_his_say_is_true_and_nothing_else(self):
        for word in ('yes', 1, None, 'true'):
            with self.assertRaises(ValueError):
                propose(dict(company_id='lattice', name='Lattice Bio'), again=word)

    def test_a_client_whose_deal_closed_can_have_another(self):
        got = propose(dict(company_id='tern', name='Tern Logistics'))
        self.assertEqual((got['company_id'], got['again']), ('tern', False))

    def test_proposing_changes_nothing_it_was_given(self):
        items = [dict(i) for i in ITEMS]
        company = dict(HARBOR)
        propose(company, items)
        self.assertEqual((items, company), (ITEMS, HARBOR))

    def test_bad_input_is_refused(self):
        for company in (None, 'harbor', dict(name='Harbor Robotics'), dict(company_id='harbor'),
                        dict(company_id=' ', name='Harbor Robotics'), dict(company_id='harbor', name='')):
            with self.assertRaises(ValueError):
                propose(company)
        for today in ('2026-02-30', '24 Dec 2026', '2026-12-24T09:00', None):
            with self.assertRaises(ValueError):
                propose_move(authorize=YES, read_items=lambda: [], company=HARBOR, today=today)

    def test_bad_items_are_refused(self):
        with self.assertRaises(ValueError):
            propose(items=ITEMS + [dict(ITEMS[0])])  # the same id twice
        with self.assertRaises(ValueError):
            propose(items=[dict(ITEMS[0], move='later')])

    def test_personal_records_are_refused(self):
        with self.assertRaises(ValueError):
            propose(dict(HARBOR, side='personal'))
        with self.assertRaises(ValueError):
            propose(items=[dict(ITEMS[3], side='personal')])
        self.assertIsNotNone(propose(dict(HARBOR, side='work'), [dict(ITEMS[3], side='work')]))


class Confirm(TestCase):
    def test_nothing_is_handed_back_until_he_confirms(self):
        for word in (False, None, 'yes', 1):
            self.assertIsNone(confirm(propose(), confirmed=word))

    def test_confirmed_hands_back_one_deal_for_the_caller_to_save(self):
        self.assertEqual(confirm(propose()), dict(
            company_id='harbor', kind='deal', title=TITLE, stage='intro_call', flag='active', move='you',
            opened_on=TODAY, added_by='you'))

    def test_the_date_is_the_day_he_confirmed(self):
        self.assertEqual(confirm(propose(), today='2026-12-26')['opened_on'], '2026-12-26')

    def test_a_second_tap_after_the_save_creates_nothing(self):
        proposal = propose()
        deal = dict(confirm(proposal), id='i10')
        self.assertIsNone(confirm(proposal, ITEMS + [deal]))
        self.assertIsNone(propose(items=ITEMS + [deal]))
        self.assertEqual(state('harbor', ITEMS + [deal])['deal'], 'i10')

    def test_a_pass_made_after_the_proposal_stops_it(self):
        passed = ITEMS + [dict(id='i11', company_id='harbor', kind='deal', title='Venture loan', move='passed',
                               stage='intro_call')]
        self.assertIsNone(confirm(propose(), passed))

    def test_a_company_he_passed_on_comes_back_when_he_said_so_and_confirmed(self):
        proposal = propose(dict(company_id='lattice', name='Lattice Bio'), again=True)
        self.assertEqual(confirm(proposal)['company_id'], 'lattice')

    def test_only_a_proposal_from_here_is_accepted(self):
        good = propose()
        stage_change = deal_stage.propose_stage('Sent the term sheet this morning', 'investor_call')
        for bad in (None, {}, stage_change, dict(good, needs_confirmation=False), dict(good, stage='closed'),
                    dict(good, company_id=''), dict(good, move='to_portfolio')):
            with self.assertRaises(ValueError):
                confirm(bad)
        with self.assertRaises(ValueError):
            confirm(dict(good, side='personal'))
        with self.assertRaises(ValueError):
            confirm(good, today='tomorrow')

    def test_the_saved_deal_shows_on_the_client_page_and_in_the_pipeline(self):
        deal = dict(confirm(propose()), id='i10')
        page = client_items.client_items(authorize=YES, read_items=lambda: ITEMS + [deal], read_actions=lambda: [],
                                         company_id='harbor')
        self.assertEqual((page['in_pipeline'], page['needs_you'], page['items'][0]['stage']), (True, 1, 'intro_call'))
        self.assertEqual(deal_stage.group_for_view([deal])['you'], ['i10'])
        self.assertEqual(deal_stage.whose_move(deal['stage'], deal['flag']), deal['move'])
