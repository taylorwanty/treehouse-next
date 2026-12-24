"""Keeps spec/personal_and_shared.md honest: it may only name modules, functions and phone
drafts that exist, every screen has its three parts, and the examples in its Pixel tests
come out of the modules the way the spec says."""
import importlib
import re
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parent
SPEC = (HERE / 'spec' / 'personal_and_shared.md').read_text(encoding='utf-8')
SCREENS = ('Calendar', 'Trips', 'Family and friends', 'Health', 'Money and points', 'Chat and attachments',
           'Quick add', 'Projects', 'Status pages', 'Offline', 'Suggestions')
YES = lambda: True


PARTS = ('### What it shows', '### Rules', '### Still to supply', '### Done when (on the Pixel)')
MODULES = ('calendar_week', 'trip_plan', 'trip_people', 'family_notes', 'daily_habits', 'points_perks',
           'investment_plan', 'attachments', 'capture_route', 'projects', 'status_pages', 'offline_states',
           'suggestions', 'whoop_csv', 'health_day', 'class_suggestion',
           'money_overview')
NAMED = re.findall(r'`([a-z_]+)\.([a-z_]+)\(\)`', SPEC)


def sections():
    body = SPEC.split('\n## Gaps')[0]
    parts = re.split(r'^## (\d+)\. (.+)$', body, flags=re.M)
    return [(parts[i + 1].strip(), parts[i + 2]) for i in range(1, len(parts), 3)]


class Shape(TestCase):
    def test_the_screens_the_queue_asked_for_in_order(self):
        self.assertEqual(tuple(name for name, _ in sections()), SCREENS)

    def test_every_screen_has_the_four_parts_in_order_as_in_part_1(self):
        for name, body in sections():
            self.assertEqual(tuple(re.findall(r'^### .+$', body, flags=re.M)), PARTS, name)

    def test_every_pixel_test_has_at_least_four_numbered_steps_each_saying_what_he_should_see(self):
        for name, body in sections():
            lines = [l for l in body.split(PARTS[3])[1].split('\n') if re.match(r'\d+\. ', l)]
            self.assertGreaterEqual(len(lines), 4, name)
            self.assertEqual([l.split('.')[0] for l in lines], [str(n + 1) for n in range(len(lines))], name)
            for line in lines:
                self.assertRegex(line, r'\*[^*]+\*$', '%s: %s' % (name, line[:40]))

    def test_every_screen_names_a_function_in_its_rules(self):
        for name, body in sections():
            rules = body.split(PARTS[1])[1].split(PARTS[2])[0]
            self.assertTrue(re.findall(r'`[a-z_]+\.[a-z_]+\(\)`', rules), name)

    def test_status_words(self):
        for words in ('written and logic-tested', 'mounted', 'seen on the Pixel'):
            self.assertIn(words, SPEC)
        for word in ('is working', 'deployed', 'Pixel-verified'):
            self.assertNotIn(word, SPEC)

    def test_the_gaps_are_listed(self):
        self.assertGreaterEqual(len(re.findall(r'^- \*\*', SPEC.split('## Gaps')[1], flags=re.M)), 5)


class NamesExist(TestCase):
    def test_every_function_named_exists(self):
        self.assertGreater(len(NAMED), 40)
        for module, fn in NAMED:
            self.assertTrue(callable(getattr(importlib.import_module(module), fn, None)), '%s.%s()' % (module, fn))

    def test_every_module_of_part_2_is_named_and_no_other(self):
        self.assertEqual({m for m, _ in NAMED}, set(MODULES))

    def test_every_public_function_of_those_modules_is_named(self):
        for m in MODULES:
            module = importlib.import_module(m)
            own = {n for n, f in vars(module).items()
                   if callable(f) and not n.startswith('_') and getattr(f, '__module__', None) == m
                   and not isinstance(f, type)}
            self.assertEqual(own - {fn for mod, fn in NAMED if mod == m}, set(), m)

    def test_every_file_named_exists(self):
        for name in set(re.findall(r'`([A-Za-z_/]+\.(?:py|md|html))`', SPEC)):
            self.assertTrue((HERE / name).is_file(), name)
        kotlin = set(re.findall(r'`(\w+\.kt)`', SPEC))
        self.assertEqual(len(kotlin), 4)
        self.assertEqual(kotlin - {p.name for p in (HERE / 'android').rglob('*.kt')}, set())


class NumbersMatchTheModules(TestCase):
    def test_numbers_the_spec_states(self):
        import calendar_week, family_notes, points_perks, status_pages, offline_states, suggestions, trip_people
        import trip_plan, daily_habits
        self.assertEqual((calendar_week.MIN_OPEN, calendar_week.STALE_AFTER_DAYS), (90, 7))
        self.assertEqual((calendar_week.OPEN_FROM, calendar_week.OPEN_TO), (9 * 60, 18 * 60))
        self.assertEqual((family_notes.SOON_DAYS, family_notes.ORDER_LEAD_DAYS, family_notes.MAX_IDEAS), (45, 5, 3))
        self.assertEqual((points_perks.REMIND_AT, points_perks.STALE_DAYS), ((30, 7, 1), 90))
        self.assertEqual((status_pages.GRACE_MINUTES, status_pages.HIGH), (30, 80))
        self.assertEqual((offline_states.STALE_MINUTES, offline_states.UNCONFIRMED_HOURS), (15, 24))
        self.assertEqual(suggestions.DAILY_LIMIT, 3)
        self.assertEqual((trip_people.QUIET_DAYS, trip_people.MAX_PEOPLE, trip_plan.MAX_LESSONS), (90, 5, 3))
        self.assertEqual(len(daily_habits.HABITS), 5)

    def test_words_the_spec_quotes(self):
        import attachments, daily_habits, investment_plan, offline_states, status_pages, suggestions, trip_people
        import trip_plan
        for text in (attachments.PICK, attachments.OFFER_TITLE, attachments.LABELS['recap'],
                     attachments.LABELS['attach'], investment_plan.NO_COMPARISON, status_pages.UNKNOWN,
                     suggestions.NOTE % 'Caesar', 'Nothing is booked or sent.'):
            self.assertIn(text, SPEC)
        self.assertTrue(trip_people.NOTE.startswith('Nothing is booked or sent.'))
        for label in list(offline_states.LABELS.values()) + list(daily_habits.LABELS.values()) + \
                list(trip_plan.LABELS.values()) + [o[1] for o in attachments.OPTIONS]:
            self.assertIn(label, SPEC)
        self.assertIn(offline_states.REFUSE.replace('\u2019', "'"), SPEC)


class PixelTestExamples(TestCase):
    def route(self, text, **more):
        import capture_route
        return capture_route.route(authorize=YES, text=text, scope='all', kind=more.pop('kind', 'note'),
                                   chosen=None, work_names=(), personal_names=(), **more)

    def test_quick_add_examples_go_where_the_spec_says(self):
        self.assertEqual([p['agent'] for p in self.route('Call the vet about the dog')['parts']], ['caesar'])
        self.assertEqual([p['agent'] for p in self.route('Punch, remind me to send the term sheet')['parts']], ['punch'])
        blank = self.route('Remember the blue folder')
        self.assertEqual(([p['agent'] for p in blank['parts']], blank['needs_pick']), ([None], 1))

    def test_the_two_part_message_is_split(self):
        import capture_route
        got = self.route('Prep for the Kestrel meeting and log two eggs for breakfast', kind='ask')
        self.assertEqual([p['agent'] for p in got['parts']], ['punch', 'caesar'])
        self.assertEqual(capture_route.for_agent(got['parts'], 'punch'), ['Prep for the Kestrel meeting'])
        self.assertEqual(capture_route.for_agent(got['parts'], 'caesar'), ['log two eggs for breakfast'])

    def test_the_trip_reminder_offers_a_plan(self):
        import trip_plan
        self.assertTrue(trip_plan.mentions_trip('Seattle trip the week of Feb 8'))
