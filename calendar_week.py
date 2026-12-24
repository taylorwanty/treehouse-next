"""Unmounted display helper. Builds the Calendar's "This week" view.

It puts the two calendars side by side for the screen and works out "Looks
open" times. Work events come from Punch's reader (a dated copy of the work
calendar) and personal events from Caesar's reader (live, read-only). Neither
side's events are handed to the other: in 'work' scope the personal reader is
never called, and the reverse. It never reads an event's contents: an event is
an id, a side and its times. The screen asks each side for its own titles.

Rules (Dec 24 design review and build plan):
- Each day shows work and personal together, earliest first.
- "Looks open" shows only in All, because it needs both calendars. It is a
  list of times, never a reason: it says nothing about what fills the rest.
- The work calendar is a copy. Its date is always returned, with "newer
  invites may be missing". With no copy, or one that is too old, no open
  times are offered at all: a guess from a stale copy would look like a fact.
- An open time stops 30 minutes before a personal event (Taylor, Dec 24), so
  there is time to get there. Work events have no such gap.
- Read-only. Nothing here books, holds or changes an event.
"""
from datetime import date, datetime, timedelta

SCOPES = ('all', 'work', 'personal')
OPEN_FROM, OPEN_TO = 9 * 60, 18 * 60  # minutes of the day; guessed, see ASSUMPTIONS.md
MIN_OPEN = 90                          # a shorter gap is not offered
PERSONAL_LEAD = 30                     # open times stop this long before a personal event (Taylor, Dec 24)
STALE_AFTER_DAYS = 7                   # the copy is weekly; older than this is too old
MAX_DAYS = 14
HIDDEN = ('scope', 'no_work_copy', 'work_copy_stale')


def _date(text):
    if not isinstance(text, str) or len(text) != 10:
        raise ValueError('date must be YYYY-MM-DD')
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('date must be YYYY-MM-DD')
    return day


def _time(text):
    if not isinstance(text, str) or len(text) != 16:
        raise ValueError('time must be YYYY-MM-DDTHH:MM')
    moment = datetime.fromisoformat(text)
    if moment.isoformat(timespec='minutes') != text:
        raise ValueError('time must be YYYY-MM-DDTHH:MM')
    return moment


def _clock(minutes):
    return '%02d:%02d' % divmod(minutes, 60)


def _need(record, *fields):
    """A record that is not a dictionary, lacks a field that is read, or has an id that is not text
    or a whole number, is refused: nothing is guessed from half a record."""
    if not isinstance(record, dict) or any(f not in record for f in fields):
        raise ValueError('a record is missing a field')
    if 'id' in fields and (isinstance(record['id'], bool) or not isinstance(record['id'], (str, int))):
        raise ValueError('an id must be text or a whole number')
    return record


def _rows(value, name):
    if not isinstance(value, (list, tuple)):
        raise ValueError(name + ' must be a list')
    return value


def _event(raw, side, seen):
    """Checks one event and returns (start, end, row): days for an all-day event, times otherwise."""
    if _need(raw, 'id', 'start').get('side') != side:
        raise ValueError('event belongs to the other side')
    if raw['id'] in seen:
        raise ValueError('duplicate event id')
    seen.add(raw['id'])
    meeting = raw.get('meeting')
    if meeting is not None and side != 'work':
        raise ValueError('only a work event links to meeting prep')
    row = dict(id=raw['id'], side=side, all_day=raw.get('all_day') is True,
               tentative=raw.get('tentative') is True, meeting=meeting)
    if row['all_day']:
        first = _date(raw['start'])
        last = _date(raw['end']) if raw.get('end') else first
        if last < first:
            raise ValueError('event ends before it starts')
        return first, last, row
    start, end = _time(raw['start']), _time(_need(raw, 'end')['end'])
    if end <= start:
        raise ValueError('event ends before it starts')
    return start, end, row


def open_times(busy, *, opens=OPEN_FROM, closes=OPEN_TO, min_open=MIN_OPEN):
    """busy: [(start minute, end minute)] for one day. Returns the gaps of at least
    min_open minutes between opens and closes, as
    [{'start': 'HH:MM', 'end': 'HH:MM', 'kind': 'all_day' | 'until' | 'after' | 'between'}].
    'until' starts when the day opens and 'after' runs to when it closes."""
    for minutes in (opens, closes, min_open):
        if isinstance(minutes, bool) or not isinstance(minutes, int):
            raise ValueError('opens, closes and min_open are whole minutes')
    if not isinstance(busy, (list, tuple)) or not all(
            isinstance(b, (list, tuple)) and len(b) == 2
            and all(isinstance(m, int) and not isinstance(m, bool) for m in b) for b in busy):
        raise ValueError('busy must be pairs of whole minutes')
    gaps, at = [], opens
    for start, end in sorted(busy):
        if min(start, closes) - at >= min_open:
            gaps.append((at, min(start, closes)))
        at = max(at, end)
    if closes - at >= min_open:
        gaps.append((at, closes))
    out = []
    for start, end in gaps:
        whole = start == OPEN_FROM and end == OPEN_TO
        kind = 'all_day' if whole else 'until' if start == OPEN_FROM else 'after' if end == OPEN_TO else 'between'
        out.append(dict(start=_clock(start), end=_clock(end), kind=kind))
    return out


def calendar_week(*, authorize, read_work, read_personal, now, scope='all', start=None, days=7):
    """read_work(first day, last day) -> {'copied_on': 'YYYY-MM-DD' or None,
                                          'covers_through': 'YYYY-MM-DD' or None, 'events': [...]}
    read_personal(first day, last day) -> {'events': [...]}
    event: {'id', 'side', 'start', 'end', 'all_day': bool, 'tentative': bool, 'meeting': id or None}
    Times are 'YYYY-MM-DDTHH:MM' text in phone local time. An all-day event has
    dates instead ('YYYY-MM-DD'); its 'end' is its last day and may be left out.
    'meeting' is the meeting prep to open, on work events only.

    Returns {'scope', 'start', 'days': [{'date', 'events': [{'id', 'side', 'start', 'end', 'all_day',
                                                             'tentative', 'meeting'}],
                                         'open': [open_times rows] or None, 'work_copied': bool or None}],
             'work_copy': {'copied_on', 'age_days', 'covers_through', 'stale', 'may_be_missing': True} or None,
             'personal': 'live' or None,
             'open_shown': bool, 'open_hidden': None or one of HIDDEN}.
    A day's 'open' is None when open times are not offered for it, and [] when
    they are offered and nothing is open. 'work_copied' is False for a day the
    work copy does not reach.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if scope not in SCOPES:
        raise ValueError('unknown scope')
    if isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= MAX_DAYS:
        raise ValueError('days must be 1 to %d' % MAX_DAYS)
    moment = _time(now)
    today = moment.date()
    first = _date(start) if start is not None else today
    span = [first + timedelta(days=i) for i in range(days)]
    last = span[-1]
    sees_work, sees_personal = scope != 'personal', scope != 'work'

    seen, found, copy = set(), [], None
    if sees_work:
        work = _need(read_work(first.isoformat(), last.isoformat()))
        copied_on = work.get('copied_on')
        if copied_on is None:
            if work.get('events'):
                raise ValueError('work events need the date they were copied')
            copy = dict(copied_on=None, age_days=None, covers_through=None, stale=True, may_be_missing=True)
        else:
            age = (today - _date(copied_on)).days
            if age < 0:
                raise ValueError('work copy is dated in the future')
            through = work.get('covers_through')
            if through is not None and _date(through) < _date(copied_on):
                raise ValueError('work copy ends before it was made')
            copy = dict(copied_on=copied_on, age_days=age, covers_through=through,
                        stale=age > STALE_AFTER_DAYS, may_be_missing=True)
        found += [_event(e, 'work', seen) for e in _rows(work.get('events', ()), 'events')]
    if sees_personal:
        home = _need(read_personal(first.isoformat(), last.isoformat()))
        found += [_event(e, 'personal', seen) for e in _rows(home.get('events', ()), 'events')]

    hidden = 'scope' if scope != 'all' else 'no_work_copy' if copy['copied_on'] is None \
        else 'work_copy_stale' if copy['stale'] else None
    reach = _date(copy['covers_through']) if copy and copy['covers_through'] else None

    out = []
    for day in span:
        midnight = datetime(day.year, day.month, day.day)
        rows, busy, blocked = [], [], False
        for a, b, row in found:
            if row['all_day']:
                if not a <= day <= b:
                    continue
                rows.append((0, '', row['id'], dict(row, start=a.isoformat(), end=b.isoformat())))
                blocked = blocked or not row['tentative']
                continue
            lo = max(0, int((a - midnight).total_seconds() // 60))
            hi = min(24 * 60, int((b - midnight).total_seconds() // 60))
            if hi <= lo:
                continue  # not on this day
            text = dict(row, start=a.isoformat(timespec='minutes'), end=b.isoformat(timespec='minutes'))
            rows.append((1, text['start'], row['id'], text))
            if not row['tentative']:
                # The lead is kept only before an event that starts on this day.
                lead = PERSONAL_LEAD if row['side'] == 'personal' and a >= midnight else 0
                busy.append((max(0, lo - lead), hi))
        rows.sort(key=lambda r: r[:3])

        copied = None if not sees_work else copy['copied_on'] is not None and (reach is None or day <= reach)
        if hidden or copied is False:
            free = None
        elif day < today or blocked:
            free = []
        else:
            opens = OPEN_FROM
            if day == today:
                minute = moment.hour * 60 + moment.minute
                opens = max(OPEN_FROM, -(-minute // 30) * 30)  # the next half hour
            free = open_times(busy, opens=opens)
        out.append(dict(date=day.isoformat(), events=[r[3] for r in rows], open=free, work_copied=copied))

    return dict(scope=scope, start=first.isoformat(), days=out, work_copy=copy,
                personal='live' if sees_personal else None,
                open_shown=hidden is None, open_hidden=hidden)
