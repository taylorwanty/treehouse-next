from unittest import TestCase
from home_select import select_home, band, pick_headline, CEILING, ORDER

YES = lambda: True
NOW = '2026-01-05T11:30'


def card(kind, side='work', **more):
    return dict(kind=kind, side=side, **more)


ALL = [card('habits', 'personal'), card('reading', 'personal'), card('people'), card('deals'),
       card('today', 'both'), card('tasks', 'both'), card('briefing', lead_story='s1'),
       card('next', 'both'), card('nudge', 'personal'), card('recap'), card('tomorrow', 'both'),
       card('needs_booking', 'both')]
FED = dict(id='s9', side='personal', at='2026-01-05T11:02', expires='2026-01-05T20:00', confirmed=True)


def home(hour=8, scope='all', cards=ALL, **more):
    return select_home(authorize=YES, read_cards=lambda s: list(cards), hour=hour, now=NOW, scope=scope, **more)


def kinds(result):
    return [c['kind'] for c in result['cards']]


class Bands(TestCase):
    def test_hours(self):
        self.assertEqual([band(h) for h in (4, 5, 9, 10, 16, 17, 23, 0)],
                         ['evening', 'morning', 'morning', 'midday', 'midday', 'evening', 'evening', 'evening'])
        for bad in (-1, 24, 8.5, '8', True, None):
            with self.assertRaises(ValueError): band(bad)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                select_home(authorize=lambda: answer, read_cards=lambda s: calls.append(s) or [], hour=8, now=NOW)
        self.assertEqual(calls, [])

    def test_bad_input(self):
        with self.assertRaises(ValueError): home(scope='everyone')
        with self.assertRaises(ValueError): home(cards=[card('made_up')])
        with self.assertRaises(ValueError): home(cards=[card('tasks'), card('tasks')])
        with self.assertRaises(ValueError): home(cards=[card('tasks', 'shared')])
        with self.assertRaises(ValueError): home(cards=[card('headline')])


class Order(TestCase):
    def test_morning_leads_with_briefing_and_stops_at_six(self):
        r = home(8)
        self.assertEqual(kinds(r), ['briefing', 'tasks', 'today', 'people', 'reading', 'habits'])
        self.assertEqual((r['band'], r['gave_way'], r['headline']), ('morning', [], None))

    def test_midday_and_evening(self):
        self.assertEqual(kinds(home(13)), ['next', 'nudge', 'recap', 'tasks', 'people', 'habits'])
        self.assertEqual(kinds(home(19)), ['tomorrow', 'reading', 'people', 'needs_booking', 'habits'])

    def test_six_is_a_ceiling_not_a_target(self):
        r = home(8, cards=[card('tasks', 'both'), card('briefing'), card('today', 'both', empty=True)])
        self.assertEqual(kinds(r), ['briefing', 'tasks'])
        self.assertEqual(home(8, cards=[])['cards'], [])
        for hour in range(24):
            for scope in ('all', 'work', 'personal'):
                self.assertLessEqual(len(home(hour, scope, headlines=[FED], returning=[dict(id='x', side='work', into=None)])['cards']), CEILING)

    def test_deals_card_only_in_work_scope(self):
        self.assertNotIn('deals', kinds(home(8)))
        self.assertEqual(kinds(home(8, 'work')), ['briefing', 'tasks', 'today', 'deals', 'people'])


class Sides(TestCase):
    def test_nothing_crosses(self):
        work = {c['kind'] for c in ALL if c['side'] == 'work'}
        personal = {c['kind'] for c in ALL if c['side'] == 'personal'}
        rows = [dict(id='w', side='work', into=None), dict(id='p', side='personal', into=None)]
        for hour in (8, 13, 19):
            w, p = home(hour, 'work', headlines=[FED], returning=rows), home(hour, 'personal', returning=rows)
            self.assertFalse(personal & set(kinds(w)))
            self.assertFalse(work & set(kinds(p)))
            self.assertIsNone(w['headline'])  # a personal-side headline stays off work Home
            if hour != 8:
                self.assertEqual([c['rows'] for c in w['cards'] if c['kind'] == 'returning'], [['w']])
                self.assertEqual([c['rows'] for c in p['cards'] if c['kind'] == 'returning'], [['p']])

    def test_returning_item_must_have_one_side(self):
        r = home(13, returning=[dict(id='b', side='both', into=None)])
        self.assertNotIn('returning', kinds(r))

    def test_only_kinds_and_ids_come_back(self):
        r = home(13, cards=[card('tasks', 'both', title='Call the bank', amount=5)])
        self.assertEqual(r['cards'], [dict(kind='tasks', rows=[])])


class Headline(TestCase):
    def test_counts_toward_six_and_lowest_card_gives_way(self):
        r = home(13, headlines=[FED])
        self.assertEqual(kinds(r), ['headline', 'next', 'nudge', 'recap', 'tasks', 'people'])
        self.assertEqual((r['headline'], r['gave_way'], r['cards'][0]['confirmed']), ('s9', ['habits'], True))

    def test_one_at_a_time_newest_wins(self):
        older = dict(FED, id='s8', at='2026-01-05T09:00')
        self.assertEqual(pick_headline([older, FED], now=NOW, scope='all')['id'], 's9')
        self.assertEqual(kinds(home(13, headlines=[older, FED])).count('headline'), 1)

    def test_read_expired_or_not_yet_out(self):
        for h in (dict(FED, read=True), dict(FED, expires=NOW), dict(FED, expires='2026-01-05T11:00'), dict(FED, at='2026-01-05T12:00')):
            r = home(13, headlines=[h])
            self.assertIsNone(r['headline'])
            self.assertNotIn('headline', kinds(r))  # no empty space left behind

    def test_not_repeated_above_a_briefing_that_leads_with_it(self):
        same = dict(FED, id='s1', at='2026-01-05T07:00')
        r = home(8, headlines=[same])
        self.assertEqual((kinds(r)[0], r['headline']), ('briefing', None))
        self.assertNotIn('headline', kinds(r))
        r = home(8, headlines=[dict(FED, at='2026-01-05T07:00')])  # a different story
        self.assertEqual(kinds(r)[:2], ['briefing', 'headline'])
        r = home(13, headlines=[same])  # no Briefing card at midday, so the strip shows
        self.assertEqual(r['headline'], 's1')

    def test_commentary_is_not_marked_confirmed(self):
        for value in (False, None, 'yes'):
            self.assertFalse(home(13, headlines=[dict(FED, confirmed=value)])['cards'][0]['confirmed'])


class Returning(TestCase):
    def test_goes_inside_a_card_already_showing(self):
        r = home(13, returning=[dict(id='brief', side='work', into='tasks')])
        self.assertEqual(kinds(r), ['next', 'nudge', 'recap', 'tasks', 'people', 'habits'])
        self.assertEqual(r['cards'][3], dict(kind='tasks', rows=['brief']))
        self.assertEqual(r['gave_way'], [])

    def test_own_card_replaces_instead_of_adding(self):
        r = home(13, returning=[dict(id='a', side='work', into=None), dict(id='b', side='work', into='briefing')])
        self.assertEqual(kinds(r), ['returning', 'next', 'nudge', 'recap', 'tasks', 'people'])
        self.assertEqual((r['cards'][0]['rows'], r['gave_way']), (['a', 'b'], ['habits']))

    def test_free_slot_used_before_anything_gives_way(self):
        r = home(19, returning=[dict(id='a', side='work', into=None)])
        self.assertEqual((len(r['cards']), r['gave_way']), (6, []))

    def test_dismiss_snooze_and_once(self):
        rows = [dict(id='a', side='work', into=None, dismissed=True),
                dict(id='b', side='work', into=None, snoozed_until='2026-01-05T18:00'),
                dict(id='c', side='work', into=None, snoozed_until='2026-01-05T11:00'),
                dict(id='c', side='work', into='tasks')]
        r = home(13, returning=rows)
        self.assertEqual([c['rows'] for c in r['cards'] if c['rows']], [['c']])

    def test_no_earlier_today_section(self):
        self.assertNotIn('earlier_today', {k for order in ORDER.values() for k in order})
