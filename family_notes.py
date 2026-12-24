"""Unmounted Caesar reader. Family and friends: birthdays, gift ideas, past gifts and notes.

Personal side only: never call this from a Punch route. A record from the work
side is refused, so nothing crosses. It reads nothing itself; the people come
from Caesar's reader, which holds only what Taylor has told Caesar.

Rules (Dec 24 prototype, "Family and friends", and the limits in BUILD_QUEUE.md):
- Read-only. Nothing is ordered, bought or sent. Picking a gift idea returns a
  proposed task ("Order ... for Theo") that waits for Taylor; the caller saves
  it only after he confirms, and he does the ordering himself.
- A birthday says the date, how many days away it is, and the age the person
  turns when the year is known. With no year, no age is shown or guessed.
- Gift ideas are Caesar's suggestions. Something already given is not suggested
  again, and an idea Taylor dismissed stays gone. A price is approximate and is
  shown with the date it was noted.
- Notes and past gifts are Taylor's own words, newest first.
- "Keep in touch" lists only the people Taylor asked to be reminded about.
"""
from datetime import date

SOON_DAYS = 45      # a birthday this close shows under "Coming up"; guessed, see ASSUMPTIONS.md
ORDER_LEAD_DAYS = 5  # the prototype orders a Jan 16 gift "By Jan 11"
MAX_IDEAS = 3
OCCASIONS = ('birthday', 'holiday', 'other')
HOW = ('called', 'saw', 'wrote')


def _day(text):
    if not isinstance(text, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('invalid date')
    return day


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _key(name):
    """Two gift names are the same gift when their letters and digits match."""
    return ''.join(ch for ch in _text(name).lower() if ch.isalnum())


def _personal(*records):
    """A record marked for the work side is refused, so nothing crosses. No mark means personal."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'personal') != 'personal':
            raise ValueError('personal records only')


def _birthday(text):
    """'YYYY-MM-DD', or '--MM-DD' when the year is not known. Returns (year or None, month, day)."""
    if not isinstance(text, str):
        raise ValueError('birthday must be text')
    if text.startswith('--') and len(text) == 7:
        probe = date.fromisoformat('2000' + text[1:])  # 2000 is a leap year, so Feb 29 is allowed
        return None, probe.month, probe.day
    born = _day(text)
    return born.year, born.month, born.day


def next_birthday(birthday, today):
    """Returns {'date': 'YYYY-MM-DD', 'days': int, 'turns': int or None, 'today': bool}.
    A Feb 29 birthday is kept on Feb 28 in a year without one."""
    now = _day(today)
    year, month, day = _birthday(birthday)
    if year is not None and date(year, month, day) > now:
        raise ValueError('birthday is in the future')

    def in_year(y):
        try:
            return date(y, month, day)
        except ValueError:
            return date(y, 2, 28)

    nxt = in_year(now.year)
    if nxt < now:
        nxt = in_year(now.year + 1)
    return dict(date=nxt.isoformat(), days=(nxt - now).days,
                turns=None if year is None else nxt.year - year, today=nxt == now)


def _id(record):
    """An id is text or a whole number. Anything else cannot be told apart from another record's."""
    value = record.get('id')
    if isinstance(value, bool) or not isinstance(value, (str, int)) or value == '':
        raise ValueError('a record needs an id')
    return value


def _shape(person):
    """A person whose ideas, gifts or notes are not lists of records, or lack the fields that are
    read, is refused whole: nothing is guessed from half a record."""
    if not isinstance(person, dict):
        raise ValueError('a person must be a dictionary')
    for name, fields in (('ideas', ('id', 'noted_on')), ('given', ('on',)), ('notes', ('id', 'on'))):
        rows = person.get(name, ())
        if not isinstance(rows, (list, tuple)):
            raise ValueError(name + ' must be a list')
        for row in rows:
            if not isinstance(row, dict) or any(f not in row for f in fields):
                raise ValueError('a record in %s is missing a field' % name)
            if 'id' in fields:
                _id(row)


def _person(raw, seen):
    _shape(raw)
    if raw.get('side') != 'personal':
        raise ValueError('family notes are personal only')
    _id(raw)
    if raw['id'] in seen:
        raise ValueError('duplicate person')
    seen.add(raw['id'])
    if not _text(raw.get('name')):
        raise ValueError('a person needs a name')
    _personal(*raw.get('ideas', ()), *raw.get('given', ()), *raw.get('notes', ()))
    return raw


def _people(authorize, read_people):
    if authorize() is not True:
        raise PermissionError('owner required')
    seen = set()
    return [_person(p, seen) for p in read_people()]


def gift_ideas(person, today, limit=MAX_IDEAS):
    """person['ideas']: [{'id', 'name', 'about_cents': int or None, 'why', 'noted_on',
                          'dismissed': bool, 'task_id': id or None}]
    person['given']: [{'on', 'occasion', 'name'}]
    Returns the ideas to show, newest first, at most `limit`:
    [{'id', 'name', 'about_cents', 'why', 'noted_on', 'picked': bool, 'task_id'}].
    Left out: dismissed ideas, ideas with no name, ideas noted in the future, and
    anything already given. A picked idea stays, marked, with its task's id."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError('limit must be 0 or more')
    _day(today)
    _shape(person)
    given = {_key(g.get('name')) for g in person.get('given', ())} - {''}
    out, seen, names = [], set(), set()
    _personal(*person.get('given', ()))
    for idea in person.get('ideas', ()):
        _personal(idea)
        if idea['id'] in seen:
            raise ValueError('duplicate idea')
        seen.add(idea['id'])
        noted = _day(idea['noted_on']).isoformat()
        name, cents = _text(idea.get('name')), idea.get('about_cents')
        if cents is not None and (isinstance(cents, bool) or not isinstance(cents, int) or cents < 0):
            raise ValueError('about_cents must be a whole number, 0 or more')
        key = _key(name)
        if idea.get('dismissed') is True or not key or noted > today or key in given or key in names:
            continue
        names.add(key)
        task = idea.get('task_id')
        out.append(dict(id=idea['id'], name=name, about_cents=cents, why=_text(idea.get('why')) or None,
                        noted_on=noted, picked=task is not None, task_id=task))
    out.sort(key=lambda i: str(i['id']))
    out.sort(key=lambda i: i['noted_on'], reverse=True)
    return out[:limit]


def _given(person, today):
    rows = []
    for g in person.get('given', ()):
        _personal(g)
        if g.get('occasion', 'other') not in OCCASIONS:
            raise ValueError('unknown occasion')
        on = _day(g['on']).isoformat()
        if _text(g.get('name')) and on <= today:
            rows.append(dict(on=on, occasion=g.get('occasion', 'other'), name=_text(g['name'])))
    rows.sort(key=lambda g: (g['on'], g['name']), reverse=True)
    return rows


def _notes(person, today):
    rows, seen = [], set()
    for n in person.get('notes', ()):
        _personal(n)
        if n['id'] in seen:
            raise ValueError('duplicate note')
        seen.add(n['id'])
        on = _day(n['on']).isoformat()
        if _text(n.get('text')) and on <= today:
            rows.append(dict(id=n['id'], on=on, text=_text(n['text'])))
    rows.sort(key=lambda n: str(n['id']))
    rows.sort(key=lambda n: n['on'], reverse=True)
    return rows


def _touch(person, today):
    """{'last_contact', 'how', 'days_since', 'every_days', 'due'} or None when Taylor set no reminder."""
    every = person.get('keep_in_touch_days')
    if every is None:
        return None
    if isinstance(every, bool) or not isinstance(every, int) or every < 1:
        raise ValueError('keep_in_touch_days must be a whole number, 1 or more')
    last, how = person.get('last_contact'), person.get('last_contact_how')
    if how is not None and how not in HOW:
        raise ValueError('unknown kind of contact')
    if last is None:
        return dict(last_contact=None, how=None, days_since=None, every_days=every, due=True)
    since = (_day(today) - _day(last)).days
    if since < 0:
        raise ValueError('last contact is in the future')
    return dict(last_contact=last, how=how, days_since=since, every_days=every, due=since >= every)


def family_page(*, authorize, read_people, today, soon_days=SOON_DAYS):
    """read_people() -> [{'id', 'side': 'personal', 'name', 'relation',
                          'birthday': 'YYYY-MM-DD', '--MM-DD' or None,
                          'ideas', 'given' (see gift_ideas), 'notes': [{'id', 'on', 'text'}],
                          'last_contact': date or None, 'last_contact_how': 'called' | 'saw' | 'wrote' or None,
                          'keep_in_touch_days': int or None}]
    today: 'YYYY-MM-DD', phone local date.

    Returns {'coming_up': [{'id', 'name', 'relation', 'date', 'days', 'turns', 'today',
                            'gift_ideas': count, 'picked': count}],     soonest first
             'keep_in_touch': [{'id', 'name', 'relation', 'last_contact', 'how', 'days_since',
                                'every_days', 'due'}],                   due first, longest ago first
             'people': count}.
    """
    if isinstance(soon_days, bool) or not isinstance(soon_days, int) or soon_days < 0:
        raise ValueError('soon_days must be 0 or more')
    people = _people(authorize, read_people)
    _day(today)
    coming, touch = [], []
    for p in people:
        who = dict(id=p['id'], name=_text(p['name']), relation=_text(p.get('relation')) or None)
        if p.get('birthday') is not None:
            b = next_birthday(p['birthday'], today)
            if b['days'] <= soon_days:
                ideas = gift_ideas(p, today)
                coming.append(dict(who, gift_ideas=len(ideas), picked=sum(i['picked'] for i in ideas), **b))
        t = _touch(p, today)
        if t is not None:
            touch.append(dict(who, **t))
    coming.sort(key=lambda r: (r['days'], r['name'], str(r['id'])))
    touch.sort(key=lambda r: (not r['due'], -(r['days_since'] if r['days_since'] is not None else 10 ** 6),
                              r['name'], str(r['id'])))
    return dict(coming_up=coming, keep_in_touch=touch, people=len(people))


def person_page(*, authorize, read_people, person_id, today):
    """Returns None when the person is unknown, else
    {'id', 'side': 'personal', 'agent': 'caesar', 'name', 'relation',
     'birthday': next_birthday(...) or None,
     'gift_ideas': see gift_ideas, 'ideas_by': 'caesar',
     'notes': [{'id', 'on', 'text'}] newest first,
     'given': [{'on', 'occasion', 'name'}] newest first,
     'keep_in_touch': see family_page, or None}."""
    people = _people(authorize, read_people)
    _day(today)
    p = next((x for x in people if x['id'] == person_id), None)
    if p is None:
        return None
    return dict(id=p['id'], side='personal', agent='caesar', name=_text(p['name']),
                relation=_text(p.get('relation')) or None,
                birthday=next_birthday(p['birthday'], today) if p.get('birthday') is not None else None,
                gift_ideas=gift_ideas(p, today), ideas_by='caesar',
                notes=_notes(p, today), given=_given(p, today), keep_in_touch=_touch(p, today))


def pick_gift(*, authorize, read_people, person_id, idea_id, today, lead_days=ORDER_LEAD_DAYS):
    """Taylor taps "Pick" on a gift idea. Nothing is ordered or bought: this
    returns a proposed task for him to confirm, and the caller saves it.

    Returns None when the idea is not on the page (unknown, dismissed, already
    given) or is already picked, else
    {'needs_confirmation': True, 'buys': False,
     'task': {'title', 'side': 'personal', 'agent': 'caesar', 'due': 'YYYY-MM-DD' or None,
              'person_id', 'idea_id'}}.
    'due' is lead_days before the next birthday, never earlier than today, and
    None when no birthday is known."""
    if isinstance(lead_days, bool) or not isinstance(lead_days, int) or lead_days < 0:
        raise ValueError('lead_days must be 0 or more')
    page = person_page(authorize=authorize, read_people=read_people, person_id=person_id, today=today)
    if page is None:
        return None
    idea = next((i for i in page['gift_ideas'] if i['id'] == idea_id), None)
    if idea is None or idea['picked']:
        return None
    due = None
    if page['birthday'] is not None:
        days = max(0, page['birthday']['days'] - lead_days)
        due = date.fromordinal(_day(today).toordinal() + days).isoformat()
    return dict(needs_confirmation=True, buys=False,
                task=dict(title='Order %s for %s' % (idea['name'], page['name']), side='personal',
                          agent='caesar', due=due, person_id=page['id'], idea_id=idea['id']))
