from unittest import TestCase
from tools.headline_check import (check, due, slots, same_story, happened, words,
                                  OUTLETS, SLOTS, TOP, MAX_AGE_HOURS)
from home_select import pick_headline

NOW = '2026-01-05T13:00'
FED = 'Fed holds rates steady and signals one cut next year'
HOSTS = dict(wsj='https://www.wsj.com/', nyt='https://www.nytimes.com/', economist='https://www.economist.com/')


def item(outlet, title, rank=1, at='2026-01-05T11:02', kind='news', url='own'):
    return dict(title=title, rank=rank, at=at, kind=kind,
                url=HOSTS[outlet] + 'made-up/%d' % rank if url == 'own' else url)


def feeds(**by_outlet):
    """Fake feeds: nothing here touches the network."""
    return lambda outlet: by_outlet.get(outlet, [])


# Made-up front pages. Two outlets carry the same story; one leads with it.
PAGES = dict(
    wsj=[item('wsj', FED), item('wsj', 'Made-up Motors opens a second plant', 2)],
    nyt=[item('nyt', 'City council passes made-up transit budget'),
         item('nyt', 'Fed holds rates steady as officials signal a single cut', 3, '2026-01-05T11:10')],
    economist=[item('economist', 'A made-up election ends in a recount')])


def run(pages=PAGES, now=NOW, **more):
    return check(read_feed=feeds(**pages), now=now, **more)


class Outlets(TestCase):
    def test_the_three_taylor_named(self):
        self.assertEqual([name for name, _ in OUTLETS.values()],
                         ['Wall Street Journal', 'New York Times', 'The Economist'])

    def test_each_outlet_is_read_once_per_check(self):
        calls = []
        check(read_feed=lambda o: calls.append(o) or [], now=NOW)
        self.assertEqual(calls, ['wsj', 'nyt', 'economist'])


class TwiceADay(TestCase):
    def test_two_checks(self):
        self.assertEqual(SLOTS, ('07:00', '13:00'))
        self.assertEqual(slots('2026-01-05T06:59'), ('2026-01-04T13:00', '2026-01-05T07:00'))
        self.assertEqual(slots('2026-01-05T07:00'), ('2026-01-05T07:00', '2026-01-05T13:00'))
        self.assertEqual(slots('2026-01-05T12:59'), ('2026-01-05T07:00', '2026-01-05T13:00'))
        self.assertEqual(slots('2026-01-05T23:30'), ('2026-01-05T13:00', '2026-01-06T07:00'))

    def test_due_only_when_a_check_time_has_passed(self):
        self.assertTrue(due(NOW, None))
        self.assertTrue(due('2026-01-05T13:00', '2026-01-05T07:00'))
        self.assertTrue(due('2026-01-05T07:04', '2026-01-04T13:02'))
        self.assertFalse(due('2026-01-05T12:59', '2026-01-05T07:00'))
        self.assertFalse(due('2026-01-05T18:00', '2026-01-05T13:00'))
        self.assertFalse(due('2026-01-06T06:59', '2026-01-05T13:01'))
        with self.assertRaises(ValueError): due(NOW, '2026-01-05T14:00')

    def test_between_checks_no_reader_is_called(self):
        calls = []
        r = check(read_feed=lambda o: calls.append(o) or [], now='2026-01-05T15:00', last_run='2026-01-05T13:00')
        self.assertEqual((r, calls), (dict(ran=False, next_check='2026-01-06T07:00'), []))

    def test_two_checks_in_a_day_however_often_it_is_asked(self):
        ran, last = [], '2026-01-04T13:05'
        for minute in range(0, 24 * 60, 10):
            now = '2026-01-05T%02d:%02d' % divmod(minute, 60)
            if check(read_feed=feeds(), now=now, last_run=last)['ran']:
                ran, last = ran + [now], now
        self.assertEqual(ran, ['2026-01-05T07:00', '2026-01-05T13:00'])

    def test_a_missed_check_runs_once_not_twice(self):
        r = run(now='2026-01-05T16:00', last_run='2026-01-04T13:00')  # 7 AM and 1 PM both missed
        self.assertEqual((r['ran'], r['slot'], r['checked_at'], r['next_check']),
                         (True, '2026-01-05T13:00', '2026-01-05T16:00', '2026-01-06T07:00'))
        self.assertFalse(run(now='2026-01-05T16:10', last_run='2026-01-05T16:00')['ran'])

    def test_every_result_says_when_it_was_checked_and_when_next(self):
        r = run(pages={})
        self.assertEqual(r, dict(ran=True, slot=NOW, checked_at=NOW, next_check='2026-01-06T07:00',
                                 unavailable=[], headline=None))

    def test_bad_times(self):
        for bad in ('now', '2026-01-05', '2026-01-05T13:00:00', None):
            with self.assertRaises(ValueError): run(now=bad)
        with self.assertRaises(ValueError): run(side='everyone')


class HighBar(TestCase):
    def test_lead_story_carried_by_a_second_outlet(self):
        h = run()['headline']
        self.assertEqual((h['title'], h['outlet'], h['at'], h['url']),
                         (FED, 'Wall Street Journal', '2026-01-05T11:02', 'https://www.wsj.com/made-up/1'))
        self.assertEqual((h['confirmed'], h['read'], h['side']), (True, False, 'personal'))
        self.assertEqual([(s['outlet'], s['name'], s['at']) for s in h['sources']],
                         [('wsj', 'Wall Street Journal', '2026-01-05T11:02'), ('nyt', 'New York Times', '2026-01-05T11:10')])

    def test_one_outlet_alone_is_not_enough(self):
        self.assertIsNone(run(dict(PAGES, nyt=PAGES['nyt'][:1]))['headline'])
        self.assertIsNone(run(dict(wsj=PAGES['wsj']))['headline'])

    def test_the_same_outlet_twice_is_not_a_second_source(self):
        twice = dict(wsj=[item('wsj', FED), item('wsj', 'Fed holds rates steady, signals one cut', 2)])
        self.assertIsNone(run(twice)['headline'])

    def test_it_must_lead_somewhere(self):
        low = dict(wsj=[item('wsj', FED, 2)], nyt=[item('nyt', FED, 2)], economist=[item('economist', FED, 3)])
        self.assertIsNone(run(low)['headline'])

    def test_second_outlet_must_carry_it_near_the_top(self):
        self.assertEqual(TOP, 5)
        at5 = dict(wsj=[item('wsj', FED)], nyt=[item('nyt', FED, 5)])
        at6 = dict(wsj=[item('wsj', FED)], nyt=[item('nyt', FED, 6)])
        self.assertIsNotNone(run(at5)['headline'])
        self.assertIsNone(run(at6)['headline'])

    def test_opinion_and_analysis_never_count(self):
        for kind in ('opinion', 'analysis', 'live'):
            self.assertIsNone(run(dict(wsj=[item('wsj', FED, kind=kind)], nyt=[item('nyt', FED, 2)]))['headline'], kind)
            self.assertIsNone(run(dict(wsj=[item('wsj', FED)], nyt=[item('nyt', FED, 2, kind=kind)]))['headline'], kind)

    def test_forecasts_rumors_and_questions_never_count(self):
        for title in ('Fed expected to hold rates steady and signal one cut',
                      'Fed could hold rates steady and signal one cut',
                      'Fed likely to hold rates steady, sources say',
                      'Will the Fed hold rates steady and signal one cut?',
                      'Why the Fed holds rates steady and signals one cut',
                      'Made-up Corp in talks to buy Example Inc',
                      'Made-up Corp reportedly weighs sale of Example unit'):
            self.assertFalse(happened(title), title)
            self.assertIsNone(run(dict(wsj=[item('wsj', title)], nyt=[item('nyt', title, 2)]))['headline'], title)
        for title in (FED, 'Made-up Corp buys Example Inc for $2 billion', 'Example Airlines grounds its fleet'):
            self.assertTrue(happened(title), title)
        for empty in ('', '   ', None):
            self.assertFalse(happened(empty))

    def test_old_and_future_stories_do_not_count(self):
        self.assertEqual(MAX_AGE_HOURS, 12)
        def with_time(at):
            return run(dict(wsj=[item('wsj', FED, at=at)], nyt=[item('nyt', FED, 2)]))['headline']
        self.assertIsNotNone(with_time('2026-01-05T01:00'))
        self.assertIsNone(with_time('2026-01-05T00:59'))
        self.assertIsNone(with_time('2026-01-05T13:01'))

    def test_usually_there_is_no_headline(self):
        quiet = dict(wsj=[item('wsj', 'Made-up Motors opens a second plant')],
                     nyt=[item('nyt', 'City council passes made-up transit budget')],
                     economist=[item('economist', 'A made-up election ends in a recount')])
        self.assertIsNone(run(quiet)['headline'])
        self.assertIsNone(run({})['headline'])

    def test_one_headline_at_a_time_most_outlets_then_newest(self):
        other = 'Example Airlines grounds its whole fleet after outage'
        two = dict(wsj=[item('wsj', FED)],
                   nyt=[item('nyt', other, at='2026-01-05T12:00'), item('nyt', FED, 2)],
                   economist=[item('economist', other, 2)])
        self.assertEqual(run(two)['headline']['title'], other)  # both have two outlets; the newer one wins
        three = dict(two, economist=[item('economist', other, 2), item('economist', FED, 3)])
        self.assertEqual(run(three)['headline']['title'], FED)  # carried by all three
        self.assertEqual(len(run(three)['headline']['sources']), 3)


class SameStory(TestCase):
    def test_matching(self):
        self.assertTrue(same_story(FED, 'Fed holds rates steady as officials signal a single cut'))
        self.assertTrue(same_story(FED, FED.upper()))
        self.assertFalse(same_story(FED, 'Made-up Motors opens a second plant'))
        self.assertFalse(same_story('Fed chair visits made-up plant', 'Fed holds rates steady'))
        self.assertFalse(same_story('', ''))

    def test_small_words_do_not_make_a_match(self):
        self.assertFalse(same_story('The plant is in the new city and it is up', 'The fund is in the new deal and it is up'))
        self.assertEqual(words('The Fed’s rates, and the banks'), frozenset({'fed', 'rate', 'bank'}))

    def test_differently_worded_reports_are_missed_on_purpose(self):
        self.assertFalse(same_story(FED, 'Central bank leaves borrowing costs unchanged'))


class NoRepeat(TestCase):
    def test_a_story_already_shown_is_not_shown_again(self):
        first = run()['headline']
        again = run(now='2026-01-06T07:00', last_run=NOW, shown=[dict(id=first['id'], title=first['title'])])
        self.assertIsNone(again['headline'])

    def test_reworded_by_the_outlet_still_counts_as_shown(self):
        later = dict(wsj=[item('wsj', 'Fed holds rates steady, signals one cut in 2027')], nyt=PAGES['nyt'])
        self.assertIsNotNone(run(later)['headline'])
        self.assertIsNone(run(later, shown=[dict(id='x', title=FED)])['headline'])

    def test_a_different_story_can_follow(self):
        self.assertIsNotNone(run(shown=[dict(id='x', title='Made-up Motors opens a second plant')])['headline'])

    def test_same_story_gets_the_same_id(self):
        swapped = dict(wsj=[item('wsj', 'Signals one cut next year and Fed holds rates steady')], nyt=PAGES['nyt'])
        self.assertEqual(run()['headline']['id'], run(swapped)['headline']['id'])
        self.assertTrue(run()['headline']['id'].startswith('hl-2026-01-05-'))


class BrokenSources(TestCase):
    def test_an_outlet_that_cannot_be_read_is_named(self):
        def reader(outlet):
            if outlet == 'nyt':
                raise OSError('made-up failure')
            return None if outlet == 'economist' else PAGES[outlet]
        r = check(read_feed=reader, now=NOW)
        self.assertEqual((r['unavailable'], r['headline'], r['ran']), (['nyt', 'economist'], None, True))

    def test_two_working_outlets_can_still_confirm(self):
        r = check(read_feed=lambda o: None if o == 'economist' else PAGES[o], now=NOW)
        self.assertEqual((r['unavailable'], r['headline']['title']), (['economist'], FED))

    def test_an_empty_page_is_not_a_broken_source(self):
        self.assertEqual(run(dict(PAGES, economist=[]))['unavailable'], [])

    def test_malformed_items_are_an_error_not_a_headline(self):
        for bad in (dict(kind='rumor'), dict(rank=0), dict(rank='1'), dict(rank=True), dict(at='this morning')):
            with self.assertRaises(ValueError, msg=bad):
                run(dict(wsj=[dict(item('wsj', FED), **bad)]))


class Links(TestCase):
    def test_only_the_outlets_own_links_are_passed_on(self):
        for url in ('https://example.com/fed', 'http://www.wsj.com/fed', 'https://wsj.com.example.com/fed',
                    'https://notwsj.com/fed', 'https://www.nytimes.com/fed', 'javascript:alert(1)', None, ''):
            self.assertIsNone(run(dict(wsj=[item('wsj', FED, url=url)], nyt=PAGES['nyt']))['headline'], url)
        for url in ('https://wsj.com/fed', 'https://www.wsj.com/articles/fed', 'https://wsj.com'):
            self.assertEqual(run(dict(wsj=[item('wsj', FED, url=url)], nyt=PAGES['nyt']))['headline']['url'], url)

    def test_a_backing_story_with_a_foreign_link_does_not_confirm(self):
        bad = dict(wsj=PAGES['wsj'], nyt=[item('nyt', FED, 2, url='https://example.com/fed')])
        self.assertIsNone(run(bad)['headline'])


class ForHome(TestCase):
    def test_runs_out_at_the_next_check(self):
        self.assertEqual(run()['headline']['expires'], '2026-01-06T07:00')
        morning = run(now='2026-01-05T07:00', pages=dict(wsj=[item('wsj', FED, at='2026-01-05T06:00')],
                                                         nyt=[item('nyt', FED, 2, at='2026-01-05T06:30')]))
        self.assertEqual(morning['headline']['expires'], '2026-01-05T13:00')

    def test_home_select_can_read_it(self):
        h = run()['headline']
        self.assertEqual(pick_headline([h], now='2026-01-05T13:05', scope='all')['id'], h['id'])
        self.assertEqual(pick_headline([h], now='2026-01-05T13:05', scope='personal')['id'], h['id'])
        self.assertIsNone(pick_headline([h], now='2026-01-05T13:05', scope='work'))
        self.assertIsNone(pick_headline([h], now='2026-01-06T07:00', scope='all'))  # the next check has replaced it
        self.assertIsNone(pick_headline([dict(h, read=True)], now='2026-01-05T13:05', scope='all'))

    def test_side_is_the_callers_choice(self):
        self.assertEqual(run(side='both')['headline']['side'], 'both')

    def test_same_answer_twice_and_inputs_unchanged(self):
        import copy
        before = copy.deepcopy(PAGES)
        self.assertEqual(run(), run())
        self.assertEqual(PAGES, before)
