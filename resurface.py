"""Unmounted helper. Decides which items come back to Home later in the day.

Call it once per side: with Punch's reader and side='work', or with Caesar's
reader and side='personal'. An item from the other side is refused, so nothing
crosses. It never reads an item's contents: an item is an id, a type and a few
yes/no states. The result's 'returning' list is the shape home_select expects.

Rules (Dec 24 design review):
- By type. Unread is not the same as important: only some types return unread.
  Read is not the same as resolved: a type that needs an action returns until
  the action is taken, even after it was read.
- An item returns once: in one part of one day. It stays for that part of the
  day and does not come back again later.
- Dismiss and snooze are respected. A dismissed item never returns.
- Sent messages stay visible as one count ("Waiting on 3 replies") and return
  as their own row after a week without a reply.
- Nothing returns in the morning except a message a week without a reply.
"""
from datetime import datetime, timedelta

SIDES = ('work', 'personal')
BANDS = ('morning', 'midday', 'evening')
WAIT_DAYS = 7
LIMIT = 3  # about three a day

# type: (side, what settles it, bands it returns in while unread,
#        bands it returns in once read but not settled, card it returns into)
RULES = {
    'briefing':       ('work', 'read', ('midday',), (), 'tasks'),
    'client_news':    ('work', 'read', ('evening',), (), None),
    'funded_company': ('work', 'acted', (), ('evening',), None),
    'outreach_draft': ('work', 'acted', ('midday', 'evening'), ('midday', 'evening'), 'people'),
    'suggestion':     ('personal', 'acted', (), ('evening',), None),
    # Shown once and left alone. Listed so a caller cannot make them return.
    'news':           ('work', 'read', (), (), None),
    'reading':        ('personal', 'read', (), (), None),
}
SENT = 'sent_message'  # work side; settled by a reply
TYPES = tuple(RULES) + (SENT,)
REASONS = ('not_read', 'read_not_acted', 'not_sent', 'no_reply')


def _time(text, name):
    """Times are compared as text here, so each must be written the one way: 'YYYY-MM-DDTHH:MM'."""
    try:
        ok = isinstance(text, str) and len(text) == 16 and datetime.fromisoformat(text).isoformat(timespec='minutes') == text
    except ValueError:
        ok = False
    if not ok:
        raise ValueError(name + ' must be YYYY-MM-DDTHH:MM')
    return text


def _day(text):
    return datetime.fromisoformat(text).date().isoformat()


def _quiet(item, now):
    until = item.get('snoozed_until')
    return item.get('dismissed') is True or bool(until and now < until)


def resurface(*, authorize, read_items, side, band, now, limit=LIMIT):
    """read_items(side) -> [{'id', 'type', 'side', 'seen_at', 'read': bool, 'acted': bool,
                             'dismissed': bool, 'snoozed_until': time or None,
                             'returned': mark or None, 'replied': bool}]
    For a sent message 'seen_at' is when it was sent. Times are 'YYYY-MM-DDTHH:MM'
    text in phone local time. 'returned' is the mark this function gave when the
    item last came back; the caller saves it for every id in 'returning'.

    Returns {'returning': [{'id', 'side', 'into', 'reason', 'dismissed': False, 'snoozed_until': None}],
             'mark': 'YYYY-MM-DD/band', 'waiting': count of sent messages still inside the week,
             'held': [ids that would return but are over the limit; not marked]}.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if side not in SIDES:
        raise ValueError('unknown side')
    if band not in BANDS:
        raise ValueError('unknown band')
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError('limit must be 0 or more')
    _time(now, 'now')
    today, mark = _day(now), '%s/%s' % (_day(now), band)
    week_ago = (datetime.fromisoformat(now) - timedelta(days=WAIT_DAYS)).isoformat(timespec='minutes')

    found, waiting, seen = [], 0, set()
    items = read_items(side)
    if not isinstance(items, (list, tuple)):
        raise ValueError('items must be a list')
    for item in items:
        if not isinstance(item, dict) or any(f not in item for f in ('id', 'type', 'side', 'seen_at')):
            raise ValueError('an item is missing a field')
        if isinstance(item['id'], bool) or not isinstance(item['id'], (str, int)):
            raise ValueError('an id must be text or a whole number')
        kind = item['type']
        if not isinstance(kind, str) or kind not in TYPES:
            raise ValueError('unknown item type')
        owner = 'work' if kind == SENT else RULES[kind][0]
        if item['side'] != side or owner != side:
            raise ValueError('item belongs to the other side')
        if item['id'] in seen:
            raise ValueError('duplicate item id')
        seen.add(item['id'])
        _time(item['seen_at'], 'seen_at')
        if item.get('snoozed_until'):
            _time(item['snoozed_until'], 'snoozed_until')
        if item['seen_at'] > now:
            continue  # not shown yet
        back = item.get('returned')
        if back not in (None, mark) and kind != SENT:
            continue  # it already had its one return

        if kind == SENT:
            if item.get('replied') is True or item.get('dismissed') is True:
                continue
            if item['seen_at'] > week_ago or bool(item.get('snoozed_until') and now < item['snoozed_until']):
                waiting += 1
                continue
            if back not in (None, mark):
                waiting += 1  # returned once already; it goes back into the count
                continue
            found.append((back != mark, len(RULES), item['seen_at'], item['id'], 'people', 'no_reply'))
            continue

        _, settles, unread_bands, read_bands, into = RULES[kind]
        if _quiet(item, now) or _day(item['seen_at']) != today:
            continue  # yesterday's items lapse; they live on in Act and News
        is_read = item.get('read') is True
        if item.get('acted') is True or (settles == 'read' and is_read):
            continue
        if band not in (read_bands if is_read else unread_bands):
            continue
        reason = 'not_sent' if kind == 'outreach_draft' else 'read_not_acted' if is_read else 'not_read'
        found.append((back != mark, list(RULES).index(kind), item['seen_at'], item['id'], into, reason))

    found.sort()  # an item that is already back keeps its place ahead of a new one
    rows = [dict(id=i, side=side, into=into, reason=reason, dismissed=False, snoozed_until=None)
            for _, _, _, i, into, reason in found]
    return dict(returning=rows[:limit], mark=mark, waiting=waiting, held=[r['id'] for r in rows[limit:]])
