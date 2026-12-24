"""Reading checks on the Home and Briefing match pass (Dec 24): HomeMatch*.kt and BriefingMatch*.kt
under android/. The Kotlin is not compiled here, so these only read it: that its order, labels
and words are the ones home_select.py, briefing_sections.py and design/prototype.html hold, and that
every colour and size comes from TreehouseTokens.kt.
Passing does not mean the Kotlin builds, and says nothing about how it looks on a phone."""
import re
import unittest
from pathlib import Path

import briefing_sections
import home_select

HERE = Path(__file__).resolve().parent
MAIN = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
STYLE = PROTOTYPE.split('<script')[0]


def read(name):
    return (MAIN / name).read_text(encoding='utf-8')


HOME_RULES, HOME_SCREEN = read('HomeMatchRules.kt'), read('HomeMatchContent.kt')
BRIEF_RULES, BRIEF_SCREEN = read('BriefingMatchRules.kt'), read('BriefingMatchContent.kt')
TOKENS = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')


class HomeMatch(unittest.TestCase):
    def test_the_card_order_is_home_selects_order(self):
        found = {band.lower(): tuple(re.findall(r'"(\w+)"', kinds))
                 for band, kinds in re.findall(r'HomeMatchBand\.(\w+) to listOf\(([^)]*)\)', HOME_RULES)}
        self.assertEqual(found, dict(home_select.ORDER))

    def test_the_bands_and_the_ceiling_are_home_selects(self):
        bands = re.findall(r'^    (\w+)\("(\w+)", "([^"]+)"\),$', HOME_RULES.split('enum class HomeMatchBand')[1].split('}')[0], re.M)
        self.assertEqual(tuple(wire for _, wire, _ in bands), home_select.BANDS)
        self.assertIn('internal const val HOME_MATCH_CAP = %d' % home_select.CEILING, HOME_RULES)

    def test_every_kind_home_select_can_return_has_a_kotlin_entry_and_no_other(self):
        kinds = dict(re.findall(r'^    \w+\("(\w+)", HomeMatchSide\.(\w+)\),$', HOME_RULES, re.M))
        self.assertEqual(set(kinds), set(home_select.KINDS) | {'headline', 'returning'})
        # deals is the one card home_select keeps to the Work switch; the Kotlin must hold it on the work side
        self.assertEqual({kinds[k] for k in home_select.WORK_SCOPE_ONLY}, {'WORK'})

    def test_every_heading_and_fixed_line_is_in_the_prototype_word_for_word(self):
        words = re.findall(r'-> (?:if \([^)]*\) )?"([^"$]+)"(?: else "([^"$]+)")?', HOME_RULES.split('internal fun homeMatchTitle')[1].split('internal fun homeHeadlineKicker')[0])
        words = [w for pair in words for w in pair if w]
        self.assertGreaterEqual(len(words), 17)
        words += re.findall(r'^internal const val \w+ = "([^"]+)"$', HOME_RULES + BRIEF_RULES, re.M)
        words += [greeting for greeting in re.findall(r'^    \w+\("\w+", "([^"]+)"\),$', HOME_RULES, re.M)]
        words += ['Talk it through while it’s fresh', 'View class', 'Not today', 'Log meal', 'Close', 'Copy']
        for text in words:
            if text.startswith('See all'):
                continue  # the prototype writes the number in
            self.assertIn(text, PROTOTYPE)

    def test_the_screen_words_it_draws_are_in_the_prototype(self):
        for text in ('Talk it through while it’s fresh', 'View class', 'Not today', 'Log meal'):
            self.assertIn('Text("%s"' % text, HOME_SCREEN)
        for screen in (HOME_SCREEN, BRIEF_SCREEN):
            for text in re.findall(r'Text\("([^"]{3,})"', screen):
                if 'unavailable' in text:
                    continue  # the quiet line the drafts show for a refused reply; not in the prototype
                self.assertIn(text, PROTOTYPE, text)

    def test_every_colour_and_size_comes_from_the_tokens(self):
        """One list of values: the screens write no colour, dp or sp of their own."""
        for screen in (HOME_SCREEN, BRIEF_SCREEN):
            code = re.sub(r'widthDp = 412', '', screen)
            self.assertEqual(re.findall(r'Color\(0x\w+\)|\b\d+(?:\.\d+)?\.(?:dp|sp)\b', code), [])
            self.assertIn('import com.m57.hermescontrol.theme.TreehouseTokens\n', screen)
            used = set(re.findall(r'TreehouseTokens\.(\w+)\.(\w+)', screen))
            self.assertGreater(len(used), 8)
            for group, name in used:
                body = TOKENS.split('object %s {' % group)[1].split('\n    }')[0]
                self.assertRegex(body, r'val %s\b' % name, '%s.%s' % (group, name))

    def test_the_tokens_used_are_the_lighter_green(self):
        for name, value in (('page', '17342A'), ('card', '2E5142'), ('well', '1F4236'), ('line', '476B59')):
            self.assertIn('val %s = Color(0xFF%s)' % (name, value), TOKENS)
            self.assertIn('TreehouseTokens.Colors.' + name, HOME_SCREEN)

    def test_each_piece_takes_the_token_the_prototype_css_gives_it(self):
        def piece(start, end):
            return HOME_SCREEN.split(start)[1].split(end)[0]
        tokens = lambda text: set(re.findall(r'TreehouseTokens\.(\w+\.\w+)', text))
        value = lambda name: re.search(r'val %s = (\d+)\.dp' % name.split('.')[1], TOKENS.split('object %s {' % name.split('.')[0])[1]).group(1)
        # .card{background:var(--card);border-radius:18px;padding:14px 16px;margin-bottom:10px}
        self.assertIn('.card{background:var(--card);border-radius:18px;padding:14px 16px;margin-bottom:10px', STYLE)
        card = tokens(piece('internal fun PrototypeCard(', 'internal fun PrototypeCardHead('))
        self.assertLessEqual({'Radius.card', 'Colors.card', 'Space.s16', 'Space.s14', 'Sizes.border'}, card)
        self.assertEqual([value(n) for n in ('Radius.card', 'Space.s16', 'Space.s14')], ['18', '16', '14'])
        # .it{display:flex;gap:12px;align-items:center;padding:11px 0;width:100%;min-height:48px}, a line above each
        self.assertIn('.it{display:flex;gap:12px;align-items:center;padding:11px 0;width:100%;min-height:48px', STYLE)
        row = tokens(piece('internal fun PrototypeRow(', 'private fun TaskBox('))
        self.assertLessEqual({'Colors.line', 'Sizes.row', 'Space.s11', 'Space.s12', 'Sizes.border'}, row)
        self.assertEqual([value(n) for n in ('Sizes.row', 'Space.s11', 'Space.s12')], ['48', '11', '12'])
        # .ck{width:26px;height:26px;border:2px solid var(--dim);border-radius:7px}
        self.assertIn('.ck{width:26px;height:26px;border:2px solid var(--dim);border-radius:7px', STYLE)
        box = tokens(piece('private fun TaskBox(', 'internal fun PrototypeTag('))
        self.assertEqual(box, {'Sizes.checkBox', 'Radius.check', 'Sizes.borderStrong', 'Colors.green', 'Colors.dim', 'Colors.page'})
        # .tag{font-size:13px;color:#17342a;background:var(--sage);border-radius:10px;padding:2px 9px}
        self.assertIn('.tag{font-size:13px;color:#17342a;background:var(--sage);border-radius:10px;padding:2px 9px', STYLE)
        tag = tokens(piece('internal fun PrototypeTag(', 'internal fun HomeMatchContent('))
        self.assertEqual(tag, {'Radius.tag', 'Colors.sage', 'Space.s9', 'Space.s2'})
        # #main{padding:8px 14px ...}; cards 10px apart
        page = piece('internal fun HomeMatchContent(', 'for (card in view.cards)')
        self.assertIn('padding(horizontal = TreehouseTokens.Space.s14, vertical = TreehouseTokens.Space.s8)', page)
        self.assertIn('Arrangement.spacedBy(TreehouseTokens.Space.s10)', page)
        # #sheet{background:#1b352b;border-radius:24px 24px 0 0;...;padding:18px 18px 24px}
        self.assertIn('#sheet{background:#1b352b;border-radius:24px 24px 0 0', STYLE)
        self.assertEqual(BRIEF_SCREEN.count('RoundedCornerShape(topStart = TreehouseTokens.Radius.sheet, topEnd = TreehouseTokens.Radius.sheet)).background(TreehouseTokens.Colors.sheet).padding(TreehouseTokens.Space.s18)'), 2)

    def test_each_text_style_is_drawn_in_the_prototypes_colour(self):
        pairs = dict(re.findall(r'val (\w+) = TreehouseTokens\.Type\.(\w+\.copy\(color = TreehouseTokens\.Colors\.\w+)\)', HOME_SCREEN))
        self.assertEqual(pairs, {'h1': 'title.copy(color = TreehouseTokens.Colors.ink', 'h2': 'cardTitle.copy(color = TreehouseTokens.Colors.ink',
                                 'sheetTitle': 'sheetTitle.copy(color = TreehouseTokens.Colors.ink', 'body': 'body.copy(color = TreehouseTokens.Colors.ink',
                                 'rowTitle': 'button.copy(color = TreehouseTokens.Colors.ink', 'small': 'small.copy(color = TreehouseTokens.Colors.dim',
                                 'label': 'label.copy(color = TreehouseTokens.Colors.sage', 'tag': 'caption.copy(color = TreehouseTokens.Colors.page'})
        for css in ('.dim{color:var(--dim);font-size:14px}', '.lab{font-size:14px;font-weight:500;color:var(--sage)}', '.it b{font-weight:500;display:block}'):
            self.assertIn(css, STYLE)

    def test_there_is_a_preview_for_each_state_the_queue_names(self):
        names = re.findall(r'@Preview\(name = "([^"]+)", widthDp = 412\)\n@Composable\nprivate fun', HOME_SCREEN)
        self.assertEqual(names, ['Home, morning (01)', 'Home, midday with headline (02)', 'Home, evening (03)',
                                 'Home, work only (41)', 'Home, personal only (42)'])
        index = (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8')
        for name in names + re.findall(r'@Preview\(name = "([^"]+)"', BRIEF_SCREEN):
            title, number = re.fullmatch(r'(.+) \((\d\d)\)', name).groups()
            self.assertRegex(index, r'`%s-[\w-]+\.png` \| %s \|' % (number, re.escape(title).replace('Heads\\-up', 'Heads-up')))

    def test_preview_replies_are_ones_home_select_could_give(self):
        for band, kinds in re.findall(r'previewReply\("(\w+)", ((?:"\w+"(?:, )?)+)', HOME_SCREEN):
            kinds = re.findall(r'"(\w+)"', kinds)
            order = home_select.ORDER[band]
            self.assertEqual(kinds, [k for k in order if k in kinds], band)
            self.assertLessEqual(len(kinds), home_select.CEILING)

    def test_preview_data_is_the_prototypes_made_up_data(self):
        block = HOME_SCREEN.split('// Previews with the prototype')[1].split('private fun previewReply')[0]
        block += HOME_SCREEN.split('private fun HomeMatchWorkOnlyPreview')[1]
        quoted = [q for q in re.findall(r'"([^"\n]*)"', block) if len(q) >= 12 and not q.startswith('Home, ')]
        self.assertGreater(len(quoted), 30)
        loose = PROTOTYPE.replace('${', '').replace('}', '')
        # Lines the prototype puts together from its data as it draws; these were read from the pictures.
        assembled = {'Thursday, December 24', 'Led by Tidewater Ventures', 'Led by Keel Seed Fund', 'No flight or hotel yet',
                     '3 people to see', '2 gift ideas saved', 'Opened 3 days ago', 'Nina asked on Dec 18', 'Due Tue, Dec 29'}
        used = set()
        for text in quoted:
            for part in text.split(' \u00b7 '):
                if part in assembled:
                    used.add(part)
                else:
                    self.assertIn(part.replace('Caesar: ', ''), loose, text)
        self.assertEqual(used, assembled)


class BriefingMatch(unittest.TestCase):
    def test_the_groups_and_labels_are_briefing_sections(self):
        groups = re.findall(r'^    \w+\("(\w+)", "([^"]+)"\),$', BRIEF_RULES, re.M)
        self.assertEqual(tuple(key for key, _ in groups), briefing_sections.SECTIONS)
        self.assertEqual(dict(groups), briefing_sections.LABELS)

    def test_the_reply_fields_are_ones_briefing_returns(self):
        made = briefing_sections.briefing(authorize=lambda: True, day='2026-12-24', read_briefing=lambda day: dict(
            day=day, published_at='2026-12-24T06:10', read_at=None,
            funded=[dict(id='f1', company_id='fixture-co', name='Fixture Co', round='$1M seed', lead='Fixture Fund',
                         source='Fixture letter', story_ids=[])],
            portfolio=dict(yours=[], colleagues_big=[], routine_count=0), portfolio_ids=[],
            stories=[dict(id='s1', title='A fixture story', source='Fixture letter', kind='Defense', company_id=None)]))
        snake = lambda name: re.sub(r'[A-Z]', lambda m: '_' + m.group().lower(), name)
        fields = lambda cls: [snake(f) for f in re.findall(r'val (\w+):', BRIEF_RULES.split('data class %s(' % cls)[1].split('\n)')[0])]
        for name in fields('BriefingMatchResponse'):
            self.assertIn(name, made)
        for name in ('key', 'label', 'rows'):
            self.assertIn(name, made['sections'][0])
        rows = {s['key']: s['rows'][0] for s in made['sections']}
        for name in ('company_id', 'name', 'line'):
            self.assertIn(name, rows['funded'])
        for name in ('id', 'title', 'source'):
            self.assertIn(name, rows['other'])
        self.assertEqual((made['side'], made['agent']), ('work', 'punch'))
        self.assertIn('reply.side != "work" || reply.agent != "punch"', BRIEF_RULES)

    def test_the_note_is_worded_as_the_prototype_words_it(self):
        self.assertIn('<h2>Note to ${to}</h2>', PROTOTYPE)
        self.assertIn('"Note to ${manager.trim()}"', BRIEF_RULES)
        self.assertIn('in case you haven’t seen it: “${n.t}” (${n.src}, today). Happy to help if useful.', PROTOTYPE)
        self.assertIn('in case you haven’t seen it: “${headline.trim()}” (${source.trim()}, today). Happy to help if useful.', BRIEF_RULES)
        self.assertIn('Nothing goes to ${to.split(\' \')[0]} from here. You send it yourself.', PROTOTYPE)
        self.assertIn('"Nothing goes to $name from here. You send it yourself."', BRIEF_RULES)
        self.assertIn("'Give '+TEAM[PORT[n.p].rm].n.split(' ')[0]+' a heads-up':'Draft a note to '", PROTOTYPE)
        self.assertIn('"Give $it a heads-up"', BRIEF_RULES)
        self.assertIn('"Draft a note to $it"', BRIEF_RULES)

    def test_nothing_on_the_note_sheet_sends(self):
        self.assertIn('Send to my work email', PROTOTYPE)  # the prototype's second button
        code = '\n'.join(line for line in BRIEF_SCREEN.splitlines() if not line.lstrip().startswith(('//', '/*', '*')))
        self.assertNotIn('work email', code)
        self.assertNotIn('onSend', code)
        self.assertNotIn('onMail', code)
        notes = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        self.assertIn('Send to my work email', notes.split('## Home and Briefing match pass')[1].split('\n## ')[0])

    def test_the_status_words_stay_honest(self):
        queue = (HERE / 'BUILD_QUEUE.md').read_text(encoding='utf-8')
        line = next(l for l in queue.splitlines() if 'Kotlin match pass, Home and Briefing' in l)
        self.assertIn('not compiled', line)
        notes = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        section = notes.split('## Home and Briefing match pass')[1].split('\n## ')[0]
        self.assertIn('not compiled', section)
        self.assertIn('not been seen', section)


if __name__ == '__main__':
    unittest.main()
