# Pixel check

The test for "looks like the prototype". For Taylor, on his Pixel, with the real app next to the reference pictures in `design/screens/`.

Nothing here has been checked yet. Every box is empty on purpose: only Taylor ticks one, and only after seeing that screen on his Pixel. A screen with every box ticked has been **seen on the Pixel**; until then it is at most "written and logic-tested".

## How to use this
1. Open the picture named under the screen's heading. Put it beside the phone, or flip between the two.
2. Go to the same screen in the app. "How to get there" says where to tap.
3. Tick a line only if it matches. The pictures use made-up data, so names, numbers and dates on your phone will be your own: check the **layout, order, words on buttons and headings, and colours**, not the made-up names.
4. Anything that does not match: tell Punch the screen number and the line.

The pictures are 412 wide, the size of a Pixel screen in portrait. Each one starts at the top of its screen and runs as far as the picture is tall; scroll the app to follow it down.

## On every screen
Check these once, on Home, then only where something looks off.
- [ ] The page is dark green and cards are a lighter green with rounded corners. No white or grey backgrounds anywhere.
- [ ] Main text is a warm off-white. Helper lines under it are a paler grey-green and smaller.
- [ ] Top left: one pill holding "All", "Work" and "Personal". The chosen one is filled: sage for All, blue for Work, purple for Personal.
- [ ] Top right: three round buttons in this order: search, plus, person.
- [ ] Bottom: five tabs in this order: Home, Intelligence, News, Act, Chat. The current one is gold with a darker pill behind its icon.
- [ ] Work labels are blue and personal labels are purple, wherever a label names a side.
- [ ] Anything that needs you is gold. Anything late or overdue is a soft red. Nothing else uses those two colours.
- [ ] Buttons you can press are green: filled green with dark text for the main one, an outline or plain green text for the rest.
- [ ] Every sheet that slides up has "Close" in green at its bottom right.
- [ ] Nothing is cut off at the edges, and no button is too small to hit with a thumb.

## Not in the app on purpose
These are in the pictures and should **not** be on your phone. Do not count them as misses.
- The top strip "Prototype. All data is made up." with "Leave a note".
- The dashed "Morning / Midday / Evening" preview bar on Home. The app picks the time of day by the clock.
- Dashed "Preview:" buttons ("Preview: a low-recovery day", "Preview: one week later").
- In the status menu: "See what happens when the Mac goes offline", "Your notes" and "Reset the prototype".
- Lines that say the numbers are samples: "Made-up numbers.", "Sample statuses.", "Made-up prices. Real ones would show when they were checked.", "Made-up holdings."

## Different from the pictures on purpose
Decisions made after the pictures were taken. The app follows the decision. See `design/NOTES.md`.
- **The "+" sheet (11)** has six choices, not eight: Task or reminder, Note, Post-meeting, Meal, Workout, Ask. "Company or person" is found through search.
- **Points and miles (37)** show the balance only. No "About $1,260 toward travel" until you give Caesar a rate.
- **This week (32), Sunday:** "Looks open" stops 30 minutes before a personal event, so 4:30 PM, not 5:00 PM.
- **Trip page (33):** the flight and hotel options and their prices are not built. "Open Delta" and "Open Marriott" are there (your answer, Dec 25): each opens that site's front page and nothing else. Nothing books.
- **Class suggestion (02, 35, 39):** the button always reads "View class" and never signs you up. The line about upper body is worded "No upper body logged in 9 days."
- **Heads-up note (06):** no "Send to my work email" button unless you ask for one. You copy the note and send it yourself.
- **News:** a headline is in News only once you have read it or its time on Home has ended, never in both places.

## 01. Home, morning
Picture: `design/screens/01-home-morning.png`
How to get there: open the app before mid-morning with the switch on All.
- [ ] The date in small grey-green letters, then "Good morning" in large bold letters.
- [ ] First card is "Briefing", with a one-line count at its right and an arrow.
- [ ] Under it, up to two funded companies, each with its round and who led it, and an "In Prospects" tag or an "Add" button at the right.
- [ ] The Briefing card ends with a "Portfolio news" row.
- [ ] Second card is "Today’s plan": up to three tasks, each with a square tick box at the left and its due line under the name. An overdue line is soft red.
- [ ] The last row of that card says how many deals and clients need you, with an arrow.
- [ ] Third card is "Today" with a green "Calendar" at its right: each meeting has its time above its name, and who it is with under it.
- [ ] Under the meetings, a grey line saying when work meetings were last copied.
- [ ] Fourth card is "Reach out today" with a green "Review all".
- [ ] No more than six cards in all.

## 02. Home, midday with headline
Picture: `design/screens/02-home-midday-with-headline.png`
How to get there: open the app around midday on a day with a confirmed headline you have not read.
- [ ] The heading reads "This afternoon".
- [ ] The headline is the first card and the only one with a thin gold outline.
- [ ] Its top line is gold and says who confirmed it and when. Under the headline: "Tap to read. It moves to News once you have."
- [ ] Next card is "Next", with only the meetings still to come.
- [ ] A card from Caesar, labelled "Caesar" in purple, with a filled "View class" and an outlined "Not today".
- [ ] A card "Just out of a meeting?" with "Talk it through while it’s fresh" and an outlined "Record" at the right.
- [ ] The tasks card is now headed "Still to do", and ends with a "Morning Briefing" row in gold if you have not read it.
- [ ] The people card is now headed "Follow-ups".

## 03. Home, evening
Picture: `design/screens/03-home-evening.png`
How to get there: open the app in the evening.
- [ ] The heading reads "Wrap up the day".
- [ ] A "Today" card lists anything you saw but did not act on, each with a gold line saying why, then one line that counts the day (tasks, messages, habits, meals).
- [ ] A "Set up tomorrow" card with an outlined "Plan it" at its right and "Pick up to three things. They lead your morning."
- [ ] An "Investment read" card, ending with "Caesar’s take and ideas".
- [ ] "Follow-ups", then "Needs booking" with a green "Calendar".
- [ ] In "Needs booking", a trip missing a flight or hotel says so in gold.

## 04. Morning Briefing
Picture: `design/screens/04-morning-briefing.png`
How to get there: tap "Briefing" on Home.
- [ ] It slides up as a sheet over Home, which dims behind it.
- [ ] The date in blue, then "Morning Briefing" in bold.
- [ ] Three groups in this order, each under a small sage label: "Funded companies", "Your portfolio", "Other stories". A group with nothing in it is not shown.
- [ ] A funded company shows its round and who led it, with "In Prospects" or "Add" at the right.
- [ ] A story shows its headline, its source under it, and an arrow.
- [ ] No lines between the rows, and "Close" at the bottom right.
- [ ] Back on Home, the Briefing card now says "Read".

## 05. Story on a colleague company
Picture: `design/screens/05-story-on-a-colleague-company.png`
How to get there: in the Briefing or News, tap a story about a company a colleague manages.
- [ ] The source and "Today" in blue, then the headline in bold, then a short summary.
- [ ] A grey line starting "Why it matters:".
- [ ] An outlined box with the company and "Managed by" its manager, with an arrow.
- [ ] One wide filled green button: "Give" the manager’s first name "a heads-up".
- [ ] Under it two equal buttons side by side: "Save" and "Ask about this".
- [ ] "Close" at the bottom right.

## 06. Heads-up note
Picture: `design/screens/06-heads-up-note.png`
How to get there: on that story, tap the heads-up button.
- [ ] The heading is "Note to" and the colleague’s full name.
- [ ] A box with a drafted note you can edit, starting "Hi" and their first name.
- [ ] A "Copy" button.
- [ ] A grey line: "Nothing goes to" their first name "from here. You send it yourself."
- [ ] Nothing was sent to anyone by opening or copying it.

## 07. Funded company, best way in
Picture: `design/screens/07-funded-company-best-way-in.png`
How to get there: tap a funded company in the Briefing or in Prospects.
- [ ] "‹ Back" in green at the top left.
- [ ] The place and field in blue, the company name in large bold letters, one line about what it does.
- [ ] A sage tag saying it was added to Prospects, with "Remove" beside it.
- [ ] Outlined buttons: "Draft outreach", "Add to tasks", "Move to pipeline".
- [ ] A "Best way in" card. Each way has a small "Confirmed" tag, one sentence, where that is known from, and its own buttons.
- [ ] A way that is only possible, not confirmed, is marked as such and never looks the same as a confirmed one.
- [ ] A card with the round, when it was announced, and its investors, each opening its own page.
- [ ] A "What we already know" card ending with the date your records were last updated.

## 08. Meeting page
Picture: `design/screens/08-meeting-page.png`
How to get there: tap a meeting on Home or in the calendar.
- [ ] The day and time in blue, the meeting name in large bold letters, who it is with under it.
- [ ] A filled "Record recap" and an outlined "Open company".
- [ ] Cards in this order: "Goal", "Still open from last time", "Bring up", "Worth mentioning", "What you’ve touched on". A card with nothing in it is not shown.
- [ ] "Bring up" rows have round tick circles.
- [ ] "Worth mentioning" is a question in quotation marks with its source and date under it.
- [ ] An outlined "Tell Punch something" at the end.

## 09. Client with two open items
Picture: `design/screens/09-client-with-two-open-items.png`
How to get there: open a client that has more than one thing open.
- [ ] "Client since" and the year in blue, then the client’s name.
- [ ] First card: "Your move" in gold, the one thing to do in bold, when it started, then a filled "Tell Punch what happened" and an outlined "Record a call".
- [ ] "Also open with this client" lists the other item, with its stage and next step.
- [ ] "Keeping in touch" says when the last call was and when the next is due, for the client and for their investor.
- [ ] "In the news" and "What you’ve touched on" follow.

## 10. Deal page
Picture: `design/screens/10-deal-page.png`
How to get there: tap a deal in Pipeline or on Home.
- [ ] A blue line saying what kind of deal it is, then its name.
- [ ] "Your move" in gold with the next step in bold, a filled "Tell Punch what happened", and an outlined button to move it to the next stage, which names that stage.
- [ ] A "Stage" card listing all seven stages top to bottom, with the current one in bold and marked "now".
- [ ] "What you’ve touched on", then "People".
- [ ] At the very bottom, two plain green choices: "Mark as stalled" and "We passed".
- [ ] Moving a stage or passing asks you first. Nothing moves by itself.

## 11. Add sheet
Picture: `design/screens/11-add-sheet.png`
How to get there: tap the plus at the top right.
- [ ] The heading is "Add".
- [ ] Under it, in sage: "Either one. Treehouse picks, you can switch." With the switch on Work it reads "Goes to Punch", and on Personal "Goes to Caesar".
- [ ] Six choices, in this order: Task or reminder, Note, Post-meeting, Meal, Workout, Ask. (The picture shows the older eight.)
- [ ] Each choice has a short grey line under it and an arrow at the right.
- [ ] With the switch on Work, Meal and Workout are gone. On Personal, Post-meeting is gone.
- [ ] "Close" at the bottom right.

## 12. Search
Picture: `design/screens/12-search.png`
How to get there: tap the magnifying glass at the top right.
- [ ] The heading is "Search", over one box that says "Companies, people, stories" until you type.
- [ ] The keyboard opens straight away.
- [ ] Results appear under the box as you type: a name in bold, a short grey line under it, an arrow.
- [ ] With nothing found it says "No matches."
- [ ] With the switch on Work, no personal result shows, and the reverse.

## 13. Status menu
Picture: `design/screens/13-status-menu.png`
How to get there: tap the person at the top right.
- [ ] The heading is "Status".
- [ ] "Mac" with a line saying it is connected and when that was checked. When it is offline the line turns gold and says since when.
- [ ] "Punch and Caesar" with "Online", or "Can’t be reached".
- [ ] Four rows with arrows, in this order: Projects, Routines, Usage, Connections. Each has a one-line summary under it.
- [ ] "Close" at the bottom right.

## 14. Projects
Picture: `design/screens/14-projects.png`
How to get there: Status, then Projects.
- [ ] The heading is "Projects", over "Where each one stands. Open one to pick it back up."
- [ ] Each project is a name in bold with where it stands under it, and an arrow.
- [ ] "Waiting on you" is in gold. Everything else is grey-green.

## 15. Project page
Picture: `design/screens/15-project-page.png`
How to get there: tap a project.
- [ ] "Project" in blue, then its name in bold.
- [ ] Where it stands, then a line starting "Next:", then who is on it and when it was updated, in grey.
- [ ] "Chats in this project" in sage, then each chat with its date and an arrow.
- [ ] One wide filled green button: "New chat in this project".
- [ ] "Decisions so far" in sage, then each decision on its own line.
- [ ] The last row has "All projects" at the left and "Close" at the right.

## 16. Project chat
Picture: `design/screens/16-project-chat.png`
How to get there: tap a chat on a project page.
- [ ] The project’s name in green at the top left, with a small arrow, takes you back to it.
- [ ] "Project chat with" the agent’s name in blue, then the chat’s title in large bold letters.
- [ ] The first message starts "Where we left off:" and gives the project’s status and next step.
- [ ] The box at the bottom says "Message Punch in this project", with a plus at its left and a microphone and a round green arrow at its right.
- [ ] The Chat tab is the gold one.

## 17. Routines
Picture: `design/screens/17-routines.png`
How to get there: Status, then Routines.
- [ ] The heading is "Routines", over "What runs by itself, and whether it ran. View only."
- [ ] Each routine is a name in bold with its schedule under it, and what happened at the far right.
- [ ] A routine that was missed says so in gold. One that ran is grey-green.
- [ ] There is nothing to tap on a row: no run, pause or edit.

## 18. Usage
Picture: `design/screens/18-usage.png`
How to get there: Status, then Usage.
- [ ] The heading is "Usage", over "How much of each plan is used."
- [ ] A thin line above each plan, then its name in bold, then a grey line with the percent and when it resets.
- [ ] A green bar under each plan that has a number, filled to that percent.
- [ ] "Your Claude chats" has no bar and says "Reported by you, not read automatically".

## 19. Connections
Picture: `design/screens/19-connections.png`
How to get there: Status, then Connections.
- [ ] The heading is "Connections".
- [ ] Each connection is a name in bold with its state under it.
- [ ] One that needs you is in gold and has an outlined "Reconnect" at the right. No other row has a button.
- [ ] "Reconnect" opens a sheet telling you to sign in yourself on the Mac. It never asks for a password on the phone.

## 20. Chat, all
Picture: `design/screens/20-chat-all.png`
How to get there: the Chat tab with the switch on All.
- [ ] The date, then "Ask Treehouse" in large bold letters.
- [ ] Under it: "Just ask. It goes to the right agent, and you can switch it before it sends."
- [ ] A few example questions, each in its own rounded card.
- [ ] At the bottom, one long pill: a plus, the words "Ask Treehouse", a microphone, and a round green button with an up arrow.
- [ ] With the switch on Work the box says "Ask Punch", and on Personal "Ask Caesar".

## 21. Chat, add to chat
Picture: `design/screens/21-chat-add-to-chat.png`
How to get there: tap the plus in the chat box with the switch on All.
- [ ] The heading is "Add to chat".
- [ ] Under it: "Is this work or personal? It only goes to that agent."
- [ ] Two equal buttons side by side: "Work, to Punch" and "Personal, to Caesar".
- [ ] With the switch on Work or Personal it does not ask.

## 22. News, all
Picture: `design/screens/22-news-all.png`
How to get there: the News tab.
- [ ] The date, then "News" in large bold letters.
- [ ] A row of rounded chips you can slide sideways, starting "All" then "Portfolio". The chosen chip is filled sage.
- [ ] Each story is its own card: its kind at the top left (blue for work, purple for personal), "New" or "Read" at the top right, the headline in bold, two grey lines of summary.
- [ ] A story about one of your companies says "Portfolio · yours".
- [ ] A saved story says "Saved" in gold beside "New" or "Read".

## 23. News, portfolio
Picture: `design/screens/23-news-portfolio.png`
How to get there: News, then the "Portfolio" chip, or "Portfolio news" on Home.
- [ ] "Your companies" in blue, then every story on your own companies.
- [ ] "Big changes at colleagues’ companies" in blue, then only the big ones, each naming whose company it is.
- [ ] One outlined button to show routine news on colleagues’ companies, with a count.
- [ ] A grey line at the end saying where these come from and when they were last checked.

## 24. Intelligence
Picture: `design/screens/24-intelligence.png`
How to get there: the Intelligence tab.
- [ ] The date, then "Intelligence" in large bold letters.
- [ ] One card labelled "Work" in blue and one labelled "Personal" in purple.
- [ ] Each row: a grey line with the section and how fresh it is, then one bold line that says what is new, then an arrow.
- [ ] A row that is not fully checked says so in gold.
- [ ] With the switch on Work the Personal card is gone, and the reverse.

## 25. Pipeline
Picture: `design/screens/25-pipeline.png`
How to get there: Intelligence, then "Pipeline and portfolio".
- [ ] Two halves of one bar: "Pipeline" and "Portfolio", each with its count. The chosen half is filled sage.
- [ ] "Where everything is": seven small boxes in a row, one per stage, each with a number over a short name.
- [ ] "Your move": each deal has its name, the next step in gold, its stage and a date in grey, and a bar of seven pieces.
- [ ] In that bar, stages already passed are blue, the current one is gold, the rest are dark.
- [ ] "Waiting on them" follows, with the reason in grey, not gold.

## 26. Portfolio
Picture: `design/screens/26-portfolio.png`
How to get there: Pipeline and portfolio, then "Portfolio".
- [ ] "Your move" lists clients that need something, with the reason in gold and the last call under it.
- [ ] "All caught up" lists the rest.
- [ ] A grey line: "Quarterly calls and investor check-ins come up by themselves when they’re due."
- [ ] "Colleagues’ companies" in blue, then one card per colleague: their name and office, then their companies.
- [ ] A grey line at the end: "From the firm’s portfolio list. You only hear about big changes at these."

## 27. Colleague company
Picture: `design/screens/27-colleague-company.png`
How to get there: tap a colleague’s company.
- [ ] First card says "Not your client" in grey and "Managed by" the colleague in bold, with a row to open that colleague.
- [ ] "In the news", then "Investor".
- [ ] A grey line at the end: "From the firm’s portfolio list."
- [ ] There is no "Your move", no stage, and no button to record a call: it is not yours.

## 28. Colleague page
Picture: `design/screens/28-colleague-page.png`
How to get there: tap a colleague.
- [ ] "Colleague" and their office in blue, then their name.
- [ ] A filled "Draft a note" and an outlined "Tell Punch something".
- [ ] Cards in this order: their companies, the investors they know, "Your notes".
- [ ] Under the investors, a grey line on how to add more by telling Punch.

## 29. Investor page
Picture: `design/screens/29-investor-page.png`
How to get there: tap an investor.
- [ ] "Investor" in blue, then its name, one line about what it backs, and a grey line on what it has done lately.
- [ ] Cards in this order: "Who you know there", "In our portfolio", "Colleagues who know them", "Recent deals".
- [ ] In "In our portfolio", a company of yours says "Yours"; a colleague’s names the colleague and office.

## 30. Prospects
Picture: `design/screens/30-prospects.png`
How to get there: Intelligence, then "Prospects".
- [ ] Two halves of one bar: "Prospects" and "All fundings".
- [ ] Each company: its name in bold, then who added it and when, and its round.
- [ ] A grey line under the card: "Punch adds West Coast companies from pre-seed to Series D by himself. You can remove any of them."

## 31. Calendar, today and next
Picture: `design/screens/31-calendar-today-and-next.png`
How to get there: "Calendar" on Home, or Intelligence then "Calendar and trips".
- [ ] The heading label is purple. Two halves of one bar: "Today and next" and "This week".
- [ ] "Next": meetings with a time above the name; other events with "Work" in blue or "Personal" in purple at the right.
- [ ] "Trips": each with its dates, and what is not booked yet in gold.
- [ ] "Where this comes from" says the personal calendar is live and read-only, and says in gold when the work copy was last made.

## 32. Calendar, this week
Picture: `design/screens/32-calendar-this-week.png`
How to get there: Calendar, then "This week".
- [ ] One card per day, seven in a row, today first and marked "Today".
- [ ] Each event has its time above its name, and "Work" in blue or "Personal" in purple at the right.
- [ ] A day with nothing says "Nothing on the calendar."
- [ ] Most days end with a grey "Looks open" line giving the free times.
- [ ] Before a personal event, "Looks open" stops 30 minutes early.

## 33. Trip page
Picture: `design/screens/33-trip-page.png`
How to get there: tap a trip.
- [ ] The dates in blue, the place in large bold letters, a grey line saying where the trip came from and who is helping.
- [ ] "Flight" and "Hotel" cards, each saying "Not booked" in gold at the right until you say you booked it.
- [ ] On each card not yet booked: a filled green "Open Delta" or "Open Marriott", then an outlined "I booked it". No options and no prices.
- [ ] Tapping "Open Delta" or "Open Marriott" opens that site's front page in the browser. Nothing is filled in for you and nothing is booked.
- [ ] "People to see": open times in grey, then each person with an outlined "Draft" at the right.
- [ ] "After the trip" explains the debrief.

## 34. Family and friends
Picture: `design/screens/34-family-and-friends.png`
How to get there: Intelligence, then "Family and friends".
- [ ] The heading label is purple.
- [ ] "Coming up": each person or trip with its date, and saved gift ideas counted under it.
- [ ] "Keep in touch": each person with when you last called.
- [ ] A grey line at the end: "Only Caesar sees this. Add notes whenever something comes up, and he brings them back at the right time."
- [ ] With the switch on Work this screen cannot be reached.

## 35. Health
Picture: `design/screens/35-health.png`
How to get there: Intelligence, then "Health".
- [ ] Three parts of one bar: "Today", "Training", "Food".
- [ ] Three rings side by side: Sleep in blue, Recovery in green, Recent load in gold, each with its figure inside and its name under it.
- [ ] One plain line about last night’s sleep, then a grey line saying where the numbers come from and when.
- [ ] Caesar’s class card, as on Home.
- [ ] "Recovery this week": seven points joined by a line, each with its number above and the day’s letter under.
- [ ] "Compared with your usual": each row has today’s figure, "usually" and the usual figure under it, and a small sage tag.
- [ ] "Tonight", then "Quick check-in".

## 36. Investment check
Picture: `design/screens/36-investment-check.png`
How to get there: Intelligence, then "Investment check".
- [ ] The heading label is purple and says "Later idea".
- [ ] A gold line under the heading saying the real version waits for read-only account access.
- [ ] With no plan yet: a card "You don’t have a plan yet" with a filled "Answer Caesar’s questions", and the line "No comparison is shown until you have your own plan."
- [ ] Two lists: what is new on the list that you do not own, and what you own that left the list, with "Leaving a list isn’t a reason to sell by itself."
- [ ] There is no button anywhere that buys, sells or trades.

## 37. Money, points and perks
Picture: `design/screens/37-money-points-and-perks.png`
How to get there: Intelligence, then "Money".
- [ ] A gold line under the heading: "A later idea. Every connection would be read-only and need your OK."
- [ ] "Points and perks" with a gold count of how many end soon at the right.
- [ ] "Use before they’re gone": each perk with its card and period, a line on what is left and when it ends (gold when it is close), and an outlined "I used it".
- [ ] "Balances": each program with its number in bold at the right. No dollar value beside points.
- [ ] "Everything together" shows one large figure only when every account is connected. With a part missing there is no total.

## 38. Act, commitments
Picture: `design/screens/38-act-commitments.png`
How to get there: the Act tab.
- [ ] The date, then "Act", then three parts of one bar: "Commitments", "Suggested", "Daily".
- [ ] "Tasks" with square tick boxes, an overdue one in soft red.
- [ ] "Deals and clients, your move" with a green "See all": each row has the name, the next step in gold, and a grey line.
- [ ] "Grocery list" as one row with a count.
- [ ] "Needs your decision": a question in bold, a grey reason, and two outlined buttons.

## 39. Act, suggested
Picture: `design/screens/39-act-suggested.png`
How to get there: Act, then "Suggested".
- [ ] "Drafts ready" first.
- [ ] Then follow-ups to review, with a count in the heading and the date your contacts were last updated at the right.
- [ ] "Waiting for a reply": when you sent it and when it comes back.
- [ ] Caesar’s class card, then "Ideas from Caesar", each with a small grey kind above its bold line.
- [ ] A grey line at the end: "Caesar stops at three suggestions a day."
- [ ] Nothing here sends a message. A draft opens for you to send yourself.

## 40. Act, daily
Picture: `design/screens/40-act-daily.png`
How to get there: Act, then "Daily".
- [ ] "Work rhythm" with "Tracked for you from what you do. Nothing to tick off." Four rows with round marks that fill by themselves.
- [ ] "Habits": five habits with round tick circles, "Done" or "Today" at the right, then "Workouts" with this week’s count and an outlined "Log".
- [ ] A done habit has a filled green circle with a dark tick.
- [ ] "Meals" with an outlined "Log meal" at its right; each meal has its estimate under it and a green "Edit".
- [ ] With the switch on Work, Habits and Meals are gone. On Personal, Work rhythm is gone.

## 41. Home, work only
Picture: `design/screens/41-home-work-only.png`
How to get there: Home with the switch on Work.
- [ ] "Work" in the switch is filled blue.
- [ ] No personal task, no personal event, no Caesar card, no reading, no habits.
- [ ] A "Deals and clients" card appears, with a green "See all" and its count. It is not on Home under All.
- [ ] The tasks card has no "deals and clients need you" row.
- [ ] The people card shows up to three.

## 42. Home, personal only
Picture: `design/screens/42-home-personal-only.png`
How to get there: Home with the switch on Personal.
- [ ] "Personal" in the switch is filled purple.
- [ ] No Briefing, no work task, no work meeting, no deals, no follow-ups.
- [ ] "Morning reading" with each story’s source under it.
- [ ] The last card: habits and workouts counted in one bold line with an arrow, a green bar under it, then meals logged with the last one named and an outlined "Log meal".

## 43. Offline banner
Picture: `design/screens/43-offline-banner.png`
How to get there: happens by itself when the Mac cannot be reached. Do not turn the Mac off to test it.
- [ ] A brown band under the top bar with pale gold words: "Mac offline since" a time, then "Showing saved information. New messages will wait and send once."
- [ ] Everything under it still shows what was saved, pushed down by the band.
- [ ] A message written while offline waits and goes once, not twice, when the Mac is back.
- [ ] The band goes away by itself when the Mac is back.
