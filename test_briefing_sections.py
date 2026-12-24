import copy
from unittest import TestCase
from briefing_sections import briefing, open_briefing, SECTIONS, LABELS, WHY

YES = lambda: True
DAY = '2026-12-24'
PUBLISHED = '2026-12-24T06:10'
NOW = '2026-12-24T07:40'
# Made-up companies and stories throughout, the prototype's.


def funded(company_id, name, round='$18M Series A', lead='Tidewater Ventures', source='Term sheet newsletter',
           story_ids=(), **more):
    got = dict(id='f-' + company_id, company_id=company_id, name=name, round=round, lead=lead, source=source,
               story_ids=list(story_ids))
    got.update(more)
    return got


def port(id, company_id, company, title, manager=None, big=None, **more):
    """A story as portfolio_news.portfolio_news() hands it back."""
    return dict(id=id, company_id=company_id, company=company, manager=manager, title=title, big=big,
                label={'layoffs': 'Layoffs', 'funding': 'Funding', 'leadership_exit': 'Leadership exit'}.get(big),
                at='2026-12-24T05:30', sources=[dict(source='Google News alert', url=None, at='2026-12-24T05:30')],
                heads_up=None, **more)


def story(id, title, kind='Defense', source='Defense newsletter', company_id=None, **more):
    return dict(id=id, title=title, kind=kind, source=source, company_id=company_id, **more)


HARBOR = funded('harbor', 'Harbor Robotics', story_ids=['n1'])
LATTICE = funded('lattice', 'Lattice Forge', round='$6M seed', lead='Keel Seed Fund', source='Deep tech newsletter',
                 story_ids=['n3'])
N1 = story('n1', 'Harbor Robotics raises $18M Series A for port inspection', kind='Funding',
           source='Term sheet newsletter', company_id='harbor')
N3 = story('n3', 'Lattice Forge closes $6M seed for metal 3D printing', kind='Funding',
           source='Deep tech newsletter', company_id='lattice')
N5 = story('n5', 'Navy opens $40M call for autonomous inspection')
N7 = port('n7', 'kestrel', 'Kestrel Optics', 'Kestrel Optics wins a $12M Air Force contract')
N8 = port('n8', 'nimbus', 'Nimbus Farms', 'Nimbus Farms\u2019 finance chief is leaving', big='leadership_exit')
N9 = port('n9', 'marlow', 'Marlow Systems', 'Marlow Systems cuts a fifth of its staff', manager='Dana Whitfield',
          big='layoffs')
N10 = story('n10', 'Cascade Aerospace opens a second plant', kind='Portfolio', source='Google News alert',
            company_id='cinder')


def edition(**more):
    """The prototype's morning: two funded companies, three portfolio stories, the day's work stories."""
    got = dict(day=DAY, published_at=PUBLISHED, read_at=None, funded=[HARBOR, LATTICE],
               portfolio=dict(yours=[N7, N8], colleagues_big=[N9], colleagues_routine=[], routine_count=1),
               portfolio_ids=['kestrel', 'nimbus', 'marlow', 'cinder'], stories=[N1, N3, N5, N10])
    got.update(more)
    return got


def page(data='usual', day=DAY):
    data = edition() if data == 'usual' else data
    return briefing(authorize=YES, read_briefing=lambda d: copy.deepcopy(data), day=day)


def rows(got, key):
    return next((s['rows'] for s in got['sections'] if s['key'] == key), None)


def ids(got, key):
    return [r.get('id', r.get('company_id')) for r in rows(got, key) or []]


class Owner(TestCase):
    def test_owner_is_checked_before_anything_is_read(self):
        def never(day):
            raise AssertionError('read before the owner check')
        for answer in (False, None, 'yes', 1):
            with self.assertRaises(PermissionError):
                briefing(authorize=lambda: answer, read_briefing=never, day=DAY)
            with self.assertRaises(PermissionError):
                open_briefing(authorize=lambda: answer, read_briefing=never, day=DAY, now=NOW)

    def test_it_reads_once_for_the_day_asked(self):
        asked = []

        def read(day):
            asked.append(day)
            return edition()
        briefing(authorize=YES, read_briefing=read, day=DAY)
        open_briefing(authorize=YES, read_briefing=read, day=DAY, now=NOW)
        self.assertEqual(asked, [DAY, DAY])

    def test_the_reader_s_records_are_not_changed(self):
        data = edition()
        before = copy.deepcopy(data)
        briefing(authorize=YES, read_briefing=lambda d: data, day=DAY)
        open_briefing(authorize=YES, read_briefing=lambda d: data, day=DAY, now=NOW)
        self.assertEqual(data, before)


class ThreeGroupsInOrder(TestCase):
    def test_the_prototype_s_morning(self):
        got = page()
        self.assertEqual([s['key'] for s in got['sections']], list(SECTIONS))
        self.assertEqual([s['label'] for s in got['sections']], ['Funded companies', 'Your portfolio', 'Other stories'])
        self.assertEqual(ids(got, 'funded'), ['harbor', 'lattice'])
        self.assertEqual(ids(got, 'portfolio'), ['n7', 'n8', 'n9'])
        self.assertEqual(ids(got, 'other'), ['n5'])
        self.assertEqual(got['counts'], dict(funded=2, portfolio=3, other=1))
        self.assertEqual((got['side'], got['agent'], got['day'], got['ran']), ('work', 'punch', DAY, True))

    def test_the_order_does_not_follow_the_order_things_arrive_in(self):
        data = edition()
        shuffled = dict((k, data[k]) for k in reversed(list(data)))
        self.assertEqual([s['key'] for s in page(shuffled)['sections']], list(SECTIONS))

    def test_a_group_with_nothing_in_it_is_left_out(self):
        got = page(edition(funded=[], stories=[N5]))
        self.assertEqual([s['key'] for s in got['sections']], ['portfolio', 'other'])
        got = page(edition(portfolio=dict(yours=[], colleagues_big=[], routine_count=0)))
        self.assertEqual([s['key'] for s in got['sections']], ['funded', 'other'])
        got = page(edition(stories=[]))
        self.assertEqual([s['key'] for s in got['sections']], ['funded', 'portfolio'])
        self.assertEqual(got['counts']['other'], 0)

    def test_missing_lists_are_empty_groups(self):
        got = page(dict(day=DAY, published_at=PUBLISHED))
        self.assertEqual((got['sections'], got['ran'], got['line'], got['lead_story']), ([], True, None, None))

    def test_each_group_keeps_the_briefing_s_own_order(self):
        got = page(edition(funded=[LATTICE, HARBOR],
                           stories=[story('b', 'Second story'), story('a', 'First story')]))
        self.assertEqual(ids(got, 'funded'), ['lattice', 'harbor'])
        self.assertEqual(ids(got, 'other'), ['b', 'a'])

    def test_his_own_companies_come_before_colleagues_big_changes(self):
        got = page(edition(portfolio=dict(yours=[N8], colleagues_big=[N9], routine_count=0)))
        self.assertEqual([(r['id'], r['manager']) for r in rows(got, 'portfolio')],
                         [('n8', None), ('n9', 'Dana Whitfield')])

    def test_a_funded_row_reads_as_the_prototype_s(self):
        row = rows(page(), 'funded')[0]
        self.assertEqual(row, dict(company_id='harbor', name='Harbor Robotics', round='$18M Series A',
                                   lead='Tidewater Ventures', line='$18M Series A \u00b7 Led by Tidewater Ventures',
                                   sources=['Term sheet newsletter'], story_ids=['n1']))

    def test_a_funded_row_with_no_lead_or_no_size_says_only_what_is_known(self):
        got = page(edition(funded=[funded('a', 'Alder', lead=None), funded('b', 'Birch', round=None),
                                   funded('c', 'Cedar', round=None, lead=None)]))
        self.assertEqual([r['line'] for r in rows(got, 'funded')], ['$18M Series A', 'Led by Tidewater Ventures', None])

    def test_a_portfolio_row_keeps_what_the_portfolio_rules_said(self):
        row = rows(page(), 'portfolio')[2]
        self.assertEqual(row, dict(id='n9', title='Marlow Systems cuts a fifth of its staff', company_id='marlow',
                                   company='Marlow Systems', manager='Dana Whitfield', big='layoffs', label='Layoffs',
                                   source='Google News alert', sources=['Google News alert']))

    def test_an_other_row(self):
        self.assertEqual(rows(page(), 'other')[0],
                         dict(id='n5', title='Navy opens $40M call for autonomous inspection', company_id=None,
                              kind='Defense', source='Defense newsletter', sources=['Defense newsletter']))


class NothingListedTwice(TestCase):
    def test_no_story_id_and_no_company_appears_twice_on_the_page(self):
        got = page(edition(stories=[N1, N3, N5, N10, dict(N7, kind='Portfolio'), N5]))
        seen = [r['id'] for key in ('portfolio', 'other') for r in rows(got, key)]
        seen += [i for r in rows(got, 'funded') for i in r['story_ids']]
        self.assertEqual(len(seen), len(set(seen)))
        companies = [r['company_id'] for r in rows(got, 'funded')]
        self.assertEqual(len(companies), len(set(companies)))

    def test_a_round_s_own_story_is_not_repeated_under_other_stories(self):
        got = page()
        self.assertNotIn('n1', ids(got, 'other'))
        self.assertIn(dict(id='n1', section='other', why='story_shown_above'), got['dropped'])

    def test_a_funding_story_about_a_funded_company_is_the_same_news_even_under_another_id(self):
        again = story('x9', 'Harbor Robotics lands $18M to inspect ports', kind='Funding', company_id='harbor')
        got = page(edition(stories=[again, N5]))
        self.assertEqual(ids(got, 'other'), ['n5'])
        self.assertIn(dict(id='x9', section='other', why='round_shown_above'), got['dropped'])

    def test_other_news_about_a_funded_company_is_still_shown(self):
        """The prototype lists the Navy call although it bears on Harbor Robotics."""
        got = page(edition(stories=[dict(N5, company_id='harbor')]))
        self.assertEqual(ids(got, 'other'), ['n5'])

    def test_a_funding_story_about_a_company_that_is_not_listed_as_funded_is_not_lost(self):
        far = story('n20', 'Quay Motors raises $90M Series E', kind='Funding', company_id='quay')
        self.assertEqual(ids(page(edition(stories=[far])), 'other'), ['n20'])

    def test_one_company_in_two_newsletters_is_one_row_with_both_sources(self):
        twice = funded('harbor', 'Harbor Robotics', source='Deep tech newsletter', story_ids=['n1', 'n1b'], id='f2')
        got = page(edition(funded=[HARBOR, LATTICE, twice]))
        self.assertEqual(ids(got, 'funded'), ['harbor', 'lattice'])
        row = rows(got, 'funded')[0]
        self.assertEqual((row['sources'], row['story_ids']),
                         (['Term sheet newsletter', 'Deep tech newsletter'], ['n1', 'n1b']))
        self.assertIn(dict(id='f2', section='funded', why='same_company'), got['dropped'])
        self.assertEqual(got['counts']['funded'], 2)

    def test_the_same_source_twice_is_named_once(self):
        got = page(edition(funded=[HARBOR, dict(HARBOR, id='f2')]))
        self.assertEqual(rows(got, 'funded')[0]['sources'], ['Term sheet newsletter'])

    def test_a_portfolio_story_is_not_repeated_under_other_stories(self):
        got = page(edition(stories=[N5, story('n7', N7['title'], kind='Portfolio', company_id='kestrel')]))
        self.assertEqual(ids(got, 'other'), ['n5'])
        self.assertIn(dict(id='n7', section='other', why='story_shown_above'), got['dropped'])

    def test_the_same_headline_under_another_id_is_one_story(self):
        got = page(edition(portfolio_ids=[], stories=[N5, story('z1', '  KESTREL OPTICS wins a $12M Air Force contract!')]))
        self.assertEqual(ids(got, 'other'), ['n5'])
        got = page(edition(stories=[N5, story('z2', 'Navy opens $40M call for autonomous inspection.')]))
        self.assertEqual(ids(got, 'other'), ['n5'])

    def test_a_portfolio_company_that_raised_is_listed_once_under_funded_companies(self):
        """Filled in order: the round is shown above, so its story is not shown again below."""
        raised = port('n30', 'kestrel', 'Kestrel Optics', 'Kestrel Optics raises $30M Series B', big='funding')
        got = page(edition(funded=[funded('kestrel', 'Kestrel Optics', round='$30M Series B', story_ids=[])],
                           portfolio=dict(yours=[raised, N7], colleagues_big=[], routine_count=0)))
        self.assertEqual(ids(got, 'funded'), ['kestrel'])
        self.assertEqual(ids(got, 'portfolio'), ['n7'])          # its other news stays
        self.assertIn(dict(id='n30', section='portfolio', why='round_shown_above'), got['dropped'])

    def test_a_routine_story_at_a_colleague_s_company_does_not_come_back_as_an_other_story(self):
        got = page()
        self.assertNotIn('n10', ids(got, 'other'))
        self.assertIn(dict(id='n10', section='other', why='portfolio_rules'), got['dropped'])
        self.assertEqual(got['routine_count'], 1)

    def test_every_reason_given_is_a_known_one(self):
        got = page(edition(funded=[HARBOR, dict(HARBOR, id='f2'), LATTICE], stories=[N1, N3, N5, N10, N5]))
        self.assertTrue(got['dropped'])
        for d in got['dropped']:
            self.assertIn(d['why'], WHY)
            self.assertIn(d['section'], SECTIONS)

    def test_nothing_is_dropped_without_being_counted(self):
        data = edition(stories=[N1, N3, N5, N10, N5])
        got = page(data)
        given = len(data['funded']) + len(data['portfolio']['yours']) + len(data['portfolio']['colleagues_big']) \
            + len(data['stories'])
        self.assertEqual(sum(got['counts'].values()) + len(got['dropped']), given)


class TheLine(TestCase):
    def test_the_home_card_s_line_is_the_prototype_s(self):
        got = page()
        self.assertEqual(got['line'], '2 funded, 3 on your portfolio')
        self.assertEqual(got['unread_line'], 'Not read yet \u00b7 2 funded companies')

    def test_parts_with_nothing_are_left_off(self):
        self.assertEqual(page(edition(funded=[]))['line'], '3 on your portfolio')
        self.assertEqual(page(edition(funded=[]))['unread_line'], 'Not read yet')
        self.assertEqual(page(edition(funded=[HARBOR]))['unread_line'], 'Not read yet \u00b7 1 funded company')
        none = dict(yours=[], colleagues_big=[], routine_count=0)
        self.assertEqual(page(edition(portfolio=none))['line'], '2 funded')
        self.assertEqual(page(edition(funded=[], portfolio=none, stories=[N5]))['line'], '1 story')
        self.assertEqual(page(edition(funded=[], portfolio=none, stories=[N5, story('a', 'Another')]))['line'],
                         '2 stories')

    def test_once_read_it_says_read(self):
        got = page(edition(read_at='2026-12-24T06:45'))
        self.assertEqual((got['line'], got['unread_line'], got['read'], got['read_at']),
                         ('Read', None, True, '2026-12-24T06:45'))

    def test_published_and_read_are_what_the_work_rhythm_reader_is_asked_for(self):
        import work_rhythm
        got = page()
        self.assertEqual((got['published'], got['read']), (True, False))
        self.assertIn("'briefing': {'published': bool, 'read': bool}", work_rhythm.work_rhythm.__doc__)

    def test_the_lead_story_is_the_first_on_the_page(self):
        self.assertEqual(page()['lead_story'], 'n1')
        self.assertEqual(page(edition(funded=[]))['lead_story'], 'n7')
        self.assertEqual(page(edition(funded=[], portfolio={}, stories=[N5]))['lead_story'], 'n5')
        self.assertIsNone(page(edition(funded=[funded('a', 'Alder')]))['lead_story'])   # a round with no story


class NoBriefing(TestCase):
    def test_a_day_with_none_has_no_page_not_an_empty_one(self):
        got = page(None)
        self.assertEqual((got['ran'], got['published'], got['read'], got['sections'], got['line'], got['unread_line']),
                         (False, False, None, [], None, None))
        self.assertEqual((got['side'], got['agent'], got['day']), ('work', 'punch', DAY))

    def test_another_day_s_briefing_is_not_shown_as_this_day_s(self):
        with self.assertRaises(ValueError):
            page(edition(day='2026-12-23'))
        with self.assertRaises(ValueError):
            page(day='2026-12-25')

    def test_a_past_briefing_is_read_by_its_own_day(self):
        old = edition(day='2026-12-22', published_at='2026-12-22T06:10')
        self.assertEqual(page(old, day='2026-12-22')['counts']['funded'], 2)


class Opening(TestCase):
    def open(self, data='usual', now=NOW, day=DAY):
        data = edition() if data == 'usual' else data
        return open_briefing(authorize=YES, read_briefing=lambda d: copy.deepcopy(data), day=day, now=now)

    def test_opening_it_counts_as_reading_it(self):
        got = self.open()
        self.assertEqual(got['change'], dict(mark='read', day=DAY, read_at=NOW, side='work', agent='punch'))
        self.assertEqual((got['page']['read'], got['page']['read_at'], got['page']['line'], got['page']['unread_line']),
                         (True, NOW, 'Read', None))
        self.assertEqual(ids(got['page'], 'funded'), ['harbor', 'lattice'])

    def test_opening_it_again_changes_nothing_and_keeps_the_first_time(self):
        got = self.open(edition(read_at='2026-12-24T06:45'))
        self.assertIsNone(got['change'])
        self.assertEqual(got['page']['read_at'], '2026-12-24T06:45')

    def test_no_briefing_no_change(self):
        got = self.open(None)
        self.assertEqual((got['change'], got['page']['ran']), (None, False))

    def test_a_past_briefing_opened_days_later(self):
        old = edition(day='2026-12-22', published_at='2026-12-22T06:10')
        got = self.open(old, day='2026-12-22')
        self.assertEqual((got['change']['day'], got['change']['read_at']), ('2026-12-22', NOW))

    def test_it_cannot_be_opened_before_it_was_published(self):
        with self.assertRaises(ValueError):
            self.open(now='2026-12-24T06:00')

    def test_it_only_hands_back_the_change_and_saves_nothing(self):
        data = edition()
        open_briefing(authorize=YES, read_briefing=lambda d: data, day=DAY, now=NOW)
        self.assertIsNone(data['read_at'])

    def test_now_must_be_written_as_a_time(self):
        for bad in ('2026-12-24 07:40', '2026-12-24', '07:40', '2026-12-24T07:40:00', None):
            with self.assertRaises(ValueError):
                self.open(now=bad)


class WorkOnly(TestCase):
    def test_anything_marked_personal_is_refused(self):
        personal = dict(side='personal')
        cases = (edition(side='personal'),
                 edition(funded=[dict(HARBOR, **personal)]),
                 edition(portfolio=dict(yours=[dict(N7, **personal)], colleagues_big=[], routine_count=0)),
                 edition(portfolio=dict(yours=[], colleagues_big=[dict(N9, **personal)], routine_count=0)),
                 edition(stories=[story('n2', 'Trade talks resume after a two-month pause', kind='The Economist',
                                        side='personal')]))
        for data in cases:
            with self.assertRaises(ValueError):
                page(data)

    def test_a_personal_story_is_refused_even_when_it_would_have_been_left_out(self):
        with self.assertRaises(ValueError):
            page(edition(stories=[dict(N1, side='personal')]))

    def test_records_marked_work_or_not_marked_are_taken(self):
        marked = edition(side='work', funded=[dict(HARBOR, side='work')], stories=[dict(N5, side='work')])
        self.assertEqual(page(marked)['counts'], dict(funded=1, portfolio=3, other=1))

    def test_the_file_reaches_nothing_and_imports_no_other_module(self):
        import re
        from pathlib import Path
        source = Path(__file__).with_name('briefing_sections.py').read_text()
        self.assertEqual(re.findall(r'^(?:from|import) (\w+)', source, re.M), ['re', 'datetime'])
        for word in ('open(', 'requests', 'urllib', 'socket', 'subprocess', 'smtplib'):
            self.assertNotIn(word, source.replace('open_briefing(', ''))


class BadRecords(TestCase):
    def test_times_and_dates_must_be_written_the_shared_way(self):
        for bad in ('2026-12-24 06:10', '2026-12-24', '06:10', None):
            with self.assertRaises((ValueError, KeyError)):
                page(edition(published_at=bad))
        with self.assertRaises(ValueError):
            page(edition(read_at='this morning'))
        for bad in ('20261224', '2026-02-30', '12/24/2026'):
            with self.assertRaises(ValueError):
                page(day=bad)

    def test_read_before_published_is_refused(self):
        with self.assertRaises(ValueError):
            page(edition(read_at='2026-12-24T06:00'))

    def test_a_company_or_story_with_no_name_is_refused_not_shown_blank(self):
        with self.assertRaises(ValueError):
            page(edition(funded=[funded('a', '  ')]))
        with self.assertRaises(ValueError):
            page(edition(stories=[story('a', ' ')]))

    def test_shapes_that_are_not_records(self):
        for data in ('briefing', [], edition(portfolio=[N7]), edition(funded=['harbor']), edition(stories=['n5'])):
            with self.assertRaises(ValueError):
                page(data)
        for bad in (-1, True, '2'):
            with self.assertRaises(ValueError):
                page(edition(portfolio=dict(yours=[], colleagues_big=[], routine_count=bad)))

    def test_labels_cover_the_three(self):
        self.assertEqual(tuple(LABELS), SECTIONS)


class WithPortfolioNews(TestCase):
    """What portfolio_news.py returns is laid out here unchanged. Made-up alerts."""

    def test_its_result_is_the_portfolio_group(self):
        import portfolio_news
        port_list = [dict(id='kestrel', name='Kestrel Optics', manager=None),
                     dict(id='marlow', name='Marlow Systems', manager='Dana Whitfield'),
                     dict(id='cinder', name='Cascade Aerospace', manager='Raj Mehta')]
        alerts = [dict(id='n7', company_id='kestrel', title='Kestrel Optics wins a $12M Air Force contract',
                       source='Example Wire', url=None, at='2026-12-24T05:00'),
                  dict(id='n9', company_id='marlow', title='Marlow Systems cuts a fifth of its staff',
                       source='Example Wire', url=None, at='2026-12-24T05:10'),
                  dict(id='n9b', company_id='marlow', title='Marlow Systems lays off 20% of workforce',
                       source='Example Daily', url=None, at='2026-12-24T05:40'),
                  dict(id='n10', company_id='cinder', title='Cascade Aerospace opens a second plant',
                       source='Example Wire', url=None, at='2026-12-24T05:20')]
        news = portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: alerts, read_portfolio=lambda: port_list)
        got = page(edition(portfolio=news, portfolio_ids=[c['id'] for c in port_list],
                           stories=[N5, story('n10', 'Cascade Aerospace opens a second plant', company_id='cinder')]))
        self.assertEqual(ids(got, 'portfolio'), ['n7', 'n9'])
        self.assertEqual(rows(got, 'portfolio')[1]['sources'], ['Example Wire', 'Example Daily'])
        self.assertEqual(ids(got, 'other'), ['n5'])
        self.assertEqual(got['routine_count'], 1)
