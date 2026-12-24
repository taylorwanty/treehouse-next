from unittest import TestCase
from resurface import resurface, RULES, TYPES, REASONS, LIMIT
from home_select import select_home

YES = lambda: True
AM, MID, PM = '2026-01-05T08:00', '2026-01-05T13:00', '2026-01-05T19:00'


def item(id, type, side='work', seen_at='2026-01-05T06:10', **more):
    return dict(id=id, type=type, side=side, seen_at=seen_at, **more)


def run(items, band='midday', now=MID, side='work', **more):
    return resurface(authorize=YES, read_items=lambda s: list(items), side=side, band=band, now=now, **more)


def ids(result):
    return [r['id'] for r in result['returning']]


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                resurface(authorize=lambda: answer, read_items=lambda s: calls.append(s) or [],
                          side='work', band='midday', now=MID)
        self.assertEqual(calls, [])

    def test_reader_gets_the_side_asked_for(self):
        calls = []
        resurface(authorize=YES, read_items=lambda s: calls.append(s) or [], side='personal', band='evening', now=PM)
        self.assertEqual(calls, ['personal'])

    def test_bad_input(self):
        for bad in (dict(side='all'), dict(side='both'), dict(band='night'), dict(limit=-1),
                    dict(limit=True), dict(limit='3'), dict(now='soon')):
            with self.assertRaises(ValueError): run([], **bad)
        with self.assertRaises(ValueError): run([item('a', 'made_up')])
        with self.assertRaises(ValueError): run([item('a', 'briefing'), item('a', 'client_news')])


class Sides(TestCase):
    def test_nothing_crosses(self):
        # A personal item in Punch's list, and a work item in Caesar's.
        with self.assertRaises(ValueError): run([item('p', 'suggestion', 'personal', read=True)], 'evening', PM)
        with self.assertRaises(ValueError): run([item('w', 'briefing')], side='personal')
        with self.assertRaises(ValueError): run([item('w', 'sent_message')], side='personal')
        # A work type labelled personal is still refused on both sides.
        for side in ('work', 'personal'):
            with self.assertRaises(ValueError): run([item('x', 'briefing', 'personal')], side=side)
            with self.assertRaises(ValueError): run([item('x', 'sent_message', 'personal')], side=side)
            with self.assertRaises(ValueError): run([item('x', 'suggestion', 'work')], side=side)

    def test_every_row_carries_the_side_asked_for(self):
        r = run([item('s', 'suggestion', 'personal', read=True)], 'evening', PM, side='personal')
        self.assertEqual(r['returning'], [dict(id='s', side='personal', into=None, reason='read_not_acted',
                                               dismissed=False, snoozed_until=None)])

    def test_rows_hold_ids_and_states_only(self):
        r = run([item('b', 'briefing', title='Harbor Robotics raises', body='secret')])
        self.assertEqual(set(r['returning'][0]), {'id', 'side', 'into', 'reason', 'dismissed', 'snoozed_until'})


class ByType(TestCase):
    def test_unread_briefing_returns_at_midday_inside_tasks(self):
        b = [item('b', 'briefing')]
        self.assertEqual(run(b)['returning'][0], dict(id='b', side='work', into='tasks', reason='not_read',
                                                      dismissed=False, snoozed_until=None))
        self.assertEqual(ids(run(b, 'morning', AM)), [])
        self.assertEqual(ids(run(b, 'evening', PM)), [])
        self.assertEqual(ids(run([item('b', 'briefing', read=True)])), [])

    def test_unread_client_news_returns_in_the_evening(self):
        n = [item('n', 'client_news')]
        self.assertEqual(ids(run(n)), [])
        self.assertEqual(run(n, 'evening', PM)['returning'][0]['reason'], 'not_read')
        self.assertEqual(ids(run([item('n', 'client_news', read=True)], 'evening', PM)), [])

    def test_unread_is_not_the_same_as_important(self):
        for band, now in (('morning', AM), ('midday', MID), ('evening', PM)):
            self.assertEqual(ids(run([item('n', 'news'), item('f', 'funded_company')], band, now)), [])
            self.assertEqual(ids(run([item('r', 'reading', 'personal'), item('s', 'suggestion', 'personal')],
                                     band, now, side='personal')), [])

    def test_read_is_not_the_same_as_resolved(self):
        f = [item('f', 'funded_company', read=True)]
        self.assertEqual(ids(run(f)), [])
        r = run(f, 'evening', PM)
        self.assertEqual((ids(r), r['returning'][0]['reason'], r['returning'][0]['into']), (['f'], 'read_not_acted', None))
        self.assertEqual(ids(run([item('f', 'funded_company', read=True, acted=True)], 'evening', PM)), [])

    def test_untouched_outreach_returns_read_or_not(self):
        for read in (False, True):
            for band, now in (('midday', MID), ('evening', PM)):
                r = run([item('o', 'outreach_draft', read=read)], band, now)
                self.assertEqual((ids(r), r['returning'][0]['reason'], r['returning'][0]['into']), (['o'], 'not_sent', 'people'))
        self.assertEqual(ids(run([item('o', 'outreach_draft', acted=True)])), [])
        self.assertEqual(ids(run([item('o', 'outreach_draft')], 'morning', AM)), [])

    def test_only_true_counts_as_read_or_acted(self):
        self.assertEqual(ids(run([item('b', 'briefing', read='no')])), ['b'])
        self.assertEqual(ids(run([item('o', 'outreach_draft', acted=1)])), ['o'])

    def test_table_is_consistent(self):
        self.assertIn('sent_message', TYPES)
        for side, settles, unread, read, into in RULES.values():
            self.assertIn(side, ('work', 'personal'))
            self.assertIn(settles, ('read', 'acted'))
            self.assertNotIn('morning', unread + read)
            if settles == 'read':
                self.assertEqual(read, ())
        self.assertEqual(len(REASONS), 4)


class Once(TestCase):
    def test_stays_for_its_part_of_the_day_then_does_not_come_back(self):
        o = item('o', 'outreach_draft')
        first = run([o])
        self.assertEqual((ids(first), first['mark']), (['o'], '2026-01-05/midday'))
        o['returned'] = first['mark']
        self.assertEqual(ids(run([o], now='2026-01-05T15:45')), ['o'])  # same afternoon, redrawn
        self.assertEqual(ids(run([o], 'evening', PM)), [])

    def test_missed_at_midday_can_still_return_in_the_evening(self):
        self.assertEqual(ids(run([item('o', 'outreach_draft')], 'evening', PM)), ['o'])

    def test_yesterdays_items_lapse(self):
        old = [item('b', 'briefing', seen_at='2026-01-04T06:10'), item('o', 'outreach_draft', seen_at='2026-01-04T23:59'),
               item('f', 'funded_company', seen_at='2026-01-04T06:10', read=True)]
        self.assertEqual(ids(run(old)), [])
        self.assertEqual(ids(run(old, 'evening', PM)), [])

    def test_not_shown_yet(self):
        self.assertEqual(ids(run([item('o', 'outreach_draft', seen_at='2026-01-05T14:00')])), [])
        r = run([item('m', 'sent_message', seen_at='2026-01-06T09:00')])
        self.assertEqual((ids(r), r['waiting']), ([], 0))


class Quiet(TestCase):
    def test_dismissed_never_returns(self):
        rows = [item('b', 'briefing', dismissed=True), item('o', 'outreach_draft', dismissed=True),
                item('m', 'sent_message', seen_at='2025-12-01T09:00', dismissed=True)]
        r = run(rows)
        self.assertEqual((ids(r), r['waiting'], r['held']), ([], 0, []))

    def test_snoozed_until_the_time_passes(self):
        o = [item('o', 'outreach_draft', snoozed_until='2026-01-05T18:00')]
        self.assertEqual(ids(run(o)), [])
        self.assertEqual(ids(run(o, 'evening', '2026-01-05T17:59')), [])
        self.assertEqual(ids(run(o, 'evening', '2026-01-05T18:00')), ['o'])

    def test_snoozed_to_another_day_lapses(self):
        o = [item('o', 'outreach_draft', snoozed_until='2026-01-12T09:00')]
        self.assertEqual(ids(run(o, 'midday', '2026-01-12T13:00')), [])


class Sent(TestCase):
    def test_counted_for_a_week_then_returns(self):
        m = [item('m', 'sent_message', seen_at='2025-12-29T13:01')]
        r = run(m)
        self.assertEqual((ids(r), r['waiting']), ([], 1))
        r = run([item('m', 'sent_message', seen_at='2025-12-29T13:00')])
        self.assertEqual((ids(r), r['waiting']), (['m'], 0))
        self.assertEqual(r['returning'][0], dict(id='m', side='work', into='people', reason='no_reply',
                                                 dismissed=False, snoozed_until=None))

    def test_week_crosses_a_month_and_a_year(self):
        self.assertEqual(run([item('m', 'sent_message', seen_at='2025-12-30T08:00')], 'morning', '2026-01-06T08:00')['waiting'], 0)
        self.assertEqual(run([item('m', 'sent_message', seen_at='2026-02-22T08:01')], 'morning', '2026-03-01T08:00')['waiting'], 1)

    def test_returns_in_the_morning_too(self):
        self.assertEqual(ids(run([item('m', 'sent_message', seen_at='2025-12-20T09:00')], 'morning', AM)), ['m'])

    def test_reply_settles_it(self):
        r = run([item('m', 'sent_message', seen_at='2025-12-20T09:00', replied=True),
                 item('k', 'sent_message', seen_at='2026-01-04T09:00', replied=True)])
        self.assertEqual((ids(r), r['waiting']), ([], 0))

    def test_returns_once_then_goes_back_into_the_count(self):
        m = item('m', 'sent_message', seen_at='2025-12-20T09:00')
        m['returned'] = run([m])['mark']
        self.assertEqual(ids(run([m], now='2026-01-05T16:00')), ['m'])
        r = run([m], 'evening', PM)
        self.assertEqual((ids(r), r['waiting']), ([], 1))

    def test_snoozed_message_is_counted_not_shown(self):
        r = run([item('m', 'sent_message', seen_at='2025-12-20T09:00', snoozed_until='2026-01-08T09:00')])
        self.assertEqual((ids(r), r['waiting']), ([], 1))

    def test_one_count_for_all_waiting(self):
        rows = [item('m%d' % n, 'sent_message', seen_at='2026-01-0%dT09:00' % n) for n in (1, 2, 3)]
        r = run(rows)
        self.assertEqual((ids(r), r['waiting']), ([], 3))


class Limit(TestCase):
    ROWS = [item('m', 'sent_message', seen_at='2025-12-20T09:00'), item('o2', 'outreach_draft', seen_at='2026-01-05T07:00'),
            item('o1', 'outreach_draft'), item('b', 'briefing'), item('o3', 'outreach_draft', seen_at='2026-01-05T07:30')]

    def test_about_three_a_day_in_type_order(self):
        r = run(self.ROWS)
        self.assertEqual((LIMIT, ids(r), r['held']), (3, ['b', 'o1', 'o2'], ['o3', 'm']))

    def test_other_limits(self):
        self.assertEqual(ids(run(self.ROWS, limit=5)), ['b', 'o1', 'o2', 'o3', 'm'])
        r = run(self.ROWS, limit=0)
        self.assertEqual((ids(r), len(r['held'])), ([], 5))

    def test_item_already_back_keeps_its_place(self):
        rows = [dict(r) for r in self.ROWS]
        rows[0]['returned'] = '2026-01-05/midday'  # the sent message came back before the others arrived
        self.assertEqual(ids(run(rows)), ['m', 'b', 'o1'])

    def test_same_input_same_answer(self):
        self.assertEqual(run(self.ROWS), run(list(reversed(self.ROWS))))


class WithHome(TestCase):
    def test_result_feeds_home_select(self):
        r = run([item('b', 'briefing'), item('o', 'outreach_draft')])
        cards = [dict(kind='tasks', side='both'), dict(kind='people', side='work'), dict(kind='habits', side='personal')]
        home = select_home(authorize=YES, read_cards=lambda s: cards, hour=13, now=MID, returning=r['returning'])
        self.assertEqual([(c['kind'], c['rows']) for c in home['cards']],
                         [('tasks', ['b']), ('people', ['o']), ('habits', [])])

    def test_no_seventh_card(self):
        r = run([item('f', 'funded_company', read=True), item('n', 'client_news')], 'evening', PM)
        cards = [dict(kind=k, side='both') for k in ('tomorrow', 'reading', 'people', 'needs_booking', 'habits')]
        home = select_home(authorize=YES, read_cards=lambda s: cards, hour=19, now=PM, returning=r['returning'])
        self.assertEqual(home['cards'][0], dict(kind='returning', rows=['n', 'f']))
        self.assertLessEqual(len(home['cards']), 6)
