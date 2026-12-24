# Notes on the prototype

`prototype.html` is the design source and is left as Taylor last saw it, except for the lighter green he chose on Dec 24 (below). Where a later decision differs from what the prototype shows, it is listed here, and the modules follow the decision.

## Taylor's four answers, Dec 24, 08:56 PT (as recorded in `BUILD_QUEUE.md`)
| Decision | What the prototype shows | What the modules now do |
|---|---|---|
| "Looks open" stops 30 minutes before a personal event | Tuesday: "11:00 AM to 5:00 PM" before a 5:30 PM class (already matches). Sunday: "until 5:00 PM" before a 5:00 PM dinner | `calendar_week.py`: Tuesday 11:00 AM to 5:00 PM; **Sunday until 4:30 PM**. The prototype's Sunday line is now out of date |
| Points and miles show the balance only, until Taylor gives Caesar a rate | "About $1,260 toward travel" beside a balance | `points_perks.py`: no dollar value. **The prototype's "About $1,260" line is out of date** until he gives a rate |
| A closed deal: Punch proposes moving it to Portfolio, Taylor confirms | "Closed. Ready to move to Portfolio" | `deal_stage.propose_portfolio()` returns that proposal with the same words; nothing moves until he confirms |
| The "+" sheet has six choices: Task or reminder, Note, Post-meeting, Meal, Workout, Ask | More choices, with "Remind me" and "Task" apart and a company or person entry | `capture_route.py`: the six, in that order. **"Company or person" is found through search**, which is not built here |

## Already noted in `REVIEW.md`
- The prototype's chat shows five delivery steps; four states are built (`offline_states.py`).
- The prototype's quick-add word lists include made-up company words; the module takes known names from the phone instead.
- Flight and hotel prices with links out are not built.

## Lighter green (Taylor, Dec 24, about 10:00 PT)
Taylor compared the two and chose the lighter one. Only the green backgrounds changed, each one step lighter. Text, accents, layout and behavior are the same. `prototype.html` now carries these values.

| Used for | Was | Now |
|---|---|---|
| Behind the phone, top strip | `#0a1813` | `#10241c` |
| Page background; dark text on light buttons | `#10251e` | `#17342a` |
| Rows, bars and wells inside cards | `#17332a` | `#1f4236` |
| Cards | `#254236` | `#2e5142` |
| Divider lines and borders | `#3a5a4b` | `#476b59` |

For Punch: the Kotlin drafts take their colors from the app's own theme, so nothing under `android/` changes. Matching the real app to these values is a theme change on the Mac. It has been seen only in the prototype, on the Home screen, not on the Pixel.

## Class suggestion (`class_suggestion.py`, Dec 24)
The queue says "View class" only and never book. Where that differs from the prototype, the module follows the queue.

| What the prototype shows | What the module does |
|---|---|
| "View class" opens a sheet with "Confirm this class"; confirming signs him up (in the prototype only) and adds a prep task | The sheet shows the class and the calendar line. **No confirm button and no prep task**: signing up is his own step outside Treehouse |
| On a low day the button reads "See yoga times" | The button always reads "View class" and opens the one gentle class that fits; with none, only the "take it easy" line shows |
| "you haven’t done upper body in 9 days" | "No upper body logged in 9 days." |

## News and the headline (`news_feed.py`, Dec 24)
| What the prototype shows | What the module does |
|---|---|
| Home's headline strip says "It moves to News once you have" read it. The prototype's News list also shows the headline at midday and in the evening before it is read | `news_feed.py` follows the words on the strip and the queue item: **a headline is in News only once read, or once its time on Home has ended**. It is never in both places. For Taylor to say if he wants it in both |
| Filter chips in the order the sample stories happen to be written, with Portfolio moved to second | Portfolio second, then the other kinds by their newest story. The prototype has no times to order by |
| Saved lists saved stories from the same list All shows | The same. A saved routine story at a colleague's company is therefore not under Saved; raised under "Later ideas" in `BUILD_QUEUE.md` |
