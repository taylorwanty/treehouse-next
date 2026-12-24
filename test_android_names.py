"""Reading checks from the second pass over the Kotlin drafts (Dec 24). See "Android drafts, second
pass" in ASSUMPTIONS.md.

The drafts were read against the Dec 18 reference branch of treehouse-android
(card/dynamic-home-polish2-20261218, f22d1c4). That repository is not available to these tests, so
what the reference branch declares is written down here as it was read, and the tests hold the
drafts to it: they may lean on these app names and no others. Passing does not mean the Kotlin
builds. It has never been compiled.
"""
import re
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parent
MAIN = sorted((HERE / 'android' / 'app' / 'src' / 'main').rglob('*.kt'))
TESTS = sorted((HERE / 'android' / 'app' / 'src' / 'test').rglob('*.kt'))

# What the reference branch declares, as read on Dec 24. Each is in the app's own code.
APP_IMPORTS = {
    'com.m57.hermescontrol.ui.common.ExpressiveButton',        # ui/common/ExpressiveButtons.kt: (onClick, ..., content)
    'com.m57.hermescontrol.ui.common.ExpressiveTextButton',    # the same file and shape
    'com.m57.hermescontrol.ui.chat.MAX_CHAT_ATTACHMENT_BYTES',  # ui/chat/AttachmentBase64Encoder.kt: internal const, 10 MB
    # Not the app's: the draft tokens file in this repository (design tokens, Dec 24), used by the match passes.
    'com.m57.hermescontrol.theme.TreehouseTokens',
}
SAME_PACKAGE = {
    'AgentRoute': {'PUNCH', 'CAESAR'},            # ui/shell/PunchShell.kt: enum (label, profileId, detail)
    'V83ShellMode': {'ALL', 'WORK', 'PERSONAL'},  # ui/shell/V83ShellState.kt: internal enum (label)
    'CommandCard': set(),                         # ui/shell/TodayScreenContent.kt: internal (title, content)
}
AGENT_FIELDS = {'label', 'profileId', 'detail'}
BUTTON_ARGUMENTS = {'onClick', 'modifier', 'enabled', 'shape', 'colors', 'elevation', 'border', 'contentPadding',
                    'interactionSource'}
TOP = re.compile(r'^(?:@[\w().":= ,]+\s+)*((?:public |internal |private )?)'
                 r'(?:const |data |enum |sealed |inline |suspend |fun )*(?:class|object|interface|typealias|fun|val|var)\s+'
                 r'(?:<[^>]*>\s*)?(?:[\w.<>?, ]+\.)?`?(\w+)', re.M)


def code(path):
    """The file without comments or the insides of its strings."""
    text = re.sub(r'/\*.*?\*/', '', path.read_text(encoding='utf-8'), flags=re.S)
    text = re.sub(r'//.*', '', text)
    return re.sub(r'"(\\.|\$\{[^}]*\}|[^"\\])*"', '""', text)


class Names(TestCase):
    def test_there_are_the_47_drafts(self):
        """And, since the design tokens (Dec 24), one file beside them in the theme package."""
        shell = [p for p in MAIN if p.parent.name == 'shell']
        # 22 and 11, and the 7 and 1 the match pass on companies and deals added, and the 4 and 2 the sheets and status pass added (Dec 24).
        # And the 6 and 3 the match pass on Act, News and Chat added (Dec 24).
        # And the 6 and 1 the match pass on the personal pages added (Dec 24).
        # And the 4 and 2 of the calendar's "Today and next" and Family and friends (Dec 24).
        # And the 3 and 1 of Health's Training and Food views (Dec 24).
        # And the 2 and 1 of the trip page (Dec 24).
        self.assertEqual((len(shell), len(TESTS)), (22 + 7 + 4 + 6 + 6 + 4 + 3 + 2, 11 + 1 + 2 + 3 + 1 + 2 + 1 + 1))
        self.assertEqual([p.name for p in MAIN if p not in shell], ['TreehouseTokens.kt'])

    def test_the_only_app_code_imported_is_what_the_reference_branch_declares(self):
        found = set()
        for path in MAIN + TESTS:
            found |= {i for i in re.findall(r'^import\s+(\S+)', code(path), re.M) if i.startswith('com.m57.')}
        self.assertEqual(found, APP_IMPORTS)

    def test_every_other_import_is_compose_serialization_java_or_junit(self):
        for path in MAIN + TESTS:
            for name in re.findall(r'^import\s+(\S+)', code(path), re.M):
                self.assertTrue(name.startswith(('androidx.compose.', 'kotlinx.serialization.', 'java.time.',
                                                 'java.util.Locale', 'org.junit.', 'com.m57.')),
                                '%s imports %s' % (path.name, name))

    def test_no_top_level_name_is_declared_twice(self):
        """Every draft is in one package, so two files declaring one name would not build."""
        seen = {}
        for path in MAIN + TESTS:
            for visibility, name in TOP.findall(code(path)):
                if visibility.strip() == 'private':
                    continue  # private to its file
                self.assertNotIn(name, seen, '%s and %s both declare %s' % (path.name, seen.get(name), name))
                seen[name] = path.name
        self.assertGreater(len(seen), 120)

    def test_no_draft_redeclares_an_app_name_it_leans_on(self):
        for path in MAIN + TESTS:
            declared = {name for _, name in TOP.findall(code(path))}
            self.assertEqual(declared & (set(SAME_PACKAGE) | {'ExpressiveButton', 'ExpressiveTextButton'}), set(),
                             path.name)

    def test_the_two_app_enums_are_used_only_with_the_entries_they_have(self):
        for path in MAIN + TESTS:
            text = code(path)
            for enum, entries in (('AgentRoute', SAME_PACKAGE['AgentRoute']),
                                  ('V83ShellMode', SAME_PACKAGE['V83ShellMode'])):
                used = set(re.findall(r'\b%s\.(\w+)' % enum, text))
                self.assertLessEqual(used, entries | {'entries'}, '%s uses %s.%s' % (path.name, enum, used - entries))

    def test_an_agent_is_only_asked_for_a_field_it_has(self):
        """Wherever a draft holds an AgentRoute in a value called agent, active or chosen."""
        for path in MAIN:
            text = re.sub(r'//.*', '', path.read_text(encoding='utf-8'))  # strings kept: "${agent.label}"
            if 'AgentRoute' not in text:
                continue
            for holder in ('agent', 'active', 'chosen'):
                if not re.search(r'\b%s\s*:\s*AgentRoute' % holder, text):
                    continue
                used = set(re.findall(r'\b%s\.(\w+)' % holder, text))
                self.assertLessEqual(used, AGENT_FIELDS | {'name', 'ordinal'}, '%s: %s.%s' % (path.name, holder, used))

    def test_buttons_are_called_with_arguments_the_app_buttons_take(self):
        for path in MAIN:
            for arguments in re.findall(r'\b(?:Button|TextButton)\(([^)]*)\)', code(path)):
                named = set(re.findall(r'\b(\w+)\s*=', re.sub(r'\{.*', '', arguments)))
                self.assertLessEqual(named, BUTTON_ARGUMENTS, '%s: %s' % (path.name, arguments))

    def test_a_card_is_always_given_a_title_and_a_body(self):
        for path in MAIN:
            for call in re.findall(r'\bCommandCard\(([^)]*)\)\s*(.)', code(path)):
                self.assertTrue(call[0].strip() and ',' not in re.sub(r'\([^)]*\)', '', call[0]), path.name)
                self.assertEqual(call[1], '{', path.name)

    def test_nothing_public_hands_out_a_type_that_is_internal(self):
        """A public declaration that mentions an internal type does not build."""
        everything = '\n'.join(code(p) for p in MAIN)
        internal = set(re.findall(r'\binternal\s+(?:data\s+|enum\s+|sealed\s+)?(?:class|object|interface)\s+(\w+)',
                                  everything)) | {'V83ShellMode'}
        for path in MAIN:
            for block in re.findall(r'^(?:@[\w()."= ,]+\s+)*(?:data |enum |sealed )?(?:class|fun|val|object)\s+\w+'
                                    r'[^\n]*(?:\n(?!\S)[^\n]*)*', code(path), re.M):
                head = block.split('{')[0]
                self.assertEqual({n for n in internal if re.search(r'\b%s\b' % n, head)}, set(),
                                 '%s: %s' % (path.name, block.split('\n')[0][:60]))

    def test_the_notes_keep_the_status_words(self):
        notes = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
        section = notes.split('## Android drafts, second pass')[1].split('\n## ')[0]
        self.assertIn('not compiled', section)
        self.assertIn('f22d1c4', section)
        for claim in ('builds', 'compiles', 'is working', 'works on'):
            self.assertNotIn(' it %s' % claim, section)
