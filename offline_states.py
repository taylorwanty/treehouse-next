"""Unmounted display helper. What a capture or message says about itself while the Mac is away.

It sees keys, agents, times and receipts, never contents. A row for Punch and a
row for Caesar are only listed side by side; neither agent is given the other's.

Rules (Dec 24 design review, "Offline and delivery status"):
- Four states, no more: Saved on phone, Sent, Done, Needs attention.
- A capture made while the Mac cannot be reached is kept on the phone and says so.
- Sent means handed over and not yet confirmed. It becomes Done only on a
  receipt for the same key. Nothing is called done on a guess.
- Every screen can show when it was last refreshed. Old data is marked, never
  passed off as current.
- After reconnecting, a saved capture is delivered once, with the key it was
  made with. Anything already attempted is checked by key, not sent again.
  Anything that would reach outside Treehouse (a message, a booking, a
  purchase) is never replayed: it waits for Taylor to do it again himself.
- Nothing here sends. reconnect_plan() returns lists for the caller to act on.
"""
from datetime import datetime

STATES = ('saved_on_phone', 'sent', 'done', 'needs_attention')
LABELS = {'saved_on_phone': 'Saved on your phone', 'sent': 'Sent', 'done': 'Done', 'needs_attention': 'Needs attention'}
AGENTS = {'punch': 'Punch', 'caesar': 'Caesar'}
SCOPES = {'all': ('punch', 'caesar'), 'work': ('punch',), 'personal': ('caesar',)}
RECEIPTS = (None, 'done', 'failed', 'conflict')
REASONS = ('failed', 'conflict', 'not_confirmed', 'time_passed', 'do_it_again')
TAPS = ('send', 'save_on_phone', 'refuse')
STALE_MINUTES = 15       # guessed
UNCONFIRMED_HOURS = 24   # guessed: Sent with no receipt for a day asks for a look
REFUSE = 'This needs the Mac. Try again when it’s back.'


def _time(value, name='time'):
    try:
        if not isinstance(value, str):
            raise ValueError
        moment = datetime.fromisoformat(value)
        if len(value) != 16 or moment.isoformat(timespec='minutes') != value:
            raise ValueError  # a date alone, seconds or a time zone: compared with plain times it would mislead or crash
        return moment
    except ValueError:
        raise ValueError(name + ' must look like 2026-01-05T11:30') from None


def _clock(t, now):
    text = t.strftime('%I:%M %p').lstrip('0')
    return text if t.date() == now.date() else '%s %d, %s' % (t.strftime('%b'), t.day, text)


def on_tap(*, external, online):
    """What a tap does. An outside action is never queued for later: offline, it is refused on the spot."""
    if online:
        return 'send'
    return 'refuse' if external else 'save_on_phone'


def _item(item):
    """A queued item that is not a dictionary, lacks its key, agent or time, or whose key or agent
    is not plain text (or a whole number, for a key), is refused: nothing is guessed from half an item."""
    if not isinstance(item, dict) or any(f not in item for f in ('key', 'agent', 'created_at')):
        raise ValueError('a queued item is missing a field')
    if isinstance(item['key'], bool) or not isinstance(item['key'], (str, int)):
        raise ValueError('a key must be text or a whole number')
    if not isinstance(item['agent'], str) or item['agent'] not in AGENTS:
        raise ValueError('unknown agent or receipt')
    return item


def state_of(item, *, now):
    """item: {'key', 'agent': 'punch'|'caesar', 'created_at', 'external': bool, 'attempts': int,
              'last_attempt_at': time or None, 'receipt': None|'done'|'failed'|'conflict', 'due': time or None}
    Returns {'key', 'agent', 'state', 'label', 'reason'}. reason is set only for needs_attention.
    """
    _item(item)
    if item.get('receipt') not in RECEIPTS:
        raise ValueError('unknown agent or receipt')
    attempts = item.get('attempts', 0)
    if type(attempts) is not int or attempts < 0:
        raise ValueError('attempts must be a whole number')
    at, name, reason = _time(now, 'now'), AGENTS[item['agent']], None
    _time(item['created_at'], 'created_at')
    receipt = item.get('receipt')
    if receipt == 'done':
        state = 'done'
    elif receipt in ('failed', 'conflict'):
        state, reason = 'needs_attention', receipt
    elif attempts == 0 and item.get('external'):
        # Something that reaches outside was left waiting. It is never sent later for him.
        state, reason = 'needs_attention', 'do_it_again'
    elif attempts == 0:
        if item.get('due') and _time(item['due'], 'due') < at:
            state, reason = 'needs_attention', 'time_passed'
        else:
            state = 'saved_on_phone'
    else:
        last = _time(item.get('last_attempt_at') or item['created_at'], 'last_attempt_at')
        if (at - last).total_seconds() >= UNCONFIRMED_HOURS * 3600:
            state, reason = 'needs_attention', 'not_confirmed'
        else:
            state = 'sent'
    label = LABELS[state]
    if state == 'saved_on_phone':
        label += '. %s gets it when the Mac is back' % name
    return dict(key=item['key'], agent=item['agent'], state=state, label=label, reason=reason)


def refresh_line(last_refresh, *, now, online):
    """Returns {'online', 'last_refresh', 'minutes_old', 'stale', 'label'}. last_refresh None: never loaded."""
    at = _time(now, 'now')
    if last_refresh is None:
        return dict(online=bool(online), last_refresh=None, minutes_old=None, stale=True, label='Not updated yet')
    then = _time(last_refresh, 'last_refresh')
    if then > at:
        raise ValueError('last refresh is after now')
    minutes = int((at - then).total_seconds() // 60)
    if not online:
        label = 'Offline. Last updated ' + _clock(then, at)
    elif minutes < 1:
        label = 'Updated just now'
    else:
        label = 'Updated ' + _clock(then, at)
    return dict(online=bool(online), last_refresh=last_refresh, minutes_old=minutes,
                stale=(not online) or minutes >= STALE_MINUTES, label=label)


def _queue(read_queue, scope):
    if not isinstance(scope, str) or scope not in SCOPES:
        raise ValueError('unknown scope')
    rows, seen = [], set()
    queued = read_queue()
    if not isinstance(queued, (list, tuple)):
        raise ValueError('the queue must be a list')
    for item in queued:
        _time(_item(item)['created_at'], 'created_at')
        if item['key'] in seen:
            raise ValueError('duplicate key')  # one key, one capture
        seen.add(item['key'])
        if item['agent'] not in AGENTS:
            raise ValueError('unknown agent')
        if item['agent'] in SCOPES[scope]:
            rows.append(item)
    rows.sort(key=lambda i: (i['created_at'], str(i['key'])))  # oldest first
    return rows


def queue_view(*, authorize, read_queue, now, online, last_refresh, scope='all'):
    """read_queue() -> the phone's own list of captures and messages (see state_of for the fields).
    Returns {'rows': [state_of(...)], 'counts': {state: n}, 'waiting': 'N saved on your phone' or None, 'refresh': refresh_line(...)}.
    Done rows are counted and left out of 'rows'."""
    if authorize() is not True:
        raise PermissionError('owner required')
    states = [state_of(i, now=now) for i in _queue(read_queue, scope)]
    counts = {s: sum(r['state'] == s for r in states) for s in STATES}
    n = counts['saved_on_phone']
    return dict(rows=[r for r in states if r['state'] != 'done'], counts=counts,
                waiting='%d saved on your phone' % n if n else None,
                refresh=refresh_line(last_refresh, now=now, online=online))


def reconnect_plan(*, authorize, read_queue, now, agent):
    """What may happen for one agent once the Mac is back. Call it once per agent, with that agent's own sender.
    Returns {'deliver': [keys], 'check': [keys], 'ask': [{'key', 'reason'}]}, oldest first.
    deliver: saved, never attempted, stays inside Treehouse. Hand over once, with this same key.
    check:   attempted, no receipt. Ask for the receipt by key. Do not send it again.
    ask:     needs Taylor. An outside action is never in deliver; at most its receipt is checked.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if not isinstance(agent, str) or agent not in AGENTS:
        raise ValueError('unknown agent')
    deliver, check, ask = [], [], []
    for item in _queue(read_queue, 'all'):
        if item['agent'] != agent:
            continue
        s = state_of(item, now=now)
        if s['state'] == 'saved_on_phone':
            deliver.append(item['key'])
        elif s['state'] == 'sent':
            check.append(item['key'])
        elif s['state'] == 'needs_attention':
            if s['reason'] == 'not_confirmed':
                check.append(item['key'])  # asking for a receipt is always safe
            ask.append(dict(key=item['key'], reason=s['reason']))
    return dict(deliver=deliver, check=check, ask=ask)


def after_attempt(item, *, at, receipt=None):
    """The record to save after one hand-over or receipt check. A check that learns nothing changes only the time.
    A Done receipt is final: a later failure for the same key does not undo it."""
    if receipt not in RECEIPTS:
        raise ValueError('unknown receipt')
    _time(at, 'at')
    if not isinstance(item, dict) or type(item.get('attempts', 0)) is not int or item.get('attempts', 0) < 0:
        raise ValueError('not a queued item')
    if item.get('receipt') == 'done':
        return dict(item)
    return dict(item, attempts=item.get('attempts', 0) + 1, last_attempt_at=at, receipt=receipt or item.get('receipt'))
