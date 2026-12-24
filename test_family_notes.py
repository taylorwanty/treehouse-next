import copy
from unittest import TestCase
from family_notes import (family_page, person_page, pick_gift, gift_ideas, next_birthday,
                          SOON_DAYS, ORDER_LEAD_DAYS, MAX_IDEAS)

YES = lambda: True
TODAY = '2026-12-24'
# Made-up people and gifts throughout.


def idea(id, name, noted='2026-12-20', cents=3500, **more):
    return dict(id=id, name=name, about_cents=cents, why='Likes it', noted_on=noted, **more)


def person(id, name, **more):
    return dict(dict(id=id, side='personal', name=name, relation='Family'), **more)


KID = person('k1', 'Sample Kid', relation='Your nephew', birthday='2019-01-16',
             ideas=[idea('i1', 'Model rocket kit'), idea('i2', 'Marble run', cents=4500, noted='2026-12-21')],
             given=[dict(on='2026-01-16', occasion='birthday', name='Building bricks'),
                    dict(on='2025-12-25', occasion='holiday', name='Dinosaur book')],
             notes=[dict(id='n1', on='2026-11-01', text='Loves space.'),
                    dict(id='n2', on='2026-12-01', text='  Already has the   big train set. ')])
ELDER = person('e1', 'Sample Elder', last_contact='2026-12-06', last_contact_how='called', keep_in_touch_days=14,
               notes=[dict(id='n1', on='2026-10-01', text='Prefers Sunday afternoons.')])
FRIEND = person('f1', 'Sample Friend', relation='Friend', birthday='--06-30')
PEOPLE = [ELDER, KID, FRIEND]


def page(people=PEOPLE, today=TODAY, **more):
    return family_page(authorize=YES, read_people=lambda: copy.deepcopy(people), today=today, **more)


def one(person_id, people=PEOPLE, today=TODAY):
    return person_page(authorize=YES, read_people=lambda: copy.deepcopy(people), person_id=person_id, today=today)


def pick(person_id, idea_id, people=PEOPLE, today=TODAY, **more):
    return pick_gift(authorize=YES, read_people=lambda: copy.deepcopy(people), person_id=person_id,
                     idea_id=idea_id, today=today, **more)


class Owner(TestCase):
    def test_reader_not_called_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError):
                family_page(authorize=no, read_people=reader, today=TODAY)
            with self.assertRaises(PermissionError):
                person_page(authorize=no, read_people=reader, person_id='k1', today=TODAY)
            with self.assertRaises(PermissionError):
                pick_gift(authorize=no, read_people=reader, person_id='k1', idea_id='i1', today=TODAY)
        self.assertEqual(calls, [])


class PersonalOnly(TestCase):
    def test_a_work_record_is_refused_everywhere(self):
        for side in ('work', 'all', None):
            mixed = [KID, dict(ELDER, side=side)]
            with self.assertRaises(ValueError):
                page(mixed)
            with self.assertRaises(ValueError):
                one('k1', mixed)  # even when the page asked for is a personal one
            with self.assertRaises(ValueError):
                pick('k1', 'i1', mixed)

    def test_pages_say_they_are_caesars(self):
        got = one('k1')
        self.assertEqual((got['side'], got['agent'], got['ideas_by']), ('personal', 'caesar', 'caesar'))
        task = pick('k1', 'i1')['task']
        self.assertEqual((task['side'], task['agent']), ('personal', 'caesar'))

    def test_duplicate_or_nameless_person_is_refused(self):
        with self.assertRaises(ValueError):
            page([KID, KID])
        with self.assertRaises(ValueError):
            page([dict(KID, name='  ')])


class Birthdays(TestCase):
    def test_turns_and_days(self):
        self.assertEqual(next_birthday('2019-01-16', TODAY), dict(date='2027-01-16', days=23, turns=8, today=False))

    def test_no_year_means_no_age(self):
        self.assertEqual(next_birthday('--06-30', TODAY), dict(date='2027-06-30', days=188, turns=None, today=False))

    def test_birthday_today_and_yesterday(self):
        self.assertEqual(next_birthday('2000-12-24', TODAY), dict(date='2026-12-24', days=0, turns=26, today=True))
        self.assertEqual(next_birthday('2000-12-23', TODAY), dict(date='2027-12-23', days=364, turns=27, today=False))

    def test_feb_29(self):
        self.assertEqual(next_birthday('2020-02-29', '2027-01-01')['date'], '2027-02-28')
        self.assertEqual(next_birthday('2020-02-29', '2028-01-01'), dict(date='2028-02-29', days=59, turns=8, today=False))
        self.assertEqual(next_birthday('--02-29', '2027-02-28')['today'], True)
        self.assertEqual(next_birthday('--02-29', '2027-03-01')['date'], '2028-02-29')

    def test_bad_birthdays(self):
        for bad in ('2027-01-01', '2019-1-16', '--13-01', '--02-30', 'Jan 16', 20190116, '-01-16', '--0116'):
            with self.assertRaises((ValueError, TypeError)):
                next_birthday(bad, TODAY)
        with self.assertRaises(ValueError):
            next_birthday('2019-01-16', 'today')

    def test_born_today(self):
        self.assertEqual(next_birthday(TODAY, TODAY)['turns'], 0)


class GiftIdeas(TestCase):
    def test_newest_first_with_price_and_reason(self):
        got = gift_ideas(KID, TODAY)
        self.assertEqual([i['id'] for i in got], ['i2', 'i1'])
        self.assertEqual(got[0], dict(id='i2', name='Marble run', about_cents=4500, why='Likes it',
                                      noted_on='2026-12-21', picked=False, task_id=None))

    def test_already_given_is_not_suggested_again(self):
        kid = dict(KID, ideas=KID['ideas'] + [idea('i3', 'building  BRICKS!'), idea('i4', 'Dinosaur Book')])
        self.assertEqual([i['id'] for i in gift_ideas(kid, TODAY)], ['i2', 'i1'])

    def test_dismissed_blank_future_and_repeated_ideas_are_left_out(self):
        kid = dict(KID, ideas=[idea('a', 'Kite', dismissed=True), idea('b', '  '), idea('c', 'Telescope', noted='2026-12-25'),
                               idea('d', 'Puzzle'), idea('e', 'puzzle', noted='2026-12-19')])
        self.assertEqual([i['id'] for i in gift_ideas(kid, TODAY)], ['d'])

    def test_a_picked_idea_stays_and_is_marked(self):
        kid = dict(KID, ideas=[idea('i1', 'Model rocket kit', task_id='t9')])
        self.assertEqual(gift_ideas(kid, TODAY)[0]['picked'], True)
        self.assertEqual(gift_ideas(kid, TODAY)[0]['task_id'], 't9')

    def test_limit(self):
        kid = dict(KID, ideas=[idea(str(n), 'Gift %d' % n, noted='2026-12-%02d' % n) for n in range(1, 8)])
        self.assertEqual([i['id'] for i in gift_ideas(kid, TODAY)], ['7', '6', '5'])
        self.assertEqual(len(gift_ideas(kid, TODAY)), MAX_IDEAS)
        self.assertEqual(gift_ideas(kid, TODAY, limit=0), [])
        for bad in (-1, True, 1.5, None):
            with self.assertRaises(ValueError):
                gift_ideas(kid, TODAY, limit=bad)

    def test_price_may_be_unknown_but_not_wrong(self):
        self.assertIsNone(gift_ideas(dict(KID, ideas=[idea('a', 'Kite', cents=None)]), TODAY)[0]['about_cents'])
        for bad in (-1, 35.0, '35', True):
            with self.assertRaises(ValueError):
                gift_ideas(dict(KID, ideas=[idea('a', 'Kite', cents=bad)]), TODAY)

    def test_duplicate_idea_id_and_bad_date(self):
        with self.assertRaises(ValueError):
            gift_ideas(dict(KID, ideas=[idea('a', 'Kite'), idea('a', 'Puzzle')]), TODAY)
        with self.assertRaises(ValueError):
            gift_ideas(dict(KID, ideas=[idea('a', 'Kite', noted='last week')]), TODAY)

    def test_no_ideas(self):
        self.assertEqual(gift_ideas(person('x', 'Sample'), TODAY), [])


class FamilyPage(TestCase):
    def test_coming_up_and_keep_in_touch(self):
        got = page()
        self.assertEqual(got['coming_up'], [dict(id='k1', name='Sample Kid', relation='Your nephew', date='2027-01-16',
                                                 days=23, turns=8, today=False, gift_ideas=2, picked=0)])
        self.assertEqual(got['keep_in_touch'], [dict(id='e1', name='Sample Elder', relation='Family',
                                                     last_contact='2026-12-06', how='called', days_since=18,
                                                     every_days=14, due=True)])
        self.assertEqual(got['people'], 3)

    def test_soon_window(self):
        self.assertEqual(SOON_DAYS, 45)
        self.assertEqual(page(soon_days=22)['coming_up'], [])
        self.assertEqual(len(page(soon_days=23)['coming_up']), 1)
        self.assertEqual([r['id'] for r in page(soon_days=366)['coming_up']], ['k1', 'f1'])
        for bad in (-1, True, 2.5):
            with self.assertRaises(ValueError):
                page(soon_days=bad)

    def test_keep_in_touch_only_when_taylor_asked(self):
        quiet = dict(ELDER, keep_in_touch_days=None)
        self.assertEqual(page([quiet])['keep_in_touch'], [])
        self.assertIsNone(one('e1', [quiet])['keep_in_touch'])

    def test_keep_in_touch_order_and_edges(self):
        a = person('a', 'A', last_contact='2026-12-20', keep_in_touch_days=7)     # not due
        b = person('b', 'B', last_contact='2026-12-17', keep_in_touch_days=7)     # due on the day
        c = person('c', 'C', keep_in_touch_days=30)                                # never contacted
        d = person('d', 'D', last_contact='2026-11-01', keep_in_touch_days=30)    # long overdue
        got = page([a, b, c, d])['keep_in_touch']
        self.assertEqual([(r['id'], r['due']) for r in got], [('c', True), ('d', True), ('b', True), ('a', False)])
        self.assertEqual(got[0]['days_since'], None)
        for bad in (dict(a, keep_in_touch_days=0), dict(a, keep_in_touch_days=True), dict(a, last_contact='2026-12-25'),
                    dict(a, last_contact_how='texted'), dict(a, last_contact='soon')):
            with self.assertRaises(ValueError):
                page([bad])

    def test_picked_count(self):
        kid = dict(KID, ideas=[idea('i1', 'Model rocket kit', task_id='t9'), idea('i2', 'Marble run')])
        self.assertEqual((page([kid])['coming_up'][0]['gift_ideas'], page([kid])['coming_up'][0]['picked']), (2, 1))

    def test_empty(self):
        self.assertEqual(page([]), dict(coming_up=[], keep_in_touch=[], people=0))

    def test_reader_data_is_not_changed(self):
        people = copy.deepcopy(PEOPLE)
        family_page(authorize=YES, read_people=lambda: people, today=TODAY)
        person_page(authorize=YES, read_people=lambda: people, person_id='k1', today=TODAY)
        pick_gift(authorize=YES, read_people=lambda: people, person_id='k1', idea_id='i1', today=TODAY)
        self.assertEqual(people, PEOPLE)


class PersonPage(TestCase):
    def test_whole_page(self):
        got = one('k1')
        self.assertEqual(got['name'], 'Sample Kid')
        self.assertEqual(got['birthday'], dict(date='2027-01-16', days=23, turns=8, today=False))
        self.assertEqual([n['id'] for n in got['notes']], ['n2', 'n1'])
        self.assertEqual(got['notes'][0]['text'], 'Already has the big train set.')
        self.assertEqual(got['given'], [dict(on='2026-01-16', occasion='birthday', name='Building bricks'),
                                        dict(on='2025-12-25', occasion='holiday', name='Dinosaur book')])
        self.assertIsNone(got['keep_in_touch'])

    def test_unknown_person(self):
        self.assertIsNone(one('nobody'))

    def test_no_birthday_no_gifts(self):
        got = one('e1')
        self.assertIsNone(got['birthday'])
        self.assertEqual((got['gift_ideas'], got['given']), ([], []))
        self.assertEqual(got['keep_in_touch']['due'], True)

    def test_future_and_blank_rows_are_left_out_and_bad_ones_refused(self):
        kid = dict(KID, notes=[dict(id='a', on='2026-12-25', text='Later'), dict(id='b', on='2026-12-24', text=' ')],
                   given=[dict(on='2026-12-25', occasion='holiday', name='Not yet'), dict(on='2026-01-01', name='Old thing')])
        got = one('k1', [kid])
        self.assertEqual(got['notes'], [])
        self.assertEqual(got['given'], [dict(on='2026-01-01', occasion='other', name='Old thing')])
        for bad in (dict(KID, notes=[dict(id='a', on='2026-12-01', text='x')] * 2),
                    dict(KID, given=[dict(on='2026-01-01', occasion='wedding', name='x')]),
                    dict(KID, notes=[dict(id='a', on='Dec 1', text='x')])):
            with self.assertRaises(ValueError):
                one('k1', [bad])


class PickGift(TestCase):
    def test_a_pick_is_a_proposal_and_buys_nothing(self):
        got = pick('k1', 'i1')
        self.assertEqual(got, dict(needs_confirmation=True, buys=False,
                                   task=dict(title='Order Model rocket kit for Sample Kid', side='personal', agent='caesar',
                                             due='2027-01-11', person_id='k1', idea_id='i1')))
        self.assertEqual(ORDER_LEAD_DAYS, 5)

    def test_due_is_never_before_today(self):
        self.assertEqual(pick('k1', 'i1', today='2027-01-14')['task']['due'], '2027-01-14')
        self.assertEqual(pick('k1', 'i1', today='2027-01-16')['task']['due'], '2027-01-16')
        self.assertEqual(pick('k1', 'i1', lead_days=0)['task']['due'], '2027-01-16')

    def test_no_birthday_means_no_due_date(self):
        elder = dict(ELDER, ideas=[idea('i1', 'Photo book')])
        self.assertIsNone(pick('e1', 'i1', [elder])['task']['due'])

    def test_nothing_to_pick(self):
        self.assertIsNone(pick('nobody', 'i1'))
        self.assertIsNone(pick('k1', 'nothing'))
        picked = dict(KID, ideas=[idea('i1', 'Model rocket kit', task_id='t9')])
        self.assertIsNone(pick('k1', 'i1', [picked]))  # one task per pick, never a second
        gone = dict(KID, ideas=[idea('i1', 'Model rocket kit', dismissed=True), idea('i2', 'Building bricks')])
        self.assertIsNone(pick('k1', 'i1', [gone]))
        self.assertIsNone(pick('k1', 'i2', [gone]))    # already given

    def test_bad_lead_days(self):
        for bad in (-1, True, 2.5, None):
            with self.assertRaises(ValueError):
                pick('k1', 'i1', lead_days=bad)
