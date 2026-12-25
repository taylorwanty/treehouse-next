"""Reading checks: the Kotlin drafts under android/ against Taylor's nine answers of Dec 25.
The Kotlin is not compiled here, so these only read it. One answer changed a draft (the trip
page's two links, held in test_trip_page.py); the others needed no Kotlin change, and these
checks record why, so a later change to a draft that brings an old guess back fails here.
Passing does not mean the Kotlin builds, and says nothing about how it looks on a phone."""
import re
import unittest
from pathlib import Path

import capture_route
import home_select
import prospects_auto
import suggestions
import trip_plan

HERE = Path(__file__).resolve().parent
MAIN = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
ASSUMPTIONS = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
YES = lambda: True


def code(name):
    """A draft without its whole-line comments."""
    return re.sub(r'^\s*(//|/\*|\*).*$', '', (MAIN / name).read_text(encoding='utf-8'), flags=re.M)


ALL = {path.name: code(path.name) for path in sorted(MAIN.glob('*.kt'))}


class TripLinks(unittest.TestCase):
    """1. The links are on the trip page and nowhere else."""

    def test_only_the_trip_page_names_the_two_sites(self):
        names = sorted(name for name, text in ALL.items() if 'Open Delta' in text or 'Open Marriott' in text)
        self.assertEqual(names, ['TripPageRules.kt'])
        for link in trip_plan.LINKS.values():
            self.assertIn('TripStepLink("%s", "%s")' % (link['label'], link['url']), ALL['TripPageRules.kt'])

    def test_no_draft_shows_a_price_for_a_flight_or_a_hotel(self):
        for name in ('TripPageRules.kt', 'TripPageContent.kt', 'TripPlanContent.kt', 'CalendarDayContent.kt'):
            if name in ALL:
                for word in ('price', 'cents', 'a night'):
                    self.assertNotIn(word, ALL[name], name)


class HeldForAPick(unittest.TestCase):
    """3. Work-looking text headed to Caesar comes back with no agent; the routing box asks."""

    def test_a_held_part_has_no_agent(self):
        part = capture_route.route(authorize=YES, text='Notes on the Harbor deal', scope='all', chosen='caesar')['parts'][0]
        self.assertEqual((part['agent'], part['check']), (None, 'looks_like_work'))

    def test_the_box_asks_and_send_is_off_until_he_picks(self):
        rules = ALL['ChatBoxRules.kt']
        self.assertIn('internal const val CHAT_ROUTE_PICK = "Work or personal? Pick one."', rules)
        self.assertIn("'Work or personal? Pick one.'", PROTOTYPE)
        self.assertIn('null -> CHAT_ROUTE_PICK', rules)
        self.assertIn('internal fun chatRouteCanGo(route: ChatRoute): Boolean = route.agent != null && route.text.isNotBlank()', rules)
        self.assertIn('enabled = chatRouteCanGo(route)', ALL['ChatBoxContent.kt'])

    def test_no_draft_invents_wording_for_the_block(self):
        for name, text in ALL.items():
            for words in ('looks like work', 'Looks like work', 'looks_like_work'):
                self.assertNotIn(words, text, name)
        self.assertNotIn('ooks like work', PROTOTYPE)  # the frozen prototype has no such line to copy


class HomeBand(unittest.TestCase):
    """7. The band comes from the reply; the phone holds no hours."""

    def test_the_draft_reads_the_band_and_does_no_clock_arithmetic(self):
        rules = ALL['HomeMatchRules.kt']
        self.assertIn('HomeMatchBand.entries.firstOrNull { it.wire == reply.band }', rules)
        self.assertEqual(tuple(re.findall(r'^\s+[A-Z]+\("(\w+)", "', rules.split('enum class HomeMatchBand')[1].split('}')[0], re.M)),
                         home_select.BANDS)
        for name in ('HomeMatchRules.kt', 'HomeMatchContent.kt'):
            for word in ('LocalTime', '.hour', 'hour <', 'hour >=', 'morningEnds', 'morning_ends'):
                self.assertNotIn(word, ALL[name], name)

    def test_the_hours_are_the_servers(self):
        self.assertEqual((home_select.band(10), home_select.band(11), home_select.band(16), home_select.band(17)),
                         ('morning', 'midday', 'midday', 'evening'))


class ThreeADay(unittest.TestCase):
    """8. The one line the drafts have is Caesar's, as in the prototype; Punch's limit is the server's."""

    def test_the_line_is_suggestions_own_wording(self):
        self.assertIn('internal const val ACT_CAESAR_LIMIT = "%s"' % (suggestions.NOTE % 'Caesar'), ALL['ActRules.kt'])
        self.assertIn(suggestions.NOTE % 'Caesar', PROTOTYPE)
        for name, text in ALL.items():
            self.assertNotIn(suggestions.NOTE % 'Punch', text, name)  # not in the frozen prototype, so not drawn
        self.assertNotIn(suggestions.NOTE % 'Punch', PROTOTYPE)

    def test_no_draft_holds_a_limit_of_its_own_for_follow_ups(self):
        self.assertEqual(suggestions.DAILY_LIMIT, 3)
        self.assertNotIn('take(3)', ALL['ActRules.kt'] + ALL['ActContent.kt'])


class NothingElseHoldsAnOldGuess(unittest.TestCase):
    """5 and 6. No draft holds an interval or names a state."""

    def test_no_draft_holds_the_investor_interval(self):
        for name, text in ALL.items():
            for words in ('six months', 'every 6 months', 'plusMonths(6)', 'plusMonths(3)', 'every quarter'):
                self.assertNotIn(words, text, name)

    def test_no_draft_names_a_west_coast_state(self):
        for name, text in ALL.items():
            for state in ('California', 'Oregon', 'New Mexico', 'Arizona') + tuple('"%s"' % s for s in prospects_auto.WEST_COAST):
                self.assertNotIn(state, text, name)
        self.assertIn(prospects_auto.NOTE, PROTOTYPE)


class WrittenDown(unittest.TestCase):
    def test_what_was_found_is_in_assumptions(self):
        section = ASSUMPTIONS.split('## Kotlin drafts after the nine answers')[1].split('\n## ')[0]
        for words in ('not compiled', 'Trip page (answer 1): changed', 'no change needed', 'capture_route.pick()',
                      'Taylor\'s to ask for', 'For Punch'):
            self.assertIn(words, section)
