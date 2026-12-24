"""Unmounted helper. The three status pages behind the person icon: Connections, Routines, Usage.

View only. Nothing here reconnects, runs, retries or changes a plan; "Reconnect"
is a step Taylor does himself and is only offered. It is given names, times and
yes/no states, and hands back only those: anything else a reader includes (an
account name, a token, a routine's output) is dropped.

Rules (Taylor, Dec 22 and Dec 24):
- Connections: every connection, including ones that sign in through a web
  page, whether it still works, and when it last worked.
- Routines: what runs by itself and whether it ran. Ran, delivered and missed
  are different things, and "ran, nothing new" must not look like broken.
- Usage: each agent's plan usage. A number that cannot be read automatically
  is shown as reported by him, with its date, never as if it were live.
- No record does not mean nothing happened: when a state could not be read the
  row says so and counts as neither fine nor broken.
"""
from datetime import datetime, timedelta

UNKNOWN = 'Not known right now'
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')
DAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')

HOWS = ('live', 'web_signin', 'copy', 'file')
CONNECTION_STATES = ('working', 'not_working', 'not_set_up', 'later')
GRACE_MINUTES = 30  # guessed: how late a routine may start before it counts as missed
HIGH = 80           # guessed: percent of a plan that is worth pointing out
PERIODS = ('week', 'day')
REPORTERS = ('agent', 'you')


def _owner(authorize, now):
    if authorize() is not True:
        raise PermissionError('owner required')
    return _time(now)


def _time(text):
    if not isinstance(text, str):
        raise ValueError('times are YYYY-MM-DDTHH:MM')
    t = datetime.fromisoformat(text)
    if len(text) != 16 or t.isoformat(timespec='minutes') != text:
        raise ValueError('times are YYYY-MM-DDTHH:MM')
    return t


def _past(text, now):
    if text is None:
        return None
    t = _time(text)
    if t > now:
        raise ValueError('time is in the future')
    return t


def _clock(t):
    return '%d:%02d %s' % (t.hour % 12 or 12, t.minute, 'AM' if t.hour < 12 else 'PM')


def _date(t, now):
    """'today', 'yesterday', a weekday inside the last week, or 'Nov 13'."""
    days = (now.date() - t.date()).days
    if days < 2:
        return ('today', 'yesterday')[days]
    if days < 7:
        return DAYS[t.weekday()]
    return '%s %d' % (MONTHS[t.month - 1], t.day) + ('' if t.year == now.year else ', %d' % t.year)


def _when(t, now):
    """'8:10 AM today', '11:00 PM yesterday', 'Friday', 'Nov 13'."""
    day = _date(t, now)
    return '%s %s' % (_clock(t), day) if day in ('today', 'yesterday') else day


def _unique(rows, *need, key='id'):
    """Rows must be a list of whole records: one with a field missing, or an id that is not text
    or a whole number, is refused, and so is the same id twice."""
    if not isinstance(rows, (list, tuple)):
        raise ValueError('rows must be a list')
    seen = set()
    for r in rows:
        if not isinstance(r, dict) or any(f not in r for f in (key,) + need):
            raise ValueError('a row is missing a field')
        if isinstance(r[key], bool) or not isinstance(r[key], (str, int)):
            raise ValueError('an id must be text or a whole number')
        if r[key] in seen:
            raise ValueError('duplicate %s' % key)
        seen.add(r[key])
    return rows


def connections(*, authorize, read_connections, now):
    """read_connections() -> [{'id', 'name', 'how': 'live'|'web_signin'|'copy'|'file',
                               'state': 'working'|'not_working'|'not_set_up'|'later' or None when not known,
                               'last_worked': time or None}]
    'copy' is a copy made on a schedule (the work calendar); 'file' is a file Taylor downloads.

    Returns {'rows': [{'id', 'name', 'how', 'state', 'line', 'last_worked', 'attention': bool,
                       'reconnect': bool}],            in the reader's order
             'needs_reconnecting': count, 'not_known': count, 'summary'}.
    """
    now = _owner(authorize, now)
    rows = []
    for c in _unique(read_connections(), 'name', 'how'):
        how, state = c['how'], c.get('state')
        if how not in HOWS:
            raise ValueError('unknown kind of connection')
        if state is not None and state not in CONNECTION_STATES:
            raise ValueError('unknown connection state')
        last = _past(c.get('last_worked'), now)
        if state in ('not_set_up', 'later') and last is not None:
            raise ValueError('a connection that was never set up cannot have worked')
        ago = _when(last, now) if last else None
        signed_in = how in ('live', 'web_signin')
        if state is None:
            line = UNKNOWN + ('. Last worked %s' % ago if ago else '')
        elif state == 'not_set_up':
            line = 'Not set up yet'
        elif state == 'later':
            line = 'Later, read-only'
        elif how == 'copy':
            line = 'Copy. Last one %s' % ago if ago else 'Copy. None yet'
        elif how == 'file':
            line = 'File you download. Last one %s' % ago if ago else 'File you download. None yet'
        elif state == 'working':
            line = 'Working, %s' % ago if ago else 'Working'
        else:
            line = ('Signed out' if how == 'web_signin' else 'Not working') + \
                   ('. Last worked %s' % ago if ago else '. Has not worked yet')
        broken = state == 'not_working'
        rows.append(dict(id=c['id'], name=c['name'], how=how, state=state, line=line,
                         last_worked=c.get('last_worked'), attention=broken, reconnect=broken and signed_in))
    n = sum(r['reconnect'] for r in rows)
    other = sum(r['attention'] and not r['reconnect'] for r in rows)
    not_known = sum(r['state'] is None for r in rows)
    summary = ('%d %s reconnecting' % (n, 'needs' if n == 1 else 'need') if n else
               '%d not working' % other if other else
               '%d not known right now' % not_known if not_known else 'All working')
    return dict(rows=rows, needs_reconnecting=n, not_known=not_known, summary=summary)


def routines(*, authorize, read_routines, now):
    """read_routines() -> [{'id', 'name', 'schedule': text such as "Weekdays 6:10 AM",
                            'last_due': time or None, 'last_run': time or None,
                            'delivered': True, False or None, 'nothing_new': bool, 'known': bool}]
    'last_due' is the latest time it should have run, or None when it has never been due.
    'known' is False when the routine's run history could not be read.

    Returns {'rows': [{'id', 'name', 'schedule', 'status', 'line', 'attention': bool}],
             'scheduled': count, 'missed': count, 'not_delivered': count, 'summary', 'view_only': True}.
    status: 'ran', 'ran_nothing_new', 'ran_not_delivered', 'missed', 'due', 'not_due_yet', 'unknown'.
    """
    now = _owner(authorize, now)
    rows = []
    for r in _unique(read_routines(), 'name', 'schedule'):
        due, ran = _past(r.get('last_due'), now), _past(r.get('last_run'), now)
        delivered = r.get('delivered')
        if delivered not in (True, False, None):
            raise ValueError('delivered is yes, no or not known')
        if r.get('known') is False:
            status, line = 'unknown', UNKNOWN
        elif due is None:
            status, line = 'not_due_yet', 'Not due yet'
        elif ran is None or ran < due:
            if now - due <= timedelta(minutes=GRACE_MINUTES):
                status, line = 'due', 'Expected %s' % _when(due, now)
            else:
                status, line = 'missed', 'Missed. Expected %s' % _when(due, now)
        elif r.get('nothing_new') is True:
            status, line = 'ran_nothing_new', 'Ran %s, nothing new' % _when(ran, now)
        elif delivered is False:
            status, line = 'ran_not_delivered', 'Ran %s, not delivered' % _when(ran, now)
        elif delivered is None:
            status, line = 'ran', 'Ran %s, delivery not known' % _when(ran, now)
        else:
            status, line = 'ran', 'Ran %s' % _when(ran, now)
        rows.append(dict(id=r['id'], name=r['name'], schedule=r['schedule'], status=status, line=line,
                         attention=status in ('missed', 'ran_not_delivered')))
    missed = sum(r['status'] == 'missed' for r in rows)
    undelivered = sum(r['status'] == 'ran_not_delivered' for r in rows)
    parts = ['%d scheduled' % len(rows)]
    parts += ['%d missed' % missed] if missed else []
    parts += ['%d not delivered' % undelivered] if undelivered else []
    return dict(rows=rows, scheduled=len(rows), missed=missed, not_delivered=undelivered,
                summary=' \u00b7 '.join(parts), view_only=True)


def usage(*, authorize, read_usage, now):
    """read_usage() -> [{'id', 'name', 'percent': 0 or more, or None when there is no number,
                         'period': 'week'|'day', 'resets': text such as "Monday" or None,
                         'reported_by': 'agent' (read automatically) or 'you', 'as_of': time or None}]

    Returns {'rows': [{'id', 'name', 'percent', 'bar': 0 to 100 or None, 'line', 'reported_by',
                       'as_of', 'attention': bool}],                in the reader's order
             'summary': the fullest plan that was read automatically, or None}.
    """
    now = _owner(authorize, now)
    rows = []
    for u in _unique(read_usage(), 'name', 'period'):
        pct, who = u.get('percent'), u.get('reported_by')
        if who not in REPORTERS:
            raise ValueError('unknown reporter')
        if u['period'] not in PERIODS:
            raise ValueError('unknown period')
        if pct is not None and (isinstance(pct, bool) or not isinstance(pct, (int, float)) or not 0 <= pct < float('inf')):
            raise ValueError('percent must be 0 or more')
        as_of = _past(u.get('as_of'), now)
        if pct is not None and as_of is None:
            raise ValueError('a number needs the time it was read')
        span = 'this week' if u['period'] == 'week' else 'today\u2019s limit'
        if pct is None:
            line = 'Reported by you, not read automatically' if who == 'you' else UNKNOWN
        else:
            pct = round(pct)
            line = '%d%% of %s' % (pct, span)
            if who == 'you':
                line += ' \u00b7 reported by you %s' % _date(as_of, now)
            elif u.get('resets'):
                line += ' \u00b7 resets %s' % u['resets']
        rows.append(dict(id=u['id'], name=u['name'], percent=pct, bar=None if pct is None else min(pct, 100),
                         line=line, reported_by=who, as_of=u.get('as_of'),
                         attention=pct is not None and pct >= HIGH, _span=span))
    read = [r for r in rows if r['percent'] is not None and r['reported_by'] == 'agent']
    top = max(read, key=lambda r: r['percent'], default=None)
    summary = '%s has used %d%% of %s' % (top['name'], top['percent'], top['_span']) if top else None
    for r in rows:
        del r['_span']
    return dict(rows=rows, summary=summary)
