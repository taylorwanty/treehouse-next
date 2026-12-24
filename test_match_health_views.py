"""Reading checks for the Training and Food views of the Health page (Kotlin, Dec 24).

There is no reference picture of either view, so they are held to the prototype's markup alone.
The Kotlin is not compiled here: nothing below can say that it builds or how it looks. What these
checks can say: the words and their order are the prototype's; every size and colour is a design
token that exists; the bars use the prototype's numbers; the previews use its made-up data; and
the two views are Caesar's alone and nothing on them books a class.
"""
import re
import unittest
from pathlib import Path

from test_android_sources import TEST, balanced, strip
from test_match_companies_deals import PROTOTYPE, literals, plain_parts, read
from test_match_personal import MORE_AFTER_DOT, MORE_IMPORTS, TOKENS, token_names

HERE = Path(__file__).resolve().parent
CONTENT = 'HealthTrainingFoodContent.kt'
RULES = 'HealthMoreRules.kt'
PREVIEWS = 'HealthMorePreviews.kt'
NEW_MAIN = (CONTENT, RULES, PREVIEWS)

NOT_IN_PROTOTYPE = {
    # The app's own pattern for a reply it cannot use.
    'Training is unavailable right now.', 'Food is unavailable right now.',
}

VIEWS = (
    ("if(S.hs==='train')", "if(S.hs==='food')",
     ('Workouts', 'Log workout', 'Recent classes')),
    ("if(S.hs==='food')", 'const R=[',
     ('Meals', 'Log meal', 'Logged calories, last 7 days', 'Now', 'Dashed means nothing was logged, not zero.')),
)
RULE_WORDS = ('. Last 30 days by type:', 'Today, ', 'No details', ' cal logged so far. Unlogged meals aren’t counted.',
              ' cal, estimated')

MORE = dict(MORE_IMPORTS, **{'PathEffect': 'androidx.compose.ui.graphics.PathEffect',
                             'CornerRadius': 'androidx.compose.ui.geometry.CornerRadius'})
MORE_DOT = dict(MORE_AFTER_DOT, **{'alpha': 'androidx.compose.ui.draw.alpha',
                                   'fillMaxHeight': 'androidx.compose.foundation.layout.fillMaxHeight'})


class TheWords(unittest.TestCase):
    def test_each_view_shows_the_prototype_words_in_the_prototype_order(self):
        source = read(CONTENT)
        for start, end, words in VIEWS:
            a = PROTOTYPE.index(start)
            markup = PROTOTYPE[a:PROTOTYPE.index(end, a)]
            at_markup = -1
            at_source = source.index('internal fun HealthTrainingContent(' if 'train' in start else 'private fun CalorieBar(')
            for word in words:
                at_markup = markup.find(word, max(at_markup, 0))
                self.assertGreaterEqual(at_markup, 0, '"%s" is missing or out of order in the prototype' % word)
                if word == 'Now':
                    self.assertIn('CalorieBar(page.totalSoFar, "Now", faded = true)', source)
                    continue
                at_source = source.find('"%s"' % word, at_source)
                self.assertGreaterEqual(at_source, 0, '"%s" is missing or out of order in the Kotlin' % word)
        self.assertIn('"Nothing logged yet today."', source)
        self.assertIn('Nothing logged yet today.', PROTOTYPE)
        self.assertIn('DealsPlainButton("Edit")', source)
        self.assertIn('data-a="editmeal" data-i="${i}">Edit</button>', PROTOTYPE)

    def test_the_rules_hand_over_the_prototype_wording(self):
        source = read(RULES)
        for word in RULE_WORDS:
            self.assertIn(word, source, word)
            self.assertIn(word, PROTOTYPE, 'the prototype does not say "%s"' % word)

    def test_a_view_shows_no_words_the_prototype_does_not(self):
        seen = set()
        for name in (CONTENT, RULES):
            for literal in literals(read(name)):
                if literal in NOT_IN_PROTOTYPE:
                    seen.add(literal)
                    continue
                for part in plain_parts(literal):
                    text = part.strip(' ·:,.')
                    if len(text) < 3 or not re.search(r'[A-Za-z]{3}', text):
                        continue
                    self.assertIn(text, PROTOTYPE, '%s shows "%s", which the prototype does not' % (name, part))
        self.assertEqual(seen, NOT_IN_PROTOTYPE)

    def test_the_switch_and_the_class_card_are_the_ones_the_today_view_uses(self):
        """One switch and one class card for all three views, so they cannot drift apart."""
        source = read(CONTENT)
        today = read('HealthTodayContent.kt')
        self.assertIn('internal fun HealthViews(showing: HealthView, onChoose: (HealthView) -> Unit)', today)
        self.assertIn('internal enum class HealthView(val label: String) { TODAY("Today"), TRAINING("Training"), FOOD("Food") }', today)
        self.assertIn('HealthViews(HealthView.TODAY, onChooseView)', today)
        self.assertIn('HealthViews(HealthView.TRAINING, onChooseView)', source)
        self.assertIn('HealthViews(HealthView.FOOD, onChooseView)', source)
        self.assertIn('page.nudge?.let { HealthNudgeCard(it, onViewClass, onNotToday) }', source)
        self.assertIn('page.nudge?.let { HealthNudgeCard(it, onViewClass, onNotToday) }', today)
        self.assertNotIn('View class', literals(source))
        for word in ('See yoga times', 'Confirm this class'):
            self.assertNotIn(word, source)


class TheLook(unittest.TestCase):
    def test_no_colour_or_size_is_written_on_the_views(self):
        code = strip(read(CONTENT))
        for word in ('MaterialTheme', 'CommandCard', 'Color(', 'Color.', 'fontSize'):
            self.assertNotIn(word, code, word)
        self.assertIsNone(re.search(r'\d\s*\.(dp|sp)\b', code))
        body = '\n'.join(l for l in code.splitlines() if not l.startswith('import '))
        self.assertEqual(re.findall(r'\w+\.dp\b', body), ['tall.dp'])  # the one bar height that comes from a number of calories

    def test_every_token_and_piece_used_exists(self):
        groups = token_names()
        code = strip(read(CONTENT))
        used = re.findall(r'TreehouseTokens\.(\w+)\.(\w+)', code)
        self.assertGreater(len(used), 15)
        for group, token in used:
            self.assertIn(token, groups[group], 'TreehouseTokens.%s.%s' % (group, token))
        pieces = set(re.findall(r'^internal fun (\w+)\(', read('DealsLook.kt') + read('HealthTodayContent.kt') + read('MoneyContent.kt'), re.M))
        own = set(re.findall(r'^(?:internal|private) fun (\w+)\(', read(CONTENT), re.M))
        for name in set(re.findall(r'(?<![.\w])((?:Deals|Personal|Health|CardHead|CalorieBar)\w*)\(', code)):
            if not re.search(r'data class %s\(' % name, read(CONTENT)):
                self.assertIn(name, pieces | own, name)
        rules = set(re.findall(r'^internal fun (\w+)\(', read(RULES) + read('PersonalPagesRules.kt'), re.M))
        for name in ('workoutsByTypeLine', 'typeShare', 'caloriesSoFarLine', 'mealLine', 'calorieBarHeight'):
            self.assertIn(name, rules)
            self.assertIn(name + '(', code)
        self.assertIn('workoutsLine(count, target)', read(RULES))
        self.assertIn('workoutsLine', rules)

    def test_the_bars_use_the_prototype_numbers(self):
        rules, source = read(RULES), read(CONTENT)
        # A day's bar: one pixel for every 30 calories; today's is capped at 72 and drawn at 55%.
        self.assertIn('style="height:${c/30}px"', PROTOTYPE)
        self.assertIn('Math.min(sum/30,72)}px;opacity:.55', PROTOTYPE)
        self.assertIn('(calories / 30f).coerceAtMost(72f)', rules)
        self.assertIn('const val nowBarAlpha = 0.55f', TOKENS)
        self.assertIn('TreehouseTokens.Sizes.nowBarAlpha', source)
        # The chart: 96 tall, bars 6 apart, 12 under the heading; a bar's corners 5 above and 2 below.
        self.assertIn('.week{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;align-items:end;height:96px;margin-top:12px', PROTOTYPE)
        self.assertIn('.week i{background:var(--pers);border-radius:5px 5px 2px 2px}', PROTOTYPE)
        self.assertIn('.week i.no{background:none;border:1px dashed var(--dim);height:18px}', PROTOTYPE)
        for token, value in (('weekChart', '96.dp'), ('s6', '6.dp'), ('s12', '12.dp'), ('meter', '5.dp'), ('marker', '2.dp'),
                             ('iconCheck', '18.dp'), ('border', '1.dp')):
            self.assertRegex(TOKENS, r'val %s = %s\b' % (token, re.escape(value)))
        for used in ('Sizes.weekChart', 'Space.s6', 'Space.s12', 'Radius.meter', 'Radius.marker', 'Sizes.iconCheck',
                     'Sizes.border', 'Colors.personal', 'Colors.dim', 'dashPathEffect'):
            self.assertIn(used, source, used)
        # Six earlier days and then today, seven columns in all.
        self.assertIn('w=[1850,2100,0,1920,1780,2040]', PROTOTYPE)
        self.assertIn('page.week.takeLast(6)', source)
        # The type bars are drawn against 6.
        self.assertIn("hbar('Lower body',5,6,'5')+hbar('Cardio',4,6,'4')+hbar('Upper body',1,6,'1')+hbar('Yoga',2,6,'2')", PROTOTYPE)


class ThePreviews(unittest.TestCase):
    def setUp(self):
        self.source = read(PREVIEWS)

    def test_both_views_are_previewed_with_and_without_data(self):
        previews = re.findall(r'@Preview\(name = "([^"]+)", widthDp = PHONE_WIDTH\)\n@Composable\nprivate fun (\w+)\(\) \{', self.source)
        self.assertEqual(len(previews), self.source.count('@Preview'))
        self.assertEqual(len(previews), 4)
        self.assertEqual(self.source.count('HealthTrainingContent('), 2)
        self.assertEqual(self.source.count('HealthFoodContent('), 2)
        self.assertIn('private const val PHONE_WIDTH = 412', self.source)
        self.assertNotIn('design/screens/', self.source)  # there is no picture of these two views

    def test_the_preview_data_is_the_prototype_made_up_data(self):
        checked = 0
        for literal in literals(self.source):
            if ' ' not in literal or literal.startswith('Health, '):
                continue
            self.assertIn(literal, PROTOTYPE, 'the preview says "%s", which the prototype does not' % literal)
            checked += 1
        self.assertGreaterEqual(checked, 10)
        self.assertIn('listOf(1850, 2100, 0, 1920, 1780, 2040)', self.source)
        self.assertIn("['Eggs and toast',380]", PROTOTYPE)
        self.assertIn('HealthMeal("meal-1", "Eggs and toast", 380), HealthMeal("meal-2", "Chicken rice bowl", 620)', self.source)
        self.assertIn('totalSoFar = 1000', self.source)  # 380 and 620
        self.assertIn('WorkoutType("Lower body", 5), WorkoutType("Cardio", 4), WorkoutType("Upper body", 1), WorkoutType("Yoga", 2)', self.source)
        self.assertIn('fullBar = 6', self.source)

    def test_a_call_passes_as_many_arguments_as_the_view_takes(self):
        for name, count in (('HealthTrainingContent', 7), ('HealthFoodContent', 5)):
            head = re.search(r'internal fun %s\((.*?)\n\) \{' % name, read(CONTENT), re.S).group(1)
            self.assertEqual(len(re.findall(r'^\s+\w+: ', head, re.M)), count, name)
            calls = re.findall(r'^    %s\((.*)\)$' % name, self.source, re.M)
            self.assertEqual(len(calls), 2, name)
            for arguments in calls:
                flat = re.sub(r'\{[^{}]*\}', 'tap', arguments)
                while re.search(r'\([^()]*\)', flat):
                    flat = re.sub(r'\([^()]*\)', '', flat)
                self.assertEqual(len(flat.split(',')), count, '%s(%s)' % (name, arguments))


class TheLimits(unittest.TestCase):
    def test_the_files_are_drafts_in_the_app_package_with_balanced_brackets(self):
        for name in NEW_MAIN:
            text = read(name)
            self.assertEqual(text.splitlines()[0], 'package com.m57.hermescontrol.ui.shell', name)
            self.assertIn('not compiled', text, name)
            self.assertTrue(text.endswith('\n'), name)
            self.assertTrue(balanced(strip(text)), name)
        test = read('HealthMoreRulesTest.kt', TEST)
        self.assertIn('not compiled or run', test)
        self.assertTrue(balanced(strip(test)))

    def test_personal_side_only_no_network_and_nothing_books(self):
        for name in NEW_MAIN:
            text = read(name)
            code = strip(text)
            for word in ('PUNCH', 'WORK', 'AgentRoute', 'V83ShellMode'):
                self.assertNotIn(word, code, '%s names %s' % (name, word))
            self.assertNotIn('Punch', ' '.join(literals(text)), name)
            low = '\n'.join(l for l in text.lower().splitlines() if not l.lstrip().startswith(('//', '/*', '*')))
            for word in ('retrofit', 'okhttp', 'http://', 'https://', 'scopedpersonaltasksservice', 'api/plugins',
                         'intent(', 'workmanager', 'viewmodel', 'launchedeffect'):
                self.assertNotIn(word, low, '%s mentions %s' % (name, word))
        for name in (CONTENT, RULES):
            self.assertIn('Personal side only', read(name), name)
        for label in re.findall(r'Deals(?:Fill|Line|Plain)Button\("([^"]*)"', read(CONTENT)) + re.findall(r'CardHead\("[^"]*", "([^"]*)"', read(CONTENT)):
            self.assertIsNone(re.match(r'(book|buy|pay|send|trade|order|sell|confirm|sign up)\b', label.lower()), label)
        self.assertEqual(re.findall(r'CardHead\("[^"]*", "([^"]*)"', read(CONTENT)), ['Log workout', 'Log meal'])

    def test_the_rules_are_pure_and_each_is_called_by_its_test(self):
        text = read(RULES)
        self.assertEqual(re.findall(r'^import (\S+)', text, re.M), [])
        code = strip(text)
        for word in ('@Composable', 'suspend ', '.now(', 'System.'):
            self.assertNotIn(word, code)
        test = read('HealthMoreRulesTest.kt', TEST)
        names = re.findall(r'^internal fun (\w+)\(', code, re.M)
        self.assertEqual(len(names), 7)
        for name in names:
            self.assertRegex(test, r'\b%s\(' % name)
        titles = re.findall(r'@Test fun `([^`]+)`\(\)', test)
        self.assertEqual(len(titles), test.count('@Test'))
        self.assertGreaterEqual(len(titles), 6)
        for title in titles:
            self.assertIsNone(re.search(r"[.;:/<>\[\]\\']", title), title)
        for word in set(re.findall(r'\bassert\w+', test)):
            self.assertIn('import org.junit.Assert.%s' % word, test)

    def test_the_expected_numbers_in_the_kotlin_test_are_right(self):
        """The Kotlin test cannot be run here, so its sums are worked again."""
        test = read('HealthMoreRulesTest.kt', TEST)
        self.assertIn('assertEquals(70f, calorieBarHeight(2100)!!', test)
        self.assertEqual(2100 / 30, 70)
        self.assertIn('assertEquals(72f, calorieBarHeight(3000)!!', test)
        self.assertEqual(min(3000 / 30, 72), 72)
        self.assertEqual('{:,}'.format(1000), '1,000')
        self.assertIn('"About 1,000 cal logged so far. Unlogged meals aren’t counted.", caloriesSoFarLine(1000)', test)
        self.assertEqual(380 + 620, 1000)

    def test_every_compose_name_the_files_use_is_imported(self):
        for name in (CONTENT, PREVIEWS, 'HealthTodayContent.kt'):
            text = read(name)
            imports = set(re.findall(r'^import (.+)$', text, re.M))
            code = '\n'.join(l for l in strip(text).splitlines() if not l.startswith('import '))
            for word, needed in MORE.items():
                if re.search(r'(?<![\w.])%s\b' % word, code):
                    self.assertIn(needed, imports, '%s uses %s' % (name, word))
            for word, needed in MORE_DOT.items():
                if re.search(r'(?<!size)\.%s\(' % word, code):
                    self.assertIn(needed, imports, '%s uses .%s' % (name, word))
            if re.search(r'\w\.dp\b', code):
                self.assertIn('androidx.compose.ui.unit.dp', imports, name)
            for line in imports:
                short = line.split(' as ')[-1].split('.')[-1]
                self.assertRegex(code, r'\b%s\b' % short, '%s imports %s and never uses it' % (name, line))


class TheNotes(unittest.TestCase):
    def test_the_notes_say_what_these_views_are_and_are_not(self):
        readme = (HERE / 'android' / 'README.md').read_text(encoding='utf-8')
        section = readme.split('## Health, Training and Food views')[1].split('\n## ')[0]
        for name in NEW_MAIN + ('HealthMoreRulesTest.kt',):
            self.assertIn('`%s`' % name, section, name)
        for word in ('not compiled', 'no reference picture', 'onChooseView'):
            self.assertIn(word, section, word)
        guesses = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        section = guesses.split('## Android, Health Training and Food views')[1].split('\n## ')[0]
        for word in ('not compiled', 'No module', 'dashed', '72'):
            self.assertIn(word, section, word)

    def test_the_queue_line_keeps_the_status_words(self):
        queue = (HERE / 'BUILD_QUEUE.md').read_text(encoding='utf-8')
        line = next(l for l in queue.splitlines() if 'Kotlin match pass, Health, Training and Food views' in l)
        self.assertNotRegex(line.split('(added by the personal pass')[1], r'\b(done|working)\b')
        if line.startswith('- [x]'):
            self.assertIn('not compiled', line)
            self.assertIn('written and logic-tested', line)


if __name__ == '__main__':
    unittest.main()
