"""Unmounted Punch helper. Outreach under Act: drafts, sent, waiting for a reply.

Work side only. Nothing is sent here, and it cannot see his texts, LinkedIn or
work email: Taylor says when a message was sent and when someone replied. Each
function either lists what the reader gave it or hands back one change for the
caller to save. It never reads a message's words.

Rules (Taylor's round one feedback and the Dec 24 design review):
- Outreach flows into Act. A draft stays listed until he sends it or lets it go.
- A sent message stays visible, inside one collapsed row: "Waiting on 3 replies".
- After a week without a reply it comes back to the top as its own row and
  offers a nudge. It stays there until he answers it: got a reply, a nudge
  sent, or let it go.
- One live message per person: a newer sent message replaces the older one.
"""
from datetime import date, timedelta

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

WAIT_DAYS = 7  # the same week as resurface.WAIT_DAYS
STATES = ('draft', 'sent', 'replied', 'closed')
CHANNELS = ('text', 'email', 'linkedin')
WRITERS = ('you', 'punch')
NOTE = ('Treehouse can\u2019t see your texts, LinkedIn or work email, '
        'so you tell it when someone replies.')


def _day(value):
    if not isinstance(value, str):
        raise ValueError('a date is needed')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return day


def _days(n):
    return '1 day' if n == 1 else '%d days' % n


def _records(authorize, read_outreach, today):
    """Owner first, then the reader. Returns ({id: record}, today as a date)."""
    if authorize() is not True:
        raise PermissionError('owner required')
    today = _day(today)
    out = {}
    for r in read_outreach():
        if r.get('side') != 'work':
            raise ValueError('work records only')
        if r['id'] in out:
            raise ValueError('duplicate id')
        if r['state'] not in STATES:
            raise ValueError('unknown state')
        if r['channel'] not in CHANNELS:
            raise ValueError('unknown channel')
        if not r.get('person'):
            raise ValueError('a message needs a person')
        if r['state'] == 'draft':
            if r.get('drafted_by') not in WRITERS:
                raise ValueError('unknown writer')
            if r.get('sent_on') is not None:
                raise ValueError('a draft has no sent date')
        elif r['state'] in ('sent', 'replied') and _day(r.get('sent_on')) > today:
            raise ValueError('sent date is in the future')
        out[r['id']] = r
    return out, today


def _live_sent(records):
    """The newest sent message per person; an older one to the same person is replaced."""
    live = {}
    for r in sorted(records.values(), key=lambda r: (r['sent_on'] or '', r['id'])):
        if r['state'] == 'sent':
            live[r['person']] = r
    return sorted(live.values(), key=lambda r: (r['sent_on'], r['id']))


def _one(records, id, states):
    if id not in records:
        raise LookupError('no such message')
    if records[id]['state'] not in states:
        raise ValueError('not possible from %s' % records[id]['state'])
    return records[id]


def outreach_list(*, authorize, read_outreach, today):
    """read_outreach() -> [{'id', 'side': 'work', 'person': id, 'channel': 'text'|'email'|'linkedin',
                            'state': 'draft'|'sent'|'replied'|'closed', 'drafted_by': 'you'|'punch',
                            'sent_on': date or None, 'nudge_of': id or None}]
    today and sent_on are 'YYYY-MM-DD' in phone local time.

    Returns {'no_reply': [{'id', 'person', 'channel', 'line', 'sent_on', 'days': since sent,
                           'nudge_draft': id or None}],            oldest first; these sit at the top
             'drafts': [{'id', 'person', 'channel', 'line', 'drafted_by', 'nudge_of'}],
             'waiting': {'count', 'label': "Waiting on 3 replies" or None, 'collapsed': True,
                         'rows': [{'id', 'person', 'channel', 'line', 'sent_on', 'comes_back_on'}]},
             'sent_today': count, 'note'}.
    """
    try:
        records, today = _records(authorize, read_outreach, today)
        drafts = [r for r in records.values() if r['state'] == 'draft']
        nudges = {r['nudge_of']: r['id'] for r in drafts if r.get('nudge_of')}
        late, waiting = [], []
        for r in _live_sent(records):
            days = (today - _day(r['sent_on'])).days
            same = dict(id=r['id'], person=r['person'], channel=r['channel'], sent_on=r['sent_on'])
            if days >= WAIT_DAYS:
                late.append(dict(same, line='No reply. Send a nudge?', days=days, nudge_draft=nudges.get(r['id'])))
            else:
                back = _day(r['sent_on']) + timedelta(days=WAIT_DAYS)
                when = 'today' if days == 0 else _days(days) + ' ago'
                waiting.append(dict(same, comes_back_on=back.isoformat(),
                                    line='Sent %s \u00b7 Comes back in %s' % (when, _days(WAIT_DAYS - days))))
        waiting.sort(key=lambda w: (w['comes_back_on'], w['id']))
        n = len(waiting)
        return dict(
            no_reply=late,
            drafts=[dict(id=r['id'], person=r['person'], channel=r['channel'], drafted_by=r['drafted_by'],
                         nudge_of=r.get('nudge_of'),
                         line='%s %s message' % ('Punch drafted a' if r['drafted_by'] == 'punch' else 'Your',
                                                 'LinkedIn' if r['channel'] == 'linkedin' else r['channel']))
                    for r in drafts],
            waiting=dict(count=n, collapsed=True, rows=waiting,
                         label=None if n == 0 else 'Waiting on 1 reply' if n == 1 else 'Waiting on %d replies' % n),
            sent_today=sum(1 for r in records.values()
                           if r['state'] in ('sent', 'replied') and r['sent_on'] == today.isoformat()),
            note=NOTE)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def mark_sent(*, authorize, read_outreach, id, today):
    """Taylor says he sent a draft himself. Nothing is sent here.
    Returns {'id', 'state': 'sent', 'sent_on', 'comes_back_on', 'closes': [ids], 'toast'}.
    'closes' lists earlier sent messages to the same person that this one replaces; a nudge
    also closes the message it follows, so the week starts again."""
    try:
        records, today = _records(authorize, read_outreach, today)
        r = _one(records, id, ('draft',))
        closes = sorted(x['id'] for x in records.values() if x['state'] == 'sent' and x['person'] == r['person'])
        return dict(id=id, state='sent', sent_on=today.isoformat(),
                    comes_back_on=(today + timedelta(days=WAIT_DAYS)).isoformat(), closes=closes,
                    toast='Tracked. Comes back in a week.')
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def mark_replied(*, authorize, read_outreach, id, today):
    """Taylor says they replied. Returns {'id', 'state': 'replied', 'replied_on', 'closes': [ids]}.
    A nudge still in draft for this message is closed with it."""
    try:
        records, today = _records(authorize, read_outreach, today)
        _one(records, id, ('sent',))
        return dict(id=id, state='replied', replied_on=today.isoformat(), closes=_nudges(records, id))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def let_go(*, authorize, read_outreach, id, today):
    """"Let it go" on a draft or a sent message. Returns {'id', 'state': 'closed', 'closes': [ids]}."""
    try:
        records, today = _records(authorize, read_outreach, today)
        _one(records, id, ('draft', 'sent'))
        return dict(id=id, state='closed', closes=_nudges(records, id))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _nudges(records, id):
    return sorted(r['id'] for r in records.values() if r['state'] == 'draft' and r.get('nudge_of') == id)


def propose_nudge(*, authorize, read_outreach, id, today):
    """"Draft a nudge" on a sent message. Hands back an empty draft for Punch to write and the caller
    to save; nothing is written or sent here.
    Returns {'side': 'work', 'person', 'channel', 'state': 'draft', 'drafted_by': 'punch',
             'sent_on': None, 'nudge_of': id}. One nudge at a time per message."""
    try:
        records, today = _records(authorize, read_outreach, today)
        r = _one(records, id, ('sent',))
        if _nudges(records, id):
            raise ValueError('a nudge is already drafted')
        return dict(side='work', person=r['person'], channel=r['channel'], state='draft', drafted_by='punch',
                    sent_on=None, nudge_of=id)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
