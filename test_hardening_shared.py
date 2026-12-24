"""Break-it review, shared modules (Dec 24). See HARDENING.md.

The modules that serve both sides are given awkward records and arguments: missing fields, the
wrong kind of value, lists that are not lists, ids that cannot be told apart, dates that are not
dates, very long text. The rule held here: an awkward record is refused with a ValueError
(or the LookupError a module already uses for "no such project"). It never crashes with another
kind of error.

The sweep needs good calls to start from. It takes them from each module's own tests: those are
run once with the module's functions watched, a few good calls per function are kept, and each
is replayed with one thing changed at a time. Made-up records only; nothing is fetched.
"""
import collections
import copy
import importlib
import inspect
import io
import time
import unittest
from unittest import TestCase

YES = lambda: True
NOW = '2026-12-24T13:00'
TODAY = '2026-12-24'
DROP = object()
AWKWARD = (None, '', '   ', 0, -1, 1.5, True, 'x' * 5000, [], {}, 'not a date', '2026-02-30', '2031-01-01',
           '1900-01-01', float('nan'), float('inf'), 10 ** 12, ['a'], {'a': 1}, '2026-12-24T25:00',
           '2026-12-24 13:00', '\u202e\x00', DROP)
SHARED = (('attachments', 'test_attachments'), ('calendar_week', 'test_calendar_week'),
          ('capture_route', 'test_capture_route'), ('home_select', 'test_home_select'),
          ('news_feed', 'test_news_feed'), ('offline_states', 'test_offline_states'),
          ('projects', 'test_projects'), ('resurface', 'test_resurface'), ('search_index', 'test_search_index'),
          ('status_pages', 'test_status_pages'), ('suggestions', 'test_suggestions'), ('trip_plan', 'test_trip_plan'),
          ('tools.headline_check', 'tools.test_headline_check'))
PER_FUNCTION = 5


def good_calls(name, tests):
    """{function name: [(args, kwargs)]} that returned without an error in the module's own tests."""
    module = importlib.import_module(name)
    own = {n: f for n, f in vars(module).items()
           if inspect.isfunction(f) and not n.startswith('_') and f.__module__ == module.__name__}
    calls, seen = collections.defaultdict(list), set()

    def watched(fname, fn):
        def run(*a, **k):
            result = fn(*a, **k)
            shape = (fname, len(a), tuple(type(x).__name__ for x in a),
                     tuple(sorted((key, type(v).__name__) for key, v in k.items())))
            if shape not in seen and len(calls[fname]) < PER_FUNCTION:
                seen.add(shape)
                calls[fname].append((tuple(a), dict(k)))
            return result
        return run
    stand_ins = {fname: watched(fname, fn) for fname, fn in own.items()}
    test_module = importlib.import_module(tests)
    borrowed = {n: v for n, v in vars(test_module).items()            # "from module import function"
                if inspect.isfunction(v) and own.get(v.__name__) is v}
    for fname, stand_in in stand_ins.items():
        setattr(module, fname, stand_in)
    for n, v in borrowed.items():
        setattr(test_module, n, stand_ins[v.__name__])
    try:
        suite = unittest.defaultTestLoader.loadTestsFromModule(test_module)
        unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    finally:
        for fname, fn in own.items():
            setattr(module, fname, fn)
        for n, v in borrowed.items():
            setattr(test_module, n, v)
    return own, calls


def places(value, depth=0, at=()):
    """Every (path, key) of a dictionary inside a reader's answer or an argument."""
    if depth > 3:
        return
    if isinstance(value, dict):
        for key in list(value):
            yield at, key
            yield from places(value[key], depth + 1, at + (key,))
    elif isinstance(value, (list, tuple)):
        for n, item in enumerate(value[:3]):
            yield from places(item, depth + 1, at + (n,))


def with_change(value, at, key, bad):
    value = copy.deepcopy(value)
    node = value
    try:
        for step in at:
            node = node[step]
    except (KeyError, IndexError, TypeError):
        return value
    if isinstance(node, dict):
        node.pop(key, None) if bad is DROP else node.update({key: bad})
    return value


def sample_answer(reader):
    """What a test's reader hands back, asked the ways readers here are asked."""
    try:
        count = len(inspect.signature(reader).parameters)
    except (TypeError, ValueError):
        return None
    for guess in (('work',) * count, ('personal',) * count, ('2026-12-18', '2026-12-24')[:count], ('all',) * count,
                  (None,) * count):
        try:
            return reader(*guess)
        except Exception:
            continue
    return None


def attempts(fn, args, kwargs):
    """Yields (what was changed, a call that makes the change)."""
    signature = inspect.signature(fn)
    bound = signature.bind(*args, **kwargs)

    def again(arg, new):
        other = signature.bind_partial()
        other.arguments.update(dict(bound.arguments, **{arg: new}))
        return fn(*other.args, **other.kwargs)

    for arg, value in list(bound.arguments.items()):
        if arg == 'authorize':
            continue
        if callable(value):
            for bad in AWKWARD[:-1]:
                yield '%s() answers %r' % (arg, bad), (lambda arg=arg, bad=bad: again(arg, lambda *a, **k: bad))
            for at, key in sorted(set(places(sample_answer(value))), key=repr):
                for bad in AWKWARD:
                    def reader(*a, _value=value, _at=at, _key=key, _bad=bad, **k):
                        return with_change(_value(*a, **k), _at, _key, _bad)
                    yield ('%s() answer, %s = %s' % (arg, at + (key,), 'removed' if bad is DROP else repr(bad)[:20]),
                           (lambda arg=arg, reader=reader: again(arg, reader)))
        else:
            for bad in AWKWARD[:-1]:
                yield '%s = %r' % (arg, bad), (lambda arg=arg, bad=bad: again(arg, bad))
            for at, key in sorted(set(places(value)), key=repr):
                for bad in AWKWARD:
                    yield ('%s, %s = %s' % (arg, at + (key,), 'removed' if bad is DROP else repr(bad)[:20]),
                           (lambda arg=arg, new=with_change(value, at, key, bad): again(arg, new)))


class EveryGoodCallWithOneThingWrong(TestCase):
    def test_an_awkward_record_or_argument_is_refused_or_read_but_never_a_crash(self):
        total = 0
        for name, tests in SHARED:
            own, calls = good_calls(name, tests)
            tried = 0
            for fname, fn in sorted(own.items()):
                for args, kwargs in calls[fname]:
                    for what, attempt in attempts(fn, args, kwargs):
                        tried += 1
                        try:
                            attempt()
                        except (ValueError, PermissionError):
                            pass
                        except Exception as error:
                            if type(error) is LookupError:
                                continue  # "no such project": the module's own, deliberate answer
                            self.fail('%s.%s: %s: %s %s' % (name, fname, what[:90], type(error).__name__, error))
            self.assertGreater(tried, 300, name + ': too few good calls were found to start from')
            total += tried
        self.assertGreater(total, 20000)

    def test_every_shared_module_is_swept(self):
        """A module that serves both sides and is not in SHARED fails here, so it cannot be skipped."""
        import test_boundary as tb
        both = {tb.module_name(p) for p in tb.module_files() if tb.side_of(p) == 'both'}
        self.assertEqual(both, {name for name, _ in SHARED})


class CalendarAndHome(TestCase):
    def week(self, work=None, personal=None):
        import calendar_week as m
        return m.calendar_week(
            authorize=YES, now=NOW, scope='all',
            read_work=lambda a, b: dict(copied_on='2026-12-23', covers_through=None, events=[]) if work is None else work,
            read_personal=lambda a, b: dict(events=[]) if personal is None else personal)

    def test_an_event_with_a_field_missing_or_a_list_that_is_not_one_is_refused(self):
        event = dict(id='p1', side='personal', start='2026-12-24T15:00', end='2026-12-24T16:00')
        for personal in ('events', dict(events='dinner'), dict(events=[None]),
                         dict(events=[{k: v for k, v in event.items() if k != 'id'}]),
                         dict(events=[{k: v for k, v in event.items() if k != 'start'}]),
                         dict(events=[{k: v for k, v in event.items() if k != 'end'}]),
                         dict(events=[dict(event, id=['p1'])])):
            with self.assertRaises(ValueError, msg=repr(personal)):
                self.week(personal=personal)
        with self.assertRaises(ValueError):
            self.week(work='copy')

    def test_dates_in_the_wrong_order(self):
        event = dict(id='p1', side='personal', start='2026-12-24T16:00', end='2026-12-24T15:00')
        with self.assertRaises(ValueError):
            self.week(personal=dict(events=[event]))
        with self.assertRaises(ValueError):
            self.week(work=dict(copied_on='2026-12-25', covers_through=None, events=[]))   # copied tomorrow

    def test_open_times_takes_whole_minutes_only(self):
        import calendar_week as m
        for busy in ('busy', [(600,)], [('10:00', '11:00')], [(600.5, 700)], [None], 5):
            with self.assertRaises(ValueError, msg=repr(busy)):
                m.open_times(busy)
        for more in (dict(opens='09:00'), dict(closes=None), dict(min_open=True)):
            with self.assertRaises(ValueError):
                m.open_times([], **more)
        self.assertEqual(m.open_times([]), m.open_times(()))

    def test_home_cards_headlines_and_returning_items_must_be_whole(self):
        import home_select as m
        args = dict(authorize=YES, hour=13, now=NOW, scope='all')
        good = [dict(kind='today', side='both')]
        for cards in ('cards', None, [None], [dict(side='both')], [dict(kind='today')], [dict(kind=['today'], side='both')]):
            with self.assertRaises(ValueError, msg=repr(cards)):
                m.select_home(read_cards=lambda s: cards, **args)
        headline = dict(id='h1', side='personal', at='2026-12-24T12:00', expires='2026-12-24T20:00')
        for headlines in ('h1', [None], [{k: v for k, v in headline.items() if k != 'id'}],
                          [{k: v for k, v in headline.items() if k != 'expires'}], [dict(headline, id={})]):
            with self.assertRaises(ValueError, msg=repr(headlines)):
                m.select_home(read_cards=lambda s: good, headlines=headlines, **args)
        for returning in ('r1', [None], [dict(side='work')], [dict(id='r1')], [dict(id=['r1'], side='work')]):
            with self.assertRaises(ValueError, msg=repr(returning)):
                m.select_home(read_cards=lambda s: good, returning=returning, **args)

    def test_an_empty_home_is_a_real_nothing(self):
        import home_select as m
        got = m.select_home(authorize=YES, hour=13, now=NOW, scope='all', read_cards=lambda s: [])
        self.assertEqual((got['cards'], got['headline']), ([], None))


class CaptureAndAttachments(TestCase):
    def test_words_and_names_must_be_text_and_lists(self):
        import capture_route as m
        for text in (None, 5, ['call mum']):
            with self.assertRaises(ValueError):
                m.where(text)
        for names in ('Harbor Robotics', 5, None):
            with self.assertRaises(ValueError):
                m.where('Call Harbor Robotics', work_names=names)
        with self.assertRaises(ValueError):
            m.route(authorize=YES, text='Call mum', scope='all', kind=['note'], chosen=None)

    def test_a_part_that_was_not_routed_here_is_refused(self):
        import capture_route as m
        for part in (None, 'Call mum', {}, dict(text=5, agent=None), dict(agent='punch')):
            with self.assertRaises(ValueError, msg=repr(part)):
                m.pick(part, 'punch')
            with self.assertRaises(ValueError, msg=repr(part)):
                m.for_agent([part], 'punch')
        with self.assertRaises(ValueError):
            m.for_agent('parts', 'punch')
        self.assertEqual(m.for_agent([], 'punch'), [])

    def test_an_agent_that_is_not_a_name_is_refused(self):
        import attachments as m
        for agent in (['punch'], {'a': 1}, 5):
            with self.assertRaises(ValueError):
                m.attach_options(authorize=YES, scope='all', agent=agent)


class NewsAndSearch(TestCase):
    def test_a_story_with_a_field_missing_is_refused(self):
        import news_feed as m
        story = dict(id='n1', side='work', kind='Funding', title='A round', at='2026-12-24T06:10')
        for stories in ('stories', None, [None], [{k: v for k, v in story.items() if k != 'id'}],
                        [{k: v for k, v in story.items() if k != 'at'}], [dict(story, id=['n1'])],
                        [dict(story, kind='Headline', headline=True)]):
            with self.assertRaises(ValueError, msg=repr(stories)):
                m.news_list(authorize=YES, read_stories=lambda s: stories, scope='work', now=NOW)

    def test_on_home_checks_what_it_is_given(self):
        import news_feed as m
        whole = dict(headline=True, read=False, expires='2026-12-25T07:00')
        self.assertTrue(m.on_home(whole, NOW))
        self.assertFalse(m.on_home(dict(whole, headline=False), NOW))
        for story, now in ((None, NOW), ({}, NOW), (dict(whole, expires=None), NOW), (whole, None), (whole, 'now')):
            with self.assertRaises(ValueError):
                m.on_home(story, now)

    def test_search_rows_and_answers_must_be_whole(self):
        import search_index as m
        for row, query in ((None, 'harbor'), ({}, 'harbor'), (dict(title='Harbor', kind='deal'), 'harbor'),
                           (dict(title='Harbor', kind='deal', id='d1'), None)):
            with self.assertRaises(ValueError):
                m.rank(row, query)
        for parts in ('parts', [None], [dict(side='work', items='rows')], [dict(side='work', unavailable='deal')],
                      [dict(side='work', items=[None])], [dict(side='work', items=[dict(id='d1', title='Harbor')])],
                      [dict(side='work', unavailable=[['deal']])]):
            with self.assertRaises(ValueError, msg=repr(parts)):
                m.one_list(parts, scope='work', query='harbor')


class QueueProjectsAndStatus(TestCase):
    ITEM = dict(key='k1', agent='punch', created_at='2026-12-24T12:00', external=False, attempts=0,
                last_attempt_at=None, receipt=None, due=None)

    def test_a_queued_item_must_be_whole(self):
        import offline_states as m
        for item in (None, 'k1', {}, dict(self.ITEM, agent=['punch']), dict(self.ITEM, key=['k1']),
                     {k: v for k, v in self.ITEM.items() if k != 'key'},
                     {k: v for k, v in self.ITEM.items() if k != 'created_at'}):
            with self.assertRaises(ValueError, msg=repr(item)):
                m.state_of(item, now=NOW)
            with self.assertRaises(ValueError, msg=repr(item)):
                m.queue_view(authorize=YES, read_queue=lambda: [item], now=NOW, online=True, last_refresh=NOW, scope='all')
        with self.assertRaises(ValueError):
            m.queue_view(authorize=YES, read_queue=lambda: 'queue', now=NOW, online=True, last_refresh=NOW, scope='all')
        with self.assertRaises(ValueError):
            m.queue_view(authorize=YES, read_queue=lambda: [], now=NOW, online=True, last_refresh=NOW, scope=['all'])
        for item in (None, 'k1', dict(self.ITEM, attempts='2'), dict(self.ITEM, attempts=-1)):
            with self.assertRaises(ValueError):
                m.after_attempt(item, at=NOW)

    def test_a_time_in_the_queue_written_the_wrong_way_is_refused(self):
        """The queue is put in order by 'created_at' as text, so it must be written the one way."""
        import offline_states as m
        for created in ('2026-12-24 12:00', 'noon', 20261224):
            with self.assertRaises(ValueError):
                m.queue_view(authorize=YES, read_queue=lambda: [dict(self.ITEM, created_at=created)], now=NOW,
                             online=True, last_refresh=NOW, scope='all')

    PROJECT = dict(id='p1', side='work', name='Build', state='active', status='Going', updated='2026-12-24T10:00')

    def projects(self, projects, chats=()):
        import projects as m
        return m.list_projects(authorize=YES, read_projects=lambda s: projects, read_chats=lambda s: list(chats),
                               side='work')

    def test_a_project_or_chat_must_be_whole(self):
        for field in ('id', 'name', 'state', 'status', 'updated'):
            with self.assertRaises(ValueError, msg=field):
                self.projects([{k: v for k, v in self.PROJECT.items() if k != field}])
        for projects in ('projects', None, [None], [dict(self.PROJECT, id=['p1'])], [dict(self.PROJECT, updated=5)],
                         [dict(self.PROJECT, updated='')], [dict(self.PROJECT, decisions='ship it')]):
            with self.assertRaises(ValueError, msg=repr(projects)):
                self.projects(projects)
        chat = dict(id='c1', side='work', agent='punch', project='p1', title='Notes', updated='2026-12-24T11:00')
        for chats in ([None], [{k: v for k, v in chat.items() if k != 'id'}],
                      [{k: v for k, v in chat.items() if k != 'updated'}], [dict(chat, project=['p1'])]):
            with self.assertRaises(ValueError, msg=repr(chats)):
                self.projects([self.PROJECT], chats)

    def test_ids_of_two_kinds_can_be_put_in_order(self):
        """Before: a number id beside a text id crashed the sort."""
        got = self.projects([dict(self.PROJECT, id=2), dict(self.PROJECT, id='10')])
        self.assertEqual(len(got['projects']), 2)

    def test_a_project_id_that_is_not_an_id_is_no_such_project(self):
        import projects as m
        for project_id in (['p1'], {'a': 1}, None, True):
            with self.assertRaises(LookupError):
                m.project_page(authorize=YES, read_projects=lambda s: [self.PROJECT], read_chats=lambda s: [],
                               side='work', project_id=project_id)
            with self.assertRaises(LookupError):
                m.new_chat(authorize=YES, read_projects=lambda s: [self.PROJECT], side='work',
                           project_id=project_id, now=NOW)

    def test_pick_up_takes_the_same_care(self):
        import projects as m
        args = dict(authorize=YES, read_chats=lambda s: [], side='work', now=NOW)
        self.assertEqual(m.pick_up(read_projects=lambda s: [self.PROJECT], project_id='p1', **args)['action'], 'new')
        for project_id in (['p1'], None, 'p2'):
            with self.assertRaises(LookupError):
                m.pick_up(read_projects=lambda s: [self.PROJECT], project_id=project_id, **args)
        for projects in ('projects', [None], [dict(self.PROJECT, updated=None)]):
            with self.assertRaises(ValueError):
                m.pick_up(read_projects=lambda s: projects, project_id='p1', **args)

    def test_status_rows_must_be_whole_and_a_share_a_real_number(self):
        import status_pages as m
        usage = dict(id='u1', name='Punch', period='week', percent=40, reported_by='agent', as_of='2026-12-24T12:00')
        for rows in ('rows', None, [None], [{k: v for k, v in usage.items() if k != 'id'}],
                     [{k: v for k, v in usage.items() if k != 'name'}], [{k: v for k, v in usage.items() if k != 'period'}],
                     [dict(usage, id=['u1'])], [dict(usage, percent=float('inf'))], [dict(usage, percent=float('nan'))],
                     [dict(usage, as_of=20261224)]):
            with self.assertRaises(ValueError, msg=repr(rows)):
                m.usage(authorize=YES, read_usage=lambda: rows, now=NOW)
        for now in (None, 5, ['now']):
            with self.assertRaises(ValueError):
                m.usage(authorize=YES, read_usage=lambda: [], now=now)
        connection = dict(id='c1', name='Newsletters', how='email', state='working', last_worked='2026-12-24T08:10')
        for field in ('id', 'name', 'how'):
            with self.assertRaises(ValueError, msg=field):
                m.connections(authorize=YES, now=NOW,
                              read_connections=lambda: [{k: v for k, v in connection.items() if k != field}])
        routine = dict(id='r1', name='Morning Briefing', schedule='Weekdays 6:10 AM')
        for field in ('id', 'name', 'schedule'):
            with self.assertRaises(ValueError, msg=field):
                m.routines(authorize=YES, now=NOW, read_routines=lambda: [{k: v for k, v in routine.items() if k != field}])


class SuggestionsTripsAndHeadlines(TestCase):
    def test_a_suggestion_must_be_whole(self):
        import suggestions as m
        for rows in ('rows', None, [None], [dict(side='personal', made_on=TODAY, state='new')],
                     [dict(id='s1', side='personal', state='new')], [dict(id=['s1'], side='personal', made_on=TODAY)],
                     [dict(id='s1', side='personal', made_on=20261224, state='new')]):
            with self.assertRaises(ValueError, msg=repr(rows)):
                m.todays_suggestions(authorize=YES, read_suggestions=lambda s: rows, side='personal', today=TODAY)
        for suggestion in (None, 'walk', []):
            with self.assertRaises(ValueError):
                m.missing(suggestion)
        with self.assertRaises(ValueError):
            m.missing(dict(what='Walk', why='Sun', source='Caesar', as_of=TODAY, action='open it'))
        with self.assertRaises(ValueError):
            m.respond(dict(side='personal', state='shown'), 'skip', side='personal', today=TODAY)
        with self.assertRaises(ValueError):
            m.respond(dict(id='s1', side='personal', state='shown'), ['skip'], side='personal', today=TODAY)

    TRIP = dict(id='t1', side='work', place='Seattle', status='planned', start='2027-02-09', end='2027-02-11')

    def test_a_trip_must_be_whole(self):
        import trip_plan as m
        for trips in ('trips', [None], [{k: v for k, v in self.TRIP.items() if k != 'id'}],
                      [{k: v for k, v in self.TRIP.items() if k != 'status'}],
                      [{k: v for k, v in self.TRIP.items() if k != 'place'}], [dict(self.TRIP, start=20270209)]):
            with self.assertRaises(ValueError, msg=repr(trips)):
                m.find_existing(trips, side='work', place='Seattle', window=None, today=TODAY)
        for window in ('next week', ('2027-02-08',), (20270208, 20270212), ('2027-02-08', 'Friday')):
            with self.assertRaises(ValueError, msg=repr(window)):
                m.find_existing([self.TRIP], side='work', place='Seattle', window=window, today=TODAY)
        with self.assertRaises(ValueError):
            m.find_existing([self.TRIP], side='work', place='Seattle', window=None, today=None)

    def test_dates_in_the_wrong_order(self):
        import trip_plan as m
        with self.assertRaises(ValueError):
            m.find_existing([dict(self.TRIP, start='2027-02-11', end='2027-02-09')], side='work', place='Seattle',
                            window=None, today=TODAY)

    def test_trip_steps_and_a_debrief_must_be_whole(self):
        import trip_plan as m
        trip = dict(self.TRIP, steps=[dict(key='flights', state='to_do')])
        for bad in (None, 'trip', dict(trip, steps='flights'), dict(trip, steps=[None]),
                    dict(trip, steps=[dict(state='done')]), dict(trip, steps=[dict(key=['flights'])])):
            with self.assertRaises(ValueError, msg=repr(bad)):
                m.steps_left(bad)
            with self.assertRaises(ValueError, msg=repr(bad)):
                m.mark_step(bad, 'flights')
        with self.assertRaises(ValueError):
            m.mark_step({k: v for k, v in trip.items() if k != 'id'}, 'flights')
        with self.assertRaises(ValueError):
            m.mark_step(trip, ['flights'])
        args = dict(authorize=YES, side='work', confirmed=True, today=TODAY)
        for answers in ('went well', None, dict(worked='the hotel'), dict(worked=[None]), dict(change=['fly earlier'])):
            with self.assertRaises(ValueError, msg=repr(answers)):
                m.lessons_from_debrief(trip=self.TRIP, answers=answers, **args)
        for bad in ({k: v for k, v in self.TRIP.items() if k != 'id'}, dict(self.TRIP, place=None), None):
            with self.assertRaises(ValueError):
                m.lessons_from_debrief(trip=bad, answers={}, **args)
        self.assertEqual(m.lessons_from_debrief(trip=self.TRIP, answers={}, **args), dict(save=[], needs_confirmation=False))

    def test_a_feed_and_the_headlines_already_shown_must_be_whole(self):
        from tools import headline_check as m
        item = dict(title='Central bank holds rates steady', url='https://www.wsj.com/a', at='2026-12-24T11:02',
                    rank=1, kind='news')
        for feed in ('feed', [None], [{k: v for k, v in item.items() if k != 'rank'}],
                     [{k: v for k, v in item.items() if k != 'title'}], [{k: v for k, v in item.items() if k != 'at'}]):
            with self.assertRaises(ValueError, msg=repr(feed)):
                m.check(read_feed=lambda outlet: feed, now=NOW)
        for shown in ('shown', [None], [dict(id='h1')]):
            with self.assertRaises(ValueError):
                m.check(read_feed=lambda outlet: [item], now=NOW, shown=shown)
        for title in (None, 5, ['Fed holds']):
            with self.assertRaises(ValueError):
                m.words(title)


class VeryLongText(TestCase):
    def test_a_hundred_thousand_characters_do_not_hang_the_rules_that_read_words(self):
        """The work-side review found keyword rules that slowed with the square of the length.
        The shared ones do not: each of these reads 100,000 characters well inside two seconds."""
        import capture_route
        import trip_plan
        from tools import headline_check
        size = 100000
        texts = ['a' * size, 'a ' * (size // 2), 'sent the list ' * (size // 14), 'trip to ' * (size // 8),
                 'not ' * (size // 4), 'next week in ' * (size // 13), '1 ' * (size // 2), '-' * size]
        started = time.monotonic()
        for text in texts:
            capture_route.where(text)
            capture_route.where('call mum', work_names=[text])
            capture_route.route(authorize=YES, text=text, scope='all', kind='note', chosen=None)
            trip_plan.mentions_trip(text)
            headline_check.words(text)
            headline_check.happened(text)
            headline_check.same_story(text, text)
        self.assertLess(time.monotonic() - started, 8 * 2.0)

    def test_search_refuses_a_long_query_outright(self):
        import search_index
        with self.assertRaises(ValueError):
            search_index.normalize('harbor ' * 100)
