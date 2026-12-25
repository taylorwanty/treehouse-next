"""Unmounted helper. Turns a reminder that mentions a trip into a proposed plan.

Call it once per side: with Punch's readers and side='work', or with Caesar's
readers and side='personal'. A trip or lesson from the other side is refused,
so nothing crosses. It books nothing, sends nothing and saves nothing: every
result is a proposal for Taylor, and the caller saves only what he confirms.

Rules (Dec 24 design review):
- A reminder that mentions a trip offers "Start a trip plan".
- If the trip already exists, that trip is opened. A second one is never made.
- The plan follows Taylor's usual checklist: flights, hotel, meetings set up.
  Dates from a reminder are tentative until he sets them.
- On the last day of a trip he is asked once what worked and what to change.
  The prompt can be dismissed and is not repeated.
- He checks his answers before they are saved. Saved lessons shape the next
  plan, and the plan says which lesson it used.
- Taylor, Dec 25: the trip page may show plain links that open Delta and
  Marriott. Links only: each is the site's front page, with nothing about the
  trip in it, and nothing here books or buys. A price shows only with the time
  it was checked.
"""
from datetime import date, datetime, timedelta

SIDES = ('work', 'personal')
# Taylor's usual checklist (decision, Dec 24). Personal trips have no meetings step.
STEPS = {'work': ('flights', 'hotel', 'meetings'), 'personal': ('flights', 'hotel')}
LABELS = {'flights': 'Flights', 'hotel': 'Hotel', 'meetings': 'Meetings set up'}
OPEN_STATES = ('idea', 'planned')
STATES = OPEN_STATES + ('over', 'cancelled')
LESSON_KINDS = ('keep', 'change')
MAX_LESSONS = 3
# The two plain links on a trip page (Taylor, Dec 25). The address is fixed: no city, date or name goes into it.
LINKS = {'flights': dict(label='Open Delta', url='https://www.delta.com/'),
         'hotel': dict(label='Open Marriott', url='https://www.marriott.com/')}
TRIP_WORDS = ('trip', 'fly', 'flying', 'flight', 'flights', 'travel', 'traveling', 'travelling', 'visit', 'visiting')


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


def _place(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('a trip needs a place')
    return ' '.join(value.split()).casefold()


def _side(side):
    if side not in SIDES:
        raise ValueError('unknown side')
    return side


def _own(record, side):
    if _need(record).get('side') != side:
        raise ValueError('record belongs to the other side')
    return record


def mentions_trip(text):
    """True when a reminder's words suggest a trip. Only decides whether to
    offer "Start a trip plan"; the agent works out the place and dates."""
    if not isinstance(text, str):
        return False
    words = ''.join(ch if ch.isalpha() else ' ' for ch in text.lower()).split()
    return any(w in TRIP_WORDS for w in words)


def _window(idea):
    """(first day, last day) the idea could cover, or None when no date is known."""
    start, end, week = idea.get('start'), idea.get('end'), idea.get('week_of')
    if start is not None:
        start, end = _day(start), _day(end if end is not None else start)
        if end < start:
            raise ValueError('a trip cannot end before it starts')
        return start, end
    if end is not None:
        raise ValueError('an end date needs a start date')
    if week is not None:
        return _day(week), (date.fromisoformat(week) + timedelta(days=6)).isoformat()
    return None


def find_existing(trips, *, side, place, window, today):
    """The open trip this idea would duplicate, or None. Same place, and dates
    that overlap; when either has no dates yet, the same place is enough."""
    want, matches, seen = _place(place), [], set()
    _day(today)
    if window is not None:
        if not isinstance(window, (list, tuple)) or len(window) != 2:
            raise ValueError('window is a first and a last day')
        _day(window[0]), _day(window[1])
    for t in _rows(trips, 'trips'):
        _own(_need(t, 'id', 'status', 'place'), side)
        if t['status'] not in STATES:
            raise ValueError('unknown trip status')
        if t['id'] in seen:
            raise ValueError('duplicate trip id')
        seen.add(t['id'])
        if t['status'] not in OPEN_STATES or _place(t['place']) != want:
            continue
        theirs = _window(t)
        if theirs is not None and theirs[1] < today:
            continue  # already over, whatever its status says
        if window is None or theirs is None or (window[0] <= theirs[1] and theirs[0] <= window[1]):
            matches.append((theirs is None, theirs[0] if theirs else '', str(t['id']), t))
    matches.sort(key=lambda m: m[:3])  # a dated trip first, then the soonest
    return matches[0][3] if matches else None


def pick_lessons(lessons, *, side, place, limit=MAX_LESSONS):
    """lessons: [{'id', 'side', 'trip_id', 'place', 'step': a checklist step or None,
                  'kind': 'keep'|'change', 'text', 'saved_on', 'confirmed': bool, 'place_only': bool}]
    Only lessons Taylor confirmed are used. The newest lesson for a step wins;
    a lesson marked place_only is used only for the same place.
    Returns newest first, at most `limit`.
    """
    want, usable, seen = _place(place), [], set()
    for l in _rows(lessons, 'lessons'):
        _own(_need(l, 'id', 'kind', 'saved_on'), side)
        if l['kind'] not in LESSON_KINDS:
            raise ValueError('unknown lesson kind')
        if l['id'] in seen:
            raise ValueError('duplicate lesson id')
        seen.add(l['id'])
        step = l.get('step')
        if step is not None and step not in LABELS:
            raise ValueError('unknown step')
        saved_on = _day(l['saved_on'])
        if l.get('confirmed') is not True or not isinstance(l.get('text'), str) or not l['text'].strip():
            continue
        if step is not None and step not in STEPS[side]:
            continue
        if l.get('place_only') is True and _place(l['place']) != want:
            continue
        usable.append(dict(id=l['id'], text=l['text'].strip(), kind=l['kind'], step=step,
                           from_trip=l['trip_id'], from_place=l['place'], saved_on=saved_on))
    usable.sort(key=lambda l: str(l['id']))
    usable.sort(key=lambda l: l['saved_on'], reverse=True)
    chosen, steps = [], set()
    for l in usable:
        if l['step'] is not None:
            if l['step'] in steps:
                continue  # a newer lesson already covers this step
            steps.add(l['step'])
        chosen.append(l)
    return chosen[:limit]


def start_plan(*, authorize, read_trips, read_lessons, side, idea, today):
    """idea: {'id': reminder id, 'side', 'place', 'noted_on',
              'start' and 'end': dates or None, 'week_of': date or None}
    read_trips(side) -> [{'id', 'side', 'place', 'status': 'idea'|'planned'|'over'|'cancelled',
                          'start', 'end', 'week_of'}]
    read_lessons(side) -> see pick_lessons. Not called when the trip already exists.

    Returns {'action': 'open', 'trip': id} when the trip already exists, else
    {'action': 'propose', 'needs_confirmation': True,
     'plan': {'side', 'place', 'from_reminder', 'noted_on',
              'dates': {'start', 'end', 'week_of', 'tentative': bool},
              'steps': [{'key', 'label', 'state': 'to_do', 'lessons': [lesson ids]}],
              'lessons_used': [{'id', 'text', 'kind', 'step', 'from_trip', 'from_place', 'saved_on'}]}}.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    _own(_need(idea, 'noted_on'), _side(side))
    today, noted_on = _day(today), _day(idea['noted_on'])
    place_shown = ' '.join(idea['place'].split()) if isinstance(idea.get('place'), str) else ''
    _place(place_shown)
    window = _window(idea)
    if window is not None and window[1] < today:
        raise ValueError('the trip is in the past')

    found = find_existing(read_trips(side), side=side, place=place_shown, window=window, today=today)
    if found is not None:
        return dict(action='open', trip=found['id'])

    lessons = pick_lessons(read_lessons(side), side=side, place=place_shown)
    steps = [dict(key=k, label=LABELS[k], state='to_do', lessons=[l['id'] for l in lessons if l['step'] == k])
             for k in STEPS[side]]
    dates = dict(start=idea.get('start'), end=window[1] if idea.get('start') else None,
                 week_of=idea.get('week_of') if not idea.get('start') else None,
                 tentative=True)
    plan = dict(side=side, place=place_shown, from_reminder=idea['id'], noted_on=noted_on, dates=dates,
                steps=steps, lessons_used=lessons)
    return dict(action='propose', needs_confirmation=True, plan=plan)


STEP_STATES = ('to_do', 'done')


def _steps(trip):
    """{step key: state} for a saved trip, in checklist order. A step the record lacks is still to do."""
    keys = STEPS[_side(_need(trip).get('side'))]
    states = {}
    for step in _rows(trip.get('steps') or (), 'steps'):
        if not isinstance(_need(step, 'key')['key'], str) or step['key'] not in keys:
            raise ValueError('not a step on this side\'s checklist')
        if step['key'] in states:
            raise ValueError('duplicate step')
        if step.get('state', 'to_do') not in STEP_STATES:
            raise ValueError('unknown step state')
        states[step['key']] = step.get('state', 'to_do')
    return {k: states.get(k, 'to_do') for k in keys}


def steps_left(trip):
    """trip: {'id', 'side', 'steps': [{'key', 'state': 'to_do'|'done'}]}, saved from a plan he confirmed.
    Returns {'left': [keys still to do], 'done': [keys], 'all_done': bool}, in checklist order.
    This is what a trip's row says: which of flights, hotel and meetings are still open."""
    states = _steps(trip)
    left = [k for k, s in states.items() if s == 'to_do']
    return dict(left=left, done=[k for k, s in states.items() if s == 'done'], all_done=not left)


def mark_step(trip, key, *, done=True):
    """Taylor says a step is done ("I booked it"), or undoes that. Nothing is booked here: he
    books it himself and this only records his word. Only for his own tap.
    Returns {'trip', 'key', 'state'} for the caller to save, or None when it already says so."""
    if done is not True and done is not False:
        raise ValueError('done must be True or False')
    states = _steps(_need(trip, 'id'))
    if not isinstance(key, str) or key not in states:
        raise ValueError('not a step on this side\'s checklist')
    if trip.get('status') not in OPEN_STATES:
        raise ValueError('the trip is over or cancelled')
    state = 'done' if done else 'to_do'
    if states[key] == state:
        return None
    return dict(trip=trip['id'], key=key, state=state)


def step_links(trip):
    """The plain links a trip page may show: one for each of flights and hotel that is still to do.
    trip: {'id', 'side', 'status', 'steps': [{'key', 'state'}]}.
    Returns [{'key', 'label', 'url'}] in checklist order; none for a step he says is booked, or for a
    trip that is over or cancelled. Opening a link is his own tap and all that happens: nothing is
    booked or bought, nothing about the trip is put in the address, and "I booked it" stays his word
    (mark_step)."""
    states = _steps(_need(trip, 'id'))
    if trip.get('status') not in STATES:
        raise ValueError('unknown trip status')
    if trip['status'] not in OPEN_STATES:
        return []
    return [dict(key=k, **LINKS[k]) for k, s in states.items() if k in LINKS and s == 'to_do']


def price_shown(price):
    """A price shows only with the time it was checked (Taylor, Dec 25).
    price: {'cents': whole cents, 'checked_at': 'YYYY-MM-DDTHH:MM'} or None.
    Returns {'cents', 'checked_at'} for the phone to word, or None when there is no price or no
    checked time: a price that cannot say when it was checked is not shown. Nothing here looks a
    price up, and a time written another way, or cents that are not a whole number, are refused."""
    if price is None:
        return None
    cents = _need(price, 'cents')['cents']
    if isinstance(cents, bool) or not isinstance(cents, int) or cents < 0:
        raise ValueError('cents must be a whole number, 0 or more')
    checked = price.get('checked_at')
    if checked is None or checked == '':
        return None
    try:
        ok = isinstance(checked, str) and len(checked) == 16 \
            and datetime.fromisoformat(checked).isoformat(timespec='minutes') == checked
    except ValueError:
        ok = False
    if not ok:
        raise ValueError('checked_at must be YYYY-MM-DDTHH:MM')
    return dict(cents=cents, checked_at=checked)


def debrief_due(*, authorize, read_trips, side, today):
    """The trip to ask about today, or None. Asked on the trip's last day, once.
    A trip carries 'debrief': None, 'asked', 'dismissed' or 'saved'; the caller
    sets 'asked' as soon as the prompt is shown.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    _side(side)
    today = _day(today)
    due = []
    for t in _rows(read_trips(side), 'trips'):
        _own(_need(t, 'id', 'status'), side)
        if t['status'] not in STATES:
            raise ValueError('unknown trip status')
        if t['status'] != 'planned' or t.get('debrief') is not None or t.get('end') is None:
            continue
        if _day(t['end']) == today:
            due.append(str(t['id']))
    return min(due) if due else None  # one prompt at a time


def lessons_from_debrief(*, authorize, side, trip, answers, confirmed, today):
    """answers: {'worked': [{'text', 'step': step or None, 'place_only': bool}], 'change': [the same]}
    confirmed: True only after Taylor has checked the answers on screen.

    Returns {'save': [lesson records in the shape pick_lessons reads], 'needs_confirmation': bool}.
    Nothing is saved here; without his confirmation 'save' is empty.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    _own(_need(trip, 'id', 'place'), _side(side))
    today = _day(today)
    if not isinstance(trip['place'], str) or not isinstance(answers, dict):
        raise ValueError('a debrief needs the trip\'s place and his answers')
    rows = []
    for kind, key in (('keep', 'worked'), ('change', 'change')):
        for a in _rows(answers.get(key, ()), key):
            _need(a)
            text = a.get('text').strip() if isinstance(a.get('text'), str) else ''
            if not text:
                continue
            step = a.get('step')
            if step is not None and step not in STEPS[side]:
                raise ValueError('unknown step')
            rows.append(dict(id='%s:%s:%d' % (trip['id'], kind, len(rows) + 1), side=side, trip_id=trip['id'],
                             place=' '.join(trip['place'].split()), step=step, kind=kind, text=text,
                             saved_on=today, confirmed=True, place_only=a.get('place_only') is True))
    if confirmed is not True:
        return dict(save=[], needs_confirmation=bool(rows))
    return dict(save=rows, needs_confirmation=False)
