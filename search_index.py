"""Unmounted helper. Search for the kinds of record the Dec 24 design adds, and one list for the sheet.

Search already exists in the app. On Dec 18 the dashboard mounts a work search
(`release/universal_search.py`: people, notes, companies, portfolio companies,
prospects, investor firms, partners, events, tasks, editions) and a separate
personal search (`release/personal_search.py`: titles and tasks). This piece
does not search any of those again. It adds only what is new:

- find_new(): the kinds the new modules bring, which the existing searches do
  not know: colleagues, deals, clients and trips on the work side; trips and
  family on the personal side. Its reply has the work search's own shape, so
  the rows can sit beside the ones Punch already returns.
- one_list(): the rule for the one search sheet. The switch decides which
  sides are shown, and the answers the two sides gave are put in one order.

Call find_new() once per side: with Punch's reader and side='work', or with
Caesar's reader and side='personal'. A record of the other side is refused,
so nothing crosses. one_list() is for the display layer, where both sides are
already on screen; neither agent is handed the other's rows by it.

Rules (Dec 24 prototype, the search sheet; Dec 12 decisions on the switch):
- All is a display scope, not a data scope. In Work nothing personal is
  searched or shown, and the reverse.
- It finds by name and by the short line under the name, as the prototype
  does. It never reads a note, a deal's notes or anything a page holds.
- "No matches." means every kind was read and nothing fit. A kind that could
  not be read is listed, and never passed off as no matches.
- Fewer than two characters searches nothing.
- Finding a record opens its page. Nothing here changes a record.
"""
import re

SIDES = ('work', 'personal')
SCOPES = ('all', 'work', 'personal')
AGENT = {'work': 'punch', 'personal': 'caesar'}  # the same map as projects.AGENT
NEW_KINDS = {'work': ('colleague', 'deal', 'client', 'trip'), 'personal': ('trip', 'family')}
MIN_QUERY, MAX_QUERY = 2, 120          # the existing work search's limits
MAX_TEXT = 300                         # a longer name or line is left out, as the existing search does
LIMIT = 50                             # the existing work search's ceiling
NO_MATCHES = 'No matches.'
PARTLY = 'Some of Treehouse could not be searched just now.'
UNAVAILABLE = 'Search unavailable'
_CONTROL = re.compile(r'[\x00-\x1f\x7f-\x9f]')


def _side(side):
    if side not in SIDES:
        raise ValueError('unknown side')
    return side


def normalize(query):
    """The query as it is matched: lower case, single spaces. Raises ValueError for one that is
    not text, is longer than 120 characters or holds control characters."""
    if not isinstance(query, str) or len(query) > MAX_QUERY or _CONTROL.search(query):
        raise ValueError('query must be plain text, 120 characters at most')
    return ' '.join(query.casefold().split())


def in_scope(scope):
    """Which sides the switch shows: both for All, one otherwise."""
    if scope not in SCOPES:
        raise ValueError('unknown scope')
    return SIDES if scope == 'all' else (scope,)


def rank(row, query):
    """The existing work search's order: the exact name, then names that start with the query,
    then names that hold it; here a match in the line under the name comes last."""
    if not isinstance(row, dict) or any(f not in row for f in ('title', 'kind', 'id')) or not isinstance(query, str):
        raise ValueError('a row needs its title, kind and id, and the query is text')
    title = normalize(row['title'])
    place = 0 if title == query else 1 if title.startswith(query) else 2 if query in title else 3
    return (place, title, row['kind'], str(row['id']))


def _usable(value, needed):
    """A name or line that can be shown: plain text of 300 characters at most."""
    if value is None and not needed:
        return True
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= MAX_TEXT
            and not _CONTROL.search(value))


def _row(raw, kind, side):
    """One checked row, or None for one that cannot be shown."""
    if not isinstance(raw, dict):
        raise ValueError('a record must be a dictionary')
    if raw.get('side') != side:
        raise ValueError('record belongs to the other side')
    ident = raw.get('id')
    if not isinstance(ident, (str, int)) or isinstance(ident, bool) or ident == '':
        return None
    if not _usable(raw.get('title'), True) or not _usable(raw.get('detail'), False):
        return None
    detail = raw.get('detail')
    return dict(kind=kind, id=ident, title=' '.join(raw['title'].split()),
                detail=' '.join(detail.split()) if detail else None, target='%s:%s' % (kind, ident))


def _fits(row, query):
    return query in normalize(row['title']) or (row['detail'] is not None and query in normalize(row['detail']))


def find_new(*, authorize, read_records, side, query, limit=LIMIT):
    """read_records(side, kind) -> [{'id', 'side', 'title', 'detail': text or None}], or None when
    that kind could not be read. kind is one of NEW_KINDS[side]. 'title' is the name shown and
    'detail' the short line under it (an office, a stage, a place and dates).

    Returns {'side', 'agent', 'query': as matched, 'state': 'available' or 'too_short',
             'items': [{'kind', 'id', 'title', 'detail', 'target': '<kind>:<id>'}],
             'more': matches beyond the limit, 'unavailable': [kinds that could not be read],
             'left_out': rows that could not be shown}.
    'items' and 'unavailable' are the existing work search's fields. An empty 'items' with an
    empty 'unavailable' is a true "no matches".
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    _side(side)
    query = normalize(query)
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= LIMIT:
        raise ValueError('limit must be 1 to %d' % LIMIT)
    reply = dict(side=side, agent=AGENT[side], query=query, state='available', items=[], more=0,
                 unavailable=[], left_out=0)
    if len(query) < MIN_QUERY:
        reply['state'] = 'too_short'
        return reply
    found = []
    for kind in NEW_KINDS[side]:
        rows = read_records(side, kind)
        if rows is None:
            reply['unavailable'].append(kind)
            continue
        seen = set()
        if not isinstance(rows, (list, tuple)):
            raise ValueError('records must be a list')
        for raw in rows:
            row = _row(raw, kind, side)
            if row is None:
                reply['left_out'] += 1
                continue
            if row['id'] in seen:
                raise ValueError('duplicate id')
            seen.add(row['id'])
            if _fits(row, query):
                found.append(row)
    found.sort(key=lambda row: rank(row, query))
    reply['items'], reply['more'] = found[:limit], max(0, len(found) - limit)
    return reply


def one_list(parts, *, scope, query, limit=LIMIT):
    """The one list the search sheet shows, limited to the switch.

    parts: [{'side', 'items': [{'kind', 'id', 'title', 'detail'}], 'unavailable': [kinds]}]: what
    each search answered, each stamped with its side. That is the existing work search's reply,
    the existing personal search's hits, and find_new()'s reply for each side shown. A part whose
    side the switch does not show is refused, never quietly dropped: it should not have been asked.

    Returns {'scope', 'query', 'sides': the sides shown,
             'items': [{'side', 'kind', 'id', 'title', 'detail', 'target'}],
             'more': count beyond the limit,
             'unavailable': [{'side', 'kind'}],
             'message': None, 'No matches.', 'Search unavailable' or a line saying part was not searched}.
    The same record answered twice (same side, kind and id) is listed once.
    """
    sides = in_scope(scope)
    query = normalize(query)
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= LIMIT:
        raise ValueError('limit must be 1 to %d' % LIMIT)
    rows, missing, seen, answered = [], [], set(), set()
    if not isinstance(parts, (list, tuple)):
        raise ValueError('parts must be a list')
    for part in parts:
        if not isinstance(part, dict) or not all(isinstance(part.get(f) or (), (list, tuple)) for f in ('unavailable', 'items')):
            raise ValueError('each part is one side\'s answer')
        side = _side(part.get('side'))
        if side not in sides:
            raise ValueError('a %s answer does not belong in this scope' % side)
        answered.add(side)
        for kind in part.get('unavailable') or ():
            if not isinstance(kind, str):
                raise ValueError('a kind is text')
            if dict(side=side, kind=kind) not in missing:
                missing.append(dict(side=side, kind=kind))
        for raw in part.get('items') or ():
            if not isinstance(raw, dict) or not isinstance(raw.get('kind'), str):
                raise ValueError('a found row needs its kind')
            if raw.get('side', side) != side:
                raise ValueError('record belongs to the other side')
            kind = raw['kind']
            row = _row(dict(raw, side=side), kind, side)
            if row is None or (side, kind, row['id']) in seen:
                continue
            seen.add((side, kind, row['id']))
            rows.append(dict(row, side=side))
    if len(query) < MIN_QUERY:
        rows = []
    rows.sort(key=lambda row: (rank(row, query), row['side']))
    for side in sides:
        if side not in answered:
            missing.append(dict(side=side, kind=None))  # that side gave no answer at all
    shown = rows[:limit]
    if shown or len(query) < MIN_QUERY:
        message = None
    elif not missing:
        message = NO_MATCHES
    elif not answered:
        message = UNAVAILABLE
    else:
        message = PARTLY
    return dict(scope=scope, query=query, sides=list(sides), items=shown, more=max(0, len(rows) - limit),
                unavailable=missing, message=message)
