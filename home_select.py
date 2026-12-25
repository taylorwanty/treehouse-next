"""Unmounted display helper. Decides which cards Home shows, and in what order.

It only orders and trims. It never reads card contents: a card is a kind, a
side and an optional lead story id. Work cards come from Punch's reader and
personal cards from Caesar's reader; this function hands neither side's cards
to the other. In 'work' scope no personal card is returned, and the reverse.

Rules (Dec 24 design review):
- Time of day sets the order. Morning leads with the Briefing.
- Six cards is a ceiling, not a target. Empty cards are left out.
- One headline at a time. It counts toward the six, expires, leaves once read,
  and is not shown above a Briefing that already leads with the same story.
- Taylor, Dec 25: morning until 11:00 AM, midday until 5:00 PM, then evening.
  In the morning a headline shows only if it is newer than the Briefing; when
  the Briefing card does not say when it was written, the headline waits.
- A returning item goes inside a card that is already showing, or into one
  'returning' card. It never adds a seventh card: the lowest card gives way.
"""
from datetime import datetime

CEILING = 6
SCOPES = ('all', 'work', 'personal')
SIDES = ('work', 'personal', 'both')
BANDS = ('morning', 'midday', 'evening')

# Top to bottom, taken from the prototype's Home at each time of day.
ORDER = {
    'morning': ('briefing', 'headline', 'tasks', 'today', 'deals', 'people', 'reading', 'habits'),
    'midday': ('headline', 'returning', 'next', 'deals', 'nudge', 'recap', 'tasks', 'people', 'habits'),
    'evening': ('headline', 'returning', 'tomorrow', 'reading', 'people', 'needs_booking', 'habits'),
}
KINDS = frozenset(k for order in ORDER.values() for k in order) - {'headline', 'returning'}
WORK_SCOPE_ONLY = frozenset({'deals'})  # in 'all' scope deals are one line inside tasks


def band(hour, morning_ends=11, evening_starts=17, day_starts=5):
    """Hour 0 to 23, phone local time. Before day_starts counts as evening."""
    if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
        raise ValueError('hour must be 0 to 23')
    if day_starts <= hour < morning_ends:
        return 'morning'
    if morning_ends <= hour < evening_starts:
        return 'midday'
    return 'evening'


def _visible(side, scope):
    if side not in SIDES:
        raise ValueError('unknown side')
    return scope == 'all' or side == 'both' or side == scope


def _time(text, name):
    """Times are compared as text here, so each must be written the one way: 'YYYY-MM-DDTHH:MM'."""
    try:
        ok = isinstance(text, str) and len(text) == 16 and datetime.fromisoformat(text).isoformat(timespec='minutes') == text
    except ValueError:
        ok = False
    if not ok:
        raise ValueError(name + ' must be YYYY-MM-DDTHH:MM')
    return text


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


def pick_headline(headlines, *, now, scope):
    """headlines: [{'id', 'side', 'at', 'expires', 'read', 'confirmed'}], times as
    sortable 'YYYY-MM-DDTHH:MM' text. Returns the newest live one, or None."""
    _time(now, 'now')
    for h in _rows(headlines, 'headlines'):
        _time(_need(h, 'id', 'side', 'at', 'expires')['at'], 'at')
        _time(h['expires'], 'expires')
    live = [h for h in headlines
            if _visible(h['side'], scope) and not h.get('read') and h['at'] <= now < h['expires']]
    return max(live, key=lambda h: (h['at'], h['id'])) if live else None


def select_home(*, authorize, read_cards, hour, now, scope='all', headlines=(), returning=()):
    """read_cards(scope) -> [{'kind', 'side', 'empty': bool, 'lead_story': id or None,
                              'at': on the briefing card, when the Briefing was written, or None}]
    returning: [{'id', 'side', 'into': card kind or None, 'dismissed': bool, 'snoozed_until': time or None}]
    Returns {'band', 'cards': [{'kind', 'rows': [returning ids]}], 'headline': id or None,
             'gave_way': [kinds dropped to keep six]}.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if scope not in SCOPES:
        raise ValueError('unknown scope')
    when = band(hour)
    cards = {}
    for c in _rows(read_cards(scope), 'cards'):
        kind = _need(c, 'kind', 'side')['kind']
        if not isinstance(kind, str) or kind not in KINDS:
            raise ValueError('unknown card kind')
        if kind in cards:
            raise ValueError('duplicate card kind')
        if not _visible(c['side'], scope) or c.get('empty'):
            continue
        if kind in WORK_SCOPE_ONLY and scope != 'work':
            continue
        cards[kind] = c

    chosen = [dict(kind=k, rows=[]) for k in ORDER[when] if k in cards]

    headline = pick_headline(headlines, now=now, scope=scope)
    leads = chosen and chosen[0]['kind'] == 'briefing' and headline is not None \
        and cards['briefing'].get('lead_story') == headline['id']
    if leads:
        headline = None
    if headline is not None and when == 'morning' and 'briefing' in cards:
        written = cards['briefing'].get('at')
        if written is None or not headline['at'] > _time(written, 'at'):
            headline = None  # in the morning only a headline newer than the Briefing shows
    if headline is not None:
        chosen.append(dict(kind='headline', rows=[], confirmed=headline.get('confirmed') is True))

    loose, seen = [], set()
    for r in _rows(returning, 'returning'):
        if _need(r, 'id', 'side')['id'] in seen:
            continue  # an item returns once
        seen.add(r['id'])
        if r.get('snoozed_until'):
            _time(r['snoozed_until'], 'snoozed_until')
        if r.get('dismissed') or (r.get('snoozed_until') and now < r['snoozed_until']):
            continue
        if not _visible(r['side'], scope) or r['side'] == 'both':
            continue  # a returning item always belongs to one side
        home = next((c for c in chosen if c['kind'] == r.get('into')), None)
        (home['rows'] if home else loose).append(r['id'])
    if loose:
        chosen.append(dict(kind='returning', rows=loose))

    place = {k: i for i, k in enumerate(ORDER[when])}
    chosen.sort(key=lambda c: place.get(c['kind'], len(place)))
    gave_way = [c['kind'] for c in chosen[CEILING:]]
    return dict(band=when, cards=chosen[:CEILING],
                headline=headline['id'] if headline else None, gave_way=gave_way)
