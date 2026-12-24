"""Reading checks for the Kotlin match pass on the personal pages (Dec 24): Health (the Today
view), Investment check, Money with points and perks, and the daily habits.

The Kotlin is not compiled here, so nothing below can say that a screen builds or how it looks on
a phone. What these checks can say: the words on each page are the prototype's, in its order; every
colour and size is a design token that exists; the numbers the drawings use are the prototype's;
Taylor's decisions are followed where they differ from the prototype; every picture has a preview
with the prototype's made-up data; and the pages are Caesar's alone and nothing on them buys,
books or trades.
"""
import re
import unittest
from pathlib import Path

from test_android_sources import MAIN, TEST, balanced, strip
from test_match_companies_deals import NEEDS_IMPORT, NEEDS_IMPORT_AFTER_DOT, PROTOTYPE, literals, plain_parts, read

HERE = Path(__file__).resolve().parent
SCREENS_DIR = HERE / 'design' / 'screens'
TOKENS = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')

RULES = 'PersonalPagesRules.kt'
PREVIEWS = 'PersonalPreviews.kt'
CONTENT = ('HealthTodayContent.kt', 'MoneyContent.kt', 'InvestmentCheckContent.kt', 'DailyHabitsContent.kt')
NEW_MAIN = CONTENT + (RULES, PREVIEWS)

# Words a page shows that the prototype does not, each for a reason.
NOT_IN_PROTOTYPE = {
    # The app's own pattern for a reply it cannot use.
    'Health is unavailable right now.', 'Money is unavailable right now.',
    'The investment check is unavailable right now.', 'Habits are unavailable right now.',
    # daily_habits.py's own words for a habit or a count that could not be read.
    'Not known right now',
}

# (picture, Kotlin file, where the markup starts, where it ends, the words in the prototype's order).
# A word marked * is on a card the prototype builds once and places on several pages.
SCREENS = (
    ('35-health.png', 'HealthTodayContent.kt', "if(x.id==='health'){", "if(x.id==='money'){",
     ('Today', 'Training', 'Food', '*Caesar', '*View class', '*Not today', 'Recovery this week',
      'Compared with your usual', 'Tonight', 'Quick check-in', 'Optional. Three taps, and it never becomes overdue.',
      'No', 'Yes')),
    ('37-money-points-and-perks.png', 'MoneyContent.kt', 'const perks=', 'const rhythm=',
     ('Points and perks', 'Use before they’re gone', 'Marked as used', 'I used it', 'Balances',
      'From what you tell Caesar or a screenshot, with the date. Card benefits are checked on the card’s own site.',
      'See how Caesar would use these on a trip')),
    ('37-money-points-and-perks.png', 'MoneyContent.kt', "if(x.id==='money'){", None,
     ('A later idea. Every connection would be read-only and need your OK.', 'Everything together',
      'How this would stay private', 'Each account sits in its own locked space on your Mac. A program there adds things up.',
      'Caesar’s AI model gets only a short summary, such as “dining is up this month”, never account numbers or '
      'transactions. Company stock is shown but never gets a trade idea.', 'Spending this month')),
    ('36-investment-check.png', 'InvestmentCheckContent.kt', "if(x.id==='mix')", "if(x.id==='vault')",
     ('Next, once accounts are connected, Caesar shows two or three mixes and what each gives up. You choose.',
      'Caesar has six questions about what you want. Speak or type your answers.',
      'Everything you own, against a sample plan', 'The white line is a made-up target.', 'What stands out',
      'Ask Caesar', 'No comparison is shown until you have your own plan.', 'New on Fundstrat’s list this month',
      'You own these, no longer on the list', 'Leaving a list isn’t a reason to sell by itself.')),
    ('40-act-daily.png', 'DailyHabitsContent.kt', 'const habits=', 'const V={', ('Workouts', 'Log')),
)

RULE_WORDS = ('Done', 'Today', ' this week', ' end soon', 'Your goals are saved', 'You don’t have a plan yet',
              'Change my answers', 'Answer Caesar’s questions', 'In Act', 'Review later', 'Normal', 'Watch',
              '%, plan ', 'Investments, ')

# Preview values that are not in the prototype letter for letter: its own sentence with the time filled in.
PREVIEW_OWN_WORDS = {'Lights out by 10:30 PM for a 6:30 wake-up.', 'Lights out by 9:45 PM for a 6:30 wake-up.'}

MORE_IMPORTS = dict(NEEDS_IMPORT, **{
    'BoxWithConstraints': 'androidx.compose.foundation.layout.BoxWithConstraints',
    'Size': 'androidx.compose.ui.geometry.Size', 'Stroke': 'androidx.compose.ui.graphics.drawscope.Stroke',
    'TreehouseTokens': 'com.m57.hermescontrol.theme.TreehouseTokens',
})
MORE_AFTER_DOT = dict(NEEDS_IMPORT_AFTER_DOT, **{
    'aspectRatio': 'androidx.compose.foundation.layout.aspectRatio', 'fillMaxSize': 'androidx.compose.foundation.layout.fillMaxSize',
    'offset': 'androidx.compose.foundation.layout.offset', 'width': 'androidx.compose.foundation.layout.width',
    'widthIn': 'androidx.compose.foundation.layout.widthIn',
})


def token_names():
    """{'Colors': {'page', ...}, 'Type': {...}, ...} as TreehouseTokens.kt declares them."""
    groups = {}
    for group, body in re.findall(r'^    object (\w+) \{\n(.*?)^    \}', TOKENS, re.S | re.M):
        groups[group] = set(re.findall(r'^\s+(?:const )?val (\w+) = ', body, re.M))
    return groups


class TheWords(unittest.TestCase):
    def test_each_page_shows_the_prototype_words_in_the_prototype_order(self):
        for picture, kotlin, start, end, words in SCREENS:
            self.assertTrue((SCREENS_DIR / picture).is_file(), picture)
            a = PROTOTYPE.index(start)
            markup = PROTOTYPE[a:PROTOTYPE.index(end, a) if end else a + 2500]
            source = read(kotlin)
            at_markup = at_source = -1
            for word in words:
                shared, word = word.startswith('*'), word.lstrip('*')
                self.assertIn(word, PROTOTYPE if shared else markup, '%s: the prototype does not say "%s" here' % (picture, word))
                if not shared:
                    at_markup = markup.find(word, max(at_markup, 0))
                    self.assertGreaterEqual(at_markup, 0, '%s: "%s" is out of order in the prototype' % (picture, word))
                at_source = source.find('"%s"' % word, max(at_source, 0))
                self.assertGreaterEqual(at_source, 0, '%s: "%s" is missing or out of order' % (kotlin, word))

    def test_the_rules_hand_over_the_prototype_wording(self):
        source = read(RULES)
        for word in RULE_WORDS:
            self.assertIn(word, source, word)
            self.assertIn(word, PROTOTYPE, 'the prototype does not say "%s"' % word)

    def test_a_page_shows_no_words_the_prototype_does_not(self):
        seen = set()
        for name in CONTENT + (RULES,):
            for literal in literals(read(name)):
                if literal in NOT_IN_PROTOTYPE:
                    seen.add(literal)
                    continue
                if re.fullmatch(r'[a-z]+', literal):
                    continue  # a value from a reply ("normal", "watch"), not a word on the page
                for part in plain_parts(literal):
                    text = part.strip(' ·:,')
                    if len(text) < 3 or not re.search(r'[A-Za-z]{3}', text):
                        continue
                    self.assertIn(text, PROTOTYPE, '%s shows "%s", which the prototype does not' % (name, part))
        self.assertEqual(seen, NOT_IN_PROTOTYPE, 'a listed exception is no longer used')


class TheLook(unittest.TestCase):
    def test_no_colour_or_size_is_written_on_a_page(self):
        """Every colour, text style and size comes from TreehouseTokens or from the pieces in DealsLook.kt."""
        for name in CONTENT:
            code = strip(read(name))
            for word in ('MaterialTheme', 'CommandCard', 'Color(', 'Color.', 'fontSize'):
                self.assertNotIn(word, code, '%s uses %s' % (name, word))
            self.assertIsNone(re.search(r'\d\s*\.(dp|sp)\b', code), '%s writes a size of its own' % name)

    def test_every_token_a_page_uses_exists(self):
        groups = token_names()
        self.assertEqual(set(groups), {'Colors', 'Type', 'Radius', 'Space', 'Sizes'})
        used = 0
        for name in CONTENT:
            for group, token in re.findall(r'TreehouseTokens\.(\w+)\.(\w+)', strip(read(name))):
                self.assertIn(group, groups, name)
                self.assertIn(token, groups[group], '%s uses TreehouseTokens.%s.%s' % (name, group, token))
                used += 1
        self.assertGreater(used, 80)
        self.assertNotIn('nope', groups['Colors'])

    def test_every_piece_a_page_borrows_exists(self):
        look = read('DealsLook.kt')
        declared = set(re.findall(r'^internal fun (Deals\w+)\(', look, re.M))
        mine = set()
        for name in CONTENT + (PREVIEWS,):
            mine |= set(re.findall(r'^(?:internal|private) fun (\w+)\(', read(name), re.M))
        rules = set(re.findall(r'^internal fun (\w+)\(', read(RULES), re.M))
        for name in CONTENT + (PREVIEWS,):
            code = strip(read(name))
            for used in set(re.findall(r'\b(Deals[A-Z]\w+)\(', code)):
                self.assertIn(used, declared, '%s calls %s' % (name, used))
            for used in set(re.findall(r'(?<![.\w])([a-z]\w+)\(', code)) & (rules | {'nothingElse'}):
                self.assertIn(used, rules)
            for used in set(re.findall(r'(?<![.\w])((?:Personal|Health|Points|Daily|Money|Investment)[A-Z]\w+)\(', code)):
                if not re.search(r'(?:data|enum) class %s\(' % used, '\n'.join(read(n) for n in CONTENT)):
                    self.assertIn(used, mine, '%s calls %s' % (name, used))

    def test_the_drawings_use_the_prototype_numbers(self):
        rules = read(RULES)
        # The week chart: seven points 50 apart from 18, in a box 336 by 148, with 118 less the number.
        self.assertIn("X=i=>18+i*50", PROTOTYPE)
        self.assertIn("Y=v=>118-v", PROTOTYPE)
        self.assertIn('viewBox="0 0 336 148"', PROTOTYPE)
        self.assertIn('(18 + index.coerceIn(0, 6) * 50) / 336f', rules)
        self.assertIn('(118 - recovery.coerceIn(0, 100)) / 148f', rules)
        # Its colours: red under 40, gold under 67, green from there.
        self.assertIn("v<40?'var(--red)':v<67?'var(--gold)':'var(--green)'", PROTOTYPE)
        self.assertIn('recovery < 40 -> HealthBand.LOW', rules)
        self.assertIn('recovery < 67 -> HealthBand.MID', rules)
        # The rings: sleep in work blue, load in gold, a circle of 42 in a box of 100 with a line of 8.
        self.assertIn("'Sleep','var(--work)'", PROTOTYPE)
        self.assertIn("'Recent load','var(--gold)'", PROTOTYPE)
        self.assertIn('r="42"', PROTOTYPE)
        self.assertIn('stroke-width:8', PROTOTYPE)
        health = read('HealthTodayContent.kt')
        self.assertIn('HealthRingKind.SLEEP -> TreehouseTokens.Colors.work', health)
        self.assertIn('HealthRingKind.LOAD -> TreehouseTokens.Colors.gold', health)
        self.assertEqual(health.count('size.width * 0.08f'), 2)
        # A share stands out at five points from the plan, and the plan's marker is the pale line.
        self.assertIn('Math.abs(m[1]-m[2])>=5', PROTOTYPE)
        self.assertIn('>= 5', rules)
        self.assertIn('.mx b{position:absolute;top:-4px;width:3px;height:18px;background:var(--ink)', PROTOTYPE)
        mix = read('InvestmentCheckContent.kt')
        for token in ('Sizes.markerWidth', 'Sizes.iconCheck', 'Colors.ink', 'Sizes.meterHeight', 'Colors.personal', 'y = -TreehouseTokens.Space.s4'):
            self.assertIn(token, mix, token)
        # The bar rows: a name 104 wide, the bar, a figure 62 wide.
        self.assertIn('.hb{display:grid;grid-template-columns:104px 1fr 62px;gap:10px', PROTOTYPE)
        self.assertIn('val ringMax = 104.dp', TOKENS)
        self.assertIn('val stageCell = 62.dp', TOKENS)
        money = read('MoneyContent.kt')
        for token in ('Sizes.ringMax', 'Sizes.stageCell', 'Space.s10', 'Space.s7', 'Sizes.barHeight', 'Type.bigNumber'):
            self.assertIn(token, money, token)

    def test_the_page_labels_are_in_the_personal_colour(self):
        health = read('HealthTodayContent.kt')
        self.assertEqual(health.count('color = TreehouseTokens.Colors.personal'), 2)
        for name in CONTENT:
            self.assertNotIn('DealsPageHead(', read(name), name)  # that head is drawn in the work colour
            self.assertNotIn('DealsLabel(', read(name), name)


class TheDecisions(unittest.TestCase):
    def test_a_points_balance_shows_no_value_without_taylors_rate(self):
        """Taylor, Dec 24: the balance only. The prototype's "About $1,260 toward travel" is out of date."""
        previews = read(PREVIEWS)
        balances = re.findall(r'PointsBalance\(([^)]*)\)', previews)
        self.assertEqual(len(balances), 3)
        for balance in balances:
            self.assertTrue(balance.endswith(', null'), balance)
        for name in NEW_MAIN:
            for word in ('toward travel', 'free nights', 'round trip in the US'):
                self.assertNotIn(word, read(name), name)
        self.assertIn('About $1,260 toward travel', PROTOTYPE)
        self.assertNotIn('Made-up numbers', read('MoneyContent.kt'))

    def test_the_class_card_only_opens_the_class(self):
        """The queue: "View class" only, never book. No yoga-times button and nothing that confirms."""
        for name in NEW_MAIN:
            text = read(name)
            for word in ('See yoga times', 'Confirm this class', 'cls'):
                self.assertNotIn(word, text, name)
        health = read('HealthTodayContent.kt')
        self.assertIn('DealsFillButton("View class", onViewClass)', health)
        self.assertIn('if (nudge.canView)', health)
        self.assertEqual(literals(health).count('View class'), 1)

    def test_steps_and_the_prototype_only_button_are_left_out(self):
        for name in NEW_MAIN:
            self.assertNotIn('Steps so far', read(name), name)
            self.assertNotIn('Preview: ', ' '.join(literals(read(name))), name)
        self.assertIn('Steps so far', PROTOTYPE)

    def test_no_comparison_without_his_own_plan(self):
        check = read('InvestmentCheckContent.kt')
        self.assertIn('if (page.hasPlan && page.mix.isNotEmpty()) {', check)
        guarded = check.split('if (page.hasPlan && page.mix.isNotEmpty()) {')[1].split('} else {')[0]
        self.assertIn('"Everything you own, against a sample plan"', guarded)
        self.assertIn('"What stands out"', guarded)
        self.assertEqual(check.count('MixBar(row.have, row.plan)'), 1)

    def test_a_habit_that_was_not_read_cannot_be_ticked(self):
        habits = read('DailyHabitsContent.kt')
        self.assertIn('onClick = if (habit.done != null) ({ onTapHabit(habit.key) }) else null', habits)
        self.assertNotIn('streak', strip(habits).lower())


class ThePreviews(unittest.TestCase):
    def setUp(self):
        self.source = read(PREVIEWS)

    def test_every_picture_of_this_pass_has_a_preview(self):
        pictures = sorted({picture for picture, *_ in SCREENS})
        self.assertEqual(pictures, ['35-health.png', '36-investment-check.png', '37-money-points-and-perks.png', '40-act-daily.png'])
        for picture in pictures:
            self.assertIn('// design/screens/%s\n@Preview(name = "%s ' % (picture, picture[:2]), self.source, picture)
        previews = re.findall(r'@Preview\(name = "([^"]+)", widthDp = PHONE_WIDE\)\n@Composable\nprivate fun (\w+)\(\) \{', self.source)
        self.assertEqual(len(previews), self.source.count('@Preview'))
        self.assertEqual(len(previews), 7)
        self.assertIn('private const val PHONE_WIDE = 412', self.source)

    def test_the_preview_data_is_the_prototype_made_up_data(self):
        checked = 0
        for literal in literals(self.source):
            text = literal.replace('\\$', '$')
            if ' ' not in text or re.match(r'\d\d ', text) or text in PREVIEW_OWN_WORDS:
                continue
            self.assertIn(text, PROTOTYPE, 'the preview says "%s", which the prototype does not' % text)
            checked += 1
        self.assertGreater(checked, 60)
        # The numbers too: the week of recovery, the accounts and the mix.
        self.assertIn('R=[68,59,82,77,61,79,L?34:74]', PROTOTYPE)
        self.assertIn('listOf(68, 59, 82, 77, 61, 79, 74)', self.source)
        self.assertIn('listOf(68, 59, 82, 77, 61, 79, 34)', self.source)
        for name, amount in re.findall(r"\['([^']+)',(-?\d+)\]", PROTOTYPE.split('const ACCT=')[1].split(',SPEND=')[0]):
            self.assertIn('MoneyAccount("%s", %s)' % (name, amount), self.source)
        for name, have, plan in re.findall(r"\['([^']+)',(\d+),(\d+)\]", PROTOTYPE.split('const MIX=')[1].split(';')[0]):
            self.assertIn('MixRow("%s", %s, %s)' % (name, have, plan), self.source)

    def test_the_preview_sums_are_right(self):
        accounts = [int(n) for n in re.findall(r'MoneyAccount\("[^"]+", (-?\d+)\)', self.source)]
        self.assertEqual(sum(accounts), int(re.search(r'total = (\d+)', self.source).group(1)))
        shares = re.findall(r'MoneyShare\("[^"]+", (\d+), (\d+), "(\d+)%"\)', self.source)
        self.assertEqual(len(shares), 4)
        total = int(re.search(r'investmentsTotal = (\d+)', self.source).group(1))
        self.assertEqual(sum(int(part) for part, _, _ in shares), total)
        for part, of, shown in shares:
            self.assertEqual(int(of), total)
            self.assertEqual(int(shown), (int(part) * 100 + total // 2) // total)

    def test_a_call_passes_as_many_arguments_as_the_page_takes(self):
        takes = {'HealthTodayContent': ('HealthTodayContent.kt', 6), 'MoneyContent': ('MoneyContent.kt', 4),
                 'InvestmentCheckContent': ('InvestmentCheckContent.kt', 6), 'DailyHabitsRows': ('DailyHabitsContent.kt', 4)}
        calls = 0
        for name, (kotlin, count) in takes.items():
            text = read(kotlin)
            head = re.search(r'internal fun %s\((.*?)\) \{' % name, text, re.S).group(1)
            self.assertEqual(len(re.findall(r'\b\w+: ', re.sub(r'\([^()]*\)', '', head))), count, name)
            for arguments in re.findall(r'\b%s\((.*?)\)(?: \}|$)' % name, self.source, re.M):
                given = len(re.sub(r'\{[^{}]*\}', 'tap', arguments).split(','))
                self.assertEqual(given, count, '%s(%s)' % (name, arguments))
                calls += 1
        self.assertEqual(calls, 7)


class TheLimits(unittest.TestCase):
    def test_the_new_files_are_drafts_in_the_app_package_with_balanced_brackets(self):
        for name in NEW_MAIN:
            text = read(name)
            self.assertEqual(text.splitlines()[0], 'package com.m57.hermescontrol.ui.shell', name)
            self.assertIn('not compiled', text, name)
            self.assertTrue(text.endswith('\n'), name)
            self.assertTrue(balanced(strip(text)), name)
        test = read('PersonalPagesRulesTest.kt', TEST)
        self.assertIn('not compiled or run', test)
        self.assertTrue(balanced(strip(test)))

    def test_personal_side_only_and_no_network(self):
        for name in NEW_MAIN:
            text = read(name)
            code = strip(text)
            for word in ('PUNCH', 'WORK', 'AgentRoute', 'V83ShellMode'):
                self.assertNotIn(word, code, '%s names %s' % (name, word))
            self.assertNotIn('Punch', ' '.join(literals(text)), name)
            low = '\n'.join(l for l in text.lower().splitlines() if not l.lstrip().startswith(('//', '/*', '*')))
            for word in ('retrofit', 'okhttp', 'http://', 'https://', 'scopedpersonaltasksservice', 'scopedpunchservice',
                         'api/plugins', 'intent(', 'workmanager', 'viewmodel', 'launchedeffect'):
                self.assertNotIn(word, low, '%s mentions %s' % (name, word))
            if name != PREVIEWS:
                self.assertIn('Personal side only', text, name)

    def test_nothing_buys_books_trades_or_shows_an_account_number(self):
        for name in CONTENT:
            text = read(name)
            for label in re.findall(r'Deals(?:Fill|Line|Plain)Button\("([^"]*)"', text):
                self.assertIsNone(re.match(r'(book|buy|pay|send|trade|order|sell|confirm|sign up)\b', label.lower()), '%s: %s' % (name, label))
            code = strip(text).lower()
            for word in ('accountnumber', 'routing', 'password', 'transaction'):
                self.assertNotIn(word, code, '%s has a field for %s' % (name, word))
        self.assertIsNotNone(re.match(r'(book|buy|pay|send|trade|order|sell|confirm|sign up)\b', 'sell some'))

    def test_the_rules_are_pure_and_each_is_called_by_its_test(self):
        text = read(RULES)
        self.assertEqual(re.findall(r'^import (\S+)', text, re.M), [])
        code = strip(text)
        for word in ('@Composable', 'suspend ', '.now(', 'System.'):
            self.assertNotIn(word, code)
        test = read('PersonalPagesRulesTest.kt', TEST)
        names = re.findall(r'^internal fun (\w+)\(', code, re.M)
        self.assertEqual(len(names), 17)
        for name in names:
            self.assertRegex(test, r'\b%s\(' % name)
        titles = re.findall(r'@Test fun `([^`]+)`\(\)', test)
        self.assertEqual(len(titles), test.count('@Test'))
        self.assertGreaterEqual(len(titles), 11)
        self.assertEqual(len(titles), len(set(titles)))
        for title in titles:
            self.assertIsNone(re.search(r"[.;:/<>\[\]\\']", title), title)
        for word in set(re.findall(r'\bassert\w+', test)):
            self.assertIn('import org.junit.Assert.%s' % word, test)

    def test_every_compose_name_a_file_uses_is_imported(self):
        for name in CONTENT + (PREVIEWS,):
            text = read(name)
            imports = set(re.findall(r'^import (.+)$', text, re.M))
            code = '\n'.join(l for l in strip(text).splitlines() if not l.startswith('import '))
            for word, needed in MORE_IMPORTS.items():
                if re.search(r'(?<![\w.])%s\b' % word, code):
                    self.assertIn(needed, imports, '%s uses %s' % (name, word))
            for word, needed in MORE_AFTER_DOT.items():
                if re.search(r'(?<!size)\.%s\(' % word, code):
                    self.assertIn(needed, imports, '%s uses .%s' % (name, word))
            for line in imports:
                short = line.split(' as ')[-1].split('.')[-1]
                self.assertRegex(code, r'\b%s\b' % short, '%s imports %s and never uses it' % (name, line))


class TheNotes(unittest.TestCase):
    def test_the_notes_say_what_this_pass_is_and_is_not(self):
        readme = (HERE / 'android' / 'README.md').read_text(encoding='utf-8')
        section = readme.split('## Match pass, personal')[1].split('\n## ')[0]
        for name in NEW_MAIN + ('PersonalPagesRulesTest.kt',):
            self.assertIn('`%s`' % name, section, name)
        for word in ('not compiled', 'Training', 'Food'):
            self.assertIn(word, section, word)
        guesses = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        section = guesses.split('## Android match pass, personal')[1].split('\n## ')[0]
        for word in ('not compiled', 'TreehouseTokens', 'BoxWithConstraints', 'health storage', 'rate'):
            self.assertIn(word, section, word)
        notes = (HERE / 'design' / 'NOTES.md').read_text(encoding='utf-8')
        self.assertIn('## Match pass, personal', notes)

    def test_the_queue_keeps_the_status_words_and_what_is_left(self):
        queue = (HERE / 'BUILD_QUEUE.md').read_text(encoding='utf-8')
        line = next(l for l in queue.splitlines() if 'Kotlin match pass, personal:' in l)
        self.assertNotRegex(line, r'\b(done|working)\b')
        if line.startswith('- [x]'):
            self.assertIn('not compiled', line)
            self.assertIn('written and logic-tested', line)
            self.assertIn('Health, Training and Food views', queue)


if __name__ == '__main__':
    unittest.main()
