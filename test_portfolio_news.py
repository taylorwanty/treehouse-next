from unittest import TestCase
from portfolio_news import portfolio_news, classify, merge, BIG, LABELS

YES = lambda: True
PORT = [dict(id='nimbus', name='Nimbus Farms', manager=None), dict(id='kestrel', name='Kestrel Freight', manager=None),
        dict(id='orbit', name='Orbit Labs', manager='Dana Whitfield'), dict(id='pine', name='Pinecone Health', manager='Marcus Bell')]


def alert(id, company_id, title, source='Example Wire', at='2026-01-05T06:00', url=None):
    return dict(id=id, company_id=company_id, title=title, source=source, at=at, url=url)


def news(alerts, port=PORT, **more):
    return portfolio_news(authorize=YES, read_alerts=lambda: list(alerts), read_portfolio=lambda: list(port), **more)


def ids(stories):
    return [s['id'] for s in stories]


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                portfolio_news(authorize=lambda: answer, read_alerts=lambda: calls.append('a') or [],
                               read_portfolio=lambda: calls.append('p') or [])
        self.assertEqual(calls, [])

    def test_bad_portfolio(self):
        with self.assertRaises(ValueError): news([], port=PORT + [dict(id='orbit', name='Again', manager=None)])
        for bad in ('', '  ', False, 0, ['Dana']):
            with self.assertRaises(ValueError): news([], port=[dict(id='x', name='X', manager=bad)])


class BigChange(TestCase):
    def test_the_six_kinds(self):
        cases = {
            'layoffs': ['Orbit Labs lays off 40 workers', 'Layoffs hit Orbit Labs', 'Orbit Labs cuts 120 jobs',
                        'Orbit Labs cuts 15% of staff', 'Orbit laid off a third of its team'],
            'leadership_exit': ['Nimbus Farms’ finance chief is leaving', 'Orbit Labs CEO steps down', 'Founder exits Orbit Labs',
                                'Orbit Labs chief revenue officer resigns', 'Departure of Orbit CFO announced'],
            'funding': ['Orbit Labs raises $40M Series B', 'Orbit Labs closes $12M seed round', 'Orbit Labs secures $5M in venture debt'],
            'acquisition': ['BigCo to buy Orbit Labs', 'Orbit Labs acquires Tiny Co', 'Orbit Labs acquired by BigCo', 'Orbit and Pine announce merger'],
            'lawsuit': ['Former staff file lawsuit against Orbit Labs', 'Orbit Labs sued over patents', 'Class action targets Orbit Labs'],
            'shutdown': ['Orbit Labs shuts down', 'Orbit Labs files for bankruptcy', 'Orbit Labs closes its doors', 'Orbit Labs to wind down'],
        }
        self.assertEqual(set(cases), set(BIG))
        self.assertEqual(set(LABELS), set(BIG))
        for kind, titles in cases.items():
            for t in titles:
                self.assertEqual(classify(t), kind, t)

    def test_routine_news_is_not_big(self):
        for t in ('Orbit Labs launches a new sensor', 'Orbit Labs named to a top 50 list', 'Orbit Labs hires a sales lead',
                  'Orbit Labs opens Seattle office', 'Interview: Orbit Labs CEO on robotics', 'Orbit Labs closes out a strong year',
                  'Orbit Labs president speaks at summit', 'Orbit Labs raises prices', 'Orbit Labs CEO lays out roadmap',
                  'Orbit Labs raises concerns about tariffs', '', None, 7):
            self.assertIsNone(classify(t), t)

    def test_worst_news_wins_when_a_headline_has_two(self):
        self.assertEqual(classify('Orbit Labs shuts down after failing to raise funding round'), 'shutdown')
        self.assertEqual(classify('Orbit Labs lays off staff as CEO resigns'), 'layoffs')
        self.assertEqual(classify('BigCo acquires Orbit Labs; founder to leave'), 'acquisition')


class Merge(TestCase):
    def test_same_headline_from_two_outlets_is_one_story(self):
        s = merge([alert(1, 'orbit', 'Orbit Labs launches a new sensor - Example Wire', at='2026-01-05T06:00'),
                   alert(2, 'orbit', 'Orbit Labs Launches a New Sensor', 'Sample Times', '2026-01-05T07:30')])
        self.assertEqual(len(s), 1)
        self.assertEqual((s[0]['id'], s[0]['at'], [x['source'] for x in s[0]['sources']]),
                         (1, '2026-01-05T06:00', ['Example Wire', 'Sample Times']))

    def test_same_link_is_one_story(self):
        s = merge([alert(1, 'orbit', 'Sensor news', url='https://example.com/a'), alert(2, 'orbit', 'Orbit sensor', 'Other', url='https://example.com/a')])
        self.assertEqual(ids(s), [1])

    def test_same_big_change_same_day_is_one_story(self):
        s = merge([alert(1, 'nimbus', 'Nimbus Farms’ finance chief is leaving', at='2026-01-05T06:00'),
                   alert(2, 'nimbus', 'Nimbus Farms CFO steps down', 'Sample Times', '2026-01-05T09:00'),
                   alert(3, 'nimbus', 'Nimbus Farms CFO steps down', 'Sample Times', '2026-01-05T09:05')])
        self.assertEqual((ids(s), s[0]['big'], len(s[0]['sources'])), ([1], 'leadership_exit', 2))

    def test_kept_apart(self):
        s = merge([alert(1, 'orbit', 'Orbit Labs CEO steps down', at='2026-01-05T06:00'),
                   alert(2, 'orbit', 'Orbit Labs CEO steps down again', at='2026-01-06T06:00'),  # another day
                   alert(3, 'orbit', 'Orbit Labs raises $40M', at='2026-01-05T06:00'),       # another kind
                   alert(4, 'pine', 'Pinecone Health CEO steps down', at='2026-01-05T06:00'),  # another company
                   alert(5, 'orbit', 'Orbit Labs opens Seattle office', at='2026-01-05T06:00'),
                   alert(6, 'orbit', 'Orbit Labs hires a sales lead', at='2026-01-05T06:00')])  # two routine stories, same day
        self.assertEqual(len(s), 6)

    def test_same_headline_different_company_is_not_merged(self):
        self.assertEqual(len(merge([alert(1, 'orbit', 'Robotics firms team up'), alert(2, 'pine', 'Robotics firms team up')])), 2)

    def test_routine_story_becomes_big_when_a_later_headline_says_so(self):
        s = merge([alert(1, 'orbit', 'Changes at Orbit Labs', url='https://example.com/a', at='2026-01-05T06:00'),
                   alert(2, 'orbit', 'Orbit Labs CEO resigns', 'Other', '2026-01-05T08:00', 'https://example.com/a'),
                   alert(3, 'orbit', 'Chief executive exits Orbit Labs', 'Third', '2026-01-05T09:00')])
        self.assertEqual((ids(s), s[0]['big'], len(s[0]['sources'])), ([1], 'leadership_exit', 3))

    def test_newest_first_and_order_of_input_does_not_matter(self):
        rows = [alert(1, 'orbit', 'A one', at='2026-01-03T06:00'), alert(2, 'orbit', 'B two', at='2026-01-05T06:00'),
                alert(3, 'orbit', 'C three', at='2026-01-04T06:00')]
        self.assertEqual(ids(merge(rows)), [2, 3, 1])
        self.assertEqual(merge(rows), merge(rows[::-1]))

    def test_outlet_name_only_cut_when_it_is_the_source(self):
        s = merge([alert(1, 'orbit', 'Orbit Labs - a profile', 'Example Wire'), alert(2, 'orbit', 'Orbit Labs', 'Other')])
        self.assertEqual(len(s), 2)

    def test_input_not_changed(self):
        rows = [alert(1, 'orbit', 'A'), alert(2, 'orbit', 'A', 'Other')]
        before = [dict(r) for r in rows]
        merge(rows)
        self.assertEqual(rows, before)


class Split(TestCase):
    ALERTS = [alert(1, 'nimbus', 'Nimbus Farms’ finance chief is leaving', at='2026-01-05T06:00'),
              alert(2, 'kestrel', 'Kestrel Freight opens a Reno depot', at='2026-01-05T05:00'),
              alert(3, 'orbit', 'Orbit Labs lays off 40 workers', at='2026-01-05T04:00'),
              alert(4, 'orbit', 'Orbit Labs named to a top 50 list', at='2026-01-04T04:00'),
              alert(5, 'pine', 'Pinecone Health hires a sales lead', at='2026-01-05T03:00'),
              alert(6, 'stranger', 'Some other company raises $1B', at='2026-01-05T03:00')]

    def test_yours_all_colleagues_big_only(self):
        r = news(self.ALERTS)
        self.assertEqual((ids(r['yours']), ids(r['colleagues_big']), r['colleagues_routine'], r['routine_count']),
                         ([1, 2], [3], [], 2))
        self.assertEqual(r['summary'], dict(yours=2, big_at_colleagues=1, managers=['Dana Whitfield']))

    def test_routine_behind_one_tap(self):
        r = news(self.ALERTS, show_routine=True)
        self.assertEqual((ids(r['colleagues_routine']), r['routine_count']), ([5, 4], 2))
        self.assertEqual(news(self.ALERTS, show_routine='yes')['colleagues_routine'], [])

    def test_company_not_in_portfolio_is_counted_never_shown(self):
        r = news(self.ALERTS, show_routine=True)
        self.assertEqual(r['not_in_portfolio'], 1)
        self.assertNotIn(6, ids(r['yours'] + r['colleagues_big'] + r['colleagues_routine']))

    def test_story_shape(self):
        r = news(self.ALERTS)
        self.assertEqual(r['yours'][0], dict(
            id=1, company_id='nimbus', company='Nimbus Farms', manager=None, title='Nimbus Farms’ finance chief is leaving',
            big='leadership_exit', label='Leadership exit', at='2026-01-05T06:00', heads_up=None,
            sources=[dict(source='Example Wire', url=None, at='2026-01-05T06:00')]))
        self.assertEqual((r['yours'][1]['big'], r['yours'][1]['label']), (None, None))

    def test_heads_up_is_offered_only_for_big_news_at_a_colleagues_company_and_needs_taylor(self):
        r = news(self.ALERTS, show_routine=True)
        self.assertEqual(r['colleagues_big'][0]['heads_up'], dict(to='Dana Whitfield', needs_taylor=True))
        for s in r['yours'] + r['colleagues_routine']:
            self.assertIsNone(s['heads_up'])

    def test_merged_before_counting(self):
        twice = self.ALERTS + [alert(7, 'orbit', 'Layoffs hit Orbit Labs', 'Sample Times', '2026-01-05T08:00'),
                               alert(8, 'nimbus', 'Nimbus Farms CFO departs', 'Sample Times', '2026-01-05T08:00')]
        r = news(twice)
        self.assertEqual(r['summary'], dict(yours=2, big_at_colleagues=1, managers=['Dana Whitfield']))
        self.assertEqual(len(r['colleagues_big'][0]['sources']), 2)

    def test_empty(self):
        r = news([])
        self.assertEqual(r, dict(yours=[], colleagues_big=[], colleagues_routine=[], routine_count=0, not_in_portfolio=0,
                                 unreadable=0,  # added by the break-it review, Dec 24
                                 summary=dict(yours=0, big_at_colleagues=0, managers=[])))
        self.assertEqual(news(self.ALERTS, port=[])['not_in_portfolio'], 6)
