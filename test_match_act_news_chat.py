"""Reading checks for the Kotlin match pass on Act, News and Chat (Dec 24).

They hold the drafts (ActRules/ActContent, NewsRules/NewsContent, ChatBoxRules/ChatBoxContent and
the matched ChatAttachContent) to design/prototype.html: its words, the order of its cards, and
its colours, text and gaps by way of the design tokens; and to the Python replies they read.
Passing does not mean the Kotlin builds: it has never been compiled. And reading cannot tell how a
screen looks; PIXEL_CHECK.md (queued) and Taylor's Pixel are the test for that.
"""
import html
import re
from pathlib import Path
from unittest import TestCase

import daily_habits
import news_feed
import work_rhythm

HERE = Path(__file__).resolve().parent
SHELL = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
TESTS = HERE / 'android' / 'app' / 'src' / 'test' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = html.unescape((HERE / 'design' / 'prototype.html').read_text(encoding='utf-8'))
TOKENS = (SHELL.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')
RULES = ('ActRules.kt', 'NewsRules.kt', 'ChatBoxRules.kt')
SCREENS = ('ActContent.kt', 'NewsContent.kt', 'ChatBoxContent.kt', 'ChatAttachContent.kt')
PREVIEWS = '// ---- Previews'

# Words the drafts show that are not in the prototype, each for a reason.
NOT_IN_THE_PROTOTYPE = {
    'Not known right now': 'the words work_rhythm.py and daily_habits.py give for a part that could not be read',
    'Approved.': 'the prototype adds "Not ordered in this prototype.", which is about the prototype itself',
    'News is unavailable right now.': 'shown when the reply does not add up; the prototype always has stories',
    'Message': 'the screen-reader name of the text box, as the prototype names it (aria-label)',
    'this week': 'the count with no target set: daily_habits.py invents no target',
}
# Text that is data on the wire, not words on the screen.
WIRE = {'all', 'work', 'personal', 'caesar', 'yours', 'New', 'Read', 'briefing', 'reach_out', 'recaps', 'moves',
        'meditate', 'voice_journal', 'spanish', 'reading', 'morning_walk', 'Punch', 'Caesar'}


def read(name, folder=SHELL):
    return (folder / name).read_text(encoding='utf-8')


def code(text):
    """Kotlin without its comments."""
    return re.sub(r'//.*', '', re.sub(r'/\*.*?\*/', '', text, flags=re.S))


def screen(name):
    """A screen file's code above its previews."""
    return code(read(name).split(PREVIEWS)[0])


def strings(text):
    return [m.group(1) for m in re.finditer(r'"((?:\\.|[^"\\])*)"', text)]


def pieces(literal):
    """A string as the fixed runs of words around its ${...} parts."""
    literal = literal.replace('\\$', '$')
    return [p.strip() for p in re.split(r'\$\{[^}]*\}|\$\w+', literal) if len(p.strip()) > 3]


class TheWordsAreThePrototypes(TestCase):
    def shown(self):
        found = []
        for name in RULES:
            found += [(name, s) for s in strings(code(read(name)))]
        for name in SCREENS:
            found += [(name, s) for s in strings(screen(name))]
        return found

    def test_every_word_shown_is_in_the_prototype_or_listed_with_a_reason(self):
        checked = 0
        for name, literal in self.shown():
            if literal in WIRE:
                continue
            for piece in pieces(literal):
                if piece in NOT_IN_THE_PROTOTYPE:
                    continue
                if piece == '· yours':  # the prototype joins ' · ' and 'yours' as it runs
                    self.assertIn("'’s company':'yours'", PROTOTYPE)
                    continue
                self.assertIn(piece, PROTOTYPE, '%s shows %r' % (name, piece))
                checked += 1
        self.assertGreater(checked, 60)

    def test_every_listed_difference_is_really_shown_and_really_absent(self):
        shown = ' | '.join(s for _, s in self.shown())
        for words in NOT_IN_THE_PROTOTYPE:
            self.assertIn(words, shown, words)
        for words in ('Not known right now', 'News is unavailable right now.'):
            self.assertNotIn(words, PROTOTYPE)
        self.assertIn("'Approved. Not ordered in this prototype.'", PROTOTYPE)

    def test_the_headings_and_buttons_taylor_will_look_for(self):
        rules = ''.join(read(n) for n in RULES + ('ChatAttachRules.kt',)) + ''.join(screen(n) for n in SCREENS)
        for words in ('Commitments', 'Suggested', 'Daily', 'Tasks', 'Deals and clients, your move', 'See all',
                      'Grocery list', 'Needs your decision', 'Keep', 'Stop it', 'No reply after a week',
                      'Drafts ready', 'follow-ups to review', 'Waiting for a reply', 'Ideas from Caesar',
                      'Caesar stops at three suggestions a day.', 'Work rhythm', 'Habits', 'Workouts', 'Meals',
                      'Log meal', 'Nothing logged yet today.', 'Your companies',
                      'Big changes at colleagues’ companies', 'Show routine news on colleagues’ companies, ',
                      'From the Google News alerts Punch receives by email.', 'Past Briefings',
                      'Every morning, newest first', 'Why it matters: ', 'Remove from saved', 'Ask about this',
                      'Ask Treehouse', 'Just ask. It goes to the right agent, and you can switch it before it sends.',
                      'Work or personal? Pick one.', 'Cancel', 'Add a photo, file or recording', 'Speak',
                      'Add to chat', 'Is this work or personal? It only goes to that agent.', 'Work, to Punch',
                      'Personal, to Caesar', 'This looks like a call', 'Run the recap', 'Just attach it',
                      'Project chat with ', 'already knows this project’s status, decisions and files.', 'Close'):
            self.assertIn(words, PROTOTYPE, words)
            self.assertIn(words.split('’')[0], rules, words)

    def test_the_attachment_kinds_keep_the_prototype_words(self):
        rules = read('ChatAttachRules.kt')
        for title, detail in (('Photo or screenshot', 'From your camera or gallery'),
                              ('File', 'A document, spreadsheet or PDF'),
                              ('Call recording or meeting notes', 'Punch can turn it into a recap')):
            self.assertIn("['%s','%s'" % (title, detail), PROTOTYPE)
            self.assertIn('("%s", "%s")' % (title, detail), rules)


class TheOrderIsThePrototypes(TestCase):
    ACT = PROTOTYPE[PROTOTYPE.index('act(){let h=head('):PROTOTYPE.index('chat(){if(S.proj')]

    def order(self, *words):
        places = [self.ACT.index(w) for w in words]
        self.assertEqual(places, sorted(places), words)

    def sections(self, segment):
        rules = read('ActRules.kt')
        line = re.split(r'\n        ActSegment\.|\n    \}', rules.split('ActSegment.%s -> ' % segment)[1])[0]
        titles = dict(re.findall(r'^    (\w+)\("([^"]*)", (?:true|false)\),', rules, re.M))
        return [titles[name] for name in re.findall(r'ActSection\.(\w+)', line)]

    def test_the_three_views_and_their_cards_are_in_the_prototype_order(self):
        self.order("'commit','Commitments'", "'sug','Suggested'", "'daily','Daily'")
        self.assertEqual(self.sections('COMMITMENTS'), ['Tasks', 'Deals and clients, your move', 'Grocery list',
                                                         'Needs your decision'])
        self.order(*self.sections('COMMITMENTS'))
        suggested = self.sections('SUGGESTED')
        self.assertEqual(suggested[:4], ['No reply after a week', 'Drafts ready', 'follow-ups to review',
                                         'Waiting for a reply'])
        self.order(*suggested[:4], 'nudge()', 'Ideas from Caesar', 'Caesar stops at three suggestions a day.')
        self.assertEqual(suggested[4:], ['Caesar', 'Ideas from Caesar'])
        self.assertEqual(self.sections('DAILY'), ['Work rhythm', 'Habits', 'Meals'])
        self.order('rhythm()', '<h2>Habits</h2>', 'Meals')

    def test_each_card_is_on_the_side_the_prototype_puts_it(self):
        rules = read('ActRules.kt')
        side = {title: work == 'true' for _, title, work in re.findall(r'^    (\w+)\("([^"]*)", (true|false)\),', rules, re.M)}
        self.assertEqual(len(side), 13)
        work_only = self.ACT[self.ACT.index("if(sees('work'))h+=b('No reply"):self.ACT.index("if(sees('personal'))h+=(S.cls")]
        for title in ('No reply after a week', 'Drafts ready', 'follow-ups to review', 'Waiting for a reply'):
            self.assertIn(title, work_only)
            self.assertTrue(side[title], title)
        for title in ('Grocery list', 'Ideas from Caesar', 'Habits', 'Meals', 'Caesar'):
            self.assertFalse(side[title], title)
        for title in ('Deals and clients, your move', 'Needs your decision', 'Work rhythm'):
            self.assertTrue(side[title], title)
        self.assertIn("sees('work')?rhythm():''", self.ACT)
        self.assertIn("S.dec.length&&sees('work')", self.ACT)

    def test_a_story_card_reads_label_saved_state_title_summary(self):
        card = PROTOTYPE[PROTOTYPE.index('const story=n=>'):PROTOTYPE.index('const habits=')]
        places = [card.index(w) for w in ('lab(n.s)', 'Saved', "'Read':'New'", '${n.t}', '${n.b}')]
        self.assertEqual(places, sorted(places))
        body = screen('NewsContent.kt').split('private fun NewsStoryCard')[1].split('\n}\n')[0]
        places = [body.index(w) for w in ('story.label', 'NEWS_SAVED', 'story.state', 'story.title', 'story.summary')]
        self.assertEqual(places, sorted(places))

    def test_the_portfolio_filter_reads_yours_then_colleagues_then_routine_then_source(self):
        body = screen('NewsContent.kt').split('if (view.grouped) {')[1].split('} else {')[0]
        places = [body.index(w) for w in ('NEWS_YOURS', 'view.yours', 'NEWS_COLLEAGUES', 'view.colleagues',
                                          'view.routineButton', 'newsCheckedLine')]
        self.assertEqual(places, sorted(places))
        page = PROTOTYPE[PROTOTYPE.index('PB=`'):PROTOTYPE.index("return head('News')")]
        places = [page.index(w) for w in ('Your companies', 'Big changes at colleagues’ companies',
                                          'Show routine news on colleagues’ companies', 'From the Google News alerts')]
        self.assertEqual(places, sorted(places))

    def test_the_story_sheet_reads_in_the_prototype_order(self):
        sheet = PROTOTYPE[PROTOTYPE.index('story(d){'):PROTOTYPE.index('save(d){')]
        places = [sheet.index(w) for w in ('${n.src} · Today', '${n.t}', '${n.b}', 'Why it matters', "link('port:'",
                                           'a heads-up', "'Save'", 'Ask about this', '${CL}')]
        self.assertEqual(places, sorted(places))
        body = screen('NewsContent.kt').split('internal fun NewsStorySheetContent')[1].split('\n}\n')[0]
        places = [body.index(w) for w in ('newsSourceLine', 'story.title', 'detail.body', 'newsWhyLine',
                                          'detail.company', 'newsNoteLabel', 'newsSaveLabel', 'NEWS_ASK', '"Close"')]
        self.assertEqual(places, sorted(places))

    def test_the_chat_box_is_plus_then_text_then_mic_then_send(self):
        box = PROTOTYPE[PROTOTYPE.index('<form id="composer"'):PROTOTYPE.index('</form>')]
        places = [box.index(w) for w in ('class="pb"', 'id="say"', 'class="mic"', 'snd')]
        self.assertEqual(places, sorted(places))
        body = screen('ChatBoxContent.kt').split('internal fun ChatBoxContent')[1].split('\n}\n')[0]
        places = [body.index(w) for w in ('Icons.Filled.Add', 'BasicTextField', 'Icons.Outlined.Mic', 'Icons.Filled.ArrowUpward')]
        self.assertEqual(places, sorted(places))

    def test_close_is_the_last_thing_in_a_sheet_and_on_the_right(self):
        for name, start in (('NewsContent.kt', 'internal fun NewsStorySheetContent'),
                            ('ChatAttachContent.kt', 'internal fun ChatAttachSheetContent')):
            body = screen(name).split(start)[1].split('\n}\n')[0]
            tail = body[body.rindex('Row('):]
            self.assertIn('Arrangement.End', tail, name)
            self.assertIn('AncButton("Close"', tail, name)
        self.assertIn('justify-content:flex-end"><button class="btn" data-a="shut">Close', PROTOTYPE)


class TheLookComesFromTheTokens(TestCase):
    def test_no_screen_sets_a_colour_size_or_style_of_its_own(self):
        for name in SCREENS:
            text = code(read(name))
            self.assertNotIn('MaterialTheme', text, name)
            self.assertIsNone(re.search(r'Color\(0x', text), name)
            self.assertEqual(re.findall(r'\b\d+(?:\.\d+)?\.(?:dp|sp)\b', text), [], name)
            self.assertNotIn('FontWeight', text, name)
            self.assertNotIn('ExpressiveButton', text, name)
            self.assertNotIn('CommandCard', text, name)

    def test_every_token_a_screen_names_is_in_the_tokens_file(self):
        used = set()
        for name in SCREENS:
            used |= set(re.findall(r'TreehouseTokens\.(\w+)\.(\w+)', code(read(name))))
        self.assertGreater(len(used), 45)
        for group, token in used:
            body = re.search(r'\n    object %s \{\n(.*?)\n    \}' % group, TOKENS, re.S).group(1)
            self.assertIsNotNone(re.search(r'\bval %s = ' % token, body), '%s.%s' % (group, token))

    def uses(self, name, start, *tokens):
        body = code(read(name)).split(start)[1].split('\n}\n')[0]
        for token in tokens:
            self.assertIn('TreehouseTokens.' + token, body, '%s: %s' % (start, token))

    def test_each_piece_carries_the_values_its_css_rule_has(self):
        css = PROTOTYPE
        self.assertIn('.card{background:var(--card);border-radius:18px;padding:14px 16px;margin-bottom:10px', css)
        self.uses('ActContent.kt', 'internal fun AncCard', 'Colors.card', 'Radius.card', 'Space.s14', 'Space.s16', 'Space.s10')
        self.assertIn('.it{display:flex;gap:12px;align-items:center;padding:11px 0;width:100%;min-height:48px}', css)
        self.uses('ActContent.kt', 'internal fun AncRow', 'Space.s12', 'Space.s11', 'Sizes.row', 'Colors.line', 'Sizes.border')
        self.assertIn('.btn{min-height:44px;padding:0 14px;border-radius:12px;font-weight:500;color:var(--green)', css)
        self.uses('ActContent.kt', 'internal fun AncButton', 'Sizes.touch', 'Space.s14', 'Radius.button', 'Type.button',
                  'Colors.green', 'Colors.page', 'Colors.line', 'Sizes.disabledAlpha')
        self.assertIn('.ck{width:26px;height:26px;border:2px solid var(--dim);border-radius:7px', css)
        self.uses('ActContent.kt', 'internal fun AncTick', 'Sizes.checkBox', 'Sizes.borderStrong', 'Colors.dim', 'Radius.check',
                  'Radius.round', 'Colors.green')
        self.assertIn('.seg{display:grid;grid-template-columns:repeat(3,1fr);background:var(--card);border-radius:14px;margin-bottom:12px}.seg button{min-height:46px', css)
        self.uses('ActContent.kt', 'internal fun AncSegments', 'Colors.card', 'Radius.field', 'Space.s12', 'Sizes.segment',
                  'Colors.sage', 'Colors.page', 'Colors.dim')
        self.assertIn('h1{font-size:26px;line-height:1.15;font-weight:700;margin:2px 0 14px}', css)
        self.uses('ActContent.kt', 'internal fun AncHead', 'Type.title', 'Space.s2', 'Space.s14', 'Type.label', 'Colors.sage')
        self.assertIn('.chip{flex:none;min-height:44px;padding:0 15px;border:1px solid var(--line);border-radius:22px;color:var(--dim)', css)
        self.uses('NewsContent.kt', 'private fun NewsChip', 'Sizes.touch', 'Space.s15', 'Radius.chip', 'Colors.line',
                  'Colors.sage', 'Colors.dim', 'Colors.page')
        self.assertIn('.grid .btn{background:var(--card);min-height:58px}', css)
        self.uses('NewsContent.kt', 'private fun NewsSheetChoice', 'Sizes.sheetChoice', 'Colors.card', 'Colors.green')
        self.uses('ChatAttachContent.kt', 'private fun ChatAttachChoice', 'Sizes.sheetChoice', 'Colors.card', 'Colors.green')
        self.assertIn('#sheet h2{font-size:21px;margin-bottom:6px}', css)
        self.uses('ChatAttachContent.kt', 'private fun ChatAttachHeading', 'Type.sheetTitle', 'Space.s6')
        self.assertIn('.msg{max-width:84%;padding:10px 14px;border-radius:18px;background:var(--card);margin-bottom:4px', css)
        self.assertIn('.msg.me{background:var(--workf);margin-left:auto}.msg.me.c{background:var(--persf)}', css)
        self.uses('ChatBoxContent.kt', 'private fun ChatMessage', 'Sizes.messageMaxFraction', 'Space.s10', 'Space.s14',
                  'Radius.card', 'Colors.card', 'Colors.workFill', 'Colors.personalFill', 'Space.s4', 'Type.caption')
        self.assertIn('.route{border:1px solid var(--gold);border-radius:16px;padding:12px 14px;margin:8px 0}', css)
        self.uses('ChatBoxContent.kt', 'private fun ChatRouteBox', 'Colors.gold', 'Radius.box', 'Space.s12', 'Space.s14', 'Space.s8')
        self.assertIn('.pill{display:flex;align-items:center;gap:4px;flex:1;min-width:0;background:#1f4236;border:1px solid var(--line);border-radius:30px;padding:6px}', css)
        self.assertIn('#composer{display:flex;gap:8px;padding:8px 12px;border-top:1px solid var(--line)}', css)
        self.uses('ChatBoxContent.kt', 'internal fun ChatBoxContent', 'Colors.well', 'Colors.line', 'Radius.pill', 'Space.s6',
                  'Space.s4', 'Space.s8', 'Space.s12', 'Colors.pillButton', 'Colors.green', 'Colors.red')
        self.assertIn('.pb,#composer .snd{width:44px;height:44px', css)
        self.uses('ChatBoxContent.kt', 'private fun ChatRoundButton', 'Sizes.touch', 'Radius.round', 'Sizes.iconSmall')

    def test_work_is_blue_and_personal_purple(self):
        body = code(read('ActContent.kt')).split('internal fun AncLabel')[1].split('\n}\n')[0]
        self.assertIn('if (work) TreehouseTokens.Colors.work else TreehouseTokens.Colors.personal', body)
        self.assertIn(".lab.w{color:var(--work)}.lab.p{color:var(--pers)}", PROTOTYPE)


class ThePreviews(TestCase):
    WANTED = {
        'ActContent.kt': ('Act, commitments', 'Act, suggested', 'Act, daily', 'Act, daily, work only'),
        'NewsContent.kt': ('News, all', 'News, portfolio', 'News, nothing saved', 'Story on a colleague company'),
        'ChatBoxContent.kt': ('Chat, all, empty', 'Chat, all, asking where it goes', 'Chat, work only', 'Project chat'),
        'ChatAttachContent.kt': ('Add to chat, all: work or personal', 'Add to chat, work', 'Add to chat, personal'),
    }

    def test_every_state_has_a_preview_at_the_width_of_the_reference_pictures(self):
        index = (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8')
        self.assertIn('at 412 px wide', index)
        for name, wanted in self.WANTED.items():
            found = re.findall(r'@Preview\(name = "([^"]+)", widthDp = 412\)\n@Composable\nprivate fun \w+Preview\(\)', read(name))
            self.assertEqual(tuple(found), wanted, name)
            self.assertEqual(read(name).count('@Preview'), len(wanted), name)

    def test_previews_come_after_the_screen_and_are_private(self):
        for name in SCREENS:
            text = read(name)
            self.assertEqual(text.count(PREVIEWS), 1, name)
            self.assertNotIn('@Preview', text.split(PREVIEWS)[0], name)
            self.assertEqual(re.findall(r'^(?:internal |public )?(?:fun|val) \w*Preview\w*', text.split(PREVIEWS)[1], re.M), [], name)

    def test_preview_data_is_the_prototypes_made_up_data(self):
        checked = 0
        for name in SCREENS:
            previews = re.sub(r'@Preview\([^)]*\)', '', code(read(name).split(PREVIEWS)[1]))
            for literal in strings(previews):
                literal = literal.replace('\\$', '$')
                if len(literal.split()) < 4 or literal in MADE_FOR_THE_PREVIEW:
                    continue
                self.assertIn(literal, PROTOTYPE, '%s previews %r' % (name, literal))
                checked += 1
        self.assertGreater(checked, 25)

    def test_the_preview_names_match_the_reference_pictures(self):
        index = (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8')
        for picture in ('Act, commitments', 'Act, suggested', 'Act, daily', 'News, all', 'News, portfolio',
                        'Story on a colleague company', 'Chat, all', 'Chat, add to chat', 'Project chat'):
            self.assertIn('| %s |' % picture, index)


# Preview lines written for the preview because the prototype makes them up as it runs.
MADE_FOR_THE_PREVIEW = {
    'Recovery is good. No upper body logged in 9 days. Based on the calendar Treehouse can see.',  # design/NOTES.md
    'Harbor Robotics raised $18M this week. You have one confirmed way in.',
    'Tracked for you from what you do. Nothing to tick off.',
    # Joined by the prototype as it runs; copied from design/screens/38-act-commitments.png.
    'Data room review · Opened 3 days ago', 'Intro call · Nina asked on Dec 18',
    'Underwriting and loan docs · Due Tue, Dec 29', '0 of 2 recapped', 'Portfolio · Dana’s company',
    'It names a meeting.',
}


class TheRepliesAreThePythonOnes(TestCase):
    def fields(self, name, cls):
        body = re.search(r'data class %s\((.*?)\n\)' % cls, read(name), re.S).group(1)
        return [re.sub(r'([A-Z])', lambda m: '_' + m.group(1).lower(), f) for f in re.findall(r'val (\w+):', body)]

    def test_work_rhythm_rows_and_fields(self):
        self.assertIn('WORK_RHYTHM_ROWS = listOf(%s)' % ', '.join('"%s"' % r for r in work_rhythm.ROWS), read('ActRules.kt'))
        doc = work_rhythm.work_rhythm.__doc__
        for field in self.fields('ActRules.kt', 'WorkRhythmRow') + self.fields('ActRules.kt', 'WorkRhythmResponse'):
            self.assertIn("'%s'" % field, doc, field)
        for label in work_rhythm.LABELS.values():
            self.assertIn(label, PROTOTYPE)
        self.assertEqual(work_rhythm.NOTE, 'Tracked for you from what you do. Nothing to tick off.')
        self.assertIn(work_rhythm.NOTE, PROTOTYPE)

    def test_habits_rows_and_fields(self):
        self.assertIn('DAILY_HABITS = listOf(%s)' % ', '.join('"%s"' % h for h in daily_habits.HABITS), read('ActRules.kt'))
        doc = daily_habits.habits_today.__doc__
        for cls in ('HabitRow', 'HabitsTodayResponse'):
            for field in self.fields('ActRules.kt', cls):
                self.assertIn("'%s'" % field, doc, field)
        workouts = re.search(r'data class HabitWorkouts\((.*?)\)', read('ActRules.kt')).group(1)
        for field in re.findall(r'val (\w+):', workouts):
            self.assertIn("'%s'" % field, doc, field)
        self.assertEqual(daily_habits.UNKNOWN, work_rhythm.UNKNOWN)
        self.assertIn('ACT_UNAVAILABLE = "%s"' % daily_habits.UNKNOWN, read('ActRules.kt'))

    def test_news_fields_and_the_one_the_python_does_not_send(self):
        doc = news_feed.news_list.__doc__
        row = self.fields('NewsRules.kt', 'NewsRow')
        self.assertIn('summary', row)
        for field in [f for f in row if f != 'summary'] + self.fields('NewsRules.kt', 'NewsListResponse'):
            self.assertIn("'%s'" % field, doc, field)
        self.assertNotIn("'summary'", doc)
        rules = read('NewsRules.kt')
        for name, value in (('NEWS_ALL', news_feed.ALL), ('NEWS_PORTFOLIO', news_feed.PORTFOLIO), ('NEWS_SAVED', news_feed.SAVED)):
            self.assertIn('%s = "%s"' % (name, value), rules)

    def test_a_reply_made_by_the_python_passes_the_kotlin_rules_as_read(self):
        """The rules are not run here; this holds their conditions to a real reply."""
        got = news_feed.news_list(authorize=lambda: True, scope='all', now='2026-12-24T14:00', show='Portfolio',
                                  read_stories=lambda side: [] if side != 'work' else [
                                      dict(id='n7', side='work', kind='Portfolio', title='Made-up story', at='2026-12-24T06:13',
                                           read=False, saved=False, manager=None, big=None),
                                      dict(id='n9', side='work', kind='Portfolio', title='Made-up story two', at='2026-12-24T06:15',
                                           read=True, saved=False, manager='Dana Whitfield', big='layoffs')])
        self.assertEqual((got['filters'][0], got['filters'][-1]), ('All', 'Saved'))
        self.assertIn(got['show'], got['filters'])
        self.assertTrue(got['grouped'])
        for row in got['rows']:
            self.assertEqual(row['state'], 'Read' if row['read'] else 'New')
            self.assertTrue(row['whose'])
        self.assertEqual([r['whose'] for r in got['rows']].count('yours'), 1)


class NothingCrossesAndNothingSends(TestCase):
    def test_the_only_send_is_his_own_message_to_his_own_agent(self):
        """test_android_sources.py refuses a button that starts with Send. Chat's is the one in the
        prototype: it hands his message back to the caller for Punch or Caesar, and nothing leaves Treehouse."""
        sends = [(n, s) for n in RULES + SCREENS for s in strings(code(read(n).split(PREVIEWS)[0])) if re.match(r'(send|book|buy|pay|trade|order)\b', s.lower())]
        self.assertEqual(sends, [('ChatBoxRules.kt', 'Send')])
        self.assertIn('aria-label="Send"', PROTOTYPE)
        box = screen('ChatBoxContent.kt')
        self.assertEqual(box.count('CHAT_BOX_SEND'), 2)
        self.assertIn('enabled = chatRouteCanGo(route)', box)
        self.assertIn('enabled = chatBoxCanGo(text)', box)

    def test_every_tap_is_handed_back(self):
        for name in SCREENS:
            text = screen(name)
            for word in ('LaunchedEffect', 'rememberCoroutineScope', 'viewModel', 'Context', 'Uri', 'startActivity'):
                self.assertNotIn(word, text, '%s uses %s' % (name, word))

    def test_one_side_at_a_time(self):
        rules = read('ChatBoxRules.kt')
        self.assertIn('V83ShellMode.WORK -> it.agent == AgentRoute.PUNCH', rules)
        self.assertIn('V83ShellMode.PERSONAL -> it.agent == AgentRoute.CAESAR', rules)
        news = read('NewsRules.kt')
        self.assertIn('if (mode != V83ShellMode.ALL && row.side != newsScopeWire(mode)) return null', news)
        act = read('ActRules.kt')
        self.assertIn('if (response.side != "personal" || response.agent != "caesar") return null', act)
        self.assertIn('lines.filter { it.agent == agent', screen('ChatBoxContent.kt'))

    def test_the_kotlin_tests_cover_each_side_rule(self):
        for name, words in (('ActRulesTest.kt', ('side = "work"', 'V83ShellMode.PERSONAL')),
                            ('NewsRulesTest.kt', ('V83ShellMode.WORK', 'scope = "personal"')),
                            ('ChatBoxRulesTest.kt', ('V83ShellMode.WORK', 'V83ShellMode.PERSONAL'))):
            text = read(name, TESTS)
            for word in words:
                self.assertIn(word, text, name)
            self.assertIn('not compiled', text)


class TheNotes(TestCase):
    def test_the_guesses_are_written_down_and_the_status_words_kept(self):
        notes = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        section = notes.split('## Match pass: Act, News and Chat (Dec 24)')[1].split('\n## ')[0]
        self.assertIn('not compiled', section.lower())
        for words in NOT_IN_THE_PROTOTYPE:
            self.assertIn(words, section, words)
        for word in ('summary', 'DealsLook.kt', 'f22d1c4'):
            self.assertIn(word, section, word)
        for claim in ('it builds', 'it compiles', 'is working', 'looks the same'):
            self.assertNotIn(claim, section)
