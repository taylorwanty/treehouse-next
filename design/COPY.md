# Every word the prototype shows

So the app's wording can match the prototype exactly. Read from `design/prototype.html` as frozen on Dec 24, 2026 (made-up data), by `design/copy_crawl.py`: it opened the file in a browser with the network off, tapped every button it could find for about four minutes, and wrote down the words on each screen, sheet and toast. Nothing here was typed from memory.

**Status: written and logic-tested.** `test_copy.py` holds this list to the prototype file and the Python modules' wording to this list. Nobody has compared it with the Kotlin drafts or with the app on the Pixel.

## How to read it
- One part per screen, then one per sheet (by its title), then toasts. Words are in the order they were first seen.
- **Kind** says what the words are: `title` (the big one), `heading`, `label` (small coloured line), `button`, `button, second line`, `dim helper line`, `warning line`, `tag`, `text`, `chat message`, `placeholder` (grey words in an empty box), `filled in already` (words the prototype puts in a box for him), `spoken label` (read aloud by the screen reader, not seen), `link out`, `toast`.
- **First seen with** is the switch (All, Work, Personal) and the view it was on when the words first appeared.
- Company names, people, amounts and dates are the prototype's made-up data. They are listed because they are on the screen; the real app shows real ones in the same places.

## What this list cannot promise
- **Numbers.** A line that differs from an earlier line on the same screen only in its numbers is listed once ("Habits 2/5", not also "Habits 3/5").
- **Not every state.** The reading stopped after about four minutes with screens still waiting, most of them the same screens with different boxes ticked. Wording in the prototype's file that it never reached is listed at the end of the read part, under "In the prototype file but not reached", so nothing plain is missing; but a line the prototype builds from pieces, in a state the reading never reached, would not be here.
- **Lines read together.** Where two short pieces sit side by side in one row, they are sometimes read as one line ("Your Claude chats Reported by you, not read automatically").
- **Words I typed.** The reading typed sample words into empty boxes to get past them. Those are left out. Notes it saved show up in the "Your notes" and "Note on this screen" sheets as screen names; they are the prototype's own.
- **Not the same every time.** Which screens it reaches in four minutes varies a little. An earlier reading reached one row on Act that this one did not ("Review Alder Rail", second line "Staged for review"); this one reached the saved Investment check answers, which that one did not.
- **Sentences he can tap into a box** ("The data room is open.", "Sent the term sheet.") are also listed joined in the orders the reading happened to tap them.
- The date on Home is the day the reading ran, set to Thursday, December 24.
- Where a later decision differs from the prototype (the six "+" choices, no dollar value on points, Sunday's open time), `design/NOTES.md` says so and the decision wins. This file lists what the prototype shows, not what was decided after.

## Where each reference picture's words are
| Picture in `design/screens/` | Screen | Parts below |
|---|---|---|
| `01-home-morning.png` | Home, morning | Always there; Home |
| `02-home-midday-with-headline.png` | Home, midday with headline | Always there; Home |
| `03-home-evening.png` | Home, evening | Always there; Home |
| `04-morning-briefing.png` | Morning Briefing | Sheet: Morning Briefing |
| `05-story-on-a-colleague-company.png` | Story on a colleague company | Sheet: Marlow Systems cuts a fifth of its staff |
| `06-heads-up-note.png` | Heads-up note | Sheet: Note to Dana Whitfield |
| `07-funded-company-best-way-in.png` | Funded company, best way in | Funded company page |
| `08-meeting-page.png` | Meeting page | Meeting page |
| `09-client-with-two-open-items.png` | Client with two open items | Portfolio company page |
| `10-deal-page.png` | Deal page | Deal page |
| `11-add-sheet.png` | Add sheet | Sheet: Add |
| `12-search.png` | Search | Sheet: Search |
| `13-status-menu.png` | Status menu | Sheet: Status |
| `14-projects.png` | Projects | Sheet: Projects |
| `15-project-page.png` | Project page | Sheet: Mac reliability |
| `16-project-chat.png` | Project chat | Project chat; Chat |
| `17-routines.png` | Routines | Sheet: Routines |
| `18-usage.png` | Usage | Sheet: Usage |
| `19-connections.png` | Connections | Sheet: Connections |
| `20-chat-all.png` | Chat, all | Chat |
| `21-chat-add-to-chat.png` | Chat, add to chat | Sheet: Add to chat |
| `22-news-all.png` | News, all | News |
| `23-news-portfolio.png` | News, portfolio | News |
| `24-intelligence.png` | Intelligence | Intelligence |
| `25-pipeline.png` | Pipeline | Pipeline and portfolio |
| `26-portfolio.png` | Portfolio | Pipeline and portfolio |
| `27-colleague-company.png` | Colleague company | Portfolio company page |
| `28-colleague-page.png` | Colleague page | Colleague page |
| `29-investor-page.png` | Investor page | Investor page |
| `30-prospects.png` | Prospects | Prospects |
| `31-calendar-today-and-next.png` | Calendar, today and next | Calendar and trips |
| `32-calendar-this-week.png` | Calendar, this week | Calendar and trips |
| `33-trip-page.png` | Trip page | Trip page |
| `34-family-and-friends.png` | Family and friends | Family and friends |
| `35-health.png` | Health | Health |
| `36-investment-check.png` | Investment check | Investment check |
| `37-money-points-and-perks.png` | Money, points and perks | Money |
| `38-act-commitments.png` | Act, commitments | Act |
| `39-act-suggested.png` | Act, suggested | Act |
| `40-act-daily.png` | Act, daily | Act |
| `41-home-work-only.png` | Home, work only | Always there; Home |
| `42-home-personal-only.png` | Home, personal only | Always there; Home |
| `43-offline-banner.png` | Offline banner | Always there |

## The prototype's words

<!-- read from the prototype: start -->

### Always there

| Kind | Words | First seen with |
|---|---|---|
| text | Prototype. All data is made up. | All, morning |
| button | Leave a note | All, morning |
| spoken label | Scope | All, morning |
| button | All | All, morning |
| button | Work | All, morning |
| button | Personal | All, morning |
| spoken label | Search | All, morning |
| spoken label | Add | All, morning |
| spoken label | Profile and status | All, morning |
| spoken label | Main | All, morning |
| button | Home | All, morning |
| button | Intelligence | All, morning |
| button | News | All, morning |
| button | Act | All, morning |
| button | Chat | All, morning |
| text | Mac offline since 12:06 PM. Showing saved information. New messages will wait and send once. | All, morning, offline |

### Home

| Kind | Words | First seen with |
|---|---|---|
| spoken label | Preview time of day | All, morning |
| button | Morning | All, morning |
| button | Midday | All, morning |
| button | Evening | All, morning |
| label | Thursday, December 24 | All, morning |
| title | Good morning | All, morning |
| button | Briefing | All, morning |
| button, second line | 2 funded, 3 on your portfolio | All, morning |
| button | Harbor Robotics | All, morning |
| button, second line | $18M Series A · Led by Tidewater Ventures | All, morning |
| tag | In Prospects | All, morning |
| button | Lattice Forge | All, morning |
| button, second line | $6M seed · Led by Keel Seed Fund | All, morning |
| button | Portfolio news | All, morning |
| button, second line | 2 on your companies · 1 big change at Dana’s | All, morning |
| heading | Today’s plan | All, morning |
| button | Send Lattice Forge intro to Maya | All, morning |
| button, second line | Due today | All, morning |
| button | Reply to the Tidewater team | All, morning |
| button, second line | Overdue since Monday | All, morning |
| button | Book the vet | All, morning |
| button, second line | Due Friday | All, morning |
| button | 5 deals and clients need you | All, morning |
| heading | Today | All, morning |
| button | Calendar | All, morning |
| button, second line | 11:00 AM | All, morning |
| button | Vela Thermal check-in | All, morning |
| button, second line | Sam Ortega, CFO · 2 things to raise | All, morning |
| button, second line | 2:00 PM | All, morning |
| button | Kestrel Optics, letter of credit | All, morning |
| button, second line | Nina Cole, CFO · 3 things to raise | All, morning |
| dim helper line | 3:00 PM | All, morning |
| text | Dentist | All, morning |
| dim helper line | Work meetings copied Friday. Newer invites may be missing. | All, morning |
| heading | Reach out today | All, morning |
| button | Review all | All, morning |
| button | Maya Ortiz | All, morning |
| button, second line | Last contact Jun 3 · Due to reconnect | All, morning |
| button, second line | New Series A · No contact yet | All, morning |
| heading | Morning reading | All, morning |
| button | Trade talks resume after a two-month pause | All, morning |
| button, second line | The World in Brief | All, morning |
| button | Small caps lead as rate worries ease | All, morning |
| button, second line | Fundstrat, morning note | All, morning |
| button | Habits 2/5 · Workouts 1/3 | All, morning |
| button | 2 meals logged | All, morning |
| button, second line | Last: Chicken rice bowl | All, morning |
| button | Log meal | All, morning |
| heading | Deals and clients | Work, morning |
| button | See all 5 | Work, morning |
| button | Orbit Loom | Work, morning |
| button, second line | Finish reviewing the data room | Work, morning |
| button, second line | Data room review · Opened 3 days ago | Work, morning |
| button | Kestrel Optics, growth loan | Work, morning |
| button, second line | Hold the intro call on the new loan | Work, morning |
| button, second line | Intro call · Nina asked on Dec 18 | Work, morning |
| button | Ridgeline Storage | Work, morning |
| button, second line | Send comments on the loan documents | Work, morning |
| button, second line | Underwriting and loan docs · Due Tue, Dec 29 | Work, morning |
| button | Devon Clarke | Work, morning |
| button, second line | Last contact Sep 12 · Due to reconnect | Work, morning |
| title | This afternoon | All, midday |
| button, second line | Confirmed · Wall Street Journal · 11:02 AM | All, midday |
| button | Fed holds rates steady and signals one cut next year | All, midday |
| button, second line | Tap to read. It moves to News once you have. | All, midday |
| heading | Next | All, midday |
| label | Caesar | All, midday |
| heading | F45 at 5:30 PM may fit your day | All, midday |
| dim helper line | Recovery is good, and you haven’t done upper body in 9 days. Based on the calendar Treehouse can see. | All, midday |
| button | View class | All, midday |
| button | Not today | All, midday |
| heading | Just out of a meeting? | All, midday |
| dim helper line | Talk it through while it’s fresh | All, midday |
| button | Record | All, midday |
| heading | Still to do | All, midday |
| button | Morning Briefing | All, midday |
| button, second line | Not read yet · 2 funded companies | All, midday |
| heading | Follow-ups | All, midday |
| title | Wrap up the day | All, evening |
| button | Nimbus Farms’ finance chief is leaving | All, evening |
| button, second line | Unread since this morning · your client | All, evening |
| text | 0 tasks done · 0 messages sent · 2 of 5 habits · 2 meals logged | All, evening |
| heading | Set up tomorrow | All, evening |
| button | Plan it | All, evening |
| dim helper line | Pick up to three things. They lead your morning. | All, evening |
| warning line | Caesar: take the chicken out tonight for tomorrow’s dinner. | All, evening |
| heading | Investment read | All, evening |
| button | Caesar’s take and ideas | All, evening |
| button, second line | Connects Fundstrat with The Economist | All, evening |
| heading | Needs booking | All, evening |
| button | San Francisco | All, evening |
| button, second line | Tue, Jan 12 to Thu, Jan 14 | All, evening |
| button, second line | No flight or hotel yet · 3 people to see | All, evening |
| button | Theo | All, evening |
| button, second line | Turns 8 on Sat, Jan 16 | All, evening |
| button, second line | 2 gift ideas saved | All, evening |
| button, second line | Read | All, morning |
| text | 0 tasks done · 0 messages sent | Work, evening |
| text | 0 tasks done · 2 of 5 habits · 2 meals logged | Personal, evening |
| button, second line | Intro requested | All, morning |
| button, second line | Reached out | All, morning |
| button, second line | In contact | All, morning |
| button, second line | Passed | All, morning |
| button, second line | Last: Eggs and toast | All, morning |
| button, second line | Last: Greek yogurt and berries | All, morning |
| button, second line | Last: Salmon, rice and greens | All, morning |
| dim helper line | Send Lattice Forge intro to Maya | All, evening |
| dim helper line | Reply to the Tidewater team | All, evening |
| dim helper line | Book the vet | All, evening |
| button, second line | Schedule a call with their investor | Work, morning |
| button, second line | Investor call · Moved today | Work, morning |
| button | Kestrel Optics | Work, morning |
| button, second line | Letter of credit: collect their signed form | Work, morning |
| button, second line | Started last week | Work, morning |
| button | Priya Shah | All, morning |
| button, second line | No reply. Send a nudge? | All, morning |
| button | Take the chicken out of the freezer | All, morning |
| button, second line | Before class | All, morning |
| text | 1 task done · 0 messages sent · 2 of 5 habits · 2 meals logged | All, evening |
| button | Add | All, morning |
| button | Vela Thermal | Work, morning |
| button, second line | Review the data room | Work, morning |
| button, second line | Data room review · Moved today | Work, morning |
| button | Picoflow | Work, morning |
| button, second line | Finish underwriting and loan documents | Work, morning |
| button, second line | Underwriting and loan docs · Moved today | Work, morning |
| heading | You’re in for 5:30 PM | All, midday |
| dim helper line | Take the chicken out before you leave. It’s in your tasks. | All, midday |
| button | Look into Harbor Robotics | Work, morning |
| button, second line | No due date | Work, morning |
| button, second line | Reminder: tomorrow morning | Work, morning |
| button | Send a short intro to our team | Work, morning |
| button, second line | Tomorrow | Work, morning |
| dim helper line | Send Lattice Forge intro to Maya, Reply to the Tidewater team | All, evening |
| dim helper line | Send Lattice Forge intro to Maya, Book the vet | All, evening |
| dim helper line | Reply to the Tidewater team, Book the vet | All, evening |
| button, second line | From your update | Work, morning |
| text | 1 task done · 0 messages sent | Work, evening |
| button | Seattle | Work, evening |
| button, second line | Idea: week of Feb 8, dates not set | Work, evening |
| button | Set a time with the | Work, morning |
| dim helper line | Send Lattice Forge intro to Maya, Reply to the Tidewater team, Book the vet | All, evening |
| button | Follow up with Maya Ortiz | Work, morning |
| button | Follow up with Harbor Robotics | Work, morning |
| button | Follow up with Devon Clarke | Work, morning |
| text | 0 tasks done · 1 message sent · 2 of 5 habits · 2 meals logged | All, evening |
| text | 0 tasks done · 1 message sent | Work, evening |

### Intelligence

| Kind | Words | First seen with |
|---|---|---|
| label | Thursday, December 24 | All |
| title | Intelligence | All |
| label | Work | All |
| button, second line | Pipeline and portfolio · Today | All |
| button | 5 need something from you | All |
| button, second line | Venture · Today | All |
| button | Seed rounds in robotics are getting larger | All |
| button, second line | Not fully checked | All |
| button, second line | Deep Tech Radar · Monday | All |
| button | Four new companies worth a look | All |
| button, second line | Investors · Today | All |
| button | Tidewater Ventures is doing more hardware | All |
| button, second line | Prospects · Today | All |
| button | Punch added 2 companies | All |
| button, second line | Records check · This week | All |
| button | 3 gaps worth filling | All |
| button, second line | Events and networking · Thu, Jan 7, 6:00 PM | All |
| button | Hardware founders dinner | All |
| label | Personal | All |
| button, second line | World · Today | All |
| button | Talks lower the risk of a tariff jump this winter | All |
| button, second line | Investment · Today | All |
| button | Broader market strength supports the current plan | All |
| button, second line | Calendar and trips · Next 6 months | All |
| button | San Francisco has no flight yet | All |
| button, second line | Family and friends · 2 gift ideas | All |
| button | Theo’s birthday is Jan 16 | All |
| button, second line | Investment check · Later idea | All |
| button | Small companies are below your plan | All |
| button, second line | Money · Later idea | All |
| button | One subscription to review | All |
| button, second line | Health · Today | All |
| button | 2 meals logged, 1 of 3 workouts this week | All |

### News

| Kind | Words | First seen with |
|---|---|---|
| label | Thursday, December 24 | All, Portfolio |
| title | News | All, Portfolio |
| button | All | All, Portfolio |
| button | Portfolio | All, Portfolio |
| button | Funding | All, Portfolio |
| button | The Economist | All, Portfolio |
| button | Fundstrat | All, Portfolio |
| button | Defense | All, Portfolio |
| button | Saved | All, Portfolio |
| label | Your companies | All, Portfolio |
| button | Portfolio · yours | All, Portfolio |
| button, second line | New | All, Portfolio |
| button | Kestrel Optics wins a $12M Air Force contract | All, Portfolio |
| button, second line | The three-year award covers sensors for cargo aircraft. Deliveries start next summer. | All, Portfolio |
| button | Nimbus Farms’ finance chief is leaving | All, Portfolio |
| button, second line | The company says a search is under way. No reason was given. | All, Portfolio |
| label | Big changes at colleagues’ companies | All, Portfolio |
| button | Portfolio · Dana’s company | All, Portfolio |
| button | Marlow Systems cuts a fifth of its staff | All, Portfolio |
| button, second line | The Boston company says it is narrowing to two product lines after a slow year. | All, Portfolio |
| button | Show routine news on colleagues’ companies, 1 | All, Portfolio |
| dim helper line | From the Google News alerts Punch receives by email. Last checked 6:10 AM. | All, Portfolio |
| button | Harbor Robotics raises $18M Series A for port inspection | All, All |
| button, second line | The El Segundo company sells robots that check cranes and hulls. The round will double its field team. | All, All |
| button | Trade talks resume after a two-month pause | All, All |
| button, second line | Negotiators agreed on an agenda but not on tariffs. A first text is expected next month. | All, All |
| button | Lattice Forge closes $6M seed for metal 3D printing | All, All |
| button, second line | The Long Beach startup prints heat exchangers for aerospace suppliers. | All, All |
| button | Small caps lead as rate worries ease | All, All |
| button, second line | The note argues the move is broadening beyond large technology names. | All, All |
| button | Navy opens $40M call for autonomous inspection | All, All |
| button, second line | Proposals close in February. Small businesses can apply directly. | All, All |
| button | Why shipping costs are falling again | All, All |
| button, second line | New vessels are arriving faster than demand is growing. | All, All |
| button | Past Briefings Every morning, newest first | All, All |
| dim helper line | Nothing saved yet. Open a story and tap Save. | All, Saved |
| button, second line | Read | All, Portfolio |
| button | Portfolio · Raj’s company | All, Portfolio |
| button | Cascade Aerospace opens a second plant | All, Portfolio |
| button, second line | The new site near Tacoma adds room for engine testing. | All, Portfolio |
| button | Hide routine news | All, Portfolio |
| button | Headline | All, All |
| button | Fed holds rates steady and signals one cut next year | All, All |
| button, second line | The vote was unanimous. Officials pointed to slower hiring and steady prices. | All, All |
| button, second line | Saved | All, Portfolio |

### Act

| Kind | Words | First seen with |
|---|---|---|
| label | Thursday, December 24 | All, sug |
| title | Act | All, sug |
| button | Commitments | All, sug |
| button | Suggested | All, sug |
| button | Daily | All, sug |
| heading | Drafts ready | All, sug |
| button | Ana Reyes | All, sug |
| button, second line | Punch drafted a LinkedIn message | All, sug |
| heading | 3 follow-ups to review | All, sug |
| dim helper line | Contacts as of Dec 16 | All, sug |
| button | Maya Ortiz | All, sug |
| button, second line | Last contact Jun 3 · Due to reconnect | All, sug |
| button | Harbor Robotics | All, sug |
| button, second line | New Series A · No contact yet | All, sug |
| button | Devon Clarke | All, sug |
| button, second line | Last contact Sep 12 · Due to reconnect | All, sug |
| heading | Waiting for a reply | All, sug |
| button | Priya Shah | All, sug |
| button, second line | Sent 3 days ago · Comes back in 4 days | All, sug |
| button | Preview: one week later | All, sug |
| label | Caesar | All, sug |
| heading | F45 at 5:30 PM may fit your day | All, sug |
| dim helper line | Recovery is good, and you haven’t done upper body in 9 days. Based on the calendar Treehouse can see. | All, sug |
| button | View class | All, sug |
| button | Not today | All, sug |
| heading | Ideas from Caesar | All, sug |
| button, second line | Trade idea | All, sug |
| button | Small-cap fund: consider adding | All, sug |
| button, second line | Fundstrat’s December list favors small caps. You hold very little. | All, sug |
| button, second line | Subscription | All, sug |
| button | Streaming bundle, $24 a month | All, sug |
| button, second line | Not used in 60 days. | All, sug |
| dim helper line | Caesar stops at three suggestions a day. | All, sug |
| heading | Tasks | All, commit |
| button | Send Lattice Forge intro to Maya | All, commit |
| button, second line | Due today | All, commit |
| button | Reply to the Tidewater team | All, commit |
| button, second line | Overdue since Monday | All, commit |
| button | Book the vet | All, commit |
| button, second line | Due Friday | All, commit |
| heading | Deals and clients, your move | All, commit |
| button | See all | All, commit |
| button | Orbit Loom | All, commit |
| button, second line | Finish reviewing the data room | All, commit |
| button, second line | Data room review · Opened 3 days ago | All, commit |
| button | Kestrel Optics, growth loan | All, commit |
| button, second line | Hold the intro call on the new loan | All, commit |
| button, second line | Intro call · Nina asked on Dec 18 | All, commit |
| button | Ridgeline Storage | All, commit |
| button, second line | Send comments on the loan documents | All, commit |
| button, second line | Underwriting and loan docs · Due Tue, Dec 29 | All, commit |
| button | Kestrel Optics | All, commit |
| button, second line | Letter of credit: collect their signed form | All, commit |
| button, second line | Started last week | All, commit |
| button | Nimbus Farms | All, commit |
| button, second line | Quarterly call is 3 weeks late | All, commit |
| button, second line | Last call Sep 2 | All, commit |
| button | Grocery list | All, commit |
| button, second line | 5 items, waiting for your review | All, commit |
| heading | Needs your decision | All, commit |
| text | Keep the Wednesday reading digest? | All, commit |
| dim helper line | You haven’t opened it in four weeks. | All, commit |
| button | Keep | All, commit |
| button | Stop it | All, commit |
| heading | Work rhythm | All, daily |
| dim helper line | Tracked for you from what you do. Nothing to tick off. | All, daily |
| button | Read the Morning Briefing | All, daily |
| button, second line | Not yet | All, daily |
| button | Reach out to someone | All, daily |
| button, second line | 0 sent today | All, daily |
| button | Recap today’s meetings | All, daily |
| button, second line | 0 of 2 recapped | All, daily |
| button | Clear your moves on deals and clients | All, daily |
| button, second line | 5 left | All, daily |
| heading | Habits | All, daily |
| button | Meditate | All, daily |
| button, second line | Done | All, daily |
| button | Voice journal | All, daily |
| button, second line | Today | All, daily |
| button | Spanish | All, daily |
| button | Read 20 min | All, daily |
| button | Morning walk in sunlight | All, daily |
| text | Workouts | All, daily |
| dim helper line | 1 of 3 this week | All, daily |
| button | Log | All, daily |
| heading | Meals | All, daily |
| button | Log meal | All, daily |
| text | Eggs and toast | All, daily |
| dim helper line | About 380 cal, estimated | All, daily |
| button | Edit | All, daily |
| text | Chicken rice bowl | All, daily |
| heading | No reply after a week | All, sug |
| button, second line | No reply. Send a nudge? | All, sug |
| button, second line | Read | All, daily |
| button, second line | Approved. Not ordered in this prototype. | All, commit |
| button, second line | Intro requested | All, sug |
| button, second line | Reached out | All, sug |
| button, second line | In contact | All, sug |
| button, second line | Passed | All, sug |
| button, second line | Schedule a call with their investor | All, commit |
| button, second line | Investor call · Moved today | All, commit |
| button | Take the chicken out of the freezer | All, commit |
| button, second line | Before class | All, commit |
| button, second line | Hold the intro call | All, commit |
| button, second line | Intro call · Added today | All, commit |
| button | Vela Thermal | All, commit |
| button, second line | Review the data room | All, commit |
| button, second line | Data room review · Moved today | All, commit |
| button | Picoflow | All, commit |
| button, second line | Finish underwriting and loan documents | All, commit |
| button, second line | Underwriting and loan docs · Moved today | All, commit |
| button | Look into Harbor Robotics | All, commit |
| button, second line | No due date | All, commit |
| button | Order model rocket kit for Theo | All, commit |
| button, second line | By Jan 11 | All, commit |
| button, second line | Reminder: tomorrow morning | All, commit |
| button, second line | Your Email message | All, sug |
| button, second line | Sent today · Comes back in 7 days | All, sug |
| button | Cancel the streaming bundle | All, commit |
| button, second line | Tomorrow | All, commit |
| button | Send a short intro to our team | All, commit |
| button | Check in after New Year | All, commit |
| button, second line | Jan 5 | All, commit |
| button, second line | From your update | All, commit |
| button | Set a time with the | All, commit |
| button, second line | Your Text message | All, sug |
| button, second line | Your LinkedIn message | All, sug |
| text | Greek yogurt and berries | All, daily |
| button | Follow up with Maya Ortiz | Work, commit |
| button | Follow up with Harbor Robotics | Work, commit |
| button | Follow up with Devon Clarke | Work, commit |
| text | Salmon, rice and greens | All, daily |

### Chat

| Kind | Words | First seen with |
|---|---|---|
| label | Thursday, December 24 | All, punch |
| title | Ask Treehouse | All, punch |
| dim helper line | Just ask. It goes to the right agent, and you can switch it before it sends. | All, punch |
| button | What do we know about Harbor Robotics? | All, punch |
| button | Log eggs and toast | All, punch |
| button | Remind me to follow up with Sam | All, punch |
| button | Prep my Harbor meeting and move my workout | All, punch |
| spoken label | Add a photo, file or recording | All, punch |
| spoken label | Message | All, punch |
| placeholder | Ask Treehouse | All, punch |
| spoken label | Speak | All, punch |
| spoken label | Send | All, punch |
| title | Punch | Work, punch |
| chat message | Morning. Two new companies fit your area today. Want the short version? | Work, punch |
| placeholder | Ask Punch | Work, punch |
| filled in already | About “Harbor Robotics”: | Work, punch |
| title | Caesar | Personal, caesar |
| chat message | Two meals logged so far. You planned a yoga class this week. | Personal, caesar |
| placeholder | Ask Caesar | Personal, caesar |
| filled in already | About “Investment”: | Personal, caesar |
| filled in already | About “Lattice Forge”: | Work, punch |
| text | What do we know about Harbor Robotics? | All, punch |
| dim helper line | Goes to Punch. It’s about work. | All, punch |
| button | Punch | All, punch |
| button | Caesar | All, punch |
| button | Cancel | All, punch |
| button | Send | All, punch |
| text | Log eggs and toast | All, punch |
| dim helper line | Goes to Caesar. It’s personal. | All, punch |
| text | Remind me to follow up with Sam | All, punch |
| dim helper line | Work or personal? Pick one. | All, punch |
| text | Prep my Harbor meeting | All, punch |
| text | move my workout | All, punch |
| filled in already | About “Kestrel Optics wins a $12M Air Force contract”: | Work, punch |
| placeholder | Message Punch in this project | All, punch |
| filled in already | About “Devon Clarke”: | Work, punch |
| filled in already | About “Harbor Robotics raises $18M Series A for port inspection”: | Work, punch |
| filled in already | About “Navy opens $40M call for autonomous inspection”: | Work, punch |
| filled in already | About “Nimbus Farms’ finance chief is leaving”: | Work, punch |
| filled in already | About “Marlow Systems cuts a fifth of its staff”: | Work, punch |
| filled in already | About “Lattice Forge closes $6M seed for metal 3D printing”: | Work, punch |
| filled in already | About “Small-cap fund: consider adding”: | Personal, caesar |
| filled in already | About “Small companies in my 401(k)”: | Personal, caesar |
| filled in already | About “Alder Rail”: | Personal, caesar |
| filled in already | About “Bright Harbor Bank”: | Personal, caesar |
| filled in already | About “Cinder Power”: | Personal, caesar |
| filled in already | About “Delta Forge Tools”: | Personal, caesar |
| filled in already | About “Evergreen Freight”: | Personal, caesar |
| filled in already | About “Fennel Foods”: | Personal, caesar |
| filled in already | About “Granite Cloud”: | Personal, caesar |
| filled in already | About “Hollis Health”: | Personal, caesar |
| filled in already | About “Ivy Circuits”: | Personal, caesar |
| filled in already | About “Keel Seed Fund”: | Work, punch |
| filled in already | About “Venture”: | Work, punch |
| filled in already | About “Events and networking”: | Work, punch |
| dim helper line | Sent | Work, punch |
| dim helper line | Received | Work, punch |
| dim helper line | Working on it | Work, punch |
| dim helper line | Answered | Work, punch |
| chat message | Sample reply from Punch. The real answer would show its sources and dates. | Work, punch |
| filled in already | About “Fed holds rates steady and signals one cut next year”: | Personal, caesar |
| filled in already | About “Trade talks resume after a two-month pause”: | Personal, caesar |
| filled in already | About “Small caps lead as rate worries ease”: | Personal, caesar |
| filled in already | About “Deep Tech Radar”: | Work, punch |
| filled in already | About “World”: | Personal, caesar |
| filled in already | About “Cascade Aerospace opens a second plant”: | Work, punch |
| filled in already | About “Why shipping costs are falling again”: | Personal, caesar |
| dim helper line | Goes to Punch. You chose this. | All, punch |
| dim helper line | Goes to Caesar. You chose this. | All, punch |
| chat message | What do we know about Harbor Robotics? | All, punch |
| dim helper line | Sent · Punch | All, punch |
| dim helper line | Received · Punch | All, punch |
| dim helper line | Working on it · Punch | All, punch |
| dim helper line | Answered · Punch | All, punch |
| dim helper line | Punch | All, punch |
| filled in already | About “Maya Ortiz”: | Work, punch |
| filled in already | About “Investors”: | Work, punch |
| chat message | Attached: Screenshot (prototype, nothing was uploaded) | All, punch |
| chat message | Attached: File (prototype, nothing was uploaded) | All, punch |
| chat message | Attached: Recording (prototype, nothing was uploaded) | All, punch |
| filled in already | About “Priya Shah”: | Work, punch |
| filled in already | About “Jonah Kim”: | Work, punch |
| filled in already | About “Ana Reyes”: | Work, punch |
| chat message | Sample reply from Caesar. Anything he saves would be shown to you first. | Personal, caesar |
| filled in already | About “Lena Brooks”: | Work, punch |
| filled in already | About “Tess Nakamura”: | Work, punch |
| chat message | Log eggs and toast | All, punch |
| dim helper line | Sent · Caesar | All, punch |
| dim helper line | Received · Caesar | All, punch |
| dim helper line | Working on it · Caesar | All, punch |
| dim helper line | Answered · Caesar | All, punch |
| dim helper line | Caesar | All, punch |
| chat message | Prep my Harbor meeting | All, punch |
| chat message | move my workout | All, punch |

### Project chat

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Treehouse build | All, punch |
| label | Project chat with Punch | All, punch |
| title | Design review and next round | All, punch |
| chat message | Where we left off: design being tested for a day. Next: freeze the design, then the build spec. | All, punch |
| title | Home rules | All, punch |
| title | New chat | All, punch |
| dim helper line | New chat. Punch already knows this project’s status, decisions and files. | All, punch |
| button | ‹ Mac reliability | All, punch |
| title | Outage on Dec 23 | All, punch |
| chat message | Where we left off: waiting on you. Next: someone logs in at home, or wait until Jan 6. | All, punch |
| button | ‹ Vault review | All, punch |
| button | ‹ Canopy roadmap | All, punch |
| dim helper line | Sent | All, punch |
| dim helper line | Received | All, punch |
| dim helper line | Working on it | All, punch |
| dim helper line | Answered | All, punch |
| chat message | Sample reply from Punch. The real answer would show its sources and dates. | All, punch |

### Funded company page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, co:harbor |
| label | El Segundo · Robotics | All, co:harbor |
| title | Harbor Robotics | All, co:harbor |
| text | Robots that inspect port cranes and ship hulls. | All, co:harbor |
| tag | Added to Prospects by Punch | All, co:harbor |
| button | Remove | All, co:harbor |
| button | Draft outreach | All, co:harbor |
| button | Add to tasks | All, co:harbor |
| button | Move to pipeline | All, co:harbor |
| heading | Best way in | All, co:harbor |
| tag | Confirmed | All, co:harbor |
| text | You know Devon Clarke at Tidewater Ventures, which led the round. | All, co:harbor |
| dim helper line | Last contact Sep 12 · your records | All, co:harbor |
| button | Open Devon | All, co:harbor |
| button | Draft a message | All, co:harbor |
| text | Dana Whitfield knows people at Tidewater Ventures. | All, co:harbor |
| dim helper line | Your note from October | All, co:harbor |
| button | Ask Dana for an intro | All, co:harbor |
| text | You know Maya Ortiz at Longshore Capital, which also invested. | All, co:harbor |
| dim helper line | Last contact Jun 3 · your records | All, co:harbor |
| button | Open Maya | All, co:harbor |
| heading | $18M Series A | All, co:harbor |
| dim helper line | Announced today · Term sheet newsletter, today | All, co:harbor |
| button | Tidewater Ventures | All, co:harbor |
| button, second line | Led the round | All, co:harbor |
| button | Longshore Capital | All, co:harbor |
| button, second line | Also invested | All, co:harbor |
| heading | What we already know | All, co:harbor |
| text | Punch first noted them in October, when they opened a second test site. | All, co:harbor |
| text | No meeting or message on record. | All, co:harbor |
| dim helper line | Your records as of Dec 16. | All, co:harbor |
| heading | In the news | All, co:harbor |
| button | Harbor Robotics raises $18M Series A for port inspection | All, co:harbor |
| button, second line | Term sheet newsletter | All, co:harbor |
| button | Navy opens $40M call for autonomous inspection | All, co:harbor |
| button, second line | Defense newsletter | All, co:harbor |
| button | Ask Punch about them | All, co:harbor |
| button | Tell Punch something | All, co:harbor |
| label | Long Beach · Advanced manufacturing | All, co:lattice |
| title | Lattice Forge | All, co:lattice |
| text | 3D-printed heat exchangers for aerospace suppliers. | All, co:lattice |
| warning line | Possible | All, co:lattice |
| text | Keel Seed Fund also backs Cascade Aerospace, which Raj Mehta manages. | All, co:lattice |
| dim helper line | Firm portfolio list · no relationship confirmed | All, co:lattice |
| button | Ask Raj if there’s a connection | All, co:lattice |
| heading | $6M seed | All, co:lattice |
| dim helper line | Announced today · Deep tech newsletter, today | All, co:lattice |
| button | Keel Seed Fund | All, co:lattice |
| text | Nothing in your records yet. | All, co:lattice |
| button | Lattice Forge closes $6M seed for metal 3D printing | All, co:lattice |
| button, second line | Deep tech newsletter | All, co:lattice |
| button | Add to Prospects | All, co:harbor |
| button | In your pipeline | All, co:harbor |
| tag | In Prospects | All, co:harbor |
| heading | What you’ve logged | All, co:harbor |
| dim helper line | Logged today | All, co:harbor |

### Pipeline and portfolio

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, deals |
| label | Pipeline and portfolio · Today | All, deals |
| title | Pipeline and portfolio | All, deals |
| button | Pipeline, 5 | All, deals |
| button | Portfolio, 3 | All, deals |
| heading | Where everything is | All, deals |
| spoken label | Intro call | All, deals |
| button | 1 | All, deals |
| button | Intro | All, deals |
| spoken label | Diligence list sent | All, deals |
| button | List | All, deals |
| spoken label | Data room review | All, deals |
| button | Data | All, deals |
| spoken label | Investor call | All, deals |
| button | Invest. | All, deals |
| spoken label | Term sheet out | All, deals |
| button | Terms | All, deals |
| spoken label | Underwriting and loan docs | All, deals |
| button | Docs | All, deals |
| spoken label | Closed | All, deals |
| button | Closed | All, deals |
| heading | Your move | All, deals |
| button | Orbit Loom | All, deals |
| button, second line | Finish reviewing the data room | All, deals |
| button, second line | Data room review · Opened 3 days ago | All, deals |
| button | Kestrel Optics, growth loan | All, deals |
| button, second line | Hold the intro call on the new loan | All, deals |
| button, second line | Intro call · Nina asked on Dec 18 | All, deals |
| button | Ridgeline Storage | All, deals |
| button, second line | Send comments on the loan documents | All, deals |
| button, second line | Underwriting and loan docs · Due Tue, Dec 29 | All, deals |
| heading | Waiting on them | All, deals |
| button | Vela Thermal | All, deals |
| button, second line | Waiting for them to open the data room | All, deals |
| button, second line | Diligence list sent · You sent the list yesterday | All, deals |
| button | Picoflow | All, deals |
| button, second line | Term sheet is with their board | All, deals |
| button, second line | Term sheet out · Sent 6 days ago | All, deals |
| dim helper line | Your Trello pipeline board would stay in step with this. | All, deals |
| button | Kestrel Optics | All, deals |
| button, second line | Letter of credit: collect their signed form | All, deals |
| button, second line | Started last week | All, deals |
| button | Nimbus Farms | All, deals |
| button, second line | Quarterly call is 3 weeks late | All, deals |
| button, second line | Last call Sep 2 | All, deals |
| heading | All caught up | All, deals |
| button | Tern Logistics | All, deals |
| button, second line | All caught up | All, deals |
| button, second line | Last call Dec 10 | All, deals |
| dim helper line | Quarterly calls and investor check-ins come up by themselves when they’re due. | All, deals |
| label | Colleagues’ companies | All, deals |
| button | Dana Whitfield | All, deals |
| button, second line | Boston office | All, deals |
| button | Marlow Systems | All, deals |
| button, second line | In the news: cut a fifth of its staff | All, deals |
| button, second line | Dana Whitfield · Boston | All, deals |
| button | Raj Mehta | All, deals |
| button, second line | Seattle office | All, deals |
| button | Cascade Aerospace | All, deals |
| button, second line | Nothing big this week | All, deals |
| button, second line | Raj Mehta · Seattle | All, deals |
| dim helper line | From the firm’s portfolio list. You only hear about big changes at these. | All, deals |
| text | Intro call | All, deals |
| button | Show all | All, deals |
| text | Diligence list sent | All, deals |
| text | Data room review | All, deals |
| text | Investor call | All, deals |
| dim helper line | No deals at this stage. | All, deals |
| text | Term sheet out | All, deals |
| text | Underwriting and loan docs | All, deals |
| text | Closed | All, deals |
| button, second line | Schedule a call with their investor | All, deals |
| button, second line | Investor call · Moved today | All, deals |
| heading | Stalled | All, deals |
| button, second line | Data room review · Stalled · Opened 3 days ago | All, deals |
| heading | Done | All, deals |
| button, second line | Closed. Ready to move to Portfolio | All, deals |
| button, second line | Closed · Moved today | All, deals |
| button, second line | Waiting for the data room | All, deals |
| button, second line | Diligence list sent · Moved today | All, deals |
| button, second line | Review the data room | All, deals |
| button, second line | Data room review · Moved today | All, deals |
| button, second line | Finish underwriting and loan documents | All, deals |
| button, second line | Underwriting and loan docs · Moved today | All, deals |
| button, second line | Waiting for a signed term sheet | All, deals |
| button, second line | Term sheet out · Moved today | All, deals |
| button | Harbor Robotics | All, deals |
| button, second line | Hold the intro call | All, deals |
| button, second line | Intro call · Added today | All, deals |
| button, second line | Intro call · Stalled · Nina asked on Dec 18 | All, deals |
| button, second line | Underwriting and loan docs · Stalled · Due Tue, Dec 29 | All, deals |
| button, second line | Diligence list sent · Stalled · You sent the list yesterday | All, deals |
| button, second line | Term sheet out · Stalled · Sent 6 days ago | All, deals |
| button, second line | Investor call · Stalled · Moved today | All, deals |

### Calendar and trips

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, cal |
| label | Calendar and trips · Next 6 months | All, cal |
| title | Calendar and trips | All, cal |
| button | Today and next | All, cal |
| button | This week | All, cal |
| heading | Next | All, cal |
| button, second line | 11:00 AM | All, cal |
| button | Vela Thermal check-in | All, cal |
| button, second line | Sam Ortega, CFO · 2 things to raise | All, cal |
| button, second line | 2:00 PM | All, cal |
| button | Kestrel Optics, letter of credit | All, cal |
| button, second line | Nina Cole, CFO · 3 things to raise | All, cal |
| text | Dentist | All, cal |
| dim helper line | Today, 3:00 PM | All, cal |
| label | Personal | All, cal |
| text | Hardware founders dinner | All, cal |
| dim helper line | Thu, Jan 7, 6:00 PM | All, cal |
| label | Work | All, cal |
| text | Theo’s birthday | All, cal |
| dim helper line | Sat, Jan 16 | All, cal |
| heading | Trips | All, cal |
| button | San Francisco | All, cal |
| button, second line | Tue, Jan 12 to Thu, Jan 14 | All, cal |
| button, second line | No flight or hotel yet · 3 people to see | All, cal |
| button | Wisconsin, family | All, cal |
| button, second line | Fri, Jul 2 to Tue, Jul 6 | All, cal |
| button, second line | No flight yet | All, cal |
| heading | Where this comes from | All, cal |
| text | Personal calendar: live, read-only. | All, cal |
| text | Work: copied Friday. Newer invites may be missing. | All, cal |
| heading | Today, Thu Dec 24 | All, cal |
| button | Work | All, cal |
| dim helper line | 3:00 PM | All, cal |
| dim helper line | Looks open after 4:00 PM | All, cal |
| heading | Fri, Dec 25 | All, cal |
| dim helper line | All day | All, cal |
| text | Christmas | All, cal |
| heading | Sat, Dec 26 | All, cal |
| dim helper line | Nothing on the calendar. | All, cal |
| dim helper line | Looks open all day | All, cal |
| heading | Sun, Dec 27 | All, cal |
| text | Dinner with Ruth | All, cal |
| dim helper line | Looks open until 5:00 PM | All, cal |
| heading | Mon, Dec 28 | All, cal |
| dim helper line | 9:30 AM | All, cal |
| text | Team pipeline review | All, cal |
| text | Orbit Loom, data room questions | All, cal |
| dim helper line | Looks open 10:30 AM to 1:00 PM, and after 2:00 PM | All, cal |
| heading | Tue, Dec 29 | All, cal |
| text | Ridgeline Storage, loan documents | All, cal |
| text | F45 class | All, cal |
| dim helper line | Looks open 11:00 AM to 5:00 PM | All, cal |
| heading | Wed, Dec 30 | All, cal |
| text | Lunch with Maya Ortiz | All, cal |
| dim helper line | Looks open morning, and after 1:30 PM | All, cal |
| dim helper line | Switch to All to see open times across work and personal. | Work, cal |
| button, second line | No hotel yet · 3 people to see | All, cal |
| button | Seattle | Work, cal |
| button, second line | Idea: week of Feb 8, dates not set | Work, cal |

### Meeting page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, meet:m1 |
| label | Today, 11:00 AM | All, meet:m1 |
| title | Vela Thermal check-in | All, meet:m1 |
| text | Sam Ortega, CFO | All, meet:m1 |
| button | Record recap | All, meet:m1 |
| button | Open company | All, meet:m1 |
| label | Goal | All, meet:m1 |
| heading | Find out when the data room opens | All, meet:m1 |
| heading | Still open from last time | All, meet:m1 |
| text | You promised to send two customer references. | All, meet:m1 |
| heading | Bring up | All, meet:m1 |
| button | When will the data room open? | All, meet:m1 |
| button | Who else is at the table for the Series B? | All, meet:m1 |
| heading | Worth mentioning | All, meet:m1 |
| text | “With the Fed holding rates, does that change your timing for the Series B?” | All, meet:m1 |
| dim helper line | Wall Street Journal, today | All, meet:m1 |
| heading | What you’ve touched on | All, meet:m1 |
| text | Yesterday: intro call. They want to extend runway before a Series B. | All, meet:m1 |
| button | Tell Punch something | All, meet:m1 |
| label | Today, 2:00 PM | All, meet:m2 |
| title | Kestrel Optics, letter of credit | All, meet:m2 |
| text | Nina Cole, CFO | All, meet:m2 |
| heading | Get the letter of credit form signed | All, meet:m2 |
| text | She was going to send updated forecasts. Nothing on record yet. | All, meet:m2 |
| button | Congratulate them on the Air Force contract, in the news today | All, meet:m2 |
| button | Get the signed form back this week | All, meet:m2 |
| button | How did the second product launch go? | All, meet:m2 |
| text | “Are other sensor makers seeing the same Air Force demand?” | All, meet:m2 |
| dim helper line | Google News alert, today | All, meet:m2 |
| text | Nov 18: quarterly call. New supplier wants a letter of credit. | All, meet:m2 |
| text | Aug 20: second product was slipping to the fall. | All, meet:m2 |
| text | The data room is open. | All, meet:m1 |
| text | Sent the term sheet. | All, meet:m1 |
| text | They signed it. | All, meet:m1 |

### Health

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, health |
| label | Health · Today | All, health |
| title | Health | All, health |
| button | Today | All, health |
| button | Training | All, health |
| button | Food | All, health |
| text | 88% Sleep | All, health |
| text | 74% Recovery | All, health |
| text | Mid Recent load | All, health |
| text | Slept 7h 05m. Sleep debt is 40 min. | All, health |
| dim helper line | Sample numbers, updated 7:02 AM. No wearable is connected yet. | All, health |
| label | Caesar | All, health |
| heading | F45 at 5:30 PM may fit your day | All, health |
| dim helper line | Recovery is good, and you haven’t done upper body in 9 days. Based on the calendar Treehouse can see. | All, health |
| button | View class | All, health |
| button | Not today | All, health |
| button | Preview: a low-recovery day | All, health |
| heading | Recovery this week | All, health |
| spoken label | Recovery for the last seven days | All, health |
| heading | Compared with your usual | All, health |
| text | Heart rate variability | All, health |
| text | 68 | All, health |
| dim helper line | usually 65 | All, health |
| tag | Normal | All, health |
| text | Resting heart rate | All, health |
| text | Steps so far | All, health |
| text | 4,210 | All, health |
| dim helper line | usually 4,000 by now | All, health |
| heading | Tonight | All, health |
| text | Lights out by 10:30 PM for a 6:30 wake-up. | All, health |
| dim helper line | Your first event tomorrow is at 9:00 AM. | All, health |
| heading | Quick check-in | All, health |
| dim helper line | Optional. Three taps, and it never becomes overdue. | All, health |
| text | Late caffeine | All, health |
| button | No | All, health |
| button | Yes | All, health |
| text | Ate close to bedtime | All, health |
| text | Feeling sore | All, health |
| heading | Workouts | All, health |
| button | Log workout | All, health |
| dim helper line | 1 of 3 this week. Last 30 days by type: | All, health |
| text | Lower body | All, health |
| text | Cardio | All, health |
| text | Upper body | All, health |
| text | Yoga | All, health |
| text | Caesar: upper body is your gap. | All, health |
| heading | Recent classes | All, health |
| button | Monday, F45 lower body | All, health |
| button, second line | Squats, lunges, sled push, 45 min | All, health |
| text | Saturday, yoga | All, health |
| dim helper line | Gentle flow, 60 min | All, health |
| heading | Meals | All, health |
| button | Log meal | All, health |
| dim helper line | About 1,000 cal logged so far. Unlogged meals aren’t counted. | All, health |
| text | Eggs and toast | All, health |
| dim helper line | About 380 cal, estimated | All, health |
| button | Edit | All, health |
| text | Chicken rice bowl | All, health |
| heading | Logged calories, last 7 days | All, health |
| text | F | All, health |
| text | S | All, health |
| text | M | All, health |
| text | T | All, health |
| text | W | All, health |
| text | Now | All, health |
| dim helper line | Dashed means nothing was logged, not zero. | All, health |
| text | High Recent load | All, health |
| text | Slept 5h 20m. Sleep debt is 2h 10m. | All, health |
| heading | Take it easy today | All, health |
| dim helper line | Recovery is low. A walk or gentle yoga would suit you better than F45. | All, health |
| button | See yoga times | All, health |
| button | Preview: a good day | All, health |
| tag | Watch | All, health |
| dim helper line | Earlier than usual, to pay back sleep. | All, health |
| heading | You’re in for 5:30 PM | All, health |
| dim helper line | Take the chicken out before you leave. It’s in your tasks. | All, health |
| text | Greek yogurt and berries | All, health |
| dim helper line | About 620 cal logged so far. Unlogged meals aren’t counted. | All, health |
| text | Today, F45 | All, health |
| dim helper line | No details | All, health |
| text | Salmon, rice and greens | All, health |

### Deal page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, deal:orbit |
| label | Industrial textiles · Los Angeles | All, deal:orbit |
| title | Orbit Loom | All, deal:orbit |
| warning line | Your move | All, deal:orbit |
| heading | Finish reviewing the data room | All, deal:orbit |
| dim helper line | Opened 3 days ago. Then call their investor. | All, deal:orbit |
| button | Tell Punch what happened | All, deal:orbit |
| button | Move to Investor call | All, deal:orbit |
| heading | Stage | All, deal:orbit |
| text | Intro call | All, deal:orbit |
| text | Diligence list sent | All, deal:orbit |
| text | Data room review · now | All, deal:orbit |
| text | Investor call | All, deal:orbit |
| text | Term sheet out | All, deal:orbit |
| text | Underwriting and loan docs | All, deal:orbit |
| text | Closed | All, deal:orbit |
| heading | What you’ve touched on | All, deal:orbit |
| text | Two customers make up most of their sales. Ask about renewals. | All, deal:orbit |
| heading | People | All, deal:orbit |
| text | June Park, CEO | All, deal:orbit |
| button | Longshore Capital | All, deal:orbit |
| button, second line | Their investor | All, deal:orbit |
| button | Mark as stalled | All, deal:orbit |
| button | We passed | All, deal:orbit |
| label | Existing client · new request | All, deal:kloan |
| title | Kestrel Optics, growth loan | All, deal:kloan |
| heading | Hold the intro call on the new loan | All, deal:kloan |
| dim helper line | Nina asked on Dec 18 | All, deal:kloan |
| button | Move to Diligence list sent | All, deal:kloan |
| text | Intro call · now | All, deal:kloan |
| text | Data room review | All, deal:kloan |
| text | Nina raised it at the end of the Nov 18 call. | All, deal:kloan |
| text | Nina Cole, CFO | All, deal:kloan |
| button | Kestrel Optics | All, deal:kloan |
| button, second line | Existing client. See the whole relationship | All, deal:kloan |
| label | Grid batteries · Oakland | All, deal:ridge |
| title | Ridgeline Storage | All, deal:ridge |
| heading | Send comments on the loan documents | All, deal:ridge |
| dim helper line | Due Tue, Dec 29. Then closing. | All, deal:ridge |
| button | Move to Closed | All, deal:ridge |
| text | Underwriting and loan docs · now | All, deal:ridge |
| text | Signed the term sheet on Dec 14. | All, deal:ridge |
| text | Asha Rao, CFO | All, deal:ridge |
| button | Tidewater Ventures | All, deal:ridge |
| label | Heat pumps for factories · Torrance | All, deal:vela |
| title | Vela Thermal | All, deal:vela |
| dim helper line | Waiting on them | All, deal:vela |
| heading | Waiting for them to open the data room | All, deal:vela |
| dim helper line | You sent the list yesterday. Nudge on Mon, Dec 28 if nothing arrives. | All, deal:vela |
| button | Move to Data room review | All, deal:vela |
| text | Diligence list sent · now | All, deal:vela |
| text | Intro call yesterday. They want to extend runway before a Series B. | All, deal:vela |
| text | Sam Ortega, CFO | All, deal:vela |
| label | Lab pumps · San Diego | All, deal:pico |
| title | Picoflow | All, deal:pico |
| heading | Term sheet is with their board | All, deal:pico |
| dim helper line | Sent 6 days ago. Check in after New Year. | All, deal:pico |
| button | Move to Underwriting and loan docs | All, deal:pico |
| text | Term sheet out · now | All, deal:pico |
| text | They asked about a longer draw period. | All, deal:pico |
| text | Leo Grant, CFO | All, deal:pico |
| button | Keel Seed Fund | All, deal:pico |
| heading | Schedule a call with their investor | All, deal:orbit |
| dim helper line | Moved today | All, deal:orbit |
| button | Move to Term sheet out | All, deal:orbit |
| text | Investor call · now | All, deal:orbit |
| dim helper line | Stalled | All, deal:orbit |
| dim helper line | Stalled · Opened 3 days ago. Then call their investor. | All, deal:orbit |
| button | Not stalled anymore | All, deal:orbit |
| heading | Waiting for the data room | All, deal:kloan |
| dim helper line | Stalled · Nina asked on Dec 18 | All, deal:kloan |
| dim helper line | Done | All, deal:ridge |
| heading | Closed. Ready to move to Portfolio | All, deal:ridge |
| text | Closed · now | All, deal:ridge |
| dim helper line | Stalled · Due Tue, Dec 29. Then closing. | All, deal:ridge |
| heading | Review the data room | All, deal:vela |
| dim helper line | Stalled · You sent the list yesterday. Nudge on Mon, Dec 28 if nothing arrives. | All, deal:vela |
| heading | Finish underwriting and loan documents | All, deal:pico |
| dim helper line | Stalled · Sent 6 days ago. Check in after New Year. | All, deal:pico |
| heading | Waiting for a signed term sheet | All, deal:orbit |
| dim helper line | Stalled · Moved today | All, deal:orbit |
| label | El Segundo · Robotics | All, deal:harbor |
| title | Harbor Robotics | All, deal:harbor |
| heading | Hold the intro call | All, deal:harbor |
| dim helper line | Added today | All, deal:harbor |
| text | Punch first noted them in October, when they opened a second test site. | All, deal:harbor |
| text | No meeting or message on record. | All, deal:harbor |
| dim helper line | Stalled · Added today | All, deal:harbor |
| text | Sent the term sheet. | All, deal:orbit |
| text | They signed it. | All, deal:orbit |
| text | The data room is open. | All, deal:vela |
| text | The data room is open. Sent the term sheet. | All, deal:orbit |
| text | The data room is open. They signed it. | All, deal:orbit |
| text | Sent the term sheet. The data room is open. | All, deal:orbit |
| text | Sent the term sheet. They signed it. | All, deal:orbit |
| text | They signed it. The data room is open. | All, deal:orbit |
| text | They signed it. Sent the term sheet. | All, deal:orbit |
| text | The data room is open. Sent the term sheet. They signed it. | All, deal:orbit |
| text | The data room is open. They signed it. Sent the term sheet. | All, deal:orbit |
| text | Sent the term sheet. The data room is open. They signed it. | All, deal:orbit |
| text | Sent the term sheet. They signed it. The data room is open. | All, deal:orbit |
| text | They signed it. The data room is open. Sent the term sheet. | All, deal:orbit |
| text | They signed it. Sent the term sheet. The data room is open. | All, deal:orbit |

### Person page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, person:devon |
| label | Principal, Tidewater Ventures | All, person:devon |
| title | Devon Clarke | All, person:devon |
| text | Met twice. You usually email. | All, person:devon |
| dim helper line | Last contact Sep 12 | All, person:devon |
| button | Draft outreach | All, person:devon |
| button | Ask Punch | All, person:devon |
| button | Tell Punch something | All, person:devon |
| button | Tidewater Ventures | All, person:devon |
| button, second line | Their firm | All, person:devon |
| label | Partner, Longshore Capital | All, person:maya |
| title | Maya Ortiz | All, person:maya |
| text | Close contact. You usually text. | All, person:maya |
| dim helper line | Last contact Jun 3 | All, person:maya |
| button | Longshore Capital | All, person:maya |
| label | Founder, Brightline Sensors | All, person:priya |
| title | Priya Shah | All, person:priya |
| text | Met at a dinner in November. | All, person:priya |
| dim helper line | You wrote 3 days ago | All, person:priya |
| label | Partner, Fogline Capital, San Francisco | All, person:jonah |
| title | Jonah Kim | All, person:jonah |
| text | You met at a conference in the fall. | All, person:jonah |
| dim helper line | Last contact Oct 2 | All, person:jonah |
| label | Founder, Harbor Robotics | All, person:ana |
| title | Ana Reyes | All, person:ana |
| text | No contact yet. Maya may know her. | All, person:ana |
| dim helper line | Never contacted | All, person:ana |
| label | Founder, Pinecrest Robotics. In your Prospects | All, person:tess |
| title | Tess Nakamura | All, person:tess |
| text | No contact yet. | All, person:tess |
| label | Partner, Keel Seed Fund | All, person:lena |
| title | Lena Brooks | All, person:lena |
| text | Met once. You usually email. | All, person:lena |
| dim helper line | Last contact Mar 9 | All, person:lena |
| heading | What you’ve logged | All, person:devon |
| dim helper line | Logged today | All, person:devon |

### Investor page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, firm:tide |
| label | Investor | All, firm:tide |
| title | Tidewater Ventures | All, firm:tide |
| text | Early-stage hardware and robotics. | All, firm:tide |
| dim helper line | Three hardware deals since October. | All, firm:tide |
| heading | Who you know there | All, firm:tide |
| button | Devon Clarke | All, firm:tide |
| button, second line | Last contact Sep 12 | All, firm:tide |
| heading | In our portfolio | All, firm:tide |
| button | Marlow Systems | All, firm:tide |
| button, second line | Dana Whitfield · Boston office | All, firm:tide |
| button | Tern Logistics | All, firm:tide |
| button, second line | Yours | All, firm:tide |
| heading | Colleagues who know them | All, firm:tide |
| button | Dana Whitfield | All, firm:tide |
| button, second line | Boston office | All, firm:tide |
| heading | Recent deals | All, firm:tide |
| button | Harbor Robotics | All, firm:tide |
| button, second line | $18M Series A | All, firm:tide |
| title | Longshore Capital | All, firm:long |
| text | Seed and Series A, industrial technology. | All, firm:long |
| dim helper line | In both of today’s local rounds. | All, firm:long |
| button | Maya Ortiz | All, firm:long |
| button, second line | Last contact Jun 3 | All, firm:long |
| button | Kestrel Optics | All, firm:long |
| button | Lattice Forge | All, firm:long |
| button, second line | $6M seed | All, firm:long |
| title | Keel Seed Fund | All, firm:keel |
| text | First checks into manufacturing. | All, firm:keel |
| dim helper line | New to your records. | All, firm:keel |
| dim helper line | No one yet. | All, firm:keel |
| button | Ask Punch for a way in | All, firm:keel |
| button | Nimbus Farms | All, firm:keel |
| button | Cascade Aerospace | All, firm:keel |
| button, second line | Raj Mehta · Seattle office | All, firm:keel |

### Intelligence page: Venture

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, venture |
| label | Venture · Today | All, venture |
| title | Seed rounds in robotics are getting larger | All, venture |
| warning line | Not fully checked. Unconfirmed claims are left out. | All, venture |
| text | Three of this week’s five local seed rounds were above $5M. | All, venture |
| text | Two funds led more than one round. | All, venture |
| button | Ask Punch about this | All, venture |

### Intelligence page: Deep Tech Radar

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, deep |
| label | Deep Tech Radar · Monday | All, deep |
| title | Four new companies worth a look | All, deep |
| text | Harbor Robotics: new Series A and a Navy opening that fits. | All, deep |
| text | Lattice Forge: seed round, warm path through an investor. | All, deep |
| button | Ask Punch about this | All, deep |

### Intelligence page: Investors

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, investor |
| label | Investors · Today | All, investor |
| title | Tidewater Ventures is doing more hardware | All, investor |
| text | Three hardware deals since October, up from one in the prior quarter. | All, investor |
| button | Ask Punch about this | All, investor |

### Prospects

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, pros |
| label | Prospects · Today | All, pros |
| title | Prospects | All, pros |
| button | Prospects | All, pros |
| button | All fundings | All, pros |
| button | Harbor Robotics | All, pros |
| button, second line | Added by Punch today · $18M Series A | All, pros |
| button | Lattice Forge | All, pros |
| button, second line | Added by Punch today · $6M seed | All, pros |
| dim helper line | Punch adds West Coast companies from pre-seed to Series D by himself. You can remove any of them. | All, pros |
| button, second line | $18M Series A · Led by Tidewater Ventures | All, pros |
| tag | In Prospects | All, pros |
| button, second line | $6M seed · Led by Keel Seed Fund | All, pros |
| text | Cobalt Grid | All, pros |
| dim helper line | $25M Series B · Boston · Energy | All, pros |
| button | Add | All, pros |
| text | Northline Fund II | All, pros |
| dim helper line | $120M new fund · New York · Investor | All, pros |
| text | Paperplane AI | All, pros |
| dim helper line | $210M Series E · San Francisco · Software | All, pros |
| dim helper line | Every round and new fund is recorded here, even outside your area. Only good fits become Prospects. | All, pros |
| dim helper line | Added by you · $25M Series B · Boston · Energy | All, pros |

### Records check

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, vault |
| label | Records check · This week | All, vault |
| title | Records check | All, vault |
| heading | How complete your records are | All, vault |
| text | Companies | All, vault |
| text | 78% | All, vault |
| text | Investors | All, vault |
| text | People | All, vault |
| dim helper line | Complete means it has a location, a stage or role, and a source. | All, vault |
| heading | Punch suggests filling these | All, vault |
| button | Defense investors | All, vault |
| button, second line | 14 firms have no partner listed. | All, vault |
| button | Older funding rounds | All, vault |
| button, second line | Past Briefings hold rounds that never reached your records. | All, vault |
| button | Contacts without a firm | All, vault |
| button, second line | 23 people aren’t linked to where they work. | All, vault |

### Intelligence page: Events and networking

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, events |
| label | Events and networking · Thu, Jan 7, 6:00 PM | All, events |
| title | Hardware founders dinner | All, events |
| text | Santa Monica. You are going. | All, events |
| text | Going 1 | All, events |
| dim helper line | Invited and Hosting aren’t connected yet, so an event could be missing. Last checked today, 7:20 AM. | All, events |
| button | Ask Punch about this | All, events |

### Intelligence page: World

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, world |
| label | World · Today | All, world |
| title | Talks lower the risk of a tariff jump this winter | All, world |
| text | What changed: both sides agreed on an agenda. | All, world |
| text | What to watch: the first draft text next month. | All, world |
| button | Ask Caesar about this | All, world |

### Intelligence page: Investment

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, invest |
| label | Investment · Today | All, invest |
| title | Broader market strength supports the current plan | All, invest |
| heading | Caesar’s take | All, invest |
| text | What changed: small caps outperformed for a third day. | All, invest |
| text | Paper portfolio only. Fundstrat’s targets sit here, each with its date. | All, invest |
| heading | What it’s based on | All, invest |
| button | Small caps lead as rate worries ease | All, invest |
| button, second line | Fundstrat, morning note | All, invest |
| button | Trade talks resume after a two-month pause | All, invest |
| button, second line | The World in Brief | All, invest |
| heading | Ideas to review | All, invest |
| button, second line | Trade idea | All, invest |
| button | Small-cap fund: consider adding | All, invest |
| button, second line | Fundstrat’s December list favors small caps. You hold very little. | All, invest |
| dim helper line | You place any trade yourself, in your brokerage. | All, invest |
| button | Investment check | All, invest |
| button, second line | Small companies are below your plan | All, invest |
| button | Whole portfolio | All, invest |
| button, second line | All accounts in one view, later | All, invest |
| button | Ask Caesar about this | All, invest |

### Family and friends

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, family |
| label | Family and friends · 2 gift ideas | All, family |
| title | Family and friends | All, family |
| heading | Coming up | All, family |
| button | Theo | All, family |
| button, second line | Turns 8 on Sat, Jan 16 | All, family |
| button, second line | 2 gift ideas saved | All, family |
| button | Wisconsin, family | All, family |
| button, second line | Fri, Jul 2 to Tue, Jul 6 | All, family |
| button, second line | No flight yet | All, family |
| heading | Keep in touch | All, family |
| button | Grandma Ruth | All, family |
| button, second line | Last called Dec 6 | All, family |
| dim helper line | Only Caesar sees this. Add notes whenever something comes up, and he brings them back at the right time. | All, family |

### Investment check

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, mix |
| label | Investment check · Later idea | All, mix |
| title | Investment check | All, mix |
| warning line | Made-up holdings. The real version waits for read-only account access. | All, mix |
| heading | You don’t have a plan yet | All, mix |
| dim helper line | Caesar has six questions about what you want. Speak or type your answers. | All, mix |
| button | Answer Caesar’s questions | All, mix |
| dim helper line | No comparison is shown until you have your own plan. | All, mix |
| heading | New on Fundstrat’s list this month | All, mix |
| dim helper line | You own none of these five. | All, mix |
| button | Alder Rail | All, mix |
| button, second line | Not in any account | All, mix |
| button | Bright Harbor Bank | All, mix |
| button | Cinder Power | All, mix |
| button | Delta Forge Tools | All, mix |
| button | Evergreen Freight | All, mix |
| heading | You own these, no longer on the list | All, mix |
| dim helper line | Leaving a list isn’t a reason to sell by itself. | All, mix |
| button | Fennel Foods | All, mix |
| button, second line | Brokerage | All, mix |
| button | Granite Cloud | All, mix |
| button | Hollis Health | All, mix |
| button, second line | Roth IRA | All, mix |
| button | Ivy Circuits | All, mix |
| heading | Your goals are saved | All, mix |
| text | What is this money for, first? Retirement | All, mix |
| text | When might you need a good part of it? Within 3 years | All, mix |
| text | If it fell 25% in a year, what would you do? Sell some | All, mix |
| text | How many months of cash do you want set aside? 3 | All, mix |
| text | What do you never want to own, or never sell? Nothing comes to mind | All, mix |
| text | How often do you want ideas? Weekly | All, mix |
| dim helper line | Next, once accounts are connected, Caesar shows two or three mixes and what each gives up. You choose. | All, mix |
| button | Change my answers | All, mix |
| heading | Everything you own, against a sample plan | All, mix |
| dim helper line | The white line is a made-up target. | All, mix |
| text | Large US companies | All, mix |
| warning line | 62%, plan 50% | All, mix |
| text | Small US companies | All, mix |
| text | International | All, mix |
| text | Bonds | All, mix |
| dim helper line | 14%, plan 15% | All, mix |
| text | Cash | All, mix |
| dim helper line | Your company stock is left out. | All, mix |
| heading | What stands out | All, mix |
| text | Fundstrat favors small US companies right now. You have 4% against a sample target of 12%, and your 401(k) has none. | All, mix |
| button | Review later | All, mix |
| button | Ask Caesar | All, mix |
| text | How often do you want ideas? Monthly | All, mix |
| text | How often do you want ideas? Only big changes | All, mix |
| button | In Act | All, mix |

### Money

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, money |
| label | Money · Later idea | All, money |
| title | Money | All, money |
| warning line | A later idea. Every connection would be read-only and need your OK. | All, money |
| heading | Points and perks | All, money |
| warning line | 2 end soon | All, money |
| label | Use before they’re gone | All, money |
| text | $150 event ticket credit | All, money |
| dim helper line | Travel card · Jul to Dec | All, money |
| warning line | Unused · ends Dec 31 | All, money |
| button | I used it | All, money |
| text | $300 travel credit | All, money |
| dim helper line | Travel card · this year | All, money |
| warning line | $180 used · $120 left · ends Dec 31 | All, money |
| text | $10 monthly ride credit | All, money |
| dim helper line | Travel card · December | All, money |
| dim helper line | Unused · ends Dec 31 | All, money |
| text | Free hotel night | All, money |
| dim helper line | Hotel card · yearly | All, money |
| dim helper line | Ends Mar 14 | All, money |
| label | Balances | All, money |
| text | Card points | All, money |
| dim helper line | Travel card · About $1,260 toward travel | All, money |
| text | 84,200 | All, money |
| text | Hotel points | All, money |
| dim helper line | Hotel program · About 5 free nights | All, money |
| text | Airline miles | All, money |
| dim helper line | Airline program · About one round trip in the US | All, money |
| dim helper line | Made-up numbers. From what you tell Caesar or a screenshot, with the date. Card benefits are checked on the card’s own site. | All, money |
| button | See how Caesar would use these on a trip | All, money |
| dim helper line | Everything together | All, money |
| text | $146,900 | All, money |
| text | Checking | All, money |
| text | Brokerage | All, money |
| text | 401(k) | All, money |
| text | Roth IRA | All, money |
| text | Employee stock | All, money |
| text | Credit cards | All, money |
| text | −$2,300 | All, money |
| heading | Investments, $141,000 | All, money |
| text | 29% | All, money |
| heading | How this would stay private | All, money |
| text | Each account sits in its own locked space on your Mac. A program there adds things up. | All, money |
| dim helper line | Caesar’s AI model gets only a short summary, such as “dining is up this month”, never account numbers or transactions. Company stock is shown but never gets a trade idea. | All, money |
| heading | Spending this month | All, money |
| text | Travel | All, money |
| text | $900 | All, money |
| text | Dining | All, money |
| text | Groceries | All, money |
| text | Subscriptions | All, money |
| text | Caesar: for the February trip, set aside $150 a week. | All, money |
| heading | Subscriptions | All, money |
| button, second line | Subscription | All, money |
| button | Streaming bundle, $24 a month | All, money |
| button, second line | Not used in 60 days. | All, money |
| dim helper line | Marked as used | All, money |

### Portfolio company page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, port:kestrel |
| label | Client since 2025 | All, port:kestrel |
| title | Kestrel Optics | All, port:kestrel |
| warning line | Your move | All, port:kestrel |
| heading | Letter of credit: collect their signed form | All, port:kestrel |
| dim helper line | Started last week | All, port:kestrel |
| button | Tell Punch what happened | All, port:kestrel |
| button | Record a call | All, port:kestrel |
| heading | Also open with this client | All, port:kestrel |
| button | Growth loan | All, port:kestrel |
| button, second line | Intro call · Hold the intro call on the new loan | All, port:kestrel |
| heading | Keeping in touch | All, port:kestrel |
| text | Nina Cole, CFO: Last call Nov 18. Next quarterly call by Feb 18. | All, port:kestrel |
| text | Investor: You spoke to Maya there on Jun 3. Due now. | All, port:kestrel |
| button | Longshore Capital | All, port:kestrel |
| button, second line | See who you know there | All, port:kestrel |
| heading | In the news | All, port:kestrel |
| button | Kestrel Optics wins a $12M Air Force contract | All, port:kestrel |
| button, second line | Google News alert | All, port:kestrel |
| heading | What you’ve touched on | All, port:kestrel |
| text | New supplier needs the letter of credit before shipping. | All, port:kestrel |
| text | Ask how the second product launch went. | All, port:kestrel |
| title | Nimbus Farms | All, port:nimbus |
| heading | Quarterly call is 3 weeks late | All, port:nimbus |
| dim helper line | Last call Sep 2 | All, port:nimbus |
| text | Omar Diaz, CEO: Last call Sep 2. Was due by Dec 2. | All, port:nimbus |
| text | Investor: No investor contact on record. | All, port:nimbus |
| button | Keel Seed Fund | All, port:nimbus |
| button | Nimbus Farms’ finance chief is leaving | All, port:nimbus |
| text | Planned to raise in the first quarter. Ask where that stands. | All, port:nimbus |
| title | Tern Logistics | All, port:tern |
| dim helper line | Nothing due | All, port:tern |
| heading | All caught up | All, port:tern |
| dim helper line | Last call Dec 10 | All, port:tern |
| text | Eve Lund, CFO: Last call Dec 10. Next quarterly call by Mar 10. | All, port:tern |
| text | Investor: You emailed Devon there on Sep 12. | All, port:tern |
| button | Tidewater Ventures | All, port:tern |
| text | Hired a new head of operations. | All, port:tern |
| label | Client since 2024 · Boston | All, port:marlow |
| title | Marlow Systems | All, port:marlow |
| dim helper line | Not your client | All, port:marlow |
| heading | Managed by Dana Whitfield | All, port:marlow |
| button | Dana Whitfield | All, port:marlow |
| button, second line | Boston office · what Dana covers | All, port:marlow |
| button | Marlow Systems cuts a fifth of its staff | All, port:marlow |
| heading | Investor | All, port:marlow |
| dim helper line | From the firm’s portfolio list. | All, port:marlow |
| label | Client since 2025 · Seattle | All, port:cinder |
| title | Cascade Aerospace | All, port:cinder |
| heading | Managed by Raj Mehta | All, port:cinder |
| button | Raj Mehta | All, port:cinder |
| button, second line | Seattle office · what Raj covers | All, port:cinder |
| button | Cascade Aerospace opens a second plant | All, port:cinder |
| button, second line | Diligence list sent · Waiting for the data room | All, port:kestrel |

### Trip page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, trip:sf |
| label | Tue, Jan 12 to Thu, Jan 14 | All, trip:sf |
| title | San Francisco | All, trip:sf |
| dim helper line | From your weekly work copy. Punch is helping with this one. | All, trip:sf |
| heading | Flight | All, trip:sf |
| warning line | Not booked | All, trip:sf |
| text | Delta, 8:05 AM to 9:30 AM | All, trip:sf |
| text | $148 | All, trip:sf |
| text | Delta, 11:40 AM to 1:05 PM | All, trip:sf |
| dim helper line | Made-up prices. Real ones would show when they were checked. | All, trip:sf |
| link out | Open Delta | All, trip:sf |
| button | I booked it | All, trip:sf |
| heading | Hotel | All, trip:sf |
| text | Marriott near Union Square | All, trip:sf |
| text | $239 a night | All, trip:sf |
| text | Marriott by the convention center | All, trip:sf |
| link out | Open Marriott | All, trip:sf |
| heading | People to see | All, trip:sf |
| dim helper line | Open times: Tue 3:00 PM, Wed 11:30 AM, Thu 9:00 AM. Check work, since this copy may be missing invites. | All, trip:sf |
| button | Priya Shah | All, trip:sf |
| button, second line | Hasn’t replied to you | All, trip:sf |
| button | Draft | All, trip:sf |
| button | Jonah Kim | All, trip:sf |
| button, second line | Last contact Oct 2 | All, trip:sf |
| button | Ana Reyes | All, trip:sf |
| button, second line | Never contacted | All, trip:sf |
| heading | After the trip | All, trip:sf |
| dim helper line | On your last day, Punch asks what worked and what to change. Your answers shape the next trip plan. | All, trip:sf |
| button | Preview the trip debrief | All, trip:sf |
| label | Fri, Jul 2 to Tue, Jul 6 | All, trip:wi |
| title | Wisconsin, family | All, trip:wi |
| dim helper line | From your personal calendar. Caesar is helping with this one. | All, trip:wi |
| text | Delta, one stop | All, trip:wi |
| text | Delta, nonstop | All, trip:wi |
| heading | Staying with family | All, trip:wi |
| dim helper line | No hotel needed. | All, trip:wi |
| heading | While you’re there | All, trip:wi |
| button | Theo | All, trip:wi |
| button, second line | Turns 8 on Sat, Jan 16 | All, trip:wi |
| button, second line | 2 gift ideas saved | All, trip:wi |
| dim helper line | On your last day, Caesar asks what worked and what to change. Your answers shape the next trip plan. | All, trip:wi |
| tag | Booked | All, trip:sf |
| button, second line | You wrote 3 days ago | All, trip:sf |
| button, second line | You wrote today | All, trip:sf |
| label | Idea: week of Feb 8, dates not set | All, trip:sea |
| title | Seattle | All, trip:sea |
| dim helper line | From your reminder today. Punch is helping with this one. | All, trip:sea |
| label | Punch started a plan | All, trip:sea |
| heading | Here’s what I’d line up | All, trip:sea |
| text | Held the week on your calendar as tentative | All, trip:sea |
| text | Found flight and hotel options, below | All, trip:sea |
| text | Found 2 people worth seeing: a prospect, and an investor you haven’t seen since March | All, trip:sea |
| text | Raj Mehta is in the Seattle office. Let him know you’re coming? | All, trip:sea |
| text | You usually book a dinner the first night. Want a reminder? | All, trip:sea |
| button | Set the dates | All, trip:sea |
| button | Drop this trip | All, trip:sea |
| dim helper line | Nothing is booked or sent. Each step waits for you. | All, trip:sea |
| text | Delta, 12:30 PM to 3:20 PM | All, trip:sea |
| text | Marriott on the waterfront | All, trip:sea |
| text | Marriott near South Lake Union | All, trip:sea |
| dim helper line | Open times: not known until dates are set. Check work, since this copy may be missing invites. | All, trip:sea |
| button | Tess Nakamura | All, trip:sea |
| button | Lena Brooks | All, trip:sea |
| button, second line | Last contact Mar 9 | All, trip:sea |
| text | Hotel was too far from meetings. | All, trip:sf |
| text | Too many meetings in one day. | All, trip:sf |
| text | Should have reached out earlier. | All, trip:sf |
| text | Hotel was too far from meetings. Too many meetings in one day. | All, trip:sf |
| text | Hotel was too far from meetings. Should have reached out earlier. | All, trip:sf |
| text | Too many meetings in one day. Hotel was too far from meetings. | All, trip:sf |
| text | Too many meetings in one day. Should have reached out earlier. | All, trip:sf |
| text | Should have reached out earlier. Hotel was too far from meetings. | All, trip:sf |
| text | Should have reached out earlier. Too many meetings in one day. | All, trip:sf |
| text | Hotel was too far from meetings. Too many meetings in one day. Should have reached out earlier. | All, trip:sf |
| text | Hotel was too far from meetings. Should have reached out earlier. Too many meetings in one day. | All, trip:sf |
| text | Too many meetings in one day. Hotel was too far from meetings. Should have reached out earlier. | All, trip:sf |
| text | Too many meetings in one day. Should have reached out earlier. Hotel was too far from meetings. | All, trip:sf |
| text | Should have reached out earlier. Hotel was too far from meetings. Too many meetings in one day. | All, trip:sf |
| text | Should have reached out earlier. Too many meetings in one day. Hotel was too far from meetings. | All, trip:sf |

### Colleague page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, mate:dana |
| label | Colleague · Boston office | All, mate:dana |
| title | Dana Whitfield | All, mate:dana |
| button | Draft a note | All, mate:dana |
| button | Tell Punch something | All, mate:dana |
| heading | Dana’s companies | All, mate:dana |
| button | Marlow Systems | All, mate:dana |
| button, second line | In the news: cut a fifth of its staff | All, mate:dana |
| heading | Investors Dana knows | All, mate:dana |
| button | Tidewater Ventures | All, mate:dana |
| button, second line | Early-stage hardware and robotics. | All, mate:dana |
| dim helper line | Add more by telling Punch, such as “Dana knows the partners at Longshore.” | All, mate:dana |
| heading | Your notes | All, mate:dana |
| text | Told you in October that she knows the Tidewater partners well. | All, mate:dana |
| label | Colleague · Seattle office | All, mate:raj |
| title | Raj Mehta | All, mate:raj |
| heading | Raj’s companies | All, mate:raj |
| button | Cascade Aerospace | All, mate:raj |
| button, second line | Nothing big this week | All, mate:raj |
| heading | Investors Raj knows | All, mate:raj |
| dim helper line | None noted yet. | All, mate:raj |
| dim helper line | Add more by telling Punch, such as “Raj knows the partners at Longshore.” | All, mate:raj |
| text | No notes yet. | All, mate:raj |

### Family or friend page

| Kind | Words | First seen with |
|---|---|---|
| button | ‹ Back | All, kin:theo |
| label | Your nephew | All, kin:theo |
| title | Theo | All, kin:theo |
| text | Turns 8 on Sat, Jan 16 | All, kin:theo |
| button | Add a note | All, kin:theo |
| heading | Gift ideas from Caesar | All, kin:theo |
| text | Model rocket kit | All, kin:theo |
| dim helper line | About $35 | All, kin:theo |
| button | Pick | All, kin:theo |
| text | Marble run | All, kin:theo |
| heading | What you’ve noted | All, kin:theo |
| text | Loves space and anything with wheels. | All, kin:theo |
| text | Already has the big train set. | All, kin:theo |
| heading | Given before | All, kin:theo |
| text | Last birthday: building bricks | All, kin:theo |
| text | Christmas: dinosaur book | All, kin:theo |
| label | Family | All, kin:ruth |
| title | Grandma Ruth | All, kin:ruth |
| text | Last called Dec 6 | All, kin:ruth |
| text | Prefers calls on Sunday afternoons. | All, kin:ruth |

### Sheet: Add

| Kind | Words | First seen with |
|---|---|---|
| heading | Add | All, morning |
| label | Either one. Treehouse picks, you can switch. | All, morning |
| button | Remind me | All, morning |
| button, second line | Comes back when you choose | All, morning |
| button | Task | All, morning |
| button, second line | Something you need to do | All, morning |
| button | Note about someone | All, morning |
| button, second line | What you learned, or a gift idea | All, morning |
| button | Ask or tell | All, morning |
| button, second line | Anything else | All, morning |
| label | Work, goes to Punch | All, morning |
| button | Post-meeting download | All, morning |
| button, second line | Talk it through, then check the recap | All, morning |
| button | Company or person | All, morning |
| button, second line | Punch looks them up | All, morning |
| label | Personal, goes to Caesar | All, morning |
| button | Meal | All, morning |
| button, second line | Photo, repeat or type | All, morning |
| button | Workout | All, morning |
| button, second line | Counts toward this week | All, morning |
| button | Close | All, morning |
| label | Goes to Punch | Work, morning |
| label | Goes to Caesar | Personal, caesar |

### Sheet: Add a company or person

| Kind | Words | First seen with |
|---|---|---|
| heading | Add a company or person | All, morning |
| dim helper line | Punch looks them up and shows you before saving. | All, morning |
| spoken label | Name | All, morning |
| placeholder | Name | All, morning |
| spoken label | Speak | All, morning |
| button | Look up | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |

### Sheet: Add to chat

| Kind | Words | First seen with |
|---|---|---|
| heading | Add to chat | All, punch |
| dim helper line | Is this work or personal? It only goes to that agent. | All, punch |
| button | Work, to Punch | All, punch |
| button | Personal, to Caesar | All, punch |
| button | Close | All, punch |
| dim helper line | Goes to Punch only. | All, punch |
| button | Photo or screenshot | All, punch |
| button, second line | From your camera or gallery | All, punch |
| button | File | All, punch |
| button, second line | A document, spreadsheet or PDF | All, punch |
| button | Call recording or meeting notes | All, punch |
| button, second line | Punch can turn it into a recap | All, punch |
| dim helper line | Goes to Caesar only. | All, punch |

### Sheet: Alder Rail

| Kind | Words | First seen with |
|---|---|---|
| label | New on the list | All, mix |
| heading | Alder Rail | All, mix |
| text | Fundstrat added it this month. You don’t own it in any account. | All, mix |
| dim helper line | It would add to large US companies, where you’re already above plan. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Bright Harbor Bank

| Kind | Words | First seen with |
|---|---|---|
| label | New on the list | All, mix |
| heading | Bright Harbor Bank | All, mix |
| text | Fundstrat added it this month. You don’t own it in any account. | All, mix |
| dim helper line | It would add to large US companies, where you’re already above plan. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Caesar will log this

| Kind | Words | First seen with |
|---|---|---|
| heading | Caesar will log this | All, kin:theo |
| dim helper line | Next step, if there is one | All, kin:theo |
| spoken label | Speak | All, kin:theo |
| button | Save | All, kin:theo |
| button | Close | All, kin:theo |
| dim helper line | Tap the microphone on your keyboard to speak. | All, kin:theo |

### Sheet: Canopy roadmap

| Kind | Words | First seen with |
|---|---|---|
| label | Project | All, morning |
| heading | Canopy roadmap | All, morning |
| text | Not started | All, morning |
| text | Next: update the roadmap after Treehouse is frozen. | All, morning |
| dim helper line | Mo · not started | All, morning |
| label | Chats in this project | All, morning |
| dim helper line | None yet. | All, morning |
| button | New chat in this project | All, morning |
| button | All projects | All, morning |
| button | Close | All, morning |
| button | New chat | All, punch |
| button, second line | Today | All, punch |

### Sheet: Cascade Aerospace opens a second plant

| Kind | Words | First seen with |
|---|---|---|
| label | Google News alert · Today | All, port:cinder |
| heading | Cascade Aerospace opens a second plant | All, port:cinder |
| text | The new site near Tacoma adds room for engine testing. | All, port:cinder |
| dim helper line | Why it matters: Not yours. Raj Mehta manages it. Routine news. | All, port:cinder |
| button | Cascade Aerospace | All, port:cinder |
| button, second line | Managed by Raj Mehta | All, port:cinder |
| button | Give Raj a heads-up | All, port:cinder |
| button | Save | All, port:cinder |
| button | Ask about this | All, port:cinder |
| button | Close | All, port:cinder |

### Sheet: Check the recap

| Kind | Words | First seen with |
|---|---|---|
| heading | Check the recap | All, meet:m1 |
| dim helper line | Vela Thermal check-in | All, meet:m1 |
| text | Good first conversation. They’re hiring and want banking options before March. | All, meet:m1 |
| heading | Follow-ups | All, meet:m1 |
| text | Send a short intro to our team | All, meet:m1 |
| text | Check in after New Year | All, meet:m1 |
| button | Save follow-ups to tasks | All, meet:m1 |
| dim helper line | Punch would also suggest updates to your records, for you to approve. | All, meet:m1 |
| button | Close | All, meet:m1 |
| dim helper line | Kestrel Optics, letter of credit | All, meet:m2 |
| dim helper line | Vela Thermal | All, port:kestrel |
| dim helper line | Kestrel Optics | All, port:kestrel |
| dim helper line | Priya Shah | All, port:kestrel |
| dim helper line | Someone else | All, port:kestrel |

### Sheet: Cinder Power

| Kind | Words | First seen with |
|---|---|---|
| label | New on the list | All, mix |
| heading | Cinder Power | All, mix |
| text | Fundstrat added it this month. You don’t own it in any account. | All, mix |
| dim helper line | It would add to large US companies, where you’re already above plan. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Connections

| Kind | Words | First seen with |
|---|---|---|
| heading | Connections | All, morning |
| text | Newsletters | All, morning |
| dim helper line | Working, 8:10 AM today | All, morning |
| text | Personal calendar | All, morning |
| text | LinkedIn | All, morning |
| warning line | Signed out. Last worked Nov 13 | All, morning |
| button | Reconnect | All, morning |
| text | Work calendar | All, morning |
| dim helper line | Weekly copy. Last one Friday | All, morning |
| text | Whoop | All, morning |
| dim helper line | File you download. Last one Dec 24 | All, morning |
| text | F45 | All, morning |
| dim helper line | Not set up yet | All, morning |
| text | Bank and brokerage | All, morning |
| dim helper line | Later, read-only | All, morning |
| dim helper line | Sample statuses. | All, morning |
| button | Close | All, morning |
| dim helper line | Working, just now | All, morning |

### Sheet: Contacts without a firm

| Kind | Words | First seen with |
|---|---|---|
| heading | Contacts without a firm | All, vault |
| text | 23 people aren’t linked to where they work. | All, vault |
| dim helper line | You’d confirm any match that isn’t certain. | All, vault |
| button | Use public sources | All, vault |
| button | Import a list | All, vault |
| button | Not now | All, vault |
| dim helper line | Import only lists you’re allowed to use here. | All, vault |
| button | Close | All, vault |

### Sheet: Defense investors

| Kind | Words | First seen with |
|---|---|---|
| heading | Defense investors | All, vault |
| text | 14 firms have no partner listed. | All, vault |
| dim helper line | Punch can look for public names first. | All, vault |
| button | Use public sources | All, vault |
| button | Import a list | All, vault |
| button | Not now | All, vault |
| dim helper line | Import only lists you’re allowed to use here. | All, vault |
| button | Close | All, vault |

### Sheet: Delta Forge Tools

| Kind | Words | First seen with |
|---|---|---|
| label | New on the list | All, mix |
| heading | Delta Forge Tools | All, mix |
| text | Fundstrat added it this month. You don’t own it in any account. | All, mix |
| dim helper line | It would add to large US companies, where you’re already above plan. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Devon Clarke

| Kind | Words | First seen with |
|---|---|---|
| heading | Devon Clarke | All, sug |
| dim helper line | Last contact Sep 12 · Due to reconnect | All, sug |
| label | Status | All, sug |
| button | New | All, sug |
| button | Intro requested | All, sug |
| button | Reached out | All, sug |
| button | In contact | All, sug |
| button | Passed | All, sug |
| button | Draft outreach | All, sug |
| button | Open page | All, sug |
| button | Add to tasks | All, sug |
| button | Snooze a week | All, sug |
| dim helper line | Contact details as of Dec 16. | All, sug |
| button | Close | All, sug |

### Sheet: Does this look right?

| Kind | Words | First seen with |
|---|---|---|
| heading | Does this look right? | All, morning |
| spoken label | Drawing of a plate with salmon, rice and greens | All, morning |
| warning line | Caesar’s estimate. Change anything that’s off. | All, morning |
| text | Salmon | All, morning |
| dim helper line | About 280 cal | All, morning |
| spoken label | Less Salmon | All, morning |
| button | − | All, morning |
| text | 1× | All, morning |
| spoken label | More Salmon | All, morning |
| button | + | All, morning |
| text | White rice | All, morning |
| spoken label | Less White rice | All, morning |
| spoken label | More White rice | All, morning |
| text | Greens | All, morning |
| spoken label | Less Greens | All, morning |
| spoken label | More Greens | All, morning |
| button | Save, about 540 cal | All, morning |
| dim helper line | The photo is deleted within an hour of saving. | All, morning |
| button | Close | All, morning |
| text | 0.5× | All, morning |

### Sheet: Edit meal

| Kind | Words | First seen with |
|---|---|---|
| heading | Edit meal | All, daily |
| dim helper line | What you ate | All, daily |
| filled in already | Eggs and toast | All, daily |
| spoken label | Speak | All, daily |
| dim helper line | Calories, estimated | All, daily |
| button | Save | All, daily |
| button | Delete | All, daily |
| button | Close | All, daily |
| filled in already | Chicken rice bowl | All, daily |
| dim helper line | Tap the microphone on your keyboard to speak. | All, daily |
| filled in already | Greek yogurt and berries | All, daily |
| filled in already | Salmon, rice and greens | All, daily |

### Sheet: Evergreen Freight

| Kind | Words | First seen with |
|---|---|---|
| label | New on the list | All, mix |
| heading | Evergreen Freight | All, mix |
| text | Fundstrat added it this month. You don’t own it in any account. | All, mix |
| dim helper line | It would add to large US companies, where you’re already above plan. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: F45 upper body, 5:30 PM

| Kind | Words | First seen with |
|---|---|---|
| heading | F45 upper body, 5:30 PM | All, health |
| text | 45 minutes, near home. | All, health |
| dim helper line | Clear on your personal calendar. Work isn’t connected, so check that yourself. Free to cancel until 3:30 PM. | All, health |
| button | Confirm this class | All, health |
| button | Close | All, health |

### Sheet: Fed holds rates steady and signals one cut next year

| Kind | Words | First seen with |
|---|---|---|
| label | Wall Street Journal · Today | All, evening |
| heading | Fed holds rates steady and signals one cut next year | All, evening |
| text | The vote was unanimous. Officials pointed to slower hiring and steady prices. | All, evening |
| dim helper line | Why it matters: A confirmed decision, not a forecast. Reported 11:02 AM and picked up at the 1 PM check. Headlines are checked twice a day. | All, evening |
| button | Save | All, evening |
| button | Ask about this | All, evening |
| button | Close | All, evening |

### Sheet: Fennel Foods

| Kind | Words | First seen with |
|---|---|---|
| label | No longer on the list | All, mix |
| heading | Fennel Foods | All, mix |
| text | You own it in your Brokerage. Caesar would show why it left and how it fits your plan. | All, mix |
| dim helper line | Selling in a brokerage account can mean taxes. Check before you act. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Gentle yoga, 6:00 PM

| Kind | Words | First seen with |
|---|---|---|
| heading | Gentle yoga, 6:00 PM | All, health |
| text | 45 minutes, near home. | All, health |
| dim helper line | Clear on your personal calendar. Work isn’t connected, so check that yourself. Free to cancel until 3:30 PM. | All, health |
| button | Confirm this class | All, health |
| button | Close | All, health |

### Sheet: Granite Cloud

| Kind | Words | First seen with |
|---|---|---|
| label | No longer on the list | All, mix |
| heading | Granite Cloud | All, mix |
| text | You own it in your Brokerage. Caesar would show why it left and how it fits your plan. | All, mix |
| dim helper line | Selling in a brokerage account can mean taxes. Check before you act. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Grocery list

| Kind | Words | First seen with |
|---|---|---|
| heading | Grocery list | All, commit |
| dim helper line | Drafted by Caesar from your recent meals. Prices are estimates. | All, commit |
| text | Eggs, dozen | All, commit |
| dim helper line | $5 each | All, commit |
| spoken label | Fewer Eggs, dozen | All, commit |
| button | − | All, commit |
| text | 1 | All, commit |
| spoken label | More Eggs, dozen | All, commit |
| button | + | All, commit |
| text | Chicken thighs, 2 lb | All, commit |
| spoken label | Fewer Chicken thighs, 2 lb | All, commit |
| spoken label | More Chicken thighs, 2 lb | All, commit |
| text | Greek yogurt, large | All, commit |
| spoken label | Fewer Greek yogurt, large | All, commit |
| spoken label | More Greek yogurt, large | All, commit |
| text | Spinach | All, commit |
| spoken label | Fewer Spinach | All, commit |
| spoken label | More Spinach | All, commit |
| text | Rice, 2 lb | All, commit |
| spoken label | Fewer Rice, 2 lb | All, commit |
| spoken label | More Rice, 2 lb | All, commit |
| heading | Total | All, commit |
| text | $39 | All, commit |
| button | Approve these items at $39 | All, commit |
| dim helper line | If an item or the total changes, you’d be asked again. | All, commit |
| button | Close | All, commit |

### Sheet: Habits

| Kind | Words | First seen with |
|---|---|---|
| heading | Habits | All, morning |
| button | Meditate | All, morning |
| button, second line | Done | All, morning |
| button | Voice journal | All, morning |
| button, second line | Today | All, morning |
| button | Spanish | All, morning |
| button | Read 20 min | All, morning |
| button | Morning walk in sunlight | All, morning |
| text | Workouts | All, morning |
| dim helper line | 1 of 3 this week | All, morning |
| button | Log | All, morning |
| button | Close | All, morning |

### Sheet: Harbor Robotics

| Kind | Words | First seen with |
|---|---|---|
| heading | Harbor Robotics | All, morning |
| dim helper line | New Series A · No contact yet | All, morning |
| text | Fits your area, stage and region. | All, morning |
| label | Status | All, morning |
| button | New | All, morning |
| button | Intro requested | All, morning |
| button | Reached out | All, morning |
| button | In contact | All, morning |
| button | Passed | All, morning |
| button | Draft outreach | All, morning |
| button | Open page | All, morning |
| button | Add to tasks | All, morning |
| button | Snooze a week | All, morning |
| dim helper line | Contact details as of Dec 16. | All, morning |
| button | Close | All, morning |

### Sheet: Harbor Robotics raises $18M Series A for port inspection

| Kind | Words | First seen with |
|---|---|---|
| label | Term sheet newsletter · Today | All, co:harbor |
| heading | Harbor Robotics raises $18M Series A for port inspection | All, co:harbor |
| text | The El Segundo company sells robots that check cranes and hulls. The round will double its field team. | All, co:harbor |
| dim helper line | Why it matters: Southern California, deep tech, Series A: all three match what you look for. | All, co:harbor |
| button | Harbor Robotics | All, co:harbor |
| button, second line | $18M Series A · Led by Tidewater Ventures | All, co:harbor |
| tag | In Prospects | All, co:harbor |
| button | Save | All, co:harbor |
| button | Ask about this | All, co:harbor |
| button | Close | All, co:harbor |
| button | Add | All, co:harbor |

### Sheet: Hollis Health

| Kind | Words | First seen with |
|---|---|---|
| label | No longer on the list | All, mix |
| heading | Hollis Health | All, mix |
| text | You own it in your Roth IRA. Caesar would show why it left and how it fits your plan. | All, mix |
| dim helper line | Selling in a brokerage account can mean taxes. Check before you act. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: How many months of cash do you want set aside?

| Kind | Words | First seen with |
|---|---|---|
| label | Question 4 of 6 | All, mix |
| heading | How many months of cash do you want set aside? | All, mix |
| button | 3 | All, mix |
| spoken label | Your answer | All, mix |
| placeholder | Or say it your way | All, mix |
| spoken label | Speak | All, mix |
| button | Next | All, mix |
| dim helper line | Your answers go to Caesar only. | All, mix |
| button | Close | All, mix |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mix |

### Sheet: How often do you want ideas?

| Kind | Words | First seen with |
|---|---|---|
| label | Question 6 of 6 | All, mix |
| heading | How often do you want ideas? | All, mix |
| button | Weekly | All, mix |
| button | Monthly | All, mix |
| button | Only big changes | All, mix |
| spoken label | Your answer | All, mix |
| placeholder | Or say it your way | All, mix |
| spoken label | Speak | All, mix |
| button | Next | All, mix |
| dim helper line | Your answers go to Caesar only. | All, mix |
| button | Close | All, mix |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mix |

### Sheet: If it fell 25% in a year, what would you do?

| Kind | Words | First seen with |
|---|---|---|
| label | Question 3 of 6 | All, mix |
| heading | If it fell 25% in a year, what would you do? | All, mix |
| button | Sell some | All, mix |
| button | Do nothing | All, mix |
| button | Buy more | All, mix |
| spoken label | Your answer | All, mix |
| placeholder | Or say it your way | All, mix |
| spoken label | Speak | All, mix |
| button | Next | All, mix |
| dim helper line | Your answers go to Caesar only. | All, mix |
| button | Close | All, mix |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mix |

### Sheet: Ivy Circuits

| Kind | Words | First seen with |
|---|---|---|
| label | No longer on the list | All, mix |
| heading | Ivy Circuits | All, mix |
| text | You own it in your Brokerage. Caesar would show why it left and how it fits your plan. | All, mix |
| dim helper line | Selling in a brokerage account can mean taxes. Check before you act. | All, mix |
| button | Review later | All, mix |
| button | Discuss with Caesar | All, mix |
| dim helper line | Made-up company, not advice. | All, mix |
| button | Close | All, mix |

### Sheet: Kestrel Optics wins a $12M Air Force contract

| Kind | Words | First seen with |
|---|---|---|
| label | Google News alert · Today | All, Portfolio |
| heading | Kestrel Optics wins a $12M Air Force contract | All, Portfolio |
| text | The three-year award covers sensors for cargo aircraft. Deliveries start next summer. | All, Portfolio |
| dim helper line | Why it matters: Your client. You see them at 2:00 PM today. | All, Portfolio |
| button | Kestrel Optics | All, Portfolio |
| button, second line | Your client | All, Portfolio |
| button | Draft a note to Nina | All, Portfolio |
| button | Save | All, Portfolio |
| button | Ask about this | All, Portfolio |
| button | Close | All, Portfolio |
| button | Remove from saved | All, Portfolio |

### Sheet: Lattice Forge closes $6M seed for metal 3D printing

| Kind | Words | First seen with |
|---|---|---|
| label | Deep tech newsletter · Today | All, co:lattice |
| heading | Lattice Forge closes $6M seed for metal 3D printing | All, co:lattice |
| text | The Long Beach startup prints heat exchangers for aerospace suppliers. | All, co:lattice |
| dim helper line | Why it matters: You know one of its seed investors. | All, co:lattice |
| button | Lattice Forge | All, co:lattice |
| button, second line | $6M seed · Led by Keel Seed Fund | All, co:lattice |
| tag | In Prospects | All, co:lattice |
| button | Save | All, co:lattice |
| button | Ask about this | All, co:lattice |
| button | Close | All, co:lattice |

### Sheet: Log a meal

| Kind | Words | First seen with |
|---|---|---|
| heading | Log a meal | All, morning |
| button | Take photo | All, morning |
| button | Choose photo | All, morning |
| label | Repeat a recent meal | All, morning |
| button | Eggs and toast | All, morning |
| button, second line | About 380 cal | All, morning |
| button | Greek yogurt and berries | All, morning |
| button | Chicken rice bowl | All, morning |
| spoken label | Describe your meal | All, morning |
| placeholder | Or type what you ate | All, morning |
| spoken label | Speak | All, morning |
| button | Save | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |

### Sheet: Log a workout

| Kind | Words | First seen with |
|---|---|---|
| heading | Log a workout | All, daily |
| text | F45 | All, daily |
| text | Yoga | All, daily |
| text | Walk or bike | All, daily |
| text | Other | All, daily |
| spoken label | How it went | All, daily |
| placeholder | How did it go? Optional. | All, daily |
| spoken label | Speak | All, daily |
| button | Save | All, daily |
| button | Close | All, daily |
| dim helper line | Tap the microphone on your keyboard to speak. | All, daily |

### Sheet: Mac reliability

| Kind | Words | First seen with |
|---|---|---|
| label | Project | All, morning |
| heading | Mac reliability | All, morning |
| warning line | Waiting on you | All, morning |
| text | Next: someone logs in at home, or wait until Jan 6. | All, morning |
| dim helper line | Mo · updated yesterday | All, morning |
| label | Chats in this project | All, morning |
| button | Outage on Dec 23 | All, morning |
| button, second line | Yesterday | All, morning |
| button | New chat in this project | All, morning |
| label | Decisions so far | All, morning |
| text | Add a second way in before the next trip | All, morning |
| button | All projects | All, morning |
| button | Close | All, morning |
| button | New chat | All, punch |
| button, second line | Today | All, punch |

### Sheet: Marlow Systems cuts a fifth of its staff

| Kind | Words | First seen with |
|---|---|---|
| label | Google News alert · Today | All, Portfolio |
| heading | Marlow Systems cuts a fifth of its staff | All, Portfolio |
| text | The Boston company says it is narrowing to two product lines after a slow year. | All, Portfolio |
| dim helper line | Why it matters: Not yours. Dana Whitfield manages it and may not have seen this yet. | All, Portfolio |
| button | Marlow Systems | All, Portfolio |
| button, second line | Managed by Dana Whitfield | All, Portfolio |
| button | Give Dana a heads-up | All, Portfolio |
| button | Save | All, Portfolio |
| button | Ask about this | All, Portfolio |
| button | Close | All, Portfolio |

### Sheet: Maya Ortiz

| Kind | Words | First seen with |
|---|---|---|
| heading | Maya Ortiz | All, morning |
| dim helper line | Last contact Jun 3 · Due to reconnect | All, morning |
| text | Her fund just backed a robotics company you follow. | All, morning |
| label | Status | All, morning |
| button | New | All, morning |
| button | Intro requested | All, morning |
| button | Reached out | All, morning |
| button | In contact | All, morning |
| button | Passed | All, morning |
| button | Draft outreach | All, morning |
| button | Open page | All, morning |
| button | Add to tasks | All, morning |
| button | Snooze a week | All, morning |
| dim helper line | Contact details as of Dec 16. | All, morning |
| button | Close | All, morning |

### Sheet: Message Ana Reyes

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Ana Reyes | All, co:harbor |
| dim helper line | Founder, Harbor Robotics. No contact yet. Maya may know her. | All, co:harbor |
| button | Text | All, co:harbor |
| button | Email | All, co:harbor |
| button | LinkedIn | All, co:harbor |
| spoken label | Message | All, co:harbor |
| filled in already | Hi Ana, congrats on the $18M Series A! I work with hardware startups in Southern California and would like to connect. | All, co:harbor |
| spoken label | Speak | All, co:harbor |
| button | Copy | All, co:harbor |
| button | Send to my work email | All, co:harbor |
| button | Save for later | All, co:harbor |
| button | I sent it | All, co:harbor |
| dim helper line | Nothing goes to Ana from here. You send it yourself. | All, co:harbor |
| button | Close | All, co:harbor |
| filled in already | Hi Ana, I’ll be in San Francisco January 12 to 14. Are you free Tuesday at 3:00 or Wednesday at 11:30? | All, trip:sf |
| filled in already | Hi Ana, congrats on the $18M Series A! Would love to catch up in the new year. Coffee? | All, co:harbor |
| filled in already | Subject: Harbor Robotics Hi Ana, I saw the news. Congrats on the $18M Series A! I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, co:harbor |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:harbor |
| filled in already | Subject: In San Francisco January 12 to 14 Hi Ana, I’ll be in San Francisco January 12 to 14. Are you free Tuesday at 3:00 or Wednesday at 11:30? I’d enjoy catching up over coffee. Taylor | All, trip:sf |

### Sheet: Message Devon Clarke

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Devon Clarke | All, co:harbor |
| dim helper line | Principal, Tidewater Ventures. Met twice. You usually email. | All, co:harbor |
| button | Text | All, co:harbor |
| button | Email | All, co:harbor |
| button | LinkedIn | All, co:harbor |
| spoken label | Message | All, co:harbor |
| filled in already | Subject: Harbor Robotics Hi Devon, I saw Tidewater Ventures is in the Harbor Robotics round. Congrats! I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, co:harbor |
| spoken label | Speak | All, co:harbor |
| button | Copy | All, co:harbor |
| button | Send to my work email | All, co:harbor |
| button | Save for later | All, co:harbor |
| button | I sent it | All, co:harbor |
| dim helper line | Nothing goes to Devon from here. You send it yourself. | All, co:harbor |
| button | Close | All, co:harbor |
| filled in already | Hi Devon, saw Tidewater Ventures is in the Harbor Robotics round. Congrats! Would love to catch up in the new year. Coffee? | All, co:harbor |
| filled in already | Hi Devon, saw Tidewater Ventures is in the Harbor Robotics round. Congrats! I work with hardware startups in Southern California and would like to connect. | All, co:harbor |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:harbor |

### Sheet: Message Jonah Kim

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Jonah Kim | All, trip:sf |
| dim helper line | Partner, Fogline Capital, San Francisco. You met at a conference in the fall. | All, trip:sf |
| button | Text | All, trip:sf |
| button | Email | All, trip:sf |
| button | LinkedIn | All, trip:sf |
| spoken label | Message | All, trip:sf |
| filled in already | Subject: In San Francisco January 12 to 14 Hi Jonah, I’ll be in San Francisco January 12 to 14. Are you free Tuesday at 3:00 or Wednesday at 11:30? I’d enjoy catching up over coffee. Taylor | All, trip:sf |
| spoken label | Speak | All, trip:sf |
| button | Copy | All, trip:sf |
| button | Send to my work email | All, trip:sf |
| button | Save for later | All, trip:sf |
| button | I sent it | All, trip:sf |
| dim helper line | Nothing goes to Jonah from here. You send it yourself. | All, trip:sf |
| button | Close | All, trip:sf |
| filled in already | Hi Jonah, I’ll be in San Francisco January 12 to 14. Are you free Tuesday at 3:00 or Wednesday at 11:30? | All, trip:sf |
| dim helper line | Tap the microphone on your keyboard to speak. | All, trip:sf |
| filled in already | Subject: Following up Hi Jonah, I wanted to follow up on my last note. I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, person:jonah |
| filled in already | Hi Jonah, just following up on my last note. Would love to catch up in the new year. Coffee? | All, person:jonah |
| filled in already | Hi Jonah, just following up on my last note. I work with hardware startups in Southern California and would like to connect. | All, person:jonah |

### Sheet: Message Lena Brooks

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Lena Brooks | All, person:lena |
| dim helper line | Partner, Keel Seed Fund. Met once. You usually email. | All, person:lena |
| button | Text | All, person:lena |
| button | Email | All, person:lena |
| button | LinkedIn | All, person:lena |
| spoken label | Message | All, person:lena |
| filled in already | Subject: Following up Hi Lena, I wanted to follow up on my last note. I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, person:lena |
| spoken label | Speak | All, person:lena |
| button | Copy | All, person:lena |
| button | Send to my work email | All, person:lena |
| button | Save for later | All, person:lena |
| button | I sent it | All, person:lena |
| dim helper line | Nothing goes to Lena from here. You send it yourself. | All, person:lena |
| button | Close | All, person:lena |
| filled in already | Hi Lena, just following up on my last note. Would love to catch up in the new year. Coffee? | All, person:lena |
| filled in already | Hi Lena, just following up on my last note. I work with hardware startups in Southern California and would like to connect. | All, person:lena |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:lena |
| filled in already | Subject: In Seattle in February Hi Lena, I’m planning to be in Seattle the week of February 8. Would you have time for coffee? Taylor | All, trip:sea |
| filled in already | Hi Lena, I’m planning to be in Seattle the week of February 8. Would you have time for coffee? | All, trip:sea |

### Sheet: Message Maya Ortiz

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Maya Ortiz | All, co:harbor |
| dim helper line | Partner, Longshore Capital. Close contact. You usually text. | All, co:harbor |
| button | Text | All, co:harbor |
| button | Email | All, co:harbor |
| button | LinkedIn | All, co:harbor |
| spoken label | Message | All, co:harbor |
| filled in already | Hi Maya, saw Longshore Capital is in the Harbor Robotics round. Congrats! Would love to catch up in the new year. Coffee? | All, co:harbor |
| spoken label | Speak | All, co:harbor |
| button | Copy | All, co:harbor |
| button | Send to my work email | All, co:harbor |
| button | Save for later | All, co:harbor |
| button | I sent it | All, co:harbor |
| dim helper line | Nothing goes to Maya from here. You send it yourself. | All, co:harbor |
| button | Close | All, co:harbor |
| filled in already | Subject: Harbor Robotics Hi Maya, I saw Longshore Capital is in the Harbor Robotics round. Congrats! I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, co:harbor |
| filled in already | Hi Maya, saw Longshore Capital is in the Harbor Robotics round. Congrats! I work with hardware startups in Southern California and would like to connect. | All, co:harbor |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:harbor |
| filled in already | Hi Maya, saw Longshore Capital is in the Lattice Forge round. Congrats! Would love to catch up in the new year. Coffee? | All, co:lattice |
| filled in already | Subject: Lattice Forge Hi Maya, I saw Longshore Capital is in the Lattice Forge round. Congrats! I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, co:lattice |
| filled in already | Hi Maya, saw Longshore Capital is in the Lattice Forge round. Congrats! I work with hardware startups in Southern California and would like to connect. | All, co:lattice |

### Sheet: Message Priya Shah

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Priya Shah | All, trip:sf |
| dim helper line | Founder, Brightline Sensors. Met at a dinner in November. | All, trip:sf |
| button | Text | All, trip:sf |
| button | Email | All, trip:sf |
| button | LinkedIn | All, trip:sf |
| spoken label | Message | All, trip:sf |
| filled in already | Subject: In San Francisco January 12 to 14 Hi Priya, I’ll be in San Francisco January 12 to 14. Are you free Tuesday at 3:00 or Wednesday at 11:30? I’d enjoy catching up over coffee. Taylor | All, trip:sf |
| spoken label | Speak | All, trip:sf |
| button | Copy | All, trip:sf |
| button | Send to my work email | All, trip:sf |
| button | Save for later | All, trip:sf |
| button | I sent it | All, trip:sf |
| dim helper line | Nothing goes to Priya from here. You send it yourself. | All, trip:sf |
| button | Close | All, trip:sf |
| filled in already | Hi Priya, I’ll be in San Francisco January 12 to 14. Are you free Tuesday at 3:00 or Wednesday at 11:30? | All, trip:sf |
| dim helper line | Tap the microphone on your keyboard to speak. | All, trip:sf |
| filled in already | Subject: Following up Hi Priya, I wanted to follow up on my last note. I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, sug |
| filled in already | Hi Priya, just following up on my last note. Would love to catch up in the new year. Coffee? | All, sug |
| filled in already | Hi Priya, just following up on my last note. I work with hardware startups in Southern California and would like to connect. | All, sug |

### Sheet: Message Tess Nakamura

| Kind | Words | First seen with |
|---|---|---|
| heading | Message Tess Nakamura | All, person:tess |
| dim helper line | Founder, Pinecrest Robotics. In your Prospects. No contact yet. | All, person:tess |
| button | Text | All, person:tess |
| button | Email | All, person:tess |
| button | LinkedIn | All, person:tess |
| spoken label | Message | All, person:tess |
| filled in already | Hi Tess, just following up on my last note. I work with hardware startups in Southern California and would like to connect. | All, person:tess |
| spoken label | Speak | All, person:tess |
| button | Copy | All, person:tess |
| button | Send to my work email | All, person:tess |
| button | Save for later | All, person:tess |
| button | I sent it | All, person:tess |
| dim helper line | Nothing goes to Tess from here. You send it yourself. | All, person:tess |
| button | Close | All, person:tess |
| filled in already | Hi Tess, just following up on my last note. Would love to catch up in the new year. Coffee? | All, person:tess |
| filled in already | Subject: Following up Hi Tess, I wanted to follow up on my last note. I work with hardware companies across Southern California and would enjoy comparing notes. Do you have 20 minutes in early January? Taylor | All, person:tess |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:tess |
| filled in already | Hi Tess, I’m planning to be in Seattle the week of February 8. Would you have time for coffee? | All, trip:sea |
| filled in already | Subject: In Seattle in February Hi Tess, I’m planning to be in Seattle the week of February 8. Would you have time for coffee? Taylor | All, trip:sea |

### Sheet: Monday, F45 lower body

| Kind | Words | First seen with |
|---|---|---|
| heading | Monday, F45 lower body | All, health |
| text | Squats | All, health |
| text | Walking lunges | All, health |
| text | Sled push | All, health |
| text | Box step-ups | All, health |
| text | Core finisher | All, health |
| dim helper line | Your band knows how hard you worked. The class plan shows what you worked. | All, health |
| button | Close | All, health |

### Sheet: Morning Briefing

| Kind | Words | First seen with |
|---|---|---|
| label | Thursday, December 24 | All, morning |
| heading | Morning Briefing | All, morning |
| label | Funded companies | All, morning |
| button | Harbor Robotics | All, morning |
| button, second line | $18M Series A · Led by Tidewater Ventures | All, morning |
| tag | In Prospects | All, morning |
| button | Lattice Forge | All, morning |
| button, second line | $6M seed · Led by Keel Seed Fund | All, morning |
| label | Your portfolio | All, morning |
| button | Kestrel Optics wins a $12M Air Force contract | All, morning |
| button, second line | Google News alert | All, morning |
| button | Nimbus Farms’ finance chief is leaving | All, morning |
| button | Marlow Systems cuts a fifth of its staff | All, morning |
| label | Other stories | All, morning |
| button | Navy opens $40M call for autonomous inspection | All, morning |
| button, second line | Defense newsletter | All, morning |
| button | Close | All, morning |
| button | Add | All, morning |

### Sheet: Navy opens $40M call for autonomous inspection

| Kind | Words | First seen with |
|---|---|---|
| label | Defense newsletter · Today | All, co:harbor |
| heading | Navy opens $40M call for autonomous inspection | All, co:harbor |
| text | Proposals close in February. Small businesses can apply directly. | All, co:harbor |
| dim helper line | Why it matters: Harbor Robotics could be a fit. | All, co:harbor |
| button | Harbor Robotics | All, co:harbor |
| button, second line | $18M Series A · Led by Tidewater Ventures | All, co:harbor |
| tag | In Prospects | All, co:harbor |
| button | Save | All, co:harbor |
| button | Ask about this | All, co:harbor |
| button | Close | All, co:harbor |
| button | Add | All, co:harbor |

### Sheet: New task

| Kind | Words | First seen with |
|---|---|---|
| heading | New task | All, morning |
| spoken label | Task | All, morning |
| placeholder | What needs doing? | All, morning |
| spoken label | Speak | All, morning |
| dim helper line | Start typing, and Treehouse picks who gets it. | All, morning |
| button | Work | All, morning |
| button | Personal | All, morning |
| button | Add task | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |
| warning line | Work or personal? Pick one. | All, morning |
| dim helper line | Goes to Punch, shows under Work | All, morning |
| dim helper line | Goes to Caesar, shows under Personal | All, morning |

### Sheet: Nimbus Farms’ finance chief is leaving

| Kind | Words | First seen with |
|---|---|---|
| label | Google News alert · Today | All, Portfolio |
| heading | Nimbus Farms’ finance chief is leaving | All, Portfolio |
| text | The company says a search is under way. No reason was given. | All, Portfolio |
| dim helper line | Why it matters: Your client, and your quarterly call is already 3 weeks late. | All, Portfolio |
| button | Nimbus Farms | All, Portfolio |
| button, second line | Your client | All, Portfolio |
| button | Draft a note to Omar | All, Portfolio |
| button | Save | All, Portfolio |
| button | Ask about this | All, Portfolio |
| button | Close | All, Portfolio |

### Sheet: Note about someone

| Kind | Words | First seen with |
|---|---|---|
| heading | Note about someone | All, morning |
| button | Theo | All, morning |
| button, second line | Caesar | All, morning |
| button | Grandma Ruth | All, morning |
| button | Priya Shah | All, morning |
| button, second line | Punch | All, morning |
| button | Maya Ortiz | All, morning |
| button | Close | All, morning |

### Sheet: Note on this screen

| Kind | Words | First seen with |
|---|---|---|
| heading | Note on this screen | All, morning |
| dim helper line | Home, morning (all) | All, morning |
| spoken label | Your note | All, morning |
| placeholder | What would you change? | All, morning |
| spoken label | Speak | All, morning |
| button | Save note | All, morning |
| button | All notes (0) | All, morning |
| dim helper line | Intelligence > Pipeline and portfolio (all) | All, deals |
| dim helper line | Intelligence > Harbor Robotics (all) | All, co:harbor |
| dim helper line | Intelligence > Health (all) | All, health |
| dim helper line | Act > Suggested (all) | All, sug |
| dim helper line | Intelligence (all) | All |
| dim helper line | Intelligence > Money (all) | All, money |
| dim helper line | Act > Commitments (all) | All, commit |
| dim helper line | Intelligence > Calendar and trips (all) | All, cal |
| dim helper line | Intelligence > San Francisco (all) | All, trip:sf |
| dim helper line | Act > Daily (all) | All, daily |
| dim helper line | Intelligence > Orbit Loom (all) | All, deal:orbit |
| dim helper line | Intelligence > Investment check (all) | All, mix |
| dim helper line | News (all) | All, Portfolio |
| dim helper line | Intelligence > Kestrel Optics (all) | All, port:kestrel |
| dim helper line | Intelligence > Investment (all) | All, invest |
| dim helper line | Intelligence > Vela Thermal check-in (all) | All, meet:m1 |
| dim helper line | Intelligence > Tidewater Ventures (all) | All, firm:tide |
| dim helper line | Home, evening (all) | All, evening |
| dim helper line | Home, midday (all) | All, midday |
| dim helper line | Intelligence > Records check (all) | All, vault |
| dim helper line | Intelligence > Theo (all) | All, kin:theo |
| dim helper line | Intelligence > Family and friends (all) | All, family |
| dim helper line | Intelligence > Dana Whitfield (all) | All, mate:dana |
| dim helper line | Home, morning (work) | Work, morning |
| dim helper line | Intelligence > Lattice Forge (all) | All, co:lattice |
| dim helper line | Intelligence > Kestrel Optics, letter of credit (all) | All, meet:m2 |
| dim helper line | Chat (all) | All, punch |
| dim helper line | Intelligence > Wisconsin, family (all) | All, trip:wi |
| dim helper line | Intelligence > Kestrel Optics, growth loan (all) | All, deal:kloan |
| dim helper line | Intelligence > Devon Clarke (all) | All, person:devon |
| dim helper line | Intelligence > Prospects (all) | All, pros |
| dim helper line | Intelligence > Ridgeline Storage (all) | All, deal:ridge |
| dim helper line | Intelligence > Vela Thermal (all) | All, deal:vela |
| dim helper line | Intelligence > Picoflow (all) | All, deal:pico |
| dim helper line | Intelligence > Marlow Systems (all) | All, port:marlow |
| dim helper line | Intelligence > Raj Mehta (all) | All, mate:raj |
| dim helper line | Intelligence > Longshore Capital (all) | All, firm:long |
| dim helper line | Intelligence > Nimbus Farms (all) | All, port:nimbus |
| dim helper line | Intelligence > Tern Logistics (all) | All, port:tern |
| dim helper line | Intelligence > Keel Seed Fund (all) | All, firm:keel |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |
| dim helper line | Intelligence > Venture (all) | All, venture |
| dim helper line | Intelligence > Events and networking (all) | All, events |
| dim helper line | Intelligence > Deep Tech Radar (all) | All, deep |
| dim helper line | Intelligence > World (all) | All, world |
| dim helper line | Intelligence > Cascade Aerospace (all) | All, port:cinder |
| dim helper line | Intelligence > Maya Ortiz (all) | All, person:maya |
| dim helper line | Intelligence > Investors (all) | All, investor |
| dim helper line | Chat (work) | Work, punch |
| dim helper line | Intelligence > Priya Shah (all) | All, person:priya |
| dim helper line | Intelligence > Jonah Kim (all) | All, person:jonah |
| dim helper line | Intelligence > Ana Reyes (all) | All, person:ana |
| dim helper line | Chat (personal) | Personal, caesar |
| dim helper line | Intelligence > Grandma Ruth (all) | All, kin:ruth |
| dim helper line | Intelligence > Lena Brooks (all) | All, person:lena |
| dim helper line | Intelligence > Tess Nakamura (all) | All, person:tess |
| dim helper line | Intelligence > Calendar and trips (work) | Work, cal |
| dim helper line | Home, evening (work) | Work, evening |
| dim helper line | Home, evening (personal) | Personal, evening |
| dim helper line | Intelligence > Seattle (all) | All, trip:sea |
| dim helper line | Home, morning (personal) | Personal, morning |
| dim helper line | Act > Suggested (work) | Work, sug |
| dim helper line | Act > Suggested (personal) | Personal, sug |
| dim helper line | Intelligence (work) | Work |
| dim helper line | Intelligence (personal) | Personal |
| dim helper line | Act > Commitments (work) | Work, commit |
| dim helper line | Act > Commitments (personal) | Personal, commit |
| dim helper line | Intelligence > Calendar and trips (personal) | Personal, cal |
| dim helper line | Act > Daily (work) | Work, daily |
| dim helper line | Act > Daily (personal) | Personal, daily |
| dim helper line | News (work) | Work, Portfolio |
| dim helper line | News (personal) | Personal, All |
| dim helper line | Home, midday (work) | Work, midday |
| dim helper line | Home, midday (personal) | Personal, midday |
| dim helper line | Intelligence > Harbor Robotics (work) | Work, co:harbor |
| dim helper line | Intelligence > Lattice Forge (work) | Work, co:lattice |
| dim helper line | Intelligence > Vela Thermal check-in (work) | Work, meet:m1 |
| dim helper line | Intelligence > Kestrel Optics, letter of credit (work) | Work, meet:m2 |
| dim helper line | Intelligence > Pipeline and portfolio (work) | Work, deals |
| dim helper line | Intelligence > Orbit Loom (work) | Work, deal:orbit |
| dim helper line | Intelligence > Kestrel Optics, growth loan (work) | Work, deal:kloan |
| dim helper line | Intelligence > Ridgeline Storage (work) | Work, deal:ridge |
| dim helper line | Intelligence > Kestrel Optics (work) | Work, port:kestrel |
| dim helper line | Intelligence > Vela Thermal (work) | Work, deal:vela |
| dim helper line | Intelligence > Picoflow (work) | Work, deal:pico |
| dim helper line | Intelligence > San Francisco (work) | Work, trip:sf |
| dim helper line | Intelligence > Investment (personal) | Personal, invest |
| dim helper line | Intelligence > Theo (personal) | Personal, kin:theo |
| dim helper line | Intelligence > Health (personal) | Personal, health |
| dim helper line | Intelligence > Seattle (work) | Work, trip:sea |
| dim helper line | Chat > Pipeline and portfolio (all) | All, punch |
| dim helper line | Chat > Harbor Robotics (all) | All, punch |
| dim helper line | Chat > Health (all) | All, punch |
| dim helper line | Intelligence > Venture (work) | Work, venture |
| dim helper line | Intelligence > Deep Tech Radar (work) | Work, deep |
| dim helper line | Intelligence > Investors (work) | Work, investor |
| dim helper line | Intelligence > Prospects (work) | Work, pros |
| dim helper line | Intelligence > Records check (work) | Work, vault |
| dim helper line | Intelligence > Events and networking (work) | Work, events |
| dim helper line | Intelligence > World (personal) | Personal, world |
| dim helper line | Intelligence > Family and friends (personal) | Personal, family |
| dim helper line | Intelligence > Investment check (personal) | Personal, mix |
| dim helper line | Intelligence > Money (personal) | Personal, money |
| dim helper line | Chat > Money (all) | All, punch |
| dim helper line | Intelligence > Nimbus Farms (work) | Work, port:nimbus |
| dim helper line | Intelligence > Wisconsin, family (personal) | Personal, trip:wi |
| dim helper line | Chat > Calendar and trips (all) | All, punch |
| dim helper line | Chat > San Francisco (all) | All, punch |
| dim helper line | Chat > Orbit Loom (all) | All, punch |
| dim helper line | Chat > Investment check (all) | All, punch |
| dim helper line | Chat > Kestrel Optics (all) | All, punch |
| dim helper line | Chat > Investment (all) | All, punch |
| dim helper line | Chat > Vela Thermal check-in (all) | All, punch |
| dim helper line | Chat > Tidewater Ventures (all) | All, punch |
| dim helper line | Chat > Records check (all) | All, punch |
| dim helper line | Chat > Theo (all) | All, punch |
| dim helper line | Chat > Family and friends (all) | All, punch |
| dim helper line | Chat > Dana Whitfield (all) | All, punch |
| dim helper line | Intelligence > Devon Clarke (work) | Work, person:devon |
| dim helper line | Intelligence > Maya Ortiz (work) | Work, person:maya |
| dim helper line | Intelligence > Tidewater Ventures (work) | Work, firm:tide |
| dim helper line | Intelligence > Longshore Capital (work) | Work, firm:long |
| dim helper line | Intelligence > Keel Seed Fund (work) | Work, firm:keel |
| dim helper line | Chat > Lattice Forge (all) | All, punch |
| dim helper line | Chat > Kestrel Optics, letter of credit (all) | All, punch |
| dim helper line | Chat > Wisconsin, family (all) | All, punch |
| dim helper line | Chat > Kestrel Optics, growth loan (all) | All, punch |

### Sheet: Note to Dana Whitfield

| Kind | Words | First seen with |
|---|---|---|
| heading | Note to Dana Whitfield | All, co:harbor |
| spoken label | Message | All, co:harbor |
| filled in already | Hi Dana, Harbor Robotics just raised a $18M Series A, and Tidewater Ventures is in the round. They also back Marlow Systems. Do you know anyone there who could point me to the right person? | All, co:harbor |
| spoken label | Speak | All, co:harbor |
| button | Copy | All, co:harbor |
| button | Send to my work email | All, co:harbor |
| dim helper line | Nothing goes to Dana from here. You send it yourself. | All, co:harbor |
| button | Close | All, co:harbor |
| filled in already | Dana, quick question when you have a minute. | All, mate:dana |
| filled in already | Hi Dana, in case you haven’t seen it: “Marlow Systems cuts a fifth of its staff” (Google News alert, today). Happy to help if useful. | All, Portfolio |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:harbor |

### Sheet: Note to Nina Cole

| Kind | Words | First seen with |
|---|---|---|
| heading | Note to Nina Cole | All, Portfolio |
| spoken label | Message | All, Portfolio |
| filled in already | Nina, congratulations on the Air Force contract. Great news for the team. See you at 2:00. | All, Portfolio |
| spoken label | Speak | All, Portfolio |
| button | Copy | All, Portfolio |
| button | Send to my work email | All, Portfolio |
| dim helper line | Nothing goes to Nina from here. You send it yourself. | All, Portfolio |
| button | Close | All, Portfolio |
| dim helper line | Tap the microphone on your keyboard to speak. | All, Portfolio |

### Sheet: Note to Omar Diaz

| Kind | Words | First seen with |
|---|---|---|
| heading | Note to Omar Diaz | All, Portfolio |
| spoken label | Message | All, Portfolio |
| filled in already | Omar, I saw the news about your finance chief. Do you have time for a call this week? We are overdue to catch up anyway. | All, Portfolio |
| spoken label | Speak | All, Portfolio |
| button | Copy | All, Portfolio |
| button | Send to my work email | All, Portfolio |
| dim helper line | Nothing goes to Omar from here. You send it yourself. | All, Portfolio |
| button | Close | All, Portfolio |
| dim helper line | Tap the microphone on your keyboard to speak. | All, Portfolio |

### Sheet: Note to Raj Mehta

| Kind | Words | First seen with |
|---|---|---|
| heading | Note to Raj Mehta | All, co:lattice |
| spoken label | Message | All, co:lattice |
| filled in already | Hi Raj, Lattice Forge just raised a $6M seed, and Keel Seed Fund is in the round. They also back Cascade Aerospace. Do you know anyone there who could point me to the right person? | All, co:lattice |
| spoken label | Speak | All, co:lattice |
| button | Copy | All, co:lattice |
| button | Send to my work email | All, co:lattice |
| dim helper line | Nothing goes to Raj from here. You send it yourself. | All, co:lattice |
| button | Close | All, co:lattice |
| filled in already | Raj, quick question when you have a minute. | All, mate:raj |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:lattice |
| filled in already | Hi Raj, in case you haven’t seen it: “Cascade Aerospace opens a second plant” (Google News alert, today). Happy to help if useful. | All, port:cinder |

### Sheet: Older funding rounds

| Kind | Words | First seen with |
|---|---|---|
| heading | Older funding rounds | All, vault |
| text | Past Briefings hold rounds that never reached your records. | All, vault |
| dim helper line | Punch can add them in batches, with a source for each. | All, vault |
| button | Use public sources | All, vault |
| button | Import a list | All, vault |
| button | Not now | All, vault |
| dim helper line | Import only lists you’re allowed to use here. | All, vault |
| button | Close | All, vault |

### Sheet: Post-meeting download

| Kind | Words | First seen with |
|---|---|---|
| heading | Post-meeting download | All, port:kestrel |
| dim helper line | Who was it with? | All, port:kestrel |
| button | Vela Thermal | All, port:kestrel |
| button | Kestrel Optics | All, port:kestrel |
| button | Priya Shah | All, port:kestrel |
| button | Someone else | All, port:kestrel |
| button | Close | All, port:kestrel |

### Sheet: Priya Shah

| Kind | Words | First seen with |
|---|---|---|
| heading | Priya Shah | All, sug |
| dim helper line | Founder, Brightline Sensors | All, sug |
| text | Waiting for a reply. This comes back to the top after a week. | All, sug |
| button | Draft a nudge | All, sug |
| button | Got a reply | All, sug |
| button | Let it go | All, sug |
| button | Open page | All, sug |
| dim helper line | Treehouse can’t see your texts, LinkedIn or work email, so you tell it when someone replies. | All, sug |
| button | Close | All, sug |
| text | It’s been a week with no reply. | All, sug |

### Sheet: Projects

| Kind | Words | First seen with |
|---|---|---|
| heading | Projects | All, morning |
| dim helper line | Where each one stands. Open one to pick it back up. | All, morning |
| button | Treehouse build | All, morning |
| button, second line | Design being tested for a day | All, morning |
| button | Mac reliability | All, morning |
| button, second line | Waiting on you | All, morning |
| button | Vault review | All, morning |
| button, second line | Starts Jan 7 | All, morning |
| button | Canopy roadmap | All, morning |
| button, second line | Not started | All, morning |
| button | Close | All, morning |

### Sheet: Punch will log this

| Kind | Words | First seen with |
|---|---|---|
| heading | Punch will log this | All, trip:sf |
| dim helper line | Next step, if there is one | All, trip:sf |
| spoken label | Speak | All, trip:sf |
| button | Save | All, trip:sf |
| button | Close | All, trip:sf |
| text | Status: In contact | All, sug |
| filled in already | Reply to Priya | All, sug |
| dim helper line | Tap the microphone on your keyboard to speak. | All, trip:sf |
| text | Hotel was too far from meetings. | All, trip:sf |
| filled in already | Set a time with the | All, trip:sf |
| text | Too many meetings in one day. | All, trip:sf |
| text | Should have reached out earlier. | All, trip:sf |
| text | The data room is open. | All, deal:orbit |
| text | Sent the term sheet. | All, deal:orbit |
| text | Stage: Data room review → Term sheet out | All, deal:orbit |
| text | They signed it. | All, deal:orbit |
| text | Stage: Data room review → Underwriting and loan docs | All, deal:orbit |
| filled in already | Finish underwriting and loan documents | All, deal:orbit |
| text | Stage: Diligence list sent → Data room review | All, meet:m1 |
| filled in already | Review the data room | All, meet:m1 |
| text | Stage: Diligence list sent → Term sheet out | All, meet:m1 |
| text | Stage: Diligence list sent → Underwriting and loan docs | All, meet:m1 |
| text | Stage: Intro call → Data room review | All, deal:kloan |
| text | Stage: Intro call → Term sheet out | All, deal:kloan |
| text | Stage: Intro call → Underwriting and loan docs | All, deal:kloan |
| text | Stage: Underwriting and loan docs → Data room review | All, deal:ridge |
| text | Stage: Underwriting and loan docs → Term sheet out | All, deal:ridge |
| text | Stage: Term sheet out → Data room review | All, deal:pico |
| text | Stage: Term sheet out → Underwriting and loan docs | All, deal:pico |
| text | Wants to meet. | All, sug |
| filled in already | Set a time with Priya | All, sug |
| text | Interested, not now. | All, sug |
| filled in already | Check back with Priya | All, sug |
| text | Not interested. | All, sug |
| text | Status: Passed | All, sug |
| text | Hotel was too far from meetings. Too many meetings in one day. | All, trip:sf |
| text | Hotel was too far from meetings. Should have reached out earlier. | All, trip:sf |
| text | Too many meetings in one day. Hotel was too far from meetings. | All, trip:sf |
| text | Too many meetings in one day. Should have reached out earlier. | All, trip:sf |
| text | Should have reached out earlier. Hotel was too far from meetings. | All, trip:sf |
| text | Should have reached out earlier. Too many meetings in one day. | All, trip:sf |
| text | The data room is open. Sent the term sheet. | All, deal:orbit |
| text | The data room is open. They signed it. | All, deal:orbit |
| text | Sent the term sheet. The data room is open. | All, deal:orbit |
| text | Sent the term sheet. They signed it. | All, deal:orbit |
| text | They signed it. The data room is open. | All, deal:orbit |
| text | They signed it. Sent the term sheet. | All, deal:orbit |
| text | Wants to meet. Interested, not now. | All, sug |
| text | Wants to meet. Not interested. | All, sug |
| text | Interested, not now. Wants to meet. | All, sug |
| text | Interested, not now. Not interested. | All, sug |
| text | Not interested. Wants to meet. | All, sug |
| text | Not interested. Interested, not now. | All, sug |
| text | Hotel was too far from meetings. Too many meetings in one day. Should have reached out earlier. | All, trip:sf |
| text | Hotel was too far from meetings. Should have reached out earlier. Too many meetings in one day. | All, trip:sf |
| text | Too many meetings in one day. Hotel was too far from meetings. Should have reached out earlier. | All, trip:sf |
| text | Too many meetings in one day. Should have reached out earlier. Hotel was too far from meetings. | All, trip:sf |
| text | Should have reached out earlier. Hotel was too far from meetings. Too many meetings in one day. | All, trip:sf |
| text | Should have reached out earlier. Too many meetings in one day. Hotel was too far from meetings. | All, trip:sf |
| text | The data room is open. Sent the term sheet. They signed it. | All, deal:orbit |
| text | The data room is open. They signed it. Sent the term sheet. | All, deal:orbit |
| text | Sent the term sheet. The data room is open. They signed it. | All, deal:orbit |
| text | Sent the term sheet. They signed it. The data room is open. | All, deal:orbit |
| text | They signed it. The data room is open. Sent the term sheet. | All, deal:orbit |
| text | They signed it. Sent the term sheet. The data room is open. | All, deal:orbit |
| text | Wants to meet. Interested, not now. Not interested. | All, sug |
| text | Wants to meet. Not interested. Interested, not now. | All, sug |
| text | Interested, not now. Wants to meet. Not interested. | All, sug |
| text | Interested, not now. Not interested. Wants to meet. | All, sug |
| text | Not interested. Wants to meet. Interested, not now. | All, sug |
| text | Not interested. Interested, not now. Wants to meet. | All, sug |

### Sheet: Reconnect LinkedIn

| Kind | Words | First seen with |
|---|---|---|
| heading | Reconnect LinkedIn | All, morning |
| text | You’d sign in yourself on the Mac’s own browser. Your agents never see the password. | All, morning |
| button | I’ve signed in | All, morning |
| button | Close | All, morning |

### Sheet: Recording

| Kind | Words | First seen with |
|---|---|---|
| heading | Recording | All, meet:m1 |
| text | Vela Thermal check-in | All, meet:m1 |
| text | 0:00 | All, meet:m1 |
| dim helper line | Just talk. Pauses are fine. The prototype isn’t really recording. | All, meet:m1 |
| button | Finish | All, meet:m1 |
| button | Close | All, meet:m1 |
| text | Kestrel Optics, letter of credit | All, meet:m2 |
| text | Vela Thermal | All, port:kestrel |
| text | Kestrel Optics | All, port:kestrel |
| text | Priya Shah | All, port:kestrel |
| text | Someone else | All, port:kestrel |

### Sheet: Remind me

| Kind | Words | First seen with |
|---|---|---|
| heading | Remind me | All, morning |
| spoken label | Reminder | All, morning |
| placeholder | What should I remind you about? | All, morning |
| spoken label | Speak | All, morning |
| text | Tonight | All, morning |
| text | Tomorrow morning | All, morning |
| text | Next week | All, morning |
| dim helper line | Start typing, and Treehouse picks who gets it. | All, morning |
| button | Work | All, morning |
| button | Personal | All, morning |
| button | Set reminder | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |
| warning line | Work or personal? Pick one. | All, morning |
| dim helper line | Goes to Punch, shows under Work | All, morning |
| dim helper line | Goes to Caesar, shows under Personal | All, morning |

### Sheet: Routines

| Kind | Words | First seen with |
|---|---|---|
| heading | Routines | All, morning |
| dim helper line | What runs by itself, and whether it ran. View only. | All, morning |
| text | Morning Briefing | All, morning |
| dim helper line | Weekdays 6:10 AM | All, morning |
| dim helper line | Ran today | All, morning |
| text | The Economist, World in Brief | All, morning |
| dim helper line | Daily 6:30 AM | All, morning |
| text | Fundstrat summary | All, morning |
| text | Headline check | All, morning |
| dim helper line | 7 AM and 1 PM | All, morning |
| dim helper line | Ran at 1:00 PM | All, morning |
| text | Portfolio news alerts | All, morning |
| dim helper line | Every morning | All, morning |
| text | Vault backup | All, morning |
| dim helper line | Nightly | All, morning |
| warning line | Missed last night | All, morning |
| button | Close | All, morning |

### Sheet: Search

| Kind | Words | First seen with |
|---|---|---|
| heading | Search | All, morning |
| spoken label | Search Treehouse | All, morning |
| placeholder | Companies, people, stories | All, morning |
| button | Close | All, morning |
| button | Harbor Robotics raises $18M Series A for port inspection | All, morning |
| button, second line | Funding | All, morning |
| button | Trade talks resume after a two-month pause | All, morning |
| button, second line | The Economist | All, morning |
| button | Lattice Forge closes $6M seed for metal 3D printing | All, morning |
| button | Small caps lead as rate worries ease | All, morning |
| button, second line | Fundstrat | All, morning |
| button | Navy opens $40M call for autonomous inspection | All, morning |
| button, second line | Defense | All, morning |
| button | Why shipping costs are falling again | All, morning |
| button | Kestrel Optics wins a $12M Air Force contract | All, morning |
| button, second line | Portfolio | All, morning |
| button | Nimbus Farms’ finance chief is leaving | All, morning |
| button | Marlow Systems cuts a fifth of its staff | All, morning |
| button | Fed holds rates steady and signals one cut next year | All, morning |
| button, second line | Headline | All, morning |
| button | Cascade Aerospace opens a second plant | All, morning |
| button | 5 need something from you | All, morning |
| button, second line | Pipeline and portfolio | All, morning |
| button | Seed rounds in robotics are getting larger | All, morning |
| button, second line | Venture | All, morning |
| button | Four new companies worth a look | All, morning |
| button, second line | Deep Tech Radar | All, morning |
| button | Tidewater Ventures is doing more hardware | All, morning |
| button, second line | Investors | All, morning |
| button | Punch added 2 companies | All, morning |
| button, second line | Prospects | All, morning |
| button | 3 gaps worth filling | All, morning |
| button, second line | Records check | All, morning |
| button | Hardware founders dinner | All, morning |
| button, second line | Events and networking | All, morning |
| button | Talks lower the risk of a tariff jump this winter | All, morning |
| button, second line | World | All, morning |
| button | Broader market strength supports the current plan | All, morning |
| button, second line | Investment | All, morning |
| button | San Francisco has no flight yet | All, morning |
| button, second line | Calendar and trips | All, morning |
| button | Theo’s birthday is Jan 16 | All, morning |
| button, second line | Family and friends | All, morning |
| button | Small companies are below your plan | All, morning |
| button, second line | Investment check | All, morning |
| button | 2 meals logged, 1 of 3 workouts this week | All, morning |
| button, second line | Health | All, morning |
| button | Harbor Robotics | All, morning |
| button, second line | Robots that inspect port cranes and ship hulls. | All, morning |
| button | Lattice Forge | All, morning |
| button, second line | 3D-printed heat exchangers for aerospace suppliers. | All, morning |
| button | Tidewater Ventures | All, morning |
| button, second line | Early-stage hardware and robotics. | All, morning |
| button | Longshore Capital | All, morning |
| button, second line | Seed and Series A, industrial technology. | All, morning |
| button | Keel Seed Fund | All, morning |
| button, second line | First checks into manufacturing. | All, morning |
| button | Maya Ortiz | All, morning |
| button, second line | Partner, Longshore Capital | All, morning |
| button | Devon Clarke | All, morning |
| button, second line | Principal, Tidewater Ventures | All, morning |
| button | Ana Reyes | All, morning |
| button, second line | Founder, Harbor Robotics | All, morning |
| button | Tess Nakamura | All, morning |
| button, second line | Founder, Pinecrest Robotics. In your Prospects | All, morning |
| button | Lena Brooks | All, morning |
| button, second line | Partner, Keel Seed Fund | All, morning |
| button | Jonah Kim | All, morning |
| button, second line | Partner, Fogline Capital, San Francisco | All, morning |
| button | Priya Shah | All, morning |
| button, second line | Founder, Brightline Sensors | All, morning |
| button | Vela Thermal | All, morning |
| button, second line | Diligence list sent | All, morning |
| button | Orbit Loom | All, morning |
| button, second line | Data room review | All, morning |
| button | Kestrel Optics, growth loan | All, morning |
| button, second line | Intro call | All, morning |
| button | Ridgeline Storage | All, morning |
| button, second line | Underwriting and loan docs | All, morning |
| button | Nimbus Farms | All, morning |
| button, second line | Quarterly call is 3 weeks late | All, morning |
| button | Marlow Systems | All, morning |
| button, second line | In the news: cut a fifth of its staff | All, morning |
| button | Cascade Aerospace | All, morning |
| button, second line | Nothing big this week | All, morning |
| button | Tern Logistics | All, morning |
| button, second line | All caught up | All, morning |
| button | Dana Whitfield | All, morning |
| button, second line | Colleague · Boston office | All, morning |
| button | Raj Mehta | All, morning |
| button, second line | Colleague · Seattle office | All, morning |
| button | San Francisco | All, morning |
| button, second line | Tue, Jan 12 to Thu, Jan 14 | All, morning |
| button | Wisconsin, family | All, morning |
| button, second line | Fri, Jul 2 to Tue, Jul 6 | All, morning |
| button | Theo | All, morning |
| button, second line | Your nephew, Turns 8 on Sat, Jan 16 | All, morning |
| button | Grandma Ruth | All, morning |
| button, second line | Family, Last called Dec 6 | All, morning |
| dim helper line | No matches. | All, morning |
| button | Seattle | All, trip:sea |
| button, second line | Idea: week of Feb 8, dates not set | All, trip:sea |

### Sheet: Set up tomorrow

| Kind | Words | First seen with |
|---|---|---|
| heading | Set up tomorrow | All, evening |
| dim helper line | Pick up to three. | All, evening |
| button | Send Lattice Forge intro to Maya | All, evening |
| button | Reply to the Tidewater team | All, evening |
| button | Book the vet | All, evening |
| button | Done | All, evening |

### Sheet: Small caps lead as rate worries ease

| Kind | Words | First seen with |
|---|---|---|
| label | Fundstrat, morning note · Today | All, morning |
| heading | Small caps lead as rate worries ease | All, morning |
| text | The note argues the move is broadening beyond large technology names. | All, morning |
| button | Save | All, morning |
| button | Ask about this | All, morning |
| button | Close | All, morning |

### Sheet: Small-cap fund: consider adding

| Kind | Words | First seen with |
|---|---|---|
| label | Trade idea | All, sug |
| heading | Small-cap fund: consider adding | All, sug |
| text | Fundstrat’s December list favors small caps. You hold very little. | All, sug |
| dim helper line | Based on: Fundstrat’s December note, sample holdings. What could make this wrong: rates rise again. | All, sug |
| button | Discuss with Caesar | All, sug |
| button | I did this | All, sug |
| button | Skip | All, sug |
| dim helper line | Made-up example, not advice. Treehouse never places trades. | All, sug |
| button | Close | All, sug |

### Sheet: Status

| Kind | Words | First seen with |
|---|---|---|
| heading | Status | All, morning |
| text | Mac | All, morning |
| dim helper line | Connected, checked just now | All, morning |
| text | Punch and Caesar | All, morning |
| dim helper line | Online | All, morning |
| button | See what happens when the Mac goes offline | All, morning |
| button | Projects | All, morning |
| button, second line | 4 open · 1 waiting on you | All, morning |
| button | Routines | All, morning |
| button, second line | 6 scheduled · 1 missed last night | All, morning |
| button | Usage | All, morning |
| button, second line | Punch has used 62% of this week | All, morning |
| button | Connections | All, morning |
| button, second line | 1 needs reconnecting | All, morning |
| button | Your notes (0) | All, morning |
| button | Reset the prototype | All, morning |
| button | Close | All, morning |
| warning line | Offline since 12:06 PM | All, morning, offline |
| dim helper line | Can’t be reached | All, morning, offline |
| button | Bring the Mac back | All, morning, offline |

### Sheet: Streaming bundle, $24 a month

| Kind | Words | First seen with |
|---|---|---|
| label | Subscription | All, sug |
| heading | Streaming bundle, $24 a month | All, sug |
| text | Not used in 60 days. | All, sug |
| button | Remind me to cancel | All, sug |
| button | Keep it | All, sug |
| button | Skip | All, sug |
| button | Close | All, sug |

### Sheet: Tell Caesar about Grandma Ruth

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Caesar about Grandma Ruth | All, morning |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, morning |
| spoken label | What happened | All, morning |
| placeholder | He couldn’t stop talking about sharks... | All, morning |
| spoken label | Speak | All, morning |
| button | Check it | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |

### Sheet: Tell Caesar about Theo

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Caesar about Theo | All, kin:theo |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, kin:theo |
| spoken label | What happened | All, kin:theo |
| placeholder | He couldn’t stop talking about sharks... | All, kin:theo |
| spoken label | Speak | All, kin:theo |
| button | Check it | All, kin:theo |
| button | Close | All, kin:theo |
| dim helper line | Tap the microphone on your keyboard to speak. | All, kin:theo |

### Sheet: Tell Punch about Ana Reyes

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Ana Reyes | All, person:ana |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, person:ana |
| spoken label | What happened | All, person:ana |
| placeholder | We talked about their new site... | All, person:ana |
| spoken label | Speak | All, person:ana |
| button | Check it | All, person:ana |
| button | Close | All, person:ana |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:ana |

### Sheet: Tell Punch about Dana Whitfield

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Dana Whitfield | All, mate:dana |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, mate:dana |
| spoken label | What happened | All, mate:dana |
| placeholder | We talked about their new site... | All, mate:dana |
| spoken label | Speak | All, mate:dana |
| button | Check it | All, mate:dana |
| button | Close | All, mate:dana |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mate:dana |

### Sheet: Tell Punch about Devon Clarke

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Devon Clarke | All, person:devon |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, person:devon |
| spoken label | What happened | All, person:devon |
| placeholder | We talked about their new site... | All, person:devon |
| spoken label | Speak | All, person:devon |
| button | Check it | All, person:devon |
| button | Close | All, person:devon |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:devon |

### Sheet: Tell Punch about Harbor Robotics

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Harbor Robotics | All, co:harbor |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, co:harbor |
| spoken label | What happened | All, co:harbor |
| placeholder | We talked about their new site... | All, co:harbor |
| spoken label | Speak | All, co:harbor |
| button | Check it | All, co:harbor |
| button | Close | All, co:harbor |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:harbor |
| button | The data room is open | All, deal:harbor |
| button | Sent the term sheet | All, deal:harbor |
| button | They signed it | All, deal:harbor |
| placeholder | They opened the data room this morning... | All, deal:harbor |
| filled in already | The data room is open. | All, deal:harbor |
| filled in already | Sent the term sheet. | All, deal:harbor |
| filled in already | They signed it. | All, deal:harbor |
| filled in already | The data room is open. Sent the term sheet. | All, deal:harbor |
| filled in already | The data room is open. They signed it. | All, deal:harbor |
| filled in already | Sent the term sheet. The data room is open. | All, deal:harbor |
| filled in already | Sent the term sheet. They signed it. | All, deal:harbor |
| filled in already | They signed it. The data room is open. | All, deal:harbor |
| filled in already | They signed it. Sent the term sheet. | All, deal:harbor |
| filled in already | The data room is open. Sent the term sheet. They signed it. | All, deal:harbor |
| filled in already | The data room is open. They signed it. Sent the term sheet. | All, deal:harbor |
| filled in already | Sent the term sheet. The data room is open. They signed it. | All, deal:harbor |
| filled in already | Sent the term sheet. They signed it. The data room is open. | All, deal:harbor |
| filled in already | They signed it. The data room is open. Sent the term sheet. | All, deal:harbor |
| filled in already | They signed it. Sent the term sheet. The data room is open. | All, deal:harbor |

### Sheet: Tell Punch about Jonah Kim

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Jonah Kim | All, person:jonah |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, person:jonah |
| spoken label | What happened | All, person:jonah |
| placeholder | We talked about their new site... | All, person:jonah |
| spoken label | Speak | All, person:jonah |
| button | Check it | All, person:jonah |
| button | Close | All, person:jonah |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:jonah |

### Sheet: Tell Punch about Kestrel Optics

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Kestrel Optics | All, port:kestrel |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, port:kestrel |
| spoken label | What happened | All, port:kestrel |
| placeholder | We talked about their new site... | All, port:kestrel |
| spoken label | Speak | All, port:kestrel |
| button | Check it | All, port:kestrel |
| button | Close | All, port:kestrel |
| dim helper line | Tap the microphone on your keyboard to speak. | All, port:kestrel |

### Sheet: Tell Punch about Kestrel Optics, growth loan

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Kestrel Optics, growth loan | All, deal:kloan |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, deal:kloan |
| button | The data room is open | All, deal:kloan |
| button | Sent the term sheet | All, deal:kloan |
| button | They signed it | All, deal:kloan |
| spoken label | What happened | All, deal:kloan |
| placeholder | They opened the data room this morning... | All, deal:kloan |
| spoken label | Speak | All, deal:kloan |
| button | Check it | All, deal:kloan |
| button | Close | All, deal:kloan |
| filled in already | The data room is open. | All, deal:kloan |
| filled in already | Sent the term sheet. | All, deal:kloan |
| filled in already | They signed it. | All, deal:kloan |
| dim helper line | Tap the microphone on your keyboard to speak. | All, deal:kloan |
| filled in already | The data room is open. Sent the term sheet. | All, deal:kloan |
| filled in already | The data room is open. They signed it. | All, deal:kloan |
| filled in already | Sent the term sheet. The data room is open. | All, deal:kloan |
| filled in already | Sent the term sheet. They signed it. | All, deal:kloan |
| filled in already | They signed it. The data room is open. | All, deal:kloan |
| filled in already | They signed it. Sent the term sheet. | All, deal:kloan |
| filled in already | The data room is open. Sent the term sheet. They signed it. | All, deal:kloan |
| filled in already | The data room is open. They signed it. Sent the term sheet. | All, deal:kloan |
| filled in already | Sent the term sheet. The data room is open. They signed it. | All, deal:kloan |
| filled in already | Sent the term sheet. They signed it. The data room is open. | All, deal:kloan |
| filled in already | They signed it. The data room is open. Sent the term sheet. | All, deal:kloan |
| filled in already | They signed it. Sent the term sheet. The data room is open. | All, deal:kloan |

### Sheet: Tell Punch about Lattice Forge

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Lattice Forge | All, co:lattice |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, co:lattice |
| spoken label | What happened | All, co:lattice |
| placeholder | We talked about their new site... | All, co:lattice |
| spoken label | Speak | All, co:lattice |
| button | Check it | All, co:lattice |
| button | Close | All, co:lattice |
| dim helper line | Tap the microphone on your keyboard to speak. | All, co:lattice |

### Sheet: Tell Punch about Lena Brooks

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Lena Brooks | All, person:lena |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, person:lena |
| spoken label | What happened | All, person:lena |
| placeholder | We talked about their new site... | All, person:lena |
| spoken label | Speak | All, person:lena |
| button | Check it | All, person:lena |
| button | Close | All, person:lena |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:lena |

### Sheet: Tell Punch about Maya Ortiz

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Maya Ortiz | All, morning |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, morning |
| spoken label | What happened | All, morning |
| placeholder | We talked about their new site... | All, morning |
| spoken label | Speak | All, morning |
| button | Check it | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |

### Sheet: Tell Punch about Nimbus Farms

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Nimbus Farms | All, port:nimbus |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, port:nimbus |
| spoken label | What happened | All, port:nimbus |
| placeholder | We talked about their new site... | All, port:nimbus |
| spoken label | Speak | All, port:nimbus |
| button | Check it | All, port:nimbus |
| button | Close | All, port:nimbus |
| dim helper line | Tap the microphone on your keyboard to speak. | All, port:nimbus |

### Sheet: Tell Punch about Orbit Loom

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Orbit Loom | All, deal:orbit |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, deal:orbit |
| button | The data room is open | All, deal:orbit |
| button | Sent the term sheet | All, deal:orbit |
| button | They signed it | All, deal:orbit |
| spoken label | What happened | All, deal:orbit |
| placeholder | They opened the data room this morning... | All, deal:orbit |
| spoken label | Speak | All, deal:orbit |
| button | Check it | All, deal:orbit |
| button | Close | All, deal:orbit |
| filled in already | The data room is open. | All, deal:orbit |
| filled in already | Sent the term sheet. | All, deal:orbit |
| filled in already | They signed it. | All, deal:orbit |
| dim helper line | Tap the microphone on your keyboard to speak. | All, deal:orbit |
| filled in already | The data room is open. Sent the term sheet. | All, deal:orbit |
| filled in already | The data room is open. They signed it. | All, deal:orbit |
| filled in already | Sent the term sheet. The data room is open. | All, deal:orbit |
| filled in already | Sent the term sheet. They signed it. | All, deal:orbit |
| filled in already | They signed it. The data room is open. | All, deal:orbit |
| filled in already | They signed it. Sent the term sheet. | All, deal:orbit |
| filled in already | The data room is open. Sent the term sheet. They signed it. | All, deal:orbit |
| filled in already | The data room is open. They signed it. Sent the term sheet. | All, deal:orbit |
| filled in already | Sent the term sheet. The data room is open. They signed it. | All, deal:orbit |
| filled in already | Sent the term sheet. They signed it. The data room is open. | All, deal:orbit |
| filled in already | They signed it. The data room is open. Sent the term sheet. | All, deal:orbit |
| filled in already | They signed it. Sent the term sheet. The data room is open. | All, deal:orbit |

### Sheet: Tell Punch about Picoflow

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Picoflow | All, deal:pico |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, deal:pico |
| button | The data room is open | All, deal:pico |
| button | Sent the term sheet | All, deal:pico |
| button | They signed it | All, deal:pico |
| spoken label | What happened | All, deal:pico |
| placeholder | They opened the data room this morning... | All, deal:pico |
| spoken label | Speak | All, deal:pico |
| button | Check it | All, deal:pico |
| button | Close | All, deal:pico |
| filled in already | The data room is open. | All, deal:pico |
| filled in already | Sent the term sheet. | All, deal:pico |
| filled in already | They signed it. | All, deal:pico |
| dim helper line | Tap the microphone on your keyboard to speak. | All, deal:pico |
| filled in already | The data room is open. Sent the term sheet. | All, deal:pico |
| filled in already | The data room is open. They signed it. | All, deal:pico |
| filled in already | Sent the term sheet. The data room is open. | All, deal:pico |
| filled in already | Sent the term sheet. They signed it. | All, deal:pico |
| filled in already | They signed it. The data room is open. | All, deal:pico |
| filled in already | They signed it. Sent the term sheet. | All, deal:pico |
| filled in already | The data room is open. Sent the term sheet. They signed it. | All, deal:pico |
| filled in already | The data room is open. They signed it. Sent the term sheet. | All, deal:pico |
| filled in already | Sent the term sheet. The data room is open. They signed it. | All, deal:pico |
| filled in already | Sent the term sheet. They signed it. The data room is open. | All, deal:pico |
| filled in already | They signed it. The data room is open. Sent the term sheet. | All, deal:pico |
| filled in already | They signed it. Sent the term sheet. The data room is open. | All, deal:pico |

### Sheet: Tell Punch about Priya Shah

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Priya Shah | All, morning |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, morning |
| spoken label | What happened | All, morning |
| placeholder | We talked about their new site... | All, morning |
| spoken label | Speak | All, morning |
| button | Check it | All, morning |
| button | Close | All, morning |
| dim helper line | Tap the microphone on your keyboard to speak. | All, morning |

### Sheet: Tell Punch about Raj Mehta

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Raj Mehta | All, mate:raj |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, mate:raj |
| spoken label | What happened | All, mate:raj |
| placeholder | We talked about their new site... | All, mate:raj |
| spoken label | Speak | All, mate:raj |
| button | Check it | All, mate:raj |
| button | Close | All, mate:raj |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mate:raj |

### Sheet: Tell Punch about Ridgeline Storage

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Ridgeline Storage | All, deal:ridge |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, deal:ridge |
| button | The data room is open | All, deal:ridge |
| button | Sent the term sheet | All, deal:ridge |
| button | They signed it | All, deal:ridge |
| spoken label | What happened | All, deal:ridge |
| placeholder | They opened the data room this morning... | All, deal:ridge |
| spoken label | Speak | All, deal:ridge |
| button | Check it | All, deal:ridge |
| button | Close | All, deal:ridge |
| filled in already | The data room is open. | All, deal:ridge |
| filled in already | Sent the term sheet. | All, deal:ridge |
| filled in already | They signed it. | All, deal:ridge |
| dim helper line | Tap the microphone on your keyboard to speak. | All, deal:ridge |
| filled in already | The data room is open. Sent the term sheet. | All, deal:ridge |
| filled in already | The data room is open. They signed it. | All, deal:ridge |
| filled in already | Sent the term sheet. The data room is open. | All, deal:ridge |
| filled in already | Sent the term sheet. They signed it. | All, deal:ridge |
| filled in already | They signed it. The data room is open. | All, deal:ridge |
| filled in already | They signed it. Sent the term sheet. | All, deal:ridge |
| filled in already | The data room is open. Sent the term sheet. They signed it. | All, deal:ridge |
| filled in already | The data room is open. They signed it. Sent the term sheet. | All, deal:ridge |
| filled in already | Sent the term sheet. The data room is open. They signed it. | All, deal:ridge |
| filled in already | Sent the term sheet. They signed it. The data room is open. | All, deal:ridge |
| filled in already | They signed it. The data room is open. Sent the term sheet. | All, deal:ridge |
| filled in already | They signed it. Sent the term sheet. The data room is open. | All, deal:ridge |

### Sheet: Tell Punch about Tern Logistics

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Tern Logistics | All, port:tern |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, port:tern |
| spoken label | What happened | All, port:tern |
| placeholder | We talked about their new site... | All, port:tern |
| spoken label | Speak | All, port:tern |
| button | Check it | All, port:tern |
| button | Close | All, port:tern |
| dim helper line | Tap the microphone on your keyboard to speak. | All, port:tern |

### Sheet: Tell Punch about Tess Nakamura

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Tess Nakamura | All, person:tess |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, person:tess |
| spoken label | What happened | All, person:tess |
| placeholder | We talked about their new site... | All, person:tess |
| spoken label | Speak | All, person:tess |
| button | Check it | All, person:tess |
| button | Close | All, person:tess |
| dim helper line | Tap the microphone on your keyboard to speak. | All, person:tess |

### Sheet: Tell Punch about Vela Thermal

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about Vela Thermal | All, meet:m1 |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, meet:m1 |
| button | The data room is open | All, meet:m1 |
| button | Sent the term sheet | All, meet:m1 |
| button | They signed it | All, meet:m1 |
| spoken label | What happened | All, meet:m1 |
| placeholder | They opened the data room this morning... | All, meet:m1 |
| spoken label | Speak | All, meet:m1 |
| button | Check it | All, meet:m1 |
| button | Close | All, meet:m1 |
| filled in already | The data room is open. | All, meet:m1 |
| filled in already | Sent the term sheet. | All, meet:m1 |
| filled in already | They signed it. | All, meet:m1 |
| dim helper line | Tap the microphone on your keyboard to speak. | All, meet:m1 |
| filled in already | The data room is open. Sent the term sheet. | All, meet:m1 |
| filled in already | The data room is open. They signed it. | All, meet:m1 |
| filled in already | Sent the term sheet. The data room is open. | All, meet:m1 |
| filled in already | Sent the term sheet. They signed it. | All, meet:m1 |
| filled in already | They signed it. The data room is open. | All, meet:m1 |
| filled in already | They signed it. Sent the term sheet. | All, meet:m1 |
| filled in already | The data room is open. Sent the term sheet. They signed it. | All, meet:m1 |
| filled in already | The data room is open. They signed it. Sent the term sheet. | All, meet:m1 |
| filled in already | Sent the term sheet. The data room is open. They signed it. | All, meet:m1 |
| filled in already | Sent the term sheet. They signed it. The data room is open. | All, meet:m1 |
| filled in already | They signed it. The data room is open. Sent the term sheet. | All, meet:m1 |
| filled in already | They signed it. Sent the term sheet. The data room is open. | All, meet:m1 |

### Sheet: Tell Punch about the San Francisco trip

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about the San Francisco trip | All, trip:sf |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, trip:sf |
| button | Hotel was too far from meetings | All, trip:sf |
| button | Too many meetings in one day | All, trip:sf |
| button | Should have reached out earlier | All, trip:sf |
| spoken label | What happened | All, trip:sf |
| placeholder | The hotel was too far from my meetings. Two meetings a day was the right pace... | All, trip:sf |
| spoken label | Speak | All, trip:sf |
| button | Check it | All, trip:sf |
| button | Close | All, trip:sf |
| filled in already | Hotel was too far from meetings. | All, trip:sf |
| filled in already | Too many meetings in one day. | All, trip:sf |
| filled in already | Should have reached out earlier. | All, trip:sf |
| dim helper line | Tap the microphone on your keyboard to speak. | All, trip:sf |
| filled in already | Hotel was too far from meetings. Too many meetings in one day. | All, trip:sf |
| filled in already | Hotel was too far from meetings. Should have reached out earlier. | All, trip:sf |
| filled in already | Too many meetings in one day. Hotel was too far from meetings. | All, trip:sf |
| filled in already | Too many meetings in one day. Should have reached out earlier. | All, trip:sf |
| filled in already | Should have reached out earlier. Hotel was too far from meetings. | All, trip:sf |
| filled in already | Should have reached out earlier. Too many meetings in one day. | All, trip:sf |
| filled in already | Hotel was too far from meetings. Too many meetings in one day. Should have reached out earlier. | All, trip:sf |
| filled in already | Hotel was too far from meetings. Should have reached out earlier. Too many meetings in one day. | All, trip:sf |
| filled in already | Too many meetings in one day. Hotel was too far from meetings. Should have reached out earlier. | All, trip:sf |
| filled in already | Too many meetings in one day. Should have reached out earlier. Hotel was too far from meetings. | All, trip:sf |
| filled in already | Should have reached out earlier. Hotel was too far from meetings. Too many meetings in one day. | All, trip:sf |
| filled in already | Should have reached out earlier. Too many meetings in one day. Hotel was too far from meetings. | All, trip:sf |

### Sheet: Tell Punch about the Wisconsin, family trip

| Kind | Words | First seen with |
|---|---|---|
| heading | Tell Punch about the Wisconsin, family trip | All, trip:wi |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, trip:wi |
| button | Hotel was too far from meetings | All, trip:wi |
| button | Too many meetings in one day | All, trip:wi |
| button | Should have reached out earlier | All, trip:wi |
| spoken label | What happened | All, trip:wi |
| placeholder | The hotel was too far from my meetings. Two meetings a day was the right pace... | All, trip:wi |
| spoken label | Speak | All, trip:wi |
| button | Check it | All, trip:wi |
| button | Close | All, trip:wi |
| filled in already | Hotel was too far from meetings. | All, trip:wi |
| filled in already | Too many meetings in one day. | All, trip:wi |
| filled in already | Should have reached out earlier. | All, trip:wi |
| dim helper line | Tap the microphone on your keyboard to speak. | All, trip:wi |
| filled in already | Hotel was too far from meetings. Too many meetings in one day. | All, trip:wi |
| filled in already | Hotel was too far from meetings. Should have reached out earlier. | All, trip:wi |
| filled in already | Too many meetings in one day. Hotel was too far from meetings. | All, trip:wi |
| filled in already | Too many meetings in one day. Should have reached out earlier. | All, trip:wi |
| filled in already | Should have reached out earlier. Hotel was too far from meetings. | All, trip:wi |
| filled in already | Should have reached out earlier. Too many meetings in one day. | All, trip:wi |
| filled in already | Hotel was too far from meetings. Too many meetings in one day. Should have reached out earlier. | All, trip:wi |
| filled in already | Hotel was too far from meetings. Should have reached out earlier. Too many meetings in one day. | All, trip:wi |
| filled in already | Too many meetings in one day. Hotel was too far from meetings. Should have reached out earlier. | All, trip:wi |
| filled in already | Too many meetings in one day. Should have reached out earlier. Hotel was too far from meetings. | All, trip:wi |
| filled in already | Should have reached out earlier. Hotel was too far from meetings. Too many meetings in one day. | All, trip:wi |
| filled in already | Should have reached out earlier. Too many meetings in one day. Hotel was too far from meetings. | All, trip:wi |

### Sheet: This looks like a call

| Kind | Words | First seen with |
|---|---|---|
| heading | This looks like a call | All, punch |
| text | Punch can run the same recap you get from Post-meeting download: summary, what each side promised, and proposed tasks for you to approve. | All, punch |
| button | Run the recap | All, punch |
| button | Just attach it | All, punch |
| button | Close | All, punch |

### Sheet: This sounds like a trip

| Kind | Words | First seen with |
|---|---|---|
| heading | This sounds like a trip | All, morning |
| text | Your reminder is saved. Punch can also start a plan: hold the dates as tentative, look up flights and hotels, and find people worth seeing while you’re there. | All, morning |
| button | Start a trip plan | All, morning |
| dim helper line | Nothing gets booked or sent without you. | All, morning |
| button | Close | All, morning |

### Sheet: Trade talks resume after a two-month pause

| Kind | Words | First seen with |
|---|---|---|
| label | The World in Brief · Today | All, morning |
| heading | Trade talks resume after a two-month pause | All, morning |
| text | Negotiators agreed on an agenda but not on tariffs. A first text is expected next month. | All, morning |
| button | Save | All, morning |
| button | Ask about this | All, morning |
| button | Close | All, morning |

### Sheet: Treehouse build

| Kind | Words | First seen with |
|---|---|---|
| label | Project | All, morning |
| heading | Treehouse build | All, morning |
| text | Design being tested for a day | All, morning |
| text | Next: freeze the design, then the build spec. | All, morning |
| dim helper line | Punch, Mo · updated today | All, morning |
| label | Chats in this project | All, morning |
| button | Design review and next round | All, morning |
| button, second line | Today | All, morning |
| button | Home rules | All, morning |
| button, second line | Dec 18 | All, morning |
| button | New chat in this project | All, morning |
| label | Decisions so far | All, morning |
| text | Five tabs stay | All, morning |
| text | Pipeline and Portfolio come in the second build | All, morning |
| button | All projects | All, morning |
| button | Close | All, morning |
| button | New chat | All, punch |

### Sheet: Usage

| Kind | Words | First seen with |
|---|---|---|
| heading | Usage | All, morning |
| dim helper line | How much of each plan is used. Made-up numbers. | All, morning |
| text | Punch | All, morning |
| dim helper line | 62% of this week · resets Monday | All, morning |
| text | Caesar | All, morning |
| text | Mo | All, morning |
| dim helper line | 18% of today’s limit | All, morning |
| text | Your Claude chats Reported by you, not read automatically | All, morning |
| button | Close | All, morning |

### Sheet: Vault review

| Kind | Words | First seen with |
|---|---|---|
| label | Project | All, morning |
| heading | Vault review | All, morning |
| text | Starts Jan 7 | All, morning |
| text | Next: review what Punch adds and where. | All, morning |
| dim helper line | Punch · not started | All, morning |
| label | Chats in this project | All, morning |
| dim helper line | None yet. | All, morning |
| button | New chat in this project | All, morning |
| button | All projects | All, morning |
| button | Close | All, morning |
| button | New chat | All, punch |
| button, second line | Today | All, punch |

### Sheet: What did Priya say?

| Kind | Words | First seen with |
|---|---|---|
| heading | What did Priya say? | All, sug |
| dim helper line | Speak or type it however it comes out. You’ll check it before it’s saved. | All, sug |
| button | Wants to meet | All, sug |
| button | Interested, not now | All, sug |
| button | Not interested | All, sug |
| spoken label | What happened | All, sug |
| placeholder | She’s in, wants to grab coffee the week of January 11 | All, sug |
| spoken label | Speak | All, sug |
| button | Check it | All, sug |
| button | Close | All, sug |
| filled in already | Wants to meet. | All, sug |
| filled in already | Interested, not now. | All, sug |
| filled in already | Not interested. | All, sug |
| dim helper line | Tap the microphone on your keyboard to speak. | All, sug |
| filled in already | Wants to meet. Interested, not now. | All, sug |
| filled in already | Wants to meet. Not interested. | All, sug |
| filled in already | Interested, not now. Wants to meet. | All, sug |
| filled in already | Interested, not now. Not interested. | All, sug |
| filled in already | Not interested. Wants to meet. | All, sug |
| filled in already | Not interested. Interested, not now. | All, sug |
| filled in already | Wants to meet. Interested, not now. Not interested. | All, sug |
| filled in already | Wants to meet. Not interested. Interested, not now. | All, sug |
| filled in already | Interested, not now. Wants to meet. Not interested. | All, sug |
| filled in already | Interested, not now. Not interested. Wants to meet. | All, sug |
| filled in already | Not interested. Wants to meet. Interested, not now. | All, sug |
| filled in already | Not interested. Interested, not now. Wants to meet. | All, sug |

### Sheet: What do you never want to own, or never sell?

| Kind | Words | First seen with |
|---|---|---|
| label | Question 5 of 6 | All, mix |
| heading | What do you never want to own, or never sell? | All, mix |
| button | Nothing comes to mind | All, mix |
| spoken label | Your answer | All, mix |
| placeholder | Or say it your way | All, mix |
| spoken label | Speak | All, mix |
| button | Next | All, mix |
| dim helper line | Your answers go to Caesar only. | All, mix |
| button | Close | All, mix |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mix |

### Sheet: What is this money for, first?

| Kind | Words | First seen with |
|---|---|---|
| label | Question 1 of 6 | All, mix |
| heading | What is this money for, first? | All, mix |
| button | Retirement | All, mix |
| button | A home | All, mix |
| button | Freedom to stop working | All, mix |
| button | Not sure yet | All, mix |
| spoken label | Your answer | All, mix |
| placeholder | Or say it your way | All, mix |
| spoken label | Speak | All, mix |
| button | Next | All, mix |
| dim helper line | Your answers go to Caesar only. | All, mix |
| button | Close | All, mix |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mix |

### Sheet: When might you need a good part of it?

| Kind | Words | First seen with |
|---|---|---|
| label | Question 2 of 6 | All, mix |
| heading | When might you need a good part of it? | All, mix |
| button | Within 3 years | All, mix |
| button | 3 to 10 years | All, mix |
| button | More than 10 years | All, mix |
| spoken label | Your answer | All, mix |
| placeholder | Or say it your way | All, mix |
| spoken label | Speak | All, mix |
| button | Next | All, mix |
| dim helper line | Your answers go to Caesar only. | All, mix |
| button | Close | All, mix |
| dim helper line | Tap the microphone on your keyboard to speak. | All, mix |

### Sheet: Why shipping costs are falling again

| Kind | Words | First seen with |
|---|---|---|
| label | The World in Brief · Today | All, All |
| heading | Why shipping costs are falling again | All, All |
| text | New vessels are arriving faster than demand is growing. | All, All |
| button | Save | All, All |
| button | Ask about this | All, All |
| button | Close | All, All |

### Sheet: Wisconsin in July: points or cash?

| Kind | Words | First seen with |
|---|---|---|
| label | Caesar · example | All, money |
| heading | Wisconsin in July: points or cash? | All, money |
| dim helper line | How a suggestion would look. Made-up numbers. | All, money |
| text | Flight $498 cash, or 38,000 miles Miles are worth about 1.3 cents each here. That’s a fair use. | All, money |
| text | Using card points instead 33,200 points Worth about 1.5 cents each here. Slightly better value than the miles. | All, money |
| text | Travel credit $120 left, ends Dec 31 It can’t wait until July. Use it on something this month. | All, money |
| text | Caesar shows the numbers and what each choice gives up. You decide and book it yourself. | All, money |
| button | Close | All, money |

### Sheet: Your notes

| Kind | Words | First seen with |
|---|---|---|
| heading | Your notes | All, morning |
| dim helper line | No notes yet. Tap Leave a note on any screen. | All, morning |
| button | Close | All, morning |

### Toasts

| Kind | Words | First seen from |
|---|---|---|
| toast | Task completed | Home |
| toast button | Undo | Home |
| toast | Removed from Prospects | Funded company page |
| toast | Added to tasks | Funded company page |
| toast | In your pipeline, at Intro call | Funded company page |
| toast | OK. Caesar won’t ask again today. | Health |
| toast | One week later: it’s back at the top | Act |
| toast | Marked as used | Money |
| toast | Decision recorded | Act |
| toast | Marked as booked | Trip page |
| toast | List approved. Nothing was ordered. | Act |
| toast | Moved to Investor call | Deal page |
| toast | Marked as stalled | Deal page |
| toast | Marked as passed and removed from the pipeline | Deal page |
| toast | Prototype reset. Notes kept. | Home |
| toast | Added to tasks. Nothing was bought. | Family or friend page |
| toast | Snoozed for a week | Home |
| toast | In the real app, Punch emails this draft to you only | Funded company page |
| toast | Draft saved in Act | Funded company page |
| toast | Tracked. Ana Reyes comes back in a week. | Funded company page |
| toast | Tracked. Devon Clarke comes back in a week. | Funded company page |
| toast | Tracked. Maya Ortiz comes back in a week. | Funded company page |
| toast | Tracked. Priya Shah comes back in a week. | Trip page |
| toast | Tracked. Jonah Kim comes back in a week. | Trip page |
| toast | Meal logged | Home |
| toast | Tap the microphone on your keyboard to speak | Chat |
| toast | Reminder set | Home |
| toast | Moved to Diligence list sent | Deal page |
| toast | Saved | News |
| toast | Added to Prospects | Prospects |
| toast | Workout logged | Act |
| toast | Moved to Closed | Deal page |
| toast | Moved to Data room review | Deal page |
| toast | Moved to Underwriting and loan docs | Deal page |
| toast | Closed | Act |
| toast | Noted as done by you | Act |
| toast | Skipped | Act |
| toast | Task added | Home |
| toast | Saved for Caesar | Investment check |
| toast | Waiting in Act | Investment check |
| toast | Meal deleted | Act |
| toast | Meal updated | Act |
| toast | Punch will use public sources | Records check |
| toast | Import would open here | Records check |
| toast | Skipped for now | Records check |
| toast | Note saved | Home |
| toast | Cancel reminder added | Act |
| toast | Keeping it | Act |
| toast | Two follow-ups added | Meeting page |
| toast | Signed up, in the prototype only | Health |
| toast | Moved to Term sheet out | Deal page |
| toast | Logged | Trip page |
| toast | Logged, and next step added | Trip page |
| toast | Back in play | Deal page |
| toast | LinkedIn is working again | Home |
| toast | Tracked. Lena Brooks comes back in a week. | Person page |
| toast | Tracked. Tess Nakamura comes back in a week. | Person page |
| toast | Task reopened | Home |
| toast | Harbor Robotics added to Prospects | Funded company page |
| toast | Mac is back | Home |
| toast | Trip plan started. It’s on your calendar as tentative | Home |
| toast | In the real app, you’d pick the dates here | Trip page |
| toast | Trip dropped | Trip page |
| toast | Logged. Moved to Term sheet out | Deal page |
| toast | Logged. Moved to Underwriting and loan docs | Deal page |
| toast | Logged. Moved to Data room review | Meeting page |
| toast | Removed from saved | News |

### In the prototype file but not reached

| Kind | Words | First seen with |
|---|---|---|
| not reached | All handled for now. | the file only |
| not reached | Already in your tasks | the file only |
| not reached | Copied. Paste it anywhere. | the file only |
| not reached | Copy all notes | the file only |
| not reached | No known way in yet. | the file only |
| not reached | Notes copied | the file only |
| not reached | Nothing here yet. | the file only |
| not reached | Nothing logged yet today. | the file only |
| not reached | Open the trip | the file only |
| not reached | Press and hold the text to copy | the file only |
| not reached | San Francisco, Tue, Jan 12 to Thu, Jan 14. Your reminder is saved too. | the file only |
| not reached | You already have this trip | the file only |
| not reached | You read this, but haven’t reached out | the file only |

<!-- read from the prototype: end -->

## Words in the modules that the prototype does not show
`test_copy.py` reads every piece of wording the Python modules hold (text that starts with a capital letter, or a piece that starts with a filled-in value) and looks for it above: as a whole line, as a whole part of a line between middle dots, or, for four words or more, as a sentence inside a line. 150 of 258 pieces are on a prototype screen word for word. The 108 below are not, and each says why. A new piece of module wording that is neither on a screen nor in this table fails the test on purpose.

Not checked: pieces that start with a small letter ("this week", "funded companies"), error messages, and the Kotlin drafts.

Reasons:
- `differs`: the prototype has a line for this and the module's words are not the same. **These 13 are the ones to settle**: the design is frozen, so either the module changes to the prototype's words or Taylor says the module's words stand. Nothing was changed here. The last column quotes the prototype's line, and the test checks that the quoted line is really in the list above.
- `not compared`: no line matches word for word, and nobody has yet looked for the prototype's nearest line. 24 of these.
- `built from parts`: the module holds a piece and the screen shows it joined to others.
- `later decision`: Taylor decided this after the prototype, or the queue asks for it.
- `no such state`: an empty, failed or unknown state the prototype never gets into.

| Module | Words in the module | Reason | What the prototype shows, or a note |
|---|---|---|---|
| `briefing_sections.py` | %d funded | built from parts | One line in the prototype: "2 funded, 3 on your portfolio" |
| `capture_route.py` | Ask | later decision | The six choices. The prototype has "Ask or tell" |
| `capture_route.py` | Note | later decision | The six choices. The prototype has "Note about someone" |
| `capture_route.py` | Post-meeting | later decision | The six choices. The prototype has "Post-meeting download" |
| `capture_route.py` | Task or reminder | later decision | Taylor’s six choices, Dec 24. The prototype’s Add sheet has "Remind me" and "Task" apart |
| `class_suggestion.py` | %d of %d workouts logged this week. | not compared |  |
| `class_suggestion.py` | %s (updated %s). | built from parts |  |
| `class_suggestion.py` | No %s logged in %d days. | later decision | In design/NOTES.md. The prototype has "you haven’t done upper body in 9 days" |
| `class_suggestion.py` | Recovery is low, so a gentle class suits today better than a hard one | not compared |  |
| `class_suggestion.py` | Recovery is low. A walk or gentle yoga would suit you better than a hard class. | differs | Recovery is low. A walk or gentle yoga would suit you better than F45. |
| `class_suggestion.py` | Something on your personal calendar is close to this time. Work isn’t connected, so check that too. | no such state | The prototype’s class is always clear of the calendar |
| `class_suggestion.py` | Your calendar could not be read, so check it yourself. | no such state | The prototype’s calendar can always be read |
| `client_cadence.py` | Investor check-in | built from parts | The prototype has it only inside longer lines |
| `client_cadence.py` | Quarterly call | built from parts | The prototype has it only inside longer lines, such as "Quarterly call is 3 weeks late" |
| `colleagues.py` | Add more by telling Punch. | differs | Add more by telling Punch, such as “Dana knows the partners at Longshore.” |
| `daily_habits.py` | Not known right now | no such state | The prototype always has the numbers |
| `daily_habits.py` | Workouts %d this week | no such state | For a week with no goal. The prototype always has a goal |
| `daily_habits.py` | Workouts %d/%d this week | differs | Habits 2/5 · Workouts 1/3 |
| `headline_check.py` | New York Times | no such state | One of Taylor’s three outlets. The prototype’s one sample headline is from the Wall Street Journal |
| `health_day.py` | As of %s %d | not compared |  |
| `health_day.py` | No sleep debt. | no such state | The prototype always shows some sleep debt |
| `health_day.py` | Not known right now | no such state | The prototype always has the numbers |
| `health_day.py` | Recent load | built from parts | The prototype shows it under a ring with its level, read here as one line: "High Recent load" |
| `health_day.py` | Recovery | built from parts | Under a ring with its number |
| `health_day.py` | Sleep | built from parts | Under a ring with its number |
| `health_day.py` | Updated %s | differs | Sample numbers, updated 7:02 AM. No wearable is connected yet. |
| `health_day.py` | Updated %s %d, %s | differs | Sample numbers, updated 7:02 AM. No wearable is connected yet. |
| `investment_plan.py` | Nothing to compare yet. No holdings are on record. | no such state | The prototype always has made-up holdings |
| `investor_page.py` | No deals on record in the last %d days. | no such state | Every investor in the prototype has a recent deal |
| `money_overview.py` | %s is %s this month | built from parts | The prototype’s example: “dining is up this month” |
| `money_overview.py` | Connect %s, read-only? You set it up yourself; nothing is connected for you. | not compared |  |
| `money_overview.py` | Each account sits in its own locked space on your Mac. A program there adds things up. Caesar’s AI model gets only a short summary, never account numbers or transactions. | differs | Caesar’s AI model gets only a short summary, such as “dining is up this month”, never account numbers or transactions. |
| `money_overview.py` | Not known right now | no such state | The prototype always has the numbers |
| `money_overview.py` | Waiting for your OK | not compared |  |
| `news_feed.py` | No stories right now. | no such state | The prototype’s News is never empty |
| `offline_states.py` | %d saved on your phone | not compared |  |
| `offline_states.py` | . %s gets it when the Mac is back | not compared |  |
| `offline_states.py` | Needs attention | later decision | The four states in the queue item. The prototype’s chat shows five steps: Sent, Received, Working on it, Answered, and "Waiting for the Mac" when offline (noted in REVIEW.md) |
| `offline_states.py` | Not updated yet | no such state | The prototype has always been updated once |
| `offline_states.py` | Offline. Last updated | differs | Mac offline since 12:06 PM. Showing saved information. New messages will wait and send once. |
| `offline_states.py` | Saved on your phone | later decision | The four states in the queue item. The prototype says "Waiting for the Mac" |
| `offline_states.py` | This needs the Mac. Try again when it’s back. | not compared |  |
| `offline_states.py` | Updated | not compared |  |
| `offline_states.py` | Updated just now | not compared |  |
| `outreach_followup.py` | Punch drafted a | built from parts | Punch drafted a LinkedIn message |
| `outreach_followup.py` | Tracked. Comes back in a week. | differs | Tracked. Ana Reyes comes back in a week. |
| `outreach_followup.py` | Waiting on %d replies | not compared |  |
| `outreach_followup.py` | Waiting on 1 reply | not compared |  |
| `outreach_followup.py` | Your | built from parts | Your LinkedIn message |
| `pipeline_move.py` | In pipeline | differs | In your pipeline |
| `pipeline_move.py` | Move %s to pipeline | not compared |  |
| `pipeline_move.py` | New deal | not compared |  |
| `pipeline_move.py` | You passed on this. Move to pipeline again? | no such state | The prototype never offers a company he passed on again |
| `portfolio_news.py` | Acquisition | not compared |  |
| `portfolio_news.py` | Lawsuit | not compared |  |
| `portfolio_news.py` | Layoffs | not compared |  |
| `portfolio_news.py` | Leadership exit | not compared |  |
| `portfolio_news.py` | Shutdown | not compared |  |
| `prospects_auto.py` | Punch added 1 company | no such state | The prototype has two: "Punch added 2 companies" |
| `search_index.py` | Search unavailable | no such state | The prototype’s search never fails |
| `search_index.py` | Some of Treehouse could not be searched just now. | no such state | The prototype’s search never fails |
| `status_pages.py` | %d missed | differs | 1 missed last night |
| `status_pages.py` | %d not delivered | no such state | Every routine in the prototype either ran or was missed |
| `status_pages.py` | %d not known right now | no such state | The prototype always knows |
| `status_pages.py` | %d not working | differs | 1 needs reconnecting |
| `status_pages.py` | . Has not worked yet | no such state | The prototype has "Not set up yet" for one that never worked |
| `status_pages.py` | . Last worked %s | built from parts | Signed out. Last worked Nov 13 |
| `status_pages.py` | All working | no such state | One connection in the prototype is always signed out |
| `status_pages.py` | Apr | built from parts | Part of a date |
| `status_pages.py` | Aug | built from parts | Part of a date |
| `status_pages.py` | Copy. Last one %s | differs | Weekly copy. Last one Friday |
| `status_pages.py` | Copy. None yet | no such state | The prototype always has a copy |
| `status_pages.py` | Dec | built from parts | Part of a date |
| `status_pages.py` | Expected %s | not compared |  |
| `status_pages.py` | Feb | built from parts | Part of a date |
| `status_pages.py` | File you download. None yet | no such state | The prototype always has a file: "File you download. Last one Dec 24" |
| `status_pages.py` | Friday | built from parts | Part of a date |
| `status_pages.py` | Jan | built from parts | Part of a date |
| `status_pages.py` | Jul | built from parts | Part of a date |
| `status_pages.py` | Jun | built from parts | Part of a date |
| `status_pages.py` | Mar | built from parts | Part of a date |
| `status_pages.py` | May | built from parts | Part of a date |
| `status_pages.py` | Missed. Expected %s | differs | Missed last night |
| `status_pages.py` | Not due yet | no such state | Every routine in the prototype has been due |
| `status_pages.py` | Not known right now | no such state | The prototype always knows |
| `status_pages.py` | Not working | not compared |  |
| `status_pages.py` | Nov | built from parts | Part of a date |
| `status_pages.py` | Oct | built from parts | Part of a date |
| `status_pages.py` | Ran %s, delivery not known | no such state | Every routine in the prototype either ran or was missed |
| `status_pages.py` | Ran %s, not delivered | no such state | Every routine in the prototype either ran or was missed |
| `status_pages.py` | Ran %s, nothing new | no such state | Every routine in the prototype either ran or was missed |
| `status_pages.py` | Saturday | built from parts | Part of a date |
| `status_pages.py` | Sep | built from parts | Part of a date |
| `status_pages.py` | Signed out | built from parts | Signed out. Last worked Nov 13 |
| `status_pages.py` | Sunday | built from parts | Part of a date |
| `status_pages.py` | Thursday | built from parts | Part of a date |
| `status_pages.py` | Tuesday | built from parts | Part of a date |
| `status_pages.py` | Wednesday | built from parts | Part of a date |
| `status_pages.py` | Working | built from parts | Working, 8:10 AM today |
| `status_pages.py` | · reported by you %s | not compared |  |
| `status_pages.py` | · resets %s | built from parts | 62% of this week · resets Monday |
| `suggestions.py` | Nothing to suggest right now. | no such state | The prototype always has suggestions |
| `trello_pipeline.py` | Move %s to %s | not compared |  |
| `trip_people.py` | No one on record there yet. | no such state | Every trip in the prototype has people to see, or is a family trip |
| `trip_plan.py` | Flights | later decision | Taylor’s usual checklist in the queue: flights, hotel, meetings set up. The prototype’s card is headed "Flight" |
| `trip_plan.py` | Meetings set up | later decision | Taylor’s usual checklist in the queue |
| `work_rhythm.py` | All clear | not compared |  |
| `work_rhythm.py` | Not known right now | no such state | The prototype always knows |
