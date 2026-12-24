import copy
from unittest import TestCase
from search_index import (find_new, one_list, in_scope, normalize, rank, SIDES, SCOPES, AGENT, NEW_KINDS,
                          MIN_QUERY, MAX_QUERY, MAX_TEXT, LIMIT, NO_MATCHES, PARTLY, UNAVAILABLE)

YES = lambda: True
# Made-up records throughout, from the prototype's own names.
WORK = dict(
    colleague=[dict(id='dana-whitfield', side='work', title='Dana Whitfield', detail='Colleague \u00b7 Boston office'),
               dict(id='raj-mehta', side='work', title='Raj Mehta', detail='Colleague \u00b7 Seattle office')],
    deal=[dict(id='vela', side='work', title='Vela Thermal', detail='Term sheet'),
          dict(id='orbit', side='work', title='Orbit Loom', detail='Diligence')],
    client=[dict(id='nimbus', side='work', title='Nimbus Farms', detail='Quarterly call is late'),
            dict(id='vela-co', side='work', title='Vela Thermal', detail='2 open items')],
    trip=[dict(id='t1', side='work', title='Seattle', detail='Jan 12 to 14')])
PERSONAL = dict(
    trip=[dict(id='t1', side='personal', title='Lisbon', detail='Idea \u00b7 spring')],
    family=[dict(id='ruth', side='personal', title='Ruth', detail='Sister, birthday Mar 3'),
            dict(id='theo', side='personal', title='Theo', detail='Nephew, lives in Seattle')])
DATA = dict(work=WORK, personal=PERSONAL)


def reader(data=DATA, calls=None):
    def read_records(side, kind):
        if calls is not None:
            calls.append((side, kind))
        rows = data[side].get(kind)
        return None if rows is None else copy.deepcopy(rows)
    return read_records


def find(query, side='work', data=DATA, **more):
    return find_new(authorize=YES, read_records=reader(data), side=side, query=query, **more)


def ids(reply):
    return [(r['kind'], r['id']) for r in reply['items']]


def changed(side, kind, rows):
    data = copy.deepcopy(DATA)
    data[side][kind] = rows
    return data


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                find_new(authorize=lambda: answer, read_records=reader(calls=calls), side='work', query='vela')
        self.assertEqual(calls, [])

    def test_owner_is_checked_before_what_was_asked_for(self):
        with self.assertRaises(PermissionError):
            find_new(authorize=lambda: False, read_records=reader(), side='everything', query=None)


class OnlyWhatIsNew(TestCase):
    def test_the_kinds_the_existing_searches_already_cover_are_never_asked_for(self):
        calls = []
        for side in SIDES:
            find_new(authorize=YES, read_records=reader(calls=calls), side=side, query='vela')
        self.assertEqual(calls, [('work', 'colleague'), ('work', 'deal'), ('work', 'client'), ('work', 'trip'),
                                 ('personal', 'trip'), ('personal', 'family')])
        for kind in ('company', 'vc_firm', 'investor', 'relationship', 'person', 'portfolio_company', 'prospect',
                     'note', 'task', 'archive', 'saved', 'event', 'partner'):
            self.assertNotIn(kind, NEW_KINDS['work'] + NEW_KINDS['personal'])

    def test_the_reply_has_the_existing_work_searchs_fields(self):
        got = find('vela')
        self.assertLessEqual({'items', 'unavailable'}, set(got))
        for row in got['items']:
            self.assertLessEqual({'kind', 'id', 'title', 'detail'}, set(row))

    def test_the_limits_are_the_existing_searchs(self):
        self.assertEqual((MIN_QUERY, MAX_QUERY, MAX_TEXT, LIMIT), (2, 120, 300, 50))


class Finding(TestCase):
    def test_by_name_whatever_the_capitals(self):
        self.assertEqual(ids(find('DANA')), [('colleague', 'dana-whitfield')])
        self.assertEqual(ids(find('  orbit   loom ')), [('deal', 'orbit')])

    def test_by_the_line_under_the_name_as_the_prototype_does(self):
        self.assertEqual(ids(find('boston')), [('colleague', 'dana-whitfield')])
        self.assertEqual(ids(find('term sheet')), [('deal', 'vela')])

    def test_one_query_can_find_several_kinds(self):
        self.assertEqual(ids(find('vela')), [('client', 'vela-co'), ('deal', 'vela')])
        # A trip to Seattle and the colleague in the Seattle office.
        self.assertEqual(ids(find('seattle')), [('trip', 't1'), ('colleague', 'raj-mehta')])

    def test_each_row_says_what_to_open(self):
        self.assertEqual([r['target'] for r in find('vela')['items']], ['client:vela-co', 'deal:vela'])
        self.assertEqual(find('ruth', 'personal')['items'][0]['target'], 'family:ruth')

    def test_no_matches_is_a_valid_empty_answer(self):
        got = find('zzqx')
        self.assertEqual((got['items'], got['unavailable'], got['state'], got['more']), ([], [], 'available', 0))

    def test_the_agent_is_the_sides_own(self):
        self.assertEqual((find('vela')['agent'], find('ruth', 'personal')['agent']), ('punch', 'caesar'))
        self.assertEqual(AGENT, dict(work='punch', personal='caesar'))

    def test_the_reply_carries_the_query_as_matched(self):
        self.assertEqual(find('  Orbit   LOOM ')['query'], 'orbit loom')

    def test_nothing_from_inside_a_record_is_read_or_returned(self):
        data = changed('work', 'deal', [dict(id='vela', side='work', title='Vela Thermal', detail='Term sheet',
                                             notes='Founder mentioned a bridge round', next_step='Send references')])
        self.assertEqual(find('bridge', data=data)['items'], [])
        self.assertEqual(find('references', data=data)['items'], [])
        self.assertEqual(sorted(find('vela', data=data)['items'][1]), ['detail', 'id', 'kind', 'target', 'title'])

    def test_the_reader_is_not_changed(self):
        data = copy.deepcopy(DATA)
        find_new(authorize=YES, read_records=lambda side, kind: data[side][kind], side='work', query='vela')
        self.assertEqual(data, DATA)


class Order(TestCase):
    def test_exact_name_then_starts_with_then_holds_then_the_line_under(self):
        rows = [dict(id='a', side='work', title='North Vela Holdings', detail=None),
                dict(id='b', side='work', title='Vela', detail=None),
                dict(id='c', side='work', title='Vela Thermal', detail=None),
                dict(id='d', side='work', title='Arc Loom', detail='Introduced by Vela')]   # sorts first by name
        got = find('vela', data=changed('work', 'deal', rows))
        self.assertEqual([r['id'] for r in got['items'] if r['kind'] == 'deal'], ['b', 'c', 'a', 'd'])

    def test_ties_go_by_name_then_kind_then_id(self):
        self.assertEqual(ids(find('vela')), [('client', 'vela-co'), ('deal', 'vela')])
        rows = [dict(id='z', side='work', title='Vela Thermal', detail=None),
                dict(id='b', side='work', title='Vela Thermal', detail=None)]
        self.assertEqual([r['id'] for r in find('vela', data=changed('work', 'deal', rows))['items']
                          if r['kind'] == 'deal'], ['b', 'z'])

    def test_rank_is_the_existing_searchs_for_a_name_match(self):
        # release/universal_search.rank on Dec 18: (0 exact, 1 starts with, 2 otherwise; name; kind; id).
        for title, place in (('vela', 0), ('Vela Thermal', 1), ('North Vela', 2)):
            self.assertEqual(rank(dict(title=title, kind='deal', id='x'), 'vela'),
                             (place, normalize(title), 'deal', 'x'))

    def test_the_limit_holds_and_the_rest_are_counted(self):
        rows = [dict(id='d%02d' % n, side='work', title='Vela %02d' % n, detail=None) for n in range(60)]
        got = find('vela', data=changed('work', 'deal', rows))
        self.assertEqual((len(got['items']), got['more']), (50, 11))    # 60 deals and the client named Vela
        got = find('vela', data=changed('work', 'deal', rows), limit=5)
        self.assertEqual((len(got['items']), got['more']), (5, 56))

    def test_a_limit_out_of_range_is_refused(self):
        for limit in (0, 51, -1, 2.5, '10', True, None):
            with self.assertRaises(ValueError):
                find('vela', limit=limit)


class Query(TestCase):
    def test_fewer_than_two_characters_searches_nothing(self):
        calls = []
        for query in ('', ' ', 'v', ' v  '):
            got = find_new(authorize=YES, read_records=reader(calls=calls), side='work', query=query)
            self.assertEqual((got['state'], got['items'], got['unavailable']), ('too_short', [], []))
        self.assertEqual(calls, [])
        self.assertEqual(find('ve')['state'], 'available')

    def test_a_query_that_is_not_plain_text_is_refused(self):
        for bad in (None, 5, ['vela'], 'v' * 121, 'vela\x00', 'vela\nthermal', 'vela\x9f'):
            with self.assertRaises(ValueError):
                find(bad)
            with self.assertRaises(ValueError):
                one_list([], scope='all', query=bad)
        self.assertEqual(find('v' * 120)['items'], [])

    def test_normalize(self):
        self.assertEqual(normalize('  Vela   THERMAL '), 'vela thermal')
        self.assertEqual(normalize('Stra\u00dfe'), 'strasse')

    def test_an_unknown_side_is_refused(self):
        for side in ('all', 'both', None, 'Work'):
            with self.assertRaises(ValueError):
                find('vela', side)


class NotRead(TestCase):
    def test_a_kind_that_could_not_be_read_is_listed_not_passed_off_as_no_matches(self):
        got = find('vela', data=changed('work', 'deal', None))
        self.assertEqual(got['unavailable'], ['deal'])
        self.assertEqual(ids(got), [('client', 'vela-co')])           # the rest is still searched

    def test_nothing_read_at_all(self):
        data = dict(work=dict.fromkeys(NEW_KINDS['work']), personal=PERSONAL)
        got = find('vela', data=data)
        self.assertEqual((got['items'], got['unavailable']), ([], list(NEW_KINDS['work'])))

    def test_an_empty_kind_is_read_and_empty(self):
        self.assertEqual(find('vela', data=changed('work', 'deal', []))['unavailable'], [])

    def test_rows_that_cannot_be_shown_are_left_out_and_counted(self):
        bad = [dict(id='a', side='work', title='', detail=None), dict(id='b', side='work', title=None, detail=None),
               dict(id='c', side='work', title='Vela ' + 'x' * 300, detail=None),
               dict(id='d', side='work', title='Vela\x07', detail=None),
               dict(id='e', side='work', title='Vela', detail=7),
               dict(id='', side='work', title='Vela', detail=None),
               dict(id=None, side='work', title='Vela', detail=None),
               dict(id='ok', side='work', title='Vela Two', detail=None)]
        got = find('vela', data=changed('work', 'deal', bad))
        self.assertEqual(got['left_out'], 7)
        self.assertEqual([r['id'] for r in got['items'] if r['kind'] == 'deal'], ['ok'])

    def test_the_same_id_twice_in_one_kind_is_refused(self):
        twice = [dict(id='vela', side='work', title='Vela Thermal', detail=None)] * 2
        with self.assertRaises(ValueError):
            find('vela', data=changed('work', 'deal', twice))

    def test_the_same_id_in_two_kinds_is_two_records(self):
        data = changed('work', 'client', [dict(id='vela', side='work', title='Vela Thermal', detail=None)])
        self.assertEqual(ids(find('vela', data=data)), [('client', 'vela'), ('deal', 'vela')])


class SidesStayApart(TestCase):
    def test_each_side_reads_only_its_own_kinds_from_its_own_reader(self):
        calls = []
        find_new(authorize=YES, read_records=reader(calls=calls), side='personal', query='seattle')
        self.assertEqual({side for side, _ in calls}, {'personal'})
        calls.clear()
        find_new(authorize=YES, read_records=reader(calls=calls), side='work', query='seattle')
        self.assertEqual({side for side, _ in calls}, {'work'})

    def test_a_personal_search_never_finds_a_work_record_and_the_reverse(self):
        self.assertEqual(ids(find('seattle', 'personal')), [('family', 'theo')])   # not the work trip, not Raj
        self.assertEqual(find('vela', 'personal')['items'], [])
        self.assertEqual(find('ruth', 'work')['items'], [])
        self.assertEqual(find('lisbon', 'work')['items'], [])

    def test_a_record_marked_for_the_other_side_is_refused_even_when_it_does_not_match(self):
        for side, other, kind in (('work', 'personal', 'deal'), ('personal', 'work', 'family'),
                                  ('work', 'personal', 'trip'), ('personal', 'work', 'trip')):
            rows = [dict(id='x', side=other, title='Unrelated', detail=None)]
            with self.assertRaises(ValueError):
                find('vela', side, data=changed(side, kind, rows))

    def test_a_record_with_no_mark_is_refused(self):
        with self.assertRaises(ValueError):
            find('vela', data=changed('work', 'deal', [dict(id='x', title='Vela', detail=None)]))

    def test_family_is_not_a_work_kind_and_deals_are_not_personal(self):
        self.assertNotIn('family', NEW_KINDS['work'])
        for kind in ('colleague', 'deal', 'client'):
            self.assertNotIn(kind, NEW_KINDS['personal'])

    def test_no_reply_names_the_other_side_or_its_agent(self):
        for side, other in (('work', ('personal', 'caesar')), ('personal', ('work', 'punch'))):
            text = repr(find('seattle', side))
            for word in other:
                self.assertNotIn("'%s'" % word, text)


def part(side, items=(), unavailable=()):
    return dict(side=side, items=[dict(i) for i in items], unavailable=list(unavailable))


OLD_WORK = [dict(kind='company', id='c' * 24, title='Vela Thermal', detail='Heat pumps for factories'),
            dict(kind='relationship', id='d' * 24, title='Devon Clarke')]         # the existing search's rows
OLD_PERSONAL = [dict(kind='tasks', id='call-vet', title='Call the vet about Vela')]


class TheSwitch(TestCase):
    def test_which_sides_each_scope_shows(self):
        self.assertEqual(in_scope('all'), ('work', 'personal'))
        self.assertEqual(in_scope('work'), ('work',))
        self.assertEqual(in_scope('personal'), ('personal',))
        self.assertEqual(SCOPES, ('all', 'work', 'personal'))
        for bad in ('both', None, 'All', ''):
            with self.assertRaises(ValueError):
                in_scope(bad)

    def test_the_scopes_and_agents_are_spelled_as_everywhere_else(self):
        import calendar_week, projects
        self.assertEqual(SCOPES, calendar_week.SCOPES)
        self.assertEqual(AGENT, projects.AGENT)

    def test_all_shows_both_sides_in_one_order(self):
        got = one_list([part('work', OLD_WORK), find('vela'), part('personal', OLD_PERSONAL),
                        find('vela', 'personal')], scope='all', query='Vela')
        self.assertEqual([(r['side'], r['kind'], r['title']) for r in got['items']], [
            ('work', 'client', 'Vela Thermal'), ('work', 'company', 'Vela Thermal'), ('work', 'deal', 'Vela Thermal'),
            ('personal', 'tasks', 'Call the vet about Vela'), ('work', 'relationship', 'Devon Clarke')])
        self.assertEqual((got['sides'], got['message'], got['unavailable']), (['work', 'personal'], None, []))

    def test_a_part_from_a_side_the_switch_does_not_show_is_refused(self):
        with self.assertRaises(ValueError):
            one_list([find('vela'), find('seattle', 'personal')], scope='work', query='vela')
        with self.assertRaises(ValueError):
            one_list([part('work', OLD_WORK)], scope='personal', query='vela')
        with self.assertRaises(ValueError):
            one_list([dict(items=OLD_WORK)], scope='all', query='vela')      # no side stamped

    def test_a_row_marked_for_the_other_side_inside_a_part_is_refused(self):
        row = dict(kind='family', id='ruth', title='Ruth', side='personal')
        with self.assertRaises(ValueError):
            one_list([part('work', [row])], scope='all', query='ruth')

    def test_work_only_and_personal_only(self):
        got = one_list([part('work', OLD_WORK), find('vela')], scope='work', query='vela')
        self.assertEqual({r['side'] for r in got['items']}, {'work'})
        self.assertEqual(got['sides'], ['work'])
        got = one_list([find('ruth', 'personal')], scope='personal', query='ruth')
        self.assertEqual([(r['side'], r['target']) for r in got['items']], [('personal', 'family:ruth')])

    def test_the_same_record_answered_twice_is_listed_once(self):
        got = one_list([find('orbit'), find('orbit')], scope='work', query='orbit')
        self.assertEqual(len(got['items']), 1)

    def test_a_trip_with_the_same_id_on_each_side_is_two_trips(self):
        data = changed('personal', 'trip', [dict(id='t1', side='personal', title='Seattle', detail='Weekend')])
        got = one_list([find('seattle'), find('seattle', 'personal', data=data)], scope='all', query='seattle')
        self.assertEqual([(r['side'], r['kind'], r['id']) for r in got['items'] if r['kind'] == 'trip'],
                         [('personal', 'trip', 't1'), ('work', 'trip', 't1')])

    def test_every_row_says_its_side_and_what_to_open(self):
        got = one_list([part('work', OLD_WORK)], scope='work', query='vela')
        self.assertEqual(got['items'][0], dict(side='work', kind='company', id='c' * 24, title='Vela Thermal',
                                               detail='Heat pumps for factories', target='company:' + 'c' * 24))

    def test_the_limit(self):
        many = [dict(kind='company', id='c%d' % n, title='Vela %02d' % n) for n in range(70)]
        got = one_list([part('work', many)], scope='work', query='vela')
        self.assertEqual((len(got['items']), got['more']), (50, 20))
        self.assertEqual(len(one_list([part('work', many)], scope='work', query='vela', limit=3)['items']), 3)
        with self.assertRaises(ValueError):
            one_list([], scope='work', query='vela', limit=0)

    def test_parts_are_not_changed(self):
        parts = [part('work', OLD_WORK, ['task']), find('vela')]
        before = copy.deepcopy(parts)
        one_list(parts, scope='all', query='vela')
        self.assertEqual(parts, before)


class Messages(TestCase):
    def test_no_matches_only_when_every_side_answered_and_everything_was_read(self):
        got = one_list([part('work'), part('personal')], scope='all', query='zzqx')
        self.assertEqual((got['items'], got['message']), ([], NO_MATCHES))
        self.assertEqual(NO_MATCHES, 'No matches.')                       # the prototype's words

    def test_a_kind_that_was_not_read_is_never_no_matches(self):
        got = one_list([part('work', unavailable=['deal', 'task']), part('personal')], scope='all', query='zzqx')
        self.assertEqual(got['message'], PARTLY)
        self.assertEqual(got['unavailable'], [dict(side='work', kind='deal'), dict(side='work', kind='task')])

    def test_a_side_that_gave_no_answer_is_listed(self):
        got = one_list([part('work')], scope='all', query='zzqx')
        self.assertEqual(got['unavailable'], [dict(side='personal', kind=None)])
        self.assertEqual(got['message'], PARTLY)

    def test_no_answer_from_anyone_is_search_unavailable(self):
        got = one_list([], scope='all', query='vela')
        self.assertEqual((got['items'], got['message']), ([], UNAVAILABLE))
        self.assertEqual(one_list([], scope='work', query='vela')['message'], 'Search unavailable')

    def test_matches_are_shown_without_a_message_and_what_was_missed_is_still_listed(self):
        got = one_list([find('vela', data=changed('work', 'deal', None))], scope='work', query='vela')
        self.assertEqual((got['message'], got['unavailable']), (None, [dict(side='work', kind='deal')]))
        self.assertEqual(len(got['items']), 1)

    def test_a_short_query_shows_nothing_and_says_nothing(self):
        got = one_list([part('work', OLD_WORK)], scope='work', query='v')
        self.assertEqual((got['items'], got['message']), ([], None))

    def test_the_same_missing_kind_is_listed_once(self):
        got = one_list([part('work', unavailable=['deal']), part('work', unavailable=['deal'])],
                       scope='work', query='zz')
        self.assertEqual(got['unavailable'], [dict(side='work', kind='deal')])


class ChangesNothing(TestCase):
    def test_a_found_row_only_opens(self):
        for reply in (find('vela'), one_list([find('vela')], scope='work', query='vela')):
            for row in reply['items']:
                self.assertEqual(row['target'], '%s:%s' % (row['kind'], row['id']))
            self.assertNotIn('change', reply)
            self.assertNotIn('needs_confirmation', reply)

    def test_the_module_has_only_these_functions(self):
        import inspect
        import search_index
        self.assertEqual([n for n, f in inspect.getmembers(search_index, inspect.isfunction)
                          if not n.startswith('_')], ['find_new', 'in_scope', 'normalize', 'one_list', 'rank'])
