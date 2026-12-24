"""Unmounted Caesar reader. One class that "may fit" today, with the reason.

Personal side only: never call this from a Punch route. A record from the work
side is refused, so nothing crosses. It reads class times, the personal
calendar's busy times, logged workouts and one recovery word. It never reads an
event's title, a workout note or a band's raw numbers, and it never sees the
work calendar at all.

Rules (Dec 24 prototype, "F45 at 5:30 PM may fit your day"; Dec 23 Health plan):
- It only suggests. "View class" opens the class; nothing here books, holds a
  place or signs him up. Booking is Taylor's own step, outside Treehouse.
- "May fit" means clear on the calendar Treehouse can see: the personal one.
  The work calendar is not connected, and every answer says so.
- A class is offered only where Taylor is today. A place that is not known
  means no suggestion; a guess from his home city would be wrong on a trip.
- Rest days are his. On a day he marked as rest, nothing is suggested.
- The weekly workout goal is his. Once this week's logged workouts reach it,
  nothing is suggested. With no goal set, none is invented.
- An unlogged workout is not a missed one. When workouts could not be read,
  nothing is suggested, because the goal cannot be respected blind.
- Recovery is one input, never the decision. A low reading today keeps hard
  classes back and lets a gentle one through; a reading from another day is
  not used. Every reading used is shown with its update time.
- "Not today" is final for the day.
- One suggestion at most, in the one suggestion format (what, why, source,
  date, one action), so it counts toward Caesar's three a day.
- When class times, the calendar or his place could not be read, the answer
  says which. No record does not mean nothing is on.
"""
from datetime import date, datetime, timedelta

EFFORTS = ('hard', 'gentle')
LEVELS = ('low', 'mid', 'good')        # the recovery bands of the Health page, whatever device they came from
SAID = {'low': 'low', 'mid': 'fair', 'good': 'good'}
LEAD = 30                              # minutes kept clear before and after a class
SOON = 30                              # a class starting sooner than this is not offered
WINDOW_DAYS = 30                       # how far back logged workouts are read
GAP_DAYS = 7                           # a focus not logged for this long is worth saying
STALE_AFTER_DAYS = 7                   # class times read longer ago than this are not trusted
ACTION_LABEL = 'View class'
DECLINE_LABEL = 'Not today'
CALENDAR = 'Based on the calendar Treehouse can see.'
CLEAR = 'Clear on your personal calendar. Work isn\u2019t connected, so check that yourself.'
NOT_CLEAR = 'Something on your personal calendar is close to this time. Work isn\u2019t connected, so check that too.'
NOT_READ = 'Your calendar could not be read, so check it yourself.'
EASY = 'Recovery is low. A walk or gentle yoga would suit you better than a hard class.'
DECLINED = 'OK. Caesar won\u2019t ask again today.'
REASONS = ('declined_today', 'rest_day', 'workouts_not_read', 'worked_out_today', 'goal_met',
           'classes_not_read', 'calendar_not_read', 'place_not_known', 'day_taken',
           'recovery_low', 'nothing_fits')


def _day(text):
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


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _same(a, b):
    return _text(a).casefold() == _text(b).casefold()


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


def _personal(record):
    if _need(record).get('side', 'personal') != 'personal':
        raise ValueError('personal records only')
    return record


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _clock(text):
    """'2026-12-24T17:30' -> '5:30 PM', the way the phone shows a time."""
    moment = _time(text)
    return '%d:%02d %s' % (moment.hour % 12 or 12, moment.minute, 'AM' if moment.hour < 12 else 'PM')


def _classes(raw, today):
    """Checks every class and returns (today's usable ones, how many were left out and why)."""
    usable, left_out, seen = [], dict(no_source=0, stale=0, other_day=0), set()
    for c in _rows(raw, 'classes'):
        _personal(_need(c, 'id', 'start', 'end'))
        if c['id'] in seen:
            raise ValueError('duplicate class')
        seen.add(c['id'])
        start, end = _time(c['start']), _time(c['end'])
        if end <= start:
            raise ValueError('class ends before it starts')
        effort = c.get('effort')
        if effort is not None and effort not in EFFORTS:
            raise ValueError('unknown effort')
        if not _text(c.get('name')):
            raise ValueError('a class needs a name')
        as_of = c.get('as_of')
        if as_of is not None and _day(as_of) > today:
            raise ValueError('class times read in the future')
        if not _text(c.get('source')) or as_of is None:
            left_out['no_source'] += 1
        elif (today - _day(as_of)).days > STALE_AFTER_DAYS:
            left_out['stale'] += 1
        elif start.date() != today:
            left_out['other_day'] += 1
        else:
            usable.append(dict(
                id=c['id'], name=_text(c['name']), start=start.isoformat(timespec='minutes'),
                end=end.isoformat(timespec='minutes'), minutes=int((end - start).total_seconds() // 60),
                city=_text(c.get('city')) or None, place=_text(c.get('place')) or None,
                # An effort that is not given is treated as hard: the cautious reading on a low day.
                effort=effort or 'hard', focus=_text(c.get('focus')) or None,
                link=_text(c.get('link')) or None, source=_text(c['source']), as_of=as_of))
    usable.sort(key=lambda c: (c['start'], str(c['id'])))
    return usable, left_out


def _events(raw, today):
    """Returns (busy [(start, end)] from firm timed events, whether a firm all-day event takes today)."""
    busy, taken, seen = [], False, set()
    for e in _rows(raw, 'events'):
        _personal(_need(e, 'id', 'start'))
        if e['id'] in seen:
            raise ValueError('duplicate event id')
        seen.add(e['id'])
        firm = e.get('tentative') is not True
        if e.get('all_day') is True:
            first = _day(e['start'])
            last = _day(e['end']) if e.get('end') else first
            if last < first:
                raise ValueError('event ends before it starts')
            taken = taken or (firm and first <= today <= last)
            continue
        start, end = _time(e['start']), _time(_need(e, 'end')['end'])
        if end <= start:
            raise ValueError('event ends before it starts')
        if firm:
            busy.append((start, end))
    return busy, taken


def _workouts(raw, today):
    out, seen = [], set()
    for w in _rows(raw, 'workouts'):
        _personal(_need(w, 'id', 'on'))
        if w['id'] in seen:
            raise ValueError('duplicate workout')
        seen.add(w['id'])
        on = _day(w['on'])
        if on > today:
            raise ValueError('workout logged in the future')
        out.append(dict(id=w['id'], on=on, focus=_text(w.get('focus')) or None))
    return out


def _recovery(raw, today):
    """The reading, only when it is from today: {'level', 'updated_at'}. Otherwise None."""
    if raw is None:
        return None
    _personal(_need(raw, 'updated_at'))
    if raw.get('level') not in LEVELS:
        raise ValueError('unknown recovery level')
    updated = _time(raw['updated_at'])
    if updated.date() > today:
        raise ValueError('reading updated in the future')
    if updated.date() != today:
        return None
    return dict(level=raw['level'], updated_at=updated.isoformat(timespec='minutes'))


def _read(read_day, moment):
    today = moment.date()
    first = today - timedelta(days=WINDOW_DAYS)
    got = read_day(first.isoformat(), today.isoformat())
    if not isinstance(got, dict):
        raise ValueError('the day must be a dictionary')
    if got.get('side') != 'personal':
        raise ValueError('personal records only')
    classes, left_out = (None, None) if got.get('classes') is None else _classes(got['classes'], today)
    busy, taken = (None, None) if got.get('events') is None else _events(got['events'], today)
    workouts = None if got.get('workouts') is None else _workouts(got['workouts'], today)
    target = got.get('workout_target')
    if target is not None and (isinstance(target, bool) or not isinstance(target, int) or target < 1):
        raise ValueError('workout_target must be a whole number, 1 or more')
    rest = {_day(d) for d in _rows(got.get('rest_days') or (), 'rest_days')}
    declined = got.get('declined_on')
    if declined is not None and _day(declined) > today:
        raise ValueError('declined in the future')
    return dict(today=today, classes=classes, left_out=left_out, busy=busy, taken=taken, workouts=workouts,
                target=target, rest=today in rest, declined=declined == today.isoformat(),
                city=_text(got.get('city')) or None, recovery=_recovery(got.get('recovery'), today))


def _clear(c, busy):
    lead = timedelta(minutes=LEAD)
    start, end = _time(c['start']) - lead, _time(c['end']) + lead
    return not any(a < end and b > start for a, b in busy)


def _week(day):
    """This week's logged workouts: {'count', 'target', 'week_start'}, count None when not read."""
    monday = day['today'] - timedelta(days=day['today'].weekday())
    count = None if day['workouts'] is None else sum(1 for w in day['workouts'] if w['on'] >= monday)
    return dict(count=count, target=day['target'], week_start=monday.isoformat())


def _gap(focus, day):
    """Days since a workout with this focus was last logged, or None when none is on record."""
    if focus is None:
        return None
    last = [w['on'] for w in day['workouts'] if w['focus'] and _same(w['focus'], focus)]
    return (day['today'] - max(last)).days if last else None


def _nothing(day, reason, week, line=None):
    return dict(day=day['today'].isoformat(), side='personal', agent='caesar', suggestion=None, reason=reason,
                line=line, week=week, recovery=day['recovery'], left_out=day['left_out'])


def class_suggestion(*, authorize, read_day, now):
    """read_day(first, last) -> {
         'side': 'personal',
         'city': where Taylor is today, or None when not known,
         'classes': [{'id', 'name', 'start', 'end', 'city', 'place', 'effort': 'hard' | 'gentle' | None,
                      'focus': text or None, 'link': text or None, 'source', 'as_of': date}],
         'events': [{'id', 'start', 'end', 'all_day': bool, 'tentative': bool}],   personal calendar only
         'workouts': [{'id', 'on': date, 'focus': text or None}],
         'workout_target': int or None, 'rest_days': [dates], 'declined_on': date or None,
         'recovery': {'level': 'low' | 'mid' | 'good', 'updated_at': time} or None}
    first is 30 days before today and last is today, both 'YYYY-MM-DD'. 'classes', 'events' or
    'workouts' is None or missing when it could not be read. Times are 'YYYY-MM-DDTHH:MM' text in
    phone local time. now: the same.

    Returns {'day', 'side': 'personal', 'agent': 'caesar',
             'suggestion': None or {'key', 'what', 'why', 'source', 'as_of', 'kind': 'class',
                                    'action': {'kind': 'open', 'label': 'View class', 'target': 'class:<id>'},
                                    'decline': 'Not today', 'gentle': bool, 'books': False,
                                    'basis': [{'kind': 'measured' | 'logged' | 'calendar', 'text'}],
                                    'class': {'id', 'name', 'start', 'end', 'minutes', 'city', 'place', 'effort',
                                              'focus', 'link', 'source', 'as_of'}},
             'reason': None or one of REASONS, why nothing is suggested,
             'line': text for a low day with no gentle class, else None,
             'week': {'count': int or None, 'target': int or None, 'week_start'},
             'recovery': {'level', 'updated_at'} or None when there is no reading from today,
             'left_out': {'no_source', 'stale', 'other_day'} or None when classes were not read}.
    """
    _owner(authorize)
    day = _read(read_day, _time(now))
    moment, week = _time(now), _week(day)
    recovery = day['recovery']
    low = recovery is not None and recovery['level'] == 'low'

    if day['declined']:
        return _nothing(day, 'declined_today', week)
    if day['rest']:
        return _nothing(day, 'rest_day', week)
    if day['workouts'] is None:
        return _nothing(day, 'workouts_not_read', week)
    if any(w['on'] == day['today'] for w in day['workouts']):
        return _nothing(day, 'worked_out_today', week)
    if week['target'] is not None and week['count'] >= week['target']:
        return _nothing(day, 'goal_met', week)
    if day['classes'] is None:
        return _nothing(day, 'classes_not_read', week)
    if day['busy'] is None:
        return _nothing(day, 'calendar_not_read', week)
    if day['city'] is None:
        return _nothing(day, 'place_not_known', week)
    if day['taken']:
        return _nothing(day, 'day_taken', week)

    soonest = moment + timedelta(minutes=SOON)
    fits = [c for c in day['classes'] if c['city'] and _same(c['city'], day['city'])
            and _time(c['start']) >= soonest and _clear(c, day['busy'])]
    if low:
        fits = [c for c in fits if c['effort'] == 'gentle']
        if not fits:
            return _nothing(day, 'recovery_low', week, line=EASY)
    if not fits:
        return _nothing(day, 'nothing_fits', week)

    # The focus he has gone longest without comes first, when that is a week or more; then the earliest.
    gaps = {c['id']: _gap(c['focus'], day) for c in fits}
    worth = lambda c: gaps[c['id']] if gaps[c['id']] is not None and gaps[c['id']] >= GAP_DAYS else -1
    pick = sorted(fits, key=lambda c: (-worth(c), c['start'], str(c['id'])))[0]

    basis = []
    if recovery is not None:
        said = 'Recovery is low, so a gentle class suits today better than a hard one' if low \
            else 'Recovery is %s' % SAID[recovery['level']]
        basis.append(dict(kind='measured', text='%s (updated %s).' % (said, _clock(recovery['updated_at']))))
    if worth(pick) > 0:
        basis.append(dict(kind='logged', text='No %s logged in %d days.' % (pick['focus'].lower(), gaps[pick['id']])))
    if week['target'] is not None:
        basis.append(dict(kind='logged', text='%d of %d workouts logged this week.' % (week['count'], week['target'])))
    basis.append(dict(kind='calendar', text=CALENDAR))

    suggestion = dict(
        key='class:%s:%s' % (pick['id'], day['today'].isoformat()),
        what='%s at %s may fit your day' % (pick['name'], _clock(pick['start'])),
        why=' '.join(b['text'] for b in basis), source=pick['source'], as_of=pick['as_of'], kind='class',
        action=dict(kind='open', label=ACTION_LABEL, target='class:%s' % pick['id']),
        decline=DECLINE_LABEL, gentle=pick['effort'] == 'gentle', books=False, basis=basis)
    suggestion['class'] = pick
    return dict(day=day['today'].isoformat(), side='personal', agent='caesar', suggestion=suggestion, reason=None,
                line=None, week=week, recovery=recovery, left_out=day['left_out'])


def view_class(*, authorize, read_day, now, class_id):
    """What "View class" opens, for one of today's classes. Looks the calendar up again, so the
    line is true at the moment he opens it.

    Returns {'side': 'personal', 'agent': 'caesar', 'class': the class as in class_suggestion(),
             'clear': True, False, or None when the calendar could not be read,
             'calendar_line': text, 'started': bool,
             'books': False, 'needs_taylor': True}.
    Signing up is his own step, on the class's own page ('link', when the reader has one). Nothing
    is saved for it and nothing here follows the link. Raises ValueError for a class that is not
    one of today's."""
    _owner(authorize)
    day = _read(read_day, _time(now))
    found = [c for c in day['classes'] or () if c['id'] == class_id]
    if not found:
        raise ValueError('unknown class')
    one = found[0]
    clear = None if day['busy'] is None else not day['taken'] and _clear(one, day['busy'])
    line = NOT_READ if clear is None else CLEAR if clear else NOT_CLEAR
    result = dict(side='personal', agent='caesar', clear=clear, calendar_line=line,
                  started=_time(one['start']) <= _time(now), books=False, needs_taylor=True)
    result['class'] = one
    return result


def decline(*, authorize, read_day, now):
    """Taylor taps "Not today". Returns the one change for the caller to save:
    {'change': 'add', 'declined_on': today, 'side': 'personal', 'agent': 'caesar', 'line': text},
    or None when today is already declined. After it is saved, class_suggestion() gives
    nothing for the rest of the day."""
    _owner(authorize)
    day = _read(read_day, _time(now))
    if day['declined']:
        return None
    return dict(change='add', declined_on=day['today'].isoformat(), side='personal', agent='caesar', line=DECLINED)
