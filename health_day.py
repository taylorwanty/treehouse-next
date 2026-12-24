"""Unmounted Caesar reader. The Health page's Today view, from daily rows of body readings.

Personal side only: never call this from a Punch route. A record from the work
side is refused, so nothing crosses. Punch never sees real health data; wire
this with made-up rows only.

It reads daily rows and nothing else. Where the rows come from (a file Taylor
downloads, a band, a phone) is the reader's business: no name here belongs to
one device, so a new band fits by writing the same rows. There is no
connection and nothing is saved.

Rules (Dec 24 prototype, "Health", Today; the Dec 23 Health plan):
- Three readings: Sleep, Recovery and Recent load. Each says what it is
  (measured or estimated), the day it is for and when it was last updated.
- Each is set beside his usual: the average of his own earlier days. With too
  few earlier days there is no usual, and none is invented.
- Heart rate variability and resting heart rate are compared the same way and
  tagged Normal or Watch. A row without them leaves them out.
- Sleep debt is the device's own figure when the row has one. Otherwise it is
  last night's shortfall against his sleep need, and says it is estimated.
  With no need on record there is no debt figure.
- Tonight's lights-out is a suggestion worked back from his own wake-up time.
  No wake-up time, no suggestion. It moves earlier only to pay back sleep.
- No row for today means "Not known right now". An older day's number is never
  shown as today's, and a missing number is never zero.
- Advisory only: nothing here books, orders, sends or diagnoses.
"""
from datetime import date, datetime, timedelta

READINGS = ('sleep', 'recovery', 'load')
LABELS = {'sleep': 'Sleep', 'recovery': 'Recovery', 'load': 'Recent load',
          'hrv_ms': 'Heart rate variability', 'resting_hr': 'Resting heart rate'}
COMPARED = ('hrv_ms', 'resting_hr')
WORSE_WHEN = {'sleep': 'lower', 'recovery': 'lower', 'hrv_ms': 'lower', 'resting_hr': 'higher'}
UNKNOWN = 'Not known right now'

USUAL_DAYS = 28            # his usual looks back this many days before the reading's day
MIN_USUAL_DAYS = 7         # fewer earlier days with a number than this: no usual
OFF_BY = 0.10              # further than this from usual, on the worse side, is "Watch"
RED_BELOW, GREEN_FROM = 40, 67      # the prototype's recovery colors
LOAD_MID_FROM, LOAD_HIGH_FROM = 34, 67   # percent of the device's scale
FALL_ASLEEP_MINUTES = 15
PAYBACK_FROM = 60          # debt under an hour does not move lights-out
PAYBACK_MOST = 60          # and it never moves more than an hour earlier
STEP = 15                  # lights-out moves in quarter hours

LIMITS = {'recovery': (0, 100), 'sleep_percent': (0, 100), 'sleep_minutes': (0, 1440),
          'sleep_need_minutes': (0, 1440), 'sleep_debt_minutes': (0, 1440),
          'load': (0, None), 'hrv_ms': (1, 500), 'resting_hr': (20, 250)}


def _day(text):
    if not isinstance(text, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('invalid date')
    return day


def _time(text):
    """'YYYY-MM-DDTHH:MM', phone local time, as DATA_SHAPES.md writes a time."""
    if not isinstance(text, str) or len(text) != 16 or text[10] != 'T':
        raise ValueError('invalid time')
    return datetime.strptime(text, '%Y-%m-%dT%H:%M')


def _clock(text):
    """'HH:MM', 24 hour."""
    if not isinstance(text, str) or len(text) != 5:
        raise ValueError('invalid time of day')
    return datetime.strptime(text, '%H:%M').time()


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _number(row, field, most=None):
    """The row's number, or None when it has none. A value that is not a
    sensible number stops the page: it is not rounded, clipped or guessed."""
    value = row.get(field)
    if value is None:
        return None
    low, high = LIMITS[field]
    high = most if high is None else high
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
        raise ValueError('%s must be a number' % field)
    if value < low or (high is not None and value > high):
        raise ValueError('%s is out of range' % field)
    return value


def _scale(value):
    """The top of the device's load scale, or None when the row does not say."""
    if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0):
        raise ValueError('load_of must be a number above zero')
    return value


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _hm(minutes):
    return '%dh %02dm' % divmod(int(round(minutes)), 60)


def _span(minutes):
    minutes = int(round(minutes))
    return '%d min' % minutes if minutes < 60 else _hm(minutes)


def _am_pm(moment):
    return '%d:%02d %s' % ((moment.hour % 12) or 12, moment.minute, 'AM' if moment.hour < 12 else 'PM')


def _updated(at, as_of, today):
    """'Updated 7:02 AM', with the day when it was not today. With a date and no
    time, 'As of Dec 24'. With neither, None: the page does not say "now"."""
    if at is None:
        if as_of is None:
            return None
        day = _day(as_of)
        return 'As of %s %d' % (day.strftime('%b'), day.day)
    moment = _time(at)
    if moment.date().isoformat() == today:
        return 'Updated %s' % _am_pm(moment)
    return 'Updated %s %d, %s' % (moment.strftime('%b'), moment.day, _am_pm(moment))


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


def _read(read_days, today):
    """One read. Returns (rows by day or None when they could not be read, the reply)."""
    start = _day(today) - timedelta(days=USUAL_DAYS + 1)
    got = read_days(start.isoformat(), today)
    if not isinstance(got, dict):
        raise ValueError('days must be a dictionary')
    if got.get('side') != 'personal':
        raise ValueError('personal records only')
    if got.get('updated_at') is not None:
        _time(got['updated_at'])
    if got.get('rows') is None:
        return None, got
    rows = {}
    for row in _rows(got['rows'], 'rows'):
        if _need(row, 'day').get('side', 'personal') != 'personal':
            raise ValueError('personal records only')
        on = _day(row['day']).isoformat()
        if on in rows:
            raise ValueError('duplicate day')
        if on > today:
            raise ValueError('a row is dated after today')
        scale = _scale(row.get('load_of', got.get('load_of')))
        clean = dict(day=on, load_of=scale, updated_at=row.get('updated_at') or got.get('updated_at'),
                     as_of=row.get('as_of'))
        if clean['updated_at'] is not None:
            _time(clean['updated_at'])
        if clean['as_of'] is not None:
            _day(clean['as_of'])
        for field in LIMITS:
            clean[field] = _number(row, field, most=scale)
        if start.isoformat() <= on:
            rows[on] = clean
    return rows, got


def _sleep_percent(row, goal):
    """(percent, kind) for one night, or (None, None). The device's own percent
    is measured; minutes against his need is an estimate."""
    if row['sleep_percent'] is not None:
        return row['sleep_percent'], 'measured'
    need = row['sleep_need_minutes'] or goal
    if row['sleep_minutes'] is None or need is None:
        return None, None
    return min(100, round(100 * row['sleep_minutes'] / need)), 'estimated'


def _value(key, row, goal):
    if key == 'sleep':
        return _sleep_percent(row, goal)[0]
    return row[key]


def _usual(key, rows, before, goal, scale=None):
    """His average over the USUAL_DAYS days before `before`, or None with too few.
    Load is averaged only over days on the same scale: two bands' numbers do not mix."""
    last = _day(before)
    first = (last - timedelta(days=USUAL_DAYS)).isoformat()
    seen = [_value(key, row, goal) for on, row in rows.items()
            if first <= on < before and (key != 'load' or row['load_of'] == scale)]
    seen = [v for v in seen if v is not None]
    if len(seen) < MIN_USUAL_DAYS:
        return None
    return round(sum(seen) / len(seen))


def _compare(key, value, usual):
    """'normal' or 'watch', or None when there is nothing to compare or the
    reading has no worse side (load is neither good nor bad by itself)."""
    worse = WORSE_WHEN.get(key)
    if worse is None or value is None or usual is None:
        return None
    if worse == 'lower':
        return 'watch' if value < usual * (1 - OFF_BY) else 'normal'
    return 'watch' if value > usual * (1 + OFF_BY) else 'normal'


def _band(key, value, scale):
    """(percent of the ring, band). Recovery: low, mid, good. Load: low, mid, high."""
    if value is None:
        return None, None
    if key == 'recovery':
        return value, 'low' if value < RED_BELOW else 'mid' if value < GREEN_FROM else 'good'
    if key == 'load':
        if scale is None:
            return None, None
        percent = round(100 * value / scale)
        return percent, 'low' if percent < LOAD_MID_FROM else 'mid' if percent < LOAD_HIGH_FROM else 'high'
    return value, None


def _shown(key, value, band):
    if value is None:
        return None
    if key in ('sleep', 'recovery'):
        return '%d%%' % round(value)
    if key == 'load':
        return band.capitalize() if band else '%g' % value
    return '%d' % round(value)


def _reading(key, row, rows, goal, kind='measured'):
    """One reading, from the row of the day it is for. row is None when that day has no row."""
    value = None if row is None else _value(key, row, goal)
    scale = None if row is None else row['load_of']
    if key == 'sleep' and value is not None:
        kind = _sleep_percent(row, goal)[1]
    percent, band = _band(key, value, scale)
    usual = None if row is None else _usual(key, rows, row['day'], goal, scale)
    compare = _compare(key, value, usual)
    usual_text = None
    if value is not None and usual is not None:
        usual_text = 'usually %s' % (_shown(key, usual, _band(key, usual, scale)[1]))
    return dict(key=key, label=LABELS[key], value=value, text=_shown(key, value, band),
                percent=percent, band=band, kind=None if value is None else kind,
                usual=None if value is None else usual, usual_text=usual_text,
                compare=compare, tag=None if compare is None else compare.capitalize(),
                day=None if row is None else row['day'],
                updated_at=None if value is None else row['updated_at'],
                as_of=None if value is None else row['as_of'],
                detail=UNKNOWN if value is None else None)


def _sleep(row, goal):
    """Last night in words: time slept and sleep debt, each None when not known."""
    out = dict(slept_minutes=None, slept_text=None, debt_minutes=None, debt_text=None, debt_kind=None,
               need_minutes=None, line=None, updated_at=None)
    out['need_minutes'] = (None if row is None else row['sleep_need_minutes']) or goal or None
    if row is None:
        return out
    slept = row['sleep_minutes']
    if slept is not None:
        out.update(slept_minutes=slept, slept_text='Slept %s.' % _hm(slept), updated_at=row['updated_at'])
    if row['sleep_debt_minutes'] is not None:
        out.update(debt_minutes=row['sleep_debt_minutes'], debt_kind='measured', updated_at=row['updated_at'])
    elif slept is not None and out['need_minutes'] is not None:
        out.update(debt_minutes=max(0, out['need_minutes'] - slept), debt_kind='estimated')
    if out['debt_minutes'] is not None:
        debt = int(round(out['debt_minutes']))
        out['debt_text'] = 'No sleep debt.' if debt == 0 else 'Sleep debt is %s.' % _span(debt)
    out['line'] = ' '.join(t for t in (out['slept_text'], out['debt_text']) if t) or None
    return out


def _tonight(today, sleep, wake_time, first_event_tomorrow):
    """Tonight's lights-out, or None when his wake-up time or sleep need is not on record."""
    if wake_time is None or sleep['need_minutes'] is None:
        return None
    tomorrow = _day(today) + timedelta(days=1)
    wake = datetime.combine(tomorrow, _clock(wake_time))
    usual = wake - timedelta(minutes=sleep['need_minutes'] + FALL_ASLEEP_MINUTES)
    debt = sleep['debt_minutes'] or 0
    earlier = 0
    if debt >= PAYBACK_FROM:
        earlier = min(PAYBACK_MOST, int(debt / 2) // STEP * STEP)
    out = usual - timedelta(minutes=earlier)
    reason = None
    if earlier:
        reason = 'Earlier than usual, to pay back sleep.'
    elif first_event_tomorrow is not None:
        reason = 'Your first event tomorrow is at %s.' % _am_pm(_time(first_event_tomorrow))
    return dict(lights_out_at=out.strftime('%Y-%m-%dT%H:%M'), wake_at=wake.strftime('%Y-%m-%dT%H:%M'),
                earlier_by_minutes=earlier, kind='suggested',
                line='Lights out by %s for a %s wake-up.' % (_am_pm(out), _am_pm(wake)[:-3]), reason=reason)


def health_today(*, authorize, read_days, today, first_event_tomorrow=None):
    """read_days(first, last) -> {
         'side': 'personal',
         'rows': [{'day': date,
                   'recovery': 0 to 100,
                   'sleep_minutes': minutes asleep last night,
                   'sleep_percent': 0 to 100, the device's own sleep score, if it has one,
                   'sleep_need_minutes': what the device says he needed, if it says,
                   'sleep_debt_minutes': the device's own debt figure, if it has one,
                   'load': the day's effort on the device's scale,
                   'load_of': the top of that scale, so load can be Low, Mid or High,
                   'hrv_ms': milliseconds, 'resting_hr': beats a minute,
                   'updated_at': time, 'as_of': date the row was brought in}],
         'source': text, passed through,
         'updated_at': time the rows were last brought in; used for a row with none of its own,
         'load_of': used for a row with none of its own,
         'sleep_goal_minutes': Taylor's own sleep need, used when a row has none,
         'wake_time': 'HH:MM', Taylor's own wake-up time}
    first and last are 'YYYY-MM-DD'; last is today. A row is the one the file
    reader hands back, unchanged; anything else on it is not read. Any field of
    a row may be missing or None. 'rows' is None or missing when they could not
    be read. today: 'YYYY-MM-DD', phone local date. A row's day is the morning
    he woke up: its sleep is the night before and its recovery is for that day.
    first_event_tomorrow: 'YYYY-MM-DDTHH:MM' from the personal calendar, or None.

    Returns {'day', 'side': 'personal', 'agent': 'caesar', 'source', 'known': bool,
             'latest_day': the newest day with a row, or None,
             'readings': [{'key', 'label', 'value', 'text', 'percent', 'band',
                           'kind': 'measured' | 'estimated' | None, 'usual', 'usual_text',
                           'compare': 'normal' | 'watch' | None, 'tag', 'day',
                           'updated_at': time or None, 'as_of': date or None,
                           'detail': 'Not known right now' or None}],   always the three, in order
             'compared': the same shape for heart rate variability and resting heart
                         rate; only the ones today's row has,
             'sleep': {'slept_minutes', 'slept_text', 'debt_minutes', 'debt_text',
                       'debt_kind': 'measured' | 'estimated' | None, 'need_minutes', 'line',
                       'updated_at'},
             'tonight': {'lights_out_at', 'wake_at', 'earlier_by_minutes', 'kind': 'suggested',
                         'line', 'reason'} or None,
             'week': [{'day', 'value': recovery or None, 'band'}],   seven days ending today
             'updated_at': the newest update time among what is shown, or None,
             'as_of': the newest date among what is shown, or None,
             'updated_line': 'Updated 7:02 AM', 'As of Dec 24', or None}.
    Sleep and Recovery are today's row. Recent load is yesterday's row, the last
    full day, because today's is still adding up.
    """
    _owner(authorize)
    day = _day(today)
    if first_event_tomorrow is not None:
        if _time(first_event_tomorrow).date() != day + timedelta(days=1):
            raise ValueError('first_event_tomorrow must be tomorrow')
    rows, got = _read(read_days, today)
    goal = got.get('sleep_goal_minutes')
    if goal is not None:
        goal = _number(dict(sleep_need_minutes=goal), 'sleep_need_minutes')
    if got.get('wake_time') is not None:
        _clock(got['wake_time'])
    known = rows is not None
    rows = rows or {}
    mine = rows.get(today)
    before = rows.get((day - timedelta(days=1)).isoformat())

    readings = [_reading('sleep', mine, rows, goal), _reading('recovery', mine, rows, goal),
                _reading('load', before, rows, goal)]
    compared = [r for r in (_reading(key, mine, rows, goal) for key in COMPARED) if r['value'] is not None]
    sleep = _sleep(mine, goal)
    week = []
    for back in range(6, -1, -1):
        on = (day - timedelta(days=back)).isoformat()
        value = rows[on]['recovery'] if on in rows else None
        week.append(dict(day=on, value=value, band=_band('recovery', value, None)[1]))
    times = [r['updated_at'] for r in readings + compared if r['updated_at']]
    newest = max(times) if times else None
    dates = [r['as_of'] for r in readings + compared if r['as_of']]
    as_of = max(dates) if dates else None
    return dict(day=today, side='personal', agent='caesar', source=_text(got.get('source')) or None,
                known=known, latest_day=max(rows) if rows else None,
                readings=readings, compared=compared, sleep=sleep,
                tonight=_tonight(today, sleep, got.get('wake_time'), first_event_tomorrow),
                week=week, updated_at=newest, as_of=as_of, updated_line=_updated(newest, as_of, today))
