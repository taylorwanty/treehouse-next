"""Reading checks on the sheets and status match pass (Dec 24): AddSearch*.kt, StatusPages*.kt and the
restyled ProjectsContent.kt under android/. The Kotlin is not compiled here, so these only read it:
that its choices, labels and words are the ones capture_route.py, search_index.py, status_pages.py and
design/prototype.html hold, and that every colour and size comes from TreehouseTokens.kt.
Passing does not mean the Kotlin builds, and says nothing about how it looks on a phone."""
import re
import unittest
from pathlib import Path

import capture_route
import projects
import search_index
import status_pages

HERE = Path(__file__).resolve().parent
MAIN = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
TOKENS = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')
NOW = '2026-12-24T14:00'


def read(name):
    return (MAIN / name).read_text(encoding='utf-8')


ADD_RULES, ADD_SCREEN = read('AddSearchRules.kt'), read('AddSearchContent.kt')
STATUS_RULES, STATUS_SCREEN = read('StatusPagesRules.kt'), read('StatusPagesContent.kt')
PROJECTS_SCREEN = read('ProjectsContent.kt')
SCREENS = dict(add=ADD_SCREEN, status=STATUS_SCREEN, projects=PROJECTS_SCREEN)
snake = lambda name: re.sub(r'[A-Z]', lambda m: '_' + m.group().lower(), name)


def fields(source, cls):
    return [snake(f) for f in re.findall(r'val (\w+):', source.split('data class %s(' % cls)[1].split(')\n')[0])]


class AddSheet(unittest.TestCase):
    CHOICES = re.findall(r'^    \w+\("(\w+)", "([^"]+)", "([^"]+)", (null|"\w+")\),$', ADD_RULES, re.M)

    def test_the_six_choices_are_capture_routes_in_its_order(self):
        self.assertEqual([c[0] for c in self.CHOICES], list(capture_route.KINDS))
        self.assertEqual({c[0]: c[1] for c in self.CHOICES}, capture_route.LABELS)
        self.assertEqual(len(self.CHOICES), 6)

    def test_each_choice_belongs_to_the_agent_capture_route_gives_it(self):
        self.assertEqual({c[0]: None if c[3] == 'null' else c[3].strip('"') for c in self.CHOICES}, capture_route.KINDS)

    def test_the_helper_lines_and_the_lines_under_the_title_are_the_prototypes(self):
        for _, _, help_line, _ in self.CHOICES:
            self.assertIn("'%s')" % help_line, PROTOTYPE, help_line)
        for line in ('Either one. Treehouse picks, you can switch.', 'Goes to Punch', 'Goes to Caesar'):
            self.assertIn(line, PROTOTYPE)
            self.assertIn('"%s"' % line, ADD_RULES)
        self.assertIn('<h2>Add</h2>', PROTOTYPE)

    def test_company_or_person_is_not_a_choice(self):
        self.assertIn('Company or person', PROTOTYPE)  # the prototype's sheet still has it
        for gone in ('Company or person', 'Remind me', 'Note about someone', 'Ask or tell', 'Post-meeting download'):
            self.assertNotIn(gone, ADD_RULES + ADD_SCREEN)


class Search(unittest.TestCase):
    def test_the_reply_fields_are_ones_one_list_returns(self):
        part = dict(side='work', unavailable=[], items=[dict(kind='deal', id='d1', title='Fixture deal', detail='Intro call')])
        made = search_index.one_list([part], scope='work', query='fixture')
        for name in fields(ADD_RULES, 'SearchMatchResponse'):
            self.assertIn(name, made)
        for name in fields(ADD_RULES, 'SearchMatchItem'):
            self.assertIn(name, made['items'][0])
        self.assertEqual(made['items'][0]['target'], 'deal:d1')
        self.assertIn('item.target != "${item.kind}:${item.id}"', ADD_RULES)
        self.assertEqual(made['sides'], ['work'] if isinstance(made['sides'], list) else ('work',))

    def test_the_words_are_the_prototypes_and_the_modules(self):
        self.assertIn('<h2>Search</h2>', PROTOTYPE)
        self.assertIn('placeholder="Companies, people, stories"', PROTOTYPE)
        self.assertIn('"Companies, people, stories"', ADD_RULES)
        self.assertIn('>%s<' % search_index.NO_MATCHES, PROTOTYPE)
        self.assertIn('Text("%s"' % search_index.UNAVAILABLE, ADD_SCREEN)

    def test_scopes_are_search_indexs(self):
        self.assertEqual(tuple(re.findall(r'V83ShellMode\.\w+ -> "(\w+)"', ADD_RULES.split('fun searchScopeWire')[1].split('}')[0])),
                         search_index.SCOPES)


class StatusPages(unittest.TestCase):
    def test_the_reply_fields_are_ones_status_pages_returns(self):
        ok = lambda: True
        made = status_pages.routines(authorize=ok, now=NOW, read_routines=lambda: [dict(
            id='r1', name='Fixture routine', schedule='Nightly', last_due='2026-12-24T02:00', last_run=None,
            delivered=None, nothing_new=False, known=True)])
        for name in fields(STATUS_RULES, 'RoutinesResponse'):
            self.assertIn(name, made)
        for name in fields(STATUS_RULES, 'RoutineRow'):
            self.assertIn(name, made['rows'][0])
        self.assertIs(made['view_only'], True)
        self.assertIn(made['rows'][0]['status'], re.findall(r'"(\w+)"', STATUS_RULES.split('ROUTINE_STATUSES = setOf(')[1].split(')')[0]))
        made = status_pages.usage(authorize=ok, now=NOW, read_usage=lambda: [dict(
            id='u1', name='Fixture plan', percent=62, period='week', resets='Monday', reported_by='agent', as_of='2026-12-24T13:00')])
        for name in fields(STATUS_RULES, 'UsageResponse'):
            self.assertIn(name, made)
        for name in fields(STATUS_RULES, 'UsageRow'):
            self.assertIn(name, made['rows'][0])
        self.assertIsInstance(made['rows'][0]['percent'], int)
        made = status_pages.connections(authorize=ok, now=NOW, read_connections=lambda: [dict(
            id='c1', name='Fixture site', how='web_signin', state='not_working', last_worked='2026-11-13T09:00')])
        for name in fields(STATUS_RULES, 'ConnectionsResponse'):
            self.assertIn(name, made)
        for name in fields(STATUS_RULES, 'ConnectionRow'):
            self.assertIn(name, made['rows'][0])
        self.assertIs(made['rows'][0]['reconnect'], True)

    def test_the_kotlin_knows_every_status_how_and_state_status_pages_can_give(self):
        self.assertEqual(set(re.findall(r'"(\w+)"', STATUS_RULES.split('ROUTINE_STATUSES = setOf(')[1].split(')')[0])),
                         set(re.findall(r"status(?:, line)? = '(\w+)'", (HERE / 'status_pages.py').read_text(encoding='utf-8'))))
        view = STATUS_RULES.split('internal fun connectionsView')[1].split('internal fun reconnectTitle')[0]
        sets = [tuple(re.findall(r'"(\w+)"', s)) for s in re.findall(r'setOf\(([^)]*)\)', view)]
        self.assertEqual(sets, [status_pages.HOWS, status_pages.CONNECTION_STATES])
        usage = STATUS_RULES.split('internal fun usageView')[1].split('internal fun connectionsView')[0]
        self.assertEqual(tuple(re.findall(r'"(\w+)"', re.search(r'setOf\(([^)]*)\)', usage).group(1))), status_pages.REPORTERS)

    def test_every_fixed_word_is_the_prototypes(self):
        words = dict(re.findall(r'^internal const val (\w+) = "([^"]+)"$', STATUS_RULES + ADD_RULES, re.M))
        self.assertGreaterEqual(len(words), 13)
        for name, text in words.items():
            self.assertIn(text, PROTOTYPE, name)
        for text in ('Connected, checked just now', 'Offline since ', 'Can’t be reached', "'Online'", 'Punch and Caesar', '<b>Mac</b>',
                     "'Projects'", "'Routines'", "'Usage'", "'Connections'", '<h2>Reconnect ${d.v}</h2>',
                     'Showing saved information. New messages will wait and send once.', 'Mac offline since '):
            self.assertIn(text, PROTOTYPE, text)
        for text in ('"Connected, checked just now"', '"Offline since $it"', '"Can’t be reached"', '"Reconnect $it"',
                     '"Mac offline since $it."', 'Showing saved information. New messages will wait and send once."'):
            self.assertIn(text, STATUS_RULES, text)
        self.assertEqual(re.findall(r'(\w+)\("(\w+)"\)', STATUS_RULES.split('enum class StatusPage')[1].split('}')[0]),
                         [('PROJECTS', 'Projects'), ('ROUTINES', 'Routines'), ('USAGE', 'Usage'), ('CONNECTIONS', 'Connections')])

    def test_the_prototypes_own_tools_are_not_drawn(self):
        for text in ('See what happens when the Mac goes offline', 'Reset the prototype', 'Your notes', 'Made-up numbers', 'Sample statuses'):
            self.assertIn(text, PROTOTYPE)
            self.assertNotIn(text, STATUS_RULES + STATUS_SCREEN, text)

    def test_the_unknown_line_is_status_pages_own(self):
        self.assertEqual(STATUS_SCREEN.count('Text("%s"' % status_pages.UNKNOWN), 2)

    def test_nothing_here_changes_a_routine_or_a_connection(self):
        code = '\n'.join(line for line in STATUS_SCREEN.splitlines() if not line.lstrip().startswith(('//', '/*', '*')))
        self.assertEqual(sorted(set(re.findall(r'\bon[A-Z]\w+', code))), ['onClick', 'onClose', 'onOffline', 'onOpen', 'onReconnect', 'onSignedIn'])  # onOffline is a colour
        for word in ('Run now', 'Pause', 'Delete', 'password ='):
            self.assertNotIn(word, code)


class Look(unittest.TestCase):
    def test_every_colour_and_size_comes_from_the_tokens(self):
        for name, screen in SCREENS.items():
            code = screen.replace('widthDp = 412', '')
            self.assertEqual(re.findall(r'Color\(0x\w+\)|\b\d+(?:\.\d+)?\.(?:dp|sp)\b|MaterialTheme', code), [], name)
            for group, token in set(re.findall(r'TreehouseTokens\.(\w+)\.(\w+)', screen)):
                body = TOKENS.split('object %s {' % group)[1].split('\n    }')[0]
                self.assertRegex(body, r'val %s\b' % token, '%s.%s' % (group, token))

    def test_every_sheet_is_the_one_sheet_with_close_at_the_bottom_right(self):
        sheet = STATUS_SCREEN.split('internal fun PrototypeSheet(')[1].split('internal fun PrototypeSheetRow(')[0]
        self.assertIn('#sheet{background:#1b352b;border-radius:24px 24px 0 0;width:100%;max-height:88%;overflow-y:auto;padding:18px 18px 24px}', PROTOTYPE)
        for token in ('Radius.sheet', 'Colors.sheet', 'Space.s18', 'Space.s24'):
            self.assertIn('TreehouseTokens.' + token, sheet)
        self.assertRegex(sheet, r'content\(\)\n\s+Row\(Modifier\.fillMaxWidth\(\), horizontalArrangement = Arrangement\.End\) \{\n\s+TextButton\(onClick = onClose\) \{ Text\(SHEET_CLOSE')
        self.assertIn('<div style="display:flex;justify-content:flex-end"><button class="btn" data-a="shut">Close</button></div>', PROTOTYPE)
        for name, screen in SCREENS.items():
            for body in re.findall(r'^internal fun (\w+Content)\(', screen, re.M):
                if body in ('OfflineBannerContent', 'ProjectPageContent'):
                    continue  # a banner, and the one sheet the prototype gives two buttons in its last row
                self.assertIn('PrototypeSheet(', screen.split('internal fun %s(' % body)[1].split('\n}\n')[0], body)
        page = PROJECTS_SCREEN.split('internal fun ProjectPageContent(')[1].split('\n}\n')[0]
        self.assertIn('horizontalArrangement = Arrangement.SpaceBetween', page)
        self.assertLess(page.index('Text("All projects"'), page.index('Text(SHEET_CLOSE'))
        self.assertIn('<button class="btn" data-a="projects">All projects</button><span class="sp"></span><button class="btn" data-a="shut">Close</button>', PROTOTYPE)

    def test_the_words_the_screens_draw_are_in_the_prototype(self):
        for name, screen in SCREENS.items():
            for text in re.findall(r'Text\("([^"]{3,})"', screen):
                if 'unavailable' in text or text == status_pages.UNKNOWN:
                    continue  # the quiet lines for a refused reply; not in the prototype
                self.assertIn(text, PROTOTYPE, text)
        self.assertIn('PrototypeSheet("Projects", "Where each one stands. Open one to pick it back up.", onClose)', PROJECTS_SCREEN)
        self.assertIn('<h2>Projects</h2><p class="dim">Where each one stands. Open one to pick it back up.</p>', PROTOTYPE)

    def test_there_is_a_preview_for_each_picture(self):
        index = (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8')
        numbers = []
        for screen in SCREENS.values():
            for name in re.findall(r'@Preview\(name = "([^"]+)", widthDp = 412\)\n@Composable\nprivate fun', screen):
                number = re.fullmatch(r'.+ \((\d\d)\)', name).group(1)
                self.assertIn('`%s-' % number, index)
                numbers.append(number)
        self.assertEqual(sorted(set(numbers)), ['11', '12', '13', '14', '15', '17', '18', '19', '43'])

    def test_preview_data_is_the_prototypes_made_up_data(self):
        loose = PROTOTYPE.replace('${', '').replace('}', '')
        block = STATUS_SCREEN.split('// Previews with the prototype')[1] + PROJECTS_SCREEN.split('// Previews with the prototype')[1]
        quoted = [q for q in re.findall(r'"([^"\n]*)"', block) if len(q) >= 9 and not re.fullmatch(r'.+ \(\d\d\)', q)]
        self.assertGreater(len(quoted), 35)
        for text in quoted:
            self.assertIn(text.replace('not_working', 'Signed out').replace('waiting_on_you', 'Waiting on you').replace('not_started', 'Not started')
                          .replace('not_set_up', 'Not set up yet').replace('web_signin', 'Signed out'), loose, text)

    def test_the_projects_draft_still_reads_what_projects_returns(self):
        self.assertEqual(tuple(re.findall(r'"(\w+)"', read('ProjectsRules.kt').split('PROJECT_STATES = listOf(')[1].split(')')[0])), projects.STATES)
        self.assertNotIn('view.summary', PROJECTS_SCREEN)  # the prototype shows the count in the status menu only

    def test_the_status_words_stay_honest(self):
        queue = (HERE / 'BUILD_QUEUE.md').read_text(encoding='utf-8')
        line = next(l for l in queue.splitlines() if 'Kotlin match pass, sheets and status' in l)
        self.assertNotIn('working', line.replace('Working', ''))
        section = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8').split('## Sheets and status match pass')[1].split('\n## ')[0]
        self.assertIn('not compiled', section)
        self.assertIn('not been seen', section)


if __name__ == '__main__':
    unittest.main()
