"""Tests for news_feed.py. The prototype's made-up stories; nothing is fetched."""
import inspect
from unittest import TestCase

import news_feed as m

YES = lambda: True
NOW = '2026-12-24T14:00'


def story(id, side, kind, at, **more):
    return dict(dict(id=id, side=side, kind=kind, title='Story ' + id, at='2026-12-24T' + at, read=False,
                     saved=False), **more)


def stories():
    return [
        story('n1', 'work', 'Funding', '06:10'),
        story('n2', 'personal', 'The Economist', '06:30'),
        story('n3', 'work', 'Funding', '06:11'),
        story('n4', 'personal', 'Fundstrat', '07:00'),
        story('n5', 'work', 'Defense', '06:12'),
        story('n7', 'work', 'Portfolio', '06:13', manager=None, big=None),
        story('n8', 'work', 'Portfolio', '06:14', manager=None, big='leadership_exit'),
        story('n9', 'work', 'Portfolio', '06:15', manager='Dana Whitfield', big='layoffs'),
        story('n10', 'work', 'Portfolio', '06:16', manager='Raj Mehta', big=None),
        story('n11', 'personal', 'Headline', '11:02', headline=True, expires='2026-12-25T07:00'),
    ]


def reader(items=None, calls=None):
    items = stories() if items is None else items

    def read_stories(side):
        if calls is not None:
            calls.append(side)
        return [dict(s) for s in items if s['side'] in (side, 'both')]
    return read_stories


def news(scope='all', show='All', items=None, now=NOW, calls=None):
    return m.news_list(authorize=YES, read_stories=reader(items, calls), scope=scope, now=now, show=show)


def ids(got):
    return [r['id'] for r in got['rows']]


def change(items, id, **fields):
    return [dict(s, **fields) if s['id'] == id else s for s in items]


class Filters(TestCase):
    def test_all_then_portfolio_then_the_kinds_with_a_story_then_saved(self):
        self.assertEqual(news()['filters'], ['All', 'Portfolio', 'Fundstrat', 'The Economist', 'Defense', 'Funding',
                                             'Saved'])

    def test_each_scope_offers_only_its_own_kinds(self):
        self.assertEqual(news('work')['filters'], ['All', 'Portfolio', 'Defense', 'Funding', 'Saved'])
        self.assertEqual(news('personal')['filters'], ['All', 'Fundstrat', 'The Economist', 'Saved'])

    def test_a_kind_filter_shows_that_kind_only(self):
        self.assertEqual(ids(news(show='Funding')), ['n3', 'n1'])
        self.assertEqual(ids(news(show='The Economist')), ['n2'])

    def test_a_filter_that_is_not_offered_gives_all(self):
        for show in ('Sports', 'Headline', 'Portfolio', None, 'all'):
            got = news('personal', show=show)
            self.assertEqual((got['show'], ids(got)), ('All', ['n4', 'n2']), show)

    def test_all_is_newest_first(self):
        self.assertEqual(ids(news()), ['n4', 'n2', 'n9', 'n8', 'n7', 'n5', 'n3', 'n1'])

    def test_stories_at_the_same_minute_keep_one_order(self):
        items = [story('a', 'work', 'Funding', '06:10'), story('b', 'work', 'Funding', '06:10')]
        self.assertEqual(ids(news(items=items)), ids(news(items=items[::-1])))

    def test_a_kind_named_like_a_fixed_filter_is_refused(self):
        for kind in ('All', 'Saved', '', '   ', 'x' * 41, None):
            with self.assertRaises(ValueError):
                news(items=[story('a', 'work', kind, '06:10')])

    def test_kind_and_title_are_tidied(self):
        got = news(items=[dict(story('a', 'work', '  Funding ', '06:10'), title=' Two   spaces ')])
        self.assertEqual((got['filters'], got['rows'][0]['title']), (['All', 'Funding', 'Saved'], 'Two spaces'))

    def test_no_stories_at_all(self):
        got = news(items=[])
        self.assertEqual((got['filters'], got['rows'], got['empty'], got['new'], got['saved']),
                         (['All', 'Saved'], [], m.NOTHING, 0, 0))

    def test_past_briefings_sit_under_all_when_work_is_showing(self):
        self.assertTrue(news('all')['past_briefings'])
        self.assertTrue(news('work')['past_briefings'])
        self.assertFalse(news('personal')['past_briefings'])
        self.assertFalse(news('work', show='Funding')['past_briefings'])


class Portfolio(TestCase):
    def test_his_companies_show_all_and_a_colleagues_only_big_changes(self):
        got = news('work', show='Portfolio')
        self.assertEqual(ids(got), ['n9', 'n8', 'n7'])
        self.assertEqual(got['routine_hidden'], 1)
        self.assertTrue(got['grouped'])
        self.assertFalse(news('work')['grouped'])

    def test_a_row_says_whose_company_it_is(self):
        rows = {r['id']: r['whose'] for r in news('work')['rows']}
        self.assertEqual((rows['n7'], rows['n9'], rows['n1']), ('yours', 'Dana Whitfield', None))

    def test_only_routine_news_at_colleagues_means_no_portfolio_filter(self):
        got = news('work', items=[story('n10', 'work', 'Portfolio', '06:16', manager='Raj Mehta', big=None)])
        self.assertEqual((got['filters'], got['rows'], got['routine_hidden']), (['All', 'Saved'], [], 1))

    def test_portfolio_news_is_never_personal(self):
        with self.assertRaises(ValueError):
            news(items=[story('p', 'personal', 'Portfolio', '06:16', manager=None)])

    def test_a_manager_must_be_a_name(self):
        for manager in ('', '  ', 7):
            with self.assertRaises(ValueError):
                news(items=[story('p', 'work', 'Portfolio', '06:16', manager=manager)])

    def test_a_story_from_portfolio_news_py_reads_as_it_is(self):
        import portfolio_news
        got = portfolio_news.portfolio_news(
            authorize=YES, read_portfolio=lambda: [dict(id='c1', name='Kestrel Optics', manager=None),
                                                   dict(id='c2', name='Marlow Systems', manager='Dana Whitfield')],
            read_alerts=lambda: [dict(id='a1', company_id='c1', title='Kestrel Optics wins a contract',
                                      source='Alert', url='https://example.com/a', at='2026-12-24T06:00'),
                                 dict(id='a2', company_id='c2', title='Marlow Systems opens an office',
                                      source='Alert', url='https://example.com/b', at='2026-12-24T06:05')],
            show_routine=True)
        items = [dict(s, side='work', kind='Portfolio')
                 for s in got['yours'] + got['colleagues_routine']]
        out = news('work', items=items)
        self.assertEqual(([r['whose'] for r in out['rows']], out['routine_hidden']), (['yours'], 1))


class SavedAndRead(TestCase):
    def test_new_until_read(self):
        items = change(stories(), 'n1', read=True)
        rows = {r['id']: r for r in news(items=items)['rows']}
        self.assertEqual((rows['n1']['state'], rows['n1']['read'], rows['n3']['state'], rows['n3']['read']),
                         ('Read', True, 'New', False))
        self.assertEqual(news(items=items)['new'], 7)

    def test_saved_filter_lists_saved_stories_and_all_marks_them(self):
        items = change(change(stories(), 'n3', saved=True, read=True),
                       'n2', saved=True, read=True)
        got = news(items=items, show='Saved')
        self.assertEqual((ids(got), got['saved'], got['empty']), (['n2', 'n3'], 2, None))
        self.assertEqual([r['id'] for r in news(items=items)['rows'] if r['saved']], ['n2', 'n3'])

    def test_saved_keeps_to_the_scope(self):
        items = change(change(stories(), 'n3', saved=True), 'n2', saved=True)
        self.assertEqual(ids(news('work', items=items, show='Saved')), ['n3'])
        self.assertEqual(ids(news('personal', items=items, show='Saved')), ['n2'])

    def test_nothing_saved_says_how_to_save(self):
        got = news(show='Saved')
        self.assertEqual((got['show'], got['rows'], got['empty']), ('Saved', [], m.NOTHING_SAVED))

    def test_saved_lists_from_the_same_stories_as_all_as_the_prototype_does(self):
        """The prototype filters Saved out of the list All shows, so a saved routine story at a
        colleague's company is not under Saved. Kept as shown; raised under Later ideas."""
        items = change(stories(), 'n10', saved=True, read=True)
        got = news('work', items=items, show='Saved')
        self.assertEqual((ids(got), got['saved'], got['empty']), ([], 0, m.NOTHING_SAVED))
        self.assertNotIn('n10', ids(news('work', items=items)))
        self.assertEqual(got['routine_hidden'], 1)

    def test_opening_a_story_returns_one_read_mark(self):
        got = m.open_story(authorize=YES, read_stories=reader(), scope='all', story_id='n1', now=NOW)
        self.assertEqual(got['change'], dict(mark='read', id='n1', at=NOW, keep_with=['work']))
        self.assertEqual((got['story']['state'], got['leaves_home']), ('Read', False))

    def test_opening_it_again_changes_nothing(self):
        items = change(stories(), 'n1', read=True)
        got = m.open_story(authorize=YES, read_stories=reader(items), scope='all', story_id='n1', now=NOW)
        self.assertIsNone(got['change'])
        self.assertEqual(got['story']['state'], 'Read')

    def test_save_then_a_second_tap_removes_it(self):
        args = dict(authorize=YES, scope='all', story_id='n2', now=NOW)
        got = m.toggle_saved(read_stories=reader(), **args)
        self.assertEqual(got['change'], dict(mark='saved', id='n2', at=NOW, keep_with=['personal']))
        self.assertEqual((got['toast'], got['story']['saved']), ('Saved', True))
        after = change(stories(), 'n2', saved=True)
        got = m.toggle_saved(read_stories=reader(after), **args)
        self.assertEqual(got['change'], dict(mark='not_saved', id='n2', at=NOW, keep_with=['personal']))
        self.assertEqual((got['toast'], got['story']['saved']), ('Removed from saved', False))

    def test_the_readers_records_are_not_changed(self):
        items = stories()
        before = [dict(s) for s in items]
        m.open_story(authorize=YES, read_stories=lambda side: [s for s in items if s['side'] == side],
                     scope='all', story_id='n1', now=NOW)
        m.toggle_saved(authorize=YES, read_stories=lambda side: [s for s in items if s['side'] == side],
                       scope='all', story_id='n1', now=NOW)
        self.assertEqual(items, before)

    def test_an_unknown_story_and_one_from_the_other_scope(self):
        for scope, story_id in (('all', 'zzz'), ('personal', 'n1'), ('work', 'n2')):
            for fn in (m.open_story, m.toggle_saved):
                with self.assertRaises(ValueError):
                    fn(authorize=YES, read_stories=reader(), scope=scope, story_id=story_id, now=NOW)


class Headline(TestCase):
    def test_an_unread_headline_is_on_home_and_not_in_news(self):
        got = news()
        self.assertNotIn('n11', ids(got))
        self.assertNotIn('Headline', got['filters'])
        self.assertEqual(got['on_home'], 1)

    def test_once_read_it_is_in_news(self):
        got = news(items=change(stories(), 'n11', read=True))
        self.assertEqual(ids(got)[0], 'n11')
        self.assertIn('Headline', got['filters'])
        self.assertEqual((got['on_home'], got['rows'][0]['headline'], got['rows'][0]['state']), (0, True, 'Read'))

    def test_once_its_time_on_home_ends_it_is_in_news_as_new(self):
        got = news(now='2026-12-25T07:00')
        row = [r for r in got['rows'] if r['id'] == 'n11'][0]
        self.assertEqual((row['state'], got['on_home']), ('New', 0))
        self.assertEqual(news(now='2026-12-25T06:59')['on_home'], 1)

    def test_opening_it_from_home_moves_it_to_news(self):
        got = m.open_story(authorize=YES, read_stories=reader(), scope='personal', story_id='n11', now=NOW)
        self.assertTrue(got['leaves_home'])
        self.assertEqual(got['change']['at'], NOW)
        after = change(stories(), 'n11', read=True)
        self.assertIn('n11', ids(news('personal', items=after)))

    def test_it_cannot_be_saved_before_it_is_opened(self):
        with self.assertRaises(ValueError):
            m.toggle_saved(authorize=YES, read_stories=reader(), scope='all', story_id='n11', now=NOW)

    def test_it_is_not_shown_to_the_work_scope_when_it_is_personal(self):
        got = news('work', items=change(stories(), 'n11', read=True))
        self.assertNotIn('n11', ids(got))

    def test_the_headline_check_s_headline_reads_as_it_is(self):
        from tools import headline_check
        lead = dict(title='Central bank holds rates steady and signals one cut', url='https://www.wsj.com/a',
                    at='2026-12-24T11:02', rank=1, kind='news')
        feeds = dict(wsj=[lead], nyt=[dict(lead, url='https://www.nytimes.com/a', rank=2)], economist=[])
        found = headline_check.check(read_feed=lambda o: feeds.get(o, []), now='2026-12-24T13:00')['headline']
        self.assertIsNotNone(found)
        item = dict(found, kind='Headline', headline=True)
        self.assertEqual(news('personal', items=[item], now='2026-12-24T13:05')['on_home'], 1)
        got = news('personal', items=[dict(item, read=True)], now='2026-12-24T13:10')
        self.assertEqual(ids(got), [found['id']])

    def test_a_headline_needs_its_end_time(self):
        with self.assertRaises((ValueError, KeyError)):
            news(items=[story('h', 'personal', 'Headline', '11:02', headline=True)])

    def test_a_headline_for_both_sides_is_one_row_read_if_either_side_read_it(self):
        both = story('h', 'both', 'Headline', '11:02', headline=True, expires='2026-12-25T07:00')
        calls = []

        def read_stories(side):
            calls.append(side)
            return [dict(both, read=side == 'personal')]
        got = m.news_list(authorize=YES, read_stories=read_stories, scope='all', now=NOW)
        self.assertEqual((ids(got), got['rows'][0]['state']), (['h'], 'Read'))
        opened = m.open_story(authorize=YES, read_stories=lambda side: [dict(both)], scope='all', story_id='h', now=NOW)
        self.assertEqual(opened['change']['keep_with'], ['work', 'personal'])
        one = m.open_story(authorize=YES, read_stories=lambda side: [dict(both)], scope='work', story_id='h', now=NOW)
        self.assertEqual(one['change']['keep_with'], ['work'])


class SidesStayApart(TestCase):
    def test_one_reader_call_per_side_in_scope_and_none_for_the_other(self):
        for scope, expected in (('all', ['work', 'personal']), ('work', ['work']), ('personal', ['personal'])):
            calls = []
            got = news(scope, calls=calls)
            self.assertEqual(calls, expected)
            if scope != 'all':
                self.assertEqual({r['side'] for r in got['rows']}, {scope})

    def test_a_story_marked_for_the_other_side_is_refused(self):
        for scope, side in (('work', 'personal'), ('personal', 'work'), ('all', 'personal')):
            wrong = story('x', side, 'Funding' if side == 'work' else 'Fundstrat', '06:00')
            with self.assertRaises(ValueError):
                m.news_list(authorize=YES, read_stories=lambda s: [dict(wrong)] if s != side else [],
                            scope=scope, now=NOW)

    def test_a_story_must_say_its_side(self):
        item = story('x', 'work', 'Funding', '06:00')
        del item['side']
        with self.assertRaises(ValueError):
            m.news_list(authorize=YES, read_stories=lambda s: [item], scope='work', now=NOW)

    def test_the_same_id_on_both_sides_is_refused_unless_it_is_marked_both(self):
        items = [story('x', 'work', 'Funding', '06:00'), story('x', 'personal', 'Fundstrat', '06:00')]
        with self.assertRaises(ValueError):
            news(items=items)

    def test_a_duplicate_within_one_side_is_refused(self):
        with self.assertRaises(ValueError):
            news(items=[story('x', 'work', 'Funding', '06:00'), story('x', 'work', 'Funding', '06:05')])

    def test_a_mark_names_only_the_side_that_holds_the_story(self):
        got = m.toggle_saved(authorize=YES, read_stories=reader(), scope='all', story_id='n1', now=NOW)
        self.assertEqual(got['change']['keep_with'], ['work'])
        self.assertNotIn('personal', str(got))


class OwnerAndTimes(TestCase):
    def test_owner_required_before_any_read(self):
        calls = []
        for fn, more in ((m.news_list, {}), (m.open_story, dict(story_id='n1')), (m.toggle_saved, dict(story_id='n1'))):
            for answer in (False, None, 'yes', 1):
                with self.assertRaises(PermissionError):
                    fn(authorize=lambda: answer, read_stories=reader(calls=calls), scope='all', now=NOW, **more)
        self.assertEqual(calls, [])

    def test_unknown_scope(self):
        with self.assertRaises(ValueError):
            news('both')

    def test_times_are_written_one_way(self):
        for bad in ('2026-12-24 14:00', '2026-12-24', '2026-12-24T14:00:00', '2026-02-30T10:00', None):
            with self.assertRaises(ValueError):
                news(now=bad)
            with self.assertRaises((ValueError, TypeError)):
                news(items=[dict(story('a', 'work', 'Funding', '06:10'), at=bad)])
        with self.assertRaises(ValueError):
            news(items=[story('h', 'personal', 'Headline', '11:02', headline=True, expires='2026-12-25 07:00')])

    def test_read_and_saved_are_yes_or_no_and_missing_means_no(self):
        for name in ('read', 'saved'):
            for bad in ('yes', 1, None, '2026-12-24T09:00'):
                with self.assertRaises(ValueError):
                    news(items=[dict(story('a', 'work', 'Funding', '06:10'), **{name: bad})])
        row = news(items=[dict(id='a', side='work', kind='Funding', title='A round', at='2026-12-24T06:10')])['rows'][0]
        self.assertEqual((row['read'], row['saved'], row['state']), (False, False, 'New'))

    def test_a_story_from_after_now_is_refused(self):
        with self.assertRaises(ValueError):
            news(now='2026-12-24T06:00')

    def test_nothing_here_can_fetch_or_keep(self):
        for name, fn in inspect.getmembers(m, inspect.isfunction):
            for arg in inspect.signature(fn).parameters:
                self.assertTrue(arg in ('authorize', 'scope', 'now', 'show', 'story_id', 'story', 'text', 'name',
                                        'value', 's', 'a', 'b', 'side', 'record', 'fields') or arg.startswith('read_'), arg)
        self.assertNotIn('import', inspect.getsource(m).replace('from datetime import datetime', ''))
