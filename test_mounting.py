"""Reading checks on MOUNTING.md, so the mounting guide cannot fall behind the code:
every module has one row, every function and reader it names is real, every function
is accounted for, and no side's piece is given the other side's kind of route.
Passing says nothing about the real app: treehouse-dashboard is not read by these tests."""
import ast
import re
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parent
TEXT = (HERE / 'MOUNTING.md').read_text(encoding='utf-8')
PLACES = 'ABCDEFGHQ'
# Routes the Dec 18 app already serves (read from release/*.py on Dec 24). A proposed route must not be one of them.
EXISTING = ('/owner/briefing', '/owner/dashboard', '/owner/tasks', '/owner/tasks/quick-add', '/owner/search',
            '/owner/saved', '/owner/channels', '/owner/relationships', '/owner/meeting-prep', '/owner/post-meeting',
            '/owner/home-calendar', '/owner/home-priorities', '/owner/your-day', '/owner/dynamic-home/calendar',
            '/owner/personal-search', '/owner/personal/tasks', '/owner/personal/coming-up/today',
            '/owner/personal/nutrition/today', '/owner/personal/nutrition/meals',
            '/owner/personal/habits/today', '/owner/personal/habits/checkin')
REUSED = ('/owner/personal/habits/today', '/owner/personal/habits/checkin')


def modules():
    files = [p for folder in (HERE, HERE / 'tools') for p in sorted(folder.glob('*.py'))]
    return {('tools/' if p.parent.name == 'tools' else '') + p.name: p for p in files
            if not p.name.startswith('test_') and p.name != '__init__.py'}


def read(path):
    """(side, {public function: its argument names})."""
    tree = ast.parse(path.read_text())
    first = (ast.get_docstring(tree) or '').split('\n')[0]
    side = 'Punch' if first.startswith('Unmounted Punch') else 'Caesar' if first.startswith('Unmounted Caesar') else 'both'
    return side, {n.name: [a.arg for a in n.args.args + n.args.kwonlyargs]
                  for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith('_')}


def rows():
    """{piece: {'side', 'place', 'route', 'helpers', 'switch', 'readers', 'notes'}} from the three tables."""
    out = {}
    for line in TEXT.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split(' | ')]
        found = re.fullmatch(r'`([\w/]+\.py)`', cells[0]) if len(cells) == 8 else None
        if found:
            assert found.group(1) not in out, 'two rows for ' + found.group(1)
            out[found.group(1)] = dict(zip(('side', 'place', 'route', 'helpers', 'switch', 'readers', 'notes'), cells[1:]))
    return out


ROWS = rows()


def routes(row):
    """[(method, path, module, function)] in a row's Route cell."""
    return re.findall(r'(GET|POST) `([^`]+)` \u2192 `([\w.]+)\.(\w+)\(\)`', row['route'])


class EveryPiece(TestCase):
    def test_every_module_has_one_row_and_no_row_names_a_missing_file(self):
        self.assertEqual(sorted(ROWS), sorted(modules()),
                         'Add a row for the new module to MOUNTING.md (or remove the row of one that is gone).')

    def test_the_side_in_each_row_is_the_module_s_own(self):
        for name, path in modules().items():
            self.assertEqual(ROWS[name]['side'], read(path)[0], name)

    def test_every_public_function_is_accounted_for_once(self):
        """Each is either behind a proposed route or listed as having none; nothing is left out or invented."""
        for name, path in modules().items():
            module = name[:-3].replace('/', '.')
            row = ROWS[name]
            served = [f for _, _, m, f in routes(row) if m == module]
            self.assertEqual(len(served), len(routes(row)), name + ': a route calls another module')
            unserved = re.findall(r'`%s\.(\w+)\(\)`' % re.escape(module), row['helpers'])
            self.assertEqual(sorted(served + unserved), sorted(read(path)[1]), name)

    def test_a_route_only_calls_a_function_that_checks_the_owner(self):
        for name, path in modules().items():
            functions = read(path)[1]
            for method, route, _, function in routes(ROWS[name]):
                self.assertIn('authorize', functions[function], '%s.%s()' % (name, function))

    def test_the_readers_named_are_the_module_s_own_and_all_of_them(self):
        for name, path in modules().items():
            takes = {a for args in read(path)[1].values() for a in args if a.startswith('read_')}
            self.assertEqual(set(re.findall(r'`(read_\w+)`', ROWS[name]['readers'])), takes, name)
            if not takes:
                self.assertEqual(ROWS[name]['readers'], 'None', name)

    def test_every_file_it_names_exists_here_or_is_one_of_the_real_app_s(self):
        for name in set(re.findall(r'`([\w/]+\.(?:py|md|kt|json))`', TEXT)):
            if name.startswith(('release/', 'tests/', 'state/')) or name in ('api.py', 'CaptureRouting.kt'):
                continue  # files of the real app, named so Punch can find them
            self.assertTrue((HERE / name).exists(), name)


class Sides(TestCase):
    def test_caesar_pieces_mount_at_the_personal_place_under_personal_routes(self):
        for name, row in ROWS.items():
            if row['side'] != 'Caesar':
                continue
            self.assertEqual(row['place'], 'D', name)
            for _, route, _, _ in routes(row):
                self.assertTrue(route.startswith('/owner/personal/'), (name, route))
            self.assertIn('(Caesar)', row['readers'], name)

    def test_no_punch_or_shared_piece_is_given_a_personal_route_or_the_personal_place(self):
        for name, row in ROWS.items():
            if row['side'] == 'Caesar':
                continue
            self.assertNotEqual(row['place'], 'D', name)
            for _, route, _, _ in routes(row):
                self.assertFalse(route.startswith('/owner/personal'), (name, route))

    def test_a_punch_piece_s_readers_are_punch_s_and_a_shared_piece_has_one_per_side(self):
        for name, row in ROWS.items():
            if row['readers'] == 'None':
                continue
            want = {'Punch': '(Punch)', 'Caesar': '(Caesar)', 'both': '(Punch for work, Caesar for personal)'}
            self.assertTrue(row['readers'].endswith(want[row['side']]), name)

    def test_work_switches_and_personal_bindings_are_not_mixed(self):
        """A Punch or shared piece is switched in owner-readers.json; a Caesar piece by its binding."""
        for name, row in ROWS.items():
            switch = row['switch'].strip('`')
            if row['side'] == 'Caesar':
                self.assertNotRegex(switch, r'_enabled$', name)
            elif switch != 'None':
                self.assertRegex(switch, r'^next_\w+_enabled$', name)


class Routes(TestCase):
    def test_every_new_route_keeps_clear_of_the_routes_that_exist(self):
        seen = {}
        for name, row in ROWS.items():
            for method, route, _, _ in routes(row):
                if route in REUSED:
                    self.assertEqual(name, 'daily_habits.py')
                    continue
                self.assertTrue(route.startswith(('/owner/next/', '/owner/personal/next/')), (name, route))
                self.assertNotIn(route, EXISTING)
                self.assertNotIn((method, route), seen, 'two pieces propose %s %s' % (method, route))
                seen[(method, route)] = name
        self.assertGreater(len(seen), 60)

    def test_no_route_takes_a_query_string(self):
        for row in ROWS.values():
            for _, route, _, _ in routes(row):
                self.assertNotIn('?', route)

    def test_a_piece_with_a_route_has_a_place_and_a_switch_and_one_without_has_neither_switch_nor_route(self):
        for name, row in ROWS.items():
            if routes(row):
                self.assertIn(row['place'], PLACES, name)
                self.assertNotEqual(row['switch'], 'None', name)
            else:
                self.assertEqual((row['route'], row['switch']), ('No route', 'None'), name)
                self.assertIn(row['place'], tuple(PLACES) + ('Not mounted',), name)

    def test_every_place_used_is_described_with_its_line_from_api_py(self):
        described = dict(re.findall(r'^\| ([A-Z]) \| [^|]+ \| `([^`]+)` \|', TEXT, re.M))
        self.assertEqual(sorted(described), sorted(PLACES))
        for line in described.values():
            self.assertRegex(line, r'include_router|read_briefing')
        for name, row in ROWS.items():
            if row['place'] != 'Not mounted':
                self.assertIn(row['place'], described, name)

    def test_a_route_that_changes_something_is_a_post_and_a_page_is_a_get(self):
        """Checked by name for the functions whose docstring says they hand back a change or a proposal."""
        import importlib
        for name, row in ROWS.items():
            module = importlib.import_module(name[:-3].replace('/', '.'))
            for method, route, _, function in routes(row):
                doc = (getattr(module, function).__doc__ or '').lower()
                if re.search(r'for the caller to save|needs_confirmation', doc) and \
                        re.match(r'(mark_|confirm_|propose_|tap_|log_|toggle_|open_|pick_|decline|new_)', function):
                    self.assertEqual(method, 'POST', '%s.%s()' % (name, function))


class Words(TestCase):
    def test_it_says_what_it_is_and_claims_no_more(self):
        for words in ('a proposal', 'Nothing is mounted', 'nothing in treehouse-dashboard was changed',
                      'written and logic-tested', 'e20582c', '2.4.36 to 2.4.40 were not seen'):
            self.assertIn(words, TEXT)
        for line in TEXT.splitlines():
            if re.search(r'\b(is|are) (done|working|deployed|live)\b', line):
                self.fail('claims too much: ' + line)

    def test_the_gates_are_kept(self):
        for words in ('Do not bypass the owner check', 'without Taylor\'s approval', '_owner_session(request)',
                      'owner-readers.json', 'personal-adapters.json'):
            self.assertIn(words, TEXT)
        gated = [name for name, row in ROWS.items() if '**Gate' in row['notes']]
        for name in ('money_overview.py', 'whoop_csv.py', 'trello_pipeline.py', 'tools/firm_list_import.py',
                     'tools/headline_check.py'):
            self.assertIn(name, gated)

    def test_the_tools_and_the_phone_rule_are_not_mounted(self):
        for name in ('tools/firm_list_import.py', 'tools/headline_check.py', 'offline_states.py'):
            self.assertEqual(ROWS[name]['place'], 'Not mounted', name)
            self.assertTrue(ROWS[name]['notes'].startswith('Not mounted.'), name)
