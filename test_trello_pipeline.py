"""Tests for trello_pipeline.py. A made-up board; no credentials and nothing is fetched."""
import inspect
from unittest import TestCase

import deal_stage
import trello_pipeline as m

YES = lambda: True
TODAY = '2026-12-24'
BOARD = 'b' * 24
REV = '2026-12-23T18:04:11.000Z'


def lid(n):
    return ('%x' % n) * 24


def cid(n):
    return 'c' + ('%x' % n) * 23


def lists(names=None, **more):
    names = [m.LABELS[s] for s in m.STAGES] if names is None else names
    return dict(dict(board_id=BOARD, lists=[dict(id=lid(n + 1), name=name, closed=False)
                                           for n, name in enumerate(names)]), **more)


def card(n, stage_number, name=None, **more):
    return dict(dict(id=cid(n), board_id=BOARD, list_id=lid(stage_number), name=name or 'Deal %d' % n,
                     revision=REV, closed=False), **more)


def args(board=None, cards=None, **more):
    board = lists() if board is None else board
    cards = [card(1, 1, 'Vela Robotics'), card(2, 3, 'Orbit Labs'), card(3, 7, 'Harbor Robotics')] \
        if cards is None else cards
    return dict(dict(authorize=YES, read_lists=lambda: board, read_cards=lambda: list(cards)), **more)


class StageMap(TestCase):
    def test_the_seven_stages_are_deal_stage_s_seven(self):
        self.assertEqual((m.STAGES, m.LABELS), (deal_stage.STAGES, deal_stage.LABELS))

    def test_lists_named_as_the_stages_are_matched_whatever_their_order(self):
        got = m.stage_map(authorize=YES, read_lists=lambda: lists([m.LABELS[s] for s in reversed(m.STAGES)]))
        self.assertTrue(got['ready'])
        self.assertEqual([s['stage'] for s in got['stages']], list(m.STAGES))
        self.assertEqual(got['stages'][0], dict(stage='intro_call', label='Intro call', list_id=lid(7), pinned=False))
        self.assertEqual((got['missing'], got['clash'], got['unmatched'], got['board_id']), ([], [], [], BOARD))

    def test_case_spacing_and_punctuation_do_not_matter(self):
        names = ['INTRO  CALL', 'diligence list sent', 'Data-room review', 'Investor call.', 'Term Sheet Out',
                 'Underwriting & loan docs', ' closed ']
        got = m.stage_map(authorize=YES, read_lists=lambda: lists(names))
        self.assertEqual(got['missing'], ['underwriting_and_loan_docs'], '"&" is not "and": not guessed')
        self.assertEqual(got['unmatched'], [dict(id=lid(6), name='Underwriting & loan docs')])
        self.assertFalse(got['ready'])

    def test_a_near_match_is_never_guessed(self):
        names = ['Intro', 'Diligence', 'Data room', 'Investor calls', 'Term sheet', 'Docs', 'Closed deals']
        got = m.stage_map(authorize=YES, read_lists=lambda: lists(names))
        self.assertEqual((got['missing'], len(got['unmatched']), got['ready']), (list(m.STAGES), 7, False))
        self.assertTrue(all(s['list_id'] is None for s in got['stages']))

    def test_taylor_can_pin_a_differently_named_list(self):
        names = ['Intro', 'Diligence list sent', 'Data room review', 'Investor call', 'Term sheet out',
                 'Underwriting and loan docs', 'Closed']
        got = m.stage_map(authorize=YES, read_lists=lambda: lists(names), pinned={'intro_call': lid(1)})
        self.assertTrue(got['ready'])
        self.assertEqual(got['stages'][0], dict(stage='intro_call', label='Intro call', list_id=lid(1), pinned=True))
        self.assertEqual(got['unmatched'], [])

    def test_a_pin_wins_over_a_list_with_the_stage_s_name(self):
        board = lists()
        board['lists'].append(dict(id=lid(8), name='First calls', closed=False))
        got = m.stage_map(authorize=YES, read_lists=lambda: board, pinned={'intro_call': lid(8)})
        self.assertEqual(got['stages'][0]['list_id'], lid(8))
        self.assertEqual(got['unmatched'], [dict(id=lid(1), name='Intro call')])

    def test_two_lists_with_one_stage_s_name_is_a_clash_and_neither_is_picked(self):
        board = lists()
        board['lists'].append(dict(id=lid(8), name='intro call', closed=False))
        got = m.stage_map(authorize=YES, read_lists=lambda: board)
        self.assertEqual((got['clash'], got['missing'], got['ready']), (['intro_call'], [], False))
        self.assertIsNone(got['stages'][0]['list_id'])

    def test_an_archived_list_is_no_stage_even_when_pinned(self):
        board = lists()
        board['lists'][6]['closed'] = True
        got = m.stage_map(authorize=YES, read_lists=lambda: board)
        self.assertEqual((got['missing'], got['unmatched']), (['closed'], []))
        got = m.stage_map(authorize=YES, read_lists=lambda: board, pinned={'closed': lid(7)})
        self.assertEqual((got['missing'], got['ready']), (['closed'], False))

    def test_other_lists_are_listed_for_him_and_change_nothing(self):
        board = lists()
        board['lists'].append(dict(id=lid(8), name='  Parking   lot ', closed=False))
        got = m.stage_map(authorize=YES, read_lists=lambda: board)
        self.assertEqual((got['ready'], got['unmatched']), (True, [dict(id=lid(8), name='Parking lot')]))

    def test_an_empty_board(self):
        got = m.stage_map(authorize=YES, read_lists=lambda: lists([]))
        self.assertEqual((got['missing'], got['ready']), (list(m.STAGES), False))

    def test_bad_boards_and_pins_are_refused(self):
        dup = lists()
        dup['lists'].append(dict(dup['lists'][0]))
        for board, pinned in ((lists(board_id='short'), None), (dup, None), ('a board', None),
                              (dict(lists(), lists=[dict(id='xyz', name='Closed')]), None),
                              (lists(), {'won': lid(1)}), (lists(), {'closed': 'nope'}),
                              (lists(), {'closed': lid(1), 'intro_call': lid(1)})):
            with self.assertRaises(ValueError):
                m.stage_map(authorize=YES, read_lists=lambda: board, pinned=pinned)


class BoardDeals(TestCase):
    def test_cards_come_back_as_deals_in_stage_order(self):
        got = m.board_deals(**args())
        self.assertEqual([(d['title'], d['stage']) for d in got['deals']],
                         [('Vela Robotics', 'intro_call'), ('Orbit Labs', 'data_room_review'),
                          ('Harbor Robotics', 'closed')])
        self.assertEqual(got['deals'][0], dict(card_id=cid(1), title='Vela Robotics', stage='intro_call',
                                               label='Intro call', revision=REV))
        self.assertEqual((got['ready'], got['elsewhere'], got['archived']), (True, 0, 0))

    def test_within_a_stage_by_title(self):
        got = m.board_deals(**args(cards=[card(1, 1, 'zeta'), card(2, 1, 'Alpha'), card(3, 1, 'alpha')]))
        self.assertEqual([d['title'] for d in got['deals']], ['Alpha', 'alpha', 'zeta'])

    def test_archived_cards_and_cards_on_other_lists_are_counted_not_listed(self):
        board = lists()
        board['lists'].append(dict(id=lid(8), name='Parking lot', closed=False))
        got = m.board_deals(**args(board, [card(1, 1), card(2, 8), card(3, 2, closed=True)]))
        self.assertEqual(([d['card_id'] for d in got['deals']], got['elsewhere'], got['archived']), ([cid(1)], 1, 1))

    def test_only_name_list_and_last_changed_time_are_kept(self):
        secret = card(1, 1, desc='Term sheet: 4.5M at 11 percent', attachments=['financials.xlsx'], labels=['hot'])
        got = m.board_deals(**args(cards=[secret]))
        self.assertEqual(set(got['deals'][0]), {'card_id', 'title', 'stage', 'label', 'revision'})
        self.assertNotIn('11 percent', str(got))
        self.assertNotIn('financials', str(got))

    def test_bad_cards_are_refused(self):
        for bad in (card(1, 1, board_id='d' * 24), card(1, 1, id='x'), card(1, 1, revision='yesterday'),
                    card(1, 1, revision=None), card(1, 1, name='   '), card(1, 1, name='x' * 201),
                    card(1, 1, list_id='nope')):
            with self.assertRaises(ValueError):
                m.board_deals(**args(cards=[bad]))
        with self.assertRaises(ValueError):
            m.board_deals(**args(cards=[card(1, 1), card(1, 2)]))

    def test_a_board_that_is_not_ready_still_lists_what_it_can(self):
        board = lists()
        board['lists'][1]['name'] = 'Diligence'
        got = m.board_deals(**args(board, [card(1, 1), card(2, 2)]))
        self.assertEqual((got['ready'], len(got['deals']), got['elsewhere']), (False, 1, 1))


class ProposeMove(TestCase):
    def test_a_move_is_proposed_and_nothing_moves(self):
        got = m.propose_card_move(card_id=cid(1), to_stage='diligence_list_sent', today=TODAY, **args())
        self.assertEqual(got, {
            'action_key': '%s:%s:%s' % (cid(1), lid(2), REV), 'card_id': cid(1), 'board_id': BOARD,
            'title': 'Vela Robotics', 'from': 'intro_call', 'to': 'diligence_list_sent', 'from_list': lid(1),
            'to_list': lid(2), 'revision': REV, 'label': 'Move Vela Robotics to Diligence list sent',
            'proposed_on': TODAY, 'needs_confirmation': True})

    def test_it_follows_a_stage_proposal_from_deal_stage(self):
        stage = deal_stage.propose_stage('Sent the diligence list this morning', 'intro_call')
        got = m.propose_card_move(card_id=cid(1), to_stage=stage['to'], today=TODAY, **args())
        self.assertEqual((got['from'], got['to']), (stage['from'], stage['to']))

    def test_already_there_proposes_nothing(self):
        self.assertIsNone(m.propose_card_move(card_id=cid(1), to_stage='intro_call', today=TODAY, **args()))

    def test_a_move_backwards_can_be_proposed(self):
        got = m.propose_card_move(card_id=cid(2), to_stage='intro_call', today=TODAY, **args())
        self.assertEqual((got['from'], got['to']), ('data_room_review', 'intro_call'))

    def test_no_move_to_a_stage_the_board_has_no_single_list_for(self):
        board = lists()
        board['lists'][1]['name'] = 'Diligence'
        with self.assertRaises(ValueError):
            m.propose_card_move(card_id=cid(1), to_stage='diligence_list_sent', today=TODAY, **args(board))
        board = lists()
        board['lists'].append(dict(id=lid(8), name='Closed', closed=False))
        with self.assertRaises(ValueError):
            m.propose_card_move(card_id=cid(1), to_stage='closed', today=TODAY, **args(board))

    def test_refused(self):
        board = lists()
        board['lists'].append(dict(id=lid(8), name='Parking lot', closed=False))
        cards = [card(1, 1), card(2, 8), card(3, 2, closed=True)]
        for card_id, to_stage, today in ((cid(9), 'closed', TODAY), (cid(2), 'closed', TODAY),
                                         (cid(3), 'closed', TODAY), (cid(1), 'won', TODAY),
                                         (cid(1), 'closed', 'Dec 24'), ('x', 'closed', TODAY),
                                         (cid(1), 'closed', None)):
            with self.assertRaises(ValueError):
                m.propose_card_move(card_id=card_id, to_stage=to_stage, today=today, **args(board, cards))


class ConfirmMove(TestCase):
    def proposal(self, **more):
        return m.propose_card_move(card_id=cid(1), to_stage='diligence_list_sent', today=TODAY, **args(**more))

    def test_his_yes_gives_one_change(self):
        p = self.proposal()
        got = m.confirm_card_move(proposal=p, confirmed=True, **args())
        self.assertEqual(got, dict(change='move_card', action_key=p['action_key'], card_id=cid(1), board_id=BOARD,
                                   to_list=lid(2), expect_revision=REV))

    def test_anything_but_his_yes_gives_nothing(self):
        for answer in (False, None, 'yes', 1):
            self.assertIsNone(m.confirm_card_move(proposal=self.proposal(), confirmed=answer, **args()))

    def test_an_action_already_carried_out_is_not_handed_back_again(self):
        p = self.proposal()
        self.assertIsNone(m.confirm_card_move(proposal=p, confirmed=True, done_keys=[p['action_key']], **args()))

    def test_after_the_move_a_second_tap_gives_nothing(self):
        p = self.proposal()
        moved = [card(1, 2, 'Vela Robotics', revision='2026-12-24T19:00:00.000Z'), card(2, 3)]
        self.assertIsNone(m.confirm_card_move(proposal=p, confirmed=True, **args(cards=moved)))

    def test_a_card_that_changed_since_is_not_moved(self):
        p = self.proposal()
        for changed in (card(1, 1, 'Vela Robotics', revision='2026-12-24T08:00:00.000Z'),   # edited
                        card(1, 3, 'Vela Robotics'),                                        # moved elsewhere
                        card(1, 1, 'Vela Robotics', closed=True)):                           # archived
            with self.assertRaises(ValueError):
                m.confirm_card_move(proposal=p, confirmed=True, **args(cards=[changed]))
        with self.assertRaises(ValueError):
            m.confirm_card_move(proposal=p, confirmed=True, **args(cards=[card(2, 3)]))     # gone

    def test_a_board_whose_lists_changed_since_is_not_written_to(self):
        p = self.proposal()
        board = lists()
        board['lists'][1]['name'] = 'Diligence'
        with self.assertRaises(ValueError):
            m.confirm_card_move(proposal=p, confirmed=True, **args(board))
        other = lists(board_id='d' * 24)
        with self.assertRaises(ValueError):
            m.confirm_card_move(proposal=p, confirmed=True,
                                **args(other, [card(1, 1, 'Vela Robotics', board_id='d' * 24)]))

    def test_a_proposal_that_was_altered_is_refused(self):
        p = self.proposal()
        for field, value in (('to_list', lid(7)), ('action_key', 'x'), ('from_list', lid(5)), ('to', 'closed'),
                             ('needs_confirmation', False), ('to', 'won'), ('card_id', 'x')):
            with self.assertRaises(ValueError):
                m.confirm_card_move(proposal=dict(p, **{field: value}), confirmed=True, **args())

    def test_the_change_holds_ids_only(self):
        got = m.confirm_card_move(proposal=self.proposal(), confirmed=True, **args())
        self.assertNotIn('Vela', str(got))


class OutOfStep(TestCase):
    def step(self, deals, **more):
        return m.out_of_step(read_deals=lambda: deals, **args(**more))

    def test_deals_in_step_are_left_out(self):
        self.assertEqual(self.step([dict(id='d1', stage='intro_call', card_id=cid(1)),
                                    dict(id='d3', stage='closed', card_id=cid(3))]), [])

    def test_each_kind_of_difference_is_named_and_nothing_is_changed(self):
        board = lists()
        board['lists'].append(dict(id=lid(8), name='Parking lot', closed=False))
        cards = [card(1, 1), card(2, 8), card(3, 2, closed=True), card(4, 5)]
        deals = [dict(id='d1', stage='investor_call', card_id=cid(1)), dict(id='d2', stage='intro_call', card_id=cid(2)),
                 dict(id='d3', stage='intro_call', card_id=cid(3)), dict(id='d4', stage='term_sheet_out', card_id=cid(4)),
                 dict(id='d5', stage='intro_call', card_id=cid(9)), dict(id='d6', stage='intro_call', card_id=None)]
        before = [dict(d) for d in deals]
        got = self.step(deals, board=board, cards=cards)
        self.assertEqual(got, [
            dict(deal='d1', card_id=cid(1), here='investor_call', board='intro_call', why='stage_differs'),
            dict(deal='d2', card_id=cid(2), here='intro_call', board=None, why='not_on_a_stage_list'),
            dict(deal='d3', card_id=cid(3), here='intro_call', board=None, why='card_archived'),
            dict(deal='d5', card_id=cid(9), here='intro_call', board=None, why='card_missing'),
            dict(deal='d6', card_id=None, here='intro_call', board=None, why='no_card')])
        self.assertEqual(deals, before)

    def test_bad_deals_are_refused(self):
        for deals in ([dict(id='d1', stage='won', card_id=cid(1))], [dict(id='d1', stage='closed', card_id='x')],
                      [dict(id='d1', stage='closed', card_id=cid(1)), dict(id='d1', stage='closed', card_id=cid(3))]):
            with self.assertRaises(ValueError):
                self.step(deals)


class OwnerAndSide(TestCase):
    def calls(self, **more):
        a = args(**more)
        p = m.propose_card_move(card_id=cid(1), to_stage='closed', today=TODAY, **args())
        return [lambda: m.stage_map(authorize=a['authorize'], read_lists=a['read_lists']),
                lambda: m.board_deals(**a),
                lambda: m.propose_card_move(card_id=cid(1), to_stage='closed', today=TODAY, **a),
                lambda: m.confirm_card_move(proposal=p, confirmed=True, **a),
                lambda: m.out_of_step(read_deals=lambda: [dict(id='d1', stage='closed', card_id=cid(1))], **a)]

    def test_owner_required_before_any_read(self):
        seen = []
        for answer in (False, None, 'yes', 1):
            for call in self.calls(authorize=lambda: answer, read_lists=lambda: seen.append(1),
                                   read_cards=lambda: seen.append(1)):
                with self.assertRaises(PermissionError):
                    call()
        self.assertEqual(seen, [])

    def test_personal_records_are_refused(self):
        for call in self.calls(board=lists(side='personal')):
            with self.assertRaises(ValueError):
                call()
        for call in self.calls(cards=[card(1, 1, side='personal')])[1:]:
            with self.assertRaises(ValueError):
                call()
        with self.assertRaises(ValueError):
            m.out_of_step(read_deals=lambda: [dict(id='d1', stage='closed', card_id=cid(1), side='personal')], **args())
        p = m.propose_card_move(card_id=cid(1), to_stage='closed', today=TODAY, **args())
        with self.assertRaises(ValueError):
            m.confirm_card_move(proposal=dict(p, side='personal'), confirmed=True, **args())

    def test_no_function_takes_anything_that_could_write_to_the_board(self):
        for name, fn in inspect.getmembers(m, inspect.isfunction):
            for arg in inspect.signature(fn).parameters:
                self.assertFalse(arg.startswith(('write', 'send', 'move', 'put', 'post', 'transport', 'token', 'key')),
                                 '%s(%s)' % (name, arg))
        source = inspect.getsource(m)
        for word in ('api.trello.com', 'http', 'token=', 'urllib', 'requests'):
            self.assertNotIn(word, source)
