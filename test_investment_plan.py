import inspect
from unittest import TestCase
import investment_plan
from investment_plan import (plan_state, answer, choose_mix, QUESTIONS, KEYS, STAGES, OPINION_ACTIONS, NO_COMPARISON,
                             STOCK_NOTE, LEFT_LIST_NOTE, NEXT_NOTE)

YES = lambda: True
# Made-up answers, mixes, holdings and company names throughout. No real accounts or amounts.
ALL = dict(purpose='Freedom to stop working', horizon='More than 10 years', drop='Do nothing', cash_months='6',
           never='Nothing comes to mind', cadence='Monthly')
MIXES = [
    dict(id='steady', name='Steadier', shares=dict(us_large=40, us_small=10, international=15, bonds=30, cash=5),
         gives_up='Less growth in good years.'),
    dict(id='middle', name='Middle', shares=dict(us_large=45, us_small=12, international=18, bonds=20, cash=5),
         gives_up='Bigger drops than the steadier mix.'),
    dict(id='growth', name='Growth', shares=dict(us_large=50, us_small=15, international=25, bonds=5, cash=5),
         gives_up='A fall of a quarter or more is likely at some point.'),
]
CHOICE = dict(mix_id='middle', chosen_on='2026-02-01')
HOLDINGS = [
    dict(asset_class='us_large', percent=48), dict(asset_class='us_small', percent=4),
    dict(asset_class='international', percent=8), dict(asset_class='bonds', percent=14),
    dict(asset_class='cash', percent=6), dict(asset_class='company_stock', percent=20),
]
OPINIONS = [
    dict(id='o1', kind='added_to_list', text='Alder Rail was added this month.', source='Fundstrat', date='2026-01-04'),
    dict(id='o2', kind='left_list', text='Fennel Foods is no longer on the list.', source='Fundstrat', date='2026-01-04'),
    dict(id='o3', kind='view', text='Favors small US companies right now.', source='Fundstrat', date='2026-01-04',
         asset_class='us_small'),
]


def state(answers=ALL, mixes=MIXES, choice=None, holdings=HOLDINGS, opinions=OPINIONS):
    return plan_state(authorize=YES, read_answers=lambda: dict(answers), read_mixes=lambda: list(mixes),
                      read_choice=lambda: choice, read_holdings=lambda: list(holdings), read_opinions=lambda: list(opinions))


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for ok in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                plan_state(authorize=lambda: ok, read_answers=reader, read_mixes=reader, read_choice=reader,
                           read_holdings=reader, read_opinions=reader)
        self.assertEqual(calls, [])


class Questions(TestCase):
    def test_six_questions_in_the_prototypes_order(self):
        self.assertEqual(len(QUESTIONS), 6)
        self.assertEqual(KEYS, ('purpose', 'horizon', 'drop', 'cash_months', 'never', 'cadence'))
        s = state(answers={})
        self.assertEqual([q['text'] for q in s['questions']][0], 'What is this money for, first?')
        self.assertEqual((s['stage'], s['answered'], s['next_question']), ('questions', 0, 'purpose'))

    def test_can_be_answered_before_anything_is_connected(self):
        s = plan_state(authorize=YES, read_answers=lambda: dict(ALL), read_mixes=lambda: [], read_choice=lambda: None,
                       read_holdings=lambda: [], read_opinions=lambda: [])
        self.assertEqual((s['stage'], s['note'], s['mixes']), ('goals_saved', NEXT_NOTE, []))
        self.assertEqual(s['decisions'], dict(goals=ALL, plan=None))

    def test_partly_answered_shows_progress_and_the_next_one(self):
        s = state(answers=dict(purpose='A home', drop='Buy more'))
        self.assertEqual((s['stage'], s['answered'], s['next_question']), ('questions', 2, 'horizon'))
        self.assertEqual([q['answer'] for q in s['questions']], ['A home', None, 'Buy more', None, None, None])
        self.assertIsNone(s['decisions']['goals'])  # not a decision until all six are answered

    def test_blank_answers_do_not_count(self):
        s = state(answers=dict(ALL, never='   '))
        self.assertEqual((s['stage'], s['next_question']), ('questions', 'never'))

    def test_answers_can_be_his_own_words(self):
        got = answer({}, 'never', '  Never sell the index fund my dad set up  ')
        self.assertEqual(got, dict(never='Never sell the index fund my dad set up'))
        self.assertEqual(state(answers=dict(ALL, **got))['questions'][4]['answer'], 'Never sell the index fund my dad set up')

    def test_answer_returns_a_new_record_and_checks_input(self):
        before = dict(purpose='A home')
        after = answer(before, 'purpose', 'Retirement')
        self.assertEqual((before, after), (dict(purpose='A home'), dict(purpose='Retirement')))
        for key, text in (('age', '40'), ('purpose', ''), ('purpose', None)):
            with self.assertRaises(ValueError):
                answer({}, key, text)
        with self.assertRaises(ValueError):
            state(answers=dict(ALL, age='40'))

    def test_mixes_are_not_read_until_the_questions_are_answered(self):
        calls = []
        plan_state(authorize=YES, read_answers=lambda: dict(purpose='A home'), read_mixes=lambda: calls.append('mixes') or MIXES,
                   read_choice=lambda: calls.append('choice') or CHOICE, read_holdings=lambda: calls.append('holdings') or HOLDINGS,
                   read_opinions=lambda: [])
        self.assertEqual(calls, [])


class NoComparisonBeforeHisPlan(TestCase):
    def test_no_comparison_at_any_stage_before_he_chooses(self):
        for kwargs in (dict(answers={}), dict(answers=dict(purpose='A home')), dict(mixes=[]), dict()):
            s = state(**kwargs)
            self.assertIn(s['stage'], ('questions', 'goals_saved', 'choose_mix'))
            self.assertIsNone(s['comparison'])
            self.assertEqual(s['comparison_note'], NO_COMPARISON)
            self.assertIsNone(s['decisions']['plan'])

    def test_holdings_are_not_even_read_before_he_chooses(self):
        calls = []
        for answers, mixes in (({}, MIXES), (ALL, []), (ALL, MIXES)):
            plan_state(authorize=YES, read_answers=lambda: dict(answers), read_mixes=lambda: list(mixes), read_choice=lambda: None,
                       read_holdings=lambda: calls.append(1) or HOLDINGS, read_opinions=lambda: [])
        self.assertEqual(calls, [])

    def test_offered_mixes_are_not_a_plan(self):
        s = state()
        self.assertEqual((s['stage'], [m['id'] for m in s['mixes']]), ('choose_mix', ['steady', 'middle', 'growth']))
        self.assertTrue(all(m['gives_up'] for m in s['mixes']))
        self.assertIsNone(s['comparison'])

    def test_a_view_that_needs_a_target_is_hidden_until_his_plan_exists(self):
        self.assertEqual([o['id'] for o in state()['opinions']], ['o1', 'o2'])
        self.assertEqual([o['id'] for o in state(choice=CHOICE)['opinions']], ['o1', 'o2', 'o3'])

    def test_a_saved_choice_for_a_mix_not_on_offer_is_refused(self):
        with self.assertRaises(ValueError):
            state(choice=dict(mix_id='sample', chosen_on='2026-02-01'))
        with self.assertRaises(ValueError):
            state(choice=dict(mix_id='middle', chosen_on=None))
        with self.assertRaises(ValueError):
            state(mixes=[], choice=CHOICE)


class Mixes(TestCase):
    def test_two_or_three_only(self):
        self.assertEqual(state(mixes=MIXES[:2])['stage'], 'choose_mix')
        for bad in (MIXES[:1], MIXES + [dict(MIXES[0], id='fourth')]):
            with self.assertRaises(ValueError):
                state(mixes=bad)

    def test_each_mix_adds_to_100_and_says_what_it_gives_up(self):
        for change in (dict(shares=dict(us_large=60, bonds=30)), dict(shares=dict(us_large=99.5, bonds=0.5)),
                       dict(gives_up='  '), dict(shares=dict(us_large=80, company_stock=20)), dict(id='middle')):
            with self.assertRaises(ValueError, msg=change):
                state(mixes=[dict(MIXES[0], **change)] + MIXES[1:])

    def test_choose_mix_is_his_tap_and_returns_only_the_record(self):
        self.assertEqual(choose_mix(MIXES, 'growth', on='2026-02-01T09:00'), dict(mix_id='growth', chosen_on='2026-02-01'))
        with self.assertRaises(ValueError):
            choose_mix(MIXES, 'sample', on='2026-02-01')
        with self.assertRaises(ValueError):
            choose_mix(MIXES, 'growth', on='')
        with self.assertRaises(ValueError):
            choose_mix([], 'growth', on='2026-02-01')

    def test_choosing_again_replaces_the_plan(self):
        again = choose_mix(MIXES, 'steady', on='2026-03-01')
        self.assertEqual(state(choice=again)['decisions']['plan']['name'], 'Steadier')


class Plan(TestCase):
    def test_comparison_uses_his_chosen_mix_and_leaves_out_company_stock(self):
        s = state(choice=CHOICE)
        self.assertEqual((s['stage'], s['mixes'], s['comparison_note']), ('plan', [], STOCK_NOTE))
        self.assertEqual(s['decisions']['plan'], dict(mix_id='middle', name='Middle', shares=MIXES[1]['shares'], chosen_on='2026-02-01'))
        # 80 points are not company stock: 48, 4, 8, 14, 6 of 80.
        self.assertEqual(s['comparison'], [
            dict(asset_class='us_large', have=60, plan=45, gap=15, flag='over'),
            dict(asset_class='us_small', have=5, plan=12, gap=-7, flag='under'),
            dict(asset_class='international', have=10, plan=18, gap=-8, flag='under'),
            dict(asset_class='bonds', have=18, plan=20, gap=-2, flag='near'),
            dict(asset_class='cash', have=8, plan=5, gap=3, flag='near'),
        ])
        self.assertNotIn('company_stock', [r['asset_class'] for r in s['comparison']])

    def test_five_points_is_where_a_row_is_marked(self):
        held = [dict(asset_class='us_large', percent=50), dict(asset_class='bonds', percent=20),
                dict(asset_class='us_small', percent=12), dict(asset_class='international', percent=13),
                dict(asset_class='cash', percent=5)]
        flags = {r['asset_class']: r['flag'] for r in state(choice=CHOICE, holdings=held)['comparison']}
        self.assertEqual(flags, dict(us_large='over', bonds='near', us_small='near', international='under', cash='near'))

    def test_a_holding_outside_the_plan_and_a_plan_line_he_does_not_hold_both_show(self):
        held = [dict(asset_class='us_large', percent=90), dict(asset_class='gold', percent=10)]
        rows = {r['asset_class']: (r['have'], r['plan']) for r in state(choice=CHOICE, holdings=held)['comparison']}
        self.assertEqual((rows['gold'], rows['bonds'], rows['us_large']), ((10, 0), (0, 20), (90, 45)))

    def test_two_accounts_holding_the_same_kind_are_added(self):
        held = [dict(asset_class='us_large', percent=30), dict(asset_class='us_large', percent=20), dict(asset_class='bonds', percent=50)]
        rows = {r['asset_class']: r['have'] for r in state(choice=CHOICE, holdings=held)['comparison']}
        self.assertEqual((rows['us_large'], rows['bonds']), (50, 50))

    def test_no_holdings_on_record_says_so_instead_of_showing_zeros(self):
        for held in ([], [dict(asset_class='company_stock', percent=100)]):
            s = state(choice=CHOICE, holdings=held)
            self.assertEqual(s['stage'], 'plan')
            self.assertIsNone(s['comparison'])
            self.assertIn('No holdings are on record', s['comparison_note'])

    def test_goals_and_plan_are_listed_as_his_decisions(self):
        d = state(choice=CHOICE)['decisions']
        self.assertEqual((d['goals'], d['plan']['mix_id']), (ALL, 'middle'))


class OpinionsApart(TestCase):
    def test_opinions_are_marked_and_carry_source_and_date(self):
        for o in state(choice=CHOICE)['opinions']:
            self.assertIs(o['is_opinion'], True)
            self.assertEqual((o['source'], o['date']), ('Fundstrat', '2026-01-04'))

    def test_an_opinion_offers_review_or_ask_and_never_a_trade(self):
        self.assertEqual(OPINION_ACTIONS, ('review_later', 'ask_caesar'))
        for o in state(choice=CHOICE)['opinions']:
            self.assertEqual(o['actions'], OPINION_ACTIONS)
        source = inspect.getsource(investment_plan)
        for word in ("'buy'", "'sell'", "'trade'", "'order'", "'rebalance'"):
            self.assertNotIn(word, source)

    def test_leaving_a_list_is_not_a_reason_to_sell(self):
        notes = {o['id']: o['note'] for o in state()['opinions']}
        self.assertEqual(notes, dict(o1=None, o2=LEFT_LIST_NOTE))

    def test_opinions_never_change_the_plan_or_the_comparison(self):
        loud = OPINIONS + [dict(id='o9', kind='view', text='Bonds look poor.', source='Fundstrat', date='2026-01-05', asset_class='bonds')]
        a, b = state(choice=CHOICE, opinions=[]), state(choice=CHOICE, opinions=loud)
        self.assertEqual((a['comparison'], a['decisions']), (b['comparison'], b['decisions']))
        self.assertEqual(a['opinions'], [])

    def test_decisions_hold_no_opinions(self):
        d = state(choice=CHOICE)['decisions']
        self.assertEqual(set(d), {'goals', 'plan'})
        self.assertNotIn('Fundstrat', repr(d))

    def test_a_view_beside_the_plan_shows_his_numbers_not_the_sources(self):
        o3 = state(choice=CHOICE)['opinions'][-1]
        self.assertEqual((o3['asset_class'], o3['have'], o3['plan']), ('us_small', 5, 12))

    def test_no_view_on_company_stock_or_on_something_outside_plan_and_holdings(self):
        extra = [dict(id='o7', kind='view', text='x', source='Fundstrat', date='2026-01-05', asset_class='company_stock'),
                 dict(id='o8', kind='view', text='x', source='Fundstrat', date='2026-01-05', asset_class='crypto')]
        self.assertEqual(state(choice=CHOICE, opinions=extra)['opinions'], [])

    def test_an_opinion_with_no_source_or_date_is_hidden_and_counted(self):
        bad = [dict(OPINIONS[0], source=''), dict(OPINIONS[1], date='last week'), OPINIONS[0]]
        s = state(opinions=bad)
        self.assertEqual(([o['id'] for o in s['opinions']], s['opinions_hidden']), (['o1'], 2))
        with self.assertRaises(ValueError):
            state(opinions=[dict(OPINIONS[0], kind='tip')])

    def test_opinions_show_even_before_the_questions_are_answered(self):
        s = state(answers={})
        self.assertEqual((s['stage'], [o['id'] for o in s['opinions']]), ('questions', ['o1', 'o2']))


class Stages(TestCase):
    def test_every_stage_is_reachable_and_named(self):
        got = [state(answers={})['stage'], state(mixes=[])['stage'], state()['stage'], state(choice=CHOICE)['stage']]
        self.assertEqual(tuple(got), STAGES)

    def test_takes_no_work_reader(self):
        params = set(inspect.signature(plan_state).parameters)
        self.assertEqual(params, {'authorize', 'read_answers', 'read_mixes', 'read_choice', 'read_holdings', 'read_opinions'})
        self.assertIn('never call this from a Punch route', investment_plan.__doc__)
