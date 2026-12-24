"""Lists every Compose preview in the Kotlin drafts, for the separate preview app (android/preview).

Run from the repository root:  python3 android/preview/preview_list.py

It reads the drafts under android/app/src/main/java and writes two files in android/preview:
  drafts.txt                      the draft files the preview app compiles, one per line
  src/main/java/com/taylorwanty/treehouse/preview/PreviewEntries.kt   one line per preview

It is a build helper, not a piece of Treehouse: it is never mounted, and it sits here and not
in tools/ because it reads and writes files, which no Treehouse module may.
It reads and writes files in this repository only. No network, no real data.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DRAFTS = ROOT / 'android' / 'app' / 'src' / 'main' / 'java'
PREVIEW = ROOT / 'android' / 'preview'
ENTRIES = PREVIEW / 'src' / 'main' / 'java' / 'com' / 'taylorwanty' / 'treehouse' / 'preview' / 'PreviewEntries.kt'
LIST = PREVIEW / 'drafts.txt'

ANNOTATED = re.compile(
    r'((?:@Preview(?:\((?:[^()"]|"(?:\\.|[^"\\])*"|\([^()]*\))*\))?\s*)+)'   # one or more @Preview(...)
    r'((?:@\w+(?:\([^()]*\))?\s*)*)'                                         # @Composable and the like
    r'(?:private |internal |public )?fun (\w+)\(([^)]*)\)')
NAME = re.compile(r'@Preview(?:\(((?:[^()"]|"(?:\\.|[^"\\])*"|\([^()]*\))*)\))?')


def without_comments(text):
    return re.sub(r'//.*', '', re.sub(r'/\*.*?\*/', '', text, flags=re.S))


def group_of(file_name):
    """'ActContent.kt' -> 'Act'; 'CompaniesDealsPreviews.kt' -> 'Companies Deals'."""
    stem = re.sub(r'(Content|Previews?|Look|Rules)$', '', file_name[:-3]) or file_name[:-3]
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])', ' ', stem)


def find_previews(text, file_name):
    """Every preview a file declares that can be shown as it is: [{'title', 'function'}].
    A preview function that takes arguments cannot be opened by name and is returned under 'skipped'."""
    package = re.search(r'^package\s+([\w.]+)', text, re.M)
    if not package:
        raise ValueError('%s has no package line' % file_name)
    if re.search(r'@file:JvmName', text):
        raise ValueError('%s renames its class; the list cannot name it' % file_name)
    owner = '%s.%sKt' % (package.group(1), file_name[:-3])
    shown, skipped = [], []
    for annotations, _, function, arguments in ANNOTATED.findall(without_comments(text)):
        if arguments.strip():
            skipped.append(function)
            continue
        names = []
        for inside in NAME.findall(annotations):
            named = re.search(r'\bname\s*=\s*"((?:\\.|[^"\\])*)"', inside)
            names.append(named.group(1) if named else None)
        for index, name in enumerate(names):
            # Two @Preview lines on one function open the same thing: list it once, under its first name.
            if index == 0:
                shown.append({'title': name or function, 'function': function, 'target': '%s.%s' % (owner, function)})
    return {'shown': shown, 'skipped': skipped}


def collect(drafts=DRAFTS):
    """(files, entries, skipped): every draft file as a path under the java folder, and every preview."""
    files, entries, skipped = [], [], []
    for path in sorted(drafts.rglob('*.kt')):
        relative = path.relative_to(drafts).as_posix()
        files.append(relative)
        found = find_previews(path.read_text(encoding='utf-8'), path.name)
        for entry in found['shown']:
            entries.append(dict(entry, group=group_of(path.name), file=relative))
        skipped += ['%s: %s' % (relative, name) for name in found['skipped']]
    return files, entries, skipped


def kotlin_string(text):
    return '"%s"' % text.replace('\\', '\\\\').replace('"', '\\"').replace('$', '\\$')


def entries_source(entries):
    lines = [
        'package com.taylorwanty.treehouse.preview',
        '',
        '// Draft, not compiled. Written by android/preview/preview_list.py in treehouse-next from the @Preview',
        '// functions in the Kotlin drafts. Do not edit by hand: run the tool again after a draft changes.',
        '',
        'internal data class PreviewEntry(val group: String, val title: String, val target: String)',
        '',
        'internal val PREVIEW_ENTRIES: List<PreviewEntry> = listOf(',
    ]
    for entry in entries:
        lines.append('    PreviewEntry(%s, %s, %s),' % (kotlin_string(entry['group']), kotlin_string(entry['title'].replace('\\$', '$')),
                                                       kotlin_string(entry['target'])))
    lines += [')', '']
    return '\n'.join(lines)


def drafts_source(files):
    head = ['# Draft files the preview app compiles, as paths under app/src/main/java.',
            '# Written by android/preview/preview_list.py in treehouse-next. Do not edit by hand.']
    return '\n'.join(head + files) + '\n'


def main():
    files, entries, skipped = collect()
    LIST.write_text(drafts_source(files), encoding='utf-8')
    ENTRIES.write_text(entries_source(entries), encoding='utf-8')
    print('%d draft files, %d previews listed' % (len(files), len(entries)))
    for line in skipped:
        print('not listed (takes arguments): ' + line)


if __name__ == '__main__':
    main()
