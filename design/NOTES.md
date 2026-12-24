# Notes on the prototype

`prototype.html` is the design source and is left as Taylor last saw it. Where a later decision differs from what the prototype shows, it is listed here, and the modules follow the decision.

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
