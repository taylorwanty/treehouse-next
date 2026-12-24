"""Reading checks on two drafts written Dec 24 for screens that had none: the calendar's "Today and
next" (CalendarDay*.kt, picture 31) and Family and friends with one person's page (FamilyPage*.kt,
picture 34), under android/. The Kotlin is not compiled here, so these only read it: that its
words are the prototype's, that every colour and size comes from TreehouseTokens.kt, that the
family side stays Caesar's, and that the preview data is the prototype's made-up data and what
family_notes.py and trip_plan.py give for it.
Passing does not mean the Kotlin builds, and says nothing about how it looks on a phone.
"""
import re
import unittest
from pathlib import Path

import family_notes
import trip_plan

HERE = Path(__file__).resolve().parent
MAIN = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
TESTS = HERE / 'android' / 'app' / 'src' / 'test' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
STYLE = PROTOTYPE.split('<script')[0]
TOKENS = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')
INDEX = (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8')
ASSUMPTIONS = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
SECTION = '## Calendar day and family drafts'


def read(name, folder=MAIN):
    return (folder / name).read_text(encoding='utf-8')


DAY, FAMILY = read('CalendarDayContent.kt'), read('FamilyPageContent.kt')
DAY_RULES, FAMILY_RULES = read('CalendarDayRules.kt'), read('FamilyPageRules.kt')
SCREENS = {'CalendarDayContent.kt': DAY, 'FamilyPageContent.kt': FAMILY}
NAMES = {'CalendarDayContent.kt': {'dayColors': 'Colors', 'dayType': 'Type', 'daySpace': 'Space', 'daySizes': 'Sizes'},
         'FamilyPageContent.kt': {'familyColors': 'Colors', 'familyType': 'Type', 'familySpace': 'Space', 'familySizes': 'Sizes'}}

# Words a screen draws that the prototype does not have, each for a reason written in ASSUMPTIONS.md.
NOT_IN_PROTOTYPE = {
    'Your calendar is unavailable right now.',          # the quiet line for a refused reply
    'Family and friends is unavailable right now.',     # the same
    'This page is unavailable right now.',              # the same
    'Added to tasks',                                   # a picked idea; the start of the prototype's toast
}
# Words the rules make that the prototype has no case of.
GUESSED_RULE_WORDS = ('"Birthday $on"', '"Last saw"', '"Last wrote"', '"1 gift idea saved"', '" · 1 person to see"',
                      '"$FAMILY_TITLE · 1 gift idea"', '"Birthday ${on.year}"', '"Holiday ${on.year}"')


def preview_part(text):
    return text.split('\n// Previews.')[1]


def screen_part(text):
    return text.split('\n// Previews.')[0].split('\n@Composable\ninternal fun ', 1)[1]


def short(text, aliases):
    found = set(re.findall(r'TreehouseTokens\.(\w+\.\w+)', text))
    for alias, group in aliases.items():
        found |= {'%s.%s' % (group, key) for key in re.findall(r'\b%s\.(\w+)' % alias, text)}
    return found


def number(name):
    group, key = name.split('.')
    return re.search(r'val %s = (\d+)\.dp' % key, TOKENS.split('object %s {' % group)[1]).group(1)


class Words(unittest.TestCase):
    def test_every_fixed_word_a_screen_draws_is_in_the_prototype(self):
        for name, text in SCREENS.items():
            drawn = re.findall(r'Text\("([^"$]{3,})"', screen_part(text))
            self.assertTrue(drawn, name)
            for words in drawn:
                if words not in NOT_IN_PROTOTYPE:
                    self.assertIn(words, PROTOTYPE, '%s: %s' % (name, words))

    def test_every_heading_and_fixed_line_in_the_rules_is_in_the_prototype(self):
        constants = re.findall(r'^internal const val \w+ = "([^"]+)"$', DAY_RULES + FAMILY_RULES, re.M)
        self.assertEqual(len(constants), 12)
        constants += re.findall(r'^    \w+\("([^"]+)"\),$', DAY_RULES, re.M)   # the two words of the switch
        self.assertEqual(constants[-2:], ['Today and next', 'This week'])
        constants += ['Nothing on the calendar.', 'Personal calendar:', 'Never contacted', 'Last contact ', 'Last called ',
                      ' gift ideas saved', ' people to see', 'Booked', ' gift ideas']
        for words in constants:
            for part in words.split(' · '):  # the page's label is two of the prototype's pieces joined with a dot
                self.assertIn(part, PROTOTYPE, words)
        # Calendar and trips · Next 6 months is the section's name and its dim line, joined as the page joins them
        self.assertIn("n:'Calendar and trips',h:'San Francisco has no flight yet',d:'Next 6 months'", PROTOTYPE)
        self.assertIn('<p class="${lab(x.s)}">${x.n} · ${x.d}</p>', PROTOTYPE)

    def test_words_that_are_not_the_prototypes_are_written_down(self):
        section = ASSUMPTIONS.split(SECTION)[1].split('\n## ')[0]
        for words in NOT_IN_PROTOTYPE:
            self.assertNotIn(words + '<', PROTOTYPE)
            self.assertIn(words, section)
        for words in GUESSED_RULE_WORDS:
            self.assertIn(words, DAY_RULES + FAMILY_RULES)
        for words in ('Birthday on', 'Last saw', 'Last wrote', '1 gift idea', '1 person to see', 'Birthday 2026', 'Holiday 2025'):
            self.assertIn(words, section)

    def test_the_trip_row_is_worded_as_the_prototype_words_it(self):
        self.assertIn("m.length?'No '+m.join(' or ')+' yet':'Booked'", PROTOTYPE)
        self.assertIn("[!b.fl&&'flight',t.ho.length&&!b.ho&&'hotel']", PROTOTYPE)
        self.assertIn("t.ppl.length?' · '+t.ppl.length+' people to see':''", PROTOTYPE)
        self.assertIn('if (missing.isEmpty()) "Booked" else "No ${missing.joinToString(" or ")} yet"', DAY_RULES)
        self.assertIn('listOfNotNull("flight".takeIf { "flights" in trip.left }, "hotel".takeIf { "hotel" in trip.left })', DAY_RULES)
        self.assertIn('else -> " · ${trip.peopleToSee} people to see"', DAY_RULES)
        # gold when something is missing, dim when booked; the whole line, as the prototype colours it
        self.assertIn('<span class="${m.length?\'warn\':\'dim\'}">', PROTOTYPE)
        for text, alias in ((DAY, 'day'), (FAMILY, 'family')):
            self.assertIn('Text(trip.statusLine, style = %sType.small, color = if (trip.warn) %sColors.gold else %sColors.dim)' % ((alias,) * 3), text)
        # the steps are trip_plan's, and only an open trip has a row
        self.assertIn('if (trip.status !in setOf("idea", "planned")) return null', DAY_RULES)
        self.assertEqual(trip_plan.OPEN_STATES, ('idea', 'planned'))
        self.assertEqual(set(trip_plan.STEPS['personal']), {'flights', 'hotel'})

    def test_the_calendar_rows_are_worded_as_the_prototype_words_them(self):
        for words in ("e('Today, 3:00 PM','Dentist','personal')", "e('Thu, Jan 7, 6:00 PM','Hardware founders dinner','work')",
                      "e('Sat, Jan 16','Theo’s birthday','personal')"):
            self.assertIn(words, PROTOTYPE)
        self.assertIn('ofPattern("EEE, MMM d", Locale.US)', DAY_RULES)
        self.assertIn('ofPattern("h:mm a", Locale.US)', DAY_RULES)
        self.assertIn('val name = if (day == today) "Today" else day.format(nextDay)', DAY_RULES)
        self.assertIn('return if (time == null) name else "$name, ${time.format(nextClock)}"', DAY_RULES)
        # a meeting today: the time over the title, who and what to raise under it, no side word
        self.assertIn('<span class="dim">${MEET[k].h}</span><br><b>${MEET[k].n}</b><span class="dim">${MEET[k].p} · ${MEET[k].up.length} things to raise</span>', PROTOTYPE)
        self.assertIn('"$count things to raise"', read('MeetingPageRules.kt'))

    def test_the_calendar_page_is_in_the_prototypes_order(self):
        body = DAY.split('internal fun CalendarDayContent(')[1].split('\n// Previews.')[0]
        places = [body.index(mark) for mark in ('Text(CALENDAR_NEXT_TITLE', 'Text(CALENDAR_TRIPS_TITLE', 'Text(CALENDAR_SOURCES_TITLE')]
        self.assertEqual(places, sorted(places))
        page = PROTOTYPE.split("if(x.id==='cal')")[1].split("if(x.id==='family')")[0].split("return h+sg+`")[1]
        places = [page.index(mark) for mark in ('<h2>Next</h2>', '<h2>Trips</h2>', '<h2>Where this comes from</h2>')]
        self.assertEqual(places, sorted(places))
        head = DAY.split('internal fun CalendarPageHead(')[1].split('internal fun CalendarDayContent(')[0]
        places = [head.index(mark) for mark in ('Text(CALENDAR_LABEL', 'Text(CALENDAR_TITLE', 'for (choice in CalendarPageTab.entries)')]
        self.assertEqual(places, sorted(places))
        self.assertIn("[['day','Today and next'],['week','This week']]", PROTOTYPE)

    def test_the_family_pages_are_in_the_prototypes_order(self):
        body = FAMILY.split('internal fun FamilyPageContent(')[1].split('internal fun FamilyPersonContent(')[0]
        places = [body.index(mark) for mark in ('Text(view.label', 'Text(FAMILY_TITLE', 'Text(FAMILY_COMING_UP', 'view.comingUp.forEachIndexed',
                                                 'view.trips.forEachIndexed', 'Text(FAMILY_KEEP_IN_TOUCH', 'Text(view.foot')]
        self.assertEqual(places, sorted(places))
        page = PROTOTYPE.split("if(x.id==='family')")[1].split('\n')[0]
        places = [page.index(mark) for mark in ('<h2>Coming up</h2>', "kinrow('theo')", "triprow('wi')", '<h2>Keep in touch</h2>', 'Only Caesar sees this.')]
        self.assertEqual(places, sorted(places))
        body = FAMILY.split('internal fun FamilyPersonContent(')[1].split('\n// Previews.')[0]
        places = [body.index(mark) for mark in ('view.label?.let', 'Text(view.name', 'view.line?.let', '"Add a note"', 'Text(FAMILY_IDEAS_TITLE',
                                                 '"Pick"', 'Text(FAMILY_NOTED_TITLE', 'Text(FAMILY_GIVEN_TITLE')]
        self.assertEqual(places, sorted(places))
        page = PROTOTYPE.split("if(k==='kin')")[1].split('\n')[0]
        places = [page.index(mark) for mark in ('${t.o}</p>', '${t.n}</h1>', '<p>${t.w}</p>', 'Add a note', 'Gift ideas from Caesar', '>Pick<',
                                                 'What you’ve noted', 'Given before')]
        self.assertEqual(places, sorted(places))


class OneSide(unittest.TestCase):
    def test_family_is_refused_under_any_agent_but_caesar(self):
        for function in ('familyPageView', 'familyPersonView'):
            body = FAMILY_RULES.split('internal fun %s(' % function)[1]
            first = body.split('{\n', 1)[1].split('\n')[0]
            self.assertIn('if (agent != AgentRoute.CAESAR', first, function)
        self.assertNotIn('PUNCH', re.sub(r'//.*', '', FAMILY_RULES))
        self.assertNotIn('PUNCH', re.sub(r'//.*', '', screen_part(FAMILY)))
        self.assertIn('response.side != "personal" || response.agent != "caesar" || response.ideasBy != "caesar"', FAMILY_RULES)
        # a trip listed with family goes through the personal side's row or the page is refused
        self.assertIn('val tripRows = trips.map { tripRowView(it, AgentRoute.CAESAR) ?: return null }', FAMILY_RULES)
        self.assertIn('if (trip.side != side ', DAY_RULES)

    def test_the_calendar_keeps_the_two_sides_apart(self):
        self.assertIn('workTitles: Map<String, String> = emptyMap(),\n    personalTitles: Map<String, String> = emptyMap(),', DAY_RULES)
        self.assertIn('(if (work) workTitles else personalTitles)[event.id]', DAY_RULES)
        self.assertIn('if ((work && !seesWork) || (!work && !seesPersonal)) return null', DAY_RULES)
        self.assertIn('if (!work && event.meeting != null) return null', DAY_RULES)
        self.assertIn('if ((!seesWork && workTrips.isNotEmpty()) || (!seesPersonal && personalTrips.isNotEmpty())) return null', DAY_RULES)
        self.assertIn('workTrips.map { tripRowView(it, AgentRoute.PUNCH) ?: return null }', DAY_RULES)
        self.assertIn('personalTrips.map { tripRowView(it, AgentRoute.CAESAR) ?: return null }', DAY_RULES)
        # the reply itself carries no title and no place
        reply = DAY_RULES.split('data class CalendarNextEvent(')[1].split(')')[0] + DAY_RULES.split('data class CalendarDayResponse(')[1].split(')')[0]
        for field in ('title', 'place', 'name', 'who'):
            self.assertNotIn('val %s' % field, reply)

    def test_nothing_on_these_screens_orders_or_buys(self):
        self.assertIn("toast('Added to tasks. Nothing was bought.'", PROTOTYPE)
        self.assertEqual(re.findall(r'on(?:Pick|AddNote|OpenPerson|OpenTrip|OpenMeeting|Tab): \(', DAY + FAMILY).__len__(), 7)
        for text in (DAY, FAMILY, DAY_RULES, FAMILY_RULES):
            for word in ('uriHandler', 'LocalUriHandler', 'Open Delta', 'Open Marriott', 'I booked it'):
                self.assertNotIn(word, text)


class Tokens(unittest.TestCase):
    def test_every_colour_and_size_comes_from_the_tokens(self):
        for name, text in SCREENS.items():
            code = text.replace('widthDp = 412', '')
            self.assertEqual(re.findall(r'Color\(0x\w+\)|\b\d+(?:\.\d+)?\.(?:dp|sp)\b', code), [], name)
            used = short(text, NAMES[name])
            self.assertGreater(len(used), 12, name)
            for token in used:
                group, key = token.split('.')
                self.assertRegex(TOKENS.split('object %s {' % group)[1].split('\n    }')[0], r'val %s\b' % key, '%s: %s' % (name, token))
            for alias, group in NAMES[name].items():
                self.assertIn('private val %s = TreehouseTokens.%s\n' % (alias, group), text)
            self.assertNotIn('CommandCard', text)
            self.assertIn('PrototypeCard(content = content)', text)

    def test_the_switch_is_the_prototypes(self):
        # .seg{background:var(--card);border-radius:14px;margin-bottom:12px}.seg button{min-height:46px;border-radius:14px;color:var(--dim);font-weight:500}
        self.assertIn('background:var(--card);border-radius:14px;margin-bottom:12px}.seg button{min-height:46px;text-align:center;border-radius:14px;color:var(--dim);font-weight:500}.seg [aria-pressed=true]{background:var(--sage);color:#17342a}', STYLE)
        head = DAY.split('internal fun CalendarPageHead(')[1].split('internal fun CalendarDayContent(')[0]
        self.assertLessEqual({'Colors.card', 'Colors.sage', 'Colors.page', 'Colors.dim', 'Sizes.segment', 'Space.s12', 'Type.button'},
                             short(head, NAMES['CalendarDayContent.kt']))
        self.assertIn('private val daySwitchShape = RoundedCornerShape(TreehouseTokens.Radius.field)', DAY)
        self.assertEqual([number(n) for n in ('Radius.field', 'Sizes.segment', 'Space.s12')], ['14', '46', '12'])
        self.assertIn('role = Role.Tab', head)
        # the label is in the personal colour because the prototype files the calendar under Personal
        self.assertIn("{id:'cal',s:'personal',n:'Calendar and trips'", PROTOTYPE)
        self.assertIn('Text(CALENDAR_LABEL, style = dayType.label, color = dayColors.personal)', head)
        self.assertIn('Text(CALENDAR_TITLE, style = dayType.title, color = dayColors.ink, modifier = Modifier.padding(top = daySpace.s2, bottom = daySpace.s14))', head)
        self.assertIn('h1{font-size:26px;line-height:1.15;font-weight:700;margin:2px 0 14px}', STYLE)

    def test_rows_take_the_tokens_the_prototype_css_gives_them(self):
        self.assertIn('.it{display:flex;gap:12px;align-items:center;padding:11px 0;width:100%;min-height:48px}.it:last-child{padding-bottom:2px}', STYLE)
        for name, start, end in (('CalendarDayContent.kt', 'private fun DayRow(', 'private fun DaySource('),
                                 ('FamilyPageContent.kt', 'private fun FamilyRowFrame(', 'private fun FamilyOpenRow(')):
            row = short(SCREENS[name].split(start)[1].split(end)[0], NAMES[name])
            self.assertEqual(row, {'Sizes.row', 'Sizes.border', 'Colors.line', 'Space.s11', 'Space.s2', 'Space.s12', 'Sizes.icon', 'Colors.dim'}, name)
        self.assertEqual([number(n) for n in ('Sizes.row', 'Space.s11', 'Space.s2', 'Space.s12', 'Sizes.icon')], ['48', '11', '2', '12', '24'])

    def test_text_takes_the_style_and_colour_the_prototype_css_gives_it(self):
        # the family label and a person's relation are personal labels; the foot is dim
        self.assertIn('<p class="lab p">${t.o}</p><h1 style="margin-bottom:6px">${t.n}</h1><p>${t.w}</p>', PROTOTYPE)
        self.assertIn('view.label?.let { Text(it, style = familyType.label, color = familyColors.personal) }', FAMILY)
        self.assertIn('Text(view.name, style = familyType.title, color = familyColors.ink, modifier = Modifier.padding(top = familySpace.s2, bottom = familySpace.s6))', FAMILY)
        self.assertIn('view.line?.let { Text(it, style = familyType.body, color = familyColors.ink) }', FAMILY)
        self.assertIn('Text(view.label, style = familyType.label, color = familyColors.personal)', FAMILY)
        self.assertIn('<p class="dim">Only Caesar sees this.', PROTOTYPE)
        self.assertIn('Text(view.foot, style = familyType.small, color = familyColors.dim)', FAMILY)
        # a row: a medium title over dim lines
        self.assertIn('<b>${KIN[k].n}</b><span class="dim">${KIN[k].w}</span>', PROTOTYPE)
        self.assertIn('Text(row.title, style = familyType.button, color = familyColors.ink)\n                        Text(row.line, style = familyType.small, color = familyColors.dim)', FAMILY)
        # buttons: "Add a note" filled, "Pick" outlined, both 44 tall with 12 corners and 14 at the sides
        self.assertIn('<button class="btn fill" data-a="tell" data-i="kin:${i}" data-v="${t.n}">Add a note</button>', PROTOTYPE)
        self.assertIn('<button class="btn line" data-a="gift" data-i="${g[0]}">Pick</button>', PROTOTYPE)
        self.assertRegex(FAMILY, r'colors = filled,[^\n]*\{\n\s+Text\("Add a note"')
        self.assertRegex(FAMILY, r'colors = outlined,[^\n]*border = edge,[^\n]*\{\n\s+Text\("Pick"')
        self.assertIn('private val familyButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)', FAMILY)
        self.assertIn('private val familyButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)', FAMILY)
        self.assertEqual(FAMILY.count('Modifier.heightIn(min = familySizes.touch)'), 2)
        # the calendar: side words in their colours; a meeting's time and line dim
        self.assertIn('row.sideLabel?.let { Text(it, style = dayType.label, color = if (row.work) dayColors.work else dayColors.personal) }', DAY)
        self.assertIn('row.over?.let { Text(it, style = dayType.small, color = dayColors.dim) }', DAY)


class Previews(unittest.TestCase):
    def test_each_screen_has_its_previews(self):
        names = lambda text: re.findall(r'@Preview\(name = "([^"]+)", widthDp = 412\)\n@Composable\nprivate fun \w+Preview\(\)', text)
        self.assertEqual(names(DAY), ['Calendar, today and next (31)', 'Calendar, today and next, Work only',
                                      'Calendar, today and next, Personal only'])
        self.assertEqual(names(FAMILY), ['Family and friends (34)', 'Family and friends, one person',
                                         'Family and friends, one person with a gift picked'])
        for text in (DAY, FAMILY):
            self.assertEqual(len(names(text)), text.count('@Preview'))
        self.assertIn('| `31-calendar-today-and-next.png` | Calendar, today and next |', INDEX)
        self.assertIn('| `34-family-and-friends.png` | Family and friends |', INDEX)
        self.assertIn('design/screens/31-calendar-today-and-next.png', DAY)
        self.assertIn('design/screens/34-family-and-friends.png', FAMILY)

    def test_the_calendar_preview_is_the_prototypes_data(self):
        data = preview_part(DAY)
        for words in ('Vela Thermal check-in', 'Kestrel Optics, letter of credit', 'Hardware founders dinner', 'Dentist', 'Theo’s birthday',
                      'San Francisco', 'Wisconsin, family', 'Sam Ortega, CFO', 'Nina Cole, CFO'):
            self.assertIn(words, data)
            self.assertIn(words, PROTOTYPE)
        # two and three things to raise, as the prototype's two meetings have
        meet = PROTOTYPE.split('const MEET={')[1].split('const TRIP={')[0]
        self.assertEqual([len(re.findall(r"'[^']*'", up)) for up in re.findall(r"up:\[([^\]]*)\]", meet)], [2, 3])
        self.assertIn('"m1" to "Sam Ortega, CFO · 2 things to raise"', data)
        self.assertIn('"m2" to "Nina Cole, CFO · 3 things to raise"', data)
        # the times and days of the prototype's "Next" card
        for event in ('CalendarNextEvent("w1", "work", "2026-12-24T11:00", meeting = "m1")', 'CalendarNextEvent("w2", "work", "2026-12-24T14:00", meeting = "m2")',
                      'CalendarNextEvent("p1", "personal", "2026-12-24T15:00")', 'CalendarNextEvent("w7", "work", "2027-01-07T18:00")',
                      'CalendarNextEvent("p5", "personal", "2027-01-16", allDay = true)'):
            self.assertIn(event, data)
        self.assertIn("sf:{s:'work',n:'San Francisco',w:'Tue, Jan 12 to Thu, Jan 14'", PROTOTYPE)
        self.assertIn('TripSummary("sf", "work", "San Francisco", "planned", "2027-01-12", "2027-01-14", left = listOf("flights", "hotel", "meetings"), peopleToSee = 3)', data)
        self.assertIn("ppl:['priya','jonah','ana']", PROTOTYPE)
        self.assertIn("wi:{s:'personal',n:'Wisconsin, family',w:'Fri, Jul 2 to Tue, Jul 6'", PROTOTYPE)

    def test_the_preview_trips_say_what_steps_left_says(self):
        """A trip row's "left" is trip_plan.steps_left() for the saved trip."""
        work = dict(id='sf', side='work', steps=[])
        self.assertEqual(trip_plan.steps_left(work)['left'], ['flights', 'hotel', 'meetings'])
        personal = dict(id='wi', side='personal', steps=[dict(key='hotel', state='done')])  # staying with family
        self.assertEqual(trip_plan.steps_left(personal)['left'], ['flights'])
        for data in (preview_part(DAY), preview_part(FAMILY)):
            self.assertIn('TripSummary("wi", "personal", "Wisconsin, family", "planned", "2027-07-02", "2027-07-06", left = listOf("flights"))', data)

    def people(self):
        """The prototype's two people as family_notes reads them. Dates the prototype leaves out are made up."""
        return [
            dict(id='theo', side='personal', name='Theo', relation='Your nephew', birthday='2019-01-16',
                 ideas=[dict(id='g1', side='personal', name='Model rocket kit', about_cents=3500, noted_on='2026-12-20'),
                        dict(id='g2', side='personal', name='Marble run', about_cents=4500, noted_on='2026-12-20')],
                 given=[dict(side='personal', on='2026-01-16', occasion='birthday', name='building bricks'),
                        dict(side='personal', on='2025-12-25', occasion='holiday', name='dinosaur book')],
                 notes=[dict(id='n1', side='personal', on='2026-12-01', text='Loves space and anything with wheels.'),
                        dict(id='n2', side='personal', on='2026-11-20', text='Already has the big train set.')]),
            dict(id='ruth', side='personal', name='Grandma Ruth', relation='Family', birthday=None, last_contact='2026-12-06',
                 last_contact_how='called', keep_in_touch_days=14),
        ]

    def test_the_family_preview_is_what_family_notes_gives_for_the_prototypes_people(self):
        data = preview_part(FAMILY)
        page = family_notes.family_page(authorize=lambda: True, read_people=self.people, today='2026-12-24')
        self.assertEqual(page['people'], 2)
        (theo,), (ruth,) = page['coming_up'], page['keep_in_touch']
        self.assertEqual((theo['date'], theo['days'], theo['turns'], theo['today'], theo['gift_ideas'], theo['picked']),
                         ('2027-01-16', 23, 8, False, 2, 0))
        self.assertIn('FamilyComingUp("theo", "Theo", "Your nephew", "2027-01-16", 23, turns = 8, giftIdeas = 2)', data)
        self.assertEqual((ruth['last_contact'], ruth['how'], ruth['days_since'], ruth['every_days'], ruth['due']),
                         ('2026-12-06', 'called', 18, 14, True))
        self.assertIn('FamilyTouch("ruth", "Grandma Ruth", "Family", "2026-12-06", "called", 18, everyDays = 14, due = true)', data)
        self.assertIn('people = 2,', data)
        # and the words the rules make of it are the prototype's
        kin = PROTOTYPE.split('const KIN={')[1].split('const triprow')[0]
        for words in ("w:'Turns 8 on Sat, Jan 16'", "w:'Last called Dec 6'", "o:'Your nephew'", "o:'Family'"):
            self.assertIn(words, kin)
        self.assertIn('if (turns == null) "Birthday $on" else "Turns $turns $on"', FAMILY_RULES)
        self.assertIn('"called" -> "Last called"', FAMILY_RULES)

    def test_the_person_preview_is_what_family_notes_gives_for_theo(self):
        data = preview_part(FAMILY)
        person = family_notes.person_page(authorize=lambda: True, read_people=self.people, person_id='theo', today='2026-12-24')
        self.assertEqual((person['side'], person['agent'], person['ideas_by']), ('personal', 'caesar', 'caesar'))
        for field in ('side = "personal"', 'agent = "caesar"', 'ideasBy = "caesar"', 'birthday = FamilyBirthday("2027-01-16", 23, turns = 8)'):
            self.assertIn(field, data)
        self.assertEqual([(i['id'], i['name'], i['about_cents'], i['picked']) for i in person['gift_ideas']],
                         [('g1', 'Model rocket kit', 3500, False), ('g2', 'Marble run', 4500, False)])
        self.assertIn('FamilyGiftIdea("g1", "Model rocket kit", 3500, notedOn = "2026-12-20", picked = picked, taskId = if (picked) "t1" else null)', data)
        self.assertIn('FamilyGiftIdea("g2", "Marble run", 4500, notedOn = "2026-12-20")', data)
        self.assertIn("g:[['Model rocket kit','About $35'],['Marble run','About $45']]", PROTOTYPE)
        self.assertEqual([(n['id'], n['on'], n['text']) for n in person['notes']],
                         [tuple(m) for m in re.findall(r'FamilyNote\("(\w+)", "([\d-]+)", "([^"]+)"\)', data)])
        self.assertEqual([(g['on'], g['occasion'], g['name']) for g in person['given']],
                         [tuple(m) for m in re.findall(r'FamilyGiven\("([\d-]+)", "(\w+)", "([^"]+)"\)', data)])
        self.assertEqual(len(person['gift_ideas']), 2)
        self.assertLessEqual(len(person['gift_ideas']), family_notes.MAX_IDEAS)
        self.assertIn('internal const val FAMILY_MAX_IDEAS = %d' % family_notes.MAX_IDEAS, FAMILY_RULES)
        self.assertEqual(set(re.findall(r'"(\w+)" -> "Last \w+"', FAMILY_RULES)), set(family_notes.HOW))
        self.assertEqual(set(re.findall(r'^        "(\w+)" -> ', FAMILY_RULES.split('internal fun givenLine')[1].split('internal fun familyPageView')[0], re.M)),
                         set(family_notes.OCCASIONS))

    def test_a_picked_gift_is_only_ever_a_task_for_taylor(self):
        pick = family_notes.pick_gift(authorize=lambda: True, read_people=self.people, person_id='theo', idea_id='g1', today='2026-12-24')
        self.assertEqual((pick['needs_confirmation'], pick['buys']), (True, False))
        self.assertEqual(pick['task']['title'], 'Order Model rocket kit for Theo')
        self.assertEqual(pick['task']['due'], '2027-01-11')  # the prototype's "By Jan 11"
        self.assertIn("d:'By Jan 11'", PROTOTYPE)
        self.assertIn('onPick: (personId: String, ideaId: String) -> Unit', FAMILY)


class Tidy(unittest.TestCase):
    def test_no_import_is_left_unused(self):
        for name, text in SCREENS.items():
            body = re.sub(r'^import .*$', '', text, flags=re.M)
            for line in re.findall(r'^import (\S+(?: as \w+)?)$', text, re.M):
                used = line.split(' as ')[-1].split('.')[-1]
                self.assertRegex(body, r'\b%s\b' % used, '%s imports %s and does not use it' % (name, line))

    def test_the_rules_the_screens_call_exist_and_are_tested(self):
        for screen, rules, test, calls in (
                (DAY, DAY_RULES + read('CalendarWeekRules.kt'), read('CalendarDayRulesTest.kt', TESTS) + read('CalendarWeekRulesTest.kt', TESTS),
                 ('calendarDayView', 'calendarSourceLine')),
                (FAMILY, FAMILY_RULES, read('FamilyPageRulesTest.kt', TESTS), ('familyPageView', 'familyPersonView'))):
            for call in calls:
                self.assertIn('%s(' % call, screen)
                self.assertRegex(rules, r'internal fun %s\(' % call)
                self.assertIn('%s(' % call, test)

    def test_the_status_words_stay_honest(self):
        for name, text in list(SCREENS.items()) + [('CalendarDayRules.kt', DAY_RULES), ('FamilyPageRules.kt', FAMILY_RULES)]:
            self.assertIn('// Draft, not compiled.', text, name)
        section = ASSUMPTIONS.split(SECTION)[1].split('\n## ')[0]
        self.assertIn('not compiled', section)
        self.assertIn('trip page', section)
        for claim in ('it builds', 'it compiles', 'is working', 'works on', 'is done'):
            self.assertNotIn(claim, section)


if __name__ == '__main__':
    unittest.main()
