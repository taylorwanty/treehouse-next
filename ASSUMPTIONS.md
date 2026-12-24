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

## resurface.py
- **Where it runs.** Guessed: called once per side, with Punch's reader for work and Caesar's for personal, and its `returning` list is passed straight to `home_select.select_home`. It sees ids, types and yes/no states only.
- **Item types** are made up from the prototype, not the live app: briefing, client_news, funded_company, outreach_draft, sent_message, news (work); suggestion, reading (personal). Live names unknown.
- **What returns when.** From the prototype: an unread Briefing at midday inside "Still to do"; unread client news and a read-but-not-acted funded company in the evening. Guessed: an untouched outreach draft at midday or evening inside the people card; a personal suggestion read but not acted on in the evening; general news and reading never return.
- **An unread funded company does not return by itself.** Guessed: the unread Briefing row already covers it.
- **"Returns once"** is read as: one part of one day. The caller must save the `mark` for each returned id; the item stays until that part of the day ends. The live app has nowhere to save this yet.
- **Yesterday's items lapse** from Home and live on in Act and News. Guessed; Taylor only described same-day returns.
- **Sent messages.** One count while waiting, then each returns once after seven days without a reply (Taylor's "return after a week"), in any part of the day, then goes back into the count. How a reply is detected is Punch's reader's job and is not known.
- **Limit of three** returning items at a time, from "about three a day" in the build plan; the rest are listed as `held`. Guessed.
- **Dismiss** is forever; **snooze** to a later day means the item lapses (except sent messages, which stay in the count).
