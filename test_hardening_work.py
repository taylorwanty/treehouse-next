"""Break-it review, work side (Dec 24, 2026). See HARDENING.md.

Awkward inputs for every Punch-side module: empty lists, missing fields, duplicate names, dates in
the wrong order, very long text, and the same thing said two ways. The classes named "Fixed" hold
what broke: each test there failed before the fix. The classes named "Holds" are inputs that were
tried and already behaved. Made-up records only.
"""
import importlib
import inspect
import time
from unittest import TestCase

import test_boundary as tb

YES = lambda: True
TODAY = '2026-12-24'
NOW = '2026-12-24T13:00'
DROP = object()
# The same awkward values the personal-side review uses.
AWKWARD = (None, '', '   ', 0, -1, 1.5, True, 'x' * 5000, [], {}, 'not a date', '2026-02-30', '2031-01-01',
           '1900-01-01', float('nan'), float('inf'), 10 ** 12, ['a'], {'a': 1}, '2026-12-24T25:00',
           '2026-12-24 13:00', '\u202e\x00', DROP)
WORK = sorted(name for name, (build, side) in tb.ONE_SIDE.items() if side == 'work')


def refused(error):
    """A refusal a route can report: a ValueError, a PermissionError, or a plain LookupError
    ("no such colleague"). A KeyError, TypeError or AttributeError is a crash."""
    return isinstance(error, (ValueError, PermissionError)) or type(error) is LookupError


class EveryFieldOfEveryWorkRecord(TestCase):
    """The sweep: every field of every sample record test_boundary.py keeps for a Punch-only module is
    removed or given each awkward value, and every sample call is made. A new Punch-only module is
    swept as soon as it joins ONE_SIDE."""

    def fields(self, build):
        found, keep = {}, tb.with_mark

        def watch(record, marks, slot):
            found.setdefault(slot, set()).update(record)
            return keep(record, marks, slot)
        tb.with_mark = watch
        try:
            build({})
        finally:
            tb.with_mark = keep
        return found

    def test_the_work_modules_are_all_here(self):
        self.assertEqual(WORK, ['briefing_sections', 'client_cadence', 'client_items', 'colleagues', 'deal_stage',
                                'intro_paths', 'investor_page', 'meeting_prep', 'outreach_followup',
                                'pipeline_move', 'portfolio_news', 'prospects_auto', 'trello_pipeline',
                                'trip_people', 'work_rhythm'],
                         'A new Punch-only module is swept by itself; add its findings to HARDENING.md.')

    def test_an_awkward_value_in_any_field_is_refused_or_read_but_never_a_crash(self):
        keep, tried = tb.with_mark, 0
        for name in WORK:
            build = tb.ONE_SIDE[name][0]
            for slot, keys in sorted(self.fields(build).items()):
                for key in sorted(keys):
                    for bad in AWKWARD:
                        if (name, slot, key) == ('meeting_prep', 'meeting', 'topics') and bad is DROP:
                            continue  # the sample call itself reads meeting['topics'] before the module is called

                        def change(record, marks, at, slot=slot, key=key, bad=bad):
                            record = dict(record)
                            if at == slot:
                                record.pop(key, None) if bad is DROP else record.update({key: bad})
                            return record
                        tb.with_mark = change
                        try:
                            for n, call in enumerate(build({})[0]):
                                tried += 1
                                try:
                                    call()
                                except Exception as error:
                                    if not refused(error):
                                        self.fail('%s call %d, %s.%s = %s: %s %s' % (
                                            name, n, slot, key, 'field removed' if bad is DROP else repr(bad)[:30],
                                            type(error).__name__, error))
                        finally:
                            tb.with_mark = keep
        self.assertGreater(tried, 10000)

    def test_an_awkward_argument_is_refused_or_read_but_never_a_crash(self):
        tried = 0
        for name in WORK:
            module, build = importlib.import_module(name), tb.ONE_SIDE[name][0]
            own = {n: f for n, f in vars(module).items()
                   if inspect.isfunction(f) and not n.startswith('_') and f.__module__ == name}
            for fname, fn in sorted(own.items()):
                signature = inspect.signature(fn)
                for arg in signature.parameters:
                    if arg == 'authorize' or arg.startswith('read_'):
                        continue
                    for bad in AWKWARD[:-1]:
                        def changed(*a, _fn=fn, _sig=signature, _arg=arg, _bad=bad, **k):
                            bound = _sig.bind(*a, **k)
                            bound.arguments[_arg] = _bad
                            return _fn(*bound.args, **bound.kwargs)
                        setattr(module, fname, changed)
                        try:
                            for n, call in enumerate(build({})[0]):
                                tried += 1
                                try:
                                    call()
                                except Exception as error:
                                    if not refused(error):
                                        self.fail('%s.%s(%s=%s): %s %s' % (name, fname, arg, repr(bad)[:30],
                                                                           type(error).__name__, error))
                        finally:
                            setattr(module, fname, fn)
        self.assertGreater(tried, 2000)

    def test_the_refusal_says_what_was_wrong_and_keeps_the_first_error(self):
        from client_items import client_items
        try:
            client_items(authorize=YES, read_items=lambda: [dict(id='i1')], read_actions=lambda: [], company_id='c1')
        except ValueError as error:
            self.assertIn("KeyError('kind')", str(error))
            self.assertIsInstance(error.__cause__, KeyError)
        else:
            self.fail('a record with no kind was accepted')

    def test_the_owner_check_and_a_plain_not_found_still_come_through_as_themselves(self):
        import colleagues
        with self.assertRaises(PermissionError):
            colleagues.colleague_list(authorize=lambda: False, read_colleagues=None, read_portfolio=None)
        with self.assertRaises(LookupError) as caught:
            colleagues.colleague_page(authorize=YES, read_colleagues=lambda: [], read_portfolio=lambda: [],
                                      colleague_id='nobody')
        self.assertIs(type(caught.exception), LookupError)


class DealStageFixed(TestCase):
    def test_a_very_long_note_does_not_hang_and_proposes_nothing(self):
        from deal_stage import propose_stage
        for word in ('sent ', 'spoke ', 'open '):
            started = time.time()
            self.assertIsNone(propose_stage(word * 20000, 'intro_call'))
            self.assertLess(time.time() - started, 1.0)

    def test_a_long_but_ordinary_recap_is_still_read(self):
        from deal_stage import propose_stage, MAX_NOTE
        note = 'We walked through the model. ' * 100 + 'I sent the term sheet on Friday.'
        self.assertLess(len(note), MAX_NOTE)
        self.assertEqual(propose_stage(note, 'investor_call')['to'], 'term_sheet_out')

    def test_a_note_about_an_earlier_step_never_moves_a_deal_backwards(self):
        from deal_stage import propose_stage
        self.assertIsNone(propose_stage('We sent the diligence list back in May', 'closed'))
        self.assertIsNone(propose_stage('The data room is open', 'term_sheet_out'))
        self.assertIsNone(propose_stage('Sent the term sheet', 'underwriting_and_loan_docs'))
        self.assertEqual(propose_stage('Sent the term sheet', 'data_room_review')['to'], 'term_sheet_out')


class DealStageHolds(TestCase):
    def test_empty_and_odd_text(self):
        from deal_stage import propose_stage, group_for_view
        for text in ('', '   ', None, 5, [], '?!', 'x' * 100000):
            self.assertIsNone(propose_stage(text, 'intro_call'))
        self.assertEqual(group_for_view([]), dict(you=[], them=[], stalled=[], done=[]))

    def test_the_same_no_said_several_ways(self):
        from deal_stage import propose_stage
        for text in ('The data room isn\u2019t open yet', "They haven't sent the diligence list", 'Not signed',
                     'No term sheet was sent', 'They never signed'):
            self.assertIsNone(propose_stage(text, 'intro_call'), text)


class IntroPathsFixed(TestCase):
    def paths(self, **over):
        from intro_paths import rank_paths
        args = dict(authorize=YES, contacts=[], colleagues=[], portfolio=[],
                    company=dict(investors=[dict(id='v1', name='Tidewater Ventures', role='lead')]))
        args.update(over)
        return rank_paths(**args)

    def test_a_contact_he_has_never_contacted_is_not_a_way_in_and_does_not_stop_the_page(self):
        got = self.paths(contacts=[dict(name='Tess Nakamura', investor_id='v1', last_contact=None, source='list'),
                                   dict(name='Sam Reyes', investor_id='v1', last_contact='2026-11-02', source='email')])
        self.assertEqual([p['person'] for p in got], ['Sam Reyes'])

    def test_a_portfolio_line_with_no_date_is_not_a_path_and_does_not_stop_the_page(self):
        port = [dict(name='Orbit Labs', investor_id='v1', manager='Dana Whitfield', source='firm list', as_of=None),
                dict(name='Kestrel Optics', investor_id='v1', manager='Raj Mehta', source='firm list',
                     as_of='2026-12-01')]
        got = self.paths(portfolio=port)
        self.assertEqual([(p['person'], p['as_of']) for p in got], [('Raj Mehta', '2026-12-01')])
        self.assertTrue(all(p['as_of'] and p['source'] for p in got))   # every path still carries both

    def test_the_same_contact_listed_twice_is_one_path_with_the_newer_date(self):
        twice = [dict(name='Sam Reyes', investor_id='v1', last_contact='2026-09-01', source='email'),
                 dict(name='sam  reyes', investor_id='v1', last_contact='2026-11-02', source='call')]
        got = self.paths(contacts=twice)
        self.assertEqual([(p['person'], p['as_of'], p['source']) for p in got], [('sam  reyes', '2026-11-02', 'call')])

    def test_a_colleague_whose_name_is_written_two_ways_is_not_also_listed_as_possible(self):
        team = [dict(name='Dana Whitfield', office='Boston office',
                     knows=[dict(investor_id='v1', source='note', as_of='2026-10-14')])]
        port = [dict(name='Orbit Labs', investor_id='v1', manager='dana  whitfield', source='firm list',
                     as_of='2026-12-01')]
        got = self.paths(colleagues=team, portfolio=port)
        self.assertEqual([(p['kind'], p['person']) for p in got], [('colleague_knows', 'Dana Whitfield')])

    def test_the_same_manager_on_two_lines_for_one_company_is_one_possible_path(self):
        port = [dict(name='Orbit Labs', investor_id='v1', manager='Dana Whitfield', source='firm list',
                     as_of='2026-12-01')] * 2
        self.assertEqual(len(self.paths(portfolio=port)), 1)


class IntroPathsHolds(TestCase):
    def test_nothing_known_is_an_empty_list(self):
        from intro_paths import rank_paths
        self.assertEqual(rank_paths(authorize=YES, company=dict(investors=[]), contacts=[], colleagues=[],
                                    portfolio=[]), [])

    def test_dates_written_another_way_are_refused(self):
        from intro_paths import rank_paths
        for bad in ('11/02/2026', '2026-11-2', '2026-02-30'):
            with self.assertRaises(ValueError):
                rank_paths(authorize=YES, company=dict(investors=[dict(id='v1', name='T', role='lead')]),
                           contacts=[dict(name='Sam', investor_id='v1', last_contact=bad, source='x')],
                           colleagues=[], portfolio=[])


class ClientItemsFixed(TestCase):
    ITEMS = [dict(id='i1', company_id='c1', kind='deal', title='Venture loan', move='you', stage='intro_call')]

    def actions(self, *rows):
        return [dict(dict(id='a%d' % n, item_id='i1', company_id='c1', title='Send references', due=None,
                          done_at=None), **r) for n, r in enumerate(rows)]

    def page(self, actions, items=None):
        from client_items import client_items
        return client_items(authorize=YES, read_items=lambda: list(items or self.ITEMS),
                            read_actions=lambda: actions, company_id='c1')

    def test_two_actions_with_no_title_are_not_taken_for_the_same_action(self):
        for a, b in ((None, None), ('', ''), ('???', '!!!'), ('  ', None)):
            got = self.page(self.actions(dict(title=a), dict(title=b)))
            self.assertEqual(got['items'][0]['actions'], ['a0', 'a1'], (a, b))
            self.assertEqual(got['possible_duplicates'], [])

    def test_the_same_action_written_twice_is_still_caught(self):
        got = self.page(self.actions(dict(title='Send references'), dict(title='send  references!')))
        self.assertEqual(got['possible_duplicates'], [['a0', 'a1']])

    def test_a_due_date_written_another_way_is_refused_not_shown_as_due(self):
        from client_items import open_actions
        for bad in ('12/31/2026', 'Dec 31', '2026-13-01', '2026-1-5', 20261231):
            with self.assertRaises(ValueError, msg=bad):
                open_actions(authorize=YES, read_items=lambda: list(self.ITEMS),
                             read_actions=lambda: self.actions(dict(due=bad)), view='home', today=TODAY)

    def test_a_due_date_or_due_time_written_the_one_way_is_accepted(self):
        from client_items import open_actions
        for good in ('2026-12-24', '2026-12-24T09:00', None):
            got = open_actions(authorize=YES, read_items=lambda: list(self.ITEMS),
                               read_actions=lambda: self.actions(dict(due=good)), view='act')
            self.assertEqual(len(got), 1)

    def test_home_needs_a_real_day(self):
        from client_items import open_actions
        for bad in ('2026-13-45', '2026-02-30'):
            with self.assertRaises(ValueError):
                open_actions(authorize=YES, read_items=lambda: list(self.ITEMS), read_actions=lambda: [],
                             view='home', today=bad)

    def test_completing_needs_a_time_written_the_one_way(self):
        from client_items import complete
        actions = self.actions(dict())
        for bad in ('yesterday', '2026-12-24', '2026-12-24 13:00', '2026-12-24T13:00:00', '13:00'):
            with self.assertRaises(ValueError, msg=bad):
                complete(actions, 'a0', at=bad)
        self.assertEqual(complete(actions, 'a0', at=NOW), dict(id='a0', done_at=NOW))

    def test_the_count_refuses_the_same_item_twice_as_the_page_does(self):
        from client_items import needs_you
        with self.assertRaises(ValueError):
            needs_you(authorize=YES, read_items=lambda: self.ITEMS * 2)


class ClientItemsHolds(TestCase):
    def test_nothing_at_all(self):
        from client_items import client_items, open_actions, needs_you
        empty = dict(authorize=YES, read_items=lambda: [], read_actions=lambda: [])
        self.assertEqual(client_items(company_id='c1', **empty)['items'], [])
        self.assertEqual(open_actions(view='act', **empty), [])
        self.assertEqual(needs_you(authorize=YES, read_items=lambda: []), 0)

    def test_a_very_long_title_passes_through_whole(self):
        from client_items import client_items
        long = 'Loan ' * 4000
        items = [dict(id='i1', company_id='c1', kind='deal', title=long, move='you', stage='intro_call')]
        got = client_items(authorize=YES, read_items=lambda: items, read_actions=lambda: [], company_id='c1')
        self.assertEqual(got['items'][0]['title'], long)


class CompanyIdsSaidTwoWaysFixed(TestCase):
    """A stray space around a company id must not make a second item or a second deal."""

    def test_no_second_quarterly_call_when_the_open_item_has_a_stray_space(self):
        from client_cadence import cadence
        clients = [dict(company_id='c1', name='Nimbus Farms', client_since=None, last_call='2026-06-01',
                        last_investor_check_in=None)]
        items = [dict(id='i1', company_id=' c1 ', kind='quarterly_call', title='Quarterly call', move='you')]
        got = cadence(authorize=YES, read_clients=lambda: clients, read_items=lambda: items, today=TODAY)
        self.assertEqual([i['kind'] for i in got['new_items']], ['investor_check_in'])  # none on record: raised (Dec 25)
        self.assertEqual(got['clients'][0]['quarterly_call']['open_item'], 'i1')

    def test_no_second_deal_when_the_open_deal_has_a_stray_space(self):
        from pipeline_move import move_state, propose_move
        items = [dict(id='i1', company_id='c1 ', kind='deal', title='Venture loan', move='them',
                      stage='data_room_review')]
        self.assertEqual(move_state(authorize=YES, read_items=lambda: items, company_id='c1')['state'], 'open')
        self.assertIsNone(propose_move(authorize=YES, read_items=lambda: items, today=TODAY,
                                       company=dict(company_id=' c1', name='Harbor Robotics')))

    def test_a_company_he_passed_on_with_a_stray_space_still_needs_his_say(self):
        from pipeline_move import propose_move
        items = [dict(id='i1', company_id=' c1', kind='deal', title='Venture loan', move='passed',
                      stage='intro_call')]
        self.assertIsNone(propose_move(authorize=YES, read_items=lambda: items, today=TODAY,
                                       company=dict(company_id='c1', name='Harbor Robotics')))


class CadenceHolds(TestCase):
    def run_one(self, **client):
        from client_cadence import cadence
        row = dict(company_id='c1', name='Nimbus Farms', client_since=None, last_call=None,
                   last_investor_check_in=None)
        row.update(client)
        return cadence(authorize=YES, read_clients=lambda: [row], read_items=lambda: [], today=TODAY)

    def test_no_clients_and_no_dates(self):
        from client_cadence import cadence
        got = cadence(authorize=YES, read_clients=lambda: [], read_items=lambda: [], today=TODAY)
        self.assertEqual((got['clients'], got['new_items']), ([], []))
        self.assertEqual(self.run_one()['clients'][0]['quarterly_call']['status'], 'no_record')

    def test_dates_in_the_wrong_order_or_written_another_way_are_refused(self):
        for bad in (dict(last_call='2026-12-25'), dict(client_since='2027-01-01'), dict(last_call='6/1/2026'),
                    dict(last_investor_check_in='2026-02-30'), dict(last_call=20260601)):
            with self.assertRaises(ValueError, msg=bad):
                self.run_one(**bad)

    def test_two_clients_with_one_name_are_two_clients(self):
        from client_cadence import cadence
        clients = [dict(company_id=c, name='Nimbus', client_since=None, last_call='2026-06-01',
                        last_investor_check_in=None) for c in ('c1', 'c2')]
        got = cadence(authorize=YES, read_clients=lambda: clients, read_items=lambda: [], today=TODAY)
        self.assertEqual([i['company_id'] for i in got['new_items'] if i['kind'] == 'quarterly_call'], ['c1', 'c2'])
        self.assertEqual(len(got['new_items']), 4)  # and an investor check-in each, none being on record (Dec 25)


class PortfolioNewsFixed(TestCase):
    PORT = [dict(id='c1', name='Marlow Systems', manager=None), dict(id='c2', name='Orbit Labs', manager='Dana Whitfield')]

    def alert(self, id='a1', **over):
        a = dict(id=id, company_id='c1', title='Marlow Systems opens a second office', source='Outlet',
                 url=None, at='2026-12-24T09:00')
        a.update(over)
        return a

    def news(self, alerts, port=None):
        from portfolio_news import portfolio_news
        return portfolio_news(authorize=YES, read_alerts=lambda: alerts, read_portfolio=lambda: port or self.PORT)

    def test_a_very_long_headline_does_not_hang(self):
        from portfolio_news import classify
        for word in ('ceo ', 'exits '):
            started = time.time()
            classify(word * 20000)
            self.assertLess(time.time() - started, 1.0)

    def test_a_big_change_at_the_start_of_a_long_headline_is_still_seen(self):
        from portfolio_news import classify
        self.assertEqual(classify('Marlow Systems files for bankruptcy ' + 'and more ' * 500), 'shutdown')

    def test_an_alert_with_no_headline_or_no_time_is_left_out_and_counted(self):
        good = self.alert()
        for bad in (self.alert('a2', title=None), self.alert('a2', title='   '), self.alert('a2', at=None),
                    self.alert('a2', title=7)):
            got = self.news([good, bad])
            self.assertEqual([s['id'] for s in got['yours']], ['a1'])
            self.assertEqual(got['unreadable'], 1)
        self.assertEqual(self.news([good])['unreadable'], 0)

    def test_a_time_written_another_way_is_refused(self):
        for bad in ('2026-12-24 09:00', '2026-12-24', '12/24/2026 9am', '2026-12-24T09:00:00'):
            with self.assertRaises(ValueError, msg=bad):
                self.news([self.alert(at=bad)])

    def test_one_manager_written_two_ways_on_the_firm_list_is_not_two_managers(self):
        port = [dict(name='Orbit Labs', manager='Dana Whitfield'), dict(name='Orbit Labs', manager='dana  whitfield')]
        got = self.news([self.alert(company_id='orbit-labs', title='Orbit Labs lays off staff')], port)
        self.assertEqual(got['colleagues_big'][0]['manager'], 'Dana Whitfield')

    def test_the_summary_names_a_manager_once(self):
        port = [dict(id='c2', name='Orbit Labs', manager='Dana Whitfield'),
                dict(id='c3', name='Kestrel Optics', manager='dana whitfield')]
        got = self.news([self.alert('a1', company_id='c2', title='Orbit Labs lays off staff'),
                         self.alert('a2', company_id='c3', title='Kestrel Optics is acquired')], port)
        self.assertEqual(got['summary']['managers'], ['Dana Whitfield'])

    def test_two_really_different_managers_are_still_refused(self):
        port = [dict(name='Orbit Labs', manager='Dana Whitfield'), dict(name='Orbit Labs', manager='Raj Mehta')]
        with self.assertRaises(ValueError):
            self.news([], port)


class PortfolioNewsHolds(TestCase):
    def test_nothing_at_all(self):
        from portfolio_news import portfolio_news, merge, classify
        got = portfolio_news(authorize=YES, read_alerts=lambda: [], read_portfolio=lambda: [])
        self.assertEqual((got['yours'], got['routine_count'], got['not_in_portfolio']), ([], 0, 0))
        self.assertEqual(merge([]), [])
        for odd in (None, '', 5, []):
            self.assertIsNone(classify(odd))

    def test_one_story_said_two_ways_is_one_story(self):
        from portfolio_news import merge
        rows = [dict(id='a1', company_id='c1', title='Marlow Systems opens a second office - Outlet', source='Outlet',
                     url=None, at='2026-12-24T09:00'),
                dict(id='a2', company_id='c1', title='MARLOW SYSTEMS OPENS A SECOND OFFICE!', source='Wire',
                     url=None, at='2026-12-24T10:00')]
        self.assertEqual(len(merge(rows)), 1)


class MeetingPrepFixed(TestCase):
    def meeting(self, **over):
        m = dict(id='m1', side='work', about='deal:vela', goal='Agree the next step', commitments=[], bring_up=[],
                 topics=[], last=[])
        m.update(over)
        return m

    def prep(self, **over):
        from meeting_prep import prepare
        return prepare(authorize=YES, read_meeting=lambda i: self.meeting(**over), meeting_id='m1', today=TODAY)

    def test_layoffs_spelled_other_ways_are_still_never_offered(self):
        from meeting_prep import pick_topics
        for question in ('How are you handling the lay-offs?', 'Are the lay offs behind you?',
                         'Will you be laying off more people?', 'Did the supplier sue you?',
                         'Is the supplier suing you?', 'Who sues whom here?'):
            topic = dict(id='t1', question=question, source='Wall Street Journal', as_of=TODAY, fits='Timing')
            chosen, left = pick_topics([topic], today=TODAY)
            self.assertEqual((chosen, left['awkward']), ([], 1), question)

    def test_an_ordinary_question_is_still_offered(self):
        from meeting_prep import pick_topics
        topic = dict(id='t1', question='Does the rate hold change your timing?', source='Wall Street Journal',
                     as_of=TODAY, fits='They are timing a round')
        self.assertEqual(len(pick_topics([topic], today=TODAY)[0]), 1)

    def test_a_last_time_line_with_no_date_is_refused_cleanly(self):
        with self.assertRaises(ValueError):
            self.prep(last=[dict(on=None, text='Talked about the data room')])

    def test_dates_missing_from_other_parts_are_refused_cleanly(self):
        for over in (dict(commitments=[dict(id='c1', owner='you', made_on=None, text='Send references',
                                            source='recap')]),
                     dict(topics=[dict(id='t1', question='Timing?', source='WSJ', as_of=None, fits='x')])):
            with self.assertRaises(ValueError):
                self.prep(**over)


class MeetingPrepHolds(TestCase):
    def test_empty_everything_is_no_prep(self):
        from meeting_prep import prepare, pick_topics
        empty = dict(id='m1', side='work', about=None, goal='  ', commitments=[], bring_up=[], topics=[], last=[])
        self.assertIsNone(prepare(authorize=YES, read_meeting=lambda i: empty, meeting_id='m1', today=TODAY))
        self.assertIsNone(prepare(authorize=YES, read_meeting=lambda i: dict(id='m1', side='work'),
                                  meeting_id='m1', today=TODAY))
        self.assertEqual(pick_topics([], today=TODAY)[0], [])

    def test_a_commitment_dated_after_today_or_a_stale_topic_is_left_out(self):
        from meeting_prep import prepare
        m = dict(id='m1', side='work', goal='Go',
                 commitments=[dict(id='c1', owner='you', made_on='2026-12-25', text='Later', source='recap')],
                 topics=[dict(id='t1', question='Old news?', source='WSJ', as_of='2026-11-01', fits='x'),
                         dict(id='t2', question='Tomorrow?', source='WSJ', as_of='2026-12-25', fits='x')])
        got = prepare(authorize=YES, read_meeting=lambda i: m, meeting_id='m1', today=TODAY)
        self.assertEqual((got['open'], got['topics'], got['left_out']['stale']), ([], [], 2))


class SentWithNoDateFixed(TestCase):
    def test_outreach_refuses_a_sent_message_with_no_date_cleanly(self):
        from outreach_followup import outreach_list
        for state in ('sent', 'replied'):
            rows = [dict(id='o1', side='work', person='ana', channel='email', state=state, drafted_by=None,
                         sent_on=None)]
            with self.assertRaises(ValueError, msg=state):
                outreach_list(authorize=YES, read_outreach=lambda: rows, today=TODAY)

    def test_work_rhythm_refuses_a_sent_message_or_a_meeting_with_no_date_cleanly(self):
        from work_rhythm import work_rhythm
        for activity in (dict(reach_outs=[dict(id='o1', sent=True, sent_on=None)]),
                         dict(meetings=[dict(id='m1', on=None, held=True, recapped=False)])):
            with self.assertRaises(ValueError):
                work_rhythm(authorize=YES, read_activity=lambda d: activity, day=TODAY)


class OutreachAndRhythmHolds(TestCase):
    def test_nothing_at_all(self):
        from outreach_followup import outreach_list
        from work_rhythm import work_rhythm
        got = outreach_list(authorize=YES, read_outreach=lambda: [], today=TODAY)
        self.assertEqual((got['drafts'], got['no_reply'], got['waiting']['label']), ([], [], None))
        got = work_rhythm(authorize=YES, read_activity=lambda d: {}, day=TODAY)
        self.assertEqual((got['done'], got['of']), (0, 0))
        got = work_rhythm(authorize=YES, read_activity=lambda d: dict(reach_outs=[], meetings=[], moves=[],
                                                                      briefing=dict(published=False)), day=TODAY)
        self.assertEqual([r['key'] for r in got['rows']], ['reach_out', 'moves'])

    def test_a_draft_needs_no_date_and_a_sent_date_after_today_is_refused(self):
        from outreach_followup import outreach_list
        draft = [dict(id='o1', side='work', person='ana', channel='email', state='draft', drafted_by='you',
                      sent_on=None)]
        self.assertEqual(len(outreach_list(authorize=YES, read_outreach=lambda: draft, today=TODAY)['drafts']), 1)
        late = [dict(id='o1', side='work', person='ana', channel='email', state='sent', drafted_by=None,
                     sent_on='2026-12-25')]
        with self.assertRaises(ValueError):
            outreach_list(authorize=YES, read_outreach=lambda: late, today=TODAY)

    def test_two_messages_to_one_person_are_one_live_message(self):
        from outreach_followup import outreach_list
        rows = [dict(id='o%d' % n, side='work', person='ana', channel='email', state='sent', drafted_by=None,
                     sent_on=day) for n, day in enumerate(('2026-12-01', '2026-12-22'))]
        got = outreach_list(authorize=YES, read_outreach=lambda: rows, today=TODAY)
        self.assertEqual((got['no_reply'], got['waiting']['count']), ([], 1))


class NamesNotInLatinLettersFixed(TestCase):
    """The key made from a name dropped every letter outside a to z, so two different names could
    become one key, and a name with none became the empty key."""
    A, B = '\u5317\u4eac\u79d1\u6280', '\u4e0a\u6d77\u673a\u5668\u4eba'   # two made-up company names

    def test_the_firm_list_keeps_two_such_companies_apart(self):
        from tools.firm_list_import import import_firm_list
        text = 'Company,Investor,Manager\n%s,Tidewater Ventures,Dana Example\n%s,Longshore Capital,Raj Example\n' \
               % (self.A, self.B)
        got = import_firm_list(authorize=YES, work_allows=True, text=text, source='Exported by Taylor',
                               as_of='2026-12-20', today=TODAY)
        self.assertEqual((got['companies'], got['conflicts']), (2, []))
        self.assertEqual([r['manager'] for r in got['rows']], ['Dana Example', 'Raj Example'])

    def test_colleagues_and_news_and_the_investor_page_keep_them_apart(self):
        import colleagues, investor_page, portfolio_news
        port = [dict(name=self.A, investor_id='v1', manager='Dana Whitfield', source='firm list', as_of='2026-12-01'),
                dict(name=self.B, investor_id='v1', manager='Raj Mehta', source='firm list', as_of='2026-12-01')]
        got = colleagues.colleague_list(authorize=YES, read_colleagues=lambda: [], read_portfolio=lambda: port)
        self.assertEqual([c['companies'] for c in got['colleagues']], [1, 1])
        got = portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: [], read_portfolio=lambda: port)
        self.assertEqual(got['routine_count'], 0)
        page = investor_page.investor_page(
            authorize=YES, read_investor=lambda i: dict(id='v1', name='Tidewater Ventures'),
            read_contacts=lambda: [], read_colleagues=lambda: [], read_portfolio=lambda: port,
            read_fundings=lambda: [], investor_id='v1', today=TODAY)
        self.assertEqual(len(page['portfolio']), 2)

    def test_two_colleagues_with_such_names_are_two_colleagues(self):
        import colleagues, trip_people
        team = [dict(name='\u674e\u96f7', office='Seattle office'), dict(name='\u738b\u82b3', office='Seattle office')]
        got = colleagues.colleague_list(authorize=YES, read_colleagues=lambda: team, read_portfolio=lambda: [])
        self.assertEqual(len({c['id'] for c in got['colleagues']}), 2)
        trip = dict(id='t1', side='work', place='Seattle', status='planned', start='2027-01-12', end='2027-01-14')
        got = trip_people.people_to_see(authorize=YES, read_contacts=lambda: [], read_prospects=lambda: [],
                                        read_colleagues=lambda: team, read_outreach=lambda: [], trip=trip, today=TODAY)
        self.assertEqual(len(got['colleagues']), 2)

    def test_accented_names_keep_their_letters(self):
        import colleagues
        self.assertEqual(colleagues._key('Zo\u00eb Labs'), 'zo\u00eb-labs')
        self.assertNotEqual(colleagues._key('Zo\u00eb Labs'), colleagues._key('Zo Labs'))

    def test_plain_names_get_the_key_they_always_had(self):
        import colleagues, investor_page, portfolio_news
        from tools import firm_list_import
        for name, key in (('Dana Whitfield', 'dana-whitfield'), ('Marlow Systems, Inc.', 'marlow-systems-inc'),
                          ('  A_B  &  C-9 ', 'a-b-c-9'), ("O'Neil & Sons", 'o-neil-sons')):
            for make in (colleagues._key, investor_page._key, portfolio_news._firm_key, firm_list_import._key):
                self.assertEqual(make(name), key)

    def test_a_name_with_no_letters_or_digits_is_refused_not_given_the_empty_key(self):
        import colleagues, investor_page, portfolio_news
        for make in (colleagues._key, investor_page._key, portfolio_news._firm_key):
            with self.assertRaises(ValueError):
                make('?!')


class ProspectsFixed(TestCase):
    def funding(self, **over):
        f = dict(id='f1', company_id='c1', name='Harbor Robotics', stage='Series A', state='CA',
                 announced='2026-12-22', round='$18M Series A', source='newsletter')
        f.update(over)
        return f

    def test_a_west_coast_state_written_in_full_is_still_west_coast(self):
        from prospects_auto import fit
        for state in ('California', 'california', ' Oregon ', 'WASHINGTON', 'Calif.', 'Wash.', 'Ore.'):
            self.assertEqual(fit(self.funding(state=state)), (True, 'fits'), state)

    def test_other_places_are_still_outside_and_the_capital_is_not_the_state(self):
        from prospects_auto import fit
        for state in ('NY', 'New York', 'Washington, DC', 'Washington DC', 'DC', 'Texas', 'Cali Colombia'):
            self.assertEqual(fit(self.funding(state=state)), (False, 'outside_west_coast'), state)

    def test_a_stage_with_the_word_round_after_it_is_the_same_stage(self):
        from prospects_auto import stage_key
        for text, key in (('Seed round', 'seed'), ('Series A Round', 'series_a'), ('pre-seed round', 'pre_seed'),
                          ('Series E round', 'series_e')):
            self.assertEqual(stage_key(text), key)
        for text in ('round', 'Round two', 'Bridge round', 'Series A extension', None, ''):
            self.assertIsNone(stage_key(text), text)

    def test_removing_needs_a_time_written_the_one_way(self):
        from prospects_auto import remove
        have = [dict(company_id='c1', added_by='punch', added_on=TODAY)]
        for bad in ('now', TODAY, '2026-12-24 13:00'):
            with self.assertRaises(ValueError):
                remove(have, 'c1', at=bad)
        self.assertEqual(remove(have, 'c1', at=NOW)['removed_at'], NOW)


class ProspectsHolds(TestCase):
    def test_nothing_at_all(self):
        from prospects_auto import propose_adds, prospects_view
        empty = dict(authorize=YES, read_fundings=lambda: [], read_prospects=lambda: [], today=TODAY)
        self.assertEqual(propose_adds(read_removed=lambda: [], read_clients=lambda: [], **empty),
                         dict(add=[], skipped=[]))
        self.assertEqual(prospects_view(**empty)['rows'], [])

    def test_missing_stage_or_place_is_never_guessed(self):
        from prospects_auto import fit
        base = dict(id='f1', company_id='c1', name='X', announced=TODAY)
        self.assertEqual(fit(dict(base, state='CA')), (False, 'stage_unknown'))
        self.assertEqual(fit(dict(base, stage='Seed')), (False, 'place_unknown'))

    def test_one_company_with_two_rounds_is_added_once_from_the_newer(self):
        from prospects_auto import propose_adds
        rounds = [dict(id='f1', company_id='c1', name='Harbor', stage='Seed', state='CA', announced='2026-01-10'),
                  dict(id='f2', company_id='c1', name='Harbor', stage='Series A', state='CA', announced='2026-12-20')]
        got = propose_adds(authorize=YES, read_fundings=lambda: rounds, read_prospects=lambda: [],
                           read_removed=lambda: [], read_clients=lambda: [], today=TODAY)
        self.assertEqual([a['funding_id'] for a in got['add']], ['f2'])


class InvestorPageFixed(TestCase):
    def page(self, contacts):
        from investor_page import investor_page
        return investor_page(authorize=YES, read_investor=lambda i: dict(id='v1', name='Tidewater Ventures'),
                             read_contacts=lambda: contacts, read_colleagues=lambda: [], read_portfolio=lambda: [],
                             read_fundings=lambda: [], investor_id='v1', today=TODAY)

    def test_two_people_with_one_name_and_no_ids_do_not_stop_the_page(self):
        people = [dict(name='Sam Reyes', investor_id='v1', last_contact='2026-11-02', source='email'),
                  dict(name='Sam Reyes', investor_id='v1', last_contact='2026-09-12', source='event')]
        got = self.page(people)
        self.assertEqual([(p['id'], p['last_contact']) for p in got['know']],
                         [('sam-reyes', '2026-11-02'), ('sam-reyes-2', '2026-09-12')])

    def test_the_same_id_twice_is_still_refused(self):
        people = [dict(id='p1', name='Sam Reyes', investor_id='v1', last_contact='2026-11-02', source='email')] * 2
        with self.assertRaises(ValueError):
            self.page(people)


class InvestorPageHolds(TestCase):
    def test_an_investor_with_nothing_on_record(self):
        got = InvestorPageFixed().page([])
        self.assertEqual((got['know'], got['portfolio'], got['recent_deals'], got['not_contacted']), ([], [], [], 0))
        self.assertTrue(got['way_in']['needs_taylor'])

    def test_dates_in_the_wrong_order_are_refused_or_left_out(self):
        from investor_page import investor_page
        with self.assertRaises(ValueError):
            InvestorPageFixed().page([dict(name='Sam', investor_id='v1', last_contact='2026-12-25', source='x')])
        future = [dict(id='f1', name='Harbor', announced='2027-01-01', investors=[dict(id='v1', role='lead')])]
        got = investor_page(authorize=YES, read_investor=lambda i: dict(id='v1', name='T'), read_contacts=lambda: [],
                            read_colleagues=lambda: [], read_portfolio=lambda: [], read_fundings=lambda: future,
                            investor_id='v1', today=TODAY)
        self.assertEqual((got['recent_deals'], got['older_deals']), ([], 0))


class FirmListFixed(TestCase):
    TEXT = ('Company,Investor,Manager\nMarlow Systems,Tidewater Ventures,Dana Example\n'
            'Marlow Systems,Longshore Capital,Raj Example\nKestrel Optics,Longshore Capital,Raj Example\n')

    def rows(self):
        from tools.firm_list_import import import_firm_list
        return import_firm_list(authorize=YES, work_allows=True, text=self.TEXT, source='Exported by Taylor',
                                as_of='2026-12-20', today=TODAY)

    def test_a_company_with_two_managers_on_file_is_not_handed_on_as_if_it_were_taylors(self):
        import colleagues
        got = self.rows()
        self.assertEqual(got['conflicts'], [dict(name='Marlow Systems', managers=['Dana Example', 'Raj Example'])])
        self.assertEqual({r['name'] for r in got['rows']}, {'Kestrel Optics'})
        listed = colleagues.colleague_list(authorize=YES, read_colleagues=lambda: [],
                                           read_portfolio=lambda: got['rows'])
        self.assertEqual(listed['yours'], 0)           # before: Marlow Systems counted as his own
        with self.assertRaises(LookupError):
            colleagues.relationship_manager(authorize=YES, read_colleagues=lambda: [],
                                            read_portfolio=lambda: got['rows'], company='Marlow Systems')

    def test_the_counts_cover_only_what_is_handed_on(self):
        got = self.rows()
        self.assertEqual((got['companies'], got['investors'], got['managers']), (1, 1, ['Raj Example']))


class FirmListHolds(TestCase):
    def run_text(self, text):
        from tools.firm_list_import import import_firm_list
        return import_firm_list(authorize=YES, work_allows=True, text=text, source='Exported by Taylor',
                                as_of='2026-12-20', today=TODAY)

    def test_headings_only_is_an_empty_list(self):
        got = self.run_text('Company,Investor,Manager\n')
        self.assertEqual((got['rows'], got['companies']), ([], 0))

    def test_one_manager_written_two_ways_is_one_manager(self):
        got = self.run_text('Company,Investor,Manager\nOrbit Labs,Tidewater Ventures,Dana Example\n'
                            'ORBIT  LABS,Longshore Capital,dana example\n')
        self.assertEqual((got['companies'], got['conflicts'], got['managers']), (1, [], ['Dana Example']))

    def test_very_long_names_and_cells_that_are_not_names_are_skipped_by_line(self):
        got = self.run_text('Company,Investor,Manager\n%s,Tidewater Ventures,Dana Example\n'
                            '=SUM(A1),Tidewater Ventures,Dana Example\n' % ('A' * 121))
        self.assertEqual(got['skipped'], [dict(line=2, reason='too_long'), dict(line=3, reason='not_a_name')])


class TripPeopleHolds(TestCase):
    TRIP = dict(id='t1', side='work', place='Seattle', status='planned', start='2027-01-12', end='2027-01-14')

    def see(self, trip=None, **readers):
        from trip_people import people_to_see
        args = dict(read_contacts=lambda: [], read_prospects=lambda: [], read_colleagues=lambda: [],
                    read_outreach=lambda: [])
        args.update(readers)
        return people_to_see(authorize=YES, trip=trip or self.TRIP, today=TODAY, **args)

    def test_nobody_on_record(self):
        got = self.see()
        self.assertEqual((got['people'], got['colleagues'], got['nobody']), ([], [], 'No one on record there yet.'))

    def test_dates_in_the_wrong_order_are_refused(self):
        for bad in (dict(start='2027-01-14', end='2027-01-12'), dict(start=None, end='2027-01-14'),
                    dict(start='01/12/2027')):
            with self.assertRaises(ValueError):
                self.see(dict(self.TRIP, **bad))

    def test_a_city_written_with_other_capitals_and_spaces_is_the_same_city(self):
        people = [dict(id='p1', name='Tess', city='  SEATTLE ', company_id=None, last_contact='2026-06-01',
                       source='email')]
        self.assertEqual(len(self.see(read_contacts=lambda: people)['people']), 1)

    def test_people_with_missing_cities_and_dates_are_counted_not_guessed(self):
        people = [dict(id='p1', name='A', city=None, last_contact='2026-06-01'),
                  dict(id='p2', name='B', city='Seattle', last_contact=None)]
        got = self.see(read_contacts=lambda: people)
        self.assertEqual((got['people'], got['left_out']['no_city'], got['left_out']['no_date']), ([], 1, 1))


class NoModuleFailsUncleanly(TestCase):
    """Hand-picked cases the sweep cannot reach, because the sample records do not hold them:
    records with a needed date or name missing. Each either answers or is refused cleanly."""

    def test_missing_dates_and_names(self):
        import client_cadence, client_items, colleagues, intro_paths, investor_page, meeting_prep
        import outreach_followup, pipeline_move, portfolio_news, prospects_auto, trip_people, work_rhythm
        inv = dict(investors=[dict(id='v1', name='T', role='lead')])
        trip = TripPeopleHolds.TRIP
        calls = [
            lambda: intro_paths.rank_paths(authorize=YES, company=inv, colleagues=[], portfolio=[],
                                           contacts=[dict(name=None, investor_id='v1', last_contact=None, source=None)]),
            lambda: intro_paths.rank_paths(authorize=YES, company=inv, contacts=[], portfolio=[],
                                           colleagues=[dict(name='Dana', knows=[dict(investor_id='v1', source='n',
                                                                                     as_of=None)])]),
            lambda: colleagues.colleague_list(authorize=YES, read_colleagues=lambda: [dict(name=None)],
                                              read_portfolio=lambda: []),
            lambda: colleagues.colleague_list(authorize=YES, read_colleagues=lambda: [
                dict(name='Dana', notes=[dict(id='n1', on=None, text='x')])], read_portfolio=lambda: []),
            lambda: colleagues.colleague_list(authorize=YES, read_colleagues=lambda: [],
                                              read_portfolio=lambda: [dict(name=None, manager='Dana')]),
            lambda: portfolio_news.portfolio_news(authorize=YES, read_alerts=lambda: [],
                                                  read_portfolio=lambda: [dict(name=None, manager=None)]),
            lambda: investor_page.investor_page(
                authorize=YES, read_investor=lambda i: dict(id='v1', name='T'),
                read_contacts=lambda: [dict(name=None, investor_id='v1')], read_colleagues=lambda: [],
                read_portfolio=lambda: [], read_fundings=lambda: [], investor_id='v1', today=TODAY),
            lambda: investor_page.investor_page(
                authorize=YES, read_investor=lambda i: dict(id='v1', name='T'), read_contacts=lambda: [],
                read_colleagues=lambda: [], read_portfolio=lambda: [],
                read_fundings=lambda: [dict(id='f1', announced=None, investors=[dict(id='v1')])],
                investor_id='v1', today=TODAY),
            lambda: client_cadence.cadence(authorize=YES, read_items=lambda: [], today=TODAY,
                                           read_clients=lambda: [dict(company_id=None, name=None)]),
            lambda: pipeline_move.propose_move(authorize=YES, read_items=lambda: [], today=TODAY,
                                               company=dict(company_id=None, name=None)),
            lambda: prospects_auto.propose_adds(
                authorize=YES, read_prospects=lambda: [], read_removed=lambda: [], read_clients=lambda: [],
                read_fundings=lambda: [dict(id='f1', company_id='c1', name=None, announced=None)], today=TODAY),
            lambda: trip_people.people_to_see(
                authorize=YES, read_contacts=lambda: [dict(id='p1', name=None)], read_prospects=lambda: [],
                read_colleagues=lambda: [], read_outreach=lambda: [], trip=trip, today=TODAY),
            lambda: trip_people.people_to_see(
                authorize=YES, read_contacts=lambda: [], read_prospects=lambda: [], read_colleagues=lambda: [],
                read_outreach=lambda: [dict(id='o1', side='work', person='p1', state='sent', sent_on=None)],
                trip=trip, today=TODAY),
            lambda: meeting_prep.prepare(authorize=YES, meeting_id='m1', today=TODAY, read_meeting=lambda i: dict(
                id='m1', side='work', bring_up=[dict(id='b1', text=None)], last=[dict(on=TODAY, text=None)])),
            lambda: outreach_followup.mark_sent(authorize=YES, id='o1', today=TODAY, read_outreach=lambda: [
                dict(id='o1', side='work', person='ana', channel='email', state='sent', sent_on=None)]),
            lambda: work_rhythm.work_rhythm(authorize=YES, day=TODAY, read_activity=lambda d: dict(
                moves=[dict(id='d1', whose=None)], briefing=dict())),
            lambda: client_items.open_actions(authorize=YES, view='act', read_items=lambda: [
                dict(id='i1', company_id='c1', kind='deal', title=None, move='you')], read_actions=lambda: [
                dict(id='a1', item_id='i1', company_id='c1', title=None, due=None)]),
        ]
        for n, call in enumerate(calls):
            with self.subTest(call=n):
                try:
                    call()
                except Exception as error:
                    self.assertTrue(refused(error), '%s %s' % (type(error).__name__, error))
