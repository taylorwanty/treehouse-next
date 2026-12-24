from unittest import TestCase
import outreach_followup
from outreach_followup import outreach_list, mark_sent, mark_replied, let_go, propose_nudge, WAIT_DAYS, NOTE

YES = lambda: True
TODAY = '2026-12-24'


def msg(id, person, state='sent', sent_on=None, channel='email', drafted_by=None, side='work', **more):
    if state == 'draft':
        drafted_by = drafted_by or 'you'
    return dict(id=id, side=side, person=person, channel=channel, state=state, drafted_by=drafted_by,
                sent_on=sent_on, **more)


# The prototype's made-up outreach: a draft Punch wrote and one message sent three days ago.
ANA = msg('o1', 'ana', 'draft', drafted_by='punch')
PRIYA = msg('o2', 'priya', sent_on='2026-12-21', channel='linkedin')
ROWS = [ANA, PRIYA]


def run(fn, rows=ROWS, today=TODAY, **more):
    return fn(authorize=YES, read_outreach=lambda: list(rows), today=today, **more)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError): outreach_list(authorize=no, read_outreach=reader, today=TODAY)
            for fn in (mark_sent, mark_replied, let_go, propose_nudge):
                with self.assertRaises(PermissionError): fn(authorize=no, read_outreach=reader, id='o1', today=TODAY)
        self.assertEqual(calls, [])

    def test_bad_input(self):
        for today in ('2026-12-32', '24 Dec', '2026-12-24T09:00', '20261224'):
            with self.assertRaises(ValueError): run(outreach_list, today=today)
        with self.assertRaises(ValueError): run(outreach_list, rows=[PRIYA, PRIYA])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', 'x', 'pending')])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', 'x', sent_on=TODAY, channel='fax')])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', None, sent_on=TODAY)])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', 'x', 'draft', drafted_by='caesar')])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', 'x', 'draft', sent_on=TODAY)])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', 'x', sent_on='2026-12-25')])
        with self.assertRaises(ValueError): run(outreach_list, rows=[msg('a', 'x', sent_on='yesterday')])

    def test_work_records_only(self):
        for side in ('personal', None, 'all'):
            for fn, more in ((outreach_list, {}), (mark_sent, dict(id='o1')), (let_go, dict(id='o1'))):
                with self.assertRaises(ValueError): run(fn, rows=ROWS + [msg('p', 'mom', sent_on=TODAY, side=side)], **more)
        loose = dict(PRIYA); del loose['side']
        with self.assertRaises(ValueError): run(outreach_list, rows=[loose])


class Listing(TestCase):
    def test_the_prototypes_two_rows(self):
        r = run(outreach_list)
        self.assertEqual(r['drafts'], [dict(id='o1', person='ana', channel='email', drafted_by='punch',
                                            nudge_of=None, line='Punch drafted a email message')])
        self.assertEqual(r['waiting'], dict(count=1, collapsed=True, label='Waiting on 1 reply', rows=[
            dict(id='o2', person='priya', channel='linkedin', sent_on='2026-12-21', comes_back_on='2026-12-28',
                 line='Sent 3 days ago \u00b7 Comes back in 4 days')]))
        self.assertEqual((r['no_reply'], r['sent_today'], r['note']), ([], 0, NOTE))

    def test_your_own_draft_and_linkedin_wording(self):
        r = run(outreach_list, rows=[msg('a', 'x', 'draft', channel='text'),
                                     msg('b', 'y', 'draft', channel='linkedin', drafted_by='punch')])
        self.assertEqual([d['line'] for d in r['drafts']], ['Your text message', 'Punch drafted a LinkedIn message'])

    def test_sent_stays_visible_as_one_collapsed_count(self):
        rows = [msg('a', 'ana', sent_on='2026-12-24'), msg('b', 'ben', sent_on='2026-12-23'),
                msg('c', 'cy', sent_on='2026-12-18')]
        r = run(outreach_list, rows=rows)
        self.assertEqual((r['waiting']['count'], r['waiting']['label'], r['waiting']['collapsed']),
                         (3, 'Waiting on 3 replies', True))
        self.assertEqual([w['id'] for w in r['waiting']['rows']], ['c', 'b', 'a'])  # soonest back first
        self.assertEqual([w['line'] for w in r['waiting']['rows']],
                         ['Sent 6 days ago \u00b7 Comes back in 1 day', 'Sent 1 day ago \u00b7 Comes back in 6 days',
                          'Sent today \u00b7 Comes back in 7 days'])
        self.assertEqual(r['no_reply'], [])
        self.assertEqual(r['sent_today'], 1)

    def test_nothing_waiting_has_no_label(self):
        r = run(outreach_list, rows=[])
        self.assertEqual(r, dict(no_reply=[], drafts=[], sent_today=0, note=NOTE,
                                 waiting=dict(count=0, collapsed=True, label=None, rows=[])))

    def test_comes_back_after_a_week_without_a_reply(self):
        self.assertEqual(WAIT_DAYS, 7)
        day6 = run(outreach_list, rows=[PRIYA], today='2026-12-27')
        self.assertEqual((day6['waiting']['count'], day6['no_reply']), (1, []))
        day7 = run(outreach_list, rows=[PRIYA], today='2026-12-28')
        self.assertEqual(day7['waiting']['count'], 0)
        self.assertEqual(day7['no_reply'], [dict(id='o2', person='priya', channel='linkedin', sent_on='2026-12-21',
                                                 line='No reply. Send a nudge?', days=7, nudge_draft=None)])

    def test_it_stays_at_the_top_until_he_answers_it(self):
        later = run(outreach_list, rows=[PRIYA], today='2027-01-20')
        self.assertEqual([(x['id'], x['days']) for x in later['no_reply']], [('o2', 30)])
        self.assertEqual(run(outreach_list, rows=[dict(PRIYA, state='replied')], today='2027-01-20')['no_reply'], [])
        self.assertEqual(run(outreach_list, rows=[dict(PRIYA, state='closed')], today='2027-01-20')['no_reply'], [])

    def test_no_reply_rows_are_oldest_first_and_out_of_the_count(self):
        rows = [msg('a', 'ana', sent_on='2026-12-10'), msg('b', 'ben', sent_on='2026-12-01'),
                msg('c', 'cy', sent_on='2026-12-22')]
        r = run(outreach_list, rows=rows)
        self.assertEqual([x['id'] for x in r['no_reply']], ['b', 'a'])
        self.assertEqual(r['waiting']['label'], 'Waiting on 1 reply')

    def test_one_live_message_per_person(self):
        rows = [msg('old', 'ana', sent_on='2026-12-01'), msg('new', 'ana', sent_on='2026-12-23')]
        r = run(outreach_list, rows=rows)
        self.assertEqual(r['no_reply'], [])
        self.assertEqual([w['id'] for w in r['waiting']['rows']], ['new'])

    def test_a_drafted_nudge_is_shown_on_its_message_and_under_drafts(self):
        rows = [msg('a', 'ana', sent_on='2026-12-10'), msg('n', 'ana', 'draft', drafted_by='punch', nudge_of='a')]
        r = run(outreach_list, rows=rows)
        self.assertEqual(r['no_reply'][0]['nudge_draft'], 'n')
        self.assertEqual([(d['id'], d['nudge_of']) for d in r['drafts']], [('n', 'a')])

    def test_sent_today_counts_messages_already_answered_and_not_drafts(self):
        rows = [msg('a', 'ana', 'replied', sent_on=TODAY), msg('b', 'ben', sent_on=TODAY),
                msg('c', 'cy', 'draft'), msg('d', 'di', 'closed', sent_on=TODAY), msg('e', 'ed', sent_on='2026-12-23')]
        self.assertEqual(run(outreach_list, rows=rows)['sent_today'], 2)

    def test_message_words_are_never_handed_back(self):
        rows = [dict(ANA, text='Congrats on the Series B'), dict(PRIYA, text='Coffee in January?')]
        for r in (run(outreach_list, rows=rows), run(mark_sent, rows=rows, id='o1'),
                  run(propose_nudge, rows=rows, id='o2')):
            self.assertNotIn('Congrats', repr(r))
            self.assertNotIn('Coffee', repr(r))


class Changes(TestCase):
    def test_mark_sent_starts_the_week(self):
        self.assertEqual(run(mark_sent, id='o1'),
                         dict(id='o1', state='sent', sent_on=TODAY, comes_back_on='2026-12-31', closes=[],
                              toast='Tracked. Comes back in a week.'))

    def test_only_a_draft_can_be_marked_sent(self):
        with self.assertRaises(ValueError): run(mark_sent, id='o2')
        with self.assertRaises(ValueError): run(mark_sent, rows=[dict(PRIYA, state='replied')], id='o2')
        with self.assertRaises(LookupError): run(mark_sent, id='nope')

    def test_a_sent_nudge_replaces_the_message_it_follows(self):
        rows = [msg('a', 'ana', sent_on='2026-12-10'), msg('n', 'ana', 'draft', drafted_by='punch', nudge_of='a'),
                msg('z', 'zed', sent_on='2026-12-10')]
        r = run(mark_sent, rows=rows, id='n')
        self.assertEqual((r['closes'], r['comes_back_on']), (['a'], '2026-12-31'))

    def test_got_a_reply(self):
        self.assertEqual(run(mark_replied, id='o2'), dict(id='o2', state='replied', replied_on=TODAY, closes=[]))
        with self.assertRaises(ValueError): run(mark_replied, id='o1')  # a draft cannot have a reply
        with self.assertRaises(LookupError): run(mark_replied, id='nope')

    def test_a_reply_closes_a_nudge_still_in_draft(self):
        rows = [PRIYA, msg('n', 'priya', 'draft', drafted_by='punch', nudge_of='o2'), ANA]
        self.assertEqual(run(mark_replied, rows=rows, id='o2')['closes'], ['n'])
        self.assertEqual(run(let_go, rows=rows, id='o2')['closes'], ['n'])

    def test_let_it_go(self):
        self.assertEqual(run(let_go, id='o1'), dict(id='o1', state='closed', closes=[]))
        self.assertEqual(run(let_go, id='o2')['state'], 'closed')
        for state in ('replied', 'closed'):
            with self.assertRaises(ValueError): run(let_go, rows=[dict(PRIYA, state=state)], id='o2')

    def test_propose_nudge_is_an_empty_draft_for_punch(self):
        self.assertEqual(run(propose_nudge, id='o2'),
                         dict(side='work', person='priya', channel='linkedin', state='draft', drafted_by='punch',
                              sent_on=None, nudge_of='o2'))

    def test_one_nudge_at_a_time_and_only_on_a_sent_message(self):
        rows = [PRIYA, msg('n', 'priya', 'draft', drafted_by='punch', nudge_of='o2')]
        with self.assertRaises(ValueError): run(propose_nudge, rows=rows, id='o2')
        with self.assertRaises(ValueError): run(propose_nudge, id='o1')
        with self.assertRaises(ValueError): run(propose_nudge, rows=[dict(PRIYA, state='replied')], id='o2')

    def test_a_proposed_nudge_can_be_saved_and_listed(self):
        nudge = dict(run(propose_nudge, id='o2'), id='n1')
        r = run(outreach_list, rows=ROWS + [nudge])
        self.assertEqual([d['id'] for d in r['drafts']], ['o1', 'n1'])

    def test_changes_do_not_alter_the_readers_records(self):
        rows = [dict(ANA), dict(PRIYA)]
        for fn, id in ((mark_sent, 'o1'), (mark_replied, 'o2'), (let_go, 'o2'), (propose_nudge, 'o2')):
            run(fn, rows=rows, id=id)
        self.assertEqual(rows, [ANA, PRIYA])


class Sends_nothing(TestCase):
    def test_only_dates_are_imported(self):
        with open(outreach_followup.__file__) as f:
            source = f.read()
        imports = [l for l in source.split('\n') if l.startswith(('import ', 'from '))]
        self.assertEqual(imports, ['from datetime import date, timedelta'])
        self.assertNotIn('open(', source)
