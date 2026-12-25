"""Checks on the Kotlin drafts under android/. They are not compiled here, so
these are reading checks only: structure, pairing with tests, and the hard
limits (no network, no booking, nothing crossing between Punch and Caesar).
Passing says nothing about whether the Kotlin builds."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent / 'android' / 'app' / 'src'
MAIN = ROOT / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
TEST = ROOT / 'test' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PACKAGE = 'package com.m57.hermescontrol.ui.shell'
SCREENS = ('PipelinePortfolio', 'DealPage', 'MeetingPage', 'BestWayIn', 'ColleaguePage',
           'CalendarWeek', 'TripPlan', 'Projects', 'ChatAttach', 'HomeMatch', 'BriefingMatch', 'AddSearch', 'StatusPages')
PUNCH_ONLY = ('PipelinePortfolio', 'DealPage', 'MeetingPage', 'BestWayIn', 'ColleaguePage', 'BriefingMatch')
# Files that are not one of a screen's three: added by the match pass on companies and deals (Dec 24),
# and held to the prototype by test_match_companies_deals.py.
MATCH_MAIN = ('DealsLook.kt', 'CompaniesDealsPreviews.kt', 'CompanyPagesRules.kt', 'FundedCompanyContent.kt',
              'InvestorPageContent.kt', 'ClientPageContent.kt', 'ProspectsContent.kt')
MATCH_TEST = ('CompanyPagesRulesTest.kt',)
# Added by the match pass on Act, News and Chat (Dec 24), each with rules, a screen and a test,
# and held to the prototype by test_match_act_news_chat.py.
SCREENS += ('Act', 'News', 'ChatBox')
# And by the match pass on the personal pages (Dec 24), held to the prototype by test_match_personal.py.
MATCH_MAIN += ('PersonalPagesRules.kt', 'HealthTodayContent.kt', 'MoneyContent.kt', 'InvestmentCheckContent.kt',
               'DailyHabitsContent.kt', 'PersonalPreviews.kt')
MATCH_TEST += ('PersonalPagesRulesTest.kt',)
# The three screens that had no draft (Dec 24): calendar "Today and next" and Family and friends. The trip page is still to come.
SCREENS += ('CalendarDay', 'FamilyPage')
# And the Training and Food views of the Health page (Dec 24), held to the prototype by test_match_health_views.py.
MATCH_MAIN += ('HealthTrainingFoodContent.kt', 'HealthMoreRules.kt', 'HealthMorePreviews.kt')
MATCH_TEST += ('HealthMoreRulesTest.kt',)
# And the trip page (Dec 24), the last of the three.
SCREENS += ('TripPage',)
PAIRS = {'(': ')', '[': ']', '{': '}'}


def strip(source):
    """Kotlin with comments, strings and character literals blanked out.
    Code inside a string's ${...} is kept, so its brackets are still counted."""
    out, i, n, stack = [], 0, len(source), []  # stack: 's' in a string, '{' in a template
    while i < n:
        ch, two = source[i], source[i:i + 2]
        in_string = bool(stack) and stack[-1] == 's'
        if in_string:
            if ch == '\\':
                i += 2
            elif two == '${':
                stack.append(0)
                out.append('{')
                i += 2
            elif ch == '"':
                stack.pop()
                i += 1
            else:
                i += 1
            continue
        if two == '//':
            while i < n and source[i] != '\n':
                i += 1
        elif two == '/*':
            i = source.index('*/', i) + 2
        elif ch == '"':
            if source[i:i + 3] == '"""':
                raise AssertionError('raw strings are not used in these drafts')
            stack.append('s')
            i += 1
        elif ch == "'":
            i += 4 if source[i + 1] == '\\' else 3
        else:
            if stack and ch == '{':
                stack[-1] += 1
            elif stack and ch == '}':
                if stack[-1] == 0:
                    stack.pop()
                else:
                    stack[-1] -= 1
            out.append(ch)
            i += 1
    if stack:
        raise AssertionError('unfinished string')
    return ''.join(out)


def balanced(code):
    open_ = []
    for ch in code:
        if ch in PAIRS:
            open_.append(PAIRS[ch])
        elif ch in PAIRS.values():
            if not open_ or open_.pop() != ch:
                return False
    return not open_


def kotlin():
    return sorted(MAIN.glob('*.kt')) + sorted(TEST.glob('*.kt'))


class StripTest(unittest.TestCase):
    def test_strings_comments_and_templates(self):
        self.assertEqual(strip('a("x)") // )\nb'), 'a() \nb')
        self.assertEqual(strip('a("${f(1)} )")'), 'a({f(1)})')
        self.assertEqual(strip("t('\"', '\\'', '}')"), 't(, , )')
        self.assertEqual(strip('a /* ( */ b'), 'a  b')
        self.assertEqual(strip(r'a("\"(")'), 'a()')

    def test_balanced(self):
        self.assertTrue(balanced('f(a[1]) { }'))
        self.assertFalse(balanced('f(a[1)]'))
        self.assertFalse(balanced('f('))
        self.assertFalse(balanced(')'))


# The only addresses any draft may hold (Taylor, Dec 25), in TripPageRules.kt and nowhere else.
ALLOWED_LINKS = ('https://www.delta.com', 'https://www.marriott.com')

class AndroidSourcesTest(unittest.TestCase):
    def test_every_screen_has_rules_a_screen_and_a_test(self):
        for name in SCREENS:
            for path in (MAIN / (name + 'Rules.kt'), MAIN / (name + 'Content.kt'), TEST / (name + 'RulesTest.kt')):
                self.assertTrue(path.is_file(), path.name)
        for name in MATCH_MAIN:
            self.assertTrue((MAIN / name).is_file(), name)
        for name in MATCH_TEST:
            self.assertTrue((TEST / name).is_file(), name)
        self.assertEqual(len(list(MAIN.glob('*.kt'))), 2 * len(SCREENS) + len(MATCH_MAIN))
        self.assertEqual(len(list(TEST.glob('*.kt'))), len(SCREENS) + len(MATCH_TEST))

    def test_package_and_draft_label(self):
        for path in kotlin():
            text = path.read_text(encoding='utf-8')
            self.assertEqual(text.splitlines()[0], PACKAGE, path.name)
            self.assertIn('not compiled', text, path.name)
            self.assertTrue(text.endswith('\n'), path.name)

    def test_brackets_balance(self):
        for path in kotlin():
            self.assertTrue(balanced(strip(path.read_text(encoding='utf-8'))), path.name)

    def test_rules_are_pure(self):
        for name in SCREENS:
            text = (MAIN / (name + 'Rules.kt')).read_text(encoding='utf-8')
            imports = re.findall(r'^import (\S+)', text, re.M)
            for line in imports:
                self.assertTrue(line.startswith(('kotlinx.serialization.', 'java.time.', 'java.util.Locale',
                                                 'com.m57.hermescontrol.ui.chat.MAX_CHAT_ATTACHMENT_BYTES')),
                                '%s imports %s' % (name, line))
            code = strip(text)
            for word in ('@Composable', 'suspend ', 'LocalDate.now', 'Instant.now', 'System.'):
                self.assertNotIn(word, code, '%s uses %s' % (name, word))

    def test_no_network_and_nothing_books_or_sends(self):
        for path in sorted(MAIN.glob('*.kt')):
            text = path.read_text(encoding='utf-8')
            # Whole-line comments may explain what is absent; the code and its strings may not use it.
            low = '\n'.join(line for line in text.lower().splitlines()
                            if not line.lstrip().startswith(('//', '/*', '*')))
            if path.name == 'TripPageRules.kt':
                # Taylor, Dec 25: two plain links on the trip page, and only these two, each written once.
                for allowed in ALLOWED_LINKS:
                    self.assertEqual(low.count('"%s"' % allowed), 1, allowed)
                    low = low.replace('"%s"' % allowed, '""')
            for word in ('retrofit', 'okhttp', 'httpurlconnection', 'http://', 'https://', 'scopedpunchservice',
                         'scopedpersonaltasksservice', 'api/plugins', 'intent(', 'workmanager'):
                if word in low:
                    self.fail('%s mentions %s' % (path.name, word))
            for label in re.findall(r'Text\("([^"]*)"\)', text):
                self.assertIsNone(re.match(r'(book|buy|pay|send|trade|order)\b', label.lower()), '%s: %s' % (path.name, label))

    def test_the_only_addresses_are_the_two_trip_page_links(self):
        import trip_plan
        self.assertEqual(tuple(link['url'] for link in trip_plan.LINKS.values()), ALLOWED_LINKS)
        found = {}
        for path in sorted(MAIN.glob('*.kt')):
            code = '\n'.join(line for line in path.read_text(encoding='utf-8').splitlines()
                             if not line.lstrip().startswith(('//', '/*', '*')))
            for address in re.findall(r'https?://[^"\s)]*', code):
                found.setdefault(path.name, []).append(address)
        self.assertEqual(found, {'TripPageRules.kt': list(ALLOWED_LINKS)})

    def test_work_screens_never_name_caesar_in_code(self):
        for name in PUNCH_ONLY:
            for path in (MAIN / (name + 'Rules.kt'), MAIN / (name + 'Content.kt')):
                code = strip(path.read_text(encoding='utf-8'))
                self.assertNotIn('CAESAR', code, path.name)
                self.assertNotIn('PERSONAL', code, path.name)

    def test_every_rule_is_exercised_by_its_test(self):
        for name in SCREENS:
            rules = strip((MAIN / (name + 'Rules.kt')).read_text(encoding='utf-8'))
            test = (TEST / (name + 'RulesTest.kt')).read_text(encoding='utf-8')
            names = re.findall(r'^internal fun (?:[\w.<>]+\.)?(\w+)\(', rules, re.M)
            self.assertTrue(names, name)
            for fn in names:
                if not re.search(r'\b%s\(' % fn, test):
                    self.fail('%sRulesTest never calls %s' % (name, fn))

    def test_test_files_are_junit4_with_sentence_names(self):
        for name in SCREENS:
            text = (TEST / (name + 'RulesTest.kt')).read_text(encoding='utf-8')
            self.assertIn('class %sRulesTest {' % name, text)
            self.assertIn('import org.junit.Test', text)
            tests = re.findall(r'@Test fun `([^`]+)`\(\)', text)
            self.assertGreaterEqual(len(tests), 5, name)
            self.assertEqual(len(tests), len(set(tests)), name)
            self.assertEqual(len(tests), text.count('@Test'), name)
            for title in tests:
                self.assertIsNone(re.search(r"[.;:/<>\[\]\\']", title), title)
            for word in re.findall(r'\bassert\w+', text):
                self.assertIn('import org.junit.Assert.%s' % word, text, '%s uses %s' % (name, word))


if __name__ == '__main__':
    unittest.main()
