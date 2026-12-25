"""Unmounted Punch reader. Quarterly calls and investor check-ins that come up by themselves when due.

Work side only: never call this from a Caesar route.

Rules (Dec 24 prototype, Portfolio: "Quarterly calls and investor check-ins come
up by themselves when they're due"; queued from the build spec's gaps):
- From each client's last call and last investor check-in, works out when the
  next is due and whether it is late, due, due soon or not due yet.
- What is due or late comes up as an item in client_items.py's shape
  ('quarterly_call', 'investor_check_in'), for the caller to save. Nothing is
  written here, and nothing is sent to the client or the investor.
- One open item per client per kind. A client who already has one open gets no
  second, and an item that was already raised for the same due date is never
  raised again, done or not.
- A client with no date on record is said to have none. No date is made up.

Taylor, Dec 25: portfolio company calls and their investor calls are both
required every quarter, so both kinds are due three months after the last one.
A client with no investor check-in on record gets one raised, once, with no
due date, because none is known.
"""
import re
from datetime import date, timedelta

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

KINDS = ('quarterly_call', 'investor_check_in')  # two of client_items.KINDS; tested to agree
TITLES = dict(quarterly_call='Quarterly call', investor_check_in='Investor check-in')
LAST = dict(quarterly_call='last_call', investor_check_in='last_investor_check_in')
MONTHS = dict(quarterly_call=3, investor_check_in=3)  # both every quarter (Taylor, Dec 25)
NO_DATE = 'none_on_record'  # where the due date goes in the key of an item raised without one
RAISED_WITHOUT_A_DATE = ('investor_check_in',)  # no record of one: raised once, with no due date (Taylor, Dec 25)
DUE_DAYS = 14    # "due" from this many days before the date
SOON_DAYS = 30   # "due soon" from this many days before the date
STATUSES = ('late', 'due', 'due_soon', 'not_due', 'no_record')
COMES_UP = ('late', 'due')
OPEN_MOVES = ('you', 'them', 'stalled')
MOVES = OPEN_MOVES + ('done', 'passed')
_ORDER = {s: n for n, s in enumerate(STATUSES)}


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _day(value, name):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError(name + ' must be a date, YYYY-MM-DD')
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(name + ' must be a real date, YYYY-MM-DD') from None


def _id(value):
    """A company id as it is compared: a stray space around it does not make a second company."""
    return value.strip() if isinstance(value, str) else value


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(name + ' required')
    return value.strip()


def add_months(day, months):
    """The same day of the month, that many months on; the month's last day when it has no such day
    (Nov 30 and three months is Feb 28). day: 'YYYY-MM-DD'. Returns 'YYYY-MM-DD'."""
    try:
        d = _day(day, 'day')
        if isinstance(months, bool) or not isinstance(months, int) or months < 1:
            raise ValueError('months must be a whole number, 1 or more')
        year, month = divmod(d.year * 12 + d.month - 1 + months, 12)
        first_of_next = date(year + (month == 11), (month + 1) % 12 + 1, 1)
        return date(year, month + 1, min(d.day, (first_of_next - timedelta(days=1)).day)).isoformat()
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def key_for(company_id, kind, due_by):
    """What makes a raised item the same one: the client, the kind and the date it was due by."""
    try:
        return '%s:%s:%s' % (company_id, kind, due_by)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _row(client, kind, today, open_ids):
    last, since = client.get(LAST[kind]), client.get('client_since')
    start, counted_from = (last, 'last') if last else (None, None)
    if start is None and kind == 'quarterly_call' and since:
        start, counted_from = since, 'client_since'  # a new client's first call counts from the day they became one
    row = dict(last=last, counted_from=counted_from, due_by=None, status='no_record', days_late=0, weeks_late=0,
               open_item=open_ids[0] if open_ids else None)
    if start is None:
        return row
    if _day(start, LAST[kind] if last else 'client_since') > today:
        raise ValueError('a date on record is after today')
    due_by = add_months(start, MONTHS[kind])
    left = (date.fromisoformat(due_by) - today).days
    row.update(due_by=due_by, status='late' if left < 0 else 'due' if left <= DUE_DAYS
               else 'due_soon' if left <= SOON_DAYS else 'not_due')
    if left < 0:
        row.update(days_late=-left, weeks_late=-left // 7)
    return row


def cadence(*, authorize, read_clients, read_items, today):
    """read_clients() -> [{'company_id', 'name', 'client_since': 'YYYY-MM-DD' or None,
                           'last_call': 'YYYY-MM-DD' or None, 'last_investor_check_in': 'YYYY-MM-DD' or None}]
    read_items() -> client_items.py's items: [{'id', 'company_id', 'kind', 'title', 'move',
                                               'key': on an item raised from here}]
    today: 'YYYY-MM-DD'

    Returns {'today',
             'clients': [{'company_id', 'name', 'quarterly_call': row, 'investor_check_in': row}],
             'new_items': [{'company_id', 'kind', 'title', 'move': 'you', 'due': date, or None for an
                            investor check-in with none on record, 'key', 'raised_on'}],
             'counts': {'late', 'due', 'due_soon'}}
    row: {'last', 'counted_from': 'last' | 'client_since' | None, 'due_by', 'status', 'days_late',
          'weeks_late', 'open_item': the id of the open item of that kind, or None}
    Clients: the one furthest behind first. new_items have no id; the caller gives each one when saving.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        day = _day(today, 'today')
        open_ids, raised = {}, set()
        seen = set()
        for i in read_items():
            _work(i)
            if i['id'] in seen:
                raise ValueError('duplicate item id')
            seen.add(i['id'])
            if i['move'] not in MOVES:
                raise ValueError('unknown move')
            if i['kind'] not in KINDS:
                continue
            if i.get('key'):
                raised.add(i['key'])
            if i['move'] in OPEN_MOVES:
                open_ids.setdefault((_id(i['company_id']), i['kind']), []).append(i['id'])
        clients, new_items, counts = [], [], dict(late=0, due=0, due_soon=0)
        names = set()
        for c in read_clients():
            _work(c)
            company_id, name = _text(c.get('company_id'), 'company_id'), _text(c.get('name'), 'name')
            if company_id in names:
                raise ValueError('duplicate client')
            names.add(company_id)
            out = dict(company_id=company_id, name=name)
            for kind in KINDS:
                row = out[kind] = _row(c, kind, day, open_ids.get((company_id, kind), []))
                if row['status'] in counts:
                    counts[row['status']] += 1
                key = key_for(company_id, kind, row['due_by'] or NO_DATE)
                comes_up = row['status'] in COMES_UP or (row['status'] == 'no_record' and kind in RAISED_WITHOUT_A_DATE)
                if comes_up and row['open_item'] is None and key not in raised:
                    new_items.append(dict(company_id=company_id, kind=kind, title=TITLES[kind], move='you',
                                          due=row['due_by'], key=key, raised_on=today))
            clients.append(out)
        clients.sort(key=lambda c: (min(_ORDER[c[k]['status']] for k in KINDS),
                                    -max(c[k]['days_late'] for k in KINDS), c['name'].lower(), c['company_id']))
        new_items.sort(key=lambda i: (i['due'] or '9999-12-31', i['company_id'], KINDS.index(i['kind'])))  # dated ones first
        return dict(today=today, clients=clients, new_items=new_items, counts=counts)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
