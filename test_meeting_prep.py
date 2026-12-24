from unittest import TestCase
from meeting_prep import prepare, pick_topics, ORDER, MAX_TOPICS, AWKWARD

YES = lambda: True
TODAY = '2026-01-05'


def topic(id, question='Does the rate hold change your timing for the Series B?', as_of=TODAY,
          source='Wall Street Journal', fits='They are timing a Series B', **more):
    return dict(id=id, question=question, as_of=as_of, source=source, fits=fits, **more)


def commit(id, owner='you', made_on='2026-01-04', text='Send two customer references', **more):
    return dict(id=id, owner=owner, made_on=made_on, text=text, source='recap, Jan 4', **more)


def meeting(**more):
    m = dict(id='m1', side='work', about='deal:vela', goal='Find out when the data room opens',
             commitments=[commit('c1')],
             bring_up=[dict(id='b1', text='When will the data room open?'),
                       dict(id='b2', text='Who else is at the table?', done=True)],
             topics=[topic('t1')],
             last=[dict(on='2026-01-04', text='Intro call. They want to extend runway.')])
    m.update(more)
    return m


def prep(m=None, **more):
    m = meeting(**more) if m is None else m
    return prepare(authorize=YES, read_meeting=lambda i: m, meeting_id='m1', today=TODAY)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                prepare(authorize=lambda: answer, read_meeting=lambda i: calls.append(i), meeting_id='m1', today=TODAY)
        self.assertEqual(calls, [])

    def test_reader_asked_for_this_meeting_only(self):
        calls = []
        prepare(authorize=YES, read_meeting=lambda i: calls.append(i), meeting_id='m1', today=TODAY)
        self.assertEqual(calls, ['m1'])

    def test_personal_meeting_refused(self):
        for side in ('personal', 'both', None):
            with self.assertRaises(ValueError): prep(side=side)

    def test_wrong_meeting_and_bad_date_refused(self):
        with self.assertRaises(ValueError): prep(id='m2')
        with self.assertRaises(ValueError):
            prepare(authorize=YES, read_meeting=lambda i: meeting(), meeting_id='m1', today='2026-1-5')


class Layout(TestCase):
    def test_goal_first_commitments_before_topics(self):
        r = prep()
        self.assertEqual(r['sections'], ['goal', 'open', 'bring_up', 'topics', 'last'])
        self.assertEqual(r['sections'], list(ORDER))
        self.assertLess(r['sections'].index('open'), r['sections'].index('topics'))
        self.assertEqual((r['meeting'], r['about'], r['goal']), ('m1', 'deal:vela', 'Find out when the data room opens'))

    def test_empty_sections_left_out(self):
        r = prep(goal='  ', topics=[], last=[])
        self.assertEqual(r['sections'], ['open', 'bring_up'])
        self.assertIsNone(r['goal'])
        self.assertEqual((r['topics'], r['last']), ([], []))

    def test_nothing_known_means_no_prep(self):
        self.assertIsNone(prep(m=dict(id='m1', side='work', about='deal:vela')))
        self.assertIsNone(prep(goal=None, commitments=[commit('c1', closed=True)], bring_up=[],
                               topics=[topic('t1', kind='layoffs')], last=[]))

    def test_unknown_meeting(self):
        self.assertIsNone(prepare(authorize=YES, read_meeting=lambda i: None, meeting_id='m1', today=TODAY))

    def test_reader_input_not_changed(self):
        m = meeting()
        before = repr(m)
        prep(m=m)
        self.assertEqual(repr(m), before)


class Commitments(TestCase):
    def test_yours_first_then_oldest(self):
        r = prep(commitments=[commit('c1', 'them', '2025-11-18'), commit('c2', 'you', '2026-01-04'),
                              commit('c3', 'you', '2025-12-01'), commit('c4', 'them', '2025-10-02')])
        self.assertEqual([c['id'] for c in r['open']], ['c3', 'c2', 'c4', 'c1'])
        self.assertEqual(r['open'][0], dict(id='c3', text='Send two customer references', owner='you',
                                            made_on='2025-12-01', source='recap, Jan 4', task_id=None))

    def test_closed_blank_and_future_left_out(self):
        r = prep(commitments=[commit('c1', closed=True), commit('c2', text=' '),
                              commit('c3', made_on='2026-01-06'), commit('c4')])
        self.assertEqual([c['id'] for c in r['open']], ['c4'])

    def test_closed_must_be_true_exactly(self):
        r = prep(commitments=[commit('c1', closed='no'), commit('c2', closed=0)])
        self.assertEqual(len(r['open']), 2)

    def test_bad_commitments(self):
        with self.assertRaises(ValueError): prep(commitments=[commit('c1', owner='punch')])
        with self.assertRaises(ValueError): prep(commitments=[commit('c1'), commit('c1')])
        with self.assertRaises(ValueError): prep(commitments=[commit('c1', made_on='Jan 4')])
        with self.assertRaises(ValueError): prep(commitments=[dict(commit('c1'), source='')])
        with self.assertRaises(ValueError):
            prep(commitments=[commit('c1', task_id='k1'), commit('c2', task_id='k1')])

    def test_one_record_per_action(self):
        r = prep(commitments=[commit('c1', task_id='k1')],
                 bring_up=[dict(id='b1', text='Send the references', task_id='k1'),
                           dict(id='b2', text='Ask about the board', task_id='k2'),
                           dict(id='b3', text='How did the launch go?')])
        self.assertEqual(r['open'][0]['task_id'], 'k1')
        self.assertEqual([b['id'] for b in r['bring_up']], ['b2', 'b3'])

    def test_closed_commitment_does_not_hide_a_bring_up(self):
        r = prep(commitments=[commit('c1', task_id='k1', closed=True)],
                 bring_up=[dict(id='b1', text='Send the references', task_id='k1')])
        self.assertEqual([b['id'] for b in r['bring_up']], ['b1'])
        self.assertNotIn('open', r['sections'])


class BringUp(TestCase):
    def test_order_kept_and_ticks_carried(self):
        r = prep()
        self.assertEqual(r['bring_up'], [dict(id='b1', text='When will the data room open?', done=False, task_id=None),
                                         dict(id='b2', text='Who else is at the table?', done=True, task_id=None)])

    def test_blank_dropped_and_duplicates_refused(self):
        self.assertEqual(prep(bring_up=[dict(id='b1', text='')])['bring_up'], [])
        with self.assertRaises(ValueError):
            prep(bring_up=[dict(id='b1', text='a'), dict(id='b1', text='b')])


class Topics(TestCase):
    def pick(self, topics, **kw):
        return pick_topics(topics, today=TODAY, **kw)

    def test_two_at_most_newest_first(self):
        chosen, left = self.pick([topic('t1', as_of='2026-01-02'), topic('t2'), topic('t3', as_of='2026-01-04')])
        self.assertEqual([t['id'] for t in chosen], ['t2', 't3'])
        self.assertEqual(left['over_limit'], 1)
        self.assertEqual(MAX_TOPICS, 2)

    def test_same_day_order_is_steady(self):
        a = [t['id'] for t in self.pick([topic('t2'), topic('t1'), topic('t3')])[0]]
        b = [t['id'] for t in self.pick([topic('t3'), topic('t1'), topic('t2')])[0]]
        self.assertEqual((a, b), (['t1', 't2'], ['t1', 't2']))

    def test_must_be_a_question(self):
        chosen, left = self.pick([topic('t1', question='Congratulate them on the contract.'),
                                  topic('t2', question='\u201cAre other sensor makers seeing the same demand?\u201d'),
                                  topic('t3', question='Is it true? They said so.'), topic('t4', question=None)])
        self.assertEqual([t['id'] for t in chosen], ['t2'])
        self.assertEqual(left['not_a_question'], 3)

    def test_awkward_openers_never_offered(self):
        tagged = [topic('k%d' % i, kind=k) for i, k in enumerate(sorted(AWKWARD))]
        worded = [topic('w1', question='How are people taking the layoffs?'),
                  topic('w2', question='Were many people laid off?'),
                  topic('w3', question='Is the Lawsuit settled?'),
                  topic('w4', question='Who was fired?')]
        chosen, left = self.pick(tagged + worded)
        self.assertEqual(chosen, [])
        self.assertEqual(left['awkward'], len(AWKWARD) + 4)

    def test_word_check_matches_whole_words_only(self):
        chosen, _ = self.pick([topic('t1', question='Has the refired kiln helped output?'),
                               topic('t2', question='Is the issued patent helping sales?')])
        self.assertEqual([t['id'] for t in chosen], ['t1', 't2'])

    def test_needs_reason_and_source(self):
        chosen, left = self.pick([topic('t1', fits=None), topic('t2', fits='  '), topic('t3', source='')])
        self.assertEqual(chosen, [])
        self.assertEqual((left['no_reason'], left['no_source']), (2, 1))

    def test_stale_and_future_left_out(self):
        chosen, left = self.pick([topic('t1', as_of='2025-12-28'), topic('t2', as_of='2025-12-29'),
                                  topic('t3', as_of='2026-01-06')])
        self.assertEqual([t['id'] for t in chosen], ['t2'])
        self.assertEqual(left['stale'], 2)

    def test_chosen_topic_keeps_source_date_and_reason(self):
        chosen, _ = self.pick([topic('t1', kind='funding', extra='not passed on')])
        self.assertEqual(chosen, [dict(id='t1', question='Does the rate hold change your timing for the Series B?',
                                       source='Wall Street Journal', as_of=TODAY, fits='They are timing a Series B')])

    def test_bad_topics(self):
        with self.assertRaises(ValueError): self.pick([topic('t1'), topic('t1')])
        with self.assertRaises(ValueError): self.pick([topic('t1', as_of='today')])
        for bad in (3, -1, True, '2'):
            with self.assertRaises(ValueError): self.pick([topic('t1')], limit=bad)
        self.assertEqual(self.pick([topic('t1')], limit=0)[0], [])

    def test_section_left_out_when_nothing_fits(self):
        r = prep(topics=[topic('t1', kind='layoffs'), topic('t2', fits=None), topic('t3', question='Nice weather.')])
        self.assertNotIn('topics', r['sections'])
        self.assertEqual(r['topics'], [])
        self.assertEqual((r['left_out']['awkward'], r['left_out']['no_reason'], r['left_out']['not_a_question']), (1, 1, 1))
        self.assertTrue(all(isinstance(v, int) for v in r['left_out'].values()))


class Last(TestCase):
    def test_newest_first_three_at_most_no_future(self):
        r = prep(last=[dict(on='2025-08-20', text='a'), dict(on='2025-11-18', text='b'), dict(on='2026-01-04', text='c'),
                       dict(on='2025-05-01', text='d'), dict(on='2026-02-01', text='e'), dict(on='2025-12-01', text='')])
        self.assertEqual([x['text'] for x in r['last']], ['c', 'b', 'a'])
