"""Unmounted Caesar reader. The five daily habits and the weekly workout count.

Personal side only: never call this from a Punch route. A record from the work
side is refused, so nothing crosses. It reads yes/no check-ins and workout
kinds only, never a journal entry, a meditation or a lesson.

Rules (Dec 24 prototype, "Habits", and the Dec 23 Health plan):
- Five daily habits: Meditate, Voice journal, Spanish, Read 20 min, Morning
  walk in sunlight. Workouts are a weekly count and are kept apart from them:
  "Habits 2/5 · Workouts 1/3 this week".
- Today only. Nothing is overdue and there is no backlog: yesterday's unticked
  habit is not shown, and no streak is kept.
- An unlogged workout is not a missed one. The count says what was logged.
- The weekly workout target is Taylor's. With none set the count stands alone;
  no target is invented.
- When check-ins could not be read a row is "not known", neither done nor not
  done: no record does not mean nothing happened.
- A tap ticks a habit, a second tap unticks it. Only his own tick can be
  unticked; one that came from somewhere else (a saved journal entry, say)
  stays. Nothing here saves: each function returns the change for the caller.
"""
from datetime import date, timedelta

HABITS = ('meditate', 'voice_journal', 'spanish', 'reading', 'morning_walk')
LABELS = {'meditate': 'Meditate', 'voice_journal': 'Voice journal', 'spanish': 'Spanish',
          'reading': 'Read 20 min', 'morning_walk': 'Morning walk in sunlight'}
KINDS = ('F45', 'Yoga', 'Walk or bike', 'Other')   # the prototype's "Log a workout" choices
HIS_OWN = ('manual_tap', 'manual_chat')            # ticks Taylor made himself, so he can undo them
TAP = 'manual_tap'
UNKNOWN = 'Not known right now'
MAX_NOTE = 500                                     # a workout note longer than this is refused, not cut


def _day(text):
    if not isinstance(text, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('invalid date')
    return day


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


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def week_start(today):
    """The Monday of today's week, as 'YYYY-MM-DD'."""
    day = _day(today)
    return (day - timedelta(days=day.weekday())).isoformat()


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _read(read_checkins, today):
    """One read of this week. Returns (done today, workouts this week, target).
    done today: {habit: source or None}, or None when check-ins could not be read.
    workouts: [{'id', 'on', 'kind'}] oldest first, or None when they could not be read."""
    first = week_start(today)
    got = read_checkins(first, today)
    if not isinstance(got, dict):
        raise ValueError('check-ins must be a dictionary')
    if got.get('side') != 'personal':
        raise ValueError('personal records only')

    done = None
    if got.get('checkins') is not None:
        done, seen = {}, set()
        for c in _rows(got['checkins'], 'checkins'):
            if _need(c, 'habit', 'on').get('side', 'personal') != 'personal':
                raise ValueError('personal records only')
            if c['habit'] not in HABITS:
                raise ValueError('unknown habit')
            on = _day(c['on']).isoformat()
            if (c['habit'], on) in seen:
                raise ValueError('duplicate check-in')
            seen.add((c['habit'], on))
            if on == today:
                done[c['habit']] = _text(c.get('source')) or None

    workouts = None
    if got.get('workouts') is not None:
        workouts, seen = [], set()
        for w in _rows(got['workouts'], 'workouts'):
            if _need(w, 'id', 'kind', 'on').get('side', 'personal') != 'personal':
                raise ValueError('personal records only')
            if w['id'] in seen:
                raise ValueError('duplicate workout')
            seen.add(w['id'])
            if w['kind'] not in KINDS:
                raise ValueError('unknown kind of workout')
            on = _day(w['on']).isoformat()
            if first <= on <= today:
                workouts.append(dict(id=w['id'], on=on, kind=w['kind']))
        workouts.sort(key=lambda w: (w['on'], str(w['id'])))

    target = got.get('workout_target')
    if target is not None and (isinstance(target, bool) or not isinstance(target, int) or target < 1):
        raise ValueError('workout_target must be a whole number, 1 or more')
    return done, workouts, target


def _workouts(workouts, target, today):
    count = None if workouts is None else len(workouts)
    return dict(count=count, target=target, week_start=week_start(today),
                met=None if count is None or target is None else count >= target,
                logged=workouts)


def _line(done, of, w):
    """The one line Home shows, or None when nothing could be read."""
    parts = []
    if done is not None:
        parts.append('Habits %d/%d' % (done, of))
    if w['count'] is not None:
        parts.append('Workouts %d/%d this week' % (w['count'], w['target']) if w['target'] is not None
                     else 'Workouts %d this week' % w['count'])
    return ' \u00b7 '.join(parts) or None


def habits_today(*, authorize, read_checkins, today):
    """read_checkins(first, last) -> {
         'side': 'personal',
         'checkins': [{'habit': one of HABITS, 'on': date, 'source': text}],
         'workouts': [{'id', 'on': date, 'kind': one of KINDS}],
         'workout_target': int or None}
    first is the Monday of this week and last is today, both 'YYYY-MM-DD'.
    'checkins' or 'workouts' is None or missing when it could not be read.
    today: 'YYYY-MM-DD', phone local date.

    Returns {'day', 'side': 'personal', 'agent': 'caesar',
             'rows': [{'key', 'label', 'done': True, False or None when not known,
                       'detail': 'Done' | 'Today' | 'Not known right now',
                       'source', 'can_untick': bool}],          always the five, in order
             'done': count or None, 'of': 5,
             'workouts': {'count': int or None, 'target': int or None, 'met': bool or None,
                          'week_start', 'logged': [{'id', 'on', 'kind'}] or None},
             'line': text or None}.
    """
    _owner(authorize)
    done, workouts, target = _read(read_checkins, today)
    rows = []
    for key in HABITS:
        if done is None:
            rows.append(dict(key=key, label=LABELS[key], done=None, detail=UNKNOWN, source=None, can_untick=False))
        else:
            ticked = key in done
            rows.append(dict(key=key, label=LABELS[key], done=ticked, detail='Done' if ticked else 'Today',
                             source=done.get(key), can_untick=ticked and done[key] in HIS_OWN))
    count = None if done is None else len(done)
    w = _workouts(workouts, target, today)
    return dict(day=today, side='personal', agent='caesar', rows=rows, done=count, of=len(HABITS),
                workouts=w, line=_line(count, len(HABITS), w))


def tap_habit(*, authorize, read_checkins, habit, today):
    """Taylor taps a habit row. Returns the one change for the caller to save:
    {'change': 'add' or 'remove', 'habit', 'on': today, 'source': 'manual_tap',
     'side': 'personal', 'agent': 'caesar', 'done': bool after the change},
    or None when the row is ticked by something other than his own tap, which
    is not his to untick here. When check-ins could not be read the tap adds;
    saving the same tick twice must change nothing."""
    _owner(authorize)
    if habit not in HABITS:
        raise ValueError('unknown habit')
    done, _, _ = _read(read_checkins, today)
    ticked = done is not None and habit in done
    if ticked and done[habit] not in HIS_OWN:
        return None
    return dict(change='remove' if ticked else 'add', habit=habit, on=today, source=TAP,
                side='personal', agent='caesar', done=not ticked)


def log_workout(*, authorize, read_checkins, kind, today, note=None):
    """Taylor logs a workout he did today. Returns
    {'record': {'on': today, 'kind', 'note': text or None, 'side': 'personal', 'agent': 'caesar'},
     'count': this week's count once saved, or None when the week could not be read,
     'target': int or None}.
    The caller saves the record and gives it an id. Two workouts on one day both count."""
    _owner(authorize)
    if kind not in KINDS:
        raise ValueError('unknown kind of workout')
    if note is not None and not isinstance(note, str):
        raise ValueError('note must be text')
    if note is not None and len(_text(note)) > MAX_NOTE:
        raise ValueError('note too long')
    _, workouts, target = _read(read_checkins, today)
    return dict(record=dict(on=today, kind=kind, note=_text(note) or None, side='personal', agent='caesar'),
                count=None if workouts is None else len(workouts) + 1, target=target)
