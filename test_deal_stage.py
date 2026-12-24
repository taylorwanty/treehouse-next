from unittest import TestCase
from deal_stage import propose_stage, whose_move, group_for_view, STAGES


class Stage(TestCase):
    def test_proposals(self):
        for text, cur, to in (('The data room is open', 'diligence_list_sent', 'data_room_review'),
                              ('They opened the data room this morning', 'diligence_list_sent', 'data_room_review'),
                              ('Sent the term sheet', 'investor_call', 'term_sheet_out'),
                              ('They signed it', 'term_sheet_out', 'underwriting_and_loan_docs'),
                              ('We closed yesterday', 'underwriting_and_loan_docs', 'closed'),
                              ('Sent the diligence list', 'intro_call', 'diligence_list_sent')):
            p = propose_stage(text, cur)
            self.assertEqual((p['from'], p['to'], p['needs_confirmation']), (cur, to, True), text)

    def test_no_move(self):
        for text in ('', '   ', 'Good call, they like the structure', "The data room isn't open yet", 'They have not signed', 'No term sheet sent'):
            self.assertIsNone(propose_stage(text, 'diligence_list_sent'), text)
        self.assertIsNone(propose_stage('The data room is open', 'data_room_review'))
        with self.assertRaises(ValueError): propose_stage('x', 'made_up')

    def test_whose_move_and_groups(self):
        self.assertEqual([whose_move(s) for s in STAGES], ['you', 'them', 'you', 'you', 'them', 'you', 'done'])
        self.assertEqual(whose_move('term_sheet_out', 'stalled'), 'stalled')
        deals = [dict(id='a', stage='data_room_review'), dict(id='b', stage='term_sheet_out'), dict(id='c', stage='intro_call', flag='stalled'), dict(id='d', stage='intro_call', flag='passed'), dict(id='e', stage='closed')]
        self.assertEqual(group_for_view(deals), {'you': ['a'], 'them': ['b'], 'stalled': ['c'], 'done': ['e']})
