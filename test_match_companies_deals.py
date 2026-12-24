"""Reading checks for the Kotlin match pass on the companies and deals screens (Dec 24):
funded company with "Best way in", investor page, Pipeline, Portfolio, deal page, a client with
two open items, colleague pages and Prospects.

The Kotlin is not compiled here, so nothing below can say that a screen builds or how it looks on
a phone. What these checks can say: every size and colour the screens use is the one in the
prototype's own styles; the words on each screen are the prototype's words, in the prototype's
order; every reference picture has a preview that uses the prototype's made-up data; and the hard
limits still hold (nothing reads the network, nothing sends, nothing names the personal side).
"""
import html
import re
import unittest
from pathlib import Path

from test_android_sources import MAIN, TEST, balanced, strip

HERE = Path(__file__).resolve().parent
PROTOTYPE = html.unescape((HERE / 'design' / 'prototype.html').read_text(encoding='utf-8'))
SCREENS_DIR = HERE / 'design' / 'screens'

LOOK = 'DealsLook.kt'
PREVIEWS = 'CompaniesDealsPreviews.kt'
RULES = 'CompanyPagesRules.kt'
# The screens of this pass. Four were first drafts brought into line; four are new.
CONTENT = ('BestWayInContent.kt', 'PipelinePortfolioContent.kt', 'DealPageContent.kt', 'ColleaguePageContent.kt',
           'FundedCompanyContent.kt', 'InvestorPageContent.kt', 'ClientPageContent.kt', 'ProspectsContent.kt')
NEW_MAIN = (LOOK, PREVIEWS, RULES, 'FundedCompanyContent.kt', 'InvestorPageContent.kt', 'ClientPageContent.kt',
            'ProspectsContent.kt')

# Words a screen shows that the prototype does not, each for a reason written beside it.
NOT_IN_PROTOTYPE = {
    # The app's own pattern for a reply it cannot trust (android/README.md, "A reply is used only if").
    'Pipeline is unavailable right now.', 'Portfolio is unavailable right now.', 'This deal is unavailable right now.',
    'This colleague’s page is unavailable right now.', 'This company is unavailable right now.',
    'This investor is unavailable right now.', 'This client is unavailable right now.',
    'Prospects are unavailable right now.',
    # Asking before a deal moves or leaves: the rule in BUILD_QUEUE.md. The prototype moves at once with Undo.
    'Move it', 'Cancel',
    # A colleague with no company on the firm's list, and a round with no name: states the prototype never reaches.
    'None on the firm’s list.', 'Funding',
}

# For each screen: the picture, the Kotlin file, where its markup starts and ends in the prototype,
# and the words it must show, in the order the prototype shows them. A word marked * is on a card the
# prototype builds once and places on several pages, so it is looked for in the whole prototype.
SCREENS = (
    ('07-funded-company-best-way-in.png', 'FundedCompanyContent.kt', "if(k==='co'){", "if(k==='firm'){",
     ('Remove', 'Add to Prospects', 'Draft outreach', 'Add to tasks', 'What you’ve logged', 'Logged today',
      'What we already know', 'Your records as of ', 'In the news', 'Ask Punch about them', 'Tell Punch something')),
    ('07-funded-company-best-way-in.png', 'BestWayInContent.kt', 'const paths=i=>', 'const PROJ=', ('Best way in',)),
    ('29-investor-page.png', 'InvestorPageContent.kt', "if(k==='firm'){", 'const p=PPL[i]',
     ('Investor', 'Who you know there', 'No one yet.', 'Ask Punch for a way in', 'In our portfolio',
      'Colleagues who know them', 'Recent deals')),
    ('25-pipeline.png', 'PipelinePortfolioContent.kt', 'const F=K.filter(', "if(x.id==='cal')",
     ('Where everything is', 'Show all', 'No deals at this stage.', 'Your Trello pipeline board would stay in step with this.')),
    ('26-portfolio.png', 'PipelinePortfolioContent.kt', "if(S.dv==='port'){", 'const F=K.filter(',
     ('Your move', 'All caught up', 'Quarterly calls and investor check-ins come up by themselves when they’re due.',
      'Colleagues’ companies', 'From the firm’s portfolio list. You only hear about big changes at these.')),
    ('10-deal-page.png', 'DealPageContent.kt', "if(k==='deal'){", "if(k==='mate'){",
     ('Tell Punch what happened', 'Move to ', 'Stage', '*What you’ve touched on', 'People', 'Their investor',
      'Existing client. See the whole relationship', 'We passed')),
    ('28-colleague-page.png', 'ColleaguePageContent.kt', "if(k==='mate'){", "if(k==='port'){",
     ('Draft a note', 'Tell Punch something', 'Your notes')),
    ('09-client-with-two-open-items.png', 'ClientPageContent.kt', 'const OD=DK()', "if(k==='trip'){",
     ('Tell Punch what happened', 'Record a call', '*Also open with this client', 'Keeping in touch', 'Investor',
      'See who you know there', '*In the news', '*What you’ve touched on')),
    ('27-colleague-company.png', 'ClientPageContent.kt', 'if(m)return bk+', 'const OD=DK()',
     ('Not your client', '*In the news', 'Investor', 'See who you know there', 'From the firm’s portfolio list.')),
    ('30-prospects.png', 'ProspectsContent.kt', "if(x.id==='pros')", "if(x.id==='vault')",
     ('Prospects', 'All fundings', 'In Prospects',
      'Every round and new fund is recorded here, even outside your area. Only good fits become Prospects.',
      'Nothing here yet.',
      'Punch adds West Coast companies from pre-seed to Series D by himself. You can remove any of them.')),
)

# Wording the rules files hand to these screens, each as the prototype has it.
RULE_WORDS = {
    'CompanyPagesRules.kt': ('Added to Prospects by Punch', 'In Prospects', 'Added by Punch', 'Added by you', 'Led by ',
                             'In your pipeline', 'Move to pipeline', 'Led the round', 'Also invested', 'Yours',
                             'Your move', 'Nothing due', 'Managed by '),
    'BestWayInRules.kt': ('Confirmed', 'Possible', 'No known way in yet.', 'Draft a message', 'led the round',
                          'also invested', ' knows people at ', ' for an intro', ' if there’s a connection', 'Open '),
    'PipelinePortfolioRules.kt': ('Your move', 'Waiting on them', 'Stalled', 'Done', 'Pipeline, ', 'Portfolio, ',
                                  'Intro call', 'Diligence list sent', 'Data room review', 'Investor call',
                                  'Term sheet out', 'Underwriting and loan docs', 'Closed', 'Invest.', 'Terms', 'Docs'),
    'DealPageRules.kt': (' · now', 'Not stalled anymore', 'Mark as stalled'),
    'ColleaguePageRules.kt': ('Colleague · ', '’s companies', 'Investors ', 'None noted yet.', 'No notes yet.'),
}

# Made-up preview values that are not in the prototype: ids aside, only these.
PREVIEW_OWN_WORDS = {'Add more by telling Punch, such as “Dana knows the partners at Longshore.”',  # the prototype's line, name filled in
                     'Your records', 'Your note', 'Firm portfolio list', 'Met the founder at a dinner.',
                     'Dana Whitfield · Boston', 'Raj Mehta · Seattle'}

# Compose and Kotlin names these files use, and the import each one needs.
NEEDS_IMPORT = {
    'Column': 'androidx.compose.foundation.layout.Column', 'Row': 'androidx.compose.foundation.layout.Row',
    'Box': 'androidx.compose.foundation.layout.Box', 'FlowRow': 'androidx.compose.foundation.layout.FlowRow',
    'Arrangement': 'androidx.compose.foundation.layout.Arrangement', 'Alignment': 'androidx.compose.ui.Alignment',
    'Modifier': 'androidx.compose.ui.Modifier', 'Text': 'androidx.compose.material3.Text',
    'Composable': 'androidx.compose.runtime.Composable', 'Color': 'androidx.compose.ui.graphics.Color',
    'FontWeight': 'androidx.compose.ui.text.font.FontWeight', 'TextAlign': 'androidx.compose.ui.text.style.TextAlign',
    'RoundedCornerShape': 'androidx.compose.foundation.shape.RoundedCornerShape',
    'CircleShape': 'androidx.compose.foundation.shape.CircleShape', 'Canvas': 'androidx.compose.foundation.Canvas',
    'Offset': 'androidx.compose.ui.geometry.Offset', 'StrokeCap': 'androidx.compose.ui.graphics.StrokeCap',
    'BorderStroke': 'androidx.compose.foundation.BorderStroke', 'PaddingValues': 'androidx.compose.foundation.layout.PaddingValues',
    'ButtonDefaults': 'androidx.compose.material3.ButtonDefaults', 'HorizontalDivider': 'androidx.compose.material3.HorizontalDivider',
    'ColumnScope': 'androidx.compose.foundation.layout.ColumnScope', 'RowScope': 'androidx.compose.foundation.layout.RowScope',
    'ExperimentalLayoutApi': 'androidx.compose.foundation.layout.ExperimentalLayoutApi',
    'Dp': 'androidx.compose.ui.unit.Dp', 'Preview': 'androidx.compose.ui.tooling.preview.Preview',
    'SpanStyle': 'androidx.compose.ui.text.SpanStyle', 'buildAnnotatedString': 'androidx.compose.ui.text.buildAnnotatedString',
    'withStyle': 'androidx.compose.ui.text.withStyle', 'mutableStateOf': 'androidx.compose.runtime.mutableStateOf',
    'remember': 'androidx.compose.runtime.remember', 'Button': 'com.m57.hermescontrol.ui.common.ExpressiveButton as Button',
    'TextButton': 'com.m57.hermescontrol.ui.common.ExpressiveTextButton as TextButton',
}
NEEDS_IMPORT_AFTER_DOT = {
    'dp': 'androidx.compose.ui.unit.dp', 'sp': 'androidx.compose.ui.unit.sp',
    'padding': 'androidx.compose.foundation.layout.padding', 'fillMaxWidth': 'androidx.compose.foundation.layout.fillMaxWidth',
    'heightIn': 'androidx.compose.foundation.layout.heightIn', 'height': 'androidx.compose.foundation.layout.height',
    'size': 'androidx.compose.foundation.layout.size', 'background': 'androidx.compose.foundation.background',
    'border': 'androidx.compose.foundation.border', 'clickable': 'androidx.compose.foundation.clickable',
    'clip': 'androidx.compose.ui.draw.clip',
}


def read(name, folder=MAIN):
    return (folder / name).read_text(encoding='utf-8')


def literals(text):
    """Every quoted piece of text in a Kotlin file, comments left out, ${...} kept as written."""
    text = re.sub(r'^\s*//.*$', '', text, flags=re.M)
    text = re.sub(r'\s//.*$', '', text, flags=re.M)
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return [m.group(1) for m in re.finditer(r'"((?:\\.|\$\{[^}]*\}|[^"\\])*)"', text)]


def plain_parts(literal):
    """The fixed words of a literal: split at each $name or ${...}, and \\$ read as a dollar sign."""
    literal = literal.replace('\\$', '\x00')
    parts = re.split(r'\$\{[^}]*\}|\$[A-Za-z_][\w.]*', literal)
    return [p.replace('\x00', '$') for p in parts]


def css_rules():
    rules = []
    for block in re.findall(r'<style>(.*?)</style>', PROTOTYPE, flags=re.S):
        for selectors, body in re.findall(r'([^{}]+)\{([^{}]*)\}', block):
            for selector in selectors.split(','):
                rules.append((selector.strip(), body))
    return rules


RULES_CSS = css_rules()
ROOT_VARS = dict(re.findall(r'--(\w+):(#[0-9a-fA-F]{3,8})', next(b for s, b in RULES_CSS if s == ':root')))


def six(colour):
    colour = colour.lstrip('#').lower()
    return ''.join(c * 2 for c in colour) if len(colour) == 3 else colour


def look_values():
    """(name, kind, number or colour, the css note) for each value in DealsLook that names its style."""
    found = []
    for name, value, note in re.findall(r'^\s*val (\w+) = (\S+) // css: (.+)$', read(LOOK), re.M):
        colour = re.fullmatch(r'Color\(0xFF([0-9A-Fa-f]{6})\)', value)
        size = re.fullmatch(r'([\d.]+)\.(dp|sp)', value)
        found.append((name, 'colour' if colour else 'size', colour.group(1).lower() if colour else float(size.group(1)), note))
    return found


class TheLook(unittest.TestCase):
    def test_every_colour_and_size_is_the_one_in_the_prototype_styles(self):
        values = look_values()
        self.assertGreaterEqual(len(values), 45)
        for name, kind, value, note in values:
            if note.startswith('--'):
                self.assertEqual(kind, 'colour', name)
                self.assertEqual(value, six(ROOT_VARS[note[2:]]), name)
                continue
            selector, declaration = note.rsplit(' ', 1) if ':' in note.rsplit(' ', 1)[1] else (None, None)
            if selector is None:  # "padding:14px 16px" and the like: the declaration has a space in it
                match = re.fullmatch(r'(.+?) ([\w-]+:.+)', note)
                selector, declaration = match.group(1), match.group(2)
            bodies = [body for s, body in RULES_CSS if s == selector]
            self.assertTrue(bodies, '%s: no style for "%s" in the prototype' % (name, selector))
            self.assertTrue(any(re.search(r'(^|;)%s($|[;/ ])' % re.escape(declaration), body) for body in bodies),
                            '%s: "%s" does not say %s' % (name, selector, declaration))
            written = declaration.split(':', 1)[1]
            if kind == 'colour':
                self.assertEqual(value, six(written), name)
            else:
                self.assertIn(value, [float(n) for n in re.findall(r'([\d.]+)px', written)], name)

    def test_the_greens_are_the_lighter_ones_taylor_chose(self):
        chosen = {'page': '17342a', 'card': '2e5142', 'line': '476b59', 'well': '1f4236'}  # design/NOTES.md, "Lighter green"
        values = {name: value for name, kind, value, _ in look_values() if kind == 'colour'}
        for name, colour in chosen.items():
            self.assertEqual(values[name], colour, name)
        notes = (HERE / 'design' / 'NOTES.md').read_text(encoding='utf-8')
        for colour in chosen.values():
            self.assertIn('`#%s`' % colour, notes)

    def test_every_colour_is_also_one_of_the_design_tokens(self):
        """TreehouseTokens.kt was written at the same time by another session. Until the two are joined,
        this holds them together: a colour here that the tokens do not have would be a second opinion."""
        tokens = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')
        token_colours = {c.lower() for c in re.findall(r'Color\(0xFF([0-9A-Fa-f]{6})\)', tokens)}
        self.assertGreater(len(token_colours), 15)
        mine = {name: value for name, kind, value, _ in look_values() if kind == 'colour'}
        self.assertEqual(len(mine), 13)
        for name, value in mine.items():
            self.assertIn(value, token_colours, name)

    def test_a_value_that_drifts_from_the_prototype_would_be_caught(self):
        """The check above is only worth having if it can fail: try it on wrong values."""
        self.assertNotEqual(six(ROOT_VARS['card']), '254236')  # the darker card green from before Dec 24
        bodies = [body for s, body in RULES_CSS if s == '.card']
        self.assertFalse(any(re.search(r'(^|;)border-radius:16px($|[;/ ])', body) for body in bodies))
        self.assertTrue(any(re.search(r'(^|;)border-radius:18px($|[;/ ])', body) for body in bodies))

    def test_touch_targets_are_at_least_44(self):
        sizes = {name: value for name, kind, value, _ in look_values() if kind == 'size'}
        for name in ('buttonMin', 'rowMin', 'segMin', 'funnelMin'):
            self.assertGreaterEqual(sizes[name], 44, name)

    def test_the_screens_take_every_colour_and_text_size_from_the_look(self):
        for name in CONTENT:
            code = strip(read(name))
            for word in ('MaterialTheme', 'CommandCard', 'Color(', 'Color.', 'fontSize = '):
                self.assertNotIn(word, code.replace('fontSize = DealsLook.', ''), '%s uses %s' % (name, word))
            self.assertIsNone(re.search(r'\.sp\b', code), name)
            self.assertIn('Deals', code, name)


class TheWords(unittest.TestCase):
    def test_each_screen_shows_the_prototype_words_in_the_prototype_order(self):
        for picture, kotlin, start, end, words in SCREENS:
            self.assertTrue((SCREENS_DIR / picture).is_file(), picture)
            a = PROTOTYPE.index(start)
            markup = PROTOTYPE[a:PROTOTYPE.index(end, a)]
            source = read(kotlin)
            at_markup = at_source = -1
            for word in words:
                shared, word = word.startswith('*'), word.lstrip('*')
                self.assertIn(word, PROTOTYPE if shared else markup, '%s: the prototype does not say "%s" here' % (picture, word))
                self.assertIn('"%s' % word, source.replace('"${', '"').replace('"$', '"') + source,
                              '%s does not say "%s"' % (kotlin, word))
            if kotlin == 'ProspectsContent.kt':
                continue  # the prototype writes the Prospects list first; the Kotlin writes the else branch first
            for word in words:
                shared, word = word.startswith('*'), word.lstrip('*')
                if not shared:
                    position = markup.find(word, max(at_markup, 0))
                    self.assertGreaterEqual(position, 0, '%s: "%s" is out of order in the prototype' % (picture, word))
                    at_markup = position
                position = source.find('"%s' % word, max(at_source, 0))
                self.assertGreaterEqual(position, 0, '%s: "%s" is out of order' % (kotlin, word))
                at_source = position

    def test_the_rules_hand_over_the_prototype_wording(self):
        for name, words in RULE_WORDS.items():
            source = read(name)
            for word in words:
                self.assertIn(word, source, '%s: %s' % (name, word))
                self.assertIn(word, PROTOTYPE, '%s: the prototype does not say "%s"' % (name, word))

    def test_a_screen_shows_no_words_the_prototype_does_not(self):
        """Every fixed piece of wording on these screens is the prototype's, or is listed above with its reason."""
        seen = set()
        for name in CONTENT + (RULES,):
            for literal in literals(read(name)):
                if literal in NOT_IN_PROTOTYPE:
                    seen.add(literal)
                    continue
                for part in plain_parts(literal):
                    text = part.strip(' ·:')
                    if len(text) < 3 or not re.search(r'[A-Za-z]{3}', text):
                        continue
                    if literal.startswith('Mark ') and 'as passed' in literal:
                        continue  # the question before a deal leaves the pipeline: asked first, as the queue rules say
                    self.assertIn(text, PROTOTYPE, '%s shows "%s", which the prototype does not' % (name, part))
        self.assertEqual(seen, NOT_IN_PROTOTYPE, 'a listed exception is no longer used')

    def test_no_button_sends_books_buys_or_trades(self):
        for name in CONTENT:
            for label in re.findall(r'Deals(?:Fill|Line|Plain)Button\("([^"]*)"', read(name)):
                self.assertIsNone(re.match(r'(book|buy|pay|send|trade|order)\b', label.lower()), '%s: %s' % (name, label))
        self.assertIsNotNone(re.match(r'(book|buy|pay|send|trade|order)\b', 'send it now'))


class ThePreviews(unittest.TestCase):
    def setUp(self):
        self.source = read(PREVIEWS)

    def test_every_picture_of_this_pass_has_a_preview(self):
        pictures = sorted({picture for picture, *_ in SCREENS})
        self.assertEqual(len(pictures), 9)
        for picture in pictures:
            self.assertIn('// design/screens/%s\n@Preview(name = "%s ' % (picture, picture[:2]), self.source, picture)
        named = re.findall(r'// design/screens/(\S+)', self.source)
        for picture in named:
            self.assertTrue((SCREENS_DIR / picture).is_file(), picture)
        self.assertEqual(sorted(named), pictures)

    def test_every_preview_is_a_private_composable_at_the_width_of_the_pictures(self):
        previews = re.findall(r'@Preview\(name = "([^"]+)", widthDp = PHONE\)\n@Composable\nprivate fun (\w+)\(\) \{', self.source)
        self.assertEqual(len(previews), self.source.count('@Preview'))
        self.assertGreaterEqual(len(previews), 13)
        self.assertEqual(len({name for name, _ in previews}), len(previews))
        self.assertIn('private const val PHONE = 412', self.source)
        self.assertIn('412 px wide', (SCREENS_DIR / 'INDEX.md').read_text(encoding='utf-8'))

    def test_each_screen_of_this_pass_is_previewed(self):
        for call in ('FundedCompanyContent(', 'ClientPageContent(', 'ColleagueCompanyContent(', 'DealPageContent(',
                     'PipelinePortfolioContent(', 'ColleaguePageContent(', 'InvestorPageContent(', 'ProspectsContent('):
            self.assertIn(call, self.source, call)
        self.assertIn('startOnPortfolio = true', self.source)
        self.assertIn('startOnAllFundings = true', self.source)

    def test_the_preview_data_is_the_prototype_made_up_data(self):
        checked = 0
        for literal in literals(self.source):
            text = literal.replace('\\$', '$')
            if ' ' not in text or re.match(r'\d\d ', text) or text in PREVIEW_OWN_WORDS:
                continue  # ids, dates and the names of the previews themselves
            self.assertIn(text, PROTOTYPE, 'the preview says "%s", which the prototype does not' % text)
            checked += 1
        self.assertGreater(checked, 70)

    def test_a_call_passes_as_many_arguments_as_the_screen_takes(self):
        """Counted by reading: the value arguments of each preview call against the screen's parameters."""
        def parameters(name, kotlin):
            head = re.search(r'internal fun %s\((.*?)\n\) \{' % name, read(kotlin), re.S).group(1)
            lines = [l for l in head.splitlines() if re.match(r'\s+\w+: ', l)]
            return len([l for l in lines if ' = ' not in l]), len(lines)
        screens = {'FundedCompanyContent': 'FundedCompanyContent.kt', 'ClientPageContent': 'ClientPageContent.kt',
                   'ColleagueCompanyContent': 'ClientPageContent.kt', 'DealPageContent': 'DealPageContent.kt',
                   'PipelinePortfolioContent': 'PipelinePortfolioContent.kt', 'ColleaguePageContent': 'ColleaguePageContent.kt',
                   'InvestorPageContent': 'InvestorPageContent.kt', 'ProspectsContent': 'ProspectsContent.kt'}
        calls = 0
        for name, kotlin in screens.items():
            needed, most = parameters(name, kotlin)
            for arguments in re.findall(r'^    %s\((.*)\)$' % name, self.source, re.M):
                given = len(re.sub(r'\{[^{}]*\}', 'tap', arguments).split(','))
                self.assertTrue(needed <= given <= most, '%s is given %d, takes %d to %d' % (name, given, needed, most))
                calls += 1
        self.assertGreaterEqual(calls, 13)


class TheLimits(unittest.TestCase):
    def test_the_new_files_are_drafts_in_the_app_package_with_balanced_brackets(self):
        for name in NEW_MAIN:
            text = read(name)
            self.assertEqual(text.splitlines()[0], 'package com.m57.hermescontrol.ui.shell', name)
            self.assertIn('not compiled', text, name)
            self.assertTrue(balanced(strip(text)), name)
        test = read('CompanyPagesRulesTest.kt', TEST)
        self.assertIn('not compiled or run', test)
        self.assertTrue(balanced(strip(test)))

    def test_work_side_only_and_no_network(self):
        for name in CONTENT + NEW_MAIN:
            text = read(name)
            code = strip(text)
            for word in ('CAESAR', 'PERSONAL', 'AgentRoute', 'V83ShellMode'):
                self.assertNotIn(word, code, '%s names %s' % (name, word))
            low = '\n'.join(l for l in text.lower().splitlines() if not l.lstrip().startswith(('//', '/*', '*')))
            for word in ('retrofit', 'okhttp', 'http://', 'https://', 'scopedpunchservice', 'api/plugins', 'intent(',
                         'workmanager', 'viewmodel', 'launchedeffect'):
                self.assertNotIn(word, low, '%s mentions %s' % (name, word))
        for name in CONTENT:
            if name != 'BestWayInContent.kt':
                self.assertIn('Work side only', read(name), name)

    def test_the_new_rules_are_pure_and_each_is_called_by_its_test(self):
        text = read(RULES)
        self.assertEqual(re.findall(r'^import (\S+)', text, re.M), [])
        code = strip(text)
        for word in ('@Composable', 'suspend ', '.now(', 'System.'):
            self.assertNotIn(word, code)
        test = read('CompanyPagesRulesTest.kt', TEST)
        names = re.findall(r'^internal fun (\w+)\(', code, re.M)
        self.assertGreaterEqual(len(names), 11)
        for name in names + ['openPersonLabel']:
            where = test if name != 'openPersonLabel' else read('BestWayInRulesTest.kt', TEST)
            self.assertRegex(where, r'\b%s\(' % name)
        titles = re.findall(r'@Test fun `([^`]+)`\(\)', test)
        self.assertEqual(len(titles), test.count('@Test'))
        self.assertGreaterEqual(len(titles), 10)
        for title in titles:
            self.assertIsNone(re.search(r"[.;:/<>\[\]\\']", title), title)
        for word in set(re.findall(r'\bassert\w+', test)):
            self.assertIn('import org.junit.Assert.%s' % word, test)

    def test_every_compose_name_a_file_uses_is_imported(self):
        for name in CONTENT + (LOOK, PREVIEWS):
            text = read(name)
            imports = set(re.findall(r'^import (.+)$', text, re.M))
            code = '\n'.join(l for l in strip(text).splitlines() if not l.startswith('import '))
            for word, needed in NEEDS_IMPORT.items():
                if re.search(r'(?<![\w.])%s\b' % word, code):
                    self.assertIn(needed, imports, '%s uses %s' % (name, word))
            for word, needed in NEEDS_IMPORT_AFTER_DOT.items():
                if re.search(r'\.%s\b(?!\s*=)' % word, code):
                    self.assertIn(needed, imports, '%s uses .%s' % (name, word))
            if re.search(r'\bby remember\b', code):
                self.assertIn('androidx.compose.runtime.getValue', imports, name)
                self.assertIn('androidx.compose.runtime.setValue', imports, name)
            for line in imports:
                short = line.split(' as ')[-1].split('.')[-1]
                if short in ('getValue', 'setValue'):
                    continue
                self.assertRegex(code, r'\b%s\b' % short, '%s imports %s and never uses it' % (name, line))

    def test_everything_a_screen_calls_from_the_look_exists_there(self):
        look = read(LOOK)
        declared = set(re.findall(r'^internal fun (Deals\w+)\(', look, re.M)) | {'DealsLook'}
        values = set(re.findall(r'^\s*val (\w+) = ', look.split('internal object DealsLook {')[1].split('\n}')[0], re.M))
        for name in CONTENT + (LOOK,):
            code = strip(read(name))
            for used in set(re.findall(r'\b(Deals[A-Z]\w+)\(', code)) - {'DealsButtonText'}:
                self.assertIn(used, declared, '%s calls %s' % (name, used))
            for used in set(re.findall(r'\bDealsLook\.(\w+)', code)):
                self.assertIn(used, values, '%s uses DealsLook.%s' % (name, used))


class TheNotes(unittest.TestCase):
    def test_the_notes_say_what_this_pass_is_and_is_not(self):
        readme = (HERE / 'android' / 'README.md').read_text(encoding='utf-8')
        section = readme.split('## Match pass, companies and deals')[1].split('\n## ')[0]
        for name in NEW_MAIN + ('CompanyPagesRulesTest.kt',):
            self.assertIn('`%s`' % name, section, name)
        self.assertIn('not compiled', section)
        guesses = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        section = guesses.split('## Android match pass, companies and deals')[1].split('\n## ')[0]
        for word in ('not compiled', 'DealsLook', 'TreehouseTokens', 'Preview', 'ProfessionalProspectsContent', 'FlowRow'):
            self.assertIn(word, section, word)
        notes = (HERE / 'design' / 'NOTES.md').read_text(encoding='utf-8')
        self.assertIn('## Match pass, companies and deals', notes)

    def test_the_queue_line_keeps_the_status_words(self):
        queue = (HERE / 'BUILD_QUEUE.md').read_text(encoding='utf-8')
        line = next(l for l in queue.splitlines() if 'Kotlin match pass, companies and deals' in l)
        self.assertNotRegex(line, r'\b(done|working)\b')
        if line.startswith('- [x]'):
            self.assertIn('not compiled', line)
            self.assertIn('written and logic-tested', line)


if __name__ == '__main__':
    unittest.main()
