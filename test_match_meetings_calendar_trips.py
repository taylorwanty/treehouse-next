"""Reading checks on the match pass for meetings, calendar and trips (Dec 24): the meeting page, the
calendar's "This week" and the trip plan card under android/. The Kotlin is not compiled here, so
these only read it: that its words are the prototype's, that every colour and size comes from
TreehouseTokens.kt, that each piece takes the token the prototype's CSS gives it, and that the
preview data is the prototype's made-up data and a reply the Python modules could give.
Passing does not mean the Kotlin builds, and says nothing about how it looks on a phone.
"""
import re
import unittest
from pathlib import Path

import calendar_week
import meeting_prep
import trip_people
import trip_plan

HERE = Path(__file__).resolve().parent
MAIN = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
TESTS = HERE / 'android' / 'app' / 'src' / 'test' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
STYLE = PROTOTYPE.split('<script')[0]
TOKENS = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')
INDEX = (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8')
ASSUMPTIONS = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')


def read(name, folder=MAIN):
    return (folder / name).read_text(encoding='utf-8')


MEETING, WEEK, TRIP = read('MeetingPageContent.kt'), read('CalendarWeekContent.kt'), read('TripPlanContent.kt')
MEETING_RULES, WEEK_RULES, TRIP_RULES = read('MeetingPageRules.kt'), read('CalendarWeekRules.kt'), read('TripPlanRules.kt')
SCREENS = {'MeetingPageContent.kt': MEETING, 'CalendarWeekContent.kt': WEEK, 'TripPlanContent.kt': TRIP}

# Words a screen draws that the prototype does not have, each for a reason written in ASSUMPTIONS.md.
NOT_IN_PROTOTYPE = {
    'This week is unavailable right now.',       # the quiet line for a refused reply
    'This trip plan is unavailable right now.',  # the same
    'Keep this plan',                            # a proposal waits for Taylor; the prototype starts the plan at once
}


def screen_part(text):
    """The screen itself: from its first function, without the notes above it or the previews under it."""
    return text.split('\n// Previews.')[0].split('\n@Composable\ninternal fun ', 1)[1]


def preview_part(text):
    return text.split('\n// Previews.')[1]


def tokens_in(text):
    return set(re.findall(r'TreehouseTokens\.(\w+\.\w+)', text))


def number(name):
    group, key = name.split('.')
    return re.search(r'val %s = (\d+)\.dp' % key, TOKENS.split('object %s {' % group)[1]).group(1)


def short(text, aliases):
    """Tokens a screen uses through its short names: meetingSpace.s11 is Space.s11."""
    found = set()
    for alias, group in aliases.items():
        found |= {'%s.%s' % (group, key) for key in re.findall(r'\b%s\.(\w+)' % alias, text)}
    return found | tokens_in(text)


MEETING_NAMES = {'meetingColors': 'Colors', 'meetingType': 'Type', 'meetingSpace': 'Space', 'meetingSizes': 'Sizes'}
WEEK_NAMES = {'weekColors': 'Colors', 'weekType': 'Type', 'weekSpace': 'Space', 'weekSizes': 'Sizes'}
TRIP_NAMES = {'tripColors': 'Colors', 'tripType': 'Type', 'tripSpace': 'Space', 'tripSizes': 'Sizes'}
NAMES = {'MeetingPageContent.kt': MEETING_NAMES, 'CalendarWeekContent.kt': WEEK_NAMES, 'TripPlanContent.kt': TRIP_NAMES}


class Words(unittest.TestCase):
    def test_every_fixed_word_a_screen_draws_is_in_the_prototype(self):
        for name, text in SCREENS.items():
            drawn = re.findall(r'(?:Text|Button)\("([^"$]{3,})"', screen_part(text))
            self.assertTrue(drawn, name)
            for words in drawn:
                if words not in NOT_IN_PROTOTYPE:
                    self.assertIn(words, PROTOTYPE, '%s: %s' % (name, words))

    def test_each_word_that_is_not_in_the_prototype_is_written_down(self):
        section = ASSUMPTIONS.split('## Match pass, meetings, calendar and trips')[1].split('\n## ')[0]
        for words in NOT_IN_PROTOTYPE:
            self.assertNotIn(words, PROTOTYPE)
            self.assertIn(words, section)

    def test_the_meeting_sections_are_meeting_preps_in_its_order_with_the_prototypes_headings(self):
        found = re.findall(r'^    \w+\("(\w+)", "([^"]+)"\),$', MEETING_RULES, re.M)
        self.assertEqual(tuple(wire for wire, _ in found), meeting_prep.ORDER)
        for _, title in found:
            self.assertIn(title, PROTOTYPE)
        # The prototype draws them in that order too.
        page = PROTOTYPE.split("if(k==='meet')")[1].split("if(k==='trip')")[0]
        places = [page.index(mark) for mark in ('${FU}', '<h2>Bring up</h2>', '${TP}', '${LOG(m.o)}')]
        self.assertEqual(places, sorted(places))
        self.assertLess(page.index('>Goal<'), page.index('Still open from last time'))

    def test_the_meeting_page_is_in_the_prototypes_order(self):
        body = screen_part(MEETING)
        marks = ['Text(whenLine', 'Text(title', 'Text(who', '"Record recap"', '"Open company"', 'for (section in view.sections)',
                 '"Tell Punch something"']
        places = [body.index(mark) for mark in marks]
        self.assertEqual(places, sorted(places))
        page = PROTOTYPE.split("if(k==='meet')")[1].split("if(k==='trip')")[0]
        places = [page.index(mark) for mark in ('Today, ${m.h}', '${m.n}</h1>', '<p>${m.p}</p>', 'Record recap', 'Open company',
                                                 '${FU}', 'Tell Punch something')]
        self.assertEqual(places, sorted(places))

    def test_the_meeting_lines_are_worded_as_the_prototype_words_them(self):
        self.assertIn("'Google News alert, today'", PROTOTYPE)          # source, then the day in a plain word
        self.assertIn('return "${topic.source.trim()}, $day"', MEETING_RULES)
        self.assertIn('today.toString() -> "today"', MEETING_RULES)
        self.assertRegex(PROTOTYPE, r"'Nov 18: quarterly call\.")       # a short date, a colon, the words
        self.assertIn('DateTimeFormatter.ofPattern("MMM d", Locale.US)', MEETING_RULES)
        self.assertIn('?: item.on}: ${item.text.trim()}"', MEETING_RULES)
        # The prototype shows a commitment's words alone, so the line of who owes it is not drawn.
        self.assertNotIn('commitmentLine', MEETING)

    def test_the_week_lines_are_worded_as_the_prototype_words_them(self):
        self.assertIn("['Today, Thu Dec 24',", PROTOTYPE)
        self.assertIn("['Fri, Dec 25',", PROTOTYPE)
        self.assertIn('ofPattern("EEE MMM d", Locale.US)', WEEK_RULES)
        self.assertIn('"Today, ${date.format(todayTitle)}"', WEEK_RULES)
        self.assertIn('ofPattern("EEE, MMM d", Locale.US)', WEEK_RULES)
        for words in ('Nothing on the calendar.', 'Switch to All to see open times across work and personal.',
                      'Personal calendar:', 'live, read-only.', 'copied Friday. Newer invites may be missing.', 'Looks open '):
            self.assertIn(words, PROTOTYPE)
        for words in ('"Nothing on the calendar."', '"Switch to All to see open times across work and personal."',
                      '"Personal calendar: live, read-only."', '"Work: copied $day. Newer invites may be missing."', '"Looks open "'):
            self.assertIn(words, WEEK_RULES)
        self.assertIn('ofPattern("EEEE", Locale.US)', WEEK_RULES)
        # The weekday alone only while it can mean one day; a stale copy always gets its date.
        self.assertIn('if (!copy.stale && age != null && age in 0..6)', WEEK_RULES)

    def test_the_trip_card_is_worded_as_the_prototype_words_it(self):
        for words in ('started a plan', 'Here’s what I’d line up', 'I’ve planned around that.', 'From your last trip: “',
                      'Idea: week of Feb 8, dates not set', ' is helping with this one.',
                      'Nothing is booked or sent. Each step waits for you.'):
            self.assertIn(words, PROTOTYPE)
        self.assertIn('internal const val TRIP_FOOTER = "%s"' % trip_people.NOTE, TRIP_RULES)
        self.assertIn('internal const val TRIP_LESSON_USED = "I’ve planned around that."', TRIP_RULES)
        self.assertIn('heading = "${agent.label} started a plan"', TRIP_RULES)
        self.assertIn('"Idea: week of ${week.format(tripWeek)}, dates not set"', TRIP_RULES)
        # The prototype shows an idea with no "tentative" after it.
        self.assertIn('if (view.tentative && view.datesSet)', TRIP_RULES)
        # Step labels are trip_plan's own.
        for key, label in trip_plan.LABELS.items():
            self.assertIn('TripStep("%s", "%s", "to_do"' % (key, label), TRIP)

    def test_the_trip_card_is_in_the_prototypes_order(self):
        body = screen_part(TRIP)
        marks = ['tripHeaderLine(view)', 'Text(view.place', 'Text(view.sourceLine', 'Text(view.heading', '"Here’s what I’d line up"',
                 'for (step in view.steps)', 'tripLessonLines(view)', '"Set the dates"', '"Drop this trip"', 'Text(view.footer']
        places = [body.index(mark) for mark in marks]
        self.assertEqual(places, sorted(places))
        page = PROTOTYPE.split("if(k==='trip')")[1].split("if(k==='kin')")[0]
        places = [page.index(mark) for mark in ('${t.w}</p>', '${t.n}</h1>', '${t.src}.', 'Punch started a plan', 'Here’s what I’d line up',
                                                 'class="st7', 'From your last trip', 'Set the dates', 'Drop this trip',
                                                 'Nothing is booked or sent')]
        self.assertEqual(places, sorted(places))

    def test_nothing_on_these_screens_books_or_opens_a_site(self):
        """The prototype's trip page has "Open Delta" and "I booked it". Neither is drawn by these drafts."""
        for name, text in SCREENS.items():
            for words in ('Open Delta', 'Open Marriott', 'I booked it', 'delta.com', 'marriott.com', 'uriHandler', 'LocalUriHandler'):
                self.assertNotIn(words, text, name)


class Tokens(unittest.TestCase):
    def test_every_colour_and_size_comes_from_the_tokens(self):
        """One list of values: the screens write no colour, dp or sp of their own."""
        for name, text in SCREENS.items():
            code = text.replace('widthDp = 412', '')
            self.assertEqual(re.findall(r'Color\(0x\w+\)|\b\d+(?:\.\d+)?\.(?:dp|sp)\b', code), [], name)
            self.assertIn('import com.m57.hermescontrol.theme.TreehouseTokens\n', text)
            used = short(text, NAMES[name])
            self.assertGreater(len(used), 12, name)
            for token in used:
                group, key = token.split('.')
                body = TOKENS.split('object %s {' % group)[1].split('\n    }')[0]
                self.assertRegex(body, r'val %s\b' % key, '%s: %s' % (name, token))

    def test_the_short_names_point_at_the_groups_they_say(self):
        for name, aliases in NAMES.items():
            for alias, group in aliases.items():
                self.assertIn('private val %s = TreehouseTokens.%s\n' % (alias, group), SCREENS[name])

    def test_the_cards_are_the_shared_card_with_the_prototypes_space_under_it(self):
        # .card{...margin-bottom:10px}; the card itself is PrototypeCard, checked in test_home_match.py
        self.assertIn('.card{background:var(--card);border-radius:18px;padding:14px 16px;margin-bottom:10px', STYLE)
        self.assertIn('internal fun PrototypeCard(', read('HomeMatchContent.kt'))
        self.assertIn('Column(Modifier.padding(bottom = meetingSpace.s10)) { PrototypeCard(content = content) }', MEETING)
        self.assertIn('Column(Modifier.padding(bottom = weekSpace.s10)) { PrototypeCard(content = content) }', WEEK)
        self.assertIn('PrototypeCard {', TRIP)
        self.assertEqual(number('Space.s10'), '10')
        for text in SCREENS.values():
            self.assertNotIn('CommandCard', text)

    def test_text_takes_the_style_and_colour_the_prototype_css_gives_it(self):
        for css in ('h1{font-size:26px;line-height:1.15;font-weight:700;margin:2px 0 14px}', 'h2{font-size:17px;font-weight:700;margin:0}',
                    '.dim{color:var(--dim);font-size:14px}', '.lab{font-size:14px;font-weight:500;color:var(--sage)}',
                    '.lab.w{color:var(--work)}', '.lab.p{color:var(--pers)}', '.it b{font-weight:500;display:block}',
                    '.warn{color:var(--gold);font-size:14px}', '.st7.n{color:var(--ink);font-weight:700}'):
            self.assertIn(css, STYLE)
        # the meeting page: the time is a work label; the title is h1 with 2 above and, on this page, 6 below; the goal is a label over an h2
        self.assertIn('Text(whenLine, style = meetingType.label, color = meetingColors.work)', MEETING)
        self.assertIn('Text(title, style = meetingType.title, color = meetingColors.ink, modifier = Modifier.padding(top = meetingSpace.s2, bottom = meetingSpace.s6))', MEETING)
        self.assertIn('<h1 style="margin-bottom:6px">${m.n}</h1>', PROTOTYPE)
        self.assertIn('Text(section.title, style = meetingType.label, color = meetingColors.work)', MEETING)
        self.assertIn('<span class="lab w">Goal</span><h2>${m.obj}</h2>', PROTOTYPE)
        self.assertIn('Text(view.goal.orEmpty(), style = meetingType.cardTitle, color = meetingColors.ink)', MEETING)
        # paragraphs in a card sit 6 under what is above; a topic's source is dim
        self.assertIn('<p style="padding-top:6px">${q}</p><span class="dim">${src}</span>', PROTOTYPE)
        self.assertIn('Text(text, style = meetingType.body, color = meetingColors.ink, modifier = Modifier.padding(top = meetingSpace.s6))', MEETING)
        self.assertIn('Text(topicLine(topic, today), style = meetingType.small, color = meetingColors.dim)', MEETING)
        # the week: time dim over a medium title; Work and Personal in their colours; open line dim, 8 above; empty line dim, 4 above
        self.assertIn('<span class="dim">${x[0]}</span><br><b>${x[1]}</b>', PROTOTYPE)
        self.assertIn('style = weekType.small, color = weekColors.dim)\n            Text(row.title, style = weekType.button, color = weekColors.ink)', WEEK)
        self.assertIn('Text(row.sideLabel, style = weekType.label, color = if (row.work) weekColors.work else weekColors.personal)', WEEK)
        self.assertIn('<p class="dim" style="padding-top:8px">Looks open ${open}</p>', PROTOTYPE)
        self.assertIn('day.openLine?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(top = weekSpace.s8)) }', WEEK)
        self.assertIn('<p class="dim" style="padding-top:4px">Nothing on the calendar.</p>', PROTOTYPE)
        self.assertIn('day.empty?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(top = weekSpace.s4)) }', WEEK)
        self.assertIn('<p class="dim" style="margin-bottom:12px">Switch to All', PROTOTYPE)
        self.assertIn('view.footer?.let { Text(it, style = weekType.small, color = weekColors.dim, modifier = Modifier.padding(bottom = weekSpace.s12)) }', WEEK)
        # where it comes from: the name bold, work's words in the warning colour and size
        self.assertIn('<b>Work:</b> <span class="warn">copied Friday. Newer invites may be missing.</span>', PROTOTYPE)
        self.assertIn('withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(line.name) }', WEEK)
        self.assertIn('withStyle(SpanStyle(color = weekColors.gold, fontSize = weekType.small.fontSize)) { append(line.text) }', WEEK)
        # the trip card: dates and "started a plan" in the side's colour; source dim with 14 under; steps bold; lessons gold, 10 above
        self.assertIn('val side = if (agent == AgentRoute.PUNCH) tripColors.work else tripColors.personal', TRIP)
        self.assertIn('Text(tripHeaderLine(view), style = tripType.label, color = side)', TRIP)
        self.assertIn('Text(view.heading, style = tripType.label, color = side)', TRIP)
        self.assertIn('<p class="dim" style="margin-bottom:14px">${t.src}.', PROTOTYPE)
        self.assertIn('Text(view.sourceLine, style = tripType.small, color = tripColors.dim, modifier = Modifier.padding(bottom = tripSpace.s14))', TRIP)
        self.assertIn('Text(step.label, style = tripType.strong, color = tripColors.ink', TRIP)
        self.assertIn('<p class="warn" style="margin-top:10px">From your last trip', PROTOTYPE)
        self.assertIn('Text(lesson, style = tripType.small, color = tripColors.gold, modifier = Modifier.padding(top = tripSpace.s10))', TRIP)
        self.assertIn('<p class="dim" style="margin-top:10px">Nothing is booked or sent.', PROTOTYPE)
        self.assertIn('Text(view.footer, style = tripType.small, color = tripColors.dim, modifier = Modifier.padding(top = tripSpace.s10))', TRIP)

    def test_rows_take_the_tokens_the_prototype_css_gives_them(self):
        # .it{gap:12px;padding:11px 0;min-height:48px}; a line above each; the last one in a card has 2 under it
        self.assertIn('.it{display:flex;gap:12px;align-items:center;padding:11px 0;width:100%;min-height:48px}.it:last-child{padding-bottom:2px}', STYLE)
        self.assertIn('.card>.it+.it,.card>.row+.it,.card>h2+.it{border-top:1px solid var(--line)}', STYLE)
        week_row = short(WEEK.split('private fun WeekRow(')[1].split('private fun WeekSource(')[0], WEEK_NAMES)
        self.assertLessEqual({'Sizes.row', 'Sizes.border', 'Colors.line', 'Space.s11', 'Space.s2', 'Space.s12', 'Sizes.icon'}, week_row)
        bring_up = short(MEETING.split('MeetingSection.BRING_UP ->')[1].split('MeetingSection.TOPICS ->')[0], MEETING_NAMES)
        self.assertLessEqual({'Sizes.row', 'Sizes.border', 'Colors.line', 'Space.s11', 'Space.s2', 'Space.s12'}, bring_up)
        self.assertEqual([number(n) for n in ('Sizes.row', 'Space.s11', 'Space.s2', 'Space.s12', 'Sizes.border')], ['48', '11', '2', '12', '1'])
        # .st7{display:flex;gap:12px;padding:7px 0}
        self.assertIn('.st7{display:flex;gap:12px;padding:7px 0;color:var(--dim);align-items:center}', STYLE)
        step = short(TRIP.split('for (step in view.steps) {')[1].split('for (lesson in')[0], TRIP_NAMES)
        self.assertEqual(step, {'Space.s7', 'Space.s12', 'Sizes.checkBox', 'Sizes.borderStrong', 'Colors.dim', 'Radius.round', 'Type.strong', 'Colors.ink'})
        self.assertEqual(number('Space.s7'), '7')

    def test_the_round_tick_is_the_prototypes(self):
        # .ck{width:26px;height:26px;border:2px solid var(--dim)} .ck.r{border-radius:50%} .ck.on{background:var(--green);border-color:var(--green);color:#17342a}
        self.assertIn('.ck{width:26px;height:26px;border:2px solid var(--dim);border-radius:7px', STYLE)
        self.assertIn('.ck.r{border-radius:50%}.ck.on{background:var(--green);border-color:var(--green);color:#17342a}.ck svg{width:18px;height:18px', STYLE)
        self.assertIn('box(S.up[i+j],1)', PROTOTYPE)  # the 1 asks for the round one on "Bring up"
        tick = short(MEETING.split('private fun MeetingRoundTick(')[1].split('private fun MeetingFilledButton(')[0], MEETING_NAMES)
        self.assertEqual(tick, {'Sizes.checkBox', 'Sizes.borderStrong', 'Sizes.iconCheck', 'Radius.round', 'Colors.green', 'Colors.dim', 'Colors.page'})
        self.assertEqual([number(n) for n in ('Sizes.checkBox', 'Sizes.borderStrong', 'Sizes.iconCheck')], ['26', '2', '18'])
        self.assertIn('val page = Color(0xFF17342A)', TOKENS)
        self.assertIn('role = Role.Checkbox', MEETING)  # the whole row is the tick box, said so to a screen reader

    def test_buttons_are_the_prototypes(self):
        # .btn{min-height:44px;padding:0 14px;border-radius:12px;font-weight:500;color:var(--green)}
        self.assertIn('.btn{min-height:44px;padding:0 14px;border-radius:12px;font-weight:500;color:var(--green)', STYLE)
        self.assertIn('.btn.fill{background:var(--green);color:#17342a}.btn.line{border:1px solid var(--line)}', STYLE)
        self.assertIn('.acts{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}', STYLE)
        self.assertEqual([number(n) for n in ('Sizes.touch', 'Space.s14', 'Radius.button', 'Space.s8')], ['44', '14', '12', '8'])
        buttons = MEETING.split('private fun MeetingFilledButton(')[1].split('\n// Previews.')[0]
        self.assertLessEqual({'Colors.green', 'Colors.page', 'Sizes.touch', 'Sizes.border', 'Colors.line', 'Type.button'},
                             short(buttons, MEETING_NAMES))
        self.assertIn('private val meetingButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)', MEETING)
        self.assertIn('private val meetingButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)', MEETING)
        self.assertIn('Row(Modifier.padding(vertical = meetingSpace.s12), horizontalArrangement = Arrangement.spacedBy(meetingSpace.s8))', MEETING)
        # which button is which: filled, outlined, outlined
        self.assertIn('<button class="btn fill" data-a="rec" data-v="${m.n}">Record recap</button><button class="btn line" data-a="open" data-i="${m.o}">Open company</button>', PROTOTYPE)
        self.assertIn('MeetingFilledButton("Record recap")', MEETING)
        self.assertIn('MeetingOutlinedButton("Open company")', MEETING)
        self.assertRegex(PROTOTYPE, r'<button class="btn line" data-a="tell"[^>]*>Tell Punch something</button>')
        self.assertIn('MeetingOutlinedButton("Tell Punch something")', MEETING)
        # the trip card: "Set the dates" filled, "Drop this trip" plain green words, in a row that wraps, 10 above
        self.assertIn('<div class="acts" style="margin:10px 0 0"><button class="btn fill" data-a="tripset">Set the dates</button><button class="btn" data-a="tripdrop">Drop this trip</button>', PROTOTYPE)
        self.assertRegex(TRIP, r'Button\(onClick = onSetDates, modifier = touch, shape = tripButtonShape, colors = filled,[^\n]*\{\n\s+Text\("Set the dates"')
        self.assertRegex(TRIP, r'TextButton\(onClick = onDrop, modifier = touch, shape = tripButtonShape, colors = plain,[^\n]*\{\n\s+Text\("Drop this trip"')
        self.assertIn('FlowRow(\n                    Modifier.padding(top = tripSpace.s10),\n                    horizontalArrangement = Arrangement.spacedBy(tripSpace.s8)', TRIP)
        self.assertIn('val filled = ButtonDefaults.buttonColors(containerColor = tripColors.green, contentColor = tripColors.page)', TRIP)


class Previews(unittest.TestCase):
    def names(self, text):
        return re.findall(r'@Preview\(name = "([^"]+)", widthDp = 412\)\n@Composable\nprivate fun \w+Preview\(\)', text)

    def test_each_screen_has_its_previews_and_every_preview_is_private(self):
        self.assertEqual(self.names(MEETING), ['Meeting page, as in screen 08', 'Meeting page, one thing raised',
                                               'Meeting page, no prep on record'])
        self.assertEqual(self.names(WEEK), ['This week, All, as in screen 32', 'This week, Work only', 'This week, Personal only',
                                            'This week, nothing to show'])
        self.assertEqual(self.names(TRIP), ['Trip plan, Seattle idea from a reminder', 'Trip plan, with a lesson from the last trip',
                                            'Trip plan, a personal idea'])
        for name, text in SCREENS.items():
            self.assertEqual(len(self.names(text)), text.count('@Preview'), name)
            self.assertIn('import androidx.compose.ui.tooling.preview.Preview\n', text)
        self.assertIn('| `08-meeting-page.png` | Meeting page |', INDEX)
        self.assertIn('| `32-calendar-this-week.png` | Calendar, this week |', INDEX)
        self.assertIn('design/screens/08-meeting-page.png', MEETING)
        self.assertIn('design/screens/32-calendar-this-week.png', WEEK)

    def test_a_preview_is_drawn_on_the_page_colour_with_the_pages_own_edges(self):
        self.assertIn('#main{flex:1;overflow-y:auto;padding:8px 14px 20px', STYLE)
        for name, alias in (('MeetingPageContent.kt', 'meeting'), ('CalendarWeekContent.kt', 'week'), ('TripPlanContent.kt', 'trip')):
            self.assertIn('.background(%sColors.page)\n            .padding(start = %sSpace.s14, top = %sSpace.s8, end = %sSpace.s14, bottom = %sSpace.s20),'
                          % ((alias,) * 5), preview_part(SCREENS[name]), name)

    def test_the_meeting_preview_is_the_prototypes_kestrel_meeting(self):
        data = preview_part(MEETING)
        meet = PROTOTYPE.split('const MEET={')[1].split('const TRIP={')[0]
        for words in ('Kestrel Optics, letter of credit', 'Nina Cole, CFO', 'Get the letter of credit form signed',
                      'She was going to send updated forecasts. Nothing on record yet.',
                      'Congratulate them on the Air Force contract, in the news today', 'Get the signed form back this week',
                      'How did the second product launch go?', '“Are other sensor makers seeing the same Air Force demand?”',
                      'Vela Thermal check-in', 'Sam Ortega, CFO'):
            self.assertIn('"%s"' % words, data)
            self.assertIn(words, meet)
        # Source and day, and date and words, are sent apart and joined by the rules into the prototype's lines.
        self.assertIn('"Google News alert", "2026-12-24"', data)
        self.assertIn("'Google News alert, today'", meet)
        for day, short_day, words in (('2026-11-18', 'Nov 18', 'quarterly call. New supplier wants a letter of credit.'),
                                      ('2026-08-20', 'Aug 20', 'second product was slipping to the fall.')):
            self.assertIn('MeetingLast("%s", "%s")' % (day, words), data)
            self.assertIn("'%s: %s'" % (short_day, words), meet)
        self.assertIn('LocalDate.parse("2026-12-24")', data)
        self.assertIn('"Today, 2:00 PM"', data)

    def test_the_meeting_preview_reply_is_one_meeting_prep_could_give(self):
        data = preview_part(MEETING)
        self.assertEqual(tuple(re.findall(r'"(\w+)"', re.search(r'sections = listOf\(([^)]*)\)', data).group(1))), meeting_prep.ORDER)
        self.assertLessEqual(data.count('MeetingTopic('), meeting_prep.MAX_TOPICS)
        self.assertLessEqual(data.count('MeetingLast('), meeting_prep.MAX_LAST)
        owner = re.search(r'MeetingCommitment\("c1", "[^"]+", "(\w+)"', data).group(1)
        self.assertIn(owner, meeting_prep.OWNERS)
        for question in re.findall(r'MeetingTopic\("\w+", "([^"]+)"', data):
            self.assertTrue(question.rstrip('”').endswith('?'))

    def week_preview(self):
        """The preview week read out of the Kotlin: events by day and side, and the open times it shows in All."""
        data = preview_part(WEEK)
        titles = dict(re.findall(r'"([wp]\d)" to "([^"]+)"', data))
        events = []
        for side, key, day, start, end, meeting in re.findall(
                r'weekPreview(Work|Personal)\("(\w+)", "([\d-]+)", "([\d:]+)", "([\d:]+)"(?:, meeting = "(\w+)")?\)', data):
            events.append(dict(id=key, side=side.lower(), start='%sT%s' % (day, start), end='%sT%s' % (day, end), meeting=meeting or None))
        for key, start, end in re.findall(r'CalendarWeekEvent\("(\w+)", "personal", "([\d-]+)", "([\d-]+)", allDay = true\)', data):
            events.append(dict(id=key, side='personal', start=start, end=end, all_day=True))
        days = data.split('days = listOf(')[1].split('workCopy =')[0]
        shown = {}
        for block in re.split(r'\n            day\(', days)[1:]:
            date = re.match(r'\s*"([\d-]+)"', block).group(1)
            shown[date] = [dict(start=s, end=e, kind=k) for s, e, k in re.findall(r'CalendarOpenTime\("([\d:]+)", "([\d:]+)", "(\w+)"\)', block)]
        return titles, events, shown

    def test_the_week_preview_is_the_prototypes_week(self):
        titles, events, shown = self.week_preview()
        week = PROTOTYPE.split('const WEEK=')[1].split('];')[0]
        wanted = re.findall(r"\['([^']+)','([^']+)','(work|personal)'", week)
        self.assertEqual(len(wanted), 10)
        self.assertEqual(len(events), 10)
        clock = lambda text: '%d:%s %s' % ((int(text[:2]) - 1) % 12 + 1, text[3:], 'AM' if int(text[:2]) < 12 else 'PM')
        got = [('All day' if e.get('all_day') else clock(e['start'][11:]), titles[e['id']], e['side']) for e in events]
        self.assertEqual(sorted(got), sorted(wanted))
        self.assertEqual(len(shown), 7)
        # the two meetings open a meeting page, as in the prototype
        self.assertEqual({e['id']: e['meeting'] for e in events if e.get('meeting')}, {'w1': 'm1', 'w2': 'm2'})
        self.assertIn("'work','meet:m1'", week)
        self.assertIn("'work','meet:m2'", week)

    def test_the_week_preview_reply_is_the_one_calendar_week_gives_for_those_events(self):
        """The open times in the preview are not typed in by eye: calendar_week gives the same for the same events, read at 1:00 PM."""
        titles, events, shown = self.week_preview()
        work = [e for e in events if e['side'] == 'work']
        personal = [e for e in events if e['side'] == 'personal']
        reply = calendar_week.calendar_week(
            authorize=lambda: True,
            read_work=lambda first, last: dict(copied_on='2026-12-18', covers_through='2026-12-31', events=work),
            read_personal=lambda first, last: dict(events=personal),
            now='2026-12-24T13:00')
        self.assertEqual({day['date']: day['open'] for day in reply['days']}, shown)
        self.assertEqual(reply['work_copy'], dict(copied_on='2026-12-18', age_days=6, covers_through='2026-12-31', stale=False, may_be_missing=True))
        self.assertIn('CalendarWorkCopy("2026-12-18", 6, "2026-12-31", stale = false, mayBeMissing = true)', preview_part(WEEK))
        self.assertIn('read at 1:00 PM', preview_part(WEEK))
        # Sunday is Taylor's decision of Dec 24 (30 minutes before a personal event), not the prototype's older line.
        self.assertEqual(shown['2026-12-27'], [dict(start='09:00', end='16:30', kind='until')])
        self.assertIn("'until 5:00 PM'", PROTOTYPE)
        # and Work or Personal alone is sent no open times, with the reason
        self.assertIn('open = if (all) open else null', preview_part(WEEK))
        self.assertIn('openHidden = if (all) null else "scope"', preview_part(WEEK))
        self.assertIn('scope', calendar_week.HIDDEN)

    def test_the_trip_preview_is_the_prototypes_seattle_idea(self):
        data = preview_part(TRIP)
        trip = PROTOTYPE.split('const TRIP={')[1].split('const KIN={')[0]
        self.assertIn('tripPreviewIdea("work", "Seattle", "2027-02-08")', data)
        self.assertIn("S.idea||'Seattle'", trip)
        self.assertIn("w:'Idea: week of Feb 8, dates not set'", trip)
        self.assertIn('"Wisconsin, family"', data)
        self.assertIn("n:'Wisconsin, family'", trip)
        self.assertEqual(trip_plan.STEPS['work'], ('flights', 'hotel', 'meetings'))
        self.assertIn('if (side == "work") add(TripStep("meetings"', data)
        self.assertIn('action = "propose",\n    needsConfirmation = true,', data)


class Tidy(unittest.TestCase):
    def test_no_import_is_left_unused(self):
        for name, text in SCREENS.items():
            body = re.sub(r'^import .*$', '', text, flags=re.M)
            for line in re.findall(r'^import (\S+(?: as \w+)?)$', text, re.M):
                used = line.split(' as ')[-1].split('.')[-1]
                self.assertRegex(body, r'\b%s\b' % used, '%s imports %s and does not use it' % (name, line))

    def test_the_rules_the_screens_call_exist_and_are_tested(self):
        for screen, rules, test, calls in (
                (MEETING, MEETING_RULES, read('MeetingPageRulesTest.kt', TESTS), ('meetingPageView', 'topicLine', 'lastLine')),
                (WEEK, WEEK_RULES, read('CalendarWeekRulesTest.kt', TESTS), ('calendarWeekView', 'calendarSourceLine')),
                (TRIP, TRIP_RULES, read('TripPlanRulesTest.kt', TESTS), ('tripPlanView', 'tripHeaderLine', 'tripLessonLines'))):
            for call in calls:
                self.assertIn('%s(' % call, screen_part(screen))
                self.assertRegex(rules, r'internal fun %s\(' % call)
                self.assertIn('%s(' % call, test)

    def test_the_screens_are_called_with_the_arguments_they_take(self):
        """The meeting page gained today. Every call in the previews passes as many values as the screen takes."""
        for text, name, count in ((MEETING, 'MeetingPageContent', 10), (WEEK, 'CalendarWeekContent', 6), (TRIP, 'TripPlanContent', 6)):
            head = text.split('internal fun %s(' % name)[1].split('\n) {')[0]
            self.assertEqual(len(re.findall(r'^    \w+: ', head, re.M)), count, name)
            calls = re.findall(r'^\s+%s\((.*)\)$' % name, preview_part(text), re.M)
            self.assertTrue(calls, name)
            for call in calls:
                flat = re.sub(r'\([^()]*\)', '', re.sub(r'"[^"]*"', '""', call))
                self.assertEqual(len(flat.split(',')), count, call)

    def test_the_status_words_stay_honest(self):
        for name, text in SCREENS.items():
            self.assertIn('// Draft, not compiled.', text, name)
            self.assertIn('Match pass, Dec 24', text, name)
        section = ASSUMPTIONS.split('## Match pass, meetings, calendar and trips')[1].split('\n## ')[0]
        self.assertIn('not compiled', section)
        for words in ('no draft', 'Today and next', 'trip page', 'Family and friends'):
            self.assertIn(words, section)
        for claim in ('it builds', 'it compiles', 'is working', 'works on', 'is done'):
            self.assertNotIn(claim, section)


if __name__ == '__main__':
    unittest.main()
