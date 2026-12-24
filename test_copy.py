"""Reading checks for design/COPY.md, the list of every word the prototype shows.

These hold the list to the prototype file and the Python modules' wording to the list:
- the list has every screen, and every reference picture points at a part of it;
- every plain piece of wording in the prototype's own file is in the list, either under
  the screen it was read from or under "not reached";
- every piece of wording a module holds is either on a prototype screen, word for word,
  or written down in COPY.md with the reason it is not.

They read files only. They do not open the prototype in a browser (design/copy_crawl.py did
that once, by hand) and they cannot see the Kotlin drafts or the real app.
"""
import ast
import html
import pathlib
import re
import unittest

HERE = pathlib.Path(__file__).resolve().parent
COPY = HERE / 'design' / 'COPY.md'
PROTOTYPE = HERE / 'design' / 'prototype.html'
START, END = '<!-- read from the prototype: start -->', '<!-- read from the prototype: end -->'
REASONS = ('differs', 'not compared', 'built from parts', 'later decision', 'no such state')

SCREENS = ('Always there', 'Home', 'Intelligence', 'News', 'Act', 'Chat', 'Project chat', 'Meeting page', 'Deal page',
           'Portfolio company page', 'Funded company page', 'Investor page', 'Person page', 'Colleague page',
           'Trip page', 'Family or friend page', 'Pipeline and portfolio', 'Prospects', 'Records check',
           'Calendar and trips', 'Family and friends', 'Investment check', 'Money', 'Health', 'Toasts')


def cells(line):
    return [c.strip().replace('\\|', '|').replace('\\\\', '\\') for c in re.split(r'(?<!\\)\|', line)[1:-1]]


def read_copy():
    """Returns (sections, rows): rows are (section, kind, words) read from the prototype part."""
    text = COPY.read_text()
    block = text[text.index(START):text.index(END)]
    rows, section = [], None
    for line in block.split('\n'):
        if line.startswith('### '):
            section = line[4:].strip()
        elif line.startswith('| ') and not line.startswith('| Kind |') and not line.startswith('|---'):
            c = cells(line)
            rows.append((section, c[0], c[1]))
    return sorted({r[0] for r in rows}), rows


def hand_table(heading):
    """Rows of the hand-written table under a '## ' heading, without its two header lines."""
    text = COPY.read_text()
    part = text[text.index('## ' + heading):]
    part = part[:part.index('\n## ', 3)] if '\n## ' in part[3:] else part
    return [cells(l) for l in part.split('\n') if l.startswith('| ')][1:]


def flat(text):
    return re.sub(r'\d+', '#', html.unescape(text).replace('`', "'")).strip()


def is_wording(v):
    """Wording Taylor could read: it starts with a capital letter and has small letters, or it is a piece
    that starts with a filled-in value or a mark (%d funded; · resets %s) and has a word in it.
    Not checked: pieces that start with a small letter (file headings, word lists, 'this week')."""
    if re.match(r'[A-Z“]', v) and re.search(r'[a-z]', v) and not re.search(r'\\[bdw]|\(\?|\)\?', v):
        return True
    return bool(re.match(r'(%[sd]|[.·,])', v) and re.search(r'[a-z]{3}', re.sub(r'%\w', '', v)))


def module_words():
    """(file name, words) for every piece of wording a module holds, leaving out docstrings, error
    messages and text handed to re."""
    found = []
    files = [p for folder in (HERE, HERE / 'tools') for p in sorted(folder.glob('*.py'))]
    for path in files:
        if path.name.startswith('test_') or path.name == '__init__.py':
            continue
        tree = ast.parse(path.read_text())
        skip = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node):
                skip.add(id(node.body[0].value))
            raised = isinstance(node, ast.Raise)
            called = isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and (
                isinstance(node.func.value, ast.Name) and node.func.value.id == 're')
            if raised or called:
                skip.update(id(c) for c in ast.walk(node) if isinstance(c, ast.Constant))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
                v = node.value.strip()
                if is_wording(v):
                    found.append((path.name, v))
    return sorted(set(found))


def shown(words, lines, pieces):
    """True when the prototype shows these words: a whole line, or a whole part of a line between
    middle dots, or (four words or more) a sentence inside a line. %s and %d stand for whatever the
    prototype put there."""
    w = flat(words)
    long = len(re.sub(r'%\w', '', w).split()) >= 4  # four words or more may also be one sentence of a longer line
    if '%' not in w:
        return w in lines or w in pieces or (long and any(w in l for l in lines))
    pattern = re.sub(r'%[sd]', '.+', re.escape(w).replace('%%', '%'))
    if any(re.fullmatch(pattern, l) for l in lines | pieces):
        return True
    return long and any(re.search(pattern, l) for l in lines)


def literals():
    """Plain wording in the prototype's own file: text between tags in its script, and toast words,
    with nothing filled in by the script."""
    text = PROTOTYPE.read_text()
    script = text[text.index('<script'):]
    found = set(re.findall(r">([^<>`${}'\"=;&\[]*[A-Za-z]{3}[^<>`${}'\"=;&\[]*)<", script))
    found |= set(re.findall(r"toast\('([^'$]+)'", script))
    return sorted({flat(f) for f in found if flat(f)})


class CopyList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections, cls.rows = read_copy()
        cls.lines = {flat(r[2]) for r in cls.rows}
        cls.pieces = {p.strip() for l in cls.lines for p in l.split(' · ')}
        cls.everything = ' \n '.join(sorted(cls.lines))

    def test_every_screen_has_its_part(self):
        for name in SCREENS:
            self.assertIn(name, self.sections, name)

    def test_no_part_is_empty_and_no_row_is_blank(self):
        for section, kind, words in self.rows:
            self.assertTrue(section and kind and words, (section, kind, words))

    def test_the_sheets_are_there(self):
        sheets = [s for s in self.sections if s.startswith('Sheet: ')]
        for title in ('Add', 'Search', 'Status', 'Projects', 'Routines', 'Usage', 'Connections', 'Add to chat',
                      'Morning Briefing', 'Habits', 'Log a meal', 'Log a workout'):
            self.assertIn('Sheet: ' + title, sheets)

    def test_known_words_are_filed_under_the_right_screen(self):
        have = {(s, k, w) for s, k, w in self.rows}
        for row in (('Always there', 'button', 'Leave a note'), ('Always there', 'spoken label', 'Profile and status'),
                    ('Home', 'title', 'Good morning'), ('Home', 'title', 'This afternoon'),
                    ('Home', 'title', 'Wrap up the day'), ('Home', 'heading', 'Reach out today'),
                    ('Chat', 'placeholder', 'Ask Treehouse'), ('Toasts', 'toast', 'Note saved'),
                    ('Toasts', 'toast button', 'Undo'), ('Meeting page', 'heading', 'Bring up'),
                    ('Meeting page', 'button', 'Record recap')):
            self.assertIn(row, have)

    def test_the_offline_banner_is_word_for_word(self):
        self.assertIn(flat('Mac offline since 12:06 PM. Showing saved information. '
                           'New messages will wait and send once.'), self.lines)

    def test_every_reference_picture_points_at_a_part_that_exists(self):
        table = {r[0].strip('`'): r[2] for r in hand_table('Where each reference picture')}
        pictures = sorted(p.name for p in (HERE / 'design' / 'screens').glob('*.png'))
        self.assertEqual(len(pictures), 43)
        self.assertEqual(sorted(table), pictures)
        for picture, parts in table.items():
            for part in parts.split('; '):
                self.assertIn(part, self.sections, (picture, part))

    def test_plain_wording_in_the_prototype_file_is_all_in_the_list(self):
        # Reached and read from the screen, or written down under "not reached": never silently missing.
        missing = [w for w in literals() if w not in self.everything]
        self.assertEqual(missing, [])

    def test_not_reached_is_only_what_was_not_reached(self):
        reached = {flat(w) for s, k, w in self.rows if s != 'In the prototype file but not reached'}
        for s, k, w in self.rows:
            if s == 'In the prototype file but not reached':
                self.assertNotIn(flat(w), reached, w)


class ModuleWording(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, rows = read_copy()
        cls.lines = {flat(r[2]) for r in rows}
        cls.pieces = {p.strip() for l in cls.lines for p in l.split(' · ')}
        cls.words = module_words()
        cls.noted = {(r[0].strip('`'), r[1]): r for r in hand_table('Words in the modules that the prototype does not show')}

    def test_the_sweep_finds_the_wording(self):
        for row in (('capture_route.py', 'Task or reminder'), ('daily_habits.py', 'Morning walk in sunlight'),
                    ('deal_stage.py', 'Closed. Ready to move to Portfolio'), ('news_feed.py', 'No stories right now.')):
            self.assertIn(row, self.words)
        self.assertGreater(len(self.words), 250)

    def test_every_module_word_is_on_a_prototype_screen_or_written_down(self):
        loose = [(f, w) for f, w in self.words
                 if not shown(w, self.lines, self.pieces) and (f, w.replace('`', "'")) not in self.noted]
        self.assertEqual(loose, [])

    def test_nothing_written_down_is_out_of_date(self):
        words = {(f, w.replace('`', "'")) for f, w in self.words}
        for (f, w), row in self.noted.items():
            self.assertIn((f, w), words, 'no longer in the module: %s, %s' % (f, w))
            self.assertFalse(shown(w, self.lines, self.pieces), 'now on a prototype screen: %s, %s' % (f, w))

    def test_every_note_gives_one_of_the_reasons(self):
        for row in self.noted.values():
            self.assertIn(row[2], REASONS, row)
            if row[2] == 'differs':
                self.assertTrue(row[3], 'say what the prototype shows instead: %r' % (row,))
                self.assertTrue(any(flat(row[3]) in line for line in self.lines),
                                'the quoted line is not one the prototype shows: %r' % (row,))

    def test_the_decided_wording_matches_the_prototype(self):
        for f, w in (('capture_route.py', 'Meal'), ('daily_habits.py', 'Read 20 min'),
                     ('deal_stage.py', 'Underwriting and loan docs'), ('class_suggestion.py', 'View class'),
                     ('deal_stage.py', 'Closed. Ready to move to Portfolio')):
            self.assertTrue(shown(w, self.lines, self.pieces), (f, w))

    def test_a_filled_in_line_is_matched_and_a_near_miss_is_not(self):
        lines, pieces = {flat('Habits 2/5'), flat('Led by Tidewater Ventures')}, set()
        self.assertTrue(shown('Habits %d/%d', lines, pieces))
        self.assertTrue(shown('Led by %s', lines, pieces))
        self.assertFalse(shown('Lead by %s', lines, pieces))
        self.assertFalse(shown('Habits', lines, pieces))
        self.assertTrue(shown('Sent', {'x'}, {'Sent'}))


if __name__ == '__main__':
    unittest.main()
