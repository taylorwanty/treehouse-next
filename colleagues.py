"""Unmounted Punch reader. Colleague pages, and the relationship manager on each portfolio company.

Work side only: never call this from a Caesar route. It reads nothing itself;
the colleague records and the portfolio list come from Punch's readers. It
drafts nothing and sends nothing: "Draft a note" on the page is Punch's job.

Rules (Taylor, Dec 24: build colleague pages now):
- A colleague page shows their companies, the investors they know and Taylor's
  own notes about them.
- Their companies come from the firm's portfolio list, by relationship manager
  name. A manager who is only a name on that list still gets a page; the office
  is left empty instead of guessed.
- "Knows" means a relationship on record: every entry carries its source and
  date, or it is refused. Sharing an investor is not knowing them.
- Every portfolio company says whose it is: "Yours", or the manager and office.
"""
import re
from datetime import date

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

NOTE = 'From the firm\u2019s portfolio list. You only hear about big changes at these.'
NONE_NOTED = 'None noted yet.'
NO_NOTES = 'No notes yet.'
ADD_MORE = 'Add more by telling Punch.'
YOURS = 'Yours'


def _key(name):  # the same key tools/firm_list_import.py makes
    if not isinstance(name, str) or not name.strip():
        raise ValueError('a name is needed')
    key = re.sub(r'[\W_]+', '-', name.casefold()).strip('-')  # letters and digits of any alphabet
    if not key:
        raise ValueError('a name is needed')
    return key


def _day(value):
    if not isinstance(value, str):
        raise ValueError('a date is needed')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _work(row):
    if row.get('side', 'work') != 'work':
        raise ValueError('work records only')
    return row


def _load(authorize, read_colleagues, read_portfolio):
    """Owner first, then the readers. Returns ({colleague key: colleague}, {company key: company})."""
    if authorize() is not True:
        raise PermissionError('owner required')
    people = {}
    for c in read_colleagues():
        key = _key(_work(c)['name'])
        if key in people:
            raise ValueError('duplicate colleague')
        knows, seen = [], set()
        for k in c.get('knows') or ():
            _work(k)
            if not k.get('source') or not k.get('as_of'):
                raise ValueError('a known investor needs a source and a date')
            if k['investor_id'] in seen:
                raise ValueError('duplicate investor')
            seen.add(k['investor_id'])
            knows.append(dict(investor_id=k['investor_id'], investor=k.get('investor'), source=k['source'],
                              as_of=_day(k['as_of'])))
        notes = [dict(id=n['id'], on=_day(n['on']), text=n['text']) for n in map(_work, c.get('notes') or ())]
        if len({n['id'] for n in notes}) != len(notes):
            raise ValueError('duplicate note id')
        notes.sort(key=lambda n: n['id'])
        notes.sort(key=lambda n: n['on'], reverse=True)
        people[key] = dict(id=key, name=c['name'], office=c.get('office') or None, knows=knows, notes=notes,
                           companies=[])
    companies = {}
    for row in read_portfolio():
        key, manager = _key(_work(row)['name']), row.get('manager') or None
        mkey = _key(manager) if manager else None
        if key in companies:
            if companies[key]['manager_id'] != mkey:
                raise ValueError('two relationship managers for one company')
            continue  # the list has one line per investor; the company is taken once
        if mkey and mkey not in people:  # only a name on the firm list so far
            people[mkey] = dict(id=mkey, name=manager, office=None, knows=[], notes=[], companies=[])
        companies[key] = dict(id=key, name=row['name'], manager_id=mkey, source=row.get('source'),
                              as_of=_day(row['as_of']) if row.get('as_of') else None)
        if mkey:
            people[mkey]['companies'].append(companies[key])
    for p in people.values():
        p['companies'].sort(key=lambda c: c['id'])
    return people, companies


def _label(p):
    return '%s \u00b7 %s' % (p['name'], p['office']) if p['office'] else p['name']


def colleague_list(*, authorize, read_colleagues, read_portfolio):
    """read_colleagues() -> [{'name', 'office', 'knows': [{'investor_id', 'investor', 'source', 'as_of'}],
                              'notes': [{'id', 'on': date, 'text'}]}]            Taylor's own records
    read_portfolio() -> [{'name': company, 'manager': colleague's name or None when it is Taylor's,
                          'source', 'as_of'}]     one line per company, or per investor as the firm list has it

    Returns {'colleagues': [{'id', 'name', 'office', 'companies': count, 'knows': count, 'notes': count}],
             'yours': count of Taylor's own companies, 'note'}. By name; a colleague with no companies is kept.
    """
    try:
        people, companies = _load(authorize, read_colleagues, read_portfolio)
        return dict(colleagues=[dict(id=p['id'], name=p['name'], office=p['office'], companies=len(p['companies']),
                                     knows=len(p['knows']), notes=len(p['notes']))
                                for p in sorted(people.values(), key=lambda p: p['id'])],
                    yours=sum(1 for c in companies.values() if c['manager_id'] is None), note=NOTE)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def colleague_page(*, authorize, read_colleagues, read_portfolio, colleague_id):
    """Returns {'id', 'name', 'office', 'label',
                'companies': [{'id', 'name', 'source', 'as_of'}],
                'knows': [{'investor_id', 'investor', 'source', 'as_of'}], 'knows_note': text when empty,
                'add_more', 'notes': [{'id', 'on', 'text'}] newest first, 'notes_note': text when empty}."""
    try:
        people, _ = _load(authorize, read_colleagues, read_portfolio)
        if colleague_id not in people:
            raise LookupError('no such colleague')
        p = people[colleague_id]
        return dict(id=p['id'], name=p['name'], office=p['office'], label=_label(p),
                    companies=[dict(id=c['id'], name=c['name'], source=c['source'], as_of=c['as_of'])
                               for c in p['companies']],
                    knows=p['knows'], knows_note=None if p['knows'] else NONE_NOTED, add_more=ADD_MORE,
                    notes=p['notes'], notes_note=None if p['notes'] else NO_NOTES)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def relationship_manager(*, authorize, read_colleagues, read_portfolio, company):
    """Whose a portfolio company is, by company name.
    Returns {'id', 'name', 'yours': bool, 'label': "Yours" or "Dana Whitfield · Boston office",
             'manager': {'id', 'name', 'office'} or None, 'source', 'as_of'}."""
    try:
        people, companies = _load(authorize, read_colleagues, read_portfolio)
        key = _key(company)
        if key not in companies:
            raise LookupError('not in the portfolio list')
        c = companies[key]
        p = people.get(c['manager_id'])
        return dict(id=c['id'], name=c['name'], yours=p is None, label=_label(p) if p else YOURS,
                    manager=dict(id=p['id'], name=p['name'], office=p['office']) if p else None,
                    source=c['source'], as_of=c['as_of'])
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def who_knows(*, authorize, read_colleagues, read_portfolio, investor_id):
    """"Colleagues who know them" on an investor page.
    Returns [{'id', 'name', 'office', 'source', 'as_of'}], most recently noted first. Only relationships
    on record; a colleague whose company shares the investor is not listed here."""
    try:
        people, _ = _load(authorize, read_colleagues, read_portfolio)
        rows = [dict(id=p['id'], name=p['name'], office=p['office'], source=k['source'], as_of=k['as_of'])
                for p in sorted(people.values(), key=lambda p: p['id']) for k in p['knows']
                if k['investor_id'] == investor_id]
        return sorted(rows, key=lambda r: r['as_of'], reverse=True)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
