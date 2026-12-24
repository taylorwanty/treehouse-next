from unittest import TestCase
import status_pages
from status_pages import connections, routines, usage, UNKNOWN, GRACE_MINUTES, HIGH

YES = lambda: True
NOW = '2026-12-24T13:30'  # a Thursday


def conn(id, name, how='live', state='working', last_worked=None, **more):
    return dict(id=id, name=name, how=how, state=state, last_worked=last_worked, **more)


# The prototype's sample connections.
CONNS = [
    conn('news', 'Newsletters', last_worked='2026-12-24T08:10'),
    conn('pcal', 'Personal calendar', last_worked='2026-12-24T09:00'),
    conn('li', 'LinkedIn', 'web_signin', 'not_working', '2026-11-13T17:45'),
    conn('wcal', 'Work calendar', 'copy', 'working', '2026-12-18T16:00'),
    conn('whoop', 'Whoop', 'file', 'working', '2026-12-24T07:00'),
    conn('f45', 'F45', 'web_signin', 'not_set_up'),
    conn('bank', 'Bank and brokerage', 'live', 'later'),
]


def routine(id, name, schedule, last_due=None, last_run=None, delivered=True, **more):
    return dict(id=id, name=name, schedule=schedule, last_due=last_due, last_run=last_run, delivered=delivered,
                **more)


# The prototype's six routines.
ROUTINES = [
    routine('brief', 'Morning Briefing', 'Weekdays 6:10 AM', '2026-12-24T06:10', '2026-12-24T06:10'),
    routine('econ', 'The Economist, World in Brief', 'Daily 6:30 AM', '2026-12-24T06:30', '2026-12-24T06:31'),
    routine('fund', 'Fundstrat summary', 'Weekdays 7:00 AM', '2026-12-24T07:00', '2026-12-24T07:02'),
    routine('head', 'Headline check', '7 AM and 1 PM', '2026-12-24T13:00', '2026-12-24T13:00', nothing_new=True),
    routine('alerts', 'Portfolio news alerts', 'Every morning', '2026-12-24T06:00', '2026-12-24T06:05'),
    routine('backup', 'Vault backup', 'Nightly', '2026-12-23T23:00', '2026-12-22T23:00'),
]


def use(id, name, percent, period='week', resets='Monday', reported_by='agent', as_of='2026-12-24T13:00'):
    return dict(id=id, name=name, percent=percent, period=period, resets=resets, reported_by=reported_by,
                as_of=as_of if percent is not None else None)


# The prototype's made-up usage.
USAGE = [use('punch', 'Punch', 62), use('caesar', 'Caesar', 31), use('mo', 'Mo', 18, 'day', None),
         use('claude', 'Your Claude chats', None, reported_by='you')]


def c(rows=CONNS, now=NOW): return connections(authorize=YES, read_connections=lambda: list(rows), now=now)
def r(rows=ROUTINES, now=NOW): return routines(authorize=YES, read_routines=lambda: list(rows), now=now)
def u(rows=USAGE, now=NOW): return usage(authorize=YES, read_usage=lambda: list(rows), now=now)
def lines(result): return [x['line'] for x in result['rows']]


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError): connections(authorize=no, read_connections=reader, now=NOW)
            with self.assertRaises(PermissionError): routines(authorize=no, read_routines=reader, now=NOW)
            with self.assertRaises(PermissionError): usage(authorize=no, read_usage=reader, now=NOW)
        self.assertEqual(calls, [])

    def test_bad_times(self):
        for now in ('2026-12-24', '2026-12-24 13:30', '2026-12-24T13:30:00', 'now'):
            for page in (c, r, u):
                with self.assertRaises(ValueError): page(now=now)
        with self.assertRaises(ValueError): c([conn('a', 'A', last_worked='2026-12-24T13:31')])
        with self.assertRaises(ValueError): r([routine('a', 'A', 'Daily', '2026-12-25T06:00')])
        with self.assertRaises(ValueError): r([routine('a', 'A', 'Daily', '2026-12-24T06:00', '2026-12-24T14:00')])
        with self.assertRaises(ValueError): u([use('a', 'A', 5, as_of='2026-12-25T06:00')])

    def test_duplicates_refused(self):
        with self.assertRaises(ValueError): c(CONNS[:1] * 2)
        with self.assertRaises(ValueError): r(ROUTINES[:1] * 2)
        with self.assertRaises(ValueError): u(USAGE[:1] * 2)

    def test_nothing_else_from_a_reader_is_handed_back(self):
        secret = dict(account='taylor@example.com', token='not-a-real-token', output='Made-up briefing text')
        results = (c([dict(CONNS[2], **secret)]), r([dict(ROUTINES[0], **secret)]), u([dict(USAGE[0], **secret)]))
        for result in results:
            for word in ('taylor@example.com', 'not-a-real-token', 'Made-up briefing'):
                self.assertNotIn(word, repr(result))

    def test_view_only_no_file_or_network_access(self):
        with open(status_pages.__file__) as f:
            source = f.read()
        imports = [l for l in source.split('\n') if l.startswith(('import ', 'from '))]
        self.assertEqual(imports, ['from datetime import datetime, timedelta'])
        self.assertNotIn('open(', source)
        self.assertIs(r()['view_only'], True)


class Connections(TestCase):
    def test_the_prototypes_list(self):
        self.assertEqual(lines(c()), ['Working, 8:10 AM today', 'Working, 9:00 AM today',
                                      'Signed out. Last worked Nov 13', 'Copy. Last one Friday',
                                      'File you download. Last one 7:00 AM today', 'Not set up yet',
                                      'Later, read-only'])
        self.assertEqual([x['id'] for x in c()['rows']], ['news', 'pcal', 'li', 'wcal', 'whoop', 'f45', 'bank'])

    def test_only_the_broken_sign_in_offers_reconnect(self):
        result = c()
        self.assertEqual([x['id'] for x in result['rows'] if x['reconnect']], ['li'])
        self.assertEqual([x['id'] for x in result['rows'] if x['attention']], ['li'])
        self.assertEqual((result['needs_reconnecting'], result['summary']), (1, '1 needs reconnecting'))
        self.assertEqual(result['rows'][2], dict(id='li', name='LinkedIn', how='web_signin', state='not_working',
                                                 line='Signed out. Last worked Nov 13',
                                                 last_worked='2026-11-13T17:45', attention=True, reconnect=True))

    def test_summary(self):
        self.assertEqual(c(CONNS[:2])['summary'], 'All working')
        self.assertEqual(c([])['summary'], 'All working')
        two = [conn('a', 'A', state='not_working'), conn('b', 'B', 'web_signin', 'not_working')]
        self.assertEqual(c(two)['summary'], '2 need reconnecting')
        self.assertEqual(c([conn('w', 'Work calendar', 'copy', 'not_working')])['summary'], '1 not working')

    def test_a_live_connection_that_stopped(self):
        row = c([conn('news', 'Newsletters', state='not_working', last_worked='2026-12-23T08:10')])['rows'][0]
        self.assertEqual((row['line'], row['reconnect']), ('Not working. Last worked 8:10 AM yesterday', True))
        never = c([conn('news', 'Newsletters', state='not_working')])['rows'][0]
        self.assertEqual(never['line'], 'Not working. Has not worked yet')

    def test_a_file_or_copy_is_never_reconnected(self):
        for how in ('copy', 'file'):
            row = c([conn('x', 'X', how, 'not_working', '2026-12-01T10:00')])['rows'][0]
            self.assertEqual((row['attention'], row['reconnect']), (True, False))
        self.assertEqual(lines(c([conn('x', 'X', 'copy'), conn('y', 'Y', 'file')])),
                         ['Copy. None yet', 'File you download. None yet'])

    def test_state_not_known_is_neither_working_nor_broken(self):
        result = c([conn('pcal', 'Personal calendar', state=None, last_worked='2026-12-22T09:00'),
                    conn('news', 'Newsletters', state=None)])
        self.assertEqual(lines(result), [UNKNOWN + '. Last worked Tuesday', UNKNOWN])
        self.assertEqual([(x['attention'], x['reconnect']) for x in result['rows']], [(False, False)] * 2)
        self.assertEqual((result['not_known'], result['summary']), (2, '2 not known right now'))

    def test_how_long_ago_is_worded_plainly(self):
        def last(t, now=NOW):
            return c([conn('a', 'A', last_worked=t)], now)['rows'][0]['line']
        self.assertEqual(last('2026-12-24T00:05'), 'Working, 12:05 AM today')
        self.assertEqual(last('2026-12-24T12:00'), 'Working, 12:00 PM today')
        self.assertEqual(last('2026-12-23T23:59'), 'Working, 11:59 PM yesterday')
        self.assertEqual(last('2026-12-22T10:00'), 'Working, Tuesday')
        self.assertEqual(last('2026-12-18T10:00'), 'Working, Friday')
        self.assertEqual(last('2026-12-17T10:00'), 'Working, Dec 17')  # a week ago is a date, not "Thursday"
        self.assertEqual(last('2026-12-31T10:00', '2027-01-02T09:00'), 'Working, Thursday')
        self.assertEqual(last('2026-11-13T10:00', '2027-01-02T09:00'), 'Working, Nov 13, 2026')

    def test_bad_records(self):
        with self.assertRaises(ValueError): c([conn('a', 'A', 'bluetooth')])
        with self.assertRaises(ValueError): c([conn('a', 'A', state='flaky')])
        with self.assertRaises(ValueError): c([conn('a', 'A', state='not_set_up', last_worked='2026-12-01T10:00')])
        with self.assertRaises(ValueError): c([conn('a', 'A', state='later', last_worked='2026-12-01T10:00')])


class Routines(TestCase):
    def test_the_prototypes_list(self):
        result = r()
        self.assertEqual(lines(result), ['Ran 6:10 AM today', 'Ran 6:31 AM today', 'Ran 7:02 AM today',
                                         'Ran 1:00 PM today, nothing new', 'Ran 6:05 AM today',
                                         'Missed. Expected 11:00 PM yesterday'])
        self.assertEqual([x['status'] for x in result['rows']],
                         ['ran', 'ran', 'ran', 'ran_nothing_new', 'ran', 'missed'])
        self.assertEqual([x['id'] for x in result['rows'] if x['attention']], ['backup'])
        self.assertEqual((result['scheduled'], result['missed'], result['summary']), (6, 1, '6 scheduled \u00b7 1 missed'))
        self.assertEqual(result['rows'][0], dict(id='brief', name='Morning Briefing', schedule='Weekdays 6:10 AM',
                                                 status='ran', line='Ran 6:10 AM today', attention=False))

    def test_quiet_and_broken_look_different(self):
        quiet = routine('h', 'Headline check', '7 AM and 1 PM', '2026-12-24T13:00', '2026-12-24T13:00',
                        delivered=False, nothing_new=True)
        lost = routine('b', 'Morning Briefing', 'Weekdays 6:10 AM', '2026-12-24T06:10', '2026-12-24T06:10',
                       delivered=False)
        result = r([quiet, lost])
        self.assertEqual([(x['status'], x['attention']) for x in result['rows']],
                         [('ran_nothing_new', False), ('ran_not_delivered', True)])
        self.assertEqual(result['rows'][1]['line'], 'Ran 6:10 AM today, not delivered')
        self.assertEqual((result['not_delivered'], result['summary']), (1, '2 scheduled \u00b7 1 not delivered'))

    def test_delivery_not_known_is_said(self):
        row = r([routine('b', 'Morning Briefing', 'Weekdays 6:10 AM', '2026-12-24T06:10', '2026-12-24T06:10',
                         delivered=None)])['rows'][0]
        self.assertEqual((row['status'], row['line'], row['attention']),
                         ('ran', 'Ran 6:10 AM today, delivery not known', False))
        with self.assertRaises(ValueError): r([dict(ROUTINES[0], delivered='yes')])

    def test_never_ran_is_missed(self):
        row = r([routine('b', 'Vault backup', 'Nightly', '2026-12-23T23:00')])['rows'][0]
        self.assertEqual((row['status'], row['line']), ('missed', 'Missed. Expected 11:00 PM yesterday'))

    def test_a_few_minutes_late_is_not_yet_missed(self):
        due = routine('h', 'Headline check', '7 AM and 1 PM', '2026-12-24T13:00', '2026-12-24T07:00')
        self.assertEqual(GRACE_MINUTES, 30)
        inside = r([due], now='2026-12-24T13:30')
        self.assertEqual((inside['rows'][0]['status'], inside['rows'][0]['line'], inside['rows'][0]['attention']),
                         ('due', 'Expected 1:00 PM today', False))
        self.assertEqual(inside['summary'], '1 scheduled')
        after = r([due], now='2026-12-24T13:31')
        self.assertEqual((after['rows'][0]['status'], after['missed']), ('missed', 1))

    def test_not_due_yet_and_history_not_readable(self):
        result = r([routine('new', 'Weekly review', 'Sundays 6:00 PM'),
                    dict(ROUTINES[5], known=False)])
        self.assertEqual([(x['status'], x['line'], x['attention']) for x in result['rows']],
                         [('not_due_yet', 'Not due yet', False), ('unknown', UNKNOWN, False)])
        self.assertEqual((result['missed'], result['summary']), (0, '2 scheduled'))

    def test_missed_and_not_delivered_together(self):
        rows = ROUTINES + [dict(ROUTINES[0], id='b2', delivered=False)]
        self.assertEqual(r(rows)['summary'], '7 scheduled \u00b7 1 missed \u00b7 1 not delivered')
        self.assertEqual(r([])['summary'], '0 scheduled')

    def test_rows_have_nothing_to_tap(self):
        for row in r()['rows']:
            self.assertEqual(sorted(row), ['attention', 'id', 'line', 'name', 'schedule', 'status'])


class Usage(TestCase):
    def test_the_prototypes_list(self):
        result = u()
        self.assertEqual(lines(result), ['62% of this week \u00b7 resets Monday', '31% of this week \u00b7 resets Monday',
                                         '18% of today\u2019s limit', 'Reported by you, not read automatically'])
        self.assertEqual([x['bar'] for x in result['rows']], [62, 31, 18, None])
        self.assertEqual(result['summary'], 'Punch has used 62% of this week')
        self.assertEqual(result['rows'][3], dict(id='claude', name='Your Claude chats', percent=None, bar=None,
                                                 line='Reported by you, not read automatically', reported_by='you',
                                                 as_of=None, attention=False))

    def test_a_number_he_reported_says_so_with_its_date(self):
        mine = use('claude', 'Your Claude chats', 90, reported_by='you', as_of='2026-12-22T20:00')
        result = u(USAGE[:3] + [mine])
        self.assertEqual(result['rows'][3]['line'], '90% of this week \u00b7 reported by you Tuesday')
        self.assertEqual(result['rows'][3]['bar'], 90)
        self.assertEqual(result['summary'], 'Punch has used 62% of this week')  # the headline is a read number
        self.assertEqual(u([dict(mine, as_of='2026-12-24T09:00')])['rows'][0]['line'],
                         '90% of this week \u00b7 reported by you today')

    def test_an_agent_number_that_could_not_be_read(self):
        result = u([use('punch', 'Punch', None)])
        self.assertEqual((result['rows'][0]['line'], result['rows'][0]['bar'], result['summary']), (UNKNOWN, None, None))
        self.assertEqual(u([])['summary'], None)

    def test_a_number_needs_the_time_it_was_read(self):
        with self.assertRaises(ValueError): u([dict(USAGE[0], as_of=None)])

    def test_high_usage_is_pointed_out(self):
        self.assertEqual(HIGH, 80)
        result = u([use('a', 'Punch', 79.6), use('b', 'Caesar', 79.4), use('c', 'Mo', 130, 'day', None)])
        self.assertEqual([(x['percent'], x['bar'], x['attention']) for x in result['rows']],
                         [(80, 80, True), (79, 79, False), (130, 100, True)])
        self.assertEqual(result['summary'], 'Mo has used 130% of today\u2019s limit')

    def test_bad_records(self):
        for pct in (-1, '62', True):
            with self.assertRaises(ValueError): u([use('a', 'A', pct)])
        with self.assertRaises(ValueError): u([use('a', 'A', 5, period='month')])
        with self.assertRaises(ValueError): u([use('a', 'A', 5, reported_by='mo')])
        with self.assertRaises(ValueError): u([use('a', 'A', 5, reported_by=None)])
