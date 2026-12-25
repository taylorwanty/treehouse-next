"""Unmounted helper. One format for every suggestion an agent makes, about three a day.

Call it once per side: with Punch's reader and side='work', or with Caesar's
reader and side='personal'. A suggestion from the other side is refused, so
nothing crosses. It writes no suggestion itself and reads no outside source:
the agents make suggestions in their own runs and this only checks their
shape, picks today's few and records Taylor's answer. Nothing is sent, booked,
bought or traded: "Do it" hands the one action back for the caller to open,
and anything that changes a record still waits for his confirmation there.

Rules (build plan, Dec 24: "One suggestion format"):
- Every suggestion says what, why, where it came from and as of what date,
  and offers exactly one action, plus "Review later" and "Skip".
- A suggestion missing any of those is not shown. It is listed as incomplete
  so the agent that made it can be told.
- Agents suggest, Taylor decides. An action can open, draft, add a task, set a
  reminder or ask the agent. It can never be an outside action.
- About three a day per side. What he already saw today counts toward the
  three, whatever he answered, so skipping one does not pull in a fourth.
- Taylor, Dec 25: suggested follow-ups count toward the three like any other
  suggestion. Something he has committed to is never capped: a record marked
  'committed': True is always shown, first, and uses none of the three.
- "Review later" moves it to Act, where it stays until he acts or skips. It
  does not come back as a new suggestion.
- "Skip" is final. A skipped or acted suggestion never returns.
"""
from datetime import date

SIDES = ('work', 'personal')
AGENT = {'work': 'punch', 'personal': 'caesar'}  # the same map as projects.AGENT
NAMES = {'punch': 'Punch', 'caesar': 'Caesar'}
DAILY_LIMIT = 3  # "about three a day"
STATES = ('new', 'shown', 'later', 'acted', 'skipped')
OPEN_STATES = ('new', 'shown', 'later')
CHOICES = ('act', 'review_later', 'skip')
OFFERED = ('review_later', 'skip')  # beside the one action, on every suggestion
ACTION_KINDS = ('open', 'draft', 'task', 'remind', 'ask')
NEEDED = ('what', 'why', 'source', 'as_of', 'action')
NOTE = '%s stops at three suggestions a day.'
NOTHING = 'Nothing to suggest right now.'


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


def _day(value):
    if not isinstance(value, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _side(side):
    if side not in SIDES:
        raise ValueError('unknown side')
    return side


def _own(record, side):
    if _need(record).get('side') != side:
        raise ValueError('record belongs to the other side')
    return record


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _action(action):
    """The one action, as {'kind', 'label', 'target'}, or None when it is missing or not whole.
    More than one action, or a kind this format does not have, is refused outright."""
    if action is None:
        return None
    if isinstance(action, (list, tuple)):
        raise ValueError('a suggestion offers one action')
    if not isinstance(action, dict) or action.get('kind') not in ACTION_KINDS:
        raise ValueError('unknown action')
    label = _text(action.get('label'))
    if not label:
        return None
    return dict(kind=action['kind'], label=label, target=action.get('target'))


def missing(suggestion):
    """Which of what, why, source, as_of and action a suggestion lacks, in that order.
    An empty list means it may be shown."""
    lacks = [k for k in NEEDED[:3] if not _text(_need(suggestion).get(k))]
    as_of = suggestion.get('as_of')
    if as_of is None or as_of == '':
        lacks.append('as_of')
    else:
        _day(as_of)
    if _action(suggestion.get('action')) is None:
        lacks.append('action')
    return lacks


def _row(s):
    return dict(id=s['id'], what=_text(s['what']), why=_text(s['why']), source=_text(s['source']),
                as_of=s['as_of'], kind=_text(s.get('kind')) or None, action=_action(s['action']),
                choices=list(OFFERED))


def _load(authorize, read_suggestions, side, today):
    if authorize() is not True:
        raise PermissionError('owner required')
    _side(side)
    today = _day(today)
    whole, incomplete, seen = [], [], set()
    for s in _rows(read_suggestions(side), 'suggestions'):
        _own(_need(s, 'id', 'made_on'), side)
        if s['id'] in seen:
            raise ValueError('duplicate suggestion id')
        seen.add(s['id'])
        if s.get('state') not in STATES:
            raise ValueError('unknown state')
        made_on = _day(s['made_on'])
        if made_on > today:
            raise ValueError('made in the future')
        shown_on = s.get('shown_on')
        if s['state'] == 'new':
            if shown_on is not None:
                raise ValueError('a new suggestion has not been shown')
        elif not isinstance(shown_on, str) or _day(shown_on) > today or shown_on < made_on:
            raise ValueError('shown date does not fit')
        if s.get('expires_on') is not None:
            _day(s['expires_on'])
        if s.get('committed') is not None and not isinstance(s['committed'], bool):
            raise ValueError('committed must be True or False')
        lacks = missing(s)
        if lacks:
            if s['state'] in OPEN_STATES:
                incomplete.append(dict(id=s['id'], missing=lacks))
            continue
        if s['as_of'] > today:
            raise ValueError('as of a date in the future')
        whole.append(s)
    incomplete.sort(key=lambda r: str(r['id']))
    return today, whole, incomplete


def todays_suggestions(*, authorize, read_suggestions, side, today, limit=DAILY_LIMIT):
    """read_suggestions(side) -> [{'id', 'side', 'what', 'why', 'source', 'as_of': date, 'kind': text or None,
                                   'action': {'kind': one of ACTION_KINDS, 'label', 'target'},
                                   'made_on': date, 'state': 'new'|'shown'|'later'|'acted'|'skipped',
                                   'shown_on': date or None, 'expires_on': date or None,
                                   'committed': True for something he has committed to, else absent or False}]

    Returns {'side', 'agent',
             'show': [{'id', 'what', 'why', 'source', 'as_of', 'kind', 'action': {'kind', 'label', 'target'},
                       'choices': ['review_later', 'skip']}],
             'mark_shown': [ids shown for the first time; the caller saves state 'shown' and shown_on today],
             'waiting': whole suggestions held for another day, 'later': count now in Act,
             'incomplete': [{'id', 'missing': [...]}], 'limit', 'note', 'nothing': text when 'show' is empty}.

    Still-open ones he was shown today come first, then new ones, newest first.
    What he has committed to comes before both, is never held back by the limit and uses none of it;
    its row carries 'committed': True. It still leaves once he acts on it or skips it.
    """
    today, whole, incomplete = _load(authorize, read_suggestions, side, today)
    if not isinstance(limit, int) or isinstance(limit, bool) or not 0 <= limit <= DAILY_LIMIT:
        raise ValueError('limit must be 0 to %d' % DAILY_LIMIT)
    later = sum(1 for s in whole if s['state'] == 'later')
    promised = [s for s in whole if s.get('committed') is True and s['state'] in ('new', 'shown')]
    whole = [s for s in whole if s.get('committed') is not True]
    used = sum(1 for s in whole if s.get('shown_on') == today)
    carried = [s for s in whole if s['state'] == 'shown' and s['shown_on'] == today]
    fresh = [s for s in whole if s['state'] == 'new' and not (s.get('expires_on') and s['expires_on'] < today)]
    # A suggestion shown on an earlier day and never answered is offered again like a new one.
    fresh += [s for s in whole if s['state'] == 'shown' and s['shown_on'] < today
              and not (s.get('expires_on') and s['expires_on'] < today)]
    for rows in (promised, carried, fresh):
        rows.sort(key=lambda s: str(s['id']))
        rows.sort(key=lambda s: s['made_on'], reverse=True)
    room = max(0, limit - used)
    picked = fresh[:room]
    agent = AGENT[side]
    show = [dict(_row(s), committed=True) for s in promised] + [_row(s) for s in carried[:limit] + picked]
    first_time = [s['id'] for s in promised if s.get('shown_on') != today]
    return dict(side=side, agent=agent, show=show, mark_shown=first_time + [s['id'] for s in picked],
                waiting=len(fresh) - len(picked), later=later,
                incomplete=incomplete, limit=limit, note=NOTE % NAMES[agent], nothing=None if show else NOTHING)


def later_list(*, authorize, read_suggestions, side, today):
    """What he marked "Review later", for Act. Oldest first, so nothing sinks.
    Returns [{... the same row as 'show' ..., 'shown_on'}]. These do not count toward the daily three."""
    today, whole, _ = _load(authorize, read_suggestions, side, today)
    rows = sorted((s for s in whole if s['state'] == 'later'), key=lambda s: str(s['id']))
    rows.sort(key=lambda s: s['shown_on'])
    return [dict(_row(s), shown_on=s['shown_on']) for s in rows]


def respond(suggestion, choice, *, side, today):
    """Taylor's own tap on one suggestion: 'act', 'review_later' or 'skip'.
    Returns the change for the caller to save: {'id', 'state', 'answered_on'}, and for 'act' also
    'action': the one action, for the caller to open. Opening is all that happens here; a draft is
    still his to send and a record change still asks him. Returns None for "Review later" on a
    suggestion that is already in Act."""
    _own(_need(suggestion, 'id'), _side(side))
    today = _day(today)
    if not isinstance(choice, str) or choice not in CHOICES:
        raise ValueError('unknown choice')
    state = suggestion.get('state')
    if state not in STATES:
        raise ValueError('unknown state')
    if state not in ('shown', 'later'):
        raise ValueError('only a suggestion he has seen can be answered')
    if missing(suggestion):
        raise ValueError('the suggestion is incomplete')
    if choice == 'review_later':
        return None if state == 'later' else dict(id=suggestion['id'], state='later', answered_on=today)
    if choice == 'skip':
        return dict(id=suggestion['id'], state='skipped', answered_on=today)
    return dict(id=suggestion['id'], state='acted', answered_on=today, action=_action(suggestion['action']))
