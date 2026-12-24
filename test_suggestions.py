import copy
from unittest import TestCase
import projects
import suggestions
from suggestions import (todays_suggestions, later_list, respond, missing, DAILY_LIMIT, NOTE, NOTHING, OFFERED,
                         ACTION_KINDS)

YES = lambda: True
TODAY = '2026-12-24'


def sug(id, side='personal', **change):
    base = dict(id=id, side=side, what='Streaming bundle, $24 a month', why='Not used in 60 days.',
                source='Card statement', as_of='2026-12-20', kind='Subscription',
                action=dict(kind='open', label='See the subscription', target='sub:stream'),
                made_on='2026-12-23', state='new', shown_on=None, expires_on=None)
    return dict(base, **change)


# The prototype's three ideas from Caesar (made-up).
IDEAS = [
    sug('i1', what='Small-cap fund: consider adding', why='Fundstrat\u2019s December list favors small caps. You hold very little.',
        source='Fundstrat', as_of='2026-12-22', kind='Trade idea',
        action=dict(kind='open', label='Review the idea', target='invest')),
    sug('i2', what='Energy fund: consider trimming', why='It has grown past the size you set.', source='Your plan',
        as_of='2026-12-21', kind='Trade idea', action=dict(kind='ask', label='Ask Caesar', target=None),
        made_on='2026-12-22'),
    sug('i3'),
]


def run(rows, side='personal', today=TODAY, fn=todays_suggestions, **more):
    calls = []
    got = fn(authorize=YES, read_suggestions=lambda s: calls.append(s) or list(rows), side=side, today=today, **more)
    assert calls == [side]
    return got


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        reader = lambda s: calls.append(s) or []
        for answer in (False, None, 1, 'yes'):
            for fn in (todays_suggestions, later_list):
                with self.assertRaises(PermissionError):
                    fn(authorize=lambda: answer, read_suggestions=reader, side='work', today=TODAY)
        self.assertEqual(calls, [])

    def test_one_side_at_a_time(self):
        for side, other in (('work', 'personal'), ('personal', 'work')):
            mine, theirs = sug('a', side=side), sug('b', side=other)
            for fn in (todays_suggestions, later_list):
                self.assertIsNotNone(run([mine], side=side, fn=fn))
                for bad in (theirs, sug('c', side=None), sug('d', side='both'), sug('e', side='all')):
                    with self.assertRaises(ValueError): run([mine, bad], side=side, fn=fn)
            # refused even when it would never be shown
            with self.assertRaises(ValueError): run([mine, dict(theirs, state='skipped', shown_on=TODAY)], side=side)
            with self.assertRaises(ValueError): run([dict(theirs, what='')], side=side)
            with self.assertRaises(ValueError): respond(dict(theirs, state='shown', shown_on=TODAY), 'skip', side=side, today=TODAY)
        for side in ('all', 'both', None, ''):
            with self.assertRaises(ValueError): run([], side=side)

    def test_agent_follows_the_side(self):
        self.assertEqual((run([], side='work')['agent'], run([], side='work')['note']),
                         ('punch', 'Punch stops at three suggestions a day.'))
        r = run([])
        self.assertEqual((r['side'], r['agent'], r['note']), ('personal', 'caesar', NOTE % 'Caesar'))
        self.assertEqual(suggestions.AGENT, projects.AGENT)

    def test_nothing_names_the_other_side(self):
        for side, words in (('work', ('personal', 'caesar', 'Caesar')), ('personal', ('work', 'punch', 'Punch'))):
            text = repr(run([sug('a', side=side)], side=side))
            for w in words:
                self.assertNotIn(w, text)


class Format(TestCase):
    def test_the_prototypes_ideas_in_the_one_format(self):
        r = run(IDEAS)
        self.assertEqual([s['id'] for s in r['show']], ['i1', 'i3', 'i2'])  # newest first, same day by id
        self.assertEqual(r['show'][1], dict(
            id='i3', what='Streaming bundle, $24 a month', why='Not used in 60 days.', source='Card statement',
            as_of='2026-12-20', kind='Subscription',
            action=dict(kind='open', label='See the subscription', target='sub:stream'),
            choices=['review_later', 'skip']))
        self.assertEqual((r['mark_shown'], r['waiting'], r['later'], r['incomplete'], r['limit'], r['nothing']),
                         (['i1', 'i3', 'i2'], 0, 0, [], 3, None))

    def test_every_row_has_what_why_source_date_one_action_and_the_two_choices(self):
        for row in run(IDEAS)['show']:
            self.assertEqual(set(row), {'id', 'what', 'why', 'source', 'as_of', 'kind', 'action', 'choices'})
            self.assertTrue(all(row[k] for k in ('what', 'why', 'source', 'as_of')))
            self.assertEqual(set(row['action']), {'kind', 'label', 'target'})
            self.assertEqual(tuple(row['choices']), OFFERED)

    def test_missing(self):
        self.assertEqual(missing(sug('a')), [])
        for field in ('what', 'why', 'source'):
            for empty in (None, '', '   ', 7):
                self.assertEqual(missing(sug('a', **{field: empty})), [field])
        self.assertEqual(missing(sug('a', as_of=None)), ['as_of'])
        self.assertEqual(missing(sug('a', as_of='')), ['as_of'])
        self.assertEqual(missing(sug('a', action=None)), ['action'])
        self.assertEqual(missing(sug('a', action=dict(kind='open', label=' '))), ['action'])
        self.assertEqual(missing(dict(id='x')), ['what', 'why', 'source', 'as_of', 'action'])

    def test_an_incomplete_suggestion_is_not_shown_and_is_reported(self):
        rows = [sug('a', source=''), sug('b'), sug('c', why=None, as_of=None), sug('z', action=None)]
        r = run(rows)
        self.assertEqual([s['id'] for s in r['show']], ['b'])
        self.assertEqual(r['incomplete'], [dict(id='a', missing=['source']), dict(id='c', missing=['why', 'as_of']),
                                           dict(id='z', missing=['action'])])
        self.assertEqual((r['waiting'], r['mark_shown']), (0, ['b']))

    def test_an_incomplete_one_does_not_use_up_the_day(self):
        rows = [sug('a', source='', state='shown', shown_on=TODAY)] + [sug('n%d' % i) for i in range(3)]
        self.assertEqual(len(run(rows)['show']), 3)

    def test_a_finished_incomplete_one_is_not_reported_again(self):
        rows = [sug('a', source='', state='skipped', shown_on='2026-12-23'),
                sug('b', source='', state='acted', shown_on='2026-12-23')]
        self.assertEqual(run(rows)['incomplete'], [])

    def test_spacing_is_tidied(self):
        row = run([sug('a', what='  Two   words ', action=dict(kind='task', label=' Add  it ', target=None))])['show'][0]
        self.assertEqual((row['what'], row['action']['label']), ('Two words', 'Add it'))

    def test_kind_is_optional(self):
        self.assertIsNone(run([sug('a', kind=None)])['show'][0]['kind'])
        self.assertIsNone(run([{k: v for k, v in sug('a').items() if k != 'kind'}])['show'][0]['kind'])


class OneAction(TestCase):
    def test_the_five_kinds(self):
        self.assertEqual(ACTION_KINDS, ('open', 'draft', 'task', 'remind', 'ask'))
        for kind in ACTION_KINDS:
            self.assertEqual(run([sug('a', action=dict(kind=kind, label='Go'))])['show'][0]['action'],
                             dict(kind=kind, label='Go', target=None))

    def test_an_outside_action_is_refused(self):
        for kind in ('send', 'book', 'buy', 'trade', 'sell', 'order', 'pay', 'email', 'post', None, '', 'Open'):
            with self.assertRaises(ValueError, msg=kind): run([sug('a', action=dict(kind=kind, label='Go'))])
            with self.assertRaises(ValueError, msg=kind):
                respond(sug('a', state='shown', shown_on=TODAY, action=dict(kind=kind, label='Go')), 'act',
                        side='personal', today=TODAY)

    def test_two_actions_are_refused(self):
        two = [dict(kind='open', label='A'), dict(kind='ask', label='B')]
        for actions in (two, tuple(two), two[:1], []):
            with self.assertRaises(ValueError): run([sug('a', action=actions)])

    def test_a_trade_idea_can_only_be_opened_or_asked_about(self):
        acted = respond(dict(IDEAS[0], state='shown', shown_on=TODAY), 'act', side='personal', today=TODAY)
        self.assertEqual(acted['action']['kind'], 'open')
        self.assertFalse({'send', 'book', 'buy', 'trade'} & set(ACTION_KINDS))


class ThreeADay(TestCase):
    def test_limit_is_three(self):
        self.assertEqual(DAILY_LIMIT, 3)
        rows = [sug('n%d' % i, made_on='2026-12-%02d' % (10 + i)) for i in range(7)]
        r = run(rows)
        self.assertEqual([s['id'] for s in r['show']], ['n6', 'n5', 'n4'])
        self.assertEqual((r['mark_shown'], r['waiting']), (['n6', 'n5', 'n4'], 4))

    def test_seen_today_counts_whatever_he_answered(self):
        new = [sug('n%d' % i) for i in range(4)]
        for state in ('skipped', 'acted', 'later', 'shown'):
            seen = [sug('s%d' % i, state=state, shown_on=TODAY) for i in range(2)]
            r = run(seen + new)
            self.assertEqual(r['mark_shown'], ['n0'], state)
            self.assertEqual(r['waiting'], 3)
            self.assertEqual(len(r['show']), 3 if state == 'shown' else 1)

    def test_three_answered_today_means_no_more_today(self):
        rows = [sug('s%d' % i, state='skipped', shown_on=TODAY) for i in range(3)] + [sug('n')]
        r = run(rows)
        self.assertEqual((r['show'], r['mark_shown'], r['waiting'], r['nothing']), ([], [], 1, NOTHING))
        tomorrow = run(rows, today='2026-12-25')
        self.assertEqual(tomorrow['mark_shown'], ['n'])

    def test_calling_twice_shows_the_same_three(self):
        rows = [sug('n%d' % i, made_on='2026-12-%02d' % (10 + i)) for i in range(5)]
        first = run(rows)
        saved = [dict(s, state='shown', shown_on=TODAY) if s['id'] in first['mark_shown'] else s for s in rows]
        second = run(saved)
        self.assertEqual([s['id'] for s in second['show']], [s['id'] for s in first['show']])
        self.assertEqual((second['mark_shown'], second['waiting']), ([], 2))

    def test_seen_on_another_day_does_not_count_today(self):
        rows = [sug('s%d' % i, state='skipped', shown_on='2026-12-23') for i in range(3)] + [sug('n')]
        self.assertEqual(run(rows)['mark_shown'], ['n'])

    def test_shown_earlier_and_never_answered_is_offered_again(self):
        rows = [sug('old', state='shown', shown_on='2026-12-23', made_on='2026-12-20'), sug('n')]
        r = run(rows)
        self.assertEqual(([s['id'] for s in r['show']], r['mark_shown']), (['n', 'old'], ['n', 'old']))

    def test_a_lower_limit_is_allowed_and_a_higher_one_is_not(self):
        rows = [sug('n%d' % i) for i in range(4)]
        self.assertEqual(len(run(rows, limit=1)['show']), 1)
        self.assertEqual((run(rows, limit=0)['show'], run(rows, limit=0)['waiting']), ([], 4))
        for limit in (4, 10, -1, None, '3', True, 2.0):
            with self.assertRaises(ValueError, msg=limit): run(rows, limit=limit)

    def test_each_side_has_its_own_three(self):
        work = [sug('w%d' % i, side='work') for i in range(4)]
        self.assertEqual(len(run(work, side='work')['show']), 3)
        self.assertEqual(len(run([sug('p%d' % i) for i in range(4)])['show']), 3)

    def test_expired_is_dropped_quietly(self):
        rows = [sug('a', expires_on='2026-12-23'), sug('b', expires_on=TODAY),
                sug('c', state='shown', shown_on='2026-12-22', made_on='2026-12-22', expires_on='2026-12-23')]
        r = run(rows)
        self.assertEqual(([s['id'] for s in r['show']], r['waiting']), (['b'], 0))

    def test_skipped_and_acted_never_return(self):
        rows = [sug('a', state='skipped', shown_on='2026-12-23'), sug('b', state='acted', shown_on='2026-12-23')]
        for day in (TODAY, '2026-12-31', '2027-06-01'):
            r = run(rows, today=day)
            self.assertEqual((r['show'], r['later'], r['waiting']), ([], 0, 0))


class Later(TestCase):
    ROWS = [sug('a', state='later', shown_on='2026-12-23'), sug('b', state='later', shown_on='2026-12-20', made_on='2026-12-19'),
            sug('c', state='later', shown_on='2026-12-20', made_on='2026-12-19'), sug('n')]

    def test_review_later_lives_in_act_and_is_not_suggested_again(self):
        r = run(self.ROWS)
        self.assertEqual(([s['id'] for s in r['show']], r['later']), (['n'], 3))

    def test_later_list_oldest_first(self):
        got = run(self.ROWS, fn=later_list)
        self.assertEqual([(s['id'], s['shown_on']) for s in got],
                         [('b', '2026-12-20'), ('c', '2026-12-20'), ('a', '2026-12-23')])
        self.assertEqual(got[0]['choices'], ['review_later', 'skip'])
        self.assertEqual(got[0]['action']['label'], 'See the subscription')

    def test_later_does_not_use_up_another_day(self):
        rows = [sug('l%d' % i, state='later', shown_on='2026-12-20', made_on='2026-12-19') for i in range(5)]
        self.assertEqual(len(run(rows + [sug('n%d' % i) for i in range(3)])['show']), 3)


class Respond(TestCase):
    SHOWN = sug('a', state='shown', shown_on=TODAY)

    def answer(self, choice, s=None):
        return respond(s or self.SHOWN, choice, side='personal', today=TODAY)

    def test_the_three_answers(self):
        self.assertEqual(self.answer('skip'), dict(id='a', state='skipped', answered_on=TODAY))
        self.assertEqual(self.answer('review_later'), dict(id='a', state='later', answered_on=TODAY))
        self.assertEqual(self.answer('act'), dict(id='a', state='acted', answered_on=TODAY,
                                                  action=dict(kind='open', label='See the subscription',
                                                              target='sub:stream')))

    def test_from_act(self):
        later = dict(self.SHOWN, state='later')
        self.assertIsNone(self.answer('review_later', later))
        self.assertEqual(self.answer('skip', later)['state'], 'skipped')
        self.assertEqual(self.answer('act', later)['state'], 'acted')

    def test_only_what_he_has_seen(self):
        for state in ('new', 'acted', 'skipped'):
            for choice in ('act', 'review_later', 'skip'):
                with self.assertRaises(ValueError): self.answer(choice, dict(self.SHOWN, state=state))
        with self.assertRaises(ValueError): self.answer('skip', dict(self.SHOWN, state='queued'))

    def test_bad_input(self):
        for choice in ('send', 'buy', 'later', None, ''):
            with self.assertRaises(ValueError): self.answer(choice)
        with self.assertRaises(ValueError): self.answer('act', dict(self.SHOWN, source=''))
        with self.assertRaises(ValueError): respond(self.SHOWN, 'skip', side='personal', today='today')
        with self.assertRaises(ValueError): respond(self.SHOWN, 'skip', side='all', today=TODAY)

    def test_nothing_is_changed_or_done(self):
        before = copy.deepcopy(self.SHOWN)
        for choice in ('act', 'review_later', 'skip'):
            got = self.answer(choice)
            self.assertFalse({'sent', 'booked', 'bought', 'traded', 'saved'} & set(got))
        self.assertEqual(before, self.SHOWN)

    def test_the_change_is_what_the_reader_takes_back(self):
        rows = [sug('a'), sug('b')]
        first = run(rows)
        saved = [dict(s, state='shown', shown_on=TODAY) for s in rows if s['id'] in first['mark_shown']]
        change = respond(saved[0], 'review_later', side='personal', today=TODAY)
        saved[0] = dict(saved[0], state=change['state'])
        r = run(saved)
        self.assertEqual(([s['id'] for s in r['show']], r['later'], r['mark_shown']), (['b'], 1, []))


class BadRecords(TestCase):
    def test_refused(self):
        for bad in (dict(state='queued'), dict(state=None), dict(made_on='Dec 23'), dict(made_on='2026-12-25'),
                    dict(as_of='2026-12-25'), dict(as_of='last week'), dict(shown_on=TODAY),
                    dict(state='shown', shown_on=None), dict(state='shown', shown_on='2026-12-25'),
                    dict(state='later', shown_on='2026-12-01'), dict(expires_on='soon')):
            with self.assertRaises(ValueError, msg=bad): run([sug('a', **bad)])
        with self.assertRaises(ValueError): run([sug('a'), sug('a')])
        with self.assertRaises(ValueError): run([], today='24 Dec')

    def test_records_are_not_changed(self):
        before = copy.deepcopy(IDEAS)
        run(IDEAS); run(IDEAS, fn=later_list)
        self.assertEqual(before, IDEAS)
