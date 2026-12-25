"""Reading checks on the trip page draft written Dec 24 (TripPage*.kt under android/, picture 33).
The Kotlin is not compiled here, so these only read it: that its words are the prototype's, that
it has no prices and no booking, that the only way out of the app is the two plain links Taylor
allowed on Dec 25 (the airline's and the hotel's front page, opened by his tap), that every colour
and size comes from
TreehouseTokens.kt, that people to see stay on the work side, and that the preview data is the
prototype's made-up data and what trip_people.py and trip_plan.py give for it.
Passing does not mean the Kotlin builds, and says nothing about how it looks on a phone.
"""
import re
import unittest
from pathlib import Path

import trip_people
import trip_plan

HERE = Path(__file__).resolve().parent
MAIN = HERE / 'android' / 'app' / 'src' / 'main' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
TESTS = HERE / 'android' / 'app' / 'src' / 'test' / 'java' / 'com' / 'm57' / 'hermescontrol' / 'ui' / 'shell'
PROTOTYPE = (HERE / 'design' / 'prototype.html').read_text(encoding='utf-8')
STYLE = PROTOTYPE.split('<script')[0]
TOKENS = (MAIN.parent.parent / 'theme' / 'TreehouseTokens.kt').read_text(encoding='utf-8')
ASSUMPTIONS = (HERE / 'ASSUMPTIONS.md').read_text(encoding='utf-8')
SECTION = '## Trip page draft'
SCREEN = (MAIN / 'TripPageContent.kt').read_text(encoding='utf-8')
RULES = (MAIN / 'TripPageRules.kt').read_text(encoding='utf-8')
KOTLIN_TEST = (TESTS / 'TripPageRulesTest.kt').read_text(encoding='utf-8')
BODY = SCREEN.split('\n// Previews.')[0].split('\n@Composable\ninternal fun ', 1)[1]
PREVIEW = SCREEN.split('\n// Previews.')[1]
TRIP_PAGE = PROTOTYPE.split("if(k==='trip')")[1].split("if(k==='kin')")[0]
ALIASES = {'pageColors': 'Colors', 'pageType': 'Type', 'pageSpace': 'Space', 'pageSizes': 'Sizes'}

# Words the page draws that the prototype does not have, each written down in ASSUMPTIONS.md.
NOT_IN_PROTOTYPE = {'This trip is unavailable right now.'}


def short(text):
    found = set(re.findall(r'TreehouseTokens\.(\w+\.\w+)', text))
    for alias, group in ALIASES.items():
        found |= {'%s.%s' % (group, key) for key in re.findall(r'\b%s\.(\w+)' % alias, text)}
    return found


def number(name):
    group, key = name.split('.')
    return re.search(r'val %s = (\d+)\.dp' % key, TOKENS.split('object %s {' % group)[1]).group(1)


class Words(unittest.TestCase):
    def test_every_fixed_word_the_page_draws_is_in_the_prototype(self):
        drawn = re.findall(r'(?:Text|Button)\("([^"$]{3,})"', BODY)
        self.assertEqual(sorted(drawn), ['Draft', 'I booked it', 'Preview the trip debrief', 'This trip is unavailable right now.'])
        for words in drawn:
            if words not in NOT_IN_PROTOTYPE:
                self.assertIn('>%s<' % words, TRIP_PAGE, words)
        section = ASSUMPTIONS.split(SECTION)[1].split('\n## ')[0]
        for words in NOT_IN_PROTOTYPE:
            self.assertIn(words, section)

    def test_the_words_the_rules_make_are_the_prototypes(self):
        for words in ("opt('fl','Flight',", "opt('ho','Hotel',", '<span class="tag">Booked</span>', '<span class="warn">Not booked</span>',
                      '<h2>People to see</h2>', '<h2>After the trip</h2>', "o.now?'You wrote today':'Hasn’t replied to you'",
                      "l:'Last contact Oct 2'", "l:'Never contacted'", '${t.by} is helping with this one.',
                      "'<p class=\"dim\">On your last day, '+t.by+' asks what worked and what to change. Your answers shape the next trip plan.</p>'"):
            self.assertIn(words, PROTOTYPE)
        for words in ('"flights" -> "Flight"', '"hotel" -> "Hotel"', 'if (booked) "Booked" else "Not booked"',
                      'internal const val TRIP_PEOPLE_TITLE = "People to see"', 'internal const val TRIP_AFTER_TITLE = "After the trip"',
                      'if (sent == today) "You wrote today" else "Hasn’t replied to you"', 'last == null -> "Never contacted"', '"Last contact ${',
                      'helper = "${agent.label} is helping with this one."',
                      '"On your last day, ${agent.label} asks what worked and what to change. Your answers shape the next trip plan."'):
            self.assertIn(words, RULES)
        self.assertEqual(trip_people.NOBODY, 'No one on record there yet.')
        self.assertIn('"%s"' % trip_people.NOBODY, KOTLIN_TEST)

    def test_the_page_is_in_the_prototypes_order(self):
        marks = ['Text(view.datesLine', 'Text(view.place', 'Text(view.helper', 'for (step in view.steps)', 'Text(TRIP_PEOPLE_TITLE', 'Text(TRIP_AFTER_TITLE']
        places = [BODY.index(mark) for mark in marks]
        self.assertEqual(places, sorted(places))
        page = TRIP_PAGE.split('return bk+`')[1]
        places = [page.index(mark) for mark in ('${t.w}</p>', '${t.n}</h1>', 'is helping with this one', "opt('fl','Flight'", "opt('ho','Hotel'",
                                                 '<h2>People to see</h2>', '<h2>After the trip</h2>')]
        self.assertEqual(places, sorted(places))
        self.assertEqual(trip_plan.STEPS['work'][:2], ('flights', 'hotel'))
        # an idea has no "After the trip" in the prototype either
        self.assertIn("${t.idea?'':`<section class=\"card\"><h2>After the trip</h2>", TRIP_PAGE)
        self.assertIn('after = if (trip.status == "planned")', RULES)

    def test_what_the_picture_has_and_the_page_leaves_out_is_said_in_both_places(self):
        """Prices and options, the open times and where the trip came from. The two links are no longer
        left out (Taylor, Dec 25); before his answer this test held the drafts to no link at all."""
        for words in ('Open ${site}', 'href="${url}" target="_blank"', "'https://www.delta.com','Delta'", "'https://www.marriott.com','Marriott'",
                      'Made-up prices.', 'Open times: ${t.free}.', '${t.src}.'):
            self.assertIn(words, TRIP_PAGE)
        code = re.sub(r'^\s*//.*$', '', SCREEN + RULES, flags=re.M)
        for words in ('Made-up prices', 'Open times', 'price', 'cents', 'a night', '$1', '$2',
                      'UriHandler', 'uriHandler', 'Intent', 'startActivity', 'WebView', 'http://'):
            self.assertNotIn(words, code, words)
        section = ASSUMPTIONS.split(SECTION)[1].split('\n## ')[0]
        for words in ('prices', 'Open Delta', 'Open Marriott', 'Open times', 'where the trip came from', 'for Taylor'):
            self.assertIn(words, section)
        self.assertIn('It knowingly does NOT look like picture 33 in three places', SCREEN)
        self.assertIn('the flight and hotel cards have no options and no prices', SCREEN.replace('\n// ', ' '))


class Links(unittest.TestCase):
    """Taylor, Dec 25: plain links that open Delta and Marriott are allowed. Links only; nothing
    books or buys."""
    CODE = re.sub(r'^\s*//.*$', '', SCREEN + RULES, flags=re.M)

    def test_the_two_links_are_trip_plans_own_and_the_prototypes(self):
        found = dict(re.findall(r'"(\w+)" to TripStepLink\("([^"]+)", "[^"]+"\)', RULES))
        self.assertEqual(found, {key: link['label'] for key, link in trip_plan.LINKS.items()})
        addresses = dict(re.findall(r'"(\w+)" to TripStepLink\("[^"]+", "([^"]+)"\)', RULES))
        self.assertEqual(addresses, {key: link['url'] for key, link in trip_plan.LINKS.items()})
        for site, link in (('Delta', trip_plan.LINKS['flights']), ('Marriott', trip_plan.LINKS['hotel'])):
            self.assertEqual(link['label'], 'Open %s' % site)                     # the prototype's "Open ${site}"
            self.assertIn("'%s','%s')" % (link['url'], site), TRIP_PAGE)         # and its own address for that site

    def test_no_other_address_is_anywhere_in_the_two_files(self):
        self.assertEqual(sorted(re.findall(r'https?://[^"\s)]*', self.CODE)),
                         sorted(link['url'] for link in trip_plan.LINKS.values()))
        self.assertNotIn('http', re.sub(r'^\s*//.*$', '', SCREEN, flags=re.M))  # the screen holds no address at all

    def test_the_address_is_fixed_and_carries_nothing_about_the_trip(self):
        for address in re.findall(r'https://[^"]*', RULES):
            self.assertRegex(address, r'^https://www\.\w+\.com$')
        self.assertNotIn('${', ''.join(re.findall(r'TripStepLink\([^)]*\)', RULES)))
        # no reply field can bring an address: the link type is not one the server sends
        self.assertNotIn('@Serializable\ndata class TripStepLink', RULES)
        self.assertIn('internal data class TripStepLink(val label: String, val address: String)', RULES)

    def test_a_link_shows_only_on_a_step_still_to_do(self):
        self.assertIn('if (booked) null else TRIP_STEP_LINKS[key]', RULES)
        inside = BODY.split('if (!step.booked) {')[1].split('view.people?.let')[0]
        self.assertIn('step.link?.let { link -> TripPageFilledButton(link.label) { onOpenLink(link.address) } }', inside)
        self.assertEqual(BODY.count('onOpenLink('), 1)
        # the same as trip_plan.step_links(): none for a step he says is booked, none for meetings
        trip = dict(id='sf', side='work', status='planned', steps=[dict(key='flights', state='done')])
        self.assertEqual([link['key'] for link in trip_plan.step_links(trip)], ['hotel'])

    def test_the_link_is_the_filled_button_before_i_booked_it_as_in_the_prototype(self):
        self.assertIn('<a class="btn fill" href="${url}" target="_blank" rel="noopener">Open ${site}</a><button class="btn line" data-a="booked"', TRIP_PAGE)
        row = BODY.split('if (!step.booked) {')[1]
        self.assertLess(row.index('TripPageFilledButton('), row.index('TripPageOutlinedButton("I booked it")'))
        self.assertIn('Arrangement.spacedBy(pageSpace.s8)', row.split('TripPageFilledButton(')[0])
        self.assertRegex(STYLE, r'\.acts\{display:flex;flex-wrap:wrap;gap:8px')
        self.assertIn('.btn.fill{background:var(--green);color:#17342a}', STYLE)
        self.assertIn('ButtonDefaults.buttonColors(containerColor = pageColors.green, contentColor = pageColors.page)', SCREEN)

    def test_the_tap_is_handed_back_and_this_file_opens_nothing(self):
        self.assertIn('onOpenLink: (address: String) -> Unit', SCREEN)
        for word in ('LocalUriHandler', 'uriHandler', 'Intent', 'startActivity', 'CustomTabs', 'WebView', 'openUri'):
            self.assertNotIn(word, self.CODE)
        # a link is not a booking: the step is still to do until he says "I booked it"
        self.assertNotIn('onBooked', BODY.split('TripPageFilledButton(')[1].split('}')[0])

    def test_the_kotlin_test_holds_the_two_links(self):
        for words in ('TripStepLink("Open Delta", "https://www.delta.com")', 'TripStepLink("Open Marriott", "https://www.marriott.com")',
                      'assertNull(tripStepCard("flights", listOf("hotel"))!!.link)'):
            self.assertIn(words, KOTLIN_TEST)

    def test_every_preview_passes_a_tap_that_does_nothing(self):
        self.assertEqual(PREVIEW.count('{ _, _ -> }, {}, {}, { _, _ -> }, {})'), 3)


    def test_i_booked_it_is_his_word_and_nothing_is_booked(self):
        self.assertIn('TripPageOutlinedButton("I booked it") { onBooked(view.id, step.key) }', BODY)
        self.assertIn('onBooked: (tripId: String, step: String) -> Unit', SCREEN)
        # what the caller does with that tap: trip_plan.mark_step, which only records it
        trip = dict(id='sf', side='work', status='planned', steps=[])
        self.assertEqual(trip_plan.mark_step(trip, 'flights'), dict(trip='sf', key='flights', state='done'))
        self.assertEqual(trip_plan.steps_left(dict(trip, steps=[dict(key='flights', state='done')]))['left'], ['hotel', 'meetings'])
        self.assertIn('TripPageContent(tripPagePreviewWork(listOf("hotel", "meetings"))', PREVIEW)
        # a booked step offers no button
        self.assertIn('if (!step.booked) {', BODY)


class OneSide(unittest.TestCase):
    def test_people_to_see_never_reach_the_personal_side(self):
        self.assertIn('if (people != null && agent != AgentRoute.PUNCH) return null', RULES)
        self.assertIn('val row = tripRowView(trip, agent) ?: return null', RULES)
        self.assertIn('TripPageContent(trip, AgentRoute.CAESAR, tripPagePreviewToday, null,', PREVIEW)
        # what may cross to Caesar from a work trip is the city and the dates only, and that is trip_people's to give
        self.assertEqual(trip_people.CROSSES, ('place', 'start', 'end', 'week_of'))

    def test_a_draft_is_offered_only_as_trip_people_offers_it(self):
        self.assertIn('val offers = person.action == "draft"', RULES)
        self.assertIn('if (offers != (person.outreach == null) || offers != person.needsConfirmation) return null', RULES)
        self.assertIn('if (person.kind !in setOf("prospect", "quiet_contact")', RULES)
        self.assertEqual(trip_people.KINDS[:2], ('prospect', 'quiet_contact'))
        self.assertIn('internal const val TRIP_PAGE_MAX_PEOPLE = %d' % trip_people.MAX_PEOPLE, RULES)
        self.assertIn('if (person.offersDraft) TripPageOutlinedButton("Draft") { onDraft(view.id, person.id) }', BODY)


class Tokens(unittest.TestCase):
    def test_every_colour_and_size_comes_from_the_tokens(self):
        code = SCREEN.replace('widthDp = 412', '')
        self.assertEqual(re.findall(r'Color\(0x\w+\)|\b\d+(?:\.\d+)?\.(?:dp|sp)\b', code), [])
        used = short(SCREEN)
        self.assertGreater(len(used), 12)
        for token in used:
            group, key = token.split('.')
            self.assertRegex(TOKENS.split('object %s {' % group)[1].split('\n    }')[0], r'val %s\b' % key, token)
        for alias, group in ALIASES.items():
            self.assertIn('private val %s = TreehouseTokens.%s\n' % (alias, group), SCREEN)
        self.assertNotIn('CommandCard', SCREEN)
        self.assertIn('Column(Modifier.padding(bottom = pageSpace.s10)) { PrototypeCard(content = content) }', SCREEN)

    def test_each_piece_takes_the_style_the_prototype_css_gives_it(self):
        # the head: dates as a label in the side's colour, the place as h1 with 6 under it, the dim line with 14 under it
        self.assertIn('<p class="${lab(t.s)}">${t.w}</p><h1 style="margin-bottom:6px">${t.n}</h1><p class="dim" style="margin-bottom:14px">', TRIP_PAGE)
        self.assertIn('val side = if (agent == AgentRoute.PUNCH) pageColors.work else pageColors.personal', BODY)
        self.assertIn('Text(view.datesLine, style = pageType.label, color = side)', BODY)
        self.assertIn('Text(view.place, style = pageType.title, color = pageColors.ink, modifier = Modifier.padding(top = pageSpace.s2, bottom = pageSpace.s6))', BODY)
        self.assertIn('Text(view.helper, style = pageType.small, color = pageColors.dim, modifier = Modifier.padding(bottom = pageSpace.s14))', BODY)
        # a step card: heading and status in a row 12 apart; "Not booked" small and gold; "Booked" the shared tag
        self.assertIn('<div class="row"><h2 class="sp">${name}</h2>', TRIP_PAGE)
        self.assertIn('.row{display:flex;align-items:center;gap:12px}', STYLE)
        self.assertIn('if (step.booked) PrototypeTag(step.status) else Text(step.status, style = pageType.small, color = pageColors.gold)', BODY)
        # a person: medium name over a dim line, a line above the row, the last row 2 from the foot of the card
        self.assertIn('<b>${PPL[x].n}</b><span class="dim">', TRIP_PAGE)
        self.assertIn('Text(person.name, style = pageType.button, color = pageColors.ink)\n                            Text(person.line, style = pageType.small, color = pageColors.dim)', BODY)
        row = short(BODY.split('card.rows.forEachIndexed')[1].split('card.more?.let')[0])
        self.assertLessEqual({'Sizes.row', 'Sizes.border', 'Colors.line', 'Space.s11', 'Space.s2', 'Space.s12'}, row)
        # the name opens the person and "Draft" is its own outlined button, as in the prototype
        self.assertIn('<button class="sp" data-a="open" data-i="person:${x}">', TRIP_PAGE)
        self.assertIn('<button class="btn line" data-a="draft" data-i="${x}" data-v="${i}">Draft</button>', TRIP_PAGE)
        self.assertIn('Column(Modifier.weight(1f).clickable(role = Role.Button, onClick = { onOpenPerson(person.id) }))', BODY)
        # after the trip: a dim line and an outlined button 10 under it
        self.assertIn('<button class="btn line" style="margin-top:10px" data-a="tell" data-i="trip:${i}" data-v="the ${t.n} trip">Preview the trip debrief</button>', TRIP_PAGE)
        self.assertIn('Row(Modifier.padding(top = pageSpace.s10)) {\n                    TripPageOutlinedButton("Preview the trip debrief")', BODY)
        # the outlined button itself
        self.assertIn('.btn{min-height:44px;padding:0 14px;border-radius:12px;font-weight:500;color:var(--green)', STYLE)
        button = short(SCREEN.split('private fun TripPageOutlinedButton(')[1].split('\n// Previews.')[0])
        self.assertEqual(button, {'Colors.green', 'Sizes.touch', 'Sizes.border', 'Colors.line', 'Type.button'})
        self.assertIn('private val pageButtonShape = RoundedCornerShape(TreehouseTokens.Radius.button)', SCREEN)
        self.assertIn('private val pageButtonPadding = PaddingValues(horizontal = TreehouseTokens.Space.s14)', SCREEN)
        self.assertEqual([number(n) for n in ('Sizes.touch', 'Radius.button', 'Space.s14', 'Space.s10', 'Space.s6')], ['44', '12', '14', '10', '6'])


class Previews(unittest.TestCase):
    def test_the_page_has_its_previews(self):
        names = re.findall(r'@Preview\(name = "([^"]+)", widthDp = 412\)\n@Composable\nprivate fun \w+Preview\(\)', SCREEN)
        self.assertEqual(names, ['Trip page, San Francisco, nothing booked (33)', 'Trip page, San Francisco, flight booked',
                                 'Trip page, Wisconsin, a personal trip'])
        self.assertEqual(len(names), SCREEN.count('@Preview'))
        self.assertIn('| `33-trip-page.png` | Trip page |', (HERE / 'design' / 'screens' / 'INDEX.md').read_text(encoding='utf-8'))
        self.assertIn('design/screens/33-trip-page.png', SCREEN)
        entries = (HERE / 'android' / 'preview' / 'src' / 'main' / 'java' / 'com' / 'taylorwanty' / 'treehouse' / 'preview' / 'PreviewEntries.kt').read_text(encoding='utf-8')
        for name in names:
            self.assertIn('"%s"' % name, entries)

    def test_the_preview_trips_are_the_prototypes(self):
        self.assertIn("sf:{s:'work',n:'San Francisco',w:'Tue, Jan 12 to Thu, Jan 14'", PROTOTYPE)
        self.assertIn('TripSummary("sf", "work", "San Francisco", "planned", "2027-01-12", "2027-01-14", left = left, peopleToSee = 3)', PREVIEW)
        self.assertIn("wi:{s:'personal',n:'Wisconsin, family',w:'Fri, Jul 2 to Tue, Jul 6'", PROTOTYPE)
        self.assertIn('TripSummary("wi", "personal", "Wisconsin, family", "planned", "2027-07-02", "2027-07-06", left = listOf("flights"))', PREVIEW)
        self.assertIn("by:'Punch'", PROTOTYPE)
        self.assertIn("by:'Caesar'", PROTOTYPE)

    def test_the_preview_people_are_what_trip_people_gives_for_the_prototypes_three(self):
        """Made-up records for the prototype's three people; the dates behind its lines are made up to fit them."""
        contacts = [
            dict(id='priya', side='work', name='Priya Shah', city='San Francisco', company_id='brightline', role='Founder',
                 last_contact='2026-11-12', source='Dinner'),
            dict(id='jonah', side='work', name='Jonah Kim', city='San Francisco', company_id=None, role='Partner',
                 last_contact='2026-10-02', source='Conference'),
            dict(id='ana', side='work', name='Ana Reyes', city='San Francisco', company_id='harbor', role='Founder',
                 last_contact=None, source='Harbor Robotics'),
        ]
        prospects = [dict(side='work', company_id='brightline', added_by='punch', added_on='2026-12-01'),
                     dict(side='work', company_id='harbor', added_by='punch', added_on='2026-12-24')]
        outreach = [dict(id='o1', side='work', person='priya', state='sent', sent_on='2026-12-21')]
        trip = dict(id='sf', side='work', place='San Francisco', status='planned', start='2027-01-12', end='2027-01-14')
        reply = trip_people.people_to_see(authorize=lambda: True, read_contacts=lambda: contacts, read_prospects=lambda: prospects,
                                          read_colleagues=lambda: [], read_outreach=lambda: outreach, trip=trip, today='2026-12-24')
        self.assertEqual((reply['trip'], reply['place'], reply['more'], reply['nobody'], reply['note']),
                         ('sf', 'San Francisco', 0, None, trip_people.NOTE))
        text = lambda value: 'null' if value is None else ('"%s"' % value if isinstance(value, str) else str(value))
        lines = []
        for p in reply['people']:
            line = 'TripPerson(%s)' % ', '.join(text(p[k]) for k in ('kind', 'id', 'name', 'role', 'company_id', 'last_contact', 'days_quiet', 'source'))
            line = line[:-1]
            if p['outreach'] is not None:
                line += ', outreach = "%s", sentOn = "%s"' % (p['outreach'], p['sent_on'])
            if p['action'] is not None:
                line += ', action = "%s", needsConfirmation = %s' % (p['action'], 'true' if p['needs_confirmation'] else 'false')
            lines.append(line + '),')
        self.assertEqual(len(lines), 3)
        self.assertEqual(re.findall(r'^        (TripPerson\(.*\),)$', PREVIEW, re.M), lines)
        self.assertIn('trip = "sf",\n    place = "San Francisco",', PREVIEW)
        self.assertIn('note = TRIP_FOOTER,', PREVIEW)
        self.assertIn('internal const val TRIP_FOOTER = "%s"' % trip_people.NOTE, (MAIN / 'TripPlanRules.kt').read_text(encoding='utf-8'))
        # the three are the prototype's, with the prototype's lines
        self.assertIn("ppl:['priya','jonah','ana']", PROTOTYPE)
        for name in ('Priya Shah', 'Jonah Kim', 'Ana Reyes'):
            self.assertIn("n:'%s'" % name, PROTOTYPE)


class Tidy(unittest.TestCase):
    def test_no_import_is_left_unused(self):
        body = re.sub(r'^import .*$', '', SCREEN, flags=re.M)
        for line in re.findall(r'^import (\S+(?: as \w+)?)$', SCREEN, re.M):
            used = line.split(' as ')[-1].split('.')[-1]
            self.assertRegex(body, r'\b%s\b' % used, 'imports %s and does not use it' % line)

    def test_the_rules_the_page_calls_exist_and_are_tested(self):
        self.assertIn('tripPageView(', BODY)
        for call in ('tripPageView', 'tripPeopleCard', 'tripPersonLine', 'tripStepCard'):
            self.assertRegex(RULES, r'internal fun %s\(' % call)
            self.assertIn('%s(' % call, KOTLIN_TEST)

    def test_the_status_words_stay_honest(self):
        for text in (SCREEN, RULES):
            self.assertIn('// Draft, not compiled.', text)
        section = ASSUMPTIONS.split(SECTION)[1].split('\n## ')[0]
        self.assertIn('not compiled', section)
        for claim in ('it builds', 'it compiles', 'is working', 'works on', 'is done'):
            self.assertNotIn(claim, section)


if __name__ == '__main__':
    unittest.main()
