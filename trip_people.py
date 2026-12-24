"""Unmounted Punch helper. People worth seeing on a work trip.

Work side only: never call this from a Caesar route. It reads nothing itself;
the trip, the contacts, the Prospects list, the colleagues and the outreach
records come from Punch's readers. It writes no message, sends nothing, books
nothing and saves nothing: every row is an offer that waits for Taylor.

Rules (prototype trip page, "People to see"; design review, Dec 24):
- Three kinds of people are worth seeing in the trip's city:
  a prospect (someone at a company in Prospects), a contact he has not seen in
  months, and a colleague in that office.
- A place or a date that is not on record is never guessed: that person is
  left out, and the reply counts how many were left out and why.
- A prospect or a quiet contact offers "Draft". Punch drafts; Taylor sends.
  Someone he has already written to, or who has a draft waiting, is still
  listed but offers no second draft.
- A colleague offers only a heads-up, and that one is Taylor's own step.
- Only the city and the dates of a work trip may cross to Caesar (so the
  personal calendar can show he is away). `for_caesar()` returns exactly
  those and nothing else: no names, no companies, not even the trip's id.
"""
import re
from datetime import date

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

QUIET_DAYS = 90  # "not seen in months"; guessed
MAX_PEOPLE = 5  # prospects and contacts shown; guessed (the prototype shows three)
KINDS = ('prospect', 'quiet_contact', 'colleague')
OPEN_STATES = ('idea', 'planned')  # the same two as trip_plan.OPEN_STATES
LEFT_OUT = ('no_city', 'no_date', 'seen_lately')
CROSSES = ('place', 'start', 'end', 'week_of')  # all that Caesar may be given
NOTE = 'Nothing is booked or sent. Each step waits for you.'
NOBODY = 'No one on record there yet.'


def _day(value):
    if not isinstance(value, str):
        raise ValueError('a date is needed')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _place(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('a trip needs a place')
    return ' '.join(value.split()).casefold()


def _city(value):
    """The comparable form of a person's city, or None when it is not on record."""
    if not isinstance(value, str) or not value.strip():
        return None
    return ' '.join(value.split()).casefold()


def _office_city(office):
    """'Seattle office' -> 'seattle'. An office with no name is no city."""
    city = _city(office)
    if city is None:
        return None
    if city.endswith(' office'):
        city = city[:-len(' office')].strip()
    return city or None


def _work(row):
    if row.get('side', 'work') != 'work':
        raise ValueError('work records only')
    return row


def _trip(trip):
    """A work trip that is still ahead. Returns (place key, place as shown, first day or None)."""
    if trip.get('side') != 'work':
        raise ValueError('work trips only')
    if trip.get('status') not in OPEN_STATES:
        raise ValueError('the trip is over or cancelled')
    key = _place(trip.get('place'))
    start, end, week = trip.get('start'), trip.get('end'), trip.get('week_of')
    if start is not None:
        start = _day(start)
        if end is not None and _day(end) < start:
            raise ValueError('a trip cannot end before it starts')
    elif end is not None:
        raise ValueError('an end date needs a start date')
    elif week is not None:
        _day(week)
    return key, ' '.join(trip['place'].split()), start or week


def _outreach(read_outreach):
    """{person id: {'state': 'draft'|'sent', 'sent_on'}}. A sent message outranks a draft;
    replied and closed messages are finished and say nothing here."""
    live = {}
    for r in read_outreach():
        if r.get('side') != 'work':
            raise ValueError('work records only')
        state = r.get('state')
        if state not in ('draft', 'sent', 'replied', 'closed'):
            raise ValueError('unknown state')
        if not r.get('person'):
            raise ValueError('a message needs a person')
        if state == 'sent':
            sent_on = _day(r['sent_on'])
            have = live.get(r['person'])
            if have is None or have['state'] == 'draft' or have['sent_on'] < sent_on:
                live[r['person']] = dict(state='sent', sent_on=sent_on)
        elif state == 'draft' and r['person'] not in live:
            live[r['person']] = dict(state='draft', sent_on=None)
    return live


def people_to_see(*, authorize, read_contacts, read_prospects, read_colleagues, read_outreach, trip, today):
    """trip: {'id', 'side': 'work', 'place', 'status': 'idea'|'planned', 'start', 'end', 'week_of'}
    read_contacts() -> [{'id', 'name', 'city', 'company_id' or None, 'role': text or None,
                         'last_contact': date or None, 'source'}]            Taylor's work contacts
    read_prospects() -> [{'company_id', 'added_by', 'added_on'}]             as prospects_auto.py saves them
    read_colleagues() -> [{'name', 'office', ...}]                           as colleagues.py reads them
    read_outreach() -> [{'id', 'side': 'work', 'person': contact id, 'state', 'sent_on'}]   as outreach_followup.py

    Returns {'trip', 'place',
             'people': [{'kind': 'prospect'|'quiet_contact', 'id', 'name', 'role', 'company_id',
                         'last_contact': date or None, 'days_quiet': whole days or None, 'source',
                         'outreach': None|'draft'|'sent', 'sent_on',
                         'action': 'draft' or None, 'needs_confirmation': bool}],
             'colleagues': [{'kind': 'colleague', 'id', 'name', 'office', 'action': 'heads_up', 'needs_taylor': True}],
             'more': prospects and contacts over the limit, 'counts': {kind: count},
             'left_out': {'no_city', 'no_date', 'seen_lately'}, 'note', 'nobody': text when both lists are empty}.

    Prospects first (never contacted, then longest quiet), then quiet contacts, longest quiet first.
    "Quiet" is measured on the trip's first day when it has one, else today.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        today = _day(today)
        want, place_shown, first_day = _trip(trip)
        measure = date.fromisoformat(max(first_day, today) if first_day else today)

        prospects = set()
        for p in read_prospects():
            if _work(p)['company_id'] in prospects:
                raise ValueError('company is in Prospects twice')
            prospects.add(p['company_id'])
        wrote = _outreach(read_outreach)

        rows, seen, left_out = [], set(), dict.fromkeys(LEFT_OUT, 0)
        for c in read_contacts():
            _work(c)
            if c['id'] in seen:
                raise ValueError('duplicate contact id')
            seen.add(c['id'])
            if not isinstance(c.get('name'), str) or not c['name'].strip():
                raise ValueError('a name is needed')
            last = c.get('last_contact')
            if last is not None and _day(last) > today:
                raise ValueError('last contact is in the future')
            is_prospect = c.get('company_id') is not None and c.get('company_id') in prospects
            city = _city(c.get('city'))
            if city is None:
                if is_prospect or last is not None:
                    left_out['no_city'] += 1
                continue
            if city != want:
                continue
            quiet = (measure - date.fromisoformat(last)).days if last is not None else None
            if not is_prospect:
                if last is None:
                    left_out['no_date'] += 1
                    continue
                if quiet < QUIET_DAYS:
                    left_out['seen_lately'] += 1
                    continue
            out = wrote.get(c['id'])
            offer = out is None
            rows.append(dict(kind='prospect' if is_prospect else 'quiet_contact', id=c['id'], name=c['name'].strip(),
                             role=c.get('role') or None, company_id=c.get('company_id'), last_contact=last,
                             days_quiet=quiet, source=c.get('source') or None,
                             outreach=out['state'] if out else None, sent_on=out['sent_on'] if out else None,
                             action='draft' if offer else None, needs_confirmation=offer))
        rows.sort(key=lambda r: str(r['id']))
        rows.sort(key=lambda r: (KINDS.index(r['kind']), 0 if r['days_quiet'] is None else 1, -(r['days_quiet'] or 0)))

        team, names = [], set()
        for col in read_colleagues():
            _work(col)
            if not isinstance(col.get('name'), str) or not col['name'].strip():
                raise ValueError('a name is needed')
            key = re.sub(r'[\W_]+', '-', col['name'].casefold()).strip('-')  # the firm-list key, as colleagues.py
            if key in names:
                raise ValueError('duplicate colleague')
            names.add(key)
            if _office_city(col.get('office')) == want:
                team.append(dict(kind='colleague', id=key, name=col['name'].strip(),
                                 office=col['office'], action='heads_up', needs_taylor=True))
        team.sort(key=lambda r: r['id'])

        shown = rows[:MAX_PEOPLE]
        counts = {k: sum(1 for r in rows if r['kind'] == k) for k in KINDS[:2]}
        counts['colleague'] = len(team)
        return dict(trip=trip['id'], place=place_shown, people=shown, colleagues=team, more=len(rows) - len(shown),
                    counts=counts, left_out=left_out, note=NOTE, nobody=None if rows or team else NOBODY)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def for_caesar(trip):
    """The only part of a work trip that may cross to the personal side: the city and the dates.
    Returns {'place', 'start', 'end', 'week_of'} and nothing else. A cancelled or finished trip
    gives None. A personal trip is refused: it is not this module's to read."""
    try:
        if trip.get('side') != 'work':
            raise ValueError('work trips only')
        if trip.get('status') not in OPEN_STATES:
            return None
        _, place_shown, _ = _trip(trip)
        return dict(place=place_shown, start=trip.get('start'), end=trip.get('end') if trip.get('start') else None,
                    week_of=trip.get('week_of') if not trip.get('start') else None)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
