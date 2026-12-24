"""Reading checks for design/TOKENS.md and the Kotlin tokens file (Dec 24).

They hold three things to each other: the CSS in design/prototype.html, the tables in design/TOKENS.md,
and android/.../theme/TreehouseTokens.kt. Passing means no value the prototype uses is missing and the
document and the Kotlin say the same. It does not mean the Kotlin builds (it has never been compiled),
and it says nothing about how a screen looks on the Pixel.

The Dec 18 reference branch of treehouse-android (f22d1c4) is not available to these tests, so its
theme values are written down here as they were read.
"""
import re
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).resolve().parent
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
TOKENS = (HERE / 'design' / 'TOKENS.md').read_text(encoding='utf-8')
KOTLIN_PATH = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'theme' / 'TreehouseTokens.kt'
KOTLIN = KOTLIN_PATH.read_text(encoding='utf-8')

CSS = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', PROTOTYPE, re.S)) + '\n' + \
    ';'.join(re.findall(r'style="([^"]*)"', PROTOTYPE))

# The dark theme of the reference branch, as read on Dec 24: theme/presets/PunchCaesarScheme.kt,
# theme/TreehouseIdentityColors.kt and, for the error colour, theme/presets/DefaultScheme.kt.
REFERENCE_COLORS = {
    'page': '#10251e', 'card': '#254236', 'line': '#355747', 'ink': '#f4f1e7', 'dim': '#a6bdad',
    'green': '#a3c481', 'workFill': '#2f6f9f', 'personal': '#c5a9ff', 'personalFill': '#67527e',
    'gold': '#e7c47f', 'red': '#ffb4ab', 'onFill': '#f4f1e7',
}
REFERENCE_SHAPES = {4, 8, 12, 16, 28}        # theme/Shapes.kt
REFERENCE_SPACING = {2, 6, 12, 18, 24, 36}   # theme/Spacing.kt, the values, not its comment
# The greens the prototype had before Taylor chose the lighter ones (design/NOTES.md).
DARKER_GREENS = ('#0a1813', '#10251e', '#17332a', '#254236', '#3a5a4b')


def declarations(names):
    """Every value the prototype's CSS gives a property whose name matches."""
    return [value for name, value in re.findall(r'([\w-]+)\s*:\s*([^;}{]+)', CSS) if re.fullmatch(names, name)]


def pixels(names):
    return {abs(int(n)) for value in declarations(names) for n in re.findall(r'(-?\d+)px', value)}


def section(title, text=TOKENS):
    return text.split('\n## %s\n' % title)[1].split('\n## ')[0]


def rows(title, text=None):
    """The table rows of one section as lists of cells, heading rows left out."""
    body = section(title) if text is None else text
    found = []
    for line in body.splitlines():
        if line.startswith('| `'):
            found.append([cell.strip() for cell in line.strip('|').split('|')])
    return found


def six(colour):
    """#fff and #FFFFFF both as #ffffff."""
    colour = colour.lower()
    return '#' + ''.join(c * 2 for c in colour[1:]) if len(colour) == 4 else colour


def kotlin_object(name):
    return re.search(r'\n    object %s \{\n(.*?)\n    \}' % name, KOTLIN, re.S).group(1)


def kotlin_values(name):
    return dict(re.findall(r'^        (?:const )?val (\w+) = (.*?)(?: //.*)?$', kotlin_object(name), re.M))


FIRST = ('Colours', 'Text', 'Corners', 'Spacing', 'Sizes and touch targets')
OBJECTS = {'Colours': 'Colors', 'Text': 'Type', 'Corners': 'Radius', 'Spacing': 'Space',
           'Sizes and touch targets': 'Sizes'}
WEIGHTS = {'400': 'FontWeight.Normal', '500': 'FontWeight.Medium', '700': 'FontWeight.Bold'}


class NothingInThePrototypeIsLeftOut(TestCase):
    def test_every_colour_in_the_prototype_is_in_the_document(self):
        found = set(re.findall(r'#[0-9a-fA-F]{3,8}\b', CSS)) | set(re.findall(r'(?:fill|stroke)="(#[0-9a-fA-F]{3,8})"', PROTOTYPE))
        self.assertGreater(len(found), 30)
        for colour in found:
            self.assertIn('`%s`' % colour.lower(), TOKENS, colour)

    def test_every_colour_variable_is_a_token_with_its_value(self):
        variables = dict(re.findall(r'--(\w+):(#[0-9a-f]{6})', CSS))
        self.assertEqual(len(variables), 13)
        in_table = {six(row[1].strip('`')): row[3] for row in rows('Colours')}
        for name, colour in variables.items():
            self.assertIn('`--%s`' % name, in_table.get(colour, ''), name)

    def test_every_text_size_and_weight_is_in_the_text_table(self):
        sizes = pixels(r'font(-size)?')
        self.assertEqual(sizes, {13, 14, 16, 17, 20, 21, 22, 26, 34})
        self.assertEqual(sizes, {int(re.match(r'`(\d+)px`', row[1]).group(1)) for row in rows('Text')})
        weights = set(re.findall(r'font-weight:(\d+)', CSS)) | set(re.findall(r'font:(\d+) ', CSS)) | {'400'}
        self.assertEqual(weights, {'400', '500', '700'})
        self.assertEqual(weights, {re.search(r'weight (\d+)', row[1]).group(1) for row in rows('Text')})

    def test_every_line_height_is_in_the_text_table(self):
        heights = {v.strip() for v in declarations(r'line-height')} | {'1.45'}
        self.assertEqual(heights, {re.search(r'line ([\d.]+)', row[1]).group(1) for row in rows('Text')})

    def test_every_corner_is_in_the_corners_table(self):
        corners = pixels(r'border-radius')
        self.assertEqual(corners, {int(row[1].strip('`px')) for row in rows('Corners') if 'px' in row[1]})
        self.assertIn('50%', ' '.join(declarations(r'border-radius')))
        self.assertIn('| `Radius.round` | `50%` | `CircleShape` |', section('Corners'))

    def test_every_spacing_step_is_in_the_spacing_table(self):
        steps = pixels(r'(padding|margin|gap)(-\w+)?') - {0}
        self.assertEqual(steps, {int(row[1].strip('`px')) for row in rows('Spacing')})

    def test_every_smallest_height_is_in_the_sizes_table(self):
        sizes = {int(row[1].strip('`px')) for row in rows('Sizes and touch targets') if 'px' in row[1]}
        self.assertLessEqual(pixels(r'min-height') - {0}, sizes)
        self.assertEqual(min(pixels(r'min-height') - {0}), 44)

    def test_every_fixed_width_height_border_and_offset_is_in_the_sizes_table(self):
        sizes = {int(row[1].strip('`px')) for row in rows('Sizes and touch targets') if 'px' in row[1]}
        fixed = pixels(r'(height|width|max-width|min-width|border(-top)?|outline(-offset)?|bottom)')
        self.assertLessEqual(fixed, sizes, fixed - sizes)
        self.assertIn(8, sizes)  # stroke-width of a health ring has no unit in the CSS
        self.assertIn('stroke-width:8', CSS)

    def test_the_two_opacities_and_two_fractions_are_listed(self):
        self.assertEqual(set(re.findall(r'opacity:(\.\d+)', PROTOTYPE)), {'.45', '.55'})
        self.assertEqual(set(re.findall(r'max-(?:width|height):(\d+%)', CSS)), {'84%', '88%'})
        listed = {row[1].strip('`') for row in rows('Sizes and touch targets') if 'px' not in row[1]}
        self.assertEqual(listed, {'.45', '.55', '84%', '88%'})


class TheDocumentAndTheKotlinAgree(TestCase):
    def test_every_row_is_in_the_kotlin_under_the_same_name(self):
        for title in FIRST:
            values = kotlin_values(OBJECTS[title])
            names = [row[0].strip('`') for row in rows(title)]
            self.assertEqual(len(names), len(set(names)), title)
            self.assertEqual([n.split('.')[0] for n in names], [OBJECTS[title]] * len(names))
            self.assertEqual([n.split('.')[1] for n in names], list(values), title)

    def test_colours_have_the_prototype_value(self):
        values = kotlin_values('Colors')
        for name, prototype, compose, _ in rows('Colours'):
            name = name.strip('`').split('.')[1]
            self.assertEqual('`%s`' % values[name], compose, name)
            if name == 'scrim':
                self.assertEqual((prototype, compose), ('`#0009`', '`Color(0x99000000)`'))  # 9 of 15 is 60%
            else:
                self.assertEqual(compose, '`Color(0xFF%s)`' % six(prototype.strip('`'))[1:].upper(), name)

    def test_no_two_colours_share_a_name_or_a_value(self):
        values = kotlin_values('Colors')
        self.assertEqual(len(values), 23)
        self.assertEqual(len(set(values.values())), 23)

    def test_text_styles_have_the_prototype_size_weight_and_line(self):
        values = kotlin_values('Type')
        for name, prototype, compose, _ in rows('Text'):
            name = name.strip('`').split('.')[1]
            size, weight, line = re.match(r'`(\d+)px`, weight (\d+), line ([\d.]+)$', prototype).groups()
            height = '%g' % round(int(size) * float(line), 2)
            self.assertEqual(compose, '`%s.sp`, `%s`, line `%s.sp`' % (size, WEIGHTS[weight], height), name)
            self.assertEqual(values[name], 'style(%s, %s, %s)' % (size, WEIGHTS[weight], height), name)

    def test_text_has_no_letter_spacing_and_the_phone_font(self):
        self.assertNotIn('letter-spacing', CSS)
        self.assertIn('Roboto', CSS)
        body = kotlin_object('Type')
        self.assertIn('letterSpacing = 0.sp', body)
        self.assertIn('fontFamily = FontFamily.Default', body)
        self.assertEqual(body.count('TextStyle('), 1)  # every style comes from the one helper

    def test_corners_spacing_and_sizes_are_the_same_number_of_dp(self):
        for title in ('Corners', 'Spacing', 'Sizes and touch targets'):
            values = kotlin_values(OBJECTS[title])
            for name, prototype, compose, _ in rows(title):
                name = name.strip('`').split('.')[1]
                self.assertEqual('`%s`' % values[name], compose, name)
                if 'px' in prototype:
                    self.assertEqual(compose, '`%s.dp`' % prototype.strip('`px'), name)

    def test_a_spacing_step_is_named_for_its_number(self):
        for name, value in kotlin_values('Space').items():
            self.assertEqual(value, '%s.dp' % name[1:], name)

    def test_fractions_are_the_prototype_numbers(self):
        values = kotlin_values('Sizes')
        self.assertEqual((values['disabledAlpha'], values['nowBarAlpha']), ('0.45f', '0.55f'))
        self.assertEqual((values['messageMaxFraction'], values['sheetMaxFraction']), ('0.84f', '0.88f'))

    def test_every_row_says_where_it_is_used(self):
        for title in FIRST:
            for row in rows(title):
                self.assertEqual(len(row), 4, row)
                self.assertTrue(row[3], row)


class TheLighterGreen(TestCase):
    def test_the_prototype_and_the_tokens_carry_the_lighter_values(self):
        values = kotlin_values('Colors')
        want = {'behind': '10241C', 'page': '17342A', 'well': '1F4236', 'card': '2E5142', 'line': '476B59'}
        for name, colour in want.items():
            self.assertEqual(values[name], 'Color(0xFF%s)' % colour)
            self.assertIn('#' + colour.lower(), CSS)

    def test_none_of_the_darker_greens_is_a_token(self):
        for colour in DARKER_GREENS:
            self.assertNotIn(colour, CSS)
            self.assertNotIn(colour[1:].upper(), KOTLIN)
            for row in rows('Colours'):
                self.assertNotIn(colour, row[1])

    def test_the_notes_still_record_the_change(self):
        notes = (HERE / 'design' / 'NOTES.md').read_text(encoding='utf-8')
        for colour in DARKER_GREENS:
            self.assertIn(colour, notes)


class AgainstTheReferenceTheme(TestCase):
    PART = TOKENS.split('\n## Against the theme on the Dec 18 reference branch\n')[1]

    def part(self, title):
        return self.PART.split('\n### %s\n' % title)[1].split('\n### ')[0]

    def test_it_names_the_branch_and_does_not_claim_the_current_app(self):
        self.assertIn('f22d1c4', self.PART)
        self.assertIn('read-only', self.PART)
        self.assertIn('2.4.36 to 2.4.40 were not seen', self.PART)

    def test_every_colour_has_a_line_and_an_honest_verdict(self):
        table = rows(None, self.part('Colours'))
        self.assertEqual([r[0] for r in table], [r[0] for r in rows('Colours')])
        prototype = {r[0]: six(r[1].strip('`')) for r in rows('Colours')}
        for name, value, _, reference, verdict in table:
            short = name.strip('`').split('.')[1]
            self.assertEqual(six(value.strip('`')), prototype[name], name)
            if short in REFERENCE_COLORS:
                self.assertEqual(reference.strip('`'), REFERENCE_COLORS[short], name)
                self.assertEqual(verdict, 'same' if prototype[name] == REFERENCE_COLORS[short] else 'differs', name)
            else:
                self.assertEqual((reference, verdict), ('none', 'missing'), name)

    def test_only_the_two_agent_fills_are_already_the_same(self):
        same = [r[0] for r in rows(None, self.part('Colours')) if r[4] == 'same']
        self.assertEqual(same, ['`Colors.workFill`', '`Colors.personalFill`'])

    def test_the_reference_greens_are_the_darker_ones_the_prototype_left(self):
        self.assertEqual(REFERENCE_COLORS['page'], DARKER_GREENS[1])
        self.assertEqual(REFERENCE_COLORS['card'], DARKER_GREENS[3])
        self.assertIn('before', self.PART.split('### Colours')[0])

    def test_text_lines_compare_real_tokens_and_none_is_called_the_same(self):
        styles = {r[0]: r for r in rows('Text')}
        for name, value, _, reference, verdict in rows(None, self.part('Text')):
            size, weight, line = re.match(r'`(\d+)px`, weight (\d+), line ([\d.]+)$', styles[name][1]).groups()
            self.assertEqual(value, '%ssp, %s, line %g' % (size, weight, round(int(size) * float(line), 2)), name)
            self.assertNotEqual(value, reference.split(', spacing')[0])
            self.assertEqual(verdict, 'differs', name)

    def test_corner_and_spacing_verdicts_follow_the_numbers(self):
        for title, objects, reference_set in (('Corners', 'Corners', REFERENCE_SHAPES),
                                              ('Spacing', 'Spacing', REFERENCE_SPACING)):
            mine = {r[0]: r[2] for r in rows(objects)}
            table = rows(None, self.part(title))
            self.assertTrue(table)
            for name, value, _, reference, verdict in table:
                self.assertEqual('`%s`' % value.replace('dp', '.dp'), mine[name], name)
                self.assertIn(int(reference[:-2]), reference_set, name)
                self.assertEqual(verdict, 'same' if value == reference else 'differs', name)

    def test_the_steps_with_no_reference_name_are_listed_right(self):
        steps = {int(r[1].strip('`px')) for r in rows('Spacing')}
        listed = re.search(r"other steps \(([\d, ]+)\) have no reference name", self.part('Spacing')).group(1)
        self.assertEqual({int(n) for n in listed.split(',')}, steps - REFERENCE_SPACING)
        corners = {int(r[1].strip('`px')) for r in rows('Corners') if 'px' in r[1]}
        named = {int(r[1][:-2]) for r in rows(None, self.part('Corners'))}
        listed = re.search(r'\n([\d, and]+) have no reference shape', self.part('Corners')).group(1)
        self.assertEqual({int(n) for n in re.findall(r'\d+', listed)}, corners - named)

    def test_the_text_sizes_said_to_be_missing_are_missing(self):
        reference_sizes = {44, 36, 30, 28, 24, 20, 16, 14, 12, 11}  # theme/Type.kt
        listed = re.search(r'No reference style is ([\dsp, or]+),', self.part('Text')).group(1)
        missing = {int(n) for n in re.findall(r'\d+', listed)}
        self.assertEqual(missing & reference_sizes, set())
        self.assertLessEqual(missing, {int(re.match(r'`(\d+)', r[1]).group(1)) for r in rows('Text')})


class TheKotlinFile(TestCase):
    def test_it_is_a_new_file_in_the_theme_package_and_says_it_is_a_draft(self):
        self.assertEqual(KOTLIN.splitlines()[0], 'package com.m57.hermescontrol.theme')
        self.assertIn('not compiled', KOTLIN)
        self.assertTrue(KOTLIN.endswith('}\n'))

    def test_it_imports_only_compose(self):
        imports = re.findall(r'^import (\S+)', KOTLIN, re.M)
        self.assertEqual(len(imports), len(set(imports)))
        for name in imports:
            self.assertTrue(name.startswith('androidx.compose.'), name)
            self.assertIn(name.split('.')[-1], KOTLIN.split('object TreehouseTokens')[1], name)

    def test_it_declares_one_name_the_reference_theme_package_does_not_have(self):
        """What theme/ declares on the reference branch that a tokens file could collide with."""
        taken = {'Spacing', 'SpacingDefaults', 'LocalSpacing', 'HermesShapes', 'Typography', 'Motion',
                 'TreehouseIdentityColors', 'LocalTreehouseIdentityColors', 'PaletteColors', 'ThemePalette'}
        top = re.findall(r'^(?:object|val|fun|class|data class) (\w+)', KOTLIN, re.M)
        self.assertEqual(top, ['TreehouseTokens'])
        self.assertEqual(set(top) & taken, set())

    def test_brackets_balance(self):
        code = re.sub(r'//.*', '', re.sub(r'/\*.*?\*/', '', KOTLIN, flags=re.S))
        for left, right in ('()', '{}'):
            self.assertEqual(code.count(left), code.count(right))

    def test_nothing_else_in_the_drafts_was_changed_to_use_it(self):
        shell = KOTLIN_PATH.parent.parent / 'ui' / 'shell'
        for path in shell.glob('*.kt'):
            self.assertNotIn('TreehouseTokens', path.read_text(encoding='utf-8'), path.name)


class TheStatusWords(TestCase):
    def test_the_document_says_what_was_and_was_not_checked(self):
        top = TOKENS.split('\n## ')[0]
        self.assertIn('**not compiled**', top)
        self.assertIn('nothing uses it yet', top)
        for word in ('done', 'working', 'verified'):
            self.assertIsNone(re.search(r'\b%s\b' % word, TOKENS.lower()), word)

    def test_the_touch_target_choice_is_left_to_taylor(self):
        self.assertIn('a choice for Taylor, not made here', TOKENS)
