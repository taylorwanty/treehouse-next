"""Reading checks on HANDOFF_FOR_PUNCH.md, so the handoff cannot fall behind the code:
every module is in it once, every file it names exists, and every
piece with guesses in ASSUMPTIONS.md is covered. Passing says nothing about the real app."""
import re
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parent
TEXT = (HERE / 'HANDOFF_FOR_PUNCH.md').read_text()
ROWS = re.findall(r'^\| (\d+) \| `([\w/]+\.py)` \| (\d+) \|', TEXT, re.M)


def modules():
    files = [p for folder in (HERE, HERE / 'tools') for p in sorted(folder.glob('*.py'))]
    return {('tools/' if p.parent.name == 'tools' else '') + p.name: p for p in files
            if not p.name.startswith('test_') and p.name != '__init__.py'}


class Handoff(TestCase):
    def test_every_module_has_one_row_and_no_row_names_a_missing_file(self):
        self.assertEqual(sorted(name for _, name, _ in ROWS), sorted(modules()),
                         'Add a row for the new module to HANDOFF_FOR_PUNCH.md (or remove the row of one that is gone).')

    def test_rows_are_numbered_in_order(self):
        self.assertEqual([int(n) for n, _, _ in ROWS], list(range(1, len(ROWS) + 1)))

    def test_the_pure_rules_group_really_takes_no_reader(self):
        group = TEXT.split('### A.')[1].split('### B.')[0]
        for name in re.findall(r'`(\w+\.py)`', group):
            self.assertFalse('read_' in (HERE / name).read_text(), name + ' takes a reader; it belongs in a later group')

    def test_readers_named_in_group_b_are_the_modules_own(self):
        group = TEXT.split('### B.')[1].split('### C.')[0]
        for line in group.splitlines():
            found = re.match(r'\| \d+ \| `(\w+\.py)` \| \d+ \| ([^|]*) \|', line)
            if not found:
                continue
            source = (HERE / found.group(1)).read_text()
            named = set(re.findall(r'`(read_\w+)`', found.group(2)))
            takes = set(re.findall(r'\b(read_\w+)(?=[,)=])', ' '.join(re.findall(r'^def [a-z]\w*\(([^)]*)\)', source, re.M))))
            self.assertEqual(named, takes, found.group(1))

    def test_every_file_it_names_exists(self):
        for name in set(re.findall(r'`([\w/]+\.(?:py|md|kt|html))`', TEXT)):
            if name.startswith(('release/', 'tests/')) or name in ('api.py', 'habits_shadow.py', 'habits_routes.py',
                                                                  'CaptureRouting.kt'):
                continue  # files of the real app, named so Punch can find them
            self.assertTrue((HERE / name).exists(), name)

    def test_every_piece_with_guesses_is_covered(self):
        headings = re.findall(r'^## ([\w/]+\.py)$', (HERE / 'ASSUMPTIONS.md').read_text(), re.M)
        self.assertTrue(headings)
        for name in headings:
            self.assertIn('`%s`' % name, TEXT, name)

    def test_caesar_pieces_are_in_the_caesar_group_and_nowhere_else(self):
        caesar = sorted(name for name, path in modules().items()
                        if path.read_text().startswith('"""Unmounted Caesar '))
        group = TEXT.split('### D.')[1].split('### E.')[0]
        self.assertEqual(sorted(re.findall(r'^\| \d+ \| `([\w/]+\.py)`', group, re.M)), caesar)

    def test_it_keeps_the_status_words(self):
        self.assertIn('written and logic-tested', TEXT)
        self.assertIn('Pixel-verified', TEXT)
        for line in TEXT.splitlines():
            if re.search(r'\b(is|are) (done|working)\b', line):
                self.fail('claims too much: ' + line)
