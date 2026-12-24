"""Reading checks for the separate preview app (android/preview, Dec 24) and tests for the tool
that writes its list. Nothing here builds or runs Android code: the module has never been compiled.
The checks hold it to its limits: its own app id and name, made-up data only, no network
permission, none of the real app's code, and a list that points only at previews that exist.
"""
import importlib.util
import re
import tempfile
from pathlib import Path
from unittest import TestCase


HERE = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location('preview_list', HERE / 'android' / 'preview' / 'preview_list.py')
m = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(m)
PREVIEW = HERE / 'android' / 'preview'
SOURCES = sorted((PREVIEW / 'src').rglob('*.kt'))
BUILD = (PREVIEW / 'build.gradle.kts').read_text(encoding='utf-8')
MANIFEST = (PREVIEW / 'src' / 'main' / 'AndroidManifest.xml').read_text(encoding='utf-8')
GUIDE = (HERE / 'android' / 'PREVIEW_APP.md').read_text(encoding='utf-8')
ENTRIES = m.ENTRIES.read_text(encoding='utf-8')

# Names in the version catalog of the Dec 18 reference branch (f22d1c4), as read on Dec 24.
CATALOG_PLUGINS = {'android.application', 'compose.compiler', 'kotlin.serialization'}
CATALOG_LIBRARIES = {'androidx.compose.bom', 'androidx.core.ktx', 'androidx.activity.compose', 'androidx.compose.ui',
                     'androidx.compose.ui.tooling.preview', 'androidx.compose.ui.tooling', 'androidx.compose.material3',
                     'androidx.compose.material.icons.extended', 'kotlinx.serialization.json'}

SAMPLE = '''package com.example.screens

// @Preview(name = "In a comment")
@Preview(name = "One, with a comma", widthDp = 412)
@Composable
private fun OnePreview() = Page(1)

@Preview
@Composable
internal fun TwoPreview() { Page(2) }

@Preview(name = "Light")
@Preview(name = "Dark", uiMode = 32)
@Composable
fun ThreePreview() {}

@Preview(name = "Needs a value")
@Composable
private fun FourPreview(@PreviewParameter(Things::class) thing: String) {}

@Composable
internal fun NotAPreview() {}
'''


class FindingPreviews(TestCase):
    def test_it_finds_each_preview_with_its_name_and_where_it_lives(self):
        found = m.find_previews(SAMPLE, 'SampleContent.kt')
        self.assertEqual([(e['title'], e['function']) for e in found['shown']],
                         [('One, with a comma', 'OnePreview'), ('TwoPreview', 'TwoPreview'), ('Light', 'ThreePreview')])
        self.assertEqual(found['shown'][0]['target'], 'com.example.screens.SampleContentKt.OnePreview')

    def test_a_preview_that_takes_arguments_is_reported_not_listed(self):
        self.assertEqual(m.find_previews(SAMPLE, 'SampleContent.kt')['skipped'], ['FourPreview'])

    def test_a_preview_in_a_comment_and_a_plain_composable_are_not_listed(self):
        functions = [e['function'] for e in m.find_previews(SAMPLE, 'SampleContent.kt')['shown']]
        self.assertNotIn('NotAPreview', functions)
        self.assertEqual(len(functions), 3)

    def test_a_file_with_no_package_or_a_renamed_class_is_refused(self):
        with self.assertRaises(ValueError):
            m.find_previews('@Preview\n@Composable\nfun A() {}', 'A.kt')
        with self.assertRaises(ValueError):
            m.find_previews('@file:JvmName("Other")\npackage a.b\n', 'A.kt')

    def test_groups_are_named_from_the_file(self):
        self.assertEqual(m.group_of('ActContent.kt'), 'Act')
        self.assertEqual(m.group_of('ChatBoxContent.kt'), 'Chat Box')
        self.assertEqual(m.group_of('CompaniesDealsPreviews.kt'), 'Companies Deals')
        self.assertEqual(m.group_of('Content.kt'), 'Content')

    def test_collect_walks_a_folder_and_lists_every_file(self):
        with tempfile.TemporaryDirectory() as folder:
            deep = Path(folder) / 'com' / 'example'
            deep.mkdir(parents=True)
            (deep / 'SampleContent.kt').write_text(SAMPLE, encoding='utf-8')
            (deep / 'SampleRules.kt').write_text('package com.example.screens\n', encoding='utf-8')
            files, entries, skipped = m.collect(Path(folder))
        self.assertEqual(files, ['com/example/SampleContent.kt', 'com/example/SampleRules.kt'])
        self.assertEqual([e['group'] for e in entries], ['Sample'] * 3)
        self.assertEqual(skipped, ['com/example/SampleContent.kt: FourPreview'])

    def test_what_it_writes_is_plain_kotlin_with_awkward_text_escaped(self):
        source = m.entries_source([{'group': 'A', 'title': 'Costs $5 "today"', 'target': 'a.BKt.C'}])
        self.assertIn('PreviewEntry("A", "Costs \\$5 \\"today\\"", "a.BKt.C"),', source)
        self.assertTrue(source.startswith('package com.taylorwanty.treehouse.preview\n'))
        self.assertIn('not compiled', source)
        self.assertEqual(m.drafts_source(['a/B.kt']).splitlines()[-1], 'a/B.kt')

    def test_the_tool_touches_only_this_repository(self):
        text = Path(m.__file__).read_text(encoding='utf-8')
        for word in ('urllib', 'requests', 'socket', 'subprocess', 'http://', 'https://', 'os.environ'):
            self.assertNotIn(word, text)
        self.assertEqual(m.DRAFTS, HERE / 'android' / 'app' / 'src' / 'main' / 'java')
        self.assertEqual(m.PREVIEW, PREVIEW)


class TheListPointsAtRealPreviews(TestCase):
    def listed(self):
        return re.findall(r'PreviewEntry\("((?:\\.|[^"\\])*)", "((?:\\.|[^"\\])*)", "([\w.]+)"\),', ENTRIES)

    def test_every_line_names_a_preview_that_exists_and_takes_no_arguments(self):
        listed = self.listed()
        self.assertGreater(len(listed), 50)
        for _, title, target in listed:
            package_and_file, function = target.rsplit('.', 1)
            package, file_class = package_and_file.rsplit('.', 1)
            self.assertTrue(file_class.endswith('Kt'), target)
            path = m.DRAFTS / package.replace('.', '/') / (file_class[:-2] + '.kt')
            self.assertTrue(path.is_file(), target)
            text = m.without_comments(path.read_text(encoding='utf-8'))
            self.assertRegex(text, r'@Preview[^\n]*\n(?:@[^\n]*\n)*(?:private |internal )?fun %s\(\)' % function, title)

    def test_no_screen_is_listed_twice(self):
        targets = [target for _, _, target in self.listed()]
        self.assertEqual(len(targets), len(set(targets)))

    def test_the_file_list_holds_only_drafts_that_exist_and_every_listed_preview_file(self):
        files = [line for line in m.LIST.read_text(encoding='utf-8').splitlines() if line and not line.startswith('#')]
        self.assertEqual(len(files), len(set(files)))
        for line in files:
            self.assertTrue((m.DRAFTS / line).is_file(), line)
            self.assertTrue(line.startswith('com/m57/hermescontrol/'), line)
        self.assertIn('com/m57/hermescontrol/theme/TreehouseTokens.kt', files)
        for _, _, target in self.listed():
            package, file_class = target.rsplit('.', 1)[0].rsplit('.', 1)
            self.assertIn('%s/%s.kt' % (package.replace('.', '/'), file_class[:-2]), files)

    def test_the_screens_of_the_frozen_design_are_on_the_list(self):
        titles = ' | '.join(title for _, title, _ in self.listed())
        for words in ('Act, commitments', 'News, portfolio', 'Chat, all, empty', 'Add to chat', 'Project chat'):
            self.assertIn(words, titles)


class ItsOwnAppWithNoWayOut(TestCase):
    def test_its_own_id_and_name(self):
        self.assertEqual(re.findall(r'applicationId = "([^"]+)"', BUILD), ['com.taylorwanty.treehouse.preview'])
        self.assertTrue(re.search(r'namespace = "[\w.]+\.preview"', BUILD))
        self.assertIn('android:label="Treehouse Preview"', MANIFEST)
        self.assertNotIn('com.taylorwanty.punchcaesar', BUILD)  # the real app's id on the reference branch
        self.assertNotIn('applicationIdSuffix', BUILD)

    def test_it_asks_for_no_permission(self):
        self.assertEqual(re.findall(r'<uses-permission[^>]*>', MANIFEST),
                         ['<uses-permission android:name="android.permission.INTERNET" tools:node="remove" />'])
        for word in ('usesCleartextTraffic', 'networkSecurityConfig', '<service', '<receiver', '<provider',
                     'android.permission.ACCESS', 'READ_', 'WRITE_'):
            self.assertNotIn(word, MANIFEST)
        self.assertEqual(MANIFEST.count('<activity'), 1)
        self.assertIn('android:allowBackup="false"', MANIFEST)

    def test_no_source_reaches_a_network_a_file_or_an_account(self):
        self.assertEqual(len(SOURCES), 5)
        for path in SOURCES:
            low = '\n'.join(line for line in path.read_text(encoding='utf-8').lower().splitlines()
                            if not line.lstrip().startswith(('//', '/*', '*')))
            for word in ('retrofit', 'okhttp', 'httpurlconnection', 'http://', 'https://', 'socket', 'java.net',
                         'java.io', 'contentresolver', 'sharedpreferences', 'accountmanager', 'webview', 'api/plugins',
                         'workmanager', 'scopedpunchservice', 'scopedpersonaltasksservice'):
                self.assertNotIn(word, low, '%s mentions %s' % (path.name, word))

    def test_the_only_thing_it_starts_is_the_preview_of_a_listed_screen(self):
        activity = (m.ENTRIES.parent / 'PreviewListActivity.kt').read_text(encoding='utf-8')
        self.assertEqual(activity.count('startActivity('), 1)
        self.assertIn('Intent(this@PreviewListActivity, PreviewActivity::class.java).putExtra(PREVIEW_TARGET_KEY, entry.target)', activity)
        self.assertEqual(activity.count('Intent('), 1)
        self.assertIn('PREVIEW_ENTRIES', activity)

    def test_it_uses_no_signing_key_and_no_secret(self):
        for word in ('signingConfig', 'PUNCH_CAESAR_SIGNING_PROPERTIES', 'KEYSTORE', 'System.getenv', 'password',
                     'buildConfigField', 'gradleProperty'):
            self.assertNotIn(word, BUILD)

    def test_it_builds_from_the_reference_catalog_and_nothing_new(self):
        plugins = set(re.findall(r'alias\(libs\.plugins\.([\w.]+)\)', BUILD))
        self.assertEqual(plugins, CATALOG_PLUGINS)
        libraries = set(re.findall(r'libs\.((?:androidx|kotlinx)[\w.]+)\)', BUILD))
        self.assertEqual(libraries, CATALOG_LIBRARIES)
        for word in ('retrofit', 'okhttp', 'coil', 'room', 'ksp', 'firebase', 'maven(', 'repositories'):
            self.assertNotIn(word, BUILD.lower())

    def test_it_takes_only_the_listed_drafts_from_the_app(self):
        self.assertIn('from(rootProject.file("app/src/main/java")) { include(draftFiles) }', BUILD)
        self.assertIn('file("drafts.txt")', BUILD)
        self.assertNotIn('project(":app")', BUILD)
        self.assertIn('tasks.named("preBuild") { dependsOn(syncDrafts) }', BUILD)


class TheStandIns(TestCase):
    def test_they_cover_exactly_the_app_names_the_drafts_lean_on(self):
        import test_android_names as names
        declared = {}
        for path in SOURCES:
            text = path.read_text(encoding='utf-8')
            package = re.search(r'^package ([\w.]+)', text, re.M).group(1)
            if not package.startswith('com.m57.'):
                continue
            self.assertIn('FOR THE PREVIEW APP ONLY', text, path.name)
            self.assertIn('f22d1c4', text, path.name)
            for name in re.findall(r'^(?:@Composable\n)?(?:internal )?(?:enum class|const val|fun) (\w+)', text, re.M):
                declared[name] = package
        wanted = {i.rsplit('.', 1)[1]: i.rsplit('.', 1)[0] for i in names.APP_IMPORTS if not i.endswith('TreehouseTokens')}
        wanted.update({name: 'com.m57.hermescontrol.ui.shell' for name in names.SAME_PACKAGE})
        self.assertEqual(declared, wanted)

    def test_the_agents_and_modes_are_as_read_from_the_reference_branch(self):
        import test_android_names as names
        text = (PREVIEW / 'src/main/java/com/m57/hermescontrol/ui/shell/PreviewStandIns.kt').read_text(encoding='utf-8')
        self.assertIn('enum class AgentRoute(val label: String, val profileId: String, val detail: String)', text)
        self.assertIn('PUNCH("Punch", "default", "Operations agent")', text)
        self.assertIn('CAESAR("Caesar", "personal-agent", "Personal agent")', text)
        self.assertEqual(set(re.findall(r'^    (ALL|WORK|PERSONAL)\(', text, re.M)), names.SAME_PACKAGE['V83ShellMode'])
        self.assertEqual({'label', 'profileId', 'detail'}, names.AGENT_FIELDS)
        self.assertEqual(set(re.findall(r'^    (\w+)\("', text, re.M)),
                         names.SAME_PACKAGE['AgentRoute'] | names.SAME_PACKAGE['V83ShellMode'])

    def test_the_buttons_take_the_arguments_the_drafts_may_pass(self):
        import test_android_names as names
        text = (PREVIEW / 'src/main/java/com/m57/hermescontrol/ui/common/PreviewStandInButtons.kt').read_text(encoding='utf-8')
        for button in ('ExpressiveButton', 'ExpressiveTextButton'):
            head = text.split('fun %s(' % button)[1].split(') {')[0]
            self.assertEqual(set(re.findall(r'^    (\w+):', head, re.M)), names.BUTTON_ARGUMENTS | {'content'}, button)

    def test_no_stand_in_is_among_the_drafts(self):
        for path in SOURCES:
            self.assertFalse((m.DRAFTS / path.relative_to(PREVIEW / 'src' / 'main' / 'java')).exists(), path.name)
        for path in m.DRAFTS.rglob('*.kt'):
            self.assertNotIn('FOR THE PREVIEW APP ONLY', path.read_text(encoding='utf-8'), path.name)


class TheGuide(TestCase):
    def test_it_says_exactly_what_punch_runs(self):
        for line in ('python3 android/preview/preview_list.py', 'include(":preview")', './gradlew :preview:assembleDebug',
                     'adb install -r preview/build/outputs/apk/debug/preview-debug.apk', 'dump permissions'):
            self.assertIn(line, GUIDE)

    def test_it_keeps_the_status_words_and_names_what_is_unchecked(self):
        self.assertIn('**Not compiled.**', GUIDE)
        self.assertIn('None of these was tried.', GUIDE)
        for words in ('PreviewActivity', 'f22d1c4', 'Written from memory', 'java.directories.add'):
            self.assertIn(words, GUIDE)
        for word in ('done', 'working', 'verified'):
            self.assertIsNone(re.search(r'\b%s\b' % word, GUIDE.lower()), word)

    def test_it_states_the_limits(self):
        for words in ('com.taylorwanty.treehouse.preview', 'Treehouse Preview', 'Made-up data only', 'No network permission',
                      'never replaces or upgrades it', 'not Taylor\'s private signing key'):
            self.assertIn(words, GUIDE)
        self.assertIn('Nothing in this repository changes treehouse-android', GUIDE)
