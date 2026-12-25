import inspect
from unittest import TestCase
import capture_route
from capture_route import route, where, pick, for_agent, AGENTS, KINDS, SIDE, WHY, CHECKS

YES = lambda: True
# Made-up text only. Harbor Robotics and Kestrel Optics are the prototype's invented companies.


def go(text, scope='all', **more):
    return route(authorize=YES, text=text, scope=scope, **more)


def one(text, scope='all', **more):
    r = go(text, scope, **more)
    assert len(r['parts']) == 1, r
    return r['parts'][0]


class Owner(TestCase):
    def test_nothing_is_decided_without_the_owner(self):
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                route(authorize=lambda: answer, text='Log lunch', scope='all')

    def test_bad_input_is_refused(self):
        for text in ('', '   ', None, 5):
            with self.assertRaises(ValueError):
                go(text)
        with self.assertRaises(ValueError):
            go('Log lunch', scope='everything')
        with self.assertRaises(ValueError):
            go('Log lunch', kind='trade')
        with self.assertRaises(ValueError):
            go('Log lunch', chosen='mo')


class NoAgentClassifies(TestCase):
    def test_no_function_takes_a_reader_or_a_sender(self):
        # The decision is made from fixed words on the phone. There is nothing to hand an agent.
        for name in ('route', 'where', 'pick', 'for_agent'):
            params = set(inspect.signature(getattr(capture_route, name)).parameters)
            self.assertFalse({p for p in params if p.startswith(('read', 'send', 'ask', 'classif'))}, name)
        self.assertEqual(set(inspect.signature(route).parameters),
                         {'authorize', 'text', 'scope', 'kind', 'chosen', 'work_names', 'personal_names'})

    def test_module_reaches_nothing_outside_itself(self):
        source = inspect.getsource(capture_route)
        imports = [l.strip() for l in source.splitlines() if l.startswith(('import ', 'from '))]
        self.assertEqual(imports, ['import re'])
        for word in ('open(', 'socket', 'urllib', 'requests', 'subprocess'):
            self.assertNotIn(word, source)

    def test_the_same_text_always_gets_the_same_answer(self):
        self.assertEqual(go('Prep for the Harbor meeting'), go('Prep for the Harbor meeting'))


class Words(TestCase):
    def test_work_words_go_to_punch(self):
        p = one('Draft an intro to the founder')
        self.assertEqual(p, dict(text='Draft an intro to the founder', agent='punch', why='work_words', looks='work', check=None))

    def test_personal_words_go_to_caesar(self):
        p = one('Log two eggs and toast')
        self.assertEqual((p['agent'], p['why'], p['looks'], p['check']), ('caesar', 'personal_words', 'personal', None))

    def test_portfolio_means_work(self):
        # The personal page was renamed "Investment check" so that "portfolio" means work only.
        self.assertEqual(one('Anything new in the portfolio')['agent'], 'punch')
        self.assertEqual(one('How did my stocks do')['agent'], 'caesar')

    def test_words_match_whole_words_in_any_case(self):
        self.assertEqual(one('PIPELINE update')['agent'], 'punch')
        self.assertIsNone(one('The dealer called back')['agent'])  # "dealer" is not "deal"
        self.assertIsNone(one('Catalog the shelf')['agent'])  # "catalog" is not "log"

    def test_words_decide_even_inside_the_other_scope(self):
        # From the prototype: in Personal scope a note about a deal still shows "Goes to Punch".
        self.assertEqual(one('Chase the deal', scope='personal')['agent'], 'punch')
        self.assertEqual(one('Book yoga', scope='work')['agent'], 'caesar')


class NeedsAPick(TestCase):
    def test_neither_side_in_all_scope_needs_a_pick(self):
        r = go('Call Sam back on Tuesday')
        self.assertEqual(r, dict(parts=[dict(text='Call Sam back on Tuesday', agent=None, why=None, looks=None, check=None)], needs_pick=1))

    def test_both_sides_need_a_pick_in_every_scope(self):
        # "Lunch with an investor" could be either. The scope switch does not settle it.
        for scope in ('all', 'work', 'personal'):
            p = one('Lunch with an investor on Friday', scope)
            self.assertEqual((p['agent'], p['why'], p['looks']), (None, None, 'both'), scope)

    def test_scope_settles_text_with_no_words_from_either_side(self):
        self.assertEqual(one('Call Sam back', 'work'), dict(text='Call Sam back', agent='punch', why='scope', looks=None, check=None))
        self.assertEqual(one('Call Sam back', 'personal')['agent'], 'caesar')

    def test_an_unpicked_item_reaches_nobody(self):
        r = go('Lunch with an investor on Friday')
        self.assertEqual(r['needs_pick'], 1)
        self.assertEqual([for_agent(r['parts'], a) for a in AGENTS], [[], []])

    def test_after_the_pick_only_that_agent_gets_it(self):
        r = go('Lunch with an investor on Friday')
        picked = [pick(r['parts'][0], 'punch')]
        self.assertEqual(picked[0], dict(text='Lunch with an investor on Friday', agent='punch', why='picked', looks='both', check='looks_personal'))
        self.assertEqual(for_agent(picked, 'punch'), ['Lunch with an investor on Friday'])
        self.assertEqual(for_agent(picked, 'caesar'), [])
        self.assertIsNone(r['parts'][0]['agent'])  # the original is untouched

    def test_one_unpicked_part_does_not_hold_or_leak_the_other(self):
        parts = go('Chase the deal')['parts'] + go('Call Sam back')['parts']
        self.assertEqual(for_agent(parts, 'punch'), ['Chase the deal'])
        self.assertEqual(for_agent(parts, 'caesar'), [])


class Named(TestCase):
    def test_saying_the_name_first_decides(self):
        self.assertEqual(one('Punch, call Sam back')['why'], 'named')
        self.assertEqual(one('Punch, call Sam back')['agent'], 'punch')
        self.assertEqual(one('  caesar: call Sam back')['agent'], 'caesar')
        self.assertEqual(one('Cesar what should I cook')['agent'], 'caesar')

    def test_a_name_later_in_the_sentence_does_not(self):
        self.assertIsNone(one('Ask Punch about Sam')['agent'])
        self.assertIsNone(one('Punchy title ideas')['agent'])

    def test_name_beats_scope_and_words_but_the_screen_is_told(self):
        # Taylor, Dec 25: naming Caesar does not carry work-looking text to him. It is held for a pick.
        p = one('Caesar, what is new with the Harbor deal', scope='work')
        self.assertEqual((p['agent'], p['why'], p['looks'], p['check']), (None, None, 'work', 'looks_like_work'))
        self.assertEqual(one('Caesar, log my lunch')['agent'], 'caesar')
        p = one('Punch, log my lunch')
        self.assertEqual((p['agent'], p['check']), ('punch', 'looks_personal'))
        self.assertIsNone(one('Punch, chase the deal')['check'])


class Chosen(TestCase):
    def test_his_tap_or_open_chat_always_wins(self):
        p = one('Chase the deal', chosen='punch', scope='personal')
        self.assertEqual((p['agent'], p['why'], p['check']), ('punch', 'picked', None))
        p = one('Caesar said something odd', chosen='punch')
        self.assertEqual(p['agent'], 'punch')

    def test_a_chosen_message_is_never_split(self):
        r = go('Prep for the Harbor meeting and log my lunch', chosen='punch')
        self.assertEqual([(p['agent'], p['check']) for p in r['parts']], [('punch', 'looks_personal')])

    def test_work_looking_text_chosen_for_caesar_is_blocked_and_he_is_asked_to_pick(self):
        # Taylor, Dec 25. Before his answer this was a note on the screen and the text went through.
        r = go('Notes on the Harbor deal', chosen='caesar')
        p = r['parts'][0]
        self.assertEqual((p['agent'], p['why'], p['check'], r['needs_pick']), (None, None, 'looks_like_work', 1))
        self.assertIn(p['check'], CHECKS)
        self.assertEqual((for_agent(r['parts'], 'caesar'), for_agent(r['parts'], 'punch')), ([], []))

    def test_pick_can_be_switched_back(self):
        p = one('Chase the deal')
        moved = pick(p, 'caesar')
        self.assertEqual((moved['agent'], moved['why'], moved['check']), ('caesar', 'picked', 'looks_like_work'))
        back = pick(moved, 'punch')
        self.assertEqual((back['agent'], back['check']), ('punch', None))
        with self.assertRaises(ValueError):
            pick(p, 'mo')


class Split(TestCase):
    def test_a_work_half_and_a_personal_half_are_split(self):
        r = go('Prep me for the Harbor meeting and log two eggs for breakfast')
        self.assertEqual([(p['text'], p['agent']) for p in r['parts']],
                         [('Prep me for the Harbor meeting', 'punch'), ('log two eggs for breakfast', 'caesar')])
        self.assertEqual(r['needs_pick'], 0)

    def test_each_agent_gets_only_its_own_half(self):
        parts = go('Prep me for the Harbor meeting and log two eggs for breakfast')['parts']
        self.assertEqual(for_agent(parts, 'punch'), ['Prep me for the Harbor meeting'])
        self.assertEqual(for_agent(parts, 'caesar'), ['log two eggs for breakfast'])
        self.assertNotIn('Harbor', ' '.join(for_agent(parts, 'caesar')))
        self.assertNotIn('eggs', ' '.join(for_agent(parts, 'punch')))

    def test_same_side_halves_stay_together(self):
        self.assertEqual(one('Chase the deal and prep for the meeting')['agent'], 'punch')
        self.assertEqual(one('Log eggs and toast')['agent'], 'caesar')

    def test_no_split_when_a_half_is_unclear(self):
        # One half has no words from either side, so the whole message has words from both: pick.
        p = one('Chase the deal and call Sam and log lunch')
        self.assertEqual((p['agent'], p['looks']), (None, 'both'))
        p = one('Chase the deal and call Sam')
        self.assertEqual((p['text'], p['agent']), ('Chase the deal and call Sam', 'punch'))

    def test_a_named_half_can_split(self):
        r = go('Caesar what should I cook and draft an intro to the founder')
        self.assertEqual([(p['agent'], p['why']) for p in r['parts']], [('caesar', 'named'), ('punch', 'work_words')])


class Kinds(TestCase):
    def test_either_agent_kinds_follow_the_text(self):
        for kind in ('task', 'note', 'ask'):
            self.assertIsNone(KINDS[kind])
            self.assertEqual(one('Chase the deal', kind=kind)['agent'], 'punch')
            self.assertEqual(one('Gift idea for mom', kind=kind)['agent'], 'caesar')

    def test_one_agent_kinds_decide_and_are_not_flagged_or_split(self):
        p = one('Two eggs and toast', kind='meal')
        self.assertEqual((p['agent'], p['why'], p['check']), ('caesar', 'kind', None))
        # Taylor, Dec 25: a meal that names work is held like any other work-looking text headed to Caesar.
        p = one('Lunch with an investor and eggs', kind='meal')
        self.assertEqual((p['agent'], p['why'], p['check']), (None, None, 'looks_like_work'))
        p = one('Talked about her birthday plans and the loan', kind='post_meeting')
        self.assertEqual((p['agent'], p['why'], p['check']), ('punch', 'kind', None))
        self.assertEqual(one('F45', kind='workout', scope='personal')['agent'], 'caesar')

    def test_one_agent_kind_is_not_offered_in_the_other_scope(self):
        with self.assertRaises(ValueError):
            go('Two eggs', kind='meal', scope='work')
        with self.assertRaises(ValueError):
            go('Debrief on the call', kind='post_meeting', scope='personal')

    def test_one_agent_kind_cannot_be_moved_to_the_other_agent(self):
        with self.assertRaises(ValueError):
            go('Two eggs', kind='meal', chosen='punch')
        with self.assertRaises(ValueError):
            pick(one('Recap of the call', kind='post_meeting'), 'caesar')
        self.assertEqual(pick(one('Recap of the call', kind='post_meeting'), 'punch')['agent'], 'punch')


class KnownNames(TestCase):
    def test_a_known_company_name_counts_as_work(self):
        self.assertIsNone(one('Anything on Kestrel Optics')['agent'])
        p = one('Anything on kestrel optics?', work_names=['Kestrel Optics', 'Harbor Robotics'])
        self.assertEqual((p['agent'], p['why']), ('punch', 'work_words'))

    def test_a_known_family_name_counts_as_personal(self):
        p = one('Something for Marisol', personal_names=['Marisol'])
        self.assertEqual((p['agent'], p['why']), ('caesar', 'personal_words'))

    def test_a_name_on_both_lists_needs_a_pick(self):
        p = one('Call Jordan', work_names=['Jordan'], personal_names=['Jordan'], scope='work')
        self.assertEqual((p['agent'], p['looks']), (None, 'both'))

    def test_names_match_whole_words_and_very_short_names_are_ignored(self):
        self.assertIsNone(one('Kestrels are birds', work_names=['Kestrel'])['agent'])
        self.assertIsNone(one('Go to the shop', work_names=['Go', ''])['agent'])

    def test_where_gives_the_words_alone(self):
        self.assertEqual(where('Call Sam'), dict(agent=None, why=None, looks=None))
        self.assertEqual(where('Punch, log lunch'), dict(agent='punch', why='named', looks='personal'))


class Release(TestCase):
    def test_for_agent_refuses_parts_it_did_not_route(self):
        with self.assertRaises(ValueError):
            for_agent([dict(text='x', agent='mo', why='picked')], 'punch')
        with self.assertRaises(ValueError):
            for_agent([dict(text='x', agent='caesar', why=None)], 'caesar')
        with self.assertRaises(ValueError):
            for_agent([], 'mo')

    def test_every_routed_part_has_a_reason_and_a_side(self):
        texts = ['Chase the deal', 'Log lunch', 'Punch, hello', 'Call Sam', 'Lunch with an investor']
        for text in texts:
            for scope in ('all', 'work', 'personal'):
                for p in go(text, scope)['parts']:
                    if p['agent'] is None:
                        self.assertIsNone(p['why'])
                    else:
                        self.assertIn(p['why'], WHY)
                        self.assertIn(SIDE[p['agent']], ('work', 'personal'))

    def test_text_is_trimmed_and_otherwise_unchanged(self):
        self.assertEqual(one('  Punch, chase the DEAL  ')['text'], 'Punch, chase the DEAL')


class WorkLookingTextNeverReachesCaesarUnasked(TestCase):
    """Taylor, Dec 25: work-looking text headed to Caesar is blocked and he is asked to pick.
    It never reaches Caesar to be classified."""
    WORK = 'Notes on the Harbor deal'
    BOTH = 'Dinner with the Kestrel founders'

    def ways(self, text):
        return [go('Caesar, ' + text), go(text, chosen='caesar'), go(text, chosen='caesar', scope='personal'),
                go(text, kind='meal'), go(text, kind='workout', scope='personal'), go('Caesar ' + text, scope='personal')]

    def test_every_way_of_heading_it_to_caesar_is_held(self):
        for text in (self.WORK, self.BOTH, 'the series b', 'Portfolio review prep'):
            for r in self.ways(text):
                self.assertEqual(r['needs_pick'], len(r['parts']), text)
                self.assertEqual(for_agent(r['parts'], 'caesar'), [], text)
                self.assertEqual(for_agent(r['parts'], 'punch'), [], text)  # and it is not sent to Punch for him either
                for p in r['parts']:
                    self.assertEqual((p['agent'], p['check']), (None, 'looks_like_work'))

    def test_a_company_name_on_the_phone_makes_it_work_looking(self):
        r = go('Call Vela back', chosen='caesar', work_names=['Vela'])
        self.assertEqual((r['parts'][0]['agent'], r['needs_pick']), (None, 1))
        self.assertEqual(go('Call Vela back', chosen='caesar')['parts'][0]['agent'], 'caesar')

    def test_personal_text_still_goes_to_caesar_without_a_pick(self):
        for r in (go('Log my lunch'), go('Two eggs', kind='meal'), go('Book the vet', chosen='caesar'),
                  go('Caesar, how did I sleep'), go('F45 at six', scope='personal')):
            self.assertEqual((r['parts'][0]['agent'], r['needs_pick']), ('caesar', 0))

    def test_only_his_own_pick_on_that_part_gives_it_to_caesar(self):
        held = one(self.WORK, chosen='caesar')
        picked = pick(held, 'caesar')
        self.assertEqual((picked['agent'], picked['why'], picked['check']), ('caesar', 'picked', 'looks_like_work'))
        self.assertEqual(for_agent([picked], 'caesar'), [self.WORK])
        to_punch = pick(held, 'punch')
        self.assertEqual((to_punch['agent'], to_punch['check']), ('punch', None))
        self.assertEqual(held['agent'], None)  # the held part itself is not changed

    def test_a_part_made_up_to_look_routed_is_refused(self):
        for why in ('named', 'kind', 'scope', 'personal_words', 'work_words'):
            for looks in ('work', 'both'):
                with self.assertRaises(ValueError):
                    for_agent([dict(text=self.WORK, agent='caesar', why=why, looks=looks, check=None)], 'caesar')
                with self.assertRaises(ValueError):  # refused whichever agent's list is being made
                    for_agent([dict(text=self.WORK, agent='caesar', why=why, looks=looks, check=None)], 'punch')

    def test_a_split_message_gives_caesar_only_the_personal_half(self):
        r = go('Prep for the Harbor meeting and log my lunch')
        self.assertEqual((for_agent(r['parts'], 'punch'), for_agent(r['parts'], 'caesar')),
                         (['Prep for the Harbor meeting'], ['log my lunch']))

    def test_personal_looking_text_for_punch_is_still_only_a_note(self):
        p = one('Punch, log my lunch')  # his answer was about Caesar; the other direction is unchanged
        self.assertEqual((p['agent'], p['check']), ('punch', 'looks_personal'))

    def test_a_pick_on_a_part_with_a_made_up_look_is_refused(self):
        with self.assertRaises(ValueError):
            pick(dict(text='x', agent=None, why=None, looks='fine', check=None), 'caesar')
