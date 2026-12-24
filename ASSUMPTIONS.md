# Assumptions

Every guess about the current app, by piece. Punch to confirm or correct each one before mounting. Nothing here has been checked against 2.4.36 to 2.4.40.

## home_select.py
- **Where it runs.** Guessed: in the display layer that already assembles Home, not inside Punch or Caesar. It sees card kinds, sides and ids only, never card contents. If Home is assembled per agent today, call it once per side with `scope='work'` or `scope='personal'`.
- **Time bands.** The prototype has three (morning, midday, evening); the Dec 18 Home rules had four. Guessed hours: morning 05:00 to 10:00, midday 10:00 to 17:00, evening from 17:00, and 22:00 to 05:00 treated as evening. Taylor never confirmed the hours.
- **Card kinds and order** are copied from the prototype's Home, not from the live app: briefing, tasks, today, deals, people, reading, habits, next, nudge, recap, tomorrow, needs_booking. The live card names are unknown.
- **Deals card** shows only in Work scope; in All scope the prototype shows deals as one line inside the tasks card.
- **Headline in the morning.** The prototype shows the strip from midday only. The design review says it must not repeat above a Briefing that leads with the same story, so a different story is allowed in the morning, placed under the Briefing. Taylor to confirm.
- **What gives way.** When a headline or a returning card would make seven, the lowest card in the order is dropped (usually habits). Guessed; the review only says a returning item "replaces something".
- **Returning items in the morning** have no reserved place and sit last, so they are the first to give way.
- **Times** are text like `2026-01-05T11:30` in phone local time, compared as text.
