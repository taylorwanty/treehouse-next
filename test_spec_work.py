"""Checks on spec/work.md, so the build spec cannot drift from the code it names.

The spec is a document; these tests hold only what can be checked here: every
function it names exists, every screen the queue asked for is covered, and every
screen has the same four parts and a real test for Taylor's Pixel."""
import importlib
import re
from pathlib import Path
from unittest import TestCase

SPEC = (Path(__file__).resolve().parent / 'spec' / 'work.md').read_text()
SCREENS = ('Home', 'Morning Briefing', 'Funded company and "Best way in"', 'Act', 'Meeting prep and recap',
           'Pipeline and Portfolio', 'Portfolio news', 'Colleagues', 'Investor page')
PARTS = ('What it shows', 'Rules', 'Punch still has to supply', 'Done when (on the Pixel)')
WORK_MODULES = ('home_select', 'resurface', 'tools.headline_check', 'prospects_auto', 'portfolio_news', 'work_rhythm',
                'intro_paths', 'tools.firm_list_import', 'client_items', 'outreach_followup', 'meeting_prep',
                'deal_stage', 'colleagues', 'investor_page', 'pipeline_move', 'client_cadence',
                'briefing_sections', 'trello_pipeline')


def sections():
    """{screen title: {part title: text}}"""
    out = {}
    for block in re.split(r'^## ', SPEC, flags=re.M)[1:]:
        title, _, body = block.partition('\n')
        found = re.match(r'\d+\. (.+)', title.strip())
        if found:
            parts = re.split(r'^### ', body, flags=re.M)[1:]
            out[found.group(1)] = {p.partition('\n')[0].strip(): p.partition('\n')[2] for p in parts}
    return out


class SpecNamesRealCode(TestCase):
    def test_every_function_named_exists(self):
        named = re.findall(r'`([a-z_.]+)\.([a-z_]+)\(\)`', SPEC)
        self.assertGreater(len(named), 30)
        for module, function in named:
            with self.subTest(name='%s.%s' % (module, function)):
                self.assertTrue(callable(getattr(importlib.import_module(module), function, None)))

    def test_every_file_named_exists(self):
        root = Path(__file__).resolve().parent
        for name in set(re.findall(r'`([A-Za-z_/]+\.(?:py|md|html))`', SPEC)):
            if name == 'suggestions.py':
                continue  # named as a queue item that is not written yet
            with self.subTest(name=name):
                self.assertTrue((root / name).exists())

    def test_every_work_module_has_a_place_in_the_spec(self):
        for module in WORK_MODULES:
            self.assertIn('`%s.' % module, SPEC, module)

    def test_no_personal_module_is_named_as_a_rule(self):
        for module in ('family_notes', 'investment_plan', 'points_perks', 'daily_habits'):
            self.assertNotIn(module, SPEC)


class SpecCoversEveryScreen(TestCase):
    def test_screens_in_order(self):
        self.assertEqual(tuple(sections()), SCREENS)

    def test_every_screen_has_the_four_parts_in_order(self):
        for screen, parts in sections().items():
            self.assertEqual(tuple(parts), PARTS, screen)

    def test_every_screen_has_a_pixel_test_of_at_least_four_numbered_steps(self):
        for screen, parts in sections().items():
            steps = re.findall(r'^(\d+)\. \S', parts[PARTS[3]], flags=re.M)
            self.assertGreaterEqual(len(steps), 4, screen)
            self.assertEqual(steps, [str(n) for n in range(1, len(steps) + 1)], screen)

    def test_every_screen_names_at_least_one_function_in_its_rules(self):
        for screen, parts in sections().items():
            self.assertRegex(parts['Rules'], r'`[a-z_.]+\.[a-z_]+\(\)`', screen)

    def test_the_three_states_are_spelled_out(self):
        """Written here, mounted by Punch, seen by Taylor: the spec keeps the three apart."""
        for words in ('written and logic-tested', 'mounted (Punch has wired it in)', 'seen on the Pixel (Taylor)'):
            self.assertIn(words, SPEC)

    def test_the_gaps_are_listed(self):
        gaps = SPEC.split('## Gaps')[1]
        for gap in ('Pipeline, Portfolio and deal page replies', 'Trello'):
            self.assertIn(gap, gaps)

    def test_a_gap_that_now_has_a_module_has_left_the_list(self):
        self.assertNotIn('Move to pipeline', SPEC.split('## Gaps')[1])
        self.assertNotIn('Quarterly calls', SPEC.split('## Gaps')[1])
        self.assertNotIn('has no module behind it yet', SPEC)
