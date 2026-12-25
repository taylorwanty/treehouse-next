"""Reading checks on PIXEL_CHECK.md: one checklist per reference picture, in order, with the picture's
file name, every box left empty for Taylor, and every on-screen wording it quotes taken from the
prototype. Passing says the checklist is complete and quotes the design truly. It does not mean any
screen has been looked at: only Taylor ticks a box, on his Pixel."""
import re
import unittest
from pathlib import Path

import capture_route

HERE = Path(__file__).resolve().parent
TEXT = (HERE / 'PIXEL_CHECK.md').read_text(encoding='utf-8')
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
SCREENS = HERE / 'design' / 'screens'
PICTURES = sorted(p.name for p in SCREENS.glob('*.png'))
SECTIONS = re.findall(r'^## (\d\d)\. ([^\n]+)\nPicture: `design/screens/([^`]+)`\nHow to get there: ([^\n]+)\n((?:- \[.\] [^\n]+\n)+)', TEXT, re.M)

# Words the prototype puts together as it draws, so they are not in its file as one piece. Read from the pictures.
ASSEMBLED = {'Goes to Punch', 'Goes to Caesar', 'Portfolio · yours', 'Project chat with', 'Message Punch in this project',
             'Ask Punch', 'Ask Caesar', 'Mac offline since', 'Looks open', 'Not booked', 'Give', 'a heads-up', 'Note to',
             'Nothing goes to', 'from here. You send it yourself.', 'Managed by', 'Client since', 'Where we left off:',
             'Next:', 'Pipeline', 'Portfolio', 'usually', 'Later idea', 'Read', 'New', 'now', 'Yours',
             'Open Delta', 'Open Marriott'}  # the prototype writes "Open ${site}"; on the trip page since Taylor's answer, Dec 25


class PixelCheck(unittest.TestCase):
    def test_there_is_one_checklist_for_each_picture_in_order(self):
        self.assertEqual(len(PICTURES), 43)
        self.assertEqual([s[2] for s in SECTIONS], PICTURES)
        self.assertEqual([s[0] for s in SECTIONS], ['%02d' % n for n in range(1, 44)])
        self.assertEqual(len(re.findall(r'^## \d\d\. ', TEXT, re.M)), 43)
        for number, _, picture, _, _ in SECTIONS:
            self.assertTrue(picture.startswith(number + '-'), picture)

    def test_each_heading_is_the_title_the_index_gives_the_picture(self):
        index = dict(re.findall(r'\| `([^`]+)` \| ([^|]+) \|', (SCREENS / 'INDEX.md').read_text(encoding='utf-8')))
        for _, title, picture, _, _ in SECTIONS:
            self.assertEqual(title.lower(), index[picture].strip().lower(), picture)

    def test_each_checklist_has_at_least_three_lines_and_says_how_to_get_there(self):
        for number, _, _, how, lines in SECTIONS:
            self.assertGreaterEqual(lines.count('\n'), 3, number)
            self.assertGreater(len(how), 10, number)
        self.assertGreater(sum(s[4].count('\n') for s in SECTIONS), 200)

    def test_no_box_is_ticked(self):
        """Only Taylor ticks one, on his Pixel. A build session never does."""
        self.assertEqual(re.findall(r'^- \[[^ ]\]', TEXT, re.M), [])
        self.assertGreater(len(re.findall(r'^- \[ \] ', TEXT, re.M)), 210)

    def test_every_line_is_plain_words(self):
        for line in re.findall(r'^- \[ \] ([^\n]+)', TEXT, re.M):
            self.assertLessEqual(len(line), 260, line)
            for jargon in ('dp', 'sp', 'px', '#', 'Compose', 'composable', 'padding', 'margin', 'hex', '.kt', '.py', 'token', 'API'):
                self.assertNotRegex(line, r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(jargon), line)

    def test_the_words_it_quotes_are_the_prototypes(self):
        body = TEXT.split('## 01. ')[1]
        quoted = re.findall(r'"([^"\n]+)"', '## On every screen' + TEXT.split('## On every screen')[1].split('## Not in the app')[0] + body)
        self.assertGreater(len(quoted), 150)
        loose = PROTOTYPE.replace('${', '').replace('}', '')
        used = set()
        for text in quoted:
            if text in ASSEMBLED:
                used.add(text)
            elif text.rstrip('.') not in loose and text not in loose:
                self.fail('not in the prototype: %r' % text)
        self.assertEqual(ASSEMBLED - used, set())

    def test_what_is_left_out_on_purpose_is_in_the_prototype(self):
        section = TEXT.split('## Not in the app on purpose')[1].split('\n## ')[0]
        quoted = re.findall(r'"([^"\n]+)"', section)
        self.assertGreaterEqual(len(quoted), 10)
        for text in quoted:
            # three the prototype puts together as it draws; read from pictures 01, 35 and 39
            self.assertTrue(text in PROTOTYPE or text in ('Morning / Midday / Evening', 'Preview:', 'Preview: a low-recovery day'), text)

    def test_the_differences_on_purpose_are_the_recorded_decisions(self):
        section = TEXT.split('## Different from the pictures on purpose')[1].split('\n## ')[0]
        notes = (HERE / 'design' / 'NOTES.md').read_text(encoding='utf-8')
        self.assertIn('design/NOTES.md', section)
        for words in ('Sunday until 4:30 PM', 'no dollar value', 'Flight and hotel prices with links out are not built',
                      'No upper body logged in 9 days.', 'a headline is in News only once read'):
            self.assertIn(words, notes)
        for words in ('4:30 PM', 'No "About $1,260 toward travel"', 'prices', 'No upper body logged in 9 days.', 'never in both places'):
            self.assertIn(words, section)
        six = ', '.join(capture_route.LABELS[k] for k in capture_route.KINDS)
        self.assertIn(six, section)
        self.assertIn(six, TEXT.split('## 11. ')[1].split('\n## ')[0])
        self.assertIn('Send to my work email', section)

    def test_it_never_asks_him_to_break_something_to_test_it(self):
        offline = TEXT.split('## 43. ')[1]
        self.assertIn('Do not turn the Mac off to test it.', offline)
        for risky in ('unplug', 'sign out of', 'delete', 'turn off the Mac'):
            self.assertNotIn(risky, TEXT.lower().replace('do not turn the mac off', ''))

    def test_the_status_words_stay_honest(self):
        top = TEXT.split('## How to use this')[0]
        self.assertIn('Nothing here has been checked yet.', top)
        self.assertIn('seen on the Pixel', top)
        self.assertIn('written and logic-tested', top)
        for claim in ('looks right', 'matches the prototype.', 'verified', 'is working'):
            self.assertNotIn(claim, TEXT)


if __name__ == '__main__':
    unittest.main()
