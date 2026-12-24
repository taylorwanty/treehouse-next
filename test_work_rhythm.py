import inspect
from unittest import TestCase
from work_rhythm import work_rhythm, ROWS, NOTE, UNKNOWN

YES = lambda: True
DAY = '2026-01-05'


def activity(**more):
    a = dict(briefing=dict(published=True, read=True),
             reach_outs=[dict(id='o1', sent_on=DAY, sent=True)],
             meetings=[dict(id='m1', on=DAY, held=True, recapped=True), dict(id='m2', on=DAY, held=True, recapped=False)],
             moves=[dict(id='d1', whose='you', cleared=False), dict(id='d2', whose='them', cleared=False),
                    dict(id='d3', whose='you', cleared=True)])
    a.update(more)
    return a


def rhythm(a=None, **more):
    a = activity(**more) if a is None else a
    return work_rhythm(authorize=YES, read_activity=lambda d: a, day=DAY)


def row(result, key):
    return next((r for r in result['rows'] if r['key'] == key), None)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                work_rhythm(authorize=lambda: answer, read_activity=lambda d: calls.append(d), day=DAY)
        self.assertEqual(calls, [])

    def test_reader_asked_for_that_day(self):
        calls = []
        work_rhythm(authorize=YES, read_activity=lambda d: calls.append(d) or {}, day=DAY)
        self.assertEqual(calls, [DAY])

    def test_bad_input(self):
        with self.assertRaises(ValueError): work_rhythm(authorize=YES, read_activity=lambda d: {}, day='Jan 5')
        with self.assertRaises(ValueError): rhythm(a=[])
        with self.assertRaises(ValueError): rhythm(a=None, reach_outs=[dict(id='o1', sent_on='today', sent=True)])


class WorkOnly(TestCase):
    def test_personal_records_refused(self):
        with self.assertRaises(ValueError): rhythm(side='personal')
        with self.assertRaises(ValueError): rhythm(reach_outs=[dict(id='o1', sent_on=DAY, sent=True, side='personal')])
        with self.assertRaises(ValueError): rhythm(meetings=[dict(id='m1', on=DAY, held=True, side='personal')])
        with self.assertRaises(ValueError): rhythm(moves=[dict(id='d1', whose='you', side='both')])
        with self.assertRaises(ValueError): rhythm(briefing=dict(published=True, read=True, side='personal'))


class NoTicking(TestCase):
    def test_no_way_to_tick_a_row(self):
        self.assertEqual(sorted(inspect.signature(work_rhythm).parameters), ['authorize', 'day', 'read_activity'])
        r = rhythm()
        self.assertTrue(all(x['can_tick'] is False for x in r['rows']))
        self.assertEqual(r['note'], NOTE)

    def test_hand_ticked_records_refused(self):
        with self.assertRaises(ValueError): rhythm(briefing=dict(published=True, read=True, manual=True))
        with self.assertRaises(ValueError): rhythm(reach_outs=[dict(id='o1', sent_on=DAY, sent=True, manual=True)])
        with self.assertRaises(ValueError): rhythm(meetings=[dict(id='m1', on=DAY, held=True, recapped=True, manual=True)])
        with self.assertRaises(ValueError): rhythm(moves=[dict(id='d1', whose='you', cleared=True, manual=True)])


class Rows(TestCase):
    def test_all_four_in_order(self):
        r = rhythm()
        self.assertEqual([x['key'] for x in r['rows']], list(ROWS))
        self.assertEqual([(x['done'], x['detail']) for x in r['rows']],
                         [(True, 'Read'), (True, '1 sent today'), (False, '1 of 2 recapped'), (False, '1 left')])
        self.assertEqual((r['day'], r['done'], r['of']), (DAY, 2, 4))
        self.assertEqual([x['opens'] for x in r['rows']], ['briefing', 'outreach', 'calendar', 'deals'])

    def test_briefing(self):
        self.assertEqual(row(rhythm(briefing=dict(published=True, read=False)), 'briefing')['detail'], 'Not yet')
        self.assertFalse(row(rhythm(briefing=dict(published=True, read='yes')), 'briefing')['done'])
        none_today = rhythm(briefing=dict(published=False, read=False))
        self.assertIsNone(row(none_today, 'briefing'))
        self.assertEqual(none_today['of'], 3)

    def test_reach_outs_count_only_sent_today(self):
        r = rhythm(reach_outs=[dict(id='o1', sent_on=DAY, sent=True), dict(id='o2', sent_on=DAY, sent=False),
                               dict(id='o3', sent_on='2026-01-04', sent=True), dict(id='o4', sent_on=DAY, sent=True)])
        self.assertEqual((row(r, 'reach_out')['done'], row(r, 'reach_out')['detail']), (True, '2 sent today'))
        none = rhythm(reach_outs=[dict(id='o2', sent_on=DAY, sent=False)])
        self.assertEqual((row(none, 'reach_out')['done'], row(none, 'reach_out')['detail']), (False, '0 sent today'))
        with self.assertRaises(ValueError): rhythm(reach_outs=[dict(id='o1', sent_on=DAY, sent=True)] * 2)

    def test_recaps_need_every_held_meeting(self):
        both = rhythm(meetings=[dict(id='m1', on=DAY, held=True, recapped=True), dict(id='m2', on=DAY, held=True, recapped=True)])
        self.assertEqual((row(both, 'recaps')['done'], row(both, 'recaps')['detail']), (True, '2 of 2 recapped'))
        mixed = rhythm(meetings=[dict(id='m1', on=DAY, held=True, recapped=True), dict(id='m2', on=DAY, held=False),
                                 dict(id='m3', on='2026-01-04', held=True, recapped=False)])
        self.assertEqual(row(mixed, 'recaps')['detail'], '1 of 1 recapped')

    def test_no_meetings_held_leaves_the_row_out(self):
        r = rhythm(meetings=[dict(id='m1', on=DAY, held=False)])
        self.assertIsNone(row(r, 'recaps'))
        self.assertEqual(r['of'], 3)
        self.assertIsNone(row(rhythm(meetings=[]), 'recaps'))

    def test_moves(self):
        clear = rhythm(moves=[dict(id='d1', whose='them', cleared=False), dict(id='d2', whose='you', cleared=True)])
        self.assertEqual((row(clear, 'moves')['done'], row(clear, 'moves')['detail']), (True, 'All clear'))
        self.assertEqual(row(rhythm(moves=[]), 'moves')['detail'], 'All clear')
        two = rhythm(moves=[dict(id='d1', whose='you'), dict(id='d2', whose='you', cleared='yes')])
        self.assertEqual(row(two, 'moves')['detail'], '2 left')
        with self.assertRaises(ValueError): rhythm(moves=[dict(id='d1', whose='punch')])


class NotKnown(TestCase):
    def test_unread_source_is_neither_done_nor_missed(self):
        r = rhythm(reach_outs=None, moves=None)
        for key in ('reach_out', 'moves'):
            self.assertEqual((row(r, key)['done'], row(r, key)['detail']), (None, UNKNOWN))
        self.assertEqual((r['done'], r['of']), (1, 2))

    def test_nothing_readable(self):
        r = work_rhythm(authorize=YES, read_activity=lambda d: {}, day=DAY)
        self.assertEqual([x['key'] for x in r['rows']], list(ROWS))
        self.assertTrue(all(x['done'] is None for x in r['rows']))
        self.assertEqual((r['done'], r['of']), (0, 0))

    def test_all_done(self):
        r = rhythm(meetings=[dict(id='m1', on=DAY, held=True, recapped=True)], moves=[])
        self.assertEqual((r['done'], r['of']), (4, 4))
