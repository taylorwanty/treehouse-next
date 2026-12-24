"""Unmounted Punch reader. The daily "Work rhythm" card under Act > Daily (Work).

Work side only. Every row is worked out from what Taylor did; there is no
input for ticking a row, and a record that says it was ticked by hand is
refused. It reads counts and yes/no states only, never message or meeting
contents.

Rows (Taylor, Dec 24):
- Read the Morning Briefing
- Reach out to someone        (messages he sent today; drafts do not count)
- Recap today's meetings      (every meeting held today has a recap)
- Clear your moves on deals and clients

Honest wording: a row with nothing to do today is left out (no Briefing, no
meetings). When a source could not be read the row says so and counts as
neither done nor missed: no record does not mean nothing happened.
"""
from datetime import date

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

NOTE = 'Tracked for you from what you do. Nothing to tick off.'
UNKNOWN = 'Not known right now'
ROWS = ('briefing', 'reach_out', 'recaps', 'moves')
LABELS = {'briefing': 'Read the Morning Briefing', 'reach_out': 'Reach out to someone',
          'recaps': 'Recap today\u2019s meetings', 'moves': 'Clear your moves on deals and clients'}
OPENS = {'briefing': 'briefing', 'reach_out': 'outreach', 'recaps': 'calendar', 'moves': 'deals'}
WHOSE = ('you', 'them')


def _day(value):
    if not isinstance(value, str):
        raise ValueError('a date is needed')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _records(rows):
    """Checks a list from the reader: work side, one record per id, not hand-ticked."""
    seen = set()
    for r in rows:
        if r.get('side', 'work') != 'work':
            raise ValueError('work records only')
        if r.get('manual') is True:
            raise ValueError('a row cannot be ticked by hand')
        if r['id'] in seen:
            raise ValueError('duplicate id')
        seen.add(r['id'])
    return rows


def _row(key, done, detail):
    return dict(key=key, label=LABELS[key], done=done, detail=detail, opens=OPENS[key], can_tick=False)


def work_rhythm(*, authorize, read_activity, day):
    """read_activity(day) -> {
         'briefing': {'published': bool, 'read': bool},
         'reach_outs': [{'id', 'sent_on': date, 'sent': bool}],
         'meetings': [{'id', 'on': date, 'held': bool, 'recapped': bool}],
         'moves': [{'id', 'whose': 'you'|'them', 'cleared': bool}]}
    A part that could not be read is missing or None.

    Returns {'day', 'note', 'rows': [{'key', 'label', 'done': True, False or None when not known,
                                      'detail', 'opens', 'can_tick': False}],
             'done': rows done, 'of': rows that could be judged}.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        day = _day(day)
        a = read_activity(day)
        if not isinstance(a, dict):
            raise ValueError('activity must be a dictionary')
        if a.get('side', 'work') != 'work':
            raise ValueError('work records only')
        rows = []

        b = a.get('briefing')
        if b is None:
            rows.append(_row('briefing', None, UNKNOWN))
        else:
            _records([dict(b, id='briefing')])
            if b.get('published') is True:
                read = b.get('read') is True
                rows.append(_row('briefing', read, 'Read' if read else 'Not yet'))

        r = a.get('reach_outs')
        if r is None:
            rows.append(_row('reach_out', None, UNKNOWN))
        else:
            sent = sum(1 for x in _records(r) if x.get('sent') is True and _day(x['sent_on']) == day)
            rows.append(_row('reach_out', sent > 0, '%d sent today' % sent))

        m = a.get('meetings')
        if m is None:
            rows.append(_row('recaps', None, UNKNOWN))
        else:
            held = [x for x in _records(m) if _day(x['on']) == day and x.get('held') is True]
            if held:
                recapped = sum(1 for x in held if x.get('recapped') is True)
                rows.append(_row('recaps', recapped == len(held), '%d of %d recapped' % (recapped, len(held))))

        v = a.get('moves')
        if v is None:
            rows.append(_row('moves', None, UNKNOWN))
        else:
            for x in _records(v):
                if x['whose'] not in WHOSE:
                    raise ValueError('unknown move owner')
            left = sum(1 for x in v if x['whose'] == 'you' and x.get('cleared') is not True)
            rows.append(_row('moves', left == 0, '%d left' % left if left else 'All clear'))

        judged = [x for x in rows if x['done'] is not None]
        return dict(day=day, note=NOTE, rows=rows, done=sum(1 for x in judged if x['done']), of=len(judged))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
